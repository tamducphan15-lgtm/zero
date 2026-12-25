"""Các trang bộ não trong trình duyệt thật: viết ghi chú ngay ở Wiki, nối bằng `[[`, tìm tệp, thêm trí nhớ một câu."""
import re

from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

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
    p.get_by_role("button", name="Việc với ghi chú này").click()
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
    loc.get_by_role("button", name="Kho hàng").click()
    expect(p.locator(".wiki-ds strong")).to_have_text([re.compile("Kệ"), re.compile("Kệ")])
    p.get_by_role("searchbox").fill("lich bao tri")
    expect(p.locator(".wiki-ds strong").first).to_have_text("Lịch bảo trì")
    expect(loc.get_by_role("button", name="Tất cả")).to_have_attribute("aria-pressed", "true")
    loc.get_by_role("button", name="Cần xem").click()
    expect(p.get_by_role("region", name="Liên kết tới ghi chú chưa có")).to_contain_text("Kệ thất lạc")
    expect(p.get_by_role("searchbox")).to_have_value("")


def test_tep_loc_theo_loai_chon_tep_thi_hien_viec_lam_duoc_va_thung_rac_lay_lai(p):  # noqa: F811
    for d in ("Lọc/thu.csv", "Lọc/chi.csv", "Lọc/ý.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="a,b")
    p.goto("/#/tep/" + "Lọc")
    loc, dong = p.get_by_role("group", name="Lọc tệp"), p.locator(".tep-dong > li")
    expect(dong).to_have_count(3)
    loc.get_by_role("button", name="Bảng tính").click()  # lọc trong mọi thư mục
    expect(p.get_by_label("Chọn chi.csv")).to_be_visible()
    con = int(loc.get_by_role("button", name="Bảng tính").locator("small").inner_text())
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
    loc.get_by_role("button", name="Bảng tính").click()
    expect(p).to_have_url(re.compile("#/tep\\?loc=bang$"))
    p.get_by_label("Chọn chi.csv").check()
    p.locator(".tep-thanh").get_by_role("button", name="Xoá").click()
    if p.get_by_role("dialog").count():
        p.get_by_role("dialog").get_by_role("button", name="Xoá").click()
    expect(dong).to_have_count(con - 1)
    loc.get_by_role("button", name="Thùng rác").click()
    expect(loc.get_by_role("button", name="Ghi chú")).to_be_visible()  # vào thùng rác các dòng Loại vẫn ở đó
    li = p.locator(".tep-dong > li", has_text="chi.csv")
    li.get_by_role("button", name="Lấy lại").click()
    expect(li).to_have_count(0)
    loc.get_by_role("button", name="Tất cả").click()
    expect(p.locator(".tep-dong > li", has_text="Lọc")).to_have_count(1)


def test_tri_nho_va_ky_nang_xem_rieng_mot_loai_va_thu_da_xoa(p, tam):  # noqa: F811
    for i in range(9):
        tam.goi("POST", "/api/tri-nho", loai="ua_thich", chu=f"Thích kiểu {i}", ten="", goi_khac=[], ma_ud={})
    p.goto("/#/tri-nho")
    the, loc = p.get_by_role("region", name="Ưa thích"), p.get_by_role("group", name="Lọc trí nhớ")
    expect(the.locator("li")).to_have_count(8)
    the.get_by_role("button", name="Xem tất cả").click()
    expect(p.locator(".nho-dong")).to_have_count(int(loc.get_by_role("button", name="Ưa thích").locator("small").inner_text()))
    the.get_by_role("button", name="Xoá").first.click()
    loc.get_by_role("button", name="Đã xoá").click()
    p.get_by_role("region", name="Đã xoá").get_by_role("button", name="Lấy lại").first.click()
    tam.goi("POST", "/api/ky-nang", ten="Gói quà", nhom="Bán hàng", khi_nao="Khi gói quà", chu="Bước một")
    tam.goi("POST", "/api/ky-nang", ten="Chốt sổ", nhom="Kế toán", khi_nao="Khi chốt sổ", chu="Bước một")
    p.goto("/#/ky-nang")
    loc = p.get_by_role("group", name="Lọc kỹ năng")
    loc.get_by_role("button", name="Kế toán").click()
    expect(p.locator(".kn-dong strong")).to_have_text(["Chốt sổ"])
    p.get_by_role("switch", name="Dùng: Chốt sổ").click()
    loc.get_by_role("button", name="Đang tắt").click()
    expect(p.locator(".kn-dong strong")).to_have_text(["Chốt sổ"])
    p.get_by_role("button", name="Cách thêm khác").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Nhập tệp zip", "Nhập thư mục"])


def test_cac_trang_khung_chung_khong_tran_ngang_o_dien_thoai(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    for trang in ("wiki", "tep", "tri-nho", "bai-hoc", "chia-se", "ky-nang", "kho-zero", "code", "ung-dung", "du-an"):
        p.goto("/#/" + trang)
        expect(p.locator(".kd-dau")).to_be_visible()
        assert p.evaluate("[document.documentElement.scrollWidth - innerWidth, document.querySelector('.trang-cuon').scrollWidth - document.querySelector('.trang-cuon').clientWidth]") == [0, 0], trang
        assert p.evaluate("(() => { const r = [...document.querySelectorAll('.kd-dau > *')].map((e) => e.getBoundingClientRect()); return trungHang(r[0], r.at(-1)); function trungHang(a, b) { return Math.abs(a.top + a.height / 2 - b.top - b.height / 2) < 4; } })()"), trang  # nút ngắn đứng cùng hàng với ô tìm


def test_wiki_thu_muc_con_dung_thang_o_cot_loc_ghi_chu_le_la_chua_xep(p):  # noqa: F811
    for d in ("Wiki/Công thức/Kem muối.md", "Wiki/Quy định/Giờ mở cửa.md", "Wiki/Ý lẻ.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="Ghi tạm")
    p.goto("/#/wiki")
    loc = p.get_by_role("group", name="Lọc ghi chú")
    loc.get_by_role("button", name="Công thức").click()
    expect(p.locator(".wiki-ds strong")).to_have_text(["Kem muối"])
    expect(loc.get_by_role("button", name=re.compile("^Wiki"))).to_have_count(0)
    p.reload()
    expect(p.locator(".wiki-ds strong")).to_have_text(["Kem muối"])  # tải lại vẫn đúng thư mục
    loc.get_by_role("button", name="Chưa xếp").click()
    expect(p.locator(".wiki-ds strong", has_text="Ý lẻ")).to_be_visible()
    expect(p.locator(".wiki-ds strong", has_text="Kem muối")).to_have_count(0)


def test_dong_loc_nam_o_dia_chi_tai_lai_va_bam_lui_van_dung_cho(p, tam):  # noqa: F811
    for ten, nhom in (("Đóng thùng", "Kho"), ("Tính lương", "Sổ sách")):
        tam.goi("POST", "/api/ky-nang", ten=ten, nhom=nhom, khi_nao="Khi cần", chu="Bước một")
    p.goto("/#/ky-nang")
    kho_ = p.get_by_role("group", name="Lọc kỹ năng").get_by_role("button", name="Kho")
    ten = p.locator(".kn-dong strong")
    kho_.click()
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


def test_cot_loc_chi_hien_khi_co_ich(p):  # noqa: F811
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
    hang = p.evaluate("['.kd-dong button', '.kd-thu'].map((q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.top, r.left, r.right]; })")
    assert abs(hang[0][0] - hang[1][0]) < 2 and hang[0][2] <= hang[1][1], hang  # nút gập cùng hàng với Tất cả, không đè lên nhau


def test_chia_se_moi_lien_ket_mot_nut_viec_khac_nam_trong_ba_cham(p):  # noqa: F811
    p.request.put("/api/tep/len?duong=Bảng giá gửi khách.csv", data="a,b")
    bo = p.evaluate("localStorage.getItem('zero.bo_nao')") or p.request.get("/api/toi").json()["bo_nao"][0]["ma"]
    p.request.post("/api/chia-se", data={"duong": "Bảng giá gửi khách.csv", "so_ngay": 7, "song": True, "kem_tep": True}, headers={"X-Bo-Nao": str(bo)})
    p.goto("/#/chia-se")
    the = p.locator(".chia-the", has_text="Bảng giá gửi khách")
    expect(the.get_by_role("button")).to_have_count(2)
    expect(the.get_by_role("button", name="Sao chép")).to_be_visible()
    the.get_by_role("button", name=re.compile("^Việc với")).click()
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
    expect(p.locator(".kd-dau").get_by_role("button", name="Dự án mới")).to_be_visible()
    p.get_by_role("searchbox", name="Tìm dự án").fill("son lai")
    expect(p.locator(".da-the strong")).to_have_text(["Sơn lại quán"])
    p.get_by_role("link", name="Trò chuyện trong Sơn lại quán").click()
    expect(p).to_have_url(re.compile("#/tro-chuyen/da"))


def test_dien_thoai_dau_trang_ky_nang_mot_hang_va_cai_dat_vuot_ngang(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/ky-nang")
    expect(p.get_by_role("button", name="Nhờ viết")).to_be_visible()
    p.get_by_role("button", name="Cách thêm khác").click()
    p.get_by_role("menuitem", name="Tự viết").click()
    expect(p.get_by_role("region", name="Viết kỹ năng")).to_be_visible()
    p.goto("/#/cai-dat")
    muc = p.locator(".muc-luc a")
    expect(muc.first).to_be_visible()
    assert len(set(muc.evaluate_all("(ds) => ds.map((a) => Math.round(a.getBoundingClientRect().top))"))) == 1
