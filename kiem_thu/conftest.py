"""Luật chung cho mọi bài nhanh của Zero: bài nào cũng phải mang nhãn @bai."""

import pytest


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
