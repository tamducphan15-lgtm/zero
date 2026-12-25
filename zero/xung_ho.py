"""Gọi người dùng đúng cách họ đã chọn ở màn chào, cùng luật với `web/js/xung-ho.js`. Chưa chọn thì "anh chị".
Câu nằm lại trong sổ mà nhiều người đọc, hay đọc sau khi đã đổi cách gọi (lỗi của ứng dụng, lý do một lần chạy) thì viết không cần gọi ai."""
from . import nguoi


def anh(ai: dict | str) -> str:
    """`ai`: bản ghi người dùng, hoặc mã của họ."""
    n = nguoi.theo_ma(ai) if isinstance(ai, str) else ai
    return n and n.get("goi") or "anh chị"


def Anh(ai: dict | str) -> str:
    chu = anh(ai)
    return chu[:1].upper() + chu[1:]
