"""Đồ dùng chung cho bài của lát 1.6: nơi dữ liệu tạm trong `tmp_path` và mấy ngữ cảnh người bịa.

Kho thử của bài là một gốc mới tinh mang đúng tên `ZeroDuLieu-thu` trong `tmp_path`; lối nối của bài cũng chỉ nằm
trong `tmp_path` (Windows: lối nối thư mục, vì máy không cho tạo symlink)."""

import os
import subprocess
import sys

import pytest

from kiem_thu.conftest import ngu_canh
from loi.hop_dong.m1_nguoi import NguCanhNguoi


TEN_THU = "ZeroDuLieu-thu"


def ma(bang: str, so: int) -> str:
    return f"{bang}_{so:026d}"


@pytest.fixture
def tao_ma():
    return ma


@pytest.fixture
def tao_nguoi():
    """`tao_nguoi(cap, bo_nao=số, nguoi=số)` trả một `NguCanhNguoi` đúng hợp đồng."""

    def tao(cap: str = "chu", bo_nao: int = 1, nguoi: int = 1) -> NguCanhNguoi:
        if cap == "khach":
            return ngu_canh(nguoi=ma("khach", nguoi), cap="khach", bo_nao=ma("bo_nao", bo_nao), cua="zalo_oa",
                                tai_may=False, phien=ma("hoi_thoai", nguoi))
        return ngu_canh(nguoi=ma("nguoi", nguoi), cap=cap, bo_nao=ma("bo_nao", bo_nao), cua="web",
                            tai_may=cap == "chu", phien=ma("phien", nguoi))

    return tao


@pytest.fixture
def anh(tao_nguoi):
    return tao_nguoi("chu")


@pytest.fixture
def noi(tmp_path):
    from loi.kho.noi import NoiDuLieu

    goc, chia = tmp_path / "du_lieu", tmp_path / "chia"
    goc.mkdir(mode=0o700)
    chia.mkdir(mode=0o700)  # bản sửa 5: thư mục chìa do bên gọi đưa, ngoài gốc dữ liệu
    return NoiDuLieu(goc, chia)


@pytest.fixture
def mo_rong():
    """Cấp thêm quyền đọc cho nhóm Everyone (Windows) hay cho mọi người (Linux), chỉ trên tệp trong `tmp_path`."""

    def lam(duong):
        if sys.platform == "win32":
            subprocess.run(["icacls", str(duong), "/grant", "*S-1-1-0:R"], check=True, capture_output=True)
        else:
            os.chmod(duong, 0o755 if duong.is_dir() else 0o644)

    return lam


@pytest.fixture
def noi_thu(tmp_path):
    """Một gốc dữ liệu mới tinh mang đúng tên kho thử."""
    from loi.kho.noi import NoiDuLieu

    goc, chia = tmp_path / "may" / TEN_THU, tmp_path / "may" / "chia-thu"
    goc.mkdir(mode=0o700, parents=True)
    chia.mkdir(mode=0o700)
    return NoiDuLieu(goc, chia)


@pytest.fixture
def loi_noi():
    """`loi_noi(tu, toi)`: tạo lối nối thư mục `tu` trỏ vào thư mục `toi`. Chỉ dùng trong `tmp_path`."""

    def lam(tu, toi):
        if sys.platform == "win32":
            import _winapi

            _winapi.CreateJunction(str(toi), str(tu))
        else:
            os.symlink(toi, tu, target_is_directory=True)
        assert tu.is_dir() and tu.resolve() == toi.resolve()

    return lam


def lay_lai_khoa_con() -> None:
    """GÁN ĐÈ CỦA BÀI: coi như tiến trình đã khởi động lại đối với chốt "mỗi việc chỉ lấy khoá con một lần" của
    `khoa_loi.py` (phiên nối 1.6g, điểm S1 của lượt kiểm an toàn thứ năm), để một bài lấy lại được khoá con của một
    gốc trong `tmp_path`. Sản phẩm không có hàm nào như thế: trong một tiến trình, mỗi gốc, mỗi việc chỉ trả một lần."""
    from loi.kho import khoa_loi

    khoa_loi._DA_LAY.clear()


def ma_kho_khoa(noi) -> str:
    """Mã riêng của tệp kho khoá của một gốc trong `tmp_path` (phiên nối 1.6g, L2): bài tự đọc thẳng tệp."""
    import sqlite3

    nd = sqlite3.connect(noi.khoa)
    try:
        return nd.execute("SELECT ma FROM ma_rieng").fetchone()[0]
    finally:
        nd.close()


def quen_tep_chia() -> None:
    """GÁN ĐÈ CỦA BÀI: coi như tiến trình đã khởi động lại đối với chốt "một tệp chìa chỉ phục vụ một gốc trong một
    tiến trình" của `chia.py` (phiên ngắn 1.6h), để một bài dời kho sang thư mục khác rồi mở lại trong cùng lần chạy
    bài. Sản phẩm không có hàm nào như thế: dời hay khôi phục kho là việc giữa hai lần khởi động."""
    from loi.kho import chia

    chia._DA_BOC.clear()
