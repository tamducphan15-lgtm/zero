"""Thử thật nút cập nhật trên hai kho mẫu trong thư mục tạm: uv run python dung/thu_cap_nhat.py <cổng trống>. Không đụng kho nào khác.
`xa` là nơi viết code, `may` là Zero đang chạy bằng chính `Zero.cmd`. Bản 2 tốt thì chuyển được; bản 3 qua bài kiểm mà mở không lên thì tự về bản 2; bản 4 trượt bài kiểm thì không chuyển."""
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
GOC, CONG, THU = Path(__file__).resolve().parents[1], sys.argv[1], Path(tempfile.mkdtemp(prefix="zero-thu-cn-"))
XA, MAY, U = THU / "xa", THU / "may", f"http://127.0.0.1:{CONG}"
k = httpx.Client(base_url=U, timeout=120)
dau = time.monotonic()


def noi(chu: str) -> None:
    print(f"[{time.monotonic() - dau:5.0f}s] {chu}", flush=True)


def git(cwd, *d):
    return kho_git.git(cwd, "-c", "user.name=Thu", "-c", "user.email=thu@example.com", *d, cho=300)


def ban_moi(ten: str, sua) -> None:
    sua()
    git(XA, "add", "-A")
    git(XA, "commit", "-qm", ten)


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


def kiem() -> dict:
    k.post("/api/cap-nhat/kiem").raise_for_status()
    return doi(lambda: (r := k.get("/api/cap-nhat").json()) and not r["viec"]["dang"] and r)


def dang_chay() -> str:
    return k.get("/web/ban.txt").text


noi("Dựng hai kho mẫu")
git(GOC, "clone", "-q", "--no-hardlinks", str(GOC), str(XA))
for t in git(GOC, "ls-files", "-mo", "--exclude-standard").splitlines():  # cả phần chưa commit
    if (GOC / t).is_file():
        (XA / t).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(GOC / t, XA / t)
ban_moi("Bản 1", lambda: (XA / "web/ban.txt").write_text("1"))
git(THU, "clone", "-q", str(XA), str(MAY))
bien = {**kho_git.bien_sach(), "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(THU), "UV_CACHE_DIR": str(MAY / ".uv-cache"),
        "ZERO_KIEM_BAN": json.dumps([["uv", "run", "--locked", "pytest", "-q", "bai/test_lich.py"], ["uv", "run", "--locked", "python", "-m", "zero", "kiem"]])}
may = subprocess.Popen(["cmd", "/c", str(MAY / "Zero.cmd"), "--khong-mo", "--cong", CONG, "--goc", str(THU / "du-lieu")], env=bien, stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
hong = []
try:
    doi(lambda: k.get("/api/toi").json().get("lan_dau"), 600)
    noi("Zero mẫu đã mở bằng Zero.cmd")
    k.post("/api/lan-dau", json={"ten": "Thử", "mat_khau": os.urandom(8).hex(), "ten_bo_nao": "Nhà"}).raise_for_status()
    ht = k.post("/api/hoi-thoai").json()["ma"]

    def con_du() -> bool:
        return any(h["ma"] == ht for h in k.get("/api/hoi-thoai").json())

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
finally:
    for p in [*psutil.Process(may.pid).children(recursive=True), psutil.Process(may.pid)] if psutil.pid_exists(may.pid) else []:
        try:
            p.kill()
        except psutil.NoSuchProcess:
            pass
    time.sleep(1)
    kho_git.chay(["cmd", "/c", "rmdir", "/s", "/q", str(THU)], GOC, bo_loi=True)
noi("HỎNG: " + ", ".join(hong) if hong else "Đạt hết.")
