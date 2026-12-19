"""Nơi dữ liệu: mọi đường dẫn của kho tính từ một thư mục gốc do bên gọi đưa, theo mục 2 trang Nền kỹ thuật."""

from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi, ma_dung


@dataclass(frozen=True)
class NoiDuLieu:
    goc: Path

    def __post_init__(self):
        if not isinstance(self.goc, Path) or not self.goc.is_absolute():
            raise TuChoi("nơi dữ liệu: gốc phải là đường dẫn đủ kiểu pathlib")

    @property
    def he_thong(self) -> Path:
        return self.goc / "he_thong.sqlite"

    @property
    def khoa(self) -> Path:
        return self.goc / "khoa.sqlite"

    @property
    def khoa_tai_may(self) -> Path:
        return self.goc / "khoa_tai_may"

    @property
    def chia(self) -> Path:
        """Tệp chìa của kho khoá, ở dạng đã gói. Tên tệp là chỗ lát 1.6 tự chọn, xem bàn giao."""
        return self.goc / "chia_kho_khoa"

    @property
    def cau_hinh(self) -> Path:
        """Tệp cấu hình. Tên tệp là chỗ lát 1.6 tự chọn, xem bàn giao."""
        return self.goc / "cau_hinh.json"

    def so_bo_nao(self, bo_nao) -> Path:
        if not ma_dung(bo_nao, "bo_nao"):
            raise TuChoi("sổ của bộ não: phải gọi bằng mã bo_nao_ và 26 chữ ULID, không nhận tên hay đường dẫn")
        return self.goc / "bo_nao" / bo_nao / "so.sqlite"

    def so_rieng(self, nguoi) -> Path:
        if not ma_dung(nguoi, "nguoi"):
            raise TuChoi("ngăn riêng: phải gọi bằng mã nguoi_ và 26 chữ ULID")
        return self.goc / "rieng" / nguoi / "so.sqlite"
