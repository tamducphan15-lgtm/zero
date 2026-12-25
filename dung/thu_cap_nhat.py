"""Thử thật nút cập nhật trên một kho mẫu trong thư mục tạm (đặt `ZERO_THU` để chọn chỗ khác): uv run python dung/thu_cap_nhat.py <cổng trống> [do]. Không đụng kho nào khác.
`xa` là nơi viết code, `may` là một cây làm việc của `xa` và là Zero đang chạy bằng chính `Zero.cmd`, như trên máy anh Tâm. Bản 2 tốt thì chuyển được; bản 3 qua bài kiểm mà mở không lên thì tự về bản 2; bản 4 trượt bài kiểm thì không chuyển; bản 5 có dấu đã kiểm mà không đọc được dữ liệu thì không chuyển.
Thêm `do` thì chỉ đo giờ, với bộ bài kiểm thật của kho: từ lúc bấm tới lúc Zero mới trả lời, bản có dấu rồi bản chưa có dấu (chừng mười phút)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from zero import kho_git  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
GOC, CONG, DO, THU = Path(__file__).resolve().parents[1], sys.argv[1], "do" in sys.argv[2:], Path(tempfile.mkdtemp(prefix="zero-thu-cn-", dir=os.environ.get("ZERO_THU")))
XA, MAY, U = THU / "xa", THU / "may", f"http://127.0.0.1:{CONG}"
k = httpx.Client(base_url=U, timeout=120)
dau = time.monotonic()


def noi(chu: str) -> None:
    print(f"[{time.monotonic() - dau:5.0f}s] {chu}", flush=True)


def git(cwd, *d):
    return kho_git.git(cwd, "-c", "user.name=Thu", "-c", "user.email=thu@example.com", *d, cho=1800)


def ban_moi(ten: str, sua) -> None:
    sua()
    git(XA, "add", "-A")
    git(XA, "commit", "-qm", ten)


def danh_dau() -> None:
    """Dấu mà hook `pre-commit` để lại khi bản mới nhất đã qua bài kiểm. Chính hook thì `bai/test_cap_nhat.py` thử."""
    cho = XA / ".git/zero-da-kiem"
    cho.mkdir(exist_ok=True)
    (cho / git(XA, "rev-parse", "HEAD^{tree}")).write_text(f"{int(time.time())} 1158\n")


def doi(dung, giay=240):
    han = time.monotonic() + giay
    while time.monotonic() < han:
        try:
            if kq := dung():
                return kq
        except (httpx.HTTPError, KeyError, ValueError):
            pass
        time.sleep(1)
    raise SystemExit("HỎNG: đợi quá lâu")


def kiem(chuyen: bool = False) -> dict:
    k.post("/api/cap-nhat/kiem", json={"chuyen": chuyen}).raise_for_status()
    return doi(lambda: (r := k.get("/api/cap-nhat").json()) and not r["viec"]["dang"] and r)


def do_gio(ten: str) -> float:
    """Bấm một lần, bản cần hai bước thì bấm nốt. Trả về số giây tới lúc bản mới trả lời, in giờ của từng bước."""
    truoc, t0, buoc, moc = (k.get("/api/cap-nhat").json()["truoc"] or {}).get("luc"), time.monotonic(), "bấm", 0.0
    print(ten, flush=True)

    def sang(moi: str) -> None:
        nonlocal buoc, moc
        nay = time.monotonic() - t0
        if moi != buoc:
            print(f"    {nay - moc:6.1f}s  {buoc}", flush=True)
            buoc, moc = moi, nay
    k.post("/api/cap-nhat/kiem", json={"chuyen": True}).raise_for_status()
    while time.monotonic() - t0 < 1800:
        time.sleep(0.2)
        try:
            r = k.get("/api/cap-nhat", timeout=5).json()
        except httpx.ConnectError:
            sang("Zero tắt rồi mở lại")
            continue
        except httpx.HTTPError:  # máy bận nên trả lời chậm
            continue
        if r["viec"]["loi"]:
            raise SystemExit(f"HỎNG: {r['viec']['loi']}")
        if r["viec"]["dang"]:
            sang(r["viec"]["buoc"] or buoc)
        elif r["viec"]["san"]:
            sang("chuyển")
            k.post("/api/cap-nhat/chuyen", json={"den": r["den"]}).raise_for_status()
        elif r["truoc"] and r["truoc"]["luc"] != truoc and r["truoc"]["trang_thai"] == "xong":
            sang("")
            print(f"    {time.monotonic() - t0:6.1f}s  TỔNG", flush=True)
            return time.monotonic() - t0
    raise SystemExit("HỎNG: đợi quá lâu")


def dang_chay() -> str:
    return k.get("/web/ban.txt").text


noi("Dựng kho mẫu")
git(GOC, "clone", "-q", "--no-hardlinks", str(GOC), str(XA))
git(XA, "checkout", "-q", "-B", "main")
for t in (git(GOC, "diff", "--name-only", "HEAD") + "\n" + git(GOC, "ls-files", "-o", "--exclude-standard")).split():  # cả phần chưa commit
    if (GOC / t).is_file():
        (XA / t).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(GOC / t, XA / t)
ban_moi("Bản 1", lambda: (XA / "web/ban.txt").write_text("1"))
git(XA, "remote", "remove", "origin")
git(XA, "worktree", "add", "-q", "--detach", str(MAY))
bien = {**kho_git.bien_sach(), "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(THU), "UV_CACHE_DIR": str(MAY / ".uv-cache"),
        **({} if DO else {"ZERO_KIEM_BAN": json.dumps(["uv", "run", "--locked", "pytest", "-q", "bai/test_lich.py"])})}
may = subprocess.Popen(["cmd", "/c", str(MAY / "Zero.cmd"), "--khong-mo", "--cong", CONG, "--goc", str(THU / "du-lieu")], env=bien, stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
hong = []
try:
    doi(lambda: k.get("/api/toi").json().get("lan_dau"), 600)
    noi("Zero mẫu đã mở bằng Zero.cmd")
    k.post("/api/lan-dau", json={"ten": "Thử", "mat_khau": os.urandom(8).hex(), "ten_bo_nao": "Nhà"}).raise_for_status()
    ht = k.post("/api/hoi-thoai").json()["ma"]

    def con_du() -> bool:
        return any(h["ma"] == ht for h in k.get("/api/hoi-thoai").json())

    if DO:
        lan = []
        for i in (2, 3, 4):
            ban_moi(f"Bản {i}", lambda: (XA / "web/ban.txt").write_text(str(i)))
            danh_dau()
            lan.append(do_gio(f"Bản có dấu, lần {i - 1}"))
        noi(f"Đường nhanh: {', '.join(f'{x:.1f}' for x in lan)} giây")
        ban_moi("Bản 5: chưa có dấu", lambda: (XA / "web/ban.txt").write_text("5"))
        noi(f"Đường chậm: {do_gio('Bản chưa có dấu'):.0f} giây")
        raise SystemExit
    ban_moi("Bản 2: thêm một dòng", lambda: (XA / "web/ban.txt").write_text("2"))
    r = kiem()
    noi(f"Kiểm bản 2: {'đạt' if r['viec']['san'] else r['viec']['loi']}, thay đổi {r['moi']}")
    assert dang_chay() == "1"
    print(k.post("/api/cap-nhat/chuyen", json={"den": r["den"]}).json())
    doi(lambda: dang_chay() == "2" and con_du())
    doi(lambda: k.get("/api/cap-nhat").json()["truoc"]["trang_thai"] == "xong")
    noi(f"Đang chạy bản 2, còn đủ dữ liệu, đường về đã bỏ: {not (MAY / 've-ban-cu.cmd').exists()}")

    def pha():
        (XA / "web/ban.txt").write_text("3")
        t = XA / "zero/__main__.py"
        t.write_text(t.read_text("utf-8").replace("    kho.dat_goc(v.goc)\n    nhat_ky.mo_tep()\n", "    kho.dat_goc(v.goc)\n    nhat_ky.mo_tep()\n    raise RuntimeError('hỏng lúc mở thật')\n"), "utf-8")
    ban_moi("Bản 3: qua bài kiểm mà không mở được", pha)
    r = kiem()
    noi(f"Kiểm bản 3: {'đạt' if r['viec']['san'] else r['viec']['loi']}")
    k.post("/api/cap-nhat/chuyen", json={"den": r["den"]}).raise_for_status()
    time.sleep(5)
    doi(lambda: dang_chay() == "2" and con_du())
    t = doi(lambda: k.get("/api/cap-nhat").json()["truoc"])
    chuong = doi(lambda: [b["tieu_de"] for b in k.get("/api/bao").json()["ds"] if "bản cũ" in b["tieu_de"]])
    noi(f"Bản 3 không mở được: đã về bản {dang_chay()}, còn đủ dữ liệu, trạng thái {t['trang_thai']}, chuông {chuong}")

    git(XA, "revert", "--no-edit", "HEAD")
    ban_moi("Bản 4: trượt bài kiểm", lambda: (XA / "bai/test_lich.py").write_text("def test_x():\n    assert 0, 'cố ý trượt'\n", "utf-8"))
    r = kiem()
    noi(f"Kiểm bản 4: {r['viec']['loi'][:90]}")
    hong += [] if not r["viec"]["san"] and dang_chay() == "2" else ["bản 4"]
    assert k.post("/api/cap-nhat/chuyen", json={"den": r["den"]}).status_code == 409

    git(XA, "revert", "--no-edit", "HEAD")

    def pha_so():
        t = XA / "zero/kho.py"
        t.write_text(t.read_text("utf-8") + "\n\ndef doc(*a, **b):\n    raise RuntimeError('khong doc duoc so')\n", "utf-8")
    ban_moi("Bản 5: có dấu mà không mở được dữ liệu", pha_so)
    danh_dau()
    assert k.get("/api/cap-nhat").json()["da_kiem"]["so"] == 1158
    r = kiem(chuyen=True)
    noi(f"Kiểm bản 5, có dấu: {r['viec']['loi'][:90]} ... {r['viec']['loi'][-60:]}")
    hong += [] if "khong doc duoc so" in r["viec"]["loi"] and not r["viec"]["san"] and dang_chay() == "2" and con_du() else ["bản 5"]
finally:
    for p in [*psutil.Process(may.pid).children(recursive=True), psutil.Process(may.pid)] if psutil.pid_exists(may.pid) else []:
        try:
            p.kill()
        except psutil.NoSuchProcess:
            pass
    time.sleep(1)
    kho_git.chay(["cmd", "/c", "rmdir", "/s", "/q", str(THU)], GOC, bo_loi=True)
noi("HỎNG: " + ", ".join(hong) if hong else "Đạt hết.")
