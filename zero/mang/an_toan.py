"""Hai điều người dùng quyết về an toàn: có hỏi trước khi đổi tài liệu gốc không, và những trang web đã cho Zero đọc trong từng cuộc."""

from fastapi import APIRouter, Depends

from .. import kho, nhat_ky
from ..duong import ai, bo, can, quan

BANG = [
    """
    CREATE TABLE at_dat(khoa TEXT PRIMARY KEY, gia INTEGER NOT NULL);
    CREATE TABLE at_trang(ma TEXT PRIMARY KEY, hoi_thoai TEXT NOT NULL, noi TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL, UNIQUE(hoi_thoai, noi));
    """
]
router = APIRouter(prefix="/api/an-toan")


def hoi_goc(bo_nao: str) -> bool:
    d = kho.mot(bo_nao, "SELECT gia FROM at_dat WHERE khoa='hoi_goc'")
    return not d or bool(d["gia"])


@router.get("")
def xem(b: str = Depends(bo)):
    return {"hoi_goc": hoi_goc(b)}


@router.put("")
def dat(hoi_goc: bool = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    kho.ghi(b, "INSERT OR REPLACE INTO at_dat(khoa, gia) VALUES('hoi_goc', ?)", int(hoi_goc))
    nhat_ky.ghi(b, f"{'Bật' if hoi_goc else 'Tắt'} hỏi trước khi đổi tài liệu gốc", n["ten"])
    return {"hoi_goc": hoi_goc}


@router.get("/trang")
def cac_trang(n: dict = Depends(ai), b: str = Depends(bo)):
    return kho.doc(
        b,
        "SELECT t.ma, t.hoi_thoai, t.noi, t.luc, h.ten FROM at_trang t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.nguoi=? AND h.an=0 ORDER BY t.luc DESC",
        n["ma"],
    )


@router.delete("/trang/{ma}")
def thu_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    kho.ghi(b, "DELETE FROM at_trang WHERE ma=? AND nguoi=?", ma, n["ma"])
    return {}
