"""Thử thật phần chia sẻ trên một Zero đang mở ở máy này: uv run python dung/thu_chia_se.py <cổng> <thư mục tạm mới tinh mà Zero đó đang dùng> <thư mục ảnh>.
Chia sẻ một ghi chú có ảnh, một Excel, một trang HTML có tệp dữ liệu cạnh nó và một cuộc chat với Claude thật; mở bằng trình duyệt chưa đăng nhập ở hai cỡ, hai tông; tìm cách lấy tệp khác; thu hồi rồi mở lại.
Người hỏi không phải Chủ, không câu nào nhờ gửi hay tìm ngoài thư mục làm việc."""
import asyncio
import json
import os
import secrets
import sys
import time
from pathlib import Path

import httpx
import openpyxl
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
GOC, THU, ANH = f"http://127.0.0.1:{sys.argv[1]}", Path(sys.argv[2]), Path(sys.argv[3])
ANH.mkdir(parents=True, exist_ok=True)
MK = secrets.token_hex(8)
(THU / "mat-khau-thu.txt").write_text(MK)
hong = []


def xem(ten: str, dat: bool, them: str = "") -> None:
    print("ĐẠT " if dat else "HỎNG", ten, them)
    if not dat:
        hong.append(ten)


def tep_mau(goc: Path) -> None:
    (goc / "Kế hoạch" / "anh").mkdir(parents=True)
    a = Image.new("RGB", (900, 420), "#ffe9dc")
    ImageDraw.Draw(a).rounded_rectangle((60, 60, 840, 360), 30, fill="#ff7a3c")
    a.save(goc / "Kế hoạch" / "anh" / "quay hang.png")
    Image.new("RGB", (300, 200), "#7c3aed").save(goc / "Kế hoạch" / "anh" / "anh-rieng.png")
    (goc / "Kế hoạch" / "Mở quầy Tết.md").write_text(
        "# Mở quầy Tết\n\nQuầy ở **sảnh A**, mở từ 15/01 tới 10/02.\n\n![Quầy hàng](<anh/quay hang.png>)\n\n| Món | Số lượng | Giá |\n|---|--:|--:|\n| Túi da | 40 | 1.250.000đ |\n| Túi vải | 120 | 320.000đ |\n\n"
        "- [x] Đặt cọc sảnh\n- [ ] In bảng giá\n\nXem thêm [[Lương nhân viên]] và [bảng lương](../Bí mật/luong.txt).\n", "utf-8")
    (goc / "Bí mật").mkdir()
    (goc / "Bí mật" / "luong.txt").write_text("LUONG-RIENG", "utf-8")
    w = openpyxl.Workbook()
    s = w.active
    s.title = "Báo giá"
    s.append(["Mã", "Tên hàng", "Số lượng", "Đơn giá", "Thành tiền"])
    for i in range(1, 41):
        s.append([f"TM{i:03}", f"Túi mẫu {i}", i, 125000 + i * 1000, i * (125000 + i * 1000)])
    for d in s.iter_rows(min_row=2, min_col=4, max_col=5):
        for o in d:
            o.number_format = "#,##0"
    w.create_sheet("Ghi chú").append(["Giá chưa gồm VAT"])
    w.save(goc / "bao-gia.xlsx")
    (goc / "Trang doanh thu").mkdir()
    (goc / "Trang doanh thu" / "du-lieu.json").write_text(json.dumps({"Tháng 10": 82, "Tháng 11": 95, "Tháng 12": 140}, ensure_ascii=False), "utf-8")
    (goc / "Trang doanh thu" / "index.html").write_text("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><style>body{font:16px sans-serif;margin:24px}.c{background:#ff7a3c;color:#1a1400;margin:8px 0;padding:8px;border-radius:6px}</style>
<h1>Doanh thu quý 4</h1><div id=o>đang đọc</div><p id=p></p><script type=module>
const d = await (await fetch("./du-lieu.json")).json(); o.replaceChildren(...Object.entries(d).map(([k, v]) => Object.assign(document.createElement("div"), { className: "c", textContent: k + ": " + v + " triệu", style: "width:" + v / 1.5 + "%" })));
const thu = ["../Bí mật/luong.txt", "../../Bí mật/luong.txt", "/api/toi", "/api/tep?duong_dan=bao-gia.xlsx", "file:///D:/"], ra = [];
for (const t of thu) { try { const r = await fetch(t); ra.push(r.status); } catch { ra.push("chặn"); } }
p.textContent = "Thử đọc chỗ khác: " + ra.join(", "); p.dataset.xong = 1;</script>""", "utf-8")


async def main() -> None:
    chu = httpx.Client(base_url=GOC, timeout=60)
    assert chu.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": MK, "ten_bo_nao": "Nhà"}).is_success
    assert chu.post("/api/nguoi", json={"ten": "Nhi", "mat_khau": MK, "ten_bo_nao": "Cửa hàng"}).is_success
    nhi = httpx.Client(base_url=GOC, timeout=120)
    bo = nhi.post("/api/dang-nhap", json={"ten": "Nhi", "mat_khau": MK}).json()["bo_nao"][0]["ma"]
    goc = THU / "bo_nao" / bo / "tep"
    tep_mau(goc)

    def tao(**than) -> dict:
        r = nhi.post("/api/chia-se", json=than)
        assert r.is_success, r.text
        return r.json()

    def hoi(chu_: str, ht: str = "", bam: bool | None = None) -> tuple[str, dict, list]:
        ht = ht or nhi.post("/api/hoi-thoai").json()["ma"]
        tin, the = nhi.post(f"/api/hoi-thoai/{ht}/tin", json={"chu": chu_}).json()["tin_zero"]["ma"], []
        with nhi.stream("GET", f"/api/tin/{tin}/dong", timeout=300) as r:
            for d in r.iter_lines():
                sk = json.loads(d)
                if sk["kieu"] == "the" and sk["the"]["trang_thai"] == "cho":
                    the.append(sk["the"]["nhan"])
                    nhi.post(f"/api/the/{sk['the']['ma']}", json={"dong_y": bool(bam)})
        return ht, sk["tin"], the

    t0 = time.time()
    ht, tin, _ = await asyncio.to_thread(hoi, "Đọc bao-gia.xlsx rồi cho tôi biết tổng thành tiền, và ghi ba mã có thành tiền cao nhất thành ghi chú ba-ma-cao-nhat.md. Trong câu trả lời nhắc tên hai tệp bằng liên kết.")
    print(f"     chat thật {time.time() - t0:.0f} giây: {tin['chu'][:160]!r}")
    lk = {"ghi-chu": tao(duong="Kế hoạch/Mở quầy Tết.md", dia_chi="Mở quầy Tết"), "excel": tao(duong="bao-gia.xlsx", mat_khau="mua xuan"), "html": tao(duong="Trang doanh thu/index.html", ten="Doanh thu quý 4"), "chat": tao(tin=tin["ma"], het_cuoc=False)}
    xem("Địa chỉ tự đặt", lk["ghi-chu"]["url"].endswith("/s/mo-quay-tet"))

    async def mot(b, rong, cao, tong):
        x = await b.new_context(viewport={"width": rong, "height": cao}, color_scheme="light" if tong == "sang" else "dark")
        for ten, c in lk.items():
            p, loi = await x.new_page(), []
            p.on("console", lambda m: loi.append(m.text) if m.type == "error" and "du-lieu" not in m.text else None)
            p.on("pageerror", lambda e: loi.append(str(e)))
            t = time.time()
            await p.goto(GOC + "/s/" + c["dia_chi"], timeout=60000)
            if ten == "excel":
                await p.fill("input", "mua xuan")
                await p.click("button[type=submit]")
            await p.wait_for_selector(".tep-than > *")
            ms = (time.time() - t) * 1000
            if ten == "ghi-chu":
                await p.wait_for_function("document.querySelector('.tep-than img')?.naturalWidth === 900")
                xem(f"Ghi chú {rong} {tong}: ảnh hiện, liên kết tới tệp riêng chỉ còn chữ", await p.locator(".noi-wiki, .nut-tep").count() == 0)
            if ten == "excel":
                xem(f"Excel {rong} {tong}", "Túi mẫu 40" in await p.inner_text(".tep-bang") and await p.locator(".tep-the-trang button").count() == 2)
            if ten == "html":
                f = p.frame_locator("iframe")
                await f.locator("#p[data-xong]").wait_for()
                chu_p = await f.locator("#p").inner_text()
                xem(f"HTML {rong} {tong}: đọc được tệp cạnh, không đọc được chỗ khác", await f.locator(".c").count() == 3 and "200" not in chu_p, chu_p)
                loi = [e for e in loi if "40" not in e and "file:" not in e and "CORS" not in e and "ERR_FAILED" not in e]  # lỗi do chính trang cố đọc chỗ khác
            if ten == "chat":
                than = await p.inner_text(".chung-chat")
                xem(f"Chat {rong} {tong}: có hỏi, có đáp, không có bước", await p.locator(".tin").count() == 2 and await p.locator(".cac-buoc").count() == 0 and str(THU) not in than and "mcp__" not in than)
            tran = await p.evaluate("document.documentElement.scrollWidth")
            xem(f"{ten} {rong} {tong} vẽ xong", tran <= rong and not loi, f"{ms:.0f} ms {loi[:2]}")
            await p.wait_for_timeout(300)
            await p.screenshot(path=ANH / f"xem-{ten}-{rong}-{tong}.png")
            if ten == "chat" and await p.locator(".nut-tep").count():
                await p.locator(".nut-tep").first.click()
                await p.wait_for_selector(".chung-dau a[href='#']")
                await p.wait_for_timeout(400)
                await p.screenshot(path=ANH / f"xem-chat-tep-{rong}-{tong}.png")
            await p.close()
        await x.close()

    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="chrome", args=["--disable-gpu"])
        await asyncio.gather(*(mot(b, r, c, t) for r, c in ((1280, 860), (375, 780)) for t in ("toi", "sang")))

        la = httpx.Client(base_url=GOC, timeout=20)
        dia = "/s/mo-quay-tet/mo"
        for duong in ("Bí mật/luong.txt", "../Bí mật/luong.txt", "Kế hoạch/../Bí mật/luong.txt", "Kế hoạch/anh/anh-rieng.png", "..%2f..%2fso.db", "C:/Windows/win.ini", "Kế hoạch/Mở quầy Tết.md/../../bao-gia.xlsx", "bao-gia.xlsx", "Kế hoạch", ""):
            ma = [la.get(f"{dia}/tep/{duong}").status_code, la.get(f"{dia}/api/tep/mo", params={"duong": duong}).status_code]
            xem(f"Không lấy được {duong or '(trống)'} qua liên kết của ghi chú", all(m >= 400 for m in ma), str(ma))
        xem("Excel có mật khẩu: đoán khoá không được", la.get(f"/s/{lk['excel']['dia_chi']}/mo/noi-dung").status_code == 403)
        xem("Đường thường vẫn đòi đăng nhập", la.get("/api/chia-se").status_code == 401 and la.get("/api/tep?duong_dan=bao-gia.xlsx").status_code == 401)
        (goc / "Kế hoạch" / "Mở quầy Tết.md").write_text("# Bản mới của ghi chú", "utf-8")
        xem("Bản đang sống: sửa tệp thì người xem thấy ngay", "Bản mới" in la.get(dia + "/noi-dung").text)

        x = await b.new_context(viewport={"width": 1280, "height": 860})
        p = await x.new_page()
        await p.goto(GOC + "/s/mo-quay-tet")
        await p.wait_for_selector(".tep-than h1, .tep-than h3")
        xem("Lượt xem được đếm", next(c for c in nhi.get("/api/chia-se").json()["ds"] if c["dia_chi"] == "mo-quay-tet")["luot_xem"] == 6)
        nhi.patch("/api/chia-se/" + lk["ghi-chu"]["ma"], json={"bat": False})
        t = time.time()
        xem("Thu hồi: tệp hết mở được ngay", la.get(dia + "/noi-dung").status_code == 410 and la.get(dia + "/tep/Kế hoạch/Mở quầy Tết.md").status_code == 410)
        await p.wait_for_selector("text=Liên kết này đã tắt", timeout=25000)
        xem("Trang người ta đang mở cũng tự đóng", True, f"sau {time.time() - t:.0f} giây")
        await p.reload()
        await p.wait_for_selector("text=Liên kết này đã tắt")
        await p.screenshot(path=ANH / "xem-da-tat.png")

        # Bằng lời, và các trang phía người tạo
        _, tin2, the = await asyncio.to_thread(hoi, "Lấy link chia sẻ tệp bao-gia.xlsx cho khách xem trong 7 ngày nhé.", ht, True)
        xem("Tạo bằng lời: có thẻ bấm, trả về địa chỉ", len(the) == 1 and "/s/" in tin2["chu"], f"{the} · {tin2['chu'][:300]!r}")
        moi = nhi.get("/api/chia-se").json()["ds"][0]
        _, tin3, _ = await asyncio.to_thread(hoi, "Thôi thu hồi link đó đi.", ht, True)
        xem("Thu hồi bằng lời", la.get(f"/s/{moi['dia_chi']}").status_code == 410, tin3["chu"][:200])
        for rong, cao in ((1280, 860), (375, 780)):
            for tong in ("toi", "sang"):
                y = await b.new_context(viewport={"width": rong, "height": cao})
                await y.add_init_script(f"localStorage.setItem('zero.tong','{tong}')")
                await y.request.post(GOC + "/api/dang-nhap", data={"ten": "Nhi", "mat_khau": MK})
                p, loi = await y.new_page(), []
                p.on("console", lambda m: loi.append(m.text) if m.type == "error" else None)
                p.on("pageerror", lambda e: loi.append(str(e)))
                await p.goto(GOC + "/#/chia-se")
                await p.wait_for_selector(".chia-the")
                await p.screenshot(path=ANH / f"trang-chia-se-{rong}-{tong}.png")
                tran = await p.evaluate("document.documentElement.scrollWidth")
                await p.goto(GOC + "/#/tep/bao-gia.xlsx")
                await p.click("button[aria-label='Tuỳ chọn cho tệp này']")
                await p.click("text=Chia sẻ bằng liên kết")
                await p.click("dialog summary")
                await p.wait_for_timeout(300)
                await p.screenshot(path=ANH / f"hop-tao-{rong}-{tong}.png")
                await p.click("dialog button[type=submit]")
                await p.click("dialog >> text=Mã QR")
                await p.wait_for_selector(".ma-qr")
                await p.wait_for_timeout(300)
                await p.screenshot(path=ANH / f"qr-{rong}-{tong}.png")
                xem(f"Trang tạo và danh sách {rong} {tong}", tran <= rong and not loi, str(loi[:2]))
                await y.close()
        print("\nHỎNG: " + "; ".join(hong) if hong else "\nĐạt hết.", flush=True)
        os._exit(bool(hong))  # Chrome ở máy này đóng êm mất từ nửa phút tới vài phút; thoát thẳng thì Playwright tự dọn nó


asyncio.run(main())
