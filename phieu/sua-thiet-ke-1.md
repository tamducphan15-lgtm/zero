# Đề nghị sửa thiết kế số 1 (từ phiếu 0.1 và 0.1b, 14/12/2026)

Chờ anh duyệt. Mọi chỗ đều làm chặt hơn, không đụng tính năng nào anh chọn. Bằng chứng: `bao-cao-0-1.md`, `bao-cao-0-1b.md`.

1. **Cửa quyền có hai lớp độc lập** ở chỗ dùng công cụ sẵn của Claude Code (chỉ việc code và việc trên máy của anh): móc chặn trước, và một cửa hỏi quyền thứ hai. Luật hỏi áp cho mọi công cụ (`ask: ["*"]`), không liệt kê theo tên. Thay cho `dontAsk`.
2. **Không mở Claude Code nếu máy có chính sách quản trị** (managed settings), vì chính sách đó gỡ được cả hai lớp. Máy hiện không có. Móc phải báo danh lúc mở phiên, chưa báo danh thì chưa gửi tin.
3. **Móc chỉ cho qua khi trả lời rõ là cho**; mọi đường khác là chặn. Cửa thứ hai luôn từ chối lời hỏi về chính nó.
4. **Đóng lượt ở 60% do Cổng công cụ từ chối lời gọi**, không chỉ ra lệnh dừng.
5. **Kết quả công cụ cắt dưới 50.000 chữ** ngay ở Cổng công cụ.
6. **Nối phiên luôn dùng luật mới**, không dùng lại luật cũ; tắt mọi kết nối phụ của Claude Code về hãng; tắt lệnh gạch chéo trong tin.
7. **Lượt hỏng phải đọc đúng lý do kết thúc**, vì Claude Code vẫn ghi là thành công khi quá dài.
8. Ngăn code không có công cụ tự tạo nhánh làm việc.

Giá phải trả: mỗi lần gọi công cụ sẵn chậm thêm khoảng 0,1 giây.
