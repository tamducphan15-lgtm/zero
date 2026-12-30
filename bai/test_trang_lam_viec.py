"""Các trang nhóm Làm việc trong trình duyệt thật: hàng lọc và ô tìm chạy đúng, nút chính mở đúng ô, trang trống chỉ có một câu và một nút."""
import re

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet, vien  # noqa: F401

from zero import kho


def loc(p, ten: str, dong: str):  # noqa: F811
    return vien(p.get_by_role("group", name=ten), dong)


@pytest.fixture(scope="module", autouse=True)
def bay_viec_xong(tam):
    """Bảy việc đã xong và một việc mỗi sáng."""
    nao, cac = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], []
    for i in range(7):
        ma = tam.goi("POST", "/api/viec", ten=f"Việc xong {i}", loi_giao="noi Rồi", kieu="lam", lich={"kieu": "mot_lan", "luc": "2035-01-01T08:00"})["ma"]
        kho.sua(nao, "viec", ma, bat=0)
        kho.them(nao, "lan_chay", ma="lx" + ma, viec=ma, hen_luc="2026-01-01T08:00:00", luc=f"2026-01-01T08:0{i}:00", trang_thai="xong", da_dem=1)
        cac.append(ma)
    ngay = tam.goi("POST", "/api/viec", ten="Báo doanh thu", loi_giao="noi Rồi", kieu="lam", lich={"kieu": "ngay", "gio": "07:00"})["ma"]
    yield cac
    for ma in (*cac, ngay):
        tam.goi("DELETE", f"/api/viec/{ma}")


def test_viec_loc_theo_cot_tim_va_xem_tat_ca(p, tam, bay_viec_xong):  # noqa: F811
    p.goto("/#/viec")
    xong, het = p.locator(".bv-phan", has=p.get_by_role("heading", name="Đã xong")), p.get_by_role("button", name=re.compile("^Xem tất cả"))
    expect(xong.locator("details.bv-dong")).to_have_count(5)
    het.click()
    expect(xong.locator("details.bv-dong")).to_have_count(7)
    expect(p.get_by_role("heading", name="Sắp tới")).to_be_hidden()
    loc(p, "Lọc việc", "Sắp tới").click()
    expect(p.locator(".bv-dong:visible")).to_have_text([re.compile("Báo doanh thu")])
    expect(loc(p, "Lọc việc", "Đang chạy")).to_be_hidden()  # không có việc nào đang chạy thì không có dòng số 0
    p.get_by_role("searchbox", name="Tìm việc").fill("xong 3")  # gõ là tìm trong mọi việc
    expect(p.locator(".bv-dong:visible")).to_have_text([re.compile("Việc xong 3")])
    expect(loc(p, "Lọc việc", "Tất cả")).to_have_attribute("aria-pressed", "true")
    cu = tam.goi("GET", "/api/bang-viec")["xong"][-1]["viec"]
    p.goto("/#/viec/" + cu)  # mở thẳng một việc nằm sau nút Xem tất cả
    expect(p.locator(f'details[data-viec="{cu}"]')).to_have_attribute("open", "")


def test_viec_giao_ngay_va_dat_gio_deu_mo_tu_hang_dau(p, tam):  # noqa: F811
    p.goto("/#/viec")
    o, giao = p.get_by_role("textbox", name="Giao việc gì?"), p.get_by_role("button", name="Giao việc", exact=True)
    expect(o).to_be_hidden()
    giao.click()
    expect(o).to_be_focused()
    o.fill("noi Báo giá hộp")
    p.get_by_role("button", name="Đặt theo giờ").click()  # đổi ý thành đặt giờ thì chữ đã gõ còn nguyên
    expect(o).to_have_value("noi Báo giá hộp")
    expect(p.get_by_role("button", name="Đặt lịch")).to_be_visible()
    expect(p.get_by_role("button", name="Giao Zero làm ngay")).to_be_hidden()
    p.keyboard.press("Escape")
    expect(o).to_be_hidden()
    giao.click()
    expect(o).to_have_value("noi Báo giá hộp")
    p.get_by_role("button", name="Giao Zero làm ngay").click()
    expect(p.get_by_text("Đã giao. Xong thì báo ở chuông.")).to_be_visible()
    expect(o).to_be_hidden()
    v = next(v for v in tam.goi("GET", "/api/viec") if v["loi_giao"] == "noi Báo giá hộp")
    expect(p.locator(f'[data-viec="{v["ma"]}"]')).to_be_visible(timeout=10000)
    tam.goi("DELETE", f"/api/viec/{v['ma']}")


def test_giao_viec_co_gio_thi_thanh_dat_lich_dien_san_mot_lan_bam_la_xong(p, tam):  # noqa: F811
    p.goto("/#/viec")
    giao, o = p.get_by_role("button", name="Giao việc", exact=True), p.get_by_role("textbox", name="Giao việc gì?")
    dat, khi, gio = p.get_by_role("button", name="Đặt lịch"), p.get_by_label("Khi nào chạy"), p.get_by_label("Giờ", exact=True)
    giao.click()
    o.fill("Viết một câu thơ ngắn")
    p.wait_for_timeout(500)
    expect(p.get_by_role("button", name="Giao Zero làm ngay")).to_be_visible()
    expect(p.get_by_role("button", name="Làm ngay một lần")).to_be_hidden()
    o.fill("7 giờ tối mỗi ngày viết một câu thơ ngắn")
    p.locator("form [type=submit]:visible").click()  # bấm ngay, nút chưa kịp đổi chữ, cũng không chạy nhầm
    expect(khi).to_have_value("ngay")
    expect(gio).to_have_value("19:00")
    dat.click()
    expect(p.get_by_text(re.compile("Đã đặt .*19:00"))).to_be_visible()
    v = next(v for v in tam.goi("GET", "/api/viec") if v["loi_giao"].startswith("7 giờ tối"))
    assert (v["lich"], v["gan_nhat"]) == ({"kieu": "ngay", "gio": "19:00"}, None)
    tam.goi("DELETE", f"/api/viec/{v['ma']}")
    p.get_by_role("button", name="Đặt theo giờ").click()  # bấm tay cũng điền sẵn theo câu đang gõ
    o.fill("mỗi sáng thứ Hai 8 giờ soát kho")
    p.get_by_role("button", name="Đặt theo giờ").click()
    p.get_by_role("button", name="Đặt theo giờ").click()
    expect(khi).to_have_value("tuan")
    expect(gio).to_have_value("08:00")
    p.keyboard.press("Escape")
    giao.click()
    o.fill("15 phút nữa nhắc tôi gọi lại cho kho")
    dat.click()
    expect(p.get_by_label("Tới giờ thì")).to_have_value("nhac")
    expect(o).to_have_value("Gọi lại cho kho")
    p.keyboard.press("Escape")
    giao.click()
    o.fill("noi Thơ đây, 7 giờ sáng mỗi ngày")
    p.get_by_role("button", name="Làm ngay một lần").click()
    expect(p.get_by_text("Đã giao. Xong thì báo ở chuông.")).to_be_visible()
    v = next(v for v in tam.goi("GET", "/api/viec") if v["loi_giao"].startswith("noi Thơ"))
    assert v["lich"]["kieu"] == "lam_ngay"
    tam.goi("DELETE", f"/api/viec/{v['ma']}")


def test_hen_nhieu_thu_thi_doc_lai_du_va_cau_con_ngo_thi_lam_ngay(p, tam):  # noqa: F811
    p.goto("/#/viec")
    p.get_by_role("button", name="Giao việc", exact=True).click()
    o = p.get_by_role("textbox", name="Giao việc gì?")
    o.fill("Viết lời chào cho tiệm mở cửa từ 7 giờ sáng đến 9 giờ tối")
    expect(p.get_by_text("Muốn hẹn giờ thì bấm Đặt theo giờ.")).to_be_visible()
    expect(p.get_by_role("button", name="Giao Zero làm ngay")).to_be_visible()
    expect(p.get_by_role("button", name="Làm ngay một lần")).to_be_hidden()
    o.fill("thứ 2, 4, 6 lúc 6h30 nhắc tôi đi bơi")
    expect(p.get_by_text("Câu này hẹn giờ: Mỗi tuần thứ Hai, thứ Tư, thứ Sáu lúc 06:30.")).to_be_visible()
    p.get_by_role("button", name="Đặt lịch").click()
    expect(p.get_by_label("Khi nào chạy")).to_have_value("tuan")
    p.get_by_role("button", name="Đặt lịch").click()
    expect(p.locator(".bao-noi")).to_contain_text("Mỗi tuần thứ Hai, thứ Tư, thứ Sáu lúc 06:30. Lần tới:")
    v = next(v for v in tam.goi("GET", "/api/viec") if v["loi_giao"] == "Đi bơi")
    assert v["lich"] == {"kieu": "tuan", "thu": [0, 2, 4], "gio": "06:30"}
    tam.goi("DELETE", f"/api/viec/{v['ma']}")


def test_cong_tac_viec_nen_dung_duoc_o_may_tinh_va_dien_thoai(p):  # noqa: F811
    p.goto("/#/viec")
    for rong in (1280, 390):
        p.set_viewport_size({"width": rong, "height": 844})
        nac = p.get_by_role("radiogroup", name="Zero tự làm việc nền")
        for ten in ("Chỉ xem", "Tự làm"):
            expect(nac.get_by_role("radio", name=ten)).to_be_enabled()  # dữ liệu chưa về thì nấc còn khoá
            nac.get_by_text(ten, exact=True).click()
            expect(nac.get_by_role("radio", name=ten)).to_be_checked()
    assert p.evaluate("document.documentElement.scrollWidth") <= 390


def test_bam_hai_nac_lien_nhau_thi_nac_bam_sau_thang(p, tam):  # noqa: F811
    """Câu trả lời của máy chủ cho nấc trước về đúng lúc đang nhấn nấc sau: cú bấm sau không mất, công tắc không nhảy ngược."""
    p.add_init_script("""const cu = window.fetch; window.ve = 0; window.fetch = async (u, o) => { const r = await cu(u, o); if ((!o?.method || o.method === 'GET') && new URL(u, location).pathname === '/api/bang-viec') { await new Promise((x) => setTimeout(x, 600)); setTimeout(() => { window.ve++; }, 50); } return r; };""")
    p.goto("/#/viec")
    p.reload()
    nac = p.get_by_role("radiogroup", name="Zero tự làm việc nền")
    expect(nac.get_by_role("radio", name="Tự làm")).to_be_enabled()
    nac.get_by_text("Chỉ xem", exact=True).click()
    nac.get_by_text("Tự làm", exact=True).hover()
    p.mouse.down()
    ve = p.evaluate("ve")
    p.wait_for_function("(n) => ve > n", arg=ve)
    p.mouse.up()
    expect(nac.get_by_role("radio", name="Tự làm")).to_be_checked()
    ve = p.evaluate("ve")
    p.wait_for_function("(n) => ve > n", arg=ve)
    expect(nac.get_by_role("radio", name="Tự làm")).to_be_checked()
    assert tam.goi("GET", "/api/bang-viec")["che_do"] == "chay"


def test_cua_toi_them_loc_va_tim(p, tam):  # noqa: F811
    for m in (m for k in ("viec", "hen", "thoi_quen") for m in tam.goi("GET", "/api/cua-toi")[k]):
        tam.goi("DELETE", "/api/cua-toi/" + m["ma"])
    p.goto("/#/cua-toi")
    p.get_by_role("button", name="Gọi ngân hàng lúc 4 giờ chiều").click()  # câu mẫu mở ô thêm, điền sẵn
    ten = p.get_by_role("textbox", name="Tên")
    expect(ten).to_have_value("Gọi ngân hàng")
    p.get_by_label("Giờ", exact=True).fill("")
    for loai, chu in (("Việc cần làm", "Mua bột mì"), ("Thói quen", "Đi bộ")):
        p.locator(".vt-o-them").get_by_text(loai, exact=True).click()
        ten.fill(chu)
        ten.press("Enter")
        expect(ten).to_have_value("")  # ô còn mở để thêm tiếp
        expect(p.locator(".vt-ten", has_text=chu)).to_be_visible()
    ten.press("Escape")
    expect(ten).to_be_hidden()
    loc(p, "Lọc Của tôi", "Thói quen").click()
    expect(p.locator(".vt-ten:visible")).to_have_text(["Đi bộ"])
    loc(p, "Lọc Của tôi", "Không hạn").click()
    expect(p.locator(".vt-ten:visible")).to_have_text(["Mua bột mì"])
    expect(loc(p, "Lọc Của tôi", "Lịch hẹn")).to_be_hidden()  # chưa có hẹn nào thì không có dòng số 0
    loc(p, "Lọc Của tôi", "Thói quen").click()
    p.get_by_role("button", name="Thêm mới").click()
    expect(p.locator(".vt-o-them").get_by_role("radio", name="Thói quen")).to_be_checked()  # đang lọc loại nào thì ô thêm mở đúng loại đó
    p.locator(".vt-o-them").get_by_text("Việc cần làm", exact=True).click()
    ten.fill("Gọi thợ")
    ten.press("Enter")
    expect(p.locator(".vt-ten", has_text="Gọi thợ")).to_be_visible()  # thêm thứ khác loại đang lọc thì vẫn thấy nó
    p.get_by_role("searchbox", name="Tìm trong Của tôi").fill("di bo")
    expect(p.locator(".vt-ten:visible")).to_have_text(["Đi bộ"])
    for m in (m for k in ("viec", "thoi_quen") for m in tam.goi("GET", "/api/cua-toi")[k]):
        tam.goi("DELETE", "/api/cua-toi/" + m["ma"])


def test_chuyen_gia_mot_hang_the_loc_theo_nhan_va_xem_ai_dang_lam_gi(p, tam):  # noqa: F811
    p.goto("/#/chuyen-gia")
    expect(p.locator(".trong")).to_contain_text("Chưa có chuyên gia nào.")
    ma = [tam.goi("POST", "/api/chuyen-gia", ten=t, mo_ta=f"Lo {t}", vai="Làm kỹ.", nhan=n)["ma"] for t, n in (("Kế toán", ["sổ sách"]), ("Thu mua", ["sổ sách"]), ("Viết bài", ["chữ"]))]
    p.reload()
    expect(p.locator(".trang nav")).to_have_count(1)
    expect(p.locator(".cg-the:not(.san)")).to_have_count(3)
    expect(loc(p, "Lọc chuyên gia", "chữ")).to_have_count(0)  # nhãn chỉ một người mang thì lọc ra cũng chính người đó
    loc(p, "Lọc chuyên gia", "sổ sách").click()
    expect(p.locator(".cg-the strong")).to_have_text(["Kế toán", "Thu mua"])
    loc(p, "Lọc chuyên gia", "Ai đang làm gì").click()
    expect(p).to_have_url(re.compile("#/chuyen-gia/nhip$"))
    p.reload()  # địa chỉ cũ của bảng này còn mở đúng
    expect(loc(p, "Lọc chuyên gia", "Ai đang làm gì")).to_have_attribute("aria-pressed", "true")
    expect(p.get_by_text("30 ngày qua chưa ai làm việc gì.")).to_be_visible()
    p.get_by_role("searchbox", name="Tìm chuyên gia").fill("viet")
    expect(p.locator(".cg-the strong")).to_have_text(["Viết bài"])
    p.get_by_role("button", name="Việc khác").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Nhập từ tệp"])
    p.keyboard.press("Escape")
    for m in ma:
        tam.goi("DELETE", f"/api/chuyen-gia/{m}")
    p.reload()
    loc(p, "Lọc chuyên gia", "Thùng rác").click()
    expect(p.get_by_role("button", name="Lấy lại")).to_have_count(3)


def test_team_nut_giai_thich_nam_o_hang_dau_va_cau_mau_dien_san(p, tam):  # noqa: F811
    p.goto("/#/team")
    expect(p.locator(".trong")).to_contain_text("Team cần ít nhất một chuyên gia.")
    expect(p.get_by_role("button", name="Lập team")).to_be_disabled()
    expect(p.locator(".dau-trang .nut-i")).to_be_visible()  # nút (i) của mọi trang đứng cạnh tên trang
    p.goto("/#/khach/don")
    expect(p.locator(".dau-trang .nut-i")).to_have_count(1)
    expect(p.locator(".trang-cot .nut-i")).to_have_count(0)
    p.goto("/#/team")
    ma = tam.goi("POST", "/api/chuyen-gia", ten="Tính giá", mo_ta="Tính giá", vai="Làm kỹ.", nhan=[])["ma"]
    p.reload()
    p.get_by_role("button", name=re.compile("^Ra mắt sản phẩm")).click()
    expect(p.get_by_label("Tên team")).to_have_value("Ra mắt sản phẩm")
    p.goto("/#/team")
    p.get_by_role("button", name="Lập team").click()
    expect(p.get_by_label("Tên team")).to_have_value("")
    tam.goi("DELETE", f"/api/chuyen-gia/{ma}")


def test_quy_trinh_ba_cach_lap_va_o_tim(p, tam):  # noqa: F811
    ma = [tam.goi("POST", "/api/quy-trinh", ten=t, mo_ta="", buoc=[{"loai": "lam", "ten": "Một", "giao": "noi a", "can_co": [], "chuyen_gia": "", "cung": False}])["ma"] for t in ("Ra bài", "Nhập kho")]
    p.goto("/#/quy-trinh")
    p.get_by_role("button", name="Lập quy trình").click()
    expect(p.get_by_label("Quy trình gồm những bước nào?")).to_be_focused()
    p.get_by_role("button", name="Tự xếp từng bước").click()
    expect(p.get_by_label("Quy trình gồm những bước nào?")).to_be_hidden()
    expect(p.get_by_label("Tên quy trình")).to_be_focused()
    p.get_by_role("button", name="Thôi").click()
    p.get_by_role("button", name="Việc khác").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Lập từ cách làm đã lưu", "Nhập từ tệp"])
    p.get_by_role("menuitem").first.click()
    expect(p.get_by_text("Chưa có cách làm nào được lưu.")).to_be_visible()
    p.get_by_role("searchbox", name="Tìm quy trình").fill("kho")
    expect(p.locator("article:visible h2")).to_have_text([re.compile("^Nhập kho, 1 bước, chưa chạy$")])
    dong = p.locator("article:visible")
    expect(dong.get_by_role("button")).to_have_count(3)  # một dòng: mở ra, Chạy, ba chấm
    expect(dong.get_by_label("Lần này làm về gì?")).to_be_hidden()
    dong.get_by_role("button", name=re.compile("^Nhập kho")).click()
    expect(dong.locator(".ds-buoc")).to_contain_text("Một")
    expect(dong.get_by_label("Lần này làm về gì?")).to_be_visible()
    dong.get_by_role("button", name="Tuỳ chọn cho quy trình Nhập kho").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Sửa", "Xuất ra tệp", "Xoá"])
    p.get_by_role("menuitem", name="Sửa").click()
    expect(dong.get_by_label("Tên quy trình")).to_be_focused()
    p.get_by_role("button", name="Thôi").click()
    p.get_by_role("searchbox", name="Tìm quy trình").fill("khong co")
    expect(p.locator(".trong:visible")).to_have_text("Không có quy trình nào khớp.")
    for m in ma:
        tam.goi("DELETE", f"/api/quy-trinh/{m}")


def test_su_kien_cau_mau_mo_dung_loai_va_loc_theo_bat_tat(p, tam):  # noqa: F811
    p.goto("/#/su-kien")
    p.get_by_role("button", name="Báo khi một trang web đổi giá").click()
    expect(p.get_by_label("Địa chỉ trang")).to_be_focused()
    p.keyboard.press("Escape")
    p.get_by_role("button", name="Thêm nơi báo tin").click()
    p.get_by_role("radiogroup", name="loai").get_by_text("Dịch vụ khác gọi vào").click()
    p.get_by_label("Tên", exact=True).fill("Đơn mới")
    p.get_by_text("Chỉ báo cho tôi").click()
    p.get_by_role("button", name="Tạo địa chỉ").click()
    expect(p.get_by_text("Chép địa chỉ này ngay.")).to_be_visible()  # vừa tạo thì về Tất cả để thấy địa chỉ, dù đang lọc
    the = p.locator("article", has_text="Đơn mới")
    expect(the.locator(".ud-dau").get_by_role("button")).to_have_count(2)  # Sửa và ba chấm, cạnh công tắc
    the.get_by_role("button", name="Tuỳ chọn cho Đơn mới").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Gửi thử", "Đổi mã", "Xoá"])
    p.get_by_role("menuitem", name="Gửi thử").click()
    expect(the.get_by_label("Mẫu dữ liệu")).to_be_focused()
    the.get_by_role("button", name="Thôi").click()
    p.get_by_role("switch", name="Bật: Đơn mới").click()
    expect(loc(p, "Lọc nơi báo tin", "Đang bật")).to_be_hidden()  # không còn cái nào bật thì không có dòng số 0
    loc(p, "Lọc nơi báo tin", "Đang tắt").click()
    expect(p.locator("article h2")).to_have_text(["Đơn mới"])
    for n in tam.goi("GET", "/api/su-kien"):
        tam.goi("DELETE", f"/api/su-kien/{n['ma']}")


def test_khach_chua_noi_kenh_thi_hop_thu_chi_mot_dong_mot_nut(p):  # noqa: F811
    p.goto("/#/khach")
    expect(p.locator(".trong:visible")).to_contain_text("Chưa nối kênh nào")
    expect(p.locator(".trong:visible :is(a, button)")).to_have_text(["Tạo chatbot"])
    expect(p.locator(".kh")).to_be_hidden()


def test_khach_moi_the_co_nut_giai_thich_rieng_va_trang_trong_mot_nut(p):  # noqa: F811
    for the, chu, trong in (("don", "Bot lên bản nháp", "Khách chốt món trong tin nhắn là đơn tự hiện ở đây"), ("bot", "Bot soạn sẵn câu trả lời theo bảng giá", "Chưa có bot nào."), ("kenh", "Nối nơi khách hay nhắn", ""), ("so-lieu", "Khách nhắn nhiều hay ít", "")):
        p.goto("/#/khach/" + the)
        i = p.get_by_role("button", name="Trang này để làm gì")
        i.click()
        expect(p.locator(".o-i")).to_contain_text(chu)
        p.keyboard.press("Escape")
        expect(p.locator(".o-i")).to_be_hidden()
        if trong:
            expect(p.locator(".trong")).to_contain_text(trong)
            expect(p.locator(".trong :is(a, button)")).to_have_count(1)
            expect(p.locator(".trang .nut-xac-nhan")).to_have_count(1)
        if the == "kenh":  # chưa nối gì thì thấy ngay nối được những nơi nào
            expect(p.locator(".nk-the")).to_have_count(9)


def test_ctrl_k_tim_ra_tung_the_cua_khach_va_hop_thu_thang_mep_voi_hang_the(p, tam):  # noqa: F811
    for go, dia_chi in (("Kênh", "khach/kenh"), ("Hộp thư", "khach/"), ("Đơn và lịch", "khach/don"), ("Số liệu", "khach/so-lieu")):
        p.goto("/#/viec")
        p.keyboard.press("Control+k")
        p.keyboard.type(go)
        dong = p.locator(".tn-ds [aria-selected=true]")
        expect(dong).to_have_text(re.compile(f"^{go}Khách$"))
        p.keyboard.press("Enter")
        expect(p).to_have_url(re.compile(f"#/{dia_chi}$"))
        expect(p.locator(".kh-tab [aria-current]")).to_have_text(go)
    p.set_viewport_size({"width": 1920, "height": 1080})
    trai = "document.querySelector('.kh-tab').getBoundingClientRect().left"
    p.wait_for_function("document.querySelector('.ben').getBoundingClientRect().width === (document.body.classList.contains('thu-ben') ? 52 : 288)")  # thanh bên trượt xong
    cu = p.evaluate(trai)
    k = tam.goi("POST", "/api/khach/kenh", loai="web", o={"ten_mien": "tiembanh.vn", "loi_chao": "Dạ em chào"})
    p.goto("/#/khach")
    expect(p.locator(".kh")).to_be_visible()
    lech = p.evaluate("(() => { const a = document.querySelector('.kh').getBoundingClientRect(), b = document.querySelector('.kh-the').getBoundingClientRect(); return [a.left - b.left, a.right - b.right, a.width]; })()")
    assert abs(lech[0]) < 1 and abs(lech[1]) < 1 and lech[2] > 1300
    assert abs(p.evaluate(trai) - cu) < 1
    tam.goi("DELETE", "/api/khach/kenh/" + k["ma"])


def test_go_a_cong_ten_nguoi_vua_them_co_goi_y_ngay_ten_la_thi_enter_khong_gui(p, tam):  # noqa: F811
    p.goto("/#/tro-chuyen")
    o = p.locator(".soan textarea")
    o.press_sequentially("@Cô")
    expect(p.locator(".cg-goi:visible")).to_contain_text("Chưa có ai tên Cô.")
    o.press("Enter")
    expect(o).to_have_value("@Cô")  # gõ dở một cái tên thì Enter chưa phải là gửi
    o.fill("")
    p.goto("/#/chuyen-gia/moi")
    p.get_by_label("Tên", exact=True).fill("Cô Thương")
    p.get_by_label("Cách làm việc").fill("Trả lời ấm áp.")
    p.get_by_role("button", name="Tạo", exact=True).click()
    expect(p.locator(".cg-dau")).to_contain_text("Cô Thương")
    p.goto("/#/tro-chuyen")
    o.press_sequentially("@Thươ")  # chữ nào trong tên cũng ra
    expect(p.locator(".cg-goi:visible li")).to_have_count(1)
    o.press("Enter")
    expect(o).to_have_value("@Cô Thương ")
    o.fill("")
    for c in tam.goi("GET", "/api/chuyen-gia")["ds"]:
        tam.goi("DELETE", f"/api/chuyen-gia/{c['ma']}")


def test_cua_toi_tich_xong_thi_dong_do_dung_yen_mot_nhip_roi_dong_duoi_moi_troi_len(p, tam):  # noqa: F811
    for ten in ("Gọi thợ điện", "Mua hoa tươi"):
        tam.goi("POST", "/api/cua-toi", loai="viec", ten=ten)
    p.goto("/#/cua-toi")
    tren, duoi = (p.locator(".vt-cot").first.locator("li[data-ma]:visible").nth(i) for i in (0, 1))
    y, ma = duoi.bounding_box()["y"], duoi.get_attribute("data-ma")
    duoi = p.locator(f'.vt-cot li[data-ma="{ma}"]')
    tren.locator("input").first.click()
    expect(tren).to_have_class(re.compile("vt-xong"))
    assert abs(duoi.bounding_box()["y"] - y) < 2  # chưa nhảy vào chỗ vừa bấm
    p.wait_for_function("([m, y]) => document.querySelector(`.vt-cot li[data-ma=\"${m}\"]`).getBoundingClientRect().top < y - 20", arg=[ma, y])


def test_mot_y_dung_lau_thi_dem_giay_y_moi_thi_thoi(p):  # noqa: F811
    p.evaluate("async () => { const { taoDongNghi } = await import('/web/js/dong-nghi.js'); window.dn = taoDongNghi(); document.body.append(dn.el); dn.them('Xếp thử bốn người vào mười bốn ca'); }")
    dong = p.locator("body > .dong-nghi .y-nghi")
    expect(dong).to_have_text("Xếp thử bốn người vào mười bốn ca")
    expect(dong).to_have_text(re.compile(r"mười bốn ca · \d+\sgiây$"), timeout=9000)
    p.evaluate("dn.them('Đếm lại từng người')")
    expect(dong).to_have_text("Đếm lại từng người")
