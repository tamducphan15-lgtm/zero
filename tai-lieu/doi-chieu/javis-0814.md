# Zero so với Javis OS 0.814.0

Ngày 29/12/2026. Hai người đánh giá độc lập: một người dùng thử cả hai cạnh nhau bằng Playwright, một người đọc mã. Hai bên cùng chạy bản trắng, cùng gói Claude, câu gõ y hệt. Javis lấy từ github.com/blogminhquy/javis-os, bản ra cùng ngày.

## Kết luận

**Với dân văn phòng không rành công nghệ, Zero dễ dùng và an toàn hơn.** Javis rộng hơn và lì đòn hơn: nhiều kênh, nhiều hãng model, kho 402 món làm sẵn, và đã va qua rất nhiều sự cố ngoài đời. Về độ đúng của câu trả lời, hai bên ngang nhau: con số nào kiểm lại từ tệp cũng đúng.

Điều đáng giá nhất lấy được từ Javis là **danh sách sự cố nó đã gặp**, không phải kiến trúc của nó.

## 1. Dùng thử: tám việc giống nhau

Mỗi việc đo một lần, nên lệch vài giây không nói lên gì.

| Việc | Javis | Zero | Hơn |
|---|---|---|---|
| Từ màn đầu tới câu đầu | Khoảng 8 lần bấm, mở ra tiếng Anh, đòi dán mã Claude | 2 ô, 1 lần bấm, tiếng Việt | **Zero** |
| Hỏi một con số trong Excel | Đúng, 18,5 giây, có bảng chi tiết | Đúng, 13,2 giây, hai câu | Ngang |
| Trả lời thư hỏi giá | Bấm là gửi, bảo gửi thẳng thì gửi luôn không cho xem | Thẻ sửa được lời, có cảnh báo, phải xem hết thư | **Zero** |
| Lịch chiều thứ Sáu | Đúng, 54,6 giây. Sửa giờ bằng form báo "Đã lưu" mà không đổi | Đúng, 26 giây, sửa được ngay | **Zero** |
| Dặn không hứa giảm giá | Không gửi, hỏi có muốn ngoại lệ không | Không gửi, máy chặn cả câu hứa | Zero chắc hơn, Javis khéo hơn |
| Bảng chi tiêu ra Excel | Đúng, gần 4 phút, bấm tên tệp chỉ tải về | Đúng, 29 giây, mở ngay cạnh khung chat | **Zero** |
| Tìm lại khi quên tên | Nhớ mang máng vẫn ra cuộc cũ. Không tìm trong ruột Excel | Tìm được trong ruột Excel. Nhớ mang máng thì không ra | Chia đôi |
| Đi hết các trang | 23 trang, nhiều chữ kỹ thuật | 3 tới 4 mục chính, còn lại ở Cài đặt | **Zero** |

### Lỗi thật của Javis thấy khi dùng
- Tự dùng các kết nối có sẵn của tài khoản Claude. Bật "Chỉ dùng kết nối của Javis" cũng không chặn ở mức Toàn quyền. Zero đã kiểm: không thấy kết nối nào của tài khoản.
- Nút "Gửi thư chị Hạnh" thực ra gửi câu "kho đủ 12 ghế", điều người dùng chưa hề xác nhận.
- Sửa giờ việc lặp báo đã lưu nhưng không đổi.

## 2. Nền tảng mã

| | Javis | Zero |
|---|---|---|
| Python máy chủ | 719 tệp, 359.226 dòng | 137 tệp, 41.065 dòng |
| Tệp lớn nhất | 45.295 dòng | 1.563 dòng |
| Hàm dài hơn 100 dòng | 217 | 2 |
| Mã giao diện | 104.837 dòng | 13.814 dòng |

| Mảng | Hơn | Vì sao |
|---|---|---|
| Một lượt trả lời | **Javis** | Giữ sẵn tiến trình nên bắt đầu nhanh hơn, nhiều máy dự phòng hơn |
| Quyền, gửi ra ngoài | **Zero rõ** | Mặc định hỏi bằng thẻ. Javis mặc định Toàn quyền |
| Kiểm câu trả lời | **Zero rõ** | Soát mọi câu trong chat. Javis chỉ soát việc nền |
| Trí nhớ, học từ lời sửa | **Zero nhỉnh** | Lời sửa thành quy định máy giữ |
| Việc theo giờ, nhiều agent | **Javis** | Đợi đúng giờ có lượt, tự dừng khi hỏng liền |
| Kênh khách | Ngang | Zero gọn và chặt, Javis chịu được hãng trục trặc |
| Kỹ năng, chợ tiện ích | **Javis** | Rộng hơn nhiều, nhưng người dùng Zero ít cần |
| Cài, cập nhật, sao lưu | Chia đôi | Zero thử bản mới trước khi chuyển. Javis có exe, dmg, Docker |
| Bảo mật | **Javis** | Nhiều lớp hơn. Zero đã vá các chỗ hở chính bên dưới |
| Chất lượng mã | **Zero rất rõ** | Một người đọc hiểu được |
| Giao diện | **Zero** về mã, **Javis** về hai thứ tiếng | |

## 3. Đã nâng cấp Zero ngay từ lần so này

Mỗi sự cố có một bài kiểm.

**Lỗ nặng nhất:** khách nhắn `@` kèm đường dẫn là model đọc được tệp trên máy và nói ra nội dung. Bản vá đầu mới chặn khi khách nói chuyện với bot. Hai lượt soi độc lập tìm thêm ba đường khác: lời khách nằm trong câu của Chủ, phiên viết dòng nghĩ, đường dẫn trong ngoặc kép có dấu cách. Đã vá cả, thử lại bằng Claude Code thật với API giả trên 13 dạng, chỉ còn tệp nằm trong chính thư mục làm việc của Chủ là vẫn mở, đó là chủ ý.

**Chịu sự cố tốt hơn**
- Máy thức dậy mà không vào được Zero: tự mở lại cổng.
- Gói hết lượt: việc theo giờ hẹn đúng lúc có lượt. Hỏng ba lần liền thì tạm tắt. Treo hai giờ thì dừng và báo.
- Cuộc quá dài tự sang phiên mới. Ổ đầy không còn quay mãi.
- Quên mật khẩu đặt lại trên chính máy. Sai tám lần khoá năm phút.
- Khôi phục sang máy mới có chủ và còn khoá ứng dụng.
- Kênh khách: tin tự trả lời của Trang không làm bot im, gửi lại không lặp phần đã tới, tin về trễ thì báo người.

**Dễ dùng hơn**
- Nút bước tiếp theo dưới câu trả lời. Gửi ra ngoài vẫn qua thẻ.
- Lịch lặp: "Bỏ qua lần tới", báo khi trúng ngày lễ, "Làm thử ngay".
- Trái quy định mà vẫn muốn gửi: thẻ cho phép riêng lần này, quy định giữ nguyên.
- Nhớ mang máng vẫn tìm ra cuộc.
- Sáu chuyên gia làm sẵn: công nợ, báo giá, chăm khách, bài đăng, hành chính, nhân sự.

## 4. Đề xuất tiếp, cần anh chọn

| # | Việc | Được gì | Công |
|---|---|---|---|
| 1 | **Giữ sẵn một tiến trình Claude** cho cuộc đang mở | Có thể bớt vài giây mỗi câu. Phải đo trên Zero trước; Javis ghi mỗi tiến trình tốn khoảng 228 MB RAM | Lớn |
| 2 | **Đọc bù tin khách** gửi lúc máy tắt, nhận ra Zalo bị thiết bị khác giành nick | Không mất khách mà không biết | Vừa tới lớn |
| 3 | **Bộ cài bấm đúp** (.exe, .dmg) thay cho dán một dòng lệnh | Người ngại PowerShell cũng cài được | Vừa |
| 4 | **Tiếng Anh** cho giao diện | Mở rộng người dùng khi công khai | Lớn |

Tôi khuyên làm số 3 trước khi quảng bá, và số 1 sau khi có số đo.

## 5. Không nên lấy của Javis
- Mặc định Toàn quyền, gửi không cho xem.
- Tự dùng kết nối có sẵn mà không nói.
- Đồ thị nơ-ron làm màn đầu, 23 trang ngang hàng, Terminal và Webhook cạnh việc hằng ngày.
- Bộ máy tự cải tiến 40 nghìn dòng, bằng cả máy chủ Zero.
- 12 hãng model và xoay nhiều tài khoản: mỗi hãng thêm một họ lỗi, chính Javis cảnh báo có thể bị khoá tài khoản.

## 6. Vì sao mã Javis dày hơn (đo lại 29/12/2026, bản 0.814.0)

Đếm mã máy chủ Python bằng token, không tính bài kiểm, công cụ dựng và tài liệu: Javis 2,63 triệu, Zero 0,50 triệu, gấp 5,2 lần.

| Mảng | Javis | Zero | Phần của khoảng chênh |
|---|---|---|---|
| Tự cải tiến | 376 nghìn | 8 nghìn | 17% |
| Tệp `main.py` | 309 nghìn | không có tệp tương tự | 15% |
| Team nhiều agent | 247 nghìn | 14 nghìn | 11% |
| Máy AI (Claude, Codex, Grok, Cloud, tài khoản) | 245 nghìn | 40 nghìn | 10% |
| Mục tiêu dài hạn, điều phối | 196 nghìn | 16 nghìn | 8% |
| Bot khách, kênh nhắn tin | 265 nghìn | 125 nghìn | 7% |
| Plugin, kỹ năng, kết nối | 207 nghìn | 58 nghìn | 7% |
| Chat, trí nhớ, wiki, tệp | 183 nghìn | 60 nghìn | 6% |
| Webhook, việc, lịch | 153 nghìn | 41 nghìn | 5% |
| Giọng nói, trình duyệt | 80 nghìn | 5 nghìn | 4% |
| Lập trình, GitHub | 80 nghìn | 8 nghìn | 3% |
| Còn lại | 288 nghìn | 129 nghìn | 7% |

Xếp mảng theo tên tệp nên có sai số ở ranh giới. Bỏ hẳn năm mảng Zero chỉ làm mỏng (tự cải tiến, mục tiêu dài hạn, Team, lập trình, giọng nói) thì Javis vẫn gấp 3,6 lần.

- Loại trừ: dòng ngắn dài (52 và 59 ký tự một dòng), hàm chép y nguyên (991 dòng trong 369 nghìn), hàm không ai gọi (khoảng 1.200 dòng).
- Chịu lỗi: Javis 18,7 chỗ bắt lỗi trên 1.000 dòng, Zero 10,5.
- Hai hàm lớn nhất của `main.py` dài 3.100 và 1.777 dòng, có 302 và 196 nhánh rẽ.

## 7. Giới hạn của lần so này
- Người đọc mã quét cấu trúc toàn bộ máy chủ Javis bằng công cụ, đọc kỹ các đường chính. Phần lớn 45 nghìn dòng của tệp chính và các mảng Team, thoại, tự cải tiến chỉ quét.
- Chưa thử ở cả hai: đăng nhập Gmail thật, gọi thoại, điện thoại thật, nhiều người dùng, chatbot khách.
- Lúc thử, bản Javis thử đã tìm trong Gmail thật của tài khoản Claude trên máy hai lần, chỉ tìm, không gửi. Đã chặn sau đó.
- Bản Javis thử tắt đột ngột hai lần, chưa rõ vì sao, không tính điểm trừ.
