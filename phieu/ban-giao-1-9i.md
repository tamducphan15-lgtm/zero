# Bàn giao phiên nối 1.9i (lát 1.9, bước 17: hàm hẹp của lối đăng nhập)

Ngày 20/12/2026. Lần ghi git của code và bài: `b4e88fc`. Chỉ làm bước 17 của phiếu 1.9. Bước làm xong đủ các gạch; các chỗ còn thiếu cho lát 1.11 nằm ở mục "Chờ điều phối".

## Kết quả chạy thật

- `uv run dung/kiem.py ghi`: `1652 passed, 2 skipped`, "Tầng ghi: xanh trong 41.9 giây (trần 60)".
- `uv run dung/kiem.py lat 1.9`: "Lát 1.9: xanh (42.3 giây)", bảng phủ 0 chỗ đỏ.
- `lat 1.6`, `lat 1.7`, `lat 1.8`: cả ba xanh (42.2, 42.2, 42.3 giây).
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Bài mới thêm 12 (10 ở `test_loi_dang_nhap.py`, 1 ở `test_dau_niem_tung_tang.py`, 1 ở `test_doi_khuon_0002.py`). Hai bài `ngan_8_3` tự bỏ qua như thường.

## Đã làm, theo từng gạch của bước 17

**Tệp đụng**: `loi\nguoi\so.py`, `loi\nguoi\bang.py` (chỉ lời ghi đầu tệp), `loi\kho\doi\he_thong\0004_dang_nhap.sql` (mới), `kiem_thu\p01\nguoi\test_loi_dang_nhap.py` (mới), `conftest.py`, `test_cong_mot_ngan.py`, `test_dau_niem_tung_tang.py`, `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py`. Không đụng hợp đồng, bản giả, `loi\kho\*.py`, `loi\vet\`.

### Khoá mã hoá đi vào bằng tham số

`mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach=None, thanh_vien_nhom=None, ky=None, khoa_dang_nhap=None)`.

- `khoa_dang_nhap`: đúng 32 byte kiểu `bytes`, hoặc trống. Sai cỡ, sai kiểu, hay trùng khoá băm thì `TuChoi`, TRƯỚC khi mở kho (lần mở duy nhất của gốc chưa bị dùng).
- Khoá nằm trong sổ kín `_KHOA_CUA_LOI` theo danh tính đối tượng lối đăng nhập. Không ở ô nào của lối hay của Sổ người, không hàm nào trả ra.
- Trống thì bốn hàm cất, đọc băm mật khẩu và bí mật hai lớp từ chối (lời lỗi có chữ "khoá mã hoá đăng nhập"), trước khi tra ai. Các hàm còn lại không cần khoá này.
- `so.py` không nhập, không gọi tệp khoá của lõi (bài của lát 1.6 và một dòng trong bài mới giữ).
- Mã hoá: AES-256-GCM của thư viện `cryptography` (đã có trong `pyproject.toml`, nhập trong hàm như `kho_khoa.py`). Gói = 12 byte số dùng một lần + bản mã; dữ liệu kèm là `<tên bảng>\0<mã người>`, nên gói của người này chép sang dòng người khác hay bảng khác thì không giải được.

### Mười bốn hàm mới của `LoiDangNhap`

Ai gọi: chỉ tầng đăng nhập (`loi\nguoi\dang_nhap\`, lát 1.11) và lối khởi động (`loi\may_chu\`, lát 1.10), trên đúng đối tượng `mo_so_nguoi` đã trả. Vật giả, `object.__new__`, bản `copy`, chính Sổ người: `TuChoi`. Luật chung: mã người sai KIỂU (không phải chuỗi, kể cả đưa nguyên một ngữ cảnh) thì `TuChoi`; mã lạ, mã sai khuôn, người đã bị khoá, và người khác Chủ trên kho thật khi ngăn chưa xong thì "trả như không có gì" ghi ở cột cuối.

| Hàm | Trả gì | Người không có, bị khoá, hay bị cổng chặn |
|---|---|---|
| `dat_mat_khau(nguoi, bam, luc)` | `None`. Cất chuỗi băm (đã mã hoá), thay chuỗi cũ; vết `doi_cai_dat` | `None`, không cất, không vết |
| `so_mat_khau(nguoi, ham_so)` | `bool`. Gọi `ham_so(chuỗi băm đã cất)`; chỉ khi hàm trả đúng `True` mới là đúng | `False`, `ham_so` không được gọi |
| `dat_bi_mat_hai_lop(nguoi, bi_mat, luc)` | `None`. Cất bí mật (đã mã hoá) và bật ô `nguoi.hai_lop`, cùng giao dịch; vết `doi_cai_dat` | `None` |
| `so_hai_lop(nguoi, ham_so)` | `True`, `False`, hoặc `None` khi người này chưa có bí mật | `None`, `ham_so` không được gọi |
| `dat_ma_du_phong(nguoi, cac_ma, luc)` | `None`. 1 tới 20 mã khác nhau; mã cũ chưa dùng hết hiệu lực; vết `doi_cai_dat` | `None` |
| `dung_ma_du_phong(nguoi, ma, luc)` | `bool`. Đúng và chưa dùng thì đúng, hết hiệu lực ngay | `False` |
| `ghi_lan_sai(theo, gia_tri, luc)` | `int`, số lần sai đang đếm. `theo` là `nguoi` hoặc `dia_chi` | Không tra sổ: chuỗi nào cũng đếm như nhau |
| `lan_sai(theo, gia_tri)` | `(số lần, giờ lần sai cuối)`; chưa đếm thì `(0, None)` | như trên |
| `bo_lan_sai(theo, gia_tri)` | `None`. Đưa bộ đếm về 0 | như trên |
| `cat_cap_lai(nguoi, ma, luc)` | `None`. Cất bản băm của mã; đường dẫn cũ chưa dùng của người đó hết hiệu lực; vết `doi_cai_dat` | `None`, không cất |
| `dung_cap_lai(ma, luc)` | mã người, hoặc `None`. Còn hạn 24 giờ, chưa dùng; dùng một lần; đem thử lúc quá hạn cũng hết hẳn | `None` |
| `cham_phien(phien, luc)` | `bool`. Đẩy `luc_cuoi` lên `luc` (không lùi) | `False` |
| `thu_hoi_phien(nguoi, luc, phien=None)` | `int`, số phiên vừa thu hồi. Có `phien`: một phiên; trống: mọi phiên còn sống của người đó. Vết `doi_quyen` khi có phiên bị thu hồi | `0`. Không qua cổng một ngăn vì chỉ lấy bớt |
| `ghi_dang_nhap(nguoi, duoc, luc, ly_do=None)` | `None`. Một dòng vết loại `dang_nhap`, cửa `web` | Lần không đạt: ghi là "không rõ là ai", không chép mã bên gọi đưa. Lần đạt mà người không có trong sổ: `TuChoi` |

Hằng công khai của `so.py`: `HAN_PHIEN` (30 ngày, mili giây), `HAN_CAP_LAI` (24 giờ), `LY_DO_HONG` (`sai_mat_khau`, `sai_hai_lop`, `khoa_tam`, `khong_ro_ai`, `chua_mo`), `THEO_KHOA_TAM`. Lần đăng nhập không đạt phải mang một lý do trong `LY_DO_HONG`, lần đạt không mang lý do: chữ tự do không có đường vào vết.

### Hạn và thu hồi phiên

- `nhan_dien` ở cửa web: phiên đã thu hồi hoặc `luc - luc_cuoi > HAN_PHIEN` thì `KhongBietLaAi`, có vết `tu_choi_vao`. Hợp đồng không thêm ô (bài giữ).
- `khoa_nguoi`: đổi trạng thái người và thu hồi mọi phiên của người đó trong cùng một giao dịch (bài chặn bước thu hồi bằng một trigger của bài, thấy người chưa bị khoá).
- `nhan_dien` không tự chạm phiên: cửa vào gọi `cham_phien(ngu_canh.phien, luc)` sau mỗi lượt.

### Khuôn năm bảng mới (để lần khoá kế ghi vào Nền kỹ thuật)

Tệp `loi\kho\doi\he_thong\0004_dang_nhap.sql`, chỉ kho hệ thống, đứng ngoài hợp đồng M1 như `bo_nao_mac_dinh`. Mọi bảng `STRICT`. Không dòng nào bị xoá.

```sql
CREATE TABLE mat_khau (nguoi TEXT PRIMARY KEY, bam_ma_hoa BLOB NOT NULL, luc INTEGER NOT NULL) STRICT;
CREATE TABLE hai_lop (nguoi TEXT PRIMARY KEY, bi_mat_ma_hoa BLOB NOT NULL, luc INTEGER NOT NULL) STRICT;
CREATE TABLE ma_du_phong (nguoi TEXT NOT NULL, ma_bam TEXT NOT NULL, luc_tao INTEGER NOT NULL, luc_het INTEGER,
  PRIMARY KEY (nguoi, ma_bam)) STRICT;
CREATE TABLE khoa_tam (khoa TEXT PRIMARY KEY, so_lan_sai INTEGER NOT NULL, luc_dau INTEGER NOT NULL,
  luc_cuoi INTEGER NOT NULL) STRICT;
CREATE TABLE cap_lai (ma_bam TEXT PRIMARY KEY, nguoi TEXT NOT NULL, luc_tao INTEGER NOT NULL, luc_het INTEGER) STRICT;
CREATE INDEX cap_lai_theo_nguoi ON cap_lai (nguoi) WHERE luc_het IS NULL;
```

- `bam_ma_hoa`, `bi_mat_ma_hoa`: gói AES-256-GCM như trên.
- `ma_du_phong.ma_bam`: HMAC-SHA-256 với khoá băm của Sổ người, nhãn `ma_du_phong`, trên `<mã người>\0<mã>`.
- `cap_lai.ma_bam`: cùng cách, nhãn `cap_lai`, trên mã thô.
- `khoa_tam.khoa`: cùng cách, nhãn `khoa_tam:nguoi` hoặc `khoa_tam:dia_chi`, trên giá trị thô. Địa chỉ không nằm trong kho ở dạng đọc được.
- `luc_het`: giờ dòng hết hiệu lực (đã dùng, bị bộ mới thay, hay đem thử lúc quá hạn).

## Mỗi luật an toàn một bài (`test_loi_dang_nhap.py`, trừ chỗ ghi khác)

| Luật | Bài |
|---|---|
| Chỉ chạy trên đúng đối tượng đã phát; lối của gốc khác chỉ làm trên sổ của nó | `test_ham_nao_cua_loi_dang_nhap_cung_chi_chay_tren_dung_doi_tuong_mo_so_nguoi_da_phat` (tự liệt kê mọi hàm công khai của lớp; hàm mới chưa có tham số thử là đỏ) |
| Khoá đi vào bằng tham số; trống thì từ chối | `test_khoa_ma_hoa_dang_nhap_di_vao_bang_tham_so_trong_thi_cac_ham_cat_doc_tu_choi` |
| Băm và bí mật không ra khỏi Sổ người; dò từng byte mọi tệp dưới gốc (kể cả WAL); `repr`, ô của đối tượng, vết, lời lỗi | `test_bam_mat_khau_va_bi_mat_hai_lop_khong_ra_khoi_so_nguoi_tep_kho_chi_co_dang_da_ma_hoa` |
| Không lộ ai có trong sổ | `test_nguoi_khong_co_trong_so_hay_da_bi_khoa_thi_tra_nhu_khong_co_gi` |
| Thu hồi và hạn có hiệu lực ngay | `test_phien_qua_han_hay_da_thu_hoi_thi_nhan_dien_tu_choi_ngay`, `test_khoa_nguoi_thu_hoi_moi_phien_cua_nguoi_do_trong_cung_giao_dich` |
| Dòng vết `dang_nhap` (câu 242), không chứa mật khẩu, mã, định danh thô | `test_moi_lan_dang_nhap_dat_hay_khong_dat_co_mot_dong_vet_...` |
| Mã dự phòng, sổ khoá tạm, đường dẫn cấp lại | `test_ma_du_phong_dung_mot_lan_so_khoa_tam_dem_theo_nguoi_va_dia_chi_duong_dan_cap_lai_24_gio_mot_lan` |
| Không trả ngữ cảnh có dấu, `Kho`, Sổ người, kết nối, byte; không thành lối mở phiên thứ hai, lối đặt cấp, lối gắn lối vào | `test_quet_chay_that_ham_moi_khong_tra_ngu_canh_co_dau_kho_so_nguoi_khoa_va_khong_dat_cap_khong_gan_loi_vao` (gọi THẬT từng hàm, với Chủ và một Quản lý) |
| Kho thật, cổng một ngăn | `test_kho_that_ngan_chua_xong_ham_moi_khong_cho_nguoi_khac_chu_lam_duoc_gi` (kể cả khi dòng băm đã nằm sẵn trong kho; bài gán đè nguồn `ngan_da_xong` để thấy đúng cái cổng là thứ chặn) |
| Chỉ gọi dưới `loi\nguoi\dang_nhap\` và `loi\may_chu\`; đồ bên trong chỉ `so.py` nhắc | `test_dau_niem_tung_tang.py::test_quet_ham_hep_cua_loi_dang_nhap_chi_duoc_goi_duoi_tang_dang_nhap_va_loi_khoi_dong` |
| Xếp loại hàm (bài quét của 1.9d) | `test_cong_mot_ngan.py`: `XEP_LOAI_NGOAI_DUONG` thêm 14 dòng. Ba hàm chỉ đọc xếp `doc`; mười một hàm xếp loại MỚI `dang_nhap`, có luật riêng trong `_trai_loai` (chỉ đổi năm bảng mới, ô `hai_lop` của bảng người, hai ô giờ của phiên đã có; không thêm dòng cho ai vào; số còn hiệu lực không tăng). Bảy hàm đổi quyền đem xếp nhầm vào `dang_nhap` đều bị bắt. `BANG_SO` thêm năm bảng mới, nên hàm loại `doc`, `siet`, `cua_minh` đụng chúng cũng đỏ |
| Khuôn bảng | `test_doi_khuon_0002.py::test_buoc_0004_tao_nam_bang_cua_tang_dang_nhap_chi_o_kho_he_thong_khong_cot_nao_doc_duoc` |

Bảng `DUONG` không đổi (không có hàm công khai mới ở `SoNguoiThat`), `THAM_SO_CHI_TAI_MAY` không đổi (không hàm mới nào loại `chi_tai_may`). Hai bài chạy thật của 1.9g vẫn xanh, không sửa.

## Bài cũ đổi vì luật đổi (ba chỗ, đều ở `test_cong_mot_ngan.py`)

1. `test_kho_thu_chu_tu_telegram_zalo_khoa_nguoi_thu_hoi_loi_vao_duoc_con_lai_van_tai_may`: sau `khoa_nguoi`, bảng đổi là `nguoi` VÀ `phien` (trước chỉ `nguoi`), bài đòi thêm đúng phiên của người bị khoá mang giờ thu hồi. Lý do: bước 17, khoá người thu hồi phiên cùng giao dịch.
2. Cùng bài: người bị khoá vào cửa web bằng phiên cũ nay nhận lời từ chối "phiên đã thu hồi" (trước là "đã bị khoá"), vì phiên đã bị thu hồi cùng lúc. Bài thêm một ca: người bị khoá còn lối vào Telegram thì vẫn nhận lời "đã bị khoá". Không bỏ điều nào bài cũ đòi.
3. `test_mo_so_nguoi_va_dung_chu_dau_tien_dua_ky_cho_so_vet_cua_kho_he_thong`: tham số cuối của `mo_so_nguoi` nay là `ky`, `khoa_dang_nhap` (trước là `ky`); `dung_chu_dau_tien` không đổi.

`conftest.py`: thêm hằng `KHOA_DANG_NHAP` (32 byte bịa); `dung_so` đưa nó cho `mo_so_nguoi` (bài thử sổ không khoá thì gọi `tao_so(khoa_dang_nhap=None)`).

## Chỗ tự chọn kỹ thuật

- Phép so nhận hàm so (`ham_so`) theo đúng chữ trang chi tiết bản sửa 6 (đoạn 1.8f: "nhận một hàm so do tầng đăng nhập đưa... Băm không ra khỏi Sổ người; không có lối đọc băm riêng"). Nói thẳng: chuỗi băm và bí mật có đi vào hàm so của tầng đăng nhập, trong bộ nhớ, lúc so. "Không ra khỏi" ở đây là không hàm nào TRẢ chúng, không vết, lỗi, `repr`, tệp nào chứa chúng.
- Người không có thì `ham_so` không được gọi, nên nhánh đó nhanh hơn. Tầng đăng nhập phải tự làm một phép băm giả để hai nhánh tốn thời gian như nhau.
- Phiên đã thu hồi của người bị khoá trả "phiên đã thu hồi", không nói người đó bị khoá (cách chặt hơn).
- `dung_cap_lai` trả mã người; đường dẫn đem thử lúc quá hạn hay khi người đã bị khoá cũng bị đánh dấu hết.
- Sổ khoá tạm không tra sổ người: đếm theo chuỗi bất kỳ, nên không lộ ai có trong sổ và không là quyền gì trên kho thật.
- `dat_mat_khau` không tự thu hồi phiên; tầng đăng nhập gọi `thu_hoi_phien(nguoi, luc)` nếu muốn đăng xuất mọi nơi sau khi đổi mật khẩu.
- Trên kho thử, người thử đã khai đặt và so được mật khẩu ở mọi cổng; mở phiên cho họ vẫn chỉ ở cổng tại máy (`mo_phien` giữ, không đổi).

## Chờ điều phối (thứ bước 17 không kê, tôi KHÔNG tự thêm)

1. **Hạn phiên chỉ có một hằng, 30 ngày tính từ lần chạm cuối.** Mã 30.5 của phiếu 1.11 còn chế độ bỏ tick "Giữ tôi đăng nhập" (tối đa 24 giờ, nghỉ quá 4 giờ là đăng xuất). Một hằng và ô `luc_cuoi` không diễn tả được chế độ đó; cần quyết: thêm ô ngoài hợp đồng, hay tầng đăng nhập tự thu hồi sớm bằng `thu_hoi_phien`.
2. **Không có hàm tra người theo tên đăng nhập.** Mọi hàm nhận mã người. Sổ không có cột tên đăng nhập; lát 1.11 (mã 30.4, hộp tên đăng nhập) cần một đường từ tên người gõ ra mã người. Bước 17 không kê nên chưa có.
3. **Tầng đăng nhập không biết cấp của một người trước khi mở phiên.** Luật "hai lớp bắt buộc với anh và Quản lý" cần biết cấp; `so_hai_lop` chỉ cho biết người đó đã có bí mật hay chưa (`None`). Cần quyết đường hỏi.
4. **Không có hàm tắt hai lớp** (bỏ bí mật, hạ ô `hai_lop`), và không có đổi khoá mã hoá (khoá con đổi thì dòng cũ không giải được, hàm so trả `TuChoi`).
5. Lệnh cứu của phiên 1.8f (một hàm hẹp nữa, so mật khẩu của Chủ tại máy): chưa làm, đúng như bước 17 ghi. Nó dựng được trên `_giai_ma_dang_nhap` và bảng `mat_khau` có sẵn.
6. Nền kỹ thuật chưa có: khuôn năm bảng, tham số `khoa_dang_nhap`, mười bốn hàm, hằng `HAN_PHIEN`, danh sách `LY_DO_HONG`.

## Lát 1.10 và 1.11 gọi thế nào

**Lát 1.10 (lối khởi động, `loi\may_chu\`)**: lấy một lần lúc khởi động `khoa_con_cua_loi(noi, "bam_dinh_danh")` và `khoa_con_cua_loi(noi, "ma_hoa_dang_nhap")`, rồi `so, dang_nhap = mo_so_nguoi(noi, sinh_ma, khoa_bam, ..., ky=ky, khoa_dang_nhap=khoa_ma)`. Trao CHÍNH `dang_nhap` cho tầng đăng nhập, không bọc, không chép. Sau mỗi lượt web đã `so.nhan_dien("web", dau_hieu, luc)` ra ngữ cảnh thì gọi `dang_nhap.cham_phien(ngu_canh.phien, luc)`.

**Lát 1.11 (tầng đăng nhập, `loi\nguoi\dang_nhap\`)**, một lần đăng nhập:

1. `dang_nhap.lan_sai("nguoi", ma_nguoi)` và `lan_sai("dia_chi", dia_chi)`; quá ngưỡng thì `ghi_dang_nhap(ma_nguoi, False, luc, "khoa_tam")` rồi từ chối.
2. `dang_nhap.so_mat_khau(ma_nguoi, lambda bam: <phép so của lát 1.11>)`. Sai: `ghi_lan_sai` hai lần (người, địa chỉ), `ghi_dang_nhap(..., False, luc, "sai_mat_khau")`.
3. `so_hai_lop(ma_nguoi, lambda bi_mat: <kiểm mã 6 số>)`; mã khôi phục thì `dung_ma_du_phong(ma_nguoi, ma, luc)`. Sai: `ghi_dang_nhap(..., "sai_hai_lop")`.
4. Đạt: `bo_lan_sai` hai lần, `phien = dang_nhap.mo_phien(ma_nguoi, dau_hieu, thiet_bi, luc)`, `ghi_dang_nhap(ma_nguoi, True, luc)`. `mo_phien` ném `ChuaMoNgan` thì ghi `"chua_mo"`.
5. Đăng xuất: `thu_hoi_phien(ma_nguoi, luc, phien)`. Đặt mật khẩu: tự băm rồi `dat_mat_khau(ma_nguoi, chuoi_bam, luc)`. Bật hai lớp: `dat_bi_mat_hai_lop`, `dat_ma_du_phong`. Cấp lại: `cat_cap_lai(ma_nguoi, ma_tho, luc)`, rồi `ma_nguoi = dung_cap_lai(ma_tho, luc)` và `dat_mat_khau`.

Không gọi các hàm tên gạch dưới của `so.py` (bài quét giữ). Hàm mới nào thêm vào `LoiDangNhap` sau này phải có tên trong `XEP_LOAI_NGOAI_DUONG`, trong `_tham_so` của `test_loi_dang_nhap.py`, và tham số tên mới trong `_ung_vien` của `test_cong_mot_ngan.py`; thiếu là ba bài đỏ.

## Số lần gọi công cụ

Khoảng 27 lần. Dừng ở chỗ sạch: tầng ghi xanh, đã ghi git.
