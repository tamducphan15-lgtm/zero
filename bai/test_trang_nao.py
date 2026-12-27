"""Các trang bộ não trong trình duyệt thật: viết ghi chú ngay ở Wiki, nối bằng `[[`, tìm tệp, thêm trí nhớ một câu."""
import base64
import re
from datetime import datetime

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet, vien  # noqa: F401

from zero.mang import tri_nho


def test_them_ghi_chu_la_go_ngay_noi_toi_ghi_chu_khac_va_xong_thi_doc(p):  # noqa: F811
    p.request.put("/api/tep/len?duong=Cà phê muối.md", data="Kem muối")
    p.goto("/#/wiki")
    p.get_by_role("button", name="Thêm").click()
    p.get_by_label("Tên ghi chú").fill("Thực đơn mùa đông")
    p.keyboard.press("Enter")
    o = p.get_by_role("textbox", name="Nội dung")
    expect(o).to_be_focused()
    expect(p.locator(".ben [aria-current]")).to_have_text("Wiki")
    o.press_sequentially("Bán thêm [[ca phe")
    expect(p.locator(".tep-goi-ten li").first).to_have_text("Cà phê muối")
    o.press("Enter")
    expect(o).to_have_value("Bán thêm [[Cà phê muối]]")
    p.get_by_role("button", name="Xong").click()
    p.locator(".van-ban .noi-wiki").click()
    expect(p.get_by_role("region", name="Được nhắc ở")).to_contain_text("Thực đơn mùa đông")
    p.get_by_role("button", name="Tuỳ chọn cho ghi chú này").click()
    p.get_by_role("menuitem", name="Đổi tên").click()
    expect(p.get_by_label("Tên mới")).to_have_value("Cà phê muối")
    p.get_by_label("Tên mới").fill("Cà phê kem muối")
    p.keyboard.press("Enter")
    expect(p.get_by_role("heading", name="Cà phê kem muối")).to_be_visible()
    expect(p).to_have_url(re.compile("#/wiki/"))
    expect(p.locator(".khay-bao")).to_contain_text("Đã sửa 1 liên kết ở Thực đơn mùa đông")
    p.locator(".khay-bao").get_by_role("button", name="Hoàn tác").click()
    expect(p.get_by_role("heading", name="Cà phê muối")).to_be_visible()


def test_tim_tep_gop_ten_va_noi_dung_tai_lai_van_con_va_tep_vua_len_noi_len(p, tmp_path):  # noqa: F811
    for ten, chu in (("Trà đào.md", "Trà đào cam sả"), ("Ghi.txt", "nhớ mua trà đào")):
        (tmp_path / ten).write_text(chu, "utf-8")
    p.goto("/#/tep")
    p.locator("input[type=file]").first.set_input_files([tmp_path / "Trà đào.md", tmp_path / "Ghi.txt"])
    expect(p.locator(".vua-len")).to_have_count(2)
    expect(p.locator(".khay-bao")).to_contain_text("Đã tải lên 2 tệp")
    p.get_by_role("searchbox").fill("tra dao")
    expect(p.get_by_text("Trong nội dung", exact=True)).to_be_visible()
    p.reload()
    dong = p.locator(".tep-dong > li")
    expect(p.get_by_text("Trong nội dung", exact=True)).to_be_visible()
    expect(dong).to_have_count(2)
    expect(dong.first.locator("mark").first).to_have_text("Trà")
    p.get_by_role("searchbox").fill("khongcogi")
    expect(p.get_by_text('Không tệp nào có "khongcogi" trong tên hay nội dung.')).to_be_visible()


def test_them_tri_nho_chi_can_mot_cau(p, monkeypatch):  # noqa: F811
    async def gia(*a, **k):
        return {"loai": "quyet_dinh", "chu": ""}
    monkeypatch.setattr(tri_nho.dong_co, "hoi_json", gia)
    p.goto("/#/tri-nho")
    p.get_by_role("button", name="Thêm").click()
    p.get_by_label("Điều cần nhớ").first.fill("Tiệm nghỉ mùng 1 Tết")
    p.get_by_role("button", name="Lưu").first.click()
    expect(p.get_by_role("region", name="Quyết định")).to_contain_text("Tiệm nghỉ mùng 1 Tết")


def test_wiki_loc_theo_thu_muc_go_la_tim_trong_moi_ghi_chu_va_can_xem_nam_cung_cot(p):  # noqa: F811
    for d in ("Kho hàng/Kệ A.md", "Kho hàng/Kệ B.md", "Lịch bảo trì.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="Ghi tạm, xem [[Kệ thất lạc]]")
    p.goto("/#/wiki")
    loc = p.get_by_role("group", name="Lọc ghi chú")
    vien(loc, "Kho hàng").click()
    expect(p.locator(".wiki-ds strong")).to_have_text([re.compile("Kệ"), re.compile("Kệ")])
    p.get_by_role("searchbox").fill("lich bao tri")
    expect(p.locator(".wiki-ds strong").first).to_have_text("Lịch bảo trì")
    expect(loc.get_by_role("button", name="Tất cả")).to_have_attribute("aria-pressed", "true")
    vien(loc, "Cần xem").click()
    expect(p.get_by_role("region", name="Liên kết tới ghi chú chưa có")).to_contain_text("Kệ thất lạc")
    expect(p.get_by_role("searchbox")).to_have_value("")


def test_tep_loc_theo_loai_chon_tep_thi_hien_viec_lam_duoc_va_thung_rac_lay_lai(p):  # noqa: F811
    for d in ("Lọc/thu.csv", "Lọc/chi.csv", "Lọc/ý.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="a,b")
    p.goto("/#/tep/" + "Lọc")
    loc, dong = p.get_by_role("group", name="Lọc tệp"), p.locator(".tep-dong > li")
    expect(dong).to_have_count(3)
    vien(loc, "Bảng tính").click()  # lọc trong mọi thư mục
    expect(p.get_by_label("Chọn chi.csv")).to_be_visible()
    con = int(loc.locator("button", has_text="Bảng tính").locator("small").text_content())
    expect(dong).to_have_count(con)
    p.reload()
    expect(loc.get_by_role("button", name="Bảng tính")).to_have_attribute("aria-pressed", "true")
    expect(dong).to_have_count(con)
    p.go_back()  # lùi là về lại thư mục vừa đứng
    expect(dong).to_have_count(3)
    p.go_forward()
    expect(dong).to_have_count(con)
    p.get_by_role("searchbox").fill("chi")  # tìm rồi lại lọc theo loại: địa chỉ chỉ còn loại
    expect(p).to_have_url(re.compile("tim=chi$"))
    vien(loc, "Bảng tính").click()
    expect(p).to_have_url(re.compile("#/tep\\?loc=bang$"))
    p.get_by_label("Chọn chi.csv").check()
    p.locator(".tep-thanh").get_by_role("button", name="Xoá").click()
    if p.get_by_role("dialog").count():
        p.get_by_role("dialog").get_by_role("button", name="Xoá").click()
    expect(dong).to_have_count(con - 1)
    vien(loc, "Thùng rác").click()
    expect(loc.locator("button", has_text="Ghi chú")).to_be_attached()  # vào thùng rác các viên Loại vẫn ở đó
    li = p.locator(".tep-dong > li", has_text="chi.csv")
    li.get_by_role("button", name="Lấy lại").click()
    expect(li).to_have_count(0)
    vien(loc, "Tất cả").click()
    expect(p.locator(".tep-dong > li", has_text="Lọc")).to_have_count(1)


def du_ky_nang(tam):
    """Từ 12 kỹ năng thì trang mới có hàng viên lọc."""
    for i in range(12 - len(tam.goi("GET", "/api/ky-nang")["ky_nang"])):
        tam.goi("POST", "/api/ky-nang", ten=f"Thêm cho đủ {i}", nhom="Khác", khi_nao="Khi cần", chu="Bước một")


def test_tri_nho_va_ky_nang_xem_rieng_mot_loai_va_thu_da_xoa(p, tam):  # noqa: F811
    for i in range(9):
        tam.goi("POST", "/api/tri-nho", loai="ua_thich", chu=f"Thích kiểu {i}", ten="", goi_khac=[], ma_ud={})
    p.goto("/#/tri-nho")
    the, loc = p.get_by_role("region", name="Ưa thích"), p.get_by_role("group", name="Lọc trí nhớ")
    expect(the.locator("li")).to_have_count(8)
    the.get_by_role("button", name="Xem tất cả").click()
    expect(p.locator(".nho-dong")).to_have_count(int(loc.locator("button", has_text="Ưa thích").locator("small").text_content()))
    the.get_by_role("button", name="Xoá").first.click()
    vien(loc, "Đã xoá").click()
    p.get_by_role("region", name="Đã xoá").get_by_role("button", name="Lấy lại").first.click()
    tam.goi("POST", "/api/ky-nang", ten="Gói quà", nhom="Bán hàng", khi_nao="Khi gói quà", chu="Bước một")
    tam.goi("POST", "/api/ky-nang", ten="Chốt sổ", nhom="Kế toán", khi_nao="Khi chốt sổ", chu="Bước một")
    du_ky_nang(tam)
    p.goto("/#/ky-nang")
    loc = p.get_by_role("group", name="Lọc kỹ năng")
    vien(loc, "Kế toán").click()
    expect(p.locator(".kn-dong strong")).to_have_text(["Chốt sổ"])
    p.get_by_role("switch", name="Dùng: Chốt sổ").click()
    vien(loc, "Đang tắt").click()
    expect(p.locator(".kn-dong strong")).to_have_text(["Chốt sổ"])
    p.get_by_role("button", name="Thêm kỹ năng").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Nhờ Zero viết", "Tự viết", "Nhập từ máy"])


def test_cac_trang_khung_chung_khong_tran_ngang_o_dien_thoai(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    for trang in ("wiki", "tep", "tri-nho", "bai-hoc", "chia-se", "ky-nang", "kho-zero", "code", "ung-dung", "du-an"):
        p.goto("/#/" + trang)
        expect(p.locator(".kd-dau")).to_be_visible()
        assert p.evaluate("[document.documentElement.scrollWidth - innerWidth, document.querySelector('.trang-cuon').scrollWidth - document.querySelector('.trang-cuon').clientWidth]") == [0, 0], trang
        assert p.evaluate("(() => { const r = [...document.querySelectorAll('.kd-dau > *')].map((e) => e.getBoundingClientRect()); return trungHang(r[0], r.at(-1)); function trungHang(a, b) { return Math.abs(a.top + a.height / 2 - b.top - b.height / 2) < 4; } })()"), trang  # nút ngắn đứng cùng hàng với ô tìm


def test_wiki_thu_muc_con_dung_thang_o_hang_loc_ghi_chu_le_la_chua_xep(p):  # noqa: F811
    for d in ("Wiki/Công thức/Kem muối.md", "Wiki/Quy định/Giờ mở cửa.md", "Wiki/Ý lẻ.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="Ghi tạm")
    p.goto("/#/wiki")
    loc = p.get_by_role("group", name="Lọc ghi chú")
    vien(loc, "Công thức").click()
    expect(p.locator(".wiki-ds strong")).to_have_text(["Kem muối"])
    expect(loc.get_by_role("button", name=re.compile("^Wiki"))).to_have_count(0)
    p.reload()
    expect(p.locator(".wiki-ds strong")).to_have_text(["Kem muối"])  # tải lại vẫn đúng thư mục
    vien(loc, "Chưa xếp").click()
    expect(p.locator(".wiki-ds strong", has_text="Ý lẻ")).to_be_visible()
    expect(p.locator(".wiki-ds strong", has_text="Kem muối")).to_have_count(0)


def test_so_dem_ve_dung_luc_dang_nhan_vien_loc_thi_khong_mat_cu_bam(p):  # noqa: F811
    """Hàng viên từng bị tháo ra gắn lại mỗi khi có viên hiện thêm hay ẩn đi. Trúng lúc đang giữ chuột thì trình duyệt bỏ cú bấm, danh sách đứng nguyên."""
    for d in ("Wiki/Công thức/Kem muối.md", "Wiki/Quy định/Giờ mở cửa.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="Ghi tạm")
    p.goto("/#/wiki")
    loc = p.get_by_role("group", name="Lọc ghi chú")
    expect(vien(loc, "Công thức")).to_be_visible()
    p.wait_for_load_state("networkidle")
    giu = []
    p.route("**/api/wiki/soat", lambda r: giu.append(r))  # số ở "Cần xem" lần trước là có, lần này về muộn và bằng 0: viên đó ẩn đi
    p.reload()
    v = vien(loc, "Công thức")
    v.hover()
    p.mouse.down()
    giu[0].fulfill(json={k: [] for k in ("mau_thuan", "trung", "qua_han", "lien_ket_chet", "khong_nguon", "mo_coi")})
    p.wait_for_timeout(400)
    p.mouse.up()
    expect(p.locator(".wiki-ds strong", has_text="Giờ mở cửa")).to_have_count(0)
    expect(p.locator(".wiki-ds strong", has_text="Kem muối").first).to_be_visible()


def test_dong_loc_nam_o_dia_chi_tai_lai_va_bam_lui_van_dung_cho(p, tam):  # noqa: F811
    for ten, nhom in (("Đóng thùng", "Kho"), ("Tính lương", "Sổ sách")):
        tam.goi("POST", "/api/ky-nang", ten=ten, nhom=nhom, khi_nao="Khi cần", chu="Bước một")
    du_ky_nang(tam)
    p.goto("/#/ky-nang")
    loc = p.get_by_role("group", name="Lọc kỹ năng")
    kho_, ten = loc.get_by_role("button", name=re.compile("^Kho")), p.locator(".kn-dong strong")
    vien(loc, "Kho").click()
    expect(ten).to_have_text(["Đóng thùng"])
    p.reload()
    expect(ten).to_have_text(["Đóng thùng"])
    ten.click()
    expect(p.locator(".kn-dong")).to_have_count(0)
    p.go_back()
    expect(ten).to_have_text(["Đóng thùng"])
    expect(kho_).to_have_attribute("aria-pressed", "true")
    p.get_by_role("searchbox").fill("tinh luong")  # gõ là tìm trong mọi kỹ năng, địa chỉ cũng về Tất cả
    expect(ten).to_have_text(["Tính lương"])
    expect(p).to_have_url(re.compile("#/ky-nang$"))


def test_bam_vien_loc_dung_luc_so_moi_ve_van_an(p):  # noqa: F811
    """Số ở các viên về trong lúc ngón tay còn đang nhấn: cú bấm không được mất."""
    p.evaluate("""async () => { const { khungDs } = await import('/web/js/dom.js'); const o = document.querySelector('.trang');
      window.k = khungDs({ nhan: 'Lọc thử', tim: document.createElement('input'), doi(ma) { window.chon = ma; } }); o.replaceChildren(k.el);
      window.dat = (so) => k.datLoc([{ ma: '', ten: 'Tất cả', so }, { ma: 'a', ten: 'Loại A', so }, { ma: 'b', ten: 'Loại B', so }]); dat(1); }""")
    v = p.get_by_role("button", name=re.compile("^Loại B"))
    v.hover()
    p.mouse.down()
    p.evaluate("dat(2)")
    p.mouse.up()
    expect(v).to_have_attribute("aria-pressed", "true")
    expect(v).to_have_text("Loại B2")
    assert p.evaluate("chon") == "b"


def test_hang_loc_chi_hien_khi_co_ich(p):  # noqa: F811
    p.evaluate("""async () => { const { khungDs } = await import('/web/js/dom.js'); const o = document.querySelector('.trang');
      window.k = khungDs({ nhan: 'Lọc thử', tim: document.createElement('input'), doi() {} }); o.replaceChildren(k.el); }""")
    cot, dat = p.locator(".kd-loc"), lambda a, b: p.evaluate("([a, b]) => k.datLoc([{ ma: '', ten: 'Tất cả', so: a + b }, { ma: 'a', ten: 'Loại A', so: a, nhom: 'Loại' }, { ma: 'b', ten: 'Loại B', so: b }])", [a, b])
    dat(0, 0)
    expect(cot).to_be_hidden()
    dat(0, 3)
    expect(cot.get_by_role("button", name="Loại B")).to_be_visible()
    expect(cot.get_by_role("button", name="Loại A")).to_be_hidden()
    cot.get_by_role("button", name="Loại B").click()
    dat(2, 0)  # dòng đang chọn thì ở lại dù đã về 0, để thấy mình đang đứng đâu
    expect(cot.get_by_role("button", name="Loại B")).to_be_visible()


def test_chia_se_moi_lien_ket_mot_nut_viec_khac_nam_trong_ba_cham(p):  # noqa: F811
    p.request.put("/api/tep/len?duong=Bảng giá gửi khách.csv", data="a,b")
    bo = p.evaluate("localStorage.getItem('zero.bo_nao')") or p.request.get("/api/toi").json()["bo_nao"][0]["ma"]
    p.request.post("/api/chia-se", data={"duong": "Bảng giá gửi khách.csv", "so_ngay": 7, "song": True, "kem_tep": True}, headers={"X-Bo-Nao": str(bo)})
    p.goto("/#/chia-se")
    the = p.locator(".chia-the", has_text="Bảng giá gửi khách")
    expect(the.get_by_role("button")).to_have_count(2)
    expect(the.get_by_role("button", name="Sao chép")).to_be_visible()
    the.get_by_role("button", name=re.compile("^Tuỳ chọn cho")).click()
    expect(p.get_by_role("menuitem", name="Mã QR")).to_be_visible()
    p.get_by_role("menuitem", name="Thu hồi").click()
    expect(the).to_contain_text("Đã tắt")
    the.get_by_role("button", name="Mở lại").click()
    expect(the).not_to_contain_text("Đã tắt")


def test_dien_thoai_bam_lui_lan_dau_chi_dong_ngan_keo(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/wiki")
    p.goto("/#/tep")
    dong, mo = re.compile("^(?!.*mo-ngan)"), p.get_by_role("button", name="Mở danh sách")
    for _ in range(2):
        mo.click()
        p.go_back()
        expect(p.locator("body")).to_have_class(dong)
        expect(p).to_have_url(re.compile("#/tep$"))
    mo.click()
    p.keyboard.press("Escape")  # đóng cách khác thì không để lại bước lùi thừa
    mo.click()
    p.locator(".cac-muc").get_by_role("link", name="Việc", exact=True).click()
    expect(p).to_have_url(re.compile("#/viec$"))
    expect(p.locator("body")).to_have_class(dong)
    p.go_back()
    expect(p).to_have_url(re.compile("#/tep$"))
    p.wait_for_timeout(200)
    p.go_back()
    expect(p).to_have_url(re.compile("#/wiki$"))
    mo.click()
    p.evaluate("location.hash = '#/tri-nho'")
    expect(p.locator("body")).to_have_class(dong)


def test_du_an_dung_hang_dau_chung_va_tim_duoc(p, tam):  # noqa: F811
    for ten in ("Sơn lại quán", "Đổi thực đơn"):
        tam.goi("POST", "/api/du-an", ten=ten)
    p.goto("/#/du-an")
    expect(p.locator(".dau-trang").get_by_role("button", name="Dự án mới")).to_be_visible()
    p.get_by_role("searchbox", name="Tìm dự án").fill("son lai")
    expect(p.locator(".da-the strong")).to_have_text(["Sơn lại quán"])
    p.get_by_role("link", name="Trò chuyện trong Sơn lại quán").click()
    expect(p).to_have_url(re.compile("#/tro-chuyen/da"))


def test_dien_thoai_dau_trang_ky_nang_mot_hang_va_cai_dat_vuot_ngang(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/ky-nang")
    p.get_by_role("button", name="Thêm kỹ năng").click()
    p.get_by_role("menuitem", name="Tự viết").click()
    expect(p.get_by_role("region", name="Viết kỹ năng")).to_be_visible()
    p.goto("/#/cai-dat")
    muc = p.locator(".muc-luc a")
    expect(muc.first).to_be_visible()
    assert len(set(muc.evaluate_all("(ds) => ds.map((a) => Math.round(a.getBoundingClientRect().top))"))) == 1


# ---------- đồ thị của Wiki ----------
# Ghi lại từng khung hình đồ thị vẽ ra: mấy chấm đang hiện, máy quay và chỗ đứng của các chấm
KHUNG_VE = """(() => { const P = WebGL2RenderingContext.prototype, ten = new WeakMap(), u = {}, bo = {}; window.khungVe = [];
  const nghe = (k, f) => { const g = P[k]; P[k] = function (...a) { const r = g.apply(this, a); f.call(this, a, r); return r; }; };
  nghe("getUniformLocation", (a, r) => r && ten.set(r, a[1]));
  for (const k of ["uniform1f", "uniform3f", "uniform4f"]) nghe(k, (a) => { u[ten.get(a[0])] = a.slice(1).join(); });
  nghe("bufferData", function (a) { if (a[2] === this.DYNAMIC_DRAW) bo[a[1].length] = a[1]; });
  nghe("drawArrays", function (a) { if (a[0] === this.POINTS) khungVe.push([Math.min(a[2], Math.floor(u.moc)), a[2], u.may, bo[2 * a[2]].join()]); }); })();"""


def ghi_chu_noi_vong(tam, so=12):
    for i in range(so):
        tam.http.put(f"/api/tep/len?duong=Wiki/Vòng/Mục {i}.md", content=f"Xem [[Mục {(i + 1) % so}]]".encode(), headers={"X-Bo-Nao": str(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])})


def mo_do_thi(p):
    p.add_init_script(KHUNG_VE)
    p.reload()
    p.locator('.muc[data-trang="wiki"]').evaluate("(e) => e.click()")
    p.wait_for_function("khungVe.length > 20")


def test_bam_wiki_la_do_thi_the_dau_roi_toi_moi_ghi_chu(p, tam):  # noqa: F811
    ghi_chu_noi_vong(tam)
    p.locator(".nhom-ten", has_text="Bộ não").click()
    p.locator(".ben").get_by_role("link", name="Wiki", exact=True).click()
    the = p.locator(".the-trang a")
    expect(the).to_have_text(["Đồ thị", "Mọi ghi chú"])
    expect(p.locator(".the-trang [aria-current]")).to_have_text("Đồ thị")
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    the.last.click()
    p.locator(".wiki-ds a", has_text="Mục 3").first.click()
    expect(p.get_by_role("heading", name="Mục 3")).to_be_visible()
    p.get_by_role("link", name="Xem trong đồ thị").click()
    expect(p.locator(".dt-the strong")).to_have_text("Mục 3")
    p.go_back()
    expect(p.get_by_role("heading", name="Mục 3")).to_be_visible()
    p.locator(".dau-trang").get_by_role("link", name="Mọi ghi chú").click()
    expect(p.locator(".wiki-ds")).to_be_visible()


def test_nut_dau_ghi_chu_dua_ve_dung_noi_vua_mo_no(p, tam):  # noqa: F811
    """Mở từ đồ thị thì về đồ thị, từ danh sách đang lọc thì về đúng viên lọc đó, đi tiếp sang ghi chú khác hay tải lại trang vẫn vậy."""
    ghi_chu_noi_vong(tam)
    p.request.put("/api/tep/len?duong=Wiki/Khác/Một mình.md", data="x")
    ve = p.locator(".dau-trang.ve a")
    p.goto("/#/do-thi")
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    p.get_by_label("Tìm ghi chú trong đồ thị").fill("muc 3")
    p.keyboard.press("Enter")
    p.get_by_role("button", name="Mở ghi chú").click()
    expect(p.get_by_role("heading", name="Mục 3")).to_be_visible()
    expect(ve).to_have_text("Đồ thị")
    p.locator(".van-ban .noi-wiki").click()
    expect(p.get_by_role("heading", name="Mục 4")).to_be_visible()
    p.reload()
    expect(ve).to_have_text("Đồ thị")
    ve.click()
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    p.locator(".the-trang a", has_text="Mọi ghi chú").click()
    vien(p.get_by_role("group", name="Lọc ghi chú"), "Khác").click()
    p.locator(".wiki-ds a", has_text="Một mình").click()
    expect(ve).to_have_text("Mọi ghi chú")
    ve.click()
    expect(p.locator(".wiki-ds li")).to_have_count(1)
    expect(p.get_by_role("button", name=re.compile("^Khác"))).to_have_attribute("aria-pressed", "true")


def test_do_thi_mo_ra_la_du_moi_cham_va_dung_yen(p, tam):  # noqa: F811
    ghi_chu_noi_vong(tam)
    for _ in range(2):  # lần đầu phải xếp chỗ, lần sau nhớ chỗ cũ
        mo_do_thi(p)
        khung = p.evaluate("khungVe")
        assert all(hien == tong for hien, tong, *_ in khung), khung[0][:2]
        assert len({(may, cho) for *_, may, cho in khung}) == 1
        cho = khung[0][3]
    p.locator(".the-trang a", has_text="Mọi ghi chú").click()
    p.evaluate("khungVe.length = 0")
    p.locator(".the-trang a", has_text="Đồ thị").click()
    p.wait_for_function("khungVe.length > 5")
    assert {k[3] for k in p.evaluate("khungVe")} == {cho}  # sang trang khác rồi về vẫn đúng hình đó


def test_do_thi_lich_su_chi_hien_khi_bam_tua_duoc_va_co_duong_ve(p, tam):  # noqa: F811
    ghi_chu_noi_vong(tam)
    mo_do_thi(p)
    tua, hien = p.get_by_role("slider", name="Thời điểm"), "khungVe.at(-1)[0]"
    tong = p.evaluate("khungVe.at(-1)[1]")
    expect(tua).to_be_hidden()
    p.get_by_role("button", name="Xem lịch sử").click()
    expect(tua).to_be_visible()
    p.wait_for_function(f"{hien} < {tong} / 2")
    tua.fill("4")
    p.wait_for_function(f"{hien} === 4")
    expect(p.locator(".dt-ngay")).to_contain_text("4 ghi chú")
    p.get_by_role("button", name="Về hình mới nhất").click()
    expect(tua).to_be_hidden()
    p.wait_for_function(f"{hien} === {tong}")


def do_thi_gia(p, nhom: dict[str, int], so: int = 90):  # noqa: F811
    """Máy chủ trả về từng này ghi chú, chia vào các thư mục theo tỉ lệ, nối nhau trong cùng thư mục."""
    ds = [t for t, n in nhom.items() for _ in range(n)]
    cham = [[f"Wiki/{ds[i % len(ds)]}/G{i}.md", f"G{i}", ds[i % len(ds)], 1.7e9 + i * 86400, 10] for i in range(so)]
    p.route("**/api/wiki/do-thi", lambda r: r.fulfill(json={"cham": cham, "soi": [[i, i + len(ds)] for i in range(so - len(ds) - 1)]}, headers={"ETag": str(len(cham)) + str(ds)}))


NHIEU = {t: 1 for t in ("Nguồn", "Khái niệm", "Câu hỏi", "Quy trình", "Nhân vật", "Công thức", "Quy định", "Bán hàng")} | {"": 1}


def test_do_thi_moi_thu_muc_mot_mau_thu_muc_dong_len_khong_doi_mau(p):  # noqa: F811
    mau = lambda: p.locator(".dt-loc button:has(.dt-mau:not(.dt-le))").evaluate_all("(ds) => Object.fromEntries(ds.map((b) => [b.childNodes[1].data, getComputedStyle(b.firstChild).backgroundColor]))")  # noqa: E731
    do_thi_gia(p, NHIEU)
    for tong in ("sang", "toi"):
        p.evaluate(f"localStorage.setItem('zero.tong', '{tong}')")
        p.goto("/#/do-thi")
        p.reload()
        expect(p.locator(".dt-loc > button")).to_have_count(6)  # năm viên và Thêm
        dau = mau()
        assert list(dau)[-1] == "Chưa xếp" and len(dau) == 9 == len(set(dau.values())), dau
        p.unroute("**/api/wiki/do-thi")
        do_thi_gia(p, NHIEU | {"Bán hàng": 4}, 120)
        p.reload()
        expect(p.locator(".dt-loc > button").first).to_contain_text("Bán hàng")
        assert mau() == dau
        p.unroute("**/api/wiki/do-thi")
        do_thi_gia(p, NHIEU)
    p.reload()
    p.get_by_role("button", name="Thêm", exact=True).click()
    don = p.locator(".dt-don")
    expect(don.get_by_role("button")).to_have_count(5)
    v = don.get_by_role("button", name="Bán hàng")
    v.click()
    expect(v).to_have_attribute("aria-pressed", "false")
    kieu = v.evaluate("(b) => { const s = getComputedStyle(b); return [s.opacity, s.textDecorationLine, getComputedStyle(b.firstChild).backgroundColor]; }")
    assert kieu == ["1", "none", "rgba(0, 0, 0, 0)"]  # viên tắt là chấm rỗng, không mờ, không gạch


def test_do_thi_moi_cham_nam_giua_hang_nut_va_vien_loc(p):  # noqa: F811
    do_thi_gia(p, NHIEU)
    p.add_init_script(KHUNG_VE)
    for rong, cao in ((1440, 900), (1280, 800), (390, 844)):
        p.set_viewport_size({"width": rong, "height": cao})
        p.evaluate("localStorage.removeItem('zero.do_thi')")
        p.goto("/#/do-thi")
        p.reload()
        p.wait_for_function("window.khungVe?.length > 5")
        x0, y0, x1, y1, tren, duoi, w = p.evaluate("""() => { const [, , may, cho] = khungVe.at(-1), [mx, my, k] = may.split(',').map(Number), c = cho.split(',').map(Number), o = document.querySelector('.do-thi').getBoundingClientRect();
            const xs = c.filter((_, i) => i % 2 === 0).map((x) => (x - mx) * k + o.width / 2), ys = c.filter((_, i) => i % 2).map((y) => (y - my) * k + o.height / 2 + o.top);
            return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), document.querySelector('.dt-tren').getBoundingClientRect().bottom, document.querySelector('.dt-loc').getBoundingClientRect().top, o.width]; }""")
        assert tren + 8 <= y0 and y1 <= duoi - 8 and 8 <= x0 and x1 <= w - 8, (rong, x0, y0, x1, y1)
        assert max((x1 - x0) / (w - 48), (y1 - y0) / (duoi - tren)) > 0.85 and (y1 - y0) / (duoi - tren) > 0.7, (rong, y1 - y0, duoi - tren)  # và không để trống phần lớn màn


def test_do_thi_doc_duoc_va_di_duoc_bang_phim(p, tam):  # noqa: F811
    ghi_chu_noi_vong(tam)
    p.goto("/#/do-thi")
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    expect(p.get_by_role("region", name="Đồ thị của Wiki")).to_contain_text(re.compile(r"Đồ thị có \d+ ghi chú, \d+ chỗ nối\."))
    o = p.get_by_role("combobox", name="Tìm ghi chú trong đồ thị")
    o.focus()
    tong = p.evaluate("fetch('/api/wiki/do-thi').then((r) => r.json()).then((d) => d.cham.map((x) => x[1]))")
    da = set()
    for _ in tong:  # ô còn trống: mũi tên xuống đi qua từng ghi chú một
        p.keyboard.press("ArrowDown")
        da.add(p.locator("#" + o.get_attribute("aria-activedescendant")).inner_text())
    assert da == set(tong)
    o.fill("muc 3")
    p.keyboard.press("ArrowDown")
    p.keyboard.press("Enter")
    mo, the = p.get_by_role("button", name="Mở ghi chú"), p.get_by_role("group", name="Mục 3", exact=True)
    expect(mo).to_be_focused()
    expect(the.get_by_role("group", name="Nối với").get_by_role("button")).to_contain_text(["Mục 2", "Mục 4"])
    the.get_by_role("button", name="Mục 4").press("Enter")
    expect(p.get_by_role("group", name="Mục 4", exact=True)).to_be_visible()
    expect(mo).to_be_focused()
    p.keyboard.press("Enter")
    expect(p.get_by_role("heading", name="Mục 4")).to_be_visible()


def test_lich_su_moi_buoc_mot_ghi_chu_va_doc_ra_ngay(p):  # noqa: F811
    do_thi_gia(p, NHIEU)
    p.goto("/#/do-thi")
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    p.get_by_role("button", name="Xem lịch sử").click()
    p.get_by_role("button", name="Dừng lại").click()
    tua = p.get_by_role("slider", name="Thời điểm")
    tua.fill("5")
    doc = []
    for phim in ("ArrowRight", "ArrowRight", "PageUp"):
        tua.press(phim)
        doc.append((tua.input_value(), tua.get_attribute("aria-valuetext")))
    assert [int(so) for so, _ in doc] == [6, 7, 12] and all(re.fullmatch(rf"\d+/\d+/2023, {so} trên 90 ghi chú", chu) for so, chu in doc) and len({c for _, c in doc}) == 3, doc
    tua.press("Escape")
    expect(tua).to_be_hidden()
    expect(p.get_by_role("button", name="Xem lịch sử")).to_be_focused()


def test_the_tai_khoan_bao_co_thuc_don_dang_mo_hay_dong(p):  # noqa: F811
    the = p.get_by_role("button", name=re.compile("^Tài khoản Tâm, bộ não "))
    expect(the).to_have_attribute("aria-haspopup", "dialog")
    expect(the).to_have_attribute("aria-expanded", "false")
    the.click()
    expect(the).to_have_attribute("aria-expanded", "true")
    p.keyboard.press("Escape")
    expect(the).to_have_attribute("aria-expanded", "false")


def test_wiki_trong_co_nut_de_bat_dau_may_khong_ve_duoc_thi_ve_danh_sach(p):  # noqa: F811
    p.route("**/api/wiki/do-thi", lambda r: r.fulfill(json={"cham": [], "soi": []}, headers={"ETag": "trong"}))
    p.goto("/#/do-thi")
    expect(p.locator(".do-thi").get_by_role("link", name="Nhờ Zero viết từ một tài liệu")).to_be_visible()
    p.locator(".do-thi").get_by_role("button", name="Tự viết ghi chú").click()
    expect(p.get_by_label("Tên ghi chú")).to_be_focused()
    p.keyboard.press("Escape")
    expect(p.get_by_label("Tên ghi chú")).to_be_hidden()
    p.wait_for_function("!history.state?.nac")  # đóng hộp là lùi một nấc: tải lại lúc còn đang lùi thì Chrome huỷ lần tải
    p.add_init_script("{ const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k, ...a) { return k === 'webgl2' ? null : g.call(this, k, ...a); }; }")
    p.reload()
    expect(p).to_have_url(re.compile("#/wiki$"))
    expect(p.get_by_role("group", name="Lọc ghi chú")).to_be_attached()
    expect(p.locator(".khay-bao")).to_contain_text("chưa vẽ được đồ thị")


CHU_VE = """() => { window.chuVe = []; const goc = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (chu, ...a) { chuVe.push([chu, +this.globalAlpha.toFixed(2), this.font.includes('Source Serif')]); return goc.call(this, chu, ...a); }; }"""


def test_do_thi_ten_thu_muc_giua_cum_ro_khi_thu_nho_nhuong_cho_khi_phong_to(p):  # noqa: F811
    p.set_viewport_size({"width": 1440, "height": 900})
    do_thi_gia(p, {"Nguồn": 5, "Công thức": 4, "Lẻ": 1}, 40)
    p.add_init_script(f"({CHU_VE})()")
    p.goto("/#/do-thi")
    p.reload()
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    xem = lambda: p.evaluate("async () => { await new Promise((r) => setTimeout(r, 900)); chuVe.length = 0; await new Promise((r) => setTimeout(r, 200)); return chuVe; }")  # noqa: E731
    dam = lambda ds: {c: a for c, a, cum in ds if cum}  # noqa: E731
    ghi_chu = lambda ds: {c for c, _, cum in ds if not cum}  # noqa: E731
    vua = xem()
    assert set(dam(vua)) == {"Nguồn", "Công thức"}  # thư mục bốn ghi chú thì chưa thành cụm
    assert all(0.4 <= a <= 0.7 for a in dam(vua).values()) and 0 < len(ghi_chu(vua)) <= 6
    lan = lambda d: p.locator(".dt-chu").dispatch_event("wheel", {"deltaY": d, "clientX": 860, "clientY": 500})  # noqa: E731
    lan(300)
    nho = dam(xem())
    assert all(nho[t] > a + 0.1 for t, a in dam(vua).items())
    lan(-1100)
    to = xem()
    assert not dam(to) and len(ghi_chu(to)) > 0


def test_ghi_chu_ngay_doc_nhu_nguoi_noi_va_the_trinh_duyet_ghi_wiki(p, tam):  # noqa: F811
    hom = datetime.now()
    p.request.put(f"/api/tep/len?duong=Wiki/Nhật ký/{hom:%Y-%m-%d}.md", data="Mở cửa sớm.")
    ten = f"Ghi chú ngày {hom.day}/{hom.month}"
    try:
        p.goto("/#/do-thi")
        expect(p.locator(".do-thi.dt-san")).to_be_visible()
        expect(p).to_have_title(re.compile(r"Wiki · Zero$"))
        p.get_by_role("combobox", name="Tìm ghi chú trong đồ thị").fill("ghi chu ngay")
        expect(p.get_by_role("option", name=ten)).to_be_visible()
        p.goto("/#/wiki")
        expect(p.locator(".wiki-ds").get_by_text(ten, exact=True)).to_be_visible()
    finally:
        tam.http.delete("/api/tep", params={"duong": f"Wiki/Nhật ký/{hom:%Y-%m-%d}.md"})


def test_lich_su_dung_yen_khi_may_bat_giam_chuyen_dong_va_con_thay_o_tuong_phan_cao(p):  # noqa: F811
    p.emulate_media(reduced_motion="reduce", forced_colors="active")
    do_thi_gia(p, NHIEU)
    p.goto("/#/do-thi")
    p.reload()
    expect(p.locator(".do-thi.dt-san")).to_be_visible()
    p.get_by_role("button", name="Xem lịch sử").click()
    tua = p.get_by_role("slider", name="Thời điểm")
    p.wait_for_timeout(700)
    expect(tua).to_have_value("90")  # mở ra là hình mới nhất, không tự chạy từ đầu
    expect(p.get_by_role("button", name="Chạy", exact=True)).to_be_visible()
    tua.fill("40")
    hop = tua.bounding_box()
    anh = p.screenshot(clip={"x": hop["x"], "y": hop["y"] + hop["height"] / 2 - 1, "width": hop["width"], "height": 2})
    mau = p.evaluate("""async (b) => { const i = await createImageBitmap(await (await fetch('data:image/png;base64,' + b)).blob()), c = new OffscreenCanvas(i.width, 1).getContext('2d'); c.drawImage(i, 0, 0); const d = c.getImageData(0, 0, i.width, 1).data, o = (x) => [...d.slice(Math.round(x * i.width) * 4, Math.round(x * i.width) * 4 + 3)].join(); return [o(.1), o(.445), o(.9)]; }""", base64.b64encode(anh).decode())
    assert len(set(mau)) == 3, mau  # phần đã qua, nút kéo, phần còn lại: ba màu khác nhau


@pytest.mark.parametrize("go, trang", [("lich su wiki", "do-thi"), ("moi ghi chu", "wiki")])
def test_ctrl_k_tim_ra_do_thi_va_danh_sach_ghi_chu(p, go, trang):  # noqa: F811
    p.keyboard.press("Control+k")
    p.keyboard.type(go)
    dau = p.locator(".tim-nhanh [role=option]").first
    expect(dau).to_contain_text("Đồ thị" if trang == "do-thi" else "Mọi ghi chú")
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile(f"#/{trang}$"))


def test_o_soan_co_con_tro_thi_vien_du_3_1(p):  # noqa: F811
    p.locator(".soan textarea").focus()
    p.wait_for_timeout(400)
    ty = p.evaluate("""() => { const c = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
        const sang = (...m) => { c.clearRect(0, 0, 1, 1); for (const x of m) { c.fillStyle = x; c.fillRect(0, 0, 1, 1); } const [r, g, b] = [...c.getImageData(0, 0, 1, 1).data].map((x) => (x /= 255) <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
        const s = getComputedStyle(document.querySelector('.soan-the')), nen = s.backgroundColor, a = sang(nen), b = sang(nen, s.borderTopColor); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); }""")
    assert ty >= 3, ty
