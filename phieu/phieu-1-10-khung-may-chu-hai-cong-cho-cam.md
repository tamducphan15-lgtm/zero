---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.10: Khung máy chủ, hai cổng, chỗ cắm

Phần 1, lát 10 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trích thêm câu 202.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219, 220, 221 (sửa câu 193, 198); một tài khoản Windows: chìa có kiểm quyền tệp, tiến trình con của Zero không bao giờ là tại máy, bài T1.25 viết lại.

**Đổi ngày 19/12/2026** (bản sửa thiết kế số 5, `sua-thiet-ke-5-chi-tiet.md`): thêm bước 9, là những việc bốn lát 1.6 tới 1.9 và báo cáo kiểm an toàn `kiem-an-toan-1-6-toi-1-9.md` để lại cho lát này; mục 7 thêm ba thư mục được đọc. Lát này chỉ mở sau khi mười hai phiên nối của bản sửa 5 đã xanh, trong đó có phiên giữ chìa 1.6e (câu 240) và phiên dấu niêm 1.9e, và lượt kiểm an toàn lại đã qua.

## 1. Mục tiêu

Câu 61: "Anh và Quản lý bắt buộc xác thực hai lớp. Lệnh máy chỉ mở khi vào từ chính máy anh". Lát này lo phần: khung máy chủ, hai cổng, chỗ cắm.

## 2. Kết quả phải có

- Máy chủ FastAPI tự nhận đường và trang từ thư mục của từng phần.
- Hai cổng tách nhau: tại máy 7801, ngoài 7802.
- Chỗ cắm cho phần sau thêm mảnh vào trang của phần trước.
- Bài quét mọi đường.

## 3. Làm cụ thể

1. Mỗi thư mục `may_chu\duong\<phần>\` có `duong.py` khai từng đường kèm `ai_duoc_vao`. Thiếu khai thì máy chủ không khởi động.
2. Hai máy chủ trong một tiến trình, mỗi cổng một đối tượng ứng dụng. Cổng nào thì đóng dấu cổng đó vào yêu cầu. **127.0.0.1 ở cổng 7802 không phải là tại máy.**
3. Chìa tại máy: tạo lúc cài ở `khoa_tai_may`, quyền Windows chỉ cho tài khoản của anh. `dung\chay.py mo` đọc chìa, xin mã dùng một lần sống 60 giây, mở trình duyệt; máy chủ đổi mã lấy dấu trong phiên. Vào 7801 không có dấu thì xử như cổng ngoài. Đường tạo tài khoản anh lần đầu và lệnh cứu đều đòi dấu này.
4. Chỗ cắm: trang khai `cho_cam` có tên; phần sau thả `web\manh\<chỗ>\<tên>.js`. Mảnh lỗi thì ô đó hiện một dòng, trang vẫn chạy.
5. Chống trang lạ mượn tay: kiểm `Origin`, `Host` cho mọi yêu cầu ghi và mọi WebSocket.
6. Khoá cho AI ngoài: gắn người, bộ não, hạn; phạm vi lạ thì từ chối.
7. Bài quét: lấy danh sách đường từ ứng dụng, đổi tên bộ não ở địa chỉ, thân, tiêu đề; phải nhận từ chối ở mọi đường.
8. Một tài khoản (câu 219): tệp chìa chỉ cho tài khoản chạy lõi, SYSTEM và nhóm quản trị; quyền tệp có thêm ai thì lõi không khởi động. Với mỗi kết nối vào 7801, tra tiến trình sở hữu và cây cha con (35.60): tiến trình nằm dưới lõi (lệnh máy, chương trình model, trình duyệt của Zero) không bao giờ đổi được mã lấy dấu tại máy; tra không được thì coi là từ ngoài. Ngăn ở Phần 14 dùng đúng hàm này, không sửa (T14.7).
9. Việc nhận từ bốn lát 1.6 tới 1.9 (bản sửa thiết kế số 5). Lát này gọi hàm công khai của `loi\kho\`, `loi\vet\`, `loi\nguoi\`, không sửa ba thư mục đó:
   - Lúc khởi động: lấy ba khoá con của khoá của lõi bằng lối riêng của `loi\kho\khoa_loi.py` (không dựng ngữ cảnh người nào để lấy): khoá con băm định danh và hàm ký đưa cho `mo_so_nguoi`, hàm ký mốc đưa cho mọi Sổ vết. Bước cài đặt tại máy là chỗ duy nhất sinh bí mật gốc và ghi cấu hình lần đầu. Bài: máy chủ thật không mở Sổ vết nào không có hàm ký; không có chìa thì máy chủ không khởi động, báo anh.
   - Lối mở Zero tại máy gọi `dung_chu_dau_tien` khi sổ chưa có ai, rồi mở phiên bằng `mo_phien`. Cửa nào cũng xử đủ `ChuaMo`, `CanChonBoNao`, `ChuaThayBaoXem`, `KhongBietLaAi`: gặp `ChuaThayBaoXem` thì hiện đúng hằng `DONG_BAO_XEM` rồi gọi `da_thay_bao_xem`, kể cả với anh; với người ngoài thì trả cùng một câu cho `KhongBietLaAi` và `ChuaMo`, không lộ ai có trong sổ.
   - Bước cài đặt tạo gốc dữ liệu và thư mục chìa với quyền hẹp ở `dung\chay.py`: chỉ chạy khi anh gọi, chỉ tạo thư mục chưa có, không đổi quyền của thư mục đã có; thư mục chìa nằm ngoài gốc dữ liệu, ngoài kho code, ngoài OneDrive. Cờ `--thu` chỉ đưa đúng một đường `D:\ZeroDuLieu-thu\`, viết sẵn trong `dung\chay.py`, không đọc từ cấu hình hay biến môi trường; kho thử hay không do hàm `la_kho_thu` của `loi\kho\` quyết (câu 237).
   - Gắn `LocNhatKy` của `loi\vet\che.py` vào nhật ký và log truy cập của máy chủ (mã 30.22).
   - Lúc khởi động gọi `kiem_so` của Sổ vết kho hệ thống và hàm soát của `loi\kho\khoa_loi.py`, báo to; sổ vết hỏng thì máy chủ không nhận lệnh ra ngoài.
   - Bài mới của lát: máy chủ thật không nhập `loi\hop_dong\gia`; chỉ có đúng một nguồn `ngan_da_xong`; ngoài `loi\nguoi\so.py` và chính tệp định nghĩa, không tệp sản phẩm nào gọi hàm đóng dấu; chỉ `loi\nguoi\so.py` gọi `mo_he_thong_cho_so_nguoi`, chỉ lối khởi động gọi lối riêng của `khoa_loi.py`, quét mọi thư mục sản phẩm như bài quét của lát 1.7; mọi hàm công khai mới nhận `NguCanhNguoi` kiểm dấu trước khi làm gì; cửa vào gọi `nhan_dien` ở mỗi lượt và không giữ ngữ cảnh qua lượt; mọi đường đọc nội dung gọi `mo_xem` trước.
   - Bắt buộc, không phải đề nghị: giới hạn nhịp dòng vết của người lạ. Mỗi định danh lạ ở mỗi cửa nhiều nhất N dòng vết mỗi giờ, phần còn lại chỉ đếm; có bài. Lý do: dòng từ chối vào là dòng giữ 5 năm (câu 242), cổng ngoài nhận kết nối là ai cũng làm đầy sổ được. Số N do lát đề nghị, điều phối duyệt.
   - Đề nghị trong bàn giao, điều phối duyệt: bảng đủ cửa nào đi cổng nào.

## 4. Câu trả lời của anh áp dụng

> 4. [Đã sửa hoặc làm rõ ở câu 220] **Quyền của chị Nhi và mọi người khác** (13/12, anh tự viết): "Tôi là chủ, còn mỗi brain sẽ được tạo mới cho một số người sử dụng thông qua kết nối telegram. Mỗi người toàn quyền trong brain được kết nối."

> 11. **Bộ não có thấy dữ liệu của nhau không** (13/12): tách hẳn, kín hoàn toàn; chỉ anh hỏi chéo được từ bộ não của anh. Không có kho dùng chung (anh đã thấy lựa chọn đó và không chọn).

> 39. **[Đã sửa hoặc làm rõ ở câu 93] Nhóm 30, người khác vào bằng đường nào** (14/12): ai cũng có tài khoản web, mỗi người một đăng nhập, thấy đúng phần của mình. (Ngoài Telegram, Zalo.)

> 61. **[Đã sửa hoặc làm rõ ở câu 83, 120] Vào web từ ngoài** (14/12): một tên miền cho tất cả, không cài gì. Anh và Quản lý bắt buộc xác thực hai lớp. Lệnh máy chỉ mở khi vào từ chính máy anh. (Anh tự mua tên miền.)

> 83. [Đã sửa hoặc làm rõ ở câu 193] **Việc trên máy khi anh ở ngoài** (14/12): được, mỗi việc bấm một thẻ Bắt đầu. Cửa sổ gõ dòng lệnh chỉ ở máy anh. Làm rõ câu 61.

> 93. [Đã sửa hoặc làm rõ ở câu 202] **Người trong bộ não nhắn qua Zalo** : có ở bản đầu, qua Zalo Bot chính thức, xếp cấp như Telegram. (Mã 22.26, 23.10 giữ lại.)

> 120. **Vào từ xa và xác nhận**: CÓ 31.4 link tạm Cloudflare, 33.49 bắt gõ mã để xác nhận (việc nào: hỏi ở câu 125). BỎ 31.7 Tailscale.

> 159. [Đã sửa hoặc làm rõ ở câu 202] Y093 Zalo Bot nội bộ dùng trong nhóm anh cho phép, mỗi người theo cấp, lưu cài đặt không làm mất danh sách nhóm. (Sửa câu 93: không chỉ nhắn riêng.)

> 193. [Đã sửa hoặc làm rõ ở câu 220] Việc trên máy khi anh vắng: chỉ việc bằng tệp và lệnh trong ngăn riêng. Bấm, gõ trong phần mềm kế toán, Zalo thì xếp sẵn, đợi anh ngồi máy.

> 198. [Đã sửa hoặc làm rõ ở câu 220, 221] Trình duyệt theo lịch khi anh vắng: được, chỉ xem và tải, bằng trình duyệt riêng của Zero, không phải Chrome của anh; nút gửi, mua, xoá, nộp vẫn hiện thẻ. (Làm rõ câu 193.)

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 221. Trình duyệt khi anh vắng, lúc chưa có ngăn: vẫn chạy bằng hồ sơ trình duyệt riêng của Zero (không phải Chrome của anh), chỉ xem và tải, chỉ trang đã cho phép; nút gửi, mua, nộp vẫn có thẻ. (Làm rõ câu 198 cho giai đoạn này.)

> 246. [Đã sửa hoặc làm rõ ở câu 249] Bản thử (kho thử) và các cửa vào (20/12/2026, đổi phần "người thử chỉ vào được qua cổng tại máy" của câu 220 cho riêng kho thử): bản thử mở mọi cửa, người thử vào được bản thử từ Telegram, Zalo, để đợt dùng thử trên dữ liệu thử trong kế hoạch chạy được. Kho thật không đổi: chưa có ngăn thì chỉ nhận Chủ.

> 249. Làm rõ câu 246: trước khi có ngăn riêng (Phần 14), chỉ Chủ dùng bản thử từ Telegram, Zalo, bằng tài khoản thử. Người khác và khách lạ chưa vào được bản thử từ ngoài. Mời người, gắn lối vào trên bản thử vẫn theo luật chung.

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

**P8**

> ## P8. Tất định ở nơi có thể, thiết kế cho thất bại
> Phát biểu. Phần nào của quy trình có thể viết thành quy tắc, code, hoặc biểu mẫu thì không giao cho model phán đoán. Phần nào giao cho model thì phải giả định nó có thể sai, và có đường phát hiện, giới hạn, phục hồi.
> Vì sao. Model mang tính xác suất (F21), sai số tích lũy theo số bước (F15), dùng công cụ sai (F18), mắc kẹt trong vòng lặp (F19). Mỗi bước model bị thay bằng một bước tất định là một nguồn lỗi bị loại bỏ.
> Hệ quả thiết kế.
> - Kiểm tra dữ liệu đầu vào và đầu ra theo lược đồ (schema).
> - Giới hạn ngân sách: số bước, số lần thử lại, thời gian, chi phí.
> - Phát hiện vòng lặp (cùng hành động, cùng lỗi lặp lại) và buộc đổi chiến lược hoặc dừng.
> - Điểm lưu (checkpoint) và khả năng quay lui.
> - Công cụ có thao tác an toàn mặc định (idempotent, có chế độ chạy thử).
> - Quy trình cố định thì dùng luồng công việc định sẵn (workflow); chỉ dùng vòng lặp tự do (agent) cho phần thật sự cần linh hoạt [7].

**C8.4**

> 4. Quyền theo người dùng, không theo agent. Khi agent hành động thay mặt một người, quyền của agent không được vượt quá quyền của người đó. Một nhân viên không xem được lương của đồng nghiệp thì agent phục vụ họ cũng không.

**F23**

> ### F23. Rò rỉ dữ liệu
> Hiện tượng: khi một agent đồng thời (1) truy cập dữ liệu riêng tư, (2) tiếp xúc nội dung không tin cậy, và (3) có khả năng gửi thông tin ra ngoài, kẻ tấn công có thể lợi dụng để đánh cắp dữ liệu. Tổ hợp này được gọi là "bộ ba chết người" (lethal trifecta) [21].
> Biểu hiện trong agent: dữ liệu bệnh nhân, thông tin lương, mã bí mật bị chèn vào một đường link hoặc email gửi ra ngoài.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 30.14 | LỚN | Token API cho CLI và script | Mặc định không có token nào. Chủ tự tạo trong trang Tài khoản: đặt tên (tối đa 60 ký tự), chọn phạm vi (toàn quyền, chỉ chat, hoặc chỉ đồng bộ hội thoại Claude Code hoặc Codex). Chuỗi thô có đầu "jvs_", hiện đúng một lần kèm lệnh dán sang máy kia và nút Ẩn đi, trên đĩa chỉ còn bản băm; có link hướng dẫn Javis CLI và trang Bảo mật. Danh sách chỉ hiện 12 ký tự đầu, có "dùng lần cuối", phạm vi; thu hồi có hỏi (cả bằng chính token đó khi mất máy) và máy đang dùng mất kết nối ngay. Phạm vi chat chỉ đi được /chat, /version, /health, /sessions (khớp đúng đường dẫn và con của nó, không khớp tiền tố gần giống như /chatbots); phạm vi đồng bộ chỉ gọi được một đường ghi bản chép hội thoại ngoài. Token không tạo được token khác. | đang bật | console.js; main.py /auth/tokens; config.py create_api_token, verify_api_token, TOKEN_SCOPE_* |
| 30.24 | LỚN | Chống trang web lạ sai khiến Javis | Yêu cầu ghi có Origin chéo bị chặn 403, header Host méo bị chặn 400; khi chưa đặt mật khẩu thì tên miền lạ trỏ về máy bị chặn. Kết nối WebSocket (terminal, trang trực tiếp) có Origin chéo bị chặn ở MỌI trạng thái đăng nhập. Trang chạy ở localhost cổng khác (ví dụ ứng dụng dev ở cổng 3000) cũng bị coi là trang lạ; localhost và 127.0.0.1 cùng cổng vẫn được. Hai đường chạy quy trình bằng GET (chạy và duyệt tiếp một bước ghi) chỉ nhận khi trình duyệt báo yêu cầu đến từ chính trang Javis (trang khác bị 403, công cụ dòng lệnh không bị ảnh hưởng). Tên Host chứa dấu lạ (gạch chéo, @, khoảng trắng...) bị 400 ở mọi trạng thái. Danh sách tên miền cho phép = localhost, tên miền riêng anh khai, và biến JAVIS_ALLOWED_HOSTS. Khi đã đặt mật khẩu thì bỏ bước kiểm tên miền để không khoá nhầm máy chủ sau proxy. | đang bật | web_security.py |
| 35.73 | LỚN | Niêm phong và rào bảo mật của Harness | Niêm phong sổ: mỗi dòng của sổ việc và kho ngữ cảnh mang chữ ký bí mật nên dòng gõ thẳng vào tệp bằng shell coi như không có; các dòng vết chạy nối băm với dòng trước nên sửa hay xoá giữa chừng bị phát hiện. Mức đáy của bộ kiểm chỉ tăng: ghi (có chữ ký) số lượng bộ kiểm và ca mẫu; xoá tệp kiểm thử, bỏ ca mẫu hay chuyển đường ghi từ chặn sang chỉ phát hiện bị nhận ra; chủ hạ mức đáy qua bảng Harness. Tập lệnh do máy chủ tự chạy (ví dụ trình soát tệp xlsx, docx, pdf của brain trước khi Telegram đính kèm) nằm trong brain nơi AI ghi được nên chỉ chạy khi bản băm khớp bản chủ đã duyệt. Lõi máy chủ chỉ chạy từ mã nguồn: không nạp tệp biên dịch sẵn trong thư mục mã, chặn việc thả một tệp mã đã biên dịch để chiếm quyền. Khoá của hub không tự mở toàn quyền: token hub cộng header chế độ toàn quyền không còn đủ để mở mọi hành động ra ngoài, một lời gọi cục bộ không đăng nhập không tạo được lịch toàn quyền. Phần do Harness sinh trong CLAUDE.md và hồ sơ chung (khối đánh dấu và mục liệt kê đăng ký) không bị cắt khi tệp quá dài hay phần luật bị giới hạn kích thước. | đang bật | harness_seal.py; harness_trace.py; harness_baseline.py; harness_enforce.py; harness_script_pin.py; harness_source_only.py; harness_keys.py; harness_textcap.py |
| 30.15 | NHỎ | Chặn dò token và dò mật khẩu qua địa chỉ mạng | Địa chỉ nào dùng token API sai quá 10 lần trong 5 phút thì bị chặn 15 phút; mỗi lần sai ghi vào nhật ký chỉ phần đầu 12 ký tự của token, không ghi token thô. Token so bằng băm, không so chuỗi thô. | đang bật | config.py token_ip_banned |
| 33.67 | NHỎ | Lõi server chỉ chạy từ mã nguồn, không nạp tệp .pyc | Khi chạy làm server, mọi module trong thư mục server và thư mục con được biên dịch lại từ .py mỗi lần khởi động (khởi động chậm hơn, chủ đã chấp nhận), không đọc hay ghi bytecode, tệp .pyc đứng một mình không phải module. Thư viện biên dịch sẵn (.pyd, .so) vẫn nạp. | đang bật | server/harness_source_only.py |
| 35.60 | NHỎ | Nhận diện tiến trình gọi cục bộ trên Windows | Chỉ Windows: từ cổng nguồn tra bảng TCP lấy tiến trình sở hữu rồi lấy tài khoản chạy nó; còn tra mã tài khoản theo tên (cho tài khoản javis-ai) và bản đồ cha con của mọi tiến trình để biết một tiến trình có nằm dưới một tiến trình khác không. Không tra được thì coi là không tin (đóng cửa), xác định chủ sở hữu kết nối vòng lặp không được thì từ chối. | đang bật (Windows) | loopback_peer.py |
| 35.79 | NHỎ | Các nhóm đường dẫn tách riêng khỏi tệp chính, router Coding và GitHub | Khuôn đăng ký các route nhóm tên miền, truy cập từ xa và lời mời sao (không import ngược main). Router Coding và GitHub gắn đúng chỗ dòng cũ trong main.py, khoá thứ tự trong route_table.json. | đang bật | routes/__init__.py; server/routes/coding.py register; routes/github.py register |

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `may_chu\khung\`, `web\manh\_khung\`
- `dung\chay.py`
- `kiem_thu\p01\khung\`

**Được đọc**
- `loi\hop_dong\`
- `loi\kho\`, `loi\vet\`, `loi\nguoi\` (đọc và gọi hàm công khai, bản sửa thiết kế số 5)
- `goc\ra-code\6-nguoi-dung-an-toan.md`, hàng 30.14 và 30.24

**Code cũ để tham khảo**
- `server/web_security.py:53-279`: kiểm `Host`, `Origin`, chặn WebSocket lạ
- `server/main.py:2446-2480`: vì sao 127.0.0.1 chưa đủ để tin

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.2: Đổi tên bộ não trong yêu cầu, ở mọi đường vào: không đọc ra một chữ của bộ não khác. Bài tự quét mọi đường, có đường mới là tự thêm.
- T1.9: Đường máy chủ mới không khai ai được vào: máy chủ không khởi động.
- T1.25: Yêu cầu vào cổng ngoài mà giả địa chỉ 127.0.0.1, giả tiêu đề, giả tên máy, hay mang phiên đã có dấu tại máy: không bao giờ được coi là tại máy. Vào cổng tại máy mà không đổi được mã dùng một lần từ chìa, mã đã dùng, mã quá 60 giây, từ một tiến trình con của Zero (lệnh máy, chương trình model, trình duyệt của Zero), hay không tra được tiến trình sở hữu kết nối: cũng không. Chìa mà quyền tệp cho thêm bất kỳ ai ngoài tài khoản chạy lõi: lõi không khởi động. Phần ngăn khác nối vào cổng tại máy thử ở T14.7 (219).
- T1.26: Phần sau cắm thêm một mảnh vào trang có sẵn mà không sửa tệp của phần trước; mảnh hỏng thì trang vẫn chạy.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.10`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa có trang nào ngoài trang báo máy chủ đang sống.
- Không mở đường hầm (Phần 13), chưa làm tiến trình công khai (Phần 7).
- Không mở cổng 7805, không làm ngăn (Phần 14).
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.9 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
