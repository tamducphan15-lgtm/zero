"""Lát 1.11, phiên 1.11b: bốn hàm hẹp thêm ở lối đăng nhập (`tat_hai_lop`, `dung_buoc_hai_lop`, `so_ma_du_phong`,
`thu_hoi_phien_khac`) và luật chặn tên đăng nhập trùng lúc mời người. Mọi dữ liệu ở `tmp_path`, tên và mã đều bịa."""

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi
from loi.nguoi import so as so_nguoi

from .conftest import T0, gieo, so_dong_vet, tai_may

# NHÃN TẠM như phiên 1.11a; nhãn thật của từng bài nằm ở `phieu\ban-giao-1-11b.md`.
NHAN = dict(lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
BI_MAT = "BIMATHAILOPBIACUABAI234567ABCDEF"  # bí mật hai lớp bịa
MA_DP = ("MABIA-001", "MABIA-002", "MABIA-003")


@bai("T1.25", **NHAN)
def test_tat_hai_lop_khong_xoa_dong_nao_buoc_da_dung_chi_tien_va_dem_ma_du_phong(that):
    s, dn, chu = that, that.dang_nhap, that.chu
    nd = s.so._kho.nd
    assert dn.tat_hai_lop(chu, T0) is None and nd.execute("SELECT COUNT(*) FROM hai_lop").fetchone() == (0,)
    assert dn.so_ma_du_phong(chu) == 0
    dn.dat_bi_mat_hai_lop(chu, BI_MAT, T0)
    dn.dat_ma_du_phong(chu, MA_DP, T0)
    assert dn.so_ma_du_phong(chu) == 3 and dn.dung_ma_du_phong(chu, MA_DP[0], T0 + 1) and dn.so_ma_du_phong(chu) == 2
    # bước của mã hai lớp: chỉ nhận bước MỚI hơn mọi bước đã dùng; không lẫn vào bộ đếm lần sai
    assert [dn.dung_buoc_hai_lop(chu, b, T0 + 2) for b in (7, 7, 6, 8, 8, 9)] == [True, False, False, True, False, True]
    assert dn.lan_sai("nguoi", chu) == (0, None)
    n_vet = so_dong_vet(s.so, "doi_cai_dat")
    assert dn.tat_hai_lop(chu, T0 + 3) is None
    assert so_dong_vet(s.so, "doi_cai_dat") == n_vet + 1
    assert nd.execute("SELECT hai_lop FROM nguoi WHERE ma = ?", (chu,)).fetchone() == (0,)
    assert nd.execute("SELECT COUNT(*) FROM hai_lop").fetchone() == (1,), "không dòng nào bị xoá, chỉ thay gói"
    assert dn.so_ma_du_phong(chu) == 0 and dn.dung_ma_du_phong(chu, MA_DP[1], T0 + 4) is False
    thay = []
    assert dn.so_hai_lop(chu, lambda bi_mat: thay.append(bi_mat) or True) is True
    assert thay and thay[0] != BI_MAT and not thay[0].isupper(), "bí mật cũ không còn; gói thay không phải một bí mật"
    nd.execute("PRAGMA wal_checkpoint(FULL)")
    # người không có, người khác Chủ trên kho thật khi ngăn chưa xong: như không có gì
    an = gieo(s, "an", "thanh_vien")
    assert dn.tat_hai_lop(an, T0) is None and dn.so_ma_du_phong(an) == 0
    assert dn.dung_buoc_hai_lop(an, 5, T0) is False and dn.dung_buoc_hai_lop("nguoi_khong_co", 5, T0) is False
    for goi in (lambda: dn.tat_hai_lop(None, T0), lambda: dn.tat_hai_lop(chu, "x"), lambda: dn.so_ma_du_phong(7),
                lambda: dn.dung_buoc_hai_lop(chu, "7", T0), lambda: dn.dung_buoc_hai_lop(chu, True, T0),
                lambda: dn.dung_buoc_hai_lop(chu, -1, T0), lambda: dn.thu_hoi_phien_khac(chu, T0, None),
                lambda: dn.thu_hoi_phien_khac(s.anh, T0, "x")):
        with pytest.raises(TuChoi):
            goi()


@bai("T1.25", **NHAN)
def test_thu_hoi_phien_khac_giu_dung_mot_phien_dang_dung(that):
    s, dn, chu = that, that.dang_nhap, that.chu
    p1, p2 = (dn.mo_phien(chu, tai_may(f"phien-bia-{i}"), "máy của bài", T0) for i in (1, 2))
    con = lambda: s.so._kho.nd.execute(  # noqa: E731
        "SELECT ma FROM phien WHERE nguoi = ? AND luc_thu_hoi IS NULL ORDER BY ma", (chu,)).fetchall()
    assert len(con()) >= 2 and (p1,) in con()
    n = len(con())
    assert dn.thu_hoi_phien_khac(chu, T0 + 1, p1) == n - 1 and con() == [(p1,)]
    assert dn.doc_phien(p1) is not None and dn.doc_phien(p2) is None
    assert dn.thu_hoi_phien_khac(chu, T0 + 2, p1) == 0 and con() == [(p1,)]
    assert dn.thu_hoi_phien_khac("nguoi_khong_co", T0 + 3, p1) == 0 and con() == [(p1,)]


@bai("T1.25", **NHAN)
def test_moi_nguoi_trung_ten_dang_nhap_sau_chuan_hoa_thi_bi_chan_bang_loi_thuong(xong):
    s = xong
    moi = s.so.moi(s.anh, "Người Mới", s.bo_nao, "thanh_vien", T0)
    assert moi.startswith("nguoi_")
    n = s.so._kho.nd.execute("SELECT COUNT(*) FROM nguoi").fetchone()[0]
    n_vet = so_dong_vet(s.so, "doi_quyen")
    for trung in ("Người Mới", "  người   MỚI ", "NGƯỜI MỚI", "chủ THỬ"):
        with pytest.raises(TuChoi) as loi:
            s.so.moi(s.anh, trung, s.bo_nao, "thanh_vien", T0 + 1)
        assert str(loi.value) == so_nguoi.CAU_TRUNG_TEN and "tên" in str(loi.value)
    assert s.so._kho.nd.execute("SELECT COUNT(*) FROM nguoi").fetchone()[0] == n
    assert so_dong_vet(s.so, "doi_quyen") == n_vet, "lần mời bị chặn không để lại dòng đổi quyền"
    assert s.so.moi(s.anh, "Người Mới Hai", s.bo_nao, "thanh_vien", T0 + 2) != moi
    assert s.dang_nhap.tim_theo_ten("người mới") == moi
