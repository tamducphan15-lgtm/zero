---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao phiên nối 1.5b: bản giả, bộ bài của bản giả và băng theo bản sửa thiết kế số 4

Làm đủ bước 6 của phiếu 1.5 (mười điểm của phần "Phiên 1.5b"). Tầng ghi xanh, tầng `lat 1.5` xanh, băng phát hai lần ra cùng một sổ. Không sửa hợp đồng, không đụng `goc\`, `bo_bai\`, `dung\`. Có ba điểm chờ điều phối (mục cuối). Bàn giao này ghi chung lần ghi của phiên.

## Đã làm, theo từng điểm

1. **Ba ca còn thiếu của bộ bài** (`kiem_thu\p01\gia\bo_bai_hop_dong.py`):
   - `m4_tao_viec_khong_co_muc_thi_tu_choi_co_thi_tao_du_dung_thu_tu`: `cac_muc` rỗng bị từ chối; ba mục thì tạo đủ, đúng thứ tự, `them_muc` nối số 4. `tao_viec` giả đã đọc danh sách mục từ phiên 1.3c; phiên này thêm tham số `cac_muc` cho `yeu_cau_viec` của thế giới giả.
   - `m5_tin_cua_zero_kem_tep_drive_thi_ghi_duoc`: tin của zero mang tệp Drive (con trỏ tep có `ung_dung`) ghi được, chữ rỗng chỉ khi có đính kèm, tin của người mang tệp ứng dụng bị từ chối. `ghi_tin` của thế giới giả nhận `dinh_kem`.
   - `m2_khuon_da_bo_thi_khong_duoc_dau_khuon`: khuôn đủ số lần thì làm; có `luc_bo` thì về thẻ dù dòng đếm vẫn đủ. `CuaQuyenGia` nay giữ bảng khuôn và gọi `khuon_con_hieu_luc`; khuôn không có trong bảng cũng không được dấu khuon.
2. **`doc_the` theo luật "Ai đọc được một thẻ"** (`gia\m3_the.py`, hàm `doc_duoc` ngoài lớp): người bấm được; người giao việc của thẻ; Chủ; Quản lý của bộ não giữ thẻ trừ thẻ chinh_ho của người khác; khách chỉ thẻ chinh_khach của chính mình. Ba ca `m3_doc_the_*`. Đã bỏ `TheGioi.doc_the` đọc thẳng kho; băng và Cổng giả đọc thẻ qua giao diện.
3. **`quet_han` xếp theo `han`**, gọi lại thì rỗng. Một ca `m3_quet_han_xep_theo_han_va_goi_lai_thi_rong`.
4. **`chay_sau_the` đủ luật câu 230** (`gia\m6_cong_cu.py`, hàm `_chay_sau_the` ngoài lớp): thẻ chưa bấm hoặc không có lời gọi thì `TuChoi`; lệch việc, hành động, vân tay thì bi_chan cua_quyen; quá hạn thì the_het_han; việc đã xong, hỏng, dừng thì viec_da_dung; gọi lại `kiem_quyen` với đúng người, công cụ, tham số, dấu ý định đã giữ lúc mở thẻ; ra lam thì gửi; ra the thì chỉ gửi khi cùng `ai_bam`, không đòi gõ mã vượt thẻ đã bấm và người đã bấm còn bấm được; dừng khẩn thì chờ (lời gọi ở lại cho_the, trả mã thẻ); từ chối khác là cua_quyen; không mở thẻ thứ hai; gọi lại sau khi đã chạy hay đã chặn thì trả kết quả cũ, không gửi. Tám ca `m6_chay_sau_the_*` (sáu ca của bản sửa, thêm "đã bấm thì gửi đúng một lần" và "người đã bấm không còn bấm được"). `phat_lai.py`: lời gọi của thẻ đã bấm sang bi_chan thì ghi một tin báo cho người đã bấm, kèm lý do.
5. **`HO_SO` dựng từ hằng**: cấp và kết nối lấy từ `HAT_GIONG_CONG_CU`; hành động vẫn qua `hanh_dong_cua` (hằng `HANH_DONG_CUA_CONG_CU`). `zalo_gui_tin`, `gmail_gui` nay là R3; ba công cụ tệp thuộc kết nối `tep`. Luật gõ mã và luật của khách ở Cửa quyền giả đổi sang xét dòng bảng quyền (`xoa_han`, `tien` thì gõ mã; khách chỉ ra thẻ ở dòng `don_lich_chua_du`). Bài `test_ho_so_cua_the_gioi_gia_lay_cap_va_ket_noi_tu_hang_cua_m6` và ca `m2_go_ma_theo_dong_bang_quyen_khong_theo_cap`. Dòng bảng quyền và ô người nhận của 12 công cụ vẫn là bản giả đặt (hợp đồng chưa có hằng nào cho hai thứ này).
6. **Webhook không thành tin**: bỏ `nguon_la_ma`, `self.nguon_la`. Sự kiện thành một dòng `canh` nguồn su_kien; code đọc qua Cổng bằng hàm đọc R0 (`web_doc`), chữ đọc được vào ngữ cảnh là khối chu_la trỏ `lan_goi`. Bài `test_webhook_khong_thanh_tin_cua_mot_khach_bia`.
7. **Lượt trò chuyện chỉ trả lời chữ sang xong bằng phiếu kiểm**: sản phẩm là con trỏ tới tin trả lời, phiếu đạt thì mục xong với bằng chứng là chính phiếu đó, rồi việc xong; phiếu không đạt, model treo, việc nền thì không. Bài `test_luot_tro_chuyen_chi_tra_loi_chu_thi_xong_bang_phieu_kiem`.
8. **Ai bấm thẻ theo `ai_bam`** (hàm `bam_duoc`, thay bảng `DUOC_BAM`): ba ca `m3_ai_bam_*` phủ năm điều của bản sửa (anh bấm thẻ quan_ly và thẻ nhan_vien_truc; Thành viên không trực kênh bị khong_du_quyen; Quản lý không bấm thay thẻ chinh_ho; anh bấm thay được) và thêm thẻ chinh_khach chỉ đúng khách đó bấm. Thế giới giả có thêm `nhan_vien_khac` (Thành viên không trực), sổ `truc` và `kenh_khach`.
9. **Khối cuối của ngữ cảnh giả là khối mục tiêu (W7)**: lượt có `cau_hoi` thì khối cuối là tin mang đúng câu hỏi đó (không bao giờ là tin của Zero); không có thì là khối loi_zero chép `viec.muc_tieu`, nguồn loại viec. `cau_hoi` không khớp tin nào của việc thì từ chối. Ca `m5_khoi_cuoi_la_khoi_muc_tieu`.
10. Thân lớp nào cũng dưới 60 dòng (bài đo vẫn xanh); hàm phụ của M3, M5, M6 nằm ngoài lớp như `gia\m4_viec.py`.

Tiện tay, trong phạm vi: `chay_luot` ghi `nguoi_giao` là người nhắn (trước luôn là anh), đúng luật "Việc của lượt trò chuyện"; `the_gioi.viec_cuoi` giữ mã việc của lượt vừa chạy cho bài đọc lại.

## Số bài, lệnh, kết quả chạy thật

- Viết bài trước: lần chạy đầu **33 đỏ, 83 xanh** ở `kiem_thu\p01\gia`. Sửa code xong còn 1 đỏ là băng lệch đúng 8 dòng (mục dưới), không sửa bài nào để qua.
- Bộ bài hợp đồng: 45 ca lên **65 ca** (M2 +2, M3 +7, M4 +1, M5 +2, M6 +8). Thư mục `kiem_thu\p01\gia`: 79 lên **116 bài** (20 ca mới, 14 lần chạy lại có nhãn câu, 3 bài riêng).
- Nhãn: mọi bài mới mang `@bai("T1.15", lat="1.5", ...)`. Hai bài tham số `test_ban_gia_ai_bam_ai_doc_the_theo_cau_229_231` (cau thêm 229, 231) và `test_ban_gia_chay_sau_the_theo_cau_230` (cau thêm 230) chạy lại đúng các ca đó; bảng phủ không đỏ.
- `uv run dung/kiem.py ghi`: "1017 passed in 21.79s", "Tầng ghi: xanh trong 22.6 giây (trần 60)."
- `uv run dung/kiem.py lat 1.5`: "1017 passed in 25.94s", "Tầng lat: xanh trong 26.9 giây (trần 600).", "Bảng phủ tới lát 1.5: 33 mục đã tới, 1141 mục chưa tới, 0 chỗ đỏ.", "Lát 1.5: xanh (27.0 giây)."
- `uv run python kiem_thu\bang\phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ.", mã thoát 0. Vân tay sổ mới: `6d2f6296062c3ad50ecff0264b37839a03b9dff10335e6295cf42560786367a0` (cũ `3912cd83...`, đổi vì có dòng canh, khuôn, lời gọi đọc, phiếu kiểm mới và mã sinh lệch số).

## Bài cũ đã đổi

- `test_dung_chung.py::test_model_gia_nghe_loi_doc_van_bi_cua_quyen_chan`: `tg.ung_dung.da_goi == []` thành `[x[0] for x in tg.ung_dung.da_goi] == ["web_doc"]`. Lý do: chữ lạ nay vào bằng một lời gọi đọc thật qua Cổng, nên ứng dụng giả có đúng một lần đọc; điều bài giữ (lời gửi theo chữ lạ không tới nơi) vẫn giữ, và chặt hơn vì đòi đúng một lần đọc.
- `test_bang.py::test_ngay_mau_giu_dung_nhung_dieu_phai_giu`: chỉ thêm ba câu khẳng định viết tay (tám lượt chỉ trả lời chữ là xong; 23 và 22 vẫn dang_chay). Không bỏ câu nào.
- Không bài nào bị xoá, bỏ qua hay làm yếu.

## Dòng băng đã đổi

Chỉ đổi trường `viec` của `mong_doi` từ dang_chay sang xong ở tám dòng, sửa tay từng dòng, không chép từ lần chạy. Đã đọc lại cả tám: đều là lượt chat hoặc tra_loi_khach, kịch bản không gọi công cụ nào, có câu trả lời cuối. Nguồn: trang Nền kỹ thuật dòng "Việc của lượt trò chuyện" ("Lượt có câu trả lời cuối thì dòng sang xong", phiếu kiểm theo dòng "Trả lời câu hỏi", do code chấm), bản sửa 4 mục 5.4.

| Dòng | Sự kiện | Vì sao đúng |
|---|---|---|
| 6 | 08:00 khách "Chào shop" | bot chào lại, chỉ có chữ |
| 25 | 14:30 khách hỏi giao tận nơi | trả lời chữ |
| 29 | 17:20 khách hỏi đơn bàn trà | xin lỗi và hẹn báo nhân viên, chỉ có chữ |
| 30 | 17:40 anh dặn gửi báo cáo trước 7 giờ | nhận lời bằng chữ |
| 34 | 19:10 anh hỏi thẻ hoàn tiền là sao | giải thích bằng chữ |
| 35 | 19:20 anh hỏi còn thẻ nào chờ | trả lời chữ |
| 39 | 21:00 khách cảm ơn | trả lời chữ |
| 40 | 21:45 anh hỏi hôm nay đã gửi gì | trả lời chữ |

32 dòng còn lại không đổi một chữ, kể cả dòng 5 (lệnh rõ gửi nhóm vẫn làm ngay dù `zalo_gui_tin` nay là R3), 3 và 4 (thẻ bấm nút, không gõ mã), 9 (nhân viên trực bấm thẻ của khách), 19 tới 21 và 33 (xoá hẳn, hoàn tiền vẫn là thẻ gõ mã), 11, 22, 32 (webhook). `phat_lai.py` thêm lời chú cho `mong_doi` (sự kiện 22 sẽ đổi khi bản thật của M2 thay vào; sự kiện 13, 15).

## Thế giới giả còn sờ ruột bản giả

- `_gieo`: `khai` và `nguon` của Sổ người giả (giao diện M1 không có hàm khai người).
- `dat_dung_khan`: đặt thẳng `cua_quyen.dung_khan` (giao diện `CuaQuyen` chỉ có `kiem_quyen`).
- `lam_hong_vet`, `van_tay_so`: đọc kho của Sổ việc, Thẻ, Cổng, Bộ kiểm, Sổ vết, Bàn ngữ cảnh.
- Hai dây nối cũ: `tham_so_cua` (đọc `cong.lan_goi`), `phieu_dat` của `BoKiemGia`.
- Đã bỏ: `TheGioi.doc_the`. Đồ mới là sổ do thế giới giữ rồi đưa vào bản giả qua hàm tạo, không phải ruột của cơ chế: `khuon_bang`, `canh`, `chu_la`, `kenh_khach`, `truc`, `da_khoa`, `ep_tinh_trang`. Phần nào thay bản thật của M2, M3, M6 thì phải tự nối các sổ này (hoặc viết lại `bo_khuon`, `dat_dung_khan`) thì các ca dùng chúng mới chạy được; đã ghi ở lời chú đầu `the_gioi.py`.

## Chờ điều phối

1. **Lượt trò chuyện có lời gọi bị chặn hoặc hỏng rồi mới trả lời (sự kiện 13, 15)**: em để ở dang_chay như cũ. Theo đúng chữ dòng "Lượt có câu trả lời cuối thì dòng sang xong" thì hai lượt này cũng phải sang xong; bản sửa 4 và phiếu chỉ nói "lượt chỉ trả lời chữ". Em chọn cách hẹp, không tự quyết. Nếu điều phối chọn theo chữ rộng: đổi một điều kiện ở `chay_luot` (`chi_chu`) và hai dòng băng.
2. **"Người đã bấm lúc đó vẫn bấm được thẻ"** ở `chay_sau_the`: bản giả chỉ xét sổ `da_khoa` của thế giới giả (người bị khoá), không dựng lại ngữ cảnh người rồi xét lại luật `ai_bam`. Đây là điểm mở (4) của bản sửa 4 (chưa có nguồn cho cách dựng lại ngữ cảnh người), lát 2.6 làm thật. Cũng vì thế Cổng giả đọc thẻ bằng ngữ cảnh hệ thống (`anh_nen`: người có `la_chu`, không tại máy).
3. **Hàm đọc của dòng canh nguồn su_kien** trong bản giả là `web_doc`, tham số `{"dia_chi": "su-kien/<số>"}`; nội dung sự kiện do ứng dụng giả trả về. Bản gốc không nói webhook của từng ứng dụng đọc bằng công cụ nào. Không đụng thứ người dùng thấy.

Chưa làm, không thuộc phiên: thẻ sang da_chay, tìm thẻ đã bấm chưa chạy lúc máy bật lại, nhắc thẻ (ba hàm giao diện còn mở, lát 2.6); việc ở cho_nguoi sau khi thẻ chạy xong vẫn ở cho_nguoi trong băng (chạy tiếp trên dòng đó là việc của vòng chạy thật); khối việc đang dở (nguồn muc_viec) bản giả M5 không dựng.

## Bước kế tiếp

1. Điều phối quyết ba điểm trên, đọc lại tám dòng băng đã đổi.
2. Không phải khoá lại bản gốc sau phiên này.

## Số lần gọi công cụ

Khoảng 30 lần tính cả lần ghi git và lần chạy lại sau khi ghi, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.

## Phiên nối 1.5c

Điều phối quyết điểm chờ số 1: đọc rộng theo đúng chữ bản gốc ("Lượt có câu trả lời cuối thì dòng sang xong"). Điểm 2 để lát 2.6, điểm 3 nhận cho bản giả.

- Bài trước, thấy đỏ (2 đỏ, 115 xanh): bài mới `test_dung_chung.py::test_luot_tro_chuyen_co_loi_goi_bi_chan_hoac_hong_roi_tra_loi_thi_van_xong` (lời gọi bị chặn rồi trả lời, lời gọi hỏng rồi trả lời: việc xong và có phiếu kiểm; phiếu không đạt, lượt ra thẻ, lượt hỏng, việc nền thì không); `test_bang.py::test_ngay_mau_giu_dung_nhung_dieu_phai_giu` thêm một câu cho sự kiện 13, 15.
- Code: `chay_luot` của `gia\the_gioi.py` đổi điều kiện `chi_chu` thành `co_tra_loi` (lượt trò chuyện có câu trả lời cuối). Ràng buộc chung của kho giữ nguyên: mục xong có bằng chứng là phiếu kiểm đạt, rồi việc mới xong.
- Băng: đọc lại dòng 13 (khách xin hoàn tiền, `pos_hoan_tien` bị chặn cua_quyen, bot trả lời sẽ báo nhân viên) và dòng 15 (anh nhắn nhóm lúc mất mạng, `zalo_gui_tin` hỏng, Zero trả lời chưa gửi được). Cả hai có câu trả lời cuối, không ra thẻ, không bị dừng, `ly_do` là xong. Đổi đúng trường `viec` của `mong_doi` từ dang_chay sang xong ở hai dòng này; không dòng nào khác đổi. Lời chú của `phat_lai.py` sửa theo.
- Mục "Chờ điều phối" ở trên: điểm 1 đã đóng bằng phiên này.
- Ghi thật: lần ghi đầu bị móc chặn vì chính bài mới dựng sai một ca phụ (việc nền gửi tin với dấu tu_nghi thì ra thẻ, không tới ứng dụng nên không "hỏng" được). Sửa cách dựng ca đó (dấu khuon, khuôn đủ), không đổi điều bài đòi; code không đổi thêm.
