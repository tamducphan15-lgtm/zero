# Bàn giao phiên nối 1.6f (lát 1.6, bước 11; bản sửa thiết kế số 6)

Ngày 20/12/2026. Lần ghi git của code và bài: `d9c2519`. Chỉ làm bước 11; bước 10 (phiên 1.6e: hai hàm gói và bóc chìa bằng cơ chế giữ chìa của Windows) không đụng. Không viết tên tắt của cơ chế đó ở tệp, lệnh hay lời ghi git nào; móc an toàn không chặn lần nào. Mọi bài dùng chìa giả của bài kho khoá (`giu_chia_gia`); không tạo chìa thật, không đụng `D:\ZeroDuLieu`, `D:\ZeroDuLieu-thu`.

Tệp đã đụng: mới `loi\kho\khoa_loi.py`, `kiem_thu\p01\kho_du_lieu\test_khoa_loi.py`; sửa `loi\kho\mo.py`, `loi\kho\chia.py`, `loi\kho\kho_khoa.py`, `kiem_thu\p01\kho_du_lieu\test_mo_kho.py`, `test_kho_khoa.py`, `test_dau_gan_goc.py`. Không sửa `noi.py`, `loi.py`, `loi\vet\`, `loi\nguoi\`.

## 1. Đã làm gì, theo từng gạch của bước 11

**(a) Khoá của lõi, tệp `khoa_loi.py`.** Xong.
- Bí mật gốc 32 byte, cất ở dòng `ket_noi` là loi, không bộ não, không chủ tài khoản (dạng base64 trong bản mã AES-GCM, gắn với đúng dòng như mọi khoá).
- `khoa_con_cua_loi(noi, viec)` trả đúng 32 byte, `viec` thuộc danh sách đóng `VIEC`: `bam_dinh_danh`, `ky_kiem_ngan`, `ky_moc_vet`, `ma_hoa_dang_nhap` (khoá thứ tư của bản sửa 6). Khoá con là HMAC-SHA-256 của bí mật gốc với một nhãn cố định (`_NHAN`). Không hàm công khai nào trả bí mật gốc.
- Kho khoá phải có ĐÚNG MỘT dòng loi và dòng đó không bộ não, không chủ tài khoản; khác thế thì `ChuaCoKhoaLoi`. Mất chìa: `ThieuChia`. Lệch chìa, dòng bị sửa: `KhongGiaiDuoc`. Chưa có kho khoá: `KhongCoKho`. Không bao giờ trả khoá tạm.

**(b) Lối mở riêng ở `mo.py`.** Xong: `mo_khoa_cho_loi(noi, *, tao=False)`. `khoa_loi.py` không nhập `sqlite3`, không tự nối. Lối này đi qua `_mo_tep` như mọi lối mở (gốc là đường thật và không hai gạch chéo, thư mục chìa, quyền tệp, đổi khuôn, dòng nhận mặt, bảng năm ô, so dấu với kho hệ thống của gốc). Kho trả về: ô người trống, ô cấp trống, KHÔNG mang dấu do Sổ người mở, sổ kín không có người; nên `KhoKhoa` công khai từ chối dựng trên nó.

**(c) Đường tạo lần đầu.** Xong: `cai_dat_khoa_loi_lan_dau(noi, *, ma, luc)`, trả trống.
- Ba điều kiện. Chưa có kho hệ thống và chưa có tệp chìa: xét NGAY trong `mo_khoa_cho_loi` khi có cờ tạo (lối tạo hẹp duy nhất của tầng kho không đòi người; không nới lối công khai nào). Kho khoá chưa có dòng nào: xét trong giao dịch ghi (`BEGIN IMMEDIATE`) của `khoa_loi.py`.
- Kho đã có dòng mà mất chìa: từ chối như `tao_chia`. Tệp chìa tạo bằng `O_EXCL`, không bao giờ ghi đè.
- Hỏng giữa chừng (không có cách giữ chìa, thiếu thư viện mã hoá, mã dòng sai khuôn): không dòng nào được ghi, và bỏ đúng tệp chìa mà lần gọi đó vừa tạo, để lần sau chạy lại được. Một `khoa.sqlite` trống có thể còn lại; đó là ca "kho khoá chưa có dòng nào", chạy lại được.

**(d) Dấu của tệp chìa.** Xong, ở `chia.py`, phần đọc và ghi tệp: `tao_chia_tep(duong, che_do, goc_that)`, `doc_chia(duong, che_do, goc_that)`. Hai hàm gói và bóc không đổi một dòng code nào (chỉ sửa lời chú).
- Dấu thu mang đường thật của gốc; lệch dấu hay lệch đường (so chuỗi, đúng từng chữ) thì `ThieuChia`. Dấu that không mang đường, chỉ so dấu.
- Bên gọi lấy dấu và đường từ `Kho` mà `mo.py` đã mở (ô `che_do`, ô `goc`), tức đã qua bảng năm ô: `KhoKhoa._chia`, `tao_chia`, `khoa_loi.py`.
- Tệp chìa không dấu (khuôn cũ) bị từ chối. Hôm nay không có tệp chìa thật nào nên không có gì phải chuyển.

**(e) Hàm soát cho lúc khởi động.** Xong: `soat_kho_khoa_luc_khoi_dong(noi)` kê cả kho, kể cả dòng loi và token riêng của từng người, chỉ trả bộ mã; mất chìa hay lệch dấu thì kê mọi mã. `soat` công khai không đổi.

**(f)** Hàm mới không nhận `NguCanhNguoi` nào. Ô `nd` của `KhoKhoa` đã thành ô gạch dưới `_nd`; có bài giữ `KhoKhoa` không còn ô `nd`. Không tên công khai mới nào trả ngữ cảnh có dấu, `Kho` hay kết nối, TRỪ `mo.mo_khoa_cho_loi` (trả `Kho`, như lối riêng của Sổ người; có bài quét giữ chỗ gọi).

## 2. Hai lối không đòi người: bài nào giữ điều gì

Tất cả ở `test_khoa_loi.py`, 28 ca. Đã thấy đỏ trước khi viết code: 28 ca đỏ (chưa có `khoa_loi.py`).

Đường tạo lần đầu không dùng lại được (điểm C2 của báo cáo kiểm bản sửa 6):
- `test_goc_trong_cai_dat_ra_du_ba_thu_...`: gốc trống ra đủ kho khoá, tệp chìa, đúng một dòng loi; không tạo kho hệ thống.
- `test_cai_dat_lan_hai_tu_choi_va_khong_doi_gi`: lần hai từ chối (cùng mã và mã khác); tệp, dòng, bốn khoá con y nguyên.
- `test_cai_dat_khong_dung_lai_duoc_...`, 7 ca: đã có kho hệ thống; kho khoá đã có dòng; kho đã có dòng mà mất chìa; đã có tệp chìa (kho trống); có tệp chìa mà chưa có kho; chỗ tệp chìa là một thư mục; có kho hệ thống cùng kho khoá trống. Ca nào cũng từ chối, ảnh chụp tệp và dòng trước sau bằng nhau, không dòng loi nào.
- `test_kho_khoa_da_co_ma_chua_co_dong_nao_...`: ca được phép còn lại (kho khoá trống, chưa chìa, chưa Chủ).
- `test_cai_dat_hong_giua_chung_...`, 3 ca: không để lại chìa mồ côi hay dòng dở; chạy lại được.
- `test_cai_dat_khong_nhan_nguoi_...`: chữ ký đúng `noi, ma, luc`; không tự tạo gốc, thư mục chìa.
- `test_loi_mo_rieng_chi_tao_tep_khi_...`, 2 ca: gọi thẳng lối của `mo.py` với cờ tạo khi đã có kho hệ thống hay tệp chìa cũng bị từ chối, không trông vào `khoa_loi.py`.

Lối lấy khoá con và hàm soát:
- `test_quet_moi_thu_muc_san_pham_khong_tep_nao_goi_...`: quét mọi thư mục sản phẩm (kể cả thư mục lát sau thêm), theo cây cú pháp và theo chuỗi. `mo_khoa_cho_loi` chỉ ở `mo.py` và `khoa_loi.py`. Mô-đun `khoa_loi` và ba hàm của nó chỉ ở `khoa_loi.py` và dưới `loi\may_chu\`; bài còn giữ rằng hôm nay chưa có tệp nào dưới `loi\may_chu\`, tức chưa tệp sản phẩm nào gọi.
- `test_bon_khoa_con_khac_nhau_...`: bốn khoá con khác nhau, gọi lại không đổi, không khoá nào là bí mật gốc, hai lần cài ở hai gốc ra khoá khác; tên việc lạ bị từ chối.
- `test_mat_chia_lech_chia_hay_dong_bi_sua_...`: mất chìa, chìa của lần cài khác, dòng loi bị dời sang một bộ não: không khoá con nào.
- `test_ham_mo_va_ham_cat_cong_khai_tu_choi_dong_khoa_cua_loi_...`: dòng loi do chính đường tạo lần đầu ghi; bốn cấp ở hai bộ não không mở, không cất đè, không cất dòng loi mới; khách không mở kho; `soat` công khai không kê dòng loi.
- `test_soat_luc_khoi_dong_...`, `test_khoa_loi_khong_co_ten_cong_khai_nao_...`, `test_loi_mo_rieng_cho_khoa_cua_loi_...`: hàm soát; ba tên công khai, không tham số người, không lệnh trả nào đưa kho hay kết nối; lối mở riêng qua đủ bước xét (thư mục chìa, lối nối, bảng năm ô, quyền tệp).

Dấu của tệp chìa (lượt kiểm an toàn thứ hai, NÊN SỬA 3; điểm C1):
- `test_goc_thu_ghep_voi_thu_muc_chia_cua_goc_that_...`: tái hiện ca người kiểm đã chạy, cả hai chiều. Trước đây cất và mở được khoá bằng chìa của gốc kia; nay cất, mở, lấy khoá con đều `ThieuChia`, đường tạo lần đầu và `tao_chia` từ chối, hai tệp chìa không đổi.
- `test_kho_that_doi_sang_thu_muc_khac_giu_thu_muc_chia_...` (câu 248): kho khoá vẫn mở, khoá con không đổi, cất thêm được.
- `test_kho_thu_doi_di_thi_...` (câu 237): kho thử dời đi không mở; gốc thử mới ở đường khác không dùng được chìa của gốc thử cũ; về chỗ cũ thì mở lại.
- `test_tep_chia_mang_dau_thu_so_ca_duong_dau_that_chi_so_dau`: bảng các ca của `doc_chia`, `tao_chia_tep`.

## 3. Bài cũ đổi, từng bài và lý do (không bài nào bị làm yếu hay bỏ)

1. `test_mo_kho.py::test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi_khong_co_mac_dinh`: luật đổi (bản sửa 6 thêm ngoại lệ có tên thứ hai của T1.16). Thêm nhánh cho `mo.mo_khoa_cho_loi` (đúng `noi, tao`; `tao` chỉ theo tên, mặc định sai) và thêm một câu siết: trong hai tệp, hàm `mo_` không có tham số người là ĐÚNG hai lối riêng.
2. `test_mo_kho.py::test_co_nguoi_thi_mo_duoc_dung_cho_dung_che_do`: với kho khoá đọc `k._nd` thay `k.nd` (gạch f).
3. `test_kho_khoa.py`: bảy chỗ `kk.nd`, `o_2.nd` thành `._nd` và một chỗ `giu.nd` chọn theo loại kho (gạch f); bài `test_windows_chua_co_cach_giu_chia_thi_tu_choi_luu` gọi `doc_chia` kèm dấu ở nhánh Linux (chữ ký đổi theo gạch d). Lời kiểm không đổi.
4. `test_dau_gan_goc.py`: hai chỗ `kk.nd` thành `kk._nd` (gạch f). Tệp này không có trong dòng tên tệp của 1.6f ở mục 7 nhưng nằm trong thư mục được đụng và phải đổi theo gạch f.

## 4. Chỗ tự chọn kỹ thuật

- Dấu nằm TRONG khối đưa cho hàm gói (dòng khuôn, dòng dấu, rồi 32 byte chìa), không phải một dòng chữ trần cạnh phần đã gói. Vẫn đúng chữ "đặt ở phần đọc và ghi, không ở hai hàm gói và bóc", và chặt hơn: khi có cách giữ chìa thật thì sửa dấu là làm hỏng cả khối. Hệ quả cho 1.6e ở mục 6.
- "Không mở được kho khoá thử" làm ở bước bóc chìa, đúng chữ trang Nền kỹ thuật ("không bóc"): `mo_kho_khoa` vẫn mở tệp kho như hôm nay (mở kho không cần chìa), còn cất, mở, khoá con đều `ThieuChia`. CHỜ ĐIỀU PHỐI nếu muốn từ chối ngay lúc mở.
- Lỗi `ChuaCoKhoaLoi` đặt trong `khoa_loi.py`, không thêm vào `loi.py` (tệp đó không có trong dòng tệp của phiên).
- `_mo_tep` thêm tham số `so_nguoi_mo`; chỉ lối riêng của Sổ người đưa. Trước đây ô đó suy từ "không có người", nay có hai lối không người nên phải tách.
- `khoa_loi.py` dùng chung `_giai_dong` (tách từ `KhoKhoa._giai`, không đổi hành vi) và gọi `kho_khoa._may_ma`, để chỉ có một chỗ mã hoá, giải mã.
- Tên hàm dài và riêng (`cai_dat_khoa_loi_lan_dau`, `khoa_con_cua_loi`, `soat_kho_khoa_luc_khoi_dong`) để bài quét theo tên không vướng tên khác.
- Mã và giờ của dòng loi do bên gọi đưa, như luật của tầng kho (không đọc giờ máy, không sinh mã).

## 5. Điểm chờ điều phối, và chỗ chưa chắc

- **Hai gốc thật dùng chung một thư mục chìa**: dấu that không phân biệt được. Gốc thật thứ hai ghép với thư mục chìa của gốc thật thứ nhất thì đọc được chìa đó; đường tạo lần đầu thì bị chặn vì đã có tệp chìa. Cấm hay nhận là hở: điều phối quyết. Em không làm gì thêm.
- **Làm chìa mới khi mất chìa mà kho còn khoá**: chưa có đường nào, cả công khai lẫn không người đều từ chối. Mất chìa thì khoá của lõi cũng mất: định danh đã băm, mốc đã ký, băm mật khẩu đã mã hoá đều không dùng lại được. Cần một lệnh cứu tại máy do anh quyết; chưa thiết kế.
- **Tệp neo của Sổ vết trong thư mục chìa (phiếu 1.8 bước 9)**, điều em thấy: (1) thư mục chìa hôm nay được để trống và khi đó các kho khác vẫn mở; có neo ở đó thì Sổ vết của kho hệ thống sẽ phụ thuộc thư mục chìa. (2) Hai gốc trỏ cùng một thư mục chìa sẽ đụng tên tệp neo; tệp neo nên mang dấu thu hay that như tệp chìa (dấu thu kèm đường), không mang đường với dấu that. (3) Đường tạo lần đầu chỉ xét tệp `chia_kho_khoa`, không xét tệp khác trong thư mục chìa, nên có sẵn tệp neo không chặn cài đặt. (4) Tệp neo ký bằng khoá con `ky_moc_vet` thì mất chìa là mất luôn khả năng kiểm neo.
- "Chưa có kho hệ thống" xét bằng sự có mặt của tệp `he_thong.sqlite`, không đọc bảng người. Chỗ hở đã nhận "xoá `he_thong.sqlite`" vì vậy vẫn nguyên; nhưng muốn chạy lại đường tạo lần đầu còn phải xoá cả tệp chìa và mọi dòng của kho khoá.
- Phép xét "chưa có kho hệ thống, chưa có tệp chìa" và việc tạo tệp không nằm trong một bước nguyên tử. Tệp chìa thì có `O_EXCL`, dòng loi thì có giao dịch; em coi là đủ cho bước cài đặt tại máy.
- Lỗi của SQLite (ví dụ kho đang bị khoá quá hạn chờ) trong ba hàm lọt ra nguyên dạng, vì `khoa_loi.py` không nhập `sqlite3`. Lát 1.10 nên bắt ở lối khởi động.
- Nhãn câu 94 cho bài token cá nhân: lời giao việc không cho, không gắn.
- CHƯA THỬ: chìa thật (việc của 1.6e); hai lần cài đặt chạy cùng lúc; đường hai gạch chéo gán đè vào ô gốc rồi gọi lối mới (hàm dựng nơi dữ liệu và `goc_that` đã chặn, có bài của lát 1.9 cho các lối khác, chưa có ca riêng cho lối này); nhánh Linux của tệp chìa. Trên Windows hôm nay, ngoài bài, đường tạo lần đầu sẽ ném `ThieuChia` và để lại một kho khoá trống: đúng thiết kế, chưa chạy ngoài `tmp_path`.
- Chưa có lượt kiểm an toàn nào soát hai lối này; trang chi tiết bản sửa 6 đã đề nghị soát sau phiên.

## 6. Việc để lại cho phiên sau

**Phiên 1.6e** (không phải sửa `khoa_loi.py`, `mo.py`):
- Chỉ thay thân hai hàm `goi`, `boc` ở `chia.py`. Hai hàm phải nhận và trả ĐÚNG một khối byte dài tuỳ ý (hôm nay khoảng 60 tới vài trăm byte: dấu cộng 32 byte chìa), không kiểm độ dài 32, không đổi byte nào. Đừng đụng `_ghep_dau`, `_tach_dau`, `tao_chia_tep`, `doc_chia`.
- Bỏ chìa giả: xoá dòng nhập `giu_chia_gia` ở đầu `test_khoa_loi.py` (và ở `test_dau_gan_goc.py`), ngoài ra không phải sửa bài nào của tệp đó. Ca `goi_chia` của `test_cai_dat_hong_giua_chung_...` tự thay `chia.goi` bằng hàm ném lỗi: đó là giả lập hỏng, không phải chìa giả, giữ được.
- Chạy lại bằng chìa thật và ghi kết quả từng ca: bốn bài dấu của tệp chìa ở mục 2, cùng nhóm bài kho khoá phiếu đã kê.

**Lát 1.10** (bước cài đặt và lối khởi động, chỉ tệp dưới `loi\may_chu\`; `dung\chay.py` không gọi thẳng, bài quét sẽ đỏ):
- Bước cài đặt: tự tạo gốc dữ liệu và thư mục chìa (lõi không tạo), rồi gọi `khoa_loi.cai_dat_khoa_loi_lan_dau(noi, ma=<mã khoa_ của bộ sinh mã>, luc=<giờ>)` TRƯỚC `dung_chu_dau_tien`, vì nó đòi chưa có kho hệ thống.
- Trạng thái dở phải xử: cài khoá của lõi xong mà dựng Chủ hỏng thì chạy lại đường tạo lần đầu sẽ bị từ chối (đã có tệp chìa). Bước cài đặt nên thử `khoa_con_cua_loi` trước; lấy được thì bỏ qua bước tạo.
- Lối khởi động: `khoa_con_cua_loi(noi, "bam_dinh_danh")` làm khoá băm cho `mo_so_nguoi`; `khoa_con_cua_loi(noi, "ky_moc_vet")` để dựng hàm `ky` đưa cho `mo_so_nguoi` và `dung_chu_dau_tien`; `"ma_hoa_dang_nhap"` đưa cho tầng đăng nhập; `"ky_kiem_ngan"` để dành Phần 14. Mỗi lời gọi mở kho khoá một lần (xét quyền tệp, đổi khuôn): lấy một lần lúc khởi động rồi giữ trong bộ nhớ, không ghi ra vết, tệp hay ngữ cảnh của model.
- `soat_kho_khoa_luc_khoi_dong(noi)` cho dòng báo to "khoá phải nhập lại"; nó trả mã, kể cả mã dòng loi.
- Lỗi phải dừng, không chạy với khoá tạm: `KhongCoKho`, `ChuaCoKhoaLoi`, `ThieuChia`, `KhongGiaiDuoc`, `KhoLa`, `QuyenTepLa`, `KhongCoThuMucChia`, `TuChoi`.
- Bài quét của em cho mọi tệp dưới `loi\may_chu\` gọi; lát 1.10 có thể siết xuống đúng tệp bước cài đặt và tệp lối khởi động, và phải bỏ câu cuối của bài quét ("hôm nay chưa có tệp nào dưới `loi\may_chu\`") khi thêm thư mục đó: đó là đổi bài vì luật đã tới hạn, kê trong bàn giao 1.10.

**Phiên 1.9i**: `loi\nguoi\so.py` KHÔNG được nhập hay gọi `khoa_loi` (bài quét cấm). Khoá con thứ tư đi vào như khoá băm: một tham số 32 byte do bên gọi đưa; lối khởi động của lát 1.10 lấy bằng `khoa_con_cua_loi(noi, "ma_hoa_dang_nhap")`. Bài của 1.9i dùng 32 byte bịa.

**Phiên 1.8f**: xem bốn điều về tệp neo ở mục 5.

## 7. Kết quả chạy thật (trên `d9c2519`)

- `uv run dung/kiem.py ghi`: "1640 passed, 2 skipped in 39.68s", "Tầng ghi: xanh trong 40.4 giây (trần 60)". Hai bài bỏ qua là hai bài `ngan_8_3` trên ổ D.
- `uv run dung/kiem.py lat 1.6`: "Bảng phủ tới lát 1.6: 44 mục đã tới, 1156 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (40.8 giây)."
- `lat 1.7`: "Lát 1.7: xanh (41.2 giây)." `lat 1.8`: "Lát 1.8: xanh (40.8 giây)." `lat 1.9`: "Lát 1.9: xanh (40.6 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Không bài nào phải gắn nhãn `cham`. Không để lại tiến trình nào; mọi kết nối kho trong bài đều đóng.

Số lần gọi công cụ: khoảng 31.
