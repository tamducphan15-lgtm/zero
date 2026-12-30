"""Đọc số viết kiểu Việt."""
import re
from dataclasses import dataclass

_BAC = {"nghìn": 1e3, "ngàn": 1e3, "k": 1e3, "triệu": 1e6, "tr": 1e6, "củ": 1e6, "tỷ": 1e9, "tỉ": 1e9}
_SO = re.compile(r"(?<![\w.,/:\-–])(\d{1,3}(?:[.,  ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)"
                 r"(?:\s?(nghìn|ngàn|triệu|tỷ|tỉ|k|tr|củ)(\d{1,3})?(?![^\W\d_]))?(?:\s?(%|phần trăm|đồng|đ|vnđ|vnd|₫|usd|\$)(?!\w))?", re.I)
_NGAY = re.compile(r"\d{4}-\d{1,2}-\d{1,2}(?:[T ]\d\d:\d\d(?::\d\d)?\S*)?|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b|\b\d{1,2}[/-](?:19|20)\d\d\b|\b\d{1,2}(?::\d\d){1,2}\b|\b\d{1,2}h\d{0,2}\b|"
                   r"\b(?:ngày|tháng|quý|năm)\s+\d{1,4}\b", re.I)
_HON = re.compile(r"(?:hơn|trên|gần|ngót|xấp xỉ|khoảng|cỡ|~)\s*$", re.I)


@dataclass
class So:
    chu: str
    gia: list[tuple[float, float]]  # (giá trị, sai số cho phép theo số chữ số đã viết). "5.395" có hai cách đọc: 5395 và 5,395
    phan_tram: bool
    dang_ke: bool  # tiền, phần trăm, hoặc từ một nghìn trở lên; số nhỏ và số đếm thì không xét


def _gia(chu: str) -> list[tuple[float, float]]:
    """Các cách đọc: (giá trị, đơn vị của chữ số cuối)."""
    chu = re.sub(r"[  ]", ".", chu)
    phan = re.split(r"[.,]", chu)
    if len(phan) == 1:
        return [(float(chu), 1.0)]
    ra = []
    if all(len(p) == 3 for p in phan[1:]) and len(set(re.findall(r"[.,]", chu))) == 1:
        ra.append((float("".join(phan)), 1.0))
    if len(phan) == 2 or len(set(re.findall(r"[.,]", chu))) == 2:
        ra.append((float("".join(phan[:-1]) + "." + phan[-1]), 10.0 ** -len(phan[-1])))
    return ra or [(float("".join(phan)), 1.0)]


def doc_so(chu: str) -> list[So]:
    ra = []
    for m in _SO.finditer(_NGAY.sub(lambda k: "¤" * len(k[0]), chu)):
        so, bac, le, vi = m.groups()
        he = _BAC.get((bac or "").lower(), 1.0)
        cach = _gia(so)
        if bac and not le and len(cach) == 2 and bac.lower() != "k":
            cach = cach[1:]  # "7.341 triệu" thì dấu chấm là phần lẻ
        if le:  # 7tr3, 7tr341
            cach = [(float(so) + int(le) / 10 ** len(le), 10.0 ** -len(le))]
        pt = (vi or "").lower() in ("%", "phần trăm")
        long_ = 1.0 if _HON.search(chu[:m.start()]) else 0.51
        gia = [(g * he, dv * he * long_) for g, dv in cach]
        lon, sai = gia[0]
        if he == 1 and not pt and lon >= 1000:  # 6.243.000 là số đã làm tròn tới nghìn
            tron = 10 ** (len(str(int(lon))) - len(str(int(lon)).rstrip("0")))
            gia[0] = (lon, max(sai, min(tron * 0.51, lon * 0.001)))
        nam = re.fullmatch(r"(?:19|20)\d\d", so) and not vi and not bac
        ra.append(So(m[0].strip(), gia, pt, bool(pt or bac or vi or lon >= 1000) and not nam and lon > 0 and not (pt and lon in (50, 100))))
    return ra
