"""Nơi dữ liệu: mọi đường dẫn của kho tính từ một thư mục gốc do bên gọi đưa, theo mục 2 trang Nền kỹ thuật."""

from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi, ma_dung

# Tên thư mục gốc của kho thử (câu 237). Chỗ duy nhất của `loi\kho\` viết tên này. Tên chỉ là một nửa điều kiện:
# nửa kia là dấu ghi trong tệp kho lúc tạo và đường thật của gốc, xem `mo.py`. Không cờ, tham số, biến môi trường
# hay ô cấu hình nào nói một đường là kho thử.
TEN_GOC_THU = "ZeroDuLieu-thu"


@dataclass(frozen=True)
class NoiDuLieu:
    goc: Path

    def __post_init__(self):
        if not isinstance(self.goc, Path) or not self.goc.is_absolute():
            raise TuChoi("nơi dữ liệu: gốc phải là đường dẫn đủ kiểu pathlib")

    def goc_that(self) -> str:
        """Đường thật của gốc, dạng chuỗi. Gốc phải là đường thật: gỡ hết lối nối và đoạn hai chấm rồi so với đường
        bên gọi đưa, khác thì từ chối. So bằng chuỗi, vì phép so đường của `pathlib` trên Windows không phân biệt
        hoa thường. Gọi lúc mở kho, không lúc dựng `NoiDuLieu`, vì lúc dựng gốc có thể chưa có."""
        that = str(self.goc.resolve())
        if that != str(self.goc):
            raise TuChoi("nơi dữ liệu: gốc phải là đường thật, không qua lối nối, không có đoạn hai chấm, viết đúng "
                         "hoa thường như trên đĩa")
        return that

    def la_duong_that(self, duong: Path) -> bool:
        """Đúng khi không thư mục nào trên đường tới `duong`, và cả `duong`, là lối nối hay lối tắt."""
        return str(duong.resolve()) == str(duong)

    @property
    def mang_ten_kho_thu(self) -> bool:
        """Thư mục cuối của gốc mang đúng tên kho thử, so từng chữ, kể cả hoa thường."""
        return self.goc.name == TEN_GOC_THU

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
