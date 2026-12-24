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
