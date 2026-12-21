"""Đồ dùng chung cho bài của lát 1.10 (phiên 1.10a): lối khởi động và bước cài đặt chạy trên hai thư mục CHƯA CÓ trong
`tmp_path`, do chính bước cài đặt tạo và đặt quyền hẹp. Không bài nào đụng ổ dữ liệu của máy, không bài nào đổi quyền
của thư mục ngoài `tmp_path`. Tên người, định danh, giờ đều bịa."""

import sqlite3
from types import SimpleNamespace

import pytest

from kiem_thu.p01.kho_du_lieu.conftest import lay_lai_khoa_con, quen_tep_chia
from kiem_thu.p01.nguoi.conftest import T0, khoi_dong_lai, tai_may


def nhu_tien_trinh_moi(noi=None) -> None:
    """GÁN ĐÈ CỦA BÀI: coi như tiến trình đã khởi động lại. Sản phẩm không có hàm nào như thế: một tiến trình cầm
    đúng một nơi dữ liệu, lấy mỗi khoá con một lần, mở Sổ người của một gốc một lần."""
    from loi.may_chu import khoi_dong

    khoi_dong._NOI.clear()
    lay_lai_khoa_con()
    quen_tep_chia()
    if noi is not None:
        khoi_dong_lai(noi)


@pytest.fixture(autouse=True)
def _moi_bai_mot_tien_trinh():
    nhu_tien_trinh_moi()
    yield
    nhu_tien_trinh_moi()


@pytest.fixture
def may(tmp_path, monkeypatch):
    """Một "máy" trong `tmp_path`: đường của gốc dữ liệu và của thư mục chìa, cả hai CHƯA có. `may.cai()` chạy bước
    cài đặt; `may.chay()` chạy lối khởi động và nhớ lối đăng nhập được trao; `may.tat()` đóng kho, coi như tắt máy."""
    from loi.may_chu import cai_dat, khoi_dong

    # GÁN ĐÈ CỦA BÀI: lệnh kiểm đặt `tmp_path` ngay trong kho code, nên "kho code" của bước cài đặt trong bài là một
    # thư mục bịa; luật "không cài vào kho code" vẫn được thử với thư mục bịa đó.
    monkeypatch.setattr(cai_dat, "KHO_CODE", tmp_path / "kho-code-bia")
    cha = tmp_path / "may"
    cha.mkdir(mode=0o700)
    m = SimpleNamespace(goc=cha / "ZeroDuLieu", chia=cha / "ZeroChia", loi=None, duoc_trao=[], bao=[])

    def cai(**kw):
        return cai_dat.cai_dat_lan_dau(m.goc, m.chia, luc=T0, bao=m.bao.append, **kw)

    def chay(**kw):
        m.loi = khoi_dong.khoi_dong(m.goc, m.chia, trao_dang_nhap=m.duoc_trao.append, bao=m.bao.append, **kw)
        return m.loi

    def tat():
        if m.loi is not None and m.loi.so is not None:
            m.loi.so._kho.dong()
        nhu_tien_trinh_moi(m.loi.noi if m.loi is not None else None)
        m.loi = None

    def co_chu():
        """Cài đặt, khởi động, dựng Chủ thử; Chủ đã thấy báo xem và có một phiên web `chu-web`."""
        cai()
        loi = chay()
        m.chu, m.bo_nao = loi.dung_chu("Chủ thử", "Bộ não một", tai_may("lan-dau"), T0)
        loi.so._them_phien(m.chu, "chu-web", "máy nhà", T0)
        loi.so._da_thay(m.chu, T0)
        return loi

    m.cai, m.chay, m.tat, m.co_chu = cai, chay, tat, co_chu
    yield m
    tat()


def hoi(tep, cau: str, *tham) -> list:
    """Bài tự đọc thẳng một tệp kho trong `tmp_path`."""
    nd = sqlite3.connect(tep)
    try:
        ra = nd.execute(cau, tham).fetchall()
        nd.commit()
        return ra
    finally:
        nd.close()

from pathlib import Path  # noqa: E402
# ---------- lát 1.13 (đường chạy nhanh): bài của thư mục này chỉ chạy ở tầng `lat` ----------
# Phiếu 1.13 kê thư mục này ở mục 7, nên tầng ghi của lát 1.13 gom cả bài của lát 1.10 vào: cộng với bài của bộ
# gác thì vượt trần 60 giây (đo ngày 21/12/2026: riêng năm thư mục của phiếu đã 60 giây). Luật của dự án là gắn nhãn
# `cham`, không nâng trần. Bài ở đây vẫn chạy đủ ở tầng `lat`; các tệp trong `_GIU_O_TANG_GHI` là bài soi đúng chỗ
# lát 1.13 đụng nên vẫn chạy ở tầng ghi. Điều phối không muốn thì xoá khối này.
_GIU_O_TANG_GHI = ("test_khai_duong.py", "test_hai_cong.py", "test_cho_cam.py")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    day = Path(__file__).resolve().parent
    for mot in items:
        if mot.path.parent == day and mot.path.name not in _GIU_O_TANG_GHI:
            mot.add_marker(pytest.mark.cham)
