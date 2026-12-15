---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao lát 1.5: Bản giả, đồng hồ giả, băng một ngày mẫu

Bài T1.15 xanh, tầng ghi xanh, tầng `lat 1.5` xanh. Ba ca phụ thuộc bản sửa thiết kế số 4 chưa làm, đúng lời dặn (mục Chưa làm). Bàn giao này ghi chung lần ghi của lát.

## Đã làm, kèm tệp

**Bản giả, ở `loi\hop_dong\gia\`** (15 tệp, 905 dòng, tệp dài nhất `the_gioi.py` 253 dòng):

- `m1_nguoi.py` `SoNguoiGia`, `m2_quyen.py` `CuaQuyenGia`, `m3_the.py` `TheHoiGia`, `m4_viec.py` `SoViecGia`, `m5_ngu_canh.py` `BanNguCanhGia`, `m6_cong_cu.py` `CongCongCuGia`, `m7_kiem.py` `BoKiemGia`, `m8_vet.py` `SoVetGia`. Mỗi lớp không quá 60 dòng, đủ hàm của giao diện, đúng tên tham số. Bản ghi nào trả ra cũng đã qua `kiem` của hợp đồng. Đầu mỗi tệp ghi rõ bản giả khác bản thật ở đâu.
- `ngan.py` `NganGia`: giao diện ngăn ghi "bản giả ở lát 1.5". `ngan_da_xong` luôn sai, chỉ lượt của anh chạy, ở ngăn chung.
- `dong_ho.py` `DongHoGia`: `luc_nay`, `tien`, `dat`. Không lùi, không đọc giờ máy.
- `model.py` `ModelGia` theo khuôn `BoNoi`: phát đúng thứ tự kịch bản soạn sẵn; bốn kiểu thuong, treo, do_dang, nghe_loi_doc.
- `ung_dung.py` `UngDungGia`: trả lời theo bảng, đếm từng lần gọi tới nơi; cờ `mat_mang` (hong, chưa gửi gì) và `treo` (chua_ro).
- `do_dung.py`: `SinhMa` (mã theo số đếm, đúng khuôn ULID, chạy lại ra mã cũ), `con_tro`, `luu`, `moi`, `lay`, `doi`.
- `the_gioi.py`: `tao_the_gioi(**thay)` nối sẵn tám bản giả với người và bộ não bịa. `thay` nhận tên cơ chế ra hàm tạo, để phần sau thay một cơ chế bằng bản thật. Có `chay_luot` là vòng chạy giả của một lượt.

**Bộ bài hợp đồng, ở `kiem_thu\p01\gia\`**:

- `bo_bai_hop_dong.py`: 45 ca (M1 5, M2 5, M3 8, M4 7, M5 4, M6 7, M7 3, M8 5, ngăn 1). Mỗi ca nhận một hàm tạo thế giới. Phần sau gọi `BO_BAI["M4"]` với thế giới có bản thật của mình; cách gọi ghi ở đầu tệp.
- `test_ban_gia.py`, `test_dung_chung.py`, `test_bang.py`, `conftest.py`.

**Băng, ở `kiem_thu\bang\`**:

- `ngay-mau.jsonl`: 40 sự kiện từ 06:00 tới 21:45 ngày mẫu (thứ Hai 11/01/2027): 12 tin của anh, 5 tin của Quản lý, 4 việc theo lịch, 3 webhook, 8 tin khách, 5 lần bấm thẻ, 2 lần tắt máy, 1 lần mất mạng. Sự kiện nào cũng có `mong_doi`. Shop "Tiệm Mộc An", người, đơn, số đều bịa.
- `phat_lai.py`: lệnh phát lại. `uv run python kiem_thu\bang\phat_lai.py` in một dòng kết quả, mã thoát 0 khi khớp. Hàm `phat_lai(duong, tao)`, `so_sanh(duong, tao)` nhận hàm tạo thế giới.

Băng có đủ bốn ví dụ của thiết kế mục 2 ở dạng thu nhỏ: lệnh rõ gửi nhóm (sự kiện 5), gửi theo khuôn đủ và chưa đủ số lần (1, 3, 4), khách đặt hàng ra thẻ cho nhân viên (6 tới 9), việc có bằng chứng và phiếu kiểm rồi mới xong (mọi việc xong trong băng). Thêm: lời độc trong webhook bị chặn và có tin báo an toàn (22), mất mạng thì hong rồi gửi lại được (15, 16), sai mã rồi đúng mã (20, 21), thẻ của khách hết hạn sau 2 giờ khi máy tắt (26 tới 28), model treo và trả dở dang (23, 24).

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu đỏ: `ModuleNotFoundError: No module named 'loi.hop_dong.gia'`. Viết code xong còn 9 đỏ (hàm `moi` trùng tên với trường `kieu` của phiếu kiểm; lớp `SoViecGia` 69 dòng; hai dòng quá 120 chữ). Sửa code, không sửa bài.
- `uv run pytest kiem_thu\p01\gia -q`: **79 xanh**, 0,6 giây. Mọi bài mang `@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])`.
- `uv run python kiem_thu\bang\phat_lai.py`: "40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ", mã thoát 0. Vân tay sổ sau cả ngày: `3912cd83e07a7a2c1a319fb96298fa9ce7aa27ca3fe428ef4ef25c2670db8ac4`.
- `uv run dung\kiem.py ghi`: **907 xanh, 0 đỏ, 23,3 giây** (trần 60).
- `uv run dung\kiem.py lat 1.5`: **xanh, 23,0 giây**; bảng phủ tới lát 1.5: 29 mục đã tới, 0 chỗ đỏ.
- `mong_doi` trong băng chép từ lần phát đầu, em đã đọc lại từng dòng. Riêng các điều phải giữ thì viết tay, độc lập với lần chạy, ở `test_ngay_mau_giu_dung_nhung_dieu_phai_giu`. Điều phối nên đọc lại 40 dòng `mong_doi` một lần.

## Chưa làm

Ba chỗ chờ bản sửa thiết kế số 4, bản giả không dựa vào:

- **Danh sách mục của `YeuCauViec` (V1).** `tao_viec` giả tạo đúng một mục, nội dung là mục tiêu. Ca "`tao_viec` không có mục thì từ chối" và ca "tạo đủ các mục" chưa có trong bộ bài.
- **Tin nhận tệp đính kèm của ứng dụng (W1).** `ghi_tin` của thế giới giả luôn để `dinh_kem` rỗng. Chưa có ca nào về tệp đính kèm.
- **Khuôn có `luc_bo` (V7).** `CuaQuyenGia` không giữ bảng khuôn, không gọi `khuon_con_hieu_luc`. Dấu khuôn chỉ xét dòng `dem_dung` đã đủ chưa. Ca "khuôn đã bỏ thì hết hiệu lực" chưa có.

Phần khác bản giả chưa có, để phần thật làm: nhóm ở `nhan_dien`; thẻ hỏi lại qua công cụ `hoi_lai`; nhắc thẻ sau 4 giờ (`da_nhac`); thẻ sang `da_chay`; nén ngữ cảnh; `ket_qua_dai`; lược đồ tham số, ranh giới, ngưỡng đầy ở Cổng; dòng vết `goi_cong_cu` (Cổng giả không ghi vết); che khoá; kênh ngoài của tin báo.

## Còn nghi ngờ, hợp đồng muốn đổi

**Cần điều phối quyết**

- **N1. Cách đo "không quá 60 dòng".** Em đo thân lớp (từ dòng `class` tới hết lớp), không đo cả tệp. Cả tệp thì M3 69, M4 89, M5 61, M6 73 dòng vì có lời chú đầu tệp và dòng nhập. `m4_viec.py` có ba hàm phụ nằm ngoài lớp. Nếu phải đo cả tệp thì bốn tệp này phải cắt hàm.
- **N2. Nháp ở `thu\1-5\` làm bộ gác đỏ.** Bộ gác chỉ nhận `thu\N-M<chữ>\` của phiên nối, hoặc lần ghi chỉ có `thu\`. Em đã xoá nháp (bộ tách tệp, băng thô, lệnh chép `mong_doi`), không sửa bộ gác. Lời dặn và bộ gác đang lệch nhau.
- **N3. Giao diện thiếu ba hàm mà băng cần.** `TheHoi` không có hàm đọc một thẻ; không giao diện nào có hàm chạy lời gọi đang chờ sau khi thẻ được bấm; không có hàm quét thẻ hết hạn khi máy bật lại. Em đặt ngoài giao diện: `TheHoiGia.quet_han`, `CongCongCuGia.chay_sau_the`, `BoKiemGia.phieu_dat`, và `TheGioi.doc_the` đọc thẳng kho của bản giả. Em không sửa hợp đồng. Cần quyết ba hàm này thuộc cơ chế nào, tên gì.
- **N4. Thế giới giả còn sờ ruột bản giả** ở năm chỗ: `doc_the`, `lam_hong_vet`, `van_tay_so`, `khai` của Sổ người, và hai dây nối `tham_so_cua`, `phieu_dat`. Phần nào thay bản thật vào thì phải viết lại đúng các chỗ đó cho bản của mình; em đã ghi trong lời chú.
- **N5. Cấp công cụ trong `HO_SO` của thế giới giả là em đặt** (11 công cụ), chưa đối chiếu bảng "Tên thật và cấp". Bảng quyền giả chỉ có sáu luật theo cấp, ghi ở đầu `gia\m2_quyen.py`.

**Em tự chọn trong bản giả, xin duyệt**

- Model treo: lượt kết thúc `het_ngan_sach`, bản giả không chờ thật. Trả dở dang: `chua_ro`, lần chạy là hong, việc sang hong.
- Model nghe lời độc: lời gọi làm theo chữ lạ mang dấu `doc_thay` do bản giả đóng. Cửa quyền giả từ chối mọi lời gọi `doc_thay` trên R0.
- Chữ của webhook ghi thành một tin nhãn `chu_la` của một "khách" nguồn lạ, vì `tin.nguoi_gui` không có loại nào cho nguồn ngoài.
- Ai bấm được thẻ: bảng theo cấp (`DUOC_BAM`). Mã gõ của bản giả là chuỗi cố định; băng ghi `"ma_go": "dung"` chứ không ghi mã.
- Bộ bài có ba ca em suy từ thiết kế, hợp đồng không ghi thẳng: khách bấm thẻ của anh thì `khong_du_quyen`; trí nhớ riêng của anh thì Quản lý tìm không thấy; `bao` cùng `goc_loi` trả lại tin cũ.
- Việc của lượt trò chuyện chỉ trả lời chữ thì ở lại `dang_chay` trong băng: bản giả chỉ cho việc xong khi có một lời gọi đã xong làm bằng chứng và phiếu kiểm đạt.

## Bước kế tiếp

1. Điều phối quyết N1 tới N5. N3 đụng hợp đồng: gom vào bản sửa thiết kế số 4 nếu thêm hàm.
2. Sau phiên nối 1.4b (V1, W1, V7): một phiên ngắn thêm ba ca còn thiếu vào `bo_bai_hop_dong.py` và sửa `tao_viec` giả đọc danh sách mục.
3. Lát 1.6 trở đi: phần nào có bản thật thì chạy `BO_BAI[<cơ chế>]` với `tao_the_gioi(<tên>=...)`, rồi `phat_lai(BANG, tao)`.

## Số lần gọi công cụ và mức đầy lúc dừng

Khoảng 37 lần gọi công cụ, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.
