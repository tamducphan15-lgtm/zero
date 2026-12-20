---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.8d (lát 1.8, bước 7: bảng và mốc)

Phiên này chỉ làm bước 7 của `phieu-1-8-so-vet-va-che-khoa.md`. Không làm bước 8 (1.8e, hàm che). Không đổi vân tay của dòng vết, không đổi hợp đồng M8, không đụng `loi\nguoi\so.py`, không đụng tệp nào của lát 1.6.

**Điều phải đọc trước: MỘT PHẦN CỦA BƯỚC 7 CHƯA XONG.** Hai tệp `loi\kho\doi\he_thong\0003_moc_dau.sql`, `loi\kho\doi\bo_nao\0003_moc_dau.sql` CHƯA nằm trong kho code. Lý do ở mục "Dừng ở bước 0003". Hệ quả: đường L6 ca 1 (xoá hết dòng và cả mốc mà sổ báo lành) đã bị chặn trong code và có bài, nhưng luật đó chỉ bật ở kho đã qua bước 0003; kho hôm nay dừng ở khuôn 2 nên trên kho hôm nay đường đó CÒN HỞ.

## Kết quả chạy thật

- `uv run dung/kiem.py ghi`: `1475 passed in 32.19s`, `Tầng ghi: xanh trong 32.9 giây (trần 60).`
- `uv run dung/kiem.py lat 1.8`: `Bảng phủ tới lát 1.8: 53 mục đã tới, 1139 mục chưa tới, 0 chỗ đỏ.` và `Lát 1.8: xanh (32.9 giây).`
- Bộ bài hợp đồng M8 trên bản thật, băng một ngày mẫu trên bản thật, bài lát 1.6, 1.7, 1.9: xanh.
- Đã thấy đỏ trước khi sửa code: viết bài và lớp bọc xong, chưa đụng `so.py`, thư mục `kiem_thu\p01\vet` có 9 ca đỏ (mọi bài mới trừ bài "chờ bước 0003"), 126 ca xanh; sửa code xong thì 135 ca xanh.

## Dừng ở bước 0003 (chờ điều phối)

- Bài của lát 1.6 `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py::test_kho_moi_o_khuon_moi_nhat_co_du_bang_cua_loai_kho_do` mở một kho mới ở khuôn MỚI NHẤT rồi đòi `SELECT count(*) FROM vet_moc` bằng 0 (dòng 74, lời chú "dòng mốc đầu là việc của bước 0003"). Bước 0003 ghi đúng một dòng vào bảng đó, nên hai tệp vào là bài này đỏ.
- Đã chạy thật: đặt tạm hai tệp 0003 vào `loi\kho\doi\`, chạy cả bộ bài nhanh: đỏ đúng 2 ca, `...co_du_bang_cua_loai_kho_do[he_thong]` và `[bo_nao]`. Bài `khuon_0002_mong_doi.json` (`test_bang_cua_buoc_0002_dung_khuon_da_chot`) KHÔNG đỏ, bài lát 1.7, 1.9 không đỏ. (Lần chạy đó có thêm một ca đỏ `test_kiem.py::test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay`; ca này xanh ở cả hai lần `kiem.py ghi` sau đó, không liên quan tới bước 0003, có lẽ do chạy `pytest` thẳng lâu 91 giây.) Sau đó đã gỡ hai tệp khỏi kho code.
- Theo lời giao việc: dừng phần đó, không sửa tệp của lát 1.6.
- Hai tệp đã soạn sẵn, mỗi dòng không quá 120 chữ, để ngoài kho: `C:\Users\Admin\AppData\Local\Temp\claude\s\078746902939\scratchpad\1-8d\he_thong\0003_moc_dau.sql` và `C:\Users\Admin\AppData\Local\Temp\claude\s\078746902939\scratchpad\1-8d\bo_nao\0003_moc_dau.sql`. Thư mục nháp có thể bị dọn; cùng chữ đó nằm trong hằng `BUOC_0003` của `kiem_thu\p01\vet\conftest.py` (chỉ khác dòng chú đầu nêu tên loại kho).
- Việc điều phối cần làm để đóng: (1) cho sửa dòng 74 của bài lát 1.6 (ví dụ: kho mới có đúng một dòng mốc số 0 khi đã có bước 0003); (2) chép hai tệp 0003 vào `loi\kho\doi\`. Không cần sửa `so.py`: luật "mất mốc là hỏng" bật theo số khuôn của kho (hằng `KHUON_CO_MOC_DAU = 3`). Không cần sửa bài lát 1.8: đồ dùng `khuon_0003` thấy tệp thật thì dùng tệp thật, và bài `test_cho_buoc_0003_...` tự chuyển sang đòi sổ không lành.

## Đã làm theo từng gạch của bước 7

Tệp code: `loi\vet\so.py`. Tệp bài: `kiem_thu\p01\vet\conftest.py`, `test_so_vet_that.py`, `test_rut_gon_vet.py`, `test_che_khoa.py`; `kiem_thu\p01\nguoi\conftest.py`, `test_xem.py`, `test_cong_mot_ngan.py`.

1. **Bỏ tự tạo bảng**: xong. Hằng `_KHUON` và mọi chữ lệnh tạo bảng đã ra khỏi `so.py`. Lúc dựng, `SoVetThat` chỉ đọc thử ba bảng; kho thiếu bảng (ví dụ ngăn riêng) thì `LoiVet`, không bảng nào được tạo.
2. **Bước đổi khuôn 0003**: soạn xong, CHƯA đặt vào kho code (mục trên). Nội dung: một lệnh ghi dòng mốc `(so_dong 0, thu_tu_cuoi 0, van_tay_cuoi rỗng, chu_ky trống, so_da_xoa 0)`, chỉ khi bảng `vet` trống và chưa có dòng mốc.
3. **Luật mốc**: xong trong code, bật theo khuôn của kho.
   - Kho ở khuôn từ 3: mất dòng mốc là sổ hỏng, kể cả khi không còn dòng vết nào; `kiem_so` không lành, `kiem_chuoi` báo `SoVetHong`, `ghi` từ chối. Kho ở khuôn 2: sổ rỗng không mốc vẫn là sổ mới (như trước), vì chưa có mốc lúc tạo.
   - Mốc số 0 chỉ khớp sổ không có dòng nào và ngược lại (sổ có dòng mà mốc là số 0, sổ rỗng mà mốc nói có dòng: hỏng). Mốc số 0 không ký; sổ có hàm ký vẫn nhận mốc số 0 không ký; mốc đã có dòng mà không ký thì sổ có hàm ký không nhận.
4. **`so_da_xoa`**: xong. `xoa_chu` và `rut_gon` tăng số này trong cùng giao dịch với lệnh bỏ chữ (dòng đã bỏ chữ không đếm hai lần; chạy thử không tăng). `kiem_so` đếm dòng đang mang dấu đã xoá và so với mốc; lệch là sổ hỏng. Chữ ký của mốc nay là trên chuỗi `vet_moc:<số dòng>:<thứ tự cuối>:<vân tay cuối>:<số dòng đã bỏ chữ>`.
5. **Sổ đã ký thì từ chối mở không ký (K23)**: xong. Dòng mốc đã mang chữ ký mà `SoVetThat` dựng không có `ky` thì `TuChoi`. Thêm: kết nối không ký đã mở từ trước khi sổ được ký thì `ghi` báo `SoVetHong`, `kiem_so` không lành (không ghi đè được mốc không ký lên sổ đã ký). `loi\nguoi\so.py` dựng `SoVetThat` không có `ky` trên kho hệ thống: sổ đó chưa từng ký nên bài lát 1.9 xanh.
6. **Che ô `ban_model`**: xong. `ghi` cho `ban_model` qua `che` trước khi dựng dòng, vân tay tính trên giá trị đã che.
7. **Dồn WAL**: xong. `_don_byte` gọi `don_wal` của `loi\kho\mo.py`; `so.py` không còn lệnh dồn tự viết. Chưa dồn được (`ChuaDonDuoc`) thì thuộc tính chỉ đọc `cho_don_wal` là đúng, và lần `ghi`, `xoa_chu`, `rut_gon` sau dồn lại.
8. **Bỏ `dong`, `tin_bao`**: xong. `SoVetThat` không còn hai thuộc tính đó; đường đọc vết còn lại là `vi_sao`.

## Đường vượt rào của báo cáo an toàn: bài nào cho đường nào

| Đường (báo cáo) | Bài tái hiện rồi thấy bị chặn | Tình trạng |
|---|---|---|
| L6 ca 1: xoá hết dòng `vet` và cả dòng `vet_moc`, sổ báo lành, `ghi` nhận dòng mới | `test_so_vet_that.py::test_l6_xoa_het_dong_va_ca_dong_moc_thi_so_khong_lanh_va_ghi_tu_choi` (kết nối đang mở và kết nối mở lại; thêm ca chỉ mất mốc, sổ có dòng mà mốc số 0, sổ rỗng mà mốc nói có dòng) | Chặn ở kho khuôn 3. Bài chạy trên bộ tệp đổi khuôn tạm có bước 0003. Kho khuôn 2 hôm nay CÒN HỞ: `test_cho_buoc_0003_kho_chua_co_buoc_0003_thi_mat_ca_dong_lan_moc_con_bao_lanh` ghi lại đúng điều đó |
| L6 ca 2: cắt đuôi rồi sửa mốc cho khớp, mốc không ký; và mở sổ đã ký mà không đưa hàm ký | `test_so_vet_that.py::test_l6_so_da_ky_thi_khong_mo_duoc_khong_ky_va_cat_duoi_roi_sua_moc_khong_ky_bi_bat` | Chặn với sổ đã ký. Sổ chưa từng ký (kho hệ thống hôm nay) thì cắt đuôi rồi sửa mốc vẫn lọt, như bản gốc M8 nói thẳng, chờ hàm ký ở lát 1.10 |
| L6 ca 4: `UPDATE vet SET noi_dung_da_che='', da_xoa=1` lên dòng `doi_quyen`, không có dòng xoa | `test_rut_gon_vet.py::test_l6_moc_giu_so_dong_da_bo_chu_bo_chu_len_khong_qua_so_vet_thi_so_hong` (hai ca: không ký, có ký) | Chặn. Sửa luôn `so_da_xoa` của mốc cho khớp: có ký thì lộ; chưa ký thì lọt (bài khẳng định cả điều này, bản gốc M8 điểm 3 đã nói) |
| L7, phần Sổ vết: `ghi` không che ô `ban_model`, khoá nằm nguyên trong sổ | `test_che_khoa.py::test_l7_o_ban_model_cung_duoc_che_truoc_khi_ghi` (bốn khoá giả ở ô `ban_model`; soát cả từng byte của tệp; năm tên model thật không bị đụng) | Chặn |
| NÊN SỬA 8, phần còn lại: `dong`, `tin_bao` là đường xem không vết | `test_so_vet_that.py::test_so_vet_that_khong_con_duong_doc_ca_so_khong_xet_nguoi` (đúng lời gọi cũ ra `AttributeError`; danh sách tên công khai của lớp được khoá) | Chặn |
| L6 ca 3: đặt lại mốc cũ đã ký. Và: xoá trắng rồi đặt mốc về số 0 | `test_so_vet_that.py::test_ho_da_nhan_cho_1_8f_dat_lai_moc_cu_da_ky_va_xoa_trang_roi_dat_moc_ve_so_0_van_lot` | CÒN HỞ, đã nhận, chờ 1.8f. Bài không giữ rào, chỉ ghi lại hành vi hôm nay (hai dòng `is True`); phiên 1.8f đóng thì đổi hai dòng đó |

Các đường của 1.8c (L6 ca 5, 6; `vi_sao`) không đổi, bài của 1.8c còn xanh.

## Bài thêm

- `test_so_vet_that.py`: `test_loi_vet_khong_con_lenh_tao_bang_bang_do_buoc_doi_khuon_tao`, `test_so_vet_that_khong_con_duong_doc_ca_so_khong_xet_nguoi`, `test_l6_xoa_het_dong_va_ca_dong_moc_thi_so_khong_lanh_va_ghi_tu_choi`, `test_cho_buoc_0003_kho_chua_co_buoc_0003_thi_mat_ca_dong_lan_moc_con_bao_lanh`, `test_l6_so_da_ky_thi_khong_mo_duoc_khong_ky_va_cat_duoi_roi_sua_moc_khong_ky_bi_bat`, `test_ho_da_nhan_cho_1_8f_dat_lai_moc_cu_da_ky_va_xoa_trang_roi_dat_moc_ve_so_0_van_lot`.
- `test_rut_gon_vet.py`: `test_l6_moc_giu_so_dong_da_bo_chu_bo_chu_len_khong_qua_so_vet_thi_so_hong` (2 ca), `test_bo_chu_xong_thi_don_wal_chu_cu_khong_con_trong_tep_nao_ke_ca_dong_dai_tran_trang`.
- `test_che_khoa.py`: `test_l7_o_ban_model_cung_duoc_che_truoc_khi_ghi`.
- Nhãn: bài mốc là T1.6 (mã 33.57, 33.58, câu 18, 48, C10.1); bài `so_da_xoa` và bài dồn WAL là T1.32; bài `ban_model` là T1.7. Bảng mục 5 trang chi tiết không giao nhãn câu mới cho phiên này.

## Bài cũ đã đổi, từng bài và lý do

Không bài nào bị bỏ hay làm yếu; không lời khẳng định nào của bài cũ bị đổi.

1. `kiem_thu\p01\vet\conftest.py`: `mo_so` và `tao_the_gioi_that` dựng Sổ vết bằng `lop_so_bai()`, một lớp của bài kế thừa `SoVetThat` và cấp lại `dong`, `tin_bao` bằng cách đọc bảng qua kết nối của kho. Lý do: bản thật bỏ hai thuộc tính; thế giới giả (`van_tay_so`), băng một ngày mẫu và rất nhiều bài lát 1.8 đọc chúng. Thêm đồ dùng `doc_vet`, `doc_tin_bao`, `doc_moc`, `lam_rong`, `khuon_0003`, hằng `BUOC_0003`, `TEP_0003`.
2. `test_so_vet_that.py::test_vi_sao_chi_cap_chu_doc_duoc_va_moi_lan_tra_vet_deu_ghi_dong_vet_xem`: đoạn kho hệ thống dựng sổ bằng `lop_so_bai()` thay cho `SoVetThat`, vì đoạn đó đọc `he_thong.dong`. Điều bài đòi không đổi.
3. `kiem_thu\p01\nguoi\conftest.py`: thêm hai hàm `doc_vet`, `doc_tin_bao` (gọi đồ dùng của lát 1.8). Không đổi đồ dùng nào đang có.
4. `kiem_thu\p01\nguoi\test_xem.py`: `_vet_xem` và bài `test_email_lich_ca_nhan_anh_chi_xem_duoc_khi_chinh_nguoi_do_bat` (dòng đọc `loai_vet`) đọc bằng `doc_vet(canh.so.so_vet)` thay cho `.dong`; bài `test_anh_mo_duoc_noi_dung_cong_viec_o_moi_bo_nao_khong_ai_nhan_tin_bao` đọc bằng `doc_tin_bao(...)` thay cho `.tin_bao`. Ba chỗ, chỉ đổi cách đọc.
5. `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`: hai bài `test_kho_that_nguoi_da_co_trong_so_ke_ca_quan_ly_bi_tu_choi_nhu_chua_mo` và `test_kho_that_khach_khoa_ai_cua_nguoi_khac_va_nguoi_la_deu_khong_vao` đọc bằng `doc_vet(so.so_vet)`. Hai chỗ, chỉ đổi cách đọc.
6. `test_che_khoa.py`: không bài cũ nào phải đổi (lớp bọc cấp `dong`, `tin_bao`); chỉ thêm bài mới.

## Chỗ tự chọn kỹ thuật

- **Luật "mất mốc là hỏng" bật theo số khuôn của kho** (`PRAGMA user_version` đọc lúc dựng Sổ vết, so với `KHUON_CO_MOC_DAU = 3`). Chọn vì bước 0003 chưa vào được kho code mà code phải sẵn và phải thử được. Không có cờ, tham số hay cài đặt nào tắt được luật.
- Mốc số 0 ghi `thu_tu_cuoi = 0`, `van_tay_cuoi = ''` (hai cột không được trống; khối Kiểu ở Nền kỹ thuật ghi `van_tay_cuoi` kiểu vân tay, chữ rỗng là chỗ lệch nhỏ).
- Lớp bọc của bài là lớp kế thừa, không phải lớp ôm: mọi hàm khác vẫn là code thật, và bài gán thuộc tính lên sổ không bị lệch.
- Ba tệp bài lát 1.9 đọc vết bằng hai hàm ở `nguoi\conftest.py`, hai hàm đó gọi lại `doc_vet`, `doc_tin_bao` của `vet\conftest.py` (dùng `_DOC_VET`, `_dung` của `so.py`), để không chép lại cách đọc bảng.
- `ghi` không đếm lại số dòng đã bỏ chữ (phải quét cả bảng); chỉ `kiem_so` đếm. `ghi` vẫn so mốc với dòng cuối và chữ ký như trước.
- Lỗi khi mở sổ đã ký mà không có hàm ký là `TuChoi`; kho thiếu bảng là `LoiVet`.
- Bài không xoá dòng bằng lệnh xoá: dựng lại bảng cùng khuôn (`lam_rong`), theo kiểu bài cũ của lát.

## Trả lời điểm chờ 4 của bàn giao 1.6c (trang trống sau khi bỏ chữ)

Đã thử trên đúng lệnh bỏ chữ của Sổ vết, dòng dài khoảng 19 nghìn byte tràn nhiều trang, cả `xoa_chu` (hai lý do) lẫn `rut_gon`: sau khi bỏ chữ, không tệp nào của gốc còn chữ cũ, tệp WAL rỗng. Điều đó đúng NHỜ `SoVetThat` tự bật `PRAGMA secure_delete=ON` trên kết nối của mình lúc dựng (có từ lát 1.8). Thử ngoài bài, tắt lệnh đó đi: chữ của dòng dài còn 1.418 chỗ, chữ ngắn còn 2 chỗ trong tệp kho. Vậy không cần bật `secure_delete` trong `mo.py` cho Sổ vết; nhưng nơi nào khác sau này bỏ chữ trong kho mà không qua Sổ vết thì phải tự bật.

## Chờ điều phối

1. **Bước 0003 và dòng 74 của bài lát 1.6**: mục "Dừng ở bước 0003". Cho tới đó L6 ca 1 còn hở trên mọi kho thật.
2. **Kho đã có dòng vết từ trước bước 0002** (nếu có): `so_da_xoa` của mốc mặc định 0, dòng đã bỏ chữ từ trước không được đếm, `kiem_so` sẽ báo hỏng. Chưa có kho thật nào nên phiên không viết bước chỉnh số; bước 0003 đúng chữ bản sửa 5 chỉ ghi mốc số 0.
3. **Sổ viết không ký rồi sau mở có hàm ký**: mốc đã có dòng mà không ký thì sổ có hàm ký báo hỏng (đã vậy từ lát 1.8). Kho hệ thống hôm nay được `loi\nguoi\so.py` ghi không ký; lát 1.10 nối hàm ký thì kho đã có dòng sẽ không lành. Trước lát 1.10 chưa có kho thật; nếu có kho thử muốn giữ thì cần một lối ký lại có Chủ duyệt, chưa có chữ nào trong bản gốc.
4. **`don_wal` chờ hết giờ chờ của kho** khi còn kết nối khác đang đọc: `xoa_chu`, `rut_gon` khi đó chậm thêm đúng bằng giờ chờ (`busy_timeout`) rồi mới trả, và `cho_don_wal` là đúng. Từ lát 1.10 (nhiều kết nối) cần quyết ai gọi lại và bao lâu; hôm nay Sổ vết tự gọi lại ở lần ghi sau.
5. **Dấu niêm (1.9e)**: không đổi so với 1.8c, hàm `_chu` vẫn là một chỗ duy nhất.
6. **`kho` là thuộc tính công khai của `SoVetThat`**: ai cầm Sổ vết thì cầm kết nối trần của kho và đọc thẳng được bảng (chính bài đang đọc như vậy). Bỏ `dong`, `tin_bao` đóng đường đọc tiện tay, không đóng code cùng tiến trình cố ý (bản sửa 5 mục 8 đã nhận).

## Để lại cho phiên sau

- 1.8e: chỉ `loi\vet\che.py` và `test_che_khoa.py`. Ô `ban_model` nay đi qua `che`: mẫu che mới của 1.8e mà bắt nhầm tên model thật thì bài `test_l7_o_ban_model_cung_duoc_che_truoc_khi_ghi` (năm tên model) sẽ đỏ, đó là chỗ cần xem.
- 1.8f: hai ca còn hở có bài ghi lại sẵn; chữ ký của mốc đã phủ `so_da_xoa`. Mốc neo nên giữ cả bốn số của mốc.
- 1.9b, lát 1.10: `mo_so_nguoi` nhận `ky` thì đưa xuống `SoVetThat`; đọc điểm chờ 3.
- 1.9e: `loi\vet\so.py` thêm phép kiểm dấu ở `_chu`.
- Bài của lát sau muốn đọc cả sổ thì dùng `doc_vet`, `doc_tin_bao` (đọc bảng qua kết nối của kho), không thêm lại thuộc tính vào bản thật.

## Số lần gọi công cụ

Khoảng 28 lần. Dừng ở chỗ sạch: tầng ghi và tầng lát xanh, đã ghi git. Phần chưa xong của bước 7: đúng một việc, đặt hai tệp 0003 vào kho code (chờ điều phối gỡ dòng 74 của bài lát 1.6).

## Làm nốt bước 0003

Điều phối đã thêm `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py` vào mục 7 của phiếu 1.8 (commit 6fd8c60), chỉ cho việc này. Các mục "Dừng ở bước 0003", điểm chờ 1 và các câu "kho khuôn 2 còn hở" ở trên là tình trạng TRƯỚC lần làm nốt; mục này thay chúng.

- **Bài lát 1.6**: `test_kho_moi_o_khuon_moi_nhat_co_du_bang_cua_loai_kho_do`, đúng một chỗ (dòng 74 cũ): từ "0 dòng trong `vet_moc`" thành "đúng một dòng, bằng `(so 1, so_dong 0, thu_tu_cuoi 0, van_tay_cuoi rỗng, chu_ky trống, so_da_xoa 0)`". Chặt hơn, không đổi gì khác của tệp; `khuon_0002_mong_doi.json` giữ nguyên.
- **Hai tệp thật** đã vào kho code: `loi\kho\doi\he_thong\0003_moc_dau.sql`, `loi\kho\doi\bo_nao\0003_moc_dau.sql`. Kho nào cũng lên khuôn 3 lúc mở.
- **Bài lát 1.8 chạy trên tệp thật**: bỏ hằng `BUOC_0003`, `TEP_0003` và đồ dùng `khuon_0003` khỏi `vet\conftest.py`; ba bài mốc bỏ tham số đó. L6 ca 1 nay bị chặn trên kho thật của hôm nay (`test_l6_xoa_het_dong_va_ca_dong_moc_thi_so_khong_lanh_va_ghi_tu_choi`).
- **Bài `test_cho_buoc_0003_...` đã bỏ, thay bằng** `test_kho_cu_o_khuon_2_duoc_nang_len_khuon_3_luc_mo_buoc_0003_chi_ghi_moc_so_0_cho_so_chua_co_gi`: dựng kho ở khuôn 2 bằng bộ tệp đổi khuôn chép thiếu bước 0003 (trong `tmp_path`), đóng, mở lại bằng bộ thật.

Kho cũ ở khuôn 2 được nâng lên thì bước 0003 xử thế nào (đúng mục 4 trang chi tiết: chỉ ghi khi `vet` trống và chưa có dòng mốc):

| Kho khuôn 2 lúc nâng | Bước 0003 | Sau khi nâng |
|---|---|---|
| Chưa có dòng vết, chưa có mốc | ghi mốc số 0 | lành, ghi tiếp được |
| Có dòng vết và có mốc | không đụng | lành, chuỗi nối tiếp; xoá hết dòng và mốc sau đó thì hỏng, `ghi` từ chối |
| Có dòng vết mà mốc đã mất | không ghi | sổ hỏng, `ghi` từ chối |
| Có dòng đã bỏ chữ bằng code trước 1.8d (mốc `so_da_xoa` còn 0) | không đụng | sổ báo hỏng vì số lệch. Chọn cách chặt, CHỜ ĐIỀU PHỐI: muốn kho như vậy lành thì cần một bước chỉnh số có duyệt; hôm nay chưa có kho thật nào |
| Đã bị xoá trắng cả dòng lẫn mốc từ khi còn khuôn 2 | ghi mốc số 0 (trông như sổ chưa có gì) | báo lành. HỞ, cùng loại "xoá trắng rồi đặt mốc về số 0", chờ mốc neo của 1.8f; bài ghi lại bằng một dòng `is True` |

Còn hở sau lần làm nốt: hai ca chờ 1.8f (đặt lại mốc cũ đã ký; xoá trắng rồi đặt mốc về số 0, kể cả dạng xoá trắng trước khi nâng khuôn); sổ chưa từng ký thì cắt đuôi khéo và bỏ chữ lén kèm sửa mốc vẫn lọt tới khi lát 1.10 nối hàm ký. Luật "mất mốc là hỏng" vẫn đọc số khuôn của kho (`KHUON_CO_MOC_DAU`): hạ `user_version` của tệp kho về 2 rồi xoá trắng thì lần mở sau bước 0003 chạy lại và ghi mốc số 0, cũng là ca chờ 1.8f.

Kết quả chạy thật của lần làm nốt: xem lời báo của phiên (các dòng `ghi`, `lat 1.6`, `lat 1.7`, `lat 1.8`, `lat 1.9` chạy sau khi ghi git). Trước khi ghi git: `1475 passed in 32.12s`, `Tầng ghi: xanh trong 32.8 giây (trần 60).` Thêm khoảng 8 lần gọi công cụ.
