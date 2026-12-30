"""Phần khung và phần nhìn, đo trên trình duyệt thật: toạ độ, màu, từng khung hình. Mỗi bài là một chỗ gợn người soi đã chỉ ra ở vòng 11."""
import json
import re
from datetime import datetime, timedelta

import openpyxl
import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho

# Ghi một con số ở mỗi khung hình cho tới khi gọi dung(): window.ghi(() => số) rồi await window.dung()
GHI = """window.ghi = (do_) => { const ra = []; let con = true; const buoc = () => { if (!con) return; const x = do_(); if (x != null) ra.push(x); requestAnimationFrame(buoc); }; requestAnimationFrame(buoc); window.dung = () => { con = false; return ra; }; };"""
YEN = "(q) => new Promise((xong) => { const o = () => { const r = document.querySelector(q)?.getBoundingClientRect(); return r && [r.x, r.y, r.width, r.height].join(); }; let cu = o(), lan = 0; const hoi = () => { const nay = o(); lan = nay && nay === cu ? lan + 1 : 0; cu = nay; lan > 12 ? xong(true) : requestAnimationFrame(hoi); }; hoi(); })"


def trang_cua(trinh_duyet, dia_chi, ten, rong=1280, cao=800, **them):  # noqa: F811
    x = trinh_duyet.new_context(viewport={"width": rong, "height": cao}, base_url=dia_chi, **them)
    x.request.post("/api/dang-nhap", data={"ten": ten, "mat_khau": "mat khau"})
    x.add_init_script(GHI)
    t = x.new_page()
    t.goto("/")
    t.wait_for_selector(".soan textarea")
    return t


@pytest.fixture(scope="module")
def mit(tam) -> dict:
    """Người mới tinh: chưa có cuộc nào, dự án nào, liên kết nào."""
    tam.goi("POST", "/api/nguoi", ten="Mít", mat_khau="mat khau", ten_bo_nao="Bộ não của Mít")
    return next(n for n in tam.goi("GET", "/api/bo-nao")["nguoi"] if n["ten"] == "Mít")


@pytest.fixture(autouse=True)
def _bo_duong_gia(request):
    """Lời gọi còn đang giữ ở một đường giả lúc bài xong thì bỏ, khỏi kêu lỗi vào bài sau."""
    t = request.getfixturevalue("p") if "p" in request.fixturenames else None
    yield
    if t:
        t.unroute_all(behavior="ignoreErrors")


def can_mot_viec(p, cham=0):  # noqa: F811
    """Trang Việc có một việc cần người bấm, máy chủ đáp chậm `cham` mili giây."""
    def tra(r):
        d = r.fetch().json()
        p.wait_for_timeout(cham)
        d["can"] = [{"kieu": "hong", "ten": "Đăng bài", "viec": "vx", "lan": "lx", "loi": "Mạng đứt.", "loi_giao": "đăng", "luc": datetime.now().astimezone().isoformat(), "hoi_thoai": "", "tin": ""}]
        r.fulfill(json=d)
    p.route("**/api/bang-viec", tra)


# ---------- màn chào ----------
def test_cau_zero_cua_rieng_chi_o_bo_nao_mot_minh_nguoi_do(trinh_duyet, dia_chi, tam, mit):  # noqa: F811
    chung = tam.goi("POST", "/api/bo-nao", ten="Tiệm chung")
    chung = chung.get("ma") or next(b["ma"] for b in tam.goi("GET", "/api/bo-nao")["ds"] if b["ten"] == "Tiệm chung")
    tam.goi("POST", f"/api/bo-nao/{chung}/nguoi", nguoi=mit["ma"], vao=True)
    t = trang_cua(trinh_duyet, dia_chi, "Mít")
    chao = t.locator(".chao-dau")
    expect(chao).to_contain_text("Zero của riêng Mít")
    t.locator(".nut-nguoi").click()
    t.locator(".mn-nao").get_by_role("button", name="Tiệm chung").click()
    expect(t.locator(".ten-nao")).to_have_text("Tiệm chung")
    expect(chao).to_contain_text("bộ não chung Tiệm chung")
    expect(chao).not_to_contain_text("của riêng")
    # Người khác vào bộ não của Mít thì chỗ đó cũng thôi là của riêng
    rieng = next(b["ma"] for b in tam.goi("GET", "/api/bo-nao")["ds"] if b["ten"] == "Bộ não của Mít")
    toi = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.goi("POST", f"/api/bo-nao/{rieng}/nguoi", nguoi=toi, vao=True)
    t.evaluate("(m) => localStorage.setItem('zero.bo_nao', m)", rieng)
    t.reload()
    expect(chao).to_contain_text("bộ não chung Bộ não của Mít")
    tam.goi("POST", f"/api/bo-nao/{rieng}/nguoi", nguoi=toi, vao=False)
    t.context.close()


@pytest.fixture
def ba_cot(tam):
    """Ba cột dưới lời chào đều có dòng."""
    nao, nay = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], (datetime.now().astimezone() - timedelta(minutes=9)).isoformat(timespec="seconds")
    kho.ghi(nao, "INSERT OR IGNORE INTO kh_kenh(ma, loai, ten, luc) VALUES('kbs', 'web', 'Trang thử', ?)", nay)
    c, k = kho.ma_moi(), kho.ma_moi()
    kho.them(nao, "kh_khach", ma=k, ten="Chị Hà", luc=nay)
    kho.them(nao, "kh_cuoc", ma=c, kenh="kbs", ngoai=c, kieu="rieng", khach=k, cho_luc=nay, can="Khách hỏi giá", luc=nay)
    kho.them(nao, "kh_tin", ma=kho.ma_moi(), cuoc=c, vai="khach", chu="Giữ chị 6 cái nha", luc=nay)
    tam.goi("POST", "/api/cua-toi", loai="viec", ten="Mua cốc giấy", luc=f"{datetime.now():%Y-%m-%d}")
    yield
    kho.ghi(nao, "DELETE FROM kh_tin WHERE cuoc=?", c)
    kho.ghi(nao, "DELETE FROM kh_cuoc WHERE ma=?", c)


def ban_du(p):  # noqa: F811
    def tra(r):
        d = r.fetch().json()
        d["can"] = {"so": 2, "ds": [{"ma": f"c{i}", "ten": f"Việc {i}", "phu": "Zero hỏi", "den": "viec/x"} for i in range(2)]}
        r.fulfill(json=d)
    p.route("**/api/ban-sang", tra)


@pytest.mark.parametrize("rong", [1280, 1920])
def test_ban_thang_hai_mep_voi_o_soan(p, ba_cot, rong):  # noqa: F811
    ban_du(p)
    p.set_viewport_size({"width": rong, "height": 800})
    p.reload()
    expect(p.locator(".t-khach")).to_contain_text("Chị Hà")
    expect(p.locator(".ban-the:visible")).to_have_count(3)
    trai, phai, hang = p.evaluate("""() => { const s = document.querySelector('.soan-the').getBoundingClientRect(), t = [...document.querySelectorAll('.ban-the:not([hidden])')];
        return [t[0].querySelector('.ban-so').getBoundingClientRect().left - s.left, t.at(-1).querySelector('ul').getBoundingClientRect().right - s.right, new Set(t.map((x) => x.getBoundingClientRect().top)).size]; }""")
    assert abs(trai) <= 1 and abs(phai) <= 1 and hang == 1, (trai, phai, hang)


def test_chu_tren_ban_dung_thang_co(p, ba_cot):  # noqa: F811
    ban_du(p)
    p.reload()
    expect(p.locator(".t-khach")).to_contain_text("Chị Hà")
    p.evaluate("document.documentElement.dataset.co = 'vua'")
    co = p.evaluate("[...new Set([...document.querySelectorAll('.ban *')].filter((e) => e.checkVisibility() && [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim())).map((e) => getComputedStyle(e).fontSize))]")
    assert set(co) <= {"12px", "14px", "16px", "28px"}, co


def test_hoi_cach_goi_nhe_hon_loi_chao(p, tam):  # noqa: F811
    tam.goi("PUT", "/api/toi", goi="")
    p.evaluate("Object.keys(localStorage).filter((k) => k.startsWith('zero.hoi_goi')).forEach((k) => localStorage.removeItem(k))")
    p.reload()
    b = p.locator(".hoi-goi div button").first
    expect(b).to_be_visible()
    kieu = b.evaluate("(e) => { const s = getComputedStyle(e), t = document.createElement('i'); t.style.color = 'var(--ke)'; e.append(t); const ke = getComputedStyle(t).color; t.remove(); return [e.offsetHeight, s.fontWeight, s.fontSize, s.borderColor === ke, parseFloat(s.borderRadius) >= 16]; }")
    assert kieu == [32, "400", "14px", True, True]


def test_co_chu_lon_khong_vien_goi_y_nao_bi_cat(p, tam):  # noqa: F811
    ht, ma = tam.gui("noi Xong.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Kế hoạch mở quán thứ hai ở Đà Lạt trong năm tới")
    for co in ("lon", "rat_lon"):
        tam.goi("PATCH", "/api/giao-dien", co=co)
        p.reload()
        p.wait_for_function("(co) => document.documentElement.dataset.co === co", arg=co)
        p.reload()
        expect(p.locator(".goi-y .tiep-cuoc")).to_be_visible()
        con, tran = p.evaluate("(() => { const u = document.querySelector('.goi-y'), r = u.getBoundingClientRect(); return [u.children.length, Math.max(...[...u.children].map((e) => e.getBoundingClientRect().right)) - r.right]; })()")
        assert con >= 2 and tran <= 0.5, (co, con, tran)
    tam.goi("PATCH", "/api/giao-dien", co="")


# ---------- trang Việc ----------
def test_nut_giao_viec_khong_doi_mau_sau_khi_trang_hien(p):  # noqa: F811
    p.add_init_script(GHI)
    can_mot_viec(p, 300)
    p.goto("/#/tro-chuyen")
    p.reload()
    p.wait_for_selector(".soan textarea")
    mau = "() => { const n = [...document.querySelectorAll('#trang .nut')].find((b) => b.textContent.trim() === 'Giao việc'); return n?.checkVisibility() ? getComputedStyle(n).backgroundColor : null; }"
    for lan in ("lần đầu", "quay lại"):
        p.evaluate(f"ghi({mau}); location.hash = '#/viec'")
        expect(p.locator(".bv-can")).to_be_visible()
        p.wait_for_timeout(300)
        thay = p.evaluate("dung()")
        assert len(thay) > 3 and set(thay) == {"rgba(0, 0, 0, 0)"}, (lan, sorted(set(thay)))
        p.evaluate("location.hash = '#/tep'")
        expect(p.locator(".tep-ds")).to_be_visible()
    p.add_init_script(f"ghi({mau})")
    p.goto("/#/viec")
    p.reload()
    expect(p.locator(".bv-can")).to_be_visible()
    p.wait_for_timeout(300)
    assert set(p.evaluate("dung()")) == {"rgba(0, 0, 0, 0)"}


def test_khong_co_viec_can_nguoi_thi_giao_viec_la_nut_chinh_va_giu_the_o_lan_sau(p):  # noqa: F811
    def tra(r):
        d = r.fetch().json()
        p.wait_for_timeout(250)
        r.fulfill(json=d | {"can": []})
    p.add_init_script(GHI)
    p.route("**/api/bang-viec", tra)
    p.reload()
    p.wait_for_selector(".soan textarea")
    p.goto("/#/viec")
    nut = p.get_by_role("button", name="Giao việc", exact=True)
    cam = p.evaluate("(() => { const e = document.createElement('i'); e.style.color = 'var(--nut)'; document.body.append(e); const m = getComputedStyle(e).color; e.remove(); return m; })()")
    expect(nut).to_have_css("background-color", cam)
    p.goto("/#/tep")
    expect(p.locator(".tep-ds")).to_be_visible()
    p.evaluate("ghi(() => { const n = [...document.querySelectorAll('#trang .nut')].find((b) => b.textContent.trim() === 'Giao việc'); return n ? getComputedStyle(n).backgroundColor : null; }); location.hash = '#/viec'")
    p.wait_for_timeout(700)
    assert set(p.evaluate("dung()")) == {cam}


# ---------- thanh bên ----------
def test_chuong_chi_mang_mot_cham_nho_con_so_nam_trong_ten(p):  # noqa: F811
    p.route("**/api/bao", lambda r: r.fulfill(json=r.fetch().json() | {"chua_doc": 14}))
    p.reload()
    cham = p.locator(".chuong-so")
    expect(cham).to_be_visible()
    o = cham.bounding_box()
    assert (o["width"], o["height"], cham.inner_text()) == (8, 8, "")
    expect(p.get_by_role("button", name="Thông báo, 14 chưa đọc")).to_be_visible()
    hinh = p.locator(".nut-chuong > svg").bounding_box()
    assert o["x"] >= hinh["x"] + hinh["width"] / 2 and o["y"] + o["height"] <= hinh["y"] + hinh["height"] / 2  # nằm ở góc, không che hình


def test_cuoc_chua_doc_dam_vua_kem_cham_va_dong_cuoi_mo_dan(p, tam):  # noqa: F811
    ht, ma = tam.gui("noi Xong.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Cuộc còn mới")
    tam.goi("PATCH", f"/api/cuoc/{ht}", da_doc=False)
    p.reload()
    dong = p.locator(".cot-ht .ht-dong", has_text="Cuộc còn mới")
    expect(dong).to_have_class(re.compile("chua-doc"))
    assert dong.locator(".ht-ten").evaluate("(e) => getComputedStyle(e).fontWeight") == "500"
    assert dong.locator("a").evaluate("(e) => { const s = getComputedStyle(e, '::after'); return [s.width, s.height]; }") == ["6px", "6px"]
    assert "linear-gradient" in p.locator(".ben-cuon").evaluate("(e) => getComputedStyle(e).maskImage")
    # Cuộn tới đáy thì dòng cuối đứng trên quãng mờ, đọc rõ
    con = p.evaluate("(() => { const c = document.querySelector('.ben-cuon'); c.scrollTop = 1e6; return c.getBoundingClientRect().bottom - document.querySelector('.ht-het').getBoundingClientRect().bottom; })()")
    assert con >= 20


def test_doi_ten_tai_cho_thi_cac_dong_duoi_dung_yen(p, tam):  # noqa: F811
    for ten in ("Dòng dưới", "Dòng đổi tên"):
        ht, ma = tam.gui("noi Xong.")
        tam.nghe(ma)
        tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=ten)
    p.reload()
    duoi = p.locator(".cot-ht .ht-dong", has_text="Dòng dưới").first
    expect(duoi).to_be_visible()
    y = duoi.bounding_box()["y"]
    dong = p.locator(".cot-ht .ht-dong", has_text="Dòng đổi tên").first
    dong.hover()
    dong.get_by_role("button").click()
    p.get_by_role("menuitem", name="Đổi tên").click()
    expect(p.locator(".ht-sua")).to_be_focused()
    assert p.locator(".ht-sua").bounding_box()["height"] == 32 and duoi.bounding_box()["y"] == y
    p.keyboard.press("Escape")


def test_vao_trang_khach_thanh_ben_truot_nhu_bam_nut_thu(p):  # noqa: F811
    p.add_init_script(GHI)
    p.reload()
    p.wait_for_selector(".soan textarea")
    for den, tu_, toi in (("khach", 288, 52), ("viec", 52, 288)):
        p.evaluate("(d) => { ghi(() => document.querySelector('.ben').getBoundingClientRect().width); location.hash = '#/' + d; }", den)
        p.wait_for_function("(w) => document.querySelector('.ben').getBoundingClientRect().width === w", arg=toi)
        r = p.evaluate("dung()")
        giua = {round(x) for x in r if 52 < x < 288}
        assert r[0] == tu_ and len(giua) >= 4, (den, r)


def test_ghim_mot_cuoc_thi_dong_truot_len_dau(p, tam):  # noqa: F811
    for i in range(6):
        ht, ma = tam.gui("noi Xong.")
        tam.nghe(ma)
        tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=f"Ghim thử {i}")
    p.add_init_script(GHI)
    p.reload()
    dong = p.locator(".cot-ht .ht-dong", has_text="Ghim thử 1")
    expect(dong).to_be_visible()
    dau = dong.bounding_box()["y"]
    dong.hover()
    dong.get_by_role("button").click()
    p.evaluate("ghi(() => [...document.querySelectorAll('.cot-ht .ht-dong')].find((e) => e.textContent.includes('Ghim thử 1'))?.getBoundingClientRect().y)")
    p.get_by_role("menuitem", name="Ghim lên đầu").click()
    expect(dong.locator(".ht-ghim")).to_be_visible()
    p.wait_for_timeout(500)
    r = p.evaluate("dung()")
    assert r[-1] < dau - 60 and len({round(y) for y in r if r[-1] + 1 < y < dau - 1}) >= 4, r
    kho.ghi(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "UPDATE cuoc_cua SET ghim=0")


# ---------- trang danh sách ----------
def test_ba_trang_cua_nguoi_moi_co_trung_mot_cau_mot_nut(trinh_duyet, dia_chi, mit):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, "Mít")
    t.evaluate("localStorage.removeItem('zero.bo_nao')")
    for trang, nut, dau in (("cac-cuoc", "Cuộc mới", ".ht-ds"), ("du-an", "Dự án mới", ".kd-ds"), ("chia-se", "Chia sẻ một tệp", ".kd-ds")):
        t.goto("/#/" + trang)
        trong = t.locator(f".trang-cot {dau} .trong.moi")
        expect(trong.locator(".mat-trung")).to_be_visible()
        expect(trong.get_by_role("button", name=nut)).to_be_visible()
        assert trong.locator("p").count() == 1
    trong.get_by_role("button").click()
    expect(t.get_by_role("dialog", name="Chia sẻ tệp nào?")).to_be_visible()
    t.context.close()


def test_moi_cuoc_ten_thang_mep_voi_ten_trang(p, tam):  # noqa: F811
    tam.nghe(tam.gui("noi Xong.")[1])
    p.goto("/#/cac-cuoc")
    dong = p.locator(".ht-day .ht-dong").first
    expect(dong).to_be_visible()
    h1, ten = p.locator(".dau-trang h1").bounding_box()["x"], dong.locator(".ht-ten").bounding_box()["x"]
    assert abs(h1 - ten) <= 1
    dong.hover()
    nen = dong.locator("a").bounding_box()
    assert abs(nen["x"] - (h1 - 10)) <= 1  # nền rê tràn ra ngoài chữ


def test_ho_so_chuyen_gia_moi_tieu_de_muc_mot_kieu(p, tam):  # noqa: F811
    c = tam.goi("POST", "/api/chuyen-gia", ten="Kế toán thử", mo_ta="Sổ thu chi", vai="Làm từ số trong sổ.")
    p.goto(f"/#/chuyen-gia/{c['ma']}")
    muc = ["Cách làm việc", "Tài liệu riêng", "Điều đã dặn", "Điều đã nhớ"]
    for ten in muc:
        expect(p.get_by_role("heading", name=ten, exact=True)).to_be_visible()
    kieu = p.evaluate("(muc) => [...document.querySelectorAll('.trang-cot :is(h2, h3)')].filter((e) => muc.includes(e.textContent)).map((e) => { const s = getComputedStyle(e); return [s.fontFamily.split(',')[0], s.fontSize, s.fontWeight].join(); })", muc)
    assert len(kieu) == 4 and set(kieu) == {'"Source Serif 4",20px,500'}, kieu


def test_bang_tinh_tien_co_dau_cham_ma_thi_de_nguyen(p, tam):  # noqa: F811
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    (goc / "chi.csv").write_text("Ngày,Khoản,Số tiền,Mã đơn,Năm\n01/12,Sữa,2889000,20261201,2026\n02/12,Hạt,-53072000.5,20261202,2026\n", "utf-8")
    so = openpyxl.Workbook()
    so.active.append(["Tên", "Tiền", "Số liệu gốc"])
    so.active.append(["Sữa", 8196200, 8196200])
    so.active["C2"].number_format = "0"
    so.save(goc / "chi.xlsx")
    p.goto("/#/tep/chi.csv")
    o = p.locator(".tep-bang tbody tr")
    expect(o.nth(1).locator("td")).to_have_text(["01/12", "Sữa", "2.889.000", "20261201", "2026"])
    expect(o.nth(2).locator("td").nth(2)).to_have_text("-53.072.000,5")
    assert o.nth(0).locator("td").evaluate_all("(ds) => ds.map((e) => getComputedStyle(e).textAlign)") == ["start", "start", "right", "right", "right"]  # tên cột canh theo cột bên dưới
    p.goto("/#/tep/chi.xlsx")
    expect(o.nth(1).locator("td")).to_have_text(["Sữa", "8.196.200", "8196200"])  # tệp tự đặt dạng thì theo tệp
    assert "2889000" in (goc / "chi.csv").read_text("utf-8")


@pytest.mark.parametrize("rong", [390, 553, 1440])
def test_bang_tinh_ghi_chu_dai_khong_day_cot_so_ra_khoi_man_va_khong_mat_chu(p, tam, rong):  # noqa: F811
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    so, dai = openpyxl.Workbook(), "Đã bỏ 2 dòng trong sổ bán: dòng huỷ 609.000 đ ngày 16/12 và dòng nghi ghi trùng 312.000 đ ngày 18/12."
    for d in (["Món", "Số ly", "Doanh thu sau khi trừ mọi khuyến mãi", "Tỷ trọng"], ["Muối Mây", 528, 20592000, 0.459], ["Trà đào", 296, 9768000, 0.218], [], [dai]):
        so.active.append(d)
    so.active.column_dimensions["A"].width = 70
    so.save(goc / f"mon-{rong}.xlsx")
    p.set_viewport_size({"width": rong, "height": 844})
    p.goto(f"/#/tep/mon-{rong}.xlsx")
    expect(p.locator(".tep-bang")).to_be_visible()
    khung, o = p.locator(".tep-bang").bounding_box(), p.locator(".tep-bang tbody tr").nth(1).locator("td")
    assert [t.bounding_box() for t in o.all()][2]["x"] + o.nth(2).bounding_box()["width"] <= khung["x"] + khung["width"]
    expect(p.locator(".tep-bang tbody tr").nth(4).locator("td").first).to_have_text(dai)
    assert p.locator(".tep-bang td").evaluate_all("(ds) => ds.filter((e) => e.scrollWidth > e.clientWidth + 1).map((e) => e.textContent)") == []


@pytest.mark.parametrize("rong", [280, 340, 700])
def test_bieu_do_nhan_cuoi_khong_cut_cot_cao_nhat_thap_nhat_co_so(p, rong):  # noqa: F811
    ngay = [f"{t} {n}/12" for t, n in zip(("CN", "T2", "T3", "T4", "T5", "T6", "T7") * 2, range(13, 27))]
    so = [2100000 + (i * 7919 % 13) * 90000 for i in range(14)]
    p.evaluate("""([nhan, so, rong]) => import('/web/js/the-hien.js').then((m) => { const o = document.createElement('div'); o.id = 'thu'; o.style.cssText = `position:fixed;inset:0 auto auto 0;z-index:99;width:${rong}px`;
        o.append(m.bieuDo({ loai: 'cot', tieu_de: 'Doanh thu', don_vi: 'đ', nhan, chuoi: [{ ten: 'Thu', so }] })); document.body.append(o); })""", [ngay, so, rong])
    expect(p.locator("#thu .bd-khung svg path")).to_have_count(14)
    mep = p.locator("#thu .bd-khung svg").evaluate("(s) => { const k = s.getBoundingClientRect(); return [...s.querySelectorAll('text')].map((e) => { const r = e.getBoundingClientRect(); return [e.textContent, r.left - k.left, k.right - r.right, r.top - k.top, r.right - k.left, r.top]; }); }")
    assert all(t >= -0.5 and ph >= -0.5 and tr >= -0.5 for _, t, ph, tr, *_ in mep), mep
    nhan = [x for x in mep if "/" in x[0]]
    assert len(nhan) >= 2 and {x[0] for x in nhan} <= set(ngay) and all(a[4] <= b[1] for a, b in zip(nhan, nhan[1:])), nhan  # trọn chữ, không đè nhau
    ghi = p.locator("#thu .bd-so").evaluate_all("(ds) => ds.map((e) => e.textContent)")
    assert {"2,1 tr", "3,2 tr"} <= set(ghi)


def test_do_thi_o_tim_thang_mep_voi_hang_the(p):  # noqa: F811
    p.request.put("/api/tep/len?duong=Wiki/Giờ mở cửa.md", data="7 giờ")  # Wiki trống thì đồ thị không có ô tìm
    for rong in (1280, 1920, 390):
        p.set_viewport_size({"width": rong, "height": 800})
        p.goto("/#/tep")
        p.goto("/#/do-thi")
        expect(p.locator(".dt-tren")).to_be_visible()
        expect(p.locator(".dt-loc button").first).to_be_visible()
        the, tren, duoi = p.evaluate("(() => { const r = (q) => { const x = document.querySelector(q).getBoundingClientRect(); return [x.left, x.right]; }, n = document.querySelector('.the-trang'), s = getComputedStyle(n), b = r('.the-trang'); return [[document.querySelector('.the-trang a').getBoundingClientRect().left, b[1] - parseFloat(s.paddingRight)], r('.dt-tren'), r('.dt-duoi')]; })()")
        assert duoi == tren, (rong, duoi, tren)
        if rong == 390:
            assert tren == [14, 376]
        else:
            assert abs(the[0] - tren[0]) <= 1 and abs(the[1] - tren[1]) <= 1, (rong, the, tren)


# ---------- trang số ----------
def test_may_nay_gop_o_nho_va_so_dung_tren_giay(p):  # noqa: F811
    gb = 1024 ** 3

    def tra(r):
        d = r.fetch().json()
        d["dia"] = [{"o": "C:", "con": 200 * gb, "tong": 500 * gb, "du_lieu": True}, {"o": "D:", "con": 900 * gb, "tong": 1000 * gb, "du_lieu": False}] + [{"o": x, "con": 3 * gb, "tong": t * gb, "du_lieu": False} for x, t in (("K:", 15), ("L:", 15), ("M:", 5))]
        r.fulfill(json=d)
    p.route("**/api/may-nay", tra)
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/may-nay")
    p.reload()  # số thật trang đã tải từ trước thì bỏ, chỉ còn số của bài
    o = p.locator(".cac-so .o-so")
    expect(o).to_have_count(5)
    expect(o.locator("dt")).to_have_text(["Ổ C:", "Ổ D:", "Ổ khác", "Bộ nhớ", "Bộ xử lý"])
    expect(o.nth(2)).to_contain_text("K, L, M")
    assert len(set(o.evaluate_all("(ds) => ds.map((e) => e.getBoundingClientRect().top)"))) == 1  # một hàng, không ô nào mồ côi


@pytest.mark.parametrize("trang", ["may-nay", "chi-phi"])
def test_trang_so_nao_so_cung_dung_tren_giay(p, trang):  # noqa: F811
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/" + trang)
    so = p.locator(".cac-so")
    expect(so).to_be_visible()
    assert so.evaluate("(e) => { for (let x = e; x && !x.matches('.trang-cot'); x = x.parentElement) { const s = getComputedStyle(x); if (s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.boxShadow !== 'none') return false; } return true; }")
    tren = so.locator(".o-gia").evaluate_all("(ds) => { const m = new Map(); for (const e of ds) { const o = e.closest('.o-so').offsetTop; m.set(o, new Set([...(m.get(o) || []), Math.round(e.getBoundingClientRect().top)])); } return [...m.values()].map((s) => s.size); }")
    assert set(tren) == {1}, tren  # số cùng hàng thì cùng một chân


def test_model_dang_dung_dung_tren_giay(p):  # noqa: F811
    p.goto("/#/model")
    o = p.locator(".md-dang")
    expect(o).to_be_visible()
    assert o.evaluate("(e) => { for (let x = e; x && !x.matches('.trang-cot'); x = x.parentElement) { const s = getComputedStyle(x); if (s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.boxShadow !== 'none') return false; } return true; }")
    assert o.locator(".md-ten").evaluate("(e) => [getComputedStyle(e).fontSize, getComputedStyle(e).fontFamily.includes('Source Serif 4')]") == ["28px", True]


# ---------- quả trứng ----------
def test_sau_chuyen_gia_dau_khong_ai_mau_xam(p):  # noqa: F811
    xam = p.evaluate("""async () => { const m = await import("/web/js/linh-vat/mat.js"), { MAU_LONG } = await import("/web/js/linh-vat/phang.js"); let dem = 0;
        for (let t = 0; t < 40; t++) { const ds = [...Array(6)].map((_, i) => ({ ma: `k${t}-${i}`, ten: "Người " + i, dang: [] })); m.nhanNguoi([{ ma: "", dang: [] }, ...ds]); dem += ds.filter((c) => m.mauTrung(c.ma) === MAU_LONG.muc).length; }
        return dem; }""")
    assert xam == 0


def test_trang_cho_nguoi_ngoai_mang_dau_qua_trung_canh_giua(trinh_duyet, dia_chi, tam):  # noqa: F811
    ht, ma = tam.gui("noi Kế hoạch mở quán.")
    tam.nghe(ma)
    c = tam.goi("POST", "/api/chia-se", tin=ma, het_cuoc=True)
    x = trinh_duyet.new_context(base_url=dia_chi, viewport={"width": 1280, "height": 800})
    t = x.new_page()
    t.goto(re.sub(r"^https?://[^/]+", "", c["url"]))
    dau = t.locator(".chung-hieu")
    expect(dau).to_be_visible()
    r, vien = dau.bounding_box(), dau.evaluate("(e) => getComputedStyle(e).borderTopWidth")
    assert r["height"] > r["width"] and vien == "0px"  # quả trứng thuôn, không phải vòng tròn có chấm
    t.goto("/s/khong-co-lien-ket")
    hieu = t.locator(".hop-cua .hieu")
    expect(hieu).to_be_visible()
    giua = t.evaluate("(() => { const g = document.createRange(), e = document.querySelector('.hop-cua .hieu'), h = document.querySelector('.hop-cua h1').getBoundingClientRect(); g.selectNodeContents(e); const c = g.getBoundingClientRect(); return (c.left - 25 + c.right) / 2 - (h.left + h.right) / 2; })()")
    assert abs(giua) <= 2, giua
    x.close()


# Mép quả trứng còn cách viền thẻ, dòng, ô gần nhất bao xa (chỉ tính thứ ngang hàng với nó)
HO = """() => { const r = document.querySelector(".lv-nut").getBoundingClientRect();
  const thu = [...document.querySelectorAll(".trang-cot *")].filter((e) => { const s = getComputedStyle(e), k = e.getBoundingClientRect(); return k.width && k.top < r.bottom && k.bottom > r.top && e.checkVisibility() && (parseFloat(s.borderRightWidth) && s.borderRightStyle !== "none" || s.boxShadow !== "none" || s.backgroundColor !== "rgba(0, 0, 0, 0)"); }).map((e) => e.getBoundingClientRect().right);
  return { mep: innerWidth - r.right, ho: r.left - Math.max(0, ...thu) }; }"""


@pytest.mark.parametrize("rong, cao", [(1440, 900), (900, 800)])
def test_linh_vat_dung_suot_o_le_cach_mep_va_khong_cham_vien_the(p, rong, cao):  # noqa: F811
    p.route("**/api/linh-vat", lambda x: x.fulfill(json={"trang_thai": "ranh", "buoc": "", "dang": 0, "can": 0, "vua": None, "dau": ""}))  # không có chuyện gì xảy ra
    p.set_viewport_size({"width": rong, "height": cao})
    p.goto("/#/viec")
    lv = p.locator(".lv")
    expect(lv).to_be_visible(timeout=15_000)  # tự ra, không đợi việc nào xong
    p.wait_for_timeout(8000)
    expect(lv).to_be_visible()
    for trang in ("viec", "khach", "du-an"):  # sang trang khác nó vẫn đứng đó, trang trống cũng vậy
        p.goto("/#/" + trang)
        expect(p.locator(".trang-cot > *").first).to_be_visible()
        expect(lv).to_be_visible()
        p.wait_for_timeout(500)
        p.wait_for_function(YEN, arg=".lv-nut")
        r = p.evaluate(HO)
        assert 15 <= r["mep"] <= 24 and r["ho"] >= 0, (trang, r)


# ---------- lời báo, tìm nhanh, nhấn ----------
def test_dien_thoai_loi_bao_mot_dong_khong_che_thanh_tren(trinh_duyet, dia_chi, tam):  # noqa: F811, tên cuộc ở giữa thanh thì vẫn bị phủ vài giây như trước
    t = trang_cua(trinh_duyet, dia_chi, "Tâm", 390, 844, is_mobile=True, has_touch=True)
    t.evaluate("import('/web/js/dom.js').then((d) => d.bao('Xong: Gọi cho nhà cung cấp hạt Cầu Đất hỏi giá lô tháng Giêng năm sau.', { hoanTac: () => { window.lui = 1; } }))")
    o = t.locator(".bao-noi")
    expect(o).to_be_visible()
    t.wait_for_function(YEN, arg=".khay-bao")
    r = o.bounding_box()
    assert r["y"] >= 52 and r["height"] <= 52, r
    o.get_by_role("button", name="Hoàn tác").click()
    t.wait_for_function("window.lui === 1")
    ht, ma = tam.gui("noi Xong rồi.")
    tam.nghe(ma)
    t.goto("/#/tro-chuyen/" + ht)
    expect(t.locator(".bong-nguoi")).to_be_visible()
    t.evaluate("import('/web/js/dom.js').then((d) => d.bao('Đã ghim cuộc này lên đầu danh sách.', { hoanTac: () => {} }))")
    expect(o).to_be_visible()
    t.wait_for_function(YEN, arg=".khay-bao")
    assert t.evaluate("""() => { const b = document.querySelector('.khay-bao').getBoundingClientRect(); return [...document.querySelectorAll('.dau > button, .bong-nguoi')].filter((e) => { const r = e.getBoundingClientRect(); return r.height && r.left < b.right && r.right > b.left && r.top < b.bottom && r.bottom > b.top; }).length; }""") == 0
    t.context.close()


def test_ctrl_k_khop_dung_dau_dung_tren(p, tam):  # noqa: F811
    ht, ma = tam.gui("noi Xong.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Tính giá vốn")
    p.reload()
    p.wait_for_selector(".soan textarea")
    p.keyboard.press("Control+k")
    o, dau = p.get_by_role("combobox"), p.locator(".tn-ds button").first
    o.fill("giá")
    expect(p.locator(".tn-ds h3").filter(has_text=re.compile("^Tiếp tục$"))).to_have_count(0)  # đã qua danh sách lúc mới mở
    expect(p.locator(".tn-ds button", has_text="Tính giá vốn")).to_be_visible()
    ten = p.locator(".tn-ds button > span").all_inner_texts()
    co = [i for i, x in enumerate(ten) if "giá" in x.lower()]
    khong = [i for i, x in enumerate(ten) if "gia" in x.lower() and "giá" not in x.lower()]
    assert co and khong and max(co) < min(khong), ten
    o.fill("chuyen gia")  # gõ không dấu thì vẫn như trước
    expect(dau).to_contain_text("Chuyên gia")
    o.fill("khóa")  # kiểu bỏ dấu cũ và mới là một
    p.wait_for_timeout(400)
    cu = p.locator(".tn-ds button > span").all_inner_texts()
    o.fill("khoá")
    p.wait_for_timeout(400)
    assert p.locator(".tn-ds button > span").all_inner_texts()[1:] == cu[1:]


def test_ctrl_k_khung_khong_co_gian_luc_dang_go(p, tam):  # noqa: F811
    for i in range(4):
        ht, ma = tam.gui("noi Xong.")
        tam.nghe(ma)
        tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=f"Giá Tết lần {i}")
    p.add_init_script(GHI)
    p.reload()
    p.wait_for_selector(".soan textarea")
    p.route("**/api/hoi-thoai?tim=*", lambda r: (p.wait_for_timeout(60), r.continue_()))
    p.keyboard.press("Control+k")
    expect(p.locator(".tn-ds button").first).to_be_visible()
    p.evaluate("ghi(() => Math.round(document.querySelector('.tim-nhanh').getBoundingClientRect().height))")
    p.keyboard.type("gia tet", delay=130)
    cao = p.evaluate("dung()")
    assert len(set(cao)) == 1, sorted(set(cao))  # đang gõ thì đứng yên
    p.wait_for_timeout(900)
    khung, trong = p.evaluate("[document.querySelector('.tn-ds').getBoundingClientRect().height, [...document.querySelectorAll('.tn-ds > *')].at(-1).getBoundingClientRect().bottom - document.querySelector('.tn-ds').getBoundingClientRect().top + 6]")
    assert khung - trong <= 2, (khung, trong)  # gõ xong thì co về vừa kết quả


def test_nhan_xuong_thi_sam_hon_luc_re(p, tam):  # noqa: F811
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    (goc / "Wiki").mkdir(exist_ok=True)
    (goc / "Wiki" / "Pha phin.md").write_text("# Pha phin\n\n20 gam.", "utf-8")
    tam.goi("POST", "/api/viec", ten="Ghi nhịp", loi_giao="ghi nhịp đi", kieu="lam", lich={"kieu": "ngay", "gio": "07:00"})
    nen = "(q) => { for (let e = document.querySelector(q); e && !e.matches('.kd-ds, .kd-dong, main'); e = e.parentElement) { const m = getComputedStyle(e).backgroundColor; if (m !== 'rgba(0, 0, 0, 0)') return m; } return ''; }"
    for trang, q in (("wiki", ".wiki-ds a"), ("viec", ".kd-dong button[data-ma]:not([aria-pressed=true], [hidden])"), ("tep", ".tep-dong > li > a")):
        p.goto("/#/" + trang)
        expect(p.locator(q).first).to_be_visible()
        o = p.locator(q).first.bounding_box()
        p.mouse.move(o["x"] + 20, o["y"] + o["height"] / 2)
        p.wait_for_timeout(250)
        re_ = p.evaluate(nen, q)
        p.mouse.down()
        p.wait_for_timeout(50)
        nhan = p.evaluate(nen, q)
        p.mouse.move(5, 5)
        p.mouse.up()
        assert re_ and nhan and re_ != nhan, (trang, re_, nhan)


def test_may_nay_quay_lai_thi_co_so_ngay(p):  # noqa: F811
    p.route("**/api/may-nay", lambda r: (p.wait_for_timeout(700), r.continue_()))
    p.goto("/#/may-nay")
    expect(p.locator(".cac-so")).to_be_visible()
    p.goto("/#/tep")
    expect(p.locator(".tep-ds")).to_be_visible()
    lau = p.evaluate("""() => new Promise((xong) => { const tu = performance.now(); location.hash = '#/may-nay'; const hoi = () => document.querySelector('.cac-so') ? xong(performance.now() - tu) : requestAnimationFrame(hoi); hoi(); })""")
    assert lau < 300, lau
    expect(p.get_by_role("button", name="Tắt Zero")).to_be_visible()


# ---------- gọi tên, tìm, tương phản, vùng chạm ----------
def test_tro_chuyen_mot_ten_mot_noi(p, trinh_duyet, dia_chi, mit):  # noqa: F811
    p.goto("/#/cac-cuoc")
    expect(p.locator(".dau-trang h1")).to_have_text("Trò chuyện")
    expect(p).to_have_title(re.compile("Trò chuyện · Zero$"))
    p.keyboard.press("Control+k")
    p.keyboard.type("tro chuyen")
    expect(p.locator(".tn-ds [aria-selected=true] > span")).to_have_text("Trò chuyện")
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile("#/cac-cuoc$"))
    t = trang_cua(trinh_duyet, dia_chi, "Mít")
    t.goto("/#/model")
    t.get_by_role("link", name="Về màn chào").click()
    expect(t.locator(".chao-ban")).to_be_visible()
    t.context.close()


@pytest.mark.parametrize("go, ra", [("chi phi thang nay", "Chi phí"), ("doi giong", "Giọng nói"), ("khach dang doi", "Khách"), ("duyet bang gia", "Bảng giá Tết"), ("soan san", "Tự soạn sẵn"), ("tốn bao nhiêu tháng này", "Chi phí"), ("giá", "Tính giá vốn")])
def test_ctrl_k_hieu_cau_hai_ba_chu_nhu_loi_noi(p, tam, go, ra):  # noqa: F811
    if ra in ("Bảng giá Tết", "Tính giá vốn"):
        ht, ma = tam.gui("noi Xong.")
        tam.nghe(ma)
        tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=ra)
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill(go)
    expect(p.locator(".tn-ds [aria-selected=true] > span")).to_have_text(ra)


def test_trang_chi_tiet_co_ten_the_va_mot_h1(p, tam):  # noqa: F811
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    (goc / "Wiki").mkdir(exist_ok=True)
    (goc / "Wiki" / "Ủ trà.md").write_text("# Ủ trà\n\nBảy phút.", "utf-8")
    cg = tam.goi("POST", "/api/chuyen-gia", ten="Pha chế thử", mo_ta="Pha", vai="Pha.")["ma"]
    da = tam.goi("POST", "/api/du-an", ten="Quán hai")["ma"]
    team = tam.goi("POST", "/api/team", ten="Nhóm Tết", muc_dich="Tết", chuyen_gia=[cg])["ma"]
    ht, ma = tam.gui("noi Xong.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Xếp ca tuần sau")
    for dia, ten, trang in ((f"chuyen-gia/{cg}", "Pha chế thử", "Chuyên gia"), (f"du-an/{da}", "Quán hai", "Dự án"), (f"team/{team}", "Nhóm Tết", "Team"), ("wiki/Wiki%2F%E1%BB%A6%20tr%C3%A0.md", "Ủ trà", "Wiki")):
        p.goto("/#/" + dia)
        expect(p).to_have_title(re.compile(rf"^(\(\d+\) )?{ten} · {trang} · Zero$"))
        expect(p.get_by_role("heading", level=1)).to_have_text(ten)
    p.goto("/#/tro-chuyen/" + ht)
    expect(p.get_by_role("heading", level=1)).to_have_text("Xếp ca tuần sau")
    p.goto("/#/tro-chuyen")
    expect(p.get_by_role("heading", level=1)).to_have_count(1)  # lời chào


def test_tuong_phan_cao_van_thay_dang_chon_va_nut_chinh(trinh_duyet, dia_chi, tam):  # noqa: F811
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 800}, base_url=dia_chi, forced_colors="active")
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    t = x.new_page()
    can_mot_viec(t)
    t.goto("/#/viec")
    expect(t.locator(".bv-can")).to_be_visible()
    vien = "(e) => { const s = getComputedStyle(e); return s.outlineStyle + ' ' + s.outlineWidth; }"
    for q in (".ben .muc[aria-current]", ".the-trang [aria-current]", ".kd-dong [aria-pressed=true]", ".bv-cong :checked + span"):
        assert t.locator(q).first.evaluate(vien) == "solid 2px", q
    assert t.locator(".ben .muc:not([aria-current])").first.evaluate(vien).startswith("none")
    t.get_by_role("button", name="Sửa lời giao").click()
    day = lambda ten: t.locator(".bv-can").get_by_role("button", name=ten, exact=True).evaluate("(e) => getComputedStyle(e).borderTopWidth")  # noqa: E731
    assert (day("Giao lại"), day("Thôi")) == ("2px", "1px")
    x.close()


def test_cong_tac_va_vong_nhin_o_tong_toi_du_3_1(p):  # noqa: F811
    p.goto("/#/cai-dat")
    expect(p.locator(".cong-tac").first).to_be_visible()
    ty = """(mau) => { const e = document.documentElement; e.dataset.theme = "dark"; mau ? (e.dataset.mau = mau) : delete e.dataset.mau;
        const c = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
        const sang = (m) => { c.clearRect(0, 0, 1, 1); c.fillStyle = m; c.fillRect(0, 0, 1, 1); const [r, g, b] = [...c.getImageData(0, 0, 1, 1).data].map((x) => (x /= 255) <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
        const mauCua = (v) => { const i = document.createElement("i"); i.style.color = v; document.body.append(i); const m = getComputedStyle(i).color; i.remove(); return m; };
        const tl = (a, b) => { const [x, y] = [sang(a), sang(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
        const o = document.createElement("input"); o.type = "checkbox"; o.className = "cong-tac"; o.checked = true; o.style.transition = "none"; document.body.append(o); const vien = getComputedStyle(o).borderTopColor; o.remove();
        return [tl(vien, mauCua("var(--mat)")), tl(mauCua("var(--vong)"), mauCua("var(--mat-chon)"))]; }"""
    for mau in ("", "hong", "la", "bien"):
        cong, vong = p.evaluate(ty, mau)
        assert cong >= 3 and vong >= 3, (mau or "cam", cong, vong)


def test_dien_thoai_ten_team_va_nut_xep_cot_du_44px(trinh_duyet, dia_chi, tam):  # noqa: F811
    cg = tam.goi("POST", "/api/chuyen-gia", ten="Chạm thử", mo_ta="Chạm", vai="Chạm.")["ma"]
    tam.goi("POST", "/api/team", ten="Nhóm chạm", muc_dich="Chạm", chuyen_gia=[cg])
    t = trang_cua(trinh_duyet, dia_chi, "Tâm", 390, 844, is_mobile=True, has_touch=True)
    t.goto("/#/team")
    o = t.locator(".cg-mo", has_text="Nhóm chạm")
    expect(o).to_be_visible()
    assert o.bounding_box()["height"] >= 44
    ht, ma = tam.gui("khoi " + json.dumps("| Món | Giá |\n|---|---:|\n| Sữa | 12.000 |\n| Trà | 9.000 |\n| Hạt | 7.000 |"))
    tam.nghe(ma)
    t.goto("/#/tro-chuyen/" + ht)
    cot = t.locator(".xep-cot").first
    expect(cot).to_be_visible()
    assert cot.bounding_box()["height"] >= 44
    t.context.close()


def test_ngan_keo_dien_thoai_cac_muc_xep_mot_cot_thang_hang(dia_chi, trinh_duyet, mit):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, "Mít", 390, 844, has_touch=True, is_mobile=True)
    t.evaluate("document.body.classList.add('mo-ngan')")
    o = t.evaluate("""() => [...document.querySelectorAll('.ben .muc-moi, .ben .muc-tim, .cac-muc .muc, .cac-muc .nhom-ten')].filter((x) => x.checkVisibility())
        .map((x) => ({ chu: Math.round(x.querySelector('span').getBoundingClientRect().x), y: Math.round(x.getBoundingClientRect().y) }))""")
    assert len(o) >= 4 and len({x["chu"] for x in o}) == 1, o
    assert [x["y"] for x in o] == sorted({x["y"] for x in o}), o
    t.context.close()
