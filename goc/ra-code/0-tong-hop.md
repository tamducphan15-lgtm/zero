---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Tổng hợp bước 4: code Javis cũ so với Nguyên lý 1.0

Tám mảng, theo khối: GIỮ 89, SỬA 188, VIẾT LẠI 64, BỎ 35, chờ anh 2. Chi tiết và bằng chứng (file:dòng) ở 8 tệp cùng thư mục. Chỉ đọc code, chưa chạy thử.

## Vi phạm nặng, xếp theo gốc
1. Không có danh tính người dùng: mọi đăng nhập web là chủ, chat phát tới mọi trang (mảng 1, 4, 6).
2. Không có một cửa quyền: bộ máy model chạy bỏ qua duyệt, công cụ có sẵn không qua rào; kết nối mới mặc định toàn quyền; không xét ai là người ra lệnh (mảng 2, 5, 6, 8).
3. "Xong" do model tự khai: Team, việc nền, /goal (mảng 1, 2, 3).
4. Bộ não không kín: máy chủ tin tên bộ não do trình duyệt gửi (mảng 4).
5. Bot khách tự gửi không qua kiểm giá và lời hứa, công cụ không khoá theo khách (mảng 7).
6. Không rút lại được: xoá tệp mất hẳn, ghi đè im lặng, tự đẩy và tự gộp code (mảng 4, 5).
7. Model dự phòng dùng không qua bài kiểm (mảng 8).

## Phải thử trước khi vẽ sơ đồ
Claude Code có chặn được MỌI công cụ có sẵn trước khi chạy hay không (móc hoặc chế độ duyệt). Cửa quyền dựa vào điều này.

## Câu phải hỏi anh (thứ tự hỏi, ghi trả lời vào phong-van.md từ câu 49)
Quyền: tiền và xoá hẳn khi lệnh rõ; ai mời người và đặt cấp; thẻ duyệt bị bỏ quên; người lạ nhắn bot; ai bấm áp dụng cải tiến ở bộ não người khác; Thành viên tạo chuyên gia, Team được không.
Riêng tư: điều nói riêng nhớ cho ai; hồ sơ người đi theo bộ não không; Dự án chung hay riêng; xoá chat; ai xem việc của tôi; nhiều người chung phòng Team.
Việc: máy tắt lúc tới giờ; sự kiện từ ngoài đẩy vào; nhắc lịch có lên Telegram không; thiếu người thì Zero tự đi tới đâu.
Khách: mấy tuần đầu ai chốt đơn; ngoài giờ; có nói là AI không; lưu bao lâu; kênh ngoài 4 kênh.
Nền: trần tiền API; Claude hết lượt giữa việc; truy cập từ ngoài; gọi thoại bằng gì; sao lưu ở đâu.
Công cụ: ứng dụng trên máy; kết nối phụ; đăng nhập đã lưu; nguồn kỹ năng; phiên Claude Code; Wiki tự ghi; hạn link chia sẻ.
Nhỏ, gộp: gợi ý tin kế, cảm xúc, âm thanh, lời mời sao GitHub, ngày sạch và huy hiệu, ghi chú ngày, Dataview, timelapse, bộ não zip, bộ não thư mục ngoài, xuất nhập chuyên gia, cửa sổ lệnh, gỡ dấu ảnh AI, @bot inline, tự chọn model.
