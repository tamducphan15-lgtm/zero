---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.9d (lát 1.9, bước 14)

Phiên này chỉ làm bước 14 của `phieu-1-9-so-nguoi-cap-bo-nao.md`. Không làm bước 15 (1.9e, dấu niêm). Bước 14 xong đủ sáu gạch. Có bốn điểm chờ điều phối ở mục 6, điểm 1 (chữ ký của `mo_phien`) là điểm cần xét trước phiên 1.9e. Móc an toàn của máy không chặn gì. Không đụng năm tệp ngoài lát của 1.9b.

## 1. Tệp đã đụng

- `loi\nguoi\so.py`
- `kiem_thu\p01\nguoi\conftest.py`, `test_nhan_dien.py`, `test_cong_mot_ngan.py`
- `kiem_thu\p01\nguoi\test_xem.py`: bốn dòng trong `_dung_canh` và bài L2 hạ cấp. Mục 7 của phiếu không kê tệp này cho 1.9d, nhưng lời giao việc và bàn giao 1.9c nói phải đổi ở đó (xem điểm chờ 4).

## 2. Đã làm, theo từng gạch của bước 14

1. **`tai_may` chỉ có thể đúng ở cửa web.** Hàm bên trong `_tai_may(cua, dau_hieu)` ở `so.py`: đúng khi cửa là web VÀ cổng tại máy VÀ có chìa tại máy. `_vao`, `mo_phien`, `dung_chu_dau_tien` cùng dùng nó. Chủ vẫn vào kho thử bằng Telegram, Zalo, khoá AI, Claude Code (câu 246, 249), ngữ cảnh mang `tai_may` sai. Hệ quả tự có: trên kho thử người thử khác Chủ chỉ vào được ở cửa web qua cổng tại máy; cửa khách của kho thử trả `ChuaMo` với mọi dấu hiệu, đóng điểm chờ 1 của 1.9b mà không thêm nhánh nào.
2. **Đổi vỏ bộ bài hợp đồng M1.** `SoNguoiChoTheGioi` bỏ phần đổi cổng (`_qua_tai_may` và việc sửa lại ô `tai_may` của kết quả): bốn hàm đưa nguyên lời gọi cho bản thật. `tao_the_gioi_that` dựng thế giới trên KHO THẬT (gốc tên `ZeroDuLieu`) và gọi `gan_de_ngan_da_xong(so)`; lớp `_NganDaXongDoBaiGanDe`, hàm đó, lời ghi của đồ dùng và lời ghi ngay trên hai bài ở `test_nhan_dien.py` đều ghi rõ đây là GÁN ĐÈ CỦA BÀI. Giữ `da_thay_bao_xem` và tham số `da_thay` của `khai`. Dòng model chung của vỏ đổi từ loại gia sang một model bịa loại `claude_goi`, vì bản thật không còn trả model loại gia ngoài kho thử. Bộ bài M1 (7 ca) và băng một ngày mẫu trên bản thật xanh, không sửa bộ bài, thế giới giả hay bản giả; bài của bản giả vẫn xanh.
3. **`chon_nguon`, `chon_model`.** `chon_nguon`: trên kho thật, người không có `la_chu`, `ngan_da_xong()` sai thì ném `ChuaMoNgan`. `chon_model`: ngoài kho thử mà dòng được chọn mang model loại gia thì ném `TuChoi`.
4. **`mo_phien` và bài quét hàm ghi thẳng.** Hàm công khai `mo_phien(nguoi, dau_hieu, thiet_bi, luc)` trả mã phiên, xếp loại `doi_nguoi_khac` trong `DUONG`, đi qua `_cho_vao` như `nhan_dien`. Bài quét mọi thư mục sản phẩm: ngoài `loi\nguoi\so.py` không tệp nào gọi hàm ghi thẳng; tên hàm ghi thẳng do bài tự tìm trong mã nguồn của `SoNguoiThat`.
5. **Bài quét mọi đường mở rộng.** Bài mới tự tìm mọi hàm công khai trong mọi tệp ngay dưới `loi\nguoi\` (hàm cấp module, hàm và thuộc tính tính toán của mọi lớp, gồm `QuyenXem`, `CongNgan`, `bang`), đòi từng hàm có loại, rồi không tin loại đã khai: đọc mã nguồn và chạy thử theo loại (chi tiết ở mục 4).
6. **Vết sau khi mã hợp lệ.** `thu_hoi_cua_vao` kiểm `ma_dung` và cửa còn hiệu lực trước khi ghi vết; `them_cua_vao` kiểm định danh chưa thuộc ai trước khi ghi vết; `cho_nhom_zalo` kiểm nhóm chưa thuộc bộ não nào trước khi ghi vết; `mo_phien` kiểm khuôn, người có thật, phiên chưa trùng trước khi ghi vết.

## 3. Đường vượt rào và NÊN SỬA: bài nào tái hiện, đã thấy đỏ rồi xanh

Chạy bài trước khi sửa `so.py`: 12 đỏ, 81 xanh. Sau khi sửa: 93 xanh.

| Đường của báo cáo kiểm an toàn | Bài tái hiện | Đỏ trước khi sửa vì |
|---|---|---|
| NÊN SỬA 6: cửa `telegram` kèm cổng tại máy ra `tai_may=True` | `test_nhan_dien.py::test_tai_may_chi_co_the_dung_o_cua_web_cua_khac_luon_sai_du_dau_hieu_noi_gi` (kho thật và kho thử); `test_cong_mot_ngan.py::test_kho_thu_nguoi_thu_chi_vao_duoc_qua_cong_tai_may` (bốn cửa khác web); `test_kho_thu_rieng_chu_...` | `nhan_dien("telegram", tai_may(...))` trả `tai_may=True`; Quản lý kho thử vào được bằng telegram, zalo_bot, khoa_ai, claude_code |
| NÊN SỬA 5: `chon_nguon` trả tài khoản cho người khác Chủ trên kho thật | `test_chon_nguon_tu_choi_nguoi_khac_chu_tren_kho_that_khi_ngan_chua_xong` | "DID NOT RAISE ChuaMoNgan" |
| `chon_model` trả model loại gia ngoài kho thử | `test_chon_model_khong_tra_model_loai_gia_ngoai_kho_thu` | "DID NOT RAISE TuChoi" |
| NÊN SỬA 3: `_them_*`, `bang.them` ghi sổ không qua cổng; lát 1.11 phải gọi `_them_phien` | `test_quet_ngoai_so_py_khong_tep_san_pham_nao_goi_ham_ghi_thang_so_cua_so_nguoi`; `test_mo_phien_la_ham_cong_khai_di_qua_cong_mot_ngan`; bài quét cũ thêm `mo_phien` | chưa có `mo_phien` (`AttributeError`, `KeyError`) |
| NÊN SỬA 4: bài tự quét chỉ quét hai loại hàm, xếp loại là kê tay | `test_quet_moi_ham_cong_khai_cua_loi_nguoi_da_xep_loai_va_bi_thu_dung_theo_loai`, phần 3 của bài đem `moi`, `dat_cap`, `mo_phien`, `them_cua_vao`, `cho_nhom_zalo`, `khoa_nguoi` xếp NHẦM vào loại nhẹ hơn và đòi bài bắt được | chưa có `mo_phien` |
| NÊN SỬA 15: vết nói điều không xảy ra | `test_vet_doi_quyen_chi_ghi_sau_khi_ma_dung_khuon_va_thu_duoc_nhac_toi_co_that` | gọi `thu_hoi_cua_vao` với chữ rác vẫn thêm một dòng vết mang chữ đó |
| Hai bài "không biến môi trường, cài đặt nào" luôn đúng | `test_khong_co_bien_moi_truong_cai_dat_tham_so_nao_mo_duoc`, `test_khong_cai_dat_nao_ke_ca_cua_anh_tat_duoc_dong_co_dinh`, `test_code_cua_so_nguoi_khong_co_cho_nao_doc_bien_moi_truong_hay_cai_dat` | không đỏ trước (code vốn không đọc); phần thêm làm bài thật sự chứng minh, xem mục 4 |
| Điểm chờ 1 của 1.9b: khách kho thử kèm cổng tại máy và chìa | `test_kho_thu_rieng_chu_...` (vòng khách nay chạy đủ `CAC_DAU`), bài `tai_may` mới | khách vào được kho thử |

## 4. Bài mới làm gì

- **Bài quét mọi hàm công khai**: (1) tập hàm tự tìm phải bằng tập đã xếp loại (`DUONG` của `so.py` cộng bảng `XEP_LOAI_NGOAI_DUONG` trong bài); (2) hàm khai `doc`, `thuan` không có lệnh ghi bảng và không gọi hàm ghi thẳng trong mã nguồn; (3) trên kho thử, với Chủ ngồi tại máy và một Quản lý, gọi từng hàm loại `doc`, `cua_minh`, `siet` của `SoNguoiThat`, `QuyenXem`, `CongNgan` với mọi tổ hợp giá trị thử sinh theo TÊN tham số, chụp mười một bảng của sổ trước và sau: `doc` không đổi bảng nào; `cua_minh` chỉ đổi dòng của chính người gọi ở ba bảng việc riêng; `siet` không thêm dòng, không tăng số người, cửa, phiên, nhóm còn hiệu lực, không nâng cấp vai; mỗi hàm phải có ít nhất một lần chạy tới cùng; (4) trên kho thật, cổng đóng, ngữ cảnh Quản lý dựng tay đúng như sổ ghi không đi qua được hàm nào nhận người và sổ không đổi. Tham số tên lạ, lớp mới, hàm mới: đỏ.
- **Hai bài môi trường, cài đặt**: giữ nguyên phần cũ, thêm bộ rình `rinh_doc_moi_truong_va_cai_dat` ở conftest: thay `os.environ`, `os.getenv`, `open`, mọi hàm của `loi.kho.cau_hinh` bằng bản ghi lại MỌI lần đọc (tên gì cũng ghi), chạy đường thật tới `ngan_da_xong` (kho có dòng `kiem_ngan` ký đúng và khoá do bài gán, để đi hết nhánh) và tới chỗ báo dòng cố định, đòi không có lần đọc nào. Bài quét chữ thêm quét lệnh nhập bằng `ast`: tệp của `loi\nguoi\` không nhập `os`, `sys`, `importlib`, `configparser`, `loi.kho.cau_hinh`, `loi.hop_dong.gia`.

## 5. Bài cũ đã đổi, từng bài và lý do

Không bài nào bị xoá hay bỏ khẳng định. Luật đổi là `tai_may` chỉ ở cửa web.

- `test_cong_mot_ngan.py::test_kho_thu_nguoi_thu_chi_vao_duoc_qua_cong_tai_may`: người thử vào được chỉ khi cửa là web (trước: cửa nào cũng được khi dấu hiệu nói tại máy).
- `test_kho_thu_rieng_chu_vao_duoc_tu_moi_cua_cua_nguoi_nguoi_khac_van_chi_tai_may`: ô `tai_may` của Chủ và việc Quản lý vào được đều thêm điều kiện cửa web; vòng khách chạy đủ năm kiểu dấu hiệu, kể cả tại máy kèm chìa.
- `test_quet_moi_duong_va_cua_vao_co_duong_moi_la_tu_them`: thêm `mo_phien` vào bảng tham số của loại `doi_nguoi_khac`.
- `test_khong_co_bien_moi_truong_...`, `test_code_cua_so_nguoi_khong_co_cho_nao_doc_...`, `test_nhan_dien.py::test_khong_cai_dat_nao_...`: chỉ thêm (mục 4).
- `test_nhan_dien.py::test_khong_co_gia_tri_mac_dinh_nao_la_anh`: người thử ngồi tại máy trên kho thử đi cửa web thay cho telegram.
- Sáu bài cần người khác Chủ ở cửa Telegram, Zalo Bot, khoá AI (kho thử không còn nhận ở các cửa đó) chuyển từ kho thử sang kho thật có gán đè của bài (`xong`, `chung_xong`), thân bài không đổi khẳng định nào: `test_cap_lay_tu_vai_va_chi_chu_dat_duoc`, `test_khoa_nguoi_hay_thu_hoi_cua_la_mat_quyen_ngay`, `test_zalo_bot_chung_nguoi_o_nhieu_bo_nao_phai_chon_khong_doan`, `test_nhom_zalo_bot_chua_co_trong_danh_sach_thi_khong_nhan`, `test_nhom_tra_nguoi_da_khai_cap_thap_nhat_va_co_nguoi_chua_khai`, `test_k12_12_bo_nao_mac_dinh_cua_tung_nguoi`, và `test_vao_lan_dau_cua_nao_cung_thay_dong_co_dinh_roi_moi_dung_duoc` (năm cửa).
- `test_so_nguoi_that_qua_bo_bai_hop_dong_m1`, `test_bang_ngay_mau_phat_tren_so_nguoi_that_khop_mong_doi`: thân không đổi, đồ dùng đổi như gạch 2.
- `test_xem.py`: `_dung_canh` gieo người ở cửa web và lấy ngữ cảnh kho thử bằng `nhan_dien("web", tai_may(...))`; bài L2 hạ cấp rồi khoá nhận diện lại Quản lý và Quản lý thứ hai ở cửa web. `_nc_tay` giữ nguyên (ngữ cảnh dựng tay).

## 6. Điểm chờ điều phối

1. **Chữ ký của `mo_phien` vênh giữa hai phiếu.** Phiếu 1.10 gọi `mo_phien` ngay sau `dung_chu_dau_tien`, lúc chưa thể có ngữ cảnh nào; bước 15 của phiếu 1.9 lại kê `mo_phien` trong các hàm nhận `NguCanhNguoi` phải kiểm dấu. Em chọn `mo_phien(nguoi, dau_hieu, thiet_bi, luc)`, không nhận ngữ cảnh, qua cổng một ngăn. Giới hạn nói thẳng: hàm KHÔNG tự biết người gọi đã xác thực; code trong tiến trình gọi nó mở được phiên cho Chủ, y như `_them_phien` trước đây. Cổng một ngăn chỉ chặn người khác Chủ. Cần quyết trước 1.9e: thêm bằng chứng xác thực nào (ngữ cảnh có dấu cho ca mở thêm phiên, hay thứ do lát 1.10, 1.11 đưa).
2. **`chon_nguon` từ chối mà không ghi vết**: hàm không có cửa trong tham số, em không bịa cửa cho dòng vết.
3. **`chon_model` gặp model loại gia ngoài kho thử thì từ chối**, không nhảy sang tầng kế. Chữ phiếu chỉ nói "không trả".
4. **`test_xem.py`** không có tên trong dòng 1.9d của mục 7 phiếu.

## 7. Chỗ tự chọn kỹ thuật

- `mo_phien` ghi vết loại `doi_quyen`, cửa `web`; trên kho thử Chủ mở phiên từ cổng nào cũng được, người thử chỉ ở cổng tại máy.
- Gán đè của bài là thay thuộc tính `_cong` của một đối tượng Sổ người (đúng lỗ NÊN SỬA 7, việc của lát 1.10 và Phần 14); bài về chính cái cổng không dùng nó.
- Bài quét mọi hàm bỏ qua thư mục con `loi\nguoi\dang_nhap\` (lát 1.11); bài quét hàm ghi thẳng thì quét cả thư mục đó.

## 8. Chưa làm, chưa chắc

- NÊN SỬA 15 còn đề nghị "dòng kết quả" sau việc: phiếu không giao, chưa làm.
- `_duoc_doi` vẫn tin ô `tai_may` và `cua` của ngữ cảnh bên gọi đưa: ngữ cảnh dựng tay khai cửa web, tại máy vẫn qua. Đó là NÊN SỬA 1, việc của 1.9e.
- Hàm cấp module loại `mo_so`, `dung_dau` chỉ được xếp loại và đọc mã nguồn trong bài quét; hành vi của chúng do các bài riêng đã có giữ.
- Lời từ chối trong `_bo_nao_cua` có chép mã bộ não bên gọi xin: mã đó đã qua khuôn `ma("bo_nao")` ở `kiem(dau_hieu)` (hợp đồng M1, ô `bo_nao_chon`), nhưng bộ não đó có thể không có thật; đây là dòng từ chối chứ không phải dòng vết trước việc, em để nguyên.
- Bộ rình bắt `os.environ`, `os.getenv`, `open`, hàm của `loi.kho.cau_hinh`; không bắt được lối đọc ở tầng C hay registry.

## 9. Để lại cho phiên sau

- **1.9e**: `mo_phien` (điểm chờ 1); bảng `DUONG` có thêm `mo_phien`; hàm giúp `gan_de_ngan_da_xong`, `chung_xong`, `xong` ở conftest; `_canh_quet` của bài quét dựng tay ngữ cảnh Quản lý trên kho thật, phải đổi sang hàm giúp đóng dấu.
- **1.10, 1.11**: gọi `mo_phien`, không gọi `_them_phien` (bài quét sẽ đỏ).

## 10. Kết quả chạy

- `uv run dung/kiem.py ghi`: "1519 passed", "Tầng ghi: xanh trong 33.1 giây (trần 60)."
- `uv run dung/kiem.py lat 1.9`: "Tầng lat: xanh trong 33.2 giây (trần 600).", "Bảng phủ tới lát 1.9: 82 mục đã tới, 1110 mục chưa tới, 0 chỗ đỏ.", "Lát 1.9: xanh (33.3 giây)."
- Thư mục bài của lát: 93 bài, khoảng 5 giây (trước phiên: 85 bài).

Số lần gọi công cụ: khoảng 30. Tầng lat chạy lại sau lần ghi đầu, kết quả ở trên là của lần chạy cuối.
