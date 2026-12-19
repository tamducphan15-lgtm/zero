---
type: project
created: 2026-12-19
updated: 2026-12-19
---
# Bàn giao lát 1.9: Sổ người, cấp, bộ não

Làm đủ 11 điểm của mục 3 phiếu ở mức code và bài; năm bài của mục 8 xanh; tầng ghi và tầng `lat 1.9` xanh. Chỉ đụng `loi\nguoi\` và `kiem_thu\p01\nguoi\`, không sửa hợp đồng, kho, vết, thế giới giả, `goc\`, `bo_bai\`, `dung\`. Có 18 điểm chờ điều phối (mục cuối); em muốn anh đọc trước các điểm 1, 2, 3, 5, 6, 9 vì đó là thứ người dùng thấy hoặc là chỗ bài xanh chưa nói hết sự thật.

Ba điều phải nói thẳng trước:
- **Bản thật qua bộ bài hợp đồng M1 là qua có điều kiện.** Bài chạy trên kho thử, và một vỏ mỏng của bài đổi dấu hiệu sang cổng tại máy trước khi gọi bản thật (thế giới giả để người vào từ cổng ngoài, mà kho thử chỉ nhận qua cổng tại máy). Nhánh khách chạy qua khe `tra_khach` với sổ khách của bài, vì chưa có bảng hồ sơ khách. Chi tiết ở mục "Bộ bài hợp đồng M1".
- **`ngan_da_xong()` luôn sai, nhưng "khoá của lõi" và "lượt tự thử" hôm nay là hai hàm trả trống nằm cứng trong tệp.** Chưa có dòng code nào lấy khoá thật. Phần 14 phải thay hai hàm đó.
- **Cờ email, lịch cá nhân và danh sách người được mời vào dự án do bên gọi điền vào `ThuXem`.** Lát này chỉ quyết "ai được nhìn", chưa có bảng nào của ứng dụng hay dự án để tự tra.

## Đã làm, kèm tệp

- `loi\nguoi\bang.py` (109 dòng): khuôn bảng trong kho hệ thống, `them`, `doc`, `mot` đi qua `kiem`, `nhan` của hợp đồng; `la_kho_thu`.
- `loi\nguoi\so.py` (549 dòng): `SoNguoiThat`, `dung_chu_dau_tien`, `mo_so_nguoi`, các lỗi `KhongBietLaAi`, `ChuaMoNgan`, `NhomChuaChoPhep`, `ChuaThayBaoXem`, hằng `DONG_BAO_XEM`, bảng `DUONG`.
- `loi\nguoi\cong_ngan.py` (109 dòng): `CongNgan.ngan_da_xong()`, `xet_kiem_ngan`, `chu_ky_kiem_ngan`, `van_tay_code_dang_chay`.
- `loi\nguoi\xem.py` (113 dòng): `QuyenXem.mo_xem`, `ThuXem`, `dat_cho_chu_xem`, `cho_chu_xem`.
- `loi\nguoi\__init__.py`: một dòng lời chú.
- Bài: `kiem_thu\p01\nguoi\conftest.py`, `test_nhan_dien.py` (T1.1, T1.27), `test_xem.py` (T1.3, T1.31), `test_cong_mot_ngan.py` (T1.37).

## Từng điểm của mục 3 làm ở đâu

1. **Bảng**: `bang.py`, `_KHUON`. Có `nguoi`, `cua_vao`, `bo_nao`, `vai`, `goi` của phiếu, thêm `nhom_zalo_bot`, `phien`, `model_bo_nao`, `kiem_ngan` vì `nhan_dien`, `chon_model`, cổng một ngăn cần đọc. Chưa có: `tep_tam`, `gan_tai_khoan`, `dong_y_dung_chung`, `cho_muon` (không thuộc 5 bảng của phiếu, không hàm nào của lát đọc).
2. **Đúng một chủ**: chỉ mục duy nhất `nguoi_dung_mot_chu` và trigger `nguoi_khong_doi_chu` trong kho. Dòng thứ hai có `la_chu`, sửa `la_chu` của ai thành 1, hay bỏ `la_chu` của chủ đều bị SQLite từ chối. Bài `test_kho_tu_choi_nguoi_thu_hai_co_la_chu`.
3. **`KhongBietLaAi`**: `so.py`, `_la` và `_vao`. Là lớp con của `TuChoi`. Không tham số nào có mặc định. Bài `test_khong_ro_la_ai_thi_cua_nao_cung_tu_choi` (13 cửa), `test_khong_co_gia_tri_mac_dinh_nao_la_anh`.
4. **`tai_may`**: `_vao`, một dòng: `cong == "tai_may" and co_chia_tai_may is True`. `DauHieu` không mang địa chỉ. Bài có 6 ca. Kiểm chìa thật là việc của lát 1.10.
5. **Nhóm**: `_nhom`, `nhom_co_nguoi_chua_khai`. Danh sách người trong nhóm đến qua khe `thanh_vien_nhom(cua, ma_nhom)`; không có khe hoặc khe trả trống thì coi như có người chưa khai (cấp thấp nhất là khach).
6. **Dòng cố định**: `DONG_BAO_XEM`, chép đúng chữ của phiếu; `ChuaThayBaoXem` mang dòng đó; `da_thay_bao_xem` ghi giờ lần đầu, không ghi đè. Áp dụng cho cả chủ. Bài chạy 5 cửa của người.
7. **Anh mở mọi nội dung công việc, có vết, không tin báo**: `xem.py`, `mo_xem` ghi dòng vết loại `xem` trước khi trả về; không gọi `bao`. Lớp `QuyenXem` chỉ có đúng một hàm mở.
8. **Email, lịch cá nhân**: `ThuXem.ca_nhan`, bảng `cho_chu_xem`, `dat_cho_chu_xem` chỉ đặt được cho chính người gọi. Mỗi lần mở đọc lại sổ, nên tắt là mất ngay.
9. **Việc của tôi, trí nhớ riêng**: `RIENG_HAN` trong `xem.py`, xét trước cả nhánh chủ.
10. **Zalo Bot chung**: `_bo_nao_cua`, `chon_bo_nao`, `cho_nhom_zalo`. Nhóm quyết bộ não; nhóm chưa có dòng thì `NhomChuaChoPhep`, có vết; nhắn riêng mà ở nhiều bộ não, chưa chọn, thì `CanChonBoNao`.
11. **Cổng một ngăn**: `cong_ngan.py` và `_cho_vao`, `_duoc_doi`, `_con_mo` trong `so.py`. Chi tiết ở mục dưới.

## Cổng một ngăn, nói rõ

- `ngan_da_xong()` không tham số. Nó đọc dòng `kiem_ngan` mới nhất, xét bằng `xet_kiem_ngan(dòng, khoá, vân tay code, kết quả tự thử)`. Hôm nay `_khoa_cua_loi()` trả trống và `_tu_thu_cua_lan_khoi_dong()` trả bản `chua_co`, nên luôn sai. Lỗi nào khi xét cũng ra sai.
- Bài chứng minh từng nhánh hai cách: hàm thuần với dữ liệu bịa (ký sai, ký bằng khoá khác, sửa một ô sau khi ký, thiếu khoá, vân tay lệch, tự thử chưa có hay không đạt, bài T14 không đạt, dòng hỏng), và qua hàm thật trên kho trong `tmp_path` có dòng ký đúng. Ở cách hai, bài thay hai hàm trống bằng `monkeypatch` để thấy cổng thật sự đọc ba điều đó, rồi làm hỏng lần lượt từng điều. Em nói rõ: đây là bài vá code đang chạy, không phải một cờ; nhưng nó cũng cho thấy ai sửa được code lõi thì mở được cổng, điều này không lát nào chặn được bằng code.
- Trên kho thật: người khác chủ nhận `ChuaMo`, có dòng vết `tu_choi_vao` mang mã người đó. Khách ở 7 cửa khách nhận `ChuaMo` trước khi tra, kể cả khách kênh đã biết. Người lạ nhận `KhongBietLaAi`, có vết.
- `moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo` cho người khác chủ ném `ChuaMoNgan`, có vết, kể cả anh bấm tại máy. `theo_bo_nao`, `dat_bo_nao_mac_dinh` nhận một ngữ cảnh của người khác chủ cũng bị từ chối.
- Bài quét: tập hàm công khai của `SoNguoiThat` phải bằng đúng tập khoá của `DUONG`; hàm loại `cua_vao` bị thử với cả 13 tên của `CUA`, ba kiểu người, năm kiểu dấu hiệu; hàm loại `doi_nguoi_khac` bị thử với anh tại máy và anh từ ngoài. Thêm hàm công khai mà chưa xếp loại, hoặc xếp loại mà bài chưa có tham số, là đỏ.
- Kho thử: ai cũng chỉ vào qua cổng tại máy, kể cả chủ của kho thử.

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu khi chưa có code: "3 failed, 66 errors in 0.62s" (`No module named 'loi.nguoi'`).
- Viết code xong, lần chạy đầu: "69 passed in 13.99s". Không bài nào phải nới. Một lần đỏ ở tầng ghi sau đó: bảng phủ đòi bài T1.3 mang nhãn câu 3; em thêm số 3 vào nhãn, không đổi thân bài.
- `uv run dung/kiem.py ghi`: "1340 passed in 27.33s", "Tầng ghi: xanh trong 28.0 giây (trần 60)."
- `uv run dung/kiem.py lat 1.9`: "1340 passed in 27.15s", "Tầng lat: xanh trong 27.8 giây (trần 600).", "Bảng phủ tới lát 1.9: 68 mục đã tới, 1110 mục chưa tới, 0 chỗ đỏ.", "Lát 1.9: xanh (27.9 giây)."
- `uv run pytest kiem_thu/p01/nguoi -q`: "69 passed in 13.94s". Theo tệp: `test_nhan_dien.py` 42, `test_cong_mot_ngan.py` 17, `test_xem.py` 10. Không bài nào mang nhãn `cham`. Không bài cũ nào bị sửa, xoá hay bỏ qua.
- Tầng ghi tăng từ khoảng 24 lên 28 giây. Bài của lát này chạy riêng mất 14 giây vì mỗi bài mở kho thật; còn cách trần 60 giây nhưng lát sau nên để ý.

## Bộ bài hợp đồng M1 trên bản thật

`test_so_nguoi_that_qua_bo_bai_hop_dong_m1` chạy đúng `BO_BAI["M1"]` với `tao_the_gioi(so_nguoi=...)`. Chạy riêng: `uv run pytest kiem_thu/p01/nguoi -q -k hop_dong_m1` ra "5 passed, 64 deselected". Cả 5 ca qua: `m1_nhan_dien_ra_ngu_canh_dung_khuon`, `m1_khong_ro_la_ai_thi_tu_choi`, `m1_nguoi_o_hai_bo_nao_chua_chon_thi_hoi_lai`, `m1_chon_nguon_tra_tai_khoan_hoac_noi_ro_khong_co`, `m1_chon_model_cho_moi_loai_viec`. Thêm: chữ ký ba hàm khớp giao diện; băng `ngay-mau` phát trên thế giới có Sổ người thật thì `so_sanh` ra rỗng.

Qua bằng cách nào, để anh tự cân:
- Sổ nằm trên kho thử trong `tmp_path`. Vỏ `SoNguoiChoTheGioi` ở `conftest.py` đổi mọi dấu hiệu sang cổng tại máy rồi mới gọi `nhan_dien` thật, sau đó trả ô `tai_may` về đúng như dấu hiệu gốc. Không có vỏ thì Quản lý vào bằng Telegram từ cổng ngoài sẽ nhận `ChuaMo`, đúng luật của lát, và ba trong năm ca không chạy được. Trên kho thật thì chỉ chủ vào, nên bộ bài không thể qua trên kho thật trước Phần 14.
- `khai` của thế giới giả thành dòng thật trong `nguoi`, `vai`, `cua_vao`, `phien`, `bo_nao`, đúng mã thế giới giả đưa. `nguon[...] = ...` thành một dòng `goi` hãng claude đã đăng nhập, không phải khoá API loại `gia` như bản giả: `chon_nguon` thật chưa đọc khoá API.
- Khách: bản thật không có bảng hồ sơ khách, nên khách trong ca đầu được tra qua khe `tra_khach` bằng sổ của vỏ. Nhánh khách của bản thật mới chỉ là: qua cổng, hỏi khe, dựng `NguCanhNguoi` cấp khach.
- `chon_model` thật chỉ có ba tầng `bo_nao`, `nguoi`, `chung`; vỏ gieo một dòng chung.

## Từng chi tiết của dòng danh mục ở mục 6

**12.12 Đặt bộ não mặc định**
- Bấm ngôi sao thành mặc định, bộ não cũ thành thường: `dat_bo_nao_mac_dinh`, bảng `bo_nao_mac_dinh` một dòng mỗi người. Ở Zero là của từng người (kết quả 1 của phiếu), không phải một mặc định chung cả máy như Javis cũ.
- "Việc không chọn bộ não riêng sẽ chạy ở đây": `nhan_dien` dùng mặc định khi người ở nhiều bộ não không xin bộ não nào. Chưa đặt thì `CanChonBoNao`.
- "Bộ não mặc định cũ xoá được": xoá bộ não không thuộc lát này.
- "Lưu trong một tệp đi theo sao lưu GitHub, mọi máy đồng bộ": không mang; nằm trong kho hệ thống, sao lưu là Phần 13.
- "Không có tệp thì mặc định là Brain Default": không mang, trái P6 và hàng 12.12 trang ra-code (tên lạ rơi về bộ não mặc định). Zero không có mặc định ngầm.
- Bài riêng: `test_k12_12_bo_nao_mac_dinh_cua_tung_nguoi`.

**12.27 Theo bộ não của hội thoại**
- Tin gửi vào hội thoại của bộ não B khi màn hình chọn A thì chạy trên B: `theo_bo_nao(ngữ cảnh, bộ não của hội thoại, luc)`, kiểm với `vai`, không có vai thì từ chối, không rơi về bộ não khác. Hội thoại thuộc bộ não nào là dữ liệu của Sổ việc, lát máy chủ nối.
- "Máy chủ gửi brain_follow kèm brain_ui, brain_name": chưa có máy chủ (lát 1.10) và trang (lát 1.12). Sổ người chỉ cấp ngữ cảnh mang bộ não đúng.
- Bài riêng: `test_k12_27_luot_chay_theo_bo_nao_cua_hoi_thoai_khong_theo_man_hinh`.

**12.2 Đổi bộ não thì khung chat đổi theo** và **12.28 Dòng báo "cuộc chat này thuộc bộ não khác"**
- Cả hai là việc của trang web: xoá trắng khung chat, tắt cuộc gọi, nhớ hội thoại đang xem, nhớ qua F5, dòng báo và nút "Chuyển sang". Lát này không có trang nên KHÔNG làm phần nào trong đó.
- Thứ duy nhất lát này cấp cho chúng: ngữ cảnh trả từ `theo_bo_nao` mang bộ não của hội thoại, trang so với bộ não đang chọn để biết có lệch. Bài 12.27 mang cả nhãn 12.2 và 12.28 vì bảng phủ gắn hai mã này vào lát; nhãn đó chỉ nói phần phía máy chủ, không nói giao diện đã có. Đề nghị điều phối dời hai mã sang lát trang.

**Code cũ `harness_tg_roles.py:1-120`**, chỉ lấy ý: cấp gắn với từng người theo định danh của chính họ, mã nhóm không bao giờ là một người; chỉ chủ đặt cấp; hạ quyền có hiệu lực ngay (ở đây `khoa_nguoi`, `thu_hoi_cua_vao` không qua cổng một ngăn). Không mang: cấp theo từng bot, báo chủ mỗi ngày một lần về người chưa khai (báo tin là Phần 7).

## Chỗ tự chọn về kỹ thuật

- Định danh ở cửa và mã nhóm băm bằng HMAC-SHA-256 với khoá bên gọi đưa (ít nhất 32 byte), có trộn tên cửa, nên cùng một định danh ở hai cửa ra hai vân tay. Cửa web tra bảng `phien`, cửa khác tra `cua_vao`.
- Bảng `STRICT`. Ô lồng (`bat_tat`, `truc_kenh`, `ket_qua_bai`, model) cất JSON. Đọc lại qua `nhan` của hợp đồng: dòng hỏng thì từ chối, không trả ra.
- Vết ghi trước, sổ đổi sau. Sổ người và Sổ vết dùng chung một kết nối, nên không bao giờ gọi `ghi` của Sổ vết trong lúc đang giữ giao dịch của mình.
- Không có lệnh xoá dòng nào; thu hồi là ghi `luc_thu_hoi`, khoá người là đổi `trang_thai`.
- Chữ ký `kiem_ngan`: HMAC-SHA-256 trên JSON có khoá xếp thứ tự của mọi ô trừ `ky`. Vân tay code: SHA-256 trên tên và nội dung mọi tệp `.py` dưới `loi\`. Chỉ xét dòng mới nhất.
- Giờ và mã do bên gọi đưa.

## Chờ điều phối

1. **Kho thật hay kho thử.** Trang Nền kỹ thuật chỉ gọi kho thử bằng tên `D:\ZeroDuLieu-thu\`, không định cách phân biệt. Em chọn: kho thử là kho nằm ngay trong thư mục mang đúng tên `ZeroDuLieu-thu` (so đúng từng chữ, kể cả hoa thường); mọi thứ khác là kho thật. Không có cờ. Hệ quả: ai đặt được tên thư mục dữ liệu thì chọn được chế độ.
2. **Chủ trên kho thử cũng phải tại máy.** Chữ của phiếu chỉ nói "người thử". Em áp cho cả chủ của kho thử. Nếu anh muốn mở Zero bản thử từ điện thoại thì phải nới.
3. **Người lạ trên kho thật nhận `KhongBietLaAi`, không phải `ChuaMo`.** T1.37 ghi "từ chối như chưa mở", hợp đồng và T1.1 ghi không rõ là ai thì `TuChoi`. Em theo hợp đồng; cửa vào nên trả cùng một câu cho hai kết quả để không lộ ai có trong sổ.
4. **Hợp đồng `nhan_dien` chưa có kết quả "chưa thấy dòng báo".** Em dùng lỗi `ChuaThayBaoXem` (lớp con của `TuChoi`) và hàm `da_thay_bao_xem` ngoài giao diện. Chủ cũng phải qua bước này: lát 1.10 phải hiện dòng đó ở lần vào đầu của anh.
5. **Đường dựng người đầu tiên và ngữ cảnh mở sổ.** `dung_chu_dau_tien` chỉ chạy tại máy, chỉ khi sổ chưa có ai, mở kho bằng ngữ cảnh của chính người sắp ghi. Không phải mở thêm gì ở `loi\kho\`. Nhưng `mo_so_nguoi` phải mở kho hệ thống trước khi biết ai đang dùng, nên dùng một ngữ cảnh cố định `NGU_CANH_MO_SO` (cấp chu, mã toàn số 0). `loi\kho\mo.py` không so người với bảng `nguoi`, nên ai dựng được một `NguCanhNguoi` cấp chu cũng mở được kho hệ thống. Đề nghị một lát kho thêm lối mở riêng cho Sổ người.
6. **Bảng chưa nằm trong tệp đổi khuôn.** `bang.py` tự bảo đảm bảng lúc mở, như `rac.py`, `so.py`. Hai bảng ngoài hợp đồng: `bo_nao_mac_dinh` (hợp đồng M1 không có ô nào cho bộ não mặc định của từng người) và `cho_chu_xem` (hợp đồng chưa có chỗ cho cờ này). Cần điều phối đưa vào hợp đồng và tệp đổi khuôn.
7. **Khoá.** Khoá băm định danh do bên gọi đưa; khoá của lõi để kiểm `kiem_ngan` chưa có nguồn. Cả hai chờ phần giữ chìa (câu 235). Móc an toàn của máy không chặn lần nào trong phiên này; em không viết gì về cơ chế giữ chìa.
8. **Phần 14 phải khớp ba thứ em tự định**: cách ký `kiem_ngan`, phạm vi vân tay code (hiện chỉ `loi\`, chưa gồm `may_chu\`, `model\`), và "chỉ xét dòng mới nhất".
9. **Ai xem được gì, chỗ em chọn cách chặt nhất:** Quản lý không mở được thứ của chủ; Thành viên, Chỉ hỏi không mở được việc, tệp, email, lịch công ty của người khác (chờ bảng quyền Phần 2); dự án, phòng Team thì Quản lý không được mời cũng không thấy; người được mời nhưng đang ở bộ não khác không thấy; khách không mở được gì; mở thứ của chính mình cũng ghi vết (nhiều dòng). Lần bị từ chối xem không ghi vết.
10. **`QuyenXem` tin ngữ cảnh và `ThuXem` bên gọi đưa.** Nó không tự kiểm ngữ cảnh có qua cổng một ngăn không, và không tự tra thứ đó của ai. Cơ chế giữ nội dung (hội thoại, việc, tệp, ứng dụng) phải gọi `mo_xem` trước mỗi lần đọc; chưa có gì ép việc đó, vì các cơ chế kia chưa có.
11. **Vết xem nằm ở Sổ vết của kho hệ thống**, không nằm ở sổ của bộ não có nội dung. Quản lý của bộ não vì thế không thấy ai đã xem. Phân quyền xem vết theo cấp (điểm 14 của bàn giao 1.8, C10.4) vẫn chưa làm: lát này chỉ làm phần "ai xem chat của ai".
12. **Chỉ chủ mời và đặt cấp.** Quản lý không mời được người vào bộ não của mình. Câu 5 nói anh duyệt; em chọn chặt.
13. **Người chưa khai trong nhóm Telegram.** Nhóm Telegram không có bảng cho phép như Zalo Bot; người gửi phải có trong sổ, bộ não lấy theo `vai` của người gửi. Danh sách người trong nhóm cần khe `thanh_vien_nhom` do lát kênh cấp.
14. **`bo_chay`** chưa có đường nhận: luôn `KhongBietLaAi`, cả trên kho thử. Cổng (`cong`) cũng chưa được so với cửa (ví dụ khoá AI phải vào từ cổng công cụ).
15. **Dòng vết của người lạ và khách mang người ghi là `zero`**, vì hợp đồng vết không có loại "không rõ". Mỗi tin của người lạ thêm một dòng vết; chưa có giới hạn nhịp.
16. **`chon_nguon`, `chon_model` mới là phần lõi**: gói đang dùng của chính người đó; ba tầng model. Gán tài khoản cho bộ não, dùng chung, cho mượn, khoá API, ghim chat, bảng loại việc, bậc model là lát model.
17. **Chưa có hàm công khai** để mở phiên web (lát 1.10, 1.11), thêm gói, đặt model, bỏ một vai, bỏ nhóm Zalo Bot, cho người nghỉ (`luc_nghi`, `han_xoa_rieng`, T1.34 ở lát 1.14). Bài dùng hàm bên trong `_them_phien`, `_them_cua`, `_dat_vai`, `_them_nguoi`, `_dat_model` để đặt người vào sổ trên kho thật, vì hàm công khai ở đó bị cổng chặn.
18. **Hạn mức Zalo Bot bản miễn phí** (50 người, 3 nhóm, 3.000 tin) chưa đếm; hai lớp và mật khẩu là lát 1.11.

## Chưa làm

- Không điểm nào của mục 3 bị bỏ hẳn, nhưng các phần sau mới ở mức khe hoặc lõi: khách (điểm 16, mục bộ bài), nhóm (điểm 13), nguồn và model (điểm 16), khoá (điểm 7).
- Giao diện của 12.2, 12.28: không làm.
- Chưa chạy trên Linux.

## Còn nghi ngờ, hợp đồng muốn đổi

- Thêm vào hợp đồng M1: kết quả "chưa thấy dòng báo" của `nhan_dien`; ô bộ não mặc định của người; cờ `cho_chu_xem`; loại "không rõ" cho người ghi vết.
- Thế giới giả để mọi người vào từ cổng ngoài, nên bản thật chỉ qua bộ bài nhờ vỏ. Khi Phần 14 xong nên chạy lại bộ bài không vỏ.
- Trigger chặn sửa `la_chu` cũng chặn việc đổi chủ hợp lệ sau này; khi cần phải có bước đổi khuôn riêng.

## Bước kế tiếp

1. Điều phối quyết điểm 1, 2, 3, 5, 6, 9.
2. Lát 1.10: lối vào tại máy gọi `dung_chu_dau_tien`, mở phiên, hiện `DONG_BAO_XEM`, gọi `da_thay_bao_xem`; cửa nào cũng xử lý `ChuaMo`, `CanChonBoNao`, `ChuaThayBaoXem`, `KhongBietLaAi`.
3. Lát kho: đưa bảng vào tệp đổi khuôn, thêm lối mở kho hệ thống cho Sổ người.

## Số lần gọi công cụ và mức đầy lúc dừng

Khoảng 42 lần gọi công cụ tính cả lần ghi git cuối. Dừng ở chỗ sạch: hai tầng xanh, đã ghi git ba lần (code và bài; phần siết thêm cùng bàn giao; sửa một con số trong bàn giao). Phiên chạy bằng agent trong phiên điều phối nên móc của kho không đo mức đầy.
