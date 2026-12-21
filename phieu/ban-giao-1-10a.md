# Bàn giao phiên 1.10a: lối khởi động và bước cài đặt

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 276). Lát 1.10, phiên đầu trong bốn phiên.

**Trạng thái: ĐÃ GHI GIT sau khi điều phối mở đường (commit `f11fa20`); xem mục 11. Các mục 1 và 4 dưới đây là tình trạng TRƯỚC lần mở đường.** Lúc đó: Code và bài đã viết xong, tầng ghi xanh, chạy tay được. Hai việc chờ điều phối mở đường (mục 1). Thay đổi để nguyên trong thư mục làm việc: `loi/may_chu/`, `dung/chay.py`, `kiem_thu/p01/khung/`, tệp này.

## 1. Hai chỗ chờ điều phối trước khi ghi git

1. **Bài quét của lát 1.6 đỏ vì luật đã tới hạn.** `kiem_thu\p01\kho_du_lieu\test_khoa_loi.py`, dòng 501:
   `assert not any(d.startswith("loi/may_chu/") for d in tep), "hôm nay chưa có lối khởi động: chưa tệp nào gọi"`.
   Bàn giao 1.6f mục 6 đã dặn bỏ câu này khi `loi\may_chu\` có tệp. Tệp bài đó nằm ngoài mục 7 phiếu 1.10 (chỉ được đọc), nên em không sửa. Việc cần: bỏ đúng dòng 501 (và sửa lời chú dòng 467, 468 "hôm nay thư mục đó chưa có"). Phần còn lại của bài quét đó xanh với code mới: bảng `duoc` đã cho `loi/may_chu/` gọi ba hàm của `khoa_loi`. Tầng ghi không chạy bài này (nó chỉ chạy `gac`, `kho`, `khung`), nên móc ghi git sẽ không chặn; em vẫn không ghi, theo lời giao.
2. **Nhãn của bài phiên này là NHÃN TẠM.** Bảng phủ lấy "lát hiện tại" là lát lớn nhất có bài mang nhãn (`phu.lat_hien_tai`). Chỉ một bài mang `lat="1.10"` là `test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do` (nằm trong tầng ghi) đỏ cho tới khi đủ T1.2, T1.9, T1.25, T1.26 và nhãn mã 30.14, 30.24, tức tới phiên 1.10d. Em đã chạy thật với nhãn `T1.25`, `lat="1.10"`: tầng ghi đỏ 1 bài, 14 dòng đỏ bảng phủ. Phiếu 1.10 bước 11 lại đòi ba phiên đầu xanh ở tầng ghi. Em chọn: 19 bài của phiên mang tạm `@bai("T1.36", lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])` (nhãn bài khoá của lõi, là tầng các bài này chạy qua). Một dòng `NHAN` ở đầu mỗi tệp `test_cai_dat.py`, `test_khoi_dong.py`, có lời chú. Điều phối chọn một trong hai: giữ nhãn tạm tới 1.10d rồi đổi; hoặc đổi ngay sang nhãn lát 1.10 và thêm dòng hoãn cho các bài, mã còn thiếu. Nhãn đúng sau này em đề nghị: `T1.25`, `ma=["35.73"]`, `cau=[219, 251]`, `nguyen_ly=["P6", "P8"]`; lưu ý bảng phủ đòi bài T1.25 mang cả `cau=61` và `cau=83`, là phần của 1.10b.

## 2. Đã làm, theo từng gạch

Tệp: `loi\may_chu\khoi_dong.py` (lối khởi động), `loi\may_chu\cai_dat.py` (bước cài đặt), `dung\chay.py`.

- **9a, nơi dữ liệu.** `khoi_dong.dung_noi(goc, thu_muc_chia)` là chỗ DUY NHẤT của máy chủ dựng `NoiDuLieu`, có chốt theo tiến trình: gọi lại cùng hai đường thì trả chính đối tượng cũ, đường khác thì `DungKhoiDong` ("một tiến trình chỉ cầm một nơi dữ liệu"). `xet_duong` gọi `goc_that()` và `thu_muc_chia_that()`; sai (khác hoa thường, ổ gán tên, hai gạch chéo, lối nối) thì dừng, in nguyên lời của tầng kho kèm câu nói rõ luật câu 251; không sửa chữ của đường. `dung\chay.py --thu` đưa đúng một đường viết sẵn, không đọc biến môi trường hay cấu hình, không đi cùng `--goc`.
- **9b, khoá của lõi.** Lấy đủ bốn khoá con (`khoa_loi.VIEC`) trước mọi việc khác; `KhoaConDaLay` thì dừng hẳn, báo to; lỗi nào khác (mất chìa, quyền bị nới, kho lạ, SQLite) cũng dừng, không khoá tạm. Hàm ký mốc là HMAC-SHA-256 bằng khoá con `ky_moc_vet`. Khoá và hàm ký chỉ là biến của hàm `khoi_dong`, không ở ô nào. Khoá con `ky_kiem_ngan` đã lấy và giữ, chưa ai dùng (Phần 14).
- **9c, Sổ người.** `mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach=, thanh_vien_nhom=, ky=, khoa_dang_nhap=)` đúng một lần. Lối đăng nhập được trao ngay cho hàm `trao_dang_nhap` do bên gọi đưa, đúng đối tượng, không bọc, không cất ở ô nào của `LoiDaKhoiDong` (có bài). Hỏng lúc mở thì `DungKhoiDong`, không thử lại.
- **9d, chưa có Chủ.** Chưa có `he_thong.sqlite` thì lõi vẫn khởi động: `loi.so` trống, `tinh_trang().co_chu` sai, `nhan_lenh_ra_ngoai` sai. `loi.dung_chu(ten, ten_bo_nao, dau_hieu, luc)` gọi `dung_chu_dau_tien(..., ky=ky)` rồi mở Sổ người và trao lối đăng nhập; đã có Chủ thì từ chối.
- **9g, bước cài đặt.** `cai_dat.cai_dat_lan_dau(goc, thu_muc_chia, luc=, bao=)`: xét chỗ đặt (không lồng nhau, ngoài kho code, ngoài OneDrive) trước khi tạo gì; tạo thư mục CHƯA CÓ và đặt quyền hẹp cho đúng thư mục vừa tạo (Windows: `icacls /inheritance:r /grant:r` cho tài khoản chạy lõi, SYSTEM, nhóm quản trị); thư mục đã có thì không đổi quyền; gọi `cai_dat_khoa_loi_lan_dau`; ghi cấu hình lần đầu `{"ban": 1, "luc_cai_dat": ...}` khi chưa có tệp cấu hình nào. Không gọi `khoa_con_cua_loi` để dò: `TuChoi` của đường tạo lần đầu, khi đã có đủ kho khoá và tệp chìa, là dấu hiệu đã cài. Lối khởi động gặp `CauHinhBiKhoa`, `CauHinhHong`, `ChuaCoCauHinh` thì dừng.
- **9h, nhật ký.** `khoi_dong.gan_loc_nhat_ky()` gắn `LocNhatKy` vào nhật ký gốc, `uvicorn`, `uvicorn.error`, `uvicorn.access` và mọi bộ ghi đang có của chúng; gọi lại không gắn hai lần. Không dòng nào của hai tệp ghi `NguCanhNguoi`, khoá hay mã phiên ra nhật ký.
- **9i, soát lúc khởi động.** `soat_kho_khoa_luc_khoi_dong` (báo "KHOÁ PHẢI NHẬP LẠI" kèm mã), `chia.dang_dung_chia_tam` (báo "Kho khoá đang dùng chìa tạm"), `kiem_so` của Sổ vết kho hệ thống (hỏng thì báo "SỔ VẾT HỎNG", `nhan_lenh_ra_ngoai` sai). Khoá của lõi không giải được thì đã dừng ở bước lấy khoá con.

## 3. Bài (19 ca, `kiem_thu\p01\khung\`)

| Bài của phiếu | Bài |
|---|---|
| 10k | `test_cai_dat.py`: gốc trống ra đủ kho khoá, tệp chìa, dòng loi, cấu hình, chưa có kho hệ thống, hai thư mục hẹp quyền; lần hai không đổi một byte; đã có Chủ thì `khoa_loi` từ chối và bước cài đặt không đổi gì; thư mục chìa có sẵn mà rộng quyền thì dừng, không tự đổi quyền; chìa trong gốc, trong kho code, trong OneDrive bị từ chối trước khi tạo gì |
| 10b | Sổ vết kho hệ thống và sổ bộ não dựng qua `dung_so_vet` đều có hàm ký (chạy thật); bài quét: không lời gọi `SoVetThat`, `mo_so_nguoi`, `dung_chu_dau_tien` nào dưới `loi\may_chu\`, `may_chu\`, `dung\chay.py` thiếu `ky`; ca tái hiện: xoá chữ ký của mốc thì báo sổ hỏng, không nhận lệnh ra ngoài |
| 10h | Ba ca (mất tệp chìa, khoá con bị lấy trước, chưa cài đặt): lối khởi động dừng, không gọi `mo_so_nguoi`, `dung_chu_dau_tien`, `SoVetThat` lần nào; cấu hình bị khoá thì dừng |
| 10c | `dung_noi` lần hai với đường khác bị từ chối; lời gọi `NoiDuLieu(` chỉ có ở `loi/may_chu/khoi_dong.py`; `chay.py --thu` chỉ một đường viết sẵn, không `environ`, không gọi thẳng tầng dưới |
| 10j | Hai gạch chéo (bài vá hệ tệp cho đỏ, chỉ xét chuỗi, cả qua `chay.main`), khác hoa thường, ổ gán tên (vá `resolve`): dừng với lời rõ |
| 9d, 9c, 9h | Lần chạy đầu chưa có Chủ rồi dựng Chủ; khởi động lại khi đã có Chủ; nhật ký `uvicorn.access` qua bộ lọc che |

Bài cũ đổi: không. GÁN ĐÈ CỦA BÀI ở `conftest.py`: `nhu_tien_trinh_moi` (xoá chốt nơi dữ liệu, chốt khoá con, chốt tệp chìa, chốt Sổ người, bằng hàm giúp của lát 1.6 và 1.9); `cai_dat.KHO_CODE` trỏ sang thư mục bịa, vì lệnh `kiem.py` đặt `tmp_path` ngay trong kho code.

## 4. Kết quả chạy thật

Chạy trên cây chưa ghi git (đầu `2a3c69c`), nhãn tạm.

- `uv run dung/kiem.py ghi`: "91 passed in 27.44s", "Tầng ghi: xanh trong 28.2 giây (trần 60).", "Tầng ghi: bài của bộ gác và của lát 1.10: 91 bài (kiem_thu/p01/gac, kiem_thu/p01/kho, kiem_thu/p01/khung)."
- `uv run dung/kiem.py lat 1.10`: "3 failed, 1703 passed, 2 skipped in 66.94s", "Bảng phủ tới lát 1.10: 98 mục đã tới, 1120 mục chưa tới, 0 mục hoãn, 16 chỗ đỏ.", "Lát 1.10: đỏ (68.0 giây)." Ba bài đỏ:
  - `kiem_thu/p01/kho/test_phu.py::test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do` và `kiem_thu/p01/gac/test_gac.py::test_kho_that_qua_bo_gac`: chỉ vì nhãn còn thiếu của lát. Nguyên các dòng: "lát 1.10: bài T1.2 chưa có", "lát 1.10: bài T1.9 chưa có", "lát 1.10: bài T1.25 chưa có", "lát 1.10: bài T1.26 chưa có", "câu 4: bài T1.2 chưa có", "câu 11: bài T1.2 chưa có", "câu 39: bài T1.2 chưa có", "câu 61: bài T1.25 chưa có", "câu 83: bài T1.25 chưa có", "câu 251: bài T1.9 chưa có", "P6: bài T1.2 chưa có", "C8.4: bài T1.2 chưa có", "F23: bài T1.2 chưa có", "mã 30.14: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "mã 30.24: ...", "mã 35.73: ...".
  - `kiem_thu/p01/kho_du_lieu/test_khoa_loi.py::test_quet_moi_thu_muc_san_pham_khong_tep_nao_goi_loi_rieng_duong_tao_lan_dau_va_ham_soat`: dòng 501, mục 1 điểm 1. Đây là bài đỏ thật duy nhất.
- `lat 1.9`: "2 failed, 1704 passed, 2 skipped in 67.92s", "Bảng phủ tới lát 1.9: 85 mục đã tới, 1133 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.9: đỏ (69.0 giây)." `lat 1.6`: "2 failed, 1704 passed, 2 skipped in 67.94s", "Bảng phủ tới lát 1.6: 44 mục đã tới, 1174 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.6: đỏ (69.0 giây)." Hai bài đỏ ở cả hai lệnh: bài quét dòng 501 ở trên; và `test_kho_that_qua_bo_gac`, vì tệp của phiên CHƯA GHI GIT nên bộ gác của lát cũ thấy chúng ngoài phạm vi ("phạm vi: dung/chay.py nằm ngoài mục 7 của phiếu 1.6", 7 dòng cùng kiểu). Ghi git với lời `1.10:` thì loại đỏ thứ hai hết; em chưa kiểm được điều đó vì chưa ghi.
- 19 bài của `kiem_thu/p01/khung` xanh trong mọi lượt chạy cuối (riêng: "19 passed in 2.03s"). Viết bài trước, chạy thấy đỏ (chưa có mô-đun), rồi mới viết code.
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Không để lại tiến trình nào; kho trong bài đóng qua `may.tat()`.

## 5. Chạy thử bằng tay (thư mục cha phải có sẵn; đường viết đúng hoa thường như trên đĩa)

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\zerodulieu --chia D:\ZeroThuTay\ZeroChia
```

Em đã chạy đúng bốn lệnh sau trên một thư mục nháp ngoài kho: lần một in "Đã tạo ... quyền chỉ cho tài khoản chạy Zero", "Đã tạo kho khoá, tệp chìa và khoá của lõi", "Đã ghi cấu hình lần đầu"; lần hai in "Gốc này đã cài đặt từ trước"; lệnh ba in "Kho khoá đang dùng chìa tạm", "Trạng thái: chưa có Chủ" rồi thoát mã 0 (chưa có khung máy chủ để đứng chờ); lệnh bốn in "ZERO KHÔNG KHỞI ĐỘNG: ... viết đúng hoa thường như trên đĩa", mã 2. Không cờ thì dùng `D:\ZeroDuLieu` và `D:\ZeroChia`; `--thu` dùng gốc thử và `D:\ZeroChia-thu`. Em KHÔNG chạy hai dạng đó: không tạo dữ liệu thật trên máy.

## 6. Dòng hoãn đề nghị (khuôn `dung\hoan.tsv`; em không sửa tệp đó)

```
cau	260	1.10	chưa có lệnh cứu làm chìa mới; bước cài đặt gặp kho khoá có dòng mà mất tệp chìa thì chỉ dừng và báo	262	cùng phiên giữ chìa 1.6e
cau	261	1.10	bước cài đặt chưa in mã khôi phục và chưa cất dấu vân tay của nó; bước 9 phiếu 1.10 không có gạch này	262	cùng lệnh cứu của câu 260
tinh_nang	35.73	1.10	chưa có bài chống code cùng tiến trình cố ý (nạp lại mô-đun để xoá chốt, sửa danh sách nơi dữ liệu, với tới biến khoá của lối khởi động) và ca hai tiến trình cài đặt cùng lúc	262	khi nâng cấp an toàn sau bản dùng thử
```

Lưu ý: hai dòng `cau` chỉ hợp lệ nếu bảng phủ gán câu 260, 261 cho lát 1.10; không thì bỏ, coi là ghi chú. Dòng `tinh_nang 35.73` tha cả mã đó cho lát 1.10, rộng hơn ý em; nếu điều phối không muốn tha cả mã thì chỉ ghi vào danh sách hở.

## 7. Chỗ tự chọn

- Tên và chỗ của thư mục chìa trên máy anh: `D:\ZeroChia`, `D:\ZeroChia-thu`, viết sẵn trong `dung\chay.py` cạnh hai gốc. Là thứ anh sẽ thấy trên đĩa: CHỜ ĐIỀU PHỐI nhận hoặc đổi.
- Cờ `--goc`, `--chia` của `chay.py` để chạy thử tay; không đi cùng `--thu`.
- Luật "ngoài kho code, ngoài OneDrive" em áp cho cả gốc dữ liệu, không chỉ thư mục chìa. OneDrive nhận ra bằng tên thư mục trên đường (`OneDrive`, `OneDrive - ...`), không đọc biến môi trường.
- Đặt quyền bằng `icacls.exe` của Windows qua `subprocess` trong `cai_dat.py`. Ranh giới số 3 của kế hoạch chạy nhanh (mọi tiến trình con qua một hàm) chưa có hàm đó; khi có thì chuyển lời gọi này sang.
- Mã ULID do `khoi_dong.sinh_ma` sinh (giờ máy cộng 80 bit ngẫu nhiên): hợp đồng chưa có hàm sinh mã dùng chung.
- Kiểm Sổ vết kho hệ thống bằng `so._so_vet.kiem_so()`: Sổ người chưa có hàm công khai nào cho việc này, đây là một lần đọc ô gạch dưới của `loi\nguoi\`, có lời chú tại chỗ. Đề nghị thêm hàm công khai ở `loi\nguoi\so.py` (ví dụ `kiem_so_vet`), không thì bài quét "không đụng tên gạch dưới" của 1.10c sẽ phải kê ngoại lệ này. Cùng lý do, lõi chưa có hàm đóng Sổ người (bài tự đóng `so._kho`).
- `tinh_trang().nhan_lenh_ra_ngoai` mới là một cờ; chưa cửa nào đọc nó (cửa vào là 1.10c).
- `LENH_CAI_DAT` trong lời báo in `uv run dung\chay.py cai-dat`.

## 8. Điều 1.10b, 1.10c, 1.10d phải biết

- **1.10b**: nối khung hai cổng vào `khoi_dong.chay` (hôm nay nó khởi động, in tình trạng rồi thoát). Gọi `khoi_dong.khoi_dong(goc, chia, trao_dang_nhap=...)` đúng một lần; không tự dựng `NoiDuLieu` (bài quét 10c đỏ), lấy `loi.noi`. Sau khi uvicorn thêm bộ ghi của nó, gọi lại `khoi_dong.gan_loc_nhat_ky()`. Bài "mã dùng một lần và mã phiên không nằm trong log truy cập" của gạch 9h CHƯA có: mã một lần là của 1.10b, viết ở đó. Đường tạo tài khoản Chủ lần đầu gọi `loi.dung_chu(...)` với dấu hiệu của cổng tại máy có chìa. Lệnh `mo` của `chay.py` chưa có: thêm vào `chon_noi`. Bài T1.25 thật phải mang `cau` có 61 và 83.
- **1.10c**: `loi.so` trống khi chưa có Chủ: cửa nào cũng trả câu "chưa mở". Sổ vết của bộ não cho mỗi lượt dựng bằng `loi.dung_so_vet(kho)` (luôn có hàm ký và hàm giờ), đóng kho khi lượt xong. Đọc `loi.tinh_trang().nhan_lenh_ra_ngoai` trước mọi lệnh ra ngoài. Bài quét 10a, 10e nên kê `dang_dung_chia_tam` và ba hàm `khoa_loi` chỉ cho hai tệp `khoi_dong.py`, `cai_dat.py`. Lối đăng nhập hôm nay chỉ nằm trong biến của `khoi_dong.chay`; lát 1.11 nhận qua `trao_dang_nhap`.
- **1.10d**: đổi nhãn tạm (mục 1 điểm 2) sang nhãn lát 1.10.
- Bài của phiên sau dùng đồ dùng `may` ở `kiem_thu\p01\khung\conftest.py` (`may.cai()`, `may.chay()`, `may.co_chu()`, `may.tat()`); khởi động hai lần trong một bài thì gọi `may.tat()` ở giữa.
- Hai tệp sản phẩm không viết tên lối mở riêng của Sổ người, không có lời gọi nối SQLite, không `unlink`, `rmtree`.

## 9. Chưa làm, chưa chắc

- Chưa ghi git (mục 1).
- Mã khôi phục của câu 261 và lệnh cứu của câu 254, 260: bước 9 không có gạch nào cho 1.10a, em không làm.
- Bước cài đặt hỏng giữa chừng sau khi đã tạo thư mục: thư mục vừa tạo còn lại (không xoá gì), chạy lại là tiếp tục. Chưa có bài cho ca `icacls` hỏng.
- Chưa chạy trên `D:\ZeroDuLieu` thật: thư mục tạo ở gốc ổ D được đặt quyền hẹp ngay sau khi tạo, nhưng mới thử trong thư mục tạm của tài khoản. Nhánh Linux chưa chạy.
- Một lần trong các lượt chạy cả bộ, `kiem_thu/p01/kho/test_kiem.py::test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay` đỏ rồi tự xanh ở lượt sau: bài đo giờ, máy đang bận; không liên quan code của phiên.

## 10. Số lần gọi công cụ

Khoảng 37.

## 11. Sau khi điều phối mở đường (commit `f11fa20`)

Điều phối quyết: (1) `kiem_thu\p01\kho_du_lieu\test_khoa_loi.py` vào mục 7 phiếu 1.10, chỉ để bỏ dòng khẳng định 501 và sửa lời chú 467, 468; (2) GIỮ nhãn tạm tới phiên 1.10d; (3) nhận tên thư mục chìa `D:\ZeroChia`, `D:\ZeroChia-thu`; (4) KHÔNG thêm hàm công khai ở `loi\nguoi\so.py` trong phiên này.

Đã làm:
- `test_khoa_loi.py`: bỏ đúng dòng `assert not any(d.startswith("loi/may_chu/") ...)`; lời chú của bài đổi "hôm nay thư mục đó chưa có, tức chưa tệp sản phẩm nào gọi" thành "từ phiên 1.10a thư mục đó đã có hai tệp gọi". Không đổi gì khác trong tệp. Đây là bài cũ duy nhất bị đổi, lý do: luật đã tới hạn, bàn giao 1.6f mục 6 đã dặn.
- Ghi git: `060356e` (code, bài, dòng bài quét), `d1e5136` (bàn giao), và lần ghi mục này.

**Tệp mang dòng `NHAN` tạm, phiên 1.10d phải đổi sang nhãn lát 1.10:**
- `kiem_thu\p01\khung\test_cai_dat.py` (dòng `NHAN = dict(lat="1.6", ...)`, 5 bài `@bai("T1.36", **NHAN)`)
- `kiem_thu\p01\khung\test_khoi_dong.py` (cùng dòng `NHAN`, 12 hàm bài, 14 ca, `@bai("T1.36", **NHAN)`)
Đổi cả mã bài `"T1.36"` trong từng dòng `@bai` lẫn dòng `NHAN`. `conftest.py` của thư mục không mang nhãn.

**Để lại cho phiên sửa đăng nhập trước 1.11** (phiên đó được đụng `loi\nguoi\so.py`): thêm một hàm công khai kiểm Sổ vết của kho hệ thống (ví dụ `kiem_so_vet()` trả `KetQuaKiem`), rồi đổi đúng một dòng ở `loi\may_chu\khoi_dong.py`, trong hàm `mo_so`: `loi._kiem = so._so_vet.kiem_so()`. Cùng lúc nên có hàm đóng Sổ người, để bài của `kiem_thu\p01\khung\conftest.py` (`may.tat`) thôi đóng `so._kho`. Tới lúc đó, bài quét "không đụng tên gạch dưới" mà 1.10c đề nghị phải kê ngoại lệ này.

Kết quả chạy thật SAU khi ghi git (trên `d1e5136`):
- `uv run dung/kiem.py lat 1.6`: "1706 passed, 2 skipped in 66.29s", "Bảng phủ tới lát 1.6: 44 mục đã tới, 1175 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.6: xanh (67.3 giây)."
- `uv run dung/kiem.py lat 1.9`: "1706 passed, 2 skipped in 67.20s", "Bảng phủ tới lát 1.9: 85 mục đã tới, 1134 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.9: xanh (68.3 giây)."
- `uv run dung/kiem.py lat 1.10`: "2 failed, 1704 passed, 2 skipped in 67.64s", "Bảng phủ tới lát 1.10: 98 mục đã tới, 1121 mục chưa tới, 0 mục hoãn, 16 chỗ đỏ.", "Lát 1.10: đỏ (68.7 giây)." Hai bài đỏ là `kiem_thu/p01/gac/test_gac.py::test_kho_that_qua_bo_gac` và `kiem_thu/p01/kho/test_phu.py::test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do`, cả hai chỉ vì nhãn còn thiếu. Nguyên 16 dòng: "lát 1.10: bài T1.2 chưa có", "lát 1.10: bài T1.9 chưa có", "lát 1.10: bài T1.25 chưa có", "lát 1.10: bài T1.26 chưa có", "câu 4: bài T1.2 chưa có", "câu 11: bài T1.2 chưa có", "câu 39: bài T1.2 chưa có", "câu 61: bài T1.25 chưa có", "câu 83: bài T1.25 chưa có", "câu 251: bài T1.9 chưa có", "P6: bài T1.2 chưa có", "C8.4: bài T1.2 chưa có", "F23: bài T1.2 chưa có", "mã 30.14: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "mã 30.24: lát 1.10 đã tới mà chưa có bài mang nhãn ma", "mã 35.73: lát 1.10 đã tới mà chưa có bài mang nhãn ma". Không bài nào hỏng vì code.
- `test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay` không đỏ lại ở cả ba lượt này.
- Tầng ghi chạy qua móc ở ba lần ghi git, đều qua.

Số lần gọi công cụ, tính cả phần này: khoảng 45.
