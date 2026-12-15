"""Bản giả của M7 Bộ kiểm: không chấm thật. `kiem` ghi phiếu kiểu code với kết quả do `phan_xu` soạn sẵn trả về
(mặc định là đạt). Ngoài giao diện: `phieu_dat(viec)` trả mã phiếu mới nhất của việc nếu phiếu đó đạt."""

from loi.hop_dong.chung import ConTro, TuChoi, kiem
from loi.hop_dong.gia.do_dung import moi
from loi.hop_dong.m7_kiem import PhieuKiem


class BoKiemGia:
    def __init__(self, sinh_ma, xong_khi=lambda viec: (), phan_xu=None):
        """`xong_khi(viec)`: tiêu chí của việc. `phan_xu(viec, san_pham)` trả (ket_qua, cho_sai)."""
        self.ma, self.xong_khi = sinh_ma, xong_khi
        self.phan_xu = phan_xu or (lambda viec, san_pham: ("dat", ()))
        self.phieu = {}

    def _ghi(self, viec, tieu_chi, san_pham, ket_qua, cho_sai, luc, **them):
        if type(san_pham) is not ConTro:
            raise TuChoi("kiem: sản phẩm phải là con trỏ tới thứ có thật, không nhận chữ")
        lan = 1 + sum(1 for p in self.phieu.values() if p.viec == viec)
        return moi(self.phieu, PhieuKiem, self.ma("phieu_kiem"), luc, viec=viec, tieu_chi=tuple(tieu_chi),
                   san_pham=san_pham, ket_qua=ket_qua, cho_sai=tuple(cho_sai), dan_chung=(), lan=lan, **them)

    def kiem(self, viec, tieu_chi, san_pham, luc):
        ket_qua, cho_sai = self.phan_xu(viec, san_pham)
        return self._ghi(viec, tieu_chi, san_pham, ket_qua, cho_sai, luc, kieu="code")

    def kiem_boi_nguoi(self, nguoi, viec, san_pham, ket_qua, cho_sai, luc):
        if kiem(nguoi).cap == "khach" or ket_qua not in ("dat", "khong_dat"):
            raise TuChoi("kiem_boi_nguoi: khách không gọi được; kết quả chỉ dat hoặc khong_dat")
        return self._ghi(viec, self.xong_khi(viec), san_pham, ket_qua, cho_sai, luc, kieu="nguoi",
                         nguoi_kiem=nguoi.nguoi)

    def phieu_dat(self, viec):
        cua_viec = [p for p in self.phieu.values() if p.viec == viec]
        return cua_viec[-1].ma if cua_viec and cua_viec[-1].ket_qua == "dat" else None
