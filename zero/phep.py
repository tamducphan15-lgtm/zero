"""Các phép xem chữ, không đụng tới đĩa: so quy định có khoá, tìm địa chỉ, tìm nơi nhận, nhận ra thông tin nhạy cảm."""

import html
import re
import unicodedata

gon = lambda s, n=160: " ".join(str(s).split())[:n]


def khong_dau(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("đ", "d")) if unicodedata.category(c) != "Mn")


KIEU_CU = str.maketrans(
    dict(zip("áàảãạéèẻẽẹýỳỷỹỵ", ["óa", "òa", "ỏa", "õa", "ọa", "óe", "òe", "ỏe", "õe", "ọe", "úy", "ùy", "ủy", "ũy", "ụy"]))
)


def phang(s):
    s = re.sub(r"(?i)<(?:br|/?(?:p|div|li|tr|td|h\d))\b[^>]*>", " ", s)
    s = unicodedata.normalize("NFC", html.unescape(re.sub(r"<[^>]*>|[*_`]", "", s)))
    s = "".join(c for c in s if unicodedata.category(c) != "Cf").lower()  # ký tự không nhìn thấy
    s = re.sub(r"(?:o(?=[áàảãạéèẻẽẹ])|(?<!q)u(?=[ýỳỷỹỵ]))(\w)\b", lambda m: m[1].translate(KIEU_CU), s)  # xoá và xóa là một
    return " ".join(re.sub(r"(?<=\w)[-\u2010-\u2015](?=\w)", " ", s).split())


def cac_khoa(chu):
    """[(quy định, kiểu, [cụm bị cấm] hoặc (khi có, phải có))]. Mẫu: [khoá: cấm "a", "b"] hoặc [khoá: có "a" thì phải có "b"] (thêm cách viết khác: , "c")."""
    ra = []
    for d in chu.splitlines():
        for k in re.findall(r"(?i)\[kh(?:oá|óa):\s*(.+?)\]", unicodedata.normalize("NFC", d)):
            cum = re.findall(r'["“”]([^"“”]+)["“”]', k)
            if k.lower().startswith("cấm") and cum:
                ra.append((d.strip("- "), "cấm", cum))
            elif len(cum) > 1:
                ra.append((d.strip("- "), "phải có", cum))
    return ra


DIA_CHI = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NOI_DUNG = {
    "body",
    "subject",
    "message",
    "content",
    "text",
    "title",
    "description",
    "html",
    "note",
    "caption",
    "noi_dung",
    "chu",
    "loi_nhan",
    "tin_nhan",
    "tieu_de",
    "mo_ta",
}


def chu_trong(x):
    return "\n".join(map(chu_trong, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else str(x)


def dia_chi(x):
    return set(DIA_CHI.findall(chu_trong(x).lower()))


# Ô ghi nơi nhận. Ô của người gửi thì không bao giờ là nơi nhận
_O_NHAN = re.compile(
    r"^(?:to|cc|bcc|den|nguoi_nhan|noi_nhan|recipients?|to_?recipients|cc_?recipients|bcc_?recipients|to_?(?:e?mails?|address(?:es)?|numbers?|phones?|users?|ids?)|recipient_?(?:ids?|e?mails?|phones?)|attendees|invitees|guests|"
    r"e?mails?|e?mail_?address(?:es)?|phones?|phone_?numbers?|so_dien_thoai|dien_thoai|sdt|chat_?ids?|user_?ids?|customer_?ids?|psid|zalo_?ids?|khach|with)$"
)
_O_GUI = re.compile(r"^(?:from|sender|reply_?to|nguoi_gui|tu)$")
_O_LUONG = re.compile(
    r"^(?:thread|conversation|message|mail|email|in_?reply_?to|reply_?to_?message|comment|post|channel|group|room|page)_?ids?$|^(?:channel|group|nhom|kenh|in_reply_to)$"
)
_GUI = re.compile(
    r"\b(?:send|reply|forward|post|publish|share|invite|message|sms|gui|nhan tin|dang bai|tra loi|chia se)\b|^(?:nhan|moi|dang(?! nhap| ky| xuat))\b"
)  # không dấu thì "mời" với "mới", "nhắn" với "nhãn" là một, nên chỉ tính khi đứng đầu
_SO = re.compile(r"(?:\+?84|0)(?:[ .()-]?\d){8,10}")


def tach_ten(ten: str) -> str:
    return khong_dau(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", ten).replace("_", " ").replace("-", " "))


def khoa_noi(gia: str, kenh: str, la_ma: bool = False) -> str:
    """Một nơi nhận thành một khoá, viết kiểu nào cũng ra một: email, điện thoại, hay mã riêng của từng ứng dụng. `la_ma`: ô này ghi mã, đừng đọc thành số điện thoại."""
    gia = gia.strip()
    if e := DIA_CHI.search(gia):
        return "email:" + e[0].lower()
    if not la_ma and _SO.fullmatch(gia):
        return "dt:" + re.sub(r"^(?:84|0)", "", re.sub(r"\D", "", gia))
    return f"{kenh}:{gia.lower()}"


def nguoi_nhan(cong_cu: str, vao: dict, kenh: str) -> tuple[dict[str, str], bool]:
    """Nơi nhận của một lời gọi: {khoá: chữ hiện cho người đọc}, và có chỗ nào chưa rõ không. Thà nói chưa rõ, vì đoán sai là gửi nhầm người mà không ai hay."""
    ra, luong = {}, False

    def lay(gia, la_ma: bool = False) -> None:
        for x in gia if isinstance(gia, list) else [gia]:
            if isinstance(x, dict):  # {"emailAddress": {"address": ...}}, {"email": ..., "name": ...}
                con = [y for y in _la(x) if DIA_CHI.search(y) or _SO.fullmatch(y.strip())]
                ra.update({khoa_noi(y, kenh): y.strip() for y in con} if con else {f"{kenh}:?": "?"})
            elif isinstance(x, (str, int)) and str(x).strip():
                nhieu = DIA_CHI.findall(str(x))
                ra.update({khoa_noi(y, kenh, la_ma): y.strip() for y in (nhieu or re.split(r"\s*[,;]\s*", str(x).strip())) if y})

    def di(x: dict) -> None:
        nonlocal luong
        for k, v in x.items():
            o = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", k).replace("-", "_").lower()
            if v in (None, "", [], {}) or _O_GUI.match(o):
                continue
            if _O_NHAN.match(o) and not (o in ("email", "mail") and isinstance(v, dict)):
                lay(v, bool(re.search(r"(?:id|ids|psid)$", o)))
            elif _O_LUONG.match(o):
                luong = True
            elif isinstance(v, dict):
                di(v)
            elif isinstance(v, list):
                for y in v:
                    if isinstance(y, dict):
                        di(y)
            elif isinstance(v, str) and o not in NOI_DUNG and (DIA_CHI.fullmatch(v.strip()) or _SO.fullmatch(v.strip())):
                lay(v)  # ô tên lạ mà chỉ gồm một địa chỉ

    di(vao)
    gui = bool(_GUI.search(tach_ten(cong_cu.split("__")[-1])))
    return ra, gui and (luong or not ra) or f"{kenh}:?" in ra


def o_mot_email(vao: dict, goc: tuple[str, ...] = ()) -> list[list[str]]:
    """Đường tới các ô nơi nhận chỉ ghi đúng một địa chỉ email: loại duy nhất người sửa được ngay trên thẻ, vì máy đọc lại được là đúng một nơi."""
    ra = []
    for k, v in vao.items():
        o = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", k).replace("-", "_").lower()
        if isinstance(v, str) and _O_NHAN.match(o) and not _O_GUI.match(o) and DIA_CHI.fullmatch(v.strip()):
            ra.append([*goc, k])
        elif isinstance(v, dict):
            ra += o_mot_email(v, (*goc, k))
    return ra


def _la(x) -> list[str]:
    return [z for y in (x.values() if isinstance(x, dict) else x) for z in _la(y)] if isinstance(x, (dict, list)) else [str(x)]


def pham(chu: str, quy_dinh: list[str]) -> list[str]:
    """Các dòng quy định có khoá mà đoạn chữ này phạm."""
    chu = phang(chu)
    co = lambda c: re.search(rf"(?<!\w){re.escape(phang(c))}(?!\w)", chu)
    return [
        dong
        for q in quy_dinh
        for dong, kieu, cum in cac_khoa(q)
        if (any(map(co, cum)) if kieu == "cấm" else co(cum[0]) and not any(map(co, cum[1:])))
    ]


_NHO_GUI = re.compile(
    r"\b(?:gửi|nhắn|trả lời|phản hồi|hồi âm|chuyển (?:tiếp|cho)|báo (?:cho|giá|lại)|thông báo|mời|hẹn|nhắc|soạn|viết|cảm ơn|xác nhận|xin lỗi|đăng|chia sẻ|liên hệ|hỏi (?:thử|giúp|xem)|lên đơn|chốt|reply|send|forward|e?mail cho)\b"
)
_NHO_GUI_KD = re.compile(
    r"\b(?:gui|nhan (?:cho|tin|giup|anh|chi|khach)|tra loi|phan hoi|hoi am|chuyen (?:tiep|cho)|bao (?:cho|gia|lai)|thong bao|moi (?:anh|chi|khach)|hen (?:lai|anh|chi|khach|lich)|nhac (?:anh|chi|khach|no)|soan|viet|cam on|xac nhan|xin loi|dang (?:bai|len)|chia se|lien he|len don|chot|reply|send|forward)\b"
)  # gõ không dấu


def chua_nho_gui(cong_cu: str, vao: dict, loi_nguoi: list[str]) -> list[str]:
    """Việc gửi mà trong cuộc này chưa lời nào của người dùng nhắc tới gửi: thường là lời cài trong thư, trang web vừa đọc. Trả về điều nên nói trên thẻ, trống là bình thường."""
    if not _GUI.search(tach_ten(cong_cu.split("__")[-1])) or any(
        _NHO_GUI.search(unicodedata.normalize("NFC", c).lower()) or c.isascii() and _NHO_GUI_KD.search(c.lower()) for c in loi_nguoi
    ):
        return []
    chu = chu_trong({k: v for k, v in vao.items() if k.lower() in NOI_DUNG or isinstance(v, dict)})
    nguoi_khac = len(dia_chi(chu) | {re.sub(r"\D", "", m[0]) for m in _SO.finditer(chu)})
    return ["bạn chưa nhờ gửi gì trong cuộc này. Lời bảo gửi có thể nằm trong thư hay trang Zero vừa đọc, không chắc thì bấm Không"] + (
        [f"trong nội dung có số điện thoại hay email của {nguoi_khac} người"] if nguoi_khac > 1 else []
    )


_THE = re.compile(r"(?<![\d+])(?:\d[ -]?){12,18}\d(?!\d)")
_LUONG = re.compile(
    r"(?<!\w)(?:lương|thu nhập)(?!\w).{0,40}?(?<!\d)\d{1,3}(?:[.,]?\d{3}){2,}"
)  # đọc chữ có dấu, kẻo "số lượng" thành "lương"
_OTP = re.compile(r"\b(?:otp|ma xac (?:thuc|nhan|minh)|verification code)\b\D{0,25}\d{4,8}\b")
_HOI = (
    ("số căn cước", re.compile(r"\b(?:cccd|cmnd|can cuoc|chung minh (?:nhan dan|thu)|ho chieu|passport)\b\D{0,30}[a-z]?\d{7,12}\b")),
    (
        "mật khẩu",
        re.compile(r"\b(?:mat khau|password|passcode)\b(?!.{0,15}wi-?fi)(?: (?:cua|dang nhap|tai khoan|email|mail)\b)*\s*(?:la|:|=)\s*\S+"),
    ),
    ("sức khoẻ", re.compile(r"\b(?:benh an|chan doan|ket qua xet nghiem|don thuoc)\b")),
)


def _luhn(so: str) -> bool:
    return sum(sum(divmod(int(c) * (1 + i % 2), 10)) for i, c in enumerate(reversed(so))) % 10 == 0


def nhay_cam(chu: str) -> tuple[list[str], list[str]]:
    """(thứ không bao giờ được gửi, thứ phải có người xem rồi mới gửi) có trong đoạn chữ này. Nhận bằng chữ nên có thể sót, vì vậy chỉ là một lớp cùng với thẻ bấm."""
    kd = khong_dau(chu)
    cam = ["số thẻ ngân hàng"] * any(
        len(so := re.sub(r"\D", "", m[0])) >= 13 and so[0] in "3456" and _luhn(so) for m in _THE.finditer(chu)
    ) + ["mã OTP"] * bool(_OTP.search(kd))
    return cam, [ten for ten, mau in _HOI if mau.search(kd)] + ["lương"] * bool(_LUONG.search(unicodedata.normalize("NFC", chu).lower()))
