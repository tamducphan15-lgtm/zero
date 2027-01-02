"""Mang lời dặn từ ChatGPT, Claude sang: người dùng dán đoạn chép bên kia, máy tách thành từng dòng, họ chọn dòng nào thì dòng đó thành quy định trong QUY-DINH.md của trợ lý. Không gọi model, không tự ghi gì."""

import re
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import kho
from ..duong import bo, can, quan
from ..loi import Loi
from . import quy_dinh, thu_muc

router = APIRouter(prefix="/api/quy-dinh", dependencies=[Depends(quan)])
TRAN_DONG, TRAN_CHU = 200, 1000
_GACH = re.compile(r"^(?:[-*•+–]|\d+[.)])\s+")
_NGAY = re.compile(r"^\[?\d{4}-\d\d-\d\d\]?\s*[-:–.]\s*")  # ChatGPT, Claude hay kể kèm ngày đã nhớ


def tach(chu: str) -> list[str]:
    ra = {}
    for dong in chu.splitlines():
        d = dong.strip()
        gach = _GACH.match(d)
        d = _NGAY.sub("", _GACH.sub("", d)).replace("**", "").replace("__", "").strip()
        if d.startswith(("#", "```", ">")) or d.endswith(":") or not re.search(r"\w{2}", d):
            continue
        # Đoạn văn viết liền thì mỗi câu một dòng. Chữ tắt như "TP." ngắn hơn ba chữ cái nên không bị cắt
        for cau in [d] if gach else [c for c in re.split(r"(?<=\w{3}[.!?])\s+", d) if c]:
            if not quy_dinh._la_nha(cau):  # dòng này cho Zero gửi thẳng không hỏi, chỉ điền tay ở ô Người trong nhà
                ra.setdefault(_so(cau), cau[:TRAN_CHU])
    return list(ra.values())[:TRAN_DONG]


def _so(chu: str) -> str:
    return " ".join(re.findall(r"\w+", kho.bo_dau(chu)))


@router.post("/tach")
def _tach(chu: str = can(), nha: Path = Depends(quy_dinh._nha)):
    co = {_so(quy_dinh._ra(0, d)["chu"]) for d in quy_dinh._cac_dong(quy_dinh._doc(nha / "cong-viec" / "QUY-DINH.md")[0])}
    return [{"chu": d, "da_co": _so(d) in co} for d in tach(chu)]


@router.post("/nhieu")
def _nhieu(cac: list[str] = can(), nha: Path = Depends(quy_dinh._nha), b: str = Depends(bo)):
    if any(quy_dinh._la_nha(c) for c in cac):
        raise Loi("Người trong nhà thì điền ở ô riêng bên dưới, không ghi thành quy định.")
    moi = [quy_dinh._viet(c, None) for c in cac]
    if not moi:
        raise Loi("Chưa chọn dòng nào.")
    quy_dinh._ghi(nha, b, "QUY-DINH.md", lambda dong: thu_muc.chen_quy_dinh(dong, moi))
    return {"so": len(moi)}
