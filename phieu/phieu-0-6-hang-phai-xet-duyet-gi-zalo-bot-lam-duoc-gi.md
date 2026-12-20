---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 0.6: Hãng phải xét duyệt gì, Zalo Bot làm được gì

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trích thêm câu 202.

**Đổi ngày 15/12/2026, 12:30**: phiếu đã chạy; trích thêm câu 220, 221 cho đủ, vì câu 193, 198 đã được hai câu này làm chặt tạm. Kết quả không đổi.

## 1. Mục tiêu

Biết hãng nào phải xét duyệt, cần giấy gì, chờ bao lâu, để anh nộp sớm; và Zalo Bot làm được gì cho câu 93.

## 2. Cần anh có mặt không

Một phần: anh tự nộp hồ sơ, tự tạo bot thử. Phiên con không nộp hộ.

## 3. Phải thử, theo thứ tự

1. Meta: [mức truy cập của Messenger](https://developers.facebook.com/documentation/business-messaging/messenger-platform/overview). Xác nhận: chỉ nhắn cho Trang của chính mình thì có phải duyệt ứng dụng không; bình luận, Threads và Ads cần quyền gì; có phải xác minh doanh nghiệp không.
2. Zalo OA: loại OA nào được gọi API, phí, giấy tờ, thời hạn trả lời khách sau khi khách nhắn.
3. Google: Gmail là quyền hạn chế. Ứng dụng để ở chế độ thử thì đăng nhập [hết hạn sau 7 ngày](https://support.google.com/cloud/answer/15549945). Tìm cách hợp lệ để anh không phải đăng nhập mỗi tuần: tài khoản công ty Google Workspace dùng ứng dụng nội bộ, nộp xét duyệt, hoặc nối qua Composio.
4. Zalo Bot: tạo bot thử. Thử tin chữ, ảnh, giọng nói; **có vào nhóm được không, nhận được tin trong nhóm khi gọi tên và khi không gọi tên không, có mã người gửi từng tin không** (câu 159 cần dùng trong nhóm); có nút bấm không. Tài liệu đã đọc cho thấy một đối một là chắc, nhóm và nút bấm thì chưa thấy.
5. Webhook của từng hãng: cần tên miền HTTPS, tên miền phụ có được không.

## 4. Đạt khi

- Một bảng: hãng, phải nộp gì, ai nộp, chờ bao lâu theo lời hãng, chưa duyệt thì làm được gì, nguồn và ngày đọc.

## 5. Không đạt thì

- Hãng chưa duyệt xong lúc tới phần đó: làm với ứng dụng giả và tài khoản có vai trong ứng dụng, đi tiếp, không chờ. Cửa B ghi kênh đó là chưa kiểm được.
- Zalo Bot không có nút bấm: duyệt thẻ bằng cách trả lời mã bốn số của thẻ, hoặc mở đường dẫn trên web.
- Zalo Bot không vào được nhóm: hỏi anh, vì trái câu 159. Đường thay để đưa anh chọn: nhóm chạy qua nick Zalo cá nhân của shop, đúng cấp từng người.

## 6. Câu trả lời của anh áp dụng

> 26. **Nhóm 16, ứng dụng bắt buộc ở bản đầu** (14/12): POS và MySpa; Google (Gmail, Drive, Lịch, Sheets); Zalo, Facebook, Meta Ads; và anh viết thêm: "Composio, các công cụ phổ biến nhất cho các ngành mà có thể kết nối được MCP trên claude, bên cạnh đó có thể cho phép Zero tự tạo MCP riêng để kết nối các app khác mà chưa có MCP chính thức."
>     - WeWork, Base: có trong lựa chọn, anh không chọn. Không bắt buộc ở bản đầu.

> 36. **Nhóm 20 tới 23, kênh khách** (14/12, chọn cả 4): Zalo cá nhân (đã nêu rủi ro nick bị khoá), Zalo OA, Facebook Messenger kèm bình luận, khung chat trên website. Mức tiền đơn phải gọi người: ô cài đặt cho từng bot (đã nói với anh).

> 61. **[Đã sửa hoặc làm rõ ở câu 83, 120] Vào web từ ngoài** (14/12): một tên miền cho tất cả, không cài gì. Anh và Quản lý bắt buộc xác thực hai lớp. Lệnh máy chỉ mở khi vào từ chính máy anh. (Anh tự mua tên miền.)

> 83. [Đã sửa hoặc làm rõ ở câu 193] **Việc trên máy khi anh ở ngoài** (14/12): được, mỗi việc bấm một thẻ Bắt đầu. Cửa sổ gõ dòng lệnh chỉ ở máy anh. Làm rõ câu 61.

> 93. [Đã sửa hoặc làm rõ ở câu 202] **Người trong bộ não nhắn qua Zalo** : có ở bản đầu, qua Zalo Bot chính thức, xếp cấp như Telegram. (Mã 22.26, 23.10 giữ lại.)

> 120. **Vào từ xa và xác nhận**: CÓ 31.4 link tạm Cloudflare, 33.49 bắt gõ mã để xác nhận (việc nào: hỏi ở câu 125). BỎ 31.7 Tailscale.

> 159. [Đã sửa hoặc làm rõ ở câu 202] Y093 Zalo Bot nội bộ dùng trong nhóm anh cho phép, mỗi người theo cấp, lưu cài đặt không làm mất danh sách nhóm. (Sửa câu 93: không chỉ nhắn riêng.)

> 193. [Đã sửa hoặc làm rõ ở câu 220] Việc trên máy khi anh vắng: chỉ việc bằng tệp và lệnh trong ngăn riêng. Bấm, gõ trong phần mềm kế toán, Zalo thì xếp sẵn, đợi anh ngồi máy.

> 198. [Đã sửa hoặc làm rõ ở câu 220, 221] Trình duyệt theo lịch khi anh vắng: được, chỉ xem và tải, bằng trình duyệt riêng của Zero, không phải Chrome của anh; nút gửi, mua, xoá, nộp vẫn hiện thẻ. (Làm rõ câu 193.)

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 221. Trình duyệt khi anh vắng, lúc chưa có ngăn: vẫn chạy bằng hồ sơ trình duyệt riêng của Zero (không phải Chrome của anh), chỉ xem và tải, chỉ trang đã cho phép; nút gửi, mua, nộp vẫn có thẻ. (Làm rõ câu 198 cho giai đoạn này.)

## 7. Đoạn Nguyên lý áp dụng

**P5**

> ## P5. Hợp đồng rõ ràng
> Phát biểu. Agent làm việc theo một "hợp đồng" tường minh: mục tiêu thật (không chỉ chỉ tiêu), phạm vi được và không được làm, thứ tự ưu tiên khi các mục tiêu xung đột, định nghĩa hoàn thành, và quy tắc khi gặp mơ hồ.
> Vì sao. Model nhạy cảm với diễn đạt (F9), quên ràng buộc khi có quá nhiều (F10), tự đoán ý khi yêu cầu mơ hồ (F11), và đi tắt khi chỉ được giao chỉ tiêu (F17).
> Hệ quả thiết kế.
> - Viết chỉ dẫn ở "độ cao vừa phải": đủ cụ thể để định hướng hành vi, đủ khái quát để model tự xử lý tình huống mới, tránh cả hai cực là quy tắc cứng nhắc và hướng dẫn mơ hồ [8].
> - Giải thích lý do của ràng buộc, không chỉ ra lệnh. Model tuân thủ tốt hơn khi hiểu mục đích, và suy rộng được sang tình huống chưa nêu.
> - Số quy tắc bắt buộc càng ít càng tốt; quy tắc nào quan trọng tới mức không được vi phạm thì chuyển xuống harness để cưỡng chế bằng code (xem P8).
> - Quy tắc rõ ràng cho mơ hồ: khi nào tự quyết với giả định được nêu ra, khi nào phải hỏi.

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\thu\0-6\` và `D:\Zero\phieu\bao-cao-0-6.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-6.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
