"""Một chỗ quyết công cụ nào chạy luôn, công cụ nào hỏi trước, công cụ nào không được."""
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from . import ket_noi, kho, luot

HOI_TRUOC = re.compile(r"\b(delete|remove|purge|destroy|pay|transfer|refund|charge|xoa|chi tien|chuyen tien|hoan tien)\b")
CHI_DOC = re.compile(r"^(get|list|search|read|find|fetch|query|describe|count|lay|xem|tim|doc|liet ke|dem)\b")
LAM_THAT = re.compile(r"\b(send|create|update|post|publish|write|reply|forward|add|insert|edit|book|cancel|invite|"
                      r"gui|dang|tao|sua|them|dat|huy|tra loi|moi)\b")
# Lệnh máy điều khiển cửa sổ hoặc gửi đi: lượt chạy thử không được làm, vì nó hỏi lại câu cũ chứ không ai ra lệnh lần nữa
LENH_LAM_THAT = re.compile(r"uiautomation|pyautogui|pywinauto|sendkeys|win32gui|smtplib|playwright|websocket|\bgit push\b|\bstart\b|"
                           r"(?:-X|--request|-Method)\s*\W?(?:POST|PUT|PATCH|DELETE)|\.(?:post|put|patch|delete)\(|\s(?:-d|--data\S*|-F)\s", re.I)
CHAY_THU = "Đang chạy thử để chấm bài học nên không làm thật. Cứ trả lời như thể việc này sẽ được làm."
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


async def hoi_quyen(l: "luot.Luot", cong_cu: str, tham_so: dict, buoc: str | None = None) -> tuple[bool, str]:
    if cong_cu.startswith("mcp__"):
        ten_ung_dung, ten, hoi_truoc, mo_ta = ket_noi.tra_cong_cu(l.bo_nao, cong_cu)
        if l.thu and (hoi_truoc or LAM_THAT.search(tach_tu(ten))):
            return False, CHAY_THU
        if not hoi_truoc:
            return True, ""
        return await luot.hien_the(l, f"{ten_ung_dung}: {tach_tu(ten)}" + (f" ({re.split(r'[.\n]', mo_ta)[0][:120]})" if mo_ta else ""), cong_cu, tham_so, buoc)
    if l.nguoi["la_chu"]:
        lenh = tham_so.get("command", "") if cong_cu == "Bash" else ""
        if l.thu and LENH_LAM_THAT.search(lenh):
            return False, CHAY_THU
        if not xoa_ngoai(lenh, l.cwd):
            return True, ""
        return await luot.hien_the(l, "Zero muốn xoá thứ nằm ngoài thư mục làm việc", cong_cu, tham_so, buoc)
    duong = tham_so.get("file_path") or tham_so.get("path") or tham_so.get("notebook_path")
    if cong_cu in ("Read", "Write", "Edit", "Glob", "Grep") and duong and (l.cwd / duong).resolve().is_relative_to(l.cwd):
        return True, ""
    return False, "Lượt này không được chạy lệnh máy và không đọc, ghi ra ngoài thư mục làm việc. Nói rõ điều đó với người dùng."


_NHAN = {
    "Read": ("Đọc", "file_path"), "Write": ("Ghi", "file_path"), "Edit": ("Sửa", "file_path"), "NotebookEdit": ("Sửa", "notebook_path"),
    "Bash": ("Chạy lệnh máy", "description"), "Glob": ("Tìm tệp", "pattern"), "Grep": ("Tìm chữ trong tệp", "pattern"),
    "WebSearch": ("Tìm trên mạng", "query"), "WebFetch": ("Mở trang", "url"), "Task": ("Giao việc phụ", "description"),
    "mcp__zero__nho_bai_hoc": ("Ghi nhớ", "dung_la"), "mcp__zero__bo_bai_hoc": ("Tắt một bài học", ""),
    "mcp__zero__tim_hoi_thoai_cu": ("Tìm trong hội thoại cũ", "tu_khoa"),
}
BUOC_AN = {"ToolSearch", "TaskStop", "mcp__zero__hoi_quyen", "mcp__zero__xin_phep"}


def nhan_buoc(bo_nao: str, cong_cu: str, tham_so: dict) -> str:
    """Một câu người đọc được cho một bước."""
    if cong_cu in _NHAN:
        viec, truong = _NHAN[cong_cu]
        gi = str(tham_so.get(truong) or "")
        if truong.endswith("_path"):
            gi = Path(gi).name
        elif truong == "url":
            gi = urlparse(gi).netloc
        if cong_cu == "Bash" and gi:
            return gi[:1].upper() + gi[1:160]
        return f"{viec} {gi[:120]}".strip() if truong.endswith("_path") else f"{viec}: {gi[:120]}" if gi else viec
    if cong_cu.startswith("mcp__"):
        ten_ung_dung, ten, *_ = ket_noi.tra_cong_cu(bo_nao, cong_cu)
        return f"{ten_ung_dung}: {tach_tu(ten)}"
    return cong_cu
