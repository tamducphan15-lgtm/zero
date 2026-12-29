# Zero

Trợ lý AI riêng của anh Tâm và vài người thân, chạy trên máy anh, dần thay Javis.

**Ưu tiên (câu 310):** làm đúng việc, tự giỏi lên, dễ dùng, nối ứng dụng linh hoạt. Bảo mật chỉ giữ năm thứ ghi ở đầu `THIET-KE.md`.

## Bốn nguyên tắc xuyên suốt

1. **Một ứng dụng đóng gói được.** Agent-harness và Zero là một. Ai cũng tải về, cài một lệnh, chạy localhost trên máy mình, như Javis cài từ repo của Minh Quý. Không kèm dữ liệu riêng của ai.
2. **Cho người không thạo công nghệ.** Họ giỏi chuyên môn, muốn dùng AI, nhưng không giỏi thiết lập, không hiểu AI vận hành ra sao và không có thời gian học.
3. **Trải nghiệm xuất sắc:** dễ hiểu, gọn gàng, hợp lý.
4. **Theo Claude, gom điều hay nhất** của Claude chat, Cowork, Projects, Claude Code và Claude Duet vào một công cụ.

Thước đo mỗi luồng: trọn vẹn, dễ hiểu, gọn gàng, ấn tượng, theo đúng thứ tự đó. Tính năng mới không thành mục mới trên thanh bên (`web/js/cho-dung.js`). Hệ nhìn đang có thì giữ. Mỗi chặng có agent `nguoi-van-phong` dùng thử bằng Playwright.

## Khi viết

- Đọc `THIET-KE.md` trước khi viết. Lời anh ở `tai-lieu/phong-van.md`, câu sau thắng câu trước. Giao diện theo `DESIGN.md`, `web/mau.css`.
- **Trước khi cải thiện bất cứ phần nào (câu 337):** xem Claude, ChatGPT, Meta AI, Gemini, Grok làm phần đó thế nào, chọn cách tối ưu nhất cho Zero, ghi vào `tai-lieu/doi-chieu/<phần>.md`: từng ứng dụng làm gì (kèm nguồn, ngày xem, thấy tận mắt hay chỉ đọc tả), Zero lấy gì, bỏ gì, vì sao. Đã có ghi chép thì đọc lại, chỉ tra phần thiếu. Dáng chính vẫn theo Claude. Chỉ đọc trang công khai, không mở tài khoản của anh Tâm.
- Chọn cách đơn giản nhất chạy được. Không thêm lớp chống tình huống chưa gặp.
- Bài kiểm ở `bai/`, nói hành vi người dùng thấy, chạy nhanh, không gọi model: `uv run pytest -q bai`. Chất lượng câu trả lời đo riêng bằng model thật.
- Xong nghĩa là đã chạy thật bằng trình duyệt hay model thật, không phải chỉ bài xanh.
- Không sửa `D:\Javis`, không dùng cổng 7777, không gửi tin thật khi thử, không in hay ghi mật khẩu, token. Chỉ tắt chương trình do mình mở.
- Giữ ổ đĩa sạch: đồ thử và tệp tạm chỉ nằm trong thư mục nháp của phiên, không tạo thư mục ở gốc ổ D. Cây git tạm gỡ ngay khi đã gộp. Xong việc là dọn trong cùng lượt.
- Chữ cho người dùng: tiếng Việt có dấu, câu ngắn, không gạch dài.
- Code trước ngày 22/12/2026 ở nhãn git `truoc-khi-cat-22-12`: `git show truoc-khi-cat-22-12:<tệp>`.
