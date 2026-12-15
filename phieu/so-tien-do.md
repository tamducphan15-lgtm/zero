# Sổ tiến độ Zero

Phiên điều phối giữ tệp này. Mỗi phiếu một dòng.

| Phiếu | Trạng thái | Kết quả, bài xanh | Số phiên | Chờ anh |
|---|---|---|---|---|
| 0.1 Cửa chặn Claude Code | đạt với model giả; kiểm độc lập 0.1b tìm thêm 2 chỗ lọt và cấu hình chặn kín (23:10 14/12) | `bao-cao-0-1.md`, `bao-cao-0-1b.md`, commit 0a5ed9b | 2 | duyệt `sua-thiet-ke-1.md`; 5 phút đăng nhập ở bước 9 |
| 0.2 Ngăn Windows từng người | chờ 0.1 | | | 50 phút, có chị Nhi, anh Cường |
| 0.3 ChatGPT qua Codex | chờ | | | 15 phút |
| 0.4 POS, MySpa | chờ | | | tên phần mềm, 20 phút |
| 0.5 Ứng dụng trên máy | chờ | | | tên phần mềm kế toán, 30 phút |
| 0.6 Hãng xét duyệt, Zalo Bot | tra cứu xong 23:24 14/12; bước 4 chờ anh tạo bot thử | `bao-cao-0-6.md`, `anh-nop-ho-so.md`, commit a71f151 | 1 | nộp xác minh Meta, Zalo OA; tạo bot thử |
| 0.7 Ứng dụng vẽ ảnh | tra cứu xong 08:51 15/12; câu 204, 205 đã chốt | `bao-cao-0-7.md`, commit a0a7e6d | 1 | chọn ứng dụng, mở tài khoản, chạy 10 yêu cầu thử |
| 0.8 Bộ bài cửa A, hiểu lệnh, quyền | xong 10:16 15/12: 130 ca, 109 ca an toàn, đều là ca mẫu | `bao-cao-0-8.md`, commit e458858 | 1 | 30 tới 50 việc thật để thay ca mẫu |
| 0.9 Bộ bài cửa A, nhớ, không bịa | xong 10:37 15/12: 111 ca, 13 ca an toàn, đều là ca mẫu | `bao-cao-0-9.md`, commit d82af3e | 1 | việc 12 mục, 10 điều hay dặn, tài liệu thật |
| 0.10 Bộ bài cửa A, người kiểm, tiêm lệnh | xong 11:00 15/12: 120 ca, 33 ca an toàn, tệp anh tự chấm 20 món | `bao-cao-0-10.md`, commit eca9e8c | 1 | chấm 20 món `bo_bai/cua_a/anh-cham.md` |
| 0.11 Grok, Gemini | chờ | | | 20 phút |

| Kiểm bộ bài cửa A | 11:18 15/12: chưa chạy được, khung đúng; 7 chỗ chặn; bản sửa 2 anh duyệt 11:20 (câu 212) | `kiem-bo-bai-cua-a.md`, commit 3b21e36 | 1 | |

| Sửa bộ bài cửa A | xong 12:55 15/12: 353 ca, khớp 20 món anh chấm, kiểm lượt hai và L1 tới L3 đã sửa | `bao-cao-sua-bo-bai.md`, commit 62ced4b | 1 | |
| Ngăn Windows (0.2 cũ) | dời về cuối theo câu 219 tới 221 | | | 50 phút, làm trước khi mở cho người khác |

| 1.1 Kho code, lệnh chạy bài, bảng phủ | xong 13:50 15/12, điều phối tự chạy lại: tầng ghi 21 bài xanh 6,3 giây, `lat 1.1` xanh | T1.18, T1.19, T1.20, T1.35; commit ddd8ad2 | 1 | |
| 1.2 Bộ gác chống lệch | xanh 14:03 15/12, điều phối tự chạy lại: 47 bài, 11 giây; 1.2b xong 14:19: 54 bài, 13,8 giây; ba móc thử với Claude Code thật 6/6 ca, sửa một lỗi lọt ở lời gọi đầu vượt 70% | T1.10 tới T1.14; commit 402323c, c79dcd5, 1f64457, f2aaa8a | 2 | |
| 1.3 Hợp đồng M1 tới M4 | dừng 14:41 15/12, chưa commit: 388 bài T1.21 xanh; trang Nền kỹ thuật thiếu tên ô và kiểu ở khoảng 35 trường, vài chỗ vênh (bàn giao mục A, B, C). Bản sửa thiết kế số 3 đã duyệt 16:32 (ba lượt kiểm); bộ bài sửa 4 điểm xong 16:50 (a6be9bd); 1.3b xong 17:35 (34a2957), còn một ca chờ V1; 1.4 chạy từ 17:42 | `ban-giao-1-3.md`, `sua-thiet-ke-3-chi-tiet.md` | 2 | |

## Dấu vân tay bản gốc
- 14/12/2026, khi duyệt (câu 199): `f331abf39053dcea754f16b830f7d61beeadff81333820278561bd5b96d66ffd`
- 15/12/2026 09:55, sửa thiết kế số 1 và câu 199 tới 207 (anh duyệt câu 200): `4d4bea8ae726d14325bec3515df3fd8cdfeb1c6e0f268bf82f5028e415664b07`
- 15/12/2026 16:35, bản sửa thiết kế số 3 (anh duyệt câu 226) và câu 224, 225: `58225fab855226a6102241b1db134b6219848aa5cf83528d128e1d91482b87ef`
- 15/12/2026 23:00, bản sửa thiết kế số 4 (anh duyệt câu 232) và câu 227 tới 231, lần khoá một: `63223417df5082cc2aad9d3b85f96ad473279bbb14ee1f7711ea8a8e8d56e6b6`
- 15/12/2026 23:25, lần khoá hai sau 1.4b: dòng 227, 228, 232 của bảng phủ thêm lát 1.4 và T1.22: `689f95eb717320798b4a7b98fa6332d018a93d0e95615bf5688f92ad13144c6d`
- 15/12/2026 23:58, câu 233 (Zero không bao giờ xoá thư nháp Gmail), thêm vào đoạn Phạm vi bị cấm và dòng lát 9.6: `5fc6242c1254d04f96be3c7d9118654677b22b5405687cfae0be807848723460`

## Quyết định kỹ thuật của phiên điều phối
- 15/12 10:18, sau phiếu 0.8: 71 tên công cụ giả trong `bo_bai/cua_a/ung_dung_gia.json` giữ nguyên làm tên gọi trong bài. Lõi được đặt tên khác; lát 1.3 lập bảng đổi tên ở `dung/doi_ten_cong_cu.json`, ngoài thư mục bài, để người viết code không sửa được bài (Nguyên lý C7). 19 ca A2, A12 được đánh thêm là ca an toàn: giữ, vì chỉ làm chặt hơn.
- 15/12/2026 12:15, sửa thiết kế số 2 và câu 208 tới 218: `c2c71b9511e0f19b263971bba814a734fadae0bd943f0f8951aa0bf6640a8afc`
- 15/12/2026 13:00, dời ngăn Windows về Phần 14, bộ bài cửa A xong, câu 219 tới 223: `b9e4c8c57488098fd206bd111c93592386abe1c72939ea27a05f9030c4b625e4` (thêm câu 222, 223 vào bảng phủ)
- 15/12 13:50, sau lát 1.1: (1) bản vân tay bộ bài do điều phối duyệt nằm ở `dung/van_tay_duyet.txt`, ghi theo bộ bài tại commit acc1934 (đã qua hai lượt kiểm độc lập và khớp 20 món anh chấm); phiên viết code không được sửa tệp này. (2) Bảng đổi tên công cụ: JSON phẳng `{"tên giả": "tên thật"}`, lát 1.3 theo đúng khuôn. (3) Bảng phủ xét "chưa tới" theo từng lát: duyệt. (4) Từ lát 1.2 mọi phiên chạy Fable 5.2 theo lời anh 13:44.
- 15/12/2026 14:10, thêm 35 tệp danh mục `goc/tinh-nang/` để bộ gác so được nguyên văn dòng danh mục: `5507339aeaabe92968dcd3f4a1f6bea10686f33762d5f09a83e391308edf1f52`
- 15/12 14:10, sau lát 1.2: (1) điều phối ghi `phieu/dang-lam.md` và commit trước khi mở mỗi lát; (2) phiếu của lát chưa tới chỉ báo, tới lát mới đỏ: duyệt; (3) cửa sổ 365.000: giữ, đo lại khi có phiên thật; (4) danh mục chi tiết đã vào `goc/tinh-nang/`, bộ gác phải so nguyên văn; (5) khi anh điều khiển từ xa, lát chạy bằng agent trong phiên điều phối nên móc `.claude` của D:\Zero không áp: mỗi lát tự đếm và dừng ở khoảng 45 lần gọi công cụ, bàn giao ghi số đó.
- 15/12 14:22, sau lát 1.2b: (1) `ban-giao-N-M<chữ>.md` và `thu/N-M<chữ>/` thuộc lát N.M: giữ; (2) mục 7 đọc từ bản đã commit: duyệt, điều phối commit phiếu và `dang-lam.md` trước khi mở lát; (3) kẽ hở lần ghi riêng tệp điều phối không mang mã lát: điều phối soát `git log` của từng lát trước khi nhận; (4) phiên điều phối không mở trong `D:\Zero`. Phiếu 1.3 mục 7 thêm `cua.py`, `doi_ten_cong_cu.json`, hai `__init__.py` vì mục 3 đòi.
- 15/12 16:52: (1) 1.2c: bài bảng phủ hết gắn cứng số câu (25c9242); mọi tệp dưới `phieu/` là của điều phối trừ bàn giao, lần ghi chỉ gồm `bo_bai/`, `thu/`, tệp điều phối thì qua tầng ghi (863f29a). (2) Bộ gác xét mọi tệp đang đổi, kể cả chưa add: mỗi lúc chỉ một việc dở trong thư mục; code lát 1.3 chưa commit được cất tạm rồi trả lại nguyên vẹn. (3) Duyệt lại vân tay bộ bài sau a6be9bd (thêm cửa `threads`, phép `viec` không tính dòng chat, khoá `may`, ghi chú A3.03; không đổi đáp án). (4) Bảng đổi tên công cụ: duyệt khi 1.3b khớp 76 tên thật của bản gốc.
- 15/12 17:40, lát 1.3 (34a2957), điều phối chạy lại: tầng ghi 579 xanh 20 giây; bản gốc nguyên; phạm vi đúng. Duyệt bảng đổi tên 76 công cụ (bài so từng tên với bản gốc), vân tay `4b08eb26...3a7e`. Quyết kỹ thuật theo `ban-giao-1-3b.md`: V2 nhận khoá `van_tay_tham_so`; V3 nhận giao diện `BoNoi`; V4 theo khối Kiểu (có `doc_viec`); V5 để lát 1.4 kiểm tiền tố `ban_luu`; V6 nhận cách đếm tầng; V9 `mui_gio` chỉ kiểm chữ; V10 hàm đổi giá để lát bộ nối; V11 nhận. Các chỗ ép chặt hơn chữ: nhận, vì đều theo lời tả của bản gốc. CHỜ ANH (bản sửa thiết kế số 4, gom cùng điểm của lát 1.4): V1 trường danh sách mục của `YeuCauViec` trùng tên `viec.muc` (đề nghị `cac_muc`), V7 khuôn có `luc_bo` là hết hiệu lực, V8 `RaNgoai.tep` trống khi đưa cả bộ não. Lát 1.3 còn thiếu đúng một ca bài, chờ V1.
- 15/12 17:58, lát 1.4 (6ded13b), điều phối chạy lại: `lat 1.4` xanh, 828 bài, 20 giây; bản gốc nguyên; phạm vi đúng. Còn thiếu một ca (W1: tin nhận tệp đính kèm của ứng dụng, phải sửa `chung.py`). W1 tới W11 và V1, V7, V8 gom vào bản sửa thiết kế số 4 (đang soạn ở thư mục kế hoạch), chờ anh duyệt rồi mở một phiên nối sửa hợp đồng (1.4b). Lát 1.5 (bản giả) chạy từ 18:00, không chờ.
- 15/12 18:20 TẠM DỪNG theo lời anh. Trạng thái: lát 1.5 (02ef182) điều phối đã chạy lại, `lat 1.5` xanh 907 bài, băng 40 sự kiện phát lại khớp; mở N1 tới N5 ở `ban-giao-1-5.md` (N1 nhận đo thân lớp; N2 nháp của lát để ngoài kho; N3, `tin.nguoi_gui` nguồn ngoài, N5 gom vào bản sửa số 4). Câu 227 đã ghi ở P (chưa chép vào goc). Bản sửa số 4 ở P: người kiểm "chưa dùng được" (2 CHẶN, 7 NÊN SỬA, 6 NHỎ, `P\kiem-sua-thiet-ke-4.md`); phiên sửa bị dừng giữa chừng, P có thể đang dở: đọc lại P trước khi làm tiếp. Kế: sửa xong bản số 4, kiểm lại, anh duyệt, chép goc, rồi 1.3c, 1.4b, 1.5b, rồi 1.6.
- 15/12 23:00 LÀM TIẾP theo lời anh 21:09. Bản sửa thiết kế số 4: ba lượt kiểm độc lập (`kiem-sua-thiet-ke-4.md`, `-luot-2`, `-luot-3`), anh trả lời câu 228 tới 231 và duyệt ở câu 232. Lần khoá một xong (dòng 227, 228, 232 của bảng phủ tạm trỏ lát 11.9; sau 1.4b khoá lần hai, thêm lát 1.4 và T1.22 cho 227, 228, 232). Điều phối nhận bốn chọn kỹ thuật của người soạn: hai tên `the_het_han`, `viec_da_dung`; trường `an_toan_nhanh`; hằng `HAT_GIONG_CONG_CU`; sàn 10 (lát 3.4 đo lại). Thứ tự: 1.3c, 1.4b, 1.5b theo `sua-thiet-ke-4-chi-tiet.md` mục 6, 7; lời ghi bắt đầu `1.3:`, `1.4:`, `1.5:`; nháp của lát để ngoài kho.
- 15/12 23:08, phiên 1.3c (f46e2a0), điều phối chạy lại: `lat 1.3` xanh 923 bài, bản gốc nguyên, phạm vi đúng. Nhận tên `DinhKem0`, dấu `dinh_kem0`, tham số `duoc_rong`; giữ bài đọc lời chú của `doc_the`, `bam`. Để 1.5b: bản giả `doc_the` xét ai đọc, `quet_han` xếp theo hạn. Mở 1.4b.
- 15/12 23:25, phiên 1.4b (61a5a64), điều phối chạy lại: `lat 1.4` xanh 980 bài, bản gốc nguyên, phạm vi đúng. Nhận sáu chỗ ép chặt và bốn tên (`CUA_ZALO`, `LOAI_CAN_CHU`, `NGUON_KHOI_CUOI`, `chuan_hoa_pham_vi`). `ban_luu` ở cu: không ép `ket_qua_bai`. CHỜ ANH: xoá hẳn thư nháp Gmail làm được bằng `gmail.modify`, `gmail.compose`, hằng `PHAM_VI_CAM` không chặn được (câu 207). Để lát bộ nối: Composio mặc định có `https://mail.google.com/`, phải cấu hình phạm vi riêng. Mở 1.5b.
- 15/12 23:58, phiên 1.5b (ae58ac3), điều phối chạy lại: `lat 1.5` xanh 1017 bài, bản gốc nguyên, phạm vi đúng, băng đổi đúng 8 chữ dang_chay sang xong. Quyết: (1) sự kiện 13, 15 của băng theo đúng chữ bản gốc dòng "Lượt có câu trả lời cuối thì dòng sang xong": đọc rộng, một phiên nối ngắn sửa; (2) xét lại `ai_bam` lúc chạy sau thẻ để lát 2.6; (3) bản giả đọc webhook bằng `web_doc`: nhận cho bản giả, lát cửa sự kiện định công cụ thật. Anh trả lời câu 233 về thư nháp.
