---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 0.4: POS và MySpa

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

## 1. Mục tiêu

Biết Zero đọc và ghi được gì ở POS và MySpa bằng đường hãng cho phép.

## 2. Cần anh có mặt không

**Có**, khoảng 20 phút: cho biết tên phần mềm POS, tự đăng nhập POS và MySpa, cho biết có tài khoản thử không.

## 3. Phải thử, theo thứ tự

1. Tìm tài liệu API của từng hãng. Ghi địa chỉ, cách xin khoá, phí, giới hạn số lần gọi.
2. Chỉ đọc: mặt hàng, giá, tồn, doanh thu hôm qua, khách theo số điện thoại; lịch trống, dịch vụ, nhân viên của MySpa.
3. So 10 con số với màn hình anh đang mở.
4. Xem tài liệu: tạo đơn, tạo lịch, đọc lại theo mã, huỷ. Chỉ thử ghi khi có tài khoản thử và anh bấm.
5. Hãng có báo sự kiện ra ngoài (webhook) không.

## 4. Đạt khi

- 10 con số khớp cả 10.
- Biết chắc có hay không từng việc: đọc giá, đọc tồn, tạo đơn, tạo lịch, đọc lại.

## 5. Không đạt thì

- Không có API: nhập từ tệp xuất, theo giờ; Zero ghi rõ số lấy lúc nào. Đơn và lịch do người bấm.
- Chỉ đọc được: Zero soạn nháp, nhân viên tạo. Câu 16 khi đó chưa đạt, phải báo anh.

## 6. Câu trả lời của anh áp dụng

> 16. **Khách nhắn tin vào thì Zero làm gì** (13/12): tự lo trọn: trả lời mọi câu, lên đơn, chốt lịch. Người chỉ vào khi Zero bí. Anh không chọn "chỉ trả lời câu quen" hay "để sau".

> 26. **Nhóm 16, ứng dụng bắt buộc ở bản đầu** (14/12): POS và MySpa; Google (Gmail, Drive, Lịch, Sheets); Zalo, Facebook, Meta Ads; và anh viết thêm: "Composio, các công cụ phổ biến nhất cho các ngành mà có thể kết nối được MCP trên claude, bên cạnh đó có thể cho phép Zero tự tạo MCP riêng để kết nối các app khác mà chưa có MCP chính thức."
>     - WeWork, Base: có trong lựa chọn, anh không chọn. Không bắt buộc ở bản đầu.

## 7. Đoạn Nguyên lý áp dụng

**C3.1**

> 1. Bản đồ nguồn sự thật. Với mỗi loại thông tin agent dùng, xác định một nguồn chuẩn duy nhất và cách truy cập. Ví dụ: giá sản phẩm → hệ thống ERP qua API; chính sách đổi trả → tài liệu chính sách phiên bản hiện hành; tỷ giá → dịch vụ tỷ giá. Tránh hai nguồn cho cùng một loại thông tin mà không có quy tắc ưu tiên.

**C5.1**

> 1. Công cụ theo nghiệp vụ, không theo API. Đừng bọc nguyên từng điểm cuối API thành công cụ. Thiết kế công cụ theo việc agent cần làm. Ví dụ, thay vì ba công cụ list_customers, get_orders, get_order_detail, hãy có find_customer_orders(customer_identifier, status, date_range) trả về đúng thứ cần cho quyết định [10].

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\thu\0-4\` và `D:\Zero\phieu\bao-cao-0-4.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-4.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
