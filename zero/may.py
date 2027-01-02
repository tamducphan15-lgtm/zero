"""Chỗ duy nhất biết Zero đang chạy trên hệ máy nào. Nơi khác gọi hàm ở đây, không tự hỏi `sys.platform`.

Chỉ nạp thư viện có sẵn của Python ở đầu tệp: người canh (`canh.py`) chạy bằng Python gốc của máy cũng dùng tệp này. Thư viện ngoài thì nạp trong hàm, trừ nhóm tiến trình."""

import contextlib
import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

WIN, MAC = sys.platform == "win32", sys.platform == "darwin"
TRAN_DUONG = 259  # Windows không mở được đường dẫn dài hơn khi máy chưa bật đường dẫn dài
TEN = "Windows" if WIN else "macOS" if MAC else "Linux"
CUA_LENH = "PowerShell" if WIN else "Terminal"  # nơi người dùng gõ lệnh, để nói trong lời chỉ dẫn
AN = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # creationflags: không hiện cửa sổ đen. Hệ khác thì 0 là không gì cả
NHOM = {} if WIN else {"start_new_session": True}  # chương trình mở ra thành một nhóm riêng, để giết là giết cả cây
VENV = Path(__file__).resolve().parent.parent / ".venv" / ("Scripts" if WIN else "bin")
TEP_MO = "Zero.cmd" if WIN else "zero.sh"
CAI_CLAUDE = "irm https://claude.ai/install.ps1 | iex" if WIN else "curl -fsSL https://claude.ai/install.sh | bash"
MA = Path(__file__).resolve().parents[1]

if WIN:
    import ctypes
    from ctypes import wintypes

    with contextlib.suppress(
        ImportError
    ):  # Python gốc của máy không có pywin32, người canh cũng không cần. Nạp sẵn chứ không nạp lúc dùng: gom nhóm trễ vài chục mili giây là chương trình con đã kịp ra ngoài nhóm
        import win32api
        import win32con
        import win32job
    _k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _k32.CreateMutexW.restype = _k32.OpenProcess.restype = wintypes.HANDLE
    _k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    _k32.CloseHandle.argtypes = [wintypes.HANDLE]
    _k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, wintypes.LPDWORD]
else:
    import fcntl


# ---------- chỗ để dữ liệu ----------
HE_THONG = "he-thong"


def goc_zero() -> Path | None:
    """Thư mục Zero duy nhất trên máy: ngoài cùng là tài liệu từng trợ lý, `he-thong/ma` là phần mềm này, `he-thong/du-lieu` là sổ. Trống là cài kiểu cũ, hay chạy thẳng từ kho mã."""
    return MA.parent.parent if MA.name == "ma" and MA.parent.name == HE_THONG else None


def cho_du_lieu() -> str:
    """ZERO_GOC, rồi tệp `cho-du-lieu.txt` cạnh mã (bộ cài hay người dùng ghi), rồi chỗ quen của từng hệ máy."""
    if g := os.environ.get("ZERO_GOC"):
        return g
    return cho_du_lieu_quen()


def cho_du_lieu_quen() -> str:
    """Như `cho_du_lieu`, không kể biến môi trường: chỗ của Zero cài trên máy này, khác với Zero mở để thử."""
    with contextlib.suppress(OSError):
        if g := (MA / "cho-du-lieu.txt").read_text("utf-8-sig").strip():
            return g
    if goc_zero():  # tính từ chỗ mã đang nằm, nên kéo cả thư mục Zero đi đâu cũng đúng
        return str(MA.with_name("du-lieu"))
    nha = Path.home()
    return str(
        Path(os.environ.get("LOCALAPPDATA", nha)) / "Zero" / "du-lieu"
        if WIN
        else nha / "Library/Application Support/Zero"
        if MAC
        else Path(os.environ.get("XDG_DATA_HOME", nha / ".local/share")) / "zero"
    )


# ---------- chỗ để tài liệu người dùng ----------
def tai_lieu() -> Path:
    """Thư mục Documents của người đang dùng máy. Windows cho dời nó đi chỗ khác nên phải hỏi, không ghép từ tên."""
    if t := os.environ.get("ZERO_TAI_LIEU"):
        return Path(t)
    if WIN:
        import uuid

        ma, chu = (
            (ctypes.c_byte * 16)(*uuid.UUID("fdd39ad0-238f-46af-adb4-6c85480369c7").bytes_le),
            ctypes.c_wchar_p(),
        )  # FOLDERID_Documents
        with contextlib.suppress(OSError):
            if not ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(ma), 0, None, ctypes.byref(chu)) and chu.value:
                return Path(chu.value)
    return Path.home() / "Documents"


_DAM_MAY = {
    "OneDrive": r"onedrive( - .+)?",
    "Dropbox": r"dropbox( \(.+\))?",
    "Google Drive": r"google ?drive.*|my drive|drive của tôi",
    "iCloud": r"icloud ?drive|icloud~.+|mobile documents|com~apple~clouddocs",
}


def dam_may(p: Path) -> str:
    """Tên dịch vụ đang tự tải thư mục này lên mạng, trống là không thấy dịch vụ nào."""
    for bien in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        if (g := os.environ.get(bien)) and p.is_relative_to(g):
            return "OneDrive"
    with contextlib.suppress(OSError, ValueError, KeyError, TypeError):
        import json

        if any(
            p.is_relative_to(x["path"])
            for x in json.loads(
                ((Path(os.environ["LOCALAPPDATA"]) / "Dropbox" if WIN else Path.home() / ".dropbox") / "info.json").read_text("utf-8")
            ).values()
        ):
            return "Dropbox"
    for phan in p.parts:
        for ten, mau in _DAM_MAY.items():
            if re.fullmatch(mau, phan, re.I):
                return ten
    if (
        MAC
        and (Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/Documents").exists()
        and any(p.is_relative_to(Path.home() / x) for x in ("Documents", "Desktop"))
    ):
        return "iCloud"
    if MAC and p.is_relative_to(Path.home() / "Library/CloudStorage"):
        return "dịch vụ lưu trữ trên mạng"
    if WIN:
        nhan = ctypes.create_unicode_buffer(261)
        if (
            p.drive
            and _k32.GetVolumeInformationW(p.drive + "\\", nhan, 261, None, None, None, None, 0)
            and "google drive" in nhan.value.lower()
        ):
            return "Google Drive"
        co = next((x for x in (p, *p.parents) if x.exists()), None)
        with contextlib.suppress(
            OSError, AttributeError
        ):  # Windows tự biết thư mục nào do một dịch vụ đồng bộ quản, kể cả dịch vụ không có tên ở trên
            if co and not ctypes.WinDLL("cldapi").CfGetSyncRootInfoByPath(str(co), 0, ctypes.create_string_buffer(8192), 8192, None):
                return "dịch vụ lưu trữ trên mạng"
    return ""


def o_mang(p: Path) -> bool:
    """Ổ của một máy khác trong mạng: Windows không cho nối thư mục sang đó."""
    return WIN and (str(p).startswith("\\\\") or bool(p.drive) and _k32.GetDriveTypeW(p.drive + "\\") == 4)


def noi_thu_muc(tu: Path, den: Path) -> None:
    """`tu` thành lối vào của thư mục `den`. Trên Windows là junction: không cần quyền quản trị, sang ổ khác được."""
    if WIN:
        import _winapi

        _winapi.CreateJunction(str(den), str(tu))
    else:
        tu.symlink_to(den, target_is_directory=True)


def la_loi_noi(p: Path) -> bool:
    return p.is_junction() or p.is_symlink()


def dau_kia(p: Path) -> Path:
    return Path(os.readlink(p).removeprefix("\\\\?\\"))


def go_loi_noi(p: Path) -> None:
    """Chỉ bỏ lối vào, thư mục ở đầu kia để nguyên."""
    os.rmdir(p) if WIN else p.unlink()


def giau(p: Path, an: bool = True) -> None:
    """Đặt hay bỏ thuộc tính ẩn trong Explorer. Hệ khác thì tên bắt đầu bằng dấu chấm đã là ẩn."""
    if WIN and p.exists():
        _k32.SetFileAttributesW(str(p), 0x2 if an else 0x80)


def dang_giau(m: os.DirEntry) -> bool:
    """Explorer đang không bày tệp này ra."""
    return bool(m.stat(follow_symlinks=False).st_file_attributes & 0x2) if WIN else m.name[0] == "."


CONG = 7801


def cong() -> int:
    """Cổng của Zero này. Máy đã có một Zero khác thì bộ cài chọn cổng kế, ghi vào `cho-cong.txt` cạnh mã."""
    with contextlib.suppress(OSError, ValueError):
        return int((MA / "cho-cong.txt").read_text("utf-8-sig"))
    return CONG


def ten() -> str:
    """Tên biểu tượng của Zero này: "Zero", hay "Zero 2" khi là Zero thứ hai trên máy."""
    return "Zero" if (c := cong()) == CONG else f"Zero {c - CONG + 1}"


# ---------- chương trình ----------
def khoa_mot(goc: Path):
    """Giữ chỗ cho một thư mục dữ liệu, cả máy chỉ một nơi giữ được. Chết kiểu gì máy cũng tự nhả. Trống là đã có người giữ."""
    ten = "zero-canh-" + hashlib.sha256(os.path.normcase(goc.resolve()).encode()).hexdigest()[:24]
    if WIN:
        khoa = _k32.CreateMutexW(None, False, f"Local\\{ten}")
        if ctypes.get_last_error() == 183:  # đã có
            _k32.CloseHandle(khoa)
            return None
        return khoa
    tep = open(Path(tempfile.gettempdir()) / f"{ten}-{os.getuid()}.khoa", "w")  # noqa: SIM115, đóng tệp là nhả khoá
    try:
        fcntl.flock(tep, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        tep.close()
        return None
    return tep


def nha_khoa(khoa) -> None:
    _k32.CloseHandle(khoa) if WIN else khoa.close()


class TienTrinh:
    """Tay nắm một chương trình đang chạy, kể cả khi mình không phải nơi mở nó: đợi được, và biết mã thoát nếu máy cho biết."""

    def __init__(self, pid: int):
        self.pid, self.tay = pid, _k32.OpenProcess(0x101000, False, pid) if WIN else None

    @staticmethod
    def nam(pid: int) -> "TienTrinh | None":
        if not pid:
            return None
        if WIN:
            t = TienTrinh(pid)
            return t if t.tay else None
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return None
        except PermissionError:
            pass
        return TienTrinh(pid)

    def doi(self, giay: float | None) -> bool:
        """Đợi nó tắt. Đúng là đã tắt."""
        if WIN:
            return not _k32.WaitForSingleObject(self.tay, 0xFFFFFFFF if giay is None else int(giay * 1000))
        han = None if giay is None else time.monotonic() + giay
        while TienTrinh.nam(self.pid):
            with contextlib.suppress(ChildProcessError, OSError):  # con của mình thì phải nhận xác, không thì nó còn tên mãi
                if os.waitid(os.P_PID, self.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT):
                    return True
            if han and time.monotonic() > han:
                return False
            time.sleep(0.2)
        return True

    def ma_thoat(self) -> int | None:
        """Trống là hệ máy này không cho biết."""
        if not WIN:
            return None
        ma = wintypes.DWORD()
        _k32.GetExitCodeProcess(self.tay, ctypes.byref(ma))
        _k32.CloseHandle(self.tay)
        return ma.value


class CayTienTrinh:
    """Một chương trình cùng mọi thứ nó mở ra: giết một lần là cả cây. Trên Windows thì Zero tắt ngang cây cũng tắt."""

    def __init__(self, pid: int):
        self.pid = pid
        if WIN:
            self.nhom = win32job.CreateJobObject(None, "")
            self._dat(win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE)
            win32job.AssignProcessToJobObject(
                self.nhom, win32api.OpenProcess(win32con.PROCESS_SET_QUOTA | win32con.PROCESS_TERMINATE, False, pid)
            )

    def _dat(self, co: int) -> None:
        tin = win32job.QueryInformationJobObject(self.nhom, win32job.JobObjectExtendedLimitInformation)
        tin["BasicLimitInformation"]["LimitFlags"] = co
        win32job.SetInformationJobObject(self.nhom, win32job.JobObjectExtendedLimitInformation, tin)

    def giet(self) -> None:
        if WIN:
            return win32job.TerminateJobObject(self.nhom, 1)
        import psutil

        cac = self.con()
        with contextlib.suppress(ProcessLookupError, PermissionError):
            if os.getpgid(self.pid) == self.pid != os.getpgid(0):
                os.killpg(self.pid, signal.SIGKILL)
        for p in cac:
            with contextlib.suppress(psutil.Error):
                psutil.Process(p).kill()

    def con(self) -> list[int]:
        """Số hiệu các chương trình còn trong nhóm. Windows thì hỏi thẳng với vùng nhớ của mình: hàm cùng việc của pywin32 trả về danh sách hỏng khi nhóm đổi giữa chừng."""
        if WIN:

            class Ds(ctypes.Structure):
                _fields_ = [("gan", wintypes.DWORD), ("co", wintypes.DWORD), ("pid", ctypes.c_size_t * 1024)]

            ds = Ds()
            ctypes.windll.kernel32.QueryInformationJobObject(
                wintypes.HANDLE(int(self.nhom)), 3, ctypes.byref(ds), ctypes.sizeof(ds), None
            )  # 3: JobObjectBasicProcessIdList. Nhóm quá 1024 thì nhận 1024 cái đầu
            return list(ds.pid[: min(ds.co, len(ds.pid))])
        import psutil

        ra = []
        for p in psutil.process_iter():
            with contextlib.suppress(psutil.Error, ProcessLookupError):
                if os.getpgid(p.pid) == self.pid and p.status() != psutil.STATUS_ZOMBIE:
                    ra.append(p.pid)
        return ra

    def tha_ra(self) -> None:
        """Từ giờ cây này sống tiếp dù Zero tắt."""
        if WIN:
            self._dat(0)


def co_cua_so() -> set[int]:
    """Số hiệu các chương trình đang có cửa sổ trước mặt người dùng. Hệ máy không hỏi được thì trống."""
    if not WIN:
        return set()
    import win32gui
    import win32process

    ra = set()

    def xem_mot(w, _):
        if win32gui.IsWindowVisible(w) and win32gui.GetWindowText(w):
            ra.add(win32process.GetWindowThreadProcessId(w)[1])
        return True  # trả về sai là Windows thôi đếm

    win32gui.EnumWindows(xem_mot, None)
    return ra


def dang_bi_giu(p: Path) -> bool:
    """Chương trình khác đang mở tệp này nên không xoá, không thay được. Chỉ Windows mới có chuyện đó."""
    if not WIN:
        return False
    import pywintypes
    import win32con
    import win32file

    try:
        win32file.CreateFile(str(p), win32con.GENERIC_READ, 0, None, win32con.OPEN_EXISTING, 0, None).Close()
        return False
    except pywintypes.error:
        return True


def mo_cua_so_lenh(thu_muc: Path, bien: dict, co: tuple[int, int]):
    """Cửa sổ dòng lệnh thật: có `read`, `write`, `setwinsize`, `pid`."""
    if WIN:
        import winpty

        return winpty.PtyProcess.spawn([shutil.which("powershell"), "-NoLogo"], cwd=str(thu_muc), env=bien, dimensions=co)
    from ptyprocess import PtyProcessUnicode

    return PtyProcessUnicode.spawn(
        [os.environ.get("SHELL") or shutil.which("bash") or "/bin/sh"], cwd=str(thu_muc), env=bien, dimensions=co
    )


# ---------- nhìn ra ngoài ----------
def _chay(*lenh: str) -> str:
    try:
        return subprocess.run(lenh, capture_output=True, text=True, errors="replace", creationflags=AN, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def ai_giu_cong(cong: int) -> str:
    """Tên chương trình đang chiếm cổng, để nói cho người dùng."""
    if WIN:
        for d in _chay("netstat", "-ano", "-p", "TCP").splitlines():
            o = d.split()
            if len(o) == 5 and o[1].endswith(f":{cong}") and o[2].endswith(":0"):
                return _chay("tasklist", "/FI", f"PID eq {o[4]}", "/FO", "CSV", "/NH").split('"')[1:2][0] + f", số hiệu {o[4]}"
    elif dong := _chay("lsof", "-nP", f"-iTCP:{cong}", "-sTCP:LISTEN").splitlines()[1:]:
        ten, so = dong[0].split()[:2]
        return f"{ten}, số hiệu {so}"
    return "không rõ tên"


def mo_trinh_duyet(cong: int) -> None:
    """Nhờ hệ máy mở hộ, để trình duyệt không nằm trong cây tiến trình của Zero: tắt bên này không kéo theo bên kia."""
    lenh = "explorer.exe" if WIN else "open" if MAC else "xdg-open"
    with contextlib.suppress(OSError):  # máy chủ không màn hình thì không có gì để mở
        subprocess.Popen([lenh, f"http://127.0.0.1:{cong}"], creationflags=AN, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **NHOM)


def hien_chu(chu: str) -> None:
    """Hiện một mẩu chữ trên màn hình của máy này rồi trả về ngay."""
    if os.environ.get("ZERO_HIEN_CHU"):  # bài kiểm đọc ở tệp, không bật cửa sổ
        Path(os.environ["ZERO_HIEN_CHU"]).write_text(chu, "utf-8")
        return
    if WIN:
        import threading

        threading.Thread(
            target=lambda: ctypes.WinDLL("user32").MessageBoxW(None, chu, "Zero", 0x40 | 0x10000 | 0x40000), daemon=True
        ).start()
    elif MAC:
        subprocess.Popen(
            ["osascript", "-e", "on run a", "-e", 'display dialog (item 1 of a) with title "Zero" buttons {"OK"}', "-e", "end run", chu],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            **NHOM,
        )
    elif shutil.which("zenity"):
        subprocess.Popen(["zenity", "--info", "--no-markup", "--title=Zero", f"--text={chu}"], stderr=subprocess.DEVNULL, **NHOM)
    else:
        print(chu, file=sys.stderr, flush=True)


def bao_loi(chu: str) -> None:
    """Hộp lỗi trên màn hình. Không có màn hình thì in ra."""
    if WIN:
        ctypes.WinDLL("user32").MessageBoxW(None, chu, "Zero", 0x10 | 0x10000 | 0x40000)  # hình lỗi, lên trước, trên mọi cửa sổ
    elif MAC:
        subprocess.run(
            ["osascript", "-e", "on run a", "-e", 'display alert "Zero" message (item 1 of a) as critical', "-e", "end run", chu],
            capture_output=True,
        )
    elif shutil.which("zenity") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        subprocess.run(["zenity", "--error", "--no-markup", "--title=Zero", f"--text={chu}"], capture_output=True)
    print(chu, file=sys.stderr)


def luc_dang_nhap() -> float:
    """Lúc phiên của người dùng bắt đầu, 0 nếu không hỏi được. Zero tắt trước lúc đó là tắt theo máy, không phải chuyện phải báo."""
    if not WIN:
        if not MAC:
            with contextlib.suppress(OSError, ValueError):
                return time.time() - float(Path("/proc/uptime").read_text().split()[0])
        return 0

    class Tin(ctypes.Structure):  # WTSINFOW
        _fields_ = [
            ("trang_thai", wintypes.DWORD),
            ("phien", wintypes.DWORD),
            ("dem", wintypes.DWORD * 6),
            ("tram", wintypes.WCHAR * 32),
            ("mien", wintypes.WCHAR * 17),
            ("nguoi", wintypes.WCHAR * 21),
            ("noi", ctypes.c_int64),
            ("ngat", ctypes.c_int64),
            ("cham", ctypes.c_int64),
            ("vao", ctypes.c_int64),
            ("nay", ctypes.c_int64),
        ]

    wts, tin, co = ctypes.WinDLL("wtsapi32"), ctypes.POINTER(Tin)(), wintypes.DWORD()
    if not wts.WTSQuerySessionInformationW(None, -1, 24, ctypes.byref(tin), ctypes.byref(co)):
        return 0
    try:
        return max(0, tin.contents.vao / 1e7 - 11644473600)
    finally:
        wts.WTSFreeMemory(tin)


# ---------- mở, tắt, mở cùng máy ----------
def mo_lai_tu_dia(tham: list[str], ma: Path = MA, bien: dict | None = None) -> None:
    """Mở Zero bằng tệp mở đang nằm trên đĩa, ở `ma`: bản nào cũng tự biết cách mở mình. Bản cũ chưa có người canh thì cần cửa sổ của nó, để thu nhỏ."""
    bien, tep = (os.environ if bien is None else bien) | {"ZERO_MO_LAI": "1"}, str(ma / TEP_MO)
    if not WIN:
        subprocess.Popen(
            ["/bin/sh", tep, *tham],
            cwd=ma,
            env=bien,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return
    moi = (ma / "zero/canh.py").exists()
    subprocess.Popen(
        f'cmd /s /c "{subprocess.list2cmdline([tep, *tham])}"',
        cwd=ma,
        env=bien,
        stdin=subprocess.DEVNULL if moi else None,
        creationflags=AN if moi else subprocess.CREATE_NEW_CONSOLE,
        startupinfo=subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=0 if moi else 7),
    )


def viet_duong_ve(tep: Path, ma: Path, tu: str) -> None:
    """Tệp lệnh đưa mã về bản cũ, viết sẵn trước khi cập nhật."""
    tep.write_text(
        f'@echo off\r\ngit -C "{ma}" reset -q --hard {tu}\r\n'
        if WIN
        else f"#!/bin/sh\ngit -C '{str(ma).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}' reset -q --hard {tu}\n",
        "utf-8",
        newline="",
    )


TEP_VE = "ve-ban-cu.cmd" if WIN else "ve-ban-cu.sh"


def chay_duong_ve(tep: Path) -> None:
    subprocess.run(["cmd", "/c", str(tep)] if WIN else ["/bin/sh", str(tep)], cwd=MA, stdin=subprocess.DEVNULL, creationflags=AN)


def nghe_tat(khi_tat) -> None:
    """`khi_tat(vi sao, có phải máy tắt không)` được gọi khi hệ máy bảo Zero dừng."""
    if WIN:
        import win32api

        ten = {0: "nhận phím Ctrl+C", 1: "nhận phím Ctrl+Break", 2: "cửa sổ bị đóng", 5: "Windows đăng xuất", 6: "Windows tắt máy"}

        def su_kien(loai: int) -> bool:
            khi_tat(ten.get(loai, f"nhận lệnh dừng số {loai}"), loai in (5, 6))
            return False  # để nơi nhận kế tiếp tắt êm

        win32api.SetConsoleCtrlHandler(su_kien, True)
        for s in (signal.SIGINT, signal.SIGTERM, signal.SIGBREAK):
            signal.signal(s, lambda *_: None)
        return
    for s, vi in ((signal.SIGINT, "nhận phím Ctrl+C"), (signal.SIGTERM, "máy tắt hoặc có lệnh dừng"), (signal.SIGHUP, "cửa sổ bị đóng")):
        signal.signal(s, lambda *_, vi=vi: khi_tat(vi, vi.startswith("máy")))


def _ma_ten() -> str:
    return ten().lower().replace(" ", "")


def tep_mo_cung() -> Path:
    if thu := os.environ.get("ZERO_KHOI_DONG"):
        return Path(thu) / (f"{ten()}.lnk" if WIN else f"{_ma_ten()}.plist" if MAC else f"{_ma_ten()}.desktop")
    if WIN:
        return Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup" / f"{ten()}.lnk"
    return Path.home() / (f"Library/LaunchAgents/com.{_ma_ten()}.trolyai.plist" if MAC else f".config/autostart/{_ma_ten()}.desktop")


_DUYET = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\StartupFolder"  # nơi Task Manager ghi việc người dùng tắt một lối tắt


def _bi_tat_o_windows() -> bool:
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _DUYET) as k:
            return bool(winreg.QueryValueEx(k, f"{ten()}.lnk")[0][0] & 1)
    except (OSError, IndexError, TypeError):
        return False


def dang_mo_cung() -> bool:
    return tep_mo_cung().exists() and not (WIN and not os.environ.get("ZERO_KHOI_DONG") and _bi_tat_o_windows())


def dat_mo_cung(bat: bool, cong: int, goc: Path) -> None:
    """Mở Zero mỗi khi người dùng đăng nhập máy, chạy ngầm, không bật trình duyệt."""
    tep, tham = tep_mo_cung(), ["--khong-mo", "--cong", str(cong), "--goc", str(goc)]
    if not bat:
        return tep.unlink(missing_ok=True)
    tep.parent.mkdir(parents=True, exist_ok=True)
    if MAC:
        import plistlib

        tep.write_bytes(
            plistlib.dumps(
                {
                    "Label": f"com.{_ma_ten()}.trolyai",
                    "ProgramArguments": ["/bin/sh", str(MA / TEP_MO), *tham],
                    "RunAtLoad": True,
                    "WorkingDirectory": str(MA),
                    "EnvironmentVariables": {"PATH": os.environ.get("PATH", "")},
                }
            )
        )
    elif not WIN:
        nhay = lambda x: '"' + x.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`").replace("%", "%%") + '"'  # noqa: E731
        tep.write_text(
            "[Desktop Entry]\nType=Application\nName="
            + ten()
            + "\nExec="
            + " ".join(["/bin/sh", nhay(str(MA / TEP_MO)), *map(nhay, tham)])
            + f"\nPath={MA}\nTerminal=false\n",
            "utf-8",
        )
    else:
        loi_tat(tep, tham, 7)
        if not os.environ.get("ZERO_KHOI_DONG"):
            import winreg

            with contextlib.suppress(OSError), winreg.OpenKey(winreg.HKEY_CURRENT_USER, _DUYET, 0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, f"{ten()}.lnk")  # từng bị tắt ở Task Manager thì lần bật này phải có tác dụng


def _hinh() -> str:
    return str(MA / "web/anh/zero.ico")


@contextlib.contextmanager
def _mo_loi_tat(tep: Path | None = None) -> Iterator[tuple]:
    """(lối tắt của Windows, phần đọc và ghi tệp của nó). Không dùng WScript.Shell vì nó làm mất dấu tiếng Việt trong đường dẫn."""
    import pythoncom
    from win32com.shell import shell

    pythoncom.CoInitialize()
    try:
        t = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)
        so = t.QueryInterface(pythoncom.IID_IPersistFile)
        if tep:
            so.Load(str(tep), 2)
        yield t, so
    finally:
        pythoncom.CoUninitialize()


def loi_tat(tep: Path, tham: list[str], cua_so: int = 1) -> None:
    with _mo_loi_tat() as (t, so):
        t.SetPath(str(MA / TEP_MO))
        t.SetWorkingDirectory(str(MA))
        t.SetShowCmd(cua_so)
        t.SetArguments(subprocess.list2cmdline(tham[:-1]) + f' "{tham[-1]}"' if tham else "")
        t.SetDescription("Zero, trợ lý AI trên máy của bạn")
        if Path(_hinh()).exists():
            t.SetIconLocation(_hinh(), 0)
        so.Save(str(tep), 0)


def dich_loi_tat(tep: Path) -> str:
    """Lối tắt này mở chương trình nào."""
    from win32com.shell import shell

    with _mo_loi_tat(tep) as (t, _):
        return t.GetPath(shell.SLGP_RAWPATH)[0]


def hinh_loi_tat(tep: Path) -> str:
    with _mo_loi_tat(tep) as (t, _):
        return t.GetIconLocation()[0]


def sua_hinh_loi_tat(cac: Iterable[Path], cua_zero: Callable[[str, str], bool]) -> list[Path]:
    """Lối tắt nào của Zero (`cua_zero` xét đích và tham số) mang hình khác logo đang dùng thì đổi hình. Không tạo, không xoá cái nào."""
    from win32com.shell import shell, shellcon

    ra = []
    for tep in cac:
        with contextlib.suppress(Exception), _mo_loi_tat(tep) as (t, so):  # lối tắt hỏng hay không cho ghi thì để nguyên
            if cua_zero(t.GetPath(shell.SLGP_RAWPATH)[0], t.GetArguments()) and os.path.normcase(
                t.GetIconLocation()[0]
            ) != os.path.normcase(_hinh()):
                t.SetIconLocation(_hinh(), 0)
                so.Save(str(tep), 0)
                ra.append(tep)
    if ra:
        shell.SHChangeNotify(
            shellcon.SHCNE_ASSOCCHANGED, shellcon.SHCNF_IDLIST, None, None
        )  # Windows vẽ lại hình ngay, khỏi đợi đăng nhập lại
    return ra


def chi_tep(p: Path) -> None:
    """Mở cửa sổ thư mục của máy, chọn sẵn đúng tệp này. Thư mục thì mở chính nó."""
    if p.is_dir():
        return mo_tep(p)
    if WIN:  # không gọi `explorer /select,`: nó cắt tên ở dấu phẩy
        import pythoncom
        from win32com.shell import shell

        pythoncom.CoInitialize()
        try:
            cha, tep = shell.SHILCreateFromPath(str(p.parent), 0)[0], shell.SHILCreateFromPath(str(p), 0)[0]
            shell.SHOpenFolderAndSelectItems(cha, (tep[-1:],), 0)
        finally:
            pythoncom.CoUninitialize()
    elif MAC:
        subprocess.Popen(["open", "-R", str(p)], **NHOM)
    else:
        mo_tep(p.parent)


def ten_chuong_trinh(duoi: str) -> str:
    """Bấm đúp một tệp đuôi này thì máy mở bằng chương trình nào: "Excel", "WPS Spreadsheets". Trống là chưa có chương trình nào nhận."""
    if not WIN:
        return ""

    def hoi(gi: int) -> str:
        chu, dai = ctypes.create_unicode_buffer(520), wintypes.DWORD(520)
        return "" if ctypes.windll.shlwapi.AssocQueryStringW(0, gi, duoi, None, chu, ctypes.byref(dai)) else chu.value

    return (
        "" if Path(hoi(2)).name.lower() in ("", "openwith.exe") else hoi(4)
    )  # 2: tệp chạy, 4: tên cho người đọc. Chưa có thì Windows trả về hộp Chọn ứng dụng


def mo_tep(p: Path) -> None:
    """Mở tệp bằng chương trình quen dùng trên máy này, như bấm đúp vào nó."""
    if WIN:
        os.startfile(p)
    else:
        subprocess.Popen(["open" if MAC else "xdg-open", str(p)], **NHOM)
