"""Bản giả của M8 Sổ vết và báo tin: một chuỗi vết trong bộ nhớ, tin báo chỉ nằm ở chuông web.

Khác bản thật: không che khoá (bên gọi đưa chữ đã che), không chia chuỗi theo tệp, không đẩy kênh ngoài, không xét
tắt tiếng. Khách không xem được vết.
"""

import dataclasses

from loi.hop_dong.chung import TuChoi, kiem, loi_cua, van_tay_cua
from loi.hop_dong.gia.do_dung import VAN_TAY_TAM, moi, truong_cua
from loi.hop_dong.m8_vet import DongVetMoi, TinBao, Vet, van_tay_vet


class SoVetGia:
    def __init__(self, sinh_ma):
        self.ma, self.dong, self.tin_bao = sinh_ma, [], {}

    def ghi(self, dong, luc):
        if type(dong) is not DongVetMoi:
            raise TuChoi("ghi: cần DongVetMoi")
        vet = Vet(**truong_cua(kiem(dong)), ma=self.ma("vet"), luc_tao=luc, ban=Vet.BAN, da_xoa=False,
                  van_tay_noi_dung=van_tay_cua(dong.noi_dung_da_che), van_tay=VAN_TAY_TAM,
                  van_tay_truoc=self.dong[-1].van_tay if self.dong else None)
        self.dong.append(kiem(dataclasses.replace(vet, van_tay=van_tay_vet(vet))))
        return self.dong[-1]

    def vi_sao(self, nguoi, viec):
        if kiem(nguoi).cap == "khach":
            raise TuChoi("vi_sao: khách không xem được vết")
        return tuple(v for v in self.dong if v.viec == viec)

    def bao(self, muc, nguoi, noi_dung, luc, goc_loi=None):
        cung_goc = [t for t in self.tin_bao.values() if (t.goc_loi, t.nguoi) == (goc_loi, nguoi)]
        cu = cung_goc[0] if cung_goc and goc_loi is not None else None  # nhiều lỗi cùng gốc là một tin
        return cu or moi(self.tin_bao, TinBao, self.ma("tin_bao"), luc, muc=muc, nguoi=nguoi, noi_dung=noi_dung,
                         goc_loi=goc_loi, kenh="chuong_web", trang_thai="cho")

    def kiem_chuoi(self):
        truoc = None
        for vet in self.dong:
            if loi_cua(vet) or vet.van_tay_truoc != truoc:
                return vet
            truoc = vet.van_tay
        return None
