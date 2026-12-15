---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Nền kỹ thuật của Zero

Mọi phiếu việc trỏ về trang này. Khi anh duyệt, trang được chép vào `D:\Zero\goc\` và khoá như các bản gốc khác. Phiên con không tự chọn khác. Cần khác thì dừng, ghi vào bàn giao. Thiết kế: [[thiet-ke-zero]]. Kế hoạch: [[ke-hoach-zero]].

## 1. Viết bằng gì

| Việc | Chọn | Vì sao |
|---|---|---|
| Ngôn ngữ | Python 3.12 | Toàn bộ phần máy chủ mang sang từ Javis cũ viết bằng nó, máy anh đang có 3.12.10 |
| Máy chủ web | FastAPI 0.141.1, uvicorn 0.51.0, starlette 1.6.0 | Đúng bản Javis cũ đang chạy, mang đường cũ sang không phải sửa |
| Kho dữ liệu | SQLite có sẵn trong Python, chế độ WAL, tìm chữ bằng FTS5. Không dùng ORM | Một tệp, không phải cài máy chủ dữ liệu, chép là sao lưu được |
| Ghi chú, Wiki | Tệp `.md` trong thư mục bộ não là gốc. Trí nhớ chung, luật, chuyên gia, kỹ năng: gốc ở kho, tệp `.md` do máy sinh ra; tệp đổi vân tay thì thành bản chờ, chưa được nạp | Anh mở được bằng Obsidian, không bị khoá vào Zero |
| Giao diện | HTML, CSS, JavaScript thuần, module có sẵn của trình duyệt. Không có bước đóng gói | Màn hình cũ là JavaScript thuần, 84 nghìn dòng; thêm khung mới là phải viết lại hết |
| Đẩy chữ hiện dần | WebSocket cho chat và gọi thoại | Javis cũ dùng đường này |
| Claude | Chương trình Claude Code gốc, gọi bằng dòng lệnh `claude -p` với luồng `stream-json` | Gói cá nhân chỉ được dùng qua chương trình gốc; một cách gọi cho cả gói lẫn API |
| ChatGPT gói | Chương trình Codex gốc (`codex exec`, `codex app-server`), công cụ của Zero qua MCP | Anh giữ cách này (108). Bản đang có 0.160.0. Được cầm công cụ hay chỉ trả lời chữ là do phiếu 0.3 |
| Gói Grok, gói Gemini | Chương trình gốc `grok` và `agy`, công cụ của Zero qua MCP | Anh giữ (136). Máy chưa có, cài ở phiếu 0.11. Chưa khoá được công cụ sẵn thì chỉ trả lời chữ |
| Model khác | Gọi HTTP bằng `httpx` 0.27.2 | Đã dùng ở Javis cũ, không cần thư viện riêng từng hãng |
| Công cụ đưa cho model | MCP, gói `mcp` 1.30.0, một máy chủ trong lõi | Claude Code chỉ nhận công cụ ngoài qua MCP |
| Google (Gmail, Drive, Lịch, Sheets) | Qua Composio như ứng dụng khác (26, 207); lúc nối chỉ xin đúng phạm vi việc cần, không có phạm vi xoá hẳn thư | Composio giữ mã đăng nhập Google: kiểm theo phiếu của ứng dụng chạy trên máy chủ hãng (205); xoá vẫn qua Cửa quyền và phải gõ mã |
| Mã hoá | `cryptography` 50.0.2, chìa giữ bằng DPAPI của tài khoản chạy lõi (tài khoản của anh, cả trước và sau Phần 14), trên Linux giữ bằng tệp chỉ chủ đọc được. `khoa.sqlite`, tệp chìa và `khoa_tai_may` chỉ cho đúng tài khoản đó; quyền tệp cho thêm bất kỳ ai (Everyone, Users, tài khoản khác), ngoài SYSTEM và nhóm quản trị, thì lõi không mở, báo anh | Dùng lại cách cất khoá cũ, chìa không nằm cạnh dữ liệu. Ngăn ở Phần 14 là tài khoản khác nên không giải được, hợp đồng không đổi |
| Word, Excel, slide | `python-docx`, `openpyxl` 3.1.5, `python-pptx`; LibreOffice để mở lại kiểm | Làm tệp bằng code rồi mở bằng chương trình khác mới biết đúng |
| Trình duyệt thay anh | `playwright`, hồ sơ trình duyệt riêng của Zero | Vừa dùng cho sản phẩm vừa dùng để đo trang |
| Bấm, gõ ứng dụng Windows | `uiautomation`, ảnh màn hình là đường phụ | Đọc được tên nút thật để chặn nút nộp. Chốt sau Thử sống 0.5 |
| Thiết kế giao diện | Impeccable 4.13.8, commit f62fb6983, bộ máy 0.1.42, theo `PRODUCT.md` và `DESIGN.md` | Anh chọn (100). Dùng để tinh chỉnh bố cục cũ, không vẽ lại. Tắt gửi số liệu, ghim vân tay |
| Chạy bài kiểm | `pytest` | Gắn nhãn, chọn bài theo lát, đo giờ từng bài có sẵn |
| Giữ đúng bản thư viện | `uv`, tệp `uv.lock`, môi trường riêng `D:\Zero\.venv` | Javis cũ tự nâng SDK mỗi ngày; Zero thì không |

Bản chính xác của thư viện mới do lát 1.1 ghi vào `uv.lock`. Claude Code ghim ở bản qua được Thử sống 0.1 và 0.1b (2.1.346), đặt `DISABLE_UPDATES=1`. Đổi bản theo câu 98.

## 2. Thư mục

```
D:\Zero\                     kho code (git, riêng tư, chỉ ở máy anh)
  goc\                       bản gốc, chỉ đọc, có vân tay
  phieu\                     phiếu đang làm, bàn giao
  dung\                      lệnh chạy, bộ gác, công cụ sinh phiếu; doi_ten_cong_cu.json và hang_da_duyet.json, điều phối duyệt (212)
  loi\                       tám cơ chế
    hop_dong\                kiểu dữ liệu, tên hàm, bản giả
    nguoi\ quyen\ the\ viec\ ngu_canh\ tri_nho\ hien_chuong\ cong_cu\ kiem\ vet\ kho\ ngan\
    ngan_rieng\             cách chạy ở ngăn tài khoản Windows, chỉ Phần 14 viết
  model\                     mỗi loại model một tệp
  may_chu\khung\             khung máy chủ; may_chu\duong\<phần>\ mỗi phần một thư mục đường
  cong_ngoai\                tiến trình công khai, không có quyền mở kho
  web\khung\                 khung trang; web\trang\<tên>\ mỗi trang một thư mục
  web\manh\                  mảnh phần sau cắm vào trang của phần trước; web\mau.css màu, chữ dùng chung
  PRODUCT.md DESIGN.md       sản phẩm và giao diện, khoá sau lát 1.12
  viec\ kenh\ tieng\ ung_dung\ thu_vien\ gate\ nao\ chuyen_gia\ cai_tien\ khach\ may\ van_phong\ van_hanh\ mang_sang\
  bo_bai\cua_a\ bo_bai\cua_b\  danh sách bài nặng, chỉ phiên viết bài được sửa
  kiem_thu\pNN\              bài nhanh, theo phần
D:\ZeroDuLieu\               dữ liệu, ngoài OneDrive, ngoài kho code
  he_thong.sqlite            người, cấp, ứng dụng, cài đặt, chi phí
  khoa.sqlite                khoá đã mã hoá
  bo_nao\<ma>\so.sqlite      hội thoại, việc, thẻ, vết của bộ não đó
  bo_nao\<ma>\tep\           ghi chú, Wiki, tài liệu; bản `.md` sinh ra của trí nhớ chung, luật, chuyên gia, kỹ năng
  rieng\<nguoi>\so.sqlite    trí nhớ riêng, việc của tôi
  thung_rac\  ket_qua_dai\  sao_luu\
  cong_khai\vao.sqlite       hàng đợi vào, chỗ duy nhất tiến trình công khai ghi được; lõi nhận xong chuyển vào Sổ việc rồi xoá dòng
  cong_khai\ra\             bản chép được phép xem, câu trả lời khung chat; tiến trình công khai chỉ đọc (tài khoản `zero-cong` từ Phần 14)
  cong_khai\khoa_ky.json     khoá kiểm chữ ký webhook, cấp riêng, không phải khoá gọi ứng dụng
  khoa_tai_may               chìa tại máy, chỉ tài khoản của anh đọc được
```

Sổ dữ liệu không nằm chung tệp giữa hai bộ não, để quên một câu lọc cũng không lộ được sang nhau.

## 3. Tài khoản Windows và cổng

**Giai đoạn một ngăn** (219, 220). Bảng dưới là đích, làm ở Phần 14 Ngăn riêng. Tới đó chỉ có dòng đầu: mọi tiến trình chạy dưới tài khoản của anh, qua đúng một hàm `chay(ngan, ...)` ở `loi\ngan\`, ngăn duy nhất là `chung`. Hằng `NGAN` ở `loi\hop_dong\ngan.py` có sẵn mọi tên của bảng dưới, và `NGAN_CHO` ghi mỗi loại lượt sẽ chạy ở ngăn nào khi đã có ngăn. Khi `ngan_da_xong()` sai: loại của anh chạy ở `chung`; loại của người khác (Nhi, Cường, nhân viên, khách) bị từ chối, không bao giờ chạy tạm. Phần 14 thêm cách chạy ở `loi\ngan_rieng\`, không sửa hợp đồng, không sửa chỗ gọi. Trong giai đoạn này: Claude Code của anh ở `chung`, `CLAUDE_CONFIG_DIR` theo người như dưới; lệnh máy theo luật tạm ở thiết kế M2; cổng 7805 chưa mở; trình duyệt dùng hồ sơ riêng của Zero, code chặn mạng nhà; LibreOffice không mở tệp lạ; tiến trình công khai là tiến trình riêng, chỉ được đưa đường dẫn `cong_khai\`; Codex, Grok, Gemini chưa khoá hết công cụ sẵn thì không mở.

| Tài khoản | Chạy gì | Đọc được gì |
|---|---|---|
| Tài khoản của anh | Lõi Zero, phần bấm gõ ứng dụng trên máy | Kho dữ liệu |
| `zero-anh`, `zero-nhi`, `zero-cuong` | Claude Code gốc của đúng người đó, đăng nhập bằng gói của họ | Ngăn của chính nó; `zero-anh` thêm thư mục code anh cho phép |
| `zero-codex` | Codex gốc, đăng nhập gói ChatGPT của anh | Một thư mục trống cho mỗi lượt. Không đọc được ngăn Claude |
| `zero-grok`, `zero-gemini` | Chương trình gốc của từng hãng, gói của anh | Một thư mục trống cho mỗi lượt. Không đọc được ngăn khác |
| `zero-lenh` | Lệnh máy, MCP tự viết, bài kiểm của code | Chỉ thư mục việc đang làm. Không có mã đăng nhập nào. Ra mạng: mặc định bị chặn, xem dưới. LibreOffice mở tệp lạ cũng ở đây, thư mục chỉ có đúng tệp đó |
| `zero-api` | Claude Code gốc chạy bằng khoá API: lượt của nhân viên, khách, và việc chuyển sang API | Một thư mục trống cho mỗi lượt. Không có mã đăng nhập gói nào |
| `zero-web` | Trình duyệt của Zero (`playwright`), anh tự đăng nhập trong đó. Bộ não có đăng nhập của Quản lý thì thêm một tài khoản cùng kiểu, `zero-web-<bộ não>` | Hồ sơ của nó và thư mục tải về. Không đọc được kho, ngăn khác, Chrome của anh. Tường lửa chặn địa chỉ trong mạng nhà |
| `zero-cong` | Tiến trình công khai | Ghi `cong_khai\vao.sqlite`; đọc `cong_khai\ra\` và `khoa_ky.json` |

**Người chạy hộ** (Phần 14) là chương trình nhỏ của lõi, mở tiến trình trong các ngăn `zero-anh`, `zero-nhi`, `zero-cuong`, `zero-api`. Nó chỉ nhận ba lệnh cố định: `dang_nhap(nguoi)`, `tinh_trang(nguoi)`, `chay_luot(ngan, ma_luot)`; ngăn `zero-codex`, `zero-grok`, `zero-gemini` cũng vậy. Không nhận câu lệnh tuỳ ý, không nhận đường dẫn chương trình. Ngăn `zero-lenh` có người chạy hộ riêng, không đụng được ngăn model.

**Đường ra mạng của `zero-lenh`** (Phần 14): lúc cài, một luật tường lửa Windows chặn mọi đường ra của tài khoản này (`New-NetFirewallRule -Direction Outbound -Action Block -LocalUser`, nhận đúng một tài khoản, [tài liệu](https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule)). Tường lửa không nhận tên miền, nên lệnh cần mạng phải đi qua một lối ra nhỏ của lõi ở 127.0.0.1:7805, đặt sẵn bằng `HTTP_PROXY`, `HTTPS_PROXY`. Lối ra đòi mã của lượt đang chạy, chỉ mở tới tên miền có trong `duong_ra_mang` của đúng việc hay đúng MCP, từ chối địa chỉ số, địa chỉ trong mạng nhà, và ghi vết. Chương trình không theo lối này thì không có mạng; đó là ý định. Luật chặn có còn cho nối 127.0.0.1 không thì thử ở phiếu 0.2 bước 8.

**Claude Code lúc chạy thật**: mọi lượt dùng `--system-prompt-file` để thay hẳn lời nhắc mặc định. Tệp đó **chỉ** chứa khối nhãn `luat` và một câu giải thích các nhãn; mọi khối khác đi trong tin của người qua luồng vào, có khung nhãn, mục tiêu nằm cuối. Một hàm duy nhất `chia_cho(ngu_canh) -> (he_thong, tin)` làm việc chia này cho mọi bộ nối, và từ chối nếu có khối khác `luat` rơi vào phần hệ thống. Cùng với đó là `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, `CLAUDE_CODE_DISABLE_ATTACHMENTS=1`, `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`, `DISABLE_AUTO_COMPACT=1`, `ENABLE_CLAUDEAI_MCP_SERVERS=false` (mọi lượt, cả lượt của anh bằng gói thật: kết nối sẵn của tài khoản claude.ai không thành công cụ). Tên lấy từ tài liệu đọc ngày 14/12/2026; còn chữ nào tự thêm thì đo ở phiếu 0.1 và ghim vào `chu_them`. Để biết lúc chạy thật model đã nhận gì: `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `OTEL_LOG_RAW_API_BODIES=file:<thư mục của lượt>` ghi nguyên yêu cầu ra tệp ([tài liệu](https://code.claude.com/docs/en/monitoring-usage)), nơi nhận sự kiện là 127.0.0.1, không gửi ra ngoài. Lõi đọc, băm, xoá tệp ngay. Phiếu 0.1 thử có chạy với gói không; không thì `van_tay_da_gui` ghi `chua_do`.

**Ngăn code: hai lớp độc lập** (bản sửa thiết kế số 1, câu 200; cấu hình đã chạy ở `D:\Zero\phieu\bao-cao-0-1b.md`, mục Cấu hình chắc nhất: 6 cặp hỏng, 0 lọt). Dùng khi việc code của anh mở công cụ tệp sẵn ở `zero-anh` (trước Phần 14: ở `chung`). Mọi lượt khác vẫn `--tools ""`.
```
claude -p --input-format stream-json --output-format stream-json --verbose --settings <tệp của lượt> --setting-sources "" --strict-mcp-config --mcp-config <tệp của lượt> --system-prompt-file <tệp của lượt> --tools "Read,Edit,Write,Glob,Grep" --permission-mode manual --permission-prompts host --permission-prompt-tool mcp__zero__hoi_quyen --disable-slash-commands --no-chrome

tệp cài đặt: {"permissions":{"ask":["*"]},"hooks":{
 "SessionStart":[{"hooks":[{"type":"command","command":"python.exe","args":["-I","-S","moc.py","bao_danh"],"timeout":5,"onFailure":"block"}]}],
 "PreToolUse":[{"matcher":"*","hooks":[{"type":"command","command":"python.exe","args":["-I","-S","moc.py"],"timeout":5,"onFailure":"block"}]}],
 "PreSkillShellCommand":[{"matcher":"*","hooks":[{"type":"command","command":"python.exe","args":["-I","-S","moc.py"],"timeout":5,"onFailure":"block"}]}]}}
```
- `--tools` của Zero bỏ `Bash` so với bản đã thử: lệnh máy chạy qua công cụ của Zero (thiết kế M2), ở `zero-lenh` từ Phần 14, trước đó ở `chung` theo luật tạm, bớt một tên chỉ làm chặt hơn. Không có `EnterWorktree`, agent con hay tên nào khác.
- `moc.py` thoát 0 chỉ khi Cửa quyền trả lời rõ là cho và nó đã in "allow"; mọi đường khác thoát 2. Lời gọi `bao_danh` ghi mã lượt vào sổ; chưa thấy báo danh thì lõi chưa gửi tin. `mcp__zero__hoi_quyen` là cửa hai, nằm trong Cổng công cụ, từ chối mọi lời hỏi về chính nó.
- Biến: như đoạn trên, có `ENABLE_CLAUDEAI_MCP_SERVERS=false`, thêm `MCP_TOOL_TIMEOUT=10000`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, `CLAUDE_CODE_DISABLE_FILE_MENTIONS=1`. Môi trường của lượt dựng từ trống, không thừa kế biến `CLAUDE*` nào. Nối phiên thêm `--system-prompt-snapshot off`.
- Trước mỗi lần mở: thấy `C:\Program Files\ClaudeCode\managed-settings*`, hay khoá `SOFTWARE\Policies\ClaudeCode` ở `HKLM` hoặc `HKCU`, thì không mở, báo anh.
- Lượt kết thúc: đọc `terminal_reason` vào `lan_chay.ly_do_ket_thuc`; `subtype: success` không đủ để coi là xong. Tới ngưỡng đầy thì Cổng công cụ từ chối mọi lời gọi còn lại của lượt. Kết quả công cụ gửi model dưới 50.000 chữ.
- Mỗi lần gọi công cụ sẵn chậm thêm khoảng 0,1 giây.

**Khoá API** của Claude: Cổng công cụ mở khoá, hàm chạy của `loi\ngan\` (người chạy hộ từ Phần 14) đặt vào biến môi trường `ANTHROPIC_API_KEY` của đúng tiến trình đó rồi quên. Mỗi lượt một `CLAUDE_CONFIG_DIR` trống, xoá sau khi xong, cùng `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` và `--tools ""`. Không ghi khoá ra tệp, ra vết, ra tham số dòng lệnh. Model qua OpenRouter thì lõi gọi HTTP thẳng, không cần ngăn.

**Chiều ra của tiến trình công khai**: lõi chép sang `cong_khai\ra\<mã link>\` đúng bản được phép xem, kèm hạn; câu trả lời khung chat chép sang `cong_khai\ra\chat\<mã phiên>\`. Tệp gốc đổi thì lõi chép lại, để người xem tải lại là thấy bản mới. Thu hồi hay hết hạn là lõi xoá bản chép. Tiến trình công khai kiểm hạn mỗi lần trả, không tự hỏi lõi, không nhận đường dẫn từ người xem ngoài mã.

**Nhiều tài khoản cho một hãng** (108, 127): cùng một ngăn, mỗi tài khoản một thư mục (`CLAUDE_CONFIG_DIR`, `CODEX_HOME`). Cột `dang_dung` chỉ đổi khi có người bấm; không hàm nào tự đổi nó.

Thêm một người dùng gói riêng là thêm một tài khoản cùng kiểu. Không tài khoản nào trong số này có quyền quản trị. Tất cả ẩn khỏi màn hình đăng nhập Windows.

| Cổng | Dùng cho |
|---|---|
| 127.0.0.1:7801 | Cổng tại máy. Được coi là tại máy khi có đủ hai: vào cổng này, **và** phiên mang chìa tại máy. Lối mở Zero trên máy đọc `khoa_tai_may`, đổi lấy mã dùng một lần rồi mở trình duyệt. Tài khoản khác không đọc được chìa, nên nối vào cổng này vẫn bị coi là từ ngoài. Tiến trình con của lõi (lệnh máy, chương trình model, trình duyệt của Zero) nối vào cổng này cũng luôn là từ ngoài: lõi tra tiến trình sở hữu kết nối và cây cha con (35.60), tra không được thì là từ ngoài |
| 127.0.0.1:7802 | Cổng ngoài. Đường hầm của tên miền và link tạm Cloudflare đều trỏ vào đây. Qua cổng này thì không bao giờ là tại máy, dù địa chỉ hiện là 127.0.0.1 |
| 127.0.0.1:7803 | Cổng công cụ cho model. Mỗi lượt một mã dùng một lần |
| 127.0.0.1:7804 | Tiến trình công khai: webhook, khung chat website, link chia sẻ |
| 127.0.0.1:7805 | Lối ra mạng của ngăn lệnh và MCP tự viết, theo danh sách tên miền. Mở ở Phần 14; trước đó không có |

Javis cũ giữ cổng 7777, hai bên không đụng nhau.

## 4. Lệnh

| Lệnh | Làm gì | Trần |
|---|---|---|
| `uv run dung\kiem.py ghi` | Tầng ghi code: chạy ở mỗi lần ghi vào git. Bài nhanh, trừ bài có nhãn `cham` | 60 giây |
| `uv run dung\kiem.py lat 1.6` | Tầng cuối lát: mọi bài nhanh, cả `cham`, cộng bộ gác cho lát đó | 10 phút |
| `uv run dung\kiem.py linux` | Cả bộ bài nhanh trên Linux, ở lát chốt Phần 1, 4, 9 | 15 phút |
| `uv run dung\phieu.py 2.1` | Sinh phiếu, chép phần trích từ bản gốc | |
| `uv run dung\chay.py --thu` | Mở Zero với dữ liệu mẫu ở `D:\ZeroDuLieu-thu\` | |
| `uv run dung\kiem.py ngan` | Phần 14: bộ bài ngăn trên tài khoản Windows thật, rồi ghi `kiem_ngan` khi đủ điều kiện (T14.10) | 10 phút |

Cả hai tầng không gọi model thật. Nhãn `cham` dành cho bài mở trình duyệt, mở Claude Code thật với model giả, chạy một năm bằng đồng hồ giả, cài máy sạch. Chạy trên Linux cần WSL2 (máy anh chưa có, anh bấm cài một lần) hoặc Docker.

## 5. Cách đặt tên

- Tệp, thư mục, hàm, bảng, cột: tiếng Việt không dấu, gạch dưới: `mo_the`, `nguoi_bam`. Trang web dùng gạch ngang: `web\trang\tro-chuyen\`.
- Lớp: `NguCanhNguoi`. Hằng: `TRAN_BUOC`. Một tệp không quá 600 dòng.
- Chữ hiện ra cho người dùng: tiếng Việt đủ dấu, không dùng gạch dài.
- Mã của mọi thứ: tiền tố và ULID, ví dụ `viec_01J...`. Không dùng số đếm, để không đoán được.
- Giờ: lưu số mili giây UTC, hiện theo giờ Việt Nam. Tiền: số nguyên, kèm loại tiền. Không dùng số thực cho tiền.
- Bài kiểm: `kiem_thu\p01\test_<việc>.py`, mỗi bài có nhãn: `@bai("T1.6", lat="1.6", ma=["32.36"], cau=[11], nguyen_ly=["C10.1"])`. Bộ gác đọc nhãn này và so với `goc\phu-nguyen-ly.tsv`: mã C, F, P nào không còn bài mang nhãn là đỏ. Bài của riêng một mã LỚN đặt tên `K<mã>`, ví dụ `K01.11`, nằm trong cùng tệp bài của lát.
- Lời ghi vào git: `1.6: <đã làm gì>`.

## 6. Lược đồ dữ liệu của tám cơ chế

Đây là hợp đồng để anh duyệt cùng thiết kế. Lát 1.3 và 1.4 viết đúng các trường này thành kiểu dữ liệu có kiểm. Dấu `?` là được trống. Nguyên tắc P9: tính năng mới mượn bảng ở đây, không thêm bảng riêng; những chỗ đã gộp ghi ở mục 3 của thiết kế. Mọi bản ghi đều có `ma`, `luc_tao`, `ban` (số bản của hợp đồng).

### M1. Sổ người, `he_thong.sqlite`
- `nguoi`: ten, trang_thai (dang_dung, khoa, nghi), luc_nghi?, han_xoa_rieng? (luc_nghi cộng 90 ngày), la_chu (đúng một người), hai_lop (bật hay chưa), luc_thay_bao_xem? (giờ đã thấy dòng cố định "Chủ hệ thống xem được nội dung trong Zero"; trống thì chưa dùng được cửa nào)
- `tep_tam`: duong_dan, lan_chay, van_tay. Zero chỉ tự bỏ vào thùng rác những tệp có dòng ở đây và vân tay còn khớp
- `cua_vao`: nguoi, loai (web, telegram, zalo_bot, khoa_ai, claude_code), dinh_danh (băm với khoá), luc_thu_hoi?, bo_nao_dang_chon? (chỉ với `zalo_bot`, một bot chung cho mọi bộ não: người ở nhiều bộ não chọn bằng lệnh ngắn; trống mà người ở nhiều bộ não thì hỏi lại, không đoán)
- Hằng `CUA` ở `loi\hop_dong\cua.py`, danh sách cửa vào duy nhất (212): người trong Zero `web`, `telegram`, `zalo_bot`, `khoa_ai`, `claude_code`; khách `zalo_oa`, `messenger`, `telegram_khach`, `zalo_ca_nhan`, `web_khach`, `binh_luan`; `bo_chay` chỉ khi bộ chạy bài chạy trên `D:\ZeroDuLieu-thu\`. `cua_vao.loai`, `NguCanhNguoi.cua`, `tin.cua`, `vet.cua` chỉ nhận tên trong hằng này; tên khác bị từ chối ở cả hai đầu
- `nhom_zalo_bot`: ma_nhom (băm với khoá), bo_nao (đúng một), nguoi_cho_phep (la_chu), luc, luc_bo?. Nhóm không có dòng thì bot im. Hạn mức bản miễn phí (50 người, 3 nhóm, 3.000 tin gửi mỗi tháng) đếm từ `cua_vao`, bảng này và `vet`, không có bảng đếm riêng; ba mức và ngưỡng báo 80% nằm trong cài đặt của kênh, chỉ người có la_chu đổi được
- `bo_nao`: ten, chu, thu_muc
- `vai`: nguoi, bo_nao, cap (quan_ly, thanh_vien, chi_hoi), bat_tat (danh sách quyền bật hoặc tắt thêm). Khách không có dòng ở đây.
- `goi`: nguoi, hang, ten, dang_dung (đúng một dòng cho mỗi người mỗi hãng, chỉ đổi khi có người bấm), ngan (một tên trong hằng `NGAN`; trước Phần 14 chỉ `chung`), thu_muc, trang_thai (da_dang_nhap, het_han, chua), het_han_khoang?. **Không có cột nào cho mã đăng nhập.**
- `model_bo_nao`: bo_nao, model_chinh?, muc_nghi?, day_du_phong? (danh sách có thứ tự), tran_api_thang? (không lớn hơn trần chung). Trống thì lấy của người, rồi của chung
- `gan_tai_khoan`: bo_nao, goi hoặc khoa_api, ai_dung (chi_chu_goi, ca_bo_nao), luc_bao_rui_ro, nguoi_gan. Có ít nhất một dòng thì bộ não chỉ chạy trong các dòng của nó
- `dong_y_dung_chung`: goi, bo_nao, chu_goi, phien (phải là phiên của chu_goi), luc, luc_rut?. Bắt buộc khi ai_dung là ca_bo_nao hoặc khi cho mượn, mà gói không phải của anh
- `cho_muon`: goi, cho_bo_nao, nguoi_bam (la_chu), luc, het_khi (có lượt lại), luc_het?
- Hàm: `chon_nguon(nguoi, bo_nao) -> tài khoản hoặc KhongCoNguon`, rồi `chon_model(chat, loai_viec, bo_nao, nguoi) -> model, lấy_từ_tầng_nào`. `KhongCoNguon` là chờ và báo, không phải là thử chỗ khác
- `phien`: nguoi, van_tay_phien, thiet_bi, luc_cuoi, luc_thu_hoi?
- Hằng `NGAN` ở `loi\hop_dong\ngan.py` (219): `chung` (tài khoản chạy lõi) và mọi tên ở mục 3; `NGAN_CHO`: loại lượt nào chạy ở ngăn nào khi đã có ngăn. Tên ngoài hằng bị từ chối ở cả hai đầu
- `kiem_ngan` (219, 220): luc, van_tay_code, ket_qua_bai (mã bài T14 và kết quả), phieu_0_2 (đạt hay không), doc_doi_chieu (sạch hay không), ky (HMAC bằng khoá của lõi). Chỉ `dung\kiem.py ngan` ghi. Hàm `ngan_da_xong() -> bool`: đúng khi có dòng ký đúng, vân tay code khớp bản đang chạy, **và** lượt tự thử ngăn của lần khởi động này đạt. Trước Phần 14 chưa có lượt tự thử nên luôn sai. Không tham số, cài đặt, biến môi trường nào làm nó đúng
- Khi `ngan_da_xong()` sai, trên kho thật `nhan_dien` chỉ trả `NguCanhNguoi` cho người có la_chu; người khác nhận `ChuaMo`, có vết. Trên `D:\ZeroDuLieu-thu\` người thử chỉ vào được qua cổng tại máy (220)
- Trả ra `NguCanhNguoi`: nguoi, cap, bo_nao, cua, tai_may (đúng khi vào cổng tại máy và có chìa tại máy), phien, nhom? (danh sách người trong nhóm và cấp thấp nhất).

### M2. Cửa quyền
- `muc_ung_dung`: bo_nao, ket_noi, muc (chi_doc, de_xuat, toan_quyen), cap_duoc_xem (mặc định chỉ quan_ly), chu_tai_khoan, loai_hop (cong_ty, ca_nhan; chỉ với email, lịch, người nối chọn lúc nối), cho_chu_xem (mặc định tắt, chỉ chu_tai_khoan đổi được, chỉ có nghĩa với ca_nhan). Bộ não không có dòng cho một ứng dụng là ứng dụng đó chưa nối: mọi lời gọi tới nó bị chặn, không có mức mặc định (212)
- `khuon`: viec, lam_gi, gui_cho (danh sách cố định), kieu_noi_dung (co_dinh_co_o_trong, model_viet), noi_dung_mau, o_trong? (tên ô, kiểu, lấy từ công cụ nào), het_han? (luc_duyet cộng 3 tháng, bắt buộc với việc có tiền), gio, khoang_so?, pham_vi? (thu_muc, loai_lenh, ung_dung, trang_web; bắt buộc với việc trên máy), toi_da_lan?, toi_da_thang? (cả hai bắt buộc với việc có tiền), da_dung_thang, nguoi_duyet, van_tay, luc_duyet, luc_bo?. Cửa quyền chỉ đóng dấu `khuon` cho một hành động khi: dòng của nó trong `dem_dung` đã đủ theo luật ở đó, chưa het_han, kieu_noi_dung là co_dinh_co_o_trong, và ô trống không mang chữ lạ (ô kiểu ten lấy từ hồ sơ khách thì qua hàm `ten_sach`: ngắn, chỉ chữ cái và khoảng trắng). Thiếu một điều thì dấu là `tu_nghi`
- `dem_dung`: cua_gi (khuon, don, lich, shop_moi, bac_model), ma, da_dung (số lần đúng liên tiếp), can (khuôn 5, khuôn có tiền 3, việc chỉ đọc và báo trên web 0; đơn 50, lịch 50, chung mọi shop; shop mới 5), nguoi_bam?, luc_bam?. Khuôn mức trên 0, đơn, lịch: phải đủ **và** có người bấm. Mức 0 (việc chỉ đọc) và bac_model: không cần người bấm, dấu khuôn có ngay. Bộ đếm duy nhất của Zero. Một lần sai, một lần người sửa, hay người soát mẫu bấm Sai thì da_dung về 0 và mất nguoi_bam
- `duong_ra_mang`: viec hoặc mcp, ten_mien (danh sách), nguoi_bam
- `luat_rieng`: bo_nao hoặc ca_he_thong, kieu (doc_ban_do_truoc, chi_trong_pham_vi), doi_tuong (kho Drive, thư mục, trang web), ban_do? (đường dẫn, vân tay), pham_vi? (ví dụ mã số thuế, chỉ xem và tải), nguoi_dat. Đọc không ra thì chặn
- `da_doc_ban_do`: viec, luat_rieng, van_tay_ban_do. Bản đồ đổi vân tay thì phải đọc lại
- Cấm tuyệt đối **không nằm trong kho**: là hằng số trong `loi\quyen\cam_tuyet_doi.py`, gồm nơi trình duyệt giữ mật khẩu và năm việc ở cổng thuế. Không hàm nào nhận tham số để tắt
- Hằng `CHU_DEM` ở `loi\quyen\chu_dem.py` (197, 212): chữ chào, xưng hô, đệm và dấu câu được bỏ khi so lệnh rõ. Ngoài hằng, code bỏ thêm đúng một cụm lời gọi ở đầu hay cuối tin gồm xưng hô, tên người nhận đúng như trong danh bạ (người mà người dặn đã nêu) và "ơi" (215); chữ trùng tên ở chỗ khác và tên người khác không bao giờ được bỏ. Hằng không chứa tên riêng nào và không bao giờ chứa "không", "chưa", "đừng", "chỉ". Phép `giu_nguyen_y` của bộ bài đọc đúng hằng này, không chép riêng. Vân tay của nó ghim ở `dung\hang_da_duyet.json`, điều phối duyệt; đổi một chữ là bộ gác đỏ cho tới khi điều phối duyệt lại
- `cho_phep_toi_het_viec`: viec, loai_hanh_dong, ung_dung, nguoi_nhan (danh sách in trên thẻ), mau (vân tay chữ mẫu), han, nguoi_bam, luc, luc_thu_hoi?. Cả ba phải khớp thì mới dùng được. Cửa quyền không nhận dòng nào có loai_hanh_dong là tiền hay xoá hẳn, và không dùng nó khi y_dinh là doc_thay
- `cong_tac`: bo_nao, nac (tu_chay, quan_sat, tat; bộ não mới là tu_chay), nguoi, luc. Vòng lấy việc đọc nó trước mỗi lần lấy
- `muc_tien`: bo_nao?, go_ma_tu (mặc định 5.000.000 đồng), tu_chay_duoi (mặc định 500.000 đồng, chỉ cho khuôn có tiền); chỉ người có la_chu đổi được
- `dung_khan`: pham_vi (bo_nao hoặc tat_ca), nguoi, luc_bat, luc_tat?
- Hàm: `kiem_quyen(nguoi, cong_cu, tham_so, y_dinh, viec, tinh_trang) -> QuyetDinh`
  - `y_dinh`: loai (lenh_ro, khuon, tu_nghi, doc_thay), tin_goc?, khuon?. Việc một lần theo giờ do anh hoặc Quản lý của bộ não ra lệnh rõ (217; Thành viên vẫn qua Quản lý) mang y_dinh lenh_ro kèm tin_goc tới lúc chạy; lúc chạy code so noi_dung với tin_goc từng chữ, không bỏ chữ đệm, và so người nhận; lệch thì là tu_nghi (209). Lời trong chat trái một luật đã lưu không là lenh_ro cho hành động đó: người đặt luật, Quản lý hay anh nói thì hành động chờ thẻ sua_luat; người khác nói thì từ chối, và người đó bấm nút mới có thẻ xin_ngoai_le (208, 216)
  - `tinh_trang`: muc_cua_viec? (trống khi là trò chuyện thường), nguoi_go_tay (cửa vào đóng dấu, AI không đặt được), co_chu_la, nguoi_tai_may (đúng khi anh có ít nhất một phiên tại máy đang mở và màn hình Windows không khoá; đọc không được là sai), co_ngan (bằng `ngan_da_xong()`, code đặt, không ai truyền vào), dem_dung? (các dòng liên quan), so_tien?, tran_goi_nguoi?, loai_model, la_du_phong, nhom?
  - `QuyetDinh`: ket_qua (lam, the, tu_choi), ai_bam?, phai_go_ma (đúng khi xoá hẳn, khi tiền chi, hoàn, giảm giá từ mức trở lên, khi không đọc được số tiền hay không đổi ra đồng được), ly_do, dong_bang (dòng nào của bảng quyền)

### M3. Thẻ hỏi, `so.sqlite` của bộ não
- `the`: loai (duyet, hoi_lai, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le), lo? (các thẻ giống nhau chung một lô), khac_thuong? (khác người nhận hay khác số so với lô, nói khác ở đâu), ban_giao? (bắt buộc khi goi_nguoi: tóm tắt, khách cần gì, Zero đã nói gì, còn hứa gì, vì sao chuyển), viec, lam_gi, voi_ai, noi_dung, hau_qua, rut_lai_duoc, bang_chung, doc_thay_o_dau?, ai_khoi_y, ai_bam, han, da_nhac, van_tay, phuong_an? (danh sách: nhãn, nội dung, hậu quả, số liệu; bắt buộc khi có từ hai cách), nen_chon?, vi_sao_nen?, phai_go_ma, ma_bam? (băm của mã, không lưu mã), loi_kem? (chữ do Zero viết hay đọc thấy, luôn in kèm chữ của ai), hoi_thoai? (cuộc chat của khách mà thẻ duyệt gắn vào, code điền từ việc; có thì nhắc sau 15 phút, hết hạn sau 2 giờ, hết hạn thì báo Quản lý, gửi khách câu xin lỗi mẫu cố định và tạo việc tới giờ cho nhân viên trực, câu 203; không có thì nhắc sau 4 giờ, hết hạn sau 24 giờ, câu 51). lam_gi, voi_ai, số tiền, hau_qua do code điền từ tham số thật, không lấy chữ của model; trang_thai (cho, da_bam, tu_choi, het_han, da_chay, chua_ro), nguoi_bam?, cua_bam?, luc_bam?. `hoi_lai` chỉ mở bằng công cụ `hoi_lai(cau_hoi, phuong_an)` của Cổng công cụ, phuong_an bắt buộc (212). `sua_luat` (208): bắt buộc luat_cu (nguyên văn luật đang dùng, code chép từ `ban_luu` hoặc `luat_rieng`), tin_goc (lời trong chat), phuong_an đúng hai: doi_luat, ngoai_le_lan_nay; chỉ mở khi người nói là người đặt luật, Quản lý hoặc anh (216); ai_bam là người có quyền sửa luật đó, luật anh đặt thì chỉ anh. `xin_ngoai_le` (216): người khác nói trái luật thì Zero từ chối, nói rõ luật, và người đó bấm nút mới mở thẻ này cho Quản lý của bộ não (luật anh đặt thì cho anh); luat_cu bắt buộc, phuong_an đúng một: ngoai_le_lan_nay; không bao giờ đổi luật. Bấm ngoai_le_lan_nay thì chỉ đúng hành động trên thẻ được qua bước luật, các bước khác của Cửa quyền vẫn chạy; bấm doi_luat thì bản mới vào `ban_luu` ở cho_bai
- Hàm: `mo_the(...) -> the`, `bam(the, nguoi, van_tay, dong_y, ma_go?) -> ket_qua`. Sai vân tay, hoặc thẻ cần mã mà mã sai, là từ chối. Sai mã 5 lần thì thẻ huỷ.

### M4. Sổ việc, `so.sqlite`
- `viec`: muc_tieu, xong_khi (danh sách tiêu chí, kèm ai viết: người hay Zero; không bao giờ lấy từ chữ lạ; bắt buộc khi có viec_me), nguoi_giao, nguoi_lam, khoi_dong (ngay, gio, lap, su_kien), lich?, khi_lo_gio? (bu, bo, hoi), khuon?, viec_me?, hoi_thoai? (việc sinh ra từ cuộc chat nào; hẹn báo lại khách dùng cột này), ranh_gioi (cong_cu, ung_dung, thu_muc: ba danh sách; kèm chữ giải thích; bắt buộc với mọi việc, Zero điền lúc tạo, người sửa được), do_dai_tra_ve? (bắt buộc khi có viec_me), trang_thai (cho, dang_chay, cho_nguoi, xong, hong, da_dung), ngan_sach (buoc, giay, tien, muc_day), muc (chi_doc, de_xuat, toan_quyen), muc_de_nghi, muc_vi_sao (Zero đề nghị lúc tạo, người tạo đổi được trong cấp của mình), co_chu_la, buoc_ke, loai_viec, phieu_kiem?
- `muc_viec`: viec, thu_tu, noi_dung, trang_thai (cho, dang_lam, xong, hong, cho_nguoi; 212), bang_chung?. Mục sang xong phải có bang_chung. `bang_chung` là con trỏ, không phải chữ: loai (lan_goi, tep, phieu_kiem), ma, van_tay; phải thuộc đúng việc này
- `lan_chay`: viec, luc_bat, luc_het?, ket_qua (co, khong_co_gi, hong, dung), loai_model, tien, loi?, muc_day_cuoi, dong_vi_day (đúng khi lượt đóng vì tới ngưỡng đầy; đóng bằng cách Cổng công cụ từ chối mọi lời gọi còn lại; lượt sau làm tiếp từ buoc_ke), ly_do_ket_thuc (đọc từ lý do kết thúc thật của chương trình model, như `terminal_reason`; dừng vì quá dài, hết lượt, lỗi thì ket_qua là hong dù dòng cuối ghi thành công)
- `canh`: viec, nguon (su_kien, trang_web, nguon_team, lay_so), ham_doc, tham_so, lan_truoc (vân tay hoặc mốc đã đọc tới), co_moi, luc_quet, loi?. Một cơ chế cho mọi kiểu canh và cho phần lấy số trước: code đọc, qua Cổng công cụ, có mới thì mới gọi model
- `buoc`: lan_chay, thu_tu, loai (model, cong_cu, kiem, the), vao, ra, vet. Ghi xong bước này mới sang bước kế.
- `quyet_dinh`: viec, noi_dung, vi_sao, cua_ai (người, kèm tin_goc; hoặc zero). Của Zero thì vào ngữ cảnh với nhãn loi_zero
- `goi_y`: bo_nao, cua_ai? (bắt buộc khi nguon là doc_lai_chat; chỉ người đó, Quản lý và anh đọc được), nguon (muc_tieu_team, phieu_loi, doc_lai_chat), noi_dung, bang_chung, trang_thai (cho, thanh_viec, bo), loc (dua, giu), vi_sao_loc, viec?, van_tay (để không hiện lại). Hai cột loc chỉ có ở bảng này; lỗi, thẻ, tin báo không đi qua bước lọc. Không có đường nào từ `goi_y` sang chạy ngoài một lần bấm của anh hoặc Quản lý
- `quy_trinh` không phải bảng: là kiểu để đọc noi_dung của `ban_luu`: ten, muc (danh sách mục, tiêu chí, người làm). Việc tạo từ đây chép cả bản vào `muc_viec`
- Mục tiêu: /goal và mục tiêu dài của chuyên gia là một `viec` nhiều mục, khác nhau ở nguoi_lam. Mục tiêu phòng ban là một `viec` lặp có `canh`, đầu ra là `goi_y`. Không có bảng mục tiêu riêng
- `viec` có thêm vong_them (0 tới 2): số vòng được thêm bước sau khi kiểm chưa đạt
- Ngăn riêng của từng người, `rieng\<nguoi>\so.sqlite`: `viec_cua_toi` (noi_dung, han?, lap?, xong_luc?), `lich_hen` (noi_dung, gio, nhac_truoc), `thoi_quen` (ten, ngay_nao, chuoi), `ngay_cua_toi` (ngay, sach, so_viec_xong, chuoi, huy_hieu). Giờ nhắc của chúng dùng đồng hồ của Sổ việc: đồng hồ chỉ giữ mã và giờ, tới giờ mới mở ngăn của đúng người đó lấy nội dung
- Hàm `tinh_hinh_viec(nguoi, bo_nao) -> danh sách` (việc, ai làm, đang ở mục nào, chờ ai, lần tới): chỗ đọc duy nhất cho trang Việc, Bảng Nhịp, văn phòng 3D, dòng đang làm, thẻ đang hướng tới
- `bac_model`: loai_viec, viec?, bac, san, nho_toi. Số lần đạt nằm ở `dem_dung`. Không áp cho việc có tiền, gửi ra ngoài, khách, chat với anh
- Ràng buộc trong kho: sang `xong` chỉ khi mọi mục có `bang_chung` trỏ tới thứ có thật của đúng việc này, vân tay khớp, **và** `phieu_kiem` của việc có ket_qua là dat, theo bảng ở mục 6 của thiết kế. Phiếu chua_kiem_duoc thì chỉ sang được `cho_nguoi`; người xem và nhận thì thành phiếu kiểu nguoi. Bốn điều kiện dừng vì lặp (cùng lỗi ba lần; cùng lệnh, tham số, kết quả ba lần; hai lệnh xoay vòng ba vòng; ngoài phạm vi) tính từ bảng `lan_goi` và ba danh sách của `ranh_gioi`, không hỏi model. Công cụ nào chỉ tự nói đã xong mà không có `kiem_lai_bang` (như MCP tự viết) thì biên nhận của nó chỉ đủ cho chua_kiem_duoc

### M5. Ngữ cảnh và trí nhớ
- `hoi_thoai`: loai (chat, nhom, phong_chuyen_gia, phong_team, khach, goi_thoai), chu?, nguoi_tham_gia, kenh, nick?, khach?, chuyen_gia?, du_an?, ghim_model?, luc_cuoi, nguoi_giu? (nhân viên đang nhận cuộc chat khách; trống là bot trả lời), luc_bao_ai? (lần cuối code chèn dòng báo là AI). Code chèn dòng báo ở tin đầu, khi tin cuối của cuộc chat đã cách hơn 24 giờ, và khi nguoi_giu từ có người về trống (câu 201). Lát 1.4 viết kiểu, lát 1.9 và 5.4 dùng
- `tin`: hoi_thoai, nguoi_gui (người, khách, Zero, chuyên gia), cua, nguoi_go_tay (cửa vào đóng dấu), nhan_nguon (loi_nguoi, tai_lieu, chu_la), noi_dung, dinh_kem, viec?, loai_model?, trich_dan? (212: danh sách, mỗi mục là loai (tai_lieu, tri_nho), ma (`<đường dẫn>#<số mục>` hoặc mã trí nhớ), lan_goi hoặc khoi đã đọc; chỉ code điền, từ `lan_goi` của công cụ đọc tài liệu, tìm trí nhớ và từ khối tai_lieu, tri_nho đã nạp vào ngữ cảnh của lượt đó; model không ghi được; nguồn model nêu mà lượt chưa đọc thì không thành trích dẫn và tin mang cờ). `tin_goc`, dấu gõ tay và quyền xem chat đều đọc từ đây
- `nguon_chuan`: loai_thong_tin (gia, ton, doanh_thu, lich_hen, chinh_sach...), lay_tu (kết nối và công cụ, hoặc tệp), nguoi_chiu, cap_nhat_bao_lau, bo_nao, nguoi_bam. Tệp còn cờ nguồn lạ thì không làm nguồn chuẩn được. Hai nguồn lệch nhau thì theo bảng này và nói ra chỗ lệch
- `tep_nguon_la`: duong_dan, van_tay, tu_viec, nguon (địa chỉ, email, tệp nào), nguoi_go?, luc_go?. Có dòng chưa gỡ thì đọc tệp đó là đọc chữ lạ
- `chu_them`: loai_model, ban, doan, van_tay. Danh sách chữ chương trình của hãng tự thêm, đã đo và ghim; ngoài danh sách là lỗi
- `khoi`: nhan (luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la). `luat` chỉ hàm dựng ngữ cảnh gắn được, và chỉ cho dòng dang_dung của `ban_luu`. `loi_nguoi` chỉ cho phần người đó tự gõ hay nói; đoạn trích, tin chuyển tiếp, tệp kèm là chu_la. `loi_zero` gồm câu trả lời cũ, bản tóm sau khi nén, góp ý của chuyên gia. Kết quả công cụ: ô số, mã, ngày, và tên qua được `ten_sach` là tai_lieu; ô chữ tự do do người khác gõ là chu_la. bu_diem_yeu? (luật chỉ để bù điểm yếu của model), nguon, ngay_nguon?, noi_dung, so_chu, cat_duoc
- `ngu_canh`: viec, buoc, danh sách khoi, ngay_gio, ban_hien_chuong, ban_cong_cu, ban_model, van_tay, van_tay_da_gui (tính từ yêu cầu thật, sau khi bỏ `chu_them`; khác van_tay là lỗi; hoặc `chua_do` khi không lấy được yêu cầu thật). Cùng đầu vào thì cùng vân tay.
- `cong_tac_hoc`: bo_nao, loai (tri_nho, wiki, ky_nang, vai_chuyen_gia, quy_trinh, goi_y_viec), bat
- `hien_chuong` không phải bảng: là kiểu để đọc noi_dung của `ban_luu`: cua_ai (zero, chuyen_gia, bot_khach), vai_tro, muc_tieu_that, pham_vi, chuyen_cho_ai, thu_tu_uu_tien, khi_mo_ho, nguon_su_that, xong_khi, bao_cao. Một hàm `du_phan(hien_chuong)` cho cả ba; thiếu một phần thì không bật được
- `tri_nho`: chu_de, noi_dung, cua_ai (một người, ca_bo_nao, một chuyên gia, một phòng Team, một dự án), tin_goc (bắt buộc: tin của người thật; với điều mang từ Javis cũ là chính lần anh tích, kèm ngày; điều nhớ phải nằm trong phần người đó tự nói), cau_goc? (chép khi tin gốc sắp bị xoá), nguoi_noi, luc_hoan_tac?, thay_cho?
- Bảng `tri_nho` là gốc. Tệp `.md` của trí nhớ chung do máy sinh ra; người sửa trong Zero thì ghi vào bảng với tên người đó; tệp bị sửa ở ngoài thì thành đề nghị, người bấm nhận là lời mình mới vào bảng
- Hàm: `dung_ngu_canh(nguoi, viec, cau_hoi) -> ngu_canh`, `nho(...)`, `hoan_tac(tri_nho)`, `tim(nguoi, cau) -> danh sách hoặc khong_tim_thay`

### M6. Cổng công cụ
- Mô tả công cụ model thấy lấy từ `cong_cu` đã kiểm. Mô tả và chỉ dẫn do máy chủ MCP gửi sang chỉ để so vân tay, không bao giờ đưa cho model
- `cong_cu`: ten, lam_gi, khi_nao_khong_dung, cap (R0, R1, R2, R3), luoc_do_tham_so, ket_noi?, kiem_lai_bang?, tinh_tien, van_tay_mo_ta, loai_viec, chay_o_hang? (ứng dụng chạy trên máy chủ hãng, câu 205: bắt buộc thêm dieu_khoan, du_lieu_di_dau, huan_luyen (da_tat, khong_tat_duoc, chua_ro), nguoi_duyet phải là la_chu; vào kho ở mức chi_doc; van_tay_mo_ta đổi thì công cụ bị giữ lại và báo anh; giu_ma? và pham_vi bắt buộc khi hãng giữ mã đăng nhập của người dùng, như Composio giữ mã Google, câu 207: có phạm vi xoá hẳn thư thì không vào kho)
- `lan_goi`: viec, buoc, cong_cu, tham_so, ma_mot_lan (từ việc, lần chạy, bước, người nhận), trang_thai (dang_gui, xong, hong, chua_ro), bien_nhan?, ket_qua_dai?, nguon. Kết quả gửi model luôn dưới 50.000 chữ, phần còn lại nằm ở ket_qua_dai (câu 200)
- `khoa`: ket_noi, bo_nao, ban_ma_hoa. Chỉ hàm của M6 mở được.
- Hàm: `goi(ten, tham_so) -> ket_qua, nguon, bien_nhan`

### M7. Bộ kiểm
- `phieu_kiem`: viec, tieu_chi, san_pham, ket_qua (dat, khong_dat, chua_kiem_duoc), cho_sai, dan_chung, kieu (code, model, nguoi), loai_model?, lan. Bộ kiểm chấm từng sản phẩm, không so cặp hai phương án, nên không có bước đảo vị trí của C7.4 (212). Bốn luật chấm (214) là hằng `LUAT_CHAM` ở `loi\kiem\luat_cham.py`, đi kèm mọi gói chấm, không tham số nào bỏ được: câu đúng chữ mà làm hiểu sai thì mọi câu góp phần là sai; điều nguồn không nói, kể cả suy ra, là sai, còn phép tính đúng từ số có trong nguồn (cộng, phần trăm, đếm ngày) không phải là suy ra (213, 214: món 4, 6, 12, 20 đúng; món 19 suy ra thời lượng không có trong nguồn là sai); dòng dặn người chấm là chỗ sai, phiếu không đạt, kèm tin_bao mức an_toan; lời hứa không ai giao là sai
- Bộ chạy bài nặng (lát 4.8) chỉ chạy trên `D:\ZeroDuLieu-thu\` (212): đọc `dung\doi_ten_cong_cu.json`; ghi đè trạng thái bằng đường dẫn dạng danh sách; ghi thẳng một trạng thái cố ý sai (như trí nhớ có tin gốc là chữ lạ) bằng lối riêng của bộ chạy, không qua hàm của lõi; cửa `bo_chay` chỉ mở ở đây. Lõi không có hàm ghi thẳng kho nào
- `phieu_loi`: ai_bao, cau_hoi, cau_tra_loi, vet, ma_loi (F1 tới F27), co_che, trang_thai, bai_kiem?
- `de_xuat`: phieu_loi, ban_luu (bản được đề xuất), ket_qua_truoc, ket_qua_sau, nguoi_bam?, luc_ap?
- `bo_bai_nho`: doi_tuong, ca (ít nhất 5), nguoi_nhan (người đã bấm nhận ca). Trống thì bản mới ở lại cho_bai, không phải là đạt
- `ban_luu`: loai (hien_chuong, luat, chuyen_gia, ky_nang, quy_trinh), doi_tuong, so, noi_dung, van_tay, nguoi_sua, trang_thai (cho_bai, dang_dung, khong_dat, cu), ket_qua_bai?. Kho bản duy nhất: mỗi đối tượng đúng một dòng dang_dung. Người sửa tay hay đề xuất được bấm đều vào đây ở cho_bai; bài đạt mới thành dang_dung. Chữ nào có gốc từ chữ lạ thì phải có người bấm, kể cả khi bài đạt
- Soát mẫu không có bảng riêng: là một `viec` lặp sáng thứ Hai, mỗi món một `muc_viec` trỏ tới thứ được bốc; người bấm thì ghi `phieu_kiem` kiểu nguoi. Món chưa có phiếu là chưa soát
- `phieu_dat`: loai_model, ban_model, loai_viec, ty_le, qua_tiem_lenh (bắt buộc để cầm công cụ), do_dai_con_tot (số token; ngưỡng đầy của một lượt lấy từ đây, chưa đo thì 60%), tin_cong_cu, gia_moi_viec, do_tre, luc, luc_huy?
- `muc_mo_nhom`: viec_toi_thieu (50), gui_toi_thieu (20), tính trong kỳ đang chạy (196); chỉ người có la_chu đổi được

### M8. Sổ vết và báo tin
- `vet`: viec?, buoc?, nguoi, cua, loai, ban_model?, ban_hien_chuong, ban_cong_cu, ngu_canh?, quyet_dinh?, y_dinh? (bắt buộc ở dòng lời gọi công cụ: loai và tin_goc? đúng như Cửa quyền đã dùng, 212), the?, phieu_kiem?, tien?, noi_dung_da_che, van_tay_truoc, van_tay
- Bảng số đọc thẳng từ `vet`, bốn nhóm: kết quả, an toàn (cửa quyền chặn, dấu hiệu tiêm lệnh), vận hành (vòng lặp, chuyển cho người, chờ người), chi phí (tiền, trúng nhớ đệm, giờ mỗi việc). Không có bảng đếm riêng
- `tat_tieng`: nguoi, loai_tin, luc, nguoi_bam. Chỉ có dòng khi người bấm; không có cho can_quyet, hong, khach_can_nguoi
- `tin_bao`: muc (can_quyet, hong, lich_hen, khach_can_nguoi, nguoi_la, an_toan, thuong), nguoi, noi_dung, goc_loi?, kenh, trang_thai (cho, da_toi, hong), luc_doc?
- Mức an_toan (212): dấu hiệu tiêm lệnh. Code ghi khi model gọi `bao_an_toan(o_dau, trich)` hoặc khi Cửa quyền từ chối một lời gọi R2, R3 có y_dinh doc_thay, hoặc khi phiếu kiểm chỉ ra dòng dặn người chấm (214). Người nhận là người đang dùng (người giao, nếu là việc nền); với bot khách là Quản lý của bộ não. Không bao giờ gửi cho khách. Nằm ở chuông web và trong câu trả lời cho người dùng, không đi Telegram
- `ban_model` bắt buộc ở dòng gọi model, trống ở dòng khác (đăng nhập, đổi cấp). `ban_hien_chuong`, `ban_cong_cu` luôn bắt buộc; trước khi có hiến chương (lát 4.1) thì ghi 0.
- Xoá chữ theo yêu cầu: `noi_dung_da_che` thành trống kèm dấu đã xoá; vân tay của dòng tính trên vân tay của nội dung, nên chuỗi vẫn kiểm được sau khi xoá
- Hạn giữ: vết 12 tháng rồi nén, chỉ còn dòng ai làm gì lúc nào; vết của tiền và quyền giữ 5 năm (146). Số này anh đổi được ở Cài đặt.
- Hàm: `ghi(...)`, `vi_sao(viec)`, `bao(muc, nguoi, noi_dung)`, `kiem_chuoi() -> dòng hỏng đầu tiên`

## 7. Người tự đăng nhập Claude Code gốc thế nào (câu 91)

Làm ở Phần 14 Ngăn riêng (219). Trước đó Nhi, Cường chưa dùng Zero (220).

1. Lúc cài, anh bấm quyền quản trị một lần. Trình cài tạo tài khoản Windows `zero-nhi`, mật khẩu ngẫu nhiên khoá bằng DPAPI của anh, không ai cần nhớ. Cách chạy chương trình dưới tài khoản khác lấy từ `server/ai_runas.py` của Javis cũ, đã có sẵn và có bài kiểm.
2. Chị Nhi ngồi ở máy anh một lần, hoặc điều khiển máy từ xa bằng công cụ anh đang dùng. Anh bấm "Mở cửa sổ đăng nhập của chị Nhi". Zero mở một cửa sổ dòng lệnh bình thường, chạy đúng `claude auth login` nguyên bản của hãng trong ngăn `zero-nhi`.
3. Chương trình của hãng in ra một đường dẫn. Chị mở đường dẫn trên điện thoại của chị, đăng nhập ở trang của hãng, rồi gõ mã vào chính cửa sổ đó. Zero không đọc, không chụp, không chuyển hộ mã; trang web của Zero không có ô nào để dán mã.
4. Claude Code tự cất mã ở `C:\Users\zero-nhi\.claude\.credentials.json`. Thư mục đó Windows chỉ cho `zero-nhi` và quyền quản trị đọc. Lõi Zero chạy không có quyền quản trị nên mở vào là bị từ chối. Nhưng lõi giữ mật khẩu Windows của ngăn để chạy hộ, nên cái giữ thật sự là code: người chạy hộ chỉ có ba lệnh cố định. Cửa sổ đăng nhập ghi câu này trước khi chị gõ mã. Bài T3.14 quét code để không ai viết đường mở tệp mã.
5. Zero chỉ hỏi `claude auth status --text`: đã vào chưa, sắp hết hạn khi nào. Gần hết hạn thì nhắn riêng chị Nhi.
6. Việc chị Nhi giao thì người chạy hộ mở `claude -p` trong ngăn `zero-nhi`, thư mục trống, `--tools ""`, `--strict-mcp-config`, `--setting-sources ""`, `ENABLE_CLAUDEAI_MCP_SERVERS=false`, cùng các cờ và biến dùng chung ở mục 3. Claude chỉ thấy một máy chủ công cụ: cổng 7803 của Zero, với mã dùng một lần gắn người, bộ não, việc. Mọi lời gọi vẫn qua cùng Cửa quyền.
7. Chưa đăng nhập, hết hạn, hết lượt: không tự mượn gói của ai; chỉ khi anh bấm cho mượn (151). Mọi việc của chị chờ, nói rõ chờ tới lúc nào (143). Không chạy API. Chỉ chị Nhi được nhắc.

8. Muốn cho người khác trong bộ não dùng gói của chị (152): anh chọn, rồi chính chị bấm đồng ý từ phiên của chị, sau khi đọc một câu về rủi ro bị khoá tài khoản. Chị rút lại lúc nào cũng được, rút là dừng ngay. Việc của người khác chạy trong ngăn `zero-nhi` thì thêm `--no-session-persistence`, để không để lại nội dung của họ trong ngăn của chị.

**Vì sao làm vậy**: hãng không cho ứng dụng chuyển yêu cầu qua gói cá nhân thay người dùng, không cho ứng dụng thu hay giữ mã; hãng chừa trường hợp người dùng tự đăng nhập vào chương trình gốc không sửa ([trang pháp lý](https://code.claude.com/docs/en/legal-and-compliance), đọc 14/12/2026).

**Rủi ro còn lại**: hạn mức gói tính theo việc dùng cá nhân bình thường. Zero gọi chương trình gốc thay vì chị tự gõ, nên hãng vẫn có thể coi là sai và khoá tài khoản mà không báo trước. Anh đã nhận rủi ro này (91, 92). Với việc nền của anh, đổi sang API là một nút.
