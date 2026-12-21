"""Đồ dùng cho bài của lõi đăng nhập (lát 1.11, phiên 1.11a). Sổ người thật trong `tmp_path` lấy từ đồ dùng của lát
1.9; máy có lối khởi động thật lấy từ đồ dùng của lát 1.10. Tên người, mật khẩu, địa chỉ, giờ đều do bài bịa."""

from kiem_thu.p01.khung.conftest import _moi_bai_mot_tien_trinh, may  # noqa: F401 - đồ dùng của pytest
from kiem_thu.p01.nguoi.conftest import T0, dau, tao_so, that, thu, xong  # noqa: F401 - đồ dùng của pytest
from loi.hop_dong.m1_nguoi import KhongBietLaAi, NguCanhNguoi
from loi.nguoi.dang_nhap import TangDangNhap, ThamSoBam
from loi.nguoi.dang_nhap.mat_khau import bam

# CHỖ CẤU HÌNH CỦA BÀI: scrypt nhẹ để bộ bài không chậm. Bản thật dùng `THAM_SO_THAT` (n = 2^15, r = 8, p = 1); một
# bài riêng băm và so bằng tham số thật.
NHE = ThamSoBam(n=2 ** 4, r=1, p=1)
MK = "mat-khau-bia-cua-bai-so-1"  # mật khẩu bịa của Chủ thử
TEN_CHU = "Chủ thử"  # tên `dung_so` của lát 1.9 đặt cho Chủ
PHUT, GIO, NGAY = 60_000, 3_600_000, 86_400_000


def tang_cua(s, co_mat_khau: bool = True) -> TangDangNhap:
    """Tầng đăng nhập trên Sổ người thật của `s`, đã được trao lối đăng nhập; Chủ có sẵn mật khẩu `MK`."""
    t = TangDangNhap(s.noi.goc_that(), tham_so_bam=NHE)
    t.nhan_loi(s.dang_nhap)
    if co_mat_khau:
        s.dang_nhap.dat_mat_khau(s.chu, bam(MK, NHE), T0)
    return t


def vao(t, ten=TEN_CHU, mk=MK, luc=T0, dia_chi="203.0.113.5", cong="ngoai", chia=False, **kw):
    return t.dang_nhap(ten, mk, dia_chi=dia_chi, cong=cong, co_chia_tai_may=chia, luc=luc, **kw)


def nguoi_cua(s, ma_phien: str, luc: int):
    """Ngữ cảnh mà cửa web nhận ra từ một mã phiên thô, hoặc trống khi phiên không còn dùng được."""
    try:
        ra = s.so.nhan_dien("web", dau(ma_phien), luc)
    except KhongBietLaAi:
        return None
    return ra if type(ra) is NguCanhNguoi else None


def so_phien(s) -> int:
    return s.so._kho.nd.execute("SELECT COUNT(*) FROM phien").fetchone()[0]


def trong_tep(*goc, tim: bytes) -> list:
    """Tên các tệp dưới các thư mục `goc` có chứa chuỗi byte `tim`."""
    return [t.name for g in goc for t in sorted(g.rglob("*")) if t.is_file() and tim in t.read_bytes()]
