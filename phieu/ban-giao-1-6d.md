---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.6d: siết kho khoá, quyền tệp, cấu hình, công cụ khôi phục

Phiếu 1.6, bước 9 (bản sửa thiết kế số 5; điểm L4 và mục NÊN SỬA 10, 12, 14 của báo cáo kiểm an toàn). Phiên chỉ làm bước 9. Không làm bước 10 (1.6e): không viết phần giữ chìa, không viết `khoa_loi.py`, không tệp nào của phiên nhắc tên tắt của cơ chế giữ chìa của Windows, móc an toàn không chặn lần nào. Không đụng `loi\kho\mo.py`, `noi.py`, `chia.py`, `rac.py`, `loi\nguoi\`, `loi\vet\`. Bài mã hoá vẫn chạy bằng chìa giả của lát (đồ dùng `giu_chia_gia`), không tạo chìa thật.

## 1. Kết quả chạy thật

- `uv run dung\kiem.py ghi`: "1425 passed in 30.16s", "Tầng ghi: xanh trong 30.9 giây (trần 60)."
- `uv run dung\kiem.py lat 1.6`: "1425 passed in 30.16s", "Tầng lat: xanh trong 30.9 giây (trần 600).", "Bảng phủ tới lát 1.6: 40 mục đã tới, 1152 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (31.0 giây)."
- Trước phiên: 1391 bài. Sau phiên: 1425 (thêm 34 ca chạy, tính cả ca theo tham số). Không bài nào phải gắn nhãn `cham`; tầng ghi dài thêm khoảng 1,4 giây.
- Bài viết trước, thấy đỏ rồi mới sửa code: lần chạy đầu trên thư mục bài của lát là "56 failed, 124 passed". Sau khi sửa code: "180 passed".
- Bài của lát khác không bài nào đỏ: hai bài của `kiem_thu\p01\nguoi\` gọi `ghi_cau_hinh` không đưa người đều là lần ghi đầu ở một gốc mới nên vẫn qua.

## 2. Đã làm, theo từng gạch của bước 9

**Gạch 1: kho khoá** (`loi\kho\kho_khoa.py`)
- Cấp khach: `mo_kho_khoa` từ chối trước khi đụng tới tệp nào (kể cả `tao=True`); `KhoKhoa` không dựng được trên kho mang ngữ cảnh khách; `cat`, `mo`, `soat` xét lại người ở mỗi lần gọi.
- `mo`: dòng `ket_noi` là loi thì từ chối với mọi người, kể cả cấp chu; khoá chung (không bộ não) chỉ cấp chu mở; khoá của bộ não chỉ ngữ cảnh đang ở đúng bộ não đó (cấp chu ở bộ não khác cũng không, như cũ); dòng có `chu_tai_khoan` chỉ ngữ cảnh của đúng người đó, anh và Quản lý cũng không (câu 94). Lời từ chối giống nhau cho "không có" và "không được mở".
- `cat`: khoá chung chỉ cấp chu; khoá của bộ não đòi Quản lý của bộ não đó hoặc cấp chu đang ở bộ não đó; dòng mang `chu_tai_khoan` thì chỉ chính người đó cất (xem mục 6 điểm 1); `ket_noi` là loi thì từ chối với mọi người; cùng mã mà khác kết nối, bộ não hay chủ tài khoản thì từ chối như cũ. Hệ quả: không ai ghi đè được dòng có sẵn của người khác.
- `soat` chỉ kê khoá mà người đang dùng được mở (trước đây kê mã của mọi khoá cho mọi ngữ cảnh). Xem mục 6 điểm 3.
- `mo_kho_khoa` đóng kết nối nếu `KhoKhoa` từ chối, không để kết nối treo.

**Gạch 2: quyền tệp** (`loi\kho\quyen_tep.py`)
- Xét chủ của tệp: hàm thuần `chu_la(chu, toi)` (chủ chỉ được là tài khoản chạy lõi, SYSTEM, nhóm quản trị; không đọc ra chủ cũng là lạ); `doc_chu_va_quyen(duong)` đọc chủ và danh sách quyền trong một lần gọi hệ điều hành; `doc_chu`, `doc_quyen` là hai lối gọn. `soat_noi` thêm lời báo "chủ của tệp là ...". Nhánh Linux dùng cùng hàm (chủ phải là đúng `uid` chạy lõi).
- Mỗi lần mở kho xét thêm: thư mục chìa (việc 1.6c để lại), thư mục `thung_rac`, `cau_hinh.json` cùng mọi bản của nó ở gốc (`.truoc1`, `.truoc2`, `.hong-*`), tệp `-wal`, `-shm`, các bản `.truoc-*` cạnh `khoa.sqlite`, và tệp `-wal`, `-shm`, `.truoc-*` cạnh mỗi tệp kho đang được mở. `mo.py` không phải đổi: nó vẫn đưa tệp kho vào `them`, `soat_noi` tự kéo tệp đi kèm.
- Dòng `tep is None` của 1.6c vẫn giữ một chỗ, trong vòng lặp của `soat_noi`.
- `_win()` nay chỉ dựng một lần (trước đây dựng lại ở mỗi lần đọc), để số tệp phải xét tăng mà tầng ghi không chậm.

**Gạch 3: cấu hình** (`loi\kho\cau_hinh.py`, `loi\kho\loi.py`)
- `ghi_cau_hinh(duong, du_lieu, *, nguoi=None)`: đòi `NguCanhNguoi` cấp chu (qua `mo.can_nguoi`, để dấu niêm của 1.9e vào một chỗ là đủ). Chỉ được để trống người ở đúng lần ghi đầu: khi thư mục chưa có tệp nào tên `cau_hinh.json` hay bắt đầu bằng `cau_hinh.json.` (bản `.truoc1`, `.truoc2`, mọi bản `.hong-*`). Hàm `da_co_cau_hinh(duong)` trả lời câu đó.
- `doc_cau_hinh` vẫn không đòi người. Một bản không mở được sau đủ sáu lần đọc thì gọi `bao` rồi ném lỗi mới `CauHinhBiKhoa` (con của `LoiKho`), không đọc bản trước nào. Chỉ nội dung hỏng, và bản không có tệp, mới lùi như cũ.

**Gạch 4: công cụ khôi phục** (`loi\kho\doi_khuon.py`)
- `khoi_phuc_truoc_doi`: gốc phải là đường thật (`noi.goc_that()`); gỡ đoạn hai chấm và lối nối của đường tệp kho (`resolve`) rồi mới so; đường gỡ ra khác đường bên gọi đưa, trùng gốc, hay ra ngoài gốc thì `TuChoi`. Nơi dữ liệu phải đúng là `NoiDuLieu`, đường phải là `Path`.

**Tệp sửa**: `loi\kho\kho_khoa.py`, `quyen_tep.py`, `cau_hinh.py`, `doi_khuon.py`, `loi.py`; `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`, `test_cau_hinh.py`, `test_mo_kho.py`. Không đụng `conftest.py` (không cần). Không tệp mới ngoài bàn giao này.

## 3. Đường vượt rào nào, bài nào giữ

| Đường của báo cáo | Bài | Bị chặn bằng |
|---|---|---|
| L4: ngữ cảnh cấp khach đọc khoá chung của cả hệ thống | `test_kho_khoa.py::test_l4_ngu_canh_khach_khong_doc_khoa_chung_khong_doc_khong_ghi_de_token_cua_nguoi_khac` | `TuChoi` ngay ở `mo_kho_khoa`; lời lỗi không chứa giá trị |
| L4: ngữ cảnh cấp khach đọc token gắn `chu_tai_khoan` của người X | cùng bài | `TuChoi` |
| L4: ngữ cảnh cấp khach GHI ĐÈ token của X, cùng mã, cùng ba ô | cùng bài | `TuChoi`; mọi dòng của `khoa.sqlite` y nguyên từng byte bản mã hoá; X vẫn mở ra đúng token cũ. Thêm: khách cất khoá mới, khách soát, khách tạo kho khoá, dựng `KhoKhoa` trên kho trần đều `TuChoi` |
| L4, phần "khoá chung chỉ cấp chu mở" (bài phiếu đòi) | `test_khoa_chung_chi_cap_chu_mo_thanh_vien_chi_hoi_quan_ly_bi_tu_choi` (3 ca: Quản lý, Thành viên, Chỉ hỏi; mỗi ca ở bộ não 1 và 2) | mở và cất đè đều `TuChoi`; cấp chu ở bộ não nào cũng mở được |
| L4, câu 94: token cá nhân chỉ lượt của chính chủ tài khoản | `test_token_ca_nhan_chi_luot_cua_chinh_chu_tai_khoan_mo_duoc` | anh, Quản lý, Thành viên khác, Chỉ hỏi, chính X ở bộ não khác, cấp chu ở bộ não khác: đều `TuChoi`; X mở được |
| L4: cất không ghi đè dòng của người khác | `test_cat_khong_bao_gio_ghi_de_dong_co_san_cua_nguoi_khac` | bốn cách đè (đúng dòng của X; cùng mã bỏ chủ; cùng mã nhận là của mình; dòng mới mang tên X) với bốn cấp: `TuChoi`, kho y nguyên; X tự nhập lại thì được |
| L4: ai cất khoá của bộ não | `test_cat_khoa_cua_bo_nao_doi_quan_ly_hoac_chu_dang_o_bo_nao_do_hoac_chinh_chu_tai_khoan` | Thành viên, Chỉ hỏi, Quản lý và cấp chu của bộ não khác: `TuChoi`; Quản lý, anh, chính chủ tài khoản: được |
| Dòng khoá của lõi: hàm mở công khai từ chối mọi người | `test_dong_khoa_cua_loi_ham_mo_cong_khai_tu_choi_voi_moi_nguoi` (2 ca: dòng loi không bộ não, có bộ não) | bốn cấp, hai bộ não: `mo` và `cat` (đè, mới) đều `TuChoi`, lời lỗi không chứa bí mật. Bài tự ghi một dòng loi mã hoá đúng cách thẳng vào tệp, vì lối riêng của lõi là việc của 1.6e |
| `soat` kê mã khoá của người khác | `test_soat_chi_ke_khoa_ma_nguoi_dang_dung_duoc_mo` | mất chìa: mỗi người chỉ thấy mã khoá mình được mở |
| NÊN SỬA 10: tệp do tài khoản khác làm chủ, danh sách quyền sạch | `test_chu_cua_tep_la_tai_khoan_khac_thi_kho_khong_mo_du_danh_sach_quyen_sach` (5 ca: gốc, kho khoá, tệp chìa, thư mục chìa, kho hệ thống), `test_chu_cua_tep_chi_duoc_la_tai_khoan_chay_loi_system_nhom_quan_tri` | `QuyenTepLa`, lời báo nêu đúng tệp và đúng chủ lạ |
| NÊN SỬA 10: `-wal`, `-shm`, `.truoc-*`, `thung_rac`, `cau_hinh.json`, thư mục chìa chưa được xét | `test_quyen_that_tep_di_kem_bi_mo_rong_thi_kho_khong_mo` (10 ca, cấp quyền thật cho Everyone trong `tmp_path`) | `QuyenTepLa` nêu đúng tệp. Thứ ở gốc và tệp đi kèm của kho khoá chặn cả bốn loại kho; tệp đi kèm của kho hệ thống chặn kho hệ thống |
| NÊN SỬA 12: bản đang dùng bị khoá thì lõi chạy bằng bản trước mang mức rộng hơn | `test_cau_hinh.py::test_ban_dang_dung_bi_khoa_thi_dung_khong_lui_ve_ban_truoc_mang_muc_rong_hon`, và phần cuối của `test_tep_bi_khoa_thoang_qua_thi_doc_lai_toi_da_sau_lan` | `CauHinhBiKhoa` sau đúng sáu lần đọc, không đọc bản trước nào, `bao` được gọi |
| NÊN SỬA 12: ghi cấu hình không cần người | `test_lan_ghi_dau_khong_doi_nguoi_tu_lan_hai_doi_ngu_canh_cap_chu`, `test_con_ban_truoc_hay_ban_hong_thi_khong_phai_lan_ghi_dau` (4 ca), `test_lan_ghi_dau_ma_dua_nguoi_khong_phai_cap_chu_thi_van_tu_choi` | `TuChoi`, tệp cũ y nguyên, không tệp nào sinh ra |
| NÊN SỬA 14: công cụ khôi phục so đường bằng chữ | `test_mo_kho.py::test_khoi_phuc_go_doan_hai_cham_va_loi_noi_truoc_khi_so_duong_dan` (8 ca trong một bài) | `TuChoi`; tệp kho ngoài gốc y nguyên, không bản `khoi-phuc` nào sinh ra; đường thật trong gốc vẫn khôi phục được |

Nhãn: bài kho khoá và quyền tệp là T1.36 (lát 1.6, mã 30.20, câu 219, P6, C8.3); bài cấu hình là T1.8 (mã 32.36, P3); bài khôi phục là T1.16 (mã 04.32, P3). Bảng mục 5 trang chi tiết không giao nhãn câu mới cho phiên này, nên bài token cá nhân chưa mang nhãn câu 94 (mục 6 điểm 6).

**Nói thẳng**: phần "ngữ cảnh khách mở `he_thong.sqlite`, đọc bảng `nguoi`" của L4 HÔM NAY VẪN CÒN, đúng lời giao việc (1.7c làm ở `mo.py`). Chưa chạy được ca đổi chủ tệp thật (cần quyền riêng của máy): bài thay kết quả đọc chủ của đúng một tệp.

## 4. Bài cũ đã đổi, từng bài và lý do

1. `test_kho_khoa.py`, `test_khoa_cua_bo_nao_nao_chi_luot_cua_bo_nao_do_mo_duoc`: dòng "Quản lý của bộ não 2 mở được khoá chung" đổi thành bị `TuChoi`; thêm cấp chu ở bộ não 2 mở được khoá chung và không mở được khoá của bộ não 1. Lý do: luật mới "khoá chung chỉ cấp chu mở". Các lời khẳng định khác giữ nguyên.
2. `test_cau_hinh.py`, mười bài cũ: nhận thêm đồ dùng `anh`, mọi lời gọi `ghi_cau_hinh` đưa `nguoi=anh` (hàm giúp `_ghi_bon_ban(duong, anh)`). Lý do: ghi từ lần hai đòi cấp chu. Điều từng bài kiểm không đổi.
3. `test_cau_hinh.py`, `test_tep_bi_khoa_thoang_qua_thi_doc_lai_toi_da_sau_lan`, phần cuối: trước khẳng định "khoá mãi thì đọc sáu lần rồi lùi về bản trước"; nay khẳng định đọc đúng sáu lần rồi `CauHinhBiKhoa`, không đọc bản trước, có lời báo. Lý do: luật đổi (NÊN SỬA 12). Phần đầu (khoá hai lần rồi đọc được) giữ nguyên.

Không bài nào bị xoá, bỏ qua hay làm yếu. Không đụng bài của lát khác.

## 5. Chỗ tự chọn kỹ thuật

- Tên: hằng `KET_NOI_LOI`, `CAP_CAT_KHOA_BO_NAO`; hàm `chu_la`, `doc_chu_va_quyen`, `doc_chu`, `da_co_cau_hinh`; lỗi `CauHinhBiKhoa`.
- Tham số `nguoi` của `ghi_cau_hinh` chỉ đưa được bằng tên, mặc định trống. Đưa người mà không phải cấp chu thì từ chối cả ở lần ghi đầu.
- "Lần ghi đầu" xét theo tên tệp trong thư mục của tệp cấu hình; tệp tạm (tên bắt đầu bằng dấu chấm) không tính.
- Bản dự phòng gần nhất bị khoá cũng dừng (không chỉ bản đang dùng): cùng lý do, bản cũ hơn có thể rộng hơn.
- Công cụ khôi phục từ chối cả đường có đoạn hai chấm mà gỡ ra vẫn nằm trong gốc: chặt hơn chữ "gỡ rồi so", cùng cách với `goc_that` của 1.6b.
- `thung_rac` chỉ xét chính thư mục đó, không duyệt cây bên trong (duyệt cả cây ở mỗi lần mở kho thì chậm theo số món). Tệp bên trong do `rac.py` tạo, thừa quyền của thư mục.
- Tệp `-wal`, `-shm` biến mất giữa lúc soát (SQLite vừa dọn) thì bỏ qua, không coi là lỗi đọc quyền.
- Hàm cất công khai cũng từ chối `ket_noi` là loi, không chỉ hàm mở.

## 6. Chờ điều phối

1. **Dòng có `chu_tai_khoan`: chỉ chính người đó cất, kể cả cất lần đầu.** Chữ bản gốc cho Quản lý và cấp chu "cất một khoá của bộ não"; phiên chọn chặt hơn: Quản lý hay anh không tạo được dòng mang tên người khác (đặt một token vào tên người khác là đổi nơi dữ liệu chảy tới, F23). Nếu anh muốn Quản lý nối hộ tài khoản cho nhân viên thì nới một dòng trong `cat`.
2. **`mo.mo_kho(noi, khach, "khoa", "khoa")` vẫn trả kho trần** (kết nối tới `khoa.sqlite`, chỉ có bản mã hoá) vì `_duoc_mo` của `mo.py` chưa có luật cho loại khoa và tệp đó không thuộc phiên này. `KhoKhoa` không dựng được trên nó. Đề nghị 1.7c thêm một dòng cạnh luật kho hệ thống: loại khoa thì cấp khach bị từ chối. Bài L4 đã viết sẵn để nhận cả hai trường hợp.
3. **`soat` công khai không còn kê cả kho**: nó chỉ kê khoá người gọi được mở, và không bao giờ kê dòng loi. Việc soát cả kho lúc khởi động là hàm soát của lối riêng ở 1.6e (phiếu bước 10). Tới lúc đó, cấp chu ở một bộ não không thấy khoá hỏng của bộ não khác qua `soat`.
4. **Hàm cất công khai từ chối `ket_noi` là loi**: 1.6e phải ghi dòng loi bằng lối riêng của `khoa_loi.py`, không qua `KhoKhoa.cat`.
5. **Quyền tệp chưa xét**: thư mục cha của gốc (báo cáo có nêu, bản gốc không kê); cây bên trong `thung_rac`, `tep\`, `bo_nao\<mã>\` ngoài tệp kho đang mở; tệp `-wal`, `-shm` của các kho KHÁC kho đang mở và kho khoá.
6. **Nhãn câu 94** cho bài token cá nhân: bảng mục 5 không giao, phiên không tự gắn.
7. **Bước cài đặt (lát 1.10)** phải là nơi duy nhất gọi `ghi_cau_hinh` không đưa người. Ai xoá được hết mọi bản cấu hình (kể cả `.hong-*`) thì lần ghi kế lại là "lần đầu": đó là người đã có quyền ghi thư mục dữ liệu, ngoài tầm của hàm này.
8. Dòng vết doi_cai_dat cho mỗi lần ghi cấu hình là việc của bên gọi (bản gốc); phiên không ghi vết ở tầng kho.

## 7. Chưa làm, chưa chắc

- Nhánh Linux chưa chạy (lát 1.15): `chu_la` với `uid`, lối nối bằng symlink.
- Ca đổi chủ tệp thật trên Windows chưa chạy; phần đọc chủ thật có chạy (chủ của tệp trong `tmp_path` đọc ra là tài khoản chạy lõi hoặc nhóm quản trị).
- Các bài quét không có phần nào mới; phiên không thêm bài quét.
- Chìa vẫn là chìa giả trên Windows: T1.36 xanh chưa có nghĩa phần giữ chìa đủ (việc của 1.6e).

## 8. Việc để lại cho phiên sau

- **1.6e**: ghi dòng loi bằng lối riêng (điểm 4 mục 6); hàm soát lúc khởi động kê cả kho, kể cả dòng loi (điểm 3); bài `test_dong_khoa_cua_loi_...` đang tự ghi dòng loi bằng hai hàm trong `_may_ma`, `_gan_voi`, có thể đổi sang hàm sinh bí mật thật; hằng `kho_khoa.KET_NOI_LOI` dùng chung được.
- **1.7c**: thêm luật loại khoa cho cấp khach trong `_duoc_mo` (điểm 2); `rac.py` tạo `thung_rac` thì thư mục đó nay được xét quyền ở mỗi lần mở kho.
- **1.9e**: `ghi_cau_hinh` và `khoi_phuc_truoc_doi` đều đi qua `mo.can_nguoi`, dấu niêm vào đó là đủ; `KhoKhoa` cũng gọi `can_nguoi` ở mỗi lần `cat`, `mo`, `soat`.
- **1.10**: bước cài đặt là chỗ gọi `ghi_cau_hinh` lần đầu không người; lối khởi động bắt `CauHinhBiKhoa` (dừng và báo, không chạy bằng bản cũ).

## 9. Số lần gọi công cụ

Khoảng 24 lần lúc ghi bàn giao này (trần 45). Dừng ở chỗ sạch: hai tầng xanh, đã ghi git.

## Phiên ngắn: bài khuôn 0002 tự mang khuôn

- **Vì sao.** Các lát 1.7, 1.8, 1.9 sắp bỏ hằng `_KHUON` (bảng nay do tệp đổi khuôn tạo); bài so khuôn của bước 0002 đang đọc ba hằng đó nên phải tự đứng được. Phiên không đụng `loi\`.
- **Khuôn nằm ở đâu.** `kiem_thu\p01\kho_du_lieu\khuon_0002_mong_doi.json`, lấy bằng máy (script nháp ngoài kho chạy đúng ba hằng `rac._KHUON`, `so._KHUON`, `bang._KHUON` trong kho trắng trong bộ nhớ, chuẩn hoá bằng đúng hàm `_gon` của bài), không gõ tay. Mỗi loại kho: danh sách (kiểu, tên, câu lệnh đã chuẩn hoá) và các cột của `vet_moc` trước bước 0002. `he_thong`: 15 bảng, 5 chỉ mục, 1 trigger; `bo_nao`: 4 bảng, 1 chỉ mục.
- **Bài đổi.** `test_bang_cua_buoc_0002_dung_khuon_ba_tep_code_dang_tu_tao` đổi tên thành `test_bang_cua_buoc_0002_dung_khuon_da_chot`, nhãn `@bai("T1.16", ...)` giữ nguyên. Vẫn so tập tên, rồi từng bảng, chỉ mục, trigger, từng chữ đã chuẩn hoá; `vet_moc` vẫn so từng cột cộng đúng cột `so_da_xoa`. Bỏ hàm `_khuon_code` và mọi lệnh nhập `rac`, `so`, `bang`.
- **Một điều bài không còn đòi, lý do.** Đoạn cuối bài cũ chạy lại lệnh của ba hằng trên kho đã đổi khuôn rồi thấy không đổi gì. Đoạn đó thử chính ba hằng sắp bỏ, không thử bước 0002, nên không giữ được khi không đọc hằng nữa. Chừng nào ba tệp code còn tự chạy lệnh tạo bảng thì điều này không có bài nào giữ; hết khi các lát bỏ hằng.
- **Thử bài còn bắt lỗi.** Plugin pytest nháp ngoài kho (`va_0002.py`) chép `loi\kho\doi\` sang thư mục nháp, sửa một chữ trong hai tệp `0002_bang_loi.sql` của bản chép, rồi chỉ `KHO_CODE` của bài sang bản chép. Ba kiểu, cả ba đều đỏ ở cả `he_thong` và `bo_nao`: đổi `TEXT` thành `BLOB` ở cột đầu bảng `rac` (đỏ ở `('table', 'rac')`); thêm `DESC` vào chỉ mục đầu (đỏ ở `('index', 'vet_theo_viec')`); bỏ một `NOT NULL` của `vet_moc` (đỏ ở phép so cột). Tệp `.sql` trong kho không đổi.
- **Kết quả.** Hai lệnh xanh, dòng kết quả ở lời ghi git và báo cáo của phiên.

## Phiên ngắn: dấu niêm so gốc ở kho khoá và công cụ khôi phục (phần còn sót của M2)

- **Vì sao.** Phiên 1.9f gắn dấu niêm với gốc dữ liệu nhưng để lại hai hàm của lát 1.6 gọi `can_nguoi(nguoi)` trần: `kho_khoa.tao_chia`, `doi_khuon.khoi_phuc_truoc_doi`.
- **Sự thật đo được trước khi sửa.**
  - `khoi_phuc_truoc_doi`: lọt thật. Chủ kho thử (vào từ Telegram hay tại máy) và Chủ của một gốc thật khác đều khôi phục được tệp kho của gốc này.
  - `tao_chia`: KHÔNG tạo được chìa bằng ngữ cảnh gốc khác, vì trước khi ghi chìa hàm gọi `mo_kho`, nơi đã so gốc. Chỗ hở chỉ là thứ tự: khi chưa có kho khoá, người gốc khác nhận lời "chưa có kho khoá" (đọc được trạng thái của gốc này) thay vì bị từ chối vì gốc. Bài M2 của 1.9f kê tên hàm này vì cảnh của nó không có kho khoá.
  - `KhoKhoa` (lúc dựng và ở mỗi lần `cat`, `mo`, `soat`): lọt nếu ô `nguoi` của `Kho` bị thay bằng ngữ cảnh gốc khác (`dataclasses.replace`, hay gán đè `_kho`).
- **Đã sửa, đều trong `loi\kho\`.**
  - `kho_khoa.py`: hàm trong mới `_goc_cua(noi)`; `tao_chia` và `mo_kho_khoa` gọi `can_nguoi(nguoi, _goc_cua(noi))` trước khi nhìn tệp nào; `KhoKhoa.__init__` và `KhoKhoa._nguoi` đi qua hàm trong mới `_nguoi_cua_kho(kho)`: đúng loại kho, rồi `can_nguoi(kho.nguoi, kho.goc)`, rồi `mo.la_kho_da_mo(kho)` (chỉ đúng đối tượng `Kho` mà `mo.py` đã trả; bản `replace` cả ô `nguoi` lẫn ô `goc`, hay bản chép nguyên ô, bị từ chối lúc dựng và ở mỗi lần `cat`, `mo`, `soat`). Thứ tự đó giữ nguyên lời "dấu niêm" mà bài `test_kho_khoa_tren_mot_kho_dung_tay_cung_kiem_dau` của lát 1.9 đang đòi. Cả bốn chỗ gọi trần của tệp đã hết.
  - `doi_khuon.py`: `khoi_phuc_truoc_doi` gọi `mo.can_nguoi(nguoi, noi.goc_that() ...)`.
  - Sau phiên, trong `loi\kho\` chỉ còn bốn chỗ của `rac.py` gọi trần (việc của phiên sau). `cau_hinh.py`, `mo.py` đã đưa gốc từ 1.9f.
- **Bài thêm** (`kiem_thu\p01\kho_du_lieu\test_dau_gan_goc.py`, tệp mới, 3 bài, nhãn T1.16 như `test_mo_kho.py`; cả ba đỏ trước khi sửa). Ngữ cảnh do Sổ người THẬT của ba gốc trong `tmp_path` dựng, bằng hàm giúp có sẵn `dung_so` của `kiem_thu\p01\nguoi\conftest.py`; không viết lối đóng dấu mới. Ba ngữ cảnh lạ: Chủ kho thử từ Telegram, Chủ kho thử tại máy, Chủ gốc thật khác, cùng mã với Chủ gốc này.
  - `test_M2_tao_chia_...`: chưa có kho khoá và đã có kho khoá đều bị từ chối đúng lời "gốc dữ liệu khác", mọi tệp của gốc và thư mục chìa y nguyên; `mo_kho_khoa` cũng thế; Chủ đúng gốc thì tạo được.
  - `test_M2_kho_khoa_dang_mo_bi_thay_o_nguoi_...`: `KhoKhoa(bản replace)`, rồi `mo`, `soat`, `cat` trên kho bị gán đè đều bị từ chối, bảng `khoa` không đổi; ba kiểu bản giả: thay ô `nguoi`, thay cả ô `nguoi` lẫn ô `goc`, chép nguyên ô (hai kiểu sau thêm ở nhịp hai, đỏ trước khi có `la_kho_da_mo`).
  - `test_M2_khoi_phuc_truoc_doi_...`: ba ngữ cảnh lạ bị từ chối, mọi tệp của gốc y nguyên từng byte; Chủ đúng gốc thì khôi phục được.
- **Bài cũ.** Không bài nào của lát 1.6 đổi. Một tệp của lát 1.9, `kiem_thu\p01\nguoi\test_lot_moi_luot_hai.py` (điều phối mở đường ở mục 7 phiếu 1.6, commit `40c4c59`), chỉ gỡ tên: `CHUA_SO_GOC` còn `{"mo.can_nguoi"}`; bảng gọi trần của bài quét M2 còn `{"loi/kho/rac.py::can_nguoi": 4}`. Lời ghi chú ngay trên `CHUA_SO_GOC` còn viết "ba chỗ": em không sửa vì chỉ được gỡ tên.
- **Còn hở.** Không còn chỗ nào của `kho_khoa.py`, `doi_khuon.py` em biết. `KhoKhoa.nd` vẫn công khai (NÊN SỬA 5), `rac.py` còn bốn chỗ gọi trần: phiên sau.
- **Kết quả, chạy thật.** `uv run dung/kiem.py ghi`: `1559 passed, 2 skipped`, "Tầng ghi: xanh trong 35.0 giây (trần 60)" (lúc ghi git `dbf4fe2`). `lat 1.6`: "Lát 1.6: xanh (37.2 giây)", bảng phủ 44 mục đã tới, 0 chỗ đỏ. `lat 1.9`: "Lát 1.9: xanh (37.4 giây)", bảng phủ 82 mục đã tới, 0 chỗ đỏ. Trước phiên 1.556 bài, thêm 3. Khoảng 25 lần gọi công cụ.
