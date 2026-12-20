---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.9e (lát 1.9, bước 15: dấu niêm trên ngữ cảnh người)

Phiên này chỉ làm bước 15 của `phieu-1-9-so-nguoi-cap-bo-nao.md`, chạy TRƯỚC 1.6e theo quyết định của điều phối, không dùng gì của 1.6e. Hai nhịp đều xong, mỗi nhịp một lần ghi git, tầng ghi và tầng lat xanh. Có năm điểm chờ điều phối ở mục 7.

## 1. Tệp đã đụng

Sản phẩm:
- `loi\hop_dong\m1_nguoi.py`: ô `dau`, hàm `dong_dau`, `kiem_dau`, máy tính dấu `_may_dau` (khoá nằm trong biến kín).
- `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`: nhận hàm `niem` do bài đưa.
- `loi\kho\mo.py`: `can_nguoi` kiểm dấu; bốn hàm mở công khai ghi kiểu tham số.
- `loi\vet\so.py`: `_chu` kiểm dấu; `vi_sao`, `xoa_chu`, `rut_gon` ghi kiểu tham số.
- `loi\nguoi\so.py`: đóng dấu ở bốn chỗ; kiểm dấu ở `_duoc_doi`, `_tra_lai`, `dat_bo_nao_mac_dinh`, `theo_bo_nao`; chín hàm ghi kiểu tham số.
- `loi\nguoi\xem.py`: `mo_xem`, `_can_nguoi` kiểm dấu; hai hàm ghi kiểu tham số.

Bài:
- Mới: `kiem_thu\p01\nguoi\test_dau_niem.py` (7 bài, nhịp một), `kiem_thu\p01\nguoi\test_dau_niem_tung_tang.py` (8 bài kể cả hai ca kho thật và kho thử, nhịp hai).
- Sửa: `kiem_thu\conftest.py`, `kiem_thu\p01\kho_du_lieu\conftest.py`, `test_mo_kho.py`, `kiem_thu\p01\rac\conftest.py`, `kiem_thu\p01\vet\conftest.py`, `kiem_thu\p01\nguoi\conftest.py`, `test_cong_mot_ngan.py`, `test_nhan_dien.py`, `test_xem.py`, `kiem_thu\p01\hop_dong\test_hop_dong_truong.py`.

KHÔNG đụng `loi\kho\cau_hinh.py` dù có trong mục 7: `ghi_cau_hinh` đã gọi `can_nguoi` từ lần ghi thứ hai, nên có kiểm dấu mà không cần sửa. Không đụng `loi\kho\rac.py`, `kho_khoa.py`, `doi_khuon.py` (ngoài mục 7): cả ba đã gọi `can_nguoi` ở dòng đầu.

## 2. Đã làm, theo từng gạch của bước 15

1. **Hợp đồng M1.** `NguCanhNguoi` thêm ô `dau: Chu | None = None`. `dong_dau(ngu_canh)` trả ngữ cảnh cùng các ô kèm dấu; `kiem_dau(ngu_canh)` từ chối thứ không đúng kiểu `NguCanhNguoi` (lớp con cũng từ chối), dấu trống, dấu sai. Dấu là HMAC-SHA-256 trên JSON xếp khoá của MỌI ô trừ `dau`. Khoá 32 byte từ `secrets.token_bytes`, sinh ở lần dùng đầu, nằm trong biến kín của `_may_dau`; module không có hàm đặt khoá, không có hàm đọc khoá, không có biến nào kiểu byte (có bài giữ). `dong_dau` không gọi `kiem`: xét đúng hợp đồng vẫn là việc của `kiem` ở tầng nhận.
2. **Sổ người là chỗ duy nhất đóng dấu.** `nhan_dien` (hai chỗ: khách và người), `theo_bo_nao`, `dung_chu_dau_tien`. `chon_bo_nao` gọi lại `nhan_dien` nên không có lời gọi riêng. `theo_bo_nao` kiểm dấu vào rồi mới đóng dấu ra (bài quét giữ thứ tự hai lời gọi trong thân hàm). Không thêm hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình.
3. **Mọi hàm nhận ngữ cảnh kiểm dấu trước.** Bảng thật ở mục 3.
4. **Bài mới theo ca người kiểm.** Mục 4.
5. **Bài quét.** Bốn bài (ba của bước 15 cộng bài `mo_phien` điều phối thêm), mục 4.
6. **Bản giả.** `SoNguoiGia(..., niem=None)` và `tao_the_gioi(luc, niem=None, **thay)`. Cây `loi\hop_dong\gia\` không có chữ `dong_dau` (bài giữ). Ngữ cảnh nền `anh_nen` được dựng lại với `dau=None` rồi đóng dấu bằng `niem` nếu có.
7. **Bài cũ.** Mục 5.
8. **Hai nhịp.** Nhịp một ghi git ở `53e96ef`, nhịp hai ở `53e2009`. Nhịp một chỉ đỏ đúng 1 bài cũ (bảng trường của hợp đồng), khớp lần thử thô của người kiểm. Vì nhịp một đã đổi hết chỗ dựng tay, bật kiểm ở nhịp hai không làm đỏ bài cũ nào.

Điều phối quyết thêm, đã làm đúng:
- `mo_phien` không nhận ngữ cảnh, không kiểm dấu; có bài quét riêng: ngoài chỗ định nghĩa chỉ tệp dưới `loi\nguoi\dang_nhap\` và `loi\may_chu\` được gọi, hôm nay không tệp nào gọi.
- `_chu` của Sổ vết, `_duoc_doi`, `_tra_lai` của Sổ người: kiểm dấu đứng trước mọi chỗ đọc ô của ngữ cảnh.
- `_canh_quet` và các bài "kho thật, cổng đóng" dùng hàm giúp có dấu thật; bài quét của 1.9d thêm phần 5 (ngữ cảnh không dấu trên kho thử).

## 3. Tầng nào đã kiểm dấu, tầng nào chưa (kê thật)

Đã kiểm, có bài chạy thật thấy từ chối với lời "dấu niêm":

| Tầng | Chỗ đặt phép kiểm | Hàm công khai đi qua |
|---|---|---|
| Mở kho | `mo.can_nguoi` | `mo_kho`, `mo_he_thong`, `mo_so_bo_nao`, `mo_rieng` |
| Thùng rác | `mo.can_nguoi` (dòng đầu của từng hàm) | `bo_vao_rac`, `lay_lai`, `liet_ke_rac`, `don_rac` |
| Kho khoá | `mo.can_nguoi` | `mo_kho_khoa`, `tao_chia`; `KhoKhoa.mo`, `KhoKhoa.cat` xét lại ở mỗi lần gọi qua `_nguoi` |
| Công cụ khôi phục | `mo.can_nguoi` | `doi_khuon.khoi_phuc_truoc_doi` |
| Cấu hình | `mo.can_nguoi` | `ghi_cau_hinh` từ lần ghi thứ hai |
| Sổ vết | `SoVetThat._chu` | `vi_sao`, `xoa_chu`, `rut_gon` |
| Quyền xem | `QuyenXem.mo_xem`, `QuyenXem._can_nguoi` | `mo_xem`, `dat_cho_chu_xem` |
| Sổ người | `_duoc_doi` | `moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo`, `khoa_nguoi`, `thu_hoi_cua_vao`, `tao_bo_nao` |
| Sổ người | trong thân hàm | `dat_bo_nao_mac_dinh`, `theo_bo_nao`; `_tra_lai` (quyền xem gọi) |

Chưa kiểm, và vì sao:
- `SoNguoiThat.mo_phien`: nhận mã người, không nhận ngữ cảnh (điều phối quyết). Xác thực là việc của lát 1.11.
- Cây bản giả `loi\hop_dong\gia\`: theo chữ bản gốc, ngữ cảnh của bản giả được trống dấu và chỉ dùng với bản giả, nên hàm bản giả không kiểm. Ba hàm bản giả có ghi kiểu `NguCanhNguoi` (`TheHoiGia.doc_the`, `TheHoiGia.bam`, `SoViecGia.tao_viec`) và các hàm của thế giới giả nhận ngữ cảnh không ghi kiểu (`ghi_tin`, `luot`, `chay_luot`). Bài quét để cả cây này đứng ngoài, đổi lại giữ rằng cây đó không nhập `sqlite3`, `loi.kho`, `loi.vet`, `loi.nguoi`.
- Mười ba dòng khai giao diện trong hợp đồng M2 tới M8 và `ngan.py` (Protocol, thân chỉ có dấu ba chấm): không có code để kiểm. Bản thật của M2 tới M7 chưa có; khi có thì bài quét bắt hàm nào ghi kiểu `NguCanhNguoi` mà không kiểm.
- Hàm bên trong (tên bắt đầu bằng gạch dưới) nhận ngữ cảnh SAU khi hàm công khai đã kiểm: `mo._duoc_mo`, `mo._mo_tep`, `SoVetThat._dong_cua`, `SoNguoiThat._con_mo`, `_doi_quyen`, các hàm `_` của `rac.py`. Chúng không tự kiểm lại.
- `mo.Kho` là lớp dữ liệu thường: code cùng tiến trình dựng tay được một `Kho` mang ngữ cảnh bất kỳ. Kho khoá xét lại bằng `can_nguoi` nên chặn (có bài). `SoVetThat(kho, ...)` không đọc ô `nguoi` của kho khi ghi; tôi KHÔNG soát hết mọi chỗ đọc `kho.nguoi` trong `rac.py`.
- `SoVetThat.bao(muc, nguoi, ...)` và `ghi`: theo hợp đồng M8 không nhận ngữ cảnh; tôi không soát thân hàm `bao`.

## 4. Đường vượt rào: bài nào tái hiện, đã thấy đỏ rồi xanh

Đã chạy tệp bài nhịp hai TRƯỚC khi bật kiểm: 6 bài đỏ (`DID NOT RAISE TuChoi`), 2 bài quét xanh sẵn. Sau khi bật: xanh hết.

- **NÊN SỬA 1, phần còn lại của L1 và L2** (ngữ cảnh dựng tay mang mã Chủ kèm cấp chu, hay mã Quản lý thật kèm đúng cấp): `test_ngu_canh_dung_tay_bi_tu_choi_o_tung_tang_vi_thieu_dau`, chạy trên kho thật và kho thử. Chín kiểu ngữ cảnh vượt rào nhân 27 lời gọi (mọi hàm ở bảng mục 3). Mỗi lần đòi lời từ chối có chữ "dấu niêm" và chụp mọi bảng của kho hệ thống, sổ bộ não, tệp cấu hình, tên tệp dưới gốc: không đổi. Chín kiểu: bản chép mọi ô của ngữ cảnh thật không dấu; mã Chủ với phiên bịa; mã Quản lý thật đúng cấp đúng phiên; mã Quản lý thật kèm dấu chép của Chủ; dấu bịa đúng dạng; ngữ cảnh thật bị sửa ô `bo_nao`, `tai_may`, `phien`, `nguoi` sau khi đóng dấu. Đối chứng: cùng lời gọi với ngữ cảnh thật không tầng nào kêu về dấu, 13 tầng chạy tới cùng.
- **Hai đường của điểm C1** (`theo_bo_nao`, `dat_bo_nao_mac_dinh` làm chỗ xin dấu thật): `test_theo_bo_nao_khong_rua_ngu_canh_dung_tay_thanh_ngu_canh_co_dau`, trên kho thử nơi cổng một ngăn không chặn Chủ. Bốn kiểu, hai bộ não; không ngữ cảnh nào được trả lại, bảng `bo_nao_mac_dinh` không đổi.
- **Ngữ cảnh thật bị sửa một ô**: nằm trong hai bài trên, và ở tầng hợp đồng `test_dau_la_hmac_tren_moi_o_con_lai_va_sua_mot_o_la_hong` sửa lần lượt TỪNG ô (bài đòi danh sách ô thử bằng đúng mọi ô của kiểu trừ `dau`, thêm ô mới mà quên là đỏ).
- **Kho khoá trên `Kho` dựng tay**: `test_kho_khoa_tren_mot_kho_dung_tay_cung_kiem_dau`.
- **Bài quét của 1.9d** (`test_cong_mot_ngan.py`, phần 5 mới): trên kho thử, mọi hàm công khai của Sổ người và quyền xem nhận người, đưa ngữ cảnh không dấu hay dấu của người khác: không hàm nào chạy tới cùng, sổ không đổi.
- **Bốn bài quét trên mọi thư mục sản phẩm** (cùng cách chọn thư mục với bài quét lát 1.7):
  - `test_quet_ham_cong_khai_nhan_ngu_canh_ma_khong_kiem_dau`: hàm công khai có tham số ghi kiểu `NguCanhNguoi`, hoặc thân có `type(x) is NguCanhNguoi`, hoặc là hàm của `loi\kho\` có tham số tên `nguoi`, phải gọi `kiem_dau` thẳng hay qua hàm khác của chính tệp đó, hay qua năm hàm của `mo.py` (bài giữ rằng năm hàm này dẫn tới `kiem_dau`). Bài đòi thấy đủ 27 hàm bản gốc kê tên, và tự thử trên mã mẫu thiếu kiểm.
  - `test_quet_chi_so_nguoi_goi_ham_dong_dau`: ngoài `m1_nguoi.py` và `loi\nguoi\so.py` không tệp sản phẩm nào có chữ `dong_dau`; trong Sổ người chỉ bốn chỗ gọi.
  - `test_quet_tep_san_pham_khong_nhap_kiem_thu`.
  - `test_quet_chua_tep_nao_goi_mo_phien`.

## 5. Bài cũ đã đổi và vì sao

Chỉ đổi cách dựng ngữ cảnh, không đổi điều bài đòi, không bỏ bài nào:
- `kho_du_lieu\conftest.py`, `rac\conftest.py` (đồ dùng `tao_nguoi`), `vet\conftest.py` (`nguoi_bia`): `NguCanhNguoi(...)` thành `ngu_canh(...)` của `kiem_thu\conftest.py`. Mọi bài của lát 1.6, 1.7, 1.8 lấy ngữ cảnh qua ba chỗ này.
- `kho_du_lieu\test_mo_kho.py` dòng 37 (ngữ cảnh cấp lạ `trum`): đóng dấu, để bài vẫn thử "sai hợp đồng thì từ chối" chứ không xanh nhờ thiếu dấu.
- `nguoi\test_cong_mot_ngan.py`: hai chỗ dựng tay (bài L1 dòng 148, `_canh_quet`) và `dataclasses.replace(s.anh, tai_may=False)` thành `doi_o`; thêm phần 5 vào bài quét.
- `nguoi\test_xem.py`: `_nc_tay` và ngữ cảnh khách. Các bài L2 vẫn thử việc tra lại sổ và cổng một ngăn bằng ngữ cảnh có dấu thật.
- `nguoi\test_nhan_dien.py` dòng 181: Quản lý tự nâng `cap="chu"`, nay đóng dấu lại để bài vẫn thử "sổ không coi người đó là chủ".
- `nguoi\conftest.py`, `vet\conftest.py`: thế giới giả có Sổ người thật hay Sổ vết thật nhận `niem=niem`.
- `hop_dong\test_hop_dong_truong.py`: bảng trường của `NguCanhNguoi` thêm `dau?: chu`. Đây là bài duy nhất đổi ĐIỀU ĐÒI, vì hợp đồng thêm ô theo bước 15.

Không đổi `hop_dong\mau_hop_dong.py` dòng 202: mẫu đó chỉ đi qua bài của hợp đồng, không tới tầng thật.

## 6. Chỗ tự chọn kỹ thuật

- Tên: `dong_dau`, `kiem_dau`; tham số của bản giả tên `niem` để cây bản giả không có chữ `dong_dau`.
- Chuỗi đem ký: JSON xếp khoá của `xuat` từng ô; đúng sai và số không lẫn nhau. Có khoá `threading.Lock` quanh lần sinh khoá.
- Băng một ngày mẫu: ô `dau` không vào vân tay sổ vì không sổ nào của thế giới giả giữ ngữ cảnh người. Có bài giữ: phát băng không dấu, có dấu thật, và với một hàm đóng dấu khác hẳn ra cùng vân tay. Không sửa băng, không phải xử gì ở chỗ ghi. Lưu ý cho lát sau: `xuat` của `chung.py` CÓ xuất ô `dau`; cơ chế nào sau này ghi nguyên một `NguCanhNguoi` xuống sổ sẽ ghi cả dấu. Hôm nay không có chỗ nào như vậy.
- Bài nhập hàm giúp bằng `from kiem_thu.conftest import ngu_canh, doi_o, niem` (kiểu đã có ở các lát).
- Nhãn bài mới: `T1.1`, lát 1.9, câu 3, 4, 11, nguyên lý P6. Bảng mục 5 trang chi tiết để trống cột nhãn cho 1.9e.

## 7. Chờ điều phối

1. **Bản gốc vênh.** `goc-ky-thuat.md` mục 2 đòi ô `dau`, nhưng khối Kiểu của M1 ở mục 6 (quanh dòng 489) và dòng 374 chưa có `dau?`. Tôi làm theo mục 2 và sửa bảng trường của bài; bản gốc cần thêm dòng.
2. **"Không sót hàm nào" với bản giả và dòng khai giao diện.** Bài quét cho cây `loi\hop_dong\gia\` và hàm thân rỗng đứng ngoài (mục 3). Nếu điều phối muốn chặt hơn thì phải nới mục 7 cho các tệp bản giả khác.
3. **Bài quét không chứng minh được "trước khi làm gì"**: nó chỉ thấy hàm CÓ gọi phép kiểm. Thứ tự do bài chạy thật giữ (27 lời gọi, sổ không đổi).
4. **Hàm của `loi\kho\` có tham số tên `nguoi`** được coi là nhận ngữ cảnh. Lát sau thêm hàm tầng kho nhận mã người dưới tên `nguoi` sẽ đỏ, phải đổi tên tham số hoặc xin thêm vào `TEN_LA_MA` của bài.
5. **`loi\kho\cau_hinh.py`**: không sửa, không ghi kiểu tham số (xem mục 1).

## 8. Hở đã nhận, ghi lại

- Dấu không có hạn (bản gốc đã nhận): ngữ cảnh đã đóng dấu của người vừa bị khoá hay hạ cấp còn mở được sổ bộ não tới khi tiến trình khởi động lại. Sổ người và quyền xem thì tra lại sổ nên chặn ngay. Không tự thêm hạn.
- Code cùng tiến trình CỐ Ý vẫn lấy được khoá (đọc biến kín của `_tinh_dau`) hay gán đè `kiem_dau`. Kín hẳn chờ Phần 14.
- Khoá theo tiến trình: ngữ cảnh không đi được sang tiến trình khác; công cụ chạy riêng (khôi phục khi lõi tắt) phải tự nhận diện qua Sổ người của nó.

## 9. Để lại cho phiên sau

- Lượt kiểm an toàn lại: soát các chỗ đọc `kho.nguoi` trong `rac.py` với một `Kho` dựng tay, và thân `SoVetThat.bao`.
- Lát 1.10, 1.11: cửa vào gọi `nhan_dien` mỗi lượt, không giữ ngữ cảnh qua lượt; tệp gọi `mo_phien` phải nằm dưới `loi\nguoi\dang_nhap\` hoặc `loi\may_chu\`.
- Lát 3.1: hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình (điều kiện ở NKT mục 2). Hôm nay chỉ thế giới giả có `anh_nen`, do hàm của bài đóng dấu.
- Từ lát 2.1: bản thật của M2 tới M7 ghi kiểu `NguCanhNguoi` cho tham số và gọi `kiem_dau`; bài quét tự bắt.
- 1.6e không bị phiên này đụng tới.

## 10. Kết quả chạy thật

- `uv run dung/kiem.py ghi`: `1534 passed`, "Tầng ghi: xanh trong 36.1 giây (trần 60)" (trước phiên: 1519 bài, khoảng 32 giây).
- `uv run dung/kiem.py lat 1.9`: `1534 passed in 35.44s`, "Tầng lat: xanh trong 36.2 giây (trần 600)".
- `uv run python kiem_thu\bang\phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Số lần gọi công cụ: khoảng 33.
