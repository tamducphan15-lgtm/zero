"""Phía Zero của việc mở và tắt: ghi lý do mỗi lần tắt cho người canh (`canh.py`) và cho lần mở sau, xin mở lại sau khi cập nhật, tắt hẳn bằng nút.
Mở cùng Windows là một lối tắt trong thư mục Startup của người dùng, không bật trình duyệt."""
import os
import signal
import time
from pathlib import Path

import pythoncom
import win32api
from win32com.shell import shell

from . import bao, canh, kho, luot, nguoi, nhat_ky

THU_NHO = 7
may = None  # máy chủ đang chạy, `__main__` đặt vào
_ma = 0
SU_KIEN = {0: "nhận phím Ctrl+C", 1: "nhận phím Ctrl+Break", 2: "cửa sổ bị đóng", 5: "Windows đăng xuất", 6: "Windows tắt máy"}


# ---------- tắt ----------
def ghi_ly_do(vi_sao: str, co_y: bool = False) -> None:
    """Ghi ngay lúc biết mình sắp tắt: vài giây nữa có thể không kịp. Lý do đầu tiên là lý do thật."""
    lan = canh.doc(kho.goc)
    if lan and not lan["chot"] and not lan["vi_sao"]:
        canh.ghi(kho.goc, lan | {"vi_sao": vi_sao, "luc": time.time(), "co_y": co_y})
        nhat_ky.ghi("", "Zero sắp tắt", vi_sao, loi=not co_y)


def _su_kien(loai: int) -> bool:
    ghi_ly_do(SU_KIEN.get(loai, f"nhận lệnh dừng số {loai}"), co_y=loai in (5, 6))
    return False  # để nơi nhận kế tiếp tắt êm


def nghe_lenh_tat() -> None:
    """Uvicorn tắt êm khi nhận tín hiệu rồi phát lại tín hiệu đó. Nhận nốt ở đây để còn kịp ghi mã thoát."""
    win32api.SetConsoleCtrlHandler(_su_kien, True)
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGBREAK):
        signal.signal(s, lambda *_: None)


def _tat(ma: int, vi_sao: str) -> None:
    global _ma
    _ma = ma
    ghi_ly_do(vi_sao, co_y=True)
    may.should_exit = True


def mo_lai() -> None:
    """Tắt êm rồi để người canh mở lại."""
    _tat(canh.MA_MO_LAI, "mở lại sau khi cập nhật")


def tat() -> None:
    """Tắt hẳn, người canh cũng nghỉ."""
    _tat(0, "Chủ bấm Tắt Zero")


def ma_thoat() -> int:
    return _ma


def bao_lan_tat() -> None:
    """Zero vừa mở: kể cho Chủ, một dòng chuông, những lần tắt ngoài ý muốn chưa kể. Tắt vì Windows đăng xuất hay tắt máy thì chỉ vào nhật ký."""
    lan = canh.doc(kho.goc)
    if not lan or lan["pid"] != os.getpid() or not lan["chua_bao"]:
        return
    chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
    vao_may = canh.luc_dang_nhap()
    ke = [x for x in lan["chua_bao"] if x["thoi"] or x["luc"] > vao_may]
    if ke and chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
        cuoi, gio = ke[-1], lambda t: time.strftime("%H:%M" if time.time() - t < 43200 else "%H:%M ngày %d/%m", time.localtime(t)).removeprefix("0")
        tu_mo = bool(os.environ.get("ZERO_TU_MO"))
        dau = "Zero đã tắt" if len(ke) == 1 else f"Zero đã tắt {len(ke)} lần, lần cuối"
        duoi = f"đã tự mở lại sau {max(1, round(time.time() - cuoi['luc']))} giây" if tu_mo else f"được mở lại lúc {gio(time.time())}"
        cau = f"{dau} lúc {gio(cuoi['luc'])} vì {cuoi['vi_sao'].rstrip('.')}, và {duoi}."
        bao.gui(nao[0]["ma"], chu_["ma"], "ket_qua", "Zero vừa tự mở lại" if tu_mo else "Lần trước Zero tắt ngoài ý muốn", cau, viec="may-nay/", ma=f"tat-{cuoi['luc']:.3f}")
        nhat_ky.ghi("", "Mở lại", cau)
    elif not ke:
        nhat_ky.ghi("", "Mở lại", "Lần trước Zero tắt theo Windows (đăng xuất, tắt máy hay khởi động lại).")
    if chu_:
        canh.ghi(kho.goc, canh.doc(kho.goc) | {"chua_bao": []})


# ---------- mở cùng Windows ----------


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
            tat = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)  # WScript.Shell làm mất dấu tiếng Việt trong đường dẫn
            tat.SetPath(str(lenh))
            tat.SetWorkingDirectory(str(lenh.parent))
            tat.SetShowCmd(THU_NHO)
            tat.SetArguments(f'--khong-mo --cong {luot.cong} --goc "{kho.goc}"')
            tat.SetDescription("Mở Zero cùng Windows")
            tat.QueryInterface(pythoncom.IID_IPersistFile).Save(str(_tep()), 0)
        finally:
            pythoncom.CoUninitialize()
    nhat_ky.ghi("", "Mở cùng Windows", "bật" if bat else "tắt")
