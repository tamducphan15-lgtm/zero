"""Bước cuối của bộ cài (`cai.ps1`, `cai.sh`): đặt biểu tượng Zero ở chỗ người dùng quen tìm. Chạy lại thì ghi đè đúng các biểu tượng đó."""
import os
import plistlib
import shutil
from pathlib import Path

from . import may as he_may


def dat_bieu_tuong() -> list[Path]:
    if he_may.WIN:
        from win32com.shell import shell, shellcon
        cho = [Path(shell.SHGetFolderPath(0, m, None, 0)) for m in (shellcon.CSIDL_DESKTOPDIRECTORY, shellcon.CSIDL_PROGRAMS)] if not (thu := os.environ.get("ZERO_BIEU_TUONG")) else [Path(thu)]
        ra = [c / "Zero.lnk" for c in cho]
        for tep in ra:
            he_may.loi_tat(tep, [], 7)
        return ra
    lenh, hinh = he_may.MA / he_may.TEP_MO, he_may.MA / "web/anh/bieu-tuong-512.png"
    if he_may.MAC:  # một ứng dụng nhỏ trong ~/Applications, để tìm được bằng Spotlight
        app = Path(os.environ.get("ZERO_BIEU_TUONG", Path.home() / "Applications")) / "Zero.app/Contents"
        (app / "MacOS").mkdir(parents=True, exist_ok=True)
        (app / "Resources").mkdir(exist_ok=True)
        mo = app / "MacOS/zero"
        mo.write_text(f"#!/bin/sh\nexec /bin/sh '{str(lenh).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'\n", "utf-8")
        mo.chmod(0o755)
        if (icns := he_may.MA / "web/anh/zero.icns").exists():
            shutil.copy(icns, app / "Resources/zero.icns")
        (app / "Info.plist").write_bytes(plistlib.dumps({"CFBundleName": "Zero", "CFBundleIdentifier": "com.zero.trolyai", "CFBundleExecutable": "zero", "CFBundleIconFile": "zero", "CFBundlePackageType": "APPL", "LSUIElement": True}))
        return [app.parent]
    tep = Path(os.environ.get("ZERO_BIEU_TUONG", Path.home() / ".local/share/applications")) / "zero.desktop"
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(f'[Desktop Entry]\nType=Application\nName=Zero\nComment=Trợ lý AI chạy trên máy của bạn\nExec=/bin/sh "{lenh}"\nIcon={hinh}\nPath={he_may.MA}\nTerminal=false\nCategories=Office;\n', "utf-8")
    return [tep]


if __name__ == "__main__":
    dat_bieu_tuong()
