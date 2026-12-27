"""Trang Khách, trang Đơn và Ctrl K nhanh tới đâu khi tiệm đông khách: uv run --locked python dung/do_khach_dong.py <cổng trống> [--khach 3000] [--tin 30000] [--giu]
Tự mở một Zero ở thư mục tạm, ghi thẳng chừng đó khách, tin và đơn vào sổ, rồi đo từng đường (trung vị và lần chậm nhất của mười lần gọi, sau một lần gọi cho ấm), rồi mở trang bằng trình duyệt thật. Xong thì tắt đúng Zero đó và xoá thư mục. --giu: để Zero mở cho tới khi bấm Enter."""
import json
import os
import random
import secrets
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from zero import kho  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
so = lambda ten, md: int(sys.argv[sys.argv.index(ten) + 1]) if ten in sys.argv else md  # noqa: E731
CONG, KHACH, TIN, THU, MK = int(sys.argv[1]), so("--khach", 3000), so("--tin", 30_000), Path(tempfile.mkdtemp(prefix="zero-khach-dong-")), secrets.token_hex(8)
GOC = f"http://127.0.0.1:{CONG}"
HO, TEN = "Nguyễn Trần Lê Phạm Hoàng Võ Đặng Bùi Đỗ Hồ".split(), "Lan Hoa Bình Nam Vy Khoa Thảo Dũng Hạnh Minh Tú Quân My Phúc Trâm Đức".split()
CAU = ["muối mây lớn nhiu shop", "cho mình 2 bạc xỉu vừa giao 5 Lê Lai nha", "quán mở tới mấy giờ vậy em", "ok cảm ơn shop", "ship tới Trần Hưng Đạo được không", "chị lấy thêm 1 bánh su kem"]
DAP = ["Dạ Muối Mây cỡ lớn 45.000đ ạ", "Dạ em ghi lại rồi ạ, nhân viên sẽ xác nhận", "Dạ tiệm mở tới 22 giờ ạ", "Dạ em cảm ơn anh chị"]


def do_vao(b: str) -> None:
    kho.dat_goc(THU / "dl")
    r, nay = random.Random(7), datetime.now().astimezone()
    luc = lambda phut: (nay - timedelta(minutes=phut)).isoformat(timespec="seconds")  # noqa: E731
    kenh, khach, cuoc, tin, don = [("k0", "telegram", "Mây Telegram", "bot0", luc(0)), ("k1", "messenger", "Mây Fanpage", "bot0", luc(0)), ("k2", "zalo_bot", "Mây Zalo", "", luc(0))], [], [], [], []
    for i in range(KHACH):
        ma, moi = f"{i:06x}", (i + 1) * 9
        khach.append((f"kh{ma}", f"{r.choice(HO)} {r.choice(TEN)} {i}", f"09{r.randrange(10**8):08d}", "", f"{r.randrange(1, 200)} Lê Lai", luc(moi)))
        n = TIN // KHACH
        doi = i % 9 == 0
        for j in range(n):
            vai = "khach" if (n - j) % 2 == (1 if doi else 0) else "bot"
            tin.append((secrets.token_hex(6), f"c{ma}", vai, r.choice(CAU if vai == "khach" else DAP), f"n{j}", luc(moi + (n - 1 - j) * 3)))
        cuoc.append((f"c{ma}", f"k{i % 3}", f"u{i}", "rieng", f"kh{ma}", luc(moi) if doi else "", json.dumps(["khách quen"] if i % 20 == 0 else [], ensure_ascii=False), luc(moi)))
        if i % 5 == 0:
            nd = {"mon": [{"ten": "Muối Mây cỡ lớn", "sl": r.randrange(1, 5), "gia": 45000, "ghi": ""}], "luc": "3 giờ chiều mai", "ghi": "", "ten": khach[-1][1], "dien_thoai": khach[-1][2], "dia_chi": khach[-1][4], "phi": 0, "lay": False}
            don.append((secrets.token_hex(6), i // 5 + 1, "don", f"c{ma}", f"kh{ma}", f"k{i % 3}", json.dumps(nd, ensure_ascii=False), ("nhap", "chot", "bo")[i // 5 % 3], luc(moi)))
    with kho.mo(b) as con:
        con.execute("INSERT INTO bk_bot(ma, ten, chuyen_gia, che_do, luc) VALUES('bot0','Mây','','soan',?)", (luc(0),))
        con.executemany("INSERT INTO kh_kenh(ma, loai, ten, bot, luc, bat) VALUES(?,?,?,?,?,0)", kenh)
        con.executemany("INSERT INTO kh_khach(ma, ten, dien_thoai, email, dia_chi, luc) VALUES(?,?,?,?,?,?)", khach)
        con.executemany("INSERT INTO kh_tin(ma, cuoc, vai, chu, ngoai, luc) VALUES(?,?,?,?,?,?)", tin)
        con.executemany("INSERT INTO kh_cuoc(ma, kenh, ngoai, kieu, khach, cho_luc, nhan, luc) VALUES(?,?,?,?,?,?,?,?)", cuoc)
        con.executemany("INSERT INTO dk_don(ma, so, kieu, cuoc, khach, kenh, nd, trang_thai, luc) VALUES(?,?,?,?,?,?,?,?,?)", don)
        con.execute("UPDATE kh_cuoc SET doc_so=(SELECT max(so) FROM kh_tin WHERE cuoc=kh_cuoc.ma) WHERE rowid % 4 <> 0")
    print(f"Sổ thử: {len(khach)} khách, {len(tin)} tin, {len(don)} đơn.")
    kho.dong()


def do_duong(chu: httpx.Client) -> None:
    for ten, d in (("Danh sách khách", "/khach/cuoc"), ("Lọc chờ người", "/khach/cuoc?loc=cho"), ("Tìm bac xiu", "/khach/cuoc?tim=bac+xiu"), ("Tìm một người (Ctrl K)", "/khach/cuoc?tim=vy+2999"), ("Số ở thanh bên", "/khach/dem"), ("Một cuộc", "/khach/cuoc/c000001?xem_truoc=true"), ("Trang Đơn", "/don-khach"), ("Đơn, tất cả", "/don-khach?loc=")):
        ms = []
        for _ in range(11):
            t = time.perf_counter()
            r = chu.get("/api" + d)
            ms.append((time.perf_counter() - t) * 1000)
            r.raise_for_status()
        print(f"  {ten:26} trung vị {statistics.median(ms[1:]):7.0f} ms, chậm nhất {max(ms[1:]):7.0f} ms, {len(r.content) / 1024:.0f} KB")


def do_trang(chu: httpx.Client) -> None:
    with sync_playwright() as p:
        t = p.chromium.launch(channel="chrome")
        n = t.new_context(viewport={"width": 1440, "height": 900})
        n.add_cookies([{"name": c.name, "value": c.value, "url": GOC} for c in chu.cookies.jar])
        w = n.new_page()
        w.goto(f"{GOC}/#/tro-chuyen", wait_until="networkidle")
        for ten, dc, dau in (("Trang Khách", "#/khach", ".kh-dong"), ("Trang Đơn", "#/khach/don", ".kh-don, .kh-than .the-kinh")):
            ms = []
            for _ in range(5):
                w.evaluate("location.hash = '#/tro-chuyen'")
                w.wait_for_timeout(700)
                ms.append(w.evaluate("""([dc, dau]) => new Promise((xong) => { const t = performance.now(); location.hash = dc; const xem = () => document.querySelector(dau) ? requestAnimationFrame(() => xong(performance.now() - t)) : requestAnimationFrame(xem); xem(); })""", [dc, dau]))
            print(f"  {ten:26} thấy dòng đầu sau trung vị {statistics.median(ms):.0f} ms, chậm nhất {max(ms):.0f} ms")
        w.evaluate("location.hash = '#/khach'")
        w.wait_for_selector(".kh-dong")
        w.wait_for_timeout(800)
        w.hover(".kh-ds")
        w.evaluate("() => { window.__k = []; let t = performance.now(); const f = (n) => { __k.push(n - t); t = n; requestAnimationFrame(f); }; requestAnimationFrame(f); }")
        for _ in range(40):
            w.mouse.wheel(0, 160)
            w.wait_for_timeout(25)
        k = sorted(w.evaluate("__k.slice(1)"))
        print(f"  Cuộn danh sách: {w.locator('.kh-dong').count()} dòng, khung hình lâu nhất {k[-1]:.0f} ms, 95 phần trăm dưới {k[int(len(k) * 0.95)]:.0f} ms")
        t.close()


zero = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "dl"), "--cong", str(CONG), "--khong-mo"], cwd=Path(__file__).resolve().parent.parent, env={**os.environ, "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
CHU = httpx.Client(base_url=GOC, timeout=120, trust_env=False)
try:
    for _ in range(120):
        try:
            assert CHU.get("/api/toi").json().get("lan_dau"), "Cổng này đang có một Zero khác."
            break
        except httpx.HTTPError:
            time.sleep(0.5)
    bo_nao = CHU.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": MK, "ten_bo_nao": "Tiệm cà phê Mây"}).raise_for_status().json()["bo_nao"][0]["ma"]
    CHU.get("/api/khach/cuoc").raise_for_status()  # để Zero dựng xong bảng của sổ mới rồi mới ghi vào
    do_vao(bo_nao)
    do_duong(CHU)
    do_trang(CHU)
    if "--giu" in sys.argv:
        print(f"Mở {GOC}, đăng nhập Tâm, mật khẩu thử {MK}. Enter để tắt.", flush=True)
        input()
finally:
    zero.terminate()
    zero.wait(15)
    kho.dong()
    for _ in range(40):
        shutil.rmtree(THU, ignore_errors=True)
        if not THU.exists():
            break
        time.sleep(0.25)
