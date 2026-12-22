"""Bài học: điều người dùng đã sửa hoặc dặn, đi vào lời dẫn của mọi lượt sau."""
import re

from . import dong_co, kho, luot, nhat_ky
from .loi import Loi

TRAN_LOI_DAN = 16_000
KHUON_CHAM = {"type": "object", "required": ["dat", "vi_sao"],
              "properties": {"dat": {"type": "boolean"}, "vi_sao": {"type": "string"}}}
LOI_CHAM = ("Bạn chấm xem câu trả lời của một trợ lý đã làm đúng điều người dùng dặn chưa. Chỉ xét điều dặn đó, không xét hay dở. "
            "Câu trả lời đúng với điều dặn, kể cả khi điều dặn không khớp tình huống nên không cần áp dụng, thì đạt. "
            "vi_sao: một câu tiếng Việt, chỉ ra chỗ đúng hoặc chỗ sai.")


def ra(h: dict) -> dict:
    lan = h.get("lan_thu")
    if lan is None and "lan_luc" in h:
        lan = {"dat": bool(h["lan_dat"]), "luc": h["lan_luc"], "vi_sao": h["lan_vi_sao"]} if h["lan_luc"] else None
    return {**{k: h[k] for k in ("ma", "khi_nao", "dung_la", "sai_gi", "cau_hoi", "luc", "nguon")}, "bat": bool(h["bat"]), "lan_thu": lan}


_DOC = """SELECT b.*, t.dat lan_dat, t.luc lan_luc, t.vi_sao lan_vi_sao FROM bai_hoc b
    LEFT JOIN lan_thu t ON t.rowid=(SELECT max(rowid) FROM lan_thu WHERE bai_hoc=b.ma) WHERE b.nguoi IN ('', ?)"""


def danh_sach(bo_nao: str, nguoi: str) -> list[dict]:
    return [ra(h) for h in kho.doc(bo_nao, _DOC + " ORDER BY b.rowid DESC", nguoi)]


def lay(bo_nao: str, nguoi: str, ma: str) -> dict:
    h = kho.mot(bo_nao, _DOC + " AND b.ma=?", nguoi, ma)
    if not h:
        raise Loi("Không có bài học này.", ma=404)
    return h


def them(bo_nao: str, khi_nao: str, dung_la: str, sai_gi: str = "", cau_hoi: str = "", tin_sai: str | None = None,
         nguon: str = "nguoi") -> dict:
    """Lời người dùng thì dùng ngay. Điều model tự rút ra là bản nháp, tắt tới khi người bật."""
    if not dung_la.strip():
        raise Loi("Chưa viết thế nào mới đúng.", ma=400)
    ma = kho.ma_moi()
    kho.them(bo_nao, "bai_hoc", ma=ma, khi_nao=khi_nao.strip(), dung_la=dung_la.strip(), sai_gi=sai_gi.strip(), cau_hoi=cau_hoi.strip(),
             tin_sai=tin_sai, luc=kho.bay_gio(), nguon=nguon, bat=int(nguon == "nguoi"))
    nhat_ky.ghi(bo_nao, "Thêm bài học", dung_la)
    return ra(lay(bo_nao, "", ma))


def sua(bo_nao: str, nguoi: str, ma: str, **cot) -> dict:
    lay(bo_nao, nguoi, ma)
    cot = {k: int(v) if k == "bat" else v.strip() for k, v in cot.items() if v is not None}
    if cot:
        kho.sua(bo_nao, "bai_hoc", ma, **cot)
    return ra(lay(bo_nao, nguoi, ma))


def xoa(bo_nao: str, nguoi: str, ma: str) -> None:
    lay(bo_nao, nguoi, ma)
    kho.ghi(bo_nao, "DELETE FROM bai_hoc WHERE ma=?", ma)


def cho_loi_dan(bo_nao: str, nguoi: str) -> tuple[str, list[str]]:
    """Chữ đưa vào lời dẫn và mã các bài đã đưa."""
    dong, ma, dai = [], [], 0
    for h in kho.doc(bo_nao, "SELECT * FROM bai_hoc WHERE bat=1 AND nguoi IN ('', ?) ORDER BY rowid DESC", nguoi):
        d = f"- [{h['ma']}] {h['khi_nao'].rstrip('.:')}: {h['dung_la']}" + (f" (Đã từng sai: {h['sai_gi']})" if h["sai_gi"] else "")
        dai += len(d)
        if dai > TRAN_LOI_DAN:
            nhat_ky.ghi(bo_nao, "Bài học vượt chỗ trong lời dẫn", f"chỉ dùng {len(dong)} bài mới nhất", loi=True)
            break
        dong.append(d)
        ma.append(h["ma"])
    return "\n".join(dong), ma


def nho_trong_luot(l, a: dict) -> str:
    cua_nguoi = _nguoi_co_noi(l.bo_nao, l.hoi_thoai, a.get("loi_nguoi_dung") or "")
    if cua_nguoi and a.get("thay_cho"):
        sua(l.bo_nao, l.nguoi["ma"], a["thay_cho"], bat=False)
    b = them(l.bo_nao, a["khi_nao"], a["dung_la"], a.get("sai_gi") or "", a.get("cau_hoi") or "", nguon="nguoi" if cua_nguoi else "ai")
    l.phat("nho", bai_hoc=b)
    return f"Đã ghi bài học [{b['ma']}]. Từ câu sau sẽ áp dụng." if cua_nguoi else (
        f"Chỉ ghi thành bản nháp [{b['ma']}], CHƯA áp dụng, vì không thấy câu đó trong lời người dùng ở hội thoại này. "
        "Nói rõ là bản nháp, bật ở trang Bài học thì mới dùng.")


def _nguoi_co_noi(bo_nao: str, hoi_thoai: str, cau: str) -> bool:
    def gon(chu):
        return " ".join(re.findall(r"\w+", kho.bo_dau(chu)))
    cau = gon(cau)
    return len(cau) >= 6 and any(cau in gon(t["chu"]) for t in kho.doc(bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='nguoi'", hoi_thoai))


async def thu(bo_nao: str, nguoi: dict, ma: str) -> dict:
    """Hỏi lại câu cũ ở lượt sạch có bài học, rồi nhờ model khác chấm."""
    b = lay(bo_nao, nguoi["ma"], ma)
    if not b["bat"]:
        raise Loi("Bài học này đang tắt.", "Bật lên rồi thử lại.", 409)
    cau = b["cau_hoi"] or f"Làm một ví dụ ngắn cho tình huống này: {b['khi_nao']}"
    tra_loi, buoc = await luot.chay_thu(bo_nao, nguoi, cau)
    cham = await cham_diem(f"Khi nào áp dụng: {b['khi_nao']}\nThế nào là đúng: {b['dung_la']}\nLần trước sai gì: {b['sai_gi'] or 'không ghi'}",
                           cau, tra_loi, buoc)
    kho.them(bo_nao, "lan_thu", ma=kho.ma_moi(), bai_hoc=ma, luc=kho.bay_gio(), tra_loi=tra_loi, dat=int(cham["dat"]), vi_sao=cham["vi_sao"])
    return {"dat": bool(cham["dat"]), "tra_loi": tra_loi, "vi_sao": cham["vi_sao"]}


async def cham_diem(dieu_dan: str, cau: str, tra_loi: str, buoc: list[dict]) -> dict:
    da_lam = "\n".join(f"- {b['nhan']} [{b['trang_thai']}]: {str(b['ket_qua'])[:1500]}" for b in buoc) or "(không dùng công cụ)"
    return await dong_co.hoi_json(f"# Điều dặn\n{dieu_dan}\n\n# Câu hỏi\n{cau}\n\n# Công cụ đã chạy và kết quả\n{da_lam}\n\n# Câu trả lời cần chấm\n{tra_loi}",
                                  LOI_CHAM, KHUON_CHAM, kho.goc)
