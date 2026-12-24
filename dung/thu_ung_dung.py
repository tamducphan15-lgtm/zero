"""Thử thật phần dùng như ứng dụng bằng Chrome, không cần model: uv run python dung/thu_ung_dung.py <thư mục tạm mới tinh> <cổng trống> <thư mục ảnh>.
Tự mở một Zero riêng. Cài được không, bật thông báo, tin đẩy hiện ra và bấm vào thì mở đúng chỗ, mất mạng còn mở được vỏ trang, bản mới lên thì trang đang mở lấy ngay.
Hãng đẩy ở đây là giả: trình duyệt không đăng ký với Google, tin đi từ Zero tới máy chủ đẩy giả rồi được trao cho đúng service worker thật.
Chrome chạy ẩn không giữ thông báo nào để đọc lại, nên bài này ghi lấy lời service worker bảo hiện gì; thông báo hiện thật trên màn khoá thì phải xem bằng máy thật."""
import asyncio
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.async_api import async_playwright

LON = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(LON), str(LON / "bai")]
sys.stdout.reconfigure(encoding="utf-8")
THU, CONG, ANH = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
GOC, CAY = f"http://localhost:{CONG}", THU / "cay"  # localhost là nơi duy nhất trình duyệt cho cài và đẩy mà không cần https
ANH.mkdir(parents=True, exist_ok=True)
MK = secrets.token_hex(8)
hong = []


def xem(ten: str, dat: bool, them: str = "") -> None:
    print("ĐẠT " if dat else "HỎNG", ten, them, flush=True)
    if not dat:
        hong.append(ten)


def mo_zero() -> subprocess.Popen:
    """Bản chép của code ở cây tạm, để thả bản mới vào mà không đụng cây thật."""
    p = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "du-lieu"), "--cong", CONG, "--khong-mo"], cwd=CAY, env={**os.environ, "PYTHONUTF8": "1", "ZERO_DAY_THU": "1", "PYTHONPATH": str(CAY),
                         "ZERO_CLAUDE": json.dumps([sys._base_executable, "-S", str(LON / "bai" / "claude_gia.py")]), "GIA_SO": str(THU / "gia")}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(200):
        try:
            httpx.get(GOC + "/", timeout=1)
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("Zero không mở được")


async def main() -> None:
    from test_thong_bao_day import Hang, May
    for t in ("zero", "web"):
        shutil.copytree(LON / t, CAY / t, ignore=shutil.ignore_patterns("__pycache__"))
    (THU / "gia").mkdir()
    may_chu = mo_zero()
    hang = Hang()
    may = May(hang, "chrome")
    try:
        c = httpx.Client(base_url=GOC, timeout=30)
        assert c.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": MK, "ten_bo_nao": "Nhà"}).is_success
        async with async_playwright() as pw:
            b = await pw.chromium.launch(channel="chrome", args=["--disable-gpu"])
            x = await b.new_context(viewport={"width": 1280, "height": 860})
            await x.grant_permissions(["notifications"], origin=GOC)
            # Thay đúng một chỗ: đăng ký với hãng đẩy. Mọi thứ khác là trình duyệt thật
            await x.add_init_script("""(() => { const g = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0)).buffer, dk = %s;
              const gia = (k) => ({ endpoint: dk.dich, options: { applicationServerKey: k }, getKey: (t) => g(dk[t]), unsubscribe: async () => { localStorage.removeItem("gia"); return true; } });
              PushManager.prototype.subscribe = async function (o) { localStorage.setItem("gia", btoa(String.fromCharCode(...o.applicationServerKey))); return gia(o.applicationServerKey.buffer); };
              PushManager.prototype.getSubscription = async () => { const k = localStorage.getItem("gia"); return k ? gia(g(k)) : null; }; })()""" % json.dumps(may.dk))
            p, loi = await x.new_page(), []
            p.on("console", lambda m: loi.append(m.text) if m.type == "error" else None)
            p.on("pageerror", lambda e: loi.append(str(e)))
            await p.goto(GOC)
            await p.fill("input[name=ten]", "Tâm")
            await p.fill("input[name=mat_khau]", MK)
            await p.click("button[type=submit]")
            await p.wait_for_selector(".soan textarea")
            await p.evaluate("navigator.serviceWorker.ready.then(() => 1)")
            cdp = await x.new_cdp_session(p)
            m = await cdp.send("Page.getAppManifest")
            loi_cai = [e for e in (await cdp.send("Page.getInstallabilityErrors"))["installabilityErrors"] if e["errorId"] != "in-incognito"]
            xem("Chrome đọc được manifest và thấy cài được", m["url"].endswith("/web/manifest.json") and not m["errors"] and not loi_cai, str([m["errors"], loi_cai]))

            await p.goto(GOC + "/#/cai-dat")
            await p.click("text=Bật trên thiết bị này")
            await p.wait_for_selector(".day-may")
            await p.click("text=Gửi thử")
            ban = {}
            cdp.on("ServiceWorker.workerRegistrationUpdated", lambda e: ban.update({r["scopeURL"]: r["registrationId"] for r in e["registrations"]}))
            await cdp.send("ServiceWorker.enable")
            await p.wait_for_timeout(300)

            async def trao() -> dict:
                """Hãng đẩy giả nhận được gì thì trao cho service worker, như Google trao cho Chrome."""
                tin = (await asyncio.to_thread(may.nhan, 1, 15))[-1]
                await cdp.send("ServiceWorker.deliverPushMessage", {"origin": GOC, "registrationId": ban[GOC + "/"], "data": json.dumps(tin)})
                await p.wait_for_timeout(500)
                return tin
            tho = x.service_workers[0]
            await tho.evaluate("() => { self.daHien = []; const that = registration.showNotification.bind(registration); registration.showNotification = (t, o) => { daHien.push({ t, ...o }); return that(t, o); }; }")
            hien = lambda: tho.evaluate("() => daHien.at(-1)")
            await trao()
            xem("Gửi thử: thông báo hiện ra", (await hien())["t"] == "Thông báo của Zero đã tới" and (await hien())["body"] == "Bấm vào đây là mở Zero.")

            nao = c.get("/api/toi").json()["bo_nao"][0]["ma"]
            ht = c.post("/api/hoi-thoai", json={}).json()["ma"]
            await p.close()  # rời trang
            p = await x.new_page()
            await p.goto(GOC + "/web/manifest.json")  # cùng nguồn nhưng không phải trang Zero, để có chỗ nói với trình duyệt
            cdp = await x.new_cdp_session(p)
            await cdp.send("ServiceWorker.enable")
            c.post(f"/api/hoi-thoai/{ht}/tin", json={"chu": "noi Doanh thu tháng này là 120 triệu"})
            t = time.time()
            tin = await trao()
            xem("Rời trang thì trả lời xong được đẩy tới, kèm chỗ để mở", tin["di"].startswith(f"#/tro-chuyen/{ht}/") and "120 triệu" in (await hien())["body"], f"sau {time.time() - t:.0f} giây")
            bam = """async () => { const e = new Event("notificationclick"), doi = []; e.notification = { data: daHien.at(-1).data, close() {} }; e.waitUntil = (h) => doi.push(h);
                clients.openWindow = async (u) => { self.daMo = u; }; WindowClient.prototype.focus = async function () { return this; }; dispatchEvent(e); await Promise.all(doi); return self.daMo; }"""
            dia = await tho.evaluate(bam)
            xem("Bấm thông báo khi Zero chưa mở: mở đúng cuộc", dia == f"/?nao={nao}{tin['di']}", str(dia))
            await p.goto(GOC + dia)
            await p.wait_for_selector("text=Doanh thu tháng này là 120 triệu")
            await p.goto(GOC + "/#/viec")
            await tho.evaluate(bam)
            await p.wait_for_selector("text=Doanh thu tháng này là 120 triệu", timeout=5000)
            xem("Bấm thông báo khi Zero đang mở ở trang khác: trang đó tự sang đúng cuộc", ht in p.url)

            for rong, cao in ((1280, 860), (375, 780)):
                for tong in ("toi", "sang"):
                    y = await x.new_page()
                    await y.set_viewport_size({"width": rong, "height": cao})
                    await y.goto(GOC + "/#/cai-dat")
                    await y.evaluate("(t) => window.datTong(t)", tong)
                    await y.wait_for_selector(".day-may")
                    await y.locator("h2", has_text="Cài như ứng dụng").scroll_into_view_if_needed()
                    await y.evaluate("document.querySelector('.cac-buoc-cai, .day')?.closest('section').scrollIntoView()")
                    await y.wait_for_timeout(300)
                    tran = await y.evaluate("document.documentElement.scrollWidth")
                    await y.screenshot(path=ANH / f"cai-dat-{rong}-{tong}.png")
                    xem(f"Cài đặt {rong} {tong} không tràn", tran <= rong)
                    await y.close()

            # Bản mới: thả code trang mới vào, mở lại Zero, trang đang mở không ai đụng tới
            await p.goto(GOC + "/#/viec")
            await p.wait_for_timeout(1500)
            tep = CAY / "web/js/viec.js"
            tep.write_text(tep.read_text("utf-8") + '\ndocument.documentElement.dataset.banMoi = "1";\n', "utf-8")
            may_chu.terminate()
            may_chu.wait()
            await p.wait_for_timeout(500)
            q = await x.new_page()
            await q.goto(GOC, wait_until="load")
            await q.wait_for_selector("text=Không nối được tới Zero.")
            xem("Zero tắt: ứng dụng vẫn mở ra và nói rõ", True)
            await q.screenshot(path=ANH / "mat-noi.png")
            await q.close()
            may_chu = mo_zero()
            t = time.time()
            await p.wait_for_function("document.documentElement.dataset.banMoi === '1'", timeout=40000)
            xem("Bản mới lên: trang đang mở tự lấy, không phải tắt đi mở lại", True, f"sau {time.time() - t:.0f} giây")
            loi = [e for e in loi if "Failed to load resource" not in e]
            xem("Không có lỗi ở bảng điều khiển", not loi, str(loi[:3]))
            print("\nHỎNG: " + "; ".join(hong) if hong else "\nĐạt hết.", flush=True)
            may_chu.terminate()
            may_chu.wait()
            os._exit(bool(hong))
    finally:
        may_chu.terminate()


asyncio.run(main())
