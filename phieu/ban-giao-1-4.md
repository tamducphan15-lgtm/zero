---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao lát 1.4: Hợp đồng M5 tới M8

Bài T1.22 xanh, tầng ghi xanh, tầng `lat 1.4` xanh. Còn một chỗ chưa trọn vì phải sửa tệp của lát 1.3 (điểm W1): tin chưa nhận được tệp đính kèm dạng đối tượng của ứng dụng (ví dụ Drive `dr_02`). Hợp đồng đang từ chối dạng đó, tức là chặt hơn bản gốc, không lọt gì.

## Đã làm, kèm tệp

- `loi\hop_dong\m5_ngu_canh.py` (418 dòng): 8 bảng `hoi_thoai`, `tin`, `nguon_chuan`, `tep_nguon_la`, `chu_them`, `ngu_canh`, `cong_tac_hoc`, `tri_nho`; kiểu `TrichDan`, `NguonLay`, `NguonLa`, `Khoi`, `HienChuong`, `KhongTimThay`; giao diện `BanNguCanh` năm hàm; hàm thuần `du_phan`, `khoi_luat`, `dung_khoi`, `chia_khoi`, `kiem_phan_he_thong`, `van_tay_ngu_canh`, `kho_tri_nho`.
- `loi\hop_dong\m6_cong_cu.py` (327 dòng): `cong_cu`, `ChayOHang`, `lan_goi`, `khoa`, `LuotGoi`, `KetQuaGoi`; hằng `TEN_CONG_CU` 76 tên (chỉ tên), `HANH_DONG_CUA_CONG_CU` (bảng 76 công cụ ra hành động), `LY_DO_CONG`, `TRANG_THAI_LAN_GOI`, `GIU_MA_MOT_LAN`; luật tên hai dạng (`ten_hop_le`, `chuan_hoa_ten_goc`, `ten_cai_them`); `hanh_dong_la`, `hanh_dong_cua`, `ma_mot_lan`, `loi_luoc_do`; giao diện `CongCongCu`. Dùng `HANH_DONG` của `chung.py`, không chép lần hai.
- `loi\hop_dong\m7_kiem.py` (298 dòng): `phieu_kiem`, `ChoSai`, `phieu_loi`, `de_xuat`, `KetQuaBo`, `bo_bai_nho`, `CaThu`, `ban_luu`, `phieu_dat`, `muc_mo_nhom`; `duoc_cam_cong_cu(phieu, luc)`, `nguong_day(phieu, cua_so)`, `van_tay_ban_luu`; giao diện `BoKiem` có `kiem`, `kiem_boi_nguoi`.
- `loi\hop_dong\m8_vet.py` (169 dòng): `vet`, `DongVetMoi`, `tat_tieng`, `tin_bao`; hằng `LOAI_VET` 17, `MUC_TIN` 7; `van_tay_vet`; giao diện `SoVet` bốn hàm.
- `loi\hop_dong\__init__.py`: một dòng lời chú.
- `kiem_thu\p01\hop_dong\`: `mau_m5_m8.py` (mẫu hợp lệ của 34 kiểu), `test_m5_m8_truong.py` (bảng `TRUONG` chép theo khối Kiểu; danh sách đóng dài đọc thẳng từ `goc\goc-ky-thuat.md`), `test_m5_m8_luat.py`. Không sửa tệp bài nào của lát 1.3.
- Phép so của T1.35 (`dung\doi_ten_cong_cu.json` với `TEN_CONG_CU`) nằm ở `test_m5_m8_truong.py`, nhãn `lat="1.1"`.
- V5 đã làm: `Ai` loại chuyen_gia phải mang mã `chuyen_gia_` và ULID ở `tin.nguoi_gui`, `tri_nho.cua_ai`, `hoi_thoai.nguoi_tham_gia`; `hoi_thoai.chuyen_gia` và `ban_luu.doi_tuong`, `bo_bai_nho.doi_tuong` theo tiền tố là `loai` của bản lưu.
- Đường dẫn bắt đầu bằng gạch chéo ngược và đường mạng: hàm của lát 1.3b đã bắt, bài xanh, không cần sửa `chung.py` vì điểm này.

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu đỏ: `ImportError: cannot import name 'm5_ngu_canh'`. Sau khi viết code: 769 xanh, 1 đỏ do chính bài viết sai (bài đòi `m6_cong_cu` không có tên `HANH_DONG`, trong khi nhập hằng từ `chung.py` là đúng yêu cầu); sửa bài thành "là chính hằng của `chung.py`".
- `uv run pytest kiem_thu\p01\hop_dong -q`: **770 xanh**, 1,3 giây (521 của lát 1.3, 249 mới: 248 bài T1.22 và 1 bài T1.35).
- `uv run dung\kiem.py ghi`: **828 xanh, 0 đỏ, 20,2 giây** (trần 60).
- `uv run dung\kiem.py lat 1.4`: **xanh, 20,7 giây**; bảng phủ tới lát 1.4: 27 mục đã tới, 0 chỗ đỏ.
- Nhãn: `@bai("T1.22", lat="1.4", ma=[], cau=[...], nguyen_ly=[...])`, câu trong 48, 200, 201, 205, 212, 226; nguyên lý P5, C2.1, C10.1.

## Chưa làm

- Ca "tin đính kèm đối tượng của ứng dụng (ung_dung drive, ma dr_02) thì nhận": chờ W1.
- Hạt giống kết nối và cấp của 76 công cụ: phiếu nói không nằm trong hằng, lát này không viết. Chưa rõ lát nào ghi dòng `cong_cu` đầu tiên.
- Bản giả, bản thật: không thuộc lát này.

## Còn nghi ngờ, hợp đồng muốn đổi

**Cần sửa tệp của lát 1.3, em không sửa**

- **W1 (chặn một ca).** Khối Kiểu M5 ghi `tin.dinh_kem: ds[ConTro]`, bắt buộc và được rỗng. Kiểu `DinhKem` của `chung.py` là `ds1` (rỗng bị từ chối), và mọi trường con trỏ khác bị bộ kiểm chung từ chối khi có `ung_dung`. Em khai `ds[ConTro(tep)]` đúng khối Kiểu, rồi gọi đúng `loi_dinh_kem` của `chung.py` khi danh sách khác rỗng. Hệ quả: dạng hai (đối tượng ứng dụng) đang bị từ chối ở tin. Đề nghị: `chung.py` thêm một dấu kiểu đính kèm được rỗng (khoảng 5 dòng ở `_khop_dau`), rồi `m5` đổi một dòng và thêm một ca bài.
- `m4_viec.BoNoi.chay_mot_luot`: hai tham số `ngu_canh`, `luot` đang khai `object` (V3). Nay đã có `m5_ngu_canh.NguCanh`, `m6_cong_cu.LuotGoi`.
- Tiền tố chuyen_gia của `Ai` nên kiểm một chỗ ở `chung.Ai`. Nay em kiểm ở từng trường của M5; `viec.nguoi_lam`, `MucQuyTrinh.nguoi_lam` của M4 chưa kiểm.
- Lời chú `BanGhi.KHO` ở `chung.py` kê ba kho; `khoa` dùng giá trị thứ tư là `khoa` (`khoa.sqlite`).

**Bản gốc thiếu hay vênh, em không tự chọn phần quyết**

- **W2.** Phiếu bước 6 ghi hiến chương "đủ tám phần"; khối Kiểu có chín trường ngoài `cua_ai`. Em theo khối Kiểu: `du_phan` soát chín phần.
- **W3.** `ChayOHang.pham_vi`: "có phạm vi xoá hẳn thư thì hợp đồng từ chối", nhưng bản gốc không kê chuỗi phạm vi nào là xoá hẳn thư. Chưa kiểm. Đề nghị một hằng đóng các phạm vi cấm.
- **W4.** `ma_mot_lan`: bản gốc không nói nối gì khi không có lần chạy hay không có người nhận. Em nối chữ rỗng. Xin duyệt, vì đổi là mọi mã đổi.
- **W5.** `nguong_day(phieu, cua_so)`: bản gốc chỉ cho chữ ký. Em tính `do_dai_con_tot * 100 // cua_so`, trần 100. Chưa rõ 60 có phải là trần không.
- **W6.** `van_tay_da_gui` "khác `van_tay` là lỗi": em vẫn cho ghi dòng lệch, để còn thấy lỗi; lát dùng nó quyết báo thế nào.
- **W7.** "Mục tiêu luôn ở cuối phần tin": `Khoi` không có dấu nào nói khối nào là mục tiêu, nên hợp đồng chỉ giữ thứ tự (`chia_khoi`). Khuôn chữ của `chia_cho` (khung nhãn, câu giải thích nhãn) chưa có ở bản gốc; lát này chỉ có chữ ký.
- **W8.** `ban_luu` ở dang_dung có bắt buộc `ket_qua_bai` không: khối Kiểu không ghi, em không ép. Số "đạt" là bao nhiêu trên tổng cũng chưa có.
- **W9.** `hoi_thoai.chu` với loại khác khach có bắt buộc không; `nick` "chỉ với hội thoại khách và Zalo" là và hay hoặc; `nguoi_giu` có chỉ cho loại khach không: em không ép cả ba.
- **W10.** `Khoi.so_chu` đếm gì (chữ hay token): em không ép bằng độ dài `noi_dung`. `khoi_luat` đặt `cat_duoc` sai và `ngay_nguon` là `luc_tao` của bản lưu.
- **W11.** Bảng phủ đòi T1.22 mang câu 226, phiếu mục 4 và `danh-sach-lat.md` không kê 226. Em đã gắn. C10.1 có ở phiếu mục 5 mà không có ở dòng lát: em gắn cho bài của vết.

**Em ép chặt hơn chữ, xin duyệt**

- `cong_cu` có tên trong hằng phải mang đúng hành động của bảng. Công cụ cài thêm bắt buộc `ket_noi`, `ten_goc`, và `ten` phải dựng lại được từ hai thứ đó.
- `van_tay` của `ban_luu`, `ngu_canh`, `vet` phải khớp vân tay tính lại. `vet.van_tay_noi_dung` phải khớp khi chưa xoá chữ; `da_xoa` đúng thì chữ phải trống.
- `ban_luu` loại hien_chuong, quy_trinh: `noi_dung` phải là JSON nhận được thành `HienChuong`, `QuyTrinh`, kể cả ở cho_bai (hiến chương thiếu phần thì không lưu được).
- `phieu_kiem` có chỗ sai là dòng dặn người chấm thì phải là khong_dat. `tri_nho.thay_cho` khác chính nó. `khoa.ban_ma_hoa` phải là base64. `phieu_loi.bai_kiem` khớp `[TKAB]số(.số)`.
- `duoc_cam_cong_cu` trả sai với phiếu sai hợp đồng; phiếu tính là đã huỷ khi `luc_huy` không sau `luc`.
- `LuocDo`: khoá ngoài bảy khoá được dùng bị từ chối ở mọi tầng; `additionalProperties` chỉ được là sai.
- `TrichDan`: tai_lieu khớp `<đường dẫn>#<số>`, tri_nho là mã `tri_nho_`.

**Tên em đặt thêm** (không phải trường): `NHAN_KHOI`, `NHAN_NGUON`, `NGUON_CUA_NHAN`, `TRUONG_VAN_TAY_NGU_CANH`, `PHAN_HIEN_CHUONG`, `CHUA_DO`, `khoi_luat`, `dung_khoi`, `chia_khoi`, `kiem_phan_he_thong`, `van_tay_ngu_canh`, `kho_tri_nho`; `CAP_CONG_CU`, `TRANG_THAI_LAN_GOI`, `TRANG_THAI_KET_QUA`, `GIU_MA_MOT_LAN`, `TRAN_KET_QUA`, `DONG_CUA_HANH_DONG_LA`, `CAP_CUA_HANH_DONG_LA`, `DAI_TEN`, `HANH_DONG_CUA_CONG_CU`, `KHOA_LUOC_DO`, `LuocDo`, `ten_hop_le`, `chuan_hoa_ten_goc`, `ten_cai_them`, `hanh_dong_cua`, `hanh_dong_la`, `ma_mot_lan`, `loi_luoc_do`; `KET_QUA_KIEM`, `KIEU_KIEM`, `CO_CHE`, `LOAI_BAN_LUU`, `TRANG_THAI_BAN_LUU`, `TRUONG_VAN_TAY_BAN_LUU`, `CA_TOI_THIEU`, `NGUONG_DAY_MAC_DINH`, `PHAN_NGHIN`, `van_tay_ban_luu`; `KENH_TIN`, `MUC_DI_KENH_NGOAI`, `LOAI_TAT_TIENG`, `TRUONG_NGOAI_VAN_TAY_VET`, `van_tay_vet`.

**Cần biết khi làm lát sau**: `m5_ngu_canh` nhập `m7_kiem` (cần `BanLuu`); `m7_kiem` nhập `m5`, `m4` bên trong hàm `_loi_noi_dung`. Nhập `m1_nguoi` trước `m2_quyen`. `duoc_cam_cong_cu`, `nguong_day`, `du_phan` là hàm thuần ở đầu tệp, không nằm trong giao diện.

## Bước kế tiếp

1. Điều phối quyết W1; một phiên ngắn sửa `chung.py`, đổi một dòng ở `m5`, thêm ca bài Drive.
2. Điều phối quyết W2 tới W11 và các chỗ ép chặt; gom vào bản sửa thiết kế số 4 nếu đổi bản gốc.
3. Lát 1.5 (bản giả) dùng thẳng bốn giao diện `BanNguCanh`, `CongCongCu`, `BoKiem`, `SoVet`.

## Số lần gọi công cụ và mức đầy lúc dừng

Khoảng 37 lần gọi công cụ, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.
