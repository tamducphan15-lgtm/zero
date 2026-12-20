---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.9g: đóng bốn đường vòng V1 tới V4 của lượt kiểm an toàn thứ ba

**Kết quả: cả bốn đường V1, V2, V3, V4 đã có bài tái hiện đúng cách người kiểm chạy, ĐỎ trên code cũ (23 bài đỏ ở lần chạy đầu), xanh sau khi sửa. Không cần tệp nào ngoài danh sách được đụng. Còn lại, đúng như lời giao: `dong_dau` thiếu gốc vẫn là hàm công khai (không đóng gọn được, lý do ở dưới), `xuat` còn mang dấu, `KhoKhoa.nd` công khai, `nhan_dien` tin dấu hiệu.**

Bốn lần ghi git, lời ghi đều bắt đầu `1.9: `, mỗi lần qua móc tầng ghi, xanh: `f6c80d5` (V4 và V1), `be45850` (V2), `76a6d25` (V3), và lần ghi bàn giao này.

Dòng kết quả, chạy thật sau lần ghi code cuối (`76a6d25`):
- Tầng ghi (móc của lần ghi): `1584 passed, 2 skipped`, "Tầng ghi: xanh trong 37.6 giây (trần 60)".
- `uv run dung/kiem.py lat 1.9`: "Bảng phủ tới lát 1.9: 82 mục đã tới, 1110 mục chưa tới, 0 chỗ đỏ." "Lát 1.9: xanh (39.0 giây)."
- `lat 1.6`: "Lát 1.6: xanh (38.9 giây)." `lat 1.7`: "Lát 1.7: xanh (38.8 giây)." `lat 1.8`: "Lát 1.8: xanh (38.7 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Trước phiên (commit `55e2f6c`): 1.561 bài xanh, 2 bỏ qua. Sau phiên: 1.584 xanh, 2 bỏ qua (vẫn hai ca tên ngắn 8.3 của M3). Thêm 23 bài, tính từng ca tham số: 13 của V4, 4 của V1, 3 của V2, 3 của V3.

## Từng đường

### V1. Mở phiên không cần lối đăng nhập
- Bài tái hiện (`kiem_thu\p01\nguoi\test_duong_vong_luot_ba.py`):
  - `test_V1_mo_phien_chi_chay_tren_dung_loi_dang_nhap_ma_mo_so_nguoi_da_phat`, ba ca đúng ba kiểu người kiểm chạy: gọi `LoiDangNhap.mo_phien` của LỚP với `SimpleNamespace(_so=so)`; `object.__new__(LoiDangNhap)` rồi gán `_so`; lớp con bỏ `__init__`. Sau mỗi kiểu: sổ không thêm phiên, không thêm dòng vết; `nhan_dien` ra `KhongBietLaAi`.
  - `test_V1_ban_chep_cua_loi_dang_nhap_that_va_loi_bi_doi_so_cung_khong_mo_duoc_phien`: bản `copy.copy` của lối thật; lối thật của gốc KHÁC bị gán đè ô `_so` sang Sổ người này (vẫn chỉ mở phiên ở sổ của chính nó). Đối chứng: đúng lối đã phát thì mở được, ra ngữ cảnh Chủ.
- Chặn ở `loi\nguoi\so.py`, lớp `LoiDangNhap`: Sổ người của lối nằm trong sổ kín `_SO_CUA_LOI` (theo danh tính đối tượng, tham chiếu yếu), lối KHÔNG còn ô `_so`. `mo_phien` đòi `type(self) is LoiDangNhap` và `self` có trong sổ kín; không thì từ chối "mở phiên: chỉ chạy trên đúng lối đăng nhập mà `mo_so_nguoi` đã phát". Lớp không có lớp con (`__init_subclass__` ném `TypeError`).
- Còn sót: `LoiDangNhap(so, so_mod._CHI_LUC_MO_SO)`, `so._them_phien(...)`, `so_mod._SO_CUA_LOI` đều là tên gạch dưới, thuộc mục "code cùng tiến trình cố ý", bài quét của 1.9e, 1.9f giữ. Không đổi.

### V2. Sổ người thứ hai bằng gốc viết có tiền tố
- Bài tái hiện (cùng tệp):
  - `test_V2_goc_bat_dau_bang_hai_gach_cheo_bi_tu_choi_ngay_o_ham_dung_khong_loi_goi_he_tep_nao`, hai ca (kho thật, kho thử), sáu cách viết: `\\?\C:\...`, `\\.\C:\...`, `\\localhost\C$\...`, `\\127.0.0.1\C$\...`, `//?/C:/...`, `//localhost/C$/x`. Trong khối thử, BÀI VÁ cho mọi lời gọi hệ tệp thành đỏ (`os.stat`, `os.lstat`, `os.listdir`, `os.scandir`, `os.open`, `os.mkdir`, năm hàm của `os.path`, tám hàm của `Path` kể cả `resolve`, `exists`, `is_dir`, và `sqlite3.connect`), nên không lời gọi mạng nào của Windows có thể xảy ra. Thử: `NoiDuLieu(Path(viết))` (gốc và thư mục chìa) bị từ chối ngay ở hàm dựng; ô gốc bị gán đè sau khi dựng thì `goc_that`, `mo_so_nguoi`, `mo_he_thong_cho_so_nguoi`, `dung_chu_dau_tien`, `mo_he_thong`, `mo_so_bo_nao`, `mo_kho_khoa`, `bo_vao_rac`, `ghi_cau_hinh` (có và không người) đều từ chối, chưa đụng hệ tệp. Sổ, bộ não, cấu hình không đổi.
  - `test_V2_chot_mot_goc_mot_so_nguoi_so_theo_danh_tinh_thu_muc_khong_chi_so_chuoi`: bài giả lập một cách viết khác của cùng thư mục mà phép so chuỗi để lọt (GÁN ĐÈ CỦA BÀI lên `goc_that`, `la_duong_that`; gốc viết qua một lối nối trong `tmp_path`): chốt vẫn từ chối "đã có một Sổ người". Đỏ trên code cũ (mở được Sổ người thứ hai).
- Chặn ở:
  - `loi\kho\noi.py`, hàm mới `_cam_hai_gach`: gốc và thư mục chìa bắt đầu bằng hai gạch chéo (ngược hay xuôi) bị từ chối, chỉ xét CHUỖI. Gọi ở `__post_init__`, ở đầu `goc_that` và `thu_muc_chia_that` (trước `resolve()`).
  - `loi\kho\mo.py`, `mo_he_thong_cho_so_nguoi`: gọi `goc_that()` trước mọi lời gọi hệ tệp; chốt so thêm theo danh tính thư mục trên đĩa (`st_dev`, `st_ino` của `os.stat`), sổ `_DANH_TINH_SO_NGUOI`.
  - `loi\kho\cau_hinh.py`, `_duong_that`: đường bắt đầu bằng hai gạch chéo bị từ chối trước khi đụng hệ tệp.
- Dấu niêm gắn gốc: vẫn dùng chuỗi của `goc_that()`, nay là cách DUY NHẤT xác định gốc (ghi trong chú thích hàm). Sau khi cấm hai gạch chéo, `resolve()` đưa mọi cách viết còn lại (hoa thường, lối nối, hai chấm, tên ngắn, chấm cuối, ổ gán bằng `subst`) về một chuỗi và `goc_that` từ chối cách viết lệch, nên hai cách viết của một thư mục không thành hai gốc. Em KHÔNG thêm sổ danh tính cho mọi lần mở kho (chỉ cho chốt Sổ người): số tệp của NTFS được dùng lại khi thư mục bị xoá, dễ từ chối oan; chốt Sổ người có xử lý ca đó (thư mục cũ đã mất thì bỏ dòng cũ).
- Còn sót: em KHÔNG chạy thật một gốc kiểu `\\localhost\C$\...` xuống hệ tệp (đúng lời dặn); điều giữ là bài vá hệ tệp ở trên. Đọc cấu hình (`doc_cau_hinh`) với đường mạng không qua `_duong_that`, vẫn có thể treo; đọc không đòi người và không phải đường vượt rào, em để nguyên.

### V3. Đối tượng ngữ cảnh có dấu ở ô công khai của `Kho`
- Bài tái hiện (cùng tệp):
  - `test_V3_so_vet_cua_bo_nao_do_chu_mo_khong_cho_ra_ngu_canh_co_dau_cua_chu`: đúng lời người kiểm, `so_vet.kho.nguoi` trên Sổ vết bộ não do Chủ mở bằng `vet_theo_bo_nao`: nay `AttributeError`; `Kho` chỉ còn `ma_nguoi`, `cap`; không ô công khai nào của `Kho` là đối tượng của Chủ.
  - `test_V3_quet_chay_that_khong_o_cong_khai_nao_cua_lop_san_pham_phat_ngu_canh_co_dau_kho_so_nguoi_loi_dang_nhap`: dựng bằng đường thật `SoNguoiThat`, `LoiDangNhap`, `QuyenXem`, ba `SoVetThat`, `KhoKhoa`, bốn `Kho` (hệ thống, bộ não, khoá do Chủ mở; kho của lối riêng), duyệt mọi thuộc tính không gạch dưới: không cái nào là, hay chứa trực tiếp, một `NguCanhNguoi` có dấu, `LoiDangNhap`, `SoNguoiThat`, `Kho`. Có ca đối chứng: vật giả mang đủ bốn thứ thì phép dò bắt đủ.
  - `test_V3_quet_chi_tep_tang_kho_goi_ham_lay_nguoi_mo_kho`: bài quét tĩnh, ngoài `loi\kho\` không tệp sản phẩm nào nhắc tên `nguoi_mo_kho`.
- Chặn ở:
  - `loi\kho\mo.py`: `Kho` bỏ ô `nguoi`, thêm `ma_nguoi` (mã) và `cap`. Đối tượng có dấu nằm trong sổ kín `_NGUOI_MO` theo danh tính `Kho`, đọc qua `mo.nguoi_mo_kho(kho)` (chỉ trả lời trên đúng đối tượng lối mở đã trả).
  - `loi\kho\kho_khoa.py`, `_nguoi_cua_kho`: xét đúng đối tượng `Kho` trước, rồi `can_nguoi(nguoi_mo_kho(kho), kho.goc)` ở mỗi lần gọi như cũ.
  - `loi\vet\so.py`: `SoVetThat.kho` thành `_kho`; thêm hàm công khai `ve_kho()` trả bộ (loại, của ai, gốc, đường), là chữ và đường, không phải `Kho`.
  - `loi\kho\rac.py` (`_so_vet_that`) và `loi\nguoi\xem.py` (`_vet_bo_nao`) gọi `SoVetThat.ve_kho(so_vet)` qua LỚP thay vì đọc `so_vet.kho`. `loi\nguoi\so.py`: `kho.ma_nguoi is not None`.
- Soát các lớp: `SoNguoiThat` (ô công khai: `kho_thu`, các hàm), `QuyenXem` (chỉ hàm), `LoiDangNhap` (không ô nào), `SoVetThat` (chỉ hàm), `KhoKhoa` (`nd` là kết nối, để nguyên theo lời giao), `Kho` (`loai`, `cua`, `duong`, `ma_nguoi`, `nd`, `che_do`, `goc`, `so_nguoi_mo`, `cap`): không còn ô nào phát bốn thứ trên.
- Còn sót: `so_vet._kho`, `kho_khoa._kho` (gạch dưới) rồi `mo.nguoi_mo_kho(kho)` vẫn ra đối tượng của người mở: hai bước, bước đầu là tên gạch dưới, bước hai có bài quét. `mo.nguoi_mo_kho` là tên công khai của `mo.py`; ai tự mở kho thì vốn đã cầm ngữ cảnh của mình.

### V4. Đặt sẵn bản dự phòng của cấu hình
- Bài tái hiện (`kiem_thu\p01\kho_du_lieu\test_cau_hinh.py`):
  - `test_V4_ten_ban_du_phong_ban_hong_tep_tam_khong_bao_gio_la_dich_ghi_cua_ham_cong_khai`, 12 ca (6 tên nhân 2 cảnh: đã có bản đang dùng, thư mục trống): `.truoc1`, `.truoc2`, `.TRUOC1`, `.hong-...`, `.truoc1.truoc1`, tên tệp tạm. Không người và có người cấp chu đều bị từ chối; bản đang dùng hỏng thì `doc_cau_hinh` ném `CauHinhHong`, không lùi về bản nào đặt sẵn.
  - `test_V4_lan_ghi_dau_khong_nguoi_chi_cho_dung_tep_cau_hinh_chinh`: tên khác `cau_hinh.json` thì luôn đòi người.
- Chặn ở `loi\kho\cau_hinh.py`: hàm mới `_la_ten_ban_phu`, hằng mới `TEN_TEP_CHINH = "cau_hinh.json"`; `ghi_cau_hinh` từ chối tên bản phụ với mọi người gọi, và chỉ bỏ qua người khi tên là đúng `TEN_TEP_CHINH` và chưa có tệp hay bản nào.
- Còn sót: không.

### Bài `test_M1_duong_1_...`
Giữ tên, thêm cho đúng điều tên bài nói: ba kiểu V1 (dùng chung `BA_KIEU_V1`) vào phần "Sổ người chung không mở phiên"; sáu cách viết V2 vào phần "không mở được Sổ người thứ hai".

## Lát 1.10 phải biết

- `Kho` không còn ô `nguoi`. Tầng nào cần biết ai mở kho: đọc `kho.ma_nguoi`, `kho.cap` (chỉ để hiện, không để xét quyền). Xét quyền thì đòi bên gọi đưa `NguCanhNguoi` và gọi `kiem_dau(nguoi, goc)`. KHÔNG gọi `mo.nguoi_mo_kho` ngoài `loi\kho\` (bài quét đỏ).
- Sổ vết không có ô `kho`. Cần biết sổ của kho nào: `so_vet.ve_kho()` trả (loại, của ai, gốc, đường).
- Lối đăng nhập không có ô `_so`, không chép được, không có lớp con. Chỉ đúng đối tượng `mo_so_nguoi` trả mới mở phiên; lối khởi động phải trao CHÍNH đối tượng đó cho tầng đăng nhập (không bọc, không `copy`).
- `NoiDuLieu` từ chối gốc và thư mục chìa bắt đầu bằng hai gạch chéo: dữ liệu trên ổ mạng, đường `\\?\` dài không dùng được. Lối khởi động báo lời này cho người cài.
- `ghi_cau_hinh` không người chỉ cho đúng `noi.cau_hinh` (`cau_hinh.json`) lần đầu.
- Người kiểm đề nghị, CHƯA làm, thuộc lát 1.10:
  - Bài quét "chỉ tệp cửa vào được gọi `nhan_dien`": Sổ người tin dấu hiệu của bên gọi, số Telegram, Zalo không bí mật; code nào cầm Sổ người gọi `nhan_dien("telegram", DauHieu(<số của Chủ>))` là ra ngữ cảnh cấp chu (không tại máy). Là thiết kế; cần một dòng trong danh sách hở.
  - Sổ vết của bộ não dùng chung không mở bằng ngữ cảnh của Chủ.
  - Bài "máy chủ không dựng hai `NoiDuLieu`", bài "máy chủ không dựng Sổ vết thiếu hàm ký" (từ 1.9f).

## Không làm, và vì sao

- `dong_dau` thiếu gốc vẫn là hàm công khai của hợp đồng. Không đóng gọn được: ba hàm giúp `niem`, `ngu_canh`, `doi_o` của `kiem_thu\conftest.py` gọi kiểu đó cho bài của MỌI lát, phần lớn không có gốc nào trong tay (bản giả, thế giới giả); đổi là động tới bài của các lát ngoài danh sách. Bài quét M2 của 1.9f vẫn giữ: sản phẩm gọi `dong_dau` bốn chỗ, chỗ nào cũng đưa gốc.
- `xuat` còn mang ô `dau`, `KhoKhoa.nd` công khai, hàm che, phần giữ chìa (1.6e): theo lời giao, không làm.

## Bài cũ đã đổi, từng bài và lý do

Tất cả vì luật V3 (ô `nguoi` của `Kho` và ô `kho` của Sổ vết không còn); không bài nào bị xoá, bỏ qua hay làm yếu.
- `kiem_thu\p01\vet\` (`conftest.py`, `test_che_khoa.py`, `test_rut_gon_vet.py`, `test_so_vet_that.py`) và `kiem_thu\p01\rac\test_so_goc_va_so_vet_that.py`: `so_vet.kho` thành `so_vet._kho` (đọc bảng, đóng kho, dựng vật giả mang ô `_kho`).
- `vet\test_so_vet_that.py::test_so_vet_that_khong_con_duong_doc_ca_so_khong_xet_nguoi`: danh sách hàm công khai thêm `ve_kho` (không đọc dòng vết nào).
- `nguoi\test_dau_niem_tung_tang.py`: `_chup` đọc `s.vet_bn._kho`; `test_kho_khoa_tren_mot_kho_dung_tay_cung_kiem_dau` dựng `Kho` tay bằng `ma_nguoi`, `cap` (vẫn đòi đúng lời "dấu niêm").
- `nguoi\test_cong_mot_ngan.py::test_L1_...`: "thứ lấy ra từ kho của Sổ người" nay hỏi `mo.nguoi_mo_kho(so._kho)`, vẫn trống, thêm đòi `Kho` không có ô `nguoi`.
- `kho_du_lieu\test_mo_kho.py::test_kho_mo_bang_loi_rieng_...`: như trên; kho thường thì so `ma_nguoi`, `cap`.
- `kho_du_lieu\test_dau_gan_goc.py` (bài kho khoá trên bản `replace`): bản `replace` đổi `ma_nguoi` thay cho `nguoi`; lời từ chối nay là "do `mo.py` mở" thay cho "gốc dữ liệu khác", vì ngữ cảnh lạ không còn gắn được vào `Kho` bằng `replace`.
- `nguoi\conftest.py::khoi_dong_lai`: xoá thêm dòng của sổ danh tính (V2).
- `nguoi\test_lot_moi_luot_hai.py::test_M1_duong_1_...`: thêm V1, V2 (ở trên).

## Chỗ tự chọn kỹ thuật

- V1: sổ kín theo danh tính, không dùng hàm đóng kín, để `mo_so_nguoi` vẫn trả một `LoiDangNhap` như phiếu 1.10, 1.11 đang viết.
- V3: `ve_kho()` là hàm công khai mới của `SoVetThat` (không có trong giao diện `SoVet` của hợp đồng). Nếu điều phối không muốn tên công khai mới thì đổi thành gạch dưới ở ba chỗ.
- V4: tên bản phụ bị từ chối cả khi có người cấp chu, chặt hơn sửa đề nghị.
- Nhãn bài V2 là `T1.1` của lát 1.9 (bảng phủ không nhận `T1.16` ở lát 1.9).

## Chờ điều phối

1. Danh sách hở thêm: `nhan_dien` tin dấu hiệu; `dong_dau` thiếu gốc; `mo.nguoi_mo_kho` là tên công khai, giữ bằng bài quét.
2. Phiếu 1.10, 1.11: đổi theo mục "Lát 1.10 phải biết".
3. Tiến trình `python.exe` số 18196 bị treo của người kiểm (lượt ba) không phải của phiên này; em không đụng.

## Dọn dẹp

`git status` sạch. Không tiến trình nào của phiên còn chạy. Mọi kết nối kho trong bài mới đóng qua `da_mo` của đồ dùng. Nháp ở `...\scratchpad\1-9g\` (ngoài kho).

## Số lần gọi công cụ

Khoảng 36, tính cả lần ghi bàn giao.

## Thêm sau lượt kiểm an toàn thứ bốn: hàm đọc sổ kín người mở kho thành tên gạch dưới

- Điểm người kiểm nêu: `mo.nguoi_mo_kho(kho)` là tên công khai, đưa một `Kho` do Chủ mở là ra ngữ cảnh cấp chu có dấu.
- Bài trước, đỏ rồi xanh: `test_V3_quet_chay_that_khong_ham_cong_khai_cap_module_nao_nhan_kho_so_vet_so_nguoi_ma_tra_ngu_canh_co_dau` (`kiem_thu\p01\nguoi\test_duong_vong_luot_ba.py`). Bài gọi THẬT mọi hàm công khai cấp module của `loi\kho\`, `loi\vet\`, `loi\nguoi\` với từng vật trong chín vật dựng bằng đường thật (ba `Kho` do Chủ mở, kho của lối riêng, hai Sổ vết, Sổ người, `KhoKhoa`, `QuyenXem`): không hàm nào trả ra, hay trả thứ chứa trực tiếp, một `NguCanhNguoi` có dấu hay một `LoiDangNhap`. Trên code cũ đỏ đúng ba dòng, đều là `loi.kho.mo.nguoi_mo_kho` với ba `Kho` do Chủ mở; không hàm công khai nào khác của ba tầng lọt theo tiêu chí này.
- Sửa: `loi\kho\mo.py` đổi thành `_nguoi_mo_kho`; chỗ gọi duy nhất trong sản phẩm là `loi\kho\kho_khoa.py` (không tệp sản phẩm nào khác gọi). Bài quét tĩnh `test_V3_quet_chi_tep_tang_kho_goi_ham_lay_nguoi_mo_kho` theo tên mới và đòi thêm tên công khai cũ không còn. Ba bài đang gọi tên cũ (`test_mo_kho.py`, `test_cong_mot_ngan.py`, bài V3 đầu) đổi sang tên mới, điều đòi giữ nguyên.
- Giới hạn của bài mới, nói thẳng: bài chỉ gọi mỗi hàm với MỘT tham số là vật đó. Hàm cần thêm tham số (ví dụ `mo_so_nguoi(noi, ...)` trả lối đăng nhập cho bên mở sổ, đúng thiết kế) không bị bài này xét; chúng do các bài quét tên của 1.9e, 1.9f giữ.
- Danh sách tiền tố ngoài sản phẩm của các bài quét (`NGOAI_SAN_PHAM` và phép bỏ thư mục bắt đầu bằng dấu chấm, ở tệp bài được đụng): KHÔNG nới. Thư mục nháp bắt đầu bằng gạch dưới đặt ở gốc kho vẫn bị coi là code sản phẩm và làm các bài quét đỏ; đó là chiều an toàn. Nháp để ngoài kho.
- Ghi git: `b17255f`, lời ghi `1.9: `. Dòng kết quả chạy thật sau lần ghi đó: tầng ghi `1585 passed, 2 skipped`, "Tầng ghi: xanh trong 37.1 giây (trần 60)"; "Lát 1.9: xanh (39.0 giây)."; "Lát 1.6: xanh (38.8 giây)."; "Lát 1.7: xanh (39.1 giây)."; "Lát 1.8: xanh (39.1 giây)."; "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Sửa lại hai chỗ ở các mục trên cho khớp: mọi chỗ viết `mo.nguoi_mo_kho` nay là `mo._nguoi_mo_kho`; dòng "Chờ điều phối" số 1 về tên công khai này đã xong.
