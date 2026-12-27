"""Mở một thực đơn: đi bằng phím thì thấy ngay con trỏ đang ở mục nào, bấm bằng chuột thì không có vòng thừa."""
import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import bao


@pytest.mark.parametrize("trang, nut, bang", [("/#/tep", ".trang-cot button[aria-haspopup=menu], #dau-nut button[aria-haspopup=menu]", ".tep-don:not(.don-model)"), ("/", ".soan-model", ".don-model"), ("/", ".nut-chuong", ".bang-chuong")])
def test_vong_nhin_hien_khi_mo_bang_phim_khong_hien_khi_mo_bang_chuot(p, tam, trang, nut, bang):  # noqa: F811
    toi = tam.goi("GET", "/api/toi")
    bao.gui(toi["bo_nao"][0]["ma"], toi["nguoi"]["ma"], "ket_qua", "Báo cáo", "x", ma="mo-bang")
    p.goto(trang)
    n, dang = p.locator(nut).locator("visible=true").first, p.locator(f"{bang} :focus")
    vong = lambda: dang.evaluate("(o) => getComputedStyle(o).outlineStyle !== 'none'")  # noqa: E731
    n.click()
    expect(dang).to_have_count(1)
    assert not vong()
    p.keyboard.press("Escape")
    expect(dang).to_have_count(0)
    n.focus()
    p.keyboard.press("Enter")
    expect(dang).to_have_count(1)
    assert vong()
    p.keyboard.press("Escape")
    expect(dang).to_have_count(0)
    n.click()  # vừa đóng bằng phím rồi quay lại dùng chuột
    expect(dang).to_have_count(1)
    assert not vong()


def test_mo_chuong_truoc_khi_danh_sach_ve_thi_khong_noi_la_trong_va_con_tro_van_vao(p, tam):  # noqa: F811
    toi = tam.goi("GET", "/api/toi")
    bao.gui(toi["bo_nao"][0]["ma"], toi["nguoi"]["ma"], "ket_qua", "Báo cáo", "x", ma="mo-chuong-som")
    p.goto("about:blank")
    giu, tha = [], []
    p.route("**/api/bao*", lambda r: r.continue_() if tha else giu.append(r))
    p.goto("/")
    p.locator(".nut-chuong").locator("visible=true").first.click()
    expect(p.locator(".bang-chuong")).to_contain_text("Đang xem có gì mới.")
    tha.append(1)
    giu[-1].continue_()  # lời hỏi của cú bấm vừa rồi; các lời trước nó trang đã thôi đợi
    expect(p.locator(".bang-chuong a:focus")).to_have_count(1)
