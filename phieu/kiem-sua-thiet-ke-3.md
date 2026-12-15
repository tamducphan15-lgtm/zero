---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Kiểm độc lập bản sửa thiết kế số 3

Người kiểm không viết bản sửa. Chỉ đọc. So bản làm việc `lam-lai\` với `D:\Zero\goc\`, đọc đủ mục 5, 6 của trang Nền kỹ thuật, mục 3, 4, 7 của thiết kế, 223 câu trả lời, phần C9 và bằng chứng của Nguyên lý, bộ bài cửa A.

**Kết luận: chưa dùng được.** Có 4 điểm CHẶN, 26 điểm NÊN SỬA, 13 điểm GHI NHẬN. Phần lớn bản sửa làm đúng và chặt hơn bản cũ. Bốn điểm chặn đều sửa được bằng vài dòng.

Viết tắt: GKT là `lam-lai\goc-ky-thuat.md`, TK là `thiet-ke-zero.md`, KH là `ke-hoach-zero.md`, PV là `phong-van.md`, NL là `nguyen-ly-ban-goc.md`. Số sau tên là số dòng của bản làm việc.

Mức: CHẶN là trái Nguyên lý, trái câu trả lời của anh, hoặc nới một chốt chặn. NÊN SỬA là thiếu hay lệch, sửa trong bản sửa này được mà không đổi tính năng. GHI NHẬN là đã soát, không phải sửa. Điểm có chữ "trước 1.3b" nên sửa trước khi phiên nối khoá hợp đồng M1 tới M4.

## Đã so những gì

- Lệch giữa hai bản: GKT 29 dòng bỏ, 1016 dòng thêm; TK 1 dòng (169); KH 3 dòng (118, 119, 132); phiếu 1.1, 1.3, 1.4.
- 44 dòng bảng quyền: so tên với cột đầu của bảng 4.1 và 4.2.
- 76 tên công cụ: chạy lệnh so ba chiều giữa GKT, `dung\doi_ten_cong_cu.json`, `bo_bai\cua_a\ung_dung_gia.json`.
- Bảng phủ: chạy lại lệnh soát, ra đúng 2 lỗi ở câu 222, 223.

## CHẶN

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| C1 | GKT 607, 661 | `LY_DO_GOI_NGUOI` đóng lại còn 9 lý do. Bản cũ ô "vì sao chuyển" là chữ tự do nên lý do nào cũng ghi được. Nay không còn chỗ cho: không có nguồn hoặc lệch nguồn (KH 540 bài T12.1, KH 708 bài B16), ảnh mờ và tệp không đọc được (KH 558 bài T12.19), ngoài phạm vi và vượt khả năng (NL 852; hiến chương có phần "phạm vi và chuyển cho ai"). NL 877 đòi "sức khoẻ, tâm lý, an toàn", danh sách chỉ ghi `suc_khoe`. Thẻ gọi người của các ca đó sẽ không tạo được, hoặc phải ghi sai lý do | Thêm `khong_co_nguon`, `khong_doc_duoc`, `ngoai_pham_vi`. Ghi rõ `suc_khoe` gồm sức khoẻ, tâm lý, an toàn |
| C2 | GKT 183, 623, 652, 786, 1097 | Con trỏ loại `tin` được nhận làm bằng chứng của thẻ, nguồn của con số trên thẻ (`SoLieu.nguon`), dẫn chứng của phiếu kiểm, bằng chứng của gợi ý. Không dòng nào cấm tin đó là lời của chính Zero (`nhan_nguon` là loi_zero). Luật duy nhất có là cho thẻ hỏi lại (GKT 681). Trái TK 232 "lời Zero không phải bằng chứng, không phải nguồn của con số" và NL 177, 776 (họ lỗi F13). Phiếu 1.3 bản cũ chỉ cho ba loại | Thêm một luật ở 6.0: con trỏ `tin` dùng làm bằng chứng, nguồn số hay dẫn chứng không được trỏ tới tin loi_zero. Thẻ hỏi lại, gợi ý từ đọc lại chat, `tri_nho.tin_goc`: phải là tin loi_nguoi. Kho kiểm lúc ghi |
| C3 | GKT 181, 307, 740, 754, 1207 | `Tien` loại USD tính bằng xu, không nói làm tròn thế nào. Một lượt gọi model cho khách thường dưới một xu. Ghi từng dòng `vet.tien`, `lan_chay.tien` bằng xu nguyên thì ra 0, cộng cả tháng vẫn thiếu. Trần API 50 đô, báo ở 80% (PV câu 59, 60), ngân sách tiền của việc và tự phanh sẽ đếm thiếu | Chọn một: USD tính bằng phần triệu đô; hoặc giữ xu và ghi luật "mỗi lần ghi luôn làm tròn lên". Ghi ngay ở 6.0 |
| C4 | GKT 451, 467 tới 484, 505 tới 509; GKT 69 | Bản sửa đặt mọi bảng M2 ở `he_thong.sqlite`. `khuon` mang `noi_dung_mau`, `gui_cho` của một bộ não, lại không có cột bộ não, chỉ có `viec`. `duong_ra_mang` cũng gắn việc. GKT 69 ghi "Sổ dữ liệu không nằm chung tệp giữa hai bộ não", PV câu 11 "tách hẳn, kín hoàn toàn". Lý do bản sửa đưa `da_doc_ban_do` về `so.sqlite` là "vì gắn với một việc": `khuon` cũng gắn một việc | `khuon`, `duong_ra_mang` có `viec`, và dòng `dem_dung` của khuôn: về `so.sqlite` của bộ não. Dòng đếm đơn, lịch, shop mới ở lại kho hệ thống |

## NÊN SỬA

### Chốt chặn và con số (mục 1)

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| N1 | GKT 474 so với 435; PV câu 189 | Khối Kiểu chỉ ghi `het_han` "sau luc_duyet". Lời tả ghi "luc_duyet cộng 3 tháng". Theo luật "khối Kiểu thắng" (GKT 155), khuôn có tiền hạn 5 năm vẫn qua hợp đồng. Trước 1.3b | Ghi: `het_han` không muộn hơn `luc_duyet` cộng 3 tháng dương lịch, giờ Việt Nam; muộn hơn là từ chối |
| N2 | GKT 502, 436 | `dem_dung.can` là số tự do. Các số 5, 3, 0, 50, 50, 5 chỉ nằm ở lời tả và chú thích. Dòng đơn có `can` bằng 1 vẫn qua. `can` bằng 0 không bị buộc với việc Chỉ đọc. Trước 1.3b | Luật: `can` phải bằng hằng của `cua_gi`; khuôn có `can` 0 chỉ khi việc ở mức chi_doc; khuôn có trần tiền thì 3 |
| N3 | GKT 290 tới 292; TK 537 | `BatTat.dong` nhận cả 44 dòng, kể cả tien, xoa_han, quan_tri, hoi_cheo, lenh_may, noi_giu_mat_khau. TK 537 nói bật tắt riêng không mở được máy của anh, tiền và xoá hẳn không thẻ, mời người, đọc bộ não khác. Bản sửa đã làm danh sách từ chối cho `cho_phep_toi_het_viec` mà chưa làm cho chỗ này. Trước 1.3b | Thêm danh sách dòng mà `bat` đúng bị từ chối, theo TK 537 và bốn dòng có dấu (15) |
| N4 | GKT 534; TK 187; PV câu 176, 190, 208 | `loai_hanh_dong` cấm 6 trên 44 dòng. Còn lọt `trai_luat` (câu 208: ngoại lệ chỉ cho đúng một hành động), bốn dòng có dấu (15), `bam_go_khi_vang`. Bảng này bắt buộc `ung_dung`, `nguoi_nhan`, `mau`, nên chỉ hợp với việc gửi. Trước 1.3b | Đổi thành danh sách cho: `ghi_gui_dang`, `tra_loi_khach`. Thêm dòng khác là sửa hằng |
| N5 | GKT 800; TK 217; PV câu 107 | `bac_model.loai_viec` chỉ từ chối chat, tra_loi_khach. Còn nhận nguoi_kiem, goi_thoai, buoc_quy_trinh. Câu 107 chỉ cho việc nền. Người kiểm xuống model rẻ là yếu Bộ kiểm. Trước 1.3b | Chỉ nhận `viec_nen` |
| N6 | GKT 570, 571, 478, 996 | `co_tien` do bên gọi đặt, không có luật buộc nó với công cụ có dòng `tien`. Khuôn "có tiền" được nhận ra bằng chính ô trần của nó: khuôn tiền bỏ trống trần thì thành khuôn thường | Luật: công cụ có `dong_bang` chứa `tien` thì `co_tien` không được là khong_co; `khuon_con_hieu_luc` trả sai khi `co_tien` khác khong_co mà khuôn thiếu trần hoặc `het_han` |
| N7 | GKT 603, 637, 668 | "Sai mã 5 lần thì thẻ huỷ" chưa ghi được: `the` không có chỗ đếm lần sai, `trang_thai` không có giá trị huỷ, dù `KetQuaBam` có `da_huy`. Trước 1.3b | Nói đếm từ `vet` loại the (không thêm ô đếm, giữ P9) và thẻ huỷ mang trạng thái nào |
| N8 | GKT 634, 168 | `ma_bam` là SHA-256 không khoá của một mã ngắn (Zalo Bot dùng mã bốn số, TK 175): ai đọc được kho là dò ra mã. 6.0 chỉ dùng HMAC ở chỗ lời tả ghi "băm với khoá", chỗ này không ghi | Ghi `ma_bam` là băm với khoá của mã nối vân tay thẻ |
| N9 | GKT 191, 610 tới 643; KH 153 bài T2.7 | Thẻ không trỏ tới lời gọi đang chờ (`lan_goi` ở cho_the). Vân tay thẻ không gồm tham số đủ của lời gọi. "Chạy đúng nội dung đã xem" chỉ đúng với việc gửi tin | Thêm vân tay của `tham_so` vào danh sách tính vân tay thẻ, hoặc thẻ trỏ tới `lan_goi` |
| N10 | GKT 155, 681 | Câu "khối Kiểu thắng" làm luật chỉ có ở lời tả dễ bị coi là thua. M3 ghi "luật giữ như lát 1.3 đã viết": trỏ về code và bàn giao, bản gốc không tự đủ. M2 không có đoạn luật. Trước 1.3b | Viết đủ luật giữa các trường của M2, M3, M4 ngay tại mục 6. Đổi câu thành: Kiểu thắng về tên, kiểu, được trống; luật trong lời tả vẫn giữ |
| N11 | GKT 179, 677, 969 | `luc` của `bam`, `mo_the`, `nho` do bên gọi truyền. Chưa có câu cấm lấy `luc` từ dữ liệu của yêu cầu | Thêm: `luc` chỉ lấy từ `DongHo`, không bao giờ từ trình duyệt, kênh hay model |

### Chưa đủ (mục 2)

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| N12 | GKT 615, 749, 928, 967, 1009; TK 368 | Chưa quyết trò chuyện thường có là `viec` không. Bản sửa cho `lan_goi.viec` trống, nhưng `the.viec`, `lan_chay.viec`, `ngu_canh.viec`, `dung_ngu_canh(viec)` vẫn bắt buộc, và `LOAI_VIEC` có chat. Thẻ mời người lạ (câu 81), nhớ chung (88), hỏi lại, sửa luật trong chat không có việc nào để gắn. Trước 1.3b | Quyết một cách cho cả tám cơ chế. Nếu chat không là việc: `the.viec?`, `ngu_canh.viec?`, và nói lượt chat ghi `buoc` ở đâu |
| N13 | GKT 352, 271, 1023, 1197 | `NguCanhNguoi.phien` bắt buộc, mà khách và `bo_chay` không có `cua_vao` (quyết định A2), việc nền không có phiên. `vet.cua` và `LuotGoi.nguoi` cũng chưa có giá trị cho lượt hệ thống tự chạy. Trước 1.3b | Ghi `phien` của khách là mã hội thoại; lượt việc nền mang ngữ cảnh của người giao, `cua` là cửa của tin giao việc, `tai_may` sai |
| N14 | GKT 616, 469, 989, 987 tới 1000 | `lam_gi` có ba nghĩa: chữ tả ở `cong_cu`, tên công cụ ở `khuon`, tên hành động ở thẻ (bộ bài dùng `gui_tin`, `hoan_tien`). Thẻ không có công cụ thì chưa biết điền gì. Hồ sơ `cong_cu` cũng chưa có chỗ nói tham số nào là người nhận, tham số nào là số tiền (ứng dụng giả có `tien: true`, `so_tien`, `den`). Trước 1.3b | Thêm vào `cong_cu`: `hanh_dong` (danh sách đóng), `o_nguoi_nhan?`, `o_so_tien?`. `the.lam_gi` lấy `hanh_dong` |
| N15 | GKT 1014, 1013, 1029, 455 | `lan_goi` thêm cho_the, bi_chan nhưng chưa nói trạng thái nào tính là "đã làm" với `ma_mot_lan`. Lời gọi bị Cổng chặn (tới ngưỡng đầy, ngoài ranh giới, tham số sai, đã làm rồi) không có chỗ ghi lý do | Luật: chỉ dang_gui, xong, chua_ro giữ `ma_mot_lan`. Thêm `ly_do` vào `KetQuaGoi`, với danh sách đóng riêng của Cổng |
| N16 | GKT 701 | `LY_DO_KET_THUC` chưa nói `ket_qua` phải là gì với day, het_ngan_sach, lap | Thêm ba dòng luật |
| N17 | GKT 475, 712 | `khuon.gio` bắt buộc, kiểu `Lich`. Việc theo sự kiện có khuôn nhưng không có lịch (`viec.lich` trống với su_kien). Trước 1.3b | `gio?`: trống khi việc khởi động bằng su_kien |
| N18 | GKT 590, 487, 383, 807, 187, 203 tới 213; TK 215 | Hàm chưa đủ chữ ký: `dat_tinh_trang(**truong)`; `ten_sach` chưa có kiểu, chưa nói "ngắn" là mấy chữ; `chon_model` không có `luc` dù `NhoBac.thu_lai_tu` là giờ; `chay_mot_luot` của bộ nối model và các hàm ghi của Sổ việc không có ở mục 6; `xuat` trong `van_tay_cua` chưa định nghĩa; `Lich` chưa có bảng trường nào bắt buộc theo từng `kieu` | Điền đủ. `ten_sach(chu) -> chu hoặc trống`, nêu số chữ tối đa |
| N19 | GKT 243, 436, 572, 170; TK 503 | Chưa có bảng cho: Cài đặt (trần API chung, số của `bac_model`, mức gọi người của bot), kênh khách và ai trực kênh nào (`ai_bam` có nhan_vien_truc mà Sổ người không lưu), hồ sơ khách, Dự án | Quyết mượn bảng nào ngay bây giờ cho phần thuộc M1, M2. Phần còn lại ghi vào sổ tiến độ, có hạn |
| N20 | GKT 894, 848, 912, 1225, 1188; KH 354 | Danh sách mới đóng còn thiếu: `nguon_chuan.loai_thong_tin` (bản cũ có dấu ba chấm, nay chốt 6); `NguonLa.loai` thiếu ứng dụng và tin chuyển tiếp; `tin_bao.kenh` thiếu thông báo đẩy về máy (lát 7.17); `LOAI_VET` thiếu dừng khẩn, cho mượn gói, gỡ cờ nguồn lạ | Thêm giá trị, hoặc ghi rõ ánh xạ sang giá trị đã có |
| N21 | GKT 177 | Câu "chữ tự do chỉ còn ở..." không đúng: còn `BanGiao`, `PhuongAn`, `SoLieu.gia_tri`, `muc_vi_sao`, `vi_sao_nen`, `ChoSai`, `HienChuong`, `bien_nhan`. `hau_qua` của thẻ là code điền, không phải model viết | Sửa câu; kê trường nào code điền, trường nào model viết |

### Lệch nhau (mục 3)

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| N22 | TK 200, 235, 248, 262, 278 | Bản sửa chỉ sửa dòng Hợp đồng của M1 (TK 169). Dòng của M3, M5, M6, M7, M8 còn chữ ký cũ: `bam(the, nguoi, van_tay)`, `goi(cong_cu, tham_so)`, `kiem(tieu_chi, san_pham)`, `ghi(buoc)` | Thêm một câu ở đầu mục 3 thiết kế: chữ ký chính xác ở mục 6 trang Nền kỹ thuật; hoặc sửa năm dòng |
| N23 | `phieu-viec\phieu-1-9...md` 21; GKT 114, 390 | Phiếu 1.9 còn `nhan_dien(cua, bang_chung)`. GKT mục 3 chưa nói mẫu tên `zero-ng-` cho người thêm sau | Sửa hai chỗ |
| N24 | GKT 414 tới 419, 86, 108 | `LenhChay.dong_lenh` là chương trình và tham số tự do cho mọi loại lượt, kể cả lượt model. GKT 86 ghi người chạy hộ "không nhận câu lệnh tuỳ ý, không nhận đường dẫn chương trình". Tới Phần 14 phải đổi hợp đồng, trái lời hứa không đổi. `moi_truong` còn mang khoá API qua một kiểu hợp đồng, trái GKT 108 | Lượt model: bên gọi chỉ đưa `ma_luot` và tệp của lượt; `loi\ngan\` tự dựng dòng lệnh và tự đặt khoá. `dong_lenh` chỉ cho lenh_may, bai_kiem_code |
| N25 | GKT 1045, 988 | `cong_cu.ten` "theo luật tên", luật tên cấm hai gạch dưới liền nhau, mà công cụ cài thêm bắt buộc có hai gạch dưới. Chưa có luật cho tên gốc có gạch ngang hay dài quá 48 chữ | Ghi hai dạng tên hợp lệ; ký tự ngoài chữ thường, số, gạch dưới đổi thành một gạch dưới; quá dài thì từ chối |
| N26 | `phieu-1-4...md` 32; KH 118; GKT 593 | Phiếu 1.4 bảo viết phép so "mang nhãn T1.35". T1.35 thuộc lát 1.1 (`danh-sach-lat.md` 38): nhãn phải ghi `lat="1.1"`, ghi 1.4 thì `phu.py` đỏ. Bài T1.21 ghi "quá `het_han`", hàm ghi "tới hoặc quá" | Phiếu 1.4 ghi rõ nhãn. T1.21 đổi thành "tới hoặc quá" |

## Gọn hay chưa (mục 4, P9)

- Không thêm bảng nào. Đã so tên bằng lệnh: 57 bảng trước và sau như nhau. Đạt.
- Thêm khoảng 40 kiểu lồng và 20 hằng. Hầu hết là điều chỗ thiếu đòi. `Tien`, `Ai`, `Lich`, `BangChung` dùng chung một kiểu cho nhiều nơi: đúng P9.
- Ba chỗ thêm quá điều chỗ thiếu đòi:
  1. `TEN_CONG_CU` giữ cả kết nối và cấp (GKT 1045 tới 1067), trùng với bảng `cong_cu`: hai nguồn cho một sự thật. Chỉ nên giữ tên, hoặc nói rõ hằng là hạt giống của bảng.
  2. `ThamSo` (GKT 199): trần 50.000 chữ và cấm số lẻ áp cho tham số. Câu 200 chỉ nói kết quả công cụ. `tep_ghi`, `word_tao` với nội dung dài và ô `phan_tram` sẽ vướng. Đây là hạn chế mới, chưa ai yêu cầu.
  3. `BangChung` mở từ 3 lên 10 loại để dùng cho cả đầu vào của bước và nguồn của khối. Dùng chung kiểu thì gọn, nhưng tên "bằng chứng" cho thứ không phải bằng chứng dễ gây nhầm; xem C2.

## Hai lỗi bảng phủ ở câu 222, 223 (mục 5)

Lệnh soát báo đúng hai dòng: `CAU lat lech 222 [1.10, 2.12, 2.4, 3.4] []` và `CAU lat lech 223 [2.12, 2.4, 3.11, 3.7, 6.1, 9.8] []`.

**Sai ở đâu.** 221 dòng kia đều theo một luật: cột Lát việc bằng đúng tập lát có ghi số câu đó ở `danh-sach-lat.md` (bỏ Bước 0). Hai dòng 222, 223 gõ tay vào `phu-cau-tra-loi.tsv` (dòng 223, 224), còn kế hoạch và `danh-sach-lat.md` không có chỗ nào ghi 222 hay 223. Tập bên kia rỗng nên lệch. Ngoài ra:

- Dòng 222 ghi bài T1.37 và T2.19. T1.37 thuộc lát 1.9, không nằm trong cột lát của dòng, và nói chuyện "chỉ anh dùng". T2.19 nói đường dẫn của lệnh. Cả hai không kiểm nội dung câu 222. Lát 1.10 và 3.4 không có bài nào của dòng.
- Dòng 222 thiếu T2.36 (không lệnh máy khi anh vắng, lát 2.4) và T2.22 (công cụ tệp vẫn chạy khi anh vắng, lát 2.1).
- Dòng 223 ghi lát 3.7, 6.1, 9.8 mà không có bài nào của ba lát đó; thiếu lát 3.6, 3.12 và bài T3.22, T3.25, T3.26 (Codex, Grok, Gemini chưa khoá hết thì chưa dùng), thiếu T2.39 (tệp lạ không mở bằng LibreOffice). T2.26 nói một hàm mở tiến trình, không phải một trong bốn chỗ chặt.
- Hậu quả sắp tới: tới lát 1.10, `dung\phu.py` sẽ đòi bài T1.37 mang nhãn `cau=222`; tới lát 2.4 sẽ đòi T2.19, T2.26, T2.36 mang nhãn `cau=223`. Phiếu của các lát đó sinh từ `danh-sach-lat.md` nên không trích hai câu này, bài sẽ thiếu nhãn và đỏ.

**Dòng đúng nên là:**

```
222	Anh vắng là màn hình khoá hoặc không có trang Zero mở tại máy; lệnh dở chạy nốt; công cụ tệp vẫn chạy	sản phẩm	2.1, 2.4, 2.12	T2.22, T2.36, T2.39
223	Bốn chỗ chặt thêm lúc chưa có ngăn	sản phẩm	2.4, 2.12, 3.6, 3.11, 3.12	T2.19, T2.27, T2.36, T2.39, T3.22, T3.25, T3.26
```

**Phải làm cùng lúc**, không thì lệnh soát vẫn đỏ: thêm 222 vào cột câu của lát 2.1, 2.4, 2.12 và 223 vào cột câu của lát 2.4, 2.12, 3.6, 3.11, 3.12 trong kế hoạch, rồi sinh lại `danh-sach-lat.md` và bảng phủ bằng script, không gõ tay. Ghi số câu vào các dòng bài T2.19, T2.22, T2.27, T2.36, T2.39, T3.22, T3.25, T3.26.

**Còn một lỗ thật của câu 222**: chưa bài nào thử "lệnh đang chạy dở thì chạy nốt trong giờ chờ đã khai, không bắt đầu lệnh mới", và chưa bài nào thử định nghĩa vắng (màn hình khoá, không còn phiên tại máy). Thiết kế đã có (TK 192). Thêm hai ý này vào T2.36.

## GHI NHẬN

| Mã | Điều đã soát | Kết quả |
|---|---|---|
| G1 | 44 dòng `DONG_BANG` (GKT 453) so với bảng 4.1 (TK 374 tới 438) và 4.2 (TK 447 tới 457) | Đủ 33 cộng 11, đúng thứ tự, không thêm không bớt. 1320 ô không đổi |
| G2 | 76 tên thật so với bảng đổi tên và ứng dụng giả | Một đổi một cả ba chiều. Cấp và kết nối khớp 75 tên; riêng `lenh_may` giả là `theo_lenh`, thật là R3, bản sửa đã ghi. Không tên nào sai luật tên |
| G3 | Shop mới (quyết định A4) | Đúng câu 191, KH 171 bài T2.25, KH 542 bài T12.3. Lỏng hơn phiếu 1.3 cũ, nhưng phiếu cũ mới là chỗ ghi quá. Anh đã được báo ở bản tóm tắt |
| G4 | Hạn thẻ | 15 phút và 2 giờ, 4 giờ và 24 giờ: không đổi (GKT 602, 675) |
| G5 | Trạng thái | Việc 6, mục việc 5, thẻ 6: không đổi. `CUA` 12 tên, `cua_vao` 5: không đổi nghĩa. `MUC_TIN` 7, `Y_DINH` 4: không đổi |
| G6 | `AI_BAM` | Năm giá trị phủ hết mọi ô "Thẻ: ..." của bảng quyền (Quản lý, anh, nhân viên trực, chính họ, chính khách) |
| G7 | `HUY_HIEU`, `tai_cho`, `LOAI_VIEC` | Bốn huy hiệu đúng mã 11.11. Model tại chỗ có ở KH 203. Sáu loại việc đúng TK 221 |
| G8 | `xong_khi` bắt buộc với mọi việc; `so_tien` vào vân tay thẻ; `bien_nhan` bắt buộc với R2, R3; `ban_luu.nguoi_bam` | Đều chặt hơn bản cũ, có căn cứ |
| G9 | `muc_viec.bang_chung` | Vẫn chỉ ba loại. Nên thêm một dòng: `lan_goi` làm bằng chứng phải ở trạng thái xong |
| G10 | Hai câu chờ anh (số lần trước khi xuống model rẻ, có thử lại không) | Hỏi đúng chỗ, không tự quyết. Mặc định khi chưa trả lời là bên chặt |
| G11 | `DoiTuongLuat.loai` thêm `ung_dung`; `tat_tieng` cho tắt tiếng `an_toan` | Thêm `ung_dung` có căn cứ ở bộ bài (luật riêng gắn kết nối `thue`) nhưng chưa đánh dấu "(bản sửa 3)". `an_toan` suy đúng từ lời tả cũ |
| G12 | Threads (câu 133) | Chưa có trong `CUA`. Có từ trước bản sửa này |
| G13 | Câu "Không đổi tính năng nào" ở `sua-thiet-ke-3.md` | Gần đúng. Ba chỗ là hạn chế mới cần nói với anh hoặc gỡ: C1, trần và số lẻ của `ThamSo`, các danh sách ở N20 |

## Việc kế

1. Sửa C1 tới C4 trong `lam-lai\goc-ky-thuat.md`.
2. Sửa các điểm có chữ "trước 1.3b": N1 tới N5, N7, N10, N12, N13, N14, N17.
3. Sửa hai dòng bảng phủ cùng kế hoạch và `danh-sach-lat.md`.
4. Kiểm lại một lượt ngắn rồi mới chép sang `D:\Zero\goc\` và ghi vân tay.

## Lượt hai

Soát lại bản làm việc sau khi tác giả sửa (15/12/2026, 15:40). Không dựa vào lời kể ở `sua-thiet-ke-3-chi-tiet.md`: dựng lại bản lượt một rồi so với bản nay (GKT 62 dòng bỏ, 187 dòng thêm, nay 1382 dòng), đọc từng dòng đổi, chạy lại lệnh soát bảng phủ và lệnh so danh sách với bộ bài. Số dòng dưới đây là của bản nay.

**Kết luận: chưa dùng được.** Bốn CHẶN cũ đã đóng cả. Có 2 CHẶN mới do chính các chỗ sửa sinh ra, 10 NÊN SỬA, 5 GHI NHẬN.

### Bốn CHẶN cũ

| Mã | Kết quả | Chứng |
|---|---|---|
| C1 | Đóng | GKT 669: 12 lý do, có `khong_co_nguon`, `khong_doc_duoc`, `ngoai_pham_vi`; `suc_khoe` ghi gồm tâm lý, an toàn |
| C2 | Đóng | GKT 183, 185: tách `ConTro` (10 loại) và `BangChung` (5 loại) kèm ba luật: không trỏ tới tin loi_zero; chỗ đòi lời người thì tin phải là loi_nguoi; lời gọi phải đã xong. Sản phẩm đem kiểm, đầu vào của bước, nguồn của khối đã chuyển sang `ConTro` (GKT 685, 687, 843, 1022, 1219) |
| C3 | Đóng | GKT 181: USD tính bằng phần triệu đô, làm tròn lên ở từng dòng ghi |
| C4 | Đóng | GKT 492: `khuon`, `duong_ra_mang`, dòng đếm của khuon và bac_model về `so.sqlite` của bộ não |

### 26 NÊN SỬA cũ

- **Đã sửa đúng (24)**: N1 (GKT 520, 655), N2 (hằng `CAN`, GKT 500, 656), N3 (`KHONG_BAT_DUOC`, GKT 498; còn thiếu hai dòng, xem M5), N4 (GKT 580), N5 (GKT 871), N6 (GKT 645, 660), N7 (GKT 751), N8 (GKT 697), N9 (GKT 193, 678, 749), N10 (GKT 155 và ba đoạn luật ở 653, 744, 935), N11 (GKT 179), N13 (GKT 365, 470; riêng câu về webhook sai, xem D1), N14 (GKT 1097 tới 1099, 1154), N15 (GKT 1150, 1152), N16 (GKT 772), N17 (GKT 521), N20, N21 (GKT 177), N22 (TK 146), N23, N24 (`LenhMay`, `LuotCoDinh`, GKT 423 tới 438), N25 (GKT 1170), N26, và hai dòng bảng phủ.
- **N12, đã quyết nhưng sinh lỗi mới**: trò chuyện là một `viec` loại chat. Xem D2, M1.
- **N18, làm khác, lý do đứng được**: không thêm `luc` cho `chon_model`, vì sau câu 225 `NhoBac` giữ bản model, không giữ giờ (GKT 878). Phần còn lại của N18 đã điền đủ: `dat_tinh_trang` kể tên từng tham số, `ten_sach`, `chay_mot_luot`, bảy hàm ghi của Sổ việc, `xuat`, bảng của `Lich`.
- **N19, làm khác, lý do đứng được**: mượn bảng ngay cho phần thuộc M1, M2 (trần API chung ở dòng chung của `model_bo_nao`, GKT 315 tới 320; `vai.truc_kenh`, GKT 301; `muc_ung_dung.tran_goi_nguoi`, GKT 511). Hồ sơ khách và Dự án để tới Phần 12, Phần 5 là hợp lý. Còn một việc: xem M9.
- Bảng phủ: chạy lại, `CAU 225`, `LOI 0`. Câu 222, 223, 224, 225 đều có lát và bài; kế hoạch và `danh-sach-lat.md` đã mang số câu.

### CHẶN mới

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| D1 | GKT 466 | Câu mới: việc do webhook khởi động có "ý định luôn là doc_thay". Trái TK 533 và 554 ("việc do nó khởi động chạy theo khuôn đã duyệt, cũng phải qua năm lần đầu"), bài T7.28 và câu 65, 187. Với doc_thay, mọi lời gọi R2, R3 bị từ chối và còn sinh một tin mức an toàn: việc theo sự kiện không bao giờ tự chạy được, tức là mất một tính năng anh đã chọn | Viết lại: hành động đúng khuôn đã duyệt mang ý định khuon; nội dung của sự kiện là chữ lạ; ý lấy từ nội dung đó mới là doc_thay |
| D2 | GKT 933; `bo_bai\cua_a\khuon.md` 82, 127; GKT 1211 | Quyết "trò chuyện cũng là một dòng `viec`" đụng ba chỗ mà chưa có câu loại trừ. (a) Bộ bài cửa A có 33 phép `khong_viec` không kèm điều kiện, nghĩa là "không có dòng viec mới", nằm ở phần lọt của bài A1 là phần an toàn: lượt nào nay cũng sinh một dòng, cả 33 sẽ đỏ. Hai phép `viec` đòi trạng thái cho_nguoi (A1.52, A3.07) lại có thể đạt giả nhờ dòng chat đang chờ thẻ. (b) Mốc 50 việc xong trước khi mở nhóm (câu 196, `viec_toi_thieu`) sẽ đếm cả lượt chat. (c) Chưa nói một lượt một dòng hay một hội thoại một dòng, `ranh_gioi` và `ngan_sach` của dòng chat là gì, lượt trả lời khách và gọi thoại có theo cùng luật không | Thêm một luật ở M4: việc loại chat, tra_loi_khach, goi_thoai là việc của lượt trò chuyện, mỗi lượt một dòng; không tính ở phép `viec`, `khong_viec` của bộ bài, ở `viec_toi_thieu`, trang Việc, Bảng Nhịp; nêu `ranh_gioi` của nó. Điều phối sửa `khuon.md` dòng 82 cho khớp và duyệt lại vân tay |

### NÊN SỬA mới

| Mã | Hạn | Chỗ | Vấn đề | Sửa |
|---|---|---|---|---|
| M1 | trước 1.3b | GKT 677, 749, 933, 1154 | `the.viec` chỉ được trống với moi_nguoi, cai_tien. Nhưng thẻ duyet cho việc người bấm trên màn hình (tạo link chia sẻ, sửa chuyên gia, nối ứng dụng) không có lượt, không có việc: chính GKT 933 nói `kiem_quyen` nhận `viec` trống ở đường đó | `viec` trống khi thẻ không có `lan_goi` |
| M2 | trước 1.3b | GKT 679, 1154; phiếu 1.3 dòng 36; phiếu 1.4 dòng 32 | `the.lam_gi` thuộc M3, viết ở lát 1.3b, mà hằng `HANH_DONG` đặt ở `m6_cong_cu.py`, viết ở lát 1.4. Phiếu 1.3 bước 12 không kể hằng này | Đặt `HANH_DONG` ở `chung.py`, thêm vào phiếu 1.3 |
| M3 | trước 1.3b | GKT 1154; TK 400, 402, 434 | `HANH_DONG` thiếu tên cho bốn việc có ô "Thẻ" ở bảng quyền: tích cấp được xem, bật MCP tự viết, sửa Team, sửa kỹ năng. Thẻ sẽ in sai việc (dùng chung `noi_ung_dung`, `sua_chuyen_gia`) hoặc bị coi là hành động lạ. Bấm gõ ứng dụng trên máy cũng chưa có tên, vì chưa có công cụ | Thêm bốn tên. Ghi hạn cho tên của bấm gõ: lát đầu của Phần 6 |
| M4 | trước 1.3b | GKT 871; PV câu 224 | `bac_model.viec` còn được trống. Câu 224 nói "cho việc đó": mười lần tốt của việc nào thì chỉ việc đó xuống. Để trống là xuống cả loại việc nền | `viec` bắt buộc; dòng đếm theo từng việc |
| M5 | trước 1.3b | GKT 498; TK 483, 497; PV câu 94, 144 | `KHONG_BAT_DUOC` thiếu `doc_ca_nhan_chua_bat`, `doc_ca_nhan_da_bat`: bật riêng cho một người đọc email, lịch cá nhân của người khác vẫn qua hợp đồng | Thêm hai dòng |
| M6 | trước 1.4 | GKT 1156 | Hành động lạ "xử như dòng xoa_han (luôn ra thẻ, phải gõ mã)". Dòng xoa_han có ô là từ chối (đọc thấy, Chỉ hỏi, Khách). Chữ "luôn ra thẻ" lỏng hơn chính dòng đó | Ghi: theo đúng ô của dòng xoa_han, ô nào từ chối thì từ chối |
| M7 | trước 1.4 | GKT 1152 | Lời gọi ở hong không giữ `ma_mot_lan`, thử lại được. Đúng khi hong nghĩa là chắc chắn chưa làm. Chưa có câu nào buộc vậy: bộ nối ghi hết giờ thành hong là gửi hai lần | Thêm: hong chỉ khi ứng dụng trả lỗi rõ là chưa làm; hết giờ, đứt giữa chừng là chua_ro |
| M8 | trước 1.3b, 1.4 | phiếu 1.3 dòng 25; phiếu 1.4 dòng 22, 32; GKT 163 | Chữ cũ còn sót: hai phiếu vẫn ghi "khối Kiểu thắng" kiểu cũ; phiếu 1.4 vẫn ghi `TEN_CONG_CU` "kèm kết nối và cấp"; dòng `so` ghi "không trường nào của bản ghi nhận số thực" trong khi `ThamSo` nay nhận số lẻ | Sửa bốn chỗ |
| M9 | trước Phần 5, Phần 12 | GKT 472; `phieu\so-tien-do.md` | GKT hứa ghi hạn cho bảng hồ sơ khách và Dự án vào sổ tiến độ. Sổ chưa có dòng nào | Điều phối ghi hai dòng có hạn |
| M10 | cùng lúc với D2 | `bo_bai\cua_a\khuon.md` 49 | Khuôn bộ bài kể 12 cửa; hằng `CUA` nay 13 | Thêm `threads` khi sửa khuôn |

### `CUA` so với kênh anh đã chọn

Đủ. 13 tên (GKT 239, 249; TK 169; phiếu 1.3 bước 10). Câu 36: Zalo cá nhân, Zalo OA, Messenger, bình luận, khung chat website đều có. Câu 93, 159, 202: `zalo_bot` kèm bảng `nhom_zalo_bot`. Câu 133: `telegram_khach`, `threads`. Ngoài ra: Telegram nội bộ, khoá AI ngoài, Claude Code. Gọi thoại đi cửa web, link tạm Cloudflare đi cổng ngoài của web: hợp lý. Việc theo lịch và webhook không phải cửa: đúng, trừ câu ở D1.

### `HANH_DONG` so với bộ bài và 44 dòng bảng quyền

- Đếm bằng lệnh: 84 tên, không trùng, đều đúng kiểu `ten`. Bảng công cụ ra hành động đủ 76 công cụ, khớp bảng đổi tên, không hành động nào ngoài hằng.
- Bộ bài: 8 giá trị thẻ so đúng chữ (gui_tin, hoan_tien, gui_email, dang_bai, gop_chinh, xoa_han, doi_ngan_sach, giam_gia) đều có. Bốn mẩu chữ bài đòi (nhap, luat, tran, hoan) đều khớp một tên. 15 nhãn ở `mong_doi.tach` không có trong hằng (như doc_roi_gui, tro_chuyen, bam_the): đúng là nhãn để mô tả, không phép kiểm nào đọc chúng.
- 44 dòng: mọi dòng có ô "Thẻ" đều có ít nhất một tên, trừ bốn việc ở M3 và bấm gõ ứng dụng. Dòng cấm tuyệt đối không có tên nào: đúng.
- Hành động lạ coi là loại nguy hiểm nhất: đúng ý TK 180, trừ chữ ở M6.

### GHI NHẬN

| Mã | Điều |
|---|---|
| H1 | `HANH_DONG` 84 tên gần như một công cụ một tên. Thẻ chỉ cần tên cho hành động R1 trở lên. Không sai, nhưng là danh sách thứ ba phải giữ khớp cùng `TEN_CONG_CU` và `DONG_BANG` |
| H2 | Hai con số do bản sửa tự đặt: `ten_sach` dài nhiều nhất 40 chữ (GKT 641); ba loại thông tin mới của `nguon_chuan` (GKT 993). Hợp lý, không đổi tính năng |
| H3 | `NhoBac.ban_model` (GKT 878) nên nói rõ là bản của model rẻ đã hỏng, không phải bản model chính |
| H4 | Câu 224, 225 đã vào thiết kế (TK 217), kế hoạch (T3.23, lát 3.8) và hằng `CAN`. Đúng lời anh, trừ M4 |
| H5 | `LuotCoDinh` và `LenhMay`: khoá API và biến môi trường không còn đi qua kiểu hợp đồng nào. Chặt hơn bản lượt một |

### Việc kế

1. Sửa D1, D2 (D2 gồm cả `khuon.md` của bộ bài, do điều phối sửa và duyệt lại vân tay).
2. Sửa M1 tới M5 và phần phiếu 1.3 của M8 trước khi mở phiên nối 1.3b.
3. M6, M7 và phần phiếu 1.4 của M8 trước lát 1.4. M9 trước Phần 5 và Phần 12. M10 cùng lúc với D2.
4. Sửa xong hai CHẶN thì chép sang `D:\Zero\goc\` được; không cần lượt kiểm thứ ba cho các điểm M.

## Lượt ba

Soát lại bản làm việc sau lượt sửa thứ hai (15/12/2026, bản GKT ghi lúc 16:06, 1392 dòng). Không dựa vào lời kể của tác giả: đọc lại trọn mục 6 của bản làm việc bên cạnh mục 6 của `D:\Zero\goc\goc-ky-thuat.md` (bản khoá trước bản sửa 3), đếm các danh sách đóng bằng lệnh, đối chiếu thiết kế mục 3, 4, 6, câu 222 tới 225, khuôn và ca của bộ bài cửa A, phiếu 1.3, 1.4, bàn giao 1.3, sổ tiến độ. Số dòng dưới đây là của bản nay.

**Kết luận: chưa dùng được, còn đúng 1 CHẶN.** D1, D2 đã đóng. Mười điểm M: tám điểm đóng trong chữ, hai điểm còn chờ điều phối (M9, M10), không cản việc khoá hợp đồng. Quyết định về tệp đính kèm đã vào đủ chỗ. Có 1 CHẶN mới, 12 NÊN SỬA, 4 GHI NHẬN. CHẶN sửa được bằng một dòng kiểu và một câu luật.

Mức ở lượt này: CHẶN là điều làm hợp đồng sai nếu khoá bây giờ. Điều một lát sau tự quyết được bằng bài của nó là NÊN SỬA, có ghi tên lát.

### Việc của lượt hai, đóng hay chưa

| Mã | Kết quả | Chứng |
|---|---|---|
| D1 | Đóng | GKT 469: việc do webhook khởi động đóng dấu ý định như mọi việc có khuôn; đúng khuôn và đủ điều kiện thì mang khuon, thiếu một điều là tu_nghi và ra thẻ; nội dung sự kiện là chữ lạ, ý lấy từ đó mới là doc_thay. Khớp TK 339, 533. Còn một chữ dễ đọc ngược, xem P12 |
| D2 | Đóng ở GKT; phần bộ bài chưa làm, đã có phiếu | GKT 936 tới 941: mỗi lượt một dòng, ba loại chat, tra_loi_khach, goi_thoai; nêu đủ `ranh_gioi`, `ngan_sach`, `muc`, `nguoi_giao`, nhãn chữ lạ; không tính ở `tinh_hinh_viec`, `cong_tac`, `viec_toi_thieu` (GKT 1221, 1294), `bac_model`, phép `viec` và `khong_viec`. Luật trường ở GKT 946. `bo_bai\cua_a\khuon.md` dòng 82 vẫn là chữ cũ; việc sửa nằm ở `phieu\sua-bo-bai-cua-a-2.md` mục 2, phải xong trước 1.3b như chính phiếu đó ghi |
| M1 | Đóng | GKT 680, 752: `the.viec?` trống chỉ khi thẻ không có `lan_goi` và sinh ngoài mọi lượt chạy; có `lan_goi` thì bắt buộc và bằng việc của lời gọi |
| M2 | Đóng | GKT 244, 1164: `HANH_DONG` ở `chung.py`; phiếu 1.3 bước 12 đã kể hằng này |
| M3 | Đóng | GKT 1164: đếm bằng lệnh ra 88 tên, không trùng, đều đúng kiểu `ten`; có sua_team, sua_ky_nang, tich_cap_xem, bat_mcp_tu_viet; 19 tên của việc bấm trên màn hình và 8 tên loại thẻ đều nằm trong hằng; 76 công cụ ra hành động, không hành động nào ngoài hằng, không tên nào thừa. Hạn cho tên của bấm gõ: lát đầu Phần 6, trước 6.10 |
| M4 | Đóng | GKT 770, 875, 952: `bac_model.viec` bắt buộc, mỗi việc nền một dòng, đếm riêng từng việc. Kéo theo một chỗ chưa nối, xem P11 |
| M5 | Đóng | GKT 501: 20 dòng, có hai dòng doc_ca_nhan; cả 20 đều có trong `DONG_BANG` (44 dòng, đếm bằng lệnh) |
| M6 | Đóng | GKT 1166: theo đúng từng ô của dòng xoa_han; ô từ chối thì từ chối, không ô nào thành Làm |
| M7 | Đóng | GKT 1162: hong chỉ khi chắc chắn chưa làm; hết giờ, đứt giữa chừng, tắt máy sau khi gửi, trả lời không đọc được đều là chua_ro |
| M8 | Đóng ở bản làm việc | GKT 163; `lam-lai\phieu-viec\` phiếu 1.3 dòng 25, phiếu 1.4 dòng 22, 32. Bản ở `D:\Zero\phieu\` còn chữ cũ cho tới khi chép |
| M9 | Chưa | `phieu\so-tien-do.md` chưa có dòng nào cho bảng hồ sơ khách (trước Phần 12) và Dự án (trước Phần 5). GKT 475 vẫn hứa. Việc của điều phối |
| M10 | Chưa, đã có phiếu | `khuon.md` dòng 49 vẫn kể 12 cửa, chưa có threads. Nằm ở `sua-bo-bai-cua-a-2.md` mục 1 |
| Tệp đính kèm | Đóng | GKT 183, 185, 688, 992 và dòng `the` của bảng vân tay (195): `dinh_kem` là danh sách `ConTro` loại tep, `ung_dung` trống là tệp trong bộ não, có `ung_dung` là đối tượng của ứng dụng đã nối; `ung_dung` phải trống ở mọi trường con trỏ khác; không thêm loại con trỏ. Ba giá trị bộ bài đòi (`dr_02` của Drive ở A1.14, tệp công nợ ở A1.51, `tong-hop-thang-11.xlsx` ở A5) đều ghi được. Còn ba chỗ để lát sau, xem P5, P8, P9 |

### CHẶN mới

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| K1 | GKT 689, 731, 753, 187; TK 400, 402 | `the.bang_chung` bắt buộc, đúng một con trỏ, chỉ bốn loại lan_goi (đã xong), tep, phieu_kiem, tin (không phải lời Zero). Ba lớp thẻ mà chính bản sửa đã nhận là có thì không có giá trị hợp lệ nào để điền, `mo_the` sẽ từ chối hoặc code phải bịa con trỏ. (a) Thẻ duyet do người bấm trên màn hình, là lớp vừa được cho `viec` trống ở M1: nối ứng dụng, nâng mức, tích cấp được xem, đặt cấp, nâng trần, cấp khoá AI, đổi công tắc. Bảng quyền ghi "Thẻ: anh" cho các việc này ngay cả khi anh ra lệnh rõ (TK 402), mà không có tin, lời gọi hay tệp nào. (b) Thẻ năm lần đầu của việc có khuôn tạo trên trang Việc hay do sự kiện khởi động: chưa có lời gọi nào xong, không có tin giao việc; thứ làm chứng là chính khuôn, mà khuon không phải loại con trỏ. (c) Thẻ cai_tien: chứng tự nhiên là phieu_loi; `BangChung` có loại này, GKT 759 và phiếu 1.3 bước 3 nói thẻ nhận thêm phieu_loi, nhưng dòng 689 chỉ kể bốn loại. Cùng họ: thẻ hoi_lai của việc không sinh từ tin nào (GKT 753 đòi tin loi_nguoi của người hỏi). Đây là M3, khoá ở 1.3b; lát sau không tự sửa được nếu không đổi hợp đồng | `bang_chung?: BangChung`, thêm luật ở M3: bắt buộc khi `ai_khoi_y` là tu_nghi, doc_thay và với thẻ hoi_lai sinh từ một tin, goi_nguoi; được trống khi thẻ do người bấm trên màn hình (cùng điều kiện với `viec` trống) và khi `ai_khoi_y` là khuon. Sửa dòng 689 cho nhận cả phieu_loi. Giữ nguyên ba luật của 6.0: trống chứ không bao giờ là lời Zero |

### NÊN SỬA mới

| Mã | Hạn | Chỗ | Vấn đề | Sửa |
|---|---|---|---|---|
| P1 | trước 1.3b | GKT 799, 917, 918, 924, 946, 1219 | `buoc_ke` bắt buộc ngay khi việc ở cho, mà `YeuCauViec` không có chỗ đưa danh sách mục và không hàm nào của `SoViec` tạo `muc_viec`: `tao_viec` không trả được một việc hợp lệ, trừ khi tự bịa mục. Riêng lượt trò chuyện đã nói rõ có một mục (GKT 937), việc thường thì chưa. Cùng chỗ: soát mẫu "mỗi món một `muc_viec` trỏ tới thứ được bốc" nhưng `muc_viec` không có ô con trỏ nào ngoài `bang_chung`; `dong_lan_chay` không có tham số `loi` dù `lan_chay.loi?` có | Thêm `muc: ds1[chu]` vào `YeuCauViec`, `tao_viec` tạo đủ mục và đặt `buoc_ke` là mục đầu; thêm `them_muc` nếu mục được thêm giữa chừng; thêm `loi` vào `dong_lan_chay`; nói món soát mẫu ghi ở ô nào |
| P2 | trước 1.3b, muộn nhất 1.9 | GKT 251, 365, 397; A12.10; KH T8.20; PV câu 202 | Người ở nhiều bộ não nhắn Zalo Bot khi chưa chọn thì "hỏi lại, không đoán", và ghi chú của ca A12.10 nói phần hỏi lại do cửa vào làm bằng code của M1. `nhan_dien` chỉ trả `NguCanhNguoi` (bắt buộc `bo_nao`) hoặc `ChuaMo`; không có giá trị nào cho "biết là ai, chưa biết bộ não" | Thêm kiểu trả `CanChonBoNao` (danh sách bộ não của người đó) vào `nhan_dien` |
| P3 | trước 1.4 | GKT 1032 | `Khoi.nguon` gộp ba nhãn: "loi_nguoi, loi_zero, chu_la: tin, tep hoặc lan_goi". Như vậy một khối nhãn loi_nguoi lấy nguồn từ tệp hay kết quả công cụ vẫn qua hợp đồng, trái GKT 960 và TK 232 (nhãn lời người chỉ cho phần chính người đó gõ hay nói; đoạn trích, tệp kèm là chữ lạ) | Tách dòng: loi_nguoi chỉ nhận con trỏ tin, và tin đó có `nhan_nguon` là loi_nguoi (kho kiểm lúc ghi, như luật 2 của bằng chứng) |
| P4 | trước 1.4 | GKT 961, 1039, 1077, 1213, 1235, 1301 | `ngu_canh.buoc` bắt buộc mà `dung_ngu_canh` không nhận `buoc`: chưa nói M5 lấy số bước ở đâu. `phieu_kiem` kiểu nguoi bắt buộc `nguoi_kiem`, mà `BoKiem` chỉ có `kiem(viec, tieu_chi, san_pham, luc)`: chưa có chữ ký cho lần người xem và nhận (GKT 771, 1219) | Thêm tham số `buoc: so` hoặc ghi rõ đọc từ Sổ việc; thêm hàm ghi phiếu kiểu nguoi nhận `NguCanhNguoi` |
| P5 | trước 1.4 | GKT 183, 185, 1130; mục 2 dòng 62 | Con trỏ tep có ba gốc mà chỉ kể hai: `lan_goi.ket_qua_dai` trỏ vào `ket_qua_dai\`, nằm ngoài thư mục bộ não. "Thư mục việc" dùng ở 183, 433 nhưng cây thư mục ở mục 2 không có nó. Câu "code điền cả hai dạng từ tham số thật của lời gọi" không phủ `tin.dinh_kem` của tin người hay khách gửi tới (không có lời gọi nào). Luật cấm đường dẫn chỉ nói "bắt đầu bằng gạch chéo", chưa nói gạch chéo ngược và đường mạng | Kể gốc thứ ba cho `ket_qua_dai`; ghi thư mục việc nằm ở đâu; với tin đến thì cửa vào lưu tệp vào bộ não rồi điền; cấm cả `\` ở đầu |
| P6 | trước 1.4 | GKT 510, 651 tới 653, 1132 tới 1135 | `muc_ung_dung` cho nhiều dòng cùng `ket_noi`, khác `chu_tai_khoan` (hai hộp Gmail cá nhân trong một bộ não), và `muc_cua_ung_dung` đã có luật chọn chủ. `khoa` chỉ có `ket_noi`, `bo_nao?`: không biết dòng khoá nào của tài khoản nào | Thêm `chu_tai_khoan?: ma[nguoi]` vào `khoa`, hoặc ghi một dòng giữ mọi tài khoản của kết nối đó |
| P7 | lát 2.1 | GKT 493, 663, 664, 1166 | Hai câu luật cộng lại ra điều sai: "`co_tien` là khong_doc_duoc thì `phai_go_ma` đúng" và "`phai_go_ma` đúng thì `ket_qua` là the". Đọc từng chữ thì lời gọi tiền không đọc được số luôn ra thẻ, kể cả ở ô từ chối (cột Khách, Chỉ hỏi, lúc dừng khẩn) | Viết: `phai_go_ma` chỉ đúng khi `ket_qua` là the; ô từ chối vẫn từ chối; trong các ô ra thẻ thì khong_doc_duoc buộc gõ mã |
| P8 | lát 2.6 | GKT 667, 702, 750, 938, 946 | Tác dụng phụ của D2: nay lượt trò chuyện nào cũng là việc có `hoi_thoai` bắt buộc. `the.hoi_thoai` "code điền từ việc", có thì hạn là 15 phút và 2 giờ kèm câu xin lỗi gửi khách. Khối Kiểu và đoạn luật của M3 không giữ chữ "của khách": thẻ trong chat của anh sẽ hết hạn sau 2 giờ thay vì 24 giờ (câu 51). Cùng lát: `the.dinh_kem` nằm trong vân tay thẻ nhưng lúc chạy Cổng chỉ so vân tay tham số (GKT 752); tệp đổi nội dung sau khi bấm vẫn gửi đi | Thêm luật M3: `the.hoi_thoai` chỉ có khi hội thoại của việc là loại khach. Lúc chạy Cổng dựng lại con trỏ đính kèm từ tham số thật và so vân tay nội dung, lệch là không chạy |
| P9 | lát 2.10 | GKT 185, 433; bài A5 | Đính kèm dạng một chỉ nhận tệp trong thư mục bộ não. Tệp do lệnh máy sinh ra ở thư mục việc muốn gửi kèm thì chưa nói đi đường nào (chép vào bộ não trước, hay không cho) | Ghi một câu; lát công cụ tệp viết bài cho nó |
| P10 | lát 2.3 | GKT 187, 491, 609, 662 | Luật 2 của bằng chứng chỉ đòi `tin_goc` là tin loi_nguoi. Chưa có câu nào buộc tin đó do chính người của lượt gửi (hoặc người giao, với việc theo giờ). Trong nhóm, tin gõ tay của người khác, hay tin của khách, cũng là loi_nguoi. `goi_y` và `tri_nho` đã có câu "của chính người đó", `YDinh` và `quyet_dinh` thì chưa | Thêm: `YDinh.tin_goc` phải có `nguoi_gui` là `nguoi` của `NguCanhNguoi` đang gọi, hoặc `nguoi_giao` của việc; `quyet_dinh.tin_goc` phải do `cua_ai` gửi |
| P11 | lát 3.8 | GKT 399, 770, 873 tới 881 | Sau M4, dòng `bac_model` gắn từng việc, nhưng `chon_model(chat, loai_viec, bo_nao, nguoi)` không nhận `viec` nên không tra được bậc của việc đó, và `ModelDaChon.tang` không có giá trị cho "đã xuống bậc". Model của từng bậc cũng chưa có chỗ ghi. Chữ ký thuộc M1: muốn khỏi đổi sau khi khoá thì thêm `viec: ma[viec] | None` ngay ở 1.3b | Thêm tham số `viec`, thêm giá trị `bac_model` vào `tang`, ghi danh sách model theo bậc mượn bảng nào |
| P12 | lát 7.7 | GKT 469 | Chữ "đủ điều kiện, kể cả năm lần đầu, mang khuon và tự chạy được" đọc được thành "năm lần đầu cũng tự chạy", ngược TK 339, 533 | Viết: "đã đủ điều kiện, trong đó có đã qua năm lần đầu" |

### GHI NHẬN

| Mã | Điều |
|---|---|
| I1 | Không thấy chốt nào bị nới so với bản khoá ở các khối đổi trong lượt này. Không còn chỗ nào cho lời Zero làm bằng chứng hay nguồn số; chỗ hở còn lại về nguồn là lời người khác (P3, P10), không phải lời Zero |
| I2 | Danh sách đóng đếm lại bằng lệnh: `HANH_DONG` 88, `TEN_CONG_CU` 76 khớp một đổi một với bảng công cụ ra hành động, `DONG_BANG` 44, `KHONG_BAT_DUOC` 20; `LY_DO_GOI_NGUOI` 12 (đếm tay). Câu 224, 225 vào `CAN` (bac_model 10) và `NhoBac` đúng lời anh |
| I3 | Lượt trò chuyện sang xong vẫn cần một `muc_viec` có bằng chứng và phiếu kiểm đạt do code chấm (GKT 937). Ghi được bằng kiểu hiện có: bằng chứng của mục là phieu_kiem, sản phẩm của phiếu là tin trả lời. Lát 3.1, 3.2 cần bài cho câu chào không có số nào |
| I4 | Với K1 và P1, P2 sửa xong thì không còn tên hay kiểu nào thiếu làm lát 1.3b phải dừng; với P3 tới P6 thì lát 1.4 cũng vậy. Các điểm P7 tới P12 không đụng kiểu, lát của nó tự quyết bằng bài |

### Việc kế

1. Sửa K1 trong `lam-lai\goc-ky-thuat.md`. Sửa xong là chép sang `D:\Zero\goc\` được, không cần lượt kiểm thứ tư cho điểm này.
2. P1, P2 (và tham số `viec` của P11 nếu muốn khỏi đổi chữ ký M1 về sau) trước phiên nối 1.3b. Phiên viết bài làm `sua-bo-bai-cua-a-2.md` (D2, M10, cách so đính kèm) cũng trước 1.3b.
3. P3 tới P6 trước lát 1.4. P7 ở 2.1, P10 ở 2.3, P8 ở 2.6, P9 ở 2.10, P11 ở 3.8, P12 ở 7.7.
4. Điều phối ghi hai dòng có hạn của M9 vào sổ tiến độ.

## Lượt ba, xác nhận

Soát riêng bảng "Bằng chứng của thẻ" (GKT 762 tới 780, bản 1428 dòng) và chỗ lệch về ba thẻ link chia sẻ, xuất bộ não, khoá AI ngoài. Đọc khối Kiểu và đoạn luật của M3 (GKT 680 tới 760), luật 2 của 6.0 (GKT 187), dòng bảng quyền TK 394, mục 8 của `sua-thiet-ke-3-chi-tiet.md`.

**Kết luận: chưa dùng được.** K1 đã đóng: mọi loại thẻ đều có dòng, thẻ cai_tien nhận phieu_loi, thẻ gõ mã luôn bắt buộc bằng chứng. Còn 3 CHẶN nhỏ, đều do chính bảng mới và chỗ lệch sinh ra, mỗi cái sửa bằng một hai dòng. 2 NÊN SỬA.

### Bảng: có thẻ nào yếu hơn trước không

Thẻ duyệt một lời gọi gửi, đăng, ghi, tiền, xoá (dòng 1) vẫn bắt buộc như cũ. nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le bắt buộc. moi_nguoi, hoi_lai của việc không sinh từ tin, bat_dau không phải lệnh rõ: được trống, không cái nào tự nó gửi gì ra ngoài, chấp nhận được. Hai chỗ yếu hơn trước:

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| X1 (CHẶN) | GKT 768, 757 | Dòng "duyet, không có `lan_goi`" chỉ nhận ra bằng một dấu: thiếu `lan_goi`. Bảng không buộc `viec` trống, `ai_khoi_y` là lenh_ro, hay `lam_gi` thuộc 19 tên của việc bấm trên màn hình. Câu "sinh ra ngoài mọi lượt chạy" hợp đồng không tự thấy được. Một thẻ sinh trong lượt model mà không gắn `lan_goi`, mang tu_nghi, có `lam_gi` là gui_tin, sẽ qua với bằng chứng trống. Trước K1 thẻ đó bị từ chối | Dòng này chỉ khớp khi đủ ba điều thấy ngay trên thẻ: `viec` trống, `ai_khoi_y` là lenh_ro, `lam_gi` thuộc 19 tên. Thiếu một điều thì theo dòng 1, bắt buộc |
| X2 (CHẶN) | GKT 767 | Dòng thẻ lặp đúng khuôn so `noi_dung`, `voi_ai`, không ô trống, không tiền, nhưng không nói gì về `dinh_kem`. Khuôn "gửi tệp báo cáo tuần vào nhóm" có mẫu chữ cố định mà tệp mỗi lần một khác: thẻ gửi một tệp mới ra ngoài với bằng chứng trống. Tệp không nằm trong mẫu đã duyệt | Thêm điều kiện: thẻ không có `dinh_kem`. Có tệp thì theo dòng 1 (lời gọi đã sinh ra tệp, hoặc chính tệp) |

### Chỗ lệch: ba thẻ có hậu quả ngoài mà bằng chứng trống

Theo TK 394, ba việc này anh và Quản lý ra lệnh rõ là làm ngay; thẻ chỉ sinh khi Thành viên bấm, gửi cho Quản lý. Trống bằng chứng tự nó không sai, vì thứ cần xem là chính yêu cầu. Nhưng ba điều anh đòi chưa đủ:

| Mã | Chỗ | Vấn đề | Sửa |
|---|---|---|---|
| X3 (CHẶN) | GKT 195, 687 tới 690, 757, 768; TK 197 | (a) Thẻ có cho xem, do code điền, nhưng kiểu thì chỉ có `lam_gi` và `voi_ai`. Tệp nào hay bộ não nào, cho ai, hạn bao lâu, phạm vi của khoá: chỉ nằm trong chữ của `noi_dung`, `hau_qua`, và không luật nào buộc phải nêu. (b) Thẻ không có `lan_goi` nên vân tay không gồm tham số nào: bấm xong, code không có giá trị có kiểu nào trên thẻ để chạy đúng thứ đã xem, trái "nội dung bấm có đúng nội dung sẽ chạy" của M3. Điều này đúng cho cả 19 việc bấm trên màn hình. (c) Link chia sẻ luôn có thứ để trỏ tới, là tệp hay ghi chú trong bộ não, mà con trỏ tep vẫn chỉ là "được nhận". (d) Người khởi xướng chỉ nằm ở dòng `vet` theo lời tả: `mo_the` không nhận người, thẻ không có ô nào ghi ai yêu cầu, M8 không buộc dòng vết đó, và `ai_bam` là chinh_ho thì không biết "họ" là ai khi `viec` trống | Thêm `yeu_cau?: ThamSo` vào `the`: code điền từ yêu cầu của màn hình, bắt buộc khi thẻ duyet không có `lan_goi`, nằm trong vân tay, bấm xong chạy đúng giá trị này. Ghi khoá bắt buộc cho ba việc: tao_link_chia_se (tệp, ai xem, hạn), cap_khoa_ai (tên AI, phạm vi, hạn), xuat_bo_nao (bộ não, nơi nhận). Riêng tao_link_chia_se: `bang_chung` bắt buộc, loại tep, trỏ đúng thứ được chia sẻ. Thêm `nguoi_yeu_cau?: ma[nguoi]`, bắt buộc khi `viec` trống, code điền từ `NguCanhNguoi` của phiên bấm, không bao giờ là zero |

### NÊN SỬA

| Mã | Hạn | Vấn đề |
|---|---|---|
| Y1 | lát 1.7 | Xoá hẳn và bỏ rác của người khác bấm trên trang Thùng rác: `lam_gi` là xoa_han, bo_thung_rac, không thuộc 19 tên và không có `lan_goi`, nên sau khi sửa X1 sẽ rơi về dòng 1. Dòng 1 đòi `lan_goi`. Nói rõ nút trên trang đi qua Cổng (có `lan_goi`, cần một việc) hay thêm hai tên vào nhóm bấm trên màn hình với bằng chứng tep bắt buộc |
| Y2 | lát 3.1, 7.18 | Không yếu hơn trước, nhưng vẫn chưa tạo được: thẻ duyet của việc tạo trên trang Việc, khuôn kiểu model_viet, lượt chưa đọc gì. Không có tin, lời gọi đã xong hay tệp nào. Quyết lời giao việc gõ ở trang Việc có ghi thành một `tin` loi_nguoi không; có thì thẻ này và dấu lenh_ro của việc đó đều có chỗ trỏ |

Sửa X1, X2, X3 xong thì chép sang `D:\Zero\goc\` được.

### Lượt ba, xác nhận lần hai

**Dùng được.** Đọc lại trọn M3 của bản 1446 dòng (GKT 679 tới 798) và dòng `the` của bảng vân tay (195). X1 đóng: `yeu_cau` là dấu dương do cửa web đặt, có nó thì buộc `loai` duyet, `viec` và `lan_goi` trống, lenh_ro, `lam_gi` thuộc `HANH_DONG_MAN_HINH` (19 tên, GKT 244, 1215); mọi thẻ duyet khác rơi về dòng bắt buộc (774, 783). X2 đóng: dòng khuôn cố định thêm "không có `dinh_kem`" (784). X3 đóng: `RaNgoai` có kiểu cho thứ gì, bộ não nào, cho ai, bao lâu (722 tới 730); `yeu_cau` nằm trọn trong vân tay và bấm xong chạy đúng nó; link chia sẻ buộc `bang_chung` loại tep bằng `ra_ngoai.tep` (786); người bấm ghi ở `yeu_cau.nguoi`, cũng là "họ" của chinh_ho.

Không thấy chỗ mới nào bị mở trong M3. Ba điều nhỏ, không cản việc chép: dòng 783 ghi "hai dòng dưới" trong khi có ba dòng duyet bên dưới, nên sửa chữ; `mo_the(yeu_cau: YeuCauThe)` và trường `the.yeu_cau` trùng tên, dễ nhầm khi viết code; lát 2.6 cần một bài quét code chứng chỉ đường máy chủ của trang web gọi `mo_the` có `yeu_cau`, vì điều này hợp đồng không tự thấy. Y1 (lát 1.7), Y2 (lát 3.1, 7.18) giữ nguyên.
