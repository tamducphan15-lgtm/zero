"""Gọi người dùng đúng cách họ đã chọn ở màn chào, cùng luật với `web/js/xung-ho.js`. Chưa chọn thì "anh chị".
Câu nằm lại trong sổ mà nhiều người đọc, hay đọc sau khi đã đổi cách gọi (lỗi của ứng dụng, lý do một lần chạy) thì viết không cần gọi ai. Dòng chuông thì đặt `bao.NGUOI_XEM` ở chỗ gọi."""

import re

from . import nguoi

EM, CHAU = ("anh", "chị", "sếp", "thầy"), ("cô", "chú", "bác", "ông", "bà", "cậu", "dì", "dượng", "thím", "mợ")
TIENG = (*EM, *CHAU, "em", "bạn")  # tiếng xưng hô, không phải tên riêng


def chuan(goi: str, ten: str = "") -> str:
    """Tiếng xưng hô đứng giữa câu thì viết thường: "Chị" là "chị", "Cô Ba" là "cô Ba". Biệt danh giữ nguyên. Trùng tên người đó thì là tên."""
    dau, *sau = goi.split(" ", 1)
    return " ".join([dau.lower(), *sau]) if dau.lower() in TIENG and goi != ten else goi


def tu_xung(goi: str | None) -> str:
    """Zero tự xưng là gì với người muốn được gọi là `goi`. Trống là người đó chưa chọn."""
    goi = (goi or "").lower()
    dau = goi.split(" ")[0]
    return "" if not dau else "em" if dau in EM or re.match(r"(cô|bác) (giáo|sĩ)\b", goi) else "cháu" if dau in CHAU else "mình"


def anh(ai: dict | str) -> str:
    """`ai`: bản ghi người dùng, hoặc mã của họ."""
    n = nguoi.theo_ma(ai) if isinstance(ai, str) else ai
    return n and n.get("goi") or "anh chị"


def Anh(ai: dict | str) -> str:
    chu = anh(ai)
    return chu[:1].upper() + chu[1:]
