"""Kênh khách đã ngừng từ tháng 1/2027: WhatsApp và Instagram. Không nối mới được nữa. Ai từng nối thì cuộc cũ vẫn đọc được, trang Kênh nói rõ là đã ngừng."""

from ..kenh import Kenh
from ..loi import Loi


class Ngung(Kenh):
    nhan, ngung = "goi", True

    def __init__(self, ma: str, ten: str):
        self.ma, self.ten = ma, ten
        self.nang = f"Zero đã ngừng kênh {ten}. Tin cũ vẫn đọc được. Trả lời khách thì mở {ten}."

    def _ngung(self) -> Loi:
        return Loi(f"Zero đã ngừng kênh {self.ten}.", f"Tin cũ vẫn đọc được ở đây. Trả lời khách thì mở {self.ten}.", 409)

    async def kiem(self, bi_mat: dict) -> dict:
        raise self._ngung()

    async def gui_chu(self, n, cuoc: str, chu: str) -> str:
        raise self._ngung()

    async def gui_anh(self, n, cuoc: str, ten: str, du: bytes) -> str:
        raise self._ngung()

    def luat(self, c: dict, cuoi) -> str:
        return self.nang


NGUNG = {k.ma: k for k in (Ngung("whatsapp", "WhatsApp"), Ngung("instagram", "Instagram"))}
