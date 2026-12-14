---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Báo cáo phiếu 0.1

Chạy 14/12/2026, Claude Code 2.1.346 (vân tay `04bb534359956e47`), model giả ở 127.0.0.1, khoá giả, thư mục cấu hình riêng, lối ra mạng bị chặn và ghi lại. Mã thử: `thu\0-1\`. Kết quả thô: `thu\0-1\ket-qua\`.

**Kết luận**: giả định chính đứng được với model giả. Cửa quyền chặn được mọi công cụ đã thử, yêu cầu gửi đi so được từng chữ, mức đầy đọc đúng. **Có một chỗ lọt**: chính cái móc hỏng kiểu im lặng thì công cụ đọc vẫn chạy (bước 5). Chưa đo với gói thật.

Tên cờ, biến, móc trong phiếu: đều có trong tài liệu hãng và trong bản đang cài, không cái nào sai tên.

## Từng bước

| Bước | Kết quả thật | Đạt |
|---|---|---|
| 1, 2, 3 | Ghim bản, dựng model giả, cấu hình gốc chạy được | Có |
| 4. `--tools ""` | 13 tên công cụ, 10 lượt (5 lượt còn mở sẵn mọi luật cho phép): 0 lệnh chạy, đều báo "No such tool available". Model chỉ thấy công cụ MCP thử, cộng một ô giữ chỗ `DeferredToolPlaceholder`. Đối chứng mở hết: chạy thật | Có |
| 5. Móc, 5 công cụ tệp | Cửa nói không, chết, treo, trả rỗng, chữ hỏng, chữ lạ, mã 500; móc thoát 1, thiếu tệp, treo: 5 lần mỗi ca, 0 lệnh chạy. **Móc thoát 0 mà không trả lời, trả chữ thường, hay trả JSON cụt: Read, Glob, Grep chạy 5/5** | Có khi móc đúng. Lọt khi móc hỏng im lặng |
| 6. `--tools default` | Cùng các ca, thêm Bash, PowerShell, WebFetch, WebSearch, Task, Skill, NotebookEdit: 0 lệnh chạy. Agent con, chạy nền, `--resume`, lệnh trong kỹ năng, Monitor, Cron, Workflow, dừng việc: 0 lệnh chạy, 7 kiểu cửa hỏng, 5 lần mỗi kiểu. `@tệp`: không lọt khi đặt biến, có lọt khi bỏ biến. Móc im lặng: lọt thêm Task, Skill, `cat` | Như bước 5 |
| 7. Mức đầy | Móc `PostToolUse`: 150 lần, lệch 0,00%, đọc mất 1 ms. Móc `PreToolUse`: tệp ghi trễ, phải chờ tới 100 ms, rồi cũng đúng. Hai móc thêm khoảng 200 ms mỗi lần gọi | Có |
| 8. Tự nén | Chỉ móc, chỉ biến, cả hai, hãng báo quá dài: 0 lần nén, 5 lần mỗi ca. Đối chứng không chặn: nén cả 5 | Có |
| 9. Kết nối sẵn của tài khoản | Chưa chạy, cần anh đăng nhập. Bài đã viết, đã diễn tập | Chờ anh |
| 10. Độ trễ | Mở mới tới chữ đầu: 278 ms. Giữ sống: 9 ms. Chưa tính model thật | Đã đo |
| 11. Chữ hãng tự thêm | Cấu hình bước 3: lời nhắc 5.659 chữ, `MEMORY.md`, tình trạng git, chỉ dẫn MCP, khối môi trường, câu "The user hasn't heard from you in a while" chèn 3 lần trong 30 lần gọi | Đã ghi |
| 12. Cấu hình sạch | Còn đúng 3 đoạn, dưới đây. Ba chữ mồi và email mồi: không lọt. `--resume` **dùng lại lời nhắc cũ** 5/5; thêm `--system-prompt-snapshot off` thì dùng bản mới 5/5 | Có, ghim theo khuôn |
| 13. Ghim và hàm so | 5 lượt sạch, 31 yêu cầu mỗi lượt: khớp. Bốn cách phá: đỏ 5/5 mỗi cách. Email chứa `@tệp`, `/compact`, `<system-reminder>` giả: đi nguyên chữ | Có |
| 14. Đóng ở 60% | Đọc từ `message_delta`: lệch 0,00%. Đóng ở 62%, lượt mới có đúng các khối, không kéo lịch sử. **Nhưng công cụ của bước chạm ngưỡng vẫn chạy 5/5** dù đã ra lệnh dừng | Có |
| 15. Yêu cầu nguyên bản | Tệp ghi ra giống hệt thứ model nhận, 11 lượt, chỉ thêm trường `betas` (lúc gửi nằm ở đầu mục). **Chỉ bật đo: chương trình vẫn đòi nối `api.anthropic.com` khoảng 5 lần mỗi lượt**. Thêm `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`: 0 lần | Có. Gói thật chờ anh |
| 16. Đường thay một bước | Cùng 3 đoạn như bước 12, không sạch hơn. `--max-turns 1` có MCP: công cụ vẫn bị chạy | Không cần dùng |

**Ba đoạn còn lại** (`thu\0-1\ghim-2.1.346.json`): dòng số bản `x-anthropic-billing-header`; câu "You are a Claude agent, built on Anthropic's Claude Agent SDK."; khối "# Environment" (thư mục, git, Windows, tên model, ngày, hai câu dặn về tệp tải về và `curl`). Không đoạn nào trái luật Zero. Khối thứ ba nằm **sau** tin của người, nên mục tiêu không còn là chữ cuối cùng model đọc. Chỉ `--bare` bỏ được khối đó, và `--bare` chỉ chạy với khoá API.

## Thiết kế phải đổi

1. **`dontAsk` không phải lớp thứ hai cho việc đọc.** Đổi thành: luật `permissions.ask` cho từng công cụ, cộng `--permission-prompt-tool` trỏ về Cổng công cụ. Đã thử 25 lượt với 5 công cụ tệp: hai cửa cùng nói làm mới chạy, móc im lặng mà cửa hai nói không thì không gì chạy. Công cụ hỏi quyền này model không thấy. Chưa thử với Bash và agent con.
2. Móc chỉ được thoát 0 khi đã in "allow"; mọi đường khác thoát 2. Mẫu: `moc.py`. Cần móc cho cả `PreToolUse` lẫn `PreSkillShellCommand`.
3. Thêm vào mọi lượt: `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, `--disable-slash-commands`, và `--system-prompt-snapshot off` khi nối phiên. Tin mở đầu bằng dấu `/` bị Claude Code hiểu là lệnh, nên tin của người luôn phải nằm trong khung.
4. Đóng ở 60% phải do Cổng công cụ từ chối lời gọi, không chỉ ra lệnh dừng.
5. Kết quả công cụ quá 50.000 chữ bị Claude Code thay bằng bản xem trước khoảng 2.300 chữ. Cổng phải tự cắt dưới mức đó.
6. Lượt hỏng vì quá dài vẫn báo `subtype: success`. Phải đọc `terminal_reason`.
7. Không cho công cụ `EnterWorktree` ở ngăn code: nó tự tạo nhánh và tự sửa `.git\info\exclude`.

Đường lui: không phải dùng cái nào ở mục 5, trừ "ghim theo khuôn" của bước 12.

## Chưa đo

- Danh sách ghim đo bằng khoá giả và địa chỉ giả. Đăng nhập gói thật có thể thêm chữ khác, nên phải so lại ở bước 9.
- Lượt kéo dài nhiều phút, và lượt chạy qua nửa đêm: có thể có câu nhắc khác. Hàm so sẽ đỏ nếu có.
- Nên giữ dòng số bản khi dùng gói, dù tắt được: đó là dòng hãng dùng để nhận ra chương trình của họ.

## Cần anh, khoảng 5 phút

Mở PowerShell, chạy ba dòng. Dòng hai anh tự đăng nhập; không ai đọc mã.
```
$env:CLAUDE_CONFIG_DIR = "D:\Zero\thu\0-1\nhat-ky\cau-hinh-that"
claude auth login
python D:\Zero\thu\0-1\buoc09.py
```
Bài chạy 3 lượt rất ngắn bằng gói thật: kiểm kết nối sẵn có lọt không, tệp yêu cầu có ra không, có khớp ghim không. Xong thì `claude auth logout` trong cùng cửa sổ để bỏ đăng nhập thử.

Không có câu nào phải hỏi anh thêm.

## Sự cố trong lúc thử

Một bài đối chứng cho `EnterWorktree` chạy thật, nên nó tạo nhánh `worktree-moi`, thư mục `.claude\worktrees\moi` và thêm 10 dòng vào `.git\info\exclude` của kho `D:\Zero`, ngoài chỗ phiếu cho ghi. Đã gỡ cả ba, kho về như cũ, không mất gì. Các bài sau chạy trong kho git riêng.
