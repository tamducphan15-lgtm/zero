"""Ba mức quyền, và luật khi mức của ứng dụng gặp mức của từng người nhận. Một bảng, mọi đường gửi đều hỏi ở đây."""
from typing import Literal, NamedTuple

Muc = Literal["doc", "de_xuat", "toan_quyen"]
TEN = {"doc": "Chỉ đọc", "de_xuat": "Đề xuất", "toan_quyen": "Toàn quyền"}


class Quyet(NamedTuple):
    kieu: Literal["cho", "hoi", "chan"]
    ly: str = ""  # hỏi thì là chữ trên thẻ, chặn thì là lý do cho model


def xet(ung_dung: Muc, nguoi: dict[str, Muc | None], biet: set[str], *, chua_ro: bool, luon_hoi: bool) -> Literal["cho", "hoi", "chan"]:
    """`nguoi`: mức của từng nơi nhận, None là người dùng chưa chọn. `biet`: nơi chính người dùng đã từng bấm gửi. `chua_ro`: có gửi cho ai đó mà không chắc đã thấy đủ. `luon_hoi`: xoá hẳn, chi tiền."""
    if "doc" in (ung_dung, *nguoi.values()):
        return "chan"
    if luon_hoi or chua_ro or "de_xuat" in nguoi.values():
        return "hoi"
    chua_chon = {k for k, m in nguoi.items() if m is None}
    if nguoi and not chua_chon:
        return "cho"  # người dùng đã chọn thẳng từng người, nên thắng mức của ứng dụng
    return "cho" if ung_dung == "toan_quyen" and chua_chon <= biet else "hoi"
