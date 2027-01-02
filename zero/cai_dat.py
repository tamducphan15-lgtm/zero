"""Bước cuối của bộ cài (`cai.ps1`, `cai.sh`): chọn cổng, rồi đặt biểu tượng Zero ở chỗ người dùng quen tìm. Chạy lại thì ghi đè đúng các biểu tượng đó."""

import hashlib
import os
import plistlib
import re
import shutil
import socket
from contextlib import suppress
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


def _bieu_tuong_khac() -> Path:
    """Biểu tượng trên Mac là một ứng dụng nhỏ, trên Linux là một tệp .desktop."""
    ten, cho = he_may.ten(), os.environ.get("ZERO_BIEU_TUONG")
    return (
        Path(cho or Path.home() / "Applications") / f"{ten}.app"
        if he_may.MAC
        else Path(cho or Path.home() / ".local/share/applications") / f"{ten.lower().replace(' ', '')}.desktop"
    )


def dat_bieu_tuong() -> list[Path]:
    ten = he_may.ten()
    if he_may.WIN:
        ra = [c / f"{ten}.lnk" for c in _cho_bieu_tuong()]
        for tep in ra:
            he_may.loi_tat(tep, [], 7)
        return ra
    lenh, hinh = he_may.MA / he_may.TEP_MO, he_may.MA / "web/anh/bieu-tuong-512.png"
    if he_may.MAC:  # một ứng dụng nhỏ trong ~/Applications, để tìm được bằng Spotlight
        app = _bieu_tuong_khac() / "Contents"
        (app / "MacOS").mkdir(parents=True, exist_ok=True)
        (app / "Resources").mkdir(exist_ok=True)
        mo = app / "MacOS/zero"
        mo.write_text(f"#!/bin/sh\nexec /bin/sh '{str(lenh).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'\n", "utf-8")
        mo.chmod(0o755)
        if (icns := he_may.MA / "web/anh/zero.icns").exists():
            shutil.copy(icns, app / "Resources/zero.icns")
        (app / "Info.plist").write_bytes(
            plistlib.dumps(
                {
                    "CFBundleName": ten,
                    "CFBundleIdentifier": f"com.{ten.lower().replace(' ', '')}.trolyai",
                    "CFBundleExecutable": "zero",
                    "CFBundleIconFile": "zero",
                    "CFBundlePackageType": "APPL",
                    "LSUIElement": True,
                }
            )
        )
        return [app.parent]
    tep = _bieu_tuong_khac()
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(
        f'[Desktop Entry]\nType=Application\nName={ten}\nComment=Trợ lý AI chạy trên máy của bạn\nExec=/bin/sh "{lenh}"\nIcon={hinh}\nPath={he_may.MA}\nTerminal=false\nCategories=Office;\n',
        "utf-8",
    )
    return [tep]


def ma_ung_dung(dia_chi: str) -> str:
    """Mã Chrome và Edge đặt cho một trang đã cài thành ứng dụng, tính từ địa chỉ của nó."""
    return "".join(chr(ord("a") + int(c, 16)) for c in hashlib.sha256(hashlib.sha256(dia_chi.encode()).digest()).hexdigest()[:32])


def _cac_loi_tat() -> list[Path]:
    """Mọi lối tắt ở màn hình, menu Start, thanh tác vụ của người này."""
    cho = (
        [Path(thu)]
        if (thu := os.environ.get("ZERO_BIEU_TUONG"))
        else [_cho_bieu_tuong()[1], Path(os.environ["APPDATA"]) / "Microsoft/Internet Explorer/Quick Launch/User Pinned"]
    )
    return list(dict.fromkeys([*_cho_bieu_tuong()[0].glob("*.lnk"), *(t for c in cho for t in c.rglob("*.lnk"))]))


def bieu_tuong(ma: Path) -> list[Path]:
    """Những biểu tượng đang mở đúng Zero có phần mềm ở `ma`."""
    if not he_may.WIN:
        return [p for p in [_bieu_tuong_khac()] if p.exists()]
    ra = []
    for t in _cac_loi_tat():
        with suppress(Exception):  # lối tắt hỏng của chương trình khác
            if os.path.normcase(he_may.dich_loi_tat(t)) == os.path.normcase(ma / he_may.TEP_MO):
                ra.append(t)
    return ra


def sua_logo(cong: int) -> list[Path]:
    """Mỗi lần mở Zero: lối tắt có từ bản cũ, và lối tắt Chrome hay Edge tạo khi người dùng cài trang Zero thành ứng dụng, đều mang logo đang dùng. Chrome tự nó giữ hình của ngày cài cho tới khi người dùng bấm nhận bản cập nhật của ứng dụng."""
    if not he_may.WIN:
        return []
    lenh, ma = os.path.normcase(he_may.MA / he_may.TEP_MO), {ma_ung_dung(f"http://{h}:{cong}/") for h in ("127.0.0.1", "localhost")}
    return he_may.sua_hinh_loi_tat(
        _cac_loi_tat(),
        lambda dich, tham: os.path.normcase(dich) == lenh or bool((m := re.search(r"--app-id=([a-p]{32})", tham)) and m[1] in ma),
    )


if __name__ == "__main__":
    from . import goc_zero, kho

    chon_cong()
    dat_bieu_tuong()
    if not (kho.dat_goc(he_may.cho_du_lieu()) / "he_thong.db").exists():
        goc_zero.dung_claude_rieng()
