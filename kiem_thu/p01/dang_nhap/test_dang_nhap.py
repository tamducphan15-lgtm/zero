"""Lát 1.11, phiên 1.11a: lõi đăng nhập (phiếu 1.11 bước 1, 3, 4, 6, 7, 8; câu 259, 272).

Tạo Chủ lần đầu chỉ tại máy; mật khẩu băm scrypt, muối riêng; tên đăng nhập không phân hoa thường, bỏ khoảng trắng đầu
cuối; phiên lưu vân tay của mã; khoá tạm theo người và theo địa chỉ, câu báo như nhau dù người có tồn tại hay không;
phiên theo ô "giữ tôi đăng nhập"; đăng xuất; cấp lại mật khẩu dùng một lần, chết khi mật khẩu đổi; chỗ cắm hai lớp.
Mọi dữ liệu ở `tmp_path`; mật khẩu, mã, địa chỉ đều bịa."""

import dataclasses
import logging
import unicodedata
from pathlib import Path

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import doc_vet, gieo, so_dong_vet, tai_may
from loi.hop_dong.chung import TuChoi
from loi.nguoi.dang_nhap import (CAU_CAN_HAI_LOP, CAU_HONG, KHUON_MA_PHIEN, THAM_SO_THAT, KetQuaDangNhap, MatKhauYeu,
                                 TangDangNhap, ThamSoBam, chuan_ten)
from loi.nguoi.dang_nhap import mat_khau as mk_

from .conftest import GIO, MK, NGAY, NHE, PHUT, T0, TEN_CHU, dau, nguoi_cua, so_phien, tang_cua, trong_tep, vao

HONG = KetQuaDangNhap("hong", CAU_HONG)
MK_HAI, MK_BA = "mat-khau-bia-cua-bai-so-2", "mat-khau-bia-cua-bai-so-3"
BI_MAT = "BIMATHAILOPBIACUABAI234567ABCDEF"  # bí mật hai lớp bịa


def _dong_dang_nhap(s) -> list:
    return [v.noi_dung_da_che for v in doc_vet(s.so._so_vet) if v.loai == "dang_nhap"]


# ---------- mật khẩu ----------


@bai("T1.5", lat="1.11", ma=["30.4"], cau=[], nguyen_ly=["P6"])
def test_mat_khau_bam_scrypt_muoi_rieng_tung_lan_va_chuoi_bam_hong_thi_khong_khop():
    assert THAM_SO_THAT == ThamSoBam(n=2 ** 15, r=8, p=1), "tham số bản thật không bị bài làm nhẹ"
    mot, hai = mk_.bam(MK, NHE), mk_.bam(MK, NHE)
    assert mot != hai and mot.split("$")[4] != hai.split("$")[4], "mỗi lần băm một muối riêng"
    assert mot.startswith("scrypt$16$1$1$") and MK not in mot
    assert mk_.khop(MK, mot) and mk_.khop(f"  {MK}\n", hai), "khoảng trắng hai đầu bị cắt"
    assert not mk_.khop(MK + "x", mot) and not mk_.khop(MK.upper(), mot) and not mk_.khop("", mot)
    that = mk_.bam(MK)  # một lần với tham số thật: chạy được trên máy này, và chuỗi mang đúng tham số
    assert that.startswith("scrypt$32768$8$1$") and mk_.khop(MK, that) and not mk_.khop(MK_HAI, that)
    for hong in ("", "scrypt", mot[:-3], mot.replace("scrypt", "khac"), "scrypt$3$1$1$AAAA$AAAA",
                 "scrypt$1099511627776$8$1$" + "$".join(mot.split("$")[4:]), None, 7, b"x"):
        assert mk_.khop(MK, hong) is False
    for yeu in ("", "1234567", "  1234567  ", "x" * 257, None, 12345678):
        with pytest.raises(MatKhauYeu) as loi:
            mk_.dat_luat(yeu)
        assert str(loi.value) == mk_.CAU_MAT_KHAU_NGAN
    assert mk_.dat_luat("  12345678 ") == "12345678"
    assert chuan_ten("  CHỦ   Thử ") == chuan_ten(unicodedata.normalize("NFD", "chủ thử")) == "chủ thử"
    assert chuan_ten("   ") is None and chuan_ten(None) is None and chuan_ten("x" * 1000) is None


# ---------- tạo Chủ lần đầu ----------


@bai("T1.5", lat="1.11", ma=["30.1", "30.4"], cau=[39, 61], nguyen_ly=["P6"])
def test_tao_chu_lan_dau_chi_tai_may_qua_loi_khoi_dong_roi_dang_nhap_duoc_va_dia_khong_co_mat_khau_hay_ma_phien(may):
    from loi.may_chu import khoi_dong

    may.cai()
    hop = []
    loi = may.loi = khoi_dong.khoi_dong(may.goc, may.chia, trao_dang_nhap=lambda l: hop[0].nhan_loi(l),
                                        bao=may.bao.append)
    t = TangDangNhap(loi.noi.goc_that(), tham_so_bam=NHE)
    hop.append(t)
    assert loi.so is None and not t.da_co_loi()
    with pytest.raises(TuChoi):
        vao(t)  # chưa có Chủ thì chưa có lối đăng nhập: không ai đăng nhập được
    with pytest.raises(MatKhauYeu):
        t.tao_chu(loi, "Anh Tâm", "ngan", "Bộ não A", tai_may("lan-dau"), T0)
    for ngoai in (dau("lan-dau"), dau("lan-dau", "tai_may", False), dau("lan-dau", "ngoai", True)):
        with pytest.raises(TuChoi):
            t.tao_chu(loi, "Anh Tâm", MK, "Bộ não A", ngoai, T0)
    with pytest.raises(TuChoi):
        t.tao_chu(loi, "   ", MK, "Bộ não A", tai_may("lan-dau"), T0)
    assert loi.so is None and not t.da_co_loi() and not loi.noi.he_thong.exists(), "chưa có gì được dựng"
    chu, bo_nao = t.tao_chu(loi, "  Anh   Tâm ", MK, "Bộ não A", tai_may("lan-dau"), T0)
    assert loi.so is not None and t.da_co_loi() and loi.tinh_trang().co_chu
    with pytest.raises(TuChoi):
        t.tao_chu(loi, "Người Khác", MK_HAI, "Bộ não B", tai_may("lan-hai"), T0 + 1)  # không có Chủ thứ hai
    nd = loi.so._kho.nd
    assert nd.execute("SELECT ten FROM nguoi").fetchall() == [("Anh Tâm",)]
    # tên đăng nhập không phân hoa thường, bỏ khoảng trắng đầu cuối; mật khẩu sai thì không vào
    assert vao(t, "Anh Tâm", MK_HAI, luc=T0 + 1) == HONG and nd.execute("SELECT COUNT(*) FROM phien").fetchone()[0] == 0
    kq = [vao(t, ten, MK, luc=T0 + 2 + i) for i, ten in enumerate(("Anh Tâm", "  anh TÂM ", "ANH tâm"))]
    for k in kq:
        assert (k.trang_thai, k.nguoi, k.cau) == ("duoc", chu, None) and KHUON_MA_PHIEN.fullmatch(k.ma_phien)
        assert k.ma_phien not in repr(k)
    assert len({k.ma_phien for k in kq}) == 3
    # phiên lưu vân tay của mã, không lưu mã; mật khẩu và mã phiên thô không nằm trong tệp nào của máy
    van_tay = [h[0] for h in nd.execute("SELECT van_tay_phien FROM phien")]
    assert len(van_tay) == 3 and not {k.ma_phien for k in kq} & set(van_tay)
    nd.execute("PRAGMA wal_checkpoint(FULL)")
    for bi_mat in (MK, *(k.ma_phien for k in kq)):
        assert trong_tep(may.goc, may.chia, tim=bi_mat.encode()) == []
    assert all(MK not in d and kq[0].ma_phien not in d for d in
               [h[0] or "" for h in nd.execute("SELECT noi_dung_da_che FROM vet")])
    assert bo_nao.startswith("bo_nao_")


# ---------- khoá tạm (T1.5) ----------


@bai("T1.5", lat="1.11", ma=["30.4"], cau=[], nguyen_ly=["P6", "P8"])
def test_sai_5_lan_thi_khoa_15_phut_theo_nguoi_va_theo_dia_chi_cau_bao_nhu_nhau_du_nguoi_co_hay_khong(that):
    s, t = that, tang_cua(that)
    n_phien, n_vet = so_phien(s), so_dong_vet(s.so, "dang_nhap")
    # người có thật và người không có: cùng một kết quả, từng ô
    assert vao(t, "không có ai tên này", "sai-1", dia_chi="198.51.100.1") == HONG
    assert vao(t, TEN_CHU, "sai-1", dia_chi="198.51.100.2") == HONG
    # viết hoa, viết thường, khoảng trắng, dạng Unicode khác: vẫn là MỘT bộ đếm; mỗi lần từ một địa chỉ khác
    for i, ten in enumerate(("  CHỦ THỬ", "chủ   thử ", unicodedata.normalize("NFD", "Chủ thử"), "cHỦ tHỬ"), 3):
        assert vao(t, ten, "sai-1", luc=T0 + i, dia_chi=f"198.51.100.{i}") == HONG
    assert s.dang_nhap.lan_sai("nguoi", chuan_ten(TEN_CHU))[0] == 5
    # đã đủ 5 lần: mật khẩu ĐÚNG, từ một địa chỉ sạch, cũng không vào; lần thử trong lúc khoá không đếm thêm
    assert vao(t, luc=T0 + 10, dia_chi="198.51.100.50") == HONG
    assert vao(t, luc=T0 + 15 * PHUT - 1, dia_chi="198.51.100.51") == HONG
    assert s.dang_nhap.lan_sai("nguoi", chuan_ten(TEN_CHU))[0] == 5 and "khoa_tam" in _dong_dang_nhap(s)[-1]
    # tên không có trong sổ cũng bị khoá y như thế, và vẫn cùng một câu
    for i in range(7):
        assert vao(t, "Không Có Ai", "sai-1", luc=T0 + i, dia_chi=f"198.51.100.{100 + i}") == HONG
    assert s.dang_nhap.lan_sai("nguoi", "không có ai")[0] == 5
    assert so_phien(s) == n_phien, "không lần hỏng nào thêm dòng phiên"
    assert so_dong_vet(s.so, "dang_nhap") == n_vet + 6 + 2 + 7, "mỗi lần đăng nhập một dòng vết"
    # hết 15 phút kể từ lần sai cuối thì vào được; vào được thì bộ đếm của người về 0
    luc = T0 + 6 + 15 * PHUT
    assert vao(t, luc=luc, dia_chi="198.51.100.50").trang_thai == "duoc"
    assert s.dang_nhap.lan_sai("nguoi", chuan_ten(TEN_CHU)) == (0, None)
    for i in range(4):
        assert vao(t, TEN_CHU, "sai-2", luc=luc + 1 + i, dia_chi=f"198.51.100.{60 + i}") == HONG
    assert vao(t, luc=luc + 10, dia_chi="198.51.100.70").trang_thai == "duoc", "4 lần sai chưa khoá"
    # theo địa chỉ: 5 lần sai với 5 tên khác nhau từ một địa chỉ thì địa chỉ đó bị khoá, kể cả với Chủ gõ đúng
    luc += GIO
    for i in range(5):
        assert vao(t, f"tên bịa {i}", "sai-3", luc=luc + i, dia_chi=" 203.0.113.99 ") == HONG
    assert vao(t, luc=luc + 10, dia_chi="203.0.113.99") == HONG
    assert vao(t, luc=luc + 10, dia_chi="203.0.113.100").trang_thai == "duoc"
    assert vao(t, luc=luc + 4 + 15 * PHUT, dia_chi="203.0.113.99").trang_thai == "duoc"
    # 5 lần sai mà lần sau cách lần trước quá 15 phút thì không thành khoá
    luc += 2 * GIO
    for i in range(6):
        assert vao(t, TEN_CHU, "sai-4", luc=luc + i * 16 * PHUT, dia_chi=f"192.0.2.{i}") == HONG
    assert vao(t, luc=luc + 5 * 16 * PHUT + 1, dia_chi="192.0.2.200").trang_thai == "duoc"
    for sai in (dict(dia_chi=""), dict(dia_chi=None), dict(luc="x"), dict(giu=1), dict(cong=None)):
        with pytest.raises(TuChoi):
            vao(t, **sai)
    assert vao(t, None, MK, luc=luc + 10 * GIO) == HONG and vao(t, TEN_CHU, None, luc=luc + 10 * GIO) == HONG


# ---------- cấp của người được xét trước khi mở phiên ----------


@bai("T1.5", lat="1.11", ma=["30.4"], cau=[220], nguyen_ly=["P6", "C8.2"])
def test_nguoi_bi_khoa_va_nguoi_chua_duoc_mo_khong_co_phien_du_mat_khau_dung(that, xong):
    # kho thật, ngăn chưa xong: người khác Chủ có mật khẩu đúng cũng không vào (như không có người này)
    s, t = that, tang_cua(that)
    an = gieo(s, "an", "thanh_vien")
    s.so._kho.nd.execute("INSERT INTO mat_khau SELECT ?, bam_ma_hoa, luc FROM mat_khau WHERE nguoi = ?", (an, s.chu))
    n = so_phien(s)
    assert vao(t, "Người thử an", MK) == HONG and so_phien(s) == n
    # ngăn đã xong: người đó vào được; bị khoá thì lượt đăng nhập kế hỏng và phiên đang có chết ngay
    s, t = xong, tang_cua(xong)
    binh = gieo(s, "binh", "thanh_vien")
    t._dat(s.dang_nhap, binh, MK_HAI, T0)
    kq = vao(t, "người thử BINH", MK_HAI, luc=T0 + 1)
    assert kq.trang_thai == "duoc" and nguoi_cua(s, kq.ma_phien, T0 + 2).nguoi == binh
    s.so.khoa_nguoi(s.anh, binh, T0 + 3)
    assert nguoi_cua(s, kq.ma_phien, T0 + 4) is None, "trình duyệt còn giữ mã phiên cũng không vào được"
    n = so_phien(s)
    assert vao(t, "Người thử binh", MK_HAI, luc=T0 + 5) == HONG and so_phien(s) == n


@bai("T1.5", lat="1.11", ma=["30.4"], cau=[246, 249], nguyen_ly=["P6", "C8.2"])
def test_nguoi_thu_tren_kho_thu_dung_mat_khau_ma_khong_o_cong_tai_may_thi_khong_co_phien_va_cung_mot_cau(thu):
    s, t = thu, tang_cua(thu)
    an = gieo(s, "an", "thanh_vien")
    t._dat(s.dang_nhap, an, MK_HAI, T0)
    n = so_phien(s)
    assert vao(t, "Người thử an", MK_HAI, luc=T0 + 1) == HONG and so_phien(s) == n  # `ChuaMoNgan` của `mo_phien`
    assert "chua_mo" in _dong_dang_nhap(s)[-1]
    assert vao(t, "Người thử an", MK_HAI, luc=T0 + 2, cong="tai_may", chia=True).trang_thai == "duoc"
    assert vao(t, luc=T0 + 3).trang_thai == "duoc", "Chủ vào kho thử từ cổng ngoài được (câu 246, 249)"


# ---------- phiên theo ô giữ tôi đăng nhập (câu 259) ----------


@bai("T1.5", lat="1.11", ma=["30.5"], cau=[259], nguyen_ly=["P8"])
def test_phien_khong_tick_het_sau_4_gio_nghi_hay_24_gio_co_tick_het_sau_30_ngay_nghi_hay_90_ngay(that):
    s, t = that, tang_cua(that)

    def mo(luc, **kw):
        kq = vao(t, luc=luc, **kw)
        return kq, nguoi_cua(s, kq.ma_phien, luc).phien

    # không tick: dùng đều thì sống tới đúng 24 giờ, quá là hết, và phiên bị thu hồi thật ở Sổ người
    kq, ph = mo(T0)
    assert (kq.giu, kq.song_giay) == (False, None)
    for g in (4, 8, 12, 16, 20, 24):
        assert t.xet_phien(ph, T0 + g * GIO) is True, g
    assert nguoi_cua(s, kq.ma_phien, T0 + 24 * GIO) is not None
    assert t.xet_phien(ph, T0 + 24 * GIO + 1) is False and nguoi_cua(s, kq.ma_phien, T0 + 24 * GIO + 2) is None
    assert t.xet_phien(ph, T0 + 24 * GIO + 3) is False
    # không tick: nghỉ quá 4 giờ là hết
    kq, ph = mo(T0)
    assert t.xet_phien(ph, T0 + GIO) is True
    assert t.xet_phien(ph, T0 + 5 * GIO + 1) is False and nguoi_cua(s, kq.ma_phien, T0 + 5 * GIO + 2) is None
    # có tick: nghỉ 30 ngày vẫn còn, dùng đều thì sống tới đúng 90 ngày
    kq, ph = mo(T0, giu=True)
    assert (kq.giu, kq.song_giay) == (True, 30 * 86400)
    for ngay in (30, 60, 90):
        assert t.xet_phien(ph, T0 + ngay * NGAY) is True, ngay
    assert t.xet_phien(ph, T0 + 90 * NGAY + 1) is False and nguoi_cua(s, kq.ma_phien, T0 + 90 * NGAY + 2) is None
    # có tick: nghỉ quá 30 ngày là hết
    kq, ph = mo(T0, giu=True)
    assert t.xet_phien(ph, T0 + 30 * NGAY + 1) is False
    assert t.xet_phien("phien_khong_co", T0) is False
    with pytest.raises(TuChoi):
        t.xet_phien(None, T0)
    # tên thiết bị do trình duyệt đưa không tự biến phiên ngắn thành phiên giữ lâu
    kq, ph = mo(T0, thiet_bi="giu|máy lạ")
    assert t.xet_phien(ph, T0 + 4 * GIO + 1) is False


@bai("T1.5", lat="1.11", ma=["30.4"], cau=[39], nguyen_ly=["P6"])
def test_dang_xuat_mot_phien_va_dang_xuat_moi_noi(that):
    s, t = that, tang_cua(that)
    a, b, c = (vao(t, luc=T0 + i, giu=bool(i)) for i in range(3))
    nc_a, nc_b = nguoi_cua(s, a.ma_phien, T0 + 5), nguoi_cua(s, b.ma_phien, T0 + 5)
    for gia in (dataclasses.replace(nc_a), dataclasses.replace(nc_b, phien=nc_a.phien), None, s.chu):
        with pytest.raises(TuChoi):
            t.dang_xuat(gia, T0 + 6)
        with pytest.raises(TuChoi):
            t.dang_xuat_moi_noi(gia, T0 + 6)
    assert t.dang_xuat(nc_a, T0 + 6) == 1 and t.dang_xuat(nc_a, T0 + 7) == 0
    assert nguoi_cua(s, a.ma_phien, T0 + 8) is None
    assert nguoi_cua(s, b.ma_phien, T0 + 8) is not None and nguoi_cua(s, c.ma_phien, T0 + 8) is not None
    assert t.dang_xuat_moi_noi(nc_b, T0 + 9) == 3  # hai phiên còn lại và phiên `chu-web` của đồ dùng
    assert nguoi_cua(s, b.ma_phien, T0 + 10) is None and nguoi_cua(s, c.ma_phien, T0 + 10) is None
    assert nguoi_cua(s, "chu-web", T0 + 10) is None


# ---------- đổi mật khẩu, cấp lại, lệnh cứu ----------


@bai("T1.5", lat="1.11", ma=["30.7"], cau=[39], nguyen_ly=["P6"])
def test_cap_lai_mat_khau_dung_mot_lan_song_24_gio_chet_khi_mat_khau_doi_va_khong_mo_phien(xong):
    s, t = xong, tang_cua(xong)
    an = gieo(s, "an", "thanh_vien", cua="web")
    ten_an = "Người thử an"
    m1 = t.tao_cap_lai(s.anh, an, T0)
    m2 = t.tao_cap_lai(s.anh, an, T0 + 1)
    assert m1 != m2 and KHUON_MA_PHIEN.fullmatch(m1) and KHUON_MA_PHIEN.fullmatch(m2)
    s.so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    assert trong_tep(s.goc, tim=m2.encode()) == [], "sổ chỉ cất bản băm của mã cấp lại"
    assert t.dat_bang_cap_lai(m1, MK_HAI, T0 + 2) is False, "mã cũ chết khi có mã mới"
    with pytest.raises(MatKhauYeu):
        t.dat_bang_cap_lai(m2, "ngan", T0 + 2)  # mật khẩu yếu không làm cháy mã
    n = so_phien(s)
    assert nguoi_cua(s, "an-web", T0 + 2) is not None
    assert t.dat_bang_cap_lai(m2, MK_HAI, T0 + 3) is True
    assert t.dat_bang_cap_lai(m2, MK_BA, T0 + 4) is False, "dùng một lần"
    assert so_phien(s) == n, "đường dẫn cấp lại chỉ đặt mật khẩu, không mở phiên"
    assert nguoi_cua(s, "an-web", T0 + 4) is None, "mật khẩu đổi thì phiên cũ chết"
    kq = vao(t, "người thử AN", MK_HAI, luc=T0 + 5)
    assert kq.trang_thai == "duoc"
    # mật khẩu đổi (người tự đổi) thì đường dẫn cấp lại đang chờ chết, phiên ở các nơi khác chết, mật khẩu cũ hết dùng
    m3 = t.tao_cap_lai(s.anh, an, T0 + 6)
    nc_an = nguoi_cua(s, kq.ma_phien, T0 + 6)
    assert t.doi_mat_khau(nc_an, "mat-khau-cu-sai", MK_BA, T0 + 7) is False
    with pytest.raises(MatKhauYeu):
        t.doi_mat_khau(nc_an, MK_HAI, "ngan", T0 + 7)
    with pytest.raises(TuChoi):
        t.doi_mat_khau(dataclasses.replace(nc_an), MK_HAI, MK_BA, T0 + 7)
    noi_khac = vao(t, ten_an, MK_HAI, luc=T0 + 7, thiet_bi="máy khác")
    assert t.doi_mat_khau(nc_an, MK_HAI, MK_BA, T0 + 8) is True
    assert nguoi_cua(s, kq.ma_phien, T0 + 9) is not None, "phiên đang dùng được giữ (như Javis)"
    assert nguoi_cua(s, noi_khac.ma_phien, T0 + 9) is None, "các nơi khác bị đăng xuất"
    assert t.dat_bang_cap_lai(m3, "mat-khau-cua-ke-nhat-link", T0 + 9) is False, "link cấp lại chết khi mật khẩu đổi"
    assert vao(t, ten_an, MK_HAI, luc=T0 + 10) == HONG and vao(t, ten_an, MK_BA, luc=T0 + 11).trang_thai == "duoc"
    # quá 24 giờ thì hết; mã sai khuôn, mã lạ: sai
    m4 = t.tao_cap_lai(s.anh, an, T0 + 20)
    assert t.dat_bang_cap_lai(m4, MK_HAI, T0 + 20 + 24 * GIO + 1) is False
    assert t.dat_bang_cap_lai("x" * 43, MK_HAI, T0 + 30) is False and t.dat_bang_cap_lai(None, MK_HAI, T0 + 30) is False
    assert vao(t, ten_an, MK_BA, luc=T0 + 40).trang_thai == "duoc"
    # chỉ Chủ bấm cấp lại, và cho người khác; Chủ quên thì lệnh cứu tại máy
    nc_an = nguoi_cua(s, vao(t, ten_an, MK_BA, luc=T0 + 41).ma_phien, T0 + 41)
    for ai, cho in ((nc_an, s.chu), (nc_an, an), (s.anh, s.chu), (dataclasses.replace(s.anh), an), (s.anh, None)):
        with pytest.raises(TuChoi):
            t.tao_cap_lai(ai, cho, T0 + 42)
    # sai mật khẩu cũ 5 lần thì 15 phút không đổi được, kể cả khi gõ đúng
    for i in range(5):
        assert t.doi_mat_khau(nc_an, "sai-cu", MK_HAI, T0 + 50 + i) is False
    assert t.doi_mat_khau(nc_an, MK_BA, MK_HAI, T0 + 60) is False
    assert t.doi_mat_khau(nc_an, MK_BA, MK_HAI, T0 + 55 + 15 * PHUT) is True


@bai("T1.5", lat="1.11", ma=["30.7"], cau=[61], nguyen_ly=["P6"])
def test_lenh_cuu_mat_khau_chi_o_cong_tai_may_co_chia_va_bo_khoa_tam_cua_ten_do(that):
    s, t = that, tang_cua(that)
    kq = vao(t)
    for i in range(5):
        vao(t, TEN_CHU, "sai", luc=T0 + i, dia_chi=f"198.51.100.{i}")
    assert vao(t, luc=T0 + 10) == HONG
    for d in (dau("x"), dau("x", "tai_may", False), dau("x", "ngoai", True), None):
        with pytest.raises(TuChoi):
            t.cuu_mat_khau(TEN_CHU, MK_HAI, d, T0 + 11)
    with pytest.raises(MatKhauYeu):
        t.cuu_mat_khau(TEN_CHU, "ngan", tai_may("x"), T0 + 11)
    assert t.cuu_mat_khau("không có ai", MK_HAI, tai_may("x"), T0 + 11) is False
    assert vao(t, luc=T0 + 12) == HONG
    assert t.cuu_mat_khau("  chủ THỬ ", MK_HAI, tai_may("x"), T0 + 13) is True
    assert nguoi_cua(s, kq.ma_phien, T0 + 14) is None, "mọi phiên cũ chết"
    assert vao(t, luc=T0 + 15) == HONG and vao(t, TEN_CHU, MK_HAI, luc=T0 + 16).trang_thai == "duoc"


# ---------- chỗ cắm hai lớp (câu 272: tuỳ chọn) ----------


@bai("T1.4", lat="1.11", ma=["30.8"], cau=[61, 272], nguyen_ly=["P6"])
def test_ai_bat_hai_lop_thi_bi_hoi_ma_truoc_khi_mo_phien_ai_chua_bat_thi_vao_thang(that):
    s, t = that, tang_cua(that)
    assert vao(t).trang_thai == "duoc", "chưa bật hai lớp: vào thẳng, kể cả Chủ (câu 272)"
    s.dang_nhap.dat_bi_mat_hai_lop(s.chu, BI_MAT, T0)
    n, da_goi = so_phien(s), []
    can = KetQuaDangNhap("can_hai_lop", CAU_CAN_HAI_LOP)
    assert vao(t, luc=T0 + 1) == can and vao(t, luc=T0 + 1, ma_hai_lop="  ") == can
    assert vao(t, TEN_CHU, "sai", luc=T0 + 1) == HONG, "sai mật khẩu thì không lộ người này có hai lớp"
    assert s.dang_nhap.lan_sai("nguoi", chuan_ten(TEN_CHU))[0] == 1, "dừng ở bước hỏi mã không đếm là lần sai"
    assert vao(t, luc=T0 + 2, ma_hai_lop="123456") == HONG, "chưa cắm hàm kiểm mà người đã bật hai lớp: đóng"

    def kiem(loi, nguoi, ma, luc):
        da_goi.append((loi is s.dang_nhap, nguoi, ma, luc))
        if ma == "000000":
            raise RuntimeError("hàm kiểm hỏng giữa chừng")
        return ma == "654321"

    t.dat_kiem_hai_lop(kiem)
    assert vao(t, luc=T0 + 3, ma_hai_lop="111111") == HONG and vao(t, luc=T0 + 4, ma_hai_lop="000000") == HONG
    assert so_phien(s) == n and "sai_hai_lop" in _dong_dang_nhap(s)[-1]
    assert s.dang_nhap.lan_sai("nguoi", chuan_ten(TEN_CHU))[0] == 4
    kq = vao(t, luc=T0 + 5, ma_hai_lop=" 654321 ")
    assert kq.trang_thai == "duoc" and so_phien(s) == n + 1 and da_goi[-1] == (True, s.chu, "654321", T0 + 5)
    assert vao(t, TEN_CHU, "sai", luc=T0 + 6, ma_hai_lop="654321") == HONG and len(da_goi) == 3, \
        "mật khẩu sai thì hàm kiểm mã không được gọi"
    with pytest.raises(TuChoi):
        t.dat_kiem_hai_lop(None)


# ---------- không gì bí mật vào nhật ký, vết, lời lỗi; tầng không cầm kho ----------


@bai("T1.5", lat="1.11", ma=["30.4"], cau=[], nguyen_ly=["P6"])
def test_mat_khau_ma_hai_lop_ma_phien_khong_vao_nhat_ky_vet_hay_loi_loi(that, caplog):
    s, t = that, tang_cua(that)
    caplog.set_level(logging.DEBUG)
    mk_sai, ma_hl = "MAT-KHAU-SAI-DAC-BIET-93", "MA-HAI-LOP-DAC-BIET-771"

    def kiem(loi, nguoi, ma, luc):
        raise RuntimeError(f"hỏng giữa chừng với mã {ma}")

    assert vao(t, TEN_CHU, mk_sai) == HONG
    kq = vao(t, luc=T0 + 1)
    s.dang_nhap.dat_bi_mat_hai_lop(s.chu, BI_MAT, T0 + 2)
    t.dat_kiem_hai_lop(kiem)
    assert vao(t, luc=T0 + 3, ma_hai_lop=ma_hl) == HONG  # lỗi giữa chừng
    loi_loi = []
    for goi in (lambda: vao(t, TEN_CHU, mk_sai, luc=object()), lambda: t.xet_phien(kq.ma_phien.encode(), T0),
                lambda: t.dat_bang_cap_lai(kq.ma_phien, "ngan", T0), lambda: t.tao_chu(s, "x", "y" * 300, "z", None, T0)):
        with pytest.raises((TuChoi, MatKhauYeu)) as bat:
            goi()
        loi_loi.append(str(bat.value))
    nhat_ky = caplog.text + "\n".join(loi_loi) + "\n".join(d or "" for d in
                                                           [v.noi_dung_da_che for v in doc_vet(s.so._so_vet)])
    for cam in (mk_sai, MK, ma_hl, kq.ma_phien, BI_MAT, "y" * 300):
        assert cam not in nhat_ky
    assert kq.ma_phien not in repr(kq) and kq.ma_phien not in str(kq)
    # lối đăng nhập không nằm ở ô nào của tầng, không hàm công khai nào trả nó ra
    assert not [v for v in vars(t).values() if v is s.dang_nhap]
    with pytest.raises(TuChoi):
        t.nhan_loi(s.dang_nhap)  # không nhận lần hai
    with pytest.raises(TuChoi):
        TangDangNhap(s.noi.goc_that(), tham_so_bam=NHE).nhan_loi(s.so)  # không nhận vật khác lối đăng nhập


@bai("T1.5", lat="1.11", ma=[], cau=[], nguyen_ly=["P6"])
def test_quet_tang_dang_nhap_khong_mo_kho_khong_cam_ket_noi_khong_ghi_nhat_ky_khong_tu_dung_chu():
    thu_muc = Path(__file__).resolve().parents[3] / "loi" / "nguoi" / "dang_nhap"
    tep = {t.name: t.read_text(encoding="utf-8") for t in thu_muc.glob("*.py")}
    assert {"__init__.py", "mat_khau.py", "tang.py"} <= set(tep)
    cam = ("sqlite3", "loi.kho", "import logging", "print(", "mo_so_nguoi", "dung_chu_dau_tien", "_so_vet", "._kho",
           "_them_", "nhan_dien(", "cau_hinh", "khoa_loi", "dong_dau")
    assert [(ten, c) for ten, nguon in tep.items() for c in cam if c in nguon] == []
    assert "\u2014" not in "".join(tep.values()) and "\u2013" not in "".join(tep.values())
