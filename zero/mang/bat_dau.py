"""Danh sách "Bắt đầu" ở màn chào của người mới. Mỗi việc xong hay chưa đọc từ chính thứ người ta đã làm, không ai phải tự tích."""
from fastapi import APIRouter, Depends

from .. import kho
from ..duong import ai, bo
from ..nguoi import bo_nao_cua, la_quan_ly
from . import quy_dinh, thu_muc

router = APIRouter()


@router.get("/api/bat-dau")
def xem(n: dict = Depends(ai), b: str = Depends(bo)):
    """{việc: đã làm chưa}. Việc người này không có quyền làm thì không có trong đó."""
    ra = {"tep": bool(kho.mot(b, "SELECT 1 FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE h.nguoi=? AND t.vai='nguoi' AND t.tep<>'[]' LIMIT 1", n["ma"]))}
    if la_quan_ly(b, n):
        ra["dan"] = any(x["dong"] for x in quy_dinh.xem(thu_muc.nha(b))["nhom"])
        ra["ung_dung"] = bool(kho.mot(b, "SELECT 1 FROM ket_noi LIMIT 1"))
    return ra | {"tro_ly": len(bo_nao_cua(n["ma"])) > 1}
