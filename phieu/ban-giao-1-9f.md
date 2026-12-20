---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.9f: đóng năm đường vượt rào mới M1 tới M5 của lượt kiểm an toàn thứ hai

**Kết quả: cả năm đường M1 tới M5 đã có bài tái hiện đúng cách người kiểm chạy, đỏ trên code cũ, xanh sau khi sửa. Còn hai chỗ của M2 chưa so gốc vì nằm ở tệp ngoài mục 7 (kê ở mục "Chờ điều phối"), và `xuat` vẫn mang ô `dau` vì `chung.py` ngoài mục 7 (chữ đó nay không dùng lại được).**

Năm lần ghi git, lời ghi đều bắt đầu `1.9: `: `f0b22f9` (M3, M4, M5), `30ebb73` (M2), `862e276` (M1 và NÊN SỬA 1), `184b2b2` (ô gạch dưới), và lần ghi bàn giao này. Mỗi lần ghi đều qua móc tầng ghi, xanh.

Dòng kết quả, chạy thật sau lần ghi code cuối:
- `uv run dung/kiem.py ghi`: `1556 passed, 2 skipped`, "Tầng ghi: xanh trong 37.4 giây (trần 60)".
- `uv run dung/kiem.py lat 1.9`: "Lát 1.9: xanh (37.7 giây)", bảng phủ 82 mục đã tới, 0 chỗ đỏ.
- `lat 1.6`: "Lát 1.6: xanh (37.4 giây)". `lat 1.7`: "Lát 1.7: xanh (37.3 giây)". `lat 1.8`: "Lát 1.8: xanh (37.5 giây)".
- Trước phiên: 1.534 bài. Thêm 24 bài (15 của M3, 1 của M5, 8 ở tệp mới). Hai bài bỏ qua: em chưa soát tên; khả năng cao là hai ca "tên ngắn 8.3" của M3, chúng tự bỏ qua khi ổ chứa thư mục tạm không đặt tên ngắn. Chạy `pytest -k ngan_8_3` thẳng thì cả hai chạy và xanh.

## Từng đường

### M3. Ghi cấu hình bằng tên tệp viết khác đi
- Bài tái hiện (`kiem_thu\p01\kho_du_lieu\test_cau_hinh.py`): `test_M3_ten_tep_viet_khac_di_van_la_da_co_tep_cau_hinh_khong_nguoi_thi_khong_ghi` (7 cách viết nhân 2 cảnh: còn bản đang dùng, chỉ còn bản `.truoc`): `CAU_HINH.JSON`, `Cau_Hinh.Json`, `cau_hinh.json.`, `cau_hinh.json ` (dấu trắng cuối), `cau_hinh.json. .`, `CAU_HINH.JSON.`, tên ngắn 8.3 lấy từ Windows. `test_M3_chu_ghi_bang_ten_viet_khac_hoa_thuong_thi_van_la_mot_tep_ten_khong_doi`.
- Chặn ở `loi\kho\cau_hinh.py`, hàm mới `_duong_that`, gọi ở đầu `ghi_cau_hinh` và `da_co_cau_hinh`: tên kết thúc bằng chấm hay dấu trắng, tên mang dấu ngã hay dấu hai chấm bị từ chối; tên trùng một tệp đang có (so không phân biệt hoa thường, hoặc hệ tệp nói cùng một tệp) đổi về đúng tên trên đĩa; `da_co_cau_hinh` so không phân biệt hoa thường.
- Còn sót: khi chỉ còn bản `.truoc` mà Chủ (có ngữ cảnh) ghi bằng tên viết hoa thì tệp mới mang tên viết hoa đó. Có người, có quyền, nên không phải đường vượt rào; chỉ là tên không đẹp.

### M4. Dấu niêm nằm trong chữ in ra
- Bài: `kiem_thu\p01\nguoi\test_lot_moi_luot_hai.py::test_M4_dau_khong_hien_trong_chu_in_ra_va_ban_dung_lai_tu_chu_do_khong_dung_duoc`: `repr`, `str`, chuỗi định dạng, dòng nhật ký `"lượt hỏng với %r"` không còn dấu; bản dựng lại từ chữ in ra, từ dữ liệu thô của `xuat` (còn đủ ô `dau`), `dataclasses.replace`, `copy`, `deepcopy` đều bị `kiem_dau`, `mo.can_nguoi`, `mo.mo_he_thong`, `tao_bo_nao` từ chối.
- Chặn ở `loi\hop_dong\m1_nguoi.py`: ô `dau` khai `dataclasses.field(default=None, repr=False)`; máy dấu (`_may_dau`) nhớ ĐÚNG ĐỐI TƯỢNG nó đã đóng dấu (sổ theo số danh tính, tham chiếu yếu), `kiem_dau` chỉ nhận đúng đối tượng đó.
- Còn sót, báo rõ: `xuat` của `loi\hop_dong\chung.py` vẫn đưa ô `dau` ra (tệp ngoài mục 7, em không sửa). Chữ đó không dùng lại được vì phép kiểm đòi đúng đối tượng, có bài. `LocNhatKy` không sửa.
- Hệ quả cho lát sau: ngữ cảnh không chép được. Mọi bản chép (`replace`, `copy`, `pickle`, đọc lại từ dữ liệu thô) bị từ chối; muốn sang bộ não khác thì gọi `so.theo_bo_nao`.

### M5. Khách xin xoá với mã khách bịa kèm mã việc
- Bài (`kiem_thu\p01\vet\test_rut_gon_vet.py`): `test_M5_ma_khach_bia_kem_ma_viec_khong_bo_duoc_chu_dong_doi_quyen_va_dong_the_tien`.
- Chặn ở `loi\vet\so.py`, `xoa_chu`: bỏ hẳn tham số `viec`; lý do `khach_xin_xoa` chỉ nhận dòng mà ô `nguoi` là đúng mã khách đó, một dòng khác là từ chối cả lời gọi.
- Để lại: lối theo mã việc để lát 12.18 đề nghị khi có hồ sơ khách. Sổ vết vẫn không biết khách có thật hay không (mã khách bịa thì không có dòng nào mang ô `nguoi` đó, nên không bỏ được gì).

### M2. Dấu không gắn với gốc
- Bài (`test_lot_moi_luot_hai.py`): `test_M2_ngu_canh_do_so_nguoi_cua_goc_khac_dong_dau_bi_tu_choi_o_tung_tang_cua_goc_that`: ba ngữ cảnh lạ (Chủ kho thử vào từ Telegram, Chủ kho thử tại máy, Chủ của một gốc thật khác; Chủ của ba gốc mang CÙNG mã, nặng hơn ca người kiểm chạy) nhân 30 lời gọi trên gốc thật, sau mỗi lời gọi chụp lại mọi bảng và mọi tệp. `test_M2_quet_moi_cho_kiem_dau_dong_dau_cua_san_pham_deu_dua_goc_du_lieu`: bài quét kê đúng từng chỗ còn gọi phép kiểm mà không đưa gốc.
- Chặn ở: `m1_nguoi.py` (`dong_dau(ngu_canh, goc)`, `kiem_dau(ngu_canh, goc)`, dấu phủ thêm gốc; lời từ chối "ngữ cảnh do Sổ người của gốc dữ liệu khác đóng dấu"); `loi\kho\mo.py` (`can_nguoi(nguoi, goc)`, `mo_kho` đưa `noi.goc_that()`, `Kho` thêm ô `goc`); `cau_hinh.py` (gốc của cấu hình là thư mục thật chứa tệp); `loi\vet\so.py` (`_chu` so `self.kho.goc`); `loi\nguoi\xem.py` và mọi hàm của `loi\nguoi\so.py` nhận ngữ cảnh. Sổ người đóng dấu kèm `self._kho.goc`; `dung_chu_dau_tien` kèm `noi.goc_that()`.
- Thùng rác: bốn hàm của `rac.py` gọi `can_nguoi` trần rồi mở sổ bằng `mo`, nên bị chặn ở lần mở sổ, trước khi đổi gì (bài thấy đúng lời "gốc dữ liệu khác", không tệp nào đổi). Kho khoá: `mo_kho_khoa` cũng đi qua `mo_kho`.
- **Còn sót, chờ điều phối:** `kho_khoa.tao_chia` và `doi_khuon.khoi_phuc_truoc_doi` chỉ gọi `can_nguoi(nguoi)` trần rồi làm việc thẳng trên tệp, nên CHƯA so gốc. Hai tệp `loi\kho\kho_khoa.py`, `loi\kho\doi_khuon.py` ngoài mục 7. Sửa: mỗi tệp một dòng, `can_nguoi(nguoi, noi.goc_that())`. Bài M2 kê đúng hai tên này trong `CHUA_SO_GOC`; sửa xong thì bài đỏ để gỡ tên.
- Dấu không gắn gốc (gọi `dong_dau` không đưa gốc) vẫn có, chỉ hàm giúp của bài dùng (`kiem_thu\conftest.py`), và được mọi gốc nhận. Bài quét giữ: sản phẩm gọi `dong_dau` đúng 4 chỗ, chỗ nào cũng đưa gốc.

### M1. Ngữ cảnh có dấu thật của Chủ lấy bằng hàm công khai
- Bài (`test_lot_moi_luot_hai.py`):
  - Đường 1: `test_M1_duong_1_tren_kho_that_khong_mo_duoc_so_nguoi_thu_hai_va_so_nguoi_chung_khong_mo_phien`. Mở Sổ người thứ hai với khoá băm `b"z" * 32` hay hàm sinh mã khác: từ chối; dựng `SoNguoiThat` thứ hai trên chính `Kho` đang mở: từ chối; Sổ người không còn `mo_phien`, `kho`, `so_vet`; `LoiDangNhap` không dựng tay được; đóng kho của Sổ người đang chạy rồi mở lại: vẫn từ chối.
  - Đường 2: `test_M1_duong_2_goc_moi_cua_ke_gian_mang_ma_chu_that_khong_ra_ngu_canh_dung_duoc_tren_so_that`. Gốc mới, `sinh_ma` trả đúng mã Chủ và mã bộ não thật, mở phiên, nhận diện ra ngữ cảnh có dấu; đem sang sổ thật: `them_cua_vao`, `tao_bo_nao`, `khoa_nguoi`, `theo_bo_nao`, `mo_xem`, `mo_he_thong` đều từ chối vì gốc khác, sổ thật không thêm dòng nào.
  - Đường 3: `test_M1_duong_3_kho_bi_sua_o_che_do_bang_replace_khong_tang_nao_nhan`. `dataclasses.replace(kho, che_do="thu")`, bản chép: `SoNguoiThat`, `la_kho_thu`, `don_wal`, `SoVetThat` đều từ chối; gán đè ô kho của Sổ người bằng bản đã sửa thì câu hỏi "thử hay thật" bị từ chối, không thành kho thử.
  - Bài quét: `test_M1_quet_chua_tep_san_pham_nao_mo_so_nguoi_dung_chu_hay_dung_loi_dang_nhap`.
- Chặn ở:
  - (a) `loi\nguoi\so.py`: lớp mới `LoiDangNhap` mang `mo_phien`; `SoNguoiThat` không còn hàm đó, `DUONG` bỏ dòng `mo_phien`. `mo_so_nguoi` trả `(Sổ người, lối đăng nhập)`. `LoiDangNhap` đòi một vật chỉ `mo_so_nguoi` cầm, thiếu thì từ chối.
  - (b) `loi\kho\mo.py`, `mo_he_thong_cho_so_nguoi`: mỗi gốc chỉ MỘT lần mở trong một tiến trình, kể cả khi kho lần một đã đóng. `SoNguoiThat.__init__`: mỗi `Kho` chỉ một Sổ người.
  - (c) `mo.py` giữ sổ các `Kho` nó đã trả theo danh tính đối tượng (`la_kho_da_mo`); `la_kho_thu`, `don_wal`, `SoNguoiThat`, `SoVetThat` chỉ nhận đúng đối tượng đó.
  - Thêm theo sửa đề nghị: `so.kho`, `so.so_vet` thành `so._kho`, `so._so_vet`.
- Còn sót: mọi thứ gạch dưới (`mo._SO_NGUOI_DA_MO`, `so._CHI_LUC_MO_SO`, `so._kho`, `so._cong`) vẫn với tới được từ code cùng tiến trình cố ý; cái giữ ở đó là bài quét, như trang chi tiết đã nhận. Em không làm "một tiến trình một gốc" (bài của mọi lát dùng nhiều gốc tạm trong một lần chạy); thay vào đó dấu gắn gốc. Bài "máy chủ không dựng hai `NoiDuLieu`" của phiếu 1.10 vẫn nên có. `dung_chu_dau_tien` vẫn công khai: trên gốc đã có người thì từ chối, trên gốc khác thì ngữ cảnh ra không dùng được ở gốc thật.

## Lát 1.10, 1.11 phải gọi thế nào

- Lối khởi động (`loi\may_chu\`, lát 1.10), đúng một lần cho một gốc: `so, dang_nhap = mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach=..., thanh_vien_nhom=..., ky=...)`. Lần hai trong cùng tiến trình bị từ chối, kể cả sau khi đóng kho; hỏng giữa chừng thì phải khởi động lại tiến trình.
- `so` đưa cho mọi tầng. `dang_nhap` chỉ đưa cho tầng đăng nhập (`loi\nguoi\dang_nhap\`, lát 1.11), không cất vào chỗ tầng khác với tới.
- Tầng đăng nhập, SAU khi đã biết chắc là ai (mật khẩu, hai lớp, mã một lần): `dang_nhap.mo_phien(ma_nguoi, dau_hieu, thiet_bi, luc)`, bốn tham số như cũ, trả mã phiên. Rồi `so.nhan_dien("web", dau_hieu, luc)` như cũ.
- Bài quét đang giữ: `mo_phien` chỉ được gọi dưới `loi\nguoi\dang_nhap\` và `loi\may_chu\`; `mo_so_nguoi`, `dung_chu_dau_tien` chỉ dưới `loi\may_chu\`; `SoNguoiThat(...)`, `LoiDangNhap(...)`, `mo_he_thong_cho_so_nguoi(...)` không tệp nào ngoài `so.py`, `mo.py` gọi.
- Tầng mới nhận `NguCanhNguoi`: gọi `kiem_dau(nguoi, goc)` hoặc `mo.can_nguoi(nguoi, noi.goc_that())`, luôn đưa gốc. Gọi trần là đỏ ở bài quét M2.
- Không chép, không cất ngữ cảnh qua lượt: bản chép bị từ chối ở mọi tầng.
- Bản thử (`--thu`) vẫn nên là một lần chạy riêng. Nếu một tiến trình cầm cả hai gốc thì ngữ cảnh của gốc này không dùng được ở gốc kia, trừ hai chỗ chưa so gốc ở trên.
- Bài của lát sau cần mở lại Sổ người trên cùng gốc: `khoi_dong_lai(noi)` ở `kiem_thu\p01\nguoi\conftest.py` (gán đè của bài, sản phẩm không có).

## NÊN SỬA đã làm thêm

- NÊN SỬA 1: `_duoc_doi` của `so.py` đòi `tai_may` khi người đích khác Chủ, ở kho thật cả khi ngăn đã xong (từ chối có vết). Bài `test_kho_that_ngan_xong_roi_thi_moi_dat_cap_gan_cua_cho_nguoi_khac_van_chi_khi_chu_ngoi_tai_may`: cổng do bài gán đè, nhưng Chủ vào từ Telegram và từ cổng ngoài của web, nên gán đè không che điều này. Lấy bớt quyền từ ngoài vẫn làm được.
- NÊN SỬA 5, một phần: `so.kho`, `so.so_vet` thành ô gạch dưới.

## NÊN SỬA không làm

- 2a (sổ đã ký hạ về chưa ký), 2b (hạ `user_version` về 2): người kiểm không đề nghị sửa code ở đây mà đề nghị bài "máy chủ không dựng Sổ vết thiếu hàm ký" ở lát 1.10, ghi vào danh sách hở, và phiên 1.8f neo số khuôn. Không có khoá thì em không thấy cách sửa nào thật. Chưa làm.
- 4 (`don_rac` chỉ nhận Sổ vết thật): `loi\kho\rac.py` ngoài mục 7. Chưa làm.
- 5 phần còn lại (`KhoKhoa.nd` công khai): `kho_khoa.py` ngoài mục 7.
- 3 (thư mục chìa), 6, 7, 8, hàm che, nhóm chat, phần giữ chìa: không thuộc phiên này.

## Bài cũ đã đổi, từng bài và lý do

- `vet\test_rut_gon_vet.py` (1.8c), luật M5:
  - `test_xoa_chu_dau_vao_sai_va_ly_do_ngoai_danh_sach_thi_tu_choi`: bỏ ba ca đưa `viec`, thêm ba ca đòi `TypeError` khi đưa `viec`.
  - `test_khach_xin_xoa_bo_chu_ngay_ca_dong_5_nam_...`: chỉ còn hai dòng mà ô `nguoi` là khách đó; dòng thẻ của việc phục vụ khách nay còn nguyên chữ.
  - `test_khach_xin_xoa_ma_dong_khong_phai_cua_khach_do_va_khong_trong_danh_sach_thi_tu_choi` đổi tên thành `..._thi_tu_choi_ke_ca_khi_kem_ma_viec`: ca "nằm trong danh sách mã việc thì nhận" thành ca từ chối.
- `nguoi\test_dau_niem.py::test_hop_dong_khong_co_ham_dat_khoa_khong_co_ham_doc_khoa`: tên hàm trong của máy dấu đổi (`_dong_dau`, `_khop_dau`), hai hàm công khai nhận thêm `goc`.
- `nguoi\test_dau_niem_tung_tang.py`: cảnh `_canh` đặt tệp cấu hình ở đúng gốc dữ liệu (dấu gắn gốc), `_chup` bỏ danh sách tên thư mục cấu hình riêng (đã nằm trong danh sách tệp của gốc); hai dòng về `mo_phien` trỏ sang `LoiDangNhap.mo_phien`.
- `nguoi\test_cong_mot_ngan.py`: `test_mo_phien_la_ham_cong_khai_di_qua_cong_mot_ngan` đổi tên thành `test_mo_phien_cua_loi_dang_nhap_di_qua_cong_mot_ngan`, gọi qua lối đăng nhập, mọi ca giữ nguyên; bảng tham số của bài quét cổng bỏ dòng `mo_phien` (hàm không còn trong `DUONG`); bài quét xếp loại thêm `LoiDangNhap.mo_phien` loại `doi_nguoi_khac` và lớp `LoiDangNhap` vào `_canh_quet`; bài L3 đếm người trên sổ đang mở thay vì mở Sổ người thứ hai; `_dem_nguoi` và bài "sổ đã ký không mở lại thiếu ky" dùng `khoi_dong_lai` (bài sau còn đòi thêm đúng lời "chữ ký").
- `nguoi\conftest.py`: `dung_so` nhận hai thứ từ `mo_so_nguoi`, thêm `s.dang_nhap`; thêm `khoi_dong_lai`. Bảy tệp bài của lát 1.9 đổi `so.kho`, `so.so_vet` thành ô gạch dưới.
- Không bài nào bị xoá hay bỏ qua.

## Chỗ tự chọn kỹ thuật

- Dấu gắn gốc bằng cách phủ gốc vào HMAC và nhớ gốc cạnh đối tượng đã đóng dấu, không thêm ô vào `NguCanhNguoi` (không đổi khuôn hợp đồng, băng một ngày mẫu không đổi).
- Phép kiểm theo danh tính đối tượng là chặt hơn chữ "HMAC trên mọi ô còn lại" của Nền kỹ thuật: HMAC vẫn được tính và so, thêm điều kiện đúng đối tượng. Em chọn vì đó là cách duy nhất trong tệp được đụng làm chữ của `xuat` hết dùng được.
- Chốt "một gốc một lần mở trong một tiến trình" là chốt cứng, không nhả khi đóng kho: nếu nhả thì đóng kho của Sổ người đang chạy rồi mở sổ khác với khoá tự chọn lại ra lối đăng nhập mới.
- `mo_kho` nay gọi `noi.goc_that()` trước khi xét loại kho và quyền: gốc không phải đường thật bị từ chối sớm hơn, cùng lời.

## Chờ điều phối

1. Hai dòng ở `loi\kho\kho_khoa.py` (`tao_chia`) và `loi\kho\doi_khuon.py` (`khoi_phuc_truoc_doi`) để M2 kín ở mọi tầng.
2. `xuat` bỏ ô `dau` ở `loi\hop_dong\chung.py`, nếu anh muốn chữ đó không đi ra hẳn.
3. `don_rac` đòi Sổ vết thật ở `loi\kho\rac.py` (NÊN SỬA 4).
4. Phiếu 1.10, 1.11 và trang chi tiết đang viết `mo_phien` là hàm của Sổ người: cần đổi theo mục "phải gọi thế nào". Danh sách hở cần thêm: hai chỗ chưa so gốc, `xuat` còn mang dấu, sổ đã ký hạ về chưa ký và hạ số khuôn.
5. NÊN SỬA 1 em làm theo lời giao (chỉ tại máy). Câu hỏi 3 của người kiểm có phương án gõ mã trên thẻ; nếu chủ dự án chọn khác thì đổi một khối trong `_duoc_doi`.

## Số lần gọi công cụ

Khoảng 27, tính cả lần ghi bàn giao.
