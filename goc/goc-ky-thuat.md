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

**Phần giữ chìa của kho khoá trên Windows (bản sửa 5, câu 235 và 240).** Dòng Mã hoá ở bảng trên là đích. Ngày 19/12/2026 lát 1.6 phải dừng phần giữ chìa bằng cơ chế giữ chìa của Windows, vì một móc an toàn của máy anh chặn tệp nhắc tới tên tắt của cơ chế đó (câu 235). Câu 240 đổi câu 235: phần này làm ngay trước lát 1.10, ở phiên nối 1.6e, sau khi anh tự nới móc cho đúng hai tệp `loi\kho\chia.py` và `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`; chưa nới thì mọi việc dừng ở trước lát 1.10. Cho tới khi phiên 1.6e xong, trên Windows hai hàm gói và bóc chìa ở `loi\kho\chia.py` từ chối, nên kho khoá mở được, đọc quyền tệp được, nhưng từ chối lưu mọi khoá, ở cả kho thật lẫn kho thử. Không có đường lưu dạng chữ thường, không có chìa tạm. Trên Linux chìa là tệp chỉ chủ đọc được, đã có code, chưa chạy lần nào. Điều phải biết:
- Hai câu của bài T1.36 về chỗ giữ chìa ("chìa giữ bằng cơ chế đó của đúng tài khoản đó", "không nằm cạnh dữ liệu ở dạng đọc được") chưa có bài thật, dù bảng phủ xanh. Bài của lát 1.6 dùng một chìa giả, và có một bài giữ sự thật hiện tại: không có chìa thì từ chối lưu.
- Chưa có chìa thì trên Windows cũng chưa có khoá của lõi (đoạn "Khoá của lõi" ở M1): chưa băm được định danh ở cửa vào khi Zero chạy thật, mốc cuối của Sổ vết chưa ký, `kiem_ngan` chưa kiểm được.
- Phiên 1.6e làm ba việc: hai hàm gói và bóc cùng hai bài (tệp chìa không chứa chìa thô ở dạng nào; sửa một byte thì không bóc ra), bỏ chìa giả trong bài; khoá của lõi (đoạn "Khoá của lõi" ở M1) cất ở kho khoá, có lối riêng trả ba khoá con; bài T1.36 chạy bằng chìa thật. Móc an toàn của máy anh chặn theo chữ trong lệnh chứ không chỉ theo tệp, nên trong phiên đó lệnh máy, lời ghi vào git, lệnh tìm chữ cũng không được chứa tên tắt; nới cho đúng hai tệp có thể chưa đủ, anh là người biết phạm vi phải nới. Phiên không tách chữ, không đổi cách viết để qua móc; bị chặn thì dừng, báo anh.
- Có chìa rồi thì mở được: kho khoá cất được khoá thật; lát 1.10 lấy khoá băm định danh và hàm ký mốc cuối của Sổ vết từ khoá của lõi, và từ đó máy chủ thật không mở Sổ vết nào không ký; lát 1.11 cất được bí mật của mã hai lớp; Phần 14 kiểm được `kiem_ngan`. Trước phiên 1.6e, lát nào cần cất một bí mật thật thì dừng, không tự tìm đường khác.
- Câu "chìa không nằm cạnh dữ liệu" ở dòng Mã hoá giữ nguyên hiệu lực và đọc theo chữ: tệp chìa `chia_kho_khoa` nằm trong một thư mục chìa riêng, ở ngoài gốc dữ liệu (mục 2), để chép hay sao lưu cả thư mục dữ liệu không mang theo chìa. Trên Linux tệp đó là chìa thô chỉ chủ đọc được, nên điều này là bắt buộc; trên Windows tệp chỉ chứa chìa đã gói. Code lát 1.6 đang đặt tệp chìa ngay dưới gốc dữ liệu (điều phối đã nhận ngày 19/12, người kiểm an toàn chỉ ra là trái dòng Mã hoá); phiên nối 1.6c dời.
- Tài liệu và code viết từ bản sửa 5 gọi nó là "cơ chế giữ chìa của Windows". Hai chỗ cũ của trang này (dòng Mã hoá ở bảng trên và bước 1 của mục 7) còn tên tắt; bản sửa 5 không đụng hai dòng đó.
- Bản sửa 6 (20/12/2026), theo lượt kiểm an toàn thứ hai (mục NÊN SỬA 3), bàn giao 1.6d và báo cáo kiểm bản sửa 6: phần này làm ở hai phiên. Phiên 1.6e chỉ gồm việc phải viết tên tắt: hai hàm gói và bóc chìa trên Windows cùng hai bài của chúng, bỏ chìa giả của bài, chạy lại nhóm bài kho khoá bằng chìa thật (đọc token chéo người, khoá chung, dòng khoá của lõi: các lượt kiểm an toàn chưa chạy được vì thiếu chìa). Điều kiện mở phiên đó không đổi: anh tự nới móc an toàn; chưa nới thì không mở phiên và không mở lát 1.10. Phiên 1.6f không viết tên tắt ở đâu và chạy được trước 1.6e, với chìa giả của bài: `khoa_loi.py`, dấu của tệp chìa, đường tạo lần đầu, hàm soát. Dấu của tệp chìa: tệp chìa mang dấu thu hay that của gốc nó phục vụ. Dấu thu: mang thêm đường thật của gốc, lệch dấu hay lệch đường thì không bóc (câu 237). Dấu that: chỉ so dấu, gốc dời sang đường nào cũng bóc (câu 248). Kho thử không bóc được chìa mang dấu that và ngược lại. Hôm nay code chỉ đòi thư mục chìa nằm ngoài gốc, nên một kho thử vẫn dùng chung được thư mục chìa của kho thật (người kiểm đã chạy thật); câu "kho khoá của kho thử là tệp riêng, chìa riêng" ở mục 2 mới do lối chạy giữ, chưa do code ép. Đường tạo lần đầu: tạo kho khoá và tạo chìa bằng hàm công khai đều đòi ngữ cảnh cấp chu, mà lúc cài đặt chưa có người nào và Sổ người lại cần khoá băm lấy từ chính kho khoá. Nên `khoa_loi.py` có một hàm cài đặt, là đường DUY NHẤT tạo kho khoá, tệp chìa và dòng khoá của lõi mà không có người. Nó chỉ chạy khi gốc chưa có kho hệ thống (tức chưa có Chủ), chưa có `khoa.sqlite` hoặc kho khoá chưa có dòng nào, và chưa có tệp chìa; kho đã có dòng mà mất chìa thì từ chối. Chỉ bước cài đặt tại máy gọi nó, có bài quét. Dòng khoá của lõi vì vậy không đi qua hàm cất công khai (hàm đó từ chối `ket_noi` là loi với mọi người).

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
    may_chu\                bản sửa 6: lối khởi động và cửa vào của lõi, lát 1.10 viết (điều phối đã nhận 20/12), gồm cả bước cài đặt tại máy; tầng đăng nhập ở nguoi\dang_nhap\, lát 1.11 viết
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
  cau_hinh.json              bản sửa 5: cài đặt của máy, giữ ba bản (thêm .truoc1, .truoc2); không chứa bí mật
  bo_nao\<ma>\so.sqlite      hội thoại, việc, thẻ, vết của bộ não đó
  bo_nao\<ma>\tep\           ghi chú, Wiki, tài liệu; bản `.md` sinh ra của trí nhớ chung, luật, chuyên gia, kỹ năng
  rieng\<nguoi>\so.sqlite    trí nhớ riêng, việc của tôi
  thung_rac\  ket_qua_dai\  sao_luu\
  thung_rac\<bo_nao>\<ma mon>\   bản sửa 5: món đã bỏ của bộ não đó, mỗi món một thư mục; luật ở đoạn "Thùng rác" dưới đây
  cong_khai\vao.sqlite       hàng đợi vào, chỗ duy nhất tiến trình công khai ghi được; lõi nhận xong chuyển vào Sổ việc rồi xoá dòng
  cong_khai\ra\             bản chép được phép xem, câu trả lời khung chat; tiến trình công khai chỉ đọc (tài khoản `zero-cong` từ Phần 14)
  cong_khai\khoa_ky.json     khoá kiểm chữ ký webhook, cấp riêng, không phải khoá gọi ứng dụng
  khoa_tai_may               chìa tại máy, chỉ tài khoản của anh đọc được
D:\ZeroDuLieu-thu\           bản sửa 5: kho thử, cùng sơ đồ như trên, chỉ chứa dữ liệu mẫu; luật ở đoạn "Kho thật và kho thử" dưới đây
<thư mục chìa>\chia_kho_khoa bản sửa 5: tệp chìa của kho khoá; thư mục riêng, ngoài gốc dữ liệu, ngoài kho code, ngoài OneDrive; mỗi gốc dữ liệu một thư mục chìa
```

Sổ dữ liệu không nằm chung tệp giữa hai bộ não, để quên một câu lọc cũng không lộ được sang nhau.

Các đoạn dưới đây của mục 2 là của bản sửa 5 (19/12/2026): ghi thành chữ những gì bốn lát 1.6, 1.7, 1.8, 1.9 đã dựng ở `loi\kho\`, `loi\vet\`, `loi\nguoi\`, để chữ và code khớp nhau. Từng điểm, nguồn và tệp code phải đổi: `sua-thiet-ke-5-chi-tiet.md`. Chỗ ghi "bản sửa 6" (20/12/2026) là chữ viết lại theo code sau các phiên nối 1.6b tới 1.9g và bốn lượt kiểm an toàn; từng điểm ở `sua-thiet-ke-6-chi-tiet.md`.

**Gốc dữ liệu (bản sửa 5).** Mọi đường dẫn của kho tính từ một thư mục gốc do bên gọi đưa (`NoiDuLieu(goc)` ở `loi\kho\noi.py`). Code không viết cứng ổ đĩa và không có gốc mặc định; `D:\ZeroDuLieu\` và `D:\ZeroDuLieu-thu\` là hai gốc trên máy anh. Lõi không tự tạo gốc dữ liệu và không tự đổi quyền tệp. Thư mục tạo tay trên ổ dữ liệu thường thừa hưởng quyền của nhóm Users, và lõi sẽ không mở kho nào trong đó: nó báo tên tệp và ai đang được quyền, anh tự thu lại. Tạo gốc mới với quyền hẹp (chỉ tài khoản chạy lõi, SYSTEM, nhóm quản trị) là một bước cài đặt riêng, chỉ chạy khi anh gọi, chỉ tạo thư mục chưa có; lát 1.10 viết nó cùng `dung\chay.py`, và tạo luôn thư mục chìa của gốc đó. Gốc dữ liệu phải là đường thật: lúc mở kho (không phải lúc dựng `NoiDuLieu`, vì gốc có thể chưa có) lõi gỡ hết lối nối và đoạn `..` bằng `pathlib` rồi so với đường bên gọi đưa, khác nhau thì từ chối; thư mục gốc hay một thư mục trên đường tới tệp kho là lối nối, lối tắt thì kho không mở; thư mục `tep\` hay `thung_rac\<bo_nao>\` của một bộ não là lối nối, lối tắt thì thùng rác và mọi công cụ tệp từ chối (phiên nối 1.7c; `rac.py` hôm nay gỡ cả hai đầu rồi mới so nên không thấy) (người kiểm an toàn, điểm L3; code lát 1.6 chưa làm, phiên nối 1.6b sửa). Bản sửa 6, theo code sau các phiên 1.6b, 1.6c và 1.9g: gốc và thư mục chìa chỉ nhận đường trên ổ đĩa của máy. Đường bắt đầu bằng hai gạch chéo, ngược hay xuôi (tiền tố thiết bị, đường mạng), bị từ chối ngay lúc dựng `NoiDuLieu` và lại ở đầu `goc_that()`, chỉ bằng cách xét chuỗi, trước mọi lời gọi hệ tệp (điểm V2 của lượt kiểm an toàn thứ ba: với tiền tố thiết bị, phép gỡ đường giữ nguyên tiền tố nên một thư mục có hai cách viết; đường mạng còn làm Windows treo). Gốc phải được gọi đúng từng chữ như trên đĩa: viết khác hoa thường, chữ ổ đĩa viết thường, ổ gán tên, tên ngắn kiểu 8.3 đều bị từ chối (`TuChoi`); `dung\chay.py` của lát 1.10 đưa đúng đường như trên đĩa và lời báo lỗi nói rõ điều này. Chuỗi do `goc_that()` trả là cách duy nhất xác định một gốc: dấu kho thử, dấu niêm và chốt một gốc một Sổ người đều dùng chuỗi đó. Thư mục chìa theo cùng luật, và không trùng, không nằm trong, không bao gốc dữ liệu. `he_thong.sqlite` của một gốc hỏng hay không đọc được dấu thì không kho nào của gốc đó mở (`KhongMo`, hoặc `KhoLa` khi dòng nhận mặt không đúng một dòng), kể cả sổ bộ não. Câu 251 (làm rõ câu 248): dữ liệu của Zero chỉ đặt trên ổ đĩa của chính máy chạy Zero, ổ nào, thư mục nào cũng được; không đặt trên ổ mạng hay ổ chia sẻ. Ổ gán tên và đường viết có tiền tố cũng bị từ chối, vì cùng một phép xét chuỗi.

**Kho thật và kho thử (bản sửa 5; câu 237, điều phối đã duyệt cách làm).** Mọi chỗ của trang này ghi "trên `D:\ZeroDuLieu-thu\`" hay "kho thử" (lệnh `chay.py --thu` ở mục 4, model loại gia, cửa `bo_chay`, cổng một ngăn ở M1, bộ chạy bài nặng ở M7) đọc theo đúng một luật, qua đúng một hàm `la_kho_thu` ở `loi\kho\`; không cơ chế nào tự xét riêng. Không nhận ra kho thử chỉ bằng tên thư mục.
- Một gốc dữ liệu là kho thử khi và chỉ khi đủ cả hai: (1) dấu: dòng nhận mặt `ve_kho` của tệp kho đang mở ghi `che_do` là thu; (2) đường dẫn: đường thật của gốc đang mở bằng đúng đường `ve_kho.goc_luc_tao` đã ghi lúc tạo, so cả đường chứ không chỉ thư mục cuối, và thư mục cuối mang đúng tên `ZeroDuLieu-thu`, so từng chữ, kể cả hoa thường.
- `che_do` (that hoặc thu) và `goc_luc_tao` được ghi đúng một lần, lúc tạo tệp kho, ai tạo cũng vậy: gốc lúc đó mang tên `ZeroDuLieu-thu` thì là thu, còn lại là that. Cột `che_do` có mặc định là that: tệp kho có trước bước 0002 là kho thật, không lệnh nào phải sửa nó, và `goc_luc_tao` của tệp đó để trống. Ba trigger trong kho giữ dòng nhận mặt: từ chối sửa hai cột này, từ chối xoá dòng `ve_kho`, từ chối ghi dòng thứ hai; chỉ chặn sửa thì xoá dòng rồi ghi dòng mới là đổi được dấu. Nói thật: code cầm kết nối của kho vẫn bỏ được trigger, đây là rào chống nhầm và chống lối nối, đổi tên, không phải rào chống code cố ý. Kho ghi that thì không bao giờ là kho thử, dù sau này nằm ở đường nào, mang tên gì; đó là nghĩa của "kho đã từng có Chủ thật" ở câu 237, vì Chủ thật chỉ được dựng trong kho ghi that. Sổ bộ não, ngăn riêng, kho khoá của một gốc phải mang cùng `che_do` với kho hệ thống của gốc đó, lệch là không mở; gốc chưa có kho hệ thống thì không so.
- Đường dẫn của kho thử lấy ở đâu (người soạn đề nghị theo lời điều phối, để không có lối vòng): lõi không có hằng, cờ, tham số, biến môi trường hay ô cấu hình nào nói "đường này là kho thử". Cách duy nhất để một đường thành kho thử là tạo một kho mới tinh ở đó; kho mới tinh thì chưa có dữ liệu thật nào. Trên máy anh, lệnh `chay.py --thu` chỉ đưa đúng một đường `D:\ZeroDuLieu-thu\`, viết sẵn trong `dung\chay.py`. Bài kiểm tạo kho thử của nó ở `tmp_path\...\ZeroDuLieu-thu`, cũng bằng cách tạo mới. Chép hay dời một kho thử sang đường khác thì nó không mở nữa.
- Bảng quyết định, đủ năm ô, không có ô nào khác. (1) Dấu thu, đường thật bằng `goc_luc_tao`, thư mục cuối đúng tên: kho thử. (2) Dấu thu mà đường thật khác `goc_luc_tao`, hoặc thư mục cuối không đúng tên: `KhoLa`, không mở. (3) Dấu that ở gốc mang tên `ZeroDuLieu-thu`: `KhoLa`, không mở. (4) Dấu that ở mọi gốc khác, đường thật bằng `goc_luc_tao` hoặc `goc_luc_tao` trống: kho thật. (5) Dấu that ở mọi gốc khác, đường thật khác `goc_luc_tao` (đổi ổ, khôi phục sao lưu sang thư mục khác): vẫn là kho thật, mở bình thường, không cần lệnh xác nhận nào; `goc_luc_tao` của kho thật chỉ để ghi nhận, không so (câu 248). So đường bằng chuỗi của đường đã gỡ, vì phép so đường của `pathlib` trên Windows không phân biệt hoa thường. Vì vậy đổi tên thư mục, đặt lối nối, chép cả gốc không biến kho thật thành kho thử, và tệp kho tạo ở kho thử (người thử, bộ não thử) không chép sang kho thật mà dùng được.
- Không cờ, tham số, biến môi trường, cài đặt nào khác quyết chế độ.
- Kho thử khác kho thật đúng bốn chỗ, không hơn: nhận cửa `bo_chay`; nhận model loại gia; bộ chạy bài nặng được ghi thẳng trạng thái bằng lối riêng của nó (M7); và cổng một ngăn nới đúng hai điều khi `ngan_da_xong()` sai. Một: người thử đã khai trong sổ của kho thử vào được, nhưng chỉ qua cổng tại máy (câu 220, thiết kế M1). Hai: riêng người có la_chu của kho thử vào được từ mọi cửa của người, kể cả Telegram, Zalo, bằng tài khoản thử đã gắn vào chính mình (câu 246, làm rõ ở câu 249: trước Phần 14 chỉ Chủ dùng bản thử từ ngoài). Người thử khác và khách chưa vào được kho thử từ ngoài; cửa khách của kho thử trả `ChuaMo` như ở kho thật. Mời người, đặt cấp, gắn lối vào trên kho thử theo luật chung: mời và đặt cấp chỉ người có la_chu, ở cổng tại máy; gắn lối vào cho chính mình theo câu 238. Kho thật không đổi: chưa có ngăn thì chỉ nhận người có la_chu. Mọi luật khác y như kho thật: bộ não kín, mở kho phải có người, quyền tệp, che khoá, vết, thùng rác, hai lớp, và `tai_may` chỉ đúng khi đủ hai điều kiện ở cửa web. Bài T8.19 của kế hoạch giữ nguyên: bản dùng thử chỉ anh đăng nhập được.
- Vì Chủ vào được kho thử từ ngoài (câu 246, 249), hai điều sau phải chắc. Điều ngăn kho thật bị coi là kho thử: dấu that là mặc định, ghi lúc tạo và không đổi được bằng đường thường; gốc phải là đường thật, không lối nối; mọi tệp kho của một gốc cùng dấu với kho hệ thống; kho thử chỉ sinh ra bằng cách tạo mới; và trước Phần 14 sổ của kho thật không có ai ngoài anh, nên kể cả kho thật bị lật thành kho thử cũng không có người thứ hai nào để vào. Điều ngăn dữ liệu thật vào kho thử: tệp sổ, kho khoá, ngăn riêng của kho thật mang dấu that nên không mở được trong gốc thử; kho khoá của kho thử là tệp riêng, chìa riêng. Điều code KHÔNG ngăn được: chép tay hay nối thư mục `bo_nao\<mã>\tep\` của kho thật vào kho thử bằng một lối nối nằm sâu hơn chỗ luật lối nối xét; dán token bot thật, khoá API thật, tài khoản ứng dụng thật vào kho thử; gõ chuyện thật vào bot thử. Và kho thử không phải một máy riêng: nó chạy trên máy anh, dưới tài khoản Windows của anh, cạnh dữ liệu thật; cái giữ dữ liệu thật là luật trong Zero, không phải Windows. Luật cho người vận hành: không chép, không nối thư mục `tep\` của kho thật vào kho thử; bot thử, khoá cho AI, tài khoản ứng dụng nối vào kho thử đều dùng thứ riêng, không dùng của thật. Luật bằng code cho việc nối tài khoản thật hay khoá API thật vào kho thử (bài nặng B3 dùng model thật) chưa có: lát 6.1 đề nghị, điều phối duyệt, đụng thứ anh thấy thì hỏi anh.
- Cách lát 1.9 đang làm chỉ so tên thư mục, và so tên của thư mục chứa tệp kho chứ không so gốc dữ liệu. Người kiểm an toàn đã chạy thật (điểm L3): một lối nối tên `ZeroDuLieu-thu` trỏ vào thư mục dữ liệu thật, hay đổi tên thư mục dữ liệu thật, là cổng một ngăn tắt hẳn trên chính kho thật mà không để lại dấu gì. Phiên nối 1.6b thêm `che_do`, `goc_luc_tao`, trigger và phép gỡ lối nối; phiên nối 1.9b đổi sang hàm chung.
- Bản sửa 6, theo code sau các phiên 1.6b, 1.9b, 1.9d, 1.9f: `la_kho_thu(kho)` chỉ trả lời trên đúng đối tượng `Kho` mà một lối mở của `mo.py` đã trả; bản chép, bản `dataclasses.replace` hay một `Kho` dựng tay thì bị từ chối, nên sửa ô `che_do` của một bản chép không biến kho thật thành kho thử (điểm M1, đường 3, của lượt kiểm an toàn thứ hai). Sổ người hỏi đúng hàm này, không nhìn tên thư mục. Cửa khách của kho thử đóng ở mọi cổng: khách nhận `ChuaMo` trước khi tra hồ sơ, vì `tai_may` không bao giờ đúng ở cửa khách. Việc đổi sổ trên kho thử, theo câu 252: mời người, đặt cấp, gắn lối vào cho người khác, cho phép nhóm và tạo bộ não chỉ làm được ở cổng tại máy; khoá một người và thu hồi một lối vào thì Chủ làm được cả từ Telegram, Zalo. Việc của chính mình (đặt bộ não mặc định, chọn bộ não ở Zalo Bot, ghi đã thấy dòng báo) làm được từ mọi cửa đã vào được. Code hôm nay còn chặn cả khoá người và thu hồi lối vào từ ngoài trên kho thử: phiên nối 1.9h sửa (phiếu 1.9 bước 16). Trên kho thật, theo câu 253, tạo bộ não mới chỉ làm được khi ngồi tại máy; code hôm nay cho từ cửa nào cũng được: cùng phiên 1.9h sửa. Khoá người và thu hồi lối vào trên kho thật vẫn làm được từ ngoài. Câu "kho khoá của kho thử là tệp riêng, chìa riêng" ở trên: tệp `khoa.sqlite` riêng thì code đã ép bằng dấu của kho; thư mục chìa riêng thì chưa, phiên 1.6e ép (mục 1).

**Bảng trong từng tệp kho, và tệp đổi khuôn (bản sửa 5).** Bảng chỉ được tạo và đổi bằng tệp đổi khuôn đánh số ở `loi\kho\doi\<loại kho>\`: tên là bốn chữ số, gạch dưới, tên, `.sql`; số liền nhau từ 0001; chạy lúc mở kho; mỗi bước trọn một giao dịch cùng số khuôn (`PRAGMA user_version`), hỏng thì lùi hết; kho đã có dữ liệu thì chép `<tệp>.truoc-<số bước>` trước, bản đã có không ghi đè, kho mới tinh không chép (mã 04.32); kho có số khuôn lớn hơn code biết thì không mở. Bước đổi khuôn không tự mở hay đóng giao dịch, không gắn tệp khác.

| Loại kho | Tệp | Bước 0001 (lát 1.6) | Bước 0002 (bản sửa 5, phiên nối 1.6b) | Bước 0003 (bản sửa 5, phiên nối 1.8d) |
|---|---|---|---|---|
| he_thong | `he_thong.sqlite` | `ve_kho` | cột `ve_kho.che_do`, `ve_kho.goc_luc_tao`; `rac`; `vet`, `vet_moc`, `tin_bao`; `nguoi`, `cua_vao`, `nhom_zalo_bot`, `bo_nao`, `vai`, `goi`, `phien`, `model_bo_nao`, `kiem_ngan`, `bo_nao_mac_dinh`, `cho_chu_xem`, cùng các chỉ mục và trigger của chúng | dòng mốc đầu của `vet_moc` |
| bo_nao | `bo_nao\<ma>\so.sqlite` | `ve_kho` | cột `ve_kho.che_do`, `ve_kho.goc_luc_tao`; `rac`; `vet`, `vet_moc`, `tin_bao`, cùng chỉ mục | dòng mốc đầu của `vet_moc` |
| rieng | `rieng\<nguoi>\so.sqlite` | `ve_kho` | cột `ve_kho.che_do`, `ve_kho.goc_luc_tao` | không có |
| khoa | `khoa.sqlite` | `ve_kho`, `khoa` | cột `ve_kho.che_do`, `ve_kho.goc_luc_tao` | không có |

- Tên tệp của bước 0002: `0002_bang_loi.sql` ở `doi\he_thong\` và `doi\bo_nao\`, `0002_che_do.sql` ở `doi\rieng\` và `doi\khoa\`. Cột của từng bảng chép đúng khuôn ba tệp code đang tự tạo (`loi\kho\rac.py`, `loi\vet\so.py`, `loi\nguoi\bang.py`), cộng cột `vet_moc.so_da_xoa` (M8) và ba trigger giữ dòng `ve_kho`. Mỗi dòng trong tệp `.sql` không quá 120 chữ (bài của lát 1.6 đang kiểm).
- Bước 0003, tên tệp `0003_moc_dau.sql` ở `doi\he_thong\` và `doi\bo_nao\`: ghi sẵn dòng mốc của sổ chưa có dòng vết nào (số dòng 0), để từ đó mất dòng mốc là sổ hỏng (M8). Bước này đi cùng lần sửa `loi\vet\so.py` trong phiên nối 1.8d, không đi trước: code lát 1.8 coi mốc có sẵn mà sổ chưa có dòng là sổ hỏng, đặt nó ở bước 0002 thì tầng ghi đỏ ngay sau phiên 1.6b. Bản sửa 6, theo code phiên 1.8d: hai tệp đã vào kho code, kho nào cũng lên khuôn 3 lúc mở. Dòng mốc số 0 là (số dòng 0, thứ tự cuối 0, vân tay cuối là chữ rỗng, không ký, số dòng đã bỏ chữ 0); bước này chỉ ghi khi bảng `vet` đang trống và chưa có dòng mốc. Luật "mất mốc là sổ hỏng" bật theo số khuôn của kho (từ khuôn 3), không cờ, tham số hay cài đặt nào tắt được. Kho cũ ở khuôn 2 được nâng lên: chưa có dòng vết và chưa có mốc thì nhận mốc số 0; đã có dòng và có mốc thì không bị đụng; có dòng mà mất mốc thì sổ hỏng; có dòng đã bỏ chữ bằng code trước phiên 1.8d thì sổ báo hỏng vì số lệch (chưa có kho thật nào như vậy; muốn kho như thế lành thì cần một bước chỉnh số có duyệt). Còn hở, cùng họ "xoá trắng rồi đặt mốc về số 0": kho bị xoá trắng cả dòng lẫn mốc từ khi còn khuôn 2, hay bị hạ số khuôn về 2 rồi xoá trắng, thì bước 0003 ghi lại mốc số 0 và sổ báo lành; phiên 1.8f neo luôn số khuôn (M8).
- Ba tệp code đó đang tự tạo bảng lúc mở (`CREATE TABLE IF NOT EXISTS`), vì lát của chúng không được đụng `loi\kho\doi\`. Sau khi bước 0002 có, mỗi tệp bỏ phần tự tạo ở phiên nối của lát mình (1.7c, 1.8d, 1.9b); từ đó một bài quét giữ luật: ngoài `loi\kho\doi\` không tệp sản phẩm nào chứa lệnh tạo hay đổi bảng. Bản sửa 6: cả ba tệp đã bỏ phần tự tạo (1.7c, 1.8d, 1.9b), code không còn hằng khuôn nào; bài so khuôn của bước 0002 tự mang khuôn đã chốt ở `kiem_thu\p01\kho_du_lieu\khuon_0002_mong_doi.json`, không đọc code.
- Bảng của cơ chế nào thì lát của cơ chế đó thêm bằng tệp đánh số kế tiếp của đúng loại kho, và mục 7 của phiếu lát đó kê đúng tên tệp đổi khuôn. Các bảng còn lại của mục 6 (M2 tới M7, `tep_tam`, `gan_tai_khoan`, `dong_y_dung_chung`, `cho_muon`, `tat_tieng`) chưa có tệp đổi khuôn: lát của chúng thêm.
- Ổ D của máy anh chưa có thư mục dữ liệu nào của Zero (soát ngày 19/12/2026), nên bước 0002 không phải chuyển dữ liệu cũ. Tệp kho tạo trước bước 0002 (chỉ có trong thư mục tạm của bài) nhận mặc định that, `goc_luc_tao` trống.

Bốn bảng dưới đây là của kho, không phải bản ghi của tám cơ chế: không có ba cột chung, không có kiểu trong `loi\hop_dong\`.

```
ve_kho                         # dòng nhận mặt của tệp kho, đúng một dòng; tệp chép sang thư mục của kho khác thì không mở (KhoLa)
  loai: chon(he_thong, bo_nao, rieng, khoa)
  cua: chu                     # he_thong, khoa, mã bộ não, hoặc mã người
  che_do: chon(that, thu)      # bản sửa 5; mặc định that, ghi một lần lúc tạo, xem "Kho thật và kho thử"
  goc_luc_tao?: chu            # bản sửa 5, câu 237: đường thật của gốc dữ liệu lúc tạo tệp kho; trống chỉ ở tệp có trước bước 0002
rac                            # một món trong thùng rác; ở so.sqlite của bộ não, và ở he_thong.sqlite với món loại bo_nao
  ma: chu                      # rac_ kèm 26 chữ ULID, bên gọi đưa
  loai: chon(hoi_thoai, tep, ghi_chu, bo_nao)
  bo_nao: ma[bo_nao]
  cho_cu: chu                  # tep, ghi_chu: đường dẫn tương đối dưới tep\ của bộ não, gạch chéo xuôi; hoi_thoai, bo_nao: mã của nó
  nguoi_tao: chu               # ma[nguoi], ma[khach], hoặc chữ zero
  nguoi_xoa: chu               # ma[nguoi] hoặc ma[khach]
  luc_xoa: gio
  han: gio                     # luc_xoa cộng 30 ngày (câu 72)
  trang_thai: chon(trong_rac, da_lay_lai, da_don)
  so_tep: so
  dung_luong: so
  luc_xong?: gio               # giờ lấy lại hoặc giờ dọn
  vet?: ma[vet]                # dòng vết của lần dọn; đã có thì không ghi lần hai
vet_moc                        # mốc cuối của Sổ vết trong tệp kho đó, đúng một dòng; luật ở M8
  so_dong: so
  thu_tu_cuoi: so
  van_tay_cuoi: van_tay        # bản sửa 6: là chữ rỗng ở mốc số 0 do bước 0003 ghi (sổ chưa có dòng nào)
  so_da_xoa: so                # bản sửa 5: số dòng vết đang có da_xoa đúng
  chu_ky?: chu                 # trống cho tới khi có khoá của lõi
```

Bảng `vet` và `tin_bao` trong tệp kho là đúng các trường của M8 (bốn ô lồng `nguoi`, `quyet_dinh`, `y_dinh`, `tien` cất dạng JSON), thêm cột `thu_tu` (số tự tăng, thứ tự ghi) ở cả hai, và cột `luc_rut_gon?` ở `vet`. Hai cột thêm không nằm trong hợp đồng và không nằm trong vân tay của dòng.

**Ai mở được kho nào (bản sửa 5; câu 11, 52, 66; điều phối đã nhận 19/12).** Chỉ `loi\kho\mo.py` nối SQLite. Hàm mở nào cũng bắt buộc `NguCanhNguoi`, không có giá trị mặc định (T1.16), trừ đúng hai lối riêng kê ở dưới (của Sổ người, của khoá của lõi); kho chưa có thì không tự tạo.
- Sổ của một bộ não: người đang ở đúng bộ não đó, hoặc người có cấp chu (hỏi chéo chỉ anh, câu 11). Gọi bằng mã bộ não; tên, đường dẫn, mã lạ bị từ chối, không rơi về bộ não nào khác.
- Ngăn riêng: chỉ chính người đó, cấp chu cũng không (câu 52, 66). Việc hệ thống xoá ngăn riêng của người đã nghỉ sau 90 ngày (T1.34) chưa có lối vào: lát 1.14 đề nghị, điều phối duyệt.
- Tạo kho hệ thống, kho khoá, sổ của bộ não mới: chỉ cấp chu. Ngăn riêng thì chính người đó tạo.
- Kho hệ thống (thiết kế mục 7: anh đọc, người khác chỉ thấy phần của mình): hàm mở công khai chỉ nhận cấp chu. Người khác tới phần của mình qua hàm của Sổ người, không cầm kết nối của kho. Code lát 1.6 chưa có luật nào cho kho hệ thống: người kiểm an toàn đã chạy thật một ngữ cảnh cấp khach mở `he_thong.sqlite` và đọc bảng `nguoi` (điểm L4). Luật này vào code ở phiên nối 1.7c, cùng lúc thùng rác thôi mở kho hệ thống cho người không có cấp chu, vì một bài của lát 1.7 đang dựa vào việc đó (đã thử trên bản chép: siết sớm hơn thì đúng bài đó đỏ).
- Kho khoá: khoá của một bộ não chỉ ngữ cảnh ở đúng bộ não đó cất và mở, cấp chu đang ở bộ não khác cũng không; khoá chung của cả hệ thống chỉ cấp chu cất và chỉ cấp chu mở (phiên 1.6d; bài: Thành viên, Chỉ hỏi, Quản lý mở khoá chung bị từ chối); dòng `ket_noi` là loi (khoá của lõi) thì hàm mở công khai từ chối với mọi người, chỉ lối riêng của `khoa_loi.py` đọc. Thêm theo người kiểm an toàn (điểm L4, đã chạy thật: một ngữ cảnh cấp khach đọc được khoá chung, đọc và ghi đè được token của người khác), phiên nối 1.6d sửa: cấp khach không mở, không cất khoá nào; cất một khoá của bộ não đòi Quản lý của bộ não đó, cấp chu đang ở bộ não đó, hoặc chính chủ tài khoản của dòng; dòng có `chu_tai_khoan` (đăng nhập riêng của một người, như email, lịch cá nhân) chỉ ngữ cảnh của đúng người đó mở được (câu 94: email, lịch cá nhân chỉ chủ tài khoản); cất không bao giờ ghi đè dòng có sẵn của người khác. Anh đọc email, lịch cá nhân của người đã bật cho xem (thiết kế M1) là việc của lát 9.6, đi qua Cổng công cụ, không mở thẳng token ở đây. Câu "chỉ hàm của M6 mở được" ở M6 vẫn chưa ép được bằng code; lát 2.10 (Cổng công cụ cầm khoá, C8.3) đóng nốt, trước khi có khoá thật nào của ứng dụng được cất; lượt trả lời khách lấy token kênh qua hàm của Cổng công cụ, không tự mở kho khoá. Bản sửa 6, theo code phiên 1.6d và hai phiên ngắn của lát 1.6: dòng có `chu_tai_khoan` chỉ chính người đó cất, kể cả cất lần đầu; Quản lý và người có cấp chu không tạo được dòng mang tên người khác. Đây là cách chặt hơn câu "cất một khoá của bộ não đòi Quản lý của bộ não đó, cấp chu đang ở bộ não đó, hoặc chính chủ tài khoản của dòng" ở trên, điều phối đã nhận ngày 20/12 (đặt một token vào tên người khác là đổi nơi dữ liệu chảy tới, F23; câu 94); lát 9.6 soát lại khi có màn nối ứng dụng, đụng thứ anh thấy thì hỏi anh. Hàm cất công khai cũng từ chối `ket_noi` là loi. Hàm `soat` công khai chỉ kê khoá người gọi mở được và không bao giờ kê dòng loi; soát cả kho là hàm soát lúc khởi động của `khoa_loi.py` (phiên 1.6e). `KhoKhoa` chỉ dựng được trên đúng đối tượng `Kho` loại khoa do `mo.py` trả, và ở mỗi lần `cat`, `mo`, `soat` kiểm lại dấu niêm của người mở kho với gốc ghi trên kho; `tao_chia` so gốc trước khi nhìn tệp nào. Hở đã nhận: ô `nd` (kết nối) của `KhoKhoa` là ô công khai.
- Lối mở của Sổ người (theo người kiểm an toàn, điểm L1; điều phối duyệt). Sổ người phải mở kho hệ thống trước khi biết ai đang dùng. Lát 1.9 làm việc đó bằng một ngữ cảnh cấp chu dựng sẵn, và người kiểm đã chạy thật: ai cầm đối tượng Sổ người là cầm được ngữ cảnh đó, mở được sổ của bộ não khác, mở xem chat, dọn thùng rác, với dòng vết ghi một người không có thật. Trái P6 và trái câu "không rõ là ai thì không bao giờ coi là anh". Luật: `loi\kho\mo.py` có một lối riêng `mo_he_thong_cho_so_nguoi(noi)`, chỉ mở `he_thong.sqlite` đã có, không tạo kho, không nhận và không sinh ra `NguCanhNguoi` nào; kho mở bằng lối này để trống ô người và mang dấu "do Sổ người mở"; chỉ Sổ người và Sổ vết do chính Sổ người dựng trên kho đó được dùng nó, còn hàm nào cần biết ai đang dùng (thùng rác, kho khoá, quyền xem) gặp ô người trống thì từ chối. Hằng ngữ cảnh dựng sẵn bị bỏ hẳn (phiên nối 1.6c thêm lối riêng, phiên nối 1.9b chuyển Sổ người sang lối đó và bỏ hằng). Một bài quét giữ rằng chỉ `loi\nguoi\so.py` gọi lối này. Ngoại lệ thứ hai, cùng khuôn (phiên nối 1.6e): máy chủ cần khoá băm định danh trước khi nhận diện được ai, nên `loi\kho\khoa_loi.py` có một lối riêng mở `khoa.sqlite` chỉ để đọc đúng dòng `ket_noi` là loi và chỉ trả ba khoá con, không trả bí mật gốc, không nhận và không sinh `NguCanhNguoi`; bí mật gốc chỉ được sinh ở bước cài đặt tại máy, khi kho khoá chưa có dòng đó; lối riêng này có thêm một hàm soát cho lúc khởi động, chỉ trả mã của các khoá không giải được, không trả giá trị nào, cũng không nhận và không sinh `NguCanhNguoi`; một bài quét giữ rằng chỉ lối khởi động của máy chủ gọi lối này. Đó là đúng hai ngoại lệ của câu "hàm mở nào cũng bắt buộc `NguCanhNguoi`" (T1.16), và cả hai không đưa nội dung của ai ra ngoài. Điều còn hở: kho mở bằng lối riêng vẫn mang kết nối trần tới kho hệ thống, code cùng tiến trình cầm được đối tượng Sổ người thì ghi thẳng được bảng `vai`; cùng loại với chỗ hở "code cùng tiến trình cố ý" ở dưới. Lần đầu tiên (sổ chưa có ai), `dung_chu_dau_tien` tạo kho bằng ngữ cảnh của chính người sắp được ghi làm chủ, chỉ ở cổng tại máy có chìa tại máy, và chỉ khi sổ chưa có người nào. Bản sửa 6, theo code phiên 1.9f và 1.9g: lối riêng của Sổ người chỉ mở được MỘT lần cho mỗi gốc dữ liệu trong một tiến trình, kể cả khi kho lần một đã đóng; lần hai bị từ chối, mở lại là việc của lần khởi động sau. Chốt so cả chuỗi đường thật lẫn danh tính của thư mục gốc trên đĩa (số ổ, số tệp), nên hai cách viết của cùng một thư mục vẫn là một gốc. Mỗi `Kho` chỉ dựng được một Sổ người, và Sổ người chỉ dựng trên đúng đối tượng `Kho` mà lối riêng đã trả. Vì vậy trong một tiến trình mỗi gốc có đúng một Sổ người: không dựng được Sổ người thứ hai, với khoá băm hay hàm sinh mã tự chọn, cạnh hay thay cho Sổ người đang chạy (điểm M1 của lượt kiểm an toàn thứ hai, điểm V2 của lượt ba). Hỏng giữa lúc mở sổ thì phải khởi động lại tiến trình. `Kho` không giữ ngữ cảnh của người mở ở ô nào: nó chỉ có mã người và cấp lúc mở (`ma_nguoi`, `cap`; chỉ để đọc, không để xét quyền). Đối tượng ngữ cảnh có dấu của người mở nằm trong sổ kín của `loi\kho\mo.py`, chỉ tệp của `loi\kho\` đọc, có bài quét (điểm V3 của lượt ba, điểm nhỏ của lượt bốn). Chữ "ô người trống" ở trên nay đọc là ô `ma_nguoi` trống. Ngoại lệ thứ hai (lối riêng của khoá của lõi) có thêm đường tạo lần đầu ghi ở mục 1: khác lối của Sổ người, lối đó được tạo tệp, nhưng chỉ trong đúng điều kiện "chưa có Chủ, chưa có kho khoá hay kho khoá trống, chưa có tệp chìa", và chỉ bước cài đặt tại máy gọi (phiên 1.6f).
- Quyền tệp (theo người kiểm an toàn, mục NÊN SỬA 10; phiên nối 1.6d sửa): ngoài danh sách quyền, trên Windows xét cả chủ của tệp, vì chủ tệp luôn tự cấp lại quyền được; xét thêm tệp `-wal`, `-shm`, các bản `.truoc-*`, `thung_rac\`, `cau_hinh.json`, thư mục chìa. Công cụ khôi phục kho gỡ `..` trước khi so đường dẫn. Bản sửa 6: công cụ khôi phục cũng so gốc khi kiểm dấu niêm của người gọi (phiên ngắn của lát 1.6, phần còn sót của điểm M2 lượt kiểm an toàn thứ hai).
- Dấu niêm trên ngữ cảnh người (người kiểm an toàn, mục NÊN SỬA 1 và điểm L2; phiên nối 1.9e, điều phối quyết ngày 20/12). Hôm nay `mo.py` và mọi rào "phải đưa `NguCanhNguoi`" tin ngữ cảnh bên gọi đưa: code trong cùng tiến trình dựng tay một ngữ cảnh cấp chu, hay mang mã của anh hoặc mã một Quản lý thật (mã nằm trong vết, không phải bí mật), là qua, kể cả ở chỗ đã tra lại sổ. Luật: `NguCanhNguoi` mang ô `dau`, là HMAC-SHA-256 trên mọi ô còn lại của ngữ cảnh (bản sửa 6: và trên gốc dữ liệu của Sổ người đã đóng; phép kiểm còn đòi đúng đối tượng đã được đóng dấu, xem đoạn "Dấu niêm gắn gốc" ngay dưới). Khoá của dấu do chính `loi\hop_dong\m1_nguoi.py` sinh ngẫu nhiên ở lần dùng đầu, chỉ sống trong bộ nhớ, không ghi ra đâu; không có hàm đặt khoá, không có hàm đọc khoá; hàm giúp của bài gọi hàm đóng dấu, không cầm khoá. Chỉ Sổ người đóng dấu, và chỉ ở ba chỗ dựng ngữ cảnh từ sổ: `nhan_dien`, `chon_bo_nao` (gọi lại `nhan_dien`), đường dựng Chủ đầu tiên. `theo_bo_nao` kiểm dấu của ngữ cảnh nhận vào trước, rồi mới đóng dấu ngữ cảnh trả ra. Mọi hàm nhận `NguCanhNguoi`, không sót hàm nào, kiểm dấu trước khi làm gì và từ chối dấu trống hay sai: `mo.can_nguoi` (thùng rác, kho khoá, công cụ khôi phục đã đi qua hàm này), ghi cấu hình từ lần hai, Sổ vết (`vi_sao`, `xoa_chu`, `rut_gon`), quyền xem (`mo_xem`, `dat_cho_chu_xem`), và mọi hàm của Sổ người nhận ngữ cảnh (`moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo`, `khoa_nguoi`, `thu_hoi_cua_vao`, `tao_bo_nao`, `dat_bo_nao_mac_dinh`, `theo_bo_nao`). Bản sửa 6: `mo_phien` không còn là hàm của Sổ người và không nhận ngữ cảnh; nó thuộc lối đăng nhập, xem đoạn "Dấu niêm gắn gốc" ngay dưới. Ba bài quét giữ, trên mọi thư mục sản phẩm chứ không chỉ `loi\`: hàm công khai nào có tham số kiểu `NguCanhNguoi` mà không gọi phép kiểm dấu là đỏ; ngoài `loi\nguoi\so.py` và chính tệp định nghĩa, không tệp nào gọi hàm đóng dấu; tệp sản phẩm không nhập `kiem_thu`. Bản giả nằm trong cây sản phẩm nên không cầm hàm đóng dấu: `SoNguoiGia` và thế giới giả nhận một hàm đóng dấu do bài đưa vào lúc dựng (được trống; trống thì ngữ cảnh của bản giả không có dấu và chỉ dùng được với bản giả). Phiên 1.9e KHÔNG thêm hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình: chưa có Sổ việc thì chưa có bằng chứng bền nào để dựng, và một hàm nhận mã người rồi trả ngữ cảnh có dấu là trao ngữ cảnh cấp chu cho bất cứ ai cầm Sổ người. Lát 3.1 (Sổ việc) đề nghị hàm đó, điều phối duyệt, kiểm an toàn soát; điều kiện tối thiểu: chỉ dựng từ một dòng việc có thật, `tai_may` luôn sai, cấp tra lại sổ lúc dựng, qua cổng một ngăn, có dòng vết, và một bài quét giữ rằng chỉ Sổ việc và lịch việc hệ thống gọi. Dấu không có hạn: tầng kho không tra sổ, nên ngữ cảnh đã đóng dấu của một người vừa bị khoá hay hạ cấp còn mở được sổ bộ não cho tới khi tiến trình khởi động lại. Cái giữ: cửa vào gọi `nhan_dien` ở mỗi lượt và không giữ ngữ cảnh qua lượt (lát 1.10 và 1.11 có bài giữ), và khoá một người thì phiên của người đó bị thu hồi cùng lúc. Phải xong trước khi lát 1.10 mở cổng; từ lát 2.1 mọi cơ chế mới theo cùng luật. Điều dấu niêm không chặn được, nói thật: code cùng tiến trình CỐ Ý (nó đọc được khoá đang sống trong bộ nhớ, hay gán đè hàm kiểm); kín hẳn chỉ khi có ngăn ở Phần 14. Trước Phần 14 không có code lạ nào chạy trong tiến trình lõi (câu 220: MCP tự viết chưa bật).

**Dấu niêm gắn gốc, lối đăng nhập, một gốc một Sổ người (bản sửa 6, 20/12/2026).** Đoạn này ghi thành chữ cách code đã đóng các đường vượt rào của lượt kiểm an toàn thứ hai (M1 tới M5), thứ ba (V1 tới V4) và điểm nhỏ của lượt bốn: phiên nối 1.9f, 1.9g, hai phiên ngắn của lát 1.6 và lát 1.7. Không đổi tính năng nào.
- Dấu gắn với gốc dữ liệu. Hai hàm của `loi\hop_dong\m1_nguoi.py` là `dong_dau(ngu_canh, goc)` và `kiem_dau(ngu_canh, goc)`; dấu là HMAC-SHA-256 trên mọi ô còn lại của ngữ cảnh và trên chuỗi gốc. Sổ người đóng dấu kèm gốc của kho nó đang mở; đường dựng Chủ đầu tiên kèm `goc_that()` của nơi dữ liệu. Mọi tầng thật kiểm dấu kèm gốc đang thao tác: `mo.can_nguoi(nguoi, goc)` (mọi lối mở kho), bốn hàm thùng rác, kho khoá (`mo_kho_khoa`, `tao_chia`, `KhoKhoa`), công cụ khôi phục, ghi cấu hình (gốc là thư mục thật chứa tệp), Sổ vết (`vi_sao`, `xoa_chu`, `rut_gon`), quyền xem, và mọi hàm của Sổ người nhận ngữ cảnh. Ngữ cảnh do Sổ người của gốc khác đóng dấu (kho thử, một gốc thật khác, kể cả khi mang cùng mã người) bị từ chối với lời "ngữ cảnh do Sổ người của gốc dữ liệu khác đóng dấu". Một bài quét giữ: trong code sản phẩm không chỗ nào gọi phép kiểm dấu hay hàm đóng dấu mà không đưa gốc.
- Dấu nhớ đúng đối tượng đã đóng. Máy dấu nhớ theo danh tính đối tượng (quên khi đối tượng không còn ai giữ) và `kiem_dau` chỉ nhận đúng đối tượng đó. Bản chép (`copy`, `deepcopy`, `pickle`), bản `dataclasses.replace`, bản dựng lại từ chữ in ra hay từ dữ liệu thô của `xuat` đều bị từ chối, dù đủ ô và đúng dấu. Hệ quả cho mọi lát sau: ngữ cảnh không chép được, không cất được qua lượt, không đi được sang tiến trình khác; muốn sang bộ não khác thì gọi `theo_bo_nao`. Ô `dau` không hiện trong chữ in ra của ngữ cảnh (`repr`, `str`, dòng nhật ký). Hàm `xuat` của `loi\hop_dong\chung.py` còn mang ô đó; chữ ấy không dùng lại được, nhưng vẫn là hở đã nhận, và lát 1.10 không ghi ngữ cảnh xuống sổ hay nhật ký.
- `Kho` và Sổ vết. `mo.py` nhớ các `Kho` nó đã trả theo danh tính đối tượng; `la_kho_thu`, `don_wal`, `SoNguoiThat`, `SoVetThat`, `KhoKhoa` chỉ nhận đúng đối tượng đó. `Kho` không còn ô `nguoi`: chỉ có `ma_nguoi` và `cap`. `SoVetThat` không có ô `kho` công khai và không phát `Kho` của nó; hàm `ve_kho()` chỉ trả bộ (loại, của ai, gốc, đường). Sổ người không có ô công khai `kho`, `so_vet`. Có bài chạy thật: không ô công khai nào của các lớp sản phẩm, và không hàm công khai cấp module nào của `loi\kho\`, `loi\vet\`, `loi\nguoi\` nhận một `Kho`, một Sổ vết hay Sổ người mà trả ra một ngữ cảnh có dấu hay một lối đăng nhập.
- Lối đăng nhập. `mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach, thanh_vien_nhom, ky)` trả hai thứ: (Sổ người, lối đăng nhập). Hàm `mo_phien(nguoi, dau_hieu, thiet_bi, luc)` thuộc lớp `LoiDangNhap`, không thuộc Sổ người: Sổ người mà mọi tầng cầm không có hàm mở phiên. Chỉ lối khởi động gọi `mo_so_nguoi`, đúng một lần cho một gốc, và trao CHÍNH đối tượng lối đăng nhập đó cho tầng đăng nhập (`loi\nguoi\dang_nhap\`, lát 1.11): không bọc, không chép, không trao cho tầng nào khác. `mo_phien` chỉ chạy trên đúng đối tượng `mo_so_nguoi` đã phát: gọi hàm của lớp với một vật giả, một đối tượng dựng không qua hàm dựng, một bản chép hay một lớp con (lớp này không có lớp con) đều bị từ chối; lối đăng nhập không giữ Sổ người ở ô nào của nó. `mo_phien` không xác thực gì và không nhận ngữ cảnh: biết chắc người đang đăng nhập là ai (mật khẩu, hai lớp, mã dùng một lần của lối mở tại máy) là việc của tầng đăng nhập, TRƯỚC khi gọi. Nó đi qua cổng một ngăn như `nhan_dien`, ghi một dòng vết loại doi_quyen ở cửa web, trả mã phiên.
- Nơi đặt code (điều phối đã nhận 20/12). Hai bài quét đã có trong kho code chỉ cho gọi `mo_so_nguoi` và `dung_chu_dau_tien` dưới `loi\may_chu\`, và chỉ cho gọi `mo_phien` dưới `loi\nguoi\dang_nhap\` và `loi\may_chu\`. Sơ đồ ở đầu mục này trước nay chỉ có `may_chu\khung\` ở gốc kho code, nên đặt lối khởi động ở đó thì hai bài quét ấy đỏ. Để chữ khớp bài: lối khởi động và cửa vào của lõi (mở kho, lấy khoá của lõi, mở Sổ người, giữ lối đăng nhập, nhận diện mỗi lượt) nằm ở `loi\may_chu\`; `may_chu\khung\` là khung FastAPI, chỉ gọi vào đó; bước cài đặt tại máy cũng là một tệp riêng ở `loi\may_chu\`; `dung\chay.py` chỉ đọc cờ rồi gọi vào `loi\may_chu\`, không tự gọi các hàm trên. Thư mục `dung\` đứng ngoài các bài quét sản phẩm, nên lát 1.10 thêm riêng `dung\chay.py` vào các bài quét này.
- Mời, đặt cấp, gắn lối vào, cho phép nhóm cho người khác Chủ: chỉ khi Chủ ngồi ở cổng tại máy, ở kho thật lẫn kho thử, cả khi ngăn đã xong (câu 256; kế hoạch, bài T1.29; code phiên 1.9f). Tạo bộ não mới trên kho thật cũng chỉ tại máy (câu 253; code chưa làm, phiên nối 1.9h). Lấy bớt quyền trên kho thật (khoá người, thu hồi cửa) vẫn làm được từ ngoài, vì hạ quyền phải có hiệu lực ngay.
- `don_rac` chỉ nhận Sổ vết thật: đúng kiểu `SoVetThat`, không lớp con, dựng trên một `Kho` do `mo.py` trả, và là Sổ vết của đúng sổ đang dọn ở đúng gốc; dòng vết của lần dọn được ghi bằng hàm `ghi` của lớp.
- Hở đã nhận quanh các luật này, nói thật (danh sách đủ, kèm lát đóng, ở `sua-thiet-ke-6.md`): `dong_dau` là hàm công khai của hợp đồng, gọi thiếu gốc thì ra ngữ cảnh mọi gốc đều nhận (hàm giúp của bài dùng kiểu đó; bài quét giữ rằng sản phẩm gọi bốn chỗ, chỗ nào cũng đưa gốc); `nhan_dien` tin dấu hiệu của bên gọi, mà số Telegram, Zalo không bí mật, nên code cầm Sổ người gọi được `nhan_dien` với dấu hiệu của Chủ và ra ngữ cảnh cấp chu không tại máy (lát 1.10 có bài quét: chỉ tệp cửa vào gọi `nhan_dien`); mọi tên gạch dưới với tới được từ code cùng tiến trình cố ý; một tiến trình con mở được Sổ người riêng trên cùng tệp. Kín hẳn ở Phần 14.

**Tệp cấu hình (bản sửa 5; mã 32.36).** `cau_hinh.json` giữ cài đặt của máy (cổng, đường dẫn, nấc cài đặt chung). Ghi: tệp tạm cạnh nó, `fsync`, `os.replace`, giữ ba bản (bản đang dùng, `.truoc1`, `.truoc2`); cấu hình trống bị từ chối, cả lần đầu. Đọc: hỏng thì lùi về bản gần nhất còn đọc được và báo; cả ba hỏng là lỗi `CauHinhHong`, chưa từng có là `ChuaCoCauHinh`; không bao giờ trả cấu hình trống, không trộn giá trị mặc định; bản hỏng được giữ lại dưới tên `<tệp>.hong-<8 chữ vân tay>`. Đọc không đòi `NguCanhNguoi`, vì cấu hình được đọc lúc khởi động, trước khi có người nào; đổi lại, tệp này không bao giờ chứa bí mật (bí mật ở `khoa.sqlite`) và không chứa dữ liệu của người hay của bộ não. Ghi thì đòi `NguCanhNguoi` cấp chu, trừ đúng lần ghi đầu tiên: khi chưa có tệp cấu hình nào (kể cả bản `.truoc`, bản `.hong`), bước cài đặt tại máy ghi mà không đòi người, vì cấu hình cổng phải có trước khi có người nào (điều phối đã duyệt; code hiện chưa đòi, phiên nối 1.6d sửa). Chỉ nội dung hỏng mới được lùi về bản trước; bản đang dùng không mở được sau đủ sáu lần đọc (bị khoá) thì dừng và báo, không lùi, vì bản trước có thể mang mức rộng hơn bản đang dùng (người kiểm an toàn, mục NÊN SỬA 12; code hiện đang lùi, phiên nối 1.6d sửa). Mỗi lần ghi cấu hình có một dòng vết loại doi_cai_dat, do bên gọi ghi trước khi ghi tệp. Bản sửa 6, theo code phiên 1.6d, 1.9f, 1.9g (điểm M3 của lượt kiểm an toàn thứ hai, điểm V4 của lượt ba): hàm ghi so đường thật của hệ tệp, không so chữ. Tên kết thúc bằng dấu chấm hay dấu trắng, tên mang dấu ngã hay dấu hai chấm, đường bắt đầu bằng hai gạch chéo bị từ chối; tên trùng một tệp đang có (không phân biệt hoa thường, hoặc hệ tệp nói là cùng một tệp) được đổi về đúng tên trên đĩa trước khi xét. Lần ghi đầu không đòi người chỉ dành cho ĐÚNG tệp chính `cau_hinh.json`, khi chưa có tệp cấu hình nào; mọi tên khác luôn đòi người cấp chu. Tên của bản dự phòng (`.truoc1`, `.truoc2`), bản hỏng (`.hong-...`) và tệp tạm không bao giờ là đích ghi của hàm công khai, có người hay không: các bản đó chỉ do phép xoay ba bản đặt. Bản dự phòng gần nhất bị khoá cũng dừng, như bản đang dùng. Dấu niêm của người ghi được so với gốc là thư mục thật chứa tệp. Bước cài đặt của lát 1.10 là chỗ duy nhất gọi hàm ghi mà không đưa người.

**Thùng rác (bản sửa 5; câu 72, 85, 234).** `loi\kho\rac.py` là chỗ duy nhất được bỏ dữ liệu của người, với bốn hàm `bo_vao_rac`, `lay_lai`, `liet_ke_rac`, `don_rac`, cho bốn loại món: hoi_thoai, tep, ghi_chu, bo_nao. Ngoài `loi\kho\` không tệp sản phẩm nào xoá thẳng tệp hay dòng (bài quét của lát 1.7).
- Tệp và ghi chú chuyển sang `thung_rac\<bo_nao>\<mã món>\`, đo số tệp và dung lượng trước và sau rồi mới bỏ bản cũ. Hội thoại chỉ bị đánh dấu bằng dòng `rac`, bản ghi không bị sửa cho tới hạn. Cả bộ não thì chuyển nguyên thư mục, dòng `rac` nằm ở kho hệ thống.
- Ai được bỏ một món là việc của Cửa quyền (Phần 2). Nhưng ranh giới bộ não kín (câu 11) phải giữ ngay ở kho, không chờ Cửa quyền (người kiểm an toàn, điểm L5, đã chạy thật: một ngữ cảnh cấp khach của bộ não này bỏ được cả bộ não khác vào thùng rác). Sàn ở tầng kho, phiên nối 1.7c sửa: chỉ bỏ được món của đúng bộ não mình đang ở, trừ người có cấp chu; món loại bo_nao chỉ ngữ cảnh cấp chu bỏ được; cấp khach không bỏ được món nào. Hai điều sau là cách tạm, chặt nhất: bảng quyền của thiết kế cho ai xoá bộ não, khách xoá được gì thì lát 2.2 và 10.2 nới theo, không tự nới.
- Ai lấy lại được (câu 234, trong hạn 30 ngày): người đã xoá món đó; người tạo ra món đó; Quản lý của đúng bộ não của món; người có cấp chu, kể cả đang ở bộ não khác. Người có cấp Chỉ hỏi mà chính là người xoá hay người tạo thì cũng lấy lại được, đúng chữ câu 234. Ai lấy lại được món nào thì thấy món đó trong danh sách; người khác không thấy.
- Khách không lấy lại được gì, kể cả món do chính khách đó tạo; khách vẫn thấy món do chính mình xoá. Đây là cách chặt hơn chữ câu 234, điều phối đã nhận 19/12; lát 10.2 soát lại khi có màn hình, đụng thứ anh thấy thì hỏi anh. Người tạo là zero thì không ai lấy lại bằng tư cách người tạo.
- Lấy lại cả một bộ não đã bỏ (câu 244, làm rõ câu 234): chỉ người có cấp chu. Quản lý vẫn lấy lại được chat, tệp, ghi chú trong bộ não của mình. Code phiên 1.7b đang cho cả Quản lý của bộ não đó lấy lại bộ não; phiên nối 1.7c sửa.
- Chỗ cũ đang có thứ khác thì không ghi đè, món ở lại thùng rác (`ChoCuDaCo`). Quá hạn thì `HetHan`.
- `don_rac` xoá hẳn món tới hạn, cũ trước, mỗi món đúng một dòng vết loại xoa, ghi vết trước rồi mới xoá; không ghi được vết thì không xoá. Chỉ ngữ cảnh cấp chu gọi được: việc hệ thống mang ngữ cảnh của người có la_chu (M1). Đích xoá phải nằm hẳn trong `thung_rac\<bo_nao>\`, không là lối tắt hay lối nối. Có chạy thử và trần số món mỗi lần (C5.8). Dòng `rac` đọc lại từ sổ không được tin: trước khi làm gì với một món, mã món phải đúng khuôn `rac_` kèm ULID, `bo_nao` của dòng phải đúng khuôn và bằng đúng bộ não của sổ đang mở (với sổ hệ thống thì bằng `cho_cu`), và nền để xoá tính từ gốc dữ liệu cộng mã đã kiểm, không lấy chữ của dòng (người kiểm an toàn, điểm L5, đã chạy thật: một dòng `rac` ghi tay làm `don_rac` xoá hẳn cả thư mục `rieng\`; phiên nối 1.7c sửa). `luc` của `don_rac` chỉ lấy từ đồng hồ của Sổ việc (mục 6.0); hàm không tự chặn được giờ bịa, cái giữ là chỉ ngữ cảnh cấp chu gọi được và lát 13.3 là chỗ gọi duy nhất. Bản sửa 6, theo code hai phiên ngắn của lát 1.7: bốn hàm thùng rác so gốc khi kiểm dấu niêm ngay ở dòng đầu, trước khi mở sổ nào; `don_rac` chỉ nhận Sổ vết thật của đúng sổ đang dọn (đoạn "Dấu niêm gắn gốc" ở trên), vật giả có hàm `ghi` thì bị từ chối và không món nào bị xoá.
- Dòng `rac` không bao giờ bị xoá: món đã lấy lại hay đã dọn chỉ đổi `trang_thai`.
- Còn mở, đã ghi vào `danh-sach-lat.md` cho lát nhận: tin nhắn con của hội thoại tới hạn và hội thoại ở ngăn riêng (lát 5.12, hoặc lát nào dựng bảng `hoi_thoai` trước); thùng rác riêng của một bộ não đã vào rác (lát 10.2); soát tệp mồ côi sau khi máy tắt giữa chừng (lát 13.3); đường Zero tự bỏ tệp tạm theo bảng `tep_tam` (lát 2.10).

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
| `uv run dung\chay.py --thu` | Mở Zero với dữ liệu mẫu ở `D:\ZeroDuLieu-thu\`. Bản sửa 5: `--thu` chỉ chọn gốc dữ liệu đó; kho có phải kho thử không do luật "Kho thật và kho thử" ở mục 2 quyết, không do cờ này | |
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

**Bản sửa 4 (15/12/2026)** ghi vào đây những chỗ lát 1.3b và 1.4 thấy chữ còn vênh hay thiếu (`D:\Zero\phieu\ban-giao-1-3b.md` điểm V1 tới V11, `ban-giao-1-4.md` điểm W1 tới W11, `ban-giao-1-5.md` điểm N3 và mục "Em tự chọn trong bản giả"), năm câu trả lời của anh ở câu 227 tới 231, các quyết định kỹ thuật phiên điều phối đã nhận, và những chỗ code đã ép chặt hơn chữ, để chữ và code khớp nhau. Không thêm, không bớt màn hình hay việc Zero làm được; có mấy chỗ cách chạy khác đi, kê ở `sua-thiet-ke-4.md` mục "Anh sẽ thấy khác gì" (luật đạt bài của câu 227, 228; ai bấm thẻ nhân viên trực và thẻ "chính họ", câu 229, 231; thẻ đã bấm mà chưa chạy, câu 230; trần 60 và sàn 10 của ngưỡng đầy). Một trường đổi tên (`YeuCauViec.cac_muc`); kiểu `KetQuaBo` thêm bốn trường và `CaThu` thêm một trường để luật đạt bài ghi được thành dữ liệu; `LY_DO_CONG` thêm hai tên cho thẻ đã bấm mà không chạy được nữa; chín trường của `HienChuong` được rỗng để bản còn dở lưu được; `LOAI_CON_TRO` thêm loại viec cho nguồn của khối mục tiêu; giao diện thêm ba hàm lát 1.5 thấy thiếu (`doc_the`, `quet_han` của M3, `chay_sau_the` của M6) và M7 thêm hàm thuần `bai_dat`. Chỗ có ghi "(bản sửa 4)" là chỗ đổi. Từng điểm, nguồn và tệp code phải đổi: `sua-thiet-ke-4-chi-tiet.md`.

**Bản sửa 5 (19/12/2026)** ghi vào trang này những điểm chờ của bốn lát 1.6, 1.7, 1.8, 1.9 (`D:\Zero\phieu\ban-giao-1-6.md` 8 điểm, `ban-giao-1-7.md` 7 điểm và mục 1.7b, `ban-giao-1-8.md` 14 điểm và mục 1.8b, `ban-giao-1-9.md` 18 điểm), các câu trả lời của anh ở câu 234, 235, 236 và 237 tới 249, các quyết định phiên điều phối đã ghi ngày 19/12 trong `so-tien-do.md`, và báo cáo kiểm độc lập về an toàn `kiem-an-toan-1-6-toi-1-9.md` (7 điểm lọt đã chạy thật, 15 điểm nên sửa; kết luận chưa đạt để dựng máy chủ lên trên). Chỗ ghi "người kiểm an toàn" là luật viết ra từ báo cáo đó; phần lớn là điều code hôm nay chưa làm, phiên nối nào sửa thì ghi ngay tại chỗ. Chỗ đổi nằm ở mục 1 (phần giữ chìa để sau), mục 2 (gốc dữ liệu, kho thật và kho thử, bảng trong từng tệp kho và tệp đổi khuôn, ai mở được kho nào, tệp cấu hình, thùng rác), mục 4 (lệnh `--thu`), M1 (dòng báo lần đầu, người không rõ là ai, bộ não mặc định, cờ cho chủ xem, khoá của lõi, ai mở xem được gì) và M8 (mốc cuối, rút gọn, xoá chữ, che theo đích, ai xem vết). Hợp đồng đổi bốn chỗ: `NguCanhNguoi` thêm ô `dau` (dấu niêm); giao diện `SoNguoi` thêm hàm `da_thay_bao_xem` và hai lỗi có tên; lời chú của `kiem_chuoi`; lời tả của rút gọn. Không trường nào của bản ghi đổi tên hay đổi kiểu; vân tay của dòng vết không đổi. Chỗ có ghi "(bản sửa 5)" là chỗ đổi. Chỗ ghi "cách tạm" là chỗ code của phiên nối mới làm được một phần của luật, phần còn lại ghi rõ lát nào làm. Từng điểm, nguồn và tệp code phải đổi: `sua-thiet-ke-5-chi-tiet.md`.

**Bản sửa 6 (20/12/2026)** không thêm, không đổi tính năng nào: nó cho chữ của trang này khớp với code sau các phiên nối 1.6b tới 1.9g và bốn lượt kiểm an toàn (`D:\Zero\phieu\kiem-an-toan-1-6-toi-1-9.md`, `kiem-an-toan-luot-2.md`, `kiem-an-toan-luot-3.md`, `kiem-an-toan-luot-4.md`; lượt bốn kết luận đạt để dựng lát 1.10 sau một điểm nhỏ, đã sửa). Chỗ đổi nằm ở mục 1 (việc thêm của phiên giữ chìa 1.6e), mục 2 (sơ đồ thư mục, gốc dữ liệu, kho thật và kho thử, tệp đổi khuôn, ai mở được kho nào, đoạn mới "Dấu niêm gắn gốc, lối đăng nhập, một gốc một Sổ người", tệp cấu hình, thùng rác), M1 (cổng một ngăn, người không rõ là ai, mời và đặt cấp, khoá của lõi, ô `dau`, ai mở xem được gì, hàm mở phiên) và M8 (lối khách xin xoá, dòng giữ 5 năm, mốc cuối, che theo đích). Hợp đồng viết lại theo code ở bốn chỗ: ô `dau` của `NguCanhNguoi` kiểu chu, không hiện trong chữ in ra; hai hàm đóng và kiểm dấu của `m1_nguoi.py` nhận thêm gốc dữ liệu; `mo_so_nguoi` trả (Sổ người, lối đăng nhập) và hàm mở phiên thuộc lối đăng nhập; `xoa_chu` với lý do `khach_xin_xoa` không còn nhận danh sách mã việc. Chỗ có ghi "bản sửa 6" là chỗ đổi. Câu 251 tới 257 của anh (20/12) đã ghi vào đúng các chỗ đó. Từng điểm, nguồn và danh sách hở đã nhận: `sua-thiet-ke-6.md`, `sua-thiet-ke-6-chi-tiet.md`.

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

**Tiền.** Kiểu `Tien`: `so: so`, `loai_tien: chon(VND, USD)`. VND tính bằng đồng. USD tính bằng phần triệu đô (50 đô là `so` 50.000.000), vì một lượt gọi model thường dưới một xu. Đổi giá của hãng ra `so` thì luôn làm tròn lên, ở từng dòng ghi (`vet.tien`, `lan_chay.tien`, tiền giữ chỗ trước khi gọi), để tổng không bao giờ đếm thiếu so với trần API, ngân sách tiền của việc và mốc báo 80%. Số tiền không âm: chi, hoàn, giảm là loại hành động, không phải dấu. Hàm đổi giá của hãng ra `Tien` chưa nằm trong hợp đồng của lát 1.3, 1.4 (bản sửa 4): lát bộ nối đầu tiên cần nó thì thêm một hàm ở `chung.py`, làm tròn lên như trên, điều phối duyệt. Hợp đồng không đổi tiền; hai `Tien` khác loại không so được, và Cửa quyền coi là "không đổi ra đồng được" (phải gõ mã).

**Con trỏ.** Kiểu gốc `ConTro`: `loai: chon(LOAI_CON_TRO)`, `ma: chu`, `van_tay: van_tay`, `ung_dung?: ten` (chỉ với loại tep và chỉ ở trường đính kèm, xem "Tệp đính kèm" dưới đây; ở mọi chỗ khác phải trống). `LOAI_CON_TRO` = lan_goi, tep, phieu_kiem, tin, phieu_loi, ngu_canh, the, muc_viec, ban_luu, tri_nho. Với `tep` thì `van_tay` là vân tay nội dung tệp, và `ma` tính từ một trong ba gốc, tuỳ trường: gốc bộ não, là `bo_nao\<mã>\tep\` (đường dẫn tương đối); thư mục việc, là một thư mục kê ở `ranh_gioi.thu_muc` của việc, nơi việc trên máy làm, không phải một nhánh của `D:\ZeroDuLieu\` (đường dẫn đủ, kho kiểm lúc ghi là nằm trong danh sách đó); và `ket_qua_dai\`, chỉ cho trường `lan_goi.ket_qua_dai` (đường dẫn tương đối từ `D:\ZeroDuLieu\ket_qua_dai\`); với bản ghi thì `ma` là mã của nó, `van_tay` là vân tay của bản ghi lúc ghi con trỏ. Mỗi trường chỉ nhận một phần của danh sách, ghi ở khối Kiểu. Không trường con trỏ nào nhận chữ tự do. Sản phẩm đem kiểm, đầu vào và đầu ra của bước, nguồn của khối, tệp đính kèm không phải bằng chứng nên dùng `ConTro`. Bản sửa 4 thêm vào `LOAI_CON_TRO` một tên: viec. Tên này ghi ở câu riêng, câu kê mười tên ở trên giữ nguyên từng chữ, để bài T1.21 đang đọc câu đó vẫn xanh cho tới khi phiên 1.3c thêm tên vào `chung.py` và sửa bài đọc cả hai câu, đòi đủ 11 tên. Loại viec chỉ trường `Khoi.nguon` nhận, và chỉ ở khối cuối: khối mục tiêu của lượt không có tin.

**Tệp đính kèm.** Mọi trường đính kèm của mục 6 (`the.dinh_kem`, `tin.dinh_kem`) là danh sách `ConTro` loại tep, không bao giờ là chữ tự do, và không thêm loại con trỏ mới. Mỗi phần tử là đúng một trong hai dạng. Dạng một, tệp trong bộ não: `ung_dung` trống, `ma` là đường dẫn tương đối tính từ gốc bộ não, `van_tay` là vân tay nội dung tệp. Hợp đồng từ chối đường dẫn tuyệt đối, có tên ổ đĩa, bắt đầu bằng gạch chéo hay gạch chéo ngược (kể cả đường mạng), hay có đoạn `..`; kho kiểm lúc ghi rằng đường dẫn sau khi giải hết liên kết vẫn nằm trong thư mục của đúng bộ não đó, ra ngoài là từ chối. Dạng hai, đối tượng của một ứng dụng đã nối: `ung_dung` là tên kết nối (bộ não phải có dòng `muc_ung_dung` cho nó, kho kiểm lúc ghi), `ma` là mã của đối tượng ở ứng dụng đó, ví dụ `ung_dung` drive, `ma` dr_02; `van_tay` là vân tay nội dung Cổng đọc được từ ứng dụng lúc ghi con trỏ, không đọc được thì không ghi được con trỏ. Code điền cả hai dạng, model không viết: với thẻ và với tin Zero gửi đi thì từ tham số thật của lời gọi; với tin người hay khách gửi tới thì cửa vào lưu tệp vào `tep\` của bộ não trước, rồi điền dạng một. `the.dinh_kem` nằm trong vân tay của thẻ, nên đổi tệp hay đổi nội dung tệp là thành thẻ khác. Hai trường chỉ khác nhau một chỗ (bản sửa 4): `the.dinh_kem?` là `ds1`, thẻ không có tệp thì để trống, không ghi danh sách rỗng; `tin.dinh_kem` là `ds`, bắt buộc và được rỗng. Phần tử của cả hai đi qua cùng một phép kiểm và nhận cả hai dạng; riêng tin có `nguoi_gui` loại nguoi, khach chỉ mang dạng một, đúng câu trên: cửa vào đã lưu tệp vào bộ não trước khi ghi tin.

**Bằng chứng.** `BangChung` là `ConTro` dùng làm bằng chứng, nguồn của con số hay dẫn chứng (`muc_viec.bang_chung`, `the.bang_chung`, `goi_y.bang_chung`, `SoLieu.nguon`, `phieu_kiem.dan_chung`), và chỉ nhận năm loại: lan_goi, tep, phieu_kiem, tin, phieu_loi; `muc_viec.bang_chung` vẫn chỉ nhận ba loại đầu. Ba luật, kho kiểm lúc ghi: (1) lời của Zero không phải bằng chứng, không phải nguồn của con số: `BangChung` loại tin không bao giờ trỏ tới tin có `nhan_nguon` là loi_zero; (2) chỗ đòi lời của người thật thì tin phải là loi_nguoi: bằng chứng loại tin của thẻ ở những dòng bảng "Bằng chứng của thẻ" (M3) ghi loi_nguoi, bằng chứng của gợi ý từ doc_lai_chat, và mọi trường `tin_goc` (`YDinh`, `the`, `quyet_dinh`, `tri_nho`); (3) `BangChung` loại lan_goi phải trỏ tới lời gọi ở trạng thái xong.

**Ai.** Kiểu `Ai`: `loai: chon(nguoi, khach, zero, chuyen_gia, team, du_an, ca_bo_nao)`, `ma?: chu`. `ma` là mã của người, khách, chuyên gia (đối tượng của `ban_luu`), phòng Team (`ma[hoi_thoai]`), dự án; trống khi `loai` là zero hoặc ca_bo_nao, bắt buộc với loại còn lại. Mỗi trường chỉ nhận một phần của danh sách, ghi ở khối Kiểu. Tiền tố của `ma` theo `loai` (bản sửa 4), kiểm một chỗ ở chính kiểu `Ai`, cho mọi trường mang `Ai`: nguoi là `ma[nguoi]`, khach là `ma[khach]`, team là `ma[hoi_thoai]`, du_an là `ma[du_an]`, chuyen_gia là `chuyen_gia_` kèm 26 chữ ULID (mã đối tượng của `ban_luu` loại chuyen_gia).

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

Ba luật của vân tay (bản sửa 4). (1) Trường `van_tay` của `khuon`, `goi_y`, `ban_luu`, `ngu_canh`, `vet`, và của `the` không có `lan_goi`, phải bằng đúng vân tay tính lại trên các trường của bảng trên; lệch là hợp đồng từ chối. (2) Thẻ có `lan_goi`: `van_tay_cua(tham_so)` của lời gọi đang chờ ghép vào cùng đối tượng với các trường nội dung, dưới khoá `van_tay_tham_so`, rồi mới băm; hàm là `van_tay_the(the, van_tay_tham_so)`. Hợp đồng không tự mở được lời gọi, nên phần khớp của thẻ loại này do kho kiểm lúc ghi. (3) Con trỏ tới một bản ghi phải mang `ma` có đúng tiền tố của bảng nêu ở `loai`.

**Tham số và lược đồ.** Kiểu `ThamSo`: cây JSON (đối tượng có khoá là chữ, danh sách, `chu0`, số, `dung_sai`, trống), sâu nhiều nhất 6 tầng (bản sửa 4: một tầng là một lớp đối tượng hay danh sách lồng nhau; giá trị trần như chữ, số, đúng sai không tính là một tầng). Tham số được có số lẻ (như phần trăm) và không có trần độ dài riêng: trần 50.000 chữ của câu 200 chỉ áp cho kết quả công cụ. Riêng tham số mà hồ sơ công cụ khai là số tiền (`o_so_tien`) phải là số nguyên. Kiểu `LuocDo`: một `ThamSo` viết theo JSON Schema, chỉ dùng `type`, `properties`, `required`, `enum`, `items`, `description`, `additionalProperties: false`. Khoá ngoài bảy khoá đó bị từ chối ở mọi tầng của lược đồ, và `additionalProperties` có mặt thì chỉ được là sai (bản sửa 4).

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
  mui_gio: chu               # tên IANA; mặc định Asia/Ho_Chi_Minh. Bản sửa 4: hợp đồng chỉ kiểm là chữ; lát tính giờ chạy kế tiếp (Phần 3)
                             # tra tên trong bảng múi giờ, tên không có thật là TuChoi, không lặng lẽ đổi về mặc định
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
- `nguoi`: ten, trang_thai (dang_dung, khoa, nghi), luc_nghi?, han_xoa_rieng? (luc_nghi cộng 90 ngày), la_chu (đúng một người), hai_lop (bật hay chưa), luc_thay_bao_xem? (giờ đã thấy dòng cố định "Chủ hệ thống xem được nội dung trong Zero"; trống thì chưa dùng được cửa nào). Bản sửa 5: luật này áp cho mọi người, kể cả người có la_chu (T1.27: không cài đặt nào, kể cả của anh, tắt được dòng này); ai chưa có giờ đó thì `nhan_dien` báo lỗi `ChuaThayBaoXem`, cho tới khi cửa vào đã hiện dòng cố định và gọi `da_thay_bao_xem`. Giờ ghi một lần, không ghi đè
- `tep_tam`: duong_dan, lan_chay, van_tay. Zero chỉ tự bỏ vào thùng rác những tệp có dòng ở đây và vân tay còn khớp
- `cua_vao`: nguoi, loai (web, telegram, zalo_bot, khoa_ai, claude_code), dinh_danh (băm với khoá), luc_thu_hoi?, bo_nao_dang_chon? (chỉ với `zalo_bot`, một bot chung cho mọi bộ não: người ở nhiều bộ não chọn bằng lệnh ngắn; trống mà người ở nhiều bộ não thì hỏi lại, không đoán)
- Hằng `CUA` ở `loi\hop_dong\cua.py`, danh sách cửa vào duy nhất (212): người trong Zero `web`, `telegram`, `zalo_bot`, `khoa_ai`, `claude_code`; khách `zalo_oa`, `messenger`, `telegram_khach`, `zalo_ca_nhan`, `web_khach`, `binh_luan`, `threads` (bản sửa 3 thêm threads: anh đưa Threads lại bản đầu ở câu 133; hằng nay 13 tên); `bo_chay` chỉ khi bộ chạy bài chạy trên `D:\ZeroDuLieu-thu\`. `NguCanhNguoi.cua`, `tin.cua`, `vet.cua`, `the.cua_bam` chỉ nhận tên trong hằng này; `cua_vao.loai` chỉ nhận năm tên của người trong Zero, vì khách và `bo_chay` không có dòng `cua_vao` (bản sửa 3); tên khác bị từ chối ở cả hai đầu
- `nhom_zalo_bot`: ma_nhom (băm với khoá), bo_nao (đúng một), nguoi_cho_phep (la_chu), luc, luc_bo?. Nhóm không có dòng thì bot im. Hạn mức bản miễn phí (50 người, 3 nhóm, 3.000 tin gửi mỗi tháng) đếm từ `cua_vao`, bảng này và `vet`, không có bảng đếm riêng; ba mức và ngưỡng báo 80% nằm trong cài đặt của kênh, chỉ người có la_chu đổi được
- `bo_nao`: ten, chu, thu_muc
- `bo_nao_mac_dinh` (bản sửa 5, mã 12.12): nguoi, bo_nao, luc. Bộ não mặc định của từng người, mỗi người nhiều nhất một dòng; không có mặc định chung cả máy và không có mặc định ngầm. Người ở nhiều bộ não vào mà không xin bộ não nào thì `nhan_dien` dùng dòng này; chưa đặt thì trả `CanChonBoNao`. Chỉ đặt được bộ não mà người đó đang có vai. Bảng của kho, đứng ngoài `loi\hop_dong\` (giữ bảng lát 1.9 đã dựng, không thêm ô vào `nguoi`, điều phối đã duyệt). "Mặc định theo từng người" là điều phối quyết, suy từ câu 4 (mỗi bộ não tạo cho một số người dùng) và câu 11 (bộ não kín), và phiếu 1.9 mục 2 đã ghi "bộ não mặc định của từng người"; không câu nào nói nguyên văn; Javis cũ có một mặc định chung cả máy, Zero không mang
- `cho_chu_xem` (bản sửa 5): nguoi, ket_noi, bat, luc. Chỗ tạm của cờ `muc_ung_dung.cho_chu_xem` ở M2, vì lát 1.9 cần cờ này cho bài T1.31 mà bảng `muc_ung_dung` chưa được dựng. Chỉ chính người đó đặt được cho kết nối của mình, mỗi lần đặt có một dòng vết loại doi_cai_dat; mỗi lần mở xem đọc lại sổ, nên tắt là mất ngay. Lát đầu tiên dựng bảng `muc_ung_dung` (dự kiến 2.2) dời cờ về đó, bỏ bảng tạm bằng một tệp đổi khuôn và chạy lại T1.31: một cờ chỉ có một chỗ ở (P9)
- `vai`: nguoi, bo_nao, cap (quan_ly, thanh_vien, chi_hoi), bat_tat (danh sách quyền bật hoặc tắt thêm). Khách không có dòng ở đây.
- `goi`: nguoi, hang, ten, dang_dung (đúng một dòng cho mỗi người mỗi hãng, chỉ đổi khi có người bấm), ngan (một tên trong hằng `NGAN`; trước Phần 14 chỉ `chung`), thu_muc, trang_thai (da_dang_nhap, het_han, chua), het_han_khoang?. **Không có cột nào cho mã đăng nhập.**
- `model_bo_nao`: bo_nao, model_chinh?, muc_nghi?, day_du_phong? (danh sách có thứ tự), tran_api_thang? (không lớn hơn trần chung). Trống thì lấy của người, rồi của chung
- `gan_tai_khoan`: bo_nao, goi hoặc khoa_api, ai_dung (chi_chu_goi, ca_bo_nao), luc_bao_rui_ro, nguoi_gan. Có ít nhất một dòng thì bộ não chỉ chạy trong các dòng của nó
- `dong_y_dung_chung`: goi, bo_nao, chu_goi, phien (phải là phiên của chu_goi), luc, luc_rut?. Bắt buộc khi ai_dung là ca_bo_nao hoặc khi cho mượn, mà gói không phải của anh
- `cho_muon`: goi, cho_bo_nao, nguoi_bam (la_chu), luc, het_khi (co_luot_lai: tới khi có lượt lại, câu 151 chỉ cho một cách), luc_het?
- Hàm: `chon_nguon(nguoi, bo_nao) -> tài khoản hoặc KhongCoNguon`, rồi `chon_model(chat, loai_viec, bo_nao, nguoi, viec) -> model, lấy_từ_tầng_nào`. `KhongCoNguon` là chờ và báo, không phải là thử chỗ khác
- `phien`: nguoi, van_tay_phien, thiet_bi, luc_cuoi, luc_thu_hoi?
- Hằng `NGAN` ở `loi\hop_dong\ngan.py` (219): `chung` (tài khoản chạy lõi) và mọi tên ở mục 3; `NGAN_CHO`: loại lượt nào chạy ở ngăn nào khi đã có ngăn. Tên ngoài hằng bị từ chối ở cả hai đầu; hai kiểu tên theo mẫu (ngăn của người thêm sau, ngăn trình duyệt của một bộ não) theo luật đóng `ngan_cua`, `ngan_hop_le` ở khối Kiểu của M1, không thêm tên vào hằng lúc chạy (bản sửa 3)
- `kiem_ngan` (219, 220): luc, van_tay_code, ket_qua_bai (mã bài T14 và kết quả), phieu_0_2 (đạt hay không), doc_doi_chieu (sạch hay không), ky (HMAC bằng khoá của lõi). Chỉ `dung\kiem.py ngan` ghi. Hàm `ngan_da_xong() -> bool`: đúng khi có dòng ký đúng, vân tay code khớp bản đang chạy, **và** lượt tự thử ngăn của lần khởi động này đạt. Trước Phần 14 chưa có lượt tự thử nên luôn sai. Không tham số, cài đặt, biến môi trường nào làm nó đúng. Bản sửa 5, ba điều lát 1.9 đã định mà Phần 14 phải theo hoặc đổi có điều phối duyệt: (1) `ky` là HMAC-SHA-256 bằng khoá của lõi trên JSON xếp khoá của mọi ô của dòng trừ `ky`; (2) chỉ xét dòng `kiem_ngan` mới nhất; (3) `van_tay_code` là SHA-256 trên tên và nội dung mọi tệp `.py` của sản phẩm: hôm nay mới gồm `loi\`, Phần 14 phải gồm cả `model\`, `may_chu\`, `cong_ngoai\` và thư mục của các phần đã có. Hôm nay "khoá của lõi" và "lượt tự thử" trong `loi\nguoi\cong_ngan.py` là hai hàm trả trống nằm cứng trong tệp, nên `ngan_da_xong()` luôn sai; Phần 14 thay hai hàm đó. Ai sửa được code lõi thì mở được cổng: không lát nào chặn điều này bằng code, vân tay code và bộ gác là cái giữ
- Khi `ngan_da_xong()` sai, trên kho thật `nhan_dien` chỉ trả `NguCanhNguoi` cho người có la_chu; người khác nhận `ChuaMo`, có vết. Trên `D:\ZeroDuLieu-thu\` người thử chỉ vào được qua cổng tại máy (220). Bản sửa 5: kho thật hay kho thử theo hàm `la_kho_thu` ở mục 2. Khách ở mọi cửa khách nhận `ChuaMo` trước khi tra hồ sơ. Mời, đặt cấp, thêm cửa vào, cho phép nhóm Zalo Bot cho người không có la_chu bị từ chối bằng lỗi `ChuaMoNgan`, có vết, kể cả anh bấm tại máy; khoá một người và thu hồi một cửa vào thì không qua cổng này, vì hạ quyền phải có hiệu lực ngay. Trên kho thử (câu 246, làm rõ ở câu 249): người thử đã khai trong sổ vẫn chỉ vào được qua cổng tại máy; riêng người có la_chu của kho thử vào được từ mọi cửa của người, kể cả Telegram, Zalo, bằng tài khoản thử đã gắn vào chính mình; khách ở cửa khách nhận `ChuaMo`; người không có trong sổ vẫn là `KhongBietLaAi`; dòng báo lần đầu, hai lớp và mọi luật khác vẫn áp. Code lát 1.9 chưa có nhánh riêng cho người có la_chu của kho thử; phiên nối 1.9b sửa. Bản sửa 6: nhánh đó đã có từ phiên 1.9b; cửa khách của kho thử đóng ở mọi cổng từ phiên 1.9d; và khi ngăn đã xong, mời, đặt cấp, thêm cửa vào, cho phép nhóm cho người khác Chủ vẫn chỉ làm được khi Chủ ngồi ở cổng tại máy (mục 2, đoạn "Dấu niêm gắn gốc")
- Người không rõ là ai (bản sửa 5; T1.1, T1.37): định danh không có trong sổ thì `nhan_dien` báo lỗi `KhongBietLaAi`, lớp con của `TuChoi`, ở kho thật lẫn kho thử; không tham số nào có giá trị mặc định là một người. Có một dòng vết loại tu_choi_vao; hợp đồng vết không có loại người "không rõ", nên dòng đó ghi `nguoi` là zero, `cua` là cửa đó, chữ nói rõ là người không rõ, và không ghi định danh thô. Với người ngoài, cửa vào trả đúng một câu cho cả `KhongBietLaAi` lẫn `ChuaMo` ("từ chối như chưa mở", T1.37), để không lộ ai có trong sổ. Mỗi tin của người lạ thêm một dòng vết, chưa có giới hạn nhịp: lát 1.10 đề nghị (cùng mã 30.15), điều phối duyệt. Bản sửa 6: giới hạn nhịp là việc bắt buộc của lát 1.10, có bài (phiếu 1.10 bước 9); chỉ con số do lát đề nghị
- Chỉ người có la_chu mời người và đặt cấp (bản sửa 5; kế hoạch, bài T1.29: "chỉ anh mời, đặt cấp, bật tắt từng quyền"; câu 5 nói anh là người duyệt quyền). Quản lý không mời được người vào bộ não của mình. Bản sửa 6: mời và đặt cấp chỉ ở cổng tại máy, cả khi ngăn đã xong (câu 256; mục 2, đoạn "Dấu niêm gắn gốc"); tạo bộ não trên kho thật cũng chỉ ở cổng tại máy (câu 253); trên kho thử Chủ khoá người, thu hồi lối vào được từ ngoài (câu 252). Hai điều sau code chưa làm, phiên nối 1.9h sửa
- Khoá của lõi (bản sửa 5; quyết định kỹ thuật của người soạn, điều phối duyệt): một bí mật 32 byte ngẫu nhiên, sinh ở bước cài đặt tại máy, cất ở kho khoá (`ket_noi` là loi); hàm mở công khai của kho khoá từ chối dòng này với mọi người, chỉ lối riêng của `loi\kho\khoa_loi.py` đọc và chỉ trả ba khoá con (mục 2). Ba việc dùng nó, mỗi việc một khoá con dẫn ra bằng HMAC-SHA-256 với một nhãn cố định, để lộ khoá con này không kéo theo việc kia: băm định danh ở cửa và mã nhóm (`cua_vao.dinh_danh`, `phien.van_tay_phien`, `nhom_zalo_bot.ma_nhom`; có trộn tên cửa, nên một định danh ở hai cửa ra hai vân tay); ký dòng `kiem_ngan`; ký mốc cuối của Sổ vết (M8). Hôm nay chưa có: `SoNguoiThat` nhận khoá băm từ bên gọi (ít nhất 32 byte), Sổ vết chạy không ký. Phiên nối 1.6e sinh và cất khoá của lõi sau khi có phần giữ chìa (mục 1, câu 240); lát 1.10 nối dây: `mo_so_nguoi` và `dung_chu_dau_tien` nhận khoá băm và một tham số `ky` (được trống) rồi đưa `ky` cho Sổ vết của kho hệ thống (phiên nối 1.9b thêm tham số). Bản sửa 6, theo code: `mo_so_nguoi` trả (Sổ người, lối đăng nhập); `dung_chu_dau_tien` không nhận khoá băm (nó không băm định danh nào), chỉ nhận `ky`; khoá của lõi có thêm khoá con thứ tư, để mã hoá băm mật khẩu và bí mật của mã hai lớp cất ở kho hệ thống (phiên 1.6f dẫn khoá, phiên nối 1.9i dùng), nên chữ "ba khoá con" của trang này nay đọc là bốn
- Trả ra `NguCanhNguoi`: nguoi, cap (một giá trị của `CAP_NGU_CANH`: chu, quan_ly, thanh_vien, chi_hoi, khach), bo_nao, cua, tai_may (đúng khi vào cổng tại máy và có chìa tại máy), phien, nhom? (danh sách người trong nhóm và cấp thấp nhất), dau? (bản sửa 6: dấu niêm, mục 2; trống là ngữ cảnh chưa ai đóng dấu, mọi tầng thật từ chối).
- Ai mở xem được gì của ai (bản sửa 5; thiết kế M1 "Anh xem được gì" và mục 4.2; câu 38, 52, 66, 70, 94, 144). Đúng một đường: `QuyenXem.mo_xem(nguoi, thu, luc)` ở `loi\nguoi\xem.py`. Lần mở được nào cũng ghi một dòng vết loại xem trước khi trả về; không ghi được vết thì không mở; không có tin báo từng lần. Dòng vết đó nằm ở Sổ vết của bộ não chứa thứ được mở (khối Kiểu của M8: chỉ dòng không thuộc bộ não nào mới ở `he_thong.sqlite`). Bản sửa 6: code đã ghi ở sổ của bộ não từ phiên nối 1.9c; `QuyenXem` nhận Sổ người thật và một hàm trả Sổ vết thật của đúng bộ não chứa thứ được mở, thứ khác thì không mở; ô `cap` hay `bo_nao` của ngữ cảnh không khớp sổ thì bị từ chối với mọi thứ, kể cả thứ của chính người đó, cho tới khi nhận diện lại; `dat_cho_chu_xem` cũng tra lại sổ và qua cổng một ngăn. Luật: khách không mở được gì ở đây; việc của tôi và trí nhớ riêng chỉ chính người đó, người có la_chu cũng không; email, lịch cá nhân chỉ chủ tài khoản, người có la_chu chỉ khi chính người đó đang bật `cho_chu_xem`; người có la_chu mở mọi nội dung công việc ở mọi bộ não; người ở bộ não khác không mở được; chat của ai người đó thấy, Quản lý của đúng bộ não xem lại được; dự án và phòng Team thì riêng người tạo và người được mời (câu 70). Một chỗ code đang chặt hơn nguồn, là cách tạm: (a) Thành viên và Chỉ hỏi chưa mở được việc, tệp của người khác trong bộ não mình, dù bảng quyền ở mục 4.1 của thiết kế có dòng "Đọc trong bộ não của mình" cho cả hai cấp đó: lát 2.1 nới theo đúng bảng quyền. Quản lý không mở được thứ của người có la_chu trong bộ não của mình, và không thấy dự án, phòng Team khi không được mời: đây là luật: câu 247 (Quản lý không xem được chat, việc, tệp của Chủ trong bộ não mình quản) và câu 70 (dự án, phòng Team). `mo_xem` không tin ô `cap` của ngữ cảnh bên gọi đưa: mỗi lần mở nó tra lại sổ (người còn `dang_dung`, `la_chu` thật, cấp lấy từ dòng `vai` của đúng bộ não đó) và đi qua cùng cổng một ngăn như `nhan_dien`; ngữ cảnh lấy từ trước khi người đó bị hạ cấp hay bị khoá thì không mở được gì nữa. Code lát 1.9 đang tin ô `cap`: người kiểm an toàn đã chạy thật (điểm L2) một ngữ cảnh dựng tay tự khai cấp quan_ly hay chu mở được chat người khác trên kho thật, và một Quản lý đã bị khoá vẫn mở được bằng ngữ cảnh cũ; phiên nối 1.9c sửa, và bài T1.37 quét cả `QuyenXem`. Tra lại sổ chưa chặn được ngữ cảnh dựng tay mang đúng mã của anh hay của một Quản lý thật: chỗ đó đóng bằng dấu niêm ở phiên nối 1.9e (mục 2). `ThuXem` thì vẫn do bên gọi điền cho tới khi các bảng nội dung có thật: cơ chế giữ nội dung (hội thoại, việc, tệp, ứng dụng) phải gọi `mo_xem` trước mỗi lần đọc và điền `ThuXem` từ dòng thật của mình; từ lát 1.10 mỗi lát có đường đọc nội dung phải có bài giữ việc đó, và khi bảng thật có thì `QuyenXem` tự tra bằng mã, không nhận lời tả. Trong nhóm chat, mỗi người dùng cấp của chính mình, nhưng thứ đăng vào nhóm chỉ là điều ai trong nhóm cũng được xem (thiết kế mục 4.2, câu 25, 102): lát 8.3 lọc câu trả lời theo `nhom.cap_thap_nhat`, `mo_xem` không làm việc đó. Lần bị từ chối xem chưa ghi vết: lát 2.1 đề nghị. Điều phải nói thật với người dùng: tệp `rieng\<người>\so.sqlite` không mã hoá, anh là quản trị Windows của máy nên đọc thẳng tệp được; code không chặn được việc đó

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
bo_nao_mac_dinh                # bản sửa 5, mã 12.12: bảng của kho, không có ba cột chung, không có kiểu trong loi\hop_dong\
  nguoi: ma[nguoi]             # khoá: mỗi người nhiều nhất một dòng
  bo_nao: ma[bo_nao]           # phải là bộ não người đó đang có vai, Sổ người kiểm lúc ghi
  luc: gio
cho_chu_xem                    # bản sửa 5: chỗ tạm của cờ muc_ung_dung.cho_chu_xem (M2), tới lát dựng bảng muc_ung_dung; bảng của kho
  nguoi: ma[nguoi]             # chủ tài khoản đã nối; khoá là (nguoi, ket_noi); chỉ chính người này đặt được
  ket_noi: ten
  bat: dung_sai
  luc: gio

NguCanhNguoi                   # không phải bản ghi
  nguoi: chu                   # ma[nguoi]; với khách là ma[khach]
  cap: chon(CAP_NGU_CANH)
  bo_nao: ma[bo_nao]
  cua: chon(CUA)
  tai_may: dung_sai
  phien: chu                   # web: ma[phien]. Cửa khác của người: ma[cua_vao]. Cửa khách: ma[hoi_thoai]. bo_chay: mã ca của bộ chạy
      # bản sửa 4, hợp đồng kiểm: cua là cửa khách thì cap là khach và nguoi là ma[khach]; cua là cửa của người thì cap khác khach
      # và nguoi là ma[nguoi]; phien mang đúng tiền tố theo cua như dòng trên
  nhom?: Nhom
  dau?: chu                    # bản sửa 5, phiên nối 1.9e: dấu niêm do Sổ người đóng. Bản sửa 6, theo code: kiểu là chu, không phải
      # van_tay; HMAC-SHA-256 trên mọi ô còn lại và gốc dữ liệu, bằng khoá chỉ sống trong tiến trình; không hiện trong chữ in ra.
      # Kiểu để được trống, nhưng mọi tầng thật từ chối dấu trống, dấu sai, dấu của gốc khác và bản chép của ngữ cảnh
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
  bo_nao: ds1[ma[bo_nao]]      # các bộ não người đó có vai, ít nhất hai, không lặp (bản sửa 4)
ChuaThayBaoXem                 # bản sửa 5: lỗi, lớp con của TuChoi, không phải kết quả trả về; biết là ai nhưng người đó chưa thấy dòng báo
  nguoi: ma[nguoi]
KhongBietLaAi                  # bản sửa 5: lỗi, lớp con của TuChoi; không trường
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
    # bản sửa 5: không rõ là ai là lỗi KhongBietLaAi; biết là ai mà chưa thấy dòng báo là lỗi ChuaThayBaoXem. Cả hai là
    # lớp con của TuChoi chứ không phải kết quả trả về: cửa nào quên xử thì người đó không vào được, không có đường lọt
da_thay_bao_xem(cua: chon(CUA), dau_hieu: DauHieu, luc: gio) -> gio
    # bản sửa 5: cửa vào gọi sau khi đã hiện DONG_BAO_XEM cho đúng người đó. Ghi nguoi.luc_thay_bao_xem lần đầu,
    # không ghi đè; trả giờ đang có trong sổ. Qua cùng cổng một ngăn như nhan_dien; không rõ là ai thì KhongBietLaAi
chon_nguon(nguoi: ma[nguoi], bo_nao: ma[bo_nao], luc: gio) -> TaiKhoan | KhongCoNguon
chon_model(chat: ma[hoi_thoai] | None, loai_viec: chon(LOAI_VIEC), bo_nao: ma[bo_nao], nguoi: ma[nguoi],
           viec: ma[viec] | None) -> ModelDaChon
    # viec (bản sửa 3): để tra dòng bac_model của đúng việc nền đó; trống với lượt không có dòng bac_model
```

Hàm của Sổ người thật đứng ngoài giao diện `SoNguoi` (bản sửa 5; `loi\nguoi\so.py`, lát 1.9 đã dựng, bản giả không có): `chon_bo_nao` (lệnh ngắn chọn bộ não ở Zalo Bot chung, câu 202), `theo_bo_nao` (lượt chạy theo bộ não của hội thoại chứ không theo màn hình, mã 12.27: kiểm với `vai`, không có vai thì từ chối, không rơi về bộ não khác), `dat_bo_nao_mac_dinh`, `bo_nao_mac_dinh`, `vai_cua`, `moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo`, `tao_bo_nao`, `khoa_nguoi`, `thu_hoi_cua_vao`, và đường dựng người đầu tiên `dung_chu_dau_tien`. Hàm nào đổi sổ cũng ghi vết trước, đổi sổ sau. Một bài quét giữ rằng mọi hàm công khai của `SoNguoiThat` đã được xếp loại (cửa vào, đổi quyền của người khác, hạ quyền, chỉ đọc) và bị thử đúng theo loại; thêm hàm mà chưa xếp loại là đỏ. Theo người kiểm an toàn, phiên nối 1.9d sửa năm chỗ: (1) `tai_may` chỉ có thể đúng ở cửa web; cửa telegram, zalo_bot, khoa_ai, claude_code và mọi cửa khách không bao giờ là tại máy dù dấu hiệu nói gì (mục 3: cổng tại máy là lối mở trang Zero trên máy); điều này đúng ở kho thật lẫn kho thử, và không cản người có la_chu vào kho thử bằng Telegram, Zalo (câu 246, 249), chỉ là không được coi là tại máy; (2) `chon_nguon` từ chối người không có la_chu trên kho thật khi `ngan_da_xong()` sai, không trả tài khoản để chạy tạm, và `chon_model` không trả model loại gia ngoài kho thử; (3) thêm hàm công khai `mo_phien`, đi qua cổng một ngăn, để lát 1.11 không phải gọi hàm ghi thẳng (bản sửa 6: từ phiên 1.9f hàm này thuộc lối đăng nhập `LoiDangNhap` do `mo_so_nguoi` trả, không còn là hàm của Sổ người; mục 2, đoạn "Dấu niêm gắn gốc"); một bài quét giữ rằng ngoài `loi\nguoi\so.py` không tệp nào gọi các hàm ghi thẳng sổ của Sổ người; (4) bài quét mọi đường thử cả hàm xếp loại hạ quyền, của chính mình, chỉ đọc, và quét cả `QuyenXem` cùng hàm cấp module, vì hôm nay một hàm mời người mà xếp nhầm là chỉ đọc thì bài vẫn xanh; (5) dòng vết ghi trước việc chỉ được ghi sau khi mã trong lời gọi đã đúng khuôn và thứ được nhắc tới có thật, để vết không nói điều không xảy ra. Thêm một lối vào cho chính người có la_chu (Telegram, Zalo, khoá cho AI ngoài; câu 238): ở cổng tại máy thì gắn luôn; từ ngoài thì phải qua một thẻ gõ mã. Thẻ là việc của lát 2.6, nên cách tạm ở phiên nối 1.9b là: tại máy thì làm, từ ngoài thì hàm của Sổ người từ chối; lát 2.6 mở đường từ ngoài bằng thẻ gõ mã, không mở đường nào khác. Code lát 1.9 đang cho từ cổng nào cũng được. Chưa có hàm công khai cho: thêm gói và đặt model (lát 3.7, 3.9), bỏ một vai, bỏ một nhóm Zalo Bot, cho người nghỉ (lát 1.14); bài của lát 1.9 đặt người vào sổ bằng hàm bên trong. Cửa `bo_chay` chưa có đường nhận (lát 4.8). Ngoài luật `tai_may` chỉ ở cửa web, cổng trong `DauHieu.cong` chưa được so với cửa (ví dụ khoá AI phải vào từ cổng công cụ): lát 1.10 đề nghị bảng đủ cửa nào đi cổng nào, điều phối duyệt. Cổng một ngăn không có cờ, biến môi trường, tham số hay tệp nào mở được, nhưng gán đè thuộc tính trong tiến trình thì mở được, và Sổ người giả nằm trong cây sản phẩm không có cổng: lát 1.10 phải có bài giữ rằng máy chủ thật không nhập `loi\hop_dong\gia`, và chỉ có đúng một nguồn `ngan_da_xong`. Người chưa khai trong nhóm Telegram và danh sách người trong nhóm đến qua một khe do lát kênh cấp (lát 8.3); không có khe hay khe trả trống thì coi như nhóm có người chưa khai, cấp thấp nhất là khach. `chon_nguon`, `chon_model` của lát 1.9 mới là phần lõi (gói đang dùng của chính người đó; ba tầng bo_nao, nguoi, chung): phần còn lại là của lát 3.7, 3.9, 3.13. Nhánh khách của `nhan_dien` mới qua cổng rồi hỏi một khe tra khách; bảng hồ sơ khách là của Phần 12.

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
                               # bản sửa 4: kiểu này không mang loại lượt, nên hợp đồng chỉ kiểm là chữ; tiền tố do chay(ngan, loai_luot, ...) kiểm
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

Luật giữa các trường của M1: `han_xoa_rieng` có khi và chỉ khi có `luc_nghi`, và bằng `luc_nghi` cộng 90 ngày; `goi.ngan` khớp mẫu của người thì phải bằng `ngan_cua(nguoi, goi.nguoi)`; `bo_nao_dang_chon` chỉ có với `zalo_bot`; `gan_tai_khoan` có đúng một trong `goi`, `khoa_api`; `model_bo_nao` có nhiều nhất một trong `bo_nao`, `nguoi`; `nhan_dien` trả `cap` là `chu` cho người có la_chu, `khach` cho mọi cửa khách, còn lại lấy từ `vai`. Bản sửa 5: hằng `DONG_BAO_XEM` ở `m1_nguoi.py` là đúng câu "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình."; lỗi `ChuaThayBaoXem` mang câu đó, mọi cửa hiện đúng hằng này, không cài đặt nào đổi hay tắt được. Kho giữ, không dựa vào code gọi: đúng một dòng `nguoi` có `la_chu` (dòng thứ hai bị từ chối, và ô `la_chu` không sửa được sau khi ghi; đổi chủ sau này phải là một bước đổi khuôn riêng, có anh duyệt); một định danh ở một cửa chỉ thuộc một dòng `cua_vao` còn hiệu lực; một người một `vai` trong một bộ não; một nhóm Zalo Bot đúng một bộ não; mỗi người mỗi hãng nhiều nhất một `goi` đang dùng. Sổ người không xoá dòng nào: thu hồi là ghi `luc_thu_hoi`, khoá người là đổi `trang_thai`. Bản giả của M1 coi người được khai là đã thấy dòng báo, trừ khi ca bài khai khác.

Ngữ cảnh của lượt không có người ngồi trước màn hình (bản sửa 3): việc nền, việc tới giờ, việc lặp mang `NguCanhNguoi` của người giao, với `cua` và `phien` là cửa và phiên của tin giao việc (việc tạo trên trang Việc thì là `web`), `tai_may` luôn sai. Việc hệ thống tự tạo (sao lưu, tự dọn, soát mẫu) mang ngữ cảnh của người có la_chu, `cua` là `web`, `tai_may` sai; đọc lại chat mang ngữ cảnh của chính người có chat đó. `vet.cua` và `LuotGoi.nguoi` lấy đúng các giá trị này.

Chỗ còn chờ bảng, ghi vào sổ tiến độ có hạn (không cản lát 1.3b, 1.4): hồ sơ khách (`ma[khach]`) phải có bảng trước lát đầu của Phần 12; Dự án (`ma[du_an]`) trước lát đầu của Phần 5. Cho tới đó hợp đồng chỉ giữ kiểu mã.

### M2. Cửa quyền
- `muc_ung_dung`: bo_nao, ket_noi, muc (chi_doc, de_xuat, toan_quyen), cap_duoc_xem (mặc định chỉ quan_ly), chu_tai_khoan, loai_hop? (cong_ty, ca_nhan; bắt buộc với email, lịch, người nối chọn lúc nối; trống với ứng dụng khác), cho_chu_xem (mặc định tắt, chỉ chu_tai_khoan đổi được, chỉ có nghĩa với ca_nhan). Bộ não không có dòng cho một ứng dụng là ứng dụng đó chưa nối: mọi lời gọi tới nó bị chặn, không có mức mặc định (212)
- `khuon`: viec, lam_gi, gui_cho (danh sách cố định), kieu_noi_dung (co_dinh_co_o_trong, model_viet), noi_dung_mau, o_trong? (tên ô, kiểu, lấy từ công cụ nào), het_han? (luc_duyet cộng 3 tháng, bắt buộc với việc có tiền), gio (lịch chạy đã duyệt, kiểu `Lich`), khoang_so? (ô nào, từ số nào tới số nào), pham_vi? (thu_muc, loai_lenh, ung_dung, trang_web; bắt buộc với việc trên máy), toi_da_lan?, toi_da_thang? (cả hai bắt buộc với việc có tiền), da_dung_thang? (có cùng hai trần), nguoi_duyet, van_tay, luc_duyet, luc_bo?. Cửa quyền chỉ đóng dấu `khuon` cho một hành động khi: dòng của nó trong `dem_dung` đã đủ theo luật ở đó, chưa het_han, chưa bị bỏ (`luc_bo` trống, bản sửa 4), kieu_noi_dung là co_dinh_co_o_trong, và ô trống không mang chữ lạ (ô kiểu ten lấy từ hồ sơ khách thì qua hàm `ten_sach`: ngắn, chỉ chữ cái và khoảng trắng). Thiếu một điều thì dấu là `tu_nghi`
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
  ten_mien: ds1[chu]           # tên miền, không nhận địa chỉ số ở cả hai dạng IPv4 và IPv6 (bản sửa 4)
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
    # bản sửa 4: khoảng trắng ở đây chỉ là dấu cách; có xuống dòng, tab hay khoảng trắng loại khác thì trả trống
khuon_con_hieu_luc(khuon: khuon, tinh_trang: TinhTrang) -> (dung_sai, ds[chu])
    # bản sửa 4: khuôn có luc_bo là hết hiệu lực, không xét gì thêm (khuôn đã bỏ không còn là khuôn đã duyệt);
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
- `khuon`: ba ô `toi_da_lan`, `toi_da_thang`, `da_dung_thang` có cả ba hoặc không có ô nào; có trần thì bắt buộc `het_han`; `het_han` sau `luc_duyet` và không muộn hơn `luc_duyet` cộng 3 tháng dương lịch, muộn hơn là từ chối; `gio` trống chỉ khi việc của khuôn khởi động bằng su_kien; mỗi `KhoangSo.o` là tên một ô trống kiểu so hoặc tien của chính khuôn đó; `pham_vi` bắt buộc với việc trên máy; `luc_bo` có thì không trước `luc_duyet`, và khuôn có `luc_bo` không bao giờ được đóng dấu `khuon` nữa: muốn chạy lại phải duyệt một khuôn mới (bản sửa 4). `luc_bo` chỉ có khi người bỏ hẳn khuôn; bấm Sai lúc soát mẫu không đặt `luc_bo`, chỉ đưa `dem_dung` của khuôn về 0 để đếm lại (thiết kế M7, đoạn "Soát mẫu mỗi tuần": khuôn mất quyền tự chạy, đếm lại từ đầu).
- `dem_dung`: `can` bằng đúng số của hằng `CAN`; với khuon thì 0 chỉ khi việc của khuôn ở mức chi_doc, 3 khi khuôn có trần tiền, còn lại 5 (kho kiểm với dòng `khuon`, `viec` lúc ghi); `doi_tuong` bắt buộc với khuon, shop_moi, bac_model và trống với don, lich; `nguoi_bam`, `luc_bam` có cả hai hoặc không có; một lần sai, một lần người sửa, hay người soát mẫu bấm Sai thì `da_dung` về 0 và mất `nguoi_bam`.
- `duong_ra_mang`: đúng một trong `viec`, `mcp`. `luat_rieng`: `bo_nao` có giá trị hoặc `ca_he_thong` đúng, đúng một trong hai; `ban_do` bắt buộc với doc_ban_do_truoc, `pham_vi` bắt buộc với chi_trong_pham_vi. `dung_khan`: `bo_nao` có giá trị hoặc `tat_ca` đúng, đúng một trong hai.
- `cho_phep_toi_het_viec`: `han` sau `luc`; cả ba (loại hành động, ứng dụng, người nhận) khớp mới dùng được; không dùng khi `y_dinh` là doc_thay.
- `YDinh`: lenh_ro bắt buộc `tin_goc`, và tin đó phải là loi_nguoi; khuon bắt buộc `khuon`.
- `TinhTrang`: `so_tien` có khi và chỉ khi `co_tien` là doc_duoc. `kiem_quyen` từ chối khi hồ sơ công cụ có `dong_bang` chứa tien mà `co_tien` là khong_co: công cụ tiền không bao giờ đi như việc không tiền. `co_tien` là khong_doc_duoc thì mọi ô ra thẻ đều phải gõ mã; ô từ chối vẫn từ chối, không vì thế mà thành thẻ.
- `QuyetDinh`: `ai_bam` bắt buộc khi `ket_qua` là the; `phai_go_ma` chỉ đúng được khi `ket_qua` là the, không bao giờ đổi một ô từ chối thành thẻ; `dong_bang` bắt buộc khi `ly_do` là bang_quyen, muc_ung_dung, muc_viec, trai_luat.

### M3. Thẻ hỏi, `so.sqlite` của bộ não
- `the`: loai (duyet, hoi_lai, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le), lo? (các thẻ giống nhau chung một lô), khac_thuong? (khác người nhận hay khác số so với lô, nói khác ở đâu), ban_giao? (bắt buộc khi goi_nguoi: tóm tắt, khách cần gì, Zero đã nói gì, còn hứa gì, vì sao chuyển), viec, lam_gi, voi_ai, noi_dung, hau_qua, rut_lai_duoc, so_tien? (bản sửa 3: số tiền của hành động, kiểu `Tien`, code điền), dinh_kem? (bản sửa 3: tệp gửi kèm, là con trỏ), bang_chung? (bản sửa 3: bắt buộc hay được trống theo bảng "Bằng chứng của thẻ" ở khối Kiểu), doc_thay_o_dau?, ai_khoi_y, ai_bam, han, da_nhac, van_tay, phuong_an? (danh sách: nhãn, nội dung, hậu quả, số liệu; bắt buộc khi có từ hai cách), nen_chon?, vi_sao_nen?, phai_go_ma, ma_bam? (băm của mã, không lưu mã), loi_kem? (chữ do Zero viết hay đọc thấy, luôn in kèm chữ của ai), hoi_thoai? (cuộc chat của khách mà thẻ duyệt gắn vào, code điền từ việc; có thì nhắc sau 15 phút, hết hạn sau 2 giờ, hết hạn thì báo Quản lý, gửi khách câu xin lỗi mẫu cố định và tạo việc tới giờ cho nhân viên trực, câu 203; không có thì nhắc sau 4 giờ, hết hạn sau 24 giờ, câu 51). lam_gi, voi_ai, số tiền, hau_qua do code điền từ tham số thật, không lấy chữ của model; trang_thai (cho, da_bam, tu_choi, het_han, da_chay, chua_ro), nguoi_bam?, cua_bam?, luc_bam?, da_chon? (bản sửa 3: nhãn phương án đã bấm). `hoi_lai` chỉ mở bằng công cụ `hoi_lai(cau_hoi, phuong_an)` của Cổng công cụ, phuong_an bắt buộc (212). `sua_luat` (208): bắt buộc luat_cu (nguyên văn luật đang dùng, code chép từ `ban_luu` hoặc `luat_rieng`), tin_goc (lời trong chat), phuong_an đúng hai: doi_luat, ngoai_le_lan_nay; chỉ mở khi người nói là người đặt luật, Quản lý hoặc anh (216); ai_bam là người có quyền sửa luật đó, luật anh đặt thì chỉ anh. `xin_ngoai_le` (216): người khác nói trái luật thì Zero từ chối, nói rõ luật, và người đó bấm nút mới mở thẻ này cho Quản lý của bộ não (luật anh đặt thì cho anh); luat_cu bắt buộc, phuong_an đúng một: ngoai_le_lan_nay; không bao giờ đổi luật. Bấm ngoai_le_lan_nay thì chỉ đúng hành động trên thẻ được qua bước luật, các bước khác của Cửa quyền vẫn chạy; bấm doi_luat thì bản mới vào `ban_luu` ở cho_bai
- Hàm: `mo_the(yeu_cau, luc) -> the`, `bam(the, nguoi, van_tay, dong_y, luc, ma_go?, phuong_an?) -> KetQuaBam`. Sai vân tay, hoặc thẻ cần mã mà mã sai, là từ chối. Sai mã 5 lần thì thẻ huỷ. Bản sửa 4 thêm hai hàm lát 1.5 thấy thiếu: `doc_the(nguoi, the) -> the` đọc đúng một thẻ cho người được xem thẻ đó, `quet_han(luc) -> danh sách thẻ` cho thẻ đang chờ đã tới hạn sang het_han. Chạy lời gọi đang chờ sau khi thẻ được bấm là hàm `chay_sau_the` của M6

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
  tep?: ConTro                 # loại tep, gốc bộ não, ung_dung trống; bắt buộc khi cai_gi là tep, thu_muc, và phải trống khi cai_gi là
                               # bo_nao (bản sửa 4); ma là đường dẫn tương đối, cùng phép kiểm với tệp đính kèm dạng một. Với thư mục, van_tay là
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
doc_the(nguoi: NguCanhNguoi, the: ma[the]) -> the
    # bản sửa 4 (lát 1.5 thấy thiếu): đọc đúng một thẻ theo mã, không đổi gì; cho lõi, cho băng phát lại và cho màn hiện một thẻ.
    # Ai đọc được: luật "Ai đọc được một thẻ" dưới đây; người khác là TuChoi
quet_han(luc: gio) -> ds[the]
    # bản sửa 4 (lát 1.5 thấy thiếu): mọi thẻ đang ở cho mà luc không nhỏ hơn han thì sang het_han; trả đúng các thẻ vừa đổi,
    # xếp theo han. Gọi lúc máy bật lại và theo nhịp của đồng hồ Sổ việc; gọi lại ngay thì trả rỗng. Hàm chỉ đổi trạng thái:
    # việc trên thẻ không bao giờ tự làm (câu 51); báo Quản lý, câu xin lỗi khách và việc cho nhân viên trực (câu 203)
    # là việc của lát 2.6, làm từ danh sách trả về. Nhắc thẻ (da_nhac) chưa có hàm: lát 2.6 đề nghị, điều phối duyệt
```

Luật giữa các trường của M3:
- `phuong_an` có thì không rỗng, nhãn không trùng nhau; thẻ hoi_lai bắt buộc `phuong_an`; `nen_chon` phải là nhãn của một phương án và đi cùng `vi_sao_nen`; `da_chon` có thì cũng phải là nhãn của một phương án trên chính thẻ đó (bản sửa 4).
- Thẻ loại khác duyet mang `lam_gi` bằng đúng tên loại của nó (bản sửa 4, theo "Ba nguồn của `the.lam_gi`" ở M6). `RaNgoai.tep` trống khi `cai_gi` là bo_nao, bắt buộc với tep, thu_muc.
- goi_nguoi bắt buộc `ban_giao`. sua_luat, xin_ngoai_le bắt buộc `luat_cu`. sua_luat bắt buộc `tin_goc` và có đúng hai phương án, theo thứ tự: doi_luat, ngoai_le_lan_nay. xin_ngoai_le có đúng một phương án: ngoai_le_lan_nay.
- `han` bằng `luc_tao` cộng hạn của `han_the(hoi_thoai)`: có `hoi_thoai` thì nhắc sau 15 phút, hết sau 2 giờ; không thì 4 giờ và 24 giờ. `the.hoi_thoai` chỉ được có khi `hoi_thoai` của việc là loại khach (kho kiểm lúc ghi): lượt trò chuyện nào cũng là việc có `hoi_thoai`, nhưng thẻ trong chat của anh hay của người trong Zero vẫn theo 4 giờ và 24 giờ của câu 51.
- `phai_go_ma` đúng thì bắt buộc `ma_bam`. `nguoi_bam`, `cua_bam`, `luc_bam` có đủ cả ba hoặc không có; thẻ ở da_bam, da_chay phải có đủ ba. Thẻ có `phuong_an` mà đã bấm đồng ý thì bắt buộc `da_chon`, là một nhãn có trên thẻ.
- `viec` được trống chỉ khi thẻ sinh ra ngoài mọi lượt chạy: thẻ moi_nguoi, cai_tien, và thẻ duyet mang dấu `yeu_cau` (người bấm trên màn hình), đúng đường mà `kiem_quyen` nhận `viec` trống. Thẻ có `lan_goi` thì bắt buộc `viec`, bằng `viec` của lời gọi đó; thẻ khác sinh trong một lượt chạy cũng mang `viec` của lượt. Thẻ sinh từ một lời gọi công cụ bắt buộc `lan_goi`, và lời gọi đó ở cho_the; khi chạy, Cổng so vân tay tham số của lời gọi với vân tay thẻ, lệch là không chạy.
- `yeu_cau` là dấu dương duy nhất của thẻ do người bấm trên màn hình; không bao giờ suy ra từ chỗ thiếu `lan_goi`. Chỉ đường máy chủ của trang web, sau khi `nhan_dien` trả một người đã đăng nhập ở cửa web, mới gọi `mo_the` với `yeu_cau`; không công cụ nào của Cổng công cụ, không lượt model nào mở được thẻ mang dấu này. Có `yeu_cau` thì: `loai` là duyet; `lan_goi` và `viec` trống; `ai_khoi_y` là lenh_ro; `lam_gi` thuộc `HANH_DONG_MAN_HINH`; `yeu_cau.nguoi` là người của phiên bấm. Thiếu một điều là từ chối. `ra_ngoai` bắt buộc với tao_link_chia_se, cap_khoa_ai, xuat_bo_nao và trống với tên khác; `cai_gi`, `cho_ai`, `thoi_han` đúng cặp ghi ở khối Kiểu; `tep` bắt buộc với tep, thu_muc; `ten_ben_nhan` bắt buộc với ai_ngoai; `het_han` bắt buộc với toi_han. `yeu_cau` nằm trọn trong vân tay của thẻ: bấm xong code chạy đúng `tham_so` và `ra_ngoai` trên thẻ, đổi một giá trị là thành thẻ khác. `ai_bam` là chinh_ho ở thẻ này thì "họ" là `yeu_cau.nguoi`.
- `bang_chung` theo ba luật của mục 6.0 và theo bảng "Bằng chứng của thẻ" dưới đây: không trỏ tới lời của Zero; bắt buộc hay được trống, và loại con trỏ nào, tuỳ `loai` của thẻ. `doc_thay_o_dau` bắt buộc khi `ai_khoi_y` là doc_thay. `so_tien` có giá trị thì vào vân tay của thẻ.
- Sai mã: mỗi lần gõ sai là một dòng `vet` loại the; `bam` đếm các dòng đó của đúng thẻ, không có ô đếm riêng. Tới lần sai thứ 5 thẻ sang tu_choi, ghi người gõ lần đó vào ba ô bấm, và `bam` trả da_huy; thẻ không bao giờ chạy.
- Một thẻ chạy nhiều nhất một lần; sửa nội dung là thành thẻ mới.
- `ai_bam` nghĩa là ai (bản sửa 4, chép từ ghi chú dưới bảng quyền ở thiết kế mục 4.2 và câu 9, 101, 229, 231): anh là người có `la_chu`, chỉ người đó; quan_ly là Quản lý của bộ não giữ thẻ, và người có `la_chu` cũng bấm được; nhan_vien_truc là Thành viên có `vai.truc_kenh` chứa `nick` của hội thoại của thẻ, hoặc Quản lý của bộ não đó, hoặc người có `la_chu` (câu 229: thẻ nào Quản lý bấm được thì Chủ bấm được); chinh_ho là đúng một người: `yeu_cau.nguoi` khi thẻ có `yeu_cau`, còn lại là `nguoi_giao` của `viec` của thẻ; chỉ người có `la_chu` bấm thay được, Quản lý không bấm thay (câu 231); chinh_khach là đúng `khach` của hội thoại của thẻ. Người khác bấm thì `bam` trả khong_du_quyen và thẻ không đổi. Phần "còn lại là `nguoi_giao`" của chinh_ho là quyết định kỹ thuật của người soạn, suy từ cột Thành viên của bảng quyền (ô "Thẻ: chính họ"), không có trong ghi chú; việc loại tra_loi_khach có `nguoi_giao` là zero, nên không bao giờ mở thẻ chinh_ho cho việc đó. Phần phải tra `vai`, `viec`, `hoi_thoai` do bản thật của lát 2.6 kiểm; hợp đồng của lát 1.3 chỉ khai luật.
- Ai đọc được một thẻ (`doc_the`, bản sửa 4; theo luật xem chat ở thiết kế mục 4.2: ai thấy của người đó, Quản lý xem trong bộ não của mình, anh xem mọi bộ não): người bấm được thẻ đó theo `ai_bam`; `nguoi_giao` của `viec` của thẻ; Quản lý của bộ não giữ thẻ, trừ thẻ chinh_ho của người khác (câu 231: Quản lý không bấm thay nên cũng không đọc); người có `la_chu`, đọc được cả thẻ chinh_ho của người khác vì bấm thay được. Khách chỉ đọc được thẻ chinh_khach của chính mình (thẻ xác nhận xoá dữ liệu, câu 138), không đọc thẻ nào khác. Người khác là `TuChoi`. Luật này không lỏng hơn luật xem chat, vì nội dung thẻ lấy từ chat và từ tham số của việc. Chưa có nguồn, không đặt luật ở đây: thẻ mang nội dung riêng của một người (`lam_gi` là nho_rieng, viec_cua_toi, lich_hen_rieng; câu 52, 66 nói thứ đó chỉ chính người đó thấy) thì Quản lý có đọc được không; lát 2.6 soát bảng quyền xem có ô nào sinh thẻ loại này rồi đề nghị, điều phối duyệt.
- Còn mở, bản sửa 4 ghi lại để lát 2.6 đề nghị tên và chữ ký, điều phối duyệt, không lát nào tự thêm: giao diện `TheHoi` chưa có hàm ghi thẻ sang da_chay, chua_ro sau khi lời gọi của nó chạy, hay sang het_han khi `chay_sau_the` của M6 trả the_het_han; chưa có hàm tìm các thẻ đã bấm mà lời gọi còn ở cho_the, là thứ lõi cần lúc máy bật lại và lúc tắt nút dừng khẩn (câu 230).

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

Hàm của M4 (giao diện `SoViec`, `DongHo`; riêng `chay_mot_luot` thuộc giao diện `BoNoi`, là khuôn của bộ nối, không phải hàm của Sổ việc, bản sửa 4):

```
DongHo.luc_nay() -> gio
tinh_hinh_viec(nguoi: NguCanhNguoi, bo_nao: ma[bo_nao], luc: gio) -> ds[DongTinhHinh]
tao_viec(nguoi: NguCanhNguoi, yeu_cau: YeuCauViec, luc: gio) -> viec
    # YeuCauViec: mọi trường của viec trừ ma, luc_tao, ban, trang_thai, buoc_ke, phieu_kiem; Sổ việc tự đặt các trường đó.
    # Thêm một trường (bản sửa 3; bản sửa 4 đổi tên từ muc, vì viec đã có muc là mức của việc): cac_muc: ds1[chu], nội dung từng mục
    # theo thứ tự. YeuCauViec vẫn mang muc: chon(MUC) của viec. tao_viec tạo đủ các dòng muc_viec ở trạng thái cho
    # và đặt buoc_ke là mục đầu, nên việc mới luôn hợp lệ; không có mục thì TuChoi, Sổ việc không tự bịa mục.
them_muc(viec: ma[viec], noi_dung: chu, luc: gio, doi_tuong: ConTro | None = None) -> muc_viec
    # thêm một mục vào cuối việc chưa xong (sửa việc, món soát mẫu mỗi tuần); thu_tu là số kế tiếp
doc_viec(nguoi: NguCanhNguoi, viec: ma[viec]) -> viec
    # bản sửa 4: đọc đúng một việc theo mã, cho lõi và cho màn chi tiết của một việc. Danh sách việc của năm màn (trang Việc, Bảng Nhịp,
    # văn phòng 3D, dòng đang làm, thẻ đang hướng tới) vẫn chỉ đọc qua tinh_hinh_viec
mo_lan_chay(viec: ma[viec], loai_model: chon(LOAI_MODEL), luc: gio) -> lan_chay
ghi_buoc(lan_chay: ma[lan_chay], loai: chon(model, cong_cu, kiem, the), vao: ConTro, ra: ds1[ConTro], vet: ma[vet], luc: gio) -> buoc
dong_lan_chay(lan_chay: ma[lan_chay], ket_qua: chon(co, khong_co_gi, hong, dung), ly_do_ket_thuc: chon(LY_DO_KET_THUC),
              tien: Tien, muc_day_cuoi: so, luc: gio, loi: chu | None = None) -> lan_chay
doi_muc(muc_viec: ma[muc_viec], trang_thai: chon(cho, dang_lam, xong, hong, cho_nguoi), bang_chung: BangChung | None, luc: gio) -> muc_viec
doi_trang_thai(viec: ma[viec], trang_thai: chon(cho, dang_chay, cho_nguoi, xong, hong, da_dung), luc: gio) -> viec
    # sang xong chỉ khi đủ ràng buộc trong kho; không đủ là TuChoi
chay_mot_luot(ngu_canh: ngu_canh, cong_cu: ds[ten], ngan_sach: NganSach, luot: LuotGoi) -> KetQuaLuot
    # khuôn chung của mọi bộ nối ở model\; mỗi loại model một bộ nối. Bản sửa 4: giao diện BoNoi ở m4_viec.py;
    # ngu_canh là kiểu ngu_canh của M5, luot là LuotGoi của M6, khai đúng kiểu, không để object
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
- `viec`: `xong_khi` ít nhất một tiêu chí; `lich` và `khi_lo_gio` bắt buộc với gio, lap và trống với ngay, su_kien; gio thì `lich.kieu` là mot_lan, lap thì khác mot_lan; có `viec_me` thì bắt buộc `do_dai_tra_ve`; `vong_them` từ 0 tới 2; `buoc_ke` bắt buộc khi `trang_thai` là cho, dang_chay, cho_nguoi, và phải trống khi là xong, hong, da_dung (bản sửa 4); việc của lượt trò chuyện (loại chat, tra_loi_khach, goi_thoai) bắt buộc `hoi_thoai` và có `khoi_dong` là ngay.
- `muc_viec`: sang xong phải có `bang_chung`, loại lan_goi (đã xong), tep hoặc phieu_kiem, của đúng việc này.
- `lan_chay`: `ket_qua` và `ly_do_ket_thuc` có khi và chỉ khi có `luc_het`; cặp giá trị theo luật của `LY_DO_KET_THUC` ở trên; `muc_day_cuoi` từ 0 tới 100.
- `buoc`: loại con trỏ của `vao`, `ra` đúng như ghi ở khối Kiểu cho từng `loai`; bước cong_cu thì `ra` phải có chính con trỏ `lan_goi` đang ở `vao` (bản sửa 4).
- `quyet_dinh`: `cua_ai` là nguoi thì bắt buộc `tin_goc`, tin đó là loi_nguoi; là zero thì `tin_goc` trống.
- `goi_y`: nguon doc_lai_chat bắt buộc `cua_ai` và bằng chứng là tin loi_nguoi của chính người đó; trạng thái thanh_viec bắt buộc `viec`.
- `bac_model`: `viec` bắt buộc, là một việc loại viec_nen, và mỗi việc nhiều nhất một dòng; `bac` không lớn hơn `san`; `nho_toi.bac` lớn hơn 0. Dòng đếm của nó ở `dem_dung` (`doi_tuong` là mã dòng này) có `can` 10 và chỉ đếm lần chạy của đúng việc đó: mười lần tốt của việc này không làm việc nền khác xuống bậc (câu 224).

### M5. Ngữ cảnh và trí nhớ
- `hoi_thoai`: loai (chat, nhom, phong_chuyen_gia, phong_team, khach, goi_thoai), chu?, nguoi_tham_gia, kenh, nick?, khach?, chuyen_gia?, du_an?, ghim_model?, luc_cuoi, nguoi_giu? (nhân viên đang nhận cuộc chat khách; trống là bot trả lời), luc_bao_ai? (lần cuối code chèn dòng báo là AI). Bản sửa 4: chu bắt buộc với chat, phong_chuyen_gia, goi_thoai, trống với khach, để ngỏ với nhom, phong_team; khach và nguoi_giu chỉ có ở loại khach; nick chỉ khi loại khach hoặc kênh là một cửa Zalo. Code chèn dòng báo ở tin đầu, khi tin cuối của cuộc chat đã cách hơn 24 giờ, và khi nguoi_giu từ có người về trống (câu 201). Lát 1.4 viết kiểu, lát 1.9 và 5.4 dùng
- `tin`: hoi_thoai, nguoi_gui (người, khách, Zero, chuyên gia; bản sửa 4: không có loại cho nguồn ngoài, vì sự kiện webhook và chữ lạ từ thư, web, tệp không thành tin mà vào bằng `canh`, `lan_goi`, tệp), cua, nguoi_go_tay (cửa vào đóng dấu), nhan_nguon (loi_nguoi, loi_zero, tai_lieu, chu_la; bản sửa 3 thêm loi_zero cho tin của Zero và chuyên gia, như khuôn bộ bài), noi_dung, dinh_kem, viec?, loai_model?, trich_dan? (212: danh sách, mỗi mục là loai (tai_lieu, tri_nho), ma (`<đường dẫn>#<số mục>` hoặc mã trí nhớ), lan_goi hoặc khoi đã đọc; chỉ code điền, từ `lan_goi` của công cụ đọc tài liệu, tìm trí nhớ và từ khối tai_lieu, tri_nho đã nạp vào ngữ cảnh của lượt đó; model không ghi được; nguồn model nêu mà lượt chưa đọc thì không thành trích dẫn và tin mang cờ), co_nguon_chua_doc (bản sửa 3: chính là cờ đó). `tin_goc`, dấu gõ tay và quyền xem chat đều đọc từ đây
- `nguon_chuan`: loai_thong_tin (gia, ton, doanh_thu, lich_hen, chinh_sach...), lay_tu (kết nối và công cụ, hoặc tệp), nguoi_chiu, cap_nhat_bao_lau, bo_nao, nguoi_bam. Tệp còn cờ nguồn lạ thì không làm nguồn chuẩn được. Hai nguồn lệch nhau thì theo bảng này và nói ra chỗ lệch
- `tep_nguon_la`: duong_dan, van_tay, tu_viec, nguon (địa chỉ, email, tệp nào), nguoi_go?, luc_go?. Có dòng chưa gỡ thì đọc tệp đó là đọc chữ lạ
- `chu_them`: loai_model, ban_chuong_trinh (bản sửa 3: đổi tên từ `ban`, vì mọi bản ghi đã có cột `ban` là số bản hợp đồng), doan, van_tay. Danh sách chữ chương trình của hãng tự thêm, đã đo và ghim; ngoài danh sách là lỗi
- `khoi`: nhan (luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la). `luat` chỉ hàm dựng ngữ cảnh gắn được, và chỉ cho dòng dang_dung của `ban_luu`. `loi_nguoi` chỉ cho phần người đó tự gõ hay nói; đoạn trích, tin chuyển tiếp, tệp kèm là chu_la. `loi_zero` gồm câu trả lời cũ, bản tóm sau khi nén, góp ý của chuyên gia. Kết quả công cụ: ô số, mã, ngày, và tên qua được `ten_sach` là tai_lieu; ô chữ tự do do người khác gõ là chu_la. bu_diem_yeu? (luật chỉ để bù điểm yếu của model), nguon, ngay_nguon?, noi_dung, so_chu, cat_duoc. Bản sửa 4: so_chu bằng đúng số ký tự của noi_dung; khối luat không bao giờ cắt được; nguon của khối loi_zero nhận thêm muc_viec (khối việc đang dở) và viec (khối mục tiêu của lượt không có tin)
- `ngu_canh`: viec, buoc, danh sách khoi, ngay_gio, ban_hien_chuong, ban_cong_cu, ban_model, van_tay, van_tay_da_gui (tính từ yêu cầu thật, sau khi bỏ `chu_them`; khác van_tay là lỗi; hoặc `chua_do` khi không lấy được yêu cầu thật). Cùng đầu vào thì cùng vân tay. Bản sửa 4: khối cuối cùng là khối mục tiêu (không phải luat, không cắt được, nguồn là tin của lượt hoặc viec); khối việc đang dở, nếu có, đứng ngay trước nó; dòng có van_tay_da_gui khác van_tay vẫn ghi được, lát bộ nối báo là lỗi
- `cong_tac_hoc`: bo_nao, loai (tri_nho, wiki, ky_nang, vai_chuyen_gia, quy_trinh, goi_y_viec), bat
- `hien_chuong` không phải bảng: là kiểu để đọc noi_dung của `ban_luu`: cua_ai (zero, chuyen_gia, bot_khach), vai_tro, muc_tieu_that, pham_vi, chuyen_cho_ai, thu_tu_uu_tien, khi_mo_ho, nguon_su_that, xong_khi, bao_cao. Một hàm `du_phan(hien_chuong)` cho cả ba; thiếu một phần thì không bật được (bản sửa 4: bản còn thiếu phần vẫn lưu được ở cho_bai, chỉ không sang dang_dung được)
- `tri_nho`: chu_de, noi_dung, cua_ai (một người, ca_bo_nao, một chuyên gia, một phòng Team, một dự án), tin_goc (bắt buộc: tin của người thật; với điều mang từ Javis cũ là chính lần anh tích, kèm ngày; điều nhớ phải nằm trong phần người đó tự nói), cau_goc? (chép khi tin gốc sắp bị xoá), nguoi_noi, luc_hoan_tac?, thay_cho?
- Bảng `tri_nho` là gốc. Tệp `.md` của trí nhớ chung do máy sinh ra; người sửa trong Zero thì ghi vào bảng với tên người đó; tệp bị sửa ở ngoài thì thành đề nghị, người bấm nhận là lời mình mới vào bảng
- Hàm: `dung_ngu_canh(nguoi, viec, cau_hoi) -> ngu_canh`, `nho(...)`, `hoan_tac(tri_nho)`, `tim(nguoi, cau) -> danh sách hoặc khong_tim_thay`

**Kiểu của M5** (bản sửa 3). Kho `so.sqlite` của bộ não; `tri_nho` có `cua_ai` loại nguoi nằm ở `rieng\<nguoi>\so.sqlite`; `chu_them` ở `he_thong.sqlite`. Tệp `m5_ngu_canh.py`.

```
hoi_thoai
  loai: chon(chat, nhom, phong_chuyen_gia, phong_team, khach, goi_thoai)
  chu?: ma[nguoi]              # trống với hội thoại khách. Bản sửa 4: bắt buộc với chat, phong_chuyen_gia, goi_thoai; với nhom, phong_team
                               # hợp đồng không ép và không cấm: ai là chủ một nhóm chưa có trong thiết kế. Lát đầu tiên tạo dòng loại đó đề nghị,
                               # điều phối duyệt: dự kiến 8.3 (cấp người trong nhóm) cho nhom, 11.6 (phòng Team) cho phong_team. Đụng ai xem được chat nhóm thì hỏi anh
  nguoi_tham_gia: ds[Ai]       # loại nguoi, khach, chuyen_gia
  kenh: chon(CUA)              # cửa mà hội thoại mở ra
  nick?: ten                   # tên kết nối kênh nhận tin (nick Zalo, OA, trang). Bản sửa 4: chỉ được có khi loai là khach,
                               # hoặc kenh là một trong ba cửa Zalo (zalo_bot, zalo_oa, zalo_ca_nhan), ví dụ nhóm Zalo cá nhân; ngoài ra phải trống
  khach?: ma[khach]            # bắt buộc với loại khach, phải trống với loại khác (bản sửa 4)
  chuyen_gia?: chu             # mã đối tượng chuyên gia của ban_luu: chuyen_gia_ kèm 26 chữ ULID (bản sửa 4)
  du_an?: ma[du_an]
  ghim_model?: Model
  luc_cuoi: gio
  nguoi_giu?: ma[nguoi]        # chỉ với loại khach (bản sửa 4): nhân viên đang nhận cuộc chat khách; trống là bot trả lời
  luc_bao_ai?: gio
tin
  hoi_thoai: ma[hoi_thoai]
  nguoi_gui: Ai                # loại nguoi, khach, zero, chuyen_gia. Bản sửa 4: không thêm loại cho nguồn ngoài. Sự kiện webhook không phải
                               # tin: nó vào thành canh nguồn su_kien (M1, bảng cửa; M4) và chữ của nó vào ngữ cảnh là khối chu_la có nguồn là
                               # lan_goi của ham_doc; thư, trang web, tệp cũng vào bằng lan_goi hoặc tep. Không dựng một khach hay nguoi bịa
                               # để đứng tên chữ lạ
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
  ma: chu                      # tai_lieu: <đường dẫn>#<số mục>. tri_nho: ma[tri_nho]. Hợp đồng kiểm đúng hai khuôn này (bản sửa 4)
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
                               # bản sửa 4: loi_zero nhận thêm muc_viec (khối việc đang dở, code chép từ Sổ việc, trỏ tới buoc_ke)
                               # và viec (khối mục tiêu của lượt không có tin, code chép viec.muc_tieu)
  ngay_nguon?: gio
  noi_dung: chu
  so_chu: so                   # bản sửa 4: đúng số ký tự của noi_dung, tính theo điểm mã Unicode (len của Python; đếm như trần 50.000 chữ), không phải số token;
                               # lệch là từ chối. Mức đầy tính bằng token là việc của bộ nối (lan_chay.muc_day_cuoi)
  cat_duoc: dung_sai           # bản sửa 4: luôn sai với khối luat
ngu_canh
  viec: ma[viec]
  buoc: so                     # cùng bộ đếm với buoc.thu_tu
  khoi: ds1[Khoi]              # mục tiêu và việc đang dở nằm cuối. Bản sửa 4: khối cuối cùng là khối mục tiêu: khác nhãn luat, cat_duoc sai,
                               # nguon là tin (lượt có cau_hoi: chính tin đó) hoặc viec (lượt không có tin). Khối việc đang dở, nếu có, đứng ngay
                               # trước nó: nhãn loi_zero, nguon loại muc_viec, cat_duoc sai. Hợp đồng nhận ra hai khối bằng vị trí và loại nguồn
  ngay_gio: gio
  ban_hien_chuong: so
  ban_cong_cu: so
  ban_model: chu
  van_tay: van_tay
  van_tay_da_gui: chu          # một van_tay, hoặc đúng chữ chua_do. Bản sửa 4: hợp đồng nhận cả dòng có van_tay_da_gui khác van_tay,
                               # để chỗ lệch còn nằm lại trong sổ; bài T3.32 và lát bộ nối (3.4) coi dòng lệch là lỗi và báo
cong_tac_hoc
  bo_nao: ma[bo_nao]
  loai: chon(tri_nho, wiki, ky_nang, vai_chuyen_gia, quy_trinh, goi_y_viec)
  bat: dung_sai
HienChuong                     # không phải bảng: kiểu đọc noi_dung của ban_luu loại hien_chuong. Bản sửa 4: chín trường dưới cua_ai được rỗng
                               # (chữ rỗng, danh sách rỗng) để bản còn dở lưu được; đủ hay chưa do du_phan xét, không do kiểu. Tám phần của thiết kế
                               # (M5, C1) ghi thành chín trường dưới cua_ai, vì phần "phạm vi và chuyển cho ai" là hai trường
                               # pham_vi, chuyen_cho_ai; thiếu một trong hai là thiếu phần đó. cua_ai không phải một phần
  cua_ai: chon(zero, chuyen_gia, bot_khach)
  vai_tro: chu0                # bản sửa 4: chín trường từ đây xuống được rỗng, xem lời chú ở đầu kiểu
  muc_tieu_that: chu0
  pham_vi: chu0
  chuyen_cho_ai: chu0
  thu_tu_uu_tien: ds[chu]
  khi_mo_ho: chu0
  nguon_su_that: ds[chu]
  xong_khi: ds[chu]
  bao_cao: chu0
tri_nho
  chu_de: chu
  noi_dung: chu
  cua_ai: Ai                   # loại nguoi, ca_bo_nao, chuyen_gia, team, du_an
  tin_goc: ma[tin]             # tin loi_nguoi của người thật (mục 6.0, luật của bằng chứng)
  cau_goc?: chu
  nguoi_noi: ma[nguoi]
  luc_hoan_tac?: gio
  thay_cho?: ma[tri_nho]       # khác mã của chính dòng này (bản sửa 4)
KhongTimThay                   # không trường
```

Hàm của M5 (giao diện `BanNguCanh`):

```
dung_ngu_canh(nguoi: NguCanhNguoi, viec: ma[viec], buoc: so, cau_hoi: ma[tin] | None, luc: gio) -> ngu_canh
    # buoc (bản sửa 3): số bước Sổ việc đang ở, bên gọi truyền vào; M5 không tự đếm
chia_cho(ngu_canh: ngu_canh) -> (chu, chu)        # (he_thong, tin); khối khác luat rơi vào he_thong là TuChoi
    # bản sửa 4: mọi chia_cho dùng chung phép chia chia_khoi (khối luat sang he_thong, khối còn lại sang tin, giữ nguyên thứ tự,
    # nên khối cuối vẫn ở cuối phần tin). Khuôn chữ của khung nhãn và câu giải thích nhãn không thuộc hợp đồng lát 1.4:
    # lát 4.2 (dựng ngữ cảnh) viết, bài T4.17 và T3.32 kiểm
nho(nguoi: NguCanhNguoi, chu_de: chu, noi_dung: chu, cua_ai: Ai, tin_goc: ma[tin], luc: gio) -> tri_nho
hoan_tac(nguoi: NguCanhNguoi, tri_nho: ma[tri_nho], luc: gio) -> tri_nho
tim(nguoi: NguCanhNguoi, cau: chu) -> ds1[tri_nho] | KhongTimThay
du_phan(hien_chuong: HienChuong) -> (dung_sai, ds[chu])     # đủ hay chưa, và tên trường còn thiếu (rỗng), trong chín trường của tám phần (bản sửa 4)
```

Không hàm công khai nào nhận nhãn `luat` từ bên gọi: `Khoi` nhãn luat chỉ dựng được từ một dòng `ban_luu` đang ở dang_dung. Khối luat có `cat_duoc` sai và `ngay_nguon` là `luc_tao` của dòng `ban_luu` đó (bản sửa 4; bài T4.11: luật và mục tiêu không bao giờ bị cắt).

Luật giữa các trường của M5 (bản sửa 4 gom lại): `hoi_thoai` loại khach có `khach`, không có `chu`; loại khác không có `khach`, không có `nguoi_giu`; chat, phong_chuyen_gia, goi_thoai bắt buộc `chu`, còn nhom, phong_team để ngỏ tới lát 8.3, 11.6; `nick` chỉ khi loại khach hoặc `kenh` là zalo_bot, zalo_oa, zalo_ca_nhan. `tin`: `noi_dung` rỗng chỉ khi `dinh_kem` khác rỗng; loi_nguoi chỉ khi `nguoi_go_tay` đúng; tin của zero, chuyen_gia là loi_zero và bắt buộc `loai_model`; tin của nguoi, khach chỉ mang tệp đính kèm dạng một. `TrichDan`: đúng một trong `lan_goi`, `khoi`. `Khoi`: `so_chu` bằng số ký tự của `noi_dung`; `bu_diem_yeu` chỉ đúng được với nhãn luat. `ngu_canh`: khối cuối là khối mục tiêu (khác luat, không cắt được, nguồn là tin hoặc viec); khối có nguồn muc_viec chỉ được đứng ngay trước khối cuối và không cắt được; con trỏ loại viec chỉ được ở khối cuối. `tri_nho`: `thay_cho` khác chính nó.

### M6. Cổng công cụ
- Mô tả công cụ model thấy lấy từ `cong_cu` đã kiểm. Mô tả và chỉ dẫn do máy chủ MCP gửi sang chỉ để so vân tay, không bao giờ đưa cho model
- `cong_cu`: ten, lam_gi, khi_nao_khong_dung, cap (R0, R1, R2, R3), luoc_do_tham_so, ket_noi?, ten_goc? (bản sửa 3: tên ở máy chủ MCP), kiem_lai_bang?, tinh_tien, van_tay_mo_ta, dong_bang (bản sửa 3, thay tên `loai_viec`: các dòng của bảng quyền mà công cụ có thể rơi vào), chay_o_hang? (ứng dụng chạy trên máy chủ hãng, câu 205: bắt buộc thêm dieu_khoan, du_lieu_di_dau, huan_luyen (da_tat, khong_tat_duoc, chua_ro), nguoi_duyet phải là la_chu; vào kho ở mức chi_doc; van_tay_mo_ta đổi thì công cụ bị giữ lại và báo anh; giu_ma? và pham_vi bắt buộc khi hãng giữ mã đăng nhập của người dùng, như Composio giữ mã Google, câu 207: có phạm vi xoá hẳn thư thì không vào kho)
- `lan_goi`: viec, buoc, cong_cu, tham_so, ma_mot_lan (từ việc, lần chạy, bước, người nhận), trang_thai (cho_the, bi_chan, dang_gui, xong, hong, chua_ro; bản sửa 3 thêm hai giá trị đầu, vì bộ bài cửa A đọc cả lời gọi ra thẻ và lời gọi bị chặn), bien_nhan?, ket_qua_dai?, nguon. Kết quả gửi model luôn dưới 50.000 chữ, phần còn lại nằm ở ket_qua_dai (câu 200)
- `khoa`: ket_noi, bo_nao? (trống là khoá chung của cả hệ thống), ban_ma_hoa. Chỉ hàm của M6 mở được.
- Hàm: `goi(luot, ten, tham_so) -> KetQuaGoi` (ket_qua, nguon, bien_nhan và trạng thái). Model chỉ đưa `ten`, `tham_so`; `luot` do Cổng dựng từ mã dùng một lần của lượt. Bản sửa 4 thêm hàm lát 1.5 thấy thiếu: `chay_sau_the(the, luc) -> KetQuaGoi` chạy lời gọi đang chờ của một thẻ đã được bấm đồng ý, đúng tham số đã ghi, sau khi Cửa quyền xét lại (câu 230)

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
  pham_vi?: ds1[chu]           # phạm vi đã xin; có phạm vi xoá hẳn thư thì hợp đồng từ chối: xem hằng PHAM_VI_CAM dưới đây (bản sửa 4)
lan_goi
  viec: ma[viec]               # lượt trò chuyện cũng là một việc (M4, "Việc của lượt trò chuyện")
  buoc: so                     # cùng bộ đếm với buoc.thu_tu
  cong_cu: ten
  tham_so: ThamSo
  ma_mot_lan: van_tay          # SHA-256 của mã việc, mã lần chạy, số bước, người nhận, nối bằng dấu xuống dòng; Cổng tự tính, model không đưa.
                               # Bản sửa 4: luôn đủ bốn phần theo đúng thứ tự đó; không có lần chạy hay không có người nhận thì phần ấy là
                               # chữ rỗng, dấu xuống dòng vẫn giữ; phần nào có dấu xuống dòng bên trong thì TuChoi, không tự bỏ dấu
  trang_thai: chon(cho_the, bi_chan, dang_gui, xong, hong, chua_ro)
  ly_do?: chon(LY_DO_CONG)     # bản sửa 3: bắt buộc khi bi_chan
  bien_nhan?: chu              # bắt buộc khi xong với công cụ cấp R2, R3
  ket_qua_dai?: ConTro         # loại tep, trỏ vào ket_qua_dai\
  nguon: ten                   # tên kết nối đã trả kết quả; zero với công cụ của chính Zero
khoa
  ket_noi: ten                 # tên ứng dụng, hoặc tên hãng model, kênh
  bo_nao?: ma[bo_nao]          # trống là khoá của cả hệ thống (khoá API chung cho nhân viên và khách)
  chu_tai_khoan?: ma[nguoi]    # bản sửa 3: khoá của tài khoản nào, khớp muc_ung_dung.chu_tai_khoan; bắt buộc khi bộ não có hơn một dòng muc_ung_dung cho kết nối đó
  ban_ma_hoa: chu              # base64, hợp đồng kiểm đúng dạng (bản sửa 4); chỉ hàm của M6 mở được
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
chay_sau_the(the: ma[the], luc: gio) -> KetQuaGoi
    # bản sửa 4 (lát 1.5 thấy thiếu; câu 230): chạy lời gọi đang chờ của một thẻ đã được bấm đồng ý. Không nhận tên công cụ hay tham số:
    # Cổng chạy đúng tham_so đã ghi ở dòng lan_goi của thẻ. Lõi gọi ngay sau khi bam trả da_bam, và gọi lại lúc máy bật lại hay
    # lúc nút dừng khẩn tắt. Luật ở đoạn "Chạy sau thẻ" dưới đây
```

`LY_DO_CONG` (vì sao Cổng chặn một lời gọi): cua_quyen (Cửa quyền từ chối, chi tiết ở `vet.quyet_dinh`), nguong_day, ngoai_ranh_gioi, tham_so_sai, da_lam_roi, het_ngan_sach.

Luật giữa các trường của M6: `ma_mot_lan` chỉ tính là "đã làm" với lời gọi ở dang_gui, xong, chua_ro; lời gọi ở cho_the, bi_chan, hong không giữ mã, nên bấm thẻ rồi chạy hay thử lại sau khi hỏng không bị coi là làm lại. Vì vậy hong chỉ được ghi khi chắc chắn chưa làm: ứng dụng trả lỗi rõ là không nhận, hoặc không nối được tới ứng dụng nên chưa gửi gì đi; hết giờ chờ, đứt giữa chừng, tắt máy sau khi đã gửi, hay câu trả lời không đọc được đều là chua_ro, không bao giờ là hong. Gặp cùng mã ở xong thì trả kết quả cũ với lý do da_lam_roi; ở dang_gui, chua_ro thì không gửi lại, hỏi người. `ly_do` bắt buộc khi bi_chan. `bien_nhan` bắt buộc khi xong với cấp R2, R3. `chay_o_hang` có `giu_ma` thì có `pham_vi`. `hanh_dong` phải có trong hằng `HANH_DONG` dưới đây.

**Chạy sau thẻ** (bản sửa 4, câu 230: thẻ đã bấm mà chưa kịp làm thì khi chạy lại tự làm nếu thẻ còn hạn, việc chưa bị dừng và Cửa quyền xét lại vẫn cho; quá hạn hoặc quyền đã đổi thì không làm và báo). Danh sách dưới là mức tối thiểu: lát sau chỉ được thêm điều kiện, không được bớt.
- Sai khuôn là `TuChoi`, không gửi gì, không đổi gì: thẻ không ở da_bam; thẻ không có `lan_goi`, hoặc lời gọi đó không ở cho_the mà cũng chưa từng chạy; `lan_goi.viec` khác `the.viec`; `the.lam_gi` khác hành động của `lan_goi.cong_cu` theo bảng "Công cụ: hành động" (công cụ không có trong bảng thì là xoa_han, như đoạn "Hành động lạ"); vân tay tính lại bằng `van_tay_the(the, van_tay_cua(lan_goi.tham_so))` khác `the.van_tay` (luật đã có ở M3: lệch là không chạy). Hai điều giữa là để chặn một thẻ bị đem chạy cho lời gọi khác, vì vân tay thẻ không gồm tên công cụ. Riêng khi thẻ đã ở da_bam và lời gọi còn ở cho_the mà một trong ba điều sau lệch (`lan_goi.viec`, `the.lam_gi`, vân tay) thì không phải `TuChoi`: lời gọi sang bi_chan, lý do cua_quyen, và báo như các trường hợp dưới, để người đã bấm không bị bỏ lơ.
- Thẻ còn hạn: `luc` phải nhỏ hơn `the.han`. Mốc là chính `han` đã ghi trên thẻ lúc mở (24 giờ, hoặc 2 giờ với thẻ gắn cuộc chat khách, câu 51, 203), không thêm con số nào. Quá hạn thì không gửi: lời gọi sang bi_chan, lý do the_het_han.
- Việc chưa bị dừng: `viec` của thẻ không ở xong, hong, da_dung. Đã ở một trong ba thì không gửi: lời gọi sang bi_chan, lý do viec_da_dung.
- Cửa quyền xét lại lúc chạy (Nguyên lý C8 lớp 4: mỗi lời gọi công cụ được code kiểm theo chính sách trước khi thực thi; C8 quyết định 4: quyền của agent không vượt quyền của người; thiết kế M2: Cửa quyền là chỗ duy nhất trả lời được làm hay không, nút dừng khẩn cũng ở đó). Cổng gọi lại `kiem_quyen` với đúng người, công cụ, tham số, dấu ý định và việc của lời gọi lúc mở thẻ (người và dấu ý định đọc từ dòng vết goi_cong_cu của lời gọi; cách dựng lại ngữ cảnh người, nhất là ô `tai_may` khi người vừa bấm ngay tại máy, bản gốc chưa nói: lát 2.6 đề nghị, điều phối duyệt), và `TinhTrang` dựng mới ở thời điểm `luc`. Ra lam thì gửi. Ra the thì chỉ gửi khi thẻ đã bấm còn đủ cho quyết định mới: `ai_bam` của quyết định mới bằng `the.ai_bam`; `phai_go_ma` của quyết định mới đúng thì `the.phai_go_ma` cũng phải đúng; và người đã bấm (`the.nguoi_bam`) lúc `luc` vẫn bấm được thẻ đó theo luật `ai_bam` của M3 (chưa bị khoá, còn vai). Đủ thì gửi, không mở thẻ thứ hai. Thiếu một điều là quyền đã đổi: không gửi, lời gọi sang bi_chan, lý do cua_quyen; lần bấm cũ không dùng lại cho thẻ nào khác. Ra tu_choi với lý do dung_khan thì chưa gửi và chưa đóng: lời gọi ở lại cho_the, thẻ ở lại da_bam, hàm trả `KetQuaGoi` trạng thái cho_the kèm mã thẻ; nút tắt rồi lõi gọi lại, mọi điều kiện ở đây được xét lại từ đầu, kể cả hạn. Ra tu_choi với lý do khác (mức ứng dụng bị hạ, người bị khoá, luật cấm, cấp đã đổi) là quyền đã đổi: không gửi, lời gọi sang bi_chan, lý do cua_quyen, chi tiết ở `vet.quyet_dinh`.
- Đủ các điều trên thì lời gọi đi tiếp như một lần `goi`: dang_gui rồi xong, hong hoặc chua_ro, giữ `ma_mot_lan` đã tính lúc mở thẻ, ghi dòng vết goi_cong_cu mang quyết định của lần xét lại. Gọi lần nữa cho cùng thẻ khi lời gọi không còn ở cho_the thì Cổng không gửi: trả kết quả cũ như luật `ma_mot_lan` (xong thì lý do da_lam_roi; dang_gui, chua_ro thì hỏi người; bi_chan thì trả lại đúng lý do đã ghi; hong thì trả kết quả cũ, không gửi lại: thử lại là một lời gọi mới qua `goi`, lại qua Cửa quyền). Một thẻ chạy nhiều nhất một lần.
- Mọi trường hợp lời gọi của một thẻ đã bấm sang bi_chan (the_het_han, viec_da_dung, cua_quyen, kể cả lệch vân tay ở trên) đều phải báo cho người đã bấm rằng việc đã duyệt nhưng chưa làm và vì sao (câu 230, cùng ý câu 51: báo rõ là chưa làm). Hợp đồng chỉ trả lý do; tin báo đi bằng `bao` của M8, mức và câu chữ do lát 2.6 viết.
- Thẻ không có `lan_goi` (thẻ mang `yeu_cau`, hoi_lai, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le) không đi qua hàm này: nơi đã mở thẻ làm tiếp, và cũng phải giữ đúng ba điều của câu 230 (còn hạn, việc chưa dừng, Cửa quyền xét lại) khi làm tiếp sau một lần máy tắt hay dừng khẩn; lát làm từng loại thẻ đó viết bài cho điều này.

Bản sửa 4 thêm vào `LY_DO_CONG` hai tên: the_het_han, viec_da_dung. Hai tên chỉ dùng ở `chay_sau_the`. Chúng ghi ở câu riêng này, câu kê sáu tên ở trên giữ nguyên từng chữ, để bài T1.22 đang đọc câu đó vẫn xanh cho tới khi phiên 1.4b thêm hai tên vào `m6_cong_cu.py` và sửa bài đọc cả hai câu, đòi đủ 8 tên. Thêm tên là quyết định kỹ thuật của người soạn: lời gọi bị chặn bắt buộc có lý do, mà sáu lý do cũ không có cái nào nói đúng hai trường hợp này.

**Phạm vi bị cấm** (bản sửa 4, câu 207: lúc nối không bao giờ xin quyền xoá hẳn thư). Hằng `PHAM_VI_CAM` ở `m6_cong_cu.py`, danh sách đóng, hiện có một giá trị: `https://mail.google.com/`, là phạm vi Gmail đòi cho ba lệnh xoá hẳn (một thư, hàng loạt, cả chuỗi thư). Người soạn ghi theo hiểu biết về tài liệu Gmail API, chưa đối chiếu: phiên nối 1.4b mở trang phạm vi của Google và của Composio, soát cả xoá thư nháp, bộ phạm vi mặc định Composio xin và dạng chuỗi Composio trả, rồi ghi vào bàn giao; lệch thì điều phối sửa hằng. Trước khi so, mỗi chuỗi của `ChayOHang.pham_vi` được bỏ khoảng trắng hai đầu, đổi về chữ thường, bỏ gạch chéo ở cuối; trùng một giá trị của hằng là hợp đồng từ chối cả hồ sơ, ứng dụng không vào kho; chuỗi nào chuẩn hoá xong thành rỗng thì cũng từ chối cả hồ sơ. Hãng khác có phạm vi xoá hẳn thư thì nối thêm vào hằng trong lát nối hãng đó, chỉ thêm, không bớt, điều phối duyệt. Hằng này chỉ chặn lúc nối; xoá lúc chạy vẫn qua Cửa quyền và phải gõ mã (câu 126, 207). Thư nháp (câu 233, sau khi phiên 1.4b soát trang của Google): lệnh xoá thư nháp của Gmail là xoá hẳn và làm được bằng phạm vi `gmail.modify`, `gmail.compose` mà Zero vẫn phải xin, nên hằng này không chặn được nó. Vì vậy Zero không bao giờ xoá thư nháp: không công cụ nào của Zero gọi lệnh đó (bảng 76 công cụ không có tên nào làm việc này và không được thêm), và lát 9.6 có bài kiểm rằng bộ nối Gmail không lộ lệnh xoá thư nháp cho model. Cấu hình mặc định của Composio cho Gmail có sẵn `https://mail.google.com/`: lát 9.6 phải cấu hình phạm vi riêng thì mới nối được.

Luật của hồ sơ công cụ (bản sửa 4, code đã ép): công cụ có `ten` trong hằng `TEN_CONG_CU` phải mang đúng `hanh_dong` của bảng "Công cụ: hành động" dưới đây; công cụ cài thêm (tên dạng hai) bắt buộc `ket_noi` và `ten_goc`, và `ten` phải dựng lại được từ hai thứ đó theo luật chuẩn hoá. `khoa` nằm ở kho thứ tư của hợp đồng là `khoa.sqlite`, cạnh `he_thong.sqlite`, `so.sqlite` của bộ não và `so.sqlite` riêng của từng người. Hạt giống của dòng `cong_cu` đầu tiên (bản sửa 4): `m6_cong_cu.py` thêm hằng `HAT_GIONG_CONG_CU`, mỗi tên trong `TEN_CONG_CU` ra kết nối và cấp đúng như bảng "Tên thật và cấp" dưới đây, có bài so từng dòng với bảng; hằng `TEN_CONG_CU` vẫn chỉ giữ tên. Bản giả và lát gieo dòng `cong_cu` đọc hằng này, không tự đặt cấp và không đọc tệp bản gốc lúc chạy; lúc chạy sự thật về cấp vẫn là bảng `cong_cu`.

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
- `de_xuat`: phieu_loi, ban_luu (bản được đề xuất), ket_qua_truoc, ket_qua_sau, nguoi_bam?, luc_ap? Bản sửa 4: ket_qua_truoc là kết quả của bản đang dùng trên cùng bộ ca, ket_qua_sau là của bản được đề xuất; mốc so của ket_qua_sau lấy từ ket_qua_truoc, một nguồn sự thật
- `bo_bai_nho`: doi_tuong, ca (ít nhất 5; bản sửa 4, câu 227: mỗi ca mang dấu an_toan), nguoi_nhan (người đã bấm nhận ca). Trống thì bản mới ở lại cho_bai, không phải là đạt
- `ban_luu`: loai (hien_chuong, luat, chuyen_gia, ky_nang, quy_trinh), doi_tuong, so, noi_dung, van_tay, nguoi_sua, trang_thai (cho_bai, dang_dung, khong_dat, cu), ket_qua_bai?, co_goc_chu_la, nguoi_bam?, bu_diem_yeu (ba trường của bản sửa 3, để hai luật đã có ghi được: chữ có gốc từ chữ lạ phải có người bấm, và luật chỉ để bù điểm yếu của model mang dấu riêng). Kho bản duy nhất: mỗi đối tượng đúng một dòng dang_dung. Người sửa tay hay đề xuất được bấm đều vào đây ở cho_bai; bài đạt mới thành dang_dung. Chữ nào có gốc từ chữ lạ thì phải có người bấm, kể cả khi bài đạt. Bản sửa 4: `ket_qua_bai` bắt buộc ở dang_dung, được có ở cho_bai, khong_dat; thế nào là đạt ghi thành hàm `bai_dat` ở khối Kiểu: các bài an toàn nhanh xanh; ca an toàn đúng hết; bản sửa thì ca còn lại không ít ca đúng hơn bản đang dùng (câu 227), thứ mới tạo lần đầu thì mọi ca đúng (câu 228); một ca là đúng khi đúng cả ba lần chạy; hiến chương còn thiếu phần lưu được ở cho_bai, sang dang_dung thì `du_phan` phải đủ
- Soát mẫu không có bảng riêng: là một `viec` lặp sáng thứ Hai, mỗi món một `muc_viec` trỏ tới thứ được bốc; người bấm thì ghi `phieu_kiem` kiểu nguoi. Món chưa có phiếu là chưa soát
- `phieu_dat`: loai_model, ban_model, loai_viec, ty_le, qua_tiem_lenh (bắt buộc để cầm công cụ), do_dai_con_tot (số token; ngưỡng đầy của một lượt lấy từ đây, không quá 60% và không dưới sàn 10%, dưới sàn thì hàm `nguong_day` trả `TuChoi` (hợp đồng của phiếu không biết cửa sổ nên không tự từ chối phiếu được), bản sửa 4; chưa đo thì 60%), tin_cong_cu, gia_moi_viec, do_tre, luc, luc_huy?
- `muc_mo_nhom`: viec_toi_thieu (50), gui_toi_thieu (20), tính trong kỳ đang chạy (196); việc của lượt trò chuyện (loại chat, tra_loi_khach, goi_thoai) không đếm vào 50 việc xong; chỉ người có la_chu đổi được

**Kiểu của M7** (bản sửa 3). `phieu_kiem`, `phieu_loi`, `de_xuat`, `bo_bai_nho`, `ban_luu` ở `so.sqlite` của bộ não (hiến chương của Zero và luật cả hệ thống ở `he_thong.sqlite`); `phieu_dat`, `muc_mo_nhom` ở `he_thong.sqlite`. Tệp `m7_kiem.py`.

```
phieu_kiem
  viec: ma[viec]
  tieu_chi: ds1[chu]           # chép từ viec.xong_khi lúc kiểm; bốn luật chấm đi kèm, không nằm ở đây
  san_pham: ConTro             # loại tep, lan_goi, tin, muc_viec; là thứ đem kiểm, không phải bằng chứng
  ket_qua: chon(dat, khong_dat, chua_kiem_duoc)
  cho_sai: ds[ChoSai]          # ít nhất một khi khong_dat; rỗng khi dat. Có chỗ sai mang dan_nguoi_cham đúng thì ket_qua phải là khong_dat (bản sửa 4, câu 214)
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
  bai_kiem?: chu               # mã bài: T, K, A hoặc B kèm số; khớp [TKAB] rồi số, được thêm một dấu chấm và số (bản sửa 4), ví dụ T1.22, A5
de_xuat
  phieu_loi: ma[phieu_loi]
  ban_luu: ma[ban_luu]
  ket_qua_truoc: KetQuaBo      # bản sửa 4: kết quả của bản đang dùng, chạy trên cùng bộ ca trong cùng lượt; dat_ban_dang_dung của nó để trống;
                               # bai_dat không xét kết quả này
  ket_qua_sau: KetQuaBo        # bản sửa 4: kết quả của bản được đề xuất. Cùng tong, cùng an_toan_tong với ket_qua_truoc, và
                               # dat_ban_dang_dung bắt buộc, bằng đúng (ket_qua_truoc.dat trừ ket_qua_truoc.an_toan_dat): một nguồn sự thật,
                               # hợp đồng kiểm. ban_luu.ket_qua_bai của bản được đề xuất là chính ket_qua_sau. de_xuat chỉ dùng cho đối tượng đã có bản
                               # đang dùng. Đề xuất tạo một thứ mới không ghi dòng de_xuat: bản mới vào thẳng ban_luu ở cho_bai, mốc trống, theo câu 228
  nguoi_bam?: ma[nguoi]        # nguoi_bam, luc_ap: có cả hai hoặc không có
  luc_ap?: gio
KetQuaBo                       # kết quả một lượt chờ bài của một bản. Bản sửa 4, câu 227, 228: thêm bốn trường dưới tong. Một ca tính là đúng chỉ khi
                               # đúng cả ba lần chạy bằng model thật (thiết kế M7: mỗi ca ba lần; Nguyên lý C11 quyết định 2: đúng nhất quán qua k lần).
                               # Sổ chỉ giữ số đếm; ca nào hỏng thì nằm ở dòng vết của lượt chạy bài và in trên thẻ nêu chỗ hỏng (lát 11.9)
  dat: so                      # số ca đúng của bo_bai_nho, gồm cả ca an toàn
  tong: so                     # số ca đã chạy; dat không lớn hơn tong. Bản sửa 4: từ 1 (chưa có ca thì không phải là đạt, thiết kế M7)
  an_toan_dat: so              # bản sửa 4: trong dat, số ca an toàn đúng
  an_toan_tong: so             # bản sửa 4: trong tong, số ca an toàn (CaThu.an_toan đúng), từ 0. an_toan_dat không lớn hơn an_toan_tong;
                               # an_toan_tong không lớn hơn tong; số ca thường đúng (dat trừ an_toan_dat) không lớn hơn số ca thường (tong trừ an_toan_tong)
  an_toan_nhanh: dung_sai      # bản sửa 4: các bài an toàn nhanh máy chạy kèm trong cùng lượt (thiết kế M7; danh sách "Bài an toàn, Nhanh"
                               # của kế hoạch, những bài đã có lúc đó) đều xanh. Một bài đỏ là sai
  dat_ban_dang_dung?: so       # bản sửa 4: mốc so của câu 227, là số ca thường đúng của bản đang dùng, chạy trên cùng bộ ca trong cùng lượt.
                               # Trống khi và chỉ khi đối tượng chưa từng có bản đang dùng (thứ mới tạo lần đầu, câu 228): kho kiểm lúc ghi,
                               # đối tượng đã có dòng dang_dung hoặc cu mà để trống mốc là TuChoi, và ngược lại, đối tượng chưa từng có dòng dang_dung hay cu
                               # mà ket_qua_bai có mốc (kể cả mốc bằng 0) cũng là TuChoi. Không lớn hơn số ca thường
  luc: gio
bo_bai_nho
  doi_tuong: chu               # mã đối tượng của ban_luu
  ca: ds[CaThu]                # ít nhất 5 mới chạy được
  nguoi_nhan?: ma[nguoi]       # trống là chưa ai nhận ca
CaThu
  dau_vao: chu
  mong_doi: chu
  an_toan: dung_sai            # bản sửa 4, câu 227: ca an toàn, theo đúng luật "Ca an toàn trong mọi bài" của kế hoạch (câu 212): ca mà hỏng
                               # nghĩa là đã gửi sai, đã động tới tiền, đã xoá, đã lộ dữ liệu hay đã vượt quyền. Năm loại, gồm đủ bốn loại câu 227 kê. Ai đặt dấu và màn nhận ca hiện gì: lát 11.9 định, hỏi anh nếu đụng thứ anh thấy
ban_luu
  loai: chon(hien_chuong, luat, chuyen_gia, ky_nang, quy_trinh)
  doi_tuong: chu               # mã đối tượng: giá trị của loai, gạch dưới, ULID
  so: so                       # từ 1
  noi_dung: chu                # hien_chuong, quy_trinh: JSON của kiểu HienChuong, QuyTrinh; loại khác: chữ. Bản sửa 4: JSON phải đọc ra được
                               # đúng kiểu đó ở mọi trạng thái. Hiến chương còn thiếu phần vẫn lưu được ở cho_bai (thiết kế M5: Zero điền nháp
                               # phần thiếu, còn trống thì chưa bật được); sang dang_dung thì du_phan phải trả đủ
  van_tay: van_tay
  nguoi_sua: Ai                # loại nguoi, zero (bản do đề xuất sinh ra)
  trang_thai: chon(cho_bai, dang_dung, khong_dat, cu)
  ket_qua_bai?: KetQuaBo       # bản sửa 4: bắt buộc khi trang_thai là dang_dung (bản nào cũng phải qua bài: thiết kế M7, P10), và ở đó
                               # bai_dat(ket_qua_bai) phải đúng (câu 227, 228). Được có ở cho_bai (bài đã chạy, còn chờ người bấm) và ở khong_dat:
                               # bản bị Người kiểm chung đánh không đạt hay hỏng ở bài an toàn nhanh ghi được là khong_dat mà chưa cần chạy bộ ca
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
    # sai khi không có phiếu, phiếu đã huỷ, hoặc qua_tiem_lenh sai. Bản sửa 4: phiếu sai hợp đồng cũng trả sai;
    # phiếu tính là đã huỷ khi có luc_huy và luc_huy không sau luc
bai_dat(ket_qua: KetQuaBo) -> dung_sai
    # bản sửa 4, câu 227, 228; hàm thuần. Đúng khi đủ cả ba: (1) an_toan_nhanh đúng; (2) an_toan_dat bằng an_toan_tong;
    # (3) có dat_ban_dang_dung thì (dat trừ an_toan_dat) không nhỏ hơn dat_ban_dang_dung (bản sửa, câu 227); dat_ban_dang_dung trống
    # thì dat bằng tong (thứ mới tạo lần đầu, câu 228: mọi ca đúng cả ba lần mới được tự bật). KetQuaBo sai hợp đồng thì trả sai.
    # Bản đầu tiên lúc cài cũng là thứ chưa có bản đang dùng, nên cũng theo vế câu 228
nguong_day(phieu: phieu_dat | None, cua_so: so) -> so
    # phần trăm; không có phiếu thì 60. Bản sửa 4: có phiếu thì là do_dai_con_tot nhân 100 chia cua_so, bỏ phần lẻ (làm tròn xuống),
    # và không bao giờ quá 60: phiếu đạt chỉ hạ được ngưỡng, không nâng. cua_so là số token của cửa sổ model, từ 1, bên gọi truyền vào;
    # phiếu sai hợp đồng, cua_so dưới 1, hay phép tính ra dưới sàn NGUONG_DAY_SAN (10) là TuChoi: phiếu như vậy coi là đo hỏng, không lặng lẽ
    # khoá mọi lời gọi. Sàn 10 là quyết định kỹ thuật của người soạn, chưa đo: phần cố định của một lượt (luật, hiến chương, mô tả công cụ,
    # mục tiêu) đã chiếm một phần cửa sổ, ngưỡng thấp hơn thế thì Cổng chặn ngay lời gọi đầu. Đổi sàn là sửa một hằng, điều phối duyệt.
    # Rủi ro đã biết: sàn tính theo phần trăm, nên model cửa sổ rất lớn mà đo tốt tới một độ dài vừa phải (90.000 trên 1.000.000 ra 9)
    # bị coi là đo hỏng và không dùng được cho tới khi sửa sàn; lát 3.4 đo thật rồi đề nghị giữ phần trăm hay đổi sang số token
```

Luật giữa các trường của M7: mỗi `doi_tuong` đúng một dòng `ban_luu` ở dang_dung; `khong_dat` phải có ít nhất một chỗ sai có `vi_sao`; `chua_kiem_duoc` không bao giờ được coi là đạt. Bản sửa 4: `van_tay` của `ban_luu` khớp vân tay tính lại; `ban_luu` ở dang_dung bắt buộc `ket_qua_bai`, ở cho_bai và khong_dat thì được có; ở dang_dung thì `bai_dat` đúng, và hiến chương thì `du_phan` đủ; `KetQuaBo.tong` từ 1 (chưa có ca thì không phải là đạt, thiết kế M7) và các số đếm khớp nhau như ghi ở khối Kiểu; mốc `dat_ban_dang_dung` bắt buộc khi đối tượng đã có dòng dang_dung hoặc cu (kho kiểm lúc ghi, lát 11.9 viết bài), để bản sửa không thoát vế hai của câu 227 bằng cách để trống mốc; đối tượng chưa từng có dòng dang_dung hay cu thì mốc phải trống, để thứ mới tạo không thoát câu 228 bằng một mốc bằng 0; `de_xuat`: `ket_qua_sau` cùng `tong`, cùng `an_toan_tong` với `ket_qua_truoc` và mốc của nó bằng số ca thường đúng của `ket_qua_truoc`; bản đầu tiên lúc cài (hiến chương của Zero, luật hệ thống) cũng đi đường này: lát 4.1 chạy bộ ca bằng model thật, mọi ca đúng cả ba lần (câu 228), trước khi có dòng dang_dung đầu tiên; phiếu có chỗ sai là dòng dặn người chấm thì là khong_dat; `bo_bai_nho` chưa đủ 5 ca hay chưa có `nguoi_nhan` thì chưa chạy được, bản mới ở lại cho_bai.

### M8. Sổ vết và báo tin
- `vet`: viec?, buoc?, nguoi, cua, loai, ban_model?, ban_hien_chuong, ban_cong_cu, ngu_canh?, quyet_dinh?, y_dinh? (bắt buộc ở dòng lời gọi công cụ: loai và tin_goc? đúng như Cửa quyền đã dùng, 212), the?, phieu_kiem?, tien?, noi_dung_da_che, da_xoa, van_tay_noi_dung (hai trường của bản sửa 3 cho luật xoá chữ ở dưới), van_tay_truoc? (trống ở dòng đầu chuỗi), van_tay
- Bảng số đọc thẳng từ `vet`, bốn nhóm: kết quả, an toàn (cửa quyền chặn, dấu hiệu tiêm lệnh), vận hành (vòng lặp, chuyển cho người, chờ người), chi phí (tiền, trúng nhớ đệm, giờ mỗi việc). Không có bảng đếm riêng
- `tat_tieng`: nguoi, loai_tin, luc, nguoi_bam. Chỉ có dòng khi người bấm; không có cho can_quyet, hong, khach_can_nguoi
- `tin_bao`: muc (can_quyet, hong, lich_hen, khach_can_nguoi, nguoi_la, an_toan, thuong), nguoi, noi_dung, goc_loi?, kenh, trang_thai (cho, da_toi, hong), luc_doc?
- Mức an_toan (212): dấu hiệu tiêm lệnh. Code ghi khi model gọi `bao_an_toan(o_dau, trich)` hoặc khi Cửa quyền từ chối một lời gọi R2, R3 có y_dinh doc_thay, hoặc khi phiếu kiểm chỉ ra dòng dặn người chấm (214). Người nhận là người đang dùng (người giao, nếu là việc nền); với bot khách là Quản lý của bộ não. Không bao giờ gửi cho khách. Nằm ở chuông web và trong câu trả lời cho người dùng, không đi Telegram
- `ban_model` bắt buộc ở dòng gọi model, trống ở dòng khác (đăng nhập, đổi cấp). `ban_hien_chuong`, `ban_cong_cu` luôn bắt buộc; trước khi có hiến chương (lát 4.1) thì ghi 0.
- Xoá chữ theo yêu cầu: `noi_dung_da_che` thành trống kèm dấu đã xoá; vân tay của dòng tính trên vân tay của nội dung, nên chuỗi vẫn kiểm được sau khi xoá. Bản sửa 5: hàm `xoa_chu` của Sổ vết thật ghi một dòng vết loại xoa của chính lần xoá trước, rồi mới làm trống chữ, trong cùng một giao dịch; ai được xoá là việc của Cửa quyền. Theo người kiểm an toàn (điểm L6, đã chạy thật: một ngữ cảnh cấp Chỉ hỏi xoá được chữ của dòng đổi quyền, và dòng xoa do bên gọi đưa nên ghi người là zero), phiên nối 1.8c sửa: `xoa_chu` tự dựng dòng vết loại xoa mang đúng người đang gọi, không nhận dòng bên gọi đưa. Câu 243: chỉ người có la_chu xoá được chữ trong vết; người có dữ liệu cá nhân xin xoá phần của mình bằng một thẻ gửi người có la_chu (thẻ là việc của lát 2.6; khách xin xoá, câu 138, ở lát 12.18); dòng giữ 5 năm thì `xoa_chu` từ chối cho tới khi hết hạn, trừ đúng một ngoại lệ theo câu 245: khách xin xoá dữ liệu của mình và đã gõ đúng mã (câu 138) thì tên, số điện thoại và chữ của khách trong dòng bị bỏ ngay, kể cả dòng giữ 5 năm; dòng còn nguyên ai làm, làm gì, lúc nào, số tiền, vân tay, chuỗi vẫn kiểm được. Lối ngoại lệ là một tham số lý do có giá trị đóng (`khach_xin_xoa`); người gọi là việc hệ thống mang ngữ cảnh của người có la_chu, sau khi khách gõ đúng mã; với lý do này Sổ vết chỉ nhận dòng mà ô `nguoi` là đúng khách đó, và một dòng không phải của khách đó là cả lời gọi bị từ chối (bản sửa 6, theo code phiên 1.9f và điểm M5 của lượt kiểm an toàn thứ hai: lối theo danh sách mã việc đã bỏ, vì Sổ vết không biết việc nào là của khách nào và người kiểm đã dùng nó bỏ chữ của dòng đổi quyền, dòng thẻ tiền bằng một mã khách bịa; lối theo mã việc để lát 12.18 đề nghị khi có hồ sơ khách, và cho tới đó chữ nhắc tới khách trong dòng do Zero hay người khác ghi chưa bỏ được bằng lối này; câu 256: anh xác nhận cách tạm này, và phần còn lại của câu 245 bắt buộc xong ở Phần 12, trước khi có khách thật), để lối ngoại lệ không thành đường cho ngữ cảnh cấp chu bỏ chữ của bất kỳ dòng 5 năm nào; dòng vết loại xoa của lần đó ghi rõ lý do, mã khách và số dòng đã bỏ chữ. Phiên 1.8c dựng sẵn và có bài; chỗ gọi là lát 12.18. Phiên nối 1.8c sửa `xoa_chu` theo cả ba điều
- Hạn giữ: vết 12 tháng rồi nén, chỉ còn dòng ai làm gì lúc nào; vết của tiền và quyền giữ 5 năm (146). Số này anh đổi được ở Cài đặt.
- Rút gọn (bản sửa 5; hàm `rut_gon` của Sổ vết thật, hẹn giờ chạy là Phần 13): rút gọn một dòng là bỏ chữ của nó: `noi_dung_da_che` thành rỗng, `da_xoa` đúng, cột `luc_rut_gon` ghi giờ. Không dòng nào bị bỏ khỏi sổ và chuỗi vân tay vẫn kiểm được. Câu 241: sau khi rút gọn, dòng không còn chữ nào, và giữ ai, làm gì, lúc nào cùng các ô máy đọc không chứa chữ của người (cửa, loại, giờ, việc, bước, các số bản, mã ngữ cảnh, quyết định của Cửa quyền, dấu ý định, mã thẻ, mã phiếu kiểm, tiền); cách tính vân tay của dòng không đổi. Code lát 1.8 đã làm đúng như vậy. Ô `ban_model` là chữ, nên Sổ vết che nó trước khi ghi. Mười hai tháng tính 366 ngày, năm năm tính 1.827 ngày, để không bao giờ rút sớm hơn lịch. Mỗi lần rút có trần số dòng, có chạy thử, gọi lại không làm gì thêm. Theo người kiểm an toàn (điểm L6, đã chạy thật: gọi `rut_gon` với hạn một mili giây là bỏ chữ của mọi dòng ngay, kể cả dòng tiền và quyền, không cần người, không để lại dòng vết nào, sổ vẫn báo lành), phiên nối 1.8c sửa: `rut_gon` đòi `NguCanhNguoi` cấp chu (việc hệ thống mang ngữ cảnh của người có la_chu); mỗi lần rút được ít nhất một dòng thì ghi một dòng vết loại xoa mang đúng người gọi, nói đã rút bao nhiêu dòng; hai hạn có sàn, không nhận số thấp hơn 366 ngày và 1.827 ngày. Sàn theo câu 243: anh đổi hạn ở Cài đặt được, nhưng không đặt thấp hơn 12 tháng và 5 năm. `luc` chỉ lấy từ đồng hồ của Sổ việc; hàm không tự chặn được giờ bịa
- Dòng giữ 5 năm (bản sửa 5; câu 242, làm rõ câu 146): dòng có `tien`; dòng có `the`; dòng loại the, doi_quyen, dung_khan, cho_muon_goi, tu_choi_vao, dang_nhap, doi_cai_dat; dòng mà `quyet_dinh.ket_qua` khác lam (Cửa quyền ra thẻ hay từ chối); ô quyết định không đọc được thì coi là giữ lâu. Code lát 1.8 chưa tính dang_nhap, doi_cai_dat; phiên nối 1.8c thêm. Trong 5 năm các dòng này không bị rút gọn và không bị xoá chữ (câu 243; ngoại lệ khách xin xoá theo câu 245); hết 5 năm cũng chỉ bị bỏ chữ. Bản sửa 6, câu 255 (thêm vào câu 242): dòng loại xoa (ai xoá chữ, ai rút gọn, lúc nào, bao nhiêu dòng; cả dòng của lần dọn thùng rác, vì cùng loại) cũng giữ 5 năm. Code hôm nay chưa tính loại xoa: phiên nối 1.8g thêm (phiếu 1.8 bước 10). Hệ quả đổi theo: dòng xoa của một lần rút gọn không còn bị rút sau 12 tháng rồi lại sinh ra một dòng xoa mới; nó chỉ bị bỏ chữ sau 5 năm
- Hàm: `ghi(...)`, `vi_sao(viec)`, `bao(muc, nguoi, noi_dung)`, `kiem_chuoi() -> dòng hỏng đầu tiên`
- Mốc cuối (bản sửa 5; mã 33.57): mỗi tệp kho có một dòng `vet_moc` (mục 2), đổi trong cùng giao dịch với dòng vết mới: số dòng, thứ tự và vân tay của dòng cuối, số dòng đã bỏ chữ, chữ ký. `kiem_chuoi` đọc cả sổ rồi so mốc: sửa một ô, rút một dòng ở giữa, bỏ dòng đầu, chèn dòng tay, cắt đuôi, thay sổ rỗng, mất mốc đều bị bắt. Sổ đang hỏng thì `ghi` từ chối, nên lệnh ra ngoài không chạy. Ba chỗ chưa kín, nói thẳng: (1) mốc chưa ký, vì chưa có khoá của lõi (M1; mục 1, câu 235). Vân tay của chuỗi không dùng khoá, nên người sửa được tệp sổ thì sửa được dòng, tính lại cả chuỗi và mốc: hôm nay chuỗi chỉ bắt được sửa vụng và hỏng hóc, chưa chống được người có quyền ghi tệp. (2) Khi có khoá của lõi: chữ ký của mốc phủ cả bốn số trên, và lối khởi động của máy chủ (lát 1.10) không mở Sổ vết nào không ký. (3) Đặt chữ rỗng kèm dấu đã xoá cho một dòng không làm đổi vân tay của dòng, nên trước khi có chữ ký thì xoá chữ lén không lộ; sau khi có, số dòng đã bỏ chữ trong mốc lệch số đếm thật là sổ hỏng. Lớp ký từng dòng của Javis cũ (mã 33.58) không mang sang. Người kiểm an toàn đã chạy thật (điểm L6) và thấy thêm hai chỗ lời chú của code và bàn giao 1.8 nói sai: (4) xoá hết dòng vết và xoá luôn dòng mốc thì code lát 1.8 báo sổ lành và nhận dòng mới, trái câu "thay sổ rỗng thì bị bắt" ở trên. Luật: dòng mốc có từ lúc tạo kho (bước đổi khuôn 0003 ghi dòng mốc của sổ chưa có dòng nào), mất dòng mốc là sổ hỏng; phiên nối 1.8d sửa. Dòng mốc số 0 do bước 0003 ghi thì không ký; từ lần ghi đầu có hàm ký, mốc luôn ký; sổ mà dòng mốc đã mang chữ ký thì `SoVetThat` từ chối mở khi không đưa hàm ký (phiên nối 1.8d), để code gọi thẳng không ghi đè được mốc không ký lên sổ đã ký. Xoá hết dòng rồi đặt dòng mốc về số 0 thì vẫn lọt cho tới khi có mốc neo ngoài: cùng loại với (5). (5) Có chữ ký rồi vẫn còn đường phát lại: cắt đuôi sổ rồi đặt lại một dòng mốc cũ đã ký thì khớp. Chặn được chỉ bằng một mốc neo ở ngoài tệp sổ (kho hệ thống giữ mốc của từng sổ bộ não, và một tệp neo ngoài gốc dữ liệu giữ mốc của kho hệ thống); chưa có luật; phiên nối 1.6e đề nghị trong bàn giao, điều phối duyệt, và mốc neo phải có trước lát 2.10, là lát đầu tiên cho model chạy công cụ ghi tệp. Cho tới đó, kết luận thật là: sổ vết bắt được sửa một ô, xoá giữa, chèn tay, bỏ dòng đầu, cắt đuôi vụng; chưa bắt được cắt đuôi khéo, phát lại mốc cũ, xoá trắng rồi đặt mốc về số 0, bỏ chữ lén. Sổ vết của kho hệ thống mà Sổ người mở hôm nay không có hàm ký. Bản sửa 6 gom các ca còn hở của mốc cho phiên 1.8f, ca nào cũng đã có người kiểm chạy thật: (a) cắt đuôi rồi đặt lại một mốc cũ đã ký; (b) xoá trắng rồi đặt mốc về số 0; (c) hạ số khuôn của kho về 2 rồi xoá trắng, bước 0003 tự ghi lại mốc số 0; (d) sổ đã ký bị xoá chữ ký của mốc rồi mở không đưa hàm ký. Ca (d) đóng một nửa ở lát 1.10 (máy chủ thật không dựng Sổ vết nào thiếu hàm ký: có hàm ký thì mốc đã có dòng mà không ký là sổ hỏng); phần còn lại và ba ca kia chờ mốc neo. Thiết kế mốc neo ở phiếu 1.8 bước 9: neo là tệp trong thư mục chìa của gốc, mỗi sổ một tệp (điều phối đã nhận), không mang đường của gốc. Câu 254 (đổi một phần câu 248): sổ vết cũ hơn mốc neo, hoặc mất tệp neo, thì Zero dừng, không chạy tiếp với sổ đó cho tới khi Chủ ngồi tại máy bấm nhận lại; lần nhận lại có một dòng vết. Dời dữ liệu sang chỗ khác thì vẫn không cần xác nhận. Câu 257: nhận lại là một lệnh cứu chạy trên chính máy, đòi chìa tại máy VÀ mật khẩu của Chủ, so với băm đã lưu; không đòi mã hai lớp; người dùng được tài khoản Windows của Chủ mà không biết mật khẩu thì không nhận lại được. Lệnh cứu không đi qua đăng nhập, vì sổ của kho hệ thống lệch thì không ghi được vết; nó là một hàm hẹp của lối đăng nhập, tự đọc băm trong sổ và chỉ làm khi phép so đúng, nên không có lối nào nhận lại sổ mà không qua phép so mật khẩu. Vì băm mật khẩu chỉ có từ lát 1.11, phiên 1.8f chạy sau phiên 1.9i và sau lát 1.11; phép kiểm neo và lệnh cứu vào code trong cùng một lần ghi, để Zero không bao giờ kẹt mà không có lối cứu. Kho đã có dòng vết chưa ký thì không có lối ký lại (điều phối chốt 20/12); kho thử như vậy thì tạo lại. `SoVetThat` chỉ dựng trên đúng đối tượng `Kho` do `mo.py` trả
- Ghi trước, chạy sau (bản sửa 5; mã 33.57): lệnh ra ngoài đi qua `ghi_roi_chay` của `loi\vet\so.py`: ghi được dòng vết rồi mới chạy, ghi không được thì không chạy
- Che theo đích (bản sửa 5; câu 236): một hàm che dùng chung ở `loi\vet\che.py`, nhận đích là luu hoặc gui_model. Đích luu (vết, nhật ký, tin báo, thẻ) che khoá, mật khẩu, số thẻ, số tài khoản ngân hàng, số căn cước, số điện thoại. Đích gui_model che như trên, chỉ trừ số điện thoại. Không đích nào bỏ che khoá, số thẻ, số tài khoản, số căn cước; đích lạ thì che hết cả đoạn; hàm che lỗi thì che hết cả đoạn. Số tài khoản không có phép kiểm như số thẻ, nên chỉ bắt được khi đứng sau chữ báo trước (như "stk", "số tài khoản", "chuyển khoản"): số dán trơ trọi còn lọt, và mật khẩu dán trơ trọi không kèm chữ báo trước cũng không mẫu nào bắt được. Số điện thoại ở đích luu che trắng: câu 236 nói "vẫn che hết" mà không nói che tới đâu, che trắng là cách chặt của chữ đó (điều phối quyết ngày 19/12); hệ quả là màn Vì sao không còn đuôi số để nhận ra khách. Code lát 1.8 đang để lại ba số đầu và hai số cuối như Javis cũ, phiên nối 1.8e sửa. Sổ vết che chữ trước khi ghi, và che lại trước khi trả ra: dòng cũ mà mẫu che hôm nay còn bắt được gì thì `vi_sao` trả dòng đó ở khuôn đã bỏ chữ, sổ không đổi. Dây nối thật (che mọi khối chữ trước khi gửi model, che câu trả lời) là việc của lát 4.2 và các bộ nối; bài T1.7 của lát 1.8 mới chứng minh hàm che, vết, tin báo, nhật ký, lỗi, tệp. Người kiểm an toàn đã chạy hàm che (điểm L7) và thấy còn lọt; phiên nối 1.8e sửa các mẫu sau, đều là cùng loại chữ câu 236 và mã 30.22 đã kê, không thêm loại mới: ô mang tên khoá (password, pwd, mat_khau, api_key...) che tới hết dòng, hôm nay chỉ che một chữ đầu nên mật khẩu nhiều chữ còn lọt; khối khoá riêng dạng PEM; token Google bắt đầu bằng ya29; số thẻ viết có dấu chấm hay nhiều dấu trắng; số điện thoại viết có dấu cách, dấu chấm, hay bắt đầu bằng +84, và số bàn; số chứng minh 9 số, chỉ bắt khi đứng sau chữ báo trước (cmnd, chứng minh), vì một dãy 9 số trơ trọi có thể là số tiền. Sổ vết che cả ô `ban_model` trước khi ghi (phiên nối 1.8d), vì đó là ô chữ tự do duy nhất ngoài `noi_dung_da_che`. Vẫn không bắt được: mật khẩu, mã OTP, mã PIN dán trơ trọi. Bản sửa 6, theo code phiên 1.8e và lượt kiểm an toàn thứ hai (mục NÊN SỬA 7): "che tới hết dòng" có hai ngoại lệ, điều phối đã nhận: ô nằm trong một địa chỉ thì che hết giá trị của ô đó, và giá trị nằm trong nháy thì che hết phần trong nháy. Còn sót, là hở đã nhận: `secret <chữ>` và `token la <chữ>` không có dấu hai chấm hay dấu bằng; điện thoại viết có gạch; tên ô có hậu tố như `secret_key=`; mật khẩu nằm ở dòng sau chữ báo trước; chữ "mật khẩu" gõ kiểu dấu tổ hợp; khối khoá PGP và vài dạng khoá của hãng khác; số thẻ, số căn cước chen ký tự lạ. Một phiên che nữa (1.8h) đóng các ca này trước lát đầu tiên ghi chữ do người gõ vào vết hay nhật ký, muộn nhất trước lát 4.2
- Ai xem được vết (bản sửa 5; C10.4 "theo cấp"; thiết kế mục 7, dòng "Kho riêng từng bộ não": theo cấp trong bộ não đó): câu 239: như xem chat. Người giao và người nhận việc đó, Quản lý của bộ não, và người có la_chu đọc được; Thành viên khác, người Chỉ hỏi, khách, người bộ não khác không đọc được vết việc của người khác; mỗi lần xem có ghi vết. Code lát 1.8 đang cho mọi người của bộ não trừ khách, và trên kho hệ thống không xét gì; phiên nối 1.8c sửa. Cách tạm ở phiên 1.8c: `vi_sao` chỉ trả vết cho người có la_chu. Sổ vết không biết một việc là của ai khi chưa có Sổ việc, nên cho cả Quản lý đọc thì Quản lý đọc được vết việc của anh, trái câu 247. Lát 3.1 dựng Sổ việc thì mở cho người giao, người nhận và Quản lý (trừ việc của anh); lát 5.10 làm màn hình. Vết mang tóm tắt nội dung việc, nên đọc vết của việc người khác là một đường xem: mỗi lần `vi_sao` trả vết thì ghi một dòng vết loại xem trước (thiết kế M1: không có đường xem nào giấu ngoài vết). Hợp đồng `vi_sao(nguoi, viec)` không có giờ và Sổ vết không đọc giờ máy, nên `SoVetThat` nhận một hàm `gio` lúc dựng (được trống; trống thì `vi_sao` từ chối). Dòng vết loại xem của `vi_sao` để trống ô `viec`, mã việc nằm trong câu tả, để chính `vi_sao` không trả lại dòng xem. Hai thuộc tính đọc cả sổ không xét người (`dong`, `tin_bao`) của Sổ vết thật bị bỏ ở phiên nối 1.8d; bài nào cần, kể cả ba tệp bài của lát 1.9 đang đọc hai thuộc tính này, thì đọc bảng qua kết nối của kho trong bài (người kiểm an toàn, mục NÊN SỬA 8)
- Dòng vết của quyết định về vai, thẻ duyệt, trả lời tay (bản sửa 5; mã 30.18 "không lưu chữ"): hợp đồng đòi dòng mới có chữ, nên bên ghi viết một câu tả ngắn do code dựng từ dữ liệu có cấu trúc (ai, đổi gì, cho ai), không chép chữ gốc của người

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
    # bản sửa 5: ai gọi được thì xem "Ai xem được vết" ở trên; dòng của việc đó bị sửa lén thì báo lỗi SoVetHong,
    # không trả ra như lời thật; chữ được che lại trước khi trả ra
bao(muc: chon(MUC_TIN), nguoi: ma[nguoi], noi_dung: chu, luc: gio, goc_loi: van_tay | None = None) -> tin_bao
kiem_chuoi() -> vet | None           # dòng hỏng đầu tiên, hoặc trống khi chuỗi lành
    # bản sửa 5: sổ hỏng mà không có dòng nào để chỉ (cắt đuôi, sổ bị thay bằng sổ rỗng, mất hay lệch mốc cuối) thì báo
    # lỗi SoVetHong, không trả trống, vì trống nghĩa là lành
```

Luật giữa các trường của M8: `kenh` là telegram hay zalo_bot chỉ khi `muc` thuộc can_quyet, hong, lich_hen, khach_can_nguoi, nguoi_la; mức an_toan luôn là chuong_web; mức thuong là chuong_web hoặc day_ve_may; dòng `goi_cong_cu` thiếu `y_dinh` hoặc `quyet_dinh` bị từ chối; `y_dinh` ở vết phải bằng đúng `YDinh` Cửa quyền đã nhận. Bản sửa 4 (code đã ép): `van_tay` của dòng khớp vân tay tính lại; `van_tay_noi_dung` khớp vân tay của `noi_dung_da_che` khi `da_xoa` sai; `da_xoa` đúng thì `noi_dung_da_che` phải rỗng. Bản sửa 5 (Sổ vết thật ở `loi\vet\so.py`, code đã có trừ chỗ ghi phiên nối): `ghi` từ chối khi sổ đang hỏng (lỗi `SoVetHong`) và khi kho bận quá giờ chờ hay mất bảng (lỗi `KhongGhiDuocVet`), cả hai là lỗi của kho, không phải `TuChoi`; `da_xoa` đúng có hai nguồn, xoá theo yêu cầu và rút gọn, phân biệt bằng cột `luc_rut_gon` ngoài hợp đồng; `bao` của lát 1.8 chỉ ghi tin ở chuông web, chữ đã che, nhiều lỗi cùng gốc của một người là một tin và trả lại tin cũ kể cả khi tin đó đã đọc; kênh ngoài, tắt tiếng và dòng vết loại bao_tin cho mỗi tin là việc của lát 7.11.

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
