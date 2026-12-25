"""Hệ nhìn và chuyển động chung: thẻ nổi khỏi nền, sáu bậc chữ, trang nằm giữa, hộp và thực đơn nở từ chỗ bấm, mặt trứng mỗi người một màu."""
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

GOC = Path(__file__).parent.parent
SANG = """(m) => { const x = document.createElement("canvas").getContext("2d"); x.fillStyle = m; x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data].slice(0, 3); }"""
MAU = """(ten) => { const o = document.createElement("i"); o.style.color = `var(${ten})`; document.body.append(o); const m = getComputedStyle(o).color; o.remove(); return m; }"""


def tuong_phan(p, a: str, b: str) -> float:  # noqa: F811
    def sang(bien: str) -> float:
        kenh = [v / 255 for v in p.evaluate(SANG, p.evaluate(MAU, bien))]
        return sum(h * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4) for h, v in zip((0.2126, 0.7152, 0.0722), kenh))
    x, y = sorted((sang(a), sang(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


@pytest.mark.parametrize("tong", ["toi", "sang"])
def test_the_noi_khoi_nen_o_nhap_thay_ro_vien_chu_mo_van_doc_duoc(p, tong):  # noqa: F811
    p.evaluate("(t) => window.datTong(t)", tong)
    assert tuong_phan(p, "--glass", "--bg") >= 1.12
    for nen in ("--bg", "--glass", "--bg2"):
        assert tuong_phan(p, "--field-line", nen) >= 3, nen
        for chu in ("--text3", "--text2", "--accent-ink", "--green", "--danger-ink", "--warn-ink", "--link-ink"):
            assert tuong_phan(p, chu, nen) >= 4.5, (chu, nen)


def test_design_va_mau_css_noi_cung_mot_dieu():
    dau, css = (GOC / "DESIGN.md").read_text("utf-8").split("\n---\n")[0], (GOC / "web/mau.css").read_text("utf-8")
    toi, sang = css.split(':root[data-theme="light"] {', 1)
    bien = {"the": "glass", "thanh-ben": "rail-bg"}
    mau = re.findall(r'^  ([\w-]+): "(#\w{6})"$', dau, re.M)
    assert len(mau) > 30
    for ten, ma in mau:
        khoi, goc = (sang, ten.removesuffix("-light")) if ten.endswith("-light") else (toi, ten)
        assert re.search(rf"--{bien.get(goc, goc)}: {ma};", khoi), (ten, ma)


def test_chu_chi_co_sau_bac(p):  # noqa: F811
    thay = """() => [...new Set([...document.querySelectorAll('.ben *, .dau *, .trang-cot *')].filter((e) => e.checkVisibility() && [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim())).map((e) => getComputedStyle(e).fontSize))]"""
    for trang in ("viec", "ung-dung", "cai-dat", "chi-phi", "tri-nho", "nguoi"):
        p.goto("/#/" + trang)
        expect(p.locator(".trang-cot > *").first).to_be_visible()
        p.wait_for_timeout(200)
        assert set(p.evaluate(thay)) <= {"12px", "14px", "16px", "20px", "28px", "34px"}, trang


@pytest.mark.parametrize("rong", [1100, 1280, 1440, 1599, 1920])
def test_trang_nam_giua(p, rong):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": 800})
    p.goto("/#/ung-dung")
    expect(p.locator("html.lv-phai")).to_be_attached()
    expect(p.locator(".trang-cot > *").first).to_be_visible()
    trai, phai = p.evaluate("(() => { const t = document.querySelector('.than').getBoundingClientRect(), c = document.querySelector('.trang-cot').getBoundingClientRect(); return [c.left - t.left, t.right - c.right]; })()")
    assert abs(trai - phai) <= 1, (trai, phai)


DANG = "(q) => document.querySelector(q)?.getAnimations().map((a) => a.transitionProperty).sort() || []"


def test_hop_va_thuc_don_no_tu_cho_bam_con_ctrl_k_hien_ngay(p):  # noqa: F811
    p.emulate_media(reduced_motion="no-preference")
    p.goto("/#/ung-dung")
    p.locator(".nut-i").click()
    goc = p.evaluate("() => { const o = document.querySelector('.o-i:popover-open'), n = document.querySelector('.nut-i').getBoundingClientRect(); return [parseFloat(o.style.getPropertyValue('--goc-x')) + o.offsetLeft - n.left - n.width / 2, parseFloat(o.style.getPropertyValue('--goc-y'))]; }")
    assert abs(goc[0]) <= 1 and goc[1] == 0  # nở từ mép trên, thẳng dưới nút
    p.keyboard.press("Escape")
    p.locator(".kho-muc").first.wait_for()  # danh sách về muộn khi máy bận
    p.evaluate("""() => new Promise((xong) => { document.querySelector('.kho-muc').click(); requestAnimationFrame(() => requestAnimationFrame(xong)); })""")
    assert {"opacity", "scale"} <= set(p.evaluate(DANG, ".hop"))
    p.keyboard.press("Escape")
    expect(p.locator("dialog")).to_have_count(0)
    p.keyboard.press("Control+k")
    assert p.evaluate(DANG, ".tim-nhanh") == []


def test_loi_bao_tat_thi_loi_con_lai_o_lai_va_bam_dong_hai_lan_khong_sao(p):  # noqa: F811
    p.evaluate("""async () => { const { bao } = await import("/web/js/dom.js"); window.dong1 = bao("Lời một"); bao("Lời hai"); }""")
    expect(p.locator(".bao-noi")).to_have_count(2)
    p.evaluate("() => { dong1(); dong1(); }")
    expect(p.locator(".bao-noi")).to_have_text(["Lời hai"])


def test_tieu_de_the_trinh_duyet_theo_trang_va_ten_cuoc(p, tam):  # noqa: F811
    p.goto("/#/viec")
    expect(p).to_have_title(re.compile(r"Việc · Zero$"))
    expect(p.locator("p[role=status].an-mat").first).to_have_text("Việc")
    tin = tam.hoi("chao")
    cuoc = next(c for c in tam.goi("GET", "/api/hoi-thoai") if c["ma"] == tin["hoi_thoai"]) if "hoi_thoai" in tin else tam.goi("GET", "/api/hoi-thoai")[0]
    tam.goi("PATCH", f"/api/hoi-thoai/{cuoc['ma']}", ten="Kế hoạch Tết")
    p.goto(f"/#/tro-chuyen/{cuoc['ma']}")
    expect(p).to_have_title(re.compile(r"Kế hoạch Tết · Zero$"))
    p.goto("/#/wiki")
    expect(p).to_have_title(re.compile(r"Wiki · Zero$"))


def test_ctrl_k_doc_dong_dang_chon_va_tab_la_hoi_zero(p):  # noqa: F811
    o = p.get_by_role("combobox", name="Tìm nhanh")
    p.keyboard.press("Control+k")
    p.keyboard.press("ArrowDown")
    dong = p.locator(".tn-ds [aria-selected=true]")
    assert o.get_attribute("aria-activedescendant") == dong.get_attribute("id")
    o.fill("wiki")
    expect(dong).to_contain_text("Wiki")
    assert o.get_attribute("aria-activedescendant") == dong.get_attribute("id")
    o.fill("doanh thu hôm qua")
    p.keyboard.press("Tab")
    expect(p.locator(".soan textarea")).to_have_value("doanh thu hôm qua")


def test_tam_chuyen_gia_tam_mau_khac_nhau_va_khac_mau_zero(p):  # noqa: F811
    mau = p.evaluate("""async () => { const m = await import("/web/js/linh-vat/mat.js"), ds = [...Array(9)].map((_, i) => ({ ma: "cg" + i, ten: "Người " + i, dang: i === 2 ? [{ trang_thai: "lam" }] : [] }));
        const mat = m.matTrung(ds[2], { co: 48 }); document.body.append(mat);
        m.nhanNguoi([{ ma: "", dang: [] }, ...ds]); const truoc = ds.map((c) => m.mauTrung(c.ma)); const tam = mat.dataset.tam, long = mat.querySelector("circle").getAttribute("fill"); mat.remove();
        m.nhanNguoi([{ ma: "", dang: [] }, ...ds.slice(0, 5)]);
        return { truoc, sau: ds.slice(0, 5).map((c) => m.mauTrung(c.ma)), zero: m.mauTrung(""), tam, long }; }""")
    assert len(set(mau["truoc"][:8])) == 8 and mau["zero"] not in mau["truoc"]  # người thứ chín mới phải trùng màu
    assert mau["sau"] == mau["truoc"][:5]  # thêm người mới không đổi màu người cũ
    assert mau["tam"] == "lam" and mau["long"] == mau["truoc"][2]  # mặt đang hiện tự theo việc và màu vừa biết


def test_mat_trung_o_man_dang_nhap_nham_mat_khi_go_mat_khau(trinh_duyet, dia_chi, tam):  # noqa: F811
    x = trinh_duyet.new_context(base_url=dia_chi)
    p = x.new_page()
    p.goto("/")
    mat = p.locator(".cua-trung .mat-trung")
    expect(mat).to_have_attribute("data-tam", "ranh")
    p.locator("[name=ten]").fill("Tâm")
    p.locator("[name=mat_khau]").fill("sai roi")
    expect(mat).to_have_attribute("data-tam", "khuya")
    p.keyboard.press("Enter")
    expect(mat).to_have_attribute("data-tam", "loi")
    x.close()


@pytest.mark.parametrize("rong", [1280, 1920])
def test_linh_vat_buoc_vao_khi_zero_lam_ma_khong_de_len_noi_dung(p, rong):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": 800})
    p.goto("/#/ung-dung")
    p.wait_for_selector(".lv-nut", state="attached")
    mep = "() => new Promise((xong) => { const e = document.querySelector('.lv-nut'); let cu = -1; const o = () => { const x = e.getBoundingClientRect().left; x === cu ? xong(x) : (cu = x, setTimeout(o, 250)); }; o(); })"
    ranh = p.evaluate(mep)
    p.route("**/api/linh-vat", lambda r: r.fulfill(json={"trang_thai": "lam", "buoc": "Đang tính", "dang": 1, "can": 0, "vua": None, "dau": ""}))
    expect(p.locator('.lv[data-tam="lam"]')).to_be_attached(timeout=10_000)
    lam = p.evaluate(mep)
    assert lam < ranh - 5
    assert lam >= p.evaluate("() => Math.max(...[...document.querySelectorAll('.trang-cot > *')].map((e) => e.getBoundingClientRect().right))") - 1
    p.goto("/#/tro-chuyen")
    expect(p.locator(".soan-the")).to_be_visible()
    assert p.evaluate(mep) >= p.evaluate("() => document.querySelector('.soan-the').getBoundingClientRect().right") - 1
