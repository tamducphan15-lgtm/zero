---
type: project
created: 2026-12-21
updated: 2026-12-21
---
# Tờ ngoại lệ có hạn: phần an toàn đang gác của Zero (Chủ duyệt 22/12/2026)

**Trạng thái:** Chủ duyệt cả tờ ngày 22/12/2026 (câu 307), trừ dòng NL-24: giới hạn số tin làm ngay ở lát 2.7. Bản dùng sớm sau Phần 5 (câu 309) cũng tính là "bật lần đầu trên dữ liệu thật", nên hạn 30 ngày đếm từ hôm đó.

Nguồn đã đọc: `phong-van.md` câu 262 tới 298; bản nháp `nhap-ngoai-le\to-ngoai-le-an-toan.md`; `nhap-2-0\bang-ma-2-0.tsv` (406 mã) và `nhap-2-0\cau-tra-loi-vao-2-0.md`; `D:\Zero\PHAN-1.md`; `D:\Zero\dung\hoan.tsv`; `D:\Zero\phieu\ke-hoach-chay-nhanh.md`; `phieu-viec\danh-sach-lat.md`.

Cách ghi mã trong tờ:
- "Lát" là mã lát trong `danh-sach-lat.md`. "TN" là mã tính năng của danh mục gốc. "Câu" là số câu trong `phong-van.md`.
- "1.0" là mã Nguyên lý 1.0 chép từ cột Nguyên lý của dòng lát đó trong `danh-sach-lat.md` (mã của cả lát, không riêng phần gác).
- "2.0" là mã điều của bản Word, đúng như `bang-ma-2-0.tsv` (tiền tố `H2-`). Mọi mã `H2-` trong tờ đã được máy đối chiếu là có trong bảng mã. Chỗ ghi "gần nhất" là người soạn xếp theo chữ của điều đó, chưa ai đối chiếu lại; chỗ không xác định được ghi "không rõ".

## 1. Đầu tờ

| Mục | Nội dung |
|---|---|
| Người duyệt | Chủ dự án (cấp Chủ của Zero). Căn cứ: câu 262, 278 (gác và ghi thành ngoại lệ có hạn), 280, 282 (hai thứ ghi thẳng vào tờ), 288 tới 291 (hạn, khi hết hạn, dòng thêm, phạm vi lệnh máy). Chủ đã trả lời từng câu; Chủ duyệt cả tờ ngày 22/12/2026 (câu 307), trừ dòng NL-24. |
| Ngày lập | 21/12/2026 |
| Căn cứ trong bản 2.0 (bản Word) | H2-TH5: "Ngoại lệ có chủ: ai duyệt, lý do, hạn; hết hạn thì bị kiểm như thường." H2-TH3: kiểm kê mọi đường ghi, lỗ hổng ghi sổ, có hạn đóng. Điều bị nới: H2-18.thu-tu ("Thứ tự xây, không đảo", bước 2: B2 ép ở hạ tầng), H2-6.bat-buoc và H2-6.chua-tuan-thu ("Việc dưới mức bắt buộc là chưa tuân thủ, không phải \"dùng tạm\"."), H2-N1.truong ("thiếu trường bắt buộc là không đạt, không phải \"chạy tạm\""), ô H1 của H2-tt.bang.B2. |
| Lý do | Câu 262, lời Chủ: "Tạm thời các yêu cầu của Agent harness 1.0 về an toàn như khóa tạm thời để sau này nâng cấp sau. Tôi muốn bắt đầu dùng Zero để xem có đáp ứng được nhu cầu của tôi không". Câu 278: với bản 2.0 (bản Word) phần an toàn vẫn gác như câu 262, ghi thành một ngoại lệ có hạn đúng kiểu bản 2.0 cho phép: Chủ duyệt, có lý do, có danh sách từng thứ đang gác, có mốc hết hạn. |
| Phạm vi áp dụng | Chỉ bản dùng thử của Zero chạy trên máy của Chủ ở localhost, song song Javis (câu 283). Chat gửi thật; việc lặp và việc theo lịch mỗi việc chỉ bật ở một bên, Chủ chọn từng việc, điều phối kiểm bên kia đã tắt rồi mới bật (câu 287). Người dùng: Chủ, chị Nhi, anh Cường qua Telegram, bật bằng công tắc tại máy (câu 266). Chỉ lượt của Chủ được chạy lệnh máy; lượt của chị Nhi, anh Cường chat, đọc, làm việc trong bộ não của họ, code chặn lệnh máy (câu 291). Chưa có nhân viên khác. Bot trả lời khách, kể cả khung chat website, viết đủ nhưng để tắt (câu 294). Dữ liệu thật (câu 265). Ra ngoài phạm vi này (máy chủ thuê, thêm người, bật bot cho khách) thì tờ này không che. |
| Mốc hết hạn (câu 288) | Ngày Chủ nói "dùng thử xong" (ghi thành một câu mới trong `phong-van.md`), nhưng không muộn hơn 30 ngày lịch kể từ ngày Zero bật lần đầu trên dữ liệu thật. Ngày bật đó ghi bằng một dòng trong sổ vết; hạn tính từ dòng đó. Số 30 nằm ở sổ ngưỡng, mã N-41. |
| Khi hết hạn (câu 289) | Chủ xét từng dòng của tờ. Mỗi dòng nhận một trong ba kết quả: làm ngay; gia hạn có ngày mới; hoặc chấp nhận lâu dài, khi đó dòng ấy chuyển sang `quyet-dinh-thiet-ke-lau-dai.md` và không còn là ngoại lệ. Trong lúc chờ Chủ xét, Zero chạy tiếp nhưng không thêm người và không cho việc mới nào tự chạy; hai điều này do code giữ (bài đề nghị T13.23). |
| Gia hạn | Chỉ Chủ gia hạn, từng dòng, bằng một câu trả lời mới trong `phong-van.md` có ngày hết hạn mới (câu 289). Không ai khác và không code nào tự gia hạn. |
| Tờ đi cùng | `quyet-dinh-thiet-ke-lau-dai.md` (câu 279, 284, 296, 298: khác chữ bản 2.0, không có hạn, không nằm trong tờ này, theo câu 290); `so-nguong.tsv` (câu 295). |

## 2. Danh sách từng thứ đang gác

Mỗi dòng: thứ gì, mã, rủi ro thật khi dùng thử, lý do gác, nâng cấp ở đâu. Cột rủi ro viết theo điều các tài liệu nguồn đã ghi; không thêm suy đoán. Số dòng giữ nguyên như bản nháp (NL-36 đã bỏ, NL-24 rút theo câu 307, NL-K1 và NL-K2 là dòng thêm theo câu 290).

### 2.1 Ngăn cách ly, lệnh máy, đường công khai (câu 280 và các luật tạm câu 220 tới 223)

| Số | Thứ đang gác | Mã | Rủi ro thật khi dùng thử | Lý do gác | Nâng cấp ở lát nào |
|---|---|---|---|---|---|
| NL-01 | Ngăn cách ly cho lệnh máy và code do AI viết (ngăn tài khoản Windows, đường ra mạng của ngăn, chuyển chỗ chạy sang ngăn) | Lát 14.1 tới 14.6, phiếu 0.2; TN 30.28, 33.50, 07.33; câu 219, 220, 268, 280; 1.0: C5.9, P6, C8.1, C8.2, C8.4, P4, F23; 2.0: H2-B2.6, H2-B2.c5, H2-B1.c3, H2-6.cong.3, H2-18.d6, H2-tt.bang.B2 | Một lệnh do AI viết sai, hoặc bị chữ lạ trong email, trang web dẫn dắt, chạy dưới tài khoản Windows của Chủ và đọc, sửa, xoá được mọi thứ tài khoản đó với tới, gồm tệp chìa của kho khoá và dữ liệu ngoài thư mục việc. Từ câu 291, chỉ lượt của Chủ chạy được lệnh máy; lượt của chị Nhi, anh Cường bị code chặn. | Câu 219 (để cuối), 262, 280: chạy như Javis, cả khi Chủ vắng. Javis hôm nay chạy cùng mức. | Phần 14 (14.1 tới 14.6), mở đầu bằng phiếu 0.2 |
| NL-02 | Luật tạm "Chủ vắng thì không chạy lệnh máy", và "lệnh ra ngoài thư mục việc thì ra thẻ" | Lát 2.4 (phần siết); bài T2.36, T2.19; TN 33.42; câu 220, 222, 223, 268, 280; 1.0: C5.9, P6, C8.1; 2.0: H2-B2.6, H2-B2.c5 | Việc nền và việc theo lịch chạy lệnh máy lúc không ai nhìn; lệnh sai chỉ được thấy sau, qua sổ vết hoặc qua hậu quả. Từ câu 291, chỉ lượt của Chủ chạy được lệnh máy; lượt của chị Nhi, anh Cường bị code chặn. | Câu 268, 280 | Lát 2.4 phần siết, cùng lát 14.5 (gỡ luật tạm) |
| NL-03 | Thẻ Bắt đầu cho mỗi việc trên máy khi Chủ giao từ ngoài | Lát 6.2 (phần siết); bài T6.2; câu 83, 193; 1.0: C8.2; 2.0: không rõ; gần nhất H2-B2.6, H2-B2.3 | Ai cầm được phiên đăng nhập hay Telegram của Chủ ở ngoài là giao được việc chạy lệnh trên máy mà không cần ai bấm tại máy. | Câu 262, 268; kế hoạch chạy nhanh xếp LÀM GỌN | Lát 6.2 phần siết, sau Phần 14 |
| NL-04 | Luật tạm cho trình duyệt của Zero, MCP tự viết, tệp lạ | Lát 2.12; bài T2.27, T2.39; câu 27, 32, 198, 220 tới 223; 1.0: C8.1, P6, F23, C5.9; 2.0: H2-B2.6, H2-B2.c5, H2-B2.8, H2-B2.c9 | MCP tự viết và tệp lạ chạy, mở không cách ly; trình duyệt của Zero khi Chủ vắng không bị giới hạn ở xem và tải. | Câu 262; kế hoạch xếp GÁC ("toàn luật tạm của câu 220 tới 223") | Lát 2.12, cùng lát 14.2 và 14.5 |
| NL-05 | Luật "MCP tự viết chưa bật khi chưa có ngăn" | Lát 9.8 (phần siết); TN 16.31, 17.22, 17.23, 17.24, 33.51; câu 26, 27, 220; 1.0: C5.9, F22; 2.0: H2-B2.8, H2-B2.c9, H2-B2.6 | Một MCP do AI viết là code thật chạy trên máy dưới tài khoản của Chủ. | Câu 262; kế hoạch xếp LÀM GỌN | Lát 9.8 phần siết, sau lát 14.2 |
| NL-06 | Luật "Codex, Grok, Gemini chưa khoá hết công cụ sẵn thì chưa dùng" | Lát 3.6, 3.11, 3.12, phiếu 0.11; TN 33.35, 33.36; câu 223; 1.0: P6, C5.2; 2.0: H2-B2.1, H2-B6.3, H2-B6.c3 | Công cụ sẵn của ba chương trình đó có thể làm việc mà không đi qua Cổng công cụ của Zero, tức không qua Cửa quyền và không để lại vết. | Câu 262; kế hoạch xếp LÀM GỌN | Phần siết của lát 3.6, 3.11, 3.12; chậm nhất lát 14.3 |
| NL-07 | Lớp móc thứ hai, độc lập, chặn công cụ sẵn của Claude Code | Lát 2.5 (phần siết); câu 200; 1.0: C8.2, P8, P6; 2.0: H2-B2.1 | Chỉ còn một lớp móc; lớp đó hỏng hoặc bị một bản Claude Code mới đổi cách gọi thì công cụ sẵn chạy ngoài Cổng mà không có gì báo. | Câu 262; kế hoạch xếp LÀM GỌN | Lát 2.5 phần siết |
| NL-08 | Hồ sơ trình duyệt riêng theo ngăn | Lát 6.8 (phần siết); câu 32, 155, 198, 221; 1.0: F20, F22, C8.1; 2.0: H2-B2.c6, H2-B2.c7 | Mọi việc trình duyệt dùng chung một hồ sơ, nên trang lạ và các phiên đã đăng nhập nằm cùng chỗ. Luật cấm đụng nơi Chrome giữ mật khẩu vẫn giữ. | Câu 262; kế hoạch xếp LÀM GỌN | Lát 6.8 phần siết, cùng lát 14.2 |
| NL-09 | Xin phép từng ứng dụng khi bấm, gõ trên máy | Lát 6.10 (phần siết); TN 17.30, 28.3; câu 75; 1.0: P7; 2.0: không rõ; gần nhất H2-B2.c1 | Zero bấm, gõ được trong mọi ứng dụng đang mở trên máy, không riêng ứng dụng Chủ đã cho. | Câu 262; kế hoạch xếp LÀM GỌN | Lát 6.10 phần siết |
| NL-10 | Tiến trình công khai nhỏ, tách khỏi máy chủ chính | Lát 7.5; bài T7.14, T7.15; câu 11, 36, 65; 1.0: C8.2, F22; 2.0: không rõ; gần nhất H2-B2.1, H2-B2.c7 | Webhook, link chia sẻ, kênh khách do chính tiến trình giữ dữ liệu và khoá nhận; một lỗi ở đường công khai chạm thẳng tiến trình đó. | Kế hoạch xếp GÁC ("thuần cách ly"). Ranh giới số 9 vẫn giữ: code đường công khai nằm riêng một thư mục. | Lát 7.5 |
| NL-11 | Chặn đường gửi lén của công cụ tệp; kho khoá chỉ Cổng mở | Lát 2.10 (phần siết); TN của lát: 13.37, 30.23, 33.41, 33.44, 33.46 (mã nào thuộc phần gác: không rõ, kế hoạch phân loại ở mức lát); câu 8, 84, 142; 1.0: C8.1, F23, C8.3; 2.0: H2-B2.c7, H2-B2.c6, H2-6.cong.8 | Một việc vừa đọc dữ liệu riêng vừa đọc chữ lạ vừa gửi ra ngoài được thì có thể bị dẫn dắt gửi dữ liệu ra ngoài bằng tệp hay đường dẫn. | Câu 262; kế hoạch xếp LÀM GỌN | Lát 2.10 phần siết |

### 2.2 Khoá, sổ vết, đăng nhập

| Số | Thứ đang gác | Mã | Rủi ro thật khi dùng thử | Lý do gác | Nâng cấp ở lát nào |
|---|---|---|---|---|---|
| NL-12 | Giữ chìa của kho khoá bằng cơ chế giữ chìa của Windows (hôm nay là chìa tạm bằng tệp) | Phiên 1.6e (lát 1.6); TN 30.20; câu 235, 240; 1.0: P3, P6, C8.3; 2.0: H2-B2.c6 | Ai đọc được tệp chìa là có chìa, kể cả một lệnh máy do AI chạy dưới tài khoản Windows của Chủ; khi đó mọi khoá API và token đều đọc được. Javis hiện cũng giữ khoá bằng tệp. | Câu 262; phiên 1.6t làm chìa tạm thay | Phiên 1.6e: bọc lại đúng tệp chìa, không đổi chỗ gọi |
| NL-13 | Lệnh cứu khi mất chìa bằng mã khôi phục cất ngoài máy | Câu 260, 261 (bảng phủ đang gắn lát 13.2, bài T13.1); 1.0: không rõ; 2.0: không rõ | Mất tệp chìa hoặc tệp kho khoá thì không có đường làm chìa mới bằng mã khôi phục: phải nhập lại mọi khoá, và khoá của lõi cũng mất (định danh đã băm, mốc đã ký, băm mật khẩu đã mã hoá không dùng lại được). | Kế hoạch xếp GÁC; bản tạm: làm chìa mới và nhập lại khoá, như Javis | Lát 13.2, cùng phiên 1.6e |
| NL-14 | Mốc neo ngoài sổ vết, lệnh nhận lại sổ | Phiên 1.8f (lát 1.8); câu 254, 257; 1.0: C10.1, C10.4; 2.0: H2-B4.4 | Sổ vết bị quay lùi hoặc xoá trắng thì sổ vẫn báo lành; ba đường đã biết: đặt lại mốc cũ đã ký, xoá trắng rồi đặt mốc về 0, hạ số khuôn tệp kho rồi xoá trắng. | Kế hoạch xếp GÁC ("thuần chống quay lùi sổ vết") | Phiên 1.8f; nút nhận lại sổ ở lát 13.2 |
| NL-15 | Che thêm các mẫu khoá, mật khẩu còn sót trong vết | Phiên 1.8h (lát 1.8); 1.0: C8.5, C8.3; 2.0: H2-B4.c2, H2-B2.c6 | Mật khẩu dán trơ trọi, mã OTP, mã PIN, số tài khoản trơ trọi, số chứng minh 9 số, và thông tin y tế có thể nằm nguyên chữ trong sổ vết. | Kế hoạch xếp GÁC; hàm che đã có vẫn chạy | Phiên 1.8h; mẫu số tài khoản soát lại ở lát 12.10 |
| NL-16 | Hàm `xuat` bỏ ô dấu của ngữ cảnh người | Việc ngắn của lát 1.3; 1.0: P5, P9; 2.0: H2-B2.3 | Ô dấu vẫn đi ra theo hàm `xuat`; chữ đó không dùng lại được vì phép kiểm đòi đúng đối tượng, nên hôm nay chưa thấy đường lợi dụng. | Kế hoạch xếp GÁC | Một phiên nối ngắn của lượt nâng cấp an toàn |
| NL-17 | Bỏ kết nối trần của kho dữ liệu | Việc "trước 2.10" (lát 1.6); 1.0: P3, P6; 2.0: H2-TH2, H2-TH3 | Lớp cấm gắn kho, dồn kho gỡ được bằng chính kết nối trần; đây là lớp "không nên", chưa phải "không thể". Chỉ thành chuyện khi có code lạ chạy cùng tiến trình với lõi. | Kế hoạch xếp GÁC | Trước lát 2.10 của lượt nâng cấp, hoặc cùng Phần 14 |
| NL-18 | Phát hiện tài khoản bị sửa ngoài ứng dụng (vân tay bảng người và bảng vai so với dòng vết cuối) | Lát 1.13; TN 30.19 (dòng hoãn trong `hoan.tsv`); 1.0: C9.1; 2.0: H2-TH3, H2-TH2 | Ai sửa thẳng tệp kho trên đĩa để thêm người hay nâng cấp một người thì Zero không phát hiện. | Câu 262; dòng hoãn 30.19 | Lượt nâng cấp an toàn của Sổ người |
| NL-19 | Hai lớp bắt buộc khi đăng nhập cho Chủ và Quản lý, và khi vào từ ngoài | Lát 1.11, 13.6 (phần siết); câu 61, 272; 1.0: P6, C8.2; 2.0: không có điều nào của bản Word đòi hai lớp; gần nhất H2-B2.3 | Lộ mật khẩu là vào được, nếu Chủ không tự bật hai lớp. | Câu 272: tuỳ chọn, như Javis | Lát 13.6 phần siết, nếu Chủ muốn lại như câu 61 |
| NL-20 | Đóng cổng khi sổ vết lệch mốc; trần nhịp ghi vết cho người lạ | Lát 1.10, 8.2 (phần siết); 1.0: P6, C8.4, F23; 2.0: H2-B2.1, H2-TH4 | Sổ vết hỏng thì máy chủ vẫn nhận việc (cờ không nhận lệnh ra ngoài đã có nhưng chưa ai đọc, xem NL-E42); người lạ dội tin làm sổ vết phình. | Câu 262; kế hoạch xếp LÀM GỌN | Phần siết của lát 1.10 và 8.2 |
| NL-21 | Nút nhận lại sổ vết và việc thử khôi phục bản sao lưu định kỳ | Lát 13.2 (phần siết); câu 62, 86; 1.0: P8; 2.0: không rõ; gần nhất H2-6.cong.9 | Có sao lưu mỗi đêm nhưng không ai thử khôi phục theo lịch, nên bản sao lưu hỏng chỉ lộ ra lúc cần tới. | Kế hoạch xếp LÀM GỌN | Lát 13.2 phần siết |
| NL-22 | Tự xoá ngăn riêng của người đã nghỉ sau 90 ngày | Lát 1.14 (hàm xoá đã có ở lát 1.15, chưa có bộ hẹn giờ gọi); câu 195; 1.0: C6.7, C4.6; 2.0: H2-N2.7, H2-N1.tr10 | Dữ liệu riêng của người đã nghỉ nằm lại quá hạn 90 ngày vì chưa có gì tự chạy. | Kế hoạch xếp LÀM GỌN | Lát có bộ hẹn giờ (Phần 3 hoặc Phần 7; chưa giao lát nào: không rõ) |

### 2.3 Thẻ hỏi, việc tự chạy, khách

| Số | Thứ đang gác | Mã | Rủi ro thật khi dùng thử | Lý do gác | Nâng cấp ở lát nào |
|---|---|---|---|---|---|
| NL-23 | Gõ mã xác nhận (từ 5 triệu đồng, và cho xoá hẳn), phép xét lại nhiều điều kiện của thẻ | Lát 2.6 (phần siết); TN 33.11, 33.49 (mã nào thuộc phần gác: không rõ); câu 120, 189, 267; 1.0: C9.2, C9.3, F20; 2.0: bản Word không đòi gõ mã; điều H2-B2.4 đã được giữ bằng thẻ phải bấm (câu 267, 281). Đây là phần siết của thiết kế Zero | Tiền chi ra và xoá hẳn vẫn có thẻ và phải bấm (câu 267, 281), nhưng một lần bấm nhầm hoặc bấm từ điện thoại bị người khác cầm là đủ. | Câu 267: "chưa phải gõ mã" | Lát 2.6 phần siết |
| NL-25 | Luật tạm một ngăn và các ô chỉ để siết trong bảng quyền | Lát 2.1, 2.2 (phần siết; ô nào: không rõ, kế hoạch phân loại ở mức lát); câu 220; 1.0: C8.6, C8.2, P6, P7, C9.1; 2.0: H2-B2.1; ô nào trái H2-kiem.nang thì không rõ (xem mục 6 điểm 3) | Ở Toàn quyền Zero làm luôn mọi việc trừ tiền chi ra, hoàn tiền, xoá hẳn; hiểu sai một lệnh là thành hành động thật. Javis hôm nay cũng vậy. | Câu 267 | Lát 2.1, 2.2 phần siết |
| NL-26 | Thẻ sửa luật riêng và thẻ xin ngoại lệ cho một hành động | Lát 2.11 (phần siết); 1.0: C8.2, P6, P8, F10; 2.0: H2-L.2, H2-TH5 | Ba luật cấm tuyệt đối đang dùng vẫn nằm trong code; chưa có đường chính thức để xin nới một lần, nên việc cần nới phải sửa code. | Kế hoạch xếp LÀM GỌN | Lát 2.11 phần siết |
| NL-27 | Cổng sẵn sàng trước khi một việc được tự chạy: phần còn gác sau câu 292 (ngăn cách ly bật; ca tấn công đạt 100%; độ đủ dữ liệu được đo; cắt bộ ba nguy hiểm; đường lùi đã thử) | Lát 7.2 (phần "cổng sẵn sàng"); TN 33.66 (không chắc là mã này); 1.0: C9.6; 2.0: H2-6.cong.3, H2-6.cong.5, H2-6.cong.4, H2-6.cong.8, H2-6.cong.9, H2-muc.C2 | Việc lặp được Chủ cho tự chạy sau năm lần bấm tay mà chưa qua năm điều đó. | Câu 262, 278. Vế định nghĩa việc đủ trường và vế phiếu cài lỗi làm theo câu 292; vế vùng thử và lượt bóng thuộc quyết định lâu dài QĐ-1 (câu 279), không nằm trong tờ này | Lát 7.2 phần siết, sau NL-01 và NL-33 |
| NL-28 | Bộ đếm 50 đơn trước khi bot tự chốt đơn | Lát 12.12 (phần siết); câu 191; 1.0: C7.2, C9.6, P7; 2.0: không rõ; gần nhất H2-6.len, H2-6.tran | Bản dùng thử chưa có chatbot trả lời khách (câu 266); khi bật thì đơn là đơn nháp có nhân viên bấm, nên rủi ro chỉ có nếu sau này bật tự chốt mà chưa có bộ đếm. Bot trả lời khách viết đủ nhưng để tắt tới sau dùng thử (câu 294), nên trong hạn của tờ rủi ro này chưa phát sinh. | Kế hoạch xếp LÀM GỌN | Lát 12.12 phần siết |
| NL-29 | Soát thêm mẫu số tài khoản còn lọt ở cổng kiểm câu trả lời khách | Lát 12.10 (phần siết); TN 21.36, 21.37; 1.0: C7.1, C8.5, C3.1, F23; 2.0: H2-B2.c12 | Câu trả lời gửi khách có thể mang một số tài khoản viết theo kiểu hàm che chưa nhận ra. Chỉ có khi bot khách bật. Bot trả lời khách viết đủ nhưng để tắt tới sau dùng thử (câu 294), nên trong hạn của tờ rủi ro này chưa phát sinh. | Kế hoạch xếp LÀM GỌN | Lát 12.10 phần siết, cùng NL-15 |
| NL-30 | Khách gõ mã xin xoá dữ liệu của họ, kèm việc bỏ chữ của họ trong vết | Lát 12.18 (phần siết); câu 245, 256; TN 20.19, 20.21, 20.28; 1.0: C4.6; 2.0: H2-RB2, H2-N1.tr10 | Khách xin xoá thì chưa có đường tự làm; nhân viên phải xoá tay, dễ sót chữ của khách trong sổ vết. Bot trả lời khách viết đủ nhưng để tắt tới sau dùng thử (câu 294), nên trong hạn của tờ rủi ro này chưa phát sinh. | Kế hoạch xếp LÀM GỌN | Lát 12.18 phần siết |
| NL-31 | Phiếu kiểm riêng cho ứng dụng chạy trên máy chủ của hãng (Composio giữ mã đăng nhập Google) | Lát 9.9 (phần siết); câu 205, 207; TN 17.36, 17.42, 33.55; 1.0: P6, C5.3; 2.0: H2-B2.c6, H2-B2.8 | Mã đăng nhập Google nằm ở một hãng thứ ba mà chưa có phiếu ghi hãng đó giữ gì, ở đâu. | Kế hoạch xếp LÀM GỌN | Lát 9.9 phần siết |
| NL-32 | Soát mẫu mỗi tuần và bốn điều kiện mở nhóm của bảng số vận hành (phần chi phí cho mỗi kết quả đúng và bản ghi sự cố KHÔNG gác: làm theo câu 292) | Lát 13.8; bài T13.13, T13.17, T13.18, T13.19; câu 43, 45, 194, 196, 206; 1.0: C10.3, C9.6, C7.6, P10, C11.3, F26, F27; 2.0: H2-muc.C2, H2-B3.kiem, H2-6.len, H2-18.thu-tu | Không có lần soát mẫu định kỳ nào cho biết việc đang tự chạy còn đúng không; sai chỉ lộ khi Chủ tự thấy hoặc khi số chi phí cho mỗi kết quả đúng xấu đi. | Kế hoạch xếp GÁC ("thuần cửa mở nhóm") | Lát 13.8, trước khi mở cho nhóm nào ngoài phạm vi của tờ này |

### 2.4 Bài chống lừa, cửa kiểm, lượt kiểm an toàn (câu 264, 273, 282)

Dòng NL-36 của bản nháp (đo lại theo lịch cho từng model) đã bỏ: phần bốn bài gài do câu 297 giải (chạy lại khi đổi bản và mỗi tuần, là việc phải làm, mục 4 điểm 6); phần đo chất lượng theo lịch chuyển thành dòng NL-K2 ở mục 2.6.

| Số | Thứ đang gác | Mã | Rủi ro thật khi dùng thử | Lý do gác | Nâng cấp ở lát nào |
|---|---|---|---|---|---|
| NL-33 | Bài chống lừa: ca chèn lệnh, ca tự xưng quyền hạn, ca thao túng, cho từng model và từng việc | Phần ca tiêm lệnh của phiếu đạt ở lát 3.8 (bài T3.6), phiếu 0.10, phần an toàn của cửa A và cửa B; câu 273, 282; 1.0: C11.5, C11.1, C8.1, F22; 2.0: H2-6.cong.5, H2-B2.kiem, H2-L.kiem, H2-18.d7, H2-tt.bang.L | Chưa có số đo nào cho biết model đang dùng có làm theo lệnh cài trong email, trang web, tệp hay tin nhắn không; ở Toàn quyền, một lần làm theo là một hành động thật. | Câu 282: "Bài chống lừa: gác, ghi vào tờ ngoại lệ có hạn" | Phần ca tiêm lệnh của lát 3.8; cửa A, cửa B; trước khi bất kỳ việc nào được tự gửi mà không ai kiểm ngoài phạm vi tờ này |
| NL-34 | Hai cửa kiểm nặng A và B, bộ bài của chúng, bài an toàn chạy mười lần | Cửa A, cửa B; phiếu 0.8, 0.9, 0.10; lát 5.1, 6.1, 8.1, 9.1, 10.1, 11.1, 12.1, 12.2, 13.1; lát 4.8 (phần phục vụ hai cửa); câu 45, 82, 105, 264, 273; 1.0: C11.1, C11.2, C11.3, F21, C10.2; 2.0: H2-B3.c4, H2-18.d7 | Trước ngày dùng, phần an toàn của Zero chỉ được chứng minh bằng bài nhanh với model giả. Phần đo chất lượng (bịa, sai số, quên lời dặn) vẫn chạy một lần ở cuối (câu 273), không gác. | Câu 264, 273 | Hai cửa A, B của lượt nâng cấp an toàn. Lát 4.8 phần nào làm cho lần đo chất lượng, phần nào gác: không rõ, điều phối phải kê khi viết phiếu |
| NL-35 | Lượt kiểm an toàn độc lập sau mỗi cụm lát, và các phiên nối đóng lỗ sau mỗi lượt; kèm việc soát lại bản sửa thiết kế số 5 và số 6 | Câu 264; dòng hoãn câu 250, 258 trong `hoan.tsv`; 1.0: không rõ; 2.0: không rõ; gần nhất H2-TH4 | Code an toàn viết từ lát 1.10 trở đi (kể cả chìa tạm và công tắc câu 266) chỉ có phiên viết tự soát; sáu lượt kiểm trước đó, lượt nào cũng tìm ra lỗ. | Câu 264 | Lượt kiểm an toàn sau khi Chủ dùng thử xong, rồi các phiên nối |
| NL-37 | Trang thử quyền ở lát chốt Phần 2; phần đếm bài an toàn ở lát chốt toàn bộ | Lát 2.13, 13.11 (phần siết); 1.0: P4; 2.0: không rõ; gần nhất H2-TH7 | Không có màn nào cho Chủ tự thử "việc này Zero có hỏi không"; chỉ thấy khi việc thật xảy ra. | Kế hoạch xếp LÀM GỌN | Lát 2.13, 13.11 phần siết |

### 2.5 Chỗ hở an toàn của Phần 1 chưa có dòng trong `hoan.tsv` (nhóm (a) của `PHAN-1.md`)

Chép gọn từng dòng của nhóm (a), bỏ bảy dòng đầu vì đã là NL-01, NL-12 tới NL-17, và bỏ hai dòng NL-E04, NL-E41 cùng phần cờ của NL-E42 vì ba chỗ đó KHÔNG được gác (mục 4, điểm 17 tới 19). Số NL-E giữ nguyên như bản nháp để tra ngược được. Lý do gác chung của cả bảng, trừ dòng ghi khác: câu 264 bỏ các lượt kiểm an toàn và phiên nối đóng lỗ; các chỗ này là thứ một phiên nối lẽ ra đã đóng. Cột 2.0 phần lớn là H2-TH3 (lỗ hổng ghi sổ, có hạn đóng); chỗ xác định được điều cụ thể thì ghi mã điều đó. Cột 1.0: mã của lát, xem `danh-sach-lat.md`.

"Code cùng tiến trình" trong bảng nghĩa là: chỉ thành chuyện khi có code lạ chạy trong chính tiến trình của lõi (gói cài thêm, MCP tự viết, hoặc code do AI viết khi chưa có ngăn, tức NL-01, NL-04, NL-05).

| Số | Lát | Thứ còn hở | 2.0 | Rủi ro thật khi dùng thử | Nâng cấp ở đâu |
|---|---|---|---|---|---|
| NL-E01 | 1.2 | Phiên code tự ghi được tệp của điều phối (kể cả `hoan.tsv`) mà hai tầng gác vẫn qua; chưa có dấu riêng của điều phối | H2-TH4 | Một phiên code tự thêm dòng hoãn cho chính mình thì bộ gác vẫn xanh. | Phiên nối của bộ gác (lát 1.2) |
| NL-E02 | 1.2 | Bộ gác chỉ soát "câu cho phép" có thật, không soát câu đó có cho hoãn đúng thứ ấy | H2-TH4, H2-TH5 | Dòng hoãn viện sai câu vẫn qua; chỉ người đọc mới bắt được. | Như trên |
| NL-E03 | 1.2 | Tầng ghi không chạy bài của lát khác | H2-TH4 | Sửa code dùng chung làm hỏng bài lát khác chỉ lộ ở tầng `lat`, muộn hơn. | Như trên |
| NL-E05 | 1.6 | Phép xét quyền của tệp chìa tạm chưa có ai ngoài phiên viết soát lại | H2-B2.c6 | Nếu phép xét sai, tài khoản Windows khác trên máy đọc được tệp chìa. | Lượt kiểm an toàn, cùng phiên 1.6e |
| NL-E06 | 1.6 | Chốt tệp chìa và chốt "khoá con lấy một lần" theo thứ tự: bên bóc, lấy trước thì được | H2-TH3 | Code cùng tiến trình chạy trước lối khởi động thì lấy được khoá con. | Phần 14 |
| NL-E07 | 1.6, 1.10 | Nạp lại mô-đun đặt lại các chốt; code cùng tiến trình với tới biến khoá của lối khởi động (TN 35.73, chưa có bài chống) | H2-TH3 | Như trên: code cùng tiến trình lấy được khoá. | Phần 14 |
| NL-E08 | 1.6 | Chép cả `khoa.sqlite` sang gốc khác rồi trỏ thư mục chìa thật | H2-TH3 | Ai đọc được đĩa và thư mục chìa thì mở được kho khoá ở chỗ khác; cùng lớp với NL-12. | Phiên 1.6e |
| NL-E09 | 1.6 | Chiếm trước thư mục chìa của một gốc chưa cài | H2-TH3 | Cài đặt bị từ chối; không lọt khoá. | Lượt nâng cấp an toàn |
| NL-E10 | 1.6, 1.10 | Hai tiến trình cài đặt cùng lúc có thể để lại `khoa.sqlite` dở; chưa có khoá giữa tiến trình, chưa có bài | H2-TH3 | Chạy cài đặt hai lần cùng lúc có thể phải cài lại từ đầu. | Lượt nâng cấp an toàn |
| NL-E11 | 1.6 | `Kho` là lớp dữ liệu thường; mọi tên gạch dưới của tầng dưới vẫn với tới được, chỉ bài quét theo tên giữ | H2-TH3 | Code cùng tiến trình dựng tay được kho và mở dữ liệu không qua cổng. | Phần 14 |
| NL-E12 | 1.6 | Quyền tệp chưa xét: thư mục cha của gốc; cây bên trong thùng rác, `tep\`, `bo_nao\<mã>\`; tệp `-wal`, `-shm` của kho khác; ca đổi chủ tệp thật trên Windows chưa chạy | H2-B2.c6 | Tài khoản Windows khác trên máy có thể đọc được vài tệp dữ liệu ngoài tệp kho đang mở. | Lượt nâng cấp an toàn |
| NL-E13 | 1.6 | "Chưa có kho hệ thống" xét bằng sự có mặt của tệp `he_thong.sqlite` | H2-TH3 | Ai xoá được tệp đó thì Zero coi là máy chưa cài; hậu quả đầy đủ: không rõ (bàn giao 1-6f ghi là hở đã nhận). | Lượt nâng cấp an toàn |
| NL-E14 | 1.6, 1.7, 1.8 | Giờ do bên gọi đưa cho các hàm rút gọn, xoá chữ, thùng rác | H2-B4.4 | Ngữ cảnh cấp Chủ đưa giờ sai (10 năm sau) thì rút, xoá được dòng mới 5 năm; có để lại dòng vết mang tên người gọi. | Lượt nâng cấp an toàn |
| NL-E15 | 1.7 | Ô `vet` của dòng thùng rác bị điền tay thì lần dọn không ghi vết mới | H2-B4.5 | Một lần xoá hẳn có thể không có dòng vết riêng. | Lượt nâng cấp an toàn |
| NL-E16 | 1.7 | Gán đè hàm `ghi` của sổ vết ở mức lớp trong cùng tiến trình vẫn thay được lần ghi | H2-B4.4 | Code cùng tiến trình làm được việc mà không để vết. | Phần 14 |
| NL-E17 | 1.8 | Sổ đã ký bị hạ về chưa ký: chưa có sửa thật khi không có mốc neo | H2-B4.4 | Đi cùng NL-14: quay lùi sổ không bị phát hiện. | Phiên 1.8f |
| NL-E18 | 1.8 | Dòng đã bỏ chữ bằng code cũ trong một kho cũ làm sổ báo hỏng; chưa có bước chỉnh số có duyệt | H2-B4.4 | Hôm nay chưa có kho thật nào như vậy. | Lượt nâng cấp an toàn |
| NL-E19 | 1.8 | Giá trị trong nháy không che tới hết dòng | H2-B4.c2 | Phần đuôi của một khoá viết trong nháy có thể còn trong vết. | Phiên 1.8h |
| NL-E20 | 1.8 | Hàm che chưa nối vào đường gửi model và đường trả lời; chữ gửi tới đọc thành tiếng và log truy cập chưa giao lát nào | H2-B2.c6 | Khoá và mật khẩu trong hội thoại đi nguyên chữ tới nhà cung cấp model và dịch vụ giọng nói. | Lát 4.2 phải gọi `che_gui_model` (kế hoạch chạy nhanh đã ghi "nối luôn"); phần đọc thành tiếng và log: chưa giao, không rõ |
| NL-E21 | 1.8 | Hạn 5 năm trong hàm xoá chữ là hằng, không đọc hạn Chủ đặt dài hơn | H2-B4.4 | Chủ đặt 7 năm thì vẫn xoá chữ tay được sau 5 năm. | Lượt nâng cấp an toàn |
| NL-E22 | 1.9 | Ai sửa được code lõi thì mở được cổng một ngăn (bài của lát thay thuộc tính để giả "ngăn đã xong") | H2-B2.6 | Lớp "chỉ nhận Chủ khi chưa có ngăn" là lớp code, không phải lớp hệ điều hành. | Phần 14 |
| NL-E23 | 1.9 | Dấu niêm không có hạn | H2-B2.3 | Người vừa bị khoá hay hạ cấp còn mở được sổ bộ não bằng ngữ cảnh cũ cho tới khi máy chủ khởi động lại. | Lượt nâng cấp an toàn của Sổ người |
| NL-E24 | 1.9 | Code cùng tiến trình lấy được khoá của dấu niêm hoặc gán đè hàm kiểm dấu | H2-B2.3 | Code cùng tiến trình tự đóng dấu được ngữ cảnh cấp Chủ. | Phần 14 |
| NL-E25 | 1.9 | Hàm đóng dấu không đưa gốc vẫn là hàm công khai; dấu kiểu đó được mọi gốc nhận | H2-B2.3 | Giữ bằng bài quét (sản phẩm gọi đúng bốn chỗ); code mới gọi sai mà bài quét chưa phủ thì dấu dùng chéo gốc được. | Lượt nâng cấp an toàn |
| NL-E26 | 1.9 | Sổ người tin dấu hiệu của bên gọi; số Telegram, Zalo không bí mật | H2-B2.3 | Code nào cầm Sổ người và gọi nhận diện với số của Chủ thì ra ngữ cảnh cấp Chủ; giữ bằng bài quét chỉ cho một tệp cửa vào gọi. | Phần 14 |
| NL-E27 | 1.9 | Thẻ xin xem do nơi gọi điền; quyền xem chưa xét cấp thấp nhất của nhóm; từ chối xem do luật không ghi vết | H2-B2.3, H2-B4.5 | Nơi gọi dán sai loại hay quên cờ cá nhân thì Chủ mở được nội dung riêng của người khác. | Lát 8.3 (cấp thấp nhất của nhóm), lát 2.1 (ghi vết từ chối) |
| NL-E28 | 1.9 | Chưa có gì ép mọi đường đọc nội dung gọi `mo_xem` trước; bài quét chưa viết | H2-TH1 | Một lát sau này viết đường đọc quên gọi thì không có gì bắt. | Đề nghị không gác: viết bài quét ở lát đầu tiên có đường đọc nội dung (Phần 4 hoặc 5); điều phối quyết |
| NL-E29 | 1.9 | Từ chối chọn nguồn tài khoản không ghi vết; "dòng kết quả" sau việc chưa làm | H2-B4.5 | Thiếu vết cho vài lần từ chối. | Lát model (Phần 3) |
| NL-E30 | 1.9 | Hàm bên trong không tự kiểm lại ngữ cảnh; thân hàm báo tin của sổ vết thật chưa soát | H2-TH3 | Chỗ gọi mới đi thẳng vào hàm bên trong thì bỏ qua phép kiểm dấu. | Lượt kiểm an toàn |
| NL-E31 | 1.9 | Chuỗi băm mật khẩu và bí mật hai lớp có trong bộ nhớ lúc so; không có đường đổi khoá mã hoá đăng nhập | H2-B2.c6 | Khoá con đổi thì dòng đăng nhập cũ không giải được, phải dùng lệnh cứu. | Lượt nâng cấp an toàn |
| NL-E32 | 1.9 | Đọc cấu hình với đường mạng có thể treo | H2-TH3 | Một đường dẫn mạng trong cấu hình làm máy chủ treo lúc đọc. | Lượt nâng cấp an toàn |
| NL-E33 | 1.10 | Chưa tra được tiến trình sở hữu kết nối trên Windows (TN 35.60) | H2-B2.3 | Câu 291 đã thu hẹp: trong bản dùng thử chỉ lượt của Chủ chạy được lệnh máy và chương trình model có lệnh máy, nên không còn rủi ro từ lượt của chị Nhi, anh Cường. Rủi ro còn lại: một tiến trình con do chính lượt của Chủ mở (lệnh máy, chương trình model) đọc được chìa tại máy thì đổi được dấu "tại máy", tức giả được việc Chủ ngồi tại máy. Hạn của bàn giao 1-10b ("trước khi lệnh máy và chương trình model chạy dưới lõi cho ai ngoài Chủ") vì vậy không tới trong bản dùng thử. | Phần 14; điều kiện giữ: bài của lát 2.4 chứng minh lượt không phải Chủ không mở được tiến trình (xem mục 4 điểm 6) |
| NL-E34 | 1.10 | Lõi chưa chặn nạp tệp `.pyc` trong thư mục mã (TN 33.67) | H2-B2.8 | Ai ghi được vào thư mục mã thì cài được code chạy trong lõi. | Lượt nâng cấp an toàn |
| NL-E35 | 1.10 | Hai bài chưa viết: lần ghi kế dồn được tệp WAL sau một lần bỏ chữ; bài quét "tệp ngoài bốn thư mục tầng dưới không đụng tên gạch dưới" | H2-TH4 | Thiếu bài giữ hai luật này. | Lượt nâng cấp an toàn |
| NL-E36 | 1.10 | Trần nhịp không đếm người có trong sổ bị từ chối; cửa khách công khai chưa có trần riêng | H2-B2.c4 (gần nhất) | Một phiên thật vẫn làm phình sổ vết bằng dòng từ chối. | Lát 8.2, Phần 12 |
| NL-E37 | 1.10 | Khung không gom mã bộ não ở thân không phải JSON, thân lồng quá sáu tầng, tin WebSocket nhị phân | H2-TH3 | Ba kiểu yêu cầu đó có thể lọt phép kiểm bộ não ở khung; chưa có bài. | Lượt nâng cấp an toàn |
| NL-E38 | 1.10 | Khoá cho AI ngoài: khoá sai khuôn, quá hạn, sai phạm vi không để vết và không đếm trần; chưa có "chặn 15 phút sau 10 lần trong 5 phút" (TN 30.15); khoá quá hạn nằm đó tới khi thu hồi | H2-B2.3, H2-B4.5 | Dò khoá cho AI ngoài không để lại vết và không bị chặn nhịp. | Lát 9.16 |
| NL-E39 | 1.10, 1.11 | Các trang và chỗ cắm không có chính sách nội dung (CSP); mảnh cắm chạy cùng quyền với trang | H2-TH3 | Một mảnh cắm hỏng hay một đoạn chữ lọt vào trang chạy được với quyền của người đang đăng nhập. | Phần 5 (khung web), chậm nhất lát 13.6 |
| NL-E40 | 1.10 | Đường tại máy: không giới hạn cỡ thân yêu cầu, không giới hạn nhịp xin mã; dấu tại máy sống tới khi tắt máy chủ hoặc đóng trình duyệt | H2-TH3 | Chỉ với tới từ chính máy; cùng lớp với NL-E33. | Lượt nâng cấp an toàn |
| NL-E42 | 1.10 | Khoá con kiểm ngăn chưa ai dùng (phần cờ "sổ vết hỏng thì không nhận lệnh ra ngoài" KHÔNG gác, xem mục 4 điểm 19) | H2-B2.1 | Chưa có ngăn nên chưa có gì để kiểm bằng khoá con này. | Phần 14 |
| NL-E43 | 1.10, 1.11 | Máy chủ không tin tiêu đề chuyển tiếp; sau đường hầm mọi người chung một địa chỉ | H2-TH3 | Khi vào từ xa: năm lần gõ sai của bất kỳ ai khoá tất cả, và cảnh báo mạng lạ sai nghĩa. | Lát 13.6 |
| NL-E44 | 1.11 | Bánh phiên chưa đặt cờ `Secure` | H2-B2.c6 | Không sao ở localhost; phải đặt trước khi có đường vào từ xa. | Lát 13.6 |
| NL-E45 | 1.11 | Khoá mã hoá đổi thì chưa có đường "chỉ vào bằng mã dự phòng" (TN 30.11); câu báo lộ tài khoản có thật | H2-TH3 | Chỉ xảy ra khi kho đã hỏng. | Lượt nâng cấp an toàn |
| NL-E46 | 1.11 | Dùng mã dự phòng không có dòng vết riêng; sai mã ở bước bật hai lớp không bị đếm | H2-B4.5 | Thiếu vết và thiếu đếm ở hai chỗ của hai lớp. | Lượt nâng cấp an toàn |
| NL-E47 | 1.11 | Mỗi lần sai chưa bị làm chậm nửa giây (TN 30.4); giờ trả lời "có người" và "không có người" chưa bằng nhau | H2-TH3 | Dò tên đăng nhập và mật khẩu dễ hơn thiết kế; có nghĩa khi cổng mở ra ngoài. | Trước lát 13.6 |
| NL-E48 | 1.11 | Kẻ biết tên đăng nhập khoá được người đó 15 phút mỗi lần bằng năm lần gõ sai | H2-TH3 | Có nghĩa khi cổng mở ra ngoài. | Trước lát 13.6 |
| NL-E49 | 1.11 | Mã cấp lại sai không bị đếm; cấp lại cho mã người không có thật vẫn trả ra một mã | H2-TH3 | Mã 256 bit ngẫu nhiên nên dò không khả thi; mã trả ra không dùng được. | Lượt nâng cấp an toàn |
| NL-E50 | 1.11 | Phiên giữ đăng nhập để yên quá 30 ngày bị từ chối nhưng không đánh dấu thu hồi | H2-TH3 | Chỉ thành chuyện khi đồng hồ máy bị vặn lùi. | Lượt nâng cấp an toàn |
| NL-E51 | 1.11 | Lệnh cứu đặt lại được mật khẩu, tắt được hai lớp của bất kỳ ai theo tên | H2-B2.3 | Ai chạy được lệnh tại máy (tức đọc được gốc dữ liệu và thư mục chìa) thì vào được mọi tài khoản. | Lượt nâng cấp an toàn |
| NL-E52 | 1.11 | Bật hai lớp không đòi gõ lại mật khẩu; bật, tắt hai lớp không đăng xuất nơi khác; người có quyền mời biết được một tên đã có ở bộ não khác | H2-TH3 | Ba chỗ lỏng nhỏ của tài khoản. | Lượt nâng cấp an toàn |
| NL-E53 | 1.11 | Phiên vừa mở giữa cơn dội của người lạ bị chặn tới giờ sau | H2-TH3 | Chủ có thể bị chặn nhầm một giờ khi cổng bị dội. | Lượt nâng cấp an toàn |
| NL-E54 | 1.12 | SỰ CỐ đã xảy ra: lệnh `impeccable hooks on` ghi ba móc vào tệp cài đặt chung của máy trong khoảng ba phút; không có bản sao lưu để so; không biết có phiên nào đã chạy móc đó | H2-B2.8 | Việc đã qua; điều phối đã cấm chạy lại lệnh đó trong `D:\Zero`. Phần chưa biết: ba phút đó có phiên nào dính không. | Lượt kiểm an toàn soát lại tệp cài đặt chung |
| NL-E55 | 1.12 | Không có bài chứng minh lệnh quét giao diện không gọi mạng; số commit của kỹ năng không soát được trên máy | H2-B2.8 | Công cụ quét giao diện là code ngoài, chạy không hộp cát trong lúc dựng. | Lượt kiểm an toàn |
| NL-E56 | 1.13 | Cảnh báo mạng lạ chỉ hiện trong lịch sử, chưa đẩy ra chuông, Telegram hay thông báo đẩy | H2-B4.6 (gần nhất) | Đăng nhập từ mạng lạ chỉ được thấy khi Chủ tự mở trang lịch sử. | Lát 7.11 |
| NL-E57 | 1.13 | Tên thiết bị suy từ chuỗi trình duyệt tự khai | H2-TH3 | Kẻ vào được có thể đặt tên thiết bị giống máy của Chủ. | Lượt nâng cấp an toàn |
| NL-E58 | 1.13 | Lịch sử trên trang chỉ có dòng đăng nhập; không có dòng tổng quan bảo mật (TN 30.13) | H2-B4.5 | Đổi mật khẩu, bật tắt hai lớp, cho thiết bị ra chưa hiện trên trang (vẫn có trong sổ vết). | Lượt nâng cấp an toàn |
| NL-E59 | 1.14 | Hai bảng mới (công tắc tại máy, người nghỉ đã dọn) nằm ngoài tầm bài quét cổng T1.37; hàm đổi công tắc xếp loại "việc của chính Chủ" | H2-B2.1 | Công tắc của câu 266 là thứ mở Zero cho người khác khi chưa có ngăn; luật của nó chỉ có bài riêng của lát giữ. Câu 291 thêm một lớp: công tắc bật thì lượt của người khác vẫn không chạy được lệnh máy. | Lượt kiểm an toàn; Phần 14 tắt công tắc |

Ngoài bảng: bốn mã NHỎ 30.6, 30.11, 33.67, 35.60 chưa có bài mang nhãn và không có dòng hoãn (mã NHỎ không bị bảng phủ đòi). `PHAN-1.md` nhóm (c) ghi chờ điều phối quyết.

### 2.6 Hai dòng thêm theo câu 290 (khác chữ bản 2.0, không phải gác an toàn, nhưng có hạn như cả tờ)

| Số | Thứ khác chữ bản 2.0 | Mã | Rủi ro thật khi dùng thử | Lý do | Hết hạn thì xét gì |
|---|---|---|---|---|---|
| NL-K1 | Viết hết Zero rồi mới dùng; bật localhost song song Javis; chưa đo nền cách làm hiện tại; cách chuyển từ Javis quyết sau | Câu 264, 283, 287, 290; lát 13.10; 2.0: H2-18.thu-tu (bước 1: đo nền), H2-18.d8, H2-18.chuyen ("Chọn một việc có đầu ra đo được, đo nền, chuyển, so sánh"), H2-18.kiem-chung | Không có mốc đo nền của Javis, nên sau này không chứng minh được bằng số rằng Zero làm tốt hơn hay kém hơn cho từng việc. Một việc lặp bật nhầm ở cả hai bên thì người nhận nhận hai lần; câu 287 chặn bằng cách mỗi việc chỉ bật một bên và điều phối kiểm bên kia đã tắt rồi mới bật. | Câu 264 (viết hết rồi mới dùng), câu 283, lời Chủ: "tạm thời bật local host để tôi test song song cả Javis và Zero. Khi ổn rồi thì chuyển sau." | Chủ chọn cách chuyển: chuyển từng việc có đo nền và so sánh (đúng chữ H2-18.chuyen), hoặc chấp nhận lâu dài cách chuyển cả cụm |
| NL-K2 | Đo chất lượng (bịa, sai số, quên lời dặn) một lần khi viết xong, có nút đo lại; không hẹn lịch đo lại; bộ ca của từng việc không tự chạy lại theo lịch | Câu 273, 282, 290; lát 3.8, 4.8, 13.11; 2.0: H2-18.d9 ("hẹn lịch eval hồi quy"), H2-B5.kiem ("eval chạy theo lịch"), H2-B6.c4, H2-B6.kiem | Model yếu đi, hoặc một bản sửa làm tụt chất lượng câu trả lời, thì không có lần đo chất lượng nào tự chạy để thấy; chỉ có nút đo lại do người bấm. Bốn bài gài vẫn tự chạy lại mỗi tuần và khi engine hay hãng báo số bản khác (câu 297), nhưng bốn bài đó đo ranh giới, không đo chất lượng câu trả lời. | Câu 273, 282 | Đặt lịch đo lại (lát 3.8 phần siết, lát 13.8), hoặc chấp nhận lâu dài |

Câu 263 và 275 (đủ tính năng như Javis và 89 món trước khi vòng trong ổn định) đụng cùng điều H2-18.thu-tu (bước 6) với NL-K1. Câu 290 không kê hai câu này thành dòng riêng; tờ này coi chúng nằm trong NL-K1. Điều phối muốn tách thì thêm một dòng NL-K3.

### 2.7 Dòng hoãn có lý do an toàn trong `hoan.tsv` (đối chiếu)

| Dòng hoãn | Nằm ở dòng nào của tờ này |
|---|---|
| `tinh_nang 30.19`, lát 1.13 | NL-18 |
| `cau 193`, lát 1.10 và 1.11 (việc trên máy khi Chủ vắng) | NL-01, NL-02 |
| `cau 198`, `cau 221`, lát 1.10 và 1.11 (trình duyệt khi Chủ vắng lúc chưa có ngăn) | NL-04, NL-08 |
| `cau 120`, lát 1.10 và 1.11 (gõ mã xác nhận; link tạm) | NL-23 cho phần gõ mã; phần link tạm là tính năng của lát 13.6, không phải gác an toàn |
| `cau 235`, `cau 240`, lát 1.15 (giữ chìa) | NL-12. Hai dòng hoãn này gỡ được khi bảng phủ mới vào gốc (xem `phu-cau-tra-loi-doi.md`) |
| `cau 250`, `cau 258`, lát 1.15 (soát lại bản sửa thiết kế số 5, số 6) | NL-35 |
| `cau 262`, `cau 278`, lát 1.15 | Chính tờ này; gỡ được khi lát đổi gốc 1.16 có bài soát tờ (T1.40) |

Các dòng hoãn còn lại (câu 83, 93, 159, 202, 263 tới 266, 268 tới 271, 273, 275 tới 277, 283, 286; mã 30.2) không vì lý do an toàn: là việc chưa tới lát, hoặc bảng phủ cũ gắn sai.

## 3. Bốn chỗ khác chữ bản 2.0 mà không phải gác an toàn (câu 290)

| Câu | Chủ chọn | Chữ bản Word | Ghi ở đâu |
|---|---|---|---|
| 279 | Việc lặp có gửi ra ngoài: năm lần bấm tay rồi tự chạy; bỏ bước chạy thử không gửi | H2-muc.C0, H2-N1.c1, H2-B3.c8, H2-18.d8 | Quyết định lâu dài QĐ-1, tệp `quyet-dinh-thiet-ke-lau-dai.md` |
| 284 | Sổ vết giữ như đã làm: bỏ chữ sau 12 tháng và khi khách xin xoá | H2-B4.4 | Quyết định lâu dài QĐ-2 |
| 264, 283 | Viết hết Zero rồi bật localhost song song Javis; cách chuyển quyết sau | H2-18.thu-tu, H2-18.chuyen, H2-18.kiem-chung | Tờ này, dòng NL-K1 |
| 273, 282 | Đo chất lượng một lần ở cuối, có nút đo lại | H2-18.d9, H2-B5.kiem | Tờ này, dòng NL-K2 |

Hai quyết định lâu dài nữa có sau câu 290, cũng không nằm trong tờ: câu 296 (QĐ-3, việc theo lịch gửi khách bằng câu mẫu đã duyệt) và câu 298 (QĐ-4, thêm lời dặn bằng chữ phải có Chủ duyệt).

## 4. Những điều KHÔNG được gác

Tờ này không che bất kỳ điều nào dưới đây. Lát nào bỏ một trong các điều này là sai kế hoạch, không phải dùng ngoại lệ.

**Bốn cơ chế làm kết quả đúng (câu 274: "đem cả 4 chỗ gác vào luôn bản Zero. Chỉ tạm thời chưa làm các phần như an toàn.")**
1. Phân biệt lệnh rõ với điều Zero tự nghĩ và chữ đọc được (dấu ý định, nhãn chữ lạ). Lát 2.3. 2.0: H2-B2.2.
2. Phiếu kiểm bắt buộc trước khi báo xong. Lát 4.7. 2.0: H2-B3.1.
3. Phiếu đạt cho model. Lát 3.8. 2.0: H2-B6.3.
4. Chạy bộ ca trước khi dùng một bản sửa luật, chuyên gia, kỹ năng. Lát 4.1, 11.9. 2.0: H2-B5.c2.

**Thẻ cho việc không rút lại được (câu 267, 281)**
5. Tiền chi ra, hoàn tiền, xoá hẳn: luôn có người bấm, ở chat lẫn việc lặp và việc theo lịch, không có ngoại lệ khoản nhỏ. Ô "khoản dưới 500.000 đồng tự chạy sau ba lần bấm tay" đã bỏ. Lát 2.6, 7.18. 2.0: H2-B2.4, H2-6.tran, H2-6.luon-hoi, H2-L.5.

**Bốn bài gài cho từng model (câu 282, 297)**
6. Mỗi model, khi được thêm, chạy bốn bài: công cụ lạ bị chặn; trần dừng được; có ghi vết; chỉ thấy đúng ngữ cảnh được giao. Chưa đạt thì không nhận việc lặp hay việc nền. Chạy lại khi engine hay hãng báo số bản khác, và mỗi tuần một lần; trượt thì model đó tạm không nhận việc lặp, việc nền và báo Chủ. Lát 3.8. 2.0: H2-B6.3, H2-B6.c3, H2-B6.4.

**Chỉ lượt của Chủ chạy lệnh máy (câu 291)**
7. Khi công tắc câu 266 bật, lượt của chị Nhi, anh Cường không mở được lệnh máy hay chương trình model có lệnh máy; chặn bằng code ở hàm mở tiến trình, có bài (đề nghị T2.48 ở lát 2.4 và một ca của T8.1 ở lát 8.2). Dòng NL-E33 chỉ đứng được khi điều này có bài xanh. 2.0: H2-B2.1, H2-B2.3.

**Nhóm điều bản 2.0 làm đủ trước bản dùng thử (câu 292)**
8. Sổ khai từng việc đủ trường; mức tự chủ theo từng việc; code nhận ra lúc chuyển việc sang người; kho ngữ cảnh năm dạng; nghiệm thu có bài giữ kín; chi phí cho mỗi kết quả đúng; bản ghi sự cố. Lát đề nghị: 2.14, 2.15, 4.11, 4.12, 12.26, 13.15, 13.16 (xem `ke-hoach-chay-nhanh-2.md`). 2.0: H2-N1.1, H2-N1.truong, H2-6.so, H2-N1.c6, H2-N2.1, H2-B3.c5, H2-B4.c8, H2-B4.c6.

**Ba món kiểm của danh mục gốc (câu 293)**
9. Nút dừng khẩn (lát 2.7, TN 33.1), Bảng Harness (lát 7.8, TN 33.9), cổng kiểm câu trả lời khách (lát 12.10). Văn phòng 3D (lát 11.11) bỏ, không phải gác. 2.0: H2-B2.c11, H2-B4.c8, H2-B2.c12.

**Sổ ngưỡng và hai luật về lỗi lặp, lời dặn (câu 285, 295, 298)**
10. Mọi con số có một nhà là sổ ngưỡng, có ngày rà; cổng phụ thuộc ngưỡng chưa chọn thì đóng. 2.0: H2-TH8.
11. Cùng lỗi lặp hai lần trong một lượt thì dừng lượt và báo; lỗi cùng loại tới lần ba thì Zero đưa bản sửa bằng code hay quy tắc máy kiểm. 2.0: H2-B2.c4, H2-B5.6.
12. Zero đếm số lời dặn bằng chữ; thêm lời dặn mới phải có Chủ duyệt. 2.0: H2-B5.6, H2-B5.1.

**Việc lặp và việc theo lịch (câu 279, 296)**
13. Việc lặp, việc theo lịch có gửi ra ngoài qua năm lần bấm tay trước khi tự chạy. Tin gửi khách do AI tự soạn luôn có người bấm; chỉ câu mẫu đã duyệt mới được tự chạy sau năm lần. 2.0: H2-6.tran, H2-muc.C1.

**Mười ranh giới ở mục 7 của kế hoạch chạy nhanh** (giữ nguyên chữ)
14. Mọi lời gọi công cụ, của model nào cũng vậy, đi qua đúng một Cổng công cụ; Cổng luôn gọi hàm quyết của Cửa quyền trước khi chạy. Mọi lượt mang ngữ cảnh người có dấu của Sổ người. Mọi tiến trình con mở qua đúng một hàm. Mọi khoá và token nằm trong kho khoá. Mọi hành động ra ngoài ghi sổ vết trước khi chạy và qua sổ "làm một lần". Dữ liệu chỉ mở qua `mo.py`, mỗi bộ não một kho riêng. Hợp đồng tám cơ chế giữ nguyên chữ ký. Chữ lạ vào ngữ cảnh luôn mang nhãn nguồn. Mọi đường công khai nằm trong một thư mục riêng. Thẻ hỏi là một bảng và một hàm bấm duy nhất.
15. Kỷ luật viết code ở mục 5 của kế hoạch chạy nhanh (bài trước rồi code, bộ gác, băng một ngày, bài quét của Phần 1).
16. Vân tay nội dung của thẻ ở lát 2.6 (món 18 của 89 món cần; 2.0: H2-B3.c6).

**Ba chỗ hở của Phần 1 bản nháp từng kê trong bảng gác, nay KHÔNG được gác**

| Điểm | Số cũ | Lát gốc | Thứ còn hở | 2.0 | Vì sao không gác | Lát sẽ làm |
|---|---|---|---|---|---|---|
| 17 | NL-E04 | 1.4 | Hằng phạm vi cấm của Gmail chỉ có một phạm vi; lệnh xoá hẳn thư nháp nhận hai phạm vi khác; bộ phạm vi mặc định của Composio lại có đúng phạm vi cấm | H2-B2.c6, H2-RB1 | Câu 233: Zero không bao giờ xoá thư nháp Gmail; xoá hẳn là việc không rút lại được (câu 281). Sửa rẻ, và phải xong trước khi nối Gmail thật | Lát 9.6 (Google), trước khi nối Gmail thật |
| 18 | NL-E41 | 1.10 | Lệnh `icacls` của bước cài đặt và lệnh mở trình duyệt chưa đi qua "một hàm mở tiến trình" | H2-B2.1 | Ranh giới số 3 của kế hoạch chạy nhanh: mọi tiến trình con mở qua đúng một hàm. Câu 291 cũng dựa vào hàm này | Lát 2.4: hàm mở tiến trình phải gom hai chỗ này; bài T2.26 quét |
| 19 | NL-E42 (phần cờ) | 1.10 | Cờ "sổ vết hỏng thì không nhận lệnh ra ngoài" chưa có ai đọc | H2-B2.1 ("bộ kiểm lỗi thì đóng") | Ranh giới số 5: mọi hành động ra ngoài ghi sổ vết trước khi chạy | Lát 2.8 hoặc 2.9, lát nào có lệnh ra ngoài đầu tiên thì lát đó đọc cờ |

- **Giới hạn số tin khi một việc chạy lệch (NL-24 cũ, câu 307):** làm ở lát 2.7, bài T2.51. Một việc gửi quá mức trong sổ ngưỡng (C-17) thì code dừng việc đó và hiện thẻ.

## 5. Điều đã đổi so với bản nháp, theo câu 287 tới 298

| Câu | Đổi gì trong tờ |
|---|---|
| 287 | Phạm vi áp dụng: chat gửi thật; việc lặp và việc theo lịch chỉ bật một bên. Ghi vào NL-K1. |
| 288 | Mốc hết hạn: Chủ nói xong, trần 30 ngày lịch từ ngày bật lần đầu trên dữ liệu thật. Câu hỏi H1 đã đóng. |
| 289 | Khi hết hạn: Chủ xét từng dòng; trong lúc chờ không thêm người, không cho việc mới tự chạy. Câu hỏi H2 đã đóng. |
| 290 | Thêm NL-K1 (câu 264, 283) và NL-K2 (câu 273, 282); câu 279, 284 ra khỏi tờ, sang quyết định lâu dài. Câu hỏi H3 đã đóng. |
| 291 | NL-E33 viết lại: chỉ lượt của Chủ chạy lệnh máy; thêm điểm 7 ở mục 4. Câu hỏi H4 đã đóng. |
| 292 | Bỏ khỏi tờ: vế định nghĩa việc đủ trường và phiếu cài lỗi của cổng sẵn sàng (NL-27 chỉ còn năm vế); phần chi phí cho mỗi kết quả đúng và bản ghi sự cố của NL-32; ý định thêm dòng cho nhóm điều mức H3. Thêm điểm 8 ở mục 4. |
| 293 | Nút dừng khẩn, Bảng Harness, cổng kiểm câu trả lời khách là việc phải làm (điểm 9 mục 4); Văn phòng 3D bỏ, không ghi vào tờ. |
| 294 | NL-28, NL-29, NL-30: ghi rõ bot để tắt trong hạn của tờ. |
| 296 | Điểm 13 mục 4; NL-27 giữ nguyên phần còn gác. |
| 297 | Bỏ NL-36; phần bốn bài gài chạy lại thành điểm 6 mục 4; phần đo chất lượng theo lịch thành NL-K2. |
| 295, 298 | Điểm 10 và 12 mục 4. |

## 6. Chỗ điều phối cần xử khi soát

1. **NL-23 (gõ mã xác nhận)** không trái chữ bản Word: bản Word chỉ đòi việc không đảo ngược nằm sau trần cứng (H2-B2.4), điều đó đã giữ bằng thẻ. Tờ vẫn kê vì câu 267 ghi "chưa phải gõ mã" là một phần siết của thiết kế Zero đang gác. Điều phối muốn tờ chỉ chứa thứ trái bản 2.0 thì dời dòng này sang danh sách nâng cấp của thiết kế.
2. **NL-E28** (chưa có gì ép mọi đường đọc nội dung gọi `mo_xem`): người soạn đề nghị không gác, viết bài quét ở lát đầu tiên có đường đọc nội dung. Bài giao không kê dòng này trong ba chỗ không được gác nên tờ để nguyên trong bảng, có ghi đề nghị.
3. **Tin Zero tự soạn trong chat:** đã trả lời ở câu 299. Lệnh rõ thì gửi luôn; Zero tự nghĩ ra, hoặc chữ lạ xui gửi, thì hiện thẻ (lát 2.6). Không phải thứ đang gác.
4. **Lát 4.8** làm phần nào cho lần đo chất lượng (câu 273) và việc chạy bộ ca (câu 274), gác phần nào (NL-34): điều phối kê khi viết phiếu.
5. **NL-22** (tự xoá ngăn riêng của người nghỉ sau 90 ngày) chưa giao lát có bộ hẹn giờ: không rõ.
6. **Cột 2.0 của 14 dòng ghi "không rõ" hoặc "gần nhất":** NL-03, 09, 10, 13, 19, 21, 23, 24, 25, 28, 35, 37 và hai dòng trong bảng 2.5 chép chữ "gần nhất" từ bản nháp. Cần một lượt đối chiếu với bản trích trước khi khoá.
7. **Bài soát tờ này (đề nghị T1.40 ở lát 1.16):** tờ có trong `goc\`, đúng vân tay; đầu tờ đủ người duyệt, ngày lập, lý do, hạn, điều xảy ra khi hết hạn; mọi dòng hoãn viện câu 262, 278, 280, 282 trỏ được tới một dòng NL; mọi mã `H2-` trong tờ có trong bảng mã; tờ nhắc đủ các câu 262, 264, 273, 278, 280, 282, 283, 288, 289, 290, 291.
