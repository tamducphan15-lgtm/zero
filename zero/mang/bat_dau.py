"""Bốn bước đầu ở màn chào: nghề, một sản phẩm đã làm đúng, điều không được sai, cách kiểm. Xong hay chưa đọc từ chính thứ người ta đã làm, không ai phải tự tích."""

from fastapi import APIRouter, Depends

from .. import kho
from ..duong import ai, bo
from ..nguoi import la_quan_ly
from . import giao_dien, quy_dinh, thu_muc

router = APIRouter()


@router.get("/api/bat-dau")
def xem(n: dict = Depends(ai), b: str = Depends(bo)):
    """{bước: đã làm chưa}, đúng thứ tự phải đi. Bước người này không có quyền làm thì không có trong đó."""
    viec = thu_muc.nha(b) / "cong-viec"
    da_gui = bool(
        kho.mot(
            b, "SELECT 1 FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE h.nguoi=? AND t.vai='nguoi' AND t.tep<>'[]' LIMIT 1", n["ma"]
        )
    )
    ra = {
        "nghe": bool(giao_dien.cua(n["ma"]).get("nghe")),
        "mau": da_gui or any(any(True for _ in kho.cac_tep(d)) for d in (viec / "_du-lieu", *viec.glob("_du-an/*/_du-lieu")) if d.is_dir()),
    }
    if la_quan_ly(b, n):
        ra["cam"] = any(x["dong"] for x in quy_dinh.xem(thu_muc.nha(b))["nhom"])
        ra["kiem"] = any(True for m in ("_skill/rieng/kiem/*.md", "_du-an/*/_skill/kiem/*.md") for _ in viec.glob(m))
    return ra
