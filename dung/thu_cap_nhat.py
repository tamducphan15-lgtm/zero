"""Thử thật nút cập nhật trên một kho mẫu trong thư mục tạm (đặt `ZERO_THU` để chọn chỗ khác): uv run python dung/thu_cap_nhat.py <cổng trống> [do]. Không đụng kho nào khác.
`xa` là nơi viết code, `may` là một cây làm việc của `xa` và là Zero đang chạy, như trên máy anh Tâm. Bản 1 là đúng cây mã `4d7ef65`, chạy bằng `Zero.cmd` kiểu vòng lặp trong một cửa sổ thật.
Từ bản 1: lên bản mới hỏng thì tự về bản 1, rồi lên bản mới tốt thì cửa sổ cũ tự đóng và người canh ẩn thay chỗ. Từ bản mới: bản tốt có đổi cả `canh.py` thì chuyển được; bản qua bài kiểm mà mở không lên, và bản có người canh hỏng, thì tự về; bản trượt bài kiểm, và bản có dấu mà không đọc được dữ liệu, thì không chuyển.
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
XA, MAY, DU_LIEU, U = THU / "xa", THU / "may", THU / "du-lieu", f"http://127.0.0.1:{CONG}"
BAN_CU, MA_NAY = "4d7ef65", kho_git.git(GOC, "rev-parse", "HEAD")
k = httpx.Client(base_url=U, timeout=120, limits=httpx.Limits(keepalive_expiry=2))  # uvicorn cũng đóng kết nối rảnh sau 5 giây như mức sẵn của httpx, để vậy thì thỉnh thoảng vấp nhau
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


def doi(dung, giay=240, bo_qua=False):
    han = time.monotonic() + giay
    while time.monotonic() < han:
        try:
            if kq := dung():
                return kq
        except (httpx.HTTPError, KeyError, ValueError):
            pass
        time.sleep(1)
    if bo_qua:
        return None
    raise SystemExit("HỎNG: đợi quá lâu")


def kiem(chuyen: bool = False) -> dict:
    k.post("/api/cap-nhat/kiem", json={"chuyen": chuyen}).raise_for_status()
    return doi(lambda: (r := k.get("/api/cap-nhat").json()) and not r["viec"]["dang"] and r, 900)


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


def cua_minh() -> dict[str, list[psutil.Process]]:
    """Các tiến trình có đúng thư mục thử trong dòng lệnh, theo loại."""
    ra = {"canh": [], "lenh": [], "khac": []}
    for p in psutil.process_iter():
        try:
            c = " ".join(p.cmdline())
            if str(DU_LIEU) in c and p.pid != os.getpid():
                ra["canh" if "zero.canh" in c else "lenh" if p.name().lower() == "cmd.exe" else "khac"].append(p)
        except psutil.Error:
            pass
    return ra


def ghi_ban(so: str) -> None:
    (XA / "web/ban.txt").write_text(so)


def sua(tep: str, cu: str, moi: str) -> None:
    t = XA / tep
    chu = t.read_text("utf-8")
    assert cu in chu, (tep, cu)
    t.write_text(chu.replace(cu, moi), "utf-8")


def pha(so: str) -> None:
    ghi_ban(so)
    sua("zero/__main__.py", "    kho.dat_goc(v.goc)\n    nhat_ky.mo_tep()\n", "    kho.dat_goc(v.goc)\n    nhat_ky.mo_tep()\n    raise RuntimeError('hỏng lúc mở thật')\n")


def ca_ban_dang_viet() -> None:
    """Đưa trọn mã ở đây, cả phần chưa commit, sang `xa`."""
    git(XA, "read-tree", "-u", "--reset", MA_NAY)
    for t in (git(GOC, "diff", "--name-only", "HEAD") + "\n" + git(GOC, "ls-files", "-o", "--exclude-standard")).split():
        if (GOC / t).is_file():
            (XA / t).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(GOC / t, XA / t)


def chuyen_hong(ten: str, ve: str) -> None:
    """Bản mới qua bài kiểm, chuyển xong thì mở không lên: phải về bản `ve`, đủ dữ liệu, chuông kể một lần."""
    r = kiem()
    noi(f"Kiểm {ten}: {'đạt' if r['viec']['san'] else r['viec']['loi']}")
    lan_truoc = (r["truoc"] or {}).get("luc")
    k.post("/api/cap-nhat/chuyen", json={"den": r["den"]}).raise_for_status()
    # Tệp ve-ban-cu.cmd có khi chỉ sống một giây: đợi kết quả của đúng lần này, đừng đợi thấy tệp
    t = doi(lambda: (x := k.get("/api/cap-nhat").json()["truoc"]) and x["luc"] != lan_truoc and x["trang_thai"] == "ve_cu" and x)
    doi(lambda: not (MAY / "ve-ban-cu.cmd").exists() and dang_chay() == ve and con_du())
    chuong = doi(lambda: [b["tieu_de"] for b in k.get("/api/bao").json()["ds"] if "Zero" in b["tieu_de"] or "bản" in b["tieu_de"]])
    noi(f"{ten} không mở được: đã về bản {dang_chay()}, còn đủ dữ liệu, trạng thái {t['trang_thai']}, chuông {chuong}")
    git(XA, "revert", "--no-edit", "HEAD")


def chuyen_tot(so: str) -> None:
    r = kiem()
    noi(f"Kiểm bản {so}: {'đạt' if r['viec']['san'] else r['viec']['loi']}, {len(r['moi'])} thay đổi")
    t = time.monotonic()
    k.post("/api/cap-nhat/chuyen", json={"den": r["den"]}).raise_for_status()
    doi(lambda: dang_chay() == so and con_du())
    noi(f"Đang chạy bản {so}, còn đủ dữ liệu, {time.monotonic() - t:.0f} giây sau khi bấm")
    doi(lambda: k.get("/api/cap-nhat").json()["truoc"]["trang_thai"] == "xong" and not (MAY / "ve-ban-cu.cmd").exists())


def dung_kieu_moi(ban: str) -> None:
    """Trạng thái cuối phải là: một người canh ẩn, không cửa sổ lệnh nào của `Zero.cmd` còn lại."""
    ok = doi(lambda: len((c := cua_minh())["canh"]) == 1 and not c["lenh"] and c, 20, bo_qua=True)
    noi(f"Bản {ban}: một người canh, không còn cửa sổ lệnh: {'đạt' if ok else 'HỎNG ' + str(cua_minh())}")
    hong.extend([] if ok else [f"kiểu chạy ở bản {ban}"])


def con_du() -> bool:
    return any(h["ma"] == ht for h in k.get("/api/hoi-thoai").json())


noi("Dựng kho mẫu")
git(GOC, "clone", "-q", "--no-hardlinks", str(GOC), str(XA))
git(XA, "checkout", "-q", "-B", "main", MA_NAY if DO else BAN_CU)
if DO:
    ca_ban_dang_viet()
ban_moi("Bản 1", lambda: ghi_ban("1"))
git(XA, "remote", "remove", "origin")
git(XA, "worktree", "add", "-q", "--detach", str(MAY))
if (kho_tv := Path(git(GOC, "rev-parse", "--path-format=absolute", "--git-common-dir")).parent / ".uv-cache").is_dir():
    shutil.copytree(kho_tv, MAY / ".uv-cache")  # thư viện đã tải về máy này rồi thì khỏi tải lại
bien = {**kho_git.bien_sach(), "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(THU), "UV_CACHE_DIR": str(MAY / ".uv-cache"),
        **({} if DO else {"ZERO_KIEM_BAN": json.dumps(["uv", "run", "--locked", "python", "-c", "import runpy; runpy.run_path('bai/test_lich.py')"])})}
may = subprocess.Popen(["cmd", "/c", str(MAY / "Zero.cmd"), "--khong-mo", "--cong", CONG, "--goc", str(DU_LIEU)], env=bien, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=subprocess.STARTUPINFO(dwFlags=1, wShowWindow=7))
hong = []
try:
    doi(lambda: k.get("/api/toi").json().get("lan_dau"), 600)
    noi(f"Zero mẫu đã mở bằng Zero.cmd {'mới' if DO else 'của ' + BAN_CU}")
    k.post("/api/lan-dau", json={"ten": "Thử", "mat_khau": os.urandom(8).hex(), "ten_bo_nao": "Nhà"}).raise_for_status()
    ht = k.post("/api/hoi-thoai").json()["ma"]
    k.patch(f"/api/hoi-thoai/{ht}", json={"ten": "Cuộc thử cập nhật"}).raise_for_status()  # cuộc chưa có câu nào và chưa có tên thì bản mới không đưa lên danh sách: đặt tên để nó là dữ liệu thật phải còn sau khi sang bản

    if DO:
        lan = []
        for i in (2, 3, 4):
            ban_moi(f"Bản {i}", lambda: ghi_ban(str(i)))
            danh_dau()
            lan.append(do_gio(f"Bản có dấu, lần {i - 1}"))
        noi(f"Đường nhanh: {', '.join(f'{x:.1f}' for x in lan)} giây")
        ban_moi("Bản 5: chưa có dấu", lambda: ghi_ban("5"))
        noi(f"Đường chậm: {do_gio('Bản chưa có dấu'):.0f} giây")
        raise SystemExit
    assert len(cua_minh()["lenh"]) == 1 and not cua_minh()["canh"]

    def moi_ma_hong() -> None:
        ca_ban_dang_viet()
        pha("2x")
    ban_moi("Bản 2x: từ Zero.cmd cũ lên bản mới mở không được", moi_ma_hong)
    chuyen_hong("bản 2x", "1")
    noi(f"Zero.cmd trên đĩa lại là bản cũ: {'goto chay' in (MAY / 'Zero.cmd').read_text()}")

    def moi() -> None:
        ca_ban_dang_viet()
        ghi_ban("2")
    ban_moi("Bản 2: từ Zero.cmd cũ lên bản mới", moi)
    chuyen_tot("2")
    dung_kieu_moi("2")

    def doi_canh() -> None:
        ghi_ban("3")
        sua("zero/canh.py", "Người canh: {chu}", "Người canh bản 3: {chu}")
    ban_moi("Bản 3: đổi cả người canh", doi_canh)
    chuyen_tot("3")
    dung_kieu_moi("3")

    ban_moi("Bản 3x: qua bài kiểm mà không mở được", lambda: pha("3x"))
    chuyen_hong("bản 3x", "3")
    noi(f"Người canh đang dùng là của bản 3: {'Người canh bản 3' in (DU_LIEU / 'zero.log').read_text('utf-8')}")

    def pha_canh() -> None:
        ghi_ban("3y")
        sua("zero/canh.py", 'if __name__ == "__main__":\n', 'if __name__ == "__main__":\n    raise SystemExit(9)\n')
    ban_moi("Bản 3y: người canh không mở được", pha_canh)
    chuyen_hong("bản 3y", "3")
    dung_kieu_moi("3")

    ban_moi("Bản 4: trượt bài kiểm", lambda: (XA / "bai/test_lich.py").write_text("assert 0, 'cố ý trượt'\n", "utf-8"))
    r = kiem()
    noi(f"Kiểm bản 4: {r['viec']['loi'][:90]}")
    hong += [] if not r["viec"]["san"] and dang_chay() == "3" else ["bản 4"]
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
    hong += [] if "khong doc duoc so" in r["viec"]["loi"] and not r["viec"]["san"] and dang_chay() == "3" and con_du() else ["bản 5"]
except BaseException as e:
    if not isinstance(e, SystemExit) or e.code:  # `do` xong cũng thoát bằng SystemExit
        print((DU_LIEU / "zero.log").read_text("utf-8")[-5000:] if (DU_LIEU / "zero.log").exists() else "chưa có zero.log", cua_minh(), flush=True)
    raise
finally:
    for p in sum(cua_minh().values(), []):
        try:
            p.kill()
        except psutil.Error:
            pass
    time.sleep(1)
    kho_git.chay(["cmd", "/c", "rmdir", "/s", "/q", str(THU)], GOC, bo_loi=True)
noi("HỎNG: " + ", ".join(hong) if hong else "Đạt hết.")
