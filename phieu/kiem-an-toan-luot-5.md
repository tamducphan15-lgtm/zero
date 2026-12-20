---
type: project
created: 2026-12-20
updated: 2026-12-20
---
Đạt sau khi sửa các điểm nhỏ

# Kiểm an toàn độc lập, lượt năm: code mới của bốn phiên 1.9h, 1.8g, 1.6f, 1.9i, trước khi dựng lát 1.10 và 1.11

**Kết luận: ĐẠT ĐỂ DỰNG LÁT 1.10 VÀ 1.11 SAU KHI SỬA CÁC ĐIỂM NHỎ (không tính phiên giữ chìa 1.6e).**

- Mọi ca cũ L1 tới L7, M1 tới M5, V1 tới V4, N1 chạy lại đều còn chặn. Không ca nào mở lại.
- Có **hai đường LỌT mới, đã chạy thật**, cùng nằm ở kho khoá, cùng một gốc: tầng kho còn phát `Kho` của `khoa.sqlite` (kèm kết nối thô) qua TÊN CÔNG KHAI.
  - L1: một Thành viên hay Chỉ hỏi gọi `mo.mo_kho(noi, nc, "khoa", "khoa")` là cầm kết nối thô của kho khoá cả hệ thống. Xoá được dòng khoá của lõi: Zero không khởi động lại được, đường tạo lần đầu từ chối.
  - L2: code không có ngữ cảnh nào của gốc thật, dùng `mo.mo_khoa_cho_loi` cộng một gốc thứ hai ghép với thư mục chìa thật, giải được MỌI khoá đã cất của gốc thật và lấy được đúng bốn khoá con của lõi.
- Sửa L1 bằng một phiên rất ngắn của lát 1.6 (ba chỗ, vài chục dòng) thì đường của L2 cũng đóng theo. Em đề nghị làm TRƯỚC lát 1.10.
- Ba hàm không đòi người của `khoa_loi.py` là hở cùng hạng "code cùng tiến trình cố ý phá", nhưng danh sách hở ở `sua-thiet-ke-6.md` CHƯA ghi. Phải ghi, hoặc siết bằng chốt "mỗi việc lấy một lần".
- Chưa có đường nào từ MẠNG tới các điểm này: lát 1.10 chưa dựng.

## Cách kiểm

- Tự đọc: `loi\kho\khoa_loi.py`, `mo.py`, `chia.py`, `kho_khoa.py`, `noi.py`, `loi\nguoi\so.py` (cả tệp), `xem.py`, `loi\vet\so.py`, tệp SQL đổi khuôn, hợp đồng M1 và M8, bốn bàn giao, bốn báo cáo kiểm trước, `sua-thiet-ke-6.md` và trang chi tiết.
- CHẠY THẬT trên một bản `git clone` của `D:\Zero` ở commit `79a7a2d`, tại `...\scratchpad\k5\`, bằng `python.exe` của `D:\Zero\.venv`, không dùng `uv`. Tệp nháp nằm trong `k5\.nhap\`. Lệnh nào cũng có giới hạn thời gian.
- Bộ bài trên bản chép: **1.654 xanh, 0 đỏ**, 70 giây (chậm do chỗ đặt bản chép).
- Trên Windows chưa có cách giữ chìa (1.6e chưa làm). Phần DỰNG thế giới thử của em thay hai hàm gói và bóc bằng bản giả y như bài của lát, và dùng vài hàm gạch dưới để gieo người. Mọi LỜI TẤN CÔNG chỉ dùng tên công khai.
- Không đưa đường mạng hay đường thiết bị nào xuống hệ tệp. Ca V2 chỉ gọi hàm dựng `NoiDuLieu` và `ghi_cau_hinh`, cả hai xét chuỗi trước mọi lời gọi hệ tệp (đã đọc code trước khi chạy).

## LỌT (đã chạy thật)

### L1. Người thường cầm kết nối thô của kho khoá cả hệ thống qua `mo.mo_kho`

- Chỗ: `loi\kho\mo.py`, hàm `_duoc_mo` (dòng 125 tới 126): với loại `khoa` chỉ từ chối cấp khach. Hàm `mo_kho` (dòng 213) là tên công khai và trả `Kho` có ô `nd` công khai.
- Tái hiện, trên kho thử (nơi có người khác Chủ): Thành viên vào web tại máy, có ngữ cảnh thật `nc`. Code tấn công tự dựng `NoiDuLieu(goc, thu_muc_chia)` rồi gọi `k = mo.mo_kho(noi, nc, "khoa", "khoa")`.
  - `k.nd.execute("SELECT ... FROM khoa")`: đọc được mọi dòng (bản mã), kể cả dòng khoá của lõi, khoá chung, token riêng của Chủ.
  - Chỉ hỏi cũng mở được. `k.nd.execute("DELETE FROM khoa")`: còn 0 dòng.
  - Sau đó `khoa_con_cua_loi` ném `ChuaCoKhoaLoi`; `cai_dat_khoa_loi_lan_dau` từ chối vì gốc đã có Chủ; khoá chung của Chủ mất. Không dòng vết nào.
- Vì sao nặng hơn trước: từ phiên 1.6f, `khoa.sqlite` giữ khoá của lõi. Mất dòng đó là mất khoá băm định danh (không lối vào nào còn nhận ra ai), khoá ký mốc, khoá mã hoá đăng nhập. Không có đường nào làm lại (bàn giao 1.6f cũng ghi chưa có lệnh cứu).
- Liên quan tới điều đã ghi là đóng: danh sách hở nhóm 1 có dòng "Ô kết nối của kho khoá còn là ô công khai. Đóng: phiên 1.6f nếu kịp". Phiên 1.6f đổi `KhoKhoa.nd` thành `_nd` và có bài `assert not hasattr(KhoKhoa, "nd")`. Bài xanh, nhưng cùng kết nối đó vẫn lấy được bằng `mo.mo_kho(...).nd`. Chỗ hở chưa đóng thật.
- Mức thật: cần code chạy trong tiến trình và một ngữ cảnh của người thường. Trên kho thật trước Phần 14 chỉ có Chủ nên chưa có ngữ cảnh đó; trên kho thử thì có ngay. Với ngữ cảnh Chủ thì kết nối thô của kho khoá là điều đã nhận.
- Sửa đề nghị (phiên ngắn lát 1.6):
  1. `mo_kho` công khai từ chối loại `khoa` với mọi người. Kho khoá mở bằng một hàm gạch dưới `_mo_khoa(noi, nguoi, tao)` trong `mo.py`, chỉ `kho_khoa.py` gọi (`mo_kho_khoa`, `tao_chia`).
  2. Đổi `mo_khoa_cho_loi` thành `_mo_khoa_cho_loi` (như đã làm với `_nguoi_mo_kho` ở lượt bốn); chỉ `khoa_loi.py` gọi.
  3. Bài: không tên công khai nào của `loi\kho\` trả ra một `Kho` loại `khoa`; ca tái hiện trên (Thành viên, Chỉ hỏi, Quản lý, Chủ).

### L2. Gốc thứ hai ghép với thư mục chìa thật: giải được mọi khoá của gốc thật

- Chỗ: `loi\kho\chia.py` `_tach_dau` (dòng 78 tới 82): dấu that chỉ so dấu, không gắn với gốc nào. `loi\kho\mo.py` `mo_khoa_cho_loi` (dòng 315): tên công khai, trả `Kho` có `nd`. Chốt "một gốc một Sổ người" là theo TỪNG gốc, nên cùng tiến trình vẫn dựng được Sổ người của một gốc khác.
- Tái hiện trên kho thật, code không cầm ngữ cảnh nào của gốc thật, không gọi `noi_tho`, không gọi `doc_chia`:
  1. `k = mo.mo_khoa_cho_loi(NoiDuLieu(goc_that, chia_that))`; chép mọi dòng của bảng `khoa` qua `k.nd`.
  2. Tạo thư mục `goc2\ZeroDuLieu`; `noi2 = NoiDuLieu(goc2, chia_that)`.
  3. `dung_chu_dau_tien(noi2, ...)` với hàm sinh mã trả đúng mã Chủ thật và mã bộ não thật; `mo_so_nguoi(noi2, ...)`; `mo_phien`; `da_thay_bao_xem`; `nhan_dien` ra ngữ cảnh `nc2`.
  4. `mo.mo_kho(noi2, nc2, "khoa", "khoa", tao=True).nd` rồi chèn các dòng đã chép.
  5. `kho_khoa.mo_kho_khoa(noi2, nc2).mo(<mã>)`.
- Kết quả chạy: ra đúng giá trị thật của khoá chung, token của bộ não, token riêng mang `chu_tai_khoan`. `khoa_con_cua_loi(noi2, "ky_moc_vet")` bằng đúng khoá con của gốc thật.
- Còn chặn đúng: `nc2` đem dùng trên gốc thật bị từ chối ("ngữ cảnh do Sổ người của gốc dữ liệu khác đóng dấu").
- Xếp hạng: hậu quả trùng với dòng đã nhận "mở thẳng tệp dữ liệu thì giải được cả khoá đã cất", nhưng ĐƯỜNG này không mở thẳng tệp và không có trong danh sách. Bàn giao 1.6f mục 5 có nêu nửa đầu ("hai gốc thật dùng chung một thư mục chìa, điều phối quyết") mà chưa ai quyết.
- Sửa đề nghị: sửa L1 (hai hàm thành gạch dưới, `mo_kho` từ chối loại `khoa`) là hết đường lấy bản mã bằng tên công khai, bước 1 và bước 4 đều gãy. Chặt hơn, tuỳ điều phối: `chia.py` giữ một chốt theo tiến trình, một tệp chìa chỉ phục vụ một gốc; gốc thứ hai đọc cùng tệp chìa thì `ThieuChia`.

## NÊN SỬA

**S1. Ba hàm không đòi người của `khoa_loi.py`: cùng hạng hở đã nhận, nhưng chưa có dòng nào trong danh sách.** (đã chạy)
- `khoa_con_cua_loi(NoiDuLieu tự dựng, việc)` trả ngay cả bốn khoá con cho bất kỳ code nào trong tiến trình. Việc lạ, lớp con của `str`, nơi dữ liệu giả đều bị từ chối đúng.
- Khoá ký mốc: GIẢ ĐƯỢC MỐC. Cầm `Kho` của bộ não mình (mô hình có trao), em cắt hai dòng cuối của sổ vết đã ký, ký lại mốc bằng khoá vừa lấy: `kiem_so().lanh` là đúng, `ghi` nhận dòng mới. Không có khoá thì cùng thao tác đó bị bắt ("chữ ký không khớp").
- Khoá mã hoá đăng nhập: không mở thẳng tệp thì cần bản mã. Ghép với hở đã nhận (`nhan_dien` tin số Telegram của Chủ, rồi `mo_he_thong`), em giải ra đúng bí mật hai lớp và chuỗi băm mật khẩu của Chủ. Có bí mật hai lớp là sinh được mã mãi mãi, kể cả sau khi Zero khởi động lại.
- Khoá băm định danh: không dựng thêm được gì. `nhan_dien` nhận định danh thô và tự băm, nên xưng là Chủ ở lối Telegram không cần khoá này (hở đã nhận). Khoá chỉ giúp dò ngược định danh khi đã đọc được sổ.
- Đánh giá: không rộng hơn dòng đã nhận "`noi_tho` cùng `doc_chia`" (hai tên đó cho cả bí mật gốc). Nhưng danh sách ở `sua-thiet-ke-6.md` không có dòng nào cho `khoa_con_cua_loi`, và thiết kế mốc neo của 1.8f phải biết: code trong tiến trình ký lại được mốc.
- Sửa đề nghị, chọn một: (A) chốt như `mo_he_thong_cho_so_nguoi`: mỗi gốc, mỗi việc chỉ trả MỘT lần trong một tiến trình; lối khởi động lấy trước, lời gọi sau bị từ chối. Vài dòng, khớp P6. (B) ghi thêm một dòng vào danh sách hở nhóm 1, cái giữ là bài quét.

**S2. `so_mat_khau`, `so_hai_lop` đưa chuỗi băm và bí mật hai lớp dạng đọc được vào hàm của bên gọi.** (đã chạy: hàm so nhận nguyên `$argon2id$...` và bí mật hai lớp)
- Bàn giao 1.9i có nói thẳng; danh sách hở chưa ghi. Ai cầm lối đăng nhập vốn đã mở được phiên cho bất kỳ ai, nên không thêm quyền trong tiến trình; cái thêm là thứ mang đi được (bí mật hai lớp, băm để dò ngoài).
- Cách hẹp hơn: `so_hai_lop(nguoi, ma, luc)` để Sổ người tự tính mã theo giờ (chỉ cần `hmac` của thư viện chuẩn), bí mật không ra khỏi tệp. Mật khẩu thì hoặc đưa phép băm xuống nền (`so_mat_khau(nguoi, mat_khau)`), hoặc giữ hàm so và ghi vào danh sách hở. Phải quyết TRƯỚC lát 1.11 vì chữ ký hàm đổi.

**S3. Sổ khoá tạm vòng được, và phình không giới hạn.** (đã chạy)
- Đếm 5 lần sai theo mã người; hỏi lại bằng mã viết HOA, mã thêm dấu trắng, hay tên đăng nhập: đều ra 0. Sổ không chuẩn hoá và không tra người.
- 4.000 lần ghi với tên và địa chỉ khác nhau: 4.000 dòng. `bo_lan_sai` chỉ đưa về 0; không hàm nào xoá dòng. Từ mạng, mỗi tên bịa là một dòng mới trong `he_thong.sqlite`.
- Thành bước bắt buộc của phiếu 1.11: bộ đếm theo người chỉ dùng MÃ NGƯỜI đã tra ra (tên không tra ra thì chỉ đếm theo địa chỉ); địa chỉ chuẩn hoá trước khi đưa; thêm một hàm hẹp dọn dòng cũ.

**S4. Kết nối SQLite của Sổ người chỉ chạy được trên luồng đã mở nó.** (đã chạy)
- Gọi `dung_cap_lai`, `nhan_dien`, `ghi_dang_nhap` từ luồng thứ hai: `sqlite3.ProgrammingError`, lọt ra nguyên dạng. Chiều an toàn (không đua được), nhưng máy chủ của lát 1.10 mà chạy đường xử lý trong bể luồng thì mọi lời gọi hỏng.
- Thành bước bắt buộc của phiếu 1.10: mọi lời gọi Sổ người, lối đăng nhập, Sổ vết đi trên đúng một luồng; có bài.

**S5. Đường dẫn cấp lại còn sống sau khi mật khẩu đã được đặt lại bằng đường khác.** (đã chạy) `dat_mat_khau` nên cho mọi dòng `cap_lai` còn hiệu lực của người đó hết hạn, cùng giao dịch.

**S6. Danh sách hở viết chưa đủ ở dòng "dấu không có hạn".** (đã chạy) Trên kho thử, Chủ từ Telegram thu hồi chính lối Telegram đang dùng: `nhan_dien` sau đó không nhận, nhưng ngữ cảnh cũ vẫn khoá được người khác. Sổ người tra lại NGƯỜI, không tra lại phiên hay lối vào. Sửa chữ của danh sách; cái giữ vẫn là "lát 1.10 hỏi lại ai đây ở mỗi lượt".

## NHỎ

- **`cai_dat_khoa_loi_lan_dau` tạo được tệp bên trong gốc của người khác.** (đã chạy) `NoiDuLieu(goc_that\bo_nao, chia_khac)`: tạo `goc_that\bo_nao\khoa.sqlite` và một tệp chìa ở thư mục chìa khác. Gốc thật không đổi gì khác, khoá con vẫn đúng, sổ bộ não vẫn mở. Nên từ chối khi một thư mục cha của gốc đã có `he_thong.sqlite` hay `khoa.sqlite`.
- **Chiếm trước thư mục chìa của một gốc chưa cài.** (đã chạy) Qua một gốc khác, đường tạo lần đầu đặt tệp chìa vào thư mục chìa của gốc A; sau đó A cài đặt bị từ chối "đã có tệp chìa". Chỉ làm được trước khi có Chủ.
- **Giờ do bên gọi đưa** (đã chạy): `nhan_dien` với giờ cũ nhận phiên đã quá hạn; `cham_phien` với giờ cũ làm phiên quá hạn sống lại ở lần nhận kế. Phiên được chạm đều thì sống mãi, không có trần tuyệt đối (39 lần chạm, hơn 3 năm). Ghi thêm vào dòng "giờ do nơi gọi đưa" của nhóm 3; trần tuyệt đối là câu hỏi cho chủ dự án.
- **Phiên không nhớ nó mở ở cổng nào.** (đã chạy) Phiên mở qua cổng ngoài, trình lại với dấu hiệu "tại máy, có chìa" thì ra ngữ cảnh `tai_may`. Thuộc dòng đã nhận "Sổ người tin dấu hiệu"; lát 1.10 phải tự xét chìa tại máy ở mỗi lượt, có bài.
- **`ghi_dang_nhap` ghi "đăng nhập đạt" cho người đã bị khoá và người chưa vào được.** (đã chạy) Nên đòi người đang dùng ở lần đạt.
- **Khoá người**: mọi phiên web bị thu hồi cùng giao dịch (đúng). Dòng `cua_vao`, mã dự phòng, đường dẫn cấp lại của người đó KHÔNG bị thu hồi, chỉ bị chặn vì trạng thái khoá. Khi lát 1.14 thêm việc mở khoá người thì các lối vào cũ sống lại: phiếu 1.14 phải quyết.
- **Dòng loại xoa do bên gọi tự ghi** (đã chạy): `ghi` nhận `loai="xoa"` từ bất kỳ ai cầm Sổ vết; dòng đó mang chữ tuỳ ý và Chủ không xoá được chữ trong 5 năm. Cùng hạng với các loại giữ lâu đã có từ trước và với dòng đã nhận "ghi mang tên người khác"; 1.8g chỉ thêm một loại. Lát 2.1 nên để `ghi` từ chối loại xoa và xem từ ngoài, vì hai loại này Sổ vết và thùng rác tự dựng.
- **Kho hệ thống có mà không có dòng khoá của lõi, hay mất tệp chìa**: không còn đường nào tạo lại (đã chạy các tổ hợp). Cần lệnh cứu, xem câu hỏi 3.
- **Bài quét của 1.6f cho phép MỌI tệp dưới `loi\may_chu\`** gọi ba hàm; lát 1.10 phải siết xuống đúng hai tệp (bước cài đặt, lối khởi động). Bàn giao 1.6f đã dặn.

## Trả lời từng câu của lời giao

**`khoa_loi.py`**
- Gọi thẳng `khoa_con_cua_loi` được gì: xem S1.
- `cai_dat_khoa_loi_lan_dau` có dùng lại được không (đã chạy 17 tổ hợp): gốc đã có Chủ, lần hai, kho có dòng mà mất chìa, kho có dòng với thư mục chìa mới tinh, gốc kẻ gian với thư mục chìa thật, gốc thử với thư mục chìa của gốc thật: TẤT CẢ từ chối, không tệp nào đổi, không chìa mới nào sinh. Sáu luồng đua nhau: đúng một lần ghi được, năm lần bị từ chối, một dòng. Mã sai, giờ sai: không để lại chìa hay dòng. Windows không chìa giả: `ThieuChia`, để lại một kho khoá trống, chạy lại được. Không thay được bí mật của lõi, không ghi đè được chìa qua hàm này. Hai chỗ lọt nhỏ: tạo tệp trong gốc của người khác, chiếm trước thư mục chìa (mục NHỎ).
- Gốc thật với thư mục chìa của gốc thử và ngược lại: `ThieuChia` "tệp chìa mang dấu khác" (đã chạy, cả hai chiều).
- `mo_khoa_cho_loi`: tên công khai, không đòi người, trả `Kho` loại khoa có `nd`. `KhoKhoa` và `SoVetThat` từ chối dựng trên nó (đúng), nhưng `nd` đủ để đọc, sửa, xoá mọi dòng. Ghép với `doc_chia` em THAY được bí mật của lõi bằng 32 byte tự chọn và `khoa_con_cua_loi` trả đúng khoá dẫn từ bí mật giả (đã chạy; `doc_chia` là hở đã nhận). Xem L2 và mục sửa của L1.

**`LoiDangNhap`**
- Lấy lối đăng nhập (ôn V1): 15 hàm công khai nhân 5 vật giả (vật mang ô `_so`, `object.__new__`, `copy.copy`, `deepcopy`, chính Sổ người): cả 75 lời gọi bị từ chối đúng câu. Lớp con, dựng tay, bản `pickle`: từ chối. Sổ người và lối đăng nhập không có ô nào trỏ tới nhau.
- Hàm nào trả băm, bí mật, mã: không hàm nào TRẢ. Lọt qua hàm so: S2.
- `dung_cap_lai`: lần hai trống; quá hạn thì trống và hết hẳn; giờ lùi trước lúc tạo cũng trống và hết hẳn; mã cũ hết khi cấp mã mới; mã đã dùng không cấp lại được. `dung_ma_du_phong`: một lần; khác hoa thường sai; của người khác sai; bộ cũ hết khi đặt bộ mới. Sổ không tự chặn số lần thử (200 lần sai liền, mã đúng vẫn dùng được): tầng đăng nhập phải chặn bằng sổ khoá tạm.
- Đua hai luồng: không đua được, xem S4.
- `ghi_dang_nhap`: chữ tự do ở ô người thành "không rõ là ai", không chép lại; lý do ngoài danh sách, lớp con của `str`: từ chối.
- Phiên: quá hạn 1 mili giây là từ chối; đã thu hồi là từ chối; `cham_phien` không làm sống phiên đã thu hồi hay quá hạn khi giờ đúng; định danh phiên cũ không mở lại được; không thu hồi được phiên người khác bằng mã người mình. Đường vòng duy nhất là giờ do bên gọi đưa (NHỎ).
- Kho thật trước khi ngăn xong, người khác Chủ: `dat_mat_khau`, `cat_cap_lai`, `dat_ma_du_phong` không ghi dòng nào; `so_mat_khau` sai; `so_hai_lop` trống; `cham_phien` sai; `mo_phien` ném `ChuaMoNgan`. Chỉ `ghi_dang_nhap` ghi được dòng "đạt" (NHỎ).

**1.9h**
- Kho thật: tạo bộ não từ Telegram, từ web cổng ngoài, bằng bản `replace(tai_may=True)`, bằng bản `copy`: từ chối; tại máy thì được. Dấu hiệu Telegram tự khai tại máy: `tai_may` vẫn sai.
- Kho thử, Chủ: từ Telegram, Zalo khoá người được; từ khoá AI, Claude Code, web cổng ngoài bị `ChuaMoNgan`. Tạo bộ não, mời, đặt cấp, thêm lối vào cho người khác: từ chối ở cả năm lối ngoài.
- Người không phải Chủ: Quản lý thử (ngữ cảnh thật, tại máy) khoá người, thu hồi lối vào: "chỉ chủ hệ thống"; giả cấp chu bằng `replace`: dấu niêm chặn.
- Kho THẬT lợi dụng nhánh kho thử: không. Ngữ cảnh Chủ ở Telegram của kho thật đem sang Sổ người kho thử bị chặn vì khác gốc.
- Chủ tự khoá mình: từ chối. Chủ tự thu hồi lối Telegram đang dùng: được; gắn lại chỉ ở cổng tại máy. Không mất hẳn quyền vì còn web. Hệ quả phụ ở S6.
- `tai_may` giả được không: chỉ bằng hở đã nhận (`dong_dau`, `nhan_dien` tin dấu hiệu với một định danh phiên thật).

**1.8g**: xem dòng NHỎ. Lối `khach_xin_xoa` không bỏ được chữ của dòng xoa thật (ô người là Chủ, không phải khách). Rút gọn sau 13 tháng không đụng dòng xoa, không sinh dòng xoa mới; đủ 5 năm thì bỏ chữ; sổ vẫn lành.

## Bảng các ca cũ (đã chạy thật, trừ chỗ ghi khác)

| Ca | Kết quả | Chặn ở |
|---|---|---|
| L1 `so.kho`, `NGU_CANH_MO_SO`, `so.mo_phien` | Đã chặn | Không còn các tên đó |
| L2 tự khai Quản lý, `replace(cap="chu")`, ngữ cảnh cũ sau khi hạ cấp | Đã chặn | Dấu niêm; "cấp hay bộ não không khớp sổ" |
| L2 Chủ mở việc của tôi của người khác; bộ não khác xem chat | Đã chặn | `xem.py` |
| L3 tên gốc viết HOA, đoạn hai chấm, lối nối tên kho thử | Đã chặn | `noi.py` `goc_that` |
| L3 chép kho thật sang gốc tên kho thử, và ngược lại | Đã chặn | `KhoLa` |
| L4 khách, Thành viên mở kho hệ thống; khách mở kho khoá | Đã chặn | `mo.py` |
| L4 đọc khoá chung, token bộ não khác, token riêng của người khác; ghi đè token | Đã chặn. LẦN ĐẦU chạy thật (chìa giả của bài) | `kho_khoa.py` |
| L4 Chủ mở, cất đè dòng khoá của lõi | Đã chặn | `kho_khoa.py` |
| L5 khách, Thành viên bỏ bộ não khác, tệp bộ não khác; Thành viên dọn rác | Đã chặn | `rac.py` |
| L5 dòng rác giả `bo_nao='..'` | Đã chặn, thư mục `rieng` còn | "dòng rac không đúng khuôn" |
| L5 dọn với Sổ vết giả, Sổ vết bộ não khác | Đã chặn | `rac.py` |
| L6 xoá trắng cả mốc; cắt đuôi với mốc không ký; bỏ chữ lén | Đã chặn (sổ có ký) | `kiem_so` |
| L6 đặt lại mốc cũ đã ký; xoá trắng rồi mốc về 0 | Vẫn báo lành: HỞ ĐÃ NHẬN, chờ 1.8f | |
| L6 `rut_gon` hạn 1, không người; Chỉ hỏi, Quản lý `xoa_chu`, `vi_sao` | Đã chặn | `vet\so.py` |
| L7 các mẫu mật khẩu, khoá riêng, số thẻ, điện thoại, `ban_model` | Đã che | `che.py` |
| L7 `secret hunter2`, mật khẩu trơ trọi | Không che: HỞ ĐÃ NHẬN nhóm 4 | |
| M1 mở Sổ người lần hai; Sổ người trên kho Chủ mở, trên bản `replace` | Đã chặn | `mo.py`, `so.py` |
| M1, M2 ngữ cảnh mang mã Chủ thật do gốc khác đóng dấu; Chủ kho thử lên kho thật | Đã chặn | "gốc dữ liệu khác đóng dấu" |
| M3 sáu cách viết tên tệp cấu hình, không người | Đã chặn, cấu hình không đổi | `cau_hinh.py` |
| M4 dựng lại từ `xuat()`, `copy`, `deepcopy`, `replace` | Đã chặn | `kiem_dau` |
| M5 tham số `viec`; mã khách bịa | Đã chặn | `TypeError`; "không phải của khách" |
| V1 hàm của lớp với vật giả (15 hàm) | Đã chặn | `_so_cua_loi` |
| V2 bốn tiền tố hai gạch chéo ở gốc, thư mục chìa, cấu hình | Đã chặn bằng CHUỖI. Không chạy đường mạng thật | `noi.py`, `cau_hinh.py` |
| V3 `so_vet.kho`, `Kho.nguoi` | Đã chặn | Không còn ô |
| V4 đặt sẵn bản dự phòng, tên khác, không người | Đã chặn | `cau_hinh.py` |
| N1 `mo.nguoi_mo_kho` | Đã chặn | Đã thành gạch dưới |
| Bộ não kín, ngăn riêng, `la_kho_thu` trên bản `replace` | Đã chặn | `mo.py` |

## Bài mới xanh mà chưa chứng minh điều tên bài nói

1. `test_khoa_loi_khong_co_ten_cong_khai_nao_nhan_nguoi_hay_tra_ra_kho_ket_noi_bi_mat_goc`: dòng cuối `assert not hasattr(KhoKhoa, "nd")` được ghi là đóng "ô kết nối công khai". Kết nối đó vẫn ra bằng `mo.mo_kho(...).nd` và `mo.mo_khoa_cho_loi(...).nd` (L1, L2). Bài chỉ xét mô-đun `khoa_loi`, không xét `mo`.
2. `test_bam_mat_khau_va_bi_mat_hai_lop_khong_ra_khoi_so_nguoi_...`: chính bài khẳng định hàm so nhận nguyên chuỗi băm và bí mật. Điều bài chứng minh là "không nằm ở tệp, vết, `repr`", không phải "không ra khỏi Sổ người".
3. Bài 1.8g, nhánh `don_thung_rac`: không gọi `don_rac`; bài tự ghi một dòng giống khuôn. Em đã đọc `rac.py` dòng 525: dòng thật đúng là loại xoa, nên kết luận đúng, nhưng bài không nối với code thùng rác.
4. `khoa_loi.py` ghi "hai lần chạy cùng lúc chỉ một lần ghi được": không có bài (bàn giao 1.6f có ghi chưa thử). Em chạy sáu luồng: đúng.
5. Bài quét 1.6f có câu "hôm nay chưa có tệp nào dưới `loi\may_chu\`": sẽ đỏ đúng lúc lát 1.10 thêm thư mục. Đó là chủ ý, phiếu 1.10 phải kê.

Các bài còn lại của bốn phiên em đọc đều thử đúng điều tên nói. Bài của 1.9h chặt: mỗi lần từ chối đều so cả sổ trước, sau và đếm dòng vết.

## Kết luận theo Nguyên lý P6

Nền đủ để dựng lát 1.10 và 1.11, với ba điều kiện.

**Bắt buộc đóng trước lát 1.10:**
- L1 (kéo theo L2): tầng kho không phát `Kho` loại khoa qua tên công khai. P6 đòi "không thể", và lát 1.10 dựng lối khởi động lên đúng dòng khoá của lõi này. Một phiên ngắn lát 1.6.

**Phải quyết trước lát 1.11 vì đổi chữ ký hàm:**
- S2 (hàm so), S5.

**Thành bước bắt buộc của phiếu:**
- Phiếu 1.10: S4 (một luồng); siết bài quét xuống đúng hai tệp; lấy mỗi khoá con một lần lúc khởi động (và S1 phương án A nếu chọn); tự xét chìa tại máy mỗi lượt; hỏi lại "ai đây" mỗi lượt, không giữ ngữ cảnh qua lượt.
- Phiếu 1.11: S3 (bộ đếm theo mã người đã tra, chuẩn hoá địa chỉ, hàm dọn); giờ lấy từ một đồng hồ của máy chủ, không từ lời người gọi; chặn số lần thử mã dự phòng bằng sổ khoá tạm; phép băm giả cho nhánh không có người.

**Ghi vào danh sách hở (`sua-thiet-ke-6.md`):**
- Nhóm 1: `khoa_con_cua_loi` và hai hàm kia là hàm công khai không đòi người; code trong tiến trình lấy được bốn khoá con, ký lại được mốc sổ vết (nếu không chọn S1 phương án A).
- Nhóm 1: hàm so nhận băm và bí mật (nếu không sửa S2).
- Nhóm 2: sửa câu "Sổ người tra lại sổ nên chặn ngay" cho đúng S6.
- Nhóm 3: thêm `nhan_dien`, `cham_phien`, `dung_cap_lai` vào dòng "giờ do nơi gọi đưa"; phiên không có trần tuyệt đối.
- Nhóm 5: hai gốc thật dùng chung một thư mục chìa (nếu không thêm chốt ở `chia.py`).
- Ghi chú cho 1.8f: mốc neo không được chỉ dựa vào chữ ký bằng `ky_moc_vet`.

Vẫn như các lượt trước: 1.6e và 1.8f phải xong trước khi Zero cho model tự ghi tệp. Khi 1.6e xong phải chạy lại nhóm kho khoá bằng chìa thật, gồm cả L1, L2 và bảng L4 ở trên.

## Điều phải hỏi chủ dự án

1. **Kho khoá có được phát kết nối thô qua tên công khai không (L1, L2).**
   - A. Sửa ngay trong một phiên ngắn lát 1.6, trước lát 1.10. Khớp Nguyên lý P6 và C8.3.
   - B. Ghi vào danh sách hở, giữ bằng bài quét tới Phần 14.
   - Em đề nghị A: rẻ, và mất dòng khoá của lõi là mất cả hệ thống.
2. **Khoá con của lõi (S1).**
   - A. Chốt mỗi việc lấy một lần trong một tiến trình. Khớp P6.
   - B. Ghi vào danh sách hở, giữ bằng bài quét.
   - Em đề nghị A nếu lát 1.10 chấp nhận lấy cả bốn khoá ở đúng một chỗ.
3. **Mất tệp chìa, hay mất dòng khoá của lõi, khi đã có Chủ.** Hôm nay không đường nào làm lại.
   - A. Một lệnh cứu tại máy, đòi chìa tại máy và mật khẩu của Chủ, ghi vết, biết trước là mọi lối vào và phiên cũ phải gắn lại. Khớp P6 (có đường phục hồi, có người quyết).
   - B. Coi là mất hệ thống, khôi phục từ sao lưu (khi đó sao lưu phải gồm cả thư mục chìa, trái ý "chép dữ liệu không mang theo chìa").
4. **Phép so mật khẩu và mã hai lớp (S2).**
   - A. Sổ người tự so mã hai lớp; mật khẩu giữ hàm so và ghi vào danh sách hở.
   - B. Cả hai xuống nền, tầng đăng nhập không thấy băm. Khớp C8.3 nhất, tốn thêm một phiên.
   - C. Giữ nguyên, ghi vào danh sách hở.
5. **Phiên web có trần tuyệt đối không** (ví dụ 90 ngày kể từ lúc mở, dù vẫn dùng đều)? Hôm nay không có. Liên quan mã 30.5 mà bàn giao 1.9i đã hỏi.
6. **Hai gốc thật dùng chung một thư mục chìa**: cấm bằng code (chốt ở `chia.py`), hay chỉ là luật cho người vận hành? Khớp P6 là cấm bằng code.

## Dọn dẹp

`D:\Zero` ở HEAD `79a7a2d`, `git status` không dòng nào, không bị đụng. `D:\Javis` không bị đụng. Thư mục `k5` đã xoá hẳn. Không còn tiến trình `python.exe` nào của em: ba tiến trình còn lại là hai `server\main.py` của Javis (22844, 22860) và `b2.py` số 18196 kẹt từ lượt ba, để nguyên.
