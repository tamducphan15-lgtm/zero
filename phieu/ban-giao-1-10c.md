# Bàn giao phiên 1.10c: cửa vào của lõi và các bài quét

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 278). Lát 1.10, phiên thứ ba trong bốn phiên. Code và bài ghi git ở `aa381b4` và lần ghi kế (bài cửa Zalo Bot).

**Trạng thái: xong phần của phiên, trừ ba chỗ nói thẳng ở mục 8.** Một yêu cầu tới hai cổng nay được biến thành người đã niêm dấu, hoặc câu "chưa mở", ở đúng một chỗ: `loi\may_chu\cua_vao.py`. Máy chủ thật nhận WebSocket (gói `websockets==17.4`), có bài nối thật. Chưa ai đăng nhập được bằng tay: mở phiên là việc của lát 1.11 (gạch 9e).

## 1. Đã làm, theo từng gạch

Tệp mới: `loi\may_chu\cua_vao.py`. Tệp sửa: `may_chu\khung\ung_dung.py`, `may_chu\khung\duong.py`, `may_chu\khung\hai_cong.py` (một tham số `ws`), `loi\may_chu\khoi_dong.py` (bốn dòng trong `chay`: nối cửa vào), `pyproject.toml`, `uv.lock`.

- **9e, không tự mở phiên.** Cửa vào không có hàm mở phiên nào, không cầm lối đăng nhập. Bài tự mở phiên bằng `dang_nhap.mo_phien` (lối đăng nhập lấy từ `trao_dang_nhap`). Mã phiên của cửa web nằm ở bánh phiên `zero_phien` (hằng `TEN_PHIEN` của `ung_dung.py`); lát 1.11 đặt bánh đó.
- **9f, bốn câu trả lời.** `CuaVao.luot(cua, dau_hieu, nguon)` trả `KetQua(loai, cau, bo_nao, luot)`:
  - `da_vao`: có `luot` (lớp `Luot`), `luot.nguoi()` là ngữ cảnh có dấu.
  - `chua_mo`: câu `CAU_CHUA_MO`. Chưa có Chủ, `KhongBietLaAi`, `ChuaMo`, người bị khoá, bộ não không có vai, nhóm chưa cho phép đều ra đúng câu này, không lộ ai có trong sổ (bài so từng byte của câu trả lời).
  - `bao_xem`: câu là đúng hằng `DONG_BAO_XEM`. Cửa hiện xong thì gọi `CuaVao.da_hien_bao_xem`, hàm đó mới gọi `da_thay_bao_xem` của Sổ người. Kể cả với Chủ (có bài).
  - `chon_bo_nao`: kèm các bộ não của chính người đó. `CuaVao.chon_bo_nao` là lệnh ngắn của Zalo Bot chung (câu 202), kênh Zalo lát sau gọi qua đây.
  - Ở khung: `bao_xem` là 403 với `detail` bằng `DONG_BAO_XEM` và tiêu đề `X-Zero-Can: bao_xem`; màn hình hiện rồi gọi `POST /vao/da-thay-bao-xem`. `chon_bo_nao` là 409 với `X-Zero-Can: chon_bo_nao` và `X-Zero-Bo-Nao-Co: <các mã>`; màn hình gửi lại kèm tiêu đề `X-Zero-Bo-Nao`. WebSocket: đóng 1008.
- **9j.** Cửa vào không đọc ô người nào của `Kho`. `Luot` và `mo_luot(loi, nguoi: NguCanhNguoi, luc)` gọi `mo.can_nguoi(nguoi, noi.goc_that())` trước khi làm gì: bản chép, ngữ cảnh dựng tay bị từ chối (có bài). Sang bộ não khác trong một lượt thì đường gọi `loi.so.theo_bo_nao`; cửa web thì gửi yêu cầu mới kèm `X-Zero-Bo-Nao`.
- **9k, giới hạn nhịp, đặt trước lời gọi nhận diện.** Lớp `Tran`, con số ĐỀ NGHỊ, chờ điều phối duyệt: 10 lần bị từ chối mỗi giờ cho một định danh ở một cửa; 600 mỗi giờ cho một cửa ở một cổng; ở cổng ngoài thêm 120 mỗi giờ cho một địa chỉ nguồn. Chỉ đếm lần Sổ người trả "không rõ là ai" hoặc `ChuaMo`. Quá trần thì trả cùng câu chưa mở, không hỏi Sổ người, chỉ đếm (`dem_qua_tran()`). Ở cửa web, bánh phiên không đúng khuôn (43 chữ `A-Z a-z 0-9 _ -`) thì không hỏi Sổ người, không ghi dòng nào. Định danh đã được nhận (cửa vào chỉ nhớ bản băm, tối đa 4096) không bị trần tổng và trần nguồn chặn, để cơn dội của người lạ không khoá Chủ ở ngoài cửa.
- **Bước 7, đổi tên bộ não.** `CuaVaoWeb` (khung) gom MỌI chuỗi có dạng mã bộ não trong yêu cầu: các khúc của địa chỉ, tên và giá trị của câu hỏi, tiêu đề `X-Zero-Bo-Nao`, thân JSON (lồng tới 6 tầng), và dữ liệu của từng tin WebSocket. Đúng một mã thì nó thành `bo_nao_chon` của dấu hiệu, Sổ người kiểm với vai. Hai mã khác nhau thì chỉ cấp chu được (câu 11). Tiêu đề không phải mã bộ não thì từ chối. Hàm của đường chỉ dùng `luot.nguoi().bo_nao`.
- **10d, không giữ ngữ cảnh qua lượt.** Mỗi yêu cầu HTTP là một lượt: bộ gác mở lượt, đặt ở `request.state.luot`, đóng khi yêu cầu xong (`luot_cua(request)`). WebSocket: bộ gác chỉ xét lúc mở kết nối rồi đóng lượt ngay; hàm của đường gọi `with await luot_cua_tin(ws, tin) as luot:` cho TỪNG tin. Kết nối chỉ giữ dòng khai của đường, không giữ người.
- **10g, Sổ vết của bộ não cho từng lượt.** `luot.so_vet(bo_nao=None)` mở sổ bộ não bằng chính ngữ cảnh của người của lượt (`mo.mo_so_bo_nao`), dựng Sổ vết qua `loi.dung_so_vet` (có hàm ký, hàm giờ), `luot.dong()` đóng kho. `luot.quyen_xem()` trả `QuyenXem` của lượt đó. Sổ bộ não chưa có trên đĩa: lượt của Chủ tạo, lượt của người khác bị từ chối.
- **Gói WebSocket.** `uv add websockets`, ghim `websockets==17.4` như các gói khác, `uv lock`; `uv run --locked` chạy. uvicorn đặt `ws="websockets-sansio"` (bản 17 của gói, uvicorn 0.51 có sẵn lối này). Không đổi gói nào khác.
- **Tầng dưới từ chối giữa lượt.** Ứng dụng của mỗi cổng có bộ xử lỗi cho `TuChoi`: trả 403 câu chưa mở (WebSocket: đóng 1008), không đưa lời của lỗi ra ngoài.
- **Hai đường mới của khung** (qua bảng khai): `GET /vao/toi` (`da_dang_nhap`, trả mã người, cấp, bộ não, cửa, tại máy) và `POST /vao/da-thay-bao-xem` (`ai_cung_duoc`: người chưa thấy dòng báo chưa qua được bộ gác nào, chính cửa vào xét phiên).

## 2. Bài (22 bài mới, `kiem_thu\p01\khung\`)

Viết bài trước, chạy thấy đỏ (18 đỏ, 2 xanh vì chưa có mô-đun), rồi viết code. Bài cũ đổi: không. Bài chạy ứng dụng ngay trong luồng của bài (kết nối kho chỉ dùng ở luồng đã mở nó), không dùng khách thử của Starlette.

| Việc của phiếu | Bài |
|---|---|
| 9d, 9f | `test_cua_vao.py`: chưa có Chủ thì mọi đường đòi người trả câu chưa mở; dòng báo xem hiện rồi mới ghi, kể cả Chủ; người lạ, người bị khoá, người chưa được mở nhận cùng một câu; người ở nhiều bộ não được hỏi lại, chỉ vào bộ não có vai |
| 9e | người có phiên (bài tự mở bằng `mo_phien`) được nhận diện ở cả hai cổng, đường chỉ mở cho đúng cấp, dấu tại máy chỉ có ở cổng tại máy |
| 9k | không mã phiên đúng khuôn thì không gọi nhận diện, không ghi dòng; ba trần; người đã được nhận vẫn vào; sang giờ thì đếm lại |
| 10d | hai lượt gọi nhận diện hai lần, khoá người giữa chừng thì lượt sau bị từ chối, không ô nào giữ ngữ cảnh; WebSocket mỗi tin một lượt |
| 9j, 10f | lượt chỉ dựng được từ ngữ cảnh có dấu của đúng gốc |
| 10g | lượt của Quản lý ghi dòng xem vào sổ bộ não mình, chỉ một lời gọi mở kho và mang đúng ngữ cảnh của Quản lý, kho đóng khi lượt xong |
| 10i (nửa đầu) | sau mỗi lượt máy chủ không giữ giao dịch nào: kết nối khác dồn được tệp WAL của kho hệ thống và sổ bộ não |
| Bước 7, T1.2 | tự quét MỌI đường của bảng khai (đường thật của máy chủ cộng phần thử), đổi mã bộ não ở địa chỉ, câu hỏi, tiêu đề, thân, thân lồng, tin WebSocket: không ra một chữ của bộ não khác, mọi đường đòi người đều từ chối |
| WebSocket thật | `khoi_dong.chay` trên hai cổng trống ngẫu nhiên, khách `websockets` nối thật ở cả hai cổng, nhận diện từng tin; không phiên và `Origin` chéo bị từ chối lúc bắt tay |
| Câu 202 | cửa Zalo Bot qua cửa vào: chọn bộ não bằng lệnh ngắn, ra đúng cấp ở từng bộ não |
| 10a | `test_quet_cua_vao.py`: ngoài chỗ định nghĩa và cây bản giả, chỉ `loi\may_chu\cua_vao.py` gọi `nhan_dien`, `da_thay_bao_xem`, `chon_bo_nao` (chặt hơn phiếu: không phải mọi tệp dưới `loi\may_chu\`) |
| 10e | ba hàm của `khoa_loi` và `dang_dung_chia_tam` chỉ ở `khoi_dong.py`, `cai_dat.py`; tên gạch dưới của tầng kho, hàm đóng dấu, lối mở riêng của Sổ người không có ở tệp máy chủ nào; `dung\chay.py` không gọi `mo_so_nguoi`, `dung_chu_dau_tien`, `mo_phien`; `ghi_cau_hinh` trong tệp máy chủ chỉ ở bước cài đặt; ngoài `loi\kho\mo.py` không tệp nào nối SQLite. Bài chứng minh: bản chép cây code ở thư mục tạm có ba tệp vi phạm giả (ở `loi\may_chu\`, `loi\nguoi\dang_nhap\`, một thư mục mới) thì bài quét lát 1.7, phép quét lát 1.9 và phép quét của phiên đều bắt |
| 10f | máy chủ không nhập cây bản giả hay bài (quét, và một tiến trình mới nhập đủ máy chủ); `ngan_da_xong` chỉ định nghĩa ở hợp đồng ngăn và `loi\nguoi\`; hàm công khai của máy chủ nhận `NguCanhNguoi` đều kiểm dấu có đưa gốc |

## 3. Bảng nhãn tạm và nhãn thật

Mọi bài của phiên mang NHÃN TẠM giống hệt 1.10a, 1.10b: dòng `NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])` ở đầu tệp, mã bài `"T1.36"`. Phiên 1.10d đổi cả dòng `NHAN` lẫn từng dòng `@bai`. Nhãn thật của MỌI bài dưới đây: mã bài `T1.2`, `lat="1.10"`.

`kiem_thu\p01\khung\test_cua_vao.py` (16 bài):

| Bài | cau | ma | nguyen_ly |
|---|---|---|---|
| `test_chua_co_chu_thi_moi_duong_doi_nguoi_tra_cau_chua_mo` | 11, 39 | 35.79 | P6 |
| `test_nguoi_co_phien_duoc_nhan_dien_o_ca_hai_cong_va_duong_chi_mo_cho_dung_cap` | 4, 39, 61 | 35.79 | P6, C8.4 |
| `test_nguoi_chua_thay_dong_bao_xem_thi_cua_hien_dung_hang_roi_moi_ghi_da_thay_ke_ca_voi_chu` | 11 | 35.79 | P6 |
| `test_nguoi_la_nguoi_chua_duoc_mo_va_nguoi_bi_khoa_nhan_cung_mot_cau` | 4, 220 | 35.79 | P6, F23 |
| `test_kho_that_ngan_chua_xong_thi_nguoi_khac_chu_co_phien_that_van_nhan_cau_chua_mo` | 219, 220 | 35.79 | P6 |
| `test_nguoi_o_nhieu_bo_nao_chua_chon_thi_cua_hoi_lai_va_chi_vao_duoc_bo_nao_minh_co_vai` | 11, 202 | 35.79 | P6, C8.4 |
| `test_yeu_cau_khong_mang_ma_phien_dung_khuon_thi_khong_goi_nhan_dien_khong_ghi_dong_nao` | 39 | 30.15 | P8 |
| `test_nguoi_la_khong_lam_day_so_vet_duoc_qua_tran_thi_chi_dem_va_nguoi_da_duoc_nhan_van_vao` | 39 | 30.15 | P8 |
| `test_hai_luot_cua_mot_phien_nhan_dien_hai_lan_va_khoa_nguoi_giua_chung_thi_luot_sau_bi_tu_choi` | 4, 61 | 35.73 (một mình) | P6, C8.4 |
| `test_websocket_moi_tin_la_mot_luot_nhan_dien_lai_va_ket_noi_khong_giu_ngu_canh` | 4, 39 | 30.24 (một mình) | P6 |
| `test_luot_chi_dung_duoc_tu_ngu_canh_co_dau_cua_dung_goc_ban_chep_bi_tu_choi` | 4 | 35.73 (một mình) | P6, C8.4 |
| `test_luot_cua_quan_ly_ghi_dong_xem_vao_so_bo_nao_minh_bang_chinh_ngu_canh_cua_minh` | 4, 11 | 35.73 (một mình) | P6, C8.4 |
| `test_sau_moi_luot_may_chu_khong_giu_giao_dich_nao_ket_noi_khac_don_duoc_tep_wal` | 11 | 35.73 (một mình) | P8 |
| `test_T1_2_doi_ten_bo_nao_o_dia_chi_than_tieu_de_o_moi_duong_khong_doc_ra_mot_chu_cua_bo_nao_khac` | 4, 11, 39 | 35.79 | P6, C8.4, F23 |
| `test_may_chu_that_o_cong_trong_ngau_nhien_nhan_websocket_that_va_nhan_dien_tung_tin` | 39, 61 | 30.24 (một mình) | P6 |
| `test_cua_zalo_bot_qua_cua_vao_nguoi_o_nhieu_bo_nao_chon_bang_lenh_ngan_va_ra_dung_cap_o_tung_bo_nao` | 93, 159, 202 | 35.79 | P6, C8.4 |

`kiem_thu\p01\khung\test_quet_cua_vao.py` (5 bài: `test_10a_...`, `test_10e_ten_cua_tang_duoi_...`, `test_10f_may_chu_khong_nhap_...`, `test_10f_ham_cong_khai_...`, `test_10e_cac_bai_quet_tu_thay_thu_muc_moi_...`): cả năm mang `cau=[4, 11]`, `ma=["35.73"]` (một mình), `nguyen_ly=["P6"]`.

**Sau phiên này, tính cả nhãn thật đã đề nghị ở bàn giao 1.10a, 1.10b, thứ bộ gác lát 1.10 và bảng phủ đòi mà VẪN CHƯA có bài nào nhận:**
- Bài: `T1.26` (chỗ cắm, bước 4, phiên 1.10d).
- Câu ở mục 4 phiếu: **120** (link tạm, gõ mã xác nhận), **193** (việc trên máy khi anh vắng), **198** và **221** (trình duyệt theo lịch khi anh vắng). Không bước nào của bốn phiên 1.10 làm việc của bốn câu này. Phiên 1.10d: gắn vào bài hợp nghĩa nếu có, không thì thêm dòng hoãn ở mục 4 dưới đây.
- Mã LỚN: **30.14** (khoá cho AI ngoài, bước 6, phiên 1.10d) chưa có bài nào, kể cả bài mang riêng. 30.24 và 35.73 đã có bài mang riêng (của 1.10b và của phiên này).
- Mã NHỎ: 33.67 và 35.60 theo dòng hoãn đề nghị của 1.10b. 30.15 nay có hai bài của phiên này (trần theo định danh và theo địa chỉ ở cửa web; phần "token API sai" của mã đó thuộc bước 6).
- Đã có bài nhận: câu 4, 11, 39, 61, 83, 93, 159, 202, 219, 220, 251; P6, P8, C8.4, F23; bài T1.2, T1.9, T1.25. Câu 93, 159 chỉ được nhận qua bài cửa Zalo Bot ở cửa vào (chưa có kênh Zalo thật, Phần sau): điều phối xem có chấp nhận không.

## 4. Dòng hoãn đề nghị (khuôn `dung\hoan.tsv`; em không sửa tệp đó)

```
cau	120	1.10	lát 1.10 không có bước nào làm link tạm hay gõ mã xác nhận; cổng ngoài mới chỉ nghe ở 127.0.0.1	262	Phần 13 (đường hầm) và lát thẻ xác nhận
cau	193	1.10	lát 1.10 không có lệnh máy; việc trên máy khi anh vắng chưa có gì để thử ở khung máy chủ	262	Phần lệnh máy và Phần 14 (ngăn)
cau	198	1.10	lát 1.10 không có trình duyệt riêng của Zero; chưa có gì để thử ở khung máy chủ	262	Phần trình duyệt theo lịch
cau	221	1.10	như câu 198: trình duyệt khi anh vắng lúc chưa có ngăn chưa có code nào ở lát này	262	Phần trình duyệt theo lịch
```

Bốn dòng trên chỉ cần khi phiên 1.10d không có bài hợp nghĩa cho các câu đó. Phần siết an toàn dưới đây CHƯA làm và không có mã bài, mã câu riêng để ghi thành dòng hoãn (T1.2 và các câu của nó đã có bài, bộ gác sẽ báo "hoãn thừa"): ghi vào danh sách hở.
- 10i nửa sau: bài "sau một lần bỏ chữ có kết nối khác đang đọc thì lần ghi kế dồn được tệp WAL" chưa viết. Đề nghị cho câu "ai gọi lại, sau bao lâu": không cần ai gọi lại; mỗi lượt đóng kho của nó, Sổ vết tự dồn ở lần ghi kế.
- 10e: bài quét "tệp ngoài bốn thư mục tầng dưới không đụng tên gạch dưới của chúng" chưa viết (phiếu ghi là đề nghị). Khi viết phải kê ngoại lệ đang có: `loi\may_chu\khoi_dong.py` đọc `so._so_vet` (bàn giao 1.10a mục 11).
- 10f: bài quét "mọi đường đọc nội dung gọi `mo_xem` trước và điền `ThuXem` từ dòng thật" chưa viết: lát này chưa có đường đọc nội dung nào. Lát có đường đầu tiên viết.
- 9k: người có trong sổ bị từ chối (đã khoá, xin bộ não không có vai) KHÔNG đếm vào trần, nên một phiên thật vẫn làm thêm được dòng từ chối. Em chọn vậy để người thật bấm nhầm không bị khoá ngoài cửa cả giờ. Cửa khách công khai chưa có trần riêng.
- Bước 7: thân không phải JSON, thân lồng quá 6 tầng, thân JSON trên 1 MiB (bị từ chối), tin WebSocket dạng nhị phân: khung không gom mã bộ não ở các chỗ đó.

## 5. Lệnh thử tay

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Ở cửa sổ khác: `curl -i http://127.0.0.1:7801/vao/toi` phải ra 403 và `{"detail":"Zero chưa mở cho anh chị ở cửa này."}`; `curl -i -X POST http://127.0.0.1:7802/vao/da-thay-bao-xem` cũng 403. Chưa thử tay được nhánh "đã vào": chưa có màn đăng nhập (lát 1.11) nên chưa có cách nào lấy bánh phiên ngoài bài. Em KHÔNG chạy tay ba lệnh trên trong phiên này; nhánh máy chủ thật em chỉ chạy qua bài `test_may_chu_that_...` (cổng trống ngẫu nhiên, Chủ và phiên do bài gieo). Chạy riêng bài đó: `uv run --locked pytest kiem_thu/p01/khung/test_cua_vao.py -k may_chu_that -q`.

## 6. Chỗ tự chọn

- **Người dùng thấy, CHỜ ĐIỀU PHỐI nhận hoặc đổi:** câu `CAU_CHON_BO_NAO` = "Anh chị đang ở nhiều bộ não. Hãy chọn một bộ não."; hằng `CAU_CHUA_MO` chuyển chỗ định nghĩa sang `cua_vao.py`, chữ giữ nguyên của 1.10b; ba con số của `Tran`.
- Khuôn mã phiên web: 43 chữ (32 byte ngẫu nhiên, `secrets.token_urlsafe(32)`). Lát 1.11 phải sinh mã phiên đúng khuôn này, không thì cửa vào không hỏi Sổ người.
- Tên bánh phiên `zero_phien`, tiêu đề `X-Zero-Bo-Nao`, `X-Zero-Can`, `X-Zero-Bo-Nao-Co`; mã 409 cho "cần chọn bộ não".
- `ai_duoc_vao` có `tai_may` kèm tên khác: `tai_may` là điều kiện THÊM (phải tại máy VÀ đúng cấp), cách đọc chặt nhất.
- `Khung.cua_vao` giữ đúng hợp đồng của 1.10b (`await cua_vao(kết nối, dòng Duong)`), nay trả lượt; lệnh chạy đưa `cua_vao_web(CuaVao(loi))`.
- `KetQua` và `Luot` không phát ngữ cảnh ở ô công khai nào: lấy bằng `luot.nguoi()`, lượt đóng rồi thì từ chối.
- Mọi `TuChoi` lọt ra từ hàm của đường thành 403 câu chưa mở. Lát sau muốn câu riêng thì tự bắt trong hàm của đường.
- Địa chỉ nguồn cho trần ở cổng ngoài là địa chỉ của kết nối; sau đường hầm nó luôn là 127.0.0.1 (uvicorn không tin `X-Forwarded-For`). Phần 13 quyết lại.

## 7. Điều 1.10d và lát 1.11 phải biết

- **Viết một đường đòi người:** khai `ai_duoc_vao` là `da_dang_nhap` hay tên cấp; trong hàm: `luot = luot_cua(request)`, `ng = luot.nguoi()`, chỉ dùng `ng.bo_nao`; cần Sổ vết bộ não thì `luot.so_vet()`, cần quyền xem thì `luot.quyen_xem()`. Không cất `ng` hay `luot` ở đâu. WebSocket: `with await luot_cua_tin(ws, tin) as luot:` cho từng tin.
- **Lát 1.11:** sau `mo_phien` đặt bánh `zero_phien` (HttpOnly, SameSite=Strict) bằng mã phiên 43 chữ; phiên mới mở trong cơn dội của người lạ (trần tổng đã chạm) sẽ bị chặn tới giờ sau, vì cửa vào chưa từng nhận nó: nếu cần, thêm ở `CuaVao` một hàm ghi nhận định danh vừa mở phiên. `cham_phien` của lối đăng nhập chưa ai gọi: cửa vào không cầm lối đăng nhập, lát 1.11 quyết ai chạm phiên.
- **Bài quét 10a** kê đúng một tệp được gọi ba hàm nhận dấu hiệu: `loi/may_chu/cua_vao.py`. Lát kênh thêm tệp cửa vào của mình thì phải sửa hằng `CUA_VAO` của `test_quet_cua_vao.py`, có điều phối duyệt.
- **1.10d, chỗ cắm:** đường tệp tĩnh cũng qua bảng khai (lời 1.10b). Khoá cho AI ngoài (bước 6) nên đi qua `CuaVao.luot("khoa_ai", ...)` chứ không tự hỏi Sổ người (bài quét 10a sẽ đỏ).
- **Tầng ghi nay 44 giây** (trước phiên: 30 giây; trần 60, ngưỡng dùng nhãn `cham` là 55). Phiên 1.10d thêm bài thì xem giờ; ứng viên gắn `cham`: `test_10e_cac_bai_quet_tu_thay_thu_muc_moi_...` (chép cây code) và `test_10f_may_chu_khong_nhap_...` (mở một tiến trình python).
- `tinh_trang().nhan_lenh_ra_ngoai` vẫn chưa ai đọc: lát này chưa có lệnh ra ngoài nào.
- Bài dùng đồ dùng `tg` trong `test_cua_vao.py` (`tg.dung()`, `tg.them(ten, cap)`, hàm `goi`, `noi_ws`).

## 8. Chưa làm, chưa chắc

1. 10i nửa sau, bài quét tên gạch dưới (10e), bài quét `mo_xem` (10f): mục 4.
2. Chưa chạy tay trên cổng 7801, 7802 (mục 5).
3. Chưa có bài cho thân không phải JSON mang mã bộ não (mục 4).
4. Khách thử của Starlette (bài của 1.10b) vẫn báo hai cảnh báo cũ; không liên quan phiên này.

## 9. Kết quả chạy thật

Trước khi ghi git: `uv run dung/kiem.py ghi`: "178 passed, 2 warnings in 42.57s", "Tầng ghi: xanh trong 44.1 giây (trần 60).", "Tầng ghi: bài của bộ gác và của lát 1.10: 178 bài (kiem_thu/p01/gac, kiem_thu/p01/kho, kiem_thu/p01/khung, kiem_thu/p01/kho_du_lieu/test_khoa_loi.py)." Tầng ghi chạy lại qua móc ở mỗi lần ghi git, đều qua.

Kết quả tầng `lat` và băng phát lại: mục 10, điền sau khi bàn giao này vào git.

## 10. Kết quả tầng `lat` và băng phát lại (chạy trên `e57068a`, sau khi bàn giao vào git)

- `uv run dung/kiem.py lat 1.9`: "1766 passed, 2 skipped, 2 warnings in 72.82s (0:01:12)", "Tầng lat: xanh trong 74.0 giây (trần 600).", "Bảng phủ tới lát 1.9: 85 mục đã tới, 1135 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.9: xanh (74.2 giây)." Các bài quét của Phần 1 (lát 1.6, 1.7, 1.9) đều xanh với code mới; không bài cũ nào đỏ, không bài cũ nào bị sửa.
- `uv run dung/kiem.py lat 1.10`: "2 failed, 1764 passed, 2 skipped, 2 warnings in 71.40s (0:01:11)", "Bảng phủ tới lát 1.10: 98 mục đã tới, 1122 mục chưa tới, 0 mục hoãn, 16 chỗ đỏ.", "Lát 1.10: đỏ (72.8 giây)." Hai bài đỏ: `kiem_thu/p01/gac/test_gac.py::test_kho_that_qua_bo_gac` ("Left contains 37 more items", tức 16 dòng bảng phủ cộng 21 dòng của bộ gác lát như bàn giao 1.10b mục 9) và `kiem_thu/p01/kho/test_phu.py::test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do`. Cả hai chỉ vì nhãn của lát còn thiếu (bài của ba phiên còn mang nhãn tạm); không bài nào hỏng vì code. Nguyên 16 dòng đỏ của bảng phủ, y như sau phiên 1.10b:
  - "ĐỎ lát 1.10: bài T1.2 chưa có", "ĐỎ lát 1.10: bài T1.9 chưa có", "ĐỎ lát 1.10: bài T1.25 chưa có", "ĐỎ lát 1.10: bài T1.26 chưa có"
  - "ĐỎ câu 4: bài T1.2 chưa có", "ĐỎ câu 11: bài T1.2 chưa có", "ĐỎ câu 39: bài T1.2 chưa có", "ĐỎ câu 61: bài T1.25 chưa có", "ĐỎ câu 83: bài T1.25 chưa có", "ĐỎ câu 251: bài T1.9 chưa có"
  - "ĐỎ P6: bài T1.2 chưa có", "ĐỎ C8.4: bài T1.2 chưa có", "ĐỎ F23: bài T1.2 chưa có"
  - "ĐỎ mã 30.14: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "ĐỎ mã 30.24: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "ĐỎ mã 35.73: lát 1.10 đã tới mà chưa có bài mang nhãn ma"
- Em KHÔNG gọi lại `gac.gac_lat(kho, "1.10")` để chép 21 dòng của bộ gác lát; con số 37 khớp với 16 cộng 21 của phiên 1.10b, nên em coi là cùng 21 dòng đó (mục 9 bàn giao 1.10b), chưa đọc tận mắt từng dòng.
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tầng ghi qua móc ở cả ba lần ghi git của phiên: "Tầng ghi: xanh trong 44.7 giây (trần 60)." (179 bài), "Tầng ghi: xanh trong 39.2 giây (trần 60)."
- Tiến trình: sau phiên không còn tiến trình python hay uv nào của Zero (em kê dòng lệnh của mọi tiến trình python, uv trên máy: chỉ còn của Javis, Apex và một MCP của Javis, đều có từ trước). Cổng 7801, 7802 không ai nghe. Cổng 7777 đang do Javis nghe; em không đụng. Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`, `D:\ZeroThuTay`; mọi dữ liệu của bài ở thư mục tạm của pytest.

## 11. Số lần gọi công cụ

Khoảng 35.
