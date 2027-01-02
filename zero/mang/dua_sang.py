"""Đưa một tệp sang trợ lý khác: người bấm thì Zero chép, không lượt nào của model gọi được. Sổ chung nhớ tệp nào từ đâu sang đâu, để bản gốc đổi thì hai bên cùng thấy và bấm một cái là thay đúng bản cũ.

Đích là trợ lý trả lời khách thì người xem trước các cột giống giá vốn hay danh sách người. Đã xem ở đây rồi thì trang bot bên kia không hỏi lại."""

import hashlib
import json
import shutil
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from .. import cot_kin, doc_vp, ghi_chu, kho, luot, nguoi, nhat_ky
from ..duong import ai, bo, can, tuy
from ..loi import Loi
from . import mang_viec, tep, thu_muc, tro_ly, viec_khach

router = APIRouter(prefix="/api/dua-sang")
BANG_CHUNG = [
    """CREATE TABLE ds_ban(ma TEXT PRIMARY KEY, tu TEXT NOT NULL REFERENCES bo_nao(ma) ON DELETE CASCADE, tep_tu TEXT NOT NULL, toi TEXT NOT NULL REFERENCES bo_nao(ma) ON DELETE CASCADE, tep_toi TEXT NOT NULL,
    dau TEXT NOT NULL, dau_toi TEXT NOT NULL, cot TEXT NOT NULL, ai TEXT NOT NULL, luc TEXT NOT NULL, UNIQUE(toi, tep_toi))"""
]  # dau, dau_toi: nội dung bản gốc và bản bên kia lúc đưa. cot: [{trang, cot, vi, bo}], các cột người đã xem, trống khi đích không phải trợ lý khách
KIN = ("gia_von", "nguoi")


class Chon(BaseModel):
    trang: str
    cot: str
    bo: bool


# ---------- bản chép, dấu nội dung ----------
@lru_cache(512)
def _bam(p: str, _moc: str) -> str:
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _dau(p: Path) -> str:
    return _bam(str(p), tep.moc(p))


def _goc(b: str, duong: str) -> Path:
    p = tep._co(b, duong)
    if not p.is_file() or kho.cua_nha(p):
        raise Loi("Chỉ đưa được từng tệp tài liệu.")
    return p


@contextmanager
def _ban_chep(b: str, duong: str) -> Iterator[tuple[Path, str]]:
    """Bản chép tạm của tệp gốc và dấu của nó. Mọi bước sau làm trên bản này, nên bản gốc có đổi giữa chừng thì dấu vẫn đúng với thứ đã đưa."""
    p = _goc(b, duong)
    tam = tep._rieng(b, "tam") / (kho.ma_moi() + p.suffix)
    try:
        with tep._sua(b):
            shutil.copyfile(p, tam)
        yield tam, _dau(tam)
    finally:
        tam.unlink(missing_ok=True)


# ---------- cột ----------
def _cac_cot(p: Path) -> list[dict]:
    """Bảng tính: mọi cột. Tệp chữ: các dòng đáng ngờ. `vi` là khong_doc khi máy không đọc được tệp nên không soi được."""
    try:
        if (duoi := p.suffix.lower()) in doc_vp.BANG:
            return cot_kin.cac_cot(p)
        if duoi in viec_khach.DOC_DUOC and (chu := viec_khach._doc(p, p.parent)).strip():
            return cot_kin.soi(p, chu)
    except (Loi, OSError, ValueError, KeyError):
        pass
    return [{"trang": "", "cot": "", "vi": "khong_doc"}]


def _xet(cot: list[dict], cu: list[dict] | None, chon: list[Chon]) -> tuple[list[dict], list[dict]]:
    """Các cột người còn phải xem, và các cột kèm điều đã chốt. Lần đầu (`cu` là None) chỉ hỏi cột giống chuyện trong nhà. Lần sau hỏi mọi cột mới, vì cột cũ đổi tên thì máy không nhận ra."""
    khoa = lambda x: (x["trang"], x["cot"])  # noqa: E731
    da, moi = {khoa(x): x for x in cu or ()}, {(x.trang, x.cot): x.bo for x in chon}

    def phai_hoi(x: dict) -> bool:
        if khoa(x) in moi:
            return False
        c = da.get(khoa(x))
        return bool(x["vi"]) and not (c and (c["bo"] or c["vi"])) or cu is not None and not c

    chot = [{**x, "bo": moi.get(khoa(x), da.get(khoa(x), {}).get("bo", False))} for x in cot]
    co = {khoa(x) for x in cot}
    return [x for x in cot if phai_hoi(x)], chot + [
        x for k, x in da.items() if x["bo"] and k not in co
    ]  # cột đã bỏ mà lần này không có thì vẫn nhớ, lần sau nó trở lại


def _duoc_cho(t: dict, n: dict, cot: list[dict], chon: list[Chon]) -> None:
    """Để khách nghe được một cột kín là việc của người quản lý, như ở trang bot."""
    giu = {(x.trang, x.cot) for x in chon if not x.bo}
    if tro_ly.vai_cua(t["ma"], n) != "quan_ly" and any(x["vi"] in KIN and (x["trang"], x["cot"]) in giu for x in cot):
        raise Loi(
            f"Chỉ người quản lý {t['ten']} mới cho khách nghe được những điều này.", "Bỏ các cột đó, hoặc nhờ người quản lý đưa sang.", 403
        )


def _dat(toi: str, den: Path, tam: Path, cot: list[dict], n: dict) -> str:
    """Đặt bản chép vào chỗ, bản đang có ở đó được giữ. Trả dấu của bản vừa đặt. Gọi khi đang cầm khoá của bên nhận."""
    dau = _dau(tam)
    if den.is_file() and not tep._giu(toi, den, "dua_sang"):  # lớn quá cỡ của một bản trước
        tep.vao_thung_rac(toi, tep._ten(toi, den))
    den.parent.mkdir(parents=True, exist_ok=True)
    tep._dua(tam, den)
    ghi_chu.can_soat(toi)
    viec_khach.cho_doc(toi, tep._ten(toi, den), [x for x in cot if x["vi"] in KIN and not x["bo"]], n["ma"])
    return dau


def _bo_cot(tam: Path, cot: list[dict]) -> None:
    if bo_ := [x for x in cot if x["bo"]]:
        cot_kin.bo_cot(tam, bo_)


# ---------- đưa lần đầu ----------
@router.get("")
def xem_truoc(duong: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Đưa được sang đâu, mỗi nơi có việc nào, và trong tệp có gì mà khách không nên nghe."""
    p = _goc(b, duong)
    toi = [x for x in nguoi.bo_nao_cua(n["ma"]) if x["ma"] != b]
    return {
        "kin": _xet(_cac_cot(p), None, [])[0] if any(x["loai"] == "khach" for x in toi) else [],
        "bang": p.suffix.lower() in doc_vp.BANG,
        "toi": [
            {
                "ma": x["ma"],
                "viec": [{"duong": d, "ten": t} for d, t in viec_khach.cac(x["ma"]).items()] if thu_muc.cua_bo_nao(x["ma"]) else [],
            }
            for x in toi
        ],
    }


@router.post("")
def dua(
    duong: str = can(),
    toi: str = can(),
    viec: str | None = tuy(),
    viec_moi: str | None = tuy(),
    cot: list[Chon] | None = tuy(),
    thay: bool | None = tuy(),
    n: dict = Depends(ai),
    b: str = Depends(bo),
):
    """`thay`: bên kia đã có tệp trùng tên thì thay hay giữ cả hai. Chưa nói thì trả về {trung} để hỏi."""
    t, chon = tro_ly.trong(toi, n), cot or []
    if toi == b:
        raise Loi("Tệp đang ở chính trợ lý này rồi.")
    nha, khach = thu_muc.nha(toi), t["loai"] == "khach"
    with _ban_chep(b, duong) as (tam, dau):
        con, chot = _xet(_cac_cot(tam), None, chon) if khach else ([], [])
        if con:
            raise Loi("Tệp vừa đổi nên có chỗ chưa xem.", "Đóng hộp này rồi mở lại để xem tệp lần nữa.", 409)
        _duoc_cho(t, n, chot, chon)
        _bo_cot(tam, chot)
        viec = mang_viec.tao(viec_moi, "", nha, toi)["duong"] if viec_moi else viec
        if viec not in viec_khach.cac(toi):
            raise Loi("Chọn một việc để nhận tệp này.")
        goc, tep_tu = tep._goc(toi), tep._ten(b, tep._co(b, duong))
        with tep._sua(toi):
            for h in kho.doc("", "SELECT tep_toi FROM ds_ban WHERE tu=? AND tep_tu=? AND toi=?", b, tep_tu, toi):
                if h["tep_toi"].startswith(viec + "/") and (goc / h["tep_toi"]).is_file():
                    raise Loi(
                        f"{t['ten']} đã có tệp này ở việc {thu_muc.ten_mang(goc / viec)}.",
                        "Bản gốc đổi thì trang Tài liệu có nút Đưa bản mới.",
                        409,
                    )
            den = goc / viec / "_du-lieu" / Path(tep_tu).name
            if den.exists() and thay is None:
                return {"trung": den.name}
            den = den if thay else tep._khong_trung(den)
            dau_toi = _dat(toi, den, tam, chot, n)
            moi = tep._ten(toi, den)
            kho.ghi(
                "",
                "INSERT OR REPLACE INTO ds_ban(ma, tu, tep_tu, toi, tep_toi, dau, dau_toi, cot, ai, luc) VALUES(?,?,?,?,?,?,?,?,?,?)",
                kho.ma_moi(),
                b,
                tep_tu,
                toi,
                moi,
                dau,
                dau_toi,
                json.dumps(chot, ensure_ascii=False),
                n["ma"],
                kho.bay_gio(),
            )
            viec_khach.ghi_nguon(toi, viec, den.stem, moi)
    nhat_ky.ghi(b, "Đưa tệp sang trợ lý khác", f"{tep_tu} sang {t['ten']}")
    return {"duong": moi}


# ---------- bản gốc đổi ----------
def _cua(ma: str, n: dict) -> dict:
    """Một lần đưa, chỉ cho người vào được cả hai bên."""
    h, cua = kho.mot("", "SELECT * FROM ds_ban WHERE ma=?", ma), {x["ma"] for x in nguoi.bo_nao_cua(n["ma"])}
    if not h or not {h["tu"], h["toi"]} <= cua:
        raise Loi("Lần đưa này không còn nữa.", "Tải lại trang.", 404)
    return h


@router.get("/bao")
def bao_doi(duong: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    """Các tệp ở `duong` mà bản gốc đã đổi từ lúc đưa. `mat`: bên nhận còn giữ bản chép mà bản gốc không còn."""
    cua, ra = {x["ma"]: x["ten"] for x in nguoi.bo_nao_cua(n["ma"])}, []
    for h in kho.doc("", "SELECT * FROM ds_ban WHERE tu=?1 OR toi=?1 ORDER BY luc, rowid", b):
        den, o_day = h["toi"] == b, h["tep_toi"] if h["toi"] == b else h["tep_tu"]
        ben = h["tu"] if den else h["toi"]
        if ben not in cua or duong and o_day != duong and not o_day.startswith(duong + "/"):
            continue
        goc, chep = tep._goc(h["tu"]) / h["tep_tu"], tep._goc(h["toi"]) / h["tep_toi"]
        mat = not goc.is_file()
        if chep.is_file() and (den if mat else not kho.chua_tai_ve(goc.stat()) and _dau(goc) != h["dau"]):
            ra.append(
                {
                    "ma": h["ma"],
                    "den": den,
                    "ten": Path(o_day).name,
                    "ben": cua[ben],
                    "viec": thu_muc.ten_mang(tep._goc(h["toi"]) / v) if not den and (v := thu_muc.goc_viec(h["tep_toi"])) else "",
                    "mat": mat,
                }
            )
    return ra


@router.post("/{ma}/lai")
def dua_lai(ma: str, cot: list[Chon] | None = tuy(), biet_sua: str | None = tuy(), n: dict = Depends(ai), _: str = Depends(bo)):
    """Thay bản bên kia bằng bản gốc bây giờ. Có cột chưa xem, hay bản bên kia đã bị sửa tay (`biet_sua` là dấu của bản người đã biết) thì chưa làm gì mà trả về điều phải hỏi."""
    h, chon = _cua(ma, n), cot or []
    t = tro_ly.lay(h["toi"])
    with _ban_chep(h["tu"], h["tep_tu"]) as (tam, dau):
        con, chot = _xet(_cac_cot(tam), json.loads(h["cot"]), chon) if t["loai"] == "khach" else ([], [])
        with tep._sua(t["ma"]):
            den = luot.duong_tep(t["ma"], h["tep_toi"])
            if not den.is_file():
                raise Loi(f"{t['ten']} không còn tệp này nữa.", "Muốn dùng lại thì đưa sang như lần đầu.", 404)
            if dau == _cua(ma, n)["dau"]:  # người khác vừa bấm trước
                return {"ben": t["ten"]}
            kia = _dau(den)
            if con or kia not in (h["dau_toi"], biet_sua):
                return {
                    "ben": t["ten"],
                    "hoi": con,
                    "sua_tay": "" if kia == h["dau_toi"] else kia,
                    "bang": tam.suffix.lower() in doc_vp.BANG,
                }
            _duoc_cho(t, n, chot, chon)
            _bo_cot(tam, chot)
            kho.sua(
                "",
                "ds_ban",
                ma,
                dau_toi=_dat(t["ma"], den, tam, chot, n),
                dau=dau,
                cot=json.dumps(chot, ensure_ascii=False),
                ai=n["ma"],
                luc=kho.bay_gio(),
            )
    nhat_ky.ghi(h["tu"], "Đưa bản mới sang trợ lý khác", f"{h['tep_tu']} sang {t['ten']}")
    return {"ben": t["ten"]}


@router.delete("/{ma}")
def thoi_nhac(ma: str, n: dict = Depends(ai), _: str = Depends(bo)):
    kho.ghi("", "DELETE FROM ds_ban WHERE ma=?", _cua(ma, n)["ma"])
    return {}


def doi_tep(b: str, cu: str, moi: str) -> None:
    for ben, o in (("tu", "tep_tu"), ("toi", "tep_toi")):
        kho.ghi(
            "",
            f"UPDATE OR REPLACE ds_ban SET {o}=?1 || substr({o}, length(?2) + 1) WHERE {ben}=?3 AND ({o}=?2 OR substr({o}, 1, length(?2) + 1)=?2 || '/')",
            moi,
            cu,
            b,
        )
