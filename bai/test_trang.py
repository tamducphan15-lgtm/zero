"""Trang thật trong trình duyệt ẩn: thanh bên gọn, địa chỉ cũ còn mở được, tìm nhanh. Cả tệp dùng một trình duyệt."""
import re

import pytest
from playwright.sync_api import expect, sync_playwright

from zero import kho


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


def dan(p, chu: str) -> None:
    p.evaluate("""(chu) => { const d = new DataTransfer(); d.setData("text/plain", chu);
        document.querySelector(".soan textarea").dispatchEvent(new ClipboardEvent("paste", { clipboardData: d, bubbles: true, cancelable: true })); }""", chu)


def test_cuoc_500_tin_mo_nhanh_vi_chi_ve_khuc_cuoi_va_nhay_toi_dung_tin(p, tam):
    bo, nguoi = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    with kho.mo(bo) as con:
        con.execute("INSERT INTO hoi_thoai(ma, nguoi, ten, luc) VALUES('dai500', ?, 'Dài', ?)", (nguoi, kho.bay_gio()))
        con.executemany("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc, tra_loi_cho) VALUES(?, 'dai500', ?, ?, 'xong', ?, ?)",
                        [(f"d{i}", "zero" if i % 2 else "nguoi", f"Tin số {i}", kho.bay_gio(), f"d{i - 1}" if i % 2 else None) for i in range(500)])
    p.goto("/#/tro-chuyen/dai500")
    expect(p.get_by_text("Tin số 499")).to_be_visible()
    assert p.locator(".cuon .tin").count() < 100
    p.goto("/#/tro-chuyen/dai500/d11")
    expect(p.get_by_text("Tin số 11", exact=True)).to_be_in_viewport()
    p.get_by_role("button", name="Mục lục, 250 câu").click()
    p.locator(".bang-muc button").last.click()
    expect(p.get_by_text("Tin số 498")).to_be_in_viewport()


def test_dan_dai_thanh_the_trich_doan_ghim_va_goi_y(p):
    o = p.locator(".soan textarea")
    dan(p, "\n".join(f"dòng {i}" for i in range(40)))
    expect(p.locator(".dan-the")).to_contain_text("Đoạn dán")
    assert o.input_value() == ""
    o.fill("Đếm giúp")
    o.press("Enter")
    expect(p.locator(".doan-dan")).to_be_visible()
    expect(o).to_have_attribute("placeholder", "Xuất ra Excel giúp tôi")
    o.press("Tab")
    expect(o).to_have_value("Xuất ra Excel giúp tôi")
    p.get_by_role("button", name="Ghim câu trả lời này").click()
    expect(p.locator(".ghim-dong")).to_be_visible()
    p.evaluate("getSelection().selectAllChildren(document.querySelector('.zero .van-ban'))")
    p.get_by_role("button", name="Hỏi về đoạn này").click()
    expect(p.locator(".soan-trich")).to_be_visible()
    o.press("Enter")
    expect(p.locator(".tin-trich")).to_be_visible()


def test_go_gach_cheo_hien_lenh_goal_thieu_tieu_chi_thi_hoi(p):
    o = p.locator(".soan textarea")
    o.fill("/")
    expect(p.locator(".bang-lenh li").first).to_contain_text("/plan")
    o.fill("/goa")
    o.press("Enter")
    expect(o).to_have_value("/goal ")
    o.press_sequentially("noi Có chữ mèo.")
    o.press("Enter")
    p.get_by_label("Đạt khi").fill("có chữ mèo")
    p.get_by_role("button", name="Bắt đầu").click()
    expect(p.locator(".dich")).to_contain_text("Đã tới đích")
    o.fill("/giup")
    o.press("Enter")
    expect(p.get_by_role("dialog")).to_contain_text("Nén cuộc dài")


def test_ctrl_k_go_khong_dau_la_toi_trang(p):
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill("bai hoc")
    expect(p.locator(".tn-ds [aria-selected=true]")).to_contain_text("Bài học")
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile("#/bai-hoc$"))
