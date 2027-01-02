"""Phần dùng chung của mọi đường web: ai đang gọi, trợ lý nào, trường nào bắt buộc."""

import re
from urllib.parse import urlparse

from fastapi import Body, Depends, Request

from . import mang, may, nguoi
from .loi import Loi
from .xung_ho import Anh

BANH = (
    "zero_phien" if may.cong() == may.CONG else f"zero_phien_{may.cong()}"
)  # trình duyệt không phân biệt cổng: hai Zero chung một tên là vào bên này thì văng bên kia
MAY_NAY = {"127.0.0.1", "localhost", "[::1]"}


NGOAI: dict[
    str, tuple[str, str]
] = {}  # địa chỉ người đã bật ở trang Dùng từ xa: tên máy như trình duyệt gửi (kèm cổng nếu có) → (cách, địa chỉ đầy đủ). Mảng `tu_xa` giữ


def tu_may_nay(yc) -> bool:
    """Trang đang mở trên chính máy chạy Zero, không phải từ ngoài vào. Lời gọi qua đường hầm cũng tới từ 127.0.0.1 nhưng luôn mang X-Forwarded-For, kể cả khi đường hầm được đặt để đổi Host thành localhost."""
    return (
        "x-forwarded-for" not in yc.headers
        and re.sub(r":\d+$", "", yc.headers.get("host", "")) in MAY_NAY
        and yc.client.host in ("127.0.0.1", "::1")
    )


def qua_https(yc) -> bool:
    return NGOAI.get(yc.headers.get("host", "").lower(), ("", ""))[1].startswith("https://")


def duoc_vao(yc) -> bool:
    """Lời gọi (web hay ổ cắm tiếng nói) tới từ chính trang của Zero, mở trên máy này hay ở địa chỉ đã bật. Trang chia sẻ là trang công khai chỉ đọc nên ai đọc cũng được."""
    may, goc = yc.headers.get("host", "").lower(), yc.headers.get("origin")
    dung_trang = not goc or urlparse(goc).netloc == may or yc.url.path.startswith("/s/") and yc.scope.get("method") in ("GET", "HEAD")
    return (tu_may_nay(yc) or may in NGOAI) and dung_trang


def dia_chi_gui() -> tuple[str, str]:
    """Cách và địa chỉ tốt nhất để gửi cho người khác. Cách: may (chỉ máy này), nha, mien."""
    from . import luot

    return min(NGOAI.values(), key=lambda x: ("mien", "nha").index(x[0]), default=("may", f"http://127.0.0.1:{luot.cong}"))


def can():
    """Trường bắt buộc trong thân JSON. Mỗi trường một đối tượng riêng: FastAPI ghi tên trường vào chính nó."""
    return Body(embed=True)


def tuy():
    return Body(None, embed=True)


def ai(yc: Request) -> dict:
    n = nguoi.theo_phien(yc.cookies.get(BANH, ""))
    if not n:
        raise Loi("Chưa đăng nhập.", ma=401)
    n["tu_xa"] = not tu_may_nay(yc)
    mang.co_loi_goi(yc, n)
    return n


def chi_chu(n: dict = Depends(ai)) -> dict:
    if not n["la_chu"]:
        raise Loi("Chỉ Chủ làm được việc này.", ma=403)
    return n


def bo(yc: Request, n: dict = Depends(ai)) -> str:
    cua = [b["ma"] for b in nguoi.bo_nao_cua(n["ma"])]
    xin = yc.headers.get("x-bo-nao") or yc.query_params.get("bo_nao")
    if xin and xin not in cua:
        raise Loi(f"{Anh(n)} không ở trong trợ lý này.", ma=403)
    return xin or cua[0]


def quan(n: dict = Depends(ai), b: str = Depends(bo)) -> dict:
    if not nguoi.la_quan_ly(b, n):
        raise Loi("Chỉ Quản lý của trợ lý này làm được việc này.", ma=403)
    return n
