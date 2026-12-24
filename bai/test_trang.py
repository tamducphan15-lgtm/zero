"""Trang thật trong trình duyệt ẩn: thanh bên gọn, địa chỉ cũ còn mở được, tìm nhanh. Cả tệp dùng một trình duyệt."""
import re

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture(scope="module")
def trinh_duyet():
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        yield b
        b.close()


@pytest.fixture
def p(trinh_duyet, dia_chi):
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 720}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    trang, loi = x.new_page(), []
    trang.on("console", lambda m: m.type == "error" and loi.append(m.text))
    trang.on("pageerror", lambda e: loi.append(str(e)))
    trang.goto("/")
    trang.wait_for_selector(".soan textarea")
    yield trang
    assert loi == []
    x.close()


def test_thanh_ben_vua_mot_man_va_dia_chi_cu_mo_dung_the(p):
    assert p.evaluate("(() => { const e = document.querySelector('.cac-muc'); return [e.children.length > 0, e.scrollHeight - e.clientHeight]; })()") == [True, 0]
    for cu, muc, the in (("kho-zero", "Kỹ năng", "Kho Zero"), ("ra-cong-cu", "Ứng dụng", "Rà công cụ"), ("bai-hoc", "Trí nhớ", "Bài học"), ("bo-nao", "Cài đặt", "Các bộ não"), ("su-kien", "Việc", "Sự kiện")):
        p.goto("/#/" + cu)
        expect(p.locator(".the-trang [aria-current]")).to_have_text(the)
        expect(p.locator(".ben [aria-current]")).to_have_text(muc)


def test_ctrl_k_go_khong_dau_la_toi_trang(p):
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill("bai hoc")
    expect(p.locator(".tn-ds [aria-selected=true]")).to_contain_text("Bài học")
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile("#/bai-hoc$"))
