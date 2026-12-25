"""Đọc lịch ngay trong câu giao việc ở trang Việc: "7 giờ tối mỗi ngày viết một câu thơ" là 19:00 mỗi ngày. Hàm thuần, không gọi model, giờ hiện tại do nơi gọi đưa vào.

Chỉ để đổi nút và điền sẵn biểu mẫu: người vẫn xem rồi mới bấm Đặt lịch. Trong trò chuyện thì model tự hiểu câu và gọi `dat_viec`."""
import re
from datetime import datetime, timedelta

from . import lich
from .kho import bo_dau
from .kiem_khach import _GIO as GIO
from .kiem_khach import _phut as phut_cua
from .loi import Loi

_THU = r"(?:hai|ba|tư|năm|sáu|bảy|[2-7])"
_SO_THU = {"hai": 0, "2": 0, "ba": 1, "3": 1, "tu": 2, "4": 2, "nam": 3, "5": 3, "sau": 4, "6": 4, "bay": 5, "7": 5}
_LAP = r"(?:mỗi|mọi|hằng|hàng)"
_BUOI = {"sang": 8 * 60, "trua": 12 * 60, "chieu": 15 * 60, "toi": 20 * 60, "dem": 22 * 60}  # câu chỉ nói buổi thì lấy giờ này


def doc(cau: str, nay: datetime) -> dict | None:
    """{"lich", "chu", "kieu", "loi_giao"}, hay None khi câu không hẹn giờ nào. kieu: "nhac" khi câu nhờ nhắc, khi đó loi_giao là phần cần nhắc."""
    t = " ".join(cau.lower().split())
    khong_dau = t == bo_dau(t)

    def tim(mau: str) -> re.Match | None:  # người gõ không dấu thì mẫu cũng bỏ dấu
        return re.search(bo_dau(mau) if khong_dau else mau, t)

    l = _lich(t, tim, nay)
    if not l:
        return None
    try:
        l = lich.chuan(l, nay)
    except Loi:
        return None
    nhac = re.search(r"\bnhắc\s+(?:cho\s+)?(?:tôi|mình|em|anh|chị|tớ)\s+(.+)$" if not khong_dau else r"\bnhac\s+(?:cho\s+)?(?:toi|minh|em|anh|chi)\s+(.+)$", " ".join(cau.split()), re.I)
    # "15 phút nữa nhắc tôi gọi lại cho kho": tới lúc nhắc thì chỉ còn "Gọi lại cho kho". Giờ nằm trong phần đó thì giữ nguyên câu
    con = nhac[1] if nhac and not doc(nhac[1], nay) else ""
    return {"lich": l, "chu": lich.bang_loi(l), "kieu": "nhac" if nhac else "lam", "loi_giao": con[:1].upper() + con[1:]}


def _lich(t: str, tim, nay: datetime) -> dict | None:
    if m := tim(r"(?<![\w.,/])(\d{1,3}|nửa)\s*(phút|tiếng|giờ|ngày|tuần)(\s+rưỡi)?\s+nữa\b"):
        don = bo_dau(m[2])
        so = 0.5 if not m[1].isdigit() else int(m[1]) + (0.5 if m[3] else 0)
        if don in ("phut", "tieng", "gio"):
            return {"kieu": "mot_lan", "sau_phut": round(so * (1 if don == "phut" else 60))}
        gio, _ = _gio(t)
        ngay = nay + timedelta(days=int(so) * (7 if don == "tuan" else 1))
        return _luc(ngay, 8 * 60 if gio is None else gio)
    if (m := tim(r"\b(?:cứ|mỗi)\s+(\d{1,4})?\s*(phút|tiếng|giờ)\b(?!\s*(?:sáng|trưa|chiều|tối|đêm))")) or (m := tim(r"(?<![\w.,/])(\d{1,4})\s*(phút|tiếng|giờ)\s+(?:một|1)\s+lần\b")):
        return {"kieu": "moi", "phut": max(lich.PHUT_IT_NHAT, int(m[1] or 1) * (1 if bo_dau(m[2]) == "phut" else 60))}

    gio, ro = _gio(t)
    buoi = tim(r"\b(sáng|trưa|chiều|tối|đêm)\b")
    theo_buoi = _BUOI[bo_dau(buoi[1])] if buoi else 8 * 60
    phut = theo_buoi if gio is None else gio
    thu = _cac_thu(tim)
    if tim(_LAP + r"\s+tháng\b"):
        ngay = tim(r"\b(?:ngày|mùng|mồng)\s+(\d{1,2})\b(?!\s*/)")
        return {"kieu": "thang", "ngay": 31 if tim(r"\bcuối tháng\b") else int(ngay[1]) if ngay else 1, "gio": _hhmm(phut)}
    if tim(_LAP + r"\s+(?:ngày|sáng|trưa|chiều|tối|đêm|buổi|tuần|thứ|chủ nhật|cuối tuần)\b") or tim(r"\b(?:ngày|sáng|trưa|chiều|tối|đêm|tuần|thứ " + _THU + r"|chủ nhật) nào cũng\b"):
        if not thu and tim(r"\b" + _LAP + r"\s+cuối tuần\b"):
            thu = [5, 6]
        if not thu and tim(_LAP + r"\s+tuần\b"):
            thu = [0]
        return {"kieu": "tuan", "thu": thu, "gio": _hhmm(phut)} if thu and len(thu) < 7 else {"kieu": "ngay", "gio": _hhmm(phut)}

    # Một lần: phải có giờ rõ ràng, hoặc mở đầu bằng lúc làm. "Tóm tắt tin hôm nay" thì vẫn là làm ngay
    dau = tim(r"^(?:vào\s+|lúc\s+)?(?:(?:sáng|trưa|chiều|tối|đêm)\s+(?:mai|nay|mốt|thứ|chủ nhật)|(?:ngày\s+)?mai\b|ngày kia\b|thứ\s+" + _THU + r"\b|chủ nhật\b)")
    if not ro and not dau:
        return None
    ngay = None
    if m := tim(r"(?<![\d/.,-])(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?(?![\d/])"):
        try:
            ngay = datetime(int(m[3] or nay.year), int(m[2]), int(m[1]))
        except ValueError:
            return None
        if not m[3] and _luc_that(ngay, phut) <= nay:
            ngay = ngay.replace(year=nay.year + 1, day=min(ngay.day, 28) if ngay.month == 2 else ngay.day)
    elif tim(r"\b(?:ngày kia|mốt)\b"):
        ngay = nay + timedelta(days=2)
    elif tim(r"(?:\b(?:ngày|sáng|trưa|chiều|tối|đêm)\s+mai\b|^mai\b|(?:giờ|\dh|\d|vào|lúc)\s+mai\b)"):
        ngay = nay + timedelta(days=1)
    elif thu:
        cach = (thu[0] - nay.weekday()) % 7
        ngay = nay + timedelta(days=cach + (7 if tim(r"\btuần (?:sau|tới)\b") and cach + nay.weekday() < 7 else 0))
        if _luc_that(ngay, phut) <= nay:
            ngay += timedelta(days=7)
    else:
        ngay = nay
        if _luc_that(ngay, phut) <= nay:  # giờ đó hôm nay qua rồi thì là ngày mai
            ngay += timedelta(days=1)
    return _luc(ngay, phut)


def _gio(t: str) -> tuple[int | None, bool]:
    """Phút trong ngày của giờ đầu tiên trong câu, và giờ đó có rõ là một lúc hẹn không: "họp 2 giờ" là hai tiếng đồng hồ, chưa phải hẹn."""
    for m in GIO.finditer(t):
        if re.match(r"\s*(?:nữa|nua|một lần|mot lan|1 lần|liền|lien|đồng hồ|dong ho)\b", t[m.end():]) or ":" in m[0] and not m[2] or int(m[1]) > 24 or int(m[2] or 0) > 59:
            continue
        buoi, so, le = bo_dau(m[4] or ""), int(m[1]), 30 if m[3] else int(m[2] or 0)
        rieng = re.search(r"\b(sáng|trưa|chiều|tối|đêm)\b", t) if not buoi else None  # "mỗi tối lúc 8 giờ": buổi nằm xa giờ
        if rieng:
            buoi = bo_dau(rieng[1])
        if buoi == "dem" and (so < 6 or so == 12):
            phut = so % 12 * 60 + le
        elif rieng:
            phut = (so + (12 if so < 12 and buoi in ("chieu", "toi", "dem") or buoi == "trua" and so < 10 else 0)) * 60 + le
        else:
            cac = phut_cua(m)
            phut = min(cac) if buoi or so >= 6 else max(cac)  # "3 giờ" trơ thì thường là 3 giờ chiều
        ro = bool(m[4] or ":" in m[0] or re.search(r"\dh", m[0]) or m.start() == 0 or re.search(r"(?:lúc|luc|vào|vao|đúng|trước|truoc)\s+$", t[:m.start()]) or rieng)
        return phut % 1440, ro
    return None, False


def _cac_thu(tim) -> list[int]:
    so = lambda chu: _SO_THU[bo_dau(chu)]  # noqa: E731
    ra = set()
    if m := tim(r"\bthứ\s+(" + _THU + r")\s*(?:tới|đến|-)\s*(?:thứ\s+)?(" + _THU + r")\b"):
        ra = set(range(so(m[1]), so(m[2]) + 1))
    elif m := tim(r"(?<!lần )(?<!bản )(?<!người )\bthứ\s+(" + _THU + r"\b(?:\s*(?:,|và|hay|hoặc)\s*(?:thứ\s+)?" + _THU + r"\b)*)"):
        ra = {so(x) for x in re.findall(r"\b(?:hai|ba|tư|tu|năm|nam|sáu|sau|bảy|bay|[2-7])\b", m[1])}
    if tim(r"\b(?:chủ nhật|cn)\b"):
        ra.add(6)
    return sorted(ra)


def _hhmm(phut: int) -> str:
    return f"{phut // 60:02}:{phut % 60:02}"


def _luc_that(ngay: datetime, phut: int) -> datetime:
    return ngay.replace(hour=phut // 60, minute=phut % 60, second=0, microsecond=0, tzinfo=None)


def _luc(ngay: datetime, phut: int) -> dict:
    return {"kieu": "mot_lan", "luc": _luc_that(ngay, phut).isoformat(timespec="minutes")}
