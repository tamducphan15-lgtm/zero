# Harness của Zero

Giúp người không rành AI nhận kết quả như người thạo AI: hiểu câu nhờ ngắn, đòi nguồn, kiểm lại trước khi giao, không gửi trùng, nhớ điều đã dặn.

| Phần | Là gì |
|---|---|
| `nghe/` | Cửa vào, 19 quy trình, 26 kỹ năng, 23 nguyên lý. Ai dùng cũng như nhau |
| `canh.py` | Cổng gửi ra ngoài, đầu lượt, trước khi giao, soát mỗi ngày |
| `so.py` | Sổ: đã xin gì, ai bấm, máy chủ trả lời ra sao |
| `chu.py` | Các phép xem chữ: quy định có khoá, địa chỉ, lời hứa suông |
| `thu_muc.py`, `ban_cu.py` | Đọc thư mục làm việc, chụp và lấy lại bản cũ |
| `do-diem/` | Đề và bộ đo bằng model thật. Chưa chuyển sang Zero |

Phần riêng của người dùng nằm trong thư mục làm việc của họ: `QUY-DINH.md`, `_du-lieu/`, `_du-an/`, `_skill/rieng/`. Không bao giờ nằm ở đây.

Sửa phần này thì giữ hai luật: không có tên hay dữ liệu của ai, và chạy được trên mọi hệ máy. `bai/test_harness.py` canh cả hai.

Khởi đầu từ kho agent-harness, commit `7984411`. Giấy phép ở `LICENSE`.
