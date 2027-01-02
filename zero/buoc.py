"""Đọc một bước đã chạy: có hỏng không, có làm đổi thứ gì không. Đọc bằng code, không hỏi model."""

import json
import re

_LENH_GHI = re.compile(
    r"(?<![0-9&])>{1,2}\s*(?!&|/dev/null|nul\b)|\b(?:mv|cp|rm|mkdir|touch|tee|del|move|copy|git\s+(?:commit|push|add))\s|sed\s+-i|"
    r"\.(?:save|savefig|to_\w+|write\w*|unlink|rename|mkdir)\(|open\([^)]*['\"][wax]b?\+?['\"]",
    re.I,
)
_BAO_LOI = re.compile(
    r"^\W*(?:error|lỗi|failed|failure|[45]\d\d [A-Z]\w+)\b|\"(?:ok|success|delivered|sent)\"\s*:\s*false|\"error\"\s*:\s*[\"{]\s*[^\s\"}]",
    re.I,
)
_LOI_TAM = re.compile(r"time ?out|timed out|quá (?:hạn|lâu)|\b(?:429|500|502|503|504)\b|rate limit|temporar|econn|connection", re.I)
FILE_TOOL = {"Write", "Edit", "NotebookEdit"} | {
    f"mcp__zero__{t}"
    for t in ("write_file", "edit_file", "edit_sheet", "write_doc", "move_file", "copy_file", "change_originals", "delete_file")
}


def mo_goi(kq: str) -> str:
    """Nhiều máy chủ MCP gói kết quả thành {"result": "..."}: lấy phần ruột."""
    try:
        d = json.loads(kq) if kq.startswith('{"result":') else None
    except ValueError:
        return kq
    return d["result"] if d and len(d) == 1 and isinstance(d["result"], str) else kq


def hong(b: dict) -> bool:
    """Bước không làm được việc: báo lỗi thẳng, bị từ chối, hoặc báo xong mà kết quả là một câu lỗi."""
    if b["trang_thai"] != "xong":
        return True
    kq = str(b["ket_qua"])
    return len(kq) < 600 and "maximum allowed" not in kq and bool(_BAO_LOI.search(kq))


def la_ghi(b: dict) -> bool:
    """Bước làm đổi thứ gì đó: ghi tệp, gửi, tạo, xoá."""
    from . import mang, quyen  # quyen cần vong, vong cần tệp này

    ten = b["ten"]
    if ten in FILE_TOOL or ten in mang.ghi():
        return True
    if ten == "mcp__zero__run":
        return "\nĐã lưu: " in str(b.get("ket_qua"))
    if ten == "Bash":
        lenh = str(b["tham_so"].get("command", ""))
        return bool(_LENH_GHI.search(lenh) or quyen.LENH_LAM_THAT.search(lenh))
    if ten.startswith("mcp__") and not ten.startswith("mcp__zero__"):
        return quyen.lam_that(ten.split("__", 2)[2])
    return False


def da_lam_lai(b: dict, sau: list[dict]) -> bool:
    """Bước hỏng này đã được làm lại bằng một bước sau nó. `sau`: các bước sau, không kể bước hỏng."""
    if b["ten"].startswith("mcp__"):
        cung_app = [s for s in sau if s["ten"].rsplit("__", 1)[0] == b["ten"].rsplit("__", 1)[0]]
        if _LOI_TAM.search(str(b["ket_qua"])):  # hỏng tạm thời: gọi được với tham số khác chưa phải là làm lại phần này
            return any(s["ten"] != b["ten"] or s["tham_so"] == b["tham_so"] for s in cung_app)
        return any(s["ten"] == b["ten"] or not la_ghi(b) for s in cung_app)
    return any(la_ghi(s) for s in sau) if la_ghi(b) else bool(sau)
