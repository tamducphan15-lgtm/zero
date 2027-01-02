"""Hỏi lại bằng nút khi lời giao hiểu được hai cách, và nhận tin của từng bước để chặn lặp, rút gọn kết quả dài."""

import mcp.types as mt
from fastapi import APIRouter, Body

from .. import luot, mang, vong
from ..loi import Loi

router = APIRouter()
CONG_CU = [
    mt.Tool(
        name="hoi_lai",
        description=(
            "Hỏi người dùng MỘT câu có nút bấm, rồi dừng lượt để đợi họ chọn. Chỉ dùng khi đủ cả ba: câu giao hiểu được từ hai cách trở lên, chọn sai thì hại (gửi nhầm người, sửa nhầm tệp, huỷ nhầm, "
            "phải làm lại cả việc), và đã tra bằng công cụ mà vẫn không rõ. Không hỏi về văn phong, độ dài, định dạng, tên tệp, hay để xin phép làm tiếp."
        ),
        inputSchema={
            "type": "object",
            "required": ["cau", "lua_chon"],
            "properties": {
                "cau": {"type": "string", "description": "Một câu hỏi ngắn, đọc riêng vẫn hiểu."},
                "lua_chon": {
                    "type": "array",
                    "minItems": 2,
                    "maxItems": 4,
                    "items": {"type": "string"},
                    "description": "Hai tới bốn câu trả lời khác hẳn nhau, vài chữ mỗi câu, đủ để phân biệt (tên kèm số cuối điện thoại, tên tệp). Cách hiểu hợp lý nhất đứng đầu.",
                },
            },
        },
    ),
]
for c in CONG_CU:
    c.meta = {"anthropic/alwaysLoad": True}


async def goi(l: "luot.Luot", ten: str, a: dict) -> str:
    return _hoi(l, a)


# ---------- hỏi lại ----------
def _hoi(l: "luot.Luot", a: dict) -> str:
    if l.nen:
        return "Lúc này không có ai để trả lời. Làm theo cách hiểu hợp lý nhất, và nói rõ trong câu trả lời: đã hiểu thế nào, còn cách hiểu nào khác. Việc làm sai thì không sửa lại được thì để đó, nói rõ là chưa làm và cần biết gì."
    if "hoi" in l.vet.get("mang", {}):
        raise Loi("Đã hỏi một câu rồi, mỗi lượt chỉ hỏi một câu.", "Dừng ở đây, đợi người dùng trả lời.")
    chon = list(dict.fromkeys(c.strip()[:80] for c in a["lua_chon"] if c.strip()))
    if not 2 <= len(chon) <= 4 or not a["cau"].strip():
        raise Loi("Cần một câu hỏi và hai tới bốn lựa chọn khác nhau.")
    l.ke("hoi", {"cau": a["cau"].strip(), "chon": chon})
    return "Các nút đã hiện dưới câu trả lời. Giờ viết đúng câu hỏi đó, kèm phần đã làm được nếu có, rồi dừng. Đừng kể lại các lựa chọn, đừng làm tiếp phần đang hỏi."


# ---------- trước khi giao ----------
async def truoc_giao(l: "luot.Luot") -> None:
    """Câu hỏi luôn nằm trong chữ, để gõ trả lời được, tìm lại được, và Telegram cũng thấy."""
    if (hoi := l.vet.get("mang", {}).get("hoi")) and hoi["cau"] not in l.chu:
        l.chu = f"{l.chu.strip()}\n\n{hoi['cau']}".strip()


def sau_luot(l: "luot.Luot", trang_thai: str) -> None:
    vong.don(l)


# ---------- Claude Code báo từng bước vừa chạy ----------
@router.post("/api/moc/{chia}")
def sau_buoc(chia: str, d: dict = Body()):
    """Chạy trước khi model thấy kết quả, nên thay được kết quả và kèm được lời nhắc."""
    l, kieu, ma, ten = luot.theo_chia(chia), d.get("hook_event_name"), d.get("tool_use_id", ""), d.get("tool_name", "")
    if not l:
        return {}
    kq = d.get("error", "") if kieu == "PostToolUseFailure" else d.get("tool_response")
    khoi = kq.get("content") if isinstance(kq, dict) else kq
    if isinstance(khoi, list) and all(isinstance(k, dict) and k.get("type") == "text" for k in khoi):
        khoi = "\n".join(k["text"] for k in khoi)
    chu, ra = khoi if isinstance(khoi, str) else str(kq), {}
    lan = vong.dem(l, ma, ten, d.get("tool_input") or {}, chu, kieu != "PostToolUse", d.get("duration_ms") or 0)
    if ten.startswith("mcp__") and kieu == "PostToolUse" and isinstance(khoi, str) and (ngan := vong.rut_gon(l, ten, chu)):
        ra["updatedToolOutput"] = [{"type": "text", "text": ngan}]
    if nhac := vong.loi_nhac(lan) + mang.nhac_buoc(l):
        ra["additionalContext"] = nhac
    return {"hookSpecificOutput": {"hookEventName": kieu, **ra}} if ra else {}
