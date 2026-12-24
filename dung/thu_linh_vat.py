"""Thử thật linh vật, văn phòng 3D, giao diện riêng: uv run python dung/thu_linh_vat.py <cổng trống> [thư mục ảnh]. Tự mở một Zero ở thư mục tạm mới, xong thì tắt đúng Zero đó.
Claude thật với một người không phải Chủ: đổi giao diện bằng lời, trả lại, nét mặt theo việc, chuyên gia sáng đèn trong văn phòng. Rồi đo giờ mở trang, sức máy lúc đứng yên, số hình mỗi giây.
Mở Chrome ẩn có dùng card đồ hoạ. Không câu nào nhờ gửi hay tìm ngoài thư mục làm việc."""
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
CONG, THU, MK = sys.argv[1], Path(tempfile.mkdtemp(prefix="zero-thu-")), secrets.token_hex(8)
ANH = Path(sys.argv[2]) if len(sys.argv) > 2 else None
U = f"http://127.0.0.1:{CONG}"
RIENG = ("linh_vat", "giao_dien", "van_phong")  # bỏ ba mảng này là có trang như trước
# Đếm khung có vẽ 3D: các lệnh vẽ sát nhau là cùng một khung
DEM = """(() => { window.__ve = []; const P = WebGL2RenderingContext.prototype, c = P.drawElements; P.drawElements = function (...a) { const t = performance.now(); if (!(t - (__ve.at(-1) || 0) < 4)) __ve.push(t); return c.apply(this, a); }; })()"""
hong = []


def dat(ten: str, dung, them="") -> None:
    print(("ĐẠT   " if dung else "HỎNG  ") + ten + (f": {them}" if them != "" else ""), flush=True)
    hong.extend([] if dung else [ten])


def giua(ds: list) -> float:
    return sorted(ds)[len(ds) // 2]


def mo() -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "du-lieu"), "--cong", CONG, "--khong-mo"], env={**os.environ, "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(THU)},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(300):
        try:
            httpx.get(U + "/api/toi")
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("Zero không mở được")


class Trang:
    """Một trang đã đăng nhập, gom lỗi console."""
    def __init__(self, b, rong=1280, cao=860, tong="toi", **them):
        self.x = b.new_context(viewport={"width": rong, "height": cao}, **them)
        assert self.x.request.post(U + "/api/dang-nhap", data={"ten": "Lan", "mat_khau": MK}).ok
        self.x.add_init_script(f"localStorage.getItem('zero.tong') || localStorage.setItem('zero.tong', '{tong}')")
        self.g, self.loi = self.x.new_page(), []
        self.g.on("console", lambda m: self.loi.append(m.text) if m.type == "error" else None)
        self.g.on("pageerror", lambda e: self.loi.append(str(e)))

    def di(self, duong: str, cho: str = ".lv"):
        self.g.goto(f"{U}/#/{duong}")
        self.g.wait_for_selector(cho, state="attached", timeout=20000)
        self.g.wait_for_timeout(900)
        return self.g

    def hoi(self, chu: str) -> str:
        n = self.g.locator(".tin.zero").count()
        self.g.fill(".soan textarea", chu)
        self.g.keyboard.press("Enter")
        self.g.wait_for_function("n => { const t = document.querySelectorAll('.tin.zero'); return t.length > n && t[t.length - 1].querySelector('.tin-nut'); }", arg=n, timeout=180000)
        return self.g.locator(".tin.zero").last.inner_text()

    def chup(self, ten: str) -> None:
        if ANH:
            ANH.mkdir(parents=True, exist_ok=True)
            self.g.screenshot(path=ANH / f"{ten}.png")


def thu_claude(b) -> None:
    t = Trang(b)
    g = t.di("tro-chuyen")
    tra = t.hoi("Đổi trang này sang tông sáng, màu xanh lá, chữ to lên một nấc.")
    d = t.x.request.get(U + "/api/giao-dien").json()
    dat("đổi bằng lời: máy chủ ghi đúng ba mục", (d.get("tong"), d.get("mau"), d.get("co")) == ("sang", "la", "lon"), d)
    dat("đổi bằng lời: trang đổi ngay", g.evaluate("[document.documentElement.dataset.theme, document.documentElement.dataset.mau, document.documentElement.dataset.co].join()") == "light,la,lon", tra.split("\n")[0][:120])
    t.chup("doi-bang-loi")
    g.click("text=Trả lại giao diện cũ")
    g.wait_for_timeout(600)
    dat("trả lại giao diện cũ", g.evaluate("document.documentElement.dataset.theme + (document.documentElement.dataset.mau || '')") == "dark")
    tra = t.hoi("Từ giờ tôi gọi bạn là Bông, ghi tên đó lên trang luôn.")
    dat("đặt tên riêng", "Bông" in g.inner_text(".hieu") and g.title().endswith("Bông"), tra.split("\n")[0][:120])
    dat("câu sau tự xưng tên mới", "Bông" in t.hoi("Bạn tên gì? Trả lời một câu."))
    dat("chat: không lỗi console", not t.loi, t.loi)
    t.x.close()


def thu_van_phong(b, ma_cg: str) -> None:
    xem, chat = Trang(b), Trang(b)
    v = xem.di("van-phong", ".vp-the")
    g = chat.di("tro-chuyen")
    g.fill(".soan textarea", "Nhờ chuyên gia Kế toán tính tổng 128 cộng 256 cộng 512 rồi nhân 3, giao hẳn cho người đó làm. Xong nói lại kết quả.")
    g.keyboard.press("Enter")
    mat = set()
    het = time.time() + 150
    thay = ""
    while time.time() < het:
        mat.add(g.evaluate("document.querySelector('.lv-nut').getAttribute('aria-label')"))
        dong = v.evaluate("[...document.querySelectorAll('.vp-the')].map(e => e.dataset.tt + '|' + e.innerText.replace(/\\n/g, ' '))")
        ke = [d for d in dong if "Kế toán" in d and not d.startswith("ranh")]
        if ke and not thay:
            thay = ke[0]
            xem.chup("van-phong-dang-lam")
        if g.locator(".tin.zero .tin-nut").count():
            break
        time.sleep(0.25)
    dat("văn phòng thấy Kế toán đang làm", thay, thay)
    dat("linh vật nói đúng việc đang làm", any("rảnh" not in m for m in mat), sorted(mat)[:4])
    dat("kết quả đúng", "2688" in g.locator(".tin.zero").last.inner_text().replace(".", ""))
    v.evaluate("document.querySelectorAll('.vp-ten')[1].click()")
    v.wait_for_timeout(1200)
    dat("bấm vào là mở phòng của người đó", "cg." + ma_cg in v.url, v.url)
    dat("văn phòng: không lỗi console", not xem.loi and not chat.loi, xem.loi + chat.loi)
    xem.x.close()
    chat.x.close()


def do_gio_mo(b, ht: str) -> None:
    """Từ lúc mở trang tới lúc thấy chữ của câu trả lời cuối, có và không có ba mảng này, xen kẽ nhau."""
    ra = {True: [], False: []}
    for i in range(16):
        co = i % 2 == 0
        t = Trang(b)
        if not co:
            t.g.route("**/api/mang", lambda r: r.fulfill(json={k: [d for d in ds if not any(m in d for m in RIENG)] for k, ds in r.fetch().json().items()}))
        t.g.add_init_script("new MutationObserver((_, o) => { if (document.querySelector('.tin.zero .van-ban')?.textContent) { window.__thay = performance.now(); o.disconnect(); } }).observe(document, { childList: true, subtree: true })")
        t.g.goto(f"{U}/#/tro-chuyen/{ht}")
        t.g.wait_for_function("window.__thay", timeout=20000)
        if i > 1:  # hai lần đầu Chrome còn khởi động
            ra[co].append(t.g.evaluate("__thay"))
        t.x.close()
    co, khong = giua(ra[True]), giua(ra[False])
    dat("trang chat mở không chậm quá 100 ms", co - khong < 100, f"có {co:.0f} ms, không có {khong:.0f} ms, chênh {co - khong:.0f} ms")


def do_suc_may(b, ht: str) -> None:
    ss = b.new_browser_cdp_session()

    def cpu(giay: float, lam=None) -> float:
        dem = lambda: {q["id"]: q["cpuTime"] for q in ss.send("SystemInfo.getProcessInfo")["processInfo"]}  # noqa: E731
        a, luc = dem(), time.perf_counter()
        lam(giay) if lam else time.sleep(giay)
        return sum(v - a.get(k, 0) for k, v in dem().items()) / (time.perf_counter() - luc) * 100

    yen = {}
    for co in (False, True):
        t = Trang(b)
        t.x.request.patch(U + "/api/giao-dien", data={"lv": "bat" if co else "tat"})
        t.g.add_init_script(DEM)
        g = t.di(f"tro-chuyen/{ht}", ".lv" if co else ".tin.zero")
        g.wait_for_timeout(2500)
        yen[co] = cpu(10)
        if co:
            dat("phần 3D chạy bằng card đồ hoạ", g.evaluate("!!document.querySelector('.lv-hinh') && !document.querySelector('.lv-phang')"))
            o = g.locator(".lv-nut").bounding_box()
            x, y = o["x"] + 14, o["y"] + o["height"] / 2
            g.mouse.move(x, y)
            g.wait_for_timeout(400)
            g.evaluate("__ve.length = 0")
            g.mouse.down()

            def keo(giay):
                luc = time.time()
                while (q := time.time() - luc) < giay:
                    g.mouse.move(x - 350 - 250 * abs((q * 1.6) % 2 - 1), y - 200 - 120 * abs((q * 1.1) % 2 - 1))
            keo(3)
            g.mouse.up()
            khung = g.evaluate("__ve.slice(5).map((t, i, l) => i ? t - l[i - 1] : 0).slice(1)")
            dat("kéo linh vật: từ 60 hình một giây", len(khung) / sum(khung) * 1000 >= 58, f"{len(khung) / sum(khung) * 1000:.0f} hình mỗi giây, khung chậm nhất trong 95% là {sorted(khung)[int(len(khung) * .95)]:.0f} ms")
        t.x.close()
    dat("linh vật đứng yên tốn dưới 5% một nhân", yen[True] - yen[False] < 5, f"trang có {yen[True]:.1f}%, không có {yen[False]:.1f}%, phần của linh vật {yen[True] - yen[False]:.1f}%")
    t = Trang(b)
    t.g.add_init_script(DEM)
    g = t.di("van-phong", ".vp-the")
    g.evaluate("__ve.length = 0")
    g.mouse.move(700, 450)
    g.mouse.down()
    for i in range(150):
        g.mouse.move(700 + 200 * abs((i / 40) % 2 - 1), 450)
        time.sleep(0.012)
    g.mouse.up()
    khung = g.evaluate("__ve.slice(5).map((t, i, l) => i ? t - l[i - 1] : 0).slice(1)")
    dat("xoay văn phòng: từ 60 hình một giây", len(khung) / sum(khung) * 1000 >= 58, f"{len(khung) / sum(khung) * 1000:.0f} hình mỗi giây")
    t.x.close()


def chup_het(b, ht: str) -> None:
    for rong, cao in ((1280, 860), (375, 780)):
        for tong in ("toi", "sang"):
            t = Trang(b, rong, cao, tong)
            tran = []
            for duong, cho in ((f"tro-chuyen/{ht}", ".lv"), ("van-phong", ".vp-the, .vp-ds li"), ("cai-dat", ".lv-chon")):
                t.di(duong, cho)
                t.chup(f"{duong.split('/')[0]}-{rong}-{tong}")
                if t.g.evaluate("document.documentElement.scrollWidth") > rong:
                    tran.append(duong)
            dat(f"{rong} {tong}: không tràn ngang, không lỗi console", not tran and not t.loi, tran + t.loi or "")
            t.x.close()


may = mo()
try:
    chu = httpx.Client(base_url=U, timeout=60)
    assert chu.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": MK, "ten_bo_nao": "Nhà"}).is_success
    chu.post("/api/nguoi", json={"ten": "Lan", "mat_khau": MK, "ten_bo_nao": "Cửa hàng"})
    lan = httpx.Client(base_url=U, timeout=180)
    nao = lan.post("/api/dang-nhap", json={"ten": "Lan", "mat_khau": MK}).json()["bo_nao"][0]["ma"]
    ma = [lan.post("/api/chuyen-gia", json={"ten": t, "mo_ta": m, "vai": v}).json()["ma"] for t, m, v in (("Kế toán", "Xem sổ, cộng trừ, tính thuế.", "Tính bằng công cụ, nêu phép tính."), ("Viết bài", "Viết bài bán hàng.", "Câu ngắn."),
                                                                                                                    ("Chăm khách", "Soạn câu trả lời khách.", "Lịch sự."), ("Kho hàng", "Đếm tồn.", "Nêu số lượng."))]
    ht = lan.post("/api/hoi-thoai").json()["ma"]
    tin = lan.post(f"/api/hoi-thoai/{ht}/tin", json={"chu": "Viết ba dòng về lợi ích của việc dọn bàn làm việc mỗi chiều.", "tep": []}).json()["tin_zero"]["ma"]
    with lan.stream("GET", f"/api/tin/{tin}/dong?tu=1") as r:
        for _ in r.iter_lines():
            pass
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--enable-gpu", "--ignore-gpu-blocklist"])
        thu_claude(b)
        lan.patch("/api/giao-dien", json={k: "" for k in lan.get("/api/giao-dien").json() if k != "anh"})
        thu_van_phong(b, ma[0])
        do_gio_mo(b, ht)
        do_suc_may(b, ht)
        chup_het(b, ht)
        b.close()
finally:
    may.terminate()
    may.wait(15)
    shutil.rmtree(THU, ignore_errors=True)
print("\nHỎNG: " + "; ".join(hong) if hong else "\nĐẠT HẾT")
sys.exit(bool(hong))
