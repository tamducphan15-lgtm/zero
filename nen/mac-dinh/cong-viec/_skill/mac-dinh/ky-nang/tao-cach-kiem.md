# Tạo cách kiểm

Dựng bộ kiểm cho một việc, để phiên nào cũng tự kiểm được mà không phải nghĩ lại. Đây là phần đáng công nhất.

1. **Hỏi tài liệu, đừng hỏi người.** Từ hai ba sản phẩm cũ đã dùng được, bảng nguồn và `QUY-DINH.md`, tìm ra: việc này làm ra những loại sản phẩm nào, số nào phải khớp nguồn nào, câu nào bản nào cũng có. Chỉ hỏi điều tài liệu không trả lời được.
2. **Bản đồ** `_du-an/<việc>/_skill/kiem/ban-do.md`: các loại sản phẩm, mỗi loại một dòng trỏ tới tờ của nó. Nguồn thì trỏ tới mục `## Nguồn` trong `QUY-DINH.md` của việc, đừng chép lại. Thêm cách biết nguồn còn dùng được: mở được, đúng cột, ngày hiệu lực.
3. **Mỗi loại một tờ** `_du-an/<việc>/_skill/kiem/<loại>.md`, đúng bốn mục:
   - `## Gồm gì`: từng phần, mỗi phần một dòng.
   - `## Làm ra bằng đường nào`: từ nguồn nào, mẫu nào.
   - `## Kiểm thế nào`: từng việc kiểm, đi cặp với điều phải nhìn thấy. Việc kiểm lặp lại được thì viết thành code để cạnh, ghi cách gọi.
   - `## Hay sai`: bẫy đã gặp.
   Không chép con số vào đây, chỉ trỏ tới nguồn. Đường dẫn viết trong dấu `` ` `` để máy báo khi tệp mất.
4. **Chạy trọn một lần** trên một sản phẩm thật, theo nguyên lý `kiem-ket-qua`. Rồi cài một lỗi vào bản sao xem có bắt được không. Chưa chạy thì chỉ là bản nháp, nói rõ là nháp.
5. Báo người dùng: từ nay việc này được kiểm những gì.
