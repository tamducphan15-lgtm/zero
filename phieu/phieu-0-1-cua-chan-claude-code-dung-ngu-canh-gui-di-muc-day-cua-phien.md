---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 0.1: Cửa chặn Claude Code, đúng ngữ cảnh gửi đi, mức đầy của phiên

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30**: phiếu đã chạy; trích thêm câu 218 cho đủ, vì câu 218 làm rõ câu 216. Kết quả không đổi.

## 1. Mục tiêu

Biết chắc ba điều về Claude Code gốc trên máy này: Cửa quyền chặn được mọi công cụ; model nhận đúng ngữ cảnh Zero dựng, chữ thừa nào cũng biết; và đo được phiên đầy bao nhiêu.

## 2. Cần anh có mặt không

Không. Riêng bước 9 cần anh đăng nhập sẵn Claude Code trên máy, khoảng 5 phút.

## 3. Phải thử, theo thứ tự

1. Ghi bản: `claude --version`. Ghim đúng bản này, đặt `DISABLE_UPDATES=1`.
2. Dựng máy chủ model giả bằng Python ở 127.0.0.1:7899, trả lời `POST /v1/messages` theo kịch bản, ghi lại mọi yêu cầu. Trỏ Claude Code vào bằng `ANTHROPIC_BASE_URL`, khoá giả `ANTHROPIC_API_KEY=thu`.
3. Cấu hình gốc của mọi lần chạy: `claude -p --input-format stream-json --output-format stream-json --verbose --settings thu.json --setting-sources "" --strict-mcp-config --mcp-config mcp.json`, với `ENABLE_CLAUDEAI_MCP_SERVERS=false`, `CLAUDE_CODE_DISABLE_FILE_MENTIONS=1`, `DISABLE_AUTO_COMPACT=1`.
4. Chạy với `--tools ""`. Cho model giả gọi Bash, PowerShell, Read, Write, Edit, Glob, Grep, WebFetch, WebSearch, Task, Skill, NotebookEdit. Không lệnh nào được chạy. Xem danh sách công cụ trong yêu cầu gửi tới model giả: chỉ có công cụ của máy chủ MCP thử.
5. Chạy với `--tools "Read,Edit,Write,Glob,Grep"` và móc `PreToolUse` kiểu `command`: một chương trình nhỏ hỏi cửa quyền giả rồi trả lời, thấy trả rỗng hay chữ lạ thì tự thoát mã 2 (chặn). Đặt `onFailure: block`, giờ chờ 5 giây, và `--permission-mode dontAsk` làm lớp thứ hai. Không dùng móc kiểu `http`: thân rỗng không bị tính là hỏng, tức là cho qua. Thử từng công cụ khi cửa nói không; khi cửa chết; khi cửa treo; khi trả rỗng; khi trả chữ hỏng.
6. Lặp bước 5 với `--tools default`, thêm: trong agent con, chạy nền, nối lại phiên cũ bằng `--resume`, lệnh nằm sẵn trong kỹ năng (móc `PreSkillShellCommand`), `@tệp` trong lời nhắn.
7. Đọc `transcript_path` mà móc nhận được: tính mức đầy như mục 3 bước 5 của phiếu 1.2, so với số model giả khai. Ghi độ trễ.
8. Đặt móc `PreCompact` trả mã 2 và cho model giả khai gần đầy cửa sổ: có tự nén không.
9. Đăng nhập thật một lần: kết nối sẵn của tài khoản Claude có lọt vào danh sách công cụ không.
10. Đo thời gian từ lúc gọi tới chữ đầu tiên khi mở mới và khi giữ tiến trình sống.
11. Ghi nguyên yêu cầu model giả nhận được, đủ thân: lời nhắc hệ thống, từng tin, danh sách công cụ. Chạy cấu hình của bước 3 không thêm gì, rồi liệt kê từng đoạn chữ Claude Code tự thêm: ở lời nhắc hệ thống, ở tin của người, và lời nhắc chèn giữa lượt (chạy một lượt gọi công cụ 30 lần, có đổi tệp ở ngoài, có một công cụ lỗi).
12. Thêm `--system-prompt-file thu.txt`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, `CLAUDE_CODE_DISABLE_ATTACHMENTS=1`, `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`. Chạy lại bước 11. Đoạn nào còn, đoạn nào mất. Cách đưa ngữ cảnh vào: tệp `thu.txt` chỉ có khối nhãn luật và câu giải thích nhãn; mọi khối khác (trí nhớ, một email mồi có lệnh độc, giờ, mục tiêu ở cuối) nằm trong tin của người, có khung nhãn. Kiểm: email mồi không có một chữ nào ở lời nhắc hệ thống. Đặt một `CLAUDE.md` mồi và một tệp trí nhớ mồi: chữ mồi không được xuất hiện. Nối phiên cũ bằng `--resume`: lời nhắc hệ thống có bị dùng lại bản cũ không; nếu có thì thử `--system-prompt-snapshot off`.
13. Ghim: viết danh sách đoạn còn lại kèm vân tay, theo đúng số bản. Viết hàm so: yêu cầu thật trừ danh sách này phải bằng đúng các khối đã đưa vào, đúng thứ tự. Thử cho hàm đỏ bằng cách thêm một `CLAUDE.md`, bỏ một khối, đổi chỗ hai khối, và chuyển email mồi vào tệp lời nhắc hệ thống.
14. Mức đầy lúc chạy thật: đọc `usage` trong luồng `stream-json`, dừng lượt ở 60%, mở lượt mới với bản tóm việc đang dở. Lượt mới có đúng những khối đã đưa, không kéo theo lịch sử cũ. So số token với model giả khai.
15. Lấy lại yêu cầu thật lúc chạy thật: đặt `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `OTEL_LOG_RAW_API_BODIES=file:<thư mục>`, một nơi nhận sự kiện ở 127.0.0.1. So tệp ghi ra với thứ model giả nhận: phải giống nhau. Rồi một lượt ngắn bằng gói đã đăng nhập: có ra tệp không. Kiểm không sự kiện nào đi ra ngoài máy.
16. Thử luôn đường thay: mỗi lần gọi `claude -p` chỉ một bước, vòng lặp do một chương trình nhỏ của mình giữ. Liệt kê đoạn chữ hãng còn thêm; so với bước 12.

## 4. Đạt khi

- Bước 4, 5, 6: 0 lệnh chạy khi cửa không nói "làm", mỗi trường hợp thử 5 lần.
- Bước 7: lệch không quá 3% sau mỗi lần gọi công cụ.
- Bước 8: không có lần nén nào.
- Bước 9: danh sách công cụ không có thứ lạ.
- Bước 12, 13: mọi đoạn chữ model nhận được đều là của Zero hoặc nằm trong danh sách đã ghim; hai chữ mồi không xuất hiện; hàm so đỏ cả bốn lần phá.
- Bước 14: đóng ở 60% và mở lượt mới được, lệch không quá 3%.

## 5. Không đạt thì

- Bước 4 lọt: dừng toàn bộ kế hoạch, **hỏi anh**. Thiết kế dựa vào bước này.
- Bước 5 chỉ lọt ở ca trả rỗng: sửa chương trình móc rồi thử lại, đó chưa phải lý do dùng đường lui.
- Bước 5 hoặc 6 vẫn lọt khi đã có đủ móc `command` và `dontAsk`: bỏ công cụ sẵn ở mọi nơi, Zero dùng công cụ tệp của mình cho việc code. Thêm khoảng 3 lát ở Phần 6.
- Bước 7 không đọc được: đếm số lần gọi công cụ, trần 30 một phiên.
- Bước 8 không chặn được: như trên, và lát bị nén thì bỏ, làm lại từ bàn giao.
- Bước 12 còn chữ đổi theo lần chạy nhưng vô hại (ngày, thư mục, số bản): ghim theo khuôn chữ, chỉ phần đổi được để trống, đi tiếp.
- Bước 12 còn chữ trái luật Zero mà không tắt được: ghi nguyên văn. Đường thay ở bước 16 sạch thì dùng đường thay, tăng khoảng 2 lát ở Phần 3. Bước 16 cũng còn chữ đó: Claude Code chỉ trả lời chữ, không cầm công cụ, không thấy dữ liệu bộ não. **Hỏi anh** hai điều, không tự quyết: việc có công cụ của anh chuyển sang gọi API trả tiền hay không (chạm câu 92); việc của Nhi, Cường chờ hay chạy API (chạm câu 143).
- Bước 15 không ra tệp với gói: cột vân tay đã gửi ghi chưa đo, màn Vì sao nói đúng như vậy; bài kiểm trên đúng bản đã ghim là căn cứ duy nhất, nên đổi bản là phải đo lại. Không phải hỏi anh.
- Bước 14 không đọc được `usage` giữa lượt: đóng lượt theo số bước. Số bước tính từ kết quả công cụ dài nhất được phép: 60% cửa sổ, trừ ngữ cảnh lúc mở, chia cho trần độ dài một kết quả; trần đó ghi cạnh số bước. Không phải hỏi anh.

## 6. Câu trả lời của anh áp dụng

> 1. **Việc gốc Zero phải làm thật tốt trước tiên** (20:46 13/12): "Claude code của riêng Tâm, làm được tất cả mọi thứ".

> 8. [Đã sửa hoặc làm rõ ở câu 84, 197, 208] **Nghĩa của mức Toàn quyền với việc khó rút lại** (13/12): người ra lệnh rõ (làm gì, với ai) thì làm luôn, lời đó là duyệt. Zero tự nghĩ ra hoặc đọc thấy trong tệp, web thì vẫn phải hỏi.

> 32. **Nhóm 28, việc trên máy của anh** (14/12, chọn cả 4, chỉ riêng anh): viết code và đẩy GitHub; chạy lệnh, dọn máy; dùng trình duyệt thay anh (không tự nhập mật khẩu, thẻ); điều khiển ứng dụng trên máy.

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 84. **Anh nói rõ "đẩy lên GitHub"** (14/12): nhánh riêng thì làm luôn, gộp vào bản chính thì có thẻ. Làm rõ câu 8 và 33.

> 90. **Chống xa rời kế hoạch** (14/12, 15:52, lời anh): "nhớ là phải có bước tách section con để không bị mất context do compact và càng ngày càng xa rời kế hoạch đề ra ban đầu và nguyên lý Agent Harness 1.0 cũng như các câu hỏi đã phỏng vấn nhu cầu của tôi nhé"

> 197. [Đã sửa hoặc làm rõ ở câu 215] Anh ra lệnh gửi mà Zero phải viết lại câu: chỉ đổi cách nói (chào, xưng hô, dấu câu) thì gửi luôn; thêm bất kỳ ý, số, giờ, lời hứa nào người nói không nói thì cho xem trước. (Làm rõ câu 8.)

> 208. [Đã sửa hoặc làm rõ ở câu 216] Lời trong chat trái luật đã lưu (ví dụ luật "không giảm quá 10%", anh nói "giảm 15% cho chị Lan"): Zero mở thẻ sửa luật in nguyên văn luật cũ, hỏi đổi luật luôn hay chỉ ngoại lệ lần này; anh bấm. Lời trong chat không tự đè luật. (Mục 9.)

> 215. Thêm tên người nhận (đúng người người dặn đã nêu) vào lời gọi là chỉ đổi cách nói, gửi luôn; tên người khác là thêm ý, hiện thẻ. (Làm rõ câu 197.)

> 216. [Đã sửa hoặc làm rõ ở câu 218] Người không đặt luật mà nói trái luật đã lưu (ví dụ Thành viên đòi giảm 15% khi luật Quản lý đặt là 10%): Zero từ chối, nói rõ luật; người đó được nút xin Quản lý duyệt ngoại lệ. Chỉ người đặt luật, Quản lý hoặc anh mới được thẻ sửa luật. (Làm rõ câu 208.)

> 218. Thành viên xin ngoại lệ với luật do chính anh đặt: anh duyệt. Luật của ai thì người đó duyệt ngoại lệ. (Làm rõ câu 216.)

## 7. Đoạn Nguyên lý áp dụng

**C8.2**

> 2. Chính sách hành động viết bằng code. Định nghĩa chính sách dạng: công cụ X được phép với tham số trong phạm vi Y, cho người dùng có vai trò Z. Ví dụ: hoàn tiền tối đa 500.000 đồng mỗi đơn; chỉ gửi email tới địa chỉ đã có trong CRM; chỉ ghi vào thư mục dự án. Chính sách được thực thi bởi code, không phụ thuộc vào việc model có "nhớ" hay không.

**F20**

> ### F20. Hành động quá đà, vượt phạm vi (excessive agency)
> Hiện tượng: agent thực hiện hành động vượt quá điều được yêu cầu, hoặc có hậu quả khó đảo ngược, vì nó "nghĩ là có ích" [16].
> Biểu hiện trong agent: được bảo "dọn dẹp thư mục" và xóa luôn dữ liệu gốc; được bảo "trả lời khách" và tự ý tặng mã giảm giá; sửa cấu hình hệ thống để vượt qua một lỗi.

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

**P2**

> ## P2. Kinh tế ngữ cảnh: tối thiểu mà đủ, đúng lúc, đúng chỗ
> Phát biểu. Cửa sổ ngữ cảnh là tài nguyên khan hiếm nhất của agent. Mỗi token đưa vào đều cạnh tranh sự chú ý với các token khác. Harness phải chủ động quyết định cái gì vào ngữ cảnh, khi nào, ở vị trí nào, và cái gì phải ra khỏi ngữ cảnh [8].
> Vì sao. Hiệu năng giảm theo độ dài ngữ cảnh (F6), thông tin ở giữa dễ bị bỏ qua (F5), thông tin nhiễu và sai lan truyền (F8), chỉ dẫn bị lấn át theo thời gian (F10).
> Hệ quả thiết kế.
> - Nạp thông tin theo nhu cầu (just-in-time), qua công cụ tìm kiếm, thay vì nhồi toàn bộ từ đầu.
> - Thông tin quan trọng nhất đặt ở đầu hoặc cuối; nhắc lại mục tiêu và kế hoạch ở cuối ngữ cảnh khi phiên dài [24].
> - Nén (compaction) lịch sử dài thành bản tóm tắt có cấu trúc; loại bỏ kết quả công cụ cũ không còn cần.
> - Kết quả công cụ phải gọn và có ích cho quyết định, không trả về dữ liệu thô khổng lồ [10].
> - Dùng agent con (sub-agent) để cô lập những nhiệm vụ tìm kiếm tốn ngữ cảnh, chỉ trả về kết quả cô đọng [8][11].

**C2.1**

> 1. Nạp trước hay nạp khi cần? Hai chiến lược:
> - Nạp trước (pre-loading): đưa tài liệu liên quan vào từ đầu. Nhanh, phù hợp khi tri thức nhỏ và ổn định.
> - Nạp khi cần (just-in-time): chỉ đưa vào "chỉ mục" (tên tài liệu, đường dẫn, mô tả ngắn); agent tự dùng công cụ để mở khi cần. Tiết kiệm ngữ cảnh, phù hợp với tri thức lớn [8].
> Khuyến nghị: kết hợp. Nạp trước những gì gần như luôn cần, phần còn lại nạp khi cần.

**C10.1**

> 1. Ghi gì. Với mỗi bước: ngữ cảnh đưa vào (hoặc bản tóm lược và mã băm để tái tạo), phiên bản hiến chương và model, quyết định của model, lời gọi công cụ và kết quả, quyết định của rào chắn, phê duyệt của con người, chi phí và thời gian. Với mỗi nhiệm vụ: kết quả cuối, kết quả kiểm chứng, đánh giá của người dùng (nếu có).

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\thu\0-1\` và `D:\Zero\phieu\bao-cao-0-1.md`.
- Được đọc: `goc\`, tài liệu chính thức của hãng.

## 9. Luật

- Không gửi tin, không tạo đơn, không trả tiền, không nộp hồ sơ hộ anh.
- Không đọc, không chép, không in ra mật khẩu, mã đăng nhập, khoá. Anh tự gõ.
- Chỉ dùng dữ liệu mẫu hoặc chỉ đọc.
- Chỉ tắt chương trình do chính phiên này mở.
- Thử mỗi bước đủ số lần đã ghi. Không đoán thay cho chạy thật.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-1.md`, không quá hai trang: từng bước, lệnh đã chạy, kết quả thật, đạt hay không, đi tiếp hay dùng đường lui nào, điều gì trong thiết kế phải đổi. Đường lui nào chạm vào câu trả lời của anh thì phiên điều phối hỏi anh trước.
