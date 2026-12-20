---
type: project
created: 2026-12-20
updated: 2026-12-20
---
Chưa dùng được

# Kiểm độc lập lượt hai, bản sửa thiết kế số 5 của Zero

**Kết luận: còn đúng 1 điểm CHẶN, sửa bằng vài câu chữ, không phải soạn lại. Ba điểm CHẶN của lượt một đã sửa thật. Lần khoá một chạy đúng như trang chi tiết ghi: 1.340 bài xanh, 50,0 giây. Mười một phiên đầu làm được theo chữ đang có. Điểm chặn nằm ở phiên thứ mười hai (dấu niêm): làm đúng chữ thì một ngữ cảnh dựng tay mang mã của anh vẫn đổi được thành ngữ cảnh có dấu thật qua một hàm công khai của Sổ người, tức L1 và L2 chưa đóng. Ngoài ra có một điều phải hỏi anh mà chưa ai hỏi: "người thử" ở câu 246 là ai.**

Sửa xong điểm C1 theo đúng chữ ở dưới thì em coi là "dùng được sau khi sửa các điểm nhỏ"; không cần một lượt kiểm đủ nữa, điều phối soát bằng diff là được.

Cách kiểm: đọc hai trang sửa thiết kế, báo cáo an toàn, báo cáo lượt một, diff toàn bộ `goc-ky-thuat.md` (23 khối, 51 dấu, khớp), diff năm phiếu, `danh-sach-lat.md`, hai bảng phủ, `phong-van.md` câu 237 tới 247, Nguyên lý P6 và C8, kế hoạch và thiết kế; đọc code `D:\Zero\loi\kho\`, `loi\vet\`, `loi\nguoi\`, `loi\hop_dong\`, `dung\gac.py`, `dung\phu.py`. Chạy thật trên một bản `git clone` của `D:\Zero` (commit a78f04c) trong thư mục tạm, đã xoá. `D:\Zero` sạch trước và sau (`git status` rỗng, vẫn ở a78f04c); `.venv` của nó chỉ được dùng để chạy, không đồng bộ lại. `D:\Javis` không bị đụng. Chỗ nào chỉ đọc mà chưa chạy thì ghi "chưa chạy".

## Đã chạy thật, kết quả đúng như máy in

| Việc | Kết quả |
|---|---|
| Lần khoá một, đúng mục 6 trang chi tiết: chép sáu tệp gốc, thêm mười một dòng 237 tới 247 vào `phu-cau-tra-loi.tsv`, năm phiếu, hai trang sửa, hai báo cáo vào `phieu\`, ghi lại vân tay, `kiem.py ghi` | **1.340 bài xanh, 50,0 giây** (trần 60). `gac.py ghi` xanh. Không dòng "chưa tới" nào cho phiếu 1.10 |
| Ghi lần khoá đó vào git của bản chép rồi `gac.py lat` cho 1.6, 1.7, 1.8, 1.9 | Đỏ đúng mười ba dòng nhãn: 1.6 (235, 237, 240), 1.7 (244), 1.8 (239, 241, 242, 243, 245), 1.9 (237, 238, 246, 247). Không dòng nào khác. Khớp lời người soạn |
| `gac.pham_vi` đọc mục 7 của bốn phiếu | 1.6: hai thư mục. 1.7: thêm `loi/kho/mo.py`, `test_mo_kho.py`. 1.8: thêm hai tệp `0003` và ba tệp bài của lát 1.9. 1.9: thêm năm tệp của 1.9b, và cả `loi/hop_dong/gia/`, bốn tệp `loi/kho/`, `loi/vet/so.py`, `kiem_thu/conftest.py`, `kiem_thu/p01/`, `kiem_thu/bang/`. Khớp trang chi tiết |
| Thử luật "gốc là đường thật": vá tạm `mo.py` cho từ chối khi đường đã gỡ khác đường bên gọi đưa, chạy cả bộ | 1.340 xanh, 50,2 giây. Thư mục tạm của bài trên Windows không vướng. Chỗ "chưa thử" này của người soạn nay đã thử |
| Thử nhịp một của 1.9e: chỉ thêm ô `dau` (được trống) vào `NguCanhNguoi` | Đúng 1 bài đỏ: `test_hop_dong_truong.py`, ca `NguCanhNguoi` (bảng trường viết cứng trong bài). Tệp này nằm trong phạm vi 1.9e |
| Thử thô nhịp hai: Sổ người đóng dấu, `mo.can_nguoi`, `vi_sao`/`xoa_chu`, `xem.py`, hàm đổi quyền, `theo_bo_nao` kiểm dấu; CHƯA đổi bài nào | 163 bài đỏ hoặc lỗi, nằm gọn trong 8 tệp bài: `kho_du_lieu\test_mo_kho.py` (22), `test_kho_khoa.py` (17), `rac\test_thung_rac.py` (50), `vet\test_so_vet_that.py` (49), `test_rut_gon_vet.py` (13), `test_che_khoa.py` (5), `nguoi\test_cong_mot_ngan.py` (6), `hop_dong\test_hop_dong_truong.py` (1). Xanh nguyên: mọi bài của `kiem_thu\p01\gia\`, `kiem_thu\bang\`, `p01\gac\`, `p01\kho\`, `nguoi\test_xem.py`, `test_nhan_dien.py`. Thùng rác và kho khoá đỏ dù em không sửa hai tệp đó: chúng đã đi qua `mo.can_nguoi` |
| Gạch dài U+2014, gạch vừa U+2013 trong 15 tệp (hai trang sửa, `goc-ky-thuat.md`, `phong-van.md`, ba bảng phủ, hai báo cáo kiểm, `danh-sach-lat.md`, năm phiếu) | 0 ở mọi tệp |
| Tên tắt của cơ chế giữ chìa của Windows, đếm bằng một mẫu rộng không chứa chữ đó (hai chữ hoa bất kỳ rồi ba chữ cuối) | Chữ người soạn viết mới: 0. Dòng cũ còn: `goc-ky-thuat.md` 2 dòng (26 và 1672), phiếu 1.6 2 dòng (32 và 146), phiếu 1.8 1 dòng (105, dòng danh mục chép từ `goc\tinh-nang`). Cả năm dòng đều có sẵn trong bản khoá |

Chưa chạy: mười hai phiên thật; nội dung bước 0002, 0003; móc pre-commit thật của `D:\Zero`; nhịp hai của 1.9e với bài đã đổi.

## CHẶN

### C1. Dấu niêm (K24, phiên 1.9e) làm đúng chữ thì chưa đóng L1, L2
- Tệp: `goc-ky-thuat.md` dòng 153; `phieu-1-9-...md` bước 15, dòng 67 và 68; `sua-thiet-ke-5-chi-tiet.md` K24 (dòng 173).
- Vì sao, hai đường, đều chỉ dùng hàm công khai, không cần moi khoá từ bộ nhớ:
  1. **`theo_bo_nao` rửa ngữ cảnh.** Phiếu kê `theo_bo_nao` vào chỗ ĐÓNG dấu, nhưng danh sách chỗ KIỂM dấu chỉ có "các hàm đổi quyền của Sổ người". `theo_bo_nao` xếp loại chỉ đọc (`so.py` dòng 56), nhận một `NguCanhNguoi` bên gọi đưa (dòng 461 tới 473), chỉ tra người còn `dang_dung` rồi trả ngữ cảnh mới. Dựng tay một ngữ cảnh mang mã của anh, đưa qua `theo_bo_nao`, là nhận lại ngữ cảnh cấp chu có dấu thật, mở được mọi tầng. `dat_bo_nao_mac_dinh` (dòng 439) cũng nhận ngữ cảnh mà không nằm trong danh sách kiểm.
  2. **"Một hàm công khai mới dựng ngữ cảnh cho lượt không có người ngồi trước màn hình"** không kèm điều kiện nào. Hàm như vậy nhận mã người và trả ngữ cảnh có dấu, kể cả của anh. Ai cầm đối tượng Sổ người là cầm được ngữ cảnh cấp chu: đúng đường L1 người kiểm an toàn đã chạy, chỉ khác là lần này dòng vết ghi đúng tên anh.
- Sửa, `goc-ky-thuat.md` dòng 153, thay câu "Chỉ Sổ người đóng dấu (...)" và câu "Mọi tầng nhận ngữ cảnh đều kiểm dấu ..." bằng:
  > Chỉ Sổ người đóng dấu, và chỉ ở ba chỗ dựng ngữ cảnh từ sổ: `nhan_dien`, `chon_bo_nao` (gọi lại `nhan_dien`), đường dựng Chủ đầu tiên. `theo_bo_nao` kiểm dấu của ngữ cảnh nhận vào trước, rồi mới đóng dấu ngữ cảnh trả ra. Mọi hàm nhận `NguCanhNguoi`, không sót hàm nào, kiểm dấu trước khi làm gì và từ chối dấu trống hay sai: `mo.can_nguoi` (thùng rác, kho khoá, công cụ khôi phục đã đi qua hàm này), ghi cấu hình từ lần hai, Sổ vết (`vi_sao`, `xoa_chu`, `rut_gon`), quyền xem (`mo_xem`, `dat_cho_chu_xem`), và mọi hàm của Sổ người nhận ngữ cảnh (`moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo`, `khoa_nguoi`, `thu_hoi_cua_vao`, `tao_bo_nao`, `dat_bo_nao_mac_dinh`, `theo_bo_nao`, `mo_phien`). Một bài quét giữ: hàm công khai nào của `loi\` có tham số kiểu `NguCanhNguoi` mà không gọi phép kiểm dấu là đỏ. Phiên 1.9e KHÔNG thêm hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình: chưa có Sổ việc thì chưa có bằng chứng bền nào để dựng. Lát 3.1 (Sổ việc) đề nghị hàm đó, điều phối duyệt, kiểm an toàn soát: nó chỉ dựng từ dòng việc có thật, `tai_may` luôn sai, cấp tra lại sổ lúc dựng, qua cổng một ngăn, có dòng vết, và một bài quét giữ rằng chỉ Sổ việc và lịch việc hệ thống gọi.
- Sửa, phiếu 1.9 bước 15: dòng 67 bỏ "và một hàm công khai mới dựng ngữ cảnh cho lượt không có người ngồi trước màn hình (việc nền, việc hệ thống)", thêm "`theo_bo_nao` kiểm dấu ngữ cảnh nhận vào rồi mới đóng dấu ngữ cảnh trả ra". Dòng 68 thay danh sách bằng danh sách ở trên. Dòng 69 thêm ca bài: "ngữ cảnh dựng tay mang mã của chủ đưa qua `theo_bo_nao` và `dat_bo_nao_mac_dinh` bị từ chối".
- Sửa, `danh-sach-lat.md` ghi chú lát 3.1 (dòng 44), thêm: "hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình: đề nghị, điều phối duyệt, theo điều kiện ở mục 2 trang Nền kỹ thuật". Ghi chú lát 13.3: "lịch gọi `don_rac`, `rut_gon` cần ngữ cảnh của người có la_chu: dùng hàm của lát 3.1".
- Hệ quả kéo theo, phải sửa cùng lúc: phiếu 1.10 bước 9 (dòng 42) bảo lúc khởi động gọi `soat` của kho khoá. `soat` chỉ gọi được sau `mo_kho_khoa(noi, nguoi)` (`kho_khoa.py` dòng 122), mà lúc khởi động chưa có ai. Không có hàm ở điểm 2 thì lát 1.10 kẹt; có thì mở lại L1. Thêm vào phiếu 1.6 bước 10 (dòng 55) và `goc-ky-thuat.md` dòng 151: "lối riêng của `khoa_loi.py` có thêm một hàm soát, chỉ trả mã của các khoá không giải được, không trả giá trị nào, không nhận và không sinh `NguCanhNguoi`". Phiếu 1.10 dòng 42 đổi "`soat` của kho khoá" thành "hàm soát của `loi\kho\khoa_loi.py`".

## Việc 1. Từng điểm của lượt một

| Điểm lượt một | Đã sửa chưa | Ghi chú |
|---|---|---|
| C1 câu 245 | Rồi, đúng | Chữ ở dòng 1598 và 1601 Nền kỹ thuật đúng nguyên văn; phiếu 1.8 trích 245; lát 12.18, 2.6 đổi theo; lần khoá xanh với đủ dòng |
| C2 bỏ `dong`, `tin_bao` | Rồi | Dời sang 1.8d, ba tệp bài lát 1.9 vào mục 7 phiếu 1.8, lớp bọc ở `vet\conftest.py`. Em đếm lại chỗ đọc hai thuộc tính trên Sổ vết thật: đúng ba tệp đó, cộng `the_gioi.py` dòng 224, 232, 233 (lớp bọc lo) và các bài của lát 1.8. Bài thùng rác dùng Sổ vết giả, không vướng |
| C3.1 khoá của lõi | Rồi | Lối riêng thứ hai, K5, K12. Còn sót hàm soát: xem C1 |
| C3.2 khoá chung | Rồi | Chỉ cấp chu mở; dòng loi không ai mở |
| C3.3 tham số `ky` | Rồi | 1.9b |
| C3.4 dấu niêm không có phiên | Có phiên 1.9e | Cách làm còn hở: C1 và N1 tới N4 |
| L6 mốc số 0 (N3) | Rồi | Dòng 1603, và ghi vào danh sách "chưa bắt được" |
| K23 | Rồi | Sổ đã ký thì không mở khi không đưa hàm ký |
| Việc 3, năm chỗ chữ về kho thử | Rồi cả năm | Mặc định that, ba trigger, không so khi chưa có kho hệ thống, hằng tên ở `noi.py`, gỡ lúc mở bằng `pathlib`. Bảng quyết định còn sót một ô: xem NHỎ |
| 239 cách tạm trái luật Quản lý | Rồi | 1.8c chỉ cho Chủ |
| Ba điều điều phối tự quyết | Hai điều thành câu 246, 247. Số điện thoại che trắng nay ghi đúng là điều phối quyết | Đúng |
| N1 `vi_sao` không có giờ | Rồi | Hàm `gio`, dòng xem trống ô `viec`. Sổ người dựng `SoVetThat(kho, sinh_ma)` không có `gio` vẫn chạy vì tham số được trống |
| N2 cấu hình lần đầu | Rồi | |
| N4 vỏ bộ bài M1 | Hết vướng nhờ câu 246 | Em soát `the_gioi.py` dòng 62: chỉ "anh" ở cửa web mang cổng tại máy, nên luật `tai_may` chỉ ở cửa web (1.9d) không làm bộ bài đỏ |
| N5 trần 60 giây | Rồi | Luật 55 giây, 1.9b làm nhanh lại |
| N6 trang tóm tắt nói nhẹ | Rồi | |
| N7 móc an toàn | Rồi | |
| Các điểm NHỎ | Rồi, trừ hai | `phong-van.md` chưa mang dấu "[Đã sửa hoặc làm rõ ...]" cho 7 câu (việc của điều phối, xem N9); "theo câu 4" cho bộ não mặc định vẫn là suy ra, không phải nguyên văn |

Sửa có làm hỏng chỗ khác không: không thấy chỗ nào hỏng về máy (lần khoá xanh, bộ gác xanh). Chỗ lệch chữ do sửa nhiều lượt kê ở mục NHỎ.

## Việc 2. Câu 237 tới 247, và câu 246

**Nguyên văn.** Mười một câu được trích trong phiếu đúng từng chữ (bộ gác so nguyên văn, xanh). Chữ ở Nền kỹ thuật:
- 237, 238, 240, 241, 242, 243, 244, 245, 247: đúng, không rộng không hẹp. 239 cộng 247 suy ra "Quản lý không đọc vết việc của anh": suy ra hợp lý, câu sau đứng trên câu trước.
- 237 rộng hơn chữ ở một điểm, người soạn đã tự ghi ở K1: kho thử tạo được ở bất kỳ đường nào có thư mục cuối tên `ZeroDuLieu-thu`. Trang tóm tắt chưa nói (xem NHỎ).
- **246 rộng hơn nguyên văn ở hai chỗ.** Câu 246 nói "người thử vào được bản thử từ Telegram, Zalo". Dòng 94 và 371 Nền kỹ thuật, phiếu 1.9 dòng 43 viết thêm: (a) "khách vào được ở cửa khách"; nguồn thật của điều này là kế hoạch Phần 12 dòng 534, không phải câu 246. (b) "cổng một ngăn không áp" nói chung, nên trên kho thử Chủ thử mời người, đặt cấp, gắn cửa cho người khác được cả từ Telegram (code hôm nay đòi tại máy: `so.py` dòng 270, bài ở `test_cong_mot_ngan.py` dòng 279). Câu 246 không nói tới mời người. Xem N5.

**Kho thật có bị coi là kho thử được không.** Em đi từng đường anh hỏi, theo chữ mới và code hiện tại (code chưa có gì của luật mới, nên đây là xét chữ):

| Đường | Kết quả theo chữ mới |
|---|---|
| Tạo kho thử rồi trỏ `bo_nao\<mã>` vào thư mục thật bằng lối nối | Không mở: thư mục trên đường tới tệp kho là lối nối; và dấu that lệch dấu thu của kho hệ thống |
| Tệp kho thử là liên kết cứng tới tệp kho thật | Phép gỡ đường không thấy liên kết cứng, nhưng ô "dấu that ở gốc tên `ZeroDuLieu-thu`: `KhoLa`" chặn. Đủ |
| Trỏ `bo_nao\<mã>\tep\` của kho thử vào `tep\` thật bằng lối nối | **LỌT theo chữ.** Luật lối nối chỉ nói "đường tới tệp kho". `rac.py` dòng 123 tới 126 gỡ cả hai đầu rồi mới so, nên `tep\` là lối nối thì vẫn qua: người thử bỏ được tệp thật vào thùng rác của kho thử. Cần quyền tạo lối nối dưới tài khoản của anh. Xem N6 |
| Đổi `ve_kho` bằng kết nối khác | Ngoài `mo.py` không tệp nào nối SQLite (bài quét có). Code cầm `kho.nd` bỏ được trigger: người soạn đã nói thật. Muốn thành kho thử còn phải đổi tên thư mục gốc ở hệ điều hành. Cùng loại "code cùng tiến trình cố ý" |
| Kho thật chưa qua bước 0002 | Mặc định that. An toàn. Hôm nay ổ D chưa có kho thật nào |
| Gốc chưa có kho hệ thống | Sổ bộ não thật đặt vào gốc tên `ZeroDuLieu-thu` vẫn bị ô "dấu that ở gốc tên đó" chặn, không cần so với kho hệ thống. Đủ |
| Chép `he_thong.sqlite` thật vào gốc thử | `KhoLa`. Chiều ngược lại (chép kho hệ thống thử vào gốc thật) cũng `KhoLa` |
| Đổi tên, đổi hoa thường, tên ngắn 8.3, ổ ảo | Gỡ đường ra tên thật trên đĩa; lệch là không mở. Lưu ý cho phiên 1.6b: so bằng CHUỖI của đường đã gỡ, vì phép `==` của `pathlib` trên Windows không phân biệt hoa thường |
| Một bot Telegram thật nối vào kho thử | **Code không ngăn.** Token nằm ở kho khoá của từng gốc; Chủ thử dán token nào cũng được. Ở cửa Telegram người lạ vẫn là `KhongBietLaAi`. Ở cửa khách thì khác: khi Phần 12 thay khe tra khách bằng bảng hồ sơ, người lạ nhắn kênh khách là thành khách. Kênh thật nối nhầm vào kho thử thì khách thật nhận câu trả lời của bản thử. Hôm nay khe tra khách trống nên chưa xảy ra. Xem N5 |
| Khoá, token thật vào kho thử | **Code không ngăn**, người soạn đã ghi "chưa có luật, lát 6.1 đề nghị". Trang tóm tắt chỉ nói bot, chưa nói khoá API và tài khoản ứng dụng |

Kết luận phần này: các thứ ngăn KHO THẬT bị coi là kho thử (dấu mặc định that, ghi một lần; ba trigger; đường thật; tên gốc; cùng dấu với kho hệ thống) là đủ với mọi đường không cần sửa tệp bằng tay hay code cố ý. Một điều làm nhẹ rủi ro mà trang chưa nói: trước Phần 14 sổ của kho thật không có ai ngoài anh (mời bị từ chối), nên kể cả kho thật bị lật thành kho thử thì cũng không có người thứ hai nào để vào; chỉ từ Phần 12 mới có cửa khách.

**Câu 246 có vênh Nguyên lý không.** Không vênh thẳng. Vênh có điều kiện, và điều kiện đó chưa ai hỏi anh:
- P6 đòi "quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly)". C8 quyết định 4: quyền của agent không vượt quyền của người nó phục vụ. C8 lớp 6: môi trường cách ly.
- Cổng một ngăn có vì lý do hạ tầng: chưa có ngăn Windows thì lượt của ai cũng chạy dưới tài khoản Windows của anh. Bản thử chạy trên cùng máy, cùng tài khoản. Dữ liệu thử là mẫu, nhưng tiến trình của bản thử với tới được `D:\ZeroDuLieu\`, thư mục chìa, OneDrive. Cái giữ là luật trong Zero (lệnh máy chỉ khi ngồi tại máy, thư mục việc, thẻ), không phải Windows.
- Nếu "người thử" là chính anh dùng mấy tài khoản thử: không vênh gì. Khớp câu 192 ("chỉ anh"), câu 220 ("chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong"; câu 246 chỉ đổi phần "qua cổng tại máy", không đổi phần này), và bài T8.19 của kế hoạch ("chỉ anh đăng nhập được, người khác bị từ chối; tin chỉ đi tới chính anh").
- Nếu "người thử" là người khác thật (chị Nhi, anh Cường) nhắn từ ngoài vào bản thử trước Phần 14: lượt của họ chạy dưới tài khoản của anh mà không có ngăn. Đó là chỗ vênh P6 và C8 quyết định 4, và trái câu 220 phần chưa bị đổi.
- Chữ ở Nền kỹ thuật ("người thử đã khai trong sổ") cho cả hai cách hiểu, và ghi chú lát 8.1 không nhắc T8.19. Câu hỏi 1 ở cuối.

## Việc 3. Phiên 1.9e

- **Đóng được L1, L2, L4, L5 không.** Theo chữ đang có: chưa, vì C1. Sửa C1 rồi thì đóng được với mọi đường dùng hàm công khai. L4, L5 vốn đã đóng bằng luật của 1.6d, 1.7c; dấu niêm chỉ thêm lớp chống giả.
- **Ai gọi được hàm đóng dấu.** Mọi code cùng tiến trình nhập được `loi.hop_dong.m1_nguoi`. Rào là bài quét tĩnh. Bốn lối hở trong chữ đang có, ngoài C1: N1 (bản giả trong cây sản phẩm được đóng dấu), N2 (khoá đặt được từ ngoài), N3 (bài quét hẹp), N4 (dấu không có hạn).
- **Hàm giúp của bài** ở `kiem_thu\conftest.py` tự nó không thành lối cho sản phẩm, với điều kiện có bài quét "tệp sản phẩm không nhập `kiem_thu`" (chưa thấy bài nào giữ điều này; thêm vào bài quét của 1.9e).
- **Bản giả, thế giới giả, băng một ngày mẫu.** Chạy được. Em đã thử thô: bài của `p01\gia\` và `kiem_thu\bang\` xanh nguyên khi các tầng thật kiểm dấu, vì bản giả M2 tới M8 chỉ xét kiểu. Chỗ phải lo là thế giới giả cắm Sổ vết THẬT (`vet\conftest.py`) và `the_gioi.py` dòng 133 (`dataclasses.replace(self.anh, tai_may=False)` làm hỏng dấu). Không có vân tay vàng nào viết cứng trong bài, nên ô `dau` không làm lệch "hai lần ra cùng số".
- **Hai nhịp có giữ tầng ghi xanh không.** Có, theo hai lần thử ở bảng đầu: nhịp một chỉ đỏ 1 bài (bảng trường viết cứng), sửa trong phạm vi. Nhịp hai đỏ 163 bài nếu chưa đổi bài; vì vậy nhịp một PHẢI gồm cả việc mọi chỗ bài và thế giới giả đưa ngữ cảnh cho tầng thật đã đóng dấu, thì nhịp hai bật kiểm từng tầng mà vẫn xanh. Chữ ở phiếu dòng 71 nói gần đủ; thêm "kể cả `anh_nen` của thế giới giả".

## Việc 4. Thứ tự mười hai phiên và mục 7

Lần khoá một: xem bảng đầu. Đúng như trang chi tiết ghi.

Từng phiên, đọc code:

| Phiên | Tầng ghi và tầng `lat` xanh được không | Mục 7 đủ tên tệp không |
|---|---|---|
| 1.6b | Được. Luật đường thật đã thử, không vướng. Bài `test_chep_khoa_sqlite_di_noi_khac...` sẽ gặp lỗi khác (kho that ở đường khác) trước lỗi nó đang đòi: trong phạm vi | Đủ |
| 1.6c | Được. `thu_muc_doi` chỉ bài của lát 1.6 dùng; bài lát khác gọi `NoiDuLieu(goc)` không thư mục chìa vẫn chạy vì tham số được trống | Đủ |
| 1.6d | Được | Đủ |
| 1.7c | Được (lượt một đã chạy: đúng 1 bài lát 1.7 đỏ, trong phạm vi) | Đủ |
| 1.8c | Được. Các chỗ gọi `vi_sao` ngoài `p01\vet\` đều chạy trên Sổ vết giả | Đủ |
| 1.8d | Được nếu lớp bọc ở `vet\conftest.py` cấp lại `dong`, `tin_bao` | Đủ |
| 1.8e | Được; rủi ro bắt nhầm đã ghi | Đủ |
| 1.9b | Được. Bảng phủ không xét chiều "bài có nhãn mà bảng chưa ghi lát", nên gắn nhãn trước lần khoá hai không đỏ | Đủ |
| 1.9c, 1.9d | Được | Đủ |
| 1.6e | Được, khi anh đã nới móc | Đủ |
| 1.9e | Được theo hai nhịp. Sửa C1 trước | Đủ, và THỪA: xem dưới |

Phiếu không ghi mã bài cho từng nhãn mới (237 phải ở bài T1.16 rồi T1.37; 239 ở T1.6; 241, 242, 243, 245 ở T1.32; 244 ở T1.23; 238, 246 ở T1.37; 247 ở T1.3; 235, 240 ở T1.36). Bảng ở mục 6 trang chi tiết có, phiếu thì không. Gắn nhầm mã bài thì lần khoá hai đỏ. Xem NHỎ.

**Có cách hẹp hơn mục 7 đang mở không. Có, hai cách, dùng cả hai:**
1. **Hẹp theo tệp cho 1.9e**, theo kết quả thử ở bảng đầu. Thay dòng 162 phiếu 1.9 bằng:
   > Riêng phiên nối 1.9e (dấu niêm), thêm: `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`, `loi\kho\mo.py`, `loi\kho\cau_hinh.py`, `loi\vet\so.py`, `kiem_thu\conftest.py`, `kiem_thu\p01\kho_du_lieu\`, `kiem_thu\p01\rac\`, `kiem_thu\p01\vet\`, `kiem_thu\p01\hop_dong\`, `kiem_thu\p01\gia\`

   Bỏ được: `loi\kho\rac.py`, `loi\kho\kho_khoa.py` (đã đi qua `mo.can_nguoi`, phép kiểm đặt ở đó là phủ cả hai), cả thư mục `loi\hop_dong\gia\` (chỉ cần hai tệp), `kiem_thu\bang\`, `kiem_thu\p01\gac\`, `kiem_thu\p01\kho\`. Không chắc tuyệt đối: em chỉ thử thô, chưa làm thật; câu "thiếu tệp thì dừng, ghi bàn giao" ở cuối mục 7 đã lo ca đó.
2. **Hẹp theo thời gian, dùng chính cách bộ gác đọc.** `gac.py` đọc mục 7 từ bản phiếu ĐÃ GHI vào git (`_da_ghi`). Vậy điều phối đừng đưa khối mở rộng vào phiếu ở lần khoá một; thêm nó ở đúng lần ghi đổi `dang-lam.md` trước phiên cần: ba tệp bài lát 1.9 vào phiếu 1.8 trước 1.8d (sau 1.8c); khối 1.9e vào phiếu 1.9 trước 1.9e (sau 1.9d). Khi đó tầng ghi tự chặn 1.8c đụng bài lát 1.9, và tự chặn 1.9b, 1.9c, 1.9d đụng `loi\kho\`, `loi\vet\`, không phải trông vào `git log`. Thêm thì tầng `lat` vẫn xanh (phạm vi chỉ rộng ra); bỏ đi sau đó thì không được. `phieu\` không nằm trong vân tay `goc\` nên không phải khoá lại. Ghi cách này vào mục 6 trang chi tiết, đoạn "Giữa các phiên".

## Việc 5. Danh sách "hở còn lại"

Sáu mục ở trang tóm tắt đều đúng sự thật, trừ mục đầu nói quá khi chưa sửa C1 ("chặn được việc tự xưng là anh ... ở mọi chỗ"). Còn thiếu:
- Dấu niêm không có hạn (N4).
- `ThuXem` do bên gọi điền: quyền xem tin lời tả của bên gọi cho tới khi có bảng nội dung thật. Nền kỹ thuật có nói (dòng 376), mục 8 trang chi tiết và trang tóm tắt không kê.
- Kho thử: nối (không chỉ chép) thư mục `tep\`; khoá API và tài khoản ứng dụng thật; bản thử chạy dưới cùng tài khoản Windows với dữ liệu thật.
- Kho thật dời chỗ thì không mở được, và lệnh xác nhận chưa có cho tới Phần 13 (N7).

Phải đóng trước khi lát 1.10 mở cổng mà chưa có phiên nhận, hoặc mới là "đề nghị":
1. Hàm soát kho khoá lúc khởi động không có lối gọi (trong C1).
2. Giới hạn nhịp dòng vết của người lạ: phiếu 1.10 dòng 44 ghi "đề nghị". Từ chối vào là dòng giữ 5 năm (câu 242), không rút gọn được; cổng 7802 nhận kết nối là ai cũng làm đầy sổ được. Đổi thành việc bắt buộc của lát 1.10: "mỗi định danh lạ ở mỗi cửa nhiều nhất N dòng vết mỗi giờ, phần còn lại chỉ đếm; có bài".
3. Bài quét hai lối riêng trên cả cây sản phẩm: phiếu 1.6 và 1.9 chỉ quét `loi\`. Từ lát 1.10 có `may_chu\`. Thêm vào phiếu 1.10 dòng 43: "chỉ `loi\nguoi\so.py` gọi `mo_he_thong_cho_so_nguoi`; chỉ lối khởi động gọi lối riêng của `khoa_loi.py`; quét mọi thư mục sản phẩm như bài T1.23 (`test_quet_xoa_thang.py`)".
4. Mốc neo ngoài tệp sổ: có hạn (trước lát 2.10) nhưng chưa có tên phiên hay dòng lát. Thêm một dòng vào `danh-sach-lat.md`, ví dụ "phiên nối 1.8f, trước lát 2.10", để không trôi.

## NÊN SỬA

- **N1. Bản giả trong cây sản phẩm không được cầm hàm đóng dấu.** Phiếu 1.9 dòng 69 cho cả `loi\hop_dong\` gọi hàm đóng dấu, dòng 70 bảo thế giới giả "đóng dấu bằng cùng cách". `SoNguoiGia` (`loi\hop_dong\gia\m1_nguoi.py`) không có cổng nào: `khai(..., la_chu=True)` rồi `nhan_dien` là có ngữ cảnh cấp chu có dấu thật. Sửa dòng 70: "`SoNguoiGia` và thế giới giả nhận một hàm đóng dấu do bài đưa vào lúc dựng (được trống; trống thì ngữ cảnh của bản giả không có dấu và chỉ dùng được với bản giả); `loi\hop_dong\gia\` không nhập hàm đóng dấu". Sửa dòng 69: "trong mọi thư mục sản phẩm, ngoài `loi\nguoi\so.py` và chính tệp định nghĩa, không tệp nào gọi hàm đóng dấu". Phiếu 1.10 dòng 43 đổi "ngoài `loi\nguoi\`, `loi\hop_dong\`" thành đúng câu đó.
- **N2. Khoá của dấu không đặt được từ ngoài.** K24 ghi "chỉ đặt một lần", phiếu 1.10 dòng 38 ghi "lúc khởi động sinh khoá của dấu niêm đúng một lần", phiếu 1.9 dòng 70 ghi "đóng dấu bằng khoá của bài". Có hàm đặt khoá thì ai gọi trước là chọn được khoá (lệnh `dung\` nào nhập `loi\` mà không qua lối khởi động cũng vậy). Sửa K24 và dòng 153 Nền kỹ thuật: "khoá do chính `m1_nguoi.py` sinh ngẫu nhiên ở lần dùng đầu, không có hàm đặt, không có hàm đọc; hàm giúp của bài gọi hàm đóng dấu, không cầm khoá". Bỏ gạch (1) ở ghi chú lát 1.10 và câu đầu của dòng 38 phiếu 1.10.
- **N3. Luật cho lát sau.** Ghi chú `danh-sach-lat.md` chưa có dòng nào bắt các cơ chế thật của Phần 2 trở đi (Cửa quyền, Thẻ hỏi, Sổ việc, Bàn ngữ cảnh, Cổng công cụ, Bộ kiểm) kiểm dấu. Thêm một gạch đầu khối ghi chú: "Từ lát 2.1: mọi hàm công khai nhận `NguCanhNguoi` kiểm dấu trước khi làm gì; bài quét của 1.9e mở rộng theo thư mục mới".
- **N4. Dấu không có hạn.** Tầng kho không tra sổ: ngữ cảnh đã đóng dấu của một người vừa bị khoá hay hạ cấp vẫn mở được sổ bộ não cho tới khi tiến trình khởi động lại. Thêm vào dòng 153 và mục 8 trang chi tiết: "dấu không có hạn; cửa vào gọi `nhan_dien` ở mỗi lượt và không giữ ngữ cảnh qua lượt, lát 1.10 và 1.11 có bài giữ; khoá một người thì phiên của người đó bị thu hồi cùng lúc".
- **N5. Kho thử sau câu 246, ba câu chữ.** `goc-ky-thuat.md` dòng 94, sau "khách vào được ở cửa khách", sửa và thêm: "(khách ở cửa khách: theo kế hoạch Phần 12, không phải câu 246). Mời người, đặt cấp, gắn cửa cho người khác trên kho thử vẫn chỉ làm được ở cổng tại máy: câu 246 mở cửa cho người thử đã khai, không mở việc khai người. Trước Phần 14, người thử là ai thì theo câu trả lời của anh (câu hỏi đang chờ); cho tới đó giữ bài T8.19: bản dùng thử chỉ anh đăng nhập được." Phiếu 1.9 dòng 43 thêm câu thứ hai. Ghi chú lát 8.1, 8.2 (dòng 54) thêm "giữ T8.19". Ghi chú lát 12.3 (dòng 60) thêm: "trên kho thử, cửa khách chỉ nhận định danh khách thử đã khai trước; người lạ ở cửa khách của kho thử là `KhongBietLaAi`: đề nghị, hỏi anh". Lý do: P6, P7 (tin gửi ra ngoài cho người thật).
- **N6. Lối nối ở `tep\` và `thung_rac\`.** `goc-ky-thuat.md` dòng 85, sau "thì kho không mở", thêm: "thư mục `tep\` hay `thung_rac\<bo_nao>\` của một bộ não là lối nối, lối tắt thì thùng rác và mọi công cụ tệp từ chối (phiên nối 1.7c; `rac.py` hôm nay gỡ cả hai đầu rồi mới so nên không thấy)". Phiếu 1.7 bước 6 thêm một gạch và một bài. Dòng 95 đổi "không chép thư mục `tep\`" thành "không chép, không nối".
- **N7. Kho thật dời chỗ: giữa lát 1.10 và lát 13.2 không có lệnh nào mở lại.** Dòng 92 và K25 ghi "lõi không tự mở", lệnh xác nhận là việc của lát 13.2. Sau lát 1.10 anh đã có kho thật; đổi chữ ổ đĩa hay cài lại Windows trong mấy tuần đó là Zero không mở được và không có đường chính thức nào. Và rào này không chống được chép trộm: tệp sổ không mã hoá, kẻ chép đọc thẳng bằng công cụ khác. Trang chi tiết dòng 144 viết "A chặt hơn (P6)": nói quá. Sửa: hoặc chọn B ngay (câu hỏi 2), hoặc giữ A và dời lệnh xác nhận về lát 1.10 (`dung\chay.py`), ghi vào phiếu 1.10 bước 9. Lỗi trả ra phải có tên riêng, không dùng chung `KhoLa`, để cửa vào nói được với anh là "dữ liệu đã bị dời".
- **N8. Lối `khach_xin_xoa` không tự biết dòng có phải của khách đó.** Phiếu 1.8 dòng 33, Nền kỹ thuật dòng 1598. Ngữ cảnh cấp chu gọi với lý do này là bỏ được chữ của BẤT KỲ dòng giữ 5 năm nào, kể cả dòng tiền, quyền; câu 243 thành vô hiệu với chính tầng nó giữ. Thêm: "với lý do `khach_xin_xoa`, Sổ vết chỉ nhận dòng mà ô `nguoi` là đúng khách đó, hoặc dòng nằm trong danh sách mã việc bên gọi đưa kèm; lát 12.18 có bài chứng minh danh sách đó chỉ gồm việc của hội thoại của khách đó. Dòng vết loại xoa ghi số dòng đã bỏ chữ."
- **N9. Dấu "[Đã sửa hoặc làm rõ ...]" ở `phong-van.md`.** Trang chi tiết dòng 266 kê phiếu 1.6 tới 1.9 và "phiếu khác". Em đếm: câu 220 được trích ở phiếu 1.3, 1.9, 1.10, 1.11, 1.14. Thêm dấu vào câu 220 thì cả năm phiếu phải đổi dòng trích VÀ trích thêm câu 246 (bộ gác đòi trích cả câu sửa). Phiếu 1.3 là lát đã xong: quên nó là tầng ghi đỏ ngay. Các câu còn lại chỉ dính một phiếu: 38 (1.9), 72 (1.7), 146 (1.8), 234 (1.7), 235 (1.6), 243 (1.8), và phiếu đó đã trích sẵn câu sửa. Ghi đủ tên phiếu vào dòng 266.
- **N10. Trang tóm tắt, bốn câu chưa đúng hoặc còn thiếu.**
  - Dòng 11 "Không còn điều nào chờ anh trả lời ở trang này" trái dòng 64 ("phiên điều phối sẽ hỏi anh"). Đổi thành: "Còn hai điều sẽ hỏi anh, ghi ở cuối trang."
  - Mục "Câu 246 làm bản thử lỏng hơn": nói thẳng, tốt. Thêm một gạch vào "điều code không ngăn được": "Bản thử không phải một máy riêng. Nó chạy trên máy anh, dưới tài khoản Windows của anh, cạnh dữ liệu thật. Cái giữ dữ liệu thật là luật trong Zero, không phải Windows." Và sửa gạch bot: "Bot thử, khoá cho AI, tài khoản ứng dụng nối vào bản thử đều dùng thứ riêng, không dùng của thật."
  - Dòng 64: thêm "Lệnh xác nhận chưa có cho tới phần sao lưu; trước đó anh đừng dời thư mục dữ liệu thật."
  - Dòng 89: sau khi sửa C1 thì đúng; thêm "tư cách đã cấp cho một người còn dùng được tới khi Zero khởi động lại".

## NHỎ

- `goc-ky-thuat.md` dòng 91 "Bảng quyết định, không có ô nào khác" nhưng ô thứ năm (dấu that, đường khác `goc_luc_tao`, tên không phải kho thử) nằm ở dòng 92. Gộp vào bảng.
- Phiếu 1.6 bước 7: hàm `la_kho_thu` "ở `loi\kho\noi.py`" phải đọc dòng `ve_kho`, mà `noi.py` không cầm kết nối. Gợi ý cho phiên: `mo.py` đọc dấu lúc mở và đặt vào một ô của `Kho`; `la_kho_thu(kho)` chỉ đọc ô đó. Cùng bước: gạch đầu ghi "trigger cấm sửa hai cột", gạch thứ tư ghi "ba trigger"; viết một kiểu.
- Phiếu 1.6 tới 1.9: mỗi gạch "mang nhãn câu ..." ghi kèm mã bài như bảng mục 6 trang chi tiết.
- Phiếu 1.8 dòng 10: "mục 7 thêm hai tệp" nay là năm tệp. Phiếu 1.9 dòng 14: "ba phiên nối, năm tệp" nay là bốn phiên và thêm khối 1.9e.
- Trang chi tiết: frontmatter `updated` còn 2026-12-19. Mục 6 bước 2 thêm báo cáo này vào danh sách chép sang `phieu\`. Mục 7 "Chưa thử": hai chỗ nay đã thử (đường thật; số tệp bài 1.9e), ghi kết quả ở bảng đầu trang này.
- Trang tóm tắt dòng 28: thêm "ai chạy được code của Zero thì tạo được một bản thử mới ở chỗ khác; bản đó rỗng". Dòng 42 "(theo câu 4 của anh)": câu 4 không nói mặc định theo từng người; ghi "phiên điều phối quyết, suy từ câu 4 và 11". Dòng 92 thiếu "mã PIN" so với trang chi tiết. Dòng 102: ngoài hai dòng của Nền kỹ thuật, phiếu 1.6 còn hai dòng cũ và phiếu 1.8 một dòng cũ có tên tắt.
- `phong-van.md` câu 246 ghi đổi một phần "của câu 220"; chữ "người thử chỉ vào được qua cổng tại máy" không nằm trong câu 220 mà ở thiết kế M1 và bài T1.37. Điều phối sửa lời dẫn cho đúng chỗ.
- Dòng báo cố định `DONG_BAO_XEM` ("Quản lý xem được trong bộ não của mình") nay rộng hơn sự thật một chút sau câu 247. Nói rộng hơn là phía an toàn cho người đọc; chỉ cần biết.
- Tầng ghi 50,0 giây trên trần 60. Luật 55 giây có rồi; phiên 1.6b thêm khoảng hai mươi bảng cho mỗi lần tạo kho hệ thống, nên nhiều khả năng chính 1.6b chạm 55 trước khi 1.9b kịp làm nhanh lại. Cân nhắc dời việc làm nhanh bài lát 1.9 lên trước, hoặc cho 1.6b dùng luật `cham`.

## Việc 7. Hai tệp còn chữ cũ trái câu 246

Cả hai nằm trong `goc\` (có vân tay), không bài nào đọc chữ của chúng; sửa ở lần khoá một là đủ, không làm đỏ gì.
- `ke-hoach-zero.md` dòng 134, câu cuối của bài T1.37. Đang là: "Trên kho thử, người thử chỉ vào được qua cổng tại máy (219, 220)." Đề nghị: "Trên kho thử cổng này không áp: người thử đã khai trong sổ của kho thử vào được ở mọi cửa, kể cả Telegram, Zalo; người không có trong sổ vẫn bị từ chối (237, 246)." Rồi sửa đúng câu đó ở phiếu 1.9 dòng 191 (gạch thường, không phải đoạn trích, bộ gác không so).
- `thiet-ke-zero.md` dòng 170, M1 "Giai đoạn một ngăn". Đang là: "Trên kho thử, người thử chỉ vào được từ cổng tại máy." Đề nghị: "Trên kho thử cổng một ngăn không áp: người thử đã khai trong sổ của kho thử vào được ở mọi cửa, kể cả Telegram, Zalo (246); kho thử nhận ra theo câu 237." Dòng 171 (Câu) thêm 237, 238, 246, 247.
- Ba chỗ của kế hoạch KHÔNG sửa cho tới khi anh trả lời câu hỏi 1: dòng 17, dòng 415 (T8.19), dòng 747, đều ghi "chỉ anh".

## Điều phải hỏi chủ dự án

1. **Trước khi có ngăn riêng, ai được dùng bản thử từ Telegram, Zalo.** Câu 246 nói "người thử". Kế hoạch (câu 192, bài T8.19) và câu 220 nói chỉ mình anh cho tới khi ngăn xong. Bản thử chạy trên máy anh, dưới tài khoản Windows của anh.
   - A. Chỉ anh, bằng mấy tài khoản thử của anh. Người khác chờ Phần 14.
   - B. Cả chị Nhi, anh Cường, nhưng lượt của họ trên bản thử không được chạy lệnh máy, không nối ứng dụng thật, chỉ model và ứng dụng giả.
   - C. Ai được khai cũng dùng đủ như anh, vì chỉ có dữ liệu mẫu.
   - Kèm theo, cùng một câu: kênh khách của bản thử nhận người lạ, hay chỉ khách thử đã khai trước.
   - Khớp Nguyên lý: A khớp trọn (P6, C8 quyết định 4, và khớp chữ chưa bị đổi của câu 220). B khớp nếu giới hạn công cụ được ép bằng code. C không khớp P6 khi chưa có ngăn.
2. **Dữ liệu thật bị dời sang đường khác (đổi ổ, khôi phục sao lưu).** Người soạn đã nêu, em thêm một phương án và một sự thật: rào này không chống được chép trộm vì tệp sổ không mã hoá.
   - A. Zero không tự mở; anh xác nhận tại máy bằng một lệnh. Lệnh có ở Phần 13; trước đó dời là kẹt.
   - B. Kho thật mở ở đường nào cũng được; đường lúc tạo chỉ để ghi nhận. Bản thử vẫn bị buộc vào đúng đường (câu 237 chỉ đòi điều này).
   - C. Như A, nhưng lệnh xác nhận làm ngay ở phần trang web (lát 1.10).
   - Khớp Nguyên lý: cả ba. Không điều nào của Nguyên lý đòi A. B khớp đúng chữ câu 237 và ít việc nhất. Nếu anh muốn biết mỗi khi dữ liệu bị dời thì C, không phải A.

Không còn điều nào khác em thấy phải hỏi. Mời người trên bản thử chỉ ở tại máy (N5), giới hạn nhịp vết người lạ, mốc neo: điều phối quyết được, chỉ cần báo anh một dòng.
