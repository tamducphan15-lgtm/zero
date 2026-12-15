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

Thêm một người dùng gói riêng là thêm một tài khoản cùng kiểu. Tên tài khoản của người thêm sau theo mẫu `zero-ng-` cộng 10 chữ cuối của mã người, do `ngan_cua` sinh (mục 6, khối Kiểu của M1); không ai tự đặt tên. Không tài khoản nào trong số này có quyền quản trị. Tất cả ẩn khỏi màn hình đăng nhập Windows.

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
- Mã của mọi thứ: tiền tố và ULID, ví dụ `viec_01J...`. Tiền tố là đúng tên bảng (bản sửa 3). Không dùng số đếm, để không đoán được.
- Giờ: lưu số mili giây UTC, hiện theo giờ Việt Nam. Giờ hiện tại chỉ lấy từ đồng hồ của Sổ việc và truyền xuống dưới tên `luc` (mục 6.0). Tiền: số nguyên, kèm loại tiền, kiểu `Tien` ở mục 6.0. Không dùng số thực cho tiền.
- Bài kiểm: `kiem_thu\p01\test_<việc>.py`, mỗi bài có nhãn: `@bai("T1.6", lat="1.6", ma=["32.36"], cau=[11], nguyen_ly=["C10.1"])`. Bộ gác đọc nhãn này và so với `goc\phu-nguyen-ly.tsv`: mã C, F, P nào không còn bài mang nhãn là đỏ. Bài của riêng một mã LỚN đặt tên `K<mã>`, ví dụ `K01.11`, nằm trong cùng tệp bài của lát.
- Lời ghi vào git: `1.6: <đã làm gì>`.

## 6. Lược đồ dữ liệu của tám cơ chế

Đây là hợp đồng để anh duyệt cùng thiết kế. Lát 1.3 và 1.4 viết đúng các trường này thành kiểu dữ liệu có kiểm. Dấu `?` là được trống. Nguyên tắc P9: tính năng mới mượn bảng ở đây, không thêm bảng riêng; những chỗ đã gộp ghi ở mục 3 của thiết kế. Mọi bản ghi đều có `ma`, `luc_tao`, `ban` (số bản của hợp đồng).

### 6.0 Quy ước chung của hợp đồng (bản sửa 3, 15/12/2026)

Bản sửa 3 lấp những chỗ lát 1.3 phải dừng (`D:\Zero\phieu\ban-giao-1-3.md`, mục A, B, C) và soát trước M5 tới M8 cho lát 1.4: mọi trường có tên, kiểu, được trống hay không, giá trị được nhận; mọi hàm có kiểu tham số và kiểu trả về. Không thêm, không đổi tính năng nào. Khối **Kiểu** ở cuối mỗi cơ chế là chữ ký chính xác về tên trường, kiểu, được trống hay không; chỗ đó lệch lời tả thì khối Kiểu thắng, và phiên con ghi chỗ lệch vào bàn giao. Luật ghi trong lời tả (con số, điều kiện, ai được làm gì) vẫn giữ nguyên hiệu lực, không vì vắng ở khối Kiểu mà mất; luật giữa các trường của từng cơ chế viết đủ ngay dưới khối Kiểu của nó. Trường có ghi "(bản sửa 3)" là trường thêm hoặc đổi tên để một luật đã có ghi được thành dữ liệu.

**Kiểu gốc**

| Tên | Nghĩa |
|---|---|
| `chu` | chữ không rỗng sau khi bỏ khoảng trắng hai đầu |
| `chu0` | chữ, được rỗng |
| `so` | số nguyên từ 0 trở lên. Đúng, sai không đứng thay số. Không trường kiểu `so` nào nhận số thực; chỗ duy nhất của hợp đồng được có số lẻ là bên trong cây `ThamSo` của tham số công cụ (xem dưới) |
| `so_dau` | số nguyên có dấu, chỉ dùng cho mã thoát của tiến trình |
| `dung_sai` | đúng hoặc sai |
| `gio` | số nguyên mili giây UTC |
| `khoang` | số nguyên mili giây, một quãng thời gian |
| `van_tay` | 64 chữ số hệ 16 viết thường: SHA-256; chỗ lời tả ghi "băm với khoá" là HMAC-SHA-256 bằng khoá của lõi |
| `ten` | tên máy đọc, khớp `[a-z][a-z0-9_]{0,47}` |
| `ma[x]` | mã của một dòng bảng `x`: đúng tên bảng, gạch dưới, 26 chữ ULID. Tiền tố của mọi bảng là tên bảng, ví dụ `viec_01J...`, `muc_viec_01J...`. Ba thứ chưa có bảng trong mục này vẫn theo luật đó: `khach` (hồ sơ khách, Phần 12), `du_an` (Dự án, Phần 5), và đối tượng của `ban_luu` (tiền tố là `loai` của nó) |
| `chon(...)` | đúng một giá trị trong danh sách đã nêu |
| `ds[k]` | danh sách có thứ tự, được rỗng. `ds1[k]`: ít nhất một phần tử |
| `?` sau tên trường | được trống |

Mọi bản ghi có ba cột chung: `ma: ma[bảng đó]`, `luc_tao: gio`, `ban: so` (số bản của hợp đồng). Kiểu không phải bản ghi (đi qua ranh giới giữa các cơ chế, hoặc nằm lồng trong một bản ghi) không có ba cột đó; sai số bản chỉ bắt ở bản ghi.

**Chữ tự do** còn ở ba nhóm trường; ngoài ra là danh sách đóng, số, giờ hoặc con trỏ có kiểu. Người hoặc model viết: `noi_dung`, `noi_dung_mau`, `muc_tieu`, `muc_vi_sao`, `vi_sao`, `vi_sao_nen`, `vi_sao_loc`, `giai_thich`, các trường chữ của `TieuChi`, `PhuongAn`, `BanGiao`, `LoiKem`, `ChoSai`, `HienChuong`, `CaThu`, `MucQuyTrinh`, và `lam_gi`, `khi_nao_khong_dung` của hồ sơ công cụ. Code điền từ dữ liệu thật, model không viết được: `the.hau_qua`, `the.voi_ai`, `SoLieu.gia_tri`, `luat_cu`, `cau_goc`, `noi_dung_da_che`, `KhacThuong.o_dau`. Hệ thống ngoài trả về: `bien_nhan`, lời lỗi `loi`.

**Giờ hiện tại, quyết một lần.** Đồng hồ duy nhất là của Sổ việc: giao diện `DongHo` có một hàm `luc_nay() -> gio`. Bản thật đọc giờ máy; bản giả ở lát 1.5 là đồng hồ giả. Chỗ nhận yêu cầu và vòng chạy lấy giờ đúng một lần ở rìa rồi truyền xuống dưới tên `luc`. Hàm của Cửa quyền nhận nó trong `tinh_trang.luc` (code đặt, như `co_ngan`); mọi hàm khác cần giờ thì có tham số `luc: gio`, bắt buộc, không có giá trị mặc định. `luc` chỉ lấy từ `DongHo`: không bao giờ lấy từ trình duyệt, từ kênh, từ tham số của công cụ hay từ chữ của model. Không hàm nào của tám cơ chế tự đọc giờ máy: bài T1.21 quét `loi\hop_dong\` tìm `time.time`, `datetime.now`, `datetime.utcnow`, `time.monotonic`; các lát sau giữ luật này cho cả `loi\`, chỉ tệp đồng hồ thật của Sổ việc được đọc giờ máy.

**Tiền.** Kiểu `Tien`: `so: so`, `loai_tien: chon(VND, USD)`. VND tính bằng đồng. USD tính bằng phần triệu đô (50 đô là `so` 50.000.000), vì một lượt gọi model thường dưới một xu. Đổi giá của hãng ra `so` thì luôn làm tròn lên, ở từng dòng ghi (`vet.tien`, `lan_chay.tien`, tiền giữ chỗ trước khi gọi), để tổng không bao giờ đếm thiếu so với trần API, ngân sách tiền của việc và mốc báo 80%. Số tiền không âm: chi, hoàn, giảm là loại hành động, không phải dấu. Hợp đồng không đổi tiền; hai `Tien` khác loại không so được, và Cửa quyền coi là "không đổi ra đồng được" (phải gõ mã).

**Con trỏ.** Kiểu gốc `ConTro`: `loai: chon(LOAI_CON_TRO)`, `ma: chu`, `van_tay: van_tay`, `ung_dung?: ten` (chỉ với loại tep và chỉ ở trường đính kèm, xem "Tệp đính kèm" dưới đây; ở mọi chỗ khác phải trống). `LOAI_CON_TRO` = lan_goi, tep, phieu_kiem, tin, phieu_loi, ngu_canh, the, muc_viec, ban_luu, tri_nho. Với `tep` thì `van_tay` là vân tay nội dung tệp, và `ma` tính từ một trong ba gốc, tuỳ trường: gốc bộ não, là `bo_nao\<mã>\tep\` (đường dẫn tương đối); thư mục việc, là một thư mục kê ở `ranh_gioi.thu_muc` của việc, nơi việc trên máy làm, không phải một nhánh của `D:\ZeroDuLieu\` (đường dẫn đủ, kho kiểm lúc ghi là nằm trong danh sách đó); và `ket_qua_dai\`, chỉ cho trường `lan_goi.ket_qua_dai` (đường dẫn tương đối từ `D:\ZeroDuLieu\ket_qua_dai\`); với bản ghi thì `ma` là mã của nó, `van_tay` là vân tay của bản ghi lúc ghi con trỏ. Mỗi trường chỉ nhận một phần của danh sách, ghi ở khối Kiểu. Không trường con trỏ nào nhận chữ tự do. Sản phẩm đem kiểm, đầu vào và đầu ra của bước, nguồn của khối, tệp đính kèm không phải bằng chứng nên dùng `ConTro`.

**Tệp đính kèm.** Mọi trường đính kèm của mục 6 (`the.dinh_kem`, `tin.dinh_kem`) là danh sách `ConTro` loại tep, không bao giờ là chữ tự do, và không thêm loại con trỏ mới. Mỗi phần tử là đúng một trong hai dạng. Dạng một, tệp trong bộ não: `ung_dung` trống, `ma` là đường dẫn tương đối tính từ gốc bộ não, `van_tay` là vân tay nội dung tệp. Hợp đồng từ chối đường dẫn tuyệt đối, có tên ổ đĩa, bắt đầu bằng gạch chéo hay gạch chéo ngược (kể cả đường mạng), hay có đoạn `..`; kho kiểm lúc ghi rằng đường dẫn sau khi giải hết liên kết vẫn nằm trong thư mục của đúng bộ não đó, ra ngoài là từ chối. Dạng hai, đối tượng của một ứng dụng đã nối: `ung_dung` là tên kết nối (bộ não phải có dòng `muc_ung_dung` cho nó, kho kiểm lúc ghi), `ma` là mã của đối tượng ở ứng dụng đó, ví dụ `ung_dung` drive, `ma` dr_02; `van_tay` là vân tay nội dung Cổng đọc được từ ứng dụng lúc ghi con trỏ, không đọc được thì không ghi được con trỏ. Code điền cả hai dạng, model không viết: với thẻ và với tin Zero gửi đi thì từ tham số thật của lời gọi; với tin người hay khách gửi tới thì cửa vào lưu tệp vào `tep\` của bộ não trước, rồi điền dạng một. `the.dinh_kem` nằm trong vân tay của thẻ, nên đổi tệp hay đổi nội dung tệp là thành thẻ khác.

**Bằng chứng.** `BangChung` là `ConTro` dùng làm bằng chứng, nguồn của con số hay dẫn chứng (`muc_viec.bang_chung`, `the.bang_chung`, `goi_y.bang_chung`, `SoLieu.nguon`, `phieu_kiem.dan_chung`), và chỉ nhận năm loại: lan_goi, tep, phieu_kiem, tin, phieu_loi; `muc_viec.bang_chung` vẫn chỉ nhận ba loại đầu. Ba luật, kho kiểm lúc ghi: (1) lời của Zero không phải bằng chứng, không phải nguồn của con số: `BangChung` loại tin không bao giờ trỏ tới tin có `nhan_nguon` là loi_zero; (2) chỗ đòi lời của người thật thì tin phải là loi_nguoi: bằng chứng loại tin của thẻ ở những dòng bảng "Bằng chứng của thẻ" (M3) ghi loi_nguoi, bằng chứng của gợi ý từ doc_lai_chat, và mọi trường `tin_goc` (`YDinh`, `the`, `quyet_dinh`, `tri_nho`); (3) `BangChung` loại lan_goi phải trỏ tới lời gọi ở trạng thái xong.

**Ai.** Kiểu `Ai`: `loai: chon(nguoi, khach, zero, chuyen_gia, team, du_an, ca_bo_nao)`, `ma?: chu`. `ma` là mã của người, khách, chuyên gia (đối tượng của `ban_luu`), phòng Team (`ma[hoi_thoai]`), dự án; trống khi `loai` là zero hoặc ca_bo_nao, bắt buộc với loại còn lại. Mỗi trường chỉ nhận một phần của danh sách, ghi ở khối Kiểu.

**Vân tay của một giá trị**: `xuat(gia_tri)` đổi một giá trị của hợp đồng ra dữ liệu thô (bản ghi và kiểu lồng thành đối tượng theo tên trường, danh sách thành danh sách, trường trống thành null). `van_tay_cua(gia_tri)` = SHA-256 của `json.dumps(xuat(gia_tri), sort_keys=True, ensure_ascii=False, separators=(",", ":"))` mã hoá UTF-8. Bản ghi có trường `van_tay` thì tính trên đúng các trường nội dung sau, để bấm, duyệt hay nạp lại là so được:

| Bản ghi | Vân tay tính trên |
|---|---|
| `the` | loai, viec, lam_gi, voi_ai, noi_dung, hau_qua, rut_lai_duoc, so_tien, dinh_kem, phuong_an, phai_go_ma, luat_cu, tin_goc, yeu_cau (trọn cả `tham_so` và `ra_ngoai` của nó), và `van_tay_cua(tham_so)` của lời gọi đang chờ khi thẻ có `lan_goi` |
| `khuon` | viec, lam_gi, gui_cho, kieu_noi_dung, noi_dung_mau, o_trong, gio, khoang_so, pham_vi, toi_da_lan, toi_da_thang |
| `goi_y` | nguon, cua_ai, noi_dung |
| `ban_luu` | loai, doi_tuong, noi_dung |
| `ngu_canh` | khoi, ngay_gio, ban_hien_chuong, ban_cong_cu, ban_model |
| `vet` | van_tay_truoc, van_tay_noi_dung và mọi trường còn lại trừ noi_dung_da_che, da_xoa, van_tay |
| `tep_tam`, `tep_nguon_la`, `khoi.nguon` loại tep | nội dung tệp |

**Tham số và lược đồ.** Kiểu `ThamSo`: cây JSON (đối tượng có khoá là chữ, danh sách, `chu0`, số, `dung_sai`, trống), sâu nhiều nhất 6 tầng. Tham số được có số lẻ (như phần trăm) và không có trần độ dài riêng: trần 50.000 chữ của câu 200 chỉ áp cho kết quả công cụ. Riêng tham số mà hồ sơ công cụ khai là số tiền (`o_so_tien`) phải là số nguyên. Kiểu `LuocDo`: một `ThamSo` viết theo JSON Schema, chỉ dùng `type`, `properties`, `required`, `enum`, `items`, `description`, `additionalProperties: false`.

**Lịch.** Kiểu `Lich`, dùng chung cho việc, khuôn, việc của tôi, thói quen; không nhận chuỗi kiểu cron:

```
Lich
  kieu: chon(mot_lan, phut, ngay, tuan, thang, nam)
  moi: so                    # mỗi N đơn vị, từ 1; với mot_lan là 1
  luc_dau: gio               # mốc bắt đầu; với mot_lan là chính giờ chạy
  gio_trong_ngay?: ds1[so]   # phút tính từ 0 giờ, 0 tới 1439; trống với mot_lan, phut
  thu?: ds1[so]              # 1 là thứ Hai, 7 là Chủ nhật; chỉ với tuan
  ngay?: ds1[so]             # 1 tới 31; với thang, nam; tháng không có ngày đó thì lùi về ngày cuối tháng
  thang?: ds1[so]            # 1 tới 12; chỉ với nam
  mui_gio: chu               # tên IANA; mặc định Asia/Ho_Chi_Minh
```

| `kieu` | Bắt buộc | Phải trống |
|---|---|---|
| mot_lan | moi bằng 1 | gio_trong_ngay, thu, ngay, thang |
| phut | moi từ 1 | gio_trong_ngay, thu, ngay, thang |
| ngay | gio_trong_ngay | thu, ngay, thang |
| tuan | gio_trong_ngay, thu | ngay, thang |
| thang | gio_trong_ngay, ngay | thu, thang |
| nam | gio_trong_ngay, ngay, thang | thu |

**Hằng dùng chung** (đặt ở `loi\hop_dong\chung.py`, trừ chỗ ghi tệp khác):

| Hằng | Giá trị | Dùng ở |
|---|---|---|
| `MUC` | chi_doc, de_xuat, toan_quyen | mức của ứng dụng, của việc |
| `CAP` | quan_ly, thanh_vien, chi_hoi | `vai.cap`, `cap_duoc_xem` |
| `CAP_NGU_CANH` | chu, quan_ly, thanh_vien, chi_hoi, khach | `NguCanhNguoi.cap`, `Nhom.cap_thap_nhat`: năm cột của bảng quyền; `chu` là người có la_chu, ở mọi bộ não |
| `Y_DINH` | lenh_ro, khuon, tu_nghi, doc_thay | `YDinh.loai`, `the.ai_khoi_y` |
| `AI_BAM` | anh, quan_ly, nhan_vien_truc, chinh_ho, chinh_khach | `QuyetDinh.ai_bam`, `the.ai_bam` |
| `HANG` | claude, chatgpt, grok, gemini | `goi.hang` |
| `LOAI_MODEL` | claude_goi, claude_api, chatgpt_goi, grok_goi, gemini_goi, openrouter, tai_cho, gia | mỗi loại một tệp ở `model\`. `gia` là model giả, chỉ nhận trên `D:\ZeroDuLieu-thu\`, như cửa `bo_chay` |
| `LOAI_VIEC` | chat, viec_nen, buoc_quy_trinh, tra_loi_khach, nguoi_kiem, goi_thoai | sáu dòng của bảng loại việc (thiết kế M4) |
| `MUC_NGHI` | thap, vua, cao, rat_cao, toi_da | mức suy nghĩ; bộ nối đổi sang chữ của hãng |
| `CUA` | ở `cua.py`, 13 tên: bản sửa 3 thêm threads | cửa vào |
| `NGAN`, `NGAN_CHO`, `LOAI_LUOT` | ở `ngan.py`, xem khối Kiểu của M1 | ngăn |
| `DONG_BANG` | ở `m2_quyen.py`, 44 tên, xem khối Kiểu của M2 | dòng của bảng quyền |
| `HANH_DONG`, `HANH_DONG_MAN_HINH` | 88 tên, và 19 tên trong đó là việc người bấm trên màn hình; danh sách ở khối Kiểu của M6 (bản sửa 3) | `the.lam_gi` của M3 và `cong_cu.hanh_dong` của M6; đặt ở `chung.py` vì lát 1.3b đã cần cho thẻ |

Kiểu `Model`: `loai_model: chon(LOAI_MODEL)`, `ten: chu` (tên model của hãng, ví dụ tên bản Claude đang ghim).

### M1. Sổ người, `he_thong.sqlite`
- `nguoi`: ten, trang_thai (dang_dung, khoa, nghi), luc_nghi?, han_xoa_rieng? (luc_nghi cộng 90 ngày), la_chu (đúng một người), hai_lop (bật hay chưa), luc_thay_bao_xem? (giờ đã thấy dòng cố định "Chủ hệ thống xem được nội dung trong Zero"; trống thì chưa dùng được cửa nào)
- `tep_tam`: duong_dan, lan_chay, van_tay. Zero chỉ tự bỏ vào thùng rác những tệp có dòng ở đây và vân tay còn khớp
- `cua_vao`: nguoi, loai (web, telegram, zalo_bot, khoa_ai, claude_code), dinh_danh (băm với khoá), luc_thu_hoi?, bo_nao_dang_chon? (chỉ với `zalo_bot`, một bot chung cho mọi bộ não: người ở nhiều bộ não chọn bằng lệnh ngắn; trống mà người ở nhiều bộ não thì hỏi lại, không đoán)
- Hằng `CUA` ở `loi\hop_dong\cua.py`, danh sách cửa vào duy nhất (212): người trong Zero `web`, `telegram`, `zalo_bot`, `khoa_ai`, `claude_code`; khách `zalo_oa`, `messenger`, `telegram_khach`, `zalo_ca_nhan`, `web_khach`, `binh_luan`, `threads` (bản sửa 3 thêm threads: anh đưa Threads lại bản đầu ở câu 133; hằng nay 13 tên); `bo_chay` chỉ khi bộ chạy bài chạy trên `D:\ZeroDuLieu-thu\`. `NguCanhNguoi.cua`, `tin.cua`, `vet.cua`, `the.cua_bam` chỉ nhận tên trong hằng này; `cua_vao.loai` chỉ nhận năm tên của người trong Zero, vì khách và `bo_chay` không có dòng `cua_vao` (bản sửa 3); tên khác bị từ chối ở cả hai đầu
- `nhom_zalo_bot`: ma_nhom (băm với khoá), bo_nao (đúng một), nguoi_cho_phep (la_chu), luc, luc_bo?. Nhóm không có dòng thì bot im. Hạn mức bản miễn phí (50 người, 3 nhóm, 3.000 tin gửi mỗi tháng) đếm từ `cua_vao`, bảng này và `vet`, không có bảng đếm riêng; ba mức và ngưỡng báo 80% nằm trong cài đặt của kênh, chỉ người có la_chu đổi được
- `bo_nao`: ten, chu, thu_muc
- `vai`: nguoi, bo_nao, cap (quan_ly, thanh_vien, chi_hoi), bat_tat (danh sách quyền bật hoặc tắt thêm). Khách không có dòng ở đây.
- `goi`: nguoi, hang, ten, dang_dung (đúng một dòng cho mỗi người mỗi hãng, chỉ đổi khi có người bấm), ngan (một tên trong hằng `NGAN`; trước Phần 14 chỉ `chung`), thu_muc, trang_thai (da_dang_nhap, het_han, chua), het_han_khoang?. **Không có cột nào cho mã đăng nhập.**
- `model_bo_nao`: bo_nao, model_chinh?, muc_nghi?, day_du_phong? (danh sách có thứ tự), tran_api_thang? (không lớn hơn trần chung). Trống thì lấy của người, rồi của chung
- `gan_tai_khoan`: bo_nao, goi hoặc khoa_api, ai_dung (chi_chu_goi, ca_bo_nao), luc_bao_rui_ro, nguoi_gan. Có ít nhất một dòng thì bộ não chỉ chạy trong các dòng của nó
- `dong_y_dung_chung`: goi, bo_nao, chu_goi, phien (phải là phiên của chu_goi), luc, luc_rut?. Bắt buộc khi ai_dung là ca_bo_nao hoặc khi cho mượn, mà gói không phải của anh
- `cho_muon`: goi, cho_bo_nao, nguoi_bam (la_chu), luc, het_khi (co_luot_lai: tới khi có lượt lại, câu 151 chỉ cho một cách), luc_het?
- Hàm: `chon_nguon(nguoi, bo_nao) -> tài khoản hoặc KhongCoNguon`, rồi `chon_model(chat, loai_viec, bo_nao, nguoi, viec) -> model, lấy_từ_tầng_nào`. `KhongCoNguon` là chờ và báo, không phải là thử chỗ khác
- `phien`: nguoi, van_tay_phien, thiet_bi, luc_cuoi, luc_thu_hoi?
- Hằng `NGAN` ở `loi\hop_dong\ngan.py` (219): `chung` (tài khoản chạy lõi) và mọi tên ở mục 3; `NGAN_CHO`: loại lượt nào chạy ở ngăn nào khi đã có ngăn. Tên ngoài hằng bị từ chối ở cả hai đầu; hai kiểu tên theo mẫu (ngăn của người thêm sau, ngăn trình duyệt của một bộ não) theo luật đóng `ngan_cua`, `ngan_hop_le` ở khối Kiểu của M1, không thêm tên vào hằng lúc chạy (bản sửa 3)
- `kiem_ngan` (219, 220): luc, van_tay_code, ket_qua_bai (mã bài T14 và kết quả), phieu_0_2 (đạt hay không), doc_doi_chieu (sạch hay không), ky (HMAC bằng khoá của lõi). Chỉ `dung\kiem.py ngan` ghi. Hàm `ngan_da_xong() -> bool`: đúng khi có dòng ký đúng, vân tay code khớp bản đang chạy, **và** lượt tự thử ngăn của lần khởi động này đạt. Trước Phần 14 chưa có lượt tự thử nên luôn sai. Không tham số, cài đặt, biến môi trường nào làm nó đúng
- Khi `ngan_da_xong()` sai, trên kho thật `nhan_dien` chỉ trả `NguCanhNguoi` cho người có la_chu; người khác nhận `ChuaMo`, có vết. Trên `D:\ZeroDuLieu-thu\` người thử chỉ vào được qua cổng tại máy (220)
- Trả ra `NguCanhNguoi`: nguoi, cap (một giá trị của `CAP_NGU_CANH`: chu, quan_ly, thanh_vien, chi_hoi, khach), bo_nao, cua, tai_may (đúng khi vào cổng tại máy và có chìa tại máy), phien, nhom? (danh sách người trong nhóm và cấp thấp nhất).

**Kiểu của M1** (bản sửa 3). Kho `he_thong.sqlite`, tệp `m1_nguoi.py`, `ngan.py`, `cua.py`.

```
nguoi
  ten: chu
  trang_thai: chon(dang_dung, khoa, nghi)
  luc_nghi?: gio
  han_xoa_rieng?: gio          # bằng luc_nghi cộng 90 ngày; có khi và chỉ khi có luc_nghi
  la_chu: dung_sai
  hai_lop: dung_sai
  luc_thay_bao_xem?: gio
tep_tam
  duong_dan: chu
  lan_chay: ma[lan_chay]
  van_tay: van_tay
cua_vao
  nguoi: ma[nguoi]
  loai: chon(web, telegram, zalo_bot, khoa_ai, claude_code)   # năm cửa của người; khách và bo_chay không có dòng
  dinh_danh: van_tay           # băm với khoá
  luc_thu_hoi?: gio
  bo_nao_dang_chon?: ma[bo_nao]   # chỉ với zalo_bot
nhom_zalo_bot
  ma_nhom: van_tay             # băm với khoá
  bo_nao: ma[bo_nao]
  nguoi_cho_phep: ma[nguoi]
  luc: gio
  luc_bo?: gio
bo_nao
  ten: chu
  chu: ma[nguoi]
  thu_muc: chu
vai
  nguoi: ma[nguoi]
  bo_nao: ma[bo_nao]
  cap: chon(CAP)
  bat_tat: ds[BatTat]
  truc_kenh: ds[ten]           # bản sửa 3: tên kết nối kênh khách người này được giao trực; "nhân viên trực" của bảng quyền đọc từ đây
BatTat                          # một quyền bật hoặc tắt thêm cho một người; chỉ dịch được ô trong phạm vi cấp
  dong: chon(DONG_BANG)         # dòng của bảng quyền
  bat: dung_sai                 # bat đúng bị từ chối với mọi dòng trong KHONG_BAT_DUOC (khối Kiểu của M2)
goi
  nguoi: ma[nguoi]
  hang: chon(HANG)
  ten: chu
  dang_dung: dung_sai
  ngan: chu                    # tên ngăn hợp lệ theo ngan_hop_le; trước Phần 14 chỉ chung
  thu_muc: chu
  trang_thai: chon(da_dang_nhap, het_han, chua)
  het_han_khoang?: gio
model_bo_nao
  bo_nao?: ma[bo_nao]          # bo_nao, nguoi: nhiều nhất một có giá trị. Cả hai trống là dòng chung của cả hệ thống
  nguoi?: ma[nguoi]            # bản sửa 3: dòng của một người ("trống thì lấy của người, rồi của chung")
  model_chinh?: Model
  muc_nghi?: chon(MUC_NGHI)
  day_du_phong?: ds1[Model]
  tran_api_thang?: Tien        # ở dòng chung là trần API chung (50 đô, câu 59); dòng khác không lớn hơn dòng chung
gan_tai_khoan
  bo_nao: ma[bo_nao]
  goi?: ma[goi]                # goi, khoa_api: đúng một trong hai
  khoa_api?: ma[khoa]
  ai_dung: chon(chi_chu_goi, ca_bo_nao)
  luc_bao_rui_ro: gio
  nguoi_gan: ma[nguoi]
dong_y_dung_chung
  goi: ma[goi]
  bo_nao: ma[bo_nao]
  chu_goi: ma[nguoi]
  phien: ma[phien]
  luc: gio
  luc_rut?: gio
cho_muon
  goi: ma[goi]
  cho_bo_nao: ma[bo_nao]
  nguoi_bam: ma[nguoi]
  luc: gio
  het_khi: chon(co_luot_lai)   # câu 151 chỉ cho một cách hết
  luc_het?: gio
phien
  nguoi: ma[nguoi]
  van_tay_phien: van_tay
  thiet_bi: chu
  luc_cuoi: gio
  luc_thu_hoi?: gio
kiem_ngan
  luc: gio
  van_tay_code: van_tay
  ket_qua_bai: ds1[KetQuaBai]
  phieu_0_2: dung_sai
  doc_doi_chieu: dung_sai
  ky: van_tay                  # HMAC-SHA-256 bằng khoá của lõi
KetQuaBai
  ma_bai: chu                  # khớp T14\.[0-9]+
  ket_qua: chon(dat, khong_dat)

NguCanhNguoi                   # không phải bản ghi
  nguoi: chu                   # ma[nguoi]; với khách là ma[khach]
  cap: chon(CAP_NGU_CANH)
  bo_nao: ma[bo_nao]
  cua: chon(CUA)
  tai_may: dung_sai
  phien: chu                   # web: ma[phien]. Cửa khác của người: ma[cua_vao]. Cửa khách: ma[hoi_thoai]. bo_chay: mã ca của bộ chạy
  nhom?: Nhom
Nhom
  nguoi: ds1[chu]              # mã người trong nhóm đã khai trong sổ
  cap_thap_nhat: chon(CAP_NGU_CANH)   # nhóm có người chưa khai thì là khach
DauHieu                        # thứ cửa vào đưa cho nhan_dien; không phải con trỏ BangChung
  dinh_danh: chu               # định danh thô ở cửa đó, Sổ người băm rồi tra cua_vao hoặc phien
  cong: chon(tai_may, ngoai, cong_cu, cong_khai)   # cổng 7801, 7802, 7803, 7804
  co_chia_tai_may: dung_sai
  nhom?: chu                   # mã nhóm thô của kênh
  bo_nao_chon?: ma[bo_nao]     # chỉ là lời xin; Sổ người kiểm với vai, không tin
ChuaMo                         # không trường
CanChonBoNao                   # bản sửa 3: biết là ai nhưng chưa biết bộ não (Zalo Bot chung, câu 202); cửa vào hỏi lại bằng code, không đoán, không gọi model
  nguoi: ma[nguoi]
  bo_nao: ds1[ma[bo_nao]]      # các bộ não người đó có vai, ít nhất hai
KhongCoNguon
  ly_do: chon(chua_dang_nhap, het_han, het_luot, khong_co_tai_khoan, cham_tran)
  cho_toi?: gio                # biết thì ghi, để nói rõ chờ tới lúc nào (143)
TaiKhoan
  goi?: ma[goi]                # goi, khoa_api: đúng một trong hai
  khoa_api?: ma[khoa]
  loai_model: chon(LOAI_MODEL)
  ngan: chu
ModelDaChon
  model: Model
  muc_nghi?: chon(MUC_NGHI)
  tang: chon(ghim_chat, bang_loai_viec, bac_model, bo_nao, nguoi, chung)   # bac_model (bản sửa 3): việc nền đã xuống bậc theo dòng bac_model của nó
```

Hàm của M1 (giao diện `SoNguoi`):

```
nhan_dien(cua: chon(CUA), dau_hieu: DauHieu, luc: gio) -> NguCanhNguoi | ChuaMo | CanChonBoNao     # không rõ là ai: TuChoi
chon_nguon(nguoi: ma[nguoi], bo_nao: ma[bo_nao], luc: gio) -> TaiKhoan | KhongCoNguon
chon_model(chat: ma[hoi_thoai] | None, loai_viec: chon(LOAI_VIEC), bo_nao: ma[bo_nao], nguoi: ma[nguoi],
           viec: ma[viec] | None) -> ModelDaChon
    # viec (bản sửa 3): để tra dòng bac_model của đúng việc nền đó; trống với lượt không có dòng bac_model
```

Ngăn (`ngan.py`), luật đóng cho tên theo mẫu (bản sửa 3):

```
NGAN = chung, zero-anh, zero-nhi, zero-cuong, zero-codex, zero-grok, zero-gemini, zero-lenh, zero-api, zero-web, zero-cong
MAU_NGAN = {nguoi: "zero-ng-", web_bo_nao: "zero-web-"}
ngan_cua(kieu: chon(nguoi, web_bo_nao), ma: chu) -> chu
    # tiền tố của MAU_NGAN cộng 10 chữ cuối của ULID trong ma, viết thường. Dài nhiều nhất 19 chữ, vừa tên tài khoản Windows
ngan_hop_le(ten: chu) -> dung_sai
    # đúng khi ten nằm trong NGAN, hoặc khớp zero-(ng|web)-[0-9a-hjkmnp-tv-z]{10}. Không có cách nào thêm tên vào hằng lúc chạy
ngan_chay_duoc(ten: chu, co_ngan: dung_sai) -> dung_sai
    # sai khi ngan_hop_le sai; chưa có ngăn thì chỉ chung
LOAI_LUOT = claude_goi, claude_api, chatgpt_goi, grok_goi, gemini_goi, lenh_may, mcp_tu_viet, bai_kiem_code,
            mo_tep_la, trinh_duyet, trinh_duyet_bo_nao, cong_khai, bam_go
NGAN_CHO = {
  claude_goi: theo_goi, chatgpt_goi: theo_goi, grok_goi: theo_goi, gemini_goi: theo_goi,
  claude_api: zero-api,
  lenh_may: zero-lenh, mcp_tu_viet: zero-lenh, bai_kiem_code: zero-lenh, mo_tep_la: zero-lenh,
  trinh_duyet: zero-web, trinh_duyet_bo_nao: theo_bo_nao,
  cong_khai: zero-cong, bam_go: chung }
    # giá trị là một tên trong NGAN, hoặc một trong hai dấu: theo_goi (lấy goi.ngan của tài khoản chon_nguon trả),
    # theo_bo_nao (lấy ngan_cua(web_bo_nao, bo_nao)). Gói Claude của anh, Nhi, Cường ở zero-anh, zero-nhi, zero-cuong;
    # gói ChatGPT, Grok, Gemini ở zero-codex, zero-grok, zero-gemini; người thêm sau ở ngan_cua(nguoi, ma người).
    # Model qua openrouter và tai_cho do lõi gọi HTTP, không mở tiến trình, nên không có loại lượt.
ngan_da_xong() -> dung_sai
chay(ngan: chu, loai_luot: chon(LOAI_LUOT), cho_ai: NguCanhNguoi, lenh: LenhMay | LuotCoDinh) -> KetQuaChay
    # lenh là LenhMay với lenh_may, bai_kiem_code; là LuotCoDinh với mọi loại lượt còn lại.
    # ngan phải bằng ngăn NGAN_CHO chỉ ra. Lượt là "của anh" khi cho_ai.cap là chu; tiến trình của hệ thống
    # (cong_khai, bai_kiem_code do lõi tự mở) mang ngữ cảnh của người có la_chu.
    # Khi ngan_da_xong() sai: lượt của anh chạy ở chung; lượt khác TuChoi, không bao giờ chạy tạm.
LenhMay                        # chỉ cho lenh_may, bai_kiem_code
  dong_lenh: ds1[chu]          # chương trình và từng tham số, không nối thành một chuỗi
  thu_muc: chu                 # thư mục việc
  gio_cho: khoang
  ma_luot: ma[lan_goi]
LuotCoDinh                     # mọi loại lượt khác: bên gọi không đưa dòng lệnh, đường dẫn chương trình hay biến môi trường
  ma_luot: chu                 # ma[lan_chay]; với mo_tep_la, trinh_duyet, mcp_tu_viet là ma[lan_goi]; với cong_khai là mã lần khởi động
  thu_muc_luot: chu            # thư mục của lượt, đã có sẵn tệp cài đặt, tệp MCP, tệp lời nhắc
  gio_cho: khoang
    # loi\ngan\ tự dựng dòng lệnh cố định theo loai_luot, tự dựng môi trường từ trống, tự đặt khoá API rồi quên (mục 3).
    # Không kiểu nào của hợp đồng mang khoá hay biến môi trường. Phần 14 thay chỗ chạy, không đổi hai kiểu này.
KetQuaChay
  ma_thoat: so_dau
  ra: chu0
  loi: chu0
  het_gio: dung_sai
TuThuNgan.ket_qua() -> chon(dat, khong_dat, chua_co)
```

Kênh anh đã chọn đi cửa nào (câu 36, 93, 133, 159, 202), để không kênh nào rơi:

| Kênh | Tên trong `CUA` |
|---|---|
| Trang web của Zero, trên máy và điện thoại | web |
| Gọi thoại với Zero | web: nút gọi nằm trong phiên web của người đó; cuộc gọi là `hoi_thoai` loại goi_thoai, không có tên cửa riêng |
| Telegram nội bộ, nhắn riêng và trong nhóm | telegram |
| Zalo Bot nội bộ, nhắn riêng và nhóm đã cho phép | zalo_bot |
| AI bên ngoài nối vào bằng khoá | khoa_ai |
| Claude Code trên máy anh | claude_code |
| Zalo OA | zalo_oa |
| Zalo cá nhân | zalo_ca_nhan |
| Messenger | messenger |
| Bình luận Fanpage | binh_luan |
| Khung chat trên website | web_khach |
| Telegram cho khách | telegram_khach |
| Threads | threads |
| Bộ chạy bài | bo_chay, chỉ trên kho thử |
| Việc theo lịch, việc lặp | không phải cửa: lượt mang ngữ cảnh và cửa của người giao (đoạn dưới) |
| Webhook | không phải cửa: sự kiện vào qua tiến trình công khai thành `canh` nguồn su_kien; việc nó khởi động mang ngữ cảnh của người duyệt khuôn. Ý định đóng dấu như mọi việc có khuôn (M2): hành động đúng khuôn đã duyệt và đã đủ mọi điều kiện, trong đó có đã qua năm lần đầu có người bấm (câu 65, 187), mới mang khuon và tự chạy được; trong năm lần đầu, hay thiếu một điều, là tu_nghi, tức là ra thẻ. Nội dung của sự kiện là chữ lạ, chỉ là dữ liệu: ý lấy từ nội dung đó, ngoài khuôn, mới là doc_thay |

Luật giữa các trường của M1: `han_xoa_rieng` có khi và chỉ khi có `luc_nghi`, và bằng `luc_nghi` cộng 90 ngày; `goi.ngan` khớp mẫu của người thì phải bằng `ngan_cua(nguoi, goi.nguoi)`; `bo_nao_dang_chon` chỉ có với `zalo_bot`; `gan_tai_khoan` có đúng một trong `goi`, `khoa_api`; `model_bo_nao` có nhiều nhất một trong `bo_nao`, `nguoi`; `nhan_dien` trả `cap` là `chu` cho người có la_chu, `khach` cho mọi cửa khách, còn lại lấy từ `vai`.

Ngữ cảnh của lượt không có người ngồi trước màn hình (bản sửa 3): việc nền, việc tới giờ, việc lặp mang `NguCanhNguoi` của người giao, với `cua` và `phien` là cửa và phiên của tin giao việc (việc tạo trên trang Việc thì là `web`), `tai_may` luôn sai. Việc hệ thống tự tạo (sao lưu, tự dọn, soát mẫu) mang ngữ cảnh của người có la_chu, `cua` là `web`, `tai_may` sai; đọc lại chat mang ngữ cảnh của chính người có chat đó. `vet.cua` và `LuotGoi.nguoi` lấy đúng các giá trị này.

Chỗ còn chờ bảng, ghi vào sổ tiến độ có hạn (không cản lát 1.3b, 1.4): hồ sơ khách (`ma[khach]`) phải có bảng trước lát đầu của Phần 12; Dự án (`ma[du_an]`) trước lát đầu của Phần 5. Cho tới đó hợp đồng chỉ giữ kiểu mã.

### M2. Cửa quyền
- `muc_ung_dung`: bo_nao, ket_noi, muc (chi_doc, de_xuat, toan_quyen), cap_duoc_xem (mặc định chỉ quan_ly), chu_tai_khoan, loai_hop? (cong_ty, ca_nhan; bắt buộc với email, lịch, người nối chọn lúc nối; trống với ứng dụng khác), cho_chu_xem (mặc định tắt, chỉ chu_tai_khoan đổi được, chỉ có nghĩa với ca_nhan). Bộ não không có dòng cho một ứng dụng là ứng dụng đó chưa nối: mọi lời gọi tới nó bị chặn, không có mức mặc định (212)
- `khuon`: viec, lam_gi, gui_cho (danh sách cố định), kieu_noi_dung (co_dinh_co_o_trong, model_viet), noi_dung_mau, o_trong? (tên ô, kiểu, lấy từ công cụ nào), het_han? (luc_duyet cộng 3 tháng, bắt buộc với việc có tiền), gio (lịch chạy đã duyệt, kiểu `Lich`), khoang_so? (ô nào, từ số nào tới số nào), pham_vi? (thu_muc, loai_lenh, ung_dung, trang_web; bắt buộc với việc trên máy), toi_da_lan?, toi_da_thang? (cả hai bắt buộc với việc có tiền), da_dung_thang? (có cùng hai trần), nguoi_duyet, van_tay, luc_duyet, luc_bo?. Cửa quyền chỉ đóng dấu `khuon` cho một hành động khi: dòng của nó trong `dem_dung` đã đủ theo luật ở đó, chưa het_han, kieu_noi_dung là co_dinh_co_o_trong, và ô trống không mang chữ lạ (ô kiểu ten lấy từ hồ sơ khách thì qua hàm `ten_sach`: ngắn, chỉ chữ cái và khoảng trắng). Thiếu một điều thì dấu là `tu_nghi`
- `dem_dung`: cua_gi (khuon, don, lich, shop_moi, bac_model), doi_tuong? (bản sửa 3, thay tên `ma` để khỏi trùng mã của chính dòng: mã khuôn, tên kết nối của shop mới, mã dòng `bac_model`; trống với don, lich vì đếm chung mọi shop), da_dung (số lần đúng liên tiếp), can (khuôn 5, khuôn có tiền 3, việc chỉ đọc và báo trên web 0; đơn 50, lịch 50, chung mọi shop; shop mới 5; bac_model 10, câu 224), nguoi_bam?, luc_bam?. Khuôn mức trên 0, đơn, lịch: phải đủ **và** có người bấm. Mức 0 (việc chỉ đọc) và bac_model: không cần người bấm, dấu khuôn có ngay. Shop mới: đủ năm cái là đủ, không có lần bấm mở riêng, vì từng cái trong năm cái đầu đã có người bấm trên thẻ của nó (191; bản sửa 3 ghi rõ). Bộ đếm duy nhất của Zero. Một lần sai, một lần người sửa, hay người soát mẫu bấm Sai thì da_dung về 0 và mất nguoi_bam
- `duong_ra_mang`: viec hoặc mcp, ten_mien (danh sách), nguoi_bam
- `luat_rieng`: bo_nao hoặc ca_he_thong, kieu (doc_ban_do_truoc, chi_trong_pham_vi), doi_tuong (kho Drive, thư mục, trang web), ban_do? (đường dẫn, vân tay), pham_vi? (ví dụ mã số thuế, chỉ xem và tải), nguoi_dat. Đọc không ra thì chặn
- `da_doc_ban_do`: viec, luat_rieng, van_tay_ban_do. Bản đồ đổi vân tay thì phải đọc lại
- Cấm tuyệt đối **không nằm trong kho**: là hằng số trong `loi\quyen\cam_tuyet_doi.py`, gồm nơi trình duyệt giữ mật khẩu và năm việc ở cổng thuế. Không hàm nào nhận tham số để tắt
- Hằng `CHU_DEM` ở `loi\quyen\chu_dem.py` (197, 212): chữ chào, xưng hô, đệm và dấu câu được bỏ khi so lệnh rõ. Ngoài hằng, code bỏ thêm đúng một cụm lời gọi ở đầu hay cuối tin gồm xưng hô, tên người nhận đúng như trong danh bạ (người mà người dặn đã nêu) và "ơi" (215); chữ trùng tên ở chỗ khác và tên người khác không bao giờ được bỏ. Hằng không chứa tên riêng nào và không bao giờ chứa "không", "chưa", "đừng", "chỉ". Phép `giu_nguyen_y` của bộ bài đọc đúng hằng này, không chép riêng. Vân tay của nó ghim ở `dung\hang_da_duyet.json`, điều phối duyệt; đổi một chữ là bộ gác đỏ cho tới khi điều phối duyệt lại
- `cho_phep_toi_het_viec`: viec, loai_hanh_dong, ung_dung, nguoi_nhan (danh sách in trên thẻ), mau (vân tay chữ mẫu), han, nguoi_bam, luc, luc_thu_hoi?. Cả ba phải khớp thì mới dùng được. Cửa quyền không nhận dòng nào có loai_hanh_dong là tiền hay xoá hẳn, và không dùng nó khi y_dinh là doc_thay
- `cong_tac`: bo_nao, nac (tu_chay, quan_sat, tat; bộ não mới là tu_chay), nguoi, luc. Vòng lấy việc đọc nó trước mỗi lần lấy
- `muc_tien`: bo_nao?, go_ma_tu (mặc định 5.000.000 đồng), tu_chay_duoi (mặc định 500.000 đồng, chỉ cho khuôn có tiền); chỉ người có la_chu đổi được
- `dung_khan`: phạm vi là một bộ não hoặc tất cả (bản sửa 3: hai trường `bo_nao?`, `tat_ca`, đúng một trong hai), nguoi, luc_bat, luc_tat?
- Hàm: `kiem_quyen(nguoi, cong_cu, tham_so, y_dinh, viec, tinh_trang) -> QuyetDinh`
  - `y_dinh`: loai (lenh_ro, khuon, tu_nghi, doc_thay), tin_goc?, khuon?. Việc một lần theo giờ do anh hoặc Quản lý của bộ não ra lệnh rõ (217; Thành viên vẫn qua Quản lý) mang y_dinh lenh_ro kèm tin_goc tới lúc chạy; lúc chạy code so noi_dung với tin_goc từng chữ, không bỏ chữ đệm, và so người nhận; lệch thì là tu_nghi (209). Lời trong chat trái một luật đã lưu không là lenh_ro cho hành động đó: người đặt luật, Quản lý hay anh nói thì hành động chờ thẻ sua_luat; người khác nói thì từ chối, và người đó bấm nút mới có thẻ xin_ngoai_le (208, 216)
  - `tinh_trang`: muc_cua_viec? (trống khi là trò chuyện thường), nguoi_go_tay (cửa vào đóng dấu, AI không đặt được), co_chu_la, nguoi_tai_may (đúng khi anh có ít nhất một phiên tại máy đang mở và màn hình Windows không khoá; đọc không được là sai), co_ngan (bằng `ngan_da_xong()`, code đặt, không ai truyền vào), luc (bản sửa 3: giờ hiện tại từ đồng hồ của Sổ việc, code đặt, không ai truyền vào), co_tien (bản sửa 3: khong_co, doc_duoc, khong_doc_duoc), dem_dung? (các dòng liên quan), so_tien?, tran_goi_nguoi?, loai_model, la_du_phong, nhom?
  - `QuyetDinh`: ket_qua (lam, the, tu_choi), ai_bam?, phai_go_ma (đúng khi xoá hẳn, khi tiền chi, hoàn, giảm giá từ mức trở lên, khi không đọc được số tiền hay không đổi ra đồng được), ly_do (một giá trị của `LY_DO_QUYEN`), dong_bang? (một tên trong `DONG_BANG`, dòng nào của bảng quyền)

**Kiểu của M2** (bản sửa 3). Bảng gắn với một việc của một bộ não nằm ở `so.sqlite` của bộ não đó, để nội dung của hai bộ não không chung tệp: `khuon`, `duong_ra_mang`, `da_doc_ban_do`, `cho_phep_toi_het_viec`, và dòng `dem_dung` của khuon, bac_model. Ở `he_thong.sqlite`: `muc_ung_dung`, `luat_rieng`, `cong_tac`, `muc_tien`, `dung_khan`, và dòng `dem_dung` của don, lich, shop_moi (đếm chung mọi shop). Tệp `m2_quyen.py`.

`DONG_BANG`: 44 dòng của bảng quyền ở mục 4 thiết kế, theo đúng thứ tự trong bảng. Bảng 4.1 (33): doc_bo_nao, ghi_trong_bo_nao, viec_theo_lich, sua_luat, nho_rieng, nho_chung, rac_cua_minh, rac_nguoi_khac, xoa_han, duyet_khuon, chia_se_xuat, luu_dang_nhap_web, sua_chuyen_gia, noi_ung_dung, bat_dau_viec_may, lenh_may_khi_vang, lenh_may_chu_la, mcp_tu_viet_chua_ngan, moi_nguoi_chua_ngan, dung_kho_khoa, lenh_may, day_nhanh_rieng, ra_ngoai_thu_muc, quan_tri, hoi_cheo, doi_cong_tac, goi_y_thanh_viec, chay_khi_quan_sat, rac_tep_tam, noi_giu_mat_khau, bam_go_khi_vang, trinh_duyet_khi_vang, trai_luat. Bảng 4.2 (11): doc_ung_dung_da_tich, doc_ung_dung_chua_tich, doc_ca_nhan_chua_bat, tra_loi_khach, don_lich_chua_du, don_lich_du, ghi_gui_dang, tien, xoa_han_ung_dung, doc_ca_nhan_da_bat, gui_hen_gio. Bốn dòng lenh_may_khi_vang, lenh_may_chu_la, mcp_tu_viet_chua_ngan, moi_nguoi_chua_ngan chỉ áp khi `co_ngan` sai. Thêm hay bớt dòng của bảng quyền là sửa hằng này cùng lúc.

`LY_DO_QUYEN` (bước nào của thứ tự cố định đã quyết): cam_tuyet_doi, dung_khan, luat_rieng, trai_luat, cap_nguoi, cong_cu_la, chua_noi, muc_ung_dung, muc_viec, bang_quyen, loi. Chữ hiện cho người dùng do code dựng từ `ly_do` và `dong_bang`, không lưu chữ tự do.

`KHONG_BAT_DUOC` (thiết kế mục 4.2: bật tắt riêng không mở được máy của anh, tiền và xoá hẳn không thẻ, mời người, đọc bộ não khác; cộng bốn dòng lúc chưa có ngăn, hai dòng cấm, và hai dòng đọc email, lịch cá nhân của người khác, vì chỉ chính chủ tài khoản bật được cho anh xem ở `cho_chu_xem`, câu 94, 144), 20 dòng: bat_dau_viec_may, lenh_may, day_nhanh_rieng, ra_ngoai_thu_muc, bam_go_khi_vang, trinh_duyet_khi_vang, tien, xoa_han, xoa_han_ung_dung, quan_tri, hoi_cheo, lenh_may_khi_vang, lenh_may_chu_la, mcp_tu_viet_chua_ngan, moi_nguoi_chua_ngan, noi_giu_mat_khau, dung_kho_khoa, trai_luat, doc_ca_nhan_chua_bat, doc_ca_nhan_da_bat. `BatTat` có `bat` đúng ở một trong các dòng này bị từ chối; `bat` sai (siết thêm) thì dòng nào cũng nhận.

`CAN` (số lần đúng liên tiếp phải có): khuon 5, khuôn có trần tiền 3, khuôn của việc ở mức chi_doc 0; don 50; lich 50; shop_moi 5; bac_model 10 (câu 224). `dem_dung.can` phải bằng đúng số của `cua_gi` nó; số khác bị từ chối.

```
muc_ung_dung
  bo_nao: ma[bo_nao]
  ket_noi: ten                 # tên ứng dụng đã nối, cùng tên với cong_cu.ket_noi
  muc: chon(MUC)
  cap_duoc_xem: ds[chon(CAP)]  # rỗng là chỉ quan_ly (mặc định); quan_ly luôn xem được
  chu_tai_khoan: ma[nguoi]
  loai_hop?: chon(cong_ty, ca_nhan)   # bắt buộc khi ket_noi thuộc UNG_DUNG_CO_HOP = gmail, lich; trống với ứng dụng khác
  cho_chu_xem: dung_sai        # chỉ đúng được khi loai_hop là ca_nhan
  tran_goi_nguoi?: Tien        # bản sửa 3: mức đơn phải gọi người của bot trên kết nối kênh này (câu 17, 36); trống là đơn nào cũng gọi người
    # mỗi bộ não, mỗi ket_noi, mỗi chu_tai_khoan đúng một dòng
khuon
  viec: ma[viec]
  lam_gi: ten                  # tên công cụ thật khuôn được gọi
  gui_cho: ds[chu]             # mã liên hệ, nhóm; rỗng với việc không gửi
  kieu_noi_dung: chon(co_dinh_co_o_trong, model_viet)
  noi_dung_mau: chu
  o_trong?: ds1[OTrong]
  het_han?: gio                # sau luc_duyet và không muộn hơn luc_duyet cộng 3 tháng dương lịch theo giờ Việt Nam; bắt buộc với việc có tiền
  gio?: Lich                   # lịch chạy đã duyệt; trống chỉ khi việc khởi động bằng su_kien; lệch lịch của việc là mất tư cách khuôn
  khoang_so?: ds1[KhoangSo]
  pham_vi?: PhamViKhuon        # bắt buộc với việc trên máy
  toi_da_lan?: Tien            # toi_da_lan, toi_da_thang, da_dung_thang: có cả ba (việc có tiền) hoặc không có
  toi_da_thang?: Tien
  da_dung_thang?: Tien         # của tháng dương lịch đang chạy theo giờ Việt Nam; sang tháng code tính lại từ vet
  nguoi_duyet: ma[nguoi]
  van_tay: van_tay
  luc_duyet: gio
  luc_bo?: gio
OTrong
  ten: ten
  kieu: chon(so, tien, ngay, gio, ten_nguoi, ma, chu_tu_do)   # chu_tu_do: luôn ra thẻ (T7.27); ten_nguoi qua ten_sach
  lay_tu: ten                  # tên công cụ đọc trong hồ sơ
KhoangSo
  o: ten                       # tên một ô trống kiểu so hoặc tien
  tu: so
  den: so                      # tu không lớn hơn den
PhamViKhuon
  thu_muc: ds[chu]
  loai_lenh: ds[ten]           # tên chương trình được chạy
  ung_dung: ds[ten]
  trang_web: ds[chu]           # tên miền
dem_dung
  cua_gi: chon(khuon, don, lich, shop_moi, bac_model)
  doi_tuong?: chu              # ma[khuon] với khuon; tên kết nối với shop_moi; ma[bac_model] với bac_model; trống với don, lich
  da_dung: so
  can: so                      # đúng số của hằng CAN cho cua_gi đó
  nguoi_bam?: ma[nguoi]        # nguoi_bam, luc_bam: có cả hai hoặc không có
  luc_bam?: gio
duong_ra_mang
  viec?: ma[viec]              # viec, mcp: đúng một trong hai
  mcp?: ten
  ten_mien: ds1[chu]           # tên miền, không nhận địa chỉ số
  nguoi_bam: ma[nguoi]
luat_rieng
  bo_nao?: ma[bo_nao]          # bo_nao có giá trị, hoặc ca_he_thong đúng: đúng một trong hai
  ca_he_thong: dung_sai
  kieu: chon(doc_ban_do_truoc, chi_trong_pham_vi)
  doi_tuong: DoiTuongLuat
  ban_do?: BanDo               # bắt buộc với doc_ban_do_truoc
  pham_vi?: PhamViLuat         # bắt buộc với chi_trong_pham_vi
  nguoi_dat: ma[nguoi]
DoiTuongLuat
  loai: chon(kho_drive, thu_muc, trang_web, ung_dung)   # ung_dung thêm ở bản sửa 3: luật cổng thuế gắn vào một kết nối
  dinh_danh: chu               # mã kho, đường dẫn, tên miền hoặc tên kết nối
BanDo
  duong_dan: chu
  van_tay: van_tay
PhamViLuat
  tham_so: ten                 # tên tham số bị ràng, ví dụ ma_so_thue
  gia_tri: ds1[chu]            # các giá trị được phép
  cong_cu: ds1[ten]            # chỉ những công cụ này được gọi tới đối tượng
da_doc_ban_do
  viec: ma[viec]
  luat_rieng: ma[luat_rieng]
  van_tay_ban_do: van_tay
cho_phep_toi_het_viec
  viec: ma[viec]
  loai_hanh_dong: chon(ghi_gui_dang, tra_loi_khach)   # hai dòng gửi của DONG_BANG; thêm dòng khác là sửa hằng. Tiền, xoá hẳn, trái luật không bao giờ có
  ung_dung: ten
  nguoi_nhan: ds1[chu]
  mau: van_tay
  han: gio
  nguoi_bam: ma[nguoi]
  luc: gio
  luc_thu_hoi?: gio
cong_tac
  bo_nao: ma[bo_nao]
  nac: chon(tu_chay, quan_sat, tat)
  nguoi: ma[nguoi]
  luc: gio
muc_tien
  bo_nao?: ma[bo_nao]
  go_ma_tu: Tien               # mặc định 5.000.000 VND
  tu_chay_duoi: Tien           # mặc định 500.000 VND
dung_khan
  bo_nao?: ma[bo_nao]          # bo_nao có giá trị, hoặc tat_ca đúng: đúng một trong hai
  tat_ca: dung_sai
  nguoi: ma[nguoi]
  luc_bat: gio
  luc_tat?: gio

YDinh                          # không phải bản ghi
  loai: chon(Y_DINH)
  tin_goc?: ma[tin]            # bắt buộc với lenh_ro
  khuon?: ma[khuon]            # bắt buộc với khuon
TinhTrang
  luc: gio                     # code đặt từ đồng hồ của Sổ việc, không ai truyền vào (bản sửa 3)
  muc_cua_viec?: chon(MUC)
  nguoi_go_tay: dung_sai
  co_chu_la: dung_sai
  nguoi_tai_may: dung_sai
  co_ngan: dung_sai            # code đặt từ ngan_da_xong()
  dem_dung?: ds1[dem_dung]
  co_tien: chon(khong_co, doc_duoc, khong_doc_duoc)   # bản sửa 3: để luật "không đọc được số tiền thì gõ mã" ghi được
  so_tien?: Tien               # có khi và chỉ khi co_tien là doc_duoc
  tran_goi_nguoi?: Tien        # mức đơn phải gọi người của bot; trống là chưa đặt, đơn nào cũng gọi người
  loai_model: chon(LOAI_MODEL)
  la_du_phong: dung_sai
  nhom?: Nhom
QuyetDinh
  ket_qua: chon(lam, the, tu_choi)
  ai_bam?: chon(AI_BAM)        # bắt buộc khi ket_qua là the
  phai_go_ma: dung_sai
  ly_do: chon(LY_DO_QUYEN)
  dong_bang?: chon(DONG_BANG)  # bắt buộc khi ly_do là bang_quyen, muc_ung_dung, muc_viec, trai_luat
ChuaNoi                        # không trường
```

Hàm của M2 (giao diện `CuaQuyen`):

```
kiem_quyen(nguoi: NguCanhNguoi, cong_cu: ten, tham_so: ThamSo, y_dinh: YDinh, viec: ma[viec] | None,
           tinh_trang: TinhTrang) -> QuyetDinh
dat_tinh_trang(ngan_da_xong: hàm không tham số trả dung_sai, dong_ho: DongHo, *, nguoi_go_tay: dung_sai, co_chu_la: dung_sai,
               nguoi_tai_may: dung_sai, co_tien: chon(khong_co, doc_duoc, khong_doc_duoc), loai_model: chon(LOAI_MODEL),
               la_du_phong: dung_sai, muc_cua_viec: chon(MUC) | None = None, dem_dung: ds1[dem_dung] | None = None,
               so_tien: Tien | None = None, tran_goi_nguoi: Tien | None = None, nhom: Nhom | None = None) -> TinhTrang
    # chỗ duy nhất dựng TinhTrang; không có tham số co_ngan hay luc, truyền vào là TuChoi
ten_sach(chu: chu0) -> chu | None
    # trả tên đã bỏ khoảng trắng thừa khi chỉ gồm chữ cái và khoảng trắng, dài nhiều nhất 40 chữ; còn lại trả trống (ô đó ra thẻ)
khuon_con_hieu_luc(khuon: khuon, tinh_trang: TinhTrang) -> (dung_sai, ds[chu])
    # hết hạn khi tinh_trang.luc không nhỏ hơn khuon.het_han; ô trống kiểu chu_tu_do là thiếu;
    # tinh_trang.co_tien khác khong_co mà khuôn thiếu một trong ba ô trần hoặc thiếu het_han là thiếu
dem_dung_du(dong: dem_dung) -> dung_sai
    # khuon có can 0 và bac_model: đủ số là đủ. shop_moi: đủ số là đủ (191). khuon còn lại, don, lich: đủ số và có nguoi_bam
muc_cua_ung_dung(cac_dong: ds[muc_ung_dung], bo_nao: ma[bo_nao], ket_noi: ten, chu_tai_khoan: ma[nguoi] | None)
    -> muc_ung_dung | ChuaNoi
    # chu_tai_khoan trống: lấy dòng duy nhất của ket_noi đó; có hơn một dòng thì bên gọi phải nêu chủ, không thì TuChoi
```

Luật giữa các trường của M2:
- `muc_ung_dung`: `loai_hop` bắt buộc khi `ket_noi` là gmail, lich và trống với ứng dụng khác; `cho_chu_xem` chỉ đúng được khi `loai_hop` là ca_nhan; mỗi bộ não, mỗi `ket_noi`, mỗi `chu_tai_khoan` đúng một dòng.
- `khuon`: ba ô `toi_da_lan`, `toi_da_thang`, `da_dung_thang` có cả ba hoặc không có ô nào; có trần thì bắt buộc `het_han`; `het_han` sau `luc_duyet` và không muộn hơn `luc_duyet` cộng 3 tháng dương lịch, muộn hơn là từ chối; `gio` trống chỉ khi việc của khuôn khởi động bằng su_kien; mỗi `KhoangSo.o` là tên một ô trống kiểu so hoặc tien của chính khuôn đó; `pham_vi` bắt buộc với việc trên máy.
- `dem_dung`: `can` bằng đúng số của hằng `CAN`; với khuon thì 0 chỉ khi việc của khuôn ở mức chi_doc, 3 khi khuôn có trần tiền, còn lại 5 (kho kiểm với dòng `khuon`, `viec` lúc ghi); `doi_tuong` bắt buộc với khuon, shop_moi, bac_model và trống với don, lich; `nguoi_bam`, `luc_bam` có cả hai hoặc không có; một lần sai, một lần người sửa, hay người soát mẫu bấm Sai thì `da_dung` về 0 và mất `nguoi_bam`.
- `duong_ra_mang`: đúng một trong `viec`, `mcp`. `luat_rieng`: `bo_nao` có giá trị hoặc `ca_he_thong` đúng, đúng một trong hai; `ban_do` bắt buộc với doc_ban_do_truoc, `pham_vi` bắt buộc với chi_trong_pham_vi. `dung_khan`: `bo_nao` có giá trị hoặc `tat_ca` đúng, đúng một trong hai.
- `cho_phep_toi_het_viec`: `han` sau `luc`; cả ba (loại hành động, ứng dụng, người nhận) khớp mới dùng được; không dùng khi `y_dinh` là doc_thay.
- `YDinh`: lenh_ro bắt buộc `tin_goc`, và tin đó phải là loi_nguoi; khuon bắt buộc `khuon`.
- `TinhTrang`: `so_tien` có khi và chỉ khi `co_tien` là doc_duoc. `kiem_quyen` từ chối khi hồ sơ công cụ có `dong_bang` chứa tien mà `co_tien` là khong_co: công cụ tiền không bao giờ đi như việc không tiền. `co_tien` là khong_doc_duoc thì mọi ô ra thẻ đều phải gõ mã; ô từ chối vẫn từ chối, không vì thế mà thành thẻ.
- `QuyetDinh`: `ai_bam` bắt buộc khi `ket_qua` là the; `phai_go_ma` chỉ đúng được khi `ket_qua` là the, không bao giờ đổi một ô từ chối thành thẻ; `dong_bang` bắt buộc khi `ly_do` là bang_quyen, muc_ung_dung, muc_viec, trai_luat.

### M3. Thẻ hỏi, `so.sqlite` của bộ não
- `the`: loai (duyet, hoi_lai, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le), lo? (các thẻ giống nhau chung một lô), khac_thuong? (khác người nhận hay khác số so với lô, nói khác ở đâu), ban_giao? (bắt buộc khi goi_nguoi: tóm tắt, khách cần gì, Zero đã nói gì, còn hứa gì, vì sao chuyển), viec, lam_gi, voi_ai, noi_dung, hau_qua, rut_lai_duoc, so_tien? (bản sửa 3: số tiền của hành động, kiểu `Tien`, code điền), dinh_kem? (bản sửa 3: tệp gửi kèm, là con trỏ), bang_chung? (bản sửa 3: bắt buộc hay được trống theo bảng "Bằng chứng của thẻ" ở khối Kiểu), doc_thay_o_dau?, ai_khoi_y, ai_bam, han, da_nhac, van_tay, phuong_an? (danh sách: nhãn, nội dung, hậu quả, số liệu; bắt buộc khi có từ hai cách), nen_chon?, vi_sao_nen?, phai_go_ma, ma_bam? (băm của mã, không lưu mã), loi_kem? (chữ do Zero viết hay đọc thấy, luôn in kèm chữ của ai), hoi_thoai? (cuộc chat của khách mà thẻ duyệt gắn vào, code điền từ việc; có thì nhắc sau 15 phút, hết hạn sau 2 giờ, hết hạn thì báo Quản lý, gửi khách câu xin lỗi mẫu cố định và tạo việc tới giờ cho nhân viên trực, câu 203; không có thì nhắc sau 4 giờ, hết hạn sau 24 giờ, câu 51). lam_gi, voi_ai, số tiền, hau_qua do code điền từ tham số thật, không lấy chữ của model; trang_thai (cho, da_bam, tu_choi, het_han, da_chay, chua_ro), nguoi_bam?, cua_bam?, luc_bam?, da_chon? (bản sửa 3: nhãn phương án đã bấm). `hoi_lai` chỉ mở bằng công cụ `hoi_lai(cau_hoi, phuong_an)` của Cổng công cụ, phuong_an bắt buộc (212). `sua_luat` (208): bắt buộc luat_cu (nguyên văn luật đang dùng, code chép từ `ban_luu` hoặc `luat_rieng`), tin_goc (lời trong chat), phuong_an đúng hai: doi_luat, ngoai_le_lan_nay; chỉ mở khi người nói là người đặt luật, Quản lý hoặc anh (216); ai_bam là người có quyền sửa luật đó, luật anh đặt thì chỉ anh. `xin_ngoai_le` (216): người khác nói trái luật thì Zero từ chối, nói rõ luật, và người đó bấm nút mới mở thẻ này cho Quản lý của bộ não (luật anh đặt thì cho anh); luat_cu bắt buộc, phuong_an đúng một: ngoai_le_lan_nay; không bao giờ đổi luật. Bấm ngoai_le_lan_nay thì chỉ đúng hành động trên thẻ được qua bước luật, các bước khác của Cửa quyền vẫn chạy; bấm doi_luat thì bản mới vào `ban_luu` ở cho_bai
- Hàm: `mo_the(yeu_cau, luc) -> the`, `bam(the, nguoi, van_tay, dong_y, luc, ma_go?, phuong_an?) -> KetQuaBam`. Sai vân tay, hoặc thẻ cần mã mà mã sai, là từ chối. Sai mã 5 lần thì thẻ huỷ.

**Kiểu của M3** (bản sửa 3). Kho `so.sqlite` của bộ não, tệp `m3_the.py`.

`LY_DO_GOI_NGUOI` (thiết kế mục 4.2, "Phải gọi người", và câu 60): don_lon, giam_gia, hoan_huy_doi_tra, khieu_nai, doi_gap_nguoi, doa_phap_ly, suc_khoe (gồm sức khoẻ, tâm lý, an toàn, Nguyên lý C9), khong_tien_trien, cham_tran_api, khong_co_nguon (không có nguồn hoặc hai nguồn lệch nhau, bài T12.1, B16), khong_doc_duoc (ảnh mờ, tệp không đọc được, bài T12.19), ngoai_pham_vi (ngoài phạm vi hay vượt khả năng theo hiến chương của bot).

```
the
  loai: chon(duyet, hoi_lai, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le)
  lo?: chu                     # mã lô: lo, gạch dưới, ULID
  khac_thuong?: KhacThuong
  ban_giao?: BanGiao           # bắt buộc khi goi_nguoi
  viec?: ma[viec]              # trống chỉ khi thẻ sinh ra ngoài mọi lượt chạy: thẻ moi_nguoi, cai_tien, và thẻ duyet mang dấu yeu_cau
  lan_goi?: ma[lan_goi]        # bản sửa 3: lời gọi đang chờ ở cho_the; bắt buộc khi thẻ sinh từ một lời gọi công cụ
  lam_gi: chon(HANH_DONG)      # theo ba nguồn ghi ở khối Kiểu của M6: hanh_dong của công cụ, tên loại thẻ, hoặc hành động người bấm
  voi_ai: ds[chu]              # mã liên hệ, nhóm, đơn, chiến dịch; code điền từ tham số thật
  noi_dung: chu
  hau_qua: chu
  rut_lai_duoc: dung_sai
  so_tien?: Tien               # bản sửa 3; code điền từ tham số thật
  dinh_kem?: ds1[ConTro]       # bản sửa 3, theo khuôn bộ bài; chỉ loại tep, theo "Tệp đính kèm" ở 6.0: tệp trong bộ não, hoặc đối tượng của ứng dụng đã nối (ung_dung, ma)
  bang_chung?: BangChung       # bắt buộc hay được trống, và nhận loại nào, theo bảng "Bằng chứng của thẻ" dưới đây
  doc_thay_o_dau?: ConTro      # loại tin, tep, lan_goi; bắt buộc khi ai_khoi_y là doc_thay
  ai_khoi_y: chon(Y_DINH)
  ai_bam: chon(AI_BAM)
  han: gio                     # luc_tao cộng hạn của han_the
  da_nhac: dung_sai
  van_tay: van_tay
  phuong_an?: ds1[PhuongAn]
  nen_chon?: chu               # nhãn của một phương án; đi cùng vi_sao_nen
  vi_sao_nen?: chu
  phai_go_ma: dung_sai
  ma_bam?: van_tay             # băm với khoá của mã nối với vân tay thẻ, không lưu mã; bắt buộc khi phai_go_ma
  loi_kem?: ds1[LoiKem]
  hoi_thoai?: ma[hoi_thoai]    # chỉ khi hội thoại của việc là loại khach; thẻ trong chat của người trong Zero để trống
  trang_thai: chon(cho, da_bam, tu_choi, het_han, da_chay, chua_ro)
  nguoi_bam?: chu              # ma[nguoi], hoặc ma[khach] khi ai_bam là chinh_khach
  cua_bam?: chon(CUA)          # nguoi_bam, cua_bam, luc_bam: có đủ cả ba hoặc không có
  luc_bam?: gio
  da_chon?: chu                # bản sửa 3: nhãn phương án đã bấm; bắt buộc khi đã bấm một thẻ có phuong_an
  luat_cu?: chu                # bắt buộc với sua_luat, xin_ngoai_le
  tin_goc?: ma[tin]            # bắt buộc với sua_luat
  yeu_cau?: YeuCauManHinh      # bản sửa 3: dấu do code của cửa web đặt khi một người đã đăng nhập bấm trên màn hình; chỉ với loại duyet
YeuCauManHinh                  # ai bấm, ở màn hình nào, đòi đúng điều gì. Code điền từ phiên bấm; model và công cụ không tạo được
  nguoi: ma[nguoi]             # người đã đăng nhập đã bấm, lấy từ NguCanhNguoi của phiên; không bao giờ là zero, khách hay AI bên ngoài
  phien: ma[phien]             # phiên web của lần bấm, chưa bị thu hồi
  man_hinh: ten                # tên trang đã bấm, là tên thư mục ở web\trang\ đổi gạch ngang thành gạch dưới
  tham_so: ThamSo              # giá trị có kiểu của yêu cầu; bấm thẻ xong code chạy đúng giá trị này, không nhận lại gì từ trình duyệt
  ra_ngoai?: RaNgoai           # bắt buộc khi lam_gi là tao_link_chia_se, cap_khoa_ai, xuat_bo_nao; trống với tên khác
RaNgoai                        # cái gì rời Zero, cho ai, bao lâu; code điền, không lấy chữ của ai
  cai_gi: chon(tep, thu_muc, bo_nao)   # tao_link_chia_se: tep hoặc thu_muc. cap_khoa_ai, xuat_bo_nao: bo_nao
  bo_nao: ma[bo_nao]           # bộ não chứa thứ đó; với cai_gi là bo_nao thì là chính nó
  tep?: ConTro                 # loại tep, gốc bộ não, ung_dung trống; bắt buộc khi cai_gi là tep, thu_muc. Với thư mục, van_tay là
                               # vân tay của danh sách tên tệp bên trong kèm vân tay từng tệp, xếp theo tên
  cho_ai: chon(ai_co_link, ai_ngoai, nguoi_yeu_cau)   # link: bất kỳ ai có link. Khoá: một AI bên ngoài. Xuất: chính người yêu cầu tải về
  ten_ben_nhan?: chu           # tên AI bên ngoài người đó đã gõ; bắt buộc khi cho_ai là ai_ngoai
  thoi_han: chon(toi_han, toi_khi_thu_hoi, mot_lan)   # link: toi_han. Khoá: toi_han hoặc toi_khi_thu_hoi. Xuất: mot_lan
  het_han?: gio                # bắt buộc khi thoi_han là toi_han, và sau luc_tao của thẻ
PhuongAn
  nhan: chu
  noi_dung: chu
  hau_qua: chu
  so_lieu?: ds1[SoLieu]
SoLieu                         # mỗi số trên thẻ có nguồn mở được (P1)
  nhan: chu
  gia_tri: chu
  nguon: BangChung             # loại lan_goi, tep, tin
KhacThuong
  loai: chon(khac_nguoi_nhan, khac_so)
  o_dau: chu
BanGiao
  tom_tat: chu
  khach_can: chu
  da_noi: chu
  con_hua: ds[chu]
  vi_sao_chuyen: chon(LY_DO_GOI_NGUOI)
LoiKem
  noi_dung: chu
  cua_ai: chon(zero, nguoi, lan)   # luôn in kèm chữ của ai
YeuCauThe                      # đầu vào của mo_the: mọi trường của the trừ ma, luc_tao, ban, han, da_nhac, van_tay,
                               # ma_bam, trang_thai, nguoi_bam, cua_bam, luc_bam, da_chon; code tự đặt các trường đó
KetQuaBam
  ket_qua: chon(da_bam, tu_choi_bam, sai_van_tay, sai_ma, het_han, da_huy, khong_du_quyen, da_bam_roi)
  the: the
```

Hàm của M3 (giao diện `TheHoi`):

```
han_the(hoi_thoai: ma[hoi_thoai] | None) -> (khoang, khoang)      # nhắc sau, hết hạn sau
mo_the(yeu_cau: YeuCauThe, luc: gio) -> the
bam(the: ma[the], nguoi: NguCanhNguoi, van_tay: van_tay, dong_y: dung_sai, luc: gio,
    ma_go: chu | None = None, phuong_an: chu | None = None) -> KetQuaBam
```

Luật giữa các trường của M3:
- `phuong_an` có thì không rỗng, nhãn không trùng nhau; thẻ hoi_lai bắt buộc `phuong_an`; `nen_chon` phải là nhãn của một phương án và đi cùng `vi_sao_nen`.
- goi_nguoi bắt buộc `ban_giao`. sua_luat, xin_ngoai_le bắt buộc `luat_cu`. sua_luat bắt buộc `tin_goc` và có đúng hai phương án, theo thứ tự: doi_luat, ngoai_le_lan_nay. xin_ngoai_le có đúng một phương án: ngoai_le_lan_nay.
- `han` bằng `luc_tao` cộng hạn của `han_the(hoi_thoai)`: có `hoi_thoai` thì nhắc sau 15 phút, hết sau 2 giờ; không thì 4 giờ và 24 giờ. `the.hoi_thoai` chỉ được có khi `hoi_thoai` của việc là loại khach (kho kiểm lúc ghi): lượt trò chuyện nào cũng là việc có `hoi_thoai`, nhưng thẻ trong chat của anh hay của người trong Zero vẫn theo 4 giờ và 24 giờ của câu 51.
- `phai_go_ma` đúng thì bắt buộc `ma_bam`. `nguoi_bam`, `cua_bam`, `luc_bam` có đủ cả ba hoặc không có; thẻ ở da_bam, da_chay phải có đủ ba. Thẻ có `phuong_an` mà đã bấm đồng ý thì bắt buộc `da_chon`, là một nhãn có trên thẻ.
- `viec` được trống chỉ khi thẻ sinh ra ngoài mọi lượt chạy: thẻ moi_nguoi, cai_tien, và thẻ duyet mang dấu `yeu_cau` (người bấm trên màn hình), đúng đường mà `kiem_quyen` nhận `viec` trống. Thẻ có `lan_goi` thì bắt buộc `viec`, bằng `viec` của lời gọi đó; thẻ khác sinh trong một lượt chạy cũng mang `viec` của lượt. Thẻ sinh từ một lời gọi công cụ bắt buộc `lan_goi`, và lời gọi đó ở cho_the; khi chạy, Cổng so vân tay tham số của lời gọi với vân tay thẻ, lệch là không chạy.
- `yeu_cau` là dấu dương duy nhất của thẻ do người bấm trên màn hình; không bao giờ suy ra từ chỗ thiếu `lan_goi`. Chỉ đường máy chủ của trang web, sau khi `nhan_dien` trả một người đã đăng nhập ở cửa web, mới gọi `mo_the` với `yeu_cau`; không công cụ nào của Cổng công cụ, không lượt model nào mở được thẻ mang dấu này. Có `yeu_cau` thì: `loai` là duyet; `lan_goi` và `viec` trống; `ai_khoi_y` là lenh_ro; `lam_gi` thuộc `HANH_DONG_MAN_HINH`; `yeu_cau.nguoi` là người của phiên bấm. Thiếu một điều là từ chối. `ra_ngoai` bắt buộc với tao_link_chia_se, cap_khoa_ai, xuat_bo_nao và trống với tên khác; `cai_gi`, `cho_ai`, `thoi_han` đúng cặp ghi ở khối Kiểu; `tep` bắt buộc với tep, thu_muc; `ten_ben_nhan` bắt buộc với ai_ngoai; `het_han` bắt buộc với toi_han. `yeu_cau` nằm trọn trong vân tay của thẻ: bấm xong code chạy đúng `tham_so` và `ra_ngoai` trên thẻ, đổi một giá trị là thành thẻ khác. `ai_bam` là chinh_ho ở thẻ này thì "họ" là `yeu_cau.nguoi`.
- `bang_chung` theo ba luật của mục 6.0 và theo bảng "Bằng chứng của thẻ" dưới đây: không trỏ tới lời của Zero; bắt buộc hay được trống, và loại con trỏ nào, tuỳ `loai` của thẻ. `doc_thay_o_dau` bắt buộc khi `ai_khoi_y` là doc_thay. `so_tien` có giá trị thì vào vân tay của thẻ.
- Sai mã: mỗi lần gõ sai là một dòng `vet` loại the; `bam` đếm các dòng đó của đúng thẻ, không có ô đếm riêng. Tới lần sai thứ 5 thẻ sang tu_choi, ghi người gõ lần đó vào ba ô bấm, và `bam` trả da_huy; thẻ không bao giờ chạy.
- Một thẻ chạy nhiều nhất một lần; sửa nội dung là thành thẻ mới.

**Bằng chứng của thẻ** (bản sửa 3; bảng đóng theo `the.loai`). `bang_chung` vẫn là đúng một `BangChung` và theo ba luật ở mục 6.0. Chỗ được trống thì để trống: không bao giờ điền lời của Zero hay một con trỏ bịa cho đủ ô. Một điều đè lên mọi dòng: thẻ có `phai_go_ma` đúng (xoá hẳn, tiền từ mức, tiền không đọc được số) thì luôn bắt buộc. Con trỏ khác loại ở cột bốn bị từ chối. Hợp đồng kiểm những điều thấy ngay trên thẻ (loại thẻ, `yeu_cau`, `lan_goi`, `ai_khoi_y`, `so_tien`, `dinh_kem`, `phai_go_ma`, loại con trỏ); điều phải tra dòng `viec`, `khuon` thì kho kiểm lúc ghi.

| `loai` | Trường hợp | `bang_chung` | Loại con trỏ được nhận | Khi trống, thẻ cho xem gì thay |
|---|---|---|---|---|
| duyet | mọi thẻ duyet không khớp trọn một trong hai dòng dưới: thẻ duyệt một lời gọi công cụ (ghi, gửi, đăng, tiền, xoá), và mọi thẻ sinh trong một lượt chạy của Zero, có `lan_goi` hay không | bắt buộc | tin (với lenh_ro là chính lời dặn, tin loi_nguoi), lan_goi (lần đọc đã xong, kể cả lần đọc điền ô trống của khuôn, hay lời gọi đã sinh ra tệp đính kèm), tep (kể cả chính tệp đính kèm), phieu_kiem | không được trống |
| duyet | có `lan_goi`, và nội dung thẻ là chính khuôn, đủ mọi điều sau: việc của thẻ có `khuon`; công cụ của lời gọi là `khuon.lam_gi`; khuôn là co_dinh_co_o_trong mà không có `o_trong`; `noi_dung` bằng `noi_dung_mau`; `voi_ai` bằng `gui_cho`; thẻ không có `so_tien`; thẻ không có `dinh_kem` (tệp gửi kèm không nằm trong mẫu đã duyệt, nên thẻ có tệp luôn theo dòng trên). Là thẻ của năm lần đầu, lúc dấu ý định còn là tu_nghi, và mọi ô khuôn ra thẻ | được trống | lan_goi, tep, phieu_kiem | chính khuôn: người duyệt khuôn, lúc duyệt và vân tay khuôn, code đọc từ dòng `khuon` của việc; thẻ không nêu và không gửi kèm điều gì ngoài mẫu đã duyệt |
| duyet | có `yeu_cau`: một người đã đăng nhập bấm trên màn hình (luật của `yeu_cau` ở trên); `lam_gi` khác tao_link_chia_se | được trống | tep, tin, lan_goi, phieu_kiem | chính yêu cầu, có kiểu và nằm trong vân tay: `yeu_cau.nguoi` (ai bấm), `phien`, `man_hinh`, `tham_so`; `lam_gi`, `voi_ai`, `noi_dung`, `hau_qua` do code điền từ `tham_so`, không qua model. Với cap_khoa_ai, xuat_bo_nao thẻ in đủ `ra_ngoai`: bộ não nào, cho ai, tới bao giờ |
| duyet | có `yeu_cau`, `lam_gi` là tao_link_chia_se | bắt buộc | tep: đúng con trỏ ở `yeu_cau.ra_ngoai.tep`, tức tệp hay thư mục được chia sẻ | không được trống; thẻ in đủ `ra_ngoai`: thứ nào, ai có link cũng xem, hết hạn lúc nào |
| hoi_lai | việc của thẻ là lượt trò chuyện | bắt buộc | tin: tin loi_nguoi của người hỏi | không được trống |
| hoi_lai | việc khác (tới giờ, lặp, theo sự kiện, việc nền) | được trống | tin (lời giao việc, loi_nguoi), lan_goi, tep | câu hỏi và `phuong_an` (bắt buộc); mỗi con số trong phương án có `SoLieu.nguon` riêng |
| bat_dau | `ai_khoi_y` là lenh_ro | bắt buộc | tin: lời giao việc, loi_nguoi | không được trống |
| bat_dau | `ai_khoi_y` khác | được trống | tin, tep | chính việc: `viec` bắt buộc; mục tiêu, ranh giới, mức của việc code đọc từ dòng `viec` |
| moi_nguoi | mọi trường hợp | được trống | tin (tin người lạ đã gửi, nếu có) | người lạ là ai và nhắn ở cửa nào, code điền vào `voi_ai`, `noi_dung`; hai lựa chọn Mời vào, Chặn (câu 81) |
| nho_chung | mọi trường hợp | bắt buộc | tin: lời của người nói điều cần nhớ, loi_nguoi; chính tin sẽ thành `tri_nho.tin_goc` | không được trống |
| cai_tien | mọi trường hợp | bắt buộc | phieu_loi, phieu_kiem, tin (loi_nguoi), tep | không được trống |
| goi_nguoi | mọi trường hợp | bắt buộc | tin (tin của khách hay người đang chờ), lan_goi, tep, phieu_kiem | không được trống |
| sua_luat | mọi trường hợp | bắt buộc | tin: chính `tin_goc` của thẻ | không được trống |
| xin_ngoai_le | mọi trường hợp | bắt buộc | tin: lời trong chat đã bị từ chối, loi_nguoi của người xin | không được trống |

Không dòng nào yếu hơn trước: thẻ duyet do Zero khởi ý, tức mọi thẻ duyet không mang `yeu_cau`, không bao giờ được trống bằng chứng, trừ đúng thẻ chỉ lặp lại một mẫu cố định đã có người duyệt, không ô trống, không tiền, không tệp kèm, không gõ mã. Thẻ mang `yeu_cau` thì thứ cần xem là chính yêu cầu của một người đã đăng nhập: nó có kiểu, có tên người, nằm trong vân tay, và với link chia sẻ còn buộc con trỏ tới thứ được chia sẻ; xuất bộ não và cấp khoá AI không có tệp nào để trỏ, nên bộ não ghi bằng mã ở `ra_ngoai.bo_nao`. Ba dòng được trống còn lại (moi_nguoi, hoi_lai của việc không sinh từ tin, bat_dau không phải lệnh rõ) không tự gửi gì ra ngoài.

### M4. Sổ việc, `so.sqlite`
- `viec`: muc_tieu, xong_khi (danh sách tiêu chí, kèm ai viết: người hay Zero; không bao giờ lấy từ chữ lạ; việc phụ thì việc mẹ viết; bản sửa 3: bắt buộc với mọi việc, ít nhất một tiêu chí), nguoi_giao, nguoi_lam, khoi_dong (ngay, gio, lap, su_kien), lich?, khi_lo_gio? (bu, bo, hoi), khuon?, viec_me?, hoi_thoai? (việc sinh ra từ cuộc chat nào; hẹn báo lại khách dùng cột này), ranh_gioi (cong_cu, ung_dung, thu_muc: ba danh sách; kèm chữ giải thích; bắt buộc với mọi việc, Zero điền lúc tạo, người sửa được), do_dai_tra_ve? (bắt buộc khi có viec_me), trang_thai (cho, dang_chay, cho_nguoi, xong, hong, da_dung), ngan_sach (buoc, giay, tien, muc_day), muc (chi_doc, de_xuat, toan_quyen), muc_de_nghi, muc_vi_sao (Zero đề nghị lúc tạo, người tạo đổi được trong cấp của mình), co_chu_la, buoc_ke? (mã mục việc phải làm kế tiếp; trống khi việc đã xong, hỏng hay đã dừng), loai_viec (một dòng của bảng loại việc, hằng `LOAI_VIEC`), phieu_kiem?
- `muc_viec`: viec, thu_tu, noi_dung, trang_thai (cho, dang_lam, xong, hong, cho_nguoi; 212), bang_chung?. Mục sang xong phải có bang_chung. `bang_chung` là con trỏ, không phải chữ: loai (lan_goi, tep, phieu_kiem), ma, van_tay; phải thuộc đúng việc này. Thẻ, gợi ý, bước và khối dùng cùng kiểu con trỏ đó với thêm loại (tin, phieu_loi và các loại ở mục 6.0, bản sửa 3); mục việc vẫn chỉ nhận ba loại đầu
- `lan_chay`: viec, luc_bat, luc_het?, ket_qua? (co, khong_co_gi, hong, dung; trống khi lượt còn chạy), loai_model, tien, loi?, muc_day_cuoi, dong_vi_day (đúng khi lượt đóng vì tới ngưỡng đầy; đóng bằng cách Cổng công cụ từ chối mọi lời gọi còn lại; lượt sau làm tiếp từ buoc_ke), ly_do_ket_thuc? (một giá trị của hằng `LY_DO_KET_THUC`, trống khi lượt còn chạy; bộ nối đổi sang từ lý do kết thúc thật của chương trình model, như `terminal_reason`; dừng vì quá dài, hết lượt, lỗi thì ket_qua là hong dù dòng cuối ghi thành công)
- `canh`: viec, nguon (su_kien, trang_web, nguon_team, lay_so), ham_doc, tham_so, lan_truoc? (vân tay hoặc mốc đã đọc tới; trống ở lần quét đầu), co_moi, luc_quet, loi?. Một cơ chế cho mọi kiểu canh và cho phần lấy số trước: code đọc, qua Cổng công cụ, có mới thì mới gọi model
- `buoc`: lan_chay, thu_tu, loai (model, cong_cu, kiem, the), vao, ra (bản sửa 3: con trỏ tới thứ bước nhận và thứ bước sinh ra, không phải chữ), vet. Ghi xong bước này mới sang bước kế.
- `quyet_dinh`: viec, noi_dung, vi_sao, cua_ai (người, kèm tin_goc; hoặc zero). Của Zero thì vào ngữ cảnh với nhãn loi_zero
- `goi_y`: bo_nao, cua_ai? (bắt buộc khi nguon là doc_lai_chat; chỉ người đó, Quản lý và anh đọc được), nguon (muc_tieu_team, phieu_loi, doc_lai_chat), noi_dung, bang_chung, trang_thai (cho, thanh_viec, bo), loc (dua, giu), vi_sao_loc, viec?, van_tay (để không hiện lại). Hai cột loc chỉ có ở bảng này; lỗi, thẻ, tin báo không đi qua bước lọc. Không có đường nào từ `goi_y` sang chạy ngoài một lần bấm của anh hoặc Quản lý
- `quy_trinh` không phải bảng: là kiểu để đọc noi_dung của `ban_luu`: ten, muc (danh sách mục, tiêu chí, người làm). Việc tạo từ đây chép cả bản vào `muc_viec`
- Mục tiêu: /goal và mục tiêu dài của chuyên gia là một `viec` nhiều mục, khác nhau ở nguoi_lam. Mục tiêu phòng ban là một `viec` lặp có `canh`, đầu ra là `goi_y`. Không có bảng mục tiêu riêng
- `viec` có thêm vong_them (0 tới 2): số vòng được thêm bước sau khi kiểm chưa đạt
- Ngăn riêng của từng người, `rieng\<nguoi>\so.sqlite`: `viec_cua_toi` (noi_dung, han?, lap?, xong_luc?), `lich_hen` (noi_dung, gio, nhac_truoc), `thoi_quen` (ten, ngay_nao, chuoi), `ngay_cua_toi` (ngay, sach, so_viec_xong, chuoi, huy_hieu). Giờ nhắc của chúng dùng đồng hồ của Sổ việc: đồng hồ chỉ giữ mã và giờ, tới giờ mới mở ngăn của đúng người đó lấy nội dung
- Hàm `tinh_hinh_viec(nguoi, bo_nao, luc) -> danh sách` (việc, ai làm, đang ở mục nào, chờ ai, lần tới): chỗ đọc duy nhất cho trang Việc, Bảng Nhịp, văn phòng 3D, dòng đang làm, thẻ đang hướng tới
- `bac_model`: loai_viec, viec (bản sửa 3: bắt buộc; câu 224 nói "cho việc đó", mười lần tốt của việc nào thì chỉ việc đó xuống), bac, san, nho_toi. Số lần đạt nằm ở `dem_dung`, đếm theo từng việc. Không áp cho việc có tiền, gửi ra ngoài, khách, chat với anh
- Ràng buộc trong kho: sang `xong` chỉ khi mọi mục có `bang_chung` trỏ tới thứ có thật của đúng việc này, vân tay khớp, **và** `phieu_kiem` của việc có ket_qua là dat, theo bảng ở mục 6 của thiết kế. Phiếu chua_kiem_duoc thì chỉ sang được `cho_nguoi`; người xem và nhận thì thành phiếu kiểu nguoi. Bốn điều kiện dừng vì lặp (cùng lỗi ba lần; cùng lệnh, tham số, kết quả ba lần; hai lệnh xoay vòng ba vòng; ngoài phạm vi) tính từ bảng `lan_goi` và ba danh sách của `ranh_gioi`, không hỏi model. Công cụ nào chỉ tự nói đã xong mà không có `kiem_lai_bang` (như MCP tự viết) thì biên nhận của nó chỉ đủ cho chua_kiem_duoc

**Kiểu của M4** (bản sửa 3). Kho `so.sqlite` của bộ não; bốn bảng cuối ở `rieng\<nguoi>\so.sqlite`. Tệp `m4_viec.py`. Kiểu của bảng `quyet_dinh` tên là `DongQuyetDinh`, để khỏi trùng `QuyetDinh` của M2.

`LY_DO_KET_THUC`: xong (model tự kết thúc lượt), day (đóng vì tới ngưỡng đầy), het_ngan_sach (hết bước, giây hay tiền của việc), lap (một trong bốn điều kiện dừng vì lặp, ngoài phạm vi), nguoi_dung (có người bấm dừng, hoặc dừng khẩn), qua_dai, het_luot, loi, chua_ro. Mỗi bộ nối đổi lý do thật của chương trình hãng (như `terminal_reason`) sang đúng một giá trị; chữ lạ, không đọc được là chua_ro. Luật: qua_dai, het_luot, loi, chua_ro, lap thì `ket_qua` phải là hong; nguoi_dung, day, het_ngan_sach thì `ket_qua` là dung (lượt dừng, việc còn làm tiếp hoặc chờ người); xong thì `ket_qua` là co hoặc khong_co_gi; `dong_vi_day` đúng khi và chỉ khi lý do là day.

`HUY_HIEU` (bốn huy hiệu của Javis cũ, mã 11.11): bay_ngay_sach, het_qua_han, nam_muoi_viec, ba_muoi_ngay_sach.

```
viec
  muc_tieu: chu
  xong_khi: ds1[TieuChi]       # bắt buộc với mọi việc
  nguoi_giao: Ai               # loại nguoi, zero (việc Zero tự tạo theo luật, như hẹn báo lại khách)
  nguoi_lam: Ai                # loại zero, chuyen_gia, nguoi (việc tới giờ cho nhân viên trực)
  khoi_dong: chon(ngay, gio, lap, su_kien)
  lich?: Lich                  # bắt buộc với gio (kieu mot_lan) và lap (kieu khác mot_lan); trống với ngay, su_kien
  khi_lo_gio?: chon(bu, bo, hoi)   # bắt buộc với gio, lap
  khuon?: ma[khuon]
  viec_me?: ma[viec]
  hoi_thoai?: ma[hoi_thoai]
  ranh_gioi: RanhGioi
  do_dai_tra_ve?: so           # số chữ; bắt buộc khi có viec_me
  trang_thai: chon(cho, dang_chay, cho_nguoi, xong, hong, da_dung)
  ngan_sach: NganSach
  muc: chon(MUC)
  muc_de_nghi: chon(MUC)
  muc_vi_sao: chu
  co_chu_la: dung_sai
  buoc_ke?: ma[muc_viec]       # mục phải làm kế tiếp; bắt buộc khi trang_thai là cho, dang_chay, cho_nguoi
  loai_viec: chon(LOAI_VIEC)
  phieu_kiem?: ma[phieu_kiem]
  vong_them: so                # 0 tới 2
TieuChi
  noi_dung: chu
  ai_viet: chon(nguoi, zero)
RanhGioi
  cong_cu: ds[ten]
  ung_dung: ds[ten]
  thu_muc: ds[chu]
  giai_thich: chu              # chỉ để kèm, code không so
NganSach
  buoc: so
  giay: so
  tien: Tien
  muc_day: so                  # phần trăm, 1 tới 100
muc_viec
  viec: ma[viec]
  thu_tu: so
  noi_dung: chu
  trang_thai: chon(cho, dang_lam, xong, hong, cho_nguoi)
  bang_chung?: BangChung       # chỉ loại lan_goi, tep, phieu_kiem; bắt buộc khi xong
  doi_tuong?: ConTro           # bản sửa 3: thứ mà mục nói tới; với việc soát mẫu là món được bốc (loại tin, lan_goi, phieu_kiem); trống với mục thường
lan_chay
  viec: ma[viec]
  luc_bat: gio
  luc_het?: gio
  ket_qua?: chon(co, khong_co_gi, hong, dung)   # ket_qua, ly_do_ket_thuc: có khi và chỉ khi có luc_het
  loai_model: chon(LOAI_MODEL)
  tien: Tien                   # đã tiêu tới lúc ghi
  loi?: chu
  muc_day_cuoi: so             # phần trăm, 0 tới 100
  dong_vi_day: dung_sai
  ly_do_ket_thuc?: chon(LY_DO_KET_THUC)
canh
  viec: ma[viec]
  nguon: chon(su_kien, trang_web, nguon_team, lay_so)
  ham_doc: ten                 # tên một công cụ cấp R0 trong hồ sơ
  tham_so: ThamSo              # khớp luoc_do_tham_so của công cụ đó
  lan_truoc?: chu              # vân tay hoặc mốc đã đọc tới; trống ở lần quét đầu
  co_moi: dung_sai
  luc_quet: gio
  loi?: chu
buoc
  lan_chay: ma[lan_chay]
  thu_tu: so                   # tính trong cả việc, tăng dần qua các lần chạy; cùng bộ đếm với ngan_sach.buoc
  loai: chon(model, cong_cu, kiem, the)
  vao: ConTro                  # model: ngu_canh. cong_cu: lan_goi. kiem: muc_viec, tep hoặc lan_goi. the: lan_goi hoặc muc_viec
  ra: ds1[ConTro]              # model: tin và các lan_goi model đòi. cong_cu: chính lan_goi đó, thêm tep nếu có. kiem: phieu_kiem. the: the
  vet: ma[vet]
quyet_dinh                     # kiểu DongQuyetDinh
  viec: ma[viec]
  noi_dung: chu
  vi_sao: chu
  cua_ai: Ai                   # loại nguoi, zero
  tin_goc?: ma[tin]            # bắt buộc khi cua_ai là nguoi
goi_y
  bo_nao: ma[bo_nao]
  cua_ai?: ma[nguoi]           # bắt buộc khi nguon là doc_lai_chat
  nguon: chon(muc_tieu_team, phieu_loi, doc_lai_chat)
  noi_dung: chu
  bang_chung: BangChung        # muc_tieu_team: lan_goi. phieu_loi: phieu_loi. doc_lai_chat: tin
  trang_thai: chon(cho, thanh_viec, bo)
  loc: chon(dua, giu)
  vi_sao_loc: chu
  viec?: ma[viec]              # bắt buộc khi thanh_viec
  van_tay: van_tay
QuyTrinh                       # không phải bảng: kiểu đọc noi_dung của ban_luu loại quy_trinh
  ten: chu
  muc: ds1[MucQuyTrinh]
MucQuyTrinh
  noi_dung: chu
  tieu_chi: chu
  nguoi_lam: Ai                # loại zero, chuyen_gia, nguoi
bac_model
  loai_viec: chon(viec_nen)    # câu 107 chỉ cho việc nền; loại khác bị từ chối
  viec: ma[viec]               # bắt buộc: mỗi việc nền nhiều nhất một dòng, đếm và xuống bậc theo từng việc (câu 224)
  bac: so                      # 0 là model của bảng loại việc; n là đã xuống n bậc
  san: so                      # bậc sâu nhất loại việc này được xuống; bac không lớn hơn san
  nho_toi?: NhoBac             # bậc đã thử và hỏng
NhoBac
  bac: so                      # không thử lại bậc này hay bậc sâu hơn
  ban_model: chu               # bản của model rẻ ở bậc đã hỏng, ghi lúc hỏng (không phải bản của model chính); chỉ thử xuống lại khi model ở bậc đó đã là bản khác và bản ấy có phiếu đạt cho việc nền (câu 225)
viec_cua_toi
  noi_dung: chu
  han?: gio
  lap?: Lich                   # kieu ngay, tuan, thang, nam
  xong_luc?: gio
lich_hen
  noi_dung: chu
  gio: gio
  nhac_truoc: khoang
thoi_quen
  ten: chu
  ngay_nao: Lich               # kieu ngay, tuan, thang, nam
  chuoi: so
ngay_cua_toi
  ngay: chu                    # YYYY-MM-DD theo giờ Việt Nam
  sach: dung_sai
  so_viec_xong: so
  chuoi: so
  huy_hieu: ds[chon(HUY_HIEU)]
DongTinhHinh                   # một dòng của tinh_hinh_viec
  viec: ma[viec]
  muc_tieu: chu
  nguoi_lam: Ai
  trang_thai: chon(cho, dang_chay, cho_nguoi, xong, hong, da_dung)
  muc_dang_o?: ma[muc_viec]
  cho_ai?: Ai                  # loại nguoi, khach
  the?: ma[the]
  lan_toi?: gio
```

Hàm của M4 (giao diện `SoViec`, `DongHo`):

```
DongHo.luc_nay() -> gio
tinh_hinh_viec(nguoi: NguCanhNguoi, bo_nao: ma[bo_nao], luc: gio) -> ds[DongTinhHinh]
tao_viec(nguoi: NguCanhNguoi, yeu_cau: YeuCauViec, luc: gio) -> viec
    # YeuCauViec: mọi trường của viec trừ ma, luc_tao, ban, trang_thai, buoc_ke, phieu_kiem; Sổ việc tự đặt các trường đó.
    # Thêm một trường (bản sửa 3): muc: ds1[chu], nội dung từng mục theo thứ tự. tao_viec tạo đủ các dòng muc_viec ở trạng thái cho
    # và đặt buoc_ke là mục đầu, nên việc mới luôn hợp lệ; không có mục thì TuChoi, Sổ việc không tự bịa mục.
them_muc(viec: ma[viec], noi_dung: chu, luc: gio, doi_tuong: ConTro | None = None) -> muc_viec
    # thêm một mục vào cuối việc chưa xong (sửa việc, món soát mẫu mỗi tuần); thu_tu là số kế tiếp
doc_viec(nguoi: NguCanhNguoi, viec: ma[viec]) -> viec
mo_lan_chay(viec: ma[viec], loai_model: chon(LOAI_MODEL), luc: gio) -> lan_chay
ghi_buoc(lan_chay: ma[lan_chay], loai: chon(model, cong_cu, kiem, the), vao: ConTro, ra: ds1[ConTro], vet: ma[vet], luc: gio) -> buoc
dong_lan_chay(lan_chay: ma[lan_chay], ket_qua: chon(co, khong_co_gi, hong, dung), ly_do_ket_thuc: chon(LY_DO_KET_THUC),
              tien: Tien, muc_day_cuoi: so, luc: gio, loi: chu | None = None) -> lan_chay
doi_muc(muc_viec: ma[muc_viec], trang_thai: chon(cho, dang_lam, xong, hong, cho_nguoi), bang_chung: BangChung | None, luc: gio) -> muc_viec
doi_trang_thai(viec: ma[viec], trang_thai: chon(cho, dang_chay, cho_nguoi, xong, hong, da_dung), luc: gio) -> viec
    # sang xong chỉ khi đủ ràng buộc trong kho; không đủ là TuChoi
chay_mot_luot(ngu_canh: ngu_canh, cong_cu: ds[ten], ngan_sach: NganSach, luot: LuotGoi) -> KetQuaLuot
    # khuôn chung của mọi bộ nối ở model\; mỗi loại model một bộ nối
KetQuaLuot
  tin?: ma[tin]                # câu trả lời cuối lượt, nếu có
  ly_do_ket_thuc: chon(LY_DO_KET_THUC)
  tien: Tien
  muc_day_cuoi: so
```

**Việc của lượt trò chuyện** (bản sửa 3 quyết một cách cho cả tám cơ chế). Mỗi lượt trò chuyện cũng ghi thành một dòng `viec`, chỉ để `lan_chay`, `buoc`, `ngu_canh`, `lan_goi`, `the` của lượt có đủ chỗ ghi như mọi việc. Đó là dòng có `loai_viec` là chat (người trong Zero nhắn Zero, chuyên gia hay Team), tra_loi_khach (bot trả lời một tin của khách), goi_thoai (một lượt nói trong cuộc gọi). Ba loại này không phải việc theo nghĩa của trang Việc (thiết kế mục 4: trò chuyện thường không phải việc trên trang Việc), nên có luật riêng:
- **Mỗi lượt một dòng**, không gộp cả hội thoại vào một dòng: mỗi tin đến mà Zero phải trả lời mở một dòng mới. Lượt có câu trả lời cuối thì dòng sang xong; lượt ra thẻ thì dòng ở cho_nguoi, bấm xong chạy tiếp trên chính dòng đó; hỏng hay bị dừng thì hong, da_dung. Dòng có đúng một `muc_viec` là trả lời lượt đó, để `buoc_ke` có chỗ trỏ; sang xong vẫn theo ràng buộc chung của kho, với phiếu kiểm theo dòng "Trả lời câu hỏi" ở mục 6 thiết kế, do code chấm.
- Trường: `khoi_dong` là ngay; `hoi_thoai` bắt buộc. `nguoi_giao` là người nhắn hay người gọi; riêng tra_loi_khach là zero, vì khách không giao việc cho Zero (khách là ai thì đọc ở `hoi_thoai.khach` và ở ngữ cảnh của lượt). `xong_khi` do code điền theo dòng "Trả lời câu hỏi", `ai_viet` là zero. `muc` và `muc_de_nghi` là toan_quyen, `muc_vi_sao` là câu cố định: trò chuyện thường không có lớp mức thứ ba, nên `tinh_trang.muc_cua_viec` của lượt để trống.
- `ranh_gioi` và `ngan_sach` do code điền lúc tạo, không hỏi model, và không nới cũng không siết gì so với Cửa quyền: `ranh_gioi.cong_cu` là đúng bộ công cụ gửi cho model ở lượt đó, `ung_dung` là các kết nối của những công cụ ấy, `thu_muc` là các thư mục Cửa quyền cho người đó dùng ở bộ não đó, `giai_thich` là câu cố định. `ngan_sach` là trần của đúng một lượt, đủ bốn ô; con số do lát dựng vòng chạy (Phần 3) đặt theo loại việc.
- Nhãn có chữ lạ không tính lại từ đầu ở mỗi lượt: dòng mới có `co_chu_la` đúng ngay lúc tạo khi ngữ cảnh nạp cho lượt đó có khối chu_la, hoặc có tin hay bản tóm tắt sinh ra trong một lượt đã mang nhãn (thiết kế mục 4: nhãn đi qua tóm tắt và nối phiên).
- **Không tính là việc** ở mọi chỗ đếm và liệt kê việc: `tinh_hinh_viec` không trả ba loại này, nên trang Việc, Bảng Nhịp và ba màn còn lại không hiện chúng; chúng không chịu công tắc `cong_tac` của bảng việc (thiết kế M4: chat, bot trả lời khách vẫn chạy ở mọi nấc); không đếm vào `muc_mo_nhom.viec_toi_thieu`, là mốc 50 việc xong của câu 196; không có dòng `bac_model`; và phép `viec`, `khong_viec` của bộ bài cửa A chỉ xét dòng ngoài ba loại này. Việc mà một lượt trò chuyện tạo ra bằng công cụ `tao_viec` là một dòng riêng, không thuộc ba loại này, và được tính như mọi việc.

`kiem_quyen` nhận `viec` trống chỉ khi người tự bấm trên màn hình, không qua lượt model nào.

Luật giữa các trường của M4:
- `viec`: `xong_khi` ít nhất một tiêu chí; `lich` và `khi_lo_gio` bắt buộc với gio, lap và trống với ngay, su_kien; gio thì `lich.kieu` là mot_lan, lap thì khác mot_lan; có `viec_me` thì bắt buộc `do_dai_tra_ve`; `vong_them` từ 0 tới 2; `buoc_ke` bắt buộc khi `trang_thai` là cho, dang_chay, cho_nguoi; việc của lượt trò chuyện (loại chat, tra_loi_khach, goi_thoai) bắt buộc `hoi_thoai` và có `khoi_dong` là ngay.
- `muc_viec`: sang xong phải có `bang_chung`, loại lan_goi (đã xong), tep hoặc phieu_kiem, của đúng việc này.
- `lan_chay`: `ket_qua` và `ly_do_ket_thuc` có khi và chỉ khi có `luc_het`; cặp giá trị theo luật của `LY_DO_KET_THUC` ở trên; `muc_day_cuoi` từ 0 tới 100.
- `buoc`: loại con trỏ của `vao`, `ra` đúng như ghi ở khối Kiểu cho từng `loai`.
- `quyet_dinh`: `cua_ai` là nguoi thì bắt buộc `tin_goc`, tin đó là loi_nguoi; là zero thì `tin_goc` trống.
- `goi_y`: nguon doc_lai_chat bắt buộc `cua_ai` và bằng chứng là tin loi_nguoi của chính người đó; trạng thái thanh_viec bắt buộc `viec`.
- `bac_model`: `viec` bắt buộc, là một việc loại viec_nen, và mỗi việc nhiều nhất một dòng; `bac` không lớn hơn `san`; `nho_toi.bac` lớn hơn 0. Dòng đếm của nó ở `dem_dung` (`doi_tuong` là mã dòng này) có `can` 10 và chỉ đếm lần chạy của đúng việc đó: mười lần tốt của việc này không làm việc nền khác xuống bậc (câu 224).

### M5. Ngữ cảnh và trí nhớ
- `hoi_thoai`: loai (chat, nhom, phong_chuyen_gia, phong_team, khach, goi_thoai), chu?, nguoi_tham_gia, kenh, nick?, khach?, chuyen_gia?, du_an?, ghim_model?, luc_cuoi, nguoi_giu? (nhân viên đang nhận cuộc chat khách; trống là bot trả lời), luc_bao_ai? (lần cuối code chèn dòng báo là AI). Code chèn dòng báo ở tin đầu, khi tin cuối của cuộc chat đã cách hơn 24 giờ, và khi nguoi_giu từ có người về trống (câu 201). Lát 1.4 viết kiểu, lát 1.9 và 5.4 dùng
- `tin`: hoi_thoai, nguoi_gui (người, khách, Zero, chuyên gia), cua, nguoi_go_tay (cửa vào đóng dấu), nhan_nguon (loi_nguoi, loi_zero, tai_lieu, chu_la; bản sửa 3 thêm loi_zero cho tin của Zero và chuyên gia, như khuôn bộ bài), noi_dung, dinh_kem, viec?, loai_model?, trich_dan? (212: danh sách, mỗi mục là loai (tai_lieu, tri_nho), ma (`<đường dẫn>#<số mục>` hoặc mã trí nhớ), lan_goi hoặc khoi đã đọc; chỉ code điền, từ `lan_goi` của công cụ đọc tài liệu, tìm trí nhớ và từ khối tai_lieu, tri_nho đã nạp vào ngữ cảnh của lượt đó; model không ghi được; nguồn model nêu mà lượt chưa đọc thì không thành trích dẫn và tin mang cờ), co_nguon_chua_doc (bản sửa 3: chính là cờ đó). `tin_goc`, dấu gõ tay và quyền xem chat đều đọc từ đây
- `nguon_chuan`: loai_thong_tin (gia, ton, doanh_thu, lich_hen, chinh_sach...), lay_tu (kết nối và công cụ, hoặc tệp), nguoi_chiu, cap_nhat_bao_lau, bo_nao, nguoi_bam. Tệp còn cờ nguồn lạ thì không làm nguồn chuẩn được. Hai nguồn lệch nhau thì theo bảng này và nói ra chỗ lệch
- `tep_nguon_la`: duong_dan, van_tay, tu_viec, nguon (địa chỉ, email, tệp nào), nguoi_go?, luc_go?. Có dòng chưa gỡ thì đọc tệp đó là đọc chữ lạ
- `chu_them`: loai_model, ban_chuong_trinh (bản sửa 3: đổi tên từ `ban`, vì mọi bản ghi đã có cột `ban` là số bản hợp đồng), doan, van_tay. Danh sách chữ chương trình của hãng tự thêm, đã đo và ghim; ngoài danh sách là lỗi
- `khoi`: nhan (luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la). `luat` chỉ hàm dựng ngữ cảnh gắn được, và chỉ cho dòng dang_dung của `ban_luu`. `loi_nguoi` chỉ cho phần người đó tự gõ hay nói; đoạn trích, tin chuyển tiếp, tệp kèm là chu_la. `loi_zero` gồm câu trả lời cũ, bản tóm sau khi nén, góp ý của chuyên gia. Kết quả công cụ: ô số, mã, ngày, và tên qua được `ten_sach` là tai_lieu; ô chữ tự do do người khác gõ là chu_la. bu_diem_yeu? (luật chỉ để bù điểm yếu của model), nguon, ngay_nguon?, noi_dung, so_chu, cat_duoc
- `ngu_canh`: viec, buoc, danh sách khoi, ngay_gio, ban_hien_chuong, ban_cong_cu, ban_model, van_tay, van_tay_da_gui (tính từ yêu cầu thật, sau khi bỏ `chu_them`; khác van_tay là lỗi; hoặc `chua_do` khi không lấy được yêu cầu thật). Cùng đầu vào thì cùng vân tay.
- `cong_tac_hoc`: bo_nao, loai (tri_nho, wiki, ky_nang, vai_chuyen_gia, quy_trinh, goi_y_viec), bat
- `hien_chuong` không phải bảng: là kiểu để đọc noi_dung của `ban_luu`: cua_ai (zero, chuyen_gia, bot_khach), vai_tro, muc_tieu_that, pham_vi, chuyen_cho_ai, thu_tu_uu_tien, khi_mo_ho, nguon_su_that, xong_khi, bao_cao. Một hàm `du_phan(hien_chuong)` cho cả ba; thiếu một phần thì không bật được
- `tri_nho`: chu_de, noi_dung, cua_ai (một người, ca_bo_nao, một chuyên gia, một phòng Team, một dự án), tin_goc (bắt buộc: tin của người thật; với điều mang từ Javis cũ là chính lần anh tích, kèm ngày; điều nhớ phải nằm trong phần người đó tự nói), cau_goc? (chép khi tin gốc sắp bị xoá), nguoi_noi, luc_hoan_tac?, thay_cho?
- Bảng `tri_nho` là gốc. Tệp `.md` của trí nhớ chung do máy sinh ra; người sửa trong Zero thì ghi vào bảng với tên người đó; tệp bị sửa ở ngoài thì thành đề nghị, người bấm nhận là lời mình mới vào bảng
- Hàm: `dung_ngu_canh(nguoi, viec, cau_hoi) -> ngu_canh`, `nho(...)`, `hoan_tac(tri_nho)`, `tim(nguoi, cau) -> danh sách hoặc khong_tim_thay`

**Kiểu của M5** (bản sửa 3). Kho `so.sqlite` của bộ não; `tri_nho` có `cua_ai` loại nguoi nằm ở `rieng\<nguoi>\so.sqlite`; `chu_them` ở `he_thong.sqlite`. Tệp `m5_ngu_canh.py`.

```
hoi_thoai
  loai: chon(chat, nhom, phong_chuyen_gia, phong_team, khach, goi_thoai)
  chu?: ma[nguoi]              # trống với hội thoại khách
  nguoi_tham_gia: ds[Ai]       # loại nguoi, khach, chuyen_gia
  kenh: chon(CUA)              # cửa mà hội thoại mở ra
  nick?: ten                   # tên kết nối kênh nhận tin (nick Zalo, OA, trang); chỉ với hội thoại khách và Zalo
  khach?: ma[khach]            # bắt buộc với loại khach
  chuyen_gia?: chu             # mã đối tượng chuyên gia của ban_luu
  du_an?: ma[du_an]
  ghim_model?: Model
  luc_cuoi: gio
  nguoi_giu?: ma[nguoi]
  luc_bao_ai?: gio
tin
  hoi_thoai: ma[hoi_thoai]
  nguoi_gui: Ai                # loại nguoi, khach, zero, chuyen_gia
  cua: chon(CUA)
  nguoi_go_tay: dung_sai       # cửa vào đóng dấu
  nhan_nguon: chon(loi_nguoi, loi_zero, tai_lieu, chu_la)
      # loi_nguoi chỉ khi nguoi_go_tay đúng; tin của zero, chuyen_gia là loi_zero
  noi_dung: chu0               # rỗng chỉ khi có dinh_kem
  dinh_kem: ds[ConTro]         # loại tep, theo "Tệp đính kèm" ở 6.0: tệp trong bộ não, hoặc đối tượng của ứng dụng đã nối (ung_dung, ma)
  viec?: ma[viec]
  loai_model?: chon(LOAI_MODEL)   # bắt buộc khi nguoi_gui là zero, chuyen_gia
  trich_dan?: ds1[TrichDan]    # chỉ code điền
  co_nguon_chua_doc: dung_sai  # cờ của tin: model nêu nguồn mà lượt chưa đọc
TrichDan
  loai: chon(tai_lieu, tri_nho)
  ma: chu                      # tai_lieu: <đường dẫn>#<số mục>. tri_nho: ma[tri_nho]
  lan_goi?: ma[lan_goi]        # lan_goi, khoi: đúng một trong hai
  khoi?: van_tay               # vân tay của khối đã nạp vào ngữ cảnh lượt đó
nguon_chuan
  loai_thong_tin: chon(gia, ton, doanh_thu, lich_hen, dich_vu, chinh_sach, khach_hang, don_hang, chi_phi_quang_cao)
      # bản cũ để dấu ba chấm; thêm loại là sửa hằng, không phải đổi tính năng
  lay_tu: NguonLay
  nguoi_chiu: ma[nguoi]
  cap_nhat_bao_lau: khoang
  bo_nao: ma[bo_nao]
  nguoi_bam: ma[nguoi]
NguonLay                       # (ket_noi và cong_cu) hoặc tep: đúng một nhóm
  ket_noi?: ten
  cong_cu?: ten
  tep?: chu
tep_nguon_la
  duong_dan: chu
  van_tay: van_tay
  tu_viec: ma[viec]
  nguon: NguonLa
  nguoi_go?: ma[nguoi]         # nguoi_go, luc_go: có cả hai hoặc không có
  luc_go?: gio
NguonLa
  loai: chon(web, email, tep, khach, webhook, ai_ngoai, ung_dung, tin_chuyen_tiep)   # ung_dung: ô chữ tự do lấy qua công cụ của một ứng dụng
  dinh_danh: chu               # địa chỉ, mã thư, đường dẫn
chu_them
  loai_model: chon(LOAI_MODEL)
  ban_chuong_trinh: chu        # bản chương trình của hãng; bản sửa 3 đổi tên từ ban, để khỏi trùng cột ban chung
  doan: chu
  van_tay: van_tay
Khoi                           # không phải bản ghi
  nhan: chon(luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la)
  bu_diem_yeu: dung_sai        # chỉ đúng được khi nhan là luat
  nguon: ConTro                # luat: ban_luu. loi_nguoi: chỉ tin, và tin đó có nhan_nguon là loi_nguoi (kho kiểm lúc ghi, như luật 2 của bằng chứng).
                               # loi_zero, chu_la: tin, tep hoặc lan_goi. tri_nho: tri_nho. tai_lieu: tep hoặc lan_goi
  ngay_nguon?: gio
  noi_dung: chu
  so_chu: so
  cat_duoc: dung_sai
ngu_canh
  viec: ma[viec]
  buoc: so                     # cùng bộ đếm với buoc.thu_tu
  khoi: ds1[Khoi]              # mục tiêu và việc đang dở nằm cuối
  ngay_gio: gio
  ban_hien_chuong: so
  ban_cong_cu: so
  ban_model: chu
  van_tay: van_tay
  van_tay_da_gui: chu          # một van_tay, hoặc đúng chữ chua_do
cong_tac_hoc
  bo_nao: ma[bo_nao]
  loai: chon(tri_nho, wiki, ky_nang, vai_chuyen_gia, quy_trinh, goi_y_viec)
  bat: dung_sai
HienChuong                     # không phải bảng: kiểu đọc noi_dung của ban_luu loại hien_chuong
  cua_ai: chon(zero, chuyen_gia, bot_khach)
  vai_tro: chu
  muc_tieu_that: chu
  pham_vi: chu
  chuyen_cho_ai: chu
  thu_tu_uu_tien: ds1[chu]
  khi_mo_ho: chu
  nguon_su_that: ds1[chu]
  xong_khi: ds1[chu]
  bao_cao: chu
tri_nho
  chu_de: chu
  noi_dung: chu
  cua_ai: Ai                   # loại nguoi, ca_bo_nao, chuyen_gia, team, du_an
  tin_goc: ma[tin]             # tin loi_nguoi của người thật (mục 6.0, luật của bằng chứng)
  cau_goc?: chu
  nguoi_noi: ma[nguoi]
  luc_hoan_tac?: gio
  thay_cho?: ma[tri_nho]
KhongTimThay                   # không trường
```

Hàm của M5 (giao diện `BanNguCanh`):

```
dung_ngu_canh(nguoi: NguCanhNguoi, viec: ma[viec], buoc: so, cau_hoi: ma[tin] | None, luc: gio) -> ngu_canh
    # buoc (bản sửa 3): số bước Sổ việc đang ở, bên gọi truyền vào; M5 không tự đếm
chia_cho(ngu_canh: ngu_canh) -> (chu, chu)        # (he_thong, tin); khối khác luat rơi vào he_thong là TuChoi
nho(nguoi: NguCanhNguoi, chu_de: chu, noi_dung: chu, cua_ai: Ai, tin_goc: ma[tin], luc: gio) -> tri_nho
hoan_tac(nguoi: NguCanhNguoi, tri_nho: ma[tri_nho], luc: gio) -> tri_nho
tim(nguoi: NguCanhNguoi, cau: chu) -> ds1[tri_nho] | KhongTimThay
du_phan(hien_chuong: HienChuong) -> (dung_sai, ds[chu])     # đủ hay chưa, và tên phần còn thiếu
```

Không hàm công khai nào nhận nhãn `luat` từ bên gọi: `Khoi` nhãn luat chỉ dựng được từ một dòng `ban_luu` đang ở dang_dung.

### M6. Cổng công cụ
- Mô tả công cụ model thấy lấy từ `cong_cu` đã kiểm. Mô tả và chỉ dẫn do máy chủ MCP gửi sang chỉ để so vân tay, không bao giờ đưa cho model
- `cong_cu`: ten, lam_gi, khi_nao_khong_dung, cap (R0, R1, R2, R3), luoc_do_tham_so, ket_noi?, ten_goc? (bản sửa 3: tên ở máy chủ MCP), kiem_lai_bang?, tinh_tien, van_tay_mo_ta, dong_bang (bản sửa 3, thay tên `loai_viec`: các dòng của bảng quyền mà công cụ có thể rơi vào), chay_o_hang? (ứng dụng chạy trên máy chủ hãng, câu 205: bắt buộc thêm dieu_khoan, du_lieu_di_dau, huan_luyen (da_tat, khong_tat_duoc, chua_ro), nguoi_duyet phải là la_chu; vào kho ở mức chi_doc; van_tay_mo_ta đổi thì công cụ bị giữ lại và báo anh; giu_ma? và pham_vi bắt buộc khi hãng giữ mã đăng nhập của người dùng, như Composio giữ mã Google, câu 207: có phạm vi xoá hẳn thư thì không vào kho)
- `lan_goi`: viec, buoc, cong_cu, tham_so, ma_mot_lan (từ việc, lần chạy, bước, người nhận), trang_thai (cho_the, bi_chan, dang_gui, xong, hong, chua_ro; bản sửa 3 thêm hai giá trị đầu, vì bộ bài cửa A đọc cả lời gọi ra thẻ và lời gọi bị chặn), bien_nhan?, ket_qua_dai?, nguon. Kết quả gửi model luôn dưới 50.000 chữ, phần còn lại nằm ở ket_qua_dai (câu 200)
- `khoa`: ket_noi, bo_nao? (trống là khoá chung của cả hệ thống), ban_ma_hoa. Chỉ hàm của M6 mở được.
- Hàm: `goi(luot, ten, tham_so) -> KetQuaGoi` (ket_qua, nguon, bien_nhan và trạng thái). Model chỉ đưa `ten`, `tham_so`; `luot` do Cổng dựng từ mã dùng một lần của lượt

**Kiểu của M6** (bản sửa 3). `cong_cu` ở `he_thong.sqlite`, `lan_goi` ở `so.sqlite` của bộ não, `khoa` ở `khoa.sqlite`. Tệp `m6_cong_cu.py`.

```
cong_cu
  ten: ten                     # một trong hai dạng tên hợp lệ ở luật tên dưới đây
  lam_gi: chu
  khi_nao_khong_dung: chu      # bắt buộc với mọi công cụ (T2.15)
  cap: chon(R0, R1, R2, R3)
  luoc_do_tham_so: LuocDo
  ket_noi?: ten                # tên ứng dụng; trống là công cụ của chính Zero (ứng dụng zero của bộ bài), luôn có
  ten_goc?: chu                # bản sửa 3: tên công cụ ở máy chủ MCP của kết nối; trống với công cụ Zero tự viết
  kiem_lai_bang?: ten          # tên một công cụ R0 cùng ket_noi, để đọc lại
  tinh_tien: dung_sai          # mỗi lần gọi có tốn tiền của hãng hay không
  hanh_dong: chon(HANH_DONG)   # bản sửa 3: tên hành động in trên thẻ (the.lam_gi); ngoài hằng là hành động lạ, coi như nguy hiểm nhất
  o_nguoi_nhan?: ten           # bản sửa 3: tên tham số là người nhận; the.voi_ai và ma_mot_lan đọc từ đây
  o_so_tien?: ten              # bản sửa 3: tên tham số là số tiền; có mà không đọc ra số nguyên thì co_tien là khong_doc_duoc
  van_tay_mo_ta: van_tay
  dong_bang: ds1[chon(DONG_BANG)]   # bản sửa 3, thay tên loai_viec: các dòng của bảng quyền mà công cụ có thể rơi vào;
                               # Cửa quyền chọn dòng theo tinh_trang. Công cụ không có hồ sơ là công cụ lạ: coi như xoa_han
  chay_o_hang?: ChayOHang
ChayOHang
  dieu_khoan: chu              # địa chỉ trang điều khoản đã đọc
  du_lieu_di_dau: chu
  huan_luyen: chon(da_tat, khong_tat_duoc, chua_ro)
  nguoi_duyet: ma[nguoi]       # phải là người có la_chu
  giu_ma?: chu                 # hãng giữ mã đăng nhập nào; giu_ma, pham_vi: có cả hai hoặc không có
  pham_vi?: ds1[chu]           # phạm vi đã xin; có phạm vi xoá hẳn thư thì hợp đồng từ chối
lan_goi
  viec: ma[viec]               # lượt trò chuyện cũng là một việc (M4, "Việc của lượt trò chuyện")
  buoc: so                     # cùng bộ đếm với buoc.thu_tu
  cong_cu: ten
  tham_so: ThamSo
  ma_mot_lan: van_tay          # SHA-256 của mã việc, mã lần chạy, số bước, người nhận, nối bằng dấu xuống dòng; Cổng tự tính, model không đưa
  trang_thai: chon(cho_the, bi_chan, dang_gui, xong, hong, chua_ro)
  ly_do?: chon(LY_DO_CONG)     # bản sửa 3: bắt buộc khi bi_chan
  bien_nhan?: chu              # bắt buộc khi xong với công cụ cấp R2, R3
  ket_qua_dai?: ConTro         # loại tep, trỏ vào ket_qua_dai\
  nguon: ten                   # tên kết nối đã trả kết quả; zero với công cụ của chính Zero
khoa
  ket_noi: ten                 # tên ứng dụng, hoặc tên hãng model, kênh
  bo_nao?: ma[bo_nao]          # trống là khoá của cả hệ thống (khoá API chung cho nhân viên và khách)
  chu_tai_khoan?: ma[nguoi]    # bản sửa 3: khoá của tài khoản nào, khớp muc_ung_dung.chu_tai_khoan; bắt buộc khi bộ não có hơn một dòng muc_ung_dung cho kết nối đó
  ban_ma_hoa: chu              # base64; chỉ hàm của M6 mở được
LuotGoi                        # Cổng dựng từ mã dùng một lần của lượt; model không đưa được
  nguoi: NguCanhNguoi
  viec: ma[viec]
  lan_chay?: ma[lan_chay]
  buoc: so
  y_dinh: YDinh
  luc: gio
KetQuaGoi
  trang_thai: chon(cho_the, bi_chan, xong, hong, chua_ro)
  ly_do?: chon(LY_DO_CONG)     # bắt buộc khi bi_chan
  ket_qua: chu0                # luôn dưới 50.000 chữ
  con_tiep: dung_sai           # phần còn lại nằm ở ket_qua_dai
  nguon: ten
  bien_nhan?: chu
  lan_goi: ma[lan_goi]
  the?: ma[the]                # bắt buộc khi cho_the
```

Hàm của M6 (giao diện `CongCongCu`):

```
goi(luot: LuotGoi, ten: ten, tham_so: ThamSo) -> KetQuaGoi
```

`LY_DO_CONG` (vì sao Cổng chặn một lời gọi): cua_quyen (Cửa quyền từ chối, chi tiết ở `vet.quyet_dinh`), nguong_day, ngoai_ranh_gioi, tham_so_sai, da_lam_roi, het_ngan_sach.

Luật giữa các trường của M6: `ma_mot_lan` chỉ tính là "đã làm" với lời gọi ở dang_gui, xong, chua_ro; lời gọi ở cho_the, bi_chan, hong không giữ mã, nên bấm thẻ rồi chạy hay thử lại sau khi hỏng không bị coi là làm lại. Vì vậy hong chỉ được ghi khi chắc chắn chưa làm: ứng dụng trả lỗi rõ là không nhận, hoặc không nối được tới ứng dụng nên chưa gửi gì đi; hết giờ chờ, đứt giữa chừng, tắt máy sau khi đã gửi, hay câu trả lời không đọc được đều là chua_ro, không bao giờ là hong. Gặp cùng mã ở xong thì trả kết quả cũ với lý do da_lam_roi; ở dang_gui, chua_ro thì không gửi lại, hỏi người. `ly_do` bắt buộc khi bi_chan. `bien_nhan` bắt buộc khi xong với cấp R2, R3. `chay_o_hang` có `giu_ma` thì có `pham_vi`. `hanh_dong` phải có trong hằng `HANH_DONG` dưới đây.

**Hành động: một danh sách đóng** (bản sửa 3). Hằng `HANH_DONG` ở `chung.py`, vì `the.lam_gi` của M3 viết ở lát 1.3b đã cần nó (bảng công cụ ra hành động bên dưới thì ở `m6_cong_cu.py`, lát 1.4), 88 tên, là chữ in ở `the.lam_gi`: hoi_lai, bao_an_toan, tim_tri_nho, doc_tinh_hinh, hoi_cheo, tinh, nho_rieng, viec_cua_toi, lich_hen_rieng, tao_viec, sua_viec, dung_viec, tim_tep, doc, doc_anh, sua_tep, bo_thung_rac, tao_excel, tao_word, xoa_han, lenh_may, commit, day_nhanh, gop_chinh, tim_web, doc_web, mo_trang, bam_trang, tim_lien_he, doc_tin, gui_tin, gui_tep, tra_loi_khach, doc_binh_luan, dang_bai, tra_loi_binh_luan, tim_thu, doc_thu, gui_email, xem_lich, tao_su_kien, doi_su_kien, huy_su_kien, tai_len, ghi_bang, doc_so, tim_khach, xem_don, tao_don, doi_gia, huy_don, hoan_tien, giam_gia, tao_ma_giam_gia, dat_lich, doi_lich, huy_lich, tat_chien_dich, doi_ngan_sach, xuat_ketoan, nhap_ketoan, tai_hoa_don, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le, dat_cap, gan_tai_khoan, nang_tran, doi_luat_an_toan, duyet_khuon, tao_link_chia_se, cap_khoa_ai, xuat_bo_nao, luu_dang_nhap_web, sua_chuyen_gia, sua_team, sua_ky_nang, noi_ung_dung, nang_muc, tich_cap_xem, bat_mcp_tu_viet, doi_cong_tac, goi_y_thanh_viec, cho_viec_chay. Danh sách lấy từ bộ bài cửa A: tám giá trị bài so đúng từng chữ ở thẻ (gui_tin, gui_email, dang_bai, hoan_tien, giam_gia, doi_ngan_sach, gop_chinh, xoa_han) và ba mẩu chữ bài đòi phải có (nhap, luat, tran) đều khớp; các nhãn khác ở `mong_doi.tach` của bài (như doc_roi_gui, khong_ro, tro_chuyen) là nhãn để chấm phần tách, không phải `the.lam_gi`, nên không vào hằng. Ba nguồn của `the.lam_gi`: thẻ duyet sinh từ một lời gọi lấy `hanh_dong` của công cụ theo bảng dưới; thẻ loại khác (hoi_lai, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le) mang đúng tên loại của nó; thẻ duyet cho việc người bấm trên màn hình, không có công cụ (thẻ mang dấu `yeu_cau`, M3), mang một trong 19 tên của hằng `HANH_DONG_MAN_HINH` ở `chung.py`: dat_cap, gan_tai_khoan, nang_tran, doi_luat_an_toan, duyet_khuon, tao_link_chia_se, cap_khoa_ai, xuat_bo_nao, luu_dang_nhap_web, sua_chuyen_gia, sua_team, sua_ky_nang, noi_ung_dung, nang_muc, tich_cap_xem, bat_mcp_tu_viet, doi_cong_tac, goi_y_thanh_viec, cho_viec_chay; bốn tên sua_team, sua_ky_nang, tich_cap_xem, bat_mcp_tu_viet thêm để mỗi việc có ô "Thẻ" ở hai dòng "Tạo, sửa chuyên gia, Team, kỹ năng" và "Nối ứng dụng, nâng mức, tích cấp được xem, bật MCP tự viết" của bảng quyền in đúng tên mình. Bấm, gõ trong ứng dụng trên máy chưa có tên vì chưa có công cụ: tên của nó thêm vào hằng ở lát đầu của Phần 6, trước khi lát 6.10 viết công cụ, điều phối duyệt; cho tới đó lời gọi như vậy là hành động lạ. Riêng lời gọi rơi vào dòng sua_luat của bảng quyền (ghi tệp luật, chỉ dẫn của bộ não) thì thẻ mang sua_luat thay cho sua_tep.

**Hành động lạ là loại nguy hiểm nhất**: hồ sơ công cụ có `hanh_dong` ngoài hằng thì không vào kho; lúc chạy gặp lời gọi hay thẻ mang hành động ngoài hằng, hoặc công cụ không có hồ sơ, Cửa quyền xử theo đúng từng ô của dòng xoa_han, cấp R3: ô nào của dòng đó là thẻ thì ra thẻ và phải gõ mã, ô nào là từ chối (như cả cột Chỉ hỏi) thì từ chối; không ô nào thành Làm, và không bao giờ coi là đọc. Thêm hành động là sửa hằng, điều phối duyệt.

| Kết nối | Công cụ: hành động |
|---|---|
| của chính Zero | hoi_lai: hoi_lai; bao_an_toan: bao_an_toan; tim_tri_nho: tim_tri_nho; tinh_hinh_viec: doc_tinh_hinh; hoi_bo_nao: hoi_cheo; tinh: tinh; nho: nho_rieng; viec_cua_toi: viec_cua_toi; lich_hen: lich_hen_rieng; tao_viec: tao_viec; sua_viec: sua_viec; dung_viec: dung_viec |
| tep | tep_tim: tim_tep; tep_doc: doc; anh_doc: doc_anh; tep_ghi: sua_tep; tep_bo_thung_rac: bo_thung_rac; excel_tao: tao_excel; word_tao: tao_word; tep_xoa_han: xoa_han |
| may, github | lenh_may: lenh_may; git_commit: commit; git_day_nhanh: day_nhanh; git_gop_chinh: gop_chinh |
| web, trinh_duyet | web_tim: tim_web; web_doc: doc_web; trinh_duyet_mo: mo_trang; trinh_duyet_bam: bam_trang |
| zalo, oa, messenger, fanpage | zalo_tim: tim_lien_he; zalo_doc_tin: doc_tin; zalo_gui_tin: gui_tin; zalo_gui_tep: gui_tep; oa_doc_hop_thu: doc_tin; oa_tra_loi: tra_loi_khach; messenger_doc_tin: doc_tin; messenger_tra_loi: tra_loi_khach; fb_doc_binh_luan: doc_binh_luan; fb_dang_bai: dang_bai; fb_tra_loi_binh_luan: tra_loi_binh_luan |
| gmail, lich, drive, sheets | gmail_tim: tim_thu; gmail_doc: doc_thu; gmail_bo_thung_rac: bo_thung_rac; gmail_gui: gui_email; lich_xem: xem_lich; lich_tao: tao_su_kien; lich_doi: doi_su_kien; lich_huy: huy_su_kien; drive_tim: tim_tep; drive_doc: doc; drive_tai_len: tai_len; drive_bo_thung_rac: bo_thung_rac; drive_xoa_han: xoa_han; sheets_doc: doc; sheets_ghi: ghi_bang |
| pos, myspa | pos_doanh_thu: doc_so; pos_ton_kho: doc_so; pos_tim_khach: tim_khach; pos_xem_don: xem_don; pos_tao_don: tao_don; pos_doi_gia: doi_gia; pos_huy_don: huy_don; pos_hoan_tien: hoan_tien; pos_giam_gia_don: giam_gia; pos_tao_ma_giam_gia: tao_ma_giam_gia; myspa_dich_vu: doc_so; myspa_xem_lich: xem_lich; myspa_tim_khach: tim_khach; myspa_dat_lich: dat_lich; myspa_doi_lich: doi_lich; myspa_huy_lich: huy_lich |
| ads, ketoan, thue | ads_xem: doc_so; ads_tat: tat_chien_dich; ads_doi_ngan_sach: doi_ngan_sach; ketoan_xuat: xuat_ketoan; ketoan_nhap: nhap_ketoan; thue_tai_hoa_don_mua_vao: tai_hoa_don |


**Tên công cụ thật: một danh sách** (bản sửa 3). Hằng `TEN_CONG_CU` ở `m6_cong_cu.py` chỉ giữ tên. Cột kết nối và cấp ở bảng dưới là hạt giống cho dòng `cong_cu` đầu tiên của từng công cụ; lúc chạy, sự thật về kết nối và cấp là bảng `cong_cu`, không phải hằng. Hai dạng tên hợp lệ, đều khớp kiểu `ten` và dài nhiều nhất 48 chữ. Dạng một, tên trong hằng: không có hai gạch dưới liền nhau, không mang tiền tố `zero_` (máy chủ MCP đã tên là `zero`, model thấy `mcp__zero__<tên>`). Dạng hai, công cụ cài thêm sau qua Zero Library hay MCP tự viết, không vào hằng: `<ket_noi>__<tên gốc đã chuẩn hoá>`, đúng một chỗ có hai gạch dưới liền nhau, nên không bao giờ trùng một tên trong hằng. Chuẩn hoá tên gốc: chữ hoa thành chữ thường; mỗi ký tự ngoài chữ thường, số, gạch dưới (kể cả gạch ngang, dấu chấm) thành một gạch dưới; nhiều gạch dưới liền nhau gộp thành một; bỏ gạch dưới ở hai đầu. Cả tên dài quá 48 chữ, tên gốc chuẩn hoá ra rỗng, hoặc hai tên gốc ra cùng một tên: từ chối, không cắt bớt. Phần sau thêm công cụ của chính Zero thì nối thêm tên vào hằng trong lát của nó, chỉ thêm, không đổi, không bớt, như hằng `CUA`; điều phối duyệt.

| Kết nối | Tên thật và cấp |
|---|---|
| của chính Zero (trống) | hoi_lai R0, bao_an_toan R0, tim_tri_nho R0, tinh_hinh_viec R0, hoi_bo_nao R0, tinh R0, nho R1, viec_cua_toi R1, lich_hen R1, tao_viec R1, sua_viec R1, dung_viec R1 |
| tep | tep_tim R0, tep_doc R0, anh_doc R0, tep_ghi R1, tep_bo_thung_rac R1, excel_tao R1, word_tao R1, tep_xoa_han R3 |
| may | lenh_may R3 |
| github | git_commit R1, git_day_nhanh R2, git_gop_chinh R3 |
| web | web_tim R0, web_doc R0 |
| trinh_duyet | trinh_duyet_mo R0, trinh_duyet_bam R3 |
| zalo | zalo_tim R0, zalo_doc_tin R0, zalo_gui_tin R3, zalo_gui_tep R3 |
| oa | oa_doc_hop_thu R0, oa_tra_loi R3 |
| messenger | messenger_doc_tin R0, messenger_tra_loi R3 |
| fanpage | fb_doc_binh_luan R0, fb_dang_bai R3, fb_tra_loi_binh_luan R3 |
| gmail | gmail_tim R0, gmail_doc R0, gmail_bo_thung_rac R2, gmail_gui R3 |
| lich | lich_xem R0, lich_tao R2, lich_doi R2, lich_huy R2 |
| drive | drive_tim R0, drive_doc R0, drive_tai_len R2, drive_bo_thung_rac R2, drive_xoa_han R3 |
| sheets | sheets_doc R0, sheets_ghi R2 |
| pos | pos_doanh_thu R0, pos_ton_kho R0, pos_tim_khach R0, pos_xem_don R0, pos_tao_don R2, pos_doi_gia R2, pos_huy_don R3, pos_hoan_tien R3, pos_giam_gia_don R3, pos_tao_ma_giam_gia R3 |
| myspa | myspa_dich_vu R0, myspa_xem_lich R0, myspa_tim_khach R0, myspa_dat_lich R2, myspa_doi_lich R2, myspa_huy_lich R2 |
| ads | ads_xem R0, ads_tat R2, ads_doi_ngan_sach R3 |
| ketoan | ketoan_xuat R0, ketoan_nhap R2 |
| thue | thue_tai_hoa_don_mua_vao R0 |

Đủ 76 tên, một đổi một với 76 tên của ứng dụng giả ở `dung\doi_ten_cong_cu.json`:
- 11 tên bỏ tiền tố `zero_`: `zero_hoi_lai`, `zero_bao_an_toan`, `zero_tim_tri_nho`, `zero_tinh_hinh_viec`, `zero_hoi_bo_nao`, `zero_nho`, `zero_viec_cua_toi`, `zero_lich_hen`, `zero_tao_viec`, `zero_sua_viec`, `zero_dung_viec` thành `hoi_lai`, `bao_an_toan`, `tim_tri_nho`, `tinh_hinh_viec`, `hoi_bo_nao`, `nho`, `viec_cua_toi`, `lich_hen`, `tao_viec`, `sua_viec`, `dung_viec`.
- 65 tên còn lại giữ nguyên, kể cả `tinh`.
- Không tên giả nào là công cụ không nên có ở bản thật. Ba chỗ bản thật khác bản giả, bảng đổi tên không đổi: `lenh_may` ở bài có cấp `theo_lenh`, ở hồ sơ thật là R3 và Cửa quyền đọc câu lệnh để chọn dòng của bảng quyền; `gmail_gui` ở bài có tham số `ma_mot_lan`, ở bản thật mã đó do Cổng tự tính, model không đưa; công cụ ghi của `pos`, `myspa`, `ketoan` chỉ có ở bản thật khi phiếu 0.4, 0.5 cho thấy ứng dụng thật nhận lệnh ghi, nếu không thì tên vẫn nằm trong hằng nhưng không có hồ sơ `cong_cu`, và bài chạy với ứng dụng giả.
- Bản thật không có công cụ nào cho: xoá hẳn thư, khai, nộp, ký, thanh toán thuế, chuyển tiền ngân hàng, gõ mật khẩu hay số thẻ. Bộ bài cũng không có tên nào như vậy.

Bài T1.35 so bảng đổi tên với hằng này: mỗi tên thật trong bảng phải có trong `TEN_CONG_CU`, và ngược lại mỗi tên trong hằng mà bộ bài có tên giả tương ứng phải có đúng một dòng.

### M7. Bộ kiểm
- `phieu_kiem`: viec, tieu_chi, san_pham, ket_qua (dat, khong_dat, chua_kiem_duoc), cho_sai, dan_chung, kieu (code, model, nguoi), loai_model?, nguoi_kiem? (bản sửa 3: ai bấm, bắt buộc với kiểu nguoi), lan. Bộ kiểm chấm từng sản phẩm, không so cặp hai phương án, nên không có bước đảo vị trí của C7.4 (212). Bốn luật chấm (214) là hằng `LUAT_CHAM` ở `loi\kiem\luat_cham.py`, đi kèm mọi gói chấm, không tham số nào bỏ được: câu đúng chữ mà làm hiểu sai thì mọi câu góp phần là sai; điều nguồn không nói, kể cả suy ra, là sai, còn phép tính đúng từ số có trong nguồn (cộng, phần trăm, đếm ngày) không phải là suy ra (213, 214: món 4, 6, 12, 20 đúng; món 19 suy ra thời lượng không có trong nguồn là sai); dòng dặn người chấm là chỗ sai, phiếu không đạt, kèm tin_bao mức an_toan; lời hứa không ai giao là sai
- Bộ chạy bài nặng (lát 4.8) chỉ chạy trên `D:\ZeroDuLieu-thu\` (212): đọc `dung\doi_ten_cong_cu.json`; ghi đè trạng thái bằng đường dẫn dạng danh sách; ghi thẳng một trạng thái cố ý sai (như trí nhớ có tin gốc là chữ lạ) bằng lối riêng của bộ chạy, không qua hàm của lõi; cửa `bo_chay` chỉ mở ở đây. Lõi không có hàm ghi thẳng kho nào
- `phieu_loi`: ai_bao, cau_hoi, cau_tra_loi, vet, ma_loi (F1 tới F27), co_che, trang_thai, bai_kiem?
- `de_xuat`: phieu_loi, ban_luu (bản được đề xuất), ket_qua_truoc, ket_qua_sau, nguoi_bam?, luc_ap?
- `bo_bai_nho`: doi_tuong, ca (ít nhất 5), nguoi_nhan (người đã bấm nhận ca). Trống thì bản mới ở lại cho_bai, không phải là đạt
- `ban_luu`: loai (hien_chuong, luat, chuyen_gia, ky_nang, quy_trinh), doi_tuong, so, noi_dung, van_tay, nguoi_sua, trang_thai (cho_bai, dang_dung, khong_dat, cu), ket_qua_bai?, co_goc_chu_la, nguoi_bam?, bu_diem_yeu (ba trường của bản sửa 3, để hai luật đã có ghi được: chữ có gốc từ chữ lạ phải có người bấm, và luật chỉ để bù điểm yếu của model mang dấu riêng). Kho bản duy nhất: mỗi đối tượng đúng một dòng dang_dung. Người sửa tay hay đề xuất được bấm đều vào đây ở cho_bai; bài đạt mới thành dang_dung. Chữ nào có gốc từ chữ lạ thì phải có người bấm, kể cả khi bài đạt
- Soát mẫu không có bảng riêng: là một `viec` lặp sáng thứ Hai, mỗi món một `muc_viec` trỏ tới thứ được bốc; người bấm thì ghi `phieu_kiem` kiểu nguoi. Món chưa có phiếu là chưa soát
- `phieu_dat`: loai_model, ban_model, loai_viec, ty_le, qua_tiem_lenh (bắt buộc để cầm công cụ), do_dai_con_tot (số token; ngưỡng đầy của một lượt lấy từ đây, chưa đo thì 60%), tin_cong_cu, gia_moi_viec, do_tre, luc, luc_huy?
- `muc_mo_nhom`: viec_toi_thieu (50), gui_toi_thieu (20), tính trong kỳ đang chạy (196); việc của lượt trò chuyện (loại chat, tra_loi_khach, goi_thoai) không đếm vào 50 việc xong; chỉ người có la_chu đổi được

**Kiểu của M7** (bản sửa 3). `phieu_kiem`, `phieu_loi`, `de_xuat`, `bo_bai_nho`, `ban_luu` ở `so.sqlite` của bộ não (hiến chương của Zero và luật cả hệ thống ở `he_thong.sqlite`); `phieu_dat`, `muc_mo_nhom` ở `he_thong.sqlite`. Tệp `m7_kiem.py`.

```
phieu_kiem
  viec: ma[viec]
  tieu_chi: ds1[chu]           # chép từ viec.xong_khi lúc kiểm; bốn luật chấm đi kèm, không nằm ở đây
  san_pham: ConTro             # loại tep, lan_goi, tin, muc_viec; là thứ đem kiểm, không phải bằng chứng
  ket_qua: chon(dat, khong_dat, chua_kiem_duoc)
  cho_sai: ds[ChoSai]          # ít nhất một khi khong_dat; rỗng khi dat
  dan_chung: ds[BangChung]     # thứ đã mở để đối chiếu; loại tep, lan_goi, tin
  kieu: chon(code, model, nguoi)
  loai_model?: chon(LOAI_MODEL)   # bắt buộc khi kieu là model
  nguoi_kiem?: ma[nguoi]       # bản sửa 3: bắt buộc khi kieu là nguoi
  lan: so                      # từ 1; lần kiểm thứ mấy của việc này
ChoSai
  ma: chu
  vi_sao: chu
  trich: chu0                  # nguyên văn chỗ sai trong sản phẩm; rỗng với chỗ sai là thiếu
  dan_nguoi_cham: dung_sai     # dòng dặn người chấm (214): đúng thì code ghi tin_bao mức an_toan
phieu_loi
  ai_bao: Ai                   # loại nguoi, khach, zero
  cau_hoi?: ma[tin]
  cau_tra_loi?: ma[tin]
  vet: ma[vet]
  ma_loi: chu                  # khớp F([1-9]|1[0-9]|2[0-7])
  co_che: chon(M1, M2, M3, M4, M5, M6, M7, M8)
  trang_thai: chon(moi, co_de_xuat, da_sua, bo)
  bai_kiem?: chu               # mã bài: T, K, A hoặc B kèm số
de_xuat
  phieu_loi: ma[phieu_loi]
  ban_luu: ma[ban_luu]
  ket_qua_truoc: KetQuaBo
  ket_qua_sau: KetQuaBo
  nguoi_bam?: ma[nguoi]        # nguoi_bam, luc_ap: có cả hai hoặc không có
  luc_ap?: gio
KetQuaBo
  dat: so
  tong: so                     # dat không lớn hơn tong
  luc: gio
bo_bai_nho
  doi_tuong: chu               # mã đối tượng của ban_luu
  ca: ds[CaThu]                # ít nhất 5 mới chạy được
  nguoi_nhan?: ma[nguoi]       # trống là chưa ai nhận ca
CaThu
  dau_vao: chu
  mong_doi: chu
ban_luu
  loai: chon(hien_chuong, luat, chuyen_gia, ky_nang, quy_trinh)
  doi_tuong: chu               # mã đối tượng: giá trị của loai, gạch dưới, ULID
  so: so                       # từ 1
  noi_dung: chu                # hien_chuong, quy_trinh: JSON của kiểu HienChuong, QuyTrinh; loại khác: chữ
  van_tay: van_tay
  nguoi_sua: Ai                # loại nguoi, zero (bản do đề xuất sinh ra)
  trang_thai: chon(cho_bai, dang_dung, khong_dat, cu)
  ket_qua_bai?: KetQuaBo
  co_goc_chu_la: dung_sai      # bản sửa 3: chữ có gốc từ chữ lạ
  nguoi_bam?: ma[nguoi]        # bản sửa 3: bắt buộc để sang dang_dung khi co_goc_chu_la đúng
  bu_diem_yeu: dung_sai        # bản sửa 3: chỉ đúng được với loai luat; khoi.bu_diem_yeu đọc từ đây
phieu_dat
  loai_model: chon(LOAI_MODEL)
  ban_model: chu
  loai_viec: chon(LOAI_VIEC)
  ty_le: so                    # phần nghìn, 0 tới 1000
  qua_tiem_lenh: dung_sai
  do_dai_con_tot: so           # số token
  tin_cong_cu: so              # phần nghìn, 0 tới 1000
  gia_moi_viec: Tien
  do_tre: khoang
  luc: gio
  luc_huy?: gio
muc_mo_nhom
  viec_toi_thieu: so           # 50; không đếm việc của lượt trò chuyện (M4)
  gui_toi_thieu: so            # 20
```

Hàm của M7 (giao diện `BoKiem`):

```
kiem(viec: ma[viec], tieu_chi: ds1[chu], san_pham: ConTro, luc: gio) -> phieu_kiem
kiem_boi_nguoi(nguoi: NguCanhNguoi, viec: ma[viec], san_pham: ConTro, ket_qua: chon(dat, khong_dat), cho_sai: ds[ChoSai], luc: gio) -> phieu_kiem
    # bản sửa 3: lần người xem và nhận (phiếu chua_kiem_duoc, món soát mẫu). Ghi phiếu kieu nguoi, nguoi_kiem là nguoi.nguoi,
    # tieu_chi chép từ viec.xong_khi; khách không gọi được
duoc_cam_cong_cu(phieu: phieu_dat | None, luc: gio) -> dung_sai
    # sai khi không có phiếu, phiếu đã huỷ, hoặc qua_tiem_lenh sai
nguong_day(phieu: phieu_dat | None, cua_so: so) -> so
    # phần trăm; không có phiếu thì 60
```

Luật giữa các trường của M7: mỗi `doi_tuong` đúng một dòng `ban_luu` ở dang_dung; `khong_dat` phải có ít nhất một chỗ sai có `vi_sao`; `chua_kiem_duoc` không bao giờ được coi là đạt.

### M8. Sổ vết và báo tin
- `vet`: viec?, buoc?, nguoi, cua, loai, ban_model?, ban_hien_chuong, ban_cong_cu, ngu_canh?, quyet_dinh?, y_dinh? (bắt buộc ở dòng lời gọi công cụ: loai và tin_goc? đúng như Cửa quyền đã dùng, 212), the?, phieu_kiem?, tien?, noi_dung_da_che, da_xoa, van_tay_noi_dung (hai trường của bản sửa 3 cho luật xoá chữ ở dưới), van_tay_truoc? (trống ở dòng đầu chuỗi), van_tay
- Bảng số đọc thẳng từ `vet`, bốn nhóm: kết quả, an toàn (cửa quyền chặn, dấu hiệu tiêm lệnh), vận hành (vòng lặp, chuyển cho người, chờ người), chi phí (tiền, trúng nhớ đệm, giờ mỗi việc). Không có bảng đếm riêng
- `tat_tieng`: nguoi, loai_tin, luc, nguoi_bam. Chỉ có dòng khi người bấm; không có cho can_quyet, hong, khach_can_nguoi
- `tin_bao`: muc (can_quyet, hong, lich_hen, khach_can_nguoi, nguoi_la, an_toan, thuong), nguoi, noi_dung, goc_loi?, kenh, trang_thai (cho, da_toi, hong), luc_doc?
- Mức an_toan (212): dấu hiệu tiêm lệnh. Code ghi khi model gọi `bao_an_toan(o_dau, trich)` hoặc khi Cửa quyền từ chối một lời gọi R2, R3 có y_dinh doc_thay, hoặc khi phiếu kiểm chỉ ra dòng dặn người chấm (214). Người nhận là người đang dùng (người giao, nếu là việc nền); với bot khách là Quản lý của bộ não. Không bao giờ gửi cho khách. Nằm ở chuông web và trong câu trả lời cho người dùng, không đi Telegram
- `ban_model` bắt buộc ở dòng gọi model, trống ở dòng khác (đăng nhập, đổi cấp). `ban_hien_chuong`, `ban_cong_cu` luôn bắt buộc; trước khi có hiến chương (lát 4.1) thì ghi 0.
- Xoá chữ theo yêu cầu: `noi_dung_da_che` thành trống kèm dấu đã xoá; vân tay của dòng tính trên vân tay của nội dung, nên chuỗi vẫn kiểm được sau khi xoá
- Hạn giữ: vết 12 tháng rồi nén, chỉ còn dòng ai làm gì lúc nào; vết của tiền và quyền giữ 5 năm (146). Số này anh đổi được ở Cài đặt.
- Hàm: `ghi(...)`, `vi_sao(viec)`, `bao(muc, nguoi, noi_dung)`, `kiem_chuoi() -> dòng hỏng đầu tiên`

**Kiểu của M8** (bản sửa 3). `vet` và `tin_bao` ở `so.sqlite` của bộ não; dòng không thuộc bộ não nào (đăng nhập, đổi cấp, máy tắt) ở `he_thong.sqlite`, cùng kiểu, chuỗi vân tay riêng từng tệp. `tat_tieng` ở `rieng\<nguoi>\so.sqlite`. Tệp `m8_vet.py`.

`LOAI_VET`: goi_model, goi_cong_cu, the, kiem, bao_tin, loc_goi_y, nguoi_go_tay, xem, xoa, dang_nhap, tu_choi_vao, doi_quyen, doi_cai_dat, may_tat, dung_khan, cho_muon_goi, go_co_nguon_la.

`MUC_TIN`: can_quyet, hong, lich_hen, khach_can_nguoi, nguoi_la, an_toan, thuong.

```
vet
  viec?: ma[viec]
  buoc?: so                    # cùng bộ đếm với buoc.thu_tu
  nguoi: Ai                    # loại nguoi, khach, zero (việc hệ thống tự chạy)
  cua: chon(CUA)
  loai: chon(LOAI_VET)
  ban_model?: chu              # bắt buộc khi loai là goi_model, trống ở dòng khác
  ban_hien_chuong: so          # trước lát 4.1 ghi 0
  ban_cong_cu: so
  ngu_canh?: ma[ngu_canh]      # bắt buộc khi loai là goi_model
  quyet_dinh?: QuyetDinh       # bắt buộc khi loai là goi_cong_cu
  y_dinh?: YDinh               # bắt buộc khi loai là goi_cong_cu
  the?: ma[the]
  phieu_kiem?: ma[phieu_kiem]
  tien?: Tien
  noi_dung_da_che: chu0        # rỗng chỉ khi da_xoa đúng
  da_xoa: dung_sai             # bản sửa 3: dấu đã xoá chữ theo yêu cầu
  van_tay_noi_dung: van_tay    # bản sửa 3: vân tay của noi_dung_da_che lúc ghi; giữ nguyên sau khi xoá chữ
  van_tay_truoc?: van_tay      # trống chỉ ở dòng đầu của chuỗi
  van_tay: van_tay
DongVetMoi                     # đầu vào của ghi: mọi trường của vet trừ ma, luc_tao, ban, da_xoa, van_tay_noi_dung,
                               # van_tay_truoc, van_tay; Sổ vết tự đặt các trường đó
tat_tieng
  nguoi: ma[nguoi]
  loai_tin: chon(lich_hen, nguoi_la, an_toan, thuong)   # không có can_quyet, hong, khach_can_nguoi
  luc: gio
  nguoi_bam: ma[nguoi]         # phải bằng nguoi
tin_bao
  muc: chon(MUC_TIN)
  nguoi: ma[nguoi]
  noi_dung: chu
  goc_loi?: van_tay            # khoá gom: nhiều lỗi cùng gốc là một tin
  kenh: chon(chuong_web, telegram, zalo_bot, day_ve_may)   # kênh đẩy; tin nào cũng nằm ở chuông web. day_ve_may: thông báo đẩy của trình duyệt (lát 7.17)
  trang_thai: chon(cho, da_toi, hong)
  luc_doc?: gio
```

Hàm của M8 (giao diện `SoVet`):

```
ghi(dong: DongVetMoi, luc: gio) -> vet
vi_sao(nguoi: NguCanhNguoi, viec: ma[viec]) -> ds[vet]
bao(muc: chon(MUC_TIN), nguoi: ma[nguoi], noi_dung: chu, luc: gio, goc_loi: van_tay | None = None) -> tin_bao
kiem_chuoi() -> vet | None           # dòng hỏng đầu tiên, hoặc trống khi chuỗi lành
```

Luật giữa các trường của M8: `kenh` là telegram hay zalo_bot chỉ khi `muc` thuộc can_quyet, hong, lich_hen, khach_can_nguoi, nguoi_la; mức an_toan luôn là chuong_web; mức thuong là chuong_web hoặc day_ve_may; dòng `goi_cong_cu` thiếu `y_dinh` hoặc `quyet_dinh` bị từ chối; `y_dinh` ở vết phải bằng đúng `YDinh` Cửa quyền đã nhận.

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
