"""Trang thật trong trình duyệt ẩn: thanh bên có mọi thứ của khung, địa chỉ cũ còn mở được, tìm nhanh. Cả tệp dùng một trình duyệt."""
import ctypes
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import httpx
import psutil
import pytest
from playwright.sync_api import expect, sync_playwright

from zero import kho


def nhan_manh() -> list[int]:
    """Các nhân nhanh của máy. Máy không chia nhân nhanh, nhân tiết kiệm thì là mọi nhân."""
    hoi, co = ctypes.windll.kernel32.GetSystemCpuSetInformation, ctypes.c_ulong()
    hoi(None, 0, ctypes.byref(co), None, 0)
    ds = (ctypes.c_ubyte * co.value)()
    hoi(ds, co, ctypes.byref(co), None, 0)
    nhan = [(ds[i + 18], ds[i + 14]) for i in range(0, co.value, 32)]  # SYSTEM_CPU_SET_INFORMATION, 32 byte một nhân: hạng nhanh, số thứ tự
    return [so for hang, so in nhan if hang == max(nhan)[0]]


@pytest.fixture(scope="module")
def trinh_duyet():
    """Windows chỉ cho luồng nền của Chrome chạy ở nhân tiết kiệm. Cả bộ bài chạy thì phần quét virus chiếm hết mấy nhân đó, nên Chrome đứng hàng chục giây lúc đăng nhập và lúc đóng dù máy còn nhân rảnh. Trình duyệt thừa hưởng nhân từ chương trình mở nó."""
    with sync_playwright() as pw:
        for c in psutil.Process().children():
            if c.name() == "node.exe":
                c.cpu_affinity(nhan_manh())
        b = pw.chromium.launch(channel="chrome")
        yield b
        b.close()


@pytest.fixture
def p(trinh_duyet, dia_chi):
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 720}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    trang, loi = x.new_page(), []
    trang.on("console", lambda m: m.type == "error" and loi.append(m.text))
    trang.on("pageerror", lambda e: loi.append(str(e)))
    with trang.expect_response("**/api/bang-viec/dem"), trang.expect_response("**/api/bao*"):  # số ở thanh bên và chuông về lần đầu rồi mới vào bài: bài tự đặt số hay tạo chuyện mới thì không bị lần đầu đó đè lên
        trang.goto("/")
    trang.wait_for_selector(".soan textarea")
    yield trang
    assert loi == []
    x.close()


def vien(loc, ten: str):
    """Một viên lọc. Nằm trong thực đơn Thêm thì mở thực đơn ra trước. Không có thì trả về chỗ trống để bài tự kêu."""
    for _ in range(20):  # số đếm về đủ thì hàng viên mới thôi đổi chỗ; bài nào cố giữ số lại thì hai giây sau đi tiếp
        if loc.evaluate("(l) => [...l.querySelectorAll('small')].every((s) => s.textContent !== '\\u2007')"):
            break
        loc.page.wait_for_timeout(100)
    v, them = loc.get_by_role("button", name=re.compile(rf"^{ten}[\s\u2007]*\d*$")), loc.get_by_role("button", name="Thêm", exact=True)
    for _ in range(50):
        if v.count():
            break
        if loc.locator("button", has_text=ten).count() and them.count():
            them.click()
            break
        loc.page.wait_for_timeout(100)
    return v


def test_thanh_ben_chi_co_viec_hang_ngay_phan_con_lai_o_cai_dat(p):
    """Xếp theo bước người dùng đang ở. Thêm tính năng không làm thanh bên dài ra: trang không khai chỗ thì vào Nâng cao."""
    hien = lambda: [m.strip() for m in p.locator(".cac-muc > .muc:visible").all_inner_texts()]  # noqa: E731
    assert hien() == ["Việc", "Tài liệu"], "chưa nối kênh nào thì chưa có mục Khách"
    p.locator(".nut-nguoi").click()
    p.locator(".menu-nguoi").get_by_role("link", name="Cài đặt", exact=True).click()
    expect(p.locator(".cd-phan h2")).to_have_text(["Zero được làm gì", "Zero nhớ gì", "Của tôi", "Nâng cao"])
    co = p.evaluate("Object.fromEntries([...document.querySelectorAll('.cd-phan')].map((x) => [x.querySelector('h2').textContent, [...x.querySelectorAll('.cd-dong')].map((a) => a.hash.slice(2))]))")
    assert co["Zero được làm gì"] == ["ung-dung"] and {"chuyen-gia", "ky-nang", "model", "may-nay", "code"} <= set(co["Nâng cao"])
    p.get_by_role("link", name="Ứng dụng").first.click()
    expect(p.locator(".dau-trang h1")).to_have_text("Ứng dụng")
    p.locator(".dau-trang").get_by_role("link", name="Cài đặt").click()
    expect(p.locator(".dau-trang h1")).to_have_text("Cài đặt")


def test_trang_hay_tim_thi_tu_len_thanh_ben_go_ra_thi_thoi(p):
    chuyen_gia = p.locator(".cac-muc").get_by_role("link", name="Chuyên gia", exact=True)
    for i in range(2):
        expect(chuyen_gia).to_be_hidden()
        p.goto("/#/tro-chuyen")
        p.keyboard.press("Control+k")
        p.keyboard.type("chuyen gia")
        p.locator(".tim-nhanh").get_by_role("option", name="Chuyên gia", exact=True).click()
        expect(p.locator(".dau-trang h1")).to_have_text("Chuyên gia")
    expect(chuyen_gia).to_be_visible()
    p.reload()
    expect(chuyen_gia).to_be_visible()
    p.goto("/#/cai-dat-chung")
    p.locator(".cd-ds li", has_text="Chuyên gia").hover()
    p.get_by_role("button", name="Bỏ khỏi thanh bên: Chuyên gia").click()
    expect(chuyen_gia).to_be_hidden()


def test_co_viec_moi_o_trang_nam_trong_cai_dat_thi_van_thay_tu_ngoai(p):
    p.evaluate("document.querySelector('.muc[data-trang=\"tri-nho\"]').dataset.moi = '2'")
    expect(p.locator('.muc[data-trang="cai-dat-chung"]')).to_have_attribute("data-moi", "2")
    expect(p.locator(".nut-nguoi")).to_have_class(re.compile("co-moi"))


def test_dia_chi_cu_van_mo_dung_trang(p):
    for cu, ten, the in (("kho-zero", "Kỹ năng", "Kho Zero"),
                         ("bai-hoc", "Trí nhớ", "Bài học"),
                         ("bo-nao", "Tài khoản", "Các bộ não"),
                         ("cai-dat/model", "Model, chi phí", "Chọn model"),
                         ("su-kien", "Việc", "Sự kiện"),
                         ("van-phong", "Chuyên gia", "Văn phòng"),
                         ("chi-phi", "Model, chi phí", "Chi phí"),
                         ("chat-luong", "Model, chi phí", "Chất lượng"),
                         ("model/giong-noi", "Giao diện và báo tin", "Giọng nói"),
                         ("cai-dat/giong-noi", "Giao diện và báo tin", "Giọng nói"),
                         ("cai-dat/cap-nhat-zero", "Giao diện và báo tin", "Cập nhật"),
                         ("sao-luu", "Giao diện và báo tin", "Sao lưu"),
                         ("tu-xa", "Giao diện và báo tin", "Dùng từ xa"),
                         ("cai-dat/dang-nhap-va-thiet-bi", "Tài khoản", "Người dùng")):
        p.goto("/#/" + cu)
        expect(p.locator(".the-trang [aria-current]")).to_have_text(the)
        expect(p.locator(".dau-trang h1")).to_have_text(ten)


def test_cuoc_gan_day_co_o_moi_trang_va_xem_tat_ca_tim_duoc_ca_cuoc_da_cat(p, tam):
    ht, ma = tam.gui("noi Doanh thu hôm nay 4.200.000 đ.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Doanh thu tuần này")
    cat, ma = tam.gui("noi Xong.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{cat}", ten="Bảng lương cũ")
    tam.goi("PATCH", f"/api/cuoc/{cat}", cat=True)
    p.goto("/#/viec")
    p.reload()
    ben = p.locator(".cot-ht")
    ben.get_by_role("link", name="Doanh thu tuần này").click()
    expect(p).to_have_url(re.compile(f"#/tro-chuyen/{ht}$"))
    expect(ben.locator(".dang-chon")).to_have_text("Doanh thu tuần này")
    ben.get_by_role("link", name="Xem tất cả").click()
    expect(p.locator(".dau-trang h1")).to_have_text("Trò chuyện")
    trang = p.locator(".trang-cot")
    expect(trang.get_by_role("link", name="Doanh thu tuần này")).to_be_visible()
    expect(trang.get_by_role("link", name="Bảng lương cũ")).to_have_count(0)
    trang.get_by_role("button", name="Đã cất").click()
    expect(trang.get_by_role("link", name="Bảng lương cũ")).to_be_visible()
    trang.get_by_role("button", name="Tất cả").click()
    trang.get_by_role("searchbox").fill("4.200.000")  # tìm cả trong lời nhắn
    expect(trang.get_by_role("link", name="Doanh thu tuần này")).to_be_visible()
    trang.get_by_role("button", name="Tuỳ chọn cho Doanh thu tuần này").click()
    p.get_by_role("menuitem", name="Ghim lên đầu").click()
    expect(ben.locator("h3")).to_have_text(["Gần đây"])  # thanh bên không có nhóm riêng cho cuộc ghim
    expect(ben.locator(".ht-dong").first).to_contain_text("Doanh thu tuần này")  # đổi ở trang thì thanh bên đổi theo: cuộc ghim lên đầu, có hình ghim
    expect(ben.locator(".ht-dong").first.locator(".ht-ghim")).to_be_visible()
    tam.goi("PATCH", f"/api/cuoc/{ht}", ghim=False)


def test_dia_chi_tro_mo_tro_chuyen(p):
    p.goto("/#/")
    expect(p.locator(".soan textarea")).to_be_visible()


MEP = """(q) => { const e = document.querySelector(q), r = e.getBoundingClientRect(), s = getComputedStyle(e); return [r.left + parseFloat(s.paddingLeft), r.right - parseFloat(s.paddingRight)].map(Math.round); }"""


@pytest.mark.parametrize("rong", [1280, 1920])
def test_moi_trang_chung_hai_mep_voi_hang_the(p, rong):
    p.set_viewport_size({"width": rong, "height": 900})
    mep = {}
    for trang in ("viec", "cua-toi", "khach/don", "chuyen-gia", "wiki", "tep", "tri-nho", "ung-dung", "cai-dat"):
        p.goto("/#/" + trang)
        expect(p.locator(".trang-cot > *").first).to_be_visible()
        p.wait_for_function("(w) => document.querySelector('.ben').getBoundingClientRect().width === w", arg=52 if trang == "khach/don" and rong < 1440 else 288)  # vào, ra trang Khách thì thanh bên trượt
        mep[trang] = tuple(p.evaluate(MEP, ".trang-cot"))
        if p.locator(".the-trang > nav").count():
            assert tuple(p.evaluate(MEP, ".the-trang > nav")) == mep[trang], trang
    assert len({mep[t] for t in ("viec", "cua-toi", "chuyen-gia", "tri-nho", "ung-dung", "cai-dat")}) == 1 and mep["wiki"] == mep["tep"], mep  # Khách, Tài liệu được rộng hơn
    if rong == 1920:  # cột nằm giữa vùng bên phải thanh bên
        giua = p.evaluate("(() => { const r = document.querySelector('.than').getBoundingClientRect(); return (r.left + r.right) / 2; })()")
        assert all(abs((trai + phai) / 2 - giua) <= 1 for trai, phai in mep.values()), mep


def dan(p, chu: str) -> None:
    p.evaluate("""(chu) => { const d = new DataTransfer(); d.setData("text/plain", chu);
        document.querySelector(".soan textarea").dispatchEvent(new ClipboardEvent("paste", { clipboardData: d, bubbles: true, cancelable: true })); }""", chu)


def test_cuoc_500_tin_mo_nhanh_vi_chi_ve_khuc_cuoi_va_nhay_toi_dung_tin(p, tam):
    bo, nguoi = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    with kho.mo(bo) as con:
        con.execute("INSERT INTO hoi_thoai(ma, nguoi, ten, luc) VALUES('dai500', ?, 'Dài', ?)", (nguoi, kho.bay_gio()))
        con.executemany("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc, tra_loi_cho) VALUES(?, 'dai500', ?, ?, 'xong', ?, ?)",
                        [(f"d{i}", "zero" if i % 2 else "nguoi", f"Tin số {i}", kho.bay_gio(), f"d{i - 1}" if i % 2 else None) for i in range(500)])
    p.goto("/#/tro-chuyen/dai500")
    expect(p.get_by_text("Tin số 499")).to_be_visible()
    assert p.locator(".cuon .tin").count() < 100
    p.goto("/#/tro-chuyen/dai500/d11")
    expect(p.get_by_text("Tin số 11", exact=True)).to_be_in_viewport()
    p.get_by_role("button", name="Mục lục, 250 câu").click()
    p.locator(".bang-muc button").last.click()
    expect(p.locator(".cuon").get_by_text("Tin số 498")).to_be_in_viewport()


def test_dan_dai_thanh_the_trich_doan_ghim_va_goi_y(p):
    o = p.locator(".soan textarea")
    dan(p, "\n".join(f"dòng {i}" for i in range(40)))
    expect(p.locator(".dan-the")).to_contain_text("Đoạn dán")
    assert o.input_value() == ""
    o.fill("Đếm giúp")
    o.press("Enter")
    expect(p.locator(".doan-dan")).to_be_visible()
    expect(o).to_have_attribute("placeholder", "Xuất ra Excel giúp tôi")
    o.press("Tab")
    expect(o).to_have_value("Xuất ra Excel giúp tôi")
    p.get_by_role("button", name="Việc khác với câu này").click()
    p.get_by_role("menuitem", name="Ghim câu trả lời này").click()
    expect(p.locator(".ghim-dong")).to_be_visible()
    p.evaluate("getSelection().selectAllChildren(document.querySelector('.zero .van-ban'))")
    p.get_by_role("button", name="Hỏi về đoạn này").click()
    expect(p.locator(".soan-trich")).to_be_visible()
    o.press("Enter")
    expect(p.locator(".tin-trich")).to_be_visible()


def test_go_gach_cheo_hien_lenh_goal_thieu_tieu_chi_thi_hoi(p):
    o = p.locator(".soan textarea")
    o.fill("/")
    expect(p.locator(".bang-lenh li").first).to_contain_text("/ke-hoach")
    o.fill("/goa")  # tên cũ vẫn dùng được
    o.press("Enter")
    expect(o).to_have_value("/muc-tieu ")
    o.press_sequentially("noi Có chữ mèo.")
    o.press("Enter")
    p.get_by_label("Đạt khi").fill("có chữ mèo")
    p.get_by_role("button", name="Bắt đầu").click()
    expect(p.locator(".dich")).to_contain_text("Đã tới đích", timeout=20_000)  # hai tiến trình nối nhau (làm, rồi người kiểm riêng chấm): 5 giây mặc định không đủ khi cả bộ cùng chạy
    o.fill("/giup")
    o.press("Enter")
    expect(p.get_by_role("dialog")).to_contain_text("Nén cuộc dài")


def test_bieu_do_bang_xep_duoc_bieu_mau_gui_lai_va_trang_html(p):
    do = {"loai": "cot", "tieu_de": "Doanh thu", "don_vi": "đ", "nhan": ["T1", "T2", "T3"], "chuoi": [{"ten": "A", "so": [1200000, 900000, 2100000]}, {"ten": "B", "so": [1, None, 3]}]}
    mau = {"tieu_de": "Thông tin quán", "o": [{"ten": "Địa chỉ", "can": True}, {"ten": "Ngày mở", "kieu": "ngay"}, {"ten": "Loại", "kieu": "chon", "chon": ["Cà phê", "Trà"]}], "nut": "Gửi thông tin"}
    chu = "\n\n".join(["| Quán | Thu |\n|---|---:|\n| B | 900.000đ |\n| A | 1.200.000đ |\n| C | 50.000đ |", f"```bieu-do\n{json.dumps(do)}\n```", f"```bieu-mau\n{json.dumps(mau)}\n```", "```html\n<h1>Xin chào</h1>\n```"])
    o = p.locator(".soan textarea")
    o.fill("khoi " + json.dumps(chu))
    o.press("Enter")
    expect(p.locator(".bd-khung svg path")).to_have_count(5)
    dong = p.locator(".zero .van-ban > .khung-bang tbody tr td:first-child")
    p.get_by_role("button", name="Thu", exact=True).click()
    expect(dong).to_have_text(["C", "B", "A"])
    p.get_by_role("button", name="Mở xem").click()
    expect(p.frame_locator(".ngan-xem iframe").get_by_role("heading")).to_have_text("Xin chào")
    p.locator(".canh-dau").get_by_role("button", name="Đóng").click()
    p.get_by_label("Địa chỉ").fill("12 Lý Thường Kiệt")
    p.get_by_label("Loại").select_option("Trà")
    p.get_by_role("button", name="Gửi thông tin").click()
    expect(p.locator(".tin.nguoi").last).to_contain_text("- Địa chỉ: 12 Lý Thường Kiệt")


def test_sua_mot_doan_cua_bai_thi_doan_vua_doi_co_nen_ma_chep_ra_van_sach(p):
    p.context.grant_permissions(["clipboard-read", "clipboard-write"])
    dau, hai, cuoi = "Kem của Muối Mây chỉ có đúng 1 gram muối.", "Tết này, Muối Mây trở lại.", "Ly vừa 39.000 đ, mở 6 giờ 30 tới 22 giờ."
    o, doi = p.locator(".soan textarea"), p.locator(".vua-doi")
    for chu in (f"**Bài đăng**\n\n{dau}\n\n{hai}\n\n{cuoi}", f"```text\n{dau}\n\nMuối Mây về lại từ mùng ba.\n\n{cuoi}\n```\n\nĐã đổi đoạn 2.", f"```text\n{dau}\n\nMuối Mây về lại từ mùng ba.\n\nLy vừa 42.000 đ.\n```\n\nĐã đổi đoạn 3."):
        o.fill("khoi " + json.dumps(chu))
        o.press("Enter")
        expect(p.locator(".tin.zero").last.locator(".nut-chep")).to_be_visible()
    for _ in range(2):  # lúc vừa viết xong, rồi lúc mở lại cuộc
        expect(doi).to_have_text(["Muối Mây về lại từ mùng ba.", "Ly vừa 42.000 đ."])  # mỗi bài so với bài ngay trước nó
        assert doi.last.evaluate("(e) => getComputedStyle(e).backgroundColor") not in ("rgba(0, 0, 0, 0)", "transparent")
        p.locator(".khoi-ma.van").last.get_by_role("button", name="Sao chép").click()
        assert p.evaluate("navigator.clipboard.readText()").replace("\r", "") == f"{dau}\n\nMuối Mây về lại từ mùng ba.\n\nLy vừa 42.000 đ."
        p.reload()


def test_lap_du_an_roi_tro_chuyen_trong_do(p):
    p.goto("/#/du-an/moi")
    expect(p.get_by_label("Tên dự án")).to_be_focused()
    expect(p.locator(".ht-du-an > .nhom-ten")).to_have_class(re.compile("co-trang"))
    expect(p.locator(".the-trang")).to_have_count(0)  # không thành một thẻ lạ ở đầu Trò chuyện
    p.keyboard.type("Mở quán hai")
    p.get_by_label("Hướng dẫn riêng").fill("Tính bằng triệu.")
    p.get_by_role("button", name="Tạo dự án").click()
    p.get_by_role("link", name="Trò chuyện trong dự án").click()
    o = p.locator(".soan textarea")
    o.fill("câu trong dự án")
    o.press("Enter")
    expect(p.locator(".zero .van-ban")).to_contain_text("Đã nhận")
    expect(p.locator(".dau-cuoc")).to_contain_text("Mở quán hai")
    expect(p.locator(".ht-cua")).to_contain_text("Mở quán hai")
    expect(p.locator(".ht-ds")).to_contain_text("câu trong dự án", ignore_case=True)
    p.get_by_role("link", name="Về Zero").click()
    expect(p.locator(".ht-du-an")).to_contain_text("Mở quán hai")


def test_gui_ngay_luc_du_an_con_dang_mo_thi_cuoc_van_nam_trong_du_an(p, tam):
    d = tam.goi("POST", "/api/du-an", ten="Gửi sớm")["ma"]
    p.route(f"**/api/du-an/{d}", lambda r: (p.wait_for_timeout(600), r.continue_()))
    p.goto(f"/#/tro-chuyen/da.{d}")
    o = p.locator(".soan textarea")
    o.fill("câu gửi sớm")
    o.press("Enter")
    expect(p.locator(".zero .van-ban")).to_contain_text("Đã nhận")
    expect(p.locator(".dau-cuoc")).to_contain_text("Gửi sớm")


def test_ctrl_k_go_khong_dau_la_toi_trang(p):
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill("bai hoc")
    expect(p.locator(".tn-ds [aria-selected=true]")).to_contain_text("Bài học")
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile("#/bai-hoc$"))


def test_go_ngay_sau_ctrl_k_thi_chu_vao_o_tim_ke_ca_luc_dang_doi_trang(p):
    ctrl_k = "document.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyK', key: 'k', ctrlKey: true, bubbles: true, cancelable: true }));"
    o = p.get_by_role("combobox", name="Tìm nhanh")
    p.goto("/#/viec")
    p.evaluate("() => { location.hash = '#/tro-chuyen'; %s }" % ctrl_k)  # bấm Trò chuyện rồi Ctrl K ngay, trang chưa kịp đổi
    p.keyboard.type("cỡ chữ")
    expect(o).to_have_value("cỡ chữ")
    p.keyboard.press("Escape")
    p.evaluate("() => { %s document.querySelector('.tim-nhanh').close(); %s }" % (ctrl_k, ctrl_k))  # vừa đóng đã mở lại
    p.keyboard.type("wiki")
    expect(o).to_have_value("wiki")
    p.keyboard.press("Control+k")  # bấm lại, hay giữ phím lâu: vẫn ở ô tìm, gõ là thay chữ cũ
    p.keyboard.type("tep")
    expect(o).to_have_value("tep")
    p.keyboard.press("Escape")
    expect(p.locator("dialog")).to_have_count(0)
    expect(p.locator(".soan textarea")).to_have_value("")


@pytest.mark.parametrize("go, trang", [("quy trình", "quy-trinh"), ("văn phòng", "van-phong"), ("việc", "viec"), ("wiki", "wiki"), ("tep", "tep")])
def test_ctrl_k_sang_trang_thi_con_tro_vao_trang_moi(p, go, trang):
    p.goto("/#/tep")
    p.keyboard.press("Control+k")
    p.keyboard.type(go)
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile(f"#/{trang}$"))
    p.wait_for_function("document.querySelector('#trang .trang-cuon')?.contains(document.activeElement)")
    assert p.evaluate("document.activeElement.type") != "radio"


def test_o_dien_sai_thi_bao_tieng_viet_ngay_duoi_o_va_go_la_het(p):
    p.goto("/#/nguoi/mat-khau")
    f = p.locator("form", has=p.get_by_label("Mật khẩu hiện tại"))
    f.get_by_label("Mật khẩu mới").press_sequentially("ab")
    f.get_by_role("button", name="Đổi mật khẩu").click()
    expect(f.locator(".loi-o")).to_have_text(["Ô này chưa điền.", "Cần ít nhất 4 ký tự, đang có 2."])
    expect(f.get_by_text("Ít nhất 4 ký tự.")).to_be_hidden()  # lời lỗi đã nói đúng ý đó
    expect(f.get_by_label("Mật khẩu hiện tại")).to_be_focused()
    f.get_by_label("Mật khẩu hiện tại").fill("x")
    expect(f.locator(".loi-o")).to_have_count(1)


GIAO = """(chon) => { const b = document.querySelector(".khay-bao").getBoundingClientRect();
  return [...document.querySelectorAll(chon)].filter((e) => { const r = e.getBoundingClientRect(); return r.height && r.left < b.right && r.right > b.left && r.top < b.bottom && r.bottom > b.top; }).length; }"""


@pytest.mark.parametrize("rong, cao", [(1280, 720), (390, 844)])
def test_loi_bao_noi_khong_che_cau_hoi_cau_tra_loi_o_soan_bang_lenh_hang_the(p, tam, rong, cao):
    ma = tam.gui("noi Xong rồi.")
    tam.nghe(ma[1])
    dai = tam.gui("noi " + "Một câu trả lời dài. " * 200)
    tam.nghe(dai[1])
    p.set_viewport_size({"width": rong, "height": cao})
    for ht in (ma[0], dai[0]):
        p.goto("/#/tro-chuyen/" + ht)
        expect(p.locator(".tin.zero").last.get_by_role("button", name="Sao chép")).to_be_visible()
        p.locator(".soan textarea").fill("/")
        p.evaluate("import('/web/js/dom.js').then((d) => { d.bao('Chưa có chuyên gia nào để hỏi ý.', { nutThem: ['Thêm', () => {}] }); d.baoLoi({ loi: 'Không gửi được.' }); })")
        expect(p.locator(".bao-noi")).to_have_count(2)
        p.wait_for_timeout(250)
        assert p.evaluate(GIAO, ".tin.zero:last-of-type button, .soan, .bang-lenh, .bong-nguoi, .nut-nguoi") == 0
        p.locator(".soan textarea").fill("")
    p.goto("/#/cai-dat")
    p.wait_for_timeout(250)
    assert p.locator(".bao-noi").count() and p.evaluate(GIAO, ".the-trang, .dau, .nut-nguoi") == 0


def test_loi_bao_noi_loi_thi_o_lai_cau_thuong_tu_tat(p):
    p.evaluate("import('/web/js/dom.js').then((d) => { d.bao('Đã lưu.', { lau: 300 }); d.baoLoi({ loi: 'Không gửi được.' }); d.baoLoi({ loi: 'Không gửi được.' }); })")
    expect(p.locator(".bao-noi")).to_have_text(["Không gửi được."])  # câu thường tự tắt, câu lỗi báo hai lần chỉ hiện một
    p.goto("/#/viec")
    expect(p.locator(".bao-noi")).to_be_visible()


def test_may_tinh_loi_bao_nam_giua_day_phan_trang_mot_dong(p):
    p.set_viewport_size({"width": 1440, "height": 800})
    for trang in ("tro-chuyen", "cua-toi", "wiki", "khach/don"):
        p.goto("/#/" + trang)
        p.wait_for_timeout(300)
        p.evaluate("import('/web/js/dom.js').then((d) => d.bao('Xong: Gọi ngân hàng.', { hoanTac: () => {} }))")
        expect(p.locator(".bao-noi")).to_be_visible()
        p.wait_for_timeout(250)
        lech, day, cao = p.evaluate("(() => { const r = document.querySelector('.khay-bao').getBoundingClientRect(), t = document.querySelector('.than').getBoundingClientRect(); return [Math.abs(r.left + r.right - t.left - t.right) / 2, innerHeight - r.bottom, r.height]; })()")
        assert lech <= 1 and day == 24 and cao <= 52, (trang, lech, day, cao)
        assert p.evaluate(GIAO, ".soan-the, .ben .muc") == 0, trang


def test_nhieu_loi_bao_chi_loi_moi_hien_du_loi_co_hoan_tac_khong_bi_day_mat(p):
    p.evaluate("""import('/web/js/dom.js').then((d) => { d.bao('Đã xoá ghi chú.', { hoanTac: () => { window.lay = true; } }); d.bao('Đã lưu một.'); d.bao('Đã lưu hai.'); d.bao('Đã lưu ba.'); })""")
    expect(p.locator(".bao-noi")).to_have_count(3)
    mot = p.evaluate("document.querySelector('.khay-bao').offsetHeight")
    p.locator(".khay-bao").hover()
    p.wait_for_function("(h) => document.querySelector('.khay-bao').offsetHeight > h * 2", arg=mot)
    p.locator(".bao-noi").get_by_role("button", name="Hoàn tác").click()
    p.wait_for_function("window.lay")


@pytest.mark.parametrize("rong, cao", [(390, 844), (360, 800)])
def test_dien_thoai_loi_bao_o_trang_khac_nam_o_day_khong_che_hang_the_va_hang_vua_bam(p, rong, cao):
    p.set_viewport_size({"width": rong, "height": cao})
    bao = "import('/web/js/dom.js').then((d) => d.bao('Xong: Gọi ngân hàng.', { hoanTac: () => {} }))"
    for trang in ("cua-toi", "viec", "wiki", "khach/don"):
        p.goto("/#/" + trang)
        p.wait_for_timeout(300)
        p.evaluate(bao)
        expect(p.locator(".bao-noi")).to_be_visible()
        p.wait_for_timeout(250)
        assert p.evaluate(GIAO, ".dau, .the-trang, .kh-tab") == 0, trang
        assert p.evaluate("(() => { const r = document.querySelector('.khay-bao').getBoundingClientRect(); return innerHeight - r.bottom; })()") == 24, trang
    p.goto("/#/cai-dat")  # trang dài, bấm một hàng sát đáy
    p.get_by_role("button", name="Đóng thông báo").click()
    y = cao - 45
    p.mouse.click(rong / 2, y)
    p.keyboard.press("Escape")  # lỡ trúng một ô chọn thì đóng nó
    p.evaluate(bao)
    p.wait_for_timeout(250)
    assert p.evaluate("document.querySelector('.khay-bao').getBoundingClientRect().bottom") <= y


# Mọi điểm trong phần quả trứng thấy được (phần khuất sau thanh bên thì không tính): thứ nằm ngay dưới nó có phải nút, ô nhập hay chữ không
DE = """() => { const lv = document.querySelector(".lv"), r = lv.querySelector(".lv-nut").getBoundingClientRect(), mep = document.querySelector(".than").getBoundingClientRect().left, ra = [];
  for (let x = Math.max(r.left, mep) + 3; x < Math.min(r.right, innerWidth); x += 5) for (let y = r.top + 3; y < r.bottom; y += 5) {
    const e = document.elementsFromPoint(x, y).find((e) => !lv.contains(e)); if (!e) continue;
    const chu = [...e.childNodes].some((n) => { if (n.nodeType !== 3 || !n.data.trim()) return false; const g = document.createRange(); g.selectNodeContents(n); return [...g.getClientRects()].some((c) => x >= c.left && x <= c.right && y >= c.top && y <= c.bottom); });
    if (chu || e.closest("button, a, input, select, textarea, summary, label")) ra.push(e.outerHTML.slice(0, 90)); }
  return [...new Set(ra)]; }"""


@pytest.fixture(scope="module")
def cuoc_khach(tam, dia_chi) -> str:
    """Một khách nhắn qua khung chat website: Hộp thư hiện đủ ba cột."""
    k = tam.goi("POST", "/api/khach/kenh", loai="web", o={"ten_mien": "tiembanh.vn", "loi_chao": "Dạ em chào anh chị"})
    with httpx.Client(base_url=f"{dia_chi}/s/khung/{k['ngoai']}") as web:
        web.headers["X-Phien"] = web.post("/vao").json()["phien"]
        web.post("/tin", json={"chu": "Cho mình hai hộp bông lan", "ma_tin": "a1b2c3"}).raise_for_status()
    return next(c["ma"] for c in tam.goi("GET", "/api/khach/cuoc")["ds"] if c["kenh"] == k["ma"])


def linh_vat_dung_mai(p) -> None:
    """Linh vật chỉ ló ra vài giây khi có việc vừa xong. Lần hỏi nào cũng có một việc vừa xong thì nó đứng mãi cho bài đo."""
    p.add_init_script("addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '.trong.moi { display: none !important; }'; document.head.append(s); })")  # trang trống có quả trứng riêng thì nó không ra, mà sổ của bài kiểm thì trống gần hết
    lan = iter(range(10**6))
    p.route("**/api/linh-vat", lambda x: x.fulfill(json={"trang_thai": "ranh", "buoc": "", "dang": 1, "can": 0, "vua": {"ma": f"x{next(lan)}", "trang_thai": "xong"}, "dau": ""}))


@pytest.mark.parametrize("rong, cao", [(1280, 720), (1100, 720), (390, 844)])
def test_linh_vat_khong_de_len_nut_hay_chu_ca_luc_mo_menu(p, tam, cuoc_khach, rong, cao):
    p.set_viewport_size({"width": rong, "height": cao})
    linh_vat_dung_mai(p)
    p.reload()
    p.goto("/#/viec")
    p.wait_for_selector(".lv-nut")
    for ben, tu in (("phai", 1), ("phai", 0), ("trai", 0.5)) if rong == 1280 else (("phai", 1),):  # đứng bên nào, cao hay thấp; điện thoại chỉ có một chỗ
        p.evaluate("([ben, cao]) => localStorage.setItem('zero.linh_vat', JSON.stringify({ ben, cao }))", [ben, tu])
        for trang in ("viec", "cai-dat", "tep", "wiki", f"khach/{cuoc_khach}", "chuyen-gia", "code"):
            p.goto("/#/" + trang)
            if trang == "viec":
                p.reload()  # chỗ đứng đọc lúc mở trang
            p.wait_for_selector(".lv-nut")
            p.wait_for_timeout(120)
            p.wait_for_function("() => new Promise((xong) => { const e = document.querySelector('.lv-nut'), o = () => e.getBoundingClientRect().x + ',' + e.getBoundingClientRect().y, cu = o(); setTimeout(() => xong(cu === o()), 120); })")  # đứng yên rồi mới đo
            assert p.evaluate(DE) == [], (ben, tu, trang)
            assert p.evaluate("(() => { const r = document.querySelector('.lv-nut').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth; })()"), trang  # đứng trọn trong màn
            if tu == 0:
                continue
            p.locator(".lv-nut").click()
            expect(p.locator(".lv-menu.mo")).to_be_visible()
            p.wait_for_timeout(250)
            assert p.evaluate(DE) == [], (ben, tu, trang, "đang mở menu")
            p.keyboard.press("Escape")


def test_linh_vat_noi_ngay_khi_viec_bi_loi_va_nghi_o_trang_tro_chuyen(p, tam):
    tam.goi("POST", "/api/viec", ten="Ghi nhịp", loi_giao="ghi nhịp đi", kieu="lam", lich={"kieu": "ngay", "gio": "07:00"})  # trang không trống
    r = {"trang_thai": "lam", "buoc": "Đang tính", "dang": 1, "can": 0, "vua": None, "dau": ""}
    p.route("**/api/linh-vat", lambda x: x.fulfill(json=r))
    with p.expect_response("**/api/linh-vat"):
        p.goto("/#/viec")
    r |= {"trang_thai": "ranh", "dang": 0, "vua": {"ma": "x1", "trang_thai": "loi"}}
    expect(p.locator(".lv")).to_be_visible()
    expect(p.locator(".lv-bong.hien")).to_have_text("Bị lỗi")
    expect(p.locator(".lv-bong.hien")).to_have_count(0)  # tự tắt
    p.goto("/#/tro-chuyen")
    expect(p.locator(".lv")).to_be_hidden()  # trong cuộc đã có mặt trứng của Zero


def test_dien_thoai_ten_cuoc_dai_khong_lam_tran_va_luon_thay_doi_duoc_bo_nao(trinh_duyet, dia_chi, tam):
    tam.goi("POST", "/api/bo-nao", ten="Bộ não của tiệm bánh nhỏ ở đường Lý Thường Kiệt")
    ht, ma = tam.gui("noi Xong.")
    tam.nghe(ma)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Lập bảng theo dõi chi tiêu hằng ngày cho tiệm bánh nhỏ ở Đà Nẵng")
    for rong in (390, 360):
        x = trinh_duyet.new_context(viewport={"width": rong, "height": 844}, base_url=dia_chi, has_touch=True)
        x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
        p = x.new_page()
        p.goto(f"/#/tro-chuyen/{ht}")
        expect(p.locator(".tieu-de")).to_contain_text("Lập bảng theo dõi")
        tran = "Math.max(document.documentElement.scrollWidth, document.querySelector('.dau').scrollWidth, document.querySelector('.nut-moi-nho').getBoundingClientRect().right)"
        assert p.evaluate(tran) <= rong
        p.get_by_role("button", name="Mở danh sách").click()
        expect(p.locator(".nut-nguoi")).to_contain_text("Nhà")
        p.locator(".nut-nguoi").click()
        p.locator(".mn-nao").get_by_role("button", name="Bộ não của tiệm bánh nhỏ ở đường Lý Thường Kiệt").click()
        expect(p.locator(".nut-nguoi .ten-nao")).to_have_text("Bộ não của tiệm bánh nhỏ ở đường Lý Thường Kiệt")
        assert p.evaluate(tran) <= rong
        x.close()


@pytest.mark.parametrize("rong, cao", [(360, 800), (390, 844)])
def test_dien_thoai_ngan_keo_co_san_cac_cuoc_toi_duoc_moi_trang_va_vuot_la_dong(trinh_duyet, dia_chi, tam, rong, cao):
    while len(tam.goi("GET", "/api/hoi-thoai")) < 8:
        tam.nghe(tam.gui("noi Xong.")[1])
    x = trinh_duyet.new_context(viewport={"width": rong, "height": cao}, base_url=dia_chi, has_touch=True)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    p = x.new_page()
    p.goto("/#/wiki")
    expect(p.locator(".nut-moi-nho")).to_be_hidden()  # dấu cộng ở thanh trên chỉ có ở Trò chuyện
    mo = p.get_by_role("button", name=re.compile("^Mở danh sách"))
    mo.click()
    p.wait_for_timeout(350)
    thay = p.evaluate("(() => { const k = document.querySelector('.ben-cuon').getBoundingClientRect(); return [...document.querySelectorAll('.cot-ht .ht-dong')].filter((e) => { const r = e.getBoundingClientRect(); return r.top >= k.top && r.bottom <= k.bottom; }).length; })()")
    assert thay >= 4, thay
    for cho in (".muc-moi", ".nut-nguoi", ".nut-chuong"):
        expect(p.locator(cho)).to_be_in_viewport(ratio=1)
    p.get_by_role("link", name="Tài liệu", exact=True).click()
    expect(p).to_have_url(re.compile("#/tep$"))
    expect(p.locator("body.mo-ngan")).to_have_count(0)
    mo.click()
    p.locator(".nut-nguoi").click()
    p.get_by_role("link", name="Cài đặt", exact=True).click()
    expect(p).to_have_url(re.compile("#/cai-dat-chung$"))
    mo.click()
    p.wait_for_timeout(350)
    tay = x.new_cdp_session(p)
    tay.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 250, "y": 400}]})
    for i in range(1, 12):
        tay.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 250 - 16 * i, "y": 400}]})
    tay.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    expect(p.locator("body.mo-ngan")).to_have_count(0)
    x.close()


def test_ctrl_k_dong_sang_san_la_dong_dung_nhat_va_tim_du_muc_luc_cai_dat(p):
    p.goto("/#/cai-dat")
    muc = p.locator(".muc-luc a")
    expect(muc.first).to_be_visible()
    cap = [("thêm người", "Thêm người"), ("cỡ chữ", "Cỡ chữ"), ("mau nhan", "Màu nhấn"), ("tông màu", "Tông màu"), ("mui gio", "Múi giờ"), ("doi mat khau", "Đổi mật khẩu"), ("dang xuat", "Đăng xuất")] + [(t, t) for t in muc.all_inner_texts()]
    p.keyboard.press("Control+k")
    for go, ra in cap:
        p.get_by_role("combobox", name="Tìm nhanh").fill(go)
        expect(p.locator(".tn-ds [aria-selected=true] > span")).to_have_text(ra)
    p.get_by_role("combobox", name="Tìm nhanh").fill("cỡ chữ")
    p.keyboard.press("Enter")  # gõ xong bấm ngay, chưa kịp hiện kết quả
    expect(p).to_have_url(re.compile("#/cai-dat/co-chu$"))
    expect(p.get_by_role("radio", name="Vừa")).to_be_focused()


def test_hang_the_cai_dat_gon_mot_dong_o_man_1280(p):
    p.goto("/#/cai-dat")
    expect(p.locator(".the-trang a")).to_have_count(5)
    assert p.evaluate("new Set([...document.querySelectorAll('.the-trang a')].map((e) => e.offsetTop)).size") == 1


def test_dien_thoai_bao_noi_dung_tren_thanh_soan_o_day_cua_trang(p):
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/viec")
    p.evaluate("import('/web/js/dom.js').then((d) => d.baoLoi({ loi: 'Không gửi được.' }))")
    expect(p.locator(".bao-noi")).to_be_visible()
    p.evaluate("document.querySelector('.than').append(Object.assign(document.createElement('div'), { id: 'thanh', style: 'height:120px;flex:none' })); document.querySelector('#thanh').dataset.oDay = ''")  # thanh soạn hiện ra sau lời báo
    p.wait_for_function("document.querySelector('.khay-bao').getBoundingClientRect().bottom <= document.querySelector('#thanh').getBoundingClientRect().top")


@pytest.mark.parametrize("rong", [1280, 1600])
def test_hop_thu_loi_bao_dai_khong_che_o_soan_va_ho_so_khach(p, cuoc_khach, rong):
    p.set_viewport_size({"width": rong, "height": 800})
    p.goto(f"/#/khach/{cuoc_khach}")
    expect(p.locator(".kh-soan")).to_be_visible()
    p.evaluate("import('/web/js/dom.js').then((d) => d.bao('Đã lưu. Khách chưa biết chỗ vừa sửa, bấm bên cạnh để gửi lại cho khách bản có giờ giao mới.', { nutThem: ['Gửi khách bản mới', () => {}] }))")
    expect(p.locator(".bao-noi")).to_be_visible()
    p.wait_for_timeout(250)
    assert p.evaluate(GIAO, ".kh-soan, .kh-phai, .kh-dau") == 0  # đứng trong cột tin, ngay trên ô soạn


def test_loi_nhac_phim_hien_tron_hoac_an_han(p):
    o = p.locator(".soan-phim")
    expect(o).to_have_count(0)  # ô trống không dạy phím
    p.locator(".soan textarea").fill("noi Xin chào.")
    p.keyboard.press("Enter")
    expect(o).to_have_text("Tab để dùng câu gợi ý")
    expect(o).to_be_visible()
    p.locator(".soan-the").evaluate("e => { e.style.width = '340px'; }")
    expect(o).to_be_hidden()


def test_dien_thoai_nut_mo_ngan_keo_co_cham_khi_trang_khac_co_viec_cho(p):
    p.set_viewport_size({"width": 390, "height": 844})
    p.locator('.muc[data-trang="viec"]').evaluate("e => { e.title = 'Việc, 2 việc mới'; e.dataset.moi = '2'; }")
    nut = p.get_by_role("button", name=re.compile("^Mở danh sách.*, Việc, 2 việc mới"))  # có thể kèm cả mục khác đang chờ
    expect(nut).to_have_class(re.compile("co-moi"))
    p.locator('.muc[data-trang="viec"]').evaluate("e => { delete e.dataset.moi; e.title = 'Việc'; }")
    expect(nut).to_have_count(0)
    expect(p.get_by_role("button", name="Mở danh sách")).to_be_visible()


def test_co_chu_rat_lon_van_thay_du_the_cai_dat(p):
    p.goto("/#/cai-dat")
    p.evaluate("document.documentElement.dataset.co = 'rat_lon'")
    expect(p.locator(".the-trang a").last).to_be_in_viewport(ratio=0.9)
    assert p.evaluate("(() => { const e = document.querySelector('.the-trang'); return e.scrollWidth - e.clientWidth; })()") == 0


def test_cau_gioi_thieu_nam_sau_nut_i_re_hay_bam_hay_phim_deu_mo_duoc(p):
    p.goto("/#/viec")
    expect(p.locator(".the-trang [aria-current]")).to_have_text("Mọi việc")
    i, o = p.get_by_role("button", name="Trang này để làm gì"), p.locator(".o-i")
    expect(o).to_be_hidden()
    i.hover()
    expect(o).to_contain_text("Việc Zero làm thay anh chị")
    p.mouse.move(600, 600)
    expect(o).to_be_hidden()
    i.click()
    p.mouse.move(600, 600)
    p.wait_for_timeout(300)
    expect(o).to_be_visible()  # đã bấm thì để đó
    p.mouse.click(700, 650)
    expect(o).to_be_hidden()
    i.focus()
    p.keyboard.press("Enter")
    expect(o).to_be_visible()
    p.keyboard.press("Escape")
    expect(o).to_be_hidden()
    expect(i).to_be_focused()
    p.goto("/#/cua-toi")  # trang không có hàng thẻ
    i.click()
    expect(o).to_contain_text("Việc anh chị tự làm")
    p.locator('.muc[data-trang="viec"]').evaluate("e => e.dataset.moi = '3'")
    assert "3" in p.locator('.muc[data-trang="viec"]').evaluate("e => getComputedStyle(e, '::after').content")


@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
def test_man_chao_o_soan_giua_man_gui_cau_dau_thi_ve_day(p, rong, cao):
    p.set_viewport_size({"width": rong, "height": cao})
    p.goto("/#/tro-chuyen")
    o = p.locator(".soan-the")
    expect(p.locator(".goi-y")).to_be_visible()
    r = o.bounding_box()
    assert r["width"] <= 760 and (cao * 0.2 < r["y"] and r["y"] + r["height"] < cao * 0.65 if rong > 860 else r["y"] + r["height"] > cao - 40)  # điện thoại: ô soạn ở đáy ngay từ đầu, trong tầm ngón cái
    assert p.locator(".goi-y li").count() == 4
    assert p.evaluate("new Set([...document.querySelectorAll('.goi-y li')].map((e) => e.offsetTop)).size") == 1  # một hàng
    expect(p.locator(".chat")).not_to_contain_text("Chưa nối ứng dụng nào")
    p.get_by_role("button", name="Soạn tin dời hẹn").click()
    expect(p.locator(".soan textarea")).to_have_value(re.compile("dời lịch hẹn"))
    p.keyboard.press("Enter")
    expect(p.locator(".zero .tin-nut")).to_be_visible()
    assert o.bounding_box()["y"] + o.bounding_box()["height"] > cao - 40
    expect(p.locator(".goi-y")).to_have_count(0)


def test_trang_ung_dung_loc_bang_hang_vien_nhieu_qua_thi_vao_thuc_don_them(p):
    p.goto("/#/ung-dung")
    loc = p.get_by_role("group", name="Lọc ứng dụng")
    tat_ca = int(loc.get_by_role("button", name="Tất cả").locator("small").inner_text())
    da = loc.get_by_role("button", name="Đã nối")
    san = int(da.locator("small").inner_text()) if da.is_visible() else 0  # kênh của khách mà bài trước đã nối cũng tính là đã nối, nằm ở mục Của tiệm chứ không thành thẻ
    expect(p.locator(".kho-muc")).to_have_count(tat_ca - san)
    loc.get_by_role("button", name="Thêm", exact=True).click()  # việc của tiệm đứng trước, Google nằm trong thực đơn
    loc.get_by_role("button", name="Google").click()
    expect(p.locator(".kho-muc")).to_have_count(int(loc.get_by_role("button", name="Google").locator("small").inner_text()))
    expect(loc.get_by_role("button", name="Google")).to_have_attribute("aria-pressed", "true")
    p.get_by_role("searchbox", name="Tìm ứng dụng").fill("kiot")  # gõ là tìm trong mọi ứng dụng
    expect(p.locator(".kho-muc strong")).to_have_text(["KiotViet"])
    expect(loc.get_by_role("button", name="Tất cả")).to_have_attribute("aria-pressed", "true")
    p.get_by_role("button", name="Thêm ứng dụng khác").click()
    expect(p.get_by_role("dialog").get_by_role("textbox")).to_be_focused()
    p.get_by_role("dialog").get_by_role("textbox").fill(json.dumps({"mcpServers": {"Sổ quán": {"command": sys.executable, "args": [str(Path(__file__).with_name("may_mcp.py"))]}}}))
    p.get_by_role("dialog").get_by_role("button", name="Nối", exact=True).click()
    the = p.locator(".ung-dung", has_text="Sổ quán")
    expect(the).to_be_visible(timeout=20_000)
    expect(p.get_by_role("dialog")).to_have_count(0)
    expect(da.locator("small")).to_have_text(str(san + 1))
    expect(p.locator(".kho-muc")).to_have_count(0)
    the.get_by_role("button", name="Gỡ").click()
    p.get_by_role("dialog").get_by_role("button", name="Gỡ", exact=True).click()
    expect(da.locator("small")).to_have_text(str(san))
    p.wait_for_function("!history.state?.nac")  # hộp đóng xong hẳn rồi mới tải lại
    p.reload()
    assert loc.locator("> button:visible").count() <= 6  # năm viên và nút Thêm
    loc.get_by_role("button", name="Thêm", exact=True).click()
    loc.get_by_role("button", name="Vẽ ảnh").click()
    ve = loc.locator("> button", has_text="Vẽ ảnh")
    expect(ve).to_have_attribute("aria-pressed", "true")  # viên vừa chọn ra đứng ở hàng
    expect(p.locator(".kho-muc")).to_have_count(int(ve.locator("small").inner_text()))
    p.set_viewport_size({"width": 390, "height": 844})
    expect(loc.get_by_role("button", name="Thêm", exact=True)).to_be_hidden()  # điện thoại thì cả hàng vuốt ngang
    expect(loc.get_by_role("button", name="Công việc")).to_be_visible()
    assert p.evaluate("document.documentElement.scrollWidth") <= 390


def test_ctrl_k_tim_ra_muc_trong_cai_dat_va_trang_nam_trong_the(p):
    p.keyboard.press("Control+k")
    for go, ra in (("them nguoi", "Thêm người"), ("người thân", "Thêm người"), ("tài khoản", "Tài khoản"), ("người dùng", "Tài khoản"), ("cập nhật", "Cập nhật"), ("mật khẩu", "Đổi mật khẩu"), ("bộ não", "Các bộ não"), ("quy trinh", "Quy trình"), ("su kien", "Sự kiện"), ("team", "Team"), ("van phong", "Văn phòng")):
        p.get_by_role("combobox", name="Tìm nhanh").fill(go)
        expect(p.locator(".tn-ds").get_by_role("option", name=ra).first).to_be_visible()


def test_them_nguoi_tu_ctrl_k_la_con_tro_o_san_o_ten(p):
    for _ in range(2):  # đóng rồi gọi lại vẫn mở
        p.keyboard.press("Control+k")
        p.keyboard.type("them nguoi")
        p.keyboard.press("Enter")
        expect(p.get_by_role("dialog", name="Thêm người").get_by_label("Tên", exact=True)).to_be_focused()
        p.keyboard.press("Escape")
    p.get_by_role("button", name="Thêm người").click()
    hop = p.get_by_role("dialog", name="Thêm người")
    hop.get_by_label("Tên", exact=True).fill("Lan")
    hop.get_by_label("Mật khẩu").fill("mat khau")
    hop.get_by_role("button", name="Thêm", exact=True).click()
    expect(hop).to_have_count(0)
    expect(p.locator(".ds-nguoi").first).to_contain_text("Lan")


def test_the_nguoi_dung_doi_tong_va_dan_toi_trang_cac_bo_nao(p):
    expect(p.locator(".nut-nguoi")).to_contain_text("Nhà")
    p.locator(".nut-nguoi").press("Enter")
    menu = p.locator(".menu-nguoi")
    expect(menu.get_by_role("button", name="Nhà", exact=True)).to_have_attribute("aria-pressed", "true")
    menu.get_by_text("Tối", exact=True).click()
    expect(p.locator("html")).to_have_attribute("data-theme", "dark")
    menu.get_by_text("Sáng", exact=True).click()
    expect(p.locator("html")).to_have_attribute("data-theme", "light")
    menu.get_by_role("link", name="Quản lý các bộ não").click()
    expect(p).to_have_url(re.compile("#/bo-nao$"))
    expect(menu).to_be_hidden()


def test_nguoi_it_quyen_mo_trang_cua_chu_thi_duoc_noi_ro(trinh_duyet, dia_chi, nhi):
    x = trinh_duyet.new_context(viewport={"width": 390, "height": 844}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Nhi", "mat_khau": "mat khau"})
    p = x.new_page()
    p.goto("/")
    expect(p.locator(".mn-trang")).to_have_text(re.compile("Cài đặt"))
    for trang in ("code", "chi-phi", "model", "cap-nhat", "may-nay", "tu-xa", "sao-luu", "kho-zero", "ra-cong-cu"):
        p.goto("/#/" + trang)
        expect(p.locator(".trang")).to_contain_text("chỉ Chủ mở được")
    p.get_by_role("button", name="Mở danh sách").click()
    expect(p.locator(".nut-nguoi")).to_contain_text("NhiCửa hàng")
    p.locator(".nut-nguoi").click()
    p.get_by_role("button", name="Đăng xuất").click()
    expect(p.get_by_role("button", name="Đăng nhập")).to_be_visible()


def test_cho_cau_tra_loi_thi_thay_dang_nghi_hay_dang_lam_gi(p, tmp_path):
    o, tep = p.locator(".soan textarea"), tmp_path / "xong.txt"
    o.fill(f"doi tep {tep.as_posix()}")
    o.press("Enter")
    expect(p.locator(".dang-chay")).to_contain_text("Zero đang nghĩ")
    p.goto("/#/tro-chuyen")  # bỏ đi giữa chừng rồi quay lại màn đầu
    p.get_by_role("link", name="Tiếp cuộc đang dở").click()
    expect(p.locator(".dang-chay")).to_contain_text("Zero đang nghĩ")
    tep.write_text("x")
    expect(p.locator(".zero .van-ban")).to_contain_text("Xong.")
    p.get_by_role("button", name="Chưa đúng").click()
    expect(p.get_by_label("Thế nào mới đúng?")).to_be_focused()
    o.fill("ngu")
    o.press("Enter")
    expect(p.locator(".dang-chay")).to_contain_text("Zero đang viết")
    p.get_by_role("button", name="Dừng", exact=True).click()
    expect(p.locator(".dang-chay")).to_have_count(0)


def test_bam_chua_dung_roi_gui_thi_ban_cu_gap_lai_va_ban_moi_hien_ngay(p):
    o = p.locator(".soan textarea")
    o.fill("noi Giá là 30k.")
    o.press("Enter")
    expect(p.locator(".zero .van-ban")).to_contain_text("Giá là 30k.")
    p.get_by_role("button", name="Chưa đúng").click()
    p.get_by_label("Thế nào mới đúng?").fill("Giá phải viết 30.000 đ")
    p.locator("form.o-sua").get_by_role("button", name="Gửi").click()
    expect(p.locator(".ban-truoc")).to_have_count(1)  # bản sai gập lại thành một dòng, không biến mất
    expect(p.locator(".ban-truoc")).to_contain_text("Bản trước")
    expect(p.locator(".tin.zero").last.locator(".van-ban")).to_be_visible()  # bản mới hiện ngay, không phải tải lại trang


def test_esc_dung_zero_va_tra_con_tro_ve_o_soan(p):
    o, dang = p.locator(".soan textarea"), p.locator(".dang-chay")
    o.fill("ngu")
    o.press("Enter")
    expect(dang).to_contain_text("Zero đang viết")
    expect(p.locator(".soan-ghi")).to_have_text("Esc để dừng")
    o.press_sequentially("/")
    expect(p.locator(".bang-lenh")).to_be_visible()
    p.keyboard.press("Escape")  # bảng lệnh đang mở: phím này chỉ đóng bảng
    expect(p.locator(".bang-lenh")).to_be_hidden()
    p.keyboard.press("Control+k")
    expect(p.locator("dialog[open]")).to_be_visible()
    p.keyboard.press("Escape")
    expect(p.locator("dialog[open]")).to_have_count(0)
    p.get_by_role("button", name="Thông báo").click()
    p.keyboard.press("Escape")
    expect(p.locator(".bang-chuong")).to_be_hidden()
    expect(dang).to_have_count(1)
    o.fill("")
    p.locator(".cuon").focus()
    p.keyboard.press("Escape")
    expect(p.locator(".zero .tin-duoi")).to_contain_text("Đã dừng theo yêu cầu.")
    expect(o).to_be_focused()
    o.fill("ngu")
    o.press("Enter")
    expect(dang).to_contain_text("Zero đang viết")
    p.get_by_role("button", name="Dừng", exact=True).press("Enter")
    expect(dang).to_have_count(0)
    expect(o).to_be_focused()


def test_tu_bam_dung_luc_dang_kiem_thi_ghi_la_nguoi_dung(p):
    o = p.locator(".soan textarea")
    o.fill("noi Đã gửi thư, soát lâu.")
    o.press("Enter")
    expect(p.locator(".dang-chay")).to_contain_text("Đang đối chiếu việc đã nói với các bước đã chạy")  # nói đang soát gì, không chỉ "đang soát"
    p.keyboard.press("Escape")
    nut = p.get_by_role("button", name="Anh chị đã dừng soát")
    nut.click()
    expect(p.locator(".kiem-than")).to_contain_text("Câu trả lời đã viết xong và giữ nguyên")


def test_mo_lai_zero_thay_ngay_cuoc_vua_lam_du_da_doc(p, tam):
    cu, tin = tam.gui("câu cũ được ghim")
    tam.nghe(tin)
    tam.goi("PATCH", f"/api/cuoc/{cu}", ghim=True)
    kho.sua(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "hoi_thoai", cu, luc="2026-01-01T08:00:00+07:00")  # ghim nên đứng đầu danh sách, nhưng không phải cuộc mới nhất
    o = p.locator(".soan textarea")
    o.fill("Bài đang làm dở")
    o.press("Enter")
    expect(p.locator(".zero .tin-nut")).to_be_visible()
    p.goto("about:blank")
    p.goto("/")
    p.get_by_role("link", name="Tiếp cuộc gần nhất: Bài đang làm dở").click()
    expect(p.locator(".bong-nguoi")).to_have_text("Bài đang làm dở")
    tam.goi("PATCH", f"/api/cuoc/{cu}", ghim=False)


def test_khoi_chu_de_chep_khong_mang_nhan_ma(p):
    o = p.locator(".soan textarea")
    o.fill("khoi " + json.dumps("```\nCÀ PHÊ MUỐI\n```\n\n```text\n32.000đ\n```\n\n```python\nx = 1\n```"))
    p.keyboard.press("Enter")
    expect(p.locator(".zero .khoi-ma-dau")).to_have_text(["Sao chép", "Sao chép", "pythonSao chép"])


def test_cuoc_cua_viec_tu_chay_nam_rieng_mot_nhom_khong_cham_chua_doc(p, tam):
    v = tam.goi("POST", "/api/viec", ten="Ghi nhịp", loi_giao="ghi nhịp đi", kieu="lam", lich={"kieu": "ngay", "gio": "07:00"})
    for lan in (1, 2):
        tam.goi("POST", f"/api/viec/{v['ma']}/chay")
        while (g := next(x for x in tam.goi("GET", "/api/viec") if x["ma"] == v["ma"])["gan_nhat"])["trang_thai"] == "dang":
            p.wait_for_timeout(50)
    p.goto("/#/cac-cuoc")
    nhom = p.locator(".ht-viec")
    expect(nhom.locator("summary")).to_contain_text("Việc Zero tự làm")
    expect(p.locator(".ht-ds > ul a").filter(has_text="Ghi nhịp")).to_have_count(0)
    expect(nhom.get_by_role("link")).to_have_count(0)  # gập sẵn
    nhom.locator("summary").click()
    expect(nhom.get_by_role("link", name="Ghi nhịp")).to_have_count(1)
    expect(nhom.locator(".chua-doc")).to_have_count(0)
    p.goto(f"/#/tro-chuyen/{g['hoi_thoai']}/{g['tin']}")  # đường từ trang Việc
    expect(p.locator(".tin.zero")).to_have_count(2)


def test_lan_dau_co_the_chao_noi_ro_kho_rieng_va_doi_duoc_mat_khau(trinh_duyet, dia_chi, tam):
    tam.goi("POST", "/api/nguoi", ten="Bống", mat_khau="mat khau")
    x = trinh_duyet.new_context(base_url=dia_chi)
    p = x.new_page()
    p.goto("/")
    p.get_by_label("Tên").fill("bong")
    p.get_by_label("Mật khẩu").fill("mat khau")
    p.get_by_role("button", name="Đăng nhập").click()
    chao = p.locator(".chao-dau")
    expect(chao).to_contain_text("Zero của riêng Bống")
    chao.get_by_role("button", name="Đổi mật khẩu").click()
    p.get_by_label("Mật khẩu hiện tại").fill("mat khau")
    p.get_by_label("Mật khẩu mới").fill("mat khau moi")
    p.get_by_role("dialog").get_by_role("button", name="Đổi mật khẩu").click()
    expect(p.get_by_text("Đã đổi mật khẩu.")).to_be_visible()
    chao.get_by_role("button", name="Đóng lời chào").click()
    p.reload()
    expect(p.locator(".goi-y")).to_be_visible()
    expect(chao).to_have_count(0)
    x.close()


XO = """window.xo = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) xo.push([e.value, ...e.sources.map((s) => s.node?.className || s.node?.nodeName)]); }).observe({ type: "layout-shift", buffered: true });"""


@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
@pytest.mark.parametrize("trang", ["viec", "tro-chuyen", "cua-toi"])
def test_mo_trang_thi_noi_dung_dung_yen_khong_tut_xuong_khi_du_lieu_ve(trinh_duyet, dia_chi, tam, trang, rong, cao):
    x = trinh_duyet.new_context(viewport={"width": rong, "height": cao}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    x.add_init_script(XO)
    p = x.new_page()
    if trang == "tro-chuyen" and not tam.goi("GET", "/api/du-an")["ds"]:
        tam.goi("POST", "/api/du-an", ten="Mở quán hai")  # khối Dự án nằm trên danh sách cuộc
    p.route("**/api/bang-viec", lambda r: (p.wait_for_timeout(300), r.continue_()))  # máy chủ chậm thì chỗ giữ sẵn mới lộ là đủ hay thiếu
    for _ in range(2):
        p.goto("about:blank")
        p.goto("/#/" + trang)
        p.wait_for_selector(".trang-cot, .soan")
        p.wait_for_timeout(2000)
        xo = p.evaluate("xo")
        assert sum(e[0] for e in xo) < 0.01, xo
    x.close()


def test_luc_doi_thay_y_zero_dang_nghi_co_chu_thi_het(p, tam, tmp_path):
    o, tep = p.locator(".soan textarea"), tmp_path / "xong.txt"
    o.fill(f"nghi {tep.as_posix()}")
    o.press("Enter")
    y = p.locator(".y-nghi")
    expect(y).to_have_text("Cộng từng món rồi mới viết.")  # câu còn dở thì chưa hiện
    expect(p.locator(".dang-chay")).to_contain_text("Zero đang nghĩ")
    tep.write_text("x")
    expect(p.locator(".zero .van-ban")).to_have_text("Xong bảng giá.")
    expect(y).to_have_count(0)
    expect(p.get_by_role("button", name="Sao chép").last).to_be_visible()  # xong hẳn rồi máy chủ mới ghi các ý đã nghĩ
    tin = tam.goi("GET", "/api/hoi-thoai/" + p.url.rsplit("/", 1)[1])["tin"][-1]
    assert "Cộng từng món" in " ".join(tin["nghi"]["y"]) and "cộng từng món" not in tin["chu"]


@pytest.mark.parametrize("tu_trang", ["viec", "tro-chuyen"])
def test_ctrl_k_khong_khop_thi_hoi_zero_cau_vua_go(p, tu_trang):
    p.goto("/#/" + tu_trang)
    p.wait_for_selector(".trang-cot, .soan")
    p.keyboard.press("Control+k")
    p.keyboard.type("Giá hột é bao nhiêu")
    p.keyboard.press("Enter")  # bấm ngay lúc máy chủ chưa tìm xong
    expect(p).to_have_url(re.compile("#/tro-chuyen$"))
    expect(p.locator(".soan textarea")).to_have_value("Giá hột é bao nhiêu")
    expect(p.locator(".soan textarea")).to_be_focused()
    expect(p.locator("dialog")).to_have_count(0)
    p.locator(".soan textarea").fill("")


def test_ctrl_k_them_chuyen_gia(p):
    p.keyboard.press("Control+k")
    p.keyboard.type("thêm chuyên gia")
    p.keyboard.press("Enter")
    expect(p.get_by_role("heading", name="Thêm chuyên gia")).to_be_visible()


@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
def test_xong_viec_cuoi_ngay_thi_loi_chuc_van_co_hoan_tac(p, tam, rong, cao):
    p.set_viewport_size({"width": rong, "height": cao})
    hom = p.evaluate("new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10)")
    m = tam.goi("POST", "/api/cua-toi", loai="viec", ten=f"Gọi ngân hàng {rong}", luc=hom)
    p.goto("/#/cua-toi")
    p.get_by_role("checkbox", name=f"Xong: Gọi ngân hàng {rong}").check()
    noi = p.locator(".bao-noi")
    expect(noi).to_have_count(1)
    expect(noi).to_contain_text(re.compile(rf"Xong: Gọi ngân hàng {rong}\. .+ Giỏi lắm\."))
    noi.get_by_role("button", name="Hoàn tác").click()
    expect(p.get_by_role("checkbox", name=f"Xong: Gọi ngân hàng {rong}")).not_to_be_checked()
    tam.goi("DELETE", f"/api/cua-toi/{m['muc']['ma'] if 'muc' in m else m['ma']}")


@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
def test_loi_bao_o_trang_viec_luon_mot_cho_ke_ca_khi_mo_thang_mot_viec(p, rong, cao):
    p.set_viewport_size({"width": rong, "height": cao})
    cho = []
    for trang in ("viec", "viec/viec-nao-do"):
        p.goto("/#/" + trang)
        expect(p.locator(".bv-cong")).to_be_visible()
        p.evaluate("import('/web/js/dom.js').then((d) => d.bao('Đã giao.'))")
        expect(p.locator(".bao-noi")).to_be_visible()
        p.wait_for_timeout(250)
        cho.append(p.evaluate("(() => { const r = document.querySelector('.khay-bao').getBoundingClientRect(); return [r.right, r.top].map(Math.round); })()"))
        p.get_by_role("button", name="Đóng thông báo").click()
    assert cho[0] == cho[1]


def test_dien_thoai_moi_cong_tac_cham_duoc_44px(p):
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/cua-toi")
    p.locator(".vt-cai > summary").click()
    cham = """(e) => { e.scrollIntoView({ block: "center" }); const r = e.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
      return [[0, 0], [0, -21], [0, 21], [-21, 0], [21, 0]].every(([a, b]) => { const t = document.elementFromPoint(x + a, y + b); return t === e || t?.closest("label")?.control === e; }); }"""
    expect(p.get_by_role("switch", name="Chúc mừng và huy hiệu")).to_be_visible()
    p.wait_for_timeout(500)  # dòng "Xem kèm lịch từ" về sau làm trang cuộn
    for bat in (False, True):  # chạm lệch xuống dưới, rồi chạm vào chữ bên cạnh
        p.get_by_role("switch", name="Chúc mừng và huy hiệu").evaluate("(e) => e.scrollIntoView({ block: 'center' })")
        o = p.get_by_role("switch", name="Chúc mừng và huy hiệu").bounding_box()
        p.mouse.click(o["x"] + (21 if not bat else 100), o["y"] + (12 + 18 if not bat else 12))
        expect(p.get_by_role("switch", name="Chúc mừng và huy hiệu")).to_be_checked(checked=bat)
        p.wait_for_timeout(400)
    for trang in ("cua-toi", "cai-dat", "nguoi", "model", "tu-xa"):
        if trang != "cua-toi":
            p.goto("/#/" + trang)
        cac = p.locator(".cong-tac:visible")
        p.wait_for_timeout(500)
        for i in range(cac.count()):
            assert cac.nth(i).evaluate(cham), (trang, cac.nth(i).get_attribute("aria-label"))


def test_muc_viec_cho_thay_may_viec_can_nguoi_va_mo_dung_cho(p):
    dem = {"chay": 0, "can": 3, "toi": {"con": 10800, "ten": "Báo doanh thu"}}
    p.route("**/api/bang-viec/dem", lambda r: r.fulfill(json=dem))
    p.reload()
    dong = p.locator('.muc[data-trang="viec"]')
    expect(dong).to_have_attribute("data-moi", "3")
    expect(dong).to_have_accessible_name(re.compile("^Việc: 3 việc cần anh chị, việc kế 3 giờ nữa, Báo doanh thu"))
    dong.click()
    expect(p).to_have_url(re.compile("#/viec/can$"))
    dem["can"] = 0
    p.reload()
    expect(dong).to_have_attribute("title", re.compile("việc kế"))
    expect(dong).not_to_have_attribute("data-moi", re.compile("."))  # chỉ có việc kế thì không có số
    dong.click()
    expect(p).to_have_url(re.compile("#/viec$"))


def test_team_la_mot_the_cua_chuyen_gia_dia_chi_cu_va_ctrl_k_van_toi_duoc(p, tam):
    cg = tam.goi("POST", "/api/chuyen-gia", ten="Lo sổ sách", mo_ta="Sổ", vai="Làm sổ.")["ma"]
    ma = tam.goi("POST", "/api/team", ten="Khai trương", muc_dich="Lo ngày mở cửa.", chuyen_gia=[cg], truong="", nguoi=[])["ma"]
    expect(p.locator('.muc[data-trang="team"]')).to_have_count(0)
    p.goto("/#/team")
    expect(p.locator(".the-trang a")).to_have_text(["Mọi chuyên gia", "Team", "Văn phòng"])
    expect(p.locator('.muc[data-trang="chuyen-gia"]')).to_have_attribute("aria-current", "page")
    p.goto(f"/#/team/{ma}")
    expect(p.get_by_role("heading", name="Khai trương", level=1)).to_be_visible()
    p.get_by_role("link", name="Team", exact=True).click()  # đường về đúng danh sách team
    expect(p).to_have_url(re.compile("#/team$"))
    p.goto("/#/viec")
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill("team")
    p.keyboard.press("Enter")
    expect(p).to_have_url(re.compile("#/team$"))


def test_du_an_la_mot_dong_gap_nho_trang_thai_mo_ra_thi_danh_sach_ngay_duoi(p, tam):
    tam.goi("POST", "/api/du-an", ten="Sửa nhà kho")
    p.reload()
    dong, muc = p.locator(".ht-du-an > .nhom-ten"), p.locator(".ht-du-an").get_by_role("link", name="Sửa nhà kho")
    expect(dong).to_have_attribute("aria-expanded", "false")
    expect(dong.locator("small")).to_have_text(re.compile(r"^\d+$"))
    expect(muc).to_be_hidden()
    dong.click()
    expect(muc).to_be_visible()
    p.reload()
    expect(muc).to_be_visible()
    muc.click()
    expect(p.locator(".ht-cua")).to_contain_text("Sửa nhà kho")
    expect(muc).to_have_attribute("aria-current", "page")
    dong.click()
    p.locator(".ht-du-an").hover()
    p.get_by_role("button", name="Dự án mới").click()
    expect(p).to_have_url(re.compile("#/du-an/moi$"))


@pytest.mark.parametrize("rong, cao, it_nhat", [(1536, 776, 8), (1280, 800, 9), (1366, 768, 7), (1280, 600, 5)])
def test_gan_day_co_cho_tren_man_may_tinh_xach_tay(p, tam, rong, cao, it_nhat):
    ds = tam.goi("GET", "/api/hoi-thoai")
    for _ in range(12 - len(ds)):
        tam.nghe(tam.gui("noi Xong.")[1])
    p.set_viewport_size({"width": rong, "height": cao})
    p.goto("/#/tro-chuyen")
    p.reload()
    expect(p.locator(".cot-ht .ht-dong").nth(9)).to_be_attached()
    expect(p.locator(".nhom-ds:visible")).to_have_count(0)
    thay = p.evaluate("(() => { const k = document.querySelector('.ben-cuon').getBoundingClientRect(); return [...document.querySelectorAll('.cot-ht .ht-dong')].filter((e) => { const r = e.getBoundingClientRect(); return r.top >= k.top && r.bottom <= k.bottom; }).length; })()")
    assert thay >= it_nhat, thay
    for cho in (".muc-moi", ".muc-tim", ".nut-nguoi", ".nut-chuong"):
        expect(p.locator(cho)).to_be_in_viewport(ratio=1)


def test_lam_bang_phim_o_thanh_ben_thi_con_tro_o_lai_dong_do_hay_dong_ke(p, tam):
    for ten in ("Dòng cuối", "Dòng giữa", "Dòng đầu"):
        ht, tin = tam.gui("noi Xong.")
        tam.nghe(tin)
        tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=ten)
        tam.goi("PATCH", f"/api/cuoc/{ht}", da_doc=True)
    p.goto("/#/viec")
    p.reload()
    ben, o = p.locator(".cot-ht"), "document.activeElement.closest('.ht-dong')?.querySelector('.ht-ten').firstChild.textContent"
    def lam(ten: str, viec: str) -> None:
        ben.get_by_role("button", name="Tuỳ chọn cho " + ten).focus()
        p.keyboard.press("Enter")
        p.get_by_role("menuitem", name=viec).focus()
        p.keyboard.press("Enter")
    lam("Dòng đầu", "Ghim lên đầu")
    expect(ben.get_by_role("status")).to_have_text("Đã ghim Dòng đầu")
    expect(ben.locator(".ht-dong").first.locator(".ht-ghim")).to_have_count(1)  # danh sách mới đã về
    p.wait_for_function(f"{o} === 'Dòng đầu'")
    lam("Dòng đầu", "Bỏ ghim")
    expect(ben.get_by_role("status")).to_have_text("Đã bỏ ghim Dòng đầu")
    lam("Dòng đầu", "Đánh dấu chưa đọc")
    expect(ben.locator(".chua-doc", has_text="Dòng đầu")).to_be_visible()
    p.wait_for_function(f"{o} === 'Dòng đầu'")
    lam("Dòng đầu", "Đổi tên")
    p.wait_for_function("document.activeElement.matches('.ht-sua')")
    p.keyboard.press("Escape")
    p.wait_for_function(f"{o} === 'Dòng đầu'")
    lam("Dòng đầu", "Cất đi")
    expect(ben.get_by_role("link", name="Dòng đầu")).to_have_count(0)
    ke = p.wait_for_function(o).json_value()
    lam(ke, "Xoá")
    expect(ben.get_by_role("link", name=ke, exact=True)).to_have_count(0)
    p.wait_for_function(f"(ke) => {{ const nay = {o}; return nay && nay !== ke; }}", arg=ke)


def test_danh_sach_tai_lai_luc_dang_mo_thuc_don_thi_con_tro_van_ve_dung_dong(p, tam):
    ht, tin = tam.gui("noi Xong.")
    tam.nghe(tin)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Dòng đang bấm")
    p.add_init_script("""const cu = window.fetch; window.ve = 0; window.fetch = async (u, o) => { const r = await cu(u, o); if ((!o?.method || o.method === 'GET') && new URL(u, location).pathname === '/api/hoi-thoai') { await new Promise((x) => setTimeout(x, 600)); setTimeout(() => { window.ve++; }, 50); } return r; };""")
    p.goto("/#/viec")
    p.reload()
    nut = p.locator(".cot-ht").get_by_role("button", name="Tuỳ chọn cho Dòng đang bấm")
    nut.focus()
    p.keyboard.press("Enter")
    p.get_by_role("menuitem", name="Ghim lên đầu").press("Enter")
    nut.focus()
    p.keyboard.press("Enter")
    ve = p.evaluate("ve")
    p.wait_for_function("(n) => ve > n", arg=ve)  # danh sách mới về, cuộc này lên đầu, thực đơn vẫn mở
    expect(p.locator(".cot-ht .ht-ghim")).to_have_count(1)
    expect(p.get_by_role("menuitem", name="Đổi tên")).to_be_visible()
    p.keyboard.press("Escape")
    expect(nut).to_be_focused()
    tam.goi("PATCH", f"/api/cuoc/{ht}", ghim=False)


def test_thu_thanh_ben_thi_muc_van_co_ten_kem_so(p):
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/viec")
    p.get_by_role("button", name="Thu gọn hoặc mở thanh bên").click()
    expect(p.locator("body.thu-ben")).to_have_count(1)
    may = p.context.new_cdp_session(p)
    may.send("Accessibility.enable")
    nut = may.send("DOM.querySelector", {"nodeId": may.send("DOM.getDocument")["root"]["nodeId"], "selector": '.muc[data-trang="khach"]'})["nodeId"]
    p.locator('.muc[data-trang="khach"]').evaluate("(e) => { e.dataset.moi = '7'; }")  # đặt sát lúc đọc: trang Khách vài giây lại ghi số thật
    assert may.send("Accessibility.getPartialAXTree", {"nodeId": nut, "fetchRelatives": False})["nodes"][0]["name"]["value"].replace(" ,", ",") == "Khách, 7 mới"


def test_dien_thoai_mo_ngan_keo_thi_phim_vao_trong_dong_thi_ve_nut_mo(p):
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/viec")
    p.get_by_role("button", name=re.compile("^Mở danh sách")).focus()
    p.keyboard.press("Enter")
    trong = "document.querySelector('.ngan').contains(document.activeElement)"
    assert p.evaluate(trong)
    for _ in range(3):
        p.keyboard.press("Tab")
        assert p.evaluate(trong)
    p.keyboard.press("Escape")
    expect(p.get_by_role("button", name=re.compile("^Mở danh sách"))).to_be_focused()


def test_dien_thoai_man_chao_cuon_chung_mot_dong_o_soan_dung_o_day(p, tam):
    for i in range(4):
        tam.goi("POST", "/api/cua-toi", loai="viec", ten=f"Việc cuộn {i}", luc=p.evaluate("new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10)"))
    p.set_viewport_size({"width": 390, "height": 600})
    p.goto("/#/tro-chuyen")
    p.reload()
    expect(p.locator(".ban-the.t-hom li").first).to_be_visible()
    day = lambda: p.evaluate("innerHeight - document.querySelector('.soan-the').getBoundingClientRect().bottom")  # noqa: E731
    dau, chao = day(), p.locator(".chao-ban").bounding_box()["y"]
    assert dau <= 16
    # cuộn tới cuối rồi thì dòng cuối không nằm khuất; các thẻ về muộn làm trang dài thêm thì cuộn tiếp
    p.wait_for_function("() => { document.querySelector('.man-chao').scrollTop = 9999; return document.querySelector('.ban').getBoundingClientRect().bottom <= document.querySelector('.soan-the').getBoundingClientRect().top + 1; }")
    assert day() == dau and p.locator(".chao-ban").bounding_box()["y"] < chao  # lời chào cuộn đi, ô soạn đứng yên


def test_qua_trung_chao_khong_bao_gio_mang_mat_can_nguoi_va_khong_net_nao_chuc_may_vao_giua(p):
    p.route("**/api/ban-sang", lambda r: r.fulfill(json={"can": {"so": 2, "ds": [{"ma": "a", "ten": "Xem bản nháp", "phu": "", "den": "viec"}]}, "khach": {"so": 0, "ds": []}, "hom": {"so": 0, "ds": [], "ke": None, "xong": 0}, "vua": {"so": 0, "khach": 0, "ds": [], "tu": "2026-12-25T08:00:00"}}))
    p.reload()
    expect(p.locator(".ban-the.t-can li").first).to_be_visible()
    assert p.locator(".chao-hang .mat-trung").get_attribute("data-tam") in ("ranh", "khuya")
    may = p.evaluate("import('/web/js/linh-vat/phang.js').then((m) => Object.fromEntries(Object.entries(m.TAM).map(([k, t]) => [k, [t.may[0] * t.may[1], m.trungPhang({ tam: k, co: 36 }).querySelectorAll('[stroke-width=\"1.3\"]').length]])))")
    assert all(nghieng <= 0 and not net for nghieng, net in may.values()), may


MO_BANG = {  # tên: (địa chỉ, cách mở, bảng khi mở)
    "thẻ người dùng": ("tro-chuyen", lambda p: p.locator(".nut-nguoi"), ".menu-nguoi:popover-open"),
    "ba chấm của một cuộc": ("tro-chuyen", lambda p: p.locator(".cot-ht .ht-nut button").first, ".tep-don:popover-open"),
    "model": ("tro-chuyen", lambda p: p.locator(".soan-model"), ".don-model:popover-open"),
    "chuông": ("tro-chuyen", lambda p: p.locator(".nut-chuong"), ".bang-chuong:not([hidden])"),
}


@pytest.mark.parametrize("bang", MO_BANG)
@pytest.mark.parametrize("cham", [False, True])
def test_bam_ra_ngoai_chi_dong_thuc_don_khong_toi_thu_nam_duoi(trinh_duyet, dia_chi, tam, bang, cham):
    hom = datetime.now().strftime("%Y-%m-%d")
    m = tam.goi("POST", "/api/cua-toi", loai="viec", ten="Đừng tích nhầm", luc=hom)
    ma = m["muc"]["ma"] if "muc" in m else m["ma"]
    if not tam.goi("GET", "/api/hoi-thoai"):
        tam.nghe(tam.gui("noi Xong.")[1])
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 800}, base_url=dia_chi, has_touch=cham)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    p = x.new_page()
    trang, mo, chon = MO_BANG[bang]
    p.goto("/#/" + trang)
    tich = p.locator(".ban-tich").last
    expect(tich).to_be_visible()
    def bam(o) -> None:
        r = o.bounding_box()
        (p.touchscreen.tap if cham else p.mouse.click)(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
    lien_ket = p.locator(".ban-the:not([hidden]) .ban-dau").last
    for duoi in (tich, lien_ket):
        if bang.startswith("ba chấm"):
            p.locator(".cot-ht .ht-dong").first.hover()
        mo(p).click()
        expect(p.locator(chon)).to_be_visible()
        bam(duoi)
        expect(p.locator(chon)).to_have_count(0)
        p.wait_for_timeout(250)
        expect(p).to_have_url(re.compile("#/tro-chuyen$"))
        assert tich.get_attribute("aria-checked") == "false"
        expect(p.locator(".bao-noi")).to_have_count(0)
    mo(p).click()
    expect(p.locator(chon)).to_be_visible()
    p.keyboard.press("Escape")
    expect(p.locator(chon)).to_have_count(0)
    bam(lien_ket)  # thực đơn đã đóng thì cú bấm kế chạy như thường
    expect(p).to_have_url(re.compile("#/cua-toi$"))
    x.close()
    tam.goi("DELETE", f"/api/cua-toi/{ma}")


def test_thu_thanh_ben_thi_hinh_dung_yen_mot_cho(p):
    p.emulate_media(reduced_motion="no-preference")
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/viec")
    p.wait_for_timeout(400)
    chay = """() => new Promise((xong) => { const hinh = [...document.querySelectorAll('.muc-tim > svg, .cac-muc > .muc > svg, .nhom-ten > svg:first-child, .nut-nguoi .mat-trung')], x = () => hinh.map((e) => e.getBoundingClientRect().left), dau = x(), ra = [], tu = performance.now();
      document.querySelector('.nut-thu').click(); const di = () => { ra.push(Math.max(...x().map((v, i) => Math.abs(v - dau[i])))); performance.now() - tu < 400 ? requestAnimationFrame(di) : xong(Math.max(...ra)); }; requestAnimationFrame(di); })"""
    assert p.evaluate(chay) <= 1.5
    assert p.evaluate("document.querySelector('.ben').offsetWidth") == 52
    assert p.evaluate(chay) <= 1.5


def test_trang_con_ten_lon_tren_giay_khong_dong_the(p, tam):
    cg = tam.goi("POST", "/api/chuyen-gia", ten="Người viết bài", mo_ta="Bài đăng", vai="Viết ngắn.")["ma"]
    da = tam.goi("POST", "/api/du-an", ten="Mở kho mới")["ma"]
    for duong, ten in ((f"chuyen-gia/{cg}", "Người viết bài"), (f"du-an/{da}", "Mở kho mới")):
        p.goto("/#/" + duong)
        dau = p.get_by_role("heading", name=ten, level=1)
        expect(dau).to_be_visible()
        assert dau.evaluate("(e) => { const s = getComputedStyle(e), t = getComputedStyle(e.closest('section')); return [s.fontSize, s.fontFamily.includes('Source Serif 4'), t.backgroundColor, t.boxShadow]; }") == ["28px", True, "rgba(0, 0, 0, 0)", "none"]
        expect(p.locator(".dau-trang.ve a")).to_be_visible()


def test_nut_i_dung_canh_ten_trang(p):
    for rong in (1280, 390):
        p.set_viewport_size({"width": rong, "height": 800})
        for trang in ("viec", "team", "tep", "chia-se", "may-nay", "code", "model"):
            p.goto("/#/" + trang)
            expect(p.locator(".trang-cot > *").first).to_be_visible()
            expect(p.locator(".nut-i")).to_have_count(1)
            cach = p.evaluate("(q) => { const t = document.querySelector(q).getBoundingClientRect(), i = document.querySelector('.nut-i').getBoundingClientRect(); return [i.left - t.right, Math.abs((i.top + i.bottom - t.top - t.bottom) / 2)]; }", ".dau-trang h1" if rong > 860 else ".tieu-de")
            assert 0 <= cach[0] <= 12 and cach[1] <= 3, (rong, trang, cach)


def test_ctrl_k_go_ten_ung_dung_thi_mo_hop_noi_va_ra_trang_du_an_trang_ung_dung(p):
    for go, ra in (("dự án", "Dự án"), ("kết nối", "Ứng dụng"), ("tài khoản ngoài", "Ứng dụng"), ("tiền", "Chi phí"), ("gmail", "Gmail")):
        p.keyboard.press("Control+k")
        p.get_by_role("combobox", name="Tìm nhanh").fill(go)
        expect(p.locator(".tn-ds").get_by_role("option", name=ra).first).to_be_visible()
        if go != "gmail":
            p.keyboard.press("Escape")
    expect(p.locator(".tn-ds").get_by_role("option").first).to_contain_text("Gmail")
    p.keyboard.press("Enter")
    expect(p.get_by_role("dialog", name="Nối Gmail")).to_be_visible()
    expect(p).to_have_url(re.compile("#/ung-dung$"))


def test_thanh_ben_ghi_model_chi_phi_vua_mot_dong_va_dau_trang_khong_lap_ten(p):
    p.goto("/#/model")
    p.locator(".nut-nguoi").click()
    chu = p.locator('.muc[href="#/model"] span')
    expect(chu).to_have_text("Model, chi phí")
    for co in ("vua", "rat_lon"):
        p.evaluate("(c) => document.documentElement.dataset.co = c", co)
        p.wait_for_timeout(400)  # thanh bên đổi bề rộng trong 0,28 giây
        assert p.locator('.muc[href="#/model"]').evaluate("e => e.scrollWidth <= e.clientWidth"), co
    expect(p.get_by_role("heading", name="Model", exact=True)).to_have_count(0)


def test_so_dem_trong_cong_tac_khong_cao_theo_nhan(p):
    p.set_viewport_size({"width": 390, "height": 844})
    p.goto("/#/cai-dat")
    p.wait_for_load_state("networkidle")  # cài đặt từ máy chủ về thì khối này vẽ lại: đo trên phần tử vừa bị thay thì chiều cao là 0
    nhan = p.locator(".trang-cot .chon-tong label > span").first
    # gắn và đo trong một nhịp: khối Giao diện vẽ lại khi cài đặt từ máy chủ về, đo qua hai lời gọi thì có lúc số đếm vừa gắn đã bị vẽ đè
    truoc, sau, huy = nhan.evaluate("e => { const cao = () => e.getBoundingClientRect().height, truoc = cao(); const huy = e.appendChild(Object.assign(document.createElement('span'), { className: 'huy', textContent: '1' })); return [truoc, cao(), huy.getBoundingClientRect().height]; }")
    assert sau == truoc and 0 < huy < 30


def test_lam_bang_phim_thi_con_tro_khong_roi_ve_dau_trang(p, tam):
    for ten in ("Lau máy", "Gọi thợ", "Mua đá"):
        tam.goi("POST", "/api/cua-toi", loai="viec", ten=ten)
    p.goto("/#/cua-toi")
    p.get_by_role("checkbox", name="Xong: Lau máy").focus()
    p.keyboard.press("Space")
    expect(p.get_by_role("checkbox", name="Xong: Lau máy")).to_have_count(0)
    p.wait_for_function("document.querySelector('.trang-cot').contains(document.activeElement)")
    p.goto("/#/viec")
    p.locator(".the-trang").get_by_role("link", name="Quy trình").press("Enter")
    expect(p.locator(".the-trang [aria-current]")).to_be_focused()  # sang thẻ khác thì con trỏ ở lại hàng thẻ


def test_ctrl_k_tim_ra_khach_chuyen_gia_viec_ghi_chu(p, tam, cuoc_khach):
    cg = tam.goi("POST", "/api/chuyen-gia", ten="Kế toán Mây", mo_ta="Sổ thu chi", vai="Làm từ số trong tệp.")
    v = tam.goi("POST", "/api/viec", ten="Nhắc xả nước máy pha", loi_giao="xả nước", kieu="nhac", lich={"kieu": "ngay", "gio": "21:30"})
    ten = next(c["ten"] for c in tam.goi("GET", "/api/khach/cuoc")["ds"] if c["ma"] == cuoc_khach)
    for go, dong, dia in (("bong lan", ten or "Khách chưa có tên", f"#/khach/{cuoc_khach}"), ("ke toan may", "Kế toán Mây", f"#/tro-chuyen/cg.{cg['ma']}"), ("xa nuoc", "Nhắc xả nước máy pha", f"#/viec/{v['ma']}")):
        p.goto("/#/tro-chuyen")
        p.keyboard.press("Control+k")
        p.get_by_role("combobox", name="Tìm nhanh").fill(go)
        p.locator(".tn-ds").get_by_role("option", name=dong).first.click()
        expect(p).to_have_url(re.compile(re.escape(dia) + "$"))


def test_nguoi_it_quyen_thay_chat_luong_o_the_cua_tri_nho(trinh_duyet, dia_chi, nhi):
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 800}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Nhi", "mat_khau": "mat khau"})
    p = x.new_page()
    p.goto("/#/chat-luong")
    expect(p.locator(".the-trang a")).to_have_text(["Điều đã nhớ", "Bài học", "Chất lượng"])
    expect(p.locator('.muc[href="#/chat-luong"]')).to_have_count(0)
    x.close()


def test_doi_hinh_qua_trung_thi_con_tro_vao_muc_linh_vat(p):
    p.get_by_role("button", name=re.compile("^Tài khoản Tâm")).press("Enter")
    p.get_by_role("link", name="Đổi hình quả trứng").press("Enter")
    expect(p.get_by_role("heading", name="Linh vật")).to_be_focused()


def test_trang_viec_so_chi_nam_o_vien_loc(p):
    p.goto("/#/viec")
    expect(p.locator(".kd-dong button").first).to_be_visible()
    assert p.locator(".bv-phan h2").evaluate_all("(ds) => ds.filter((x) => /\\d/.test(x.textContent)).length") == 0
