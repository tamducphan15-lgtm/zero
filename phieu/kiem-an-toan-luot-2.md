---
type: project
created: 2026-12-20
updated: 2026-12-20
---
Đạt sau khi sửa các điểm nhỏ

# Kiểm độc lập về an toàn, lượt hai: lát 1.6 tới 1.9 của Zero sau mười một phiên sửa

**Kết luận: cả 7 nhóm đường vượt rào L1 tới L7 của lượt một đã đóng, em chạy lại từng đường và không đường nào còn lọt theo cách cũ. Nhưng em tìm ra 5 đường mới chạy được, trong đó 2 đường làm cho dấu niêm chưa giữ được điều trang tóm tắt đã nói với anh: một phần mềm con trong Zero chỉ gọi ba hàm công khai là có ngữ cảnh có dấu thật của Chủ, và ngữ cảnh do một kho thử đóng dấu dùng được trên kho thật. Cả 5 đều sửa được bằng một phiên nối ngắn (ước một phiên, bốn tệp code), không phải soạn lại. Sửa xong 4 điểm bắt buộc ở mục "Phải đóng trước lát 1.10", cộng phiên giữ chìa 1.6e anh đã định, thì dựng lát 1.10 được; không cần một lượt kiểm đủ nữa, điều phối chạy lại đúng các ca tái hiện ghi ở dưới là đủ.**

Cách kiểm: đọc toàn bộ `loi\kho\`, `loi\vet\`, `loi\nguoi\`, `loi\hop_dong\m1_nguoi.py`, các tệp đổi khuôn, báo cáo lượt một, hai trang bản sửa 5, hai báo cáo kiểm bản sửa 5, bàn giao 1.9d và 1.9e, phiếu 1.10, câu 234 tới 250. Mọi điểm ghi "đã chạy" là chạy thật trên một bản `git clone` của `D:\Zero` ở commit `8723225`, trong thư mục tạm `...\scratchpad\k2\`, bằng `python.exe` của `D:\Zero\.venv` (không dùng `uv`), đã xoá sau khi xong. `D:\Zero` sạch trước và sau (`git status` rỗng, vẫn ở `8723225`). `D:\Javis` không bị đụng. Chỗ nào chỉ đọc code thì ghi "đọc code".

Bộ bài trên bản chép: 1.533 xanh, 1 đỏ (`test_moc_git_goi_tang_ghi`: bản chép không có cài đặt `core.hooksPath`, không liên quan code). Khớp con số 1.534 của bàn giao 1.9e.

Kẻ vượt rào ở đây vẫn như lượt một: code chạy trong tiến trình lõi mà không phải Sổ người. Chưa có đường nào từ mạng tới các hàm này.

## Bảng 1. Bảy nhóm đường của lượt một (đã chạy lại từng đường)

| Nhóm | Trạng thái | Chặn ở đâu, lời lỗi |
|---|---|---|
| L1. Ngữ cảnh cấp chu lọt ra từ Sổ người | **Đã đóng theo đường cũ.** `so.kho.nguoi` nay trống; hằng `NGU_CANH_MO_SO` không còn (`AttributeError`). Ngữ cảnh `nguoi_000...0` cấp chu dựng tay: `mo_so_bo_nao`, `mo_so_bo_nao(tao=True)`, `mo_xem`, `don_rac` đều từ chối. | `loi\kho\mo.py:60` "mở kho: phải đưa ra NguCanhNguoi của người đang dùng"; `loi\hop_dong\m1_nguoi.py:321` "dấu niêm: ngữ cảnh không có dấu" |
| L2. Quyền xem tin ô `cap` | **Đã đóng.** Tự khai quan_ly hay chu, kể cả khi em đóng dấu thật cho nó để thử riêng lớp tra sổ: bị từ chối. Mã Quản lý thật đúng cấp trên kho thật: bị cổng một ngăn chặn. Kho thử: Quản lý bị hạ cấp rồi bị khoá, ngữ cảnh cũ không mở xem được nữa. | `loi\nguoi\so.py:296` `ChuaMoNgan`; `so.py:311` "cấp hay bộ não trong ngữ cảnh không khớp sổ"; `so.py:308` "đã bị khoá" |
| L3. Kho thật bị coi là kho thử | **Đã đóng.** Lối nối tên `ZeroDuLieu-thu`; đổi tên thư mục thật; chép dữ liệu thật vào thư mục tên đó; đường có `..`; tên viết hoa khác; kho thử mở bằng tên hoa hay `bo_nao\..`; lối nối `bo_nao\<mã>` sang bộ não thật; chép hay liên kết cứng tệp `so.sqlite` thật vào gốc thử; chép `he_thong.sqlite` thật vào gốc thử; chép kho hệ thống thử vào gốc tên thật; dời cả gốc thử: tất cả không mở. Dời cả gốc thật sang chỗ khác: mở, vẫn là kho thật (đúng câu 248). | `loi\kho\noi.py:46` "gốc phải là đường thật"; `mo.py:146` "kho thật không thành kho thử"; `mo.py:142`; `mo.py:190` "một thư mục trên đường tới tệp kho là lối nối" |
| L4. Kho khoá, kho hệ thống mở cho mọi ngữ cảnh | **Đã đóng** (chìa giả như bài, vì phần giữ chìa chưa có). Khách không mở kho khoá, không mở kho hệ thống; Thành viên không mở kho hệ thống; Chỉ hỏi không đọc khoá chung, không đọc và không ghi đè token riêng của người khác (cả ba cách), không ghi đè token bộ não; Quản lý bộ não khác không đọc; Chủ không đọc token riêng của người khác; không ai cất dòng `loi`. | `kho_khoa.py:179`, `mo.py:84`, `kho_khoa.py:152`, `:110`, `:124`, `:112`, `:104` |
| L5. Thùng rác | **Đã đóng.** Khách và Thành viên không bỏ được bộ não khác, không bỏ tệp của bộ não khác. Dòng `rac` sửa tay (`bo_nao='..'`, `ma='rieng'`) và dòng trỏ sang bộ não hai: `don_rac` không xoá gì, kê vào `hong`; thư mục `rieng\` và món của bộ não hai còn nguyên. | `rac.py:380`, `:385`, `:390`; `_mon_tin_duoc` ở `rac.py:131` tới `139` |
| L6. Sổ vết báo lành khi đã bị can thiệp | **Đóng phần đã hứa, còn đúng phần đã nhận là hở.** Bắt được: xoá cả dòng vết lẫn mốc; xoá hết dòng giữ mốc; bỏ chữ lén không tăng mốc; sửa một dòng giữa; xoá giữa; bỏ dòng đầu; chèn tay. Có ký thì bắt thêm: cắt đuôi rồi sửa mốc; bỏ chữ lén có tăng mốc; sửa giữa rồi tính lại cả chuỗi. `rut_gon`, `xoa_chu` nay đòi cấp chu, có sàn hạn, tự ghi vết. Còn lọt, đã nhận: đặt lại mốc cũ đã ký; xoá trắng rồi đặt mốc về số 0; mọi ca trên sổ chưa ký. Lọt thêm, cùng họ, chưa ghi: xem NÊN SỬA 2. | `loi\vet\so.py:204`, `:211`, `:213`, `:217`, `:220`, `:264`, `:457` |
| L7. Hàm che | **Đã đóng mọi ca lượt một**, trừ `secret hunter2` và `token la abc...` (không có dấu hai chấm, thuộc phần đã nhận). `password: correct horse battery staple` nay che hết; khối PEM, `ya29`, thẻ có chấm, thẻ hai dấu trắng, điện thoại chia nhóm, số bàn, chứng minh 9 số có chữ báo trước: đều che. Ô `ban_model` nay được che trước khi ghi. Ca mới sót: xem NÊN SỬA 7. | `loi\vet\che.py:62`, `:64`, `:72`, `:80`; `loi\vet\so.py:247` |

## Bảng 2. Mười lăm điểm NÊN SỬA của lượt một

| Số | Điểm | Trạng thái | Ghi chú |
|---|---|---|---|
| 1 | `NguCanhNguoi` ai cũng dựng được | **Đóng nửa** | Dựng tay thì bị chặn ở mọi tầng: em chạy 4 kiểu ngữ cảnh (mã Chủ dựng tay, bản chép bỏ dấu, đổi ô giữ dấu cũ, mã Thành viên) nhân 25 lời gọi nhân hai kho, cả 200 lần đều ra lời "dấu niêm". Nhưng ngữ cảnh có dấu thật của Chủ lấy được bằng hàm công khai: LỌT MỚI 1, 2, 4 |
| 2 | Thêm cửa cho chính anh không đòi tại máy | Đã đóng | `so.py:424`: từ cổng ngoài và từ Telegram đều bị từ chối (đã chạy). Lưu ý LỌT MỚI 1 tạo được ngữ cảnh mang `tai_may` đúng |
| 3 | Hàm ghi thẳng sổ không qua cổng | **Đóng nửa** | Có `mo_phien` công khai và bài quét. Nhưng chính `mo_phien` không xác thực gì: LỌT MỚI 1. `bang.them`, `_them_*` vẫn gọi được từ ngoài, chỉ bài quét giữ |
| 4 | Bài tự quét chỉ quét một phần | Đã sửa phần lớn | Xem bảng 3 |
| 5 | `chon_nguon` trả tài khoản cho người khác chủ | Đã đóng | `so.py:556` `ChuaMoNgan` (đã chạy) |
| 6 | Cửa không được so với cổng | Đã đóng | `so.py:109`: chỉ cửa web. Chủ ở cửa telegram kèm dấu hiệu tại máy ra `tai_may` sai; web với cổng công cụ hay thiếu chìa không là tại máy (đã chạy) |
| 7 | Cổng một ngăn mở bằng gán thuộc tính | Để ngỏ, có ghi | Gán `so._cong` vẫn mở được cổng (đã chạy). Thuộc mục "code cùng tiến trình cố ý". Phiếu 1.10 đã có bài "không nhập `loi.hop_dong.gia`" và "một nguồn `ngan_da_xong`" |
| 8 | `vi_sao`, `dong`, `tin_bao` là đường xem ngoài vết | Đã đóng | `vi_sao` chỉ cấp chu, ghi dòng xem trước khi trả (đã chạy); `dong`, `tin_bao` không còn |
| 9 | Quyền xem không xét nhóm, tin `ThuXem` | **Để ngỏ** | Phần `ThuXem` có ghi trong danh sách hở. Phần nhóm chat có người lạ: `xem.py` không đọc ô `nhom` (đọc code), và KHÔNG có trong danh sách hở. Câu hỏi 4 |
| 10 | Quyền tệp Windows không xét chủ của tệp | Đã đóng (đọc code) | `quyen_tep.py:199`; xét thêm tệp `-wal`, `-shm`, `.truoc-*`, thùng rác, cấu hình, thư mục chìa. Em không đổi chủ tệp thật để thử |
| 11 | Tệp chìa cạnh dữ liệu | Đã đóng | Thư mục chìa ngoài gốc, là đường thật, không lối nối (đã chạy). Còn một kẽ: NÊN SỬA 3 |
| 12 | Cấu hình ghi không cần người, lùi bản cũ khi bị khoá | **Đóng nửa** | Lần hai không người: bị từ chối; bị khoá thì dừng, không lùi (đọc code). Nhưng trên Windows viết tên tệp khác hoa thường là ghi được không cần người: LỌT MỚI 3 |
| 13 | Giờ do bên gọi đưa | Để ngỏ, có ghi | Đã chạy lại: `rut_gon(luc = 10 năm sau)` bỏ chữ mọi dòng; `xoa_chu` lý do `chu_xoa` với giờ 6 năm sau bỏ được chữ dòng `doi_quyen` |
| 14 | `khoi_phuc_truoc_doi` so đường bằng chữ | Đã đóng | `doi_khuon.py:79`, `:86` (đã chạy: Thành viên, đường có `..`, tệp ngoài gốc đều bị từ chối) |
| 15 | Dòng vết Sổ người nói điều không xảy ra | Đã đóng phần chính (đọc code) | Mã và sự tồn tại được kiểm trước khi ghi vết (`so.py:429` tới `435`, `:491` tới `494`). Vẫn chưa có dòng kết quả sau việc |

## Bảng 3. Bài kiểm

Mười một bài lượt một nêu:

| Bài | Đã sửa chưa |
|---|---|
| `test_cat_duoi_xoa_trang_va_mat_moc_cuoi...` | Rồi. Lưu ý nhỏ: ca "mất mốc" ở dòng 145 đổi TÊN BẢNG `vet_moc`, nên bài xanh nhờ nhánh "không đọc được sổ" chứ không nhờ luật mốc. Luật mốc được chứng minh ở các bài khác dùng `lam_rong(nd, "vet_moc")` (dòng 451, 517 tới 539) |
| `test_moc_cuoi_co_chu_ky...` | Chưa thử đặt lại mốc cũ đã ký. Khớp hở đã nhận |
| `test_khoa_gia_trong_chat_khong_toi_model_gia...` | Chưa. Bài vẫn tự gọi `che` rồi mới đưa chữ vào lượt: chứng minh hàm `che`, không chứng minh đường tới model có che. Phải có bài thật ở lát model |
| `test_don_rac_khong_bao_gio_xoa_ra_ngoai_thung_rac` | Rồi, có bài riêng cho dòng `rac` sửa tay (`test_thung_rac.py` dòng 633 tới 690) |
| `test_quet_moi_duong_va_cua_vao...` | Rồi phần lớn: thêm `mo_phien`, thêm ngữ cảnh có dấu, và bài quét theo loại của 1.9d |
| Hai bài "không biến môi trường, cài đặt nào mở được" | Rồi: có bộ rình mọi lần đọc biến môi trường, tệp, hàm cấu hình; không còn dựa vào tên do bài tự nghĩ |
| `test_ngan_da_xong_luon_sai_du_kho_co_dong_ky_dung` | Vẫn vá code đang chạy. Không tránh được trước Phần 14 |
| `test_so_nguoi_that_qua_bo_bai_hop_dong_m1` | Sửa nửa: không còn đổi cổng, chạy trên kho thật, nhưng với `ngan_da_xong` do bài gán đè |
| `test_xem.py` | Rồi: có ba bài L2 trên kho thật và ca hạ cấp rồi khoá |
| `test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi...` | Rồi cho hôm nay: quét cả `loi\`. Lát 1.10 thêm `may_chu\` thì phải mở rộng |
| Nhóm T1.36 của `test_kho_khoa.py` | Chưa: chìa trên Windows vẫn là bản giả. Chờ 1.6e |

Bài mới của mười một phiên, điều em thấy:
- **Gán đè `ngan_da_xong` của bài** (`gan_de_ngan_da_xong`, đồ dùng `xong`, `chung_xong`, `tao_the_gioi_that`): không che điều gì về chính cái cổng, vì bài về cổng không dùng nó. Nhưng nó CHE MỘT ĐIỀU: mọi bài chạy sau cổng đều để Chủ ngồi tại máy khi mời và đặt cấp, nên không bài nào thấy rằng trên kho thật, một khi ngăn xong, Chủ mời người và đặt cấp được từ Telegram và từ cổng ngoài (NÊN SỬA 1, đã chạy). Hôm nay cổng đóng nên chưa xảy ra.
- **`PRAGMA synchronous=OFF` trong bài** (`khong_cho_dia`, `vet_theo_bo_nao`): chỉ ở bài của lát 1.9. Không che luật nào; các bài soi byte trong tệp sổ và tệp WAL nằm ở lát 1.8 và không tắt chờ đĩa. Điều nó không chứng minh là dữ liệu còn sau khi mất điện, mà không bài nào của lát 1.9 nói điều đó.
- **Bài quét "hàm công khai nhận ngữ cảnh mà không kiểm dấu"** (`test_dau_niem_tung_tang.py:260`): chỉ thấy hàm CÓ gọi một hàm mang tên `kiem_dau`, `can_nguoi`, `mo_kho`..., không thấy thứ tự, không thấy hàm đó kiểm ĐÚNG ngữ cảnh nhận vào; hàm ngoài `loi\kho\` nhận ngữ cảnh qua tham số không ghi kiểu thì không bị quét. Bàn giao 1.9e đã nói hai điều đầu.
- **Bài `test_ngu_canh_dung_tay_bi_tu_choi_o_tung_tang_vi_thieu_dau`**: chứng minh đúng điều tên bài nói (em chạy lại độc lập, khớp). Điều nó không chứng minh: ngữ cảnh CÓ dấu thật lấy bằng đường khác (LỌT MỚI 1, 2). Không bài nào thử ngữ cảnh do Sổ người của gốc khác đóng dấu.
- **Bài `test_quet_chua_tep_nao_goi_mo_phien`**: giữ đúng tên. Không có bài quét tương tự cho `mo_so_nguoi` và `dung_chu_dau_tien`.
- **`test_cau_hinh.py`**: không ca nào thử tên tệp khác hoa thường hay có dấu chấm cuối (LỌT MỚI 3).
- **Bài khách xin xoá** (`test_rut_gon_vet.py:272`, `:294`): không ca nào thử mã khách bịa kèm danh sách việc (LỌT MỚI 5).

## LỌT MỚI (đã chạy cả năm)

### M1. Ngữ cảnh có dấu thật của Chủ lấy được bằng hàm công khai, không cần moi khoá
- Chỗ: `loi\nguoi\so.py:454` tới `476` (`mo_phien` nhận mã người, không xác thực gì), `:622` (`mo_so_nguoi` công khai, khoá băm do bên gọi tự đưa), `:583` (`dung_chu_dau_tien` công khai, `sinh_ma` do bên gọi đưa nên bên gọi chọn được mã Chủ), `:125` (`so.kho`, `so.so_vet` là thuộc tính công khai).
- Tái hiện, ba đường, đều chỉ dùng hàm không gạch dưới:
  1. Ngay trên kho thật: `so = mo_so_nguoi(noi, sinh_ma, b"z" * 32)`; `so.mo_phien(<mã Chủ>, DauHieu(dinh_danh="cua-sau", cong="tai_may", co_chia_tai_may=True), "máy lạ", luc)`; `so.nhan_dien("web", <dấu hiệu đó>, luc)`. Kết quả chạy: ngữ cảnh `cap=chu`, `tai_may=True`, có dấu thật. Dùng nó gọi `them_cua_vao(..., <mã Chủ>, "telegram", "tele-2", luc)`: gắn được. Từ đó ai nhắn từ Telegram đó là Chủ, mãi mãi. Vết để lại hai dòng mang tên Chủ ("Mở một phiên web", "Thêm cửa telegram").
  2. Gốc mới do kẻ gian dựng: `dung_chu_dau_tien(noi_khac, ..., sinh_ma trả đúng mã Chủ thật và mã bộ não thật, ...)`, rồi `mo_phien`, `da_thay_bao_xem`, `nhan_dien`. Ngữ cảnh ra mang mã Chủ thật, có dấu. Đem sang Sổ người THẬT: `them_cua_vao` cho chính Chủ được; `tao_bo_nao` được; `khoa_nguoi` khoá được Quản lý thật; `mo_xem` chat Thành viên được, vết ghi tên Chủ; `theo_bo_nao` được. `moi` bị cổng một ngăn chặn; `mo_xem` việc của tôi vẫn bị chặn.
  3. `dataclasses.replace(so.kho, che_do="thu")` rồi `SoNguoiThat(kho đó, ...)`: Sổ người coi kho THẬT là kho thử. Thành viên vào được kho thật qua web tại máy, mời được một Quản lý mới vào sổ thật.
- Vì sao nặng: Nền kỹ thuật mục 2 viết "một hàm nhận mã người rồi trả ngữ cảnh có dấu là trao ngữ cảnh cấp chu cho bất cứ ai cầm Sổ người", và kê `mo_phien` trong các hàm phải kiểm dấu. Code làm khác (bàn giao 1.9d điểm chờ 1 có nói). `mo_phien` cộng `nhan_dien` chính là hàm đó, tách làm hai lời gọi. Trang tóm tắt nói với anh rằng dấu "chặn được việc tự xưng là anh, kể cả khi dùng đúng mã của anh", chỉ thua phần mềm "cố ý moi khoá từ bộ nhớ". Câu đó hôm nay chưa đúng: không cần moi gì.
- Mức thật: cần code chạy trong tiến trình lõi. Chưa có đường từ mạng. Bài quét giữ rằng không tệp sản phẩm nào gọi `mo_phien` ngoài hai thư mục sắp có.
- Sửa đề nghị (phiên nối 1.9f, trước 1.10 vì 1.10 và 1.11 sẽ dựng lên chữ ký của `mo_phien`):
  1. `mo_so_nguoi` trả hai thứ: Sổ người cho mọi tầng (không có `mo_phien`, ô `kho` và `so_vet` thành ô gạch dưới), và một "lối đăng nhập" riêng mang `mo_phien`, chỉ lối khởi động cầm rồi trao cho tầng đăng nhập.
  2. `mo.py` giữ một chốt: mỗi tiến trình một gốc dữ liệu, mỗi gốc một lần `mo_he_thong_cho_so_nguoi`. Lần hai là từ chối. Đóng luôn đường 1, đường 2 và M2.
  3. `SoNguoiThat.__init__` không nhận `Kho` có `che_do` khác với thứ `mo.py` vừa trả: hoặc `Kho` hết là lớp dữ liệu sửa được bằng `replace`, hoặc Sổ người hỏi lại tệp.
  4. Bài quét cho `mo_so_nguoi`, `dung_chu_dau_tien` như đã có cho `mo_phien`; và ca tái hiện ba đường trên.

### M2. Dấu niêm không gắn với kho: ngữ cảnh của kho thử dùng được trên kho thật
- Chỗ: `loi\hop_dong\m1_nguoi.py:283` tới `299` (một khoá cho cả tiến trình, dấu chỉ phủ các ô của ngữ cảnh), `loi\kho\mo.py:55` tới `61` và `:81` tới `92` (`can_nguoi`, `_duoc_mo` không biết ngữ cảnh do Sổ người của gốc nào đóng).
- Tái hiện: tạo một kho thử ở chỗ khác, Chủ thử mang mã KHÁC HẲN Chủ thật, vào kho thử TỪ TELEGRAM (đúng nhánh câu 246, 249; `tai_may` sai). Đem ngữ cảnh thật đó gọi lên gốc THẬT trong cùng tiến trình. Kết quả chạy: `mo_he_thong` đọc được bảng `nguoi` thật; `mo_so_bo_nao` mở sổ bộ não thật, tạo được sổ bộ não mới; `bo_vao_rac` bỏ được tệp thật và CẢ một bộ não thật; `don_rac` với giờ tương lai xoá hẳn bộ não đó; `vi_sao` đọc vết thật; `rut_gon` với giờ tương lai bỏ chữ mọi dòng vết của kho hệ thống thật; `ghi_cau_hinh` ghi đè cấu hình thật. Bị chặn: mọi hàm của Sổ người thật và `mo_xem` (chúng tra lại sổ theo mã người).
- Vì sao: các tầng kho, thùng rác, Sổ vết, cấu hình chỉ nhìn ô `cap`. Sau câu 246, kho thử là nơi Chủ vào từ ngoài bằng tài khoản thử; nếu có lúc nào một tiến trình cầm cả hai gốc thì rào giữa bản thử và dữ liệu thật chỉ còn là "không ai gọi nhầm".
- Mức thật: khoá của dấu sống theo tiến trình, nên bản thử chạy ở tiến trình riêng (phiếu 1.10: cờ `--thu` là một lần chạy riêng) thì không dùng chéo được. Hôm nay không gì ép điều đó.
- Sửa đề nghị: chốt "một tiến trình một gốc" ở `mo.py` (điểm 2 của M1), kèm bài ở lát 1.10 "máy chủ không bao giờ dựng hai `NoiDuLieu`". Hoặc chặt hơn: dấu phủ thêm đường thật của gốc, `can_nguoi` nhận `noi` và so.

### M3. Ghi cấu hình không cần người, trên Windows, bằng cách viết tên tệp khác đi
- Chỗ: `loi\kho\cau_hinh.py:148` tới `150` (`da_co_cau_hinh` so tên tệp bằng chữ), `:157`.
- Tái hiện: đã có `cau_hinh.json`. Gọi `ghi_cau_hinh(goc / "CAU_HINH.JSON", {...})` không đưa người, hoặc `ghi_cau_hinh(goc / "cau_hinh.json.", {...})`. Windows coi đó là cùng một tệp; hàm thì tưởng chưa có tệp nào. Kết quả chạy: `doc_cau_hinh` trả đúng nội dung mới. Đường có `..` và lối nối tới gốc thì bị chặn.
- Vì sao: cấu hình mang mức quyền; ghi đè nó là đổi cài đặt không người, không vết.
- Sửa đề nghị: `ghi_cau_hinh` nhận `NoiDuLieu`, không nhận đường; hoặc gỡ đường thật rồi so, so tên không phân biệt hoa thường, và từ chối tên kết thúc bằng chấm hay dấu trắng. Lát 1.6 (phiên nối), vài dòng.

### M4. Dấu niêm nằm trong chữ in ra của ngữ cảnh, nhật ký không che, dựng lại là dùng được
- Chỗ: `loi\hop_dong\m1_nguoi.py:265` (ô `dau` là ô thường của dataclass), `loi\vet\che.py` (không đụng chuỗi 64 chữ số hệ 16).
- Tái hiện: `repr(ngữ cảnh)` và `xuat(ngữ cảnh)` mang đủ dấu; một dòng nhật ký `"lượt hỏng với %r"` đi qua `LocNhatKy` vẫn còn nguyên dấu; dựng lại `NguCanhNguoi` từ đúng dòng chữ đó thì qua `kiem_dau` và mở được kho hệ thống. Lời lỗi của `kiem` thì không mang dấu. Hôm nay chưa chỗ nào trong code ghi ngữ cảnh ra vết hay nhật ký (đọc code); bàn giao 1.9e có nhắc riêng phần `xuat`.
- Vì sao: dấu không có hạn, nên một dòng nhật ký hay một vết lỗi có in ngữ cảnh của Chủ là một tấm vé dùng được tới khi khởi động lại.
- Sửa đề nghị: ô `dau` khai `field(repr=False)`; `xuat` bỏ ô `dau` (hàm tính dấu vốn đã tự bỏ); thêm một dòng vào bài "dấu không lọt". Hợp đồng M1, vài dòng.

### M5. Lối `khach_xin_xoa` bỏ được chữ của dòng giữ 5 năm bằng mã khách bịa
- Chỗ: `loi\vet\so.py:402` tới `407`, `:420` tới `423`.
- Tái hiện: `xoa_chu(anh, <mã dòng doi_quyen>, luc, "khach_xin_xoa", khach=<mã khách không có thật>, viec=(<mã việc của chính dòng đó>,))`: dòng `doi_quyen` mất chữ. Cùng cách với một dòng thẻ duyệt chuyển tiền: mất chữ. Sổ vẫn lành; có dòng vết loại xoa ghi tên Chủ và mã khách bịa. Dòng không có ô `viec` (dòng của Sổ người) thì không bỏ được.
- Vì sao: Sổ vết không biết khách có thật không, cũng không biết việc có phải của khách đó không; danh sách việc do bên gọi đưa. Câu 243 ("dòng giữ 5 năm không xoá chữ trước hạn") vì vậy vô hiệu với mọi dòng có mã việc. Cần ngữ cảnh cấp chu; nhưng xem M1.
- Sửa đề nghị: tới khi lát 12.18 có hồ sơ khách và Sổ việc, lối này chỉ nhận dòng mà ô `nguoi` là đúng khách đó, bỏ tham số `viec`. Câu hỏi 2.

## NÊN SỬA

1. **Mời người, đặt cấp, gắn cửa cho người khác trên kho thật không đòi tại máy** (đã chạy với cổng do bài gán đè). `so.py:285`, `:167` tới `172`: trên kho thật `_cho_vao` không nhìn `tai_may`. Khi ngăn xong, Chủ từ Telegram mời được Quản lý; Chủ từ cổng ngoài mời, nâng lên Quản lý và gắn Telegram cho người đó. Trang chi tiết dòng 141 và trang tóm tắt ghi "chỉ anh, ở cổng tại máy, ở kho thật lẫn kho thử". Hôm nay cổng đóng nên chưa xảy ra; ai chiếm một phiên web của anh sau Phần 14 sẽ tự cấp người. Sửa: `_duoc_doi` đòi `tai_may` khi `nguoi_dich` khác Chủ, ở cả hai loại kho. Lát 1.9, một dòng và một bài. Câu hỏi 3.
2. **Sổ vết: hai ca cùng họ với hở đã nhận, chưa ghi** (đã chạy). (a) Sổ đã ký: đặt `chu_ky` của mốc về trống rồi mở Sổ vết KHÔNG đưa hàm ký: lành, ghi tiếp được (`so.py:175`, `:206`). Luật "sổ đã ký không mở khi không đưa hàm ký" chỉ giữ khi chữ ký còn đó. (b) Xoá hết dòng và mốc rồi hạ `user_version` về 2: lành; mở lại kho thì bước 0003 tự ghi lại mốc số 0. Sửa: lát 1.10 có bài "máy chủ thật không dựng Sổ vết nào thiếu hàm ký" (có ký thì ca a bị bắt, em đã chạy); ghi ca b vào danh sách hở cạnh "mốc về số 0"; phiên 1.8f neo luôn số khuôn.
3. **Kho thử dùng chung được thư mục chìa của kho thật** (đã chạy). `noi.py:50` tới `64` chỉ đòi thư mục chìa nằm ngoài gốc. `NoiDuLieu(gốc thử, thư mục chìa thật)` mở được kho khoá thử. Trang tóm tắt viết "bản thử có kho khoá và chìa riêng": code không ép, chỉ lối chạy ở lát 1.10 ép. Bản mã hoá gắn với mã, kết nối, bộ não, chủ tài khoản, không gắn với dấu kho. Sửa ở phiên 1.6e: tệp chìa mang dấu thu hay that và đường thật của gốc; lệch thì không bóc.
4. **`don_rac` nhận bất kỳ thứ gì có hàm `ghi` làm Sổ vết** (đã chạy). `rac.py:529`. Ngữ cảnh cấp chu đưa một đối tượng giả: món bị xoá hẳn, không dòng vết thật nào. Sửa: đòi `SoVetThat` trên đúng sổ đang dọn, như `QuyenXem` đã làm (`xem.py` hàm `_vet_bo_nao`). Lát 1.7.
5. **Các lối không đòi người, chỉ bài quét giữ** (đã chạy). `mo.mo_he_thong_cho_so_nguoi(noi)` rồi `kho.nd`: đọc bảng `nguoi`, đọc vết kho hệ thống; `so.kho.nd`: đổi dòng `phien` của mình sang mã Chủ rồi `nhan_dien` ra ngữ cảnh cấp chu có dấu; `KhoKhoa.nd`: người Chỉ hỏi đọc bản mã hoá của mọi dòng và xoá được token riêng của người khác; `mo.noi_tho` cộng `chia.doc_chia` giải được token riêng mà không cần ngữ cảnh nào. Tất cả thuộc mục hở "code cùng tiến trình cố ý" của trang chi tiết. Em nêu để biết rằng dấu niêm không phải cái giữ ở đây; cái giữ là bài quét. Sửa rẻ: bỏ thuộc tính `nd` công khai của `KhoKhoa`; `so.kho`, `so.so_vet` thành ô gạch dưới; bài quét của lát 1.10 mở sang `may_chu\`.
6. **`ghi` và `bao` của Sổ vết không xét ai gọi** (đã chạy qua `so.so_vet`). Ghi được dòng `doi_quyen` mang tên Chủ; gửi được tin `can_quyet` chữ tuỳ ý vào chuông của Chủ. Theo hợp đồng M8 thì đúng chữ, nhưng vết giả mang tên anh và tin báo giả là mồi lừa tốt. Đề nghị cho lát 2.x: dòng vết của người phải đi kèm ngữ cảnh có dấu của đúng người đó, trừ dòng của `zero`.
7. **Hàm che, ca mới sót** (đã chạy):
   - Ô mang tên khoá có hậu tố: `secret_key = 'a b'`, `aws_secret_access_key=...` không che (`che.py:59`: mẫu tên phải KẾT THÚC bằng chữ khoá).
   - Giá trị xuống dòng: `mật khẩu:` rồi dòng sau là mật khẩu; `password<tab>Xyz`; `Mật  khẩu :` (hai dấu trắng); `passwd Xyz`, `pw:`, `p/w:`, `mat-khau:`: không che.
   - Chữ "mật khẩu" gõ kiểu dấu tổ hợp (chuỗi chưa chuẩn hoá NFC): không che. Sửa: chuẩn hoá NFC trước khi che.
   - Khối `-----BEGIN PGP PRIVATE KEY BLOCK-----`, khoá `sk_live_...`, `glpat-...`, `curl -u admin:matkhau`, `sshpass -p`: không che.
   - Số thẻ chen dấu trắng không ngắt, gạch dưới, gạch chéo, hay xuống dòng; căn cước viết `079 123 456 789` hay có chấm; điện thoại `0912-345-678`, `84 912 345 678`, `09 1234 5678`: không che (một phần đã ghi là bắt sót).
   - Che nhầm, đã ghi: "token: 1200 vào, 300 ra", "cookie: bánh quy", "session_id: xem log", "tổng 0912 345 678 đồng".
8. **Ngữ cảnh cũ của người đã bị khoá còn mở được sổ bộ não và thùng rác** (đã chạy; hở đã nhận). Nhắc để lát 1.10, 1.11 có bài giữ "không giữ ngữ cảnh qua lượt" như đã hứa.

## NHỎ

- Xoá hay đổi tên `he_thong.sqlite` của một gốc rồi gọi `dung_chu_dau_tien`: có Chủ mới, mã tự chọn (đã chạy trên gốc thử). Cần quyền sửa tệp.
- `rac._don_mot` gọi thẳng với `Kho` của lối riêng: ghi một dòng vết "dọn thùng rác" không có thật và xoá được món bất kỳ trong `thung_rac\<bộ não>\<mã>` (đã chạy; hàm gạch dưới).
- Thành viên bỏ hội thoại của người khác vào thùng rác, khai `nguoi_tao` là mình (đã chạy). Thuộc Cửa quyền, lát 2.2.
- `mo_phien` mở phiên cho Chủ từ cổng ngoài trên kho thật mà không hỏi gì (đã chạy). Đúng thiết kế hôm nay; lát 1.11 phải là chỗ duy nhất gọi.
- Lời gọi `password="a\"b c" d`: phần sau dấu nháy thoát còn lại `b c" d`.
- `che_cay`: khoá từ điển `pass word` (có dấu trắng) không coi là ô khoá.
- Chủ từ Telegram tạo bộ não, khoá người, thu hồi cửa trên kho thật không cần tại máy (đã chạy). Siết quyền từ xa là hợp lý; tạo bộ não từ xa thì nên cân nhắc.

## Dấu niêm: trả lời từng câu hỏi

- Ai gọi được `dong_dau`: mọi code nhập được `loi.hop_dong.m1_nguoi`. Trong cây sản phẩm chỉ `loi\nguoi\so.py` gọi, bốn chỗ (dòng 361, 370, 545, 596), em grep lại, khớp bài quét.
- `nhan_dien` với dấu hiệu bịa: `KhongBietLaAi`. Xin sang bộ não không có vai: từ chối (`so.py:248`). `theo_bo_nao` sang bộ não không có vai: từ chối (`so.py:544`). `chon_bo_nao` ngoài cửa zalo_bot: từ chối. `dung_chu_dau_tien` lần hai: từ chối (`so.py:604`). `mo_phien`: LỌT MỚI 1.
- `dataclasses.replace` trên ngữ cảnh thật: mọi ô đổi là hỏng dấu (`m1_nguoi.py:323`). Lớp con: từ chối. Ô `dau` không phải chữ: từ chối.
- So dấu: dùng `hmac.compare_digest` (`m1_nguoi.py:322`), chống dò thời gian.
- Ô ngoài dấu: chỉ ô `dau`. Bài giữ điều này bằng danh sách ô lấy từ chính kiểu.
- Dấu lọt ra ngoài: LỌT MỚI 4.
- Dấu không có hạn, không gắn phiên, không gắn gốc: hai điều đầu đã nhận, điều ba là LỌT MỚI 2.
- Kho thử, nhánh Chủ vào từ mọi cửa (`so.py:219`, `:472`): chỉ theo `la_chu` của sổ. Người thử khác Chủ ở Telegram, khoá AI: `ChuaMo` (đã chạy). Chủ thử từ ngoài không mời, không đặt cấp, không gắn cửa được (đã chạy). Em không tìm ra cách người không phải Chủ lợi dụng nhánh này.

## Phần giữ chìa 1.6e chưa làm: hệ quả

Không tính là lỗi. Hệ quả hôm nay trên Windows (đọc code `loi\kho\chia.py`, `cong_ngan.py`; phiếu 1.10 bước 9):
- Kho khoá không cất được khoá nào (`goi`, `boc` từ chối). Đây là chiều an toàn.
- Chưa có `loi\kho\khoa_loi.py`, nên lát 1.10 chưa có nguồn cho khoá băm định danh và hàm ký mốc. Sổ vết vì vậy chưa ký: mọi ca "sổ chưa ký" ở bảng 1 còn lọt (cắt đuôi rồi sửa mốc, bỏ chữ lén rồi tăng mốc, sửa giữa rồi tính lại cả chuỗi), em đã chạy cả ba.
- `ngan_da_xong()` vẫn luôn sai vì lõi chưa có khoá. Chiều an toàn.
- Mọi bài T1.36 vẫn chạy trên chìa giả.
- Vì 1.6e sẽ viết phần chìa, nên làm luôn NÊN SỬA 3 trong phiên đó.

## Trước lát 1.10: phải đóng gì, để lại gì

**Phải đóng trước khi mở cổng (theo P6: quyền cưỡng chế ở hạ tầng, không ở lời hứa):**
1. Phiên 1.6e (câu 240). Không có nó thì sổ vết không ký và lát 1.10 không có khoá băm.
2. M1: `mo_phien` rời khỏi Sổ người chung, chốt một Sổ người cho một gốc. Lý do phải làm trước: lát 1.10 và 1.11 dựng lên đúng chữ ký hàm này; và câu đã nói với anh về dấu niêm hôm nay chưa đúng.
3. M2: chốt một tiến trình một gốc (cùng chỗ sửa với M1).
4. M3 và M4: vài dòng mỗi cái.
5. Thêm vào phiếu 1.10, không phải sửa code cũ: bài "máy chủ không dựng Sổ vết nào thiếu hàm ký"; bài "máy chủ không dựng hai nơi dữ liệu"; bài quét `mo_so_nguoi`, `dung_chu_dau_tien`, `mo_he_thong_cho_so_nguoi`, `noi_tho`, `doc_chia` trên `may_chu\`; bài "cửa vào không giữ ngữ cảnh qua lượt" (đã hứa ở Nền kỹ thuật).

**Chấp nhận để tới lát, với điều kiện ghi vào danh sách hở:**
- M5 nếu anh chọn để tới lát 12.18 (câu hỏi 2). NÊN SỬA 1 phải xong trước Phần 14; làm luôn thì rẻ hơn. NÊN SỬA 2 ca b, NÊN SỬA 4, 6: phiên 1.8f và Phần 2. NÊN SỬA 7: một phiên che nữa trước khi có khách thật. Nhóm chat có người lạ (bảng 2, số 9): trước lát kênh nhóm.
- Danh sách hở hiện có thiếu năm dòng, nên thêm: dấu không gắn gốc (nếu chưa sửa M2); mở phiên không xác thực ở tầng sổ (nếu chưa sửa M1); sổ đã ký bị hạ về chưa ký và hạ số khuôn; lối khách xin xoá tin lời bên gọi; quyền xem chưa xét nhóm.

## Điều phải hỏi chủ dự án

1. **Dấu chống giả hôm nay chưa giữ được câu đã nói với anh** (M1). Một phần mềm con trong Zero gọi ba hàm thường là thành anh, gắn được Telegram của nó vào tài khoản anh.
   - A. Sửa code ngay, một phiên ngắn trước phần trang web: việc mở phiên chỉ còn tầng đăng nhập cầm được.
   - B. Để nguyên, sửa câu trong danh sách hở cho đúng sự thật, chờ ngăn riêng ở Phần 14.
   - C. Như A, thêm: tư cách đã cấp tự hết hạn sau vài phút.
   - Khớp Nguyên lý: A (P6, C8: cưỡng chế ở hạ tầng). C chặt hơn nhưng chưa cần trước Phần 2. B không khớp vì cái giữ chỉ còn là bài quét.
2. **Khách xin xoá, trước khi có hồ sơ khách** (M5). Hôm nay lối này bỏ được chữ của cả dòng tiền, dòng đổi quyền, nếu nơi gọi kê mã việc.
   - A. Tạm chỉ bỏ chữ ở dòng do chính khách đó tạo ra; phần "dòng thuộc việc của khách" chờ lát 12.18.
   - B. Tắt hẳn lối này tới lát 12.18.
   - C. Giữ như hiện nay, ghi vào danh sách hở.
   - Khớp Nguyên lý: A hoặc B (câu 243, C10.4). A giữ được quyền xoá của khách (câu 245) sớm hơn.
3. **Mời người, đặt cấp trên Zero thật sau khi có ngăn riêng** (NÊN SỬA 1). Trang bản sửa 5 ghi "chỉ khi ngồi tại máy"; code thì cho làm từ Telegram.
   - A. Chỉ tại máy, đúng chữ đã ghi. Sửa một dòng ngay bây giờ.
   - B. Từ ngoài cũng được, nhưng ra thẻ phải gõ mã, như câu 238.
   - C. Từ đâu cũng được.
   - Khớp Nguyên lý: A hoặc B (P6, P7: cấp quyền là việc khó rút lại). Hôm nay chỉ A làm được vì chưa có thẻ gõ mã.
4. **Nhóm chat có người chưa khai** (câu 10 của lượt một, chưa thấy câu trả lời trong 237 tới 250). Quản lý hỏi trong một nhóm có người lạ thì Zero có trả nội dung nội bộ không.
   - A. Lấy cấp thấp nhất của nhóm: có người lạ thì coi như đang nói với khách.
   - B. Trả theo cấp người hỏi (code hiện nay).
   - Khớp Nguyên lý: A (P6, F23; hợp đồng đã có sẵn ô cấp thấp nhất cho việc này).

Không còn điều nào khác em thấy phải hỏi anh. M2, M3, M4, các bài thêm cho lát 1.10, và việc gắn chìa với dấu kho ở 1.6e: điều phối quyết được.
