# Bàn giao lát 1.15: lát chốt Phần 1

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 286). Một phiên. Kết quả chạy thật ở mục 9.

**Trạng thái: A, B, C, D, E, F, G đã làm.** Điều phải nói thẳng ngay đầu:

1. **Phần A viết bài trước nhưng KHÔNG thấy đỏ trước khi viết code.** Em viết xong tệp bài của bốn chỗ sót rồi áp code luôn, sau đó mới chạy. Các phần B, C, D, F thì có thấy đỏ trước (lần chạy đầu: 8 bài đỏ, trong đó `FileNotFoundError: PHAN-1.md`, `kiem.KetQua` chưa có ô `kq_bai`, chưa có đường `/bai-kiem`).
2. **Bốn bài của chỗ sót mang nhãn `lat="1.14"`, không phải `lat="1.15"`.** Chúng mang mã T1.29 và T1.34; bảng phủ gắn hai mã bài đó vào lát 1.14 và đỏ khi nhãn lát lệch. Bài riêng của lát chốt (`kiem_thu\p01\chot\`) mang `lat="1.15"`.
3. **Hai mươi dòng hoãn, không phải một.** Bảng phủ gắn 20 câu (235, 240, 250, 258, 262 tới 266, 268 tới 271, 273, 275 tới 278, 283, 286) vào bài quét T1.30. Bài quét đường dẫn Windows không chứng minh được câu nào trong số đó, nên em không gắn nhãn cho đủ mà ghi dòng hoãn có lý do từng dòng. Riêng câu 40 thì bài T1.30 mang thật. Điều phối xem lại cột lý do và cột nâng cấp: nhiều dòng trỏ về "lát chốt của Phần 13".
4. **Hàm xoá phần riêng nằm ở tệp mới `loi\kho\rieng.py`, không ở `rac.py`.** Thêm vào `rac.py` thì tệp vượt 120 chữ một dòng và sát trần 600 dòng của bài cũ T1.16. Em chọn hàm xoá hẳn, không thêm loại món vào thùng rác: quá 90 ngày là hết đường mở lại. Chưa có bộ hẹn giờ nào gọi hàm dọn, nên hôm nay tới hạn vẫn chưa có gì tự chạy.
5. **Hai bài cũ trong mục 7 đổi một dòng mỗi bài** vì đường dẫn mời đổi từ `#cap-lai=` sang `#loi-moi=`: `trang_nguoi\conftest.py` (hàm `moi`), `trang_nguoi\test_nguoi_va_cap.py` dòng 121. Không bài cũ nào ngoài mục 7 phải sửa.
6. **Kết quả cho trang bài kiểm ghi ở `thu\kiem\nhat-ky\ket-qua-lat.json`**, vì `.gitignore` đã bỏ qua `thu/**/nhat-ky/` và phiếu không mở `.gitignore`. Điều phối muốn chỗ khác thì đổi hai hằng `TEP_KET_QUA` (ở `dung\kiem.py` và `may_chu\duong\nguoi\duong.py`).
7. **Đường của trang bài kiểm nằm trong `may_chu\duong\nguoi\duong.py`**, vì phiếu không mở thư mục đường nào khác. Lát sau nên dời sang phần riêng.
8. **Bốn mã NHỎ 30.6, 30.11, 33.67, 35.60** bảng giao cho lát 1.10 và 1.11 mà không có bài mang nhãn, không có dòng hoãn (mã NHỎ không bị bảng phủ đòi). Em không gắn nhãn vào bài cũ (ngoài mục 7). Chờ điều phối.
9. **Công cụ trình duyệt ghi một tệp nhật ký vào `D:\Javis\.playwright-mcp\`** (`console-2026-12-21T11-56-24-833Z.log`): công cụ tự ghi, em không chọn chỗ và không xoá. `git status` của `D:\Javis` không thấy tệp này.
10. **Impeccable**: em đọc trọn `shape.md`, `polish.md`, `craft-floor.md`; đọc 70 dòng đầu của `clarify.md` (94 dòng) và của `harden.md` (362 dòng). Không gọi lệnh nào của nó ngoài bước quét của `kiem.py`.
11. Chạy riêng bằng `uv run pytest` (thư mục tạm của Windows) thì bài `test_treo...` cũ và bài mới `test_lenh_kiem_doc_duoc_bai_nao_xanh_do_bo_qua...` đỏ; trong `kiem.py` cả hai xanh. Giống điều 4 của bàn giao 1.14.

## 1. Đã làm, kèm tệp

**A. Bốn chỗ sót của lát 1.14**
- (a) Lời mời: `may_chu\duong\nguoi\duong.py` trả `/dang-nhap#loi-moi=<mã>`; `web\trang\dang-nhap\index.html` và `dang-nhap.js` hiện tiêu đề "Anh chị được mời dùng Zero", lời riêng, nút "Đặt mật khẩu và nhận lời mời", lời báo riêng khi xong và khi hỏng. Mã cấp lại mật khẩu giữ lời cũ. Vẫn là cùng một loại mã ở máy chủ (dùng một lần, 24 giờ).
- (b) Tên cấp: một bảng `CAP` ở `web\trang\dang-nhap\goi.js` có đủ Chủ, Quản lý, Thành viên, Chỉ hỏi; bỏ "Nhân viên"; `nguoi.js` nạp bảng chung, bỏ bảng riêng.
- (c) Dòng quyền: `web\trang\nguoi\nguoi.js`, hằng `CAU_QUYEN_CHUA_HIEU_LUC`, hiện trong khối "Quyền bật tắt thêm" và dưới dòng đếm quyền khác cấp ở danh sách. Lời báo sau khi lưu đổi thành "Cấp có hiệu lực từ việc kế tiếp của người đó".
- (d) Xoá thật: `loi\kho\rieng.py`, hàm `xoa_rieng_nguoi_nghi(noi, nguoi, ma_nguoi)` và `ham_xoa_rieng(noi, nguoi)`. Chỉ ngữ cảnh cấp chu có dấu niêm đúng gốc; mã người đúng khuôn; từ chối lối nối; dùng chốt xoá hẳn của `rac.py`. `may_chu\duong\nguoi\don.py` chỉ sửa lời chú (tệp đó không nhập `loi.kho`).

**B. T1.38** (`kiem_thu\p01\chot\test_bang_mot_ngay.py`, `bang-phan-1.jsonl`): ba bài, xem mục 3.

**C. T1.30** (`kiem_thu\p01\chot\test_quet_windows.py`, `chi_windows.tsv`): 12 tệp trong danh sách, mỗi tệp một lý do. Không sửa tệp bài cũ nào.

**D. Trang bài kiểm**: `web\trang\bai-kiem\` (ba tệp), hai đường trong `may_chu\duong\nguoi\duong.py`, và `dung\kiem.py` (ghi kết quả từng bài: xanh, đỏ, bỏ qua; hàm `ghi_ket_qua_lat`; ô `kq_bai` của `KetQua`).

**E, F.** `PHAN-1.md` ở gốc kho: có gì, thử thế nào, danh sách hoãn (37 dòng), chỗ hở (nhóm (a) là chỗ hở an toàn chưa có dòng hoãn, cho tờ ngoại lệ của câu 278), chỗ tự chọn, soát 141 mã NHỎ của năm nhóm. Phần chép từ 44 bàn giao do một phiên phụ chỉ đọc soạn nháp; em đọc lại một phần (mục hoãn, đầu mục chỗ hở, mục lát 1.14, mục thử), KHÔNG đọc lại trọn 650 dòng. Mục cuối trang ghi các điều chưa chắc.

**G.** Dòng hoãn ghi riêng ở `daf2c23` (`Hoan: `), trước lần ghi code.

## 2. Chỗ tự chọn người dùng thấy, chờ điều phối nhận hoặc đổi

- Địa chỉ `/bai-kiem`; thanh trên của trang có hai mục "Tài khoản", "Bài kiểm" (bỏ "Thiết bị" cho vừa màn 375). Chưa có lối bấm nào từ trang khác dẫn tới đây.
- Mọi chữ của trang bài kiểm; ba nhãn "Xanh", "Đỏ", "Bỏ qua"; bài gom theo tệp, tệp có bài đỏ mở sẵn; có bài đỏ thì trang tự lọc "Đỏ".
- Người không phải Chủ mở trang thì thấy "Chỉ Chủ mở được trang bài kiểm."
- Chữ của lời mời: tiêu đề, đoạn lời, nút, hai lời báo.
- Câu về quyền bật tắt thêm, và việc nó hiện cả ở danh sách (màu cảnh báo) lẫn trong khối sửa.

## 3. Bài

Bài mới của lát chốt, `kiem_thu\p01\chot\`, nhãn `lat="1.15"`:

| Bài | Mã bài; câu; Nguyên lý | Tầng |
|---|---|---|
| bài nào dính Windows mà không có trong danh sách có lý do là đỏ | T1.30; 40 | ghi |
| bài quét bắt từng loại dấu, bắt danh sách thừa hay thiếu lý do | T1.30; 40 | ghi |
| băng ngày mẫu bằng model giả khớp mong đợi và khớp sổ | T1.38; 82, 105; P4 | ghi |
| băng Phần 1 phát trên máy chủ thật khớp mong đợi và khớp sổ | T1.38; 82, 105; P4 | lat |
| mọi mã tính năng của Phần 1 có bài gắn mã hoặc dòng hoãn có lý do | T1.38; 82, 105; P4 | ghi |
| lệnh kiểm ghi kết quả lần chạy lat ra tệp, bài đỏ đứng trước | T1.38; 82, 100; P4, C7.6 | ghi |
| lệnh kiểm đọc được xanh, đỏ, bỏ qua từ một lượt chạy thật | T1.38; 82, 100; P4, C7.6 | lat |
| trang bài kiểm là trang kỹ thuật theo bảng biến chung | T1.38; 82, 100; P4, C7.6 | ghi |
| chỉ Chủ xem được kết quả, trang là tệp tĩnh ở hai cổng | T1.38; 82, 100; P4, C7.6 | lat |
| PHAN-1.md đủ lát, đủ mục, đủ dòng hoãn, nêu chỗ hở trước | T1.38; 90; C7.6 | ghi |

Bài của chỗ sót, `kiem_thu\p01\trang_nguoi\test_cho_sot.py`, nhãn `lat="1.14"`: sáu bài (lời mời qua máy chủ thật, tầng lat; hai lời ở trang đăng nhập; một bảng tên cấp; dòng quyền; xoá thật đủ 90 ngày; hàm xoá chỉ Chủ gọi được và không đi theo lối nối).

Giới hạn của bài, nói thẳng: bài (b) và (c) đọc chữ trong tệp `.js`, không chạy trình duyệt; phần chạy thật em thử tay (mục 4). Băng Phần 1 dùng giờ máy thật, so mã trả lời và số dòng vết, không so vân tay sổ; ô `mong_doi` của sự kiện cuối (số dòng vết từng loại) em chép từ lần chạy đầu rồi đối chiếu tay một loại (`dang_nhap` = 6); ba loại kia (`doi_cai_dat` 8, `doi_quyen` 9, `tu_choi_vao` 3) chưa đếm tay. Bài băng model giả: phần "khớp sổ" em phải nới sau lần chạy đầu, vì phép tính em đoán (số lời gọi xong bằng số lần ứng dụng giả nhận) sai; phép còn lại yếu hơn (lời gọi xong thì ứng dụng đã nhận; công cụ chỉ bị chặn thì không tới nơi).

## 4. Thử tay bằng trình duyệt thật

Thư mục nháp ngoài kho, cổng 7801 và 7802, trình duyệt của công cụ Playwright, một lượt lệnh: tạo Chủ, đăng nhập, mở `/bai-kiem` (hiện "Xanh, lát 1.15", "18:55 21/12/2026", "1 phút 43 giây", "1.875 bài: 1.873 xanh, 0 đỏ, 2 bỏ qua", 67 tệp, bốn nút lọc); lọc "Bỏ qua" còn một tệp; ở khổ 375 bề ngang trang 360, nút thấp nhất 40 điểm; bật công tắc; mời "Người thử Nhi", đường dẫn có `#loi-moi=`; mở ở `localhost:7802`: tiêu đề "Anh chị được mời dùng Zero", đúng một đoạn lời (lời mời), nút "Đặt mật khẩu và nhận lời mời", thanh địa chỉ không còn mã; đặt mật khẩu, đăng nhập; người đó mở `/bai-kiem` thấy "Chỉ Chủ mở được trang bài kiểm", không thấy dữ liệu; Chủ đổi cấp sang Chỉ hỏi và tắt bớt một quyền: khối quyền có dòng "có hiệu lực khi phần quyền hạn làm xong", danh sách cũng hiện dòng đó; trang Tài khoản của người kia ghi "Chỉ hỏi", trang chủ ghi "cấp Chỉ hỏi".

CHƯA thử bằng trình duyệt: trang bài kiểm khi có bài đỏ, khi chưa chạy lần nào, tông sáng; thanh trên hai mục (em bỏ mục "Thiết bị" SAU khi chụp, vì ảnh 375 cho thấy mục "Bài kiểm" bị che; chưa chụp lại); lời mời đã dùng rồi hay quá 24 giờ; Safari, Firefox, điện thoại thật.

Ảnh:
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\bai-kiem-may-tinh.png`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\bai-kiem-may-tinh-loc-bo-qua.png`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\bai-kiem-375.png` (thanh trên là bản TRƯỚC khi bỏ mục "Thiết bị")
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\bai-kiem-khong-phai-chu.png`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\loi-moi.png`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\nguoi-dong-quyen.png`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\nguoi-sau-khi-luu.png`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-15\anh\tai-khoan-chi-hoi.png`

Em chỉ xem lại hai ảnh đầu của trang bài kiểm (máy tính và 375); sáu ảnh kia em dựa vào chữ đọc từ trang, chưa mở ảnh. Em dừng đúng tiến trình mình mở (mã 12760), hai cổng không còn ai nghe. Mật khẩu thử sinh ngẫu nhiên trong lượt lệnh, không ghi ở đâu. Mã mở tại máy dùng một lần có hiện trong lời gọi công cụ của phiên; tệp chứa nó đã xoá. Thư mục nháp còn dữ liệu thử và nhật ký máy chủ (đã dò: không có mật khẩu hay mã).

## 5. Dòng hoãn

Hai mươi dòng, đều `cau`, lát 1.15, ở `daf2c23`. Câu 286: bước 2 của phiếu (chạy trên Linux) không làm, `cau_cho_phep` 286. Câu 235, 240: phần giữ chìa và nhánh Linux, `cau_cho_phep` 286. Mười bảy câu còn lại: quyết định về đường chạy nhanh và phạm vi mà bài quét T1.30 không chứng minh được, `cau_cho_phep` 262. Lý do từng dòng ở `dung\hoan.tsv` và `PHAN-1.md`.

## 6. Chỗ hở còn lại

Kê ở `PHAN-1.md`, mục "(c) Chỗ hở lát 1.15 để lại". Thêm:
- Hàm `xoa_rieng_nguoi_nghi` xoá được thư mục riêng của BẤT KỲ mã người đúng khuôn nào khi người gọi là Chủ: nó không tự hỏi Sổ người rằng người đó đã nghỉ tới hạn chưa (tầng kho không có ô người). Thứ tự đúng do hàm dọn giữ.
- Trang bài kiểm tin tệp kết quả sau khi soát khuôn; không có chữ ký.
- Ô `tep_ket_qua_bai_kiem` trên đối tượng khung là lối để BÀI trỏ trang sang tệp khác; code cùng tiến trình cũng đặt được ô này.

## 7. Điều Phần 2 phải biết

- Trang mới cho người làm phần mềm: ghi `cho_ky_thuat` trong năm dòng đầu của cả tệp `.html` lẫn `.js`.
- Mô-đun đường được nạp theo đường tệp, mỗi lần `gom_bang()` một bản: bài không vá được hằng của `duong.py` bằng `monkeypatch`; đặt qua đối tượng khung như `dat_tep_ket_qua` ở `kiem_thu\p01\chot\conftest.py`.
- Người chưa đăng nhập gọi đường đòi người thì nhận 403, không phải 401.
- Tệp dưới `loi\kho\`: mỗi dòng không quá 120 chữ, mỗi tệp không quá 600 dòng (bài T1.16). `rac.py` đang 581 dòng.
- `may_chu\` không nhập `loi.kho`: hàm của tầng kho đưa vào qua bên gọi.
- Bài mang mã bài của lát nào thì nhãn `lat` phải là lát đó.
- Bài có chuỗi mang tên ổ đĩa, lệnh chỉ Windows có, hay hai gạch chéo ngược liền nhau: thêm dòng có lý do vào `kiem_thu\p01\chot\chi_windows.tsv`, hoặc viết lại cho khỏi dính.
- Cửa quyền làm xong thì gỡ câu `CAU_QUYEN_CHUA_HIEU_LUC` ở `nguoi.js` và bài giữ nó.

## 8. Vân tay tệp cài đặt chung, số lần gọi công cụ

- `C:\Users\Admin\.claude\settings.json` đầu phiên: `005d3663c73b11fa...`. Cuối phiên: xem mục 9.
- Số lần gọi công cụ: khoảng 76 (mốc là 70), cộng một phiên phụ chỉ đọc soạn nháp `PHAN-1.md` (69 lần gọi của nó). Phần vượt: hai lần chạy tầng `lat` đỏ vì bài cũ T1.16 (dòng dài quá 120 chữ) trước khi xanh.

## 9. Kết quả chạy thật

Chạy trên `58c38f5` (code ở `0c30e95`, dòng hoãn ở `daf2c23`).

- Tầng ghi qua móc lúc ghi `daf2c23`: "87 passed, 10 deselected in 29.95s", "Tầng ghi: xanh trong 31.1 giây (trần 60).", "Quét giao diện: 7 tệp, 0 chỗ đỏ." Lúc ghi `58c38f5`: "Tầng ghi: xanh trong 31.8 giây (trần 60).", "Tầng ghi: bài của bộ gác và của lát 1.15: 87 bài (kiem_thu/p01/gac, kiem_thu/p01/kho, kiem_thu/p01/chot, kiem_thu/p01/trang_nguoi)."
- `uv run dung/kiem.py lat 1.15`: "1873 passed, 2 skipped, 2 warnings in 102.61s (0:01:42)", "Tầng lat: xanh trong 103.7 giây (trần 600).", "Quét giao diện: 17 tệp, 0 chỗ đỏ.", "Bảng phủ tới lát 1.15: 143 mục đã tới, 1085 mục chưa tới, 37 mục hoãn, 0 chỗ đỏ.", "Lát 1.15: xanh (104.3 giây)."
- `uv run dung/kiem.py lat 1.14`: "1873 passed, 2 skipped, 2 warnings in 103.24s (0:01:43)", "Tầng lat: xanh trong 104.3 giây (trần 600).", "Quét giao diện: 17 tệp, 0 chỗ đỏ.", "Bảng phủ tới lát 1.14: 123 mục đã tới, 1105 mục chưa tới, 17 mục hoãn, 0 chỗ đỏ.", "Lát 1.14: xanh (104.9 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Trước khi xanh, tầng `lat 1.15` đỏ hai lần trên cây đang sửa, đều do code của em: bài cũ T1.16 (`kho_du_lieu\test_mo_kho.py`) bắt dòng dài quá 120 chữ, lần đầu ở phần em thêm vào `rac.py`, lần hai ở tệp mới `rieng.py` kèm một tên biến trùng trong bài của em. Em sửa code, không sửa bài cũ.
- Hai bài bị bỏ qua là hai bài `ngan_8_3` tự bỏ qua trên ổ D.
- Vân tay `C:\Users\Admin\.claude\settings.json` cuối phiên: `005d3663c73b11fa...`, y như đầu phiên.
- Cổng 7801, 7802 không còn ai nghe. Cổng 7777 đang có tiến trình 27908 nghe: không phải của em (em không mở cổng đó). Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`. `git status` sạch trước lần ghi mục này.
- Lần chạy `lat 1.14` là lần cuối nên tệp kết quả của trang bài kiểm đang ghi "lát 1.14".
