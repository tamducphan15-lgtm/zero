"""Vùng cách ly để chạy Python do model viết, dựng bằng AppContainer có sẵn của Windows. Không cần quyền quản trị.

Trong vùng: đọc được tài liệu của đúng một người và bộ Python riêng, ghi được vào một chỗ nháp, không đọc được tệp nào khác của người dùng, không có mạng, không thấy màn hình hay cửa sổ nào. Đã thử 29/12/2026, có đối chứng ngoài vùng: TCP, UDP, hỏi tên miền đều không ra được.
Còn hở: đọc được registry của người dùng (tên tệp vừa mở, biến môi trường). Không có mạng nên thứ đó chỉ tới model. Hạng chặt hơn của Windows (LPAC) đã thử, Python không chạy nếu không cho đọc registry.
Vùng cách ly của Codex trên Windows thì không đủ: nó chỉ đặt biến proxy, mở kết nối thẳng vẫn được. Mac và Linux chưa có, nên ở đó không có công cụ chạy mã."""

import ctypes as C
import hashlib
import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from contextlib import suppress
from functools import cache
from pathlib import Path

from . import kho, may
from .loi import Loi

MOI_UNG_DUNG = "S-1-15-2-1"  # mọi vùng cách ly trên máy: chỉ dùng cho bộ Python, thứ ai đọc cũng được
BIEN = {
    "SYSTEMROOT",
    "WINDIR",
    "SYSTEMDRIVE",
    "COMSPEC",
    "PATHEXT",
    "LOCALAPPDATA",
    "USERPROFILE",
    "NUMBER_OF_PROCESSORS",
    "PROCESSOR_ARCHITECTURE",
}  # thiếu LOCALAPPDATA thì Windows không mở vùng cách ly
RAM, DIA = 2 * 2**30, 2**30  # một lần chạy được dùng nhiều nhất chừng này
_khoa = threading.Lock()


def _thu_vien() -> Path:
    return kho.goc / "thu-vien"


def co() -> bool:
    """Máy này chạy được mã cách ly chưa: Windows, và bộ Python riêng đã dựng xong."""
    return may.WIN and (_thu_vien() / "san-sang").is_file()


def _cho(p: Path, ai: str, quyen: str) -> None:
    if subprocess.run(
        ["icacls", str(p), "/grant", f"*{ai}:(OI)(CI){quyen}"], capture_output=True, creationflags=may.AN
    ).returncode:  # ổ USB định dạng FAT không có quyền trên tệp
        raise Loi(
            f"Ổ {p.drive} không chạy được mã trong vùng cách ly.",
            "Làm bằng các công cụ tệp khác. Muốn dùng thì để tài liệu ở ổ trong máy.",
            409,
        )


def ten_vung(viec: Path) -> str:
    """Mỗi người một vùng: người này không đọc được tài liệu của người kia."""
    return "Zero." + hashlib.sha256(str(viec).lower().encode()).hexdigest()[:32]


def bo(viec: Path) -> None:
    """Gỡ vùng của một thư mục khỏi Windows."""
    if may.WIN:
        _userenv.DeleteAppContainerProfile(ten_vung(viec))


def dung_python() -> None:
    """Chép Python đang chạy Zero vào cạnh thư viện. Dùng bản chép để khỏi đổi quyền của Python người dùng tự cài."""
    if not may.WIN or co():
        return
    den = _thu_vien() / "python"
    with _khoa:
        shutil.rmtree(den, ignore_errors=True)
        shutil.copytree(
            sys.base_prefix,
            den,
            ignore=shutil.ignore_patterns("test", "__pycache__", "site-packages", "Doc", "tcl", "idlelib", "include", "libs", "Scripts"),
        )
        (den / "Lib" / "sitecustomize.py").write_text(
            "import builtins, os, pathlib\nbuiltins.VIEC = pathlib.Path(os.environ['VIEC'])\n", "utf-8"
        )
        _cho(_thu_vien(), MOI_UNG_DUNG, "RX")
        (_thu_vien() / "san-sang").touch()


def chay(viec: Path, nhap: Path, ma: str, cho: float, dung: Callable[[], bool]) -> tuple[str, int]:
    """Chạy một đoạn Python: `viec` chỉ đọc, `nhap` là thư mục đứng và là chỗ duy nhất ghi được. Trả về (chữ in ra, mã thoát). `dung()`: người vừa bấm Dừng."""
    sid, chu_sid = _sid(ten_vung(viec))
    _cho(viec, chu_sid, "RX")
    subprocess.run(
        ["icacls", str(viec / "*"), "/grant", f"*{chu_sid}:RX", "/T", "/C", "/Q"], capture_output=True, creationflags=may.AN
    )  # tệp dời từ nơi khác vào thì giữ quyền cũ, không tự nhận quyền của thư mục
    _cho(nhap, chu_sid, "M")
    thu_vien = _thu_vien()
    bien = {k: v for k, v in os.environ.items() if k.upper() in BIEN} | {
        "PATH": str(Path(os.environ["SYSTEMROOT"]) / "System32"),
        "VIEC": str(viec),
        "PYTHONPATH": str(thu_vien / "Lib" / "site-packages"),
        "MPLBACKEND": "Agg",
        **dict.fromkeys(("TEMP", "TMP", "MPLCONFIGDIR"), str(nhap / ".tam")),
    }
    (nhap / ".tam").mkdir()
    vao, ra = nhap.with_name(nhap.name + ".vao"), nhap.with_name(nhap.name + ".ra")
    vao.write_text(ma, "utf-8")
    try:
        with open(vao, "rb") as v, open(ra, "wb+") as r:
            thoat = _mo(
                [str(thu_vien / "python" / "python.exe"), "-X", "utf8", "-B", "-"], sid, nhap, bien, v, r, time.monotonic() + cho, dung
            )
            r.seek(0)
            return r.read(4_000_000).decode("utf-8", "replace").strip(), thoat
    finally:
        for p in (vao, ra):
            with suppress(OSError):
                p.unlink()


if may.WIN:
    import ctypes.wintypes as W
    import msvcrt

    import win32job

    _userenv, _advapi, _k32, _u32 = (
        C.WinDLL("userenv"),
        C.WinDLL("advapi32", use_last_error=True),
        C.WinDLL("kernel32", use_last_error=True),
        C.WinDLL("user32", use_last_error=True),
    )
    _u32.CreateDesktopW.restype = W.HANDLE
    DA_CO = 0x800700B7

    class _Vung(C.Structure):
        _fields_ = [("sid", C.c_void_p), ("quyen", C.c_void_p), ("so", W.DWORD), ("_", W.DWORD)]

    class _Mo(C.Structure):
        _fields_ = [
            ("cb", W.DWORD),
            ("a", W.LPWSTR),
            ("b", W.LPWSTR),
            ("c", W.LPWSTR),
            ("d", W.DWORD * 7),
            ("co", W.DWORD),
            ("e", W.WORD),
            ("f", W.WORD),
            ("g", C.c_void_p),
            ("vao", W.HANDLE),
            ("ra", W.HANDLE),
            ("loi", W.HANDLE),
            ("them", C.c_void_p),
        ]

    class _Trinh(C.Structure):
        _fields_ = [("p", W.HANDLE), ("t", W.HANDLE), ("pid", W.DWORD), ("tid", W.DWORD)]

    _k32.UpdateProcThreadAttribute.argtypes = [C.c_void_p, W.DWORD, C.c_size_t, C.c_void_p, C.c_size_t, C.c_void_p, C.c_void_p]

    def _sid(ten: str) -> tuple[C.c_void_p, str]:
        p, chu = C.c_void_p(), W.LPWSTR()
        hr = _userenv.CreateAppContainerProfile(ten, ten, ten, None, 0, C.byref(p)) & 0xFFFFFFFF
        if hr == DA_CO:
            hr = _userenv.DeriveAppContainerSidFromAppContainerName(ten, C.byref(p)) & 0xFFFFFFFF
        if hr or not _advapi.ConvertSidToStringSidW(p, C.byref(chu)):
            raise Loi("Máy này không mở được vùng cách ly nên chưa chạy được mã.", "Làm bằng các công cụ tệp khác.", 503)
        return p, chu.value

    class _BaoVe(C.Structure):
        _fields_ = [("cb", W.DWORD), ("mo_ta", C.c_void_p), ("_", W.BOOL)]

    @cache
    def _man_hinh() -> str:
        """Một màn hình nền trống, giữ tới lúc Zero tắt. Mã đứng ở màn hình của người dùng thì chụp được nó và đọc được tên các cửa sổ."""
        mo_ta = C.c_void_p()
        _advapi.ConvertStringSecurityDescriptorToSecurityDescriptorW("D:(A;;GA;;;WD)(A;;GA;;;AC)S:(ML;;NW;;;LW)", 1, C.byref(mo_ta), None)
        ten = f"ZeroCachLy{os.getpid()}"
        if not _u32.CreateDesktopW(ten, None, None, 0, 0x10000000, C.byref(_BaoVe(C.sizeof(_BaoVe), mo_ta, False))):
            raise Loi("Máy này không mở được vùng cách ly nên chưa chạy được mã.", "Làm bằng các công cụ tệp khác.", 503)
        return "WinSta0\\" + ten

    def _nang(p: Path) -> int:
        return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())

    def _mo(lenh: list[str], sid, cwd: Path, bien: dict, vao, ra, han: float, dung: Callable[[], bool]) -> int:
        co_, vung, tay = (
            C.c_size_t(),
            _Vung(sid, None, 0, 0),
            (W.HANDLE * 2)(msvcrt.get_osfhandle(vao.fileno()), msvcrt.get_osfhandle(ra.fileno())),
        )
        _k32.InitializeProcThreadAttributeList(None, 2, 0, C.byref(co_))
        ds = C.create_string_buffer(co_.value)
        _k32.InitializeProcThreadAttributeList(ds, 2, 0, C.byref(co_))
        for h in tay:
            _k32.SetHandleInformation(W.HANDLE(h), 1, 1)
        for loai, vat in ((0x20009, vung), (0x20002, tay)):  # vùng cách ly; chỉ hai tay cầm này được mang vào
            if not _k32.UpdateProcThreadAttribute(ds, 0, loai, C.byref(vat), C.sizeof(vat), None, None):
                raise C.WinError(C.get_last_error())
        mo, trinh = _Mo(cb=C.sizeof(_Mo), b=_man_hinh(), co=0x100, vao=tay[0], ra=tay[1], loi=tay[1], them=C.cast(ds, C.c_void_p)), _Trinh()
        khoi_bien = "".join(f"{k}={v}\0" for k, v in sorted(bien.items(), key=lambda x: x[0].upper())) + "\0"
        # mở ở trạng thái đứng yên, buộc vào nhóm rồi mới cho chạy: con cháu của nó không lọt ra ngoài nhóm
        if not _k32.CreateProcessW(
            None,
            C.create_unicode_buffer(subprocess.list2cmdline(lenh)),
            None,
            None,
            True,
            0x80000 | 0x400 | 0x08000000 | 0x4,
            C.create_unicode_buffer(khoi_bien),
            str(cwd),
            C.byref(mo),
            C.byref(trinh),
        ):
            raise C.WinError(C.get_last_error())
        cay = None
        try:
            cay = may.CayTienTrinh(trinh.pid)
            tran = win32job.QueryInformationJobObject(cay.nhom, win32job.JobObjectExtendedLimitInformation)
            tran["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_JOB_MEMORY
            tran["JobMemoryLimit"] = RAM
            win32job.SetInformationJobObject(cay.nhom, win32job.JobObjectExtendedLimitInformation, tran)
            _k32.ResumeThread(trinh.t)
            xem_dia = time.monotonic() + 1
            while _k32.WaitForSingleObject(trinh.p, 50):
                if dung():
                    raise Loi("Người dùng đã bấm Dừng.")
                if time.monotonic() > xem_dia:
                    xem_dia = time.monotonic() + 1
                    if _nang(cwd) > DIA:
                        raise Loi("Đoạn mã ghi ra quá nhiều nên đã dừng.", "Chia nhỏ việc ra.")
                if time.monotonic() > han:
                    raise Loi("Đoạn mã chạy quá lâu nên đã dừng.", "Chia nhỏ việc ra.")
            thoat = W.DWORD()
            _k32.GetExitCodeProcess(trinh.p, C.byref(thoat))
            return C.c_int32(thoat.value).value
        finally:
            cay.giet() if cay else _k32.TerminateProcess(trinh.p, 1)  # kể cả tiến trình con còn chạy ngầm
            _k32.WaitForSingleObject(trinh.p, 3000)
            _k32.CloseHandle(trinh.p)
            _k32.CloseHandle(trinh.t)
