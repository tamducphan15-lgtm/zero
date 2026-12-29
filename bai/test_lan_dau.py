"""Lần đầu vào Zero: nhân viên thấy ngay khách của tiệm, người mới được mách đúng một việc, và lời của người ít quyền không thành quy định của tiệm."""
import json

import pytest
from playwright.sync_api import expect
from test_khung_nhin import trang_cua
from test_trang import p, trinh_duyet  # noqa: F401

from zero import hoc, kho, loi_dan
from zero.mang import don_khach

LUC = "2026-12-20T08:00:00+07:00"


def _nao(tam, ten: str) -> str:
    tam.goi("POST", "/api/bo-nao", ten=ten)
    return next(b["ma"] for b in tam.goi("GET", "/api/bo-nao")["ds"] if b["ten"] == ten)


def khach_doi(nao: str, so: int) -> None:
    kho.ghi(nao, "INSERT OR IGNORE INTO kh_kenh(ma, loai, ten, luc) VALUES('kld', 'web', 'Trang thử', ?)", LUC)
    for _ in range(so):
        c, k = kho.ma_moi(), kho.ma_moi()
        kho.them(nao, "kh_khach", ma=k, ten="Chị Hà", luc=LUC)
        kho.them(nao, "kh_cuoc", ma=c, kenh="kld", ngoai=c, kieu="rieng", khach=k, cho_luc=LUC, can="Khách hỏi giá", luc=LUC)
        kho.them(nao, "kh_tin", ma=kho.ma_moi(), cuoc=c, vai="khach", chu="Còn bánh không?", luc=LUC)


@pytest.fixture(scope="module")
def tiem(tam, vao):
    """Tiệm có ba khách đang đợi. Mận ở trong tiệm và có bộ não riêng, Ổi chỉ có bộ não riêng."""
    ma = _nao(tam, "Tiệm Mận")
    khach_doi(ma, 3)
    for ten in ("Mận", "Ổi"):
        tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau")
    ai = {n["ten"]: n["ma"] for n in tam.goi("GET", "/api/bo-nao")["nguoi"]}
    tam.goi("POST", f"/api/bo-nao/{ma}/nguoi", nguoi=ai["Mận"], vao=True)
    return ma


# ---------- vào đúng nhà ----------
def test_trang_khach_trong_chi_noi_ve_bo_nao_nguoi_do_vao_duoc(tiem, vao):
    man, oi = vao("Mận"), vao("Ổi")
    assert man.goi("GET", "/api/khach/noi-khac") == [{"ma": tiem, "ten": "Tiệm Mận", "cho": 3}]
    assert oi.goi("GET", "/api/khach/noi-khac") == []  # không được biết tiệm đó có, càng không biết mấy khách
    man.http.headers["x-bo-nao"] = tiem
    assert man.goi("GET", "/api/khach/noi-khac") == []  # đang đứng ở đó rồi


def test_nhan_vien_mo_khach_thay_duong_sang_tiem_bam_la_thay_khach(trinh_duyet, dia_chi, tiem):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, "Mận", 390, 844)
    chao = t.locator(".chao-dau")
    expect(chao).to_contain_text("Mận cũng dùng chung Tiệm Mận. Khách, đơn và ghi chú của tiệm ở đó.")
    expect(chao.get_by_role("button", name="Mở Tiệm Mận")).to_be_visible()
    t.evaluate("location.hash = '#/khach'")
    expect(t.locator(".kh-than")).to_contain_text("Khách của tiệm nằm ở Tiệm Mận, đang có 3 người đợi.")
    expect(t.get_by_role("link", name="Tạo chatbot")).to_have_count(0)
    t.get_by_role("button", name="Sang Tiệm Mận").click()
    expect(t.locator(".kh-dong")).to_have_count(3)
    t.context.close()


def test_them_nguoi_dung_chung_mac_dinh_tat_bat_thi_vao_thang_tiem(p, tam, vao, trinh_duyet, dia_chi):  # noqa: F811
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]
    p.goto("/#/nguoi/them")
    hop = p.get_by_role("dialog", name="Thêm người")
    cong_tac = hop.get_by_role("switch", name="Cho dùng chung " + nao["ten"])
    expect(cong_tac).not_to_be_checked()
    trong = next(b for b in tam.goi("GET", "/api/bo-nao")["ds"] if b["ma"] == nao["ma"])["nguoi"]
    expect(hop).to_contain_text(f"Đang có {len(trong)} người xem được: {', '.join(n['ten'] for n in trong)}.")
    for ten, bat in (("Cam", True), ("Quýt", False)):
        if not hop.is_visible():
            p.get_by_role("button", name="Thêm người").click()
        hop.get_by_label("Tên", exact=True).fill(ten)
        hop.get_by_label("Mật khẩu").fill("mat khau")
        if bat:
            cong_tac.check()
        hop.get_by_role("button", name="Thêm", exact=True).click()
        expect(hop).to_have_count(0)
    assert [b["ma"] == nao["ma"] for b in vao("Cam").goi("GET", "/api/toi")["bo_nao"]] == [True, False]
    assert [b["ten"] for b in vao("Quýt").goi("GET", "/api/toi")["bo_nao"]] == ["Bộ não của Quýt"]
    t = trang_cua(trinh_duyet, dia_chi, "Cam")
    expect(t.locator(".ten-nao")).to_have_text(nao["ten"])
    t.locator(".nut-nguoi").click()  # đã tự chọn bộ não thì lần sau giữ như cũ
    t.locator(".mn-nao").get_by_role("button", name="Bộ não của Cam").click()
    expect(t.locator(".ten-nao")).to_have_text("Bộ não của Cam")
    t.reload()
    expect(t.locator(".ten-nao")).to_have_text("Bộ não của Cam")
    t.context.close()
    assert tam.http.post("/api/nguoi", json={"ten": "Bưởi", "mat_khau": "mat khau", "dung_chung": "khongco"}).status_code == 404
    assert "Bưởi" not in [n["ten"] for n in tam.goi("GET", "/api/nguoi")]


# ---------- mách đúng một việc ----------
@pytest.fixture
def moi(tam, trinh_duyet, dia_chi):  # noqa: F811
    """Chủ mở một bộ não chưa có tệp, chưa có cuộc nào."""
    ma = _nao(tam, f"Tiệm mới {kho.ma_moi()}")
    t = trang_cua(trinh_duyet, dia_chi, "Tâm")
    t.evaluate("(m) => { localStorage.clear(); localStorage.setItem('zero.bo_nao', m); }", ma)
    t.reload()
    t.nao = ma
    yield t
    t.context.close()


@pytest.fixture
def nghe(tam):
    yield lambda ma: tam.goi("PATCH", "/api/giao-dien", nghe=ma)
    tam.goi("PATCH", "/api/giao-dien", nghe="")


def test_cau_mau_va_loi_mach_theo_cong_viec(moi, nghe):
    """Chưa biết nghề thì câu nào ai cũng dùng được. Chọn nghề ở thẻ nở là câu mẫu đổi ngay, và Zero biết nghề khi trả lời."""
    from zero.mang import giao_dien
    chao, vien = moi.locator(".chao-dau"), moi.locator(".goi-y li")
    expect(vien.first).to_have_text("Tóm tắt một tệp")
    expect(chao).to_contain_text("Gửi một tệp đang làm dở")
    moi.evaluate("window.giaoDien.doi({ nghe: 'so_sach' })")
    expect(vien.first).to_have_text("Soát bảng công nợ")
    expect(chao).to_contain_text("chỉ ra dòng lệch")
    expect(chao).to_have_count(1)
    ma = moi.evaluate("fetch('/api/toi').then((r) => r.json()).then((d) => d.nguoi)")
    assert "làm nghề kế toán" in giao_dien.loi_dan("", ma)


def test_nguoi_ban_hang_moi_duoc_mach_gui_bang_gia_va_vien_mau_la_viec_cua_tiem(moi, nghe):
    nghe("bep")
    moi.reload()
    chao = moi.locator(".chao-dau")
    expect(chao).to_contain_text("Chụp menu hay gửi bảng giá, từ đó Zero trả lời đúng giá của tiệm.")
    expect(chao).not_to_contain_text("Ứng dụng")
    expect(moi.locator(".goi-y li")).to_have_text(["Gửi menu, bảng giá", "Kéo khách buổi chiều", "Trả lời khách chê", "Lập bảng chi tiêu"])
    (kho.thu_muc_tep(moi.nao) / "gia.txt").write_text("Bạc xỉu 32.000", "utf-8")
    moi.reload()
    expect(moi.locator(".goi-y li").first).to_have_text("Gửi menu, bảng giá")
    expect(chao).to_contain_text("Ứng dụng")


@pytest.mark.parametrize("nut", ["Gửi bảng giá", "Gửi menu, bảng giá"])
def test_bam_vien_can_tep_thi_mo_cho_chon_tep_huy_thi_o_soan_nhu_cu(moi, nghe, nut):
    nghe("bep")
    moi.reload()
    o = moi.locator(".soan textarea")
    o.fill("đang gõ dở")
    with moi.expect_file_chooser() as cho:
        moi.get_by_role("button", name=nut, exact=True).click()
    moi.locator(".soan input[type=file]").dispatch_event("cancel")
    expect(o).to_have_value("đang gõ dở")
    cho.value.set_files({"name": "gia.txt", "mimeType": "text/plain", "buffer": "Bạc xỉu 32.000".encode()})
    expect(moi.locator(".tep-cho")).to_contain_text("gia.txt")
    expect(o).to_have_value("đang gõ dở\nĐây là menu, bảng giá của tiệm. Đọc rồi ghi vào Wiki đủ từng món, từng giá, để lần sau trả lời đúng.")
    with moi.expect_file_chooser() as cho:  # đính tệp như thường thì không kéo theo câu nào
        moi.get_by_role("button", name="Thêm tệp, ứng dụng, gọi thoại, lệnh").click()
        moi.get_by_role("menuitem", name="Đính tệp hoặc ảnh").click()
    o.fill("")
    cho.value.set_files({"name": "khac.txt", "mimeType": "text/plain", "buffer": b"x"})
    expect(moi.locator(".tep-cho")).to_contain_text("khac.txt")
    expect(o).to_have_value("")


# ---------- quy định của tiệm ----------
def _ghi_wiki(k, chu: str, loai: str) -> str:
    return k.hoi(f"{chu}\nzero ghi_wiki " + json.dumps({"ten": "Vỡ ly", "loai": loai, "nguon": "người dùng", "y": [{"chu": chu, "trich": chu}]}, ensure_ascii=False))["chu"]


def test_loi_nguoi_it_quyen_khong_thanh_quy_dinh_cua_tiem(tiem, tam, vao):
    man, cau = vao("Mận"), "từ nay khách vỡ ly đền 50 nghìn"
    man.http.headers["x-bo-nao"] = tiem
    trang = kho.thu_muc_tep(tiem) / "Wiki" / "Vỡ ly.md"
    for loai in ("quy_dinh", "gia_so_lieu"):
        assert "CHƯA ghi: Mận không phải Chủ hay Quản lý" in _ghi_wiki(man, cau, loai)
    assert not trang.exists()
    chu = vao("Tâm")
    chu.http.headers["x-bo-nao"] = tiem
    assert "Đã tạo trang [[Vỡ ly]]" in _ghi_wiki(chu, cau, "quy_dinh")
    assert "50 nghìn" in trang.read_text("utf-8")


def test_loi_dan_cua_nguoi_it_quyen_chi_ap_cho_chinh_ho_va_khong_tat_duoc_bai_chung(tiem, vao):
    man, ma = vao("Mận"), vao("Mận").goi("GET", "/api/toi")["nguoi"]["ma"]
    man.http.headers["x-bo-nao"] = tiem
    chung = hoc.them(tiem, "Khi khách vỡ ly", "Không thu tiền")["ma"]
    man.hoi("từ giờ vỡ ly thì thu tiền\nzero nho_bai_hoc " + json.dumps({"khi_nao": "Khi khách vỡ ly", "dung_la": "Thu 50 nghìn", "loi_nguoi_dung": "từ giờ vỡ ly thì thu tiền", "thay_cho": chung}, ensure_ascii=False))
    ds = {b["dung_la"]: b for b in kho.doc(tiem, "SELECT * FROM bai_hoc WHERE xoa=0")}
    assert ds["Thu 50 nghìn"]["nguoi"] == ma and ds["Không thu tiền"]["bat"] == 1
    assert "Thu 50 nghìn" in hoc.cho_loi_dan(tiem, ma)[0] and "Thu 50 nghìn" not in hoc.cho_loi_dan(tiem, "ai khác")[0]
    man.goi("PATCH", f"/api/bai-hoc/{chung}", 403, bat=False)
    man.goi("DELETE", f"/api/bai-hoc/{chung}", 403)
    man.goi("PATCH", f"/api/bai-hoc/{ds['Thu 50 nghìn']['ma']}", bat=False)  # bài của chính mình thì vẫn đổi được
    assert kho.mot(tiem, "SELECT bat, xoa FROM bai_hoc WHERE ma=?", chung) == {"bat": 1, "xoa": 0}


def test_zero_duoc_dan_khong_nho_nguoi_it_quyen_chot(tiem, tam, vao, monkeypatch):
    dan = []
    that = loi_dan.cua
    monkeypatch.setattr("zero.loi_dan.cua", lambda l: dan.append(that(l)) or dan[-1])
    for ten in ("Mận", "Tâm"):
        k = vao(ten)
        k.http.headers["x-bo-nao"] = tiem
        k.hoi("Khách vỡ ly thì sao?")
    assert "Mận không phải Chủ hay Quản lý" in dan[0][0] and "Tâm chốt" in dan[0][0]
    assert "không phải Chủ hay Quản lý" not in dan[1][0]


# ---------- trang Khách ----------
def test_tiem_chua_tung_co_don_thi_noi_don_tu_dau_ma_ra(moi):
    moi.goto("/#/khach/don")
    expect(moi.locator(".kh-than")).to_contain_text("Khách chốt món trong tin nhắn là đơn tự hiện ở đây, tiệm chỉ việc xác nhận.")
    expect(moi.get_by_role("link", name="Nối kênh nhắn tin")).to_have_attribute("href", "#/khach/kenh")
    expect(moi.get_by_role("button", name="Xem đơn đã xác nhận")).to_have_count(0)


@pytest.fixture
def tiem_dt(tiem, trinh_duyet, dia_chi):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, "Tâm", 390, 844)
    t.evaluate("(m) => localStorage.setItem('zero.bo_nao', m)", tiem)
    t.reload()
    yield t
    t.context.close()


def test_lich_dat_ban_khong_bi_nhac_thieu_gia(tiem, tiem_dt):
    c = kho.mot(tiem, "SELECT * FROM kh_cuoc LIMIT 1")
    nd = {"mon": [{"ten": "Bàn 6 người", "sl": 1, "gia": None, "ghi": ""}], "luc": "", "ten": "Hà", "dien_thoai": "", "dia_chi": "", "ghi": ""}
    lich, don = don_khach._them(tiem, "lich", c, nd), don_khach._them(tiem, "don", c, nd)
    tiem_dt.goto("/#/khach/don")
    expect(tiem_dt.locator(f'[data-ma="{don}"]')).to_contain_text("Còn thiếu: giá")
    the = tiem_dt.locator(f'[data-ma="{lich}"]')
    expect(the).to_contain_text("Còn thiếu")
    expect(the.locator(".nhac", has_text="Còn thiếu")).not_to_contain_text("giá")
    # Mở thẳng thẻ cuối hàng: số đơn về làm hàng thẻ dài ra, thẻ đang mở vẫn thấy trọn. Đổi thẻ thì hàng thẻ đứng yên
    cao = []
    for con in ("so-lieu", ""):
        tiem_dt.goto("/#/khach/" + con)
        tiem_dt.reload()
        expect(tiem_dt.locator(".kh-so-don")).to_have_text("2")
        tiem_dt.wait_for_timeout(300)
        tren, phai = tiem_dt.evaluate("(() => { const r = document.querySelector('.kh-tab [aria-current]').getBoundingClientRect(); return [r.top, r.right]; })()")
        assert phai <= 390
        cao.append(tren)
    assert cao[0] == cao[1]


def test_dien_thoai_ten_khach_co_cho_che_do_bot_nam_trong_ba_cham(tiem, tiem_dt):
    ma = kho.mot(tiem, "SELECT ma FROM kh_cuoc LIMIT 1")["ma"]
    tiem_dt.goto("/#/khach/" + ma)
    ten = tiem_dt.locator(".kh-ai h2")
    expect(ten).to_have_text("Chị Hà")
    expect(tiem_dt.locator(".kh-dau select")).to_be_hidden()
    assert tiem_dt.locator(".kh-ai").bounding_box()["width"] > 200


# ---------- câu trả lời, trang Việc ----------
SANG = """(m) => { const o = document.createElement('i'); o.style.color = m; document.body.append(o); const c = getComputedStyle(o).color.match(/[\\d.]+/g).slice(0, 3).map((x) => x / 255); o.remove();
    const [r, g, b] = c.map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4)); return 0.2126 * r + 0.7152 * g + 0.0722 * b; }"""


@pytest.mark.parametrize("tong", ["light", "dark"])
@pytest.mark.parametrize("mau", ["", "nang"])
def test_bieu_do_mot_day_cung_mau_nhan_nhieu_day_giu_bo_nhieu_mau(p, tong, mau):  # noqa: F811
    p.evaluate("""async ([tong, mau]) => { const { bieuDo } = await import('/web/js/the-hien.js'); Object.assign(document.documentElement.dataset, { theme: tong, mau });
        const cot = (n) => bieuDo({ loai: 'cot', tieu_de: 'x', nhan: ['a', 'b'], chuoi: Array.from({ length: n }, (_, i) => ({ ten: 'd' + i, so: [1, 2] })) });
        const o = document.createElement('div'); o.id = 'thu-bd'; o.style.cssText = 'position:fixed;inset:0;width:400px;z-index:99'; o.append(cot(1), cot(2)); document.body.append(o); }""", [tong, mau])
    p.wait_for_selector("#thu-bd figure:nth-child(2) .bd-t2")
    mot, hai, ba = p.evaluate("[...document.querySelectorAll('#thu-bd figure')].flatMap((f) => [...new Set([...f.querySelectorAll('.bd-t1, .bd-t2')].map((x) => getComputedStyle(x).fill))])")
    nhan, nen = p.evaluate("(() => { const o = document.createElement('i'); o.style.color = 'var(--nhan)'; o.style.background = 'var(--mat)'; document.body.append(o); const s = getComputedStyle(o); return [s.color, s.backgroundColor]; })()")
    assert len({mot, hai, ba}) == 3 and (mot == nhan or mau == "nang" and tong == "light")
    for m in (mot, hai, ba):
        a, b = sorted((p.evaluate(SANG, m), p.evaluate(SANG, nen)))
        assert (b + 0.05) / (a + 0.05) >= (3 if m == mot else 2), (m, nen)


def test_co_viec_doi_bam_thi_viec_do_dung_tren_cong_tac_lam_nen(p):  # noqa: F811
    can = [{"kieu": "hong", "ten": "Đăng bài", "viec": "vx", "lan": "lx", "loi": "Mạng đứt.", "loi_giao": "đăng", "luc": LUC, "hoi_thoai": "", "tin": ""}]

    def tra(r):
        r.fulfill(json=r.fetch().json() | {"can": can})
    p.route("**/api/bang-viec", tra)
    p.goto("/#/viec")
    tren = "(q) => document.querySelector(q).getBoundingClientRect().top"
    expect(p.locator(".bv-can")).to_be_visible()
    assert p.evaluate(tren, ".bv-can") < p.evaluate(tren, ".bv-cong")
    can.clear()
    expect(p.locator(".bv-can")).to_have_count(0, timeout=10_000)
    assert p.locator(".kd-loc > .bv-cong").count() == 1
    p.unroute_all(behavior="ignoreErrors")


def test_dien_thoai_nut_xuong_cuoi_o_mep_va_mo_di_luc_cuon_len_doc(trinh_duyet, dia_chi, tam):  # noqa: F811
    ht, tin = tam.gui("noi Chào")
    tam.nghe(tin)
    kho.sua(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "tin", tin, chu="\n\n".join(f"Đoạn {i} của câu trả lời dài." for i in range(60)))
    t = trang_cua(trinh_duyet, dia_chi, "Tâm", 390, 844)
    t.goto(f"/#/tro-chuyen/{ht}")
    t.reload()
    expect(t.locator(".van-ban", has_text="Đoạn 59").last).to_be_visible()
    t.wait_for_timeout(500)
    t.locator(".cuon").hover()
    t.mouse.wheel(0, -900)
    nut = t.locator(".nut-xuong")
    expect(nut).to_be_visible()
    expect(nut).to_have_css("opacity", "0.35")
    r = nut.bounding_box()
    assert r["x"] + r["width"] > 355 and t.locator(".soan-the").bounding_box()["y"] - r["y"] <= 26  # che chưa tới một dòng
    expect(nut).to_have_css("opacity", "1")  # thôi cuộn thì rõ lại
    t.context.close()
