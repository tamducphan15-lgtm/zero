"""Đồ dùng cho bài của lát chốt 1.15: máy có đăng nhập thật và trang Người và cấp lấy từ đồ dùng của lát 1.14. Mọi dữ
liệu ở `tmp_path`; tên người, mật khẩu đều do bài bịa."""

from kiem_thu.p01.trang_nguoi.conftest import *  # noqa: F401,F403 - đồ dùng `tk`, `may`, `kho`, `that` và bộ dọn tiến trình
from kiem_thu.p01.trang_nguoi.conftest import (MK, MK_HAI, TEN_WEB, Khach, bat_cong_tac, chu_tai_may,  # noqa: F401
                                               co_chu, moi)


def dat_tep_ket_qua(tk, tep) -> None:
    """Cho trang bài kiểm của máy thử đọc `tep` thay cho tệp kết quả thật của kho code (cả hai cổng)."""
    for ung in tk.ung.values():
        ung.state.khung.tep_ket_qua_bai_kiem = tep
