# PHẦN 1 của Zero: trang chép gọn mọi bàn giao (lát 1.1 tới 1.15)

Soạn ngày 21/12/2026 ở lát chốt 1.15, cho chủ dự án và cho phiên đọc đối chiếu. Trang chỉ chép điều có trong tệp. Nguồn: 44 tệp `phieu\ban-giao-1-*.md` của lát 1.1 tới 1.14, `phieu\ban-giao-1-15.md`, `dung\hoan.tsv`, `phieu\ke-hoach-chay-nhanh.md`, các dòng 21/12 của `phieu\so-tien-do.md`, `goc\phu-tinh-nang-nho.tsv`, và nhãn `@bai(` trong `kiem_thu\`. Bài `kiem_thu\p01\chot\test_phan_1.py` giữ cho trang này đủ lát, đủ mục, đủ mọi dòng hoãn.

**Nói trước điều chưa xong.** Phần 1 là nền, chưa phải bản dùng được: chưa có chat, chưa có công cụ, chưa có model thật. Phần an toàn đang gác theo đường chạy nhanh (câu 262, 278): mục "Chỗ hở còn lại" kê từng chỗ hở, trong đó nhóm (a) là các chỗ hở an toàn chưa có dòng hoãn, để điều phối lập tờ ngoại lệ có hạn. Danh sách hoãn có 37 dòng. Bộ bài chưa lần nào chạy trên Linux (câu 286). Bốn mã tính năng NHỎ mà bảng giao cho Phần 1 chưa có bài mang nhãn (30.6, 30.11, 33.67, 35.60), xem mục soát NHỎ.

Cách đọc tên nguồn: "1-6g" nghĩa là tệp `phieu\ban-giao-1-6g.md`. Vài bàn giao gộp nhiều phiên trong một tệp: 1-5b có phiên 1.5c; 1-7 có phiên 1.7b; 1-8 có phiên 1.8b; 1-6g có phiên 1.6h; 1-6d và 1-7c có thêm các "phiên ngắn" ở cuối.

Số chạy thật mới nhất nằm ở `phieu\ban-giao-1-15.md`.

## Zero có gì sau Phần 1

### Lát 1.1. Kho code, lệnh chạy bài, bảng phủ (1-1)
- Môi trường riêng trong `D:\Zero`: `pyproject.toml`, `uv.lock`, Python 3.12.10, không cài gì ra ngoài kho.
- `dung\kiem.py`: tầng `ghi` (trần 60 giây), tầng `lat <mã>` (trần 10 phút, cả bài chậm và bộ gác), tầng `linux` (chưa có Linux thì đỏ), lệnh `van-tay`.
- `dung\phu.py`: nhãn `bai(ma_bai, lat=, ma=, cau=, nguyen_ly=)` và bảng phủ (câu trả lời, mã tính năng, mã Nguyên lý có bài hay chưa).
- `dung\moc_git\pre-commit`: mỗi lần ghi git chạy tầng ghi.
- `kiem_thu\conftest.py`: bài nào thiếu nhãn `@bai` thì dừng ngay. Bài ở `kiem_thu\p01\kho\`.

### Lát 1.2. Bộ gác chống lệch (1-2, 1-2b, 1-2d)
- `dung\gac.py`: so vân tay từng tệp `goc\`, soát phiếu 11 mục, câu trích nguyên văn, dòng danh mục nguyên văn, phạm vi tệp của lát, tệp riêng của điều phối.
- `dung\muc_day.py` và `.claude\settings.json` của kho: nhắc ở mức đầy 60%, khoá công cụ ở 70%, chặn nén. Đã thử với Claude Code thật 2.1.346 và model giả (`thu\1-2b\chay.py`).
- `dung\phieu.py`: sinh phiếu việc 11 mục từ dòng của lát.
- Tệp hoãn `dung\hoan.tsv` (1-2d): lát, câu, mã được gác không làm bảng phủ đỏ, nhưng được đếm và in ra.
- Tầng ghi nay chỉ chạy bài của bộ gác và của lát đang làm; cả bộ chạy ở tầng `lat` (1-2d).
- `CLAUDE.md` cho phiên con; bài ở `kiem_thu\p01\gac\`.

### Lát 1.3. Hợp đồng M1 tới M4 (1-3, 1-3b, 1-3c)
- `loi\hop_dong\chung.py`: kiểu gốc, ba hàm `kiem`, `gui`, `nhan`, kiểu `Tien`, `ConTro`, `BangChung`, `Ai`, `Lich`, danh sách `HANH_DONG` 88 tên.
- `cua.py` (13 cửa), `ngan.py` (tên ngăn, 13 loại lượt, giao diện ngăn, chỉ khai).
- `m1_nguoi.py` (người, 12 bảng, `NguCanhNguoi`), `m2_quyen.py` (quyền, 10 bảng, 44 dòng bảng quyền), `m3_the.py` (thẻ hỏi, `doc_the`, `quet_han`), `m4_viec.py` (việc, `YeuCauViec.cac_muc`, giao diện Sổ việc và bộ nối).
- `dung\doi_ten_cong_cu.json`: 76 tên công cụ.
- Bài T1.21 ở `kiem_thu\p01\hop_dong\`. Đây là khuôn, chưa có cách chạy thật của M2, M3, M4.

### Lát 1.4. Hợp đồng M5 tới M8 (1-4, 1-4b)
- `m5_ngu_canh.py` (hội thoại, tin, ngữ cảnh, trí nhớ, hiến chương), `m6_cong_cu.py` (76 công cụ, `HAT_GIONG_CONG_CU`, `PHAM_VI_CAM`, `chay_sau_the`), `m7_kiem.py` (phiếu kiểm, bản lưu, kết quả bộ bài, `nguong_day`), `m8_vet.py` (vết, tin báo, 17 loại vết).
- Bài T1.22 ở `kiem_thu\p01\hop_dong\`.

### Lát 1.5. Bản giả, đồng hồ giả, băng một ngày mẫu (1-5, 1-5b)
- `loi\hop_dong\gia\`: bản giả của tám cơ chế, ngăn giả, đồng hồ giả, model giả, ứng dụng giả, `the_gioi.py` (`tao_the_gioi`).
- `kiem_thu\p01\gia\bo_bai_hop_dong.py`: 65 ca hợp đồng, phần sau cắm bản thật của mình vào chạy lại.
- `kiem_thu\bang\ngay-mau.jsonl`: 40 sự kiện của một ngày mẫu (shop bịa "Tiệm Mộc An"); `kiem_thu\bang\phat_lai.py` phát lại và so mong đợi.

### Lát 1.6. Kho dữ liệu, cấu hình, kho khoá (1-6, 1-6b, 1-6c, 1-6d, 1-6f, 1-6g, 1-6t)
- `loi\kho\noi.py`: nơi dữ liệu tính từ một gốc (`he_thong.sqlite`, `khoa.sqlite`, `bo_nao\<mã>\so.sqlite`, `rieng\<người>\so.sqlite`, `thung_rac`), thư mục chìa nằm ngoài gốc.
- `loi\kho\mo.py`: chỗ duy nhất nối SQLite. Mở kho phải đưa người có dấu. Có kho thật và kho thử (dấu trong tệp kho, bảng năm ô). Mọi kết nối từ chối `ATTACH`, `DETACH`, `VACUUM`.
- `loi\kho\doi_khuon.py` và `loi\kho\doi\`: bước đổi khuôn đánh số, sao một bản trước khi đổi, công cụ `khoi_phuc_truoc_doi`.
- `loi\kho\cau_hinh.py`: ghi nguyên tử, giữ ba bản, không bao giờ trả cấu hình trống; bản đang dùng bị khoá thì dừng (`CauHinhBiKhoa`).
- `loi\kho\quyen_tep.py`: xét chủ và quyền của tệp, tệp cho thêm người lạ thì kho không mở.
- `loi\kho\kho_khoa.py`: cất khoá bằng AES-GCM; khoá chung chỉ Chủ mở; khoá của bộ não chỉ lượt của bộ não đó; token cá nhân chỉ chính người đó.
- `loi\kho\khoa_loi.py`: khoá của lõi, bốn khoá con (băm định danh, ký kiểm ngăn, ký mốc vết, mã hoá đăng nhập), mỗi việc lấy một lần mỗi tiến trình; hàm soát lúc khởi động.
- `loi\kho\chia.py`: trên Windows dùng CHÌA TẠM (tệp quyền hẹp, dấu `ZERO-CHIA-TAM-1`), hàm `dang_dung_chia_tam`. Bài ở `kiem_thu\p01\kho_du_lieu\`.

### Lát 1.7. Thùng rác lõi (1-7, 1-7c)
- `loi\kho\rac.py`: `bo_vao_rac` (chat, tệp, ghi chú, bộ não), `lay_lai`, `liet_ke_rac`, `don_rac`.
- Giữ 30 ngày. Lấy lại được: người xoá, người tạo, Quản lý của bộ não, Chủ (câu 234). Bộ não trong thùng rác: chỉ Chủ xem và lấy lại (câu 244).
- Hết hạn thì máy xoá, mỗi món đúng một dòng vết, chỉ ghi vào Sổ vết thật.
- Bài quét: ngoài `loi\kho\` không tệp sản phẩm nào được có lệnh xoá thẳng. Bài T1.23 ở `kiem_thu\p01\rac\`.

### Lát 1.8. Sổ vết và che khoá (1-8, 1-8c, 1-8d, 1-8e, 1-8g)
- `loi\vet\che.py`: `che`, `che_cay`, `che_loi`, `LocNhatKy`, `che_gui_model`. Hai đích: lưu (che hết, cả số điện thoại) và gửi model (để lại số điện thoại), theo câu 236.
- `loi\vet\so.py`, lớp `SoVetThat`: `ghi` (nối vân tay thành chuỗi), `ghi_roi_chay` (ghi được mới chạy), `kiem_chuoi`, `kiem_so`, `bao`.
- `vi_sao`: chỉ Chủ đọc, mỗi lần đọc ghi một dòng vết xem (câu 239).
- `xoa_chu` (lý do `chu_xoa` hoặc `khach_xin_xoa`) và `rut_gon` (dòng thường 12 tháng, dòng tiền, quyền, thẻ, đăng nhập, xoá 5 năm; câu 241, 242, 243, 245, 255).
- Mốc cuối `vet_moc` có chữ ký và số dòng đã bỏ chữ; bước đổi khuôn `0003_moc_dau.sql`. Bài T1.6, T1.7, T1.24, T1.32 ở `kiem_thu\p01\vet\`.

### Lát 1.9. Sổ người, cấp, bộ não (1-9, 1-9b tới 1-9i)
- `loi\nguoi\so.py`, lớp `SoNguoiThat`: `nhan_dien`, `chon_bo_nao`, `theo_bo_nao`, `dat_bo_nao_mac_dinh`, `moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo`, `khoa_nguoi`, `thu_hoi_cua_vao`, `tao_bo_nao`, `chon_nguon`, `chon_model`.
- Đúng một Chủ (kho tự chặn). Không rõ là ai thì từ chối, không có giá trị mặc định nào là anh.
- Dấu niêm trên ngữ cảnh người (1-9e, 1-9f): chỉ Sổ người đóng dấu, dấu gắn với gốc dữ liệu và với đúng đối tượng, bản chép bị từ chối ở mọi tầng.
- `loi\nguoi\cong_ngan.py`: cổng một ngăn, `ngan_da_xong()` hôm nay luôn sai (chờ Phần 14).
- `loi\nguoi\xem.py`, `QuyenXem.mo_xem`: ai xem được gì, ghi vết xem vào sổ của bộ não chứa thứ được mở; dòng báo quyền xem cố định `DONG_BAO_XEM`.
- Lối đăng nhập `LoiDangNhap` (1-9f, 1-9i): `mo_phien` và các hàm hẹp cất, so mật khẩu, hai lớp, mã dự phòng, khoá tạm, cấp lại; bước đổi khuôn `0004_dang_nhap.sql`.
- Luật tại máy: tạo bộ não, mời, đặt cấp, gắn lối vào cho chính Chủ chỉ khi Chủ ngồi ở cổng tại máy (câu 238, 253, 256). Bài ở `kiem_thu\p01\nguoi\`.

### Lát 1.10. Khung máy chủ, hai cổng, chỗ cắm (1-10, kèm 1-10a, 1-10b, 1-10c)
- Lệnh `uv run dung\chay.py cai-dat`, `uv run dung\chay.py`, `uv run dung\chay.py mo` (`dung\chay.py`, `loi\may_chu\cai_dat.py`, `khoi_dong.py`, `mo_tai_may.py`).
- Hai cổng, đều chỉ nghe ở 127.0.0.1: tại máy 7801, ngoài 7802 (`may_chu\khung\`). Dấu tại máy lấy bằng mã dùng một lần sống 60 giây.
- Bảng khai đường: mỗi đường phải khai ai được vào, thiếu thì máy chủ không khởi động (`may_chu\khung\khai.py`).
- Chống trang lạ: `Host` lạ trả 400, yêu cầu ghi và WebSocket có `Origin` khác gốc trả 403.
- Cửa vào của lõi `loi\may_chu\cua_vao.py`: mỗi yêu cầu, mỗi tin WebSocket là một lượt, nhận diện lại; có trần nhịp cho người lạ; mọi lần từ chối cùng một câu.
- Chỗ cắm mảnh giao diện: `may_chu\khung\cho_cam.py`, thư mục `web\manh\`.
- Khoá cho AI ngoài (mã 30.14): tạo bằng `POST /khoa-ai`, thu hồi bằng `DELETE /khoa-ai/<mã>`, ba phạm vi, có hạn. Bài ở `kiem_thu\p01\khung\`.

### Lát 1.11. Đăng nhập và hai lớp (1-11, kèm 1-11a, 1-11b)
- `loi\nguoi\dang_nhap\`: `tang.py` (`TangDangNhap`), `mat_khau.py` (băm scrypt), `hai_lop.py` (mã theo giờ chuẩn RFC 6238, không thêm gói).
- Tạo tài khoản Chủ lần đầu, chỉ tại máy. Đăng nhập bằng tên và mật khẩu. Sai 5 lần thì khoá 15 phút theo người và theo địa chỉ.
- Phiên theo câu 259: không tick thì tối đa 24 giờ, nghỉ quá 4 giờ là hết; có tick thì nghỉ 30 ngày là hết, tối đa 90 ngày.
- Hai lớp TUỲ CHỌN cho mọi người, kể cả Chủ (câu 272); 10 mã dự phòng; tắt cần mật khẩu và một mã.
- Quên mật khẩu: Chủ tạo mã cấp lại cho người khác (một lần, 24 giờ). Hai lệnh cứu tại máy: `cuu-mat-khau`, `cuu-hai-lop`.
- 15 đường tài khoản ở `may_chu\duong\tai_khoan\duong.py`. Bài ở `kiem_thu\p01\dang_nhap\`.

### Lát 1.12. PRODUCT.md, DESIGN.md, bộ quét giao diện (1-12)
- `PRODUCT.md`, `DESIGN.md`, `.impeccable\design.json`: rút từ giao diện Javis cũ.
- `web\mau.css`: biến màu hai tông (tối mặc định, sáng), chữ, khoảng cách, góc bo, bố cục.
- `web\trang-cu.md`: danh sách 26 trang của Javis cũ.
- `dung\impeccable.txt`: ghim bản bộ quét; `dung\kiem.py` thêm bước "Quét giao diện" ở tầng ghi và tầng lat.
- Bộ quét chữ: chữ hiện cho người dùng không được lộ mã nội bộ. 35 bài ở `kiem_thu\p01\giao_dien\`.

### Lát 1.13. Trang đăng nhập, tài khoản, thiết bị (1-13)
- Ba trang thật: `/dang-nhap`, `/tai-khoan`, `/thiet-bi`; tệp ở `web\trang\dang-nhap\`. Dùng được ở màn hẹp 375 điểm.
- Trang chủ `/`: chưa vào thì tự sang đăng nhập; vào rồi hiện "Xin chào <tên theo sổ>".
- Trang thiết bị: danh sách thiết bị đang đăng nhập, nút "Cho ra" từng thiết bị (kể cả WebSocket đang mở), "Đăng xuất các nơi khác", lịch sử đăng nhập có lọc.
- Mạng lần đầu thấy: bản gọn, ghi một dòng vết, hiện trong lịch sử với nhãn Cảnh báo.
- Trang tài khoản: đổi mật khẩu, bật tắt hai lớp, mã dự phòng, Chủ tạo mã cấp lại, chọn tông tối hay sáng. Bài ở `kiem_thu\p01\trang\`.

### Lát 1.14. Trang Người và cấp, công tắc tại máy, người nghỉ (1-14)
- Công tắc "Cho người khác dùng Zero" (câu 266): mặc định tắt; chỉ Chủ đổi, chỉ ở cổng tại máy; mỗi lần đổi có vết. Bước đổi khuôn `0005_cong_tac_tai_may.sql`.
- Trang `/nguoi` (`web\trang\nguoi\`, `may_chu\duong\nguoi\duong.py`): danh sách người, cấp ở từng bộ não, cửa vào đã nối, người đang nghỉ.
- Mời người: tên, bộ não, cấp; ra một đường dẫn dùng một lần, hết hạn sau 24 giờ.
- Đổi cấp và 24 quyền bật tắt thêm (mới ghi vào sổ, xem mục chỗ hở).
- "Người này nghỉ" (câu 195): khoá ngay ở mọi cửa và mọi phiên, hẹn xoá phần riêng sau 90 ngày; "Mở lại" trước hạn.
- Hàm dọn người nghỉ tới hạn `may_chu\duong\nguoi\don.py`. Bài ở `kiem_thu\p01\trang_nguoi\`.

### Lát 1.15. Lát chốt: trang bài kiểm, băng một ngày, bài quét Windows, bốn chỗ sót của lát 1.14 (1-15)
- Trang bài kiểm ở `/bai-kiem` (`web\trang\bai-kiem\`): bài nào xanh, bài nào đỏ, chạy lúc nào, mất bao lâu, bài đỏ đứng trước. Chỉ Chủ xem. Trang đọc kết quả lần chạy `uv run dung\kiem.py lat <lát>` gần nhất; lệnh kiểm ghi kết quả ra `thu\kiem\nhat-ky\ket-qua-lat.json` (git bỏ qua tệp này).
- Băng một ngày (bài T1.38, `kiem_thu\p01\chot\test_bang_mot_ngay.py`): băng 40 sự kiện bằng model giả khớp mong đợi và khớp sổ; thêm băng `kiem_thu\p01\chot\bang-phan-1.jsonl`, 30 sự kiện phát trên máy chủ thật trong thư mục tạm cho các phần nay đã có bản thật (khung hai cổng, đăng nhập, Sổ người, trang Người và cấp, trang bài kiểm); mọi mã tính năng của Phần 1 có bài gắn mã hoặc có dòng hoãn.
- Bài quét Windows (bài T1.30, `kiem_thu\p01\chot\test_quet_windows.py`): tệp bài nào có đường mang tên ổ đĩa, lệnh chỉ Windows có, hay hai gạch chéo ngược liền nhau mà không có dòng trong `kiem_thu\p01\chot\chi_windows.tsv` thì đỏ. Danh sách hiện có 12 tệp, mỗi tệp một lý do.
- Lời mời: đường dẫn mời nay là `/dang-nhap#loi-moi=...`; người được mời thấy trang "Anh chị được mời dùng Zero" với lời riêng. Mã cấp lại mật khẩu giữ lời cũ.
- Tên cấp: một bảng duy nhất ở `web\trang\dang-nhap\goi.js` cho mọi trang, có đủ Chủ, Quản lý, Thành viên, Chỉ hỏi; bỏ cấp "Nhân viên" không có thật.
- Trang Người và cấp nói rõ: quyền bật tắt thêm hôm nay mới được ghi vào sổ, có hiệu lực khi phần quyền hạn làm xong.
- Xoá thật phần riêng của người nghỉ tới hạn: hàm `xoa_rieng_nguoi_nghi` và `ham_xoa_rieng` ở `loi\kho\rieng.py`; bài T1.34 chứng minh xoá thật trên thư mục tạm. Bộ hẹn giờ gọi hàm dọn theo lịch thì chưa có.
- Chưa làm: chạy bộ bài trên Linux (hoãn, câu 286).

## Thử thế nào

Mọi lệnh gõ ở `D:\Zero`. Lệnh chép nguyên văn; cuối mỗi nhóm ghi lấy từ bàn giao nào. Bản mới nhất thắng.

### A. Mở Zero và bấm thử (bản mới nhất: 1-14, mục 2)

Mở hai cửa sổ lệnh ở `D:\Zero`.

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Cửa sổ này đứng chờ (dừng bằng Ctrl+C). Ở cửa sổ thứ hai:

```
uv run dung\chay.py mo --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Các bước bấm (1-14):
1. Trình duyệt mở ra: tạo tài khoản Chủ, đăng nhập, bấm "Tôi đã đọc".
2. Bấm "Tài khoản", kéo xuống thẻ "Người và cấp", bấm "Mở trang Người và cấp" (hoặc gõ `http://127.0.0.1:7801/nguoi`).
3. Thẻ "Mời người" đang khoá, kèm dòng "Chưa mời được ai: Zero đang chạy một ngăn...". Bấm "Bật, cho người anh mời dùng Zero".
4. Gõ một tên, chọn cấp, bấm "Tạo đường dẫn mời". Chép đường dẫn.
5. Mở một trình duyệt khác (hoặc cửa sổ ẩn danh), dán đường dẫn nhưng đổi phần đầu thành `http://localhost:7802` (cổng ngoài). Đặt mật khẩu, đăng nhập bằng tên vừa mời, bấm "Tôi đã đọc".
6. Về trình duyệt đầu, tải lại trang Người và cấp: bấm "Đổi cấp và quyền của <tên>", đổi cấp, bấm "Lưu cấp và quyền". Sang trình duyệt kia mở "Tài khoản": cấp đã đổi.
7. Bấm "Người này nghỉ", đồng ý. Ở trình duyệt kia bấm gì cũng bị đưa về trang đăng nhập và không đăng nhập lại được.
8. Bấm "Mở lại cho <tên>". Ở trình duyệt kia đăng nhập lại bằng mật khẩu cũ.
9. Thử `http://127.0.0.1:7802/nguoi` bằng tài khoản Chủ: không có nút đổi công tắc, mời và đổi cấp bị khoá kèm lý do.

Lưu ý của 1-14: hai trình duyệt trên cùng một máy thì dùng `127.0.0.1` cho một bên và `localhost` cho bên kia, vì bánh phiên không phân biệt cổng.

Lưu ý chung của các bàn giao 1-10 tới 1-14: thư mục cha phải có sẵn; đường viết đúng hoa thường như trên đĩa. "Thử trên dữ liệu thật thì bỏ hai cờ `--goc`, `--chia`" (1-11, 1-13). Không cờ thì dùng `D:\ZeroDuLieu` và `D:\ZeroChia`; `--thu` dùng gốc thử và `D:\ZeroChia-thu` (1-10a). Các phiên code CHƯA chạy hai dạng đó (1-10a).

### B. Trang đăng nhập, tài khoản, thiết bị (1-13, mục 2)

Cùng bốn lệnh ở nhóm A, rồi:
1. Trình duyệt mở ra và tự sang trang "Lần đầu mở Zero". Gõ tên đăng nhập, mật khẩu hai lần, bấm "Tạo tài khoản Chủ".
2. Trang chuyển sang "Đăng nhập Zero". Gõ mật khẩu, bấm "Đăng nhập". Đọc dòng báo, bấm "Tôi đã đọc". Trang chủ hiện "Xin chào <tên>".
3. Bấm "Tài khoản": thử đổi mật khẩu; bấm "Bật xác thực hai lớp", nhập khoá vào app Authenticator, gõ mã 6 số, chép 10 mã dự phòng.
4. Mở `http://127.0.0.1:7802/dang-nhap` ở một trình duyệt khác hoặc cửa sổ ẩn danh, đăng nhập cùng tên.
5. Ở trình duyệt đầu, bấm "Thiết bị": thấy hai thiết bị. Bấm "Cho ra" ở thiết bị kia. Sang trình duyệt kia bấm gì cũng bị đưa về trang đăng nhập.
6. Thu hẹp cửa sổ xuống khổ điện thoại: ba trang vẫn dùng được, không phải kéo ngang.

Thêm từ 1-11 (mục 2), vẫn đúng: tắt hai lớp thì bấm "Tắt xác thực hai lớp", gõ mật khẩu và một mã 6 số (hoặc một mã dự phòng); bấm "Đăng xuất các nơi khác" ở một trình duyệt thì trình duyệt kia bị đăng xuất; thử gõ sai mật khẩu ở cổng 7802 thì câu báo giống nhau dù tên có hay không.

### C. Hai lệnh cứu tại máy (1-11, mục 2)

Ở một cửa sổ lệnh thứ ba (máy chủ đang chạy hay đã dừng đều được):

```
uv run dung\chay.py cuu-mat-khau "Tên đăng nhập" --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py cuu-hai-lop "Tên đăng nhập" --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Lệnh đầu hỏi mật khẩu mới hai lần, gõ không hiện chữ; xong thì mọi thiết bị của người đó phải đăng nhập lại. Lệnh sau tắt hai lớp của người đó, mật khẩu giữ nguyên.

### D. Khung máy chủ, chỗ cắm (1-10, mục 2; 1-10b; 1-10c)

Khi máy chủ đang chạy (1-10):
- `http://127.0.0.1:7802/manh/_khung/ds`: `{"cho":"_khung","manh":["cong"]}`
- Thử chỗ cắm: tạo tệp `D:\Zero\web\manh\_khung\thu.js` với một dòng `export default (o) => { o.textContent = 'Mảnh thử'; };`, tải lại trang, thấy thêm dòng "Mảnh thử" mà không sửa tệp nào khác. Đổi nội dung thành `export default (o) => { throw new Error('x'); };`, tải lại: ô đó hiện "Mảnh thu đang lỗi, phần còn lại của trang vẫn chạy.", dòng cổng vẫn còn. Xong thì xoá tệp `thu.js`.

Chỗ vênh phải biết: 1-10 ghi trang `http://127.0.0.1:7801/` hiện "Zero đang sống" kèm dòng của mảnh. Từ 1-13, người chưa vào được tự chuyển sang `/dang-nhap`, không còn thấy trang "Zero đang sống". Vì vậy bước thử chỗ cắm trên trang chủ của 1-10 có thể không còn nhìn thấy như cũ; không bàn giao nào sau đó chép lại bước này.

Từ 1-10b, vẫn dùng được: `http://127.0.0.1:7801/song` trả `{"song":true,"cong":"tai_may","tai_may":false}`; cổng 7802 trả `"cong":"ngoai"`.

Từ 1-10c (lúc chưa đăng nhập): `curl -i http://127.0.0.1:7801/vao/toi` phải ra 403 và `{"detail":"Zero chưa mở cho anh chị ở cửa này."}`; `curl -i -X POST http://127.0.0.1:7802/vao/da-thay-bao-xem` cũng 403.

Lệnh bốn của 1-10a (thử gõ sai hoa thường, phải bị từ chối với lời rõ):

```
uv run dung\chay.py --goc D:\ZeroThuTay\zerodulieu --chia D:\ZeroThuTay\ZeroChia
```

### E. Chạy bài kiểm (bản mới nhất: 1-15; các lệnh riêng lấy từ bàn giao ghi cạnh)

```
uv run dung/kiem.py ghi
uv run dung/kiem.py lat 1.15
uv run kiem_thu/bang/phat_lai.py
```

- `uv run dung\kiem.py van-tay` (1-1): chỉ in vân tay, không ghi tệp.
- `uv run dung\phu.py [--lat 1.1]` (1-1): in bảng phủ.
- `uv run dung\gac.py ghi`, `uv run dung\gac.py lat 1.2` (1-2): xem riêng bộ gác.
- `uv run dung\phieu.py 2.1` (1-2): sinh phiếu; `--xem` chỉ in.
- `python thu\1-2b\chay.py`, `uv run python thu\1-2b\dieu_phoi.py` (1-2b): thử ba móc với Claude Code thật và model giả; chạy lại sau mỗi lần nâng bản Claude Code.
- `uv run pytest kiem_thu\p01\hop_dong -q` (1-3b, 1-4); `uv run pytest kiem_thu\p01\gia -q` (1-5); `uv run pytest kiem_thu\p01\kho_du_lieu -q` (1-6); `uv run pytest kiem_thu\p01\rac -q` (1-7); `uv run pytest kiem_thu/p01/vet -q` và `uv run pytest kiem_thu/p01/vet -q -k hop_dong_m8` (1-8); `uv run pytest kiem_thu/p01/nguoi -q -k hop_dong_m1` (1-9).
- `uv run --locked pytest kiem_thu/p01/khung/test_cua_vao.py -k may_chu_that -q` (1-10c): máy chủ thật trên cổng trống ngẫu nhiên, nối WebSocket thật.
- Lệnh phát băng có hai cách viết trong các bàn giao: `uv run python kiem_thu\bang\phat_lai.py` (1-5, 1-9e) và `uv run kiem_thu/bang/phat_lai.py` (1-6f trở đi). Cách sau là bản mới.
- `uv run dung\kiem.py linux` (1-1, 1-6): chưa chạy lần nào, để sau (câu 286).

Lưu ý của 1-14: chạy riêng bài `test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay` bằng `uv run pytest` thì nó luôn đỏ trên máy này; chỉ kết quả trong `kiem.py` mới có nghĩa. Khi máy bận, tầng ghi sát trần 60 giây (1-11, 1-13, 1-14).

### F. Trang bài kiểm và các chỗ sửa của lát 1.15 (1-15)

Mở Zero như mục A, đăng nhập bằng tài khoản Chủ.

1. Ở một cửa sổ lệnh khác tại `D:\Zero`, chạy `uv run dung\kiem.py lat 1.15` và chờ lệnh xong (khoảng hai phút).
2. Gõ `http://127.0.0.1:7801/bai-kiem`: trang hiện lần chạy gần nhất xanh hay đỏ, chạy xong lúc nào, mất bao lâu, số bài xanh, đỏ, bỏ qua; bấm vào một tệp để xem từng bài. Chưa chạy lần nào thì trang nói "Chưa có lần chạy nào" kèm lệnh.
3. Đăng nhập bằng một người không phải Chủ rồi mở `/bai-kiem`: trang nói chỉ Chủ mở được.
4. Ở trang Người và cấp, mời một người: đường dẫn nay có chữ `#loi-moi=`. Mở đường dẫn ở trình duyệt khác: trang ghi "Anh chị được mời dùng Zero".
5. Đổi người đó sang cấp Chỉ hỏi, để họ mở trang Tài khoản: ô Cấp ghi "Chỉ hỏi".
6. Ở trang Người và cấp, bấm "Đổi cấp và quyền", mở "Quyền bật tắt thêm": có dòng nói các lựa chọn này có hiệu lực khi phần quyền hạn làm xong.

## Danh sách hoãn

Chép từ `dung\hoan.tsv` (37 dòng). Dòng hoãn không phải lời miễn: bộ gác đỏ khi một dòng thiếu lý do, thiếu câu cho phép, hay thứ nó hoãn đã có bài. Hai mươi dòng của lát 1.15 là các câu mà bảng phủ gắn vào bài quét T1.30 nhưng bài quét đó không chứng minh được.

| Loại | Mã | Lát | Lý do | Câu cho phép | Nâng cấp ở đâu |
|---|---|---|---|---|---|
| cau | 120 | 1.10 | lát 1.10 chỉ dựng khung máy chủ; link tạm Cloudflare và việc gõ mã xác nhận chưa có bước nào làm ở lát này, cổng ngoài mới chỉ nghe ở 127.0.0.1 | 262 | Phần 13 (đường hầm, link tạm) và lát thẻ xác nhận gõ mã |
| cau | 193 | 1.10 | lát 1.10 chưa có lệnh máy nào; việc trên máy khi anh vắng chưa có gì để thử ở khung máy chủ | 262 | phần lệnh máy, và Phần 14 (ngăn riêng) khi nâng cấp an toàn |
| cau | 198 | 1.10 | lát 1.10 chưa có trình duyệt riêng của Zero; trình duyệt theo lịch khi anh vắng chưa có gì để thử ở khung máy chủ | 262 | phần trình duyệt theo lịch |
| cau | 221 | 1.10 | như câu 198: trình duyệt khi anh vắng lúc chưa có ngăn chưa có code nào ở lát 1.10 | 262 | phần trình duyệt theo lịch |
| tinh_nang | 30.2 | 1.11 | đặt sẵn hay đặt lại tài khoản Chủ bằng biến môi trường là cho máy chủ thuê, Docker; bản đầu của Zero chạy trên máy anh, Chủ quên mật khẩu thì đã có lệnh cứu tại máy (dung\chay.py cuu-mat-khau) | 262 | khi Zero chạy trên máy chủ thuê |
| cau | 83 | 1.11 | lát 1.11 chưa có việc trên máy và cửa sổ gõ lệnh nào; lát này chỉ làm đăng nhập, tạo Chủ và lệnh cứu ở cổng tại máy | 262 | phần lệnh máy (lát 2.1, 2.5) |
| cau | 93 | 1.11 | lát 1.11 chỉ làm đăng nhập web; Zalo Bot chưa có code nào ở lát này | 262 | phần Zalo Bot |
| cau | 120 | 1.11 | link tạm Cloudflare và việc gõ mã xác nhận chưa có ở lát đăng nhập; cổng ngoài mới chỉ nghe ở 127.0.0.1 | 262 | Phần 13 (đường hầm, link tạm) và lát thẻ xác nhận gõ mã |
| cau | 159 | 1.11 | như câu 93: Zalo Bot nội bộ trong nhóm chưa có code nào ở lát đăng nhập | 262 | phần Zalo Bot |
| cau | 193 | 1.11 | lát 1.11 chưa có lệnh máy nào; việc trên máy khi anh vắng chưa có gì để thử ở lát đăng nhập | 262 | phần lệnh máy, và Phần 14 (ngăn riêng) khi nâng cấp an toàn |
| cau | 198 | 1.11 | lát 1.11 chưa có trình duyệt riêng của Zero | 262 | phần trình duyệt theo lịch |
| cau | 202 | 1.11 | như câu 93: Zalo Bot chung cho mọi bộ não chưa có code nào ở lát đăng nhập | 262 | phần Zalo Bot |
| cau | 221 | 1.11 | như câu 198: trình duyệt khi anh vắng lúc chưa có ngăn chưa có code nào ở lát đăng nhập | 262 | phần trình duyệt theo lịch |
| tinh_nang | 30.19 | 1.13 | phát hiện tài khoản bị sửa ngoài ứng dụng (vân tay của bảng người và bảng vai so với dòng vết cuối) là phần an toàn đang gác; làm đúng phải ghi vân tay ở mọi hàm đổi người, đổi vai của Sổ người, mà lát 1.13 chỉ được thêm hàm đọc ở đó | 262 | phần nâng cấp an toàn sau khi anh dùng thử, cùng lượt với các cơ chế an toàn đang gác của Sổ người |
| cau | 93 | 1.13 | Zalo Bot nội bộ chưa có code nào; lát 1.13 chỉ làm trang đăng nhập, tài khoản, thiết bị trên web | 262 | phần Zalo Bot |
| cau | 159 | 1.13 | như câu 93: Zalo Bot trong nhóm chưa có code nào ở lát trang tài khoản | 262 | phần Zalo Bot |
| cau | 202 | 1.13 | như câu 93: Zalo Bot chung cho mọi bộ não chưa có code nào ở lát trang tài khoản | 262 | phần Zalo Bot |
| cau | 235 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu nói về phần giữ chìa kho khoá trên Windows, hôm nay vẫn là chìa tạm và nhánh Linux của kho khoá chưa lần nào chạy | 286 | phần máy chủ thuê (chạy bộ bài trên Linux) và phiên giữ chìa của lượt nâng cấp an toàn |
| cau | 240 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu nói về việc làm phần giữ chìa trước lát 1.10, phần đó đang gác theo đường chạy nhanh nên lát chốt không có gì để thử | 286 | phiên giữ chìa của lượt nâng cấp an toàn, cùng lần chạy bộ bài trên Linux |
| cau | 250 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu duyệt bản sửa thiết kế số 5; các đường vượt rào nó đóng đã có bài ở lát 1.6 tới 1.9, lát chốt không thêm bài nào cho nó | 262 | lượt kiểm an toàn sau khi anh dùng thử, soát lại cả bản sửa thiết kế số 5 |
| cau | 258 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu duyệt bản sửa thiết kế số 6; chữ khớp code đã có bài ở các lát trước, lát chốt không thêm bài nào cho nó | 262 | lượt kiểm an toàn sau khi anh dùng thử, soát lại cả bản sửa thiết kế số 6 |
| cau | 262 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu quyết gác phần an toàn; lát chốt chỉ gom các chỗ hở an toàn vào PHAN-1.md, chưa có tờ ngoại lệ có hạn nào để bài soát | 262 | tờ ngoại lệ có hạn của câu 278 do điều phối lập, rồi lượt nâng cấp an toàn |
| cau | 263 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu đòi bản dùng thử có mọi tính năng như Javis; Phần 1 mới là nền, các tính năng đó nằm ở Phần 2 tới 13 | 262 | lát chốt của Phần 13, khi bảng phủ tính năng tới đủ |
| cau | 264 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu quyết viết hết Phần 2 tới 13 rồi mới dùng; đây là thứ tự làm việc, lát chốt Phần 1 không có code nào thể hiện nó | 262 | lát chốt của Phần 13 |
| cau | 265 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu cho bản dùng thử chạy dữ liệu thật và gửi thật; Phần 1 chưa có công cụ nào gửi ra ngoài | 262 | Phần 2 (Cửa quyền) và Phần 3 (Cổng công cụ), khi có lời gọi gửi thật đầu tiên |
| cau | 266 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; công tắc tại máy của câu này đã có bài thật mang mã T1.29 ở lát 1.14; cửa Telegram cho chị Nhi và anh Cường thì chưa có code nào | 262 | phần Telegram (Phần 8), bài nối cửa Telegram với công tắc |
| cau | 268 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu cho lệnh máy chạy khi anh vắng; Phần 1 chưa có lệnh máy nào | 262 | phần lệnh máy (lát 2.1, 2.5) |
| cau | 269 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu giữ nguyên 58 tính năng đã bỏ; đây là phạm vi của bảng phủ, lát chốt không có code nào thể hiện nó | 262 | lát chốt của Phần 13, khi soát lại bảng phủ lần cuối |
| cau | 270 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu cho làm luôn các thứ mới của Zero; các thứ đó thuộc những phần sau | 262 | lát chốt của từng phần có thứ mới, muộn nhất Phần 13 |
| cau | 271 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu về kiểm kê bổ sung các tính năng Javis thêm sau 13/12; việc kiểm kê do điều phối làm, Phần 1 không có code nào cho nó | 262 | lát chốt của Phần 13, sau khi 89 món bổ sung có lát nhận |
| cau | 273 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu chỉ giữ một lần đo chất lượng ở cuối; Phần 1 không chạy bài nặng nào | 262 | lần đo chất lượng cuối cùng, sau Phần 13 |
| cau | 275 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu mang hết 89 món Javis thêm sau mốc kiểm kê; các món đó chưa có lát nhận trong Phần 1 | 262 | lát chốt của Phần 13, sau khi 89 món có lát nhận và có bài |
| cau | 276 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu đổi Nguyên lý sang bản Agent Harness 2.0; phiếu và nhãn của Phần 1 còn trích theo bản 1.0, chưa ai đối chiếu Phần 1 với bản 2.0 | 262 | phiên đối chiếu Phần 1 với bản 2.0 do điều phối mở, trước Phần 2 |
| cau | 277 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu chọn bản Word của bản 2.0 làm bản ràng buộc; như câu 276, Phần 1 chưa được đối chiếu với bản đó | 262 | phiên đối chiếu Phần 1 với bản 2.0 do điều phối mở, trước Phần 2 |
| cau | 278 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu đòi ghi phần an toàn đang gác thành ngoại lệ có hạn; lát chốt mới gom danh sách chỗ hở vào PHAN-1.md, tờ ngoại lệ chưa lập | 262 | tờ ngoại lệ có hạn do điều phối lập từ PHAN-1.md, có chủ duyệt, lý do và hạn |
| cau | 283 | 1.15 | bảng phủ gắn câu này vào bài quét T1.30 của lát chốt, mà bài quét đường dẫn và lệnh chỉ Windows không chứng minh được điều câu này nói; câu cho Zero chạy ở máy song song Javis để thử rồi chuyển sau; Phần 1 chỉ có lệnh mở tại máy, chưa có bước chuyển nào để thử | 262 | lần bật thử song song sau Phần 13, và bước chuyển từ Javis |
| cau | 286 | 1.15 | bước 2 của phiếu 1.15 (chạy bộ bài trên Linux) không làm: máy chưa có WSL lẫn Docker và anh quyết không cài gì ở lát này; nhánh Linux của quyen_tep, chia, rac và công cụ khôi phục kho chưa lần nào chạy | 286 | phần máy chủ thuê: chạy uv run dung\kiem.py linux lần đầu, xem trước các tệp trong kiem_thu\p01\chot\chi_windows.tsv |

## Chỗ hở còn lại

Chỗ nào bàn giao sau đã ghi rõ là đã sửa thì không kê. Mỗi dòng: lát, tệp nguồn, nội dung.

### (a) Chỗ hở AN TOÀN chưa có dòng trong `hoan.tsv`

Nhóm này để điều phối lập tờ ngoại lệ có hạn (câu 278). Thà thừa hơn thiếu.

**Các việc an toàn mà kế hoạch chạy nhanh xếp loại GÁC, đụng tới Phần 1 (ke-hoach-chay-nhanh, so-tien-do 21/12 10:10)**
- 1.6 | ke-hoach, 1-6t | Phiên 1.6e (giữ chìa bằng cơ chế giữ chìa của Windows) gác. Hôm nay chìa của kho khoá là CHÌA TẠM: một tệp cơ số 64, chỉ quyền tệp bảo vệ. Ai đọc được tệp là có chìa, kể cả một lệnh máy do AI chạy dưới tài khoản Windows của anh.
- 1.8 | ke-hoach, 1-8d | Phiên 1.8f (mốc neo ngoài sổ vết, lệnh nhận lại sổ) gác. Ba đường vẫn lọt, sổ báo lành: đặt lại mốc cũ đã ký; xoá trắng rồi đặt mốc về số 0; hạ số khuôn của tệp kho về 2 rồi xoá trắng.
- 1.8 | ke-hoach, 1-8e | Phiên 1.8h (che thêm mẫu khoá còn sót) gác. Hàm che còn sót: mật khẩu dán trơ trọi, mã OTP, mã PIN, số tài khoản trơ trọi, số chứng minh 9 số trơ trọi, "secret hunter2", "token la abc", điện thoại viết có gạch; thông tin y tế không che theo mẫu được (1-8).
- 1.6 | ke-hoach, 1-6g | "Bỏ kết nối trần của kho trước 2.10" gác. Lớp cấm `ATTACH`, `VACUUM` gỡ được bằng chính kết nối trần (`set_authorizer(None)`, nâng trần số kho gắn). Đây là lớp "không nên", không phải "không thể".
- 1.3 | ke-hoach | Việc ngắn "hàm `xuat` bỏ ô dấu của ngữ cảnh người" gác. `xuat` của `loi\hop_dong\chung.py` vẫn đưa ô `dau` ra (1-9f, 1-9g); chữ đó không dùng lại được vì phép kiểm đòi đúng đối tượng.
- 1.6, 1.10 | ke-hoach, 1-6t, 1-6f, 1-6g, 1-10 | "Lệnh cứu khi mất chìa bằng mã khôi phục (câu 260, 261)" gác. Mất tệp chìa, hoặc mất `khoa.sqlite` rồi tạo tệp mới, khi kho còn khoá: không có đường làm chìa mới, bước cài đặt chưa in mã khôi phục. Khi đó khoá của lõi cũng mất (định danh đã băm, mốc đã ký, băm mật khẩu đã mã hoá không dùng lại được).
- 1.9, 1.14 | ke-hoach, 1-9, 1-14 | Phần 14 (ngăn riêng) gác. `ngan_da_xong()` luôn sai; "khoá của lõi để kiểm ngăn" và "lượt tự thử" là hai hàm trả trống. Khi công tắc câu 266 bật, người được mời vào từ MỌI cửa đã nối và `chon_nguon` trả tài khoản cho họ trong khi chưa có ngăn riêng. Đúng câu 266, và là phần an toàn đang gác (câu 262, 278).

**Lát 1.2**
- 1.2 | 1-2b, 1-10 | Phiên con ghi riêng một lần chỉ gồm tệp của điều phối, lời ghi không bắt đầu bằng mã lát, thì cả hai tầng đều qua. Chưa có dấu riêng của điều phối. Phiên 1.10d, 1.11c, 1.13 đã tự ghi `hoan.tsv` theo cách này (lời ghi `Hoan: `), điều phối nhận thành quy ước.
- 1.2 | 1-2d | Bộ gác chỉ soát "câu cho phép" CÓ THẬT, không soát câu đó có thật sự cho hoãn thứ ấy không. Người kiểm phải đọc cột câu và lý do.
- 1.2 | 1-2d | Tầng ghi không còn chạy bài của lát khác. Phiên sửa code dùng chung làm hỏng bài lát khác thì chỉ tầng `lat` thấy.

**Lát 1.4**
- 1.4 | 1-4b | Hằng `PHAM_VI_CAM` chỉ có `https://mail.google.com/`. Lệnh xoá hẳn thư nháp của Gmail còn nhận hai phạm vi khác, nên hằng không chặn được. Bộ phạm vi mặc định của Composio cho Gmail lại có đúng phạm vi cấm. Dạng chuỗi phạm vi máy trả về chưa đối chiếu bằng lời gọi thật. Bàn giao sau không nói đã sửa.

**Lát 1.6**
- 1.6 | 1-6t | Phép xét quyền của chìa tạm chưa có ai ngoài phiên viết soát lại (đường chạy nhanh bỏ lượt kiểm an toàn).
- 1.6 | 1-6g (phần 1.6h) | Chốt tệp chìa và chốt "khoá con lấy một lần" đều theo THỨ TỰ: bên bóc, lấy trước thì được. Gốc giả mang bản chép mà bóc trước thì gốc thật bị từ chối. Việc lối khởi động bỏ sót thì code khác lấy được.
- 1.6, 1.10 | 1-6g, 1-10 | Nạp lại mô-đun (`importlib.reload`) đặt lại các chốt theo tiến trình; code cùng tiến trình với tới được biến khoá của lối khởi động. Chưa có bài chống (mã 35.73, phần chống code cùng tiến trình).
- 1.6 | 1-6g | Chép cả `khoa.sqlite` thật sang gốc khác rồi trỏ thư mục chìa thật: xếp vào hở đã nhận "mở thẳng tệp dữ liệu trên đĩa".
- 1.6 | 1-6g | Chiếm trước thư mục chìa của một gốc chưa cài: không đóng. Hậu quả là cài đặt bị từ chối, không lọt khoá.
- 1.6, 1.10 | 1-6g, 1-10 | Hai TIẾN TRÌNH cài đặt cùng lúc có thể cùng hỏng và để lại một `khoa.sqlite` dở; chưa có khoá giữa tiến trình, chưa có bài.
- 1.6 | 1-6b, 1-6c, 1-9f | `Kho` là lớp dữ liệu thường: code cùng tiến trình cố ý dựng tay được. Mọi tên gạch dưới (`mo._SO_NGUOI_DA_MO`, `so._CHI_LUC_MO_SO`, `so._kho`, `so._cong`, `so._them_phien`, `_SO_CUA_LOI`) vẫn với tới được; cái giữ là bài quét theo tên.
- 1.6 | 1-6d | Quyền tệp chưa xét: thư mục cha của gốc; cây bên trong `thung_rac`, `tep\`, `bo_nao\<mã>\` ngoài tệp kho đang mở; tệp `-wal`, `-shm` của kho khác. Ca đổi chủ tệp thật trên Windows chưa chạy.
- 1.6 | 1-6f | "Chưa có kho hệ thống" xét bằng sự có mặt của tệp `he_thong.sqlite` (hở đã nhận "xoá `he_thong.sqlite`").
- 1.6, 1.7, 1.8 | 1-7c, 1-8c | Giờ do bên gọi đưa (NÊN SỬA 13): `rut_gon`, `xoa_chu`, thùng rác tin giờ bên gọi. Ngữ cảnh cấp Chủ đưa giờ 10 năm sau thì rút, xoá được dòng 5 năm (có để lại dòng vết xoá mang tên người gọi).

**Lát 1.7**
- 1.7 | 1-7c | Ô `vet` của dòng `rac` bị điền tay thì lần dọn không ghi vết mới. Chưa sửa.
- 1.7 | 1-7c | `loi\nguoi\xem.py` gọi `so_vet.ghi` của đối tượng; gán đè hàm `ghi` ở mức LỚP trong cùng tiến trình vẫn thay được lần ghi.

**Lát 1.8**
- 1.8 | 1-8d, 1-9f | Sổ đã ký bị hạ về chưa ký (NÊN SỬA 2a, 2b): chưa có sửa nào thật khi không có mốc neo. Kho hệ thống do máy chủ dựng thì nay luôn có hàm ký (bài 10b của 1-10a); kho nào đã có dòng chưa ký thì phải tạo lại, không có lối ký lại (ke-hoach mục 3c).
- 1.8 | 1-8d | Dòng đã bỏ chữ bằng code trước phiên 1.8d trong một kho cũ: sổ báo hỏng vì số lệch. Chưa có bước chỉnh số có duyệt (hôm nay chưa có kho thật nào như vậy).
- 1.8 | 1-8e | Giá trị trong nháy không che tới hết dòng (ngoại lệ tự chọn so với chữ bản gốc "che tới hết dòng").
- 1.8 | 1-8, 1-8e | Hàm che CHƯA nối vào đường gửi model và đường trả lời: bài mới chứng minh hàm. Lát 4.2 phải gọi `che_gui_model` cho mọi khối chữ. Chữ gửi tới /tts và log truy cập chưa giao cho lát nào.
- 1.8 | 1-8c | Hạn 5 năm trong `xoa_chu` là hằng 1.827 ngày, không đọc hạn anh đặt dài hơn: anh đặt 7 năm thì Chủ vẫn xoá chữ tay được sau 5 năm.

**Lát 1.9**
- 1.9 | 1-9d | Bài của lát thay thuộc tính `_cong` của Sổ người để giả "ngăn đã xong" (NÊN SỬA 7): ai sửa được code lõi thì mở được cổng. Việc của Phần 14.
- 1.9 | 1-9e | Dấu niêm không có hạn: ngữ cảnh đã đóng dấu của người vừa bị khoá hay hạ cấp còn mở được sổ bộ não tới khi tiến trình khởi động lại. Sổ người và quyền xem thì tra lại sổ nên chặn ngay.
- 1.9 | 1-9e | Code cùng tiến trình cố ý lấy được khoá của dấu niêm hay gán đè `kiem_dau`. Kín hẳn chờ Phần 14.
- 1.9 | 1-9g | `dong_dau` không đưa gốc vẫn là hàm công khai của hợp đồng (hàm giúp của bài dùng); dấu kiểu đó được mọi gốc nhận. Bài quét giữ: sản phẩm gọi đúng 4 chỗ, chỗ nào cũng đưa gốc.
- 1.9 | 1-9g | Sổ người tin dấu hiệu của bên gọi; số Telegram, Zalo không bí mật. Code nào cầm Sổ người gọi `nhan_dien` với số của Chủ là ra ngữ cảnh cấp Chủ (không tại máy). Là thiết kế; từ 1-10c có bài quét chỉ cho `loi\may_chu\cua_vao.py` gọi. Cần một dòng trong danh sách hở.
- 1.9 | 1-9c | `ThuXem` do nơi gọi điền (NÊN SỬA 9): bên gọi dán sai loại hay quên cờ cá nhân thì Chủ mở được; `cua_ai` không được tra. Quyền xem chưa xét cấp thấp nhất của nhóm (lát 8.3). Từ chối xem do luật không ghi vết (lát 2.1).
- 1.9 | 1-9, 1-9c, 1-10c | Chưa có gì ép mỗi cơ chế giữ nội dung gọi `mo_xem` trước khi đọc. Bài quét "mọi đường đọc nội dung gọi `mo_xem` trước" chưa viết (chưa có đường đọc nội dung nào).
- 1.9 | 1-9d | `chon_nguon` từ chối mà không ghi vết. "Dòng kết quả" sau việc (NÊN SỬA 15) chưa làm.
- 1.9 | 1-9e | Hàm bên trong (tên gạch dưới) nhận ngữ cảnh sau khi hàm công khai đã kiểm thì không tự kiểm lại; thân `SoVetThat.bao` chưa được soát. Cây bản giả và các dòng khai giao diện đứng ngoài bài quét dấu niêm.
- 1.9 | 1-9i, 1-11a | Chuỗi băm mật khẩu và bí mật hai lớp có đi vào hàm so của tầng đăng nhập, trong bộ nhớ, lúc so. Không có đường đổi khoá mã hoá đăng nhập: khoá con đổi thì dòng cũ không giải được.
- 1.9 | 1-9g | `doc_cau_hinh` với đường mạng không qua phép cấm hai gạch chéo, có thể treo (đọc không đòi người).

**Lát 1.10 (1-10, mục 6, và ba bàn giao phiên)**
- 1.10 | 1-10 | Mã 35.60: chưa có hàm tra tiến trình sở hữu kết nối trên Windows; lối mở tại máy chỉ có chỗ cắm. Tiến trình con của Zero đọc được chìa tại máy thì vẫn đổi được dấu tại máy. Hạn 1-10b nêu: trước khi lệnh máy và chương trình model chạy dưới lõi cho ai ngoài Chủ, chậm nhất Phần 14.
- 1.10 | 1-10 | Mã 33.67: lõi chưa chặn nạp tệp `.pyc` trong thư mục mã.
- 1.10 | 1-10c, 1-10 | Bài chưa viết: nửa sau 10i (sau một lần bỏ chữ có kết nối khác đang đọc thì lần ghi kế dồn được tệp WAL); bài quét "tệp ngoài bốn thư mục tầng dưới không đụng tên gạch dưới".
- 1.10 | 1-10c | Trần nhịp: người có trong sổ bị từ chối (đã khoá, xin bộ não không có vai) KHÔNG đếm vào trần, nên một phiên thật vẫn làm thêm được dòng từ chối. Cửa khách công khai chưa có trần riêng.
- 1.10 | 1-10c | Khung không gom mã bộ não ở: thân không phải JSON, thân lồng quá 6 tầng, tin WebSocket nhị phân. Chưa có bài.
- 1.10 | 1-10 | Khoá cho AI ngoài: khoá sai khuôn, quá hạn, sai phạm vi bị từ chối trước khi hỏi Sổ người nên không để lại dòng vết và không đếm vào trần; chưa có "chặn 15 phút sau 10 lần trong 5 phút" đúng chữ mã 30.15; dòng trong sổ không mang hạn, khoá quá hạn nằm đó tới khi thu hồi.
- 1.10 | 1-10 | Chỗ cắm: không có chính sách nội dung (CSP); mảnh chạy cùng quyền với trang; ai vào được cổng cũng đọc được code của mọi mảnh.
- 1.10 | 1-10b | Không giới hạn cỡ thân yêu cầu ở `/tai-may/*`, không giới hạn nhịp xin mã. Dấu tại máy sống tới khi máy chủ tắt hoặc đóng trình duyệt.
- 1.10 | 1-10a, 1-10b | `icacls` trong bước cài đặt và lệnh mở trình duyệt chưa đi qua "một hàm mở tiến trình" (ranh giới số 3 của kế hoạch; hàm đó chưa có). Chưa có bài cho ca `icacls` hỏng.
- 1.10 | 1-10a, 1-10c | Cờ `nhan_lenh_ra_ngoai` (sổ vết hỏng thì không nhận lệnh ra ngoài) chưa có ai đọc: lát này chưa có lệnh ra ngoài nào. Khoá con `ky_kiem_ngan` đã lấy và giữ, chưa ai dùng.
- 1.10 | 1-10b, 1-10c, 1-11 | Máy chủ không tin tiêu đề chuyển tiếp. Sau đường hầm mọi người chung một địa chỉ: trần theo địa chỉ, khoá tạm theo địa chỉ (5 lần sai của bất kỳ ai khoá tất cả) và việc nhận mạng lạ đều sai nghĩa cho tới khi Phần 13 quyết đọc địa chỉ thật từ đâu.

**Lát 1.11 (1-11, mục 8, và hai bàn giao phiên)**
- 1.11 | 1-11 | Bánh phiên chưa đặt cờ `Secure` (tại chỗ Zero chỉ nói http). Phần 13 đặt khi có đường hầm https.
- 1.11 | 1-11, 1-13, 1-14 | Các trang không có chính sách nội dung (CSP).
- 1.11 | 1-11, 1-11b | Mã 30.11: khoá mã hoá đổi thì chưa có đường "chỉ vào bằng mã dự phòng"; chỉ có câu báo kèm lệnh cứu. Câu báo đó làm lộ là tài khoản có thật (chỉ xảy ra khi kho đã hỏng).
- 1.11 | 1-11, 1-11b | Dùng mã dự phòng không có dòng vết riêng. Sai mã ở bước xác nhận bật hai lớp không bị đếm.
- 1.11 | 1-11, 1-11a | Mỗi lần sai chưa bị làm chậm nửa giây (30.4). Giờ trả lời giữa "không có người" và "có người" chưa bằng nhau tuyệt đối.
- 1.11 | 1-11 | Kẻ biết tên đăng nhập khoá được người đó 15 phút mỗi lần bằng 5 lần gõ sai.
- 1.11 | 1-11a | Mã cấp lại sai không bị đếm (mã 256 bit ngẫu nhiên). Cấp lại cho một mã người không có thật vẫn trả ra một mã (không dùng được) (1-11).
- 1.11 | 1-11 | Phiên giữ đăng nhập để yên quá 30 ngày bị từ chối nhưng dòng phiên không được đánh dấu thu hồi (chỉ thành chuyện khi đồng hồ máy bị vặn lùi).
- 1.11 | 1-11 | Lệnh cứu đặt lại được mật khẩu, tắt được hai lớp của BẤT KỲ ai theo tên, không riêng Chủ. Ai chạy được lệnh là người đọc được gốc dữ liệu và thư mục chìa trên máy.
- 1.11 | 1-11b | Bật hai lớp không đòi gõ lại mật khẩu; bật hay tắt hai lớp không đăng xuất các nơi khác. Người có quyền mời biết được một tên đã có ở bộ não khác (qua câu báo trùng tên).
- 1.11 | 1-11 | Phiên vừa mở giữa cơn dội của người lạ (trần tổng đã chạm) bị chặn tới giờ sau; chưa có hàm ghi nhận định danh vừa mở phiên (1-10 đã nêu).

**Lát 1.12**
- 1.12 | 1-12, so-tien-do 16:40 | SỰ CỐ: lệnh `impeccable hooks on` đã ghi ba mục móc vào tệp cài đặt chung của máy (`C:\Users\Admin\.claude\settings.json`), phiên code gỡ sau khoảng ba phút. Tệp không còn giống từng byte bản trước, không có bản sao lưu để so; hai móc có từ trước (trong đó có móc gác hồ sơ mật khẩu) được soát là còn. Trong ba phút đó, phiên nào nạp lại cài đặt đã có thể chạy móc của Impeccable (bộ máy chạy không hộp cát); không biết có phiên nào dính không. Điều phối đã quyết: cấm chạy lại lệnh đó trong `D:\Zero`.
- 1.12 | 1-12 | Không có bài nào chứng minh lệnh quét `detect` không gọi mạng (việc gửi số liệu đang tắt). Số commit của kỹ năng không soát được trên máy.

**Lát 1.13**
- 1.13 | 1-13 | Cảnh báo mạng lạ chỉ hiện trong lịch sử, chưa đẩy ra chuông, Telegram hay thông báo đẩy. Hai dòng đánh dấu mỗi dải mạng nằm mãi trong sổ khoá tạm.
- 1.13 | 1-13 | Tên thiết bị suy từ chuỗi trình duyệt tự khai (giả được).
- 1.13 | 1-13 | Lịch sử trên trang chỉ gồm dòng đăng nhập; đổi mật khẩu, bật tắt hai lớp, cho thiết bị ra nằm ở dòng vết loại khác, chưa đưa lên trang. Không có dòng tổng quan bảo mật (của 30.13).

**Lát 1.14**
- 1.14 | 1-14 | Hai bảng mới (`cong_tac_tai_may`, `nghi_da_don`) nằm ngoài tầm nhìn của bài quét cổng T1.37 (danh sách bảng cố định). Hàm đổi công tắc xếp loại "việc của chính Chủ" dù bên trong đòi cổng tại máy. Có bài riêng của lát giữ luật công tắc.
- 1.14 | 1-14, ke-hoach | Xoá THẬT thư mục `rieng\<người>\` sau 90 ngày chưa nối: hàm xoá trên đĩa do bên gọi đưa, tầng kho chưa có hàm xoá, chưa có bộ hẹn giờ. Kế hoạch ghi "gác việc tự xoá ngăn riêng sau 90 ngày". Không có dòng hoãn vì câu 195 đã có bài thật. **Lát 1.15 đã thêm hàm xoá thật ở tầng kho (`loi\kho\rieng.py`) và bài chứng minh; còn hở: chưa có bộ hẹn giờ nào gọi hàm dọn, nên hôm nay tới hạn 90 ngày vẫn chưa có gì tự chạy. Hàm xoá chỉ nhận ngữ cảnh cấp Chủ có dấu niêm; nó không tự biết ai đã tới hạn, việc đó do Sổ người giữ.**

### (b) Chỗ hở khác (tính năng chưa nối, chữ chưa đúng, chưa thử tay)

**Chưa chạy, chưa thử tay**
- 1.1, 1.6, 1.7, 1.12 | 1-1, 1-6, 1-7, 1-12, so-tien-do | Chưa chạy bộ bài trên Linux lần nào. Câu 286: để sau, ghép vào phần máy chủ thuê. Bài T1.28 (bộ quét giao diện) sẽ đỏ trên Linux hay máy khác.
- 1.2 | 1-2b | Móc mức đầy chưa thử với phiên có người ngồi gõ, agent con, nhiều công cụ cùng lúc; cửa sổ của model 365.000 là số giả định.
- 1.6, 1.10 | 1-6t, 1-10a | Chưa chạy cài đặt trên `D:\ZeroDuLieu`, `D:\ZeroChia` thật; mọi lần thử ở thư mục nháp.
- 1.10 | 1-10 | Chưa thử tay: dừng bằng Ctrl+C; thả mảnh hỏng trong trình duyệt thật; tạo và dùng khoá cho AI ngoài.
- 1.11 | 1-11 | Chưa gõ tay lệnh `cuu-mat-khau` ở cửa sổ lệnh thật (chỉ chạy qua bài). Lệnh `cuu-hai-lop` đã chạy thật.
- 1.13 | 1-13 | Lệnh `mo` chưa được gõ ở cửa sổ lệnh với trình duyệt mặc định của anh. Chưa thử bằng trình duyệt: đổi mật khẩu, bật tắt hai lớp bằng điện thoại thật, sinh lại mã dự phòng, tạo mã cấp lại, "Đăng xuất các nơi khác", tông sáng, đăng nhập sai, WebSocket, Safari, Firefox, điện thoại thật.
- 1.14 | 1-14 | Chưa thử bằng trình duyệt: tắt công tắc rồi xem người đã mời bị chặn; trang nhìn bằng tài khoản Quản lý; bật thêm một quyền; lời báo tên trùng; đường dẫn mời dùng lần hai hay quá 24 giờ; tông sáng; nút chép đường dẫn; Safari, Firefox, điện thoại thật.

**Tính năng chưa nối, chưa có**
- 1.7 | 1-7 | Chưa ai gọi `don_rac` theo lịch; chưa cơ chế nào gọi `bo_vao_rac` (lát tệp, hội thoại, ghi chú, bộ não). Hội thoại ở ngăn riêng chưa có đường vào thùng rác. Dọn bộ não còn sót thư mục thùng rác cũ của nó. Sập giữa chừng chưa có bước soát khi khởi động. Xem thùng rác bộ não trả lỗi từ chối, lát 10.2 phải bắt.
- 1.8 | 1-8, 1-8c | `bao` chưa ghi dòng vết báo tin; kênh ngoài và tắt tiếng là Phần 7; hẹn giờ rút gọn và kiểm sổ là Phần 13; màn Vì sao là lát 5.10; mở Vì sao cho người giao, người nhận, Quản lý là lát 3.1; khách xin xoá là lát 12.18.
- 1.9 | 1-9 | `chon_nguon`, `chon_model` mới là phần lõi (gói của chính người đó, ba tầng model); khoá API, dùng chung, cho mượn, bảng loại việc là lát model. Hạn mức Zalo Bot bản miễn phí chưa đếm. Cửa `bo_chay` chưa có đường nhận. Khách chỉ được tra qua khe của bên gọi, chưa có bảng hồ sơ khách.
- 1.10 | 1-10 | Khoá cho AI ngoài: chưa có tên khoá, danh sách khoá, "dùng lần cuối"; chưa có đường nào của phạm vi `chat`, `dong_bo` (chưa có chat). Lệnh chạy không đọc tên miền: vào cổng ngoài bằng tên miền bị 400 cho tới Phần 13.
- 1.11 | 1-11 | Chủ chưa có nút tắt hai lớp giúp người khác từ web. `cham_phien` ghi kho ở mọi lượt, chưa gộp.
- 1.12 | 1-12, so-tien-do | Móc thiết kế không bật (điều phối quyết: bước quét trong `kiem.py` đã đủ). Bộ quét giao diện không đọc trang dựng bằng chuỗi Python, không chạy trang trong trình duyệt. `DESIGN.md` còn thiếu: hai dải màu nền đồ thị tông sáng, bảng thứ tự lớp, việc ở từng mốc màn hình. Chưa có vân tay cho `PRODUCT.md`, `DESIGN.md` trong bộ gác. Tệp phông Be Vietnam Pro chưa có trong kho.
- 1.13 | 1-13 | Mã QR chưa vẽ (nhập tay khoá, hoặc đường `otpauth`). Của 30.12: không có ô tên bộ não trên trang tài khoản, không đổi được tên đăng nhập. Bảy chỗ nhuộm màu trạng thái bộ quét giao diện không nhìn thấy. Mở trang ở tông sáng nháy tối một thoáng.
- 1.14 | 1-14 | Quyền bật tắt thêm mới chỉ được GHI vào sổ; Cửa quyền (Phần 2) chưa có nên lựa chọn chưa đổi điều gì. Đường dẫn mời hiện theo địa chỉ `http://127.0.0.1:7801/...`: người ở máy khác không mở được cho tới khi có đường vào từ ngoài. Không có đường gỡ một người khỏi bộ não, đổi tên người, tạo bộ não, gắn cửa Telegram hay Zalo trên trang. "Việc của họ dừng" khi nghỉ: chưa có Sổ việc. **Lát 1.15: trang đã nói rõ điều này; quyền vẫn chưa có hiệu lực cho tới khi có Cửa quyền.**

**Chữ chưa đúng, tài liệu lệch code**
- 1.14 | 1-14, so-tien-do 18:20 | Đưa vào lát 1.15: chữ lời mời (người được mời thấy "Anh chị đang dùng một mã cấp lại mật khẩu"); trang tài khoản hiện chữ `chi_hoi` cho cấp Chỉ hỏi và có cấp "Nhân viên" không tồn tại; dòng báo "quyền có hiệu lực khi phần quyền hạn xong"; xoá thật `rieng\<người>\`. **Lát 1.15 đã sửa cả mấy chỗ này (xem mục lát 1.15).**
- 1.6, 1.9 | 1-6g, 1-6t, 1-9e, 1-9i, 1-11b | `goc\goc-ky-thuat.md` chưa có chữ về: mã riêng của kho khoá, khuôn dấu số 2 của tệp chìa, chốt lấy một lần, ô `dau` trong khối Kiểu M1, khuôn năm bảng đăng nhập, các hàm hẹp và hằng mới. Phiếu 1.6 và Nền kỹ thuật còn chữ "Windows từ chối lưu".
- 1.11 | so-tien-do 16:10 | Bảng phủ gắn câu 284 với bài T1.4, câu 259 và 272 với T1.2: sửa bảng phủ khi khoá lại lần tới.
- 1.8 | 1-8e | Che tới hết dòng làm vết kém đọc. Bắt nhầm đã biết: "chứng minh doanh thu 150000000", "pass là xong", "token: 1200 vào". Lát 12.10 soát lại mẫu số tài khoản.
- 1.3, 1.4 | 1-3b, 1-4, 1-4b | Còn chờ duyệt vài chỗ của hợp đồng: tên khoá `van_tay_tham_so` trong vân tay thẻ, `mui_gio` chỉ kiểm là chữ, hàm đổi USD ra tiền chưa có, bản lưu ở trạng thái cũ chưa ép kết quả bài. Khối cuối của ngữ cảnh có đúng là câu hỏi của lượt không: lát 4.2. Ba hàm của thẻ còn mở (thẻ sang đã chạy, tìm thẻ đã bấm chưa chạy, nhắc thẻ): lát 2.6 (1-5b).
- 1.13 | 1-13 | Tầng ghi: 157 bài cũ của `kiem_thu\p01\nguoi\` và `khung\` đã bị đẩy sang nhãn chậm (vẫn chạy ở tầng `lat`). Tầng ghi vẫn sát trần 60 giây khi máy bận.

### (c) Chỗ hở lát 1.15 để lại (1-15)

- 1.15 | 1-15 | Trang bài kiểm chỉ cho thấy lần chạy tầng `lat` gần nhất trên chính máy này; code đổi sau đó mà chưa chạy lại thì trang vẫn hiện kết quả cũ (trang có ghi rõ giờ chạy và câu nhắc). Tầng ghi không ghi kết quả.
- 1.15 | 1-15 | Tệp kết quả nằm trong thư mục code (`thu\kiem\nhat-ky\`), không nằm trong thư mục dữ liệu; ai sửa được tệp đó thì sửa được điều trang hiện. Trang chỉ là chỗ xem, không phải bằng chứng thay cho việc chạy lại lệnh.
- 1.15 | 1-15 | Chưa có lối bấm nào dẫn tới `/bai-kiem` từ các trang khác; phải gõ địa chỉ.
- 1.15 | 1-15 | Bài quét Windows chỉ xét chuỗi viết trong tệp bài, theo ba loại dấu. Bài ngầm dựa vào Windows theo cách khác (ví dụ tên tệp không phân biệt hoa thường) thì nó không thấy; chỉ lần chạy thật trên Linux mới lộ ra.
- 1.15 | 1-15 | Băng của các phần đã có bản thật dùng giờ máy thật, không dùng đồng hồ giả: nó so mã trả lời và số dòng vết, không so vân tay sổ.
- 1.15 | 1-15 | Bốn mã NHỎ 30.6, 30.11, 33.67, 35.60 mà bảng giao cho lát 1.10 và 1.11 chưa có bài mang nhãn và không có dòng hoãn (mã NHỎ không bị bảng phủ đòi). Chờ điều phối quyết: gắn nhãn vào bài đang có, hay ghi nơi sẽ làm.

## Chỗ tự chọn người dùng thấy, chờ chủ dự án nhận hoặc đổi

Chỗ nào so-tien-do ghi điều phối đã nhận thì ghi rõ. Chưa thấy chỗ nào ghi chủ dự án đã duyệt, trừ các câu trả lời đã nêu số câu.

**Nơi đặt dữ liệu và lệnh**
- Thư mục chìa trên máy: `D:\ZeroChia`, `D:\ZeroChia-thu` (1-10a; điều phối đã nhận). Thư mục chìa không được là thư mục cha của gốc dữ liệu (1-6c).
- Gốc dữ liệu phải gõ đúng từng chữ như trên đĩa; ổ gán tên, ổ mạng, đường bắt đầu bằng hai gạch chéo không dùng được (1-6b, 1-9g). Gốc và thư mục chìa không được nằm trong kho code hay OneDrive (1-10a).
- Tên lệnh: `cai-dat`, `mo`, `cuu-mat-khau`, `cuu-hai-lop`; cờ `--goc`, `--chia`, `--thu` (1-10a, 1-10b, 1-11).
- Dấu tại máy sống tới khi máy chủ tắt hoặc đóng trình duyệt; tắt mở lại Zero thì chạy lại lệnh `mo` (1-10b).

**Câu chữ hiện cho người dùng**
- Câu từ chối chung: "Zero chưa mở cho anh chị ở cửa này." Câu chọn bộ não: "Anh chị đang ở nhiều bộ não. Hãy chọn một bộ não." (1-10b, 1-10c).
- Chữ của mảnh đầu tiên: "Anh đang vào qua cổng tại máy.", "Anh chị đang vào qua cổng ngoài."; dòng báo mảnh lỗi (1-10; điều phối nhận "chữ mảnh mẫu").
- Một câu cho mọi lần đăng nhập hỏng: "Tên đăng nhập hoặc mật khẩu không đúng. Sai 5 lần trong 15 phút thì bị khoá 15 phút, kể cả khi sau đó gõ đúng." (1-11a). Đang bị khoá mà gõ đúng cũng nhận câu này.
- Câu báo trùng tên khi mời; câu "Xác thực hai lớp đang bật. Muốn đổi sang máy khác thì tắt đi (cần mật khẩu) rồi bật lại." (1-11b). Lưu ý: từ 1-11 tắt cần mật khẩu VÀ một mã, câu này chưa thấy bàn giao nào ghi đã sửa chữ.
- Mọi chữ trên trang đăng nhập, tài khoản, thiết bị, Người và cấp (1-11, 1-13, 1-14). Tên công tắc "Cho người khác dùng Zero"; hai nút "Bật, cho người anh mời dùng Zero", "Tắt, chỉ mình anh dùng Zero" (1-14).
- Tên gọi chung của giao diện "Buồng lái kính quanh khoang não", tên màu "Cam buồng lái", "Tím khoang não": phiên code ghép, anh chưa đặt (1-12).

**Đăng nhập, phiên, hai lớp**
- Tên đăng nhập chính là tên của người, không phân hoa thường, bỏ khoảng trắng thừa; tên trùng bị chặn lúc mời, kể cả trùng với người đã bị khoá (1-11a, 1-11b; điều phối quyết chặn, không thêm cột).
- Mật khẩu ít nhất 8, nhiều nhất 256 ký tự, không đòi chữ hoa hay số (1-11a).
- Đổi mật khẩu: thiết bị đang dùng ở lại, nơi khác bị đăng xuất (điều phối quyết, như Javis). Tắt hai lớp đòi mật khẩu và một mã (điều phối quyết, như Javis) (1-11b, 1-11).
- Ô "Giữ tôi đăng nhập" tick sẵn và nhớ lựa chọn cuối trên máy; không tick thì bánh phiên mất khi đóng trình duyệt (1-11).
- Khoá tạm đếm theo khoảng cách: lần sai sau cách lần sai trước dưới 15 phút thì cộng dồn. Một nhà gõ sai 4 lần rồi vào được, 15 phút sau đó sai thêm 1 lần là địa chỉ bị khoá (1-11a).
- 10 mã dự phòng dạng `ABCD-EFGH`; một ô mã nhận cả mã 6 số lẫn mã dự phòng. Một mã theo giờ đã dùng thì mã đó và mọi mã cũ hơn bị từ chối: đăng nhập liền hai thiết bị thì thiết bị thứ hai đợi mã kế (1-11b).
- Cấp lại mật khẩu: Chủ bấm, nhận một đường dẫn, tự đưa cho người đó; Zero không gửi gì. Chủ quên thì dùng lệnh cứu tại máy. Cấp lại và lệnh cứu mật khẩu không đụng hai lớp (1-11a, 1-11b, 1-11).
- Người chưa đăng nhập hay vừa bị cho ra nhận mã 403; đăng nhập hỏng nhận 401, kể cả lúc chỉ thiếu mã hai lớp (1-11, 1-13).
- Khoá cho AI ngoài: hạn mặc định 90 ngày, dài nhất 365 ngày; ba phạm vi `toan_quyen`, `chat`, `dong_bo`; khoá của Chủ cũng chỉ ở một bộ não (1-10; điều phối đã nhận). Ba trần nhịp 10, 600, 120 mỗi giờ (1-10c; điều phối đã nhận).

**Trang**
- Địa chỉ: `/dang-nhap`, `/tai-khoan`, `/thiet-bi`, `/nguoi`. Trang chủ tự chuyển sang đăng nhập khi chưa vào (1-13, 1-14).
- Ô nhập có nhãn chữ phía trên; nút mật khẩu là chữ "Hiện", "Ẩn" (Javis cũ là hình con mắt). Thanh trên 52 điểm, chưa có thanh bên (1-13).
- Tông tối là mặc định; mục chọn tông nằm ở trang tài khoản (1-12, 1-13).
- "Cho ra" không hỏi lại; "Đăng xuất các nơi khác" có hỏi lại. Không cho ra được chính thiết bị đang dùng. Lịch sử hiện 50 dòng mới nhất. Mạng đầu tiên của một người không báo (1-13).
- Tên bộ não đầu mặc định "Bộ não chính" (1-11). Cấp mặc định khi mời là Thành viên (1-14).
- Quản lý thấy danh sách người của bộ não mình, không thấy nút nào, không thấy Chủ trong danh sách. Chủ ở cổng ngoài: xem được, cho nghỉ được, không mời, không đổi cấp, không mở lại được. Quá hạn 90 ngày thì không còn nút "Mở lại" (1-14).
- Bộ quét giao diện: mọi chỗ nó kêu đều là đỏ, kể cả loại "advisory" (1-12).

**Quyền, người, bộ não**
- Chỉ Chủ mời và đặt cấp, Quản lý không mời được (1-9). Mời, đặt cấp, tạo bộ não, gắn lối vào cho chính Chủ: chỉ khi Chủ ngồi tại máy (1-9b, 1-9f, 1-9h; theo câu 238, 253, 256).
- Kho thử: Chủ khoá người, thu hồi lối vào được từ Telegram, Zalo; từ khoá AI, Claude Code, web cổng ngoài thì không (1-9h chọn chặt theo chữ câu 252, ghi rõ chờ điều phối).
- Ngữ cảnh lệch sổ bị từ chối trọn: người vừa bị đổi cấp giữa chừng phải qua nhận diện lại (1-9c).
- Ai xem được gì, chọn cách chặt nhất (1-9): Quản lý không mở được thứ của Chủ; Thành viên, Chỉ hỏi không mở được việc, tệp của người khác; mở thứ của chính mình cũng ghi vết.
- Token cá nhân chỉ chính người đó cất; Quản lý hay anh không nối hộ tài khoản cho nhân viên (1-6d).
- Thùng rác: khách không lấy lại được món, kể cả món do mình tạo (1-7).

**Sổ vết**
- Vì sao chỉ Chủ xem (cách tạm của câu 239) (1-8c).
- Sổ vết che trắng số điện thoại: màn Vì sao không còn đuôi số để nhận ra khách. Ô mang tên khoá che tới hết dòng (1-8e).
- Dòng dọn thùng rác giữ chữ 5 năm, Chủ không tự xoá trước hạn (1-8g). 12 tháng tính 366 ngày, 5 năm tính 1.827 ngày (1-8).

**Điều "chưa quyết" trong PRODUCT.md, DESIGN.md (1-12, mục 5)**
1. Tên miền và đường vào web từ ngoài cho bản dùng thử.
2. Danh sách "chỗ rối" được phép sửa (câu 41 chỉ nói chung).
3. Giao diện của 89 món Javis thêm sau mốc.
4. Ngôn ngữ giao diện ngoài tiếng Việt.
5. Logo, biểu tượng, linh vật riêng của Zero.
6. Có đưa ảnh chụp Javis cũ, số liệu dùng thật vào kho không.
7. Chuẩn tiếp cận phải đạt.

## Soát tính năng NHỎ của nhóm 12, 30, 32, 33, 35

Cách soát. Tệp `goc\tinh-nang-javis-cu.md` chỉ kê mã LỚN và số mã NHỎ của từng nhóm (12: 17, 30: 11, 32: 18, 33: 33, 35: 62). Danh sách mã NHỎ, tên, và lát nhận lấy từ `goc\phu-tinh-nang-nho.tsv` (cột "Lát việc", "Kết cục", "Bỏ theo câu"); số dòng khớp đủ 141 mã. "Đã có" chỉ ghi khi tìm thấy thật mã đó trong nhãn `@bai(..., ma=[...])` ở `kiem_thu\`. Đường dẫn bài tính từ `kiem_thu\p01\`.

Kết quả gọn: 7 mã NHỎ có bài mang nhãn (30.3, 30.5, 30.9, 30.10, 30.15, 30.18, 35.79). 4 mã mà bảng giao cho lát của Phần 1 nhưng KHÔNG có bài mang nhãn: 30.6, 30.11, 33.67, 35.60. 11 mã đã bỏ theo câu trả lời (8 của nhóm 32, 3 của nhóm 35). 119 mã còn lại bảng giao cho phần sau, trong đó 2 mã (33.61, 33.62) thuộc lát 4.8 mà kế hoạch chạy nhanh xếp loại GÁC.

### Nhóm 12. Bộ não (17 mã NHỎ)

| Mã | Tên ngắn | Kết quả |
|---|---|---|
| 12.2 | Đổi bộ não thì khung chat đổi theo | sẽ làm ở lát 5.3. Ghi chú: 1-9b đã gỡ nhãn mã này khỏi bài của lát 1.9 vì đây là việc của trang |
| 12.3 | Nhớ bộ não đang chọn, tự quay về mặc định | sẽ làm ở lát 5.3 |
| 12.4 | Số Node và Link của từng bộ não | sẽ làm ở lát 5.3 |
| 12.5 | Đếm số ghi chú mỗi bộ não | sẽ làm ở lát 5.3 |
| 12.7 | Dựng cấu trúc chuẩn cho bộ não mới | sẽ làm ở lát 10.2 |
| 12.8 | Luật "không xoá hẳn" viết sẵn | sẽ làm ở lát 10.2 |
| 12.9 | Tệp mẫu theo ngôn ngữ giao diện | sẽ làm ở lát 10.2 |
| 12.14 | Cho biết xoá bộ não sẽ dừng gì | sẽ làm ở lát 10.2 |
| 12.15 | Thùng rác bộ não và giấy báo tử tự dọn | sẽ làm ở lát 10.2 |
| 12.17 | Hộp chọn thư mục dùng chung | sẽ làm ở lát 10.3 |
| 12.20 | Bộ não tải lên được tắt sẵn mọi thứ tự chạy | sẽ làm ở lát 10.3 |
| 12.22 | Nút "Khởi tạo cấu trúc" trên biểu ngữ | sẽ làm ở lát 10.2 |
| 12.23 | Nút "Chuẩn hoá bộ não đang chọn" | sẽ làm ở lát 13.10 (chuẩn hoá một lần lúc mang sang) |
| 12.25 | AGENTS.md luôn bằng CLAUDE.md | sẽ làm ở lát 4.2 |
| 12.28 | Dòng báo "cuộc chat này thuộc bộ não khác" | sẽ làm ở lát 5.3. Ghi chú như 12.2 |
| 12.30 | Ô tìm của thanh Vault | sẽ làm ở lát 10.4 |
| 12.32 | Dải số trợ lý, kỹ năng, quy trình | sẽ làm ở lát 5.16 |

### Nhóm 30. Đăng nhập và bảo mật (11 mã NHỎ)

| Mã | Tên ngắn | Kết quả |
|---|---|---|
| 30.3 | Tắt hai lớp một lần bằng biến môi trường | đã có (thay bằng lệnh cứu hai lớp tại máy): `dang_nhap\test_hai_lop.py`, `test_tat_hai_lop_can_mat_khau_va_mot_ma_sinh_lai_ma_du_phong_thi_bo_cu_het_va_lenh_cuu_hai_lop_chi_tai_may`; và `dang_nhap\test_duong_tai_khoan.py`, `test_quen_mat_khau_chu_cap_ma_mot_lan_cho_nguoi_khac_con_chu_thi_chay_lenh_cuu_tai_may` |
| 30.5 | Ô "Giữ tôi đăng nhập" | đã có: `dang_nhap\test_dang_nhap.py`, `test_phien_khong_tick_het_sau_4_gio_nghi_hay_24_gio_co_tick_het_sau_30_ngay_nghi_hay_90_ngay`; `dang_nhap\test_duong_tai_khoan.py`, `test_dang_nhap_qua_web_dat_banh_phien_toi_la_ai_doi_mat_khau_dang_xuat_va_sai_5_lan_thi_khoa`; `nguoi\test_ham_them_1_11.py`, `test_doc_phien_va_huy_cap_lai` |
| 30.6 | Tự bắt buộc đăng nhập khi mở ra ngoài | KHÔNG thấy bài mang nhãn. Bảng giao lát 1.11 (ghi chú: Zero luôn bắt đăng nhập, kể cả tại máy). 1-11a ghi: việc của cửa vào, đã có từ 1.10. Chưa thấy nơi nào nhận việc gắn nhãn; lát 1.15 không gắn vì tệp bài cũ nằm ngoài tệp được đụng, chờ điều phối |
| 30.9 | Mã khôi phục cho hai lớp | đã có: `dang_nhap\test_hai_lop.py`, `test_bat_hai_lop_phai_go_mot_ma_dung_moi_bat_ma_du_phong_hien_mot_lan_so_chi_cat_van_tay` (và ba bài khác cùng tệp); `dang_nhap\test_duong_tai_khoan.py`, `test_hai_lop_tuy_chon_qua_web_ai_bat_thi_bi_hoi_ma_ai_chua_bat_thi_vao_thang_tat_can_mat_khau_va_ma` |
| 30.10 | Tắt xác thực hai lớp | đã có: `dang_nhap\test_hai_lop.py`, `test_tat_hai_lop_can_mat_khau_va_mot_ma_sinh_lai_ma_du_phong_thi_bo_cu_het_va_lenh_cuu_hai_lop_chi_tai_may`; `nguoi\test_ham_them_1_11b.py`, `test_tat_hai_lop_khong_xoa_dong_nao_buoc_da_dung_chi_tien_va_dem_ma_du_phong` |
| 30.11 | Cứu hộ khi khoá hai lớp bị hỏng | KHÔNG thấy bài mang nhãn. Bảng giao lát 1.11. 1-11b, 1-11: chưa có đường "chỉ vào bằng mã dự phòng", chỉ có câu báo kèm lệnh cứu; đề nghị "lát nâng cấp an toàn của đăng nhập". Không có dòng hoãn |
| 30.15 | Chặn dò token và dò mật khẩu qua địa chỉ mạng | đã có (phần trần nhịp ở cửa web): `khung\test_cua_vao.py`, `test_yeu_cau_khong_mang_ma_phien_dung_khuon_thi_khong_goi_nhan_dien_khong_ghi_dong_nao` và `test_nguoi_la_khong_lam_day_so_vet_duoc_qua_tran_thi_chi_dem_va_nguoi_da_duoc_nhan_van_vao`. 1-10: phần "chặn 15 phút sau 10 lần trong 5 phút" cho khoá AI chưa có |
| 30.17 | Nhật ký bảo mật khi đổi kết nối GitHub | sẽ làm ở lát 6.6 |
| 30.18 | Vết kiểm tra nối chuỗi cho quyết định vai và duyệt | đã có: `vet\test_so_vet_that.py`, nhãn dùng chung `NHAN_6` (mã 33.57 và 30.18), ví dụ `test_so_vet_that_qua_bo_bai_hop_dong_m8`, `test_dong_sau_mang_van_tay_dong_truoc_va_so_con_sau_khi_mo_lai` |
| 30.21 | Token của hub | sẽ làm ở lát 2.1 |
| 30.25 | Chặn truy cập mạng nội bộ khi máy chủ tự gọi ra | sẽ làm ở lát 2.10 (kế hoạch chạy nhanh: lát 2.10 làm gọn, gác phần chặn gửi lén) |

### Nhóm 32. Cài đặt, cập nhật, sao lưu (18 mã NHỎ)

| Mã | Tên ngắn | Kết quả |
|---|---|---|
| 32.3 | Bánh răng Cài đặt kiểu cũ | không làm: đã bỏ theo câu 180 |
| 32.7 | Xung đột đồng bộ giữ cả hai bản | không làm: đã bỏ theo câu 137 |
| 32.8 | Chỉ đồng bộ chữ, không đồng bộ ảnh | không làm: đã bỏ theo câu 137 |
| 32.9 | Công tắc Đồng bộ cả ảnh | không làm: đã bỏ theo câu 137 |
| 32.10 | Loại tệp riêng tư khỏi sao lưu | không làm: đã bỏ theo câu 137 |
| 32.11 | Xoá không thắng và giấy báo tử | sẽ làm ở lát 13.2 |
| 32.12 | Khôi phục bộ não trên máy mới | sẽ làm ở lát 13.2 |
| 32.13 | Kiểm tra kết nối kho GitHub | không làm: đã bỏ theo câu 137 |
| 32.16 | Báo cáo tập lệnh mồ côi | sẽ làm ở lát 13.9 |
| 32.17 | Tự dọn exports và tmp của mọi bộ não | sẽ làm ở lát 13.9 |
| 32.18 | Dọn nhật ký hội thoại 90 ngày | sẽ làm ở lát 13.9 (câu 174: chỉ áp cho nhật ký chạy) |
| 32.20 | Đăng bộ cài lên một bản phát hành cố định | sẽ làm ở lát 13.5 |
| 32.26 | Thanh tiến trình 6 bước khi cập nhật | sẽ làm ở lát 13.4 |
| 32.27 | Gợi ý khi nút cập nhật không hiện | sẽ làm ở lát 13.4 |
| 32.28 | Cập nhật bản Docker qua Watchtower | sẽ làm ở lát 13.4 |
| 32.29 | Tự cập nhật nền theo giờ | không làm: đã bỏ theo câu 180 |
| 32.37 | Sao lưu kho webhook nhất quán | sẽ làm ở lát 13.2 |
| 32.38 | Công cụ hạ cấp nhóm chat | không làm: đã bỏ theo câu 123 |

### Nhóm 33. Duyệt, nút dừng, rào an toàn (33 mã NHỎ)

| Mã | Tên ngắn | Kết quả |
|---|---|---|
| 33.2 | Công tắc dừng và cổng đọc áp trước đường chỉ đọc | sẽ làm ở lát 2.7 |
| 33.3 | Anh tự trả lời khách bằng tay khi dừng bật | sẽ làm ở lát 2.7 (câu 157) |
| 33.4 | Dừng khẩn cả bảng Kanban | sẽ làm ở lát 7.15 (câu 125) |
| 33.5 | Cấp quyền chỉ hiện cho việc đang chờ quyền | sẽ làm ở lát 2.6 (câu 176, 190) |
| 33.6 | Nút Dừng khung chat không giết việc nền | sẽ làm ở lát 5.4 |
| 33.7 | Dừng việc chạy ngầm bằng tín hiệu cả nhóm | sẽ làm ở lát 6.3 |
| 33.10 | Công tắc Cổng đọc | sẽ làm ở lát 4.9 |
| 33.13 | Việc tự hạ một mức khi lỗi nặng | sẽ làm ở lát 7.2 |
| 33.17 | Việc nền kế thừa định nghĩa Harness | sẽ làm ở lát 3.1 |
| 33.19 | Lượt "ghi chú bóng" của việc chưa bật | sẽ làm ở lát 7.2 |
| 33.21 | Quy định nơi kết quả được phép đến | sẽ làm ở lát 7.11 |
| 33.22 | Điều kiện dừng do hạ tầng ép | sẽ làm ở lát 4.5 |
| 33.26 | Lịch AI một lần phải mang mã việc | sẽ làm ở lát 2.5 |
| 33.27 | Webhook gắn việc nằm trong danh sách công cụ | sẽ làm ở lát 2.5 |
| 33.29 | Cổng công cụ của Team chặn trước khi chạy | sẽ làm ở lát 2.1 |
| 33.31 | Hỏi thêm trước khi quyết duyệt | sẽ làm ở lát 2.6 |
| 33.32 | Bắt câu "anh duyệt giúp em" trong lời văn | sẽ làm ở lát 2.6 |
| 33.33 | Nhóm: lệnh shell được coi là chỉ đọc | sẽ làm ở lát 2.1 |
| 33.34 | Nhóm: file chạy mã và cấu hình được bảo vệ | sẽ làm ở lát 2.3 (kế hoạch xếp GÁC; so-tien-do 21/12 10:40, câu 274: lát 2.3 thành LÀM) |
| 33.38 | Việc nền hỏng sau khi gọi công cụ thì dừng | sẽ làm ở lát 3.7 |
| 33.39 | Việc chứa chữ không tin cậy chạy bằng bộ não không công cụ | sẽ làm ở lát 2.3 (như 33.34) |
| 33.52 | Công cụ plugin đánh dấu nội dung từ ngoài | sẽ làm ở lát 2.3 (như 33.34) |
| 33.54 | Công cụ plugin tính tiền bị cân với trần ngày | sẽ làm ở lát 9.12 |
| 33.61 | Sổ đường ghi, báo cáo đo | bảng giao lát 4.8; kế hoạch chạy nhanh xếp lát 4.8 loại GÁC. Chưa có dòng hoãn |
| 33.62 | Chấm eval có hai bộ ca | bảng giao lát 4.8; lát 4.8 loại GÁC. Chưa có dòng hoãn |
| 33.63 | Số đo từng việc | sẽ làm ở lát 13.7 |
| 33.65 | Phần Harness sinh trong CLAUDE.md không bị cắt | sẽ làm ở lát 4.2 |
| 33.67 | Lõi chỉ chạy từ mã nguồn, không nạp .pyc | KHÔNG thấy bài mang nhãn. Bảng giao lát 1.10. 1-10: chưa làm, bộ gác báo "hoãn thừa" nên không có dòng hoãn; đề nghị "khi nâng cấp an toàn sau bản dùng thử" |
| 33.69 | Thử chi phí cho việc lặp | sẽ làm ở lát 7.3 (câu 181) |
| 33.70 | Mỗi bộ não có một mã vùng | sẽ làm ở lát 7.3 |
| 33.71 | Dòng biên nhận thay đổi dưới câu trả lời | sẽ làm ở lát 5.10 (câu 160) |
| 33.72 | Lọc ký tự vô hình ở cổng chung | sẽ làm ở lát 2.3 (như 33.34) |
| 33.73 | Bộ kiểm riêng của bot Nini | sẽ làm ở lát 4.7 |

### Nhóm 35. Nền tảng chạy ngầm (62 mã NHỎ)

| Mã | Tên ngắn | Kết quả |
|---|---|---|
| 35.2 | Nối lại và đồng bộ sau khi ngủ | sẽ làm ở lát 5.5 |
| 35.3 | Giữ tin khi đứt mạng, xác nhận đã nhận | sẽ làm ở lát 5.7 |
| 35.4 | Khởi động lại thì chạy lại lượt dang dở | sẽ làm ở lát 3.2 |
| 35.5 | Đồng bộ nhiều tab | sẽ làm ở lát 5.5 |
| 35.6 | Việc tự làm khi một lượt kết thúc | sẽ làm ở lát 5.17 |
| 35.7 | Một tin hỏng không làm cụt cả cuộc chat | sẽ làm ở lát 5.6 |
| 35.8 | Vân tay tin, trạng thái hội thoại dựng lại được | sẽ làm ở lát 3.2 |
| 35.9 | Công cụ biết ai đang nói trong lượt | sẽ làm ở lát 3.2 |
| 35.10 | Câu nhắc khi model trả lời rỗng | sẽ làm ở lát 3.5 |
| 35.11 | Câu hết lượt gói hiện thành khung lỗi | sẽ làm ở lát 3.7 |
| 35.13 | Tự rút gọn ngữ cảnh khi vượt hạn mức | sẽ làm ở lát 4.3 |
| 35.14 | Claude tự nén hội thoại | sẽ làm ở lát 4.3 |
| 35.15 | Giờ gửi tin kèm mỗi tin | sẽ làm ở lát 4.2 |
| 35.18 | Lọc danh sách phiên | sẽ làm ở lát 5.12 |
| 35.19 | Ghim câu trả lời, cảm xúc, thứ tự (phía máy chủ) | sẽ làm ở lát 5.13 |
| 35.21 | Gỡ phần suy nghĩ lộ trong câu trả lời | sẽ làm ở lát 3.5 |
| 35.22 | Cứu model yếu bịa cú pháp gọi công cụ | sẽ làm ở lát 3.5 |
| 35.23 | Gọn kết quả công cụ cũ khi lượt dài | sẽ làm ở lát 3.5 |
| 35.25 | Giữ lượt chat mở khi việc nền còn chạy | sẽ làm ở lát 6.3 |
| 35.31 | Danh bạ khả năng và bộ chọn công cụ | sẽ làm ở lát 2.8 |
| 35.36 | Công tắc canary | không làm: đã bỏ theo câu 123 |
| 35.37 | Lời nhắc có bản tóm tắt năng lực | sẽ làm ở lát 4.2 |
| 35.42 | Tự đọc nhiều trang của một nguồn | sẽ làm ở lát 2.9 |
| 35.43 | Xin xem đúng một phần của kết quả công cụ | sẽ làm ở lát 2.9 |
| 35.44 | Rút gọn kết quả công cụ | sẽ làm ở lát 2.9 |
| 35.45 | Ảnh do công cụ trả về | sẽ làm ở lát 2.9 |
| 35.47 | Bảo dưỡng kết nối cũ, dọn tiến trình MCP sót | sẽ làm ở lát 9.3 |
| 35.48 | Thời gian và ngày theo múi giờ anh chọn | sẽ làm ở lát 4.5 |
| 35.49 | Nhật ký đếm công cụ | sẽ làm ở lát 9.12 |
| 35.50 | Kho gói ghi sổ cài và staging | sẽ làm ở lát 9.10 |
| 35.53 | Một token Telegram một bộ nhận tin | sẽ làm ở lát 8.2 |
| 35.54 | Thông báo đẩy: dọn thiết bị hỏng | sẽ làm ở lát 7.17 |
| 35.56 | Theo dõi lệnh chạy ngầm engine bỏ lại | sẽ làm ở lát 6.3 |
| 35.57 | Công thức gọi đọc lặp lại | sẽ làm ở lát 2.8 |
| 35.58 | Chạy bóng lõi mới để so sánh | sẽ làm ở lát 13.10 |
| 35.59 | Canh vòng lặp sự kiện, chẩn đoán máy chủ đứng | sẽ làm ở lát 3.2 |
| 35.60 | Nhận diện tiến trình gọi cục bộ trên Windows | KHÔNG thấy bài mang nhãn. Bảng giao lát 1.10. 1-10: chỉ có chỗ cắm, hàm tra thật chưa viết, không có dòng hoãn; hạn đề nghị: chậm nhất Phần 14 |
| 35.62 | Bản chụp JSON của bảng việc | sẽ làm ở lát 7.8 |
| 35.64 | Bản chép di động của kiến thức đã học | không làm: đã bỏ theo câu 112 |
| 35.65 | Quan sát mục tiêu, trần lượt gọi | sẽ làm ở lát 3.3 |
| 35.66 | Bước chạy ghi một lần của Team | sẽ làm ở lát 3.3 |
| 35.67 | Tên tag chuẩn hoá | sẽ làm ở lát 11.2 |
| 35.68 | Công cụ khôi phục và đo hiệu năng cho nhà phát triển | không làm: đã bỏ theo câu 123 |
| 35.70 | Dọn bản sao skill thừa | sẽ làm ở lát 9.11 |
| 35.71 | Bộ nhớ đệm đồ thị, chỉ mục ghi chú | sẽ làm ở lát 10.8 |
| 35.74 | Nhật ký không phình mãi | sẽ làm ở lát 13.9 |
| 35.76 | Mức độ bền của các kho SQLite | sẽ làm ở lát 5.3 |
| 35.77 | Đo điểm nóng chặn vòng lặp | sẽ làm ở lát 5.3 |
| 35.78 | Ghi cài đặt nguyên tử, có bản sao tốt gần nhất | sẽ làm ở lát 5.3. Ghi chú: mã LỚN 32.36 cùng ý đã có bài ở lát 1.6, nhưng mã NHỎ này chưa có bài mang nhãn |
| 35.79 | Các nhóm đường dẫn tách riêng khỏi tệp chính | đã có: `khung\test_khai_duong.py`, `test_phan_khai_du_thi_duong_cua_no_tu_co_o_dung_cong_da_khai`; `khung\test_cho_cam.py`, `test_T1_26_phan_sau_tha_mot_manh_vao_cho_cam_thi_trang_co_them_ma_khong_sua_tep_nao_cua_phan_truoc`; `khung\test_cua_vao.py`, `test_chua_co_chu_thi_moi_duong_doi_nguoi_tra_cau_chua_mo` (và nhiều bài khác cùng ba tệp) |
| 35.80 | Mỗi cổng chỉ một Javis | sẽ làm ở lát 13.3 |
| 35.81 | Lệnh con trên Windows không nháy cửa sổ đen | sẽ làm ở lát 6.3 |
| 35.82 | Kiểm tra máy chủ còn sống | sẽ làm ở lát 13.3. Ghi chú: đường `/song` đã có từ 1-10b, nhưng không bài nào mang nhãn mã này |
| 35.83 | Hộp đen lỗi giao diện | sẽ làm ở lát 5.3 |
| 35.86 | Vẽ lại trang một lần khi dữ liệu khác bản lưu | sẽ làm ở lát 5.3 |
| 35.87 | Cổng chuyển trang, khung giữ chỗ, tải lười | sẽ làm ở lát 5.3 |
| 35.88 | Thành phần giao diện dùng chung | sẽ làm ở lát 5.3 |
| 35.89 | Chặn bot tìm kiếm, bảng định kiểu chung | sẽ làm ở lát 5.3 |
| 35.90 | Nền cho GitHub | sẽ làm ở lát 6.14 |
| 35.91 | Nền cho Coding | sẽ làm ở lát 6.4 |
| 35.92 | Nền cho giọng nói | sẽ làm ở lát 8.8 |
| 35.93 | Công cụ dựng logo, biểu tượng, số phát hành | sẽ làm ở lát 11.10 |

## Điều trang này chưa chắc

- Lời giao nói "khoảng 45 tệp" bàn giao; thư mục có 44 tệp khớp `ban-giao-1-*.md`. Không có tệp riêng cho các phiên 1.5c, 1.6h, 1.7b, 1.8b (nằm gộp trong tệp khác) và 1.6e, 1.8f, 1.8h (gác, chưa làm).
- Mục soát NHỎ dựa vào `goc\phu-tinh-nang-nho.tsv`, không phải vào chính `tinh-nang-javis-cu.md` (tệp đó không kê từng mã NHỎ). Chưa mở 5 tệp bảng `goc\tinh-nang\NN-*.md` để so từng dòng, trừ tệp nhóm 12 (đã thấy đủ 17 mã).
- "Đã có" ở mục soát NHỎ nghĩa là có bài mang nhãn mã đó. Bài có phủ đủ mọi chi tiết của mã hay không thì trang này không khẳng định.
- Chỗ nào ghi "bàn giao sau không nói đã sửa" là suy từ việc không tìm thấy chữ sửa trong 44 tệp; không mở code để kiểm.
- Các số bài và số giây chép từ bàn giao, không chạy lại.
