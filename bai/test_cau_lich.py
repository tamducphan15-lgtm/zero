"""Đọc lịch trong câu giao việc: câu có giờ hay lặp lại thì ra đúng lịch, câu không hẹn giờ thì không bịa ra lịch."""
from datetime import datetime

import pytest

from zero import cau_lich

NAY = datetime(2026, 12, 25, 11, 9)  # thứ Sáu


@pytest.mark.parametrize("cau, chu", [
    ("7 giờ tối mỗi ngày viết một câu thơ ngắn", "19:00 mỗi ngày"),
    ("7 gio toi moi ngay viet mot cau tho", "19:00 mỗi ngày"),
    ("7 giờ sáng mỗi ngày báo doanh thu hôm qua", "07:00 mỗi ngày"),
    ("Mỗi sáng tóm tắt email", "08:00 mỗi ngày"),
    ("Mỗi tối lúc 9 giờ rưỡi nhắc tôi khoá cửa", "21:30 mỗi ngày"),
    ("mỗi sáng thứ Hai 8 giờ soát tồn kho", "08:00 thứ Hai mỗi tuần"),
    ("thứ Hai hằng tuần lập báo cáo bán hàng", "08:00 thứ Hai mỗi tuần"),
    ("17h30 thứ 2, 4 và 6 hàng tuần gom số", "17:30 thứ Hai, thứ Tư, thứ Sáu mỗi tuần"),
    ("Mỗi ngày từ thứ Hai tới thứ Sáu lúc 9h xem đơn mới", "09:00 thứ Hai tới thứ Sáu mỗi tuần"),
    ("Ngày 5 hằng tháng lúc 9 giờ sáng nhắc đóng tiền nhà", "09:00 ngày 5 mỗi tháng"),
    ("Cứ 30 phút xem giá một lần", "Cứ 30 phút một lần"),
    ("15 phút nữa kiểm kho", "Một lần, 11:24 thứ Sáu, 25/12/2026"),
    ("1 tiếng rưỡi nữa kiểm kho", "Một lần, 12:39 thứ Sáu, 25/12/2026"),
    ("3 giờ chiều mai lập báo giá", "Một lần, 15:00 thứ Bảy, 26/12/2026"),
    ("Tối nay lúc 8 giờ gom đơn", "Một lần, 20:00 thứ Sáu, 25/12/2026"),
    ("8 giờ sáng thứ Hai soát kho", "Một lần, 08:00 thứ Hai, 28/12/2026"),
    ("9 giờ sáng báo cáo", "Một lần, 09:00 thứ Bảy, 26/12/2026"),  # giờ đó hôm nay qua rồi
    ("Lúc 14:00 ngày 2/1 gửi bảng lương", "Một lần, 14:00 thứ Bảy, 02/01/2027"),
])
def test_cau_co_gio_hay_lap_lai_thi_ra_dung_lich(cau, chu):
    assert cau_lich.doc(cau, NAY)["chu"] == chu


@pytest.mark.parametrize("cau", ["Đọc các tệp trong thư mục Báo giá rồi lập bảng so sánh", "Tóm tắt tin hôm nay", "Báo doanh thu hôm qua", "Soạn kế hoạch cho ngày mai", "Viết bài khuyến mãi 20/10 cho tiệm", "Soạn nội dung cho buổi họp 2 giờ",
                                 "Viết lại bản thứ hai cho gọn", "Tính tiền hàng tồn kho", "Tỉ lệ 1:2 thì pha bao nhiêu nước", "Viết bài về cà phê sáng", "noi Báo giá hộp", ""])
def test_cau_khong_hen_gio_thi_lam_ngay_nhu_cu(cau):
    assert cau_lich.doc(cau, NAY) is None


def test_cau_nho_nhac_thi_la_viec_nhac_va_bo_phan_gio():
    r = cau_lich.doc("15 phút nữa nhắc tôi gọi lại cho kho", NAY)
    assert (r["kieu"], r["loi_giao"]) == ("nhac", "Gọi lại cho kho")
    r = cau_lich.doc("Nhắc tôi 4 giờ chiều gọi ngân hàng", NAY)
    assert (r["kieu"], r["loi_giao"], r["chu"]) == ("nhac", "", "Một lần, 16:00 thứ Sáu, 25/12/2026")  # giờ nằm lẫn trong phần cần nhắc thì giữ nguyên câu
