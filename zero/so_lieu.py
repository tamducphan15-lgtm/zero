"""Đọc số viết kiểu Việt và xem một con số có ra được từ dữ liệu bằng phép tính đơn giản không."""
import json
import re
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass

_BAC = {"nghìn": 1e3, "ngàn": 1e3, "k": 1e3, "triệu": 1e6, "tr": 1e6, "củ": 1e6, "tỷ": 1e9, "tỉ": 1e9}
_SO = re.compile(r"(?<![\w.,/:\-–])(\d{1,3}(?:[.,  ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)"
                 r"(?:\s?(nghìn|ngàn|triệu|tỷ|tỉ|k|tr|củ)(\d{1,3})?(?![^\W\d_]))?(?:\s?(%|phần trăm|đồng|đ|vnđ|vnd|₫|usd|\$)(?!\w))?", re.I)
_NGAY = re.compile(r"\d{4}-\d{1,2}-\d{1,2}(?:[T ]\d\d:\d\d(?::\d\d)?\S*)?|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b|\b\d{1,2}[/-](?:19|20)\d\d\b|\b\d{1,2}(?::\d\d){1,2}\b|\b\d{1,2}h\d{0,2}\b|"
                   r"\b(?:ngày|tháng|quý|năm)\s+\d{1,4}\b", re.I)
_DIEN_THOAI = re.compile(r"(?<![\d.,])(?:\+?84|0)(?:[ .\-]?\d){8,10}(?!\d)")
_GIA_DINH = re.compile(r"\bví dụ\b|\bgiả sử\b|\bchẳng hạn\b|\bnếu\b|\bthường\b|\bước (?:tính|chừng|lượng)|\btham khảo\b|\bnên\b|\bmục tiêu\b|\bđề xuất\b|\bgợi ý\b|\bphổ biến\b", re.I)
_HON = re.compile(r"(?:hơn|trên|gần|ngót|xấp xỉ|khoảng|cỡ|~)\s*$", re.I)
TRAN_DONG, TRAN_CAP = 1000, 45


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


def dang_ke(chu: str) -> bool:
    return any(s.dang_ke for s in doc_so(chu))


def _dien_thoai(chu: str) -> list[str]:
    return [m[0].strip() for m in _DIEN_THOAI.finditer(chu)]


_TINH_RA = re.compile(r"tổng|cộng|còn|chênh|tăng|giảm|hơn|kém|trừ|bớt|lãi|lỗ|trung bình|bình quân|mỗi|thực|sau|tỷ lệ|tỷ trọng|chiếm|%|so với|thành tiền|/", re.I)


def _dong_so(tra: str):
    """Từng số đáng kể trong câu trả lời, kèm việc nó có thể là số tính ra hay chỉ là số chép lại từ nguồn vào bảng."""
    dau = ""
    for dong in tra.splitlines():
        la_bang = dong.lstrip().startswith("|")
        dau = (dau or dong) if la_bang else ""
        for cau in re.split(r"(?<=[.!?;])\s", dong):
            if not _GIA_DINH.search(cau):
                yield from ((s, not la_bang or bool(_TINH_RA.search(dau + dong))) for s in doc_so(cau) if s.dang_ke)


def khong_co_nguon(cau: str, tra: str, nguon: str, nen: str, ket_qua: list[str]) -> list[str]:
    """Những con số đáng kể trong câu trả lời mà nguồn (điều đọc được ở lượt này, rồi hội thoại trước đó) không có và không tính ra được."""
    tra = re.sub(r"^\s*(`{3,}).*?(?:^\s*\1|\Z)|`[^`\n]*`|https?://\S+|\]\([^)\n]*\)", " ", tra, flags=re.S | re.M)
    lien = re.sub(r"(?<=\d)[ .\-]+(?=\d)", "", nguon + "\n" + nen)
    la = [d for d in _dien_thoai(tra) if re.sub(r"\D", "", d)[-9:] not in lien]
    tra = _DIEN_THOAI.sub(" ", tra)
    con = list(_dong_so(tra))
    if not con:
        return la
    goc, cu = _so_goc(nguon), _so_goc(nen)
    bac_khac = [1e3, 1e6, 1e9] if re.search(r"nghìn|ngàn|triệu|tỷ|\btr\b|million|thousand", nguon, re.I) else []
    co = sorted({*goc, *(g * b for g in goc for b in bac_khac), *(t for kq in ket_qua for t in _tu_bang(kq))})
    # thừa số và phần trăm phải là số người đọc thấy: trong câu hỏi, số đếm và phần trăm trong câu trả lời
    hien = {g for s in [*doc_so(cau), *(s for s in doc_so(tra) if s.phan_tram or not s.dang_ke)] for g, _ in s.gia if g > 1}
    da = {g for g in hien if g < 1000 and _thay(co, g, 1e-9)} | (set(goc) if len(goc) <= TRAN_CAP else set())
    for _ in range(4):  # số vừa xác nhận lại làm đầu vào cho số sau: tổng, rồi trung bình, rồi phần trăm
        cap, ty = _cap(da, hien)
        moi, sau = set(), []
        for s, tinh in con:  # số nhắc lại từ hội thoại trước phải đúng từng chữ số; số đọc ở lượt này được làm tròn
            hop = [g for g, sai in s.gia if _thay(co, g, sai) or _thay(cu, g, 0.5 if s.gia[0][0] >= 1000 else 1e-9) or tinh and _thay(ty if s.phan_tram else cap, g, sai)]
            moi |= set(hop)
            if not hop:
                sau.append((s, tinh))
        con = sau
        if not con or not moi - da:
            break
        da = {*sorted(da | moi, reverse=True)[:TRAN_CAP * 2]}
    return la + list(dict.fromkeys(s.chu for s, _ in con))


_VE = r"(\d[\d.,]*(?:\s?(?:nghìn|ngàn|triệu|tỷ|tỉ|k|tr)\b)?\s?%?)(?![²³^\d])"
_CHU_XEN = r"(?:\s+(?!x\s)[^\W\d_]+){0,3}\s*"
_PHEP = re.compile(rf"(?<![\w.,/×*+\-−^]){_VE}{_CHU_XEN}([×x*/÷+−\-])\s*{_VE}{_CHU_XEN}(?:([×x*/÷+−\-])\s*{_VE}{_CHU_XEN})?=\s*{_VE}")


def phep_tinh_sai(tra: str) -> list[str]:
    """Phép tính viết rõ ra (7.341.000 / 23 = 319.174) mà hai vế không bằng nhau, đã trừ hao làm tròn."""
    ra = []
    for m in _PHEP.finditer(tra):
        ve = [doc_so(g) for g in (m[1], m[3], m[5], m[6]) if g]
        dau = [d for d in (m[2], m[4]) if d]
        if any(len(v) != 1 for v in ve) or len(dau) == 2 and any(d in "+−-" for d in dau):
            continue
        so = [(s[0], s[0].gia[0][0] / (100 if s[0].phan_tram else 1), s[0].gia[0][1] / (100 if s[0].phan_tram else 1)) for s in ve]
        # thừa số nhỏ viết trần (23 đơn, 0,9) là số đúng, không phải số làm tròn
        so = [(s, g, 0.0 if g < 1000 and re.fullmatch(r"\d+(?:[.,]\d{1,2})?\s?%?", s.chu) else e) for s, g, e in so[:-1]] + so[-1:]
        if any(len(s.gia) > 1 for s, _, _ in so) or any(s.phan_tram for s, _, _ in so[:-1]) and any(d in "+−-" for d in dau):
            continue
        kq, sai = so[0][1:]
        for d, (_, g, e) in zip(dau, so[1:]):
            if d in "+−-":
                kq, sai = (kq + g if d == "+" else kq - g), sai + e
            elif d in "/÷":
                kq, sai = (kq / g, abs(kq / g) * (sai / abs(kq or 1) + e / g)) if g else (0, 1e18)
            else:
                kq, sai = kq * g, kq * e + g * sai
        dich, lech = so[-1][1:]
        if abs(kq - dich) > sai + lech and abs(kq * 100 - dich) > (sai + lech) * 100:
            ra.append(m[0].strip())
    return ra


def _thay(day: list[float], gia: float, sai: float) -> bool:
    i = bisect_left(day, gia - sai)
    return i < len(day) and day[i] <= gia + sai


def _so_goc(chu: str) -> list[float]:
    return sorted({g for s in doc_so(chu) for g, _ in s.gia if g > 0})


def _cap(so: set[float], hien: set[float]) -> tuple[list[float], list[float]]:
    """Mọi kết quả của một phép tính trên hai số: (số tiền, số lượng), (phần trăm)."""
    ra, ty = set(), set()
    for a in so:
        for b in so:
            ra |= {a + b, a - b}
            if b:
                ra.add(a / b)
                ty |= {a / b * 100, abs(a - b) / b * 100}
        for b in hien:
            ra |= {a * b, a * b / 100, a * (1 + b / 100), a * (1 - b / 100)}
    return sorted(ra), sorted(ty)


# ---------- bảng: cộng, trung bình, gộp nhóm ----------
def _bang(chu: str) -> list[list[list[str]]]:
    """Các bảng tìm thấy: JSON là danh sách đối tượng, hoặc các dòng liền nhau có cùng số cột."""
    if chu.lstrip()[:1] in "[{":
        try:
            return list(_bang_json(json.loads(chu)))
        except ValueError:
            pass
    ra, dang, tach = [], [], None
    for dong in re.sub(r"^\s*\d+[\t→]", "", chu, flags=re.M).splitlines():
        t = tach if tach and tach in dong else next((k for k in ("\t", "|", ";", ",") if k in dong), None)
        o = [x.strip(" '\"()") for x in dong.strip().strip("|").split(t)] if t else []
        if dang and (t != tach or len(o) != len(dang[0])):
            ra.append(dang)
            dang = []
        if len(o) > 1:
            dang, tach = [*dang, o], t
    return [b for b in [*ra, dang] if len(b) > 1]


def _bang_json(vat):
    if isinstance(vat, dict):
        for v in vat.values():
            yield from _bang_json(v)
    elif isinstance(vat, list) and vat and all(isinstance(d, dict) for d in vat):
        cot = list(dict.fromkeys(k for d in vat for k in d))
        yield [cot, *([str(d.get(k, "")) for k in cot] for d in vat)]
    elif isinstance(vat, list) and vat and all(isinstance(d, (int, float)) for d in vat):
        yield [[str(d), ""] for d in vat]


def _so_o(o: str) -> float | None:
    s = doc_so(o) if re.fullmatch(r"-?[\d.,  ]+\s*(?:%|đ|đồng|vnđ|₫)?", o or "", re.I) else []
    return s[0].gia[0][0] if len(s) == 1 else None


def _tu_bang(chu: str) -> set[float]:
    ra: set[float] = set()
    for dong in chu[:200_000].splitlines():  # một dòng nhiều số: T2 4.200.000, T3 3.900.000, ...
        so = [s.gia[0][0] for s in doc_so(dong) if s.gia[0][0] >= 1000]
        if 2 < len(so) <= 40:
            for i in range(len(so)):
                tong = 0.0
                for j in range(i, len(so)):
                    tong += so[j]
                    ra |= {tong, tong / (j - i + 1)}
    for bang in _bang(chu[:400_000]):
        ra |= _gop(bang[:TRAN_DONG + 1])
    return ra


def _gop(bang: list[list[str]]) -> set[float]:
    """Tổng, trung bình, số dòng: cả bảng, theo từng cột chữ, theo hai cột chữ, và phần còn lại khi bỏ một nhóm. Có và không tính dòng trùng."""
    ra: set[float] = set()
    for dong in (bang, [list(d) for d in dict.fromkeys(map(tuple, bang))]):
        cot = list(zip(*dong))
        so = {i: [_so_o(o) for o in c] for i, c in enumerate(cot)}
        la_so = [i for i, c in so.items() if sum(x is not None for x in c) >= max(2, 0.6 * len(c))][:6]
        do = [[x or 0.0 for x in so[i]] for i in la_so]
        nhan = [[a * b for a, b in zip(x, y)] for k, x in enumerate(do) for y in do[k + 1:]]
        giam = [[a * (1 - g / 100) for a, g in zip(x, y)] for x in nhan for y in do if max(y) <= 100]
        nhom = [[o.lower() for o in c] for i, c in enumerate(cot) if i not in la_so and 1 < len(set(c)) <= 60][:5]
        nhom += [[m[1] if (m := re.search(r"(?:^|\D)(\d{1,2}[/-]\d{4}|\d{4}-\d\d)", o)) else "" for o in c] for c in nhom if any(re.search(r"\d[/-]\d", o) for o in c)]
        khoa = [["" for _ in dong], *nhom, *([a + "\0" + b for a, b in zip(x, y)] for k, x in enumerate(nhom) for y in nhom[k + 1:])]
        for d in [*do, *nhan, *giam]:
            gop = []
            for kh in khoa:
                tong, dem = defaultdict(float), defaultdict(int)
                for k, v in zip(kh, d):
                    if v:
                        tong[k] += v
                        dem[k] += 1
                gop.append(tong)
                ra |= {*tong.values(), *(t / dem[k] for k, t in tong.items()), *map(float, dem.values())}
            ca = sum(d)
            ra |= {ca - t for g in gop[1:] for t in g.values()}
            for g2 in gop[1 + len(nhom):]:
                for k, t in g2.items():
                    a, b = k.split("\0")
                    ra |= {g[x] - t for g in gop[1:1 + len(nhom)] for x in (a, b) if x in g}
    return {x for x in ra if x > 0}
