# Zero

Trợ lý AI riêng của anh Tâm và vài người thân, chạy trên máy anh, dần thay Javis.

**Ưu tiên (câu 310):** làm đúng việc, tự giỏi lên, dễ dùng, nối ứng dụng linh hoạt. Bảo mật chỉ giữ năm thứ ghi ở đầu `THIET-KE.md`.

- Đọc `THIET-KE.md` trước khi viết. Lời anh ở `tai-lieu/phong-van.md`, câu sau thắng câu trước. Giao diện theo `DESIGN.md`, `web/mau.css`.
- **Trước khi cải thiện bất cứ phần nào (câu 337):** xem Claude, ChatGPT, Meta AI, Gemini, Grok làm phần đó thế nào, chọn cách tối ưu nhất cho Zero, ghi vào `tai-lieu/doi-chieu/<phần>.md`: từng ứng dụng làm gì (kèm nguồn, ngày xem, thấy tận mắt hay chỉ đọc tả), Zero lấy gì, bỏ gì, vì sao. Đã có ghi chép thì đọc lại, chỉ tra phần thiếu. Dáng chính vẫn theo Claude. Chỉ đọc trang công khai, không mở tài khoản của anh Tâm.
- Chọn cách đơn giản nhất chạy được. Không thêm lớp chống tình huống chưa gặp.
- Bài kiểm ở `bai/`, nói hành vi người dùng thấy, chạy nhanh, không gọi model: `uv run pytest -q bai`. Chất lượng câu trả lời đo riêng bằng model thật.
- Xong nghĩa là đã chạy thật bằng trình duyệt hay model thật, không phải chỉ bài xanh.
- Không sửa `D:\Javis`, không dùng cổng 7777, không gửi tin thật khi thử, không in hay ghi mật khẩu, token. Chỉ tắt chương trình do mình mở.
- Giữ ổ đĩa sạch: đồ thử và tệp tạm chỉ nằm trong thư mục nháp của phiên, không tạo thư mục ở gốc ổ D. Cây git tạm gỡ ngay khi đã gộp. Xong việc là dọn trong cùng lượt.
- Chữ cho người dùng: tiếng Việt có dấu, câu ngắn, không gạch dài.
- Code trước ngày 22/12/2026 ở nhãn git `truoc-khi-cat-22-12`: `git show truoc-khi-cat-22-12:<tệp>`.
