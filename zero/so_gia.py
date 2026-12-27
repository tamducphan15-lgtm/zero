"""Đọc giá món, giờ mở cửa, phí giao trong một đoạn chữ hay một bảng, kèm đúng chỗ con số nằm để đổi được nó mà không đụng chữ nào khác. Hàm thuần, không gọi model.

Một điều là (loại, tên, cỡ): ("gia", "muoi may", "M"), ("gio", "chu nhat", "mo"), ("phi", "", ""). Hai chỗ cùng điều mà khác số là một chỗ còn cũ.
Chỗ nào không chắc đang nói cùng một thứ thì mang theo lý do (`ngo`) để người quyết, không bao giờ tự đoán."""
import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import date, timedelta

from . import kho, kiem_khach

_DAU_THANH = str.maketrans("", "", "\u0300\u0301\u0303\u0309\u0323")


@dataclass(frozen=True)
class So:
    """Một con số tìm thấy: nó nói điều gì, đang là bao nhiêu, nằm ở đâu trong đoạn chữ."""
    loai: str  # gia | gio | phi
    ten: str
    co: str
    gia: int  # đồng, hay phút trong ngày
    a: int
    z: int
    ngo: str = ""

    @property
    def khoa(self) -> tuple[str, str, str]:
        return self.loai, self.ten, self.co


@dataclass(frozen=True)
class _Tien:
    a: int  # chỗ của riêng con số, không kể đơn vị
    z: int
    het: int  # hết cả đơn vị
    gia: int
    tran: bool  # viết trơ "42", chưa chắc là tiền


# ---------- tiền, giờ ----------
_TIEN = re.compile(r"(?<![\w.,/:+-])(\d{1,3}(?:[.,]\d{3})+|\d{1,9}(?:[.,]\d{1,2})?)(?:[\s\u00a0]?(đồng|vnđ|vnd|₫|đ|nghìn|ngàn|nghin|ngan|k|triệu|trieu|tr)(?!\w))?(?![\w%/]|[.,:]\d|\s?%)", re.I)
_DEM = re.compile(r"\s*(?:ly|cốc|ống|cái|chiếc|hộp|phần|suất|người|khách|kg|ký|gam|gram|g|ml|lít|lần|bước|chỗ|bàn|bộ|gói|túi|km|m|giờ|h|phút|ngày|tháng|năm|tuổi|món|đơn|xe)\b", re.I)


def cac_tien(chu: str) -> list[_Tien]:
    ra = []
    for m in _TIEN.finditer(chu):
        don = kho.bo_dau(m[2] or "").lower()
        nhom = bool(re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", m[1]))
        so = float(re.sub(r"[.,]", "", m[1]) if nhom else m[1].replace(",", "."))
        gia = so * (1000 if don in ("k", "nghin", "ngan") else 1_000_000 if don in ("trieu", "tr") else 1)
        if m[1].startswith("0") or not don and _DEM.match(chu, m.end()):
            continue
        ra.append(_Tien(m.start(1), m.end(1), m.end(), round(gia), not don and gia < 1000))
    return ra


def viet_tien(cu: str, sau: str, moi: int) -> str:
    """Con số mới viết đúng kiểu con số cũ: "39.000" thành "42.000", "39" của "39k" thành "42". `sau` là chữ đứng ngay sau con số cũ."""
    don = re.match(r"[\s\u00a0]?(nghìn|ngàn|nghin|ngan|k|triệu|trieu|tr)(?!\w)", sau, re.I)
    nhom = re.fullmatch(r"\d{1,3}(?:([.,])\d{3})+", cu)
    gon = lambda x: f"{x:g}".replace(".", ",")  # noqa: E731
    if don:
        return gon(moi / (1_000_000 if kho.bo_dau(don[1]).lower().startswith("tr") else 1000))
    if nhom:
        return f"{moi:,}".replace(",", nhom[1])
    return gon(moi / 1000) if float(cu.replace(",", ".")) < 1000 else str(moi)


def tien(so: int) -> str:
    return f"{so:,} đ".replace(",", ".")


def cac_gio(chu: str) -> list[tuple[int, int, set[int], re.Match]]:
    return [(m.start(), m.start() + len(m[0].rstrip()), p, m) for m in kiem_khach._GIO.finditer(chu) if (p := kiem_khach._phut(m))]


def viet_gio(m: re.Match, moi: int) -> str:
    """Giờ mới viết đúng kiểu giờ cũ: "6h30", "06:30", "6 giờ 30", "9 giờ tối"."""
    cu, g, p, buoi = m[0], moi // 60, moi % 60, kho.bo_dau(m[4] or "")
    if buoi in ("chieu", "toi", "dem") and g > 12 or buoi == "trua" and g > 12:
        g -= 12
    elif buoi and not (buoi == "sang" and g < 12):
        cu = cu[:m.start(4) - m.start()].rstrip()
    gio = f"{g:02}" if len(m[1]) == 2 and m[1][0] == "0" or ":" in cu and len(m[1]) == 2 else str(g)
    dau = re.match(r"\d{1,2}(\s?)(h|giờ|gio|:)(\s?)", cu, re.I)
    phut = f"{p:02}" if p or dau[2] == ":" else ""
    giua = dau[3] if m[2] else " " if dau[2].lower().startswith("gi") else ""
    than = f"{gio}{dau[1]}{dau[2]}{giua + phut if phut else ''}"
    return than + (cu[m.start(4) - m.start() - 1:].rstrip() if m[4] and len(cu) == len(m[0]) else "")


def gio(phut: int) -> str:
    return f"{phut // 60} giờ" + (f" {phut % 60:02}" if phut % 60 else "")


# ---------- món ----------
def _am(chu: str) -> str:
    """Một chữ, bất kể dấu thanh đặt ở đâu: "hoà" với "hòa" là một."""
    tach = unicodedata.normalize("NFD", chu.lower())
    return unicodedata.normalize("NFC", tach.translate(_DAU_THANH)) + "".join(sorted(c for c in tach if c in "\u0300\u0301\u0303\u0309\u0323"))


class SoMon:
    """Các món tiệm đang bán, và mọi cách gọi của nó."""

    def __init__(self, ten: dict[str, str]):
        """`ten`: cách gọi → tên chính."""
        self.nhan, self._theo = {}, {}
        for goi, chinh in ten.items():
            if tu := re.findall(r"\w+", goi):
                khoa = kiem_khach.gon(chinh)
                self.nhan.setdefault(khoa, chinh)
                self._theo.setdefault(kho.bo_dau(tu[0]).lower(), {}).setdefault(tuple(map(_am, tu)), khoa)

    def tim(self, chu: str) -> list[tuple[int, int, str]]:
        """Chỗ nào nhắc tới món nào: tên dài trước, "Bạc xỉu đá" không bị đọc thành "Bạc xỉu"."""
        tu = [(m[0], m.start(), m.end()) for m in re.finditer(r"\w+", chu)]
        tron, ra, i = chu.isascii(), [], 0
        while i < len(tu):
            hop = max(((len(t), k) for t, k in self._theo.get(kho.bo_dau(tu[i][0]).lower(), {}).items() if len(t) <= len(tu) - i
                       and all(_am(w[0]) == x or tron and w[0].lower() == kho.bo_dau(x).lower() for w, x in zip(tu[i:], t))), default=None)
            if hop:
                ra.append((tu[i][1], tu[i + hop[0] - 1][2], hop[1]))
            i += hop[0] if hop else 1
        return ra


_TEN_CO = {"S": "cỡ nhỏ", "M": "cỡ vừa", "L": "cỡ lớn", "XL": "cỡ rất lớn"}
_CHU_CO = {"nhỏ": "S", "nho": "S", "s": "S", "vừa": "M", "vua": "M", "m": "M", "trung": "M", "lớn": "L", "lon": "L", "l": "L", "bự": "L", "xl": "XL"}
_CO = re.compile(r"(?<!\w)(cỡ|size|sz|ly|loại|co)?\s*\(?(nhỏ|vừa|trung|lớn|bự|nho|vua|lon|S|M|L|XL)(?!\w)", re.I)
_CO_TRON = re.compile(r"\s*\(?(?:(?:cỡ|size|sz|ly|loại|co)\s*)?(nhỏ|vừa|trung|lớn|bự|nho|vua|lon|s|m|l|xl)\)?\s*", re.I)
_THEM_TEN = re.compile(r"\s+(?:nóng|đá xay|lạnh|đặc biệt|mini|combo|chay|không đường|ít đường|trứng|dừa|phô mai|bình|chai|lít|topping)\b", re.I)  # "Muối Mây nóng" chưa chắc là Muối Mây


def ten_co(co: str) -> str:
    return _TEN_CO.get(co, "")


def _co_trong(chu: str, sat_gia: bool) -> list[str]:
    """Các cỡ nói trong đoạn này. "vừa lên 42" là mới lên, không phải cỡ vừa: chữ trơ thì phải đứng sát con số."""
    ra = []
    for m in _CO.finditer(chu):
        chu_co = m[2].lower()
        if m[1] or chu_co in ("lớn", "nhỏ", "lon", "nho", "bự") and not re.match(r"\s*(?:hơn|nhất)", chu[m.end():]) or sat_gia and re.fullmatch(r"[\s:=(,\-–]*(?:là|giá)?[\s:=(]*", chu[m.end():]) or "(" in m[0]:
            ra.append(_CHU_CO[chu_co])
    return ra


# Con số đứng sau các chữ này không phải giá bán đang dùng
_KHONG_PHAI_GIA = re.compile(r"\b(?:vốn|nhập|cost|lãi|lời|tổng|cộng|doanh thu|thu về|cọc|nợ|lương|chi phí|giá cũ|trước đây|trước là|hồi trước|hồi đó|từng bán|năm ngoái|tháng trước)\b[^\d]*$", re.I)
_GIA_RIENG = re.compile(r"\b(?:khuyến mãi|ưu đãi|giảm|combo|tết|sỉ|grab\w*|shopee\w*|app|online|sinh nhật|thành viên|từ \d+ ly)\b", re.I)
_DOI_GIA = re.compile(r"^[\s\u00a0]*(?:đ|đồng|k|nghìn|ngàn)?[\s\u00a0]*(?:lên|thành|sang|xuống|còn|->|→|=>)(?:\s+(?:còn|thành|lên|là))?[\s\u00a0]*$", re.I)


_NOI_GIA = re.compile(r"(?:\W|\b(?:cỡ|size|sz|ly|loại|nhỏ|vừa|trung|lớn|bự|s|m|l|xl|và|còn|hoặc|hay|giá|là|bán|đ|đồng|vnđ|vnd|k|nghìn|ngàn|một|mỗi|lên|thành|nay|mới|thì|cho|co|vua|lon|nho|va|con|gia|la)\b)*", re.I)  # giữa hai giá của cùng một món; có chữ khác chen vào là đã sang một món Zero chưa biết tên


NHIEU_LY = "nói về nhiều ly một lúc"


def gia_trong_dong(chu: str, mon: SoMon, chi_gia: set[int] | None = None) -> list[So]:
    """Giá món viết thành câu: "Muối Mây: cỡ vừa 39.000đ, cỡ lớn 45.000đ". `chi_gia`: chữ của trang web hay mã thì chỉ nhận con số bằng một trong các giá này, kể cả viết trơ "39"."""
    nhac, ra = mon.tim(chu), []
    tien_ = [t for t in cac_tien(chu) if not t.tran or chi_gia]
    for i, (a, z, khoa) in enumerate(nhac):
        het = nhac[i + 1][0] if i + 1 < len(nhac) else len(chu)
        truoc, chung = z, []
        them = bool(_THEM_TEN.match(chu, z)) and not mon.nhan[khoa].lower().endswith(chu[z:z + 5].strip().lower())
        dem = re.search(r"(?<![\d.,])\d{1,3}\s*(?:ly|cốc|phần|x)?\s*$", chu[:a])
        for j, t in enumerate(cac := [t for t in tien_ if z <= t.a < het]):
            giua = chu[truoc:t.a]
            if len(giua) > 300 or j and not _NOI_GIA.fullmatch(giua):
                break
            sau = re.match(r"\s*\(\s*(?:(?:cỡ|size|ly)\s+)?(nhỏ|vừa|lớn|S|M|L|XL)\s*\)|\s*(?:cỡ|size|sz|ly)\s+(nhỏ|vừa|lớn|S|M|L|XL)(?!\w)(?!\s*[:=]?\s*\d)", chu[t.het:het], re.I)  # "39k (M) / 45k (L)"
            truoc = t.het + (sau.end() if sau else 0)
            if chi_gia is not None:
                gia = t.gia if t.gia in chi_gia else t.gia * 1000 if t.tran and t.gia * 1000 in chi_gia else None
                if gia:
                    ra.append(So("gia", khoa, "", gia, t.a, t.z))
                continue
            if _KHONG_PHAI_GIA.search(giua) or j + 1 < len(cac) and _DOI_GIA.match(chu[t.z:cac[j + 1].a]):
                continue
            co = _co_trong(giua, True) or ([_CHU_CO[(sau[1] or sau[2]).lower()]] if sau else []) or chung
            if j == 0 and _co_trong(giua, True) and not cac[j + 1:]:
                chung = co
            ngo = "tên món gần giống" if them else NHIEU_LY if dem else "có thể là giá riêng" if _GIA_RIENG.search(giua) else ""
            ra += [So("gia", khoa, c, t.gia, t.a, t.z, ngo) for c in co or [""]]
    return ra


# ---------- giờ mở cửa ----------
_RIENG = re.compile(r"chủ nhật|cuối tuần|(?:thứ|t)\s?(?:hai|ba|tư|năm|sáu|bảy|[2-7])\b|\bcn\b|ngày lễ|\blễ\b|\btết\b|mùng \d+|trong tuần|ngày thường|chi nhánh[^,.;\n]{0,20}", re.I)
_MO = re.compile(r"mở cửa|giờ mở|\bmở\b|hoạt động|phục vụ|giờ làm việc|mo cua|gio mo", re.I)
_DONG = re.compile(r"đóng cửa|giờ đóng|\bđóng\b|\bnghỉ lúc\b|dong cua", re.I)
_NOI_GIO = re.compile(r"\s*(?:sáng|trưa|chiều|tối|đêm)?\s*(?:tới|đến|cho tới|cho đến|toi|den|-|–|~)\s*(?:khoảng\s*)?", re.I)
_KHONG_GIO = re.compile(r"giao|đặt|họp|ca (?:sáng|chiều|tối)|có mặt|điện|đơn", re.I)


def gio_trong_dong(chu: str, muc: str = "") -> list[So]:
    """Giờ mở, giờ đóng cửa. `muc`: tên mục hay tên trang đứng trên dòng này, "Giờ mở cửa" thì dòng "6 giờ 30 tới 22 giờ" bên dưới cũng là giờ mở cửa."""
    ra, co_mo, dau = [], False, bool(_MO.search(muc) and re.search(r"giờ|gio|mở cửa|hoạt động", muc, re.I))
    for ve in re.finditer(r"[^,;.\n]+(?:[,.](?=\d)[^,;.\n]+)*", chu):
        v, cac = ve[0], cac_gio(ve[0])
        mo, dong = _MO.search(v), _DONG.search(v)
        if not cac or not (mo or dong or dau or co_mo and _RIENG.search(v)) or _KHONG_GIO.search(v):
            continue
        co_mo = True  # "Mở cửa 7:00 - 22:00, Chủ nhật 7:30 - 21:00"
        rieng = " ".join(sorted({kiem_khach.gon(x) for x in _RIENG.findall(v)}))
        for i, (a, z, phut, _) in enumerate(cac):
            noi_truoc = i > 0 and _NOI_GIO.fullmatch(v[cac[i - 1][1]:a])
            noi_sau = i + 1 < len(cac) and _NOI_GIO.fullmatch(v[z:cac[i + 1][0]])
            la_dong = bool(noi_truoc) or not noi_sau and bool(dong) and dong.start() < a and not (mo and dong.start() < mo.start() < a)
            if not (noi_truoc or noi_sau or mo or dong):
                continue
            gia = max(phut) if la_dong else min(phut)
            ra.append(So("gio", rieng, "dong" if la_dong else "mo", gia, ve.start() + a, ve.start() + z))
    return ra


# ---------- phí giao ----------
_PHI = re.compile(r"(?:phí|tiền|cước)\s+(?:giao|ship|vận chuyển)|\bship\b|giao (?:hàng|tận|trong|ngoài|xa)|phi (?:giao|ship)|miễn phí giao", re.I)
_KHONG_PHI = re.compile(r"\b(?:đơn|hoá đơn|hóa đơn|từ|trên|dưới|hơn|tối thiểu|đủ|mua|bill)\s*(?:hàng\s*)?(?:từ|trên|dưới|hơn|tối thiểu|đủ)?\s*$", re.I)
_LA_PHI = re.compile(r"(?:phí|thu|ship|giao|cước|thêm|tính|lên|xuống|còn|thành|là|giảm|tăng)\b[^\d]*$", re.I)


def phi_trong_dong(chu: str, muc: str = "") -> list[So]:
    """Phí giao hàng, không kể mức đơn tối thiểu đứng cạnh nó."""
    if not _PHI.search(chu) and not _PHI.search(muc):
        return []
    return [So("phi", "", "", t.gia, t.a, t.z) for t in cac_tien(chu) if not t.tran and not _KHONG_PHI.search(truoc := chu[:t.a]) and _LA_PHI.search(re.split(r"[.;\n]\s", truoc)[-1][-40:])]


def cac_so(chu: str, mon: SoMon, muc: str = "") -> list[So]:
    """Mọi điều một dòng chữ nói ra."""
    phi = phi_trong_dong(chu, muc)
    return sorted([*(s for s in gia_trong_dong(chu, mon) if all(s.a != p.a for p in phi)), *gio_trong_dong(chu, muc), *phi], key=lambda s: s.a)


# ---------- bảng ----------
_COT_BO = re.compile(r"vốn|nhập|cost|lãi|lời|doanh|số lượng|số ly|\bsl\b|tồn|tổng|thành tiền|đã bán|tháng|ngày|giá cũ|trước", re.I)
_BANG_SO_SACH = re.compile(r"^(?:ngày|date|số ly|số lượng|sl|doanh thu|khách|tên khách|mã đơn)$", re.I)


def gia_trong_bang(hang: list[list], mon: SoMon) -> list[tuple[int, int, So]]:
    """Giá món trong một bảng: (dòng, cột, con số). Ô là số hay chữ đều được; chỗ của con số trong ô chữ nằm ở So.a, So.z. Sổ bán hàng theo ngày thì không phải bảng giá."""
    ra, dau = [], []
    for r, d in enumerate(hang):
        chu = [str(o).strip() if o is not None else "" for o in d]
        o_mon = {c: n for c, x in enumerate(chu) if (n := _mon_cua_o(x, mon))}
        if not o_mon:
            if sum(bool(re.search(r"[^\W\d_]", x)) for x in chu) > 1 and not any(isinstance(o, int | float) for o in d):
                dau = chu
                if any(_BANG_SO_SACH.match(x) for x in dau):
                    return []
            continue
        dong_co = next((k for x in chu if x and (m := _CO_TRON.fullmatch(x)) and (k := _CHU_CO[m[1].lower()])), "")
        cho = None
        for c, o in enumerate(d):
            if c in o_mon:
                cho = o_mon[c]
            elif cho and chu[c]:
                ten_cot = dau[c] if c < len(dau) else ""
                t = _Tien(0, 0, 0, round(o), o < 1000) if isinstance(o, int | float) and not isinstance(o, bool) else next(iter(cac_tien(chu[c])), None)
                if not t or t.gia <= 0 or _COT_BO.search(ten_cot) or not ten_cot and t.tran:
                    continue
                gia = t.gia * 1000 if t.tran else t.gia
                if gia < 1000 or _CO_TRON.fullmatch(chu[c]):
                    continue
                co = cho[1] or next(iter(_co_trong(ten_cot, True)), "") or dong_co
                ngo = cho[2] or ("cột " + ten_cot if _GIA_RIENG.search(ten_cot) else "")
                lech = len(str(o)) - len(str(o).lstrip()) if isinstance(o, str) else 0
                ra.append((r, c, So("gia", cho[0], co, gia, t.a + lech, t.z + lech, ngo)))
    return ra


def _mon_cua_o(chu: str, mon: SoMon) -> tuple[str, str, str] | None:
    """Ô này là tên một món: (món, cỡ ghi luôn trong ô, vì sao chưa chắc)."""
    if not chu or len(chu) > 90 or not (nhac := mon.tim(chu)):
        return None
    a, z, khoa = nhac[0]
    con = (chu[:a] + " " + chu[z:]).strip(" .-*:|\t")
    co = next(iter(_co_trong(con, True)), "")
    thua = re.sub(r"\W+", "", _CO.sub("", con))
    return khoa, co, "tên món gần giống" if thua and not re.fullmatch(r"\d+", thua) else ""


# ---------- câu người vừa nói ----------
@dataclass(frozen=True)
class Moi:
    """Một điều vừa được nói là đổi. `cong`: `gia` là phần tăng thêm hay bớt đi. `cu`: số cũ nếu người có nói. `huong`: 1 là lên, -1 là xuống, 0 là không nói."""
    loai: str
    ten: str
    co: str
    gia: int
    cau: str
    cu: int = 0
    huong: int = 0
    cong: bool = False
    tu: str = ""  # ngày bắt đầu tính, ISO; trống là từ bây giờ
    chua_ro_ngay: str = ""  # "tuần sau", "sau Tết"


_GIA_DINH = re.compile(r"\b(?:nếu|giả sử|giả dụ|ví dụ|chẳng hạn|thử (?:tính|xem|hỏi)|lỡ|có nên|đang tính|định|dự định|tính (?:tăng|giảm|lên|đổi|cho|để)|sẽ ra sao|thì sao|thì (?:lời|lãi|còn)|bao nhiêu|mấy phần|hay là|hoặc là|chắc là|có khi|nghe nói|neu|gia su|bao nhieu)\b", re.I)
_NGUOI_KHAC = re.compile(r"\b(?:đối thủ|bên kia|bên (?:đó|họ|nó)|(?:quán|tiệm|chỗ) (?:khác|kia|bên|đối diện|người ta)|người ta|highlands|phúc long|katinat|starbucks|khách (?:trả|nói|bảo|hỏi|chê|kêu|đòi|muốn)|hồi trước|trước đây|hồi đó|năm ngoái|hôm qua|hôm kia|tuần trước|tháng trước|tuần rồi|đã từng)\b", re.I)
_TAM_THOI = re.compile(r"\b(?:khuyến mãi|ưu đãi|giảm giá (?:hôm nay|cuối tuần)|chỉ hôm nay|hôm nay thôi|riêng hôm nay|cuối tuần này|trong (?:tuần|ngày|dịp|mấy)|dịp|combo|voucher|flash|giờ vàng|bữa nay thôi|(?:tối|chiều|sáng) nay|hôm nay (?:mở|đóng|nghỉ)|mai (?:mở|đóng|nghỉ))\b", re.I)
_CHI_PHI = re.compile(r"\b(?:vốn|nhập|nguyên liệu|chi phí|mua vào|thu mua|tiền công|lương|đặt cọc|doanh thu|bán được)\b", re.I)
_DAU_HIEU = re.compile(r"\b(?:lên|tăng|giảm|xuống|hạ|đổi|sửa|chỉnh|cập nhật|thành|còn|chốt|để|bán|giá|từ nay|từ giờ|từ (?:mai|hôm nay|ngày|mùng|mồng|tuần|tháng|\d)|mới|mở cửa|đóng cửa|phí|ship|len|tang|giam|xuong|doi|thanh|gia|tu nay|phi)\b", re.I)
_NHO_LAM = re.compile(r"\b(?:sửa|đổi|cập nhật|chỉnh|làm lại|in lại|viết lại|sua|doi)\b", re.I)
_LEN, _XUONG = re.compile(r"\b(?:lên|tăng|len|tang)\b", re.I), re.compile(r"\b(?:xuống|giảm|hạ|bớt|xuong|giam)\b", re.I)
_THANH = re.compile(r"\b(?:lên|xuống|thành|còn|là|bán|giá|đúng|len|xuong|thanh|con|la)\s*(?:giá\s*)?$", re.I)
_CONG = re.compile(r"\b(?:tăng|giảm|bớt|cộng|thêm|hạ|lên thêm|tang|giam)\s*(?:thêm\s*|giá\s*|them\s*)?(?:mỗi ly\s*)?$", re.I)


def _ngay_tinh(cau: str, nay: date) -> tuple[str, str]:
    """(ngày ISO, chữ mơ hồ). "từ mai", "từ 1/1", "từ mùng 5", "tuần sau"."""
    if m := re.search(r"\btừ (?:ngày )?(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", cau, re.I):
        try:
            d = date(int(m[3] or nay.year), int(m[2]), int(m[1]))
        except ValueError:
            return "", ""
        if not m[3] and (nay - d).days > 180:
            d = d.replace(year=d.year + 1)
        return (d.isoformat(), "") if d > nay else ("", "")
    if m := re.search(r"\btừ (?:ngày |hôm |sáng )?(mai|mốt)\b", cau, re.I):
        return (nay + timedelta(days=1 if m[1].lower() == "mai" else 2)).isoformat(), ""
    if m := re.search(r"\b(?:từ )?((?:tuần|tháng|năm) sau|sang (?:tuần|tháng|năm)|đầu (?:tuần|tháng|năm)(?: sau| tới)?|(?:qua|sau|ra) tết|(?:mùng|mồng) \d+)\b", cau, re.I):
        return "", m[1]
    return "", ""


def cau_co_the(cau: str) -> list[str]:
    """Các câu có số và có vẻ đang bảo đổi, chưa cần biết tiệm bán món gì."""
    ds = [m[0].strip() for m in re.finditer(r"[^.!?\n;]+(?:[.](?=\d)[^.!?\n;]+)*[?]?", cau)]
    return [c for c in ds if re.search(r"\d", c) and _DAU_HIEU.search(c) and not any(x.search(c) for x in (_GIA_DINH, _NGUOI_KHAC, _TAM_THOI)) and (not c.endswith("?") or _NHO_LAM.search(c))]


def cau_doi(cau: str, mon: SoMon, nay: date | None = None) -> list[Moi]:
    """Điều người dùng vừa nói là đổi, đọc từng câu. Hỏi thử ("nếu lên 42 nghìn thì lời bao nhiêu"), chuyện quán khác, chuyện hôm qua, khuyến mãi tạm thời, giá vốn thì không phải."""
    ra: dict[tuple, Moi] = {}
    nay = nay or date.today()
    for c in cau_co_the(cau):
        tu, mo_ho = _ngay_tinh(c, nay)
        kem = {"cau": c[:200], "tu": tu, "chua_ro_ngay": mo_ho}
        for x in _cau_gia(c, mon, kem) + _cau_phi(c, kem):
            ra[(x.loai, x.ten, x.co)] = x
        for s in gio_trong_dong(c):
            hai = [g for g in cac_gio(c)]
            i = next(i for i, g in enumerate(hai) if g[0] == s.a)
            if i + 1 < len(hai) and re.fullmatch(r"\s*(?:lên|thành|sang|xuống|qua)\s*", c[hai[i][1]:hai[i + 1][0]], re.I):  # "từ 7 giờ thành 6 giờ 30": chỉ lấy vế sau
                continue
            ra[s.khoa] = Moi("gio", s.ten, s.co, s.gia, **kem)
    return list(ra.values())


def _huong(giua: str) -> int:
    len_, xuong = _LEN.search(giua), _XUONG.search(giua)
    return 1 if len_ and not xuong else -1 if xuong and not len_ else 0


def _so_noi(c: str, a: int, z: int) -> list[tuple[_Tien, str]]:
    """Các số tiền trong một khúc của câu nói, kèm chữ đứng trước. "lên 42" là 42 nghìn."""
    ra, truoc = [], a
    for t in (t for t in cac_tien(c) if a <= t.a < z):
        giua = c[truoc:t.a]
        sau = re.match(r"[\s\u00a0]*(?:lên|thành|sang|xuống|còn|->|→)\s*\d", c[t.het:])
        if t.tran and not (5 <= t.gia < 1000 and (_THANH.search(giua) or _CONG.search(giua) or sau or re.fullmatch(r"\s*(?:cỡ \w+|size \w+|\w+)?\s*[:=]?\s*", giua) and _DAU_HIEU.search(c))):
            continue
        ra.append((replace(t, gia=t.gia * 1000) if t.tran else t, giua))
        truoc = t.het
    return ra


def _cau_gia(c: str, mon: SoMon, kem: dict) -> list[Moi]:
    if _CHI_PHI.search(c):
        return []
    ra, nhac = [], mon.tim(c)
    for i, (a, z, khoa) in enumerate(nhac):
        if re.search(r"(?<![\d.,/])\d{1,3}\s*(?:ly|cốc|phần|x)?\s*$", c[:a]) or _THEM_TEN.match(c, z) and not mon.nhan[khoa].lower().endswith(c[z:z + 5].strip().lower()):
            continue
        so = _so_noi(c, z, nhac[i + 1][0] if i + 1 < len(nhac) else len(c))
        cu = 0
        for j, (t, giua) in enumerate(so):
            if re.search(r"\b(?:phí|ship|giao|cọc|vốn)\b", giua, re.I):
                break
            if re.search(r"\b(?:giữ|vẫn|như cũ|không đổi|giu|van)\b", giua, re.I):
                continue
            if j + 1 < len(so) and _DOI_GIA.match(c[t.z:so[j + 1][0].a]):
                cu = t.gia
                continue
            cong = bool(_CONG.search(giua)) and not _THANH.search(giua) and t.gia < 30_000
            cac_co = _co_trong(giua, True) or (_co_trong(m[0], False) if (m := re.match(r"\s*(?:\(?(?:cỡ|size|ly)\s+\w+)", c[t.het:])) else []) or [""]
            ra += [Moi("gia", khoa, k, t.gia, cu=cu, huong=_huong(c[z:t.a]) or _huong(c[:a]), cong=cong, **kem) for k in cac_co]
            cu = 0
    if not ra and len(nhac) == 1 and (m := re.search(r"\b(?:giá|bán|để)\b", c[:nhac[0][0]], re.I)) and (so := _so_noi(c, m.end(), nhac[0][0])):  # "lên giá 42 nghìn cho Muối Mây"
        ra.append(Moi("gia", nhac[0][2], "", so[-1][0].gia, huong=_huong(c), **kem))
    return ra


def _cau_phi(c: str, kem: dict) -> list[Moi]:
    if not (m := _PHI.search(c)) or re.search(r"miễn phí|freeship", c, re.I):
        return []
    so = [(t, g) for t, g in _so_noi(c, m.start(), len(c)) if not _KHONG_PHI.search(c[:t.a])]
    if not so or len(so) > 1 and not _DOI_GIA.match(c[so[0][0].z:so[1][0].a]):
        return []
    t, giua = so[-1]
    return [Moi("phi", "", "", t.gia, cu=so[0][0].gia if len(so) > 1 else 0, huong=_huong(c), cong=bool(_CONG.search(giua)) and not _THANH.search(giua), **kem)]
