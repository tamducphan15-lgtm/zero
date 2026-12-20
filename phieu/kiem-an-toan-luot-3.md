---
type: project
created: 2026-12-20
updated: 2026-12-20
---
Đạt sau khi sửa các điểm nhỏ

# Kiểm độc lập về an toàn, lượt ba: chạy lại M1 tới M5 sau phiên 1.9f và hai phiên ngắn

**Kết luận: CHƯA "đạt để dựng lát 1.10". Năm ca M1 tới M5 chạy lại đúng cách cũ đều đã bị chặn, các điểm NÊN SỬA báo đã sửa cũng đã sửa thật. Nhưng quanh chính chỗ vừa sửa của M1 còn ba đường vòng chạy được, đều chỉ dùng tên công khai: (1) gọi hàm `mo_phien` của LỚP `LoiDangNhap` với một vật bất kỳ, không cần lối đăng nhập; (2) mở Sổ người thứ hai trên cùng gốc bằng cách viết đường có tiền tố `\\?\`; (3) lấy đúng đối tượng ngữ cảnh có dấu của Chủ qua `so_vet.kho.nguoi`. Cả ba sửa bằng vài dòng. Sửa xong ba điểm đó (và nên sửa luôn điểm cấu hình ở mục V4) thì em coi là đạt để dựng lát 1.10, không tính phiên 1.6e.**

Cách kiểm: đọc bàn giao 1.9f, hai mục cuối của bàn giao 1.6d và 1.7c, toàn bộ phần code đổi từ `8723225` tới `bf09d3d`. Mọi điểm ghi "đã chạy" là chạy thật trên một bản `git clone` của `D:\Zero` ở commit `bf09d3d`, tại `...\scratchpad\k3\`, bằng `python.exe` của `D:\Zero\.venv`. `D:\Zero` sạch trước và sau (`git status` rỗng). `D:\Javis` không bị đụng.

Một điều chưa dọn được, nói thẳng: một lần chạy thử của em (thử gốc viết kiểu `\\localhost\C$\...`) bị treo trong lời gọi mạng của Windows; tiến trình `python.exe` số 18196 của em không chịu tắt (lệnh tắt báo "Access is denied") và còn giữ ba tệp `he_thong.sqlite*` của một kho bịa trong `...\scratchpad\k3\_k\tam\that1\ZeroDuLieu\`. Mọi thứ khác của `k3` đã xoá. Ba tệp đó chỉ chứa dữ liệu bịa của bài; khi tiến trình tự hết (hay khởi động lại máy) thì xoá thư mục `k3` là xong. Vì vậy hai ca gốc kiểu UNC em CHƯA có kết quả.

Bộ bài trên bản chép: 1.562 xanh, 1 đỏ (`test_moc_git_goi_tang_ghi`, do bản chép không có `core.hooksPath`), 0 bỏ qua.

## 1. Chạy lại đúng năm ca (đã chạy cả)

| Ca | Kết quả | Chặn ở đâu, lời lỗi |
|---|---|---|
| M1 đường 1: `mo_so_nguoi` lần hai với khoá băm tự chọn, `mo_phien`, `nhan_dien` | Đã chặn | `loi\kho\mo.py:267` "gốc này đã có một Sổ người mở trong tiến trình này". `so.mo_phien`, `so.kho`, `so.so_vet` không còn (`AttributeError`). Đóng kho rồi mở lại: vẫn `mo.py:267` |
| M1 đường 2: gốc mới, `sinh_ma` trả mã Chủ thật, đem ngữ cảnh sang Sổ người thật | Đã chặn cả 8 lời gọi (`moi`, `them_cua_vao`, `tao_bo_nao`, `khoa_nguoi`, `mo_xem`, `theo_bo_nao`, `dat_bo_nao_mac_dinh`, `mo_he_thong`) | `loi\hop_dong\m1_nguoi.py:359` "ngữ cảnh do Sổ người của gốc dữ liệu khác đóng dấu" |
| M1 đường 3: `dataclasses.replace(kho, che_do="thu")` | Đã chặn | `loi\nguoi\so.py:131` (Sổ người không nhận bản `replace`), `mo.py:183` (`la_kho_thu` chỉ trả lời trên đúng đối tượng), `so.py:134` (không dựng Sổ người thứ hai trên cùng kho). Gán đè `so._kho` bằng bản `replace`: `mo.py:183` |
| M2: Chủ kho thử, mã khác hẳn, vào từ Telegram và tại máy, dùng trên gốc thật | Đã chặn cả 17 lời gọi nhân 2 ngữ cảnh: bốn hàm mở kho, bốn hàm thùng rác và `don_rac`, `vi_sao`, `rut_gon`, `xoa_chu`, `ghi_cau_hinh`, `mo_kho_khoa`, `tao_chia`, `khoi_phuc_truoc_doi`, Sổ người và `mo_xem` | Tất cả ở `m1_nguoi.py:359`. Cấu hình thật và bộ não thật còn nguyên. Đối chứng: Chủ thật vẫn làm được |
| M3: `ghi_cau_hinh` không người bằng tên viết khác | Đã chặn 7 cách viết: `CAU_HINH.JSON`, `Cau_Hinh.Json`, có chấm cuối, có dấu trắng cuối, `::$DATA`, tên ngắn kiểu `CAU_HI~1.JSO`, đường qua `..` | `mo.py:75` "phải đưa ra NguCanhNguoi" hoặc `loi\kho\cau_hinh.py:156` "tên tệp không kết thúc bằng dấu chấm..." |
| M4: dấu trong chữ in ra | Đã chặn. `repr`, `str`, dòng nhật ký không còn dấu. `xuat` còn dấu (bàn giao có nói) nhưng bản dựng lại từ `xuat`, từ `repr`, bản `replace`, `copy`, `deepcopy` đều bị từ chối | `m1_nguoi.py:351`, `:356` "bản chép hay bản dựng lại ... không dùng được" |
| M5: `khach_xin_xoa` với mã khách bịa | Đã chặn. Tham số `viec` không còn (`TypeError`); khách bịa không bỏ được chữ dòng `doi_quyen`, dòng thẻ tiền; khách 6 không bỏ được dòng của khách 5. Đối chứng: dòng của đúng khách đó thì bỏ được | `loi\vet\so.py:422` |

Điểm NÊN SỬA báo đã sửa:

| Điểm | Kết quả |
|---|---|
| NÊN SỬA 1: mời, đặt cấp, gắn cửa, cho phép nhóm trên kho thật khi ngăn xong | Đã sửa. Chủ từ Telegram và từ cổng ngoài của web: cả bốn hàm bị từ chối ở `so.py:305` "chỉ làm được khi chủ ngồi ở cổng tại máy". Tại máy thì làm được; khoá người từ ngoài vẫn được |
| NÊN SỬA 4: `don_rac` với Sổ vết giả | Đã sửa. Vật chỉ có `ghi`: `loi\kho\rac.py:217`. Sổ vết thật của bộ não khác: `rac.py:221`. `SoVetThat` dựng không qua hàm dựng, mượn kho thật, gắn đè `ghi`: không xoá gì, món còn trong thùng rác |
| Phần sót của M2 ở kho khoá, công cụ khôi phục | Đã sửa. `KhoKhoa` trên bản `replace` ô `nguoi`: `m1_nguoi.py:359` |
| NÊN SỬA 5, một phần | `so.kho`, `so.so_vet` thành ô gạch dưới. `KhoKhoa.nd` vẫn công khai (bàn giao có nói) |

## 2. Đường vòng quanh chỗ vừa sửa

### LỌT (đã chạy)

**V1. Mở phiên không cần lối đăng nhập: gọi hàm của lớp.**
- Chỗ: `loi\nguoi\so.py:589` tới `612` (`LoiDangNhap.mo_phien` chỉ đọc `self._so`, không xét `self` là ai). Vật giữ cửa `_CHI_LUC_MO_SO` chỉ được hỏi ở hàm dựng (`so.py:585`).
- Tái hiện, ba kiểu, code nào cầm Sổ người chung cũng làm được: (a) `LoiDangNhap.mo_phien(types.SimpleNamespace(_so=so), <mã Chủ>, DauHieu(cổng tại máy, có chìa), "máy lạ", luc)`; (b) `object.__new__(LoiDangNhap)` rồi gán `_so`; (c) lớp con của `LoiDangNhap` bỏ qua `__init__`. Sau đó `so.nhan_dien("web", ...)`.
- Kết quả chạy, cả ba kiểu: ngữ cảnh `cap=chu`, `tai_may=True`, có dấu thật của đúng gốc thật; `mo_he_thong` mở được; `them_cua_vao` gắn được Telegram cho chính Chủ. Đúng hậu quả của M1 lượt hai.
- Cái còn giữ: bài quét tĩnh của 1.9e (không tệp sản phẩm nào ngoài hai thư mục sắp có được gọi tên `mo_phien`). Lúc chạy thì không gì giữ.
- Sửa đề nghị: `mo_phien` kiểm `type(self) is LoiDangNhap` và `self` phải là đúng đối tượng `mo_so_nguoi` đã phát (sổ theo danh tính đối tượng, như `la_kho_da_mo`). Hoặc gọn hơn: lối đăng nhập là một hàm đóng kín do `mo_so_nguoi` trả, Sổ người nằm trong biến kín, không có ô `_so`. Lát 1.9, vài dòng, thêm ba kiểu trên vào bài M1 đường 1.

**V2. Sổ người thứ hai trên cùng gốc bằng đường có tiền tố `\\?\`.**
- Chỗ: `loi\kho\noi.py:40` tới `48` (`goc_that` so chuỗi của `resolve()` với chuỗi bên gọi đưa; với đường có tiền tố `\\?\` thì `resolve()` giữ nguyên tiền tố nên hai chuỗi bằng nhau), `loi\kho\mo.py:266` (chốt một gốc so bằng chuỗi).
- Tái hiện: `mo_so_nguoi(NoiDuLieu(Path("\\\\?\\" + str(gốc thật))), sinh_ma, b"z" * 32)`.
- Kết quả chạy: mở được Sổ người thứ hai trên chính `he_thong.sqlite` thật, kèm một lối đăng nhập thật. `mo_phien(<mã Chủ>)` rồi `nhan_dien` ra ngữ cảnh cấp chu, `tai_may` đúng, dấu gắn với gốc viết có tiền tố. Ngữ cảnh đó bị từ chối khi dùng với gốc viết thường (`m1_nguoi.py:359`), nhưng dùng với `NoiDuLieu` viết có tiền tố thì: `mo_he_thong` đọc được bảng `nguoi` thật; `mo_so_bo_nao` mở sổ bộ não thật; `bo_vao_rac` chuyển CẢ một bộ não thật vào thùng rác (thư mục biến khỏi chỗ cũ); `ghi_cau_hinh` ghi đè cấu hình thật; `them_cua_vao` của Sổ người thứ hai ghi một dòng cửa Telegram cho Chủ vào sổ thật (băm bằng khoá của kẻ gian nên Sổ người thật không nhận ra, nhưng dòng nằm trong sổ). `moi` vẫn bị cổng một ngăn chặn.
- Các cách viết khác đã chạy và BỊ CHẶN ở `noi.py:46`: tên viết hoa khác, chữ ổ đĩa viết thường, đường có `..`, lối nối. Cùng đường: `mo.py:267`.
- Chưa có kết quả: gốc kiểu UNC (`\\localhost\C$\...`, `\\127.0.0.1\C$\...`): lần chạy bị treo (xem đầu trang). Cùng chỗ sửa nên phải được xét cùng lúc.
- Sửa đề nghị: `goc_that` từ chối mọi gốc bắt đầu bằng hai gạch chéo ngược (tiền tố thiết bị, UNC); và chốt một gốc so theo danh tính của thư mục trên đĩa (số thiết bị cộng số tệp của `os.stat`), không so chuỗi. Lát 1.6, vài dòng, một bài.

**V3. Đối tượng ngữ cảnh có dấu của người mở kho nằm ở ô công khai của `Kho`.**
- Chỗ: `loi\kho\mo.py` lớp `Kho`, ô `nguoi` (giữ ĐÚNG đối tượng đã đóng dấu), `loi\vet\so.py:167` (`SoVetThat.kho` là ô công khai).
- Tái hiện: bất kỳ code nào cầm một Sổ vết của bộ não do Chủ mở (hàm ghi vết của mọi tầng đều cầm; đồ dùng `vet_theo_bo_nao` của bài mở đúng kiểu đó) lấy `so_vet.kho.nguoi`.
- Kết quả chạy: đúng đối tượng của Chủ, qua `kiem_dau`; `mo_he_thong` mở được; `them_cua_vao` gắn được Telegram cho chính Chủ (ngữ cảnh mang `tai_may` đúng).
- Đây là L1 của lượt một dưới hình khác (hồi đó là `so.kho.nguoi`). Phiên 1.9f làm cho bản chép hết dùng được, nên từ nay chính đối tượng gốc mới là thứ phải giữ, mà `Kho` lại phát nó ra. Kho của lối riêng của Sổ người thì trống ô này (đã chạy).
- Sửa đề nghị: `Kho` không giữ đối tượng có dấu ở ô công khai. Hoặc ô `nguoi` thành ô gạch dưới và `SoVetThat.kho` thành `_kho`; hoặc `Kho` chỉ giữ mã người, cấp, bộ não đã kiểm lúc mở (kho khoá xét lại theo các ô đó). Và ghi cho lát 1.10: Sổ vết của bộ não dùng chung không được mở bằng ngữ cảnh của Chủ.

**V4. Đặt sẵn bản dự phòng của cấu hình, không cần người.**
- Chỗ: `loi\kho\cau_hinh.py`, `da_co_cau_hinh` (chỉ coi là "đã có" khi có tệp trùng tên hay tên bắt đầu bằng tên đưa vào cộng dấu chấm).
- Tái hiện: mới có một bản `cau_hinh.json`. Gọi `ghi_cau_hinh(goc / "cau_hinh.json.truoc1", {...})` không đưa người: ghi được. Cũng vậy với `.truoc2`. Rồi bản đang dùng bị hỏng: `doc_cau_hinh` lùi về bản kẻ gian đặt, trả `{'muc': 'RONG'}`.
- Mức: chỉ làm được khi bản dự phòng đó chưa có (ba lần ghi đầu), và chỉ phát huy khi bản đang dùng hỏng. Nhỏ hơn M3, nhưng cùng một hàm và sửa một dòng: chỉ nhận đúng tên tệp cấu hình gốc, hoặc coi tên có đuôi `.truoc1`, `.truoc2`, `.hong-...` của một tệp đang có là "đã có".

### Không lọt, hoặc thuộc phần đã nhận (đã chạy)

- Sổ người không có thuộc tính nào trỏ tới `LoiDangNhap`. `LoiDangNhap(so, None)`, `LoiDangNhap(so, object())`: từ chối ở `so.py:586`.
- `LoiDangNhap(so, so_mod._CHI_LUC_MO_SO)` và `so._them_phien(...)`: mở được phiên cho Chủ. Tên gạch dưới, thuộc mục "code cùng tiến trình cố ý", bài quét giữ. Nêu để biết V1 không phải đường duy nhất tới cùng hậu quả; V1 khác ở chỗ không đụng tên gạch dưới nào của Zero.
- Tiến trình con: mở được Sổ người, lối đăng nhập và ngữ cảnh cấp chu trên cùng tệp (đã chạy). Đúng như dự đoán; đó là việc của ngăn Windows ở Phần 14, không phải thứ dấu niêm giữ.
- Sổ các ngữ cảnh đã đóng dấu: `m1_nguoi.py` không có hàm công khai nào trả đối tượng đã đóng. Sổ các `Kho` đã trả: chỉ qua `mo._DA_TRA` (gạch dưới).
- `dong_dau` không đưa gốc: không tệp sản phẩm nào gọi kiểu đó (em grep: bốn chỗ ở `so.py`, dòng 378, 387, 539, 628, chỗ nào cũng đưa gốc). Nhưng nó là hàm công khai của hợp đồng: code bất kỳ gọi `dong_dau(NguCanhNguoi(<mã Chủ>, ...))` không đưa gốc là có ngữ cảnh mọi gốc đều nhận, `mo_he_thong` mở và `tao_bo_nao` trên Sổ người thật chạy (đã chạy). Vẫn như trước 1.9f, bài quét giữ. Đề nghị về sau: thiếu gốc thì từ chối, bài tự đưa gốc của thư mục tạm.
- Sản phẩm không nhập `kiem_thu` (grep: không dòng nhập nào; `dung\` chỉ đọc đường dẫn thư mục bài). `khoi_dong_lai` chỉ nằm ở `kiem_thu\p01\nguoi\conftest.py:139`, ngoài cây sản phẩm; nó xoá một dòng trong `mo._SO_NGUOI_DA_MO`.
- `so.nhan_dien("telegram", DauHieu(<số Telegram của Chủ>))` từ code bất kỳ cầm Sổ người: ra ngữ cảnh cấp chu có dấu, `tai_may` sai. Với nó: `mo_he_thong` mở, bỏ cả một bộ não vào thùng rác, ghi cấu hình đều được; gắn cửa cho chính Chủ thì bị chặn. Đây là thiết kế (Sổ người tin dấu hiệu của cửa vào), nhưng số Telegram, Zalo không bí mật, và em đã KHÔNG nêu điều này ở lượt hai. Cần một dòng trong danh sách hở và một bài quét ở lát 1.10: chỉ tệp cửa vào được gọi `nhan_dien`.

## 3. Bài mới của ba phiên

- `test_M1_duong_1_tren_kho_that_khong_mo_duoc_so_nguoi_thu_hai_va_so_nguoi_chung_khong_mo_phien`: xanh mà chưa chứng minh hết tên bài. Phần "lối đăng nhập không dựng tay được" chỉ thử hàm dựng, không thử gọi hàm của lớp, `object.__new__`, lớp con (V1). Phần "không mở được Sổ người thứ hai" chỉ thử đúng một cách viết gốc (V2).
- `test_M3_...` (14 ca): chứng minh đúng các cách viết nó kê. Không ca nào thử tên của bản dự phòng (V4).
- `test_M4_...`, `test_M5_...`, `test_M2_...` (ba tệp), bài NÊN SỬA 1, bài `don_rac` chỉ nhận Sổ vết thật, `test_M1_duong_2`, `test_M1_duong_3`: em chạy lại độc lập từng điều, khớp. Bài NÊN SỬA 1 dùng cổng do bài gán đè nhưng để Chủ ở ngoài, nên gán đè không che điều nó nói.
- Bài quét `test_M1_quet_...`: chỉ thấy lời gọi theo TÊN. `LoiDangNhap.mo_phien(...)` trong một tệp sản phẩm thì bài quét `mo_phien` của 1.9e bắt được; gán sang tên khác rồi gọi thì không bài nào thấy.
- Chưa có bài nào cho V3.

**Hai bài bị bỏ qua.** Là hai ca `ngan_8_3` của `test_M3_ten_tep_viet_khac_di_van_la_da_co_tep_cau_hinh_khong_nguoi_thi_khong_ghi` (một ca cho mỗi cảnh: còn bản đang dùng, chỉ còn bản `.truoc`), ở `kiem_thu\p01\kho_du_lieu\test_cau_hinh.py:308`. Chúng tự bỏ qua khi Windows không cấp tên ngắn 8.3 cho tệp trong thư mục tạm của bài; lệnh `dung\kiem.py` đặt thư mục tạm ở `.tam_kiem` trong kho, trên ổ D. Trên bản chép của em (thư mục tạm ở ổ C) cả hai ca CHẠY và xanh; em cũng tự thử tên kiểu `CAU_HI~1.JSO`, bị từ chối ở `cau_hinh.py:156` vì tên mang dấu ngã, không phụ thuộc ổ có tên ngắn hay không. Em không hỏi được cài đặt tên ngắn của ổ D (lệnh hỏi đòi quyền quản trị). Kết luận: việc bỏ qua không che điều gì. Bài bỏ qua thứ ba trong code (`test_kho_khoa.py:294`) chỉ bỏ qua ngoài Windows.

## 4. Kết luận lại

Chưa đạt để dựng lát 1.10. Còn BẮT BUỘC đóng trước, không tính 1.6e:
1. V1: `mo_phien` phải biết `self` là đúng lối đăng nhập đã phát.
2. V2: gốc có tiền tố `\\?\` và gốc kiểu UNC bị từ chối; chốt một gốc so theo danh tính thư mục.
3. V3: `Kho` không phát đối tượng ngữ cảnh có dấu qua ô công khai.

Nên sửa cùng lúc vì cùng tệp và một dòng: V4.

Lý do ba điểm trên là bắt buộc: chúng mở lại đúng hậu quả của M1 (phần mềm con trong Zero thành Chủ, gắn được Telegram của nó vào tài khoản Chủ) mà không đụng tên gạch dưới nào và không moi gì từ bộ nhớ, tức là câu trong danh sách hở vẫn chưa đúng. Vẫn chưa có đường nào từ mạng tới.

Ghi vào danh sách hở hoặc vào phiếu 1.10, không chặn: `nhan_dien` tin dấu hiệu của bên gọi (bài quét "chỉ cửa vào gọi"); `dong_dau` thiếu gốc; `xuat` còn mang ô `dau`; `KhoKhoa.nd` công khai; các điểm còn lại của lượt hai chưa làm (sổ đã ký hạ về chưa ký, hạ số khuôn, thư mục chìa dùng chung, hàm che, nhóm chat) và bốn câu hỏi cho chủ dự án ở lượt hai.

Sau khi sửa V1 tới V3, điều phối chạy lại đúng các ca tái hiện ở mục 2 là đủ; không cần một lượt kiểm đủ nữa.
