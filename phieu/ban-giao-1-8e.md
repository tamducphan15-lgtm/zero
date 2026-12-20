---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.8e (lát 1.8, bước 8: hàm che)

Phiên này chỉ làm bước 8 của `phieu-1-8-so-vet-va-che-khoa.md`. Chỉ đụng `loi\vet\che.py` và `kiem_thu\p01\vet\test_che_khoa.py`. Không đụng `so.py`, hợp đồng M8, tệp của lát khác. Móc an toàn của máy không chặn mẫu hay ca bài nào.

## Kết quả chạy thật

- `uv run dung/kiem.py ghi`: `1493 passed in 32.91s`, `Tầng ghi: xanh trong 33.6 giây (trần 60).`
- `uv run dung/kiem.py lat 1.8`: `1493 passed in 32.78s`, `Tầng lat: xanh trong 33.5 giây (trần 600).`, `Bảng phủ tới lát 1.8: 53 mục đã tới, 1139 mục chưa tới, 0 chỗ đỏ.`, `Lát 1.8: xanh (33.6 giây).`
- Bộ bài hợp đồng M8 trên bản thật, băng một ngày mẫu trên bản thật, bài lát 1.6, 1.7, 1.9: xanh (nằm trong 1493 bài trên). Không bài nào của lát khác đỏ vì mẫu mới (điều mục 8 trang chi tiết lo: "1.8e có thể bắt nhầm mã hay số tiền trong chữ vết của lát 1.7, 1.9" không xảy ra).
- Đã thấy đỏ trước khi sửa code: viết bài xong, chưa đụng `che.py`, tệp `test_che_khoa.py` ra `22 failed, 40 passed`; sửa xong thì 62 ca của tệp xanh.

## Đã làm theo từng gạch của bước 8

1. **Ô mang tên khoá che tới hết dòng**: xong. Mẫu `_O` (ô `ten=gia_tri`, `ten: gia_tri` mang tên khoá: token, secret, password, passwd, pwd, api_key, apikey, cookie, mat_khau, khoa_api, khoa_bi_mat, private_key, session_id) nay che từ sau dấu `:` hay `=` tới hết dòng. Bản gốc (Nền kỹ thuật, "Che theo đích") nói rõ "che tới hết dòng", nên không phải chỗ tự chọn. Lỗi cũ: mẫu này che đúng một chữ, rồi mẫu "tới hết dòng" thấy `[đã che` nên bỏ qua.
2. **Khối khoá riêng dạng PEM**: xong, mẫu `_PEM`, chạy đầu tiên.
3. **Token Google bắt đầu bằng ya29**: xong, thêm vào `_KHOA`.
4. **Số thẻ có dấu chấm hay nhiều dấu trắng**: xong, mẫu `_SO_THE_NHOM`; vẫn qua phép kiểm số thẻ.
5. **Số điện thoại có dấu cách, dấu chấm, +84, số bàn**: xong, `_DIEN_THOAI` (viết liền, thêm số bàn và `+84` kèm một dấu cách hay chấm) và `_DIEN_THOAI_NHOM` (chia nhóm).
6. **Chứng minh 9 số chỉ khi có chữ báo trước**: xong, mẫu `_CHUNG_MINH`.
7. **Đích luu che trắng số điện thoại**: xong. Thành `[đã che: số điện thoại]`, không còn số nào. Đích `gui_model` không đổi luật: mọi cách viết mới bắt được vẫn tới model nguyên vẹn.
8. **Mã đơn, mã vận đơn, số tiền dài toàn số không bị đụng**: các bài đã có giữ nguyên và xanh; thêm một bài "câu thường không bị che nhầm".
9. Hàm che lỗi vẫn che hết cả đoạn, đích lạ vẫn che hết: không đổi, bài cũ xanh.

## Từng mẫu mới: bắt gì, có thể bắt nhầm gì

| Mẫu | Bắt | Có thể bắt nhầm | Bắt sót |
|---|---|---|---|
| `_O` tới hết dòng (cả hai đích) | `password: correct horse battery staple`, `pwd = ...`, `mat_khau: ...`, `api_key: ...`, `PASSWORD=...`, `app_secret : ...`: cả phần còn lại của dòng. Giá trị nằm ở dòng dưới ngay sau dấu `:` thì che dòng đó | Chữ thường đứng sau ô trên cùng dòng: `token: 1200 vào, 300 ra` mất cả dòng (trước đây mất một chữ); `api_key=abc, user=an` mất cả `user=an`; `Session-ID: abc def` | Tên ô không có `:` hay `=` (`secret hunter2`, `token la abc`): phiếu không kê, còn sót |
| `_O_DIA_CHI` (ô trong địa chỉ) | Ô tên khoá đứng ngay sau `?` hay `&`: che giá trị, dừng ở `&`, `#`, dấu trắng, nháy | Không thêm gì so với trước | Không |
| `_PEM` (cả hai đích) | Từ `-----BEGIN ... PRIVATE KEY-----` tới dòng `-----END ... PRIVATE KEY-----` (có hay không chữ RSA, EC, OPENSSH, ENCRYPTED). Không có dòng kết thì che tới hết chữ | Chữ thường đứng sau một dòng mở khối bị dán dở (mất tới hết đoạn) | Khoá riêng dạng khác PEM (tệp ppk, khoá dán không có dòng đầu) |
| `ya29.` trong `_KHOA` (cả hai đích) | `ya29.` kèm ít nhất 10 chữ, số, gạch, chấm | Gần như không (chữ `ya29` đứng riêng không bị đụng, có bài) | Token Google loại khác (mã làm mới `1//...`) |
| `_SO_THE_NHOM` (cả hai đích) | 13 tới 19 số viết nhóm bốn (hoặc 4-6-5), chen chấm, gạch, tab, tới ba dấu trắng, VÀ đúng phép kiểm số thẻ | Một dãy mã chia nhóm bốn số tình cờ đúng phép kiểm (một phần mười). Đã chặn một ca thấy lúc thử: `0912 2026 1548` (12 số, đúng phép kiểm) nay không bị đụng vì số thẻ dài từ 13 số | Số thẻ chia nhóm lạ (3-3-3...), chen dấu khác |
| `_DIEN_THOAI` viết liền (chỉ đích luu) | `0`, `84`, `+84` (kèm được một dấu cách hay chấm) rồi 9 số; số bàn: thêm đầu 2 rồi 9 số (11 số tính cả số 0) | Như trước: mã 10 số bắt đầu bằng 0 (`DH-0912345678`), mã 11 số bắt đầu bằng 84; thêm: mã 11 số bắt đầu bằng 02 | Không |
| `_DIEN_THOAI_NHOM` (chỉ đích luu) | Bắt đầu bằng `0` hay `+84`, chia nhóm từ hai số trở lên bằng MỘT dấu cách hay MỘT dấu chấm, các nhóm đầu gộp đủ 9 số (đầu 2: 10 số): `0912 345 678`, `0912.345.678`, `091 234 5678`, `0912 34 56 78`, `+84 912 345 678`, `028 3822 1234`, `0236 382 2123`. Nhóm số thừa phía sau để nguyên (`... 30 phút nữa`) | Mã bắt đầu bằng 0 chia nhóm đúng số chữ số đó (`đơn 0123.456.789`) | Viết có gạch (`0912-345-678`), có ngoặc, hai dấu cách liền; `84` không dấu cộng mà chia nhóm (cố ý: `84.912.345.678 đồng` là số tiền) |
| `_CHUNG_MINH` (cả hai đích) | Đúng 9 số viết liền đứng sau "cmnd", "cmtnd", "chứng minh", "chứng minh nhân dân", "chứng minh thư" (có hay không dấu), cách nhiều nhất bốn chữ không mang số, có hay không `:`, `=`, `-` | Dãy đúng 9 số sau chữ "chứng minh" theo nghĩa thường: `chứng minh doanh thu 150000000` | 9 số trơ trọi; viết chia nhóm (`273 846 159`); sau chữ "cmt" đứng riêng |

Số điện thoại chỉ che ở đích luu, nên các ca bắt nhầm của hai mẫu điện thoại không ảnh hưởng chữ gửi model.

## Đường vượt rào của báo cáo an toàn (điểm L7): bài nào cho đường nào

| Ca người kiểm đã chạy | Bài tái hiện rồi thấy bị chặn | Tình trạng |
|---|---|---|
| `password: correct horse battery staple` ra `password: [đã che] horse battery staple`; cũng vậy `pwd = ...`, `mat_khau: ...`, `api_key: ...`, cả đích gui_model | `test_l7_dung_cac_chuoi_nguoi_kiem_da_chay_o_mang_ten_khoa_che_toi_het_dong_khoi_pem_token_google` (đúng chuỗi đó, hai đích, bảy kiểu ô, dòng sau còn nguyên); thêm bốn ca `ô ... nhiều chữ` trong bảng `KHOA_GIA` (chạy qua tin, lỗi, tệp, vết, tin báo, nhật ký, từng byte tệp sổ, thế giới giả) | Chặn |
| Khối `-----BEGIN PRIVATE KEY-----` không che | Cùng bài trên (năm kiểu đầu khối, khối dán dở); ca `khối PEM` trong `KHOA_GIA` | Chặn |
| Token Google `ya29...` không che | Cùng bài trên; ca `token Google ya29` trong `KHOA_GIA` | Chặn |
| Số thẻ `4111.1111.1111.1111` hay cách hai dấu trắng không che, cả khi gửi model | `test_l7_dung_cac_chuoi_nguoi_kiem_da_chay_so_the_co_cham_dien_thoai_co_dau_cach_chung_minh_chin_so` (sáu cách viết, hai đích; sai phép kiểm thì không đụng); hai ca trong `SO_GIA` | Chặn |
| Điện thoại `0912 345 678`, `0912.345.678`, `+84 912 345 678`, số bàn 11 số không che ở vết | Cùng bài trên (17 cách viết: đích luu không còn số nào, đích gui_model còn nguyên, che hai lần như một lần); năm ca trong `SO_GIA`; `test_vet_nhat_ky_tin_bao_che_het_ca_so_dien_thoai` | Chặn |
| CMND 9 số không che | Cùng bài trên (sáu câu có chữ báo trước, hai đích); ca `số chứng minh chín số` trong `SO_GIA` | Chặn khi có chữ báo trước. 9 số trơ trọi CÒN HỞ, đã nhận (K14) |
| `secret hunter2`, `token la abc...` không che | `test_ho_da_nhan_chu_nhay_cam_dan_tro_troi_khong_kem_chu_bao_truoc_thi_khong_mau_nao_bat` ghi lại hành vi hôm nay | CÒN HỞ: bước 8 của phiếu và Nền kỹ thuật không kê hai ca này, không tự thêm |
| `ghi` không che ô `ban_model` | Bài của 1.8d, còn xanh; năm tên model thật không bị mẫu mới đụng | Chặn từ 1.8d |

## Còn sót (bản sửa 5 nhận là còn hở)

Có bài ghi lại, không giữ rào (`test_ho_da_nhan_...`): mật khẩu dán trơ trọi; mã OTP (`mã OTP 482913`); mã PIN (`PIN 4821`); số tài khoản trơ trọi; số chứng minh 9 số trơ trọi; `secret hunter2`; `token la abc`; điện thoại viết có gạch. Không cố bắt bằng mẫu rộng. Bắt nhầm đã biết, cũng ghi trong bài đó: `chứng minh doanh thu 150000000`, `pass là xong`, `token: 1200 vào`.

## Bài thêm

- `test_l7_dung_cac_chuoi_nguoi_kiem_da_chay_o_mang_ten_khoa_che_toi_het_dong_khoi_pem_token_google`
- `test_l7_dung_cac_chuoi_nguoi_kiem_da_chay_so_the_co_cham_dien_thoai_co_dau_cach_chung_minh_chin_so`
- `test_cau_thuong_khong_bi_che_nham_ma_don_ngay_gio_so_tien_chu_pass_chu_mk` (34 câu, hai đích: mã đơn 9, 11, 13 số; số tiền có chấm kể cả `84.912.345.678 đồng`; ngày giờ năm kiểu; giờ mili giây; số bản; toạ độ; "pass", "mk", "passport", "token", "tokens: 1200", "chứng minh" theo nghĩa thường; ba tên model; đầu khối chứng thư không phải khoá riêng)
- `test_ho_da_nhan_chu_nhay_cam_dan_tro_troi_khong_kem_chu_bao_truoc_thi_khong_mau_nao_bat`
- Sáu ca mới trong `KHOA_GIA`, tám ca mới trong `SO_GIA`: mỗi ca tự chạy qua mọi bài dùng hai bảng đó.
- Nhãn: T1.7, lát 1.8, mã 30.22, câu 18, 48, 236. Bảng mục 5 trang chi tiết không giao nhãn câu mới cho phiên này.

## Bài cũ đã đổi, từng bài và lý do

1. `test_vet_nhat_ky_tin_bao_che_het_ca_so_dien_thoai`: đúng một dòng. Cũ: `"091*****78" in che("gọi 0912345678")` (còn ba số đầu, hai số cuối). Mới: `che("gọi 0912345678") == "gọi [đã che: số điện thoại]"`. Lý do: luật đổi, câu 236 "vẫn che hết", điều phối quyết ngày 19/12 che trắng (Nền kỹ thuật, "Che theo đích"). Chặt hơn, không yếu đi.
2. `DIEN_THOAI` (hằng của bài): thêm năm tên ca điện thoại mới, để bài "gửi model" đòi các số đó CÒN trong chữ gửi model.

Không bài nào bị bỏ. Tên các ca mới trong `KHOA_GIA` bắt đầu bằng "ô", "khối", "token" để bốn ca đầu theo thứ tự chữ cái mà bài `ban_model` của 1.8d dùng không đổi.

## Chỗ tự chọn kỹ thuật

- `_O` có hai chỗ KHÔNG che tới hết dòng, vì giá trị có đầu mút rõ: ô trong địa chỉ (bài cũ `test_ket_qua_ung_dung_long_nhau...` đòi `after=abc` còn sau `access_token=`; không được làm yếu bài đó), và giá trị trong nháy (`{"password": "a b", "ten": "An"}` còn `"ten": "An"`).
- Số thẻ chia nhóm chỉ nhận nhóm bốn số (và 4-6-5), không nhận chấm ở chỗ bất kỳ: số tiền viết nhóm ba số có chấm không thành ứng viên số thẻ.
- Số điện thoại chia nhóm: nhóm ít nhất hai số, một dấu chen; ngày giờ kiểu `08.12.2026 19.48` không khớp vì sau số 0 chỉ có một số. `84` không dấu cộng chỉ nhận khi viết liền.
- `_CAN_CUOC` thêm một ký tự vào điều kiện đứng trước: dãy 12 số ngay sau dấu `+` không còn tính là căn cước, vì `+842838221234` (số bàn có mã nước, 12 số) là số điện thoại và câu 236 cho model thấy. Căn cước không ai viết sau dấu cộng.
- Chứng minh 9 số chỉ nhận viết liền; nhận thêm cả "chứng minh" đứng riêng vì Nền kỹ thuật kê "(cmnd, chứng minh)".

## Chờ điều phối

1. **Giá trị trong nháy không che tới hết dòng** (chỗ tự chọn đầu): chữ bản gốc là "che tới hết dòng", không nói ngoại lệ. Em giữ ngoại lệ nháy vì chữ trong nháy đã là cả giá trị, và che hết dòng làm mất cả một dòng JSON trong vết. Muốn chặt hẳn thì bỏ nhánh nháy trong `_GIA_TRI` (một dòng); ngoại lệ địa chỉ thì bài cũ đang đòi.
2. **Che tới hết dòng làm vết kém đọc hơn**: dòng nhật ký kiểu `token: 1200 vào, 300 ra` hay `api_key=... gọi POS hỏng` mất phần chữ sau. Đúng chữ bản gốc; nếu màn Vì sao (lát 5.10) thấy mất quá nhiều thì cần chữ mới.
3. **Màn Vì sao không còn đuôi số điện thoại** để nhận ra khách (bản gốc đã nói hệ quả này).
4. **`secret hunter2`, `token la abc`** (người kiểm có chạy) không nằm trong bước 8: có đóng hay không, và bằng chữ báo trước nào.
5. **Điện thoại viết có gạch** (`0912-345-678`): rất hay gặp, phiếu chỉ kê dấu cách và dấu chấm. Thêm gạch là một ký tự trong mẫu, nhưng dễ nhầm mã có gạch.

## Để lại cho phiên sau

- Lát 4.2 (dây nối che trước khi gửi model): gọi `che_gui_model`; chữ đã che ở đích luu không dùng lại để gửi model được (số điện thoại đã mất).
- Lát 12.10 soát lại mẫu số tài khoản (đã hẹn từ 1.8b): soát luôn bảng "bắt nhầm" ở trên.
- Dòng vết đã ghi trước phiên này mà mẫu mới bắt thêm được: `vi_sao` trả dòng đó ở khuôn đã bỏ chữ (luật che lại trước khi trả ra của 1.8); chưa có kho thật nên chưa có dòng nào như vậy.
- Thêm mẫu che mới thì thêm câu vào bài "câu thường không bị che nhầm".

## Số lần gọi công cụ

Khoảng 30 lần. Dừng ở chỗ sạch: tầng ghi và tầng lát xanh, đã ghi git. Bước 8 xong trọn, không còn phần nào dở.
