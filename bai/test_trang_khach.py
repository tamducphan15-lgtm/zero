"""Trang Khách trong trình duyệt thật: sửa đơn không mất món, lùi về danh sách, dấu tin mới trên thanh bên, con trỏ sẵn ở ô trả lời."""
import re
import uuid

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import don_khach, khach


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
    don_khach._them(nao, "don", c, {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}], "luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "5 Trần Phú", "ghi": "", "phi": 0})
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


def test_don_con_thieu_gia_thi_khong_xac_nhan_duoc_va_noi_ro_thieu_gi(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    don_khach._them(nao, "don", kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"]), {"mon": [{"ten": "Bánh tart", "sl": 1, "gia": None, "ghi": ""}], "luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": ""})
    p.goto("/#/khach/don")
    the = p.locator(".ung-dung", has_text="Bánh tart")
    expect(the).to_contain_text("điền giá cho Bánh tart")
    for ten in ("Xác nhận, báo khách", "Chỉ xác nhận"):
        expect(the.get_by_role("button", name=ten)).to_be_disabled()
    the.get_by_role("button", name="Sửa").click()
    gia = p.get_by_label("Đơn giá")
    expect(gia).to_be_focused()
    p.get_by_role("button", name="Lưu").click()
    expect(p.locator(".kh-mot-mon")).to_contain_text("Món này chưa có giá")
    gia.fill("25k")
    p.get_by_role("button", name="Lưu").click()
    the.get_by_role("button", name="Xác nhận, báo khách").click()
    expect(p.get_by_text("Đã xác nhận đơn của Lan và nhắn khách.")).to_be_visible()
    expect(p.locator(".bao-noi", has_text="Đã lưu.")).to_have_count(0)  # hai lần bấm liền nhau không để lại hai lời báo chồng nhau
    p.get_by_label("Lọc đơn").select_option("chot")
    the.get_by_role("button", name="Sửa").click()
    gia.fill("30k")
    p.get_by_role("button", name="Lưu").click()
    expect(the).to_contain_text("khách chưa có bản mới")
    the.get_by_role("button", name="Gửi khách bản mới").click()
    expect(the).not_to_contain_text("khách chưa có bản mới")
    lan.nhan("Cảm ơn tiệm, còn bánh kem không?")


def test_dan_tai_lieu_phai_tu_dat_ten_nam_o_thu_muc_tai_lieu_trung_ten_thi_hoi(p, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    p.goto("/#/khach/bot/moi")
    p.get_by_label("Tên bot").fill("Bot dán")
    p.get_by_label("Tên tiệm").fill("Tiệm Dán")
    p.get_by_role("button", name="Lập bot").click()

    def dan(chu: str) -> None:
        p.get_by_role("button", name="Thêm tài liệu").last.click()
        expect(p.get_by_role("dialog")).to_contain_text("thư mục Tài liệu")
        p.get_by_text("Dán chữ vào đây").click()
        p.get_by_role("textbox", name="Nội dung").fill(chu)
        expect(p.get_by_label("Đặt tên")).to_have_value("")
        p.get_by_label("Đặt tên").fill("Giờ giao hàng")
        p.get_by_role("button", name="Lưu và thêm").click()
    dan("8 giờ tới 20 giờ")
    tep, ds = kho.thu_muc_tep(nao) / "Tài liệu" / "Giờ giao hàng.md", p.locator(".rieng-dong")
    expect(ds).to_have_count(1)
    assert tep.read_text("utf-8") == "8 giờ tới 20 giờ"
    dan("9 giờ tới 21 giờ")
    p.get_by_role("button", name="Thay bản cũ").click()
    expect(p.get_by_role("dialog")).to_have_count(0)
    expect(ds).to_have_count(1)
    assert tep.read_text("utf-8") == "9 giờ tới 21 giờ"
    dan("Chủ nhật nghỉ")
    p.get_by_role("button", name="Giữ cả hai").click()
    expect(ds).to_have_count(2)
    tam.goi("DELETE", "/api/bot-khach/" + p.url.split("/")[-1])


def test_dang_mo_dung_cuoc_thi_loi_bao_ve_cuoc_do_tu_tat(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT ma FROM kh_cuoc WHERE kenh=?", lan.k["ma"])["ma"]
    p.goto("/#/viec")
    khach.bao_nguoi(nao, c, "Lan cần người trả lời", "Hỏi bánh trung thu", "thu1")
    loi = p.locator(".bao-noi", has_text="Lan cần người trả lời")
    expect(loi).to_be_visible(timeout=10000)
    p.goto("/#/khach/" + c)
    expect(p.locator(".kh-soan")).to_have_attribute("data-o-day", "")
    expect(loi).to_have_count(0, timeout=10000)
    khach.bao_nguoi(nao, c, "Lan cần người trả lời", "Hỏi bánh kem", "thu2")
    assert not kho.mot(nao, "SELECT 1 FROM bao WHERE viec=? AND da_doc=0", f"khach/{c}")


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
