---
type: project
created: 2026-12-19
updated: 2026-12-20
---
# Bản sửa thiết kế số 5, chi tiết cho mười hai phiên nối của lát 1.6 tới 1.9

Trạng thái: bản soạn lần bốn, sau hai lượt kiểm độc lập (`kiem-sua-thiet-ke-5.md`: 3 điểm CHẶN; `kiem-sua-thiet-ke-5-luot-2.md`: còn 1 điểm CHẶN, 10 điểm nên sửa) và câu 245 tới 249. Người kiểm lượt hai ghi: sửa xong điểm C1 theo đúng chữ thì không cần một lượt kiểm đủ nữa, điều phối soát bằng diff. Lần sửa này chưa ai soát. Chưa được chép vào `D:\Zero`. Đã gom báo cáo kiểm độc lập về an toàn `kiem-an-toan-1-6-toi-1-9.md` (kết luận của báo cáo: chưa đạt để dựng máy chủ lên trên; 7 nhóm đường vượt rào đã chạy thật, 15 điểm nên sửa, 10 điểm nhỏ, 12 câu hỏi).

Nguồn: `D:\Zero\phieu\ban-giao-1-6.md` (8 điểm chờ), `ban-giao-1-7.md` (7 điểm, kèm mục 1.7b), `ban-giao-1-8.md` (14 điểm, kèm mục 1.8b), `ban-giao-1-9.md` (18 điểm), `so-tien-do.md` (các quyết định ngày 19/12), `phong-van.md` câu 234 tới 249, code ở `D:\Zero\loi\kho\`, `loi\vet\`, `loi\nguoi\`, `loi\hop_dong\` (commit a78f04c), và `kiem-an-toan-1-6-toi-1-9.md`.

Chỗ sửa, đều ở thư mục kế hoạch, `D:\Zero\` không bị đụng:
- `goc-ky-thuat.md`: 23 khối đổi so với bản khoá `D:\Zero\goc\goc-ky-thuat.md` (đếm bằng diff), 51 dấu "bản sửa 5", khối đổi nào cũng mang dấu (đã soát bằng script). Không đổi dòng tiêu đề đầu tệp. Hai dòng cũ còn tên tắt của cơ chế giữ chìa của Windows (dòng Mã hoá ở mục 1, bước 1 của mục 7) không bị đụng.
- `phieu-viec\phieu-1-6-...md`: 5 khối: dòng "Đổi ngày"; mục 3 thêm bước 7 tới 10 (1.6b, 1.6c, 1.6d, 1.6e); mục 4 thêm câu 235, 237, 240, 248; mục 7 kê tên tệp; mục 9.
- `phieu-viec\phieu-1-7-...md`: 6 khối (thêm một khối đổi dòng trích câu 72): dòng "Đổi ngày"; mục 3 thêm bước 6 (1.7c); mục 4 thêm câu 234, 244; mục 7 thêm hai tệp được đụng và kê tên tệp; mục 9.
- `phieu-viec\phieu-1-8-...md`: 5 khối: dòng "Đổi ngày"; mục 3 thêm bước 6, 7, 8 (1.8c, 1.8d, 1.8e); mục 4 thêm câu 236, 239, 241, 242, 243, 245; mục 7 kê tên tệp (năm tệp ngoài lát của phiên 1.8d KHÔNG nằm trong phiếu, điều phối thêm trước phiên đó, mục 6); mục 9.
- `phieu-viec\phieu-1-9-...md`: 8 khối: dòng "Đổi ngày"; mục 3 thêm bước 12 tới 15 (1.9b, 1.9c, 1.9d, 1.9e); mục 4 thêm câu 237, 238, 246, 247, 248, 249 và đổi dòng trích câu 38, 220; mục 6 bỏ hai dòng mã NHỎ 12.2, 12.28; mục 7 thêm năm tệp của 1.9b và kê tên tệp (mười hai mục của 1.9e KHÔNG nằm trong phiếu, điều phối thêm trước phiên đó, mục 6); mục 8 đổi câu cuối của T1.37; mục 9.
- `phieu-viec\phieu-1-10-...md`: 5 khối (thêm đổi dòng trích câu 220 và trích câu 246, 249): dòng "Đổi ngày"; mục 3 thêm bước 9; mục 7 thêm ba thư mục được đọc.
- `phieu-viec\danh-sach-lat.md`: 3 khối: dòng lát 1.6 thêm câu 235, 237, 240; 1.7 thêm 234, 244; dòng lát 1.6 thêm cả 248; 1.8 thêm 236, 239, 241, 242, 243, 245; 1.9 thêm 237, 238, 246, 247, 249 và bỏ hai mã NHỎ; dòng lát 5.3 nhận hai mã NHỎ đó; một khối "Ghi chú cho phiếu của lát sau, theo bản sửa thiết kế số 5".
- `phu-nguyen-ly.tsv`: 1 dòng: C10.4 thêm bài T1.32 (năm bài T1.32 đã mang nhãn C10.4).
- `phu-tinh-nang-nho.tsv`: 2 dòng, mã 12.2 và 12.28: cột Phần từ 1 thành 5, cột Lát việc từ 1.9 thành 5.3 (điều phối cho sửa đúng hai dòng này).
- `phong-van.md`: 9 dòng, chỉ thêm dấu "[Đã sửa hoặc làm rõ ở câu ...]" vào đầu câu 38, 72, 146, 220, 234, 235, 237, 243, 246 (điều phối cho sửa đúng việc này).
- `ke-hoach-zero.md`: 1 dòng (câu cuối của bài T1.37). `thiet-ke-zero.md`: 2 dòng (M1, câu về kho thử và dòng Câu). Cả ba mang dấu "bản sửa 5".
- Sáu phiếu khác chỉ đổi dòng trích cho khớp `phong-van.md` đã thêm dấu: `phieu-0-2`, `phieu-0-5`, `phieu-0-6` (đổi dòng trích câu 220); `phieu-1-3`, `phieu-1-11`, `phieu-1-14` (đổi dòng trích câu 220 và trích thêm câu 246, 249).
- Không sửa: `phu-cau-tra-loi.tsv` (điều phối giữ; các dòng phải thêm kê ở mục 6), `nguyen-ly-ban-goc.md`.

Thứ tự chọn khi vênh: Nguyên lý, câu trả lời của anh, thiết kế và kế hoạch đã duyệt, rồi mới tới quyết định kỹ thuật và code.

Bốn nhóm: (a) có nguồn, đã ghi luật vào Nền kỹ thuật; (b) thuần kỹ thuật, người soạn đề nghị, điều phối đã duyệt; (c) tính năng không có nguồn, hỏi anh; (d) để lát sau, đã ghi vào `danh-sach-lat.md`. Sau câu 237 tới 249 không còn điểm nào ở nhóm (c), và người soạn không còn điều nào phải hỏi anh.

## 1. Từng điểm chờ của bốn bàn giao

"NKT" là trang Nền kỹ thuật `goc-ky-thuat.md`. "KAT" là báo cáo kiểm an toàn.

### 1.1 Lát 1.6 (8 điểm)

| Điểm | Nhóm | Kết luận | Ở đâu |
|---|---|---|---|
| 6.1 Móc an toàn chặn phần giữ chìa | (a) | Câu 235, rồi câu 240 đổi lại: làm ngay trước lát 1.10, ở phiên nối 1.6e, sau khi anh tự nới móc cho đúng hai tệp. Ghi rõ có chìa rồi thì mở được gì | NKT mục 1, đoạn "Phần giữ chìa..."; phiếu 1.6 bước 10 |
| 6.2 Tên và chỗ của tệp chìa, tệp cấu hình | (a), (b) | `cau_hinh.json` dưới gốc dữ liệu: nhận. Tệp chìa dưới gốc dữ liệu: KHÔNG nhận dù điều phối đã nhận ngày 19/12, vì trái dòng Mã hoá của NKT "chìa không nằm cạnh dữ liệu" (KAT, NÊN SỬA 11); trên Linux tệp đó là chìa thô. Dời ra thư mục chìa riêng, 1.6c. Điều phối đã duyệt (K2) | NKT mục 1 và sơ đồ mục 2 |
| 6.3 Ai mở được gì | (a), (b), (d) | Bộ não kín (câu 11), ngăn riêng chỉ chính người đó (câu 52, 66): ghi luật. Thêm theo KAT L4: kho hệ thống chỉ cấp chu (1.7c); kho khoá: khách không mở, dòng có chủ tài khoản chỉ người đó mở (câu 94), cất không ghi đè, khoá chung chỉ cấp chu mở, khoá của lõi không ngữ cảnh nào mở (1.6d, 1.6e). Lối xoá ngăn riêng sau 90 ngày: lát 1.14. "Chỉ hàm của M6 mở được": lát 2.10 | NKT mục 2, "Ai mở được kho nào" |
| 6.4 Mất chìa mà kho còn khoá | (d) | Hành vi có nguồn (danh mục 30.20: mất tệp khoá thì phải nhập lại). Đường làm chìa mới để phiên nối 1.6e đề nghị trong bàn giao; màn hình hỏi gì thì hỏi anh lúc đó | `danh-sach-lat.md`, phiếu 1.6 bước 10 |
| 6.5 Thư mục dữ liệu thật, quyền hẹp | (b), (d) | Lõi không tự tạo gốc, không tự đổi quyền; bước cài đặt riêng tạo gốc và thư mục chìa: lát 1.10 | NKT mục 2, "Gốc dữ liệu"; phiếu 1.10 bước 9 |
| 6.6 Ngữ cảnh người của lần chạy đầu | (b) | Lát 1.9 đã giải bằng `dung_chu_dau_tien` (ngữ cảnh của chính người sắp được ghi, chỉ tại máy, chỉ khi sổ trống): ghi thành luật | NKT mục 2, "Ai mở được kho nào" |
| 6.7 Tham số `thu_muc_doi` chỉ bài dùng | (b) | Bỏ, bài vá hằng; 1.6c | phiếu 1.6 bước 8 |
| 6.8 Đọc cấu hình không đòi người | (b) | Nhận, kèm hai điều kiện: tệp không chứa bí mật, không chứa dữ liệu của người hay bộ não. Ghi thì đòi cấp chu, trừ lần ghi đầu của bước cài đặt tại máy; bản đang dùng bị khoá thì dừng, không lùi (KAT, NÊN SỬA 12); 1.6d | NKT mục 2, "Tệp cấu hình" |
| Ngoài 8 điểm: bài T1.36 xanh mà chưa đủ; nhánh Linux chưa chạy; công cụ khôi phục so đường bằng chữ (KAT, NÊN SỬA 14); quyền tệp không xét chủ tệp (NÊN SỬA 10) | (a), (b), (d) | Nói thẳng ở NKT mục 1; Linux: lát 1.15; hai điểm KAT: 1.6d. Bài thật của T1.36: 1.6e | NKT mục 1, mục 2 |

### 1.2 Lát 1.7 (7 điểm, và ba chỗ tự chọn của 1.7b)

| Điểm | Nhóm | Kết luận | Ở đâu |
|---|---|---|---|
| 7.1 Bảng `rac` ngoài lược đồ, ngoài tệp đổi khuôn | (b) | Ghi bảng vào NKT mục 2 (bảng của kho, không thêm kiểu hợp đồng); bước 0002 tạo (1.6b); `rac.py` bỏ tự tạo (1.7c) | NKT mục 2, "Bảng trong từng tệp kho" |
| 7.2 Ai lấy lại được | (a) | Câu 234, code 1.7b đã làm | NKT mục 2, "Thùng rác" |
| 7.3 `don_rac` chỉ nhận cấp chu | (b) | Điều phối đã nhận: việc hệ thống mang ngữ cảnh người có la_chu | như trên |
| 7.4 Hội thoại tới hạn, tin nhắn con, hội thoại ở ngăn riêng | (d) | Lát 5.12, hoặc lát nào dựng bảng `hoi_thoai` trước | `danh-sach-lat.md` |
| 7.5 Bộ não nằm trong thùng rác | (d), (a) | Thùng rác riêng và các kho khác của bộ não bị dọn: lát 10.2. `bo_vao_rac` loại bo_nao không xét cấp: KAT L5 đã chạy thật khách bỏ được cả bộ não khác; sàn tầng kho ở 1.7c. Ai lấy lại cả bộ não: câu 244, chỉ Chủ (1.7c) | NKT "Thùng rác"; phiếu 1.7 bước 6 |
| 7.6 Sập giữa chừng, tệp mồ côi | (d) | Lát 13.3 | `danh-sach-lat.md` |
| 7.7 `NoiDuLieu` chưa có `thung_rac`; `can_sach` chưa xét; bảng `tep_tam` | (b), (d) | 1.6c thêm thuộc tính, 1.6d xét quyền tệp, 1.7c dùng. `tep_tam`: lát 2.10 | phiếu 1.6, 1.7 |
| 1.7b: khách không lấy lại được kể cả là người tạo | (b), (d) | Điều phối đã nhận; lát 10.2 soát lại | NKT "Thùng rác" |
| 1.7b: Chỉ hỏi là người xoá hay người tạo thì lấy lại được | (a) | Đúng chữ câu 234; thêm bài ở 1.7c | phiếu 1.7 bước 6 |
| 1.7b: người tạo là zero | (b) | Nhận | NKT "Thùng rác" |
| Ngoài: khách bỏ được món; tệp chỉ đọc trên Windows; dòng `rac` bị sửa thì xoá ra ngoài (KAT L5) | (b), (d) | Sàn tầng kho và kiểm lại dòng `rac`: 1.7c. Tệp chỉ đọc: 1.7c. Ai được bỏ gì: Cửa quyền, lát 2.2 | phiếu 1.7 bước 6 |

### 1.3 Lát 1.8 (14 điểm, và 1.8b)

| Điểm | Nhóm | Kết luận | Ở đâu |
|---|---|---|---|
| 8.1 Ba bảng của Sổ vết ngoài tệp đổi khuôn | (b) | Bước 0002 (1.6b), bỏ tự tạo (1.8d) | NKT mục 2 |
| 8.2 Mốc cuối chưa ký | (a), (b), (d) | Có khoá sau phiên 1.6e (câu 240); lát 1.10 nối dây. Ghi thẳng: hôm nay chuỗi không chống được người có quyền ghi tệp. Có khoá thì bắt buộc ký. KAT L6 thêm: có ký vẫn còn đường đặt lại mốc cũ; cần mốc neo ngoài tệp sổ, chưa có luật | NKT M8, "Mốc cuối"; M1, "Khoá của lõi" |
| 8.3 Rút gọn còn giữ các ô vân tay cần | (a) | Câu 241: bỏ hết chữ, giữ ai, làm gì, lúc nào và các ô máy đọc không chứa chữ của người; không đổi cách tính vân tay. Code đã đúng; chữ đổi theo (K7) | NKT M8, "Rút gọn" |
| 8.4 Dòng nào là tiền, quyền, thẻ | (a) | Câu 242: như code đang làm, thêm mọi lần đăng nhập và đổi cài đặt (1.8c) | NKT M8, "Dòng giữ 5 năm" |
| 8.5 Xoá chữ lén không lộ | (b) | Mốc giữ số dòng đã bỏ chữ, chữ ký phủ số đó (1.8d thêm số; ký từ lát 1.10). Trước khi có ký: không chặn được, nói thẳng | NKT M8, "Mốc cuối" |
| 8.6 Số nhạy cảm trong chữ gửi model | (a) | Câu 236, code 1.8b đã làm | NKT M8, "Che theo đích" |
| 8.7 Số điện thoại che còn ba số đầu, hai số cuối | (a) | Câu 236 "vẫn che hết", điều phối quyết 19/12: che trắng (1.8e) | như trên |
| 8.8 Che lại trước khi trả ra | (b) | Nhận | như trên |
| 8.9 `kiem_chuoi` báo lỗi khi sổ hỏng không có dòng để chỉ | (b) | Chữ theo code: báo lỗi `SoVetHong`, không trả trống. KAT L6: xoá cả dòng lẫn mốc thì code báo LÀNH; bước 0003 và 1.8d sửa | NKT M8, khối Kiểu và "Mốc cuối" |
| 8.10 Tệp WAL còn chữ cũ | (b) | `loi\kho\mo.py` có hàm dồn tệp (1.6c), Sổ vết gọi (1.8d) | phiếu 1.6, 1.8 |
| 8.11 T1.7 mới chứng minh tới đâu | (a), (d) | Ghi thẳng ở NKT. Dây nối che trước khi gửi model: lát 4.2. KAT L7: hàm che còn lọt nhiều mẫu; 1.8e sửa | NKT M8; `danh-sach-lat.md` |
| 8.12 /tts và log truy cập | (d) | Log truy cập: lát 1.10. Đường đọc thành tiếng: lát 8.9 | `danh-sach-lat.md`, phiếu 1.10 |
| 8.13 Mã 30.18 "không lưu chữ" | (b) | Câu tả ngắn do code dựng, không chép chữ gốc của người | NKT M8 |
| 8.14 Quyền xem vết theo cấp; `bao` chưa ghi vết; `rut_gon` không ghi vết | (a), (d), (b) | Ai xem vết: câu 239, như xem chat, có vết xem. Phiên 1.8c chỉ cho Chủ đọc, vì Sổ vết chưa biết việc của ai và Quản lý không được đọc vết việc của Chủ (câu 247); người giao, người nhận, Quản lý chờ Sổ việc (lát 3.1). `bao`: lát 7.11. `rut_gon` ghi vết, đòi người, hạn có sàn (câu 243): 1.8c | NKT M8 |
| 1.8b: mẫu số tài khoản bắt nhầm, bắt sót | (d) | Lát 12.10 soát lại | `danh-sach-lat.md` |
| Ngoài: `xoa_chu` ai cũng gọi được, dòng xoa do bên gọi đưa (KAT L6); `vi_sao`, `dong`, `tin_bao` là đường xem ngoài vết (KAT, NÊN SỬA 8); ô `ban_model` không che (L7) | (a), (b) | Câu 243: chỉ Chủ xoá chữ, dòng 5 năm không xoá trước hạn, sàn 12 tháng và 5 năm; câu 245: khách xin xoá là ngoại lệ, lối `khach_xin_xoa` (1.8c dựng, lát 12.18 gọi); thẻ xin xoá gửi Chủ là lát 2.6. 1.8c sửa `xoa_chu`, `vi_sao`; 1.8d bỏ `dong`, `tin_bao` (được đụng ba tệp bài của lát 1.9) và che `ban_model` | NKT M8; phiếu 1.8 bước 6, 7 |

### 1.4 Lát 1.9 (18 điểm, ba điều "nói thẳng", và mã 12.2, 12.28)

| Điểm | Nhóm | Kết luận | Ở đâu |
|---|---|---|---|
| 9.1 Kho thật hay kho thử | (a) | Câu 237 và 248: dấu ghi trong kho lúc tạo VÀ đúng đường dẫn mới là kho thử, lệch là không mở; kho mang dấu thật mở ở đường nào cũng được, trừ gốc mang tên kho thử. Cách làm: `che_do` (mặc định that) và `goc_luc_tao` trong `ve_kho`, ba trigger, gốc là đường thật; không có cờ hay ô cấu hình nào nói một đường là kho thử (1.6b, 1.9b) | NKT mục 2, "Kho thật và kho thử" |
| 9.2 Chủ trên kho thử cũng phải tại máy | (a) | Câu 246, làm rõ ở 249: người thử vẫn chỉ vào kho thử qua cổng tại máy; riêng Chủ vào được từ mọi cửa của người, kể cả Telegram, Zalo, bằng tài khoản thử; khách và người lạ chưa vào được từ ngoài (1.9b) | NKT mục 2 và M1 |
| 9.3 Người lạ: `KhongBietLaAi` hay `ChuaMo` | (a) | Bên trong là lỗi `KhongBietLaAi` (hợp đồng, T1.1), có vết (T1.37); với người ngoài, cửa trả cùng một câu như chưa mở (T1.37). Người lạ nhắn bot sau Phần 14 theo câu 81, lát 8.2 | NKT M1 |
| 9.4 Hợp đồng chưa có kết quả "chưa thấy dòng báo" | (b), (a) | Giữ là LỖI `ChuaThayBaoXem`, không thêm kết quả trả về: cửa nào quên xử thì đóng. Đưa lỗi, hằng `DONG_BAO_XEM` và hàm `da_thay_bao_xem` vào hợp đồng M1 (1.9b). Anh cũng phải thấy dòng báo: T1.27 | NKT M1, khối Kiểu |
| 9.5 Ngữ cảnh mở sổ, lối mở trước khi biết ai | (b) | KAT L1 đã chạy thật: hằng ngữ cảnh cấp chu lọt ra, dùng được để mở sổ bộ não khác, mở xem, dọn rác. Bỏ hằng, thêm lối riêng không sinh `NguCanhNguoi` (1.6c, 1.9b). Lối riêng thứ hai cho khoá của lõi (1.6e) | NKT mục 2, "Ai mở được kho nào" |
| 9.6 Bảng chưa vào tệp đổi khuôn; hai bảng ngoài hợp đồng | (b), (d) | Bước 0002 (1.6b), bỏ tự tạo (1.9b). `bo_nao_mac_dinh`: giữ bảng, ghi vào lược đồ. `cho_chu_xem`: chỗ tạm, vì M2 đã có ô `muc_ung_dung.cho_chu_xem`; lát 2.2 dời | NKT M1 |
| 9.7 Khoá băm, khoá của lõi | (b), (a) | Định "khoá của lõi": một bí mật, ba khoá con. Phiên 1.6e sinh và cất (câu 240); lát 1.10 nối dây | NKT M1, "Khoá của lõi" |
| 9.8 Ba thứ Phần 14 phải khớp | (b), (d) | Ghi vào luật `kiem_ngan`; Phần 14 theo hoặc đổi có duyệt. KAT thêm: vân tay code băm tệp trên đĩa, không phải code đã nạp | NKT M1; `danh-sach-lat.md` |
| 9.9 Ai xem được gì, các chỗ chọn chặt | (a), (d), (b) | Quản lý không xem thứ của anh: câu 247. Dự án, Team khi không được mời: câu 70. Thành viên, Chỉ hỏi với việc, tệp của người khác: bảng 4.1 thiết kế cho đọc, lát 2.1 nới. Khách không mở gì: đúng nguồn. Mở của mình cũng ghi vết: nhận. Từ chối không ghi vết: lát 2.1 | NKT M1, "Ai mở xem được gì" |
| 9.10 `QuyenXem` tin ngữ cảnh và `ThuXem` bên gọi | (b), (d) | KAT L2 đã chạy thật: ngữ cảnh tự khai cấp mở được chat người khác trên kho thật. `mo_xem` tra lại sổ và qua cổng một ngăn (1.9c); ngữ cảnh dựng tay mang mã thật đóng bằng dấu niêm (1.9e). `ThuXem` do bên gọi điền tới khi có bảng thật; từ lát 1.10 mỗi lát có bài giữ | như trên |
| 9.11 Vết xem nằm ở kho hệ thống | (a) | Khối Kiểu M8: chỉ dòng không thuộc bộ não nào mới ở kho hệ thống. Dời về sổ bộ não (1.9c). Ai thấy dòng đó: theo câu 239 | như trên |
| 9.12 Chỉ chủ mời và đặt cấp | (a) | Kế hoạch, bài T1.29 ("chỉ anh mời, đặt cấp"); câu 5 chỉ nói anh duyệt quyền | NKT M1 |
| 9.13 Người chưa khai trong nhóm Telegram | (d), (a) | Khe danh sách nhóm: lát 8.3. Câu trả lời trong nhóm chỉ chứa điều ai cũng được xem (thiết kế mục 4.2): lát 8.3 | `danh-sach-lat.md` |
| 9.14 `bo_chay` chưa có đường nhận; cổng chưa so với cửa | (d), (b) | `bo_chay`: lát 4.8. KAT, NÊN SỬA 6 đã chạy thật: cửa telegram kèm cổng tại máy ra `tai_may` đúng. `tai_may` chỉ ở cửa web (1.9d); bảng đủ: lát 1.10 | NKT M1 |
| 9.15 Vết của người lạ ghi người là zero, không giới hạn nhịp | (b), (d) | Nhận zero, không thêm loại người. Nhịp: lát 1.10, 8.2 | NKT M1 |
| 9.16 `chon_nguon`, `chon_model` mới là phần lõi | (d), (a) | Lát 3.7, 3.9, 3.13. KAT, NÊN SỬA 5: `chon_nguon` trả tài khoản cho người khác chủ khi ngăn chưa xong, trái hợp đồng ngăn; 1.9d | `danh-sach-lat.md`; phiếu 1.9 bước 14 |
| 9.17 Chưa có hàm công khai mở phiên, thêm gói, đặt model, bỏ vai, cho nghỉ | (b), (d) | `mo_phien` thêm ngay ở 1.9d (KAT, NÊN SỬA 3: không thì lát 1.11 phải gọi hàm vượt cổng). Còn lại: lát 1.14, 3.7, 3.9 | phiếu 1.9 bước 14 |
| 9.18 Hạn mức Zalo Bot | (d) | Lát 8.7 | `danh-sach-lat.md` |
| Bộ bài hợp đồng M1 qua nhờ vỏ | (b), (d) | Vỏ đổi cổng giữ tới 1.9b. Sau luật `tai_may` chỉ ở cửa web (1.9d) vỏ đó không làm được nữa: 1.9d đổi sang chạy bộ bài và băng trên kho thật với nguồn `ngan_da_xong` do bài gán đè, ghi rõ trong bài. Chạy không gán đè là việc của Phần 14 | phiếu 1.9 bước 14 |
| `ngan_da_xong()` luôn sai vì hai hàm trả trống | (a), (d) | Ghi thẳng vào NKT M1; Phần 14 thay. KAT, NÊN SỬA 7: gán đè thuộc tính trong tiến trình thì mở được; lát 1.10 có bài | NKT M1 |
| Cờ email, lịch và danh sách mời do bên gọi điền | (d) | Như 9.10 | NKT M1 |
| Mã 12.2, 12.28 gắn vào lát 1.9 | (b) | Dời sang lát 5.3. Người soạn đã sửa hai dòng `phu-tinh-nang-nho.tsv` trong thư mục kế hoạch, theo lời điều phối | `danh-sach-lat.md`; phiếu 1.9 mục 6 |
| Bàn giao muốn thêm vào hợp đồng: ô bộ não mặc định, cờ `cho_chu_xem`, loại người "không rõ" cho vết | (b) | Không thêm cả ba: bảng `bo_nao_mac_dinh` đủ; cờ đã có chỗ ở M2; vết ghi zero | NKT M1 |
| Trigger chặn đổi chủ | (b) | Nhận; đổi chủ sau này là một bước đổi khuôn riêng, có anh duyệt | NKT M1, luật giữa các trường |
| KAT, NÊN SỬA 1: ai cũng dựng được `NguCanhNguoi` | (b) | Dấu niêm: ô `dau`, chỉ Sổ người đóng ở ba chỗ dựng từ sổ, mọi hàm nhận ngữ cảnh kiểm, ba bài quét trên mọi thư mục sản phẩm. Phiên 1.9e, trước lượt kiểm an toàn lại | NKT mục 2; khối Kiểu M1; phiếu 1.9 bước 15 |
| KAT, NÊN SỬA 2: thêm cửa cho chính anh không đòi tại máy | (a) | Câu 238: tại máy thì gắn luôn, từ ngoài thì thẻ gõ mã. 1.9b: tại máy làm, từ ngoài từ chối; lát 2.6 mở đường thẻ | NKT M1; phiếu 1.9 bước 12 |
| KAT, NÊN SỬA 4, 15 và mục "bài xanh mà chưa chứng minh" | (b) | Bài quét mở rộng, vết chỉ ghi sau khi mã hợp lệ: 1.9d. Từng bài yếu được giao cho phiên nối của lát nó (mục 5) | phiếu 1.6 tới 1.9 |

## 2. Anh đã trả lời, điều phối đã quyết

| Việc | Kết quả | Nguồn | Vào code ở |
|---|---|---|---|
| Phần giữ chìa làm lúc nào | Ngay trước lát 1.10; anh tự nới móc; chưa nới thì dừng trước 1.10 | câu 240 (đổi câu 235) | 1.6e |
| Bản thử vào từ đâu | Trước Phần 14 chỉ Chủ dùng bản thử từ Telegram, Zalo, bằng tài khoản thử; người thử khác chỉ tại máy; khách và người lạ chưa vào được từ ngoài. Kho thật không đổi | câu 246, 249; câu 220; bài T8.19 | 1.9b |
| Kho thử nhận ra bằng gì | Dấu trong kho lúc tạo và đúng đường dẫn; kho đã có Chủ thật không bao giờ là kho thử | câu 237 | 1.6b, 1.9b |
| Kho thật bị dời đường | Mở ở đường nào cũng được, không cần lệnh xác nhận | câu 248 | 1.6b |
| Ai đọc "vì sao" của một việc | Như xem chat: người giao, người nhận, Quản lý của bộ não, Chủ; mỗi lần xem có vết | câu 239 | 1.8c (chỉ Chủ, có vết xem); lát 3.1; lát 5.10 |
| Quản lý xem tới đâu | Không xem chat, việc, tệp của Chủ; không dự án, Team khi không được mời | câu 247, câu 70 | đã có; 1.9b gắn nhãn |
| Sau 12 tháng dòng vết còn gì | Bỏ hết chữ, giữ các ô máy đọc; không đổi vân tay | câu 241 | đã có; 1.8d che thêm ô `ban_model` |
| Dòng nào giữ 5 năm | Như code, thêm mọi lần đăng nhập và đổi cài đặt | câu 242 | 1.8c |
| Số điện thoại trong vết | Che trắng: cách chặt của chữ "vẫn che hết", điều phối quyết | câu 236 | 1.8e |
| Gắn thêm lối vào cho chính Chủ | Tại máy thì gắn luôn; từ ngoài thì thẻ gõ mã | câu 238 | 1.9b (tại máy làm, từ ngoài từ chối); lát 2.6 |
| Xoá chữ trong vết, sàn của hạn | Chỉ Chủ xoá; người có dữ liệu cá nhân xin bằng thẻ gửi Chủ; dòng 5 năm không xoá trước hạn; sàn 12 tháng và 5 năm | câu 243 | 1.8c; thẻ ở lát 2.6 |
| Khách xin xoá gặp dòng 5 năm | Ngoại lệ: chữ của khách bị bỏ ngay; dòng còn ai làm, làm gì, lúc nào, số tiền | câu 245 | 1.8c (lối `khach_xin_xoa`, chỉ dòng của đúng khách đó); lát 12.18 |
| Lấy lại cả một bộ não | Chỉ Chủ | câu 244 | 1.7c |

Câu của người kiểm an toàn mà người soạn xếp là đã có nguồn (hai lượt kiểm đã soát):

| Câu của KAT | Luật đang ghi | Nguồn |
|---|---|---|
| 7. Token email, lịch cá nhân | Chỉ ngữ cảnh của chính chủ tài khoản mở; anh đọc hộp thư cá nhân của người đã bật cho xem đi qua Cổng công cụ, lát 9.6 | Câu 94; thiết kế M1, "Anh xem được gì"; hợp đồng M6 |
| 9. Ai mời người vào bộ não | Chỉ anh, ở cổng tại máy, ở kho thật lẫn kho thử | Kế hoạch, bài T1.29: "chỉ anh mời, đặt cấp, bật tắt từng quyền". Câu 5 chỉ nói anh duyệt quyền |
| 10. Trong nhóm có người chưa khai | Thứ đăng vào nhóm chỉ là điều ai trong nhóm cũng được xem; lát 8.3 | Thiết kế mục 4.2 |
| 11. Người lạ nhắn bot | Trước Phần 14: từ chối như chưa mở, có vết, cùng một câu; nhịp dòng vết có giới hạn (lát 1.10, bắt buộc). Sau đó: lát 8.2 | Kế hoạch, bài T1.37; câu 81 |
| 12. Che thêm cách viết khác của số | Che số thẻ có chấm, điện thoại có dấu cách hay +84, chứng minh 9 số khi có chữ báo trước | Câu 236; danh mục 33.57; điều kiện "có chữ báo trước" là K14 |

Bộ não mặc định theo từng người: điều phối quyết, suy từ câu 4 và 11; phiếu 1.9 mục 2 đã ghi; không câu nào nói nguyên văn. Trang tóm tắt có báo anh một dòng.

## 3. Quyết định kỹ thuật

Điều phối đã duyệt K1 tới K23. Chữ dưới đây là bản sau hai lượt kiểm.

- **K1. Kho thật và kho thử** (câu 237, 248): `che_do` (mặc định that) và `goc_luc_tao` trong `ve_kho`, ghi một lần lúc tạo; ba trigger; gốc là đường thật, gỡ lúc mở kho bằng `pathlib`, so bằng chuỗi; `mo.py` đọc dấu lúc mở và đặt vào một ô của `Kho`, `la_kho_thu(kho)` đọc ô đó; mọi kho của một gốc cùng dấu với kho hệ thống, gốc chưa có kho hệ thống thì không so. Bảng năm ô ở NKT mục 2. Lõi không có hằng, cờ, tham số, biến môi trường hay ô cấu hình nào nói "đường này là kho thử". Rộng hơn chữ "đúng đường `D:\ZeroDuLieu-thu\`" ở một điểm: ai chạy được code của Zero thì tạo được kho thử mới ở đường khác; kho đó rỗng. Trigger là rào chống nhầm.
- **K2. Tệp chìa ra ngoài gốc dữ liệu.**
- **K3. Bước đổi khuôn 0002 và 0003**: mục 4.
- **K4. Bảng của kho đứng ngoài hợp đồng.**
- **K5. Hai lối mở riêng, là hai ngoại lệ của T1.16**: của Sổ người (1.6c) và của khoá của lõi (1.6e; trả ba khoá con, và có hàm soát cho lúc khởi động chỉ trả mã của khoá không giải được). Cả hai không nhận, không sinh `NguCanhNguoi`. Bài quét trên mọi thư mục sản phẩm.
- **K6. Kho hệ thống chỉ cấp chu mở**, ở phiên 1.7c.
- **K7. Rút gọn: đổi chữ, không đổi vân tay** (câu 241).
- **K8. Mốc cuối**: `so_da_xoa`; mốc số 0 không ký; mốc neo ngoài tệp sổ là phiên nối 1.8f, trước lát 2.10.
- **K9. `kiem_chuoi` báo lỗi `SoVetHong`.**
- **K10. `rut_gon`, `xoa_chu`** đòi người, tự ghi vết; `vi_sao` ghi dòng xem; bỏ `dong`, `tin_bao` ở 1.8d.
- **K11. Lỗi chứ không phải kết quả trả về** cho "chưa thấy dòng báo".
- **K12. Khoá của lõi**: sinh ở bước cài đặt tại máy; hàm mở công khai từ chối dòng đó; `mo_so_nguoi` và `dung_chu_dau_tien` nhận `ky`.
- **K13. `tai_may` chỉ ở cửa web**, đủ hai điều kiện, ở kho nào cũng vậy.
- **K14. Che**: mẫu thêm của KAT L7; chứng minh 9 số chỉ bắt khi có chữ báo trước.
- **K15. Cấu hình**: ghi đòi cấp chu, trừ lần đầu của bước cài đặt; bản đang dùng bị khoá thì dừng.
- **K16. Bỏ tham số `thu_muc_doi`.**
- **K17. Ba chỗ không thêm vào hợp đồng.**
- **K18. Bảng phủ**: C10.4 thêm T1.32; mã 12.2, 12.28 sang lát 5.3.
- **K19. Mười hai phiên** (mục 5).
- **K20. Không sửa các dòng cũ còn tên tắt** của cơ chế giữ chìa của Windows: hai dòng ở NKT, hai dòng ở phiếu 1.6, một dòng danh mục ở phiếu 1.8.
- **K21.** Người giao, người nhận, Quản lý chưa đọc được "vì sao" cho tới lát 3.1; 1.8c chỉ cho Chủ.
- **K22.** Gắn lối vào từ ngoài bị từ chối cho tới lát 2.6.
- **K23.** "Sổ vết phải ký" ở lối khởi động của lát 1.10; 1.8d: sổ đã ký thì từ chối mở không ký.
- **K24. Dấu niêm, viết lại theo điểm C1 và N1 tới N4 của lượt kiểm hai.** Ô `dau` là HMAC-SHA-256 trên mọi ô còn lại. Khoá do chính `m1_nguoi.py` sinh ngẫu nhiên ở lần dùng đầu, không có hàm đặt, không có hàm đọc. Chỉ Sổ người đóng dấu, ở ba chỗ dựng ngữ cảnh từ sổ (`nhan_dien`, `chon_bo_nao`, đường dựng Chủ đầu tiên); `theo_bo_nao` kiểm dấu vào rồi mới đóng dấu ra. Mọi hàm nhận `NguCanhNguoi` kiểm dấu trước, kê đủ tên ở NKT mục 2 và phiếu 1.9 bước 15. Ba bài quét trên mọi thư mục sản phẩm. Bản giả không cầm hàm đóng dấu, nhận hàm do bài đưa. KHÔNG có hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình: lát 3.1 đề nghị, có điều kiện tối thiểu ghi sẵn. Dấu không có hạn: cái giữ là cửa vào gọi `nhan_dien` ở mỗi lượt và thu hồi phiên khi khoá người.
- **K25.** Bỏ: câu 248 đã chọn kho thật mở ở đường nào cũng được.
- **K26. Lối `khach_xin_xoa`**: chỉ ngữ cảnh cấp chu gọi; lời gọi mang mã khách; Sổ vết chỉ nhận dòng mà ô `nguoi` là đúng khách đó, hoặc dòng nằm trong danh sách mã việc bên gọi đưa kèm; dòng vết xoa ghi lý do, mã khách, số dòng.
- **K27. Bỏ `dong`, `tin_bao` ở 1.8d**, phiên đó được đụng ba tệp bài của lát 1.9.
- **K28. Khối mở rộng của mục 7 theo thời gian** (cách hai của người kiểm): năm tệp ngoài lát của 1.8d và mười hai mục của 1.9e không nằm trong phiếu ở lần khoá một; điều phối thêm ngay trước phiên cần (mục 6). Nhờ vậy tầng ghi tự chặn 1.8c đụng bài lát 1.9, và tự chặn 1.9b, 1.9c, 1.9d đụng `loi\kho\`, `loi\vet\`.
- **K29. Kho thử theo câu 249**: nhánh duy nhất thêm vào code là "người có `la_chu` của kho thử vào được từ mọi cửa của người". Khách ở cửa khách của kho thử nhận `ChuaMo` như kho thật. Kênh khách thử ở Phần 12 làm thế nào: lát 12.3 đề nghị.

## 4. Bước đổi khuôn 0002 và 0003

Tệp ở `D:\Zero\loi\kho\doi\`. Mỗi dòng trong tệp `.sql` không quá 120 chữ.

| Tệp | Phiên | Nội dung |
|---|---|---|
| `he_thong\0002_bang_loi.sql` | 1.6b | `ve_kho` thêm cột `che_do` (mặc định that), `goc_luc_tao` (được trống) và ba trigger; `rac`; `vet` (kèm chỉ mục theo việc), `vet_moc` (thêm `so_da_xoa` mặc định 0), `tin_bao`; `nguoi` (kèm chỉ mục đúng một chủ và trigger cấm sửa `la_chu`), `cua_vao`, `nhom_zalo_bot`, `bo_nao`, `vai`, `goi`, `phien`, `model_bo_nao`, `kiem_ngan`, `bo_nao_mac_dinh`, `cho_chu_xem`, cùng các chỉ mục duy nhất đang có ở `loi\nguoi\bang.py` |
| `bo_nao\0002_bang_loi.sql` | 1.6b | `ve_kho` thêm hai cột và ba trigger; `rac`; `vet`, `vet_moc`, `tin_bao` |
| `rieng\0002_che_do.sql`, `khoa\0002_che_do.sql` | 1.6b | `ve_kho` thêm hai cột và ba trigger |
| `he_thong\0003_moc_dau.sql`, `bo_nao\0003_moc_dau.sql` | 1.8d | ghi dòng mốc số 0, chỉ khi bảng `vet` đang trống và chưa có dòng mốc |

- Tên bảng, cột, chỉ mục, trigger chép đúng ba tệp code đang tự tạo. Người kiểm lượt một đã dựng thử bước 0002: đứng được.
- Hai cột mới của `ve_kho` được điền bằng code lúc ghi dòng nhận mặt của tệp kho mới. Tệp kho có trước bước 0002 nhận mặc định that, `goc_luc_tao` trống.
- Dòng mốc đầu không nằm ở bước 0002 vì code lát 1.8 coi "có mốc mà sổ chưa có dòng" là sổ hỏng.
- Bài của 1.6b không gắn cứng số khuôn mới nhất.

## 5. Việc của mười hai phiên nối, theo thứ tự

Mỗi lúc một phiên. Viết bài trước, cho thấy đỏ, rồi mới sửa code; dừng ở khoảng 45 lần gọi công cụ; **sau mỗi phiên tầng ghi phải xanh**. Tầng ghi đang ở khoảng 48 tới 50 trên trần 60 giây: phiên nào làm nó vượt 55 giây thì gắn nhãn `cham` cho bài mới chậm nhất của chính nó (1.6b nhiều khả năng chạm trước, phiếu đã ghi); 1.9b làm bài của lát 1.9 nhanh lại.

| Thứ tự | Phiên | Phiếu, bước | Làm gì | Gắn nhãn câu (mã bài) |
|---|---|---|---|---|
| 1 | 1.6b | 1.6, bước 7 | Bước 0002; gốc là đường thật; kho thật và kho thử; kho thật dời đường vẫn mở; đổi bài cấm tên thư mục | 237, 248 (T1.16); 235, 240 (T1.36) |
| 2 | 1.6c | 1.6, bước 8 | `thung_rac`, thư mục chìa; lối riêng của Sổ người; bỏ `thu_muc_doi`; hàm dồn WAL | |
| 3 | 1.6d | 1.6, bước 9 | Kho khoá theo KAT L4, khoá chung chỉ cấp chu mở; quyền tệp; cấu hình; công cụ khôi phục | |
| 4 | 1.7c | 1.7, bước 6 | Bỏ tự tạo bảng; sàn tầng kho; kiểm lại dòng `rac`; từ chối `tep\`, `thung_rac\` là lối nối; bộ não chỉ Chủ lấy lại; `mo.py` thêm luật kho hệ thống chỉ cấp chu | 244 (T1.23) |
| 5 | 1.8c | 1.8, bước 6 | `rut_gon`, `xoa_chu` (kể cả lối khách xin xoá, chỉ dòng của đúng khách đó), sàn hạn, dòng 5 năm; `vi_sao` chỉ Chủ và dòng vết xem | 241, 242, 243, 245 (T1.32); 239 (T1.6) |
| 6 | 1.8d | 1.8, bước 7 | Bỏ tự tạo bảng; bước 0003; `so_da_xoa`; sổ đã ký thì không mở không ký; che `ban_model`; dồn WAL; bỏ `dong`, `tin_bao` | |
| 7 | 1.8e | 1.8, bước 8 | Các mẫu che của KAT L7; số điện thoại che trắng ở đích luu | |
| 8 | 1.9b | 1.9, bước 12 | Bỏ tự tạo bảng; `la_kho_thu` của kho; Chủ vào kho thử từ mọi cửa; lối riêng, bỏ hằng ngữ cảnh; tham số `ky`; gắn lối vào cho chính Chủ; hợp đồng M1 và bản giả; bài nhanh lại | 237, 238, 246, 249 (T1.37); 247 (T1.3) |
| 9 | 1.9c | 1.9, bước 13 | `mo_xem` tra lại sổ, qua cổng, ghi vết ở sổ bộ não | |
| 10 | 1.9d | 1.9, bước 14 | `tai_may` chỉ cửa web; đổi vỏ bộ bài M1; `chon_nguon`, `chon_model`; `mo_phien` và bài quét hàm ghi thẳng; bài quét mọi đường mở rộng; vết sau khi mã hợp lệ | |
| 11 | 1.6e | 1.6, bước 10 | Phần giữ chìa (chỉ mở khi anh đã nới móc); khoá của lõi, lối riêng và hàm soát; bài thật của T1.36 | 240, 235 chuyển sang bài mới |
| 12 | 1.9e | 1.9, bước 15 | Dấu niêm, hai nhịp | |
| 13 | kiểm an toàn lại | | 7 nhóm đường cũ, các ca NÊN SỬA đã giao, ngữ cảnh dựng tay mang mã thật ở từng tầng, và hai đường của điểm C1 lượt kiểm hai (`theo_bo_nao`, `dat_bo_nao_mac_dinh`) | |
| 14 | lát 1.10 | 1.10, bước 9 | | |
| sau 1.10, trước 2.10 | 1.8f | chưa có bước trong phiếu | Mốc neo ngoài tệp sổ | |

Bốn việc phải có trước hoặc trong lát 1.10, và chỗ nhận:
- Hàm soát kho khoá lúc khởi động: 1.6e viết (lối riêng của `khoa_loi.py`), phiếu 1.10 bước 9 gọi.
- Giới hạn nhịp dòng vết của người lạ: phiếu 1.10 bước 9, bắt buộc, có bài; số dòng mỗi giờ do lát đề nghị.
- Bài quét hai lối riêng trên cả cây sản phẩm: 1.6e và 1.9b viết bài quét trên mọi thư mục sản phẩm; phiếu 1.10 bước 9 giữ khi có `may_chu\`.
- Mốc neo: phiên nối 1.8f, có dòng trong khối ghi chú của `danh-sach-lat.md`, trước lát 2.10.

Phiên được đụng tệp ngoài thư mục của lát mình:
- 1.7c, có sẵn trong phiếu 1.7: `loi\kho\mo.py`, `kiem_thu\p01\kho_du_lieu\test_mo_kho.py`.
- 1.9b, có sẵn trong phiếu 1.9: `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`, `kiem_thu\p01\gia\bo_bai_hop_dong.py`, `kiem_thu\p01\hop_dong\test_hop_dong_luat.py`. Còn hở: 1.9c, 1.9d về máy móc cũng đụng được năm tệp này; phiếu cấm bằng chữ, điều phối soát `git log` hai phiên đó.
- 1.8d và 1.9e: KHÔNG có trong phiếu ở lần khoá một; điều phối thêm trước phiên (mục 6).

Có chìa rồi (sau 1.6e) thì mở được: kho khoá cất khoá thật; khoá của lõi; lát 1.10 lấy khoá băm định danh và hàm ký mốc bằng lối riêng; lát 1.11 cất bí mật hai lớp; bài T1.36 chạy bằng chìa thật; Phần 14 kiểm được `kiem_ngan`.

## 6. Thứ tự khoá

**Tệp điều phối chép khi khoá lần một.**

Vào `D:\Zero\goc\` (tám tệp, rồi ghi lại `goc\van-tay.txt`):
- `goc-ky-thuat.md`, `danh-sach-lat.md` (nguồn ở `phieu-viec\`), `phu-nguyen-ly.tsv`, `phu-tinh-nang-nho.tsv`, `phong-van.md`, `ke-hoach-zero.md`, `thiet-ke-zero.md`;
- `phu-cau-tra-loi.tsv` sau khi thêm mười ba dòng ở bảng dưới.

Vào `D:\Zero\phieu\` (mười một phiếu, năm tài liệu):
- phiếu đổi nội dung: `phieu-1-6-...`, `phieu-1-7-...`, `phieu-1-8-...`, `phieu-1-9-...`, `phieu-1-10-...`;
- phiếu chỉ đổi dòng trích: `phieu-0-2-...`, `phieu-0-5-...`, `phieu-0-6-...`, `phieu-1-3-...`, `phieu-1-11-...`, `phieu-1-14-...`. Quên một phiếu đã tới (1.3) là tầng ghi đỏ;
- `sua-thiet-ke-5.md`, tệp này, `kiem-an-toan-1-6-toi-1-9.md`, `kiem-sua-thiet-ke-5.md`, `kiem-sua-thiet-ke-5-luot-2.md`.

**Dòng `phu-cau-tra-loi.tsv` phải thêm.** Năm cột: Câu, Tên câu trả lời, Loại, Lát việc, Bài kiểm. Cột Loại của cả mười ba dòng là `sản phẩm`.

| Câu | Tên câu trả lời | Lát việc; Bài kiểm ở lần khoá một | Phiên gắn nhãn | Sau phiên đó thành |
|---|---|---|---|---|
| 235 (đã có) | giữ tên đang có | 1.15; T1.30 | 1.6b | 1.6, 1.15; T1.36, T1.30 |
| 237 | Kho thử: dấu trong kho và đúng đường dẫn | 4.8; T4.26 | 1.6b, rồi 1.9b | sau 1.6b: 1.6, 4.8; T1.16, T4.26. Sau 1.9b thêm 1.9, T1.37 |
| 238 | Gắn lối vào cho chính Chủ: tại máy gắn luôn, từ ngoài thẻ gõ mã | 2.6; T2.7 | 1.9b | 1.9, 2.6; T1.37, T2.7 |
| 239 | Ai đọc vì sao của một việc: như xem chat, có vết | 5.10; T5.5 | 1.8c | 1.8, 5.10; T1.6, T5.5 |
| 240 | Phần giữ chìa làm ngay trước lát 1.10 | 1.15; T1.30 | 1.6b | 1.6, 1.15; T1.36, T1.30 |
| 241 | Sau 12 tháng dòng vết: bỏ chữ, giữ ô máy đọc | 13.3; T13.5 | 1.8c | 1.8, 13.3; T1.32, T13.5 |
| 242 | Dòng vết giữ 5 năm: thêm đăng nhập, đổi cài đặt | 13.3; T13.5 | 1.8c | 1.8, 13.3; T1.32, T13.5 |
| 243 | Xoá chữ trong vết: chỉ Chủ, sàn 12 tháng và 5 năm | 12.18; T12.9 | 1.8c | 1.8, 12.18; T1.32, T12.9 |
| 244 | Lấy lại cả một bộ não: chỉ Chủ | 10.2; T10.1 | 1.7c | 1.7, 10.2; T1.23, T10.1 |
| 245 | Khách xin xoá là ngoại lệ của dòng vết 5 năm | 12.18; T12.9 | 1.8c | 1.8, 12.18; T1.32, T12.9 |
| 246 | Bản thử mở mọi cửa; kho thật không đổi | 8.2; T8.1 | 1.9b | 1.9, 8.2; T1.37, T8.1 |
| 247 | Quản lý không xem chat, việc, tệp của Chủ | 5.12; T5.7 | 1.9b | 1.9, 5.12; T1.3, T5.7 |
| 248 | Kho thật bị dời đường vẫn mở, không cần xác nhận | 13.2; T13.1 | 1.6b | 1.6, 13.2; T1.16, T13.1 |
| 249 | Trước Phần 14 chỉ Chủ dùng bản thử từ Telegram, Zalo | 8.2; T8.1 | 1.9b | 1.9, 8.2; T1.37, T8.1 |

Thêm lát đã tới vào một dòng trước khi phiên đó gắn nhãn thì T1.20 đỏ. Lần khoá hai gọn nhất là một lần sau phiên 1.9b; muốn theo sát thì khoá sau 1.6b, 1.7c, 1.8c, 1.9b. Sau lần khoá một, tầng `lat` đỏ đúng mười lăm dòng nhãn: 1.6 (235, 237, 240, 248), 1.7 (244), 1.8 (239, 241, 242, 243, 245), 1.9 (237, 238, 246, 247, 249).

**Lần khoá một, trước phiên 1.6b.**
1. Thêm mười ba dòng vào `phu-cau-tra-loi.tsv`.
2. Chép các tệp kê ở trên, ghi vân tay.
3. Chạy `uv run dung\kiem.py ghi` trên kho thật trước khi ghi vào git.
4. Lần ghi riêng: `phieu\dang-lam.md` sang phiếu 1.6.

**Giữa các phiên.** Lời ghi bắt đầu bằng `1.6:`, `1.7:`, `1.8:`, `1.9:`. Điều phối đổi `dang-lam.md` trước 1.7c, 1.8c, 1.9b, 1.6e (về phiếu 1.6), 1.9e (về phiếu 1.9). Bộ gác đọc mục 7 từ bản phiếu ĐÃ GHI vào git, nên hai khối sau được thêm vào phiếu ở đúng lần ghi nêu dưới, không sớm hơn:

- **Sau phiên 1.8c, trước phiên 1.8d**, thêm vào phiếu 1.8, mục 7, ngay dưới dòng `- `kiem_thu\p01\vet\`` của khối "Được đụng":

```
- Riêng phiên nối 1.8d (bản sửa thiết kế số 5), thêm đúng hai tệp mới: `loi\kho\doi\he_thong\0003_moc_dau.sql`, `loi\kho\doi\bo_nao\0003_moc_dau.sql`
- Riêng phiên nối 1.8d, thêm đúng ba tệp bài của lát 1.9, chỉ đổi cách đọc dòng vết: `kiem_thu\p01\nguoi\conftest.py`, `kiem_thu\p01\nguoi\test_xem.py`, `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`
```

- **Sau phiên 1.6e, cùng lần ghi đổi `dang-lam.md` về phiếu 1.9, trước phiên 1.9e**, thêm vào phiếu 1.9, mục 7, ngay dưới dòng "Riêng phiên nối 1.9b ..." của khối "Được đụng":

```
- Riêng phiên nối 1.9e (dấu niêm), thêm: `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`, `loi\kho\mo.py`, `loi\kho\cau_hinh.py`, `loi\vet\so.py`, `kiem_thu\conftest.py`, `kiem_thu\p01\kho_du_lieu\`, `kiem_thu\p01\rac\`, `kiem_thu\p01\vet\`, `kiem_thu\p01\hop_dong\`, `kiem_thu\p01\gia\`
```

- Không gỡ hai khối sau khi phiên xong: tầng `lat` soát mọi lần ghi của lát với mục 7 đang có, gỡ là các lần ghi cũ thành ngoài phạm vi và đỏ. Hệ quả còn lại: 1.8e về máy móc đụng được năm tệp của 1.8d; không phiên nối nào đứng sau 1.9e.
- Thiếu tệp so với khối trên thì phiên dừng, ghi bàn giao; điều phối thêm rồi mở lại. `phieu\` không nằm trong vân tay `goc\` nên không phải khoá lại.

**Trước phiên 1.6e**: anh nới móc an toàn. Tên tắt chỉ cần viết trong `loi\kho\chia.py` và `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`; móc chặn theo chữ trong lệnh nên phạm vi nới do anh quyết. Chưa nới thì dừng ở đây.

**Sau phiên 1.9e**: lượt kiểm an toàn lại, rồi mới mở lát 1.10.

## 7. Đã soát bằng máy

- Lần chạy cuối (20/12/2026), trên một bản `git clone` mới của `D:\Zero` (commit a78f04c) ở thư mục tạm của người soạn, đã xoá sau khi chạy. Chép đúng danh sách ở mục 6: tám tệp gốc (có `ke-hoach-zero.md`, `thiet-ke-zero.md`, `phong-van.md` đã thêm dấu, `phu-cau-tra-loi.tsv` cộng mười ba dòng), mười một phiếu, năm tài liệu, ghi lại vân tay. Lệnh: `dung\kiem.py ghi` chạy bằng `python.exe` của `D:\Zero\.venv` (không dùng `uv run`, để `uv` không dựng lại môi trường trong bản chép). Kết quả máy in: "1340 passed in 47.59s", "Tầng ghi: xanh trong 48.3 giây (trần 60)."
- Lần chạy trước đó trong cùng bản chép, khi thư mục bản chép có tên dài hơn tám chữ: 1 bài đỏ, `test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc`, lỗi `FileNotFoundError` vì đường dẫn trong `.tam_kiem` vượt giới hạn độ dài của Windows. Đổi tên thư mục bản chép cho ngắn thì xanh; chạy `pytest` thẳng (thư mục tạm của hệ điều hành) cũng xanh. Không liên quan tới chữ của bản sửa 5, nhưng ai chạy thử ở thư mục sâu sẽ gặp.
- `gac.gac_ghi` sạch; vân tay sạch; `gac.kiem_phieu` cho mười lăm phiếu 1.1 tới 1.15 đang có ở `phieu\` sạch; `phu.bao_cao` cho lát 1.6 tới 1.9 không dòng đỏ; `gac.nhan_cua_lat` đỏ đúng mười lăm dòng nhãn kê ở mục 6.
- Người kiểm lượt hai đã thử (không phải người soạn): luật "gốc là đường thật" không vướng thư mục tạm của bài; nhịp một của 1.9e chỉ đỏ 1 bài; bật kiểm dấu khi chưa đổi bài thì 163 bài đỏ trong tám tệp bài.
- Gạch dài và gạch vừa: 0 trên mọi tệp đã sửa. Tên tắt của cơ chế giữ chìa của Windows: không có trong chữ người soạn viết.
- Chưa thử: mười hai phiên thật; nội dung bước 0002, 0003 theo luật ba trigger; móc pre-commit thật của `D:\Zero`; lần khoá hai; việc thêm hai khối mục 7 giữa chừng.

## 8. Chỗ hở còn lại và chỗ chưa chắc

Hở có chủ ý sau mười hai phiên:
- **Code cùng tiến trình cố ý**: đọc khoá dấu niêm trong bộ nhớ, gán đè hàm kiểm, bỏ trigger của `ve_kho`, ghi thẳng bảng `vai` qua kết nối của kho hệ thống. Kín hẳn ở Phần 14.
- **Dấu niêm không có hạn**: ngữ cảnh đã cấp cho một người vừa bị khoá hay hạ cấp còn mở được tầng kho tới khi tiến trình khởi động lại. Cái giữ: cửa vào gọi `nhan_dien` mỗi lượt, không giữ ngữ cảnh qua lượt; khoá người thì thu hồi phiên.
- **`ThuXem` do bên gọi điền**: quyền xem tin lời tả của bên gọi về thứ đang mở (của ai, loại gì) cho tới khi có bảng nội dung thật.
- **Sổ vết**: sau khi lát 1.10 nối hàm ký còn lọt hai ca tới khi có mốc neo ngoài (1.8f, trước lát 2.10): đặt lại một mốc cũ đã ký; xoá hết dòng rồi đặt mốc về số 0.
- **Giờ do bên gọi đưa**: `don_rac`, `rut_gon` tin `luc`.
- **Hàm che**: mật khẩu, mã OTP, mã PIN, số tài khoản, số chứng minh 9 số dán trơ trọi; che nhầm câu có chữ "pass", "mk".
- **Kho thử**: chép hay nối tay thư mục `tep\` của kho thật; dán token bot, khoá API, tài khoản ứng dụng thật vào kho thử; gõ chuyện thật vào bot thử; và kho thử chạy dưới cùng tài khoản Windows với dữ liệu thật.
- **Năm tệp của 1.9b** mở cho cả 1.9c, 1.9d về máy móc.
- **Anh là quản trị Windows**: đọc thẳng được tệp ngăn riêng của người khác.

Chưa chắc:
- Lần sửa này chưa ai soát. Hai lượt kiểm trước đều kết luận chưa dùng được; lượt hai nói chỉ còn C1.
- Phiên 1.9e là phiên rủi ro nhất: đổi cách dựng ngữ cảnh trong tám tệp bài trở lên.
- Danh sách mười hai mục của 1.9e là của người kiểm, từ một lần thử thô; thiếu thì phiên dừng.
- 1.8e có thể bắt nhầm mã hay số tiền trong chữ vết của lát 1.7, 1.9.
- Kênh khách thử ở Phần 12 trên kho thử chưa có cách (câu 249 chặn khách lạ từ ngoài); lát 12.3 đề nghị.
- "Bí mật của mã hai lớp cất ở kho khoá" (ghi chú lát 1.11) là suy luận của người soạn.
- Người soạn không chạy lại bảy nhóm đường vượt rào.
