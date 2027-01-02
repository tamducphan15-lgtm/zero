"""Đọc một trang web công khai để canh: lấy phần chữ chính, tìm giá, so hai lần xem. Trang dựng bằng JavaScript thì mở bằng Edge ẩn.

Trang cấm máy đọc (robots.txt), đòi đăng nhập, bắt xác nhận người thật thì dừng và nói ra, không tìm đường vòng."""

import asyncio
import copy
import json
import re
from collections.abc import Callable
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
import lxml.html

from . import goi_web, kho, so_lieu
from .loi import Loi

TEN_MAY = "ZeroBot"
DAU = {"User-Agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) {TEN_MAY}/1.0", "Accept-Language": "vi,en;q=0.7"}
TRAN_TRANG, TRAN_DONG, IT_CHU = 3 * 1024 * 1024, 600, 200
_KHOI = {
    "p",
    "div",
    "li",
    "tr",
    "br",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "section",
    "article",
    "table",
    "ul",
    "ol",
    "dt",
    "dd",
    "dl",
    "option",
    "button",
    "form",
    "main",
    "figcaption",
    "blockquote",
    "pre",
    "label",
}
_BO = "script|style|noscript|template|svg|iframe|select|head|del|s|strike"
_NGUOI_THAT = re.compile(
    r"captcha|just a moment|checking your browser|verify you are human|cf-challenge|xác minh (?:bạn|rằng).{0,20}(?:người|robot)", re.I
)
# Chữ tự đổi mỗi lần mở trang, không phải tin
_VAT_VANH = re.compile(
    r"\b\d{1,2}[:h]\d{2}(?::\d{2})?\b(?:\s?(?:am|pm))?|\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b"
    r"|\b(?:vài|một|\d+)\s*(?:giây|phút|giờ|tiếng|ngày|tuần|tháng|năm)\s*(?:trước|nữa)|\bvừa xong\b|\b(?:an?|\d+)\s*(?:second|minute|hour|day|week|month|year)s?\s*ago\b"
    r"|[\d.,]+\s*(?:k|tr|triệu|nghìn|m)?\s*(?:lượt|người|khách)?\s*(?:đã |đang )?(?:xem|truy cập|online|thích|bình luận|chia sẻ|theo dõi|views?|likes?|visitors?|comments?|shares?)\b"
    r"|\b(?:lượt|số)\s*(?:xem|truy cập|thích|chia sẻ|bình luận)\s*:?\s*[\d.,]+\s*(?:k|tr)?|\b(?:views?|likes?|visitors?)\s*:?\s*[\d.,]+k?|\b(?:thứ (?:hai|ba|tư|năm|sáu|bảy)|chủ nhật|hôm nay|hôm qua)\b",
    re.I,
)
_GIA = re.compile(
    r"(?<![\w.,])(?:[$€£]\s*\d[\d.,]*|\d{1,3}(?:[.,\s]\d{3})+(?:[.,]\d{1,2})?\s*(?:đ|₫|vnđ|vnd|đồng|usd|\$|€)(?!\w)|\d+(?:[.,]\d+)?\s*(?:đ|₫|vnđ|vnd|đồng|triệu|tr|nghìn|ngàn|k|usd|\$|€)(?!\w))",
    re.I,
)


async def _tai(may: httpx.AsyncClient, url: str) -> str:
    try:
        async with may.stream("GET", url) as r:
            tho = b""
            async for khuc in r.aiter_bytes():
                tho += khuc
                if len(tho) > TRAN_TRANG:
                    raise Loi("Trang này nặng quá 3 MB nên Zero không canh.")
            ma, bang = r.status_code, r.charset_encoding or "utf-8"
    except (httpx.HTTPError, httpx.InvalidURL):
        raise Loi("Không mở được trang này.", "Xem lại địa chỉ có gõ đúng không, mở thử trong trình duyệt.", 503) from None
    try:
        chu = tho.decode(bang, "replace")
    except LookupError:
        chu = tho.decode("utf-8", "replace")
    if ma in (401, 403, 407, 429, 503) and _NGUOI_THAT.search(chu[:20_000]):
        raise Loi("Trang này bắt xác nhận là người thật, Zero không vượt qua chỗ đó.", "Chọn trang khác có cùng thông tin.")
    if ma in (401, 403, 407):
        raise Loi("Trang này đòi đăng nhập hoặc không cho máy đọc.", "Chọn trang công khai có cùng thông tin.")
    if ma >= 400:
        raise Loi(
            f"Trang trả về lỗi {ma}." if ma != 404 else "Không còn trang này ở địa chỉ đó.",
            "Kiểm tra lại địa chỉ.",
            503 if ma >= 500 or ma == 429 else 400,
        )
    return chu


class SangNoiKhac(Exception):
    """Trang chuyển hướng ra ngoài nơi người đã cho đọc. Chưa gọi tới địa chỉ mới."""

    def __init__(self, url: str):
        super().__init__(url)
        self.url = url


async def _duoc_doc(may: httpx.AsyncClient, url: str) -> None:
    goc = urlsplit(url)
    try:
        r = await may.get(f"{goc.scheme}://{goc.netloc}/robots.txt")
    except (httpx.HTTPError, SangNoiKhac):
        return  # trang có mở được hay không thì lời gọi sau nói
    if r.status_code == 200 and "html" not in r.headers.get("content-type", ""):
        luat = RobotFileParser()
        luat.parse(r.text.splitlines())
        if not luat.can_fetch(TEN_MAY, url):
            raise Loi("Trang này dặn máy không được tự đọc (robots.txt), nên Zero không canh.", "Chọn trang khác có cùng thông tin.")


async def tai(url: str, js: bool = False, trong: Callable[[str], bool] | None = None) -> str:
    """HTML của trang. `js`: mở bằng trình duyệt ẩn cho trang tự dựng nội dung. `trong`: chỉ đi theo chuyển hướng tới địa chỉ mà hàm này cho, ra ngoài thì ném `SangNoiKhac`."""
    if not re.match(r"https?://[^\s/]+", url):
        raise Loi("Địa chỉ trang phải bắt đầu bằng http:// hoặc https://.")

    async def xem(yc: httpx.Request) -> None:
        if trong and yc.url.path != "/robots.txt" and not trong(str(yc.url)):
            raise SangNoiKhac(str(yc.url))

    async with goi_web.khach(headers=DAU, follow_redirects=True, timeout=25, event_hooks={"request": [xem]}) as may:
        await _duoc_doc(may, url)
        return await _tai_js(url) if js else await _tai(may, url)


_dang_dong: set[asyncio.Task] = set()


async def _tai_js(url: str) -> str:
    """Có chữ là trả ngay. Đóng trình duyệt có lúc mất tới nửa phút trên Windows nên để nó tự đóng ở nền."""
    ra = asyncio.get_running_loop().create_future()
    viec = asyncio.create_task(_mo_edge(url, ra))
    _dang_dong.add(viec)
    viec.add_done_callback(_dang_dong.discard)
    try:
        return await asyncio.wait_for(ra, 60)
    except TimeoutError:
        viec.cancel()
        raise Loi("Trang này mở quá lâu nên Zero chưa đọc được.", ma=503) from None


async def _mo_trinh_duyet(p):
    """Dùng trình duyệt máy có sẵn, khỏi tải thêm: Windows nào cũng có Edge, Mac và Linux thì hay có Chrome."""
    for kenh in ("msedge", "chrome", "chromium"):
        try:
            return await p.chromium.launch(channel=kenh)
        except Exception as e:
            loi = e
    raise loi


async def _mo_edge(url: str, ra: asyncio.Future) -> None:
    from playwright.async_api import async_playwright

    try:
        async with async_playwright() as p:
            b = await _mo_trinh_duyet(p)
            chu = await _doc_edge(b, url)
            if not ra.done():
                ra.set_result(chu)
            await b.close()
    except Exception as e:
        if not ra.done():
            ra.set_exception(
                e
                if isinstance(e, Loi)
                else Loi("Không mở được trang này bằng trình duyệt ẩn.", str(e).splitlines()[0][:160] if str(e) else "", 503)
            )


async def _doc_edge(b, url: str) -> str:
    from playwright.async_api import Error

    t = await b.new_page(user_agent=DAU["User-Agent"], locale="vi-VN")
    await t.route(re.compile(r"\.(?:png|jpe?g|webp|gif|avif|mp4|woff2?)(?:\?|$)", re.I), lambda r: r.abort())
    r = await t.goto(url, wait_until="domcontentloaded", timeout=30_000)
    if r and r.status in (401, 403):
        raise Loi("Trang này đòi đăng nhập hoặc không cho máy đọc.", "Chọn trang công khai có cùng thông tin.")
    try:
        await t.wait_for_load_state("networkidle", timeout=8_000)
    except Error:
        pass  # trang gọi mạng không ngừng: đã đợi đủ để chữ hiện ra
    return await t.content()


def cac_dong(html: str) -> list[str]:
    """Chữ chính của trang, mỗi khối một dòng, bỏ thanh trên, chân trang, cột bên."""
    if not html.strip():
        return []
    goc = lxml.html.document_fromstring(html)
    if goc.xpath("//input[@type='password']") and len(goc.text_content()) < 3000:
        raise Loi("Trang này đòi đăng nhập, Zero không đăng nhập thay.", "Chọn trang công khai có cùng thông tin.")
    chinh = next((e for e in goc.xpath("//main|//*[@role='main']|//article") if len(e.text_content().strip()) > IT_CHU), None)
    than = copy.deepcopy(chinh) if chinh is not None else goc.find("body") if goc.find("body") is not None else goc
    for e in than.xpath(
        "|".join(f".//{t}" for t in (_BO + "|nav|aside" + ("" if chinh is not None else "|header|footer")).split("|"))
        + "|.//*[@hidden or @aria-hidden='true']"
    ):
        if e.getparent() is not None:
            e.drop_tree()
    for e in than.iter():
        if e.tag in _KHOI:
            e.text, e.tail = "\n" + (e.text or ""), "\n" + (e.tail or "")
    dong = [re.sub(r"\s+", " ", d).strip() for d in than.text_content().splitlines()]
    return [d for d in dong if d][:TRAN_DONG]


def _loi(dong: str) -> str:
    """Phần đáng so của một dòng."""
    return re.sub(r"[^\w%$€₫]+", " ", _VAT_VANH.sub(" ", dong.lower())).strip()


def so_sanh(cu: list[str], moi: list[str]) -> tuple[list[str], list[str]]:
    """(dòng mất đi, dòng mới). Đổi chỗ, đổi giờ, đổi lượt xem thì không tính."""
    a, b = {_loi(d) for d in cu} | {""}, {_loi(d) for d in moi} | {""}
    return [d for d in cu if _loi(d) not in b], [d for d in moi if _loi(d) not in a]


def co_chu(dong: list[str], chu: str) -> str:
    """Dòng đầu tiên có chữ này, không kể hoa thường và dấu."""
    can = " ".join(kho.bo_dau(chu).split())
    return next((d for d in dong if can in " ".join(kho.bo_dau(d).split())), "")


def tien(chu: str) -> float | None:
    ds = so_lieu.doc_so(re.sub(r"[$€£₫]", " ", chu))
    return ds[0].gia[0][0] if ds else None


def _trong_json(vat):
    if isinstance(vat, dict):
        for k in ("price", "lowPrice"):
            if isinstance(vat.get(k), (str, int, float)) and vat[k] not in ("", 0, "0"):
                yield str(vat[k]), str(vat.get("priceCurrency") or "")
        for v in vat.values():
            yield from _trong_json(v)
    elif isinstance(vat, list):
        for v in vat:
            yield from _trong_json(v)


def tim_gia(html: str, dong: list[str], mon: str = "") -> tuple[float, str] | None:
    """(giá, chữ như trên trang). Có tên món thì lấy giá gần chữ đó nhất, không thì lấy giá trang tự khai rồi mới tới giá đầu tiên trong chữ."""
    if mon:
        can = " ".join(kho.bo_dau(mon).split())
        for i, d in enumerate(dong):
            if can in " ".join(kho.bo_dau(d).split()):
                if m := next((m for x in dong[i : i + 8] if (m := _GIA.search(x))), None):
                    return tien(m[0]), m[0].strip()
        return None
    goc = lxml.html.document_fromstring(html) if html.strip() else None
    khai = []
    for s in goc.xpath("//script[@type='application/ld+json']/text()") if goc is not None else []:
        try:
            khai += _trong_json(json.loads(s))
        except ValueError:
            pass
    for e in (
        goc.xpath("//meta[@property='product:price:amount' or @property='og:price:amount' or @itemprop='price']") if goc is not None else []
    ):
        khai.append((e.get("content") or "", ""))
    for gia, vi in khai:
        try:
            so = float(gia)
        except ValueError:
            so = tien(gia)
        if so:
            chu = f"{so:,.0f}".replace(",", ".") + "đ" if vi.upper() in ("VND", "") and so >= 1000 else f"{gia} {vi}".strip()
            return so, chu
    m = next((m for d in dong if (m := _GIA.search(d))), None)
    return (tien(m[0]), m[0].strip()) if m else None
