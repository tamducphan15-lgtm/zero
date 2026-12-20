---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 0.5: Bấm, gõ ứng dụng trên máy

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30**: trích thêm câu 220, 221, vì câu 193, 198 đã được hai câu này làm chặt tạm cho tới khi xong Phần 14.

## 1. Mục tiêu

Biết Zero đọc được nút, ô của từng ứng dụng và nhả tay khi anh chạm vào máy.

## 2. Cần anh có mặt không

**Có**, khoảng 30 phút: mở phần mềm kế toán với dữ liệu thử và ngồi xem.

## 3. Phải thử, theo thứ tự

1. Đọc cây nút của Excel, Word, PowerPoint, Zalo, phần mềm kế toán bằng `uiautomation`. Ghi: bao nhiêu nút có tên, bao nhiêu chỉ là ảnh.
2. Excel: mở tệp thử, gõ vào ba ô, đọc lại ba ô.
3. Phần mềm kế toán: **chỉ xem**. Tìm tên và chỗ của nút nộp, ký, thanh toán. Không bấm.
4. Zalo: chỉ xem ô tìm và ô gõ. Không gửi.
5. Anh di chuột lúc đang gõ: có nhận ra và dừng trong nửa giây không. Khoá màn hình: có còn bấm được không.

## 4. Đạt khi

- Nút nộp, ký, thanh toán nhận ra được bằng tên, cả khi đổi cỡ cửa sổ.
- Dừng trong nửa giây ở cả 10 lần anh chạm.

## 5. Không đạt thì

- Ứng dụng chỉ là ảnh, không đọc được nút: với phần mềm kế toán thì chỉ làm bằng tệp nhập, tệp xuất. Zalo thì dùng kênh Zalo.
- Không nhận ra lúc anh chạm: chỉ chạy khi anh bấm cho phép trong mỗi lần.

## 6. Câu trả lời của anh áp dụng

> 75. [Đã sửa hoặc làm rõ ở câu 193, 198] **Ứng dụng trên máy** (14/12, chọn cả 4): Excel, Word, PowerPoint; phần mềm kế toán, thuế (chỉ nhập và xuất, không tự nộp hay thanh toán); Zalo trên máy; và khả năng chung, app mới thì xin phép anh từng cái.

> 193. [Đã sửa hoặc làm rõ ở câu 220] Việc trên máy khi anh vắng: chỉ việc bằng tệp và lệnh trong ngăn riêng. Bấm, gõ trong phần mềm kế toán, Zalo thì xếp sẵn, đợi anh ngồi máy.

> 198. [Đã sửa hoặc làm rõ ở câu 220, 221] Trình duyệt theo lịch khi anh vắng: được, chỉ xem và tải, bằng trình duyệt riêng của Zero, không phải Chrome của anh; nút gửi, mua, xoá, nộp vẫn hiện thẻ. (Làm rõ câu 193.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 221. Trình duyệt khi anh vắng, lúc chưa có ngăn: vẫn chạy bằng hồ sơ trình duyệt riêng của Zero (không phải Chrome của anh), chỉ xem và tải, chỉ trang đã cho phép; nút gửi, mua, nộp vẫn có thẻ. (Làm rõ câu 198 cho giai đoạn này.)

## 7. Đoạn Nguyên lý áp dụng

**C5.1**

> 1. Công cụ theo nghiệp vụ, không theo API. Đừng bọc nguyên từng điểm cuối API thành công cụ. Thiết kế công cụ theo việc agent cần làm. Ví dụ, thay vì ba công cụ list_customers, get_orders, get_order_detail, hãy có find_customer_orders(customer_identifier, status, date_range) trả về đúng thứ cần cho quyết định [10].

**C7.2**

> 2. Kiểm chứng theo cách người dùng cuối trải nghiệm. Kiểm thử đơn vị qua chưa chắc tính năng chạy được. Kiểm chứng tốt nhất là mô phỏng cách người dùng thật sẽ dùng kết quả: mở trang web và bấm thử, gửi thử email đến hộp thư kiểm thử, đối chiếu báo cáo với hệ thống gốc. Thực tiễn cho thấy cách này phát hiện được nhiều lỗi mà agent tự kiểm tra bỏ sót [9].

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\thu\0-5\` và `D:\Zero\phieu\bao-cao-0-5.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-5.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
