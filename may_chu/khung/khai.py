"""Bảng khai đường (phiếu 1.10, bước 1; bài T1.9).

Mỗi thư mục `may_chu\\duong\\<phần>\\` có một tệp `duong.py` mang bảng `DUONG`: mỗi đường một dòng `Duong`, kèm
`ai_duoc_vao`. Khung chỉ dựng đường từ bảng này. Thiếu tệp, thiếu bảng, một dòng thiếu hay sai `ai_duoc_vao`, hai dòng
trùng nhau: `ThieuKhai`, máy chủ không khởi động. Đường của chính khung khai ở `may_chu\\khung\\duong.py`, phần `_khung`.

`ai_duoc_vao` là một tên hay một bộ tên:
- `ai_cung_duoc`: không đòi gì (trang báo sống). Không đi kèm tên khác.
- `tai_may`: vào cổng tại máy và có dấu tại máy.
- `da_dang_nhap` hay một cấp của `CAP_NGU_CANH`: người đã được Sổ người nhận diện; cửa vào của lõi xét.

`khoa_ai` (phiếu 1.10, bước 6) là các phạm vi của khoá cho AI ngoài được vào đường này. Không khai thì không khoá nào
vào được. Chỉ khai được cho đường đòi người, và không cho đường đòi tại máy: khoá không bao giờ là tại máy."""

import importlib.util
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

from loi.hop_dong.chung import CAP_NGU_CANH
from loi.may_chu.cua_vao import PHAM_VI_KHOA_AI

AI_CUNG_DUOC, TAI_MAY, DA_DANG_NHAP = "ai_cung_duoc", "tai_may", "da_dang_nhap"
AI_DUOC_VAO = (AI_CUNG_DUOC, TAI_MAY, DA_DANG_NHAP, *CAP_NGU_CANH)
CONG = ("tai_may", "ngoai")
PHUONG_THUC = ("GET", "POST", "PUT", "PATCH", "DELETE", "WS")  # WS là đường WebSocket
PHAN_KHUNG = "_khung"
THU_MUC_DUONG = Path(__file__).resolve().parents[1] / "duong"


class ThieuKhai(Exception):
    """Bảng khai đường thiếu hay sai. Máy chủ không khởi động; lời của lỗi nói rõ phần nào, tệp nào."""


@dataclass(frozen=True)
class Duong:
    phuong_thuc: str
    duong_dan: str
    ham: Callable
    ai_duoc_vao: str | tuple | None = None
    cong: tuple = CONG
    khoa_ai: str | tuple = ()  # phạm vi của khoá cho AI ngoài được vào đường này


def _xet_dong(o: str, d) -> Duong:
    if not isinstance(d, Duong):
        raise ThieuKhai(f"{o}: bảng DUONG chỉ chứa dòng Duong, gặp {type(d).__name__}")
    ten = f"{o}: đường {d.phuong_thuc} {d.duong_dan}"
    if d.phuong_thuc not in PHUONG_THUC:
        raise ThieuKhai(f"{ten}: phương thức phải là một trong {', '.join(PHUONG_THUC)}")
    if not isinstance(d.duong_dan, str) or not d.duong_dan.startswith("/"):
        raise ThieuKhai(f"{ten}: đường dẫn phải bắt đầu bằng gạch chéo")
    if not callable(d.ham):
        raise ThieuKhai(f"{ten}: thiếu hàm xử lý")
    ai = (d.ai_duoc_vao,) if isinstance(d.ai_duoc_vao, str) else d.ai_duoc_vao
    if not isinstance(ai, tuple) or not ai or any(a not in AI_DUOC_VAO for a in ai):
        raise ThieuKhai(f"{ten}: chưa khai ai_duoc_vao, hay khai tên lạ. Phải là một hay nhiều tên trong: "
                        f"{', '.join(AI_DUOC_VAO)}")
    if AI_CUNG_DUOC in ai and len(ai) > 1:
        raise ThieuKhai(f"{ten}: ai_duoc_vao đã là {AI_CUNG_DUOC} thì không kèm tên khác")
    cong = (d.cong,) if isinstance(d.cong, str) else d.cong
    if not isinstance(cong, tuple) or not cong or any(c not in CONG for c in cong):
        raise ThieuKhai(f"{ten}: cổng phải là một hay nhiều tên trong: {', '.join(CONG)}")
    khoa_ai = (d.khoa_ai,) if isinstance(d.khoa_ai, str) else d.khoa_ai
    if not isinstance(khoa_ai, tuple) or any(p not in PHAM_VI_KHOA_AI for p in khoa_ai):
        raise ThieuKhai(f"{ten}: khoa_ai phải là một hay nhiều phạm vi trong: {', '.join(PHAM_VI_KHOA_AI)}")
    if khoa_ai and (AI_CUNG_DUOC in ai or TAI_MAY in ai):
        raise ThieuKhai(f"{ten}: khoa_ai chỉ khai cho đường đòi người và không đòi tại máy")
    return replace(d, ai_duoc_vao=tuple(dict.fromkeys(ai)), cong=tuple(dict.fromkeys(cong)),
                   khoa_ai=tuple(dict.fromkeys(khoa_ai)))


def xet_bang(phan: str, tep, bang) -> tuple:
    """Bảng `DUONG` của một phần, đã xét từng dòng và đưa `ai_duoc_vao`, `cong` về bộ tên."""
    o = f"phần {phan} ({tep})"
    if not isinstance(bang, (list, tuple)):
        raise ThieuKhai(f"{o}: tệp duong.py phải có bảng DUONG là một danh sách dòng Duong")
    return tuple(_xet_dong(o, d) for d in bang)


def _nap(phan: str, tep: Path):
    ten = f"zero_duong_{phan}"
    khuon = importlib.util.spec_from_file_location(ten, tep)
    mo_dun = importlib.util.module_from_spec(khuon)
    sys.modules[ten] = mo_dun
    try:
        khuon.loader.exec_module(mo_dun)
    except Exception as e:
        raise ThieuKhai(f"phần {phan} ({tep}): tệp duong.py không nạp được ({type(e).__name__}: {e})") from None
    return mo_dun


def gom_bang(thu_muc_duong=None) -> dict:
    """Bảng khai của khung và của mọi phần dưới `thu_muc_duong` (mặc định `may_chu\\duong\\`): tên phần -> các dòng
    `Duong`. Thư mục phần nào cũng phải có `duong.py` mang bảng `DUONG`; hai dòng không được trùng phương thức, đường
    dẫn ở cùng một cổng."""
    from may_chu.khung import duong as cua_khung

    bang = {PHAN_KHUNG: xet_bang(PHAN_KHUNG, cua_khung.__file__, cua_khung.DUONG)}
    goc = THU_MUC_DUONG if thu_muc_duong is None else Path(thu_muc_duong)
    if goc.is_dir():
        for thu_muc in sorted(p for p in goc.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
            tep = thu_muc / "duong.py"
            if not tep.is_file():
                raise ThieuKhai(f"phần {thu_muc.name} ({thu_muc}): thiếu tệp duong.py khai từng đường kèm "
                                "ai_duoc_vao")
            mo_dun = _nap(thu_muc.name, tep)
            if not hasattr(mo_dun, "DUONG"):
                raise ThieuKhai(f"phần {thu_muc.name} ({tep}): tệp duong.py không có bảng DUONG")
            bang[thu_muc.name] = xet_bang(thu_muc.name, tep, mo_dun.DUONG)
    da_co = {}
    for phan, cac in bang.items():
        for d in cac:
            for c in d.cong:
                khoa = (d.phuong_thuc, d.duong_dan, c)
                if khoa in da_co:
                    raise ThieuKhai(f"phần {phan} (duong.py): đường {d.phuong_thuc} {d.duong_dan} ở cổng {c} đã được "
                                    f"phần {da_co[khoa]} khai")
                da_co[khoa] = phan
    return bang


def kiem_du_khai(ung_dung, cong: str, bang: dict) -> None:
    """Mọi đường đang có trong `ung_dung` (của cổng `cong`) đều phải nằm trong bảng khai. Đường gắn thẳng vào ứng dụng
    mà không qua bảng thì `ThieuKhai`."""
    da_khai = {(d.phuong_thuc, d.duong_dan) for cac in bang.values() for d in cac if cong in d.cong}
    for r in ung_dung.routes:
        duong_dan = getattr(r, "path", None)
        cac = getattr(r, "methods", None)
        cac = {"WS"} if cac is None and type(r).__name__.endswith("WebSocketRoute") else cac
        if not duong_dan or not cac:
            raise ThieuKhai(f"cổng {cong}: ứng dụng có một đường không thuộc bảng khai ({type(r).__name__} {duong_dan})")
        for pt in cac:
            if (pt, duong_dan) not in da_khai:
                raise ThieuKhai(f"cổng {cong}: đường {pt} {duong_dan} không có trong bảng khai, chưa khai ai_duoc_vao "
                                "ở duong.py của phần nào")
