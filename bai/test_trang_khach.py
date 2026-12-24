"""Trang Khách trong trình duyệt thật: sửa đơn không mất món, lùi về danh sách, dấu tin mới trên thanh bên, con trỏ sẵn ở ô trả lời."""
import re
import uuid

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import don_khach


@pytest.fixture(scope="module")
def lan(tam, dia_chi):
    """Một khách tên Lan vừa nhắn qua khung chat website, kèm một đơn nháp."""
    import httpx
    k = tam.goi("POST", "/api/khach/kenh", loai="web", o={"ten_mien": "tiembanh.vn", "loi_chao": "Dạ em chào anh chị"})
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    web = httpx.Client(base_url=f"{dia_chi}/s/khung/{k['ngoai']}")
    web.headers["X-Phien"] = web.post("/vao").json()["phien"]
    web.nhan = lambda chu: web.post("/tin", json={"chu": chu, "ma_tin": uuid.uuid4().hex}).raise_for_status()
    web.nhan("Cho mình hai hộp bông lan")
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", k["ma"])
    tam.goi("PATCH", f"/api/khach/ho-so/{c['khach']}", ten="Lan")
    don_khach._them(nao, "don", c, {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}], "luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "5 Trần Phú", "ghi": ""})
    web.k = k
    yield web
    web.close()


def test_sua_don_go_sai_thi_bao_ngay_tai_o_mon_cu_con_nguyen(p, lan):  # noqa: F811
    p.goto("/#/khach/don")
    p.get_by_role("button", name="Sửa").click()
    p.get_by_label("Số lượng").fill("ba hộp")
    p.get_by_role("button", name="Lưu").click()
    expect(p.locator(".kh-mot-mon")).to_contain_text("Số lượng viết bằng số")
    expect(p.get_by_label("Số lượng")).to_be_focused()
    p.reload()
    expect(p.locator(".kh-mon")).to_have_text("2 Bông lan x 85.000đ")
    p.get_by_role("button", name="Sửa").click()
    p.get_by_role("button", name="Bỏ món này").click()
    p.get_by_role("button", name="Lưu").click()
    expect(p.locator(".kh-mot-mon")).to_contain_text("ít nhất một món")
    p.get_by_label("Tên món").fill("Bông lan")
    p.get_by_label("Số lượng").fill("3")
    p.get_by_label("Đơn giá").fill("85k")
    p.get_by_label("Phí giao").fill("20.000")
    p.get_by_role("button", name="Lưu").click()
    expect(p.get_by_text("Tổng: 275.000đ")).to_be_visible()


def test_mo_cuoc_la_go_duoc_ngay_lui_mot_lan_ve_danh_sach(p, lan):  # noqa: F811
    p.goto("/#/viec")
    expect(p.locator('.muc[href="#/khach"]')).to_have_attribute("data-moi", "1")
    p.locator('.muc[href="#/khach"]').click()
    p.get_by_role("searchbox", name="Tìm khách").fill("lan")
    p.locator(".kh-dong").click()
    o = p.get_by_role("textbox", name="Trả lời khách")
    expect(o).to_be_focused()
    p.go_back()
    expect(o).to_have_count(0)
    assert p.url.endswith("#/khach") and p.get_by_role("searchbox", name="Tìm khách").input_value() == "lan"
    p.locator(".kh-dong").click()
    expect(o).to_be_focused()
    o.press("Escape")
    expect(p.locator(".kh-dong")).to_be_focused()
    p.keyboard.press("Enter")
    o.fill("Dạ có ạ")
    o.press("Enter")
    expect(p.locator('.muc[href="#/khach"]')).not_to_have_attribute("data-moi", re.compile("."))


def test_dia_chi_cu_cua_bot_con_mo_duoc_va_form_kenh_co_dia_chi_rieng(p, lan):  # noqa: F811
    p.goto("/#/bot-khach/moi")
    expect(p.get_by_role("heading", name="Lập bot")).to_be_visible()
    assert p.url.endswith("#/khach/bot/moi")
    p.goto("/#/khach/kenh/messenger")
    p.reload()
    expect(p.get_by_role("heading", name="Nối Messenger và bình luận")).to_be_visible()
    expect(p.get_by_role("link", name="developers.facebook.com/apps")).to_have_attribute("target", "_blank")
    p.goto("/#/khach/kenh")
    expect(p.get_by_text("Chưa nhận được tin")).to_be_visible()
    expect(p.get_by_role("button", name="Chép đoạn mã")).to_have_count(0)
