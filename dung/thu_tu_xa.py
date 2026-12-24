"""Thử trang Dùng từ xa và đăng nhập hai lớp bằng Chrome, không cần model: uv run python dung/thu_tu_xa.py <thư mục tạm mới tinh> <cổng trống> <thư mục ảnh>.
Tự mở một Zero riêng. Không mở máy này ra mạng: mạng nhà giả bằng 127.0.0.2 (chỉ máy này gọi được), Tailscale và cloudflared là chương trình giả."""
import asyncio
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.async_api import async_playwright

LON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LON))
sys.stdout.reconfigure(encoding="utf-8")
THU, CONG, ANH = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
GOC = f"http://127.0.0.1:{CONG}"
ANH.mkdir(parents=True, exist_ok=True)
MK = secrets.token_hex(8)
hong = []


def xem(ten: str, dat: bool, them: str = "") -> None:
    print("ĐẠT " if dat else "HỎNG", ten, them, flush=True)
    if not dat:
        hong.append(ten)


async def main() -> None:
    from zero.mang import tu_xa
    kb = THU / "kich_ban.json"
    kb.write_text(json.dumps({"status": {"BackendState": "Running", "Self": {"DNSName": "may.mang.ts.net."}}, "can_bat": True, "dong": []}), "utf-8")
    (THU / "gia").mkdir()
    ham = lambda ten: json.dumps([sys._base_executable, "-S", str(LON / "bai" / "duong_ham_gia.py"), ten])
    zero = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "du-lieu"), "--cong", CONG, "--khong-mo"], cwd=LON, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1",
                            "ZERO_IP_NHA": "127.0.0.2", "GIA_HAM": str(kb), "ZERO_TAILSCALE": ham("tailscale"), "ZERO_CLOUDFLARED": ham("cloudflared"), "ZERO_CLAUDE": json.dumps([sys._base_executable, "-S", str(LON / "bai" / "claude_gia.py")]), "GIA_SO": str(THU / "gia")})
    try:
        chu = httpx.Client(base_url=GOC, timeout=30)
        for _ in range(200):
            try:
                chu.get("/")
                break
            except httpx.HTTPError:
                time.sleep(0.1)
        assert chu.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": MK, "ten_bo_nao": "Nhà"}).is_success
        async with async_playwright() as pw:
            b = await pw.chromium.launch(channel="chrome", args=["--disable-gpu"])
            loi = []

            async def trang(goc: str, rong: int, cao: int, tong: str = "toi", vao: bool = True):
                x = await b.new_context(viewport={"width": rong, "height": cao})
                await x.add_init_script(f"localStorage.getItem('zero.tong') || localStorage.setItem('zero.tong','{tong}')")
                if vao:
                    await x.request.post(goc + "/api/dang-nhap", data={"ten": "Tâm", "mat_khau": MK})
                p = await x.new_page()
                p.on("console", lambda m: loi.append(m.text) if m.type == "error" else None)
                p.on("pageerror", lambda e: loi.append(str(e)))
                return p
            p = await trang(GOC, 1280, 860)
            await p.goto(GOC + "/#/tu-xa")
            await p.wait_for_selector(".tu-xa-the")
            await p.screenshot(path=ANH / "tu-xa-tat.png", full_page=True)
            the = lambda ten: p.locator(".tu-xa-the", has=p.locator("h2", has_text=ten))
            await the("Trong mạng nhà").get_by_role("button", name="Mở", exact=True).click()
            await p.wait_for_selector("text=Đã thông")
            nha = f"http://127.0.0.2:{CONG}"
            xem("Bấm Mở mạng nhà: hiện địa chỉ, mã QR, đã thông", await the("Trong mạng nhà").locator(".ma-qr").count() == 1 and nha in await the("Trong mạng nhà").inner_text())
            await the("Tailscale").get_by_role("button", name="Mở", exact=True).click()
            await p.wait_for_selector("text=Bật https ở Tailscale")
            xem("Tailscale chưa bật https: có nút tới đúng trang", True)
            await the("Tên miền riêng").locator("summary").click()
            await the("Tên miền riêng").locator("input[name=ten_mien]").fill("zero.vidu.com")
            await p.wait_for_timeout(6000)  # trang hỏi lại máy chủ vài lần: chữ đang gõ phải còn nguyên
            xem("Đang gõ tên miền thì chữ không bị xoá", await the("Tên miền riêng").locator("input[name=ten_mien]").input_value() == "zero.vidu.com")

            # điện thoại: bật mã sáu số ở máy, rồi vào từ ngoài
            await p.goto(GOC + "/#/cai-dat")
            await p.click("input[aria-label='Hỏi mã sáu số khi vào từ ngoài']")
            await p.wait_for_selector("dialog .ma-qr")
            await p.locator("dialog summary").click()
            khoa = (await p.locator("dialog code").inner_text()).replace(" ", "")
            await p.screenshot(path=ANH / "hai-lop.png")
            await p.fill("dialog input[name=ma]", tu_xa._ma_so(khoa, int(time.time() // 30)))
            await p.click("dialog button[type=submit]")
            await p.wait_for_selector("dialog", state="detached")
            d = await trang(nha, 375, 780, vao=False)
            await d.goto(nha)
            await d.fill("input[name=ten]", "Tâm")
            await d.fill("input[name=mat_khau]", MK)
            await d.click("button[type=submit]")
            await d.wait_for_selector("input[name=ma_so]:visible")
            await d.wait_for_selector(".bao.loi", state="detached")
            await d.screenshot(path=ANH / "cua-ma-so.png")
            await d.fill("input[name=ma_so]", tu_xa._ma_so(khoa, int(time.time() // 30)))
            await d.click("button[type=submit]")
            await d.wait_for_selector(".soan textarea")
            xem("Điện thoại vào từ ngoài: hỏi mã sáu số rồi mới cho vào", True)
            await d.goto(nha + "/#/cai-dat")
            await d.wait_for_selector("text=Thiết bị này")
            await d.locator("h2", has_text="Cài như ứng dụng").scroll_into_view_if_needed()
            await d.screenshot(path=ANH / "cai-dat-qua-http.png")

            await p.reload()
            await p.wait_for_selector("text=Mạng nhà")
            await p.locator("h2", has_text="Đăng nhập và thiết bị").evaluate("(e) => e.closest('section').scrollIntoView()")
            await p.screenshot(path=ANH / "thiet-bi.png")
            await p.locator("li", has_text="Mạng nhà").get_by_role("button").click()
            await p.wait_for_function("!document.body.innerText.includes('Mạng nhà')")
            await d.goto(nha + "/#/tro-chuyen")
            await d.reload()
            await d.wait_for_selector("input[name=mat_khau]")
            xem("Đăng xuất điện thoại từ máy ở nhà: điện thoại phải đăng nhập lại", True)

            for rong, cao in ((1280, 860), (375, 780)):
                for tong in ("toi", "sang"):
                    q = await trang(GOC, rong, cao, tong)
                    await q.goto(GOC + "/#/tu-xa")
                    await q.wait_for_selector(".tu-xa-the .ma-qr")
                    await q.locator(".tu-xa-the summary").nth(2).click()
                    await q.wait_for_timeout(400)
                    tran = await q.evaluate("document.documentElement.scrollWidth")
                    await q.evaluate("document.querySelector('.trang-cuon').style.overflow='visible'; for (const s of ['#goc','.than','.trang','body','html']) document.querySelectorAll(s).forEach((e) => { e.style.height='auto'; e.style.overflow='visible'; })")
                    await q.screenshot(path=ANH / f"tu-xa-{rong}-{tong}.png", full_page=True)
                    xem(f"Trang Dùng từ xa {rong} {tong} không tràn", tran <= rong, str(tran))
            await p.goto(GOC + "/#/tu-xa")
            await p.click("text=Tắt hết")
            await p.wait_for_selector("text=Zero đang chỉ mở được trên chính máy này.")
            try:
                httpx.get(nha, timeout=2)
                xem("Tắt hết: địa chỉ mạng nhà không vào được nữa", False)
            except httpx.HTTPError:
                xem("Tắt hết: địa chỉ mạng nhà không vào được nữa", True)
            loi = [e for e in loi if "status of 4" not in e]
            xem("Không có lỗi ở bảng điều khiển", not loi, str(loi[:3]))
            print("\nHỎNG: " + "; ".join(hong) if hong else "\nĐạt hết.", flush=True)
            zero.terminate()
            os._exit(bool(hong))
    finally:
        zero.terminate()


asyncio.run(main())
