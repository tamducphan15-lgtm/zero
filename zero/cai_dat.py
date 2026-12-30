"""Bước cuối của bộ cài (`cai.ps1`, `cai.sh`): chọn cổng, rồi đặt biểu tượng Zero ở chỗ người dùng quen tìm. Chạy lại thì ghi đè đúng các biểu tượng đó."""
import os
import plistlib
import shutil
import socket
from pathlib import Path

from . import may as he_may


def _cho_bieu_tuong() -> list[Path]:
    if thu := os.environ.get("ZERO_BIEU_TUONG"):
        return [Path(thu)]
    from win32com.shell import shell, shellcon
    return [Path(shell.SHGetFolderPath(0, m, None, 0)) for m in (shellcon.CSIDL_DESKTOPDIRECTORY, shellcon.CSIDL_PROGRAMS)]


def _cua_zero_khac(tep: Path) -> bool:
    return tep.exists() and Path(he_may.dich_loi_tat(tep)) != he_may.MA / he_may.TEP_MO


def chon_cong() -> int:
    """Máy đã có một Zero khác thì đứng ở cổng kế, để hai bên cùng chạy được. Zero kia có thể đang tắt, nên trên Windows xem cả biểu tượng của nó. Đã chọn rồi thì giữ."""
    tep = he_may.MA / "cho-cong.txt"
    if tep.exists():
        return he_may.cong()
    for c in range(he_may.CONG, he_may.CONG + 50):
        ten = "Zero" if c == he_may.CONG else f"Zero {c - he_may.CONG + 1}"
        with socket.socket() as s:
            s.settimeout(1)
            ban = not s.connect_ex(("127.0.0.1", c))
        if not ban and not (he_may.WIN and any(_cua_zero_khac(o / f"{ten}.lnk") for o in _cho_bieu_tuong())):
            break
    if c != he_may.CONG:
        tep.write_text(str(c), "utf-8")
    return c


def dat_bieu_tuong() -> list[Path]:
    ten = he_may.ten()
    if he_may.WIN:
        ra = [c / f"{ten}.lnk" for c in _cho_bieu_tuong()]
        for tep in ra:
            he_may.loi_tat(tep, [], 7)
        return ra
    lenh, hinh = he_may.MA / he_may.TEP_MO, he_may.MA / "web/anh/bieu-tuong-512.png"
    if he_may.MAC:  # một ứng dụng nhỏ trong ~/Applications, để tìm được bằng Spotlight
        app = Path(os.environ.get("ZERO_BIEU_TUONG", Path.home() / "Applications")) / f"{ten}.app/Contents"
        (app / "MacOS").mkdir(parents=True, exist_ok=True)
        (app / "Resources").mkdir(exist_ok=True)
        mo = app / "MacOS/zero"
        mo.write_text(f"#!/bin/sh\nexec /bin/sh '{str(lenh).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'\n", "utf-8")
        mo.chmod(0o755)
        if (icns := he_may.MA / "web/anh/zero.icns").exists():
            shutil.copy(icns, app / "Resources/zero.icns")
        (app / "Info.plist").write_bytes(plistlib.dumps({"CFBundleName": ten, "CFBundleIdentifier": f"com.{ten.lower().replace(' ', '')}.trolyai", "CFBundleExecutable": "zero", "CFBundleIconFile": "zero", "CFBundlePackageType": "APPL", "LSUIElement": True}))
        return [app.parent]
    tep = Path(os.environ.get("ZERO_BIEU_TUONG", Path.home() / ".local/share/applications")) / f"{ten.lower().replace(' ', '')}.desktop"
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(f'[Desktop Entry]\nType=Application\nName={ten}\nComment=Trợ lý AI chạy trên máy của bạn\nExec=/bin/sh "{lenh}"\nIcon={hinh}\nPath={he_may.MA}\nTerminal=false\nCategories=Office;\n', "utf-8")
    return [tep]


if __name__ == "__main__":
    chon_cong()
    dat_bieu_tuong()
