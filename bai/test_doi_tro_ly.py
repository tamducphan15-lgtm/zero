"""Chỗ đổi trợ lý ở đầu thanh bên: tạo bằng một câu, mỗi trợ lý một chỗ riêng, chữ gõ dở ở lại, việc chờ hiện thành số, trợ lý trả lời khách có hàng trang riêng."""
import re

import pytest
from playwright.sync_api import expect
from test_khung_nhin import trang_cua
from test_trang import doi_tro_ly, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import thu_muc


def tao(k, ten: str, **them) -> str:
    return k.goi("POST", "/api/tro-ly", ten=ten, **them)["ma"]


@pytest.fixture
def an(tam, vao):
    ten = f"An {kho.ma_moi()}"
    ma = tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau")["ma"]
    k = vao(ten)
    k.ma, k.ten = ma, ten
    return k


def test_ai_cung_tao_duoc_tro_ly_va_chon_nguoi_dung_chung(an, nhi):
    ma_nhi = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    ma = tao(an, "Kế toán", viec="Theo dõi [công nợ] khách sỉ", cac_nguoi=[ma_nhi], hinh="meo", mau="bien")
    b = next(b for b in nhi.goi("GET", "/api/toi")["bo_nao"] if b["ma"] == ma)
    assert (b["ten"], b["loai"], b["hinh"], b["mau"], b["quan_ly"]) == ("Kế toán", "nha", "meo", "bien", False) and set(b["ai"]) == {an.ten, "Nhi"}
    assert "- Việc của trợ lý này: Theo dõi công nợ khách sỉ" in (thu_muc.nha(ma) / "cong-viec" / "QUY-DINH.md").read_text("utf-8")
    assert an.goi("GET", "/api/toi")["bo_nao"][0]["ten"] == "Của tôi"
    an.goi("POST", "/api/tro-ly", ma=400, ten="x", loai="la")
    an.goi("POST", "/api/tro-ly", ma=404, ten="x", cac_nguoi=["khongco"])


def test_tao_bang_mot_cau_thi_vao_thang_tro_ly_moi(trinh_duyet, dia_chi, an, tmp_path):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, an.ten)
    nut = t.locator(".nut-tl")
    expect(nut).to_have_text("Của tôi")  # một trợ lý thì chỉ có tên
    nut.click()
    expect(t.locator(".tl-dong")).to_have_count(0)
    t.get_by_role("button", name="Tạo trợ lý").click()
    hop = t.get_by_role("dialog", name="Tạo trợ lý")
    hop.get_by_role("button", name="Tạo trợ lý").click()
    expect(hop).to_be_visible()  # câu đầu còn trống
    hop.get_by_label("Làm gì?").fill("theo dõi công nợ khách sỉ ở chợ Tân Bình hằng tuần")
    expect(hop).to_contain_text("Chỉ mình anh chị.")
    expect(hop.get_by_role("button", name="Làm ở Của tôi")).to_be_visible()
    (tmp_path / "nợ.txt").write_text("Chị Hà 2 triệu", "utf-8")
    hop.locator("input[type=file]").first.set_input_files(tmp_path / "nợ.txt")
    expect(hop).to_contain_text("1 tệp")
    expect(hop.get_by_role("button", name="Làm ở Của tôi")).to_be_hidden()  # có tài liệu riêng thì không gợi ý làm chung nữa
    hop.get_by_role("button", name="Tạo trợ lý").click()
    expect(hop).to_have_count(0)
    expect(nut.locator("strong")).to_have_text("Theo dõi công nợ khách sỉ ở chợ Tân Bình")
    expect(t.locator(".bao-noi")).to_contain_text("Đã đưa 1 tệp")
    moi = an.goi("GET", "/api/toi")["bo_nao"]
    assert [b["ten"] for b in moi] == ["Của tôi", "Theo dõi công nợ khách sỉ ở chợ Tân Bình"]
    ten = [[x["duong"] for x in an.http.get("/api/tep/tim?q=nợ", headers={"x-bo-nao": b["ma"]}).json()["thay"]] for b in moi]
    assert ten == [[], ["nợ.txt"]]
    t.context.close()


def test_cung_nguoi_thi_moi_lam_o_tro_ly_dang_co_cau_da_go_di_theo(trinh_duyet, dia_chi, an):  # noqa: F811
    t = trang_cua(trinh_duyet, dia_chi, an.ten)
    t.locator(".nut-tl").click()
    t.get_by_role("button", name="Tạo trợ lý").click()
    t.get_by_label("Làm gì?").fill("soạn thư mời")
    t.get_by_role("button", name="Làm ở Của tôi").click()
    expect(t.locator(".soan textarea")).to_have_value("soạn thư mời")
    assert len(an.goi("GET", "/api/toi")["bo_nao"]) == 1
    t.context.close()


def test_chu_go_do_o_lai_tro_ly_cu_quay_ve_dung_cuoc_dang_mo(trinh_duyet, dia_chi, an):  # noqa: F811
    tao(an, "Kho")
    ht, tin = an.gui("noi Xong.")
    an.nghe(tin)
    t = trang_cua(trinh_duyet, dia_chi, an.ten)
    t.goto(f"/#/tro-chuyen/{ht}")
    expect(t.locator(".tin").first).to_be_visible()
    o = t.locator(".soan textarea")
    o.fill("giá vốn áo polo 90 nghìn")
    doi_tro_ly(t, "Kho")
    expect(t.locator(".nut-tl strong")).to_have_text("Kho")
    expect(t).to_have_url(re.compile("#/tro-chuyen$"))
    expect(o).to_have_value("")
    doi_tro_ly(t, "Của tôi")
    expect(t).to_have_url(re.compile(f"#/tro-chuyen/{ht}$"))
    expect(o).to_have_value("giá vốn áo polo 90 nghìn")
    t.context.close()


def test_viec_cho_o_tro_ly_khac_hien_thanh_so(trinh_duyet, dia_chi, an, tam):  # noqa: F811
    kho_ = tao(an, "Kho")
    for ma, nguoi in (("the1", an.ma), ("the2", an.ma), ("cua-ai", tam.goi("GET", "/api/toi")["nguoi"]["ma"])):
        kho.them(kho_, "hoi_thoai", ma=ma, nguoi=nguoi, ten="Gửi thư", luc=kho.bay_gio())
        kho.them(kho_, "the", ma=ma, tin="x", hoi_thoai=ma, nhan="Gửi", cong_cu="gui", tham_so="{}", trang_thai="cho", luc=kho.bay_gio())
    t = trang_cua(trinh_duyet, dia_chi, an.ten)
    expect(t.locator(".nut-tl .tl-so")).to_have_text("2")  # chỉ đếm việc chờ đúng người này
    t.locator(".nut-tl").click()
    dong = t.locator(".tl-dong")
    expect(dong.filter(has_text="Kho")).to_contain_text("2 việc đang chờ")
    expect(dong.filter(has_text="Của tôi")).not_to_contain_text("việc đang chờ")
    t.context.close()


@pytest.mark.parametrize("rong", [1280, 390])
def test_tro_ly_tra_loi_khach_co_hang_trang_rieng_va_nhan_ro(trinh_duyet, dia_chi, an, rong):  # noqa: F811
    tao(an, "Chăm khách", loai="khach")
    t = trang_cua(trinh_duyet, dia_chi, an.ten, rong, 844)
    mo = lambda: rong < 860 and t.get_by_role("button", name=re.compile("^Mở danh sách")).click()  # noqa: E731
    mo()
    expect(t.locator(".cac-muc > .muc:visible")).to_have_text(["Trò chuyện", "Việc", "Tài liệu", "Đã gửi"])
    t.locator(".nut-tl").click()
    expect(t.locator(".tl-dong").filter(has_text="Chăm khách")).to_contain_text("Trả lời khách")
    t.locator(".tl-dong").filter(has_text="Chăm khách").click()
    expect(t).to_have_url(re.compile("#/khach$"))
    mo()
    expect(t.locator(".cac-muc > .muc:visible")).to_have_text(["Khách", "Đơn", "Tài liệu", "Đã gửi"])
    expect(t.locator(".nut-tl")).to_contain_text("Trả lời khách")
    t.get_by_role("link", name="Đơn", exact=True).click()
    expect(t.locator(".cac-muc > [aria-current]")).to_have_text("Đơn")
    mo()
    t.get_by_role("link", name="Dặn trợ lý này").click()
    expect(t.locator(".soan-nhan")).to_contain_text("khách không thấy")
    assert t.evaluate("document.documentElement.scrollWidth") <= rong
    t.context.close()


def test_trang_tro_ly_them_nguoi_noi_truoc_ho_thay_gi_doi_ten_va_xoa_lay_lai(trinh_duyet, dia_chi, an, nhi):  # noqa: F811
    ma = tao(an, "Kho hàng")
    (thu_muc.nha(ma) / "cong-viec" / "tồn.txt").write_text("40 áo", "utf-8")
    for ten, chi in (("KiotViet", 0), ("Sổ lương", 1)):
        kho.them(ma, "ket_noi", ma=ten, ten=ten, kieu="http", dia_chi="http://127.0.0.1:9", dong_lenh="", trang_thai="tot", chi_dinh=chi, luc=kho.bay_gio())
    t = trang_cua(trinh_duyet, dia_chi, an.ten)
    doi_tro_ly(t, "Kho hàng")
    t.locator(".nut-tl").click()
    t.get_by_role("link", name="Trang của trợ lý này").click()
    trang = t.locator(".trang-cot")
    expect(trang.locator(".tl-ten h2")).to_have_text("Kho hàng")
    trang.get_by_role("button", name="Thêm người").click()
    hop = t.get_by_role("dialog", name="Thêm người")
    hop.get_by_label("Ai?").select_option(label="Nhi")
    expect(hop).to_contain_text(re.compile(r"Nhi sẽ thấy \d+ tài liệu và mọi quy định ở đây, và dùng được KiotViet đã nối\."))  # ứng dụng chỉ mở cho vài người thì không kể
    expect(hop).to_contain_text("Nhi không thấy trò chuyện riêng của anh chị.")
    hop.get_by_role("button", name="Thêm", exact=True).click()
    expect(trang.get_by_role("region", name="Ai dùng được")).to_contain_text("Nhi")
    expect(t.locator(".nut-tl")).to_contain_text("Cùng Nhi")
    assert ma in [b["ma"] for b in nhi.goi("GET", "/api/toi")["bo_nao"]]
    nhi.goi("PATCH", f"/api/tro-ly/{ma}", ma=403, ten="Lén")  # dùng chung không phải là quản lý
    trang.get_by_role("button", name="Bỏ Nhi").click()
    t.get_by_role("dialog").get_by_role("button", name="Bỏ", exact=True).click()
    expect(t.locator(".nut-tl")).to_contain_text("Chỉ mình anh chị")
    assert ma not in [b["ma"] for b in nhi.goi("GET", "/api/toi")["bo_nao"]]
    trang.get_by_role("button", name="Đổi tên").click()
    t.get_by_role("dialog").get_by_label("Tên").fill("Kho chính")
    t.get_by_role("dialog").get_by_role("button", name="Lưu").click()
    expect(t.locator(".nut-tl strong")).to_have_text("Kho chính")
    trang.get_by_role("button", name="Xoá", exact=True).click()
    t.get_by_role("dialog").get_by_role("button", name="Xoá").click()
    expect(t.locator(".nut-tl strong")).to_have_text("Của tôi")
    expect(trang).to_contain_text("Bỏ hẳn ngày")
    trang.get_by_role("button", name="Lấy lại Kho chính").click()
    expect(trang.get_by_role("region", name="Thùng rác")).to_have_count(0)
    assert [b["ten"] for b in an.goi("GET", "/api/toi")["bo_nao"]] == ["Của tôi", "Kho chính"]
    t.context.close()
