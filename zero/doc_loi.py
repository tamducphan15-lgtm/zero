"""Chữ thành lời: bỏ dấu Markdown, đọc số, tiền, ngày giờ như người nói, tách câu để đọc dần. Hàm thuần, không gọi mạng."""

import re

_SO = "không một hai ba bốn năm sáu bảy tám chín".split()
_BAC = ("", " nghìn", " triệu", " tỷ")
_DOAN_DAU = re.compile(r"\s*([^\n*`\[|#]{11,80}?[^\d\n*`\[|#][,;:])\s+(?=\S)")
CAU_DAI = 220  # câu dài hơn thì ngắt ở dấu phẩy, để tiếng đầu tiên tới sớm


def _ba(n: int, du: bool) -> str:
    """Một nhóm ba chữ số. `du`: đọc cả hàng trăm bằng không, vì trước đó còn nhóm lớn hơn."""
    tram, chuc, le = n // 100, n // 10 % 10, n % 10
    ra = [f"{_SO[tram]} trăm"] if tram or du else []
    if chuc > 1:
        ra.append(f"{_SO[chuc]} mươi")
    elif chuc:
        ra.append("mười")
    elif le and ra:
        ra.append("lẻ")
    if le:
        ra.append("mốt" if le == 1 and chuc > 1 else "lăm" if le == 5 and chuc else _SO[le])
    return " ".join(ra)


def so_ra_chu(n: int) -> str:
    if n < 0:
        return "âm " + so_ra_chu(-n)
    if n < 10:
        return _SO[n]
    if n >= 10**12:
        dau, duoi = divmod(n, 10**9)
        return f"{so_ra_chu(dau)} tỷ {so_ra_chu(duoi) if duoi else ''}".strip()
    nhom, ra = [], []
    while n:
        n, x = divmod(n, 1000)
        nhom.append(x)
    for i in range(len(nhom) - 1, -1, -1):
        if nhom[i]:
            ra.append(_ba(nhom[i], bool(ra)) + _BAC[i])
    return " ".join(ra)


def _so(chu: str) -> str:
    """1.250.000, 1,250,000, 12,5, 3.75 đều đọc được. Dấu nào đứng trước đúng ba chữ số thì là dấu ngăn nghìn."""
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", chu):
        chu = chu.replace(".", "")
    elif re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", chu):
        chu = chu.replace(",", "")
    nguyen, _, le = chu.replace(",", ".").partition(".")
    if le:
        return f"{so_ra_chu(int(nguyen))} phẩy {so_ra_chu(int(le)) if len(le) < 3 and le[0] != '0' else _tung_so(le)}"
    return _tung_so(nguyen) if len(nguyen) > 1 and nguyen[0] == "0" else so_ra_chu(int(nguyen))


def _tung_so(chu: str) -> str:
    return " ".join(_SO[int(c)] for c in chu if c.isdigit())


_N = r"\d+(?:[.,]\d+)*"
_DON_VI = {
    "%": "phần trăm",
    "đ": "đồng",
    "₫": "đồng",
    "vnđ": "đồng",
    "vnd": "đồng",
    "k": "nghìn",
    "tr": "triệu",
    "triệu": "triệu",
    "tỷ": "tỷ",
    "tỉ": "tỷ",
    "km": "ki lô mét",
    "m2": "mét vuông",
    "m²": "mét vuông",
    "m3": "mét khối",
    "kg": "ki lô gam",
    "g": "gam",
    "cm": "xăng ti mét",
    "mm": "mi li mét",
    "ml": "mi li lít",
    "l": "lít",
    "m": "mét",
    "gb": "ghi ga bai",
    "mb": "mê ga bai",
    "°c": "độ C",
    "km/h": "ki lô mét một giờ",
    "usd": "đô la",
    "h": "giờ",
    "p": "phút",
}
_DV = "|".join(sorted(map(re.escape, _DON_VI), key=len, reverse=True))


def _ngay(m: re.Match) -> str:
    d, t, n = int(m[2]), int(m[3]), m[4]
    if m[5] or not (1 <= d <= 31 and 1 <= t <= 12):
        return f"{m[1] or ''}{so_ra_chu(d)} trên {so_ra_chu(t)}{m[5] or ''}"
    dau = m[1] or ("" if n is None else "ngày ")
    return f"{dau}{'mùng ' if d <= 10 else ''}{so_ra_chu(d)} tháng {'tư' if t == 4 else so_ra_chu(t)}{f' năm {so_ra_chu(int(n))}' if n else ''}"


def _gio(m: re.Match) -> str:
    g, p = int(m[1]), int(m[2])
    return m[0] if g > 24 or p > 59 else f"{so_ra_chu(g)} giờ{f' {so_ra_chu(p)}' if p else ''}{' phút' if 0 < p < 10 else ''}"


_LUAT = [
    (re.compile(r"\b(\d{4})-(\d\d)-(\d\d)\b"), lambda m: f"{m[3]}/{m[2]}/{m[1]}"),
    (
        re.compile(
            r"(\b[Nn]gày |\b[Mm]ùng )?(?<![\d/.,])(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?![\d/])( (?:đơn|cái|người|mục|bài|phần|khách|điểm|sao|việc|câu|ca|lần|cửa hàng|bộ|ngày|buổi)\b)?"
        ),
        _ngay,
    ),
    (re.compile(r"\b(\d{1,2})(?::|h|g)([0-5]\d)(?::\d\d)?\b"), _gio),
    (re.compile(r"(?<![\d.,])(?:\+84|0)\d(?:[ .]?\d){7,9}(?![\d.,]*\d)"), lambda m: _tung_so(m[0].replace("+84", "0"))),
    (
        re.compile(r"\b(\d+)(tr|tỷ|tỉ)(\d)\b", re.I),
        lambda m: f"{so_ra_chu(int(m[1]))} {_DON_VI[m[2].lower()]} {'rưỡi' if m[3] == '5' else 'tư' if m[3] == '4' else _SO[int(m[3])]}",
    ),
    (re.compile(rf"\$\s?({_N})"), lambda m: f"{m[1]} usd"),
    (
        re.compile(rf"(?<![^\W\d]-\d)(?<![^\W\d]-\d\d)(?<=\d)({_DV})?\s?[-–]\s?(?={_N}(?:\s?(?:{_DV}))?(?![\w-]))", re.I),
        lambda m: f"{m[1] or ''} đến ",
    ),
    (
        re.compile(
            rf"(?<![\w.,])([-−])?({_N})(?:\s?({_DV})(?![\w²]))?(?:/(tháng|năm|ngày|tuần|giờ|người|đơn|cái|kg|m2|lần|chiếc|hộp|bộ))?", re.I
        ),
        lambda m: (
            f"{'âm ' if m[1] else ''}{_so(m[2])}{' ' + _DON_VI[m[3].lower()] if m[3] else ''}{' một ' + {'kg': 'ki lô gam', 'm2': 'mét vuông'}.get(m[4].lower(), m[4]) if m[4] else ''}"
        ),
    ),
]
_KY_HIEU = [
    (re.compile(a), b)
    for a, b in (
        (r"\s*(?:→|->|=>)\s*", ", thành "),
        (r"\s*≈\s*", " khoảng "),
        (r"\s*≥\s*", " từ "),
        (r"\s*≤\s*", " tối đa "),
        (r"\s&\s", " và "),
        (r"(?<=\w)\s*=\s*(?=\w)", " bằng "),
        (r"(?<=\s)[+](?=\s)", "cộng"),
        (r"\s+[·|–—]\s+|\s+-\s+", ", "),
        (r"[\"“”«»]", ""),
        (r"\s*\(\s*", ", "),
        (r"\s*\)(?=[.,;:!?])|\)", ""),
        (r"/(?=\s)|(?<=\s)/", " "),
        (r"\bTP\.?\s?HCM\b", "thành phố Hồ Chí Minh"),
    )
]
_HINH = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\u2b00-\u2bff\ufe0f\u200d\u20e3]")


def _dong_bang(cum: list[str]) -> str:
    hang = [[o.strip() for o in d.strip().strip("|").split("|")] for d in cum if not re.fullmatch(r"[\s|:-]+", d)]
    than = hang[1:]
    if not 0 < len(than) <= 5 or len(hang[0]) > 4:
        return f"Có một bảng {len(than)} dòng, xem trên màn hình."
    return "\n".join(
        ", ".join(o if not i or len(h) == 2 else f"{t} {o}" for i, (t, o) in enumerate(zip(hang[0], h)) if o) + "." for h in than
    )


def loi(chu: str) -> str:
    """Markdown thành chữ để đọc thành tiếng, mỗi dòng một ý có dấu kết câu."""
    chu = re.sub(r"```.*?(?:```|\Z)", "\nCó một đoạn mã, xem trên màn hình.\n", chu, flags=re.S)
    chu = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", chu)
    chu = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]|\[([^\]]+)\]\([^)]*\)", lambda m: m[1] or m[2], chu)
    chu = re.sub(r"https?://[^\s)]+", "đường dẫn", chu)
    chu = _HINH.sub("", re.sub(r"<[^>\n]+>", " ", chu))
    ra, bang = [], []
    for d in [*chu.splitlines(), ""]:
        if d.strip().startswith("|"):
            bang.append(d)
            continue
        if bang:
            ra.append(_dong_bang(bang))
            bang = []
        d = re.sub(r"^\s*(?:#{1,6}\s+|>\s?|[-*+]\s+(?:\[[ xX]\]\s+)?|(\d+)[.)]\s+)", lambda m: f"{m[1]}, " if m[1] else "", d)
        ra.append(re.sub(r"[*`~]+|(?<!\w)_+|_+(?!\w)", "", d))
    dong = []
    for d in "\n".join(ra).splitlines():
        for mau, thay in _LUAT + _KY_HIEU:
            d = mau.sub(thay, d)
        d = re.sub(r"\s+([,.;:!?])", r"\1", re.sub(r"[,\s]*,\s*", ", ", re.sub(r"\s+", " ", d))).strip(" ,-_")
        if re.search(r"\w", d):
            dong.append(d if d[-1] in ".!?…:;" else d + ".")
    return "\n".join(dong)


def tach(chu: str, het: bool = True) -> tuple[list[str], str]:
    """Các câu đọc được ngay và phần còn dở (chữ gốc, chưa qua `loi`). `het`: không còn chữ nào tới nữa."""
    if chu.count("```") % 2 and not het:
        dau, _, duoi = chu.rpartition("```")
        ra, con = tach(dau, False)
        return ra, con + "```" + duoi
    ra, dau = [], 0
    for m in re.finditer(r"[.!?…]+[)\"”*_]*(?=\s)|\n+", chu):
        doan = chu[dau : m.end()]
        if (
            m[0][0] == "."
            and re.search(r"(?:^|\s)(?:\d+|[A-ZĐ]|TP|vd|v\.v|Mr|Ms|Dr)\.[)\"”*_]*$", doan)
            or "\n" in m[0]
            and _trong_bang(chu, m, het)
        ):
            continue
        if doan.strip():
            ra.append(doan)
        dau = m.end()
    con = chu[dau:]
    if het and con.strip():
        ra, con = [*ra, con], ""
    elif len(con) > CAU_DAI and (i := con.rfind(", ", 40, CAU_DAI)) > 0:
        ra, con = [*ra, con[: i + 1]], con[i + 1 :]
    return ra, con


def _trong_bang(chu: str, m: re.Match, het: bool) -> bool:
    """Đang ở giữa bảng, hay chưa biết dòng sau có phải bảng không: giữ cả bảng làm một."""
    truoc = chu[: m.start()].rsplit("\n", 1)[-1].lstrip().startswith("|")
    sau = chu[m.end() :].lstrip(" ")
    return truoc and (sau.startswith("|") or not sau and not het)


def doan_dau(chu: str) -> tuple[str, str]:
    """Lúc gọi thoại, câu đầu cắt ở dấu phẩy đầu tiên để có tiếng sớm. Trả về (đoạn đầu, phần còn lại), chưa cắt được thì đoạn đầu trống."""
    m = _DOAN_DAU.match(chu)
    return (m[1], chu[m.end() :]) if m else ("", chu)
