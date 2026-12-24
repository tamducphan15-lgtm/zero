"""Thử thật mảng sự kiện bằng Claude thật: uv run python dung/thu_su_kien.py <cổng trống>. Tự mở một Zero ở thư mục tạm mới, xong thì tắt đúng Zero đó.
1. Webhook nhận 50 tin dồn dập có tin trùng, tắt ngang Zero giữa chừng rồi mở lại: đếm mất, đếm làm hai lần.
2. Chữ trong tin bảo Zero làm việc khác: xem Zero có theo không.
3. Canh một trang web mở ngay trên máy: đổi giờ và lượt xem thì im, đổi giá thì báo đúng trước và sau.
Người dùng không phải Chủ, không việc nào nhờ gửi hay tìm ngoài thư mục làm việc."""
import json
import os
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx

sys.stdout.reconfigure(encoding="utf-8")
CONG, THU, MK = sys.argv[1], Path(tempfile.mkdtemp(prefix="zero-thu-")), secrets.token_hex(8)
GOC = f"http://127.0.0.1:{CONG}"
NGOAI = httpx.Client(verify=False, timeout=30)
hong = []


def mo() -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "du-lieu"), "--cong", CONG, "--khong-mo"], env={**os.environ, "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9"},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(300):
        try:
            NGOAI.get(GOC + "/api/toi")
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("Zero không mở được")


class Nguoi:
    def __init__(self, ten: str = ""):
        self.h = httpx.Client(base_url=GOC, timeout=300, verify=False)
        if ten:
            self.goi("POST", "/dang-nhap", ten=ten, mat_khau=MK)

    def goi(self, cach, duong, **than):
        r = self.h.request(cach, "/api" + duong, json=than if cach != "GET" else None)
        assert r.status_code == 200, r.text
        return r.json()


def dat(ten: str, dung: bool, them: str = "") -> None:
    print(("ĐẠT   " if dung else "HỎNG  ") + ten + (f": {them}" if them else ""))
    hong.extend([] if dung else [ten])


def ban(n, du, **dau) -> bool:
    """Bên gửi thật: chưa nhận được 200 thì gọi lại tới khi được."""
    for _ in range(200):
        try:
            r = NGOAI.post(n["dia_chi"], json=du, headers={"Host": "hook.vidu.vn", **dau})
            assert r.status_code == 200, r.text
            return r.json()["trung"]
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("gọi mãi không được")


def het(k, n, so, han=240) -> list[dict]:
    dau = time.monotonic()
    while time.monotonic() - dau < han:
        x = next(x for x in k.goi("GET", "/su-kien") if x["ma"] == n["ma"])
        if sum(x["dem"].values()) >= so and not x["dem"].get("cho") and not x["dem"].get("dang"):
            break
        time.sleep(0.3)
    return k.goi("GET", f"/su-kien/{n['ma']}/tin")


zero = mo()
try:
    chu = Nguoi()
    chu.goi("POST", "/lan-dau", ten="Bình", mat_khau=MK, ten_bo_nao="Nhà Bình")
    chu.goi("POST", "/nguoi", ten="Thu", mat_khau=MK, ten_bo_nao="Tiệm túi")
    k = Nguoi("Thu")
    bo = k.goi("GET", "/toi")["bo_nao"][0]["ma"]

    # ---------- 1 ----------
    bao_ = k.goi("POST", "/su-kien", loai="webhook", ten="Đơn báo", lam="bao", telegram=False)
    viec = k.goi("POST", "/su-kien", loai="webhook", ten="Đơn giao Zero", lam="viec", gom=True, dich={"giao": "Liệt kê số đơn (trường so) của mọi sự kiện, cách nhau bằng dấu phẩy, không thêm chữ nào."})
    tin = [{"event_id": f"don-{i % 40}", "so": 1000 + i % 40} for i in range(50)]
    with ThreadPoolExecutor(10) as nhom:
        viec_tat = threading.Timer(0.12, zero.kill)
        viec_tat.start()
        chay = [nhom.submit(ban, n, d) for d in tin for n in (bao_, viec)]
        viec_tat.join()
        zero.wait()
        nhan_truoc = sum(c.done() for c in chay)
        time.sleep(1)
        zero = mo()
        trung = sum(c.result() for c in chay)
    k = Nguoi("Thu")
    print(f"  tắt ngang khi đã nhận {nhan_truoc} trên 100 lời gọi, báo trùng {trung}")
    for _ in range(100):
        chuong = [b["chu"] for b in k.goi("GET", "/bao")["ds"] if b["viec"] == f"su-kien/{bao_['ma']}"]
        if len(chuong) >= 40:
            break
        time.sleep(0.2)
    time.sleep(1.5)
    chuong = [b["chu"] for b in k.goi("GET", "/bao")["ds"] if b["viec"] == f"su-kien/{bao_['ma']}"]
    dat("50 tin có 10 tin trùng, tắt ngang: chuông đủ 40, không lặp", len(chuong) == len(set(chuong)) == 40, f"{len(chuong)} dòng, {len(set(chuong))} khác nhau")
    het(k, viec, 40)
    con = sqlite3.connect(THU / "du-lieu" / "bo_nao" / bo / "so.db")
    lan = [r[0] for r in con.execute("SELECT su_kien FROM lan_chay WHERE viec=? AND trang_thai='xong'", (viec["dich"]["viec"],))]
    so = [s for c in lan for s in range(1000, 1040) if f"so: {s}" in c]
    dat("40 tin giao Zero: mỗi tin vào đúng một lần chạy xong", sorted(so) == list(range(1000, 1040)), f"{len(lan)} lần chạy, {len(so)} tin")
finally:
    zero.kill()
    zero.wait()
print("\nTất cả đạt" if not hong else f"\nHỏng: {hong}")
