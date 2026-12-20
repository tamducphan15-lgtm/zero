---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bàn giao phiên nối 1.7c: sàn tầng kho của thùng rác, dòng `rac` không được tin, kho hệ thống chỉ cấp chu mở

Phiếu 1.7, bước 6 (bản sửa thiết kế số 5; điểm L5 và phần còn lại của L4 của báo cáo kiểm an toàn). Phiên chỉ làm bước 6. Không đụng `loi\nguoi\`, `loi\vet\`, `goc\`, `bo_bai\`, `dung\`. Không làm NÊN SỬA 13 (giờ do bên gọi đưa), để ngỏ đúng bản sửa 5. Móc an toàn không chặn lần nào.

## 1. Kết quả chạy thật

- `uv run dung\kiem.py ghi`: "1446 passed in 31.13s", "Tầng ghi: xanh trong 31.9 giây (trần 60)."
- `uv run dung\kiem.py lat 1.7`: "Bảng phủ tới lát 1.7: 44 mục đã tới, 1148 mục chưa tới, 0 chỗ đỏ.", "Lát 1.7: xanh (40.2 giây)." Dòng nhãn câu 244 (T1.23) hết đỏ.
- Trước phiên: 1425 bài. Sau phiên: 1446 (thêm 21 ca chạy, tính cả ca theo tham số). Không bài nào phải gắn nhãn `cham`.
- Bài viết trước, thấy đỏ rồi mới sửa code: lần chạy đầu trên `kiem_thu\p01\rac` và `test_mo_kho.py` là "20 failed, 105 passed" (hai ca Chỉ hỏi của câu 234 xanh sẵn, đúng như bản sửa 5 nói code 1.7b đã làm). Sau khi sửa code: "125 passed".
- Bài của lát 1.8, 1.9 không bài nào đỏ vì luật kho hệ thống chỉ cấp chu mở: `loi\nguoi\so.py` vẫn mở bằng ngữ cảnh cấp chu (hằng dựng sẵn và ngữ cảnh của chủ đầu tiên), không phải sửa gì ở đó.

## 2. Đã làm, theo từng gạch của bước 6

**Bỏ tự tạo bảng** (`loi\kho\rac.py`): `_mo_so` không còn chạy lệnh tạo bảng; bảng `rac` do bước đổi khuôn 0002 tạo lúc mở sổ. Đường thùng rác lấy từ `NoiDuLieu.thung_rac`. CHƯA TRỌN: hằng chữ `_KHUON` còn nằm trong tệp, không lệnh nào chạy nó, xem mục 6 điểm 1.

**Sàn tầng kho của `bo_vao_rac`**: cấp khach không bỏ được món nào; món loại bo_nao chỉ ngữ cảnh cấp chu; món khác chỉ bỏ được ở đúng bộ não mình đang ở, trừ cấp chu. Xét trước khi mở sổ nào.

**Dòng `rac` đọc lại từ sổ không được tin** (hàm `_mon_tin_duoc`): mã món đúng khuôn `rac_`, loại nằm trong bốn loại, `bo_nao` đúng khuôn; ở sổ bộ não thì `bo_nao` phải bằng bộ não của sổ đang mở và loại không phải bo_nao; ở sổ hệ thống thì loại phải là bo_nao và `bo_nao` bằng `cho_cu`; món hội thoại thì `cho_cu` phải đúng khuôn mã hội thoại. Hàm trả mã bộ não đã kiểm, mọi đường dẫn (nền để xoá, chỗ lấy lại) tính từ gốc dữ liệu cộng mã đó. Dùng ở cả bốn hàm: `lay_lai` từ chối; `liet_ke_rac` không hiện; `bo_vao_rac` gọi lại cùng mã mà dòng cũ không tin được thì từ chối; `don_rac` không ghi vết, không xoá, kê món đó vào `hong`, các món thật vẫn được dọn.

**Lấy lại và liệt kê món loại bo_nao (câu 244)**: `so="he_thong"` chỉ ngữ cảnh cấp chu (từ chối, không trả danh sách trống); `_duoc_lay_lai` với món loại bo_nao chỉ nhận cấp chu. Quản lý vẫn lấy lại chat, tệp, ghi chú của bộ não mình.

**Lối nối** (hàm `_can_khong_loi_noi`): thư mục `thung_rac\`, `thung_rac\<bo_nao>\`, `bo_nao\<mã>\tep\` là lối nối, lối tắt, hay nằm sau một lối nối thì cả bốn hàm từ chối ngay sau khi mở sổ, không gỡ lối nối. Với sổ hệ thống thì xét theo từng món.

**`loi\kho\mo.py`**: `_duoc_mo` thêm luật kho hệ thống chỉ cấp chu mở, và một dòng theo đề nghị của 1.6d (lời giao việc cho làm): loại khoa thì cấp khach bị từ chối. Thêm ba dòng chú thích đầu tệp. Không sửa gì khác.

**Câu 234, cấp Chỉ hỏi**: thêm bài, code không phải đổi.

**Tệp chỉ đọc trên Windows**: `_xoa_han` gọi `_bo_han`; gặp tệp thường mang cờ chỉ đọc thì gỡ cờ của đúng tệp đó rồi xoá. Chỉ chạy trên đường đã qua chốt "nằm hẳn trong thư mục của món"; bị khoá thoáng qua, lối tắt, thư mục thì ném nguyên lỗi như cũ.

**Không thêm loại món.**

**Tệp sửa**: `loi\kho\rac.py`, `loi\kho\mo.py`, `kiem_thu\p01\rac\test_thung_rac.py`, `kiem_thu\p01\kho_du_lieu\test_mo_kho.py`. Không đụng `conftest.py`.

## 3. Đường vượt rào nào, bài nào giữ

| Đường của báo cáo | Bài | Bị chặn bằng |
|---|---|---|
| L5 ca 1: khách của bộ não một gọi `bo_vao_rac(loai="bo_nao", cho_cu=<bộ não hai>)` | `test_l5_nguoi_cua_bo_nao_mot_ke_ca_khach_khong_bo_duoc_thu_cua_bo_nao_hai` (4 ca: khach, chi_hoi, thanh_vien, quan_ly) | `TuChoi`; cây tệp của hai bộ não y nguyên, không có thư mục thùng rác, không dòng `rac` nào. Kèm: bỏ bộ não mình đang ở, bỏ tệp, ghi chú, chat của bộ não hai, Quản lý của bộ não hai bỏ cả bộ não hai: đều `TuChoi` |
| L5, sàn "cấp khach không bỏ món nào" | `test_cap_khach_khong_bo_duoc_mon_nao_con_cap_chu_bo_duoc_mon_cua_bo_nao_khac` | `TuChoi` cả với món khách tự tạo; cấp chu ở bộ não khác vẫn bỏ được |
| L5 ca 2: dòng `rac` ghi tay `bo_nao='..'`, `ma='rieng'`, `don_rac` xoá hẳn `rieng\` | `test_l5_dong_rac_sua_tay_thi_don_rac_tu_choi_mon_do_khong_xoa_gi_ngoai_thung_rac` (4 ca: đúng ca người kiểm; `bo_nao` là bộ não khác; loại bo_nao trong sổ bộ não; `cho_cu` hội thoại không phải mã) | Món vào `hong`, không dòng vết, dòng còn `trong_rac`; `rieng\` và thùng rác của bộ não hai y nguyên; món thật cùng hạn vẫn được dọn; `liet_ke_rac` không hiện, `lay_lai` `TuChoi`, chạy thử không kê |
| L5 ca 2, ở sổ hệ thống | `test_l5_dong_rac_sua_tay_o_so_he_thong_cung_khong_lam_don_rac_xoa_ra_ngoai` | ba dòng sửa tay: không xoá gì, không vết |
| Lối nối ở `tep\`, `thung_rac\<bo_nao>\`, `thung_rac\` (điểm N6 lượt kiểm hai) | `test_tep_hay_thung_rac_cua_bo_nao_la_loi_noi_thi_moi_ham_tu_choi_khong_chuyen_tep_nao` (3 ca, lối nối thư mục thật trong `tmp_path`) | bảy lời gọi của bốn hàm đều từ chối; thư mục đích y nguyên; lối nối còn đó |
| L4, phần còn lại: khách mở `he_thong.sqlite`, đọc bảng `nguoi` | `test_mo_kho.py::test_l4_kho_he_thong_ham_mo_cong_khai_chi_nhan_cap_chu_khach_khong_mo_kho_khoa` (4 ca) | `TuChoi` ở `mo_he_thong` và `mo_kho`, có hay không cờ tạo, không tệp nào sinh ra; cấp chu ở bộ não khác mở được; khách không cầm được kho khoá trần |
| Câu 244 | `test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc` (đổi, mục 4) | năm ngữ cảnh không phải cấp chu: xem và lấy lại đều `TuChoi` |
| Câu 234, Chỉ hỏi | `test_chi_hoi_ma_la_nguoi_xoa_hay_nguoi_tao_thi_thay_va_lay_lai_duoc_mon_do` (2 ca) | thấy và lấy lại đúng món của mình, không món khác |
| Tệp chỉ đọc | `test_don_mon_co_tep_chi_doc_thi_go_co_cua_tep_trong_thung_rac_roi_xoa` | dọn xong hai món; tệp chỉ đọc ngoài thư mục món còn nguyên cờ |
| Không tự tạo bảng | `test_rac_py_khong_tu_tao_bang_rac_bang_do_buoc_doi_khuon_tao` | bỏ bảng rồi gọi bốn hàm: không hàm nào tạo lại; quét mã: không lời gọi nào chạy `_KHUON` |

Nhãn: bài thùng rác là T1.23 lát 1.7; câu 244 nằm ở `NHAN_244` (bài bộ não và bài L5 ca 1). Bài L4 là T1.16 lát 1.6.

## 4. Bài cũ đã đổi

1. `test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc`: nhãn từ `NHAN_234` sang `NHAN_244`. Trước: Thành viên và Quản lý bộ não khác xem sổ hệ thống nhận danh sách trống, Quản lý của chính bộ não bị bỏ thấy và lấy lại được. Nay: mọi ngữ cảnh không phải cấp chu (thêm Thành viên, Chỉ hỏi, khách của bộ não hai) đều `TuChoi` cả xem lẫn lấy lại; cấp chu đang ở bộ não hai lấy lại. Thêm nửa sau câu 244: Quản lý bộ não hai lấy lại được ghi chú và chat của bộ não mình. Lý do: câu 244 và luật kho hệ thống chỉ cấp chu mở. Đây là đúng một bài người kiểm thấy đỏ khi vá sớm.

Không bài nào bị xoá, bỏ qua hay làm yếu. Không đụng bài của lát khác ngoài việc thêm một bài vào `test_mo_kho.py`.

## 5. Chỗ tự chọn kỹ thuật

- Dòng `rac` không tin được trong `don_rac`: từ chối theo từng món (vào `hong`), không dừng cả lần gọi, và không chiếm chỗ trong `toi_da` của món thật. Chạy thử cũng kê chúng ở `hong`.
- `con_lai` nay tính trên mọi dòng quá hạn, kể cả dòng không tin được.
- Người không phải cấp chu gọi `so="he_thong"`: `TuChoi`, không phải danh sách trống.
- Thư mục `tep\` viết khác hoa thường trên đĩa cũng bị coi là không phải đường thật (cùng cách so chuỗi của `la_duong_that`).
- Thiếu bảng `rac` (sổ hỏng khuôn) thì lỗi SQLite đi thẳng ra, không bọc.

## 6. Chờ điều phối

1. **Hằng `rac._KHUON` chưa bỏ được.** Bài `test_bang_cua_buoc_0002_dung_khuon_ba_tep_code_dang_tu_tao` của 1.6b (`kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py`, ngoài mục 7 của phiếu 1.7) đọc `rac._KHUON` để so khuôn và chạy lại lệnh đó; bỏ hằng là hai ca của bài đó đỏ. Phiên giữ chữ của hằng, không lệnh nào chạy nó, và bài mới chỉ giữ được "đúng một chỗ còn chữ lệnh tạo bảng, không lời gọi nào chạy". Phiếu đòi "không còn lệnh tạo bảng": cần cho đụng `test_doi_khuon_0002.py` (bỏ `rac._KHUON` khỏi `_khuon_code`, hoặc chép khuôn vào bài) rồi bỏ hằng và siết dòng đếm về 0. Phiên 1.8d (`so._KHUON`) và 1.9b (`bang._KHUON`) sẽ gặp đúng chỗ này.
2. **Dòng thứ hai ở `mo.py`** (khách không mở kho khoá): phiếu ghi "đúng một luật", lời giao việc cho thêm; làm theo lời giao việc.
3. **Xem sổ hệ thống trả `TuChoi` thay cho danh sách trống** với người không phải cấp chu: lát 10.2 có màn hình thì bên gọi phải bắt lỗi này.
4. **NÊN SỬA 13** (giờ do bên gọi đưa): không làm, đúng bản sửa 5.
5. Ô `vet` của dòng `rac` bị điền tay thì lần dọn không ghi vết mới (điểm nhỏ của báo cáo): không thuộc bước 6, chưa sửa.

## 7. Chưa làm, chưa chắc

- Nhánh Linux chưa chạy (lối nối bằng symlink, cờ chỉ đọc không cản xoá ở đó).
- Bài tệp chỉ đọc chỉ thử tệp thường; không thử thư mục mang cờ chỉ đọc.
- Sau lần ghi, chưa ai ngoài phiên đọc lại `rac.py`.

## 8. Việc để lại cho phiên sau

- **Điều phối**: mục 6 điểm 1 trước 1.8d.
- **1.9b**: khi Sổ người chuyển sang lối riêng, không còn chỗ sản phẩm nào ngoài thùng rác và đường dựng chủ đầu tiên gọi `mo_he_thong` công khai.
- **1.9e**: bốn hàm thùng rác vẫn đi qua `mo.can_nguoi`.
- **Lát 2.2, 10.2**: nới sàn (ai xoá bộ não, khách xoá được gì) theo bảng quyền; không tự nới ở kho.

## 9. Số lần gọi công cụ

Khoảng 28 lần lúc ghi bàn giao này (trần 45). Dừng ở chỗ sạch.

**Thêm sau khi điều phối gỡ điểm 1 của mục 6** (bài khuôn 0002 tự mang khuôn, commit 8d85f2f): đã bỏ hẳn hằng `_KHUON` và mọi chữ lệnh tạo bảng khỏi `rac.py`; bài `test_rac_py_khong_tu_tao_bang_rac_bang_do_buoc_doi_khuon_tao` nay giữ đúng chữ phiếu "không còn lệnh tạo bảng" (đỏ trước khi bỏ hằng, xanh sau). Điểm 1 của mục 6 đã đóng.

## Phiên ngắn: thùng rác so gốc ngay ở bốn hàm, `don_rac` chỉ nhận Sổ vết thật (M2 và NÊN SỬA 4 của lượt kiểm thứ hai)

- **Vì sao.** Sau 1.9f bốn hàm của `rac.py` vẫn gọi `can_nguoi(nguoi)` trần; ngữ cảnh gốc khác chỉ bị chặn ở lần mở sổ qua `mo`. `don_rac` nhận mọi vật có hàm `ghi` làm Sổ vết.
- **Đã sửa, chỉ `loi\kho\rac.py`** (ghi git `481a9cd`).
  - Hàm trong mới `_goc(noi)`; `bo_vao_rac`, `lay_lai`, `liet_ke_rac`, `don_rac` gọi `mo.can_nguoi(nguoi, _goc(noi))` ở dòng đầu. Không còn chỗ gọi trần nào trong `loi\kho\`.
  - Hàm trong mới `_so_vet_that(so_vet, kho=None)`, nhập `SoVetThat` bên trong hàm (tránh vòng nhập). `don_rac` gọi hai lần: trước khi mở sổ (đúng kiểu `SoVetThat`, không nhận lớp con; ô `kho` là đúng đối tượng `mo.la_kho_da_mo` nhận), và ngay sau khi mở sổ (kho của Sổ vết cùng loại, cùng `cua`, cùng gốc, cùng đường tệp với sổ đang dọn). Chạy thử cũng đòi. `_don_mot` kiểm lần ba rồi ghi bằng hàm `ghi` của LỚP, nên hàm `ghi` gắn đè lên đối tượng không thay được lần ghi thật.
- **Bài thêm** (`kiem_thu\p01\rac\test_so_goc_va_so_vet_that.py`, tệp mới, 2 bài, nhãn T1.23, cả hai đỏ trước khi sửa).
  - `test_M2_ngu_canh_dong_dau_o_goc_khac_bi_tu_choi_ngay_o_bon_ham_thung_rac_khong_mo_so_nao`: tái hiện đường M2 phần thùng rác. Ba gốc do `dung_so` của lát 1.9 dựng, ba ngữ cảnh lạ có dấu thật (Chủ kho thử từ Telegram, Chủ kho thử tại máy, Chủ gốc thật khác; cùng mã Chủ, cùng mã bộ não) nhân 9 lời gọi (bỏ một tệp, bỏ cả bộ não, lấy lại, liệt kê, dọn với giờ tương lai xa, cả sổ bộ não lẫn sổ hệ thống): đúng lời "gốc dữ liệu khác", `_mo_so` không được gọi lần nào (đây là chỗ đỏ trước khi sửa), mọi tệp của gốc y nguyên từng byte, bảng `rac` và số dòng vết của hai sổ không đổi. Đối chứng: Chủ đúng gốc liệt kê và dọn được.
  - `test_don_rac_chi_nhan_so_vet_that_tren_dung_so_dang_don_vat_gia_thi_tu_choi_khong_xoa`: tái hiện NÊN SỬA 4. Chín vật bị từ chối đúng lời "Sổ vết thật", cả dọn thật lẫn chạy thử, món còn nguyên, ô `vet` trống, hàm giả không được gọi: vật chỉ có `ghi`; vật có `ghi` kèm ô kho thật; `SoVetGia`; lớp con của `SoVetThat`; đúng kiểu không qua hàm dựng; đúng kiểu mà kho là bản chép; Sổ vết thật của kho hệ thống; của bộ não khác; của bộ não cùng mã ở gốc khác. Thêm: dọn sổ hệ thống với Sổ vết của bộ não bị từ chối; Sổ vết thật bị gắn đè `ghi` thì dòng vết vẫn vào sổ thật.
- **Bài cũ của lát 1.7 đổi, lý do chung: `don_rac` không còn nhận Sổ vết giả.** `kiem_thu\p01\rac\conftest.py`: đồ dùng `so_vet` nay là `SoVetThat` trên sổ bộ não một trong `tmp_path`; thêm đồ dùng `mo_vet` (mở Sổ vết thật của một bộ não hay kho hệ thống, đóng kho khi bài xong) và hàm `doc_vet`. Trong `test_thung_rac.py`, `so_vet.dong` thành `_vet(so_vet)` (đọc thẳng bảng), không bỏ khẳng định nào. Từng bài:
  - Chỉ đổi cách đọc dòng vết (12 bài): `test_khong_dua_ra_nguoi_dang_dung_thi_bon_ham_deu_tu_choi`, `test_het_han_thi_may_xoa_va_moi_mon_mot_dong_vet`, `test_don_rac_co_chay_thu_va_gioi_han_khoi_luong`, `test_chi_viec_he_thong_mang_cap_chu_moi_don_duoc`, `test_xoa_hong_giua_chung_thi_lan_sau_don_tiep_van_chi_mot_dong_vet`, `test_rac_py_khong_tu_tao_bang_rac_bang_do_buoc_doi_khuon_tao`, `test_l5_dong_rac_sua_tay_thi_don_rac_tu_choi_mon_do_khong_xoa_gi_ngoai_thung_rac`, `test_tep_hay_thung_rac_cua_bo_nao_la_loi_noi_thi_moi_ham_tu_choi_khong_chuyen_tep_nao`, `test_don_mon_co_tep_chi_doc_thi_go_co_cua_tep_trong_thung_rac_roi_xoa`; và ba bài chỉ nhận Sổ vết thật qua đồ dùng, chữ không đổi: `test_don_rac_khong_bao_gio_xoa_ra_ngoai_thung_rac`, hai bài trên có tham số.
  - `test_khong_ghi_duoc_vet_thi_khong_xoa`: lớp giả `SoHong` thay bằng Sổ vết thật mà hàm `ghi` của lớp bị bài gán đè cho hỏng (`monkeypatch`); thêm khẳng định sổ vết không có dòng nào.
  - `test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc`, `test_l5_dong_rac_sua_tay_o_so_he_thong_cung_khong_lam_don_rac_xoa_ra_ngoai`: dọn sổ hệ thống nên lấy Sổ vết thật của kho hệ thống bằng `mo_vet(None)`.
- **Tệp lát 1.9** `kiem_thu\p01\nguoi\test_lot_moi_luot_hai.py`: bảng gọi trần của bài quét M2 nay rỗng (gỡ dòng `rac.py`); lời ghi chú trên `CHUA_SO_GOC` sửa từ "ba chỗ" thành một chỗ. `CHUA_SO_GOC` vẫn là `{"mo.can_nguoi"}` (không có tên nào của `rac`).
- **Chỗ tự chọn kỹ thuật.** Ghi vết bằng hàm của lớp thay vì của đối tượng (chặt hơn lời giao). So kho của Sổ vết với sổ đang dọn bằng bốn ô loại, `cua`, gốc, đường tệp, vì `don_rac` tự mở kết nối riêng nên không thể đòi cùng một đối tượng `Kho`.
- **Còn hở, chưa chắc.** `loi\nguoi\xem.py` vẫn gọi `so_vet.ghi` của đối tượng (ngoài tệp được đụng). Gán đè hàm `ghi` ở mức LỚP trong cùng tiến trình vẫn thay được lần ghi, như mọi thứ gạch dưới khác. Ô `vet` của dòng `rac` bị điền tay thì lần dọn không ghi vết mới: vẫn chưa sửa.
- **Kết quả, chạy thật.** `uv run dung/kiem.py ghi`: `1561 passed, 2 skipped`, "Tầng ghi: xanh trong 38.1 giây (trần 60)". `lat 1.7`: "Lát 1.7: xanh (38.2 giây)", bảng phủ 49 mục đã tới, 0 chỗ đỏ. `lat 1.9`: "Lát 1.9: xanh (38.2 giây)", 82 mục đã tới, 0 chỗ đỏ. `lat 1.8`: "Lát 1.8: xanh (38.4 giây)", 63 mục đã tới, 0 chỗ đỏ. Trước phiên 1.559 bài, thêm 2. Khoảng 17 lần gọi công cụ.
