---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao phiên nối 1.3c: Hợp đồng M1 tới M4 theo bản sửa thiết kế số 4

Bước 13 của phiếu 1.3 **đã xong**. Tầng ghi và `lat 1.3` đều xanh, chạy thật. Một lần ghi git cho code, bài và trang này. Không đụng `m5` tới `m8`, không đụng `goc\`, `bo_bai\`, `dung\`.

## Đã làm, theo từng điểm

- **V1, `YeuCauViec.cac_muc`** (`loi\hop_dong\m4_viec.py`): `YeuCauViec` thêm đúng một trường `cac_muc: ds1[chu]`, nội dung từng mục theo thứ tự; `muc` vẫn là `chon(MUC)` của `viec`. Dòng `viec` không có `cac_muc`. Bỏ lời chú "CHỜ ĐIỀU PHỐI" của phiên 1.3b; lời chú của `tao_viec` ghi tạo mục theo `cac_muc`, không có mục thì `TuChoi`.
- **V7, khuôn có `luc_bo`** (`m2_quyen.py`): `khuon_con_hieu_luc` thấy `luc_bo` là trả sai ngay, đúng một điều thiếu bắt đầu bằng `luc_bo`, không xét hạn, ô trống hay trần tiền nữa. `Khuon` từ chối `luc_bo` nhỏ hơn `luc_duyet`; bằng `luc_duyet` thì nhận (chữ bản gốc: "không trước"). Lời chú của `Khuon` chép câu chặn nhầm: bấm Sai lúc soát mẫu không đặt `luc_bo`.
- **V8, `RaNgoai.tep`** (`m3_the.py`): `cai_gi` là bo_nao mà có `tep` thì từ chối, lời "tep: phải trống khi cai_gi là bo_nao".
- **Hai hàm `doc_the`, `quet_han`** (`m3_the.py`, giao diện `TheHoi`): `doc_the(nguoi: NguCanhNguoi, the: str) -> The`, `quet_han(luc: int) -> tuple[The, ...]`, đúng tên tham số của khối Kiểu. Chỉ khai, không có cách chạy.
- **Lời chú hai luật `ai_bam` và "Ai đọc được một thẻ"**: chép vào lời chú của `TheHoi.bam` và `TheHoi.doc_the` (câu 229, 231), kèm câu "phần phải tra `vai`, `viec`, `hoi_thoai` do bản thật của lát 2.6 kiểm". Đầu tệp `m3_the.py` kê ba chỗ còn mở mà bản gốc giao lát 2.6 đề nghị (hàm ghi thẻ sang da_chay, chua_ro, het_han; hàm tìm thẻ đã bấm chưa chạy; hàm nhắc thẻ).
- **`LOAI_CON_TRO` thêm viec** (`chung.py`): tên thứ mười một, đứng cuối. Con trỏ loại viec phải mang mã `viec_`. Không trường nào của M1 tới M4 nhận: mọi trường có ghi loại đều không kê viec, hai trường để trần (`buoc.vao`, `buoc.ra`) đã có luật theo loại bước.
- **Kiểu đính kèm được rỗng** (`chung.py`): dấu mới `DinhKem0` (tên dấu `dinh_kem0`), là `ds`, bắt buộc và được rỗng, cho `tin.dinh_kem`; `DinhKem` giữ nguyên là `ds1` cho `the.dinh_kem?`. `loi_dinh_kem` và `kiem_dinh_kem` nhận thêm tham số `duoc_rong` (mặc định sai), phần tử của cả hai dấu đi qua cùng một phép kiểm, nhận cả hai dạng. Phiên 1.4b đổi `tin.dinh_kem` sang `chung.DinhKem0`; hàm `ta` ở `mau_hop_dong.py` đã tả dấu này thành `ds[ConTro(tep)]`.
- **Kiểm tiền tố ở `Ai`** (`chung.py`, V5): `Ai` loại chuyen_gia phải mang mã `chuyen_gia_` kèm 26 chữ ULID, kiểm ở chính kiểu `Ai`, nên `viec.nguoi_lam`, `YeuCauViec.nguoi_lam`, `MucQuyTrinh.nguoi_lam` cũng được kiểm. Khuôn câu báo lỗi giữ nguyên: "ma: chuyen_gia phải mang mã chuyen_gia_ và 26 chữ ULID". Phép kiểm lặp `_loi_chuyen_gia` ở `m5_ngu_canh.py` còn nguyên, phiên 1.4b bỏ.
- **Kiểu của `BoNoi`** (`m4_viec.py`, V3): `chay_mot_luot(ngu_canh: "NguCanh", cong_cu, ngan_sach: NganSach, luot: "LuotGoi") -> KetQuaLuot`. Hai tên kiểu viết trong nháy, kèm một khối `if TYPE_CHECKING` nhập `NguCanh` của `m5`, `LuotGoi` của `m6` chỉ cho bộ soát kiểu; lúc chạy `m4` không nhập `m5`, `m6`.
- **Lời chú bốn kho** (`chung.py`, `BanGhi.KHO`): he_thong (`he_thong.sqlite`), bo_nao (`so.sqlite` của bộ não), rieng (`rieng\<nguoi>\so.sqlite`), khoa (`khoa.sqlite`).
- Dòng đầu lời chú của bốn tệp hợp đồng ghi "bản sửa thiết kế số 3 và số 4".

## Bài

Viết bài trước. Lần chạy đầu của tệp bài mới: đỏ ngay lúc nạp (`chung` chưa có `DinhKem0`). Sau khi chỉ thêm dấu `DinhKem0`: **13 đỏ, 3 xanh** (ba bài của dấu đính kèm). Sau khi sửa hết code: 16 xanh.

- **16 bài mới**, tệp mới `kiem_thu\p01\hop_dong\test_hop_dong_sua_4.py`, nhãn `@bai("T1.21", lat="1.3", ma=[], cau=[48], nguyen_ly=["P5"])`; riêng bài `quet_han` mang câu 203. Chia: V1 4, V7 2, V8 1, V5 2, dấu đính kèm 3, con trỏ viec 1, chữ ký `BoNoi` 1, giao diện `TheHoi` 2. Không bài nào mang câu 229, 231, đúng mục 7 của bản sửa chi tiết.
- **Bài cũ đã đổi, vì hợp đồng đổi** (không bài nào bị xoá, bỏ qua hay làm yếu):
  1. `test_hop_dong_truong.py::test_hang_dung_chung_dung_tung_chu`: dòng so `LOAI_CON_TRO` nay đọc cả câu mười tên và câu "Bản sửa 4 thêm vào `LOAI_CON_TRO` một tên", đòi đủ 11 tên đúng thứ tự (trước: 10 tên). Lý do: W7.
  2. `test_hop_dong_truong.py::test_hai_kieu_dau_vao_la_ban_ghi_tru_truong_code_tu_dat`: `YeuCauViec` nay bằng các trường của `viec` trừ trường Sổ việc tự đặt, cộng `cac_muc: ds1[chu]`; thêm dòng đòi `muc` vẫn là mức của việc. Lý do: V1.
  3. `mau_hop_dong.py` (đồ dùng chung, không phải bài): mẫu `YeuCauViec` thêm `cac_muc` hai mục; hàm `ta` biết dấu `dinh_kem0`.
- **Bài của lát 1.4**: không sửa bài nào. `test_m5_m8_luat.py` (T1.22, phép kiểm chữ "chuyen_gia") vẫn xanh sau khi dời phép kiểm về `chung.Ai`.

Kết quả chạy thật, trước lúc ghi git:

- `uv run dung/kiem.py ghi`: `923 passed in 18.20s`, "Tầng ghi: xanh trong 18.9 giây (trần 60)." (907 bài cũ cộng 16 bài mới).
- `uv run dung/kiem.py lat 1.3`: `923 passed in 18.08s`, "Tầng lat: xanh trong 18.8 giây (trần 600).", "Bảng phủ tới lát 1.3: 23 mục đã tới, 1151 mục chưa tới, 0 chỗ đỏ.", "Lát 1.3: xanh (18.9 giây)."

## Tệp bản giả đã đụng, đụng gì

Đúng ba tệp phiếu kê, vừa đủ để tầng ghi xanh; không thêm ca nào cho bản giả.

- `loi\hop_dong\gia\the_gioi.py`: `yeu_cau_viec` thêm `cac_muc=(muc_tieu,)`, một mục có nội dung là mục tiêu như trước, nên mã và vân tay của băng không đổi.
- `loi\hop_dong\gia\m4_viec.py`: `tao_viec` tạo mục theo `cac_muc` đúng thứ tự, `buoc_ke` là mục đầu; `cac_muc` không vào dòng `Viec` (hàm phụ `_truong_viec` đặt ngoài lớp, thân lớp không dài thêm dòng nào).
- `loi\hop_dong\gia\m3_the.py`: thêm `doc_the(nguoi, the)`, chỉ kiểm `nguoi` đúng kiểu rồi đọc theo mã. `quet_han` đã có, không sửa.

## Chờ điều phối

Không có chỗ nào bản gốc vênh tới mức phải dừng. Mấy điều cần biết:

1. **Bản giả `doc_the` chưa xét ai đọc được**: ai có `NguCanhNguoi` hợp lệ cũng đọc được thẻ. Luật là việc của phiên 1.5b (bước 2 của phiên đó). `TheGioi.doc_the(ma)` đọc thẳng kho vẫn còn, 1.5b bỏ.
2. **Bản giả `quet_han` chưa xếp theo `han`**: trả theo thứ tự tạo thẻ; khối Kiểu ghi "xếp theo han". Không sửa vì đó là hành vi của bản giả, thuộc 1.5b (bước 3).
3. **Loại viec ở `Khoi.nguon`**: hợp đồng M5 hiện vẫn từ chối (luật theo nhãn của `m5`), tới khi 1.4b thêm luật khối cuối. Tức là sau phiên này con trỏ loại viec dựng được nhưng chưa trường nào nhận.
4. **Tên em đặt thêm**, không phải trường: `DinhKem0`, tên dấu `dinh_kem0`, tham số `duoc_rong` của `loi_dinh_kem`, `kiem_dinh_kem`. Xin duyệt tên trước khi 1.4b dùng.
5. **Bài đọc lời chú**: bài của `doc_the` đòi lời chú của `TheHoi.doc_the` và `TheHoi.bam` có đủ các chữ khoá của hai luật (`la_chu`, `truc_kenh`, `chinh_ho`, `chinh_khach`, `nguoi_giao`, `khong_du_quyen`...). Em chọn cách này để hai luật không lặng lẽ rơi khỏi hợp đồng; lát 2.6 viết bài thật cho hành vi. Điều phối thấy thừa thì bỏ được mà không đụng code.
6. **Một bài chập chờn, không do phiên này**: `kiem_thu\p01\kho\test_kiem.py::test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay` (T1.18) đỏ một lần khi em chạy thẳng `uv run pytest kiem_thu/p01` lúc máy đang bận (cả lượt mất 44 giây, tiến trình con chưa kịp vào bài trong trần 2,5 giây). Chạy qua `kiem.py ghi` và `kiem.py lat 1.3` thì xanh cả hai lần. Bài không đụng tới hợp đồng.
7. Chưa làm vì không thuộc phiên: bỏ phép kiểm `chuyen_gia_` lặp ở `m5`, đổi kiểu `tin.dinh_kem`, luật khối cuối (1.4b); ba ca còn thiếu của bản giả và các ca của `doc_the`, `quet_han` (1.5b).

## Bước kế tiếp

1. Điều phối ghi `dang-lam.md` sang phiếu 1.4, một lần ghi riêng, rồi mở phiên 1.4b.
2. Không phải khoá lại bản gốc sau phiên này.

## Số lần gọi công cụ

Khoảng 26 lần tính cả lần ghi git và lần chạy lại hai lệnh sau khi ghi, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.
