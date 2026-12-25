"""Thử thật người canh trên máy này, dữ liệu tạm (đặt `ZERO_THU` để chọn chỗ khác), không gọi model: uv run python dung/thu_canh.py <cổng trống>. Chừng sáu phút.
Mở bằng chính `Zero.cmd`, rồi giết Zero, giết `uv`, gửi Ctrl+Break, giết người canh, bấm mở hai lần, bấm Tắt Zero, chiếm cổng, giết liên tục. Chỉ giết tiến trình có đúng thư mục thử trong dòng lệnh."""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import psutil
import pythoncom
import win32con
import win32gui
import win32process
from win32com.shell import shell

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from zero import kho_git  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
MA, CONG = Path(__file__).resolve().parents[1], sys.argv[1]
THU = Path(tempfile.mkdtemp(prefix="zero-thu-canh-", dir=os.environ.get("ZERO_THU")))
GOC = THU / "dữ liệu"
BIEN = {**kho_git.bien_sach(), "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(THU)}
k = httpx.Client(base_url=f"http://127.0.0.1:{CONG}", timeout=30, limits=httpx.Limits(keepalive_expiry=2))
dau, hong = time.monotonic(), []
# Chạy ở tiến trình phụ, vì phải bám vào cửa sổ lệnh ẩn của tiến trình kia.
PHU = """import ctypes, sys, time
k, u, pid, viec = ctypes.windll.kernel32, ctypes.windll.user32, int(sys.argv[1]), sys.argv[2]
k.GetConsoleWindow.restype = ctypes.c_void_p
k.FreeConsole()
assert k.AttachConsole(pid), ctypes.GetLastError()
w = ctypes.c_void_p(k.GetConsoleWindow())
if viec == "nhin": sys.exit(1 if w.value and u.IsWindowVisible(w) else 0)
if viec == "break": k.SetConsoleCtrlHandler(None, True); k.GenerateConsoleCtrlEvent(1, 0)
if viec == "dong": u.PostMessageW(w, 0x10, None, None)
time.sleep(1)"""


def dat(ten: str, dung: bool, them: str = "") -> None:
    print(f"[{time.monotonic() - dau:4.0f}s] {'đạt ' if dung else 'HỎNG'}  {ten}{': ' + them if them else ''}", flush=True)
    if not dung:
        hong.append(ten)


def doi(dung, giay: float = 60):
    han = time.monotonic() + giay
    while time.monotonic() < han:
        try:
            if kq := dung():
                return kq
        except (httpx.HTTPError, psutil.Error):
            pass
        time.sleep(0.1)
    return None


def cua_minh() -> dict[str, psutil.Process]:
    """Các tiến trình của lần thử này: canh, uv, vo (python của .venv), zero."""
    ra = {}
    for p in psutil.process_iter():
        try:
            c = p.cmdline()
        except psutil.Error:
            continue
        if str(GOC) in c and CONG in c:
            ra["canh" if "zero.canh" in c else "uv" if "uv" in p.name() else "vo" if ".venv" in c[0] else "zero"] = p
    return ra


def mo(*them: str) -> None:
    """Như bấm đúp: một cửa sổ lệnh thật (thu nhỏ), `Zero.cmd` tự đóng nó."""
    lenh = f'cmd /s /c "{subprocess.list2cmdline([str(MA / "Zero.cmd"), "--khong-mo", "--cong", CONG, "--goc", str(GOC), *them])}"'
    subprocess.run(lenh, env=BIEN, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=subprocess.STARTUPINFO(dwFlags=1, wShowWindow=7), timeout=60)


def song() -> bool:
    return k.get("/", timeout=2).headers.get("server") == "zero"


def phu(pid: int, viec: str) -> int:
    return subprocess.run([sys._base_executable, "-c", PHU, str(pid), viec], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP).returncode


def hop_loi(pid: int) -> str:
    """Chữ trong hộp lỗi của người canh, đọc xong thì đóng hộp."""
    ra = []

    def xem(w, _):
        if win32process.GetWindowThreadProcessId(w)[1] == pid and win32gui.IsWindowVisible(w) and win32gui.GetClassName(w) == "#32770":
            win32gui.EnumChildWindows(w, lambda c, _: ra.append(win32gui.GetWindowText(c)) or True, None)
            win32gui.PostMessage(w, win32con.WM_CLOSE, 0, 0)
        return True
    win32gui.EnumWindows(xem, None)
    return " ".join(ra)


def nhat_ky() -> str:
    return (GOC / "zero.log").read_text("utf-8")


def chuong() -> list[str]:
    return [b["chu"] for b in k.get("/api/bao").json()["ds"]]


def bat_tu_mo(ten: str, lam, chu: str) -> None:
    cu = cua_minh()["zero"].pid
    n, t = len(chuong()), time.monotonic()
    lam()
    moi = doi(lambda: (z := cua_minh().get("zero")) and z.pid != cu and song())
    giay = time.monotonic() - t
    c = doi(lambda: len(b := chuong()) > n and [b[0]], 10) if moi else None
    dat(f"{ten} thì tự mở lại", bool(moi and c and chu in c[0]), f"{giay:.1f} giây. Chuông: {c and c[0]}")


try:
    mo()
    dat("Zero.cmd đóng cửa sổ của nó rồi Zero mới trả lời", bool(doi(song)) and "canh" in cua_minh())
    ct = cua_minh()
    dat("không tiến trình nào của Zero có cửa sổ hiện", all(not phu(ct[t].pid, "nhin") for t in ("uv", "vo", "zero")) and not hop_loi(ct["canh"].pid))
    k.post("/api/lan-dau", json={"ten": "Thử", "mat_khau": os.urandom(8).hex(), "ten_bo_nao": "Nhà"}).raise_for_status()
    dat("mở lần đầu thì không báo gì", not chuong())

    t = time.monotonic()
    mo()
    moi = cua_minh()
    dat("bấm Zero.cmd lần nữa không ra Zero thứ hai", {t: p.pid for t, p in moi.items()} == {t: p.pid for t, p in ct.items()}, f"{time.monotonic() - t:.1f} giây")

    bat_tu_mo("giết tiến trình Zero", lambda: cua_minh()["zero"].kill(), "tắt ngang")
    bat_tu_mo("gửi Ctrl+Break", lambda: phu(cua_minh()["zero"].pid, "break"), "Ctrl+Break")
    ct = cua_minh()
    ct["uv"].kill()
    time.sleep(3)
    dat("giết uv thì Zero vẫn chạy", song() and cua_minh()["zero"].pid == ct["zero"].pid)
    bat_tu_mo("rồi giết Zero", lambda: ct["zero"].kill(), "tắt ngang")
    ct = cua_minh()
    ct["canh"].kill()
    mo()
    dat("giết người canh rồi bấm Zero.cmd: Zero cũ được canh tiếp", cua_minh()["zero"].pid == ct["zero"].pid and cua_minh()["canh"].pid != ct["canh"].pid)
    bat_tu_mo("rồi giết Zero lần nữa", lambda: ct["zero"].kill(), "tắt ngang")

    so_chuong = len(chuong())
    k.post("/api/may-nay/tat").raise_for_status()
    dat("bấm Tắt Zero thì Zero và người canh cùng dừng", bool(doi(lambda: not cua_minh(), 15)))
    time.sleep(6)
    dat("và không tự mở lại", not cua_minh() and "Chủ bấm Tắt Zero" in nhat_ky())

    # Mở cùng Windows: lối tắt do chính Zero tạo, chạy đúng lệnh trong lối tắt đó.
    mo()
    doi(song)
    n = len(chuong())
    dat("tắt bằng nút rồi mở lại thì không báo tắt ngoài ý muốn", n == so_chuong, f"{n} chuông")
    k.post("/api/khoi-dong", json={"bat": True}).raise_for_status()
    k.post("/api/may-nay/tat").raise_for_status()
    doi(lambda: not cua_minh(), 15)
    lt = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)
    lt.QueryInterface(pythoncom.IID_IPersistFile).Load(str(THU / "Zero.lnk"))
    subprocess.run(f'cmd /s /c ""{lt.GetPath(0)[0]}" {lt.GetArguments()}"', cwd=lt.GetWorkingDirectory(), env=BIEN, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=subprocess.STARTUPINFO(dwFlags=1, wShowWindow=lt.GetShowCmd()), timeout=60)
    dat("lối tắt Mở cùng Windows mở được, không để lại cửa sổ", bool(doi(song)) and not phu(cua_minh()["zero"].pid, "nhin"))

    # Người canh bị giết cùng Zero: lần mở sau vẫn kể được.
    ct = cua_minh()
    ct["canh"].kill()
    ct["zero"].kill()
    doi(lambda: not cua_minh(), 15)
    mo()
    dat("người canh cũng bị giết thì lần mở sau vẫn báo", bool(doi(lambda: any("được mở lại lúc" in c for c in chuong()))))

    canh_pid, lan = cua_minh()["canh"].pid, 0
    while (z := doi(lambda: cua_minh().get("zero"), 40)) and lan < 9:
        z.kill()
        lan += 1
        doi(lambda: not z.is_running(), 5)
        if chu := doi(lambda: hop_loi(canh_pid), 1.5):
            break
    chu = chu or doi(lambda: hop_loi(canh_pid), 10) or ""
    dat("giết liên tục thì dừng sau trần và hiện hộp lỗi", lan == 6 and "đã dừng, không tự mở lại nữa" in chu, f"sau {lan} lần. {chu[:150]!r}")
    dat("người canh nghỉ hẳn sau hộp lỗi", bool(doi(lambda: not cua_minh(), 10)))

    giu = subprocess.Popen([sys._base_executable, "-m", "http.server", CONG, "--bind", "127.0.0.1", "--directory", str(THU)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
    time.sleep(1.5)
    mo()
    chu = doi(lambda: hop_loi(cua_minh()["canh"].pid), 15) or ""
    giu.kill()
    dat("cổng bận thì hiện hộp lỗi nêu tên chương trình", "chiếm cổng" in chu and "python" in chu, repr(chu[:120]))

    so = GOC / "he_thong.db"
    doi(lambda: not cua_minh(), 10)
    for t in GOC.glob("he_thong.db*"):
        t.unlink()
    so.write_bytes(b"khong phai so" * 1000)
    mo()
    chu = doi(lambda: hop_loi(cua_minh()["canh"].pid), 40) or ""
    dat("sổ hỏng thì hiện hộp lỗi", "Zero không mở được" in chu and "lỗi:" in chu, repr(chu[:160]))

    # Chạy tay trong một cửa sổ thật rồi đóng cửa sổ: hết người canh, nhưng lý do vẫn ghi lại.
    goc2 = THU / "tay"
    tay = subprocess.Popen([sys.executable, "-m", "zero", "--khong-mo", "--cong", CONG, "--goc", str(goc2)], cwd=MA, env=BIEN, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=subprocess.STARTUPINFO(dwFlags=1, wShowWindow=7))
    doi(song)
    phu(tay.pid, "dong")
    tay.wait(20)
    dat("đóng cửa sổ thật thì zero.log có lý do", "cửa sổ bị đóng" in (goc2 / "zero.log").read_text("utf-8"), f"mã {tay.returncode & 0xFFFFFFFF:#x}")

    # Explorer mở hộ: thứ được mở không nằm trong cây của nơi gọi. Thử bằng một tệp lệnh, không bật trình duyệt của ai.
    (THU / "cho.cmd").write_text(f'@echo x> "{THU}\\mo.txt"\r\n@ping -n 9 127.0.0.1 >nul\r\n', "utf-8", newline="")
    subprocess.Popen(["explorer.exe", str(THU / "cho.cmd")])
    doi(lambda: (THU / "mo.txt").exists(), 15)
    mo_ra = [p.pid for p in psutil.process_iter(["name", "cmdline"]) if str(THU / "cho.cmd") in " ".join(p.info["cmdline"] or []) and p.info["name"].lower() == "cmd.exe"]
    con = [p.pid for p in psutil.Process().children(recursive=True)]
    dat("thứ mở qua Explorer không phải con của nơi gọi", bool(mo_ra) and not set(mo_ra) & set(con))
    time.sleep(8)
finally:
    for p in psutil.process_iter():
        try:
            if any(x.startswith(str(THU)) for x in p.cmdline()):
                p.kill()
        except psutil.Error:
            pass
    time.sleep(1.5)
    if hong and (GOC / "zero.log").exists():
        print(nhat_ky()[-6000:])
    kho_git.chay(["cmd", "/c", "rmdir", "/s", "/q", str(THU)], MA, bo_loi=True)
print("HỎNG: " + ", ".join(hong) if hong else "Đạt hết.")
sys.exit(bool(hong))
