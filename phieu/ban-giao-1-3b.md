---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao phiên nối 1.3b: Hợp đồng M1 tới M4 theo bản sửa thiết kế số 3

Lát 1.3 **chưa trọn**. Code và bài đã viết lại theo mục 6.0 và khối Kiểu của M1 tới M4, tầng ghi xanh, đã ghi vào git. Còn thiếu đúng một ca của bài T1.21 ("`tao_viec` thiếu danh sách mục bị từ chối"), vì bản gốc tự vênh ở chỗ đó (điểm V1 dưới đây). Tầng `lat 1.3` đỏ đúng một chỗ đã báo trước: vân tay bảng đổi tên chưa được điều phối duyệt.

## Đã làm, kèm tệp

Viết lại trọn bảy tệp hợp đồng và bộ bài. Bản của lát 1.3 không còn dấu `ChuaKhoa` nào.

- `loi\hop_dong\chung.py`: kiểu gốc có kiểm (`chu`, `chu0`, `so`, `so_dau`, `dung_sai`, `gio`, `khoang`, `van_tay`, `ten`, `ma[x]`, `chon`, `ds`, `ds1`, `ThamSo`); mã của bản ghi và mọi trường `ma[x]` phải mang tiền tố là tên bảng; `Tien(so, loai_tien)`; `ConTro` 10 loại có `ung_dung?`; `BangChung` 5 loại; `Ai`; `Lich` kèm bảng bắt buộc và phải trống theo `kieu`; `Model`; giao diện `DongHo`; `van_tay_cua`; hàm kiểm trường đính kèm `loi_dinh_kem`, `kiem_dinh_kem`; hằng `MUC`, `CAP`, `CAP_NGU_CANH`, `Y_DINH`, `AI_BAM`, `HANG`, `LOAI_MODEL`, `LOAI_VIEC`, `MUC_NGHI`, `LOAI_CON_TRO`, `HANH_DONG` (88 tên), `HANH_DONG_MAN_HINH` (19 tên). Hàm `kiem`, `gui`, `nhan` giữ như lát 1.3.
- `loi\hop_dong\cua.py`: `CUA` 13 tên, có `threads`.
- `loi\hop_dong\ngan.py`: `NGAN`, `MAU_NGAN`, `ngan_cua`, `ngan_hop_le`, `ngan_chay_duoc`, `LOAI_LUOT` 13 loại, `NGAN_CHO` đủ 13 dòng, `kiem_ngan`, `KetQuaBai`, `LenhMay`, `LuotCoDinh`, `KetQuaChay`, giao diện `TuThuNgan`, `GiaoDienNgan` với `chay(ngan, loai_luot, cho_ai, lenh)`.
- `loi\hop_dong\m1_nguoi.py`: 12 bảng, `BatTat`, `Nhom`, `NguCanhNguoi`, `DauHieu`, `ChuaMo`, `CanChonBoNao`, `KhongCoNguon`, `TaiKhoan`, `ModelDaChon`, giao diện `SoNguoi` ba hàm.
- `loi\hop_dong\m2_quyen.py`: `DONG_BANG` 44, `LY_DO_QUYEN` 11, `KHONG_BAT_DUOC` 20, `CAN`; 10 bảng với kho theo điểm B9; `YDinh`, `TinhTrang` có `luc`, `co_tien`; `QuyetDinh`; `dat_tinh_trang` nhận đồng hồ, không nhận `luc` hay `co_ngan`; `ten_sach`; `khuon_con_hieu_luc` theo `tinh_trang.luc`; `dem_dung_du`; `muc_cua_ung_dung`; giao diện `CuaQuyen`.
- `loi\hop_dong\m3_the.py`: `the` đủ trường mới (`viec?`, `lan_goi?`, `so_tien?`, `dinh_kem?`, `bang_chung?`, `da_chon?`, `yeu_cau?`), `YeuCauManHinh`, `RaNgoai`, `PhuongAn`, `SoLieu`, `KhacThuong`, `BanGiao`, `LoiKem`, `YeuCauThe`, `KetQuaBam`, `LY_DO_GOI_NGUOI`, `han_the`, `van_tay_the`, giao diện `TheHoi`. Luật bảng "Bằng chứng của thẻ" phần thấy ngay trên thẻ; phần phải tra `viec`, `khuon` chép thành lời chú đầu tệp cho lát 2.6.
- `loi\hop_dong\m4_viec.py`: 8 bảng của bộ não, 4 bảng ngăn riêng, `TieuChi`, `RanhGioi` có `giai_thich`, `NganSach`, `MucQuyTrinh`, `QuyTrinh`, `NhoBac`, `DongTinhHinh`, `YeuCauViec`, `KetQuaLuot`, `LY_DO_KET_THUC` kèm luật chín lý do, `HUY_HIEU`, giao diện `SoViec` chín hàm và `BoNoi.chay_mot_luot`. Luật "Việc của lượt trò chuyện": ép `hoi_thoai` và `khoi_dong`, phần còn lại là lời chú.
- `kiem_thu\p01\hop_dong\`: `mau_hop_dong.py` (mẫu hợp lệ của 83 kiểu), `test_hop_dong_truong.py` (bảng `TRUONG` chép theo khối Kiểu, không còn dấu `~`), `test_hop_dong_luat.py`, `test_hop_dong_the.py` (mới), `conftest.py`.
- `dung\doi_ten_cong_cu.json`: **không sửa**. Bài mới so thẳng với bảng "Tên thật và cấp" của bản gốc: đủ 76 tên, một đổi một, 11 tên bỏ `zero_`, 65 tên giữ nguyên.

Tệp nào cũng dưới 600 dòng (dài nhất `chung.py`, 551).

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu đỏ: `ImportError: cannot import name 'chung'` (ba tệp bài không nạp được). Sau khi viết code: xanh.
- `uv run pytest kiem_thu\p01\hop_dong -q`: **521 xanh**, 0,9 giây. Mọi bài mang nhãn `@bai("T1.21", lat="1.3", ma=[], cau=[...], nguyen_ly=["P5"])`; hai bài thêm `P9`.
- `uv run dung\kiem.py ghi`: **579 xanh, 0 đỏ, 20,4 giây** (trần 60).
- `uv run dung\kiem.py lat 1.3`: 579 xanh, 19,8 giây; bảng phủ tới lát 1.3: 23 mục đã tới, 0 chỗ đỏ. **Đỏ đúng một chỗ**: `vân tay: dung/doi_ten_cong_cu.json: chưa được điều phối duyệt`.
- Vân tay bảng đổi tên (sha256, không đổi so với lát 1.3): `4b08eb26342c9f0a9f7bb4e161e156aae6b21040cfd4f9dccfc1843b6a3f3a7e`. Soát bằng `uv run dung\kiem.py van-tay`.
- Danh sách đóng dài (`HANH_DONG`, `HANH_DONG_MAN_HINH`, `DONG_BANG`, `KHONG_BAT_DUOC`, `LY_DO_QUYEN`, `LOAI_CON_TRO`, 76 tên công cụ thật) bài đọc thẳng từ `goc\goc-ky-thuat.md` rồi so từng chữ, không chép tay lần hai.

## Chưa làm

- Ca "`tao_viec` thiếu danh sách mục bị từ chối" của T1.21, và trường danh sách mục trong `YeuCauViec`: chờ điểm V1.
- Bản giả, bản thật: không thuộc lát này.

## Còn nghi ngờ, hợp đồng muốn đổi

**Bản gốc vênh, em không tự chọn**

- **V1 (chặn một ca).** Khối Kiểu của M4 ghi `YeuCauViec` là "mọi trường của viec" cộng thêm `muc: ds1[chu]`. Nhưng `viec` đã có `muc: chon(MUC)` là mức của việc. Hai trường cùng tên `muc` không khai được. Em để `YeuCauViec` đúng "mọi trường của viec trừ sáu trường Sổ việc tự đặt", chưa thêm danh sách mục. Đề nghị: đổi tên trường danh sách thành `cac_muc`. Quyết xong thì thêm một trường, một ca bài, khoảng mười dòng.
- **V2.** Vân tay thẻ có `lan_goi` "gồm `van_tay_cua(tham_so)` của lời gọi đang chờ", bản gốc không nói ghép thế nào. Em ghép vào cùng đối tượng dưới khoá `van_tay_tham_so` (`m3_the.van_tay_the`). Xin duyệt tên khoá, vì đổi là mọi vân tay thẻ đổi.
- **V3.** `chay_mot_luot` nằm dưới dòng "giao diện `SoViec`, `DongHo`" nhưng là khuôn của bộ nối. Em đặt giao diện riêng tên `BoNoi`. Hai tham số `ngu_canh`, `luot: LuotGoi` là kiểu của lát 1.4, hiện khai là `object`.
- **V4.** Phiếu bước 2 ghi "`tinh_hinh_viec` là hàm đọc duy nhất", khối Kiểu của M4 có thêm `doc_viec`. Em theo khối Kiểu.
- **V5.** `Ai.ma` của loại chuyen_gia: tiền tố là loại của `ban_luu` (M7), em chưa kiểm. Bốn loại nguoi, khach, team, du_an đã kiểm tiền tố.
- **V6.** "Sâu nhiều nhất 6 tầng" của `ThamSo`: em đếm số lớp đối tượng hay danh sách lồng nhau, giá trị trần không tính.
- **V7.** `khuon_con_hieu_luc` theo lời chú chỉ xét hạn, ô chu_tu_do, trần tiền. Khuôn đã có `luc_bo` vẫn trả đúng. Đề nghị: có `luc_bo` là hết hiệu lực.
- **V8.** `RaNgoai.tep` khi `cai_gi` là bo_nao: bản gốc không nói phải trống, em không cấm. Đề nghị cấm.
- **V9.** `Lich.mui_gio` chỉ kiểm là chữ; kiểm tên IANA trên Windows cần thêm thư viện.
- **V10.** USD "luôn làm tròn lên": hợp đồng chưa có hàm đổi giá của hãng ra `Tien`. Đề nghị một hàm ở `chung.py` khi lát bộ nối cần.
- **V11.** `LuotCoDinh.ma_luot` đổi tiền tố theo loại lượt, mà kiểu không mang loại lượt, nên hợp đồng chỉ kiểm là chữ.

**Em ép chặt hơn chữ, xin duyệt**

- `NguCanhNguoi`: cửa khách thì cấp là khach, cửa của người thì không; `nguoi` mang mã khach hay nguoi theo cấp; `phien` mang mã phien, cua_vao, hoi_thoai theo cửa.
- `ConTro` trỏ tới bản ghi phải mang mã của đúng bảng đó. `van_tay` của `khuon`, `goi_y`, và thẻ không có `lan_goi` phải khớp vân tay tính trên các trường nội dung.
- `viec.buoc_ke` phải trống khi việc đã xong, hỏng, đã dừng (theo lời tả). `the.da_chon` có thì phải là nhãn trên thẻ. Thẻ loại khác duyet thì `lam_gi` bằng tên loại. Bước cong_cu thì `ra` có chính `lan_goi` ở `vao`.
- `ten_sach`: chỉ dấu cách là khoảng trắng; xuống dòng, tab trả trống. `duong_ra_mang.ten_mien` chặn địa chỉ số cả hai dạng. `CanChonBoNao.bo_nao` phải là hai bộ não khác nhau. `RaNgoai.tep` phải là đường dẫn tương đối như tệp đính kèm.
- `dem_dung.can` của khuon nhận một trong ba số 5, 3, 0; đúng số nào thì kho kiểm với dòng `khuon`, `viec`.

**Tên em đặt thêm** (không phải trường): `dau_cua`, `ma_dung`, `kieu_con_tro`, `kieu_bang_chung`, `kieu_ai`, `DinhKem`, `loi_dinh_kem`, `loi_duong_dan_trong`, `loi_tham_so`, `LOAI_BANG_CHUNG`, `LOAI_AI`, `TANG_THAM_SO`, `TANG_MODEL`, `THEO_GOI`, `THEO_BO_NAO`, `LUOT_LENH_MAY`, `KHO_DEM_DUNG`, `CO_TIEN`, `cong_thang_vn`, `van_tay_khuon`, `van_tay_the`, `van_tay_goi_y`, ba hằng `TRUONG_VAN_TAY_...`, `VIEC_RA_NGOAI`, `LOAI_BANG_CHUNG_CUA_THE`, `LOAI_VIEC_TRO_CHUYEN`, `BoNoi`.

**Cần biết khi làm lát 1.4**: `m2_quyen.py` nhập `m1_nguoi` ở giữa tệp, sau các hằng, vì hai tệp cần nhau (`BatTat` cần `DONG_BANG`, `TinhTrang` cần `Nhom`). Đừng dời dòng nhập đó lên đầu tệp.

## Bước kế tiếp

1. Điều phối quyết V1. Một phiên ngắn thêm trường danh sách mục vào `YeuCauViec` và ca bài còn thiếu.
2. Điều phối duyệt bảng đổi tên, ghi vân tay vào `dung\van_tay_duyet.txt`. Chạy lại `uv run dung\kiem.py lat 1.3`.
3. Điều phối quyết V2 tới V11 và các chỗ em ép chặt. Điểm nào đổi hợp đồng thì sửa trước lát 1.4, 1.5.

## Số lần gọi công cụ và mức đầy lúc dừng

38 lần gọi công cụ, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.
