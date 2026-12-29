"""Hệ nhìn và chuyển động chung: màu đủ tương phản, chữ có chân đủ dấu, các bậc chữ, trang nằm giữa, hộp và thực đơn nở từ chỗ bấm, mặt trứng mỗi người một màu."""
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import linh_vat_dung_mai, p, trinh_duyet  # noqa: F401

GOC = Path(__file__).parent.parent
MAU = """(ten) => { const o = document.createElement("i"); o.style.color = `var(${ten})`; document.body.append(o); const x = document.createElement("canvas").getContext("2d", { willReadFrequently: true }); x.fillStyle = getComputedStyle(o).color; o.remove(); x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data]; }"""


def tuong_phan(p, a: str, b: str) -> float:  # noqa: F811
    """Màu a (có thể trong suốt) đặt trên nền b"""
    def kenh(bien: str, nen: list[float]) -> list[float]:
        *mau, dam = p.evaluate(MAU, bien)
        return [(m * dam + n * (255 - dam)) / 255 / 255 for m, n in zip(mau, nen)]
    def sang(k: list[float]) -> float:
        return sum(h * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4) for h, v in zip((0.2126, 0.7152, 0.0722), k))
    nen = kenh(b, [0, 0, 0])
    x, y = sorted((sang(kenh(a, [v * 255 for v in nen])), sang(nen)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def tuong_phan_chong(p, chu: str, nhat: str, mat: str) -> float:  # noqa: F811
    """Chữ trên nền nhạt trong suốt, nền nhạt nằm trên mặt"""
    *n, dam = p.evaluate(MAU, nhat)
    *m, _ = p.evaluate(MAU, mat)
    p.evaluate("(c) => document.documentElement.style.setProperty('--chong', c)", "rgb({}, {}, {})".format(*((a * dam + b * (255 - dam)) / 255 for a, b in zip(n, m))))
    return tuong_phan(p, chu, "--chong")


@pytest.mark.parametrize("mau", ["cam", "hong", "la", "bien", "nang", "muc"])
@pytest.mark.parametrize("tong", ["toi", "sang"])
def test_chu_doc_duoc_tren_moi_mat_o_nhap_thay_ro_vien(p, tong, mau):  # noqa: F811
    p.evaluate("([t, m]) => { window.datTong(t); document.documentElement.dataset.mau = m; }", [tong, mau])
    for nen in ("--nen", "--nen-ben", "--mat", "--mat-re"):
        assert tuong_phan(p, "--ke-dam", nen) >= 3, nen
        assert tuong_phan(p, "--vong", nen) >= 3, nen
        for chu in ("--chu", "--chu-than", "--chu-phu", "--chu-mo", "--nhan-chu", "--do", "--vang", "--la", "--lien-ket"):
            assert tuong_phan(p, chu, nen) >= 4.5, (chu, nen)
    for chu in ("--chu-mo", "--do", "--vang", "--la", "--nhan-chu"):  # giờ và trạng thái trên dòng đang chọn
        assert tuong_phan(p, chu, "--mat-chon") >= 4.5, chu
    for chu, nhat in (("--huy-do", "--do-nhat"), ("--huy-vang", "--vang-nhat"), ("--huy-la", "--la-nhat"), ("--huy-cam", "--nhan-nhat")):  # huy hiệu: chữ trên nền nhạt, nền nhạt trên mặt
        for mat in ("--nen", "--nen-ben", "--mat", "--mat-re", "--mat-chon"):
            assert tuong_phan_chong(p, chu, nhat, mat) >= (4.5 if chu != "--huy-cam" or mat != "--mat-chon" else 4.2), (chu, mat)
    for nut in ("--nut", "--nut-re"):
        assert tuong_phan(p, "--tren-nut", nut) >= 4.5, nut


def test_doi_tong_ngay_luc_vao_thi_cau_tra_loi_cu_cua_may_chu_khong_lat_lai(p):  # noqa: F811
    p.evaluate("window.datTong('sang')")
    p.wait_for_load_state("networkidle")
    p.add_init_script("const cu = window.fetch; window.fetch = async (u, k) => { const r = await cu(u, k); if (String(u).endsWith('/giao-dien') && (k?.method || 'GET') === 'GET') await new Promise((x) => setTimeout(x, 700)); return r; };")
    p.reload()
    p.wait_for_selector(".soan textarea")
    assert p.evaluate("async () => { datTong('toi'); const ra = new Set(); for (let i = 0; i < 24; i++) { await new Promise((x) => setTimeout(x, 50)); ra.add(document.documentElement.dataset.theme); } return [...ra]; }") == ["dark"]


CAU = "Chào buổi chiều, nếu chắc, ưỡn, ngữ, đường, hưởng, Nguyễn, 1.250.000 đ"


@pytest.mark.parametrize("kieu", ["400 40px", "500 28px", "400 16.5px", "600 16.5px", "italic 400 16.5px"])
def test_chu_co_chan_du_dau_tieng_viet_bang_dung_mot_phong(p, kieu):  # noqa: F811
    """Phông thiếu dấu thì trình duyệt mượn phông khác cho riêng chữ đó, nhìn như vỡ dấu."""
    p.evaluate("([c, k]) => { const o = document.createElement('p'); o.id = 'thu-chu'; o.textContent = c; o.style.font = k + ' var(--font-chu-chan)'; document.body.append(o); return document.fonts.load(k + \" 'Source Serif 4'\", c); }", [CAU, kieu])
    may = p.context.new_cdp_session(p)
    may.send("DOM.enable")
    may.send("CSS.enable")
    nut = may.send("DOM.querySelector", {"nodeId": may.send("DOM.getDocument")["root"]["nodeId"], "selector": "#thu-chu"})["nodeId"]
    assert {f["familyName"] for f in may.send("CSS.getPlatformFontsForNode", {"nodeId": nut})["fonts"]} == {"Source Serif 4"}


def test_design_va_mau_css_noi_cung_mot_dieu():
    dau, css = (GOC / "DESIGN.md").read_text("utf-8").split("\n---\n")[0], (GOC / "web/mau.css").read_text("utf-8")
    sang, toi = css.split(':root[data-theme="dark"] {', 1)
    mau = re.findall(r'^  ([\w-]+): "(#\w{6})"$', dau, re.M)
    assert len(mau) > 30
    for ten, ma in mau:
        khoi, goc = (toi, ten.removesuffix("-dark")) if ten.endswith("-dark") else (sang, ten)
        assert re.search(rf"--{goc}: {ma};", khoi), (ten, ma)


def test_khong_con_kinh_mo_va_trang_khong_go_thang_ma_mau():
    for tep in [*(GOC / "web").glob("*.css"), *(GOC / "web/mang").glob("*.css")]:
        chu = tep.read_text("utf-8")
        assert "backdrop-filter" not in chu, tep.name
        assert not re.search(r"#(?:7c3aed|8b5cf6|ff7a3c|0e0e16|e85d1f)|rgba\(124, 58, 237", chu, re.I), tep.name


def test_hai_trang_khong_dat_trung_ten_lop():
    """Mọi tệp CSS của các trang nạp chung. "kn-" từng vừa là kỹ năng vừa là nối kênh, nên thẻ kênh mọc thêm một vạch của trang kỹ năng."""
    o = {}
    for tep in (GOC / "web/mang").glob("*.css"):
        chu = re.sub(r"/\*.*?\*/", "", tep.read_text(encoding="utf-8"), flags=re.S)
        for ten in {m for chon in re.findall(r"([^{}]+)\{", chu) for m in re.findall(r"^\s*\.([a-z0-9-]+)\s*$", chon.replace(",", "\n"), re.M)}:
            o.setdefault(ten, []).append(tep.name)
    assert {k: v for k, v in o.items() if len(v) > 1 and k != "ngan-xem"} == {}  # ngan-xem: một ngăn chung, trang Tệp thêm phần của nó


def test_chu_chi_co_cac_bac_da_dinh(p):  # noqa: F811
    thay = """() => [...new Set([...document.querySelectorAll('.ben *, .dau *, .dau-trang *, .the-trang *, .trang-cot *')].filter((e) => e.checkVisibility() && [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim())).map((e) => getComputedStyle(e).fontSize))]"""
    for trang in ("viec", "ung-dung", "cai-dat", "chi-phi", "tri-nho", "nguoi"):
        p.goto("/#/" + trang)
        expect(p.locator(".trang-cot > *").first).to_be_visible()
        p.wait_for_timeout(200)
        assert set(p.evaluate(thay)) <= {"12px", "14px", "16px", "20px", "28px", "34px"}, trang


@pytest.mark.parametrize("rong", [1100, 1280, 1440, 1599, 1920])
def test_trang_nam_giua(p, rong):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": 800})
    p.goto("/#/ung-dung")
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


def test_moi_chuyen_gia_mot_ban_khac_nhau_va_khac_zero(p):  # noqa: F811
    ban = p.evaluate("""async () => { const m = await import("/web/js/linh-vat/mat.js"), ds = [...Array(20)].map((_, i) => ({ ma: "cg" + i, ten: "Người " + i, dang: i === 2 ? [{ trang_thai: "lam" }] : [] })), ai = (c) => Object.values(m.banCua(c.ma)).slice(0, 2).join("-");
        const mat = m.matTrung(ds[2], { co: 48 }); document.body.append(mat);
        m.nhanNguoi([{ ma: "", dang: [] }, ...ds]); const truoc = ds.map(ai), { loai, mau } = mat.querySelector("svg").dataset, tam = mat.dataset.tam; mat.remove();
        m.nhanNguoi([{ ma: "", dang: [] }, ...ds.slice(0, 5)]);
        return { truoc, sau: ds.slice(0, 5).map(ai), zero: Object.values(m.banZero()).slice(0, 2).join("-"), tam, dang: loai + "-" + mau }; }""")
    truoc = ban["truoc"]
    assert len(set(truoc)) == 20 and ban["zero"] not in truoc and len({x.split("-")[0] for x in truoc[:7]} | {ban["zero"].split("-")[0]}) == 8  # bảy người đầu mỗi người một loài
    assert ban["sau"] == truoc[:5]  # thêm người mới không đổi hình người cũ
    assert ban["tam"] == "lam" and ban["dang"] == truoc[2]  # mặt đang hiện tự theo việc và hình vừa biết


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


@pytest.mark.parametrize("rong", [900, 1280, 1920])
def test_linh_vat_dung_tron_trong_le_trang(p, rong):  # noqa: F811
    linh_vat_dung_mai(p)
    p.reload()
    p.set_viewport_size({"width": rong, "height": 800})
    for trang in ("ung-dung", "khach", "tep"):
        p.goto("/#/" + trang)
        expect(p.locator(".trang-cot > *").first).to_be_visible()
        p.wait_for_selector(".lv-nut")
        p.wait_for_function("() => new Promise((xong) => { const e = document.querySelector('.lv-nut'), x = e.getBoundingClientRect().x; setTimeout(() => xong(x === e.getBoundingClientRect().x), 200); })")
        trai, phai = p.evaluate("(() => { const r = document.querySelector('.lv-nut').getBoundingClientRect(); return [r.left, r.right]; })()")
        noi_dung = p.evaluate("Math.max(...[...document.querySelectorAll('.trang-cot > *')].filter((e) => !e.matches('.the-trang')).map((e) => e.getBoundingClientRect().right))")
        assert noi_dung - 1 <= trai and phai <= rong, (trang, noi_dung, trai, phai)