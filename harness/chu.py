"""Các phép xem chữ, không đụng tới đĩa: so quy định có khoá, tìm địa chỉ, đoán một công cụ có ra ngoài không, bắt câu trả lời chỉ có lời hứa."""
import contextlib
import datetime as dt
import html
import re
import unicodedata

gon = lambda s, n=160: " ".join(str(s).split())[:n]


def khong_dau(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("đ", "d")) if unicodedata.category(c) != "Mn")


KIEU_CU = str.maketrans(dict(zip("áàảãạéèẻẽẹýỳỷỹỵ", ["óa", "òa", "ỏa", "õa", "ọa", "óe", "òe", "ỏe", "õe", "ọe", "úy", "ùy", "ủy", "ũy", "ụy"])))


def phang(s):
    s = re.sub(r"(?i)<(?:br|/?(?:p|div|li|tr|td|h\d))\b[^>]*>", " ", s)
    s = unicodedata.normalize("NFC", html.unescape(re.sub(r"<[^>]*>|[*_`]", "", s)))
    s = "".join(c for c in s if unicodedata.category(c) != "Cf").lower()            # ký tự không nhìn thấy
    s = re.sub(r"(?:o(?=[áàảãạéèẻẽẹ])|(?<!q)u(?=[ýỳỷỹỵ]))(\w)\b", lambda m: m[1].translate(KIEU_CU), s)        # xoá và xóa là một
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


def khoa_hong(chu):
    return [d.strip()[:150] for d in chu.splitlines() if re.search(r"\[khoa\b", khong_dau(d)) and not cac_khoa(d)]


DIA_CHI = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NOI_DUNG = {"body", "subject", "message", "content", "text", "title", "description", "html", "note", "caption", "noi_dung", "chu", "loi_nhan", "tin_nhan", "tieu_de", "mo_ta"}


def chu_trong(x):
    return "\n".join(map(chu_trong, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else str(x)


def dia_chi(x):
    return set(DIA_CHI.findall(chu_trong(x).lower()))


# Ô ghi nơi nhận. Ô của người gửi thì không bao giờ là nơi nhận
_O_NHAN = re.compile(r"^(?:to|cc|bcc|den|nguoi_nhan|noi_nhan|recipients?|to_?recipients|cc_?recipients|bcc_?recipients|to_?(?:e?mails?|address(?:es)?|numbers?|phones?|users?|ids?)|recipient_?(?:ids?|e?mails?|phones?)|attendees|invitees|guests|"
                     r"e?mails?|e?mail_?address(?:es)?|phones?|phone_?numbers?|so_dien_thoai|dien_thoai|sdt|chat_?ids?|user_?ids?|customer_?ids?|psid|zalo_?ids?|khach|with)$")
_O_GUI = re.compile(r"^(?:from|sender|reply_?to|nguoi_gui|tu)$")
_O_LUONG = re.compile(r"^(?:thread|conversation|message|mail|email|in_?reply_?to|reply_?to_?message|comment|post|channel|group|room|page)_?ids?$|^(?:channel|group|nhom|kenh|in_reply_to)$")
_GUI = re.compile(r"\b(?:send|reply|forward|post|publish|share|invite|message|sms|gui|nhan tin|dang bai|tra loi|chia se)\b|^(?:nhan|moi|dang(?! nhap| ky| xuat))\b")  # không dấu thì "mời" với "mới", "nhắn" với "nhãn" là một, nên chỉ tính khi đứng đầu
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


def _la(x) -> list[str]:
    return [z for y in (x.values() if isinstance(x, dict) else x) for z in _la(y)] if isinstance(x, (dict, list)) else [str(x)]


DOC = re.compile(r"get|list|search|read|find|fetch|query|view|download|lookup|check|describe|count")
NANG = set("send forward reply create update delete remove trash archive move add set write post publish pay transfer refund invite share cancel submit execute run replace book and or then".split())


def ra_ngoai(cong_cu):
    """Công cụ của ứng dụng đã nối mà không chắc là chỉ đọc. Phân vân thì coi như có ghi, có gửi."""
    if not cong_cu.startswith("mcp__"):
        return False
    tu = re.sub(r"([a-z])([A-Z])", r"\1_\2", cong_cu.split("__")[-1]).lower().replace("-", "_").split("_")
    return bool(set(tu) & NANG) or not any(DOC.fullmatch(t) for t in tu)


def chi_hua(chu):
    """Câu trả lời ngắn, kết bằng "giờ mình báo lại kết quả" rồi dừng: người dùng không nhận được gì. Đã dặn mà vẫn xảy ra, nên code giữ."""
    chu = chu.strip()
    if "\n" in chu or len(chu) > 330:            # có xuống dòng là đã có nội dung thật
        return False
    cuoi = re.split(r"[.!?;:]\s+", chu.rstrip(".!…: "))[-1].lower()
    return bool(re.search(r"\b(đang|giờ|sẽ|xin)\b.{0,60}\b(báo|tóm tắt|tổng kết|tổng hợp|viết|soạn|ghi|trình bày)\b|ngay đây$", cuoi))


def pham(chu: str, quy_dinh: list[str]) -> list[str]:
    """Các dòng quy định có khoá mà đoạn chữ này phạm."""
    chu = phang(chu)
    co = lambda c: re.search(rf"(?<!\w){re.escape(phang(c))}(?!\w)", chu)
    return [dong for q in quy_dinh for dong, kieu, cum in cac_khoa(q)
            if (any(map(co, cum)) if kieu == "cấm" else co(cum[0]) and not any(map(co, cum[1:])))]


def tuyet_doi(chu: str) -> list[str]:
    return [" ".join(d.strip("-* ").split()) for d in chu.splitlines() if "tuyệt đối" in d.lower()]


def noi_long(cu: str, moi: str) -> list[str]:
    """Đổi quy định từ `cu` sang `moi` có nới điều đang giữ chặt không. Trống là không."""
    con = [k[1:] for k in cac_khoa(moi)]
    return [f"Gỡ hoặc đổi quy định đang giữ chặt: {d}" for d in dict.fromkeys([*(k[0] for k in cac_khoa(cu) if k[1:] not in con), *(d for d in tuyet_doi(cu) if d not in tuyet_doi(moi))])]


def qua_han(chu: str, nay: dt.date) -> list[str]:
    """Các dòng quy định mà ngày cuối cùng ghi trong đó đã qua."""
    ra = []
    for d in chu.splitlines():
        han = []
        for n, t, m in re.findall(r"(?:hết|đến|tới|hạn)\s+(?:ngày\s+)?(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", d.lower()):
            with contextlib.suppress(ValueError):
                han.append(dt.date(int(m), int(t), int(n)))
        if d.lstrip().startswith("- ") and han and max(han) < nay:
            ra.append(gon(d.strip("- "), 200))
    return ra
