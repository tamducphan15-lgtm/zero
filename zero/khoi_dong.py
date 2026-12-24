"""Mở lại sau khi cập nhật, và mở cùng Windows: một lối tắt trong thư mục Startup của người dùng. Mở kiểu này thì cửa sổ thu nhỏ, không bật trình duyệt."""
import os
from pathlib import Path

import pythoncom
import win32com.client

from . import kho, luot, nhat_ky

THU_NHO = 7
MA_MO_LAI = 75  # Zero.cmd thấy mã này thì mở lại Zero
may = None  # máy chủ đang chạy, `__main__` đặt vào
_xin_mo_lai = False


def mo_lai() -> None:
    """Tắt êm rồi để `Zero.cmd` mở lại."""
    global _xin_mo_lai
    _xin_mo_lai = may.should_exit = True


def ma_thoat() -> int:
    return MA_MO_LAI if _xin_mo_lai else 0


def _tep() -> Path:
    goc = os.environ.get("ZERO_KHOI_DONG") or Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"
    return Path(goc) / "Zero.lnk"


def dang_bat() -> bool:
    return _tep().exists()


def dat(bat: bool) -> None:
    if not bat:
        _tep().unlink(missing_ok=True)
    else:
        lenh = Path(__file__).resolve().parent.parent / "Zero.cmd"
        pythoncom.CoInitialize()
        try:
            tat = win32com.client.Dispatch("WScript.Shell").CreateShortcut(str(_tep()))
            tat.TargetPath, tat.WorkingDirectory, tat.WindowStyle = str(lenh), str(lenh.parent), THU_NHO
            tat.Arguments = f'--khong-mo --cong {luot.cong} --goc "{kho.goc}"'
            tat.Description = "Mở Zero cùng Windows"
            tat.Save()
        finally:
            pythoncom.CoUninitialize()
    nhat_ky.ghi("", "Mở cùng Windows", "bật" if bat else "tắt")
