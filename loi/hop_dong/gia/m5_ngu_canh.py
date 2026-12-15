"""Bản giả của M5 Bàn ngữ cảnh và trí nhớ.

Ngữ cảnh gồm: khối luat của các bản lưu đang dùng, trí nhớ người đó thấy được, các tin đã ghi của việc (nhãn của
khối là nhãn nguồn của tin), chữ lạ code đã đọc cho việc (sổ `chu_la`: khối chu_la trỏ tới `lan_goi` đọc), rồi khối
mục tiêu ở cuối (W7 của bản sửa 4): lượt có `cau_hoi` thì là tin mang đúng câu hỏi đó, không phải tin của Zero;
lượt không có câu hỏi thì là một khối loi_zero chép `viec.muc_tieu`, nguồn là con trỏ tới chính việc đó.
Không nén, không cắt, không có khối việc đang dở, không đo chữ hãng thêm (`van_tay_da_gui` luôn là chua_do). Khuôn
chữ của `chia_cho` là của bản giả.
Trí nhớ của một người chỉ người đó thấy; khách không ghi, không tìm được.
"""

import dataclasses

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.gia.do_dung import VAN_TAY_TAM, con_tro, doi, lay, luu, moi
from loi.hop_dong.m5_ngu_canh import (CHUA_DO, KhongTimThay, NguCanh, TriNho, chia_khoi, dung_khoi, khoi_luat,
                                      van_tay_ngu_canh)


def _khoi_tin(t):
    return dung_khoi(t.nhan_nguon, con_tro(t), t.noi_dung, cat_duoc=False, ngay_nguon=t.luc_tao)


def _khoi_cua_viec(ban, viec, cau_hoi):
    """Khối của một việc, khối mục tiêu đứng cuối: tin mang câu hỏi của lượt, hoặc `viec.muc_tieu` khi không có."""
    tin = [t for t in ban.tin.values() if t.viec == viec and t.noi_dung.strip()]
    hoi = next((t for t in reversed(tin) if t.nguoi_gui.loai != "zero" and t.noi_dung == cau_hoi), None)
    if cau_hoi is not None and hoi is None:
        raise TuChoi("dung_ngu_canh: câu hỏi của lượt phải là một tin đã ghi của việc, không phải tin của Zero")
    khoi = [_khoi_tin(t) for t in tin if t is not hoi]
    khoi += [dung_khoi("chu_la", nguon, chu, cat_duoc=False, ngay_nguon=luc_doc)
             for nguon, chu, luc_doc in ban.chu_la.get(viec, ())]
    if hoi is not None:
        return khoi + [_khoi_tin(hoi)]
    if ban.viec_cua is None:
        raise TuChoi("dung_ngu_canh: lượt không có câu hỏi thì phải đọc được việc để dựng khối mục tiêu")
    v = ban.viec_cua(viec)
    return khoi + [dung_khoi("loi_zero", con_tro(v), v.muc_tieu, cat_duoc=False, ngay_nguon=v.luc_tao)]


class BanNguCanhGia:
    def __init__(self, sinh_ma, tin: dict, luat=(), ban_hien_chuong: int = 0, viec_cua=None, chu_la=None):
        """`tin`: sổ tin dùng chung (mã ra `Tin`). `luat`: dòng `ban_luu` đang dùng. `viec_cua`: đọc dòng `viec`.
        `chu_la`: sổ chữ lạ dùng chung, mã việc ra danh sách (con trỏ `lan_goi`, chữ, giờ đọc)."""
        self.ma, self.tin, self.luat, self.ban_hien_chuong = sinh_ma, tin, tuple(luat), ban_hien_chuong
        self.viec_cua, self.chu_la = viec_cua, {} if chu_la is None else chu_la
        self.tri_nho, self.ngu_canh = {}, {}

    def _thay(self, nguoi, t):
        cua_minh = t.cua_ai.loai != "nguoi" or t.cua_ai.ma == nguoi.nguoi
        return t.luc_hoan_tac is None and nguoi.cap != "khach" and cua_minh

    def dung_ngu_canh(self, nguoi, viec, buoc, cau_hoi, luc):
        kiem(nguoi)
        khoi = [khoi_luat(b) for b in self.luat]
        khoi += [dung_khoi("tri_nho", con_tro(t), t.noi_dung, cat_duoc=True, ngay_nguon=t.luc_tao)
                 for t in self.tri_nho.values() if self._thay(nguoi, t)]
        khoi += _khoi_cua_viec(self, viec, cau_hoi)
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
