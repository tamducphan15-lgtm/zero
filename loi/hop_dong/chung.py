"""Phần chung của hợp đồng M1 tới M4: mục 6.0 trang Nền kỹ thuật (`goc/goc-ky-thuat.md`, bản sửa thiết kế số 3 và số 4).

Trường nào có trong mục 6 thì có đúng trường đó ở đây, đúng tên, đúng kiểu, đúng chỗ được trống.

- Bên gửi: `kiem(ban_ghi)` hoặc `gui(ban_ghi)` (kiểm rồi đổi ra dữ liệu thô).
- Bên nhận: `nhan(Kieu, du_lieu)` dựng lại bản ghi từ dữ liệu thô rồi kiểm.
- Cả hai đầu từ chối bằng `TuChoi`, kèm lời nói rõ trường nào, vì sao. Sai số bản thì nói bản nào.

Mỗi kiểu là một `dataclass(frozen=True)`. Hàm kiểm của một kiểu gồm phần khuôn (đọc từ kiểu gốc của từng trường)
và hàm `luat()` của riêng kiểu đó cho luật giữa các trường. Không trường nào để mở kiểu.

Giờ hiện tại: không hàm nào ở đây tự đọc giờ máy. Đồng hồ duy nhất là `DongHo` của Sổ việc; hàm cần giờ nhận
tham số `luc`. Tiền: `Tien(so, loai_tien)`, VND tính bằng đồng, USD tính bằng phần triệu đô; bên ghi đổi giá của
hãng ra `so` thì luôn làm tròn lên ở từng dòng ghi.
"""

import dataclasses
import functools
import hashlib
import json
import math
import re
import types
from dataclasses import dataclass
from typing import Annotated, ClassVar, Protocol, Union, get_args, get_origin, get_type_hints

PHUT = 60_000
GIO = 60 * PHUT
NGAY = 24 * GIO
TANG_THAM_SO = 6  # cây tham số sâu nhiều nhất 6 tầng

MUC = ("chi_doc", "de_xuat", "toan_quyen")
CAP = ("quan_ly", "thanh_vien", "chi_hoi")
CAP_NGU_CANH = ("chu", "quan_ly", "thanh_vien", "chi_hoi", "khach")
Y_DINH = ("lenh_ro", "khuon", "tu_nghi", "doc_thay")
AI_BAM = ("anh", "quan_ly", "nhan_vien_truc", "chinh_ho", "chinh_khach")
HANG = ("claude", "chatgpt", "grok", "gemini")
LOAI_MODEL = ("claude_goi", "claude_api", "chatgpt_goi", "grok_goi", "gemini_goi", "openrouter", "tai_cho", "gia")
LOAI_VIEC = ("chat", "viec_nen", "buoc_quy_trinh", "tra_loi_khach", "nguoi_kiem", "goi_thoai")
MUC_NGHI = ("thap", "vua", "cao", "rat_cao", "toi_da")
# Mười tên của bản sửa 3 và tên thứ mười một, viec (bản sửa 4). Loại viec chỉ trường `Khoi.nguon` của M5 nhận, và
# chỉ ở khối cuối: khối mục tiêu của lượt không có tin. Không trường nào của M1 tới M4 nhận loại này.
LOAI_CON_TRO = ("lan_goi", "tep", "phieu_kiem", "tin", "phieu_loi", "ngu_canh", "the", "muc_viec", "ban_luu",
                "tri_nho", "viec")
LOAI_BANG_CHUNG = ("lan_goi", "tep", "phieu_kiem", "tin", "phieu_loi")
LOAI_AI = ("nguoi", "khach", "zero", "chuyen_gia", "team", "du_an", "ca_bo_nao")

# Chữ in ở `the.lam_gi` và `cong_cu.hanh_dong`: danh sách đóng, 88 tên, chép từ khối Kiểu của M6.
# Bảng công cụ ra hành động nằm ở `m6_cong_cu.py` (lát 1.4). Thêm hành động là sửa hằng, điều phối duyệt.
HANH_DONG = (
    "hoi_lai", "bao_an_toan", "tim_tri_nho", "doc_tinh_hinh", "hoi_cheo", "tinh", "nho_rieng", "viec_cua_toi",
    "lich_hen_rieng", "tao_viec", "sua_viec", "dung_viec", "tim_tep", "doc", "doc_anh", "sua_tep", "bo_thung_rac",
    "tao_excel", "tao_word", "xoa_han", "lenh_may", "commit", "day_nhanh", "gop_chinh", "tim_web", "doc_web",
    "mo_trang", "bam_trang", "tim_lien_he", "doc_tin", "gui_tin", "gui_tep", "tra_loi_khach", "doc_binh_luan",
    "dang_bai", "tra_loi_binh_luan", "tim_thu", "doc_thu", "gui_email", "xem_lich", "tao_su_kien", "doi_su_kien",
    "huy_su_kien", "tai_len", "ghi_bang", "doc_so", "tim_khach", "xem_don", "tao_don", "doi_gia", "huy_don",
    "hoan_tien", "giam_gia", "tao_ma_giam_gia", "dat_lich", "doi_lich", "huy_lich", "tat_chien_dich",
    "doi_ngan_sach", "xuat_ketoan", "nhap_ketoan", "tai_hoa_don", "bat_dau", "moi_nguoi", "nho_chung", "cai_tien",
    "goi_nguoi", "sua_luat", "xin_ngoai_le", "dat_cap", "gan_tai_khoan", "nang_tran", "doi_luat_an_toan",
    "duyet_khuon", "tao_link_chia_se", "cap_khoa_ai", "xuat_bo_nao", "luu_dang_nhap_web", "sua_chuyen_gia",
    "sua_team", "sua_ky_nang", "noi_ung_dung", "nang_muc", "tich_cap_xem", "bat_mcp_tu_viet", "doi_cong_tac",
    "goi_y_thanh_viec", "cho_viec_chay")
# 19 việc người đã đăng nhập bấm trên màn hình, không có công cụ: `lam_gi` của thẻ mang dấu `yeu_cau`.
HANH_DONG_MAN_HINH = (
    "dat_cap", "gan_tai_khoan", "nang_tran", "doi_luat_an_toan", "duyet_khuon", "tao_link_chia_se", "cap_khoa_ai",
    "xuat_bo_nao", "luu_dang_nhap_web", "sua_chuyen_gia", "sua_team", "sua_ky_nang", "noi_ung_dung", "nang_muc",
    "tich_cap_xem", "bat_mcp_tu_viet", "doi_cong_tac", "goi_y_thanh_viec", "cho_viec_chay")


class TuChoi(ValueError):
    """Dữ liệu không đúng hợp đồng. `loi` là danh sách lời, mỗi lời nói rõ một chỗ."""

    def __init__(self, loi):
        self.loi = (loi,) if isinstance(loi, str) else tuple(loi)
        super().__init__("; ".join(self.loi))


@dataclass(frozen=True)
class Dau:
    """Dấu kiểu gốc của một trường: `ten` là tên kiểu gốc ở mục 6.0, `tham` là tham số của nó."""

    ten: str
    tham: tuple = ()


Chu = Annotated[str, Dau("chu")]  # chữ không rỗng sau khi bỏ khoảng trắng hai đầu
Chu0 = Annotated[str, Dau("chu0")]  # chữ, được rỗng
So = Annotated[int, Dau("so")]  # số nguyên từ 0 trở lên; đúng, sai và số thực không đứng thay
SoDau = Annotated[int, Dau("so_dau")]  # số nguyên có dấu, chỉ cho mã thoát của tiến trình
DungSai = Annotated[bool, Dau("dung_sai")]
Gio = Annotated[int, Dau("gio")]  # mili giây UTC
Khoang = Annotated[int, Dau("khoang")]  # mili giây, một quãng thời gian
VanTay = Annotated[str, Dau("van_tay")]  # 64 chữ số hệ 16 viết thường
Ten = Annotated[str, Dau("ten")]  # tên máy đọc
ThamSo = Annotated[object, Dau("tham_so")]  # cây JSON, sâu nhiều nhất 6 tầng, được có số lẻ


def chon(*gia_tri):
    """Đúng một giá trị trong danh sách: `chon("a", "b")` hoặc `chon(HANG)`."""
    if len(gia_tri) == 1 and isinstance(gia_tri[0], tuple):
        gia_tri = gia_tri[0]
    return Annotated[str, Dau("chon", tuple(gia_tri))]


def ma(bang: str):
    """Mã của một dòng bảng `bang`: đúng tên bảng, gạch dưới, 26 chữ ULID."""
    return Annotated[str, Dau("ma", (bang,))]


def ds(kieu):
    """Danh sách có thứ tự, được rỗng."""
    return Annotated[tuple[kieu, ...], Dau("ds")]


def ds1(kieu):
    """Danh sách có ít nhất một phần tử."""
    return Annotated[tuple[kieu, ...], Dau("ds1")]


_ULID = re.compile(r"[0-9A-HJKMNP-TV-Z]{26}")
_VAN_TAY = re.compile(r"[0-9a-f]{64}")
_TEN = re.compile(r"[a-z][a-z0-9_]{0,47}")
_O_DIA = re.compile(r"[A-Za-z]:")
_KIEU_CHU = ("chu", "chu0", "van_tay", "ten", "ma", "chon")
_KIEU_SO = ("so", "so_dau", "gio", "khoang")


def ma_dung(gt, bang: str) -> bool:
    return type(gt) is str and gt.startswith(bang + "_") and bool(_ULID.fullmatch(gt[len(bang) + 1:]))


@dataclass(frozen=True, kw_only=True)
class GiaTri:
    """Kiểu đi qua ranh giới giữa các cơ chế hoặc nằm lồng trong một bản ghi. Không có số bản."""

    TEN: ClassVar[str] = ""

    def luat(self) -> list[str]:
        """Luật giữa các trường của riêng kiểu này. Chỉ chạy khi khuôn đã đúng."""
        return []


@dataclass(frozen=True, kw_only=True)
class BanGhi(GiaTri):
    """Một dòng của một bảng. Mọi bản ghi có `ma` (tiền tố là tên bảng), `luc_tao`, `ban` (số bản của hợp đồng)."""

    CO_CHE: ClassVar[str] = ""
    BAN: ClassVar[int] = 0
    # Bốn kho: he_thong (`he_thong.sqlite`), bo_nao (`so.sqlite` của bộ não), rieng (`rieng\<nguoi>\so.sqlite`),
    # khoa (`khoa.sqlite`). None khi kho tuỳ nội dung của dòng.
    KHO: ClassVar[str | None] = None

    ma: Chu
    luc_tao: Gio
    ban: So


@dataclass(frozen=True, kw_only=True)
class Tien(GiaTri):
    """Tiền: số nguyên không âm kèm loại tiền. VND tính bằng đồng; USD tính bằng phần triệu đô, làm tròn lên."""

    TEN = "Tien"

    so: So
    loai_tien: chon("VND", "USD")


@dataclass(frozen=True, kw_only=True)
class ConTro(GiaTri):
    """Con trỏ tới thứ có thật. Không phải chữ: kiểu này không có chỗ cho chữ tự do."""

    TEN = "ConTro"

    loai: chon(LOAI_CON_TRO)
    ma: Chu  # tep: đường dẫn; bản ghi: mã của nó
    van_tay: VanTay
    ung_dung: Ten | None = None  # chỉ với loại tep và chỉ ở trường đính kèm

    def luat(self):
        loi = []
        if self.loai != "tep" and not ma_dung(self.ma, self.loai):
            loi.append(f"ma: con trỏ loại {self.loai} phải mang mã {self.loai}_ và 26 chữ ULID")
        if self.ung_dung is not None and self.loai != "tep":
            loi.append("ung_dung: chỉ con trỏ loại tep ở trường đính kèm mới được có")
        return loi


@dataclass(frozen=True, kw_only=True)
class BangChung(ConTro):
    """`ConTro` dùng làm bằng chứng, nguồn của con số hay dẫn chứng. Chỉ năm loại.

    Ba luật kho kiểm lúc ghi: không trỏ tới tin có nhãn loi_zero; chỗ đòi lời người thì tin phải là loi_nguoi;
    loại lan_goi phải trỏ tới lời gọi ở trạng thái xong.
    """

    TEN = "BangChung"

    loai: chon(LOAI_BANG_CHUNG)

    def luat(self):
        loi = super().luat()
        if self.ung_dung is not None:
            loi.append("ung_dung: bằng chứng không bao giờ có ung_dung")
        return loi


# Tiền tố của `Ai.ma` theo `loai` (bản sửa 4): kiểm một chỗ ở chính kiểu `Ai`, cho mọi trường mang `Ai`.
# chuyen_gia là mã đối tượng của `ban_luu` loại chuyen_gia: chuyen_gia_ kèm 26 chữ ULID.
_BANG_CUA_AI = {"nguoi": "nguoi", "khach": "khach", "team": "hoi_thoai", "du_an": "du_an",
                "chuyen_gia": "chuyen_gia"}


@dataclass(frozen=True, kw_only=True)
class Ai(GiaTri):
    """Ai: người, khách, Zero, chuyên gia, phòng Team, dự án hay cả bộ não."""

    TEN = "Ai"

    loai: chon(LOAI_AI)
    ma: Chu | None = None  # trống khi loai là zero, ca_bo_nao; bắt buộc với loại còn lại

    def luat(self):
        if self.loai in ("zero", "ca_bo_nao"):
            return ["ma: phải trống khi loai là zero, ca_bo_nao"] if self.ma is not None else []
        if self.ma is None:
            return [f"ma: bắt buộc khi loai là {self.loai}"]
        bang = _BANG_CUA_AI[self.loai]
        if not ma_dung(self.ma, bang):
            return [f"ma: {self.loai} phải mang mã {bang}_ và 26 chữ ULID"]
        return []


_BON_O_LICH = ("gio_trong_ngay", "thu", "ngay", "thang")
_LICH = {  # kieu: các ô bắt buộc; ô còn lại trong bốn ô phải trống
    "mot_lan": (), "phut": (), "ngay": ("gio_trong_ngay",), "tuan": ("gio_trong_ngay", "thu"),
    "thang": ("gio_trong_ngay", "ngay"), "nam": ("gio_trong_ngay", "ngay", "thang")}
_KHOANG_LICH = {"gio_trong_ngay": (0, 1439), "thu": (1, 7), "ngay": (1, 31), "thang": (1, 12)}


@dataclass(frozen=True, kw_only=True)
class Lich(GiaTri):
    """Lịch dùng chung cho việc, khuôn, việc của tôi, thói quen. Không nhận chuỗi kiểu cron."""

    TEN = "Lich"

    kieu: chon("mot_lan", "phut", "ngay", "tuan", "thang", "nam")
    moi: So  # mỗi N đơn vị, từ 1; với mot_lan là 1
    luc_dau: Gio  # mốc bắt đầu; với mot_lan là chính giờ chạy
    gio_trong_ngay: ds1(So) | None = None  # phút tính từ 0 giờ, 0 tới 1439
    thu: ds1(So) | None = None  # 1 là thứ Hai, 7 là Chủ nhật
    ngay: ds1(So) | None = None  # 1 tới 31
    thang: ds1(So) | None = None  # 1 tới 12
    mui_gio: Chu  # tên IANA; mặc định Asia/Ho_Chi_Minh

    def luat(self):
        loi = []
        if self.moi < 1 or (self.kieu == "mot_lan" and self.moi != 1):
            loi.append("moi: từ 1 trở lên; với mot_lan là đúng 1")
        for o in _BON_O_LICH:
            co, can = getattr(self, o) is not None, o in _LICH[self.kieu]
            if can and not co:
                loi.append(f"{o}: bắt buộc với lịch kiểu {self.kieu}")
            elif co and not can:
                loi.append(f"{o}: phải trống với lịch kiểu {self.kieu}")
            a, b = _KHOANG_LICH[o]
            if any(not a <= x <= b for x in getattr(self, o) or ()):
                loi.append(f"{o}: mỗi số phải từ {a} tới {b}")
        return loi


@dataclass(frozen=True, kw_only=True)
class Model(GiaTri):
    TEN = "Model"

    loai_model: chon(LOAI_MODEL)
    ten: Chu  # tên model của hãng


class DongHo(Protocol):
    """Đồng hồ duy nhất, của Sổ việc. Bản thật đọc giờ máy; bản giả (lát 1.5) là đồng hồ giả."""

    def luc_nay(self) -> int:
        ...


def kieu_con_tro(*loai):
    """Trường `ConTro` chỉ nhận một phần danh sách loại."""
    return Annotated[ConTro, Dau("con_tro", tuple(loai))]


def kieu_bang_chung(*loai):
    """Trường `BangChung` chỉ nhận một phần của năm loại."""
    return Annotated[BangChung, Dau("con_tro", tuple(loai))]


def kieu_ai(*loai):
    """Trường `Ai` chỉ nhận một phần danh sách loại."""
    return Annotated[Ai, Dau("ai", tuple(loai))]


# Trường đính kèm: danh sách `ConTro` loại tep, theo `loi_dinh_kem`. Hai dấu chỉ khác nhau một chỗ (bản sửa 4):
# `DinhKem` là `ds1` (`the.dinh_kem?`, thẻ không có tệp thì để trống trường, không ghi danh sách rỗng);
# `DinhKem0` là `ds`, bắt buộc và được rỗng (`tin.dinh_kem`). Phần tử của cả hai qua cùng một phép kiểm, nhận cả
# hai dạng.
DinhKem = Annotated[tuple[ConTro, ...], Dau("dinh_kem")]
DinhKem0 = Annotated[tuple[ConTro, ...], Dau("dinh_kem0")]
_DAU_DINH_KEM = ("dinh_kem", "dinh_kem0")

KIEU = (Tien, ConTro, BangChung, Ai, Lich, Model)


def loi_duong_dan_trong(duong: str) -> str | None:
    """Đường dẫn tương đối từ gốc bộ não: không tuyệt đối, không ổ đĩa, không đường mạng, không đoạn `..`."""
    d = duong.strip()
    if d.startswith(("/", "\\")):
        return "đường dẫn phải tương đối, không bắt đầu bằng gạch chéo hay gạch chéo ngược"
    if _O_DIA.match(d):
        return "đường dẫn không được có tên ổ đĩa"
    if ".." in re.split(r"[/\\]", d):
        return "đường dẫn không được có đoạn .."
    return None


def loi_dinh_kem(cac_tep, duoc_rong: bool = False) -> list[str]:
    """Chỗ sai của một trường đính kèm. Mỗi phần tử là con trỏ tep: tệp trong bộ não, hoặc đối tượng của ứng dụng.
    `duoc_rong` đúng là trường kiểu `DinhKem0`: danh sách rỗng thì nhận; phần tử vẫn qua đúng phép kiểm này."""
    if not isinstance(cac_tep, (tuple, list)):
        return [": sai kiểu, cần danh sách con trỏ tep"]
    if not cac_tep:
        return [] if duoc_rong else [": danh sách phải có ít nhất một phần tử"]
    loi = []
    for i, x in enumerate(cac_tep):
        if type(x) is not ConTro:
            loi.append(f"[{i}]: sai kiểu, cần ConTro loại tep, không nhận chữ")
            continue
        loi_rieng = loi_cua(x)
        if loi_rieng:
            loi.extend(f"[{i}].{d}" for d in loi_rieng)
        elif x.loai != "tep":
            loi.append(f"[{i}]: tệp đính kèm chỉ nhận con trỏ loại tep")
        elif x.ung_dung is None and loi_duong_dan_trong(x.ma):
            loi.append(f"[{i}].ma: {loi_duong_dan_trong(x.ma)}")
    return loi


def kiem_dinh_kem(cac_tep, duoc_rong: bool = False):
    """Hàm kiểm dùng chung cho mọi trường đính kèm. Sai thì từ chối, đúng thì trả lại chính danh sách."""
    loi = loi_dinh_kem(cac_tep, duoc_rong)
    if loi:
        raise TuChoi([f"dinh_kem{d}" for d in loi])
    return cac_tep


def loi_tham_so(gt, duong: str = "tham_so") -> list[str]:
    """Chỗ sai của một cây tham số: chỉ đối tượng có khoá là chữ, danh sách, chữ, số, đúng sai, trống."""
    loi: list[str] = []

    def di(x, d, tang):
        if x is None or type(x) in (str, bool, int):
            return
        if type(x) is float:
            if not math.isfinite(x):
                loi.append(f"{d}: số không hữu hạn")
        elif not isinstance(x, (dict, list, tuple)):
            loi.append(f"{d}: {type(x).__name__} không phải giá trị của cây tham số")
        elif tang >= TANG_THAM_SO:
            loi.append(f"{d}: cây tham số sâu quá {TANG_THAM_SO} tầng")
        elif isinstance(x, dict):
            for k, v in x.items():
                if type(k) is not str:
                    loi.append(f"{d}: khoá phải là chữ")
                else:
                    di(v, f"{d}.{k}", tang + 1)
        else:
            for i, v in enumerate(x):
                di(v, f"{d}[{i}]", tang + 1)

    di(gt, duong, 0)
    return loi


@functools.lru_cache(maxsize=None)
def _goi_y(kieu) -> dict:
    return get_type_hints(kieu, include_extras=True)


def _bo_trong(kieu):
    return next(k for k in get_args(kieu) if k is not type(None))


def _dau(kieu) -> Dau | None:
    return next((d for d in get_args(kieu)[1:] if isinstance(d, Dau)), None)


def dau_cua(kieu, truong: str) -> Dau | None:
    """Dấu kiểu gốc của một trường, để đọc danh sách giá trị hay tên bảng của nó."""
    h = _goi_y(kieu)[truong]
    if get_origin(h) in (Union, types.UnionType):
        h = _bo_trong(h)
    return _dau(h) if get_origin(h) is Annotated else None


def _khop_kieu(gt, kieu, duong: str, loi: list[str]) -> None:
    if type(gt) is not kieu:
        loi.append(f"{duong}: sai kiểu, cần {kieu.TEN}")
        return
    loi.extend(f"{duong}.{d}" for d in loi_cua(gt))
    if isinstance(gt, ConTro) and gt.ung_dung is not None:
        loi.append(f"{duong}: con trỏ ở trường này không được có ung_dung")


def _khop_dau(gt, nen, d: Dau, duong: str, loi: list[str]) -> None:
    t = d.ten
    if t in _KIEU_CHU:
        if type(gt) is not str:
            loi.append(f"{duong}: sai kiểu, cần chữ")
        elif t == "chu" and not gt.strip():
            loi.append(f"{duong}: chữ rỗng")
        elif t == "van_tay" and not _VAN_TAY.fullmatch(gt):
            loi.append(f"{duong}: vân tay phải là 64 chữ số hệ 16 viết thường")
        elif t == "ten" and not _TEN.fullmatch(gt):
            loi.append(f"{duong}: tên máy đọc phải khớp [a-z][a-z0-9_]{{0,47}}")
        elif t == "ma" and not ma_dung(gt, d.tham[0]):
            loi.append(f"{duong}: mã phải là {d.tham[0]}_ và 26 chữ ULID")
        elif t == "chon" and gt not in d.tham:
            loi.append(f"{duong}: {gt!r} không có trong {d.tham}")
    elif t in _KIEU_SO:
        if type(gt) is not int:  # đúng với sai và số thực không được đứng thay số nguyên
            loi.append(f"{duong}: sai kiểu, cần số nguyên, không nhận số thực hay đúng sai")
        elif t != "so_dau" and gt < 0:
            loi.append(f"{duong}: số âm")
    elif t == "dung_sai":
        if type(gt) is not bool:
            loi.append(f"{duong}: sai kiểu, cần đúng hoặc sai")
    elif t in _DAU_DINH_KEM:
        loi.extend(f"{duong}{x}" for x in loi_dinh_kem(gt, t == "dinh_kem0") if isinstance(gt, tuple))
        if not isinstance(gt, tuple):
            loi.append(f"{duong}: sai kiểu, cần danh sách con trỏ tep")
    elif t in ("ds", "ds1"):
        if not isinstance(gt, tuple):
            loi.append(f"{duong}: sai kiểu, cần danh sách")
        elif t == "ds1" and not gt:
            loi.append(f"{duong}: danh sách phải có ít nhất một phần tử")
        else:
            for i, x in enumerate(gt):
                _khop(x, get_args(nen)[0], f"{duong}[{i}]", loi)
    elif t == "tham_so":
        loi.extend(loi_tham_so(gt, duong))
    else:  # con_tro, ai: kiểu lồng chỉ nhận một phần danh sách loại
        truoc = len(loi)
        _khop_kieu(gt, nen, duong, loi)
        if len(loi) == truoc and gt.loai not in d.tham:
            loi.append(f"{duong}: loại {gt.loai!r} không được nhận ở trường này, chỉ nhận {d.tham}")


def _khop(gt, kieu, duong: str, loi: list[str]) -> None:
    goc = get_origin(kieu)
    if goc in (Union, types.UnionType):  # trường có dấu ?: được trống
        if gt is not None:
            _khop(gt, _bo_trong(kieu), duong, loi)
    elif gt is None:
        loi.append(f"{duong}: thiếu trường")
    elif goc is Annotated:
        _khop_dau(gt, get_args(kieu)[0], _dau(kieu), duong, loi)
    else:
        _khop_kieu(gt, kieu, duong, loi)


def _sai_ban(kieu, ban) -> str:
    return f"ban: hợp đồng {kieu.CO_CHE} đang ở bản {kieu.BAN}, không nhận bản {ban}"


def loi_cua(ban_ghi) -> list[str]:
    """Mọi chỗ sai của một bản ghi so với hợp đồng. Rỗng là đúng."""
    kieu = type(ban_ghi)
    if not isinstance(ban_ghi, GiaTri):
        return [f"{kieu.__name__} không phải kiểu của hợp đồng"]
    la_ban_ghi = isinstance(ban_ghi, BanGhi)
    if la_ban_ghi and type(ban_ghi.ban) is int and ban_ghi.ban != kieu.BAN:
        return [_sai_ban(kieu, ban_ghi.ban)]
    loi: list[str] = []
    gy = _goi_y(kieu)
    for f in dataclasses.fields(kieu):
        _khop(getattr(ban_ghi, f.name), gy[f.name], f.name, loi)
    if not loi and la_ban_ghi and not ma_dung(ban_ghi.ma, kieu.TEN):
        loi.append(f"ma: mã của bản ghi phải là {kieu.TEN}_ và 26 chữ ULID")
    return loi or list(ban_ghi.luat())


def kiem(ban_ghi):
    """Hàm kiểm của mọi kiểu. Sai thì từ chối, đúng thì trả lại chính bản ghi."""
    loi = loi_cua(ban_ghi)
    if loi:
        ten = getattr(type(ban_ghi), "TEN", "") or "dữ liệu"
        raise TuChoi([f"{ten}: {d}" for d in loi])
    return ban_ghi


def xuat(gt):
    """Đổi một giá trị của hợp đồng ra dữ liệu thô: kiểu thành đối tượng theo tên trường, trường trống thành null."""
    if isinstance(gt, GiaTri):
        return {f.name: xuat(getattr(gt, f.name)) for f in dataclasses.fields(gt)}
    if isinstance(gt, (tuple, list)):
        return [xuat(x) for x in gt]
    if isinstance(gt, dict):
        return {k: xuat(v) for k, v in gt.items()}
    return gt


def van_tay_cua(gia_tri) -> str:
    """Vân tay của một giá trị: SHA-256 của dữ liệu thô viết thành JSON có khoá xếp thứ tự."""
    tho = json.dumps(xuat(gia_tri), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(tho.encode("utf-8")).hexdigest()


def gui(ban_ghi) -> dict:
    """Đầu gửi: kiểm rồi mới đổi ra dữ liệu thô."""
    return xuat(kiem(ban_ghi))


def _doc(gt, kieu, duong: str, loi: list[str]):
    goc = get_origin(kieu)
    if goc in (Union, types.UnionType):
        return None if gt is None else _doc(gt, _bo_trong(kieu), duong, loi)
    if goc is Annotated:
        nen, d = get_args(kieu)[0], _dau(kieu)
        if d.ten in ("ds", "ds1") + _DAU_DINH_KEM and isinstance(gt, list):
            return tuple(_doc(x, get_args(nen)[0], f"{duong}[{i}]", loi) for i, x in enumerate(gt))
        return _doc(gt, nen, duong, loi) if d.ten in ("con_tro", "ai") else gt
    if dataclasses.is_dataclass(kieu) and isinstance(gt, dict):
        return _dung(kieu, gt, duong + ".", loi)
    return gt


def _dung(kieu, du_lieu: dict, duong: str, loi: list[str]):
    gy = _goi_y(kieu)
    cac_truong = dataclasses.fields(kieu)
    for la in sorted(str(k) for k in set(du_lieu) - {f.name for f in cac_truong}):
        loi.append(f"{duong}{la}: trường lạ, hợp đồng không có")
    kw = {}
    for f in cac_truong:
        if f.name in du_lieu:
            kw[f.name] = _doc(du_lieu[f.name], gy[f.name], duong + f.name, loi)
        elif f.default is dataclasses.MISSING:
            loi.append(f"{duong}{f.name}: thiếu trường")
            kw[f.name] = None
    return kieu(**kw)


def nhan(kieu, du_lieu):
    """Đầu nhận: dựng bản ghi từ dữ liệu thô rồi kiểm. Thiếu, thừa, sai kiểu, sai số bản đều từ chối."""
    if not (isinstance(kieu, type) and issubclass(kieu, GiaTri)):
        raise TuChoi("kiểu nhận không phải kiểu của hợp đồng")
    if not isinstance(du_lieu, dict):
        raise TuChoi(f"{kieu.TEN}: dữ liệu nhận phải là một đối tượng")
    if issubclass(kieu, BanGhi):
        ban = du_lieu.get("ban")
        if ban is not None and (type(ban) is not int or ban != kieu.BAN):
            raise TuChoi(f"{kieu.TEN}: {_sai_ban(kieu, ban)}")
    loi: list[str] = []
    ban_ghi = _dung(kieu, du_lieu, "", loi)
    if loi:
        raise TuChoi([f"{kieu.TEN}: {d}" for d in loi])
    return kiem(ban_ghi)
