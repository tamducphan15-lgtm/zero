"""Lát 1.11, phiên 1.11c, phần nối vào cửa vào của lát 1.10: mỗi lượt của cửa web, cửa vào của lõi hỏi tầng đăng nhập
phiên còn hạn không (câu 259), và hai lớp là tuỳ chọn (câu 272). Hai bài quét MỌI đường đòi người của bảng khai thật:
có đường mới là tự thêm. Mọi dữ liệu ở `tmp_path`; tên, mật khẩu, giờ đều bịa."""

from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.p01.dang_nhap.conftest import MK, NHE, TEN_WEB
from kiem_thu.p01.khung.test_cua_vao import CHIA, goi
from kiem_thu.p01.nguoi.conftest import T0, dau, tai_may
from loi.nguoi.dang_nhap import hai_lop as hl

GIO, NGAY = 3_600_000, 86_400_000


def _dung(may):
    """Máy có Chủ (tạo qua tầng đăng nhập), MỘT tầng đăng nhập nối vào lối khởi động, cửa vào thật với giờ do bài đặt."""
    from loi.may_chu import khoi_dong
    from loi.may_chu.cua_vao import CuaVao
    from loi.may_chu.mo_tai_may import LoiMoTaiMay
    from may_chu.khung.khai import gom_bang
    from may_chu.khung.ung_dung import Khung, cua_vao_web, dung_hai_ung_dung

    may.cai()
    k = SimpleNamespace(may=may, gio=T0)
    may.loi = k.loi = khoi_dong.khoi_dong_co_dang_nhap(may.goc, may.chia, bao=may.bao.append, tham_so_bam=NHE)
    k.tang = k.loi.dang_nhap
    k.chu, k.a = k.tang.tao_chu(k.loi, TEN_WEB, MK, "Bộ não A", tai_may("lan-dau"), T0)
    k.loi.so._da_thay(k.chu, T0)
    k.bang = gom_bang()
    k.ung = dung_hai_ung_dung(Khung(k.loi, LoiMoTaiMay(CHIA, gio=lambda: k.gio),
                                    cua_vao_web(CuaVao(k.loi, gio=lambda: k.gio))), k.bang)
    k.duong = sorted({d.duong_dan for cac in k.bang.values() for d in cac if d.phuong_thuc == "GET"
                      and "{" not in d.duong_dan and "ngoai" in d.cong and set(d.ai_duoc_vao) & {"da_dang_nhap", "chu"}})
    assert {"/vao/toi", "/tai-khoan/toi", "/tai-khoan/hai-lop"} <= set(k.duong)
    return k


def _vao(k, luc, **kw):
    return k.tang.dang_nhap(TEN_WEB, MK, dia_chi="203.0.113.9", cong="ngoai", co_chia_tai_may=False, luc=luc, **kw)


def _ma(k, ma_phien: str, luc: int) -> set:
    """Mã trả lời của MỌI đường đọc đòi người, ở giờ `luc`, với bánh phiên này."""
    k.gio = luc
    return {goi(k, "GET", d, ai=ma_phien).status_code for d in k.duong}


@pytest.mark.cham  # quét mọi đường đòi người ở hơn hai chục mốc giờ: chỉ ở tầng cuối lát
@bai("T1.2", lat="1.10", ma=["35.73"], cau=[259], nguyen_ly=["P6"])
def test_T1_2_phien_het_han_theo_o_giu_toi_dang_nhap_thi_khong_duong_doi_nguoi_nao_con_vao_duoc(may):
    k = _dung(may)
    nghi, deu = _vao(k, T0).ma_phien, _vao(k, T0).ma_phien  # không tick
    giu_nghi, giu_deu = _vao(k, T0, giu=True).ma_phien, _vao(k, T0, giu=True).ma_phien  # có tick
    for ma in (nghi, deu, giu_nghi, giu_deu):
        assert _ma(k, ma, T0 + 3 * GIO) == {200}
    # không tick: nghỉ quá 4 giờ là hết, ở mọi đường; phiên bị thu hồi thật (vặn giờ về cũng không vào lại được)
    assert _ma(k, deu, T0 + 6 * GIO) == {200}
    assert _ma(k, nghi, T0 + 7 * GIO + 1) == {403} and _ma(k, nghi, T0 + 3 * GIO) == {403}
    # không tick, dùng đều: tối đa 24 giờ từ lúc đăng nhập
    for gio in (9, 12, 15, 18, 21, 24):
        assert _ma(k, deu, T0 + gio * GIO) == {200}, gio
    assert _ma(k, deu, T0 + 24 * GIO + 1) == {403}
    # có tick: qua 24 giờ vẫn còn; nghỉ quá 30 ngày là hết; dùng đều thì tới 90 ngày phải đăng nhập lại
    assert _ma(k, giu_nghi, T0 + 25 * GIO) == {200}
    for ngay in (25, 50, 75, 90):
        assert _ma(k, giu_deu, T0 + ngay * NGAY) == {200}, ngay
    assert _ma(k, giu_nghi, T0 + 50 * NGAY) == {403}
    assert _ma(k, giu_deu, T0 + 90 * NGAY + 1) == {403}
    for ma in (nghi, deu, giu_nghi, giu_deu):
        assert _ma(k, ma, T0 + 90 * NGAY + 2) == {403}


@bai("T1.2", lat="1.10", ma=["35.73"], cau=[272], nguyen_ly=["P6"])
def test_T1_2_hai_lop_tuy_chon_chu_chua_bat_thi_vao_thang_da_bat_ma_thieu_ma_thi_khong_duong_nao_mo(may):
    k = _dung(may)
    # Chủ chưa bật hai lớp: đăng nhập vào thẳng, mọi đường mở, không bị ép bật
    kq = _vao(k, T0)
    assert kq.trang_thai == "duoc" and _ma(k, kq.ma_phien, T0 + 1) == {200}
    # Chủ tự bật: từ đó đăng nhập thiếu mã thì không có phiên, không đường đòi người nào mở
    nc = k.loi.so.nhan_dien("web", dau(kq.ma_phien), T0 + 2)
    cho = k.tang.bat_dau_hai_lop(nc, T0 + 2)
    du_phong = k.tang.xac_nhan_hai_lop(nc, hl.ma_cua_buoc(cho.bi_mat, (T0 + 3) // hl.CHU_KY), T0 + 3)
    assert len(du_phong) == 10
    dem = lambda: k.loi.so._kho.nd.execute("SELECT COUNT(*) FROM phien").fetchone()[0]  # noqa: E731
    co = dem()
    thieu = _vao(k, T0 + 4)
    assert thieu.trang_thai == "can_hai_lop" and thieu.ma_phien is None and dem() == co
    assert _ma(k, "x" * 43, T0 + 5) == {403}
    du = _vao(k, T0 + 6, ma_hai_lop=du_phong[0])
    assert du.trang_thai == "duoc" and _ma(k, du.ma_phien, T0 + 7) == {200}
