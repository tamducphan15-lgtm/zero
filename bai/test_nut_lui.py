"""Nút lùi đóng lớp nổi trên cùng, trang phía sau đứng yên. Đóng cách khác thì không để lại nấc thừa: lùi một lần là về đúng trang trước."""
import pytest
from playwright.sync_api import expect
from test_khung_nhin import trang_cua
from test_trang import p, trinh_duyet  # noqa: F401

LUI = "() => new Promise((s) => { history.back(); setTimeout(s, 250); })"
MO_HOP = "async (ten) => { const { hop } = await import('/web/js/dom.js'); window['hop' + ten] = hop(ten, 'Chữ trong hộp'); }"


def lui(t):
    t.evaluate(LUI)


def tai_viec(t):
    """Đi Của tôi rồi Việc, để có trang trước mà lùi về."""
    t.evaluate("location.hash = '#/cua-toi'")
    expect(t.locator(".trang")).to_have_attribute("data-ma", "cua-toi")
    t.evaluate("location.hash = '#/viec'")
    expect(t.locator(".bv-cong")).to_be_visible()
    t.evaluate("window.dauTrang = document.querySelector('.trang-cuon')")


dung_yen = "() => location.hash === '#/viec' && window.dauTrang === document.querySelector('.trang-cuon')"


def test_lui_dong_hop_thoai_trang_sau_dung_yen_lui_nua_moi_ve_trang_truoc(p):  # noqa: F811
    tai_viec(p)
    p.evaluate(MO_HOP, "A")
    lui(p)
    expect(p.locator("dialog")).to_have_count(0)
    assert p.evaluate(dung_yen)
    p.evaluate("history.forward()")  # bấm tới: hộp không hiện lại, trang vẫn đó
    p.wait_for_timeout(250)
    assert p.evaluate(dung_yen) and p.locator("dialog").count() == 0
    lui(p)
    assert p.evaluate("location.hash") == "#/cua-toi"


@pytest.mark.parametrize("cach", ["x", "esc", "ngoai"])
def test_dong_cach_khac_thi_khong_de_lai_nac_thua(p, cach):  # noqa: F811
    tai_viec(p)
    p.evaluate(MO_HOP, "A")
    match cach:
        case "x":
            p.locator("dialog").get_by_role("button", name="Đóng").click()
        case "esc":
            p.keyboard.press("Escape")
        case _:
            p.mouse.click(5, 5)
    expect(p.locator("dialog")).to_have_count(0)
    p.wait_for_timeout(200)
    assert p.evaluate(dung_yen)
    lui(p)
    assert p.evaluate("location.hash") == "#/cua-toi"


def test_hop_trong_hop_lui_dong_tung_cai(p):  # noqa: F811
    tai_viec(p)
    p.evaluate(MO_HOP, "A")
    p.evaluate(MO_HOP, "B")
    lui(p)
    expect(p.locator("dialog")).to_have_count(1)
    expect(p.locator("dialog h2")).to_have_text("A")
    lui(p)
    expect(p.locator("dialog")).to_have_count(0)
    assert p.evaluate(dung_yen)
    # Đóng hộp ngoài rồi mở ngay hộp khác: vẫn chỉ một nấc
    p.evaluate("async () => { const { hop } = await import('/web/js/dom.js'); const a = hop('C'); hop('D'); a.close(); hop('E').close(); }")
    p.wait_for_timeout(300)
    lui(p)
    expect(p.locator("dialog")).to_have_count(0)
    assert p.evaluate(dung_yen)
    lui(p)
    assert p.evaluate("location.hash") == "#/cua-toi"


@pytest.mark.parametrize("cu", [False, True], ids=["moi", "trinh_duyet_cu"])  # trình duyệt cũ: chưa có window.navigation
@pytest.mark.parametrize("cach", ["lien_ket", "dong_roi_sang", "long_nhau"])
def test_sang_trang_tu_trong_hop_thi_lui_ve_thang_trang_cu(p, cach, cu):  # noqa: F811
    if cu:
        p.add_init_script("Object.defineProperty(window, 'navigation', { value: undefined })")
        p.reload()
    tai_viec(p)
    p.evaluate("""async (cach) => { const { hop, h } = await import('/web/js/dom.js'); const d = hop('A', h('a', { href: '#/tep' }, 'Sang tệp'), h('button', { onclick: () => { d.close(); location.hash = '#/tep'; } }, 'Đóng rồi sang'));
        if (cach === 'long_nhau') hop('B', h('a', { href: '#/tep' }, 'Sang tệp')); }""", cach)
    p.locator("dialog").last.get_by_text("Đóng rồi sang" if cach == "dong_roi_sang" else "Sang tệp", exact=True).click()
    expect(p.locator("dialog")).to_have_count(0)
    expect(p.locator(".trang")).to_have_attribute("data-ma", "tep")
    p.wait_for_timeout(200)
    assert p.evaluate("location.hash") == "#/tep"
    lui(p)
    expect(p.locator(".bv-cong")).to_be_visible()
    assert p.evaluate("location.hash") == "#/viec"
    lui(p)
    assert p.evaluate("location.hash") == "#/cua-toi"


def test_lui_luc_hop_dang_gui_thi_viec_van_xong_va_hong_thi_van_bao(p):  # noqa: F811
    tai_viec(p)
    p.evaluate("""async () => { const { hop, bieuMau } = await import('/web/js/dom.js'); window.gui = {};
        hop('A', bieuMau([], 'Gửi', () => new Promise((s, r) => { window.gui.hong = () => r({ loi: 'Mạng đứt giữa chừng.' }); }))); }""")
    p.locator("dialog").get_by_role("button", name="Gửi").click()
    lui(p)
    expect(p.locator("dialog")).to_have_count(0)
    p.evaluate("window.gui.hong()")
    expect(p.locator(".bao-noi")).to_contain_text("Mạng đứt giữa chừng.")
    assert p.evaluate(dung_yen)


def test_lui_dong_o_tim_nhanh_va_chon_mot_dong_thi_lui_ve_trang_cu(p):  # noqa: F811
    tai_viec(p)
    p.keyboard.press("Control+k")
    expect(p.locator(".tim-nhanh")).to_be_visible()
    lui(p)
    expect(p.locator(".tim-nhanh")).to_have_count(0)
    assert p.evaluate(dung_yen)
    p.keyboard.press("Control+k")
    p.keyboard.type("tệp")
    p.locator(".tim-nhanh").get_by_role("option", name="Tệp", exact=True).first.click()
    expect(p.locator(".trang")).to_have_attribute("data-ma", "tep")
    p.wait_for_timeout(200)
    lui(p)
    assert p.evaluate("location.hash") == "#/viec"


def test_dong_hop_roi_mo_lai_dung_hop_do_bang_ctrl_k_ngay_van_hien(p):  # noqa: F811
    """Hộp đóng là địa chỉ đổi theo; chọn lại đúng địa chỉ cũ ngay lúc đó là sang trang, không phải lùi."""
    hop = p.get_by_role("dialog", name="Thêm người")
    p.context.new_cdp_session(p).send("Emulation.setCPUThrottlingRate", {"rate": 6})  # máy chậm: bấm chen được vào giữa lúc lùi và lúc trang biết là đã lùi
    for _ in range(8):
        p.keyboard.press("Control+k")
        p.keyboard.type("them nguoi")
        p.keyboard.press("Enter")
        expect(hop.get_by_label("Tên", exact=True)).to_be_focused()
        p.keyboard.press("Escape")
    expect(hop).to_have_count(0)


def test_dia_chi_doi_dung_luc_hop_dang_dong_thi_trang_khong_ve_cho_cu(p):  # noqa: F811
    """Bấm Bắt đầu trong hộp: hộp đóng, cuộc mới nhận mã vài mili giây sau. Trễ kiểu nào trang cũng ở lại chỗ mới."""
    tai_viec(p)
    hong = p.evaluate("""async () => { const { hop } = await import('/web/js/dom.js'), nghi = (ms) => new Promise((s) => setTimeout(s, ms)), hong = [];
        for (let i = 0; i < 60; i++) { hop('A').close(); await nghi(i % 15); history.replaceState(history.state, '', '#/viec?thu=' + i); await nghi(120);
            if (location.hash !== '#/viec?thu=' + i || history.state?.nac || window.dauTrang !== document.querySelector('.trang-cuon')) { hong.push([i, location.hash]); window.dauTrang = document.querySelector('.trang-cuon'); } }
        return hong; }""")
    assert hong == []


def test_sang_trang_dung_luc_hop_dang_dong_thi_toi_noi_va_lui_ve_dung_trang(p):  # noqa: F811
    tai_viec(p)
    hong = p.evaluate("""async () => { const { hop } = await import('/web/js/dom.js'), nghi = (ms) => new Promise((s) => setTimeout(s, ms)), hong = [];
        for (let i = 0; i < 45; i++) { hop('A').close(); await nghi(i % 15); location.hash = '#/tep'; await nghi(200); const toi = location.hash; history.back(); await nghi(200);
            if (toi !== '#/tep' || location.hash !== '#/viec') { hong.push([i, toi, location.hash]); location.hash = '#/viec'; await nghi(200); } }
        return hong; }""")
    assert hong == []


def test_tai_lai_trang_luc_hop_dang_mo_thi_khong_con_nac_thua(p):  # noqa: F811
    tai_viec(p)
    p.evaluate(MO_HOP, "A")
    p.reload()
    expect(p.locator(".bv-cong")).to_be_visible()
    p.wait_for_timeout(300)
    lui(p)
    assert p.evaluate("location.hash") == "#/cua-toi"


@pytest.fixture
def dt(trinh_duyet, dia_chi):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, "Tâm", 390, 844, has_touch=True)
    yield t
    t.context.close()


def test_dien_thoai_ngan_keo_bang_chon_va_loc_deu_dong_bang_nut_lui(dt):
    tai_viec(dt)
    dt.get_by_role("button", name="Mở danh sách").tap()
    dt.locator(".nut-nguoi").tap()
    expect(dt.locator(".menu-nguoi")).to_be_visible()
    dt.wait_for_function("history.state?.nac === 2")  # bảng hiện trước khi trình duyệt báo là đã mở: tay người không lùi kịp trong khoảng đó
    lui(dt)
    expect(dt.locator(".menu-nguoi")).to_be_hidden()
    assert dt.evaluate("document.body.classList.contains('mo-ngan')")
    dt.locator(".nut-chuong").tap()
    expect(dt.locator(".bang-chuong")).to_be_visible()
    lui(dt)
    expect(dt.locator(".bang-chuong")).to_be_hidden()
    lui(dt)
    assert not dt.evaluate("document.body.classList.contains('mo-ngan')") and dt.evaluate(dung_yen)
    # Từ ngăn kéo sang trang khác: lùi về đúng trang cũ, ngăn vẫn đóng
    dt.get_by_role("button", name="Mở danh sách").tap()
    dt.locator(".cac-muc").get_by_role("link", name="Tài liệu").tap()
    expect(dt.locator(".trang")).to_have_attribute("data-ma", "tep")
    dt.wait_for_timeout(250)
    lui(dt)
    assert dt.evaluate("location.hash") == "#/viec" and not dt.evaluate("document.body.classList.contains('mo-ngan')")


def test_dien_thoai_chon_o_bang_doi_dia_chi_thi_trang_giu_dieu_vua_chon(dt):
    """Lọc bằng một bảng đang mở: địa chỉ đổi trong lúc bảng còn mở, bảng đóng thì trang vẫn ở đúng chỗ vừa chọn, không vẽ lại."""
    tai_viec(dt)
    dt.evaluate("""async () => { const { h } = await import('/web/js/dom.js'); const m = h('div', { popover: 'auto', id: 'thu' }, h('button', { onclick: () => { m.hidePopover(); history.replaceState(history.state, '', '#/viec?loc=xong'); } }, 'Đã xong'));
        document.querySelector('.trang-cuon').append(m); m.showPopover(); }""")
    dt.wait_for_timeout(100)
    dt.locator("#thu button").tap()
    dt.wait_for_timeout(250)
    assert dt.evaluate("location.hash === '#/viec?loc=xong' && window.dauTrang === document.querySelector('.trang-cuon') && !history.state?.nac")
    lui(dt)
    assert dt.evaluate("location.hash") == "#/cua-toi"


def test_dien_thoai_doi_bo_nao_thi_ve_man_chao_cua_bo_nao_moi(dt, tam):
    nao = tam.goi("POST", "/api/bo-nao", ten="Sổ lùi")
    ma = nao.get("ma") or next(b["ma"] for b in tam.goi("GET", "/api/bo-nao")["ds"] if b["ten"] == "Sổ lùi")
    ht = tam.gui("Chào")[0]
    dt.goto(f"/#/tro-chuyen/{ht}")
    dt.reload()
    expect(dt.locator(".tin").first).to_be_visible()
    dt.get_by_role("button", name="Mở danh sách").tap()
    dt.locator(".nut-nguoi").tap()
    dt.locator(".mn-nao").get_by_role("button", name="Sổ lùi").tap()
    expect(dt.locator(".ten-nao")).to_have_text("Sổ lùi")
    dt.wait_for_timeout(300)
    assert dt.evaluate("location.hash") == "#/tro-chuyen" and not dt.evaluate("document.body.classList.contains('mo-ngan')")
    expect(dt.locator(".chat.man-chao")).to_be_visible()
    tam.goi("DELETE", f"/api/bo-nao/{ma}")
