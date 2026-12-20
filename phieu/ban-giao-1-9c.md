---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.9c (lát 1.9, bước 13: quyền xem)

Phiên này chỉ làm bước 13 của `phieu-1-9-so-nguoi-cap-bo-nao.md`. Không làm bước 14 (1.9d), bước 15 (1.9e). Bước 13 xong đủ ba gạch. Có ba chỗ tự chọn chặt hơn chữ phiếu, kê ở mục 5 và mục 6 để điều phối xét. Móc an toàn của máy không chặn gì. Không đụng năm tệp ngoài lát của 1.9b.

## 1. Kết quả chạy thật

- `uv run dung/kiem.py ghi`: `1511 passed in 31.85s`, `Tầng ghi: xanh trong 32.5 giây (trần 60).`
- `uv run dung/kiem.py lat 1.9`: `1511 passed in 32.13s`, `Tầng lat: xanh trong 32.8 giây (trần 600).`, `Bảng phủ tới lát 1.9: 82 mục đã tới, 1110 mục chưa tới, 0 chỗ đỏ.`, `Lát 1.9: xanh (33.0 giây).`
- Thư mục bài của lát (`kiem_thu\p01\nguoi\`): `85 passed in 4.04s` (đầu phiên 81 bài, 3,58 giây). `test_xem.py` từ 10 lên 14 bài, chạy 1,2 giây.
- Bộ bài hợp đồng M1 trên bản thật, băng một ngày mẫu trên bản thật và bản giả, bài của bản giả: xanh, nằm trong 1511 bài trên. Phiên này không đụng hợp đồng, bản giả, bộ bài, băng.
- Đã thấy đỏ trước khi sửa luật: sau khi viết bài và chỉ đổi cách dựng `QuyenXem` (nhận Sổ người và hàm trả Sổ vết theo bộ não), còn giữ nguyên chỗ tin ô `cap`, `test_xem.py` ra `4 failed, 10 passed`: ba bài L2 đỏ đúng ở chỗ người kiểm nêu (`DID NOT RAISE ChuaMoNgan` trên kho thật; ngữ cảnh cũ của Quản lý đã hạ cấp vẫn mở được chat), bài về bộ não không có trong sổ đỏ. Sửa luật xong thì `14 passed`.

## 2. Đã làm theo từng gạch của bước 13

1. **`mo_xem` không tin ô `cap`, tra lại sổ, qua cổng một ngăn.**
   - `loi\nguoi\so.py` thêm đúng một hàm bên trong `SoNguoiThat._tra_lai(nguoi, viec, luc)`: người phải có trong bảng `nguoi` và `dang_dung`; gọi `_con_mo` (đúng cái cổng `theo_bo_nao` đang gọi: trên kho thật, người không có `la_chu` bị `ChuaMoNgan` khi `ngan_da_xong()` sai, có một dòng vết `tu_choi_vao`); rồi so ô `cap` của ngữ cảnh với cấp sổ ĐANG ghi cho người đó ở bộ não của ngữ cảnh (`la_chu` thật thì là `chu`, người khác lấy dòng `vai` của đúng bộ não). Lệch là `TuChoi`. Trả dòng `Nguoi` của sổ. Không đổi hàm nào khác của `so.py`, không thêm hàm công khai, bảng `DUONG` không đổi.
   - `loi\nguoi\xem.py`: `QuyenXem(so_nguoi, vet_theo_bo_nao)` nhận Sổ người thật (kiểu đúng `SoNguoiThat`) thay cho kho và Sổ vết. `mo_xem` và `dat_cho_chu_xem` đều đi qua `_can_nguoi`, hàm này gọi `_tra_lai`. Luật trong `_ly_do_tu_choi` nay dùng `ng.la_chu` và mã người của SỔ, cấp đã được `_tra_lai` giữ là khớp sổ. Bộ não chứa thứ muốn mở phải có trong bảng `bo_nao`, không thì `TuChoi` và không hỏi tới Sổ vết.
   - Bài T1.37 quét cả `QuyenXem`: bài `test_kho_that_cong_dong_quet_quyen_xem_...` ở `test_xem.py`, mang nhãn T1.37.
2. **Dòng xem ghi ở Sổ vết của bộ não chứa thứ được mở.** `QuyenXem` nhận hàm `vet_theo_bo_nao(mã bộ não)`. Thứ hàm trả về phải là `SoVetThat` trên kho loại `bo_nao` của ĐÚNG bộ não đó; trả trống, trả Sổ vết của kho hệ thống, của bộ não khác, hay một thứ chỉ có hàm `ghi` thì `TuChoi`, không mở. Hàm ném lỗi thì lỗi đi ra, không mở. Kho hệ thống không còn nhận dòng loại xem nào. Dòng `doi_cai_dat` của `dat_cho_chu_xem` vẫn ở kho hệ thống, vì cờ đó của một người, không thuộc bộ não nào (khối Kiểu M8).
3. **Luật ai mở được gì của ai không đổi.** Thứ tự và câu chữ các nhánh giữ nguyên; Quản lý không mở thứ của người có `la_chu` (câu 247), không thấy dự án, phòng Team khi không được mời (câu 70). Cả 10 bài cũ của `test_xem.py` giữ đủ khẳng định và xanh.

**Tệp sửa**: `loi\nguoi\xem.py`, `loi\nguoi\so.py`; bài `kiem_thu\p01\nguoi\conftest.py`, `test_xem.py`, `test_cong_mot_ngan.py` (một dòng). Tệp mới: chỉ bàn giao này. Đúng năm tệp dòng 1.9c của mục 7 phiếu.

## 3. Đường vượt rào nào, bài nào giữ

Mọi bài dưới đây ở `kiem_thu\p01\nguoi\test_xem.py`.

| Đường của báo cáo kiểm an toàn | Bài tái hiện | Thấy bị chặn thế nào |
|---|---|---|
| L2 ca 1: kho thật, dựng tay `NguCanhNguoi(nguoi=<mã một Thành viên>, cap="quan_ly")`, `mo_xem` chat người khác được mở, trong khi `theo_bo_nao` bị `ChuaMoNgan` | `test_L2_kho_that_ngu_canh_dung_tay_tu_khai_cap_khong_mo_duoc_chat_nguoi_khac` | `mo_xem` ném đúng `ChuaMoNgan`, thêm đúng một dòng vết `tu_choi_vao`; cùng ngữ cảnh qua `theo_bo_nao` cũng `ChuaMoNgan`; bảy thứ (chat, tệp, việc, chat của Chủ, chat bộ não hai) đều không mở, không dòng xem nào ở sổ nào |
| L2 ca 2: kho thật, người Y tự khai `cap="chu"` mở được chat người X; thêm ca lời giao việc nêu: mã người không có trong sổ tự khai `quan_ly` hay `chu` | cùng bài trên | Bảy ngữ cảnh tự khai (mã Thành viên khai quan_ly, khai chu; mã Chỉ hỏi khai quan_ly; mã Quản lý bộ não hai khai chu; mã không có trong sổ khai quan_ly, khai chu, khai chu ở bộ não hai) đều `TuChoi` với cả bảy thứ và với `dat_cho_chu_xem`; không cờ nào được đặt; Chủ thật vẫn mở được, có vết |
| L2 ca 3: kho thử, Quản lý bị hạ xuống Chỉ hỏi rồi bị khoá, ngữ cảnh cũ vẫn `mo_xem` được chat Thành viên | `test_L2_quan_ly_bi_ha_cap_roi_bi_khoa_khong_mo_duoc_bang_ngu_canh_cu` | Còn là Quản lý: mở được. Sau `dat_cap` xuống Chỉ hỏi: ngữ cảnh cũ không mở được gì; ngữ cảnh mới từ `nhan_dien` mang cấp chi_hoi, chỉ mở thứ của mình. Sau `khoa_nguoi`: cả ngữ cảnh cũ lẫn mới không mở được gì, kể cả thứ của mình, và không đặt được cờ. Cùng bài: trên kho thử (không có cổng chặn ngữ cảnh có sẵn) sáu ngữ cảnh tự khai vẫn bị từ chối nhờ tra lại sổ; Quản lý còn đúng cấp vẫn không mở chat, việc, tệp của Chủ (câu 247) |
| Ghi chú của người kiểm: cả 10 bài `test_xem.py` chỉ chạy trên kho thử với ngữ cảnh thật | `test_kho_that_cong_dong_quet_quyen_xem_nguoi_khong_phai_chu_khong_mo_xem_duoc_gi` | KHO THẬT, cổng đóng: năm người (hai Quản lý, hai Thành viên, một Chỉ hỏi) đưa ngữ cảnh đúng như sổ ghi, thử 29 thứ mỗi người (đủ 9 loại, của mình, của người khác, của Chủ, email cá nhân của mình, dự án được mời) trên cả `mo_xem` và `dat_cho_chu_xem`: lần nào cũng `ChuaMoNgan`, thêm một dòng `tu_choi_vao`, không dòng xem, không cờ. Khách không mở được. Chỉ Chủ mở được, ở mọi bộ não, và vẫn không mở việc của tôi của người khác |
| NÊN SỬA 4, phần `QuyenXem`: bài quét không quét `QuyenXem` | cùng bài trên | Tập hàm công khai của `QuyenXem` phải bằng bảng trong bài (hai hàm bị thử, một hàm chỉ đọc); hàm nào có tham số `luc` mà không nằm trong bảng bị thử là đỏ; `loi\nguoi\xem.py` không được có hàm cấp module nào |
| Điểm 9.11 trang chi tiết: vết xem nằm ở kho hệ thống | `test_dong_xem_nam_o_so_vet_cua_bo_nao_chua_thu_duoc_mo_khong_o_kho_he_thong`, và hàm giúp `_mo` dùng ở mọi bài | Mở thứ ở bộ não một thì dòng vào sổ bộ não một, ở bộ não hai thì vào sổ bộ não hai, kho hệ thống không thêm dòng nào; hàm trả sai sổ (trống, kho hệ thống, bộ não khác, vật giả) thì không mở và không ghi ở đâu; bộ não lạ hay người bị từ chối thì hàm trả sổ không được gọi, không tệp sổ nào bị tạo |

**Nói thẳng phần còn hở của L2** (đã nhận tới 1.9e, không tự đóng): ngữ cảnh dựng tay mang ĐÚNG mã và ĐÚNG cấp hiện có trong sổ của một người có quyền thì vẫn qua. Trên kho thật đó chỉ còn là mã của Chủ kèm `cap="chu"`; trên kho thử là mã của bất kỳ người nào kèm đúng cấp của họ. Bài của phiên này không khẳng định điều ngược lại. Dấu niêm của 1.9e đóng chỗ này.

**Ghi lại, không tự đóng**:
- `ThuXem` do nơi gọi điền (NÊN SỬA 9, mục 8 trang chi tiết): bên gọi dán `loai="viec"` cho một việc của tôi, hay quên cờ `ca_nhan`, thì Chủ mở được. Phiên này chỉ thêm một kiểm: bộ não của `ThuXem` phải có trong sổ. `cua_ai` vẫn không được tra có thật hay không.
- Quyền xem chưa xét `nhom.cap_thap_nhat` (NÊN SỬA 9, phần nhóm): việc của lát 8.3.
- Từ chối xem do luật (không phải do cổng) vẫn không ghi vết: lát 2.1.

## 4. Bài cũ đã đổi, từng bài và lý do

`test_xem.py` chuyển sang kho chung của tệp: đồ dùng `hai_canh` (phạm vi tệp) dựng một lần một kho thử và một kho thật cùng những người đó; `canh` nay trỏ vào kho thử chung. Không khẳng định nào bị bỏ.

1. Đồ dùng `canh`: thân chuyển sang hàm `_dung_canh(s)`, dùng được cho kho thử chung, kho thật chung và kho riêng của một bài. `QuyenXem(so.kho, so.so_vet)` thành `QuyenXem(so, vet_theo_bo_nao(s))` vì cách dựng đổi theo gạch 2 của bước.
2. Hàm giúp `_vet_xem`, `_mo`: đọc dòng xem ở Sổ vết của bộ não (trước đọc ở kho hệ thống); `_mo` thêm khẳng định dòng nằm đúng sổ của bộ não chứa thứ được mở và kho hệ thống có 0 dòng xem; nhận cả một ngữ cảnh thay cho tên. Khẳng định cũ (đúng một dòng thêm, đúng người, đúng cửa, đúng nội dung; từ chối thì không thêm dòng) giữ nguyên.
3. `test_quan_ly_va_anh_xem_duoc_va_co_ghi_vet`: danh sách người xem `[ql, anh, anh]` nay lấy từ các dòng THÊM trong bài (kho chung); `kiem_chuoi` kiểm cả hai sổ bộ não lẫn kho hệ thống (trước chỉ kho hệ thống, nơi dòng xem từng nằm).
4. `test_khong_co_duong_xem_nao_nam_ngoai_vet`: "không ghi được vết thì không mở" nay làm hỏng hàm `ghi` của Sổ vết THẬT của bộ não (vẫn đòi `RuntimeError`), vì vật giả chỉ có hàm `ghi` nay bị từ chối ngay (thêm khẳng định `TuChoi` cho ca đó). `QuyenXem(canh.so.kho, sai)` thành `QuyenXem(canh.so, sai)`; thêm ca đưa vật không phải Sổ người.
5. `test_anh_mo_duoc_noi_dung_cong_viec_o_moi_bo_nao_khong_ai_nhan_tin_bao`: `== 14` thành `== truoc + 14` (kho chung); "không ai nhận tin báo" kiểm cả ba sổ thay vì một.
6. `test_email_lich_ca_nhan_anh_chi_xem_duoc_khi_chinh_nguoi_do_bat`: tên kết nối `hop_thu_tv` thành `hop_thu_tv_<loại>` để hai ca tham số không dẫm nhau trên kho chung; `count("doi_cai_dat") >= 4` thành số thêm trong bài `>= 4`.
7. `test_viec_cua_toi_va_tri_nho_rieng_khong_ai_khac_mo_duoc`: tên kết nối theo loại, cùng lý do.
8. `test_cong_mot_ngan.py`, `test_L1_tu_so_nguoi_khong_lay_ra_duoc_ngu_canh_nao_de_mo_so_mo_xem_don_rac`: đúng một dòng, `QuyenXem(so.kho, so.so_vet)` thành `QuyenXem(so, lambda bo_nao: so.so_vet)`, vì cách dựng đổi. Điều bài đòi (`TuChoi` khi đưa thứ lấy ra từ sổ, không dòng xem nào) không đổi.
9. `conftest.py`: `dung_so` gắn thêm `da_mo` vào vật trả về; thêm hàm `vet_theo_bo_nao(s)` (mở Sổ vết thật của từng bộ não bằng ngữ cảnh của Chủ, đóng cùng đồ dùng).

Không bài nào bị xoá, bị bỏ qua hay gắn nhãn `cham`.

**Bài thêm** (4): ba bài ở mục 3 mang tên `test_L2_...` và `test_kho_that_cong_dong_quet_...`, cùng `test_dong_xem_nam_o_so_vet_cua_bo_nao_...`. Nhãn: hai bài trên kho thật mang T1.37 (câu 3, 4, 219, 220); bài hạ cấp và khoá mang T1.3 kèm câu 247; bài vết mang T1.3.

## 5. Chỗ tự chọn kỹ thuật

- **Ngữ cảnh lệch sổ bị từ chối trọn, không "tính lại theo cấp sổ".** Phiếu viết "ngữ cảnh lấy trước khi bị hạ cấp hay bị khoá thì không mở được nữa". Chọn cách chặt: ô `cap` hay `bo_nao` của ngữ cảnh không khớp sổ thì `TuChoi` với mọi thứ, kể cả thứ của chính người đó, cho tới khi nhận diện lại. Lý do: không phải đoán ngữ cảnh nói dối ở ô nào; ngữ cảnh tự khai và ngữ cảnh cũ đi chung một đường. Hệ quả người dùng thấy: người vừa bị đổi cấp giữa chừng phải qua `nhan_dien` một lần nữa (mỗi lượt vốn đã qua). Xem điểm chờ 1.
- **`QuyenXem` nhận cả đối tượng Sổ người**, không nhận kho. Phiếu chỉ nói "nhận một hàm trả Sổ vết theo mã bộ não"; để tra sổ và hỏi cổng thì cần Sổ người, và để phần tra nằm ở `so.py` (tệp phiếu cho 1.9c sửa) chứ không chép luật cổng sang `xem.py`. `xem.py` gọi hai hàm bên trong của Sổ người: `_tra_lai`, `_co_bo_nao`. Phiên 1.9d khi viết bài quét "ngoài `so.py` không ai gọi hàm ghi thẳng sổ" thì hai hàm này là hàm đọc, không nằm trong diện cấm.
- **Sổ vết của bộ não phải đúng kiểu `SoVetThat` trên kho `bo_nao` của đúng mã.** Chặt hơn chỗ khác của lát (Sổ người chỉ đòi vật có hàm `ghi`). Lý do: gạch 2 của bước đòi dòng nằm ở đúng sổ, và chỉ kiểu thật mới cho biết sổ nào. Lát sau cần cắm Sổ vết giả vào quyền xem thật thì phải nới chỗ này có chủ ý.
- **`dat_cho_chu_xem` cũng tra lại sổ và qua cổng**, dù bước 13 chỉ nêu tên `mo_xem`: bài T1.37 phải quét cả `QuyenXem`, và một hàm công khai nhận ngữ cảnh mà không qua cổng thì bài quét đỏ. Trên kho thật nay chỉ Chủ đặt được cờ này cho tới khi ngăn xong.
- Trên kho thử `_con_mo` không chặn gì (như `theo_bo_nao` hôm nay): ngữ cảnh có sẵn của người thử dùng tiếp được, phần chặn trên kho thử là việc tra lại sổ.
- Thứ tự trong `mo_xem`: khuôn của `ThuXem` trước, rồi người (sổ, cổng), rồi bộ não có thật, rồi luật, rồi mới hỏi Sổ vết. Người bị từ chối thì sổ của bộ não không bị mở.
- Tên: `_tra_lai` (Sổ người), `_vet_bo_nao` (quyền xem), `vet_theo_bo_nao`, `hai_canh`, `canh_that`, `_dung_canh`, `_nc_tay` (đồ dùng bài).

## 6. Chờ điều phối

1. **Ngữ cảnh lệch sổ: từ chối trọn hay tính lại theo sổ.** Đang từ chối trọn (mục 5). Nếu muốn người vừa bị hạ cấp vẫn mở được thứ của chính mình bằng ngữ cảnh cũ thì đổi một dòng trong `_tra_lai` (trả cấp của sổ thay vì so) và hai khẳng định trong bài hạ cấp.
2. **Ai dựng `QuyenXem` và ai mở Sổ vết của bộ não cho nó.** `mo.mo_so_bo_nao` đòi một ngữ cảnh người; bài mở bằng ngữ cảnh của Chủ. Máy chủ (lát 1.10 trở đi) cần một cách mở sổ bộ não để ghi vết xem cho lượt của Quản lý mà không mượn ngữ cảnh của Chủ: hoặc mở bằng chính ngữ cảnh của người xem (tầng kho có cho Quản lý mở sổ bộ não mình không thì phiên này chưa thử), hoặc một lối riêng như của Sổ người. Phiên này không đụng `loi\kho\`.
3. **Trên kho thật, người không phải Chủ không đặt được cờ `cho_chu_xem`** cho tới khi ngăn xong. Khớp câu 220 (chỉ Chủ dùng), ghi ra để lát 2.2 biết khi dời cờ về `muc_ung_dung`.
4. Trang Nền kỹ thuật dòng 375 còn chữ "code lát 1.9 đang ghi ở kho hệ thống, phiên nối 1.9c sửa": nay đã sửa, điều phối cập nhật chữ (phiên không được sửa `goc\`).

## 7. Để lại cho phiên sau

- **1.9d**: bài quét mọi đường ở `test_cong_mot_ngan.py` chưa đổi; phần `QuyenXem` đã có bài quét riêng ở `test_xem.py` (bảng `duong` và `chi_doc` trong bài), 1.9d gộp hay để riêng đều được. Hàm cấp module của `loi\nguoi\` ngoài `xem.py` chưa quét. Khi `tai_may` chỉ còn đúng ở cửa web: `_dung_canh` của `test_xem.py` lấy ngữ cảnh kho thử bằng `nhan_dien("telegram", tai_may(...))`, tức dựa vào tổ hợp 1.9d sẽ cấm; phải đổi cách lấy ngữ cảnh người thử ở đó (và hàm `_nc_tay` đang đặt `tai_may=True` ở cửa telegram, chỉ là ô bịa của ngữ cảnh dựng tay). Điểm chờ 1 của 1.9b (cửa khách kho thử) vẫn còn.
- **1.9e**: `mo_xem`, `dat_cho_chu_xem` kiểm dấu ở đầu `_can_nguoi` của `xem.py` (một chỗ cho cả hai), hoặc ngay trong `_tra_lai`. Hai đồ dùng bài dựng tay ngữ cảnh ở `test_xem.py` (`_nc_tay`, và ngữ cảnh kho thật trong `_dung_canh`) phải tách: ngữ cảnh "đúng như sổ ghi" trên kho thật cần được đóng dấu bằng hàm giúp để bài cổng còn thử đúng cái cổng; ngữ cảnh tự khai thì cố ý không dấu.
- **Lát 1.10 trở đi**: mỗi cơ chế giữ nội dung gọi `mo_xem` trước khi đọc và điền `ThuXem` từ dòng thật của nó, có bài giữ (dòng 9.10 trang chi tiết). `QuyenXem` cần Sổ người thật và hàm trả Sổ vết của bộ não (điểm chờ 2).
- **Lát 2.1**: từ chối xem do luật chưa ghi vết; nới quyền xem của Thành viên, Chỉ hỏi.

## 8. Số lần gọi công cụ

Khoảng 24 lần lúc ghi bàn giao này (trần 45). Dừng ở chỗ sạch: hai tầng xanh, đã ghi git.
