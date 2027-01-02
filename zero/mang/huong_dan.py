"""Hỏi Zero cách dùng Zero. Trang nào có nút gì lấy ở zero/trang_zero.py. Bấm "Hỏi Zero về chỗ này" thì câu hỏi mang theo chỗ người dùng đang đứng; hỏi trong một cuộc thường thì Zero tự tra bằng công cụ `cach_dung_zero`."""

import json

import mcp.types as mt

from .. import kho
from ..trang_zero import HOP, TRANG

DAN = """\
Trả lời ngắn, cho người không rành máy tính:
- Cả câu trả lời dưới 120 chữ. Câu đầu nói được hay không. Rồi nhiều nhất năm bước đánh số, mỗi bước một việc, tên nút viết đậm, đúng từng chữ như trong bảng.
- Chỉ nhắc nút có trong bảng, hay đang hiện trên trang. Không chắc nút nằm đâu thì nói thật, không đoán tên.
- Phần làm ở trang của hãng khác thì nói tới đó sẽ thấy gì, không hứa đúng từng chữ.
- Cuối câu trả lời, một dòng riêng, đưa đúng một liên kết chép nguyên trong bảng: [Đưa tôi tới đó](địa chỉ). Bấm vào là trang mở ra và nút đó sáng lên. Chọn nút của bước đầu tiên, và đừng viết thêm bước nào bảo bấm liên kết.
- Chỉ nói đúng điều được hỏi: không nhắc bảo trì, không đề nghị việc khác.
- Không dùng chữ kỹ thuật. Chỉ chỉ cách, đừng tự làm thay và đừng đổi gì, trừ khi người ta nhờ làm.
"""

CONG_CU = [
    mt.Tool(
        name="cach_dung_zero",
        description="Bảng mọi trang và nút đang có của Zero. Dùng khi người dùng hỏi cách dùng Zero, một nút ở đâu, nối một ứng dụng hay kênh thế nào, thêm người ra sao, vì sao Zero không gửi được.",
        inputSchema={"type": "object", "properties": {}},
    )
]
NHAN = {"cach_dung_zero": ("Xem Zero có những nút nào", "")}


def ma_nut(ten: str) -> str:
    """Tên nút thành mã trong địa chỉ. Cùng luật với maNut ở web/js/dua-toi.js."""
    return "-".join("".join(c if c.isascii() and c.isalnum() else " " for c in kho.bo_dau(ten)).split())


def _dia_chi(trang: str, nut: str = "") -> str:
    return f"#/{trang}" + (f"?chi={ma_nut(nut)}" if nut else "")


def bang(la_chu: bool) -> str:
    dong = []
    for ma, t in TRANG.items():
        if t.get("chi_chu") and not la_chu:
            continue
        dong.append(f"\n## {t['ten']} ({_dia_chi(ma)})\n{t['ta']}\nCách làm: {' '.join(t['cach'])}")
        dong += [f"- **{n}**: {lam}. {_dia_chi(ma, n)}" for n, lam in t["nut"].items()]
        dong += [f"- **{n}** (chỉ hiện khi có việc cho nó): {lam}." for n, lam in t.get("nut_khi", {}).items()]
        dong += [f"- Hộp {h['ten']}, {h['mo']}: {h['ta']} {' '.join(h['cach'])}" for h in HOP.values() if h["o"] == ma]
    return (
        "# Trang và nút của Zero\nThanh bên trái có Trò chuyện, Việc, Tài liệu, Đã gửi, và Khách khi đã nối kênh. Các trang khác nằm trong Cài đặt: bấm tên mình ở góc dưới bên trái."
        + ("" if la_chu else " Người đang hỏi không phải Chủ: nối ứng dụng, thêm người, mở từ xa thì nhờ Chủ.")
        + "\n"
        + "\n".join(dong)
        + "\n"
    )


def goi(l, ten: str, a: dict) -> str:
    return DAN + "\n" + bang(bool(l.nguoi["la_chu"]))


def _gon(x, dai: int) -> str:
    return " ".join(str(x or "").split())[:dai]


def kem_cau(l) -> str:
    cho = (json.loads(l.hoi["vet"]).get("trang") or {}).get("cho_hoi") if l.hoi and l.hoi.get("vet") else None
    if not cho:
        return ""
    t, h = TRANG.get(str(cho.get("trang"))), HOP.get(str(cho.get("hop")))
    dong = [
        f"Đang ở trang {t['ten']}." if t else "",
        f"Đang mở hộp {h['ten']}." if h else "",
        f"Các nút đang hiện: {', '.join(_gon(x, 60) for x in cho['thay'][:40])}." if isinstance(cho.get("thay"), list) else "",
        f"Trang vừa báo lỗi: {_gon(cho['loi'], 600)}" if cho.get("loi") else "",
    ]
    day_du = "" if cho.get("tiep") else f"\n{DAN}\n{bang(bool(l.nguoi['la_chu']))}"  # câu sau trong cùng tấm: bảng đã nằm ở câu đầu
    return f"[Người dùng hỏi cách dùng Zero ngay trên trang. {' '.join(filter(None, dong))}{day_du}]\n"
