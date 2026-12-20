---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.6b: bước đổi khuôn 0002, gốc là đường thật, kho thật và kho thử

Phiếu 1.6, bước 7 (bản sửa thiết kế số 5; điểm L3 của báo cáo kiểm an toàn; câu 237, 248, 235, 240). Phiên chỉ làm bước 7. Không làm bước 8, 9, 10. Không viết phần giữ chìa, không tệp nào của phiên nhắc tên tắt của cơ chế giữ chìa của Windows, móc an toàn không chặn lần nào.

## 1. Kết quả chạy thật

- `uv run dung\kiem.py ghi`: "1375 passed in 28.55s", "Tầng ghi: xanh trong 29.2 giây (trần 60)."
- `uv run dung\kiem.py lat 1.6`: "1375 passed in 28.35s", "Tầng lat: xanh trong 29.1 giây (trần 600).", "Bảng phủ tới lát 1.6: 40 mục đã tới, 1152 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (29.2 giây)."
- Trước phiên: 1340 bài. Sau phiên: 1375 bài (thêm 35 ca chạy, tính cả ca theo tham số). Không bài nào phải gắn nhãn `cham`: tầng ghi còn xa mốc 55 giây.
- Bài viết trước, thấy đỏ rồi mới sửa code: lần chạy đầu trên thư mục bài của lát là "36 failed, 94 passed".
- Bốn dòng thiếu nhãn (235, 237, 240, 248) của tầng `lat 1.6` đã hết.

## 2. Đã làm, kèm tệp

**Tệp mới**
- `loi\kho\doi\he_thong\0002_bang_loi.sql`: `ve_kho` thêm `che_do` (mặc định that, chỉ nhận that hoặc thu), `goc_luc_tao` (được trống), ba trigger; bảng `rac`; `vet` kèm chỉ mục `vet_theo_viec`, `vet_moc` (thêm `so_da_xoa` số nguyên mặc định 0), `tin_bao`; mười một bảng của Sổ người kèm bốn chỉ mục duy nhất và trigger `nguoi_khong_doi_chu`.
- `loi\kho\doi\bo_nao\0002_bang_loi.sql`: `ve_kho` như trên; `rac`; `vet`, `vet_moc`, `tin_bao`.
- `loi\kho\doi\rieng\0002_che_do.sql`, `loi\kho\doi\khoa\0002_che_do.sql`: `ve_kho` thêm hai cột và ba trigger.
- `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py`, `kiem_thu\p01\kho_du_lieu\test_kho_thu.py`.

**Tệp sửa**
- `loi\kho\noi.py`: hằng `TEN_GOC_THU` (chỗ duy nhất của `loi\kho\` viết tên thư mục kho thử, viết liền một chuỗi, không tách chữ); `NoiDuLieu.goc_that()` (gỡ lối nối và đoạn hai chấm bằng `pathlib`, so bằng chuỗi với đường bên gọi đưa, khác thì `TuChoi`); `la_duong_that(duong)`; thuộc tính `mang_ten_kho_thu`. Lúc dựng `NoiDuLieu` không gỡ gì, đúng chữ bản gốc.
- `loi\kho\mo.py`: `Kho` thêm ô `che_do` (mặc định that); hàm `la_kho_thu(kho)` chỉ đọc ô đó và chỉ nhận đúng kiểu `Kho`; `mo_kho` gọi `goc_that()`, từ chối khi một thư mục trên đường tới tệp kho là lối nối, ghi `che_do` và `goc_luc_tao` lúc tạo, xét bảng quyết định năm ô lúc mở, so dấu với kho hệ thống của gốc.
- `kiem_thu\p01\kho_du_lieu\conftest.py`: thêm `TEN_THU`, `noi_thu` (gốc mới tinh mang tên kho thử trong `tmp_path`), `loi_noi` (lối nối thư mục trong `tmp_path`; Linux dùng symlink).
- `test_mo_kho.py`, `test_kho_khoa.py`: xem mục 4.
- `loi\kho\loi.py` được phép sửa nhưng không cần: không thêm lỗi mới.

**Ba trigger** (tên trong kho): `ve_kho_khong_sua_dau` (trước UPDATE của `che_do`, `goc_luc_tao`), `ve_kho_khong_xoa` (trước DELETE), `ve_kho_mot_dong` (trước INSERT khi đã có dòng). Bài thử cả `INSERT OR REPLACE`: bị chặn.

**Bảng quyết định trong `mo.py`** (hàm `_xet_che_do`), đúng năm ô của bản gốc:
1. dấu thu, đường thật bằng `goc_luc_tao`, gốc đúng tên: kho thử, `la_kho_thu` đúng;
2. dấu thu mà lệch đường hay lệch tên: `KhoLa`;
3. dấu that ở gốc mang tên kho thử: `KhoLa`;
4, 5. dấu that ở mọi gốc khác: kho thật, đường nào cũng mở, `goc_luc_tao` không so (câu 248).
Thêm: dấu lạ thì `KhoLa`; kho khác dấu với kho hệ thống của gốc thì `KhoLa`, kho mới thì không tạo.

## 3. Đường L3 nào, bài nào giữ

Tất cả ở `test_kho_thu.py`, nhãn T1.16, lát 1.6, mã 35.69, câu 237 và 248, P6. Lối nối là lối nối thư mục thật của Windows trong `tmp_path`.

| Đường của báo cáo | Bài | Bị chặn bằng |
|---|---|---|
| L3.1 lối nối tên `ZeroDuLieu-thu` trỏ vào dữ liệu thật (thư mục thật tên `du_lieu` và tên `ZeroDuLieu`) | `test_loi_noi_ten_kho_thu_tro_vao_du_lieu_that_thi_khong_kho_nao_mo` | `TuChoi` cho cả bốn loại kho, mở lẫn tạo; không tệp nào sinh ra trong dữ liệu thật; dữ liệu thật vẫn mang dấu that |
| L3.2 đổi tên thư mục dữ liệu thật thành tên kho thử | `test_doi_ten_hay_chep_du_lieu_that_sang_thu_muc_ten_kho_thu_thi_khong_mo[doi_ten]` | `KhoLa` (ô 3); tạo kho mới trong gốc đó cũng `KhoLa` |
| L3.2 chép dữ liệu thật sang thư mục tên kho thử | cùng bài, ca `[chep]` | `KhoLa` (ô 3) |
| L3.3 đường có đoạn hai chấm, cả gốc kết thúc bằng `bo_nao\..` | `test_duong_co_doan_hai_cham_thi_tu_choi_ca_voi_kho_that_lan_kho_thu` | `TuChoi` |
| L3.3 chiều ngược: tên viết hoa khác (`ZERODULIEU-THU`, cả viết thường) | `test_ten_viet_hoa_khac_khong_bien_kho_thu_thanh_kho_that_hay_nguoc_lai` | `TuChoi` trên Windows; và một kho tạo mới ở thư mục tên viết thường là kho thật |
| Ca người kiểm nêu mà chưa chạy: lối nối `bo_nao\<mã>` (và `bo_nao`, `rieng`, `rieng\<người>`) trỏ sang kho thật | `test_thu_muc_tren_duong_toi_tep_kho_la_loi_noi_thi_kho_khong_mo` | `KhongMo`, không tệp nào sinh ra bên dữ liệu thật |
| Thêm của phiếu: chép hay đổi tên kho thử sang đường khác (kể cả thư mục cuối vẫn đúng tên) | `test_chep_hay_doi_kho_thu_sang_duong_khac_thi_khong_mo` | `KhoLa` (ô 2); đưa về chỗ cũ thì lại là kho thử |
| Tệp kho của kho thử và kho thật chép sang nhau | `test_tep_kho_cua_kho_thu_va_kho_that_khong_chep_sang_nhau_ma_mo_duoc` | `KhoLa` |
| Kho khác dấu với kho hệ thống; gốc chưa có kho hệ thống thì không so | `test_kho_khac_dau_voi_kho_he_thong_cua_goc_thi_khong_mo_goc_chua_co_kho_he_thong_thi_khong_so` | `KhoLa`, kho mới không được tạo |
| Câu 248: kho thật dời sang đường khác vẫn mở | `test_kho_that_doi_sang_duong_khac_van_mo_va_van_la_kho_that` | mở bình thường, dữ liệu còn, `goc_luc_tao` vẫn là đường cũ |
| Không hằng, cờ, tham số, biến môi trường nào | `test_khong_hang_co_tham_so_bien_moi_truong_nao_noi_mot_duong_la_kho_thu` | soát chữ ký hàm, ô của `NoiDuLieu`, chữ trong `loi\kho\` |
| Kho tạo mới ở gốc tên kho thử là kho thử, gốc khác là kho thật | `test_kho_tao_moi_o_goc_mang_ten_kho_thu_la_kho_thu_o_goc_khac_la_kho_that` | bốn loại kho |

`test_doi_khuon_0002.py` (nhãn T1.16; bài khuôn mang mã 04.32, P3; bài trigger và bài tệp cũ mang mã 35.69, câu 237, P6):
- `test_kho_moi_o_khuon_moi_nhat_co_du_bang_cua_loai_kho_do`: đủ bảng theo loại kho, số khuôn đọc từ số tệp đổi khuôn (không gắn cứng), `vet_moc` không có dòng nào, có cột `so_da_xoa`.
- `test_bang_cua_buoc_0002_dung_khuon_ba_tep_code_dang_tu_tao`: dựng khuôn của `rac.py`, `vet\so.py`, `nguoi\bang.py` trong một kho trắng trong bộ nhớ rồi so từng bảng, chỉ mục, trigger với kho thật dừng ở bước 0002; riêng `vet_moc` hơn đúng một cột. Chạy lại lệnh tự tạo bảng của ba tệp trên kho đã đổi khuôn: không hỏng, không đổi gì.
- `test_ba_trigger_giu_dong_nhan_mat_khong_sua_khong_xoa_khong_ghi_dong_thu_hai`: bốn loại kho, ở cả gốc thật lẫn gốc thử.
- `test_tep_kho_co_truoc_buoc_0002_la_kho_that_goc_luc_tao_trong`: tệp kho chỉ có bước 0001 lên khuôn mới thành that, `goc_luc_tao` trống, có bản `.truoc-0002`; cùng tệp đó ở gốc tên kho thử thì `KhoLa`.

## 4. Bài cũ đã đổi, từng bài và lý do

1. `test_mo_kho.py`, `test_code_cua_kho_khong_viet_cung_o_dia_khong_tu_doc_gio_may`: đổi đúng một chỗ như phiếu cho phép. Trước: cấm chữ tên thư mục dữ liệu ở mọi dòng của `loi\kho\`. Nay: cho đúng một dòng là hằng `TEN_GOC_THU` ở `noi.py` (dòng phải đúng nguyên hằng đó, phần còn lại của dòng vẫn bị soát), và bài đòi hằng có ở đúng một tệp `noi.py`. Ổ đĩa, đường dẫn đủ, giờ máy vẫn cấm như cũ. Lý do: luật mới buộc `loi\kho\` so tên đó.
2. `test_mo_kho.py`, hằng `DAU` (khuôn `ve_kho` riêng của sáu bài đổi khuôn dùng thư mục đổi khuôn tự dựng): thêm hai cột `che_do`, `goc_luc_tao`. Lý do: `mo.py` nay ghi hai cột đó vào dòng nhận mặt lúc tạo. Không bài nào trong sáu bài đổi điều nó kiểm.
3. `test_kho_khoa.py`, `test_windows_chua_co_cach_giu_chia_thi_tu_choi_luu`: chỉ thêm nhãn câu 235, 240 (nhãn viết rõ từng ô vì bộ đọc nhãn không đọc được kiểu gộp từ điển). Thân bài không đổi.

Không bài nào bị xoá, bỏ qua hay làm yếu. Không đụng bài của lát khác.

## 5. Chỗ tự chọn kỹ thuật

- Loại lỗi: gốc không phải đường thật là `TuChoi` (chữ bản gốc: "từ chối"); thư mục trên đường tới tệp kho là lối nối là `KhongMo` ("kho không mở"); lệch dấu, tên, đường là `KhoLa`.
- Ô của `Kho` tên `che_do`, mặc định that: vật `Kho` do code khác dựng tay mà không đặt ô thì là kho thật.
- `la_kho_thu` đưa thứ không phải `Kho` thì `TuChoi`, không trả sai. Chặt hơn chữ.
- Trigger cấm sửa chỉ gắn vào hai cột `che_do`, `goc_luc_tao` đúng chữ bản gốc; sửa `loai`, `cua` không bị trigger chặn (phép so dòng nhận mặt lúc mở vẫn bắt).
- Đọc dấu kho hệ thống của gốc: mỗi lần mở sổ bộ não, ngăn riêng, kho khoá, `mo.py` mở thêm một kết nối trần tới `he_thong.sqlite` để đọc đúng một ô rồi đóng. Kho hệ thống còn ở khuôn 0001 (chưa có cột) thì coi là that.
- Tên trigger, tên hàm trong, và việc xuống dòng trong tệp `.sql` (ngắt sau dấu phẩy, mỗi dòng không quá 120 chữ) là của phiên; chữ lệnh tạo bảng thì chép bằng máy từ ba tệp code rồi bài so lại.
- Bài lấy `Kho` của kho khoá bằng `mo.mo_kho(noi, nguoi, "khoa", "khoa")`, đúng lời gọi bên trong `mo_kho_khoa`, vì phiên không được sửa `kho_khoa.py` để lộ ô kho.

## 6. Chờ điều phối

1. **So bằng chuỗi thì cả kho THẬT cũng phải gọi đúng từng chữ như trên đĩa.** Gốc viết khác hoa thường, chữ ổ đĩa viết thường, ổ gán tên (`subst`, ổ mạng gán chữ), tên ngắn kiểu 8.3 đều bị `TuChoi`. Đây là cách chặt nhất khớp chữ bản gốc. Hệ quả cho lát 1.10: `dung\chay.py` phải đưa đúng đường như trên đĩa, và lời báo lỗi cho anh nên nói rõ. Nếu anh để dữ liệu ở ổ gán tên thì phải quyết lại.
2. **`he_thong.sqlite` của gốc hỏng hay không đọc được dấu thì không kho nào của gốc mở** (`KhongMo`), kể cả sổ bộ não. Trước phiên này sổ bộ não vẫn mở được. Chặt hơn chữ "lệch là không mở"; xin điều phối nhận hoặc nới.
3. Đọc dấu kho hệ thống không qua `quyen_tep.can_sach` của tệp đó (chỉ đọc một ô). Phiên 1.6d siết quyền tệp có thể muốn xét luôn.
4. `Kho` là dataclass ai cũng dựng được: code cùng tiến trình dựng `Kho(che_do="thu")` thì `la_kho_thu` đúng. Thuộc nhóm "code cùng tiến trình cố ý" bản sửa 5 đã nhận là hở tới Phần 14; phiên 1.9e (dấu niêm) có thể muốn soát.
5. Tham số `thu_muc_doi` còn đó tới 1.6c: bộ đổi khuôn tự dựng có thể tạo `ve_kho` không trigger. Bài mới của phiên đã dùng cách vá hằng `THU_MUC_DOI`, không dùng tham số, nên 1.6c bỏ tham số không phải sửa hai tệp bài mới.

## 7. Chưa làm, chưa chắc

- **Sổ người chưa dùng hàm mới.** `loi\nguoi\bang.py` vẫn tự so tên thư mục chứa tệp kho (việc của 1.9b). Tầng kho đã chặn trước: qua lối nối thì `mo_kho` từ chối, đổi tên hay chép kho thật thì `KhoLa`, nên Sổ người không còn mở được kho thật như kho thử. Phiên không viết bài ở tầng Sổ người cho điều này (không được đụng `kiem_thu\p01\nguoi\`); mới chứng minh ở tầng kho.
- **Nhánh Linux chưa chạy.** Bài lối nối dùng symlink trên Linux, bài viết hoa chấp nhận `KhongMo` trên Linux; chưa máy nào chạy thử (lát 1.15).
- **Lối tắt `.lnk`** không có bài riêng: nó là tệp, không phải thư mục, nên đường đi qua nó vốn không mở được.
- Hở đã biết, bản gốc đã ghi: code cầm kết nối của kho bỏ được trigger (bài `test_kho_khac_dau...` tự làm đúng việc đó để dựng ca).
- Bốn tệp `.sql` chưa có ai ngoài phiên đọc lại bằng mắt; cái giữ là bài so khuôn với ba tệp code.

## 8. Việc để lại cho 1.6c

- `NoiDuLieu.thung_rac` và thư mục chìa ngoài gốc dữ liệu; dời tệp chìa.
- Lối riêng `mo_he_thong_cho_so_nguoi(noi)`; nên đi qua cùng các bước `goc_that()`, `la_duong_that`, `_xet_che_do` của `mo_kho` và đặt ô `che_do`, để `la_kho_thu` dùng được trên kho mở bằng lối đó (1.9b cần).
- Bỏ tham số `thu_muc_doi` khỏi mọi hàm mở và `mo_kho_khoa`; sáu bài đổi khuôn của `test_mo_kho.py` chuyển sang vá hằng `THU_MUC_DOI`. Bài `test_khong_hang_co_tham_so...` của `test_kho_thu.py` đang cho phép tên `thu_muc_doi` trong chữ ký: bỏ tên đó khỏi tập cho phép.
- Hàm dồn tệp WAL; phần "chỉ `mo.py` nối SQLite" quét cả `loi\`.
- `_dau_he_thong` trong `mo.py` gọi `noi_tho` thêm một lần mỗi lần mở: nếu 1.6c gom lối mở thì gom luôn chỗ này.

## 9. Số lần gọi công cụ

Khoảng 33 lần lúc ghi bàn giao này (trần 45). Dừng ở chỗ sạch: hai tầng xanh, đã ghi git.
