"""Dự án: gom các cuộc trò chuyện cùng một việc lớn, kèm hướng dẫn, tài liệu, điều đã dặn, điều đã nhớ riêng, thư mục, chuyên gia mặc định và người được mời.

Dự án dùng lại phần không gian chung của Team: ai được vào nằm ở `phong_nguoi`, cuộc nào thuộc dự án nằm ở `phong_con`, sổ riêng (tài liệu, bài học, trí nhớ) lấy mã dự án làm chủ sổ. Vì vậy quyền xem, tìm tài liệu, học riêng đi chung một đường."""
import json

from fastapi import APIRouter, Body, Depends

from .. import bao, hoi_thoai, kho, luot, nguoi, tai_lieu
from ..duong import ai, bo, can
from ..loi import Loi
from ..xung_ho import anh
from . import cong_su

# nguoi: người lập. chuyen_gia: ai trả lời cuộc mới, trống là Zero. thu_muc: thư mục trong bộ não để tệp làm ra. cat: người và cuộc của dự án lúc bỏ, JSON, để lấy lại được
BANG = ["""CREATE TABLE du_an(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, hinh TEXT NOT NULL DEFAULT '', huong_dan TEXT NOT NULL DEFAULT '', thu_muc TEXT NOT NULL DEFAULT '', chuyen_gia TEXT NOT NULL DEFAULT '',
    nguoi TEXT NOT NULL, bo_luc TEXT NOT NULL DEFAULT '', cat TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL)"""]
HINH = ("thu_muc", "dich", "cua_hang", "chat", "wiki", "bang", "nha", "tim_yeu")
TRAN_HUONG_DAN = 8000
router = APIRouter(prefix="/api/du-an")


def lay(bo_nao: str, nguoi_: str, ma: str) -> dict:
    d = kho.mot(bo_nao, "SELECT d.* FROM du_an d JOIN phong_nguoi n ON n.phong=d.ma WHERE d.ma=? AND n.nguoi=? AND d.bo_luc=''", ma, nguoi_)
    if not d:
        raise Loi(f"Không có dự án này, hoặc {anh(nguoi_)} chưa được mời.", ma=404)
    return d


def cua(bo_nao: str, ma: str) -> dict | None:
    """Dự án có mã này, trống khi đó là phòng Team."""
    return ma and kho.mot(bo_nao, "SELECT * FROM du_an WHERE ma=?", ma) or None


def _thanh_vien(bo_nao: str, ma: str) -> list[dict]:
    ten = {n["ma"]: n["ten"] for n in nguoi.danh_sach()}
    return [{"ma": h["nguoi"], "ten": ten[h["nguoi"]]} for h in kho.doc(bo_nao, "SELECT nguoi FROM phong_nguoi WHERE phong=? ORDER BY luc, rowid", ma) if h["nguoi"] in ten]


def _ra(b: str, d: dict, n: dict) -> dict:
    return {**{k: d[k] for k in ("ma", "ten", "hinh", "huong_dan", "thu_muc")}, "chuyen_gia": cong_su.gon(b, d["chuyen_gia"]), "nguoi": _thanh_vien(b, d["ma"]), "cua_toi": d["nguoi"] == n["ma"],
            "so_cuoc": kho.mot(b, "SELECT count(*) n FROM phong_con c JOIN hoi_thoai h ON h.ma=c.con WHERE c.phong=? AND h.loai='' AND h.an=0", d["ma"])["n"]}


# ---------- trong lượt ----------
def loi(l) -> str:
    """Đoạn lời dẫn của cuộc nằm trong dự án. Trống khi `l.phong` là phòng Team."""
    d = cua(l.bo_nao, l.phong)
    if not d:
        return ""
    ten = [n["ten"] for n in _thanh_vien(l.bo_nao, d["ma"])]
    return (f"\n## Dự án {d['ten']}\nCuộc này nằm trong dự án {d['ten']}.\n" + (f"Hướng dẫn riêng của dự án, đứng trên thói quen của bạn:\n{d['huong_dan']}\n" if d["huong_dan"] else "")
            + (f"Tệp của dự án nằm ở thư mục {d['thu_muc']}/: tìm ở đó trước, tệp làm ra cũng để ở đó.\n" if d["thu_muc"] else "")
            + (f"Người trong dự án: {', '.join(ten)}. Ai cũng đọc được cuộc này nên không nêu chuyện riêng của ai. {l.nguoi['ten']} đang hỏi.\n" if len(ten) > 1 else ""))


# ---------- tạo, sửa ----------
def _nguoi_trong(b: str) -> list[dict]:
    co = {v["nguoi"] for v in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=?", b)}
    return [{"ma": n["ma"], "ten": n["ten"]} for n in nguoi.danh_sach() if n["ma"] in co]


def _ghi(b: str, n: dict, d: dict, cu: dict | None) -> str:
    """Chỉ thay phần có trong `d`."""
    cot = {k: str(d.get(k, cu[k] if cu else "") or "").strip() for k in ("ten", "hinh", "huong_dan", "thu_muc", "chuyen_gia")}
    cot["ten"] = cot["ten"][:80]
    if not cot["ten"]:
        raise Loi("Dự án chưa có tên.")
    if len(cot["huong_dan"]) > TRAN_HUONG_DAN:
        raise Loi("Hướng dẫn dài quá 8.000 chữ.", "Phần dài để thành tệp rồi thêm vào tài liệu của dự án.")
    cot["hinh"] = cot["hinh"] if cot["hinh"] in HINH else HINH[0]
    if cot["chuyen_gia"] and not ((c := cong_su.lay(b, cot["chuyen_gia"])) and not c["bo"] and not c["cho"]):
        cot["chuyen_gia"] = ""
    cot["thu_muc"] = cot["thu_muc"].replace("\\", "/").strip("/")
    if cot["thu_muc"] and not luot.duong_tep(b, cot["thu_muc"]).is_dir():
        raise Loi(f"Không có thư mục {cot['thu_muc']} trong bộ não.", "Chọn thư mục có sẵn, hoặc tạo ở trang Tệp trước.", 404)
    ma = cu["ma"] if cu else kho.ma_moi()
    if cu:
        kho.sua(b, "du_an", ma, **cot)
    else:
        kho.them(b, "du_an", ma=ma, nguoi=n["ma"], luc=kho.bay_gio(), **cot)
        kho.them(b, "phong_nguoi", phong=ma, nguoi=n["ma"], luc=kho.bay_gio())
    if cot["thu_muc"] != (cu["thu_muc"] if cu else ""):  # tệp trong thư mục của dự án cũng là tài liệu, tìm theo câu hỏi như nhau
        if cu and cu["thu_muc"]:
            tai_lieu.bo(b, ma, cu["thu_muc"])
        if cot["thu_muc"]:
            tai_lieu.them(b, ma, cot["thu_muc"])
    if "nguoi" in d:
        moi, co = {x for x in d["nguoi"] or [] if x in {y["ma"] for y in _nguoi_trong(b)}} | {n["ma"]}, {x["ma"] for x in _thanh_vien(b, ma)}
        for x in co - moi:
            kho.ghi(b, "DELETE FROM phong_nguoi WHERE phong=? AND nguoi=?", ma, x)
        for x in moi - co:
            kho.them(b, "phong_nguoi", phong=ma, nguoi=x, luc=kho.bay_gio())
            bao.gui(b, x, "ket_qua", f"{n['ten']} mời {anh(x)} vào dự án {cot['ten']}", "Mở trang Trò chuyện, dự án nằm ở cột bên trái.", viec="du-an/" + ma)
    return ma


@router.get("")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    ds = kho.doc(b, "SELECT d.* FROM du_an d JOIN phong_nguoi x ON x.phong=d.ma WHERE x.nguoi=? AND d.bo_luc='' ORDER BY d.rowid DESC", n["ma"])
    return {"ds": [_ra(b, d, n) for d in ds], "rac": kho.doc(b, "SELECT ma, ten, hinh FROM du_an WHERE nguoi=? AND bo_luc<>'' ORDER BY bo_luc DESC", n["ma"]),
            "nguoi": [x for x in _nguoi_trong(b) if x["ma"] != n["ma"]], "chuyen_gia": [cong_su.gon(b, c["ma"]) for c in cong_su.danh_sach(b)]}


@router.post("")
def _tao(than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return _ra(b, lay(b, n["ma"], _ghi(b, n, than, None)), n)


@router.get("/{ma}")
def _mot(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return _ra(b, lay(b, n["ma"], ma), n)


def _cua_toi(b: str, n: dict, ma: str) -> dict:
    d = lay(b, n["ma"], ma)
    if d["nguoi"] != n["ma"]:
        raise Loi("Chỉ người lập dự án làm được việc này.", ma=403)
    return d


@router.patch("/{ma}")
def _sua(ma: str, than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    _ghi(b, n, than, _cua_toi(b, n, ma))
    return _mot(ma, n, b)


@router.delete("/{ma}")
def _bo(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Cuộc của ai về lại danh sách của người đó, không mất cuộc nào."""
    _cua_toi(b, n, ma)
    cat = {"nguoi": [x["ma"] for x in _thanh_vien(b, ma)], "cuoc": [c["con"] for c in kho.doc(b, "SELECT con FROM phong_con WHERE phong=?", ma)]}
    kho.ghi(b, "DELETE FROM phong_con WHERE phong=?", ma)
    kho.ghi(b, "DELETE FROM phong_nguoi WHERE phong=?", ma)
    kho.sua(b, "du_an", ma, bo_luc=kho.bay_gio(), cat=json.dumps(cat))
    return {}


@router.post("/{ma}/lay-lai")
def _lay_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    d = kho.mot(b, "SELECT * FROM du_an WHERE ma=? AND nguoi=? AND bo_luc<>''", ma, n["ma"])
    if not d:
        raise Loi("Không có dự án này trong phần đã bỏ.", ma=404)
    cat = json.loads(d["cat"])
    for x in cat["nguoi"]:
        kho.ghi(b, "INSERT OR IGNORE INTO phong_nguoi(phong, nguoi, luc) VALUES(?,?,?)", ma, x, kho.bay_gio())
    for c in cat["cuoc"]:  # cuộc đã chuyển sang dự án khác trong lúc đó thì để yên
        kho.ghi(b, "INSERT OR IGNORE INTO phong_con(con, phong) VALUES(?,?)", c, ma)
    kho.sua(b, "du_an", ma, bo_luc="", cat="")
    return _mot(ma, n, b)


# ---------- cuộc trong dự án ----------
@router.get("/{ma}/cuoc")
def _cac_cuoc(ma: str, tim: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    lay(b, n["ma"], ma)
    return hoi_thoai.danh_sach(b, n["ma"], tim, du_an=ma)


@router.post("/{ma}/cuoc")
def _cuoc_moi(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    d = lay(b, n["ma"], ma)
    c = cong_su.lay(b, d["chuyen_gia"])
    ht = hoi_thoai.tao(b, n["ma"], d["chuyen_gia"] if c and not c["bo"] else "")
    kho.them(b, "phong_con", con=ht, phong=ma)
    return {"ma": ht}


@router.post("/chuyen")
def _chuyen(cuoc: str = can(), du_an: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Đưa một cuộc của mình vào dự án, hay ra khỏi dự án khi `du_an` trống."""
    if hoi_thoai.cua_minh(b, n["ma"], cuoc)["loai"]:
        raise Loi("Cuộc này không chuyển được.")
    if du_an:
        lay(b, n["ma"], du_an)
    kho.ghi(b, "DELETE FROM phong_con WHERE con=?", cuoc)
    if du_an:
        kho.them(b, "phong_con", con=cuoc, phong=du_an)
    return {}


# ---------- tài liệu, điều đã dặn, điều đã nhớ ----------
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
