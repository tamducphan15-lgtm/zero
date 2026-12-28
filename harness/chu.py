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
NOI_DUNG = {"body", "subject", "message", "content", "text", "title", "description", "html", "note"}


def chu_trong(x):
    return "\n".join(map(chu_trong, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else str(x)


def dia_chi(x):
    return set(DIA_CHI.findall(chu_trong(x).lower()))


def nguoi_nhan(vao):
    return dia_chi({k: v for k, v in vao.items() if k.lower() not in NOI_DUNG})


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


def trong_nha(chu: str) -> set[str]:
    return set().union(*(dia_chi(d) for d in chu.splitlines() if d.lstrip("- *").lower().startswith("người trong nhà")))


def noi_long(cu: str, moi: str, goc: bool) -> list[str]:
    """Đổi quy định từ `cu` sang `moi` có nới điều đang giữ chặt không. Trống là không. `goc`: đây là quy định chung, nơi duy nhất ghi người trong nhà."""
    con = [k[1:] for k in cac_khoa(moi)]
    ra = [f"Gỡ hoặc đổi quy định đang giữ chặt: {d}" for d in dict.fromkeys([*(k[0] for k in cac_khoa(cu) if k[1:] not in con), *(d for d in tuyet_doi(cu) if d not in tuyet_doi(moi))])]
    if goc and (them := trong_nha(moi) - trong_nha(cu)):
        ra.append("Thư cho các địa chỉ này từ nay gửi luôn, không hỏi bạn: " + ", ".join(sorted(them)))
    return ra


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
