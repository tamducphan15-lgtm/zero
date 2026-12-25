"""Team: phòng làm việc chung của vài chuyên gia và những người được mời. Phòng là một hội thoại (`hoi_thoai.loai='team'`, mã phòng là mã hội thoại), nên chat, thẻ, tệp dùng lại nguyên của Zero.

Việc giao cho cả phòng đi qua sổ `phong_viec`, `phong_phan`: trưởng nhóm chia phần, từng phần một phiên riêng, người kiểm riêng chấm theo tiêu chí, ghép lại, rồi người nghiệm thu.
Việc đang ở bước nào là do code ghi, model không tự báo xong. Tắt máy giữa chừng thì mở lại làm tiếp, phần đã đạt giữ nguyên."""
import asyncio
import json
import re

from fastapi import APIRouter, Body, Depends

from .. import bao, dong_co, hoi_thoai, kho, luot, nguoi, nhat_ky, soat, tai_lieu
from ..duong import ai, bo, can
from ..loi import Loi
from ..xung_ho import anh
from . import bang_viec, cong_su

# phong.truong: chuyên gia hợp nhất câu không gọi ai, chia và ghép việc; trống là Zero. cach: gọi vài người thì cung_luc hay lan_luot. phong_nguoi, phong_con nằm ở cong_su.py.
# phong_viec.trang_thai: cho | lam | gop | hoi (có phần cần người quyết) | nghiem_thu | xong | bo | loi. loi_them: lời dặn lúc bấm Làm lại. nghi: người kiểm còn ngờ gì ở bản ghép.
# phong_phan.trang_thai: cho | dang | kiem | dat | chua_dat. can: các phần phải xong trước, JSON số thứ tự. lan: đã làm lại mấy lần. nhan_xet: lời người kiểm.
BANG = ["""
    CREATE TABLE phong(ma TEXT PRIMARY KEY, muc_dich TEXT NOT NULL DEFAULT '', truong TEXT NOT NULL DEFAULT '', cach TEXT NOT NULL DEFAULT 'cung_luc', nguoi TEXT NOT NULL, bo_luc TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE TABLE phong_cg(phong TEXT NOT NULL, chuyen_gia TEXT NOT NULL, PRIMARY KEY(phong, chuyen_gia));
    CREATE TABLE phong_viec(ma TEXT PRIMARY KEY, phong TEXT NOT NULL, nguoi TEXT NOT NULL, de TEXT NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'cho', loi TEXT NOT NULL DEFAULT '', loi_them TEXT NOT NULL DEFAULT '',
        ket TEXT NOT NULL DEFAULT '', ket_tin TEXT NOT NULL DEFAULT '', nghi TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL, xong_luc TEXT NOT NULL DEFAULT '');
    CREATE INDEX phong_viec_theo_phong ON phong_viec(phong);
    CREATE TABLE phong_phan(ma TEXT PRIMARY KEY, viec TEXT NOT NULL, so INTEGER NOT NULL, chuyen_gia TEXT NOT NULL, giao TEXT NOT NULL, tieu_chi TEXT NOT NULL, can TEXT NOT NULL DEFAULT '[]',
        trang_thai TEXT NOT NULL DEFAULT 'cho', lan INTEGER NOT NULL DEFAULT 0, tin TEXT NOT NULL DEFAULT '', phieu TEXT NOT NULL DEFAULT '', nhan_xet TEXT NOT NULL DEFAULT '');
    CREATE INDEX phong_phan_theo_viec ON phong_phan(viec)"""]
LAM_LAI, TRAN_PHAN = 2, 6
KHUON_CHIA = {"type": "object", "required": ["phan"], "properties": {"phan": {"type": "array", "minItems": 1, "maxItems": TRAN_PHAN, "items": {"type": "object", "required": ["nguoi", "giao", "tieu_chi", "can"], "properties": {
    "nguoi": {"type": "string", "description": "Tên người nhận, đúng như danh sách."},
    "giao": {"type": "string", "description": "Lời giao đủ để người chưa đọc gì cũng làm được: mục tiêu, tệp hay dữ liệu nào, kết quả phải có gì, không làm gì."},
    "tieu_chi": {"type": "string", "description": "Hai tới bốn điều kiểm được từ kết quả để biết phần này đạt, mỗi điều một dòng. Không ghi điều chung chung như rõ ràng, chuyên nghiệp."},
    "can": {"type": "array", "items": {"type": "integer"}, "description": "Số thứ tự (từ 1) các phần phải xong trước vì phần này dùng kết quả của chúng. Độc lập thì để trống."}}}}}}
LOI_CHIA = ("Bạn là trưởng nhóm, chia một việc cho đúng người trong phòng. Ít phần nhất mà vẫn đúng nghề: một người làm gọn được thì một phần. Mỗi phần một người, mỗi người chịu trọn kết quả phần mình. Không chia phần chỉ để kiểm hay ghép, "
            "việc đó hệ thống tự làm. Phần dùng số của phần khác thì ghi ở `can`, đừng để hai người tính cùng một số. Chỉ nhắc tệp, số liệu có thật trong đề bài và danh sách; người dùng chưa cho biết điều gì thì tiêu chí yêu cầu nói rõ là chưa có. Tiếng Việt có dấu.")
LOI_KIEM = ("Bạn kiểm độc lập một phần việc trước khi người khác dùng nó. Bạn không phải người làm. Chấm theo từng tiêu chí, chỉ dựa vào bằng chứng đưa ra. dat=false khi: một tiêu chí chưa đạt; con số, tên, ngày không khớp kết quả các bước, hay không bước nào cho biết; "
            "nói đã làm mà không có bước nào cho thấy; các phiếu nói khác nhau về cùng một điều mà không được giải thích. Dữ liệu gốc không có và bài làm đã nói rõ là không có thì không tính là lỗi. Không bắt lỗi văn phong, không đòi thêm ngoài tiêu chí. "
            "vi_sao: chưa đạt thì chỉ đúng chỗ sai và phải sửa thành gì, để người làm sửa được ngay; đạt thì một câu ngắn. Tiếng Việt có dấu, không dùng gạch dài.")
KHUON_LAI = {"type": "object", "required": ["phan"], "properties": {"phan": {"type": "array", "items": {"type": "integer"}, "description": "Số thứ tự các phần phải làm lại. Chỉ cần ghép lại hay viết lại lời thì để trống."}}}
LOI_LAI = "Người nghiệm thu chưa nhận kết quả và để lại lời dặn. Cho biết phần nào phải làm lại để đúng lời dặn. Chọn ít phần nhất."
XONG, DUNG_LAI, DANG = ("xong", "bo"), ("hoi", "nghiem_thu", "loi"), ("cho", "lam", "gop")
_chay: dict[tuple[str, str], asyncio.Task] = {}  # (bộ não, phòng) đang có việc chạy
_dang_tat = False


class _Tat(Exception):
    """Zero đang tắt: để nguyên sổ, lần mở sau làm tiếp."""


# ---------- phòng ----------
def lay(bo_nao: str, nguoi_: str, ma: str) -> dict:
    p = kho.mot(bo_nao, "SELECT p.*, h.ten FROM phong p JOIN hoi_thoai h ON h.ma=p.ma JOIN phong_nguoi n ON n.phong=p.ma WHERE p.ma=? AND n.nguoi=? AND (p.bo_luc='' OR p.nguoi=n.nguoi)", ma, nguoi_)
    if not p:
        raise Loi(f"Không có team này, hoặc {anh(nguoi_)} chưa được mời.", ma=404)
    return p


def chuyen_gia(bo_nao: str, ma: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT c.* FROM phong_cg p JOIN chuyen_gia c ON c.ma=p.chuyen_gia WHERE p.phong=? AND c.bo=0 ORDER BY p.rowid", ma)


def thanh_vien(bo_nao: str, ma: str) -> list[dict]:
    ten = {n["ma"]: n["ten"] for n in nguoi.danh_sach()}
    return [{"ma": h["nguoi"], "ten": ten[h["nguoi"]]} for h in kho.doc(bo_nao, "SELECT nguoi FROM phong_nguoi WHERE phong=? ORDER BY luc, rowid", ma) if h["nguoi"] in ten]


def truong(bo_nao: str, p: dict) -> str:
    """Mã người hợp nhất, trống là Zero. Người đó đã rời phòng thì Zero thay."""
    return p["truong"] if any(c["ma"] == p["truong"] for c in chuyen_gia(bo_nao, p["ma"])) else ""


def ai_tra_loi(bo_nao: str, ma: str, chu: str) -> tuple[list[str], bool]:
    """Ai trả lời câu này trong phòng: những người được gọi @tên, không gọi ai thì một người hợp nhất. Kèm: trả lời lần lượt hay cùng lúc."""
    p = kho.mot(bo_nao, "SELECT * FROM phong WHERE ma=?", ma)
    goi = list(dict.fromkeys(c["ma"] for _, c in cong_su.goi_ten(chu, chuyen_gia(bo_nao, ma))))
    return goi or [truong(bo_nao, p)], p["cach"] == "lan_luot"


def loi_phong(l) -> str:
    """Đoạn lời dẫn cho lượt trong phòng, hay cho một phần việc của phòng."""
    p = kho.mot(l.bo_nao, "SELECT p.*, h.ten FROM phong p JOIN hoi_thoai h ON h.ma=p.ma WHERE p.ma=?", l.phong)
    ds = "\n".join(f"- {c['ten']}: {c['mo_ta']}" for c in chuyen_gia(l.bo_nao, l.phong) if c["ma"] != l.chuyen_gia)
    nguoi_ = ", ".join(n["ten"] for n in thanh_vien(l.bo_nao, l.phong))
    ra = f"\n## Phòng {p['ten']}\n{p['muc_dich']}\nNgười trong phòng: {nguoi_}. Chuyên gia khác trong phòng:\n{ds or '(không có ai)'}\n"
    if l.chung:
        ra += f"Mọi người trong phòng đều đọc được câu trả lời, nên không nêu chuyện riêng của ai. {l.nguoi['ten']} đang hỏi.\n"
    if l.hoi_thoai == l.phong:
        ra += ("Câu này gọi đích danh bạn: trả lời phần của bạn, theo nghề của bạn. Người khác cũng được gọi thì họ tự trả lời, đừng nói thay.\n" if l.vet.get("goi") else
               "Câu này không gọi ai, nên bạn trả lời thay cả phòng, một câu trả lời duy nhất. Cần đúng nghề của ai thì nhờ họ bằng `nho_chuyen_gia`, rồi hợp nhất, chỗ các phiếu khác nhau thì nói rõ.\n")
    return ra


# ---------- việc của phòng ----------
def cac_phan(bo_nao: str, viec: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT * FROM phong_phan WHERE viec=? ORDER BY so", viec)


def _ten_nguoi(bo_nao: str, ma: str) -> str:
    return cong_su.ten(bo_nao, ma) or "Zero"


def _ten_viec(de: str) -> str:
    return hoi_thoai.ten_tu_cau(de)


def chay(bo_nao: str, phong: str) -> None:
    """Mở máy làm việc của phòng nếu chưa chạy. Mỗi phòng làm từng việc một, theo thứ tự giao."""
    if (bo_nao, phong) in _chay or _dang_tat:
        return
    viec = _chay[(bo_nao, phong)] = asyncio.create_task(_chay_phong(bo_nao, phong))

    def xong(_) -> None:
        if _chay.get((bo_nao, phong)) is viec:
            del _chay[(bo_nao, phong)]
            if not viec.cancelled() and _ke_tiep(bo_nao, phong) and not viec.exception():
                chay(bo_nao, phong)  # có việc vừa giao đúng lúc máy dừng
    viec.add_done_callback(xong)


def _ke_tiep(bo_nao: str, phong: str) -> dict | None:
    return kho.mot(bo_nao, "SELECT * FROM phong_viec WHERE phong=? AND trang_thai IN ('cho','lam','gop') ORDER BY rowid LIMIT 1", phong) if not _dang_tat and not bang_viec.dang_tat(bo_nao) else None


async def _chay_phong(bo_nao: str, phong: str) -> None:
    while v := _ke_tiep(bo_nao, phong):
        try:
            await {"cho": _chia, "lam": _lam, "gop": _gop}[v["trang_thai"]](bo_nao, v)
        except _Tat:
            return
        except Exception as e:
            if not isinstance(e, Loi):
                nhat_ky.log.exception("Việc của phòng %s hỏng", phong)
            loi = f"{e.loi} {e.cach_sua or ''}".strip() if isinstance(e, Loi) else f"Zero gặp lỗi ({type(e).__name__})."
            _dat(bo_nao, v, "loi", loi=loi)
            _bao(bo_nao, v, "hong", "chưa làm được", loi)


def _dat(bo_nao: str, v: dict, trang_thai: str, **cot) -> None:
    kho.ghi(bo_nao, f"UPDATE phong_viec SET trang_thai=?{''.join(f', {c}=?' for c in cot)} WHERE ma=? AND trang_thai<>'bo'", trang_thai, *cot.values(), v["ma"])


def _bao(bo_nao: str, v: dict, loai: str, sao: str, chu: str) -> None:
    ten = kho.mot(bo_nao, "SELECT ten FROM hoi_thoai WHERE ma=?", v["phong"])["ten"]
    bao.gui(bo_nao, v["nguoi"], loai, f"{ten if ten.lower().startswith('team ') else 'Team ' + ten}: {_ten_viec(v['de'])} {sao}", bang_viec.tom_tat(chu, 300), hoi_thoai=v["phong"], viec=v["ma"])


async def _chia(bo_nao: str, v: dict) -> None:
    p, ds = kho.mot(bo_nao, "SELECT p.*, h.ten FROM phong p JOIN hoi_thoai h ON h.ma=p.ma WHERE p.ma=?", v["phong"]), chuyen_gia(bo_nao, v["phong"])
    ten = {kho.bo_dau(c["ten"]): c["ma"] for c in ds} | {"zero": ""}
    tep = [t.relative_to(kho.thu_muc_tep(bo_nao)).as_posix() for t in sorted((kho.Path(t.path) for t in kho.cac_tep(kho.thu_muc_tep(bo_nao))), key=lambda t: -t.stat().st_mtime)[:80]]
    vai = cong_su.lay(bo_nao, truong(bo_nao, p))
    de = "\n\n".join([f"# Phòng\n{p['ten']}. {p['muc_dich']}", "# Người trong phòng\n" + "\n".join(f"- {c['ten']}: {c['mo_ta']}" for c in ds) + "\n- Zero: việc chung không thuộc nghề của ai ở trên",
                      f"# Cách làm việc của bạn\n{vai['vai'][:4000] if vai else 'Trưởng nhóm chung.'}", f"# Tài liệu của phòng\n{tai_lieu.ke(bo_nao, p['ma']) or '(chưa có)'}", f"# Tệp trong bộ não, mới trước\n{chr(10).join(tep) or '(chưa có)'}",
                      f"# Vừa nói trong phòng\n{hoi_thoai.ke_lai(bo_nao, p['ma'])[-4000:] or '(chưa có)'}", f"# Việc cần chia\n{v['de']}"])
    loi = ""
    for _ in range(2):
        ra = (await dong_co.hoi_json(de + loi, LOI_CHIA, KHUON_CHIA, kho.goc, bo_nao=bo_nao))["phan"][:TRAN_PHAN]
        sai = [f"Không có ai tên {x['nguoi']}." for x in ra if kho.bo_dau(x["nguoi"].strip()) not in ten] + [f"Phần {i} chỉ được cần các phần trước nó." for i, x in enumerate(ra, 1) if any(not 0 < c < i for c in x["can"])]
        if not sai and ra:
            break
        loi = "\n\n# Lần chia trước chưa dùng được, chia lại\n" + ("\n".join(sai) or "Chưa có phần nào.")
    else:
        raise Loi("Chưa chia được việc này. " + " ".join(sai), "Sửa lời giao cho rõ hơn rồi giao lại.")
    with kho.mo(bo_nao) as con:
        con.execute("DELETE FROM phong_phan WHERE viec=?", (v["ma"],))
        con.executemany("INSERT INTO phong_phan(ma, viec, so, chuyen_gia, giao, tieu_chi, can) VALUES(?,?,?,?,?,?,?)",
                        [(kho.ma_moi(), v["ma"], i, ten[kho.bo_dau(x["nguoi"].strip())], x["giao"].strip(), x["tieu_chi"].strip(), json.dumps(sorted(set(x["can"])))) for i, x in enumerate(ra, 1)])
        con.execute("UPDATE phong_viec SET trang_thai='lam' WHERE ma=? AND trang_thai='cho'", (v["ma"],))


async def _lam(bo_nao: str, v: dict) -> None:
    while True:
        ps = cac_phan(bo_nao, v["ma"])
        xong = {p["so"] for p in ps if p["trang_thai"] == "dat"}
        san = [p for p in ps if p["trang_thai"] in ("cho", "dang", "kiem") and set(json.loads(p["can"])) <= xong]
        if not san:
            break
        kq = await asyncio.gather(*(_mot_phan(bo_nao, v, p, ps) for p in san), return_exceptions=True)  # một phần hỏng thì các phần cùng đợt vẫn làm cho xong
        if hong := next((e for e in kq if isinstance(e, BaseException)), None):
            raise hong
    if ket := [p for p in ps if p["trang_thai"] == "chua_dat"]:
        _dat(bo_nao, v, "hoi")
        _bao(bo_nao, v, "can_quyet", f"có phần cần {anh(v['nguoi'])} quyết", f"{_ten_nguoi(bo_nao, ket[0]['chuyen_gia'])}: {ket[0]['nhan_xet']}")
    else:
        _dat(bo_nao, v, "gop")


def _sua_phan(bo_nao: str, p: dict, **cot) -> None:
    kho.sua(bo_nao, "phong_phan", p["ma"], **cot)
    p |= cot


def _nguoi_giao(v: dict) -> dict:
    if n := nguoi.theo_ma(v["nguoi"]):
        return n
    raise Loi("Người giao việc này không còn dùng Zero nữa.", "Giao lại việc bằng tên người khác.")


async def _giao(bo_nao: str, v: dict, cg: str, viec: str, kem: str, ten: str, ke=None) -> dict:
    t = await luot.giao(bo_nao, _nguoi_giao(v), viec, chuyen_gia=cg, kem=kem, ten=ten, phong=v["phong"], ke=ke)
    if _dang_tat or t["loi"] == luot.BI_TAT:
        raise _Tat
    return t


async def _mot_phan(bo_nao: str, v: dict, p: dict, ps: list[dict]) -> None:
    """Làm một phần tới khi người kiểm cho đạt, làm lại nhiều nhất hai lần, vẫn chưa đạt thì để người quyết."""
    ten = _ten_nguoi(bo_nao, p["chuyen_gia"])
    if p["trang_thai"] == "dang":  # việc dài còn dở từ trước lúc tắt máy: đợi chính nó chạy tiếp
        while kho.mot(bo_nao, "SELECT trang_thai FROM tin WHERE ma=?", p["tin"])["trang_thai"] == "dang":
            await asyncio.sleep(1)
        _doc_lai(bo_nao, p)
    while True:
        if p["trang_thai"] == "cho":
            truoc = "\n\n".join(x["phieu"] for x in ps if x["so"] in json.loads(p["can"]))
            kem = (f"[Kết quả của các phần làm trước, dùng số ở đây, thấy sai thì nói rõ:\n{truoc}]\n\n" if truoc else "") + (
                f"[Phần này đã làm mà chưa xong hoặc chưa đạt. Bài và các bước lần trước:\n{p['phieu']}\nNgười kiểm nói: {p['nhan_xet'] or 'bị đứt giữa chừng.'}\nSửa đúng chỗ đó, giữ phần đã đúng. Bước đã gửi đi hay đã ghi xong thì không làm lại.]\n\n" if p["phieu"] else "")
            _sua_phan(bo_nao, p, trang_thai="dang")
            t = await _giao(bo_nao, v, p["chuyen_gia"], f"{p['giao']}\n\nPhần này đạt khi:\n{p['tieu_chi']}", f"[Việc chung của phòng, để hiểu ngữ cảnh, chỉ làm phần của bạn: {v['de']}]\n\n" + kem, f"{_ten_viec(v['de'])}: phần {p['so']}",
                            ke=lambda l: _sua_phan(bo_nao, p, tin=l.ma))
            _sua_phan(bo_nao, p, phieu=luot.phieu(t, ten), trang_thai="kiem")
        dat, vi_sao = await _kiem(bo_nao, v, p["giao"], p["tieu_chi"], p["tin"])
        if dat:
            return _sua_phan(bo_nao, p, trang_thai="dat", nhan_xet=vi_sao)
        if p["lan"] >= LAM_LAI:
            return _sua_phan(bo_nao, p, trang_thai="chua_dat", nhan_xet=vi_sao)
        _sua_phan(bo_nao, p, trang_thai="cho", lan=p["lan"] + 1, nhan_xet=vi_sao)


async def _kiem(bo_nao: str, v: dict, giao: str, tieu_chi: str, ma_tin: str, them: str = "") -> tuple[bool, str]:
    """Người kiểm riêng, model khác với người làm."""
    t = kho.mot(bo_nao, "SELECT * FROM tin WHERE ma=?", ma_tin)
    if t["trang_thai"] != "xong":
        return False, t["loi"] or "Phần này bị dừng giữa chừng."
    model = json.loads(t["vet"]).get("model")
    kq = await dong_co.hoi_json("\n\n".join([f"# Việc chung của phòng\n{v['de']}", f"# Phần được giao\n{giao}", f"# Tiêu chí\n{tieu_chi}", f"# Các bước đã chạy thật và kết quả\n{bang_chung(json.loads(t['cac_buoc']))}{them}",
                                             f"# Bài làm cần kiểm\n{t['chu']}"]), LOI_KIEM, soat.KHUON, kho.goc, dong_co.model_khac(model), bo_nao=bo_nao, tru=model or "")
    return bool(kq["dat"]), kq["vi_sao"]


def bang_chung(buoc: list[dict], tran: int = 30_000) -> str:
    moi = tran // max(len(buoc), 1)
    return "\n".join(f"- {b['nhan']} [{'xong' if b['trang_thai'] == 'xong' else 'KHÔNG xong'}] gửi: {soat.gon(json.dumps(b['tham_so'], ensure_ascii=False), 1500)}\n  kết quả: {soat.gon(str(b['ket_qua']), moi)}" for b in buoc) or "(không chạy bước nào)"


async def _gop(bo_nao: str, v: dict) -> None:
    ps, p = cac_phan(bo_nao, v["ma"]), kho.mot(bo_nao, "SELECT * FROM phong WHERE ma=?", v["phong"])
    if len(ps) == 1 and not v["loi_them"]:
        ket, tin, nghi = kho.mot(bo_nao, "SELECT chu FROM tin WHERE ma=?", ps[0]["tin"])["chu"], ps[0]["tin"], ""
    else:
        phieu, truoc, nghi = "\n\n".join(x["phieu"] for x in ps), v["ket"], v["loi_them"]
        for _ in range(2):
            kem = f"[Phiếu của từng người:\n{phieu}]\n\n" + (f"[Bản ghép trước:\n{truoc}\nChưa được vì: {nghi}]\n\n" if truoc and nghi else f"[Lời dặn thêm: {nghi}]\n\n" if nghi else "")
            t = await _giao(bo_nao, v, truong(bo_nao, p), "Ghép các phiếu trên thành một kết quả trọn vẹn cho việc dưới đây, để người dùng nhận và dùng được ngay. Số và tên lấy đúng từ phiếu, hai phiếu nói khác nhau thì mở nguồn ra xem rồi mới chọn, và nói rõ. "
                            f"Không làm lại phần đã xong, không gửi hay đăng gì thêm.\n\nViệc: {v['de']}", kem, f"{_ten_viec(v['de'])}: ghép lại")
            ket, tin = t["chu"], t["ma"]
            dat, nghi = await _kiem(bo_nao, v, "Ghép các phiếu thành một kết quả trọn vẹn.", "Đủ mọi phần được hỏi.\nSố, tên, ngày khớp các phiếu.\nHai phiếu nói khác nhau thì phải nói rõ chọn bên nào, vì sao." + (f"\nĐúng lời dặn thêm: {v['loi_them']}" if v["loi_them"] else ""),
                                    tin, f"\n\n# Phiếu của từng người\n{soat.gon(phieu, 30_000)}")
            if dat:
                nghi = ""
                break
            truoc = ket
    if not ket.strip():
        raise Loi("Chưa ghép được kết quả.", "Bấm Thử lại.")
    _dat(bo_nao, v, "nghiem_thu", ket=ket, ket_tin=tin, nghi=nghi)
    _bao(bo_nao, v, "can_quyet", f"xong, đợi {anh(v['nguoi'])} nghiệm thu", ket)


def _doc_lai(bo_nao: str, p: dict) -> None:
    """Phần đang làm thì Zero tắt: đã trả lời xong thì đi kiểm, bị đứt thì làm lại kèm các bước đã chạy."""
    t = kho.mot(bo_nao, "SELECT * FROM tin WHERE ma=?", p["tin"])
    if t and t["trang_thai"] == "dang":
        return
    xong = bool(t) and t["trang_thai"] == "xong"
    _sua_phan(bo_nao, p, trang_thai="kiem" if xong else "cho", phieu=luot.phieu(hoi_thoai.tin_ra(bo_nao, t)[0], _ten_nguoi(bo_nao, p["chuyen_gia"])) if t else p["phieu"])


async def mo_lai() -> None:
    """Lúc Zero mở: làm tiếp các việc đang dở, phần đã đạt giữ nguyên."""
    for b in kho.moi_bo_nao():
        for p in kho.doc(b, "SELECT * FROM phong_phan WHERE trang_thai='dang'"):
            _doc_lai(b, p)
        chay_het(b)


def chay_het(bo_nao: str) -> None:
    for h in kho.doc(bo_nao, "SELECT DISTINCT v.phong FROM phong_viec v JOIN phong p ON p.ma=v.phong WHERE v.trang_thai IN ('cho','lam','gop') AND p.bo_luc=''"):
        chay(bo_nao, h["phong"])


async def chay_nen() -> None:
    global _dang_tat
    _dang_tat = False
    await mo_lai()
    try:
        await asyncio.Event().wait()
    finally:
        _dang_tat = True
        for t in list(_chay.values()):
            t.cancel()


# ---------- trang Team ----------
router = APIRouter(prefix="/api/team")


def _nguoi_trong(b: str) -> list[dict]:
    """Người dùng chung bộ não này, để mời."""
    co = {v["nguoi"] for v in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=?", b)}
    return [{"ma": n["ma"], "ten": n["ten"]} for n in nguoi.danh_sach() if n["ma"] in co]


def _ra(b: str, p: dict, n: dict) -> dict:
    cg, tv = chuyen_gia(b, p["ma"]), thanh_vien(b, p["ma"])
    can = kho.mot(b, f"SELECT count(*) n FROM phong_viec WHERE phong=? AND trang_thai IN ({','.join('?' * len(DUNG_LAI))})", p["ma"], *DUNG_LAI)["n"]
    gan = kho.mot(b, "SELECT de, trang_thai, luc, xong_luc FROM phong_viec WHERE phong=? AND trang_thai<>'bo' ORDER BY rowid DESC LIMIT 1", p["ma"])
    return {"gan": gan and {"ten": _ten_viec(gan["de"]), "trang_thai": gan["trang_thai"], "luc": gan["xong_luc"] or gan["luc"]}, **{k: p[k] for k in ("ma", "ten", "muc_dich", "cach", "bo_luc")}, "truong": truong(b, p), "chuyen_gia": [cong_su.gon(b, c["ma"]) for c in cg], "nguoi": tv, "cua_toi": p["nguoi"] == n["ma"], "can": can, "dang": (b, p["ma"]) in _chay, "tat": bang_viec.dang_tat(b)}


def _ghi(b: str, n: dict, d: dict, p: dict | None) -> str:
    """Tạo hay sửa phòng. Chỉ thay những phần có trong `d`."""
    ten = str(d.get("ten", p["ten"] if p else "")).strip()[:80]
    if not ten:
        raise Loi("Team chưa có tên.")
    cg = [c["ma"] for c in chuyen_gia(b, p["ma"])] if p and "chuyen_gia" not in d else [c for c in d.get("chuyen_gia") or [] if (h := cong_su.lay(b, c)) and not h["bo"] and not h["cho"]]
    if not cg:
        raise Loi("Team cần ít nhất một chuyên gia.")
    ma = p["ma"] if p else hoi_thoai.tao(b, n["ma"], loai="team", ten=ten)
    cot = {"muc_dich": str(d.get("muc_dich", p["muc_dich"] if p else "")).strip()[:600], "truong": t if (t := d.get("truong", p["truong"] if p else "")) in cg else "", "cach": "lan_luot" if d.get("cach", p["cach"] if p else "") == "lan_luot" else "cung_luc"}
    if p:
        kho.sua(b, "hoi_thoai", ma, ten=ten)
        kho.sua(b, "phong", ma, **cot)
    else:
        kho.them(b, "phong", ma=ma, nguoi=n["ma"], luc=kho.bay_gio(), **cot)
        kho.them(b, "phong_nguoi", phong=ma, nguoi=n["ma"], luc=kho.bay_gio())
    kho.ghi(b, "DELETE FROM phong_cg WHERE phong=?", ma)
    for c in dict.fromkeys(cg):
        kho.them(b, "phong_cg", phong=ma, chuyen_gia=c)
    if "nguoi" in d:
        duoc = {x["ma"] for x in _nguoi_trong(b)}
        moi = {x for x in d["nguoi"] or [] if x in duoc} | {n["ma"]}
        cu = {x["ma"] for x in thanh_vien(b, ma)}
        for x in cu - moi:
            kho.ghi(b, "DELETE FROM phong_nguoi WHERE phong=? AND nguoi=?", ma, x)
        for x in moi - cu:
            kho.them(b, "phong_nguoi", phong=ma, nguoi=x, luc=kho.bay_gio())
            bao.gui(b, x, "ket_qua", f"{n['ten']} mời {anh(x)} vào {ten if ten.lower().startswith('team ') else 'team ' + ten}", cot["muc_dich"] or "Mở trang Team để vào.", hoi_thoai=ma)
    return ma


@router.get("")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    ds = kho.doc(b, "SELECT p.*, h.ten, h.luc luc_noi FROM phong p JOIN hoi_thoai h ON h.ma=p.ma JOIN phong_nguoi x ON x.phong=p.ma WHERE x.nguoi=? ORDER BY h.luc DESC", n["ma"])
    return {"ds": [{**_ra(b, p, n), "luc": p["luc_noi"]} for p in ds if not p["bo_luc"]], "rac": [_ra(b, p, n) for p in ds if p["bo_luc"] and p["nguoi"] == n["ma"]], "nguoi": [x for x in _nguoi_trong(b) if x["ma"] != n["ma"]],
            "chuyen_gia": [{**cong_su.gon(b, c["ma"]), "mo_ta": c["mo_ta"]} for c in cong_su.danh_sach(b)], "quan_ly": cong_su.la_quan_ly(b, n)}


@router.post("")
def _tao(than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return _ra(b, lay(b, n["ma"], _ghi(b, n, than, None)), n)


@router.post("/nhap")
def _nhap(tep: dict = can(), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    """Chuyên gia nào đã có y hệt thì dùng lại, còn lại thêm mới."""
    if tep.get("loai") != "team" or not isinstance(tep.get("chuyen_gia"), list):
        raise Loi("Tệp này không phải tệp Team của Zero.")
    ma = {}
    for d in tep["chuyen_gia"][:20]:
        cu = cong_su.tim(b, str(d.get("ten") or ""))
        ma[d.get("ten")] = cu["ma"] if cu and cu["vai"] == str(d.get("vai") or "").strip() else cong_su.nhap(b, n, d)["ma"]
    return _tao({"ten": tep.get("ten"), "muc_dich": tep.get("muc_dich") or "", "cach": tep.get("cach"), "chuyen_gia": list(ma.values()), "truong": ma.get(tep.get("truong"), "")}, n, b)


@router.get("/{ma}")
def _mot(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return _ra(b, lay(b, n["ma"], ma), n)


def _cua(b: str, n: dict, ma: str) -> dict:
    p = lay(b, n["ma"], ma)
    if p["nguoi"] != n["ma"]:
        raise Loi("Chỉ người lập team làm được việc này.", ma=403)
    return p


@router.patch("/{ma}")
def _sua(ma: str, than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    _ghi(b, n, than, _cua(b, n, ma))
    return _mot(ma, n, b)


@router.delete("/{ma}")
async def _bo(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    _cua(b, n, ma)
    kho.sua(b, "phong", ma, bo_luc=kho.bay_gio())
    if t := _chay.get((b, ma)):
        t.cancel()
    return {}


@router.post("/{ma}/lay-lai")
async def _lay_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    _cua(b, n, ma)
    kho.sua(b, "phong", ma, bo_luc="")
    kho.ghi(b, "UPDATE phong_phan SET trang_thai='cho' WHERE trang_thai='dang' AND viec IN (SELECT ma FROM phong_viec WHERE phong=?)", ma)
    chay(b, ma)
    return {}


@router.get("/{ma}/xuat")
def _xuat(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    p = lay(b, n["ma"], ma)
    return {"loai": "team", "ten": p["ten"], "muc_dich": p["muc_dich"], "cach": p["cach"], "truong": cong_su.ten(b, truong(b, p)), "chuyen_gia": [cong_su.xuat(c) for c in chuyen_gia(b, ma)]}


# ---------- tài liệu, bài học, trí nhớ chung của phòng ----------
@router.get("/{ma}/rieng")
def _rieng(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    lay(b, n["ma"], ma)
    return cong_su.xem_rieng(b, ma, ma)


@router.post("/{ma}/tai-lieu")
def _them_tai_lieu(ma: str, duong: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    lay(b, n["ma"], ma)
    tai_lieu.them(b, ma, duong)
    return tai_lieu.cac(b, ma)


@router.post("/{ma}/tai-lieu/bo")
def _bo_tai_lieu(ma: str, duong: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    lay(b, n["ma"], ma)
    tai_lieu.bo(b, ma, duong)
    return tai_lieu.cac(b, ma)


# ---------- bấm trên việc ----------
def _lay_viec(b: str, n: dict, ma: str) -> dict:
    v = kho.mot(b, "SELECT * FROM phong_viec WHERE ma=?", ma)
    if not v:
        raise Loi("Không có việc này.", ma=404)
    lay(b, n["ma"], v["phong"])
    return v


def _viec_ra(b: str, v: dict, ten: dict) -> dict:
    ps = [{**{k: p[k] for k in ("so", "giao", "tieu_chi", "trang_thai", "lan", "tin", "nhan_xet")}, "can": json.loads(p["can"]), **(cong_su.gon(b, p["chuyen_gia"]) or {"ma": "", "ten": "Zero", "anh": ""}),
           "hoi_thoai": (kho.mot(b, "SELECT hoi_thoai FROM tin WHERE ma=?", p["tin"]) or {"hoi_thoai": ""})["hoi_thoai"]} for p in cac_phan(b, v["ma"])]
    return {**{k: v[k] for k in ("ma", "de", "trang_thai", "loi", "ket", "nghi", "luc", "xong_luc")}, "ten": _ten_viec(v["de"]), "ai": ten.get(v["nguoi"], ""), "phan": ps}


def viec_cua(b: str, nguoi_: str, *trang_thai: str) -> list[dict]:
    """Việc người này đã giao cho các team mình còn ở, mới nhất trước, cho trang Việc."""
    return [{**_viec_ra(b, v, {}), "phong": v["phong"], "ten_team": v["ten_team"]} for v in kho.doc(b, f"""SELECT v.*, h.ten ten_team FROM phong_viec v JOIN phong p ON p.ma=v.phong JOIN hoi_thoai h ON h.ma=p.ma
        JOIN phong_nguoi n ON n.phong=p.ma AND n.nguoi=v.nguoi WHERE v.nguoi=? AND p.bo_luc='' AND v.trang_thai IN ({','.join('?' * len(trang_thai))}) ORDER BY v.rowid DESC LIMIT 30""", nguoi_, *trang_thai)]


@router.get("/{ma}/viec")
def _ds_viec(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    lay(b, n["ma"], ma)
    ten = {x["ma"]: x["ten"] for x in nguoi.danh_sach()}
    return [_viec_ra(b, v, ten) for v in kho.doc(b, "SELECT * FROM phong_viec WHERE phong=? AND trang_thai<>'bo' ORDER BY rowid DESC LIMIT 50", ma)]


@router.post("/{ma}/viec")
async def _giao_viec(ma: str, de: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    return {"ma": giao_viec(b, n["ma"], ma, de)}


def giao_viec(b: str, nguoi_: str, ma: str, de: str) -> str:
    lay(b, nguoi_, ma)
    if not de.strip():
        raise Loi("Chưa viết việc cần làm.")
    kho.them(b, "phong_viec", ma=(v := kho.ma_moi()), phong=ma, nguoi=nguoi_, de=de.strip(), luc=kho.bay_gio())
    chay(b, ma)
    return v


def tim(bo_nao: str, nguoi_: str, ten: str) -> str:
    """Mã phòng theo tên, trong các phòng người này ở."""
    ds = kho.doc(bo_nao, "SELECT p.ma, h.ten FROM phong p JOIN hoi_thoai h ON h.ma=p.ma JOIN phong_nguoi n ON n.phong=p.ma WHERE n.nguoi=? AND p.bo_luc=''", nguoi_)
    ma = next((p["ma"] for p in ds if ten == p["ma"] or kho.bo_dau(ten.strip()) == kho.bo_dau(p["ten"])), "")
    if not ma:
        raise Loi(f"Không có team {ten}. Đang có: {', '.join(p['ten'] for p in ds) or 'chưa có team nào'}.")
    return ma


def _phai(v: dict, *trang_thai: str) -> None:
    if v["trang_thai"] not in trang_thai:
        raise Loi("Việc này đã sang bước khác rồi.", "Mở lại trang để xem.", 409)


@router.post("/viec/{ma}/nhan")
def _nhan(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Nghiệm thu: kết quả vào chat của phòng, để câu sau còn nhắc tới được."""
    v = _lay_viec(b, n, ma)
    if not kho.ghi(b, "UPDATE phong_viec SET trang_thai='xong', xong_luc=? WHERE ma=? AND trang_thai='nghiem_thu'", kho.bay_gio(), ma):
        _phai(v)
    p = lay(b, n["ma"], v["phong"])
    phan = [{"ma": x["ma"], "ten": x["ten"], "anh": x["anh"], "giao": x["giao"], "hoi_thoai": x["hoi_thoai"], "tin": x["tin"], "trang_thai": "xong"} for x in _viec_ra(b, v, {})["phan"]]
    hoi = hoi_thoai.them_tin(b, v["phong"], "nguoi", f"Giao cả team: {v['de']}", vet={"nguoi": v["nguoi"]})
    dap = hoi_thoai.them_tin(b, v["phong"], "zero", tra_loi_cho=hoi["ma"], vet={**({"ai": t} if (t := truong(b, p)) else {}), "mang": {"cong_su": phan}})
    kho.sua(b, "tin", dap["ma"], chu=v["ket"], trang_thai="xong")
    return {"tin": dap["ma"]}


@router.post("/viec/{ma}/lam-lai")
async def _lam_lai(ma: str, loi: str = Body("", embed=True), n: dict = Depends(ai), b: str = Depends(bo)):
    """Chưa nhận thì kèm lời dặn, chọn phần phải làm lại rồi ghép lại. Việc hỏng thì làm tiếp từ chỗ hỏng."""
    v, ps = _lay_viec(b, n, ma), cac_phan(b, ma)
    _phai(v, "nghiem_thu", "loi")
    if v["trang_thai"] == "loi":
        kho.ghi(b, "UPDATE phong_phan SET trang_thai='cho' WHERE viec=? AND trang_thai='dang'", ma)
        _dat(b, v, "cho" if not ps else "lam", loi="")
        chay(b, v["phong"])
        return {}
    if not loi.strip():
        raise Loi("Nói rõ chỗ nào cần làm lại.")
    ra = await dong_co.hoi_json(f"# Việc\n{v['de']}\n\n# Các phần\n" + "\n".join(f"{p['so']}. {_ten_nguoi(b, p['chuyen_gia'])}: {p['giao']}" for p in ps) + f"\n\n# Kết quả đang có\n{v['ket'][:8000]}\n\n# Lời dặn của người nghiệm thu\n{loi}",
                                LOI_LAI, KHUON_LAI, kho.goc, bo_nao=b)
    lai = {int(x) for x in ra["phan"]}
    for p in ps:  # phần dùng số của phần làm lại thì cũng phải làm lại
        if lai & set(json.loads(p["can"])):
            lai.add(p["so"])
    for p in ps:
        if p["so"] in lai:
            _sua_phan(b, p, trang_thai="cho", lan=0, nhan_xet=f"Người nghiệm thu dặn: {loi.strip()}")
    _dat(b, v, "lam", loi_them=loi.strip())
    chay(b, v["phong"])
    return {"phan": sorted(lai & {p["so"] for p in ps})}


@router.post("/viec/{ma}/phan/{so}")
async def _quyet_phan(ma: str, so: int, nhan: bool = can(), loi: str = Body("", embed=True), n: dict = Depends(ai), b: str = Depends(bo)):
    """Phần hai lần làm lại vẫn chưa đạt: người nhận luôn, hoặc cho làm lại kèm lời."""
    v = _lay_viec(b, n, ma)
    p = next((p for p in cac_phan(b, ma) if p["so"] == so), None)
    if not p or p["trang_thai"] != "chua_dat":
        _phai(v)
    _sua_phan(b, p, **({"trang_thai": "dat", "nhan_xet": f"{n['ten']} đã nhận. Người kiểm còn ngờ: {p['nhan_xet']}"} if nhan else {"trang_thai": "cho", "lan": 0, "nhan_xet": f"{p['nhan_xet']}\n{n['ten']} dặn: {loi.strip()}" if loi.strip() else p["nhan_xet"]}))
    if not any(x["trang_thai"] == "chua_dat" for x in cac_phan(b, ma)):
        _dat(b, v, "lam")
        chay(b, v["phong"])
    return {}


@router.post("/viec/{ma}/bo")
async def _bo_viec(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    v = _lay_viec(b, n, ma)
    if v["trang_thai"] in XONG:
        _phai(v)
    dang = _ke_tiep(b, v["phong"])
    kho.sua(b, "phong_viec", ma, trang_thai="bo")
    if dang and dang["ma"] == ma and (t := _chay.pop((b, v["phong"]), None)):
        t.cancel()
        await asyncio.wait([t], timeout=10)
    chay(b, v["phong"])
    return {}
