# Bàn giao phiên nối 1.8g (lát 1.8, bước 10; bản sửa thiết kế số 6, câu 255)

Ngày 20/12/2026. Lần ghi git của code và bài: `03e9881`. Chỉ làm bước 10; bước 9 (phiên 1.8f: mốc neo, lệnh cứu) không đụng. Chỉ sửa hai tệp phiếu kê: `loi\vet\so.py`, `kiem_thu\p01\vet\test_rut_gon_vet.py`. Móc an toàn không chặn lần nào.

## 1. Đã làm gì, theo từng gạch của bước 10

**Thêm loại xoa vào danh sách dòng giữ 5 năm.** Xong.
- `loi\vet\so.py`: `LOAI_GIU_LAU` thêm `"xoa"`. Không đổi gì khác trong code chạy: `_giu_lau`, `rut_gon`, `xoa_chu` đã đọc danh sách này, nên dòng xoa tự đi theo luật của dòng 5 năm.
- Kết quả: dòng xoa của `xoa_chu`, của `rut_gon`, và của lần dọn thùng rác (cùng loại, do `loi\kho\rac.py` ghi) quá 12 tháng không bị rút gọn, đủ 1.827 ngày mới bị bỏ chữ; `xoa_chu` với lý do `chu_xoa` trên dòng xoa chưa hết 5 năm bị từ chối. Lối `khach_xin_xoa` không thành đường vòng: dòng xoa mang ô `nguoi` là người hoặc zero, không phải khách, nên bị từ chối như cũ.

**Hệ quả đổi theo.** Xong, có bài: dòng xoa của một lần rút gọn không còn bị rút ở lần rút kế rồi sinh ra một dòng xoa mới. Nó nằm nguyên 5 năm; lần rút đúng hạn 5 năm của nó thì bỏ chữ nó và sinh đúng một dòng xoa mới (dòng đó lại giữ 5 năm).

**Sửa lời chú đầu tệp `so.py`.** Xong: chỗ viết lối khách xin xoá nhận "dòng thuộc danh sách mã việc đưa kèm" nay nói đúng code (chỉ dòng mà ô `nguoi` là đúng khách đó; lối danh sách mã việc đã bỏ ở phiên 1.9f, điểm M5). Thêm một gạch nói luật câu 255; lời chú của `LOAI_GIU_LAU`, `_giu_lau`, `xoa_chu`, `rut_gon` nhắc câu 255.

**Bài của lát khác đếm dòng sau khi rút gọn.** Không bài nào đỏ: bài thùng rác của lát 1.7, bài của lát 1.9, bộ bài hợp đồng M8 đều xanh không phải sửa.

## 2. Bài thêm (trong `test_rut_gon_vet.py`, mã T1.32, nhãn câu 146, 242, 255)

Đã thấy đỏ trước khi sửa code: 21 ca đỏ, 23 ca xanh (7 ca mới, 12 ca của bài 5 năm theo tham số, 1 bài hạn đổi được, 1 ca "dòng xoa" của bài xoá chữ). Sau khi sửa: 44 ca xanh.

1. `test_c255_dong_xoa_qua_12_thang_khong_bi_rut_gon_du_5_nam_moi_bo_chu`, 3 ca theo đường sinh dòng xoa (`xoa_chu`, `rut_gon`, `don_thung_rac`). Rút gọn (chạy thử lẫn chạy thật) ở 366 ngày, 367 ngày, 2 năm, 5 x 365 ngày, 1.827 ngày trừ 1 mili giây: rút 0, sổ không đổi, không dòng xoa mới. Đúng 1.827 ngày: rút 1, dòng chỉ mất chữ, còn ai, loại, lúc; sinh một dòng xoa mới mang Chủ; chuỗi lành.
2. `test_c255_ly_do_chu_xoa_khong_xoa_duoc_chu_cua_dong_xoa_truoc_han_5_nam`, 3 ca cùng ba đường. Trước hạn: `chu_xoa` bị từ chối (một mã, và bộ mã kèm một dòng thường: cả lời gọi bị từ chối), `khach_xin_xoa` cũng bị từ chối; sổ không đổi. Hết 5 năm: Chủ xoá được.
3. `test_c255_dong_xoa_cua_lan_rut_gon_khong_bi_rut_o_lan_ke_roi_sinh_dong_xoa_moi`: bài của hệ quả; bốn lần rút hằng năm kế tiếp rút 0 và sổ y nguyên hai dòng.

Ca `don_thung_rac`: bài không gọi thùng rác thật (tệp bài của lát 1.7 ngoài khối được đụng), mà ghi qua `ghi` một dòng đúng khuôn `rac.py` ghi (người zero, loại xoa). Luật tính theo ô `loai` nên đủ; bài thùng rác thật của lát 1.7 vẫn xanh.

Đường vượt rào của báo cáo kiểm an toàn: phiên này không được giao điểm LỌT nào; đây là đổi luật theo câu 255 và mục N4 (lời chú cũ).

## 3. Bài cũ đổi, từng bài và lý do

1. `test_dong_cua_tien_quyen_the_giu_du_toi_5_nam` (nhãn câu 242): lần gọi giữa `rut_gon(anh, T0 + 5 * 365 * NGAY)` đổi từ "rút 1" về "rút 0". Lịch sử: bài gốc là "rút 0"; phiên 1.8c đổi thành "rút 1" vì khi đó dòng xoa của lần rút đầu là dòng thường và đã quá 12 tháng. Theo câu 255 dòng xoa đó giữ 5 năm, nên lại không còn gì để rút. Không yếu đi: các khẳng định về dòng 5 năm giữ nguyên.
2. `test_han_giu_doi_duoc_nhung_khong_thap_hon_12_thang_va_5_nam` (nhãn câu 243): lần gọi cuối ở "hạn anh đặt trừ 1 ngày" đổi từ "rút 1 (dòng xoa cũ)" thành "rút 0", cùng lý do. Thêm hai khẳng định: sổ vẫn đúng 3 dòng, và đúng hạn anh đặt (1.827 + 30 ngày) thì dòng đổi quyền mới bị bỏ chữ.
3. `_giu_lau()` (bảng dòng 5 năm của bài) thêm ca "dòng xoa". Hai bài theo tham số nhận thêm một ca mỗi bài: bài 5 năm (câu 242) và `test_dong_giu_5_nam_chua_het_han_thi_xoa_chu_tu_choi` (câu 243). Chỉ thêm, không bỏ ca nào.

Không bài nào bị xoá, bỏ qua hay làm yếu.

## 4. Chỗ tự chọn kỹ thuật

- Nhãn bài mới là `cau=[146, 242, 255]` vì câu 255 ghi "thêm vào câu 242".
- Không thêm hằng hay nhánh riêng cho loại xoa: chỉ một phần tử trong `LOAI_GIU_LAU`, để mọi luật của dòng 5 năm (rút gọn, `chu_xoa`, ngoại lệ khách) áp y như nhau.

## 5. Điểm chờ điều phối

Không có điểm mới. Nhắc lại một hệ quả đã được nhận ở `sua-thiet-ke-6-chi-tiet.md` (dòng "Loại xoa giữ 5 năm gồm cả dòng của lần dọn thùng rác"): chữ của dòng dọn thùng rác (đường tệp cũ, mã người tạo, người xoá) nay nằm trong sổ 5 năm thay vì 12 tháng, và Chủ không tự xoá chữ đó trước hạn được.

## 6. Lệnh đã chạy, kết quả

- `uv run dung/kiem.py ghi`: `1612 passed, 2 skipped in 38.84s`, "Tầng ghi: xanh trong 39.6 giây (trần 60)".
- `uv run dung/kiem.py lat 1.8`: `1612 passed, 2 skipped`, "Bảng phủ tới lát 1.8: 63 mục đã tới, 1137 mục chưa tới, 0 chỗ đỏ", "Lát 1.8: xanh (40.2 giây)". Dòng "câu 255 chưa có bài gắn nhãn" đã hết.
- `uv run dung/kiem.py lat 1.7`: `1612 passed, 2 skipped`, 0 chỗ đỏ, "Lát 1.7: xanh (39.9 giây)".
- `uv run dung/kiem.py lat 1.9`: `1612 passed, 2 skipped`, 0 chỗ đỏ, "Lát 1.9: xanh (40.0 giây)".
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Hai bài bỏ qua là hai bài `ngan_8_3` trên ổ D, bình thường.

Số bài: trước phiên 1602, nay 1612 (thêm 7 ca mới và 2 ca "dòng xoa", cộng 1 ca vốn là bài bộ gác đỏ nay xanh).

## 7. Để lại cho phiên sau

- Phiên 1.8f (bước 9) chưa mở: mốc neo ngoài tệp sổ và lệnh cứu. Phiên đó dùng một loại vết đã có cho dòng nhận lại; nếu chọn loại xoa thì dòng đó cũng giữ 5 năm theo luật này.
- Lát 13.3 (hẹn giờ rút gọn, T13.5): mỗi lần rút được dòng nào thì thêm một dòng xoa sống 5 năm; không còn chuỗi "mỗi năm một dòng xoa mới" tự sinh từ dòng xoa cũ.

## 8. Số lần gọi công cụ

Khoảng 14 lần.
