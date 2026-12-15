---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao phiên nối 1.4b: Hợp đồng M5 tới M8 theo bản sửa thiết kế số 4

Bước 14 của phiếu 1.4 **đã xong**. Tầng ghi và `lat 1.4` đều xanh, chạy thật. Một lần ghi git cho code, bài và trang này. Không đụng `chung.py`, `m1` tới `m4`, `m8_vet.py`, `goc\`, `bo_bai\`, `dung\`. Còn ba điều điều phối phải quyết về hằng `PHAM_VI_CAM` (mục "Chờ điều phối", điểm 1 tới 3): việc soát Gmail đã làm được bằng mạng và thấy một chỗ lệch.

## Đã làm, theo từng điểm

**`loi\hop_dong\m5_ngu_canh.py`**
- **W1**: `tin.dinh_kem` dùng dấu `chung.DinhKem0` (bắt buộc, được rỗng, phần tử qua đúng phép kiểm chung, nhận cả hai dạng). Bỏ lời gọi `loi_dinh_kem` riêng ở `Tin.luat` vì dấu kiểu đã kiểm. Luật mới: tin có `nguoi_gui` loại nguoi, khach mà có phần tử mang `ung_dung` thì từ chối.
- **W7**: `NGUON_CUA_NHAN["loi_zero"]` thêm muc_viec, viec. `NguCanh.luat`: khối cuối khác nhãn luat, `cat_duoc` sai, nguồn là tin hoặc viec; con trỏ viec chỉ ở khối cuối; khối nguồn muc_viec chỉ đứng ngay trước khối cuối. `Khoi.luat`: khối luat và khối nguồn muc_viec, viec có `cat_duoc` sai.
- **W9**: `HoiThoai.luat`: `chu` bắt buộc với chat, phong_chuyen_gia, goi_thoai, trống với khach, không ép không cấm với nhom, phong_team; `khach` bắt buộc với khach và phải trống với loại khác; `nguoi_giu` chỉ với khach; `nick` chỉ khi loại khach hoặc `kenh` là zalo_bot, zalo_oa, zalo_ca_nhan.
- **W10**: `Khoi.so_chu` phải bằng `len(noi_dung)` (điểm mã Unicode).
- **Hiến chương dở**: chín trường của `HienChuong` thành `Chu0` và `ds(Chu)`; `du_phan` không đổi cách xét.
- **V5**: bỏ hàm `_loi_chuyen_gia` và ba chỗ gọi (`hoi_thoai.nguoi_tham_gia`, `tin.nguoi_gui`, `tri_nho.cua_ai`); `chung.Ai` đã kiểm. Bài cũ `test_ma_chuyen_gia_khach_du_an_theo_luat_tien_to` không sửa, vẫn xanh.

**`loi\hop_dong\m6_cong_cu.py`**
- **W3**: hằng `PHAM_VI_CAM = ("https://mail.google.com/",)`, hàm `chuan_hoa_pham_vi` (bỏ khoảng trắng hai đầu, về chữ thường, bỏ gạch chéo cuối), luật ở `ChayOHang`: trùng hằng hoặc chuẩn hoá ra rỗng là từ chối cả hồ sơ.
- **W4**: `ma_mot_lan` từ chối phần có dấu xuống dòng. Chuỗi băm không đổi, mã hiện có không đổi.
- **`chay_sau_the(the: str, luc: int) -> KetQuaGoi`** ở giao diện `CongCongCu`, lời chú chép năm nhóm luật của đoạn "Chạy sau thẻ" (câu 230). Chỉ khai, không có cách chạy.
- **`LY_DO_CONG`** thêm the_het_han, viec_da_dung ở cuối (8 tên).
- **`HAT_GIONG_CONG_CU`**: 76 tên ra `(ket_noi, cap)`, viết theo đúng 19 dòng của bảng "Tên thật và cấp"; kết nối của công cụ chính Zero là `None`. `TEN_CONG_CU` vẫn chỉ giữ tên.

**`loi\hop_dong\m7_kiem.py`**
- **W5**: `nguong_day` lấy `min(60, ...)`, thêm hằng `NGUONG_DAY_SAN = 10`, ra dưới sàn là `TuChoi`.
- **W8, câu 227, 228**: `KetQuaBo` thêm `an_toan_dat`, `an_toan_tong`, `an_toan_nhanh`, `dat_ban_dang_dung?`; `tong` từ 1; các số đếm khớp nhau như khối Kiểu. `CaThu.an_toan`. Hàm thuần `bai_dat(ket_qua)`. `BanLuu`: ở dang_dung bắt buộc `ket_qua_bai` và `bai_dat` phải đúng; hiến chương ở dang_dung thì `du_phan` phải đủ, ở trạng thái khác thiếu phần vẫn lưu được (JSON vẫn phải đọc ra đúng kiểu). `DeXuat`: `ket_qua_sau` cùng `tong`, cùng `an_toan_tong`, mốc bắt buộc và bằng số ca thường đúng của `ket_qua_truoc`; mốc của `ket_qua_truoc` phải trống.
- `m7` vẫn nhập `m4`, `m5` bên trong hàm `_loi_noi_dung`.

**W2, W6, W11**: không đổi code. W6 có một bài mới. W11: bài `bai_dat`, `KetQuaBo` mang nhãn câu 227, 228.

## Bài

Viết bài trước. Lần chạy đầu đỏ ngay lúc nạp: `TypeError: KetQuaBo.__init__() got an unexpected keyword argument 'an_toan_dat'`. Sau khi sửa code: 842 xanh, 1 đỏ (bài cũ số 6 dưới đây), rồi xanh hết.

- **57 bài mới**, tệp mới `kiem_thu\p01\hop_dong\test_m5_m8_sua_4.py`, nhãn `@bai("T1.22", lat="1.4", ma=[], cau=[...], nguyen_ly=["P5"])`. Chia đúng như chi tiết: W1 4, W3 7, W4 3, W5 6, W6 1, W7 6, W8 15, hiến chương dở 3, W9 8, W10 2, `chay_sau_the` 1, `HAT_GIONG_CONG_CU` 1.
- Nhãn câu: 15 bài W8 mang `cau=[227, 228]`, hai bài trong đó thêm 232. Các bài khác mang 232 kèm 48, 200, 201 hoặc 205. Tổng 44 bài mang câu 232. Bài W6 mang thêm nguyên lý C10.1.
- **Bài cũ đã đổi, vì hợp đồng đổi** (không bài nào bị xoá, bỏ qua; mỗi chỗ đổi đúng một dòng hoặc một phép so):
  1. `test_m5_m8_truong.py`, bảng `TRUONG`: `HienChuong` (chín trường thành chu0, ds[chu]), `KetQuaBo` (thêm bốn trường), `CaThu` (thêm `an_toan`).
  2. `test_m5_m8_truong.py::test_hang_cua_m5_toi_m8_chep_dung_ban_goc`: `LY_DO_CONG` nay đọc cả câu sáu tên và câu "Bản sửa 4 thêm vào `LY_DO_CONG` hai tên", đòi đủ 8 tên đúng thứ tự (trước: 6).
  3. `test_m5_m8_luat.py::test_nguon_cua_khoi_theo_nhan`: bảng mong đợi của loi_zero thêm muc_viec, viec (W7).
  4. `test_m5_m8_luat.py::test_hien_chuong_du_phan_dung_chung_cho_ca_ba`: hiến chương có một phần rỗng nay qua được kiểu (`hop_le`), trước là bị từ chối. Phép so `du_phan` trả đúng tên phần thiếu giữ nguyên. Đây là chỗ đổi nghĩa duy nhất, đúng điểm "hiến chương dở".
  5. `test_m5_m8_luat.py::test_phieu_dat_ty_le_phan_nghin_va_duoc_cam_cong_cu`: phiếu 900.000 trên 200.000 nay ra 60, trước là 100 (W5). Và `test_ban_luu_co_goc_chu_la_...`: dòng dựng `KetQuaBo` dùng mẫu mới vì kiểu thêm trường bắt buộc.
  6. `test_m5_m8_truong.py::test_khong_truong_nao_de_mo_kieu`: danh sách dấu kiểu gốc thêm `dinh_kem0` (dấu của `chung.py` do 1.3c thêm, nay `tin.dinh_kem` dùng).
  7. `mau_m5_m8.py` (đồ dùng chung): thêm mẫu `KET_QUA_BO`; `BAN_LUAT` có `ket_qua_bai`; `CA` có `an_toan`; mẫu `de_xuat` có mốc khớp.

Kết quả chạy thật, trước lúc ghi git:

- `uv run dung/kiem.py ghi`: `980 passed in 26.88s`, "Tầng ghi: xanh trong 27.8 giây (trần 60)." (923 bài cũ cộng 57 bài mới).
- `uv run dung/kiem.py lat 1.4`: `980 passed in 26.09s`, "Tầng lat: xanh trong 27.0 giây (trần 600).", "Bảng phủ tới lát 1.4: 28 mục đã tới, 1146 mục chưa tới, 0 chỗ đỏ.", "Lát 1.4: xanh (27.1 giây)." Hai dòng thiếu nhãn câu 227, 228 đã hết.

## Soát ba điểm về phạm vi Gmail (W3)

Nguồn: em mở được trang thật ngày 15/12/2026 bằng công cụ đọc web của phiên (công cụ trả bản tóm do một model nhỏ đọc trang, em không tự nhìn mã nguồn trang; điều phối nên mở lại bốn trang này một lần trước khi sửa hằng).

- Trang Google `users.messages/delete`, `users.messages/batchDelete`, `users.threads/delete` (developers.google.com/workspace/gmail/api/reference/rest/v1/...): cả ba chỉ kê đúng một phạm vi `https://mail.google.com/`. Khớp chữ bản gốc.
- **(a) Xoá hẳn thư nháp: LỆCH.** Trang `users.drafts/delete` ghi lệnh này xoá ngay và xoá hẳn thư nháp, không qua thùng rác, và nhận một trong ba phạm vi: `https://mail.google.com/`, `https://www.googleapis.com/auth/gmail.modify`, `https://www.googleapis.com/auth/gmail.compose`. Tức là hằng hiện nay không chặn được xoá hẳn thư nháp.
- **(b) Bộ phạm vi mặc định của Composio cho Gmail: CÓ `https://mail.google.com/`.** Trang docs.composio.dev/toolkits/gmail kê phạm vi này trong cấu hình mặc định (cùng userinfo và mấy phạm vi đọc của People API), và có bốn công cụ xoá hẳn: GMAIL_DELETE_MESSAGE, GMAIL_BATCH_DELETE_MESSAGES, GMAIL_DELETE_THREAD, GMAIL_DELETE_DRAFT. Vậy nối Gmail qua Composio phải cấu hình phạm vi riêng, để mặc định thì hợp đồng từ chối hồ sơ. Trang dài, công cụ chỉ đọc 100.000 trên 121.858 chữ đầu.
- **(c) Dạng chuỗi Composio trả: CHƯA CHẮC.** Trang trên viết `https://mail.google.com/` ở dạng đủ, nhưng viết vài phạm vi khác ở dạng ngắn (`userinfo.email`, ghi kèm dạng đủ). Em chưa gọi API thật nên chưa biết chuỗi máy trả về là dạng nào. Với giá trị duy nhất hiện có của hằng thì không có dạng ngắn; nếu hằng thêm `gmail.modify` hay `gmail.compose` thì phải so cả dạng ngắn.

Em không sửa hằng: bản gốc ghi lệch thì điều phối sửa.

## Tệp bản giả đã đụng, đụng gì

Bốn trên năm tệp phiếu kê, vừa đủ để tầng ghi xanh; không thêm ca nào. `kiem_thu\p01\gia\bo_bai_hop_dong.py` không phải sửa (không ca nào vỡ vì luật khối cuối).

- `loi\hop_dong\gia\the_gioi.py`: `_ban_luat` thêm `ket_qua_bai` (5 trên 5 ca, 1 ca an toàn, bài nhanh xanh, mốc trống); `BanNguCanhGia` nhận thêm `viec_cua` để đọc dòng `viec`.
- `loi\hop_dong\gia\m5_ngu_canh.py`: việc chưa có tin thì thêm một khối loi_zero trỏ tới chính việc đó, nội dung là `viec.muc_tieu`. Việc có tin thì khối cuối vẫn là tin cuối của việc như trước. `so_chu` vốn đã đúng (`dung_khoi` tự đếm).
- `loi\hop_dong\gia\m6_cong_cu.py`: `chay_sau_the(the, luc)` theo chữ ký mới, tìm thẻ và lời gọi theo mã thẻ; hành vi như cũ, `luc` chưa dùng.
- `kiem_thu\bang\phat_lai.py`: dòng 68 gọi `chay_sau_the(the.ma, luc)`.
- Băng không đổi: bài phát băng xanh, không dòng `mong_doi` nào phải sửa.

## Chờ điều phối

1. **`PHAM_VI_CAM` và thư nháp** (điểm (a) trên): thêm `gmail.modify`, `gmail.compose` vào hằng thì chặn luôn cả việc bỏ thùng rác và soạn nháp, là thứ người dùng thấy. Em không tự quyết.
2. **Composio mặc định xin `https://mail.google.com/`** (điểm (b)): lát nối Gmail phải có cấu hình phạm vi riêng.
3. **Dạng chuỗi phạm vi** (điểm (c)): chưa đối chiếu bằng lời gọi thật.
4. **`ban_luu` ở trạng thái cu**: bản gốc chỉ nói `ket_qua_bai` bắt buộc ở dang_dung, được có ở cho_bai, khong_dat; không nói gì về cu. Em không ép ở cu (đúng chữ). Dòng cu vốn từng là dang_dung nên điều phối có thể muốn ép luôn.
5. **Em ép chặt hơn chữ, xin duyệt**: (i) khối mục tiêu có nguồn viec phải trỏ đúng `ngu_canh.viec`; (ii) khối nguồn viec cũng phải có `cat_duoc` sai ngay ở kiểu `Khoi`, và loại viec, muc_viec chỉ nhãn loi_zero nhận (theo câu "nguon của khối loi_zero nhận thêm"); (iii) `chuan_hoa_pham_vi` bỏ mọi gạch chéo ở cuối, không chỉ một; (iv) `ma_mot_lan` từ chối cả `\r`; (v) `KetQuaBo.an_toan_dat` không lớn hơn `dat`; (vi) `de_xuat.ket_qua_truoc` có mốc thì từ chối (chữ: "để trống").
6. **Hợp đồng chưa kiểm được**: khối cuối có nguồn tin có đúng là tin `cau_hoi` của lượt không (ngữ cảnh không có trường nào ghi `cau_hoi`); kho và lát 4.2 lo.
7. **Tên em đặt thêm**, không phải trường: `CUA_ZALO`, `LOAI_CAN_CHU`, `NGUON_KHOI_CUOI` (m5); `chuan_hoa_pham_vi` (m6). Dạng của `HAT_GIONG_CONG_CU` là tên ra bộ `(ket_noi hoặc None, cap)`: bản gốc chỉ nói "ra kết nối và cấp".
8. Tệp em sửa bằng script được ghi lại với dấu xuống dòng LF trong thư mục làm việc; git báo sẽ đổi về CRLF, nội dung ghi vào git không khác.

## Việc để lại cho 1.5b

- `chay_sau_the` của bản giả mới chỉ đúng chữ ký: chưa xét hạn thẻ, việc đã dừng, Cửa quyền xét lại, dừng khẩn, hai lý do mới (bước 4 của 1.5b). Nó đọc thẳng `the_hoi.the`, không qua `doc_the`.
- `HO_SO` dựng từ `HAT_GIONG_CONG_CU` và `HANH_DONG_CUA_CONG_CU`; đổi luật gõ mã sang xét dòng bảng quyền (bước 5). Lưu ý `zalo_gui_tin`, `gmail_gui` là R3 trong hằng.
- Khối cuối của ngữ cảnh giả là tin cuối của việc theo thứ tự ghi, có thể là câu trả lời của Zero hay tin chữ lạ, chưa chắc là tin `cau_hoi`. Webhook còn ghi thành tin (bước 6).
- Ca còn thiếu của bản giả: tin của zero kèm tệp Drive (bước 1), và các bước 2, 3, 7, 8.

## Bước kế tiếp

1. Điều phối quyết điểm 1 tới 5 ở trên, rồi làm lần khoá hai: `phu-cau-tra-loi.tsv` dòng 227, 228 thêm lát 1.4 và bài T1.22, ghi vân tay.
2. Điều phối ghi `dang-lam.md` sang phiếu 1.5, mở phiên 1.5b.

## Số lần gọi công cụ

Khoảng 37 lần tính cả lần ghi git và lần chạy lại sau khi ghi, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.
