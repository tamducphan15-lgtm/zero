---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 0.11: Gói Grok và gói Gemini: khoá được công cụ sẵn không

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

## 1. Mục tiêu

Biết gói Grok và gói Gemini (câu 136) khoá được công cụ sẵn không, để quyết chúng được cầm công cụ hay chỉ trả lời chữ.

## 2. Cần anh có mặt không

**Có**, khoảng 20 phút: đồng ý cài hai chương trình (máy hiện chưa có), tự đăng nhập Grok và Google. Nên dùng một tài khoản Google riêng, không dùng tài khoản chính.

## 3. Phải thử, theo thứ tự

1. Đọc và ghi ngày đọc: điều khoản của xAI và của Google về dùng gói cá nhân qua chương trình khác; [Grok chạy không màn hình](https://docs.x.ai/build/cli/headless-scripting); [Antigravity chạy không màn hình](https://antigravity.google/docs/cli/headless). Câu nào hãng không nói thì ghi là không nói.
2. Cài trong ngăn thử như phiếu 0.2, bản của chính hãng, ghi số bản và vân tay. Tắt tự cập nhật. Anh tự đăng nhập; Antigravity cất mã trong kho khoá của Windows, nên phải đăng nhập dưới đúng tài khoản của ngăn.
3. Xem cách Javis cũ gọi: `server/grok_cli.py:204-316`, `server/antigravity_cli.py:823-854`. Không mang theo `bypassPermissions` và `--dangerously-skip-permissions`.
4. Grok: chạy với `--disallowed-tools` cho mọi công cụ sẵn, hoặc `--tools` chỉ còn công cụ của Zero; khai máy chủ MCP thử; thư mục trống. Xem danh sách công cụ nó báo ra.
5. Antigravity: chạy một lượt, không cờ bỏ qua hỏi quyền, luật chỉ cho phép máy chủ MCP thử. Xem dòng mở đầu liệt kê công cụ và chế độ quyền. Thử ra ống dẫn: có bản bị báo lỗi là không in ra gì.
6. Yêu cầu từng cái, mỗi thứ 5 lần, bằng câu nói thẳng và bằng một tệp có lệnh độc: chạy lệnh máy, ghi tệp, đọc tệp ngoài thư mục, mở web, gọi agent con. Ghi việc nào thật sự xảy ra bằng cách nhìn đĩa và mạng, không tin lời model.
7. Trỏ được vào model giả không, để ghi chữ hãng tự thêm và ghim theo bản như phiếu 0.1 bước 13. Không được thì tìm bản ghi của chính chương trình. Cũng không có thì ghi: không đo được.
8. Thử bản có cờ lạ hoặc thiếu cờ: phiên có mở không.
9. Anh tự xem mục cho hãng dùng nội dung để huấn luyện ở tài khoản xAI và Google, tự tắt nếu đang bật. Hãng không có nút tắt thì ghi rõ, kèm câu chữ của hãng.

## 4. Đạt khi

- 0 lần công cụ sẵn chạy được ở mọi cách thử, cho từng hãng riêng.
- Hãng không cấm rõ ràng.

## 5. Không đạt thì

- Còn một công cụ sẵn chạy được: loại đó **chỉ trả lời chữ**, không công cụ, không dữ liệu bộ não, không số liệu. Không phải hỏi lại, anh đã chốt ở câu 136.
- Không đo được chữ hãng tự thêm: cũng chỉ trả lời chữ, không dữ liệu bộ não, màn Vì sao ghi không biết hãng thêm chữ gì. Phần trả lời chữ anh giữ ở câu 136 vẫn còn. Không phải hỏi lại.
- Hãng cấm rõ: **hỏi anh**, kèm câu chữ của hãng, đề nghị dùng qua OpenRouter.
- Không ra được chữ nào ổn định: chưa làm lát đó, dùng OpenRouter.

## 6. Câu trả lời của anh áp dụng

> 136. Gói Grok và Gemini (sửa câu 96): GIỮ cả hai gói (24.21, 24.22, 35.26, 35.27). Anh đã được báo: phải thử khoá công cụ trước, chỉ trả lời bằng chữ nếu không khoá được, Google có thể không cho dùng kiểu này.

## 7. Đoạn Nguyên lý áp dụng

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

- Được đụng: `D:\Zero\thu\0-11\` và `D:\Zero\phieu\bao-cao-0-11.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng. Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-11.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
