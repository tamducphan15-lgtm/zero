"""Đọc quyền tệp và chỉ ra ai có quyền ngoài tài khoản chạy lõi, SYSTEM và nhóm quản trị (phiếu 1.6 mục 3 điểm 6).

Chỉ ĐỌC quyền, không bao giờ đổi quyền. Windows: đọc chủ và danh sách quyền của tệp bằng hàm của hệ điều hành
(advapi32) qua `ctypes`. Linux: đọc chủ và ba nhóm bit quyền của tệp. `nguoi_la`, `chu_la` là hàm thuần.

Bản sửa 5 (mục NÊN SỬA 10 của báo cáo kiểm an toàn): xét cả CHỦ của tệp, vì chủ tệp luôn tự cấp lại quyền được; và
mỗi lần mở kho xét thêm thư mục chìa, thư mục `thung_rac`, `cau_hinh.json` cùng các bản của nó, và tệp `-wal`,
`-shm`, các bản `.truoc-*` nằm cạnh kho khoá và cạnh mỗi tệp kho đang mở.
"""

import functools
import os
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

from loi.kho.loi import QuyenTepLa

SYSTEM = "S-1-5-18"
NHOM_QUAN_TRI = "S-1-5-32-544"
# "Người tạo" chỉ là dòng mẫu cho tệp con: nó thành chính người tạo tệp, mà ai tạo được tệp con thì đã bị xét rồi.
NGUOI_TAO = "S-1-3-0"
QUYEN_CUA_CHU = "S-1-3-4"
TEN_QUEN = {"S-1-1-0": "Everyone", "S-1-5-32-545": "Users", "S-1-5-11": "Authenticated Users",
            "S-1-5-32-546": "Guests", "S-1-5-7": "Anonymous", "khac": "mọi người khác trên máy"}
_DUOC = frozenset({SYSTEM, NHOM_QUAN_TRI, NGUOI_TAO})
_DONG_CHO, _DONG_CAM = (0, 9), (1, 10)


@dataclass(frozen=True)
class Quyen:
    """Một dòng quyền của tệp. `ai`: mã tài khoản hay nhóm (Windows), `uid:N`, `gid:N`, `khac` (Linux)."""

    ai: str
    cho: bool  # sai là dòng cấm
    mat_na: int  # 0 là không cho quyền gì


def nguoi_la(cac_quyen, toi: str) -> tuple[Quyen, ...]:
    """Những dòng cho quyền cho ai đó ngoài `toi` (tài khoản chạy lõi), SYSTEM và nhóm quản trị. Rỗng là sạch."""
    return tuple(q for q in cac_quyen if q.cho and q.mat_na and q.ai != toi and q.ai not in _DUOC)


def chu_la(chu, toi: str) -> bool:
    """Đúng khi chủ của tệp không phải `toi` (tài khoản chạy lõi), SYSTEM hay nhóm quản trị. Không đọc ra được chủ
    cũng là lạ."""
    return chu != toi and chu not in (SYSTEM, NHOM_QUAN_TRI)


@functools.cache
def _win():
    import ctypes
    from ctypes import wintypes

    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    con_tro = ctypes.POINTER(ctypes.c_void_p)
    adv.GetNamedSecurityInfoW.argtypes = [wintypes.LPCWSTR, ctypes.c_int, wintypes.DWORD] + [con_tro] * 5
    adv.GetNamedSecurityInfoW.restype = wintypes.DWORD
    adv.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, con_tro]
    adv.ConvertSidToStringSidW.restype = wintypes.BOOL
    adv.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
    adv.OpenProcessToken.restype = wintypes.BOOL
    adv.GetTokenInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
                                        ctypes.POINTER(wintypes.DWORD)]
    adv.GetTokenInformation.restype = wintypes.BOOL
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    k32.LocalFree.argtypes = [ctypes.c_void_p]
    k32.LocalFree.restype = ctypes.c_void_p
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    return ctypes, wintypes, adv, k32


def _ma_tai_khoan(ctypes, adv, k32, dia_chi: int) -> str:
    ra = ctypes.c_void_p()
    if not adv.ConvertSidToStringSidW(dia_chi, ctypes.byref(ra)):
        raise OSError(ctypes.get_last_error(), "không đổi được mã tài khoản ra chữ")
    try:
        return ctypes.wstring_at(ra.value)
    finally:
        k32.LocalFree(ra)


def _tai_khoan_win() -> str:
    ctypes, wintypes, adv, k32 = _win()
    the = wintypes.HANDLE()
    if not adv.OpenProcessToken(k32.GetCurrentProcess(), 0x0008, ctypes.byref(the)):
        raise OSError(ctypes.get_last_error(), "không đọc được tài khoản đang chạy")
    try:
        can = wintypes.DWORD()
        adv.GetTokenInformation(the, 1, None, 0, ctypes.byref(can))
        vung = ctypes.create_string_buffer(can.value)
        if not adv.GetTokenInformation(the, 1, vung, can.value, ctypes.byref(can)):
            raise OSError(ctypes.get_last_error(), "không đọc được tài khoản đang chạy")
        return _ma_tai_khoan(ctypes, adv, k32, ctypes.cast(vung, ctypes.POINTER(ctypes.c_void_p))[0])
    finally:
        k32.CloseHandle(the)


def _doc_win(duong: Path) -> tuple[str, tuple[Quyen, ...]]:
    ctypes, _, adv, k32 = _win()
    chu, ds_quyen, mo_ta = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
    # 1: đối tượng là tệp; 0x5: lấy chủ và danh sách quyền
    ma_loi = adv.GetNamedSecurityInfoW(str(duong), 1, 0x5, ctypes.byref(chu), None, ctypes.byref(ds_quyen), None,
                                       ctypes.byref(mo_ta))
    if ma_loi:
        raise OSError(ma_loi, f"không đọc được quyền của {duong}")
    try:
        ma_chu = _ma_tai_khoan(ctypes, adv, k32, chu.value) if chu.value else "khong_ro:chu"
        if not ds_quyen.value:  # không có danh sách quyền nghĩa là ai cũng có mọi quyền
            return ma_chu, (Quyen("S-1-1-0", True, 0x1F01FF),)
        so_dong = struct.unpack("<BBHHH", ctypes.string_at(ds_quyen.value, 8))[3]
        vi_tri, ra = ds_quyen.value + 8, []
        for _ in range(so_dong):
            loai, _co, dai = struct.unpack("<BBH", ctypes.string_at(vi_tri, 4))
            if loai in _DONG_CHO + _DONG_CAM:
                mat_na = struct.unpack("<I", ctypes.string_at(vi_tri + 4, 4))[0]
                ai = _ma_tai_khoan(ctypes, adv, k32, vi_tri + 8)
                ra.append(Quyen(ma_chu if ai == QUYEN_CUA_CHU else ai, loai in _DONG_CHO, mat_na))
            else:  # kiểu dòng không biết: coi là cho người lạ
                ra.append(Quyen(f"khong_ro:{loai}", True, 0xFFFFFFFF))
            vi_tri += dai
        return ma_chu, tuple(ra)
    finally:
        k32.LocalFree(mo_ta)


def _doc_posix(duong: Path) -> tuple[str, tuple[Quyen, ...]]:
    tt = os.stat(duong)
    che_do = tt.st_mode
    return f"uid:{tt.st_uid}", (Quyen(f"uid:{tt.st_uid}", True, (che_do >> 6) & 7),
                                Quyen(f"gid:{tt.st_gid}", True, (che_do >> 3) & 7), Quyen("khac", True, che_do & 7))


def tai_khoan_chay_loi() -> str:
    """Tài khoản đang chạy tiến trình này: mã tài khoản trên Windows, `uid:N` trên Linux."""
    return _tai_khoan_win() if sys.platform == "win32" else f"uid:{os.geteuid()}"


def doc_chu_va_quyen(duong: Path) -> tuple[str, tuple[Quyen, ...]]:
    """Chủ và danh sách quyền của một tệp hay thư mục, đọc trong một lần. Dòng "quyền của chủ" đã đổi ra đúng chủ
    của tệp. Chủ: mã tài khoản hay nhóm (Windows), `uid:N` (Linux), `khong_ro:chu` khi tệp không có chủ đọc được."""
    return _doc_win(duong) if sys.platform == "win32" else _doc_posix(duong)


def doc_quyen(duong: Path) -> tuple[Quyen, ...]:
    """Danh sách quyền của một tệp hay thư mục."""
    return doc_chu_va_quyen(duong)[1]


def doc_chu(duong: Path) -> str:
    """Chủ của một tệp hay thư mục."""
    return doc_chu_va_quyen(duong)[0]


def _di_kem(tep: Path) -> list[Path]:
    """Tệp nằm cạnh một tệp kho và mang nội dung của nó: `-wal`, `-shm`, các bản `.truoc-*` (bản sao trước khi đổi
    khuôn, bản giữ lại lúc khôi phục)."""
    kem = [tep.with_name(tep.name + "-wal"), tep.with_name(tep.name + "-shm")]
    try:
        kem.extend(sorted(p for p in tep.parent.iterdir() if p.name.startswith(tep.name + ".truoc-")))
    except OSError:
        pass
    return kem


def _phai_xet(noi, them) -> list[Path]:
    """Mọi đường phải xét ở một lần mở: thư mục dữ liệu, kho khoá, tệp chìa và thư mục chìa, `khoa_tai_may`, thư mục
    thùng rác, `cau_hinh.json` cùng các bản của nó, các đường `them`; kho khoá và tệp nào trong `them` thì kèm tệp đi
    kèm của nó."""
    ra = [noi.goc, noi.khoa, *_di_kem(noi.khoa), noi.thu_muc_chia, noi.chia, noi.khoa_tai_may, noi.thung_rac]
    try:
        ra.extend(sorted(p for p in noi.goc.iterdir() if p.name.startswith(noi.cau_hinh.name)))
    except OSError:
        pass
    for tep in them:
        ra.append(tep)
        if tep != noi.khoa and tep.is_file():
            ra.extend(_di_kem(tep))
    return ra


def soat_noi(noi, them=()) -> tuple[str, ...]:
    """Đọc chủ và quyền của mọi đường phải xét (xem `_phai_xet`). Trả lời báo, mỗi lời nói rõ tệp nào đang cho ai
    hay do ai làm chủ; rỗng là sạch. Đọc không được quyền cũng là một lời báo."""
    toi, loi, da_xet = tai_khoan_chay_loi(), [], set()
    for tep in _phai_xet(noi, them):
        if tep is None or tep in da_xet or not tep.exists():
            continue
        da_xet.add(tep)
        try:
            chu, cac_quyen = doc_chu_va_quyen(tep)
        except FileNotFoundError:  # tệp -wal, -shm vừa được SQLite dọn giữa lúc soát: không còn gì để xét
            continue
        except OSError as e:
            loi.append(f"{tep}: không đọc được quyền tệp ({e})")
            continue
        if chu_la(chu, toi):
            loi.append(f"{tep}: chủ của tệp là {chu}, không phải tài khoản chạy lõi, SYSTEM hay nhóm quản trị")
        for q in nguoi_la(cac_quyen, toi):
            ten = TEN_QUEN.get(q.ai)
            loi.append(f"{tep}: quyền tệp đang cho thêm {q.ai}" + (f" ({ten})" if ten else ""))
    return tuple(loi)


def can_sach(noi, them=()) -> None:
    """Có ai ngoài tài khoản chạy lõi, SYSTEM và nhóm quản trị thì không mở: ném `QuyenTepLa` kèm lời báo anh."""
    loi = soat_noi(noi, them)
    if loi:
        raise QuyenTepLa(loi + ("Lõi không mở kho cho tới khi quyền tệp chỉ còn tài khoản chạy lõi, SYSTEM, "
                                "nhóm quản trị.",))
