"""Bản giả của M1 Sổ người: sổ nằm trong bộ nhớ, khai bằng `khai`. Không băm định danh, không đọc kho.

Khác bản thật: nhóm (`DauHieu.nhom`) chưa xét; thứ tự các tầng chọn model là thứ tự của hằng `TANG_MODEL`.
Người được khai coi là đã thấy dòng báo quyền xem, trừ khi `khai(..., da_thay=False)`.

Dấu niêm (bản sửa 5): bản giả nằm trong cây sản phẩm nên không cầm hàm đóng dấu của hợp đồng. `niem` là hàm do
bài đưa vào lúc dựng, được trống; trống thì ngữ cảnh của bản giả không có dấu và chỉ dùng được với bản giả.
"""

from loi.hop_dong.chung import LOAI_VIEC, Model, TuChoi, kiem
from loi.hop_dong.cua import CUA, CUA_KHACH
from loi.hop_dong.m1_nguoi import (TANG_MODEL, CanChonBoNao, ChuaMo, ChuaThayBaoXem, DauHieu, KhongBietLaAi,
                                   KhongCoNguon, ModelDaChon, NguCanhNguoi)

MODEL_GIA = Model(loai_model="gia", ten="gia-1")


class SoNguoiGia:
    def __init__(self, ngan_da_xong=lambda: False, kho_that: bool = False, niem=None):
        self.ngan_da_xong, self.kho_that, self.niem = ngan_da_xong, kho_that, niem
        self.cua_vao, self.nguon, self.model = {}, {}, {("chung", None): MODEL_GIA}
        self.luc_thay = {}  # mã người ra giờ đã thấy dòng báo quyền xem; trống là chưa thấy

    def khai(self, cua, dinh_danh, nguoi, vai: dict, phien, la_chu=False, da_thay=True):
        """`vai`: bộ não ra cấp. Khách: một bộ não, cấp khach, `phien` là mã hội thoại."""
        self.cua_vao[(cua, dinh_danh)] = (nguoi, dict(vai), phien, la_chu)
        if cua not in CUA_KHACH:
            self.luc_thay.setdefault(nguoi, 0 if da_thay else None)

    def _tra(self, cua, dau_hieu):
        if cua not in CUA or type(dau_hieu) is not DauHieu:
            raise TuChoi("nhan_dien: cửa lạ hoặc dấu hiệu sai kiểu")
        if (cua, kiem(dau_hieu).dinh_danh) not in self.cua_vao:
            raise KhongBietLaAi("nhan_dien: không rõ là ai")
        return self.cua_vao[(cua, dau_hieu.dinh_danh)]

    def da_thay_bao_xem(self, cua, dau_hieu, luc):
        nguoi, _, _, la_chu = self._tra(cua, dau_hieu)
        if cua in CUA_KHACH or type(luc) is not int or (
                self.kho_that and not la_chu and self.ngan_da_xong() is not True):
            raise TuChoi("ghi đã thấy dòng báo: cửa khách không có việc này, hoặc Zero chưa mở cho người này")
        if self.luc_thay.get(nguoi) is None:
            self.luc_thay[nguoi] = luc
        return self.luc_thay[nguoi]

    def nhan_dien(self, cua, dau_hieu, luc):
        nguoi, vai, phien, la_chu = self._tra(cua, dau_hieu)
        if self.kho_that and not la_chu and self.ngan_da_xong() is not True:
            return ChuaMo()
        if cua not in CUA_KHACH and self.luc_thay.get(nguoi) is None:
            raise ChuaThayBaoXem(nguoi)
        chon = dau_hieu.bo_nao_chon
        if chon is not None and chon not in vai:  # chỉ là lời xin: kiểm với vai, không tin
            raise TuChoi("nhan_dien: người này không có vai ở bộ não xin vào")
        if chon is None and len(vai) > 1:
            return kiem(CanChonBoNao(nguoi=nguoi, bo_nao=tuple(vai)))
        bo_nao = chon or next(iter(vai))
        cap = "khach" if cua in CUA_KHACH else "chu" if la_chu else vai[bo_nao]
        nc = kiem(NguCanhNguoi(nguoi=nguoi, cap=cap, bo_nao=bo_nao, cua=cua, phien=phien,
                               tai_may=dau_hieu.cong == "tai_may" and dau_hieu.co_chia_tai_may))
        return nc if self.niem is None else self.niem(nc)

    def chon_nguon(self, nguoi, bo_nao, luc):
        return kiem(self.nguon.get((nguoi, bo_nao), KhongCoNguon(ly_do="khong_co_tai_khoan")))

    def chon_model(self, chat, loai_viec, bo_nao, nguoi, viec):
        if loai_viec not in LOAI_VIEC:
            raise TuChoi(f"chon_model: loại việc {loai_viec!r} không có trong hợp đồng")
        khoa = {"ghim_chat": chat, "bang_loai_viec": loai_viec, "bac_model": viec, "bo_nao": bo_nao, "nguoi": nguoi,
                "chung": None}
        tang = next(t for t in TANG_MODEL if (t, khoa[t]) in self.model)
        return kiem(ModelDaChon(model=self.model[(tang, khoa[tang])], tang=tang))
