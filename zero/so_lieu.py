"""Đọc số viết kiểu Việt và xem một con số có ra được từ dữ liệu bằng phép tính đơn giản không."""

import json
import re
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass

_BAC = {"nghìn": 1e3, "ngàn": 1e3, "k": 1e3, "triệu": 1e6, "tr": 1e6, "củ": 1e6, "tỷ": 1e9, "tỉ": 1e9}
_SO = re.compile(
    r"(?<![\w.,/:\-–])(\d{1,3}(?:[.,  ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)"
    r"(?:\s?(nghìn|ngàn|triệu|tỷ|tỉ|k|tr|củ)(\d{1,3})?(?![^\W\d_]))?(?:\s?(%|phần trăm|đồng|đ|vnđ|vnd|₫|usd|\$)(?!\w))?",
    re.I,
)
_NGAY = re.compile(
    r"\d{4}-\d{1,2}-\d{1,2}(?:[T ]\d\d:\d\d(?::\d\d)?\S*)?|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b|\b\d{1,2}[/-](?:19|20)\d\d\b|\b\d{1,2}(?::\d\d){1,2}\b|\b\d{1,2}h\d{0,2}\b|"
    r"\b(?:ngày|tháng|quý|năm)\s+\d{1,4}\b(?![.,]\d)",
    re.I,
)  # "cả năm 2.688.768.005 đ" là tiền, không phải năm 2
_DIEN_THOAI = re.compile(r"(?<![\d.,])(?:\+?84|0)(?:[ .\-]?\d){8,10}(?!\d)")
# Con số làm tên hay làm thông số, không phải số liệu: lời gọi hàm, phiên bản, mã đơn, số cổng, số dòng, mili giây
_MA_SO = re.compile(
    r"\b[A-Za-z_]\w*\((?![^()\n]*\d{3}[.,]\d{3}[.,]\d{3})[^()\n]*,[^()\n]*\)|(?<![\d.,])v?\d{1,3}\.\d{1,2}\.\d{1,3}(?![.,]?\d)|#\d+|"
    r"\b(?:cổng|port|http|pr|issue|commit|build|pid|status|line|dòng|mã(?: (?:đơn|lỗi|khách|hàng|vận đơn|số thuế))?|vận đơn|số dòng|phiên bản|bản)(?:\s+(?:số|là|mặc định(?: là)?|tối đa(?: là)?|trả(?: về)?))?\s*[:#]?\s*\d+(?![.,]?\d|\s?(?:đồng|đ|vnđ|vnd|₫|nghìn|triệu|tỷ)\b)|"
    r"(?<![\d.,])\d+\s?(?:ms|kb|mb|gb|tb|px|fps|rps|qps)\b",
    re.I,
)
_GIA_DINH = re.compile(
    r"\bví dụ\b|\bgiả sử\b|\bchẳng hạn\b|\bnếu\b|\bthường\b|\bước (?:tính|chừng|lượng)|\btham khảo\b|\bnên\b|\bmục tiêu\b|\bđề xuất\b|\bgợi ý\b|\bphổ biến\b",
    re.I,
)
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
        long_ = 1.0 if _HON.search(chu[: m.start()]) else 0.51
        gia = [(g * he, dv * he * long_) for g, dv in cach]
        lon, sai = gia[0]
        if he == 1 and not pt and lon >= 1000:  # 6.243.000 là số đã làm tròn tới nghìn
            tron = 10 ** (len(str(int(lon))) - len(str(int(lon)).rstrip("0")))
            gia[0] = (lon, max(sai, min(tron * 0.51, lon * 0.001)))
        nam = re.fullmatch(r"(?:19|20)\d\d", so) and not vi and not bac
        ra.append(So(m[0].strip(), gia, pt, bool(pt or bac or vi or lon >= 1000) and not nam and lon > 0 and not (pt and lon in (50, 100))))
    return ra


def cac_so(chu: str) -> list[str]:
    """Số liệu trong một câu, không kể số làm tên hay làm thông số."""
    return [s.chu for s in doc_so(_MA_SO.sub(" ¤ ", chu))]


def la_so_lon(chu: str) -> bool:
    """Từ một nghìn trở lên: giá, số tiền, không phải số thứ tự hay phần trăm."""
    return any(g >= 1000 for s in doc_so(chu) if not s.phan_tram for g, _ in s.gia)


def dang_ke(chu: str) -> bool:
    return any(s.dang_ke for s in doc_so(chu))


def _dien_thoai(chu: str) -> list[str]:
    return [m[0].strip() for m in _DIEN_THOAI.finditer(chu)]


_TINH_RA = re.compile(
    r"tổng|cộng|còn|chênh|tăng|giảm|hơn|kém|trừ|bớt|lãi|lỗ|trung bình|bình quân|mỗi|thực|sau|tỷ lệ|tỷ trọng|chiếm|%|so với|thành tiền|/",
    re.I,
)


def _dong_so(tra: str):
    """Từng số đáng kể trong câu trả lời, kèm việc nó có thể là số tính ra hay chỉ là số chép lại từ nguồn vào bảng."""
    dau = ""
    for dong in tra.splitlines():
        la_bang = dong.lstrip().startswith("|")
        dau = (dau or dong) if la_bang else ""
        for cau in re.split(r"(?<=[.!?;])\s", dong):
            if not _GIA_DINH.search(cau):
                yield from ((s, not la_bang or bool(_TINH_RA.search(dau + dong))) for s in doc_so(cau) if s.dang_ke)


def khong_co_nguon(cau: str, tra: str, nguon: str, nen: str, ket_qua: list[str], tra_mang: bool = False, can_ro: bool = False) -> list[str]:
    """Những con số đáng kể trong câu trả lời mà nguồn (điều đọc được ở lượt này, rồi hội thoại trước đó) không có và không tính ra được.

    Bảng từ ba cột số trở lên, hay điều tra trên mạng, thì cách tính quá nhiều, "không tính ra được" chưa phải là sai: lúc đó chỉ nghi
    số chép lệch một chữ số so với nguồn. `can_ro`: kể hết số chưa lần ra, để biết được nói là đã đối chiếu chưa.
    """
    tra = re.sub(r"^\s*(`{3,}).*?(?:^\s*\1|\Z)|`[^`\n]*`|https?://\S+|\]\([^)\n]*\)", " ", tra, flags=re.S | re.M)
    tra = _MA_SO.sub(" ¤ ", tra)  # chỉ che ở câu trả lời: nguồn có ghi "mã 7781" thì câu sau nhắc 7781 vẫn là có nguồn
    lien = re.sub(r"(?<=\d)[ .\-]+(?=\d)", "", nguon + "\n" + nen)
    la = [d for d in _dien_thoai(tra) if re.sub(r"\D", "", d)[-9:] not in lien]
    tra = _DIEN_THOAI.sub(" ", tra)
    con = list(_dong_so(tra))
    if not con:
        return la
    bang = [b for kq in ket_qua for b in _bang(kq[:400_000])]
    goc = sorted(
        {*_so_goc(nguon), *(g for b in bang for d in b[:TRAN_DONG] for o in d if (g := _so_o(o)))}
    )  # ô CSV dính dấu phẩy nên đọc riêng
    goc = sorted({*goc, *_so_goc(re.sub(r"(?<![\w.,)])-(?=\d)", " ", nguon))})  # số âm trong kết quả tính: lỗ -31.577.648
    goc = sorted({*goc, *_so_goc(re.sub(r"(?<=[^\W\d]),(?=\d)", ", ", nguon))})  # CSV một dòng: "Ghế xoay,1250000"
    cu = _so_goc(nen)
    bac_khac = [1e3, 1e6, 1e9] if re.search(r"nghìn|ngàn|triệu|tỷ|\btr\b|million|thousand", nguon, re.I) else []
    co = sorted({*goc, *(g * b for g in goc for b in bac_khac), *(t for kq in ket_qua for t in _tu_bang(kq)), *_cong_cot(tra)})
    # thừa số và phần trăm phải là số người đọc thấy: trong câu hỏi, số đếm và phần trăm trong câu trả lời
    hien = {g for s in [*doc_so(cau), *(s for s in doc_so(tra) if s.phan_tram or not s.dang_ke)] for g, _ in s.gia if g > 1}
    da = {g for g in hien if g < 1000 and _thay(co, g, 1e-9)} | (set(goc) if len(goc) <= TRAN_CAP else set())
    for _ in range(4):  # số vừa xác nhận lại làm đầu vào cho số sau: tổng, rồi trung bình, rồi phần trăm
        nhan, cap, ty = _cap(da, hien)
        moi, sau = set(), []
        for s, tinh in con:  # số nhắc lại từ hội thoại trước phải đúng từng chữ số; số đọc ở lượt này được làm tròn
            hop = [
                g
                for g, sai in s.gia
                if _thay(co, g, sai)
                or _thay(cu, g, 0.5 if s.gia[0][0] >= 1000 else 1e-9)
                or _thay(nhan, g, sai)
                or tinh
                and _thay(ty if s.phan_tram else cap, g, sai)
            ]
            moi |= set(hop)
            if not hop:
                sau.append((s, tinh))
        con = sau
        moi |= {g for g in hien if g < 1000 and _thay(cap, g, 1e-9)}  # 21 đơn còn lại là 23 đơn trừ 2 đơn huỷ
        if not con or not moi - da:
            break
        da = {*sorted(da | moi, reverse=True)[: TRAN_CAP * 2]}
    con = [s for s in _chuoi_tinh(con, tra, co, hien) if not _hai_buoc(goc, s)]
    if not can_ro and (tra_mang or any(_so_cot_so(b) > 2 for b in bang)):
        con = [s for s in con if _lech_mot_chu(s.gia[0][0], goc)]
    if not tra_mang:  # bảng dài sinh ra hàng nghìn tổng nên số chép lệch vẫn dễ trùng một tổng nào đó: số viết đủ năm chữ số có nghĩa mà lệch đúng một chữ so với nguồn thì nghi luôn
        con += [
            s
            for s, _ in _dong_so(tra)
            if not s.phan_tram
            and s.gia[0][0] == int(s.gia[0][0])
            and len(str(int(s.gia[0][0])).rstrip("0")) >= 5
            and not _thay(goc, s.gia[0][0], 1e-6)
            and not _thay(cu, s.gia[0][0], 1e-6)
            and _lech_mot_chu(s.gia[0][0], goc)
        ]
    return la + list(dict.fromkeys(s.chu for s in con))


def _chuoi_tinh(con: list, tra: str, co: list[float], hien: set[float]) -> list[So]:
    """Câu trả lời bày từng bước (tiền hàng, giảm 5%, cộng phí giao, ra tổng): số sau tính từ số trước, và số đầu có trong nguồn. Trả về số nào không lần ra được.
    Chỉ ghép các số nằm ngay trong câu trả lời nên ít khi trùng ngẫu nhiên, dù tệp nguồn có hàng trăm số."""
    so = [s for s in doc_so(tra) if s.gia[0][0] > 0]
    nho = {*hien, *(g for s in so if not s.dang_ke for g, _ in s.gia)}  # số đếm và phần trăm
    con = [s for s, _ in con]
    la = {s.chu for s in con}
    chac = {s.gia[0][0] for s in so if s.dang_ke and not s.phan_tram and s.chu not in la}
    dem = [n for n in nho if n <= 1000 and n == int(n)]
    chac |= {
        g for s in con if not s.phan_tram for g in (s.gia[0][0],) if any(_thay(co, g / n, 1e-6) for n in dem)
    }  # 5 ghế mà không viết ra đơn giá
    while con and chac:
        duoc = {x for a in chac for n in nho for x in (a * n, a * n / 100, a * (1 - n / 100), a * (1 + n / 100))} | {
            x for a in chac for b in chac for x in (a + b, a - b)
        }
        tich = [a * n for a in chac for n in nho if n < 1000]
        duoc |= {a + b for a in tich for b in tich} if len(tich) <= 200 else set()  # 5 ghế và 2 bàn gộp thẳng một con số
        if len(chac) <= 12:  # tiền hàng trừ giảm giá cộng phí giao, không viết số ở giữa
            duoc |= {a + d * b + e * c for a in chac for b in chac for c in chac for d in (1, -1) for e in (1, -1)}
            duoc |= {a * (1 - n / 100) + b for a in chac for b in chac for n in nho if n < 100}
        duoc = sorted(duoc)
        ra = [
            s
            for s in con
            if (
                any(abs(100 - s.gia[0][0] - n) < 1e-9 for n in nho)
                if s.phan_tram
                else any(_thay(duoc, g, max(1.0, min(sai, g * 1e-6))) for g, sai in s.gia)
            )
        ]
        if not ra:
            break
        chac |= {s.gia[0][0] for s in ra if not s.phan_tram}
        nho |= {s.gia[0][0] for s in ra if s.phan_tram}
        con = [s for s in con if s not in ra]
    return con


def _hai_buoc(goc: list[float], s: So) -> bool:
    """(tổng trừ tiền huỷ) chia (số đơn trừ đơn huỷ): hai phép tính liền nhau. Chỉ nhận khi số viết đủ chữ số, số làm tròn thì trùng ngẫu nhiên quá dễ."""
    gia, sai = s.gia[0]
    if len(goc) > 14 or sai > gia * 1e-5:
        return False
    mot = {a + d * b for a in goc for b in goc for d in (1, -1)} | {a * b for a in goc for b in goc}
    mot = {m for m in mot if m > 0}
    return any(abs(a / b - gia) <= sai for a in mot for b in mot if b < 1000) or any(
        abs(a + d * b - gia) <= sai for a in mot for b in goc for d in (1, -1)
    )


def _lech_mot_chu(gia: float, goc: list[float]) -> bool:
    """Chép sai một chữ số, hoặc đảo hai chữ số liền nhau, so với một số trong nguồn."""
    a = str(int(gia))
    for g in goc:
        b = str(int(g))
        if len(a) == len(b) >= 4 and a != b:
            khac = [i for i in range(len(a)) if a[i] != b[i]]
            if len(khac) == 1 or len(khac) == 2 and khac[1] == khac[0] + 1 and a[khac[0]] == b[khac[1]] and a[khac[1]] == b[khac[0]]:
                return True
    return False


_TRON_DONG = re.compile(r"[(\-−]?\s*\d{1,3}(?:[.,]\d{3})+\s*(?:đồng|đ|vnđ|vnd|₫)?\s*\)?\s*(?:đồng|đ|vnđ|vnd|₫)?", re.I)


def _dau(o: str) -> int:
    """Kế toán viết số âm trong ngoặc: (2.450.000)."""
    return -1 if re.match(r"\s*(?:\(\s*\d[\d.,\s]*(?:đồng|đ|vnđ|vnd|₫)?\s*\)|[\-−]\s*\d)", o, re.I) else 1


def tong_sai(tra: str) -> list[str]:
    """Dòng "Tổng" ở cuối bảng trong câu trả lời mà không bằng tổng các dòng trên."""
    ra, bang = [], []
    for dong in [*tra.splitlines(), ""]:
        if dong.lstrip().startswith("|"):
            bang.append([o.strip(" *") for o in dong.strip().strip("|").split("|")])
            continue
        if len(bang) > 4 and re.match(r"(?:tổng|cộng|tổng cộng)\b", bang[-1][0], re.I):
            for i, o in enumerate(bang[-1][1:], 1):
                cot = [doc_so(d[i]) if i < len(d) else [] for d in bang[2:-1] if not re.match(r"(?:tổng|cộng)\b", d[0], re.I)]
                cuoi = doc_so(o)
                if len(cuoi) == 1 and not cuoi[0].phan_tram and cot and all(len(c) == 1 for c in cot):
                    o_chu = [d[i] for d in bang[2:-1] if not re.match(r"(?:tổng|cộng)\b", d[0], re.I)]
                    dich, o_tren = _dau(o) * abs(cuoi[0].gia[0][0]), [_dau(x) * abs(c[0].gia[0][0]) for x, c in zip(o_chu, cot)]
                    if min(o_tren) >= 0 and min(o_tren) <= dich <= max(o_tren):
                        continue  # cột đơn giá, trung bình: dòng cuối là bình quân chứ không phải tổng. Có số âm thì tổng nằm giữa là thường
                    tong, sai = sum(o_tren), sum(c[0].gia[0][1] for c in cot) + cuoi[0].gia[0][1]
                    if all(_TRON_DONG.fullmatch(x.strip()) for x in (*o_chu, o)):
                        sai = 0.5  # viết đủ tới từng đồng thì lệch một đồng cũng là sai
                    if abs(tong - dich) > sai and not any(
                        abs(sum(o_tren[i:]) - dich) <= sai for i in range(1, len(o_tren) - 1)
                    ):  # "Tổng chi phí" nằm dưới dòng doanh thu: chỉ cộng các dòng từ chi phí đầu tiên
                        ra.append(f"dòng {bang[-1][0]} ghi {o}, cộng các dòng trên ra {tong:,.0f}".replace(",", "."))
        bang = []
    return ra


_VE = r"\d[\d.,]*(?:\s?(?:nghìn|ngàn|triệu|tỷ|tỉ|k|tr)\b)?\s?%?(?![²³^\d])"
_CHU_XEN = r"(?:\s+(?!x\s)[^\W\d_]+){0,3}\s*"
_PHEP = re.compile(rf"({_VE}{_CHU_XEN}(?:[×x*/÷+−\-]\s*{_VE}{_CHU_XEN}){{1,6}})=\s*({_VE})")


def phep_tinh_sai(tra: str) -> list[str]:
    """Phép tính viết rõ ra (7.341.000 / 23 = 319.174) mà hai vế không bằng nhau, đã trừ hao làm tròn."""
    ra = []
    for m in _PHEP.finditer(tra):
        if re.search(r"[×x*/÷+−\-–=)\d.,]\s*$", tra[: m.start()]) or re.match(r"\s*[^\W\d_]{0,6}\s*[×x*/÷+−(]", tra[m.end() :]):
            continue  # chỉ thấy một khúc của phép tính dài hơn
        dau = re.findall(r"[×x*/÷+−\-](?=\s*\d)", m[1])
        ve = [doc_so(v) for v in [*re.split(r"[×x*/÷+−\-](?=\s*\d)", m[1]), m[2]]]
        cong_tru = [d in "+−-" for d in dau]
        if (
            any(len(v) != 1 or len(v[0].gia) > 1 and "," in v[0].chu for v in ve)
            or any(cong_tru)
            and (not all(cong_tru) or any(v[0].phan_tram for v in ve))
        ):
            continue
        so = [(v[0].chu, *(x / (100 if v[0].phan_tram else 1) for x in v[0].gia[0])) for v in ve]
        # thừa số nhỏ viết trần (23 đơn, 0,9) là số đúng, không phải số làm tròn
        so = [(c, g, 0.0 if g < 1000 and re.fullmatch(r"\d+(?:[.,]\d{1,2})?\s?%?", c) else e) for c, g, e in so[:-1]] + so[-1:]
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


def _cap(so: set[float], hien: set[float]) -> tuple[list[float], list[float], list[float]]:
    """Mọi kết quả của một phép tính trên hai số: (nhân với số người đọc thấy), (cộng, trừ, chia), (phần trăm)."""
    nhan, ra, ty = set(), set(), set()
    for a in so:
        for b in so:
            ra |= {a + b, a - b}
            if b:
                ra.add(a / b)
                ty |= {a / b * 100, abs(a - b) / b * 100}
        for b in hien:
            nhan |= {a * b, a * b / 100, a * (1 + b / 100), a * (1 - b / 100)}
    return sorted(nhan), sorted(ra), sorted(ty)


def _cong_cot(tra: str) -> set[float]:
    """Dòng tổng trong bảng của chính câu trả lời: cộng các ô ở trên. Từng ô vẫn phải tự có nguồn."""
    ra, cot = set(), defaultdict(list)
    for dong in [*tra.splitlines(), ""]:
        if not dong.lstrip().startswith("|"):
            cot.clear()
            continue
        for i, o in enumerate(dong.strip().strip("|").split("|")):
            so = doc_so(o)
            if len(so) == 1 and so[0].dang_ke:
                ra |= {sum(cot[i][k:]) for k in range(len(cot[i]) - 1)}  # ít nhất hai ô, để không ô nào tự làm chứng cho mình
                cot[i].append(so[0].gia[0][0])
    return ra


# ---------- bảng: cộng, trung bình, gộp nhóm ----------
def _bang(chu: str) -> list[list[list[str]]]:
    """Các bảng tìm thấy: JSON là danh sách đối tượng, hoặc các dòng liền nhau có cùng số cột."""
    chu = re.sub(r"^\s*\d+[\t→]", "", chu, flags=re.M)  # số dòng của công cụ Read
    if chu.lstrip()[:1] in ("[", "{"):
        try:
            return list(_bang_json(json.loads(chu)))
        except ValueError:
            pass
    ra, dang, tach = [], [], None
    for dong in chu.splitlines():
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


def _so_cot_so(bang: list[list[str]]) -> int:
    return sum(sum(_so_o(o) is not None for o in c) >= max(2, 0.6 * len(c)) for c in zip(*bang[:60]))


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
    doc = [next((s.gia[0][0] for s in doc_so(d) if s.gia[0][0] >= 1000), None) for d in chu[:200_000].splitlines()]
    ra |= {
        sum(doc[i:j]) for i in range(len(doc)) for j in range(i + 2, min(i + 25, len(doc)) + 1) if None not in doc[i:j]
    }  # mỗi dòng một món tiền
    for bang in _bang(chu[:400_000]):
        ra |= _gop(bang[: TRAN_DONG + 1])
    return ra


def _gop(bang: list[list[str]]) -> set[float]:
    """Tổng, trung bình, số dòng: cả bảng, theo từng cột chữ, theo hai cột chữ, và phần còn lại khi bỏ một nhóm. Có và không tính dòng trùng."""
    ra: set[float] = set()
    for dong in (bang, [list(d) for d in dict.fromkeys(map(tuple, bang))]):
        cot = list(zip(*dong))
        so = {i: [_so_o(o) for o in c] for i, c in enumerate(cot)}
        la_so = [i for i, c in so.items() if sum(x is not None for x in c) >= max(2, 0.6 * len(c))][:6]
        do = [[x or 0.0 for x in so[i]] for i in la_so]
        nhan = [[a * b for a, b in zip(x, y)] for k, x in enumerate(do) for y in do[k + 1 :]]
        giam = [[a * (1 - g / 100) for a, g in zip(x, y)] for x in nhan for y in do if max(y) <= 100]
        giam += [[a * (1 - g / 100) for a, g in zip(x, y)] for x in do for y in do if max(y) <= 100 < max(x)]
        cong = (
            [[a + dau * c for a, c in zip(x, z)] for x in nhan for z in do for dau in (1, -1)] if len(do) <= 4 else []
        )  # công × lương ngày + thưởng
        nhom = [[o.lower() for o in c] for i, c in enumerate(cot) if i not in la_so and 1 < len(set(c)) <= 60][:5]
        nhom += [
            [m[1] if (m := re.search(r"(?:^|\D)(\d{1,2}[/-]\d{4}|\d{4}-\d\d)", o)) else "" for o in c]
            for c in nhom
            if any(re.search(r"\d[/-]\d", o) for o in c)
        ]
        khoa = [["" for _ in dong], *nhom, *([a + "\0" + b for a, b in zip(x, y)] for k, x in enumerate(nhom) for y in nhom[k + 1 :])]
        for d in [*do, *nhan, *giam, *cong]:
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
            for g2 in gop[1 + len(nhom) :]:
                for k, t in g2.items():
                    a, b = k.split("\0")
                    ra |= {g[x] - t for g in gop[1 : 1 + len(nhom)] for x in (a, b) if x in g}
    return {x for x in ra if x > 0}
