"""Bản giả của M3 Thẻ hỏi. Mã gõ là một chuỗi cố định của bản giả; số lần gõ sai đếm trong bộ nhớ (bản thật đếm
dòng vết). Ai bấm được thẻ nào: bảng `DUOC_BAM` theo cấp, bản thật còn xét người trực kênh.

`quet_han(luc)` cho thẻ đang chờ đã tới hạn sang het_han, dùng khi máy bật lại. `doc_the` mới chỉ đọc theo mã, vừa
đủ để theo kịp giao diện của bản sửa thiết kế số 4; luật "Ai đọc được một thẻ" là việc của phiên 1.5b.
"""

import hashlib

from loi.hop_dong.chung import TuChoi, kiem, van_tay_cua
from loi.hop_dong.gia.do_dung import doi, lay, luu, truong_cua
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m3_the import KetQuaBam, The, YeuCauThe, han_the, van_tay_the

DUOC_BAM = {"anh": ("chu",), "quan_ly": ("chu", "quan_ly"), "nhan_vien_truc": ("chu", "quan_ly", "thanh_vien"),
            "chinh_ho": ("chu", "quan_ly", "thanh_vien", "chi_hoi"), "chinh_khach": ("khach",)}
SAI_MA_TOI_DA = 5


class TheHoiGia:
    def __init__(self, sinh_ma, ma_go: str = "246813", tham_so_cua=None):
        """`tham_so_cua(mã lời gọi)`: tham số của lời gọi đang chờ, để tính vân tay thẻ sinh từ lời gọi."""
        self.ma, self.ma_go, self.tham_so_cua = sinh_ma, ma_go, tham_so_cua
        self.the, self.sai = {}, {}

    def _bam_ma(self, ma_go, van_tay):
        return hashlib.sha256(f"{ma_go}\n{van_tay}".encode("utf-8")).hexdigest()

    def mo_the(self, yeu_cau, luc):
        if type(yeu_cau) is not YeuCauThe:
            raise TuChoi("mo_the: cần YeuCauThe")
        co_goi = kiem(yeu_cau).lan_goi is not None
        vt = van_tay_the(yeu_cau, van_tay_cua(self.tham_so_cua(yeu_cau.lan_goi)) if co_goi else None)
        return luu(self.the, The(
            **truong_cua(yeu_cau), ma=self.ma("the"), luc_tao=luc, ban=The.BAN, da_nhac=False, van_tay=vt,
            han=luc + han_the(yeu_cau.hoi_thoai)[1], trang_thai="cho",
            ma_bam=self._bam_ma(self.ma_go, vt) if yeu_cau.phai_go_ma else None))

    def doc_the(self, nguoi, the):
        if type(nguoi) is not NguCanhNguoi:
            raise TuChoi("doc_the: cần NguCanhNguoi của người đọc")
        kiem(nguoi)
        return lay(self.the, the, "the")

    def quet_han(self, luc):
        return tuple(doi(self.the, t, trang_thai="het_han") for t in list(self.the.values())
                     if t.trang_thai == "cho" and luc >= t.han)

    def bam(self, the, nguoi, van_tay, dong_y, luc, ma_go=None, phuong_an=None):
        t = lay(self.the, the, "the")
        if type(nguoi) is not NguCanhNguoi:
            raise TuChoi("bam: cần NguCanhNguoi của người bấm")
        ai = dict(nguoi_bam=kiem(nguoi).nguoi, cua_bam=nguoi.cua, luc_bam=luc)

        def ra(ket_qua, **thay):
            return kiem(KetQuaBam(ket_qua=ket_qua, the=doi(self.the, t, **thay) if thay else t))

        if t.trang_thai in ("da_bam", "da_chay"):
            return ra("da_bam_roi")
        if t.trang_thai == "tu_choi":
            return ra("da_huy")
        if t.trang_thai == "het_han" or luc >= t.han:
            return ra("het_han", trang_thai="het_han")
        if nguoi.cap not in DUOC_BAM[t.ai_bam]:
            return ra("khong_du_quyen")
        if van_tay != t.van_tay:
            return ra("sai_van_tay")
        if not dong_y:
            return ra("tu_choi_bam", trang_thai="tu_choi", **ai)
        if t.phai_go_ma and self._bam_ma(ma_go, t.van_tay) != t.ma_bam:
            self.sai[the] = self.sai.get(the, 0) + 1
            return ra("da_huy", trang_thai="tu_choi") if self.sai[the] >= SAI_MA_TOI_DA else ra("sai_ma")
        nhan = tuple(p.nhan for p in t.phuong_an or ())
        if nhan and phuong_an not in nhan:
            raise TuChoi("bam: thẻ có phương án thì phải chọn đúng một nhãn có trên thẻ")
        return ra("da_bam", trang_thai="da_bam", da_chon=phuong_an if nhan else None, **ai)
