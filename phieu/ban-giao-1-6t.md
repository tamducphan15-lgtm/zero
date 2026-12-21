# Bàn giao phiên 1.6t: chìa tạm cho kho khoá trên Windows

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 273; `ke-hoach-chay-nhanh.md` mục 3 phần a). Lát 1.6. Lần ghi: `3af4cb0` (code và bài), rồi lần ghi của tệp này.

## Đã làm gì

1. `loi\kho\chia.py`, nhánh Windows: có cách giữ chìa TẠM.
   - Tệp chìa là 32 byte ngẫu nhiên kèm dòng dấu (`thu` hay `that`, mã riêng của kho khoá, như cũ), gói thành `DAU_TAM` (`ZERO-CHIA-TAM-1`) cộng phần mã cơ số 64. Dấu tạm nằm ngay đầu tệp.
   - Bảo vệ chỉ bằng quyền tệp hẹp: `_can_quyen_hep` dùng phép xét sẵn có của `quyen_tep.py` (chủ và mọi dòng quyền phải là tài khoản chạy lõi, SYSTEM hay nhóm quản trị). Xét thư mục chìa TRƯỚC khi tạo tệp, xét chính tệp ngay sau khi tạo (rộng thì bỏ đúng tệp vừa tạo), và xét lại ở MỖI lần bóc trong `_doc_chia`.
   - Tệp này KHÔNG đặt quyền cho thứ gì (chỉ đọc quyền). Tệp chìa thừa hưởng quyền của thư mục chìa.
   - `boc` rẽ nhánh theo dấu ở đầu tệp: dấu tạm thì bóc; dấu khác trên Windows thì từ chối, có lời chú "CHỖ RẼ NHÁNH CỦA PHIÊN 1.6e".
   - `_doi_cach_giu_chia(duong, che_do, goc_that, ma_kho)`: mới khai chữ ký kèm lời chú các bước; gọi thì ném `ThieuChia`, không đổi tệp.
   - Giữ nguyên: mã riêng của kho trong khối, dấu `thu`/`that`, chốt một tệp chìa một gốc trong một tiến trình, thư mục chìa ngoài gốc, tên gạch dưới (`_doc_chia`, `_tao_chia_tep`). Nhánh Linux không đổi. Bỏ hằng `CHUA_CO_TREN_WINDOWS`.
2. Không viết tên tắt của cơ chế giữ chìa của Windows ở đâu. Móc an toàn không chặn lần nào.
3. Bài mới ở `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py` (nhãn T1.36, lát 1.6, câu 219, 235, 240):
   - `test_chia_tam_kho_khoa_cat_va_mo_duoc_khoa_that_khong_chia_gia`: dựng kho bằng `khoa_loi.cai_dat_khoa_loi_lan_dau`, cất và mở khoá chung, khoá của bộ não, token cá nhân; lấy khoá con của lõi; dò byte tệp chìa và mọi tệp dưới gốc (có `khoa.sqlite`): không giá trị khoá nào, không khoá con nào ở dạng đọc được hay cơ số 64.
   - `test_chia_tam_mat_tep_chia_hay_thay_tep_chia_khac_thi_khong_giai_duoc_khoa_nao`.
   - `test_chia_tam_quyen_tep_chia_rong_thi_tu_choi_boc_va_kho_khoa_khong_mo` (cấp Everyone trong `tmp_path`).
   - `test_chia_tam_thu_muc_chia_quyen_rong_thi_khong_tao_tep_chia` (chỉ Windows; Linux tự bỏ qua).
   - `test_dang_dung_chia_tam_chi_tra_dung_sai_va_cho_re_nhanh_cho_cach_giu_sau`.
4. `chia.dang_dung_chia_tam(noi) -> bool`: chỉ trả đúng hay sai, không ném lỗi, chỉ nhìn 16 byte đầu tệp chìa, không bóc. Không có tệp chìa, không có thư mục chìa, đưa thứ không phải nơi dữ liệu: sai.
5. Thời gian: tầng ghi 45,1 giây (trước 47). Không cần nhãn `cham`.

## Bài cũ đổi và vì sao

- `test_windows_chua_co_cach_giu_chia_thi_tu_choi_luu` (test_kho_khoa.py): BỎ, thay bằng năm bài trên. Lý do: luật đổi theo câu 262, Windows nay có chìa tạm nên "từ chối lưu" không còn là sự thật. Nhánh Linux của bài cũ (quyền 600, bóc ra 32 byte) nằm trong bài thứ nhất.
- Chìa giả `giu_chia_gia` và hằng `DAU_GIA`: BỎ hẳn. Ba tệp `test_dau_gan_goc.py`, `test_khoa_loi.py`, `test_lot_luot_nam.py` bỏ dòng nạp chìa giả và sửa câu ở đầu tệp. Mọi bài kho khoá, khoá của lõi nay chạy trên chìa tạm thật. Không bài nào còn dùng chìa giả.
- `test_lot_luot_nam.py` dòng 777 và 855 (hai bài quét "chia.py chỉ có hai tên công khai `goi`, `boc`"): thêm `dang_dung_chia_tam` vào danh sách cho phép. Lý do: việc 4 đòi một hàm công khai mới; hàm chỉ trả đúng hay sai, không bóc chìa.
- Thư mục bài `nguoi\`, `rac\`, `vet\`: không phải đổi gì.

## Kết quả chạy

- `uv run dung/kiem.py ghi`: `1673 passed, 2 skipped`, "Tầng ghi: xanh trong 45.1 giây (trần 60)". Hai bài bỏ qua là `ngan_8_3` trên ổ D.
- `lat 1.6`: "Tầng lat: xanh trong 45.9 giây", bảng phủ 0 chỗ đỏ. `lat 1.7`: xanh (45.5 giây). `lat 1.8`: xanh (45.6 giây).
- `lat 1.9`: `1673 passed, 2 skipped`, "Tầng lat: xanh trong 44.8 giây", bảng phủ 0 chỗ đỏ.
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."

## Chỗ tự chọn kỹ thuật

- Không ĐẶT quyền tệp, chỉ XÉT. Lý do: bài cấm đổi quyền thư mục thật, `quyen_tep.py` tự nhận là chỉ đọc, và tệp mới tạo thừa hưởng quyền thư mục chìa. Hệ quả: thư mục chìa phải hẹp quyền sẵn (xem mục lát 1.10).
- Chìa tạm cất ở dạng cơ số 64 trong tệp, không bọc thêm lớp nào: ai đọc được tệp là có chìa. Đúng như kế hoạch mục 3 (a) nói.
- Trên Windows, tệp chìa khuôn quyền 600 của Linux không bóc.
- `dang_dung_chia_tam` đặt ở `chia.py` và là tên công khai thứ ba của tệp đó.

## Lát 1.10 phải gọi gì

- Bước cài đặt tại máy: TỰ tạo thư mục chìa ngoài gốc dữ liệu và ĐẶT quyền hẹp cho nó (chỉ tài khoản chạy lõi, SYSTEM, nhóm quản trị; bỏ thừa hưởng) TRƯỚC khi gọi `khoa_loi.cai_dat_khoa_loi_lan_dau(noi, ma=..., luc=...)`. Thư mục rộng quyền thì lời gọi ném `ThieuChia` ("quyền tệp ...") hoặc `QuyenTepLa`, không tạo tệp chìa. Lệnh đặt quyền là việc của `loi\may_chu\`, chưa có ở tầng kho.
- Lối khởi động: như cũ, lấy đủ bốn khoá con bằng `khoa_loi.khoa_con_cua_loi` trước mọi việc; gọi `khoa_loi.soat_kho_khoa_luc_khoi_dong(noi)`; thêm `chia.dang_dung_chia_tam(noi)` để trang Cài đặt hiện dòng "kho khoá đang dùng chìa tạm". Bài quét chỗ gọi (nếu lát 1.10 có) nên kê thêm tên này.
- `ThieuChia` mang chữ "quyền" lúc khởi động nghĩa là tệp chìa hay thư mục chìa bị nới quyền: báo to, không tự sửa quyền.

## Phiên 1.6e sau này phải làm gì để chuyển từ chìa tạm

1. `goi`: tệp chìa mới trên Windows gói bằng cơ chế giữ chìa của Windows, mang dấu đầu tệp mới (khác `DAU_TAM`).
2. `boc`: ở chỗ có lời chú "CHỖ RẼ NHÁNH CỦA PHIÊN 1.6e", thêm nhánh cho dấu mới; nhánh `DAU_TAM` giữ lại để còn đọc được tệp cũ lúc chuyển.
3. Làm `_doi_cach_giu_chia` theo lời chú: bóc khối của tệp tạm qua `_doc_chia`, gói lại ĐÚNG khối đó (cùng dấu, cùng chìa thô) bằng cách mới, ghi tệp bên cạnh, bóc thử ra đúng khối cũ, rồi mới thay tệp. Chìa thô không đổi nên không dòng nào của kho khoá phải nhập lại. Chú ý chốt `_DA_BOC` theo đường tệp và luật "tệp chìa không ghi đè" của `_tao_chia_tep`.
4. Lối khởi động gọi hàm đó khi `dang_dung_chia_tam` trả đúng; sau khi chuyển, hàm trả sai.
5. Sửa bài: nhánh Windows của bài thứ nhất và bài thứ năm đang đòi dấu tạm; phép xét quyền tệp ở mỗi lần bóc nên giữ.

## Chưa làm, để lại

- Lệnh tại máy "làm chìa mới" khi mất chìa (kế hoạch mục 3 a, câu 260): không thuộc lời giao phiên này. Hiện mất tệp chìa mà kho còn dòng thì không có đường làm lại.
- Chưa có ai ngoài phiên này soát lại phép xét quyền của chìa tạm (đường chạy nhanh bỏ lượt kiểm an toàn).
- Chưa chắc: trên máy thật, thư mục chìa do người tạo tay ở gốc ổ D sẽ thừa hưởng quyền của nhóm người dùng đã đăng nhập, nên lần cài đầu sẽ bị từ chối cho tới khi bước cài đặt của lát 1.10 đặt quyền. Đây là hành vi mong muốn, nhưng chưa thử trên thư mục thật (bài chỉ chạy trong `tmp_path`).

## Điểm chờ điều phối

- Phiếu 1.6 và trang Nền kỹ thuật còn chữ "Windows từ chối lưu cho tới phiên 1.6e": cần sửa chữ ở lần khoá kế.
- Nhãn câu của năm bài mới dùng 219, 235, 240 (như bài cũ); chưa gắn câu 262 vì chưa rõ bảng phủ đã có dòng đó.

Số lần gọi công cụ: khoảng 20.
