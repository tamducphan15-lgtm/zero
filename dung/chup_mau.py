"""Chụp mọi trang của Zero đã có dữ liệu mẫu: uv run --locked python dung/chup_mau.py <cổng> <thư mục ảnh> [chữ trong địa chỉ trang ...]
Đăng nhập là Tâm, ba cỡ màn hình, tông tối và tông sáng. Mỗi cỡ một tấm ghép `tam-<cỡ>.png`, mỗi trang hai ô: tối bên trái, sáng bên phải; ảnh rời nằm cạnh đó, tên `<cỡ>-<tông>-<trang>.png`.
In từng trang: điểm xô lệch bố cục (CLS, trên 0,1 là thấy giật), số điểm ảnh tràn ngang, lỗi console. Có lỗi hay tràn thì mã thoát là 1.
Thêm chữ ở cuối thì chỉ chụp các trang có chữ đó trong địa chỉ, ví dụ: khach viec."""
import asyncio
import sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from du_lieu_mau import CHU, MAT_KHAU  # noqa: E402

CO = {"to": (1920, 1080, 480), "vua": (1280, 800, 480), "nho": (390, 844, 260)}  # rộng, cao, bề ngang mỗi ô trong tấm ghép
DOI_MOT, MOT_LUC = 700, 4  # mili giây đợi trang đứng yên, số trang mở cùng lúc
DOI_LAU = {"van-phong": 5000, "do-thi": 9000, "code-mo": 2000}  # cảnh 3D, phim dựng đồ thị, và git đọc thay đổi cần chừng này mới hiện đủ
DO = """window.__xo = 0; new PerformanceObserver((d) => { for (const e of d.getEntries()) if (!e.hadRecentInput) window.__xo += e.value; }).observe({ type: "layout-shift", buffered: true });"""
TRAN = "Math.max(document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll('.trang-cot, .trang')].map((e) => e.scrollWidth - e.clientWidth))"


async def cac_trang(yc) -> list[tuple[str, str]]:
    """(tên, địa chỉ): các trang, các thẻ con, và một mục đang mở của mỗi trang có mục."""
    async def lay(d: str):
        r = await yc.get("/api" + d)
        assert r.ok, f"{d}: {r.status}"
        return await r.json()
    dau = lambda ds, dk=lambda x: True: next(x["ma"] for x in ds if dk(x))  # noqa: E731
    cuoc, khach, team = await lay("/hoi-thoai"), (await lay("/khach/cuoc"))["ds"], (await lay("/team"))["ds"]
    chinh = ["tro-chuyen", "cac-cuoc", "viec", "quy-trinh", "su-kien", "cua-toi", "chuyen-gia", "van-phong", "team", "khach", "khach/don", "khach/bot", "khach/kenh", "khach/so-lieu", "wiki", "do-thi", "tep", "tri-nho", "bai-hoc", "chia-se",
             "ky-nang", "kho-zero", "ung-dung", "ra-cong-cu", "code", "model", "chi-phi", "chat-luong", "may-nay", "cai-dat", "giong-noi", "sao-luu", "tu-xa", "cap-nhat", "nguoi", "bo-nao"]
    return [(t.replace("/", "-"), t) for t in chinh] + [
        ("cuoc-dai", "tro-chuyen/" + dau(cuoc, lambda c: "Đà Lạt" in c["ten"])), ("cuoc-the", "tro-chuyen/" + dau(cuoc, lambda c: c["ten"] == "Bảng giá Tết")), ("du-an-mo", "du-an/" + dau((await lay("/du-an"))["ds"], lambda d: "Đà Lạt" in d["ten"])),
        ("khach-mo", "khach/" + dau(khach, lambda k: k["don_cho"])), ("chuyen-gia-mo", "chuyen-gia/" + dau((await lay("/chuyen-gia"))["ds"])), ("team-mo", "team/" + dau(team, lambda t: t["can"])), ("quy-trinh-mo", "quy-trinh/" + dau(await lay("/quy-trinh"), lambda q: q["so_lan"])),
        ("wiki-mo", "wiki/" + quote("Wiki/Công thức/Pha phin chuẩn.md", safe="")), ("tep-mo", "tep/" + quote("Kế toán", safe="")), ("ky-nang-mo", "ky-nang/" + dau((await lay("/ky-nang"))["ky_nang"])), ("code-mo", "code/" + dau((await lay("/ma-nguon"))["phien"]))] + [
        (f"cuoc-{i}", "tro-chuyen/" + c["ma"]) for i, c in enumerate([c for c in cuoc if not c["ghim"]][:6], 1)]  # có hỏi model thật thì sáu cuộc mới nhất chính là các câu đó


async def mot_co(b, goc: str, anh: Path, co: str, tong: str, chon: list[str], nhom: asyncio.Semaphore) -> dict[str, dict]:
    rong, cao, _ = CO[co]
    x = await b.new_context(viewport={"width": rong, "height": cao}, base_url=goc, is_mobile=co == "nho", has_touch=co == "nho")
    r = await x.request.post("/api/dang-nhap", data={"ten": CHU, "mat_khau": MAT_KHAU})
    assert r.ok, "Không đăng nhập được. Chạy dung/du_lieu_mau.py trước."
    await x.request.patch("/api/giao-dien", data={"tong": ""})  # tông đã chọn trong Zero nằm ở máy chủ và thắng tông của lượt chụp
    await x.add_init_script(f"localStorage.setItem('zero.tong', '{tong}');" + DO)
    ra = {}

    async def mot(ten: str, duong: str) -> None:
        async with nhom:
            g, loi = await x.new_page(), []
            g.on("console", lambda m: m.type == "error" and loi.append(m.text))
            g.on("pageerror", lambda e: loi.append(str(e)))
            try:
                await g.goto("/#/" + duong)
                await g.wait_for_function("document.querySelector('.trang')?.innerText.trim()", timeout=20_000)
                await g.wait_for_load_state("networkidle", timeout=20_000)  # hàng thẻ có trước, phần thân đợi máy chủ: máy bận thì cách nhau cả giây
                await g.evaluate("document.fonts.ready")
                await g.wait_for_timeout(DOI_LAU.get(ten, DOI_MOT))
            except Exception as e:  # trang này hỏng thì các trang khác vẫn chụp
                loi.append(f"không mở được: {str(e).splitlines()[0]}")
            tep = anh / f"{co}-{tong}-{ten}.png"
            await g.screenshot(path=tep)
            ra[ten] = {"tep": tep, "xo": await g.evaluate("window.__xo || 0"), "tran": await g.evaluate(TRAN), "loi": loi}
            await g.close()
    ds = [(t, d) for t, d in await cac_trang(x.request) if not chon or any(c in t or c in d for c in chon)]
    await asyncio.gather(*(mot(t, d) for t, d in ds))
    await x.close()
    return {t: ra[t] for t, _ in ds}


def ghep(anh: Path, co: str, toi: dict, sang: dict) -> Path:
    rong, cao, o = CO[co]
    cot, h, chu, dau = 8 if co == "nho" else 4, o * cao // rong, ImageFont.truetype("arial.ttf", 15), 24
    tam = Image.new("RGB", (cot * (o + 8), -(-2 * len(toi) // cot) * (h + dau + 8)), "#808080")
    ve = ImageDraw.Draw(tam)
    for i, (r, ten) in enumerate((r, t) for t in toi for r in (toi, sang)):
        cho = (i % cot) * (o + 8), i // cot * (h + dau + 8)
        ve.text((cho[0] + 4, cho[1] + 3), ten, fill="white", font=chu)
        with Image.open(r[ten]["tep"]) as a:
            tam.paste(a.convert("RGB").resize((o, h), Image.LANCZOS), (cho[0], cho[1] + dau))
    tam.save(den := anh / f"tam-{co}.png")
    return den


async def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    goc, anh, chon, hong = f"http://127.0.0.1:{sys.argv[1]}", Path(sys.argv[2]), sys.argv[3:], 0
    anh.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        b, nhom = await p.chromium.launch(channel="chrome"), asyncio.Semaphore(MOT_LUC)
        for co in CO:
            toi, sang = [await mot_co(b, goc, anh, co, t, chon, nhom) for t in ("toi", "sang")]
            print(f"\n{CO[co][0]}x{CO[co][1]}: {ghep(anh, co, toi, sang)}")
            for ten in toi:
                hai = toi[ten], sang[ten]
                loi, tran = list(dict.fromkeys(e for r in hai for e in r["loi"])), max(r["tran"] for r in hai)
                hong += bool(loi or tran > 0)
                print(f"  {ten:<16} xô lệch {max(r['xo'] for r in hai):.3f}  tràn ngang {tran}" + "".join(f"\n      LỖI {e[:200]}" for e in loi))
        await b.close()
    print(f"\n{hong} chỗ có lỗi console hay tràn ngang." if hong else "\nKhông lỗi console, không tràn ngang.")
    return int(hong > 0)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
