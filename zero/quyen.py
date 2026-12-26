"""Một chỗ quyết công cụ nào chạy luôn, công cụ nào hỏi trước, công cụ nào không được."""
import asyncio
import json
import os
import re
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

from . import ket_noi, kho, khoa, kho_git, luot, mang, nguoi_ngoai, sinh_tep, theo_lich
from .mang import bang_viec
from .nguoi import co_may

HOI_TRUOC = re.compile(r"\b(delete|remove|purge|destroy|pay|transfer|refund|charge|xoa|chi tien|chuyen tien|hoan tien)\b")
CHI_DOC = re.compile(r"^(get|list|search|read|find|fetch|query|describe|count|lay|xem|tim|doc|liet ke|dem)\b")
LAM_THAT = re.compile(r"\b(send|create|update|post|publish|write|reply|forward|add|insert|edit|book|cancel|invite|"
                      r"gui|dang|tao|sua|them|dat|huy|tra loi|moi)\b")
# Lệnh máy điều khiển cửa sổ hoặc gửi đi: lượt chạy thử không được làm, việc theo lịch thì hiện thẻ, vì lúc đó không ai đang ra lệnh.
# Cờ -d, -F chỉ là gửi đi khi đứng sau curl hay gh: `[ -f tệp ]`, `cut -d ,` là lệnh xem
_LOAI_LENH = (("điều khiển một cửa sổ trên máy", r"uiautomation|pyautogui|pywinauto|sendkeys|win32gui|playwright"), ("mở một chương trình trên máy", r"\bstart\b"),
              ("gửi dữ liệu ra ngoài máy", r"smtplib|websocket|\bgit push\b|(?:-X|--request|-Method)\s*\W?(?:POST|PUT|PATCH|DELETE)|\.(?:post|put|patch|delete)\(|"
                                          r"\s--data\S*\s|curl\b[\s\S]*\s(?-i:-d|-F)\s|\bgh\b[\s\S]*\s(?:-d|-F)\s"))
LENH_LAM_THAT = re.compile("|".join(m for _, m in _LOAI_LENH), re.I)
# Chỉ xem: mọi đoạn của lệnh đều bắt đầu bằng một tên ở đây, không cái nào tự chạy được chương trình khác
_CHI_XEM = re.compile(r"(?:(?:if|then|else|elif|do|while|until|!)\s+)*(?:(?:cd|ls|dir|cat|head|tail|wc|grep|pwd|echo|printf|stat|du|df|date|basename|dirname|test|\[\[?|cut|tr|uniq|sort|diff|cmp|true|false)(?:\s.*)?|"
                      r"for \w+ in\s.*|then|else|do|fi|done)")
CHAY_THU = "Đang chạy thử để chấm bài học nên không làm thật. Cứ trả lời như thể việc này sẽ được làm."
# Việc ở mức Chỉ đọc: công cụ của Zero chỉ được dùng những cái không ghi gì, và những cái nói chuyện với người hay với chính lượt này. Công cụ mới không có tên ở đây thì bị chặn, trừ khi tên nói rõ là đọc
DOC_DUOC = {"tra_tri_nho", "mo_cach_lam", "mo_ky_nang", "hoi_quyen", "xin_phep", "hoi_lai", "ghi_yeu_cau", "danh_dau", "doi", "nho_chuyen_gia", "theo_chuyen_gia", "chia_muc", "xong_muc", "lam_tiep", "hoi_bo_nao_khac", "neu_goi_y", "doc_youtube"}
CAM_GHI = "Việc này ở mức Chỉ đọc nên thao tác đó bị chặn, CHƯA làm gì. Đừng tìm đường khác. Trong câu trả lời nói rõ phần nào chưa làm được vì việc này chỉ được đọc, và để sẵn nội dung cho người dùng tự quyết."
_MUC = ("doc", "de_xuat", "toan_quyen")
_XOA = re.compile(r"(?:^|[\s;&|(`\"'])(?:rm|rmdir|rd|del|erase|unlink|shred|remove-item|ri|format)\s|rmtree\(|os\.remove\(|\.unlink\(|\s-delete\b", re.I)
_NGOAI = re.compile(r"[a-z]:[\\/]|(?:^|[\s\"'=(])/[a-z]|~|\$\{?(?:home|userprofile|env:)|%\w+%|\.\.|path\.home", re.I)


def tach_tu(ten: str) -> str:
    """'deleteOrder', 'chi_tien' thành các từ rời, không dấu."""
    return re.sub(r"[^a-z0-9]+", " ", kho.bo_dau(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", ten))).strip()


def nen_hoi_truoc(ten: str, mo_ta: str, chi_doc: bool | None, pha_huy: bool | None) -> bool:
    if pha_huy and not chi_doc:
        return True
    tu = tach_tu(ten)
    if chi_doc or (CHI_DOC.match(tu) and not HOI_TRUOC.search(tu)):
        return False
    return bool(HOI_TRUOC.search(tu + " . " + kho.bo_dau(mo_ta)))


def xoa_ngoai(lenh: str, cwd: Path) -> bool:
    """Lệnh máy xoá hẳn thứ ở ngoài thư mục làm việc và thư mục tạm."""
    if not _XOA.search(lenh):
        return False
    con = lenh.replace("\\\\", "\\").replace("\\", "/")
    for trong in (str(cwd), tempfile.gettempdir(), os.environ.get("TEMP", "")):
        duong = trong.replace("\\", "/")
        for dang in (duong, f"/{duong[0]}{duong[2:]}") if duong[1:2] == ":" else ():
            con = re.sub(re.escape(dang) + r"(?=[/\s\"']|$)", "TRONG", con, flags=re.I)
    con = re.sub(r"\$\{?(TEMP|TMP|env:TEMP)\}?|%TEMP%|/tmp(?=[/\s\"']|$)|/dev/null|[\w.+-]+://\S+", "TRONG", con, flags=re.I)
    return bool(_NGOAI.search(con))


def lam_that(ten: str, mo_ta: str = "") -> bool:
    """Công cụ của ứng dụng làm đổi thứ gì đó: gửi, đăng, tạo, sửa, xoá. Tên không nói gì thì xem chữ đầu của mô tả."""
    tu = tach_tu(ten)
    return not CHI_DOC.match(tu) and bool(LAM_THAT.search(tu) or HOI_TRUOC.search(tu) or LAM_THAT.match(kho.bo_dau(mo_ta).strip()))


def chi_xem(lenh: str) -> bool:
    """Lệnh máy chỉ xem thư mục, đọc tệp. Có ghi ra tệp, có lệnh lồng trong lệnh hay có tên lạ thì không chắc, coi như không phải."""
    lenh = re.sub(r"\d?>\s*(?:&\d|/dev/null)", " ", lenh)
    return bool(lenh.strip()) and not re.search(r"[<>`]|\$\(", lenh) and all(_CHI_XEM.fullmatch(d.strip()) for d in re.split(r"[;|&\n]+", lenh) if d.strip())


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
_LENH_DOC = re.compile(r"git (?:status|log|diff|show|blame|remote -v|rev-parse)(?:\s.*)?|find\s(?!.*\s-(?:delete|exec|execdir|ok|okdir|fprint\w*|fls)\b).*|jq\s.*|rg\s.*|sed -n\s(?!.*(?:\s-\w*i|\bw\s)).*|"
                       r"(?:get-content|get-childitem|select-string|get-item|gc|gci)\s.*|python3? -c [\"']print\([\d\s+*/().,%-]*\)[\"']", re.I)
_LENH_GHI = re.compile(r"\bsort\b.*\s(?:-\w*o|--output)\b|\buniq\s+(?:-\S+\s+)*[^-\s|;&]\S*\s+[^-\s|;&]")
_TU_DOC = frozenset("get list search read find fetch query describe count lookup view show retrieve lay xem tim doc dem".split())
_TU_DOI = frozenset("""replace archive run execute exec submit share upload merge start stop pause resume confirm place make trash respond click set move copy approve reject assign close open enable disable mark apply import sync upsert
    save checkout buy fill launch deploy trigger""".split())


def _lenh_chi_doc(lenh: str) -> bool:
    if _LENH_GHI.search(lenh):
        return False
    lenh = re.sub(r"\d?>\s*(?:&\d|/dev/null)", " ", lenh)
    return chi_xem(lenh) or bool(lenh.strip()) and not re.search(r"[<>`]|\$\(", lenh) and all(_CHI_XEM.fullmatch(d.strip()) or _LENH_DOC.fullmatch(d.strip()) for d in re.split(r"[;|&\n]+", lenh) if d.strip())


def _ten_chi_doc(ten: str) -> bool:
    """`notion-search`, `GMAIL_FETCH_EMAILS` là đọc dù tên hãng đứng trước. Có thêm một chữ làm đổi thứ gì (`find_and_update`) hay chỉ trơ một chữ query thì không chắc."""
    tu = tach_tu(ten).split()
    return bool(_TU_DOC & set(tu[:3])) and tu != ["query"] and "sql" not in tu and not _TU_DOI & set(tu) and not LAM_THAT.search(" ".join(tu)) and not HOI_TRUOC.search(" ".join(tu))


def ra_ngoai(bo_nao: str, b: dict) -> bool:
    """Bước đã ghi trong sổ này có gửi hay đổi thứ gì ở ngoài thư mục làm việc không."""
    if b["ten"] == "Bash":
        return bool(lenh_lam_that(str(b["tham_so"].get("command", "")), kho.thu_muc_tep(bo_nao)))
    if not b["ten"].startswith("mcp__") or b["ten"].startswith("mcp__zero__"):
        return False
    _, ten, luon_hoi, mo_ta = ket_noi.tra_cong_cu(bo_nao, b["ten"])
    return bool(luon_hoi) or lam_that(ten, mo_ta)


def co_hau_qua(bo_nao: str, b: dict) -> bool:
    """Bước đã ghi trong sổ này có để lại gì không: ghi tệp, gửi ra ngoài, đặt việc, ghi sổ của Zero. Làm lại nó là thành hai lần.
    Khác với lúc xin phép ở `hoi_quyen`: chỉ thứ chắc là để xem mới coi là không, vì hỏi thừa một câu nhẹ hơn gửi hai lá thư."""
    ten, ts = b["ten"], b["tham_so"]
    if ten in sinh_tep.GHI:
        return bool(ts)  # trống là lời gọi chưa viết xong thì lượt dừng, chưa chạy
    if ten == "Bash":
        return bool(ts) and not _lenh_chi_doc(str(ts.get("command", "")))
    if ten == "mcp__zero__nho_dieu":
        return False  # lời dặn cho lần làm lại đã kể điều này là xong rồi, không đáng dừng lại để hỏi
    if ten.startswith("mcp__zero__"):
        return zero_ghi(ten.removeprefix("mcp__zero__"), ts)
    if not ten.startswith("mcp__"):
        return False
    _, ten, luon_hoi, _ = ket_noi.tra_cong_cu(bo_nao, ten)
    return bool(luon_hoi) or not _ten_chi_doc(ten)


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


_LAM_LAI = re.compile(r"\b(?:gui|lam|xuat|dang|chuyen|goi|tao) lai\b|\blan nua\b|\bthem (?:mot )?(?:lan|ban|cai)\b")


def vua_lam(l: "luot.Luot", cong_cu: str, tham_so: dict, buoc: str | None) -> bool:
    """Lời gọi y hệt đã chạy trong lượt này, hay trong cuộc này chưa tới một giờ trước. Gửi hai lá thư, xuất hai hoá đơn giống nhau hầu như luôn là nhầm: model quên, hay máy tắt ngang rồi làm lại."""
    if l.goc.hoi and _LAM_LAI.search(kho.bo_dau(l.goc.hoi.get("chu") or "").lower()):
        return False
    cu = [b for m in (l, l.goc) for ma, b in m.buoc.items() if ma != buoc]
    if l.hoi_thoai and not l.goc.lan:
        tu = (datetime.now().astimezone() - timedelta(hours=1)).isoformat(timespec="seconds")
        cu += [b for h in kho.doc(l.bo_nao, "SELECT cac_buoc FROM tin WHERE hoi_thoai=? AND vai='zero' AND luc>=?", l.hoi_thoai, tu) for b in json.loads(h["cac_buoc"]) if b.get("ma") != buoc]
    y_het = khoa.che(luot._cat(tham_so), l.bi_mat)
    return any(b["ten"] == cong_cu and b["tham_so"] == y_het and b["trang_thai"] == "xong" for b in cu)


async def hoi_quyen(l: "luot.Luot", cong_cu: str, tham_so: dict, buoc: str | None = None) -> tuple[str, dict]:
    """Trả về (lý do không cho chạy, trống là cho; tham số được chạy)."""
    ten_that, ts_that = ket_noi.mo_goi(cong_cu, tham_so)
    doc = muc(l) == "doc"
    if doc and cong_cu in ("Write", "Edit", "NotebookEdit", "Bash"):
        return CAM_GHI, tham_so
    if cong_cu.startswith("mcp__"):
        ten_ung_dung, ten, luon_hoi, mo_ta = ket_noi.tra_cong_cu(l.bo_nao, ten_that)
        that = lam_that(ten, mo_ta)
        nhan = f"{ten_ung_dung}: {tach_tu(ten)}" + (f" ({re.split(r'[.\n]', mo_ta)[0][:120]})" if mo_ta else "")
    elif co_may(l.nguoi):
        lenh = tham_so.get("command", "") if cong_cu == "Bash" else ""
        gop = kho_git.vao_ban_chinh(lenh, l.cwd)
        that, luon_hoi = lenh_lam_that(lenh, l.cwd), gop or xoa_ngoai(lenh, l.cwd)
        nhan = "Zero muốn gộp hay đẩy thẳng vào bản chính của kho mã" if gop else "Zero muốn xoá thứ nằm ngoài thư mục làm việc" if luon_hoi else f"Zero muốn {that}: {tham_so.get('description') or 'lần này Zero không ghi rõ để làm gì, mở lệnh máy ra xem trước khi bấm'}"
    else:
        duong = tham_so.get("file_path") or tham_so.get("path") or tham_so.get("notebook_path")
        if cong_cu in ("Read", "Write", "Edit", "Glob", "Grep") and duong and kho.that(l.cwd / duong).is_relative_to(l.cwd):
            return "", tham_so
        if cong_cu in ("Read", "Grep") and duong and _ket_qua_cua(l, duong):
            return "", tham_so
        return "Lượt này không được chạy lệnh máy và không đọc, ghi ra ngoài thư mục làm việc. Nói rõ điều đó với người dùng.", tham_so
    if l.thu and (that or cong_cu.startswith("mcp__") and luon_hoi):
        return CHAY_THU, tham_so
    if doc and (that or luon_hoi):
        return CAM_GHI, tham_so
    can_the = luon_hoi or that and (muc(l) == "de_xuat" or l.goc.nen and not l.goc.lan or bool(l.goc.lan) and theo_lich.phai_bam(l.bo_nao, l.goc.lan, None if cong_cu == "Bash" else ts_that))
    if cong_cu.startswith("mcp__"):
        gui_di = that and not nguoi_ngoai.la_doc(ten, mo_ta)
    else:
        ten, gui_di = that, that == _LOAI_LENH[-1][0]
    if gui_di and not can_the and not l.goc.lan and (vi_sao := await asyncio.to_thread(nguoi_ngoai.can_hoi, l, cong_cu, ten, ts_that)):
        can_the, nhan = True, f"{vi_sao}. {nhan}"
    if that and not can_the and cong_cu.startswith("mcp__") and not nguoi_ngoai.la_doc(ten, mo_ta) and await asyncio.to_thread(vua_lam, l, cong_cu, tham_so, buoc):
        can_the, nhan = True, f"Việc y hệt này vừa làm xong rồi. Có làm thêm một lần nữa không? {nhan}"
    if don := that and not can_the and bang_viec.don_dap(l):
        can_the, nhan = True, f"Việc này đã gửi hay sửa {bang_viec.GUI_NHIEU} lần trong {bang_viec.GUI_TRONG // 60} phút. Có cho làm tiếp không? Lần kế tiếp: {nhan}"
    if (can_the or cong_cu.startswith("mcp__")) and (duyet := luot.dung_the(l, cong_cu, buoc)) is not None:
        cho, ly_do, tham_so = True, "", duyet
    elif can_the:
        cho, ly_do = await luot.hien_the(l, nhan, cong_cu, tham_so, buoc)
    else:
        return "", tham_so
    if cho and don:
        l.goc.cho_gui_nhieu = True
    if cho and l.goc.lan and not luon_hoi:
        l.da_duyet.add(buoc)
    return ly_do, tham_so


_NHAN = {
    "Read": ("Đọc", "file_path"), "Write": ("Ghi", "file_path"), "Edit": ("Sửa", "file_path"), "NotebookEdit": ("Sửa", "notebook_path"),
    "Bash": ("Chạy lệnh máy", "description"), "Glob": ("Tìm tệp", "pattern"), "Grep": ("Tìm trong các tệp", "pattern"),
    "WebSearch": ("Tìm trên mạng", "query"), "WebFetch": ("Mở trang", "url"), "Task": ("Giao việc phụ", "description"),
    "mcp__zero__luu_cach_lam": ("Lưu cách làm", "ten"),
    "mcp__zero__chia_muc": ("Chia mục", "ten"), "mcp__zero__lam_tiep": ("Làm tiếp việc đang dừng", ""),
    "mcp__zero__doc_tep": ("Đọc", "tep"), "mcp__zero__ghi_bang": ("Ghi bảng", "tep"), "mcp__zero__ghi_van_ban": ("Ghi văn bản", "tep"),
    "mcp__zero__nho_bai_hoc": ("Ghi nhớ", "dung_la"), "mcp__zero__bo_bai_hoc": ("Tắt một bài học", ""),
    "mcp__zero__tim_hoi_thoai_cu": ("Tìm trong hội thoại cũ", "tu_khoa"), "mcp__zero__dat_viec": ("Đặt việc theo lịch", "ten"),
    "mcp__zero__xem_viec": ("Xem việc theo lịch", ""), "mcp__zero__sua_viec": ("Sửa việc theo lịch", "ten"), "mcp__zero__bo_viec": ("Bỏ một việc theo lịch", ""),
}
BUOC_AN = {"ToolSearch", "TaskStop", "mcp__zero__hoi_quyen", "mcp__zero__xin_phep", "mcp__zero__xong_muc", "mcp__zero__hoi_lai", "mcp__zero__ghi_yeu_cau", "mcp__zero__danh_dau", "mcp__zero__giao_lai"}


_DUOI = {"xlsx": "Excel", "xls": "Excel", "docx": "Word", "pptx": "PowerPoint", "csv": "csv", "md": "ghi chú", "pdf": "PDF", "png": "ảnh", "jpg": "ảnh", "txt": "văn bản"}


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
    return f"Tìm tệp{f' {loai}' if loai else ''} có tên \"{chu}\"" if chu else f"Xem các tệp {loai} đang có" if loai else "Xem danh sách tệp"


def _tim_chu(mau: str) -> str:
    """Mẫu tìm chữ như "(?i)bạc xỉu|bac xiu" thành lời: chỉ kể cách viết đầu tiên, còn dấu của máy thì thôi."""
    chu = re.sub(r"^\(\?\w+\)", "", mau).split("|")[0].strip().strip("()")
    return f'Tìm "{chu[:60]}" trong các tệp' if re.search(r"\w", chu) and not re.search(r"[*?+()\[\]{}\\^$]|\.\B", chu) else "Tìm trong các tệp"


_TEN_TEP = re.compile(r"[\"'/]([^\\/\"'`\n<>|:*?]{1,60}\.(?:xlsx|docx|pptx|csv|pdf|html))(?=\\?[\"'])", re.I)


def nhan_soan(cong_cu: str, tho: str) -> str:
    """Nhãn của một bước lúc lời gọi còn đang được viết ra, để người đợi thấy nó dài dần. `tho` là phần tham số đã viết, dạng JSON còn dở. Trống là còn ngắn, giữ nhãn cũ."""
    if cong_cu == "Bash" and len(tho) > 200:
        ten = _TEN_TEP.search(tho)
        return f"Đang chuẩn bị{f' tệp {ten[1].strip()}' if ten else ''}, đã viết {tho.count(chr(92) + 'n') + 1} dòng"
    if len(tho) > 1000:
        return f"{(_NHAN.get(cong_cu) or mang.nhan().get(cong_cu) or ('Chuẩn bị bước kế',))[0]}, đã soạn {len(tho.split())} chữ"
    return ""


def nhan_buoc(bo_nao: str, cong_cu: str, tham_so: dict) -> str:
    """Một câu người đọc được cho một bước."""
    if cong_cu == "mcp__zero__mo_cach_lam":
        c = kho.mot(bo_nao, "SELECT ten FROM cach_lam WHERE ma=?", str(tham_so.get("ma")))
        return f"Theo cách làm: {c['ten']}" if c else "Mở cách làm sẵn"
    if cong_cu == "mcp__zero__mo_ky_nang":
        k = kho.mot(bo_nao, "SELECT b.ten FROM ky_nang k JOIN ky_nang_ban b ON b.ky_nang=k.ma AND b.so=k.ban WHERE k.ma=?", str(tham_so.get("ma", "")).strip().strip("[]"))
        return f"Mở kỹ năng: {k['ten']}" if k else "Mở kỹ năng"
    if co := _NHAN.get(cong_cu) or mang.nhan().get(cong_cu):
        viec, truong = co
        gi = str(tham_so.get(truong) or "")
        la_tep = truong == "tep" or truong.endswith("_path")
        if la_tep:
            gi = Path(gi).name
        elif truong == "url":
            gi = urlparse(gi).netloc
        if cong_cu == "Glob":
            return _tim_tep(gi)
        if cong_cu == "Grep":
            return _tim_chu(gi)
        if cong_cu == "Bash":
            return gi[:1].upper() + gi[1:160] if gi else viec if tham_so else "Đang chuẩn bị"
        return f"{viec} {gi[:120]}".strip() if la_tep else f"{viec}: {gi[:120]}" if gi else viec
    if cong_cu.startswith("mcp__"):
        ten_ung_dung, ten, *_ = ket_noi.tra_cong_cu(bo_nao, cong_cu)
        return f"{ten_ung_dung}: {'tìm việc' if ten == ket_noi.TIM else tach_tu(ten)}"
    return cong_cu
