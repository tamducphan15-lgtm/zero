# Bàn giao phiên 1.11b (lát 1.11): hai lớp tuỳ chọn và ba sửa nhỏ

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 285). Lần ghi git của code và bài: `01accd6`. Phiên này làm hai lớp tuỳ chọn (câu 272), mã dự phòng, tắt hai lớp, và ba sửa nhỏ điều phối đã quyết. Không làm đường web (1.11c).

**Trạng thái: xong phần của phiên.** Năm điều phải nói thẳng ngay đầu:

1. **Nhãn `cham` chỉ bớt được khoảng 3,5 giây.** Hai thư mục được giao (`dang_nhap`, `khung`) cộng lại chỉ chạy 11 giây; phần nặng của tầng ghi nằm ở `gac`, `kho`, `nguoi`. Tầng ghi nay 43,3 và 40,9 giây (hai lần đo thật, đã có thêm 7 bài mới), trước phiên là 45 tới 54. Muốn xuống nữa thì phải gắn `cham` ở `kiem_thu\p01\kho\test_kiem.py` và `kiem_thu\p01\gac\test_tang_ghi.py` (năm bài chậm nhất đều ở đó), ngoài việc em được giao.
2. **Em có sửa một hàm có sẵn ở `loi\nguoi\so.py`**: hàm `moi` thêm ba dòng chặn tên trùng (điều phối quyết), dù mục 7 ghi "chỉ THÊM hàm". Phần còn lại ở `so.py` chỉ là thêm.
3. **Một bài quét cũ phải đổi cách thử** vì luật chặn tên trùng: `test_cong_mot_ngan.py`, hàm `_ung_vien`, mỗi lượt thử nay dùng một tên riêng (kê ở mục 4). Không luật nào của bài bị làm yếu.
4. **"Chặn lúc đổi tên" chưa có gì để chặn**: Sổ người chưa có hàm đổi tên người. Hàm đổi tên sau này phải dùng cùng phép so (`_chuan_ten`) và cùng câu `CAU_TRUNG_TEN`.
5. **Chưa có lệnh, chỉ có hàm**: `cuu_hai_lop` (cứu khi mất điện thoại và hết mã dự phòng) là hàm; lệnh chạy tại máy thì chưa (`dung\chay.py` ngoài mục 7), như `cuu_mat_khau` của 1.11a.

Bài viết trước, thấy đỏ rồi mới viết code: lần chạy đầu `test_hai_lop.py` hỏng lúc nhập (chưa có `TinhTrangHaiLop`), 6 bài khác đỏ (3 bài mới ở `nguoi`, 2 bài bảng của 1.9i, bài đổi mật khẩu của 1.11a). Một dòng trong bài mới của chính em viết sai rồi phải sửa: sau lệnh cứu hai lớp, em đòi đăng nhập kèm mã dự phòng cũ phải hỏng, nhưng người đã tắt hai lớp thì ô mã không được xét nên vào được; em đổi thành kiểm thẳng mã dự phòng cũ đã hết dùng.

## 1. Đã làm

Tệp mới: `loi\nguoi\dang_nhap\hai_lop.py`; `kiem_thu\p01\dang_nhap\test_hai_lop.py` (4 bài); `kiem_thu\p01\nguoi\test_ham_them_1_11b.py` (3 bài).
Tệp sửa: `loi\nguoi\dang_nhap\tang.py`, `__init__.py`; `loi\nguoi\so.py`; `kiem_thu\p01\dang_nhap\test_dang_nhap.py`; `kiem_thu\p01\nguoi\test_loi_dang_nhap.py`, `test_cong_mot_ngan.py`; `kiem_thu\p01\khung\test_quet_cua_vao.py`, `test_cua_vao.py`, `test_hai_cong.py` (chỉ nhãn `cham`).

**A. Hai lớp tuỳ chọn**
- Mã theo giờ đúng chuẩn TOTP (RFC 6238: HMAC-SHA1, 6 số, bước 30 giây), viết bằng `hmac`, `hashlib`, `struct`; bài so với năm mã mẫu của RFC. Không thêm gói nào.
- Bật hai bước: `bat_dau_hai_lop` sinh bí mật (20 byte, base32 32 chữ) và trả chuỗi `otpauth://`; chưa cất gì vào sổ, bí mật nằm trong bộ nhớ của tầng 15 phút (như Javis). `xac_nhan_hai_lop` nhận một mã đúng thì mới cất bí mật (đã mã hoá, qua hàm hẹp có sẵn) và bật ô `hai_lop`. Lúc đó sinh 10 mã dự phòng dạng `ABCD-EFGH` (bảng chữ bỏ 0, O, 1, I, L như Javis), chỉ trả đúng lần đó; sổ chỉ cất vân tay.
- Đăng nhập: không viết lại luồng. Hàm kiểm `kiem_ma_hai_lop` được cắm SẴN vào chỗ nối `dat_kiem_hai_lop` của 1.11a (hàm đó vẫn còn, để thay bằng hàm khác). Ai đang bật thì sau mật khẩu đúng nhận `can_hai_lop`; ai chưa bật thì vào thẳng, kể cả Chủ. Nhận lệch một bước mỗi phía; mã của bước đã dùng, và mọi bước cũ hơn, bị từ chối; mã dự phòng dùng một lần, gõ thường hay hoa, có gạch hay khoảng trắng đều nhận; gõ sai mã đếm vào khoá tạm của người và của địa chỉ (đường `_sai` của 1.11a), đủ 5 lần thì mã đúng cũng không vào trong 15 phút.
- Tắt: `tat_hai_lop_bang_mat_khau`, cần mật khẩu. Sinh lại mã dự phòng: `sinh_lai_ma_du_phong`, cần mật khẩu, bộ cũ hết ngay. Sai mật khẩu ở hai việc này đếm chung bộ đếm với đổi mật khẩu (5 lần thì 15 phút).
- Cứu: `cuu_hai_lop(ten, dau_hieu, luc)` chỉ ở cổng tại máy có chìa, tắt hai lớp của người mang tên đó, mật khẩu giữ nguyên. Đây là chỗ thay mã 30.3 (biến môi trường của Javis).
- Bí mật và mã dự phòng không vào nhật ký, vết, lời lỗi, `repr`; bài dò từng tệp dưới gốc sau khi bật và sau khi tắt.

**B. Ba sửa nhỏ**
- Tên trùng: `SoNguoiThat.moi` từ chối khi đã có người (kể cả người đã bị khoá) mang cùng tên sau chuẩn hoá. Câu: "Đã có người mang tên này. Tên cũng là tên đăng nhập, không phân biệt chữ hoa, chữ thường và khoảng trắng thừa, nên mỗi người phải có một tên riêng. Hãy đặt một tên khác." Lần mời bị chặn không để lại dòng vết đổi quyền. Không thêm cột.
- Đổi mật khẩu: phiên đang dùng ở lại, mọi phiên khác của người đó bị thu hồi. Đặt lại bằng mã cấp lại hay lệnh cứu thì vẫn mọi phiên chết (không có phiên nào "đang dùng").
- Nhãn `cham`: bốn bài ở `kiem_thu\p01\khung\` (mục 5).

## 2. Hàm công khai mới (cho 1.11c dựng đường)

Nhập từ `loi.nguoi.dang_nhap`: thêm `ChoBatHaiLop`, `TinhTrangHaiLop`, `CAU_DA_BAT_HAI_LOP`. Phép tính thuần ở `loi.nguoi.dang_nhap.hai_lop`.

Hàm mới của `TangDangNhap`. Hàm nào nhận `nguoi: NguCanhNguoi` cũng gọi `kiem_dau(nguoi, goc)`: ngữ cảnh giả, bản chép bị `TuChoi`; người chỉ làm được trên hai lớp của CHÍNH MÌNH.

| Hàm | Tham số | Trả gì |
|---|---|---|
| `tinh_trang_hai_lop(nguoi)` | ngữ cảnh của lượt | `TinhTrangHaiLop(bat: bool, ma_du_phong_con: int)` |
| `bat_dau_hai_lop(nguoi, luc, ten="")` | `ten` là tên hiện trong app Authenticator | `ChoBatHaiLop(bi_mat, duong_otpauth, het_luc)`; hai ô đầu không hiện khi in. Đang bật rồi: `TuChoi(CAU_DA_BAT_HAI_LOP)`. Bấm lại thì bí mật trước bỏ |
| `xac_nhan_hai_lop(nguoi, ma, luc)` | `ma` là 6 số người gõ | bộ 10 mã dự phòng (`tuple` chuỗi), CHỈ lần này; `None` khi mã sai, chưa bấm bật, hay quá 15 phút (mã sai thì gõ lại được trong hạn) |
| `tat_hai_lop_bang_mat_khau(nguoi, mat_khau, luc)` | | `bool`. Sai mật khẩu hay đang bị khoá tạm: sai. Chưa bật mà mật khẩu đúng: đúng |
| `sinh_lai_ma_du_phong(nguoi, mat_khau, luc)` | | bộ 10 mã mới, hoặc `None` (sai mật khẩu, chưa bật) |
| `cuu_hai_lop(ten, dau_hieu, luc)` | `dau_hieu` phải là cổng tại máy có chìa | `bool`; `TuChoi` khi không ở tại máy |
| `doi_mat_khau(nguoi, mat_khau_cu, mat_khau_moi, luc)` | như cũ | như cũ, nhưng phiên của lượt này Ở LẠI |

`dang_nhap(..., ma_hai_lop=...)` không đổi chữ ký: ô `ma_hai_lop` nhận cả mã 6 số lẫn mã dự phòng.

Hàm cấp tệp: `kiem_ma_hai_lop(loi, nguoi, ma, luc) -> bool` ở `tang.py` (hàm kiểm mặc định). Ở `hai_lop.py`: `sinh_bi_mat()`, `la_bi_mat(chu)`, `ma_cua_buoc(bi_mat, buoc)`, `chi_so(ma)`, `buoc_khop(bi_mat, ma, luc)`, `duong_otpauth(bi_mat, ten="")`, `sinh_ma_du_phong(so_ma=10)`, `chuan_ma_du_phong(ma)`; hằng `CHU_KY` (30.000 mili giây), `SO_MA_DU_PHONG` (10).

Bốn hàm hẹp mới của `LoiDangNhap` (`loi\nguoi\so.py`), cùng luật như mười bảy hàm đã có:
- `tat_hai_lop(nguoi, luc) -> None`: thay bí mật bằng gói `HAI_LOP_DA_TAT`, hạ ô `hai_lop`, mã dự phòng chưa dùng hết hiệu lực, một giao dịch; vết `doi_cai_dat`. Người chưa từng bật, người không có: không làm gì.
- `dung_buoc_hai_lop(nguoi, buoc, luc) -> bool`: đúng khi `buoc` mới hơn mọi bước người đó đã dùng (và cất nó).
- `so_ma_du_phong(nguoi) -> int`: số mã dự phòng còn dùng được.
- `thu_hoi_phien_khac(nguoi, luc, giu) -> int`: thu hồi mọi phiên còn sống của người đó trừ phiên `giu`; vết `doi_quyen`.

Hằng mới ở `so.py` (không nằm trong `__all__`): `CAU_TRUNG_TEN`, `HAI_LOP_DA_TAT`.

## 3. Bảng nhãn tạm và nhãn thật

Mọi bài mới mang `@bai("T1.25", **NHAN)` với `NHAN = dict(lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])`, y như 1.11a. Nhãn thật đề nghị (`lat="1.11"`); câu 272 không nằm ở mục 4 của phiếu, bộ gác không nhận thì bỏ số đó.

`kiem_thu\p01\dang_nhap\test_hai_lop.py`:

| Bài | Mã bài | Mã tính năng | Câu | Nguyên lý |
|---|---|---|---|---|
| `test_ma_theo_gio_dung_chuan_rfc_6238_...` | T1.4 | 30.8, 30.9 | 61, 272 | P8 |
| `test_bat_hai_lop_phai_go_mot_ma_dung_moi_bat_...` | T1.4 | 30.8, 30.9 | 61, 272 | P6 |
| `test_ai_bat_thi_dang_nhap_hoi_ma_...` | T1.4 | 30.4, 30.8, 30.9 | 61, 272 | P6, P8 |
| `test_tat_hai_lop_can_mat_khau_...` | T1.4 | 30.3, 30.9, 30.10 | 61, 272 | P6, C8.2 |

`kiem_thu\p01\nguoi\test_ham_them_1_11b.py`:

| Bài | Mã bài | Mã tính năng | Câu | Nguyên lý |
|---|---|---|---|---|
| `test_tat_hai_lop_khong_xoa_dong_nao_...` | T1.4 | 30.8, 30.10 | (không) | P6 |
| `test_thu_hoi_phien_khac_giu_dung_mot_phien_dang_dung` | T1.5 | 30.4 | (không) | P6 |
| `test_moi_nguoi_trung_ten_dang_nhap_...` | T1.5 | 30.4 | 39 | P6, P8 |

Bài T1.4 thật của phiếu ("Anh, Quản lý chưa bật hai lớp: không vào được") trái câu 272; bài mang T1.4 theo câu 272 là `test_ai_bat_thi_dang_nhap_hoi_ma_...` (ai bật thì bị hỏi mã, ai chưa bật thì vào thẳng, kể cả Chủ). Bài `test_ai_bat_hai_lop_thi_bi_hoi_ma_...` của 1.11a vẫn xanh, không sửa.

## 4. Bài cũ đổi, từng chỗ và lý do

1. `test_dang_nhap.py`, bài `test_cap_lai_mat_khau_...`: sau `doi_mat_khau` bài nay đòi phiên đang dùng CÒN và một phiên mở ở "máy khác" CHẾT (trước: phiên đang dùng chết). Lý do: điều phối quyết giữ phiên đang dùng như Javis.
2. `test_loi_dang_nhap.py`: `_tham_so` thêm bốn hàm mới; dòng "bảng người chỉ đổi ô `hai_lop`, và chỉ ở hàm đặt bí mật" nay nhận thêm `tat_hai_lop` (nó hạ đúng ô đó).
3. `test_cong_mot_ngan.py`: `XEP_LOAI_NGOAI_DUONG` thêm bốn dòng (`so_ma_du_phong` loại `doc`, ba hàm kia loại `dang_nhap`); tập hàm chỉ đọc của lối đăng nhập thêm `so_ma_du_phong`; `_ung_vien` thêm hai tên tham số `buoc`, `giu`, và tên thử nay là "Tên thử của bài quét N" với N tăng mỗi lượt (`_SO_TEN_THU`). Lý do của chỗ cuối: phần 3 của bài quét đem `moi` xếp nhầm vào loại nhẹ rồi đòi bài bắt được; với một tên cố định thì lượt thứ hai trở đi bị luật tên trùng chặn hết, bài không còn bắt được `moi` xếp nhầm là `cua_minh`.
4. `kiem_thu\p01\khung\`: bốn bài thêm `@pytest.mark.cham`; `test_quet_cua_vao.py` thêm dòng `import pytest`.

## 5. Bài đã gắn `cham` và giờ tầng ghi

| Bài | Tệp | Giờ đo |
|---|---|---|
| `test_10e_cac_bai_quet_tu_thay_thu_muc_moi_...` | `khung\test_quet_cua_vao.py` | 1,35 giây |
| `test_10f_may_chu_khong_nhap_cay_ban_gia_...` | `khung\test_quet_cua_vao.py` | 1,10 giây |
| `test_may_chu_that_o_cong_trong_ngau_nhien_nhan_websocket_that_...` | `khung\test_cua_vao.py` | 0,59 giây |
| `test_lenh_chay_dung_cho_that_o_hai_cong_...` | `khung\test_hai_cong.py` | 0,41 giây |

Hai bài đầu là hai ứng viên bàn giao 1.10c đã nêu. Bốn bài vẫn chạy ở tầng `lat`. Không bài nào của `dang_nhap` đáng gắn: bài chậm nhất ở đó 0,25 giây. Tầng ghi: 337 bài chạy, 4 bài bị bỏ; "Tầng ghi: xanh trong 43.3 giây (trần 60)" lúc chạy tay, "Tầng ghi: xanh trong 40.9 giây (trần 60)" qua móc lúc ghi `01accd6`. Năm bài chậm nhất của tầng ghi nay: ba bài ở `kho\test_kiem.py` (2,5; 1,7; 1,5 giây), hai bài ở `gac\test_tang_ghi.py` (1,7; 1,1 giây).

## 6. Dòng hoãn đề nghị (em KHÔNG sửa `dung\hoan.tsv`)

Sáu cột cách nhau bằng tab: `loai`, `ma`, `lat`, `ly_do`, `cau_cho_phep`, `nang_cap`. Hai mã dưới đều cỡ NHỎ; bộ gác báo "hoãn thừa" thì bỏ.

```
ma	30.3	1.11	tắt hai lớp bằng biến môi trường là cho VPS, Docker; Zero có hàm cứu hai lớp ở cổng tại máy, chưa có lệnh	262	khi Zero chạy trên máy chủ thuê, và khi có lệnh cứu ở dung\chay.py
ma	30.11	1.11	khoá mã hoá đổi làm bí mật hai lớp không giải được: chưa có đường chỉ cho vào bằng mã dự phòng và chưa có trạng thái khoá hỏng để trang báo; hàm cứu hai lớp tại máy vẫn tắt được	262	lát nâng cấp an toàn của đăng nhập
```

Thứ thuần siết an toàn em không làm (chỗ hở, không thành dòng):
- Khi bí mật hai lớp không giải được (khoá mã hoá đổi), `dang_nhap` ném `TuChoi` ra ngoài thay vì trả kết quả hỏng. Đóng, không ai vào được bằng đường đó, nhưng đường web phải bắt lỗi này.
- Dùng mã dự phòng không có dòng vết riêng (Javis ghi vào nhật ký an ninh): dòng `dang_nhap` đạt không nói là vào bằng mã dự phòng. Danh sách lý do của vết là danh sách đóng ở `so.py`.
- Gõ sai mã ở bước xác nhận bật không bị đếm (người đó đã đăng nhập, bí mật là của chính họ).
- Bật hai lớp không đòi gõ lại mật khẩu (Javis cũng không). Bật hay tắt hai lớp không đăng xuất các nơi khác.
- Tắt hai lớp chỉ đòi mật khẩu; Javis đòi thêm một mã đúng và có hỏi lại.
- Lần bật dở nằm trong bộ nhớ: máy chủ khởi động lại thì mất, người đó bấm bật lại.
- Người có quyền mời biết được một tên đã có ở bộ não khác (qua câu báo trùng tên).

## 7. Chỗ tự chọn, chờ điều phối nhận hoặc đổi

Người dùng thấy:
- 10 mã dự phòng dạng `ABCD-EFGH`. Một ô mã lúc đăng nhập nhận cả mã 6 số lẫn mã dự phòng.
- Đang bật thì không bấm bật lại được: phải tắt (cần mật khẩu) rồi bật. Câu `CAU_DA_BAT_HAI_LOP`: "Xác thực hai lớp đang bật. Muốn đổi sang máy khác thì tắt đi (cần mật khẩu) rồi bật lại."
- Một mã theo giờ đã dùng thì mã đó và mọi mã cũ hơn đều bị từ chối (như Javis). Hệ quả: đăng nhập liền hai thiết bị thì thiết bị thứ hai phải đợi mã kế, tối đa 30 giây. Người để đồng hồ điện thoại nhanh một bước thì mỗi lần vào phải đợi mã mới.
- Sai mật khẩu khi tắt hai lớp hay sinh lại mã dự phòng dùng chung bộ đếm với đổi mật khẩu: 5 lần thì 15 phút cả ba việc đều không làm được.
- Tên hiện trong app Authenticator: "Zero" và tên do đường web đưa; không đưa thì là "Zero:tài khoản".
- Tên trùng với một người ĐÃ BỊ KHOÁ cũng bị chặn. Câu `CAU_TRUNG_TEN` ở mục 1.
- Cấp lại mật khẩu, lệnh cứu mật khẩu không đụng hai lớp: đặt mật khẩu mới xong vẫn bị hỏi mã.
- Cứu hai lớp tại máy làm được cho BẤT KỲ ai theo tên, không riêng Chủ (như `cuu_mat_khau`). Chủ chưa có nút tắt hai lớp giúp người khác từ web.

Kỹ thuật:
- Tắt hai lớp không xoá dòng nào (bài quét của lát 1.7 cấm xoá ngoài `loi\kho\`, và em không được sửa `so_hai_lop`): bí mật bị thay bằng gói mã hoá của chuỗi `da_tat`. Vì thế "đang bật không" hỏi bằng `so_hai_lop(nguoi, la_bi_mat) is True`, không còn bằng "khác `None`". Bài 1.11a vẫn xanh với phép hỏi mới.
- Bước đã dùng cất ở bảng `khoa_tam`, một dòng một người: khoá là bản băm nhãn `hai_lop:buoc`, `so_lan_sai` để 0, `luc_dau` là số bước, `luc_cuoi` là giờ. `lan_sai`, `bo_lan_sai` không thấy dòng này. Sạch hơn là một cột riêng ở bước đổi khuôn sau.
- Hàm của tầng tên `tat_hai_lop_bang_mat_khau` chứ không phải `tat_hai_lop`: bài quét của 1.9i cấm tệp ngoài `so.py` khai một hàm trùng tên hàm hẹp.
- `hai_lop.py` không có tên nào chứa `_KHUON` (bài của lát 1.9 cấm chữ đó trong `loi\nguoi\`).

## 8. Điều 1.11c phải biết

- KHÔNG cần gọi `dat_kiem_hai_lop`: hàm kiểm đã cắm sẵn lúc dựng `TangDangNhap`.
- Năm đường cần dựng cho hai lớp, đều đòi đã đăng nhập: xem tình trạng; bắt đầu bật (trả `bi_mat`, `duong_otpauth`, `het_luc`); xác nhận (trả 10 mã, một lần); tắt (thân có mật khẩu); sinh lại mã dự phòng (thân có mật khẩu). Thân trả lời có bí mật hay mã dự phòng phải cấm lưu đệm và không vào nhật ký truy cập. Vẽ mã QR là việc của trang (lát 1.13); Zero không có gói vẽ QR, trang có thể cho nhập tay `bi_mat`.
- Tên cho `bat_dau_hai_lop`: ngữ cảnh người không mang tên, tầng không có hàm đọc tên theo mã người. Đường web có tên thì đưa, không thì để trống.
- Lần bật dở nằm trong chính đối tượng `TangDangNhap`: cả máy chủ phải dùng MỘT đối tượng.
- `dang_nhap` có thể ném `TuChoi` (chưa có lối, tham số sai kiểu, bí mật hai lớp không giải được): đường web bắt và trả cùng câu `CAU_HONG`.
- `doi_mat_khau` nay giữ phiên của lượt: không phải mở lại phiên, không phải đặt lại bánh.
- `so.moi` ném `TuChoi` với đúng chuỗi `CAU_TRUNG_TEN` (`from loi.nguoi.so import CAU_TRUNG_TEN`) khi tên trùng: đường mời người hiện nguyên câu đó.
- Thêm hàm công khai vào `LoiDangNhap` thì vẫn bốn chỗ như bàn giao 1.11a mục 6, và hàm của tầng không được trùng tên hàm hẹp.
- Nền kỹ thuật chưa có: bốn hàm hẹp mới, hai hằng, cách dùng bảng `khoa_tam` cho bước hai lớp, gói `da_tat`.
- Chưa làm trong mã tính năng: phần màn hình của 30.8, 30.9, 30.10 (mã QR, "Chép tất cả", "Tôi đã lưu xong", dòng bốn trạng thái, nhắc sắp hết mã: lát 1.13; số mã còn lại đã có ở `tinh_trang_hai_lop`); 30.3 và 30.11 (mục 6).

## 9. Kết quả chạy thật

- Cả bộ bài chạy tay trước khi ghi git (để chắc luật tên trùng không làm đỏ bài ngoài mục 7): "1800 passed, 2 skipped, 2 warnings in 63.28s (0:01:03)".
- Tầng ghi chạy tay: "337 passed, 4 deselected, 2 warnings in 42.47s", "Tầng ghi: xanh trong 43.3 giây (trần 60)."
- Tầng ghi qua móc lúc ghi `01accd6`: "Tầng ghi: xanh trong 40.9 giây (trần 60).", "Tầng ghi: bài của bộ gác và của lát 1.11: 337 bài (kiem_thu/p01/gac, kiem_thu/p01/kho, kiem_thu/p01/dang_nhap, kiem_thu/p01/nguoi, kiem_thu/p01/khung)."
- Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`; không mở cổng 7777; không để lại tiến trình; bài dùng giờ giả, không ngủ chờ. Mật khẩu, bí mật, mã trong bài đều bịa (bí mật mẫu trong bài phép tính là bí mật công khai của RFC 6238).
- Tầng `lat 1.10` và băng phát lại: mục 10, điền sau khi tệp này vào git.

## 10. Kết quả tầng `lat` và băng phát lại (chạy trên `4c16f15`, sau khi tệp này vào git)

- `uv run dung/kiem.py lat 1.10`: "1800 passed, 2 skipped, 2 warnings in 64.99s (0:01:04)", "Tầng lat: xanh trong 65.9 giây (trần 600).", "Bảng phủ tới lát 1.10: 99 mục đã tới, 1128 mục chưa tới, 4 mục hoãn, 0 chỗ đỏ.", "Lát 1.10: xanh (66.2 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tầng ghi qua móc lúc ghi `4c16f15`: "Tầng ghi: xanh trong 44.0 giây (trần 60)." Ba lần đo của phiên: 43,3, 40,9 và 44,0 giây.
- Hai bài bị bỏ qua là hai bài `ngan_8_3` tự bỏ qua trên ổ D. Bốn bài `cham` có chạy ở tầng `lat` (1800 bài, bằng lần chạy cả bộ bằng tay).
- Em KHÔNG chạy `lat 1.11`: bài của phiên này mang nhãn tạm, lát 1.11 chưa có nhãn thật nào (việc của 1.11c).

## 11. Số lần gọi công cụ

Khoảng 27.
