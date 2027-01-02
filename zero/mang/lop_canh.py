"""Dòng "Lớp canh" ở trang Trợ lý này: chạy thử lớp canh thật của trợ lý đó, không đọc lại kết quả cũ."""

from fastapi import APIRouter, Depends

from .. import suc_canh
from . import thu_muc, tro_ly

router = APIRouter()


@router.get("/api/tro-ly/{ma}/canh")
def _canh(b: dict = Depends(tro_ly.trong)):
    thu_muc.kiem_canh(b["ma"])
    return suc_canh.xem(thu_muc.nha(b["ma"]))
