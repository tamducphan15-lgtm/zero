"""Câu Zero soạn hộ nằm trong khối trích thì chép riêng được bằng một lần bấm."""
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho


def test_khoi_trich_co_nut_chep_rieng(p, tam):  # noqa: F811
    ht, ma = tam.gui("Viết bài đăng Muối Mây")
    tam.nghe(ma)
    kho.ghi(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "UPDATE tin SET chu=? WHERE ma=?", "Bài đăng đây:\n\n> Muối Mây mới, 39.000 đ.\n>\n> Ghé số 48 nha.\n\nXem thử nhé.", ma)
    p.context.grant_permissions(["clipboard-read", "clipboard-write"])
    p.goto("/#/tro-chuyen/" + ht)
    trich = p.locator(".zero .van-ban blockquote").first
    trich.hover()
    nut = trich.get_by_role("button", name="Chép đoạn này")
    expect(nut).to_have_count(1)
    expect(nut).to_have_css("opacity", "1")
    nut.click()
    expect(trich).to_contain_text("Đã chép")
    chu = p.evaluate("navigator.clipboard.readText()").replace("\r", "")
    assert chu.split("\n\n") == ["Muối Mây mới, 39.000 đ.", "Ghé số 48 nha."]
