---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao lát 1.3: Hợp đồng M1 tới M4

Lát chưa trọn và **chưa ghi được vào git**. Code và bài đã viết, 388 bài T1.21 xanh. Còn hai chỗ đỏ, cả hai phải chờ điều phối: bộ gác phạm vi không nhận ba tệp `m2_quyen.py`, `m3_the.py`, `m4_viec.py`, và vân tay bảng đổi tên chưa được duyệt. Em không dùng `--no-verify`, không sửa phiếu, không sửa bộ gác.

## Đã làm, kèm tệp

- `loi\hop_dong\chung.py` (263 dòng): kiểu gốc `BanGhi` (mọi bản ghi có `ma`, `luc_tao`, `ban`) và `GiaTri`; `TuChoi`; `kiem(ban_ghi)` cho đầu gửi, `gui(ban_ghi)` kiểm rồi đổi ra dữ liệu thô, `nhan(Kieu, du_lieu)` cho đầu nhận. Thiếu trường, thừa trường, sai kiểu, giá trị ngoài danh sách, sai số bản đều bị từ chối ở cả hai đầu, có lời nói rõ trường nào. Sai số bản thì lời ghi "hợp đồng M1 đang ở bản 1, không nhận bản 2". `BangChung` là con trỏ ba loại (lan_goi, tep, phieu_kiem), không có chỗ cho chữ tự do.
- `loi\hop_dong\cua.py`: hằng `CUA` 12 tên, `cua_duoc_vao(ten, la_kho_thu)`; `bo_chay` chỉ mở trên kho thử.
- `loi\hop_dong\ngan.py`: hằng `NGAN` 11 tên, `NGAN_CHO` (đang trống, xem dưới), bảng `kiem_ngan`, `ngan_chay_duoc(ten, co_ngan)` (chưa có ngăn thì chỉ `chung`), giao diện `GiaoDienNgan` (`ngan_da_xong() -> bool`, `chay(ngan, loai_luot, ...)`) và `TuThuNgan`. Chỉ khai, không có cách chạy.
- `loi\hop_dong\m1_nguoi.py` (12 bảng, `NguCanhNguoi`, `ChuaMo`, `KhongCoNguon`, giao diện `SoNguoi`), `m2_quyen.py` (10 bảng, `YDinh`, `TinhTrang`, `QuyetDinh`, `khuon_con_hieu_luc`, `dem_dung_du`, `dat_tinh_trang`, `muc_cua_ung_dung`, giao diện `CuaQuyen`), `m3_the.py` (bảng `the`, `han_the`, giao diện `TheHoi`), `m4_viec.py` (8 bảng của bộ não, 4 bảng ngăn riêng, `QuyTrinh`, giao diện `SoViec` chỉ có `tinh_hinh_viec`). Mỗi tệp một số bản `BAN = 1`. Tệp dài nhất 355 dòng.
- `loi\__init__.py`, `loi\hop_dong\__init__.py`.
- `kiem_thu\p01\hop_dong\`: `test_hop_dong_truong.py`, `test_hop_dong_luat.py`, `mau_hop_dong.py` (dựng mẫu), `conftest.py`.
- `dung\doi_ten_cong_cu.json`: bảng đổi tên, chờ duyệt (mục riêng dưới đây).

Những chỗ đã gộp có từ lát này: `canh` bốn nguồn; `viec.hoi_thoai`; hai cột `loc`, `vi_sao_loc` chỉ ở `goi_y`; không bảng mục tiêu; bốn bảng ngăn riêng mang `KHO = "rieng"`; `tinh_hinh_viec` là hàm đọc duy nhất; chỉ `dem_dung` có ô `da_dung`, `can`.

## Bảng đổi tên công cụ, chờ điều phối duyệt

- Khuôn JSON phẳng `{"tên giả": "tên thật"}`, 76 tên, một đổi một (`kiem.kiem_doi_ten` trả rỗng).
- Luật em dùng: 11 công cụ của chính Zero bỏ tiền tố `zero_` (`zero_hoi_lai` thành `hoi_lai`, `zero_bao_an_toan` thành `bao_an_toan`, `zero_tinh_hinh_viec` thành `tinh_hinh_viec`, và `tim_tri_nho`, `nho`, `viec_cua_toi`, `lich_hen`, `tao_viec`, `sua_viec`, `dung_viec`, `hoi_bo_nao`), vì trang Nền kỹ thuật gọi `hoi_lai`, `bao_an_toan` không có tiền tố. 65 tên còn lại giữ nguyên, vì chưa trang nào đặt tên thật cho công cụ của ứng dụng.
- Em không dùng dấu chấm như ví dụ trong bài T1.35 (`pos.doc_don`): tên công cụ gửi cho Claude chỉ nhận chữ, số, gạch dưới, gạch ngang.
- Vân tay hiện tại (xuống dòng kiểu LF): `4b08eb26342c9f0a9f7bb4e161e156aae6b21040cfd4f9dccfc1843b6a3f3a7e`. Soát bằng `uv run dung\kiem.py van-tay`.
- **Cần để ý**: `.gitattributes` có `* text=auto`, máy đặt `core.autocrlf=true`, mà tệp này chưa có dòng `-text`. Git có thể đổi xuống dòng khi lấy tệp ra, làm vân tay đổi. Đề nghị điều phối thêm `dung/doi_ten_cong_cu.json -text` (và `dung/hang_da_duyet.json -text`) trước khi ghi vân tay.
- Số tên lệch nhau: phiếu ghi 74, sổ tiến độ ghi 71, tệp thật có 76.

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu đỏ: `ModuleNotFoundError: No module named 'loi'`. Sau khi code: 388 xanh.
- `uv run pytest kiem_thu\p01\hop_dong -q`: **388 xanh**, 0,6 giây. Tất cả mang nhãn `@bai("T1.21", lat="1.3", ma=[], cau=[...], nguyen_ly=["P5"])`; bài chỗ đã gộp thêm `P9`.
- `uv run dung\kiem.py ghi`: 441 xanh, **1 đỏ**, 13,9 giây (trần 60). Bài đỏ là `kiem_thu/p01/gac/test_gac.py::test_kho_that_qua_bo_gac`, vì bộ gác phạm vi báo ba tệp dưới đây.
- `uv run dung\kiem.py lat 1.3`: **đỏ**, 14,7 giây. Bảng phủ tới lát 1.3: 23 mục đã tới, 0 chỗ đỏ. Hai nhóm đỏ:
  1. `phạm vi: loi/hop_dong/m2_quyen.py`, `m3_the.py`, `m4_viec.py nằm ngoài mục 7 của phiếu 1.3`.
  2. `vân tay: dung/doi_ten_cong_cu.json: chưa được điều phối duyệt` (chỗ đỏ đã báo trước).
- Bài T1.21 phủ: trường đúng từng chữ cho 50 kiểu (bảng `TRUONG` chép tay từ mục 6); 33 danh sách giá trị đúng từng chữ; thiếu trường, sai kiểu, giá trị lạ, sai số bản bị từ chối ở cả hai đầu; cửa ngoài `CUA`; mục việc ngoài năm trạng thái; mục xong thiếu con trỏ bằng chứng; thẻ sửa luật thiếu `luat_cu`, thiếu `tin_goc`, không đúng hai phương án; ngăn ngoài `NGAN`; `co_ngan` không truyền vào được; `dem_dung`; `khuon_con_hieu_luc`; `ranh_gioi`; thiếu `muc_ung_dung` là `ChuaNoi`; hạn thẻ 15 phút và 2 giờ, 4 giờ và 24 giờ.

## Chưa làm

- **Chưa commit.** Mục 7 ghi "`loi\hop_dong\m1_nguoi.py` tới `m4_viec.py`". Bộ gác chỉ đọc tên nằm trong dấu nháy ngược, nên chỉ nhận `m1_nguoi.py`; ba tệp còn lại bị coi là ngoài phạm vi, kể cả khi chưa add. Móc pre-commit vì thế đỏ với mọi lần ghi. Em đã bỏ hết đánh dấu add để điều phối ghi phiếu được.
- `NGAN_CHO` để trống: trang tả bằng lời ai chạy ở ngăn nào nhưng không nêu tên các loại lượt.
- 35 trường mang dấu `ChuaKhoa` (trong bảng `TRUONG` là dấu `~`): trang có trường nhưng chưa nêu tên ô bên trong hoặc kiểu. Hiện chỉ kiểm có mặt; trường tiền thì chặn số thực.

## Còn nghi ngờ, hợp đồng muốn đổi

**A. Hai chỗ nói khác nhau (em theo mục 6 từng chữ, không tự chọn khác)**
1. `NguCanhNguoi`: thiết kế mục 3 ghi 5 trường, mục 6 ghi 7 (thêm `phien`, `nhom?`). Em theo mục 6.
2. `cua_vao.loai`: mục 6 kể 5 cửa của người, câu kế nói "chỉ nhận tên trong hằng `CUA`" (12 tên). Em lấy 5. Hệ quả: khách và `bo_chay` không có dòng `cua_vao`.
3. `dem_dung` kể `ma` như một trường riêng, trùng `ma` chung của mọi bản ghi. Em hiểu là mã của thứ được đếm và không ép khuôn ULID cho bảng này. Xin xác nhận.
4. Phiếu bước 4: shop mới phải có người bấm. Mục 6 chỉ kể "khuôn mức trên 0, đơn, lịch". Em theo phiếu, vì chặt hơn.
5. Trường không có dấu `?` nhưng lời tả cho thấy có lúc chưa có: `muc_ung_dung.loai_hop` (chỉ với email, lịch), `lan_chay.ket_qua` và `ly_do_ket_thuc` (lượt đang chạy), `canh.lan_truoc` (lần quét đầu), `viec.xong_khi` (trang ghi "bắt buộc khi có viec_me"). Em để bắt buộc như chữ. Đề nghị thêm `?` cho bốn trường đầu.
6. `the`: lời tả nói code điền "số tiền", nhưng danh sách trường không có ô nào cho số tiền. Em không thêm. Đề nghị `so_tien?`.
7. `QuyetDinh` của M2 và bảng `quyet_dinh` của M4 trùng tên. Lớp của M4 em đặt `DongQuyetDinh`, tên bảng vẫn là `quyet_dinh`.
8. `the.bang_chung`, `goi_y.bang_chung` bắt buộc và là con trỏ ba loại. Thẻ hỏi lại, gợi ý từ đọc lại chat không có thứ nào hợp ba loại đó. Đề nghị cho trống, hoặc thêm loại `tin`.

**B. Trang thiếu, kèm đề nghị**
1. Tiền (mục 5: số nguyên kèm loại tiền, chưa có tên hai ô): `tran_api_thang`, `toi_da_lan`, `toi_da_thang`, `da_dung_thang`, `go_ma_tu`, `tu_chay_duoi`, `so_tien`, `ngan_sach.tien`, `lan_chay.tien`. Đề nghị kiểu `Tien(so, loai_tien)`.
2. Danh sách chưa có tên ô: `vai.bat_tat`; `khuon.o_trong` (đề nghị `ten`, `kieu`, `lay_tu`); `viec.xong_khi` (`noi_dung`, `ai_viet`); `QuyTrinh.muc` (`noi_dung`, `tieu_chi`, `nguoi_lam`); `the.ban_giao` (`tom_tat`, `khach_can`, `da_noi`, `con_hua`, `vi_sao_chuyen`); `the.loi_kem` (`noi_dung`, `cua_ai`); `nhom` ở `NguCanhNguoi` và `TinhTrang` (`nguoi`, `cap_thap_nhat`); `kiem_ngan.ket_qua_bai` (`ma_bai`, `ket_qua`); `quyet_dinh.cua_ai` (`nguoi` kèm `tin_goc`, hoặc `zero`); `PhuongAn.so_lieu`.
3. Kiểu chưa rõ: `khuon.gio`, `khuon.khoang_so`, `luat_rieng.pham_vi`, `tran_goi_nguoi`, `viec.lich`, `viec.buoc_ke`, `canh.tham_so`, `buoc.vao`, `buoc.ra`, `bac_model.bac`, `san`, `nho_toi`, `viec_cua_toi.lap`, `thoi_quen.ngay_nao`, `ngay_cua_toi.huy_hieu`.
4. `NGAN_CHO`. Đề nghị: `claude_anh` ở `zero-anh`; `claude_nhi` ở `zero-nhi`; `claude_cuong` ở `zero-cuong`; `codex` ở `zero-codex`; `grok` ở `zero-grok`; `gemini` ở `zero-gemini`; `lenh_may`, `mcp_tu_viet`, `bai_kiem_code`, `mo_tep_la` ở `zero-lenh`; `claude_api` ở `zero-api`; `trinh_duyet` ở `zero-web`; `cong_khai` ở `zero-cong`; `loi`, `bam_go` ở `chung`. Cần thêm một chỗ nói loại nào là "của anh".
5. `NGAN`: `zero-web-<bộ não>` và tài khoản của người thêm sau là tên theo mẫu, hằng không chứa được. Hiện bị từ chối. Đề nghị: thêm tên vào hằng lúc tạo.
6. `khuon_con_hieu_luc(khuon, tinh_trang)`: `tinh_trang` không có giờ hiện tại, nên không so được `het_han`. Em để đóng: khuôn có `het_han` luôn trả sai kèm lời. Hệ quả: khuôn có tiền chưa bao giờ còn hiệu lực. Đề nghị thêm tham số `luc`, hoặc ô giờ trong `tinh_trang`. Ô trống mang chữ lạ cũng chưa xét ở hàm này, vì cần tham số thật của lời gọi.
7. Kiểu không phải bản ghi (`NguCanhNguoi`, `YDinh`, `TinhTrang`, `QuyetDinh`, `BangChung`...) không có `ban`, nên sai số bản chỉ bắt ở bản ghi. Đề nghị: giữ.
8. Chưa có danh sách giá trị: `NguCanhNguoi.cap` cho anh và cho khách; `cho_muon.het_khi`; `cho_phep_toi_het_viec.loai_hanh_dong` (nên hợp đồng chưa chặn được tiền, xoá hẳn); lý do kết thúc của `lan_chay` (nên chưa ép "quá dài thì hong"); `can` của `bac_model`; `goi.hang`.
9. Bảng của M2 nằm ở kho nào (`he_thong.sqlite` hay `so.sqlite`): trang không nói, `KHO` đang trống.
10. Chữ ký còn mở: `chon_nguon` trả "tài khoản" (đang `object`); `tinh_hinh_viec` trả danh sách chưa có tên ô; `bam` trả `ket_qua`; `mo_the(...)`; `chay(ngan, loai_luot, ...)`; `nhan_dien(cua, bang_chung)` mà `bang_chung` ở đây không phải con trỏ `BangChung`.
11. `ranh_gioi` "kèm chữ giải thích": chưa có tên ô, em chưa thêm. `muc_day`, `muc_day_cuoi`: em để số nguyên. Tiền tố mã của từng bảng: chưa nêu, em chỉ ép khuôn "tiền tố, gạch dưới, 26 chữ ULID".

**C. Tên và luật em phải tự đặt vì phiếu đòi mà trang không có, xin duyệt**
- Tên: `PhuongAn(nhan, noi_dung, hau_qua, so_lieu)`, `BanDo(duong_dan, van_tay)`, `PhamViKhuon`, `RanhGioi`, `NganSach`, `ChuaNoi`, `DongQuyetDinh`, `TuThuNgan.ket_qua()` với ba giá trị `dat`, `khong_dat`, `chua_co`, `GiaoDienNgan`, `SoNguoi`, `CuaQuyen`, `TheHoi`, `SoViec`, và các hàm `han_the`, `dat_tinh_trang`, `muc_cua_ung_dung`, `dem_dung_du`, `cua_duoc_vao`, `ngan_chay_duoc`.
- "goi hoặc khoa_api", "viec hoặc mcp", "bo_nao hoặc ca_he_thong": em viết thành hai trường, phải có đúng một.
- Luật suy từ lời tả: `lenh_ro` phải có `tin_goc`; ý định `khuon` phải nêu `khuon`; kết quả `the` phải có `ai_bam`; `doc_ban_do_truoc` phải có `ban_do`; `chi_trong_pham_vi` phải có `pham_vi`; `the.han` bằng `luc_tao` cộng hạn theo `hoi_thoai`; `phai_go_ma` phải có `ma_bam`; ba ô bấm của thẻ đi cùng nhau; `nen_chon` phải là nhãn một phương án và kèm `vi_sao_nen`; `het_han` sau `luc_duyet`; có trần tiền thì phải có cả hai trần và `het_han`; `han_xoa_rieng` bằng `luc_nghi` cộng 90 ngày; `bo_nao_dang_chon` chỉ với `zalo_bot`; `ngan_da_xong` lỗi hay trả thứ không phải đúng thật thì `co_ngan` là sai.
- "Một hàm `kiem(ban_ghi)` mỗi kiểu": em viết một hàm `kiem` chung đọc khuôn từ chính kiểu, cộng hàm `luat()` riêng của từng kiểu.
- Em thêm `kiem_thu\p01\hop_dong\conftest.py` (6 dòng) để bài nhập được tệp dựng mẫu.

## Bước kế tiếp

1. Điều phối sửa mục 7 phiếu 1.3: ghi đủ `loi\hop_dong\m2_quyen.py`, `loi\hop_dong\m3_the.py`, `loi\hop_dong\m4_viec.py`, rồi commit phiếu. Hoặc quyết cho bộ gác hiểu chữ "tới".
2. Điều phối duyệt bảng đổi tên, quyết dòng `-text`, ghi vân tay vào `dung\van_tay_duyet.txt`.
3. Chạy `uv run dung\kiem.py lat 1.3`. Xanh thì ghi: `git add loi kiem_thu/p01/hop_dong dung/doi_ten_cong_cu.json phieu/ban-giao-1-3.md` rồi commit lời `1.3: hợp đồng M1 tới M4, hằng CUA và NGAN, bảng đổi tên công cụ`.
4. Điều phối quyết các điểm A, B, C. Điểm nào đổi hợp đồng thì mở một phiên nối 1.3b trước lát 1.4 và 1.5, vì hai lát đó dựng trên các kiểu này.

## Số lần gọi công cụ và mức đầy lúc dừng

35 lần gọi công cụ, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy; em ước đã quá nửa.
