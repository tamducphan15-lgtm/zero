"""Trang Khách trong trình duyệt thật: sửa đơn không mất món, lùi về danh sách, dấu tin mới trên thanh bên, con trỏ sẵn ở ô trả lời."""
import json
import re
import threading
import uuid
from urllib.parse import quote

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import ghi_chu, kho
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
    expect(p.locator(".kh-mon")).to_have_text("2 Bông lan x 85.000 đ")
    p.get_by_role("button", name="Sửa").click()
    p.get_by_role("button", name="Bỏ món này").click()
    p.get_by_role("button", name="Lưu").click()
    expect(p.locator(".kh-mot-mon")).to_contain_text("ít nhất một món")
    p.get_by_label("Tên món").fill("Bông lan")
    p.get_by_label("Số lượng").fill("3")
    p.get_by_label("Đơn giá").fill("85k")
    p.get_by_label("Phí giao").fill("20.000")
    p.get_by_role("button", name="Lưu").click()
    expect(p.get_by_text("Tổng: 275.000 đ")).to_be_visible()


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
    p.get_by_role("group", name="Lọc đơn").get_by_role("button", name="Đã xác nhận").click()
    the.get_by_role("button", name="Sửa").click()
    gia.fill("30k")
    p.get_by_role("button", name="Lưu").click()
    expect(the).to_contain_text("khách chưa có bản mới")
    the.get_by_role("button", name="Gửi khách bản mới").click()
    expect(the).not_to_contain_text("khách chưa có bản mới")
    lan.nhan("Cảm ơn tiệm, còn bánh kem không?")


def test_the_don_noi_ro_nhu_don_nao_va_mon_nao_zero_chua_chac(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    don_khach._them(nao, "don", kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"]), {"mon": [{"ten": "Bánh tart", "sl": 1, "gia": 25000, "ghi": ""}], "luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True, "nhu": 7, "xem": ["Bánh tart"]})
    p.goto("/#/khach/don")
    the = p.locator(".ung-dung", has_text="Bánh tart")
    expect(the).to_contain_text("Như đơn 7")
    expect(the).to_contain_text("Zero chưa chắc khách lấy Bánh tart hay mới hỏi giá.")


def test_don_moi_tu_hien_form_dang_go_khong_mat_va_so_cho_nguoi_o_moi_noi(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"])
    p.goto("/#/khach/don")
    the, so = p.locator(".ung-dung", has_text="Bông lan"), p.locator(".kh-so-don")
    the.get_by_role("button", name="Sửa").click()
    p.get_by_label("Ghi chú").fill("Gói quà")
    cu = int(so.inner_text())
    ma = don_khach._them(nao, "don", c, {"mon": [{"ten": "Trà đào", "sl": 1, "gia": 45000, "ghi": ""}], "luc": "9 giờ, lấy tại tiệm", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": ""})
    moi = p.locator(f'.ung-dung[data-ma="{ma}"]')
    expect(moi).to_be_visible(timeout=10000)
    expect(p.get_by_label("Ghi chú")).to_have_value("Gói quà")
    expect(so).to_have_text(str(cu + 1), timeout=10000)
    expect(p).to_have_title(re.compile(r"^\(\d+\)"))
    expect(moi).not_to_contain_text("Còn thiếu")
    moi.get_by_role("button", name="Sửa").click()
    expect(moi.get_by_label("Địa chỉ")).to_be_hidden()
    moi.get_by_label("Khách tới lấy tại tiệm").uncheck()
    expect(moi.get_by_label("Địa chỉ")).to_be_visible()
    moi.get_by_role("button", name="Thôi").click()
    moi.get_by_role("button", name="Bỏ").click()
    expect(moi).to_have_count(0)
    expect(so).to_have_text(str(cu), timeout=10000)


def test_vua_hua_doi_gio_thi_don_moi_sua_mot_lan_bam(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"])
    ma = don_khach._them(nao, "don", c, {"mon": [{"ten": "Trà đào", "sl": 1, "gia": 45000, "ghi": ""}], "luc": "5 giờ chiều 1/1", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True})
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/khach/" + c["ma"])
    p.get_by_role("textbox", name="Trả lời khách").fill("Dạ em dời sang 6 giờ chiều 1/1 ạ")
    p.get_by_role("button", name="Gửi", exact=True).click()
    dai = p.locator(".kh-don-cho")
    expect(dai).to_contain_text("chưa sửa theo lời hứa", timeout=15000)
    dai.click()
    the = p.locator(f'dialog .kh-don[data-ma="{ma}"]')
    expect(the.get_by_role("button", name="Xác nhận, báo khách")).to_be_disabled()
    the.get_by_role("button", name="Sửa đơn theo lời hứa").click()
    expect(the).to_contain_text("6 giờ chiều 1/1")
    expect(the.get_by_role("button", name="Xác nhận, báo khách")).to_be_enabled()
    tam.goi("POST", f"/api/don-khach/{ma}/bo")
    lan.nhan("Cảm ơn tiệm nhé")


def test_vua_gui_cau_hua_thi_nut_xac_nhan_khoa_ngay_va_tin_cuoi_con_thay(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"])
    ma = don_khach._them(nao, "don", c, {"mon": [{"ten": "Trà đào", "sl": 1, "gia": 45000, "ghi": ""}], "luc": "5 giờ chiều 1/1", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True})
    p.set_viewport_size({"width": 1280, "height": 640})
    p.goto("/#/khach/" + c["ma"])
    the, o, xac_nhan = p.locator(f'.kh-don[data-ma="{ma}"]'), p.get_by_role("textbox", name="Trả lời khách"), "Xác nhận, báo khách"
    expect(the.get_by_role("button", name=xac_nhan)).to_be_enabled()
    con_thay = "() => { const t = document.querySelector('.kh-tin'); return t.scrollHeight - t.scrollTop - t.clientHeight < 2; }"
    o.fill("Dạ soát chậm, em dời\ngiờ lấy\nsang 6 giờ chiều 1/1 ạ\nEm cảm ơn chị")
    p.wait_for_function(con_thay)
    o.press("Enter")
    expect(the.get_by_role("button", name=xac_nhan)).to_be_disabled(timeout=1000)
    expect(the).to_contain_text("Đang so câu vừa gửi")
    p.wait_for_function(con_thay)
    expect(the).to_contain_text("Vừa hứa với khách", timeout=15000)
    the.get_by_role("button", name="Giữ như cũ").click()
    expect(o).to_have_value(re.compile("vẫn giữ lấy lúc 5 giờ chiều 1/1"))
    expect(the.get_by_role("button", name=xac_nhan)).to_be_enabled()
    o.fill("")
    tam.goi("POST", f"/api/don-khach/{ma}/bo")
    lan.nhan("Cảm ơn tiệm nhé")


def test_bam_them_tai_lieu_o_dai_cac_buoc_luc_khoi_tai_lieu_chua_nap_thi_hop_van_mo(p):  # noqa: F811
    p.route("**/api/chuyen-gia/*/rieng", lambda r: (p.wait_for_timeout(1500), r.continue_()))
    p.goto("/#/khach/bot/moi")
    p.get_by_label("Tên bot").fill("Bot sớm")
    p.get_by_label("Tên tiệm").fill("Tiệm Sớm")
    p.get_by_role("button", name="Lập bot").click()
    p.get_by_role("region", name="Các bước để bot tự trả lời").get_by_role("button", name="Thêm tài liệu").click()
    expect(p.get_by_role("dialog")).to_contain_text("thư mục Tài liệu")


def test_dan_tai_lieu_phai_tu_dat_ten_nam_o_thu_muc_tai_lieu_trung_ten_thi_hoi(p, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    p.goto("/#/khach/bot/moi")
    p.get_by_label("Tên bot").fill("Bot dán")
    p.get_by_label("Tên tiệm").fill("Tiệm Dán")
    p.get_by_role("button", name="Lập bot").click()

    def dan(chu: str) -> None:
        expect(p.get_by_role("dialog")).to_have_count(0)  # hộp lần trước còn mờ đi chừng một phần năm giây
        p.get_by_role("button", name="Thêm tài liệu").last.click()
        expect(p.get_by_role("dialog")).to_contain_text("thư mục Tài liệu")
        p.get_by_role("dialog").get_by_text("Dán chữ vào đây").click()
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


def test_dang_mo_dung_cuoc_thi_loi_bao_ve_cuoc_do_tu_tat(p, lan, tam, monkeypatch):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT ma FROM kh_cuoc WHERE kenh=?", lan.k["ma"])["ma"]
    p.goto("/#/viec")
    monkeypatch.setattr(khach, "_dang_mo", {})  # bài trước vừa mở đúng cuộc này
    khach.bao_nguoi(nao, c, "Lan cần người trả lời", "Hỏi bánh trung thu", "thu1")
    loi = p.locator(".bao-noi", has_text="Lan cần người trả lời")
    expect(loi).to_be_visible(timeout=10000)
    p.goto("/#/khach/" + c)
    expect(p.locator(".kh-soan")).to_have_attribute("data-o-day", "")
    expect(loi).to_have_count(0, timeout=10000)
    khach.bao_nguoi(nao, c, "Lan cần người trả lời", "Hỏi bánh kem", "thu2")
    assert not kho.mot(nao, "SELECT 1 FROM bao WHERE viec=? AND da_doc=0", f"khach/{c}")


def test_may_tinh_mo_san_cuoc_doi_lau_nhat_ma_chua_tinh_la_da_doc(p, lan, tam):  # noqa: F811
    lan.nhan("Bánh còn không ạ")
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT ma FROM kh_cuoc WHERE kenh=?", lan.k["ma"])["ma"]
    chua_doc = lambda: next(x for x in tam.goi("GET", "/api/khach/cuoc")["ds"] if x["ma"] == c)["chua_doc"]  # noqa: E731
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach")
    expect(p.locator(".kh-tin")).to_contain_text("Bánh còn không ạ")
    o = p.get_by_role("textbox", name="Trả lời khách")
    expect(o).not_to_be_focused()
    p.wait_for_timeout(3000)  # qua một nhịp tự hỏi lại
    assert chua_doc() > 0 and p.url.endswith("#/khach")
    o.click()
    expect(p).to_have_url(re.compile(f"#/khach/{c}$"))
    p.wait_for_timeout(500)
    assert chua_doc() == 0
    o.fill("")  # bỏ câu Zero để sẵn, tự viết
    o.press_sequentially("Dạ")
    expect(o).to_have_value("Dạ")
    o.fill("")
    p.go_back()
    expect(o).to_have_count(0)
    expect(p.locator(".kh-phai")).to_be_empty()  # cột hồ sơ vẫn giữ chỗ: hiện ra sau thì khung chat co lại dưới mắt
    p.set_viewport_size({"width": 390, "height": 844})
    p.reload()
    expect(p.locator(".kh-dong")).to_be_visible()
    expect(p.locator(".kh-tin")).to_have_count(0)  # điện thoại thì vào danh sách


def test_don_gon_ba_dong_loc_co_so_va_nut_noi_kenh_sat_mep_phai(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    ghi = "Viết chữ Chúc mừng sinh nhật mẹ, chữ màu đỏ, thêm nến số 6 và số 0, gọi trước khi giao mười lăm phút"
    ma = don_khach._them(nao, "don", kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"]), {"mon": [{"ten": "Bánh kem dâu", "sl": 1, "gia": 250000, "ghi": ""}], "luc": "9 giờ sáng mai", "ten": "Minh", "dien_thoai": "0900000017", "dia_chi": "Số 5 đường Hoa Mai", "ghi": ghi, "phi": 20000})
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/don")
    the = p.locator(f'[data-ma="{ma}"].ung-dung')
    for chu in ("1 Bánh kem dâu", "Tổng: 270.000 đ, gồm giao 20.000 đ", "Giao 9 giờ sáng mai, Minh, 0900000017, Số 5 đường Hoa Mai"):
        expect(the).to_contain_text(chu)
    expect(the.get_by_text(ghi)).to_be_hidden()
    the.get_by_text("Ghi chú của đơn").click()
    expect(the.get_by_text(ghi)).to_be_visible()
    the.get_by_text("Ghi chú của đơn").click()
    assert the.bounding_box()["height"] < 260
    dong = p.get_by_role("group", name="Lọc đơn").get_by_role("button")
    expect(dong.first).to_have_text(re.compile(r"^Tất cả\d+$"))
    r = tam.goi("GET", "/api/don-khach?loc=")
    assert r["dem"][""] == len(r["ds"]) and r["dem"]["nhap"] == sum(d["trang_thai"] == "nhap" for d in r["ds"])
    expect(p.get_by_role("button", name="Đợi xác nhận")).to_have_attribute("aria-pressed", "true")
    tam.goi("POST", f"/api/don-khach/{ma}/bo")
    p.goto("/#/khach/kenh")
    for rong in (1280, 1920):
        p.set_viewport_size({"width": rong, "height": 900})
        nut, the = p.get_by_role("link", name="Tạo chatbot").bounding_box(), p.locator(".kh-luoi").bounding_box()
        assert abs(nut["x"] + nut["width"] - the["x"] - the["width"]) < 2


def test_mo_cuoc_la_go_duoc_ngay_lui_mot_lan_ve_danh_sach(p, lan, tam):  # noqa: F811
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
    expect(p.locator(".kh-dau")).to_contain_text("Đơn đợi xác nhận")  # trả lời rồi mà đơn chưa ai xác nhận thì vẫn là đang chờ người
    for d in tam.goi("GET", "/api/don-khach")["ds"]:
        tam.goi("POST", f"/api/don-khach/{d['ma']}/bo")
    expect(p.locator('.muc[href="#/khach"]')).not_to_have_attribute("data-moi", re.compile("."), timeout=10000)


def test_dia_chi_cu_cua_bot_con_mo_duoc_va_form_kenh_co_dia_chi_rieng(p, lan):  # noqa: F811
    p.goto("/#/bot-khach/moi")
    expect(p.get_by_role("heading", name="Lập bot")).to_be_visible()
    assert p.url.endswith("#/khach/bot/moi")
    p.goto("/#/khach/kenh/messenger")
    p.reload()
    expect(p.get_by_role("heading", name="Nối Messenger và bình luận")).to_be_visible()
    expect(p.get_by_role("link", name="developers.facebook.com/apps").first).to_have_attribute("target", "_blank")
    p.goto("/#/khach/kenh")
    expect(p.get_by_text("Chưa nhận được tin")).to_be_visible()
    p.get_by_role("button", name="Việc với tiembanh.vn").click()
    expect(p.get_by_role("menuitem", name="Xem thử khung chat")).to_be_visible()
    expect(p.get_by_role("menuitem", name="Chép đoạn mã")).to_have_count(0)


def test_rot_mang_luc_dang_soat_thi_nut_tu_mo_lai_kem_loi_nhac(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"])
    ma = don_khach._them(nao, "don", c, {"mon": [{"ten": "Trà đào", "sl": 1, "gia": 45000, "ghi": ""}], "luc": "5 giờ chiều 1/1", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True})
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + c["ma"])
    the = p.locator(f'.kh-don[data-ma="{ma}"]')
    xac_nhan = the.get_by_role("button", name="Xác nhận, báo khách")
    expect(xac_nhan).to_be_enabled()
    treo = []  # máy chủ không trả lời
    p.route("**/api/khach/cuoc/" + c["ma"], treo.append)
    p.get_by_role("textbox", name="Trả lời khách").fill("Dạ soát chậm, em giao đúng giờ ạ")
    p.get_by_role("button", name="Gửi", exact=True).click()
    expect(xac_nhan).to_be_disabled()
    expect(the).to_contain_text("Zero chưa soát được câu vừa gửi", timeout=15000)
    expect(xac_nhan).to_be_enabled()
    p.unroute("**/api/khach/cuoc/" + c["ma"])  # mạng có lại
    expect(the).not_to_contain_text("Zero chưa soát được", timeout=10000)
    p.p_loi = []
    tam.goi("POST", f"/api/don-khach/{ma}/bo")


def test_xac_nhan_luon_sau_giu_nhu_cu_thi_cau_soan_san_tu_don_va_chuong_het_doi_bam(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"])
    ma = don_khach._them(nao, "don", c, {"mon": [{"ten": "Trà đào", "sl": 1, "gia": 45000, "ghi": ""}], "luc": "10 giờ sáng 1/1", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True})
    khach.bao_nguoi(nao, c["ma"], "Lan muốn đặt hàng", "1 Trà đào", don_khach._dau_chuong(ma))
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + c["ma"])
    o, the = p.get_by_role("textbox", name="Trả lời khách"), p.locator(f'.kh-don[data-ma="{ma}"]')
    o.fill("Dạ em dời sang 2 giờ chiều 1/1 ạ")
    o.press("Enter")
    the.get_by_role("button", name="Giữ như cũ").click(timeout=15000)
    expect(the).to_contain_text("Khách còn nghĩ là lấy lúc 2 giờ chiều 1/1")
    expect(o).to_have_value(re.compile("vẫn giữ lấy lúc 10 giờ sáng 1/1"))
    the.get_by_role("button", name="Xác nhận, báo khách").click()
    expect(p.locator(".kh-bong").last).to_contain_text("lấy lúc 10 giờ sáng 1/1, không phải lấy lúc 2 giờ chiều 1/1")
    expect(o).to_have_value("")
    p.get_by_role("button", name=re.compile("^Thông báo")).click()
    expect(p.locator(".chuong-ds li", has_text=re.compile("của Lan: đã xác nhận"))).to_contain_text("Đã xong")


def test_tra_loi_xong_thi_moi_sang_khach_dang_doi_ke_tiep(p, lan, dia_chi, tam):  # noqa: F811
    """Người chỉ nhắn cảm ơn thì bị bỏ qua. Enter ở ô trống là sang người kế, đang có chữ thì vẫn là gửi."""
    import httpx
    for ten, noi in (("Bác Sáu", "Dạ cảm ơn cháu"), ("Chị Ngọc", "Trà đào bao nhiêu em")):
        with httpx.Client(base_url=f"{dia_chi}/s/khung/{lan.k['ngoai']}") as web:
            web.headers["X-Phien"] = web.post("/vao").json()["phien"]
            web.post("/tin", json={"chu": noi, "ma_tin": uuid.uuid4().hex}).raise_for_status()
            c = max(tam.goi("GET", "/api/khach/cuoc")["ds"], key=lambda c: c["cuoi"]["chu"] == noi)
            tam.goi("PATCH", f"/api/khach/ho-so/{c['khach']}", ten=ten)
    lan.nhan("Bánh còn không em")
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach")
    p.locator(".kh-dong", has_text="Lan").click()
    o = p.get_by_role("textbox", name="Trả lời khách")
    o.fill("Dạ còn ạ")
    o.press("Enter")
    expect(p.locator(".kh-ke")).to_contain_text("Tiếp: Chị Ngọc")
    expect(o).to_have_value("")
    o.press("Enter")
    expect(p.locator(".kh-ai h2")).to_have_text("Chị Ngọc")
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.ghi(nao, "UPDATE kh_cuoc SET cho_luc='', can='' WHERE ma<>?", p.url.split("/")[-1])
    them_don = lambda: don_khach._them(  # noqa: E731
        nao, "don", kho.mot(nao, "SELECT * FROM kh_cuoc WHERE ma=?", p.url.split("/")[-1]), {"mon": [{"ten": "Trà đào", "sl": 1, "gia": 45000, "ghi": ""}], "luc": "", "ten": "Chị Ngọc", "dien_thoai": "", "dia_chi": "", "ghi": "", "lay": True})
    don = them_don()
    so_don = p.locator(".kh-so-don")
    expect(so_don).to_have_text(re.compile(r"\d"), timeout=10000)
    o.fill("Dạ 45.000 đ ạ")
    o.press("Enter")
    expect(p.locator(".kh-ke")).to_contain_text("Đã trả lời hết khách đang chờ")
    # Còn đơn đợi xác nhận thì chỉ thẻ Đơn và lịch có số: khách đang đợi về 0 ở bộ lọc, thanh bên và màn chào
    khop = "document.querySelector('.kh-ke').textContent.includes(`Xem ${document.querySelector('.kh-so-don').textContent} đơn đợi xác nhận`)"
    p.wait_for_function(khop)
    truoc, sau = so_don.inner_text(), them_don()
    expect(so_don).not_to_have_text(truoc)  # đơn mới về khi dòng này đang hiện: hai con số vẫn là một
    p.wait_for_function(khop)
    expect(p.locator('.muc[href="#/khach"]')).not_to_have_attribute("data-moi", re.compile("."), timeout=10000)
    expect(p.locator(".kh-loc button", has_text="Chờ người").locator(".kh-so")).to_have_count(0, timeout=10000)
    assert tam.goi("GET", "/api/ban-sang")["khach"]["so"] == 0
    for d in (don, sau):
        tam.goi("POST", f"/api/don-khach/{d}/bo")


def test_gui_roi_thi_cau_zero_soan_ve_muon_khong_nhay_vao_o(p, lan, dia_chi, tam):  # noqa: F811
    """Người tự gõ và gửi trước khi Zero soạn xong: ô phải trống, Enter kế tiếp không gửi thêm câu nào."""
    import httpx
    tam.goi("POST", "/api/bot-khach", ten="Bot chậm", chuyen_gia="moi", dat={"shop": "Tiệm Chậm"})
    with httpx.Client(base_url=f"{dia_chi}/s/khung/{lan.k['ngoai']}") as web:
        web.headers["X-Phien"] = web.post("/vao").json()["phien"]
        web.post("/tin", json={"chu": "Có chỗ đậu xe không đáp: Dạ có ạ", "ma_tin": uuid.uuid4().hex}).raise_for_status()
    ma = kho.mot(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT ma FROM kh_cuoc ORDER BY rowid DESC LIMIT 1")["ma"]
    p.add_init_script("const cu = window.fetch; window.soan = 0; window.fetch = async (u, ...k) => { const r = await cu(u, ...k); if (String(u).includes('/bot-khach/soan/')) { await new Promise((x) => setTimeout(x, 1500)); window.soan++; } return r; };")
    p.goto("about:blank")  # chỉ mở trang khách một lần: mở hai lần thì lần đầu có khi đã soạn xong, lần sau không còn gì để đợi
    p.goto("/#/khach/" + ma)
    o = p.get_by_role("textbox", name="Trả lời khách")
    expect(p.locator(".kh-ghi")).to_contain_text("đang soạn sẵn")
    o.fill("Dạ có chỗ đậu xe ạ")
    o.press("Enter")
    p.wait_for_function("window.soan > 0")
    p.wait_for_timeout(300)
    assert o.input_value() == ""  # đúng lúc này, không đợi lượt hỏi máy chủ kế tiếp dọn hộ


def test_khach_dang_doi_thi_cau_soan_san_trong_o_enter_la_gui_roi_khach_ke_troi_len(p, lan, dia_chi, tam):  # noqa: F811
    """Không ai phải bấm Zero soạn. Chưa bấm gì thì khách chưa nhận gì. Có câu dài thì nút Gửi vẫn nằm trong màn."""
    import httpx
    for d in tam.goi("GET", "/api/don-khach")["ds"]:
        tam.goi("POST", f"/api/don-khach/{d['ma']}/bo")
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot sẵn", chuyen_gia="moi", dat={"shop": "Tiệm Sẵn"})["ma"]
    nao, ma = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], {}
    dai = "Dạ quán có chỗ ngồi ngoài hiên ạ. " * 12
    for ten, hoi in (("Chị Ba", "Có bàn ngoài trời không đáp: Dạ có bàn ngoài hiên ạ"), ("Anh Tư", f"Ngồi đâu mát em đáp: {dai}")):
        with httpx.Client(base_url=f"{dia_chi}/s/khung/{lan.k['ngoai']}") as web:
            web.headers["X-Phien"] = web.post("/vao").json()["phien"]
            web.post("/tin", json={"chu": hoi, "ma_tin": uuid.uuid4().hex}).raise_for_status()
        c = kho.mot(nao, "SELECT ma, khach FROM kh_cuoc ORDER BY rowid DESC LIMIT 1")
        tam.goi("PATCH", f"/api/khach/ho-so/{c['khach']}", ten=ten)
        ma[ten] = c["ma"]
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + ma["Anh Tư"])
    o = p.get_by_role("textbox", name="Trả lời khách")
    expect(o).to_have_value(re.compile("ngoài hiên"), timeout=15000)
    nut = p.get_by_role("button", name="Gửi", exact=True).bounding_box()
    assert nut["y"] + nut["height"] <= 800 and p.locator(".kh-tin").bounding_box()["height"] > 200
    expect(p.get_by_role("button", name="Chép câu trả lời")).to_be_visible()
    da_gui = lambda m: kho.mot(nao, "SELECT count(*) n FROM kh_tin WHERE cuoc=? AND vai<>'khach'", m)["n"]  # noqa: E731
    p.wait_for_timeout(600)
    assert da_gui(ma["Anh Tư"]) == da_gui(ma["Chị Ba"]) == 0
    o.press("Enter")
    expect(p.locator(".kh-ai h2")).not_to_have_text("Anh Tư", timeout=10000)
    assert da_gui(ma["Anh Tư"]) == 1 and da_gui(ma["Chị Ba"]) == 0
    p.goto("/#/khach/" + ma["Chị Ba"])
    expect(o).to_have_value("Dạ có bàn ngoài hiên ạ", timeout=15000)
    o.fill("Dạ có 5 bàn ngoài hiên ạ")  # người sửa thì không bị câu soạn đè lại
    p.wait_for_timeout(3000)
    expect(o).to_have_value("Dạ có 5 bàn ngoài hiên ạ")
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


def khach_hoi(dia_chi, lan, tam, ten: str, hoi: str) -> str:
    import httpx
    with httpx.Client(base_url=f"{dia_chi}/s/khung/{lan.k['ngoai']}") as web:
        web.headers["X-Phien"] = web.post("/vao").json()["phien"]
        web.post("/tin", json={"chu": hoi, "ma_tin": uuid.uuid4().hex}).raise_for_status()
    c = kho.mot(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT ma, khach FROM kh_cuoc ORDER BY rowid DESC LIMIT 1")
    tam.goi("PATCH", f"/api/khach/ho-so/{c['khach']}", ten=ten)
    return c["ma"]


def test_day_mot_dieu_thi_khach_khac_co_cau_tra_loi_ngay_va_noi_ro_ai(p, lan, dia_chi, tam):  # noqa: F811
    """Còn điều Zero chưa biết thì con trỏ ở ngay ô điền, Enter không gửi câu hẹn lại đi. Điền xong: thẻ kể đúng khách nào nhờ đó có câu trả lời."""
    from test_bot_khach import THIEU
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.ghi(nao, "UPDATE kh_cuoc SET cho_luc='', can=''")
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot dạy", chuyen_gia="moi", dat={"shop": "Tiệm Sẵn"})["ma"]
    chua, hoi = THIEU % ("ghế em bé", "ghế em bé", "Có ghế em bé không", "ghế em bé"), "Có ghế em bé không đáp: "
    roi = '{"tra_loi": "Dạ có 2 ghế em bé ạ", "loai": "hoi", "cau_hoi": [{"hoi": "Có ghế em bé không", "y": "ghế em bé", "dap": "Dạ có 2 ghế", "nguon": "{nguon}"}]}'
    ma = {t: khach_hoi(dia_chi, lan, tam, t, hoi + chua + " biết rồi [ghế em bé: Có 2 ghế]: " + roi) for t in ("Cô Năm", "Chú Sáu")}
    tam.goi("POST", f"/api/bot-khach/soan/{ma['Chú Sáu']}", san=True)
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + ma["Cô Năm"])
    o, dien = p.get_by_role("textbox", name="Trả lời khách"), p.get_by_label("Ghế em bé", exact=True)
    expect(dien).to_be_focused(timeout=15000)
    viet_lai = p.get_by_role("button", name="Viết lại")
    expect(viet_lai).to_be_hidden()  # một dòng thôi, gõ mới bung ra: chỗ đó để đọc tin của khách
    assert p.locator(".kh-dien").bounding_box()["height"] < 60
    p.wait_for_timeout(600)
    o.press("Enter")
    expect(dien).to_be_focused()
    da_gui = lambda: kho.mot(nao, "SELECT count(*) n FROM kh_tin WHERE cuoc IN (?,?) AND vai<>'khach'", *ma.values())["n"]  # noqa: E731
    assert da_gui() == 0
    dien.fill("Có 2 ghế")
    expect(viet_lai).to_be_visible()
    dien.press("Enter")
    the = p.locator(".kh-vua-day")
    expect(the).to_contain_text("vừa dạy Zero 1 điều, 1 khách đang đợi được trả lời ngay nhờ đó. Chú Sáu", timeout=20000)
    the.get_by_role("button", name="Chú Sáu").click()
    expect(o).to_have_value("Dạ có 2 ghế em bé ạ", timeout=5000)
    expect(the).to_contain_text("Trả lời được ngay nhờ điều")
    assert da_gui() == 0
    tam.goi("PATCH", "/api/khach/cuoc/" + ma["Cô Năm"], xong=True)
    p.reload()
    expect(o).to_have_value("Dạ có 2 ghế em bé ạ")
    p.wait_for_timeout(600)
    o.press("Enter")
    expect(p.locator(".kh-ke")).to_contain_text("dạy Zero 1 điều, 1 khách được trả lời ngay nhờ đó", timeout=10000)
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


def test_tat_tu_soan_san_thi_mo_khach_o_trong_den_khi_bam(p, lan, dia_chi, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot tắt soạn", chuyen_gia="moi", dat={"shop": "Tiệm Sẵn"})["ma"]
    p.goto("/#/khach/bot")
    nut = p.get_by_role("switch", name="Tự soạn sẵn khi mở một khách đang đợi")
    expect(nut).to_be_checked()
    nut.uncheck()
    expect(nut).to_be_enabled()
    ma = khach_hoi(dia_chi, lan, tam, "Dì Bảy", "Mấy giờ đóng cửa đáp: Dạ 9 giờ tối ạ")
    p.goto("/#/khach/" + ma)
    o = p.get_by_role("textbox", name="Trả lời khách")
    expect(o).to_be_focused()
    p.wait_for_timeout(3000)
    expect(o).to_have_value("")
    assert not kho.mot(nao, "SELECT 1 FROM bk_luot WHERE cuoc=? AND ket<>'doc'", ma)  # không soạn câu nào; đọc xem khách có đặt hàng không thì vẫn đọc, kẻo mất đơn
    p.get_by_role("button", name="Zero soạn").click()
    expect(o).to_have_value("Dạ 9 giờ tối ạ", timeout=10000)
    tam.goi("PATCH", "/api/bot-khach/tien/soan-san", bat=True)
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


def test_khach_chua_noi_co_thi_bam_co_ngay_tren_don(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    co = [{"ten": f"Bạc xỉu {c}", "co": c.capitalize(), "gia": g} for c, g in (("cỡ vừa", 32000), ("cỡ lớn", 39000))]
    ma = don_khach._them(nao, "don", kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"]), {"mon": [{"ten": "Bạc xỉu", "sl": 2, "gia": None, "ghi": "ít đường", "chon": co}], "luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True})
    p.goto("/#/khach/don")
    the = p.locator(f'.ung-dung[data-ma="{ma}"]')
    expect(the).to_contain_text("Bạc xỉu: khách chưa nói cỡ.")
    expect(the).not_to_contain_text("Còn thiếu")
    expect(the.get_by_role("button", name="Chỉ xác nhận")).to_be_disabled()
    the.get_by_role("button", name=re.compile("Cỡ lớn 39.000")).click()
    expect(the.locator(".kh-mon")).to_have_text(re.compile("2 Bạc xỉu cỡ lớn \\(ít đường\\) x 39.000"))
    expect(the).to_contain_text(re.compile("Tổng: 78.000"))
    expect(the.get_by_role("button", name="Chỉ xác nhận")).to_be_enabled()
    tam.goi("POST", f"/api/don-khach/{ma}/bo")


def test_nut_tiep_tren_dien_thoai_mot_dong_ten_dai_cat_o_cuoi(p, lan, dia_chi, tam):  # noqa: F811
    tam.goi("GET", "/api/toi")
    dau = khach_hoi(dia_chi, lan, tam, "Em Út", "Cho hỏi chút")
    khach_hoi(dia_chi, lan, tam, "Công ty Tổ chức Sự kiện và Truyền thông Hoa Nắng Phương Nam", "Báo giá tiệc giúp mình?")
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/khach")
    p.locator(f'.kh-dong[data-ma="{dau}"]').click()
    p.get_by_role("textbox", name="Trả lời khách").fill("Dạ em nghe ạ")
    p.get_by_role("button", name="Gửi", exact=True).click()
    ten = p.locator(".kh-ke-ten")
    expect(ten).to_be_visible(timeout=10000)
    do = ten.evaluate("(e) => { const n = e.closest('button').getBoundingClientRect(), t = e.getBoundingClientRect(), k = e.closest('.kh-ke'); return [t.left - n.left, n.right - t.right, k.scrollWidth - k.clientWidth, k.clientHeight]; }")
    assert do[0] > 0 and do[1] > 0 and do[2] <= 0 and do[3] < 60


def test_dien_thoai_loi_moi_cai_nam_cuoi_man_chao_khong_che_trang_khach(trinh_duyet, dia_chi, tam, lan):  # noqa: F811
    cx = trinh_duyet.new_context(base_url=dia_chi, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, user_agent="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/140.0 Mobile Safari/537.36")
    cx.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    q = cx.new_page()
    q.goto("/#/tro-chuyen")
    moi = q.locator(".nhac-cai")
    expect(moi).to_have_count(1, timeout=15000)
    assert moi.evaluate("(e) => getComputedStyle(e).position") == "static"
    q.goto("/#/khach")
    expect(q.locator(".kh-dong").first).to_be_visible()
    expect(moi).to_have_count(0)
    q.goto("/#/tro-chuyen")
    moi.get_by_role("button", name="Đóng").click()
    q.reload()
    q.wait_for_timeout(2500)
    expect(moi).to_have_count(0)
    cx.close()


def test_enter_gap_loi_nhac_xem_lai_thi_lan_dau_chi_dua_mat_toi_do_lan_sau_moi_gui(p, lan, dia_chi, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot nhắc", chuyen_gia="moi", dat={"shop": "Tiệm Nhắc"})["ma"]
    ma = khach_hoi(dia_chi, lan, tam, "Cậu Tám", "Hộp quà sao đáp: Dạ hộp quà 260.000đ ạ")
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + ma)
    o, nhac = p.get_by_role("textbox", name="Trả lời khách"), p.locator(".kh-ghi")
    expect(nhac).to_have_text(re.compile("Câu này báo giá 260.000đ mà Zero chưa thấy trong tài liệu của tiệm. .+ xem lại giúp."), timeout=15000)
    da_gui = lambda: kho.mot(nao, "SELECT count(*) n FROM kh_tin WHERE cuoc=? AND vai<>'khach'", ma)["n"]  # noqa: E731
    p.wait_for_timeout(600)
    o.press("Enter")
    o.press("Enter")  # lướt tay hai lần liền cũng chưa gửi
    expect(nhac).to_have_class(re.compile("nhin"))
    expect(p.get_by_role("button", name="Gửi dù vậy")).to_be_visible()
    p.wait_for_timeout(500)
    assert da_gui() == 0 and o.input_value() == "Dạ hộp quà 260.000đ ạ"
    o.press("Enter")
    expect(o).to_have_value("")
    expect(p.get_by_role("button", name="Gửi", exact=True)).to_be_visible()
    p.wait_for_timeout(500)
    assert da_gui() == 1
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


def _viet_wiki(nao: str, ten: str, chu: str) -> str:
    p = kho.thu_muc_tep(nao) / "Wiki" / f"{ten}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(chu, "utf-8")
    ghi_chu._soat_luc.pop(nao, None)
    return f"Wiki/{ten}.md"


def test_bat_ghi_chu_cho_bot_o_dau_trang_va_chon_nhieu_trang_mot_luot(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    giao = _viet_wiki(nao, "Giao bánh", "Giao trong 3 km phí 15.000 đ.\n")
    _viet_wiki(nao, "Nhà kho/Bột mì", "Bột mì 22.000 đ một ký, anh Lộc giao thứ Năm.\n")
    _viet_wiki(nao, "Chỗ để xe", "Có bãi để xe hơi bên hông.\n")
    p.set_viewport_size({"width": 1280, "height": 800})
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot Wiki", chuyen_gia="moi", dat={"shop": "Tiệm Wiki"})["ma"]
    p.goto("/#/wiki/" + quote(giao, safe=""))
    nut = p.get_by_role("switch", name="Bot được dùng ghi chú này")
    expect(nut).not_to_be_checked()
    nut.click()
    expect(nut).to_be_checked()
    expect(p.locator(".wiki-bot")).to_contain_text("Bot nói được với khách")
    _viet_wiki(nao, "Giao bánh", "Giao trong 3 km phí 15.000 đ.\nTrả xe ôm 9.700 đ một cuốc.\n")
    p.reload()
    expect(p.locator(".wiki-bot")).to_contain_text("1 dòng mới, bot chưa dùng")
    expect(p.locator(".wiki-bot-moi li")).to_have_text("Trả xe ôm 9.700 đ một cuốc.")
    p.goto("/#/khach/bot/" + bot)
    p.get_by_role("link", name="Chọn ghi chú").click()
    expect(p.locator(".bk-tr-moi")).to_contain_text("9.700")
    p.get_by_label("Tìm ghi chú").fill("bot mi")
    dong = p.locator(".bk-tr > li", has_text="Bột mì")
    expect(dong).to_contain_text("Cân nhắc: nhắc tên anh Lộc, giống giá mua")
    p.get_by_label("Tìm ghi chú").fill("")
    p.locator(".bk-tr > li", has_text="Chỗ để xe").get_by_role("checkbox").check()
    p.locator(".bk-tr > li", has_text="Giao bánh").get_by_role("checkbox").uncheck()
    expect(p.locator(".bk-tr-thanh")).to_contain_text("Thêm 1 ghi chú, bỏ 1 ghi chú")
    p.get_by_role("button", name="Lưu cho bot").click()
    expect(p.get_by_text("Bot đang dùng 1 ghi chú.")).to_be_visible()
    assert [t["ten"] for t in tam.goi("GET", "/api/bot-khach/trang")["ds"] if t["bat"]] == ["Chỗ để xe"]
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


def test_cau_soan_dung_trang_bot_chua_duoc_dung_thi_nhac_ngay_cho_ghi_nguon_va_enter_dau_chua_gui(p, lan, dia_chi, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    _viet_wiki(nao, "Tiệc trà", "Tiệc trà 85.000 đ một người.\n")
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot tiệc", chuyen_gia="moi", dat={"shop": "Tiệm Tiệc"})["ma"]
    ma = khach_hoi(dia_chi, lan, tam, "Cô Tám", 'Tiệc trà sao đáp: Dạ tiệm xem lại ạ biết rồi [Tiệc trà]: {"tra_loi": "Dạ tiệc trà 85.000đ một người ạ", "loai": "hoi", "cau_hoi": [{"hoi": "Tiệc trà sao", "y": "giá tiệc", "dap": "tiệc trà 85.000đ một người", "nguon": "{nguon}"}]}')
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + ma)
    o, nhac = p.get_by_role("textbox", name="Trả lời khách"), p.locator(".kh-nguon .nhac")
    expect(nhac).to_have_text("Giá tiệc: ý này lấy từ trang Tiệc trà, bot chưa được dùng. Đọc kỹ trước khi gửi.", timeout=15000)
    p.wait_for_timeout(600)
    o.press("Enter")
    expect(p.get_by_role("button", name="Gửi dù vậy")).to_be_visible()
    assert kho.mot(nao, "SELECT count(*) n FROM kh_tin WHERE cuoc=? AND vai<>'khach'", ma)["n"] == 0
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


def test_hop_thu_mot_hang_loc_nhieu_nhat_ba_bac_cao_va_loc_them_nam_trong_bang(p, lan, tam):  # noqa: F811
    c = tam.goi("GET", "/api/khach/cuoc")["ds"][0]["ma"]
    tam.goi("PATCH", "/api/khach/cuoc/" + c, nhan=["Khách sỉ"])
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/khach/" + c)
    expect(p.locator(".kh-soan")).to_be_visible()
    do = p.evaluate("""() => { const cao = (s) => [...new Set([...document.querySelectorAll(s)].filter((e) => e.checkVisibility()).map((e) => Math.round(e.getBoundingClientRect().height)))], l = document.querySelector('.kh-trai > .kh-loc');
        return { dau: document.querySelector('.kh-dong').getBoundingClientRect().top - document.querySelector('.kh').getBoundingClientRect().top, cao: cao('.kh :is(button:not(.kh-anh), a.nut, select, input:not([type=checkbox]))'), tran: l.scrollWidth - l.clientWidth, hang: new Set([...l.children].map((e) => e.offsetTop)).size }; }""")
    assert do["dau"] < 100 and len(do["cao"]) <= 3 and do["tran"] <= 0 and do["hang"] == 1, do  # trước: khách đầu tiên cách mép khung 174px, bảy bậc cao
    p.get_by_role("button", name="Lọc thêm").click()
    p.get_by_label("Nhãn", exact=True).select_option("Khách sỉ")
    expect(p.locator(".kh-dong")).to_have_count(1)
    p.keyboard.press("Escape")
    expect(p.get_by_role("button", name="Lọc thêm, đang lọc theo nhãn")).to_be_visible()
    p.locator(".kh-trai").get_by_role("button", name="Tất cả").click()
    expect(p.get_by_role("button", name="Lọc thêm", exact=True)).to_be_visible()
    tam.goi("PATCH", "/api/khach/cuoc/" + c, nhan=[])


def test_khung_chat_tren_website_cung_dang_giay_va_da_go_thi_ra_trang_tu_te(trinh_duyet, lan, dia_chi):  # noqa: F811
    x = trinh_duyet.new_context(viewport={"width": 380, "height": 560}, base_url=dia_chi, color_scheme="light")
    t = x.new_page()
    t.goto("/s/khung/" + lan.k["ngoai"])
    expect(t.locator(".kk-chao")).to_have_text("Dạ em chào anh chị")
    do = t.evaluate("() => { const n = document.querySelector('.kk-gui').getBoundingClientRect(), g = getComputedStyle; return { nut: [n.width, n.height], nen: g(document.getElementById('goc')).backgroundColor, bo: g(document.querySelector('.kk-go')).borderTopLeftRadius, dau: document.querySelector('.kk-dau').offsetHeight }; }")
    assert do["nut"][0] == do["nut"][1] and do["nen"] == "rgb(250, 249, 245)" and do["bo"] in ("20px", "28px") and do["dau"] >= 56, do
    tra = t.goto("/s/khung/w-da-go")
    assert tra.status == 404 and "text/html" in tra.headers["content-type"]
    expect(t.get_by_role("heading", name="Khung chat này không còn.")).to_be_visible()
    x.close()


def test_khach_doi_don_luc_nguoi_dang_sua_tay_thi_khong_bi_de_mat(p, lan, tam):  # noqa: F811
    """Ô sửa mở ra lúc 3 ly, khách nhắn đổi thành 5 ly, người chỉ đổi giờ rồi Lưu: gửi cả đơn là sổ về lại 3 ly."""
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    mon = lambda sl: [{"ten": "Muối Mây lớn", "sl": sl, "gia": 45000, "ghi": ""}]  # noqa: E731
    ma = don_khach._them(nao, "don", kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"]), {"mon": mon(3), "luc": "2 giờ chiều mai", "ten": "Minh", "dien_thoai": "0900000017", "dia_chi": "6 Nguyễn Trãi", "phi": 20000, "ghi": ""})
    khach_doi = lambda **x: kho.sua(nao, "dk_don", ma, nd=json.dumps(json.loads(don_khach.lay(nao, ma)["nd"]) | x, ensure_ascii=False))  # noqa: E731
    nd = lambda: json.loads(don_khach.lay(nao, ma)["nd"])  # noqa: E731
    p.goto("/#/khach/don")
    the = p.locator(f'[data-ma="{ma}"].ung-dung')
    the.get_by_role("button", name="Sửa", exact=True).click()
    khach_doi(mon=mon(5), dia_chi="9 Lê Lai")
    the.get_by_label("Giao lúc").fill("3 giờ chiều mai")
    the.get_by_role("button", name="Lưu").click()
    expect(p.get_by_text("Khách cũng vừa đổi đơn trong lúc này")).to_be_visible()
    assert (nd()["mon"][0]["sl"], nd()["dia_chi"]) == (5, "9 Lê Lai") and nd()["luc"].startswith("3 giờ chiều")
    khach_doi(mon=mon(7))
    loi = tam.goi("PATCH", f"/api/don-khach/{ma}", 409, mon=mon(4), nen={"mon": mon(5)})["loi"]
    assert loi == "Khách vừa đổi trong lúc đang sửa, giờ đơn là: 7 Muối Mây lớn."
    assert nd()["mon"][0]["sl"] == 7
    tam.goi("POST", f"/api/don-khach/{ma}/bo")


@pytest.fixture
def dong_khach(tam, lan):
    """520 cuộc, cũ nhất đang đợi người. Đổ thẳng vào sổ: gửi từng tin qua đường web thì mất cả phút."""
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    ds = [(f"dk{i:04}", f"2026-11-{1 + i // 24:02}T{i % 24:02}:00:00+07:00") for i in range(520)]
    with kho.mo(nao) as con:
        con.executemany("INSERT INTO kh_khach(ma, ten, luc) VALUES(?,?,?)", [(m, f"Khách đông {m[2:]}", luc) for m, luc in ds])
        con.executemany("INSERT INTO kh_cuoc(ma, kenh, ngoai, kieu, khach, cho_luc, luc) VALUES(?,?,?,'rieng',?,?,?)", [(m, lan.k["ma"], m, m, luc if m == "dk0000" else "", luc) for m, luc in ds])
        con.executemany("INSERT INTO kh_tin(ma, cuoc, vai, chu, luc) VALUES(?,?,'khach','quán mở tới mấy giờ',?)", [(m, m, luc) for m, luc in ds])
    yield nao
    for bang, cot in (("kh_tin", "cuoc"), ("kh_cuoc", "ma"), ("kh_khach", "ma")):
        kho.ghi(nao, f"DELETE FROM {bang} WHERE {cot} LIKE 'dk0%'")


def test_nhieu_khach_thi_danh_sach_hoi_so_mot_lan_va_nguoi_doi_lau_nhat_khong_lot(tam, dong_khach, monkeypatch):
    lan_hoi, that, luong = [], kho.doc, threading.get_ident()  # trang của bài khác còn mở cũng hỏi sổ, ở luồng của nó
    with monkeypatch.context() as m:
        m.setattr(kho, "doc", lambda *a: (threading.get_ident() == luong and lan_hoi.append(a[1])) or that(*a))
        khach.danh_sach(dong_khach)
    assert len(lan_hoi) < 20  # không hỏi sổ riêng cho từng cuộc
    r = tam.goi("GET", "/api/khach/cuoc?loc=cho")
    assert "dk0000" in [c["ma"] for c in r["ds"]] and r["dem"]["cho"] == tam.goi("GET", "/api/khach/dem")["cho"]


def test_cuon_toi_dau_danh_sach_dai_toi_do_va_cot_ho_so_giu_cho_san(p, lan, dong_khach):  # noqa: F811
    p.set_viewport_size({"width": 1440, "height": 900})
    p.goto("/#/khach")
    ds, giua = p.locator(".kh-ds"), p.locator(".kh-giua")
    expect(p.locator(".kh-dong").first).to_be_visible()
    if "co-cuoc" in p.locator(".kh").get_attribute("class"):  # có khách đang đợi thì trang mở sẵn cuộc đó
        p.evaluate("document.querySelector('.kh').classList.remove('co-cuoc')")
    truoc = giua.bounding_box()
    for _ in range(12):
        ds.evaluate("(o) => { o.scrollTop = o.scrollHeight; }")
        p.wait_for_timeout(150)
    assert p.locator(".kh-dong").count() > 500
    p.locator(".kh-dong[data-ma=dk0005]").click()
    expect(p.locator(".kh-phai")).not_to_be_empty()
    assert giua.bounding_box() == truoc


def test_tim_don_trong_moi_don_va_don_doi_xac_nhan_cu_nhat_van_toi_duoc(p, lan, tam):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE kenh=?", lan.k["ma"])
    nd = lambda i: json.dumps({"mon": [{"ten": "Bánh mochi" if i == 0 else "Bánh su", "sl": 1, "gia": 9000, "ghi": ""}], "luc": "", "ghi": "", "ten": f"Người {i}", "dien_thoai": "0987000111" if i == 0 else "0987999999", "dia_chi": "1 Lê Lai", "phi": 0}, ensure_ascii=False)  # noqa: E731
    with kho.mo(nao) as con:
        con.executemany("INSERT INTO dk_don(ma, so, kieu, cuoc, khach, kenh, nd, trang_thai, luc) VALUES(?,?,'don','',?,?,?,'nhap','2026-12-01T08:00:00+07:00')", [(f"td{i:04}", 9000 + i, c["khach"], c["kenh"], nd(i)) for i in range(260)])
    try:
        for tim in ("0987000111", "mochi", "nguoi 0", "9000"):
            assert "td0000" in [d["ma"] for d in tam.goi("GET", f"/api/don-khach?loc=nhap&tim={quote(tim)}")["ds"]]
        assert not tam.goi("GET", "/api/don-khach?tim=mon")["ds"]  # không tìm trúng tên ô trong sổ
        p.goto("/#/khach/don")
        p.get_by_label("Tìm đơn").fill("0987000111")
        expect(p.locator(".ung-dung", has_text="Bánh mochi")).to_be_visible()
        p.get_by_label("Tìm đơn").fill("")
        p.get_by_role("button", name="Xem thêm đơn cũ hơn").click()
        expect(p.locator(".ung-dung", has_text="Bánh mochi")).to_be_visible()
    finally:
        kho.ghi(nao, "DELETE FROM dk_don WHERE ma LIKE 'td0%'")


def test_roi_cuoc_dang_cho_cau_soan_thi_nha_duong_noi(p, lan, dia_chi, tam):  # noqa: F811
    """Trình duyệt chỉ có sáu đường tới Zero: mỗi khách vừa lật qua mà giữ một đường đợi model viết xong thì trang mở sau phải xếp hàng."""
    import httpx
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot sẵn", chuyen_gia="moi", dat={"shop": "Tiệm Sẵn"})["ma"]
    dang, bo = [], []
    p.on("requestfailed", lambda r: "/bot-khach/soan/" in r.url and bo.append(r.url))
    p.route("**/api/bot-khach/soan/**", dang.append)  # model viết mãi chưa xong
    try:
        with httpx.Client(base_url=f"{dia_chi}/s/khung/{lan.k['ngoai']}") as web:
            web.headers["X-Phien"] = web.post("/vao").json()["phien"]
            web.post("/tin", json={"chu": "Bánh còn không ạ, em đợi nãy giờ", "ma_tin": uuid.uuid4().hex}).raise_for_status()
        c = kho.mot(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT ma FROM kh_cuoc ORDER BY rowid DESC LIMIT 1")["ma"]
        p.goto("about:blank")
        p.goto(f"/#/khach/{c}")
        expect(p.get_by_text("Zero đang soạn sẵn câu trả lời")).to_be_visible()
        assert dang and not bo
        p.evaluate("location.hash = '#/khach/don'")
        expect(p.get_by_label("Tìm đơn")).to_be_visible()
        p.wait_for_timeout(200)
        assert len(bo) == len(dang)
    finally:
        tam.goi("DELETE", f"/api/bot-khach/{bot}")
