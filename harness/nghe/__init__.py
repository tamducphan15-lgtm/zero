"""Nghề mặc định: cửa vào, quy trình, kỹ năng, nguyên lý. Ai dùng cũng như nhau. Nằm trong mã của Zero nên trợ lý không sửa được; điều riêng của người dùng nằm ở quy định và cách làm đã lưu."""
from functools import cache
from pathlib import Path

GOC = Path(__file__).parent
CUA_VAO = (GOC / "cua-vao.md").read_text("utf-8")
NHOM = ("quy-trinh", "ky-nang", "nguyen-ly")


@cache
def tat_ca() -> dict[str, Path]:
    return {p.stem: p for n in NHOM for p in sorted((GOC / n).glob("*.md"))} | {"agent-phu": GOC / "agent-phu.md"}


def mo(ten: str) -> str:
    """Bài theo tên. Tên lạ thì KeyError."""
    return tat_ca()[ten].read_text("utf-8")
