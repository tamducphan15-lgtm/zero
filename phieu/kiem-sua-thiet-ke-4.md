---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Kiểm độc lập bản sửa thiết kế số 4

**Kết luận: Chưa dùng được.** Hai lỗi chặn, bảy lỗi nên sửa, sáu lỗi nhỏ. Phần lớn bản sửa đúng nguồn; sửa xong hai lỗi chặn và N1 thì dùng được.

Cách kiểm: diff `D:\Zero\goc\goc-ky-thuat.md` với bản làm việc (45 khối đổi, 53 dấu "bản sửa 4"), diff hai phiếu, `danh-sach-lat.md`, `phu-nguyen-ly.tsv`; đối chiếu từng khối với V1 tới V11, W1 tới W11 và hai mục "ép chặt hơn chữ" của hai bàn giao; mở `phong-van.md`, `thiet-ke-zero.md`, `nguyen-ly-ban-goc.md` ở từng chỗ người soạn ghi nguồn; đọc code ở `D:\Zero\loi\hop_dong\`. Không chạy bài, không sửa tệp nào.

Đã xác nhận đúng: `thiet-ke-zero.md`, `phong-van.md`, `ke-hoach-zero.md`, `nguyen-ly-ban-goc.md` trùng từng byte với bản ở `D:\Zero\goc\`. Không khối nào trong diff nới lỏng một luật đã có. Không có trường mới; đúng một trường đổi tên (`cac_muc`).

## Trả lời năm câu hỏi

1. **Đổi lén ngoài danh sách:** không có chỗ nào đổi tính năng lén. Có năm chỗ thêm luật không nằm trong V, W hay mục ép chặt của hai bàn giao, đều theo hướng chặt (xem NHỎ 3).
2. **Đổi tính năng hay nới lỏng:** không nới. Có hai chỗ siết làm mất thứ danh mục đã có: `nick` và `chu` của hội thoại nhóm (CHẶN 1), hiến chương dở không lưu được (N2). Hai nguồn ghi sai nghĩa: câu 194 cho V7 (N4), câu 68 cho W8 (NHỎ 2).
3. **Đề nghị không nguồn:** W3 đúng với tài liệu Gmail tôi biết chắc, không cần hỏi (N6 nêu chỗ chưa chắc). W5 và W7 không cần hỏi riêng, nhưng mỗi cái có một lỗi kỹ thuật (N3, N5). W9 là chỗ duy nhất thật sự đụng tới thứ người dùng thấy (CHẶN 1).
4. **Tự vênh và code:** vênh ở CHẶN 1, N2, N3, N5. Code làm theo được hết về kỹ thuật, nhưng phiên nối không được phép đụng các tệp phải sửa (CHẶN 2).
5. **W8:** chữ đã viết không ép con số, nhưng kiểu `KetQuaBo` chỉ đủ chỗ cho phương án A, và phương án B trái Nguyên lý mà trang hỏi anh không nói (N1).

## CHẶN

### CHẶN 1. W9 cắt mất nick của nhóm Zalo cá nhân và ép một "chủ" cho nhóm mà thiết kế không có
- Chỗ: `goc-ky-thuat.md` khối `hoi_thoai` dòng 1037 tới 1047, đoạn "Luật giữa các trường của M5" dòng 1162.
- Luật mới: `nick` chỉ được có khi `loai` là khach hoặc `kenh` là zalo_bot; `chu` bắt buộc với mọi loại khác khach; `khach` phải trống ngoài loại khach.
- Vì sao sai: chữ cũ là "chỉ với hội thoại khách và Zalo". Người soạn hiểu Zalo là riêng `zalo_bot`. Hằng `CUA` có ba cửa Zalo: `zalo_bot`, `zalo_oa`, `zalo_ca_nhan`. Danh mục dòng 22 (`thiet-ke-zero.md` dòng 566) ghi Zalo cá nhân có "việc trong nhóm" và "gán tới từng nick, nhóm, cuộc chat theo bộ não". Một nhóm Zalo cá nhân không có một `khach` duy nhất nên không thể là loại khach; là loại nhom thì luật mới cấm `nick`, tức không còn biết tin vào từ nick nào. Đây là cắt tính năng, không phải ép chặt.
- `chu` bắt buộc với nhom, phong_team: thiết kế dòng 528 nói trong nhóm "mỗi người dùng cấp của chính mình", không có chủ nhóm. Bản gốc không nói ai là `chu` của một nhóm. Phiếu 1.4 lại ghi quyền xem chat đọc từ `hoi_thoai`, nên chọn ai làm chủ là chọn ai xem được chat nhóm: điều người dùng thấy.
- Sửa đề nghị: `nick` được có khi `loai` là khach hoặc `kenh` là một trong ba cửa Zalo; `chu` bắt buộc với chat, phong_chuyen_gia, goi_thoai, để ngỏ với nhom và phong_team cho tới khi lát 1.9 hay 5.4 định nghĩa; `khach` trống ngoài loại khach và `nguoi_giu` chỉ ở loại khach thì giữ (có nguồn: lời tả câu 201). Nếu vẫn muốn ép `chu` cho nhóm thì phải hỏi anh: ai là chủ một nhóm chat.

### CHẶN 2. Phiên nối 1.4b phải sửa tệp mà phiếu 1.4 không cho đụng
- Chỗ: `sua-thiet-ke-4-chi-tiet.md` mục 5 bước 3; `phieu-viec\phieu-1-4-...md` mục 7.
- Bước 3 đòi sửa `chung.py`, `m2_quyen.py`, `m3_the.py`, `m4_viec.py`. Phiếu 1.4 mục 7 chỉ cho đụng `m5` tới `m8`, `__init__.py` và thư mục bài; bốn tệp kia ghi "chỉ đọc". Chính vì vậy lát 1.4 đã dừng ở W1. Bản sửa 4 chỉ sửa bước 6 và mục 4 của phiếu, không sửa mục 7, nên bộ gác sẽ chặn phiên nối ngay lần ghi đầu.
- Thêm: phiếu 1.4 bước 1 vẫn ghi "khối Kiểu (bản sửa thiết kế số 3)"; mục 7 "Được đọc" chưa có `sua-thiet-ke-4-chi-tiet.md`. Lát 1.5 đang chạy trong cùng thư mục từ 18:00, mà quyết định 16:52 ghi "mỗi lúc chỉ một việc dở".
- Sửa đề nghị: tách hai phiên. Phiên 1.3c theo phiếu 1.3 (V1, V3, V5, V7, V8, dấu kiểu đính kèm được rỗng và lời chú `KHO` ở `chung.py`), rồi phiên 1.4b theo phiếu 1.4 (W1 phần `m5`, W3, W4, W5, W7, W8, W9, W10). Hoặc thêm bốn tệp vào mục 7 của phiếu 1.4 và ghi rõ lý do. Cả hai phiếu thêm tệp chi tiết vào "Được đọc". Chờ lát 1.5 xong hoặc cất tạm trước khi mở.

## NÊN SỬA

### N1. W8: kiểu dữ liệu đã nghiêng về A, và câu hỏi gửi anh thiếu hai ý
- Chỗ: `goc-ky-thuat.md` dòng 1342 tới 1345 (`KetQuaBo`), 1362 tới 1364; `sua-thiet-ke-4.md` mục "Phải hỏi anh".
- Chữ nửa chừng không ép con số: đúng như người soạn nói. Nhưng `KetQuaBo` chỉ có `dat`, `tong`, `luc`. Phương án A ghi được (dat bằng tong). Phương án B cần số đúng của từng ca và tách bài an toàn với bài còn lại; phương án C cần tách bài an toàn. Cả hai không ghi được bằng kiểu hiện có. Khoá hợp đồng M7 bây giờ là anh chọn B hay C thì phải mở khoá sửa lần nữa.
- Nguyên lý C11 quyết định 2 (`nguyen-ly-ban-goc.md` dòng 933): chỉ số quan trọng là tỷ lệ đúng nhất quán qua k lần chạy. Phương án A chính là điều đó. Phương án B (chấp nhận một lần trượt) lỏng hơn Nguyên lý. Trang hỏi anh chỉ ghi "theo Nguyên lý" ở C, không nói A cũng theo Nguyên lý và B thì trái. Theo đúng thứ tự chọn người soạn tự đặt (Nguyên lý trước), nên bỏ B hoặc ghi rõ B trái Nguyên lý, và nêu đề nghị: A cho thứ mới, A cộng C cho bản sửa.
- Một luật có nguồn mà chưa ghi: thiết kế dòng 264 "chưa có ca thì không phải là đạt". Vậy `ban_luu` ở dang_dung phải có `ket_qua_bai.tong` từ 1. Luật này không chờ anh.
- Chưa ai nói bản đầu tiên lúc cài (hiến chương của Zero, luật hệ thống) lấy `ket_qua_bai` ở đâu. Thiết kế nói hiến chương của Zero đi cùng đường này, nên lát gieo bản đầu phải chạy bài bằng model thật trước khi có dòng dang_dung nào. Ghi một dòng cho lát đó.
- Sửa đề nghị: chưa khoá `KetQuaBo` cho tới khi anh trả lời; thêm luật `tong` từ 1; sửa ba phương án như trên.

### N2. Hiến chương còn thiếu phần không lưu được, khác thiết kế, và làm `du_phan` hết việc
- Chỗ: `goc-ky-thuat.md` dòng 1357 tới 1358 ("JSON phải đọc ra được đúng kiểu đó ở mọi trạng thái, kể cả cho_bai, hiến chương thiếu trường thì không lưu được").
- Thiết kế M5 dòng 236: "Người tạo chỉ cần nói vài câu, Zero điền nháp phần thiếu; còn trống thì chưa bật được". Chữ là chưa bật được, không phải không lưu được. Chín trường của `HienChuong` là `chu` (không rỗng) và `ds1`, nên một hiến chương thiếu phần không thành `ban_luu` ở bất kỳ trạng thái nào. Hệ quả: người dùng không giữ được bản dở, và `du_phan` không bao giờ trả tên phần thiếu cho một bản đã lưu.
- Đây là chỗ code ép chặt mà điều phối đã nhận "vì theo lời tả"; lời tả không nói vậy. Trang tóm tắt cho anh không nêu chỗ này trong các ví dụ.
- Sửa đề nghị, không cần hỏi anh nếu giữ được việc lưu bản dở: ghi rõ bản nháp thiếu phần nằm ở đâu (ngoài `ban_luu`, tại màn tạo), hoặc cho `ban_luu` ở cho_bai nhận chữ rỗng trong chín trường và chỉ ép đủ khi sang dang_dung. Chọn cách nào thì ghi vào mục 6.

### N3. W5: ngưỡng có thể ra 0, và lời tả `phieu_dat` chưa đổi theo
- Chỗ: `goc-ky-thuat.md` dòng 1396 tới 1398; lời tả dòng 1304; ca bài "1 trên 400.000 ra 0" ở chi tiết.
- Ngưỡng 0 nghĩa là Cổng từ chối mọi lời gọi ngay từ đầu lượt: model có phiếu đạt mà không làm được gì, không báo lỗi nào. Nên từ chối phiếu có `do_dai_con_tot` cho ra ngưỡng dưới một sàn (ví dụ 10), hoặc ít nhất ghi rõ đây là ý muốn.
- Trần 60 khi đã có phiếu: hai nguồn nói khác nhau. Thiết kế dòng 215 và lời tả dòng 1304 nói ngưỡng "lấy từ" phiếu; thiết kế dòng 298 (anh duyệt ở câu 200) nói "đóng lượt ở 60%". Người soạn lấy phần chung của hai câu, hợp lý và chặt. Người dùng chỉ thấy việc dài bị chia nhiều lượt hơn với model nhớ tốt. Trang tóm tắt đã nói rõ với anh, anh duyệt trang là đủ, không cần câu hỏi riêng. Dòng 1304 nên sửa thành "lấy từ đây, không quá 60".

### N4. V7: nguồn câu 194 không nói điều được trích, và dễ nhầm với bấm Sai
- Chỗ: `sua-thiet-ke-4-chi-tiet.md` mục V7; `sua-thiet-ke-4.md` dòng V7; `goc-ky-thuat.md` dòng 661, 673.
- Luật "khuôn có `luc_bo` là hết hiệu lực" đúng và cần. Nhưng câu 194 và thiết kế dòng 265 nói: soát mẫu bấm Sai thì khuôn "mất quyền tự chạy, đếm lại từ đầu". Đó là `dem_dung.da_dung` về 0 (dòng 674), khuôn vẫn còn và đếm lại được. `luc_bo` là người bỏ hẳn khuôn. Trích câu 194 cho `luc_bo` là sai nghĩa; lát sau đọc chi tiết có thể cài bấm Sai thành đặt `luc_bo`, khi đó anh phải duyệt khuôn mới thay vì đếm lại năm lần.
- Sửa đề nghị: bỏ câu 194 khỏi nguồn của V7; thêm vào dòng 673 một câu: "bấm Sai lúc soát mẫu không đặt `luc_bo`, chỉ đưa `dem_dung` về 0".

### N5. W7: mục tiêu của việc không có tin thì không có loại con trỏ nguồn
- Chỗ: `goc-ky-thuat.md` dòng 1097 tới 1098 (`Khoi.nguon`), 1107 tới 1108; chi tiết mục W7 "Còn mở".
- Người soạn chỉ ghi thiếu loại con trỏ cho khối "việc đang dở". Khối mục tiêu cũng vậy: với việc theo lịch hay theo khuôn, `cau_hoi` trống, mục tiêu lấy từ dòng `viec`, mà `Khoi.nguon` không nhận con trỏ loại viec (hằng `LOAI_CON_TRO` cũng không có viec). Luật mới bắt khối cuối là "chỗ của mục tiêu" trong khi kiểu chưa có cách trỏ tới nguồn của mục tiêu.
- Lời chú dòng 1107 nói khối cuối là mục tiêu, cùng dòng lại nói "mục tiêu và việc đang dở nằm cuối": hai khối, chưa rõ khối nào cuối cùng.
- Sửa đề nghị: quyết ngay trong bản sửa này (trước khi khoá) loại con trỏ cho hai khối đó, ví dụ `muc_viec` đã có trong hằng cho việc đang dở và thêm một dòng cho mục tiêu; ghi rõ thứ tự hai khối và cả hai có `cat_duoc` sai.

### N6. W3: bản gốc ghi một điều lấy từ trí nhớ như sự thật đã soát
- Chỗ: `goc-ky-thuat.md` dòng 1244.
- Điều tôi biết chắc theo tài liệu Gmail API: `https://mail.google.com/` là phạm vi bắt buộc của ba lệnh xoá hẳn (xoá thư, xoá hàng loạt, xoá chuỗi thư); phạm vi `gmail.modify` làm mọi thứ trừ xoá hẳn bỏ qua thùng rác. Danh sách một giá trị là đúng với câu 207.
- Chỗ chưa chắc, ghi cho phiên nối: (a) xoá hẳn một thư nháp làm được bằng `gmail.modify` hay `gmail.compose`, nếu coi thư nháp là thư thì câu "phạm vi duy nhất" chưa trọn; (b) thư trong thùng rác tự mất sau 30 ngày; (c) tôi không chắc bộ phạm vi mặc định của Composio cho Gmail có sẵn `https://mail.google.com/` hay không, nếu có thì phải cấu hình riêng mới nối được Gmail; (d) không chắc Composio trả phạm vi đúng dạng chuỗi của Google.
- Không cần hỏi anh: câu 207 đã quyết. Sửa đề nghị: thêm vào dòng 1244 "chờ phiên nối đối chiếu trang phạm vi của Google và của Composio", bỏ chữ "duy nhất" cho tới khi soát.

### N7. Chữ ở lời tả không đổi theo khối Kiểu
- Lời tả `hoi_thoai` dòng 1019 và `phieu_dat` dòng 1304 còn như cũ, trong khi phiếu ghi "luật trong lời tả vẫn giữ nguyên hiệu lực". Sau khi sửa CHẶN 1 và N3, chép luật mới vào hai dòng đó để hai chỗ không nói khác nhau.

## NHỎ

1. Chi tiết ghi "49 chỗ, đều mang dấu"; diff có 45 khối, 53 dấu. Dòng `du_phan` (1157) đổi mà không mang dấu.
2. `goc-ky-thuat.md` dòng 1362 và chi tiết W8 trích "câu 68" cho ý bản nào cũng phải qua bài. Câu 68 chỉ nói ai được tạo, sửa chuyên gia và Team. Nguồn đúng là thiết kế M7 dòng 264 và P10.
3. Năm luật thêm ngoài danh sách V, W và ngoài mục ép chặt của hai bàn giao, đều chặt, nên kê vào chi tiết: `khuon.luc_bo` không trước `luc_duyet`; `mui_gio` sai tên là `TuChoi`, không đổi về mặc định; phạm vi rỗng sau chuẩn hoá bị từ chối; `ma_mot_lan` từ chối dấu xuống dòng (chi tiết có ghi, tóm tắt không); câu về `bo_bai_nho` 5 ca và `nguoi_nhan` ở luật M7 (chép lại lời chú đã có).
4. W10: ghi rõ "số ký tự" là độ dài chuỗi theo điểm mã (`len` của Python), để bộ nối viết bằng ngôn ngữ khác không đếm lệch.
5. W1: câu "tin của nguoi, khach chỉ mang dạng một" đúng nguồn. Nên thêm một ca bài: tin của chuyen_gia kèm đối tượng ứng dụng thì nhận.
6. V3: chi tiết đã lường vòng nhập (`m4` cần kiểu của `m5`, `m6`). Giữ đúng cách "tên kiểu trong nháy", vì `m7` đang nhập `m4`, `m5` bên trong hàm.

## Điểm phải hỏi chủ dự án

1. W8: bao nhiêu lần đúng thì đạt (đã có trong trang, cần sửa ba phương án theo N1).
2. Chỉ khi vẫn muốn ép `chu` cho hội thoại nhóm: ai là chủ một nhóm chat, và người đó có xem được chat nhóm không (CHẶN 1). Để ngỏ `chu` cho nhóm thì không phải hỏi.

Không phải hỏi: W3, W5, W7, V7, V8, N2 (điều phối quyết được, miễn giữ việc lưu bản dở).
