---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Việc anh tự làm, theo thứ tự

Em không nộp hộ, không cần mật khẩu hay mã nào. Tên nút có thể khác chút vì em chưa đăng nhập để xem. Nguồn: `thu\0-6\nguon.md`.

| Thứ tự | Việc | Mất của anh | Chờ hãng |
|---|---|---|---|
| 1 | Xác minh doanh nghiệp với Meta | 30 phút | Tới 14 ngày làm việc |
| 2 | Xác thực Zalo OA | 20 phút | 2 tới 3 ngày làm việc |
| 3 | Thử Zalo Bot | 15 phút | Không |
| 4 | Gmail loại Personal | 10 phút | Không |
| 5 | App Review của Meta | Để sau | Một tuần tới vài tuần |
| 6 | Bot Telegram cho khách | Để sau, 5 phút | Không |

## 1. Meta: xác minh doanh nghiệp

**Giấy tờ**: giấy đăng ký kinh doanh; một website https đang chạy; điện thoại hoặc email của doanh nghiệp. Tên và địa chỉ phải khớp từng chữ với giấy.

1. Mở https://business.facebook.com/settings/security, chọn đúng doanh nghiệp. Ghi **đã xác minh** thì xong, qua việc 2.
2. Thấy **Bắt đầu xác minh** thì bấm, điền thông tin, tải giấy tờ, chọn cách xác nhận.
3. Không thấy nút: vào https://developers.facebook.com/apps, tạo ứng dụng với mục đích nhắn tin Messenger, nối với doanh nghiệp. Rồi vào Cài đặt, Cơ bản, Xác minh, bấm **Bắt đầu xác minh**.

Chưa có website thì mua tên miền trước, dựng một trang giới thiệu và một trang chính sách riêng tư. Việc 5 cũng cần hai trang này.
Hướng dẫn của Meta: https://www.facebook.com/business/help/2058515294227817

## 2. Zalo OA: xác thực

**Giấy tờ**: giấy đăng ký kinh doanh, đủ trang, có dấu; số căn cước người đại diện. Tên OA khác tên trên giấy thì thêm giấy nhãn hiệu. Ngành có điều kiện, ví dụ khám chữa bệnh, thì thêm giấy phép ngành.

1. Đã có OA: mở https://oa.zalo.me, xem có dấu xác thực chưa. Có rồi thì xong.
2. Chưa có: mở https://oa.zalo.me/manage/register, tạo OA.
3. Mở https://oa.zalo.me/manage/cert/submit, tải giấy tờ, bấm **Nộp xác thực**.

**Chuẩn bị đủ giấy rồi mới tạo OA.** Phải nộp trong 14 ngày từ lúc tạo, quá hạn có thể bị khoá hẳn.
**Chưa mua gói vội.** Gói Tăng trưởng 2,5 triệu đồng một năm, mỗi OA một gói. Đợi tới lúc nối thật: https://zalo.solutions/oa/pricing

## 3. Zalo Bot: thử, không cần giấy tờ

**Tạo bot**
1. Trong Zalo, tìm OA **Zalo Bot Manager**, bấm **Tạo bot**.
2. Đặt tên bắt đầu bằng chữ Bot, ví dụ `Bot Zero Thu`. Zalo nhắn mã bot cho anh. Đừng gửi mã cho ai, kể cả em.

**Chạy lệnh thử**: mở PowerShell, dán từng dòng.
```powershell
cd D:\Zero\thu\0-6
$env:ZALO_BOT_TOKEN = Read-Host "Dan ma bot roi bam Enter"
Clear-Host
python thu_zalo_bot.py kiem
python thu_zalo_bot.py nghe --tra-loi
```
Dòng `kiem` phải hiện chữ ĐẠT. Dòng cuối nghe 10 phút; bot chỉ trả lời đúng cuộc chat vừa nhắn cho nó.

**Nhắn thử**
1. Nhắn riêng cho bot: một câu chữ, một ảnh, một đoạn thoại.
2. Tạo một nhóm thử có anh và một người nữa, anh là trưởng nhóm. Mở Zalo Bot Creator, chọn bot, mục **Mời Bot vào nhóm**, gửi link vào nhóm, bấm link, xác nhận.
3. Trong nhóm, theo thứ tự: một câu không gọi tên; một câu có @ tên bot; bấm Trả lời vào tin của bot; người kia cũng @ tên bot một câu.

**Xem gì**: câu không gọi tên thì không hiện là đúng tài liệu. Câu có @ phải hiện chữ GROUP. Anh và người kia phải ra hai mã người khác nhau.
**Không thấy mục mời vào nhóm**: ghi lại đúng như vậy, đó cũng là kết quả.

**Xong thì** gõ `Remove-Item Env:ZALO_BOT_TOKEN`, đóng cửa sổ. Kết quả ở `D:\Zero\thu\0-6\ket-qua\`, không có nội dung tin, tên người hay mã bot.

## 4. Google: ứng dụng loại Personal

**Giấy tờ**: không. Mỗi tài khoản Google tự làm một lần; Nhi, Cường muốn nối Gmail thì tự làm bằng tài khoản của mình.

1. Đăng nhập đúng tài khoản Google cần nối.
2. Mở https://console.cloud.google.com/auth/overview/personal
3. Chọn loại **Personal**, bật Gmail, Lịch, Drive, Sheets, tạo mã ứng dụng. Giữ tệp mã, chưa gửi cho ai. Tới phần nối Google em chỉ chỗ dán.

Chọn Personal rồi là không đổi được. Không có mục này thì báo em, còn hai đường khác trong báo cáo.

## 5. Meta: App Review, để sau

Chỉ nộp được khi phần Messenger của Zero đã chạy. Cần: việc 1 đã xong, biểu tượng, trang chính sách riêng tư, một video cho mỗi quyền. Em chuẩn bị chữ và kịch bản video, anh quay và bấm nộp.
Hướng dẫn: https://developers.facebook.com/documentation/resp-plat-initiatives/individual-processes/app-review/submission-guide

## 6. Telegram cho khách, để sau

Nhắn @BotFather, gõ `/newbot`, đặt tên. Không cần giấy tờ. Dùng bot riêng, không chung với bot nội bộ. Trước khi mở cho khách, đặt trang chính sách riêng tư trong @BotFather.
