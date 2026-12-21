"""Đồ dùng chung cho bài của lát 1.12: nạp chỗ khai chữ hiện cho người dùng, đường gốc kho."""

import importlib.util
from pathlib import Path

import pytest

KHO = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="session")
def kho() -> Path:
    return KHO


@pytest.fixture(scope="session")
def chu_hien():
    sp = importlib.util.spec_from_file_location("zero_chu_hien", Path(__file__).with_name("chu_hien.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m
