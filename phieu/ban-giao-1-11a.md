# Bàn giao phiên 1.11a (lát 1.11): lõi đăng nhập

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 285). Lần ghi git của code và bài: `0eaed35`. Phiên này chỉ làm lõi đăng nhập ở `loi\nguoi\dang_nhap\` và các chỗ sửa vừa đủ mà điều phối mở ở mục 7. Không làm hai lớp (1.11b), không làm đường web (1.11c).

**Trạng thái: xong phần của phiên.** Bốn điều phải nói thẳng ngay đầu:

1. **Hạn phiên theo câu 259 CHƯA có hiệu lực ở cửa vào.** Hàm xét (`TangDangNhap.xet_phien`) đã có và có bài, nhưng chưa ai gọi nó mỗi lượt: nối vào cửa vào là việc của 1.11c. Cho tới lúc đó `nhan_dien` chỉ biết hạn cũ (nghỉ 30 ngày).
2. **Một bài cũ phải đổi một dòng** (trong mục 7, thư mục `kiem_thu\p01\nguoi\`): `test_cong_mot_ngan.py`, bài `test_code_cua_so_nguoi_khong_co_cho_nao_doc_bien_moi_truong_hay_cai_dat`, dòng cuối `assert not (thu_muc / "dang_nhap").exists()  # thư mục của lát 1.11, lát này không đụng`. Lát 1.11 tạo đúng thư mục đó nên dòng này đỏ. Em đổi thành: thư mục `dang_nhap` có hai tệp `tang.py`, `mat_khau.py` nằm trong danh sách bị chính vòng quét của bài đó soi (vòng quét dùng `rglob`, nên code mới chịu đủ mọi luật của bài: không đọc biến môi trường, không nhập `os`, `sys`, cấu hình). Không làm yếu luật nào. Hai chỗ khác trong bài cũ chỉ là thêm tên hàm mới vào bảng: `_tham_so` của `test_loi_dang_nhap.py` (ba hàm mới của lối đăng nhập), `XEP_LOAI_NGOAI_DUONG` và tập bốn hàm loại "doc" của lối đăng nhập trong `test_cong_mot_ngan.py` (thêm `tim_theo_ten`, `doc_phien`).
3. **Em KHÔNG viết bài trước rồi thấy đỏ** cho phần `loi\nguoi\dang_nhap\`: code và bài được viết liền nhau, bài chạy lần đầu đã xanh 16 trên 17 (bài đỏ là lỗi của chính bài). Luật "viết bài trước" không được giữ ở phiên này.
4. **Tầng ghi còn ít chỗ**: 334 bài, ba lần đo thật 45,4, 48,2 và 54,2 giây trên trần 60 (vì mục 7 của phiếu 1.11 kê cả `nguoi` lẫn `khung`). Phiên 1.11b thêm bài thì dễ chạm ngưỡng 55: nên dùng tham số băm nhẹ `NHE` và đồ dùng dựng một lần cho cả tệp.

## 1. Đã làm

Tệp mới: `loi\nguoi\dang_nhap\__init__.py`, `mat_khau.py`, `tang.py`; `kiem_thu\p01\dang_nhap\conftest.py`, `test_dang_nhap.py` (12 bài); `kiem_thu\p01\nguoi\test_ham_them_1_11.py` (3 bài); `kiem_thu\p01\khung\test_them_1_11.py` (2 bài).
Tệp sửa: `loi\nguoi\so.py` (chỉ thêm), `loi\may_chu\khoi_dong.py` (một dòng), `may_chu\khung\duong.py` (hàm `thu_hoi_khoa_ai`), hai tệp bài cũ nêu ở trên.

- **Tạo tài khoản Chủ lần đầu**: `tao_chu` gọi `loi.dung_chu` của lối khởi động (chỉ chạy khi chưa có Chủ, chỉ nhận dấu hiệu cổng tại máy có chìa), rồi đặt mật khẩu qua lối đăng nhập vừa được trao. Mật khẩu yếu, tên trống bị từ chối TRƯỚC khi dựng gì.
- **Mật khẩu**: `hashlib.scrypt`, muối 16 byte riêng cho từng lần băm, chuỗi băm tự mang tham số (`scrypt$n$r$p$muối$khoá`). Bản thật n = 2^15, r = 8, p = 1. Tối thiểu 8 ký tự, tối đa 256, cắt khoảng trắng hai đầu. Sổ người mã hoá chuỗi băm rồi mới cất (có sẵn từ 1.9i).
- **Tìm người theo tên đăng nhập**: tên đăng nhập là ô `ten` của người; so sau khi chuẩn hoá (một dạng Unicode, bỏ khoảng trắng đầu cuối, gộp khoảng trắng giữa, không phân hoa thường).
- **Đăng nhập mở phiên**: thứ tự khoá tạm, tìm người, so mật khẩu, hai lớp nếu người đó đã bật, rồi mới `mo_phien`. Mã phiên là `secrets.token_urlsafe(32)` (43 chữ); sổ chỉ có vân tay. Người bị khoá, người chưa được mở (kho thật khi ngăn chưa xong; người thử ở kho thử mà không ở cổng tại máy) không có phiên và nhận cùng một câu.
- **Phiên theo câu 259**: không tick thì nghỉ quá 4 giờ hay quá 24 giờ từ lúc mở là hết; tick thì nghỉ quá 30 ngày hay quá 90 ngày là hết. Hết thì phiên bị thu hồi thật. Đăng xuất một phiên, đăng xuất mọi nơi.
- **Khoá tạm**: 5 lần sai thì khoá 15 phút, theo tên đăng nhập đã chuẩn hoá và theo địa chỉ; kết quả trả ra giống nhau từng ô dù người có tồn tại hay không; viết hoa, viết thường, khoảng trắng, dạng Unicode khác không lách được bộ đếm.
- **Cấp lại mật khẩu**: Chủ bấm cho người khác, mã 43 chữ dùng một lần, sống 24 giờ, mã mới giết mã cũ; mã chỉ đặt mật khẩu, không mở phiên. Mật khẩu đổi bằng bất kỳ đường nào thì mã cấp lại đang chờ và mọi phiên của người đó chết. Chủ quên mật khẩu: `cuu_mat_khau`, chỉ ở cổng tại máy có chìa.
- **Chỗ nối cho hai lớp**: `dat_kiem_hai_lop(ham)` và trạng thái `can_hai_lop` (mục 2).
- **Sổ người**: thêm `kiem_so_vet()`, `loai_cua_vao(cua_vao)`; lối đăng nhập thêm `tim_theo_ten`, `doc_phien`, `huy_cap_lai`. `khoi_dong.py` dùng `so.kiem_so_vet()`. `DELETE /khoa-ai/{ma}` chỉ thu hồi cửa loại `khoa_ai`, cửa loại khác trả 403 như không có.

## 2. Hàm công khai của lõi đăng nhập (cho 1.11b, 1.11c)

Nhập từ `loi.nguoi.dang_nhap`: `TangDangNhap`, `KetQuaDangNhap`, `MatKhauYeu`, `ThamSoBam`, `THAM_SO_THAT`, `CAU_HONG`, `CAU_CAN_HAI_LOP`, `CAU_MAT_KHAU_NGAN`, `KHUON_MA_PHIEN`, `chuan_ten`.

`TangDangNhap(goc, *, tham_so_bam=THAM_SO_THAT)`: `goc` là chuỗi `loi.noi.goc_that()`.

| Hàm | Tham số | Trả gì |
|---|---|---|
| `nhan_loi(loi_dang_nhap)` | đúng đối tượng lối khởi động trao | `None`. Lần hai, hay vật khác `LoiDangNhap`: `TuChoi`. Đây là hàm đưa cho `trao_dang_nhap` |
| `da_co_loi()` | | `bool`: đã được trao lối chưa (chưa có Chủ thì chưa) |
| `dat_kiem_hai_lop(ham)` | `ham(loi_dang_nhap, ma_nguoi, ma, luc)` trả đúng `True` khi mã đúng | `None` |
| `tao_chu(loi_khoi_dong, ten, mat_khau, ten_bo_nao, dau_hieu, luc)` | `loi_khoi_dong` là `LoiDaKhoiDong`; `dau_hieu` từ `dau_hieu(request, ...)` của khung | `(mã Chủ, mã bộ não)`. `MatKhauYeu` khi mật khẩu yếu; `TuChoi` khi đã có Chủ, không ở cổng tại máy có chìa, tên trống |
| `dang_nhap(ten, mat_khau, *, dia_chi, cong, co_chia_tai_may, luc, thiet_bi="trình duyệt", giu=False, ma_hai_lop=None)` | `cong` là `cong_cua(request)`, `co_chia_tai_may` là `la_tai_may(request)` | `KetQuaDangNhap` |
| `xet_phien(phien, luc)` | `phien` là ô `phien` của ngữ cảnh `nhan_dien` vừa trả | `bool`. Còn hạn thì chạm và trả đúng; hết hạn thì thu hồi và trả sai |
| `dang_xuat(nguoi: NguCanhNguoi, luc)` | ngữ cảnh của lượt | `int`, số phiên vừa thu hồi (0 hoặc 1) |
| `dang_xuat_moi_noi(nguoi: NguCanhNguoi, luc)` | | `int` |
| `doi_mat_khau(nguoi: NguCanhNguoi, mat_khau_cu, mat_khau_moi, luc)` | | `bool`. Đúng thì MỌI phiên của người đó chết, kể cả phiên đang dùng. `MatKhauYeu` |
| `tao_cap_lai(nguoi_bam: NguCanhNguoi, nguoi, luc)` | `nguoi_bam` phải là Chủ, `nguoi` là mã một người khác | `str`, mã cấp lại thô 43 chữ, chỉ trả đúng lần này |
| `dat_bang_cap_lai(ma, mat_khau_moi, luc)` | | `bool`. `MatKhauYeu` thì mã chưa bị dùng |
| `cuu_mat_khau(ten, mat_khau_moi, dau_hieu, luc)` | `dau_hieu` phải là cổng tại máy có chìa | `bool`; `TuChoi` khi không ở tại máy |

`KetQuaDangNhap`: `trang_thai` (`duoc`, `hong`, `can_hai_lop`), `cau` (câu hiện cho người dùng; trống khi `duoc`), `ma_phien` (mã thô để đặt bánh `zero_phien`, không hiện khi in), `nguoi`, `giu`, `song_giay` (tuổi bánh: 30 ngày tính bằng giây khi tick, trống khi không tick tức bánh chỉ sống tới khi đóng trình duyệt).

Hàm mới ở `loi\nguoi\so.py`:
- `SoNguoiThat.kiem_so_vet()`: trả đúng thứ `kiem_so()` của Sổ vết trả (`.lanh`, `.ly_do`).
- `SoNguoiThat.loai_cua_vao(cua_vao) -> str | None`: loại của một cửa vào còn hiệu lực; không nói cửa của ai.
- `LoiDangNhap.tim_theo_ten(ten) -> str | None`; `LoiDangNhap.doc_phien(phien) -> (mã người, giờ mở, giờ chạm cuối, thiết bị) | None`; `LoiDangNhap.huy_cap_lai(nguoi, luc) -> None`.

## 3. Bảng nhãn tạm và nhãn thật

Mọi bài mới mang nhãn tạm `@bai("T1.25", **NHAN)` với `NHAN = dict(lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])`, một dòng `NHAN` ở đầu mỗi tệp. Viết `@bai(NHAN[0], **NHAN[1])` thì bộ gác báo "nhãn không đọc được": mã bài phải là chữ viết thẳng.

Nhãn thật đề nghị (`lat="1.11"`). Câu 259 và 272 không nằm ở mục 4 của phiếu; nếu bộ gác không nhận thì bỏ hai số đó.

`kiem_thu\p01\dang_nhap\test_dang_nhap.py`:

| Bài | Mã bài | Mã tính năng | Câu | Nguyên lý |
|---|---|---|---|---|
| `test_mat_khau_bam_scrypt_...` | T1.5 | 30.4 | 39 | P6 |
| `test_tao_chu_lan_dau_...` | T1.5 | 30.1, 30.4 | 39, 61 | P6 |
| `test_sai_5_lan_thi_khoa_15_phut_...` | T1.5 | 30.4 | 39 | P6, P8 |
| `test_nguoi_bi_khoa_va_nguoi_chua_duoc_mo_...` | T1.5 | 30.4 | 220 | P6, C8.2 |
| `test_nguoi_thu_tren_kho_thu_...` | T1.5 | 30.4 | 246, 249 | P6, C8.2 |
| `test_phien_khong_tick_...` | T1.5 | 30.5 | 259 | P8 |
| `test_dang_xuat_mot_phien_...` | T1.5 | 30.4 | 39 | P6 |
| `test_cap_lai_mat_khau_...` | T1.5 | 30.7 | 39 | P6 |
| `test_lenh_cuu_mat_khau_...` | T1.5 | 30.7 | 61, 83 | P6 |
| `test_ai_bat_hai_lop_thi_bi_hoi_ma_...` | T1.4 | 30.8 | 61, 272 | P6 |
| `test_mat_khau_ma_hai_lop_ma_phien_khong_vao_nhat_ky_...` | T1.5 | 30.4 | (không) | P6 |
| `test_quet_tang_dang_nhap_...` | T1.5 | (không) | (không) | P6 |

`kiem_thu\p01\nguoi\test_ham_them_1_11.py`: `test_kiem_so_vet_va_loai_cua_vao_chi_doc` (T1.5, không mã, không câu, P6); `test_tim_theo_ten_...` (T1.5, 30.4, câu 39, 220, P6); `test_doc_phien_va_huy_cap_lai` (T1.5, 30.5, 30.7, không câu, P8).

`kiem_thu\p01\khung\test_them_1_11.py`: hai bài này kiểm tính năng của lát 1.10, em đề nghị nhãn thật vẫn là lát 1.10: `test_loi_khoi_dong_kiem_so_vet_...` giữ nguyên nhãn đang mang (T1.25, 35.73, P6); `test_duong_thu_hoi_khoa_ai_...` đổi sang (T1.2, 30.14, câu 4, 11, P6, C8.4) như bài khoá AI của 1.10d. Điều phối muốn chúng về lát 1.11 thì dùng T1.5, không mã.

Bài T1.4 thật ("Anh, Quản lý chưa bật hai lớp: không vào được") trái câu 272: phiên 1.11b viết bài T1.4 theo câu 272 (ai bật thì bị hỏi mã).

## 4. Dòng hoãn đề nghị (em KHÔNG sửa `dung\hoan.tsv`)

Sáu cột, cách nhau bằng tab: `loai`, `ma`, `lat`, `ly_do`, `cau_cho_phep`, `nang_cap`. Điều phối soát; dòng nào bộ gác báo "hoãn thừa" thì bỏ.

```
ma	30.2	1.11	đặt sẵn hay đặt lại tài khoản Chủ bằng biến môi trường là cho VPS, Docker; bản đầu của Zero chạy trên máy anh, Chủ quên mật khẩu thì có lệnh cứu tại máy	262	khi Zero chạy trên máy chủ thuê
cau	83	1.11	lát 1.11 chưa có việc trên máy và cửa sổ gõ lệnh; chỉ có tạo Chủ và lệnh cứu ở cổng tại máy	262	phần lệnh máy
cau	93	1.11	lát 1.11 chỉ làm đăng nhập web; Zalo Bot chưa có code	262	phần Zalo Bot
cau	120	1.11	link tạm Cloudflare và gõ mã xác nhận chưa có ở lát đăng nhập	262	Phần 13 và lát thẻ xác nhận gõ mã
cau	159	1.11	như câu 93	262	phần Zalo Bot
cau	193	1.11	lát 1.11 chưa có lệnh máy nào	262	phần lệnh máy, Phần 14
cau	198	1.11	lát 1.11 chưa có trình duyệt riêng của Zero	262	phần trình duyệt theo lịch
cau	202	1.11	như câu 93	262	phần Zalo Bot
cau	221	1.11	như câu 198	262	phần trình duyệt theo lịch
```

Thứ thuần siết an toàn em không làm, không thuộc mã LỚN nên chỉ kê ở đây (chỗ hở):
- Mỗi lần sai chậm nửa giây (30.4). Đã có khoá tạm; chưa có độ trễ.
- Thời gian trả lời chưa bằng nhau tuyệt đối giữa "không có người" và "có người": nhánh không có người vẫn băm một lần bằng cùng tham số, nhưng không giải mã dòng đã cất.
- Mã cấp lại sai không bị đếm (mã 256 bit ngẫu nhiên). Đổi mật khẩu sai mật khẩu cũ thì có đếm.
- Kẻ biết tên đăng nhập của một người khoá được người đó 15 phút mỗi lần bằng 5 lần gõ sai (đúng chữ phiếu "khoá theo người"). Chủ ngồi máy thì `cuu_mat_khau` bỏ khoá của tên đó.
- Lần đăng nhập đạt chỉ đưa bộ đếm của NGƯỜI về 0, không đưa bộ đếm của địa chỉ về 0 (để một tài khoản thật không xoá được bộ đếm cho kẻ dò từ cùng địa chỉ). Hệ quả: một nhà gõ sai 4 lần rồi vào được, 15 phút sau đó sai thêm 1 lần là địa chỉ bị khoá 15 phút.
- `cham_phien` ghi kho ở MỌI lượt; chưa gộp.

## 5. Chỗ tự chọn, chờ điều phối nhận hoặc đổi

Người dùng thấy:
- **Tên đăng nhập là tên của người** (ô `ten`), không có ô tên đăng nhập riêng: bảng người chưa có cột đó và `loi\kho\` ngoài mục 7. Chủ gõ tên lúc tạo tài khoản; người được mời đăng nhập bằng tên anh đặt lúc mời. Hai người trùng tên sau khi chuẩn hoá thì CẢ HAI không đăng nhập được (không đoán), và hàm `moi` hôm nay không chặn trùng tên. Cần điều phối quyết: thêm cột tên đăng nhập, hay chặn trùng tên lúc mời.
- **Một câu cho mọi lần hỏng** (`CAU_HONG`): "Tên đăng nhập hoặc mật khẩu không đúng. Sai 5 lần trong 15 phút thì bị khoá 15 phút, kể cả khi sau đó gõ đúng." Sai mật khẩu, người không có, đang bị khoá tạm, sai mã hai lớp, Zero chưa mở cho người này: đều câu này. Đang bị khoá mà gõ đúng cũng nhận câu này.
- `CAU_CAN_HAI_LOP`: "Nhập mã xác thực hai lớp để vào." `CAU_MAT_KHAU_NGAN`: "Mật khẩu phải có ít nhất 8 ký tự và không quá 256 ký tự."
- **Cấp lại mật khẩu khi chưa có email**: Chủ bấm, nhận một mã 43 chữ (1.11c ghép thành đường dẫn), tự đưa cho người đó qua Zalo hay nói miệng. Zero không gửi gì. Chủ không cấp lại cho chính mình bằng đường này: Chủ dùng lệnh cứu tại máy.
- **Lệnh cứu**: hàm `cuu_mat_khau` có, LỆNH thì chưa (`dung\chay.py` ngoài mục 7). Ngồi ở cổng tại máy thì đặt lại được mật khẩu của BẤT KỲ ai theo tên, không riêng Chủ.
- **Đổi mật khẩu thì bị đăng xuất mọi nơi, kể cả thiết bị đang dùng** (Javis giữ phiên đang dùng). Lối đăng nhập chỉ có "thu hồi một phiên" và "thu hồi mọi phiên". 1.11c có thể mở lại một phiên ngay sau khi đổi.
- **Khoá tạm đếm theo khoảng cách**: lần sai sau cách lần sai trước dưới 15 phút thì cộng dồn, đủ 5 thì khoá 15 phút kể từ lần sai cuối. Chặt hơn chữ "5 lần trong 15 phút" một chút (5 lần cách nhau 14 phút cũng khoá): lối đăng nhập chỉ cho đọc giờ của lần sai cuối. Thử trong lúc khoá không đếm thêm, không kéo dài khoá.
- Mật khẩu: tối thiểu 8, tối đa 256 ký tự, không đòi chữ hoa hay số; luôn cắt khoảng trắng hai đầu (Javis còn thử cả dạng chưa cắt, em không).
- Không tick: `song_giay` trống, tức bánh phiên mất khi đóng trình duyệt (như Javis). Tick: bánh 30 ngày.
- Bước dừng ở `can_hai_lop` không để lại dòng vết loại dang_nhap và không đếm là lần sai; lần gửi lại kèm mã mới là một lần đăng nhập.

Kỹ thuật:
- Ô "giữ tôi đăng nhập" nằm ở đầu ô `thiet_bi` của phiên (`giu|...` hoặc `ngan|...`), vì bảng phiên chưa có cột riêng. Tên thiết bị trình duyệt đưa luôn đứng SAU tiền tố nên không tự biến phiên ngắn thành phiên dài (có bài). Trang liệt kê thiết bị sau này phải cắt tiền tố. Sạch hơn là thêm một cột ở bước đổi khuôn.
- Lối đăng nhập nằm trong sổ kín theo danh tính của tầng, không ở ô nào, không hàm nào trả ra.
- Hai lớp không giữ trạng thái giữa hai yêu cầu: trình duyệt gửi lại tên, mật khẩu kèm mã. Người đã bật hai lớp mà chưa cắm hàm kiểm thì không vào được (đóng).
- Hàm chuẩn hoá tên có ở hai chỗ, cùng một phép (`so._chuan_ten` và `dang_nhap.chuan_ten`): Sổ người không được nhập tầng đăng nhập. Bài giữ hai chỗ khớp nhau qua hành vi.
- `loai_cua_vao` không nhận ngữ cảnh: ai cầm Sổ người cũng hỏi được loại của một mã cửa vào (không lộ cửa của ai).
- `huy_cap_lai` không ghi vết riêng (lần đặt mật khẩu ngay sau đó có vết).

## 6. Điều 1.11b, 1.11c phải biết

- **Thứ tự dựng**: `TangDangNhap` cần `goc` là `loi.noi.goc_that()`, tức có sau `khoi_dong`, mà `trao_dang_nhap` phải đưa vào `khoi_dong`. Trong bài em dùng một hộp: `hop = []`, `trao_dang_nhap=lambda l: hop[0].nhan_loi(l)`, dựng tầng xong thì `hop.append(tang)`. Chỉ đúng khi chưa có Chủ (lối được trao lúc `dung_chu`). Máy ĐÃ có Chủ thì lối được trao ngay trong `khoi_dong`: 1.11c phải cho hàm nhận giữ tạm rồi đưa cho tầng (như `giu.append` đang có ở `khoi_dong.chay`), hoặc dựng tầng trước bằng `dung_noi(goc, thu_muc_chia).goc_that()`.
- **1.11c nối `xet_phien`** vào mỗi lượt của cửa web, sau `nhan_dien`, trước khi đường chạy; phiên hết thì xử như chưa đăng nhập. `cham_phien` chưa ai khác gọi.
- **Địa chỉ để đếm lần sai** do đường web đưa. Sau đường hầm Cloudflare mọi yêu cầu có thể cùng một địa chỉ: 5 lần sai của bất kỳ ai sẽ khoá tất cả. 1.11c phải quyết đọc địa chỉ thật từ đâu.
- **Bánh phiên**: `zero_phien` = `kq.ma_phien`, HttpOnly, SameSite=Strict, `max_age=kq.song_giay` (trống thì không đặt tuổi).
- **1.11b**: cắm `tang.dat_kiem_hai_lop(ham)`; `ham` nhận chính lối đăng nhập làm tham số đầu, gọi `so_hai_lop`, `dung_ma_du_phong` trên đó. Mã đã dùng trong cùng bước phải bị từ chối ở trong `ham`. `ham` ném lỗi thì coi là sai mã. Tắt hai lớp: lối đăng nhập CHƯA có hàm xoá bí mật hai lớp hay tắt ô `hai_lop` (chỉ có `dat_bi_mat_hai_lop`); 1.11b phải thêm một hàm hẹp ở `so.py`, kèm ba chỗ bảng trong bài cũ (mục đầu, điều 2).
- Thêm hàm công khai vào `LoiDangNhap` hay `SoNguoiThat` thì phải thêm tên vào: `DUONG` (với `SoNguoiThat`), `_tham_so` ở `test_loi_dang_nhap.py`, `XEP_LOAI_NGOAI_DUONG` ở `test_cong_mot_ngan.py`, và nếu là hàm chỉ đọc của lối đăng nhập thì cả tập tên ở cuối bài `test_quet_moi_ham_cong_khai_cua_loi_nguoi_...`.
- Bài của 1.11a dùng `tang_cua(s)`, `vao(t, ...)`, `nguoi_cua(s, ma_phien, luc)` ở `kiem_thu\p01\dang_nhap\conftest.py`; scrypt nhẹ là `NHE`.
- Chưa làm trong mã tính năng: 30.2 (biến môi trường), 30.6 (Zero luôn bắt đăng nhập: việc của cửa vào, đã có từ 1.10), phần màn hình của 30.1, 30.4, 30.5, 30.7 (lát 1.13), "form tạo tài khoản mở lại 24 giờ sau khi đặt lại" của 30.1 và 30.7 (Zero không có: Chủ không bị xoá, chỉ đặt lại mật khẩu), 30.3, 30.8 tới 30.11 (1.11b).
- Hàm đóng Sổ người (bàn giao 1.10 mục 8 nêu, để `conftest.py` thôi đóng `so._kho`) em KHÔNG thêm: đăng nhập không cần.

## 7. Kết quả chạy thật

- Tầng ghi qua móc lúc ghi `0eaed35`: "334 passed, 2 warnings in 44.49s", "Tầng ghi: xanh trong 45.4 giây (trần 60).", "Tầng ghi: bài của bộ gác và của lát 1.11: 334 bài (kiem_thu/p01/gac, kiem_thu/p01/kho, kiem_thu/p01/dang_nhap, kiem_thu/p01/nguoi, kiem_thu/p01/khung)."
- Tầng `lat 1.10` và băng phát lại: mục 8, điền sau khi tệp này vào git.
- Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`; không mở cổng nào; không để lại tiến trình. Mật khẩu, mã trong bài đều bịa.

## 8. Kết quả tầng `lat` và băng phát lại (chạy trên `b0fe81b`, sau khi tệp này vào git)

- `uv run dung/kiem.py lat 1.10`: "1793 passed, 2 skipped, 2 warnings in 69.61s (0:01:09)", "Tầng lat: xanh trong 70.6 giây (trần 600).", "Bảng phủ tới lát 1.10: 99 mục đã tới, 1128 mục chưa tới, 4 mục hoãn, 0 chỗ đỏ.", "Lát 1.10: xanh (70.8 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tầng ghi qua móc lúc ghi `b0fe81b`: "334 passed, 2 warnings in 53.19s", "Tầng ghi: xanh trong 54.2 giây (trần 60)."
- Hai bài bị bỏ qua là hai bài `ngan_8_3` tự bỏ qua trên ổ D.
- Em KHÔNG chạy `lat 1.11`: bài của phiên này mang nhãn tạm, lát 1.11 chưa có nhãn thật nào (việc của 1.11c).

## 9. Số lần gọi công cụ

Khoảng 32.
