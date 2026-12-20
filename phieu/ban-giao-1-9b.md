---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.9b (lát 1.9, bước 12: kho và hợp đồng)

Phiên này chỉ làm bước 12 của `phieu-1-9-so-nguoi-cap-bo-nao.md`. Không làm bước 13 (1.9c), 14 (1.9d), 15 (1.9e). Bước 12 xong đủ mọi gạch; có một điểm chờ điều phối về cửa khách của kho thử (mục 6, điểm 1). Móc an toàn của máy không chặn gì.

## 1. Kết quả chạy thật

- `uv run dung/kiem.py ghi`: `1507 passed in 31.11s`, `Tầng ghi: xanh trong 31.8 giây (trần 60).`
- `uv run dung/kiem.py lat 1.9`: `1507 passed in 31.48s`, `Tầng lat: xanh trong 32.2 giây (trần 600).`, `Bảng phủ tới lát 1.9: 68 mục đã tới, 1124 mục chưa tới, 0 chỗ đỏ.`, `Lát 1.9: xanh (32.3 giây).` Năm dòng thiếu nhãn câu (237, 238, 246, 247, 249) đã hết.
- Thư mục bài của lát (`kiem_thu\p01\nguoi\`): `81 passed in 3.43s` (đầu phiên: 69 bài, 10,05 giây; phiếu ghi khoảng 14 giây; đích dưới 8).
- Bộ bài hợp đồng M1 trên bản thật (7 ca, có 2 ca mới), băng một ngày mẫu trên bản thật và trên bản giả, bài của bản giả: xanh, nằm trong 1507 bài trên. Băng không đổi kết quả.
- Đã thấy đỏ trước khi sửa code: viết bài xong, chưa đụng `loi\`, thư mục bài của lát ra `27 failed, 52 passed`. Hai bài L3 xanh ngay từ lúc đó, xem mục 3.

## 2. Đã làm theo từng gạch của bước 12

1. **Bỏ tự tạo bảng** (`loi\nguoi\bang.py`): bỏ hẳn hằng `_KHUON`, hằng `_DAU`, hàm `bao_dam`; `so.py` bỏ hai chỗ gọi. Bảng do bước đổi khuôn 0002 tạo. Bài `test_loi_nguoi_khong_con_lenh_tao_bang_bang_do_buoc_doi_khuon_tao`.
2. **`la_kho_thu` của tầng kho** (câu 237): bỏ hàm `la_kho_thu` và hằng `TEN_KHO_THU` ở `bang.py`; `SoNguoiThat.kho_thu` gọi `mo.la_kho_thu(self.kho)`. Không chữ nào của `loi\nguoi\` còn nhắc tên thư mục kho thử. Bài `test_kho_thu_hay_kho_that_do_tang_kho_noi_khong_do_ten_thu_muc`.
3. **Kho thử theo câu 246, 249**: thêm đúng một nhánh trong `_vao`, ở chỗ nhận người: `self.kho_thu and ng.la_chu is True`. `_cho_vao` không đổi, nên mời, đặt cấp, gắn cửa, cho phép nhóm trên kho thử vẫn chỉ ở cổng tại máy; người thử khác vẫn chỉ tại máy; người lạ vẫn `KhongBietLaAi`; dòng báo vẫn áp cho chính Chủ. Kho thật không đổi. Bài `test_kho_thu_rieng_chu_vao_duoc_tu_moi_cua_cua_nguoi_nguoi_khac_van_chi_tai_may` và `test_kho_that_khong_doi_chu_vao_tu_moi_cua_nguoi_khac_cong_nao_cung_chua_mo`. Vỏ đổi cổng của bài chạy bộ bài hợp đồng M1 giữ nguyên cách làm.
4. **Nhãn câu 247**: bài `test_quan_ly_va_anh_xem_duoc_va_co_ghi_vet` ở `test_xem.py` (bài T1.3, có dòng "Quản lý không xem chat của anh") mang thêm nhãn 247 qua hằng `NHAN_3_247`. Chỉ thêm nhãn.
5. **Tham số `ky`**: `mo_so_nguoi(..., ky=None)` và `dung_chu_dau_tien(..., ky=None)`, là tham số cuối, đưa nguyên cho `SoVetThat` của kho hệ thống. Bài `test_mo_so_nguoi_va_dung_chu_dau_tien_dua_ky_cho_so_vet_cua_kho_he_thong`.
6. **Bài nhanh lại**: từ 10,05 xuống 3,43 giây, xem mục 5.
7. **Lối riêng, bỏ hằng ngữ cảnh** (L1): `mo_so_nguoi` gọi `mo.mo_he_thong_cho_so_nguoi(noi)`; hằng `NGU_CANH_MO_SO` bị bỏ hẳn; `SoNguoiThat` chỉ dựng được trên kho do lối riêng mở (`so_nguoi_mo` đúng, ô `nguoi` trống), nên `so.kho.nguoi` không bao giờ là một ngữ cảnh. Hai bài L1, xem mục 3.
8. **Gắn lối vào cho chính Chủ** (câu 238, K22, NÊN SỬA 2): `them_cua_vao` cho chính người có `la_chu` chỉ chạy khi ngữ cảnh người bấm có `tai_may` đúng; từ ngoài thì `TuChoi`, có một dòng vết `tu_choi_vao`, không ghi dòng `cua_vao` nào. Thêm lối vào cho người khác không đổi. Bài `test_gan_loi_vao_cho_chinh_chu_tai_may_gan_luon_tu_ngoai_bi_tu_choi` (hai ca: kho thật, kho thử).
9. **Hợp đồng M1** (`loi\hop_dong\m1_nguoi.py`, chỉ thêm, không đổi tên trường, không đổi số bản): hằng `DONG_BAO_XEM`, hai lỗi `ChuaThayBaoXem` và `KhongBietLaAi` (lớp con của `TuChoi`, K11), hàm `da_thay_bao_xem(cua, dau_hieu, luc)` trong giao diện `SoNguoi`. `so.py` nhập lại từ đó, không khai lần hai (bài so bằng `is`).
10. **Bản giả**: `gia\m1_nguoi.py` thêm `da_thay_bao_xem`, `khai(..., da_thay=True)`, người lạ ra `KhongBietLaAi`, người chưa thấy ra `ChuaThayBaoXem`. `gia\the_gioi.py` thêm đúng một hàm `nguoi_chua_thay_bao()`, chỉ ca nào cần mới gọi nên mã của các ca khác và băng không lệch. Bộ bài hợp đồng M1 thêm hai ca: `m1_nguoi_chua_thay_dong_bao_thi_nhan_dien_bao_chua_thay`, `m1_da_thay_dong_bao_roi_thi_vao_duoc_goi_lan_hai_khong_doi_gio`; cả hai chạy trên bản giả và bản thật. `test_hop_dong_luat.py` thêm sáu dòng khẳng định cho phần mới của hợp đồng.
11. **Bài 12.27** bỏ hai nhãn mã 12.2, 12.28.

**Tệp sửa**: `loi\nguoi\bang.py`, `loi\nguoi\so.py`, `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`; bài `kiem_thu\p01\nguoi\conftest.py`, `test_cong_mot_ngan.py`, `test_nhan_dien.py`, `test_xem.py` (chỉ nhãn), `kiem_thu\p01\gia\bo_bai_hop_dong.py`, `kiem_thu\p01\hop_dong\test_hop_dong_luat.py`. Không tệp mới ngoài bàn giao này. Không đụng `loi\kho\`, `loi\vet\`, `loi\nguoi\xem.py`, `cong_ngan.py`.

## 3. Đường vượt rào nào, bài nào giữ

Mọi bài dưới đây ở `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`.

| Đường của báo cáo kiểm an toàn | Bài tái hiện | Thấy bị chặn thế nào |
|---|---|---|
| L1: `lot = so.kho.nguoi` hoặc nhập `NGU_CANH_MO_SO`, rồi mở sổ bộ não khác, `mo_xem`, `don_rac`, tạo kho mới, trên kho thật, cổng đang đóng | `test_L1_tu_so_nguoi_khong_lay_ra_duoc_ngu_canh_nao_de_mo_so_mo_xem_don_rac` | Hằng không còn; `so.kho.nguoi` trống; quét đối tượng sổ sâu ba tầng không ra `NguCanhNguoi` nào; đem thứ lấy ra đi `mo_so_bo_nao` (có và không `tao=True`), `mo_he_thong`, `QuyenXem.mo_xem`, `don_rac` (sổ bộ não và sổ hệ thống) đều `TuChoi`, không dòng vết xem nào, không tệp kho nào được tạo; dựng `SoNguoiThat` trên kho mở bằng ngữ cảnh của Chủ cũng `TuChoi` |
| L1, phần giữ lâu dài | `test_L1_chi_so_nguoi_goi_loi_rieng_va_chi_o_ham_mo_so_nguoi` | Quét mọi thư mục sản phẩm: lối riêng có đúng một chỗ định nghĩa (`loi/kho/mo.py`) và một chỗ gọi (`loi/nguoi/so.py`, trong `mo_so_nguoi`); `so.py` chỉ còn một lời gọi `mo.mo_he_thong(`, ở đường dựng Chủ đầu tiên |
| L3, ca 1: lối nối tên `ZeroDuLieu-thu` trỏ vào dữ liệu thật, người khác chủ vào được, `moi` ghi thêm Quản lý vào sổ thật | `test_L3_loi_noi_hay_doi_ten_thanh_kho_thu_khong_mo_duoc_so_nguoi_tren_du_lieu_that` | `mo_so_nguoi` qua lối nối bị từ chối; sổ thật vẫn là kho thật, Quản lý tại máy vẫn `ChuaMo`, `moi` vẫn `ChuaMoNgan`; mở lại bằng đường thật đếm vẫn 2 người |
| L3, ca 2: đổi tên thư mục dữ liệu thật thành tên kho thử | cùng bài trên | Không mở; đổi tên về thì vẫn là sổ thật đó, không thêm ai |
| L3, chiều ngược: kho thử mở bằng tên viết hoa khác hay đường có `..` bị coi là kho thật | `test_L3_kho_thu_mo_bang_ten_viet_hoa_khac_hay_duong_vong_khong_thanh_kho_that` | Ba đường (viết hoa hết, viết thường hết, đường vòng) đều không mở được sổ |
| NÊN SỬA 2: phiên web của Chủ từ cổng ngoài tự gắn Telegram, khoá AI cho mình | `test_gan_loi_vao_cho_chinh_chu_tai_may_gan_luon_tu_ngoai_bi_tu_choi` | `TuChoi`, có vết, không dòng `cua_vao` nào thêm, định danh đó không thành Chủ ở cửa nào |

**Nói thẳng về L3**: hai bài L3 xanh ngay từ trước khi phiên này sửa code, vì rào thật nằm ở tầng kho (phiên 1.6b: gốc phải là đường thật, dấu `che_do` trong tệp). Phần của phiên này là bỏ nốt chỗ Sổ người tự so tên thư mục, để không còn nguồn thứ hai nào nói "đây là kho thử", và giữ đường đó bằng bài ở tầng Sổ người.

**Nói thẳng về L1**: phần "ngữ cảnh do Sổ người dựng sẵn lọt ra" đã đóng. Phần "ai cũng dựng tay được một `NguCanhNguoi` cấp chu" (NÊN SỬA 1) vẫn còn nguyên, là việc của 1.9e (dấu niêm). L2 không đụng.

## 4. Bài cũ đã đổi, từng bài và lý do

1. `test_cong_mot_ngan.py`, `test_kho_thu_chi_la_thu_muc_mang_dung_ten`: THAY bằng `test_kho_thu_hay_kho_that_do_tang_kho_noi_khong_do_ten_thu_muc`. Lý do: bài cũ khẳng định đúng điều câu 237 cấm (nhận ra kho thử chỉ bằng tên thư mục) và gọi hàm `bang.la_kho_thu` mà phiếu bảo bỏ.
2. `test_cong_mot_ngan.py`, `test_kho_thu_nguoi_thu_chi_vao_duoc_qua_cong_tai_may`: bỏ ba dòng cuối. Dòng "Chủ của kho thử từ ngoài nhận `ChuaMo`" trái câu 246, 249. Hai dòng về `moi` (từ ngoài bị từ chối, tại máy được) dời sang bài mới về kho thử, ở đó còn chặt hơn (đủ bốn việc mời, đặt cấp, gắn cửa, cho phép nhóm). Bài nay dùng kho chung của tệp.
3. `test_cong_mot_ngan.py`, `test_kho_that_nguoi_da_co_trong_so_ke_ca_quan_ly_bi_tu_choi_nhu_chua_mo`: dùng kho chung của tệp (Quản lý đủ năm cửa gieo sẵn). Mọi lời khẳng định giữ nguyên.
4. `test_cong_mot_ngan.py`: hàm dùng chung `_quan_ly_du_cua` dời sang `conftest.py` thành `quan_ly_du_cua`.
5. `test_nhan_dien.py`, `test_so_nguoi_that_du_ham_dung_tham_so_cua_giao_dien`: danh sách hàm của giao diện từ ba thành bốn (thêm `da_thay_bao_xem`), vì hợp đồng thêm hàm. Dùng kho chung.
6. `test_nhan_dien.py`, `test_khong_ro_la_ai_thi_cua_nao_cung_tu_choi`, `test_tai_may_chi_dung_khi_vao_cong_tai_may_va_co_chia`, `test_vao_lan_dau_cua_nao_cung_thay_dong_co_dinh_roi_moi_dung_duoc`: dùng kho chung của tệp; thêm khẳng định hai lỗi và hằng dòng báo là đúng đối tượng của hợp đồng M1. Không bỏ khẳng định nào.
7. `test_nhan_dien.py`, bài 12.27: bỏ hai nhãn mã 12.2, 12.28 (phiếu giao).
8. `test_xem.py`, `test_quan_ly_va_anh_xem_duoc_va_co_ghi_vet`: thêm nhãn câu 247.
9. `conftest.py`: `tao_so` tách phần dựng ra hàm `dung_so`; vỏ `SoNguoiChoTheGioi` thêm `da_thay_bao_xem` (cùng cách đổi cổng như `nhan_dien`) và `khai(..., da_thay=True)`.

Không bài nào bị xoá mà không có bài thay, không bài nào bị bỏ qua hay gắn nhãn `cham`.

## 5. Chỗ tự chọn kỹ thuật

- **Bài nhanh lại bằng hai cách.** Một: đồ dùng `chung` (phạm vi tệp bài) dựng một kho thật và một kho thử một lần cho mỗi tệp, cho các bài không đổi người, vai, cửa đã có. Hai: kết nối của kho trong `tmp_path` chạy `PRAGMA synchronous=OFF` (hàm `khong_cho_dia` ở `conftest.py`), nên mỗi lần ghi vết không chờ đĩa. Cách hai đem lại phần lớn mức giảm (bài quét từ 1,9 giây xuống 0,16). Nó chỉ đặt trên kết nối của bài, không đụng code sản phẩm; không bài nào của lát này kiểm việc dữ liệu còn sau khi mất điện. Điều phối không muốn bài chạy khác cài đặt thật ở điểm này thì bỏ một dòng gọi, thư mục bài khi đó khoảng 8 giây.
- `SoNguoiThat.__init__` từ chối kho không do lối riêng mở. Phiếu không viết chữ này; chọn vì đó là cách duy nhất giữ `so.kho.nguoi` luôn trống.
- Gắn lối vào cho chính Chủ từ ngoài: ném `TuChoi` trần (không phải `ChuaMoNgan`, vì không phải việc của cổng một ngăn), ghi vết loại `tu_choi_vao`.
- `so.py` có `__all__` để ba tên nhập lại từ hợp đồng vẫn là tên công khai của tệp.
- Bản giả ghi giờ đã thấy là 0 cho người khai mặc định.
- Tên: `nguoi_chua_thay_bao` (thế giới giả), `chung`, `dung_so`, `quan_ly_du_cua`, `noi_thu_muc`, `khong_cho_dia` (đồ dùng bài).

## 6. Chờ điều phối

1. **Cửa khách của kho thử khi dấu hiệu nói tại máy và có chìa.** Nền kỹ thuật (mục 2 và M1, bản sửa 5) viết "cửa khách của kho thử trả `ChuaMo` như ở kho thật". Code hôm nay: khách ở cửa khách của kho thử nhận `ChuaMo` ở mọi cổng, TRỪ khi dấu hiệu mang cổng tại máy kèm chìa tại máy; khi đó vẫn tra hồ sơ như trước phiên này. Không kênh khách thật nào đưa được dấu hiệu như vậy; chỉ vỏ đổi cổng của bài làm. Phiên không đóng nhánh này vì đóng thì thế giới giả cắm Sổ người thật không nhận được khách, bộ bài hợp đồng M1 và băng trên bản thật đỏ, mà phiếu bảo giữ vỏ ở phiên này. Bài mới khẳng định `ChuaMo` cho bốn kiểu dấu hiệu còn lại. Đề nghị: 1.9d, phiên thay vỏ bằng kho thật với nguồn `ngan_da_xong` gán đè, đóng luôn nhánh này (đổi `_cho_vao(False, tai_may)` ở cửa khách thành chỉ hỏi `ngan_da_xong`).
2. **Việc của chính Chủ trên kho thử từ ngoài.** Chủ vào kho thử từ Telegram, Zalo thì `nhan_dien` nhận, nhưng `tao_bo_nao`, `khoa_nguoi`, `thu_hoi_cua_vao` từ ngữ cảnh đó vẫn bị `ChuaMoNgan`, vì trên kho thử mọi việc đổi sổ chỉ ở cổng tại máy (không đổi so với trước phiên). Phiếu nói "thêm đúng một nhánh" nên giữ chặt. Đợt dùng thử cần Chủ khoá người hay thu hồi cửa từ điện thoại thì phải có quyết định riêng.
3. **Gắn lối vào cho chính Chủ tin ô `tai_may` của ngữ cảnh người bấm.** Ngữ cảnh dựng tay với `tai_may=True` và mã Chủ vẫn qua, cho tới khi 1.9e có dấu niêm. Bài của phiên dùng ngữ cảnh do `nhan_dien` trả.

## 7. Để lại cho phiên sau

- **1.9c**: `QuyenXem` chưa đổi. `so.kho` là kho do lối riêng mở, ô `nguoi` trống; `QuyenXem(so.kho, so.so_vet)` vẫn dựng được như cũ. `test_xem.py` chưa dùng kho chung: mỗi bài dựng `canh` riêng, khoảng 0,1 giây mỗi bài.
- **1.9d**: điểm chờ 1 ở trên; vỏ `SoNguoiChoTheGioi` nay có thêm `da_thay_bao_xem` và tham số `da_thay`, thay vỏ thì giữ hai thứ đó để hai ca mới của bộ bài hợp đồng còn chạy. Bài quét mọi đường (`test_quet_moi_duong_va_cua_vao_co_duong_moi_la_tu_them`) chưa đổi.
- **1.9e**: `dung_chu_dau_tien` vẫn dựng tay một ngữ cảnh cấp chu để gọi `mo.mo_he_thong(..., tao=...)`; đó là chỗ duy nhất trong `loi\nguoi\` còn chữ `cap="chu"` (bài L1 giữ). Bản giả `SoNguoiGia` chưa đóng dấu gì.
- **Lát 1.10 trở đi**: cửa vào phải bắt `ChuaThayBaoXem` và `KhongBietLaAi` từ `loi.hop_dong.m1_nguoi`; gọi `mo_so_nguoi` và `dung_chu_dau_tien` kèm `ky` khi đã có khoá của lõi (sổ đã ký thì không mở lại được mà thiếu `ky`).

## 8. Số lần gọi công cụ

Khoảng 34 lần lúc ghi bàn giao này (trần 45). Dừng ở chỗ sạch: hai tầng xanh, đã ghi git.
