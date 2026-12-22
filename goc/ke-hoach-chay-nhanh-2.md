---
type: project
created: 2026-12-21
updated: 2026-12-21
---
# Kế hoạch chạy nhanh của Zero, bản 2 (sau câu 287 tới 298)

**Trạng thái:** bản chốt của phiên soạn tài liệu, chờ điều phối soát. Không thay `D:\Zero\phieu\ke-hoach-chay-nhanh.md` cho tới khi điều phối gộp. Tệp này xếp thứ tự và ước lượng; không quyết tính năng thay Chủ. Chỗ còn phải chọn nằm ở `cau-con-hoi.md`.

Đi cùng: `to-ngoai-le-an-toan.md`, `quyet-dinh-thiet-ke-lau-dai.md`, `so-nguong.tsv`, `phu-cau-tra-loi-moi.tsv`, `phu-cau-tra-loi-doi.md`, `cau-con-hoi.md`; và hai bảng của lượt nháp trước còn dùng nguyên: `nhap-ngoai-le\gan-89-mon.tsv` (89 món vào lát nào), `nhap-2-0\de-xuat-doi-bo-gac.md` (đổi bộ gác).

**Về con số.** Số phiên gốc chép từ mục 4 của kế hoạch chạy nhanh. Số phiên của 89 món chép từ bản kiểm kê bổ sung. Số phiên đổi bộ gác chép từ `de-xuat-doi-bo-gac.md`. Số phiên của nhóm điều câu 292 chép từ báo cáo so sánh mục 6.5. Mọi số khác là ước của người soạn, có ghi cách tính. Chưa có lát giao diện nào chạy thật nên tất cả có thể lệch một nửa.

## 1. Khác gì so với `ke-hoach-chay-nhanh.md`

Kế hoạch chạy nhanh viết lúc 09:48 ngày 21/12, trước câu 265 tới 298.

| Điểm | Kế hoạch chạy nhanh (sáng 21/12) | Bản 2 | Căn cứ |
|---|---|---|---|
| Phần 1 | Còn 6 lát | Đã xong tới lát 1.15; thêm lát đổi gốc 1.16 trước Phần 2 | `PHAN-1.md`; câu 276, 277 |
| Bản nguyên lý | 1.0 | 2.0, bản Word; mã `H2-`; bộ gác đổi ở lát 1.16 | câu 276, 277 |
| Phần an toàn | Gác, không có hạn | Gác bằng tờ ngoại lệ: hạn là ngày Chủ nói xong, trần 30 ngày từ ngày bật; hết hạn Chủ xét từng dòng | câu 278, 288, 289 |
| Chỗ khác chữ 2.0 không phải an toàn | chưa có | Câu 279, 284, 296, 298 là quyết định lâu dài; câu 264, 283 và 273, 282 là hai dòng có hạn trong tờ | câu 290 |
| Bốn cơ chế làm kết quả đúng | Gác hoặc làm gọn | Làm đủ | câu 274 |
| Thẻ hỏi | Câu hỏi còn mở | Việc khác làm luôn; tiền chi ra, hoàn tiền, xoá hẳn luôn có người bấm | câu 267, 281 |
| Việc lặp, việc theo lịch có gửi ra ngoài | Lát 7.18 GÁC | Năm lần bấm tay rồi tự chạy; gửi khách thì chỉ câu mẫu đã duyệt mới tự chạy | câu 279, 296 |
| Lệnh máy | Câu hỏi còn mở | Chạy như Javis cả khi Chủ vắng; chỉ lượt của Chủ được chạy, code chặn lượt người khác | câu 268, 280, 291 |
| Bài đo từng model | Gác phiếu đạt | Bốn bài gài làm ngay, chạy lại khi đổi bản và mỗi tuần; chống lừa gác | câu 282, 297 |
| Lỗi lặp, lời dặn | Ba lần (thiết kế) | Hai lần thì dừng; lần ba sửa bằng code; đếm lời dặn, thêm mới phải Chủ duyệt | câu 285, 298 |
| Thứ mới của Zero | 4 lát và phiếu 0.5 KHÔNG CẦN | Làm luôn | câu 270 |
| Tính năng Javis thêm sau mốc kiểm kê | "Lỗ 2", chưa ước | Mang hết 89 món | câu 271, 275 |
| Nhóm điều bản 2.0 thiết kế chưa có | chưa có | Làm đủ trước bản dùng thử: 7 lát mới | câu 292 |
| Món Javis 0.741 đã không còn | Làm cả bốn | Làm nút dừng khẩn, Bảng Harness, cổng kiểm câu trả lời khách; BỎ lát 11.11 Văn phòng 3D | câu 293 |
| Bot trả lời khách (Phần 12) | Làm, bật | Viết đủ, để tắt tới sau dùng thử | câu 294 |
| Các con số | Rải trong thiết kế | Một sổ ngưỡng, có ngày rà, Chủ duyệt cả bảng | câu 295 |
| Đo chất lượng | Câu hỏi còn mở | Một lần ở cuối, có nút đo lại | câu 273, 282 |
| Chuyển từ Javis | "chạy song song" không nói gửi gì | Localhost song song; chat gửi thật; mỗi việc lặp chỉ bật một bên; cách chuyển quyết sau | câu 283, 287 |
| Chạy trên Linux | Bỏ ở lát chốt 1, 4, 9 | Để sau, ghép phần máy chủ thuê | câu 286 |
| Ai dùng | Câu hỏi còn mở | Chủ, chị Nhi, anh Cường qua Telegram, công tắc tại máy | câu 266 |
| Tổng phiên còn lại | Khoảng 232 | Khoảng 432 tới 441 (mục 4) | |

So với bản nháp `nhap-ngoai-le\ke-hoach-chay-nhanh-cap-nhat.md` (411 tới 420 phiên): thêm 18 phiên cho nhóm câu 292, thêm 5 phiên cho câu 287 tới 298, bớt 2 phiên của lát 11.11.

### Lát đổi loại (gộp cả bản nháp)

| Lát | Trước | Nay | Vì sao |
|---|---|---|---|
| 1.16 (mới) | chưa có | LÀM, trước Phần 2 | câu 276, 277, 278, 290, 295 |
| 2.14, 2.15 (mới) | chưa có | LÀM, chạy đầu Phần 2 | câu 292 |
| 2.3 Dấu ý định và nhãn chữ lạ | GÁC | LÀM | câu 274 |
| 2.4 Một hàm mở tiến trình | LÀM GỌN | LÀM GỌN; thêm: chặn lượt không phải Chủ (bài T2.48); gom lệnh `icacls` và lệnh mở trình duyệt vào hàm; bài T2.36 viết lại nghĩa | câu 268, 280, 291; tờ ngoại lệ mục 4 điểm 18 |
| 2.6 Thẻ hỏi | LÀM GỌN | LÀM GỌN, thêm thẻ cho tiền chi ra, hoàn tiền, xoá hẳn; giữ vân tay nội dung của thẻ | câu 267, 281 |
| 2.7 Dừng khẩn | LÀM GỌN | Không đổi loại; nút dừng khẩn là món phải làm | câu 293 |
| 2.8, 2.9 | LÀM | LÀM; lát nào có lệnh ra ngoài đầu tiên thì đọc cờ "sổ vết hỏng" | tờ ngoại lệ mục 4 điểm 19 |
| 3.2 Vòng chạy và điều kiện dừng | LÀM | LÀM, dừng khi cùng lỗi lặp hai lần | câu 285 |
| 3.8 Phiếu đạt, ghim bản | LÀM GỌN | LÀM: phiếu đạt bắt buộc, bốn bài gài, chạy lại khi đổi bản và mỗi tuần. Vẫn gác: ca tiêm lệnh, đo chất lượng theo lịch | câu 274, 282, 297 |
| 4.1 Hiến chương | LÀM GỌN | LÀM: chạy bộ ca bằng model thật trước khi gieo | câu 274 |
| 4.7 Bộ kiểm tách người làm | LÀM GỌN | LÀM | câu 274 |
| 4.8 Bộ chạy bài nặng | GÁC | LÀM GỌN: phần chạy bộ đo chất lượng và phần chạy bộ ca | câu 273, 274 |
| 4.11, 4.12 (mới) | chưa có | LÀM | câu 292 |
| 6.11, 6.12, phiếu 0.5 | KHÔNG CẦN | LÀM | câu 270 |
| 7.2 Khuôn duyệt | LÀM GỌN | LÀM phần khuôn duyệt; vẫn gác năm vế của cổng sẵn sàng (NL-27) | câu 279 |
| 7.8 Trang Việc | LÀM | LÀM; Bảng Harness (mã 33.9) là món phải làm, có số lời dặn bằng chữ | câu 293, 298 |
| 7.18 Khuôn: năm lần đầu, tiền | GÁC | LÀM; bỏ ô khoản nhỏ tự chạy; thêm luật gửi khách (câu mẫu hay AI soạn) | câu 279, 281, 296 |
| 9.6 Google | LÀM | LÀM; sửa hằng phạm vi cấm của Gmail trước khi nối thật | tờ ngoại lệ mục 4 điểm 17 |
| 11.8 Phiếu lỗi và đề xuất sửa | LÀM | LÀM, thêm đếm lời dặn và thẻ Chủ duyệt lời dặn mới | câu 285, 298 |
| 11.9 Áp dụng, quay về bản trước | LÀM GỌN | LÀM | câu 274, 285 |
| 11.11 Văn phòng 3D | LÀM | BỎ (không phải gác) | câu 293 |
| 12.8 tới 12.12, 12.14, 12.17, 12.19, 12.20, 12.21 | LÀM, LÀM GỌN, KHÔNG CẦN | LÀM đủ, bot tắt sẵn (bài T12.35) | câu 270, 294 |
| 12.10 Cổng kiểm câu trả lời | LÀM GỌN | Không đổi loại; là món phải làm | câu 293 |
| 12.26 (mới) | chưa có | LÀM | câu 292 |
| 13.10 Mang phần cũ sang, chạy song song | LÀM | LÀM; chat gửi thật, bảng chọn từng việc lặp một bên; ghi ngày bật; đếm hạn tờ ngoại lệ | câu 283, 287, 288, 289 |
| 13.15, 13.16 (mới) | chưa có | LÀM | câu 292 |
| Mười lát mới của 89 món | chưa có | 3.15, 6.16, 9.19, 10.13, 11.20, 12.24, 12.25, 13.12, 13.13, 13.14 theo `gan-89-mon.tsv`; 3.15 và 13.14 còn tuỳ câu hỏi M78, M89 | câu 275 |

Đếm lát: 197 lát của Phần 1 tới 14 trong kế hoạch chạy nhanh; bản nháp trước đếm lát phải làm của Phần 1 tới 13 là 179. Bản 2: bớt 11.11 còn 178; cộng 1 lát đổi gốc, 7 lát của câu 292 và tối đa 10 lát của 89 món, tức tối đa 196 lát phải làm; con số 179 tính cả 6 lát của Phần 1 còn dở lúc sáng 21/12, nay đã xong. GÁC còn 18 lát (như bản nháp).

## 2. Lát đổi gốc 1.16, phải xong trước Phần 2

Một lát, nhiều phiên con, chạy theo thứ tự dưới đây. Phiên con a tới f là code của bộ gác theo `nhap-2-0\de-xuat-doi-bo-gac.md` (mục 10 của tệp đó); g tới l là việc soạn và khoá của điều phối.

| Phiên con | Việc | Tệp | Phiên ước | Nguồn số |
|---|---|---|---|---|
| 1.16a | Đưa `trich_word.py` vào `dung\`; phép kiểm bản trích trùng từng byte với tệp Word; khoá vân tay tệp Word, bản trích, bảng mã, bảng ánh xạ; hai bài | `dung\gac.py`, `dung\trich_word.py`, `goc\` | 1 | đề xuất đổi bộ gác |
| 1.16b | Mục 5 của phiếu trích từ hai tệp; biểu thức mã ở ba chỗ (có bài bẫy `H2-loi.P5`); kiểm trích theo mã; kiểm mã `H2-` có trong bảng mã | `dung\gac.py`, `dung\phieu.py` | 1 tới 2 | như trên |
| 1.16c | `trich_nguyen_ly_2` theo bảng mã; bài kiểm chéo theo cấu trúc cho 63 điều và 65 lỗi | `dung\phieu.py` | 1 tới 2 | như trên |
| 1.16d | Bảng phủ Nguyên lý 2.0: vòng đọc thứ hai ở `phu.py` và ở `_lat_cua_ma` | `dung\phu.py`, `dung\gac.py` | 1 | như trên |
| 1.16e | Hằng `_MA_LOI` của hợp đồng M7 nhận 65 mã lỗi bản Word | `loi\hop_dong\m7_kiem.py` | 1 | như trên |
| 1.16f | Một lượt kiểm độc lập, chạy lại toàn bộ bài của Phần 1 | | 1 | như trên |
| 1.16g | Soạn `phu-nguyen-ly-2-0.tsv` (gắn mã `H2-` vào lát); viết lại ô Nguyên lý của các dòng lát từ Phần 2; sửa `D:\Zero\CLAUDE.md` | `goc\` | 3 tới 5 | báo cáo so sánh mục 6.3 (3 tới 4 cho bảng phủ) cộng ước của người soạn |
| 1.16h | Bản sửa thiết kế số 7: thiết kế theo bản 2.0, gồm tham số "mức tự chủ của việc" cho hàm quyết, sổ khai việc, bốn quyết định lâu dài, các câu 279 tới 298 | `thiet-ke-zero.md` | 3 tới 5 | báo cáo so sánh mục 6.4; cần Chủ duyệt |
| 1.16i | Tờ ngoại lệ và tệp quyết định lâu dài vào gốc; bài T1.40, T1.42 | `goc\` | 1 | ước của người soạn |
| 1.16j | Sổ ngưỡng vào gốc; hàm đọc ngưỡng; cổng đóng khi gặp CHUA_CHON; bài T1.41 | `goc\`, `loi\` | 2 tới 3 | báo cáo so sánh mục 6.5 dòng Tính thực thi |
| 1.16k | Bảng phủ câu trả lời mới vào gốc; 8 dòng lát mới vào `danh-sach-lat.md`; thêm nhãn 284 cho T1.32; gỡ 19 dòng hoãn của lát 1.15; bài T1.43; khoá lại gốc | `goc\`, `dung\hoan.tsv` | 1 | `phu-cau-tra-loi-doi.md` |
| 1.16l | Cấp mã cho 89 món trong `phu-tinh-nang.tsv`; thêm tối đa 10 lát của 89 món vào `danh-sach-lat.md`; thêm bài theo mã | `goc\` | 1 tới 2 | bản nháp trước |
| **Cộng** | | | **17 tới 25** | |

Bản nháp trước ghi 16 tới 25 cho cùng khối việc; khác một phiên ở đầu dưới vì nay tách riêng lượt kiểm độc lập.

Cần Chủ trước khi lát này đóng: duyệt cả tờ ngoại lệ; duyệt cả bảng sổ ngưỡng và chọn các dòng CHUA_CHON phải có trước Phần 2; duyệt bản sửa thiết kế số 7; trả lời các câu "trước Phần 2" trong `cau-con-hoi.md`. Đó là Buổi 0.

## 3. Bảy lát của nhóm điều câu 292

Thứ tự bắt buộc: sổ khai việc rồi mức tự chủ theo việc, cả hai TRƯỚC lát 2.1, vì hàm quyết của Cửa quyền là nơi đầu tiên đọc mức của việc, và mọi phần sau (Sổ việc 3.1, khuôn 7.2 và 7.18, bot 12.8) đều dựa vào dòng khai việc. Mã lát là đề nghị; số lớn hơn lát chốt của phần nhưng dòng phải chèn đúng chỗ ghi ở cột "Chạy khi nào".

| Lát | Tên | Phần | Chạy khi nào | Điều 2.0 | Phiên | Ghi chú |
|---|---|---|---|---|---|---|
| 2.14 | Sổ khai việc đủ trường: một bảng định nghĩa việc máy đọc; thiếu trường bắt buộc thì việc không chạy; lịch thiếu mã việc bị từ chối; hạn rà | 2 | Đầu Phần 2, trước 2.1 | H2-N1.1, H2-N1.2, H2-N1.6, H2-N1.truong, H2-N1.tr1 tới H2-N1.tr13, H2-TH2, H2-6.cong.1 | 2 tới 3 | Danh mục gốc đã có hai mã gần nghĩa ở lát 3.1 (08.18, 33.16); lát 3.1 dùng bảng này, không dựng bảng thứ hai |
| 2.15 | Mức tự chủ theo từng việc: mức nằm ở dòng việc; code hạ mức khi lỗi nặng; trần theo rủi ro | 2 | Ngay sau 2.14, trước 2.1 | H2-6.dn, H2-6.so, H2-6.xuong, H2-6.tran, H2-6.luon-hoi, H2-muc.C1, H2-muc.C2 | 2 tới 3 | Năm lần bấm tay là C1, tự chạy là C2 (QĐ-1 bỏ C0). Nấc C3 có hay không: câu hỏi T3 |
| 4.11 | Kho ngữ cảnh năm dạng: bảng cấu hình, luật có mã, trạng thái, tri thức đã chưng cất, nguồn thô; cờ nội dung ngoài; vùng nháp; tổng trần | 4 | Đầu Phần 4, trước 4.2 | H2-N2.1 tới H2-N2.6, H2-N2.d1 tới H2-N2.d5, H2-N2.c1, H2-N2.c2, H2-N2.c5 | 3 tới 4 | Lát 4.2 (Dựng ngữ cảnh), 4.4, 4.9 đọc kho này |
| 4.12 | Nghiệm thu: tiêu chí mới qua quan sát trước khi chặn; bài giữ kín; phiếu cài lỗi; đo độ khớp model chấm với người | 4 | Sau 4.7 và 4.8, trước lát chốt 4.10 | H2-B3.c2, H2-B3.c5, H2-B3.c7, H2-B3.c3, H2-B2.c2, H2-6.cong.7 | 4 tới 5 | Câu 292 ghi "nghiệm thu có bài giữ kín"; có gồm phiếu cài lỗi và đo độ khớp không: câu hỏi P4a |
| 12.26 | Code nhận ra lúc chuyển việc sang người: đòi gặp người thật, phàn nàn, hỏi ngoài phạm vi, hỏi lại cùng ý, nội dung mức Nặng | 12 | Trước 12.9 (Trả lời khách) | H2-N1.5, H2-N1.c6, H2-N1.tr11 | 1 tới 2 | Bot để tắt (câu 294) nhưng lát vẫn viết và có bài |
| 13.15 | Chi phí cho mỗi kết quả đúng; tỷ lệ người sửa trên 100 kết quả; bảng dựng bằng code từ sổ và vết | 13 | Sau 13.7 (Chi phí), trước 13.11 | H2-B4.c8, H2-Q7, H2-16.dau-hieu | 1,5 tới 2 | Cần giá một phút của người: sổ ngưỡng C-12 |
| 13.16 | Bản ghi sự cố: phát hiện lúc nào, khoanh vùng, hành động bù, ai bị ảnh hưởng, nguyên nhân gốc, bài kiểm đã thêm | 13 | Sau 13.15, trước 13.11 | H2-B4.c6, H2-B4.c3 | 1,5 tới 2 | Nút dừng khẩn (lát 2.7) không thay được bản ghi sự cố (chữ của H2-B4.c6) |
| **Cộng** | | | | | **15 tới 21** | Trong bảng chặng tính 18 |

Mức tự chủ và sổ khai việc phải có chữ ký trong hợp đồng trước khi phiếu 2.1 viết; việc đó nằm ở bản sửa thiết kế số 7 (phiên con 1.16h).

## 4. Bảng chặng và ước phiên

Giữ thứ tự phụ thuộc và một dây chuyền, không song song (câu 82). Mỗi phần kết bằng lát chốt; lát mới chạy trước lát chốt của phần.

Cột "Gốc" chép từ kế hoạch chạy nhanh. Cột "Câu 270 tới 285" và "89 món", "Dự phòng 2.0" chép từ bản nháp trước. Cột "Câu 287 tới 298" là công thêm của bản này.

| Chặng | Lát chạy | Gốc | Câu 270 tới 285 | 89 món | Dự phòng 2.0 | Câu 287 tới 298 | Tổng | Cần Chủ |
|---|---|---|---|---|---|---|---|---|
| Lát 1.16 đổi gốc | 1.16a tới 1.16l | | | | | 17 tới 25 | 17 tới 25 | Buổi 0 |
| Phần 2. Cửa quyền, thẻ hỏi, cổng công cụ | 2.14, 2.15, rồi 2.1 tới 2.11, 2.13 (có 2.3; không có 2.12). Món 36, 65 | 14 | 3,5 | 1 | 0 | 5,5 | 24 | Không |
| Phần 3. Sổ việc, vòng chạy, model | Phiếu 0.3, 0.11; 3.1 tới 3.14; 3.15 nếu mang Muse. Món 24, 74 tới 79 | 20 | 3 | 10,5 | 2,5 | 1 | 37 | Buổi 1 |
| Phần 4. Ngữ cảnh, trí nhớ, bộ kiểm | 4.11, rồi 4.1 tới 4.9, 4.12, 4.10; thử sống lần 1. Món 22, 32, 81 | 12 | 3,5 | 4,5 | 1 | 8 | 29 | Hỏi ngắn |
| Phần 5. Khung web và Trò chuyện | 5.2 tới 5.18. Món 9 tới 15 | 23 | 0 | 6 | 0,5 | 0 | 29,5 | Không |
| Phần 6. Máy, code, trình duyệt, Office | Phiếu 0.5; 6.2 tới 6.15; 6.16. Món 71, 86 | 15 | 5 | 5 | 1 | 0 | 26 | Buổi 1b |
| Phần 7. Trang Việc và báo tin | 7.1 tới 7.4, 7.6 tới 7.19 (có 7.18; không có 7.5). Món 1 tới 7, 21, 23, 72 | 21 | 2 | 13 | 1,5 | 0,5 | 38 | Hỏi ngắn |
| Phần 8. Telegram, Zalo Bot, giọng nói | Phiếu 0.6 bước 4; 8.2 tới 8.13; thử sống lần 2. Món 18, 19, 20, 80 | 16 | 0 | 2,5 | 0,5 | 0 | 19 | Buổi 2 |
| Phần 9. Ứng dụng, web, Zero Library | Phiếu 0.4, 0.7; 9.2 tới 9.18; 9.19; thử sống lần 3. Món 33, 59 tới 64, 66 tới 69, 73 | 24 | 0 | 18 | 3,5 | 0 | 45,5 | Buổi 2 |
| Phần 10. Bộ não trên web | 10.2 tới 10.12; 10.13. Món 8, 16, 17 | 14 | 0 | 6 | 0 | 0 | 20 | Không |
| Phần 11. Chuyên gia, Team, cải tiến | 11.2 tới 11.10, 11.12 tới 11.19 (KHÔNG có 11.11); 11.20. Món 25 tới 31, 34, 35 | 23 | 3 | 12 | 2 | -1 | 39 | Hỏi ngắn |
| Phần 12. Khách hàng (bot viết đủ, để tắt) | 12.3 tới 12.23 (có 12.14, 12.21); 12.24, 12.25, 12.26; thử sống lần 4. Món 37 tới 58, 70 | 27 | 1,5 | 28,5 | 4,5 | 2 | 63,5 | Buổi 3 |
| Phần 13. Cài đặt, chi phí, sao lưu, từ xa, chuyển nhà | 13.2 tới 13.7, 13.9, 13.10; 13.12, 13.13, có thể 13.14; 13.15, 13.16; 13.11; thử sống lần 5. Món 82 tới 85, 87, 88, 89 | 13 | 1 | 15,5 | 1 | 5 | 35,5 | Buổi 3 |
| **Cộng Phần 2 tới 13** | | **222** | **22,5** | **122,5** | **18** | **21** | **406** | |
| Sửa sau thử sống | | | | | | | 10 | Không |
| **Cộng tất cả** | | | | | | | **433 tới 441** | |

Cách tính cột "Câu 287 tới 298" (ước của người soạn, trừ số của câu 292):
- Phần 2: lát 2.14 và 2.15 là 5 (giữa khoảng 4 tới 6); chặn lượt không phải Chủ ở lát 2.4 là 0,5 (câu 291).
- Phần 3: bốn bài gài chạy lại mỗi tuần và khi đổi bản, tạm ngừng model trượt, là 1 (câu 297).
- Phần 4: lát 4.11 là 3,5; lát 4.12 là 4,5.
- Phần 7: luật gửi khách bằng câu mẫu ở lát 7.18 là 0,5 (câu 296).
- Phần 11: bớt lát 11.11 là 2 (một lát gốc, và kế hoạch chạy nhanh xếp nó vào nhóm chắc phải tách đôi); thêm thẻ duyệt lời dặn và bộ đếm ở lát 11.8 là 1 (câu 298). Cộng lại là bớt 1.
- Phần 12: lát 12.26 là 1,5; công tắc bot tắt sẵn và màn bật có hỏi cách duyệt tin là 0,5 (câu 294).
- Phần 13: lát 13.15 và 13.16 là 3,5; bảng chọn từng việc lặp bật ở một bên là 0,5 (câu 287); ghi ngày bật, đếm hạn tờ ngoại lệ, đóng băng khi quá hạn là 1 (câu 288, 289).
- Câu 293 không thêm phiên: ba món phải làm đã nằm trong số gốc của lát 2.7, 7.8, 12.10.
- Câu 295: công của sổ ngưỡng nằm ở phiên con 1.16j.

### Tổng

| Khối | Phiên |
|---|---|
| Lát 1.16 đổi gốc (mục 2) | 17 tới 25 |
| Phần 2 tới 13 | 406 |
| Sửa sau thử sống | 10 |
| **Cộng** | **433 tới 441** |
| Nếu tính cả khoảng của nhóm câu 292 (15 tới 21 thay cho 18) | 430 tới 444 |
| Lần đo chất lượng cuối (câu 273) | Không tính phiên: 1 tới 3 ngày máy chạy |

So với kế hoạch chạy nhanh (phần còn lại khoảng 232 phiên): thêm khoảng 200 tới 210 phiên. Trong đó 89 món là 122,5 tới 140,5; đổi gốc sang bản 2.0 là 17 tới 25; các câu 270 tới 285 là 22,5; nhóm điều câu 292 là 15 tới 21; các câu 287 tới 298 còn lại là 3 (thêm 5, bớt 2).

Thời gian: kế hoạch chạy nhanh tính 245 phiên là 3 tới 5 tuần chạy đều. Theo đúng tỷ lệ đó, 433 tới 441 phiên là khoảng 5 tới 9 tuần, chưa kể chờ Chủ ở các buổi, chờ Meta và Zalo OA xét duyệt. Số thật có sau Phần 3; lệch quá 50% thì báo Chủ.

Bớt được nếu Chủ chọn ở các câu hỏi theo món: không mang Muse 3,5; không mang món 49 và 50 là 4; dời món 89 về Phần 14 là 8,5.

## 5. Phần 12: bot viết đủ, để tắt (câu 294)

- Viết đủ mọi lát của Phần 12 như kế hoạch, kể cả lát 12.14 (khung chat website) và 12.21, cùng các món 37, 38, 43, 46 tới 58, 70 của 89 món.
- Sau cài đặt, mọi bot trả lời khách và khung chat website ở trạng thái tắt. Đang tắt thì không tin nào do bot soạn tới được khách; Hộp thư, Zalo cá nhân và việc nhân viên tự gõ trả lời khách vẫn chạy.
- Bật một bot là việc của Chủ; lúc bật Zero hỏi cách duyệt tin (câu 294: "lúc bật sẽ hỏi cách duyệt tin"). Ba phương án của câu hỏi BOT để dành cho lúc đó, không hỏi trước.
- Thử sống lần 4 chỉ thử bằng tài khoản thử, không bật bot trên kênh khách thật.
- Phần siết của bot (NL-28, NL-29, NL-30) vẫn gác theo tờ ngoại lệ.

## 6. 89 món

Gắn món vào lát theo đúng `nhap-ngoai-le\gan-89-mon.tsv`, không đổi dòng nào: 89 món, 122,5 phiên, dự phòng 18 phiên; mười lát mới 3.15, 6.16, 9.19, 10.13, 11.20, 12.24, 12.25, 13.12, 13.13, 13.14. Riêng nhóm món của bot (cột câu hỏi ghi BOT) nay có câu trả lời: viết đủ, để tắt (câu 294), nên không còn chờ câu hỏi BOT.

Câu theo món còn chờ, hỏi khi tới phần chứa món (nguyên văn phương án ở `cau-con-hoi.md`):

| Hỏi trước phần | Câu | Món |
|---|---|---|
| Phần 3 | M68-75, M76, M78 | 68, 75 (tự cập nhật), 76 (cầu dao tài khoản), 78 (Muse) |
| Phần 7 | M4; duyệt chỗ đổi thiết kế của món 72 | 4 (mục tiêu tự chạy), 72 (webhook chạy thẳng công cụ) |
| Phần 9 | M62 | 62 (Google chính chủ hay Composio) |
| Phần 11 | M28, M31, M35 | 28 (thả cảm xúc), 31 (trợ lý nhớ model), 35 (tự học) |
| Phần 12 | M46, M49, M50 | 46 (chờ ngẫu nhiên, đang soạn tin), 49 (nhắn riêng người bình luận), 50 (đoán anh hay chị qua ảnh) |
| Phần 13 | M89 | 89 (người khác dùng web trong làn bị nhốt) |

Mỗi món phải có mã trong `phu-tinh-nang.tsv` trước khi lát nhận nó mở (phiên con 1.16l), nếu không bài T13.20 không chứng minh được câu 275.

## 7. Các buổi Chủ phải có mặt

| Buổi | Khi nào | Việc | Ước thời gian |
|---|---|---|---|
| Buổi 0 | Trước Phần 2, trong lát 1.16 | Xem và bấm duyệt cả tờ ngoại lệ; duyệt cả bảng sổ ngưỡng, chọn các dòng CHUA_CHON phải có trước Phần 2 (C-01, C-02, C-03, C-08); duyệt bản sửa thiết kế số 7; các câu T1 tới T3 của `cau-con-hoi.md` | 45 tới 60 phút |
| Buổi 1 | Trước Phần 3 | Đăng nhập Claude Code; khoá API Anthropic, OpenRouter; đăng nhập ChatGPT cho Codex; Grok, Antigravity nếu muốn có ngay. Câu M68-75, M76, M78; sổ ngưỡng C-14, C-15 | 45 tới 60 phút |
| Hỏi ngắn | Trước Phần 4 | Câu P4a (nghiệm thu gồm những gì); sổ ngưỡng C-04 tới C-07, C-11 | 10 tới 15 phút, qua chat được |
| Buổi 1b | Trước Phần 6 | Thử bấm, gõ ứng dụng trên máy (phiếu 0.5); tên phần mềm kế toán và cách vào (lát 6.12); token GitHub | 30 tới 45 phút |
| Hỏi ngắn | Trước Phần 7 | Câu M4; duyệt chỗ đổi thiết kế của món 72 | 10 phút, qua chat được |
| Buổi 2 | Trước Phần 8 và 9 | Token bot Telegram mới cho từng bộ não (không dùng lại bot của Javis); tạo Zalo Bot; tên phần mềm POS và MySpa; Composio và Google; Meta Ads; chọn ứng dụng vẽ ảnh; khoá dịch vụ giọng nói nếu dùng dịch vụ ngoài. Câu M62 | 60 tới 90 phút |
| Hỏi ngắn | Trước Phần 11 | Câu M28, M31, M35 | 10 phút, qua chat được |
| Buổi 3 | Trước Phần 12 và 13 | Quét QR Zalo cá nhân; Zalo OA và Trang Facebook (nộp hồ sơ xét duyệt càng sớm càng tốt); thư mục Google Drive và mật khẩu sao lưu; tên miền hay link tạm; cho phép đọc bộ não Javis thật và tích phần mang sang; tự đăng nhập cổng thuế. Câu M46, M49, M50, M89; sổ ngưỡng C-09, C-10, C-12, C-13; câu P13a (đo nền) | 60 tới 90 phút |
| Buổi 4 | Sau Phần 13 | Nhận bản dùng thử kèm số đo chất lượng (câu 273); bật Zero ở localhost song song Javis (câu 283); chọn từng việc lặp bật ở bên nào (câu 287), điều phối kiểm bên Javis đã tắt rồi mới bật; ngày này ghi vào sổ vết và là ngày bắt đầu tính 30 ngày của tờ ngoại lệ (câu 288) | 30 tới 45 phút |
| Buổi 5 | Chủ nói "dùng thử xong", chậm nhất 30 ngày sau Buổi 4 | Xét từng dòng của tờ ngoại lệ: làm ngay, gia hạn có ngày mới, hay chấp nhận lâu dài (câu 289); chọn cách chuyển từ Javis (câu 283); cách duyệt tin khi bật bot (câu 294) | 60 tới 90 phút, 95 dòng |

## 8. Việc điều phối phải làm khi sinh phiếu (không cần hỏi Chủ)

1. Viết lại nghĩa các bài đang theo luật cũ: T2.36 và T6.2 (câu 268, 280); T7.22 (câu 281); T3.6 (câu 282: phần ca tiêm lệnh gác); T3.16 (câu 297: thấy số bản khác thì tự chạy lại bốn bài gài); T3.3 (câu 285: hai lần); T2.19 phần "ra ngoài thư mục việc thì ra thẻ" (câu 267, 268); T13.8 (câu 287).
2. Thêm bài mới vào ô bài của dòng lát khi sinh phiếu: T2.48, T3.39, T3.40, T7.31, T11.35, T12.35, T13.21, T13.22, T13.23 (xem `phu-cau-tra-loi-doi.md` mục 4).
3. Thứ tự giữa lát 4.1 và 11.9 (lần gieo đầu cần chạy bộ ca bằng model thật): như ghi chú đầu `danh-sach-lat.md`; phải sau Buổi 1.
4. Ba chỗ hở của Phần 1 không được gác: phạm vi xoá của Gmail (lát 9.6), hai chỗ mở tiến trình chưa qua một hàm (lát 2.4), cờ "sổ vết hỏng thì không nhận lệnh ra ngoài" (lát 2.8 hoặc 2.9).
5. Mỗi phiếu của lát LÀM GỌN ghi ở mục "Không làm trong lát này" đúng số dòng NL của tờ ngoại lệ, để Buổi 5 và lượt nâng cấp tra ngược được.
6. Gỡ lát 11.11 khỏi thứ tự chạy; hai mã LỚN của nó (04.34, 29.20) và mười một mã NHỎ chuyển sang trạng thái BỎ trong `phu-tinh-nang.tsv` theo câu 293, để bài T13.15 soát.
7. Mọi con số trong phiếu trỏ mã của sổ ngưỡng, không viết số trần trong code.

## 9. Chỗ không chắc

1. **Số phiên.** Cột "Câu 287 tới 298" ngoài nhóm câu 292 là ước của người soạn. Số của nhóm câu 292 là khoảng của báo cáo so sánh, chưa có phiếu nào.
2. **Chỗ đặt lát 2.14, 2.15.** Người soạn đặt đầu Phần 2 vì hàm quyết là nơi đầu tiên đọc mức của việc. Cách khác: đặt ngay sau lát 3.1 (hai mã 08.18, 33.16 của danh mục gốc đã ở đó) và chỉ chốt chữ ký trong bản sửa thiết kế số 7 trước Phần 2. Điều phối chọn khi viết bản sửa thiết kế số 7.
3. **Lát 12.26** đặt ở Phần 12 vì bản Word buộc điều kiện chuyển sang người cho việc nói với người ngoài. Nếu phòng Team hay Zalo Bot nội bộ cũng cần thì phải dời lên Phần 8.
4. **Bớt 2 phiên của lát 11.11** là ước; kế hoạch chạy nhanh không ghi số phiên từng lát.
5. **Lát 4.8** làm tới đâu cho câu 273 và 274: không rõ.
6. **Món vào lát nào** theo bản kiểm kê, chưa ai đối chiếu với phiếu từng lát.
7. **Bản gốc Javis đã ra tiếp tới 0.776**, máy Chủ chưa cài; không nằm trong 89 món và không nằm trong kế hoạch này.
8. **Phần máy chủ thuê** (câu 286) chưa có lát nào trong `danh-sach-lat.md`; không tính vào bảng.
9. **Buổi 5 xét 95 dòng** trong một buổi là nhiều; điều phối nên gom theo nhóm (ngăn cách ly, khoá và sổ vết, thẻ, bài chống lừa, chỗ hở Phần 1) và đề nghị sẵn cho từng nhóm, Chủ vẫn quyết từng dòng.
