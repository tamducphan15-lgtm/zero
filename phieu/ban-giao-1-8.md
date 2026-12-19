---
type: project
created: 2026-12-19
updated: 2026-12-19
---
# Bàn giao lát 1.8: Sổ vết và che khoá

Làm đủ năm điểm của mục 3 phiếu. Tầng ghi xanh, tầng `lat 1.8` xanh, bản thật của Sổ vết qua đủ 5 ca M8 của bộ bài hợp đồng và phát được cả băng ngày mẫu. Không sửa hợp đồng, kho, thế giới giả, `goc\`, `bo_bai\`, `dung\`. Chỉ đụng `loi\vet\` và `kiem_thu\p01\vet\`. Có 14 điểm chờ điều phối (mục cuối), trong đó 4 điểm em muốn anh đọc trước: số 1, 3, 6, 11.

## Đã làm, kèm tệp

**`loi\vet\che.py`**: hàm che dùng chung (điểm 4).
- `che(chu, *, so_nhay_cam=True)`: khoá API theo tiền tố (sk-, xai-, gsk_, gh?_, github_pat_, AIza, hf_, tvly-, xox?-, AKIA, EAA), JWT, token bot Telegram, thanh Authorization và Bearer, mật khẩu trong chuỗi kết nối và trong địa chỉ có `ten:mat_khau@`, ô `ten=gia_tri` mang tên khoá (token, secret, password, api_key, access_token, refresh_token, app_secret, mat_khau...), cả dòng cookie, mật khẩu người dùng dán kèm chữ "mật khẩu", "password", "pass", "pwd", "mk" (che tới hết dòng); số thẻ 15 tới 19 số đúng phép Luhn, số căn cước 12 số, số điện thoại (còn ba số đầu, hai số cuối).
- `che_cay(gt)`: dữ liệu lồng nhau, trả bản mới, không sửa bản gốc; ô mang tên khoá thì che cả giá trị; cây tự trỏ vào mình hay sâu quá 12 tầng thì che hết nhánh.
- `che_loi(loi)`: lỗi và chuỗi lỗi gốc lồng bên trong, thành chữ đã che.
- `LocNhatKy`: bộ lọc `logging`, che lời, tham số, vết lỗi.
- Hàm che lỗi thì trả `CHE_HET` cho cả đoạn; đầu vào không phải chữ cũng vậy. Che hai lần ra như che một lần. Không đụng mã bản ghi, vân tay 64 số, giờ mili giây.
- Khác code cũ: không để lại 6 chữ đầu và 4 chữ cuối của khoá (code cũ để lại), che trắng hẳn.

**`loi\vet\so.py`**: `SoVetThat(kho, sinh_ma, ky=None)`, cài đúng giao diện `SoVet` trên một `Kho` đã mở bằng `loi.kho.mo` (tệp này không tự nối SQLite).
- `ghi`: kiểm đủ ô theo hợp đồng (điểm 1), che chữ, nối vân tay dòng cuối, dời mốc cuối, tất cả trong một giao dịch `BEGIN IMMEDIATE`. Sổ đang hỏng thì từ chối ghi (`SoVetHong`); kho bận quá giờ chờ hay mất bảng thì `KhongGhiDuocVet`.
- `ghi_roi_chay(so_vet, dong, luc, chay)`: điểm 2, ghi xong mới gọi `chay`; ghi không được thì `chay` không được gọi.
- `vi_sao`: các dòng của việc theo thứ tự ghi; khách bị từ chối; người bộ não khác bị từ chối, trừ anh; dòng bị sửa lén thì báo `SoVetHong`, không trả ra như lời thật; chữ được che lại trước khi trả ra.
- `bao`: tin báo ở chuông web, chữ đã che, lỗi cùng gốc của một người là một tin (bảng `tin_bao`).
- `kiem_chuoi`, `kiem_so`: đọc cả sổ, chỉ ra dòng hỏng đầu tiên kèm thứ tự và lý do; so mốc cuối (`vet_moc`: số dòng, dòng cuối, vân tay cuối, chữ ký nếu có `ky`).
- `xoa_chu(nguoi, ma_vet, dong_xoa, luc)`: điểm 3, ghi dòng vết loại xoa trước rồi làm trống chữ, chuỗi vẫn lành.
- `rut_gon(luc, *, han_thuong, han_giu_lau, toi_da, chay_thu)`: điểm 5. Chỉ dùng `UPDATE`, không bỏ dòng nào, không vi phạm bài quét của lát 1.7. Cột `luc_rut_gon` ghi dòng nào rút lúc nào.
- `dong`, `tin_bao`: hai thuộc tính chỉ đọc, đúng tên mà `van_tay_so` của thế giới giả cần.

**`loi\vet\__init__.py`**: một dòng lời chú.

**Bài**: `kiem_thu\p01\vet\conftest.py`, `test_so_vet_that.py` (T1.6, T1.24), `test_che_khoa.py` (T1.7), `test_rut_gon_vet.py` (T1.32).

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước: lần chạy đầu, chưa có code: "33 failed, 1 passed, 64 errors". Bài duy nhất xanh lúc đó là bài chỉ dùng hợp đồng (`DongVetMoi` thiếu ô thì không dựng được).
- `uv run dung/kiem.py ghi`: "1265 passed in 23.81s", "Tầng ghi: xanh trong 24.5 giây (trần 60)."
- `uv run dung/kiem.py lat 1.8`: "1265 passed in 23.83s", "Tầng lat: xanh trong 24.5 giây (trần 600).", "Bảng phủ tới lát 1.8: 52 mục đã tới, 1125 mục chưa tới, 0 chỗ đỏ.", "Lát 1.8: xanh (24.6 giây)."
- `uv run pytest kiem_thu/p01/vet -q`: "100 passed in 5.61s". Không bài nào mang nhãn `cham`. Không bài đỏ.
- Số bài theo tệp (đếm của pytest, kể cả ca tham số): `test_so_vet_that.py` 50 (T1.6 và T1.24), `test_che_khoa.py` 37 (T1.7), `test_rut_gon_vet.py` 13 (T1.32); tổng 100.

**Bộ bài hợp đồng M8 trên bản thật**: `test_so_vet_that_qua_bo_bai_hop_dong_m8` chạy đúng `BO_BAI["M8"]` của `kiem_thu\p01\gia\bo_bai_hop_dong.py` với `tao_the_gioi(so_vet=...)` cắm `SoVetThat` trên một sổ bộ não thật trong `tmp_path`. Cả 5 ca qua, không ca nào bỏ: `m8_ghi_noi_thanh_chuoi`, `m8_dong_goi_cong_cu_thieu_y_dinh_bi_tu_choi`, `m8_vi_sao_tra_vet_cua_dung_viec`, `m8_bao_gom_loi_cung_goc`, `m8_chuoi_gay_thi_chi_dung_dong_hong`. Chạy riêng: `uv run pytest kiem_thu/p01/vet -q -k hop_dong_m8` ra "5 passed, 95 deselected". Thêm: chữ ký hàm khớp giao diện; băng `ngay-mau.jsonl` 40 sự kiện phát trên Sổ vết thật khớp mong đợi, chuỗi lành, hai lần ra cùng vân tay sổ.

**Hai chỗ thế giới giả sờ ruột Sổ vết giả**, bản thật tự cấp, không sửa thế giới giả:
- `lam_hong_vet`: `conftest.py` gắn lại trên từng thế giới bằng hàm `sua_len` sửa thẳng một ô trong tệp sổ.
- `van_tay_so`: đọc `so_vet.dong` và `so_vet.tin_bao`, bản thật có hai thuộc tính cùng tên.

**Bài đã đổi sau khi viết (đều là bài mới của lát này, không bài cũ nào bị đụng)**:
- `ly_do="doc"` thành `"cap_nguoi"`: giá trị em bịa không có trong `LY_DO_QUYEN`.
- Bài rút gọn: giờ gọi `T0 + NAM` thành `T0 + NAM + 1` và `+ 10`, vì dòng ghi ở `T0 + i` chưa tới hạn ở đúng `T0 + NAM`; bài sai phép cộng, code đúng.
- `che_cay` khi bộ che hỏng: bài mong tên ô còn nguyên, em đổi thành tên ô cũng bị che hết (chặt hơn).
- Nhãn: tách `NHAN_CHE` (chỉ 30.22) và `NHAN_6_KY` (chỉ 33.58) vì bộ gác đòi mỗi mã LỚN có một bài chỉ mang mã đó.

## Từng chi tiết của dòng danh mục ở mục 6

**30.22**
- Khoá API, token bot, JWT, mật khẩu trong chuỗi kết nối: `che`. Nhật ký: `LocNhatKy`. Terminal của bộ não API và nhật ký hội thoại chưa có ở Phần 1: lát nào dựng chúng thì gọi `che`.
- Kết quả plugin quảng cáo và trang Meta (access_token, app_secret, refresh_token, Bearer, token trong địa chỉ, lỗi lồng nhau, không sửa dữ liệu gốc): `che_cay`, có bài riêng. Nối vào bộ nối Meta là việc của lát ứng dụng đó.
- Chữ gửi tới /tts không vào log truy cập: chưa có máy chủ. `LocNhatKy` sẵn cho lát 1.10 gắn vào log truy cập; đường /tts thuộc phần gọi thoại. Chờ điều phối giao (điểm 12).

**33.57**
- Ghi một dòng trước khi chạy, không ghi được thì không chạy: `ghi_roi_chay`, bài T1.24. Móc của Claude Code (Bash, PowerShell, WebFetch...) là lát 2.5; Codex, Grok, Antigravity dừng cả lượt và "lượt bot, khách chỉ ghi sau" là việc của Cổng và các bộ nối, không ở lát này.
- Ba nhật ký nối băm, có số thứ tự, tệp neo ký: ở Zero là một bảng `vet` mỗi kho, cột `thu_tu`, bảng `vet_moc`. Chữ ký của mốc chỉ có khi bên gọi đưa `ky` (điểm 2).
- Sửa, xoá giữa chừng, cắt đuôi, thêm tay, xoá đầu, xoá neo: đều có bài T1.6.
- Bảo trì 06:30 kiểm: hẹn giờ là Phần 13; hàm `kiem_so` đã sẵn.
- Khoá liên tiến trình: khoá ghi của SQLite (`BEGIN IMMEDIATE`). Bài thử bằng hai kết nối trong một tiến trình, chưa thử hai tiến trình thật.
- Không ghi được dòng hay neo thì từ chối: dòng và mốc cùng một giao dịch.
- Che bí mật, số điện thoại, căn cước trước khi ghi; bộ che hỏng che trắng: có.
- Tệp quá lớn xoay sang .jsonl.1: không áp dụng (SQLite); thay bằng rút gọn.
- Mã chạy chung nối lời gọi, hành động, kết quả: `vet.viec` và `vet.buoc` của hợp đồng; `lan_chay` nằm ở M4, M6. Sổ vết không thêm trường.

**33.58** (mục 9: không mang lớp ký sổ)
- Giữ ý: dòng bị sửa lén không được trả ra như lời thật (`vi_sao` báo `SoVetHong`); sổ mất hay bị thay bằng sổ rỗng thì `kiem_so` không lành và `ghi` từ chối, nên lệnh ra ngoài không chạy.
- Không mang: chữ ký từng dòng, khoá ký riêng của máy chủ, đổi khoá và ký lại. "Mọi cổng đóng, công tắc dừng bật toàn hệ thống" là việc của Cửa quyền và dừng khẩn (lát 2.7), cần gọi `kiem_so` lúc khởi động.

**30.18**
- Quyết định về vai, thẻ duyệt, trả lời tay đi chung chuỗi vết (loại `doi_quyen`, `the`, `nguoi_go_tay`). Người ghi là lát 1.9 và lát thẻ. "Không lưu chữ": hợp đồng đòi dòng mới có chữ, nên bên ghi phải viết câu tả ngắn không chép chữ gốc (điểm 13).

## Chỗ tự chọn về kỹ thuật

- Bảng `vet`: mỗi trường của hợp đồng một cột (bốn ô lồng `nguoi`, `quyet_dinh`, `y_dinh`, `tien` cất JSON), thêm `thu_tu` tự tăng và `luc_rut_gon`. Không cột nào chép lại cột khác, để sửa lén ô nào cũng lộ. Bảng `STRICT`. Có chỉ mục `(viec, thu_tu)`.
- Đọc lại bằng `nhan(Vet, ...)` của hợp đồng; hàng sai vẫn dựng được thành `Vet` chưa kiểm để chỉ ra đúng dòng.
- `PRAGMA secure_delete=ON` trên kết nối của kho mà Sổ vết cầm, để chữ đã bỏ bị ghi đè.
- 12 tháng tính 366 ngày, 5 năm tính 1827 ngày: không bao giờ rút sớm hơn lịch.
- `rut_gon` mặc định 1.000 dòng một lần, trần 10.000, có `chay_thu`, gọi lại không làm gì thêm.
- Mã và giờ do bên gọi đưa, như `rac.py`.

## Chờ điều phối

1. **Bảng của Sổ vết chưa nằm trong tệp đổi khuôn.** `loi\kho\doi\` là ngoài mục 7, nên `so.py` tự bảo đảm ba bảng `vet`, `vet_moc`, `tin_bao` lúc mở (như `rac.py`). Cần một lát kho đưa chúng vào tệp đổi khuôn của kho `bo_nao` và `he_thong`.
2. **Khoá ký của mốc cuối.** Chưa có nguồn khoá (phần giữ chìa của lát 1.6 đang hoãn). Hiện mốc không ký: người sửa được tệp sổ thì sửa được cả dòng cuối lẫn mốc, tức cắt đuôi khéo vẫn lọt. Có `ky` thì bắt được (có bài).
3. **Rút gọn chưa bỏ được các ô có cấu trúc.** Sau rút gọn dòng còn người, cửa, loại, giờ, việc, bước và cả `quyet_dinh`, `y_dinh`, `tien`, `the`, `phieu_kiem`, `ngu_canh`, `ban_model`, vì hợp đồng tính vân tay dòng trên các ô này; bỏ đi là chuỗi gãy. Chữ thì bỏ hẳn. Muốn đúng chữ "chỉ còn ai, làm gì, lúc nào" thì phải đổi hợp đồng `van_tay_vet`.
4. **Dòng nào là của tiền, quyền, thẻ.** Em chọn: có `tien`; có `the`; loại `the`, `doi_quyen`, `dung_khan`, `cho_muon_goi`, `tu_choi_vao`; hoặc Cửa quyền ra thẻ hay từ chối. `dang_nhap`, `doi_cai_dat` đang là dòng thường. Sau 5 năm các dòng này cũng bị bỏ chữ.
5. **Xoá chữ lén không phân biệt được với xoá hợp lệ.** Vì vân tay tính trên vân tay nội dung (điểm 3 của phiếu), ai sửa thẳng tệp, đặt chữ rỗng kèm `da_xoa`, thì `kiem_chuoi` vẫn báo lành. Đây là hệ quả của thiết kế, không phải lỗi cài; muốn chặn cần chữ ký hoặc luật "dòng đã xoá phải có dòng xoa trỏ tới".
6. **Số nhạy cảm trong chữ gửi model.** Phiếu nói hàm che dùng chung cho cả chữ sắp gửi model. Mặc định em che cả số điện thoại, căn cước, số thẻ ở mọi nơi; như vậy model không còn thấy số điện thoại khách gõ. Có tham số `so_nhay_cam=False` để lát M5 chọn, khoá thì luôn che. Anh quyết.
7. **Số điện thoại** che còn ba số đầu, hai số cuối, theo code cũ; căn cước và số thẻ che trắng.
8. **Che trước khi trả ra.** Dòng cũ mà bộ che hôm nay còn bắt được gì thì `vi_sao` trả dòng đó ở khuôn đã bỏ chữ (`da_xoa` đúng, chữ rỗng); sổ không đổi. Hợp đồng không có khuôn nào khác cho "có chữ nhưng không đưa".
9. **`kiem_chuoi` báo lỗi `SoVetHong`** khi sổ hỏng mà không có dòng để chỉ (cắt đuôi, sổ rỗng, mất mốc). Hợp đồng ghi trả `Vet | None`; em không trả trống vì trống nghĩa là lành.
10. **Tệp WAL.** Sau khi bỏ chữ em dồn WAL kiểu `RESTART`; phần đuôi tệp WAL có thể còn chữ cũ tới khi bị viết đè hay tới khi kho đóng. Kiểu dồn cắt hẳn tệp mang một chữ mà bài quét của lát 1.7 cấm, em không dùng và không sửa bài quét. Đề nghị `loi\kho\` có một hàm dồn tệp.
11. **T1.7 mới chứng minh tới đâu.** Vết, tin báo, nhật ký, lỗi, tệp: chứng minh thật, kể cả tìm từng byte trong tệp sổ. "Câu trả lời" và "chữ gửi tới model giả": bài cho chữ qua `che` rồi chạy lượt trên thế giới giả và xác nhận khối ngữ cảnh, câu trả lời, sổ đều sạch; nhưng thế giới giả không tự gọi `che`, và dây nối thật (Bàn ngữ cảnh, bộ nối, đường trả lời) thuộc lát sau. Mật khẩu dán trơ trọi không kèm chữ báo trước thì không mẫu nào bắt được. Thông tin y tế (C8.5) cũng không che theo mẫu được.
12. **/tts và log truy cập** của máy chủ: giao cho lát 1.10 hay lát gọi thoại.
13. **30.18 "không lưu chữ"** so với hợp đồng đòi dòng mới có chữ.
14. **Phân quyền xem vết theo cấp.** Hiện mọi người của bộ não, trừ khách, xem được vết của mọi việc trong bộ não đó. Chia theo cấp (C10.4, bài T1.3 của lát 1.9) chưa làm. `bao` chưa ghi dòng vết loại `bao_tin`, tin cùng gốc trả tin cũ kể cả khi đã đọc (theo bản giả); kênh ngoài và tắt tiếng là Phần 7. `rut_gon` không ghi dòng vết riêng cho lần rút, chỉ có cột `luc_rut_gon`.

## Chưa làm

- Không có phần nào của mục 3 bị bỏ. Các thứ ngoài lát: màn hình Vì sao, báo tin ra kênh, hẹn giờ rút gọn và kiểm sổ, móc ghi vết của từng công cụ, lớp ký sổ.
- Không đọc bản đang chạy ở `D:\Javis`, không đọc khoá hay dữ liệu thật. Code cũ chỉ đọc hai khoảng dòng của phiếu ở commit 7abbf0f58. Móc an toàn của máy không chặn lần nào.

## Còn nghi ngờ, hợp đồng muốn đổi

- Điểm 3 và 5 ở trên là hai chỗ hợp đồng M8 nên xem lại: vân tay dòng tách phần "ai, làm gì, lúc nào" khỏi phần còn lại, và dấu phân biệt rút gọn với xoá theo yêu cầu (hiện nằm ở cột `luc_rut_gon` ngoài hợp đồng).
- Mẫu che theo ô `ten=gia_tri` và chữ "pass", "mk" có thể che nhầm câu thường (ví dụ "pass: 5 bài"). Em chọn che nhầm hơn che sót.

## Bước kế tiếp

1. Điều phối quyết các điểm 1, 3, 6, 11 trước; còn lại ghi vào lát nhận.
2. Lát 1.9 (Sổ người) ghi dòng `doi_quyen`, `dang_nhap` qua `SoVetThat` trên kho hệ thống.

## Số lần gọi công cụ và mức đầy lúc dừng

Khoảng 38 lần gọi công cụ. Dừng ở chỗ sạch: hai tầng xanh, đã ghi git một lần cho code, bài và bàn giao.

## Phiên nối 1.8b: che số theo đích của chữ (câu 236)

Câu 236: gửi model thì che số thẻ, số tài khoản ngân hàng, số căn cước, số điện thoại để model thấy; sổ vết và nhật ký vẫn che hết. Điểm chờ điều phối số 6 ở trên đã có câu trả lời, điểm 7 giữ nguyên.

**Đã làm** (`loi\vet\che.py`, `kiem_thu\p01\vet\test_che_khoa.py`):
- Bỏ hẳn công tắc `so_nhay_cam`. `che`, `che_cay`, `che_loi` nhận `dich`, một trong `DICH = ("luu", "gui_model")`; mặc định `luu`. Thêm `che_gui_model(chu)`.
- `luu` (vết, nhật ký, tin báo, thẻ): che khoá, mật khẩu, số thẻ, số tài khoản, số căn cước, số điện thoại. `gui_model`: như trên, chỉ trừ số điện thoại.
- Không có đích nào bỏ che số thẻ, tài khoản, căn cước. Đích lạ (chữ khác, rỗng, None, False) thì che hết cả đoạn, không rơi về "không che". Gọi với `so_nhay_cam=` nay là `TypeError`.
- `so.py` và `LocNhatKy` không đổi: vẫn gọi `che` mặc định, tức che hết.

**Mẫu số tài khoản ngân hàng (mới)**: số tài khoản không có phép kiểm như số thẻ, nên chỉ bắt khi đứng sau chữ báo trước.
- Bắt: dãy 6 tới 19 số (được chen dấu cách, chấm, gạch) đứng sau "stk", "số tài khoản", "số tk", "tài khoản", "account number", "account no", "chuyển khoản" (có hay không dấu), cách nhiều nhất sáu chữ không mang số, có hay không dấu hai chấm, bằng, gạch. Thành `[đã che: số tài khoản]`, chữ báo trước còn nguyên.
- Bắt nhầm được: bất kỳ dãy số nào đứng sau các chữ đó, ví dụ "tài khoản Zalo 0912345678" (số điện thoại bị che cả khi gửi model), "chuyển khoản cho đơn 20261219001" (mã đơn), mã tài khoản người dùng toàn số.
- Bắt sót: số tài khoản dán trơ trọi; đứng sau chữ khác ("ck", chỉ tên ngân hàng); cách chữ báo trước quá sáu chữ hoặc có một chữ mang số chen giữa. Số tài khoản 10 số bắt đầu bằng 0 dán trơ trọi còn trông như số điện thoại, nên tới được model. Số tài khoản đúng 12 số trơ trọi thì bị che như số căn cước.
- Mã đơn dài toàn số không kèm chữ báo trước ("đơn 20261219001", "mã vận đơn 8412345678901") không bị đụng; có bài.

**Bài**: thêm bốn bài mang `cau=[18, 48, 236]` (chữ gửi model; không có đường bỏ che; vết, nhật ký, tin báo che hết; mẫu số tài khoản bắt gì) và ba ca số tài khoản vào bảng `SO_GIA` (chạy qua tin, lỗi, tệp, vết, nhật ký, thế giới giả). Lần chạy đầu trước khi sửa code: "10 failed, 96 passed". Nhãn câu 236 không làm tầng nào đỏ dù bảng phủ trỏ câu này tới lát 12.10.

**Bài cũ đã đổi** (đều là bài của lát 1.8):
- `test_so_nhay_cam_che_duoc_rieng_con_khoa_thi_luc_nao_cung_che`: bỏ, vì nó khẳng định `so_nhay_cam=False` để nguyên mọi số, trái câu 236. Ba điều nó giữ (khoá luôn che; che mặc định che hết; số điện thoại còn ba số đầu hai số cuối) nằm trong các bài mới.
- `test_ham_che_loi_thi_che_het_ca_doan`: chỉ đổi tên tham số của hàm giả `hong(chu, so_nhay_cam)` thành `hong(chu, dich)`.

**Kết quả**:
- `uv run dung/kiem.py ghi`: "1271 passed in 22.88s", "Tầng ghi: xanh trong 23.6 giây (trần 60)."
- `uv run dung/kiem.py lat 1.8`: "1271 passed in 23.02s", "Tầng lat: xanh trong 23.7 giây (trần 600).", "Bảng phủ tới lát 1.8: 52 mục đã tới, 1126 mục chưa tới, 0 chỗ đỏ.", "Lát 1.8: xanh (23.8 giây)."

**Còn lại**: dây nối thật vẫn chưa có. Lát M5 phải gọi `che_gui_model` (hoặc `dich="gui_model"`) cho mọi khối chữ trước khi gửi model; bài của lát này chỉ chứng minh hàm.
