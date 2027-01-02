"""Câu hỏi gặp đúng lúc Claude hết lượt: người dùng bấm "Làm khi có lượt lại", tới giờ Zero tự trả lời câu đó, không ai phải nhớ quay lại.

Giờ hẹn nằm trong vết của chính tin lỗi (`mang.hen_lai`), nên tắt Zero rồi mở lại vẫn còn."""

import asyncio
import json
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends

from .. import hoi_thoai, kho, luot, nguoi, nhat_ky
from ..duong import ai, bo, can
from ..loi import Loi

router = APIRouter()
NHIP = 15  # giây xem một lần có câu nào tới giờ
_hen: dict[tuple[str, str], dict] = {}  # (trợ lý, mã tin) → {luc, nguoi}


def _dat(bo_nao: str, ma: str, hen: dict | None) -> None:
    if not (t := kho.mot(bo_nao, "SELECT vet FROM tin WHERE ma=?", ma)):
        return
    vet = json.loads(t["vet"])
    vet["mang"] = {k: v for k, v in vet.get("mang", {}).items() if k != "hen_lai"} | ({"hen_lai": hen} if hen else {})
    kho.sua(bo_nao, "tin", ma, vet=json.dumps(vet, ensure_ascii=False))


@router.post("/api/tin/{ma}/hen-lai")
def hen_lai(ma: str, bat: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)) -> dict:
    """Hẹn làm câu này khi có lượt lại, hay thôi không đợi nữa."""
    t = hoi_thoai.lay_tin(b, n["ma"], ma)
    co_lai = (json.loads(t["vet"]).get("mang", {}).get("nghi_may") or {}).get("co_lai")
    if bat and (t["trang_thai"] != "loi" or not co_lai):
        raise Loi("Chưa biết mấy giờ có lượt lại.", "Bấm Thử lại sau ít phút.", 409)
    hen = {"luc": (datetime.fromisoformat(co_lai) + timedelta(minutes=2)).isoformat(timespec="seconds"), "nguoi": n["ma"]} if bat else None
    _dat(b, ma, hen)
    if hen:
        _hen[b, ma] = hen
    else:
        _hen.pop((b, ma), None)
    return {"hen_lai": hen}


def _doc_so() -> None:
    for b in kho.doc("", "SELECT ma FROM bo_nao WHERE xoa_luc=''"):
        for t in kho.doc(b["ma"], "SELECT ma, vet ->> '$.mang.hen_lai' hen FROM tin WHERE trang_thai='loi' AND vet LIKE '%\"hen_lai\"%'"):
            if t["hen"]:
                _hen[b["ma"], t["ma"]] = json.loads(t["hen"])


async def _lam(bo_nao: str, ma: str, hen: dict) -> None:
    _dat(bo_nao, ma, None)
    if n := next((n for n in [nguoi.theo_ma(hen["nguoi"])] if n and any(b["ma"] == bo_nao for b in nguoi.bo_nao_cua(n["ma"]))), None):
        await luot.thu_lai(bo_nao, n, ma)


async def chay_nen() -> None:
    await asyncio.to_thread(_doc_so)
    while True:
        for (bo_nao, ma), hen in list(_hen.items()):
            if datetime.fromisoformat(hen["luc"]) <= datetime.now().astimezone():
                del _hen[bo_nao, ma]
                try:
                    await _lam(bo_nao, ma, hen)
                except Exception as e:  # đã được trả lời lại, đã xoá: không còn gì để làm. Hỏng kiểu khác thì các câu sau vẫn phải chạy
                    nhat_ky.ghi(bo_nao, "Không làm được câu đã hẹn", str(e), loi=not isinstance(e, Loi))
        await asyncio.sleep(NHIP)
