"""Câu hỏi hằng ngày: Zero mở sẵn đúng chỗ giữ câu trả lời trước khi hỏi model, và phần chi tiết của câu trả lời dài thì gập."""
import json
import os
from datetime import datetime

import pytest
from playwright.sync_api import expect
from test_khach import ban, cuoc, fb, hang, nao  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, kiem, tra_truoc
from zero.mang import cong_su

NAY = datetime(2027, 1, 1, 9)


@pytest.fixture
def goc(tmp_path):
    for i, t in enumerate(["Kế toán/Doanh thu tháng 12.csv", "Kế toán/Doanh thu tháng 11.csv", "Kế toán/Công nợ quý 4.csv", "Thực đơn/Bảng giá.csv", "Thực đơn/Bảng giá cũ.csv", "Nháp/Bảng giá Tết.csv", "Nhân sự/Bảng lương.csv"]):
        (tmp_path / t).parent.mkdir(exist_ok=True)
        (tmp_path / t).write_text("a,b\n1,2\n", "utf-8")
        os.utime(tmp_path / t, (1_700_000_000 + i, 1_700_000_000 + i))
    return tmp_path


@pytest.mark.parametrize("cau, mo", [
    ("Hôm qua bán được bao nhiêu?", ["Kế toán/Doanh thu tháng 12.csv"]),  # hôm nay mùng một: hôm qua là tháng trước
    ("hom qua ban duoc bao nhieu", ["Kế toán/Doanh thu tháng 12.csv"]),
    ("Doanh thu tháng 11 thế nào", ["Kế toán/Doanh thu tháng 11.csv"]),
    ("Hôm nay bán được bao nhiêu?", []),  # chưa có tệp tháng 1: đừng đưa số tháng khác
    ("Còn nợ ai?", ["Kế toán/Công nợ quý 4.csv"]),
    ("Muối Mây giá bao nhiêu?", ["Thực đơn/Bảng giá.csv"]),  # tệp mới hơn mà tên ghi cũ, nháp thì không phải bản đang dùng
    ("Khách nào đang đợi?", ["xem_khach"]),
    ("khach nao dang doi", ["xem_khach"]),
    ("Sáng mai có đơn nào phải giao?", ["xem_don"]),
    ("Hôm nay tôi có gì?", ["viec_cua_toi"]),
    ("hom nay toi co gi", ["viec_cua_toi"]),
    ("Bạn khoẻ không, nó bị sao vậy?", []),
    ("Hoá đơn điện tháng này bao nhiêu", []),
    ("Đánh giá của khách tuần rồi có gì", []),
    ("Viết bài đăng cho Muối Mây", []),
    ("Hôm qua bán được bao nhiêu? " + "Rồi viết giúp một bản kế hoạch dài cho cả năm tới. " * 4, []),
])
def test_cau_nao_mo_cho_nao(goc, cau, mo):
    assert [a.get("tep") or ten for ten, a in tra_truoc.can_mo(cau, goc, NAY)] == mo


def test_hai_tep_ngang_nhau_thi_khong_chon_ho(goc):
    """Doanh thu của hai quán: mở một tệp rồi trả lời là thiếu một quán mà nghe rất chắc."""
    (goc / "Kế toán" / "Doanh thu tháng 12 quán Hồ Tây.csv").write_text("a,b\n1,2\n", "utf-8")
    assert not list(tra_truoc.can_mo("Hôm qua bán được bao nhiêu?", goc, NAY)) and len(tra_truoc.ten_gan("Doanh thu tháng 12 bao nhiêu?", goc)) == 3


def test_cau_khong_khop_thi_chi_cho_biet_ten_tep_gan(goc):
    assert tra_truoc.ten_gan("Lương của Vy tháng 12 bao nhiêu?", goc) == ["Nhân sự/Bảng lương.csv"]
    assert tra_truoc.ten_gan("Chào em", goc) == [] == tra_truoc.ten_gan("Viết bài về bảng lương", goc)


def test_model_nhan_san_so_va_nguoi_dung_thay_buoc_da_doc(tam):
    tep = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "Sổ công nợ.csv"
    tep.write_text("Nhà,Còn nợ\nTín Phát,4840000\n", "utf-8")
    try:
        ht, ma = tam.gui("Tệp nào ghi còn nợ Tín Phát bao nhiêu?")
        sk = tam.nghe(ma)
        buoc, = [s["buoc"] for s in sk if s["kieu"] == "buoc" and s["buoc"]["trang_thai"] == "xong"]
        assert buoc["nhan"] == "Đọc Sổ công nợ.csv" and "4840000" in buoc["ket_qua"].replace(".", "")
        assert next(i for i, s in enumerate(sk) if s["kieu"] == "buoc") < next(i for i, s in enumerate(sk) if s["kieu"] == "chu")
        assert "4840000" in tam.hoi("nhac lai", ht)["chu"].replace(".", "")  # model giả kể lại đúng thứ nó đã nhận
        assert not tam.hoi("Chào em")["buoc"]
    finally:
        tep.unlink()


def test_tep_hong_thi_hoi_model_nhu_thuong(tam):
    tep = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "Doanh thu.xlsx"
    tep.write_bytes(b"khong phai excel")
    try:
        t = tam.hoi("Doanh thu tháng này bao nhiêu?")
        assert t["trang_thai"] == "xong" and not t["buoc"] and t["chu"]
    finally:
        tep.unlink()


def test_do_ten_tep_lau_qua_thi_bo_chu_khong_bat_nguoi_dung_doi(goc, monkeypatch):
    monkeypatch.setattr(tra_truoc, "QUET", -1)
    assert not list(tra_truoc.can_mo("Còn nợ ai?", goc, NAY)) and not tra_truoc.ten_gan("Lương của Vy bao nhiêu?", goc)
    assert list(tra_truoc.can_mo("Khách nào đang đợi, còn nợ ai?", goc, NAY)) == [("xem_khach", {"loc": "cho"})]


def test_phong_nhieu_nguoi_thi_khong_mo_so_rieng(tam):
    b = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    phong = tam.goi("POST", "/api/team", ten="Thử sổ riêng", muc_dich="Thử.", chuyen_gia=[cong_su.them(b, "Kế toán", "Xem sổ.", "Ngắn.")])["ma"]
    hoi = lambda: tam.nghe(tam.goi("POST", f"/api/hoi-thoai/{phong}/tin", chu="Hôm nay tôi có gì?")["tin_zero"]["ma"])[-1]["tin"]["buoc"]  # noqa: E731
    assert [x["nhan"] for x in hoi()] == ["Xem sổ của bạn"]  # chỉ mình anh trong phòng
    kho.them(b, "phong_nguoi", phong=phong, nguoi="nguoi-khac", luc=kho.bay_gio())
    assert not hoi()


def test_xem_khach_dang_cho_co_san_tin_va_don(tam, fb, hang, nao):  # noqa: F811
    for chu in ("Lấy 2 trà đào", "Giao 5 Hàng Bông nha", "Có xuất hoá đơn không shop?"):
        ban(fb, hang.tin_messenger("psid901", chu))
    c = kho.mot(nao, "SELECT ma, khach, kenh FROM kh_cuoc WHERE ma=?", cuoc(tam, "xuất hoá đơn")["ma"])
    kho.sua(nao, "kh_khach", c["khach"], ten="Lan Chi")
    kho.them(nao, "dk_don", ma="tt1", so=901, kieu="don", cuoc=c["ma"], khach=c["khach"], kenh=c["kenh"], luc=kho.bay_gio(),
             nd=json.dumps({"mon": [{"ten": "Trà đào", "sl": 2, "gia": 45000, "ghi": ""}], "luc": "9 giờ sáng mai", "ten": "Lan Chi", "dien_thoai": "", "dia_chi": "5 Hàng Bông", "ghi": "", "phi": 0}, ensure_ascii=False))
    try:
        chu = tam.hoi('zero xem_khach {"loc": "cho", "tim": "Lan Chi"}')["chu"]
        assert "Lấy 2 trà đào" in chu and "Có xuất hoá đơn không shop?" in chu and "Đơn 901, CHƯA ai xác nhận" in chu
        dong, = [d for d in tam.hoi("zero xem_don {}")["chu"].splitlines() if "Đơn 901" in d]
        assert "Lan Chi" in dong and "Hẹn: 9 giờ sáng mai" in dong and "Điện thoại: chưa có" in dong and "5 Hàng Bông" in dong
    finally:
        kho.ghi(nao, "DELETE FROM dk_don WHERE ma='tt1'")


def test_da_xem_so_cua_toi_thi_khong_phai_la_chua_tra(tmp_path):
    buoc = [{"ma": "1", "ten": "mcp__zero__viec_cua_toi", "nhan": "", "tham_so": {"lam": "xem"}, "ket_qua": "Sổ đang trống.", "trang_thai": "xong"}]
    assert not list(kiem.khong_tim(kiem.LuotXong("Hôm nay tôi có lịch gì?", "Zero không thấy lịch nào hôm nay.", buoc, tmp_path)))
    buoc[0]["tham_so"] = {"lam": "them", "ten": "x"}
    assert list(kiem.khong_tim(kiem.LuotXong("Hôm nay tôi có lịch gì?", "Zero không thấy lịch nào hôm nay.", buoc, tmp_path)))


BAI = "**6 khách đang đợi.**\n\n## Xem thêm\n\n| Khách | Đợi |\n|---|---|\n| Phúc | 7 giờ |\n\nNgọc hỏi giá trà đào."


def test_phan_xem_them_gap_lai_va_chep_van_du(p, tam):  # noqa: F811
    ht, ma = tam.gui("khoi " + json.dumps(BAI))
    tam.nghe(ma)
    p.context.grant_permissions(["clipboard-read", "clipboard-write"])
    p.goto("/#/tro-chuyen/" + ht)
    bai = p.locator(".zero .van-ban")
    expect(bai).to_contain_text("6 khách đang đợi.")
    expect(bai.get_by_text("Ngọc hỏi giá trà đào.")).to_be_hidden()
    p.locator(".zero").hover()
    p.locator(".zero .nut-chep").first.click()
    expect(p.locator(".zero .nut-chep").first).to_have_attribute("data-chep", "1")
    assert "Ngọc hỏi giá trà đào." in p.evaluate("navigator.clipboard.readText()")
    nut = bai.locator("summary", has_text="Xem thêm")
    nut.focus()
    p.keyboard.press("Enter")
    expect(bai.get_by_text("Ngọc hỏi giá trà đào.")).to_be_visible()
    expect(bai.locator("table")).to_be_visible()
    expect(bai.get_by_role("heading", name="Xem thêm")).to_have_count(0)
