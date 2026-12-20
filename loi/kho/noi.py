"""Nơi dữ liệu: mọi đường dẫn của kho tính từ một thư mục gốc do bên gọi đưa, theo mục 2 trang Nền kỹ thuật.

Tệp chìa của kho khoá không nằm cạnh dữ liệu: nó ở một thư mục chìa riêng, cũng do bên gọi đưa, không trùng và không
nằm trong gốc dữ liệu, để chép hay sao lưu cả thư mục dữ liệu không mang theo chìa. Thư mục chìa được để trống; khi
trống thì kho khoá không mở. Lõi không tự tạo gốc dữ liệu, không tự tạo thư mục chìa."""

from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi, ma_dung
from loi.kho.loi import KhongCoThuMucChia

# Tên thư mục gốc của kho thử (câu 237). Chỗ duy nhất của `loi\kho\` viết tên này. Tên chỉ là một nửa điều kiện:
# nửa kia là dấu ghi trong tệp kho lúc tạo và đường thật của gốc, xem `mo.py`. Không cờ, tham số, biến môi trường
# hay ô cấu hình nào nói một đường là kho thử.
TEN_GOC_THU = "ZeroDuLieu-thu"


def _cam_hai_gach(duong: Path, ten: str) -> None:
    """Gốc và thư mục chìa chỉ nhận đường trên ổ đĩa của máy. Đường bắt đầu bằng hai gạch chéo (tiền tố thiết bị
    kiểu hai gạch rồi dấu hỏi hay dấu chấm, đường mạng kiểu hai gạch rồi tên máy) bị từ chối: với tiền tố thiết bị,
    `resolve()` giữ nguyên tiền tố nên phép so đường thật để lọt một cách viết thứ hai của cùng thư mục (điểm V2 của
    lượt kiểm an toàn thứ ba). Chỉ xét CHUỖI, không gọi hệ tệp: đường mạng làm Windows treo trong lời gọi mạng."""
    if str(duong).startswith(("\\\\", "//")) or duong.drive.startswith(("\\\\", "//")):
        raise TuChoi(f"nơi dữ liệu: {ten} không được bắt đầu bằng hai gạch chéo (tiền tố thiết bị hay đường mạng); "
                     "chỉ nhận đường trên ổ đĩa của máy")


def _long_nhau(a: Path, b: Path) -> bool:
    """Hai đường trùng nhau, hay đường này nằm trong đường kia."""
    return a == b or a.is_relative_to(b) or b.is_relative_to(a)


@dataclass(frozen=True)
class NoiDuLieu:
    goc: Path
    thu_muc_chia: Path | None = None  # thư mục giữ tệp chìa của kho khoá, ngoài gốc; trống thì kho khoá không mở

    def __post_init__(self):
        if not isinstance(self.goc, Path):
            raise TuChoi("nơi dữ liệu: gốc phải là đường dẫn đủ kiểu pathlib")
        _cam_hai_gach(self.goc, "gốc")
        if not self.goc.is_absolute():
            raise TuChoi("nơi dữ liệu: gốc phải là đường dẫn đủ kiểu pathlib")
        chia = self.thu_muc_chia
        if chia is None:
            return
        if not isinstance(chia, Path):
            raise TuChoi("nơi dữ liệu: thư mục chìa phải là đường dẫn đủ kiểu pathlib")
        _cam_hai_gach(chia, "thư mục chìa")
        if not chia.is_absolute():
            raise TuChoi("nơi dữ liệu: thư mục chìa phải là đường dẫn đủ kiểu pathlib")
        if _long_nhau(chia, self.goc):
            raise TuChoi("nơi dữ liệu: thư mục chìa không được trùng, không nằm trong và không bao gốc dữ liệu")

    def goc_that(self) -> str:
        """Đường thật của gốc, dạng chuỗi. Gốc phải là đường thật: gỡ hết lối nối và đoạn hai chấm rồi so với đường
        bên gọi đưa, khác thì từ chối. So bằng chuỗi, vì phép so đường của `pathlib` trên Windows không phân biệt
        hoa thường. Gọi lúc mở kho, không lúc dựng `NoiDuLieu`, vì lúc dựng gốc có thể chưa có.
        Đây là CÁCH DUY NHẤT xác định gốc: chốt một gốc một Sổ người, dấu niêm gắn gốc và dấu kho thử đều dùng chuỗi
        này, nên hai cách viết của cùng một thư mục không thành hai gốc. Xét chuỗi (hai gạch chéo) trước khi gọi
        hệ tệp, kể cả khi ô gốc đã bị gán đè sau lúc dựng."""
        if not isinstance(self.goc, Path):
            raise TuChoi("nơi dữ liệu: gốc phải là đường dẫn đủ kiểu pathlib")
        _cam_hai_gach(self.goc, "gốc")
        that = str(self.goc.resolve())
        if that != str(self.goc):
            raise TuChoi("nơi dữ liệu: gốc phải là đường thật, không qua lối nối, không có đoạn hai chấm, viết đúng "
                         "hoa thường như trên đĩa")
        return that

    def thu_muc_chia_that(self) -> Path:
        """Thư mục chìa, đã xét lúc mở kho khoá: phải được đưa, là đường thật (không qua lối nối, không có đoạn hai
        chấm), đang có, và đường thật của nó không trùng, không nằm trong, không bao gốc dữ liệu."""
        chia = self.thu_muc_chia
        if chia is None:
            raise KhongCoThuMucChia("nơi dữ liệu không có thư mục chìa: kho khoá không mở")
        _cam_hai_gach(chia, "thư mục chìa")
        that = chia.resolve()
        if str(that) != str(chia):
            raise TuChoi("nơi dữ liệu: thư mục chìa phải là đường thật, không qua lối nối, không có đoạn hai chấm, "
                         "viết đúng hoa thường như trên đĩa")
        if _long_nhau(that, Path(self.goc_that())):
            raise TuChoi("nơi dữ liệu: thư mục chìa không được trùng, không nằm trong và không bao gốc dữ liệu")
        if not chia.is_dir():
            raise KhongCoThuMucChia("chưa có thư mục chìa: kho khoá không mở; lõi không tự tạo thư mục chìa")
        return chia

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
    def chia(self) -> Path | None:
        """Tệp chìa của kho khoá, ở dạng đã gói, trong thư mục chìa. Nơi dữ liệu không có thư mục chìa thì trống."""
        return None if self.thu_muc_chia is None else self.thu_muc_chia / "chia_kho_khoa"

    @property
    def thung_rac(self) -> Path:
        """Thư mục thùng rác của gốc: `thung_rac\\<bo_nao>\\<mã món>\\`. Chỉ tính đường, không tạo."""
        return self.goc / "thung_rac"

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
