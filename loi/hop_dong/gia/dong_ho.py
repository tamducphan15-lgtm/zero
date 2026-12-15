"""Đồng hồ giả theo giao diện `DongHo`: chỉ đi khi bài bảo đi, không bao giờ lùi, không đọc giờ máy."""

from loi.hop_dong.chung import TuChoi


class DongHoGia:
    def __init__(self, luc: int = 0):
        if type(luc) is not int or luc < 0:
            raise TuChoi("đồng hồ giả: giờ là số nguyên mili giây từ 0")
        self._luc = luc

    def luc_nay(self) -> int:
        return self._luc

    def tien(self, khoang: int) -> int:
        """Đi tới thêm `khoang` mili giây."""
        if type(khoang) is not int or khoang < 0:
            raise TuChoi("đồng hồ giả: chỉ đi tới, bằng số nguyên mili giây")
        self._luc += khoang
        return self._luc

    def dat(self, luc: int) -> int:
        """Nhảy tới đúng giờ `luc`; lùi lại là lỗi."""
        if type(luc) is not int or luc < self._luc:
            raise TuChoi("đồng hồ giả: không lùi được")
        self._luc = luc
        return self._luc
