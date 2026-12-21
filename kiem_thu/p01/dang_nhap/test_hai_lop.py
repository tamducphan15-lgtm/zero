"""Lát 1.11, phiên 1.11b: hai lớp TUỲ CHỌN (câu 272), mã dự phòng, tắt hai lớp.

Mã theo giờ đúng chuẩn TOTP (RFC 6238); bật thì phải gõ một mã đúng mới coi là đã bật; mã dự phòng hiện một lần, sổ chỉ
cất vân tay; ai đã bật thì sau mật khẩu đúng bị hỏi mã, ai chưa bật thì vào thẳng, kể cả Chủ; nhận lệch một bước; một
mã không dùng lại được; mã dự phòng dùng một lần; gõ sai mã cũng đếm vào khoá tạm; tắt hai lớp cần mật khẩu.
Mọi dữ liệu ở `tmp_path`; giờ là giờ giả do bài đưa, không bài nào ngủ chờ; mật khẩu, bí mật, mã đều bịa."""

import dataclasses
import itertools
import logging
import re

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import doc_vet, gieo, tai_may
from loi.hop_dong.chung import TuChoi
from loi.nguoi.dang_nhap import CAU_CAN_HAI_LOP, CAU_HONG, KetQuaDangNhap, TinhTrangHaiLop, chuan_ten
from loi.nguoi.dang_nhap import hai_lop as hl

from .conftest import GIO, MK, PHUT, T0, TEN_CHU, dau, nguoi_cua, so_phien, tang_cua, trong_tep, vao

HONG = KetQuaDangNhap("hong", CAU_HONG)
CAN = KetQuaDangNhap("can_hai_lop", CAU_CAN_HAI_LOP)
MK_HAI = "mat-khau-bia-cua-bai-so-2"
KHUON_DU_PHONG = re.compile(r"[A-HJKMNP-Z2-9]{4}-[A-HJKMNP-Z2-9]{4}")
_so_dia_chi = itertools.count(1)


def v(t, *a, **kw):
    """Một lần đăng nhập từ một địa chỉ chưa dùng, để bộ đếm theo địa chỉ không lẫn vào điều bài đang xét."""
    i = next(_so_dia_chi)
    return vao(t, *a, dia_chi=f"198.51.{i // 250}.{i % 250 + 1}", **kw)


def ma_luc(bi_mat: str, luc: int, lech: int = 0) -> str:
    """Mã 6 số mà app của người dùng hiện ở giờ `luc`, hay ở bước lệch đi `lech` bước."""
    return hl.ma_cua_buoc(bi_mat, luc // hl.CHU_KY + lech)


def bat(t, nc, luc: int):
    """Bật hai lớp cho người của ngữ cảnh `nc`: trả (bí mật, các mã dự phòng)."""
    cho = t.bat_dau_hai_lop(nc, luc)
    return cho.bi_mat, t.xac_nhan_hai_lop(nc, ma_luc(cho.bi_mat, luc + 1), luc + 1)


def _dong_dang_nhap(s) -> list:
    return [d.noi_dung_da_che for d in doc_vet(s.so._so_vet) if d.loai == "dang_nhap"]


def _chu_vao(s, t, luc=T0):
    kq = vao(t, luc=luc)
    return nguoi_cua(s, kq.ma_phien, luc)


# ---------- phép tính thuần ----------


@bai("T1.4", lat="1.11", ma=["30.8", "30.9"], cau=[], nguyen_ly=["P8"])
def test_ma_theo_gio_dung_chuan_rfc_6238_nhan_lech_mot_buoc_va_ma_du_phong_de_chep_tay():
    rfc = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"  # bí mật mẫu của RFC 6238 ("12345678901234567890"), ai cũng biết
    for giay, ma in ((59, "287082"), (1111111109, "081804"), (1111111111, "050471"), (1234567890, "005924"),
                     (2000000000, "279037")):
        assert hl.ma_cua_buoc(rfc, giay // 30) == ma and ma_luc(rfc, giay * 1000) == ma
    assert hl.CHU_KY == 30_000 and hl.SO_MA_DU_PHONG == 10
    luc = 1234567890 * 1000
    buoc = luc // hl.CHU_KY
    for lech in (-1, 0, 1):
        assert hl.buoc_khop(rfc, ma_luc(rfc, luc, lech), luc) == buoc + lech
    assert hl.buoc_khop(rfc, ma_luc(rfc, luc, -2), luc) is None and hl.buoc_khop(rfc, ma_luc(rfc, luc, 2), luc) is None
    assert hl.buoc_khop("da_tat", "005924", luc) is None and hl.buoc_khop(rfc, "00592", luc) is None
    assert hl.chi_so(" 005 924 ") == "005924" and hl.chi_so("0059245") is None and hl.chi_so("ABCD-EFGH") is None
    assert hl.chi_so(None) is None and hl.chi_so(5924) is None
    mot, hai = hl.sinh_bi_mat(), hl.sinh_bi_mat()
    assert mot != hai and len(mot) == 32 and hl.la_bi_mat(mot) and hl.la_bi_mat(rfc)
    assert not hl.la_bi_mat("da_tat") and not hl.la_bi_mat("") and not hl.la_bi_mat(None) and not hl.la_bi_mat("abc")
    duong = hl.duong_otpauth(mot, "  Anh: Tâm\n")
    assert duong.startswith("otpauth://totp/Zero%3A") and f"?secret={mot}&issuer=Zero" in duong
    assert "T%C3%A2m" in duong and "\n" not in duong and "Anh%3A" not in duong, "tên có dấu giữ nguyên, bỏ dấu hai chấm"
    assert hl.duong_otpauth(mot, "").startswith("otpauth://totp/Zero%3A")
    cac_ma = hl.sinh_ma_du_phong()
    assert len(cac_ma) == len(set(cac_ma)) == 10 and all(KHUON_DU_PHONG.fullmatch(m) for m in cac_ma)
    assert hl.chuan_ma_du_phong(cac_ma[0].lower().replace("-", "  ")) == cac_ma[0]
    assert hl.chuan_ma_du_phong("ABCD-EFG") is None and hl.chuan_ma_du_phong(None) is None
    assert hl.chuan_ma_du_phong("ABCD-EFGH-J") is None


# ---------- bật ----------


@bai("T1.4", lat="1.11", ma=["30.8", "30.9"], cau=[272], nguyen_ly=["P6"])
def test_bat_hai_lop_phai_go_mot_ma_dung_moi_bat_ma_du_phong_hien_mot_lan_so_chi_cat_van_tay(that, caplog):
    s, t = that, tang_cua(that)
    caplog.set_level(logging.DEBUG)
    nc = _chu_vao(s, t)
    assert t.tinh_trang_hai_lop(nc) == TinhTrangHaiLop(False, 0)
    assert t.xac_nhan_hai_lop(nc, "123456", T0) is None, "chưa bấm bật thì không có gì để xác nhận"
    cho = t.bat_dau_hai_lop(nc, T0 + 1, "Chủ thử")
    assert hl.la_bi_mat(cho.bi_mat) and cho.duong_otpauth == hl.duong_otpauth(cho.bi_mat, "Chủ thử")
    assert cho.het_luc == T0 + 1 + 15 * PHUT and cho.bi_mat not in repr(cho) and cho.bi_mat not in str(cho)
    # chưa gõ mã đúng thì CHƯA bật: đăng nhập vẫn vào thẳng, sổ chưa có gì
    assert v(t, luc=T0 + 2).trang_thai == "duoc" and t.tinh_trang_hai_lop(nc).bat is False
    assert t.xac_nhan_hai_lop(nc, ma_luc(cho.bi_mat, T0 + 3, 5), T0 + 3) is None
    assert t.xac_nhan_hai_lop(nc, "không phải mã", T0 + 3) is None and t.tinh_trang_hai_lop(nc).bat is False
    # quá 15 phút thì lần bật dở hết hạn, phải bấm bật lại; bí mật mới khác bí mật cũ, mã của bí mật cũ không bật được
    tre = T0 + 1 + 15 * PHUT
    assert t.xac_nhan_hai_lop(nc, ma_luc(cho.bi_mat, tre), tre) is None
    cho2 = t.bat_dau_hai_lop(nc, tre + 1)
    assert cho2.bi_mat != cho.bi_mat
    assert t.xac_nhan_hai_lop(nc, ma_luc(cho.bi_mat, tre + 2), tre + 2) is None
    cac_ma = t.xac_nhan_hai_lop(nc, ma_luc(cho2.bi_mat, tre + 3), tre + 3)
    assert type(cac_ma) is tuple and len(set(cac_ma)) == 10 and all(KHUON_DU_PHONG.fullmatch(m) for m in cac_ma)
    assert t.tinh_trang_hai_lop(nc) == TinhTrangHaiLop(True, 10)
    assert s.so._kho.nd.execute("SELECT hai_lop FROM nguoi WHERE ma = ?", (s.chu,)).fetchone() == (1,)
    assert t.xac_nhan_hai_lop(nc, ma_luc(cho2.bi_mat, tre + 4), tre + 4) is None, "mã dự phòng chỉ hiện một lần"
    with pytest.raises(TuChoi):
        t.bat_dau_hai_lop(nc, tre + 5)  # đang bật: phải tắt (cần mật khẩu) rồi mới bật lại được
    assert v(t, luc=tre + 6) == CAN, "từ giờ đăng nhập hỏi mã"
    # bí mật và mã dự phòng không nằm ở tệp nào dưới gốc, không vào nhật ký, vết; ngữ cảnh giả bị từ chối
    s.so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    vet = "\n".join(d.noi_dung_da_che or "" for d in doc_vet(s.so._so_vet))
    for kin in (cho.bi_mat, cho2.bi_mat, *cac_ma):
        assert trong_tep(s.goc, tim=kin.encode()) == [] and kin not in vet and kin not in caplog.text
    gia = dataclasses.replace(nc)
    for goi in (lambda: t.tinh_trang_hai_lop(gia), lambda: t.bat_dau_hai_lop(gia, T0), lambda: t.xac_nhan_hai_lop(
            gia, "123456", T0), lambda: t.tat_hai_lop_bang_mat_khau(gia, MK, "123456", T0), lambda: t.sinh_lai_ma_du_phong(gia, MK, T0),
                lambda: t.bat_dau_hai_lop(nc, "x")):
        with pytest.raises(TuChoi):
            goi()


# ---------- đăng nhập khi đã bật (T1.4 theo câu 272) ----------


@bai("T1.4", lat="1.11", ma=["30.4", "30.8", "30.9"], cau=[61, 272], nguyen_ly=["P6", "P8"])
def test_ai_bat_thi_dang_nhap_hoi_ma_nhan_lech_mot_buoc_ma_khong_dung_lai_ma_du_phong_mot_lan_sai_ma_dem_khoa_tam(xong):
    s, t = xong, tang_cua(xong)
    an = gieo(s, "an", "thanh_vien")
    t._dat(s.dang_nhap, an, MK_HAI, T0)
    nc = _chu_vao(s, t)
    assert v(t, "Người thử an", MK_HAI).trang_thai == "duoc" and v(t).trang_thai == "duoc", \
        "chưa bật thì vào thẳng, kể cả Chủ (câu 272)"
    bi_mat, cac_ma = bat(t, nc, T0 + 1)
    dem = lambda: s.dang_nhap.lan_sai("nguoi", chuan_ten(TEN_CHU))[0]  # noqa: E731
    b, n = T0 + 10 * PHUT, so_phien(s)
    # thiếu mã: dừng lại hỏi mã, chưa có phiên; mã lệch hai bước hay không phải mã: hỏng, có đếm
    assert v(t, luc=b) == CAN and v(t, luc=b, ma_hai_lop="  ") == CAN and dem() == 0
    for sai in (ma_luc(bi_mat, b, -2), ma_luc(bi_mat, b, 2), "khong-phai-ma"):
        assert v(t, luc=b, ma_hai_lop=sai) == HONG
    assert so_phien(s) == n and dem() == 3 and "sai_hai_lop" in _dong_dang_nhap(s)[-1]
    # lệch một bước (đồng hồ điện thoại chậm) vẫn nhận; mã vừa dùng không dùng lại được
    cu = ma_luc(bi_mat, b, -1)
    assert v(t, luc=b + 1, ma_hai_lop=cu).trang_thai == "duoc" and dem() == 0 and so_phien(s) == n + 1
    assert v(t, luc=b + 2, ma_hai_lop=cu) == HONG, "một mã không dùng lại được"
    nay = ma_luc(bi_mat, b)
    assert v(t, luc=b + 3, ma_hai_lop=f" {nay[:3]} {nay[3:]} ").trang_thai == "duoc"
    assert v(t, luc=b + 4, ma_hai_lop=nay) == HONG and v(t, luc=b + 4, ma_hai_lop=cu) == HONG
    assert v(t, luc=b + 5, ma_hai_lop=ma_luc(bi_mat, b, 1)).trang_thai == "duoc", "đồng hồ điện thoại nhanh một bước"
    assert v(t, luc=b + hl.CHU_KY, ma_hai_lop=ma_luc(bi_mat, b + hl.CHU_KY)) == HONG, "bước đó đã dùng rồi"
    assert v(t, luc=b + 2 * hl.CHU_KY, ma_hai_lop=ma_luc(bi_mat, b + 2 * hl.CHU_KY)).trang_thai == "duoc"
    # mã dự phòng vào được thay mã 6 số, gõ kiểu nào cũng nhận, mỗi mã một lần
    c = b + 5 * PHUT
    assert v(t, luc=c, ma_hai_lop=cac_ma[0]).trang_thai == "duoc"
    assert v(t, luc=c + 1, ma_hai_lop=cac_ma[0]) == HONG, "mã dự phòng dùng một lần"
    assert v(t, luc=c + 2, ma_hai_lop=cac_ma[1].lower().replace("-", " ")).trang_thai == "duoc"
    assert t.tinh_trang_hai_lop(nc) == TinhTrangHaiLop(True, 8)
    # sai mã 5 lần thì bị khoá tạm như sai mật khẩu: mã đúng cũng không vào, hết 15 phút mới vào được
    d, n = c + GIO, so_phien(s)
    for i in range(5):
        assert v(t, luc=d + i, ma_hai_lop=ma_luc(bi_mat, d, 7 + i)) == HONG
    assert dem() == 5 and v(t, luc=d + 10, ma_hai_lop=ma_luc(bi_mat, d + 10)) == HONG
    assert "khoa_tam" in _dong_dang_nhap(s)[-1] and so_phien(s) == n
    assert v(t, luc=d + 16 * PHUT, ma_hai_lop=ma_luc(bi_mat, d + 16 * PHUT)).trang_thai == "duoc"
    # người khác chưa bật vẫn vào thẳng; mã của Chủ không giúp gì ai khác
    assert v(t, "Người thử an", MK_HAI, luc=d + GIO).trang_thai == "duoc"


# ---------- tắt, sinh lại mã dự phòng, cứu tại máy ----------


@bai("T1.4", lat="1.11", ma=["30.3", "30.9", "30.10"], cau=[272, 284], nguyen_ly=["P6", "C8.2"])
def test_tat_hai_lop_can_mat_khau_va_mot_ma_sinh_lai_ma_du_phong_thi_bo_cu_het_va_lenh_cuu_hai_lop_chi_tai_may(that):
    s, t = that, tang_cua(that)
    nc = _chu_vao(s, t)
    assert t.sinh_lai_ma_du_phong(nc, MK, T0) is None and t.tat_hai_lop_bang_mat_khau(nc, MK, None, T0) is True, "chưa bật: không có gì"
    bi_mat, cac_ma = bat(t, nc, T0 + 1)
    b = T0 + 10 * PHUT
    # sinh lại mã dự phòng: cần mật khẩu; bộ cũ hết hiệu lực ngay
    assert t.sinh_lai_ma_du_phong(nc, "sai-mat-khau", b) is None and t.tinh_trang_hai_lop(nc).ma_du_phong_con == 10
    moi = t.sinh_lai_ma_du_phong(nc, MK, b + 1)
    assert len(set(moi)) == 10 and not set(moi) & set(cac_ma) and t.tinh_trang_hai_lop(nc).ma_du_phong_con == 10
    assert v(t, luc=b + 2, ma_hai_lop=cac_ma[0]) == HONG and v(t, luc=b + 3, ma_hai_lop=moi[0]).trang_thai == "duoc"
    # tắt (như Javis, mã 30.10): cần mật khẩu VÀ một mã hai lớp hay mã dự phòng. Sai mật khẩu, thiếu mã, sai mã thì
    # vẫn bật, và mã dự phòng đưa kèm mật khẩu sai không bị tiêu
    truoc = doc_vet(s.so._so_vet)
    assert t.tat_hai_lop_bang_mat_khau(nc, "sai-mat-khau", moi[1], b + 4) is False and v(t, luc=b + 5) == CAN
    for thieu in (None, "000000", "AAAA-BBBB"):  # ba lần sai mã cũng đếm vào khoá tạm của việc này
        assert t.tat_hai_lop_bang_mat_khau(nc, MK, thieu, b + 5) is False, thieu
    assert t.tinh_trang_hai_lop(nc) == TinhTrangHaiLop(True, 9) and v(t, luc=b + 5) == CAN
    assert t.tat_hai_lop_bang_mat_khau(nc, MK, moi[1], b + 6) is True
    # câu 284: các việc trên không xoá, không đổi thứ tự dòng vết nào đã có; sổ vết vẫn lành
    sau = doc_vet(s.so._so_vet)
    assert len(sau) > len(truoc) and sau[:len(truoc)] == truoc and s.so.kiem_so_vet().lanh
    assert t.tinh_trang_hai_lop(nc) == TinhTrangHaiLop(False, 0) and v(t, luc=b + 7).trang_thai == "duoc"
    assert s.so._kho.nd.execute("SELECT hai_lop FROM nguoi WHERE ma = ?", (s.chu,)).fetchone() == (0,)
    s.so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    assert trong_tep(s.goc, tim=bi_mat.encode()) == []
    # bật lại được, bằng bí mật mới; mã của bí mật cũ và mã dự phòng cũ không vào được
    c = b + GIO
    bi_mat_2, cac_ma_2 = bat(t, nc, c)
    assert bi_mat_2 != bi_mat and v(t, luc=c + PHUT) == CAN
    assert v(t, luc=c + PHUT, ma_hai_lop=ma_luc(bi_mat, c + PHUT)) == HONG
    assert v(t, luc=c + PHUT, ma_hai_lop=moi[1]) == HONG
    assert v(t, luc=c + PHUT, ma_hai_lop=ma_luc(bi_mat_2, c + PHUT)).trang_thai == "duoc"
    # mất điện thoại và hết mã dự phòng: lệnh cứu, chỉ ở cổng tại máy có chìa
    for khong in (dau("x"), dau("x", "tai_may", False), dau("x", "ngoai", True), None):
        with pytest.raises(TuChoi):
            t.cuu_hai_lop(TEN_CHU, khong, c + 2 * PHUT)
    assert t.cuu_hai_lop("không có ai", tai_may("x"), c + 2 * PHUT) is False and v(t, luc=c + 2 * PHUT) == CAN
    assert t.cuu_hai_lop("  chủ THỬ ", tai_may("x"), c + 3 * PHUT) is True
    assert v(t, luc=c + 4 * PHUT).trang_thai == "duoc" and t.tinh_trang_hai_lop(nc) == TinhTrangHaiLop(False, 0)
    assert s.dang_nhap.dung_ma_du_phong(s.chu, cac_ma_2[0], c + 4 * PHUT) is False, "mã dự phòng cũ hết dùng"
    # sai mật khẩu 5 lần thì 15 phút không tắt, không sinh lại được, kể cả khi gõ đúng (chung bộ đếm với đổi mật khẩu)
    _, du_phong_3 = bat(t, nc, c + GIO)
    d = c + 2 * GIO
    for i in range(5):
        assert t.tat_hai_lop_bang_mat_khau(nc, "sai", du_phong_3[0], d + i) is False
    assert t.tat_hai_lop_bang_mat_khau(nc, MK, du_phong_3[0], d + 10) is False and t.sinh_lai_ma_du_phong(nc, MK, d + 10) is None
    assert t.tat_hai_lop_bang_mat_khau(nc, MK, du_phong_3[0], d + 16 * PHUT) is True
