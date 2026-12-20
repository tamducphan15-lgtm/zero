# Bàn giao phiên nối 1.6g (lát 1.6; đóng L1, L2 và S1 của lượt kiểm an toàn thứ năm)

Ngày 20/12/2026. Ba lần ghi git của code và bài, theo nhóm: `ae02fca` (L1), `d1f86bb` (S1), `ea9b6fc` (L2 cùng hai chỗ nhỏ và bài nhiều luồng). Không viết tên tắt của cơ chế giữ chìa của Windows ở tệp, lệnh hay lời ghi git nào; móc an toàn không chặn lần nào. Mọi bài dùng chìa giả của bài kho khoá (`giu_chia_gia`), dữ liệu chỉ ở `tmp_path`.

Tệp đã đụng, đều trong `loi\kho\` và `kiem_thu\p01\kho_du_lieu\`:
- Sửa: `loi\kho\mo.py`, `chia.py`, `kho_khoa.py`, `khoa_loi.py`. Mới: `loi\kho\doi\khoa\0003_ma_rieng.sql`.
- Bài mới: `test_lot_luot_nam.py` (11 ca). Bài sửa: `conftest.py`, `test_mo_kho.py`, `test_kho_khoa.py`, `test_khoa_loi.py`, `test_kho_thu.py`, `test_doi_khuon_0002.py`.
- KHÔNG đụng `loi\nguoi\`, `loi\vet\`, `loi\hop_dong\`, và không phải đụng bài của `kiem_thu\p01\nguoi\`, `rac\`, `vet\`: không tệp sản phẩm hay bài nào ở đó gọi tên đã đổi (đã grep `mo_khoa_cho_loi`, `khoa_con_cua_loi`, `khoa_loi`, lời gọi `mo_kho` với loại `khoa`, `doc_chia`, `tao_chia_tep`).

## 1. Từng đường: chặn ở đâu, bài nào

### L1. Người thường cầm kết nối thô của kho khoá qua `mo.mo_kho`

Chặn ở `loi\kho\mo.py`:
- `mo_kho` công khai từ chối loại `khoa` với MỌI ngữ cảnh, kể cả cấp chu (ngay sau phép kiểm người).
- Lối có người thành `mo._mo_khoa(noi, nguoi, *, tao=False)`, luật cũ giữ nguyên (dấu niêm đúng gốc, cấp khach không mở, chỉ cấp chu tạo). Chỉ `kho_khoa.py` gọi (`mo_kho_khoa`, `tao_chia`).
- `mo_khoa_cho_loi` thành `mo._mo_khoa_cho_loi`. Chỉ `khoa_loi.py` gọi. Tên công khai cũ không còn ở `mo` lẫn `khoa_loi` (trước đây `khoa_loi.mo_khoa_cho_loi` cũng là một tên công khai do lệnh nhập).
- `LOAI_KHO` vẫn có `khoa` (loại kho vẫn tồn tại, chỉ là không mở bằng hàm công khai).

Bài (đỏ trước khi sửa: 4 ca đỏ):
- `test_L1_ham_mo_cong_khai_tu_choi_loai_khoa_voi_moi_nguoi_...` (hai ca: kho thật, kho thử): đúng ca người kiểm. Code tự dựng `NoiDuLieu(gốc, thư mục chìa)`, gọi `mo.mo_kho(noi, nc, "khoa", "khoa")` với Thành viên, Chỉ hỏi, Quản lý, Chủ, khách, ở hai bộ não, có và không cờ tạo; nếu cầm được thì đọc bản mã rồi `DELETE FROM khoa` như người kiểm. Trước khi sửa: 18 lời gọi cầm được, bảng bị xoá trắng. Nay không lời gọi nào cầm được, bảng y nguyên, khoá con vẫn lấy được.
- `test_L1_kho_khoa_van_mo_duoc_bang_ham_cua_kho_khoa_va_loi_gach_duoi_...`: đối chứng đường đúng, và luật của `_mo_khoa`.
- `test_quet_chay_that_khong_ten_cong_khai_nao_cua_tang_kho_tra_kho_loai_khoa_hay_ket_noi_toi_khoa_sqlite`: mở rộng bài của 1.6f. Duyệt MỌI mô-đun của `loi\kho\` (lấy bằng `pkgutil`, nên mô-đun thêm sau cũng bị quét; hôm nay: `cau_hinh`, `chia`, `doi_khuon`, `kho_khoa`, `khoa_loi`, `loi`, `mo`, `noi`, `quyen_tep`, `rac`), mọi hàm và lớp công khai (kể cả tên nhập lại từ mô-đun khác của tầng kho), và mọi hàm công khai của vật chúng trả về (ví dụ `KhoKhoa.cat`, `mo`, `soat`). GỌI THẬT với nơi dữ liệu thật đã cài khoá của lõi, ngữ cảnh đủ năm cấp, loại `khoa`, đường `khoa.sqlite` và tệp chìa, một `Kho` hệ thống thật. Vật trả về bị coi là lọt nếu là, hay mang ở ô công khai, một `Kho` loại khoa do `mo.py` mở hoặc một kết nối có tệp tên `khoa.sqlite`. Bài còn đòi các tên chính có lời gọi chạy tới đích (không xanh vì mọi lời gọi đều ném lỗi).
- Bài quét theo tên của 1.6f (`test_quet_moi_thu_muc_san_pham_...`) nay giữ thêm: `_mo_khoa` chỉ ở `mo.py`, `kho_khoa.py`; `_mo_khoa_cho_loi` chỉ ở `mo.py`, `khoa_loi.py`; tên công khai cũ không còn ở tệp sản phẩm nào.

Hai điều phải biết:
- **Một ngoại lệ kê đích danh trong bài quét: `mo.noi_tho`.** Hàm nối trần nhận một đường tệp bất kỳ, nên `noi_tho(noi.khoa)` vẫn trả kết nối tới `khoa.sqlite`. Đây là hở ĐÃ NHẬN có tên trong danh sách hở (trang chi tiết bản sửa 6, dòng "Nối thẳng tệp SQLite; `noi_tho` cùng `doc_chia`", nhóm 1, hạn Phần 14). Em không đổi tên hàm này vì danh sách hở gọi nó bằng tên. Bài đòi tập tên lọt bằng ĐÚNG `{"mo.noi_tho"}`: thêm một tên lọt mới là đỏ, và nếu sau này đóng `noi_tho` thì bài cũng đỏ để người sửa gỡ ngoại lệ. CHỜ ĐIỀU PHỐI nếu muốn đổi `noi_tho` thành tên gạch dưới ngay (ba chỗ gọi, đều trong `loi\kho\`).
- **Ô `nd` của `Kho` các loại khác (hệ thống, bộ não, ngăn riêng) GIỮ là ô công khai, đúng thiết kế:** ai có quyền mở kho đó thì được cầm kết nối, tầng trên (Sổ người, Sổ vết, thùng rác) chạy SQL qua nó. Bài quét không xét các loại này. `KhoKhoa` không có ô công khai nào dẫn tới `Kho` hay kết nối (ô `_kho`, `_nd` gạch dưới, như 1.6f để lại).

### L2. Gốc thứ hai ghép với thư mục chìa thật

Chặn ở ba chỗ:
- `loi\kho\doi\khoa\0003_ma_rieng.sql` (bước đổi khuôn mới của loại `khoa`): bảng `ma_rieng` một dòng, mã 32 chữ số mười sáu sinh bằng `randomblob(16)` ngay trong bước đổi (kho mới: lúc tạo tệp; kho khuôn cũ: lúc lên khuôn), có CHECK khuôn và ba trigger cấm sửa, cấm xoá, cấm dòng thứ hai.
- `mo.py`: `_mo_tep` đọc mã vào ô mới `Kho.ma_rieng` (chỉ kho khoá; kho khác để rỗng). Không có đúng một mã đúng khuôn thì `KhoLa`.
- `chia.py`: dòng dấu TRONG khối được gói nay là `[chế độ, đường của kho thử hoặc rỗng, mã riêng]`, khuôn dấu số 2. `tao_chia_tep(duong, che_do, goc_that, ma_kho)` và `doc_chia(duong, che_do, goc_that, ma_kho)`: chìa chỉ bóc khi mã trong tệp chìa bằng mã của kho đang mở; lệch hay sai khuôn thì `ThieuChia`. Dấu `thu` vẫn so cả đường như cũ. Hai hàm `goi`, `boc` không đổi một dòng. Bên gọi (`KhoKhoa._chia`, `tao_chia`, `khoa_loi.py`) lấy mã từ `Kho` mà `mo.py` đã mở.

Bài (đỏ trước khi sửa):
- `test_L2_goc_thu_hai_ghep_voi_thu_muc_chia_that_cung_ma_chu_cung_ma_bo_nao_khong_boc_duoc_chia`: đúng ca người kiểm. Gốc thật có Sổ người THẬT, khoá của lõi do đường tạo lần đầu ghi, khoá chung, token bộ não, token riêng mang `chu_tai_khoan`. Gốc thứ hai có Sổ người thật riêng, CÙNG mã Chủ và mã bộ não, trỏ vào thư mục chìa thật. Trước khi sửa, bài lấy ra đúng ba giá trị thật và khoá con của gốc thật (đỏ ở "DID NOT RAISE"). Nay mở khoá, lấy khoá con, cất khoá mới đều `ThieuChia`; `soat` kê mọi mã; `tao_chia` và lần cài đặt thứ hai vào thư mục chìa đó bị từ chối; tệp chìa và mọi khoá của gốc thật y nguyên. Bước 1 và bước 4 của người kiểm (lấy, đặt bản mã qua `.nd`) đã gãy từ L1 nên bài tự đọc, tự ghi thẳng tệp trong `tmp_path` thay cho hai bước đó, để lớp chặn của tệp chìa được chứng minh riêng, không dựa vào L1.
- `test_L2_ma_rieng_cua_kho_khoa_sinh_mot_lan_...`: khuôn và trigger của mã; mở lại không đổi mã; mỗi tệp một mã; mã nằm trong khối đưa cho hàm gói; đọc chìa với mã của kho khác, mã sai khuôn, tệp chìa khuôn dấu số 1 đều `ThieuChia`; tệp kho khoá khuôn 0002 lên khuôn mới nhận đúng một mã.
- Giữ xanh, không đổi điều đòi: `test_kho_that_doi_sang_thu_muc_khac_giu_thu_muc_chia_thi_kho_khoa_van_mo` (câu 248: tệp kho mang mã đi theo nên vẫn mở), `test_kho_thu_doi_di_...` (câu 237), `test_goc_thu_ghep_voi_thu_muc_chia_cua_goc_that_...`.

**Đường "chép cả `khoa.sqlite` thật sang gốc giả rồi trỏ thư mục chìa thật" (đã xét, có bài giữ sự thật):** bản chép mang mã thật nên chìa bóc được. Em xếp nó vào hở ĐÃ NHẬN "mở thẳng tệp dữ liệu trên đĩa": muốn làm phải đọc được tệp `khoa.sqlite` thật (không tên công khai nào của tầng kho đưa tệp đó hay kết nối của nó, trừ `noi_tho` đã nhận) và dùng được thư mục chìa. Tầng kho không phân biệt được nó với việc dời hay khôi phục kho thật sang thư mục khác, là điều câu 248 bắt phải chạy. Hai lớp vẫn chặn một phần, bài `test_L2_chep_ca_tep_kho_khoa_that_sang_goc_khac_...` giữ cả ba ý:
- gốc mang tên kho thử không nhận tệp kho thật (bảng năm ô, `KhoLa`);
- trong tiến trình mà lối khởi động đã lấy một khoá con thì bản chép, vì cùng mã riêng, không lấy lại được việc đó (chốt S1 xét cả theo mã riêng của kho);
- việc lối khởi động CHƯA lấy thì bản chép lấy được: bài khẳng định đúng sự thật này, để ai đổi thì thấy.
Chặt hơn nữa thì cần chốt "một tệp chìa chỉ phục vụ một gốc trong một tiến trình" ở `chia.py` (người kiểm có nêu). Em KHÔNG làm vì lời giao chỉ bảo ghi rõ; CHỜ ĐIỀU PHỐI.

### S1. `khoa_con_cua_loi`: mỗi việc chỉ lấy một lần

Chặn ở `loi\kho\khoa_loi.py`: sổ kín `_DA_LAY` cùng khoá luồng. Mỗi gốc (đường thật) và mỗi tệp kho khoá (mã riêng), mỗi việc chỉ trả MỘT lần trong một tiến trình; lần hai `TuChoi`. Sản phẩm không có hàm đặt lại.

Bài (đỏ trước khi sửa):
- `test_S1_moi_viec_chi_lay_khoa_con_mot_lan_...`: lối khởi động lấy bốn việc; sau đó cùng `NoiDuLieu`, hay `NoiDuLieu` tự dựng lại từ cùng đường, đều bị từ chối cả bốn việc, lời từ chối không lộ khoá; gốc khác có chốt riêng; lời gọi hỏng (mất chìa) không tiêu mất lần lấy; mô-đun không có tên công khai nào ngoài ba hàm.
- `test_S1_nhieu_luong_cung_xin_mot_khoa_con_...`: sáu luồng cùng xin, đúng một luồng được; lối đặt lại là của bài.
- Lối đặt lại của bài: `lay_lai_khoa_con()` ở `kiem_thu\p01\kho_du_lieu\conftest.py` (GÁN ĐÈ CỦA BÀI, như `khoi_dong_lai` của lát 1.9).

Chưa làm: bài KHÔNG tái hiện trọn ca "cắt hai dòng cuối sổ vết rồi ký lại mốc" của người kiểm (cần Sổ vết thật có ký của lát 1.8); bài chỉ chứng minh điều kiện cần của ca đó đã mất: sau lối khởi động, không lấy lại được `ky_moc_vet`.

## 2. Hai chỗ nhỏ của `cai_dat_khoa_loi_lan_dau`

- **Tạo `khoa.sqlite` trong thư mục con của gốc người khác: ĐÃ ĐÓNG.** `_mo_khoa_cho_loi` với cờ tạo từ chối khi một thư mục cha của gốc đã có `he_thong.sqlite` hay `khoa.sqlite`. Bài `test_cai_dat_khong_tao_kho_khoa_trong_thu_muc_con_cua_mot_goc_da_co_kho` (đỏ trước khi sửa), hai ca cha, hai độ sâu, không tệp nào sinh ra ở gốc con lẫn thư mục chìa.
- **Chiếm trước thư mục chìa của một gốc chưa cài: KHÔNG đóng, kê lại.** Tệp chìa chưa có thì tầng kho không biết thư mục chìa đó "của gốc nào"; ai ghi được tệp vào thư mục chìa cũng làm được điều tương tự bằng cách tạo thẳng một tệp. Chỉ làm được trước khi có Chủ, hậu quả là gốc A cài đặt bị từ chối "đã có tệp chìa" (hỏng to, không lọt khoá). Cách gỡ tại máy: xoá tệp chìa lạ rồi cài lại.

## 3. Bài "xanh mà chưa chứng minh điều tên nói" (thuộc `kiem_thu\p01\kho_du_lieu\`)

- Mục 1 của người kiểm (bài 1.6f chỉ xét `khoa_loi`): bài quét chạy thật ở trên.
- Mục 4 ("hai lần chạy cùng lúc chỉ một lần ghi được", chưa có bài): thêm `test_nhieu_lan_cai_dat_chay_cung_luc_thi_dung_mot_lan_ghi_duoc_...`, sáu luồng xuất phát cùng lúc bằng `Barrier`, bốn gốc, mỗi luồng tự mở tự đóng kết nối, `join` có giới hạn 30 giây.
  - **ĐIỀU BÀI TÌM RA: lời đó SAI trước phiên này.** Khi sáu luồng thật sự xuất phát cùng lúc, kết quả là KHÔNG lần nào xong: các luồng đua nhau ở bước tạo tệp và đổi khuôn trong `_mo_tep` (ngoài giao dịch ghi), ra `KhongMo`, `KhoLa`, `DoiHong` và cả `PermissionError` lọt nguyên dạng. Người kiểm chạy sáu luồng thấy đúng là do các luồng không xuất phát cùng lúc.
  - Sửa: `cai_dat_khoa_loi_lan_dau` chạy nối tiếp trong một tiến trình (khoá luồng `_CHOT_CAI`). Nay mỗi gốc đúng một lần xong, năm lần `TuChoi`, một dòng, một tệp chìa. Lời chú của hàm đã sửa cho đúng.
  - CÒN HỞ, chưa có bài: hai TIẾN TRÌNH cài đặt cùng lúc vẫn có thể cùng hỏng và để lại một `khoa.sqlite` dở (không dòng nhận mặt), sau đó mọi lối mở ném `KhoLa` cho tới khi xoá tay tệp dở. Xem mục 6 cho lát 1.10.
- Mục 2, 3, 5 của người kiểm thuộc lát 1.9, 1.8 và phiếu 1.10: không đụng.

## 4. Bài cũ đổi, từng chỗ và lý do (không bài nào bị làm yếu hay bỏ)

Đổi cách gọi theo tên mới (L1):
1. `test_mo_kho.py::test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi_khong_co_mac_dinh`: luật đổi. Trong tên CÔNG KHAI nay chỉ còn một lối không người; bài đòi `mo.mo_khoa_cho_loi` không còn là tên công khai, rồi vẫn xét chữ ký của `mo._mo_khoa_cho_loi` như cũ.
2. `test_mo_kho.py`, bài cấp khach với kho hệ thống (dòng khoảng 194): tạo kho khoá bằng `mo._mo_khoa`; giữ lời đòi `mo.mo_kho(..., "khoa", "khoa")` từ chối khách và thêm `mo._mo_khoa` cũng từ chối khách.
3. `test_kho_khoa.py`, ba chỗ (`test_thu_muc_chia_qua_loi_noi_...`, `test_thu_muc_chia_de_trong_...`, bài khách cầm kho trần): `mo.mo_kho(..., "khoa", "khoa")` thành `mo._mo_khoa(...)`, lỗi mong đợi không đổi.
4. `test_doi_khuon_0002.py`, `test_kho_thu.py`: hàm giúp `_mo` mở kho khoá bằng `mo._mo_khoa`.
5. `test_khoa_loi.py`: 10 chỗ `mo.mo_khoa_cho_loi` thành `mo._mo_khoa_cho_loi`; bảng `duoc` của bài quét đổi tên và thêm `_mo_khoa`.

Vì S1:
6. `test_khoa_loi.py::_bon_khoa`: gọi `lay_lai_khoa_con()` trước khi lấy (các bài so khoá con trước và sau một thao tác). Lời "gọi lại không đổi" của `test_bon_khoa_con_...` vẫn được chứng minh qua hai lần lấy có đặt lại.

Vì L2:
7. `test_khoa_loi.py::test_mat_chia_lech_chia_hay_dong_bi_sua_...`: luật đổi. Tệp chìa của một lần cài đặt khác nay bị từ chối lúc bóc (`ThieuChia`) thay vì hỏng ở bước giải (`KhongGiaiDuoc`). Thêm một ca để vẫn giữ nhánh `KhongGiaiDuoc`: tệp chìa đúng dấu, đúng mã riêng mà chìa bên trong khác.
8. `test_khoa_loi.py::test_tep_chia_mang_dau_thu_so_ca_duong_dau_that_chi_so_dau`, `test_kho_thu_doi_di_...`, `test_bon_khoa_con_...`; `test_kho_khoa.py::test_windows_chua_co_cach_giu_chia_...` (nhánh Linux): `doc_chia`, `tao_chia_tep` nhận thêm mã riêng (đọc bằng hàm giúp `ma_kho_khoa` của `conftest.py`); bài dấu thêm hai ca "đúng dấu, đúng đường, mã của kho khác".
9. `test_khoa_loi.py::test_khoa_loi_khong_co_ten_cong_khai_nao_...`: trong lệnh trả, tên `kho` nay được đứng trước ba ô dấu (`che_do`, `goc`, `ma_rieng`).

## 5. Chỗ tự chọn kỹ thuật

- Mã riêng nằm ở bảng riêng `ma_rieng`, không phải cột mới của `ve_kho`: các bài của bước 0002 ghim đúng bốn cột và ba trigger của `ve_kho` cho cả bốn loại kho, và `_so_nhan_mat` dùng chung. Bảng riêng có trigger chặt như `ve_kho` và không đụng ba loại kho kia.
- Mã sinh bằng `randomblob` trong tệp đổi khuôn, không phải bằng code: một chỗ sinh cho cả kho mới lẫn kho khuôn cũ, và code không có lệnh nào ghi bảng này. Mã không phải bí mật.
- Khuôn dấu của tệp chìa lên số 2; tệp chìa khuôn số 1 không bóc nữa. Hôm nay không có tệp chìa thật nào (Windows chưa có cách giữ chìa) nên không có gì phải chuyển. Hệ quả phải biết: một kho khoá khuôn 0002 đã có khoá và tệp chìa khuôn 1 (nếu có ở máy Linux nào) sẽ không mở được khoá sau khi lên khuôn; em không viết bước chuyển.
- Chốt S1 đặt ở đúng lúc TRẢ, sau khi đã dẫn được khoá: lời gọi hỏng không tiêu mất lần lấy, và lỗi thật (`ThieuChia`, `KhoLa`...) không bị lời từ chối của chốt che. Chốt xét theo đường thật của gốc và theo mã riêng của kho.
- `Kho` thêm một ô công khai `ma_rieng` (chỉ để tầng kho đưa cho `chia.py`).
- Nhãn bài: L1 và bài quét dùng `T1.16` với nhãn mở kho của tệp `test_khoa_loi.py`; L2 dùng `T1.16` với câu 237, 248; S1, chỗ nhỏ và bài nhiều luồng dùng `T1.36`. Tất cả `lat="1.6"`.

## 6. Điều phiên sau phải biết

**Lát 1.10 (bước cài đặt, lối khởi động):**
- Tên mới: không có `mo.mo_khoa_cho_loi`; `mo.mo_kho` từ chối loại `khoa`. Lát 1.10 không cần hai tên gạch dưới: chỉ gọi ba hàm của `khoa_loi.py`.
- **Khoá con chỉ lấy MỘT LẦN mỗi việc mỗi tiến trình.** Lối khởi động lấy cả bốn việc ở đúng một chỗ, giữ trong bộ nhớ, rồi chia cho Sổ người, Sổ vết, tầng đăng nhập. Lời gọi thứ hai ném `TuChoi`.
- **Lời dặn cũ của bàn giao 1.6f nay phải đổi:** "bước cài đặt nên thử `khoa_con_cua_loi` trước; lấy được thì bỏ qua bước tạo" sẽ TIÊU MẤT lần lấy của việc đó. Hai cách đúng: bước cài đặt chạy ở tiến trình riêng với lối khởi động; hoặc bước cài đặt gọi thẳng `cai_dat_khoa_loi_lan_dau` và coi `TuChoi` "đã có tệp chìa" là dấu hiệu đã cài, rồi để lối khởi động lấy khoá. `soat_kho_khoa_luc_khoi_dong` không tiêu lần lấy nhưng trả rỗng cả khi kho chưa có dòng nào, nên không dùng làm phép thử "đã cài".
- Bài của lát 1.10 cần lấy nhiều lần thì nhập `lay_lai_khoa_con` từ `kiem_thu\p01\kho_du_lieu\conftest.py`; không thêm hàm đặt lại vào sản phẩm.
- Bước cài đặt chỉ được chạy MỘT tiến trình (xem mục 3). Nếu thấy `KhoLa` ở một gốc chưa từng cài xong, có thể là `khoa.sqlite` dở của hai tiến trình đua nhau.
- Gốc dữ liệu không được nằm trong một thư mục đã có `he_thong.sqlite` hay `khoa.sqlite`: đường tạo lần đầu từ chối.
- Mã riêng của kho: đi theo tệp `khoa.sqlite`. Khôi phục `khoa.sqlite` từ sao lưu thì vẫn dùng được tệp chìa cũ. MẤT tệp `khoa.sqlite` rồi tạo tệp mới thì tệp mới mang mã khác: tệp chìa cũ không bóc cho nó và `tao_chia` từ chối vì đã có tệp chìa. Đây là cùng ca "cần lệnh cứu" mà người kiểm đã hỏi (câu hỏi 3), nay thêm một lý do.
- Các lời dặn còn lại của bàn giao 1.6f mục 6 (siết bài quét xuống hai tệp, bỏ câu "hôm nay chưa có tệp nào dưới `loi\may_chu\`", các lỗi phải dừng) vẫn nguyên.

**Phiên 1.6e (giữ chìa):**
- Vẫn chỉ thay thân `goi`, `boc`. Khối đưa cho `goi` nay dài hơn khoảng 35 byte (dòng dấu thêm mã riêng); vẫn là một khối byte dài tuỳ ý, không đổi byte nào.
- Đừng đụng `_ghep_dau`, `_tach_dau`, `_ma_kho_dung`, `tao_chia_tep`, `doc_chia`. Hai hàm sau nay có tham số thứ tư `ma_kho`.
- Bỏ chìa giả: thêm `test_lot_luot_nam.py` vào danh sách tệp phải xoá dòng nhập `giu_chia_gia` (mục 7 phiếu 1.6 chưa kê tệp này cho 1.6e: CHỜ ĐIỀU PHỐI thêm vào phiếu). Bài `test_L2_ma_rieng_...` bọc `chia.goi` để chép khối đầu vào, chạy được với hàm gói thật.
- Chạy lại bằng chìa thật: cả tệp `test_lot_luot_nam.py` (L1, L2, S1), cùng nhóm đã kê ở bàn giao 1.6f.

**Phiên 1.9 sau này:**
- `loi\nguoi\` không gọi tên nào đã đổi; không có gì phải sửa. Sổ người vẫn KHÔNG nhập `khoa_loi`; khoá băm, khoá mã hoá đăng nhập và hàm ký vẫn do bên gọi đưa.
- Bài của lát 1.9 cần `Kho` trần của kho khoá (hiện không có) thì dùng `mo._mo_khoa` trong bài, không dùng `mo.mo_kho`.
- Thiết kế mốc neo (1.8f): sau lối khởi động, code khác trong tiến trình không lấy lại được `ky_moc_vet` bằng `khoa_con_cua_loi`. Nhưng ai gọi TRƯỚC lối khởi động, hay dùng hở đã nhận `noi_tho` cùng `doc_chia`, vẫn dẫn được khoá: mốc neo vẫn không nên chỉ dựa vào chữ ký này.

## 7. Điểm chờ điều phối

1. Danh sách hở ở `sua-thiet-ke-6.md` và trang chi tiết cần sửa chữ (em không được đụng `phieu\`, `goc\`): S1 đã đóng theo phương án A; dòng "hai gốc thật dùng chung một thư mục chìa" nay được chặn bằng code qua mã riêng (lần cài thứ hai bị từ chối, kho khoá khác không bóc được chìa), phần còn lại là đường chép cả tệp, thuộc "mở thẳng tệp trên đĩa".
2. `goc\goc-ky-thuat.md` chưa có chữ nào về mã riêng của kho khoá, khuôn dấu số 2 của tệp chìa, và chốt "mỗi việc lấy một lần". Code đi trước bản gốc ở ba điểm này theo lời giao của phiên; cần bổ sung bản gốc.
3. `mo.noi_tho`: đổi thành tên gạch dưới hay giữ tới Phần 14.
4. Chốt "một tệp chìa một gốc trong một tiến trình" ở `chia.py`: làm hay không.
5. Hai tiến trình cài đặt cùng lúc: nhận là luật vận hành (một tiến trình), hay cần khoá giữa tiến trình.
6. Thêm `test_lot_luot_nam.py` vào dòng tệp của 1.6e ở mục 7 phiếu 1.6.

## 8. Chưa thử, chưa chắc

- Chìa thật (việc của 1.6e); nhánh Linux của tệp chìa và quyền 600.
- Hai tiến trình cài đặt cùng lúc (chỉ thử luồng).
- Bài quét chạy thật chọn giá trị tham số theo TÊN tham số, tối đa 48 bộ mỗi tên: một hàm công khai mới có tên tham số lạ sẽ chỉ được gọi với vài vật chung, có thể không tới đích. Bài quét theo tên của 1.6f vẫn là lớp giữ thứ hai.
- Chưa có lượt kiểm an toàn nào soát ba chỗ sửa này.

## 9. Kết quả chạy thật (trên `ea9b6fc`)

- `uv run dung/kiem.py ghi`: "1663 passed, 2 skipped in 40.73s", "Tầng ghi: xanh trong 41.5 giây (trần 60)". Hai bài bỏ qua là hai bài `ngan_8_3` trên ổ D. Trước phiên: 1652 xanh, 2 bỏ qua; thêm 11 ca.
- `uv run dung/kiem.py lat 1.6`: "Bảng phủ tới lát 1.6: 44 mục đã tới, 1156 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (43.6 giây)."
- `lat 1.7`: "Bảng phủ tới lát 1.7: 49 mục đã tới, 1151 mục chưa tới, 0 chỗ đỏ.", "Lát 1.7: xanh (43.4 giây)."
- `lat 1.8`: "Bảng phủ tới lát 1.8: 64 mục đã tới, 1136 mục chưa tới, 0 chỗ đỏ.", "Lát 1.8: xanh (43.5 giây)."
- `lat 1.9`: "Bảng phủ tới lát 1.9: 85 mục đã tới, 1115 mục chưa tới, 0 chỗ đỏ.", "Lát 1.9: xanh (43.8 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tệp bài mới chạy riêng bốn lần liền: 11 xanh cả bốn lần, khoảng 2 giây. Không bài nào phải gắn nhãn `cham`. Không để lại tiến trình nào; mọi kết nối kho trong bài đều đóng.

Số lần gọi công cụ: khoảng 32.

## Phiên ngắn 1.6h (lượt kiểm an toàn thứ sáu: `ATTACH`, ba tên gạch dưới, chốt tệp chìa)

Ngày 20/12/2026. Lần ghi git của code và bài: `407bb20`. Tệp đụng: `loi\kho\mo.py`, `chia.py`, `kho_khoa.py`, `khoa_loi.py`, `doi_khuon.py`; bài `test_lot_luot_nam.py`, `test_khoa_loi.py`, `test_kho_khoa.py`, `conftest.py` của `kiem_thu\p01\kho_du_lieu\`. Không đụng `loi\nguoi\`, `loi\vet\`, `loi\hop_dong\`, và không phải đụng bài của `nguoi`, `rac`, `vet`: đã grep, ngoài `loi\kho\` và bài kho dữ liệu không tệp nào gọi `noi_tho`, `doc_chia`, `tao_chia_tep`, và không tệp nào dùng `ATTACH`, `DETACH`, `VACUUM`. Không viết tên tắt của cơ chế giữ chìa; móc an toàn không chặn lần nào.

**Sửa câu của phần trên:** câu "còn đúng một ngoại lệ là `mo.noi_tho`" ở mục 1 KHÔNG đủ. Ô `nd` của bất kỳ `Kho` nào từng tới được `khoa.sqlite` bằng `ATTACH`. Xem V1 dưới đây.

### Từng ca: chặn ở đâu, bài nào (6 ca mới, cả 6 đỏ trước khi sửa)

- **V1 ca 1, Chỉ hỏi `ATTACH` kho khoá rồi `DELETE FROM k.khoa`; ca 3, Thành viên `ATTACH` `he_thong.sqlite` đọc bảng `nguoi`.** Chặn ở `mo.py`, hàm mới `_cam_gan_tep_khac`, gọi trong `_mo_tep` cho MỌI lối mở (bốn loại kho, cả hai lối riêng): bộ xét lệnh của SQLite từ chối `ATTACH`, `DETACH`; trần số kho gắn thêm bằng 0. Bài `test_V1_khong_ket_noi_nao_cua_kho_gan_duoc_tep_kho_khac_...` (kho thật và kho thử; sổ bộ não của Chỉ hỏi, Thành viên, Quản lý, ngăn riêng, kho hệ thống của Chủ): gắn bằng tham số, bằng chữ viết thẳng, gắn tệp rỗng, gắn bộ nhớ, `DETACH main`, `VACUUM INTO`, `VACUUM main INTO` đều bị từ chối; bảng khoá y nguyên.
- **V1 ca 2, Thành viên đọc mã riêng và dòng loi qua `ATTACH`, gọi `chia.doc_chia` ra chìa thô, dẫn ra khoá ký mốc.** Gãy ở hai lớp độc lập: `ATTACH` bị từ chối; và `chia.doc_chia`, `chia.tao_chia_tep`, `mo.noi_tho` thành `_doc_chia`, `_tao_chia_tep`, `_noi_tho` (mô-đun `chia` chỉ còn hai hàm công khai `goi`, `boc`). Bài `test_V1_thanh_vien_khong_doc_duoc_ma_rieng_va_dong_loi_qua_ATTACH_...` chạy lại nguyên chuỗi của người kiểm: trước khi sửa chuỗi chạy tới cuối và ra khoá.
- **V2, `ATTACH` rồi `VACUUM k INTO` chép kho khoá sang gốc giả.** Bộ xét lệnh thấy được `VACUUM INTO` (SQLite làm nó bằng một lệnh gắn tệp bên trong) nên từ chối; `VACUUM` trần cũng bị từ chối theo, tầng kho không dùng. Bài `test_V2_VACUUM_INTO_khong_chep_duoc_kho_khoa_va_ban_chep_bang_duong_khac_gay_o_buoc_boc_chia`: lệnh chép bị từ chối, không tệp nào sinh ra; rồi bài chép thẳng tệp (thay cho mọi đường chép còn lại) và đòi gốc giả gãy ở bước bóc chìa: mở khoá chung, khoá bộ não, bốn khoá con đều `ThieuChia`, gốc thật vẫn mở.
- **Chốt "một tệp chìa một gốc trong một tiến trình"** ở `chia.py` (`_DA_BOC`, có khoá luồng, đặt trong `_doc_chia` sau khi đã bóc được): tệp chìa đã bóc cho (đường thật của gốc, mã riêng) thì gốc khác hay mã khác bị `ThieuChia`. Lời gọi hỏng không đặt chốt. Bài `test_mot_tep_chia_chi_phuc_vu_mot_goc_trong_mot_tien_trinh_...`, và bài 1.6g về bản chép đổi tên thành `test_L2_ban_chep_ca_tep_kho_khoa_that_o_goc_khac_khong_lay_duoc_khoa_con_khi_goc_that_da_boc_chia_truoc` (trước đây ghi nhận bản chép còn lấy được việc chưa lấy; nay cả bốn việc gãy ở bước bóc chìa, và bỏ chốt tệp chìa đi thì vẫn gãy ở chốt S1 theo mã riêng).
- **S1, hai ca còn thiếu**, bài `test_S1_loi_khoi_dong_bo_sot_mot_viec_thi_ke_khac_lay_duoc_va_ke_khac_lay_truoc_thi_loi_khoi_dong_nhan_loi_rieng`. Lớp lỗi mới `khoa_loi.KhoaConDaLay` (lớp con của `TuChoi`, nên bài cũ không đổi). Bài GHI LẠI hai sự thật của tầng kho: việc lối khởi động bỏ sót thì code khác lấy được; ai lấy trước thì được, bên tới sau nhận `KhoaConDaLay`.
- **Bài quét chạy thật** đổi tên thành `test_quet_chay_that_ten_cong_khai_cua_tang_kho_khong_tra_kho_loai_khoa_va_khong_ket_noi_nao_gan_duoc_tep_kho_khac`: không còn ngoại lệ nào (`HO_DA_NHAN` rỗng); với MỌI `Kho` và kết nối mà một tên công khai trả ra, bài chạy thử `ATTACH` tới `khoa.sqlite` và `he_thong.sqlite` của gốc, phải bị từ chối; bài đòi phép thử đó đã thật sự chạy trên kết nối của `mo_kho`, `mo_he_thong`, `mo_so_bo_nao`, `mo_rieng`, `mo_he_thong_cho_so_nguoi`. Lời chú nói thẳng điều bài KHÔNG chứng minh (xem dưới).

### Phải nói thẳng: đây là lớp "không nên", không phải "không thể"

- Người cầm kết nối trần tự gỡ được cả hai lớp bằng lời gọi của chính kết nối: `nd.set_authorizer(None)` rồi `nd.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 10)`. Sau đó `ATTACH` chạy lại như cũ. Em không có cách nào trong tệp được đụng để cấm hai lời gọi đó trên một `sqlite3.Connection`. Lớp này chặn code vô ý và code bị lừa chạy một câu SQL, không chặn code cố ý.
- Đóng hẳn là việc bỏ kết nối trần khỏi tay tầng trên trước lát 2.10, như điều phối đã ghi.
- Ba tên gạch dưới cũng chỉ là "không nên" theo quy ước; cái giữ là bài quét theo tên (bảng `duoc` của `test_khoa_loi.py` nay có thêm `_noi_tho`, `_doc_chia`, `_tao_chia_tep`, và đòi không tệp sản phẩm nào còn dùng ba tên cũ).

### Còn hở sau phiên này

1. Gỡ bộ xét lệnh, nâng trần (trên). Sau khi gỡ: đọc bản mã và xoá, sửa dòng của kho khoá, kho hệ thống vẫn làm được; lấy chìa thô thì còn phải gọi `chia._doc_chia` (tên gạch dưới) và qua chốt tệp chìa.
2. Chốt tệp chìa và chốt S1 đều theo THỨ TỰ: bên bóc trước, lấy trước thì được. Gốc giả mang bản chép mà bóc trước thì gốc thật bị `ThieuChia` (hỏng to, có bài ghi lại). Tầng kho không biết ai là lối khởi động.
3. Việc lối khởi động bỏ sót thì code khác lấy được (có bài ghi lại).
4. `importlib.reload` trên `loi.kho.khoa_loi`, `loi.kho.chia`, `loi.kho.mo` đặt lại các chốt theo tiến trình (nay thêm một chốt nữa ở `chia.py`). Không sửa ở tầng kho; người kiểm đề nghị bài quét ở lát 1.10.
5. Bước đổi khuôn chạy TRƯỚC khi đặt bộ xét lệnh (vì nó sao bản dự phòng bằng `VACUUM INTO`): tệp đổi khuôn vẫn bị `doi_khuon._CAM` cấm `ATTACH`, `DETACH`, `VACUUM` như trước. Kết nối của công cụ khôi phục (`khoi_phuc_truoc_doi`) và của `_dau_he_thong` là kết nối trong, đóng ngay, không trả ra ngoài, không mang bộ xét lệnh.
6. Hai tiến trình cài đặt cùng lúc, chìa thật, nhánh Linux: như mục 8 phần trên.

### Bài cũ đổi (không bài nào bị làm yếu)

- `test_khoa_loi.py::test_tep_chia_mang_dau_thu_so_ca_duong_dau_that_chi_so_dau`: luật đổi. Trong một tiến trình, tệp chìa đã bóc cho gốc này không bóc cho đường khác; lời "dấu that không so đường" (câu 248) nay được chứng minh sau một lần đặt lại chốt của bài.
- `test_khoa_loi.py::test_kho_that_doi_sang_thu_muc_khac_giu_thu_muc_chia_thi_kho_khoa_van_mo`: thêm một lời đặt lại chốt của bài trước khi mở ở thư mục mới (dời kho là việc giữa hai lần khởi động).
- `test_khoa_loi.py`, `test_kho_khoa.py`, `test_lot_luot_nam.py`: 17 chỗ `chia.doc_chia`, `chia.tao_chia_tep` thành tên gạch dưới.
- `test_lot_luot_nam.py::test_L2_ma_rieng_...`: bỏ một dòng so "đường khác vẫn bóc" (nay thuộc bài chốt tệp chìa).
- Lối đặt lại của bài: `quen_tep_chia()` ở `kiem_thu\p01\kho_du_lieu\conftest.py` (GÁN ĐÈ CỦA BÀI, cạnh `lay_lai_khoa_con`).

### Điều lát 1.10, phiên 1.6e phải biết thêm

- **Lát 1.10:** bắt đúng `khoa_loi.KhoaConDaLay` ở lối khởi động, dừng hẳn và báo to. Lấy ĐỦ bốn việc trước mọi việc khác của tiến trình: việc đó cũng là lần bóc chìa đầu tiên, giữ tệp chìa cho gốc thật. Bài của lát 1.10 mở hai gốc trên cùng một thư mục chìa, hay dời gốc trong một lần chạy bài, thì dùng `quen_tep_chia()`. Mọi kết nối của kho từ chối `ATTACH`, `VACUUM`: code lát sau cần sao lưu kho thì dùng cách khác (ví dụ `Connection.backup` sang một kết nối đích), không dùng `VACUUM INTO`.
- **Phiên 1.6e:** hai hàm đọc, ghi tệp chìa nay tên `_doc_chia`, `_tao_chia_tep`; vẫn chỉ thay thân `goi`, `boc`. Đừng đụng `_DA_BOC`.
- **Sổ vết, Sổ người, thùng rác:** không dùng `ATTACH`, `VACUUM` nên không đổi gì; cả bộ bài xanh.

### Kết quả chạy thật (trên `407bb20`)

- `uv run dung/kiem.py ghi`: "1669 passed, 2 skipped in 40.46s", "Tầng ghi: xanh trong 41.3 giây (trần 60)". Trước phiên ngắn 1663, thêm 6 ca. Bộ xét lệnh không làm chậm tầng ghi.
- `lat 1.6`: "Bảng phủ tới lát 1.6: 44 mục đã tới, 1156 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (43.2 giây)."
- `lat 1.7`: "Lát 1.7: xanh (43.6 giây)." `lat 1.8`: "Lát 1.8: xanh (43.2 giây)." `lat 1.9`: "Lát 1.9: xanh (43.5 giây)." Cả ba 0 chỗ đỏ.
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Tệp `test_lot_luot_nam.py` chạy riêng ba lần liền: 17 xanh cả ba lần. Không để lại tiến trình nào; mọi kết nối kho trong bài đều đóng.

Số lần gọi công cụ của phiên ngắn: khoảng 12.
