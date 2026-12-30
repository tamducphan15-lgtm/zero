"""Các trang bộ não trong trình duyệt thật: viết ghi chú ngay ở Wiki, nối bằng `[[`, tìm tệp, thêm trí nhớ một câu."""
import re

from playwright.sync_api import expect
from test_trang import p, trinh_duyet, vien  # noqa: F401



def test_tim_tep_gop_ten_va_noi_dung_tai_lai_van_con_va_tep_vua_len_noi_len(p, tmp_path):  # noqa: F811
    for ten, chu in (("Trà đào.md", "Trà đào cam sả"), ("Ghi.txt", "nhớ mua trà đào")):
        (tmp_path / ten).write_text(chu, "utf-8")
    p.goto("/#/tep")
    p.locator("input[type=file]").first.set_input_files([tmp_path / "Trà đào.md", tmp_path / "Ghi.txt"])
    expect(p.get_by_role("region", name="Chưa xếp")).to_contain_text("Ghi.txt")
    p.get_by_role("searchbox").fill("tra dao")
    expect(p.get_by_text("Trong nội dung", exact=True)).to_be_visible()
    p.reload()
    dong = p.locator(".tep-dong > li:visible")
    expect(p.get_by_text("Trong nội dung", exact=True)).to_be_visible()
    expect(dong).to_have_count(2)
    expect(dong.first.locator("mark").first).to_have_text("Trà")
    p.get_by_role("searchbox").fill("khongcogi")
    expect(p.get_by_text('Không tệp nào có "khongcogi" trong tên hay nội dung.')).to_be_visible()


def test_tep_loc_theo_loai_chon_tep_thi_hien_viec_lam_duoc_va_thung_rac_lay_lai(p):  # noqa: F811
    for d in ("Lọc/thu.csv", "Lọc/chi.csv", "Lọc/ý.md"):
        p.request.put(f"/api/tep/len?duong={d}", data="a,b")
    p.goto("/#/tep/" + "Lọc")
    loc, dong = p.get_by_role("group", name="Lọc tệp"), p.locator(".tep-ds .tep-dong > li")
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
    expect(p.locator("main a").filter(has_text=re.compile("^Lọc")).first).to_be_visible()  # thư mục người dùng tự tạo ở ngoài cùng là một mảng việc


def du_ky_nang(tam):
    """Từ 12 kỹ năng thì trang mới có hàng viên lọc."""
    for i in range(12 - len(tam.goi("GET", "/api/ky-nang")["ky_nang"])):
        tam.goi("POST", "/api/ky-nang", ten=f"Thêm cho đủ {i}", nhom="Khác", khi_nao="Khi cần", chu="Bước một")


def test_cac_trang_khung_chung_khong_tran_ngang_o_dien_thoai(p):  # noqa: F811
    p.set_viewport_size({"width": 390, "height": 844})
    for trang in ("tep", "chia-se", "code", "ung-dung"):
        p.goto("/#/" + trang)
        expect(p.locator(".kd-dau")).to_be_visible()
        assert p.evaluate("[document.documentElement.scrollWidth - innerWidth, document.querySelector('.trang-cuon').scrollWidth - document.querySelector('.trang-cuon').clientWidth]") == [0, 0], trang
        assert p.evaluate("(() => { const r = [...document.querySelectorAll('.kd-dau > *')].map((e) => e.getBoundingClientRect()); return trungHang(r[0], r.at(-1)); function trungHang(a, b) { return Math.abs(a.top + a.height / 2 - b.top - b.height / 2) < 4; } })()"), trang  # nút ngắn đứng cùng hàng với ô tìm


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
    p.goto("/#/chia-se")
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
    expect(p).to_have_url(re.compile("#/chia-se$"))
    mo.click()
    p.evaluate("location.hash = '#/bai-hoc'")
    expect(p.locator("body")).to_have_class(dong)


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
    p.evaluate("location.hash = '#/do-thi'")
    p.wait_for_function("khungVe.length > 20")


def do_thi_gia(p, nhom: dict[str, int], so: int = 90):  # noqa: F811
    """Máy chủ trả về từng này ghi chú, chia vào các thư mục theo tỉ lệ, nối nhau trong cùng thư mục."""
    ds = [t for t, n in nhom.items() for _ in range(n)]
    cham = [[f"Wiki/{ds[i % len(ds)]}/G{i}.md", f"G{i}", ds[i % len(ds)], 1.7e9 + i * 86400, 10] for i in range(so)]
    p.route("**/api/wiki/do-thi", lambda r: r.fulfill(json={"cham": cham, "soi": [[i, i + len(ds)] for i in range(so - len(ds) - 1)]}, headers={"ETag": str(len(cham)) + str(ds)}))


NHIEU = {t: 1 for t in ("Nguồn", "Khái niệm", "Câu hỏi", "Quy trình", "Nhân vật", "Công thức", "Quy định", "Bán hàng")} | {"": 1}


def test_the_tai_khoan_bao_co_thuc_don_dang_mo_hay_dong(p):  # noqa: F811
    the = p.get_by_role("button", name=re.compile("^Tài khoản Tâm, bộ não "))
    expect(the).to_have_attribute("aria-haspopup", "dialog")
    expect(the).to_have_attribute("aria-expanded", "false")
    the.click()
    expect(the).to_have_attribute("aria-expanded", "true")
    p.keyboard.press("Escape")
    expect(the).to_have_attribute("aria-expanded", "false")


CHU_VE = """() => { window.chuVe = []; const goc = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (chu, ...a) { chuVe.push([chu, +this.globalAlpha.toFixed(2), this.font.includes('Source Serif')]); return goc.call(this, chu, ...a); }; }"""


def test_o_soan_co_con_tro_thi_vien_du_3_1(p):  # noqa: F811
    p.locator(".soan textarea").focus()
    p.wait_for_timeout(400)
    ty = p.evaluate("""() => { const c = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
        const sang = (...m) => { c.clearRect(0, 0, 1, 1); for (const x of m) { c.fillStyle = x; c.fillRect(0, 0, 1, 1); } const [r, g, b] = [...c.getImageData(0, 0, 1, 1).data].map((x) => (x /= 255) <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
        const s = getComputedStyle(document.querySelector('.soan-the')), nen = s.backgroundColor, a = sang(nen), b = sang(nen, s.borderTopColor); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); }""")
    assert ty >= 3, ty
