"""Khách HTTP cho ứng dụng nối ngoài. Đọc bộ chứng chỉ mất một phần mười giây và chặn cả Zero, nên đọc một lần dùng chung."""

import functools

import httpx


@functools.cache
def _chung_chi():
    return httpx.create_ssl_context()


def khach(**kw) -> httpx.AsyncClient:
    return httpx.AsyncClient(verify=_chung_chi(), **kw)
