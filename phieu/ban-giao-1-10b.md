# Bàn giao phiên 1.10b: khung hai cổng

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 277). Lát 1.10, phiên thứ hai trong bốn phiên. Code và bài ghi git ở `1b791aa`.

**Trạng thái: xong phần của phiên.** Lệnh `uv run dung\chay.py` nay đứng chờ thật ở hai cổng 7801 và 7802; lệnh `uv run dung\chay.py mo` mở trình duyệt với dấu tại máy. Bước 8 chỉ làm bản gọn (chỗ cắm, chưa có hàm tra thật): xem mục 4. Một điều phải báo điều phối: máy chủ thật CHƯA nhận được WebSocket vì thiếu gói (mục 7, điểm 1).

## 1. Đã làm, theo từng bước

Tệp mới: `may_chu\khung\khai.py`, `may_chu\khung\duong.py`, `may_chu\khung\ung_dung.py`, `may_chu\khung\hai_cong.py`, `loi\may_chu\mo_tai_may.py`. Tệp sửa: `loi\may_chu\khoi_dong.py` (chỉ hàm `chay`), `loi\may_chu\cai_dat.py` (thêm ba dòng tạo chìa tại máy), `dung\chay.py` (lệnh `mo`).

- **Bước 1, khai đường** (`khai.py`). Mỗi thư mục `may_chu\duong\<phần>\` phải có `duong.py` mang bảng `DUONG`, mỗi dòng là `Duong(phuong_thuc, duong_dan, ham, ai_duoc_vao=..., cong=("tai_may", "ngoai"))`. `ai_duoc_vao` là một tên hay một bộ tên trong: `ai_cung_duoc`, `tai_may`, `da_dang_nhap`, và năm cấp của `CAP_NGU_CANH`. `gom_bang` ném `ThieuKhai` khi: thư mục phần không có `duong.py`, tệp không có `DUONG`, dòng không phải `Duong`, thiếu hay sai `ai_duoc_vao`, `ai_cung_duoc` đi kèm tên khác, cổng lạ, phương thức lạ, đường dẫn không bắt đầu bằng gạch chéo, hai dòng trùng phương thức và đường dẫn ở cùng cổng (kể cả trùng đường của khung). Ứng dụng CHỈ được dựng từ bảng; `kiem_du_khai` soát lại mọi đường đang có trong ứng dụng, đường gắn thẳng không qua bảng thì `ThieuKhai`. `HaiCong` đổi `ThieuKhai` thành `DungKhoiDong`: lệnh chạy in "ZERO KHÔNG KHỞI ĐỘNG", mã 2, không chiếm cổng nào. Đường của chính khung khai ở `may_chu\khung\duong.py` (phần `_khung`). Thư mục `may_chu\duong\` hôm nay chưa có (ngoài mục 7), bảng chỉ có phần `_khung`.
- **Bước 2, hai cổng** (`ung_dung.py`, `hai_cong.py`). `dung_hai_ung_dung` dựng hai đối tượng FastAPI riêng; lớp ASGI `ChanTrangLa` của mỗi ứng dụng đóng dấu cổng vào yêu cầu (`request.state.cong`, hàm `cong_cua`). Dấu cổng đến từ đối tượng ứng dụng, không từ tiêu đề hay địa chỉ nào. `HaiCong.mo()` tự chiếm hai ổ cắm ở 127.0.0.1 (Windows: không cho chương trình khác chiếm chung), `phuc_vu()` chạy hai máy chủ uvicorn trong một vòng lặp; một bên dừng thì bên kia dừng theo; `dung()` gọi được từ luồng khác. Trang tài liệu tự sinh của FastAPI tắt. `khoi_dong.chay` nối vào đây: khởi động lõi, lấy chìa tại máy, dựng khung, chiếm cổng, in địa chỉ, đứng chờ tới Ctrl+C.
- **Bước 3, chìa tại máy và mã một lần** (`mo_tai_may.py`). Chìa là tệp `khoa_tai_may` trong gốc dữ liệu (32 byte ngẫu nhiên), bước cài đặt tạo; quyền tệp cho thêm ai ngoài tài khoản chạy lõi, SYSTEM, nhóm quản trị thì `DungKhoiDong`, lõi không tự sửa quyền, không tạo lại. Lệnh `mo` đọc chìa, gửi lời chứng (HMAC của giờ, KHÔNG gửi chìa) tới `POST /tai-may/xin-ma`, nhận mã sống 60 giây, mở trình duyệt ở `/tai-may/vao#ma=...`. Mã nằm sau dấu thăng nên không đi trong dòng yêu cầu; trang đổi mã bằng thân của `POST /tai-may/doi-ma`, máy chủ trả dấu trong bánh phiên `zero_tai_may` (HttpOnly, SameSite=Strict). `la_tai_may(request)` đúng khi vào cổng tại máy VÀ mang dấu; `dau_hieu(request, dinh_danh)` dựng `DauHieu` cho cửa vào với `cong` và `co_chia_tai_may` lấy từ đó. Ba đường `/tai-may/*` chỉ có ở cổng tại máy (cổng ngoài trả 404). Máy chủ chỉ giữ bản băm của mã và dấu, trong bộ nhớ. Một lời chứng chỉ xin được một mã; giờ lệch quá 60 giây thì từ chối.
- **Bước 5, `Origin` và `Host`** (`ChanTrangLa`, mã 30.24). `Host` méo (gạch chéo, @, khoảng trắng, hai dấu hai chấm, IPv6), tên lạ, hay 127.0.0.1 và localhost mà sai số cổng: 400 ở MỌI yêu cầu, kể cả đọc. Yêu cầu ghi (không phải GET, HEAD, OPTIONS) và mọi WebSocket mang `Origin` khác gốc: 403 (WebSocket bị đóng trước khi vào hàm). Cùng gốc là đúng tên và cổng của `Host`, tại chỗ phải là `http`, tên miền phải là `https`. Không có `Origin` thì cho qua (công cụ dòng lệnh). Tên miền anh khai chỉ có hiệu lực ở cổng ngoài (`ten_mien`, hôm nay lệnh chạy đưa rỗng; Phần 13 nối).
- **Bước 8, tra tiến trình sở hữu kết nối: CHỈ LÀM CHỖ CẮM.** `LoiMoTaiMay(chia, gio, xet_tien_trinh=None)`: có hàm thì mỗi lần xin mã, đổi mã, xét dấu đều gọi `xet_tien_trinh(cổng nguồn)`; chỉ câu trả lời `True` mới được, nói không, trả trống hay hỏng đều là từ ngoài (có bài). Hàm tra thật trên Windows (bảng TCP, cây cha con, 35.60) KHÔNG viết: thuần siết an toàn, cần ctypes; dòng hoãn ở mục 4. Phần quyền tệp chìa của bước 8 thì có làm (bước 3).
- **Gạch 9h, phần 1.10a để lại.** Bài chạy hai cổng thật bắt log `uvicorn.access`, `uvicorn.error`: có dòng truy cập, không dòng nào chứa mã một lần hay dấu. `HaiCong.mo()` gọi lại `gan_loc_nhat_ky()`. Mã phiên là của lát 1.11; cùng cách (bánh phiên, thân yêu cầu) thì không vào log.

## 2. Bài (39 ca mới, `kiem_thu\p01\khung\`)

| Bài của phiếu | Tệp và bài |
|---|---|
| T1.9 | `test_khai_duong.py`: phần khai đủ thì đường tự có ở đúng cổng; 14 kiểu khai thiếu hay sai đều `ThieuKhai` và `HaiCong` không dựng; lệnh chạy thật dừng mã 2 với lời rõ, không mở cổng (2 ca); đường gắn thẳng vào ứng dụng bị bắt; đường đòi cấp người mà chưa có cửa vào thì trả câu chưa mở |
| T1.25 | `test_hai_cong.py`: hai ứng dụng riêng, mỗi cổng đóng dấu của nó; đổi mã lấy dấu rồi mới là tại máy; vào cổng ngoài với địa chỉ 127.0.0.1, năm tiêu đề giả, `Host` của cổng tại máy, và dấu thật: không bao giờ là tại máy; mã đã dùng, mã quá 60 giây, chìa sai, giờ lệch, lời chứng gửi lại, thân hỏng: không được; hàm tra tiến trình nói không, trả trống, hỏng: không là tại máy; chìa tạo lúc cài đặt, quyền hẹp, quyền cho thêm ai thì lõi không khởi động |
| 30.24 | `test_hai_cong.py`: 9 kiểu `Origin` chéo bị 403 và hàm ghi không chạy; cùng gốc và không `Origin` thì được; tên miền khai chỉ ở cổng ngoài; 11 kiểu `Host` méo hay lạ bị 400; WebSocket `Origin` chéo, `Host` lạ bị chặn trước khi vào hàm |
| 9h, chạy thật | `test_lenh_chay_dung_cho_that_o_hai_cong_...`: `khoi_dong.chay` trên hai cổng trống ngẫu nhiên, lệnh `mo` (trình duyệt giả) lấy mã, đổi dấu qua mạng thật, cổng ngoài không nhận dấu, mã và dấu không có trong log, dừng êm, hai cổng nhả |

Viết bài trước, chạy thấy đỏ (chưa có mô-đun), rồi viết code. Bài cũ đổi: không. Không bài nào chiếm cổng cố định; số 45001, 45002 trong bài chỉ là chữ ở tiêu đề `Host` của khách thử, không mở ổ cắm. Bài T1.25 KHÔNG có ca "tiến trình con thật của Zero nối vào" (chưa có hàm tra thật).

**Tệp mang dòng `NHAN` tạm (giống hệt 1.10a: `lat="1.6"`, `ma=["30.20"]`, `cau=[219]`, `nguyen_ly=["P6", "C8.3"]`, mã bài `"T1.36"`), phiên 1.10d đổi:**
- `kiem_thu\p01\khung\test_khai_duong.py` (5 hàm bài): nhãn thật `T1.9`, `lat="1.10"`, `cau=[251]` (bảng phủ đòi "câu 251: bài T1.9"), `ma=["35.79"]`, `nguyen_ly=["P8"]`.
- `kiem_thu\p01\khung\test_hai_cong.py` (10 hàm bài): nhãn thật `T1.25`, `lat="1.10"`, `cau=[61, 83, 219]`, `ma=["35.60", "35.73"]`, `nguyen_ly=["P6"]`. Riêng ba bài `Origin`, `Host`, WebSocket (tên có `origin`, `host`, `websocket`) thêm `ma=["30.24"]`.
Đổi cả mã bài trong từng dòng `@bai` lẫn dòng `NHAN`.

## 3. Chạy thử bằng tay

Thư mục cha phải có sẵn; đường viết đúng hoa thường như trên đĩa. Gốc đã cài từ phiên 1.10a (chưa có `khoa_tai_may`) thì chạy lại `cai-dat` một lần, hoặc cứ chạy: lệnh chạy tự tạo chìa nếu thiếu.

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Cửa sổ này đứng chờ, in "Zero đang chạy. Cổng tại máy: http://127.0.0.1:7801/  Cổng ngoài: http://127.0.0.1:7802/" rồi các dòng log truy cập. Mở trình duyệt:
- `http://127.0.0.1:7801/` và `http://127.0.0.1:7802/`: trang "Zero đang sống", chưa có dòng nào khác.
- `http://127.0.0.1:7801/song`: `{"song":true,"cong":"tai_may","tai_may":false}`; cổng 7802 trả `"cong":"ngoai"`.

Ở một cửa sổ lệnh KHÁC, cùng hai cờ:

```
uv run dung\chay.py mo --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Trình duyệt mặc định mở, chớp qua "Đang mở Zero trên máy này..." rồi về trang chủ cổng 7801, nay có thêm "Anh đang ở tại máy." và "Chưa có Chủ: Zero chưa có tài khoản nào." Trong cùng trình duyệt, `http://127.0.0.1:7802/song` vẫn trả `"tai_may":false`. Dừng: Ctrl+C ở cửa sổ đầu, in "Zero đã dừng."

Em đã chạy thật trên một thư mục nháp ngoài kho, ở cổng 7801 và 7802: cài đặt in "Đã tạo chìa tại máy (khoa_tai_may)"; hai cổng trả đúng như trên; cổng ngoài `/tai-may/vao` 404; `Host` lạ 400; `POST` mang `Origin` lạ 403; lệnh mở (gọi bằng Python với trình duyệt giả, để không bật trình duyệt của anh) trả 0, đổi được dấu, cổng 7801 báo `"tai_may":true`, cổng 7802 vẫn `false`, trang chủ hiện "Anh đang ở tại máy." CHƯA thử bằng mắt hai thứ: trình duyệt thật chạy đoạn script của trang `/tai-may/vao`, và dừng bằng Ctrl+C (em dừng tiến trình bằng mã tiến trình). Không chạy trên `D:\ZeroDuLieu`, `D:\ZeroChia` thật.

Sau phiên: không còn tiến trình máy chủ nào (đã dừng tiến trình 5544 do em mở, kiểm lại cổng 7801, 7802 không còn ai nghe; không còn tiến trình python hay uv nào của Zero).

## 4. Dòng hoãn đề nghị (khuôn `dung\hoan.tsv`; em không sửa tệp đó)

```
tinh_nang	35.60	1.10	chưa có hàm tra tiến trình sở hữu kết nối và cây cha con trên Windows; lối mở tại máy mới có chỗ cắm xet_tien_trinh, chưa cắm hàm nào, nên tiến trình con của Zero đọc được chìa thì vẫn đổi được dấu tại máy	262	trước khi mở lệnh máy và chương trình model chạy dưới lõi cho ai ngoài Chủ, chậm nhất Phần 14 (T14.7 dùng đúng chỗ cắm này)
tinh_nang	33.67	1.10	lõi chưa chặn nạp tệp biên dịch sẵn trong thư mục mã; không bước nào của bốn phiên 1.10 mang việc này	262	khi nâng cấp an toàn sau bản dùng thử
```

Lưu ý: dòng 35.60 tha cả mã cho lát 1.10; nếu phiên 1.10d gắn nhãn `ma` 35.60 cho bài chỗ cắm thì chỉ cần ghi vào danh sách hở, không cần dòng hoãn. Phần T1.25 "từ một tiến trình con của Zero, hay không tra được tiến trình sở hữu" mới được thử qua hàm tra giả.

## 5. Chỗ tự chọn

- **Người dùng thấy, CHỜ ĐIỀU PHỐI nhận hoặc đổi:** chữ của trang sống ("Zero đang sống", "Anh đang ở tại máy.", "Chưa có Chủ: Zero chưa có tài khoản nào."); câu từ chối chung `CAU_CHUA_MO` = "Zero chưa mở cho anh chị ở cửa này." (phiên 1.10c nên dùng đúng hằng này hoặc thay bằng câu của hợp đồng); dấu tại máy sống tới khi máy chủ tắt hoặc đóng trình duyệt (bánh phiên), tắt mở lại Zero thì chạy lại lệnh `mo`; tên lệnh `mo`.
- Trạng thái Chủ và Sổ vết chỉ hiện ở trang chủ khi đã là tại máy; cổng ngoài và người chưa có dấu chỉ thấy "Zero đang sống".
- Chìa tại máy: lệnh chạy cũng tạo nếu thiếu (để gốc cài từ 1.10a dùng được), không chỉ bước cài đặt. Lệnh `mo` không gửi chìa qua mạng, chỉ gửi HMAC của giờ.
- Trần trong bộ nhớ: 16 mã đang chờ, 64 dấu; quá thì bỏ cái cũ nhất.
- Mã lỗi: `Host` sai 400, `Origin` chéo 403, không đủ quyền 403 với `{"detail": câu}`; không phân biệt "không có dấu" với "chưa có cửa vào".
- Phần nạp bằng tên mô-đun `zero_duong_<phần>`; trong `duong.py` của phần dùng nhập tuyệt đối (`from may_chu.khung.khai import Duong`). Hàm xử lý là hàm FastAPI thường (tham số phải ghi kiểu, ví dụ `request: Request`); khung gắn bộ gác bằng `dependencies`, không bọc hàm.
- `khoi_dong.chay` nhận thêm `cong`, `thu_muc_duong`, `da_mo` chỉ cho bài. Lệnh thật gọi `logging.basicConfig` mức INFO rồi gắn lại bộ lọc che.
- `mo` mở trình duyệt mặc định của anh bằng `webbrowser` của Python, trong tiến trình của lệnh `mo` (không phải tiến trình lõi). Ranh giới số 3 (mọi tiến trình con qua một hàm) nói về tiến trình con của lõi; khi có hàm đó thì xét lại chỗ này cùng `icacls` của 1.10a.
- uvicorn chạy với `proxy_headers=False`: không tin `X-Forwarded-For`. Phần 13 (đường hầm) cần địa chỉ khách thật thì phải quyết lại ở đó.

## 6. Điều 1.10c, 1.10d phải biết

- **1.10c, cửa vào.** Nối vào `Khung.cua_vao`: `HaiCong(loi, loi_mo, cua_vao=...)` (thêm tham số ở `khoi_dong.chay`). Bộ gác gọi `await cua_vao(ket_noi, duong)` cho mọi đường có `ai_duoc_vao` khác `ai_cung_duoc` và khác đúng `("tai_may",)`; `ket_noi` là `HTTPConnection` (cả HTTP lẫn WebSocket), `duong.ai_duoc_vao` là bộ tên. Từ chối thì ném `HTTPException` (WebSocket: `WebSocketException`). Dựng dấu hiệu bằng `ung_dung.dau_hieu(ket_noi, dinh_danh)`, không tự đọc cổng. Bộ gác chỉ chạy lúc mở kết nối: WebSocket "mỗi tin một lượt, nhận diện lại" (10d) phải làm trong hàm của đường. Giới hạn nhịp (9k) đặt trong `cua_vao`, trước `nhan_dien`; địa chỉ nguồn ở cổng ngoài hôm nay luôn là 127.0.0.1 của đường hầm.
- Bài quét mọi đường (bước 7, T1.2): lấy danh sách từ `gom_bang()` hoặc `ung_dung.routes`; đường của phần thử nạp qua `thu_muc_duong`.
- `may_chu\khung\` không gọi `nhan_dien`, không dựng `NoiDuLieu`, không nối SQLite, không đọc ô gạch dưới nào của `loi\`. `loi\may_chu\mo_tai_may.py` gọi `dung_noi` của lối khởi động (lệnh `mo` là một tiến trình riêng).
- Đường tạo tài khoản Chủ lần đầu (lát 1.11): khai `ai_duoc_vao="tai_may"`, gọi `request.app.state.khung.loi.dung_chu(ten, ten_bo_nao, dau_hieu(request, ...), luc)`.
- **1.10d.** Đổi nhãn tạm của bốn tệp bài (hai của 1.10a, hai của phiên này, mục 2). Chỗ cắm (bước 4) thêm đường tệp tĩnh thì cũng phải qua bảng khai: `kiem_du_khai` từ chối `Mount`; hoặc khai từng đường, hoặc sửa `kiem_du_khai` cho nhận một `Mount` có khai.
- Bài dùng đồ dùng `khung` trong `test_hai_cong.py` (hai khách thử, đồng hồ bịa, `khung.lay_dau()`); khách thử nối WebSocket phải đưa đủ địa chỉ `ws://127.0.0.1:<cổng>/...`, không thì `Host` là tên giả của nó và bị 400.

## 7. Chưa làm, chưa chắc

1. **Máy chủ thật chưa nhận WebSocket.** Môi trường không có gói `websockets` hay `wsproto`, uvicorn không nâng kết nối được. `pyproject.toml`, `uv.lock` ngoài mục 7 nên em không thêm. Bài WebSocket của phiên chạy qua khách thử của Starlette (không cần gói). Trước lát đầu tiên có đường WebSocket thật, điều phối thêm một gói vào `pyproject.toml`.
2. Hàm tra tiến trình thật (bước 8): mục 4.
3. Chưa thử trình duyệt thật và Ctrl+C bằng tay (mục 3). Nếu Ctrl+C in vết lỗi của Python thay vì "Zero đã dừng." thì sửa ở `HaiCong.phuc_vu`.
4. Khách thử của Starlette báo "Using httpx with starlette.testclient is deprecated; install httpx2": chỉ là cảnh báo, bài vẫn chạy; gói là việc của điều phối.
5. Hai Zero cùng chạy một gốc: lần hai dừng vì cổng đã có người dùng, sau khi đã lấy khoá con; không hại nhưng lời báo đến muộn.
6. Lệnh chạy không đọc tên miền từ cấu hình (`ten_mien` rỗng): vào cổng ngoài bằng tên miền sẽ bị 400 cho tới Phần 13.
7. Không giới hạn cỡ thân yêu cầu ở `/tai-may/*`, không giới hạn nhịp xin mã: phần siết, chưa làm.

## 8. Kết quả chạy thật

Trước khi ghi git: cả bộ `uv run pytest kiem_thu -q` "1 failed, 1746 passed in 213.04s"; bài đỏ là `kiem_thu/p01/kho/test_kiem.py::test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay`, bài đo giờ đã ghi ở bàn giao 1.10a, lúc đó máy đang chạy song song lệnh khác của em. Tầng ghi qua móc lúc ghi `1b791aa`: "Tầng ghi: xanh trong 30.2 giây (trần 60).", 158 bài.

Kết quả tầng `lat` và băng phát lại: mục 9, điền sau khi bàn giao này vào git.

## 9. Kết quả tầng `lat` và băng phát lại (chạy trên `d363205`, sau khi bàn giao vào git)

- `uv run dung/kiem.py lat 1.9`: "1745 passed, 2 skipped, 2 warnings in 68.67s", "Tầng lat: xanh trong 69.5 giây (trần 600).", "Bảng phủ tới lát 1.9: 85 mục đã tới, 1134 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.9: xanh (69.8 giây)."
- `uv run dung/kiem.py lat 1.10`: "2 failed, 1743 passed, 2 skipped, 2 warnings in 70.37s", "Bảng phủ tới lát 1.10: 98 mục đã tới, 1121 mục chưa tới, 0 mục hoãn, 16 chỗ đỏ.", "Lát 1.10: đỏ (71.5 giây)." Hai bài đỏ: `kiem_thu/p01/gac/test_gac.py::test_kho_that_qua_bo_gac` và `kiem_thu/p01/kho/test_phu.py::test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do`. Cả hai chỉ vì nhãn của lát còn thiếu; không bài nào hỏng vì code. Nguyên 16 dòng đỏ của bảng phủ:
  - "lát 1.10: bài T1.2 chưa có", "lát 1.10: bài T1.9 chưa có", "lát 1.10: bài T1.25 chưa có", "lát 1.10: bài T1.26 chưa có"
  - "câu 4: bài T1.2 chưa có", "câu 11: bài T1.2 chưa có", "câu 39: bài T1.2 chưa có", "câu 61: bài T1.25 chưa có", "câu 83: bài T1.25 chưa có", "câu 251: bài T1.9 chưa có"
  - "P6: bài T1.2 chưa có", "C8.4: bài T1.2 chưa có", "F23: bài T1.2 chưa có"
  - "mã 30.14: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "mã 30.24: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "mã 35.73: lát 1.10 đã tới mà chưa có bài mang nhãn ma"
- Bài `test_kho_that_qua_bo_gac` kê 37 dòng: 16 dòng trên (có tiền tố "bảng phủ: ") cộng 21 dòng của bộ gác lát, em gọi thẳng `gac.gac_lat(kho, "1.10")` để đọc đủ. **Phiên 1.10d phải biết 21 dòng này khi gắn nhãn:**
  - "lát 1.10: câu N chưa có bài gắn nhãn" cho N = 4, 11, 39, 61, 83, 93, 120, 159, 193, 198, 202, 219, 220, 221, 251: MỌI câu ở mục 4 của phiếu phải có bài của lát 1.10 mang nhãn, không chỉ các câu bảng phủ kê.
  - "lát 1.10: P6 chưa có bài gắn nhãn", "lát 1.10: C8.4 chưa có bài gắn nhãn", "lát 1.10: F23 chưa có bài gắn nhãn".
  - "lát 1.10: mã LỚN 30.14 chưa có phép thử riêng (một bài chỉ mang mã LỚN này)", cùng câu đó cho 30.24 và 35.73.
- Vì dòng "một bài chỉ mang mã LỚN này", em sửa đề nghị nhãn ở mục 2: ba bài `Origin`, `Host`, WebSocket của `test_hai_cong.py` mang `ma=["30.24"]` MỘT MÌNH (không kèm 35.60, 35.73); một bài T1.25 (đề nghị bài chìa tại máy quyền rộng) mang `ma=["35.73"]` một mình; các bài T1.25 còn lại mang `ma=["35.60"]`. Mã 30.14 là của bước 6, phiên 1.10d. Các câu 93, 120, 159, 193, 198, 202, 220, 221 không có việc nào trong bước của phiên này (Zalo, link tạm, việc khi anh vắng): phiên 1.10d gắn vào bài hợp nghĩa hoặc đề nghị dòng hoãn.
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tầng ghi qua móc ở cả ba lần ghi git của phiên, đều xanh (lần hai: "Tầng ghi: xanh trong 30.4 giây (trần 60).", 158 bài).

## 10. Số lần gọi công cụ

Khoảng 32.
