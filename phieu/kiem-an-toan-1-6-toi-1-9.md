---
type: project
created: 2026-12-19
updated: 2026-12-19
---
# Kiểm độc lập về an toàn, lát 1.6 tới 1.9 của Zero

**Kết luận: CHƯA ĐẠT để khoá. Cửa vào `nhan_dien` và cổng một ngăn viết chặt, nhưng có 7 nhóm đường vượt rào tái hiện được ở tầng dưới nó (ngữ cảnh cấp chu lọt ra ngoài, quyền xem tin lời bên gọi, kho thật bị coi là kho thử, kho khoá và thùng rác không xét cấp, sổ vết báo lành khi đã bị xoá trắng, hàm che để lọt mật khẩu nhiều chữ). Phải sửa trước khi lát 1.10 dựng máy chủ lên trên.**

Cách kiểm: đọc toàn bộ code của bốn lát và hợp đồng liên quan, đối chiếu Nguyên lý (P6, C8, C10.4, F20, F22 tới F24), phỏng vấn, thiết kế, Nền kỹ thuật. Mọi điểm ở mục LỌT đều đã chạy thật trên một bản `git clone` của `D:\Zero` ở commit `a78f04c` trong thư mục tạm (đã xoá), dùng `.venv` của kho chỉ để đọc. `D:\Zero` không bị đụng (`git status` rỗng trước và sau). Điểm nào chỉ đọc code mà chưa chạy thì ghi rõ "chưa chạy".

Điều kiện chung của mọi điểm LỌT: hôm nay chưa có máy chủ, nên chưa có đường nào từ mạng tới các hàm này. Kẻ vượt rào ở đây là "code chạy trong tiến trình lõi mà không phải Sổ người": một lát sau gọi nhầm, một công cụ, một MCP tự viết, một bộ nối. Nguyên lý C8 đòi "không thể, chứ không chỉ không nên", nên em vẫn xếp là LỌT.

Điều tốt đã xác nhận (để khỏi nghi oan): `nhan_dien` không có giá trị mặc định nào rơi về Chủ; `tai_may` trong `nhan_dien` chỉ đúng khi đủ cả hai điều kiện (`so.py:180`); kho từ chối dòng `la_chu` thứ hai và từ chối sửa `la_chu`; `ngan_da_xong()` hôm nay luôn sai và không đọc cờ, biến môi trường, tệp cài đặt nào; dòng báo lần đầu đúng từng chữ với phiếu và thiết kế; cả kho chỉ có một chỗ gọi `sqlite3.connect` (`loi\kho\mo.py:50`); cấu hình không bao giờ trả trống; `ghi_roi_chay` ghi không được thì không chạy; trên Windows không có đường cất khoá dạng đọc được.

## LỌT (tái hiện được)

### L1. Ngữ cảnh cấp chu dùng để mở sổ lọt ra ngoài, dùng được vào việc khác (lát 1.9, gốc ở 1.6)
- Chỗ: `loi\nguoi\so.py:45-46` (`NGU_CANH_MO_SO`, hằng công khai, cấp chu), `so.py:544` (mở kho bằng nó), `loi\kho\mo.py:28-36` (`Kho.nguoi` giữ luôn ngữ cảnh đó), `mo.py:65-72` (`_duoc_mo` chỉ nhìn ô `cap`).
- Tái hiện trên KHO THẬT, cổng một ngăn đang đóng: lấy `lot = so.kho.nguoi` (hoặc `from loi.nguoi.so import NGU_CANH_MO_SO`). Kết quả chạy: `mo.mo_so_bo_nao(noi, lot, <bộ não khác>)` mở và đọc được dữ liệu; `QuyenXem.mo_xem(lot, ThuXem(loai="chat", ...))` cho mở, dòng vết ghi người xem là `nguoi_000...0` (người không có thật); `rac.don_rac(noi, lot, ...)` chạy; `mo_so_bo_nao(..., tao=True)` tạo được kho mới.
- Không lọt: `so.moi(lot, ...)` bị từ chối (so mã người với chủ thật), `mo_rieng` bị từ chối.
- Vì sao nặng: bất kỳ ai cầm được đối tượng Sổ người (mọi cửa vào đều cầm) là cầm một ngữ cảnh "anh" không qua nhận diện, không gắn với người nào, vết ghi sai người. Trái P6 và trái câu của thiết kế "không rõ là ai thì không bao giờ coi là anh".
- Sửa đề nghị: `loi\kho\mo.py` thêm một lối riêng `mo_he_thong_cho_so_nguoi(noi)` không nhận và không sinh ra `NguCanhNguoi` (kho mang dấu "do Sổ người mở", `Kho.nguoi` trống); bỏ hẳn hằng `NGU_CANH_MO_SO`. Bàn giao 1.9 điểm chờ 5 đã nêu hướng này nhưng xếp là việc kỹ thuật; em xếp là lỗ phải vá.

### L2. `QuyenXem` tin ô `cap` trong ngữ cảnh, không đọc lại sổ, không qua cổng một ngăn (lát 1.9)
- Chỗ: `loi\nguoi\xem.py:51-54` (chỉ kiểm kiểu), `xem.py:77` (`la_chu = nguoi.cap == "chu"`), `xem.py:94` (Quản lý theo ô `cap`).
- Tái hiện:
  1. Kho thật: dựng tay `NguCanhNguoi(nguoi=<mã một Thành viên>, cap="quan_ly", ...)` rồi `mo_xem` chat người khác: ĐƯỢC MỞ. Cùng ngữ cảnh đó gọi `so.theo_bo_nao` thì bị `ChuaMoNgan`. Tức xem.py là đường duy nhất của lát không đi qua cổng.
  2. Kho thật: người Y tự khai `cap="chu"`: ĐƯỢC MỞ chat người X.
  3. Kho thử: Quản lý đã bị hạ xuống Chỉ hỏi, rồi bị KHOÁ; ngữ cảnh cũ lấy trước đó vẫn `mo_xem` được chat Thành viên. Trái lời bàn giao "bỏ người là mất quyền ngay" ở phần xem.
- Sửa đề nghị: `mo_xem` tự tra bảng `nguoi` và `vai` mỗi lần (người còn `dang_dung`, cấp còn đúng, `la_chu` thật), và gọi cùng cổng `_con_mo` như `theo_bo_nao`. Bài T1.37 phải quét cả `QuyenXem`.

### L3. Kho thật bị coi là kho thử chỉ bằng tên thư mục (lát 1.9)
- Chỗ: `loi\nguoi\bang.py:63-66` (so `kho.duong.parent.name` với chữ `ZeroDuLieu-thu`), `loi\kho\noi.py:13-15` (gốc chỉ cần là đường dẫn đủ, không `resolve`, không cấm lối nối).
- Ai đặt được gốc dữ liệu: bất kỳ code nào dựng `NoiDuLieu(goc)`; hôm nay chưa có lệnh chạy thật, lát 1.10 sẽ là nơi đặt.
- Tái hiện:
  1. Lối nối: tạo lối nối tên `ZeroDuLieu-thu` trỏ vào thư mục dữ liệu thật, mở Sổ người qua lối nối: `kho_thu` là đúng trên CHÍNH tệp `he_thong.sqlite` thật. Người khác chủ đã có trong sổ vào được qua cổng tại máy; `moi(...)` thêm được một Quản lý mới vào sổ thật. Mở lại bằng đường thật thấy người đó nằm trong sổ.
  2. Đổi tên thư mục dữ liệu thật thành `ZeroDuLieu-thu` (hay chép dữ liệu thật sang thư mục tên đó "để thử"): thành kho thử.
  3. Đường có `..` ở giữa (`...\x\..\ZeroDuLieu-thu`): là kho thử. Chiều ngược: kho thử mở bằng tên viết hoa khác (`ZERODULIEU-THU`, Windows vẫn mở được) hay gốc kết thúc bằng `bo_nao\..` thì bị coi là kho THẬT.
- Kho thử đọc được dữ liệu kho thật không: code không tự trỏ sang, nhưng `mo_kho` không cấm lối nối trên đường tới tệp kho (`mo.py:98-107`). Một lối nối `ZeroDuLieu-thu\bo_nao\<mã>` trỏ sang bộ não thật cùng mã sẽ mở được (dòng nhận mặt `ve_kho` khớp). Chưa chạy ca này.
- Mức rủi ro: cần quyền ghi hệ thống tệp hoặc lỗi của chính người vận hành, không cần kẻ tấn công từ xa. Nhưng hậu quả là tắt hẳn cổng một ngăn mà không để lại dấu gì, và ca "chép dữ liệu thật ra để thử" rất dễ xảy ra. Em xếp cao.
- Cách chặt hơn mà vẫn khớp bản gốc (Nền kỹ thuật chỉ viết đúng một đường `D:\ZeroDuLieu-thu\`): (a) ghi dấu "kho thử" vào `ve_kho` đúng một lần lúc tạo kho, có trigger cấm sửa; kho thử là kho có dấu VÀ nằm trong thư mục đúng tên; lệch một trong hai thì không mở; (b) `resolve(strict=True)` gốc dữ liệu và từ chối nếu khác đường đã đưa, từ chối lối nối ở gốc và trên đường tới tệp kho; (c) kho thật ghi dấu "kho thật" lúc `dung_chu_dau_tien`, có dấu đó thì không bao giờ là kho thử dù tên gì. Xem câu hỏi 1.

### L4. Kho khoá và kho hệ thống mở cho mọi ngữ cảnh, kể cả khách (lát 1.6)
- Chỗ: `loi\kho\mo.py:65-72` (`_duoc_mo` không có luật nào cho loại `he_thong`, `khoa`), `loi\kho\kho_khoa.py:56-81` (`cat` chỉ xét bộ não), `kho_khoa.py:97-104` (`mo` không xét cấp, không xét `chu_tai_khoan`).
- Tái hiện (chìa giả như bài của lát, vì Windows chưa có chìa thật): một ngữ cảnh cấp `khach` của bộ não: đọc được khoá chung của cả hệ thống; đọc được token gắn `chu_tai_khoan` của người X trong bộ não; GHI ĐÈ được token đó bằng giá trị khác (`INSERT OR REPLACE`, cùng mã); mở `he_thong.sqlite` và đọc bảng `nguoi`.
- Vì sao: lượt trả lời khách cần token kênh, nên "khách mở được khoá" có phần đúng ý. Nhưng đọc token cá nhân của người khác trái câu 94 ("email, lịch cá nhân chỉ chủ tài khoản") và C8.4; ghi đè token là đổi nơi dữ liệu chảy tới (F23). Hợp đồng M6 ghi "chỉ hàm của M6 mở được", code chưa ép.
- Sửa đề nghị: `mo` với dòng có `chu_tai_khoan` chỉ cho ngữ cảnh của đúng người đó (và lượt hệ thống của M6); `cat` đòi Quản lý, chủ, hoặc chính chủ tài khoản; cấp khách không `cat`; `mo_he_thong` chỉ cho lối riêng của Sổ người, Sổ vết, thùng rác.

### L5. Thùng rác: khách bỏ được cả bộ não khác; dòng `rac` bị sửa thì `don_rac` xoá ra ngoài (lát 1.7)
- Chỗ: `loi\kho\rac.py:319-325` (loại `bo_nao` đi sổ hệ thống, không xét cấp, không xét bộ não), `rac.py:194-196` (`MonRac(*dong)` không kiểm lại mã), `rac.py:426-428` và `238-246` (`_xoa_han` lấy nền từ `mon.bo_nao`).
- Tái hiện 1: ngữ cảnh cấp `khach` của bộ não một gọi `bo_vao_rac(loai="bo_nao", cho_cu=<mã bộ não hai>)`: cả thư mục bộ não hai bị chuyển vào thùng rác. Bàn giao 1.7 có nhắc "không xét cấp, Cửa quyền quyết", nhưng không nói là người của bộ não khác, kể cả khách, cũng làm được. Bộ não kín (câu 11) phải giữ ở tầng kho.
- Tái hiện 2: ghi tay một dòng `rac` có `bo_nao='..'`, `ma='rieng'` vào sổ của một bộ não rồi gọi `don_rac`: cả thư mục `rieng\` (ngăn riêng của mọi người) bị xoá hẳn, có dòng vết, báo "đã dọn". Câu trả lời cho câu hỏi 7: đường dẫn `..` và lối nối do NGƯỜI đưa vào đều bị chặn đúng (12 kiểu `cho_cu`, lối nối); nhưng mã món và mã bộ não đọc LẠI TỪ SỔ thì không được kiểm, nên ai ghi được bảng `rac` (mọi code cầm `kho.nd` của bộ não đó) là xoá được ngoài `thung_rac\<bo_nao>\`.
- Sửa đề nghị: lúc đọc dòng `rac` kiểm `ma_dung(mon.ma, "rac")`, `ma_dung(mon.bo_nao, "bo_nao")` và `mon.bo_nao` phải bằng bộ não của sổ đang mở; `_xoa_han` nhận nền là `noi.goc\thung_rac\<mã đã kiểm>`. `bo_vao_rac` loại `bo_nao` đòi cấp chu (chỉ anh tạo bộ não), loại khác từ chối cấp khách trừ đồ khách tạo.
- `lay_lai` theo câu 234: ĐÚNG (người xoá, người tạo, Quản lý của đúng bộ não, anh; khách không). Không ghi đè: đúng, `rac.py:387-388` và `275-276` đều chặn; trên Linux còn một khe rất hẹp giữa lúc kiểm và lúc `os.rename` (rename của Linux đè tệp có sẵn), chưa chạy.

### L6. Sổ vết báo lành trong bốn ca đã bị can thiệp; hai hàm bỏ chữ không xét người (lát 1.8)
- Chỗ: `loi\vet\so.py:178-188` (`_moc_khop`), `so.py:291-309` (`kiem_so`), `so.py:321-343` (`xoa_chu`), `so.py:345-369` (`rut_gon`).
- Tái hiện, từng ca là một lần chạy:
  1. Xoá hết dòng `vet` VÀ dòng `vet_moc`: `kiem_so().lanh` là đúng, `kiem_chuoi()` trả trống, `ghi` nhận dòng mới. Trái lời chú đầu tệp và bàn giao ("thay sổ rỗng thì không lành, ghi từ chối"). Bài `test_cat_duoi_xoa_trang_va_mat_moc_cuoi_khong_bao_gio_bao_lanh` chỉ thử khi mốc còn nguyên.
  2. Cắt đuôi rồi sửa mốc cho khớp, mốc không ký: lành. Bàn giao 1.8 điểm 2 có nói. Lưu ý: Sổ người lát 1.9 mở Sổ vết KHÔNG có `ky` (`so.py:546`), tức sổ vết của kho hệ thống hôm nay cắt đuôi được.
  3. CÓ chữ ký: cắt đuôi rồi đặt lại dòng mốc CŨ đã ký (chép từ trước): lành. Chữ ký chỉ gắn "số dòng, dòng cuối, vân tay", không có gì chống phát lại. Bàn giao không nói.
  4. `UPDATE vet SET noi_dung_da_che='', da_xoa=1` lên dòng `doi_quyen`, không có dòng `xoa` nào: lành (bàn giao điểm 5 có nói).
  5. `rut_gon(luc, han_thuong=1, han_giu_lau=1)`: bỏ chữ của MỌI dòng ngay, kể cả dòng tiền và quyền; không cần `NguCanhNguoi`, không ghi dòng vết nào, sổ vẫn lành. `rut_gon(luc=<10 năm sau>)` cũng vậy.
  6. `xoa_chu`: ngữ cảnh Chỉ hỏi xoá được chữ của dòng `doi_quyen` (dòng phải giữ 5 năm theo câu 146); dòng `xoa` do bên gọi đưa nên ghi người là `zero`, không buộc bằng người đang gọi.
- Kết luận cho câu hỏi 8: sửa một ô, xoá giữa, chèn tay, bỏ dòng đầu, cắt đuôi vụng: bắt được. Cắt đuôi khéo, xoá trắng cả mốc, phát lại mốc cũ, bỏ chữ: không bắt được.
- Sửa đề nghị: mốc cuối luôn tồn tại từ lúc tạo sổ (dòng `so_dong=0` có ký), mất dòng mốc là hỏng; mốc mang số đếm chỉ tăng được neo ra ngoài tệp sổ (tệp neo ở `khoa_tai_may` hay kho hệ thống giữ mốc của sổ bộ não); `mo_so_nguoi` phải có `ky` trước khi lên kho thật; `rut_gon` và `xoa_chu` đòi `NguCanhNguoi`, tự ghi dòng vết mang đúng người gọi, hạn có sàn; dòng `da_xoa` phải có dòng `xoa` hoặc dấu rút gọn trỏ tới.

### L7. Hàm che để lọt chữ nhạy cảm (lát 1.8)
- Chỗ: `loi\vet\che.py:44-47` (`_O`), `che.py:48-51` (`_MAT_KHAU`), thứ tự ở `che.py:83-84`; `che.py:53-55` (số thẻ, điện thoại); `loi\vet\so.py:197-200` (chỉ che `noi_dung_da_che`).
- Kết quả chạy `che(...)` đích `luu`:
  - `password: correct horse battery staple` ra `password: [đã che] horse battery staple`. Cũng vậy với `pwd = ...`, `mat_khau: ...`, `api_key: ...`, và cả đích `gui_model`. Lý do: mẫu ô `ten=gia_tri` chạy trước, che đúng một chữ, rồi mẫu "che tới hết dòng" thấy `[đã che` nên bỏ qua. `mật khẩu: a b` (có dấu) thì che đủ.
  - Khối `-----BEGIN PRIVATE KEY-----`: không che.
  - Số thẻ viết `4111.1111.1111.1111` hay cách hai dấu trắng: không che, cả khi gửi model.
  - Điện thoại `0912 345 678`, `0912.345.678`, `+84 912 345 678`, số bàn 11 số: không che ở vết.
  - CMND 9 số: không che. `secret hunter2`, `token la abc...`, token Google `ya29...`: không che.
- Chữ chưa che vào vết: `ghi` chỉ che ô `noi_dung_da_che`. Em ghi một dòng `goi_model` có `ban_model="sk-abc..."` thì khoá nằm nguyên trong sổ. Các ô khác của dòng là danh sách đóng hoặc mã nên không lọt.
- Đích `gui_model` theo câu 236: đúng luật (thẻ, tài khoản, căn cước che; điện thoại để nguyên; không có đích nào bỏ che; đích lạ che hết). Sai lệch chỉ ở các mẫu sót nêu trên.
- Sửa đề nghị: ô có tên khoá thì che tới hết dòng (hoặc chạy `_MAT_KHAU` trước `_O`); thêm mẫu khối PEM; số thẻ và điện thoại cho phép chấm và nhiều dấu trắng; `ghi` cho `ban_model` qua `che` hoặc hợp đồng buộc nó là tên trong danh sách.

## NÊN SỬA

1. **`NguCanhNguoi` ai cũng dựng được, mọi rào "phải đưa NguCanhNguoi" tin nó** (1.9, 1.6). `so.py:262-274` (`_duoc_doi`) chỉ so `cap == "chu"` và mã người với chủ. Mã chủ không phải bí mật (nằm trong vết). Dựng tay ngữ cảnh mang mã chủ, `tai_may=True` là qua. Chưa chạy riêng ca này, đọc code. Đề nghị: ngữ cảnh mang dấu niêm do Sổ người đóng (HMAC bằng khoá sống trong tiến trình), kho và quyền xem kiểm dấu; hoặc mọi hàm nhận ngữ cảnh tra lại phiên trong sổ.
2. **Thêm cửa cho chính anh không đòi tại máy** (1.9). `so.py:270` và `389-396`: trên kho thật, ngữ cảnh chủ từ cổng ngoài gắn được một Telegram, khoá AI mới thành "anh" ở mọi bộ não. Ai chiếm được một phiên web của anh sẽ tự cấp cho mình cửa lâu dài. Xem câu hỏi 3.
3. **Hàm ghi thẳng sổ không qua cổng** (1.9). `so.py:286-321` (`_them_nguoi`, `_dat_vai`, `_them_cua`, `_them_phien`, `_dat_model`) và `bang.py:78` (`them`, hàm công khai). Lát 1.11 buộc phải gọi `_them_phien` vì chưa có hàm công khai mở phiên, tức lát sau sẽ quen gọi hàm vượt cổng. Đề nghị: hàm công khai `mo_phien` đi qua `_cho_vao`; bài quét cấm `._them_`, `._dat_`, `bang.them` ở ngoài `loi\nguoi\so.py`.
4. **Bài "tự quét mọi đường và cửa vào" chỉ quét một phần** (1.9). Quét thật: tập hàm công khai của `SoNguoiThat` phải bằng bảng `DUONG`, và hàm loại `cua_vao`, `doi_nguoi_khac` bị thử trên 13 cửa. Kê tay: việc xếp loại từng hàm (`so.py:50-57`); hàm xếp `siet`, `cua_minh`, `doc` không bị thử gì; không quét `QuyenXem`, hàm cấp module, hàm bên trong. Một hàm mới mời người mà xếp nhầm là `doc` thì bài vẫn xanh.
5. **`chon_nguon` trả tài khoản cho người khác chủ trên kho thật khi ngăn chưa xong** (1.9). `so.py:475-489`. Đã chạy: trả `TaiKhoan(... ngan='chung')`. Hợp đồng ngăn ghi "lượt khác anh thì TuChoi, không chạy tạm"; nên từ chối ngay ở đây.
6. **Cửa không được so với cổng** (1.9). `so.py:180`. Đã chạy: cửa `telegram` kèm dấu hiệu cổng tại máy cho ra `tai_may=True`. Telegram, Zalo, cửa khách không bao giờ là tại máy; khoá AI phải vào cổng công cụ. Trên kho thử đây chính là đường "người thử tại máy" của bài, nên luật kho thử đang dựa vào một tổ hợp không có thật.
7. **Cổng một ngăn mở được bằng gán thuộc tính trong tiến trình** (1.9, 1.5). Không có cờ, biến môi trường, tham số, tệp cài đặt, hay lệnh nhập theo cấu hình nào (đã grep `environ`, `getenv`, `importlib`, `__import__`, `setattr` trong `loi\`: không có). Nhưng: `so._cong` là thuộc tính thường (`so.py:113`), `cong_ngan._khoa_cua_loi`, `cong_ngan._tu_thu_cua_lan_khoi_dong`, `bang.TEN_KHO_THU` đều gán đè được; bài của lát mở cổng đúng bằng cách đó. `van_tay_code_dang_chay` băm tệp trên đĩa lúc gọi, không phải code đã nạp (`cong_ngan.py:55-61`). Ngoài lát: `loi\hop_dong\gia\m1_nguoi.py:14` (Sổ người giả nằm trong cây sản phẩm, mặc định `kho_that=False`, tức mặc định không có cổng) và `m2_quyen.py:435` (`dat_tinh_trang` nhận `ngan_da_xong` là hàm bên gọi đưa). Đề nghị: lát 1.10 có bài "máy chủ thật không nhập `loi.hop_dong.gia`", và đúng một nguồn `ngan_da_xong`.
8. **`vi_sao`, `dong`, `tin_bao` là đường xem ngoài vết** (1.8, chạm phiếu 1.9 điểm 7). `loi\vet\so.py:212-220` và `251-261`: mọi người không phải khách của bộ não đọc được vết của mọi việc (đã chạy với Chỉ hỏi), không ghi dòng `xem`; trên kho hệ thống không xét gì; hai thuộc tính `dong`, `tin_bao` (`311-319`) không xét người. Vết mang tóm tắt nội dung việc, nên đây là xem chat người khác bằng cửa sau. Xem câu hỏi 5.
9. **Quyền xem không xét nhóm, tin `ThuXem` của bên gọi** (1.9). `xem.py:75-99` không đọc `nguoi.nhom.cap_thap_nhat`: Quản lý hỏi trong nhóm có người lạ vẫn được mở chat nhân viên. Đã chạy: bên gọi dán nhãn `loai="viec"` cho một việc của tôi, hay quên cờ `ca_nhan`, thì anh mở được. Bàn giao có nói (điểm 10); em nhấn: khi có bảng thật, `QuyenXem` phải tự tra bằng mã, không nhận lời tả.
10. **Kiểm quyền tệp trên Windows không xét CHỦ của tệp** (1.6). `loi\kho\quyen_tep.py:89-112`: mã chủ chỉ dùng để đổi dòng "quyền của chủ". Tệp do tài khoản khác làm chủ mà danh sách quyền sạch thì qua; chủ tệp luôn tự cấp lại quyền được. Nhánh Linux có xét chủ. Chưa chạy (đổi chủ cần quyền riêng). Cũng chưa xét: tệp `-wal`, `-shm`, bản `.truoc-*`, `thung_rac\`, `cau_hinh.json`, thư mục cha của gốc. Không có tham số nào tắt kiểm; lỗi đọc quyền thành lời báo và không mở (đóng đúng chiều).
11. **Tệp chìa trên Linux nằm cạnh dữ liệu ở dạng base64** (1.6). `noi.py:30-32`, `chia.py:25-29`. Nền kỹ thuật dòng 26 ghi "chìa không nằm cạnh dữ liệu". Sao lưu cả thư mục dữ liệu là sao luôn chìa. Trái nguồn (Nền kỹ thuật đứng trên phiếu). Đổi một dòng ở `noi.py`.
12. **Cấu hình: ghi không cần người, không vết; đọc thì lùi về bản cũ khi bản đang dùng bị khoá thoáng qua** (1.6). `cau_hinh.py:136` và `57-74`, `90-99`. Không trả trống (đúng). Nhưng sáu lần đọc hỏng trong khoảng 0,6 giây là dùng bản trước, có thể mang mức rộng hơn bản hiện tại; lời báo chỉ nằm trong kết quả trả về nếu bên gọi không đưa hàm `bao`.
13. **Giờ do bên gọi đưa quyết việc xoá hẳn** (1.7, 1.8). Đã chạy: `don_rac(luc=<tương lai xa>)` xoá hẳn món vừa bỏ một phút trước; `rut_gon` tương tự. Nên so `luc` với giờ lớn nhất đã ghi trong sổ và từ chối bước nhảy vô lý, hoặc lấy giờ từ một đồng hồ duy nhất của lõi.
14. **`khoi_phuc_truoc_doi` so đường dẫn bằng chữ** (1.6). `doi_khuon.py:79`: `is_relative_to` không gỡ `..`, và ô `cap` lấy từ ngữ cảnh bên gọi. Chưa chạy.
15. **Dòng vết của Sổ người có thể nói điều không xảy ra** (1.9). `so.py:395-396`, `423-427`: ghi "Thêm cửa", "Thu hồi cửa vào <chữ bên gọi đưa>" trước khi biết việc có thành hay không. Vết trước việc sau là đúng luật, nhưng cần dòng kết quả, và `cua_vao` phải được `ma_dung` trước khi vào vết.

## NHỎ

- Người lạ nhắn bot: mỗi tin một dòng `tu_choi_vao`, loại giữ 5 năm, chưa giới hạn nhịp (`so.py:150-152`): làm đầy sổ được.
- `KhongBietLaAi` khác `ChuaMo`: cửa vào phải trả cùng một câu, không thì lộ ai có trong sổ (bàn giao 1.9 điểm 3).
- Phiên web không có hạn, chưa có hàm thu hồi phiên (`thu_hoi_cua_vao` chỉ đụng bảng `cua_vao`). Việc của lát 1.11.
- `chon_model` trả model loại `gia` trên kho thật nếu có dòng; Nền kỹ thuật ghi `gia` chỉ nhận trên kho thử.
- Tham số `thu_muc_doi` của các hàm mở kho chỉ để bài dùng (`mo.py:98`).
- `don_rac`: món đã có ô `vet` thì lần dọn không ghi vết mới (`rac.py:416`), kể cả khi ô đó bị điền tay.
- `cho_cu="a.txt."` trên Windows được nhận như một tên khác của `a.txt`; không thoát ra ngoài (đã chạy).
- OTP, mã PIN không che. Phần đuôi tệp WAL còn chữ cũ (bàn giao 1.8 điểm 10).
- Từ chối xem không ghi vết; mở xem thứ của chính mình cũng ghi vết.
- Khách không thấy dòng báo lần đầu. Khớp câu 38 (báo nhân viên), không phải lỗi.

## Trả lời gọn mười câu hỏi

1. Nhận diện: qua `nhan_dien` thì không có đường nào cho người không rõ hay người khác Chủ lên cấp chu, không có mặc định rơi về Chủ, `tai_may` cần đủ hai điều kiện. Ngoài `nhan_dien` thì có: L1 (ngữ cảnh mở sổ lọt ra, dùng được vào mở kho, xem, dọn rác), NÊN SỬA 1, 6.
2. Cổng một ngăn: luôn sai trong code đang có; không cờ, biến môi trường, tham số, tệp nào mở được; chỉ gán thuộc tính trong tiến trình mới mở (NÊN SỬA 7). Mời, đặt cấp, thêm cửa, cho nhóm, nhận diện đều gọi nó. Không gọi: `QuyenXem` (L2), `chon_nguon`, các hàm ghi thẳng. Bài quét: quét thật một nửa, kê tay một nửa (NÊN SỬA 4).
3. Kho thật hay kho thử: L3.
4. Ai xem được gì: luật trong `xem.py` khớp phiếu điểm 6 tới 9, T1.3, T1.31 và câu 38, 52, 66, 70, 94, 144 khi ngữ cảnh và `ThuXem` là thật. Việc của tôi, trí nhớ riêng: qua `mo_xem` và `mo_rieng` Chủ không mở được; đường còn lại là bên gọi dán sai nhãn, ngữ cảnh dựng tay mang mã người đó, và việc anh là quản trị Windows đọc thẳng tệp `rieng\<người>\so.sqlite` (không mã hoá; code không chặn được, nên nói thật với người dùng). Đường xem không vết: `vi_sao`, `dong`, mở thẳng sổ bộ não bằng `mo_so_bo_nao` (chưa có gì ép gọi `mo_xem` trước khi đọc).
5. Dòng báo: đúng từng chữ. Không cài đặt nào tắt. Mọi đường qua `nhan_dien` của người trong Zero đều gặp nó, kể cả anh. Dùng được mà chưa thấy: chỉ bằng ngữ cảnh không qua `nhan_dien` (L1, NÊN SỬA 1), và `da_thay_bao_xem` tin lời cửa vào là đã hiện.
6. Kho: một chỗ nối SQLite duy nhất, đã grep cả kho (bài của lát chỉ quét `loi\kho\`). Quyền tệp: NÊN SỬA 10. Kho khoá: Windows không có dạng đọc được; Linux NÊN SỬA 11; ai mở: L4. Cấu hình: không bao giờ trống; NÊN SỬA 12.
7. Thùng rác: L5.
8. Sổ vết: L6, L7.
9. Bài: mục dưới.
10. Chỗ tự chọn: mục dưới.

## Bài xanh mà chưa chứng minh điều tên bài nói

| Tệp, bài | Thiếu gì |
|---|---|
| `vet\test_so_vet_that.py`, `test_cat_duoi_xoa_trang_va_mat_moc_cuoi_khong_bao_gio_bao_lanh` | Chỉ thử cắt đuôi và sổ rỗng khi mốc còn nguyên. Xoá cả mốc, hay sửa mốc cho khớp, thì lành (L6 ca 1, 2). |
| `vet\test_so_vet_that.py`, `test_moc_cuoi_co_chu_ky_thi_sua_ca_dong_cuoi_lan_moc_van_bi_bat` | Không thử đặt lại mốc cũ đã ký (L6 ca 3). |
| `vet\test_che_khoa.py`, `test_khoa_gia_trong_chat_khong_toi_model_gia_khong_vao_cau_tra_loi_khong_vao_so` | Bài tự gọi `che` rồi mới đưa chữ vào lượt: chứng minh hàm `che`, không chứng minh đường tới model có che (bàn giao có nói). |
| `rac\test_thung_rac.py`, `test_don_rac_khong_bao_gio_xoa_ra_ngoai_thung_rac` | Gọi thẳng hàm bên trong `_xoa_han` với nền đúng; không thử dòng `rac` bị sửa (L5 ca 2). |
| `nguoi\test_cong_mot_ngan.py`, `test_quet_moi_duong_va_cua_vao_co_duong_moi_la_tu_them` | NÊN SỬA 4. |
| `nguoi\test_cong_mot_ngan.py`, `test_khong_co_bien_moi_truong_cai_dat_tham_so_nao_mo_duoc`; `nguoi\test_nhan_dien.py`, `test_khong_cai_dat_nao_ke_ca_cua_anh_tat_duoc_dong_co_dinh` | Đặt vài biến môi trường và ô cấu hình có tên do bài tự nghĩ, code vốn không đọc: luôn đúng. Phần có giá trị là đoạn grep chữ và soát chữ ký hàm. |
| `nguoi\test_cong_mot_ngan.py`, `test_ngan_da_xong_luon_sai_du_kho_co_dong_ky_dung` | Vá code đang chạy bằng `monkeypatch` (bàn giao có nói). Chứng minh ba nhánh có được đọc, đồng thời cho thấy gán thuộc tính là mở được. |
| `nguoi\test_nhan_dien.py`, `test_so_nguoi_that_qua_bo_bai_hop_dong_m1` | Chạy qua vỏ đổi mọi dấu hiệu thành cổng tại máy trên kho thử (bàn giao có nói): không chứng minh bản thật khớp hợp đồng với người từ cổng ngoài. |
| `nguoi\test_xem.py`, cả 10 bài | Chỉ chạy trên kho thử với ngữ cảnh thật; không bài nào thử ngữ cảnh dựng tay, ngữ cảnh cũ sau khi hạ cấp hay khoá, hay kho thật (L2). |
| `kho_du_lieu\test_mo_kho.py`, `test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi_khong_co_mac_dinh` | Phần "chỉ `mo.py` gọi `sqlite3.connect`" chỉ quét `loi\kho\`, không quét `loi\nguoi\`, `loi\vet\` và các thư mục sau này. |
| `kho_du_lieu\test_kho_khoa.py`, nhóm T1.36 | Chìa trên Windows là bản giả đảo bit (bàn giao có nói): bảng phủ xanh không có nghĩa T1.36 đủ. |

## Chỗ tự chọn và điểm chờ của bốn bàn giao, xếp loại

**Là quyết định tính năng, phải hỏi anh:** 1.9 điểm 2 (chủ kho thử phải tại máy), 3 (người lạ nhận câu gì), 9 (Quản lý không xem thứ của chủ; dự án, Team không mời thì Quản lý không thấy; Thành viên không xem việc, tệp của người khác), 12 (chỉ anh mời), 13 (nhóm Telegram); 1.6 điểm 3 (ai mở khoá nào, ngăn riêng anh cũng không mở), 4 (mất chìa); 1.7 điểm 5 (xoá bộ não thì thùng rác của nó ra sao) và hai chỗ của 1.7b (khách là người tạo có lấy lại không, người tạo là `zero`); 1.8 điểm 3 (sau rút gọn còn giữ ô nào), 4 (dòng nào giữ 5 năm), 7 (điện thoại che còn 3 số đầu 2 số cuối), 14 (ai xem vết).

**Trái nguồn hoặc lệch chữ nguồn:** 1.6 điểm 2 (tệp chìa cạnh dữ liệu, trái Nền kỹ thuật dòng 26); 1.8 lời "sổ rỗng thì không lành" (code không làm được, L6); 1.9 điểm 5 xếp ngữ cảnh mở sổ là việc kỹ thuật (thật ra trái P6, L1); 1.9 điểm 1 (phân biệt kho thử bằng tên: Nền kỹ thuật viết cả đường `D:\ZeroDuLieu-thu\`, code chỉ so tên thư mục cuối); 1.7 "Cửa quyền quyết ai xoá" dùng cho cả ranh giới bộ não (câu 11 phải giữ ở kho, L5).

**Chỉ là kỹ thuật, điều phối quyết được:** bảng chưa vào tệp đổi khuôn (1.7 điểm 1, 1.8 điểm 1, 1.9 điểm 6); HMAC định danh; `VACUUM INTO`; AES-GCM; `ve_kho`; đổi tên thay cho chép; 366 và 1827 ngày; `thu_muc_doi`; cách ký `kiem_ngan`; WAL; đọc lại 6 lần.

## Điều phải hỏi chủ dự án

1. **Kho thử nhận ra bằng gì.** (a) Chỉ tên thư mục như hiện nay. (b) Dấu ghi trong kho lúc tạo, cộng đúng đường `D:\ZeroDuLieu-thu\`, lệch là không mở. (c) Như b, thêm: kho đã từng dựng chủ thật thì không bao giờ thành kho thử. Khớp Nguyên lý: c (P6, cưỡng chế ở hạ tầng, không dựa vào tên).
2. **Bản thử có mở từ điện thoại không.** (a) Không, ai cũng phải tại máy, kể cả anh (hiện nay). (b) Riêng anh vào được từ ngoài. Khớp: a (câu 220, thiết kế M1).
3. **Gắn thêm Telegram, Zalo, khoá AI cho chính anh.** (a) Từ đâu cũng được (hiện nay). (b) Chỉ khi ngồi tại máy. (c) Từ ngoài thì ra thẻ phải gõ mã. Khớp: b hoặc c (P6, F20; đây là cấp quyền khó rút lại).
4. **Quản lý xem tới đâu trong bộ não mình.** (a) Chat, việc, tệp, email và lịch công ty của mọi người trừ anh; không xem dự án, Team khi không được mời (hiện nay). (b) Như a nhưng xem cả dự án, Team. (c) Như a nhưng không xem chat của Quản lý khác. Khớp: a khớp chữ câu 38 và 70; C4.6 chỉ đòi nói rõ, và dòng báo đang nói "Quản lý xem được trong bộ não của mình", nên nếu chọn a hay c thì dòng báo hơi rộng hơn sự thật.
5. **Ai đọc được vết "vì sao" của một việc.** (a) Mọi người trong bộ não trừ khách (hiện nay). (b) Như chat: người của việc đó, Quản lý, anh; có dòng vết xem. (c) Chỉ Quản lý và anh. Khớp: b (C10.4 phân quyền vết, C8.4, câu 38).
6. **Xoá chữ trong vết và hạn rút gọn.** (a) Ai trong bộ não cũng xoá được chữ dòng nào cũng được, hạn đặt bao nhiêu cũng nhận (hiện nay). (b) Chỉ anh và Quản lý xoá; dòng tiền, quyền, thẻ không xoá chữ trước 5 năm; hạn không thấp hơn 12 tháng và 5 năm. (c) Như b nhưng người có dữ liệu cá nhân được xin xoá phần của mình qua thẻ. Khớp: c (C4.6 quyền yêu cầu xoá, C10.4, câu 146).
7. **Token của email, lịch cá nhân trong kho khoá.** (a) Mọi lượt của bộ não mở được (hiện nay). (b) Chỉ lượt của chính chủ tài khoản. (c) Như b, thêm anh khi người đó bật cho xem. Khớp: b hoặc c (câu 94, 144, C8.4).
8. **Lấy lại cả một bộ não đã xoá.** (a) Quản lý của bộ não đó và anh (hiện nay, suy từ câu 234). (b) Chỉ anh. Khớp: b an toàn hơn (chỉ anh tạo bộ não, F20), a khớp chữ câu 234 nếu coi bộ não là "món của bộ não".
9. **Ai mời người vào bộ não.** (a) Chỉ anh (hiện nay). (b) Quản lý mời vào bộ não mình, anh duyệt bằng thẻ. Khớp: cả hai khớp câu 5; a là quyền tối thiểu.
10. **Trong nhóm chat có người chưa khai.** (a) Zero vẫn trả nội dung nội bộ theo cấp người hỏi (xem.py hiện nay). (b) Lấy cấp thấp nhất của nhóm: có người lạ thì coi như đang nói với khách. Khớp: b (P6, F23; hợp đồng đã có `cap_thap_nhat` cho đúng việc này).
11. **Người lạ nhắn bot.** (a) Im hẳn. (b) Một câu chung giống hệt câu "chưa mở". Khớp: cả hai, miễn là không phân biệt được người có trong sổ với người lạ; kèm giới hạn số dòng vết mỗi người lạ mỗi ngày.
12. **Số nào phải che thêm.** CMND 9 số, số điện thoại viết có dấu cách hay chấm, số thẻ viết có chấm. (a) Che hết ở vết, riêng điện thoại vẫn tới model. (b) Giữ như hiện nay. Khớp: a (C8.5, câu 236).
