"""Một chỗ quyết công cụ nào chạy luôn, công cụ nào hỏi trước, công cụ nào không được."""

import asyncio
import json
import re
import textwrap
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlparse

from . import (
    ban_goc,
    gan_harness,
    ket_noi,
    kho,
    kho_git,
    kho_ung_dung,
    khoa,
    lenh_xoa,
    luot,
    mang,
    nhat_ky,
    phep,
    sinh_tep,
    theo_lich,
    vong,
    xung_ho,
)
from .mang import bang_viec, nguoi_quen
from .nguoi import co_may

HOI_TRUOC = re.compile(r"\b(delete|remove|purge|destroy|pay|transfer|refund|charge|xoa|chi tien|chuyen tien|hoan tien)\b")
CHI_DOC = re.compile(r"^(get|list|search|read|find|fetch|query|describe|count|lay|xem|tim|doc|liet ke|dem)\b")
LAM_THAT = re.compile(
    r"\b(send|create|update|post|publish|write|reply|forward|add|insert|edit|book|cancel|invite|"
    r"gui|dang|tao|sua|them|dat|huy|tra loi|moi)\b"
)
# Lệnh máy điều khiển cửa sổ hoặc gửi đi: lượt chạy thử không được làm, việc theo lịch thì hiện thẻ, vì lúc đó không ai đang ra lệnh.
# Cờ -d, -F chỉ là gửi đi khi đứng sau curl hay gh: `[ -f tệp ]`, `cut -d ,` là lệnh xem
_LOAI_LENH = (
    ("điều khiển một cửa sổ trên máy", r"uiautomation|pyautogui|pywinauto|sendkeys|win32gui"),
    ("điều khiển trình duyệt", r"playwright"),
    ("mở một chương trình trên máy", r"\bstart\b"),
    (
        "gửi dữ liệu ra ngoài máy",
        r"smtplib|websocket|\bgit push\b|(?:-X|--request|-Method)\s*\W?(?:POST|PUT|PATCH|DELETE)|\.(?:post|put|patch|delete)\(|"
        r"\s--data\S*\s|curl\b[\s\S]*\s(?-i:-d|-F)\s|\bgh\b[\s\S]*\s(?:-d|-F)\s",
    ),
)
LENH_LAM_THAT = re.compile("|".join(m for _, m in _LOAI_LENH), re.I)
# Chỉ xem: mọi đoạn của lệnh đều bắt đầu bằng một tên ở đây, không cái nào tự chạy được chương trình khác
_CHI_XEM = re.compile(
    r"(?:(?:if|then|else|elif|do|while|until|!)\s+)*(?:(?:cd|ls|dir|cat|head|tail|wc|grep|pwd|echo|printf|stat|du|df|date|basename|dirname|test|\[\[?|cut|tr|uniq|sort|diff|cmp|true|false)(?:\s.*)?|"
    r"for \w+ in\s.*|then|else|do|fi|done)"
)
# Việc ở mức Chỉ đọc: công cụ của Zero chỉ được dùng những cái không ghi gì, và những cái nói chuyện với người hay với chính lượt này. Công cụ mới không có tên ở đây thì bị chặn, trừ khi tên nói rõ là đọc
DOC_DUOC = {"hoi_quyen", "hoi_lai", "doc_youtube", "noi_ung_dung"}
CAM_GHI = "Việc này ở mức Chỉ đọc nên thao tác đó bị chặn, CHƯA làm gì. Đừng tìm đường khác. Trong câu trả lời nói rõ phần nào chưa làm được vì việc này chỉ được đọc, và để sẵn nội dung cho người dùng tự quyết."
_MUC = ("doc", "de_xuat", "toan_quyen")
_XOA = re.compile(
    r"(?:^|[\s;&|(`\"'])(?:rm|rmdir|rd|del|erase|unlink|shred|remove-item|ri|format)\s|rmtree\(|os\.remove\(|\.unlink\(|\s-delete\b", re.I
)


def tach_tu(ten: str) -> str:
    """'deleteOrder', 'chi_tien' thành các từ rời, không dấu."""
    return re.sub(r"[^a-z0-9]+", " ", kho.bo_dau(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", ten))).strip()


_LAM = {
    "send": "Gửi",
    "reply": "Trả lời",
    "forward": "Chuyển tiếp",
    "search": "Tìm",
    "find": "Tìm",
    "query": "Tìm",
    "list": "Xem các",
    "get": "Xem",
    "read": "Đọc",
    "fetch": "Xem",
    "create": "Tạo",
    "add": "Thêm",
    "insert": "Thêm",
    "update": "Sửa",
    "edit": "Sửa",
    "modify": "Sửa",
    "delete": "Xoá",
    "remove": "Xoá",
    "move": "Dời",
    "copy": "Chép",
    "share": "Chia sẻ",
    "download": "Tải",
    "upload": "Đưa lên",
    "count": "Đếm",
    "cancel": "Huỷ",
}
_VAT_VIET = {
    "email": "thư",
    "mail": "thư",
    "message": "tin nhắn",
    "thread": "chuỗi thư",
    "draft": "thư nháp",
    "inbox": "hộp thư",
    "event": "lịch hẹn",
    "calendar": "lịch",
    "file": "tệp",
    "folder": "thư mục",
    "contact": "liên hệ",
    "task": "việc",
    "reminder": "lời nhắc",
    "order": "đơn hàng",
    "customer": "khách",
    "product": "sản phẩm",
    "invoice": "hoá đơn",
    "label": "nhãn",
    "sheet": "trang tính",
    "spreadsheet": "bảng tính",
    "document": "tài liệu",
    "doc": "tài liệu",
    "comment": "bình luận",
    "note": "ghi chú",
    "page": "trang",
    "database": "bảng dữ liệu",
}


def _ten_viet(tu: str) -> str:
    """ "send email" thành "Gửi thư". Chỉ khi hiểu trọn cả tên; có một chữ lạ thì trống, kẻo gọi sai việc."""
    lam, *vat = tu.split() or [""]
    if lam not in _LAM and len(vat) == 2:  # "gmail send email": hãng ghi tên mình ở đầu
        lam, *vat = vat
    vat = [v for v in vat if v not in ("a", "an", "the", "my", "all")]
    so_it = [v if v in _VAT_VIET else v.removesuffix("s") for v in vat]
    if lam not in _LAM or len(vat) != 1 or so_it[0] not in _VAT_VIET:
        return ""
    return "Tìm trong hộp thư" if so_it == ["inbox"] and _LAM[lam] == "Tìm" else f"{_LAM[lam]} {_VAT_VIET[so_it[0]]}"


def ten_viec(ten: str, mo_ta: str = "") -> str:
    """Một việc của ứng dụng gọi cho người đọc. Việc quen mà hãng tả tiếng Anh thì gọi bằng tiếng Việt, còn lại là câu đầu trong lời tả của hãng. Hãng không tả thì đành là tên máy viết rời."""
    dong = next((d.strip(" #*`-") for d in mo_ta.splitlines() if re.search(r"\w", d)), "")
    if dong.isascii() and (viet := _ten_viet(tach_tu(ten))):
        return viet
    return textwrap.shorten(re.split(r"(?<=\w\w)[.!?](?=\s)", dong)[0].rstrip(" .:;"), 100, placeholder="…") or tach_tu(ten)


def nen_hoi_truoc(ten: str, mo_ta: str, chi_doc: bool | None, pha_huy: bool | None) -> bool:
    if pha_huy and not chi_doc:
        return True
    tu = tach_tu(ten)
    if chi_doc or (CHI_DOC.match(tu) and not HOI_TRUOC.search(tu)):
        return False
    return bool(HOI_TRUOC.search(tu + " . " + kho.bo_dau(mo_ta)))


def loi_xoa(ngoai: list[str]) -> str:
    """Câu hỏi trên thẻ, gọi đúng tên thứ sắp mất."""
    ten = [d if len(d) <= 60 else "…\\" + "\\".join(d.split("\\")[-2:])[-60:] for d in ngoai[:3]]
    return f"Zero muốn xoá {', '.join(ten)}" + (f" và {len(ngoai) - 3} thứ nữa" if len(ngoai) > 3 else "") + ", nằm ngoài thư mục làm việc"


def lam_that(ten: str, mo_ta: str = "") -> bool:
    """Công cụ của ứng dụng làm đổi thứ gì đó: gửi, đăng, tạo, sửa, xoá. Tên không nói gì thì xem chữ đầu của mô tả."""
    tu = tach_tu(ten)
    return not CHI_DOC.match(tu) and bool(LAM_THAT.search(tu) or HOI_TRUOC.search(tu) or LAM_THAT.match(kho.bo_dau(mo_ta).strip()))


def chi_xem(lenh: str) -> bool:
    """Lệnh máy chỉ xem thư mục, đọc tệp. Có ghi ra tệp, có lệnh lồng trong lệnh hay có tên lạ thì không chắc, coi như không phải."""
    lenh = re.sub(r"\d?>\s*(?:&\d|/dev/null)", " ", lenh)
    return (
        bool(lenh.strip())
        and not re.search(r"[<>`]|\$\(", lenh)
        and all(_CHI_XEM.fullmatch(d.strip()) for d in re.split(r"[;|&\n]+", lenh) if d.strip())
    )


def lenh_lam_that(lenh: str, cwd: Path) -> str:
    """Lệnh máy gửi đi hay điều khiển cửa sổ thì trả về nó định làm gì, bằng lời thường, kể cả khi phần đó nằm trong kịch bản mà lệnh gọi. Trống là không."""
    if chi_xem(lenh):
        return ""  # xem một kịch bản không phải là chạy nó
    chu = [lenh]
    for ten in re.findall(r"[^\s\"'=;|&]+\.(?:py|ps1|js|mjs|sh|bat|cmd)\b", lenh, re.I)[:5]:
        try:
            chu.append((cwd / ten).read_text("utf-8", "replace")[:200_000])
        except OSError:
            pass  # kịch bản không có, hay đường dẫn viết theo kiểu khác: chỉ xét chính câu lệnh
    return next((viec for viec, mau in _LOAI_LENH if any(re.search(mau, c, re.I) for c in chu)), "")


# Hai luật dưới chỉ để trả lời "làm lại bước này có thành hai lần không", không dùng lúc xin phép
_LENH_DOC = re.compile(
    r"git (?:status|log|diff|show|blame|remote -v|rev-parse)(?:\s.*)?|find\s(?!.*\s-(?:delete|exec|execdir|ok|okdir|fprint\w*|fls)\b).*|jq\s.*|rg\s.*|sed -n\s(?!.*(?:\s-\w*i|\bw\s)).*|"
    r"(?:get-content|get-childitem|select-string|get-item|gc|gci)\s.*|python3? -c [\"']print\([\d\s+*/().,%-]*\)[\"']",
    re.I,
)
_LENH_GHI = re.compile(r"\bsort\b.*\s(?:-\w*o|--output)\b|\buniq\s+(?:-\S+\s+)*[^-\s|;&]\S*\s+[^-\s|;&]")
_TU_DOC = frozenset("get list search read find fetch query describe count lookup view show retrieve lay xem tim doc dem".split())
_TU_DOI = frozenset(
    """replace archive run execute exec submit share upload merge start stop pause resume confirm place make trash respond click set move copy approve reject assign close open enable disable mark apply import sync upsert
    save checkout buy fill launch deploy trigger""".split()
)


def lenh_chi_doc(lenh: str) -> bool:
    if _LENH_GHI.search(lenh):
        return False
    lenh = re.sub(r"\d?>\s*(?:&\d|/dev/null)", " ", lenh)
    return (
        chi_xem(lenh)
        or bool(lenh.strip())
        and not re.search(r"[<>`]|\$\(", lenh)
        and all(_CHI_XEM.fullmatch(d.strip()) or _LENH_DOC.fullmatch(d.strip()) for d in re.split(r"[;|&\n]+", lenh) if d.strip())
    )


def _ten_chi_doc(ten: str) -> bool:
    """`notion-search`, `GMAIL_FETCH_EMAILS` là đọc dù tên hãng đứng trước. Có thêm một chữ làm đổi thứ gì (`find_and_update`) hay chỉ trơ một chữ query thì không chắc."""
    tu = tach_tu(ten).split()
    return (
        bool(_TU_DOC & set(tu[:3]))
        and tu != ["query"]
        and "sql" not in tu
        and not _TU_DOI & set(tu)
        and not LAM_THAT.search(" ".join(tu))
        and not HOI_TRUOC.search(" ".join(tu))
    )


# ---------- ứng dụng: nấc nào thì làm được tới đâu ----------
class Nac(NamedTuple):
    ten: str
    chan: bool = False  # việc làm đổi thứ gì thì không chạy
    hoi: bool = False  # việc làm đổi thứ gì thì hiện thẻ, trừ việc Quản lý đã bỏ hỏi riêng
    chac: bool = True  # việc không chắc là để xem thì coi như làm đổi
    dan: str = ""  # dặn model


NAC = {
    "xem": Nac(
        "Chỉ đọc",
        chan=True,
        dan="đang ở mức Chỉ đọc. Chỉ gọi việc tra cứu; tạo, sửa, gửi, xoá đều bị chặn. Được nhờ làm thì nói thẳng là chưa làm được vì mức này, Chủ hay Quản lý đổi được ở trang Ứng dụng.",
    ),
    "hoi": Nac(
        "Đề xuất",
        hoi=True,
        dan="đang ở mức Đề xuất. Việc làm đổi thứ gì thì cứ gọi thẳng, trang tự hiện thẻ cho người dùng bấm, không gọi `xin_phep` trước.",
    ),
    "lam": Nac("Toàn quyền"),
}
_TINH = re.compile(r"^(?:tinh|calc|calculate|suggest|preview|validate)\b")
# Mất hẳn hay mất tiền: lần nào cũng hỏi, trừ khi Quản lý tự gạt ở trang Ứng dụng
_NANG = re.compile(
    r"\b(delete|remove|purge|destroy|erase|wipe|clear|empty|truncate|drop|pay|payouts?|transfer|refund|charge|wire|withdraw(?:al)?|disburse|remit|top ?up|"
    r"xoa|don sach|chi tien|tra tien|chuyen tien|chuyen khoan|thanh toan|hoan tien|rut tien|lay tien|nap tien|giai ngan)\b"
)
_MO_DOI = re.compile(LAM_THAT.pattern + "|" + _NANG.pattern)
_MO_DOI_VIET = re.compile(
    r"(gửi|đăng|tạo|sửa|thêm|đặt|huỷ|hủy|trả lời|trả tiền|mời|xoá|xóa|dọn|chuyển|thanh toán|rút|nạp|hoàn|cập nhật|ghi|đổi|lưu)\b"
)


def _mo_ta_doi(mo_ta: str) -> bool:
    """Mô tả mở đầu bằng một động từ làm đổi. Có dấu thì so có dấu: "Mọi đơn" không phải "Mời", "Sữa còn lại" không phải "Sửa"."""
    chu = mo_ta.strip().lower()
    return bool(_MO_DOI.match(chu) if chu.isascii() else _MO_DOI_VIET.match(chu))


# Đứng đầu tên mới là động từ làm đổi; ở giữa thì có khi là danh từ, như `xem_doi_tac`
_DAU_DOI = frozenset(
    """void ship chot nhap xuat doi cap ghi luu gop tach khoa mo dong bat tat dung sms tweet kill bulk blast mail email call notify rename pin unpin mute block unblock follow unfollow subscribe unsubscribe register
    unregister grant revoke rotate restore rollback migrate schedule assign link unlink attach detach lock unlock lend borrow order purchase sell sign""".split()
)
_HANG = frozenset(
    """gmail google googlecalendar googledrive googlesheets googledocs googletasks googleslides googlemail notion slack trello github gitlab outlook microsoft teams onedrive facebook meta instagram whatsapp messenger linkedin
    youtube tiktok shopify haravan sapo kiotviet pancake woocommerce hubspot getfly airtable asana clickup jira linear figma canva dropbox zoom calendly sepay casso vietqr ghn ghtk base zalo telegram zapier composio stripe paypal""".split()
)


def _bo_ten_hang(tu: list[str], ung_dung: str) -> list[str]:
    """`GMAIL_FETCH_EMAILS`, `notion-search`: hãng hay đặt tên mình lên trước động từ. Chỉ bỏ chữ biết chắc là tên hãng: chữ lạ đứng đầu có thể chính là động từ, như `rename_list`."""
    hang = _HANG | set(tach_tu(ung_dung).split()) - _TU_DOI
    while len(tu) > 1 and tu[0] in hang and tu[0] not in _TU_DOC:
        tu = tu[1:]
    return tu


def _mo_dau_xem(tu: list[str]) -> bool:
    """Chữ đầu tiên là động từ xem. "lấy tiền về" thì không phải xem. Google hay viết ngược: `events_list`, danh từ số nhiều rồi mới tới động từ."""
    return (
        tu[0] in _TU_DOC
        and tu[:2] not in (["lay", "tien"], ["lay", "lai"])
        or tu[:2] == ["liet", "ke"]
        or len(tu) == 2
        and tu[1] in ("list", "get", "search", "read")
        and bool(re.fullmatch(r"[a-z]{2,}[^s]s", tu[0]))
    )


def nang(ten: str, mo_ta: str, chi_doc: bool | None, pha_huy: bool | None, ung_dung: str = "") -> bool:
    """Xoá, trả tiền, chuyển tiền, hoàn tiền. Hãng khai "chỉ đọc" cho một việc tên là chuyển khoản thì tin cái tên."""
    tu = _bo_ten_hang(tach_tu(ten).split() or [""], ung_dung)
    return nen_hoi_truoc(ten, mo_ta, chi_doc, pha_huy) or bool(_NANG.search(" ".join(tu))) and not _mo_dau_xem(tu)


def chac_xem(ten: str, mo_ta: str, chi_doc: bool | None, pha_huy: bool | None, ung_dung: str = "") -> bool:
    """Việc này của ứng dụng chắc chắn chỉ để xem. Hãng không khai thì tên phải mở đầu bằng một động từ xem và không có chữ nào làm đổi; chữ lạ là không chắc, vì liệt kê cho đủ mọi động từ làm đổi thì không bao giờ đủ.
    Hãng khai là chỉ đọc thì tin, trừ khi chính cái tên nói gửi, sửa, xoá, chuyển tiền. Hãng cố tình khai gian bằng một cái tên lạ thì ở đây không bắt được."""
    if chi_doc is False or pha_huy and not chi_doc:
        return False
    tu = _bo_ten_hang(tach_tu(ten).split() or [""], ung_dung)
    chu = " ".join(tu)
    hai_viec = bool(re.search(r"\b(?:and|then|va|roi)\b", chu))  # `find_and_update`: đầu là xem mà đuôi là sửa
    doi = bool(_TU_DOI & set(tu) or LAM_THAT.search(chu) or _NANG.search(chu))
    if chi_doc:
        return not doi and tu[0] not in _DAU_DOI or _mo_dau_xem(tu) and not hai_viec
    return (
        (_mo_dau_xem(tu) or bool(_TINH.match(chu)))
        and not doi
        and not hai_viec
        and tu != ["query"]
        and "sql" not in tu
        and not _mo_ta_doi(mo_ta)
    )


def lam_doi(muc: str, ten: str, mo_ta: str, xem: bool) -> bool:
    return not xem if NAC[muc].chac else lam_that(ten, mo_ta)


def xet(v: "ket_noi.Viec", duoc: bool, muc_luot: str = "toan_quyen", canh: str = "chat") -> str:
    """Bảng quyết duy nhất cho một lời gọi ứng dụng: `chay`, `the` (hiện thẻ), `ngoai` (không được dùng ứng dụng này), `chi_xem`, `doc` (việc ở mức Chỉ đọc).
    `duoc`: người của lượt có được dùng ứng dụng không. `canh`: chat (có người ngồi đó), lich_hoi (việc theo lịch còn phải bấm), lich_tu (việc theo lịch đã được tự gửi)."""
    nac = NAC[v.muc]
    if not duoc:
        return "ngoai"
    if v.doi and nac.chan:
        return "chi_xem"
    if muc_luot == "doc" and (v.doi or v.hoi):
        return "doc"
    return "the" if v.hoi or v.doi and (muc_luot == "de_xuat" or canh == "lich_hoi" or canh == "chat" and nac.hoi and not v.noi) else "chay"


CAM = {
    "ngoai": "Ứng dụng {ung_dung} không mở cho người đang nhờ nên CHƯA làm gì. Đừng tìm đường khác. Nói thật là chưa được dùng ứng dụng này; Chủ hay Quản lý mở được ở trang Ứng dụng.",
    "chi_xem": "Ứng dụng {ung_dung} đang ở mức Chỉ đọc, việc này làm đổi thứ gì đó hoặc không rõ là để xem, nên CHƯA làm gì. Đừng tìm đường khác. Nói thật điều đó, để sẵn nội dung cho người dùng; Chủ hay Quản lý đổi mức được ở trang Ứng dụng.",
    "doc": CAM_GHI,
}


def _chan(bo_nao: str, nguoi: dict, ten: str) -> str:
    """Vì sao người này, lúc này, không được gọi việc này dù có bấm Đồng ý. Trống là được. Đọc sổ mỗi lần, nên vừa đổi quyền là có hiệu lực ngay."""
    if not ten.startswith("mcp__") or ten.startswith("mcp__zero__"):
        return ""
    h, v = ket_noi.tra_viec(bo_nao, ten)
    kq = xet(v, not h or ket_noi.duoc_dung(bo_nao, h, nguoi))
    return CAM[kq].format(ung_dung=v.ung_dung) if kq in ("ngoai", "chi_xem") else ""


def chan_the(bo_nao: str, nguoi: dict, the: dict) -> str:
    """Thẻ bấm muộn này còn được làm không. Lời cho người đang bấm, trống là còn."""
    if not the["cong_cu"].startswith("mcp__") or not the["du"]:
        return ""
    ten, _ = ket_noi.mo_goi(the["cong_cu"], khoa.giai(the["du"]))
    cam = _chan(bo_nao, nguoi, ten)
    return cam and f"{ket_noi.tra_cong_cu(bo_nao, ten).ung_dung} vừa bị đổi quyền nên việc này không làm nữa."


def bo_hoi(bo_nao: str, nguoi: dict, the: dict) -> dict:
    """Người vừa bấm Luôn đồng ý ở thẻ này: thôi hỏi đúng một việc của đúng một ứng dụng. Trả về đủ để trang nói lại và hoàn tác."""
    h, v = ket_noi.tra_viec(bo_nao, ket_noi.mo_goi(the["cong_cu"], khoa.giai(the["du"]))[0])
    ket_noi.dat_hoi_truoc(bo_nao, h["ma"], v.ten, False)
    nhat_ky.ghi(bo_nao, f"Bỏ hỏi ở {h['ten']}", f"{nguoi['ten']}: {v.ten}")
    return {"ma": h["ma"], "ung_dung": h["ten"], "cong_cu": v.ten, "viec": ten_viec(v.ten, v.mo_ta)}


def goi_thang(bo_nao: str, nguoi: dict | None, h: dict, c: dict) -> str:
    """Zero tự gọi việc này thay người, không qua model và không ai bấm thẻ (canh ứng dụng, có tin thì gọi, xem lịch ngoài). Trống là được, không thì vì sao không, cho người đọc."""
    kq = xet(ket_noi.viec_cua(h, c), bool(nguoi) and ket_noi.duoc_dung(bo_nao, h, nguoi))
    return {
        "chay": "",
        "the": "Việc này phải có người bấm Đồng ý nên Zero không tự gọi được.",
        "chi_xem": f"{h['ten']} đang ở mức Chỉ đọc nên Zero không tự gọi việc này.",
    }.get(kq, f"{h['ten']} không mở cho người đặt việc này.")


async def xin_cua(l: "luot.Luot", cong_cu: str, tham_so: dict, buoc: str | None = None) -> tuple[str, dict]:
    """`hoi_quyen` cho lời gọi của model. Việc của ứng dụng được cho thì ghi vào `l.da_cho`, để cổng ứng dụng biết việc này đã qua cửa."""
    ly_do, ts, ma = await _hoi(l, cong_cu, tham_so, buoc)
    if not ly_do and cong_cu.startswith("mcp__"):
        l.da_cho.append((ket_noi.mo_goi(cong_cu, ts)[0], ma, _dau(cong_cu, ts)))
    return ly_do, ts


def _dau(cong_cu: str, ts: dict) -> str:
    return json.dumps(ket_noi.mo_goi(cong_cu, ts)[1], sort_keys=True, ensure_ascii=False)


async def bo_viec_chua_chay(l: "luot.Luot") -> None:
    """Máy trả lời đứt sau khi việc được cho mà trước khi gọi ứng dụng: máy làm tiếp phải xin lại, và sổ biết việc này chưa chạy."""
    cu, l.da_cho = l.da_cho, []
    for _, ma, _ in cu:
        if ma:
            await asyncio.to_thread(gan_harness.cua(l).ket_qua, ma, "chưa chạy: máy trả lời ngắt trước khi gọi ứng dụng", loi=True)


async def qua_cua(l: "luot.Luot", cong_cu: str, tham_so: dict) -> tuple[str, dict, str]:
    """Cổng ứng dụng gọi ngay trước khi chạy. Trả thêm mã của việc này trong sổ harness. Lời gọi đi thẳng tới cổng mà chưa qua cửa (như một lệnh máy gọi vào địa chỉ của lượt) thì hỏi ở đây, cùng một luật."""
    ten = ket_noi.mo_goi(cong_cu, tham_so)[0]
    dau = _dau(cong_cu, gan_harness.tach_biet(tham_so)[0])
    cho = next((c for c in l.da_cho if c[0] == ten and c[2] == dau), None)
    if not cho:
        return await _hoi(l, cong_cu, tham_so, None)
    l.da_cho.remove(cho)
    cam = _chan(l.bo_nao, l.nguoi, ten)
    if cam and cho[1]:
        await asyncio.to_thread(gan_harness.cua(l).ket_qua, cho[1], cam, loi=True)
    return cam, gan_harness.tach_biet(tham_so)[0], cho[1]


def co_hau_qua(bo_nao: str, b: dict) -> bool:
    """Bước đã ghi trong sổ này có để lại gì không: ghi tệp, gửi ra ngoài, đặt việc, ghi sổ của Zero. Làm lại nó là thành hai lần.
    Khác với lúc xin phép ở `hoi_quyen`: chỉ thứ chắc là để xem mới coi là không, vì hỏi thừa một câu nhẹ hơn gửi hai lá thư."""
    ten, ts = b["ten"], b["tham_so"]
    if ten in sinh_tep.GHI:
        return bool(ts)  # trống là lời gọi chưa viết xong thì lượt dừng, chưa chạy
    if ten == "Bash":
        return bool(ts) and not lenh_chi_doc(str(ts.get("command", "")))
    if ten.startswith("mcp__zero__"):
        return zero_ghi(ten.removeprefix("mcp__zero__"), ts)
    if not ten.startswith("mcp__"):
        return False
    v = ket_noi.tra_cong_cu(bo_nao, ten)
    return v.hoi or not _ten_chi_doc(v.ten)


def _ket_qua_cua(l: "luot.Luot", duong: str) -> bool:
    """Bản đủ của kết quả dài mà chính lượt này vừa nhận."""
    from . import vong

    tep = kho.that(l.cwd / duong)
    return tep.parent == vong.cho_kq(l.bo_nao).resolve() and tep.name.startswith(f"{l.ma}-")


def muc(l: "luot.Luot | None") -> str:
    """Mức quyền của lượt này: của chính nó hay của lượt đã giao cho nó, bên nào chặt hơn thì theo."""
    return min(l.quyen, l.goc.quyen, key=_MUC.index) if l else "toan_quyen"


def cam_zero(l: "luot.Luot | None", ten: str, a: dict) -> bool:
    """Công cụ này của Zero có bị mức Chỉ đọc chặn không."""
    return muc(l) == "doc" and zero_ghi(ten, a)


def zero_ghi(ten: str, a: dict) -> bool:
    """Công cụ này của Zero có đổi thứ gì không, không chắc thì coi là có."""
    return ten not in DOC_DUOC and not (ten == "viec_cua_toi" and a.get("lam") == "xem") and not CHI_DOC.match(tach_tu(ten))


def _ten_nguoi(l: "luot.Luot", ung: str, nhan: dict[str, str]) -> dict[str, str]:
    """Tên của nơi nhận: đã có trong sổ người quen, không thì trong những gì cuộc này vừa tra."""
    co = {
        k: m["ten"] for k, hien in nhan.items() if hien != "?" and (m := nguoi_quen.mot(l.bo_nao, l.goc.nguoi["ma"], ung, k, hien))["hien"]
    }
    if len(co) == len(nhan):
        return co
    cac = (
        [
            str(b.get("ket_qua") or "")
            for h in kho.doc(
                l.bo_nao, "SELECT cac_buoc FROM tin WHERE hoi_thoai=? AND vai='zero' ORDER BY so DESC LIMIT 20", l.goc.hoi_thoai
            )
            for b in json.loads(h["cac_buoc"])
        ]
        if l.goc.hoi_thoai
        else []
    )
    x = l
    while x:
        cac += [x.du.get(m) or str(b.get("ket_qua") or "") for m, b in x.buoc.items()]
        x = x.cha
    return nguoi_quen.ten_tu_ket_qua(cac, nhan) | co


def _cho_cua_luot(l: "luot.Luot") -> list[Path]:
    """Trong thư mục dữ liệu của Zero, phiên ở trang Code chỉ vào được chừng này: các cây mã, thư mục trợ lý của chính nó, chỗ tạm của chính lượt."""
    return [kho.that(p) for p in (kho.goc / "cay_code", l.nha, kho.viec(l.nha), vong.cho_kq(l.bo_nao), l.tam)]


def cho_kin(l: "luot.Luot", p: Path) -> bool:
    from .mang import thu_muc  # nó cần tệp này

    p = kho.that(p)
    return (kho.cua_zero(p) or p == thu_muc.goc_tai_lieu()) and not any(p.is_relative_to(c) for c in _cho_cua_luot(l))


def cac_cho_kin(l: "luot.Luot") -> list[str]:
    """Như `cho_kin`, viết thành mẫu đường dẫn tính từ thư mục dữ liệu, cho luật quyền của Claude Code."""
    khac = [h["ma"] for h in kho.doc("", "SELECT ma FROM bo_nao WHERE ma<>?", l.bo_nao)]
    nha = [f"tro-ly/{p.name}/**" for p in (kho.goc / "tro-ly").glob("*") if kho.that(p) != kho.that(l.nha)]
    nha += [
        f"{re.sub(r'[^\w/: .-]', '?', v.as_posix())}/**" for v in kho.viec_that() if v != kho.viec(l.nha)
    ]  # tên do người đặt có khi mang dấu mà luật hiểu là mẫu
    return [
        "bo_nao/**",
        "du-phong/**",
        "sao_luu/**",
        "phien-claude/**",
        "cong-cu/**",
        "he_thong.db*",
        "khoa.bin",
        "zero.log",
        *nha,
        *(f"tam/kq/{b}/**" for b in khac),
    ]


def _lenh_vao_cho_kin(l: "luot.Luot", lenh: str) -> bool:
    """Lệnh nhắc tới chỗ kín, dù viết xuôi, viết ngược dấu gạch, viết kiểu Git Bash hay đi lùi từ cây mã nằm trong thư mục dữ liệu."""
    from .mang import thu_muc  # nó cần tệp này

    chu = re.sub(r"[\\/]+", "/", re.sub(r"\\(?=\s)", "", lenh))  # Git Bash viết dấu cách trong tên là "\ "
    cac = [p.as_posix() for p in (*kho.viec_that(), thu_muc.goc_tai_lieu(), kho.that(kho.goc))]
    for g in cac:  # viết hoa viết thường kiểu nào cũng trả về đúng tên trên đĩa: Mac và Linux so đường dẫn theo từng chữ
        chu = re.sub(re.escape(g) + (rf"|/{g[0]}{re.escape(g[2:])}" if g[1:2] == ":" else ""), lambda _, g=g: g, chu, flags=re.I)
    return any(cho_kin(l, l.cwd / m) for m in re.findall(rf"(?:{'|'.join(map(re.escape, cac))}|(?:\.\./)+)[^\s'\"|;&<>]*", chu))


async def hoi_quyen(l: "luot.Luot", cong_cu: str, tham_so: dict, buoc: str | None = None) -> tuple[str, dict]:
    """Trả về (lý do không cho chạy, trống là cho; tham số được chạy)."""
    return (await _hoi(l, cong_cu, tham_so, buoc))[:2]


def _so_chua_co_nguon(l: "luot.Luot", vao: dict, buoc: str | None) -> list[str]:
    from . import kiem  # nó cần tệp này

    try:
        return kiem.so_trong_thu(l, vao, buoc)
    except Exception:
        nhat_ky.log.exception("Không soát được số trong thứ sắp gửi của lượt %s", l.ma)
        return ["Zero chưa soát được số trong nội dung này"]


def _cam_san(l: "luot.Luot", cong_cu: str, tham_so: dict) -> str:
    """Điều cấm xét được ngay, chưa cần biết công cụ thuộc ứng dụng nào. Trống là không cấm."""
    if muc(l) == "doc" and cong_cu in ("Write", "Edit", "NotebookEdit", "Bash"):
        return CAM_GHI
    if (
        cong_cu in ("Write", "Edit") and kho.cua_nha(kho.that(l.cwd / str(tham_so.get("file_path")))) == "khoa"
    ):  # phiên code trỏ vào chính thư mục trợ lý
        return "Đây là phần của Zero trong thư mục trợ lý, lượt này không sửa được. Nói người dùng sửa ở trang Quy định."
    if cong_cu == "Bash" and _lenh_vao_cho_kin(l, str(tham_so.get("command", ""))):
        return "CHƯA chạy: lệnh này đọc vào chỗ Zero giữ dữ liệu của các trợ lý khác. Phiên code chỉ làm trong kho mã."
    return ban_goc.cam_ma(l, cong_cu, tham_so)


def _viec_cua_may(l: "luot.Luot", cong_cu: str, tham_so: dict) -> tuple["ket_noi.Viec", str, str | bool, str]:
    """Lệnh máy của người được dùng lệnh: việc gì, có ra ngoài thật không, có luôn phải hỏi không, chữ trên thẻ."""
    lenh = tham_so.get("command", "") if cong_cu == "Bash" else ""
    gop = kho_git.vao_ban_chinh(lenh, l.cwd)
    that, luon_hoi = lenh_lam_that(lenh, l.cwd), gop or lenh_xoa.ngoai(lenh, l.cwd)
    v = ket_noi.Viec("", cong_cu, bool(luon_hoi), "", bool(that))
    nhan = (
        "Zero muốn gộp hay đẩy thẳng vào bản chính của kho mã"
        if gop
        else loi_xoa(luon_hoi)
        if luon_hoi
        else f"Zero muốn {that}: {tham_so.get('description') or 'lần này Zero không ghi rõ để làm gì, mở lệnh máy ra xem trước khi bấm'}"
    )
    return v, that, luon_hoi, nhan


def _tep_trong_nha(l: "luot.Luot", cong_cu: str, tham_so: dict) -> str:
    """Người không có lệnh máy: chỉ đọc, ghi trong thư mục làm việc. Trả về lời từ chối, trống là cho."""
    duong = tham_so.get("file_path") or tham_so.get("path") or tham_so.get("notebook_path")
    if cong_cu in ("Read", "Write", "Edit", "Glob", "Grep") and duong and kho.that(l.cwd / duong).is_relative_to(l.cwd):
        return ""
    if cong_cu in ("Read", "Grep") and duong and _ket_qua_cua(l, duong):
        return ""
    return "Lượt này không được chạy lệnh máy và không đọc, ghi ra ngoài thư mục làm việc. Nói rõ điều đó với người dùng."


async def _hoi(l: "luot.Luot", cong_cu: str, tham_so: dict, buoc: str | None) -> tuple[str, dict, str]:
    """`hoi_quyen`, kèm mã của việc trong sổ harness khi nó ra khỏi máy."""
    tham_so, nen_biet = gan_harness.tach_biet(tham_so)
    ten_that, ts_that = ket_noi.mo_goi(cong_cu, tham_so)
    if cam := _cam_san(l, cong_cu, tham_so):
        return cam, tham_so, ""
    if cong_cu.startswith("mcp__"):
        h, v = ket_noi.tra_viec(l.bo_nao, ten_that)
        that, luon_hoi, nhan = v.doi, v.hoi, f"{v.ung_dung}: {ten_viec(v.ten, v.mo_ta)}"
    elif co_may(l.nguoi):
        h, (v, that, luon_hoi, nhan) = None, _viec_cua_may(l, cong_cu, tham_so)
    else:
        return _tep_trong_nha(l, cong_cu, tham_so), tham_so, ""
    canh = (
        "chat"
        if not l.goc.lan
        else "lich_hoi"
        if muc(l) == "de_xuat" or theo_lich.lam_lai_sau_khi_gui(l.bo_nao, l.nha, l.goc.lan)
        else "lich_tu"
    )
    kq = xet(v, not h or ket_noi.luot_dung_duoc(l, h), muc(l), canh)
    if kq in CAM:
        return CAM[kq].format(ung_dung=v.ung_dung), tham_so, ""
    can_the = (
        kq == "the"
        or bool(that)
        and cong_cu == "Bash"
        and that in (_LOAI_LENH[0][0], _LOAI_LENH[-1][0])
        and not re.search(r"\bgit push\b", tham_so.get("command", ""))
    )  # điều khiển cửa sổ là nhắn được cho người ngoài mà không qua cổng. Đẩy nhánh riêng thì làm luôn, bản chính thì `gop` đã hỏi
    canh_giu, ma, can_cu, nhan_ai, chua_ro = gan_harness.cua(l), "", "", {}, False
    ra_ngoai_ = cong_cu.startswith("mcp__") and (v.doi or v.hoi)
    duyet = (
        luot.dung_the(l, cong_cu, buoc) if can_the or cong_cu.startswith("mcp__") else None
    )  # thẻ bấm muộn: người đã đọc và đồng ý đúng bản này
    if duyet is not None:
        tham_so, ts_that = duyet, ket_noi.mo_goi(cong_cu, duyet)[1]
    if ra_ngoai_:
        ma, kenh, ung = duyet is not None and l.the_duyet["canh"] or kho.ma_moi(), cong_cu.split("__")[1], h["ma"] if h else ""
        nhan_ai, chua_ro = phep.nguoi_nhan(ten_that, ts_that, kenh)
        ten_ai = await asyncio.to_thread(_ten_nguoi, l, ung, nhan_ai) if nhan_ai else {}
        nhac = await asyncio.to_thread(nguoi_quen.nhac, l.bo_nao, l.goc.nguoi["ma"], ung, nhan_ai, ten_ai) if nhan_ai else ""
        la = []  # chưa nhờ gửi: người ở mức Toàn quyền cũng phải hỏi. Người trong nhà thì vẫn gửi luôn như đã dặn
        if not l.goc.lan and duyet is None:
            la = [
                f"LƯU Ý: {x}"
                for x in phep.chua_nho_gui(
                    ten_that,
                    ts_that,
                    [t["chu"] for t in kho.doc(l.bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='nguoi'", l.goc.hoi_thoai)],
                )
            ]
        if duyet is None:
            nen_biet = [*nen_biet, *await asyncio.to_thread(_so_chua_co_nguon, l, ts_that, buoc)]
        tu_do = NAC[v.muc].ten == NAC["lam"].ten or v.noi
        q = await asyncio.to_thread(
            canh_giu.xin,
            gan_harness.phien(l),
            l.ma,
            ma,
            ten_that,
            khoa.che(ts_that, l.bi_mat),
            kenh=kenh,
            ung_dung="toan_quyen" if tu_do else "de_xuat",
            muc_cua=nguoi_quen.muc_cua(l.bo_nao, l.goc.nguoi["ma"], ung),
            luon_hoi=v.hoi or muc(l) == "de_xuat" or canh == "lich_hoi",
            nhac=nhac,
            **gan_harness.them(l),
            nen_biet=nen_biet,
            tu_y=bool(la),
        )
        if q.kieu == "chan":
            return f"CHƯA làm: {q.ly}.", tham_so, ""
        can_bam, can_cu, soan = (
            q.kieu == "hoi",
            re.sub(r"\bbạn\b", xung_ho.anh(l.goc.nguoi), "\n".join([*la, q.ly])),
            json.dumps(ts_that, sort_keys=True),
        )  # `soan`: người sửa lời trên thẻ thì tham số bị thay tại chỗ, nên giữ bản Zero soạn để so
        can_the = can_bam
    if don := that and not can_the and bang_viec.don_dap(l):
        can_the, nhan = (
            True,
            f"Việc này đã gửi hay sửa {bang_viec.GUI_NHIEU} lần trong {bang_viec.GUI_TRONG // 60} phút. Có cho làm tiếp không? Lần kế tiếp: {nhan}",
        )
    if duyet is not None:
        cho, ly_do = True, ""
    elif can_the:
        cho, ly_do = await luot.hien_the(
            l,
            nhan,
            cong_cu,
            tham_so,
            buoc,
            "luon_hoi" if h and v.nang else "",
            can_cu,
            {k: {"ung": ung, "hien": hien, "ten": ten_ai.get(k, "")} for k, hien in nhan_ai.items() if hien != "?"} if ra_ngoai_ else None,
            ma,
        )
        if cho and (cam := _chan(l.bo_nao, l.nguoi, ten_that)):  # đổi quyền trong lúc thẻ đang đợi bấm
            cho, ly_do = False, cam
    else:
        if ma and nhan_ai and canh == "chat" and len(nhan_ai) == 1:  # tự gửi thì nói ra, và để sẵn chỗ đổi ý
            l.goc.ke(
                "nguoi_quen",
                {**await asyncio.to_thread(nguoi_quen.mot, l.bo_nao, l.goc.nguoi["ma"], ung, *next(iter(nhan_ai.items()))), "tu_gui": True},
            )
        return "", tham_so, ma
    if ra_ngoai_ and can_bam and (cho or not luot.con_bam_muon(l, buoc)):
        q = await asyncio.to_thread(canh_giu.da_bam, ma, cho, khoa.che(ket_noi.mo_goi(cong_cu, tham_so)[1], l.bi_mat))
        if cho and q.kieu == "chan":
            return f"CHƯA làm: {q.ly}.", tham_so, ""
        if cho and not l.goc.lan:
            nhan_ai, _ = phep.nguoi_nhan(ten_that, ket_noi.mo_goi(cong_cu, tham_so)[1], kenh)  # người có khi vừa sửa địa chỉ trên thẻ
            await asyncio.to_thread(
                nguoi_quen.da_gui,
                l.bo_nao,
                l.goc.nguoi["ma"],
                ung,
                nhan_ai,
                json.dumps(ket_noi.mo_goi(cong_cu, tham_so)[1], sort_keys=True) != soan,
                ten_ai,
            )
    elif ra_ngoai_ and not can_bam and not cho:
        await asyncio.to_thread(canh_giu.ket_qua, ma, ly_do, loi=True)
    if cho and don:
        l.goc.cho_gui_nhieu = True
    if cho and l.goc.lan and not luon_hoi:
        l.da_duyet.add(buoc)
    if cho and ma:
        l.nguoi_bam.add(ma)
    return ly_do, tham_so, ma if cho else ""


_NHAN = {
    "Read": ("Đọc", "file_path"),
    "Write": ("Ghi", "file_path"),
    "Edit": ("Sửa", "file_path"),
    "NotebookEdit": ("Sửa", "notebook_path"),
    "Bash": ("Chạy lệnh máy", "description"),
    "Glob": ("Tìm tệp", "pattern"),
    "Grep": ("Tìm trong các tệp", "pattern"),
    "WebSearch": ("Tìm trên mạng", "query"),
    "WebFetch": ("Mở trang", "url"),
    "Task": ("Giao việc phụ", "description"),
    "mcp__zero__tim_hoi_thoai_cu": ("Tìm trong hội thoại cũ", "tu_khoa"),
    "mcp__zero__dat_viec": ("Đặt việc theo lịch", "ten"),
    "mcp__zero__xem_viec": ("Xem việc theo lịch", ""),
    "mcp__zero__sua_viec": ("Sửa việc theo lịch", "ten"),
    "mcp__zero__bo_viec": ("Bỏ một việc theo lịch", ""),
    "mcp__zero__read_file": ("Đọc", "path"),
    "mcp__zero__list_files": ("Tìm tệp", "pattern"),
    "mcp__zero__search_files": ("Tìm trong các tệp", "pattern"),
    "mcp__zero__write_file": ("Ghi", "path"),
    "mcp__zero__edit_file": ("Sửa", "path"),
    "mcp__zero__edit_sheet": ("Ghi bảng", "path"),
    "mcp__zero__write_doc": ("Ghi văn bản", "path"),
    "mcp__zero__move_file": ("Dời", "path"),
    "mcp__zero__copy_file": ("Chép", "path"),
    "mcp__zero__change_originals": ("Đổi tài liệu gốc", ""),
    "mcp__zero__delete_file": ("Xoá", "path"),
    "mcp__zero__run": ("Tính toán", "description"),
    "mcp__zero__fetch_url": ("Mở trang", "url"),
    "mcp__zero__sent_log": ("Xem sổ đã gửi", "query"),
    "mcp__zero__old_versions": ("Tìm bản cũ", "name"),
    "mcp__zero__agent": ("Giao việc phụ", "description"),
}
BUOC_AN = {"ToolSearch", "TaskStop", "mcp__zero__hoi_quyen", "mcp__zero__hoi_lai"}


_DUOI = {
    "xlsx": "Excel",
    "xls": "Excel",
    "docx": "Word",
    "pptx": "PowerPoint",
    "csv": "csv",
    "md": "ghi chú",
    "pdf": "PDF",
    "png": "ảnh",
    "jpg": "ảnh",
    "txt": "văn bản",
}


def _tim_tep(mau: str) -> str:
    """Mẫu tìm như "**/*khai tr*.xlsx" thành lời: người đọc không biết dấu sao nghĩa là gì."""
    ten, _, duoi = mau.replace("\\", "/").rsplit("/", 1)[-1].rpartition(".")
    if not ten and not _:
        ten, duoi = duoi, ""
    loai, chu = _DUOI.get(duoi.lower(), ""), " ".join(ten.strip("*").split())
    if re.search(r"[*?{}\[\]]", chu) or any(not re.search(r"[aeiouy\d]", kho.bo_dau(t)) for t in re.findall(r"\w+", chu)):
        chu = ""  # mẫu bỏ trống chữ có dấu, như "đ?nh l??ng": đọc lên không thành tên
    if chu and "*" not in ten and duoi:
        return f"Tìm tệp {chu}.{duoi}"
    return f'Tìm tệp{f" {loai}" if loai else ""} có tên "{chu}"' if chu else f"Xem các tệp {loai} đang có" if loai else "Xem danh sách tệp"


def _tim_chu(mau: str) -> str:
    """Mẫu tìm chữ như "(?i)bạc xỉu|bac xiu" thành lời: chỉ kể cách viết đầu tiên, còn dấu của máy thì thôi."""
    chu = re.sub(r"^\(\?\w+\)", "", mau).split("|")[0].strip().strip("()")
    return (
        f'Tìm "{chu[:60]}" trong các tệp'
        if re.search(r"\w", chu) and not re.search(r"[*?+()\[\]{}\\^$]|\.\B", chu)
        else "Tìm trong các tệp"
    )


_TEN_TEP = re.compile(r"[\"'/]([^\\/\"'`\n<>|:*?]{1,60}\.(?:xlsx|docx|pptx|csv|pdf|html))(?=\\?[\"'])", re.I)


def nhan_soan(cong_cu: str, tho: str) -> str:
    """Nhãn của một bước lúc lời gọi còn đang được viết ra, để người đợi thấy nó dài dần. `tho` là phần tham số đã viết, dạng JSON còn dở. Trống là còn ngắn, giữ nhãn cũ."""
    if cong_cu == "mcp__zero__run" and (m := re.search(r'"description"\s*:\s*("(?:[^"\\]|\\.)*")', tho)):
        return (viec := json.loads(m[1]))[:1].upper() + viec[1:160]
    if cong_cu == "Bash" and len(tho) > 200:
        ten = _TEN_TEP.search(tho)
        return f"Đang chuẩn bị{f' tệp {ten[1].strip()}' if ten else ''}, đã viết {tho.count(chr(92) + 'n') + 1} dòng"
    if len(tho) > 1000:
        return f"{(_NHAN.get(cong_cu) or mang.nhan().get(cong_cu) or ('Chuẩn bị bước kế',))[0]}, đã soạn {len(tho.split())} chữ"
    return ""


def nhan_buoc(bo_nao: str, cong_cu: str, tham_so: dict) -> str:
    """Một câu người đọc được cho một bước."""
    if co := _NHAN.get(cong_cu) or mang.nhan().get(cong_cu):
        viec, truong = co
        gi = str(tham_so.get(truong) or "")
        la_tep = truong in ("tep", "path") or truong.endswith("_path")
        if la_tep and "/_skill/mac-dinh/" in f"/{gi}".replace("\\", "/"):
            return "Xem cách làm tốt nhất"
        if la_tep and Path(gi).name.upper() == "QUY-DINH.MD":
            return f"{'Xem' if viec == 'Đọc' else viec} quy định"
        if la_tep:
            gi = Path(gi).name
        elif truong == "url":
            gi = urlparse(gi).netloc or ", ".join(dict.fromkeys(urlparse(str(u)).netloc for u in tham_so.get("urls") or []))
        if cong_cu in ("Glob", "mcp__zero__list_files"):
            return _tim_tep(gi)
        if cong_cu in ("Grep", "mcp__zero__search_files"):
            return _tim_chu(gi)
        if cong_cu in ("Bash", "mcp__zero__run", "mcp__zero__agent"):
            return gi[:1].upper() + gi[1:160] if gi else viec if tham_so else "Đang chuẩn bị"
        return f"{viec} {gi[:120]}".strip() if la_tep else f"{viec}: {gi[:120]}" if gi else viec
    if cong_cu.startswith("mcp__"):
        v = ket_noi.tra_cong_cu(bo_nao, cong_cu)
        return f"{v.ung_dung}: {'tìm việc' if v.ten == kho_ung_dung.TIM else ten_viec(v.ten, v.mo_ta)}"
    return cong_cu
