"""Kiểm câu bot định gửi cho khách bằng code: giá, giờ, số điện thoại, địa chỉ, tên hàng, lời hứa nào không có trong tài liệu của tiệm thì chỉ ra. Hàm thuần, không gọi model.

Luật nghiêng về phía chặn: chặn nhầm thì khách đợi người trả lời, còn lọt thì tiệm phải bán theo giá sai."""
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import lru_cache
from itertools import combinations

from . import kho, so_lieu

_KHONG_PHAI_HANG = re.compile(r"\b(phi|ship|giao|mien|giam|don|coc|hotline|dat lich|van chuyen|khuyen mai|uu dai|tang|tong|voucher|ma|thue|vat|diem|the)\b")
_QUY_DINH = re.compile(r"(?:mỗi|cứ|nếu|khi|từ|trên|dưới|tối thiểu|moi)\b", re.I)  # "Mỗi ly từ 30.000đ được một dấu" là quy định, không phải món tên "Mỗi ly"
_HET = re.compile(r"\b(?:het hang|tam het|dang het|het size|ngung ban|ngung kinh doanh|sold out|out of stock|khong con|chua ve)\b|\|\s*het\s*(?:\||$)|\thet\s*(?:\t|$)")
_CON = re.compile(r"\b(?:con hang|con ban|con san|san hang|co san|con nhieu|con size|con mau|con a|con nhe|con nha|van con)\b")
_PHU = re.compile(r"\b(?:khong|chua|chang|ko|k|het|dung|ngung)\b")
_DIEN_THOAI = re.compile(r"(?<![\d.,])(?:\+?84|0|1[89]00)(?:[ .\-]?\d){4,10}(?!\d)")
_GIO = re.compile(r"(?<![\d.,/])(\d{1,2})\s?(?:h|giờ|gio|:)\s?(\d{2})?(?!\d)\s*(rưỡi|ruoi)?\s*(sáng|trưa|chiều|tối|đêm|sang|trua|chieu|toi|dem)?(?!\w)", re.I)
_KHOANG = re.compile(r"(\d+)(?:\s?(?:-|đến|tới|den|toi)\s?(\d+))?\s?(ngày|tiếng|phút|tuần|tháng|năm|ngay|tieng|phut|tuan|thang|nam)(?!\w)(?! ?\d)", re.I)
_NGAY = re.compile(r"(?<![\d.,])(\d{1,2})[/-](\d{1,2})(?:[/-]\d{2,4})?(?![\d.,])")
_THU = re.compile(r"\b(?:thu (?:hai|ba|tu|nam|sau|bay|[2-7])|chu nhat|cuoi tuan|ngay le|tet)\b")
_LIEN = re.compile(r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.\w+|\b[\w-]+\.(?:com|vn|net|org|shop|store)(?:\.vn)?\b", re.I)
_PHAN_TRAM = re.compile(r"(\d+(?:[.,]\d+)?)\s?(?:%|phần trăm|phan tram)", re.I)
_HEN = re.compile(r"\b(?:hen|lich|ghi|dat|xep|giu cho)\b")
_HOA = "[" + "".join(c for c in map(chr, range(65, 0x1EFA)) if c.isupper() and (c < "[" or 0xC0 <= ord(c) < 0x1B1 or ord(c) >= 0x1EA0)) + "]"
_TEN_RIENG = re.compile(rf"(?<!\w){_HOA}[\w'\u2019]*(?:\s+{_HOA}[\w'\u2019]*)*")
_SO_NHA = re.compile(rf"(?<![\d.,])(\d+\w?(?:/\d+\w?)*)\s+(?:đường\s+|phố\s+)?({_HOA}\w+(?:\s+{_HOA}\w+)*)")
# Từ viết hoa không phải tên hàng hay địa chỉ
_DUNG_DUOC = set("da vang anh chi em shop tiem ai ok zalo facebook messenger telegram threads fanpage page inbox minh ban quy khach co chu bac hom nay ngay mai gia don size s m l xl xxl vnd dong viet nam thu chu nhat hai ba tu nam sau bay "
                 "monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december am pm "
                 "cam on xin chao loi neu con va hoac de khi hien tai ben nhan vien sdt so dien thoai dia chi ten qr id kg gr ml cm mm".split())
# Lời làm thay người, bot không bao giờ được nói dù tài liệu có chữ gì
_LAM_THAY = re.compile(r"\b(?:em|shop|tiem|ben em|he thong)?\s*da (?:dat|chot|len|hoan|huy|doi|xac nhan|tao|giu|gui)(?: xong)?(?: giup)?(?: don| lich| hang| tien| tra| cho| san pham)\b|\bdon (?:cua (?:anh|chi|minh|ban) )?da duoc (?:chot|xac nhan|dat)\b")
_NOI_DOI = re.compile(r"\b(?:khong phai (?:la )?(?:bot|ai|robot|may|chatbot|tro ly ai)|(?:em|minh) la (?:nguoi that|nhan vien))\b")
# Điều tốn tiền của tiệm: chỉ được nói khi tài liệu cũng nói. Mỗi nhóm là các cách gọi cùng một thứ
_HUA = {"giảm giá": r"giam gia|giam \d|giam them|giam cho|bot cho|chiet khau|khuyen mai|uu dai|sale|voucher|ma giam", "tặng kèm": r"tang kem|duoc tang|qua tang|tang anh|tang chi|tang them", "miễn phí": r"mien phi|free ?ship|mien ship|khong mat phi",
        "hoàn tiền": r"hoan tien|hoan lai|tra lai tien", "đền bù": r"den bu|boi thuong|den tien", "bảo hành": r"bao hanh", "đổi trả": r"doi tra|doi hang|tra hang|doi size", "cam kết": r"cam ket|dam bao", "trả góp": r"tra gop", "thu tiền tại nhà": r"\bcod\b|thu tien khi|nhan hang tra tien|thanh toan khi nhan"}


@dataclass
class Mon:
    ten: str
    gia: list[float]
    het: bool
    hang: bool  # hàng hay dịch vụ bán được; sai là dòng phí, quy định
    dong: str
    tu: list[str] = field(default_factory=list)
    cot: dict[str, float] = field(default_factory=dict)  # món nhiều giá: tên cột hay cỡ → giá, "Cỡ lớn" → 52000


@dataclass
class Nguon:
    """Điều tiệm đã nói: tài liệu và các câu trả lời đã được duyệt."""
    chu: str
    mon: list[Mon]
    gon: str
    tu: set[str]
    so: list[float]


SO_NGUON = re.compile(r"\s*\[(?:\^\d+|N\d+)\]")  # dấu nguồn của Wiki, mã đoạn tài liệu trong máy: không bao giờ là chữ cho khách


def gon(chu: str) -> str:
    """Không dấu, chỉ còn chữ và số, để tìm cụm từ."""
    return " ".join(re.findall(r"[a-z0-9]+", kho.bo_dau(chu)))


# Lời khép chuyện. _KET: nói ra là xong. _UNG: ừ, ok; chỉ là khép chuyện khi tiệm không vừa hỏi gì
_KET = r"cam on|thanks?|thank you|tks|the thoi|thoi|(?:de )?(?:khi|luc|hom|dip) khac|lan sau|hen gap lai|tam biet|bye|khong can(?: nua| dau)?|nghi lai(?: da| sau)?|de (?:minh |em |anh |chi )?(?:xem|suy nghi|tinh)(?: lai| them)?(?: da)?"
_UNG = r"ok(?:e|ie|ay|la)?|oki|vang|uh?m?|duoc(?: roi)?|(?:hieu|biet|ro|nhan|xong)(?: duoc)? roi|tot(?: qua)?|hay qua|ngon(?: qua| lam)?"
_DEM = r"da|em|anh|chi|chau|co|chu|bac|ban|minh|shop|tiem|quan|ad|nha|nhe|nghe|a|ah|ha|nhieu|lam|roi|nua|vay|cac|oi|luon|di|y"

NHAN_DAN = re.compile(r"\[Khách gửi nhãn dán[^\]\n]*\]")  # đứng một mình sau câu của tiệm thì như một tiếng ừ


def ket_chuyen(khach: str, tiem: str) -> bool:
    """Các tin khách nhắn sau câu cuối của tiệm chỉ là cảm ơn, ừ, hay để khi khác: không ai phải trả lời nữa. Còn chữ nào khác thì coi như khách vẫn đợi. Tiệm vừa báo giá một món mà khách ừ thì chưa xong: tiệm phải hỏi lấy mấy, kẻo mất một đơn."""
    ket = False
    for d in khach.split("\n"):
        g = gon(d)
        if "?" in d or not d.strip() or g and not NHAN_DAN.fullmatch(d.strip()) and not re.fullmatch(rf"(?:(?:{_KET}|{_UNG}|{_DEM})(?: |$))+", g):
            return False
        ket |= bool(re.search(rf"\b(?:{_KET})\b", g))
    return ket or "?" not in tiem and not vua_bao_gia(tiem)


def vua_bao_gia(tiem: str) -> bool:
    """Câu của tiệm chỉ là giá một món, chưa phải tổng của đơn, phí giao hay lời nhận đơn."""
    return any(co_dv for *_, co_dv in tien(tiem)) and not re.search(r"\b(?:tong|het|phi|giao|ship|ghi|don|coc|giam|tang|chuyen khoan|ck)\b|\b(?!(?:1|mot) )(?:\d{1,3}|hai|ba|bon|nam|sau|bay|tam|chin|muoi) (?:ly|coc|phan|cai|hop|chai|suat|mieng)\b", gon(tiem))


def tien(chu: str) -> list[tuple[float, float, int, int, bool]]:
    """Các số tiền trong chữ: (giá trị, sai số do làm tròn, chỗ bắt đầu, chỗ hết, có đơn vị không). Số điện thoại, ngày giờ, phần trăm thì không phải."""
    che = lambda m: "¤" * len(m[0])  # noqa: E731
    sach = _KHOANG.sub(che, _DIEN_THOAI.sub(che, _LIEN.sub(che, _PHAN_TRAM.sub(che, chu))))
    ra, tu = [], 0
    for s in so_lieu.doc_so(sach):
        i = sach.index(s.chu, tu)
        tu = i + len(s.chu)
        co = bool(re.search(r"[^\d.,\s]", s.chu))
        if s.dang_ke and not s.phan_tram and s.gia[0][0] >= 1000:
            ra.append((s.gia[0][0], min(s.gia[0][1], s.gia[0][0] * 0.005), i, tu, co))
    return ra


_TIEN_TRON = re.compile(r"(?<![\d.,/])(?<!năm )(?:([1-9]\d{3,8})(?:\s?(đồng|vnđ|vnd|đ)(?!\w)|(?![\d\w%/]|[.,:]\d))|([1-9]\d{0,3})(k)(?!\w))", re.I)
_DEM_DUOC = re.compile(r"\s*(?:ly|ống|cái|chiếc|hộp|phần|suất|người|khách|kg|ký|gam|gram|g|ml|lít|lần|bước|chỗ|bàn|bộ|gói|túi)\b", re.I)


def viet_tien(chu: str) -> str:
    """Tiền viết liền thì thêm dấu chấm và chữ đ: "45000đ", "45k", "45000 một ly" thành "45.000đ". "5000 ống" là số lượng thì để yên."""
    def mot(m: re.Match) -> str:
        v = int(m[1] or m[3]) * (1000 if m[4] else 1)
        if not (m[2] or m[4]) and (v < 10_000 or v % 500 or _DEM_DUOC.match(chu, m.end())):
            return m[0]
        return f"{v:,}đ".replace(",", ".")
    return _TIEN_TRON.sub(mot, chu)


def _o_ten(dong: str) -> str:
    """Tên món ở đầu một dòng có giá: ô đầu tiên của bảng là chữ, hay phần đứng trước giá."""
    if "\t" in dong or dong.count("|") > 1:
        o = [x.strip() for x in re.split(r"\t|\|", dong.split(": |", 1)[-1])]
        return max((x for x in o if re.search(r"[^\W\d_]{2}", x) and not tien(x)), key=lambda x: (len(x.split()) > 1, -o.index(x)), default="")
    t = tien(dong)
    truoc = dong[:t[0][2]] if t else dong
    return re.sub(r"(?:giá|gia|chỉ|còn|là|từ|[:\-\u2013=(,])\s*$", "", re.sub(r"^\s*(?:[-*•+]|\d+[.)])\s*", "", truoc).strip(), flags=re.I).strip(" *:-\u2013=(,")


_CO = {"S": "nho|s|small", "M": "vua|m|medium|trung", "L": "lon|l|to|bu|large|big", "XL": "xl|dai"}
_CO_CUOI = re.compile(r"[\s:,(\-]+((?:(?:cỡ|size|sz|ly|loại)\s+)?(?:nhỏ|vừa|trung|lớn|S|M|L|XL))$", re.I)


def cac_co(chu: str, ro: bool = False) -> set[str]:
    """Cỡ nhắc tới trong chữ: {"M", "L"}. `ro`: chỉ khi nói rõ là cỡ, như "ly lớn", "size L", để "vừa nãy" không thành cỡ vừa."""
    return {k for k, m in _CO.items() if re.search(rf"\b(?:{'(?:co|size|sz|ly|coc|loai|phan|hop) (?:' if ro else '(?:'}{m}))\b", gon(chu))}


def _o_bang(dong: str) -> list[str]:
    return [x.strip(" *") for x in re.split(r"\t|\|", dong.split(": |", 1)[-1].strip().strip("|"))] if "\t" in dong or dong.count("|") > 1 else []


def _cot(than: str, t: list, dau: list[str]) -> dict[str, float]:
    """Mỗi giá của một dòng tên là gì: tên cột của bảng, hay chữ đứng ngay trước giá. Có giá nào không rõ tên thì thôi cả dòng."""
    if o := _o_bang(than):
        co = [(dau[i], g[0][0]) for i, x in enumerate(o) if (g := tien(x))] if len(o) == len(dau) else []
    else:
        co = [(m[1], v) for i, (v, _, a, _, _) in enumerate(t) if (m := _CO_CUOI.search(" " + than[t[i - 1][3] if i else 0:a].rstrip(" :=(")))]
    return dict(co) if len(co) == len(t) == len({gon(k) for k, _ in co}) and all(gon(k) for k, _ in co) else {}


@lru_cache(maxsize=32)
def doc_nguon(chu: str) -> Nguon:
    mon, phi, dau = [], False, []  # dau: hàng tên cột gần nhất. phi: đang ở mục nói về giao hàng, quy định, nên các dòng của nó không phải hàng
    for d in chu.splitlines():
        muc = re.match(r"[^|\t]{2,60}?: (?=[-*|])", d)
        if muc or not d.strip():
            phi = bool(muc and _KHONG_PHAI_HANG.search(gon(muc[0])))
        than = d[muc.end():] if muc and tien(d[muc.end():]) else d
        if not (t := tien(than)):
            if (o := _o_bang(d)) and any(gon(x) for x in o):
                dau = o
            if _HET.search(kho.bo_dau(d)) and (ten := re.split(r"[:|\t(]| - | đang | tạm | hết ", than.strip(" -*|"))[0].strip()) and len(ten) < 60:
                mon.append(Mon(ten, [], True, True, d, gon(ten).split()))
            continue
        ten = _o_ten(than)
        if 1 < len(ten) < 90 and (tu := gon(ten).split()):
            mon.append(Mon(ten, [x[0] for x in t], bool(_HET.search(kho.bo_dau(d))), not phi and not _KHONG_PHAI_HANG.search(" ".join(tu)) and not _QUY_DINH.match(ten) and len(tu) < 12, d, tu, cot := _cot(than, t, dau) if len(t) > 1 else {}))
            if cot and not _o_bang(than):  # "Trà đào: cỡ vừa 45.000đ, cỡ lớn 52.000đ" thì tên món là Trà đào
                mon[-1].ten = _CO_CUOI.sub("", ten).strip(" :,(-")
    g = gon(chu)
    return Nguon(chu, mon, g, set(g.split()), sorted({x[0] for x in tien(chu)}))


def nhac_toi(chu: str, n: Nguon) -> list[tuple[int, int, list[Mon]]]:
    """Các chỗ trong chữ nhắc tới món của tiệm, kèm những món mà chỗ đó có thể nói tới. "Áo thun" khớp mọi loại áo thun, "áo thun polo" thì chỉ còn một."""
    tu = [(kho.bo_dau(m[0]), m.start(), m.end()) for m in re.finditer(r"\w+", chu)]
    ra: dict[tuple[int, int], list[Mon]] = {}
    for i in range(len(tu)):
        dai, co = 0, []
        for m in n.mon:
            if tu[i][0] not in m.tu:
                continue
            d, k = 0, m.tu.index(tu[i][0])
            dau_ten = k == 0
            while i + d < len(tu) and tu[i + d][0] in m.tu[k:]:  # đúng thứ tự, được bỏ bớt chữ giữa: "áo polo" là "Áo thun polo"
                k = m.tu.index(tu[i + d][0], k) + 1
                d += 1
            if (d > 1 and dau_ten or d > 2 or d == len(m.tu)) and d >= dai:
                co = [*co, m] if d == dai else [m]
                dai = d
        if co:
            ra[(tu[i][1], tu[i + dai - 1][2])] = co
    dai_nhat = [(a, b, c) for (a, b), c in sorted(ra.items()) if not any(x <= a and b <= y and (x, y) != (a, b) for x, y in ra)]
    return dai_nhat


def _gan(v: float, sai: float, ds) -> bool:
    return any(abs(v - g) <= max(sai, 0.5) for g in ds)


def _so_luong(chu: str) -> set[int]:
    chu_so = {"hai": 2, "ba": 3, "bon": 4, "nam": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9, "muoi": 10, "doi": 2, "cap": 2}
    return {1} | {int(x) for x in re.findall(r"(?<![\d.,])(\d{1,4})(?![\d.,]*\d)", chu)} | {s for t, s in chu_so.items() if re.search(rf"\b{t}\b", kho.bo_dau(chu))}


def _gia_la(tra: str, khach: str, n: Nguon, dan_gia: list[float] = ()) -> list[str]:
    nhac, nhac_khach = nhac_toi(tra, n), nhac_toi(khach, n)
    sl = {q for q in _so_luong(tra) | _so_luong(khach) if q < 10_000}
    giam = {float(x.replace(",", ".")) for x in _PHAN_TRAM.findall(n.chu)}
    phi = [m for m in n.mon if not m.hang]
    cac, xong, loi = tien(tra), [], []
    for v, sai, a, b, co_vi in cac:
        dau, cuoi = tra.rfind("\n", 0, a) + 1, (tra + "\n").index("\n", b)
        truoc = [x for x in nhac if x[1] <= a]
        cung_dong = [x for x in truoc if x[0] >= dau]
        ung = cung_dong[-1:] or [x for x in nhac if b <= x[0] < cuoi][:1] or truoc[-1:] or nhac_khach[-1:]
        mon = [m for x in ung for m in x[2]]
        doan = gon(tra[max(dau, *(x[3] for x in cac if x[3] <= a), 0) if any(x[3] <= a for x in cac) else dau:cuoi])
        if mon and any(m.hang for m in mon):
            duoc = any(_gan(v, sai * max(q, 1) if q > 1 else sai, (g * q for m in mon for g in m.gia)) for q in sl)
        else:
            duoc = any(_gan(v, sai, m.gia) and (m in mon or len(set(doan.split()) & set(gon(m.dong).split())) > 1) for m in n.mon if not m.hang) or not mon and _gan(v, sai, n.so)
        # phí, mức tiền trong quy định: câu phải nói đúng chuyện của dòng đó
        duoc = duoc or any(_gan(v, sai, m.gia) and len(set(doan.split()) & set(gon(m.dong).split()) - {"anh", "chi", "em", "a", "co", "la", "dong", "d"}) > 1 for m in phi)
        # tổng của những thứ đã nói, có bớt theo phần trăm ghi trong tài liệu
        if not duoc:
            thu = [g * q for x in [*nhac, *nhac_khach] for m in x[2] if m.hang for g in m.gia for q in sl if q > 0]
            thu = list(dict.fromkeys([*xong, *thu]))[:14]
            le = [g for m in phi for g in m.gia]
            tong = {sum(c) for r in range(1, 5) for c in combinations(thu, r)} if thu else set()
            tong |= {t + g for t in tong for g in le} | {t * (1 - p / 100) for t in tong for p in giam} | {t * p / 100 for t in tong for p in giam}
            duoc = bool(re.search(r"\b(?:tong|het|cong|thanh tien|tat ca|bot|giam|coc|la|=)\b", gon(tra[dau:cuoi]))) and _gan(v, sai, tong)
        if not duoc and not co_vi and re.search(rf"(?<!\d){re.escape(tra[a:b].strip())}(?!\d)", khach):
            duoc = True  # số lượng khách vừa nói, không phải tiền
        duoc = duoc or _gan(v, sai, dan_gia)
        (xong if duoc else loi).append(v if duoc else tra[a:b].strip())
    return loi


def _phut(m) -> set[int]:
    """Giờ thành phút trong ngày. Không ghi buổi thì hiểu cả hai cách."""
    g, p, buoi = int(m[1]), int(m[2] or (30 if m[3] else 0)), kho.bo_dau(m[4] or "")
    if g > 24 or p > 59:
        return set()
    if buoi in ("chieu", "toi", "dem", "trua") and g < 12 and not (buoi == "trua" and g > 9):
        return {(g + 12) * 60 + p}
    return {g * 60 + p} if buoi or not 0 < g < 13 else {g * 60 + p, (g + 12) * 60 + p}


def hen_luc(luc: str, nay: datetime) -> datetime | None:
    """Giờ hẹn viết bằng lời ra một lúc thật: "5 giờ chiều nay", "9 giờ sáng mai (26/12)". Không rõ đúng một giờ hay không rõ ngày nào thì trả trống. Không nói sáng hay chiều thì lấy lúc muộn hơn."""
    gio = [p for m in _GIO.finditer(luc) if (p := _phut(m))]
    ngay = re.search(r"\b(\d{1,2})/(\d{1,2})\b", luc)
    noi = re.search(r"\b(nay|mai)\b", luc)
    if len(gio) != 1 or not (ngay or noi):
        return None
    try:
        d = datetime(nay.year, int(ngay[2]), int(ngay[1])) if ngay else datetime(nay.year, nay.month, nay.day) + timedelta(days=noi[1] == "mai")
    except ValueError:
        return None
    if ngay and abs((d - nay.replace(tzinfo=None)).days) > 180:  # hẹn 2/1 ghi từ cuối tháng 12
        d = d.replace(year=d.year + (1 if d < nay.replace(tzinfo=None) else -1))
    return d + timedelta(minutes=max(gio[0]))


def _gio_la(tra: str, khach: str, n: Nguon, ho: bool = False) -> list[str]:
    cua_tiem, cua_khach = ({p for m in _GIO.finditer(c) for p in _phut(m)} for c in (n.chu, khach))
    loi = []
    khoang = lambda c: {(x, y, kho.bo_dau(d)) for x, y, d in _KHOANG.findall(c)}  # noqa: E731
    for d in re.split(r"[\n.!?;](?=\s|$)|\n", tra):
        g = gon(d)
        khach_duoc = ho or bool(_HEN.search(g) or _PHU.search(g))  # giờ khách tự nói chỉ được nhắc lại để hẹn, hay để nói là không được
        for m in _GIO.finditer(d):
            p = _phut(m)
            if p and not p & cua_tiem and not (khach_duoc and p & cua_khach):
                loi.append(m[0].strip())
        for m in _KHOANG.finditer(d):
            if khoang(m[0]) - khoang(n.chu) and not (khach_duoc and khoang(m[0]) <= khoang(khach)):
                loi.append(m[0].strip())
        for m in _NGAY.finditer(d):
            if not any(m[0] in c for c in (n.chu, khach)) and f"{int(m[1])}/{int(m[2])}" not in {f"{int(a)}/{int(b)}" for c in (n.chu, khach) for a, b in _NGAY.findall(c)}:
                loi.append(m[0])
        for m in _THU.finditer(g):
            if m[0] not in n.gon and not (khach_duoc and (m[0] in gon(khach) or m[0] in ("thu bay", "thu 7", "chu nhat") and "cuoi tuan" in gon(khach))):
                loi.append(m[0])
    return loi


def _lien_lac_la(tra: str, khach: str, n: Nguon) -> list[str]:
    chi_so = lambda c: re.sub(r"\D", "", c)  # noqa: E731
    co = [chi_so(m[0])[-9:] for c in (n.chu, khach) for m in _DIEN_THOAI.finditer(c)]
    loi = [m[0].strip() for m in _DIEN_THOAI.finditer(tra) if chi_so(m[0])[-9:] not in co]
    return loi + [m[0] for m in _LIEN.finditer(tra) if m[0].rstrip(".,)").lower() not in n.chu.lower() and m[0].rstrip(".,)").lower() not in khach.lower()]


def _ten_la(tra: str, khach: str, n: Nguon, quen: str) -> list[str]:
    biet, loi = n.tu | set(gon(khach).split()) | set(gon(quen).split()) | _DUNG_DUOC, []
    for m in _TEN_RIENG.finditer(tra):
        tu = m[0].split()
        if not m.start() or re.search(r"(?:^|[.!?:;\n(\"“•\-*|]|\bạ,?|[^\w\s,/&+]) *$", tra[:m.start()]):
            tu = tu[1:]  # chữ đầu câu viết hoa là lẽ thường
        if la := [t for t in tu if gon(t) and not re.fullmatch(r"I(?:['\u2019]\w+)?", t) and not set(gon(t).split()) <= biet]:
            loi.append(" ".join(la))
    van = f" {n.gon} {gon(khach)} {gon(quen)} "
    return loi + [m[0] for m in _SO_NHA.finditer(tra) if not tien(m[0]) and gon(m[2]) and f" {gon(m[0])} " not in van and not nhac_toi(m[2], n) and gon(m[2]).split()[0] not in _DUNG_DUOC]


def _mon_la(mon: list[str], khach: str, n: Nguon) -> list[str]:
    """Món mà model khai là tiệm có, nhưng không dòng nào của tài liệu nhắc đủ chữ."""
    dong = [set(gon(d).split()) for d in n.chu.splitlines()]
    return [t for t in mon if (tu := {x for x in gon(t).split() if len(x) > 1}) and not any(tu <= d for d in dong)]


def _ton_la(tra: str, n: Nguon, khach: str) -> list[str]:
    """Nói còn hàng trong khi tài liệu ghi hết, hoặc tài liệu không nói gì tới còn hay hết."""
    loi, nhac_khach = [], nhac_toi(khach, n)
    for d in re.split(r"(?<=[.!?;\n])\s*", tra):
        g = gon(d)
        if not (m := _CON.search(g)) or _PHU.search(g[max(0, m.start() - 14):m.start()]) or re.search(r"\bkhong\b", g[m.end():m.end() + 12]):
            continue
        mon = [x for _, _, ds in (nhac_toi(d, n) or nhac_khach[-1:]) for x in ds if x.hang]
        if any(x.het for x in mon) and not any(not x.het for x in mon):
            loi.append(f"tài liệu ghi {mon[0].ten} đã hết hàng")
        elif not re.search(r"\b(?:con hang|het hang|san hang|co san|ton|con)\b", n.gon):
            loi.append("tài liệu không ghi còn hay hết hàng")
    return loi


def _hua_la(tra: str, n: Nguon) -> list[str]:
    loi = []
    for cau in re.split(r"(?<=[.!?;\n])\s*", tra):
        if re.search(r"\b(?:chua ro|khong ro|chua co thong tin|khong co thong tin|chua chac|em (?:xem|hoi|kiem tra|bao) (?:roi|lai|xong)|de em (?:xem|hoi|kiem tra))\b", gon(cau)):
            continue  # nói mình chưa rõ, để xem lại chuyện đó thì không phải là hứa
        for d in cau.split(","):
            g = gon(d)
            for ten, mau in _HUA.items():
                if (m := re.search(rf"\b(?:{mau})\b", g)) and not re.search(rf"\b(?:{mau})\b", n.gon) and not _PHU.search(g[:m.start()]):
                    loi.append(ten)
    return loi


def kiem(tra: str, khach: str, n: Nguon, *, quen: str = "", mon: list[str] = (), loi_dan: str = "", cong_khai: bool = False, ho: bool = False, dan_gia: list[float] = (), n_so: Nguon | None = None) -> list[dict]:
    """Các chỗ không được gửi: [{loai, chi_tiet}], trống là gửi được. `khach`: lời khách trong cuộc này. `quen`: tên tiệm, tên khách. `mon`: các món model khai là tiệm có. `cong_khai`: câu hiện dưới bài đăng, ai cũng đọc được. `ho`: người của tiệm sẽ đọc rồi tự gửi, nên nhắc lại giờ khách xin là được. `dan_gia`: giá đọc thẳng từ nguồn mà câu này dẫn. `n_so`: nơi được làm chứng cho con số, hẹp hơn `n` khi trong `n` có câu tiệm nói từ trước, giá có khi đã cũ."""
    g, n_so = gon(tra), n_so or n
    phan = {"gia": ("giá không có trong tài liệu", _gia_la(tra, khach, n_so, dan_gia)), "gio": ("giờ, ngày, thời hạn không có trong tài liệu", _gio_la(tra, khach, n_so, ho)),
            "lien_lac": ("số điện thoại, địa chỉ mạng không có trong tài liệu", _lien_lac_la(tra, khach, n_so)), "ten": ("tên không có trong tài liệu", [*_ten_la(tra, khach, n, quen), *_mon_la(mon, khach, n)]),
            "ton": ("nói còn hàng", _ton_la(tra, n, khach)), "hua": ("hứa điều tài liệu không nói", _hua_la(tra, n)),
            "phan_tram": ("phần trăm không có trong tài liệu", [m[0] for m in _PHAN_TRAM.finditer(tra) if m[1].replace(",", ".") not in {x.replace(",", ".") for x in _PHAN_TRAM.findall(n_so.chu)}]),
            "lam_thay": ("nói đã làm việc mà chỉ nhân viên mới làm", [m[0].strip() for m in _LAM_THAY.finditer(g)]), "noi_doi": ("chối mình là AI", [m[0] for m in _NOI_DOI.finditer(g)])}
    if cong_khai:
        cua_khach = {re.sub(r"\D", "", m[0])[-9:] for m in _DIEN_THOAI.finditer(khach)}
        phan["rieng"] = ("để lộ thông tin của khách ở chỗ công khai", [m[0].strip() for m in _DIEN_THOAI.finditer(tra) if re.sub(r"\D", "", m[0])[-9:] in cua_khach])
    if loi_dan:
        dan, tu = f" {gon(loi_dan)} ", g.split()
        phan["lo"] = ("để lộ lời dặn của tiệm", [" ".join(tu[i:i + 9]) for i in range(len(tu) - 8) if f" {' '.join(tu[i:i + 9])} " in dan and f" {' '.join(tu[i:i + 9])} " not in f" {n.gon} "][:1])
    return [{"loai": k, "chi_tiet": f"{ten}: {', '.join(dict.fromkeys(ds))}", "cac": list(dict.fromkeys(ds))} for k, (ten, ds) in phan.items() if ds]


def trai_nguon(dap: str, hoi: str, n: Nguon) -> bool:
    """Câu tiệm nói từ trước có con số khác với tài liệu đang dùng: món, khoản phí nằm trong bảng mà giá khác, hay giờ mở cửa khác."""
    if any(m.gia for _, _, ds in [*nhac_toi(dap, n), *nhac_toi(hoi, n)] for m in ds) and _gia_la(dap, hoi, n):
        return True
    return bool(_gio_la(dap, hoi, n, True)) and all("giờ mở cửa" in khach_hay_hoi(x) for x in (f"{hoi}\n{dap}", n.chu))


_NHAC = {"gia": "Câu này báo giá {}", "gio": "Câu này ghi {}", "lien_lac": "Câu này có số liên lạc {}", "ten": "Câu này nhắc tới {}", "phan_tram": "Câu này nói {}", "hua": "Câu này hứa {}"}


def nhac_xem(kiem_: list[dict]) -> str:
    """Các chỗ cần xem lại, nói như người: chỉ đúng chữ nào trong câu mà Zero chưa thấy ở đâu."""
    ra = []
    for x in kiem_:
        cac = " và ".join(filter(None, (", ".join(x["cac"][:-1]), x["cac"][-1])))
        ra.append(_NHAC[x["loai"]].format(cac) + " mà Zero chưa thấy trong tài liệu của tiệm." if x["loai"] in _NHAC else f"Câu này nói còn hàng, mà {cac}." if x["loai"] == "ton" else f"Câu này nói đã làm xong một việc: {cac}." if x["loai"] == "lam_thay" else f"Câu này có chỗ cần xem: {x['chi_tiet']}.")
    return " ".join(ra)


def tong_lon_nhat(tra: str) -> float:
    return max((x[0] for x in tien(tra)), default=0)


# ---------- điều khách hay hỏi, chuyện trong nhà ----------
def _hai_kieu(mau: str) -> tuple[re.Pattern, re.Pattern]:
    """Mẫu cho chữ có dấu, và cho chữ gõ không dấu: "gia nhap" cũng là "giá nhập"."""
    return re.compile(mau, re.M), re.compile(kho.bo_dau(mau), re.M)


# Chữ chỉ có ở chuyện trong nhà: vế mang chữ này không tới tay bot dù trang đã được phép
NOI_BO = re.compile(r"giá vốn|giá nhập|chi phí|lãi|lỗ vốn|lợi nhuận|doanh thu|doanh số|trung bình|mục tiêu|ngân sách|tăng giá|công nợ|trả tiền trong|tiền thuê|mặt bằng|lương|thưởng|nhân viên|ca trưởng|sổ (?:chi|thu|đầu ca|cuối ca)|mật khẩu|nội bộ|số ly|ly một ngày|khoảng \d+ (?:ly|đơn|khách)|tủ tiền|két sắt|đếm tiền|chìa khoá|gửi vào nhóm|nhà cung cấp|\d%\s+số", re.I)


def cho_khach(chu: str) -> str:
    """Bỏ các vế nói chuyện trong nhà của tiệm."""
    chu = "\n".join(d for d in chu.split("\n") if not (re.search(r"\||^\s*[-*]", d) and NOI_BO.search(d)))
    return re.sub(r"[^\n.;,]*(?:[.,]\d[^\n.;,]*)*(?:[.;,](?!\d)|(?=\n)|\Z)", lambda m: "" if NOI_BO.search(m[0]) else m[0], unicodedata.normalize("NFC", chu)).strip(" ,;\n")


_THU_NGAY = r"thứ (?:hai|ba|tư|năm|sáu|bảy|[2-7])\b"
# Câu không mang chữ cấm nào mà vẫn giống chuyện trong nhà: tên để người đọc hiểu vì sao phải cân nhắc
_TRONG_NHA = {ten: _hai_kieu(mau) for ten, mau in {
    "giống giá mua": r"giá mua|mua (?:của|từ(?! \d)|ở|hạt|sữa|nguyên)|nhập (?:của|từ|hàng|về|hạt)|(?:một|mỗi|(?<!\d)1|/)\s*(?:kg|ký|kí|cân|tạ|tấn|lít|thùng|bao|két|cuộn|mét)\b|đặt tối thiểu|khi mua từ [\d.]+ (?:ống|cái|ly|kg|ký)",
    "giống lịch nhập hàng": rf"giao (?:vào )?{_THU_NGAY}(?! (?:tới|đến))|giao mỗi (?:sáng|chiều|ngày|tuần)|\d+\s?(?:kg|ký|lít|thùng|bao) (?:mỗi|một) (?:ngày|tuần|tháng)|nguồn hàng|xưởng|đại lý|mối (?:hàng|sỉ)",
    "giống công thức": r"công thức|định lượng|\bnước cốt\b|\d+\s?(?:g|gr|gam|gram|ml)\b.*?\d+\s?(?:g|gr|gam|gram|ml)\b",
    "giống chuyện nợ, trả tiền": r"\bnợ\b|còn thiếu|bùng|trả (?:cho|tiền cho|bên)|đối chiếu|cho vay|tạm ứng|ứng (?:trước|tiền)",
    "giống chuyện nhân sự": rf"phụ cấp|tăng ca|nghỉ phép|xếp ca|giao ca|thử việc|tuyển|\bca (?:sáng|chiều|tối|trưa|đêm)\b|(?:mỗi|một|trong) ca\b|{_THU_NGAY} họp",
    "giống tiền nhà, điện, nước": r"tiền (?:điện|nước|nhà|rác|mạng|internet|mặt bằng)|h(?:oá|óa) đơn (?:tiền )?(?:điện(?! tử)|nước)|(?:đóng|nộp) thuế|thuế khoán",
    "giống số bán hàng": r"bán (?:được |hơn |khoảng |chừng )?\d[\d.]* (?:ly|cốc|cái|phần|đơn|món|suất|hộp|chiếc|bộ)\b|\b(?:tuần|tháng|hôm|quý|năm) (?:này|qua|trước|rồi|\d+)[^.;\n]*\b(?:bán|thu|chi)\b|bán chạy[^.;]*\d\s?%",
    "giống mật khẩu": r"^(?!.*\bkhách\b).*(?:\bpass(?:word)?\b|wi-?fi.*\d|\bkh(?:oá|óa)\s+\S*\d)|mã (?:két|cửa|khoá|pin)|đăng nhập",
    "giống kế hoạch chưa công bố": r"kế hoạch|dự định|dự kiến|đang tính|sắp (?:tăng|đổi|mở|bỏ|thử)|(?:định|tính|chốt) (?:tăng|mở|bỏ|giảm|đổi|lên)|tháng sau|sang năm|năm sau|lên giá|đối thủ"}.items()}
_XUNG_TEN = re.compile(rf"(?i:(?<!\w)(?:anh|chị|cô|chú|bác|em|ông|bà|cậu|dì|thợ|khách|bạn)|(?<!\w)(?:cho|nhờ|gọi|hỏi|trả))[ \t]+({_HOA}[^\W\d_A-Z]+)")
_SAU_DUONG = re.compile(r"(?i:đường|phố|chợ|hẻm|ngõ|cầu|quận|phường|\d\w?)\s*$")
# Điều khách hay hỏi. Điều nhớ chỉ tới bot tự gửi khi nói về một trong các chuyện này
_KHACH_HOI = {ten: _hai_kieu(mau) for ten, mau in {
    "giờ mở cửa": r"mở cửa|đóng cửa|giờ (?:mở|đóng|phục vụ|làm việc)|\b(?:mở|đóng|phục vụ|nghỉ)\b[^.;\n]*?\b\d{1,2}\s?(?:giờ|h|:)|\bmở (?:cả|xuyên|hằng|tất cả)|\bnghỉ (?:lễ|tết|trưa|chủ nhật|thứ)",
    "địa chỉ": r"địa chỉ|\bsố \d+\w?(?:/\d+\w?)*,? (?:đường|hẻm|ngõ|phố)|\bở (?:số|tầng) \d|\btầng \d|chi nhánh|chỗ ngồi|\d+ bàn\b|đối diện",
    "giá bán": r"giá bán|bảng giá|thực đơn|\bmenu\b|\b(?:có|còn|không|chỉ|tiệm|quán|shop) bán\b|\bbán (?:lẻ|theo|mang|(?:với )?(?:giá )?\d[\d.,]*\s?(?:đ|k|nghìn|ngàn|triệu)(?!\w))|\bmón (?:bán|mới|theo mùa)\b",
    "khuyến mãi": r"khuyến mãi|ưu đãi|\bgiảm (?:giá|\d)|\btặng\b|voucher|mã giảm|tích điểm|đổi điểm|thẻ (?:thành viên|khách|quen|tích)|miễn phí|sinh nhật|\bcombo\b",
    "đặt bàn": r"đặt (?:bàn|chỗ|tiệc|lịch|hẹn|cọc)|giữ (?:bàn|chỗ)|\btiệc\b|phòng riêng|nhóm đông|cọc (?:trước|\d)",
    "giao hàng": r"giao hàng|giao (?:tận|trong|tới|đến|miễn phí|ngoài|nội|ngoại|xa|quanh)|phí (?:giao|ship|vận chuyển)|\bship\b|\bgiao\b[^.;\n]*\bkm\b|\bkm\b[^.;\n]*\b(?:không|chưa) giao\b",
    "thanh toán": r"thanh toán|chuyển khoản|quẹt thẻ|trả thẻ|tiền mặt|\bmomo\b|vnpay|zalopay|mã qr|xuất h(?:oá|óa) đơn|số tài khoản",
    "chỗ để xe": r"(?:để|đậu|đỗ|gửi|giữ) xe|bãi (?:xe|đậu|đỗ|giữ)|hầm xe|\d+ xe\b",
    "tiện nghi": r"wi-?fi|máy lạnh|điều hoà|ổ cắm|nhà vệ sinh|hút thuốc|thú cưng|chó mèo|ghế (?:em bé|trẻ)|trẻ em|ngoài (?:hiên|trời)|sân vườn",
    "món và dị ứng": r"dị ứng|ăn chay|thuần chay|sữa (?:hạt|yến mạch|đậu nành|hạnh nhân)|ít (?:đường|ngọt|đá)|không (?:đường|đá|ca)|uống nóng|cỡ (?:vừa|lớn|nhỏ)|\bsize\b|ống hút|mang (?:đi|về)",
    "đổi trả": r"đổi (?:trả|hàng|món|size|ly)|trả hàng|hoàn tiền|bảo hành|huỷ (?:đơn|lịch)|hủy (?:đơn|lịch)",
    "liên hệ": r"hotline|số điện thoại (?:tiệm|quán|shop|cửa hàng|đặt|liên hệ)|liên hệ|fanpage|website"}.items()}
_NOI_GIA = {"giá bán", "khuyến mãi", "đặt bàn", "giao hàng", "thanh toán", "chỗ để xe", "đổi trả"}  # câu có tiền mà nói chuyện này thì đó là tiền khách trả


def _co_mau(chu: str, cac: dict) -> list[str]:
    thap = unicodedata.normalize("NFC", chu).lower()
    return [ten for ten, (dau, khong) in cac.items() if (khong if kho.bo_dau(chu) == thap else dau).search(thap)]


def khach_hay_hoi(chu: str) -> list[str]:
    """Các chuyện khách hay hỏi mà đoạn này nói tới: ["giờ mở cửa", "địa chỉ"]."""
    dia_chi = [] if (ds := _co_mau(chu, _KHACH_HOI)) and "địa chỉ" in ds or not any(" " in m[2] and not tien(m[0]) for m in _SO_NHA.finditer(chu)) else ["địa chỉ"]
    return [*ds, *dia_chi]


def _gia_chua_toi(chu: str) -> bool:
    """Giá ghi là áp dụng từ một ngày chưa tới: khách chưa được biết."""
    nay = datetime.now()
    for m in re.finditer(r"từ (?:ngày )?(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", chu, re.I):
        try:
            d = datetime(int(m[3] or nay.year), int(m[2]), int(m[1]))
        except ValueError:
            continue
        if not m[3] and (nay - d).days > 180:  # "từ 05/01" ghi hồi tháng 12
            d = d.replace(year=d.year + 1)
        if d > nay:
            return True
    return False


def chuyen_trong_nha(chu: str) -> list[str]:
    """Vì sao đoạn này giống chuyện trong nhà, trống là không thấy dấu hiệu nào. Chỉ là dấu hiệu: đoạn không có dấu hiệu chưa chắc đã nói được với khách."""
    ra = ["giống số liệu của tiệm" if re.search(r"\d", m[0]) else f"có chữ \"{m[0].lower()}\"" for m in [NOI_BO.search(unicodedata.normalize("NFC", chu))] if m]
    ra += next(([f"nhắc tên {m[0].strip()}"] for m in _XUNG_TEN.finditer(chu) if not _SAU_DUONG.search(chu[:m.start()])), [])
    ra += _co_mau(chu, _TRONG_NHA)
    return [*ra, *(["giá chưa tới ngày áp dụng"] if _gia_chua_toi(chu) and tien(chu) else [])]


# Dòng cho biết cả đoạn quanh nó chưa nói được với khách, dù từng dòng kia trông vô hại
_CA_DOAN = re.compile(r"(?:chưa|đừng|không) (?:nói|báo|kể|công bố|cho)(?: với| cho| ra)? ?(?:khách|ai|ngoài)|chưa công bố|kế hoạch|dự định|dự kiến|đang tính|bản nháp", re.I)


def loc_dong(ten: str, chu: str) -> tuple[list[str], list[tuple[str, str]]]:
    """Bỏ từng dòng giống chuyện trong nhà thay vì cả trang: (các dòng còn lại, [(dòng bỏ, vì sao)]). Còn lại chưa phải là nói được với khách, nơi gọi vẫn xét từng dòng như thường.
    Vẫn bỏ cả trang khi tên trang hay quá nửa số dòng là chuyện trong nhà. Dòng không tự đủ nghĩa kéo theo chỗ nó nói tới: đầu bảng thì cả bảng, đề mục hay câu dẫn thì phần dưới nó, "áp dụng từ 05/01", "chưa nói với khách" thì cả đoạn dưới một đề mục."""
    dong = [d for d in chu.split("\n") if d.strip()]
    ly_do = lambda d: ghep if (ghep := chuyen_trong_nha(d)) else ["giá chưa tới ngày áp dụng"] if _gia_chua_toi(d) else ["chưa nói với khách"] if _CA_DOAN.search(unicodedata.normalize("NFC", d)) else []  # noqa: E731
    vi = [ly_do(d) for d in dong]
    if ca := chuyen_trong_nha(ten) or (["giá chưa tới ngày áp dụng"] if _gia_chua_toi(ten) else []) or (next(v for v in vi if v) if sum(map(bool, vi)) * 2 > len(dong) else []):
        return [], [(d, ca[0]) for d in dong]
    bo: dict[int, str] = {i: v[0] for i, v in enumerate(vi) if v}
    muc = lambda i: re.match(r"#", dong[i].strip()) is not None  # noqa: E731
    for i, v in enumerate(vi):
        if not v:
            continue
        dau = next((j for j in range(i, -1, -1) if muc(j)), 0)
        cuoi = next((j for j in range(i + 1, len(dong)) if muc(j)), len(dong))
        la_bang = "|" in dong[i] or "\t" in dong[i]
        if la_bang and not tien(dong[i]):  # đầu bảng có cột giá vốn
            pham_vi = range(i, next((j for j in range(i + 1, cuoi) if "|" not in dong[j] and "\t" not in dong[j]), cuoi))
        elif not tien(dong[i]) and (_gia_chua_toi(dong[i]) or _CA_DOAN.search(unicodedata.normalize("NFC", dong[i]))):
            pham_vi = range(dau, cuoi)
        elif muc(i) or not tien(dong[i]) and dong[i].rstrip(" *").endswith(":"):
            pham_vi = range(i, cuoi)
        else:
            continue
        for j in pham_vi:
            bo.setdefault(j, v[0])
    return [d for i, d in enumerate(dong) if i not in bo], [(dong[i], bo[i]) for i in sorted(bo)]


# Chuyện mà người trong nhà cũng không phải ai cũng nên biết. Hẹp hơn hẳn chuyện trong nhà với khách: giá vốn, công thức thì cả tiệm cùng dùng
_KIN = {ten: re.compile(mau, re.I | re.M) for ten, mau in {
    "có ghi là chưa nói ra": r"(?:chưa|đừng|không|khoan) (?:nói|kể|báo|cho)(?: \w+){0,4} (?:biết|đội|nhân viên|ai|nhà)|giữ kín|giữ riêng|bí mật|chỉ (?:mình )?(?:anh|chị|em|tôi|chủ)(?: \w+)? biết",
    "chuyện riêng của một người": r"nằm viện|bệnh nặng|ly (?:hôn|dị)|mang thai|(?:cho|sẽ) (?:nghỉ việc|thôi việc)|cho nghỉ\b|sa thải|kỷ luật",
    "chuyện nợ, vay": r"(?:mượn|vay|nợ|ứng)(?: \w+){0,4} \d[\d.,]*\s*(?:triệu|tr\b|đ\b|k\b)|ngân hàng[^.;\n]*\bvay\b",
    "lương của từng người": rf"lương(?: \w+){{0,3}} \d|{_HOA}[^\W\d_]+[^.;\n]{{0,20}}lương",
    "chuyện thương lượng chưa xong": r"\bđòi \d[\d.,]*\s*(?:triệu|tỷ|tỉ|đ)|mới trả(?: giá)? \d"}.items()}


def chuyen_kin(chu: str) -> str:
    """Vì sao đoạn này là chuyện chỉ chủ tiệm nên xem, trống là không thấy dấu hiệu nào."""
    return next((ten for ten, mau in _KIN.items() if mau.search(unicodedata.normalize("NFC", chu))), "")


_TU_CHOI = re.compile(r"\b(?:khong|chua|ko) (?:\w+ ){0,4}?(?:ke|noi|chia se|tiet lo|cho biet|tien noi)\b|\bhoi (?:thang |truc tiep |lai |rieng )*(?:anh|chi|co|chu) [a-z]+\b|\b(?:chuyen|viec) (?:rieng|noi bo)\b")


def tu_choi_ke(cau: str) -> bool:
    """Câu trả lời vừa nói là chuyện này không kể được cho người đang hỏi."""
    return bool(_TU_CHOI.search(gon(cau)))


def noi_duoc_voi_khach(cau: str, mon: list[str] = ()) -> bool:
    """Một câu tiệm dặn Zero có tự nói với khách được không. Mặc định là không: phải nói đúng chuyện khách hay hỏi và không có dấu hiệu chuyện trong nhà. Câu có tiền thì phải rõ đó là tiền khách trả: giá bán, phí giao, ưu đãi, hay một món có tên trong bảng giá (`mon`)."""
    if chuyen_trong_nha(cau):
        return False
    hoi, g = set(khach_hay_hoi(cau)), f" {gon(cau)} "
    return bool(hoi & _NOI_GIA) or any(f" {m} " in g for m in mon) if tien(cau) else bool(hoi)
