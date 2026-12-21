# Danh sách trang của Javis cũ

Nguồn: `dashboard/console.js` (bảng `RAIL_ITEMS`, `RAIL_GROUPS`, `RAIL_TOP`, `RAIL_AN`) và `dashboard/index.html` của kho Javis, đúng commit 7abbf0f58. Tệp này để lát 5.16 đếm: Zero phải có đủ các trang này (câu 41), trừ trang nào anh đã bỏ ở câu khác.

Tổng: 26 trang. 21 trang hiện trên thanh bên (trong đó `office` mở ở thẻ trình duyệt mới), 5 trang có thật nhưng ẩn khỏi thanh bên.

Cột "Mã trang" là mã trong code cũ, chỉ để tra, không hiện cho người dùng. Tên hiển thị tiếng Việt của từng trang nằm ở `dashboard/i18n/vi.json`, tệp đó ngoài phạm vi đọc của lát 1.12; cột "Là gì" chỉ ghi điều đọc được từ lời chú trong `console.js`, chỗ không có lời chú thì để "xem bảng chữ".

| Mã trang | Nhóm trên thanh bên | Hiện trên thanh bên | Là gì |
|---|---|---|---|
| `chat` | đứng riêng trên cùng | có | Trò chuyện; mục đầu tiên, không thuộc nhóm nào, không bao giờ gập |
| `home` | Bộ não | có | Đồ thị tri thức (khoang não) |
| `files` | Bộ não | có | Tệp của bộ não |
| `learn` | Bộ não | có | xem bảng chữ |
| `workspace` | Năng lực | có | xem bảng chữ |
| `teams` | Năng lực | có | xem bảng chữ |
| `office` | Năng lực | có | Văn phòng AI 3D; mở `office.html` ở thẻ mới theo bộ não đang chọn |
| `conversations` | Năng lực | có | Hội thoại; trang Chatbot đã gộp vào đây làm thẻ thứ ba |
| `skills` | Năng lực | có | Kỹ năng |
| `plugins` | Năng lực | có | xem bảng chữ |
| `terminal` | Năng lực | có | Cửa sổ lệnh |
| `tasks` | Việc | có | Việc |
| `webhooks` | Việc | có | xem bảng chữ |
| `mcp` | Kết nối | có | xem bảng chữ |
| `packs` | Kết nối | có | Kho gói (Javis Store) |
| `channels` | Kết nối | có | xem bảng chữ |
| `logins` | Kết nối | có | Cookies: các đăng nhập anh đã lưu |
| `models` | Hệ thống (ghim đáy) | có | Model |
| `settings` | Hệ thống (ghim đáy) | có | Cài đặt |
| `share` | Hệ thống (ghim đáy) | có | Chia sẻ |
| `account` | Hệ thống (ghim đáy) | có | Tài khoản |
| `chatbots` | không | ẩn | Mã cũ còn dùng: dẫn tới thẻ Chatbot trong trang Hội thoại |
| `usage` | không | ẩn | Mở thành thẻ trong Cài đặt |
| `pet` | không | ẩn | Linh vật |
| `logs` | không | ẩn | Mở thành thẻ trong Cài đặt |
| `coding` | không | ẩn | Trang viết code; rời thanh bên vì chat nào gắn thư mục cũng viết code được |

## Nhóm trên thanh bên

Thứ tự từ trên xuống: mục Trò chuyện đứng riêng, rồi năm nhóm. Mã nhóm trong code cũ:

- Bộ não: `bo_nao`
- Năng lực: `nang_luc`
- Việc: `viec`
- Kết nối: `ket_noi`
- Hệ thống: `he_thong`, ghim xuống đáy thanh bên

Trang chưa xếp nhóm thì code cũ dồn vào nhóm ghim đáy.

## Hộp thoại dựng sẵn trong `index.html`

Bốn lớp phủ có sẵn trong trang (các hộp thoại khác do code dựng lúc chạy, lát này không đếm):

- `authOverlay`: đăng nhập
- `setupWizard`: cài đặt lần đầu
- `settingsOverlay`: cài đặt trợ lý
- `folderModal`: chọn thư mục

## Điều lát dựng màn phải biết

- Trang Việc của Zero gộp theo câu 23: `tasks` và phần chạy ngầm đi chung một trang; `webhooks` thành cách khởi động "khi có sự kiện". Gộp thế nào cho từng trang do lát dựng trang Việc nêu.
- 89 món Javis thêm sau mốc kiểm kê (câu 275) có thể thêm trang hoặc thẻ không có trong bảng này: lát dựng màn của từng món soát giao diện của nó ở bản Javis mới hơn rồi báo điều phối.
- Thẻ con bên trong từng trang (ví dụ các thẻ của Cài đặt) chưa đếm ở đây.
