---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.8c (lát 1.8, bước 6: ai và hạn)

Phiên này chỉ làm bước 6 của `phieu-1-8-so-vet-va-che-khoa.md`. Không làm bước 7 (1.8d), bước 8 (1.8e). Không đổi vân tay dòng vết, không đổi hợp đồng M8, không đụng `kiem_thu\p01\nguoi\`.

## Kết quả chạy thật

- `uv run dung/kiem.py lat 1.8`: `Bảng phủ tới lát 1.8: 53 mục đã tới, 1139 mục chưa tới, 0 chỗ đỏ.` và `Lát 1.8: xanh (32.7 giây).`
- `uv run dung/kiem.py ghi`: `1465 passed in 31.84s`, `Tầng ghi: xanh trong 32.5 giây (trần 60).`
- Năm dòng nhãn thiếu của lát 1.8 (239, 241, 242, 243, 245) đã hết đỏ.
- Bộ bài hợp đồng M8 trên bản thật, băng một ngày mẫu trên bản thật, bài lát 1.9 (`kiem_thu\p01\nguoi\`): xanh, không tệp nào ở đó bị đụng.
- Đã thấy đỏ trước khi sửa code: sau khi viết bài và chỉ thêm tham số `gio` cho `SoVetThat`, thư mục `kiem_thu\p01\vet` có 23 ca đỏ thuộc 13 bài (mọi bài mới, và các bài cũ đã đổi theo luật mới); sửa code xong thì xanh.

## Đã làm theo từng gạch của bước 6

Tệp code: `loi\vet\so.py`. Tệp bài: `kiem_thu\p01\vet\test_rut_gon_vet.py`, `test_so_vet_that.py`, `conftest.py`.

1. **`rut_gon`**: chữ ký mới `rut_gon(nguoi, luc, *, han_thuong, han_giu_lau, toi_da, chay_thu)`. Đòi `NguCanhNguoi` cấp chu (hàm `_chu`); `han_thuong` dưới 366 ngày hay `han_giu_lau` dưới 1.827 ngày thì `TuChoi`; rút được ít nhất một dòng thì ghi một dòng vết loại xoa mang đúng người gọi (ô `nguoi`, `cua` lấy từ ngữ cảnh), nói số dòng và hai hạn, ghi trước lệnh bỏ chữ, cùng một giao dịch; chạy thử hay không có dòng nào tới hạn thì không ghi gì. Bài T1.32 so từng ô của dòng sau rút gọn với dòng trước (chỉ `noi_dung_da_che`, `da_xoa` đổi) và mang nhãn câu 241.
2. **Dòng giữ 5 năm (câu 242)**: `LOAI_GIU_LAU` thêm `dang_nhap`, `doi_cai_dat`. Bài tham số T1.32 thêm hai ca, mang nhãn câu 242.
3. **`xoa_chu` (câu 243)**: chữ ký mới `xoa_chu(nguoi, ma_vet, luc, ly_do, *, khach=None, viec=())`. Chỉ cấp chu; không còn nhận dòng bên gọi đưa, Sổ vết tự dựng dòng vết loại xoa mang đúng người gọi, lý do, số dòng bỏ chữ (và mã từng dòng khi không quá 10 dòng); dòng giữ 5 năm chưa đủ 1.827 ngày thì từ chối. Bài mang nhãn câu 243.
4. **Ngoại lệ `khach_xin_xoa` (câu 245)**: `ly_do` là giá trị đóng của `LY_DO_XOA = ("chu_xoa", "khach_xin_xoa")`, không có mặc định, lý do lạ bị từ chối. Với `khach_xin_xoa`: bắt buộc mã `khach`; nhận `ma_vet` là một mã hay một bộ mã; mỗi dòng phải có ô `nguoi` là đúng khách đó, hoặc ô `viec` nằm trong bộ mã việc `viec` đưa kèm; một dòng không đạt là cả lời gọi bị từ chối, không dòng nào đổi, không dòng vết nào được ghi; dòng vết loại xoa ghi lý do, mã khách, số dòng. Dòng còn nguyên ai, làm gì, lúc nào, tiền, thẻ, vân tay; chuỗi lành. Mã khách và danh sách việc đi với lý do `chu_xoa` thì từ chối. Bài mang nhãn câu 245, có ca phiếu đòi (dòng không phải của khách đó, không trong danh sách).
5. **`vi_sao` (câu 239, 247)**: chỉ cấp chu, ở sổ bộ não lẫn kho hệ thống. `SoVetThat(kho, sinh_ma, ky=None, gio=None)`; `gio` trống, hay trả thứ không phải số mili giây, thì `vi_sao` từ chối. Mỗi lần trả vết ghi trước một dòng vết loại xem (người gọi, cửa, giờ của `gio`, ô `viec` trống, mã việc trong câu tả) trong cùng giao dịch với lần đọc; không ghi được (kho bận) thì `KhongGhiDuocVet`, không trả vết. Bài T1.6 mang nhãn câu 239.
6. Hai thuộc tính `dong`, `tin_bao` còn nguyên (việc của 1.8d). Ba bảng vẫn do `so.py` tự bảo đảm (việc của 1.8d).

## Đường vượt rào của báo cáo an toàn: bài nào cho đường nào

| Đường (báo cáo) | Bài tái hiện rồi thấy bị chặn |
|---|---|
| L6 ca 5: `rut_gon(luc, han_thuong=1, han_giu_lau=1)` bỏ chữ mọi dòng, không cần người, không vết | `test_rut_gon_vet.py::test_l6_rut_gon_han_mot_mili_giay_khong_nguoi_khong_bo_duoc_chu_nao` (đúng lời gọi cũ không đưa người; có người cấp chu mà hạn 1; người không phải chu với hạn đúng; sổ không đổi; lời gọi đúng thì để lại dòng xoa mang người gọi). Sàn hạn còn ở `test_han_giu_doi_duoc_nhung_khong_thap_hon_12_thang_va_5_nam` |
| L6 ca 6: Chỉ hỏi `xoa_chu` được dòng `doi_quyen`, dòng xoa tự đưa ghi người là `zero` | `test_rut_gon_vet.py::test_l6_chi_hoi_khong_xoa_duoc_chu_va_dong_xoa_khong_do_ben_goi_dua` (đúng lời gọi cũ kèm dòng xoa người `zero`; Quản lý, Thành viên, Chỉ hỏi, khách đều bị từ chối; Chủ cũng không đưa được dòng xoa, không xoá được dòng `doi_quyen` trước hạn). Mười một loại dòng 5 năm: `test_dong_giu_5_nam_chua_het_han_thi_xoa_chu_tu_choi` |
| NÊN SỬA 8: `vi_sao` là đường xem không vết, Chỉ hỏi đọc vết việc người khác, kho hệ thống không xét | `test_so_vet_that.py::test_vi_sao_chi_cap_chu_doc_duoc_va_moi_lan_tra_vet_deu_ghi_dong_vet_xem` (Chỉ hỏi, Thành viên, Quản lý, khách, người bộ não khác, cả chính người làm việc đó; lần bị từ chối không ghi gì; lần được thì có dòng xem; sổ không đồng hồ, kho bận; kho hệ thống) |
| Lối `khach_xin_xoa` thành đường bỏ chữ dòng 5 năm bất kỳ (K26) | `test_rut_gon_vet.py::test_khach_xin_xoa_ma_dong_khong_phai_cua_khach_do_va_khong_trong_danh_sach_thi_tu_choi` |

Phần `dong`, `tin_bao` là đường xem không vết: chưa chặn, thuộc 1.8d. L6 ca 1 tới 4 (mốc cuối) thuộc 1.8d và lát 1.10.

## Bài thêm

`test_rut_gon_vet.py`: `test_l6_rut_gon_han_mot_mili_giay_khong_nguoi_khong_bo_duoc_chu_nao`, `test_l6_chi_hoi_khong_xoa_duoc_chu_va_dong_xoa_khong_do_ben_goi_dua`, `test_dong_giu_5_nam_chua_het_han_thi_xoa_chu_tu_choi` (11 ca), `test_xoa_chu_dau_vao_sai_va_ly_do_ngoai_danh_sach_thi_tu_choi`, `test_khach_xin_xoa_bo_chu_ngay_ca_dong_5_nam_dong_con_ai_lam_gi_luc_nao_so_tien`, `test_khach_xin_xoa_ma_dong_khong_phai_cua_khach_do_va_khong_trong_danh_sach_thi_tu_choi`.
`test_so_vet_that.py`: `test_vi_sao_chi_cap_chu_doc_duoc_va_moi_lan_tra_vet_deu_ghi_dong_vet_xem`.

## Bài cũ đã đổi, từng bài và lý do

Không bài nào bị bỏ hay làm yếu; đổi vì luật đổi (câu 239, 241, 242, 243).

1. `test_dong_thuong_qua_12_thang_chi_con_ai_lam_gi_luc_nao_chuoi_van_lanh`: `rut_gon` nay đòi người nên đưa `anh`; số dòng của sổ từ 3 thành 5 vì có thêm dòng xoa của lần rút và dòng xem của lần `vi_sao`; dòng ghi tiếp nối sau dòng xem thay vì sau dòng thứ ba; thêm phép so mọi ô theo câu 241; thêm nhãn 241.
2. `test_dong_cua_tien_quyen_the_giu_du_toi_5_nam`: đưa `anh`; thêm hai ca `dang_nhap`, `doi_cai_dat`; lần gọi giữa (5 năm thiếu 2 ngày) từ "rút 0 dòng" thành "rút 1 dòng", vì dòng xoa của lần rút đầu là dòng thường và đã quá 12 tháng; điều bài giữ (dòng giữ lâu còn nguyên) vẫn được khẳng định ngay dưới; thêm nhãn 242.
3. `test_chua_toi_han_thi_khong_dong_nao_doi`: đưa `anh`.
4. `test_rut_gon_chay_thu_co_gioi_han_goi_lai_khong_lam_gi_them`: đưa `anh`; danh sách dấu `da_xoa` dài thêm một dòng xoa; câu hỏi `luc_rut_gon` lọc ô trống (dòng xoa không bị rút); thêm khẳng định về hai dòng xoa; thêm nhãn 243.
5. `test_han_giu_doi_duoc_va_dau_vao_sai_thi_tu_choi` đổi tên thành `test_han_giu_doi_duoc_nhung_khong_thap_hon_12_thang_va_5_nam`: bài cũ khẳng định hạn 90 và 180 ngày dùng được, trái câu 243; nay khẳng định hạn dài hơn thì được, hạn dưới sàn bị từ chối. Các ca đầu vào sai cũ còn đủ (ca "hạn giữ lâu ngắn hơn hạn thường" viết lại bằng hai số trên sàn).
6. `test_xoa_chu_theo_yeu_cau_thi_chuoi_van_kiem_duoc_va_co_dong_vet_cua_lan_xoa`: chữ ký mới, không đưa dòng xoa; ca "dòng đưa vào phải là loại xoa" thành "đưa dòng xoa vào thì từ chối"; thêm khẳng định dòng xoa mang người gọi.
7. `test_vi_sao_tra_cac_buoc_theo_thu_tu_ghi_va_chi_cho_nguoi_cua_bo_nao` đổi tên thành `..._chi_cho_nguoi_cap_chu`: bài cũ khẳng định Thành viên đọc được vết, trái cách tạm của câu 239; nay khẳng định Thành viên bị từ chối.
8. `conftest.py`: thêm `GIO_XEM`; `mo_so` đưa sẵn hàm `gio` bịa (bài cần sổ không đồng hồ gọi `mo_so(gio=None)`); thế giới giả cắm Sổ vết thật nhận `gio` là đồng hồ giả của nó. `test_che_khoa.py` không đổi.

## Chỗ tự chọn kỹ thuật

- Dòng vết Sổ vết tự dựng (xem, xoa) ghi `ban_hien_chuong=0`, `ban_cong_cu=0`: Sổ vết không biết số bản của lượt.
- Dòng xoa của `xoa_chu` mang ô `viec` của các dòng bị bỏ chữ khi chúng chung một việc (để lần xoá hiện trong Vì sao của việc đó, như bài cũ đã đòi); khác việc thì để trống.
- `vi_sao` ghi dòng xem cả khi việc không có dòng nào (lần hỏi vẫn là lần xem); sổ có dòng bị sửa lén thì `SoVetHong`, giao dịch lùi lại, không ghi dòng xem vì không trả gì.
- `rut_gon(nguoi, luc=None, ...)`: `luc` có mặc định trống chỉ để lời gọi kiểu cũ (không đưa người) ra `TuChoi` chứ không ra lỗi kiểu; `luc` trống vẫn bị từ chối.
- `xoa_chu` gặp dòng không còn đúng hợp đồng (bị sửa lén) thì `SoVetHong`, không làm gì.
- Một lời gọi `xoa_chu` nhận tối đa 10.000 mã (cùng trần với `rut_gon`).

## Chờ điều phối

1. **Dòng xoa của lần rút gọn cũng là dòng thường**: sau 12 tháng nó bị rút, và lần rút đó lại sinh một dòng xoa mới. Không sai chữ nào của bản gốc, nhưng sổ có thêm một dòng cho mỗi lần rút có kết quả. Nếu muốn dòng xoa của rút gọn không bị rút thì cần chữ của bản gốc.
2. **Hạn 5 năm trong `xoa_chu` là hằng 1.827 ngày**, không đọc hạn anh đặt dài hơn ở Cài đặt (hàm không nhận hạn). Nếu anh đặt 7 năm thì `rut_gon` giữ 7 năm nhưng Chủ xoá chữ tay được sau 5 năm. Bản gốc chỉ nói "5 năm"; đã chọn đúng chữ đó.
3. **Giờ bịa** (NÊN SỬA 13): `rut_gon` và `xoa_chu` vẫn tin `luc` bên gọi đưa; ngữ cảnh cấp chu đưa giờ 10 năm sau thì rút, xoá được dòng 5 năm, nay có để lại dòng xoa mang tên người gọi. Bản gốc ghi hàm không tự chặn được, chờ đồng hồ của Sổ việc.
4. **Dấu niêm của ngữ cảnh** (1.9e): `_chu` tin ô `cap` của ngữ cảnh bên gọi đưa, như mọi rào hôm nay. Phiên 1.9e phải thêm phép kiểm dấu vào `vi_sao`, `xoa_chu`, `rut_gon` (một chỗ: hàm `_chu`).
5. **Lối `khach_xin_xoa` tin danh sách mã việc bên gọi đưa**: ngữ cảnh cấp chu đưa mã việc của dòng 5 năm bất kỳ thì bỏ được chữ dòng đó, có vết ghi lý do và mã khách. Đúng chữ K26; bài chứng minh danh sách chỉ gồm việc của hội thoại khách đó là của lát 12.18.

## Để lại cho phiên sau

- 1.8d: bỏ `dong`, `tin_bao`; các bài mới của phiên này đọc `so_vet.dong` rất nhiều (cả hai tệp bài), cần lớp bọc của bài như phiếu bước 7 nói. `so_da_xoa` của mốc: `xoa_chu` và `rut_gon` đã có sẵn số dòng bỏ chữ trong giao dịch (`bo`, `len(lam)`). `vi_sao` nay luôn ghi một dòng xem, nên bài nào đếm dòng sau `vi_sao` phải tính dòng đó.
- Bên gọi thật của `SoVetThat` ở `loi\nguoi\so.py` chưa đưa `gio`: sổ đó chưa gọi `vi_sao` nên chưa cần; lát nào gọi `vi_sao` trên sổ thật thì phải đưa đồng hồ.
- Lát 3.1 mở `vi_sao` cho người giao, người nhận, Quản lý; lát 12.18 gọi `khach_xin_xoa`; lát 2.6 làm thẻ xin xoá.

## Số lần gọi công cụ

Khoảng 20 lần. Xong cả bước 6, dừng ở chỗ sạch.
