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


# Câu tự nghĩ ra để thử, chia đều bốn loại. NAY là 11:09 thứ Sáu 25/12/2026
MOT_LAN = [
    ("chiều mai 3 rưỡi nhắc tôi tưới cây", "15:30 thứ Bảy, 26/12/2026"),
    ("3 giờ kém 15 chiều mai nhắc mình đón con", "14:45 thứ Bảy, 26/12/2026"),
    ("Nhắc tôi gọi cho kho lúc 3h kém 10 chiều nay", "14:50 thứ Sáu, 25/12/2026"),
    ("tối nay 7g30 nhắc anh gọi về nhà", "19:30 thứ Sáu, 25/12/2026"),
    ("Chủ nhật này 9h sáng nhắc tôi cúng giỗ", "09:00 Chủ nhật, 27/12/2026"),
    ("ngày 5 tháng 1 lúc 8 giờ sáng gửi bảng lương cho kế toán", "08:00 thứ Ba, 05/01/2027"),
    ("8 giờ sáng ngày 28 nhắc tôi đóng tiền điện", "08:00 thứ Hai, 28/12/2026"),
    ("Mai nhắc tôi gọi thợ sửa máy lạnh lúc 10h", "10:00 thứ Bảy, 26/12/2026"),
    ("Gửi báo cáo tồn kho cho chị Lan lúc 5 giờ chiều nay", "17:00 thứ Sáu, 25/12/2026"),
    ("Viết bài khuyến mãi rồi đăng lúc 8 giờ tối nay", "20:00 thứ Sáu, 25/12/2026"),
    ("thứ Ba tuần sau 14h30 nhắc tôi họp với bên in", "14:30 thứ Ba, 29/12/2026"),
    ("chieu mai 3 ruoi nhac toi tuoi cay", "15:30 thứ Bảy, 26/12/2026"),
    ("bảy giờ tối nay nhắc tôi uống thuốc", "19:00 thứ Sáu, 25/12/2026"),
    ("9 giờ tối nhắc tôi gọi Mai", "21:00 thứ Sáu, 25/12/2026"),
    ("1 giờ trưa nhắc tôi nghỉ", "13:00 thứ Sáu, 25/12/2026"),
]
LAP = [
    ("thứ 2, 4, 6 lúc 6h30 nhắc tôi đi bơi", "06:30 thứ Hai, thứ Tư, thứ Sáu mỗi tuần"),
    ("6h30 sáng thứ 3, 5, 7 nhắc tôi tập gym", "06:30 thứ Ba, thứ Năm, thứ Bảy mỗi tuần"),
    ("thứ hai và thứ năm 9 giờ sáng gom đơn nợ", "09:00 thứ Hai, thứ Năm mỗi tuần"),
    ("T2 T4 T6 17h kiểm kho", "17:00 thứ Hai, thứ Tư, thứ Sáu mỗi tuần"),
    ("thứ 2, 4 giờ chiều nhắc tôi nộp báo cáo", "Một lần, 16:00 thứ Hai, 28/12/2026"),  # số 4 là giờ, không phải thứ Tư
    ("Mỗi cuối tuần lúc 8 giờ sáng dọn thư mục tải về", "08:00 thứ Bảy, Chủ nhật mỗi tuần"),
    ("mỗi ngày trừ chủ nhật 7h sáng báo doanh thu", "07:00 thứ Hai tới thứ Bảy mỗi tuần"),
    ("Nhắc tôi uống thuốc lúc 8 giờ tối mỗi ngày", "20:00 mỗi ngày"),
    ("mỗi ngày nhắc tôi uống nước lúc 3 rưỡi chiều", "15:30 mỗi ngày"),
    ("Tối nào cũng nhắc tôi khoá cửa lúc 10 giờ", "22:00 mỗi ngày"),
    ("Tổng hợp email mỗi sáng", "08:00 mỗi ngày"),
    ("cuối tháng nào cũng nhắc tôi chốt sổ lúc 5 giờ chiều", None),  # "cuối tháng nào cũng" chưa đọc được, không đoán
    ("Mùng 10 hàng tháng 9h sáng nhắc tôi đóng tiền thuê nhà", "09:00 ngày 10 mỗi tháng"),
    ("Cuối mỗi tháng lập bảng lương", None),
    ("cuối tháng hàng tháng 17h chốt sổ", "17:00 ngày 31 mỗi tháng, tháng không có ngày đó thì ngày cuối tháng"),
    ("mỗi tháng vào ngày 15 gửi báo cáo thuế", "08:00 ngày 15 mỗi tháng"),
    ("Cứ 2 tiếng kiểm hộp thư một lần", "Cứ 2 giờ một lần"),
    ("mỗi nửa tiếng xem đơn mới", "Cứ 30 phút một lần"),
    ("Cứ 8 giờ tối là nhắc tôi học bài", "20:00 mỗi ngày"),
    ("các ngày thứ 3 và thứ 6 lúc 10h đăng bài", "10:00 thứ Ba, thứ Sáu mỗi tuần"),
    ("Mỗi giờ kiểm trang web còn chạy không", "Cứ 1 giờ một lần"),
]
SAU_QUANG = [
    ("2 phút nữa nhắc tôi tắt bếp", "11:11 thứ Sáu, 25/12/2026"),
    ("nửa tiếng nữa nhắc tôi gọi lại cho khách", "11:39 thứ Sáu, 25/12/2026"),
    ("Nhắc tôi lấy đồ giặt sau 45 phút", "11:54 thứ Sáu, 25/12/2026"),
    ("sau 2 tiếng nữa kiểm lại đơn", "13:09 thứ Sáu, 25/12/2026"),
    ("hai tiếng nữa nhắc mình đón bé", "13:09 thứ Sáu, 25/12/2026"),
    ("mười lăm phút nữa nhắc tôi họp", "11:24 thứ Sáu, 25/12/2026"),
    ("3 ngày nữa nhắc tôi gia hạn tên miền", "08:00 thứ Hai, 28/12/2026"),
    ("2 tuần nữa lúc 9 giờ sáng nhắc tôi khám răng", "09:00 thứ Sáu, 08/01/2027"),
    ("1 tiếng 30 phút nữa nhắc tôi ra sân bay", "12:39 thứ Sáu, 25/12/2026"),
    ("nhac toi goi khach sau 20 phut nua", "11:29 thứ Sáu, 25/12/2026"),
    ("Gửi lại báo giá cho anh Ba sau 1 tiếng nữa", "12:09 thứ Sáu, 25/12/2026"),
]
KHONG_HEN = [
    "Tính nhẩm: xe chạy 3 giờ, mỗi giờ 40 km thì được bao nhiêu km", "Viết lời chào cho tiệm mở cửa từ 7 giờ sáng đến 9 giờ tối", "Viết một câu thơ về lúc 5 giờ chiều tan tầm",
    "xe chạy 3 giờ, mỗi giờ 40 km, hỏi đi được bao xa", "Viết thông báo tiệm nghỉ lúc 5 giờ chiều mai", "Soạn tin mời họp 3 giờ chiều thứ Hai cho nhân viên", "Báo cáo bán hàng tháng này", "Liệt kê đơn hàng ngày mai cần giao",
    "Tìm quán ăn mở cửa lúc 10 giờ đêm", "8 giờ sáng ở Hà Nội là mấy giờ ở Tokyo?", "Mỗi ngày bán 40 ly thì một tháng bán bao nhiêu ly", "Mỗi ngày uống 2 lít nước có tốt không", "Viết bài về thói quen uống cà phê mỗi sáng",
    "Tính lương cho người làm 8 giờ mỗi ngày, 25 nghìn một giờ", "Dịch câu này: mỗi sáng 8 giờ chúng tôi mở cửa", 'Dịch sang tiếng Anh "7 giờ tối mỗi ngày họp"', "Xếp lịch cho ca 6h-14h và ca 14h-22h", "Soạn nội quy: đi làm trước 8 giờ sáng",
    "Tiệm mở cửa 7 giờ sáng mỗi ngày, viết giúp tôi câu giới thiệu", "Tóm tắt cuộc họp lúc 3 giờ chiều hôm qua", "Lập kế hoạch tập thể dục mỗi sáng 6 giờ cho người mới", "Hướng dẫn luộc trứng lòng đào sau 6 phút", "2 tuần nữa khai trương, soạn kế hoạch quảng cáo",
    "7 giờ tối mai tôi có hẹn, chọn giúp quán ăn", "Vẽ biểu đồ doanh thu mỗi ngày trong tháng 12", "Đặt tên cho quán cà phê mở lúc 6 giờ sáng", "Viết kịch bản video 3 phút về bánh mì sáng", "Giải thích vì sao 12 giờ trưa nắng nhất",
    "Đặt bàn cho 4 người lúc 7 giờ tối nay", "Tìm chuyến bay lúc 6 giờ sáng mai", "Một ngày có 24 giờ, ngủ 8 giờ thì còn mấy giờ", "Mỗi giờ học sinh làm 3 bài", "10 phút nữa tôi họp, tóm tắt nhanh tài liệu này", "Soạn hợp đồng thuê nhà trả tiền ngày 5 hằng tháng",
]
# Có ý hẹn nhưng lịch không đặt được đúng như câu nói: không mời, để người tự chọn giờ
CHUA_DAT_DUOC = ["7h sáng và 7h tối mỗi ngày nhắc tôi uống thuốc", "Mỗi 2 ngày nhắc tôi tưới cây", "Nhắc tôi uống thuốc 3 lần một ngày", "Nhắc tôi trước cuộc họp 15 phút", "Nhắc tôi nộp báo cáo trước 5 giờ chiều mai", "8 giờ sáng nay nhắc tôi gọi khách",
                 "Mỗi ngày từ 8h đến 17h cứ 30 phút kiểm đơn", "Huỷ lịch nhắc 7 giờ tối", "12 giờ đêm mai nhắc tôi tắt máy bơm", "thứ 2 hoặc thứ 3 lúc 9h nhắc tôi đi ngân hàng", "Thứ 2, 4 tuần này 9h nhắc tôi gọi thợ", "mỗi 2 phút kiểm trang web",
                 "1 tiếng nữa nhắc tôi, 2 tiếng nữa nhắc lại", "mùng 3 tết nhắc tôi chúc ông bà", "Mỗi sáng nhắc tôi chuẩn bị cuộc họp 3 giờ chiều"]


@pytest.mark.parametrize("cau, chu", [(c, "Một lần, " + chu) for c, chu in MOT_LAN + SAU_QUANG] + LAP)
def test_hen_mot_lan_lap_lai_hay_sau_mot_quang(cau, chu):
    r = cau_lich.doc(cau, NAY)
    assert (r and r["chu"]) == chu


@pytest.mark.parametrize("cau", KHONG_HEN + CHUA_DAT_DUOC)
def test_co_gio_ma_khong_phai_hen_thi_khong_moi_dat_lich(cau):
    assert cau_lich.doc(cau, NAY) is None


@pytest.mark.parametrize("cau, co", [("Viết lời chào cho tiệm mở cửa từ 7 giờ sáng đến 9 giờ tối", True), ("Mỗi 2 ngày nhắc tôi tưới cây", True), ("Tóm tắt tin hôm nay", False), ("Đọc tệp báo giá", False)])
def test_cau_co_gio_ma_con_ngo_thi_trang_biet_de_mach_nut_dat_theo_gio(cau, co):
    assert cau_lich.co_gio(cau) is co


def test_cau_nho_nhac_thi_la_viec_nhac_va_bo_phan_gio():
    r = cau_lich.doc("15 phút nữa nhắc tôi gọi lại cho kho", NAY)
    assert (r["kieu"], r["loi_giao"]) == ("nhac", "Gọi lại cho kho")
    r = cau_lich.doc("Nhắc tôi 4 giờ chiều gọi ngân hàng", NAY)
    assert (r["kieu"], r["loi_giao"], r["chu"]) == ("nhac", "", "Một lần, 16:00 thứ Sáu, 25/12/2026")  # giờ nằm lẫn trong phần cần nhắc thì giữ nguyên câu
