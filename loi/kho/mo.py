"""Hàm mở kho. Chỗ duy nhất của `loi\\` nối tới SQLite, và hàm nào cũng bắt buộc `NguCanhNguoi` (T1.16), trừ đúng
hai ngoại lệ có tên ở tệp này: lối riêng `mo_he_thong_cho_so_nguoi` của Sổ người và lối riêng `_mo_khoa_cho_loi` của
khoá của lõi (xem cuối tệp). Hai lối đó không nhận và không sinh ngữ cảnh người nào; mỗi lối có bài quét giữ chỗ gọi.

Kho khoá KHÔNG mở bằng hàm công khai nào của tệp này (lượt kiểm an toàn thứ năm, điểm L1; phiên nối 1.6g): `mo_kho`
từ chối loại `khoa` với mọi ngữ cảnh, kể cả cấp chu, vì `Kho` trả về mang kết nối thô của tệp. Kho khoá chỉ mở bằng
hai lối gạch dưới: `_mo_khoa` (có người; CHỈ `kho_khoa.py` gọi, rồi bọc trong `KhoKhoa` xét từng dòng) và
`_mo_khoa_cho_loi` (không người; CHỈ `khoa_loi.py` gọi). Không tên công khai nào của `loi\\kho\\` trả ra `Kho` loại
khoa hay kết nối của nó; có bài quét chạy thật giữ.

Bốn kho theo `BanGhi.KHO`: he_thong (`he_thong.sqlite`), bo_nao (`bo_nao\\<mã>\\so.sqlite`), rieng
(`rieng\\<người>\\so.sqlite`), khoa (`khoa.sqlite`). Mỗi bộ não một tệp. Mỗi lần mở: xét người, xét quyền tệp
(`quyen_tep.can_sach`), bật WAL, `foreign_keys=ON`, `busy_timeout`, chạy đổi khuôn, so dòng nhận mặt của tệp.
Kho chưa có thì không tự tạo: phải gọi với `tao=True`, và chỉ người có cấp chu tạo được kho (ngăn riêng thì
chính người đó tạo). Kho hệ thống: hàm mở công khai chỉ nhận ngữ cảnh cấp chu (bản sửa 5, điểm L4 của báo cáo kiểm
an toàn); người khác tới phần của mình qua hàm của Sổ người, không cầm kết nối của kho. Cấp khach không mở kho khoá.

Kho thật và kho thử (câu 237, 248): gốc dữ liệu phải là đường thật, và không thư mục nào trên đường tới tệp kho là
lối nối. Lúc tạo tệp kho, dòng nhận mặt `ve_kho` ghi một lần `che_do` (thu khi gốc mang đúng tên kho thử, còn lại là
that) và `goc_luc_tao` (đường thật của gốc). Lúc mở, năm ô của bảng quyết định ở mục 2 trang Nền kỹ thuật:
dấu thu, đường thật bằng `goc_luc_tao`, gốc đúng tên: kho thử; dấu thu mà lệch đường hay lệch tên: `KhoLa`; dấu that
ở gốc mang tên kho thử: `KhoLa`; dấu that ở mọi gốc khác: kho thật, đường nào cũng mở, `goc_luc_tao` không so. Mọi
kho của một gốc phải cùng dấu với kho hệ thống của gốc đó; gốc chưa có kho hệ thống thì không so.

Kho khoá chỉ mở khi nơi dữ liệu có thư mục chìa, là đường thật, nằm ngoài gốc dữ liệu (`NoiDuLieu.thu_muc_chia_that`).
Bộ tệp đổi khuôn lấy từ hằng `THU_MUC_DOI`; không hàm mở nào nhận thư mục đổi khuôn từ bên gọi.
"""

import os
import sqlite3
import weakref
from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m1_nguoi import NguCanhNguoi, kiem_dau
from loi.kho import doi_khuon
from loi.kho.loi import ChuaDonDuoc, KhoLa, KhongCoKho, KhongMo, LoiKho
from loi.kho.noi import NoiDuLieu
from loi.kho.quyen_tep import can_sach

LOAI_KHO = ("he_thong", "bo_nao", "rieng", "khoa")
CHO_BAN_MS = 5000
THU_MUC_DOI = Path(__file__).resolve().parent / "doi"


@dataclass(frozen=True)
class Kho:
    """Một kho đang mở. `nd` là kết nối SQLite ở chế độ tự ghi: giao dịch thì gọi `BEGIN IMMEDIATE` rồi `COMMIT`.
    Kết nối chỉ nói chuyện với tệp kho của nó: `ATTACH`, `DETACH`, `VACUUM INTO` bị từ chối (`_cam_gan_tep_khac`)."""

    loai: str
    cua: str  # he_thong, khoa, mã bộ não, hoặc mã người
    duong: Path
    ma_nguoi: str | None  # MÃ người đã mở kho; trống chỉ ở kho do lối riêng của Sổ người mở
    nd: sqlite3.Connection
    che_do: str = "that"  # dấu của tệp kho, lối mở đặt sau khi đã xét đủ bảng quyết định; chỉ `la_kho_thu` đọc
    goc: str = ""  # đường thật của gốc dữ liệu chứa kho, lối mở đặt: dấu niêm của ngữ cảnh được so với ô này
    so_nguoi_mo: bool = False  # dấu "do Sổ người mở": chỉ `mo_he_thong_cho_so_nguoi` đặt
    cap: str | None = None  # cấp của người đã mở kho, lúc mở; chỉ để đọc, quyền thì xét lại trên ngữ cảnh có dấu
    ma_rieng: str = ""  # chỉ kho khoá: mã riêng của tệp kho, lối mở đọc từ tệp; tệp chìa chỉ bóc cho đúng mã này

    def dong(self) -> None:
        self.nd.close()


_DA_TRA = weakref.WeakValueDictionary()  # số danh tính của đối tượng ra chính `Kho` mà một lối mở của tệp này đã trả
_NGUOI_MO = {}  # sổ kín: số danh tính của `Kho` ra ngữ cảnh có dấu của người đã mở nó; chỉ `_nguoi_mo_kho` đọc
_SO_NGUOI_DA_MO = set()  # đường thật của các gốc mà lối riêng của Sổ người đã mở trong tiến trình này
# Cùng chốt đó, theo DANH TÍNH của thư mục gốc trên đĩa (số ổ, số tệp) ra đường thật đã mở: hai cách viết của cùng
# một thư mục vẫn là một gốc, kể cả khi một cách viết lọt qua phép so chuỗi (điểm V2 của lượt kiểm an toàn thứ ba).
_DANH_TINH_SO_NGUOI = {}


def _danh_tinh(thu_muc: Path) -> tuple | None:
    """Danh tính của một thư mục trên đĩa: (số ổ, số tệp). Hệ tệp không cho biết thì trả trống."""
    try:
        st = os.stat(thu_muc)
    except OSError:
        return None
    return (st.st_dev, st.st_ino) if st.st_ino else None


def la_kho_da_mo(kho) -> bool:
    """Đúng khi `kho` là CHÍNH đối tượng `Kho` mà một lối mở của tệp này đã trả. Bản chép, bản `dataclasses.replace`
    (đổi ô `che_do`, ô `ma_nguoi`, ô `goc`) hay một `Kho` dựng tay đều sai: các ô của `Kho` chỉ tin được trên đúng đối
    tượng mà lối mở đã đặt (điểm M1 của lượt kiểm an toàn thứ hai)."""
    return type(kho) is Kho and _DA_TRA.get(id(kho)) is kho


def _nguoi_mo_kho(kho) -> NguCanhNguoi | None:
    """Ngữ cảnh có dấu của người đã mở `kho`, lấy từ sổ kín của tệp này; kho do lối riêng của Sổ người mở thì trống.
    `Kho` không giữ đối tượng có dấu ở ô nào của nó, chỉ giữ mã người và cấp: ai cầm một `Kho` (qua Sổ vết, qua kho
    khoá) không vì thế mà cầm ngữ cảnh của người mở (điểm V3 của lượt kiểm an toàn thứ ba). Chỉ trả lời trên đúng
    đối tượng lối mở đã trả. Tên gạch dưới (lượt kiểm thứ bốn): CHỈ tệp của `loi\\kho\\` gọi, có bài quét."""
    if not la_kho_da_mo(kho):
        raise TuChoi("người mở kho: chỉ hỏi được trên một `Kho` do `mo.py` mở, đúng đối tượng lối mở đã trả")
    return _NGUOI_MO.get(id(kho))


def can_nguoi(nguoi, goc: str | None = None) -> NguCanhNguoi:
    """Không đưa ra người đang dùng, hay đưa thứ không đúng hợp đồng, thì từ chối. Dấu niêm xét TRƯỚC (bản sửa
    5): ngữ cảnh không do Sổ người dựng từ sổ (dấu trống), hay đã bị sửa một ô sau khi đóng dấu, không mở được
    kho nào. Thùng rác, kho khoá, công cụ khôi phục và lần ghi cấu hình từ lần hai đều đi qua hàm này.
    `goc` là đường thật của gốc dữ liệu sắp thao tác: ngữ cảnh do Sổ người của gốc khác đóng dấu thì từ chối (điểm
    M2 của lượt kiểm an toàn thứ hai). Bỏ trống thì không so gốc; mọi lối mở kho của tệp này đều đưa."""
    if type(nguoi) is not NguCanhNguoi:
        raise TuChoi("mở kho: phải đưa ra NguCanhNguoi của người đang dùng")
    return kiem(kiem_dau(nguoi, goc))


def _noi_tho(duong: Path, cho_ms: int = CHO_BAN_MS) -> sqlite3.Connection:
    """Kết nối SQLite trần tới một tệp đã có. Chỉ `mo_kho` và công cụ khôi phục của `doi_khuon` gọi."""
    return sqlite3.connect(duong, timeout=cho_ms / 1000, isolation_level=None)


def _duong(noi: NoiDuLieu, loai: str, cua) -> Path:
    if loai == "he_thong" and cua == "he_thong":
        return noi.he_thong
    if loai == "bo_nao":
        return noi.so_bo_nao(cua)
    if loai == "rieng":
        return noi.so_rieng(cua)
    raise TuChoi(f"mở kho: không có kho {loai!r} của {cua!r}")


def _duoc_mo(nguoi: NguCanhNguoi, loai: str, cua: str, tao: bool) -> None:
    la_chu = nguoi.cap == "chu"
    if loai == "he_thong" and not la_chu:
        raise TuChoi("kho hệ thống: hàm mở công khai chỉ nhận ngữ cảnh cấp chu")
    if loai == "khoa" and nguoi.cap == "khach":
        raise TuChoi("kho khoá: cấp khach không mở")
    if loai == "bo_nao" and nguoi.bo_nao != cua and not la_chu:
        raise TuChoi("sổ của bộ não: chỉ người đang ở bộ não đó mở được; hỏi chéo chỉ anh")
    if loai == "rieng" and (nguoi.nguoi != cua or nguoi.cap == "khach"):
        raise TuChoi("ngăn riêng: chỉ chính người đó mở được")
    if tao and loai != "rieng" and not la_chu:
        raise TuChoi("tạo kho mới: chỉ người có cấp chu")


def _tao_tep(noi: NoiDuLieu, duong: Path) -> None:
    thieu = [p for p in reversed(duong.relative_to(noi.goc).parents) if p.parts]
    for p in thieu:
        (noi.goc / p).mkdir(mode=0o700, exist_ok=True)
    os.close(os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))


def _bo_tep_moi(duong: Path) -> None:
    for tep in (duong, duong.with_name(duong.name + "-wal"), duong.with_name(duong.name + "-shm")):
        try:
            tep.unlink()
        except OSError:
            pass


def _dau_moi(noi: NoiDuLieu) -> str:
    """Dấu ghi vào một tệp kho tạo mới ở gốc này. Chỉ nhìn tên thư mục cuối của gốc, đã là đường thật."""
    return "thu" if noi.mang_ten_kho_thu else "that"


def _dau_he_thong(noi: NoiDuLieu) -> str | None:
    """Dấu của kho hệ thống của gốc, để các kho khác của gốc so. Gốc chưa có kho hệ thống thì trả trống."""
    tep = noi.he_thong
    if not tep.exists():
        return None
    if not noi.la_duong_that(tep) or not tep.is_file():
        raise KhongMo("he_thong.sqlite của gốc là lối nối hay không phải tệp: không kho nào của gốc mở")
    nd = None
    try:
        nd = _noi_tho(tep)
        cot = [c[1] for c in nd.execute("PRAGMA table_info(ve_kho)")]
        dong = nd.execute("SELECT che_do FROM ve_kho" if "che_do" in cot else "SELECT 'that' FROM ve_kho").fetchall()
    except sqlite3.Error as e:
        raise KhongMo(f"he_thong.sqlite của gốc không đọc được dấu ({e}): không kho nào của gốc mở") from e
    finally:
        if nd is not None:
            nd.close()
    if len(dong) != 1:
        raise KhoLa("he_thong.sqlite của gốc không có đúng một dòng nhận mặt: không kho nào của gốc mở")
    return dong[0][0]


def _xet_che_do(noi: NoiDuLieu, goc_that: str, loai: str, che_do, goc_luc_tao, dau_goc) -> None:
    """Bảng quyết định năm ô. Qua được thì dấu thu nghĩa là kho thử, dấu that nghĩa là kho thật."""
    ten_thu = noi.mang_ten_kho_thu
    if che_do == "thu":
        if not ten_thu or goc_luc_tao != goc_that:
            raise KhoLa("tệp kho mang dấu kho thử mà không nằm đúng ở gốc kho thử đã ghi lúc tạo: không mở")
    elif che_do != "that":
        raise KhoLa("tệp kho mang dấu chế độ lạ: không mở")
    elif ten_thu:
        raise KhoLa("tệp kho mang dấu kho thật nằm trong gốc mang tên kho thử: không mở, kho thật không thành kho thử")
    if loai != "he_thong" and dau_goc is not None and dau_goc != che_do:
        raise KhoLa("tệp kho khác dấu với kho hệ thống của gốc: không mở")


def _so_nhan_mat(nd: sqlite3.Connection, loai: str, cua: str, moi: bool, dau: tuple[str, str]) -> tuple:
    """So dòng nhận mặt của tệp; tệp vừa tạo thì ghi dòng đó, kèm dấu và đường thật của gốc.
    Trả (che_do, goc_luc_tao) đang ghi trong tệp."""
    dong = nd.execute("SELECT loai, cua, che_do, goc_luc_tao FROM ve_kho").fetchall()
    if not dong and moi:
        nd.execute("INSERT INTO ve_kho (loai, cua, che_do, goc_luc_tao) VALUES (?, ?, ?, ?)", (loai, cua, *dau))
        dong = nd.execute("SELECT loai, cua, che_do, goc_luc_tao FROM ve_kho").fetchall()
    if len(dong) != 1 or dong[0][:2] != (loai, cua):
        raise KhoLa(f"tệp kho không phải của {loai} {cua}: không mở, không gộp vào kho khác")
    return dong[0][2:]


def _doc_ma_rieng(nd: sqlite3.Connection) -> str:
    """Mã riêng của tệp kho khoá (bước đổi khuôn 0003 của loại `khoa` sinh, trigger cấm sửa). Không có đúng một mã
    đúng khuôn thì không mở: tệp chìa gắn với mã này (điểm L2 của lượt kiểm an toàn thứ năm)."""
    dong = nd.execute("SELECT ma FROM ma_rieng").fetchall()
    ma = dong[0][0] if len(dong) == 1 else None
    if type(ma) is not str or len(ma) != 32 or set(ma) - set("0123456789abcdef"):
        raise KhoLa("khoa.sqlite không có đúng một mã riêng đúng khuôn: không mở")
    return ma


def _xet_lenh(viec, *_) -> int:
    """Bộ xét lệnh của SQLite cho mọi kết nối của kho: từ chối gắn và gỡ tệp cơ sở dữ liệu khác. `VACUUM INTO` (và
    `VACUUM` trần) cũng bị từ chối theo, vì SQLite làm chúng bằng một lệnh gắn tệp bên trong."""
    return sqlite3.SQLITE_DENY if viec in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH) else sqlite3.SQLITE_OK


def _cam_gan_tep_khac(nd: sqlite3.Connection) -> None:
    """Một kết nối của kho chỉ nói chuyện với đúng tệp kho của nó (lượt kiểm an toàn thứ sáu, V1, V2): `ATTACH` trên ô
    `nd` của một `Kho` bất kỳ từng là một lối nối trần thứ hai tới `khoa.sqlite`, `he_thong.sqlite` và sổ của bộ não
    khác. Hai lớp: bộ xét lệnh từ chối `ATTACH`, `DETACH`; trần số kho gắn thêm bằng 0. Đặt SAU bước đổi khuôn, vì
    bước đó sao bản dự phòng bằng `VACUUM INTO`.
    Đây là lớp "không nên", không phải "không thể": ai cầm kết nối trần tự gỡ được bộ xét lệnh và nâng lại trần bằng
    lời gọi của chính kết nối. Đóng hẳn là việc bỏ kết nối trần khỏi tay tầng trên, trước lát 2.10."""
    nd.set_authorizer(_xet_lenh)
    nd.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)


def la_kho_thu(kho) -> bool:
    """Hàm duy nhất nói một kho đang mở là kho thử. Chỉ đọc ô `che_do` mà `mo_kho` đã đặt: `mo_kho` chỉ trả kho mang
    dấu thu khi đường thật của gốc đang mở bằng đúng `goc_luc_tao` và gốc mang đúng tên kho thử. Chỉ trả lời trên
    đúng đối tượng `Kho` mà lối mở đã trả (`la_kho_da_mo`): ô `che_do` của một bản `replace` không được tin."""
    if not la_kho_da_mo(kho):
        raise TuChoi("kho thử hay kho thật: chỉ hỏi được trên một `Kho` do `mo.py` mở, đúng đối tượng lối mở đã trả; "
                     "bản chép hay bản đã sửa ô thì không")
    return kho.che_do == "thu"


def mo_kho(noi, nguoi: NguCanhNguoi, loai, cua, *, tao: bool = False) -> Kho:
    """Mở một kho cho người đang dùng. Loại `khoa` bị từ chối với MỌI người: kho khoá không phát kết nối thô qua
    tên công khai nào, ai cần khoá thì đi qua `kho_khoa.mo_kho_khoa`."""
    nguoi = can_nguoi(nguoi, noi.goc_that() if type(noi) is NoiDuLieu else None)
    if type(noi) is not NoiDuLieu or loai not in LOAI_KHO or type(tao) is not bool:
        raise TuChoi("mở kho: nơi dữ liệu, loại kho hay cờ tạo không đúng")
    if loai == "khoa":
        raise TuChoi("kho khoá: không mở bằng hàm mở công khai, với bất kỳ ai; khoá lấy qua hàm của kho khoá")
    duong = _duong(noi, loai, cua)
    _duoc_mo(nguoi, loai, cua, tao)
    return _mo_tep(noi, nguoi, loai, cua, duong, tao)


def _mo_tep(noi: NoiDuLieu, nguoi: NguCanhNguoi | None, loai: str, cua: str, duong: Path, tao: bool,
            so_nguoi_mo: bool = False) -> Kho:
    """Phần chung của mọi lối mở, sau khi đã xét ai được mở: đường thật, quyền tệp, WAL, đổi khuôn, dòng nhận mặt,
    bảng năm ô. `nguoi` trống chỉ khi một trong hai lối riêng gọi; chỉ lối riêng của Sổ người đưa `so_nguoi_mo`, và
    khi đó kho mang dấu do Sổ người mở. Kho của lối riêng của khoá của lõi không người, không dấu đó."""
    if not noi.goc.is_dir():
        raise KhongCoKho(f"chưa có thư mục dữ liệu {noi.goc}")
    goc_that = noi.goc_that()
    if loai == "khoa":
        noi.thu_muc_chia_that()
    if not noi.la_duong_that(duong):
        raise KhongMo(f"{duong.name}: một thư mục trên đường tới tệp kho là lối nối hay lối tắt, kho không mở")
    dau_goc = None if loai == "he_thong" else _dau_he_thong(noi)
    can_sach(noi, [p for p in (duong, *duong.parents) if p != noi.goc and p.is_relative_to(noi.goc)])
    moi = not duong.exists()
    if moi and not tao:
        raise KhongCoKho(f"chưa có kho {loai} của {cua}")
    if moi:
        if dau_goc not in (None, _dau_moi(noi)):
            raise KhoLa("gốc này có kho hệ thống khác dấu với kho sắp tạo: không tạo, không mở")
        _tao_tep(noi, duong)
    nd = None
    try:
        nd = _noi_tho(duong)
        if nd.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
            raise KhongMo(f"{duong.name}: không bật được chế độ WAL")
        nd.execute("PRAGMA foreign_keys=ON")
        nd.execute(f"PRAGMA busy_timeout={CHO_BAN_MS}")
        doi_khuon.doi_khuon(nd, duong, THU_MUC_DOI / loai)
        che_do, goc_luc_tao = _so_nhan_mat(nd, loai, cua, moi, (_dau_moi(noi), goc_that))
        _xet_che_do(noi, goc_that, loai, che_do, goc_luc_tao, dau_goc)
        ma_rieng = _doc_ma_rieng(nd) if loai == "khoa" else ""
        _cam_gan_tep_khac(nd)
    except (sqlite3.Error, LoiKho) as e:
        if nd is not None:
            nd.close()
        if moi:
            _bo_tep_moi(duong)
        if isinstance(e, LoiKho):
            raise
        raise KhongMo(f"{duong.name}: không mở được ({e})") from e
    kho = Kho(loai=loai, cua=cua, duong=duong, ma_nguoi=None if nguoi is None else nguoi.nguoi, nd=nd,
              che_do=che_do, so_nguoi_mo=nguoi is None and so_nguoi_mo, goc=goc_that,
              cap=None if nguoi is None else nguoi.cap, ma_rieng=ma_rieng)
    _DA_TRA[id(kho)] = kho
    if nguoi is not None:
        _NGUOI_MO[id(kho)] = nguoi
        weakref.finalize(kho, _NGUOI_MO.pop, id(kho), None)
    return kho


def _mo_khoa(noi, nguoi: NguCanhNguoi, *, tao: bool = False) -> Kho:
    """Lối mở kho khoá có người, tên gạch dưới: CHỈ `loi\\kho\\kho_khoa.py` gọi (`mo_kho_khoa`, `tao_chia`), có bài
    quét giữ. Luật như trước: phải có người có dấu của đúng gốc, cấp khach không mở, chỉ cấp chu tạo. `Kho` trả về
    mang kết nối thô của `khoa.sqlite`, nên bên gọi không được đưa nó ra ngoài tầng kho."""
    nguoi = can_nguoi(nguoi, noi.goc_that() if type(noi) is NoiDuLieu else None)
    if type(noi) is not NoiDuLieu or type(tao) is not bool:
        raise TuChoi("mở kho khoá: nơi dữ liệu hay cờ tạo không đúng")
    _duoc_mo(nguoi, "khoa", "khoa", tao)
    return _mo_tep(noi, nguoi, "khoa", "khoa", noi.khoa, tao)


def mo_he_thong(noi, nguoi: NguCanhNguoi, *, tao: bool = False) -> Kho:
    """Kho hệ thống: người, cấp, ứng dụng, cài đặt, chi phí."""
    return mo_kho(noi, nguoi, "he_thong", "he_thong", tao=tao)


def mo_so_bo_nao(noi, nguoi: NguCanhNguoi, bo_nao, *, tao: bool = False) -> Kho:
    """Sổ của một bộ não. Gọi bằng mã bộ não; mã lạ hay bộ não chưa có thì không mở, không rơi vào bộ não khác."""
    return mo_kho(noi, nguoi, "bo_nao", bo_nao, tao=tao)


def mo_rieng(noi, nguoi: NguCanhNguoi, cua_ai, *, tao: bool = False) -> Kho:
    """Ngăn riêng của một người: trí nhớ riêng, việc của tôi."""
    return mo_kho(noi, nguoi, "rieng", cua_ai, tao=tao)


def mo_he_thong_cho_so_nguoi(noi) -> Kho:
    """Lối riêng của Sổ người, ngoại lệ có tên của T1.16. Sổ người phải mở kho hệ thống trước khi biết ai đang dùng.
    Chỉ mở `he_thong.sqlite` đã có, không tạo kho; không nhận và không sinh ra ngữ cảnh người nào: kho trả về để trống
    ô người và mang dấu do Sổ người mở. Qua đủ các bước xét của mọi lối mở (gốc là đường thật, quyền tệp, đổi khuôn,
    dòng nhận mặt, bảng năm ô) và đặt ô chế độ. Chỉ `loi\\nguoi\\so.py` được gọi, có bài quét giữ.
    Mỗi gốc dữ liệu chỉ MỘT lần mở trong một tiến trình: lần hai bị từ chối, kể cả khi kho lần một đã đóng (điểm M1
    của lượt kiểm an toàn thứ hai), nên không dựng được Sổ người thứ hai, với khoá băm hay hàm sinh mã khác, cạnh
    hay thay cho Sổ người đang chạy. Mở lại là việc của lần khởi động sau. Chốt so cả chuỗi đường thật lẫn danh
    tính của thư mục gốc trên đĩa."""
    if type(noi) is not NoiDuLieu:
        raise TuChoi("mở kho hệ thống cho Sổ người: nơi dữ liệu không đúng")
    da_mo = str(noi.goc) in _SO_NGUOI_DA_MO
    goc_that = noi.goc_that()  # xét chuỗi của gốc trước mọi lời gọi hệ tệp
    danh_tinh = _danh_tinh(noi.goc)
    cu = _DANH_TINH_SO_NGUOI.get(danh_tinh)
    if cu is not None and cu != goc_that and _danh_tinh(Path(cu)) != danh_tinh:
        del _DANH_TINH_SO_NGUOI[danh_tinh]  # thư mục cũ đã mất, số tệp được hệ tệp dùng lại cho thư mục khác
        cu = None
    if da_mo or goc_that in _SO_NGUOI_DA_MO or cu is not None:
        raise TuChoi("mở kho hệ thống cho Sổ người: gốc này đã có một Sổ người mở trong tiến trình này, không mở lần "
                     "hai; mở lại là việc của lần khởi động sau")
    kho = _mo_tep(noi, None, "he_thong", "he_thong", noi.he_thong, False, so_nguoi_mo=True)
    _SO_NGUOI_DA_MO.add(kho.goc)
    if danh_tinh is not None:
        _DANH_TINH_SO_NGUOI[danh_tinh] = kho.goc
    return kho


def _mo_khoa_cho_loi(noi, *, tao: bool = False) -> Kho:
    """Lối riêng của khoá của lõi, ngoại lệ có tên thứ hai của T1.16 (bản sửa thiết kế số 6). Máy chủ cần khoá băm
    định danh trước khi nhận diện được ai, và lúc cài đặt chưa có người nào, nên `khoa_loi.py` phải mở `khoa.sqlite`
    mà không có người. Không nhận và không sinh ra ngữ cảnh người nào: kho trả về để trống ô người, KHÔNG mang dấu do
    Sổ người mở, nên kho khoá công khai (`KhoKhoa`), thùng rác, Sổ người đều từ chối dựng trên nó. Qua đủ các bước xét
    của mọi lối mở: gốc là đường thật và không bắt đầu bằng hai gạch chéo, thư mục chìa, quyền tệp, đổi khuôn, dòng
    nhận mặt, bảng năm ô. CHỈ `loi\\kho\\khoa_loi.py` được gọi, có bài quét giữ; nó không trả kho hay kết nối ra ngoài.
    Tên gạch dưới từ phiên nối 1.6g (điểm L1, L2 của lượt kiểm an toàn thứ năm): `Kho` trả về mang kết nối thô.
    Cờ `tao` là lối tạo hẹp duy nhất của tầng kho không đòi người: chỉ nhận khi gốc chưa có kho hệ thống (chưa có
    Chủ) và chưa có tệp chìa, xét ngay ở đây; đã có một trong hai thì từ chối, không tạo, không mở. Gốc nằm bên trong
    một thư mục đã có `he_thong.sqlite` hay `khoa.sqlite` (thư mục con của gốc khác) cũng từ chối. Kho khoá đã có
    thì cờ này không ghi đè gì. Việc kho chưa có dòng nào là phần `khoa_loi.py` xét trong giao dịch ghi."""
    if type(noi) is not NoiDuLieu or type(tao) is not bool:
        raise TuChoi("mở kho khoá cho khoá của lõi: nơi dữ liệu hay cờ tạo không đúng")
    goc_that = noi.goc_that()  # xét chuỗi của gốc trước mọi lời gọi hệ tệp
    if tao:
        for cha in Path(goc_that).parents:  # không tạo kho khoá bên trong gốc dữ liệu của người khác (lượt kiểm năm)
            if any((cha / ten).exists() or (cha / ten).is_symlink() for ten in (noi.he_thong.name, noi.khoa.name)):
                raise TuChoi("tạo kho khoá lần đầu: gốc nằm bên trong một thư mục đã có kho hệ thống hay kho khoá; "
                             "không tạo kho khoá trong gốc dữ liệu khác")
        tep_chia = noi.thu_muc_chia_that() / noi.chia.name
        if noi.he_thong.exists() or noi.he_thong.is_symlink():
            raise TuChoi("tạo kho khoá lần đầu: gốc đã có kho hệ thống (đã có Chủ); tạo kho mới là việc của người "
                         "có cấp chu")
        if tep_chia.exists() or tep_chia.is_symlink():
            raise TuChoi("tạo kho khoá lần đầu: đã có tệp chìa; đường tạo lần đầu không chạy lại, không ghi đè")
    return _mo_tep(noi, None, "khoa", "khoa", noi.khoa, tao)


def don_wal(kho) -> None:
    """Dồn hết tệp WAL của một kho đang mở vào tệp kho rồi cắt tệp WAL về rỗng, để chữ vừa bỏ không nằm lại ở đó.
    Sổ vết gọi sau khi bỏ chữ, ngoài giao dịch. Còn kết nối khác đang đọc hay ghi dở, hay chính kết nối này đang giữa
    một giao dịch, thì ném `ChuaDonDuoc`: bên gọi biết là chữ cũ có thể còn, gọi lại sau."""
    if not la_kho_da_mo(kho):
        raise TuChoi("dồn tệp WAL: chỉ dồn được một `Kho` do `mo.py` mở")
    try:
        ban = kho.nd.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]
    except sqlite3.Error as e:
        raise ChuaDonDuoc(f"{kho.duong.name}: chưa dồn được tệp WAL ({e})") from e
    if ban:
        raise ChuaDonDuoc(f"{kho.duong.name}: chưa dồn hết tệp WAL, còn kết nối khác đang đọc hay ghi dở")
