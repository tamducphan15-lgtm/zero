"""Bản giả của giao diện ngăn. Trước Phần 14 chưa có ngăn: `ngan_da_xong` luôn sai, chỉ lượt của anh chạy, ở ngăn
chung. Không mở tiến trình nào: trả kết quả soạn sẵn và ghi lại lệnh đã nhận."""

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.ngan import LOAI_LUOT, LUOT_LENH_MAY, NGAN_CHUNG, KetQuaChay, LenhMay, LuotCoDinh


class NganGia:
    def __init__(self, ket_qua: KetQuaChay | None = None):
        self.ket_qua = ket_qua or KetQuaChay(ma_thoat=0, ra="", loi="", het_gio=False)
        self.da_chay = []

    def ngan_da_xong(self):
        return False  # không tham số, cài đặt hay biến môi trường nào làm nó đúng

    def chay(self, ngan, loai_luot, cho_ai, lenh):
        can = LenhMay if loai_luot in LUOT_LENH_MAY else LuotCoDinh
        if loai_luot not in LOAI_LUOT or type(lenh) is not can:
            raise TuChoi(f"chay: loại lượt {loai_luot!r} cần {can.TEN}")
        if kiem(cho_ai).cap != "chu" or ngan != NGAN_CHUNG:
            raise TuChoi("chay: chưa có ngăn thì chỉ lượt của anh chạy, và chỉ ở ngăn chung")
        self.da_chay.append((loai_luot, kiem(lenh)))
        return kiem(self.ket_qua)
