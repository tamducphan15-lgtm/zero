"""Vẽ logo Zero ra mọi cỡ: uv run --locked python dung/ve_logo.py
Quả trứng cũng là số 0, đường nứt lúc nở là chữ Z. Trình duyệt và máy tính nhận hình trứng nền trong suốt. iPhone, Android bắt ảnh vuông thì màu phủ kín tới mép."""
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

WEB = Path(__file__).resolve().parent.parent / "web"
VO = "M32 1.5C45.8 1.5 55.5 23.5 55.5 40C55.5 53.6 45.2 62.5 32 62.5C18.8 62.5 8.5 53.6 8.5 40C8.5 23.5 18.2 1.5 32 1.5Z"
NUT = "M0 21.9H50.1L29 42.9H64V49.1H13.9L35 28.1H0Z"  # khe hở giữa hai nửa vỏ
MAU = '<linearGradient id="z" x1="16" y1="3" x2="48" y2="63" gradientUnits="userSpaceOnUse"><stop stop-color="#FFB053"/><stop offset=".48" stop-color="#EE6A3B"/><stop offset="1" stop-color="#B8351F"/></linearGradient>'
KHOET = f'<mask id="n"><path fill="#fff" d="M0 0h64v64H0z"/><path d="{NUT}"/></mask>'


def svg(ruot: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{MAU}{KHOET}</defs>{ruot}</svg>'


def trung(mau: str = "url(#z)", co: float = 1) -> str:
    return f'<g transform="translate(32 32) scale({co}) translate(-32 -32)"><path mask="url(#n)" fill="{mau}" d="{VO}"/></g>'


def day(co: float) -> str:
    """Màu phủ kín ô vuông, trứng màu kem ở giữa."""
    return svg(f'<path fill="url(#z)" d="M0 0h64v64H0z"/>{trung("#FFF9F0", co)}')


if __name__ == "__main__":
    TEP = {"bieu-tuong-192.png": (192, svg(trung())), "bieu-tuong-512.png": (512, svg(trung())), "bieu-tuong-iphone.png": (180, day(0.7)),
           "bieu-tuong-day.png": (512, day(0.58)), "huy-hieu.png": (96, svg(trung("#fff", 0.94)))}  # huy hiệu: Android tô một màu; ảnh `day` bị máy cắt tròn nên trứng nhỏ hơn
    (WEB / "bieu-tuong.svg").write_text(svg(trung()) + "\n", "utf-8", newline="\n")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for ten, (co, hinh) in TEP.items():
            g = b.new_page(viewport={"width": co, "height": co})
            g.set_content(f'<style>body{{margin:0}}svg{{display:block;width:{co}px;height:{co}px}}</style>{hinh}')
            g.screenshot(path=str(WEB / "anh" / ten), omit_background=True)
        b.close()
    lon = Image.open(WEB / "anh/bieu-tuong-512.png")
    lon.save(WEB / "anh/zero.ico", sizes=[(c, c) for c in (16, 24, 32, 48, 64, 128, 256)])  # lối tắt của Windows
    lon.save(WEB / "anh/zero.icns")  # ứng dụng trên Mac
