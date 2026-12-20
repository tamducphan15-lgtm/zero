---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bản sửa thiết kế số 6, chi tiết: chữ theo code sau bốn lượt kiểm an toàn, và câu 251 tới 257

Trạng thái: bản soạn lần hai, sau một lượt kiểm độc lập (`kiem-sua-thiet-ke-6.md`: dùng được sau khi sửa; 2 điểm CHẶN, 13 điểm NÊN SỬA, 13 điểm NHỎ) và bảy câu trả lời của anh (câu 251 tới 257). Lần sửa này chưa ai soát. Chưa chép vào `D:\Zero`.

Nguồn đã mở ra đọc lại:
- Bốn báo cáo kiểm an toàn ở `D:\Zero\phieu\`: `kiem-an-toan-1-6-toi-1-9.md`, `kiem-an-toan-luot-2.md`, `kiem-an-toan-luot-3.md`, `kiem-an-toan-luot-4.md`.
- Bàn giao ở `D:\Zero\phieu\`: `ban-giao-1-6b.md` tới `ban-giao-1-9g.md`, kèm các mục thêm ở cuối.
- `D:\Zero\phieu\so-tien-do.md`, các dòng 20/12.
- Code ở `D:\Zero\loi\` tại commit 1ab6188, và các bài quét ở `kiem_thu\p01\`.
- `phong-van.md` câu 234 tới 256; `nguyen-ly-ban-goc.md` (P6, P7, C8, C10); `thiet-ke-zero.md`, `ke-hoach-zero.md` (tra chữ).
- `kiem-sua-thiet-ke-6.md`, trọn.

Chỗ sửa, đều ở thư mục kế hoạch; `D:\Zero\` và `D:\Javis` không bị đụng. Số khối đếm bằng diff với bản đã khoá:
- `goc-ky-thuat.md`: 18 khối, so với `D:\Zero\goc\goc-ky-thuat.md`; khối nào cũng mang dấu "bản sửa 6".
- `phieu-viec\phieu-1-6-...md`: 3 khối (dòng "Đổi ngày"; bước 10 thu hẹp và bước 11 mới; dòng tên tệp).
- `phieu-viec\phieu-1-8-...md`: 5 khối (dòng "Đổi ngày"; bước 9, 10 mới; trích câu 254, 255, 257; dòng tên tệp; mục 9).
- `phieu-viec\phieu-1-9-...md`: 5 khối (dòng "Đổi ngày"; bước 16, 17 mới; trích câu 252, 253; một dòng trong khối được đụng; hai dòng tên tệp).
- `phieu-viec\phieu-1-10-...md`: 6 khối (dòng "Đổi ngày"; bước 9 viết lại, bước 10, 11 mới; trích câu 251; `loi\may_chu\` trong khối được đụng; khối được đọc; mục 9).
- `phieu-viec\phieu-1-11-...md`: 4 khối (dòng "Đổi ngày"; bước 6, 7, 8 mới; khối được đọc; mục 9).
- `phieu-viec\danh-sach-lat.md`: 3 khối, so với `D:\Zero\goc\danh-sach-lat.md`: ba dòng ghi chú của bản sửa 5 thêm câu sửa; khối ghi chú mới; ba dòng lát (1.8 thêm câu 255, 1.9 thêm câu 252, 253, 1.10 thêm câu 251).
- Tệp mới: `sua-thiet-ke-6.md`, tệp này.
- Không sửa: `phong-van.md` và `phu-cau-tra-loi.tsv` (điều phối giữ; `phong-van.md` hiện có bảy câu mới ở cuối), `thiet-ke-zero.md`, `ke-hoach-zero.md`, `nguyen-ly-ban-goc.md`, phiếu 1.7.

Thứ tự chọn khi vênh: Nguyên lý, câu trả lời của anh, thiết kế và kế hoạch đã duyệt, rồi mới tới quyết định kỹ thuật và code. "NKT" là trang Nền kỹ thuật `goc-ky-thuat.md`. "KS6" là báo cáo kiểm bản sửa 6.

## 1. Từng đường của bốn lượt kiểm: đóng ở đâu, chữ ở đâu

| Điểm | Đóng bằng gì, ở phiên nào | Chữ của bản sửa 6 |
|---|---|---|
| L1 tới L7 (lượt một) | Mười một phiên 1.6b tới 1.9e; lượt hai chạy lại từng đường | Đã có chữ từ bản sửa 5; bản này sửa chỗ chữ cũ còn nói khác code |
| M1. Ngữ cảnh có dấu thật của Chủ lấy bằng hàm công khai | 1.9f: lớp `LoiDangNhap` mang `mo_phien`; `mo_so_nguoi` trả (Sổ người, lối đăng nhập); mỗi gốc một lần mở lối riêng trong một tiến trình | NKT mục 2, đoạn mới "Dấu niêm gắn gốc, lối đăng nhập, một gốc một Sổ người"; gạch "Lối mở của Sổ người" |
| M2. Dấu không gắn với gốc | 1.9f; phiên ngắn lát 1.6 (kho khoá, công cụ khôi phục); phiên ngắn lát 1.7 (thùng rác) | NKT đoạn mới, gạch đầu; gạch kho khoá, quyền tệp, thùng rác |
| M3. Ghi cấu hình bằng tên tệp viết khác | 1.9f | NKT mục 2, "Tệp cấu hình" |
| M4. Dấu nằm trong chữ in ra | 1.9f: ô `dau` không hiện trong chữ in ra; phép kiểm đòi đúng đối tượng | NKT đoạn mới, gạch hai; khối Kiểu M1 |
| M5. Khách xin xoá với mã khách bịa | 1.9f: chỉ dòng mà ô người là đúng khách đó | NKT M8, xoá chữ; câu 256 |
| Lượt hai, NÊN SỬA 1 (mời, đặt cấp từ ngoài) | 1.9f | NKT đoạn mới; M1; câu 256 |
| Lượt hai, NÊN SỬA 2 (sổ đã ký hạ về chưa ký; hạ số khuôn) | Chưa đóng: lát 1.10 một nửa, phiên 1.8f | NKT M8 "Mốc cuối"; phiếu 1.10 bài 10b; phiếu 1.8 bước 9 |
| Lượt hai, NÊN SỬA 3 (thư mục chìa dùng chung) | Chưa đóng: phiên 1.6f | NKT mục 1; phiếu 1.6 bước 11 gạch (d) |
| Lượt hai, NÊN SỬA 4 (`don_rac` nhận vật giả) | Phiên ngắn lát 1.7 | NKT đoạn mới và "Thùng rác" |
| Lượt hai, NÊN SỬA 5 (các lối không đòi người) | 1.9f, 1.9g; ô `nd` của `KhoKhoa` còn công khai | Danh sách hở; phiếu 1.6 bước 11 gạch (f) |
| Lượt hai, NÊN SỬA 6, 7, 8 | Chưa đóng: lát 2.1; phiên che 1.8h; bài ở lát 1.10, 1.11 | Danh sách hở; `danh-sach-lat.md` |
| V1 tới V4 (lượt ba) | 1.9g | NKT đoạn mới; "Gốc dữ liệu"; "Tệp cấu hình" |
| Lượt bốn, N1 | b17255f | NKT gạch "Lối mở của Sổ người" |

## 2. Trang Nền kỹ thuật: 18 khối

| Khối | Ở đâu | Nội dung |
|---|---|---|
| 1 | Mục 1, cuối đoạn "Phần giữ chìa" | Hai phiên 1.6e, 1.6f; dấu của tệp chìa (thu so cả đường, that chỉ so dấu); đường tạo lần đầu không cần người |
| 2 | Mục 2, sơ đồ thư mục | `loi\may_chu\` (điều phối đã nhận), gồm bước cài đặt |
| 3 | Mục 2, câu mở các đoạn bản sửa 5 | Nói chỗ ghi "bản sửa 6" là gì |
| 4 | Mục 2, "Gốc dữ liệu" | Hai gạch chéo; đúng từng chữ; `KhongMo` hoặc `KhoLa`; câu 251 |
| 5 | Mục 2, "Kho thật và kho thử" | `la_kho_thu` chỉ trả lời trên đúng đối tượng; cửa khách của kho thử đóng; việc đổi sổ theo câu 252, 253 (code chưa làm, phiên 1.9h) |
| 6 | Mục 2, tệp đổi khuôn | Bước 0003 theo code; kho khuôn 2 nâng lên; chỗ hở |
| 7 | Mục 2, khối bảng `vet_moc` | Vân tay cuối là chữ rỗng ở mốc số 0 |
| 8 | Mục 2, "Ai mở được kho nào" | Kho khoá; lối mở của Sổ người và đường tạo lần đầu của khoá của lõi; quyền tệp; dấu niêm |
| 9 | Mục 2, đoạn mới, cùng khối với câu thêm ở "Tệp cấu hình" | Tám gạch |
| 10 | Mục 2, "Thùng rác" | So gốc; `don_rac` chỉ nhận Sổ vết thật |
| 11 | Mục 6.0 | Đoạn giới thiệu bản sửa 6 |
| 12 | M1, sáu dòng liền nhau | Cổng một ngăn; nhịp vết của người lạ; mời, đặt cấp, tạo bộ não (câu 252, 253, 256); khoá của lõi (bốn khoá con); ô `dau`; ai mở xem được gì |
| 13 | M1, khối Kiểu, ô `dau` | Kiểu là chu |
| 14 | M1, hàm của Sổ người thật | `mo_phien` thuộc lối đăng nhập |
| 15 | M8, xoá chữ | Lối khách xin xoá; câu 256 |
| 16 | M8, dòng giữ 5 năm | Loại xoa, câu 255 (code chưa làm, phiên 1.8g); hệ quả với dòng xoa của lần rút gọn |
| 17 | M8, mốc cuối | Bốn ca; neo ở thư mục chìa; câu 254 |
| 18 | M8, che theo đích | Hai ngoại lệ; mẫu còn sót; hạn của phiên che |

Về khối 13: khối Kiểu đã có dòng `dau?` từ bản sửa 5, nhưng ghi kiểu van_tay; code và bảng trường của bài là chu. Dòng tả "Trả ra `NguCanhNguoi`" trước nay thiếu `dau?`, đã thêm. Một chỗ chữ cũ nữa sai so với code, sửa ở khối 12: `dung_chu_dau_tien` không nhận khoá băm, chỉ nhận `ky`.

Ba chỗ NKT nay nói điều code CHƯA làm, mỗi chỗ ghi rõ phiên sửa: câu 252, 253 (phiên 1.9h), câu 255 (phiên 1.8g), khoá con thứ tư và đường tạo lần đầu (phiên 1.6f).

## 3. Báo cáo kiểm bản sửa 6: từng điểm xử ở đâu

| Điểm | Đã xử thế nào | Ở đâu |
|---|---|---|
| C1. Tệp chìa so cả đường làm kho thật dời ổ là không mở | Dấu thu so cả đường (câu 237); dấu that chỉ so dấu (câu 248). Thêm bài "kho thật dời thư mục, giữ thư mục chìa, kho khoá vẫn mở" | NKT khối 1; phiếu 1.6 bước 11 gạch (d); `danh-sach-lat.md` |
| C2. Ai tạo kho khoá và tệp chìa khi chưa có người | Hàm cài đặt của `khoa_loi.py` là đường duy nhất không cần người: chỉ khi chưa có Chủ, chưa có kho khoá hay kho khoá trống, chưa có tệp chìa; có bài bốn ca và bài quét. Bước cài đặt là một tệp riêng ở `loi\may_chu\`; `dung\chay.py` chỉ đọc cờ và gọi. Kho hệ thống không do bước cài đặt tạo | NKT khối 1, 8, 9; phiếu 1.6 bước 11 gạch (b), (c); phiếu 1.10 gạch 9g, 9b, bài 10h, 10k |
| S1. Phiếu 1.11 không làm được trong khối tệp | Thêm phiên nối 1.9i trước lát 1.11: hàm hẹp của `LoiDangNhap` | Phiếu 1.9 bước 17; phiếu 1.11 bước 7, 8 |
| S2. Đường dẫn cấp lại như một lối mở phiên | Bỏ; đường dẫn chỉ cho đặt mật khẩu mới, hai lớp vẫn đòi (câu 61) | Phiếu 1.11 bước 6 |
| S3. Lần chạy đầu chưa có Chủ | Trạng thái chưa có Chủ; hàm dựng Chủ của lối khởi động | Phiếu 1.10 gạch 9d; phiếu 1.11 bước 6 |
| S4. Bài "ngoài `mo.py` không tệp nào nối SQLite" | Thêm, quét mọi thư mục sản phẩm cộng `dung\chay.py` | Phiếu 1.10 bài 10e |
| S5. Giới hạn nhịp | Đặt trước lời gọi `nhan_dien`; hai trần và trần theo địa chỉ; mã phiên bịa | Phiếu 1.10 gạch 9k |
| S6. Tách phiên | 1.10a tới 1.10d; 1.6e và 1.6f | Phiếu 1.10 bước 11; phiếu 1.6 bước 10, 11 |
| S7. Bốn lỗ của mốc neo | (a) bỏ ngoại lệ lần đầu; (b) khoá theo sổ, thứ tự đọc; (c) tầng kho ghi đường tệp neo vào `Kho`, Sổ vết tự dùng; (d) mất tệp neo theo câu 254, có lệnh cứu. Neo không mang đường gốc; ca hạ số khuôn đòi đúng triệu chứng | Phiếu 1.8 bước 9 |
| S8. Câu 4 phải có trước 1.8f | Anh đã trả lời: câu 254 | NKT khối 17; phiếu 1.8 bước 9 |
| S9. Trang tóm tắt, mục hỏi | Mục hỏi thay bằng "Anh đã trả lời ở câu 251 tới 257"; không còn nhãn P7 | `sua-thiet-ke-6.md` |
| S10. Ba dòng hở nói nhẹ | Sửa cả ba, thêm dòng "mở thẳng tệp dữ liệu" | `sua-thiet-ke-6.md` nhóm 1, 2 |
| S11. Ba dòng hở sót | Thêm: dòng kết quả sau việc; thùng rác tin lời về người tạo; phép xét chủ tệp chưa chạy thật | `sua-thiet-ke-6.md` nhóm 2, 3, 6; `danh-sach-lat.md` |
| S12. Ba lựa chọn làm thay anh | Câu 256 xác nhận hai; điều thứ ba nói rõ ở trang tóm tắt | `sua-thiet-ke-6.md` |
| S13. Mật khẩu, mã và nhật ký | Thêm luật và bài | Phiếu 1.11 bước 7; phiếu 1.10 gạch 9h |
| N1 | Thêm nhánh `KhoLa` | NKT khối 4 |
| N2 | "Việc của chính mình thì vẫn làm được" | NKT khối 5; trang tóm tắt |
| N3 | "ba bài quét" thành hai | NKT khối 9; tệp này |
| N4 | Lời chú cũ đầu `loi\vet\so.py` | Giao phiên 1.8g, phiếu 1.8 bước 10 |
| N5 | Bài quét kê thêm `mo_so_nguoi`, `dung_chu_dau_tien` | Phiếu 1.10 bài 10b |
| N6 | Không viết tên lối mở riêng của Sổ người ở tệp của lát 1.10 | Phiếu 1.10 bài 10e |
| N7 | Gói không có tệp `__init__` | Phiếu 1.10, 1.11 mục 7 |
| N8 | Ghi rõ bản chép có đặt `core.hooksPath` | Mục 8 |
| N9, N10 | Trang tóm tắt bỏ tên hàm, thêm tên phần, trỏ danh sách mẫu che về báo cáo lượt hai | `sua-thiet-ke-6.md` |
| N11 | `dong_dau` thiếu gốc: ghi để điều phối cân nhắc gộp vào phiên ngắn lát 1.3 | `danh-sach-lat.md`; trang tóm tắt |
| N12 | Hạn của phiên che | NKT khối 18; `danh-sach-lat.md` |
| N13 | Lối ký lại | Điều phối đã chốt: không có lối ký lại; kho thử chưa ký thì tạo lại | Phiếu 1.10 bài 10h; NKT khối 17; `danh-sach-lat.md` |

Dòng "Thành viên bỏ hội thoại của người khác vào thùng rác bằng cách khai mình là người tạo" đã xét theo lời điều phối. `bo_vao_rac` đúng là nhận ô người tạo do bên gọi đưa. Nhưng KHÔNG phải đóng trước lát 1.10, và không đóng được ở tầng kho hôm nay:
- Tầng kho chưa có bảng nội dung nào ghi ai tạo ra món; với tệp thì không có dòng nào để tra, với hội thoại thì bảng `hoi_thoai` chưa có (hôm nay bỏ một hội thoại là bị từ chối "sổ không có").
- Sàn của tầng kho (chỉ món của bộ não mình, khách không bỏ, bộ não chỉ cấp chu) không bị vượt.
- Khai gian không cho thêm quyền lấy lại nào: người đã xoá vốn lấy lại được. Cái mất là quyền lấy lại của người tạo thật, trong 30 ngày, và Quản lý, Chủ vẫn lấy lại được.
- Trước Phần 14 chỉ Chủ dùng; lát 1.10 không có đường nào gọi thùng rác.
Đóng ở lát 2.2 (ai được bỏ món của người khác) và lát 5.12 (tra người tạo từ dòng thật). Không giao phiên ngắn lát 1.7.

## 4. Các phiên mới và phiếu của chúng

| Phiên | Phiếu, bước | Việc | Tệp | Bài, nhãn |
|---|---|---|---|---|
| 1.9h | 1.9, bước 16 | Câu 253: `tao_bo_nao` trên kho thật chỉ tại máy. Câu 252: trên kho thử Chủ khoá người, thu hồi lối vào từ ngoài | `loi\nguoi\so.py`; bài `test_cong_mot_ngan.py`, `test_lot_moi_luot_hai.py`, `conftest.py` | T1.37; nhãn câu 252, 253 |
| 1.8g | 1.8, bước 10 | Câu 255: loại xoa giữ 5 năm; sửa lời chú cũ | `loi\vet\so.py`; bài `test_rut_gon_vet.py` | T1.32; nhãn câu 255 |
| 1.6f | 1.6, bước 11 | `khoa_loi.py` bốn khoá con; lối mở riêng; đường tạo lần đầu; dấu của tệp chìa; hàm soát | `khoa_loi.py`, `mo.py`, `chia.py` (phần đọc, ghi tệp), `kho_khoa.py`, `noi.py`; bài kho khoá | T1.36, T1.16 |
| 1.9i | 1.9, bước 17 | Hàm hẹp của `LoiDangNhap`; hạn và thu hồi phiên; dòng dang_nhap; bảng mới | `loi\nguoi\so.py`, `bang.py`; `loi\kho\doi\he_thong\0004_dang_nhap.sql`; bài mới `test_loi_dang_nhap.py` | T1.1, T1.37 |
| 1.6e | 1.6, bước 10 | Hai hàm gói, bóc chìa; bỏ chìa giả; chạy lại nhóm bài kho khoá bằng chìa thật | `chia.py`, `test_kho_khoa.py` | T1.36; nhãn câu 240, 235 |
| 1.10a tới 1.10d | 1.10, bước 11 | Bốn phiên của lát 1.10 | Kê trong phiếu | T1.2, T1.9, T1.25, T1.26; nhãn câu 251 |
| 1.11 | 1.11 | Đăng nhập và hai lớp | Như phiếu | T1.4, T1.5 |
| 1.8f | 1.8, bước 9 | Mốc neo và lệnh cứu nhận lại (câu 254, 257) | `loi\vet\`; khối thêm trước phiên | T1.6; nhãn câu 254, 257 |

Ghi chú cho từng phiên:
- 1.6f chạy TRƯỚC 1.6e. Hôm nay `chia.py` và các tệp bài kho khoá chưa có tên tắt, nên 1.6f sửa được phần đọc, ghi tệp chìa mà không cần nới móc; bài dùng chìa giả đang có. Sau 1.6e, hai tệp có tên tắt không phải mở lại.
- 1.9i: hạn phiên tính từ ô `luc_cuoi` đã có, không đổi hợp đồng. Bảng mới đứng ngoài hợp đồng như `bo_nao_mac_dinh`; khuôn bảng ghi vào bàn giao để lần khoá kế đưa vào NKT.
- Lát 1.10 không tự mở phiên (điều phối đã nhận). Bước cài đặt, lối khởi động, cửa vào đều ở `loi\may_chu\`.
- 1.8f: neo là tệp trong thư mục chìa (điều phối đã nhận cách A). Lệnh cứu theo câu 257: ở cổng tại máy có chìa tại máy, VÀ mật khẩu của Chủ so với băm đã lưu; không đòi mã hai lớp; không đi qua đăng nhập, vì sổ của kho hệ thống lệch thì không ghi được vết. Cách làm được chọn để không mở thêm lối không người nào ngoài đúng việc so mật khẩu: lệnh cứu là một hàm hẹp nữa của `LoiDangNhap`; nó nhận dấu hiệu tại máy và một hàm so do tầng đăng nhập đưa, tự đọc băm của Chủ trong sổ, đúng thì mới nhận lại. Băm không ra khỏi Sổ người; không có lối đọc băm riêng. Cách kia (một lối đọc băm riêng cho lối khởi động) bị loại vì nó trao băm cho một tầng nữa. Hệ quả về thứ tự: băm mật khẩu chỉ có từ lát 1.11, nên 1.8f chạy SAU phiên 1.9i và SAU lát 1.11, trước lát 2.10; phép kiểm neo chỉ bật khi lệnh cứu đã có, tức hai thứ vào kho code trong cùng một lần ghi git. Nút bấm trên trang là lát 13.2.
- Giới hạn thật của mốc neo: cùng một tài khoản Windows thì ai ghi được cả gốc dữ liệu lẫn thư mục chìa vẫn phát lại được cả hai.

## 5. Điểm chờ điều phối còn lại

Các điểm điều phối đã quyết sau lượt kiểm (thư mục `loi\may_chu\`; lát 1.10 không tự mở phiên; nơi cất neo; phiên nối cho tầng đăng nhập) không kê lại.

| Điểm | Nguồn | Đề nghị |
|---|---|---|
| Quên mật khẩu đúng lúc sổ của kho hệ thống lệch neo | Câu 257; phiếu 1.11 bước 4 (lệnh cứu quên mật khẩu) | Lệnh cứu quên mật khẩu cũng phải ghi vết nên cũng kẹt. Phiên 1.8f nêu trong bàn giao; nếu phải đổi thứ anh thấy thì hỏi anh |
| Loại xoa giữ 5 năm gồm cả dòng của lần dọn thùng rác | Câu 255; `LOAI_GIU_LAU` | Nhận: cùng một loại vết, giữ lâu hơn là phía an toàn; trang tóm tắt có báo anh |
| Nhịp đẩy neo | Phiếu 1.8 bước 9 | Phiên 1.8f đo rồi đề nghị; mặc định mỗi lần mốc đổi |
| Hai gốc thật dùng chung một thư mục chìa | KS6 C1 | Bàn giao 1.6f nêu; cấm hay nhận là hở |
| `dong_dau` thiếu gốc | Lượt ba, bốn; KS6 N11 | Cân nhắc gộp vào phiên rất ngắn của lát 1.3 |
| Khuôn các bảng của tầng đăng nhập chưa có trong NKT | Phiếu 1.9 bước 17 | Bàn giao 1.9i đưa khuôn; lần khoá kế ghi vào NKT |
| Đọc dấu kho hệ thống không qua phép xét quyền tệp | Bàn giao 1.6b | Nhận: lối khởi động mở kho hệ thống trước, có xét quyền tệp |
| Trang trống sau khi bỏ chữ, ngoài Sổ vết | Bàn giao 1.6c, 1.8d | Lát đầu tiên xoá dòng ngoài Sổ vết tự bật; đã ghi vào `danh-sach-lat.md` |
| Quyền tệp chưa xét hết; phép xét chủ tệp chưa chạy thật | Bàn giao 1.6d; lượt hai bảng 2 | Danh sách hở; lát 1.10 (bước cài đặt), lát 1.15 |
| Nhãn câu 94 cho bài token cá nhân | Bàn giao 1.6d | Phiên 1.6f gắn nếu lời giao việc cho |
| Che tới hết dòng làm vết kém đọc | Bàn giao 1.8e | Lát 5.10 xem lại khi có màn hình |
| Bài quét dấu niêm để cây bản giả đứng ngoài | Bàn giao 1.9e | Nhận; lát 1.10 có bài "không nhập bản giả" |
| Tiến trình kiểm 18196 bị treo | Sổ tiến độ 16:25, 16:50 | Không thuộc Zero; hết khi máy khởi động lại |

## 6. Câu 251 tới 257: luật nằm ở đâu

| Câu | Luật | Code | Chữ |
|---|---|---|---|
| 251 | Dữ liệu chỉ trên ổ đĩa của máy | Đã đúng (`noi.py`) | NKT khối 4; phiếu 1.10 gạch 9a, bài 10j |
| 252 | Kho thử: Chủ khoá người, thu hồi lối vào từ ngoài; còn lại tại máy | Chưa: phiên 1.9h | NKT khối 5, 12; phiếu 1.9 bước 16 |
| 253 | Kho thật: tạo bộ não chỉ tại máy | Chưa: phiên 1.9h | NKT khối 5, 9, 12; phiếu 1.9 bước 16 |
| 254 | Sổ cũ hơn neo hay mất tệp neo: dừng, Chủ nhận lại tại máy, có vết | Chưa: phiên 1.8f | NKT khối 17; phiếu 1.8 bước 9 |
| 257 | Nhận lại bằng lệnh cứu tại máy: chìa tại máy và mật khẩu của Chủ, không đòi hai lớp | Chưa: phiên 1.8f | NKT khối 17; phiếu 1.8 bước 9 |
| 255 | Loại xoa giữ 5 năm | Chưa: phiên 1.8g | NKT khối 16; phiếu 1.8 bước 10 |
| 256 | Khách xin xoá: phần còn lại bắt buộc ở Phần 12; mời, đặt cấp chỉ tại máy | Phần hai đã đúng; phần một là điều kiện mở của lát 12.18 | NKT khối 9, 12, 15; `danh-sach-lat.md` |

## 7. Thứ tự

**Danh sách phiên từ nay tới hết lát 1.11.** Mỗi lúc một phiên.

| Số | Việc | Chạy được ngay? |
|---|---|---|
| 1 | Điều phối soát lần sửa này, anh duyệt, lần khoá một (dưới) | Ngay |
| 2 | Phiên 1.9h (`dang-lam.md` đang trỏ phiếu 1.9) | Ngay |
| 3 | Phiên 1.8g (đổi `dang-lam.md` sang phiếu 1.8) | Ngay |
| 4 | Phiên 1.6f (đổi sang phiếu 1.6) | Ngay |
| 5 | Phiên 1.9i (đổi sang phiếu 1.9) | Ngay |
| 6 | Lần khoá hai: bảng phủ thêm lát và mã bài cho câu 252, 253, 255 | Ngay sau số 5 |
| 7 | Phiên 1.6e (đổi sang phiếu 1.6) | CHỜ anh nới móc an toàn |
| 8 | Điều phối soát kết quả nhóm bài kho khoá chạy bằng chìa thật | Sau số 7 |
| 9 | Phiên 1.10a | Sau số 7 (câu 240: chưa nới thì dừng trước lát 1.10) |
| 10 | Phiên 1.10b | Sau số 9 |
| 11 | Phiên 1.10c | Sau số 10 |
| 12 | Phiên 1.10d, `lat 1.10` xanh | Sau số 11 |
| 13 | Lát 1.11 | Sau số 12 và số 5 |

Sau lát 1.11 (và sau phiên 1.9i), trước lát 2.10: phiên 1.8f. Trước lát đầu tiên ghi chữ do người gõ vào vết: phiên che 1.8h. Trước lát 2.1: phiên rất ngắn của lát 1.3.

**Lần khoá một. Vào `D:\Zero\goc\`** (bốn tệp, rồi ghi lại bốn dòng tương ứng của `goc\van-tay.txt`):
- `goc-ky-thuat.md`;
- `danh-sach-lat.md` (nguồn ở `phieu-viec\`);
- `phong-van.md` (đã có câu 251 tới 257);
- `phu-cau-tra-loi.tsv`, sau khi thêm bảy dòng ở bảng dưới.

**Vào `D:\Zero\phieu\`** (năm phiếu, ba tài liệu):
- `phieu-1-6-...`, `phieu-1-8-...`, `phieu-1-9-...`, `phieu-1-10-...`, `phieu-1-11-...`;
- `sua-thiet-ke-6.md`, tệp này, `kiem-sua-thiet-ke-6.md`.

**Dòng `phu-cau-tra-loi.tsv` phải thêm.** Năm cột: Câu, Tên câu trả lời, Loại, Lát việc, Bài kiểm. Cột Loại của cả bảy dòng là `sản phẩm`. Ở lần khoá một, cột lát chỉ trỏ lát chưa chạy, để bài T1.20 không đỏ.

| Câu | Tên câu trả lời | Lát việc; Bài kiểm ở lần khoá một | Phiên gắn nhãn | Sau phiên đó thành |
|---|---|---|---|---|
| 251 | Dữ liệu chỉ trên ổ đĩa của máy, không ổ mạng | 1.10; T1.9 | 1.10a | không đổi |
| 252 | Bản thử: Chủ khoá người, thu hồi lối vào từ xa; còn lại tại máy | 8.2; T8.1 | 1.9h | 1.9, 8.2; T1.37, T8.1 |
| 253 | Tạo bộ não trên Zero thật chỉ tại máy | 10.2; T10.1 | 1.9h | 1.9, 10.2; T1.37, T10.1 |
| 254 | Sổ vết cũ hơn mốc hoặc mất tệp mốc: dừng, Chủ nhận lại tại máy | 13.2; T13.1 | 1.8f | 1.8, 13.2; T1.6, T13.1 |
| 255 | Dòng vết xoá chữ, rút gọn giữ 5 năm | 13.3; T13.5 | 1.8g | 1.8, 13.3; T1.32, T13.5 |
| 256 | Xác nhận: khách xin xoá làm nốt ở Phần 12; mời, đặt cấp chỉ tại máy | 12.18, 1.14; T12.9, T1.29 | không phiên nào trước Phần 12 | không đổi |
| 257 | Lệnh cứu nhận lại sổ vết: chìa tại máy và mật khẩu của Chủ | 13.2; T13.1 | 1.8f | 1.8, 13.2; T1.6, T13.1 |

Sau lần khoá một, tầng `lat` đỏ đúng ba dòng nhãn, vì dòng lát của `danh-sach-lat.md` đã có câu mới mà bài chưa mang nhãn: lát 1.8 (câu 255), lát 1.9 (câu 252, 253). Hai phiên 1.8g, 1.9h làm xanh lại. Câu 254, 257 chưa đưa vào dòng lát 1.8, để lát 1.8 không đỏ suốt từ nay tới phiên 1.8f; điều phối thêm ngay trước phiên đó.

**Bài đọc chữ từ `goc\`** (đã tìm chữ `goc` trong `D:\Zero\kiem_thu` và `D:\Zero\dung`):
- `kiem_thu\p01\hop_dong\test_hop_dong_truong.py`, `test_m5_m8_truong.py`, `test_m5_m8_sua_4.py` đọc `goc\goc-ky-thuat.md` theo các câu mốc (các danh sách đóng, đoạn "Phạm vi bị cấm", hai bảng công cụ, đoạn "Tên công cụ thật"). Bản sửa 6 không đụng đoạn nào trong đó và không viết câu mốc nào ở phía trước. Bảng trường của bài là bảng chép tay.
- `dung\gac.py`: vân tay mọi tệp của `goc\`; khuôn, câu trích, dòng danh mục và số mục của phiếu; khối được đụng của mục 7; dòng lát của `danh-sach-lat.md`. Câu trích mới ở bốn phiếu chép nguyên dòng của `phong-van.md` bằng script.
- `dung\phu.py`, `dung\phieu.py`, `dung\kiem.py`: bảng phủ và danh sách lát.
- `kiem_thu\p01\gac\`, `kiem_thu\p01\kho\test_phu.py`: dùng kho mẫu riêng; `test_phu.py` còn đọc `goc\` thật.
- Các tệp bài khác có chữ `goc` chỉ dùng nó làm tên biến hay tên thư mục đứng ngoài bài quét.

**Khối tệp điều phối thêm vào phiếu, ngay trước phiên cần:**
- Trước 1.8f, vào phiếu 1.8, mục 7, khối được đụng:

```
- Riêng phiên nối 1.8f (bản sửa thiết kế số 6, mốc neo và lệnh cứu), thêm: `loi\kho\mo.py`, `loi\kho\noi.py`, `loi\kho\quyen_tep.py`, `loi\nguoi\so.py`, `loi\nguoi\dang_nhap\`, `may_chu\duong\tai_khoan\`, `loi\may_chu\`, `dung\chay.py`, `kiem_thu\p01\kho_du_lieu\`, `kiem_thu\p01\nguoi\`, `kiem_thu\p01\khung\`, `kiem_thu\p01\dang_nhap\`
```

- Trước 1.8f, thêm câu 254, 257 vào dòng lát 1.8 của `danh-sach-lat.md` (khoá lại `goc\`).
- Khối của 1.9i đã nằm sẵn trong phiếu 1.9 (hai tệp). Không gỡ dòng nào sau khi phiên xong.

## 8. Đã soát bằng máy

- Chạy ngày 20/12/2026 trên một bản `git clone` mới của `D:\Zero` (commit 1ab6188) ở `...\scratchpad\s6b\`, bằng `python.exe` của `D:\Zero\.venv`, không dùng `uv`, lệnh nào cũng có giới hạn thời gian. Bản chép được đặt `core.hooksPath` như kho thật; không đặt thì một bài về móc git đỏ, như người kiểm đã gặp.
- Chép vào `goc\`: `goc-ky-thuat.md`, `danh-sach-lat.md`, `phong-van.md` hiện tại, `phu-cau-tra-loi.tsv` cộng đúng sáu dòng ở mục 7; ghi lại vân tay. Chép năm phiếu vào `phieu\`.
- `pytest -m "not cham"` (thư mục tạm trong bản chép): "1587 passed in 61.24s". Không bài nào đỏ. 61 giây vượt trần 60, nên `dung\kiem.py ghi` ở bản chép này sẽ báo đỏ VÌ GIỜ; lần đối chứng trước của người soạn, trên một bản chép chưa sửa gì ở cùng loại thư mục tạm, ra 65 giây; người kiểm đo được 62 giây. Kho thật trên ổ D chạy 37 giây theo sổ tiến độ. Em không chạy lệnh nào trong `D:\Zero`.
- `dung\gac.py ghi`: "Bộ gác tầng ghi: xanh."
- `gac.kiem_phieu` cho mười lăm phiếu 1.1 tới 1.15: sạch. `gac.phieu_chua_toi`: không dòng nào. `gac.kiem_van_tay_goc`: sạch.
- Khối được đụng đọc bằng `gac.pham_vi`: phiếu 1.10 ra `may_chu/khung/`, `web/manh/_khung/`, `loi/may_chu/`, `dung/chay.py`, `kiem_thu/p01/khung/`; phiếu 1.11 không đổi; phiếu 1.9 thêm đúng hai tệp của 1.9i; phiếu 1.6, 1.8 không đổi.
- `gac.gac_lat` cho lát 1.6, 1.7: không dòng nào ngoài dòng "phạm vi" (do tệp chưa ghi vào git trong bản chép). Lát 1.8: "câu 255 chưa có bài gắn nhãn". Lát 1.9: "câu 252 chưa có bài gắn nhãn", "câu 253 chưa có bài gắn nhãn". Đúng ba dòng đã báo ở mục 7.
- Gạch dài và gạch vừa: 0 trên mọi tệp đã sửa hay tạo (đếm bằng script).
- Không đưa đường mạng nào xuống hệ tệp. Không để lại tiến trình nào. Bản chép đã xoá.
- Sau câu 257 (lần sửa ba): không chạy lại pytest, vì chỉ chữ của phiếu 1.8, phiếu 1.10, NKT và `danh-sach-lat.md` đổi và bản chép đã xoá. Đã soát lại bằng hàm của bộ gác trên một thư mục tạm chỉ gồm `goc\` và `phieu\`: mười lăm phiếu sạch, khối được đụng của phiếu 1.8 không đổi, ba dòng trích câu 254, 255, 257 của phiếu 1.8 đúng nguyên văn `phong-van.md`; gạch dài, gạch vừa vẫn 0. Dòng tsv thứ bảy (câu 257) chưa qua pytest.
- Chưa thử: móc pre-commit thật của `D:\Zero`; lần khoá thật; bất kỳ phiên code nào; bất kỳ ca vượt rào nào.

## 9. Chỗ hở và chỗ chưa chắc

Danh sách hở đã nhận nằm ở MỘT chỗ: `sua-thiet-ke-6.md`, mục "Chỗ hở đã nhận", sáu nhóm. Nó thay danh sách ở mục 8 của `sua-thiet-ke-5-chi-tiet.md`. Ánh xạ từ tên kỹ thuật sang nhóm:

| Tên kỹ thuật | Nhóm | Đóng ở |
|---|---|---|
| Nối thẳng tệp SQLite; `noi_tho` cùng `doc_chia` | 1 | Phần 14 |
| Đọc khoá dấu trong bộ nhớ; gán đè `kiem_dau`, `_cong`, `ngan_da_xong`; `_them_phien`, `_CHI_LUC_MO_SO`, `_SO_CUA_LOI`, `_nguoi_mo_kho`, `_kho`; bỏ trigger `ve_kho`; ghi thẳng bảng `vai`; tiến trình con | 1 | Phần 14 |
| `dong_dau` là hàm công khai, gọi thiếu gốc | 1 | Phiên ngắn lát 1.3 nếu điều phối chọn; không thì Phần 14 |
| `nhan_dien` tin dấu hiệu | 1 | Bài quét ở lát 1.10; kín hẳn Phần 14 |
| Bài quét theo tên; `dung\` ngoài bài quét | 1 | Lát 1.10 thêm `dung\chay.py` |
| `KhoKhoa.nd` công khai | 1 | 1.6f nếu kịp, không thì lát 2.10 |
| `xuat` còn mang ô `dau` | 1 | Phiên rất ngắn lát 1.3, trước lát 2.1 |
| Dấu không có hạn | 2 | Bài ở lát 1.10, 1.11; xét lại ở lát 3.1 |
| `ThuXem` do nơi gọi điền | 2 | Từng lát có bảng nội dung, từ Phần 5 |
| `bo_vao_rac` nhận ô `nguoi_tao` do bên gọi đưa | 2 | Lát 2.2, lát 5.12 |
| `ghi`, `bao` mang tên người khác | 2 | Lát 2.1 đề nghị, trước lát 2.10 |
| Quyền xem chưa xét nhóm | 2 | Lát 8.3 |
| Chủ là quản trị Windows | 2 | Không đóng bằng code |
| Sổ vết chưa ký | 3 | 1.6e, 1.6f và lát 1.10 |
| Bốn ca của mốc | 3 | 1.8f, trước lát 2.10 |
| Sổ người chưa có dòng kết quả sau việc | 3 | Lát 1.14 hoặc 2.1 đề nghị |
| Giờ do bên gọi đưa (`don_rac`, `rut_gon`, `xoa_chu`) | 3 | Lát 13.3 |
| `khach_xin_xoa` chỉ dòng của đúng khách | 3 | Lát 12.18, điều kiện mở (câu 256) |
| Xoá `he_thong.sqlite` rồi `dung_chu_dau_tien` | 3 | 1.8f nếu kịp; Phần 14 |
| Hàm che: các mẫu của lượt hai NÊN SỬA 7 và bàn giao 1.8e | 4 | Phiên che 1.8h; lát 12.10; lát 4.2 |
| Kho thử: chép tay `tep\`; dán khoá thật; cùng tài khoản Windows; thư mục chìa dùng chung | 5 | 1.6f; lát 6.1; Phần 14 |
| Quyền tệp chưa xét hết; phép xét chủ tệp chưa chạy thật; nhánh Linux | 6 | Lát 1.10 (bước cài đặt), lát 1.15 |
| Vân tay code băm tệp trên đĩa | 6 | Phần 14 |

Chưa chắc:
- Lần sửa này chưa ai soát.
- Người soạn không chạy ca vượt rào nào; chỉ đọc code và báo cáo.
- Ba phiên theo câu 252, 253, 255 chưa chạy; NKT đang nói trước code ở ba chỗ đó, có ghi rõ.
- Thiết kế mốc neo và lệnh cứu chưa qua người kiểm an toàn nào. Lệnh cứu là một hàm hẹp của lối đăng nhập làm việc của Chủ mà không có phiên, chỉ dựa vào chìa tại máy và phép so mật khẩu: cần kiểm an toàn soát khi phiên 1.8f xong.
- Đường tạo lần đầu của `khoa_loi.py` là một lối không đòi người được TẠO tệp. Cái giữ là ba điều kiện trạng thái và bài quét; kiểm an toàn nên soát sau phiên 1.6f.
- Phiên 1.9i thêm khá nhiều hàm vào `LoiDangNhap`; có thể không vừa một phiên, khi đó dừng giữa chừng và tách.
- 1.6f chạy trước 1.6e bằng chìa giả của bài: phần dấu của tệp chìa chỉ được thử với chìa thật ở 1.6e.
- Năm dòng cũ còn tên tắt của cơ chế giữ chìa của Windows (theo bản sửa 5) không bị đụng. Em không đếm lại bằng lệnh tìm chữ, vì lệnh đó phải chứa chính tên tắt.
