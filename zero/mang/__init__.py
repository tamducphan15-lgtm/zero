"""Khung cắm: mỗi tính năng là một tệp zero/mang/<ten>.py, tự khai những gì nó góp vào Zero. Bỏ tệp đi là bỏ tính năng, không phải sửa chỗ khác.

Một mảng khai được các tên sau, đều không bắt buộc:
- BANG, BANG_CHUNG: danh sách lệnh SQL nâng cấp dần sổ của bộ não, sổ chung. Đã giao rồi thì chỉ thêm vào cuối, không sửa bước cũ.
- router: APIRouter của FastAPI (đường bắt đầu bằng /api; trang công khai thì bắt đầu bằng /s). Người, bộ não lấy bằng Depends ở `duong.py`.
- CONG_CU: danh sách mt.Tool; `goi(l, ten, tham_so)` chạy công cụ, trả chữ (hàm thường chạy ở luồng riêng, hàm async chạy thẳng).
- CHI_CHU: tập tên công cụ chỉ lượt của Chủ mới có.
- NHAN: {tên công cụ: (câu người đọc, trường tham số hiện kèm)}. GHI: tập tên công cụ làm đổi thứ người dùng thấy, để bước kiểm lấy làm chứng.
- HEN: tập tên công cụ đặt một chuyện sẽ tự tới sau (nhắc hẹn, canh trang), để lời "sẽ báo" của Zero không bị coi là hứa suông.
- loi_dan(bo_nao, nguoi): đoạn thêm vào lời dẫn hệ thống. Ít đổi giữa các câu, để bộ nhớ đệm dùng lại được.
- dung_luot(l): lượt vừa dựng xong, trước khi chạy. Đổi được `l.cwd` (thư mục làm), `l.quyen`, `l.bien` (biến môi trường của Claude Code).
- kem_cau(l): đoạn đi kèm riêng câu này, đứng trước câu hỏi. Chỗ này mới đặt thứ tìm theo câu hỏi.
- truoc_giao(l): hàm async, chạy khi Claude đã viết xong, trước khi soát. Sửa được `l.chu`.
- nhac_buoc(l): đoạn kèm ngay sau kết quả một bước, model đọc trước khi đi tiếp. Thường là trống.
- truoc_buoc(l, ten, tham_so): ngay trước khi một công cụ ghi tệp hay lệnh máy chạy, dù máy nào đang trả lời. Tên là Write, Edit, NotebookEdit, Bash, ghi_bang, ghi_van_ban.
- sau_luot(l, trang_thai): chạy ngay khi câu trả lời đã giao. Việc lâu thì tự mở việc nền.
- doi_tep(bo_nao, cu, moi): một tệp hay thư mục vừa đổi tên hoặc chuyển chỗ trên trang.
- nguoi_luu(bo_nao, nguoi, duong, truoc): một người vừa tự sửa rồi lưu một tệp chữ trên trang. `truoc` là chữ trước đó.
- vao_cua(yc, nguoi, ma_so): mật khẩu vừa đúng, trước khi cho vào. Ném Loi là không cho.
- bao_moi(bo_nao, dong): chuông vừa có dòng mới. the_moi(l, the): thẻ vừa hiện. co_loi_goi(yc, nguoi): mỗi lời gọi đã đăng nhập, phải thật nhanh.
- nhan_ngoai(ma_kin, yc, tho): hàm async, dịch vụ ngoài vừa gọi vào /su-kien/<mã kín>. Trả None là mã đó không phải của mảng này.
- KENH: một kênh khách nhắn tới, xem zero/kenh.py. khach_kem(b, cuoc), khach_thong_ke(b, tu), khach_xoa(b, khach, cuoc): góp vào hộp thư khách, xem khach.py.
- chay_nen(): hàm async sống cùng máy chủ.
Trang web của mảng nằm ở web/js/mang/<ten>.js, web/mang/<ten>.css, xem web/js/mang.js."""
import importlib
import inspect
import pkgutil
from functools import cache
from types import ModuleType


@cache
def tat_ca() -> dict[str, ModuleType]:
    return {m.name: importlib.import_module(f"{__name__}.{m.name}") for m in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name)}


def gop(ten: str) -> list[tuple[str, object]]:
    """Các mảng có khai tên này, kèm thứ nó khai."""
    return [(m, getattr(mo, ten)) for m, mo in tat_ca().items() if hasattr(mo, ten)]


@cache
def cong_cu() -> dict[str, ModuleType]:
    ra = {}
    for m, ds in gop("CONG_CU"):
        for c in ds:
            assert c.name not in ra, f"hai mảng cùng khai công cụ {c.name}"
            ra[c.name] = tat_ca()[m]
    return ra


@cache
def nhan() -> dict[str, tuple[str, str]]:
    return {f"mcp__zero__{t}": n for _, d in gop("NHAN") for t, n in d.items()}


@cache
def ghi() -> frozenset[str]:
    return frozenset(f"mcp__zero__{t}" for _, d in gop("GHI") for t in d)


@cache
def hen() -> frozenset[str]:
    return frozenset(f"mcp__zero__{t}" for _, d in gop("HEN") for t in d)


@cache
def _chi_chu() -> frozenset[str]:
    return frozenset(t for _, d in gop("CHI_CHU") for t in d)


def cong_cu_cho(la_chu: bool) -> list:
    return [c for _, ds in gop("CONG_CU") for c in ds if la_chu or c.name not in _chi_chu()]


async def goi(l, ten: str, a: dict) -> str:
    import asyncio
    from ..loi import Loi
    if ten in _chi_chu() and not l.nguoi["la_chu"]:
        raise Loi(f"Không có công cụ {ten}.")
    ham = cong_cu()[ten].goi
    return await ham(l, ten, a) if inspect.iscoroutinefunction(ham) else await asyncio.to_thread(ham, l, ten, a)


CACH_CU = {"tri_nho", "wiki", "cong_su", "ky_nang", "chu_dong", "quy_trinh", "lam_ro", "gia_moi", "tep_doi", "lo_trinh"}  # cách nhớ, học, soát cũ: lượt chạy trong thư mục trợ lý thì harness lo


def gop_luot(ten: str, l) -> list[tuple[str, object]]:
    return [(m, ham) for m, ham in gop(ten) if not (l.nha and m in CACH_CU)]


def _chu(ten: str, *vao) -> str:
    """Gộp chữ của mọi mảng. Một mảng hỏng thì ghi nhật ký rồi bỏ qua, câu hỏi vẫn được trả lời."""
    from .. import nhat_ky
    ra = []
    for m, ham in gop_luot(ten, vao[0]) if hasattr(vao[0], "nha") else gop(ten):
        try:
            ra.append(ham(*vao) or "")
        except Exception:
            nhat_ky.log.exception("Mảng %s hỏng ở %s", m, ten)
    return "".join(ra)


def loi_dan(bo_nao: str, nguoi: dict) -> str:
    return _chu("loi_dan", bo_nao, nguoi)


def kem_cau(l) -> str:
    return _chu("kem_cau", l)


def dung_luot(l) -> None:
    _chu("dung_luot", l)


async def truoc_giao(l) -> None:
    from .. import nhat_ky
    for m, ham in gop_luot("truoc_giao", l):
        try:
            await ham(l)
        except Exception:
            nhat_ky.log.exception("Mảng %s hỏng ở truoc_giao", m)


def nhac_buoc(l) -> str:
    return _chu("nhac_buoc", l)


def truoc_buoc(l, ten: str, a: dict) -> None:
    _chu("truoc_buoc", l, ten, a)


def sau_luot(l, trang_thai: str) -> None:
    _chu("sau_luot", l, trang_thai)


def bao_moi(bo_nao: str, dong: dict) -> None:
    _chu("bao_moi", bo_nao, dong)


def the_moi(l, the: dict) -> None:
    _chu("the_moi", l, the)


def vao_cua(yc, nguoi: dict, ma_so: str) -> None:
    for _, ham in gop("vao_cua"):
        ham(yc, nguoi, ma_so)


def co_loi_goi(yc, nguoi: dict) -> None:
    _chu("co_loi_goi", yc, nguoi)
