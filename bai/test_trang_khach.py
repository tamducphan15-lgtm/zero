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
    p.get_by_role("group", name="Lọc đơn").get_by_role("button", name="Đã xác nhận").click()
    the.get_by_role("button", name="Sửa").click()
    gia.fill("30k")
    p.get_by_role("button", name="Lưu").click()
    expect(the).to_contain_text("khách chưa có bản mới")
    the.get_by_role("button", name="Gửi khách bản mới").click()
    expect(the).not_to_contain_text("khách chưa có bản mới")
    lan.nhan("Cảm ơn tiệm, còn bánh kem không?")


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
