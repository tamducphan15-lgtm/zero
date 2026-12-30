"""Trang Quy định của thư mục trợ lý: đọc và ghi thẳng các tệp `QUY-DINH.md`, không có bản sao nào trong sổ dữ liệu. Mỗi dòng `- ...` là một quy định, sửa dòng nào thì tệp chỉ đổi đúng dòng đó.

Quy định áp cho mọi người dùng chung trợ lý, nên chỉ Chủ hay Quản lý đổi được. Người bấm trên trang thì không qua cổng hỏi. Trước khi ghi thì chụp lại, để còn bản cũ."""
import re
import unicodedata
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import chu_nha, ghi_chu, hoc, hop_nha, kho
from ..duong import ai, bo, can, tuy
from ..loi import Loi
from . import cong_su, thu_muc
from . import tep as mang_tep

router = APIRouter()
_CAM = re.compile(r"\s*\[kh(?:oá|óa):\s*cấm\s+([^\]]*)\]", re.I)
NHA = "Người trong nhà:"


def _nha(b: str = Depends(bo)) -> Path:
    return thu_muc.nha(b)


def _doc(p: Path) -> tuple[list[str], str]:
    """Các dòng, và bảng mã để lúc ghi lại đúng như cũ."""
    chu, ma = mang_tep.doc_chu(p) if p.is_file() else ("", "utf-8")
    return chu.splitlines(keepends=True), ma


def _ra(so: int, dong: str) -> dict:
    """Một dòng thành {so, goc, chu, cam, may_giu}. `may_giu`: có khoá kiểu khác, trang chỉ nói là có, không cho sửa rời."""
    goc = dong.strip()
    cam = [x for m in _CAM.finditer(goc) for x in re.findall(r'["“”]([^"“”]+)["“”]', m[1])]
    con = _CAM.sub("", goc.removeprefix("- ")).strip()
    return {"so": so, "goc": goc, "chu": con, "cam": cam, "may_giu": bool(re.search(r"\[kh(?:oá|óa):", con, re.I)), "hong": _khoa_hong(goc)}


def _la_nha(dong: str) -> bool:
    """Cùng luật với `trong_nha` của lớp canh."""
    return bool(re.match(r"[-*\s]*người trong nhà[*\s]*:", dong, re.I))


@router.get("/api/quy-dinh")
def xem(n: dict = Depends(ai), nha: Path = Depends(_nha), b: str = Depends(bo)):
    """`nhom`: quy định chung trước, rồi từng mảng việc."""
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
        nhom.append({"tep": p.relative_to(goc).as_posix(), "ten": ten, "cho": "" if chung else p.parent.relative_to(goc).as_posix(), "dong": [_ra(i, dong[i]) for i in thu_muc.tach_nguon(dong)[0] if not (chung and _la_nha(dong[i]))]})
    cu = [{"ma": q["ma"], "chu": f"{q['khi_nao']}: {q['dung_la']}"} for q in hoc.danh_sach(b, n["ma"]) if q["bat"]]
    return {"nhom": nhom, "trong_nha": trong_nha, "cu": cu}


def _khoa_hong(dong: str) -> bool:
    """Có viết khoá mà lớp canh đọc không ra, nên nó không chặn gì. Cùng luật với `cac_khoa` của lớp canh."""
    if not re.search(r"\[khoa\b", kho.bo_dau(dong)):
        return False
    for k in re.findall(r"(?i)\[kh(?:oá|óa):\s*(.+?)\]", unicodedata.normalize("NFC", dong)):
        cum = re.findall(r'["“”]([^"“”]+)["“”]', k)
        if k.lower().startswith("cấm") and cum or len(cum) > 1:
            return False
    return True


def _cac_dong(dong: list[str]) -> tuple[str, ...]:
    return tuple(dong[i].strip() for i in thu_muc.tach_nguon(dong)[0])


@router.get("/api/quy-dinh/ban")
def cac_ban(tep: str, nha: Path = Depends(_nha)):
    """[{ma, luc, dong}] các bản trước của một tệp quy định, mới trước, chỉ bản có nội dung khác bản đang dùng."""
    p = hop_nha.that(nha, tep, ghi=True)
    if not hop_nha.la_quy_dinh(p):
        raise Loi("Đây không phải tệp quy định.")
    c, ra, da = chu_nha.cua(nha), [], {_cac_dong(_doc(p)[0])}
    c.chup("xem các bản trước của quy định")
    for b in c.cac_ban([p.relative_to(kho.that(nha / "cong-viec")).as_posix()]):
        chu = (c.doc_theo_dau([b["dau"]]).get(b["dau"]) or b"").decode("utf-8-sig", "replace")
        dong = _cac_dong(chu.splitlines())
        if dong and dong not in da:
            da.add(dong)
            ra.append({"ma": b["ma"], "luc": b["luc"], "dong": [_ra(0, d)["chu"] for d in dong]})
    return ra[:20]


@router.post("/api/quy-dinh/ban", dependencies=[Depends(cong_su.quan)])
def ve_ban(tep: str = can(), ma: str = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    p = hop_nha.that(nha, tep, ghi=True)
    tho = hop_nha.la_quy_dinh(p) and chu_nha.cua(nha).doc_ban(ma, [p.relative_to(kho.that(nha / "cong-viec")).as_posix()])
    if not tho:
        raise Loi("Bản này không còn nữa.", ma=404)
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(nha).chup("lấy lại quy định trên trang")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(_giu_nguon(tho.decode("utf-8-sig", "replace"), p) if p.is_file() else tho)
    return {}


def _giu_nguon(cu: str, p: Path) -> bytes:
    """Trang chỉ bày các dòng quy định, nên lấy lại bản cũ thì mục Nguồn vẫn là của bản đang dùng."""
    def chia(dong: list[str]) -> tuple[list[str], list[str], list[str]]:
        dau = thu_muc.tach_nguon(dong)[2]
        if dau is None:
            return dong, [], []
        het = next((i for i in range(dau + 1, len(dong)) if dong[i].startswith("#")), len(dong))
        return dong[:dau], dong[dau:het], dong[het:]
    nay, ma = _doc(p)
    (tren, _, duoi), nguon = chia(cu.splitlines(keepends=True)), chia(nay)[1]
    if nguon and tren and not tren[-1].endswith("\n"):
        tren = [*tren[:-1], tren[-1] + "\n"]
    return mang_tep.chu_ra_byte("".join([*tren, *(["\n"] if nguon and tren and tren[-1].strip() else []), *nguon, *duoi]), ma)


def _viet(chu: str, cam: list[str] | None) -> str:
    chu = " ".join(chu.split())
    if not chu:
        raise Loi("Quy định chưa có chữ nào.")
    sach = [c for x in cam or [] if (c := " ".join(re.sub(r'["“”\[\]]', "", x).split()))]
    if _khoa_hong(chu):
        raise Loi("Phần khoá trong quy định này viết dở nên máy không chặn được gì.", 'Xoá phần trong ngoặc vuông, rồi ghi chữ cần cấm vào "Thêm chữ cấm gửi ra ngoài".')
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


@router.post("/api/quy-dinh", dependencies=[Depends(cong_su.quan)])
def them(tep: str = can(), chu: str = can(), cam: list[str] | None = tuy(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    them_dong(nha, b, tep, chu, cam)
    return {}


def them_dong(nha: Path, b: str, tep: str, chu: str, cam: list[str] | None = None) -> None:
    moi = _viet(chu, cam)

    def doi(dong: list[str]) -> None:
        duoi = "\r\n" if any(d.endswith("\r\n") for d in dong) else "\n"
        if dong and not dong[-1].endswith("\n"):
            dong[-1] += duoi
        cho = dau = thu_muc.tach_nguon(dong)[2]
        if dau is None:
            return dong.append(moi + duoi)
        while cho and not dong[cho - 1].strip():
            cho -= 1
        them_ = [moi + duoi] if cho and dong[cho - 1].startswith("- ") else [duoi, moi + duoi]  # quy định nằm trên mục Nguồn, không nối vào cuối tệp
        dong[cho:cho] = them_ + ([duoi] if cho == dau else [])
    _ghi(nha, b, tep, doi)


@router.patch("/api/quy-dinh", dependencies=[Depends(cong_su.quan)])
def sua(tep: str = can(), so: int = can(), goc: str = can(), chu: str = can(), cam: list[str] | None = tuy(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    def doi(dong: list[str]) -> None:
        duoi = _dung_dong(dong, so, goc)
        dong[so] = _viet(chu, cam) + duoi
    _ghi(nha, b, tep, doi)
    return {}


@router.delete("/api/quy-dinh", dependencies=[Depends(cong_su.quan)])
def bo_dong(tep: str = can(), so: int = can(), goc: str = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    def doi(dong: list[str]) -> None:
        _dung_dong(dong, so, goc)
        del dong[so]
    _ghi(nha, b, tep, doi)
    return {}


@router.put("/api/quy-dinh/trong-nha", dependencies=[Depends(cong_su.quan)])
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


# ---------- điều đã dặn từ bản trước, còn nằm trong sổ ----------
def _bai_cua(ma: str, n: dict = Depends(ai), b: str = Depends(bo)) -> str:
    if hoc.lay(b, n["ma"], ma)["nguoi"] != n["ma"] and not cong_su.la_quan_ly(b, n):
        raise Loi("Quy định này áp cho cả bộ não nên chỉ Chủ hay Quản lý đổi được.", "Thấy chưa đúng thì nhắn Chủ xem lại.", 403)
    return ma


@router.delete("/api/bai-hoc/{ma}")
def bo_dieu_cu(ma: str = Depends(_bai_cua), n: dict = Depends(ai), b: str = Depends(bo)):
    hoc.dat_xoa(b, n["ma"], ma, True)
    return {}


@router.post("/api/bai-hoc/{ma}/lay-lai")
def lay_lai_dieu_cu(ma: str = Depends(_bai_cua), n: dict = Depends(ai), b: str = Depends(bo)):
    hoc.dat_xoa(b, n["ma"], ma, False)
    return {}
