---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.13: Trang đăng nhập, tài khoản, thiết bị

Phần 1, lát 13 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trích thêm câu 202.

**Đổi ngày 21/12/2026** (đường chạy nhanh, câu 262 tới 285; điều phối ghi):
- Lệnh của Impeccable: CHỈ được chạy `impeccable detect`. CẤM `impeccable hooks on`, `impeccable context`, `impeccable update` và mọi lệnh khác của nó (ngày 21/12 lệnh bật móc đã ghi vào tệp cài đặt chung của máy). Các bước `shape`, `clarify`, `harden`, `adapt`, `polish` làm bằng cách đọc tệp hướng dẫn trong thư mục kỹ năng rồi tự làm theo, không gọi lệnh. Đầu và cuối phiên so vân tay `C:\Users\Admin\.claude\settings.json`; lệch thì dừng, báo điều phối, không tự sửa tệp đó.
- Trang đăng nhập tối thiểu của lát 1.11 (`may_chu\duong\tai_khoan\trang.html`) được thay bằng trang thật theo `DESIGN.md`, `web\mau.css`; xong thì gỡ nó khỏi danh sách nợ `TRANG_NO_GIAO_DIEN` trong `dung\kiem.py`.
- Hai lớp là tuỳ chọn (câu 272); phiên theo câu 259; bước 3 (mạng lạ) và bước 4 (sửa ngoài ứng dụng) là phần an toàn: làm bản gọn nếu rẻ, không thì thành dòng hoãn (`cau_cho_phep` 262), ghi ở lần ghi git riêng chỉ có `dung\hoan.tsv`, lời ghi `Hoan: `.

## 1. Mục tiêu

Câu 13: "ngang nhau giữa web và điện thoại". Lát này lo phần: trang đăng nhập, tài khoản, thiết bị.

## 2. Kết quả phải có

- Trang đăng nhập, trang tài khoản, danh sách thiết bị và nút cho ra, lịch sử đăng nhập, báo mạng lạ.
- Phát hiện tài khoản bị sửa ngoài ứng dụng.

## 3. Làm cụ thể

1. Ba trang tĩnh, module JavaScript của trình duyệt, không đóng gói. Dùng được ở khổ 375 điểm.
2. Cho một thiết bị ra thì yêu cầu kế tiếp của nó bị từ chối, kể cả WebSocket đang mở.
3. Mạng lạ: lần đầu thấy dải mạng thì ghi và báo đúng người đó.
4. Sửa ngoài ứng dụng: vân tay của bảng `nguoi`, `vai` lệch với dòng vết cuối thì báo anh.
5. Mỗi người thấy của mình, anh thấy của mọi người.

**Giao diện, theo Impeccable (câu 100)**
- Chạy `impeccable context` một lần, đọc `PRODUCT.md`, `DESIGN.md`. Chế độ Operate, hướng tinh chỉnh: giữ bố cục Javis cũ, chỉ sửa chỗ rối.
- Trước khi viết: `shape`. Câu hỏi của `shape` trả lời bằng mục 4 của phiếu này; thiếu thì ghi vào bàn giao, không hỏi thẳng anh, không tự quyết.
- Viết code theo `DESIGN.md`, đọc `reference/craft-floor.md` trước khi sửa.
- Sau khi viết: `clarify` (lời tiếng Việt), `harden` (chữ dài, trống, lỗi, dấu tiếng Việt), `adapt`, rồi `polish`.
- Quét: `impeccable detect` trên tệp đã sửa, không lỗi mới. Ngoại lệ phải hẹp và có lý do. Không chạy `critique`, `audit`.

## 4. Câu trả lời của anh áp dụng

> 13. **Dùng Zero chủ yếu ở đâu** (13/12): ngang nhau giữa web và điện thoại. Trang web phải dùng tốt trên điện thoại như trên máy, không chỉ dựa vào Telegram.

> 39. **[Đã sửa hoặc làm rõ ở câu 93] Nhóm 30, người khác vào bằng đường nào** (14/12): ai cũng có tài khoản web, mỗi người một đăng nhập, thấy đúng phần của mình. (Ngoài Telegram, Zalo.)

> 93. [Đã sửa hoặc làm rõ ở câu 202] **Người trong bộ não nhắn qua Zalo** : có ở bản đầu, qua Zalo Bot chính thức, xếp cấp như Telegram. (Mã 22.26, 23.10 giữ lại.)

> 100. **Impeccable cho thiết kế Zero** (14/12, 17:24, lời anh): "Bên cạnh đó, cài https://github.com/pbakaus/impeccable Clone cài github này cho claude code Để áp dụng cho việc thiết kế zero"
>     - Đã cài 14/12: kỹ năng 4.13.8 (commit f62fb6983) ở `C:\Users\Admin\.claude\skills\impeccable`, 5 agent ở `.claude\agents`, bộ máy 0.1.42 ở `.impeccable\bin` đã khớp SHA-256. Tắt gửi số liệu. Chưa bật hook tự quét, chỉ bật riêng trong `D:\Zero`.

> 159. [Đã sửa hoặc làm rõ ở câu 202] Y093 Zalo Bot nội bộ dùng trong nhóm anh cho phép, mỗi người theo cấp, lưu cài đặt không làm mất danh sách nhóm. (Sửa câu 93: không chỉ nhắn riêng.)

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

## 5. Đoạn Nguyên lý áp dụng

**P6**

> ## P6. Ranh giới tin cậy và quyền tối thiểu
> Phát biểu. Harness phải phân biệt rõ ai được ra lệnh (người dùng hợp lệ, người vận hành) và cái gì chỉ là dữ liệu (nội dung web, email, tài liệu, kết quả công cụ). Mỗi agent chỉ được cấp đúng những quyền tối thiểu cần cho công việc, và không bao giờ đồng thời giữ cả ba yếu tố của bộ ba chết người mà không có kiểm soát [21].
> Vì sao. Model không tách được kênh lệnh và kênh dữ liệu (F22), có thể bị lợi dụng để rò rỉ dữ liệu (F23), và có thể hành động ngoài ý muốn dưới áp lực mục tiêu (F24). Danh sách OWASP xếp tiêm lệnh và cấp quyền quá mức (excessive agency) vào nhóm rủi ro hàng đầu [16].
> Hệ quả thiết kế.
> - Đánh dấu nguồn gốc mọi nội dung vào ngữ cảnh (tin cậy hay không tin cậy).
> - Quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly), không chỉ bằng chỉ dẫn trong prompt.
> - Khi agent đã tiếp xúc nội dung không tin cậy, thu hẹp quyền của các bước sau (đặc biệt là quyền gửi ra ngoài).
> - Bí mật (mật khẩu, khóa API) không bao giờ đi vào ngữ cảnh của model.

**C9.1**

> 1. Ma trận tự chủ. Kết hợp mức thiệt hại và khả năng đảo ngược để quyết định mức can thiệp:
> |  | Đảo ngược dễ | Đảo ngược khó hoặc không thể |
> | Thiệt hại thấp | Tự động | Tự động trong hạn mức, ghi vết, kiểm tra mẫu định kỳ |
> | Thiệt hại cao | Tự động, thông báo sau, có cơ chế hoàn tác | Bắt buộc phê duyệt trước |

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 30.12 | LỚN | Trang Tài khoản: tên workspace, mật khẩu, đăng xuất, tắt đăng nhập | Ô tên workspace và nút Lưu ở đầu trang. Chưa có mật khẩu thì cảnh báo ai mở dashboard cũng dùng được. Đổi mật khẩu hoặc tên đăng nhập đòi mật khẩu hiện tại dù đã đăng nhập (để phiên bị mượn không khoá chủ ra ngoài); mật khẩu mới từ 8 ký tự; gõ hai lần phải khớp; chỉ đổi tên đăng nhập thì để trống ô mật khẩu mới. Đổi xong mọi phiên khác bị đăng xuất, riêng phiên đang đổi được giữ và vẫn nhớ lựa chọn "giữ tôi đăng nhập". Hai nút Đăng xuất và Tắt đăng nhập; tắt đăng nhập cần mật khẩu hiện tại (kèm mã 2FA nếu đang bật), chỉ làm được ngay trên máy cá nhân chạy Javis (không qua tunnel, không phải máy mở ra ngoài), ẩn trên máy chủ công khai; cấu hình 2 lớp được giữ để bật lại khi đặt mật khẩu mới. | đang bật | console.js; main.py POST /auth/password, POST /auth/disable |
| 30.13 | LỚN | Tab Bảo mật: tổng quan, thiết bị, lịch sử | Tổng quan gồm các dòng: file cài đặt bị sửa từ ngoài, mật khẩu, 2FA, số thiết bị, lần đăng nhập gần nhất, số lần đăng nhập sai trong 7 ngày, số token API, và nhắc xoá biến môi trường còn giữ mật khẩu hoặc cờ gỡ 2FA. Chấm cạnh chữ "Bảo mật": đỏ khi file cài đặt bị sửa từ ngoài Javis, khi 2FA hỏng khoá, hoặc khi máy chủ mở công khai mà chưa bật 2FA (dòng tổng quan nhắc 2FA tắt là cảnh báo); xanh khi 2FA đã bật; vàng trong các trường hợp còn lại. Danh sách thiết bị đang đăng nhập: trình duyệt và máy, "Thiết bị này", "Không ghi nhớ", giờ hoạt động cuối, giờ đăng nhập, nút Đăng xuất từng thiết bị và "Đăng xuất mọi thiết bị khác" (có hỏi, không cần mật khẩu). Lịch sử đăng nhập và bảo mật có lọc Tất cả, Đăng nhập, Thay đổi, Cảnh báo: đăng nhập đúng sai, đăng xuất, đổi tên hoặc mật khẩu, bật tắt 2FA. | đang bật | console.js; main.py GET /auth/security, POST /auth/sessions/revoke; config.py |
| 30.16 | LỚN | Nhật ký an ninh và cảnh báo mạng lạ | Ghi mỗi lần đăng nhập, sai mật khẩu, bật tắt 2 lớp, đổi mật khẩu, tạo token và lần AI bị chặn chạm tệp bí mật; không bao giờ ghi mật khẩu hay mã. Đăng nhập từ mạng chưa từng thấy bị đánh dấu; sự kiện mức cảnh báo được báo qua Telegram, chuông và thông báo đẩy. Tệp xoay vòng, giữ một bản cũ. | đang bật | security_log.py; main.py _sec |
| 30.19 | LỚN | Phát hiện tài khoản bị sửa ngoài ứng dụng | Mỗi lần Javis lưu cấu hình nó ghi dấu vân tay của khối tài khoản (tên, mật khẩu, 2FA). Nếu tệp cài đặt bị sửa bằng tay hay do một tiến trình khác và lệch dấu quá 2 giây thì mọi phiên đăng nhập bị kết thúc, sự kiện vào nhật ký an ninh kèm phần nào đổi. Chỉ phát hiện, không ngăn. Một thao tác lưu cài đặt không bao giờ xoá mất mật khẩu chủ. | đang bật | config.py auth_guard_check, _keep_owner_account, _chan_ghi_trang |

**Đọc kèm**
- 30.12: Bỏ nút tắt đăng nhập: ai cũng phải đăng nhập (câu 39, 61)

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `web\trang\dang-nhap\`, `web\trang\tai-khoan\`
- `may_chu\duong\tai_khoan\`
- `kiem_thu\p01\trang\`
- Điều phối mở 21/12, sửa vừa đủ: `may_chu\khung\duong.py` (trang chủ dẫn sang trang đăng nhập, đường phục vụ tệp của `web\trang\` và `web\mau.css` khai qua bảng khai), `loi\nguoi\so.py` (chỉ THÊM hàm công khai: đọc tên người theo mã người; liệt kê phiên, thiết bị, lịch sử đăng nhập nếu lối đăng nhập chưa có) kèm tên mới vào các bảng tên của bài cũ ở `kiem_thu\p01\nguoi\`, `loi\nguoi\dang_nhap\`, `dung\kiem.py` (chỉ gỡ trang đã sạch khỏi `TRANG_NO_GIAO_DIEN`), `kiem_thu\p01\khung\`, `kiem_thu\p01\dang_nhap\`, `kiem_thu\p01\giao_dien\`, `dung\hoan.tsv` (chỉ thêm dòng của lát 1.13), `web\phong\` (tệp phông nếu cần)

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, hàng 30.13

**Code cũ để tham khảo**
- `dashboard/index.html:918-955`: khung đăng nhập
- `dashboard/app.js:5480-5530`: luồng hỏi mã hai lớp
- `dashboard/console.js:7958-8250`: trang Tài khoản và Bảo mật
- `server/security_log.py:90-283`: ghi đăng nhập, nhận mạng lạ

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.17: Cho một thiết bị ra khỏi tài khoản: thiết bị đó mất quyền ngay ở yêu cầu kế tiếp.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.13`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa làm khung trang, thanh bên, màu (Phần 5).
- Không có ô tắt đăng nhập.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.12 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
