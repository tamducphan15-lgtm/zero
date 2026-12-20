"""Luật chung cho mọi bài nhanh của Zero: bài nào cũng phải mang nhãn @bai."""

import dataclasses

import pytest

from loi.hop_dong.m1_nguoi import NguCanhNguoi, dong_dau


def niem(nc: NguCanhNguoi) -> NguCanhNguoi:
    """Hàm đóng dấu niêm mà bài đưa cho bản giả và thế giới giả lúc dựng. Gọi hàm đóng dấu của hợp đồng M1; bài không
    cầm khoá của dấu."""
    return dong_dau(nc)


def ngu_canh(**o) -> NguCanhNguoi:
    """Ngữ cảnh người do BÀI dựng, có dấu niêm thật: thay cho chỗ bài của mọi lát từng viết thẳng `NguCanhNguoi(...)`
    rồi đưa cho tầng thật. Sản phẩm không có hàm nào như thế này: ngoài bài, chỉ Sổ người đóng dấu."""
    return dong_dau(NguCanhNguoi(**o))


def doi_o(nc: NguCanhNguoi, **o) -> NguCanhNguoi:
    """Một ngữ cảnh có dấu thật, dựng từ ngữ cảnh có sẵn với vài ô đổi: thay cho `dataclasses.replace` của bài, vì
    đổi một ô mà giữ dấu cũ thì dấu hết khớp."""
    return dong_dau(dataclasses.replace(nc, **o))


def pytest_collection_modifyitems(config, items):
    thieu = []
    sai = []
    for item in items:
        nhan = item.get_closest_marker("bai")
        if nhan is None:
            thieu.append(item.nodeid)
            continue
        ma_bai = nhan.args[0] if nhan.args else None
        kw = nhan.kwargs
        if not isinstance(ma_bai, str) or not isinstance(kw.get("lat"), str):
            sai.append(item.nodeid)
            continue
        for ten in ("ma", "cau", "nguyen_ly"):
            if not isinstance(kw.get(ten), list):
                sai.append(item.nodeid)
                break
    if thieu or sai:
        dong = [f"Bài chưa có nhãn @bai: {n}" for n in thieu]
        dong += [f"Nhãn @bai sai khuôn: {n}" for n in sai]
        raise pytest.UsageError("\n".join(dong))
