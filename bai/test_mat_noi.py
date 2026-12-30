"""Zero tắt giữa chừng rồi tự mở lại: trang nói đúng điều đang xảy ra, giữ câu đang gõ, tự nối lại và tự gỡ lời báo."""
import re

import pytest
from playwright.sync_api import expect
from test_trang import trinh_duyet  # noqa: F401

DANG_MO = "Zero đang tự mở lại, chừng mười giây."


@pytest.fixture
def t(trinh_duyet, dia_chi):  # noqa: F811
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 720}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    t = x.new_page()
    t.goto("/")
    t.wait_for_selector(".soan textarea")
    yield t
    x.close()


def tat(t):  # chặn ở cả ngữ cảnh: máy đông thì thợ nền của trang vào việc giữa bài, và `page.route` không thấy lời gọi đi qua nó
    t.context.route("**/api/**", lambda r: r.abort())


def len_lai(t):
    t.context.unroute("**/api/**")
    t.unroute("**/api/**")


def test_gui_luc_mat_noi_thi_giu_cau_va_loi_bao_tu_mat_khi_noi_lai(t):
    tat(t)
    o = t.locator(".soan textarea")
    o.fill("Soạn tin nhắn cho chị Lan")
    o.press("Enter")
    loi = t.locator(".bao.loi")
    expect(loi).to_contain_text(DANG_MO)
    expect(loi).to_contain_text("Chữ đang gõ vẫn còn ở ô soạn.")
    expect(loi).not_to_contain_text("Zero.cmd")
    expect(o).to_have_value("Soạn tin nhắn cho chị Lan")
    len_lai(t)
    expect(t.locator(".bao-noi", has_text="Nối lại rồi.")).to_be_visible()
    expect(loi).to_have_count(0)
    expect(t.locator(".bao-noi")).to_have_count(0)
    expect(o).to_have_value("Soạn tin nhắn cho chị Lan")


def test_gui_cau_dau_luc_mat_noi_thi_man_chao_con_nguyen_noi_lai_thi_noi_la_cau_chua_gui(t):
    tat(t)
    o = t.locator(".soan textarea")
    o.fill("noi Đã tới nơi")
    o.press("Enter")
    expect(t.locator(".bao.loi")).to_contain_text(DANG_MO)
    expect(t.locator(".chao-ban h1")).to_be_visible()
    expect(t.locator(".chat")).to_have_class(re.compile("man-chao"))
    expect(t.locator(".tin")).to_have_count(0)
    len_lai(t)
    bao = t.locator(".bao-noi", has_text="chưa gửi, còn nguyên ở ô soạn")
    expect(bao).to_be_visible()
    expect(o).to_have_value("noi Đã tới nơi")
    bao.get_by_role("button", name="Gửi lại").click()
    expect(t.locator(".zero .van-ban")).to_have_text("Đã tới nơi")
    expect(o).to_have_value("")


def test_loi_bao_noi_va_trang_dang_doi_cung_tu_lanh(t):
    tat(t)
    t.goto("/#/tep")
    trong_trang, noi = t.locator(".trang .bao.loi", has_text=DANG_MO), t.locator(".bao-noi.loi", has_text=DANG_MO)
    expect(trong_trang.first).to_be_visible()
    t.evaluate("import('/web/js/goi.js').then((m) => m.lay('/viec')).catch((e) => import('/web/js/dom.js').then((d) => d.baoLoi(e)))")
    expect(noi).to_be_visible()
    len_lai(t)
    expect(noi).to_have_count(0)
    expect(trong_trang).to_have_count(0)  # tự bấm Thử lại
    expect(t.locator(".trang")).not_to_contain_text("Zero đang tự mở lại")


def test_qua_mot_phut_moi_chi_cach_mo_tay(t):
    tat(t)
    o = t.locator(".soan textarea")
    o.fill("a")
    o.press("Enter")
    loi = t.locator(".bao.loi")
    expect(loi).to_contain_text(DANG_MO)
    t.evaluate("{ const that = Date.now; Date.now = () => that() + 61000; }")
    expect(loi).to_contain_text(re.compile("Zero vẫn chưa mở lại được.*để yên.*Zero vẫn đang tự thử.*bấm đúp Zero.cmd"))  # tự mở lại trước, mở tay là cách cuối
    len_lai(t)
    expect(loi).to_have_count(0)


def test_dang_tu_mo_lai_thi_trong_yen_qua_lau_moi_thanh_loi(t):
    nen = "(o) => getComputedStyle(o).backgroundColor"
    mau = lambda bien: t.evaluate("(b) => { const o = document.createElement('i'); o.style.background = `var(${b})`; document.body.append(o); const m = getComputedStyle(o).backgroundColor; o.remove(); return m; }", bien)  # noqa: E731
    tat(t)
    t.goto("/#/tep")
    loi, noi = t.locator(".trang .bao.loi").first, t.locator(".bao-noi.loi")
    t.evaluate("import('/web/js/goi.js').then((m) => m.lay('/viec')).catch((e) => import('/web/js/dom.js').then((d) => d.baoLoi(e)))")
    expect(noi).to_be_visible()
    expect(loi).to_have_attribute("role", "status")
    assert loi.evaluate(nen) == mau("--mat-re")
    expect(loi.locator("> svg")).to_have_count(0)  # tam giác cảnh báo
    expect(noi.locator("> svg")).to_have_count(0)
    t.evaluate("{ const that = Date.now; Date.now = () => that() + 61000; }")
    expect(loi).to_have_attribute("role", "alert")
    expect(loi).to_contain_text("bấm đúp Zero.cmd")  # lời trong trang cũng có cách làm, không chỉ lời nổi
    assert loi.evaluate(nen) == mau("--danger-wash")
    expect(loi.locator("> svg")).to_have_count(1)
    expect(noi.locator("> svg")).to_have_count(1)
    len_lai(t)
    expect(t.locator("[role=alert].bao, .bao-noi.loi")).to_have_count(0)


def test_duong_tu_xa_tra_loi_thay_zero_cung_la_mat_noi(t):
    t.route("**/api/**", lambda r: r.fulfill(status=502, body="<html>Bad gateway</html>", content_type="text/html"))
    t.goto("/#/tep")
    expect(t.locator(".trang .bao.loi").first).to_contain_text(DANG_MO)
    len_lai(t)
    expect(t.locator(".trang .bao.loi")).to_have_count(0)


def test_mo_zero_luc_no_dang_tat_thi_van_ra_vo_trang_va_tu_vao(t):
    t.wait_for_function("navigator.serviceWorker.controller")
    t.reload()
    t.wait_for_selector(".soan textarea")
    t.context.route(re.compile(r".*"), lambda r: r.abort())
    t.reload()
    expect(t.locator("body")).to_contain_text(DANG_MO)
    t.context.unroute(re.compile(r".*"))
    expect(t.locator(".chao-ban h1")).to_contain_text("Tâm")


def test_mo_trang_luc_zero_dang_mo_lai_thi_thanh_ben_khong_noi_la_chua_co_cuoc_nao(t):
    """Anh Tâm gặp ngày 26/12/2026: bấm Cập nhật xong, thanh bên ghi "Chưa có cuộc nào." trong lúc Zero khởi động lại."""
    t.request.post("/api/hoi-thoai").json()
    ma = t.request.post("/api/hoi-thoai").json()["ma"]
    t.request.patch(f"/api/hoi-thoai/{ma}", data={"ten": "Sổ quầy tuần này"})
    t.route("**/api/hoi-thoai?**", lambda r: r.abort())
    t.goto("/#/model")
    t.reload()
    expect(t.locator(".trang")).to_be_visible()
    t.evaluate("location.hash = '#/viec'")
    t.evaluate("location.hash = '#/tro-chuyen'")
    t.wait_for_timeout(600)
    expect(t.get_by_text("Chưa có cuộc nào.")).to_have_count(0)
    t.unroute("**/api/hoi-thoai?**")
    expect(t.locator(".ht-dong", has_text="Sổ quầy tuần này")).to_be_visible()


def test_hai_noi_gui_cung_luc_thi_noi_nao_cung_thay_cau_cua_noi_kia(trinh_duyet, dia_chi, tam):  # noqa: F811
    """Trang vừa tự gửi thì coi lần đổi kế tiếp là của mình, nên câu của máy kia lọt vào đúng lúc đó là mất khỏi màn tới khi mở lại cuộc."""
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    tam.hoi("noi mở đầu", ht)  # đợi xong: nhắn lúc câu trước còn đang làm thì chữ vào thẳng câu đó, không thành câu mới
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 720}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    t = x.new_page()
    giu, tha = [], []
    t.route("**/api/bao*", lambda r: r.continue_() if tha else giu.append(r))
    t.goto("/#/tro-chuyen/" + ht)
    expect(t.locator(".tin.zero")).to_have_count(1)
    t.locator(".soan textarea").fill("noi câu máy này")
    t.keyboard.press("Enter")
    expect(t.locator(".tin.zero")).to_have_count(2)
    tam.hoi("noi câu máy kia", ht)
    tha.append(1)
    giu[-1].continue_()
    expect(t.locator(".trong, .tin").filter(has_text="câu máy kia").first).to_be_visible()
    x.close()
