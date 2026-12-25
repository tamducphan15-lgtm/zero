"""Người canh: tiến trình chạy ẩn mở Zero, và mở lại khi Zero tắt mà không ai xin. `Zero.cmd` gọi `python -m zero.canh`, lệnh đó thả người canh ra rồi thoát ngay nên không cửa sổ nào ở lại.

Chỉ dùng thư viện có sẵn của Python và chạy bằng Python gốc của máy, không bằng `.venv`: cập nhật thay mã và thư viện ngay trong lúc người canh đang chạy. Đổi bản thì người canh cũng nghỉ và nhờ `Zero.cmd` trên đĩa mở người canh mới, nên chính tệp này đổi cũng không sao.

`lan_chay.json` ở thư mục dữ liệu kể lần chạy này: {mo, pid, cong, luc, vi_sao, co_y, chot, chua_bao}. Zero ghi `luc`, `vi_sao`, `co_y` lúc biết mình sắp tắt. Người canh chốt khi Zero đã tắt hẳn. `chua_bao` là các lần tắt ngoài ý muốn chưa báo cho Chủ."""
import argparse
import ctypes
import hashlib
import http.client
import json
import os
import socket
import subprocess
import sys
import time
import traceback
from ctypes import wintypes
from pathlib import Path

GOC_MA = Path(__file__).resolve().parents[1]
MA_MO_LAI = 75
CHO = (1, 2, 5, 10, 20)  # giây nghỉ trước lần mở lại thứ nhất, thứ hai...
KHOANG = 600  # tắt quá len(CHO) lần trong chừng này giây thì thôi
AN = subprocess.CREATE_NO_WINDOW
_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_k32.CreateMutexW.restype = _k32.OpenProcess.restype = wintypes.HANDLE
_k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
_k32.CloseHandle.argtypes = [wintypes.HANDLE]
_k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, wintypes.LPDWORD]


def lua_chon() -> argparse.ArgumentParser:
    d = argparse.ArgumentParser(prog="zero", add_help=False)
    d.add_argument("--goc", default=os.environ.get("ZERO_GOC", r"D:\ZeroDuLieu"), help="thư mục dữ liệu")
    d.add_argument("--cong", type=int, default=7801)
    d.add_argument("--khong-mo", action="store_true", help="không tự mở trình duyệt")
    return d


# ---------- sổ lần chạy ----------
def doc(goc: Path) -> dict:
    try:
        return json.loads((goc / "lan_chay.json").read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def ghi(goc: Path, lan: dict) -> None:
    tam = goc / f"lan_chay.{os.getpid()}.dang"
    tam.write_text(json.dumps(lan, ensure_ascii=False), "utf-8")
    for con in range(20, -1, -1):  # bên kia đang đọc thì Windows chưa cho thay
        try:
            return os.replace(tam, goc / "lan_chay.json")
        except PermissionError:
            if not con:
                raise
            time.sleep(0.05)


def chot(goc: Path, vi_sao: str, luc: float = 0, thoi: bool = False) -> dict:
    """Lần chạy này đã hết. Lý do Zero kịp tự ghi thì hơn lý do đoán từ ngoài."""
    lan = doc(goc)
    lan |= {"chot": True, "vi_sao": lan["vi_sao"] or vi_sao, "luc": lan["luc"] or luc or time.time()}
    if not lan["co_y"]:
        lan["chua_bao"] = [*lan["chua_bao"], {"luc": lan["luc"], "vi_sao": lan["vi_sao"], "thoi": thoi}][-20:]
    ghi(goc, lan)
    return lan


def mo_so(goc: Path, pid: int = 0, cong: int = 0) -> dict:
    """Bắt đầu một lần chạy. Người canh gọi trước (chưa có `pid`), Zero mở lên thì điền tiếp vào đó."""
    lan = doc(goc)
    if not (pid and lan and not lan["pid"] and not lan["chot"]):
        if lan and not lan["chot"]:
            nhat_ky = goc / "zero.log"
            lan = chot(goc, "bị tắt ngang, không kịp ghi lý do", nhat_ky.stat().st_mtime if nhat_ky.exists() else lan["mo"])
        lan = {"mo": time.time(), "luc": 0, "vi_sao": "", "co_y": False, "chot": False, "chua_bao": lan.get("chua_bao", [])}
    lan |= {"pid": pid, "cong": cong}
    ghi(goc, lan)
    return lan


def luc_dang_nhap() -> float:
    """Lúc phiên Windows này bắt đầu, 0 nếu không hỏi được. Zero tắt trước lúc đó là tắt theo Windows, không phải chuyện phải báo."""
    class Tin(ctypes.Structure):  # WTSINFOW
        _fields_ = [("trang_thai", wintypes.DWORD), ("phien", wintypes.DWORD), ("dem", wintypes.DWORD * 6), ("tram", wintypes.WCHAR * 32), ("mien", wintypes.WCHAR * 17), ("nguoi", wintypes.WCHAR * 21),
                    ("noi", ctypes.c_int64), ("ngat", ctypes.c_int64), ("cham", ctypes.c_int64), ("vao", ctypes.c_int64), ("nay", ctypes.c_int64)]
    wts, tin, co = ctypes.WinDLL("wtsapi32"), ctypes.POINTER(Tin)(), wintypes.DWORD()
    if not wts.WTSQuerySessionInformationW(None, -1, 24, ctypes.byref(tin), ctypes.byref(co)):
        return 0
    try:
        return max(0, tin.contents.vao / 1e7 - 11644473600)
    finally:
        wts.WTSFreeMemory(tin)


# ---------- nhìn ra ngoài ----------
def dang_mo(cong: int) -> bool:
    """Ở cổng này đang có một Zero trả lời."""
    c = http.client.HTTPConnection("127.0.0.1", cong, timeout=3)
    try:
        c.request("GET", "/")
        return c.getresponse().getheader("server") == "zero"
    except (OSError, http.client.HTTPException):
        return False
    finally:
        c.close()


def _ai_giu(cong: int) -> str:
    """Tên chương trình đang chiếm cổng, trống là cổng còn trống."""
    with socket.socket() as s:
        s.settimeout(1)
        if s.connect_ex(("127.0.0.1", cong)):
            return ""
    lenh = lambda *a: subprocess.run(a, capture_output=True, text=True, errors="replace", creationflags=AN).stdout  # noqa: E731
    for d in lenh("netstat", "-ano", "-p", "TCP").splitlines():
        o = d.split()
        if len(o) == 5 and o[1].endswith(f":{cong}") and o[2].endswith(":0"):
            return lenh("tasklist", "/FI", f"PID eq {o[4]}", "/FO", "CSV", "/NH").split('"')[1:2][0] + f", số hiệu {o[4]}"
    return "không rõ tên"


def mo_trinh_duyet(cong: int) -> None:
    """Nhờ Explorer mở hộ, để trình duyệt không nằm trong cây tiến trình của Zero: tắt bên này không kéo theo bên kia."""
    subprocess.Popen(["explorer.exe", f"http://127.0.0.1:{cong}"], creationflags=AN)


def bao_loi(chu: str) -> None:
    ctypes.WinDLL("user32").MessageBoxW(None, chu, "Zero", 0x10 | 0x10000 | 0x40000)  # hình lỗi, lên trước, trên mọi cửa sổ


def _log(goc: Path, chu: str, loi: bool = False) -> None:
    """Zero giữ `zero.log` lúc nó chạy, nên người canh chỉ ghi lúc Zero đã tắt, xong đóng ngay."""
    with open(goc / "zero.log", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},000 {'ERROR' if loi else 'INFO'} [he_thong] Người canh: {chu}\n")


# ---------- quyết định ----------
def quyet(ma: int, co_y: bool, co_duong_ve: bool, da_mo_duoc: bool, so_lan_tat: int) -> tuple[str, int]:
    """Zero vừa tắt thì làm gì, nghỉ mấy giây trước đó. `so_lan_tat`: số lần tắt ngoài ý muốn trong KHOANG giây, kể cả lần này."""
    if ma == MA_MO_LAI:
        return "ban_tren_dia", 0
    if co_y:
        return "nghi", 0
    if co_duong_ve:
        return "ve_ban_cu", 0
    if not da_mo_duoc:
        return "khong_mo_duoc", 0
    if so_lan_tat > len(CHO):
        return "thoi", 0
    return "mo_lai", CHO[so_lan_tat - 1]


# ---------- canh ----------
def _giu_cho(goc: Path):
    """Mỗi thư mục dữ liệu một người canh. Người canh chết kiểu gì thì Windows cũng tự nhả."""
    ten = hashlib.sha256(os.path.normcase(goc.resolve()).encode()).hexdigest()[:24]
    khoa = _k32.CreateMutexW(None, False, f"Local\\zero-canh-{ten}")
    if ctypes.get_last_error() == 183:  # đã có
        _k32.CloseHandle(khoa)
        return None
    return khoa


def _nam(pid: int):
    """Tay nắm tiến trình Zero: còn nắm thì đợi được và đọc được mã thoát, kể cả khi `uv` đứng giữa đã chết."""
    return pid and _k32.OpenProcess(0x101000, False, pid)


def _chay_mot_lan(v, goc: Path, tham: list[str], tu_mo: bool, mo_trang: bool, dang_chay: bool) -> tuple[int, bool]:
    """Mở Zero và đợi tới lúc nó tắt. Trả về (mã thoát, đã có lúc trả lời được chưa). `dang_chay`: Zero đã mở sẵn, chỉ canh tiếp."""
    p, z, duoc, ma = None, None, False, wintypes.DWORD()
    if not dang_chay:
        mo_so(goc)
        with open(goc / "man-hinh.log", "wb") as ra:
            p = subprocess.Popen(["uv", "run", "--locked", "python", "-m", "zero", *tham, "--khong-mo"], cwd=GOC_MA, stdin=subprocess.DEVNULL, stdout=ra, stderr=subprocess.STDOUT, creationflags=AN,
                                 env=os.environ | {"ZERO_CMD": "1", "ZERO_TU_MO": "1" if tu_mo else "", "PYTHONUTF8": "1"})
    while True:
        z = z or _nam(doc(goc).get("pid", 0))
        if z:
            if not _k32.WaitForSingleObject(z, 0xFFFFFFFF if duoc else 300):
                _k32.GetExitCodeProcess(z, ctypes.byref(ma))
                _k32.CloseHandle(z)
                return ma.value, duoc
        elif p.poll() is not None:  # tắt trước khi kịp ghi sổ
            return p.returncode, duoc
        else:
            time.sleep(0.3)
        if not duoc and (duoc := dang_mo(v.cong)) and mo_trang:
            mo_trinh_duyet(v.cong)


def _doan(ma: int, goc: Path) -> str:
    """Lý do khi Zero không kịp tự ghi."""
    dong = [d for d in (goc / "man-hinh.log").read_text("utf-8", "replace").splitlines() if d.strip()]
    if ma == 1 and dong and not dong[-1].startswith(("Zero đang chạy", "Dữ liệu ở")):
        return f"lỗi: {dong[-1][:300]}"
    return f"bị chương trình khác tắt ngang hoặc sập, mã {ma if ma < 2**31 else hex(ma)}"


def _ban_tren_dia(tham: list[str]) -> None:
    """Mở lại bằng `Zero.cmd` đang nằm trên đĩa: bản nào cũng tự biết cách mở mình. Bản cũ chưa có người canh thì cần cửa sổ của nó, để thu nhỏ."""
    lenh = f'cmd /s /c "{subprocess.list2cmdline([str(GOC_MA / "Zero.cmd"), *tham])}"'
    moi = (GOC_MA / "zero/canh.py").exists()
    subprocess.Popen(lenh, cwd=GOC_MA, env=os.environ | {"ZERO_MO_LAI": "1"}, stdin=subprocess.DEVNULL if moi else None, creationflags=AN if moi else subprocess.CREATE_NEW_CONSOLE,
                     startupinfo=subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=0 if moi else 7))


def _canh(v, goc: Path, tham: list[str], khoa, dang_chay: bool) -> None:
    nha = lambda: _k32.CloseHandle(khoa)  # noqa: E731
    tat: list[float] = []
    da_mo_duoc, mo_trang, tep_ve = False, not v.khong_mo and not os.environ.get("ZERO_MO_LAI"), GOC_MA / "ve-ban-cu.cmd"
    while True:
        ma, duoc = _chay_mot_lan(v, goc, tham, bool(tat), mo_trang and not da_mo_duoc, dang_chay and not tat)
        da_mo_duoc |= duoc
        nay = time.time()
        tat = [t for t in tat if nay - t < KHOANG] + [nay]
        viec, cho = quyet(ma, doc(goc)["co_y"], tep_ve.exists(), da_mo_duoc, len(tat))
        if viec == "ve_ban_cu":  # lần cập nhật hỏng đã có chuông riêng
            ghi(goc, doc(goc) | {"co_y": True})
        lan = chot(goc, _doan(ma, goc), thoi=viec in ("thoi", "khong_mo_duoc"))
        ke = f"Zero tắt lúc {time.strftime('%H:%M:%S', time.localtime(lan['luc']))}, mã {ma}, {'có người xin' if lan['co_y'] and viec != 've_ban_cu' else 'không ai xin tắt'}: {lan['vi_sao']}."
        if viec == "nghi":
            return _log(goc, f"{ke} Người canh cũng nghỉ.")
        if viec == "ban_tren_dia":
            _log(goc, f"{ke} Mở lại ngay.")
            nha()
            return _ban_tren_dia(tham)
        if viec == "ve_ban_cu":
            _log(goc, f"{ke} Bản mới không chạy được, về bản cũ.", loi=True)
            subprocess.run(["cmd", "/c", str(tep_ve)], cwd=GOC_MA, stdin=subprocess.DEVNULL, creationflags=AN)
            tep_ve.unlink(missing_ok=True)
            nha()
            return _ban_tren_dia(tham)
        if viec == "mo_lai":
            _log(goc, f"{ke} Mở lại lần {len(tat)} sau {cho} giây.", loi=True)
            time.sleep(cho)
            continue
        dau = "Zero không mở được." if viec == "khong_mo_duoc" else f"Zero tự tắt {len(tat)} lần trong {KHOANG // 60} phút nên đã dừng, không tự mở lại nữa."
        _log(goc, f"{ke} {dau}", loi=True)
        nha()
        return bao_loi(f"{dau}\n\nLần cuối tắt vì {lan['vi_sao']}\n\nDữ liệu vẫn còn nguyên. Bấm đúp Zero.cmd để mở lại. Vẫn lỗi thì gửi hai tệp này cho người viết code:\n{goc / 'zero.log'}\n{goc / 'man-hinh.log'}")


def chay(tham: list[str]) -> None:
    v = lua_chon().parse_known_args(tham)[0]
    goc = Path(v.goc).absolute()
    khoa = None
    try:
        goc.mkdir(parents=True, exist_ok=True)
        khoa = _giu_cho(goc)
        san = dang_mo(v.cong)
        cu = doc(goc)
        nhan = san and not cu.get("chot") and cu.get("cong") == v.cong and _nam(cu["pid"])  # người canh trước bị giết, Zero của nó còn chạy: nhận về canh tiếp
        if not khoa or san and not nhan:
            han = time.monotonic() + 90
            while not (co := dang_mo(v.cong)) and time.monotonic() < han:
                time.sleep(0.5)
            if v.khong_mo:
                return
            return mo_trinh_duyet(v.cong) if co else bao_loi(f"Zero đang mở nhưng chưa trả lời ở cổng {v.cong}. Đợi vài phút rồi bấm lại. Nhật ký: {goc / 'zero.log'}")
        if not san and (ai := _ai_giu(v.cong)):
            _log(goc, f"Không mở được Zero: cổng {v.cong} đang bị {ai} dùng.", loi=True)
            return bao_loi(f"Zero không mở được vì một chương trình khác đang chiếm cổng {v.cong}: {ai}.\n\nTắt chương trình đó hoặc khởi động lại máy, rồi bấm đúp Zero.cmd.")
        _canh(v, goc, tham, khoa, bool(nhan))
    except Exception as e:
        if khoa:
            _k32.CloseHandle(khoa)
        try:
            _log(goc, "hỏng.\n" + traceback.format_exc(), loi=True)
        except OSError:
            pass  # chính ổ dữ liệu hỏng: hộp lỗi ở dưới vẫn hiện
        bao_loi(f"Zero không mở được.\n\n{type(e).__name__}: {e}\n\nNhật ký: {goc / 'zero.log'}")


def tha(tham: list[str]) -> int:
    """Thả người canh ra chạy ẩn. Nó chết ngay thì trả mã lỗi để `Zero.cmd` nói với người dùng."""
    py = Path(sys._base_executable)
    khong_cua_so = py.with_name("pythonw.exe")
    p = subprocess.Popen([str(khong_cua_so if khong_cua_so.exists() else py), "-m", "zero.canh", "chay", *tham], cwd=GOC_MA, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=AN)
    try:
        return p.wait(1)
    except subprocess.TimeoutExpired:
        return 0


if __name__ == "__main__":
    sys.exit(chay(sys.argv[2:]) if sys.argv[1:2] == ["chay"] else tha(sys.argv[1:]))
