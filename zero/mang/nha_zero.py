"""Trang Máy này, mục Zero nằm ở đâu: một thư mục chứa cả tài liệu, phần mềm và sổ; mở nó, xem thứ gì buộc phải nằm ngoài, dời cả Zero sang chỗ khác, gỡ Zero."""

import asyncio
import threading
import time
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import bao, cho_de, doi_nha, go_zero, goc_zero, kho, khoi_dong, luot, luu, may, nguoi, nhat_ky
from ..duong import can, chi_chu
from ..loi import Loi
from . import cap_nhat, cho_tai_lieu, thu_muc

router = APIRouter(prefix="/api/nha-zero")
vua_doi = ""  # lần mở này là lần đầu sau khi dời, hay sau một lần dời không thành: lời kể cho Chủ
_viec: dict = {"buoc": "", "loi": "", "cach_sua": ""}  # buoc: tai_lieu | sao_luu | tat, trống là không dời
_khoa = threading.Lock()


async def chay_nen() -> None:
    try:
        await asyncio.to_thread(goc_zero.giu_gon)
    except OSError as e:
        nhat_ky.log.warning("Chưa dọn được thư mục Zero: %s", e)
    chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
    if vua_doi and chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
        hong = vua_doi.startswith("Chưa")
        bao.gui(
            nao[0]["ma"],
            chu_["ma"],
            "hong" if hong else "ket_qua",
            "Chưa dời được Zero" if hong else "Zero đã sang chỗ mới",
            vua_doi,
            viec="may-nay/",
        )


def tai_cho(n: dict = Depends(chi_chu)) -> dict:
    """Dời và gỡ là việc trên chính máy chạy Zero: bấm từ xa thì không còn ai ở đó mở lại hộ."""
    if n["tu_xa"]:
        raise Loi("Việc này phải bấm trên chính máy chạy Zero.", ma=403)
    if luot.dang_chay:
        raise Loi("Đang có câu trả lời chạy dở.", "Đợi xong hoặc bấm Dừng rồi làm.", 409)
    return n


@router.get("")
def xem(n: dict = Depends(chi_chu)):
    """`goc` trống là Zero cài kiểu cũ: phần mềm một nơi, tài liệu một nơi."""
    goc = may.goc_zero()
    return {
        "goc": str(goc or ""),
        "ma": str(may.MA),
        "du_lieu": str(kho.goc),
        "tai_lieu": str(thu_muc.goc_tai_lieu()),
        "ban_cai": goc_zero.ban_cai(),
        "go_duoc": go_zero.DA_THU,
        "tai_cho": not n["tu_xa"],
        "claude_rieng": goc_zero.claude_rieng() or not goc_zero.bien_dang_nhap(),
        "ngoai_le": goc_zero.ngoai_le(),
        "nen_cho": str(_nen_cho()),
        "doi": {**_viec, "tai_lieu": cho_tai_lieu._viec["ten"]},
        "lan_truoc": doi_nha.doc(kho.goc).get("loi", ""),
    }


@router.post("/mo")
def mo(n: dict = Depends(chi_chu)):
    p = may.goc_zero() or thu_muc.goc_tai_lieu()
    if not n["tu_xa"]:
        may.mo_tep(p)
    return {"mo": not n["tu_xa"], "duong": str(p)}


@router.post("/go")
def go(bo_tai_lieu: bool = can(), n: dict = Depends(tai_cho)):
    if goc_zero.ban_cai() and not go_zero.DA_THU:
        raise Loi("Nút Gỡ Zero chưa mở ở bản này.", "Bấm Tắt Zero rồi xoá thư mục he-thong. Tài liệu của bạn nằm ngoài thư mục đó.", 409)
    go_zero.go_sach(bo_tai_lieu)
    return {}


# ---------- dời cả Zero ----------
def _nen_cho() -> Path:
    """Chỗ gợi ý sẵn: thư mục Zero đang giữ tài liệu, vì phần của máy vào `he-thong` ngay trong đó. Đang tự tải lên mạng thì chỗ mặc định."""
    goc = thu_muc.goc_tai_lieu()
    return goc if goc.name.lower() == "zero" and not may.dam_may(goc) else cho_de.mac_dinh()


def _xem(cho: str) -> tuple[Path, int]:
    if not goc_zero.ban_cai():
        raise Loi("Zero này đang chạy thẳng từ kho mã nên không dời bằng nút được.", ma=409)
    if Path(cho) == _nen_cho() and not Path(cho).exists():
        Path(cho).mkdir(parents=True)
    goc = cho_tai_lieu._cho_moi(cho)
    return goc, doi_nha.xem_cho(goc, may.MA, kho.goc)


@router.post("/xem-cho")
def xem_cho(cho: str = can(), n: dict = Depends(chi_chu)):
    """Chỗ vừa chọn nhận được cả Zero không, và Zero sẽ nghỉ chừng mấy phút."""
    goc, phut = _xem(cho)
    return {"cho": str(goc), "phut": phut}


@router.post("/doi")
def doi(cho: str = can(), n: dict = Depends(tai_cho)):
    goc, _ = _xem(cho)
    if cap_nhat._viec["dang"] or cap_nhat.dang_thu_ban_moi():
        raise Loi("Zero đang cập nhật.", "Đợi cập nhật xong rồi dời.", 409)
    if mat := [b for b in cho_tai_lieu._cac() if b["o"] == "mat"]:
        raise Loi(f"Chưa thấy thư mục của {mat[0]['ten']}.", "Vào Cài đặt, mục Tài liệu của Zero, chỉ lại thư mục đó trước.", 409)
    with _khoa:
        if _viec["buoc"]:
            raise Loi("Zero đang dời rồi.", ma=409)
        _viec.update(buoc="tai_lieu", loi="", cach_sua="")
    threading.Thread(target=_lam, args=(goc,), daemon=True).start()
    return {}


def _lam(goc: Path) -> None:
    """Tài liệu đi trước, từng trợ lý một, Zero vẫn mở. Rồi chụp sao lưu, giao phần của máy cho chương trình đứng ngoài và tắt."""
    try:
        if can_doi := [b for b in cho_tai_lieu._cac() if not b["duong"] or b["duong"].parent != goc]:
            cho_tai_lieu._bat_dau(can_doi, goc)
            while cho_tai_lieu._viec["dang"]:
                time.sleep(0.3)
            if cho_tai_lieu._viec["loi"]:
                raise Loi(cho_tai_lieu._viec["loi"], cho_tai_lieu._viec["cach_sua"], 409)
        thu_muc.dat_goc_tai_lieu(goc)
        _viec["buoc"] = "sao_luu"
        luu.chup("truoc_doi_nha")
        if luot.dang_chay:
            raise Loi("Có câu trả lời vừa chạy.", "Đợi xong rồi bấm lại.", 409)
        _viec["buoc"] = "tat"
        nhat_ky.ghi("", "Dời Zero", f"sang {goc}")
        doi_nha.bat_dau(goc, luot.cong)
        khoi_dong.tat()
    except Loi as e:
        _viec.update(buoc="", loi=e.loi, cach_sua=e.cach_sua or "")
    except Exception as e:
        nhat_ky.log.exception("Chưa dời được Zero")
        _viec.update(buoc="", loi=f"{type(e).__name__}: {e}", cach_sua="Zero vẫn ở nguyên chỗ cũ.")
