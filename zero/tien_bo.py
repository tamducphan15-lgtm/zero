"""Học có đo: quy định nào bị nhắc lại, đề xuất sửa hẳn, chạy cả bộ ca, số câu phải sửa theo tuần."""
import asyncio
import json
from datetime import date, timedelta

from . import dong_co, hoc, kho, nhat_ky, theo_lich
from .loi import Loi

LAN_DE_XUAT, SONG_SONG, SO_TUAN = 3, 3, 8
KHUON_DE_XUAT = {"type": "object", "required": ["kieu", "vi_sao", "khi_nao", "dung_la", "yeu_cau"], "properties": {
    "kieu": {"type": "string", "enum": ["bai_hoc", "code"]},
    "vi_sao": {"type": "string", "description": "Vì sao quy định cũ chưa đủ. Một hai câu cho người dùng đọc."},
    "khi_nao": {"type": "string", "description": "Quy định viết lại: khi nào áp dụng."},
    "dung_la": {"type": "string", "description": "Quy định viết lại: làm thế nào mới đúng, kèm một ví dụ đúng và một ví dụ sai."},
    "yeu_cau": {"type": "string", "description": "Chỉ khi kieu=code: yêu cầu cho người viết code, gồm đầu vào, quy tắc, ví dụ đạt và không đạt. Không thì để trống."}}}
LOI_DE_XUAT = """\
Một quy định đã nằm sẵn trong lời dẫn của trợ lý mà trợ lý vẫn làm sai nhiều lần. Đọc quy định, các lần sai và lời người dùng nhắc lại, tìm vì sao quy định chưa đủ, rồi soạn cách sửa hẳn.
- kieu=bai_hoc: viết lại rõ hơn là đủ. Bao hết các lần sai, nói rõ khi nào áp dụng, có ví dụ đúng và ví dụ sai lấy từ chính các lần đó. Không thêm điều người dùng chưa nói.
- kieu=code: đúng hay sai kiểm được bằng quy tắc máy (định dạng, phép tính, từ phải có hoặc cấm) mà lời dặn đã rõ rồi vẫn sai, hoặc cần một công cụ trợ lý chưa có. Vẫn điền khi_nao, dung_la bằng bản tốt nhất.
Không được trái với các quy định khác đang bật. Viết tiếng Việt, câu ngắn, quy định dài nhất 600 chữ cái."""
_dang_thu: dict[str, dict] = {}
_dang_soan: set[str] = set()
_nen: set[asyncio.Task] = set()


def chay_nen(viec) -> None:
    t = asyncio.get_running_loop().create_task(viec)
    _nen.add(t)
    t.add_done_callback(_nen.discard)


def may(vet: dict) -> str:
    return ", Claude Code ".join(x for x in (vet.get("model"), vet.get("ban_claude")) if x)


# ---------- bị nhắc lại ----------
def danh_dau_bi_sua(bo_nao: str, hoi_thoai: str, tin_nay: str) -> str | None:
    """Người dùng chê trong chat: câu trả lời ngay trước đó là câu phải sửa."""
    t = kho.mot(bo_nao, """SELECT ma, lan FROM tin WHERE hoi_thoai=? AND vai='zero' AND so<(SELECT so FROM tin WHERE ma=?) ORDER BY so DESC LIMIT 1""", hoi_thoai, tin_nay)
    if t:
        kho.sua(bo_nao, "tin", t["ma"], bi_sua=1)
        theo_lich.ve_bam_tay(bo_nao, t["lan"])
    return t and t["ma"]


def ghi_tai_pham(bo_nao: str, nguoi: str, ma: str, tin: str, loi: str) -> dict:
    """tin là câu trả lời hiện dòng nhắc, tức câu trả lời lại. Lần thứ ba kể từ đề xuất trước thì soạn đề xuất mới ở nền."""
    hoc.lay(bo_nao, nguoi, ma)
    kho.them(bo_nao, "tai_pham", ma=kho.ma_moi(), bai_hoc=ma, tin=tin, loi=loi.strip(), luc=kho.bay_gio())
    tu_do = kho.mot(bo_nao, "SELECT count(*) n FROM tai_pham WHERE bai_hoc=? AND luc>ifnull((SELECT max(luc) FROM de_xuat WHERE bai_hoc=?), '')", ma, ma)["n"]
    if tu_do >= LAN_DE_XUAT and ma not in _dang_soan:
        chay_nen(_soan_de_xuat(bo_nao, ma))
    b = hoc.ra(hoc.lay(bo_nao, nguoi, ma))
    return {**b, "lan": b["tai_pham"]}


async def _soan_de_xuat(bo_nao: str, ma: str) -> None:
    b = kho.mot(bo_nao, "SELECT * FROM bai_hoc WHERE ma=?", ma)
    lan = []
    for p in kho.doc(bo_nao, """SELECT p.loi, t.so, t.hoi_thoai, t.tra_loi_cho, n.chu hoi FROM tai_pham p JOIN tin t ON t.ma=p.tin JOIN tin n ON n.ma=t.tra_loi_cho
            WHERE p.bai_hoc=? ORDER BY p.rowid DESC LIMIT 5""", ma):
        sai = kho.mot(bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='zero' AND bi_sua=1 AND so<? ORDER BY tra_loi_cho=? DESC, so DESC LIMIT 1",
                      p["hoi_thoai"], p["so"], p["tra_loi_cho"])
        lan.append(f"## Câu hỏi\n{p['hoi'][:600]}\nCâu trả lời sai:\n{sai['chu'][:1200] if sai else 'không ghi'}\nNgười dùng nhắc:\n{p['loi'][:600]}")
    _dang_soan.add(ma)
    try:
        khac = "\n".join(f"- {k['khi_nao']}: {k['dung_la']}" for k in kho.doc(bo_nao, "SELECT khi_nao, dung_la FROM bai_hoc WHERE bat=1 AND xoa=0 AND ma<>?", ma))
        d = await dong_co.hoi_json(f"# Quy định đang có\nKhi nào: {b['khi_nao']}\nThế nào mới đúng: {b['dung_la']}\n\n# Quy định khác đang bật\n{khac or '(không)'}\n\n# Các lần vẫn sai, mới nhất trước\n" + "\n\n".join(lan),
                                   LOI_DE_XUAT, KHUON_DE_XUAT, kho.goc, bo_nao=bo_nao)
    except Loi as e:  # lần nhắc sau sẽ thử soạn lại
        return nhat_ky.ghi(bo_nao, "Không soạn được đề xuất", f"{ma}: {e.loi}", loi=True)
    finally:
        _dang_soan.discard(ma)
    kho.them(bo_nao, "de_xuat", ma=kho.ma_moi(), bai_hoc=ma, kieu=d["kieu"], noi_dung=json.dumps(d, ensure_ascii=False), luc=kho.bay_gio())
    nhat_ky.ghi(bo_nao, "Đề xuất sửa quy định", f"{ma} {d['kieu']}: {d['vi_sao']}")


def de_xuat(bo_nao: str, nguoi: str) -> list[dict]:
    """Đề xuất đang chờ, và yêu cầu cần viết code đã nhận mà chưa ai làm."""
    return [{"ma": h["ma"], "kieu": h["kieu"], "trang_thai": h["trang_thai"], "luc": h["luc"], "bai_hoc": h["bai_hoc"], "bai_cu": h["dung_la"],
             **{k: v for k, v in json.loads(h["noi_dung"]).items() if k != "kieu"}}
            for h in kho.doc(bo_nao, """SELECT d.*, b.dung_la FROM de_xuat d JOIN bai_hoc b ON b.ma=d.bai_hoc WHERE b.xoa=0 AND b.nguoi IN ('', ?)
                AND (d.trang_thai='cho' OR d.trang_thai='nhan' AND d.kieu='code') ORDER BY d.rowid DESC""", nguoi)]


def quyet_de_xuat(bo_nao: str, nguoi: str, ma: str, nhan: bool) -> None:
    d = next((x for x in de_xuat(bo_nao, nguoi) if x["ma"] == ma), None)
    if not d:
        raise Loi("Không có đề xuất này.", ma=404)
    if nhan and d["kieu"] == "bai_hoc":
        hoc.sua(bo_nao, nguoi, d["bai_hoc"], khi_nao=d["khi_nao"], dung_la=d["dung_la"])
    kho.sua(bo_nao, "de_xuat", ma, trang_thai="nhan" if nhan else "bo")


# ---------- chạy cả bộ ca ----------
def thu_het(bo_nao: str, nguoi: dict) -> dict:
    if (_dang_thu.get(bo_nao) or {}).get("dang"):
        raise Loi("Bộ đề đang chạy rồi.", ma=409)
    bai = [b for b in hoc.danh_sach(bo_nao, nguoi["ma"]) if b["bat"]]
    if not bai:
        raise Loi("Chưa có quy định nào đang bật để chạy.", ma=409)
    t = _dang_thu[bo_nao] = {"dang": True, "tong": len(bai), "xong": 0, "dat": 0, "loi": None}
    cho = asyncio.Semaphore(SONG_SONG)

    async def mot(b):
        async with cho:
            try:
                kq = await hoc.thu(bo_nao, nguoi, b["ma"])
                t["dat"] += kq["dat"]  # cộng sau khi chờ: các ca chạy song song cùng sửa một số
            except Loi as e:
                t["loi"] = f"{e.loi} {e.cach_sua or ''}".strip()
            finally:
                t["xong"] += 1

    async def ca():
        try:
            await asyncio.gather(*map(mot, bai))
        finally:
            t["dang"] = False
        nhat_ky.ghi(bo_nao, "Chạy cả bộ ca", f"{t['dat']}/{t['tong']} đạt. {t['loi'] or ''}")
    chay_nen(ca())
    return t


def _nhac(bo_nao: str) -> dict | None:
    """Model hay bản Claude Code đã khác lần chạy bộ ca gần nhất."""
    cu = kho.mot(bo_nao, "SELECT may FROM lan_thu WHERE may<>'' ORDER BY rowid DESC LIMIT 1")
    nay = kho.mot(bo_nao, "SELECT vet FROM tin WHERE vai='zero' AND trang_thai='xong' AND vet LIKE '%\"ban_claude\"%' ORDER BY so DESC LIMIT 1")
    moi = may(json.loads(nay["vet"])) if nay else ""
    return {"cu": cu["may"], "moi": moi} if cu and moi and cu["may"] != moi else None


def _theo_tuan(bo_nao: str) -> list[dict]:
    """Tám tuần gần nhất, tính theo tuần của câu trả lời: bao nhiêu câu, bao nhiêu câu người dùng phải sửa."""
    dau = date.today() - timedelta(days=date.today().weekday(), weeks=SO_TUAN - 1)
    tuan = {dau + timedelta(weeks=i): [0, 0] for i in range(SO_TUAN)}
    for h in kho.doc(bo_nao, "SELECT substr(luc, 1, 10) ngay, count(*) n, sum(bi_sua) sua FROM tin WHERE vai='zero' AND trang_thai='xong' AND luc>=? GROUP BY ngay", dau.isoformat()):
        ngay = date.fromisoformat(h["ngay"])
        o = tuan[ngay - timedelta(days=ngay.weekday())]
        o[0], o[1] = o[0] + h["n"], o[1] + h["sua"]
    return [{"tu": t.isoformat(), "tra_loi": n, "sua": s} for t, (n, s) in tuan.items()]


def tong(bo_nao: str, nguoi: str) -> dict:
    return {"tuan": _theo_tuan(bo_nao), "nhac": _nhac(bo_nao), "de_xuat": de_xuat(bo_nao, nguoi), "thu_het": _dang_thu.get(bo_nao)}
