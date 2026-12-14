---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Báo cáo phiếu 0.6

Tra cứu ngày 14/12/2026 trên trang của hãng. Chưa đăng nhập, chưa tạo tài khoản hay bot, chưa nộp gì. Mã M, Z, B, G, C, T, L là nguồn trong `thu\0-6\nguon.md`.

**Kết luận**: chỉ Meta và Zalo OA bắt anh chờ. Gmail có đường không phải xét duyệt, không hết hạn 7 ngày. Zalo Bot có chế độ nhóm nhưng là Beta, không có nút bấm; phải thử thật mới chắc.

## 1. Hãng nào phải nộp gì

Người nộp là anh, ở mọi dòng.

| Hãng | Phải nộp | Chờ, theo lời hãng | Chưa duyệt thì làm được gì | Nguồn |
|---|---|---|---|---|
| Messenger, bình luận Trang | Xác minh doanh nghiệp, rồi App Review | Doanh nghiệp: tới 14 ngày làm việc. App Review: chỗ ghi một tuần, chỗ ghi tới vài tuần | Nhắn và thử với người có vai trong ứng dụng | M2, M3, M6 tới M10 |
| Threads | Như trên, quyền riêng của Threads | Như trên | Thử với tài khoản Threads được mời. Webhook thì chưa | M11, M12 |
| Meta Ads, tài khoản của mình | Không | Không | Đọc và sửa được ngay, nhịp gọi bị giới hạn | M14 |
| Zalo OA | Xác thực OA bằng giấy đăng ký kinh doanh, rồi mua gói Tăng trưởng 2,5 triệu đồng/năm mỗi OA | 2 tới 3 ngày làm việc, có khi lâu hơn | Không dùng được API | Z1, Z3, Z4 |
| Zalo Bot | Không thấy yêu cầu | Không | Dùng được ngay | B7 |
| Gmail, Drive, Lịch, Sheets | Không, nếu dùng loại Personal | Không | Dùng được ngay | G1, G2, G5 |
| Telegram cho khách | Không; cần chính sách riêng tư | Không | Dùng được ngay | T1, T2 |

**Tài liệu Meta tự trái nhau**: trang tổng quan nói chỉ nhắn cho Trang của mình thì khỏi App Review (M1). Trang webhook, mới hơn, nói muốn nhận tin của khách thì phải có (M2). Em tính theo trang chặt hơn.

**App Review chưa nộp sớm được**: Meta đòi ứng dụng đã làm xong, video từng quyền và một lần gọi thử thật (M8). Nộp sớm được chỉ có xác minh doanh nghiệp.

## 2. Zalo Bot

| Hỏi | Tài liệu nói | Chắc tới đâu |
|---|---|---|
| Vào nhóm | Có, tối đa 3 nhóm, trưởng nhóm bấm thêm | **Chưa chắc**: trang chủ ghi Beta, trang hướng dẫn (3/6/2026) ghi còn thử nội bộ |
| Gọi tên, không gọi tên | Chỉ nhận khi được @ tên hoặc khi có người trả lời tin của bot | Cần thử |
| Mã người gửi từng tin | Có, trường bắt buộc | Mẫu chỉ có chat riêng, nhóm cần thử |
| Nút bấm | Không có API nào | Chắc theo tài liệu |
| Ảnh, thoại, tệp | Nhận và gửi được | Cần thử |
| Giới hạn bản miễn phí | 3 bot, 50 người mỗi bot, 3.000 tin gửi/tháng | Gói trả tiền chưa bán |

Đường lui của phiếu dùng được: duyệt bằng mã bốn số hoặc mở link web. Nguồn: B1 tới B7.

## 3. Gmail không phải đăng nhập mỗi tuần

1. **Nên dùng: loại Personal.** Mỗi người tự tạo một cái cho tài khoản Google của mình. Không xét duyệt, không hạn 7 ngày. Không đổi được từ ứng dụng đã tạo, phải tạo mới.
2. Có Google Workspace: loại Internal, cả công ty dùng chung.
3. Một ứng dụng dưới 100 người, bấm Publish, không xác minh: Google cho phép, mỗi người gặp một màn cảnh báo.
4. Không nên: xin xét duyệt đầy đủ (vài tuần, đánh giá bảo mật mỗi năm), hoặc Composio cho Gmail (mã đăng nhập nằm ở Composio, mặc định xin cả quyền xoá hẳn thư).

Cách nào thì đổi mật khẩu Google hoặc 6 tháng không dùng cũng phải đăng nhập lại (G4). Chưa thử thật.

## 4. Thời gian trả lời khách, và ghi là máy

| Kênh | Máy được trả lời tới khi nào | Ghi là máy |
|---|---|---|
| Messenger | 24 giờ từ tin cuối của khách. Sau đó chỉ người thật trả lời tay, tới 7 ngày, và phải xin duyệt nhãn này | **Bắt buộc khi luật yêu cầu**: đầu cuộc chat, sau quãng nghỉ dài, khi chuyển từ người sang máy |
| Bình luận Trang | Nhắn riêng đúng một tin, trong 7 ngày | Như Messenger |
| Zalo OA | 7 ngày qua API; sau 48 giờ tính tiền. Nhân viên trên trang OA: 365 ngày | Không thấy Zalo ghi |
| Zalo Bot | Không thấy ghi | **Bắt buộc**, điều khoản ghi thẳng (B5) |
| Telegram | Không thấy ghi; khách phải nhắn trước | Không thấy ghi; Telegram tự hiện chữ "bot" |
| Threads | Không thấy ghi; 1.000 câu mỗi ngày | Không thấy ghi riêng |

Luật Trí tuệ nhân tạo, Điều 11, đòi cho người dùng biết, không phân biệt kênh. Nguồn thứ cấp (L1), vẫn cần người rành luật xác nhận.

## 5. Webhook

Đều cần https, vào được từ Internet. Tên miền phụ: Zalo OA ghi rõ là được; Meta không ghi, chỉ đòi chứng chỉ thật. Phải trả lời nhanh: Zalo OA 2 giây, Messenger 5 giây.

## 6. Lệnh đã chạy

`python thu\0-6\dien_tap.py`: 8 bài đạt, với máy giả. Chỉ chứng minh lệnh thử chạy đúng và không lộ mã bot, **không** chứng minh Zalo làm được gì. Lệnh thật `thu_zalo_bot.py` chờ anh tạo bot.

## 7. Chỗ phải đổi hoặc phải hỏi anh

1. **Câu 186, bài T12.30** (nói là AI một lần rồi thôi): nơi luật bắt báo là máy, Meta đòi báo lại sau quãng nghỉ dài và khi nhân viên trả cuộc chat về cho máy. Hỏi anh, và hỏi người rành luật.
2. **Câu 159**: nhóm Zalo Bot là Beta, 3 nhóm, phải @ tên. Không vào được thì hỏi anh đường thay.
3. **Câu 93**: bản miễn phí chỉ 3 bot, 50 người mỗi bot. Nhiều hơn 3 bộ não thì thiếu bot.
4. **Kế hoạch, dòng nộp sớm**: muốn có App Review sớm thì phần Messenger phải làm xong sớm hơn.
5. **Thẻ duyệt 24 giờ** (câu 51): với khách Messenger, duyệt trễ là hết giờ gửi. Thẻ đó phải hết hạn trước.
6. **Máy tắt**: Zalo OA gửi lại trong khoảng 1 giờ rồi ngừng hẳn, phải vào bật lại. Cửa nhận tin không nên chỉ nằm trên máy anh.
7. **Câu 26**: Google không nên đi qua Composio.

**Đạt theo mục 4 của phiếu**: có bảng. **Chưa đạt**: bước 4, chờ bot thử của anh.
