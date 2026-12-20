# Bàn giao phiên nối 1.9h (lát 1.9, bước 16; bản sửa thiết kế số 6, câu 252 và 253)

Ngày 20/12/2026. Lần ghi git của code và bài: `ea3ab99`. Chỉ làm bước 16; bước 17 (phiên 1.9i) không đụng.

## 1. Đã làm gì, theo từng gạch của bước 16

**Câu 253, kho thật: `tao_bo_nao` chỉ khi Chủ ngồi ở cổng tại máy.** Xong.
- `loi\nguoi\so.py`, `_duoc_doi` nhận thêm ô `loai` (loại của hàm gọi trong bảng `DUONG`). Với `chi_tai_may`, ngữ cảnh của Chủ không có `tai_may` đúng thì ghi một dòng vết `tu_choi_vao` ("tạo bộ não từ ngoài cổng tại máy: không làm") rồi ném `TuChoi` ("chỉ làm được khi chủ ngồi ở cổng tại máy"). Không sinh mã bộ não, không ghi dòng `doi_cai_dat`, không thêm dòng `bo_nao`.
- Áp cho cả kho thật lẫn kho thử. Trên kho thử từ ngoài, cổng một ngăn từ chối trước (`ChuaMoNgan`, có vết) như cũ.
- Bị từ chối ở: telegram, zalo_bot, khoa_ai, claude_code (dù dấu hiệu nói "cổng tại máy, có chìa", vì 1.9d đã cho `tai_may` chỉ đúng ở cửa web), cửa web qua cổng ngoài, cửa web qua cổng tại máy mà thiếu chìa.

**Câu 252, kho thử: Chủ khoá người, thu hồi lối vào từ Telegram, Zalo.** Xong.
- `_duoc_doi` với `loai="siet"`: trên kho thử, ngữ cảnh của Chủ có ô `cua` là `telegram` hoặc `zalo_bot` thì không bị cổng một ngăn của kho thử chặn (hằng mới `CUA_SIET_TU_XA`). Ô `cua` đọc sau phép kiểm dấu kèm gốc, nên không tự khai được.
- `khoa_nguoi`, `thu_hoi_cua_vao` gọi `_duoc_doi` với `"siet"`. Phép kiểm "chỉ chủ hệ thống" đứng TRƯỚC nhánh mới, nên người không có `la_chu` không tới được nhánh đó.
- `tao_bo_nao`, `moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo` trên kho thử từ ngoài: vẫn `ChuaMoNgan`, có vết, sổ không đổi.

**Bảng `DUONG` và bài quét cổng.** Xong.
- `tao_bo_nao` chuyển từ `cua_minh` sang loại mới `chi_tai_may`. Không hàm nào khác đổi loại.
- Bài quét mọi hàm công khai (phần 2) coi `chi_tai_may` như `cua_minh` khi xét sổ sau lời gọi (chỉ đổi dòng của chính người gọi), và đòi hàm loại này cũng phải chạy tới cùng với Chủ ngồi tại máy.
- Bài mới `test_kho_that_tao_bo_nao_chi_khi_chu_ngoi_tai_may` đi theo bảng `DUONG`: mọi hàm xếp `chi_tai_may` phải có tham số thử trong `THAM_SO_CHI_TAI_MAY`, hàm mới vào loại đó mà thiếu là đỏ.

**Kho thật ở hai việc lấy bớt quyền: KHÔNG ĐỔI.** Đã đọc code trước khi sửa: `khoa_nguoi`, `thu_hoi_cua_vao` đưa `nguoi_dich` là chính Chủ, nên trên kho thật `_cho_vao(la_chu=True, ...)` luôn đúng và phép "chỉ tại máy cho người khác chủ" không áp. Tức kho thật vốn cho Chủ khoá người, thu hồi cửa từ MỌI cửa đã vào được (telegram, zalo_bot, khoa_ai, claude_code, web cổng ngoài). Hành vi đó giữ nguyên; có bài giữ (mục 2, bài 5).

## 2. Bài thêm (tất cả trong `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`, mã T1.37, nhãn câu 220, 252, 253)

Đã thấy đỏ trước khi sửa code: bài 1 đỏ 5 ca ngoài ("DID NOT RAISE TuChoi": Chủ tạo được bộ não từ cả năm lối ngoài), bài 2 đỏ cả hai ca (`ChuaMoNgan: thu hồi cửa vào`). Bài 3, 4, 5 xanh từ trước: chúng giữ điều không được đổi.

1. `test_kho_that_tao_bo_nao_chi_khi_chu_ngoi_tai_may`, 6 ca: telegram, zalo_bot, khoa_ai, claude_code, web_ngoai (ba kiểu dấu hiệu), tai_may. Ngữ cảnh là ngữ cảnh THẬT do `nhan_dien` trả. Ca ngoài: `TuChoi` không phải `ChuaMoNgan`, ảnh chụp mọi bảng của sổ không đổi, đúng một dòng vết `tu_choi_vao` mang mã Chủ và đúng cửa. Ca tại máy: thêm một dòng `bo_nao`, một dòng vết `doi_cai_dat`, vào được bộ não mới.
2. `test_kho_thu_chu_tu_telegram_zalo_khoa_nguoi_thu_hoi_loi_vao_duoc_con_lai_van_tai_may`, 2 ca (telegram, zalo_bot). Năm việc bị từ chối (`ChuaMoNgan`, sổ không đổi, một dòng vết). Thu hồi: chỉ bảng `cua_vao` đổi, đúng dòng đó mang giờ thu hồi, cửa kia của cùng người còn nguyên, một dòng vết `doi_quyen` của Chủ ở đúng cửa, cửa đã thu hồi không còn nhận ra ai. Khoá: chỉ bảng `nguoi` đổi, đúng người đó thành `khoa`, có vết, lần nhận kế tiếp bị từ chối. Luật cũ còn nguyên từ xa: Chủ không khoá được chính mình, mã cửa lạ không vào vết.
3. `test_kho_thu_chu_tu_cua_ngoai_khong_phai_telegram_zalo_van_khong_khoa_khong_thu_hoi_duoc`, 3 ca (khoa_ai, claude_code, web_ngoai): xem điểm chờ điều phối 1.
4. `test_kho_thu_nguoi_khong_phai_chu_khong_duoc_gi_them_tu_nhanh_cua_cau_252`, 2 ca (Quản lý, Thành viên): từ telegram, zalo_bot vẫn `ChuaMo` ở mọi kiểu dấu hiệu; ngữ cảnh thật lấy ở cổng tại máy, và ngữ cảnh cửa telegram, zalo_bot do BÀI đóng dấu đúng gốc (kể cả tự khai cấp `chu`) đều bị "chỉ chủ hệ thống làm được" ở khoá người, thu hồi cửa, khoá Chủ, tạo bộ não; sổ không đổi, không dòng vết đổi quyền nào.
5. `test_kho_that_khong_doi_chu_khoa_nguoi_thu_hoi_loi_vao_tu_ngoai_van_duoc`, 5 ca: kho thật, Chủ từ bốn cửa khác web và từ web cổng ngoài vẫn khoá được người, thu hồi được cửa, có hai dòng vết `doi_quyen`, không dòng từ chối nào.

So với số ca bước 16 kê (bốn trên kho thật, sáu trên kho thử): đủ và nhiều hơn; `cho_nhom_zalo` cũng có ca.

Đường vượt rào của báo cáo kiểm an toàn: phiên này không có điểm LỌT nào được giao; đây là việc đổi luật theo câu 252, 253. Bài 4 là bài chống đường vượt mới có thể sinh từ nhánh câu 252.

## 3. Bài cũ đổi

Không bài cũ nào khẳng định điều trái câu 252, 253: mọi chỗ bài cũ gọi `tao_bo_nao` đều dùng ngữ cảnh của Chủ ngồi tại máy, không bài nào thử khoá người hay thu hồi cửa từ ngoài trên kho thử. Chỉ đổi bốn chỗ trong `test_cong_mot_ngan.py` để nhận loại mới `chi_tai_may`, không làm yếu bài nào:
- `test_quet_moi_duong_va_cua_vao_co_duong_moi_la_tu_them`: tập loại được phép thêm `chi_tai_may`.
- Hằng `LOAI_DUONG`: thêm `chi_tai_may`.
- `_trai_loai`: `chi_tai_may` xét như `cua_minh`.
- `test_quet_moi_ham_cong_khai_...`: vòng chạy thử và tập `da_thu` thêm `chi_tai_may`, để `tao_bo_nao` vẫn bị chạy thử như trước.

`test_lot_moi_luot_hai.py` và `conftest.py` được phép đụng nhưng không cần sửa.

## 4. Chỗ tự chọn kỹ thuật

- Loại mới trong `DUONG` tên `chi_tai_may`, thay vì xếp `tao_bo_nao` vào `doi_nguoi_khac`: bài quét cũ của `doi_nguoi_khac` đòi `ChuaMoNgan` cả khi Chủ ngồi tại máy trên kho thật, điều đó sai với tạo bộ não.
- Một ô `loai` cho `_duoc_doi` thay vì hai hàm kiểm riêng: mọi việc đổi sổ của Chủ vẫn đi qua đúng một chỗ, thứ tự kiểm không đổi (dấu niêm kèm gốc, là Chủ thật, cổng một ngăn, tại máy).
- Lời từ chối tạo bộ não trên kho thật là `TuChoi` thường, không phải `ChuaMoNgan`: đó không phải cổng một ngăn.

## 5. Điểm chờ điều phối

1. **Kho thử, Chủ ở cửa khoa_ai, claude_code và web cổng ngoài: khoá người, thu hồi lối vào.** Câu 252 và bản gốc chỉ viết "Telegram, Zalo"; bước 16 viết thêm "như trên kho thật", mà kho thật cho từ mọi cửa. Đã chọn cách chặt nhất khớp chữ: chỉ telegram và zalo_bot được; ba lối kia giữ bị từ chối như trước phiên này. Bài 3 giữ điều đó và ghi rõ là chờ điều phối. Nếu chủ dự án muốn nới: đổi hằng `CUA_SIET_TU_XA` (hoặc bỏ điều kiện cửa) và đổi bài 3.
2. **Lát 1.8 đang đỏ ở tầng lat, không do phiên này:** `lát 1.8: câu 255 chưa có bài gắn nhãn`. Đó là việc của phiên 1.8g (bước 10 của phiếu 1.8). Mọi bài của lát 1.8 đều xanh (1602 đạt, bài đỏ duy nhất là bài bộ gác báo đúng dòng thiếu nhãn này).

## 6. Kết quả chạy thật (sau lần ghi `ea3ab99`)

- `uv run dung/kiem.py ghi`: `1603 passed, 2 skipped in 43.37s`; `Tầng ghi: xanh trong 44.3 giây (trần 60).`
- `uv run dung/kiem.py lat 1.9`: `Bảng phủ tới lát 1.9: 82 mục đã tới, 1118 mục chưa tới, 0 chỗ đỏ.` `Lát 1.9: xanh (40.0 giây).` Hai dòng thiếu nhãn câu 252, 253 đã hết.
- `lat 1.6`: `Lát 1.6: xanh (40.3 giây).` `lat 1.7`: `Lát 1.7: xanh (40.2 giây).`
- `lat 1.8`: `Lát 1.8: đỏ (40.1 giây).` đúng một lý do, điểm chờ 2 ở trên.
- `uv run kiem_thu/bang/phat_lai.py`: `Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ.`
- Thư mục bài của lát (`kiem_thu\p01\nguoi`): 145 bài đạt. Bộ bài hợp đồng M1 trên bản thật và mọi bài quét nằm trong tầng ghi, đều xanh.
- Ghi chú: chạy `lat 1.6`, `1.7`, `1.8` lúc CHƯA ghi git thì bộ gác báo tệp của lát 1.9 nằm ngoài phạm vi các phiếu đó; đó là cách bộ gác làm việc, ghi git xong thì hết.

## 7. Để lại cho phiên sau

- Phiên 1.9i (bước 17): `_duoc_doi` nay có ô `loai`; hàm hẹp mới của lối đăng nhập nếu cần hỏi quyền Chủ thì chọn đúng loại. Hàm công khai mới của `SoNguoiThat` xếp `chi_tai_may` phải thêm tham số thử vào `THAM_SO_CHI_TAI_MAY`.
- Phiên 1.8g: gắn nhãn câu 255 thì tầng `lat 1.8` xanh lại.
- Lát 1.10, 1.11 và các trang về sau: nút tạo bộ não chỉ nên hiện khi phiên là tại máy; trên kho thật gọi từ ngoài nhận `TuChoi` có chữ "tại máy".
- Lần khoá bản gốc kế: hai dòng "code chưa làm, phiên nối 1.9h sửa" trong `goc\goc-ky-thuat.md` (khối 5, 9, 12) và bảng mục 6 của `sua-thiet-ke-6-chi-tiet.md` nay đã làm; điều phối cập nhật chữ.

## 8. Số lần gọi công cụ

Khoảng 24.
