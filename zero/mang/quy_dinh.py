"""Trang Quy định của thư mục trợ lý: đọc và ghi thẳng các tệp `QUY-DINH.md`, không có bản sao nào trong sổ dữ liệu. Mỗi dòng `- ...` là một quy định, sửa dòng nào thì tệp chỉ đổi đúng dòng đó.

Người bấm trên trang là chính chủ nên không qua cổng hỏi. Trước khi ghi thì chụp lại, để còn bản cũ."""
import re
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import chu_nha, ghi_chu, hoc, hop_nha, kho
from ..duong import ai, bo, can, tuy
from ..loi import Loi
from . import tep as mang_tep
from . import thu_muc

router = APIRouter(prefix="/api/quy-dinh")
_CAM = re.compile(r"\s*\[kh(?:oá|óa):\s*cấm\s+([^\]]*)\]", re.I)
NHA = "Người trong nhà:"


def _nha(n: dict = Depends(ai), b: str = Depends(bo)) -> Path:
    if not (nha := thu_muc.nha(n["ma"], b)):
        raise Loi("Chỗ này còn theo cách cũ.", ma=404)
    return nha


def _doc(p: Path) -> tuple[list[str], str]:
    """Các dòng, và bảng mã để lúc ghi lại đúng như cũ."""
    chu, ma = mang_tep.doc_chu(p) if p.is_file() else ("", "utf-8")
    return chu.splitlines(keepends=True), ma


def _ra(so: int, dong: str) -> dict:
    """Một dòng thành {so, goc, chu, cam, may_giu}. `may_giu`: có khoá kiểu khác, trang chỉ nói là có, không cho sửa rời."""
    goc = dong.strip()
    cam = [x for m in _CAM.finditer(goc) for x in re.findall(r'["“”]([^"“”]+)["“”]', m[1])]
    con = _CAM.sub("", goc.removeprefix("- ")).strip()
    return {"so": so, "goc": goc, "chu": con, "cam": cam, "may_giu": bool(re.search(r"\[kh(?:oá|óa):", con, re.I))}


def _la_nha(dong: str) -> bool:
    """Cùng luật với `trong_nha` của lớp canh."""
    return bool(re.match(r"[-*\s]*người trong nhà[*\s]*:", dong, re.I))


@router.get("")
def xem(n: dict = Depends(ai), b: str = Depends(bo)):
    """None là người này còn theo cách cũ. `nhom`: quy định chung trước, rồi từng mảng việc."""
    if not (nha := thu_muc.nha(n["ma"], b)):
        return None
    goc = kho.that(nha / "cong-viec")
    cac = sorted((p for p in goc.rglob("*") if hop_nha.la_quy_dinh(p) and p.is_file() and not {".claude", "luu-tru"} & set(p.parts)), key=lambda p: (len(p.parts), p))
    if goc / "QUY-DINH.md" not in cac:  # vừa bị xoá: vẫn có chỗ để thêm lại
        cac.insert(0, goc / "QUY-DINH.md")
    nhom, trong_nha = [], ""
    for p in cac:
        dong, _ = _doc(p)
        chung = p.parent == goc
        if chung:
            trong_nha = next((d.split(":", 1)[-1].strip("* \r\n") for d in dong if _la_nha(d)), "")
        ten = "Mọi việc" if chung else thu_muc.ten_mang(p.parent)
        nhom.append({"tep": p.relative_to(goc).as_posix(), "ten": ten, "cho": "" if chung else p.parent.relative_to(goc).as_posix(), "dong": [_ra(i, d) for i, d in enumerate(dong) if d.startswith("- ") and not _la_nha(d)]})
    cu = [{"ma": q["ma"], "chu": f"{q['khi_nao']}: {q['dung_la']}"} for q in hoc.danh_sach(b, n["ma"]) if q["bat"]]
    return {"nhom": nhom, "trong_nha": trong_nha, "cu": cu}


def _viet(chu: str, cam: list[str] | None) -> str:
    chu = " ".join(chu.split())
    if not chu:
        raise Loi("Quy định chưa có chữ nào.")
    sach = [c for x in cam or [] if (c := " ".join(re.sub(r'["“”\[\]]', "", x).split()))]
    return "- " + chu + (" [khoá: cấm " + ", ".join(f'"{c}"' for c in sach) + "]" if sach else "")


def _ghi(nha: Path, b: str, tep: str, doi) -> None:
    """`doi(các dòng)` sửa tại chỗ danh sách dòng."""
    p = hop_nha.that(nha, tep, ghi=True)
    if not hop_nha.la_quy_dinh(p):
        raise Loi("Đây không phải tệp quy định.")
    if not p.parent.is_dir():
        raise Loi("Mảng việc này không còn nữa.", "Tải lại trang.", 404)
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(nha).chup("sửa quy định trên trang")
        dong, ma = _doc(p)
        doi(dong)
        p.write_bytes(mang_tep.chu_ra_byte("".join(dong), ma))


def _dung_dong(dong: list[str], so: int, goc: str) -> str:
    """Kiểu xuống dòng của dòng này. Dòng đã khác lúc trang đọc thì thôi."""
    if so >= len(dong) or dong[so].strip() != goc:
        raise Loi("Quy định này vừa đổi ở nơi khác.", "Tải lại trang rồi sửa.", 409)
    return dong[so][len(dong[so].rstrip("\r\n")):]


@router.post("")
def them(tep: str = can(), chu: str = can(), cam: list[str] | None = tuy(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    moi = _viet(chu, cam)

    def doi(dong: list[str]) -> None:
        duoi = "\r\n" if any(d.endswith("\r\n") for d in dong) else "\n"
        if dong and not dong[-1].endswith("\n"):
            dong[-1] += duoi
        dong.append(moi + duoi)
    _ghi(nha, b, tep, doi)
    return {}


@router.patch("")
def sua(tep: str = can(), so: int = can(), goc: str = can(), chu: str = can(), cam: list[str] | None = tuy(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    def doi(dong: list[str]) -> None:
        duoi = _dung_dong(dong, so, goc)
        dong[so] = _viet(chu, cam) + duoi
    _ghi(nha, b, tep, doi)
    return {}


@router.delete("")
def bo_dong(tep: str = can(), so: int = can(), goc: str = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    def doi(dong: list[str]) -> None:
        _dung_dong(dong, so, goc)
        del dong[so]
    _ghi(nha, b, tep, doi)
    return {}


@router.put("/trong-nha")
def trong_nha(chu: str = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    """Người Zero được gửi thẳng, không hỏi."""
    def doi(dong: list[str]) -> None:
        moi, cu = f"{NHA} {' '.join(chu.split())}".rstrip(), next((i for i, d in enumerate(dong) if _la_nha(d)), None)
        if cu is None:
            dong.append(("" if not dong or dong[-1].endswith("\n") else "\n") + moi + "\n")
        else:
            dong[cu] = moi + dong[cu][len(dong[cu].rstrip("\r\n")):]
    _ghi(nha, b, "QUY-DINH.md", doi)
    return {}
