"""Cuộc trò chuyện và việc hẹn giờ thuộc mảng việc nào, để trang của mảng bày các cuộc và lượt trả lời biết mình đang ở việc nào.

`cuoc.mang` và `viec.mang` giữ đường dẫn thư mục của mảng, như "_du-an/bao-gia". Cuộc riêng của một việc hẹn giờ thì đi theo việc đó. Chỉ người dùng gán: Zero ghi tệp vào một mảng thì trang mời một câu, không tự gán.
Mảng bị xoá thì dòng này để nguyên: cuộc vẫn ở danh sách chung, lấy mảng lại từ Thùng rác là các cuộc về theo. Mảng dùng chung mà cuộc thì của ai chỉ người đó thấy."""
import json
from pathlib import Path

from fastapi import APIRouter, Body, Depends

from .. import hoi_thoai, kho, luot
from ..duong import ai, bo, can
from ..loi import Loi
from . import mang_viec, tep, thu_muc, tro_chuyen

BANG = ["ALTER TABLE viec ADD COLUMN mang TEXT NOT NULL DEFAULT ''"]
TRAN_TIN = 40  # xem chừng ấy câu trả lời gần nhất có ghi tệp là đủ biết cuộc này đang làm cho mảng nào
router = APIRouter()


def cua(bo_nao: str, cuoc: str) -> str:
    """Mảng đã gán cho cuộc này, trống là chưa. Thư mục của nó có khi không còn, xem `ten`."""
    h = kho.mot(bo_nao, "SELECT ifnull((SELECT mang FROM viec WHERE hoi_thoai=?1), (SELECT mang FROM cuoc WHERE ma=?1)) mang", cuoc) if cuoc else None
    return h and h["mang"] or ""


def ten(bo_nao: str, mang: str) -> str:
    """Tên của mảng cho người đọc, trống là mảng không còn."""
    p = mang and kho.thu_muc_tep(bo_nao) / mang
    return thu_muc.ten_mang(p) if p and p.is_dir() else ""


def _ten_cho(bo_nao: str) -> dict[str, str]:
    return mang_viec._ten_cho(kho.that(kho.thu_muc_tep(bo_nao)))


def phai_co(bo_nao: str, mang: str) -> None:
    if mang and mang not in _ten_cho(bo_nao):
        raise Loi("Mảng việc này không còn nữa.", "Tải lại trang rồi chọn mảng khác.", 404)


def gan(bo_nao: str, cuoc: str, mang: str) -> None:
    """Đưa cuộc vào mảng, trống là đưa ra. Đã đưa ra thì thôi mời đưa vào lại."""
    kho.ghi(bo_nao, "UPDATE viec SET mang=? WHERE hoi_thoai=?", mang, cuoc)
    tro_chuyen.dat_cuoc(bo_nao, cuoc, mang=mang, mang_thoi=int(not mang))


def _trong(duong: str, mang: str) -> bool:
    return duong == mang or duong.startswith(mang + "/")


def _cua_minh(bo_nao: str, nguoi: str, cuoc: str) -> dict:
    h = hoi_thoai.cua_minh(bo_nao, nguoi, cuoc)
    if h["loai"]:
        raise Loi("Cuộc này không đưa vào mảng việc được.", ma=409)
    return h


# ---------- tệp của một cuộc ----------
def _tep_gui(bo_nao: str, cuoc: str) -> list[str]:
    return [d for t in kho.doc(bo_nao, "SELECT tep FROM tin WHERE hoi_thoai=? AND vai='nguoi' ORDER BY so", cuoc) for d in json.loads(t["tep"])]


def _tep_da_ghi(bo_nao: str, cuoc: str) -> list[str]:
    """Tệp Zero đã ghi trong cuộc này, mới trước. Tệp nó chỉ dời chỗ hay đã xoá thì không kể."""
    ra: dict[str, int] = {}
    for t in kho.doc(bo_nao, "SELECT vet, cac_buoc FROM tin WHERE hoi_thoai=? AND vai='zero' AND trang_thai<>'dang' AND (vet LIKE '%\"tep\"%' OR cac_buoc LIKE '%\"tep\"%') ORDER BY so DESC LIMIT ?", cuoc, TRAN_TIN):
        ra |= dict.fromkeys(x["duong"] for x in json.loads(t["vet"]).get("mang", {}).get("tep", []) if not x.get("rac") and not x.get("tu"))
        ra |= dict.fromkeys(b["tep"]["duong"] for b in json.loads(t["cac_buoc"]) if b.get("tep") and b["trang_thai"] == "xong")
    return list(ra)


def _mang_chua(cac: dict[str, str], duong: str) -> str:
    """Mảng trong cùng chứa tệp này, trống là không thuộc mảng nào."""
    return max((m for m in cac if duong.startswith(m + "/")), key=len, default="")


def _tep_roi(bo_nao: str, cuoc: str, cac: dict[str, str]) -> list[tuple[str, str]]:
    """Tệp của cuộc này chưa nằm trong mảng nào: [(đường dẫn, thư mục con của mảng mà nó sẽ vào)]. Thứ gửi kèm là nguồn, thứ Zero làm ra thì nằm ngoài cùng. Nguồn dùng chung cho mọi việc thì ở yên."""
    goc, ra = kho.thu_muc_tep(bo_nao).resolve(), {}
    for d, vao in [*((d, "_du-lieu") for d in _tep_gui(bo_nao, cuoc)), *((d, "") for d in reversed(_tep_da_ghi(bo_nao, cuoc)))]:
        try:
            p = tep._co(bo_nao, d)
        except Loi:
            continue  # đã xoá, hay là phần của Zero
        nay = p.relative_to(goc).as_posix()
        if p.is_file() and not _mang_chua(cac, nay) and not nay.startswith(("_du-lieu/", "_skill/")) and p.name.upper() != "QUY-DINH.MD":
            ra.setdefault(nay, vao)
    return list(ra.items())


# ---------- đường web ----------
@router.get("/api/mang-viec/cuoc")
def ds_cuoc(duong: str, tim: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    """Các cuộc của mình trong mảng này và các mảng con, và việc hẹn giờ của mình ở đó. Tìm thì kể cả cuộc đã cất và cuộc của việc hẹn giờ."""
    from .. import theo_lich  # nó cần tệp này
    thuoc = {h["cuoc"]: h["mang"] for h in kho.doc(b, "SELECT ma cuoc, mang FROM cuoc WHERE mang<>'' UNION ALL SELECT hoi_thoai, mang FROM viec WHERE mang<>'' AND hoi_thoai<>''")}
    cuoc = [h for h in hoi_thoai.danh_sach(b, n["ma"], tim) if _trong(thuoc.get(h["ma"], ""), duong) and (tim.strip() or not h["viec"])]
    return {"cuoc": cuoc, "viec": [] if tim.strip() else [v for v in theo_lich.danh_sach(b, n["ma"]) if _trong(v["mang"], duong)]}


@router.post("/api/mang-viec/cuoc")
def cuoc_moi(duong: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    phai_co(b, duong)
    ma = hoi_thoai.tao(b, n["ma"])
    gan(b, ma, duong)
    return {"ma": ma}


@router.get("/api/cuoc/{ma}/mang")
def xem(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Cuộc này ở mảng nào. `moi`: mảng mà Zero vừa ghi tệp vào, để trang mời đưa cuộc vào đó. `tep`: tệp sẽ đi theo khi cuộc thành một mảng mới."""
    _cua_minh(b, n["ma"], ma)
    cac, dang, moi = _ten_cho(b), cua(b, ma), ""
    dang = dang if dang in cac else ""
    if not dang and not (kho.mot(b, "SELECT mang_thoi FROM cuoc WHERE ma=?", ma) or {"mang_thoi": 0})["mang_thoi"]:
        moi = next((m for d in _tep_da_ghi(b, ma) if (m := _mang_chua(cac, d))), "")
    return {"duong": dang, "ten": cac.get(dang, ""), "moi": {"duong": moi, "ten": cac[moi]} if moi else None, "cac": cac, "tep": [d for d, _ in _tep_roi(b, ma, cac)]}


@router.post("/api/cuoc/{ma}/mang")
def dat(ma: str, duong: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    _cua_minh(b, n["ma"], ma)
    phai_co(b, duong)
    gan(b, ma, duong)
    return {}


@router.post("/api/cuoc/{ma}/thanh-mang")
def thanh_mang(ma: str, ten: str = can(), khi_nao: str = Body("", embed=True), n: dict = Depends(ai), b: str = Depends(bo)):
    """Lập một mảng mới từ cuộc này, tệp của cuộc theo vào. `hong`: tệp chưa dời được, như đang mở trong Word."""
    _cua_minh(b, n["ma"], ma)
    if any(l.hoi_thoai == ma for l in luot.dang_chay.values()):
        raise Loi("Zero còn đang trả lời trong cuộc này.", "Đợi xong hoặc bấm Dừng, rồi làm lại.", 409)
    roi = _tep_roi(b, ma, _ten_cho(b))
    duong = mang_viec.tao(ten, khi_nao, mang_viec._nha(b), b)["duong"]
    gan(b, ma, duong)
    hong, goc = [], kho.thu_muc_tep(b).resolve()
    for d, vao in roi:
        try:
            with tep._sua(b):
                (goc / duong / vao).mkdir(exist_ok=True)
                tep._doi(b, goc / d, tep._khong_trung(goc / duong / vao / Path(d).name))
        except (Loi, OSError):
            hong.append(d)
    return {"duong": duong, "so_tep": len(roi) - len(hong), "hong": hong}


# ---------- móc của khung ----------
def doi_tep(bo_nao: str, cu: str, moi: str) -> None:
    for bang in ("cuoc", "viec"):
        kho.ghi(bo_nao, f"UPDATE {bang} SET mang=?1 || substr(mang, length(?2) + 1) WHERE mang=?2 OR substr(mang, 1, length(?2) + 1)=?2 || '/'", moi, cu)


def kem_cau(l: "luot.Luot") -> str:
    if l.goc is not l or l.ma_nguon or not (ten_ := ten(l.bo_nao, duong := cua(l.bo_nao, l.hoi_thoai))):
        return ""
    return (f"[Cuộc này thuộc mảng việc \"{ten_}\", thư mục `{duong}`. Mở `{duong}/QUY-DINH.md` trước, rồi tra ở mục Nguồn của tờ đó và ở `{duong}/_du-lieu`. Ở đó không có mới tìm chỗ khác. "
            f"Thứ làm ra thì lưu vào `{duong}`. Câu nào rõ ràng hỏi việc khác thì theo việc đó.]\n" + _da_doi(l.bo_nao, l.hoi_thoai))


def _da_doi(bo_nao: str, cuoc: str) -> str:
    """Tệp của cuộc vừa theo cuộc vào mảng: model còn nhớ đường dẫn cũ, ghi vào đó là ra hai bản."""
    ds = kho.doc(bo_nao, "SELECT cu, moi FROM tep_cho WHERE cu IN (SELECT value FROM json_each(?))", json.dumps([*_tep_gui(bo_nao, cuoc), *_tep_da_ghi(bo_nao, cuoc)]))
    return "[Tệp của cuộc này đã dời chỗ: " + "; ".join(f"`{x['cu']}` nay là `{x['moi']}`" for x in ds) + ".]\n" if ds else ""
