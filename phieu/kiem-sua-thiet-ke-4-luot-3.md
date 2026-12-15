---
type: project
created: 2026-12-15
updated: 2026-12-15
---
**Kết luận: Dùng được sau khi sửa các điểm nhỏ.** Không còn lỗi chặn. Bảy điểm nên sửa (đều là sửa chữ, không phải soạn lại), mười một điểm nhỏ. Thứ tự khoá tôi đã tự chạy: xanh.

# Kiểm độc lập bản sửa thiết kế số 4, lượt ba

Cách kiểm: đọc hết 63 khối diff của `goc-ky-thuat.md`; đọc hai trang sửa thiết kế, ba phiếu, `danh-sach-lat.md`, hai bảng phủ, câu 227 tới 230; mở Nguyên lý (C8 lớp 4, C8 quyết định 4, C11 quyết định 2 và 6), thiết kế (M3, M7, mục 4.2), kế hoạch (bài an toàn, T2.7, T2.8, T11.31); đọc code `loi\hop_dong\gia\`, `kiem_thu\p01\gia\`, `kiem_thu\bang\phat_lai.py`, `dung\gac.py`, `dung\phu.py`, `dung\kiem.py`. Chạy thử trên một bản `git clone` của `D:\Zero` ở thư mục tạm, đã xoá sau khi xong. Không ghi gì vào `D:\Zero`, `D:\Javis`.

Chỗ tôi không chắc, nói trước:
- Tôi không viết code của ba phiên nối, nên "sau mỗi phiên tầng ghi xanh được" là kết luận từ đọc code bản giả và thử phạm vi tệp, không phải từ chạy code mới.
- Hai điểm NHỎ 8 và NHỎ 9 tôi không đủ nguồn để khẳng định, ghi rõ ở đó.
- Chuỗi phạm vi Gmail vẫn chưa ai đối chiếu (người soạn đã nói).

## Trả lời tám việc được giao

1. **20 điểm của lượt hai.** 19 điểm sửa thật và đúng. NHỎ 8 (tiêu đề trong `phong-van.md`) điều phối đã dời xong, nhưng hai trang sửa thiết kế còn ghi là chưa (N5, NHỎ 10). Sửa N1 và N3 của lượt hai để lại ba kẽ mới, đều nhỏ hơn lỗi gốc: N1, N2, N3 dưới đây.
2. **Câu 228, 229, 230.**
   - 228: `bai_dat` đúng nguyên văn (mốc trống thì `dat` bằng `tong`). Rộng hơn chữ ở một chỗ: áp cho cả hiến chương, quy trình và bản đầu tiên lúc cài. Hướng chặt, có nguồn (thiết kế M7: "Hiến chương của Zero đi cùng đường này"). Còn một lối vòng: N2.
   - 229: `ai_bam` đúng nguyên văn, không rộng không hẹp.
   - 230: bốn điều kiện đúng nguyên văn. Mọi lời gọi của thẻ đều qua lại `kiem_quyen`; thẻ quá hạn, việc đã dừng, nút dừng khẩn đang bật đều không gửi. Còn một đường lỏng: Cửa quyền xét lại ra "thẻ" với đòi hỏi cao hơn thẻ đã bấm mà vẫn gửi (N1). Ba trường hợp không làm: hợp đồng chỉ trả lý do, tin báo giao lát 2.6; có hai trường hợp không làm mà không ai được báo (N3).
3. **Diff toàn bộ.** Tự đếm: 63 khối, 0 khối xoá thuần, 89 dấu "bản sửa 4" (63 chữ thường, 26 chữ hoa đầu), khối nào cũng mang dấu. Khớp số người soạn. Không khối nào đổi tính năng ngoài những điều trang tóm tắt đã kê. Bốn thứ kỹ thuật người soạn tự chọn:
   - Hai tên `the_het_han`, `viec_da_dung`: thuần kỹ thuật, không trái nguồn. Nhận.
   - `KetQuaBo.an_toan_nhanh`: có nguồn (thiết kế M7 dòng 264, kế hoạch dòng 654 tới 656), trang tóm tắt đã nói. Nhận.
   - `HAT_GIONG_CONG_CU`: thuần kỹ thuật; bản gốc dòng 1299 đã gọi cột kết nối và cấp là "hạt giống" từ bản sửa 3. Nhận.
   - `NGUONG_DAY_SAN` = 10: con số không có nguồn, người dùng thấy (model bị loại). Trang tóm tắt đã nói rõ và nói cả rủi ro, nên anh duyệt trang là duyệt điều này. Không trái nguồn. Nhận, giữ lời dặn lát 3.4 đo lại.
4. **Thứ tự khoá, tự chạy.** Xem mục "Kết quả chạy thử" ngay dưới. Xanh.
5. **Ba phiếu.** `gac.kiem_phieu` sạch cả ba. Mục 7 đủ tệp cho 1.3c, 1.4b, 1.5b (đã cho `gac.pham_vi` và `gac._trong` thử với danh sách tệp từng phiên phải đụng). Không còn câu trái nhau. Thứ tự phụ thuộc hợp đồng và bản giả: đọc code thì ba tệp (1.3c) và năm tệp (1.4b) là đủ. Thiếu một bước của điều phối: N6.
6. **Trang tóm tắt.** Đúng sự thật trừ hai câu đã cũ; thiếu hai điều người dùng sẽ thấy: N5.
7. **Bảng phủ và ký tự cấm.** `phu-cau-tra-loi.tsv`: 230 dòng, số liền 1 tới 230, không trùng, không ô trống. Dòng 227, 228: lát 11.9, bài T11.31; dòng 229: lát 2.6, T2.7; dòng 230: lát 2.6, T2.8; lát và bài đều có thật và cột câu của ba dòng lát đã có đủ. `phong-van.md`: 230 câu, số liền. Đếm bằng script trên mười tệp (hai trang sửa thiết kế, bản gốc kỹ thuật, phỏng vấn, hai bảng phủ, danh sách lát, ba phiếu): 0 ký tự U+2014, 0 ký tự U+2013.
8. **Phải hỏi anh.** Không còn điều nào chặn. Một câu nên hỏi trước lát 2.6: cuối báo cáo.

## Kết quả chạy thử thứ tự khoá

Bản chép: `git clone D:\Zero`, đặt `core.hooksPath dung/moc_git`, chạy bằng `uv run --locked --no-sync --offline` với môi trường của `D:\Zero\.venv` (chỉ đọc).

| Bước | Lệnh | Kết quả |
|---|---|---|
| Kho gốc, chưa đổi gì | `kiem.py ghi` | Xanh, 907 bài, 23 giây |
| Lần khoá một: chép năm tệp `goc\`, ba phiếu, hai trang sửa thiết kế; ghi lại `goc\van-tay.txt` | `kiem.py ghi`, `gac.py ghi` | Xanh, 907 bài; bộ gác xanh. Thử cả lúc tệp chưa add và đã add |
| Sau lần khoá một (đã ghi vào git của bản chép) | `kiem.py lat 1.3`, `lat 1.5` | Xanh cả hai, bảng phủ 0 chỗ đỏ |
| Như trên | `kiem.py lat 1.4` | Đỏ đúng 1 bài, `test_kho_that_qua_bo_gac`, vì hai dòng "lát 1.4: câu 227 chưa có bài gắn nhãn", "câu 228 chưa có bài gắn nhãn". Đúng như người soạn báo, là việc của 1.4b |
| Giả phiên 1.3c: đổi `chung.py`, `gia\m3_the.py` khi `dang-lam.md` còn ghi phiếu 1.5 | `gac.py ghi` | Đỏ: "loi/hop_dong/chung.py nằm ngoài mục 7 của phiếu 1.5" (N6) |
| Đổi `dang-lam.md` sang phiếu 1.3 rồi ghi | `gac.py ghi` | Xanh. Thêm `gia\m5_ngu_canh.py` thì đỏ đúng: ngoài ba tệp |
| Giả phiên 1.4b: gắn nhãn câu 227, 228 vào một bài T1.22 | `gac.py lat 1.4` | Xanh |
| Lần khoá hai làm sớm, khi chưa có nhãn | `kiem.py ghi` | Đỏ 1 bài, `test_bang_phu_that_du_moi_cau...`, đúng như mục 7 đã cảnh báo |
| Lần khoá hai sau khi nhãn đã vào git | `kiem.py ghi` | Xanh, 907 bài |

Điều tôi chưa thử: móc pre-commit thật (trong bản chép tôi chạy tầng ghi bằng tay rồi ghi với móc tắt, vì móc gọi `uv run --locked` có thể ghi vào `.venv`); và kho thật `D:\Zero`.

## CHẶN

Không có.

## NÊN SỬA

### N1. `chay_sau_the`: Cửa quyền xét lại ra "thẻ" chặt hơn thẻ đã bấm mà vẫn gửi
- Chỗ: `goc-ky-thuat.md` dòng 1272; `sua-thiet-ke-4-chi-tiet.md` dòng 178; `danh-sach-lat.md` dòng 23.
- Luật đang viết: "Ra lam hoặc the thì gửi, không mở thẻ thứ hai, vì thẻ đã được bấm." `QuyetDinh` mới có `ai_bam` và `phai_go_ma`. Nếu giữa lúc bấm và lúc chạy mà mức gõ mã bị hạ, hay ô của bảng quyền đổi từ "Thẻ: Quản lý" sang "Thẻ: anh", quyết định mới vẫn là the, và lời gọi vẫn chạy bằng một lần bấm nút của Quản lý. Người đã bấm bị khoá hay mất vai sau khi bấm cũng không được xét: `kiem_quyen` chạy với người của lời gọi, không phải người bấm.
- Vì sao: câu 230 "Cửa quyền xét lại vẫn cho"; "quyền đã đổi thì không làm và báo". Nguyên lý C8 quyết định 4. Đây là siết, có nguồn, không phải hỏi anh.
- Chữ sửa, thay câu "Ra lam hoặc the thì gửi, không mở thẻ thứ hai, vì thẻ đã được bấm." ở dòng 1272 bằng:
  > Ra lam thì gửi. Ra the thì chỉ gửi khi thẻ đã bấm còn đủ cho quyết định mới: `ai_bam` của quyết định mới bằng `the.ai_bam`; `phai_go_ma` của quyết định mới đúng thì `the.phai_go_ma` cũng phải đúng; và người đã bấm (`the.nguoi_bam`) lúc `luc` vẫn bấm được thẻ đó theo luật `ai_bam` của M3 (chưa bị khoá, còn vai). Đủ thì gửi, không mở thẻ thứ hai. Thiếu một điều là quyền đã đổi: không gửi, lời gọi sang bi_chan, lý do cua_quyen.
- Chép cùng ý vào dòng 178 của chi tiết và dòng lát 2.6. Thêm một ca cho 1.5b: thẻ bấm nút, tới lúc chạy quyết định mới đòi gõ mã thì bi_chan lý do cua_quyen.

### N2. Câu 228 còn một lối vòng: ghi mốc bằng 0 cho thứ mới tạo
- Chỗ: `goc-ky-thuat.md` dòng 1390 tới 1392, 1373 tới 1377, 1461; `danh-sach-lat.md` dòng 29.
- Lượt hai đã chặn chiều "bản sửa để trống mốc". Chiều ngược chưa chặn: thứ mới tạo mà `ket_qua_bai` có `dat_ban_dang_dung` bằng 0 thì `bai_dat` đi vế câu 227, đúng ngay khi ca an toàn đủ, dù mọi ca thường sai. Lời chú viết "trống khi và chỉ khi", nhưng luật kho chỉ nói một chiều.
- `de_xuat` còn đẩy về đúng lối đó: `ket_qua_truoc` bắt buộc và mốc của `ket_qua_sau` bắt buộc, nên một đề xuất tạo thứ mới (thiết kế dòng 240: kỹ năng, vai chuyên gia, quy trình được học đều là đề xuất) không ghi được cách nào khác ngoài mốc 0.
- Chữ sửa:
  - Dòng 1392, sau câu "đối tượng đã có dòng dang_dung hoặc cu mà để trống mốc là TuChoi", thêm: "và ngược lại, đối tượng chưa từng có dòng dang_dung hay cu mà `ket_qua_bai` có mốc cũng là TuChoi."
  - Dòng 1461, sau "để bản sửa không thoát vế hai của câu 227 bằng cách để trống mốc", thêm: "; đối tượng chưa từng có dòng dang_dung hay cu thì mốc phải trống, để thứ mới tạo không thoát câu 228 bằng một mốc bằng 0".
  - Dòng 1373, thêm vào lời chú `de_xuat`: "`de_xuat` chỉ dùng cho đối tượng đã có bản đang dùng. Đề xuất tạo một thứ mới không ghi dòng `de_xuat`: bản mới vào thẳng `ban_luu` ở cho_bai và theo câu 228."
  - Dòng lát 11.9: "viết bài cho luật này" đổi thành "viết bài cho cả hai chiều của luật này".
- Nếu điều phối muốn `de_xuat` dùng được cho thứ mới thì phải đổi `ket_qua_truoc` thành được trống; đó là đổi kiểu, nên làm ngay trong 1.4b, đừng để lát 11.9 mở khoá.

### N3. Hai trường hợp "đã duyệt mà không làm" không ai được báo
- Chỗ: `goc-ky-thuat.md` dòng 1269, 1274; `danh-sach-lat.md` dòng 23.
- Một: thẻ đã ở da_bam, lời gọi còn ở cho_the, nhưng vân tay tính lại lệch, hoặc `the.lam_gi` khác hành động của công cụ (bảng công cụ ra hành động đổi sau một lần cập nhật). Dòng 1269 xếp vào "sai khuôn là TuChoi, không gửi gì, không đổi gì". Người đã bấm đồng ý, không có gì chạy, không có tin báo, lời gọi nằm ở cho_the mãi.
- Hai: thẻ bấm lúc nút dừng khẩn đang bật, nút bật quá hạn của thẻ. `quet_han` chỉ quét thẻ ở cho. Không ai gọi lại `chay_sau_the` cho tới khi nút tắt, nên suốt thời gian đó không có tin "đã duyệt nhưng chưa làm".
- Vì sao: câu 230 "không làm và báo"; câu 51 "báo rõ là chưa làm".
- Chữ sửa:
  - Dòng 1269, thêm cuối: "Riêng khi thẻ đã ở da_bam và lời gọi còn ở cho_the mà một trong ba điều sau lệch (`lan_goi.viec`, `the.lam_gi`, vân tay) thì không phải TuChoi: lời gọi sang bi_chan, lý do cua_quyen, và báo như ba trường hợp dưới."
  - Dòng 1274, đổi "Ba trường hợp không làm (the_het_han, viec_da_dung, cua_quyen)" thành "Mọi trường hợp lời gọi của một thẻ đã bấm sang bi_chan (the_het_han, viec_da_dung, cua_quyen, kể cả lệch vân tay ở trên)".
  - Dòng lát 2.6, thêm: "Nhịp đồng hồ gọi `quet_han` cũng gọi `chay_sau_the` cho thẻ da_bam còn lời gọi ở cho_the đã tới hạn, để tin báo không phải chờ nút dừng khẩn tắt. Bài: việc đã dừng thì không chạy và có tin báo; Cửa quyền xét lại từ chối thì không chạy và có tin báo; thẻ đã bấm, vân tay lệch thì không chạy và có tin báo."

### N4. Thẻ không có `lan_goi`: ba điều của câu 230 mới chỉ là chữ, và chỉ lát 2.6 được dặn
- Chỗ: `goc-ky-thuat.md` dòng 1275; `danh-sach-lat.md` dòng 23.
- Thẻ mang `yeu_cau` (tạo link chia sẻ, cấp khoá cho AI ngoài, xuất cả bộ não), thẻ mời người, sửa luật, xin ngoại lệ không đi qua `chay_sau_the`. Đây lại là nhóm đưa dữ liệu ra ngoài. Luật M3 chỉ ghi "bấm xong code chạy đúng `tham_so`". Dòng 1275 dặn "lát làm từng loại thẻ đó viết bài", nhưng khối ghi chú của `danh-sach-lat.md` chỉ chép câu này cho lát 2.6, là lát không làm các thẻ đó.
- Chữ sửa, thêm một dòng vào khối "Ghi chú cho phiếu của lát sau":
  > - Mọi lát làm tiếp một thẻ không có `lan_goi` sau khi bấm (thẻ mang `yeu_cau` ở các lát của trang web như 10.9; thẻ moi_nguoi, nho_chung, cai_tien, sua_luat, xin_ngoai_le ở lát của chúng): trước khi làm phải xét đúng ba điều của câu 230: `luc` nhỏ hơn `the.han`; việc của thẻ, nếu có, chưa ở xong, hong, da_dung; gọi lại `kiem_quyen` với tình trạng lúc đó, dừng khẩn thì chờ. Không đủ thì không làm và báo người đã bấm. Mỗi lát viết ít nhất một bài: bấm trong hạn, máy tắt quá hạn rồi bật lại thì không làm và có tin báo.
- Điều phối kê đúng mã lát khi sinh phiếu; tôi chỉ soát được lát 10.9.

### N5. Trang tóm tắt: hai câu đã cũ, hai điều anh sẽ thấy mà chưa nói
- Chỗ: `sua-thiet-ke-4.md` dòng 11, 19, 21, 52, 60, 61.
- Dòng 11 "Còn một điểm người soạn không được phép tự sửa, ghi ở cuối trang" và dòng 60 "Câu 227 trong tệp phỏng vấn còn nằm dưới tiêu đề của bản sửa 3": không còn đúng. `phong-van.md` dòng 299 đã có tiêu đề "Bản sửa thiết kế số 4" đứng trước câu 227. Bỏ cả hai câu.
- Dòng 19, câu "Bản đầu tiên lúc cài Zero cũng theo luật này" giấu hệ quả. Thay bằng: "Bản đầu tiên lúc cài Zero cũng theo luật này: Zero mới cài chưa có hiến chương và luật đang dùng cho tới khi anh bấm nhận 5 ca thử và model thật làm đúng cả 5 ca, mỗi ca ba lần. Trượt một ca thì chưa dùng được, anh nhận thẻ nêu chỗ hỏng, sửa rồi chạy lại. Thứ mới tạo không có bản cũ để chạy tạm."
- Thiếu một dòng ở mục "Những chỗ khác cách chạy đổi đi" (xem N7): "**Thẻ dành cho chính một người.** Thẻ ghi 'chính họ' trong bảng quyền thì chỉ đúng người đó bấm được, anh và Quản lý không bấm thay. Đây là cách đọc chặt của người soạn, thiết kế chưa nói rõ; hiện chỉ mình anh dùng Zero nên chưa thấy khác, sẽ hỏi anh trước khi mở cho người khác."
- Dòng 21: "báo anh" đổi thành "báo người đã bấm thẻ" (bản gốc dòng 1274 ghi vậy; người bấm có thể là Quản lý hay nhân viên trực). Thêm nửa câu: "Zero xét lại quyền ngay trước khi làm với mọi thẻ, kể cả thẻ vừa bấm xong."
- Dòng 52: sửa thành "Đã chạy thử hai lần trên bản chép, lần sau trên một bản chép đủ git: chép xong và ghi vân tay thì cả 907 bài xanh."
- Dòng 61: sửa theo kết quả lượt ba này.
- Người không rành kỹ thuật đọc được. Ba chữ nên đổi cho dễ: "bản giả" đã có chú, giữ; "`cac_muc`" bỏ tên, viết "một ô bị trùng tên đã được đổi tên"; "tin từ webhook" viết "tin báo sự kiện từ ứng dụng ngoài".

### N6. Thứ tự khoá thiếu bước đổi `phieu\dang-lam.md`, và thiếu một tệp phải chép
- Chỗ: `sua-thiet-ke-4-chi-tiet.md` dòng 265, 273, 275, 281; dòng 212.
- `D:\Zero\phieu\dang-lam.md` đang ghi phiếu 1.5. Tầng ghi xét phạm vi theo phiếu ghi ở đó, đọc bản đã ghi vào git. Tôi đã thử: phiên 1.3c đổi `chung.py` là đỏ ngay ("nằm ngoài mục 7 của phiếu 1.5"). Sổ tiến độ (15/12 14:10) có luật này, nhưng mục 7 không nhắc, mà mục 7 tự nhận là kê đủ thứ tự.
- Bản gốc dòng 157 trỏ người đọc tới `sua-thiet-ke-4.md` mục "Anh sẽ thấy khác gì", nhưng dòng 265 chỉ chép trang chi tiết.
- Chữ sửa:
  - Dòng 265: "chép tệp này và ba phiếu" đổi thành "chép tệp này, `sua-thiet-ke-4.md` và ba phiếu". Thêm cuối đoạn: "Trong cùng lần ghi, hoặc lần ghi riêng ngay sau: `phieu\dang-lam.md` ghi tên phiếu 1.3."
  - Dòng 273, thêm: "Trước phiên 1.4b điều phối ghi `dang-lam.md` sang phiếu 1.4, một lần ghi riêng."
  - Dòng 281, thêm: "Trước phiên 1.5b điều phối ghi `dang-lam.md` sang phiếu 1.5."
  - Thêm một câu chung: "Lời ghi của phiên nối bắt đầu bằng `1.3:`, `1.4:`, `1.5:` (không phải `1.3c:`), vì tầng lat chỉ soát phạm vi của lần ghi có lời bắt đầu đúng bằng mã lát."

### N7. Thẻ chinh_ho "không ai bấm thay": nguồn trích sai, và là điều người dùng thấy
- Chỗ: `goc-ky-thuat.md` dòng 798; `sua-thiet-ke-4-chi-tiet.md` dòng 206.
- Chi tiết dòng 206 trích thiết kế M4 "anh không bấm thay được". Câu đó ở thiết kế dòng 224, nói về việc đồng ý cho dùng gói đăng nhập của chị Nhi, anh Cường, không nói về thẻ "chính họ". Bảng quyền chỉ có ô "Thẻ: chính họ"; ghi chú dưới bảng chỉ nói về "Thẻ: Quản lý" và "Thẻ: anh". Vậy "anh và Quản lý không bấm được thẻ chính họ" là cách đọc chặt, không có nguồn từng chữ.
- Giữ cách chặt là đúng luật của người soạn. Nhưng phải ghi đúng tên: sửa dòng 206 của chi tiết, bỏ "(thiết kế M4: 'anh không bấm thay được')", thay bằng "(cách đọc chặt của ô 'Thẻ: chính họ' ở bảng quyền; không có nguồn từng chữ, hỏi anh trước khi mở Zero cho người khác)". Thêm đúng nửa câu đó vào dòng 798 của bản gốc, sau "không ai bấm thay", và vào dòng lát 2.6.
- Câu hỏi cho anh ở cuối báo cáo, chờ được.

## NHỎ

1. `goc-ky-thuat.md` dòng 1273: đoạn "Gọi lần nữa cho cùng thẻ" kê xong, dang_gui, chua_ro, bi_chan, thiếu hong. Thêm: "hong thì trả kết quả cũ, không gửi lại; thử lại là một lời gọi mới qua `goi`, lại qua Cửa quyền".
2. `sua-thiet-ke-4-chi-tiet.md` dòng 231: "`kiem_thu\bang\phat_lai.py` và `kiem_thu\p01\gia\bo_bai_hop_dong.py` (chỗ gọi chữ ký cũ)". Tôi tìm trong code: chỉ `phat_lai.py` dòng 68 gọi `chay_sau_the`. `bo_bai_hop_dong.py` không gọi. Giữ tệp đó trong mục 7 cũng được (ca M5 dựng ngữ cảnh không có tin có thể phải sửa), nhưng sửa chữ: "`phat_lai.py` (chỗ gọi chữ ký cũ) và `bo_bai_hop_dong.py` (ca nào vỡ vì luật khối cuối)".
3. Chi tiết mục 5.3, dòng 197: chỉ dặn đổi luật gõ mã. Cửa quyền giả còn một luật nữa dựa vào cấp: khách thì "R2 ra thẻ nhân viên trực, còn lại từ chối". Khi `zalo_gui_tin`, `gmail_gui` thành R3, luật đó cũng đổi kết quả. Thêm một câu: "luật của khách cũng đổi sang xét dòng bảng quyền". Tôi không chắc băng có sự kiện nào rơi vào đây.
4. `phu-nguyen-ly.tsv` dòng 73 (C10.1): thêm lát 1.4 mà cột bài không có bài nào của lát 1.4, nên bảng phủ không soát gì cho lát này. Thêm T1.22 vào cột bài. Đọc code thì xanh, vì bốn bài T1.22 đã mang nhãn C10.1; tôi chưa chạy lại với thay đổi này.
5. Phiếu 1.3 và 1.4, mục 7 phần "Được đọc": phiên nối phải đọc bản giả và bài của bản giả mới biết sửa "vừa đủ". Thêm một dòng vào mỗi phiếu: "`loi\hop_dong\gia\`, `kiem_thu\p01\gia\`, `kiem_thu\bang\` (chỉ đọc, phiên nối)".
6. `sua-thiet-ke-4.md` dòng 18: kê bốn loại ca an toàn, bản gốc dùng năm (thêm vượt quyền, theo kế hoạch dòng 657). Thêm "vượt quyền".
7. `sua-thiet-ke-4.md` dòng 30 (nhóm Zalo cá nhân): so với thiết kế anh đã duyệt thì không có gì khác, chỉ là sửa lỗi của bản nháp. Dời xuống mục "Những điểm anh không thấy khác gì".
8. `goc-ky-thuat.md` dòng 799, không chắc: Quản lý đọc được mọi thẻ trong bộ não. Thẻ sinh từ việc của tôi hay trí nhớ riêng của một Thành viên (câu 52, 66: chỉ chính người đó) thì nội dung riêng lộ cho Quản lý qua `doc_the`. Tôi không tìm ra ô nào của bảng quyền chắc chắn sinh thẻ loại này. Cách chặt, thêm một câu: "Thẻ có `lam_gi` là nho_rieng, viec_cua_toi, lich_hen_rieng thì chỉ người bấm được thẻ đó đọc."
9. `goc-ky-thuat.md` dòng 1272, không chắc: ngữ cảnh người "dựng lại như lượt không có người ngồi trước màn hình" nghĩa là `tai_may` luôn sai, kể cả lần gọi ngay sau khi anh bấm tại máy. Nếu bảng quyền thật có ô nào xét `NguCanhNguoi.tai_may` thì thẻ vừa bấm sẽ bị chặn oan. Đề nghị viết rõ: "cua, phien như lúc mở thẻ; `tai_may` đúng chỉ khi phiên đó còn mở lúc `luc`".
10. `sua-thiet-ke-4-chi-tiet.md` dòng 322, 335: ghi NHỎ 8 "CHƯA XỬ". Đã xử, sửa lại. Dòng 263: thêm kết quả lượt ba (bảng ở trên) cạnh con số 904 xanh, 3 đỏ.
11. `danh-sach-lat.md` dòng 25 (lát 4.1): lát 4.1 phải chạy bộ ca bằng model thật, trong khi máy chạy bộ ca là việc của lát 11.9. Thêm một câu cho rõ thứ tự: "lát này viết phần chạy ca tối thiểu cho lần gieo đầu, hoặc để dòng đầu ở cho_bai và Zero chưa bật cho tới khi lát 11.9 xong; điều phối chọn khi viết phiếu 4.1".

## Điều nên hỏi chủ dự án

Không còn câu nào chặn việc khoá hay ba phiên nối. Một câu nên hỏi trước lát 2.6, tức trước khi mở Zero cho người ngoài anh:

**Thẻ ghi "chính họ" (ví dụ Zero tự nghĩ ra việc lặp cho một Thành viên, hỏi chính người đó): anh và Quản lý có bấm thay được không?**
- A. Không ai bấm thay, kể cả anh. Đúng từng chữ bảng quyền, là cách bản sửa đang ghi. Khớp Nguyên lý.
- B. Anh bấm được, Quản lý thì không. Gần câu 229. Khớp Nguyên lý.
- C. Quản lý và anh đều bấm được. Gần câu 9. Khớp Nguyên lý, nhưng lỏng nhất.
- Trong lúc chờ giữ A.

Không phải hỏi anh, vì đã đủ nguồn để chọn cách chặt: N1 (câu 230, Nguyên lý C8), N2 (câu 228), N3 (câu 230, câu 51), N4 (câu 230). Hệ quả lúc cài của câu 228 không phải câu hỏi mới, chỉ cần nói rõ trên trang tóm tắt (N5) để anh duyệt khi đã biết.
