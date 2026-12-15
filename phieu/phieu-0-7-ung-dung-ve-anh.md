---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 0.7: Ứng dụng vẽ ảnh

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trích thêm câu 204, 205.

## 1. Mục tiêu

Có bảng so sánh để anh chọn ứng dụng vẽ ảnh (câu 97). Phiên con không chọn hộ.

## 2. Cần anh có mặt không

Sau khi có bảng: anh chọn ứng dụng, tự mở tài khoản, tự nạp tiền.

## 3. Phải thử, theo thứ tự

1. Xét các ứng dụng có máy chủ MCP của chính hãng: [Recraft](https://www.recraft.ai/docs/mcp-reference/remote-server), Canva (`mcp.canva.com`), FLUX của Black Forest Labs (`mcp.bfl.ai`), fal.ai, Figma. Xác nhận ở trang của hãng, không tin trang so sánh. Adobe, Ideogram, Replicate: xem đã có bản chính thức chưa.
2. Xét kho GitHub làm kỹ năng: ComfyUI chạy tại máy qua một máy chủ MCP, và các kỹ năng thiết kế có giấy phép rõ. Ghi: giấy phép, lần sửa cuối, số người dùng, quyền nó xin, có tải thêm gì lúc chạy không.
3. Ghi cho mỗi ứng cử viên: vẽ mới, sửa ảnh, giữ mặt và sản phẩm theo ảnh mẫu, chữ tiếng Việt, giá một ảnh, trần tiền đặt được ở hãng không, ảnh có bị dùng để huấn luyện không.
4. Không mở tài khoản, không nạp tiền. Chỗ nào có bản dùng thử thì ghi lại để anh tự bấm.
5. Soạn 10 yêu cầu thử, 5 có chữ Việt, dùng chung cho mọi ứng cử viên và cho cửa B.

## 4. Đạt khi

- Bảng đủ cột cho ít nhất bốn ứng cử viên, mỗi ô có nguồn. Ô không biết thì ghi không biết.

## 5. Không đạt thì

- Anh chưa chọn lúc tới lát 9.13: làm phần nối và phần kiểm với ứng dụng giả, để trống ứng dụng thật.

## 6. Câu trả lời của anh áp dụng

> 34. **Nhóm 11, 26, 27, 29** (14/12, chọn cả 4): việc của tôi, lịch hẹn, thói quen; gọi thoại với Zero; linh vật và văn phòng AI 3D; vẽ ảnh, làm Word, Excel, slide.

> 77. [Đã sửa hoặc làm rõ ở câu 205] **Nguồn kỹ năng, công cụ** (14/12, anh tự viết): "Kho riêng, chính là những cái đặt là Zero Library. Gồm cả skills/plugin github, app tools mcp, tất cả đều đã qua kiểm duyệt tuân thủ của Zero."

> 97. [Đã sửa hoặc làm rõ ở câu 204] **Vẽ ảnh** (anh tự viết): "Vẽ qua mcp ứng dụng chuyên sâu. Cũng có thể dùng các repo github cài cho zero skills chuyên môn". Không mang đường vẽ bằng gói ChatGPT của Javis cũ sang.

> 204. Ảnh có chữ tiếng Việt (sau phiếu 0.7): cả hai cách, Zero tự chọn theo việc. Chữ ngắn trong ảnh thì thử vẽ, đọc lại thấy sai thì tự chuyển sang vẽ nền không chữ rồi đặt chữ bằng phông thật. (Làm rõ câu 97.)

> 205. Kiểm duyệt ứng dụng chạy trên máy chủ hãng (Zero Library): phiếu kiểm riêng: điều khoản, dữ liệu đi đâu, đã tắt huấn luyện chưa, ghim mô tả công cụ (đổi là báo), mức Chỉ đọc ban đầu; anh bấm duyệt từng ứng dụng. (Làm rõ câu 77.)

## 7. Đoạn Nguyên lý áp dụng

**C5.1**

> 1. Công cụ theo nghiệp vụ, không theo API. Đừng bọc nguyên từng điểm cuối API thành công cụ. Thiết kế công cụ theo việc agent cần làm. Ví dụ, thay vì ba công cụ list_customers, get_orders, get_order_detail, hãy có find_customer_orders(customer_identifier, status, date_range) trả về đúng thứ cần cho quyết định [10].

**C7.2**

> 2. Kiểm chứng theo cách người dùng cuối trải nghiệm. Kiểm thử đơn vị qua chưa chắc tính năng chạy được. Kiểm chứng tốt nhất là mô phỏng cách người dùng thật sẽ dùng kết quả: mở trang web và bấm thử, gửi thử email đến hộp thư kiểm thử, đối chiếu báo cáo với hệ thống gốc. Thực tiễn cho thấy cách này phát hiện được nhiều lỗi mà agent tự kiểm tra bỏ sót [9].

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\thu\0-7\` và `D:\Zero\phieu\bao-cao-0-7.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-7.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
