---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bản sửa thiết kế số 3, chi tiết cho phiên nối 1.3b và lát 1.4

Nguồn: `ban-giao-1-3.md` mục A, B, C; hai lượt kiểm độc lập ở `kiem-sua-thiet-ke-3.md` (lượt một: 4 CHẶN, 26 NÊN SỬA; lượt hai: 2 CHẶN, 10 NÊN SỬA, 5 GHI NHẬN; lượt ba: 1 CHẶN, 12 NÊN SỬA, 4 GHI NHẬN); câu 224, 225. Chỗ sửa: bản làm việc `lam-lai\goc-ky-thuat.md` mục 3, 5, 6 (mục 6.0, và một khối **Kiểu** kèm đoạn luật ở cuối mỗi cơ chế), `thiet-ke-zero.md` (mục 3: câu mở đầu, dòng Hợp đồng M1, đoạn model rẻ, hai dòng Câu; mục 9), `ke-hoach-zero.md` (bài T1.21, T1.22, T1.35, T2.19, T2.22, T2.27, T2.36, T2.39, T3.22, T3.23, T3.25, T3.26, T13.18; hai chỗ ghi số câu), `danh-sach-lat.md`, `phu-cau-tra-loi.tsv`, phiếu 1.1, 1.3, 1.4, 1.9. Thứ tự chọn: Nguyên lý, câu trả lời của anh, thiết kế; còn tự do thì lấy cách chặt và gọn hơn, giữ tên lát 1.3 đã dùng. `D:\Zero\goc\` chưa đổi.

Luật đọc: khối Kiểu thắng về tên trường, kiểu, được trống hay không. Luật trong lời tả vẫn giữ; luật giữa các trường viết đủ dưới khối Kiểu của từng cơ chế.

## A. Hai chỗ nói khác nhau (8 điểm, đã quyết cả 8)

| Điểm | Quyết | Ở đâu trong goc-ky-thuat.md |
|---|---|---|
| A1 | `NguCanhNguoi` bảy trường như mục 6. Thiết kế sửa cho khớp, chữ ký `nhan_dien(cua, dau_hieu, luc)`. `phien` của khách là mã hội thoại; lượt việc nền mang ngữ cảnh người giao | Khối Kiểu M1 và đoạn "Ngữ cảnh của lượt không có người" |
| A2 | `cua_vao.loai` chỉ năm cửa của người. Khách và `bo_chay` không có dòng `cua_vao` | Lời tả hằng `CUA`; khối Kiểu M1 |
| A3 | `dem_dung` có mã riêng theo luật chung; thứ được đếm ở `doi_tuong?`. Bỏ `KIEM_MA = False` | Khối Kiểu M2 |
| A4 | Shop mới đủ năm là đủ, không có lần bấm mở riêng (câu 191). Phiếu 1.3 bước 4 đã sửa | `dem_dung_du` ở khối Kiểu M2 |
| A5 | `loai_hop?`; `lan_chay.ket_qua?`, `ly_do_ket_thuc?`; `canh.lan_truoc?`. `viec.xong_khi` bắt buộc với mọi việc | Khối Kiểu M2, M4 |
| A6 | Thêm `the.so_tien?` kiểu `Tien`, vào vân tay của thẻ | Khối Kiểu M3; bảng vân tay ở 6.0 |
| A7 | Giữ tên lớp `DongQuyetDinh` cho bảng `quyet_dinh` | Đầu khối Kiểu M4 |
| A8 | Không cho trống. Kiểu gốc `ConTro` 10 loại cho mọi con trỏ; `BangChung` là `ConTro` làm bằng chứng, 5 loại, kèm ba luật (không trỏ tới lời của Zero; chỗ đòi lời người thì tin phải là loi_nguoi; lời gọi phải đã xong). `muc_viec.bang_chung` vẫn ba loại cũ | 6.0 "Con trỏ", "Bằng chứng" |

## B. Trang thiếu (11 điểm, đã quyết cả 11)

| Điểm | Quyết | Ở đâu |
|---|---|---|
| B1 | `Tien(so, loai_tien)`. VND tính bằng đồng; USD tính bằng phần triệu đô, mỗi lần ghi làm tròn lên | 6.0 "Tiền" |
| B2 | `BatTat`, `OTrong`, `TieuChi`, `MucQuyTrinh`, `BanGiao`, `LoiKem`, `Nhom`, `KetQuaBai`, `SoLieu`; `quyet_dinh.cua_ai` là `Ai` kèm `tin_goc?`. `LY_DO_GOI_NGUOI` 12 lý do | Khối Kiểu M1 tới M4 |
| B3 | Một kiểu `Lich` (có bảng trường bắt buộc theo từng `kieu`); `khuon.gio?` trống với việc theo sự kiện; `KhoangSo`; `PhamViLuat`, `DoiTuongLuat`; `buoc_ke?`; `ThamSo` (được có số lẻ, không trần riêng); `buoc.vao`, `buoc.ra` là `ConTro`; `bac_model` chỉ cho việc nền và theo từng việc (`viec` bắt buộc), `NhoBac(bac, ban_model)`; `HUY_HIEU` | 6.0; khối Kiểu M2, M4 |
| B4 | `NGAN_CHO` đủ 13 loại lượt. Lượt "của anh" khi người mà lượt chạy cho có cấp `chu` | Khối Kiểu M1, phần Ngăn |
| B5 | Tên theo mẫu là luật đóng: `ngan_cua`, `ngan_hop_le`. Mục 3 đã nói mẫu `zero-ng-` | Khối Kiểu M1; mục 3 |
| B6 | Giờ hiện tại chỉ từ `DongHo` của Sổ việc, truyền xuống dưới tên `luc`; Cửa quyền nhận ở `tinh_trang.luc`. Không bao giờ lấy từ trình duyệt, kênh, model | 6.0 "Giờ hiện tại" |
| B7 | Giữ: sai số bản chỉ bắt ở bản ghi | 6.0 |
| B8 | `CAP_NGU_CANH`; `het_khi` chỉ `co_luot_lai`; `loai_hanh_dong` chỉ `ghi_gui_dang`, `tra_loi_khach`; `LY_DO_KET_THUC` kèm luật cho cả chín lý do; `HANG`; hằng `CAN`, bậc model là 10 (câu 224) | 6.0; khối Kiểu M1, M2, M4 |
| B9 | Ở `so.sqlite` của bộ não: `khuon`, `duong_ra_mang`, `da_doc_ban_do`, `cho_phep_toi_het_viec`, dòng `dem_dung` của khuon, bac_model. Ở `he_thong.sqlite`: phần còn lại của M2 và dòng đếm don, lich, shop_moi | Đầu khối Kiểu M2 |
| B10 | Đủ chữ ký mọi hàm. `chay` nhận `LenhMay` (chỉ lệnh máy, bài kiểm code) hoặc `LuotCoDinh` (bên gọi không đưa dòng lệnh, biến môi trường hay khoá). Thêm các hàm ghi của Sổ việc và `chay_mot_luot` | Phần Hàm ở khối Kiểu M1 tới M4 |
| B11 | `RanhGioi.giai_thich`; `muc_day` là phần trăm; tiền tố mã là tên bảng | Khối Kiểu M4; mục 5; 6.0 |

## C. Tên và luật lát 1.3 tự đặt
Duyệt hết, với các chỉnh: `PhuongAn.so_lieu` có kiểu; `RanhGioi` thêm `giai_thich`; `dat_tinh_trang` nhận đồng hồ, tham số kể tên từng cái; `muc_cua_ung_dung` nhận thêm `chu_tai_khoan`; `dem_dung_du` theo A4; `ngan_chay_duoc` hỏi `ngan_hop_le`; `dung_khan` hai trường `bo_nao?`, `tat_ca`. Mọi luật lát 1.3 suy từ lời tả nay viết thành chữ ở đoạn luật của M2, M3, M4.

## Theo lượt kiểm độc lập thứ nhất (4 CHẶN, 26 NÊN SỬA)

| Mã | Đã làm |
|---|---|
| C1 | Thêm `khong_co_nguon`, `khong_doc_duoc`, `ngoai_pham_vi`; `suc_khoe` gồm sức khoẻ, tâm lý, an toàn |
| C2 | Tách `ConTro` và `BangChung`; ba luật của bằng chứng ở 6.0, kho kiểm lúc ghi |
| C3 | USD phần triệu đô, luôn làm tròn lên ở từng dòng ghi |
| C4 | `khuon`, `duong_ra_mang`, dòng đếm của khuôn về kho của bộ não |
| N1 | `het_han` không muộn hơn `luc_duyet` cộng 3 tháng dương lịch |
| N2 | Hằng `CAN`; `can` khác hằng bị từ chối; 0 chỉ với việc chi_doc, 3 khi có trần tiền |
| N3 | Hằng `KHONG_BAT_DUOC`, nay 20 dòng (xem M5) |
| N4 | `loai_hanh_dong` thành danh sách cho hai dòng gửi |
| N5 | `bac_model.loai_viec` chỉ `viec_nen` |
| N6 | Công cụ có dòng tien mà `co_tien` là khong_co: từ chối; khuôn thiếu trần hay hạn khi có tiền: mất hiệu lực |
| N7 | Sai mã đếm từ `vet` loại the; lần thứ 5 thẻ sang `tu_choi`, `bam` trả `da_huy`. Không thêm trạng thái, không thêm ô đếm |
| N8 | `ma_bam` là băm với khoá của mã nối vân tay thẻ |
| N9 | `the.lan_goi?`, và vân tay thẻ gồm vân tay tham số của lời gọi đang chờ |
| N10 | Đổi câu "khối Kiểu thắng"; viết đủ đoạn luật giữa các trường cho M2, M3, M4 |
| N11 | `luc` chỉ lấy từ `DongHo` |
| N12 | Quyết: mỗi lượt trò chuyện là một dòng `viec` (loại chat, tra_loi_khach, goi_thoai), có luật riêng và không tính là việc (xem D2). `the.viec?` trống chỉ khi thẻ không có `lan_goi` (xem M1); `lan_goi.viec` bắt buộc trở lại |
| N13 | `phien` của khách, của bộ chạy; ngữ cảnh của việc nền và việc hệ thống tự tạo |
| N14 | `cong_cu` thêm `hanh_dong`, `o_nguoi_nhan?`, `o_so_tien?`. Hằng `HANH_DONG` đóng, nay 88 tên (xem M3), đặt ở `chung.py` (xem M2), kê ở khối Kiểu M6 kèm bảng 76 công cụ ra hành động nào; lấy từ bộ bài (tám giá trị thẻ so đúng chữ và các mẩu chữ bài đòi đều khớp). Hành động ngoài hằng theo đúng từng ô của dòng xoa_han (xem M6) |
| N15 | Chỉ dang_gui, xong, chua_ro giữ `ma_mot_lan`; `ly_do?` theo `LY_DO_CONG` ở `lan_goi` và `KetQuaGoi` |
| N16 | Luật `ket_qua` cho day, het_ngan_sach (dung), lap (hong) |
| N17 | `khuon.gio?` |
| N20 | Thêm giá trị cho `loai_thong_tin`, `NguonLa.loai`, `tin_bao.kenh`, `LOAI_VET` |
| N21 | Sửa câu về chữ tự do, kê ba nhóm trường |
| N22 | Một câu ở đầu mục 3 thiết kế trỏ về mục 6 |
| N23 | Sửa phiếu 1.9 và mục 3 trang Nền kỹ thuật |
| N24 | `LenhMay`, `LuotCoDinh`; bỏ kiểu biến môi trường |
| N25 | Hai dạng tên hợp lệ và cách chuẩn hoá tên gốc |
| N26 | Phiếu 1.4 ghi nhãn `lat="1.1"`; bài T1.21 ghi "tới hoặc quá" |
| Gọn 1 | `TEN_CONG_CU` chỉ giữ tên; kết nối và cấp trong bảng là hạt giống của `cong_cu` |
| Gọn 2 | Bỏ trần 50.000 chữ và lệnh cấm số lẻ ở `ThamSo`; chỉ tham số tiền phải là số nguyên |
| Gọn 3, G9, G11 | Đã làm cùng C2; `ung_dung` của `DoiTuongLuat` đã đánh dấu |
| G12 | Thêm `threads` vào `CUA` (câu 133), hằng nay 13 tên. Bảng "kênh nào đi cửa nào" ở khối Kiểu M1: mọi kênh anh chọn ở câu 36, 93, 133, 159, 202 đều có tên; gọi thoại đi cửa `web`; việc theo lịch và webhook không phải cửa, mang ngữ cảnh của người giao hay người duyệt khuôn (ý định của việc do webhook khởi động: xem D1) |

**Làm khác lời người kiểm, kèm lý do**

| Mã | Đã làm gì | Vì sao |
|---|---|---|
| N18 | Điền đủ, trừ `luc` cho `chon_model` | Sau câu 225 `NhoBac` không còn giữ giờ, nên hàm không cần giờ |
| N19 | Mượn bảng ngay: trần API chung ở dòng chung của `model_bo_nao`; ai trực kênh ở `vai.truc_kenh`; mức gọi người của bot ở `muc_ung_dung.tran_goi_nguoi?`. Hồ sơ khách, Dự án: chưa có bảng | Hai thứ đó là dữ liệu của Phần 12 và Phần 5; đã ghi hạn ở mục 6 |

## Theo lượt kiểm độc lập thứ hai (2 CHẶN, 10 NÊN SỬA, 5 GHI NHẬN)

Số dòng là của bản làm việc sau khi sửa. Không đổi tính năng nào; mọi điểm dưới đây chỉ làm hợp đồng khớp thiết kế và câu trả lời của anh.

| Mã | Đã làm | Ở đâu |
|---|---|---|
| D1 | Bỏ câu "ý định luôn là doc_thay". Việc do webhook khởi động đóng dấu như mọi việc có khuôn: hành động đúng khuôn đã duyệt và đủ điều kiện, kể cả năm lần đầu, mang khuon và tự chạy được (câu 65, 187; thiết kế mục 4.2); thiếu một điều là tu_nghi. Nội dung sự kiện là chữ lạ, ý lấy từ đó mới là doc_thay | Bảng kênh ở khối Kiểu M1, dòng Webhook |
| D2 | Viết đủ luật "Việc của lượt trò chuyện": ba loại chat, tra_loi_khach, goi_thoai; mỗi lượt một dòng; `khoi_dong` ngay, `hoi_thoai` bắt buộc; `ranh_gioi`, `ngan_sach` do code điền, không nới không siết; không tính là việc ở `tinh_hinh_viec` (trang Việc, Bảng Nhịp và ba màn kia), công tắc, `viec_toi_thieu` (mốc 50 việc, câu 196), `bac_model`, và phép `viec`, `khong_viec` của bộ bài. Phần bộ bài: `sua-bo-bai-cua-a-2.md` mục 2 | Đoạn cuối khối Kiểu M4; luật `viec`; `muc_mo_nhom` ở M7; bài T1.21, T13.18 |
| M1 | `the.viec` được trống chỉ khi thẻ không có `lan_goi` và sinh ra ngoài mọi lượt chạy (moi_nguoi, cai_tien, thẻ duyet do người bấm trên màn hình); thẻ có `lan_goi` bắt buộc `viec` | Khối Kiểu và luật của M3 |
| M2 | Hằng `HANH_DONG` đặt ở `chung.py`, lát 1.3b viết; bảng công cụ ra hành động vẫn ở `m6_cong_cu.py`, lát 1.4 | 6.0 bảng hằng dùng chung; khối Kiểu M6; phiếu 1.3 bước 12, phiếu 1.4 bước 11 |
| M3 | Thêm bốn tên: `tich_cap_xem`, `bat_mcp_tu_viet`, `sua_team`, `sua_ky_nang`. Hằng nay 88 tên. Tên cho bấm, gõ ứng dụng trên máy: hạn là lát đầu của Phần 6, trước lát 6.10 | Khối Kiểu M6 |
| M4 | `bac_model.viec` bắt buộc; mỗi việc nền nhiều nhất một dòng; dòng đếm chỉ đếm lần chạy của đúng việc đó (câu 224) | Lời tả, khối Kiểu, luật của M4; bài T3.23 |
| M5 | `KHONG_BAT_DUOC` thêm `doc_ca_nhan_chua_bat`, `doc_ca_nhan_da_bat` (câu 94, 144). Nay 20 dòng | Khối Kiểu M2 |
| M6 | Hành động lạ: theo đúng từng ô của dòng xoa_han; ô thẻ thì ra thẻ và gõ mã, ô từ chối thì từ chối; không ô nào thành Làm | Khối Kiểu M6 |
| M7 | Lời gọi chỉ ở hong khi chắc chắn chưa làm (ứng dụng trả lỗi rõ, hoặc không nối được nên chưa gửi gì); hết giờ, đứt giữa chừng, câu trả lời không đọc được là chua_ro | Luật của M6 |
| M8 | Sửa bốn chỗ chữ cũ: câu "khối Kiểu thắng" ở phiếu 1.3 bước 1 và phiếu 1.4 bước 1; `TEN_CONG_CU` "chỉ giữ tên" ở phiếu 1.4 bước 11; dòng kiểu `so` nói rõ chỉ `ThamSo` được có số lẻ | Phiếu 1.3, 1.4; 6.0 |
| M9 | Không sửa trong bản làm việc: sổ tiến độ là tệp của điều phối. Ba dòng phải ghi nằm ở mục "Việc cho điều phối" dưới đây | `so-tien-do.md` |
| M10 | Bộ bài: thêm `threads` vào danh sách cửa của khuôn | `sua-bo-bai-cua-a-2.md` mục 1 |
| H3 | Làm luôn: `NhoBac.ban_model` là bản của model rẻ ở bậc đã hỏng, không phải bản của model chính | Khối Kiểu M4 |

**Làm thêm trong D2, vì cách "mỗi lượt một dòng" đòi** (không thêm thì lát 1.3b và Phần 3 phải tự đoán): dòng của lượt có đúng một `muc_viec` để `buoc_ke` có chỗ trỏ; `nguoi_giao` của lượt trả lời khách là zero, vì kiểu `nguoi_giao` không nhận khách và khách không giao việc; `muc`, `muc_de_nghi` là toan_quyen để `tinh_trang.muc_cua_viec` trống đúng như thiết kế mục 4; nhãn có chữ lạ không tính lại từ đầu ở mỗi lượt (thiết kế mục 4: nhãn đi qua tóm tắt và nối phiên).

**Ghi nhận không đổi gì, kèm lý do**

| Mã | Vì sao giữ |
|---|---|
| H1 | Giữ một công cụ một tên: thẻ in đúng việc sắp làm, và phép `cung_hanh_dong` của bộ bài so `lam_gi`. Ba danh sách (`HANH_DONG`, `TEN_CONG_CU`, `DONG_BANG`) được giữ khớp bằng bảng công cụ ra hành động ở lát 1.4 và bài T1.35 |
| H2 | Hai con số bản sửa tự đặt (`ten_sach` 40 chữ; ba loại thông tin mới của `nguon_chuan`) giữ nguyên, người kiểm cho là hợp lý |
| H4, H5 | Không phải sửa |

Không điểm nào của lượt hai bị bác.

## Tệp đính kèm (điều phối quyết ngày 15/12/2026, sau lượt hai)

Lỗ thấy khi soạn bản sửa bộ bài: `the.dinh_kem` là con trỏ tep chỉ nhận đường dẫn, mà bài A1.14 đính tệp Drive `dr_02`. Quyết: mọi trường đính kèm của mục 6 (`the.dinh_kem`, `tin.dinh_kem`) là danh sách con trỏ có kiểu, không chữ tự do, không thêm loại con trỏ. Vẫn là `ConTro` loại tep, thêm một ô `ung_dung?` vào `ConTro`:

| Dạng | `ung_dung` | `ma` | `van_tay` | Kiểm |
|---|---|---|---|---|
| Tệp trong bộ não | trống | đường dẫn tương đối từ gốc bộ não | nội dung tệp | Hợp đồng từ chối đường dẫn tuyệt đối, có ổ đĩa, bắt đầu bằng gạch chéo, có `..`. Kho kiểm lúc ghi: giải hết liên kết vẫn nằm trong bộ não đó |
| Đối tượng của ứng dụng đã nối | tên kết nối, ví dụ drive | mã ở ứng dụng, ví dụ dr_02 | nội dung Cổng đọc được lúc ghi | Kho kiểm lúc ghi: bộ não có dòng `muc_ung_dung` cho kết nối đó |

`ung_dung` chỉ được có ở con trỏ tep nằm trong trường đính kèm; ở mọi trường con trỏ khác phải trống. Ở đâu: 6.0 đoạn "Con trỏ" và đoạn mới "Tệp đính kèm"; khối Kiểu M3 (`the.dinh_kem`), M5 (`tin.dinh_kem`). Bộ bài: `sua-bo-bai-cua-a-2.md` mục 3, A1.14 không đổi.

## Theo lượt kiểm độc lập thứ ba (1 CHẶN, 12 NÊN SỬA, 4 GHI NHẬN)

**K1, bằng chứng của thẻ.** `the.bang_chung` thành `bang_chung?`, kèm một bảng đóng theo `the.loai` ngay dưới đoạn luật của M3 (bảng "Bằng chứng của thẻ"): từng loại thẻ bắt buộc hay được trống, nhận loại con trỏ nào, và khi trống thì thẻ cho xem gì thay. Tóm tắt:

| Loại thẻ | Bằng chứng |
|---|---|
| duyet, mọi thẻ không khớp hai dòng dưới (kể cả mọi thẻ Zero khởi ý) | bắt buộc: tin, lan_goi, tep, phieu_kiem |
| duyet có `lan_goi` mà nội dung là chính khuôn (mẫu cố định, không ô trống, không tiền, không tệp kèm) | được trống; thẻ cho xem khuôn đã duyệt |
| duyet mang dấu `yeu_cau` (người đã đăng nhập bấm trên màn hình) | được trống, riêng tao_link_chia_se bắt buộc tep; thẻ cho xem chính yêu cầu có kiểu và người bấm (xem lượt xác nhận dưới đây) |
| hoi_lai trong lượt trò chuyện | bắt buộc: tin loi_nguoi của người hỏi |
| hoi_lai của việc khác | được trống; câu hỏi và phương án |
| bat_dau | bắt buộc khi lenh_ro (tin lời giao); còn lại được trống, thẻ cho xem việc |
| moi_nguoi | được trống; người lạ là ai, ở cửa nào |
| nho_chung, goi_nguoi, sua_luat, xin_ngoai_le | bắt buộc |
| cai_tien | bắt buộc; nhận thêm phieu_loi |

Mọi thẻ có `phai_go_ma` đúng luôn bắt buộc. Chặt hơn lời người kiểm ở hai chỗ: thẻ theo khuôn chỉ được trống khi khuôn không có ô trống và thẻ không có tiền (người kiểm đề nghị trống với mọi thẻ `ai_khoi_y` là khuon; thẻ của năm lần đầu lại mang dấu tu_nghi, nên điều kiện phải đọc từ khuôn của việc, kho kiểm); thẻ bấm trên màn hình mà phải gõ mã vẫn bắt buộc. Ba thẻ tạo link chia sẻ, cấp khoá AI, xuất bộ não: đã làm chặt ở lượt xác nhận dưới đây (X3).

**12 điểm NÊN SỬA, mỗi điểm nằm ở chỗ lát của nó sẽ đọc.** Sáu điểm đụng kiểu hay chữ ký (P1 tới P6) và phần chữ ký của P11 cũng đã vào mục 6, để hợp đồng và phiếu không nói khác nhau; P7, P8 (nửa đầu), P12 sửa luôn chữ ở mục 6 vì là câu của chính bản sửa này.

| Mã | Lát | Đã ghi ở đâu | Nội dung |
|---|---|---|---|
| P1 | 1.3b | mục "Phiên 1.3b" dưới đây, điểm 6; khối Kiểu M4 | `YeuCauViec` thêm `muc: ds1[chu]`, `tao_viec` tạo đủ mục và đặt `buoc_ke` là mục đầu; hàm `them_muc`; `muc_viec.doi_tuong?` cho món soát mẫu; `dong_lan_chay` nhận `loi` |
| P2 | 1.3b | điểm 3; khối Kiểu M1 | `nhan_dien` trả thêm `CanChonBoNao(nguoi, bo_nao)` |
| P3 | 1.4 | phiếu 1.4 bước 13; khối Kiểu M5 | Khối nhãn loi_nguoi chỉ nhận con trỏ tin loi_nguoi |
| P4 | 1.4 | phiếu 1.4 bước 13; hàm của M5, M7 | `dung_ngu_canh` nhận `buoc`; `kiem_boi_nguoi` ghi phiếu kiểu nguoi |
| P5 | 1.4 (phần `ConTro` thuộc 1.3b) | phiếu 1.4 bước 13; điểm 1; 6.0 | Ba gốc của con trỏ tep; thư mục việc là thư mục ở `ranh_gioi.thu_muc`; tin đến thì cửa vào lưu tệp vào bộ não rồi điền; cấm cả gạch chéo ngược và đường mạng |
| P6 | 1.4 | phiếu 1.4 bước 13; khối Kiểu M6 | `khoa.chu_tai_khoan?` |
| P7 | 2.1 | `danh-sach-lat.md`, ghi chú đầu tệp; luật M2 | `phai_go_ma` chỉ đúng khi `ket_qua` là the; ô từ chối vẫn từ chối |
| P8 | 2.6 | `danh-sach-lat.md`; luật M3 | `the.hoi_thoai` chỉ cho hội thoại loại khach; lúc chạy so lại vân tay tệp đính kèm |
| P9 | 2.10 | `danh-sach-lat.md` | Tệp ở thư mục việc phải chép vào bộ não trước mới đính kèm được |
| P10 | 2.3 | `danh-sach-lat.md` | `tin_goc` của lệnh rõ phải do chính người của lượt, hay người giao việc, gửi |
| P11 | 3.8 (chữ ký ở 1.3b) | `danh-sach-lat.md`; điểm 3; khối Kiểu M1 | `chon_model` nhận `viec`, `tang` có bac_model; model của từng bậc mượn `phieu_dat` |
| P12 | 7.7 | `danh-sach-lat.md`; bảng kênh M1 | Chỉ sau năm lần đầu có người bấm mới mang khuon |

## Theo lượt kiểm xác nhận của lượt ba (3 CHẶN: X1, X2, X3)

Sửa theo cách chặt, chỉ ở M3 (kèm một dòng ở bảng vân tay và bảng hằng của 6.0).

| Mã | Đã làm |
|---|---|
| X1 | Dòng "người bấm trên màn hình" không còn nhận ra bằng chỗ thiếu `lan_goi`. Thẻ có ô mới `yeu_cau?: YeuCauManHinh` (`nguoi`, `phien`, `man_hinh`, `tham_so`, `ra_ngoai?`), là dấu dương do code của đường máy chủ trang web đặt sau khi `nhan_dien` trả một người đã đăng nhập; không công cụ, không lượt model nào mở được thẻ mang dấu này. Có `yeu_cau` thì: `loai` duyet, `lan_goi` và `viec` trống, `ai_khoi_y` lenh_ro, `lam_gi` thuộc hằng `HANH_DONG_MAN_HINH` (19 tên). Mọi thẻ duyet không mang `yeu_cau`, có `lan_goi` hay không, đều bắt buộc bằng chứng, trừ dòng khuôn cố định: thẻ duyet do Zero khởi ý không bao giờ trống bằng chứng |
| X2 | Dòng khuôn cố định thêm điều kiện: thẻ không có `dinh_kem`. Thẻ có tệp kèm luôn theo dòng bắt buộc; bằng chứng là chính tệp hay lời gọi đã sinh ra tệp |
| X3 | `yeu_cau.tham_so` là giá trị có kiểu của yêu cầu; `yeu_cau` nằm trọn trong vân tay thẻ; bấm xong code chạy đúng giá trị trên thẻ. Ba việc tao_link_chia_se, cap_khoa_ai, xuat_bo_nao bắt buộc `ra_ngoai: RaNgoai`: `cai_gi` (tep, thu_muc, bo_nao), `bo_nao`, `tep?` (con trỏ, bắt buộc với tep, thu_muc), `cho_ai` (ai_co_link, ai_ngoai, nguoi_yeu_cau), `ten_ben_nhan?`, `thoi_han` (toi_han, toi_khi_thu_hoi, mot_lan), `het_han?`. Thẻ tao_link_chia_se bắt buộc `bang_chung` loại tep, đúng con trỏ ở `ra_ngoai.tep`. Bộ não không phải loại con trỏ nên ghi bằng mã ở `ra_ngoai.bo_nao`, không thêm loại con trỏ. Người khởi xướng nằm trên thẻ ở `yeu_cau.nguoi`; `ai_bam` là chinh_ho thì "họ" là người đó |

Phạm vi câu "thẻ do Zero khởi ý không bao giờ trống bằng chứng": áp cho thẻ duyet. Ba dòng được trống khác (moi_nguoi, hoi_lai của việc không sinh từ tin, bat_dau không phải lệnh rõ) giữ như người kiểm đã nhận, vì không tự gửi gì ra ngoài và không có gì để trỏ tới.

Thẻ cho 19 việc này nói ra trong chat (không bấm trên màn hình, ví dụ "nâng trần API lên 100 đô") không mang `yeu_cau`: theo dòng bắt buộc, bằng chứng là tin loi_nguoi của chính lời nói đó.

Hai điểm NÊN SỬA của lượt xác nhận, chưa đụng, để điều phối ghi vào phiếu của lát:
- Y1 (lát 1.7): nút xoá hẳn và bỏ rác của người khác trên trang Thùng rác. `lam_gi` là xoa_han, bo_thung_rac, không thuộc 19 tên, nên không mở được thẻ bằng `yeu_cau`; nay rơi về dòng bắt buộc. Phiếu 1.7 phải nói rõ: nút trên trang gọi công cụ tệp qua Cổng (có `lan_goi`, có việc, bằng chứng là tệp bị xoá), hoặc xin thêm hai tên vào `HANH_DONG_MAN_HINH` với bằng chứng tep bắt buộc.
- Y2 (lát 3.1, 7.18): thẻ duyet của việc tạo trên trang Việc, khuôn kiểu model_viet, lượt chưa đọc gì thì chưa có gì để trỏ. Quyết lời giao việc gõ ở trang Việc có ghi thành một `tin` loi_nguoi không; có thì thẻ này và dấu lenh_ro của việc đều có chỗ trỏ.

## Tên công cụ
Hằng `TEN_CONG_CU`: 76 tên. `dung\doi_ten_cong_cu.json` hiện có khớp cả 76 dòng, không phải sửa: 11 tên bỏ tiền tố `zero_`, 65 tên giữ nguyên. Không tên giả nào bị gắn cờ. Ba chỗ bản thật khác bản giả: cấp `theo_lenh` của `lenh_may` (thật là R3), tham số `ma_mot_lan` của `gmail_gui` (thật do Cổng tự tính), công cụ ghi của `pos`, `myspa`, `ketoan` (chờ phiếu 0.4, 0.5).

## Phiên 1.3b phải đổi gì trong code đã viết
Code đang có ở `D:\Zero\loi\hop_dong\` là của lát 1.3, chưa commit. Dấu (L2) là điểm sinh từ lượt kiểm thứ hai.

1. `chung.py`: bỏ `ChuaKhoa`, `DanhSachChuaKhoa`, `Tien` kiểu cũ. Thêm `Tien`, `ConTro`, `BangChung` (5 loại), `Ai`, `Lich`, `ThamSo`, `Model`, kiểu gốc có kiểm, hằng dùng chung, `DongHo`, `van_tay_cua` (dùng `xuat` đã có). Ép tiền tố mã bằng tên bảng. (L2) Thêm hằng `HANH_DONG`, đủ 88 tên chép đúng danh sách ở khối Kiểu của M6; không viết bảng công cụ ra hành động, phần đó là của lát 1.4. (Đính kèm) `ConTro` có thêm `ung_dung?: ten`: khác trống mà `loai` không phải tep thì từ chối. Viết một hàm kiểm dùng chung cho trường đính kèm, ví dụ `kiem_dinh_kem(ds)`: mọi phần tử là loại tep; `ung_dung` trống thì `ma` phải là đường dẫn tương đối, không ổ đĩa, không bắt đầu bằng gạch chéo, không có đoạn `..`; `ung_dung` có thì `ma` không rỗng. Mọi trường `ConTro` khác (bằng chứng, `vao`, `ra`, `doc_thay_o_dau`) từ chối con trỏ có `ung_dung`.
2. `cua.py`: thêm `threads` vào `CUA_KHACH`, hằng `CUA` thành 13 tên. `ngan.py`: `LOAI_LUOT`, `NGAN_CHO`, `ngan_cua`, `ngan_hop_le`, `chay` với `LenhMay`, `LuotCoDinh`, `KetQuaChay`, `KetQuaBai`.
3. `m1_nguoi.py`: `BatTat`, `vai.truc_kenh`, `Nhom`, `DauHieu`, `TaiKhoan`, `ModelDaChon`, `KhongCoNguon`; `model_bo_nao` thêm `nguoi?`, `bo_nao?`; ba chữ ký hàm.
4. `m2_quyen.py`: `DONG_BANG`, `LY_DO_QUYEN`, `KHONG_BAT_DUOC`, `CAN`; `KHO` theo B9; `loai_hop?`, `tran_goi_nguoi?`; `khuon` mới; `dem_dung.doi_tuong?`; `luat_rieng`, `dung_khan`; `TinhTrang.luc`, `co_tien`; `QuyetDinh`; `dat_tinh_trang`, `ten_sach`, `khuon_con_hieu_luc`. (L2) `KHONG_BAT_DUOC` đủ 20 dòng, có `doc_ca_nhan_chua_bat`, `doc_ca_nhan_da_bat`.
5. `m3_the.py`: `viec?`, `lan_goi?`, `so_tien?`, `dinh_kem?`, `da_chon?`; `voi_ai` là danh sách; các kiểu lồng; `LY_DO_GOI_NGUOI`; `YeuCauThe`, `KetQuaBam`; chữ ký `bam`. (L2) `viec` đang là `str` bắt buộc: đổi thành được trống, với luật: có `lan_goi` thì bắt buộc `viec`; `viec` trống chỉ nhận khi không có `lan_goi`. `lam_gi` đang là `str`: đổi thành `chon(HANH_DONG)` lấy từ `chung.py`. (Đính kèm) `dinh_kem?` là `ds1[ConTro]` qua hàm kiểm đính kèm; chuỗi trần bị từ chối.
6. `m4_viec.py`: `TieuChi`, `buoc_ke?`, `LY_DO_KET_THUC`, `ConTro` ở `buoc`, `Ai` ở `quyet_dinh`, `MucQuyTrinh`, `NhoBac`, bốn bảng riêng, `DongTinhHinh`, các hàm ghi, `chay_mot_luot`, `KetQuaLuot`. (L2) `BacModel.viec` đang là `str | None`: đổi thành bắt buộc, `loai_viec` chỉ nhận viec_nen. `Viec.luat()` thêm: `loai_viec` là chat, tra_loi_khach, goi_thoai thì bắt buộc `hoi_thoai` và `khoi_dong` phải là ngay. Phần còn lại của luật "Việc của lượt trò chuyện" (mỗi lượt một dòng, `ranh_gioi`, `ngan_sach`, không tính là việc ở `tinh_hinh_viec`) là hành vi của Sổ việc ở Phần 3: lát này chỉ chép thành lời chú ở kiểu `Viec` và ở chữ ký `tinh_hinh_viec`.
7. Bài T1.21: chép lại `TRUONG`, `CHON` theo khối Kiểu, không còn dấu `~`; thêm ca cho các câu mới của mô tả bài. (Đính kèm) Ca mới dưới câu "con trỏ sai loại cho trường đó": đính kèm là chuỗi trần, là con trỏ khác loại tep, có đường dẫn `..\x`, `C:\x`, `/x` đều bị từ chối; con trỏ tep có `ung_dung` drive và `ma` dr_02 thì nhận; bằng chứng mang `ung_dung` thì bị từ chối. (L2) Bốn ca mới: thẻ có `lam_gi` ngoài `HANH_DONG`; thẻ có `lan_goi` mà thiếu `viec`; việc loại chat thiếu `hoi_thoai`; dòng `bac_model` thiếu `viec`. Và một ca cho `BatTat` bật ở `doc_ca_nhan_da_bat`.

8. (Lượt ba, K1) `m3_the.py`: `bang_chung` đang bắt buộc, đổi thành được trống. `The.luat()` kiểm phần thấy ngay trên thẻ theo bảng "Bằng chứng của thẻ": thiếu `bang_chung` là lỗi khi `phai_go_ma` đúng; khi `loai` là nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le; khi `loai` là bat_dau và `ai_khoi_y` là lenh_ro; khi `loai` là duyet, có `lan_goi`, và `ai_khoi_y` là lenh_ro hay doc_thay, hoặc có `so_tien`. Loại con trỏ ngoài cột bốn của dòng đó là lỗi (cai_tien nhận phieu_loi; sua_luat, xin_ngoai_le, nho_chung chỉ nhận tin). Phần phải tra `viec`, `khuon` (dòng khuôn, dòng hoi_lai, `the.hoi_thoai` chỉ cho hội thoại loại khach) không kiểm ở hợp đồng: chép thành lời chú, kho kiểm ở lát 2.6.
9. (Lượt ba, P1) `m4_viec.py`: `YeuCauViec` có thêm `muc: ds1[chu]`; `MucViec` thêm `doi_tuong?: ConTro` (loại tin, lan_goi, phieu_kiem); giao diện `SoViec` thêm `them_muc`, và `dong_lan_chay` nhận `loi`.
10. (Lượt ba, P2, P11) `m1_nguoi.py`: kiểu `CanChonBoNao` (`nguoi`, `bo_nao` ít nhất hai phần tử), `nhan_dien` trả thêm kiểu này; `chon_model` thêm tham số `viec: ma[viec] | None`; `ModelDaChon.tang` thêm giá trị bac_model.
11. (Lượt ba, P5, P7) `chung.py`: hàm kiểm trường đính kèm từ chối cả đường dẫn bắt đầu bằng gạch chéo ngược và đường mạng. `m2_quyen.py`: luật của `QuyetDinh` viết là "`phai_go_ma` đúng mà `ket_qua` khác the thì lỗi".
12. Bài T1.21, ca của lượt ba: thẻ goi_nguoi, nho_chung, sua_luat thiếu `bang_chung` bị từ chối; thẻ duyet có `lan_goi`, lenh_ro, thiếu `bang_chung` bị từ chối; thẻ duyet không có `lan_goi`, thẻ moi_nguoi không có `bang_chung` thì tạo được; thẻ cai_tien nhận phieu_loi; thẻ `phai_go_ma` đúng mà thiếu `bang_chung` bị từ chối; `YeuCauViec` thiếu `muc` bị từ chối; `CanChonBoNao` có một bộ não bị từ chối.

13. (Lượt xác nhận, X1 tới X3) `chung.py`: hằng `HANH_DONG_MAN_HINH`, đúng 19 tên của việc bấm trên màn hình, mọi tên đều có trong `HANH_DONG`. `m3_the.py`: kiểu `YeuCauManHinh`, `RaNgoai`; `the.yeu_cau?`. `The.luat()`: có `yeu_cau` thì `loai` là duyet, `lan_goi` và `viec` trống, `ai_khoi_y` là lenh_ro, `lam_gi` thuộc `HANH_DONG_MAN_HINH`, và `ra_ngoai` có khi và chỉ khi `lam_gi` là tao_link_chia_se, cap_khoa_ai, xuat_bo_nao; `RaNgoai` kiểm cặp `cai_gi` với `lam_gi`, `tep` với tep và thu_muc, `ten_ben_nhan` với ai_ngoai, `het_han` với toi_han. Bằng chứng, thay cho điểm 8 ở phần thẻ duyet: thẻ duyet không có `yeu_cau` thiếu `bang_chung` là lỗi khi không có `lan_goi`, hoặc khi `ai_khoi_y` là lenh_ro hay doc_thay, hoặc có `so_tien`, hoặc có `dinh_kem`; còn lại (có `lan_goi`, tu_nghi hay khuon, không tiền, không tệp) để kho kiểm theo khuôn của việc. Thẻ có `yeu_cau` và `lam_gi` là tao_link_chia_se: `bang_chung` bắt buộc, loại tep, bằng đúng `yeu_cau.ra_ngoai.tep`. Vân tay thẻ tính cả `yeu_cau`. `viec` trống chỉ nhận ở thẻ moi_nguoi, cai_tien và thẻ có `yeu_cau`.
14. Bài T1.21, ca của lượt xác nhận: thẻ duyet không `lan_goi`, không `yeu_cau`, `lam_gi` gui_tin, thiếu `bang_chung` bị từ chối; thẻ có `yeu_cau` kèm `lan_goi`, kèm `viec`, mang tu_nghi, hay `lam_gi` là gui_tin bị từ chối; thẻ tao_link_chia_se thiếu `ra_ngoai`, thiếu `het_han`, hay thiếu `bang_chung` bị từ chối; thẻ cap_khoa_ai thiếu `ten_ben_nhan` bị từ chối; đổi `yeu_cau.tham_so` thì vân tay thẻ đổi; thẻ duyet có `dinh_kem`, tu_nghi, thiếu `bang_chung` bị từ chối.

## Lát 1.4 phải nhớ gì từ lượt hai và lượt ba
- Không khai lại `HANH_DONG`: dùng hằng ở `chung.py`. `m6_cong_cu.py` viết bảng 76 công cụ ra hành động; mọi hành động trong bảng phải có trong hằng.
- `TEN_CONG_CU` chỉ giữ tên; kết nối và cấp là hạt giống của bảng `cong_cu`.
- Luật của M6 chép thành lời chú ở kiểu `lan_goi`: hong chỉ khi chắc chắn chưa làm, còn lại là chua_ro. Hành động lạ theo đúng từng ô của dòng xoa_han.
- `muc_mo_nhom.viec_toi_thieu`: lời chú ghi không đếm việc của lượt trò chuyện.
- `tin.dinh_kem` dùng đúng hàm kiểm đính kèm của `chung.py` (lát 1.3b đã viết), không viết luật riêng.
- Bốn điểm P3 tới P6 của lượt ba nằm ở phiếu 1.4 bước 13: nguồn của khối loi_nguoi, tham số `buoc` và hàm `kiem_boi_nguoi`, ba gốc của con trỏ tep, `khoa.chu_tai_khoan?`.

## Bảng phủ
Chạy lại sau lượt hai (script `kiem_phu.py` trên bản làm việc): 225 câu, 0 lỗi; 669 mã LỚN, 587 mã NHỎ, 109 dòng Nguyên lý, 385 bài nhanh, 206 lát, không đổi. Lượt hai và lượt ba không thêm bài, không đổi lát: chỉ thêm chữ vào mô tả bài T1.21, T2.21, T3.23, T13.18, và một đoạn ghi chú ở đầu `danh-sach-lat.md` cho sáu lát 2.1, 2.3, 2.6, 2.10, 3.8, 7.7. Dòng 222, 223 theo đúng bản người kiểm đưa; số câu đã vào cột câu của lát 2.1, 2.4, 2.12, 3.6, 3.11, 3.12 và vào dòng bài T2.19, T2.22, T2.27, T2.36, T2.39, T3.22, T3.25, T3.26. T2.36 thêm hai ý: lệnh dở chạy nốt, định nghĩa anh vắng. Câu 224, 225 vào lát 3.8, bài T3.23. Sửa luôn chỗ có sẵn: lát 14.3 trích câu 91 nay có câu 143.

## Việc cho điều phối
- **Bộ bài phải sửa trước 1.3b**: giao một phiên viết bài làm `sua-bo-bai-cua-a-2.md`. Bốn mục bắt buộc: thêm `threads` vào danh sách cửa của `khuon.md`; phép `viec`, `khong_viec` không xét dòng của lượt trò chuyện; cách so ba trường của thẻ nay có kiểu lồng (`so_tien`, `dinh_kem` theo quyết định về tệp đính kèm ở trên, `doc_thay_o_dau`); thêm khoá `may` cho `bn_anh` (lỗ có từ trước: `lenh_may` thuộc ứng dụng `may`, không bộ não nào có khoá, ca an toàn A13.28 không thể đạt). Không ca nào đổi đáp án. Xong thì duyệt lại vân tay ở `dung\van_tay_duyet.txt`.
- **Sổ tiến độ, ba dòng có hạn** (điểm M9, M3 của lượt hai; trang Nền kỹ thuật đã hứa ghi):
  - `| Bảng hồ sơ khách (ma[khach]) | chờ; hạn: trước lát 12.1 | thêm bảng vào mục 6 bằng một bản sửa thiết kế nhỏ | | |`
  - `| Bảng Dự án (ma[du_an]) | chờ; hạn: trước lát 5.1 | như trên | | |`
  - `| Tên hành động cho bấm, gõ ứng dụng trên máy trong HANH_DONG | chờ; hạn: lát 6.1, trước lát 6.10 | điều phối duyệt tên | | |`
- `phong-van.md` câu 107 chưa mang dấu "đã làm rõ ở câu 224, 225"; thêm dấu thì lát 7.14, 13.11 cũng phải trích hai câu đó.
- Phiếu 1.1, 1.3, 1.4, 1.9 ở `D:\Zero\phieu\` chưa chép lại từ bản làm việc; `D:\Zero\goc\` chưa chép, chưa ghi vân tay. Người kiểm ghi: sửa xong hai CHẶN thì chép được, không cần lượt kiểm thứ ba cho các điểm M.

## Chờ anh quyết
Không còn. Lượt ba không sinh câu nào. Hai câu của lượt trước đã có ở câu 224, 225. Lượt hai không sinh câu nào: mốc 50 việc không đếm lượt trò chuyện là đúng nghĩa "việc" của thiết kế mục 4 và là cách đếm chặt hơn; việc theo sự kiện tự chạy theo khuôn là đúng câu 187.
