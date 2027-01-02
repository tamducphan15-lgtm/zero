"""Xin mở trang web. Mở một trang là gửi nguyên địa chỉ của nó đi, nên địa chỉ model tự ghép thì người bấm. Người cho được cả một nơi trong đúng một cuộc: đúng tên miền, kho mã thì đúng chủ và kho, chỉ để đọc.
Địa chỉ mang dữ liệu của người dùng thì vẫn hỏi, dù nơi đó đã được cho."""

import asyncio
import ipaddress
import json
import re
from urllib.parse import parse_qsl, unquote, urlsplit

from . import kho, luot, phep
from .phep import khong_dau

GOM = 0.25  # giây đợi các lời gọi cùng lúc để hỏi chung một thẻ
# Trang chứa mã của nhiều người: cho cả tên miền là cho luôn kho của người lạ. Mỗi nơi: số phần đầu đường dẫn phải bỏ, và tên chung của các địa chỉ cùng một kho
_KHO_MA = {
    "github.com": (0, "github.com"),
    "raw.githubusercontent.com": (0, "github.com"),
    "codeload.github.com": (0, "github.com"),
    "api.github.com": (1, "github.com"),
    "gitlab.com": (0, "gitlab.com"),
    "bitbucket.org": (0, "bitbucket.org"),
    "codeberg.org": (0, "codeberg.org"),
    "huggingface.co": (0, "huggingface.co"),
}
_KHONG_PHAI_CHU = {
    "search",
    "orgs",
    "topics",
    "settings",
    "marketplace",
    "login",
    "features",
    "sponsors",
    "users",
    "apps",
    "explore",
    "trending",
    "collections",
    "notifications",
    "new",
    "about",
    "enterprise",
    "contact",
    "datasets",
    "spaces",
    "models",
    "docs",
    "api",
    "gist",
}
_HOI_TUNG_CAI = {
    "gist.github.com",
    "gist.githubusercontent.com",
    "objects.githubusercontent.com",
    "cdn.jsdelivr.net",
    "unpkg.com",
    "esm.sh",
}  # ai cũng đặt được thứ của mình ở đó mà tên miền không nói của ai
_O_THUONG = {
    "page",
    "p",
    "tab",
    "lang",
    "hl",
    "plain",
    "raw",
    "ref",
    "sort",
    "order",
    "v",
    "version",
    "start",
    "offset",
    "limit",
    "per_page",
}
_MA_BAN = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


def noi(url: str) -> str:
    """Nơi mà một lần cho phủ tới: "bao.example", "github.com/chủ/kho". Trống là địa chỉ này phải hỏi riêng từng lần."""
    try:
        u = urlsplit(url)
        may, cong = (u.hostname or "").rstrip(".").encode("idna").decode().lower(), u.port
    except (ValueError, UnicodeError):
        return ""
    duong = unquote(unquote(u.path))
    if (
        u.scheme not in ("http", "https")
        or "@" in u.netloc
        or "\\" in unquote(url)
        or "." not in may
        or {".", ".."} & set(duong.split("/"))
        or re.search(r"%(?:25)*(?:2f|5c)", url, re.I)
        or _la_so(may)
        or may in _HOI_TUNG_CAI
    ):
        return ""
    if may in _KHO_MA:
        bo, ten = _KHO_MA[may]
        phan = [x for x in duong.split("/-/")[0].lower().split("/") if x][bo:]
        if (
            may == "api.github.com"
            and not duong.startswith("/repos/")
            or len(phan) < 2
            or phan[0] in _KHONG_PHAI_CHU
            or cong not in (None, 443)
            or u.scheme != "https"
        ):
            return ""
        return "/".join([ten, *(phan if may == "gitlab.com" else phan[:2])]).removesuffix(".git")
    thuong = {"https": 443, "http": 80}[u.scheme]
    return ("http://" if u.scheme == "http" else "") + may + (f":{cong}" if cong not in (None, thuong) else "")


def _la_so(may: str) -> bool:
    try:
        return bool(ipaddress.ip_address(may))
    except ValueError:
        return may.rsplit(".", 1)[-1].isdigit()


def _loi(chu: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", khong_dau(chu)))


def _ten_rieng(chu: str) -> list[str]:
    """Các cụm viết hoa liền nhau trong lời người dùng, như tên người, tên công ty."""
    return [_loi(m[0]) for m in re.finditer(r"\b[^\W\d_a-z]\w*(?:[ \t]+[^\W\d_a-z]\w*)+", chu) if all(t[0].isupper() for t in m[0].split())]


def kem_du_lieu(url: str, du_lieu: str, loi_nguoi: str) -> bool:
    """Địa chỉ này có mang theo dữ liệu của người dùng không: thư điện tử, số điện thoại, tên hay số có trong tài liệu và ứng dụng đã đọc ở cuộc này, chữ bị mã hoá. Không chắc thì coi là có.
    `du_lieu`: chữ đã đọc từ tệp, ứng dụng. `loi_nguoi`: các câu người dùng đã nhắn."""
    u = urlsplit(url)
    o = parse_qsl(u.query, keep_blank_values=True)
    if "@" in u.netloc or u.query and not o or any(k.lower() not in _O_THUONG or not re.fullmatch(r"[\w.-]{0,40}", v) for k, v in o):
        return True
    n = noi(url)
    dau = len(n.split("/")) - 1 if n and u.hostname in _KHO_MA else 0  # chủ và kho thì người đã đọc trên thẻ
    doan = [x for x in unquote(unquote(u.path)).split("/") if x][dau:] + [v for _, v in o]
    if phep.dia_chi(" ".join(doan)):
        return True
    dl, rieng = f" {_loi(du_lieu)} ", _ten_rieng(loi_nguoi)
    for x in doan:
        so = re.findall(r"(?<!\d)\d(?:[ ._-]?\d){8,11}(?!\d)", x)
        if any(phep.nhay_cam(x)) or not _MA_BAN.fullmatch(x) and (so or re.search(r"[A-Za-z0-9+=]{33,}", x)):
            return True
        chu = _loi(re.sub(r"\.\w{1,5}$", "", x))
        if len(chu) >= 6 and " " in chu and f" {chu} " in dl or any(f" {t} " in f" {chu} " for t in rieng):
            return True
        if any(len(s) >= 5 and f" {s} " in dl for s in re.findall(r"\d+", x)) or any(f" {cum} " in dl for cum in _cum_ba(chu)):
            return True
    return False


def _cum_ba(chu: str) -> list[str]:
    """Mọi cụm ba tiếng liền nhau: tên người nằm lẫn trong một đường dẫn dài."""
    t = chu.split()
    return [cum for i in range(len(t) - 2) if len(cum := " ".join(t[i : i + 3])) >= 10]


# ---------- sổ ----------
def da_cho(bo_nao: str, hoi_thoai: str, url: str) -> bool:
    return bool(hoi_thoai and (n := noi(url)) and kho.mot(bo_nao, "SELECT 1 FROM at_trang WHERE hoi_thoai=? AND noi=?", hoi_thoai, n))


def _cac_url(tham_so: dict) -> list[str]:
    return tham_so.get("urls") or [tham_so["url"]]


def cac_noi(tham_so: dict) -> list[str]:
    return list(dict.fromkeys(filter(None, map(noi, _cac_url(tham_so)))))


def cho_ca_trang(bo_nao: str, nguoi: dict, the: dict) -> dict:
    """Người vừa bấm cho cả trang ở thẻ này. Trả về đủ để trang nói lại và thu lại."""
    ma = []
    for n in cac_noi(json.loads(the["tham_so"])):
        kho.ghi(
            bo_nao,
            "INSERT OR IGNORE INTO at_trang(ma, hoi_thoai, noi, nguoi, luc) VALUES(?,?,?,?,?)",
            kho.ma_moi(),
            the["hoi_thoai"],
            n,
            nguoi["ma"],
            kho.bay_gio(),
        )
        ma.append(kho.mot(bo_nao, "SELECT ma, noi FROM at_trang WHERE hoi_thoai=? AND noi=?", the["hoi_thoai"], n))
    return {"trang": ma}


# ---------- thẻ ----------
async def xin(l: "luot.Luot", cac_url: list[str], buoc: str, mang_du_lieu, ca_trang: bool = True) -> tuple[bool, str]:
    """Hỏi người về các địa chỉ này. Các lời gọi tới cùng lúc, kể cả của agent phụ, nằm chung một thẻ. `mang_du_lieu(url)`: xem `kem_du_lieu`. `ca_trang`: thẻ có nút cho cả trang."""
    doi = asyncio.get_running_loop().create_future()
    g = l.goc
    g.xin_trang.append((l, buoc, cac_url, mang_du_lieu, ca_trang, doi))
    if len(g.xin_trang) == 1:
        g.viec_xin_trang = asyncio.create_task(_hoi_dan(g))
    return await doi


async def _hoi_dan(g: "luot.Luot") -> None:
    try:
        while g.xin_trang:
            await asyncio.sleep(GOM)
            nhom = [x for x in g.xin_trang if x[4] == g.xin_trang[0][4]]
            try:
                kq = await _mot_the(g, nhom)
            except Exception as e:  # hỏng ở đây mà không trả lời thì mọi lời gọi đứng đợi mãi
                kq = dict.fromkeys(map(id, nhom), (False, f"Chưa hỏi được: {e}"))
            for x in nhom:
                g.xin_trang.remove(x)
                if not x[5].done():
                    x[5].set_result(kq[id(x)])
    finally:
        for x in g.xin_trang:
            x[5].cancel()
        g.xin_trang.clear()


async def _mot_the(g: "luot.Luot", nhom: list) -> dict[int, tuple[bool, str]]:
    ca = nhom[0][4]
    con = {
        id(x): [u for u in x[2] if not (ca and da_cho(g.bo_nao, g.hoi_thoai, u) and not x[3](u))] for x in nhom
    }  # vừa được cho ở thẻ ngay trước
    cac = list(dict.fromkeys(u for x in nhom for u in con[id(x)]))
    if not cac:
        return dict.fromkeys(con, (True, ""))
    kin = [u for x in nhom for u in con[id(x)] if x[3](u)]
    dau = next(x for x in nhom if con[id(x)])
    can_cu = "\n".join(
        filter(
            None,
            [
                f"LƯU Ý: {'địa chỉ này' if len(cac) == 1 else f'{len(set(kin))} địa chỉ'} có kèm dữ liệu của bạn hoặc phần tìm kiếm. Mở ra là gửi dữ liệu đó cho trang kia."
                * bool(kin),
                "Chỉ để đọc. Địa chỉ không có trong lời bạn hay trong kết quả tìm."
                if ca
                else "Địa chỉ này không có trong lời bạn hay trong kết quả tìm. Mở ra là gửi nguyên địa chỉ cho trang đó.",
            ],
        )
    )
    kq = await luot.hien_the(
        dau[0],
        f"Đọc {len(cac)} trang web" if len(cac) > 1 else "Mở một địa chỉ chưa ai đưa",
        "mcp__zero__fetch_url",
        {"urls": cac} if len(cac) > 1 else {"url": cac[0]},
        dau[1],
        "ca_trang" if ca and not kin and cac_noi({"urls": cac}) else "",
        can_cu,
    )
    if not kq[0]:
        for x in nhom:
            if con[id(x)] and x[1]:
                x[0].tu_choi.add(x[1])
    return {k: kq if v else (True, "") for k, v in con.items()}
