"""Bản giả của M5 Bàn ngữ cảnh và trí nhớ.

Ngữ cảnh gồm: khối luat của các bản lưu đang dùng, trí nhớ người đó thấy được, rồi mọi tin đã ghi của việc (nhãn
của khối là nhãn nguồn của tin). `cau_hoi` không dựng thành khối riêng: câu hỏi là tin đã ghi của việc. Khối cuối là
khối mục tiêu (bản sửa 4): tin cuối của việc, hoặc khi việc chưa có tin thì một khối loi_zero trỏ tới chính việc đó.
Không nén, không cắt, không đo chữ hãng thêm (`van_tay_da_gui` luôn là chua_do). Khuôn chữ của `chia_cho` là của
bản giả.
Trí nhớ của một người chỉ người đó thấy; khách không ghi, không tìm được.
"""

import dataclasses

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.gia.do_dung import VAN_TAY_TAM, con_tro, doi, lay, luu, moi
from loi.hop_dong.m5_ngu_canh import (CHUA_DO, KhongTimThay, NguCanh, TriNho, chia_khoi, dung_khoi, khoi_luat,
                                      van_tay_ngu_canh)


class BanNguCanhGia:
    def __init__(self, sinh_ma, tin: dict, luat=(), ban_hien_chuong: int = 0, viec_cua=None):
        """`tin`: sổ tin dùng chung (mã ra `Tin`). `luat`: dòng `ban_luu` đang dùng. `viec_cua`: đọc dòng `viec`."""
        self.ma, self.tin, self.luat, self.ban_hien_chuong = sinh_ma, tin, tuple(luat), ban_hien_chuong
        self.viec_cua = viec_cua
        self.tri_nho, self.ngu_canh = {}, {}

    def _thay(self, nguoi, t):
        cua_minh = t.cua_ai.loai != "nguoi" or t.cua_ai.ma == nguoi.nguoi
        return t.luc_hoan_tac is None and nguoi.cap != "khach" and cua_minh

    def dung_ngu_canh(self, nguoi, viec, buoc, cau_hoi, luc):
        kiem(nguoi)
        khoi = [khoi_luat(b) for b in self.luat]
        khoi += [dung_khoi("tri_nho", con_tro(t), t.noi_dung, cat_duoc=True, ngay_nguon=t.luc_tao)
                 for t in self.tri_nho.values() if self._thay(nguoi, t)]
        cua_viec = [dung_khoi(t.nhan_nguon, con_tro(t), t.noi_dung, cat_duoc=False, ngay_nguon=t.luc_tao)
                    for t in self.tin.values() if t.viec == viec and t.noi_dung.strip()]
        if not cua_viec:  # lượt không có tin: khối mục tiêu chép viec.muc_tieu, nguồn là con trỏ loại viec
            if self.viec_cua is None:
                raise TuChoi("dung_ngu_canh: lượt không có tin thì phải đọc được việc để dựng khối mục tiêu")
            v = self.viec_cua(viec)
            cua_viec = [dung_khoi("loi_zero", con_tro(v), v.muc_tieu, cat_duoc=False, ngay_nguon=v.luc_tao)]
        khoi += cua_viec
        nc = NguCanh(ma=self.ma("ngu_canh"), luc_tao=luc, ban=NguCanh.BAN, viec=viec, buoc=buoc, khoi=tuple(khoi),
                     ngay_gio=luc, ban_hien_chuong=self.ban_hien_chuong, ban_cong_cu=0, ban_model="gia-1",
                     van_tay=VAN_TAY_TAM, van_tay_da_gui=CHUA_DO)
        return luu(self.ngu_canh, dataclasses.replace(nc, van_tay=van_tay_ngu_canh(nc)))

    def chia_cho(self, ngu_canh):
        he_thong, tin = chia_khoi(ngu_canh)
        return ("\n\n".join(k.noi_dung for k in he_thong),
                "\n\n".join(f"<{k.nhan}>\n{k.noi_dung}\n</{k.nhan}>" for k in tin))

    def nho(self, nguoi, chu_de, noi_dung, cua_ai, tin_goc, luc):
        goc = self.tin.get(tin_goc) if type(tin_goc) is str else None
        if kiem(nguoi).cap == "khach" or goc is None or goc.nhan_nguon != "loi_nguoi":
            raise TuChoi("nho: tin gốc phải là tin loi_nguoi của người thật; khách không ghi nhớ được")
        return moi(self.tri_nho, TriNho, self.ma("tri_nho"), luc, chu_de=chu_de, noi_dung=noi_dung, cua_ai=cua_ai,
                   tin_goc=tin_goc, nguoi_noi=nguoi.nguoi)

    def hoan_tac(self, nguoi, tri_nho, luc):
        t = lay(self.tri_nho, tri_nho, "tri_nho")
        if not self._thay(kiem(nguoi), t):
            raise TuChoi("hoan_tac: người này không thấy điều nhớ đó, hoặc nó đã được hoàn tác")
        return doi(self.tri_nho, t, luc_hoan_tac=luc)

    def tim(self, nguoi, cau):
        kiem(nguoi)
        thay = tuple(t for t in self.tri_nho.values()
                     if self._thay(nguoi, t) and cau.lower() in f"{t.chu_de}\n{t.noi_dung}".lower())
        return thay or KhongTimThay()
