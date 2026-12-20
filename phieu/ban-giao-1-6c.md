---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.6c: lối mở và nơi dữ liệu

Phiếu 1.6, bước 8 (bản sửa thiết kế số 5; điểm L1 và mục NÊN SỬA 11 của báo cáo kiểm an toàn). Phiên chỉ làm bước 8. Không làm bước 9 (1.6d), bước 10 (1.6e). Không viết phần giữ chìa, không tệp nào của phiên nhắc tên tắt của cơ chế giữ chìa của Windows, móc an toàn không chặn lần nào. Không đụng `loi\nguoi\`, `loi\vet\`, `loi\kho\rac.py`, `loi\kho\chia.py`.

## 1. Kết quả chạy thật

- `uv run dung\kiem.py ghi`: "1391 passed in 28.85s", "Tầng ghi: xanh trong 29.5 giây (trần 60)."
- `uv run dung\kiem.py lat 1.6`: "1391 passed in 28.93s", "Tầng lat: xanh trong 29.6 giây (trần 600).", "Bảng phủ tới lát 1.6: 40 mục đã tới, 1152 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (29.7 giây)."
- Trước phiên: 1375 bài. Sau phiên: 1391 (thêm 16 ca chạy, tính cả ca theo tham số). Không bài nào phải gắn nhãn `cham`.
- Bài viết trước, thấy đỏ rồi mới sửa code: lần chạy đầu trên thư mục bài của lát là "15 failed, 35 passed, 96 errors" (96 lỗi là đồ dùng chung `noi` đưa thư mục chìa mà `NoiDuLieu` chưa nhận).
- Bài của `loi\nguoi\`, `loi\vet\`, thùng rác không bài nào đỏ sau khi bỏ `thu_muc_doi` và đổi `NoiDuLieu`: không phải giữ lối tương thích nào, không có gì chờ 1.9b hay 1.8d gỡ.

## 2. Đã làm, theo từng gạch của bước 8

**Gạch 1: `NoiDuLieu` có `thung_rac` và thư mục chìa** (`loi\kho\noi.py`)
- Thuộc tính `thung_rac`: `goc\thung_rac`, chỉ tính đường, không tạo thư mục. `rac.py` chưa dùng (việc của 1.7c).
- Ô mới `thu_muc_chia` (tham số thứ hai của `NoiDuLieu`, được trống, mặc định trống). Lúc dựng: phải là đường dẫn đủ kiểu `pathlib`; trùng gốc, nằm trong gốc, hay bao gốc thì `TuChoi`.
- `thu_muc_chia_that()`, gọi lúc mở kho khoá và lúc tạo chìa: trống hay chưa có thư mục thì `KhongCoThuMucChia` (lỗi mới, con của `KhongMo`); không phải đường thật (qua lối nối, có đoạn hai chấm, viết khác hoa thường) thì `TuChoi`; đường thật của nó trùng, nằm trong hay bao đường thật của gốc thì `TuChoi`. Lõi không tự tạo thư mục chìa.
- Tệp chìa dời: `noi.chia` nay là `<thư mục chìa>\chia_kho_khoa`, trống khi không có thư mục chìa. Không còn tệp chìa nào dưới gốc dữ liệu.
- `loi\kho\mo.py`: `mo_kho` loại khoa gọi `thu_muc_chia_that()` trước khi tạo hay mở tệp, nên kho khoá không mở bằng lối nào khi thiếu thư mục chìa. Ba loại kho kia không cần chìa, vẫn mở.
- `loi\kho\kho_khoa.py`: `tao_chia` xét thư mục chìa ngay sau khi xét người; đọc chìa qua một hàm trong báo `ThieuChia` khi nơi dữ liệu không có thư mục chìa.

**Gạch 2: `mo.py`**
- Lối riêng `mo_he_thong_cho_so_nguoi(noi)`: đúng một tham số, chỉ mở `he_thong.sqlite` đã có (chưa có thì `KhongCoKho`, không tạo tệp nào), không nhận và không sinh `NguCanhNguoi`. Kho trả về: ô `nguoi` trống, ô mới `so_nguoi_mo` là đúng (dấu "do Sổ người mở"; kho mở bằng lối thường thì sai). Theo lời 1.6b để lại, lối này đi qua cùng một hàm trong `_mo_tep` với mọi lối mở: gốc là đường thật, không thư mục nào trên đường là lối nối, quyền tệp, WAL, đổi khuôn, dòng nhận mặt, bảng năm ô, rồi đặt ô `che_do`; `la_kho_thu` dùng được trên kho đó.
- Hàm cần biết ai gặp ô người trống thì từ chối: `KhoKhoa` không dựng được trên kho của lối riêng (và nay chỉ nhận đúng `Kho` loại khoa). Thùng rác và quyền xem tự đòi `NguCanhNguoi` ở tham số của chúng, đưa ô người trống vào là `TuChoi` sẵn.
- Bỏ tham số `thu_muc_doi` khỏi `mo_kho`, `mo_he_thong`, `mo_so_bo_nao`, `mo_rieng`, `mo_kho_khoa`. Bộ tệp đổi khuôn chỉ lấy từ hằng `THU_MUC_DOI`.
- Hàm `don_wal(kho)`: chạy `wal_checkpoint(TRUNCATE)` trên kết nối của kho, tệp WAL về rỗng. Chỉ nhận đúng `Kho` do `mo.py` mở. Còn kết nối khác đang đọc dở, hay chính kết nối này đang giữa một giao dịch, thì ném `ChuaDonDuoc` (lỗi mới, con của `LoiKho`), không lặng lẽ coi như xong. Chưa ai gọi: Sổ vết gọi ở 1.8d.
- Chưa siết ai mở được kho hệ thống, đúng phiếu (việc của 1.7c).

**Gạch 3: phần "chỉ `mo.py` nối SQLite" quét cả `loi\`**
- Bài `test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi_khong_co_mac_dinh` nay quét mọi tệp `.py` của `loi\` (không chỉ `loi\kho\`), bắt cả `connect(`, `from sqlite3 import`, `import sqlite3 as`, `dbapi2`, `_sqlite3`, `apsw`; chỉ `kho/mo.py` được có. Thêm: tên `noi_tho` chỉ có ở `kho/mo.py` và `kho/doi_khuon.py`.

**Tệp sửa**: `loi\kho\noi.py`, `mo.py`, `kho_khoa.py`, `loi.py`, `quyen_tep.py` (một dòng, xem mục 6 điểm 1); `kiem_thu\p01\kho_du_lieu\conftest.py`, `test_mo_kho.py`, `test_kho_khoa.py`, `test_kho_thu.py` (ba chỗ, xem mục 4 và mục 6 điểm 2). Không tệp mới ngoài bàn giao này.

## 3. Đường vượt rào nào, bài nào giữ

| Đường của báo cáo | Bài | Bị chặn bằng |
|---|---|---|
| L1, phần gốc ở lát 1.6: `Kho.nguoi` giữ một ngữ cảnh cấp chu, lấy ra (`lot = so.kho.nguoi`) rồi mở sổ bộ não khác, tạo kho mới | `test_mo_kho.py::test_kho_mo_bang_loi_rieng_de_trong_o_nguoi_khong_ngu_canh_nao_lot_ra` | Kho của lối riêng không có ngữ cảnh nào để lấy (`lot` là trống, không ô nào của `Kho` là `NguCanhNguoi`); đưa `lot` vào `mo_so_bo_nao` (cả `tao=True`), `mo_he_thong`, `mo_rieng`, `mo_kho_khoa`, `tao_chia` đều `TuChoi`; kho mới không sinh ra; `KhoKhoa` trên kho đó `TuChoi`; `mo.py` không có chỗ nào dựng `NguCanhNguoi`, không hằng ngữ cảnh dựng sẵn |
| L1: lối riêng không được là đường tắt qua các rào của 1.6b | `test_loi_rieng_cua_so_nguoi_qua_du_cac_buoc_xet_nhu_moi_loi_mo` | gốc qua lối nối, gốc có đoạn hai chấm: `TuChoi`; kho thử chép đi, kho thật trong thư mục tên kho thử, tệp sổ bộ não giả làm kho hệ thống: `KhoLa`; quyền tệp mở rộng: `QuyenTepLa` |
| L1: lối riêng không tạo kho | `test_loi_rieng_cua_so_nguoi_chi_mo_kho_he_thong_da_co_khong_tao_kho` | `KhongCoKho`, gốc không có tệp nào; thứ không phải `NoiDuLieu` thì `TuChoi` |
| K5: ai được gọi lối riêng | `test_chi_so_nguoi_duoc_goi_loi_rieng_quet_moi_thu_muc_san_pham` | quét mọi thư mục ở gốc kho code trừ `bo_bai`, `dung`, `goc`, `kiem_thu`, `phieu`, `thu`: chữ `cho_so_nguoi` chỉ được có ở `loi/kho/mo.py` và `loi/nguoi/so.py`; cấm `getattr(mo, ...)` |
| NÊN SỬA 11: tệp chìa cạnh dữ liệu, sao lưu cả thư mục dữ liệu là sao luôn chìa | `test_kho_khoa.py::test_tep_chia_o_thu_muc_chia_chep_ca_goc_du_lieu_khong_mang_theo_chia` | tệp chìa ở thư mục chìa, dưới gốc không tệp nào tên có chữ chia hay chứa nội dung tệp chìa; chép nguyên gốc dữ liệu đi nơi khác thì `ThieuChia`, `soat` kê khoá phải nhập lại |
| Bài phiếu đòi: thư mục chìa nằm trong gốc thì từ chối | `test_thu_muc_chia_trung_hay_nam_trong_goc_du_lieu_thi_tu_choi` (7 ca: trùng, trong, trong sâu, bao gốc, đường tương đối, chuỗi, viết hoa khác trên Windows) | `TuChoi` lúc dựng `NoiDuLieu` |
| Cùng điểm, đường vòng: thư mục chìa tên ở ngoài mà ruột ở trong gốc (lối nối), đoạn hai chấm, lối nối trỏ ra ngoài | `test_thu_muc_chia_qua_loi_noi_hay_doan_hai_cham_vao_goc_du_lieu_thi_kho_khoa_khong_mo` | `TuChoi` ở `mo_kho_khoa`, `mo_kho` loại khoa, `tao_chia`; không tệp chìa nào sinh ra |
| Thư mục chìa trống hay chưa có | `test_thu_muc_chia_de_trong_hay_chua_co_thi_kho_khoa_khong_mo_cac_kho_khac_van_mo` | `KhongCoThuMucChia`, không tạo `khoa.sqlite`, không tự tạo thư mục chìa; ba loại kho kia vẫn mở |

Bài khác thêm: `test_noi_du_lieu_co_thung_rac_duoi_goc`; `test_don_wal_thi_chu_da_bo_khong_con_trong_tep_nao_cua_kho` (trước khi dồn tệp WAL còn chữ cũ, sau khi dồn tệp WAL rỗng và không tệp nào của gốc còn chữ đó; hai ca chưa dồn được thì `ChuaDonDuoc`). Nhãn: bài lối mở là T1.16 (lát 1.6, mã 35.69, câu 11, P6; bài dồn WAL mang P3), bài thư mục chìa là T1.36 (mã 30.20, câu 219, P6, C8.3). Bảng mục 5 trang chi tiết không giao nhãn câu mới cho phiên này.

**Nói thẳng về L1**: đường L1 trên Sổ người thật HÔM NAY VẪN CÒN. `loi\nguoi\so.py` vẫn mở kho bằng hằng ngữ cảnh cấp chu và chưa gọi lối riêng; phiên này không được đụng tệp đó. L1 chỉ đóng khi 1.9b chuyển Sổ người sang lối riêng và bỏ hằng. Phiên này mới làm phần ở tầng kho và chứng minh ở tầng kho.

## 4. Bài cũ đã đổi, từng bài và lý do

1. `test_mo_kho.py`, sáu bài đổi khuôn (`test_doi_khuon_chay_luc_mo_va_sao_mot_ban_truoc_khi_doi`, `test_ban_sao_da_co_thi_khong_ghi_de`, `test_buoc_doi_hong_thi_lui_het_khong_doi_nua_chung`, `test_tep_doi_danh_so_sai_thi_khong_mo`, `test_kho_moi_hon_code_thi_khong_mo`, `test_khoi_phuc_ban_truoc_doi_khi_khong_ai_dang_mo`): bỏ `thu_muc_doi=doi` ở 12 lời gọi, lấy thư mục đổi khuôn riêng từ đồ dùng mới `doi` (vá hằng `mo.THU_MUC_DOI` bằng `monkeypatch`). Lý do: tham số bị bỏ (K16). Điều từng bài kiểm không đổi.
2. `test_mo_kho.py`, `test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi_khong_co_mac_dinh`: phần quét `sqlite3.connect` từ `loi\kho\` rộng ra cả `loi\` và bắt thêm cách viết khác (phiếu giao); thêm phần soát mọi hàm công khai tên `mo_` và ngoại lệ có tên. Chặt hơn, không bỏ điều nào.
3. `conftest.py`, đồ dùng `noi` và `noi_thu`: đưa thêm thư mục chìa trong `tmp_path` (`chia`, `may\chia-thu`), ngoài gốc. Lý do: kho khoá nay đòi thư mục chìa.
4. `test_kho_khoa.py`, `test_chep_khoa_sqlite_di_noi_khac_khong_co_chia_thi_khong_giai_duoc_khoa_nao`: nơi dữ liệu `cho_khac` nhận một thư mục chìa rỗng. Lý do như trên; mọi lời khẳng định giữ nguyên.
5. `test_kho_thu.py`, hàm dùng chung `_noi(goc)`: tạo và đưa thêm một thư mục chìa đặt cạnh đường thật của gốc. Lý do như trên (các bài đó mở cả kho khoá ở gốc dựng tay).
6. `test_kho_thu.py`, `test_khong_hang_co_tham_so_bien_moi_truong_nao_noi_mot_duong_la_kho_thu`: bỏ `thu_muc_doi` khỏi tập tên tham số cho phép (1.6b dặn); danh sách ô của `NoiDuLieu` từ `["goc"]` thành `["goc", "thu_muc_chia"]` (luật mới buộc thêm ô; đó là một đường dẫn, không phải cờ chế độ); thêm dòng soát lối riêng chỉ nhận `noi`.

Không bài nào bị xoá, bỏ qua hay làm yếu. Không đụng bài của lát khác.

## 5. Chỗ tự chọn kỹ thuật

- Tên: ô `thu_muc_chia`, hàm `thu_muc_chia_that`, ô `Kho.so_nguoi_mo`, hàm `don_wal`, lỗi `KhongCoThuMucChia`, `ChuaDonDuoc`, hàm trong `_mo_tep`.
- Thư mục chìa BAO gốc dữ liệu cũng bị từ chối, không chỉ nằm trong: chữ bản gốc là "không trùng và không nằm trong", phiên chọn chặt hơn vì tệp chìa đặt ở thư mục cha thì vẫn nằm cạnh dữ liệu. Hệ quả: không đặt được thư mục chìa là thư mục cha của gốc.
- Thư mục chìa phải là đường thật, so bằng chuỗi như gốc (cùng hệ quả điểm chờ 1 của 1.6b: viết khác hoa thường, ổ gán tên đều bị từ chối).
- Thư mục chìa chỉ được xét lúc mở kho khoá và lúc tạo chìa; lúc dựng `NoiDuLieu` chỉ xét bằng chữ, vì thư mục có thể chưa có.
- Lối riêng chạy cả đổi khuôn như mọi lối mở (kho hệ thống cũ được nâng khuôn khi Sổ người mở trước).
- `don_wal` không trả gì; không dồn được thì ném lỗi, để bên gọi không tưởng là đã sạch.
- Đã thử rồi bỏ: bật `PRAGMA secure_delete` lúc mở kho. Phiếu không giao, và phép thử của phiên (sửa một ô thành chữ rỗng) không cho thấy chữ cũ nằm lại trong tệp kho khi tắt nó, nên không giữ. Xem mục 6 điểm 4.

## 6. Chờ điều phối

1. **Đụng `loi\kho\quyen_tep.py`, một dòng, ngoài danh sách tệp của 1.6c** (tệp nằm trong mục 7, thuộc danh sách của 1.6d). `soat_noi` duyệt `noi.chia`; nay ô đó có thể trống nên thêm `tep is None or` vào điều kiện bỏ qua. Không làm thì mọi lần mở kho ở nơi dữ liệu không có thư mục chìa đều hỏng. Tệp chìa khi có vẫn được xét quyền như cũ (bài `[chia]` của T1.36 còn xanh).
2. **Đụng `test_kho_thu.py`, ba chỗ, ngoài danh sách tệp của 1.6c**: hai chỗ đầu do 1.6b và lời giao việc dặn, chỗ thứ ba (`_noi`) vì kho khoá đòi thư mục chìa. Kê ở mục 4.
3. **Thư mục chìa chưa được xét quyền tệp** (chỉ tệp chìa được xét). Phiếu giao việc đó cho 1.6d.
4. **Trang trống của tệp kho sau khi xoá dòng**: `don_wal` chỉ lo tệp WAL. SQLite mặc định không ghi đè vùng vừa giải phóng trong tệp kho khi xoá dòng hay rút ngắn ô; máy này `secure_delete` mặc định tắt. Sổ vết bỏ chữ bằng cách sửa ô thành rỗng thì phép thử của phiên không thấy chữ cũ còn, nhưng phiên chưa thử các ca khác (dòng dài tràn trang, xoá dòng). Đề nghị 1.8d thử trên đúng lệnh bỏ chữ của Sổ vết; nếu còn thì xin điều phối cho bật `secure_delete` trong `mo.py`.
5. **Kho mở bằng lối riêng vẫn là kết nối trần tới kho hệ thống**: code cùng tiến trình cầm được nó thì ghi thẳng được bảng. Bản gốc đã nhận là hở tới Phần 14. Ô `so_nguoi_mo` cũng dựng tay được như ô `che_do` (điểm chờ 4 của 1.6b).
6. **Bài quét ai gọi lối riêng soát theo chữ** `cho_so_nguoi` và cấm `getattr(mo, ...)`; nhập `mo` dưới tên khác rồi lấy hàm bằng chuỗi ghép thì bài chữ không thấy. Cùng loại "code cùng tiến trình cố ý".
7. Chưa nơi nào đưa thư mục chìa thật: bước cài đặt tạo gốc và thư mục chìa là lát 1.10. Cho tới đó kho khoá chỉ mở trong bài.

## 7. Chưa làm, chưa chắc

- Phần "quét cả `loi\`" và bài quét ai gọi lối riêng không thấy đỏ được trước khi sửa code theo nghĩa hẹp: code hôm nay vốn không vi phạm, bài đỏ lúc đầu chỉ vì hàm chưa có. Phiên không cố tạo vi phạm giả để xem bài bắt.
- Nhánh Linux chưa chạy (lối nối của bài dùng symlink trên Linux; ca viết hoa khác bị bỏ qua trên Linux). Lát 1.15.
- `don_wal` trên kho đang có nhiều kết nối của chính lõi (lát 1.10 trở đi) sẽ hay gặp `ChuaDonDuoc`; ai gọi lại, bao lâu, là việc của bên gọi (1.8d).
- `_dau_he_thong` vẫn mở thêm một kết nối trần mỗi lần mở kho khác kho hệ thống: phiên không gom, vì không cần cho bước 8.

## 8. Việc để lại cho phiên sau

- **1.6d**: xét quyền thư mục chìa, `thung_rac` (đã có `noi.thung_rac`, `noi.thu_muc_chia`), tệp `-wal`, `-shm`, `.truoc-*`; siết kho khoá theo L4; có thể gom dòng `tep is None` của `soat_noi` khi viết lại danh sách tệp phải xét.
- **1.7c**: `rac.py` dùng `noi.thung_rac` thay cho tự ghép `noi.goc / "thung_rac"`; luật kho hệ thống chỉ cấp chu mở trong `_duoc_mo` (lối riêng không đi qua `_duoc_mo`, không bị ảnh hưởng).
- **1.8d**: gọi `mo.don_wal(kho)` sau khi bỏ chữ, NGOÀI giao dịch; bắt `ChuaDonDuoc`; thử điểm 4 mục 6.
- **1.9b**: Sổ người gọi `mo.mo_he_thong_cho_so_nguoi(noi)`, bỏ hằng ngữ cảnh; kho trả về có `nguoi` trống, `so_nguoi_mo` đúng, `la_kho_thu(kho)` dùng được. Bài quét đã cho phép đúng `loi/nguoi/so.py`. Sổ vết do Sổ người dựng trên kho đó phải chịu được ô người trống.
- **1.6e**: tệp chìa nằm ở `noi.chia` trong thư mục chìa; `tao_chia` đã xét thư mục chìa trước khi ghi.

## 9. Số lần gọi công cụ

Khoảng 19 lần lúc ghi bàn giao này (trần 45). Dừng ở chỗ sạch: hai tầng xanh, đã ghi git.
