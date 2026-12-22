# Zero: thiết kế bản gọn (22/12/2026, câu 310, 311)

Zero là trợ lý riêng của Chủ và vài người thân, chạy trên máy Windows của Chủ, một cổng `127.0.0.1:7801`.
Ba thứ xếp trước mọi thứ khác: **làm đúng việc**, **sửa một lần thì nhớ**, **dán ứng dụng vào là dùng được**.

Bảo vệ đúng năm thứ, không thêm: mất dữ liệu; lẫn dữ liệu giữa các bộ não; token lộ ra nhật ký; tiền chi ra và xoá hẳn
chạy mà chưa ai bấm; trang web lạ gọi vào localhost (kiểm Host, Origin). Không chống code lạ trong cùng tiến trình,
không chống tài khoản Windows khác.

## Luật cho code
- Ba lớp: đường web, hàm nghiệp vụ, SQLite. Hàm nhận `bo_nao` và `nguoi` là chữ thường, không có đối tượng niêm dấu.
- Mở kết nối SQLite cho mỗi lần dùng (WAL, busy_timeout), luồng nào cũng gọi được, việc nền cũng gọi được.
- Lỗi trả đúng lý do bằng tiếng Việt, và ghi vào nhật ký. Nhật ký hỏng thì báo, không chặn việc.
- Bài kiểm nói hành vi người dùng thấy. Không quét mã nguồn, không nhãn, không bảng phủ.

## Dữ liệu
```
<goc>/khoa.bin                 chìa mã hoá token, nằm cùng dữ liệu để sao lưu là đủ
<goc>/he_thong.db              nguoi, phien, bo_nao, vai, loi_moi
<goc>/bo_nao/<ma>/so.db        hoi_thoai, tin, bai_hoc, lan_thu, ket_noi, cong_cu, the, nhat_ky
<goc>/bo_nao/<ma>/tep/         thư mục làm việc của Zero
<goc>/sao_luu/<ngày>/          bản sao mỗi ngày của mọi .db và khoa.bin, giữ 14 ngày
```
- `tin`: vai (nguoi|zero), chu, cac_buoc (JSON: công cụ đã gọi, tham số, kết quả rút gọn, lỗi), ms, trang_thai (dang|xong|loi|dung).
- `bai_hoc`: khi_nao, dung_la, sai_gi, cau_hoi (câu đã hỏi lúc sai), tin_sai, nguoi (trống là cả bộ não), bat, luc.
- `lan_thu`: bai_hoc, luc, tra_loi, dat (0|1), vi_sao.
- `ket_noi`: ten, kieu (http|lenh), dia_chi, dong_lenh (JSON), bi_mat (mã hoá: header hoặc biến môi trường), bat, loi.
- `cong_cu`: ket_noi, ten, mo_ta, hoi_truoc (0|1), nguoi_dat (0|1). Lược đồ tham số để nguyên bên MCP, Zero không chép, không phân loại.
- `the`: hoi_thoai, cong_cu, tham_so, trang_thai (cho|dong_y|khong|het_han).

## Một lượt chat
1. Ghi tin của người, ghi tin zero trạng thái `dang`.
2. Dựng lời dẫn: Zero là ai, đang nói với ai, ngày giờ, cách làm việc, mọi bài học đang bật.
3. Chạy `claude -p --output-format stream-json --include-partial-messages --mcp-config ... --strict-mcp-config
   --setting-sources "" --permission-prompt-tool mcp__zero__hoi_quyen [--resume <phiên>]`, thư mục chạy là `tep/`.
   Đã thử thật với bản 2.1.353: chữ chạy dần, MCP, nhớ hội thoại, từ chối quyền đều chạy.
4. Lượt chạy ở nền: đóng trình duyệt vẫn chạy tiếp, mở lại thấy tiếp. Có nút Dừng.
5. Công cụ `hoi_truoc` không nằm trong `--allowedTools`, nên Claude gọi `hoi_quyen`: Zero hiện thẻ, đợi người bấm.
6. Lượt của người không phải Chủ không có lệnh máy (câu 291) và không đọc ra ngoài thư mục của bộ não.

## Kết nối ứng dụng
Dán một trong ba: địa chỉ MCP, câu lệnh, hoặc đoạn JSON `mcpServers`. Zero nối thử ngay, đọc danh sách công cụ, dùng được ở câu sau.
`hoi_truoc` bật sẵn khi MCP ghi `destructiveHint`, hoặc tên, mô tả nói tới xoá, chi tiền, chuyển tiền, hoàn tiền; người đổi được từng cái.
Lỗi nối hiện nguyên văn kèm cách sửa.

## Tự giỏi lên
- Bấm **Sửa** dưới câu trả lời, viết thế nào mới đúng: Zero lưu thành bài học kèm câu đã hỏi, rồi trả lời lại ngay.
- Nói trong chat "lần sau nhớ..." cũng vậy: Zero gọi công cụ `nho_bai_hoc`, trang hiện một dòng kèm nút Hoàn tác.
- Trang Bài học: xem, sửa, tắt, xoá. Nút **Thử lại** hỏi lại đúng câu cũ bằng model thật ở một lượt sạch, model khác chấm đạt hay chưa.
- `Zero do` (tức `uv run python -m zero do`) chạy bộ đề chất lượng bằng model thật và so với lần trước.

## Trình tự người dùng
Bấm đúp `Zero.cmd`, trình duyệt mở, đặt tên và mật khẩu, vào thẳng ô chat. Không cửa sổ lệnh thứ hai, không đăng nhập lại.

## Để sau
Telegram, việc theo lịch, đường từ ngoài, hai lớp (đem lại khi có đường từ ngoài), thùng rác tệp, model khác ngoài Claude Code.
Code cũ nằm ở nhãn git `truoc-khi-cat-22-12`.

## Đường web (giao kèo giữa `zero/` và `web/`)
JSON UTF-8. Lỗi: mã 4xx/5xx, thân `{"loi": "câu tiếng Việt nói rõ lý do", "cach_sua": "..."|null}`. 401 là chưa đăng nhập.
Bánh `zero_phien`, HttpOnly, SameSite=Lax, 90 ngày. Bộ não đang dùng gửi ở tiêu đề `X-Bo-Nao` (trống thì bộ não đầu tiên của người đó).

| Đường | Vào | Ra |
|---|---|---|
| GET `/api/toi` | | `{lan_dau: true}` khi chưa có ai; 401; hoặc `{nguoi:{ma,ten,la_chu}, bo_nao:[{ma,ten}], claude:{san_sang, loi}}` |
| POST `/api/lan-dau` | `{ten, mat_khau, ten_bo_nao}` | như `/api/toi`, đã đăng nhập luôn |
| POST `/api/dang-nhap`, `/api/dang-xuat` | `{ten, mat_khau}` | như `/api/toi` |
| GET `/api/hoi-thoai?tim=` | | `[{ma, ten, luc, dang_chay}]`, mới nhất trước |
| POST `/api/hoi-thoai` | | `{ma}` |
| PATCH, DELETE `/api/hoi-thoai/{ma}` | `{ten}` | `{}` (xoá là ẩn, `POST /api/hoi-thoai/{ma}/lay-lai` lấy lại) |
| GET `/api/hoi-thoai/{ma}` | | `{ma, ten, tin:[Tin], the:[The]}` |
| POST `/api/hoi-thoai/{ma}/tin` | `{chu, tep:[duong_dan]}` | `{tin_nguoi: Tin, tin_zero: Tin}`, lượt chạy ở nền |
| GET `/api/tin/{ma}/dong?tu=N` | | NDJSON, phát lại từ sự kiện N rồi chạy tiếp tới khi xong |
| POST `/api/tin/{ma}/dung` | | `{}` |
| POST `/api/tin/{ma}/sua` | `{dung_la, khi_nao?}` | `{bai_hoc: BaiHoc, tin_zero: Tin}` (Zero trả lời lại) |
| POST `/api/the/{ma}` | `{dong_y: bool}` | `{}` |
| POST `/api/tep` | multipart `tep` | `{duong_dan, ten, co}` |
| GET `/api/tep?duong_dan=` | | tệp trong `tep/` của bộ não |
| GET, POST `/api/ket-noi` | `{dan_vao, ten?, bi_mat?:{TÊN: giá trị}}` | `KetNoi` đã nối thử; dán JSON nhiều máy chủ thì trả danh sách |
| PATCH, DELETE `/api/ket-noi/{ma}` | `{bat?, bi_mat?}` | `KetNoi` |
| POST `/api/ket-noi/{ma}/thu` | | `KetNoi` |
| PATCH `/api/ket-noi/{ma}/cong-cu/{ten}` | `{hoi_truoc}` | `{}` |
| GET `/api/bai-hoc`; PATCH, DELETE `/api/bai-hoc/{ma}` | `{khi_nao?, dung_la?, bat?}` | `[BaiHoc]` / `BaiHoc` |
| POST `/api/bai-hoc/{ma}/thu` | | `{dat, tra_loi, vi_sao}` (chạy model thật, có thể mất một phút) |
| GET, POST `/api/nguoi`; DELETE `/api/nguoi/{ma}` | `{ten, mat_khau, ten_bo_nao}` | chỉ Chủ; mỗi người một bộ não riêng |
| POST `/api/mat-khau` | `{cu, moi}` | `{}` |

- `Tin`: `{ma, vai:"nguoi"|"zero", chu, buoc:[Buoc], trang_thai:"dang"|"xong"|"loi"|"dung", loi, ms, luc, tep:[]}`
- `Buoc`: `{ma, ten, nhan, tham_so, ket_qua, trang_thai:"dang"|"xong"|"loi"}`; `nhan` là câu người đọc được ("Đọc bang-gia.xlsx").
- `The`: `{ma, tin, nhan, cong_cu, tham_so, trang_thai:"cho"|"dong_y"|"khong"|"het_han"}`
- `KetNoi`: `{ma, ten, kieu, dia_chi, bat, trang_thai:"tot"|"loi"|"can_khoa", loi, cach_sua, can_khoa:[tên], cong_cu:[{ten, mo_ta, hoi_truoc}]}`
- `BaiHoc`: `{ma, khi_nao, dung_la, sai_gi, cau_hoi, bat, luc, lan_thu:{dat, luc, vi_sao}|null}`
- Sự kiện NDJSON, mỗi dòng có `n` tăng dần: `{kieu:"chu", them}`, `{kieu:"buoc", buoc}`, `{kieu:"the", the}`, `{kieu:"nho", bai_hoc}`,
  `{kieu:"ten", ten}` (tên hội thoại), `{kieu:"xong", tin}` là dòng cuối, kể cả khi lỗi hay dừng.

Làm rõ, không đổi bảng trên:
- `luc` là ISO 8601 có múi giờ. `ms` là mili giây.
- `n` bắt đầu từ 1. `tu=N` phát các sự kiện có `n >= N`, trống là phát từ đầu. Phát từ đầu dựng lại trọn câu trả lời:
  tin đang chạy trong GET hội thoại có `chu` rỗng và `buoc` rỗng, chữ và bước đến từ luồng. `xong.tin.chu` là bản cuối, thắng chữ đã gom.
- Sự kiện `buoc` và `the` phát lại cùng `ma` khi đổi trạng thái: thay cái cũ.
- Gửi tin khi hội thoại đang có lượt chạy thì tin mới xếp hàng, chạy ngay sau.
- `can_khoa` là tên ô phải điền, gửi lại nguyên tên đó trong `bi_mat`. Ứng dụng chỉ thiếu mã đăng nhập có `can_khoa: ["Authorization"]`, dán mã trần cũng được.
- GET `/api/tep` nhận thêm `bo_nao=` trên địa chỉ, cho thẻ ảnh và liên kết không gửi được tiêu đề. `duong_dan` tính từ `tep/`.
- `BaiHoc` có thêm `nguon`: `"nguoi"` là lời người dùng, áp ngay; `"ai"` là bản nháp model tự rút ra, `bat: false`, bật lên mới dùng.
- `/api/nguoi` trả `{ma, ten, la_chu, luc, bo_nao:[{ma, ten}]}`.

Trang tĩnh: `/` trả `web/index.html`, tệp khác dưới `/web/`. Một trang, bốn chỗ: Trò chuyện, Ứng dụng, Bài học, Cài đặt.

## Lấy gì từ Agent Harness 2.0 (câu 312)
Bản chữ: `tai-lieu/nguyen-ly-2-0-ban-word.md`. Tham khảo phần chất lượng; bỏ qua mảng B2 và các điều an toàn. Hai quy tắc của nó giữ cho Zero gọn:
chỉ thêm một cơ chế khi có lỗi thật đòi nó (Q6), và cơ chế không tự trả được phí thì bỏ (Q7).

| Điều 2.0 | Zero làm thế nào | Khi nào |
|---|---|---|
| Q1 sửa ở tầng thấp nhất; Q2 script trước, AI sau | Thứ code kiểm được thì không viết thành lời dặn | luôn |
| B1.c1 giao việc đủ phần, phần ổn định xếp trước | Lời dẫn: cách làm, bài học, rồi mới tới ngày giờ và câu hỏi | bản chat |
| B1.3 mơ hồ thì hỏi; không nói "không có" trước khi tra | Trong lời dẫn, có ca đo | bản chat |
| B1.6 kết quả dài có trần, phần còn lại ra tệp | Kết quả công cụ quá dài lưu thành tệp trong `tep/`, báo đường dẫn | bản chat |
| B4.3, B4.c2, B4.c4 mỗi lượt một vết, giữ đầu vào để chạy lại | `tin` giữ thêm: model, bản Claude Code, token, bài học đã nạp, loại lỗi (model, Zero, mạng) | bản chat |
| B5.4 chỉ học từ nguồn tin cậy | Lời người dùng sửa thì áp ngay. Điều AI tự rút ra chỉ là nháp, người bấm nhận mới dùng | bản chat |
| B3.1, B3.2, B3.5 kiểm trước khi giao, code trước, model khác sau | Bộ kiểm câu trả lời: nói "đã làm" thì phải có bước chạy được làm chứng; tệp nhắc tới phải có thật; số phải có trong dữ liệu đã đọc. Trượt thì Zero tự sửa một lần, vẫn trượt thì nói rõ cho người | đợt 2, ngay sau bản chat |
| B5.5, B5.c7 lỗi thành ca kiểm, đỏ trước, xanh sau | Mỗi lần sửa thành một ca; nút Thử lại; bộ ca chạy khi đổi lời dẫn hay model | đợt 2 |
| B5.6 lỗi lặp lần ba phải thành phép kiểm bằng code | Đếm lần tái phạm của từng bài học; lần ba thì báo và soạn đề xuất sửa | đợt 2 |
| B4.c8 đo tỷ lệ người phải sửa | Số lần sửa trên 100 câu trả lời, theo tuần, hiện ở trang Bài học | đợt 2 |
| B5.c3, B5.c4 việc lặp thành script, dọn lời dặn thừa | Việc làm lần ba thì đề nghị lưu thành cách làm sẵn; bài học lâu không dùng thì đề nghị bỏ | đợt 3 |
| N1.c3 việc lớn làm theo từng mục, tiến độ nằm trong sổ | Việc dài nhiều phiên | đợt 3 |

## Đợt 2: kiểm trước khi giao, và học có đo
**Dữ liệu.** `tin.kiem` (JSON): `{ket_qua: "dat"|"da_sua"|"con_nghi"|"bo_qua", dieu: [{loai, chi_tiet}], ms, model}`.
`tai_pham`: bai_hoc, tin, luc. `de_xuat`: bai_hoc, noi_dung, trang_thai (cho|nhan|bo).

**`zero/kiem.py`**: một bảng các phép kiểm, mỗi phép là một hàm thuần nhận (câu hỏi, câu trả lời, các bước, thư mục tệp) và trả điều nghi hoặc trống.
Bắt nhầm thì người dùng phải chờ thêm, nên mỗi phép viết hẹp.
1. `noi_xong`: nói đã gửi, đã lưu, đã xoá, đã đặt... mà trong lượt không có bước ghi nào chạy xong.
2. `hua_suong`: hứa sẽ làm rồi báo lại, trong khi lượt đã hết và không có gì chạy nền.
3. `tep_khong_co`: đưa liên kết hay tên tệp là kết quả của mình mà tệp không có.
4. `so_la`: con số không thấy trong câu hỏi, kết quả công cụ, tệp đã đọc, và không ra được từ phép tính đơn giản trên các số đó.
5. `giau_loi`: có bước hỏng mà câu trả lời không nhắc, và không có bước sau làm lại được.

**Luồng.** Lượt xong, code kiểm ngay. Sạch và không có hành động ghi thì xong luôn, không gọi thêm model. Có điều nghi, hoặc lượt đã ghi hay gửi
thứ gì, thì một model khác đọc câu hỏi, các bước thật và câu trả lời, rồi trả `{dat, vi_sao}`. Không đạt thì Zero viết lại đúng một lần, ở một lượt
KHÔNG có công cụ ghi, để không làm trùng hành động. Vẫn không đạt thì câu trả lời kèm một dòng nói rõ chỗ chưa chắc.
Nếu việc thật sự chưa làm, câu trả lời phải nói là chưa làm.

**Học có đo.** Bấm Sửa mà điều sửa trùng một bài đang bật thì tính là tái phạm bài đó. Lần thứ ba thì Zero soạn đề xuất: phép kiểm bằng code
hoặc cách làm khác, người bấm nhận hay bỏ. Bộ ca của các bài học chạy được một lần bằng một nút, và Zero nhắc chạy khi model hay bản Claude Code đổi.
Trang Bài học có số lần phải sửa trên 100 câu trả lời theo tuần.
