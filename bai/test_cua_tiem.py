"""Trang Ứng dụng: đồ của tiệm đứng đầu, mỗi cái một dòng, cái hỏng trên cùng kèm nút sửa; hỏng mà việc theo lịch sắp cần thì báo trước một lần; màn chính không có chữ kỹ thuật."""
import asyncio
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import hang_gia
import pytest
from hang_gia import dang_nhap, doc, noi
from playwright.sync_api import expect
from test_theo_lich import DongHo, chuong, gio  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, kho_ung_dung, quyen


@pytest.fixture(scope="module")
def hang():
    hg, may, _ = hang_gia.mo()
    yield hg
    may.should_exit = True


@pytest.fixture(autouse=True)
def _don(tam):
    yield
    for k in tam.goi("GET", "/api/ket-noi"):
        tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _so(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def mo(tam, hang, ten: str, h: str = "hay-tat", dich_vu: str = "") -> dict:
    """Một ứng dụng nối là chạy ngay."""
    k = tam.goi("POST", "/api/ket-noi", dan_vao=f"{hang.goc}/{h}/mcp", ten=ten)
    kho.sua(_so(tam), "ket_noi", k["ma"], dich_vu=dich_vu)
    return k


def het_dang_nhap(tam, hang, k: dict) -> None:
    hang.thu_hoi()
    assert tam.goi("POST", f"/api/ket-noi/{k['ma']}/thu")["trang_thai"] == "dang_nhap"


# ---------- tên việc ----------
@pytest.mark.parametrize("ten,mo_ta,ra", [
    ("tao_don", "Tạo một đơn hàng", "Tạo một đơn hàng"), ("get_fee", "Hỏi giá giao hàng, chưa tạo đơn. Dùng khi khách hỏi phí.", "Hỏi giá giao hàng, chưa tạo đơn"),
    ("list_orders", "List orders with filters and paging. Returns the full record.", "List orders with filters and paging"),  # tiếng Anh thì để nguyên
    ("sync_v2", "\n## Sync API v2.0 to the shop\nMore text", "Sync API v2.0 to the shop"), ("xoa_don", "", "xoa don"), ("x", "Một câu rất dài " * 20, ("Một câu rất dài " * 7)[:92].strip() + "…")])
def test_ten_viec_la_cau_dau_trong_loi_ta(ten, mo_ta, ra):
    chu = quyen.ten_viec(ten, mo_ta)
    assert chu == ra or ra.endswith("…") and chu.endswith("…") and len(chu) <= 100 and ra.startswith(chu[:60])


def test_the_xin_phep_buoc_va_loi_bo_hoi_noi_bang_loi_thuong(tam, hang):
    k = mo(tam, hang, "Kho hàng")
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="hoi")
    ma = tam.gui('goi mcp__kho-hang__tao_don {"khach": "Lan"}')[1]
    the = next(s["the"] for s in tam.nghe(ma, bam=True) if s["kieu"] == "the")
    assert the["nhan"] == "Kho hàng: Tạo một đơn hàng"
    tin = tam.nghe(ma)[-1]["tin"]
    assert tin["buoc"][0]["nhan"] == "Kho hàng: Tạo một đơn hàng" and tin["buoc"][0]["ten"] == "mcp__kho-hang__tao_don"
    assert {c["ten"]: c["viec"] for c in doc(tam, k["ma"])["cong_cu"]} == {"doanh_thu": "Doanh thu của cửa hàng theo ngày", "tao_don": "Tạo một đơn hàng", "xoa_don": "Xoá hẳn một đơn"}


# ---------- hỏng thì nói một câu, một nút ----------
@pytest.mark.parametrize("tt,da_chay,nut", [("dang_nhap", True, "Đăng nhập lại"), ("dang_nhap", False, "Đăng nhập"), ("can_khoa", True, "Nhập lại mã"), ("can_khoa", False, "Nhập mã"), ("loi", True, "Thử lại")])
def test_hong_kieu_nao_nut_do(tam, hang, tt, da_chay, nut):
    k = mo(tam, hang, "Sổ quỹ")
    kho.sua(_so(tam), "ket_noi", k["ma"], trang_thai=tt, loi="mcp.hang.vn báo lỗi 503: upstream", **({} if da_chay else {"liet_ke_luc": ""}))
    h = doc(tam, k["ma"])["hong"]
    assert h["nut"] == nut and h["cau"].endswith(".") and not re.search(r"https?:|\d{3}|mcp|token|API", h["cau"])
    if tt == "dang_nhap":  # đăng nhập còn dùng được, chỉ thiếu quyền cho việc vừa nhờ: không nói là hết đăng nhập
        kho.sua(_so(tam), "ket_noi", k["ma"], loi="Sổ quỹ cần thêm quyền cho việc này.")
        assert doc(tam, k["ma"])["hong"]["sao"] == "thiếu quyền"
    assert tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bat=False)["hong"] is None  # tự tắt thì không phải hỏng


# ---------- việc theo lịch sắp cần ----------
def ngo(tam) -> None:
    from zero.mang import ung_dung_hong
    with ThreadPoolExecutor(1) as l:  # trình duyệt thử giữ sẵn một vòng lặp ở luồng này
        l.submit(asyncio.run, ung_dung_hong.ngo(_so(tam))).result()


def can(tam) -> list[dict]:
    return [c for c in tam.goi("GET", "/api/bang-viec")["can"] if c["kieu"] == "ung_dung"]


def test_het_dang_nhap_ma_sang_mai_can_thi_bao_mot_lan_cho_moi_lan_hong(tam, hang, gio):  # noqa: F811
    k, dau = noi(tam, hang, "KiotViet"), "ung-dung/"
    v = gio.dat("Xem doanh thu hôm qua ở KiotViet", ten="Báo cáo sáng")
    gio.dat("Đọc thư mới", ten="Việc khác")
    ngo(tam)
    assert not can(tam) and not chuong(tam, dau + k["ma"])  # đang tốt thì im
    het_dang_nhap(tam, hang, k)
    for luc in ("2031-03-03T06:01", "2031-03-03T06:20", "2031-03-03T06:59"):
        gio.toi(luc)
        ngo(tam)
    b, = chuong(tam, dau + k["ma"])
    assert (b["tieu_de"], b["loai"], b["ung_dung"]["hong"]["nut"]) == ('KiotViet hết đăng nhập, "Báo cáo sáng" lúc 7:00 thứ Hai sẽ không chạy được', "hong", "Đăng nhập lại")
    c, = can(tam)
    assert c["ten"] == b["tieu_de"] and c["ung_dung"]["ma"] == k["ma"] and tam.goi("GET", "/api/bang-viec/dem")["can"] >= 1
    dang_nhap(tam, k)
    ngo(tam)
    assert not can(tam) and chuong(tam, dau + k["ma"])[0]["loai"] == "da_xong"
    het_dang_nhap(tam, hang, k)  # hỏng lần nữa là chuyện mới
    ngo(tam)
    assert len(chuong(tam, dau + k["ma"])) == 2 and len(can(tam)) == 1
    tam.goi("PATCH", f"/api/viec/{v['ma']}", bat=False)
    assert not can(tam)  # tắt việc thì không ai cần tới nó nữa


def test_chi_bao_khi_viec_that_su_can_va_da_gan_gio(tam, hang, gio):  # noqa: F811
    k = mo(tam, hang, "Sổ kho")
    v = gio.dat("goi mcp__so-kho__doanh_thu {}")
    gio.toi("2031-03-03T07:00")
    gio.cho(v["ma"])
    tam.goi("PATCH", f"/api/viec/{v['ma']}", loi_giao="Báo doanh thu hôm qua", lich={"kieu": "tuan", "thu": [4], "gio": "07:00"})  # lời giao không gọi tên: biết nhờ lần chạy trước
    kho.sua(_so(tam), "ket_noi", k["ma"], trang_thai="can_khoa")
    ngo(tam)
    assert not can(tam)  # tới thứ Sáu mới cần
    gio.toi("2031-03-06T09:00")
    ngo(tam)
    assert can(tam)[0]["ten"] == 'Sổ kho cần nhập lại mã, "Việc thử" lúc 7:00 thứ Sáu sẽ không chạy được'


def test_dut_mang_chap_chon_thi_tu_thu_lai_va_mot_ngay_chi_bao_mot_lan(tam, hang, gio, monkeypatch):  # noqa: F811
    from zero import ket_noi
    monkeypatch.setattr(ket_noi, "NGHI_THU_LAI", 0)
    k = mo(tam, hang, "Kho Mây")
    gio.dat("Xem tồn ở Kho Mây")
    try:
        for con_tat in (True, False, True):
            hang.dang_tat = con_tat
            tam.goi("POST", f"/api/ket-noi/{k['ma']}/thu") if con_tat else None
            ngo(tam)
            assert len(can(tam)) == con_tat and doc(tam, k["ma"])["trang_thai"] == ("loi" if con_tat else "tot")  # nối lại được thì thẻ tự hết, không đợi ai bấm
        assert len(chuong(tam, f"ung-dung/{k['ma']}")) == 1 and "có thể không chạy được" in can(tam)[0]["ten"]
    finally:
        hang.dang_tat = False


# ---------- trên trang ----------
@pytest.fixture
def nam(tam, hang):
    """Năm ứng dụng, KiotViet nối đầu tiên và đã hết đăng nhập."""
    k = noi(tam, hang, "KiotViet")
    cac = {"KiotViet": k, "Kho hàng": mo(tam, hang, "Kho hàng"), "Pancake POS": mo(tam, hang, "Pancake POS", "pos", "pancake-pos"), "ERP": mo(tam, hang, "ERP", "nhieu"),
           "Sổ quỹ": tam.goi("POST", "/api/ket-noi", dan_vao=f'curl "{hang.goc}/api-kho/v1/ton-kho?ma_hang=AO01" -H "X-Kho-Key: khoa-kho-556677"', ten="Sổ quỹ")}
    het_dang_nhap(tam, hang, k)
    for x in cac.values():
        tam.goi("PATCH", f"/api/ket-noi/{x['ma']}/quyen", muc="hoi")
    return cac


def test_cua_tiem_dung_dau_moi_ung_dung_mot_dong_hong_len_tren(p, nam):  # noqa: F811
    p.set_viewport_size({"width": 1280, "height": 800})
    p.goto("/#/ung-dung")
    cua = p.locator("section", has=p.get_by_role("heading", name="Của tiệm"))
    dong = cua.locator("article.ung-dung[data-ma]")
    expect(dong).to_have_count(5)
    assert p.locator(".kd-ds h2").first.inner_text() == "Của tiệm" and dong.first.get_attribute("aria-label") == "KiotViet"
    o = [x.bounding_box() for x in dong.all()]
    assert o[-1]["y"] + o[-1]["height"] - o[0]["y"] <= 400 and all(x["y"] + x["height"] <= 800 for x in o)  # năm cái gọn trong nửa màn, thấy trọn không phải cuộn
    expect(dong.first).to_contain_text("Hãng không nhận lần đăng nhập cũ nữa.")
    expect(dong.first.get_by_role("button", name="Đăng nhập lại", exact=True)).to_be_visible()
    for chu in ("Đang chạy", "Hỏi trước", "Chưa dùng"):
        expect(dong.nth(1)).to_contain_text(chu)
    chu = p.locator(".trang-cot").inner_text()
    assert not re.search(r"127\.0\.0\.1|Client ID|tao[_ ]don|create_order", chu)
    # đi bằng phím: Enter mở, Enter đóng, con trỏ đứng yên trên dòng
    nut = dong.nth(1).get_by_role("button").first
    nut.focus()
    p.keyboard.press("Enter")
    ruot = dong.nth(1)
    expect(ruot.get_by_text("Zero được làm gì")).to_be_visible()
    for ten in ("Thử", "Thêm tài khoản", "Đổi tên, khoá", "Gỡ"):
        expect(ruot.get_by_role("button", name=ten, exact=True)).to_be_visible()
    expect(ruot.get_by_role("switch", name="Bật Kho hàng")).to_be_checked()
    expect(ruot).not_to_contain_text("127.0.0.1")
    ruot.locator("summary", has_text="Làm thay đổi").click()
    expect(ruot.locator(".ds-cong-cu strong", has_text="Tạo một đơn hàng")).to_have_attribute("title", "tao_don")
    ruot.get_by_role("button", name="Đổi tên, khoá").click()
    expect(ruot).to_contain_text("127.0.0.1")
    ruot.get_by_role("button").first.focus()
    p.keyboard.press("Enter")
    expect(ruot.get_by_text("Zero được làm gì")).to_have_count(0)
    expect(ruot.get_by_role("button").first).to_be_focused()


def test_sua_ngay_tren_dong(p, tam, hang, nam):  # noqa: F811
    p.goto("/#/ung-dung")
    k = p.locator(f'.ung-dung[data-ma="{nam["KiotViet"]["ma"]}"]')
    with p.expect_popup() as w:
        k.get_by_role("button", name="Đăng nhập lại").click()
    w.value.get_by_role("link", name="Cho phép Quận 1").click()
    expect(k).to_contain_text("Đang chạy")
    kho.sua(_so(tam), "ket_noi", nam["Sổ quỹ"]["ma"], trang_thai="can_khoa", can_khoa='["X-Kho-Key"]')
    p.reload()
    k = p.locator(f'.ung-dung[data-ma="{nam["Sổ quỹ"]["ma"]}"]')
    k.get_by_role("button", name="Nhập lại mã", exact=True).click()
    expect(k.locator("input[name=X-Kho-Key]")).to_be_focused()  # gõ được ngay


def test_chua_noi_gi_thi_khong_co_muc_cua_tiem_telegram_van_toi_duoc(p):  # noqa: F811
    p.goto("/#/ung-dung")
    p.locator(".kho-muc").first.wait_for()
    expect(p.get_by_role("heading", name="Của tiệm")).to_be_hidden()
    tg = p.get_by_role("button", name=re.compile("^Nhắn với Zero qua Telegram"))
    expect(p.get_by_role("button", name="Nối bot")).to_have_count(0)
    tg.click()
    expect(p.get_by_role("button", name="Nối bot")).to_be_visible()


def test_kenh_khach_nhan_da_noi_la_mot_dong_dan_sang_trang_khach(p, tam):  # noqa: F811
    kho.them(_so(tam), "kh_kenh", ma="k1", loai="messenger", ten="Tiệm Mây", ngoai="1", trang_thai="loi", loi="Mã hết hạn", luc=kho.bay_gio())
    try:
        p.goto("/#/ung-dung")
        cua = p.locator("section", has=p.get_by_role("heading", name="Của tiệm"))
        expect(cua.locator("article").first).to_contain_text("Tiệm Mây đang không nhận được tin khách.")
        cua.get_by_role("link", name=re.compile("^Messenger")).click()
        expect(p).to_have_url(re.compile("#/khach/kenh"))
    finally:
        kho.ghi(_so(tam), "DELETE FROM kh_kenh WHERE ma='k1'")


def test_hop_truoc_khi_noi_co_logo_va_dong_khong_lam_duoc(p):  # noqa: F811
    p.goto("/#/ung-dung")
    for tim, co in (("sepay", "xem số dư"), ("trello", "")):
        p.get_by_role("searchbox", name="Tìm ứng dụng").fill(tim)
        p.locator("button.kho-muc").first.click()
        d = p.locator("dialog.hop")
        expect(d.locator(".hop-dau .hinh-ud")).to_be_visible()
        assert re.search(r"Không làm được\s+(.+)", d.locator("dl").inner_text() + "\nKhông làm được \n")[1].strip() == co if co else "Không làm được" not in d.locator("dl").inner_text()
        p.keyboard.press("Escape")
        expect(d).to_have_count(0)


def test_cau_mau_bam_la_mo_cuoc_moi_co_san_cau_chua_gui(p, tam, hang):  # noqa: F811
    mo(tam, hang, "Pancake POS", "pos", "pancake-pos")
    truoc = len(tam.goi("GET", "/api/hoi-thoai"))
    p.goto("/#/ung-dung")
    p.get_by_role("button", name=re.compile("^Pancake POS, Đang chạy")).click()
    p.get_by_role("button", name="Mặt hàng nào sắp hết?").click()
    expect(p.locator(".soan textarea")).to_have_value("Mặt hàng nào sắp hết?")
    expect(p.locator(".soan textarea")).to_be_focused()
    assert len(tam.goi("GET", "/api/hoi-thoai")) == truoc


def test_don_bot_cong_cu_nam_trong_ba_cham_va_chi_nhac_khi_nhieu(p, tam, hang):  # noqa: F811
    mo(tam, hang, "Kho hàng")
    assert tam.goi("GET", "/api/bo-cong-cu")["nhieu"] is False
    p.goto("/#/ung-dung")
    p.locator(".kho-muc").first.wait_for()
    expect(p.get_by_role("navigation", name="Các phần của Ứng dụng")).to_have_count(0)
    p.get_by_role("button", name="Việc khác ở trang này").click()
    p.get_by_role("menuitem", name="Dọn bớt công cụ").click()
    expect(p.get_by_role("heading", name="Dọn bớt công cụ")).to_be_visible()
    p.get_by_role("link", name="Về Ứng dụng").click()
    expect(p.get_by_role("heading", name="Của tiệm")).to_be_visible()
    mo(tam, hang, "ERP", "nhieu")
    assert tam.goi("GET", "/api/bo-cong-cu")["nhieu"] is True


def test_the_can_anh_chi_va_chuong_sua_duoc_tai_cho(p, tam, hang, gio):  # noqa: F811
    k = noi(tam, hang, "KiotViet")
    gio.dat("Xem doanh thu ở KiotViet", ten="Báo cáo sáng")
    het_dang_nhap(tam, hang, k)
    ngo(tam)
    p.goto("/#/viec")
    the = p.locator(".bv-can", has_text="KiotViet hết đăng nhập")
    expect(the).to_contain_text("Đăng nhập lại trước giờ đó thì việc vẫn chạy như thường.")
    p.get_by_role("button", name=re.compile("^Thông báo")).click()
    expect(p.locator(".chuong-ds li", has_text="KiotViet hết đăng nhập").get_by_role("button", name="Đăng nhập lại")).to_be_visible()
    p.keyboard.press("Escape")
    with p.expect_popup() as w:
        the.get_by_role("button", name="Đăng nhập lại").click()
    w.value.get_by_role("link", name="Cho phép Quận 1").click()
    expect(the).to_have_count(0)
    p.goto("/#/ung-dung/" + k["ma"])  # địa chỉ ở chuông: mở sẵn đúng dòng đó
    expect(p.locator(f'.ung-dung[data-ma="{k["ma"]}"]').get_by_text("Zero được làm gì")).to_be_visible()


# ---------- một giá Zalo OA ----------
def test_goi_zalo_oa_noi_nao_cung_ghi_mot_cau():
    goc, sai, noi_ = Path(kho_ung_dung.__file__).resolve().parent.parent, [], 0
    for t in [*goc.glob("zero/**/*.py"), *goc.glob("web/js/**/*.js")]:
        chu = t.read_text("utf-8")
        noi_ += chu.count("gói Tăng trưởng, 1,4 triệu sáu tháng hoặc 2,5 triệu một năm")
        sai += [f"{t.name}: {m[0]}" for m in re.finditer(r"(?<!\d)(?:1\.400\.000|2\.500\.000)|1,4 triệu(?! sáu tháng hoặc 2,5 triệu một năm)|(?<!hoặc )2,5 triệu", chu)]
    assert not sai and noi_ == 2  # một ở máy chủ, một ở trang
    from zero.mang.kenh_zalo_oa import ZaloOA
    assert all("gói Tăng trưởng, 1,4 triệu sáu tháng hoặc 2,5 triệu một năm" in x for x in (kho_ung_dung.KENH["zalo_oa"][1], ZaloOA.nang, *ZaloOA.can[1:]))
