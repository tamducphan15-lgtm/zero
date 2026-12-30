"""Mọi việc dùng AI đi một đường: lượt chạy trong thư mục trợ lý, có lớp canh. Chỗ nào gọi model mà không qua đó thì phải kê tên ở đây kèm lý do."""
import ast
from pathlib import Path

ZERO = Path(__file__).parent.parent / "zero"
GOI = {"chay", "hoi_json", "hoi_json_may", "lenh_claude", "_json_claude", "_mo", "chay_voi_hop"}  # các cửa ra model
MAY = {"dong_co.py", "dc_api.py", "dc_codex.py"}  # chính phần nói chuyện với từng máy
DUOC = {
    "luot.py:_nghe_tiep": "lượt của người nhờ, việc hẹn giờ, sự kiện, phần việc giao",
    "luot_khach.py:chay": "lượt chỉ đọc soạn câu cho khách, trong thư mục trợ lý",
    "mang/lenh.py:gon": "giao diện: nén ngữ cảnh khi người dùng gõ /gon",
    "mang/tro_chuyen.py:goi_y": "giao diện: gợi ý câu nhắn kế",
    "mang/tro_chuyen.py:_dat_ten": "giao diện: đặt tên cuộc trò chuyện",
    "dich_nghi.py:_chay": "giao diện: dịch dòng nghĩ sang tiếng Việt trong lúc người dùng đợi",
    "mang/model.py:goi_cong_cu": "thử một model vừa nối có gọi được công cụ không, câu hỏi cố định",
    "mang/model.py:tra_json": "thử một model vừa nối có trả lời đúng khuôn không, câu hỏi cố định",
    "mang/model.py:_claude_mac_dinh": "hỏi Claude Code đang để model nào, không gửi câu nào",
    "mang/claude_vao.py:_lam": "đăng nhập Claude",
}


def _cho_goi() -> set[str]:
    ra = set()
    for p in ZERO.rglob("*.py"):
        ten = p.relative_to(ZERO).as_posix()
        if ten in MAY:
            continue

        def di(nut, ham: str, ten=ten) -> None:
            for x in ast.iter_child_nodes(nut):
                if isinstance(x, ast.Attribute) and x.attr in GOI and isinstance(x.value, ast.Name) and x.value.id in ("dong_co", "dc_api", "dc_codex"):
                    ra.add(f"{ten}:{ham}")
                di(x, x.name if isinstance(x, ast.FunctionDef | ast.AsyncFunctionDef) else ham)
        di(ast.parse(p.read_text("utf-8")), "")
    return ra


def test_khong_cho_nao_goi_model_ngoai_duong_agent_harness():
    assert _cho_goi() == set(DUOC)
