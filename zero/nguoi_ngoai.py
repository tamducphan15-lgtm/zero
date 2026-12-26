"""Sau khi đọc chữ của người ngoài (thư, tin nhắn, trang web), việc gửi đi mà người dùng chưa nhắc tới thì hiện thẻ (câu 299).

Model không phân biệt chắc được lời của chủ với lời cài trong một lá thư. Nên code nhìn nơi nhận:
- Địa chỉ email, đường dẫn, số điện thoại có trong lời người dùng hay trong một tệp bất kỳ của họ: gửi luôn như trước.
- Nơi nhận chỉ thấy trong chữ của người ngoài, hay không thấy ở đâu: hiện thẻ, một lần bấm là gửi.
- Lời gọi không ghi nơi nhận (đăng bài, trả lời một tin): hiện thẻ, trừ khi câu người dùng vừa nói có bảo gửi, đăng, trả lời.
Không chặn được: lời cài xui gửi sai nội dung tới một nơi người dùng đã nhắc. Việc theo lịch đã được cho tự chạy thì theo câu 301, không hỏi lại."""
import json
import re

from . import ket_noi, kho

_NGUON = re.compile(r"\b(e ?mails?|g ?mail|mails?|hop thu|thu (?:moi|den)|inbox|messages?|messenger|tin nhan|comments?|binh luan|reviews?|chat|threads?|conversations?)\b")
_EMAIL, _URL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", r"https?://[^\s\"'<>)\]]+"
_NOI = re.compile(rf"{_EMAIL}|{_URL}", re.I)
_DIEN_THOAI = re.compile(r"(?:\+?84|0)(?:[ .-]?\d){8,10}")
_GUI = re.compile(r"\b(send|post|publish|reply|forward|invite|share|gui|dang|tra loi|moi|chia se|nhan)\b")
_BAO_GUI = re.compile(r"(?<!dung )(?<!khong )(?<!chua )(?<!khoan )\b(gui|dang (?:bai|len|tin)|tra loi|nhan (?:cho|tin|voi|lai)|chuyen tiep|reply|send|post|forward)\b")


def _chu(vat):
    if isinstance(vat, str):
        yield vat
    elif isinstance(vat, dict | list):
        for v in vat.values() if isinstance(vat, dict) else vat:
            yield from _chu(v)


def _gon(noi: str) -> str:
    return re.sub(r"\D", "", noi).removeprefix("84").lstrip("0") if _DIEN_THOAI.fullmatch(noi) else noi.lower().rstrip("/.,;")


def _cac_noi(chu: str) -> set[str]:
    return {_gon(x) for x in [*_NOI.findall(chu), *_DIEN_THOAI.findall(chu)]}


def noi_nhan(tham_so: dict) -> set[str]:
    """Nơi nhận ghi trong tham số: ô chỉ gồm địa chỉ. Địa chỉ nằm giữa một đoạn văn là chữ của lá thư, không phải nơi nhận."""
    ra = set()
    for chu in _chu(tham_so):
        con = _DIEN_THOAI.sub(" ", _NOI.sub(" ", chu))
        if len(con.split()) <= 6 and "\n" not in chu.strip():
            ra |= _cac_noi(chu)
    return ra


def la_doc(ten: str, mo_ta: str) -> bool:
    from . import quyen
    return bool(quyen.CHI_DOC.match(quyen.tach_tu(ten)) or quyen.CHI_DOC.match(kho.bo_dau(mo_ta).strip()))


def _cua_nguoi_ngoai(bo_nao: str, b: dict) -> bool:
    """Bước này đã đưa chữ của người ngoài vào cuộc trò chuyện."""
    from . import quyen
    if b["ten"] in ("WebFetch", "WebSearch"):
        return True
    if not b["ten"].startswith("mcp__") or b["ten"].startswith("mcp__zero__"):
        return False
    _, ten, _, mo_ta = ket_noi.tra_cong_cu(bo_nao, ket_noi.mo_goi(b["ten"], b.get("tham_so") or {})[0])
    return (la_doc(ten, mo_ta) or not quyen.lam_that(ten, mo_ta)) and bool(_NGUON.search(f"{quyen.tach_tu(ten)} . {kho.bo_dau(mo_ta)}"))


def _cac_buoc(l) -> list[dict]:
    ra = [b for h in kho.doc(l.bo_nao, "SELECT cac_buoc FROM tin WHERE hoi_thoai=? AND vai='zero' AND ma<>? ORDER BY so", l.hoi_thoai, l.goc.ma) for b in json.loads(h["cac_buoc"])] if l.hoi_thoai else []
    while l:  # phần việc giao riêng: chữ người ngoài có thể do lượt đã giao đọc
        ra += [{**b, "ket_qua": l.du.get(m) or b.get("ket_qua")} for m, b in l.buoc.items()]
        l = l.cha
    return ra


def _trong_tep(bo_nao: str, noi: str) -> bool:
    """Địa chỉ này có nằm trong một tệp nào của người dùng không. Tra thẳng tệp, vì sổ chỉ giữ bản cắt của kết quả cũ: danh sách trăm khách thì khách cuối không còn ở đó."""
    from .mang import tep
    tu = noi if "@" in noi or "://" in noi else ""
    return bool(tu) and bool(tep._tim_chu(bo_nao, [kho.bo_dau(tu)]))


def can_hoi(l, cong_cu: str, ten: str, tham_so: dict) -> str:
    """Câu ghi trên thẻ khi việc gửi này phải hỏi, trống là gửi luôn. `ten` là tên công cụ của ứng dụng, hay việc mà lệnh máy định làm."""
    from . import quyen
    cac = _cac_buoc(l)
    ngoai = [_cua_nguoi_ngoai(l.bo_nao, b) for b in cac]
    if not any(ngoai):
        return ""
    loi = [h["chu"] for h in kho.doc(l.bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='nguoi' ORDER BY so", l.hoi_thoai)] if l.hoi_thoai else []
    cau = (l.goc.hoi or {}).get("chu") or (loi[-1] if loi else "")
    noi = _cac_noi(str(tham_so.get("command", ""))) if cong_cu == "Bash" else noi_nhan(tham_so)
    if noi:
        biet = _cac_noi("\n".join([*loi, cau, *(str(b.get("ket_qua") or "") for b, la in zip(cac, ngoai) if not la)]))
        la = sorted(x for x in noi - biet if not _trong_tep(l.bo_nao, x))
        return f"Zero vừa đọc chữ của người ngoài và muốn gửi tới {', '.join(la[:5])}, nơi chưa có trong lời dặn hay tệp ở đây. Xem kỹ nội dung rồi hãy bấm" if la else ""
    if not (cong_cu == "Bash" or _GUI.search(quyen.tach_tu(ten))) or _BAO_GUI.search(kho.bo_dau(cau).lower()):
        return ""
    return "Zero vừa đọc chữ của người ngoài và muốn gửi hay đăng một nội dung mà câu vừa rồi không bảo gửi. Xem kỹ nội dung rồi hãy bấm"
