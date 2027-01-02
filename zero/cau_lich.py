"""Đọc lịch ngay trong câu giao việc ở trang Việc: "7 giờ tối mỗi ngày viết một câu thơ" là 19:00 mỗi ngày. Hàm thuần, không gọi model, giờ hiện tại do nơi gọi đưa vào.

Thà không mời đặt lịch còn hơn mời sai: câu phải có ý hẹn rõ (giờ đứng đầu câu, "nhắc tôi", "làm lúc", "mỗi", "15 phút nữa") và lịch phải đặt được đúng như câu nói. Còn ngờ thì `doc` trả None, `co_gio` cho trang biết để mách nút Đặt theo giờ.
Cách đọc: tìm các mẩu giờ, ngày, thứ, "mỗi"; mẩu đứng liền nhau thành một cụm; tìm cụm là lời hẹn, các cụm còn lại là nội dung việc; ghép cụm đó thành lịch."""

import re
import unicodedata
from datetime import datetime, timedelta
from functools import lru_cache

from . import lich
from .kho import bo_dau
from .loi import Loi

BUOI = {"sang": 8 * 60, "trua": 12 * 60, "chieu": 15 * 60, "toi": 20 * 60, "dem": 22 * 60}  # câu chỉ nói buổi thì lấy giờ này
_B = r"(?:sáng|trưa|chiều|tối|đêm)"
_THU = r"(?:hai|ba|tư|năm|sáu|bảy|[2-7])(?!\s*(?:giờ|h\b|h\d|g\b|g\d|rưỡi|kém|phút|tiếng|:|/|\d))\b"
_SO_THU = {"hai": 0, "2": 0, "ba": 1, "3": 1, "tu": 2, "4": 2, "nam": 3, "5": 3, "sau": 4, "6": 4, "bay": 5, "7": 5}
_TOI = r"(?:tôi|mình|em|anh|chị|tớ|tui|cả nhà|bọn mình|chúng tôi)"
_MOI = (
    "(?:mỗi|mọi|hằng|"
    + "".join(
        f"(?<!{x} )"
        for x in "bán đơn khách mặt giao nhập kho cửa nhà gửi trả lấy xuất đặt mua tồn ngân gom soạn gói đóng kiểm hết món đổi nhận lô".split()
    )
    + "hàng)"
)  # "bán hàng tháng này" không phải "hàng tháng"
_GIO = r"\d{1,2}(?:\s?(?:giờ|h|g)(?:\s?\d{2})?|:\d{2})"
_KHONG_PHUT = r"(?!\s*(?:km|cây|người|khách|đơn|kg|ký|%|k\b|nghìn|ngàn|triệu|đồng|cái|ly|bàn|suất|trang|bài|câu|món)\b)"

# Mẩu thời gian. Tìm theo thứ tự này, mẩu nào nhận rồi thì mẩu sau không nhận lại
_MAU = [
    # điều nói tới thời gian mà lịch của Zero không đặt được, hay chưa đủ rõ để đặt
    (
        "kho",
        r"\b(?:cứ|mỗi|cách)\s+(?:\d+\s+)(?:ngày|tuần|tháng|năm|giây)\b|\bcách\s+(?:ngày|tuần|tháng)\b|\d+\s*(?:ngày|tuần|tháng|năm|giây)\s+(?:một|1)\s+lần\b|"
        + _MOI
        + r"\s+(?:năm|quý|giây)\b"
        r"|\b(?:[2-9]|\d{2}|hai|ba|vài|mấy|nhiều)\s+lần\s+(?:mỗi|một|1|trong|/)\s*(?:ngày|tuần|tháng|giờ)|"
        + _MOI
        + r"\s+(?:ngày|tuần|tháng|sáng|tối|giờ)\s+(?:[2-9]|\d{2}|hai|ba|vài|mấy)\s+(?:lần|cữ|buổi)\b"
        r"|\btrước\s+(?:đó\s+)?\d+\s*(?:phút|tiếng|giờ|ngày|tuần)\b|\btrong\s+(?:vòng\s+)?\d+\s*(?:ngày|tuần|tháng)\b|\b(?:đến|tới|cho tới|cho đến)\s+(?:hết|cuối|khi)\b|\b(?:lát|chút|tí|tẹo)\s+nữa\b|\bnửa đêm\b|\b(?:âm lịch|rằm|(?:mùng|mồng)\s+\d+\s+tết|tháng (?:giêng|chạp))\b|\b\d+\s*tháng\s+nữa\b",
    ),
    (
        "khoang",
        r"(?:\btừ\s+)?(?<![\w.,/:])(?<!thứ )(?:"
        + _GIO
        + r"(?:\s*rưỡi)?(?:\s*"
        + _B
        + r")?(?:\s+(?:hôm\s+|ngày\s+)?(?:mai|nay|mốt))?\s*(?:đến|tới|-|–|~)\s*(?:lúc\s+)?(?:\d{1,2}(?:\s*(?:giờ|h|g)(?:\s?\d{2})?|:\d{2})?(?:\s*rưỡi)?(?:\s*"
        + _B
        + r")?|"
        + _B
        + r"|khuya)|\d{1,2}(?:\s*"
        + _B
        + r")?\s*(?:đến|tới|-|–|~)\s*"
        + _GIO
        + r"(?:\s*rưỡi)?(?:\s*"
        + _B
        + r")?)(?!\w)",
    ),
    (
        "nua",
        r"(?<![\w.,/])(?:sau\s+)?(\d{1,3}|nửa)\s*(phút|tiếng|giờ|ngày|tuần)(?:\s+đồng hồ)?(?:\s+(rưỡi)|\s+(\d{1,2})\s*phút)?\s+nữa\b|(?<![\w.,/])sau\s+(\d{1,3}|nửa)\s*(phút|tiếng)(?:\s+(rưỡi))?\b",
    ),
    (
        "moi",
        r"\b(?:cứ\s+mỗi|cứ|mỗi)\s+(\d{1,4}|nửa)?\s*(phút|tiếng|giờ)\b(?!\s*(?:"
        + _B
        + r"|\d|rưỡi\s+"
        + _B
        + r"))(?:\s+(rưỡi))?(?:\s+(?:một|1)\s+lần\b)?|(?<![\w.,/])(\d{1,4}|nửa)\s*(phút|tiếng|giờ)\s+(?:một|1)\s+lần\b",
    ),
    ("ngay_thang", r"\b(?:mỗi\s+)?(?:ngày|mùng|mồng)\s+(\d{1,2})(?=\s+(?:của\s+)?(?:hằng|hàng|mỗi|mọi)\s+tháng\b)"),
    (
        "lap",
        r"\b"
        + _MOI
        + r"(?=\s+(?:lúc\s+)?(?:thứ\b|t[2-7]\b|chủ nhật|cn\b|cuối tuần|"
        + _GIO
        + r"\s*"
        + _B
        + r"))|\bcứ(?=\s+(?:lúc\s+)?(?:thứ\b|chủ nhật|"
        + _B
        + r"\b|"
        + _GIO
        + r"\s*"
        + _B
        + r"))|\b"
        + _MOI
        + r"\s+(ngày|buổi|tuần|tháng(?!\s*(?:này|trước|sau|\d{1,2}(?!\d|\s*(?:giờ|h|g|:))))|(?="
        + _B
        + r"\b))(?!\s*(?:mai|kia|qua|này|trước|sau)\b)(?:\s+(?:một|1)\s+lần\b)?|\b(?:ngày|tuần|tháng)?\s*nào cũng\b",
    ),
    (
        "gio",
        r"(?<![\w.,/:])(\d{1,2})(?:\s?(?:giờ|h|g)(?:\s?(\d{2})(?!\d)"
        + _KHONG_PHUT
        + r"(?:\s?(?:phút|p)\b)?|\s?(\d)\s?phút\b)?|:(\d{2})(?::\d{2})?(?!\d))(?:\s*(rưỡi)\b|\s*kém\s*(\d{1,2})(?:\s*phút\b)?)?\s*("
        + _B
        + r"|am|pm)?(?!\w)",
    ),
    ("gio_tron", r"(?<![\w.,/:])(\d{1,2})\s+(?:(rưỡi)|kém\s+(\d{1,2})(?:\s*phút)?)(?:\s+(" + _B + r"))?(?!\w)"),
    (
        "ngay_so",
        r"(?<![\d/.,-])(?!24/7)(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?(?![\d/])|\b(?:ngày|mùng|mồng)\s+(\d{1,2})\s+tháng\s+(\d{1,2})(?:\s+năm\s+(\d{4}))?\b",
    ),
    ("ngay_thang", r"\b(?:ngày|mùng|mồng)\s+(\d{1,2})\b(?!\s*(?:/|%|km|người|khách|đơn|câu|bài|lần|cái|ly|món))"),
    ("trong_thang", r"\b(đầu|giữa|cuối)\s+tháng\b"),
    ("tuan_nao", r"\b(tuần|tháng)\s+(này|sau|tới)\b"),
    (
        "thu",
        r"(?<!lần )(?<!bản )(?<!người )(?<!cái )(?<!phần )\b(?:các\s+)?(?:thứ\s+|t(?=[2-7]\b))("
        + _THU
        + r")\s*(?:tới|đến|-)\s*(?:thứ\s+|t(?=[2-7]\b))?("
        + _THU
        + r"|chủ nhật|cn\b)"
        r"|(?<!lần )(?<!bản )(?<!người )(?<!cái )(?<!phần )\b(?:các\s+)?((?:thứ\s+|t(?=[2-7]\b))"
        + _THU
        + r"(?:\s*(?:,|và|với|hay|hoặc|/|-|\s)\s*(?:thứ\s+|t(?=[2-7]\b))?"
        + _THU
        + r")*(?:\s*(?:,|và|hay|hoặc)\s*(?:chủ nhật|cn)\b)?)|\b(chủ nhật|cn)\b",
    ),
    ("ngay_thuong", r"\b(?:các\s+)?ngày\s+(?:thường|làm việc|trong tuần)\b|\btrong tuần\b"),
    ("cuoi_tuan", r"\bcuối tuần\b"),
    ("qua", r"\bhôm\s+(?:qua|kia|trước|nọ)\b|\b(?:tuần|tháng|năm)\s+(?:trước|qua|ngoái|rồi)\b|\bvừa (?:rồi|qua)\b|\blúc nãy\b"),
    ("ngay", r"\b(?:ngày\s+)?(kia|mốt)\b|\b(?:ngày\s+)?(mai)\b|\b(?:hôm\s+)?(nay)\b"),
    ("buoi", r"\b(?:buổi\s+)?(" + _B + r")\b"),
]
_NOI = r"^[\s,]*(?:(?:vào|lúc|hồi|đúng|khoảng|tầm|của|và|trừ|ngoại trừ|các|cứ|ngày|bắt đầu|từ|này)\b[\s,]*)*$"
_MO_DAU = (
    r"^(?:[\s,]|(?:zero|này|ơi|ê|nhờ|hãy|giúp|giùm|hộ|nhớ|làm ơn|dạ|ok|bắt đầu|từ|kể từ|vào|lúc|hồi|cứ|đúng|khoảng|tầm|đến|tới|khi nào|các|ngày|đặt lịch(?!\s+(?:họp|hẹn|khám|gặp|với|cho))|lên lịch(?!\s+(?:họp|hẹn|khám|gặp|với|cho))|hẹn giờ|"
    + _TOI
    + r"\s+(?:muốn|cần|nhờ))\b|(?:cho|giúp|nhờ)\s+"
    + _TOI
    + r"\b)*"
)
_NHAC = r"\b(?:nhắc|gọi|đánh thức|kêu|báo)\s+(?:cho\s+|giúp\s+|nhở\s+)?" + _TOI + r"\b|\bbáo thức\b|^nhắc\b"
# Việc Zero làm được khi tới giờ
_VIEC = r"(?:nhắc|báo|gửi|nhắn|gọi|soạn|viết|lập|tạo|làm(?!\s+(?:việc|\d))|tóm tắt|tổng hợp|tổng kết|thống kê|kiểm|soát|rà|xem|đọc|gom|lấy|tải|sao lưu|cập nhật|dọn|đăng|quét|theo dõi|so sánh|tính|đếm|chạy|in|xuất|chốt|dịch|tìm|tra|phân tích|chuẩn bị|ghi|lưu|đối chiếu|trả lời|chúc|kể|vẽ|liệt kê|điểm|lọc|nhập|gợi ý|đề xuất|đánh thức|kêu|hỏi|thông báo|quay)\b"
# Trong số đó, việc mà "... lúc 5 giờ chiều" gần như chắc là giờ làm chứ không phải giờ của điều đang nói tới
_LAM_LUC = r"^(?:gửi|nhắn|báo|đăng|kiểm|soát|rà|gom|tổng hợp|tổng kết|lập|làm|chạy|tải|sao lưu|cập nhật|dọn|quét|in|xuất|chốt|gọi|lưu)\b"
_LAM_DEU = r"^(?:gửi|nhắn|báo|đăng|kiểm|soát|rà|gom|tổng hợp|tổng kết|lập|làm|chạy|tải|sao lưu|cập nhật|dọn|quét|in|xuất|chốt|gọi|lưu|xem|đọc|tóm tắt|lấy|theo dõi|đối chiếu|nhập|lọc|trả lời)\b"
# Việc ra chữ hay ra số: giờ nằm sau đó thường là nội dung
_VIET = r"^(?:viết|soạn|dịch|tính|giải|kể|vẽ|sửa|thiết kế|nghĩ|đặt tên|đặt|mua|tìm|tra|so sánh|gợi ý|giải thích|phân tích|thống kê|tóm tắt|sáng tác|làm thơ|làm bài|tạo|chúc|noi)\b"
_NOI_DUNG = r"\b(?:về|rằng|tả|giới thiệu|lời chào|nội quy|thói quen|mở cửa|đóng cửa|khai trương|nghỉ|tan tầm|kế hoạch|lịch|thời khoá biểu|thời khóa biểu|thời gian biểu|thực đơn|lộ trình|cuộc họp|buổi|biểu đồ|thuê|biển|bảng hiệu)\b"
_LIEN_TRUOC = r"\b(?:về|cho|của|rằng|là|mở|mở cửa|đóng cửa|hoạt động|làm việc|bắt đầu|kết thúc|khai trương|khai mạc|diễn ra|tan tầm|tan làm|tan ca|khởi hành|cất cánh|hạ cánh|bay|họp|hẹn|gặp|đến|tới|nghỉ|kéo dài|mất|học|ngủ|thức|dậy|sinh|đón|đi|đi làm|chiếu|phát sóng|khung|quãng|khách|tiệm|quán|chờ|đợi|tiệc|cưới|trước|sau|quá|hơn|gần|ngoài|đến hẹn|xe|tàu|có|còn|xong)(?:\s+(?:vào|lúc|hồi|đúng|khoảng|tầm|sớm|muộn))*\s*$"
_LA_VIEC_CO_GIO = r"\b(?:cuộc|buổi|lịch|chuyến|ca|vé|suất|phiên|tiệc|đám)\b(?:\s+\w+){0,3}\s*$|\b(?:về|cho|của|rằng)\s*$"
_HAN = r"\b(?:trước|sau|quá|hơn|gần|ngoài|xong)\s*$"
_SAU_LA_KE = (
    r"^(?:là|có|bán|mở cửa|đóng cửa|khai trương|trời|không|được|đã|đang|sẽ|vẫn|còn|hết|của|ở|bằng|cộng|trừ|hơn|kém|hay|hoặc|mà|tới|đến|khách|tiệm|quán|shop|nhà|cửa hàng|tan|đông|vắng|thường|nghỉ|người|km|"
    + _TOI
    + r"(?!\s+(?:muốn|cần|nhờ))|\w+\s+(?:được\s+)?\d+\s*(?:k|đ|km|ly|lít|cái|kg|ký|bao|đơn|khách|tiếng|giờ|nghìn|ngàn|triệu)\b)"
)
_HOI = r"\?\s*$|\b(?:mấy|mấy giờ|bao nhiêu|bao lâu|thế nào|ra sao|thì sao|gì|đâu|không|chưa|bao giờ|khi nào)\s*[?.!]*\s*$|\bcó\b.*\bkhông\b"
_BAI_TOAN = r"\bthì\b.*\b(?:mấy|bao nhiêu|bao lâu)\b|\bhỏi\b.*\b(?:mấy|bao nhiêu|bao lâu)\b|\b(?:bằng|là)\s+(?:mấy|bao nhiêu)\b|\btính (?:nhẩm|giúp|xem)?\s*(?:quãng|vận tốc)|\bkm/h|\bkm/giờ"
_THOI = r"^(?:đừng|không cần|thôi|huỷ|hủy|bỏ|xoá|xóa|dừng|ngừng|đổi|dời|hoãn|sửa)\b"
_SO = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "lăm": 5, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10, "mốt": 1}


@lru_cache(None)
def _re(mau: str, khong_dau: bool) -> re.Pattern:  # người gõ không dấu thì mẫu cũng bỏ dấu
    return re.compile(bo_dau(mau) if khong_dau else mau, re.I)


def doc(cau: str, nay: datetime) -> dict | None:
    """{"lich", "chu", "kieu", "loi_giao"}, hay None khi câu không hẹn giờ rõ ràng. kieu: "nhac" khi câu nhờ nhắc, khi đó loi_giao là phần cần nhắc."""
    c = _Cau(cau)
    l = c.lich(nay)
    if not l:
        return None
    try:
        l = lich.chuan(l, nay)
    except Loi:
        return None
    nhac = re.search(
        bo_dau(r"\bnhắc\s+(?:cho\s+)?") + r"(?:toi|minh|em|anh|chi|to)\s+(.+)$"
        if c.khong_dau
        else r"\bnhắc\s+(?:cho\s+)?(?:tôi|mình|em|anh|chị|tớ)\s+(.+)$",
        " ".join(cau.split()),
        re.I,
    )
    # "15 phút nữa nhắc tôi gọi lại cho kho": tới lúc nhắc thì chỉ còn "Gọi lại cho kho". Giờ nằm trong phần đó thì giữ nguyên câu
    con = nhac[1] if nhac and not co_gio(nhac[1]) else ""
    return {"lich": l, "chu": lich.bang_loi(l), "kieu": "nhac" if nhac else "lam", "loi_giao": con[:1].upper() + con[1:]}


def co_gio(cau: str) -> bool:
    """Câu có nhắc tới giờ hay chuyện lặp lại, dù có thể không phải lời hẹn."""
    return any(ten in ("kho", "khoang", "nua", "moi", "gio", "gio_tron", "lap") for cum in _Cau(cau).cum for ten, _ in cum)


def _so(chu: str) -> int:
    tu = chu.split()
    if "mươi" in tu:
        i = tu.index("mươi")
        return _SO[tu[i - 1]] * 10 + (_SO[tu[i + 1]] if i + 1 < len(tu) else 0)
    return sum(_SO[t] for t in tu)


class _Cau:
    def __init__(self, cau: str):
        t = " ".join(unicodedata.normalize("NFC", cau).split())
        self.khong_dau = t.lower() == bo_dau(t)
        t = re.sub(r'"[^"]*"|“[^”]*”', lambda m: "¤" * len(m[0]), t)  # chữ trong ngoặc kép là chữ được dẫn lại
        if not self.khong_dau:
            don = "một|hai|ba|bốn|tư|năm|lăm|sáu|bảy|tám|chín|mốt"
            chuc = rf"(?:(?:{don})\s+mươi(?:\s+(?:{don}))?|mười(?:\s+(?:{don}))?)"
            t = re.sub(
                rf"(?<!thứ )\b(?:{chuc}|{don})(?=\s+(?:giờ|phút|tiếng|ngày|tuần|tháng|rưỡi|kém)\b)|(?<=giờ ){chuc}\b|(?<=kém ){chuc}\b|(?<=kém )năm\b",
                lambda m: str(_so(m[0].lower())),
                t,
                flags=re.I,
            )
        else:
            t = re.sub(r"\b(nhac|bao|cho|goi|giup|gui|de)( cho)? toi\b(?! (?:nay|mai|\d))", lambda m: m[0][:-3] + "minh", t)
        # "Mai" viết hoa giữa câu, hay đứng sau chữ gọi người, thì là tên
        self.t = re.sub(
            r"(?<=\w )Mai\b|(?i:\b(chị|cô|bạn|em|anh|chú|bác|hoa|cây|cành|bé|tên)\s+mai\b)", lambda m: m[0][:-3] + "¤¤¤", t
        ).lower()
        dau = re.match(r"[^:]*:(?!\d)", self.t)
        if dau and self.tim(rf"^(?:{_VIET[1:]}|{_LAM_DEU[1:]})", self.bo_mo_dau(dau[0])):
            self.t = dau[0]  # sau dấu hai chấm là bài, là đề
        self.cum = self._cum()

    def tim(self, mau: str, chu: str | None = None) -> re.Match | None:
        return _re(mau, self.khong_dau).search(self.t if chu is None else chu)

    def bo_mo_dau(self, chu: str) -> str:
        return chu[self.tim(_MO_DAU, chu).end() :].strip(" ,")

    def _cum(self) -> list[list]:
        che, mau = self.t, []
        for ten, m_ in _MAU:
            for m in _re(m_, self.khong_dau).finditer(che):
                mau.append((ten, m))
            for _, m in mau:
                che = che[: m.start()] + "\0" * (m.end() - m.start()) + che[m.end() :]
        cum = []
        for x in sorted(mau, key=lambda x: x[1].start()):
            if cum and self.tim(_NOI, self.t[cum[-1][-1][1].end() : x[1].start()]):
                cum[-1].append(x)
            else:
                cum.append([x])
        return cum

    # ---------- cụm nào là lời hẹn ----------
    def _quanh(self, cum: list) -> tuple[str, str, str]:
        """Trọn phần trước, vế chứa cụm tính tới cụm, và phần sau."""
        truoc, sau = self.t[: cum[0][1].start()], self.t[cum[-1][1].end() :]
        cat = [m.end() for m in _re(r"[.;!?,]|\b(?:rồi|sau đó|xong thì)\b", self.khong_dau).finditer(truoc)]
        ve = truoc[cat[-1] :] if cat else truoc
        return truoc, ve, re.sub(bo_dau(r"^[\s,.]*(?:thì\b)?\s*") if self.khong_dau else r"^[\s,.]*(?:thì\b)?\s*", "", sau)

    def _la_hen(self, cum: list, dau_cau: bool) -> bool:
        loai = {ten for ten, _ in cum}
        ro = bool(loai & {"gio", "gio_tron", "nua", "moi"}) and self._gio_ro(cum)
        lap = "lap" in loai or "moi" in loai or len(_cac_thu(cum)) > 1 or bool(re.search(r"\bcác\b", self.t) and "thu" in loai)
        if (
            loai <= {"buoi", "ngay", "qua"}
            and "ngay" not in loai
            or "qua" in loai
            or not (ro or lap or loai & {"ngay", "ngay_so", "thu", "ngay_thang", "nua"})
        ):
            return False
        truoc, ve, sau = self._quanh(cum)
        cau_dau, ve = self.bo_mo_dau(truoc), self.bo_mo_dau(ve)
        if self.tim(_THOI, cau_dau) or self.tim(_BAI_TOAN):
            return False
        viet = bool(self.tim(_VIET, cau_dau))
        zero_lam = self.tim(r"^" + _VIEC, self.bo_mo_dau(sau))
        if not cau_dau and dau_cau:  # giờ đứng đầu câu như một mốc
            if self.tim(_HAN, truoc) or not sau.strip(" .!¤"):
                return False
            if self.tim(_NHAC, self.bo_mo_dau(sau)):
                return True
            if self.tim(_SAU_LA_KE, sau) and not zero_lam:
                return False
            return bool(zero_lam) or ro and "moi" not in loai and not self.tim(_HOI)
        nhac = not viet and self.tim(_NHAC, cau_dau)
        if nhac:
            if self.tim(_LA_VIEC_CO_GIO, truoc) or self.tim(_HAN, truoc):
                return False
            return ro or lap or bool(self.tim(_NHAC + r"\s*(?:vào\s*)?$", truoc))
        if self.tim(_LIEN_TRUOC, truoc) or self.tim(_HOI):
            return False
        if not ve:  # cả vế là lời hẹn: "Viết câu thơ, 7 giờ tối mỗi ngày"
            return ro and (bool(self.tim(r"^(?:nhắc|báo|gửi|nhắn|gọi|đăng)\b", sau)) if sau else (lap or bool(self.tim(_LAM_LUC, cau_dau))))
        if sau and not self.tim(
            r"^(?:[.!,;]|(?:rồi|và|để|giúp|nhé|nha|nhá|với|giùm|hộ|đi|ạ)\b|cho\s+" + _TOI + r"\b)", self.t[cum[-1][1].end() :].strip()
        ):
            return False
        dong_tu = ve if self.tim(r"^" + _VIEC, ve) else cau_dau
        co_luc = bool(self.tim(r"\b(?:vào|lúc|đúng)\s*$", truoc)) or any(
            self.tim(r"\b(?:vào|lúc|đúng)\s*$", self.t[: m.start()]) for ten, m in cum if ten in ("gio", "gio_tron")
        )
        if self.tim(_NOI_DUNG, ve if dong_tu is ve else cau_dau):
            return False
        if self.tim(_VIET, dong_tu):
            return lap and ro and ("moi" in loai or co_luc or any(ten == "gio" and m[7] for ten, m in cum))
        if lap:
            return bool(self.tim(_LAM_DEU, dong_tu))
        return ro and (co_luc or "nua" in loai) and bool(self.tim(_LAM_LUC, dong_tu))

    def _gio_ro(self, cum: list) -> bool:
        """ "họp 2 giờ" là hai tiếng đồng hồ, chưa phải một lúc trong ngày."""
        return any(
            ten in ("nua", "moi")
            or ten == "gio_tron"
            and (m[4] or self._co_luc(m) or any(t == "buoi" for t, _ in cum) or self.tim(_NHAC))
            or ten == "gio"
            and (
                m[7]
                or ":" in m[0]
                or re.search(r"\d\s?[hg]\s?\d", m[0])
                or m[2]
                or m[3]
                or m[5]
                or m[6]
                or len(cum) > 1
                or self._co_luc(m)
                or not self.bo_mo_dau(self.t[: m.start()])
                or self.tim(_NHAC + r"\s*$", self.t[: m.start()])
                or self.tim(_NHAC, self.t[m.end() :])
                or re.search(r"\dh$", m[0])
            )
            for ten, m in cum
        )

    def _co_luc(self, m: re.Match) -> bool:
        return bool(self.tim(r"\b(?:vào|lúc|đúng|hồi|khoảng|tầm)\s*$", self.t[: m.start()]))

    # ---------- ghép thành lịch ----------
    def lich(self, nay: datetime) -> dict | None:
        chinh = next((c for i, c in enumerate(self.cum) if self._la_hen(c, i == 0)), None)
        if not chinh or any(ten == "kho" for c in self.cum for ten, _ in c):
            return None
        mau, nhac = list(chinh), self.tim(_NHAC)
        for c in self.cum:
            if c is chinh:
                continue
            loai, (truoc, _, _) = {ten for ten, _ in c}, self._quanh(c)
            co = {ten for ten, _ in mau}
            da_gio = bool(co & {"gio", "gio_tron", "moi"}) or any(ten == "nua" and _don(m) not in ("ngay", "tuan") for ten, m in mau)
            if "qua" in loai or loai <= {"buoi"} or self.tim(_HAN, truoc) and da_gio:
                continue
            la_gio = loai & {"gio", "gio_tron", "khoang"} and (self._gio_ro(c) or "khoang" in loai or not da_gio)
            if la_gio:
                noi_dung = (
                    self.tim(_LA_VIEC_CO_GIO, truoc) or (da_gio or not nhac) and self.tim(_LIEN_TRUOC, truoc) and not self.tim(_HAN, truoc)
                )
                if noi_dung and (da_gio or not nhac):
                    continue
                if (
                    da_gio
                    or noi_dung
                    or "khoang" in loai
                    or self.tim(_HAN, truoc)
                    or not (self._co_luc(c[0][1]) or not self.t[c[-1][1].end() :].strip(" .!"))
                ):
                    return None
                mau += c
            elif "nua" in loai and self.tim(r"\bnữa$", self.t[: c[-1][1].end()]):
                return None  # hai lời hẹn trong một câu
            elif loai & {"gio", "gio_tron", "nua", "moi"}:
                continue  # "2 giờ" trơ là khoảng thời gian; "sau 10 phút" trong lời giao là nội dung
            elif loai <= {"ngay", "buoi"} and all(ten == "buoi" or m[3] for ten, m in c) or self.tim(_LIEN_TRUOC, truoc):
                continue
            elif co & {"lap", "ngay", "ngay_so", "ngay_thang", "nua", "moi"} or _cac_thu(mau):
                if "lap" in loai or len(_cac_thu(c)) > 1:
                    return None
            elif ("lap" in loai or len(_cac_thu(c)) > 1) and not self.tim(_NOI_DUNG, truoc) and not self.t[c[-1][1].end() :].strip(" .!"):
                mau += c
            else:
                return None
        return self._ghep(sorted(mau, key=lambda x: x[1].start()), nay)

    def _ghep(self, mau: list, nay: datetime) -> dict | None:
        cua = lambda *ten: [m for t, m in mau if t in ten]  # noqa: E731
        if cua("khoang", "qua"):
            return None
        lap, nua, moi = cua("lap"), cua("nua"), cua("moi")
        gio = {_doc_gio(t, m) for t, m in mau if t in ("gio", "gio_tron")}
        buoi = {b for _, b in gio if b} | {bo_dau(m[1]) for m in cua("buoi")}
        if len(gio) > 1 or len(buoi) > 1 or None in {p for p, _ in gio}:
            return None
        buoi = next(iter(buoi), "")
        phut, tho = (_phut_ngay(next(iter(gio))[0], buoi), next(iter(gio))[0]) if gio else (BUOI.get(buoi, 8 * 60), None)
        if phut is None:
            return None
        if moi:
            return {"kieu": "moi", "phut": _dem(moi[0])} if len(mau) == 1 else None
        if nua:
            don, so = _don(nua[0]), _dem(nua[0])
            if lap or len(nua) > 1 or cua("ngay", "ngay_so", "thu", "ngay_thang"):
                return None
            if don not in ("ngay", "tuan"):
                return {"kieu": "mot_lan", "sau_phut": so} if not gio and not cua("buoi") else None
            return _luc(nay + timedelta(days=so), phut)
        thu, tuan_nao = _cac_thu(mau), cua("tuan_nao")
        ngay_so, ngay_thang = cua("ngay_so"), cua("ngay_thang")
        if any(bo_dau(m[1] or "") == "thang" for m in lap):
            trong = cua("trong_thang")
            if thu or ngay_so or tuan_nao or cua("ngay") or len(ngay_thang) + len(trong) > 1:
                return None
            return {
                "kieu": "thang",
                "ngay": int(ngay_thang[0][1]) if ngay_thang else {"dau": 1, "giua": 15, "cuoi": 31}[bo_dau(trong[0][1])] if trong else 1,
                "gio": _hhmm(phut),
            }
        thu_ = cua("thu")
        if any(re.search(bo_dau(r"\b(?:hay|hoặc)\b"), bo_dau(m[0])) for m in thu_):
            return None
        if lap or len(thu) > 1:
            if (
                ngay_so
                or ngay_thang
                or tuan_nao
                or cua("trong_thang")
                or cua("ngay")
                and not self.tim(r"\btừ\s+(?:ngày\s+|sáng\s+|chiều\s+|tối\s+|hôm\s+)?(?:mai|nay)\b")
                or self.tim(r"^\s*này\b", self.t[mau[-1][1].end() :])
            ):
                return None
            if self.tim(r"\b(?:trừ|không kể)\b", self.t[mau[0][1].end() :]):
                if not thu or not self.tim(
                    r"\b(?:trừ|không kể)\s+(?:các\s+)?(?:ngày\s+)?$",
                    self.t[: (thu_ or cua("cuoi_tuan"))[0].start()] if thu_ or cua("cuoi_tuan") else "",
                ):
                    return None
                thu = [i for i in range(7) if i not in thu]
            if not thu and any(bo_dau(m[1] or "") == "tuan" or re.match(bo_dau(r"\s*tuần"), bo_dau(m[0])) for m in lap):
                thu = [0]
            return {"kieu": "tuan", "thu": thu, "gio": _hhmm(phut)} if thu and len(thu) < 7 else {"kieu": "ngay", "gio": _hhmm(phut)}

        # Một lần
        if len(ngay_so) + len(ngay_thang) > 1 or cua("trong_thang", "cuoi_tuan", "ngay_thuong"):
            return None
        sau = any(bo_dau(m[2]) != "nay" for m in tuan_nao)
        ngay = cua("ngay")
        if buoi in ("dem", "toi") and phut < 6 * 60 and (thu or ngay_so or ngay_thang or any(m[1] or m[2] for m in ngay)):
            return None  # "12 giờ đêm mai" là rạng sáng ngày nào thì mỗi người hiểu một kiểu
        try:
            if ngay_so:
                d, th, nam = (
                    (ngay_so[0][1], ngay_so[0][2], ngay_so[0][3]) if ngay_so[0][1] else (ngay_so[0][4], ngay_so[0][5], ngay_so[0][6])
                )
                luc = _luc_that(datetime(int(nam or nay.year), int(th), int(d)), phut)
                if not nam and luc <= nay:
                    luc = luc.replace(year=nay.year + 1)
            elif ngay_thang:
                d = int(ngay_thang[0][1])
                dau = nay.replace(day=1)
                sang_thang = (dau + timedelta(days=32)).replace(day=1)
                luc = _luc_that((sang_thang if sau else dau).replace(day=d), phut)
                if luc <= nay and not tuan_nao:
                    luc = _luc_that(sang_thang.replace(day=d), phut)
            elif tuan_nao and not thu:
                return None
            elif thu:
                cach = (thu[0] - nay.weekday()) % 7
                luc = _luc_that(nay + timedelta(days=cach + (7 if sau and cach + nay.weekday() < 7 else 0)), phut)
                if luc <= nay:
                    luc += timedelta(days=7)
            elif ngay:
                luc = _luc_that(nay + timedelta(days=2 if ngay[0][1] else 1 if ngay[0][2] else 0), phut)
                if luc <= nay and ngay[0][3]:
                    if buoi == "dem" and phut < 6 * 60:
                        luc += timedelta(days=1)  # "1 giờ đêm nay"
                    elif not buoi and tho is not None and tho < 720:
                        luc += timedelta(hours=12)  # "7 giờ hôm nay" nói lúc 11 giờ trưa là 7 giờ tối
            else:
                luc = _luc_that(nay, phut)
                if luc <= nay:  # giờ đó hôm nay qua rồi thì là ngày mai
                    luc += timedelta(days=1)
        except ValueError:  # 31/2
            return None
        return {"kieu": "mot_lan", "luc": luc.isoformat(timespec="minutes")} if luc > nay else None


def _nhom(m: re.Match) -> list[str]:
    return [x for x in m.groups() if x]


def _don(m: re.Match) -> str:
    return next(bo_dau(x) for x in _nhom(m) if bo_dau(x) in ("phut", "tieng", "gio", "ngay", "tuan"))


def _dem(m: re.Match) -> int:
    """Số phút, hay số ngày khi đơn vị là ngày, tuần."""
    don, nhom = _don(m), [bo_dau(x) for x in _nhom(m)]
    cac = [int(x) for x in nhom if x.isdigit()]
    if don in ("ngay", "tuan"):
        return (cac[0] if cac else 0) * (7 if don == "tuan" else 1)
    if don == "phut":
        return cac[0] if cac else 1
    so = 30 if "nua" in nhom else (cac[0] if nhom[0].isdigit() else 1) * 60 + (cac[1] if len(cac) > 1 else 0)
    return so + (30 if "ruoi" in nhom else 0)


def _doc_gio(ten: str, m: re.Match) -> tuple[int | None, str]:
    """Phút kể từ 0 giờ đúng như số viết trong câu, và buổi đi liền. None là số giờ không có thật."""
    so = int(m[1])
    if ten == "gio_tron":
        le, kem, buoi = 30 if m[2] else 0, int(m[3] or 0), m[4]
    else:
        le, kem, buoi = 30 if m[5] else int(m[2] or m[3] or m[4] or 0), int(m[6] or 0), m[7]
    if so > 23 or le > 59 or kem > 59 or so == 0 and kem:
        return None, ""
    buoi = bo_dau(buoi or "")
    if buoi in ("am", "pm"):
        return (so % 12 + (12 if buoi == "pm" else 0)) * 60 + le - kem if so <= 12 else None, ""
    return so * 60 + le - kem, buoi


def _phut_ngay(phut: int, buoi: str) -> int | None:
    if phut >= 13 * 60 or phut < 60 and buoi in ("", "dem", "sang"):  # viết kiểu 24 giờ
        return phut
    muoi_hai = phut >= 12 * 60
    if not buoi:
        return phut if phut >= 5 * 60 + 30 else phut + 720  # "3 giờ" trơ thì thường là 3 giờ chiều
    if buoi == "sang":
        return None if muoi_hai else phut
    if buoi == "trua":
        return phut if phut >= 9 * 60 + 30 else phut + 720 if phut < 3 * 60 else None
    if buoi == "chieu":
        return phut if muoi_hai else phut + 720 if phut < 8 * 60 else None
    if muoi_hai:
        return phut - 720
    if buoi == "toi":
        return phut + 720 if phut >= 4 * 60 + 30 else None
    return phut if phut < 6 * 60 else phut + 720


def _cac_thu(mau: list) -> list[int]:
    so = lambda chu: 6 if bo_dau(chu).strip() in ("chu nhat", "cn") else _SO_THU[bo_dau(chu).strip()]  # noqa: E731
    ra = set()  # "cuối tuần" trơ là một lần nào đó, có "mỗi" mới là mọi thứ Bảy, Chủ nhật
    for ten, m in mau:
        if ten == "cuoi_tuan":
            ra |= {5, 6} if any(t == "lap" for t, _ in mau) else set()
        elif ten == "ngay_thuong":
            ra |= {0, 1, 2, 3, 4}
        elif ten == "thu" and m[1]:
            ra |= set(range(so(m[1]), so(m[2]) + 1))
        elif ten == "thu":
            ra |= {so(x) for x in re.findall(r"chu nhat|\bcn\b|\b(?:hai|ba|tu|nam|sau|bay)\b|[2-7]", bo_dau(m[0]).replace("thu ", ""))}
    return sorted(ra)


def _hhmm(phut: int) -> str:
    return f"{phut // 60:02}:{phut % 60:02}"


def _luc_that(ngay: datetime, phut: int) -> datetime:
    return ngay.replace(hour=phut // 60, minute=phut % 60, second=0, microsecond=0, tzinfo=None)


def _luc(ngay: datetime, phut: int) -> dict:
    return {"kieu": "mot_lan", "luc": _luc_that(ngay, phut).isoformat(timespec="minutes")}
