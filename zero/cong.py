"""Cổng gửi, phần chỉ tính: nhận một việc sắp ra khỏi máy cùng luật đang có, trả lời cho đi, hỏi người, hay chặn. Không đọc sổ, không gọi ai.

Đổi một luật gửi thì đổi ở đây. Điều cấm có khoá, chống gửi trùng và sổ nằm ở lớp canh (`canh-giu/canh.py`), gọi giữa hai bước: `truoc_canh`, rồi lớp canh, rồi `sau_canh`.
Bên nào chặt hơn thì thắng, trừ một chỗ: người dùng tự tay đặt ai ở Toàn quyền, hay ghi ai vào Người trong nhà, thì rõ hơn mức chung của ứng dụng.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal, NamedTuple

from . import phep

Muc = Literal["doc", "de_xuat", "toan_quyen"]
TEN_MUC = {"doc": "Chỉ đọc", "de_xuat": "Đề xuất", "toan_quyen": "Toàn quyền"}
TRONG_NHA = "người trong nhà"  # lý do canh.py nói khi cho gửi luôn
_RA_KHOI_MAY = "Việc này ra khỏi máy bạn và không rút lại được."


class Quyet(NamedTuple):
    kieu: Literal["cho", "hoi", "chan"]
    ly: str = ""  # hỏi thì là chữ trên thẻ, chặn thì là lý do cho model


@dataclass(frozen=True)
class ViecGui:
    nhan: dict[str, str]  # {khoá nơi nhận: chữ hiện cho người đọc}
    chua_ro: bool  # có chỗ nào không chắc là gửi tới đâu
    muc_ung: Muc  # mức chung của ứng dụng
    muc_nguoi: dict[str, Muc | None]  # mức người dùng đặt riêng cho từng nơi nhận
    cam: list[str]  # thứ không bao giờ gửi: mật khẩu, số thẻ
    luu_y: list[str]  # điều người bấm phải đọc trước
    tu_y: bool  # trong cuộc này người dùng chưa nhờ gửi: Zero tự nghĩ ra, hay chữ trong thư, trang web xúi
    luon_hoi: bool  # xoá, trả tiền, việc hẹn giờ chưa quen tay: lần nào cũng hỏi

    @property
    def tin_het(self) -> bool:
        """Người dùng có nhờ gửi, biết rõ gửi tới đâu, và từng nơi đó họ đã tự tay đặt ở Toàn quyền."""
        return (
            not self.tu_y
            and bool(self.nhan)
            and not self.chua_ro
            and "?" not in self.nhan.values()
            and all(self.muc_nguoi.get(k) == "toan_quyen" for k in self.nhan)
        )


def xem(
    cong_cu: str,
    vao: dict,
    kenh: str,
    muc_ung: Muc,
    muc_cua: Callable[[str], Muc | None],
    luon_hoi: bool,
    nhac: str = "",
    nen_biet=(),
    tu_y: bool = False,
) -> ViecGui:
    nhan, chua_ro = phep.nguoi_nhan(cong_cu, vao, kenh)
    cam, kin = phep.nhay_cam(phep.chu_trong(vao))
    luu_y = [
        *filter(None, [nhac, f"LƯU Ý: trong nội dung có {', '.join(kin)}. Đúng là cần gửi cho người này không" * bool(kin)]),
        *(f"LƯU Ý: {phep.gon(x, 220)}" for x in nen_biet),
    ]
    return ViecGui(nhan, chua_ro, muc_ung, {k: muc_cua(k) for k in nhan}, cam, luu_y, tu_y, luon_hoi)


def truoc_canh(v: ViecGui) -> Quyet | None:
    """Chặn thì khỏi hỏi lớp canh, không thì None."""
    if v.cam:
        return Quyet(
            "chan",
            f"trong nội dung có {', '.join(v.cam)}. Zero không gửi thứ này cho ai. Bỏ đi rồi gọi lại, và nói với người dùng là đã bỏ",
        )
    if v.muc_ung == "doc":
        return Quyet("chan", "ứng dụng này đang ở mức Chỉ đọc. Nói rõ điều đó, để sẵn nội dung cho người dùng")
    if doc := [v.nhan[k] for k, m in v.muc_nguoi.items() if m == "doc"]:
        return Quyet(
            "chan",
            f"người dùng đã đặt {', '.join(doc)} ở mức Chỉ đọc, nên không gửi gì cho họ. Nói rõ điều đó, và rằng họ đổi được bằng một câu nói với bạn",
        )
    return None


def sau_canh(v: ViecGui, canh: Quyet, de_doc: Callable[[str], str] = str) -> Quyet:
    """Lớp canh đã nói, xét thêm mức quyền của Zero. `de_doc` kể lại từng dòng của lớp canh bằng lời thường."""
    if canh.kieu == "chan":
        return canh
    phai_hoi = v.luon_hoi or v.luu_y or "de_xuat" in v.muc_nguoi.values() or v.muc_ung == "de_xuat" and canh.ly != TRONG_NHA
    if canh.kieu == "cho" and not phai_hoi:
        return canh
    ly = canh.ly if canh.kieu == "hoi" else _RA_KHOI_MAY
    return Quyet("hoi", "\n".join([*v.luu_y, *map(de_doc, ly.splitlines())]))
