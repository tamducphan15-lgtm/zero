# Bàn giao lát 1.10 (gộp bốn phiên 1.10a tới 1.10d): khung máy chủ, hai cổng, chỗ cắm

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 285). Tệp này gộp cả lát và là bàn giao của phiên cuối 1.10d. Chi tiết của ba phiên trước ở `ban-giao-1-10a.md`, `ban-giao-1-10b.md`, `ban-giao-1-10c.md`.

**Trạng thái: xong phần tính năng của lát. Kết quả tầng `lat` ở mục 10.** Hai điều phải nói thẳng ngay đầu:

1. Dòng hoãn nằm ở MỘT LẦN GHI RIÊNG, lời ghi không bắt đầu bằng `1.10:` (`e7a1644`, "Hoan: bon dong hoan cua lat 1.10"). Lời giao muốn việc A, B, C vào cùng một lần ghi, nhưng bộ gác cấm: `dung\hoan.tsv` là tệp điều phối, đi chung tệp của lát thì tầng ghi đỏ ("phạm vi: dung/hoan.tsv là tệp của điều phối, không ghi chung với tệp của lát 1.10"), và một lần ghi mang lời `1.10:` mà đụng tệp đó thì tầng `lat` đỏ mãi. Em ghi tệp hoãn trước, một mình, rồi ghi code và nhãn (`d5d1665`). Cả hai lần ghi đều qua móc tầng ghi. Điều phối soát lại từng dòng hoãn, và nếu không muốn lần ghi `Hoan:` do phiên con làm thì nói để lần sau em dừng ở đó.
2. Hai dòng hoãn mà 1.10b đề nghị cho mã 35.60 và 33.67 KHÔNG thêm được: bộ gác báo "hoãn thừa, gỡ dòng" (mã NHỎ không bị bộ gác đòi, nên dòng không tha được gì). Hai việc đó chưa làm, nằm ở danh sách hở (mục 6), không có trong tệp hoãn.

## 1. Lát 1.10 cho gì

- **Lệnh cài đặt**: `uv run dung\chay.py cai-dat` (cờ `--goc`, `--chia` để cài vào chỗ khác; `--thu` cho kho thử). Tạo gốc dữ liệu và thư mục chìa với quyền hẹp, kho khoá, tệp chìa, khoá của lõi, cấu hình lần đầu, chìa tại máy. Chạy lại không đổi gì. Chưa tạo kho hệ thống: kho đó ra đời khi dựng Chủ.
- **Lệnh chạy**: `uv run dung\chay.py`. Đứng chờ ở hai cổng, cả hai chỉ nghe ở 127.0.0.1: cổng tại máy 7801, cổng ngoài 7802. Mỗi cổng một ứng dụng riêng, dấu cổng do ứng dụng đóng, không đọc từ tiêu đề hay địa chỉ. Dừng bằng Ctrl+C.
- **Lệnh mở**: `uv run dung\chay.py mo`. Đọc chìa tại máy, xin mã dùng một lần sống 60 giây, mở trình duyệt; trang đổi mã lấy dấu tại máy (bánh `zero_tai_may`). Vào 7801 không có dấu thì bị xử như cổng ngoài.
- **Bảng khai đường**: mỗi phần có `may_chu\duong\<phần>\duong.py` mang bảng `DUONG`, mỗi dòng kèm `ai_duoc_vao`. Thiếu hay sai thì máy chủ không khởi động. Đường của khung ở `may_chu\khung\duong.py`.
- **Chống trang lạ** (30.24): `Host` méo hay lạ là 400; yêu cầu ghi và mọi WebSocket có `Origin` khác gốc là 403.
- **Cửa vào của lõi** (`loi\may_chu\cua_vao.py`): chỗ duy nhất biến một dấu hiệu thành người đã niêm dấu hoặc câu "chưa mở". Mỗi yêu cầu, mỗi tin WebSocket là một lượt, nhận diện lại. Giới hạn nhịp trước lời gọi nhận diện. Sổ vết của bộ não mở cho từng lượt bằng ngữ cảnh của chính người đó.
- **Chỗ cắm** (phiên 1.10d, bước 4): trang đặt `the_cho_cam("<chỗ>")` và `THE_NAP` (`may_chu\khung\cho_cam.py`); phần sau thả `web\manh\<chỗ>\<tên>.js`, xuất mặc định một hàm `(o, tin)`. Tệp nạp `/manh/nap.js` hỏi `/manh/<chỗ>/ds` rồi nạp từng `/manh/<chỗ>/<tên>.js`. Mảnh sai cú pháp, ném lỗi hay không xuất hàm thì ô của nó hiện một dòng "Mảnh <tên> đang lỗi, phần còn lại của trang vẫn chạy."; các mảnh khác và trang vẫn chạy. Ba đường đó đi qua bảng khai, để `ai_cung_duoc` (mảnh là code giao diện, không phải dữ liệu). Em chọn khai từng đường, không sửa `kiem_du_khai`, không dùng `Mount`. Trang báo sống khai chỗ cắm `_khung`; kho có sẵn một mảnh `web\manh\_khung\cong.js`.
- **Khoá cho AI ngoài** (phiên 1.10d, bước 6, mã 30.14): khoá là một định danh ở cửa `khoa_ai` của Sổ người, nên nó gắn một NGƯỜI và Chủ thu hồi được. BỘ NÃO, HẠN, PHẠM VI nằm ngay trong chuỗi khoá (`zk1.<phạm vi>.<bộ não>.<giờ hết hạn>.<43 chữ ngẫu nhiên>`); Sổ người chỉ giữ bản băm của cả chuỗi, nên sửa một chữ là thành khoá lạ. Gửi ở tiêu đề `Authorization: Bearer <khoá>`. Khoá đi qua `CuaVao.luot_khoa_ai` (cùng cửa vào, cùng trần nhịp). Ba phạm vi: `toan_quyen`, `chat`, `dong_bo`; tên khác bị từ chối cả lúc tạo lẫn lúc dùng. Đường nào muốn nhận khoá thì khai `khoa_ai=(...)` ở dòng `Duong`; không khai thì không khoá nào vào được. Hôm nay chỉ `/vao/toi` nhận khoá. Khoá chỉ ở bộ não của nó (kể cả khoá của Chủ), không bao giờ là tại máy, không tạo hay thu hồi được khoá. Tạo: `POST /khoa-ai` với `{"pham_vi": ..., "han_ngay": ..., "nguoi": ...}`, chuỗi thô trả đúng một lần; thu hồi: `DELETE /khoa-ai/<mã cửa vào>`. Ai tạo, ai thu hồi được là luật có sẵn của Sổ người: chỉ Chủ; tạo cho chính Chủ phải ngồi tại máy.

## 2. Lệnh thử tay

Thư mục cha phải có sẵn, đường viết đúng hoa thường như trên đĩa.

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Cửa sổ này đứng chờ. Mở trình duyệt:
- `http://127.0.0.1:7801/`: "Zero đang sống" và dòng của mảnh "Anh đang vào qua cổng tại máy."
- `http://127.0.0.1:7802/`: "Zero đang sống" và "Anh chị đang vào qua cổng ngoài."
- `http://127.0.0.1:7802/manh/_khung/ds`: `{"cho":"_khung","manh":["cong"]}`
- Thử chỗ cắm: tạo tệp `D:\Zero\web\manh\_khung\thu.js` với một dòng `export default (o) => { o.textContent = 'Mảnh thử'; };`, tải lại trang, thấy thêm dòng "Mảnh thử" mà không sửa tệp nào khác. Đổi nội dung thành `export default (o) => { throw new Error('x'); };`, tải lại: ô đó hiện "Mảnh thu đang lỗi, phần còn lại của trang vẫn chạy.", dòng cổng vẫn còn. Xong thì xoá tệp `thu.js`.

Ở cửa sổ khác, cùng hai cờ: `uv run dung\chay.py mo --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia` mở trình duyệt, trang chủ cổng 7801 có thêm "Anh đang ở tại máy." và "Chưa có Chủ: Zero chưa có tài khoản nào."

Em đã chạy thật ba lệnh đầu trên một thư mục nháp ngoài kho, ở cổng 7801 và 7802, và mở hai trang bằng trình duyệt thật: cả hai hiện đúng hai dòng như trên, bảng lỗi của trình duyệt trống; `/manh/_khung/ds` và `/manh/_khung/cong.js` trả đúng; đường `..%2f..%2f` trả 404. Rồi em dừng đúng tiến trình mình mở, hai cổng không còn ai nghe. CHƯA thử tay: thả mảnh hỏng trong trình duyệt thật (ca đó chỉ chạy qua bài, bằng node); lệnh `mo` với trình duyệt thật; tạo và dùng khoá cho AI ngoài (chưa có Chủ và chưa có màn đăng nhập, lát 1.11, nên chưa có cách nào ngoài bài).

## 3. Dòng hoãn đã thêm (`dung\hoan.tsv`, lần ghi `e7a1644`)

Cả bốn: `cau_cho_phep` 262, lát 1.10. Em đã đọc từng câu trong `goc\phong-van.md`; cả bốn là tính năng của phần khác, lát 1.10 chỉ trích câu.

| Câu | Lý do | Bao giờ làm |
|---|---|---|
| 120 | Lát 1.10 chỉ dựng khung máy chủ; link tạm Cloudflare và việc gõ mã xác nhận chưa có bước nào làm, cổng ngoài mới chỉ nghe ở 127.0.0.1 | Phần 13 (đường hầm, link tạm) và lát thẻ xác nhận gõ mã |
| 193 | Lát 1.10 chưa có lệnh máy nào; việc trên máy khi anh vắng chưa có gì để thử ở khung | Phần lệnh máy, và Phần 14 khi nâng cấp an toàn |
| 198 | Lát 1.10 chưa có trình duyệt riêng của Zero | Phần trình duyệt theo lịch |
| 221 | Như câu 198 | Phần trình duyệt theo lịch |

Không thêm: câu 260, 261 (bộ gác không gán cho lát 1.10); mã 35.73 (đã có bài, hoãn thừa); mã 35.60, 33.67 (bộ gác báo hoãn thừa, xem đầu tệp).

## 4. Nhãn thật (phiên 1.10d đổi)

Mọi bài ở `kiem_thu\p01\khung\` nay mang `lat="1.10"`; không còn dòng `NHAN` tạm và mã `T1.36`. Mỗi bài một dòng `@bai` riêng. Em chỉ gắn câu cho bài thật sự kiểm điều đó, nên có chỗ khác bảng đề nghị của ba phiên trước:

- `test_cai_dat.py` (5): `T1.25`, mã 35.73. Câu 219 cho hai bài về quyền hẹp của thư mục; câu 251 cho bài chìa trong OneDrive, trong gốc, trong kho code; hai bài còn lại không gắn câu.
- `test_khoi_dong.py` (12 hàm): mã 35.73. Bốn bài "không khởi động" mang `T1.9` (chưa lấy được hàm ký, cấu hình bị khoá, đường hai gạch chéo, đường khác hoa thường); hai bài đường gốc mang câu 251. Các bài còn lại `T1.25`, không gắn câu.
- `test_khai_duong.py` (5): `T1.9`, mã 35.79, P8; KHÔNG gắn câu 251 như 1.10b đề nghị (bài khai đường không kiểm chỗ đặt dữ liệu). Bài "chưa có cửa vào thì trả câu chưa mở" mang câu 39.
- `test_hai_cong.py` (10): `T1.25`. Ba bài `Origin`, `Host`, WebSocket mang riêng mã 30.24, không gắn câu. Bảy bài kia mang riêng mã 35.73; câu 61, 83 cho các bài tại máy và mã một lần; câu 219 cho bài tra tiến trình và bài quyền tệp chìa. KHÔNG bài nào mang mã 35.60: hàm tra thật chưa có.
- `test_cua_vao.py` (16): đúng bảng của bàn giao 1.10c. Câu 93, 159 chỉ ở bài cửa Zalo Bot (điều phối đã nhận).
- `test_quet_cua_vao.py` (5): `T1.2`, mã 35.73, P6. Câu 4 và 11 cho bài 10a; câu 11 cho bài 10e (chỉ một tệp nối SQLite); câu 4 cho bài kiểm dấu; hai bài còn lại không gắn câu.
- Bài mới: `test_cho_cam.py` (2 bài `T1.26`, mã 35.79, P8, không gắn câu); `test_khoa_ai.py` (1 bài `T1.2`, riêng mã 30.14, câu 4 và 11, P6, C8.4; 7 ca `T1.9`, mã 30.14, cho bảng khai `khoa_ai` sai).

Mã LỚN có bài mang riêng: 30.14 (`test_khoa_ai.py`), 30.24 (ba bài `test_hai_cong.py`, hai bài `test_cua_vao.py`), 35.73 (nhiều bài).

## 5. Bài của phiên 1.10d

Viết bài trước, chạy thấy đỏ (`Khung` chưa có tham số `thu_muc_manh`), rồi viết code. Bài cũ đổi: chỉ đổi nhãn và bỏ lời chú "nhãn tạm", "Nhãn thật"; không đổi thân bài nào.

- `test_T1_26_phan_sau_tha_mot_manh_...`: trang báo sống ở cả hai cổng có chỗ cắm `_khung` và tệp nạp; thả một tệp thì danh sách có thêm đúng mảnh đó, máy chủ trả đúng từng byte, trang của phần trước không đổi một byte; tệp không phải `.js`, tên sai khuôn, đường `..` (viết thẳng lẫn mã hoá), chỗ cắm lạ đều 404 và không lộ tệp ngoài thư mục mảnh.
- `test_T1_26_manh_hong_thi_o_cua_no_hien_mot_dong_...`: chạy ĐÚNG tệp nạp máy chủ trả, bằng node, với một trang giả; năm mảnh (tốt, sai cú pháp, ném lỗi giữa chừng, không xuất hàm, tốt đứng sau): ba mảnh hỏng mỗi ô một dòng, hai mảnh tốt vẫn chạy; chỗ cắm trống để trống; chỗ cắm không lấy được danh sách hiện một dòng. Máy không có node thì bài này tự bỏ qua (máy này có node 24).
- `test_khoa_cho_ai_ngoai_...`: Chủ tại máy tạo khoá qua đường thật; chuỗi thô không nằm trong tệp nào của gốc dữ liệu; khoá vào đúng người, đúng bộ não, cửa `khoa_ai`, không là tại máy ở cả hai cổng; phạm vi không khớp đường, đường không khai, nhắc bộ não khác, sửa một chữ (bộ não, phạm vi, hạn, đuôi), khoá mang phạm vi lạ đã nằm trong sổ, khoá của Quản lý vào đường của Chủ, người bị khoá, khoá quá hạn, khoá đã thu hồi: đều 403; khoá không tạo, không thu hồi được khoá; tạo với phạm vi lạ hay hạn sai: 400.

## 6. Chỗ hở còn lại của cả lát (chưa làm, không có dòng hoãn)

1. **35.60, hàm tra tiến trình sở hữu kết nối trên Windows**: lối mở tại máy chỉ có chỗ cắm `xet_tien_trinh`, chưa cắm hàm nào. Tiến trình con của Zero đọc được chìa thì vẫn đổi được dấu tại máy. Làm trước khi lệnh máy và chương trình model chạy dưới lõi cho ai ngoài Chủ, chậm nhất Phần 14.
2. **33.67**: lõi chưa chặn nạp tệp `.pyc` trong thư mục mã.
3. **35.73, phần chống code cùng tiến trình** (nạp lại mô-đun để xoá chốt, với tới biến khoá của lối khởi động), ca hai tiến trình cài đặt cùng lúc.
4. **Câu 260, 261**: chưa có lệnh cứu làm chìa mới, bước cài đặt chưa in mã khôi phục.
5. **Của 1.10c**: nửa sau bài 10i (sau một lần bỏ chữ có kết nối khác đang đọc thì lần ghi kế dồn được tệp WAL); bài quét "tệp ngoài bốn thư mục tầng dưới không đụng tên gạch dưới" (ngoại lệ đang có: `khoi_dong.py` đọc `so._so_vet`); bài quét `mo_xem` (chưa có đường đọc nội dung nào); người có trong sổ bị từ chối không đếm vào trần; thân không phải JSON, lồng quá 6 tầng, tin WebSocket nhị phân không được gom mã bộ não.
6. **Khoá cho AI ngoài, phần chưa có** (thuộc trang Tài khoản và phần siết của 30.14, 30.15): tên khoá, danh sách khoá hiện 12 chữ đầu, "dùng lần cuối"; `DELETE /khoa-ai/<mã>` thu hồi BẤT KỲ cửa vào nào theo mã (Sổ người không có hàm công khai nào để đọc loại của một cửa vào), không riêng khoá AI; hạn chỉ được xét ở cửa vào (dòng trong sổ không mang hạn, khoá quá hạn vẫn nằm đó tới khi thu hồi); khoá sai khuôn, quá hạn, sai phạm vi bị từ chối trước khi hỏi Sổ người nên không để lại dòng vết và không đếm vào trần; khoá lạ đúng khuôn thì đếm như người lạ (10 lần mỗi giờ cho một chuỗi, 120 cho một địa chỉ ở cổng ngoài), chưa có "chặn 15 phút sau 10 lần trong 5 phút" đúng chữ 30.15; chưa có đường nào của phạm vi `chat`, `dong_bo` (chưa có chat).
7. **Chỗ cắm**: không có chính sách nội dung (CSP); mảnh chạy cùng quyền với trang; ai vào được cổng cũng đọc được code của mọi mảnh; thứ tự mảnh theo tên tệp; trang chưa có cách tắt một mảnh ngoài xoá tệp. Bài mảnh hỏng cần node.
8. Chưa thử tay Ctrl+C, lệnh `mo` với trình duyệt thật (từ 1.10b).

## 7. Chỗ tự chọn, chờ điều phối nhận hoặc đổi

Người dùng thấy:
- Chữ của mảnh đầu tiên: "Anh đang vào qua cổng tại máy." và "Anh chị đang vào qua cổng ngoài." Không muốn có mảnh này thì xoá `web\manh\_khung\cong.js`, không phải sửa gì khác.
- Dòng báo mảnh lỗi: "Mảnh <tên> đang lỗi, phần còn lại của trang vẫn chạy."; "Chỗ cắm <chỗ> chưa nạp được, phần còn lại của trang vẫn chạy."
- Khoá cho AI ngoài: hạn mặc định 90 ngày, dài nhất 365 ngày; ba tên phạm vi; đầu chuỗi `zk1.`; hai câu lỗi 400 ("Phạm vi của khoá phải là một trong: ...", "Hạn của khoá tính bằng ngày, từ 1 tới 365."); khoá của Chủ cũng chỉ ở một bộ não, không hỏi chéo.
- Từ ba phiên trước, vẫn chờ: chữ của trang sống, câu `CAU_CHUA_MO`, `CAU_CHON_BO_NAO`, ba con số của `Tran` (10, 600, 120), tên lệnh `mo`, dấu tại máy sống tới khi tắt máy chủ.

Kỹ thuật:
- Chỗ cắm khai từng đường, không `Mount`; ba đường `ai_cung_duoc`; mảnh lớn nhất 1 MiB; tên chỗ cắm và tên mảnh chỉ chữ thường, số, gạch nối, gạch dưới.
- `Duong` có thêm ô `khoa_ai`; khai cho đường `ai_cung_duoc` hay đường đòi `tai_may` là `ThieuKhai`.
- Yêu cầu mang cả khoá lẫn bánh phiên thì chỉ xét khoá.
- Nhãn `T1.9` cho bốn bài "lối khởi động dừng", để câu 251 nằm ở bài thật sự kiểm đường gốc.

**Gạch 9l, bảng cửa nào đi cổng nào (đề nghị, điều phối duyệt):**

| Cửa | Cổng | Ghi chú |
|---|---|---|
| `web`, Chủ ngồi máy | tại máy 7801, có dấu | lệnh máy, tạo tài khoản Chủ lần đầu, lệnh cứu, tạo bộ não, cấp quyền cho người khác, gắn cửa cho chính Chủ |
| `web`, từ ngoài qua tên miền | ngoài 7802 | đường hầm của Phần 13 trỏ vào đây; không bao giờ là tại máy |
| `khoa_ai`, `claude_code` | ngoài 7802; chạy ngay trên máy thì vào 7801 cũng được | không bao giờ là tại máy, dù vào cổng nào |
| `telegram`, `zalo_bot` | không qua cổng HTTP nào khi lõi tự kéo tin; nếu nhận webhook thì ngoài 7802 | dấu hiệu mang `cong="ngoai"` |
| cửa khách (`zalo_oa`, `messenger`, `telegram_khach`, `zalo_ca_nhan`, `web_khach`, `binh_luan`, `threads`) | công khai 7804 (tiến trình công khai, Phần 7) | hợp đồng `DauHieu` đã có tên `cong_khai` |
| công cụ, MCP | công cụ 7803 | hợp đồng đã có tên `cong_cu`; lát này chưa mở |
| `bo_chay` | không cổng | chỉ trên kho thử |

## 8. Điều lát 1.11 phải biết

- **Khuôn mã phiên**: 43 chữ `A-Z a-z 0-9 _ -` (`secrets.token_urlsafe(32)`). Sai khuôn thì cửa vào không hỏi Sổ người.
- **Bánh phiên**: tên `zero_phien` (hằng `TEN_PHIEN` của `may_chu\khung\ung_dung.py`), giá trị là mã phiên thô; đặt HttpOnly, SameSite=Strict sau `mo_phien`.
- **Lối đăng nhập**: lối khởi động trao đúng đối tượng `mo_so_nguoi` trả cho hàm `trao_dang_nhap` do bên gọi `khoi_dong.khoi_dong(...)` đưa; hôm nay `khoi_dong.chay` nhận rồi chỉ giữ trong biến của nó. Lát 1.11 nối tầng đăng nhập vào đó. `cham_phien` chưa ai gọi.
- **Hàm công khai cần thêm ở `loi\nguoi\so.py`** (phiên nối trước 1.11 được đụng tệp đó): một hàm kiểm Sổ vết của kho hệ thống (ví dụ `kiem_so_vet()`), để `khoi_dong.py` thôi đọc `so._so_vet`; một hàm đóng Sổ người, để `conftest.py` thôi đóng `so._kho`; và nếu muốn danh sách khoá AI hay thu hồi đúng loại, một hàm đọc các cửa vào của một người.
- **Viết một đường đòi người**: khai `ai_duoc_vao`; trong hàm `luot = luot_cua(request)`, `ng = luot.nguoi()`, chỉ dùng `ng.bo_nao`; không cất `ng` hay `luot`. WebSocket: `with await luot_cua_tin(ws, tin) as luot:` cho từng tin. Muốn AI ngoài gọi được đường đó thì thêm `khoa_ai=("chat",)` hay phạm vi hợp.
- **Đường tạo tài khoản Chủ lần đầu**: khai `ai_duoc_vao="tai_may"`, gọi `request.app.state.khung.loi.dung_chu(ten, ten_bo_nao, dau_hieu(request, ...), luc)`.
- **Thêm mảnh vào trang**: trang của lát 1.11 đặt `cho_cam.the_cho_cam("<tên>")` và `cho_cam.THE_NAP`; mảnh ở `web\manh\<tên>\`. Mục 7 của phiếu lát đó phải kê thư mục mảnh.
- Phiên mới mở giữa cơn dội của người lạ (trần tổng đã chạm) bị chặn tới giờ sau: nếu cần, thêm ở `CuaVao` một hàm ghi nhận định danh vừa mở phiên.
- Bài quét 10a chỉ cho `loi\may_chu\cua_vao.py` gọi ba hàm nhận dấu hiệu.
- Tầng ghi nay khoảng 47 giây trên trần 60 (189 bài). Em KHÔNG gắn nhãn `cham` cho bài nào: chưa tới ngưỡng 55. Lát 1.11 thêm bài vào thư mục khác nên tầng ghi của nó không cộng bài của `khung`.

## 9. Tệp phiên 1.10d đụng

Mới: `may_chu\khung\cho_cam.py`, `web\manh\_khung\cong.js`, `kiem_thu\p01\khung\test_cho_cam.py`, `kiem_thu\p01\khung\test_khoa_ai.py`, tệp này. Sửa: `may_chu\khung\khai.py` (ô `khoa_ai`), `may_chu\khung\ung_dung.py` (`Khung.thu_muc_manh`, `khoa_ai_cua`, nhánh khoá trong `CuaVaoWeb`), `may_chu\khung\duong.py` (năm đường mới, chỗ cắm trên trang sống), `loi\may_chu\cua_vao.py` (`khoa_ai_moi`, `CuaVao.luot_khoa_ai`, `KetQua.pham_vi`), sáu tệp bài (chỉ nhãn), `dung\hoan.tsv` (bốn dòng).

## 10. Kết quả chạy thật

Trước khi ghi git:
- `uv run --locked pytest kiem_thu\p01\khung -q`: "89 passed, 2 warnings in 23.92s".
- Cả bộ `uv run --locked pytest kiem_thu -q` (bỏ riêng bài bộ gác trên kho thật, vì lúc đó tệp chưa ghi): "1 failed, 1776 passed, 1 deselected, 2 warnings in 176.17s". Bài đỏ là `kiem_thu/p01/kho/test_kiem.py::test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay`, bài đo giờ đã ghi ở bàn giao 1.10a, 1.10b; lúc đó máy bận (cả bộ mất 176 giây thay vì khoảng 75). Bài đó xanh ở cả hai lần tầng ghi qua móc sau đó.
- Tầng ghi qua móc ở hai lần ghi `e7a1644`, `d5d1665`: 189 bài, đều qua.

Kết quả tầng `lat` và băng phát lại: điền ở mục 11 sau khi tệp này vào git.

## 11. Kết quả tầng `lat` và băng phát lại (chạy trên `15a4de6`, sau khi tệp này vào git)

- `uv run dung/kiem.py lat 1.10`: "1776 passed, 2 skipped, 2 warnings in 62.89s (0:01:02)", "Tầng lat: xanh trong 63.9 giây (trần 600).", "Bảng phủ tới lát 1.10: 99 mục đã tới, 1128 mục chưa tới, 4 mục hoãn, 0 chỗ đỏ.", "Lát 1.10: xanh (64.1 giây)."
- `uv run dung/kiem.py lat 1.9`: "1776 passed, 2 skipped, 2 warnings in 75.77s (0:01:15)", "Tầng lat: xanh trong 77.0 giây (trần 600).", "Bảng phủ tới lát 1.9: 86 mục đã tới, 1141 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.9: xanh (77.2 giây)."
- `uv run dung/kiem.py lat 1.6`: "1776 passed, 2 skipped, 2 warnings in 76.87s (0:01:16)", "Tầng lat: xanh trong 78.2 giây (trần 600).", "Bảng phủ tới lát 1.6: 44 mục đã tới, 1183 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.6: xanh (78.4 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tầng ghi qua móc lúc ghi `15a4de6`: "Tầng ghi: xanh trong 34.1 giây (trần 60).", 189 bài.
- Hai bài bị bỏ qua ở cả ba lệnh là hai bài `ngan_8_3` tự bỏ qua trên ổ D, như luật chung ghi.
- Tiến trình: máy chủ em mở để thử tay (mã tiến trình 2704 và các con của nó) đã dừng, cổng 7801, 7802 không còn ai nghe. Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`, `D:\ZeroThuTay`; dữ liệu thử tay nằm ở thư mục nháp ngoài kho. Không đụng cổng 7777.

## 12. Số lần gọi công cụ

Khoảng 36.
