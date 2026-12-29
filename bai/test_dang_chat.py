"""Dáng của trang Trò chuyện, trong trình duyệt thật: tên cuộc ở đầu cột, ô soạn có dấu cộng và tên model, câu trả lời là chữ có chân trên nền trang."""
import json
import re

import pytest
from playwright.sync_api import expect
from test_ban_sang import XO
from test_trang import p, trinh_duyet  # noqa: F401


def hoi(p, cau: str) -> None:  # noqa: F811
    p.locator(".soan textarea").fill(cau)
    p.keyboard.press("Enter")
    expect(p.locator(".zero .tin-nut").last).to_be_visible(timeout=15_000)


def kieu(p, chon: str, ten: str) -> str:  # noqa: F811
    return p.locator(chon).first.evaluate("(e, t) => getComputedStyle(e)[t]", ten)


def test_bam_ten_cuoc_o_dau_cot_la_doi_duoc_ten_esc_thi_thoi(p, tam):  # noqa: F811
    hoi(p, "noi Xin chào.")
    ten, o = p.locator(".ten-cuoc"), p.get_by_role("textbox", name="Tên cuộc trò chuyện")
    ten.click()
    o.fill("Bỏ dở")
    o.press("Escape")
    expect(ten).not_to_have_text("Bỏ dở")
    ten.click()
    o.fill("Sổ quán hai")
    o.press("Enter")
    expect(ten).to_have_text("Sổ quán hai")
    p.wait_for_load_state("networkidle")
    assert "Sổ quán hai" in [c["ten"] for c in tam.goi("GET", "/api/hoi-thoai")]
    p.route("**/api/hoi-thoai", lambda r: (p.wait_for_timeout(700), r.continue_()))  # danh sách bên trái về chậm hơn đầu cuộc
    p.reload()
    expect(ten).to_have_text("Sổ quán hai")
    p.get_by_role("button", name="Tuỳ chọn cho cuộc này").click()
    p.get_by_role("menuitem", name="Đổi tên").click()  # đổi ngay tại đây, không nhảy sang danh sách
    expect(o).to_be_focused()


def test_dau_cong_gom_moi_thu_them_vao_cau(p, tmp_path):  # noqa: F811
    cong, o = p.get_by_role("button", name="Thêm tệp"), p.locator(".soan textarea")
    cong.click()
    for ten in ("Đính tệp hoặc ảnh", "Gọi thoại với Zero", "Gọi một chuyên gia", "Ứng dụng"):
        expect(p.get_by_role("menuitem", name=ten)).to_be_visible()
    p.get_by_role("menuitem", name="Dùng lệnh").click()
    expect(p.locator(".bang-lenh li").first).to_contain_text("/ke-hoach")
    o.fill("đang gõ dở")
    cong.click()
    expect(p.get_by_role("menuitem", name="Đính tệp hoặc ảnh")).to_be_visible()
    expect(p.get_by_role("menuitem", name="Dùng lệnh")).to_have_count(0)  # lệnh chỉ đứng đầu câu, bấm vào là mất chữ đang gõ
    (tmp_path / "bang.txt").write_text("x")
    with p.expect_file_chooser() as c:
        p.get_by_role("menuitem", name="Đính tệp hoặc ảnh").click()
    c.value.set_files(tmp_path / "bang.txt")
    expect(p.locator(".tep-the")).to_contain_text("bang")
    expect(o).to_have_value("đang gõ dở")


def test_ten_model_canh_nut_gui_doi_rieng_cho_cuoc_nay(p):  # noqa: F811
    m = p.locator(".soan-model")
    m.click()
    don = p.get_by_role("menu", name="Model cho cuộc này")
    expect(don.get_by_role("menuitemradio", name="Theo bộ não")).to_have_attribute("aria-checked", "true")
    chon = don.get_by_role("menuitemradio").nth(1)
    ten = chon.locator("span").first.evaluate("e => e.firstChild.textContent")
    chon.click()
    expect(don).to_be_hidden()
    expect(m).to_have_text(ten)
    hoi(p, "noi Xin chào.")  # cuộc mới có mã rồi vẫn giữ lựa chọn
    p.reload()
    expect(m).to_have_text(ten)
    expect(m).to_have_class(re.compile("co-model"))
    p.goto("/#/tro-chuyen")
    expect(m).not_to_have_class(re.compile("co-model"))


BANG = "Lãi **6.985.000 đ**, nếu cuối tháng vẫn bán chắc như vầy thì tuyệt.\n\n| Món | Thêm | Ngày | Còn lại |\n|---|---|---|---|\n| Cà phê | 5 | 21/12 | -2.850.000 đ |\n| Trà | 10 | 22/12 | +300.000 đ |"


@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
def test_cau_tra_loi_chu_co_chan_khong_khung_bang_chi_ke_ngang_so_canh_phai(p, rong, cao):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": cao})
    hoi(p, "khoi " + json.dumps(BANG, ensure_ascii=False))
    assert "serif" in kieu(p, ".zero > .van-ban", "fontFamily").split(",")[-1] and kieu(p, ".zero > .van-ban", "fontFamily") != kieu(p, ".bong-nguoi", "fontFamily")
    assert kieu(p, ".zero > .van-ban", "backgroundColor") == "rgba(0, 0, 0, 0)" and "lining-nums" in kieu(p, ".zero > .van-ban", "fontVariantNumeric")
    assert kieu(p, ".zero td", "fontFamily") == kieu(p, ".bong-nguoi", "fontFamily")
    assert (kieu(p, ".zero td", "borderLeftWidth"), kieu(p, ".zero td", "borderRightWidth"), kieu(p, ".zero td", "borderBottomWidth")) == ("0px", "0px", "1px")
    assert p.locator(".zero tbody tr").first.locator("td").evaluate_all("(c) => c.map((x) => getComputedStyle(x).textAlign)") == ["left", "right", "left", "right"]  # ngày không phải số để so
    assert p.locator(".zero .tin-mat").count() == 1
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("chon", [".chao-ban h1", ".zero > .van-ban > p"])
def test_chu_co_chan_du_dau_tieng_viet_khong_muon_chu_phong_khac(p, chon):  # noqa: F811
    hoi(p, "noi Nếu chắc buổi tối bán được ít nhất 10 ly thì cứ thuê, vốn vẫn đủ.") if "zero" in chon else p.evaluate("document.querySelector('.chao-ban h1').textContent = 'Chào buổi chiều, tối, nếu chắc vốn'")
    p.evaluate("document.fonts.ready.then(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))))")  # chưa vẽ thì trình duyệt chưa biết dùng phông nào
    c = p.context.new_cdp_session(p)
    c.send("DOM.enable")
    c.send("CSS.enable")
    nut = c.send("DOM.querySelector", {"nodeId": c.send("DOM.getDocument")["root"]["nodeId"], "selector": chon})["nodeId"]
    assert len({f["familyName"] for f in c.send("CSS.getPlatformFontsForNode", {"nodeId": nut})["fonts"]}) == 1


def test_bang_rong_hon_khung_thi_cuon_ngang_mep_con_khuat_mo_dan(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    cot = " | ".join(f"Cột rất dài số {i}" for i in range(8))
    hoi(p, "khoi " + json.dumps(f"| {cot} |\n|{'---|' * 8}\n| {' | '.join(['chữ'] * 8)} |", ensure_ascii=False))
    k = p.locator(".zero .khung-bang")
    expect(k).to_have_class(re.compile(r"\bcon\b"))
    k.evaluate("e => { e.scrollLeft = 1e6; }")
    expect(k).not_to_have_class(re.compile(r"\bcon\b"))
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_hoi_chuyen_gia_thi_mat_dang_nghi_la_mat_cua_nguoi_do(p, tam, tmp_path):  # noqa: F811
    cg = tam.goi("POST", "/api/chuyen-gia", ten="Kế toán Mây", mo_ta="Tính sổ", vai="Tính cho đúng.")["ma"]
    p.goto(f"/#/tro-chuyen/cg.{cg}")
    mat = p.locator(".mo-dau .mat-trung")
    expect(mat).to_be_visible()
    tep = tmp_path / "xong.txt"
    p.locator(".soan textarea").fill(f"nghi {tep.as_posix()}")
    p.keyboard.press("Enter")
    nghi = p.locator(".tin.zero.song .tin-mat .mat-trung")
    expect(nghi).to_be_visible()
    zero = p.evaluate("""async () => { const { matTrung } = await import("/web/js/linh-vat/mat.js"); return matTrung(null, { co: 22, tam: "nghi" }).outerHTML; }""")
    assert nghi.evaluate("e => e.innerHTML") not in zero
    tep.write_text("x")
    expect(p.locator(".zero .tin-nut")).to_be_visible(timeout=15_000)


def test_mo_cuoc_dai_tren_dien_thoai_khong_xo(trinh_duyet, dia_chi, tam):  # noqa: F811
    ma = tam.gui("noi Đoạn một của câu trả lời dài. ")
    tam.nghe(ma[1])
    for i in range(4):  # từ bốn câu hỏi thì có hàng mục lục ở đầu cột
        r = tam.goi("POST", f"/api/hoi-thoai/{ma[0]}/tin", chu=f"noi {'Câu trả lời dài. ' * 40}{i}")
        tam.nghe(r["tin_zero"]["ma"])
    x = trinh_duyet.new_context(viewport={"width": 390, "height": 844}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    x.add_init_script(XO)
    t = x.new_page()
    t.route("**/api/hoi-thoai/*", lambda r: (t.wait_for_timeout(500), r.continue_()))
    t.goto("/#/tro-chuyen/" + ma[0])
    expect(t.get_by_role("button", name=re.compile("^Mục lục"))).to_be_visible()
    t.wait_for_timeout(600)
    assert sum(e[0] for e in t.evaluate("xo")) < 0.02, t.evaluate("xo")
    x.close()


def test_chu_mo_trong_o_soan_theo_cach_goi(p, tam):  # noqa: F811
    o = p.locator(".soan textarea")
    tam.goi("PUT", "/api/toi", goi="")
    p.reload()
    expect(o).to_have_attribute("placeholder", "Hôm nay Zero giúp gì cho anh chị?")
    p.get_by_role("group", name="Zero gọi anh chị là gì?").get_by_role("button", name="anh", exact=True).click()
    expect(o).to_have_attribute("placeholder", "Hôm nay Zero giúp gì cho anh?")
    hoi(p, "noi Xin chào.")
    assert o.get_attribute("placeholder").startswith(("Nhắn cho Zero", "Xuất ra Excel"))
    tam.goi("PUT", "/api/toi", goi="")
