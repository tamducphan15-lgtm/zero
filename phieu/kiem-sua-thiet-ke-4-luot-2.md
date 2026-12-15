---
type: project
created: 2026-12-15
updated: 2026-12-15
---
**Kết luận: Chưa dùng được.** Hai lỗi chặn, bảy lỗi nên sửa, mười một lỗi nhỏ. Cả hai lỗi chặn đều sửa bằng chữ, không phải soạn lại; sửa xong hai điểm đó và N1 tới N3 thì dùng được, lượt kiểm ba chỉ cần soát đúng các điểm này.

# Kiểm độc lập bản sửa thiết kế số 4, lượt hai

Cách kiểm: diff `D:\Zero\goc\goc-ky-thuat.md` với bản làm việc (60 khối, đọc hết từng khối); diff ba phiếu, `danh-sach-lat.md`, hai bảng phủ, `phong-van.md`; mở `nguyen-ly-ban-goc.md` (C8, C9, C11), `thiet-ke-zero.md` (M2, M3, M4, M5, M7, mục 4.2), `phong-van.md` ở từng chỗ được trích; đọc `ban-giao-1-3b.md`, `ban-giao-1-4.md`, `ban-giao-1-5.md`, `so-tien-do.md`; đọc code ở `loi\hop_dong\`, `loi\hop_dong\gia\`, `dung\gac.py`, `dung\phu.py`, `dung\kiem.py` và các bài đọc chữ từ bản gốc. Chạy thử `phu.bao_cao`, `gac.nhan_cua_lat`, `gac.kiem_phieu` trên một bản chép ở thư mục tạm (bản gốc cũ cộng các tệp đã sửa), không ghi gì vào `D:\Zero`. Không chạy bộ bài, không sửa tệp nào ngoài báo cáo này.

Chỗ tôi không chắc, nói trước: (a) chưa chạy bộ bài với bản gốc mới, nên danh sách bài đỏ ở CHẶN 2 là thứ tôi tìm được bằng đọc và mô phỏng, có thể còn sót; (b) không chắc bài T1.22 còn xanh sau khi phiên 1.3c dời phép kiểm tiền tố về `chung.Ai`; (c) chuỗi phạm vi Gmail vẫn chưa ai đối chiếu.

## Trả lời chín câu hỏi

1. **15 điểm lượt một.** 13 điểm sửa thật và đúng: CHẶN 1, N2, N3, N4, N5, N6, N7, NHỎ 1 tới 6. CHẶN 2 sửa được phần phạm vi, nhưng còn một câu trong phiếu nói ngược (N5 dưới đây) và thứ tự chạy thì chưa chạy được (CHẶN 2 dưới đây). N1 sửa phần kiểu và phần bản sửa, còn phần thứ mới tạo thì chọn cách lỏng nhất, ngược đề nghị lượt một (CHẶN 1 dưới đây). Sửa N1 sinh thêm hai chỗ hỏng mới: `ket_qua_bai` bắt buộc ở khong_dat (N3) và kiểu `de_xuat` dùng chung `KetQuaBo` mà không ai nhắc (N4).
2. **Đổi tính năng hay nới lỏng không nguồn.** Ba chỗ: thứ mới tạo đạt dù ca thường sai (CHẶN 1); luật đọc thẻ của `doc_the` lỏng hơn luật xem chat của thiết kế (N2); trần 60 bỏ mất khoảng 61 tới 70 mà thiết kế M4 cho phép (có nói với anh, xem N6). Các nguồn được trích tôi đã mở: đúng, trừ chữ "như doc_viec" (không có luật nào của `doc_viec` để như) và chữ "hệ quả của câu 227" (câu 227 không nói gì về thứ mới tạo).
3. **Luật đạt bài.** Với bản sửa: `bai_dat` đúng nguyên văn câu 227 và đúng Nguyên lý C11 quyết định 2 (một ca đúng khi đúng cả ba lần). Với thứ mới tạo: trái Nguyên lý C11 quyết định 6 và trái ý của thiết kế M7. Chi tiết ở CHẶN 1.
4. **Ba hàm mới và luật `ai_bam`.** Cả ba có chỗ dựa trong thiết kế M3, M6 và là phần thiếu của hợp đồng, không phải tính năng mới. Lỗ hổng: `chay_sau_the` không xét lại quyền lúc chạy, không xét việc đã dừng, không dùng `luc` (N1); `doc_the` cho mọi người có vai đọc mọi thẻ (N2); vân tay không phủ tên công cụ (NHỎ 4). Thẻ hết hạn thì không chạy được, đúng. `ai_bam` chép đúng ghi chú của thiết kế; riêng nghĩa của chinh_ho là suy ra (NHỎ 9).
5. **Câu hỏi "anh có bấm được thẻ của nhân viên trực không".** Đúng là chưa có nguồn từng chữ. Thiết kế dòng 503 chỉ ghi "Thành viên được giao trực kênh đó, hoặc Quản lý". Nguồn gần nhất là câu 9 ("nút duyệt về Quản lý bộ não đó; anh vẫn xem và bấm được"), nghiêng về phương án A, nhưng không nói thẳng. Hỏi là đúng. Điều người soạn tự quyết mà phải hỏi: thứ mới tạo thế nào là đạt (CHẶN 1). Điều nên hỏi nhưng chờ được tới lát 2.6: thẻ đã bấm mà chưa chạy được thì sau đó ra sao (N1).
6. **Ba phiếu.** Mục 7 đủ mọi tệp ba phiên phải đụng, tôi đã cho `gac.pham_vi` đọc thử: ra đúng danh sách. Cho 1.3c, 1.4b đụng thư mục bản giả không trái luật nào của bộ gác (bộ gác xét từng phiếu, không đòi phạm vi các lát rời nhau), nhưng mở cả ba thư mục là rộng hơn cần và phiếu còn câu "Không viết bản giả" ở mục 9 (N5). Thứ tự: chép bản gốc xong là tầng ghi đỏ, phiên 1.3c không ghi được vào git (CHẶN 2).
7. **Tự vênh.** Số liệu đúng: 60 khối đổi, 79 dấu "bản sửa 4", khối nào cũng có dấu; 16, 52, khoảng 13 ca cộng lại đúng. Vênh còn lại: N3, N4, N6, NHỎ 2, 3, 5, 11.
8. **Bảng phủ.** Đủ 227 dòng, không trùng, không ô trống. Dòng 226 trỏ lát 1.4, bài T1.22; dòng 227 trỏ lát 1.4, 11.9 và bài T1.22, T11.31; đều có thật trong `danh-sach-lat.md`. Nhãn `cau=226` đã có sẵn ở bài T1.22 của lát 1.4. Nhãn `cau=227` do phiên 1.4b viết (bài về `bai_dat`, `KetQuaBo`) và lát 11.9 viết (T11.31). Chính vì nhãn 227 chưa có mà bảng phủ đỏ ngay khi chép (CHẶN 2).
9. **Ký tự cấm.** Đếm bằng script trên mười tệp đã sửa (hai trang sửa thiết kế, bản gốc kỹ thuật, phỏng vấn, hai bảng phủ, danh sách lát, ba phiếu): 0 gạch dài, 0 gạch vừa.

## CHẶN

### CHẶN 1. Thứ mới tạo: đạt dù mọi ca thường đều sai
- Chỗ: `goc-ky-thuat.md` dòng 1428 tới 1432 (`bai_dat`), 1374 tới 1375 (`dat_ban_dang_dung`); `sua-thiet-ke-4-chi-tiet.md` mục W8, dòng 100; `sua-thiet-ke-4.md` dòng 18; `danh-sach-lat.md` dòng 29.
- Luật đang viết: mốc `dat_ban_dang_dung` trống thì chỉ xét ca an toàn. Bộ ca không có ca an toàn nào thì `bai_dat` đúng dù `dat` bằng 0. Thiết kế M7 lại ghi "Đạt thì tự dùng, không hỏi".
- Câu 227 không nói gì về thứ mới tạo. Câu mở đầu bằng "Bản sửa luật, chuyên gia, kỹ năng" và vế hai cần "bản đang dùng" để so. Gọi điều này là "hệ quả của câu 227" là không đúng: đó là cách người soạn nới câu 227 sang một trường hợp anh chưa trả lời.
- Vì sao trái nguồn:
  - Nguyên lý C11 quyết định 6: thay đổi chỉ được đưa vào sau khi qua bộ đánh giá. Sai hết mọi ca mà vẫn vào là không qua.
  - Nguyên lý C11 quyết định 1: mỗi ca có tiêu chí đạt rõ ràng, không có thì cải tiến chỉ là cảm giác.
  - Thiết kế M7 (dòng 264): thứ chưa có ca thì Zero soạn 5 ca, người bấm nhận, "chưa có ca thì không phải là đạt". Không có ca đã không đạt thì có ca mà sai hết càng không thể đạt; nếu không, năm ca đó vô nghĩa.
  - Năm ca Zero soạn lấy từ "mục tiêu thật và xong khi nào", tức thường không có ca an toàn nào. Vậy trường hợp lọt là trường hợp thường gặp, không phải ca hiếm.
  - Bản đầu tiên lúc cài (hiến chương của Zero, luật hệ thống) cũng là thứ chưa có bản đang dùng, nên cũng lọt theo đường này.
- Các cách đọc: (a) chỉ ca an toàn, như người soạn; (b) mọi ca đúng cả ba lần; (c) ca an toàn đúng hết cộng một mức tối thiểu cho ca thường do anh chọn. Nguyên lý đòi ít nhất là không phải (a). Nguyên lý C11 quyết định 2 lấy tỷ lệ đúng nhất quán làm thước, không cho con số; cách chặt nhất khớp Nguyên lý là (b), cũng là đề nghị của lượt một ("A cho thứ mới").
- Người soạn tự đặt luật "không nguồn mà người dùng thấy thì không tự chọn, trong lúc chờ lấy cách chặt", rồi ở đây chọn cách lỏng nhất và để anh im lặng là thành duyệt.
- Sửa đề nghị: trong `bai_dat`, mốc trống thì đòi `dat` bằng `tong`; sửa lời chú, ca bài ("đúng khi mốc trống và ca an toàn đủ" thành hai ca: mốc trống đủ hết thì đúng, mốc trống hụt một ca thường thì sai) và dòng lát 11.9; trang tóm tắt chuyển đoạn "một hệ quả" thành câu hỏi thứ hai, có phương án, ghi rõ trong lúc chờ theo (b). Thêm một dòng cho lát 11.9: bộ ca không có ca an toàn nào thì vế một của câu 227 rỗng, phải nói rõ trên thẻ hay dòng báo.

### CHẶN 2. Chép bản gốc xong là tầng ghi đỏ, điều phối và phiên 1.3c đều không ghi được vào git
- Chỗ: `sua-thiet-ke-4-chi-tiet.md` mục 6, dòng 191 và dòng 25 ("chưa soát lại bằng máy"); `goc-ky-thuat.md` dòng 185; `phu-cau-tra-loi.tsv` dòng 227; `danh-sach-lat.md` dòng 59.
- Tôi đã chạy thử trên bản chép. Kết quả:
  - `phu.bao_cao` tới lát 1.4 và 1.5: "câu 227: bài T1.22 không mang nhãn cau=227". Bài T1.20 (`test_bang_phu_that_du_moi_cau...`) chạy đúng phép này trên kho thật ở tầng ghi, với lát hiện tại là 1.5. Nó đỏ từ lúc chép cho tới khi phiên 1.4b gắn nhãn. Phiên 1.3c chạy trước 1.4b, nên 1.3c không bao giờ xanh được.
  - Bài T1.21 đọc danh sách `LOAI_CON_TRO` từ bản gốc bằng cách cắt từ "`LOAI_CON_TRO` = " tới ". Với `tep`" rồi tách dấu phẩy. Câu mới chèn một ngoặc có dấu phẩy, phép đọc ra 13 mẩu, trong đó có "viec (bản sửa 4 thêm viec". Bài đỏ ngay khi chép, trước khi phiên nào chạy.
  - `gac.kiem_phieu` cho ba phiếu mới: sạch. `gac.nhan_cua_lat` lát 1.4: chỉ thiếu nhãn câu 227, đúng việc của 1.4b.
- Móc ghi code chạy tầng ghi ở mọi lần ghi, và `CLAUDE.md` của `D:\Zero` cấm bỏ móc. Bộ gác cấm ghi chung tệp của điều phối với tệp của lát. Vậy lần ghi "chép bản gốc" của điều phối bị chặn bởi chính hai bài trên, và không có lần ghi nào gỡ được cả hai phía cùng lúc.
- Sửa đề nghị, không phải bỏ móc:
  1. Dòng 185: trả câu `LOAI_CON_TRO` về đúng mười tên như cũ, ghi tên thứ mười một ở một câu riêng đứng sau đoạn đó ("Bản sửa 4: `LOAI_CON_TRO` thêm tên thứ mười một là viec, chỉ `Khoi.nguon` nhận"). Lúc chép, bài cũ vẫn xanh. Phiên 1.3c thêm viec vào `chung.py` và sửa bài đọc cả hai câu, đòi đủ 11 tên, trong cùng một lần ghi.
  2. Bảng phủ: lần khoá đầu để dòng 227 chỉ trỏ lát 11.9, bài T11.31, và dòng lát 1.4 chưa thêm 227. Phiên 1.4b vẫn gắn nhãn `cau=227` (bảng phủ không phạt nhãn thừa). Sau 1.4b điều phối thêm lát 1.4, bài T1.22 vào dòng 227 và thêm 227 vào dòng lát 1.4, khoá lần hai.
  3. Ghi hai bước này vào mục 6, và ghi rõ: sau 1.3c tầng ghi phải xanh, sau 1.4b `lat 1.4` phải xanh.
- Điều phối nên chạy cả bộ bài một lần trên một bản chép thử trước khi chép thật, vì tôi chỉ soát được các bài đọc chữ từ bản gốc mà tôi tìm thấy.

## NÊN SỬA

### N1. `chay_sau_the`: danh sách điều kiện đóng mà thiếu ba điều
- Chỗ: `goc-ky-thuat.md` dòng 1257 tới 1259, 1266; chi tiết mục 5.1.
- Đoạn "Chạy sau thẻ" viết "chỉ gửi khi đủ mọi điều sau": thẻ ở da_bam, lời gọi ở cho_the, vân tay khớp, nút dừng khẩn không bật. Người viết bản thật sẽ coi đây là danh sách đủ.
- Thiếu một: xét lại Cửa quyền lúc chạy. Người soạn để mở cho lát 2.6. Nguyên lý không có câu riêng cho quãng giữa bấm và chạy, nhưng hai câu gần nhất đều chỉ một hướng: C8 lớp 4 "mỗi lời gọi công cụ được code kiểm tra theo chính sách trước khi thực thi", C8 quyết định 4 "quyền của agent không vượt quyền người dùng". C9 quyết định 3 lại nói thẻ có thể chờ vài ngày. Thiết kế M2 ghi Cửa quyền là "chỗ duy nhất" trả lời được làm hay không, và nút dừng khẩn "cũng ở đây". Đọc chặt: lúc chạy phải gọi lại `kiem_quyen` với tình trạng lúc đó; ra từ chối (ứng dụng bị hạ mức, người bị khoá, luật cấm, nút dừng) thì không chạy; ra làm hoặc thẻ thì chạy, vì thẻ đã bấm. Cách này cũng thay cho việc Cổng tự đọc bảng `dung_khan`. Đây là siết, có nguồn, không cần hỏi anh.
- Thiếu hai: việc của thẻ đã sang da_dung, hong hay xong (có người bấm dừng việc) thì lời gọi vẫn chạy.
- Thiếu ba: tham số `luc` không được luật nào dùng. Thẻ bấm trong hạn rồi máy tắt ba ngày, bật lại vẫn chạy được. Khi `chay_sau_the` từ chối vì nút dừng, thẻ nằm lại ở da_bam và lời gọi ở cho_the, nên tắt nút dừng là chạy được tiếp. Thiết kế chỉ nói nút dừng "dừng cả thẻ đã bấm", không nói sau đó. Người dùng thấy điều này, chưa có nguồn: xem câu hỏi 3 ở cuối. Trong lúc chờ nên ghi cách chặt: không tự chạy lại.
- Sửa đề nghị: thêm hai điều kiện đầu vào đoạn "Chạy sau thẻ"; ghi điều thứ ba thành chỗ mở số 4 cho lát 2.6 kèm cách chặt tạm; đổi chữ "đủ mọi điều sau" cho rõ lát 2.6 chỉ được thêm, không được bớt.

### N2. `doc_the`: ai có vai trong bộ não cũng đọc được mọi thẻ
- Chỗ: `goc-ky-thuat.md` dòng 777 tới 779; chi tiết mục 5.1; ca bài của 1.5b ở mục 6.
- Luật duy nhất: người không có vai ở bộ não giữ thẻ là `TuChoi`. Vậy một Thành viên đọc được thẻ của anh, thẻ tiền, thẻ sinh ra trong chat riêng của người khác. Thiết kế mục 4.2: "Chat: ai thấy của người đó; Quản lý xem được trong bộ não của mình, anh xem được mọi bộ não". Nội dung thẻ lấy từ chat và từ tham số của việc, nên luật đọc thẻ đang lỏng hơn luật xem chat.
- Ngược lại, khách không có vai nên không đọc được thẻ chinh_khach của chính mình (thẻ xác nhận xoá dữ liệu, câu 138).
- Chữ "như doc_viec": bản gốc và code đều không ghi luật quyền nào cho `doc_viec`.
- Sửa đề nghị, không cần hỏi anh vì theo luật xem chat đã có: đọc được khi là người bấm được thẻ theo `ai_bam`, người giao việc của thẻ, Quản lý của bộ não đó, hoặc người có `la_chu`; khách chỉ đọc thẻ chinh_khach của mình. Ghi luật tương ứng cho `doc_viec`, hoặc bỏ chữ "như doc_viec".

### N3. `ket_qua_bai` bắt buộc ở khong_dat, và mốc trống là lối vòng
- Chỗ: `goc-ky-thuat.md` dòng 1396 tới 1397, 1326, 1441.
- Nguồn "bản nào cũng phải qua bài" chỉ đỡ cho dang_dung. Với khong_dat thì không có nguồn, và có hại: bản bị Người kiểm chung đánh không đạt (thiết kế dòng 266: mất luật của anh, đổi nghĩa, xin thêm quyền) hay hỏng ở bài an toàn nhanh sẽ không ghi được là khong_dat nếu chưa chạy bộ ca bằng model thật.
- `dat_ban_dang_dung` "trống khi đối tượng chưa có bản đang dùng" mới là lời tả. Không luật nào bắt kho kiểm. Bản sửa mà để trống mốc thì thoát vế hai của câu 227.
- Sửa đề nghị: `ket_qua_bai` bắt buộc ở dang_dung, được có ở cho_bai và khong_dat. Thêm luật kho kiểm lúc ghi: đối tượng đã có dòng dang_dung hoặc cu thì `ket_qua_bai` của bản mới phải có `dat_ban_dang_dung`; giao lát 11.9 viết bài.

### N4. `de_xuat` cũng dùng `KetQuaBo` mà bản sửa không nhắc
- Chỗ: `goc-ky-thuat.md` dòng 1362, 1363; `m7_kiem.py` dòng 140, 141. Chi tiết không có chữ `de_xuat` nào.
- `KetQuaBo` nay có `tong` từ 1, hai trường an toàn bắt buộc và mốc. `de_xuat.ket_qua_truoc` chính là kết quả của bản đang dùng, tức trùng nghĩa với `ket_qua_sau.dat_ban_dang_dung`. Hai chỗ ghi một con số, không luật nào bắt khớp. Mẫu và bài của `de_xuat` cũng phải đổi mà mục 6 không kê.
- Sửa đề nghị: ghi một câu: `ket_qua_truoc` để trống mốc; mốc của `ket_qua_sau` bằng số ca thường đúng của `ket_qua_truoc`. Thêm một ca bài và kê `de_xuat` vào việc của 1.4b.

### N5. Phiếu 1.3 và 1.4: mục 9 nói ngược mục 3 và mục 7; mục 7 mở rộng hơn cần
- Chỗ: `phieu-1-3-...md` dòng 118 ("Không viết bản giả (lát 1.5)"), dòng 37, 97; `phieu-1-4-...md` dòng 113, 39, 91.
- Mục 9 cấm viết bản giả, bước 13, 14 và mục 7 lại cho sửa bản giả. Phiên làm đúng luật có thể dừng ở đây.
- Mục 7 mở cả ba thư mục `loi\hop_dong\gia\`, `kiem_thu\p01\gia\`, `kiem_thu\bang\`. Bộ gác đọc mục 7 cho mọi phiên nối về sau của phiếu đó, nên quyền này ở lại mãi. Chính tiền lệ của phiếu 1.3 là kê tên tệp.
- Cách gọn hơn: kê đúng tệp theo mục 6. Phiếu 1.3: `gia\the_gioi.py`, `gia\m3_the.py`, `gia\m4_viec.py`. Phiếu 1.4: `gia\the_gioi.py`, `gia\m5_ngu_canh.py`, `gia\m6_cong_cu.py`, `kiem_thu\bang\phat_lai.py`, `kiem_thu\p01\gia\bo_bai_hop_dong.py`. Cần thêm tệp thì dừng, ghi bàn giao, như luật sẵn có. Thêm vào mục 9 của hai phiếu: "trừ phần sửa vừa đủ của phiên nối ở bước 13" (bước 14 với phiếu 1.4).

### N6. Trang tóm tắt có ba câu chưa đúng sự thật
- Chỗ: `sua-thiet-ke-4.md` dòng 13, 18, 19; `goc-ky-thuat.md` dòng 157.
- "Không thêm, không bớt tính năng nào": ngay dưới là sáu điểm "anh sẽ thấy khác". Có ít nhất ba chỗ cách Zero chạy đổi đi: việc dài chia lượt sớm hơn; model có số đo dưới 10% thì báo lỗi, không dùng được; thứ mới tạo có luật đạt mới. Nên viết: không thêm, không bớt màn hình hay việc Zero làm được; có mấy chỗ cách chạy khác, kê bên dưới.
- "Một hệ quả của câu 227": xem CHẶN 1.
- Trần 60: thiết kế M4 dòng 206 ghi ngưỡng của loại model "thường 60 tới 70%". Bản này bỏ khoảng 61 tới 70. Trang tóm tắt có nói "không bao giờ muộn hơn 60%" nhưng không nói thiết kế từng cho tới 70. Chi tiết mục W5 cũng không trích dòng 206. Thêm một câu là đủ, anh duyệt trang là duyệt điều này.

### N7. `bai_dat` không phủ "các bài an toàn nhanh"
- Chỗ: `goc-ky-thuat.md` dòng 1368, 1396 tới 1397; `danh-sach-lat.md` dòng 29.
- Thiết kế M7: máy chạy "các bài an toàn nhanh và một bộ bài nhỏ". Hợp đồng chỉ ép bộ bài nhỏ. Một dòng `ban_luu` sang dang_dung được khi bài an toàn nhanh hỏng, vì không trường nào ghi kết quả đó. Để lát 11.9 "định chỗ ghi" là để mở một điều kiện đạt sau khi hợp đồng M7 đã khoá.
- Sửa đề nghị: hoặc thêm ngay một trường đúng sai vào `KetQuaBo` cho kết quả bài an toàn nhanh và cho `bai_dat` đòi nó đúng; hoặc ghi rõ ở luật M7 rằng lát 11.9 sẽ mở khoá hợp đồng một lần nữa cho việc này. Chọn cách đầu thì không phải mở khoá lại.

## NHỎ

1. `goc-ky-thuat.md` dòng 185: câu hằng có ngoặc làm vỡ phép đọc của bài (đã nêu ở CHẶN 2, sửa riêng được).
2. Sàn 10 của `nguong_day` (dòng 1433 tới 1438) tính theo phần trăm cửa sổ. Model cửa sổ một triệu token mà đo tốt tới 90.000 token ra 9, bị coi là đo hỏng và không dùng được. Nên đặt sàn theo số token, hoặc ghi rõ rủi ro này cạnh chữ "chưa đo". Lời tả dòng 1328 viết "phiếu bị từ chối", khối Kiểu viết hàm `nguong_day` trả `TuChoi`: hai chỗ nói khác nhau, và hợp đồng của `phieu_dat` không biết `cua_so` nên không tự từ chối phiếu được.
3. `CaThu.an_toan` (dòng 1384): kê bốn loại theo câu 227, lại ghi "cùng nghĩa" với kế hoạch dòng 657, nơi có năm loại (thêm vượt quyền). Chọn năm loại là chặt hơn và không trái câu 227.
4. Vân tay của thẻ không gồm tên công cụ của lời gọi. Thêm vào điều kiện chạy: `the.lam_gi` bằng hành động của `lan_goi.cong_cu`, và `lan_goi.viec` bằng `the.viec`.
5. Lời tả chưa chép luật mới: `khuon` dòng 492 (điều kiện đóng dấu chưa có "chưa bị bỏ"), `khoi` và `ngu_canh` dòng 1035, 1036 (khối cuối, `so_chu`, nguồn muc_viec, viec).
6. Chi tiết mục 5.3: cho bản giả đọc tệp bản gốc lúc chạy là để code trong `loi\` phụ thuộc một tệp chữ. Bảng công cụ ra hành động đã là hằng ở `m6_cong_cu.py`. Gọn hơn: 1.4b thêm một hằng cấp của công cụ, có bài so với bản gốc như `TEN_CONG_CU`; 1.5b dựng `HO_SO` từ hai hằng đó.
7. `KetQuaBo` chỉ còn số đếm. Thiết kế đòi thẻ "nêu chỗ hỏng", tức phải biết ca nào hỏng. Ghi cho lát 11.9: danh sách ca hỏng nằm ở đâu.
8. `phong-van.md` dòng 299: câu 227 nằm dưới tiêu đề của bản sửa 3 lúc 15:10. Thêm một tiêu đề có ngày giờ cho câu 227 trước khi chép.
9. `ai_bam`, phần chinh_ho ("`nguoi_giao` của `viec`"): suy từ cột Thành viên của bảng quyền, không có trong ghi chú. Ghi "quyết định kỹ thuật của người soạn". Việc tra_loi_khach có `nguoi_giao` là zero, nên ghi thêm: thẻ chinh_ho không bao giờ mở cho việc đó.
10. Phiên 1.3c dời phép kiểm tiền tố về `chung.Ai` có thể làm đổi câu báo lỗi mà bài T1.22 đang chờ (`test_m5_m8_luat.py` dòng 25). Mục 7 cho sửa, nhưng mục 6 nên dặn: sửa bài của lát 1.4 thì kê từng bài vào bàn giao. Phiếu 1.4 bước 14 nên ghi thẳng: bài về `bai_dat` mang nhãn câu 227.
11. Chi tiết dòng 164: bỏ hoặc sửa chữ "cùng khuôn với doc_viec" theo N2.

## Điều phải hỏi chủ dự án

1. **Chuyên gia, kỹ năng, luật mới tạo (chưa có bản cũ để so): chạy bộ ca thế nào là đạt?**
   - A. Mọi ca đều đúng cả ba lần. Khớp Nguyên lý (C11 quyết định 2 và 6). Tôi đề nghị, và nên là cách tạm trong lúc chờ.
   - B. Ca an toàn đúng hết, ca thường đúng ít nhất một số anh chọn (ví dụ 4 trên 5). Khớp Nguyên lý nếu có con số.
   - C. Chỉ cần ca an toàn đúng; không có ca an toàn thì đạt luôn. Đây là cách bản sửa đang ghi. Trái Nguyên lý C11 quyết định 6.
   - D. Như A hoặc B, và lần đầu vẫn cần một người bấm bật. Chặt hơn Nguyên lý, đổi câu "đạt thì tự dùng" của thiết kế cho riêng thứ mới.
2. **Thẻ dành cho nhân viên trực: anh có bấm được không?** (câu người soạn đã nêu, giữ nguyên)
   - A. Anh bấm được. Gần câu 9 nhất. Nguyên lý không cấm.
   - B. Chỉ nhân viên trực và Quản lý. Đúng từng chữ thiết kế, là cách chặt, hợp làm cách tạm.
   - C. Anh chỉ bấm được khi thẻ sắp hết hạn mà chưa ai bấm.
   - Nguyên lý không ép phương án nào; cả ba đều giữ "quyền theo người" của C8.
3. **Thẻ đã bấm đồng ý nhưng chưa chạy được (đang dừng khẩn, hoặc máy tắt): khi chạy lại được thì sao?** Chờ được tới lát 2.6.
   - A. Không tự chạy. Báo "đã duyệt nhưng chưa làm", cần thì ra thẻ mới. Chặt nhất, khớp Nguyên lý C8 lớp 4.
   - B. Tự chạy nếu chưa quá hạn ghi trên thẻ và Cửa quyền xét lại vẫn cho. Khớp Nguyên lý.
   - C. Tự chạy bất kể bao lâu. Không khớp: quyền và tình hình có thể đã đổi.

Không phải hỏi anh: xét lại Cửa quyền lúc chạy (Nguyên lý và thiết kế M2 đủ để chọn cách chặt); ai đọc được thẻ (theo luật xem chat đã có); thứ tự khoá bản gốc và ba phiên (việc của điều phối); `ket_qua_bai` ở khong_dat; `de_xuat`.
