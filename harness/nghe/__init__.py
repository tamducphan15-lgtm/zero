"""Nghề mặc định: cửa vào, quy trình, kỹ năng, nguyên lý. Ai dùng cũng như nhau. Nằm trong mã của Zero nên trợ lý không sửa được; người dùng muốn khác thì có bản riêng cùng tên."""
from functools import cache
from pathlib import Path

GOC = Path(__file__).parent
NHOM = ("quy-trinh", "ky-nang", "nguyen-ly")


@cache
def tat_ca() -> dict[str, Path]:
    return {p.stem: p for n in NHOM for p in sorted((GOC / n).glob("*.md"))} | {"agent-phu": GOC / "agent-phu.md"}


def mo(ten: str, viec: Path) -> str:
    """Bài theo tên. Người dùng có bản riêng ở `_skill/rieng/` thì lấy bản đó. Tên lạ thì KeyError."""
    p = tat_ca()[ten]
    rieng = viec / "_skill" / "rieng" / f"{ten}.md"
    return (rieng if rieng.is_file() else p).read_text("utf-8")
