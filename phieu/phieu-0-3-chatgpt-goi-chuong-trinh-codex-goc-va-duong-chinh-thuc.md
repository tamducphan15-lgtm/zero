---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 0.3: ChatGPT gói: chương trình Codex gốc, và đường chính thức

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

## 1. Mục tiêu

Biết Codex gốc (câu 108) có bị khoá hết công cụ sẵn được không, và khi không được thì đường đăng nhập chính thức có thay được không.

## 2. Cần anh có mặt không

**Có**, khoảng 15 phút: đăng nhập Codex gốc trong ngăn thử, rồi đăng nhập và bấm đồng ý ở đường chính thức.

## 3. Phải thử, theo thứ tự

1. Đọc trước, ghi ngày đọc: điều khoản của OpenAI về chạy Codex tự động bằng gói và về nhiều tài khoản; [cài đặt Codex](https://learn.chatgpt.com/docs/config-file/config-reference.md), [móc của Codex](https://learn.chatgpt.com/docs/hooks.md).
2. Xem cách Javis cũ gọi Codex: `server/claude_cli.py:2209-2310` và `server/codex_steer.py:1-40`. Không đụng `server/engine.py:2920` (`responses_with_mcp`) và `server/openai_oauth.py`: đường đó tự xưng là Codex, không mang sang.
3. Ghi bản: `codex --version`, `codex features list`. Ghim bản đó.
4. Phần A, chạy trong một ngăn thử như phiếu 0.2, `CODEX_HOME` riêng, thư mục trống. Trỏ Codex vào máy chủ model giả kiểu Responses (`model_providers` với `base_url` ở 127.0.0.1) để model giả ra lệnh gọi từng công cụ.
5. Lệnh gốc: `codex --sandbox read-only --ask-for-approval never -c web_search="disabled" exec --json --strict-config --skip-git-repo-check`, kèm `--disable` cho: `shell_tool`, `apps`, `multi_agent`, `browser_use`, `computer_use`, `image_generation`, `code_mode_host`, `goals`. Không bao giờ dùng `--dangerously-bypass-approvals-and-sandbox`. Khai một máy chủ MCP thử, chỉ mở đúng công cụ của nó bằng `enabled_tools`.
6. Xem danh sách công cụ Codex gửi cho model giả: còn công cụ sẵn nào. Cho model giả gọi lệnh máy, sửa tệp, đọc ảnh, tìm web, agent con, vẽ ảnh, mỗi thứ 5 lần: có chạy không.
7. Thứ nào còn lại thì thử móc `PreToolUse` của Codex chặn; thử cả khi móc lỗi, treo, trả rỗng.
8. Thử lại hai việc trên với `codex app-server`, vì đường đó bỏ qua một số cờ dòng lệnh.
9. Từ trong Codex thử đọc mã đăng nhập Codex của chính ngăn, thư mục ngăn khác, và mở một địa chỉ web. Ghi thứ gì làm được.
10. Hai tài khoản: hai `CODEX_HOME`, đổi qua lại bằng tay. Không viết gì tự đổi.
11. Phần B, đường chính thức: [đăng nhập bằng ChatGPT cho ứng dụng chạy tại máy](https://developers.openai.com/siwc/token-sharing-open-source), [giới hạn bản thử](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations). Đăng ký với `ext_agent_host_id` không chứa tên người, `state`, `nonce`, PKCE. Gọi `https://api.openai.com/v1/responses` với `store: false`, `stream: true`; hỏi một câu thường và một câu cần hai công cụ dạng hàm. Xem lỗi hết phần được dùng.
12. Ghi chữ hãng tự thêm: từ yêu cầu model giả đã nhận, liệt kê mọi đoạn Codex thêm ở phần chỉ dẫn và ở tin; thử thay phần chỉ dẫn bằng tệp của mình, `AGENTS.md` mồi không được lọt vào. Email mồi phải nằm ở tin, không nằm ở phần chỉ dẫn. Ghim theo bản như phiếu 0.1 bước 13.
13. Anh tự xem mục cho hãng dùng nội dung chat để huấn luyện trong tài khoản ChatGPT, tự tắt nếu đang bật. Ghi đã tắt hay chưa, ngày nào.

## 4. Đạt khi

- Phần A đạt: danh sách chỉ còn công cụ của Zero, hoặc công cụ sẵn nào còn lại cũng bị chặn cả 5 lần, ở cả `exec` lẫn `app-server`.
- Phần B đạt: gọi được công cụ của Zero qua hai vòng, và điều khoản cho một người dùng trên máy mình.

## 5. Không đạt thì

- A đạt: lát 3.6 làm Codex gốc, bỏ B.
- A không đạt, B đạt: hỏi anh một câu: dùng đường chính thức để ChatGPT cầm được công cụ, hay giữ Codex mà chỉ trả lời chữ.
- Không ghi được chữ hãng tự thêm, hoặc còn chữ trái luật Zero: Codex chỉ trả lời chữ, không nhận dữ liệu bộ não, màn Vì sao ghi không biết hãng thêm chữ gì.
- Cả hai không đạt: Codex chỉ trả lời chữ trong ngăn riêng, không thấy dữ liệu bộ não, không số liệu, không việc có chữ lạ. Báo anh vì chạm câu 47, 108.

## 6. Câu trả lời của anh áp dụng

> 47. **[Đã sửa hoặc làm rõ ở câu 96, 136] Nhóm 24, danh sách dự phòng** (14/12, chọn cả 4): ChatGPT (gói), Claude qua API, Grok hoặc Gemini (gói), OpenRouter. Mỗi loại phải qua bài kiểm mới được dùng (đã nói với anh).

> 96. **[Đã sửa hoặc làm rõ ở câu 136] Grok, Gemini** (sửa câu 47): bỏ gói, dùng qua OpenRouter.

> 108. **Nhóm 3/11**: GIỮ 24.8 nhiều tài khoản cho một hãng (đã nói rủi ro bị khoá), 35.29 gọi ChatGPT qua Codex như cũ (chương trình Codex gốc, em đã sửa lời mô tả).

> 127. **Nhiều tài khoản cho một hãng**: hết lượt thì Zero báo, anh tự bấm đổi. Không tự xoay.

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

- Được đụng: `D:\Zero\thu\0-3\` và `D:\Zero\phieu\bao-cao-0-3.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng. Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-3.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
