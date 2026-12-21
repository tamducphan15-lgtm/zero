# Bàn giao lát 1.11 (gộp ba phiên 1.11a, 1.11b, 1.11c): đăng nhập và hai lớp

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 285). Tệp này gộp cả lát và là bàn giao của phiên cuối 1.11c. Chi tiết của hai phiên trước ở `ban-giao-1-11a.md`, `ban-giao-1-11b.md`. Lần ghi git của phiên này: `8e19feb` (dòng hoãn, một mình), `6fcd83d` (code, bài, nhãn thật).

**Trạng thái: xong phần tính năng của lát. Kết quả tầng `lat` ở mục 10.** Sáu điều phải nói thẳng ngay đầu:

1. **Em gắn `cham` cho bảy bài CŨ của lát trước, ngoài hai bài của chính em** (mục 7). Lý do: lúc em làm, tầng ghi của CHÍNH CODE CŨ (đã cất code mới đi rồi đo) cũng vượt trần 60 giây; cùng những bài đó sáng nay chạy 1,0 giây thì chiều chạy 1,8 giây. Máy chậm đi, không phải code mới. Sau khi gắn, tầng ghi 48,6 giây. Bảy bài đó vẫn chạy ở tầng `lat`. Điều phối không muốn thì gỡ bảy dòng `@pytest.mark.cham` có lời chú "phiên 1.11c".
2. **Trang chủ chưa có lối sang trang đăng nhập.** Trang đăng nhập ở `/dang-nhap`; trang "Zero đang sống" ở `/` không có đường dẫn sang đó, vì `may_chu\khung\duong.py` và `web\manh\` nằm ngoài mục 7. Lệnh `mo` mở trình duyệt ở `/`, anh phải tự gõ thêm `/dang-nhap`. Cần mở một trong hai tệp đó cho lát sau.
3. **Trang không hiện tên thật của người đăng nhập.** Sổ người chưa có hàm đọc tên theo mã người. Dòng "Xin chào <tên>" lấy tên anh vừa gõ lúc đăng nhập, do trình duyệt nhớ; trình duyệt khác thì chỉ hiện "Xin chào" kèm cấp.
4. **Lệnh cứu mật khẩu chưa được gõ tay**: em chỉ chạy nó qua bài (bài thay chỗ hỏi mật khẩu), chưa gõ tay ở cửa sổ lệnh thật. Lệnh cứu hai lớp thì đã chạy thật, kể cả lúc máy chủ đang chạy.
5. **Cấp lại mật khẩu cho một mã người không có thật vẫn trả ra một mã** (mã đó không dùng được). Hàm hẹp của lối đăng nhập cố ý không nói người có tồn tại không; đường web không có cách nào khác để biết.
6. **Một câu báo lỗi làm lộ là tài khoản có thật**: khi dữ liệu đăng nhập không giải được (khoá mã hoá đổi), đăng nhập trả câu riêng kèm lệnh cứu thay cho câu chung. Lời giao đòi "câu rõ"; chỗ này chỉ xảy ra khi kho đã hỏng.

Bài viết trước, thấy đỏ rồi mới viết code: lần chạy đầu đỏ ngay ở đồ dùng (`khoi_dong` chưa có `khoi_dong_co_dang_nhap`). Bốn chỗ trong bài của chính em viết sai rồi phải sửa: đếm lần sai theo địa chỉ làm khoá sớm; tên cột `luc_thu_hoi`; soi nhật ký lẫn cả nhật ký của khách thử trong bài; phiên hết hạn theo luật 30 ngày có sẵn của Sổ người thì không được đánh dấu thu hồi (bài đổi sang hỏi lại bằng đường web).

## 1. Lát 1.11 cho gì

- **Tạo tài khoản Chủ lần đầu**: chỉ ở cổng tại máy 7801 và phải có dấu tại máy (lệnh `mo`). Tên đăng nhập, mật khẩu ít nhất 8 ký tự, tên bộ não đầu. Đã có Chủ thì đường này đóng.
- **Đăng nhập**: tên (không phân hoa thường, bỏ khoảng trắng thừa), mật khẩu, ô mã hai lớp hoặc mã dự phòng, ô "Giữ tôi đăng nhập". Mật khẩu băm scrypt, muối riêng. Sai 5 lần thì khoá 15 phút theo người và theo địa chỉ; mọi lần hỏng cùng một câu.
- **Phiên** (câu 259), nay CÓ HIỆU LỰC ở cửa vào: không tick thì tối đa 24 giờ, nghỉ quá 4 giờ là hết; có tick thì nghỉ 30 ngày là hết, tối đa 90 ngày. Bánh `zero_phien` HttpOnly, SameSite=Strict; có tick thì bánh sống 30 ngày, không tick thì mất khi đóng trình duyệt.
- **Đăng xuất, đăng xuất các nơi khác, tôi là ai, đổi mật khẩu** (đổi xong thiết bị đang dùng ở lại, nơi khác bị đăng xuất).
- **Hai lớp TUỲ CHỌN** (câu 272) với mọi người kể cả Chủ: bật bằng app Authenticator (nhập tay khoá), gõ một mã đúng mới bật, nhận 10 mã dự phòng một lần; ai bật thì đăng nhập hỏi mã, ai chưa bật thì vào thẳng. **Tắt đòi mật khẩu VÀ một mã hai lớp hoặc mã dự phòng** (điều phối quyết, như Javis). Sinh lại mã dự phòng cần mật khẩu.
- **Quên mật khẩu**: Chủ tạo mã cấp lại cho người khác (dùng một lần, 24 giờ); Chủ quên thì chạy lệnh cứu tại máy. Mất điện thoại và hết mã dự phòng: lệnh cứu hai lớp tại máy.
- **Trang đăng nhập tối thiểu** ở `/dang-nhap` (cả hai cổng): tạo Chủ lần đầu, đăng nhập, dòng báo quyền xem, "Xin chào", đăng xuất, bật và tắt hai lớp, đặt mật khẩu bằng mã cấp lại.

## 2. Từng lệnh để anh tự thử

Thư mục cha phải có sẵn, đường viết đúng hoa thường như trên đĩa. Mở ba cửa sổ lệnh ở `D:\Zero`.

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Cửa sổ này đứng chờ (dừng bằng Ctrl+C). Ở cửa sổ thứ hai:

```
uv run dung\chay.py mo --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Trình duyệt mở ra trang "Zero đang sống" có dòng "Anh đang ở tại máy." Rồi:

1. Trong CHÍNH cửa sổ trình duyệt đó, sửa địa chỉ thành `http://127.0.0.1:7801/dang-nhap`. Trang hiện "Lần đầu mở Zero." với ô tên đăng nhập, mật khẩu (hai lần), tên bộ não. Bấm "Tạo tài khoản Chủ".
2. Trang chuyển sang đăng nhập. Gõ mật khẩu, bấm "Đăng nhập". Lần đầu Zero hiện dòng báo quyền xem, bấm "Tôi đã đọc". Thấy "Xin chào <tên>. Anh chị đang vào với cấp Chủ, tại máy."
3. Mở `http://127.0.0.1:7802/dang-nhap` (cổng ngoài) ở một trình duyệt khác hoặc cửa sổ ẩn danh: đăng nhập bằng cùng tên, mật khẩu. Thử gõ sai mật khẩu: câu báo giống nhau dù tên có hay không.
4. Bật hai lớp: bấm "Bật xác thực hai lớp", mở app Authenticator trên điện thoại, chọn nhập tay khoá, gõ khoá trang hiện, rồi gõ mã 6 số. Trang hiện 10 mã dự phòng: chép lại. Đăng xuất rồi đăng nhập lại: trang hỏi thêm mã.
5. Tắt hai lớp: bấm "Tắt xác thực hai lớp", gõ mật khẩu và một mã 6 số (hoặc một mã dự phòng).
6. Bấm "Đăng xuất các nơi khác" ở một trình duyệt: trình duyệt kia bị đăng xuất.

Cứu mật khẩu, ở cửa sổ lệnh thứ ba (máy chủ đang chạy hay đã dừng đều được):

```
uv run dung\chay.py cuu-mat-khau "Tên đăng nhập" --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py cuu-hai-lop "Tên đăng nhập" --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Lệnh đầu hỏi mật khẩu mới hai lần, gõ không hiện chữ. Xong thì mọi thiết bị của người đó phải đăng nhập lại. Lệnh sau tắt hai lớp của người đó, mật khẩu giữ nguyên. Thử trên dữ liệu thật thì bỏ hai cờ `--goc`, `--chia`.

Em đã chạy thật trên một thư mục nháp ngoài kho, cổng 7801 và 7802: cài đặt, chạy, lấy dấu tại máy, tạo Chủ, đăng nhập sai (401), đăng nhập đúng có tick (bánh `HttpOnly`, `Max-Age=2592000`, `Path=/`, `SameSite=strict`), dòng báo quyền xem, tôi là ai (cổng ngoài `tai_may` sai, cổng 7801 có dấu thì đúng), đăng xuất các nơi khác, đăng xuất, lệnh `cuu-hai-lop` lúc máy chủ đang chạy (mã thoát 0); mở `/dang-nhap` bằng trình duyệt thật thấy đúng khung đăng nhập. Nhật ký của máy chủ chỉ có dòng yêu cầu, không có mật khẩu hay mã phiên. Rồi em dừng đúng tiến trình mình mở (mã tiến trình 7396), hai cổng không còn ai nghe. CHƯA thử tay: gõ vào trang bằng trình duyệt thật (tạo Chủ, đăng nhập, bật hai lớp bằng điện thoại), lệnh `cuu-mat-khau` ở cửa sổ lệnh thật, Ctrl+C.

## 3. Bảng đường (`may_chu\duong\tai_khoan\duong.py`)

Mọi câu trả lời ở đây mang `Cache-Control: no-store`. Thân gửi và nhận là JSON. Không đường nào nhận khoá cho AI ngoài.

| Phương thức, đường | Ai vào | Thân gửi | Trả |
|---|---|---|---|
| GET `/dang-nhap` | ai cũng được | | trang đăng nhập |
| GET `/tai-khoan/lan-dau` | ai cũng được | | `co_chu`, `tai_may`, `tao_duoc` |
| POST `/tai-khoan/tao-chu` | tại máy, chỉ cổng 7801 | `ten`, `mat_khau`, `ten_bo_nao` | `tao`; 400 mật khẩu yếu hay tên trống; 409 đã có Chủ |
| POST `/tai-khoan/dang-nhap` | ai cũng được | `ten`, `mat_khau`, `ma`, `giu` | 200 `trang_thai: duoc` kèm bánh; 401 `hong` hoặc `can_hai_lop` |
| POST `/tai-khoan/dat-lai` | ai cũng được | `ma`, `mat_khau_moi` | `dat`; 400 |
| POST `/tai-khoan/dang-xuat` | đã đăng nhập | | `dang_xuat`, xoá bánh |
| POST `/tai-khoan/dang-xuat-noi-khac` | đã đăng nhập | | `thu_hoi` (số nơi) |
| GET `/tai-khoan/toi` | đã đăng nhập | | `nguoi`, `cap`, `bo_nao`, `tai_may`, `hai_lop` |
| POST `/tai-khoan/mat-khau` | đã đăng nhập | `mat_khau_cu`, `mat_khau_moi` | `doi`; 400 |
| GET `/tai-khoan/hai-lop` | đã đăng nhập | | `bat`, `ma_du_phong_con` |
| POST `/tai-khoan/hai-lop/bat-dau` | đã đăng nhập | `ten` (tên hiện trong app) | `bi_mat`, `duong_otpauth`, `het_luc`; 409 đang bật |
| POST `/tai-khoan/hai-lop/xac-nhan` | đã đăng nhập | `ma` | `ma_du_phong` (10 mã, một lần); 400 |
| POST `/tai-khoan/hai-lop/tat` | đã đăng nhập | `mat_khau`, `ma` | `tat`; 400 |
| POST `/tai-khoan/hai-lop/ma-du-phong` | đã đăng nhập | `mat_khau` | `ma_du_phong`; 400 |
| POST `/tai-khoan/cap-lai` | Chủ | `nguoi` (mã người) | `ma`, `duong_dan` (`/dang-nhap#cap-lai=<mã>`), `het_sau_gio` |

Đường đòi người mà tầng dưới từ chối (`TuChoi`): 409 với câu `CAU_KHONG_DOC_DUOC` kèm lệnh cứu, không sập, không đưa lời của lỗi ra.

## 4. Nối vào khung và cửa vào

- `loi\may_chu\khoi_dong.py`: hàm mới `khoi_dong_co_dang_nhap(goc, thu_muc_chia, *, bao, tham_so_bam=None)` khởi động lõi rồi dựng ĐÚNG MỘT `TangDangNhap`, trao lối đăng nhập cho nó (ngay, hoặc lúc dựng Chủ), đặt ở ô mới `LoiDaKhoiDong.dang_nhap`. `chay` dùng hàm này. Đường tài khoản lấy tầng qua `request.app.state.khung.loi.dang_nhap`. Lối đăng nhập vẫn không nằm ở ô nào.
- `loi\may_chu\cua_vao.py`: trong `_hoi`, lượt của cửa `web` mà lõi có ô `dang_nhap` thì gọi `xet_phien(phien, luc)`; hết hạn thì trả câu chưa mở, không đếm vào trần. Lõi không nối tầng (bài cũ của lát 1.10) thì như trước.
- `loi\may_chu\khoi_dong.py`: hàm mới `cuu(goc, thu_muc_chia, viec, ten, ...)` cho hai lệnh cứu; `dung\chay.py` chỉ đọc cờ rồi gọi nó. Lệnh tự khởi động lõi trong tiến trình của nó và mang dấu hiệu cổng tại máy có chìa: ai chạy được lệnh là người đọc được gốc dữ liệu và thư mục chìa trên chính máy.
- `loi\nguoi\dang_nhap\tang.py`: `tat_hai_lop_bang_mat_khau(nguoi, mat_khau, ma, luc)` (thêm tham số `ma`; sai mã cũng đếm vào khoá tạm của việc này, mật khẩu sai thì mã không bị tiêu); hàm mới `dang_xuat_noi_khac(nguoi, luc)`.
- **Địa chỉ nguồn để đếm lần sai**: ở cả hai cổng là địa chỉ của kết nối; chưa đọc tiêu đề chuyển tiếp nào. Sau đường hầm mọi người sẽ chung một địa chỉ, 5 lần sai của bất kỳ ai khoá tất cả: Phần 13 phải quyết đọc địa chỉ thật từ đâu.

## 5. Dòng hoãn đã thêm (`dung\hoan.tsv`, lần ghi `8e19feb`)

Cả chín: lát 1.11, `cau_cho_phep` 262. Em đã đọc từng câu; cả chín là tính năng của phần khác mà phiếu chỉ trích.

| Loại, mã | Lý do | Bao giờ làm |
|---|---|---|
| tính năng 30.2 | đặt sẵn tài khoản Chủ bằng biến môi trường là cho máy chủ thuê, Docker; Zero chạy trên máy anh, đã có lệnh cứu | khi Zero chạy trên máy chủ thuê |
| câu 83 | lát này chưa có việc trên máy, chưa có cửa sổ gõ lệnh | phần lệnh máy |
| câu 93, 159, 202 | Zalo Bot chưa có code nào ở lát đăng nhập | phần Zalo Bot |
| câu 120 | link tạm Cloudflare, gõ mã xác nhận | Phần 13 và lát thẻ xác nhận gõ mã |
| câu 193 | chưa có lệnh máy | phần lệnh máy, Phần 14 |
| câu 198, 221 | chưa có trình duyệt riêng của Zero | phần trình duyệt theo lịch |

KHÔNG hoãn: "bắt buộc hai lớp" (câu 272 đã thay bằng tuỳ chọn, có bài); 30.3 và 30.11 (mã NHỎ, bộ gác không đòi; 30.3 được thay bằng lệnh `cuu-hai-lop`, có bài).

## 6. Nhãn thật

Mọi bài của lát 1.11 nay mang `lat="1.11"`, mã bài `T1.4` (hai lớp) hoặc `T1.5`; không còn dòng `NHAN`. Chỗ khác bảng đề nghị của hai phiên trước, vì em chỉ gắn câu cho bài thật sự kiểm điều đó:
- Bỏ câu 39 ở các bài không có gì về "mỗi người một đăng nhập" (băm mật khẩu, khoá tạm, soi nhật ký, phép tính mã theo giờ).
- Bỏ câu 83 ở bài lệnh cứu (câu 83 đã hoãn; gắn thì dòng hoãn thành thừa).
- Mã LỚN nào cũng có bài mang riêng: 30.1, 30.4, 30.7, 30.8 ở bốn bài đường web; 30.2 hoãn.
- **Câu 284** (Sổ vết giữ như đã làm): bảng phủ gắn câu này với bài `T1.4`. Em thêm phép thử thật vào bài tắt hai lớp: sau các lần sai và lần tắt, mọi dòng vết cũ còn nguyên, đúng thứ tự, sổ vết lành. Điều phối xem bảng phủ gắn 284 với T1.4 có đúng ý không.
- **Câu 259, 272**: bảng phủ đòi bài `T1.2`, mà `T1.2` thuộc lát 1.10. Em viết hai bài `T1.2` mới ở `kiem_thu\p01\khung\test_phien_1_11.py` (nhãn lát 1.10): quét MỌI đường đọc đòi người của bảng khai thật, phiên hết hạn hay thiếu mã hai lớp thì không đường nào mở.
- Hai bài ở `khung\test_them_1_11.py` giữ lát 1.10: một bài `T1.25` mã 35.73, một bài `T1.2` mã 30.14 câu 4, 11.

## 7. Bài của phiên 1.11c, bài cũ đổi, bài gắn `cham`

Bài mới: `kiem_thu\p01\dang_nhap\test_duong_tai_khoan.py` (5 bài: tạo Chủ; đăng nhập, bánh, đổi mật khẩu, đăng xuất, khoá tạm; hai lớp qua web và hai người hai đăng nhập; cấp lại và hai lệnh cứu; máy chủ thật trên cổng trống ngẫu nhiên), `kiem_thu\p01\khung\test_phien_1_11.py` (2 bài). Đồ dùng `tk`, `Khach`, `co_chu` ở `kiem_thu\p01\dang_nhap\conftest.py`.

Bài cũ đổi thân: chỉ `test_hai_lop.py`, bài tắt hai lớp (đổi tên thành `..._can_mat_khau_va_mot_ma_...`): mọi lời gọi tắt thêm tham số mã; thêm ca thiếu mã, sai mã; thêm phép thử câu 284. Lý do: điều phối quyết tắt đòi cả mã. Các tệp còn lại chỉ đổi nhãn.

Bài gắn `cham` (không chạy ở tầng ghi, vẫn chạy ở tầng `lat`):

| Bài | Tệp | Của ai |
|---|---|---|
| máy chủ thật; cấp lại và lệnh cứu; hai lớp qua web | `dang_nhap\test_duong_tai_khoan.py` | 1.11c |
| phiên hết hạn ở mọi đường | `khung\test_phien_1_11.py` | 1.11c |
| `test_quet_ham_hep_...`, `test_quet_tep_san_pham_khong_nhap_kiem_thu`, `test_quet_chua_tep_nao_goi_mo_phien`, `test_quet_ham_cong_khai_nhan_ngu_canh_ma_khong_kiem_dau` | `nguoi\test_dau_niem_tung_tang.py` | bài cũ |
| `test_V3_quet_chi_tep_tang_kho_...` | `nguoi\test_duong_vong_luot_ba.py` | bài cũ |
| `test_M1_quet_...`, `test_M2_quet_moi_cho_kiem_dau_...` | `nguoi\test_lot_moi_luot_hai.py` | bài cũ |
| `test_T1_2_doi_ten_bo_nao_...` | `khung\test_cua_vao.py` | bài cũ |

## 8. Chỗ hở còn lại của cả lát (chưa làm, không có dòng hoãn)

1. Bánh phiên chưa đặt cờ `Secure` (tại chỗ Zero chỉ nói http). Khi có đường hầm https thì Phần 13 đặt.
2. Trang đăng nhập không có chính sách nội dung (CSP), không vẽ mã QR (nhập tay khoá), không có nút con mắt, không có "Chép tất cả".
3. 30.11: khoá mã hoá đổi thì chưa có đường "chỉ vào bằng mã dự phòng"; chỉ có câu báo kèm lệnh cứu.
4. Dùng mã dự phòng không có dòng vết riêng. Sai mã ở bước xác nhận bật không bị đếm.
5. Mỗi lần sai chưa bị làm chậm nửa giây (30.4). Giờ trả lời giữa "không có người" và "có người" chưa bằng nhau tuyệt đối.
6. Kẻ biết tên đăng nhập khoá được người đó 15 phút mỗi lần bằng 5 lần gõ sai.
7. `cham_phien` ghi kho ở mọi lượt, chưa gộp.
8. Phiên giữ đăng nhập để yên quá 30 ngày bị Sổ người từ chối nhưng dòng phiên không được đánh dấu thu hồi (chỉ thành chuyện khi đồng hồ máy bị vặn lùi).
9. Lệnh cứu đặt lại được mật khẩu, tắt được hai lớp của BẤT KỲ ai theo tên, không riêng Chủ. Lệnh hỏi mật khẩu trước rồi mới biết tên có tồn tại không.
10. Chủ chưa có nút tắt hai lớp giúp người khác từ web; chưa có danh sách thiết bị đang đăng nhập.
11. Từ lát 1.10, vẫn còn: mục 6 của `ban-giao-1-10.md`.

## 9. Chỗ tự chọn người dùng thấy, chờ điều phối nhận hoặc đổi; điều lát 1.12 phải biết

Người dùng thấy:
- Địa chỉ trang: `/dang-nhap`. Đường dẫn cấp lại: `/dang-nhap#cap-lai=<mã>` (mã sau dấu thăng, trình duyệt không gửi phần đó lên máy chủ). Zero không gửi gì cho ai: Chủ tự đưa đường dẫn.
- Tên bộ não đầu mặc định "Bộ não chính". Ô "Giữ tôi đăng nhập" tick sẵn và nhớ lựa chọn cuối trên máy (như Javis).
- Mọi chữ trên trang và các câu: `CAU_DA_CO_CHU`, `CAU_TEN_TRONG`, `CAU_MAT_KHAU_CU_SAI`, `CAU_MA_BAT_SAI`, `CAU_TAT_SAI`, `CAU_CAP_LAI_SAI`, `CAU_MA_CAP_LAI_SAI`, `CAU_KHONG_DOC_DUOC` (đầu tệp `duong.py`); ba câu của hai lệnh cứu (trong `khoi_dong.cuu`).
- Đăng nhập hỏng trả mã 401, kể cả lúc chỉ thiếu mã hai lớp (`trang_thai: can_hai_lop`).
- Tên lệnh: `cuu-mat-khau`, `cuu-hai-lop`.
- Các chỗ tự chọn của hai phiên trước vẫn chờ: mục 5 của `ban-giao-1-11a.md`, mục 7 của `ban-giao-1-11b.md` (trừ hai chỗ điều phối đã quyết: tên trùng, giữ phiên khi đổi mật khẩu).

Lát 1.12 phải biết:
- Viết đường đòi người như bàn giao 1.10 mục 8. Cần tầng đăng nhập thì lấy `request.app.state.khung.loi.dang_nhap`; không dựng `TangDangNhap` thứ hai (lần bật hai lớp dở nằm trong chính đối tượng đó).
- Bài cần máy có đăng nhập thật: đồ dùng `tk`, `Khach`, `co_chu` ở `kiem_thu\p01\dang_nhap\conftest.py`; `Khach.da_thay()` bấm qua dòng báo quyền xem, không thì đường đòi người trả 403 kèm tiêu đề `X-Zero-Can: bao_xem`.
- Phần đường là một thư mục không có tệp `__init__`, khung chỉ nạp `duong.py`; tệp đi kèm (như `trang.html`) đọc bằng đường cạnh `__file__`.
- Thêm hàm công khai vào `LoiDangNhap` hay `SoNguoiThat` thì bốn chỗ bảng trong bài cũ như bàn giao 1.11a mục 6.
- Tầng ghi sát trần khi máy chậm: bài mới chậm quá nửa giây thì gắn `cham` ngay.

## 10. Kết quả chạy thật

- Tầng ghi qua móc lúc ghi `8e19feb` (dòng hoãn): xanh, 337 bài.
- Tầng ghi chạy tay trước khi gắn thêm `cham`: "341 passed, 7 deselected, 2 warnings in 58.28s", "Tầng ghi: xanh trong 59.4 giây (trần 60)." Trước đó bốn lần chạy vượt trần (chạy được 203, 251, 328, 158 bài trong 60 giây), một phần vì lần chạy bị cắt trước còn chạy nốt ở nền; code cũ đem đo lúc đó cũng vượt trần (271 bài).
- Tầng ghi qua móc lúc ghi `6fcd83d`: "332 passed, 16 deselected, 2 warnings in 47.43s", "Tầng ghi: xanh trong 48.6 giây (trần 60)."
- Tầng `lat` và băng phát lại: mục 11, điền sau khi tệp này vào git.
- Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`, `D:\ZeroThuTay`; không mở cổng 7777; không để lại tiến trình. Mật khẩu, mã trong bài đều bịa; tên và mật khẩu thử tay sinh ngẫu nhiên, không ghi ở đâu trong kho.

## 11. Kết quả tầng `lat` và băng phát lại (chạy trên `2fccd8b`, sau khi tệp này vào git)

- `uv run dung/kiem.py lat 1.11`: "1807 passed, 2 skipped, 2 warnings in 92.54s (0:01:32)", "Tầng lat: xanh trong 93.6 giây (trần 600).", "Bảng phủ tới lát 1.11: 107 mục đã tới, 1120 mục chưa tới, 13 mục hoãn, 0 chỗ đỏ.", "Lát 1.11: xanh (93.9 giây)."
- `uv run dung/kiem.py lat 1.10`: "1807 passed, 2 skipped, 2 warnings in 91.39s (0:01:31)", "Tầng lat: xanh trong 92.4 giây (trần 600).", "Bảng phủ tới lát 1.10: 99 mục đã tới, 1128 mục chưa tới, 4 mục hoãn, 0 chỗ đỏ.", "Lát 1.10: xanh (92.8 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tầng ghi qua móc lúc ghi `2fccd8b`: "Tầng ghi: xanh trong 48.2 giây (trần 60)."
- Hai bài bị bỏ qua là hai bài `ngan_8_3` tự bỏ qua trên ổ D. Mười sáu bài `cham` đều có chạy ở tầng `lat` (1807 bài). Tầng `lat` sáng nay 65 giây, nay 92 giây: máy đang chậm hơn.

## 12. Số lần gọi công cụ

Khoảng 65 (vượt mốc 50 của lời giao, phần lớn vì tầng ghi vượt trần do máy chậm).
