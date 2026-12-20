---
type: project
created: 2026-12-19
updated: 2026-12-19
---
Chưa dùng được

# Kiểm độc lập bản sửa thiết kế số 5 của Zero

**Kết luận: chưa dùng được như đang viết. Có 3 điểm CHẶN, đều sửa bằng chữ, không phải soạn lại: (1) câu 245 đã vào `phong-van.md` lúc 22:51 mà cả bộ tài liệu chưa theo, lần khoá một làm đúng chữ thì ĐỎ; (2) phiên 1.8c làm đúng chữ thì 15 bài của lát 1.9 đỏ mà phiên không được sửa; (3) khoá của lõi không có lối lấy khi chưa biết ai đang dùng, và dấu niêm trên ngữ cảnh người không có phiên nào được giao làm. Phần luật an toàn viết kỹ và thật thà hơn mức thường gặp; 7 điểm LỌT đều có luật, có phiên, có bài tái hiện, trừ 3 chỗ đóng nửa kê ở dưới.**

Cách kiểm: đọc hai trang sửa thiết kế, báo cáo an toàn, diff toàn bộ `goc-ky-thuat.md`, năm phiếu, `danh-sach-lat.md`, hai bảng phủ, `phong-van.md`; mở từng nguồn được trích; đọc code `D:\Zero\loi\kho\`, `loi\vet\`, `loi\nguoi\`, `loi\hop_dong\`, `dung\gac.py`, `dung\phu.py`. Chạy thật trên một bản `git clone` của `D:\Zero` (commit a78f04c) trong thư mục tạm, đã xoá. `D:\Zero` không bị đụng (`git status` rỗng trước và sau), `D:\Javis` không bị đụng. Chỗ nào chỉ đọc mà chưa chạy thì ghi "chưa chạy".

## Đã chạy thật, kết quả đúng như máy in

| Việc | Kết quả |
|---|---|
| Tầng ghi trên bản chép chưa đổi gì | 1.340 bài xanh, 50,3 giây (trần 60) |
| Lần khoá một đúng mục 6 trang chi tiết, với `phong-van.md` đang nằm ở thư mục kế hoạch (đã có câu 245) và tám dòng 237 tới 244 | **ĐỎ**: 1 bài hỏng, `test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do`, "bảng phủ thiếu câu", thiếu 245 |
| Như trên nhưng bỏ dòng 245 khỏi bản chép (đúng trạng thái lúc người soạn thử) | 1.340 xanh, 50,8 giây; `gac.py ghi` xanh |
| Như trên, giữ câu 245 và thêm dòng thứ chín `245 ... 12.18, T12.9` | 1.340 xanh, 50,7 giây; `gac.py ghi` xanh; `phu.py --lat 1.9` 0 chỗ đỏ |
| Ghi lần khoá đó vào git của bản chép rồi chạy `gac.py lat` cho 1.6, 1.7, 1.8, 1.9 | Đỏ đúng mười dòng nhãn: 1.6 (235, 237, 240), 1.7 (244), 1.8 (239, 241, 242, 243), 1.9 (237, 238). Không dòng nào khác. Khớp lời người soạn |
| Dựng thử bước 0002 (chép khuôn ba tệp code, thêm hai cột `ve_kho`, trigger, `so_da_xoa`) rồi chạy cả bộ | 1.338 xanh. 2 đỏ: bài bộ gác (do bản chép đang có tệp chưa ghi) và một bài của lát 1.6 bắt dòng dài quá 120 chữ trong tệp `.sql` của em. Mẫu cấm ở `doi_khuon.py` không bắt nhầm thân trigger. Tức thứ tự "0002 trước, ba tệp code còn tự tạo bảng" đứng được |
| Vá tạm `mo.py`: kho hệ thống chỉ cấp chu | Đúng 1 bài của lát 1.7 đỏ (`test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc`). Khớp K6 |
| Bỏ hai thuộc tính `dong`, `tin_bao` của `SoVetThat` như phiếu 1.8 bước 6 đòi | **15 bài của lát 1.9 đỏ** (`test_cong_mot_ngan.py` 6 bài, `test_xem.py` 9 bài): `AttributeError: 'SoVetThat' object has no attribute 'dong'` |
| Đếm khối và dấu của `goc-ky-thuat.md` | 22 khối, 51 dấu "bản sửa 5" (43 chữ thường, 8 chữ hoa đầu). Khớp |
| Gạch dài U+2014, gạch vừa U+2013 trong 14 tệp (hai trang sửa, `goc-ky-thuat.md`, `phong-van.md`, ba bảng phủ, báo cáo an toàn, `danh-sach-lat.md`, năm phiếu) | 0 ở mọi tệp |
| Lát và mã bài được trỏ | Có thật cả: 4.8 có T4.26, 2.6 có T2.7, 5.10 có T5.5, 13.3 có T13.5, 12.18 có T12.9, 10.2 có T10.1, 1.15 có T1.30, 5.3 có T5.12; 26 lát trong khối ghi chú đều có dòng. Hai dòng 12.2, 12.28 của `phu-tinh-nang-nho.tsv` đã sang Phần 5, lát 5.3; năm bài T1.32 mang nhãn C10.4 |

Không đếm được bằng script: tên tắt của cơ chế giữ chìa của Windows. Móc an toàn của máy chặn chính lệnh đếm của em vì lệnh có chữ đó, và em không tách chữ để lách. Soát bằng mắt trên toàn bộ diff: chữ mới không có tên tắt.

## CHẶN

### C1. Câu 245 đã có, bộ tài liệu chưa theo; lần khoá một đúng chữ thì đỏ
- Tệp: `phong-van.md` dòng 323 (ghi lúc 22:51, sau cả hai trang sửa). `sua-thiet-ke-5.md` dòng 11, 65 tới 70, 74, 89. `sua-thiet-ke-5-chi-tiet.md` dòng 26, 143, 245 tới 255, 262, 284. `goc-ky-thuat.md` dòng 1595 và 1598. Phiếu 1.8 bước 6 và mục 4. `danh-sach-lat.md`, ghi chú lát 2.6 và 12.18.
- Vì sao: anh đã chọn phương án B (khách xin xoá là ngoại lệ, chữ bị bỏ ngay). Tài liệu vẫn ghi "còn một điều phải hỏi", vẫn tạm theo A, và phiên 1.8c sẽ viết `xoa_chu` không có lối cho ngoại lệ. Lần khoá một chép `phong-van.md` hiện tại với tám dòng thì T1.20 đỏ (đã chạy).
- Sửa:
  - Trang chi tiết mục 6, bảng "Dòng phải thêm": thêm dòng `| 245 | 12.18, T12.9 | không đổi | |`; bước 1 đổi thành "Thêm chín dòng 237 tới 245". Ghi luôn hai cột còn thiếu của từng dòng (tên câu, loại `sản phẩm`), vì bảng có 5 cột mà trang chi tiết mới cho 2.
  - `goc-ky-thuat.md` dòng 1595, thay câu "dòng giữ 5 năm thì `xoa_chu` từ chối cho tới khi hết hạn" bằng: "dòng giữ 5 năm thì `xoa_chu` từ chối cho tới khi hết hạn, trừ đúng một ngoại lệ theo câu 245: khách xin xoá dữ liệu của mình và đã gõ đúng mã (câu 138) thì tên, số điện thoại và chữ của khách trong dòng bị bỏ ngay; dòng còn nguyên ai làm, làm gì, lúc nào, số tiền, vân tay. Lối ngoại lệ là một tham số lý do có giá trị đóng (`khach_xin_xoa`), phiên 1.8c dựng sẵn và có bài; chỗ gọi là lát 12.18."
  - Dòng 1598, cuối câu: "(câu 243; ngoại lệ khách xin xoá theo câu 245)".
  - Phiếu 1.8: mục 4 trích thêm câu 245; bước 6 thêm "trừ lý do `khach_xin_xoa` (câu 245), có bài mang nhãn 245"; dòng lát 1.8 thêm 245 thì bảng mục 6 đổi theo (245 thành `1.8, 12.18; T1.32, T12.9` sau phiên 1.8c).
  - `danh-sach-lat.md` lát 12.18: bỏ "PHẢI HỎI ANH...", thay bằng "theo câu 245, chữ của khách trong dòng vết giữ 5 năm bị bỏ ngay qua `xoa_chu` với lý do `khach_xin_xoa`". Lát 2.6: thêm "trừ khách xin xoá, câu 245".
  - Trang tóm tắt: bỏ mục "Còn một điều phải hỏi anh", thêm một gạch đầu dòng câu 245 vào mục "Anh đã trả lời"; dòng 11 bỏ "còn đúng một điều nhỏ cần anh quyết"; dòng 74 sửa lại sau khi thử lại.
  - `phong-van.md` (điều phối giữ): năm câu bị câu sau sửa chưa mang dấu "[Đã sửa hoặc làm rõ ở câu ...]" như 45 câu cũ: 146 (242), 234 (244), 235 (240), 243 (245), 72 (234). Thêm dấu thì bộ gác mới ép phiếu trích cả câu sửa; nhớ đổi luôn dòng trích trong phiếu vì bộ gác so nguyên văn.

### C2. Phiên 1.8c làm đúng chữ thì tầng ghi không thể xanh
- Tệp: phiếu 1.8 mục 3 bước 6, gạch "Bỏ hai thuộc tính đọc cả sổ không xét người (`dong`, `tin_bao`)"; mục 7.
- Vì sao: `kiem_thu\p01\nguoi\test_cong_mot_ngan.py` dòng 59, 76 và `test_xem.py` dòng 44, 120, 144 đọc `so.so_vet.dong`, `so.so_vet.tin_bao` của Sổ vết thật. Phiên 1.8c chỉ được đụng `loi\vet\`, `kiem_thu\p01\vet\`. Đã chạy: 15 bài đỏ. Thế giới giả (`loi\hop_dong\gia\the_gioi.py` dòng 224, 232, 233) cũng đọc hai thuộc tính này của Sổ vết thật.
- Sửa, chọn một:
  - (nên) Phiếu 1.8 mục 7, khối "Được đụng", thêm: "Riêng phiên nối 1.8c, thêm đúng ba tệp, chỉ đổi cách đọc dòng vết sang đọc bảng qua kết nối của kho: `kiem_thu\p01\nguoi\conftest.py`, `kiem_thu\p01\nguoi\test_xem.py`, `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`". Bước 6 thêm: "`kiem_thu\p01\vet\conftest.py` cấp lại `dong`, `tin_bao` cho thế giới giả bằng một lớp bọc của bài; `test_che_khoa.py` cũng phải đổi" (tệp này đang thiếu trong danh sách 1.8c).
  - Hoặc dời việc bỏ hai thuộc tính sang phiên 1.9c và cho phiếu 1.9 đụng `loi\vet\so.py`.

### C3. Ba chỗ nối dây cho lát 1.10 không ai làm được theo chữ đang có
1. **Khoá của lõi không có lối lấy khi chưa biết ai.** `goc-ky-thuat.md` dòng 373 và 144, 150 ("ngoại lệ duy nhất"); phiếu 1.6 bước 10. Máy chủ cần khoá băm định danh TRƯỚC khi nhận diện được ai, mà `mo_kho_khoa(noi, nguoi)` bắt buộc `NguCanhNguoi`, và "chỉ cấp chu sinh". Làm đúng chữ thì lát 1.10 hoặc kẹt, hoặc tự dựng một ngữ cảnh cấp chu, tức lặp lại đúng lỗi L1. Sửa dòng 150, thêm: "Ngoại lệ thứ hai, cùng khuôn: `loi\kho\khoa_loi.py` có lối riêng mở `khoa.sqlite` chỉ để đọc đúng dòng `ket_noi` là loi và chỉ trả ba khoá con, không trả bí mật gốc, không nhận và không sinh `NguCanhNguoi`; sinh bí mật lần đầu chỉ ở bước cài đặt tại máy khi kho khoá chưa có dòng đó. Bài quét: chỉ lối khởi động gọi." Sửa "ngoại lệ duy nhất" thành "hai ngoại lệ". Phiếu 1.6 bước 10 đổi theo.
2. **Khoá chung mở được với mọi ngữ cảnh không phải khách.** `goc-ky-thuat.md` dòng 149 chỉ nói ai CẤT khoá chung. `kho_khoa.py` dòng 97 tới 104: dòng không có bộ não thì ai cũng mở. Sau 1.6d, Thành viên vẫn đọc được khoá chung, và sau 1.6e là đọc được cả khoá của lõi (ký `kiem_ngan`, ký mốc). L4 mới đóng nửa. Thêm vào dòng 149 và phiếu 1.6 bước 9: "khoá chung của cả hệ thống chỉ ngữ cảnh cấp chu mở; dòng `ket_noi` là loi thì hàm `mo` công khai từ chối với mọi người, chỉ lối riêng của `khoa_loi.py` đọc. Bài: Thành viên, Chỉ hỏi, Quản lý mở khoá chung bị từ chối."
3. **Sổ vết của kho hệ thống không có đường nhận hàm ký.** `loi\nguoi\so.py` dòng 534 và 546 tự dựng `SoVetThat(kho, sinh_ma)`; `mo_so_nguoi` không có tham số `ky`; phiếu 1.10 cấm sửa `loi\nguoi\` và bài quét cấm ai khác gọi lối riêng. Sổ mang dòng đổi quyền, từ chối vào, đăng nhập sẽ không ký được. Thêm vào phiếu 1.9 bước 12: "`mo_so_nguoi` và `dung_chu_dau_tien` nhận tham số `ky` (được trống) và đưa cho Sổ vết của kho hệ thống."
4. **Dấu niêm trên `NguCanhNguoi` không có phiên làm.** `goc-ky-thuat.md` dòng 152 nói "phải đóng trước khi lát 1.10 mở cổng", phiếu 1.10 bước 9 chỉ "đề nghị", và phiếu 1.10 không được sửa `loi\hop_dong\`, `loi\nguoi\`, `loi\kho\`. Thêm vào `danh-sach-lat.md` và mục 5 trang chi tiết một phiên thứ mười hai, ví dụ 1.9e: "sau khi điều phối duyệt cách làm: đổi hợp đồng M1, Sổ người đóng dấu, `mo.py`, thùng rác, kho khoá, quyền xem kiểm dấu; chạy trước lượt kiểm an toàn lại". Bỏ gạch đầu tiên ở phiếu 1.10 bước 9.

## Việc 1. Từng điểm của báo cáo an toàn

| Điểm | Luật ở Nền kỹ thuật | Phiên | Bài tái hiện | Đủ chưa |
|---|---|---|---|---|
| L1 ngữ cảnh cấp chu lọt ra | dòng 150 | 1.6c, 1.9b | có (1.9b) | Đóng đường đã chạy. Còn: `so.kho.nd` là kết nối trần tới kho hệ thống, ai cầm Sổ người là ghi thẳng bảng `vai` được; và ngữ cảnh dựng tay mang mã của anh |
| L2 quyền xem tin ô cấp | dòng 375 | 1.9c | có, cả ngữ cảnh cũ | Đóng ca "tự khai cấp". KHÔNG đóng ca "dựng tay mang mã của anh hay mã một Quản lý thật": tra lại sổ thì đúng là chủ. Trang chi tiết dòng 289 và trang tóm tắt nói như đã kín ở Sổ người và quyền xem, chưa đúng |
| L3 kho thật thành kho thử | dòng 85 tới 95 | 1.6b, 1.9b | có, 3 ca cộng ca chép | Đủ cho đổi tên, lối nối, hai chấm. Xem Việc 3 |
| L4 kho khoá, kho hệ thống | dòng 148, 149 | 1.6d, 1.7c | có ("đúng ca người kiểm") | Đóng nửa: xem C3.2 |
| L5 thùng rác | dòng 158, 163 | 1.7c | có, cả dòng `rac` ghi tay | Đủ, với điều kiện ô cấp là thật |
| L6 sổ vết | dòng 1595 tới 1600 | 1.8c, 1.8d | ca 1, 5, 6 có | Ca 2, 3 để hở có chủ ý. Ca 1 đóng nửa: "mất dòng mốc là hỏng", nhưng xoá hết dòng rồi ĐẶT LẠI dòng mốc về số 0 (dòng mốc đầu do bước 0003 ghi, không ký, ai cũng biết giá trị) thì vẫn lành, kể cả khi đã có ký nếu code nhận dòng mốc số 0 không ký. Phải nói rõ luật cho dòng mốc số 0 và ghi ca này vào danh sách "chưa bắt được" |
| L7 hàm che | dòng 1602 | 1.8e, 1.8d | có, đúng chuỗi | Đủ trong giới hạn đã nói |
| NS1 ai cũng dựng được ngữ cảnh | dòng 152 | không ai | không | Xem C3.4 |
| NS2 thêm cửa cho chính anh | dòng 536 | 1.9b, lát 2.6 | có | Đủ, tạm chặt hơn câu 238 |
| NS3 hàm ghi thẳng | dòng 536 | 1.9d | bài quét | Đủ |
| NS4 bài quét chỉ quét một phần | dòng 536 | 1.9d | là chính nó | Đủ |
| NS5 `chon_nguon` | dòng 536 | 1.9d | có | Đủ |
| NS6 cửa với cổng | dòng 536 | 1.9d, lát 1.10 | có | Đủ phần `tai_may`; xem N4 |
| NS7 gán đè thuộc tính | dòng 536 | lát 1.10 | bài "không nhập bản giả" | Không đóng được bằng code, nói thật rồi |
| NS8 `vi_sao`, `dong`, `tin_bao` | dòng 1603 | 1.8c | có | Luật đủ; cách làm vướng C2 và N1 |
| NS9 nhóm, `ThuXem` | dòng 375, 536 | lát 8.3, từ 1.10 | sau | Để sau có ghi |
| NS10 chủ của tệp | dòng 151 | 1.6d | chưa nêu bài | Đủ chữ |
| NS11 chìa cạnh dữ liệu | dòng 42, 78 | 1.6c | chưa nêu bài | Đủ. Thêm một bài: "thư mục chìa nằm trong gốc dữ liệu thì từ chối" |
| NS12 cấu hình | dòng 154 | 1.6d | có | Vướng N2. "Vết do bên gọi ghi" là quy ước, không ép |
| NS13 giờ do bên gọi đưa | dòng 163, 1597 | không | không | BỎ NGỎ có ghi: "hàm không tự chặn được giờ bịa". Không nằm trong ba chỗ hở kê ở trang tóm tắt |
| NS14 so đường bằng chữ | dòng 151 | 1.6d | chưa nêu bài | Đủ chữ |
| NS15 vết nói điều không xảy ra | dòng 536 | 1.9d | có | Đủ |

Mục NHỎ của báo cáo an toàn chưa có chỗ nhận: món có ô `vet` điền tay thì lần dọn không ghi vết. Còn lại đều có lát nhận.

## Việc 2. Ba chỗ hở có chủ ý, và K23

- **Ngữ cảnh dựng tay.** Chấp nhận được trong mười một phiên, vì chưa có cổng mạng và chưa có code lạ chạy trong tiến trình (câu 220: MCP tự viết chưa bật). KHÔNG chấp nhận được khi lát 1.10 mở cổng mà chưa đóng: Nguyên lý P6 đòi quyền cưỡng chế ở hạ tầng, C8 đòi "không thể". Chữ ở dòng 152 nói đúng điều này nhưng không ai được giao làm (C3.4). Nói thêm cho thật: dấu niêm chặn được lát sau gọi nhầm, không chặn được code cùng tiến trình cố ý (nó đọc được khoá đang sống trong bộ nhớ); kín hẳn chỉ khi có ngăn ở Phần 14. Trang tóm tắt dòng 86 viết "đóng hẳn" là hơi quá.
- **Đặt lại mốc cũ đã ký.** Chấp nhận được trước lát 1.10: kẻ làm được phải ghi được tệp dưới tài khoản Windows của anh, mà trước Phần 14 mọi thứ chạy dưới tài khoản đó (thiết kế dòng 642 đã nói). Nhưng mốc neo đang không có lát nào nhận, chỉ "1.6e đề nghị". Thêm vào `danh-sach-lat.md`: "mốc neo ngoài tệp sổ phải có trước lát đầu tiên cho model chạy công cụ ghi tệp hay lệnh máy (lát 2.10)".
- **Mật khẩu, OTP dán trơ trọi.** Chấp nhận được, là giới hạn thật của che theo mẫu; lát 1.10 chưa gọi model. Lát 4.2 đã nhận "đề nghị". Nên thêm vào danh sách ở trang tóm tắt: số chứng minh 9 số dán trơ trọi cũng lọt (K14).
- **K23.** Để lại đúng đường người soạn nói, và hai hệ quả chưa nói: code gọi `SoVetThat` không ký sẽ GHI mốc không ký lên sổ đã ký (lần mở có ký sau đó báo hỏng, máy chủ thôi nhận lệnh ra ngoài), và `kiem_so` của bên mở không ký bỏ qua bước so chữ ký. Chấp nhận được nếu thêm một luật rẻ, không làm đỏ bài cũ, ở phiên 1.8d: "sổ mà dòng mốc đã mang chữ ký thì `SoVetThat` từ chối mở khi không đưa hàm ký". Bài của ba lát chưa bao giờ ký nên không bị ảnh hưởng.

## Việc 3. Câu 237 tới 244 so với chữ ở Nền kỹ thuật

- 238, 240, 241, 242, 243, 244: đúng, không rộng không hẹp. 241 kê thêm cửa, việc, bước, mã ngữ cảnh: đều là mã hay danh sách đóng (đã mở `QuyetDinh`, `YDinh`, `Tien` trong hợp đồng: không ô chữ tự do nào), nằm trong chữ "các ô máy đọc".
- 239: chữ đúng. Cách tạm ở 1.8c mâu thuẫn với luật "Quản lý không mở thứ của anh": Sổ vết không biết việc của ai, nên Quản lý đọc được vết của việc do anh giao. Sửa dòng 1603 và phiếu 1.8 bước 6: "tới lát 3.1 chỉ người có la_chu đọc được" (chặt nhất, giai đoạn một ngăn không ai khác dùng), hoặc ghi rõ chỗ rộng hơn này.
- 237, cách làm của người soạn: đạt ý "kho đã có Chủ thật không bao giờ là kho thử" với mọi ca đổi tên, lối nối, chép cả gốc. Về "đúng đường dẫn của kho thử": câu hỏi gốc của người kiểm an toàn viết "đúng đường `D:\ZeroDuLieu-thu\`"; cách làm nhận BẤT KỲ đường nào có thư mục cuối tên đó, miễn kho được tạo mới ở đó. Rộng hơn chữ, nhưng rủi ro thật thấp vì kho mới thì rỗng, và `dung\chay.py` chỉ đưa một đường. Em coi là dùng được, với năm chỗ phải sửa chữ:
  1. Dòng 91 ("lệch thì không mở") và dòng 92 ("không đủ cả hai là kho thật") vênh nhau, và không nói kho ghi `that` bị dời sang đường khác (khôi phục sao lưu, đổi ổ) có mở không. Làm đúng dòng 91 thì khôi phục sao lưu sang ổ khác là hỏng. Viết lại: "Dấu thu mà đường thật khác `goc_luc_tao`, hoặc thư mục cuối không đúng tên: `KhoLa`. Dấu that ở gốc mang tên `ZeroDuLieu-thu`: `KhoLa`. Dấu that ở mọi gốc khác: mở, là kho thật; `goc_luc_tao` của kho thật chỉ để ghi nhận, không so."
  2. "Trigger từ chối mọi lệnh sửa" (dòng 89): ghi rõ ba trigger, chặn UPDATE hai cột, chặn DELETE dòng `ve_kho`, chặn INSERT dòng thứ hai. Chỉ chặn UPDATE thì xoá dòng rồi ghi dòng mới là đổi được dấu. Và nói thật: code cầm kết nối vẫn `DROP TRIGGER` được, đây là rào chống nhầm.
  3. Dòng 110 và mục 4 trang chi tiết: tệp kho có trước bước 0002 "nhận theo gốc lúc bước đó chạy" buộc phải UPDATE, đụng chính trigger cấm sửa. Đổi thành: "cột `che_do` có mặc định là that; tệp kho có trước bước 0002 là kho thật". An toàn hơn và không cần lệnh sửa nào.
  4. Thêm: "kho hệ thống của gốc chưa có thì không so `che_do` giữa các kho" (bài của lát 1.7, 1.8 mở sổ bộ não khi chưa có kho hệ thống; không ghi thì phiên 1.6b phải đoán).
  5. Bài T1.16 đang có (`test_mo_kho.py` dòng 309) CẤM chữ `ZeroDuLieu` trong mọi tệp của `loi\kho\`, mà luật mới buộc `loi\kho\` so tên thư mục đó. Phiếu 1.6 bước 7 phải cho phép rõ: "bài cấm viết cứng đổi lại: cho đúng một hằng tên thư mục `ZeroDuLieu-thu` ở `loi\kho\noi.py`, vẫn cấm ổ đĩa và đường dẫn đủ". Không ghi thì phiên hoặc kẹt, hoặc tách chữ để qua bài, là điều không được làm.
- Còn cách nào biến kho thật thành kho thử: (a) sửa thẳng tệp SQLite và đổi tên thư mục, cần quyền ghi tệp của tài khoản anh, ngoài tầm code chặn; (b) code cùng tiến trình bỏ trigger rồi sửa. Cả hai cùng loại với chỗ hở thứ nhất.
- Tạo kho thử mới rồi chép dữ liệu thật vào: chép tệp sổ thì KHÔNG mở (dấu that lệch). Chép thư mục `bo_nao\<mã>\tep\` thì ĐƯỢC, vì tệp và ghi chú là tệp thường không mang dấu. Cần quyền đọc tệp kho thật, và người vào kho thử vẫn phải ngồi tại máy. Rủi ro thật: thấp tới vừa, là lỗi người vận hành. Nên thêm một câu vào dòng 94: "không chép thư mục `tep\` của kho thật vào kho thử".
- K21, K22: có ghi rõ lát mở lại (3.1 và 5.10; 2.6), ở dòng 1603, dòng 536, phiếu 1.8 và 1.9 mục 9, và khối ghi chú của `danh-sach-lat.md`. Đạt.

## Việc 4. Nguồn được trích

Sáu câu "đã có nguồn":
- Kho thử: nay là câu 237. Đúng.
- Token email, lịch cá nhân: câu 94 đúng nguyên văn; thiết kế dòng 172 đúng; dòng 1358 Nền kỹ thuật có "chỉ hàm của M6 mở được". Đúng.
- Ai mời: câu 5 chỉ nói anh duyệt quyền, không nói "chỉ anh mời"; T1.29 của kế hoạch nói đúng. Nguồn thật là T1.29.
- Nhóm có người chưa khai: thiết kế dòng 528 đúng nguyên văn, còn mạnh hơn ("nhóm có người chưa khai thì chỉ nói điều dành cho khách").
- Người lạ nhắn bot: T1.37 và câu 81 đúng.
- Che thêm cách viết: câu 236 và dòng danh mục 33.57 đúng nguyên văn.

Ba điều điều phối tự quyết:
- **Bản thử chỉ tại máy, kể cả anh, "theo câu 220".** Câu 220 KHÔNG nói vậy (nó nói chỉ mình anh dùng Zero). Thiết kế dòng 170 nói "người thử chỉ vào được từ cổng tại máy", không nói anh. Và vênh kế hoạch đã duyệt: dòng 389 ("anh dùng thử vài ngày ... Telegram, trên dữ liệu thử") và dòng 392 (bot Telegram thử, Zalo Bot thử) ở Phần 8, trước Phần 14. Cộng với K13 thì bản thử không bao giờ nhận Telegram, Zalo cho tới Phần 14. Đây là tính năng, phải hỏi anh (câu hỏi 1 ở cuối).
- **Quản lý xem chat, việc, tệp của mọi người "trừ của anh", theo câu 38, 70.** Câu 70 đúng cho dự án, Team. Câu 38 và thiết kế dòng 527 KHÔNG có chữ "trừ của anh". Đây là chọn chặt hơn nguồn (đúng chiều P6), không phải nguồn nói. Dòng 375 ghi "đây là luật, không phải cách tạm" là quá. Hỏi anh (câu hỏi 2) hoặc ghi là cách tạm chặt hơn.
- **Số điện thoại trong vết che trắng, theo câu 236.** Câu 236 nói "vẫn che hết", nghĩa tự nhiên là vẫn che cả số điện thoại, không nói che trắng hay để lại 3 số đầu 2 số cuối như Javis cũ. Chọn chặt hơn, chấp nhận được, đừng ghi là nguyên văn. Hệ quả anh sẽ thấy: màn Vì sao không còn đuôi số để nhận ra khách.

## Việc 5. Diff toàn bộ và K1 tới K23

Không khối nào nới lỏng luật. Khối đổi tính năng mà nguồn yếu:
- Dòng 370 và 536: "kho thử ai cũng tại máy, chỉ cửa web" (Việc 4).
- Dòng 375: "Quản lý không mở thứ của người có la_chu" (Việc 4).
- Dòng 358: bộ não mặc định của từng người, bỏ mặc định chung cả máy của mã 12.12. Suy ra hợp lý từ câu 11, nhưng không nguồn nào nói; trang tóm tắt xếp vào "anh không thấy khác gì". Nên báo anh một câu.
- Dòng 158, 160: khách không bỏ, không lấy lại được gì; bộ não chỉ cấp chu bỏ. Chặt hơn, có ghi lát nới. Được.
- Dòng 149: khách không mở khoá nào. Lượt trả lời khách ở Phần 12 cần token kênh; thêm vào ghi chú lát 2.10: "lượt khách lấy token kênh qua hàm của Cổng công cụ".

K nào là tính năng phải hỏi: K13 cộng quyết định "kể cả anh". K nào trái nguồn: không có. K phải sửa chữ: K1 (Việc 3), K12 (C3.1), K15 (N2), K23 (Việc 2). K14 nên nói với anh một dòng. Còn lại là kỹ thuật, nhận.

## Việc 6. Thứ tự khoá và mười một phiên

Lần khoá một: xem bảng đầu và C1. Mục 7 của bốn phiếu đủ cho bộ gác: `gac.pham_vi` đọc ra đúng `loi\kho\mo.py`, `test_mo_kho.py` (1.7c), hai tệp `0003` (1.8d), năm tệp (1.9b); tệp của 1.6e nằm trong `loi\kho\`. Khối "Được đụng" không tách theo phiên, phiếu có nói.

Từng phiên, đọc code:
- 1.6b: xanh được (đã dựng thử). Vướng Việc 3 điểm 3, 4, 5; tệp `.sql` giữ dòng dưới 120 chữ.
- 1.6c, 1.6d, 1.7c: xanh được. 1.6d vướng N2.
- 1.8c: KHÔNG xanh được theo chữ (C2), và vướng N1.
- 1.8d, 1.8e: xanh được. 1.8e có rủi ro chưa đo: mẫu số điện thoại, số thẻ mới bắt nhầm mã hay số tiền trong chữ vết của lát 1.7, 1.9; tầng ghi sẽ lộ.
- 1.9b, 1.9c: xanh được. Bản giả M1 đang 37 dòng, trần 60.
- 1.9d: vướng N4.
- 1.6e: vướng C3.1, C3.2.

## NÊN SỬA

- **N1. `vi_sao` phải ghi dòng xem mà không có giờ.** Hợp đồng M8 là `vi_sao(nguoi, viec)`, không có `luc`; `loi\vet\so.py` không đọc giờ máy; phiếu cấm đổi hợp đồng. Và dòng xem mang mã việc thì chính `vi_sao` trả nó ra, ca hợp đồng `m8_vi_sao_tra_vet_cua_dung_viec` (`== (v1, v3)`) đỏ trên Sổ vết thật. Thêm vào phiếu 1.8 bước 6 và dòng 1603: "`SoVetThat` nhận hàm `gio` lúc dựng (được trống; trống thì `vi_sao` từ chối); dòng vết loại xem của `vi_sao` để trống ô `viec`, mã việc nằm trong câu tả, nên `vi_sao` không trả lại dòng xem".
- **N2. Ghi cấu hình đòi cấp chu thì lần cài đầu kẹt** (K15, dòng 154): cấu hình cổng phải có trước khi có người nào. Thêm: "lần ghi đầu tiên, khi chưa có tệp cấu hình nào, do bước cài đặt tại máy làm, không đòi người; từ lần hai đòi cấp chu".
- **N3. Luật dòng mốc số 0.** Dòng 1600 điểm (4), thêm: "dòng mốc số 0 do bước 0003 ghi thì không ký; từ lần ghi đầu có hàm ký, mốc luôn ký. Xoá hết dòng rồi đặt mốc về số 0 vẫn lọt cho tới khi có mốc neo ngoài: cùng loại với (5)". Thêm ca đó vào câu kết luận "chưa bắt được".
- **N4. Vỏ của bộ bài hợp đồng M1 sau K13.** Thế giới giả khai Quản lý ở cửa telegram, người hai bộ não ở zalo_bot, khách ở zalo_oa (`the_gioi.py` dòng 123 tới 128) và bộ bài so `nc.cua == cua`. Sau 1.9d các cửa đó không vào được kho thử, mà 1.9d không được sửa bộ bài. "Người thử vào bằng cửa web tại máy" không làm được với khách. Sửa phiếu 1.9 bước 14: "vỏ chạy bộ bài và băng một ngày mẫu trên kho thật, với nguồn `ngan_da_xong` do bài đặt đúng (ghi rõ trong bài là gán đè); không đổi cửa của người thử".
- **N5. Trần 60 giây của tầng ghi.** Hôm nay 50 tới 51 giây trên bản chép (người soạn đo 47). Mười một phiên thêm bài và mỗi lần mở kho chạy thêm bước 0002, 0003. Thêm vào mục 5 trang chi tiết: "phiên nào làm tầng ghi vượt 55 giây thì gắn nhãn `cham` cho bài mới chậm nhất, ghi vào bàn giao; không tự nâng trần".
- **N6. Trang tóm tắt nói thiếu về chỗ hở thứ nhất** (dòng 86): thêm "và cả ở xem chat, mời người, gắn lối vào, nếu nó dùng mã của anh (mã này không bí mật)". Dòng 87 thêm "xoá trắng rồi đặt mốc về số 0". Thêm chỗ hở thứ tư: giờ do bên gọi đưa (NS13). Trang chi tiết dòng 289 sửa tương tự.
- **N7. Móc an toàn và phiên 1.6e.** Điều kiện mở ghi rõ ở năm chỗ, không chỗ nào gợi ý lách (không tách chữ, không đổi tên để qua móc). Chỗ chưa chắc: móc chặn theo chữ trong LỆNH (lệnh đếm của em bị chặn), không chỉ theo tệp. Nới "cho đúng hai tệp" có thể chưa đủ: lệnh shell, lời ghi git, lệnh tìm chữ của phiên 1.6e cũng không được chứa tên tắt. Thêm một câu vào phiếu 1.6 bước 10; em không đọc cấu hình móc nên không chắc phạm vi nới.

## NHỎ

- Trang tóm tắt dòng 38: bỏ "(câu 220)" hoặc ghi "thiết kế, mục Sổ người". Dòng 51 "nay cũng bị che": đổi "nay" thành "sau các phiên sửa". Dòng 76 "ký được sổ vết, mở được Zero thật": thêm "sau phần trang web".
- Trang chi tiết dòng 8 và 193: "mười một phiên" thành mười hai nếu nhận C3.4.
- Dòng 89 Nền kỹ thuật: "kho hệ thống được tạo bởi chính đường dựng Chủ đầu tiên" chưa đúng, `mo_he_thong(..., tao=True)` công khai cũng tạo được.
- Phiếu 1.9 mục 7: bộ gác đọc dòng "trừ `loi\nguoi\dang_nhap\`" thành ĐƯỢC đụng thư mục đó (lỗi có từ trước của cách đọc, không phải của bản sửa 5).
- Bài T1.16 còn cấm `os.path.` trong `loi\kho\`: phép gỡ lối nối phải dùng `pathlib`. `NoiDuLieu` gỡ đường lúc dựng thì gốc chưa có sẽ lỗi sớm; nên gỡ lúc mở kho. Chưa chạy.
- Người đọc không rành kỹ thuật: trang tóm tắt hiểu được. Còn vài chữ nội bộ ("lát 1.10", "Phần 2", "Phần 3", "thẻ gõ mã") nên kèm một chữ giải thích ở lần đầu.

## Việc 8. Trang tóm tắt

Kết luận kiểm an toàn nói thẳng, in đậm, đúng. 47 chỗ đúng (8, 7, 14, 18). Sáu ví dụ đường vượt rào đúng với báo cáo. Phép đếm 12 câu hỏi đúng. Câu chưa đúng hoặc giấu điều anh sẽ thấy: mục "Còn một điều phải hỏi" (đã có câu 245); "chép xong 1.340 bài vẫn xanh" (nay đỏ nếu thiếu dòng 245); "theo câu trả lời cũ của anh" cho ba quyết định (Việc 4); không nói bản thử sẽ không dùng được Telegram, Zalo trong đợt dùng thử sau Phần 8; chỗ hở thứ nhất nói nhẹ hơn thật (N6).

## Việc 9. Khách xin xoá với dòng vết 5 năm

Vênh là thật: câu 243 nói dòng 5 năm không xoá chữ trước hạn; thiết kế dòng 623 và bài T12.9 nói khách xin xoá thì chữ trong vết mất, vân tay giữ. Nguyên lý C4 quyết định 6 đòi "người dùng có quyền yêu cầu xoá" và checklist C4 đòi có chính sách lưu giữ và xoá; C10 quyết định 4 đòi thời hạn lưu giữ. Nguyên lý không cấm giữ dòng, chỉ đòi xoá được dữ liệu cá nhân, nên phương án B khớp. Anh đã chọn B ở câu 245; việc còn lại là C1.

## Điều phải hỏi chủ dự án

1. **Đợt dùng thử sau Phần 8 có dùng Telegram, Zalo trên dữ liệu thử không.** Kế hoạch đã duyệt nói có; luật mới nói bản thử chỉ vào bằng trang web, ngồi tại máy, kể cả anh, cho tới Phần 14.
   - A. Giữ luật mới. Đợt dùng thử Telegram chạy trên Zero thật, chỉ mình anh, dữ liệu là của anh chứ không phải mẫu.
   - B. Riêng anh vào được bản thử qua bot thử mà chính anh gắn khi ngồi tại máy; người thử khác vẫn chỉ tại máy.
   - C. Bản thử nhận mọi cửa cho mọi người thử đã khai, vì chỉ có dữ liệu mẫu.
   - Khớp Nguyên lý: A và B đều khớp P6. B giữ được kế hoạch đã duyệt và vẫn là quyền tối thiểu. C thì không khớp khi bản thử có tài khoản thật.
2. **Quản lý có xem được chat, việc, tệp của anh trong bộ não mình quản không.** Câu 38 chỉ nói Quản lý xem lại được chat trong bộ não.
   - A. Không (đang ghi). Dòng báo cố định "Quản lý xem được trong bộ não của mình" khi đó rộng hơn sự thật một chút.
   - B. Có, như với mọi người khác.
   - Khớp Nguyên lý: A (P6, quyền tối thiểu). Chưa gấp, trước Phần 14 chưa có Quản lý nào.
3. **Bộ não mặc định theo từng người** (Javis cũ: một mặc định chung cả máy). A. Mỗi người một mặc định, chưa đặt thì Zero hỏi (đang ghi). B. Một mặc định chung do anh đặt. Khớp Nguyên lý: A (câu 11 bộ não kín). Chỉ cần anh biết, không cần chờ.

Không còn điều nào khác em thấy phải hỏi. Số điện thoại che trắng và "kho thử ở đúng đường dẫn lúc tạo" chỉ cần nói với anh một dòng trong trang tóm tắt.
