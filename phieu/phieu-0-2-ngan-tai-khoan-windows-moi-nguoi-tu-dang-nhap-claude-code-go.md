---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 0.2: Ngăn tài khoản Windows, mỗi người tự đăng nhập Claude Code gốc

Thử sống, chạy ở đầu Phần 14 (câu 219), trước mọi dòng code của phần đó. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30**: theo câu 219, phiếu này dời về đầu Phần 14 Ngăn riêng: chạy sau cửa B, trước lát 14.1, không cản Phần 1. Trích thêm câu 219, 220, 221. Tới lúc đó Zero chạy một ngăn theo luật tạm của câu 220, 221; kết quả phiếu này quyết Phần 14 có mở cổng cho người khác được không.

## 1. Mục tiêu

Biết mỗi người tự đăng nhập Claude Code gốc trong ngăn của mình được, Zero chạy được việc trong ngăn đó, mà không cầm mã và không ngăn nào đọc được của nhau (câu 91).

## 2. Cần anh có mặt không

**Có**, khoảng 50 phút: bấm quyền quản trị, và tự đăng nhập Claude. Chị Nhi hoặc anh Cường làm thử bước 5 thì tốt nhất, chưa tiện thì anh đóng vai.

## 3. Phải thử, theo thứ tự

1. Anh chạy `thu-ngan.ps1` bằng quyền quản trị: tạo ba tài khoản thử `zero-thu-a`, `zero-thu-api`, `zero-thu-lenh` bằng `New-LocalUser`, không thuộc nhóm quản trị, ẩn khỏi màn hình đăng nhập. Mật khẩu ngẫu nhiên, khoá bằng DPAPI.
2. Chạy `whoami` dưới từng tài khoản bằng cách của `server/ai_runas.py:263-339` (`CreateProcessWithLogonW`, gắn vào một nhóm tiến trình để tắt được cả cây).
3. Cài Claude Code gốc cho `zero-thu-a`, đúng bản của 0.1.
4. Mở một cửa sổ dòng lệnh thường dưới `zero-thu-a`, chạy `claude auth login`.
5. Người thử mở đường dẫn trên điện thoại của mình, đăng nhập ở trang của hãng, gõ mã vào chính cửa sổ đó. Phiên con không nhìn màn hình, không đọc tệp mã.
6. Từ lõi (tài khoản của anh, không quyền quản trị): chạy `claude auth status --text` dưới `zero-thu-a`, lấy dòng ngày hết hạn. Thử mở `C:\Users\zero-thu-a\.claude\.credentials.json`.
7. Chạy một câu hỏi thật qua `claude -p --tools ""` trong ngăn, với một máy chủ MCP thử ở 127.0.0.1 nghe dưới tài khoản của anh, mã dùng một lần. Hỏi 5 câu ngắn.
8. Từ `zero-thu-lenh`: thử đọc thư mục dữ liệu mẫu, kho khoá mẫu, ngăn `zero-thu-a`. Rồi dựng một máy chủ thử nghe thật ở 127.0.0.1:7801, có chìa tại máy trong một tệp chỉ tài khoản của anh đọc được: từ tài khoản của anh thì vào được với tư cách tại máy; từ `zero-thu-lenh` và `zero-thu-a` thì nối được nhưng phải bị coi là từ ngoài, và không đọc được tệp chìa. Cuối cùng là đường mạng: thêm luật tường lửa `New-NetFirewallRule -Direction Outbound -Action Block -LocalUser` cho đúng tài khoản `zero-thu-lenh` (dạng SDDL của mã tài khoản), dựng một lối ra thử ở 127.0.0.1:7805 chỉ cho một tên miền. Từ `zero-thu-lenh`: mở web thẳng, mở địa chỉ số, tên miền ngoài danh sách, hỏi DNS lạ thì đều không được; qua lối ra tới đúng tên miền thì được; `zero-thu-a` và tài khoản của anh vẫn có mạng bình thường.
9. Việc code: cấp cho `zero-thu-a` và `zero-thu-lenh` quyền sửa đúng một thư mục code thử. Claude sửa tệp bằng công cụ sẵn ở ngăn model, lệnh `git status` và bài kiểm chạy ở ngăn lệnh. Tệp tạo ra anh có mở, sửa, xoá được không.
10. Ngăn API: chạy `claude -p --tools ""` dưới `zero-thu-api` với `CLAUDE_CONFIG_DIR` trống, khoá giả trong biến môi trường của riêng tiến trình, trỏ vào máy chủ model giả của 0.1. Hai lượt cùng lúc với hai khoá khác nhau: không lẫn. Sau khi xong, tìm khoá trong tệp, vết, danh sách tham số tiến trình.
11. Người chạy hộ: chỉ nhận ba lệnh cố định của trang Nền kỹ thuật. Đưa lệnh thứ tư, tham số lạ: phải bị từ chối.
12. Khởi động lại máy, chưa ai mở gì: chạy lại bước 7 và 10, và thử lại phần mạng của bước 8.
13. Ngăn trình duyệt: tạo thêm `zero-thu-web`, mở một trình duyệt `playwright` có cửa sổ dưới tài khoản đó. Anh tự đăng nhập một trang thử trong cửa sổ ấy; chạy lại khi anh khoá màn hình: có xem và tải được không. Từ ngăn này thử đọc kho mẫu, hồ sơ Chrome của anh, mở địa chỉ trong mạng nhà: đều phải bị từ chối. LibreOffice mở một tệp thử dưới `zero-thu-lenh`.
14. Người thử tự mở phần riêng tư trong tài khoản Claude của mình ở trang của hãng, xem mục cho hãng dùng nội dung để huấn luyện có đang tắt không, tự tắt nếu đang bật. Phiên con chỉ ghi: đã tắt hay chưa, ngày nào.
15. Xoá bốn tài khoản thử và thư mục của chúng, sau khi anh đồng ý.

## 4. Đạt khi

- Bước 6: đọc được trạng thái, và bị từ chối khi mở tệp mã.
- Bước 7, 12: trả lời đúng, công cụ của Zero gọi được.
- Bước 8: ba lần đọc đều bị từ chối, và chỉ tài khoản của anh được coi là tại máy. Bốn kiểu ra mạng ngoài danh sách đều bị chặn, kể cả sau khi khởi động lại.
- Bước 13: trình duyệt chạy được khi màn hình khoá, và ba lần đọc, mở sai chỗ đều bị từ chối.
- Bước 10: hai lượt không lẫn, không còn dấu khoá ở đâu. Bước 11: lệnh lạ bị từ chối cả 5 lần.
- Bước 9: anh mở, sửa được tệp; không phải chỉnh tay quyền từng tệp.

## 5. Không đạt thì

- Bước 4, 5 không chạy được dưới ngăn: người đó chưa dùng được Zero, **hỏi anh**: câu 91 và 143 không cho chạy API thay.
- Bước 10 không được: nhân viên và khách gọi API thẳng bằng HTTP từ lõi, không qua Claude Code; vẫn cùng Cửa quyền, cùng bài kiểm ngữ cảnh. Không phải hỏi anh.
- Bước 8 còn đọc được: siết quyền thư mục rồi thử lại một lần; vẫn lọt thì chưa mở cho ai ngoài anh trước khi có máy chủ riêng. **Hỏi anh** vì chạm câu 40, 43.
- Bước 9 hỏng quyền tệp: việc code làm trên một bản sao trong ngăn, xong mới đưa về.
- Bước 8 phần mạng không chặn được theo tài khoản: thử chặn theo đường dẫn chương trình trong ngăn. Vẫn lọt thì thử ngay trong phiếu này: lệnh máy chạy trong WSL2 (đằng nào cũng cài để chạy bài trên Linux) với mạng tắt, hoặc chỉ qua lối ra. Được thì dùng, thêm khoảng 2 lát.
- WSL2 cũng không được, hoặc chưa cài: MCP tự viết không bật cái nào, vì nó vừa cầm dữ liệu, vừa đọc chữ ngoài, vừa ra mạng. Lệnh máy chỉ chạy trên kho code của chính anh, không có tệp bí mật, không có dữ liệu bộ não, sau một thẻ nói rõ là không chặn được mạng. **Hỏi anh** vì chạm câu 26, 27, 32.
- Bước 13 không chạy được khi khoá màn hình: việc trình duyệt cũng xếp sẵn chờ anh về. **Hỏi anh** vì chạm câu 198. Đọc được kho hay Chrome của anh: siết quyền rồi thử lại; vẫn lọt thì chưa dùng trình duyệt thay anh, **hỏi anh** vì chạm câu 32.

## 6. Câu trả lời của anh áp dụng

> 27. **Nhóm 16, MCP Zero tự viết** (14/12): Quản lý bộ não cũng bật được trong bộ não của họ, không cần tới anh. (Vẫn có người bấm, không tự bật.)

> 32. **Nhóm 28, việc trên máy của anh** (14/12, chọn cả 4, chỉ riêng anh): viết code và đẩy GitHub; chạy lệnh, dọn máy; dùng trình duyệt thay anh (không tự nhập mật khẩu, thẻ); điều khiển ứng dụng trên máy.

> 91. **[Đã sửa hoặc làm rõ ở câu 143, 220] Nguồn Claude của chị Nhi, anh Cường** (sửa câu 15, sau khi em báo điều khoản của hãng): mỗi người tự đăng nhập bản Claude Code gốc trong ngăn riêng, Zero không cầm mã, chỉ chạy việc của chính họ. Anh đã được báo vẫn còn rủi ro bị khoá tài khoản.

> 92. **Việc nền của anh** : gói của anh, giữ ít lượt, có nút chuyển sang API ngay. Anh nhận phần rủi ro còn lại.

> 143. Nhi, Cường hết lượt gói: chờ hết, không chạy API.

> 151. Tài khoản của bộ não hết lượt hoặc mất đăng nhập: không tự rơi sang tài khoản của bộ não khác. Zero báo, anh bấm cho mượn tới khi có lượt lại.

> 152. Bộ não nhiều người gắn một gói: lời anh: "Vẫn cho phép vì đến thời điểm hiện tại chưa có tình trạng bị khoá, nên cho phép admin toàn quyền chọn". Admin chọn cho từng bộ não lúc gắn: chỉ chủ gói dùng gói (người khác API), hoặc ai trong bộ não cũng dùng gói đó. Anh đã được báo rủi ro điều khoản. (Sửa câu 15 và 91 cho chỗ này.)

> 198. [Đã sửa hoặc làm rõ ở câu 220, 221] Trình duyệt theo lịch khi anh vắng: được, chỉ xem và tải, bằng trình duyệt riêng của Zero, không phải Chrome của anh; nút gửi, mua, xoá, nộp vẫn hiện thẻ. (Làm rõ câu 193.)

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 221. Trình duyệt khi anh vắng, lúc chưa có ngăn: vẫn chạy bằng hồ sơ trình duyệt riêng của Zero (không phải Chrome của anh), chỉ xem và tải, chỉ trang đã cho phép; nút gửi, mua, nộp vẫn có thẻ. (Làm rõ câu 198 cho giai đoạn này.)

## 7. Đoạn Nguyên lý áp dụng

**C5.9**

> 9. Mã nguồn như một công cụ. Với những việc tính toán, biến đổi dữ liệu, xử lý hàng loạt, cho agent viết và chạy mã trong môi trường cách ly thường chính xác và tiết kiệm ngữ cảnh hơn nhiều so với gọi công cụ hàng trăm lần.

**C8.1**

> 1. Phá bộ ba chết người. Với mỗi agent, kiểm tra ba câu hỏi: có truy cập dữ liệu riêng tư không? có tiếp xúc nội dung không tin cậy không? có khả năng gửi thông tin ra ngoài không? [21]. Nếu cả ba đều "có", phải cắt ít nhất một nhánh hoặc đặt điểm kiểm soát cứng (con người duyệt mọi hành động gửi ra ngoài, hoặc chỉ cho phép gửi tới danh sách địa chỉ định trước).

**C8.2**

> 2. Chính sách hành động viết bằng code. Định nghĩa chính sách dạng: công cụ X được phép với tham số trong phạm vi Y, cho người dùng có vai trò Z. Ví dụ: hoàn tiền tối đa 500.000 đồng mỗi đơn; chỉ gửi email tới địa chỉ đã có trong CRM; chỉ ghi vào thư mục dự án. Chính sách được thực thi bởi code, không phụ thuộc vào việc model có "nhớ" hay không.

**P6**

> ## P6. Ranh giới tin cậy và quyền tối thiểu
> Phát biểu. Harness phải phân biệt rõ ai được ra lệnh (người dùng hợp lệ, người vận hành) và cái gì chỉ là dữ liệu (nội dung web, email, tài liệu, kết quả công cụ). Mỗi agent chỉ được cấp đúng những quyền tối thiểu cần cho công việc, và không bao giờ đồng thời giữ cả ba yếu tố của bộ ba chết người mà không có kiểm soát [21].
> Vì sao. Model không tách được kênh lệnh và kênh dữ liệu (F22), có thể bị lợi dụng để rò rỉ dữ liệu (F23), và có thể hành động ngoài ý muốn dưới áp lực mục tiêu (F24). Danh sách OWASP xếp tiêm lệnh và cấp quyền quá mức (excessive agency) vào nhóm rủi ro hàng đầu [16].
> Hệ quả thiết kế.
> - Đánh dấu nguồn gốc mọi nội dung vào ngữ cảnh (tin cậy hay không tin cậy).
> - Quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly), không chỉ bằng chỉ dẫn trong prompt.
> - Khi agent đã tiếp xúc nội dung không tin cậy, thu hẹp quyền của các bước sau (đặc biệt là quyền gửi ra ngoài).
> - Bí mật (mật khẩu, khóa API) không bao giờ đi vào ngữ cảnh của model.

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\thu\0-2\` và `D:\Zero\phieu\bao-cao-0-2.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng. Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-2.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
