"""Câu soạn sẵn cho khách dựa vào Wiki và điều đã dặn Zero: chuyện trong nhà bị lọc trước khi tới tay model, ý đã gạch thì thôi."""
import json
import re

import pytest

from zero import ghi_chu, kho, kiem_khach, tai_lieu
from zero.mang import bot_khach, cong_su

B = "/api/bot-khach"


@pytest.fixture
def tiem(tam, vao):
    """Mỗi bài một tiệm mới có một bot, bảng giá là tài liệu của bot."""
    ten = f"Chủ {kho.ma_moi()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Tiệm Mây")
    k = vao(ten)
    toi = k.goi("GET", "/api/toi")
    k.ma, k.bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"]
    k.goc = kho.thu_muc_tep(k.bo)
    k.cg = cong_su.them(k.bo, "Tư vấn", "Trả lời khách.", "Trả lời ngắn.")
    (k.goc / "gia.md").write_text("| Món | Giá |\n|---|---|\n| Cà phê sữa đá | 29.000đ |\n| Trà đào cam sả | 45.000đ |\n", "utf-8")
    tai_lieu.them(k.bo, k.cg, "gia.md")
    k.bot = k.goi("POST", B, ten="Bé Mây", chuyen_gia=k.cg, dat={"shop": "Tiệm Mây"})["ma"]
    return k


def viet(k, ten: str, chu: str) -> str:
    """Một trang Wiki viết từ bên ngoài, như Obsidian hay lệnh máy của Zero vừa lưu."""
    p = k.goc / "Wiki" / f"{ten}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(chu, "utf-8")
    ghi_chu._soat_luc.pop(k.bo, None)
    return f"Wiki/{ten}.md"


def bot_thay(k, cau: str) -> str:
    """Mọi chữ tới tay model khi bot soạn câu này, đo ở đúng đường của nút Thử bot."""
    ghi_chu._soat_luc.pop(k.bo, None)
    k.goi("POST", f"{B}/{k.bot}/thu", tin=[{"vai": "khach", "chu": cau}])
    ds = [json.loads(d)["vao"] for d in (kho.goc / "phien-gia" / "vao-khach").read_text("utf-8").splitlines()]
    return next(v for v in reversed(ds) if cau in v).split("# Các tin trước đó")[0]


def test_dong_bi_xoa_hay_bi_gach_thi_bot_thoi_dung(tiem):
    viet(tiem, "Giao hàng", "- Giao tới 21 giờ mỗi tối\n- Giao cả Chủ nhật\n- Giao trong 3 km phí 15.000 đ\n")
    hoi = "Giao hàng phí sao, giao tới mấy giờ, Chủ nhật có giao không"
    assert all(x in bot_thay(tiem, hoi) for x in ("15.000", "21 giờ", "Giao cả Chủ nhật"))
    viet(tiem, "Giao hàng", "- ~~Giao cả Chủ nhật~~\n- Giao trong 3 km phí 15.000 đ\n")
    vao = bot_thay(tiem, hoi)
    assert "Giao cả Chủ nhật" not in vao and "21 giờ mỗi" not in vao and "15.000" in vao


def test_giao_ca_thu_muc_wiki_cho_chuyen_gia_thi_chuyen_trong_nha_van_bi_loc(tiem):
    viet(tiem, "Đậu xe", "- Có bãi để xe hơi bên hông\n- Giá vốn giữ xe 5.400 đ\n")
    tai_lieu.them(tiem.bo, tiem.cg, "Wiki")
    vao = bot_thay(tiem, "Đậu xe ở đâu shop")
    assert "bãi để xe hơi" in vao and "5.400" not in vao


def test_ve_mang_chu_chuyen_trong_nha_thi_bi_bo(tiem):
    viet(tiem, "Trà đào", "- Trà đào ngâm từ sáng\n- Giá vốn trà đào 11.400 đ\n")
    vao = bot_thay(tiem, "Trà đào làm sao vậy shop")
    assert "ngâm từ sáng" in vao and "11.400" not in vao


# ---------- điều đã dặn ----------
@pytest.mark.parametrize("loai, chu, thay", [
    ("kinh_doanh", "Hạt A 86.000 đ một ký, anh Lộc giao thứ Năm", False), ("kinh_doanh", "Hạt Robusta 86.000 đ", False), ("kinh_doanh", "gia nhap hat 86.000 d mot ky", False),
    ("kinh_doanh", "Cold brew cam ủ 60 g cà phê với 600 ml nước, 16 giờ", False), ("kinh_doanh", "Phụ cấp ca tối 25.000 đ từ tháng 1", False), ("kinh_doanh", "Hoá đơn điện tháng 11 là 9.860.000 đ", False),
    ("kinh_doanh", "Chuyển khoản cho Lộc trước thứ Năm", False), ("kinh_doanh", "Tuần này bán 1.240 ly", False), ("kinh_doanh", "Từ 05/01/2099 cà phê sữa đá lên 31.000 đ", False), ("kinh_doanh", "Chị Lan còn nợ 2 ly trà đào", False),
    ("kinh_doanh", "Pass wifi quầy là may2026", False), ("kinh_doanh", "Wi-Fi quầy khoá cf-2468-mk", False), ("kinh_doanh", "Wifi cho khách tên May, pass camon2026", True), ("kinh_doanh", "Đang tính mở chi nhánh hai ở quận 7", False), ("san_pham", "86.000 đ một ký, đặt tối thiểu 20 ký", False),
    ("kinh_doanh", "Tiệm mở 6 giờ 30 tới 22 giờ, Chủ nhật đóng lúc 21 giờ", True), ("kinh_doanh", "Giao hàng miễn phí trong 2 km với đơn từ 150.000 đ, xa hơn thu 20.000 đ", True), ("cua_hang", "Số 48 đường Nguyễn Văn Trỗi, 14 bàn trong nhà", True),
    ("kinh_doanh", "Trà đào cam sả cỡ lớn 52.000 đ", True), ("san_pham", "Món bán chạy, giá 39.000 đ", True), ("kinh_doanh", "Đặt bàn từ 8 người thì cọc 200.000 đ", True), ("kinh_doanh", "Có xuất hoá đơn điện tử", True), ("kinh_doanh", "mo cua 7 gio toi 22 gio", True)])
def test_dieu_nao_noi_duoc_voi_khach_de_dien_san_cho_bot_moi(loai, chu, thay):
    """Tạo chatbot điền hộ các ô từ điều đã dặn: chỉ lấy điều rõ là chuyện khách hay hỏi."""
    ten = "" if loai == "kinh_doanh" else "Mục A"
    cau = (c.strip() for c in re.split(r"\.(?=\s+[^\W\d_a-z])|[;\n]", chu))
    assert any(kiem_khach.noi_duoc_voi_khach(f"{ten}: {c}" if ten else c, ["ca phe sua da", "tra dao cam sa"]) for c in cau) is thay


def test_dieu_da_dan_co_chuyen_trong_nha_thi_ve_do_khong_toi_model(tiem):
    tiem.goi("POST", "/api/tri-nho", loai="kinh_doanh", chu="Tiệm mở 7 giờ tới 22 giờ, lương ca tối 25.000 đ một giờ.")
    vao = bot_thay(tiem, "Shop mở mấy giờ")
    assert "7 giờ tới 22 giờ" in vao and "25.000" not in vao


# ---------- chọn đoạn, lời tự giới thiệu ----------
def test_tim_khong_bao_gio_tra_ve_doan_lien_quan_va_trang_ngan_thi_dua_ca_trang(tiem):
    viet(tiem, "Thẻ Mây", "- Tích 1 điểm cho mỗi 10.000 đ\n\n## Đổi điểm\n\n- 50 điểm đổi một bạc xỉu\n\n## Liên quan\n\n- [[Bảng giá bán]], [[Bánh Lò Nhỏ]]\n")
    viet(tiem, "Bảng giá bán", "Bạc xỉu 32.000 đ.\n")
    ghi_chu.dong_bo(tiem.bo, True)
    assert not [d for d in ghi_chu.tim(tiem.bo, "thẻ Mây dùng sao", 9) if d["goc"].startswith("Liên quan")]
    d = next(d for d in bot_khach.nguon_them(tiem.bo, bot_khach.lay(tiem.bo, tiem.bot), tiem.ma, "Thẻ Mây dùng sao shop") if d["loai"] == "wiki" and d["ten"] == "Thẻ Mây")
    assert "Tích 1 điểm" in d["chu"] and "50 điểm đổi" in d["chu"] and "Bánh Lò Nhỏ" not in d["chu"]


@pytest.mark.parametrize("loi, bo_qua", [("Là Trang bên công ty Sao Việt", True), ("Mình là Trang bên công ty Sao Việt", True), ("Em tên Quân, bên Hoa Mai", True), ("Là bên mình có giao không", False), ("Tên bánh này là gì?", False), ("Anh là Bình, giao giúp anh 2 ly", False)])
def test_o_zero_chua_biet_khong_hoi_loi_khach_tu_gioi_thieu(loi, bo_qua):
    kq = {"cau_hoi": [{"hoi": loi, "dap": "", "y": ""}, {"hoi": "có phòng họp không", "dap": "", "y": "phòng họp"}]}
    sot = bot_khach._con_sot(kq, [{"chu": loi}], "Dạ em chào mình ạ")
    assert (loi in sot) is not bo_qua and "có phòng họp không" in sot
