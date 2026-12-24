"""Phần dùng chung của mọi đường web: ai đang gọi, bộ não nào, trường nào bắt buộc."""
from fastapi import Body, Depends, Request

from . import nguoi
from .loi import Loi

BANH = "zero_phien"


def can():
    """Trường bắt buộc trong thân JSON. Mỗi trường một đối tượng riêng: FastAPI ghi tên trường vào chính nó."""
    return Body(embed=True)


def tuy():
    return Body(None, embed=True)


def ai(yc: Request) -> dict:
    n = nguoi.theo_phien(yc.cookies.get(BANH, ""))
    if not n:
        raise Loi("Chưa đăng nhập.", ma=401)
    return n


def chi_chu(n: dict = Depends(ai)) -> dict:
    if not n["la_chu"]:
        raise Loi("Chỉ Chủ làm được việc này.", ma=403)
    return n


def bo(yc: Request, n: dict = Depends(ai)) -> str:
    cua = [b["ma"] for b in nguoi.bo_nao_cua(n["ma"])]
    xin = yc.headers.get("x-bo-nao") or yc.query_params.get("bo_nao")
    if xin and xin not in cua:
        raise Loi("Bộ não này không phải của bạn.", ma=403)
    return xin or cua[0]
