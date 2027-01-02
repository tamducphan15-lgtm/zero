"""Mở một việc chạy nền từ chỗ đang trả lời một lời gọi."""

import asyncio

_dang: set[asyncio.Task] = set()  # giữ tay vào từng việc, không thì Python dọn mất nó giữa chừng


def chay_nen(viec) -> None:
    t = asyncio.get_running_loop().create_task(viec)
    _dang.add(t)
    t.add_done_callback(_dang.discard)
