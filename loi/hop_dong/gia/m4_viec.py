"""Bản giả của M4 Sổ việc.

`tao_viec` tạo các mục theo `YeuCauViec.cac_muc`, đúng thứ tự (bản sửa thiết kế số 4); `cac_muc` không vào dòng
`viec`; mục khác thêm bằng `them_muc`. Việc sang xong khi mọi mục xong và `phieu_dat(viec)` trả mã một phiếu
kiểm đạt; bản thật còn kiểm bằng chứng trỏ tới thứ có thật của đúng việc đó.
"""

from loi.hop_dong.chung import Tien, TuChoi, kiem
from loi.hop_dong.gia.do_dung import doi, lay, moi, truong_cua
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m4_viec import LOAI_VIEC_TRO_CHUYEN, Buoc, DongTinhHinh, LanChay, MucViec, Viec, YeuCauViec

DA_HET = ("xong", "hong", "da_dung")


def _muc_cua(so, viec):
    return sorted((m for m in so.muc.values() if m.viec == viec), key=lambda m: m.thu_tu)


def _muc_moi(so, viec, noi_dung, luc, doi_tuong=None):
    return moi(so.muc, MucViec, so.ma("muc_viec"), luc, viec=viec, thu_tu=len(_muc_cua(so, viec)) + 1,
               noi_dung=noi_dung, trang_thai="cho", doi_tuong=doi_tuong)


def _truong_viec(yeu_cau):
    """Trường của `YeuCauViec` chép vào dòng `viec`: mọi trường trừ danh sách mục."""
    return {t: gt for t, gt in truong_cua(yeu_cau).items() if t != "cac_muc"}


def _dong_tinh_hinh(v):
    return kiem(DongTinhHinh(viec=v.ma, muc_tieu=v.muc_tieu, nguoi_lam=v.nguoi_lam, trang_thai=v.trang_thai,
                             muc_dang_o=v.buoc_ke))


class SoViecGia:
    def __init__(self, sinh_ma, phieu_dat=lambda viec: None):
        self.ma, self.phieu_dat = sinh_ma, phieu_dat
        self.viec, self.muc, self.lan_chay, self.buoc, self.bo_nao = {}, {}, {}, {}, {}

    def tinh_hinh_viec(self, nguoi, bo_nao, luc):
        kiem(nguoi)
        return tuple(_dong_tinh_hinh(v) for v in self.viec.values()
                     if self.bo_nao[v.ma] == bo_nao and v.loai_viec not in LOAI_VIEC_TRO_CHUYEN)

    def tao_viec(self, nguoi, yeu_cau, luc):
        if type(nguoi) is not NguCanhNguoi or type(yeu_cau) is not YeuCauViec:
            raise TuChoi("tao_viec: cần NguCanhNguoi và YeuCauViec")
        ma_viec, bo_nao = self.ma("viec"), kiem(nguoi).bo_nao
        muc = [_muc_moi(self, ma_viec, noi_dung, luc) for noi_dung in kiem(yeu_cau).cac_muc][0]
        self.bo_nao[ma_viec] = bo_nao
        return moi(self.viec, Viec, ma_viec, luc, **_truong_viec(yeu_cau), trang_thai="cho", buoc_ke=muc.ma)

    def them_muc(self, viec, noi_dung, luc, doi_tuong=None):
        if lay(self.viec, viec, "viec").trang_thai in DA_HET:
            raise TuChoi("them_muc: việc đã xong, hỏng hay đã dừng thì không thêm mục")
        return _muc_moi(self, viec, noi_dung, luc, doi_tuong)

    def doc_viec(self, nguoi, viec):
        if self.bo_nao.get(viec) != kiem(nguoi).bo_nao:
            raise TuChoi("doc_viec: không có việc này ở bộ não của người hỏi")
        return self.viec[viec]

    def mo_lan_chay(self, viec, loai_model, luc):
        v = lay(self.viec, viec, "viec")
        if v.trang_thai in DA_HET:
            raise TuChoi("mo_lan_chay: việc đã xong, hỏng hay đã dừng")
        doi(self.viec, v, trang_thai="dang_chay")
        return moi(self.lan_chay, LanChay, self.ma("lan_chay"), luc, viec=viec, luc_bat=luc, loai_model=loai_model,
                   tien=Tien(so=0, loai_tien="VND"), muc_day_cuoi=0, dong_vi_day=False)

    def ghi_buoc(self, lan_chay, loai, vao, ra, vet, luc):
        viec = lay(self.lan_chay, lan_chay, "lan_chay").viec
        thu_tu = 1 + sum(1 for b in self.buoc.values() if self.lan_chay[b.lan_chay].viec == viec)
        return moi(self.buoc, Buoc, self.ma("buoc"), luc, lan_chay=lan_chay, thu_tu=thu_tu, loai=loai, vao=vao,
                   ra=tuple(ra), vet=vet)

    def dong_lan_chay(self, lan_chay, ket_qua, ly_do_ket_thuc, tien, muc_day_cuoi, luc, loi=None):
        cu, vi_day = lay(self.lan_chay, lan_chay, "lan_chay"), ly_do_ket_thuc == "day"
        return doi(self.lan_chay, cu, luc_het=luc, ket_qua=ket_qua, tien=tien, ly_do_ket_thuc=ly_do_ket_thuc,
                   muc_day_cuoi=muc_day_cuoi, loi=loi, dong_vi_day=vi_day)

    def doi_muc(self, muc_viec, trang_thai, bang_chung, luc):
        muc = doi(self.muc, lay(self.muc, muc_viec, "muc_viec"), trang_thai=trang_thai, bang_chung=bang_chung)
        v, con = self.viec[muc.viec], [m.ma for m in _muc_cua(self, muc.viec) if m.trang_thai != "xong"]
        if v.trang_thai not in DA_HET:  # mục phải làm kế tiếp là mục đầu tiên chưa xong
            doi(self.viec, v, buoc_ke=con[0] if con else muc.ma)
        return muc

    def doi_trang_thai(self, viec, trang_thai, luc):
        v, phieu = lay(self.viec, viec, "viec"), self.phieu_dat(viec) if trang_thai == "xong" else None
        if trang_thai == "xong" and (phieu is None or any(m.trang_thai != "xong" for m in _muc_cua(self, viec))):
            raise TuChoi("doi_trang_thai: sang xong cần mọi mục xong có bằng chứng và phiếu kiểm của việc đạt")
        buoc_ke = None if trang_thai in DA_HET else v.buoc_ke or _muc_cua(self, viec)[0].ma
        return doi(self.viec, v, trang_thai=trang_thai, buoc_ke=buoc_ke, phieu_kiem=phieu or v.phieu_kiem)
