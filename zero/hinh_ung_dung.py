"""Logo của ứng dụng: một nơi trả lời "ứng dụng này mang logo gì" cho mọi chỗ vẽ. Ứng dụng trong kho có logo cất sẵn ở `zero/logo`, không gọi mạng.

Ứng dụng nối ngoài kho thì tìm theo thứ tự, có là dừng: (a) biểu tượng máy chủ MCP tự khai trong serverInfo, (b) logo cất sẵn khớp tên hay tên miền, (c) biểu tượng trên trang của chính tên miền đó.
Không có cái nào thì trang vẽ chữ cái đầu, không đoán. Kết quả nằm ở bảng `ud_hinh` trong sổ của trợ lý, kèm nơi lấy.

Hình từ mạng là dữ liệu lạ: chỉ https tới đúng tên miền của kết nối, địa chỉ IP phải là công khai và được ghim lúc gọi, đọc tối đa 300 KB, nhận loại tệp theo ruột. Ảnh điểm được vẽ lại thành PNG, SVG chỉ ra trang qua thẻ img."""

import asyncio
import base64
import hashlib
import io
import ipaddress
import json
import os
import re
import socket
import zipfile
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
from urllib.parse import unquote_to_bytes, urljoin, urlsplit

import httpx
import lxml.etree
import lxml.html
from PIL import Image

from . import goi_web, ket_noi, kho, kho_ung_dung, nhat_ky

GOC = Path(__file__).with_name("logo")
TRAN, TRAN_CANH, CO = 300 * 1024, 2048, 128
CHO_MOT, CHO_TRANG, CHO_HOI, CHO_LUC_MO = (
    6,
    25,
    30,
    20,
)  # giây: một lời gọi, cả bước hỏi trang của hãng, mở máy chủ MCP cũ để hỏi biểu tượng, nhường mạng và máy cho lúc Zero vừa mở
LAI_KHI_MO, LAI_MOI_NGAY = timedelta(minutes=1), timedelta(days=1)
AN_TOAN = {"Content-Security-Policy": "default-src 'none'; img-src data:; style-src 'unsafe-inline'; sandbox"}
DAU = {"User-Agent": "Mozilla/5.0 (compatible; ZeroBot/1.0)", "Accept": "text/html,application/manifest+json,image/*;q=0.9,*/*;q=0.5"}
# khai: serverInfo máy chủ đã gửi, trống là chưa hỏi lần nào. nguon: may_chu | bo_san | trang, trống là chưa có logo. tu: tên hình hay địa chỉ đã lấy. hong: lần tìm gần nhất vướng mạng nên cần thử lại
BANG = [
    """CREATE TABLE ud_hinh(ket_noi TEXT PRIMARY KEY REFERENCES ket_noi(ma) ON DELETE CASCADE, khai TEXT NOT NULL DEFAULT '', nguon TEXT NOT NULL DEFAULT '', tu TEXT NOT NULL DEFAULT '',
    loai TEXT NOT NULL DEFAULT '', du BLOB, hong INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL DEFAULT '')"""
]
# Đuôi có nhiều chủ khác nhau ở dưới: mỗi tên đứng trước nó là một nơi riêng, lấy biểu tượng của nơi cho thuê là lấy nhầm logo
_DUOI_CHUNG = (
    "vercel.app",
    "netlify.app",
    "workers.dev",
    "pages.dev",
    "github.io",
    "gitlab.io",
    "herokuapp.com",
    "onrender.com",
    "up.railway.app",
    "fly.dev",
    "run.app",
    "web.app",
    "firebaseapp.com",
    "azurewebsites.net",
    "azure-api.net",
    "amazonaws.com",
    "cloudfront.net",
    "ngrok.io",
    "ngrok.app",
    "ngrok-free.app",
    "trycloudflare.com",
    "hf.space",
    "replit.app",
    "repl.co",
    "deno.dev",
    "supabase.co",
    "glitch.me",
    "mcp.run",
    "smithery.ai",
    "gradio.live",
    "googleapis.com",
)
# Tên riêng trùng chữ thường ngày: người dùng đặt tên kết nối là Shop hay Kho thì không phải hãng Shop. Muốn nhận các tên này phải khớp tên miền
_CHU_THUONG = frozenset(
    """answer arc bat bit black boost box bricks buffer bun canvas chai chatbot chef circle crystal css dash delta e element expo files first framework fresh ghost glass go here iris json kit known lens linear literal local loop
mailbox make man max metro mini mix monster note now org pi planet proton quest r ram rapid ray red relay remark remix render rich ring rook root rss rust sage scan session shadow sharp shell shop signal sketch sky smart
socket solid sonar spine spond square svg sway swift target task things tile tower umbrel unity vapor vault wire x xml yaml zoom""".split()
)


# ---------- hình cất sẵn ----------
@cache
def nguon() -> dict[str, dict]:
    """Mã trong kho: {tep hay bo, lay_o, trang, ngay, ghi_chu}."""
    return json.loads((GOC / "nguon.json").read_text("utf-8"))


@cache
def _goi_bo() -> zipfile.ZipFile:
    return zipfile.ZipFile(
        io.BytesIO((GOC / "bo_san.zip").read_bytes())
    )  # giữ mục lục, mỗi hình chỉ giải nén lúc cần. Đọc hẳn vào bộ nhớ để lúc cập nhật Windows thay được tệp


@cache
def _bo() -> dict[str, dict]:
    return json.loads(_goi_bo().read("muc.json"))["muc"]


def _gon(chu: str) -> str:
    return re.sub(r"[^a-z0-9]", "", kho.bo_dau(chu))


@cache
def _theo_ten() -> dict[str, str]:
    """Tên viết liền: tên hình. Hình của kho mang dấu `kho:` và đứng trước, vì có bản nhiều màu."""
    ra = {}
    for ma, d in _bo().items():
        for t in (ma, *d["ten"]):
            ra.setdefault(_gon(t), ma)
    ra |= {_gon(d["ten"][0]): ma for ma, d in _bo().items()}  # tên chính của hãng này thắng tên gọi khác của hãng kia
    ra |= {
        k: f"kho:{ma}"
        for ma, d in nguon().items()
        for k in {_gon(d.get("bo", ma)), _gon(ma), _gon((kho_ung_dung.lay(ma) or {}).get("ten", ma))}
    }
    ra |= {
        "postgres": "postgresql",
        "mongo": "mongodb",
        "gdrive": "kho:google-drive",
        "gcal": "kho:google-lich",
        "gsheets": "kho:google-trang-tinh",
    }  # tên gói MCP hay dùng mà bộ hình không ghi
    ra.pop("", None)
    return ra


@cache
def _kho_theo_mien() -> dict[str, str]:
    """Đúng tên máy thắng tên miền gốc: Pancake có ba ứng dụng chung một tên miền, tên miền gốc thuộc ứng dụng đứng trước trong kho."""
    ra: dict[str, str] = {}
    for m in kho_ung_dung.KHO:
        if may := urlsplit(m["url"]).hostname:
            for t in (may, mien_goc(may)):
                ra.setdefault(t, f"kho:{m['ma']}")
    return ra


@cache
def cat_san(ten: str) -> tuple[str, bytes]:
    """(loại, ruột) của một hình cất sẵn, `kho:<mã>` hay tên trong bộ Simple Icons."""
    if ten.startswith("kho:"):
        d = nguon()[ten[4:]]
        if "tep" in d:
            return chuan_hoa((GOC / "hang" / d["tep"]).read_bytes())
        ten = d["bo"]
    net = _goi_bo().read(ten).decode()
    mau = "#" + _bo()[ten]["mau"]
    r, g, b = ((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in (int(mau[i : i + 2], 16) / 255 for i in (1, 3, 5)))
    nhat = (
        1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05) < 1.9
    )  # vàng, trắng đặt trên ô trắng thì mất hình: đảo lại, màu của hãng làm nền
    return "image/svg+xml", (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="{mau if nhat else "#fff"}" d="M0 0h24v24H0z"/>'
        f'<path fill="{"#111" if nhat else mau}" transform="translate(3 3) scale(.75)" d="{net}"/></svg>'
    ).encode()


# ---------- soát hình từ ngoài vào ----------
def la_svg(du: bytes) -> bool:
    return bool(
        re.match(
            rb"\s*(?:<\?xml[^>]*>\s*)?(?:<!--.*?-->\s*)*(?:<!DOCTYPE svg[^>\[]*>\s*)?(?:<!--.*?-->\s*)*<svg[\s>]",
            du.removeprefix(b"\xef\xbb\xbf"),
            re.S,
        )
    )


def svg_sach(du: bytes) -> bool:
    """Chỉ có nét: không mã, không trang nhúng, không trỏ ra ngoài."""
    try:
        goc = lxml.etree.fromstring(du, lxml.etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False))
    except lxml.etree.XMLSyntaxError:
        return False
    for e in goc.iter():
        if not isinstance(e.tag, str):
            if e.tag is lxml.etree.Entity:
                return False
            continue
        if lxml.etree.QName(e).localname.lower() in ("script", "foreignobject", "iframe", "a"):
            return False
        for k, v in e.attrib.items():
            k = lxml.etree.QName(k).localname.lower()
            if k.startswith("on") or k == "href" and not re.match(r"#|data:image/(?:png|jpeg|webp);", v.strip(), re.I):
                return False
        if re.search(
            r"@import|url\(\s*['\"]?\s*(?!['\"]?#)",
            " ".join([*e.attrib.values(), (e.text or "") if lxml.etree.QName(e).localname == "style" else ""]),
            re.I,
        ):
            return False
    return True


def chuan_hoa(du: bytes) -> tuple[str, bytes] | None:
    """Hình đã soát, đặt giữa ô vuông có lề. Trống là không nhận: sai loại, có mã, quá to hay quá nhỏ. Loại đọc từ ruột tệp, không theo đuôi hay lời khai."""
    if len(du) > TRAN:
        return None
    if la_svg(du):
        if not svg_sach(du):
            return None
        return "image/svg+xml", (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#fff" d="M0 0h24v24H0z"/><image x="3" y="3" width="18" height="18" href="data:image/svg+xml;base64,'
            + base64.b64encode(du)
            + b'"/></svg>'
        )
    if not re.match(rb"\x89PNG\r\n\x1a\n|\xff\xd8\xff|\x00\x00\x01\x00|RIFF.{4}WEBP", du, re.S):
        return None
    if any(
        int.from_bytes(c, "big") > TRAN_CANH for m in re.finditer(rb"\x89PNG\r\n\x1a\n.{4}IHDR(.{4})(.{4})", du, re.S) for c in m.groups()
    ):  # ICO cũng gói PNG bên trong
        return None
    try:
        anh = Image.open(io.BytesIO(du), formats=("PNG", "JPEG", "ICO", "WEBP"))
        if not 16 <= min(anh.size) <= max(anh.size) <= TRAN_CANH:
            return None
        anh = anh.convert("RGBA")
    except Exception:  # tệp hỏng thì mỗi loại ném một kiểu lỗi
        return None
    anh.thumbnail((CO, CO), Image.LANCZOS)
    duc, (w, h) = anh.getchannel("A"), anh.size
    if not duc.getbbox():
        return None
    mep = [duc.getpixel(d) > 200 for x in range(w) for d in ((x, 0), (x, h - 1))] + [
        duc.getpixel(d) > 200 for y in range(h) for d in ((0, y), (w - 1, y))
    ]
    kin = sum(mep) >= len(mep) * 0.6 and w == h  # hãng đã vẽ sẵn cả nền thì để tràn ô
    canh = w if kin else round(max(w, h) / 0.75)
    diem = anh.convert("L").histogram(duc.point(lambda a: 255 if a > 128 else 0))
    tong = sum(diem)
    trang = not kin and tong and sum(i * n for i, n in enumerate(diem)) / tong > 235  # logo trắng vẽ cho nền tối
    nen = Image.new("RGBA", (canh, canh), "#1f1f1f" if trang else "#ffffff")
    nen.alpha_composite(anh, ((canh - w) // 2, (canh - h) // 2))
    ra = io.BytesIO()
    nen.convert("RGB").save(ra, "PNG", optimize=True)
    return "image/png", ra.getvalue()


# ---------- khớp với hình cất sẵn ----------
def mien_goc(may: str) -> str:
    """mcp.notion.com thành notion.com. Trống là máy trong nhà hay chỉ có số IP: không có trang nào của hãng để hỏi."""
    may = may.lower().rstrip(".")
    phan = may.split(".")
    if (
        len(phan) < 2
        or re.fullmatch(r"[\d.]+|.*:.*", may)
        or phan[-1] in ("local", "localhost", "internal", "lan", "home", "test", "example", "invalid", "arpa", "onion")
    ):
        return ""
    if duoi := next((d for d in _DUOI_CHUNG if may.endswith("." + d)), None):
        return ".".join(phan[-duoi.count(".") - 2 :])
    so = 3 if len(phan) > 2 and len(phan[-1]) == 2 and phan[-2] in ("com", "co", "net", "org", "gov", "edu", "ac", "gob", "or", "ne") else 2
    return ".".join(phan[-so:])


def _noi_cua(ten: str) -> list[str]:
    """Các trang đã biết là của chính hãng có hình này."""
    if not ten.startswith("kho:"):
        return [_bo()[ten]["nguon"], _bo()[ten]["luat"]]
    m = kho_ung_dung.lay(ten[4:]) or {}
    return [nguon()[ten[4:]]["trang"], m.get("nguon", ""), m.get("trang", "")]


def khop(may: str, *ten: str) -> str:
    """Tên hình cất sẵn của một kết nối. Tên miền trước, rồi từng tên theo thứ tự đưa vào."""
    co, mien = _theo_ten(), mien_goc(may)
    if mien:
        if ra := _kho_theo_mien().get(may) or _kho_theo_mien().get(mien) or co.get(_gon(mien)):
            return ra
        ra = co.get(_gon(mien.split(".")[0]), "")
        cua = {mien_goc(urlsplit(d).hostname or "") for d in _noi_cua(ra)} if ra else set()
        khac = any(_gon(c.split(".")[0]) == _gon(mien.split(".")[0]) for c in cua if c)
        if ra and (mien in cua or mien.endswith(".com") and not khac):  # shop.com không phải hãng ở shop.app
            return ra
    for t in ten:
        if kho.bo_dau(t) != t.lower() and t not in {m["ten"] for m in kho_ung_dung.KHO} or mien and _gon(t) == _gon(mien.split(".")[0]):
            continue  # có dấu tiếng Việt là tên người dùng tự đặt; trùng tên miền thì tên miền ở trên đã nói không phải
        goc = re.sub(r"(?i)[\s_-]+\d{1,2}$", "", t.strip())
        for thu in (goc, re.sub(r"(?i)\b(?:official|remote|mcp|server|api|connector)\b", " ", re.sub(r"[_-]", " ", goc))):
            k = _gon(thu)
            if k in co and len(k) > 1 and k not in _CHU_THUONG:
                return co[k]
    return ""


# ---------- lấy từ mạng ----------
class _KhongDuoc(Exception):
    """Địa chỉ không được phép gọi: bỏ hẳn, không thử lại."""


async def _phan_giai(may: str) -> list[str]:
    return [d[4][0] for d in await asyncio.get_running_loop().getaddrinfo(may, 443, type=socket.SOCK_STREAM)]


def _khach() -> httpx.AsyncClient:
    return goi_web.khach(timeout=CHO_MOT, trust_env=False)


def _cong_khai(ip: str) -> bool:
    dc = ipaddress.ip_address(ip.split("%")[0])
    dc = getattr(dc, "ipv4_mapped", None) or dc
    return dc.is_global and not dc.is_multicast and not (dc.version == 6 and dc in ipaddress.ip_network("64:ff9b::/96"))


async def _tai(k: httpx.AsyncClient, url: str, mien: str, cat: bool = False) -> tuple[bytes, str]:
    """(ruột, địa chỉ cuối). Mỗi chặng chuyển hướng soát lại từ đầu, và gọi thẳng tới IP vừa soát để tên miền không đổi sang mạng trong nhà giữa chừng. `cat`: quá cỡ thì lấy phần đầu."""
    for _ in range(4):
        try:
            u = httpx.URL(url)
        except httpx.InvalidURL:
            raise _KhongDuoc(url) from None
        may = u.host.lower()
        if u.scheme != "https" or u.port not in (None, 443) or u.userinfo or not (may == mien or may.endswith("." + mien)):
            raise _KhongDuoc(url)
        ip = await _phan_giai(u.raw_host.decode())
        if not ip:
            raise httpx.ConnectError(f"không phân giải được {may}")
        if not all(map(_cong_khai, ip)):
            raise _KhongDuoc(url)
        k.cookies.clear()
        async with k.stream(
            "GET",
            u.copy_with(host=next((i for i in ip if ":" not in i), ip[0])),
            headers={**DAU, "Host": u.raw_host.decode()},
            extensions={"sni_hostname": u.raw_host.decode()},
        ) as t:
            if t.is_redirect:
                url = urljoin(url, t.headers.get("location", ""))
                continue
            if t.status_code == 429 or t.status_code >= 500:
                raise httpx.HTTPStatusError(f"mã {t.status_code}", request=t.request, response=t)
            if t.status_code != 200:
                raise _KhongDuoc(url)
            du = b""
            async for khuc in t.aiter_bytes():
                du += khuc
                if len(du) > TRAN:
                    if not cat:
                        raise _KhongDuoc(url)
                    break
            return du[:TRAN], url
    raise _KhongDuoc(url)


def _canh(co: str, tep: str) -> int:
    """Cạnh lớn nhất trong lời khai cỡ. SVG nét ở mọi cỡ nên đứng đầu; tệp .ico hay ghi "any" mà thật ra nhỏ. `tep`: địa chỉ kèm loại đã khai."""
    return 9999 if re.search(r"svg", tep, re.I) else max((int(c) for c in re.findall(r"(\d+)x\d+", co.lower())), default=0)


async def _bieu_tuong_trang(k: httpx.AsyncClient, trang: bytes, goc: str, mien: str) -> list[str]:
    """Địa chỉ các biểu tượng trang này khai, to nhất đứng đầu."""
    muc: list[tuple[int, int, str]] = []
    try:
        cay = lxml.html.fromstring(trang)
    except (lxml.etree.ParserError, lxml.etree.XMLSyntaxError, ValueError):
        cay = lxml.html.Element("html")
    for e in cay.iter("link"):
        rel, href = (e.get("rel") or "").lower().split(), (e.get("href") or "").strip()
        if not href or "dark" in (e.get("media") or ""):
            continue
        if {"apple-touch-icon", "apple-touch-icon-precomposed"} & set(rel):
            muc.append((_canh(e.get("sizes") or "", href) or 180, 1, urljoin(goc, href)))
        elif "icon" in rel:
            muc.append((_canh(e.get("sizes") or "", href + (e.get("type") or "")) or 32, 0, urljoin(goc, href)))
        elif "manifest" in rel:
            try:
                du, tai = await _tai(k, urljoin(goc, href), mien)
                for b in json.loads(du).get("icons") or []:
                    if "monochrome" not in str(b.get("purpose") or "").split() and b.get("src"):
                        muc.append((_canh(str(b.get("sizes") or ""), f"{b['src']}{b.get('type')}"), 0, urljoin(tai, str(b["src"]))))
            except (_KhongDuoc, httpx.HTTPError, ValueError, AttributeError, TypeError):
                pass  # trang không có manifest dùng được thì còn các biểu tượng khác
    return list(
        dict.fromkeys(
            [u for *_, u in sorted(muc, key=lambda m: m[:2], reverse=True)][:8]
            + [urljoin(goc, "/apple-touch-icon.png"), urljoin(goc, "/favicon.ico")]
        )
    )


async def _hinh_dau_tien(k: httpx.AsyncClient, cac: list[str], mien: str) -> tuple[str, bytes, str] | None:
    """Hình đầu tiên nhận được, kèm địa chỉ. Có cái vướng mạng mà không cái nào được thì ném lỗi mạng, để lần sau thử lại."""
    loi = None
    for url in cac:
        try:
            if url.startswith("data:"):
                dau, _, than = url.partition(",")
                du, noi = base64.b64decode(than) if dau.endswith(";base64") else unquote_to_bytes(than), "kèm trong lời chào của máy chủ"
            elif mien:
                du, noi = await _tai(k, url, mien)
            else:
                continue
        except (_KhongDuoc, ValueError):
            continue
        except (httpx.HTTPError, OSError) as e:
            loi = e
            continue
        if ra := chuan_hoa(du):
            return *ra, noi
    if loi:
        raise loi
    return None


async def tu_trang(mien: str) -> tuple[str, bytes, str] | None:
    """Biểu tượng trên trang của một tên miền gốc."""
    async with asyncio.timeout(CHO_TRANG), _khach() as k:
        try:
            trang, goc = await _tai(k, f"https://{mien}/", mien, cat=True)
        except _KhongDuoc:
            trang, goc = b"", f"https://{mien}/"
        return await _hinh_dau_tien(k, await _bieu_tuong_trang(k, trang, goc, mien), mien)


async def _tu_khai(khai: dict, mien: str) -> tuple[str, bytes, str] | None:
    # nền ô luôn sáng nên bản vẽ cho nền sáng đứng trước
    cac = [
        str(b["src"])
        for b in sorted(
            khai["icons"], key=lambda b: (b.get("theme") != "dark", _canh(" ".join(b.get("sizes") or []), b["src"][:200])), reverse=True
        )
    ]
    async with asyncio.timeout(CHO_TRANG), _khach() as k:
        return await _hinh_dau_tien(k, cac, mien)


# ---------- theo từng kết nối ----------
def _hang(bo_nao: str, ma: str) -> dict | None:
    return kho.mot(
        bo_nao,
        "SELECT k.*, h.khai, h.nguon, h.tu, h.loai, h.hong, h.luc AS tim_luc FROM ket_noi k LEFT JOIN ud_hinh h ON h.ket_noi=k.ma WHERE k.ma=?",
        ma,
    )


def _can_tim(h: dict, cho: timedelta) -> bool:
    if h["dich_vu"] in nguon() or h["nguon"]:
        return False
    return not h["tim_luc"] or datetime.now().astimezone() - datetime.fromisoformat(h["tim_luc"]) > (
        cho if h["hong"] else max(cho, LAI_MOI_NGAY)
    )


def nho(bo_nao: str, ma: str, tin) -> None:
    """Máy chủ vừa chào: giữ tên và biểu tượng nó khai. Khác lần trước thì tìm lại từ đầu."""
    if not (h := _hang(bo_nao, ma)) or h["dich_vu"] in nguon():
        return
    hinh = [b.model_dump(exclude_none=True, include={"src", "sizes", "theme"}) for b in (tin.icons or [])[:12] if len(b.src) < TRAN * 1.4]
    khai = json.dumps({"ten": [str(t)[:80] for t in (tin.title, tin.name) if t], "icons": hinh}, ensure_ascii=False)
    if khai != h["khai"]:
        doi_hinh = bool(hinh) or h["nguon"] in ("", "may_chu", None)  # lời chào chỉ đổi tên thì logo đang có vẫn đúng
        kho.ghi(
            bo_nao,
            "INSERT INTO ud_hinh(ket_noi, khai) VALUES(?,?) ON CONFLICT(ket_noi) DO UPDATE SET khai=excluded.khai"
            + (", nguon='', luc=''" if doi_hinh else ""),
            ma,
            khai,
        )
        goi_tim(bo_nao, ma)


async def _hoi_may_chu(bo_nao: str, h: dict) -> None:
    """Kết nối có từ trước khi Zero biết giữ lời chào: mở một phiên để hỏi. `phien` tự gọi `nho`."""
    async with asyncio.timeout(CHO_HOI):
        with open(os.devnull, "w") as bo:
            async with ket_noi.phien(bo_nao, h, kho.thu_muc_tep(bo_nao), bo):
                pass


async def _tim(bo_nao: str, ma: str) -> None:
    h, hong = _hang(bo_nao, ma), False
    if h and not h["khai"] and h["bat"] and h["trang_thai"] == "tot" and h["kieu"] != "api":
        try:
            await _hoi_may_chu(bo_nao, h)
        except Exception as e:  # máy chủ đang tắt, câu lệnh hỏng: còn hai cách nữa
            nhat_ky.log.info("Chưa hỏi được biểu tượng của %s: %s", h["ten"], ket_noi.goc_loi(e) or type(e).__name__)
        h = _hang(bo_nao, ma)
    if not h:
        return
    khai, m = json.loads(h["khai"] or '{"ten": [], "icons": []}'), json.loads(h["dong_lenh"] or "{}")
    may = "" if h["kieu"] == "lenh" else urlsplit(h["dia_chi"]).hostname or ""
    ra, nguon_ = None, ""
    try:
        if khai["icons"] and (ra := await _tu_khai(khai, mien_goc(may))):
            nguon_ = "may_chu"
    except (httpx.HTTPError, OSError, TimeoutError):
        hong = True
    if not ra and (
        ten := khop(may, *([ket_noi.ten_tu_lenh(m["command"], m["args"])] if h["kieu"] == "lenh" else []), *khai["ten"], h["ten"])
    ):
        ra, nguon_ = (*cat_san(ten), ten), "bo_san"
    if not ra and mien_goc(may):
        try:
            if ra := await tu_trang(mien_goc(may)):
                nguon_ = "trang"
        except (httpx.HTTPError, OSError, TimeoutError) as e:
            hong = True
            nhat_ky.log.info("Chưa lấy được biểu tượng của %s: %s", mien_goc(may), e or type(e).__name__)
    loai, du, tu = ra or ("", None, "")
    if kho.mot(bo_nao, "SELECT 1 FROM ket_noi WHERE ma=?", ma):  # gỡ trong lúc đang tìm thì thôi
        kho.ghi(
            bo_nao,
            "INSERT INTO ud_hinh(ket_noi, nguon, tu, loai, du, hong, luc) VALUES(?,?,?,?,?,?,?) ON CONFLICT(ket_noi) DO UPDATE SET nguon=excluded.nguon, tu=excluded.tu, loai=excluded.loai, du=excluded.du, hong=excluded.hong, luc=excluded.luc",
            ma,
            nguon_,
            tu,
            loai,
            du,
            int(hong and not ra),
            kho.bay_gio(),
        )


_dang: dict[tuple[str, str], asyncio.Task] = {}
_luot = asyncio.Semaphore(3)


def goi_tim(bo_nao: str, ma: str, cho: timedelta = LAI_KHI_MO) -> None:
    """Tìm logo ở nền nếu tới lượt. Gọi thừa cũng không sao."""
    if (bo_nao, ma) in _dang or not (h := _hang(bo_nao, ma)) or not _can_tim(h, cho):
        return

    async def lam() -> None:
        try:
            async with _luot:
                await _tim(bo_nao, ma)
        except Exception:
            nhat_ky.log.exception("Tìm logo của kết nối %s hỏng", ma)
        finally:
            _dang.pop((bo_nao, ma), None)

    _dang[bo_nao, ma] = asyncio.get_running_loop().create_task(lam())


def bu(bo_nao: str, cho: timedelta = LAI_KHI_MO) -> None:
    for h in kho.doc(bo_nao, "SELECT ma FROM ket_noi ORDER BY rowid"):
        goi_tim(bo_nao, h["ma"], cho)


async def chay_nen() -> None:
    """Kết nối có từ trước được bù logo lúc Zero mở, chưa có thì mỗi ngày thử lại một lần."""
    await asyncio.sleep(CHO_LUC_MO)
    while True:
        for b in kho.moi_bo_nao():
            try:
                bu(b, LAI_MOI_NGAY)
            except Exception:
                nhat_ky.log.exception("Không bù được logo cho trợ lý %s", b)
        await asyncio.sleep(3600)


# ---------- cho trang ----------
@cache
def _dau(ma: str) -> str:
    return hashlib.sha256(cat_san(f"kho:{ma}")[1]).hexdigest()[:8]


def dia_chi_kho(ma: str) -> str:
    return f"/api/ung-dung/hinh/{ma}?v={_dau(ma)}"


def dia_chi(bo_nao: str, h: dict) -> dict:
    """{hinh, hinh_cho}: địa chỉ logo của một kết nối. `hinh_cho` là còn đang tìm, trang hỏi lại vài lần."""
    if h["dich_vu"] in nguon():
        return {"hinh": dia_chi_kho(h["dich_vu"]), "hinh_cho": False}
    co, cho = kho.mot(bo_nao, "SELECT nguon, du FROM ud_hinh WHERE ket_noi=?", h["ma"]), (bo_nao, h["ma"]) in _dang
    co_hinh = bool(co and co["nguon"])
    if not co_hinh and not cho:
        return {"hinh": "", "hinh_cho": False}
    dau = hashlib.sha256(co["du"]).hexdigest()[:8] if co_hinh else ""
    return {"hinh": f"/api/ket-noi/{h['ma']}/hinh?bo_nao={bo_nao}" + (f"&v={dau}" if dau else ""), "hinh_cho": not co_hinh}


def cua(bo_nao: str, ma: str) -> tuple[str, bytes] | None:
    h = kho.mot(bo_nao, "SELECT k.dich_vu, h.nguon, h.loai, h.du FROM ket_noi k LEFT JOIN ud_hinh h ON h.ket_noi=k.ma WHERE k.ma=?", ma)
    if h and h["dich_vu"] in nguon():
        return cat_san(f"kho:{h['dich_vu']}")
    return (h["loai"], h["du"]) if h and h["nguon"] else None


def theo_slug(bo_nao: str, slug: str) -> tuple[str, bytes] | None:
    """Bước công cụ trong câu trả lời chỉ mang tên viết gọn của ứng dụng. Ứng dụng đã gỡ thì còn tên trong kho để nhận ra."""
    if h := ket_noi.theo_slug(bo_nao, slug):
        return cua(bo_nao, h["ma"])
    return next((cat_san(f"kho:{m['ma']}") for m in kho_ung_dung.KHO if ket_noi.slug_cua(m["ten"]) == slug), None)
