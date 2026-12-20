---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.6: Kho dữ liệu, cấu hình, kho khoá

Phần 1, lát 6 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219; kho khoá theo đúng tài khoản chạy lõi, một bài mới T1.36.

**Đổi ngày 19/12/2026** (bản sửa thiết kế số 5; câu 235, 237, 240, 248): trích thêm bốn câu đó; phần giữ chìa trên Windows của bước 6 dời sang phiên nối 1.6e, ngay trước lát 1.10 (câu 240); thêm bước 7 tới 10 cho bốn phiên nối 1.6b, 1.6c, 1.6d, 1.6e; mục 7 kê tên tệp của từng phiên; mục 9 thêm việc các phiên nối không làm.

**Đổi ngày 20/12/2026** (bản sửa thiết kế số 6, `sua-thiet-ke-6-chi-tiet.md`): phần giữ chìa chia làm hai phiên. Bước 10 (phiên 1.6e) thu lại còn đúng phần phải viết tên tắt của cơ chế giữ chìa của Windows, để thời gian anh nới móc an toàn ngắn nhất; điều kiện mở phiên đó không đổi (câu 240). Bước 11 mới (phiên 1.6f) nhận phần còn lại, không viết tên tắt ở đâu, chạy được ngay: khoá của lõi, đường tạo kho khoá lần đầu không cần người, dấu của tệp chìa, hàm soát.

## 1. Mục tiêu

Câu 11: "tách hẳn, kín hoàn toàn". Lát này lo phần: kho dữ liệu, cấu hình, kho khoá.

## 2. Kết quả phải có

- Hàm mở kho bắt buộc có `NguCanhNguoi`: kho hệ thống, sổ của một bộ não, ngăn riêng của một người.
- Ghi không mất khi đứt giữa chừng; cấu hình giữ ba bản gần nhất.
- Kho khoá đã mã hoá.
- Kho khoá, tệp chìa, `khoa_tai_may` và thư mục dữ liệu chỉ cho tài khoản chạy lõi.

## 3. Làm cụ thể

1. Một tệp SQLite cho mỗi bộ não, theo sơ đồ ở mục 2 trang Nền kỹ thuật. Mở với WAL, `foreign_keys=ON`, `busy_timeout`.
2. Đổi khuôn kho bằng tệp đánh số trong `loi\kho\doi\`, chạy lúc mở, sao một bản trước khi đổi.
3. Cấu hình: ghi tệp tạm cạnh nó, `fsync`, rồi `os.replace`. Đọc hỏng thì lùi về bản gần nhất còn đọc được và báo; cả ba hỏng thì dừng, không bao giờ trả cấu hình trống.
4. Kho khoá: thiếu thư viện hay thiếu chìa thì từ chối lưu. Javis cũ cất dạng chữ thường khi thiếu chìa, không mang phần đó.
5. Đường dẫn dùng `pathlib`. Không viết cứng `D:\`.
6. Một tài khoản (câu 219): chìa giữ bằng DPAPI của tài khoản chạy lõi, phạm vi người dùng hiện tại; trên Linux là tệp quyền 600. Mỗi lần mở kho, đọc quyền tệp của `khoa.sqlite`, tệp chìa, `khoa_tai_may` và thư mục dữ liệu: có ai ngoài tài khoản đó, SYSTEM và nhóm quản trị thì không mở, báo anh. Lúc này chỉ có một tài khoản; ngăn ở Phần 14 là tài khoản khác, không giải được chìa, nên không phải sửa gì ở đây.
7. Phiên nối 1.6b, đổi khuôn và kho thử (bản sửa thiết kế số 5, chi tiết ở `sua-thiet-ke-5-chi-tiet.md`; điểm L3 của báo cáo kiểm an toàn `kiem-an-toan-1-6-toi-1-9.md`; câu 237). Không viết phần giữ chìa, không nhắc tên tắt của cơ chế đó trong tệp nào. Viết bài trước, cho thấy đỏ, rồi làm đúng các việc sau:
   - Bước đổi khuôn 0002 cho bốn loại kho, đúng tên tệp ở mục 7 và đúng bảng ở mục 2 trang Nền kỹ thuật, đoạn "Bảng trong từng tệp kho, và tệp đổi khuôn". Cột của `rac`, của ba bảng Sổ vết và của các bảng Sổ người chép đúng khuôn đang nằm trong `loi\kho\rac.py`, `loi\vet\so.py`, `loi\nguoi\bang.py` (phiên chỉ đọc ba tệp này), kể cả chỉ mục và trigger cùng tên; thêm cột `vet_moc.so_da_xoa` (số nguyên, mặc định 0), hai cột `ve_kho.che_do`, `ve_kho.goc_luc_tao` và ba trigger giữ dòng `ve_kho`. Bước đổi khuôn viết lệnh tạo bảng trần; ba tệp code kia còn tự tạo bảng cho tới phiên nối của lát mình, và vì lệnh của chúng chỉ tạo khi chưa có nên tầng ghi vẫn xanh. Bước 0002 không ghi dòng nào vào `vet_moc`: dòng mốc đầu là bước 0003 của phiên nối 1.8d. Bài của lát không gắn cứng số khuôn mới nhất, đọc nó từ số tệp đổi khuôn, vì lát sau còn thêm bước.
   - `NoiDuLieu`: gốc phải là đường thật (gỡ lối nối và đoạn hai chấm rồi so với đường bên gọi đưa, khác thì từ chối); thư mục gốc hay một thư mục trên đường tới tệp kho là lối nối, lối tắt thì kho không mở.
   - Kho thật và kho thử theo câu 237: lúc tạo tệp kho ghi `che_do` (thu khi gốc mang đúng tên `ZeroDuLieu-thu`, còn lại là that) và `goc_luc_tao` (đường thật của gốc); `mo.py` đọc dấu lúc mở và đặt vào một ô của `Kho`, một hàm `la_kho_thu(kho)` chỉ đọc ô đó, đúng khi dấu là thu và đường thật của gốc đang mở bằng đúng `goc_luc_tao` (so bằng chuỗi của đường đã gỡ, vì phép so đường của `pathlib` trên Windows không phân biệt hoa thường); dấu, tên thư mục và đường lệch nhau thì `KhoLa`, kho không mở; sổ bộ não, ngăn riêng, kho khoá phải cùng `che_do` với kho hệ thống của gốc đó. Lõi không nhận hằng, cờ, tham số, biến môi trường hay ô cấu hình nào nói một đường là kho thử. Bài theo đúng ba ca người kiểm đã chạy: lối nối tên `ZeroDuLieu-thu` trỏ vào kho thật; đổi tên thư mục kho thật; đường có đoạn hai chấm; thêm ca chép kho thử sang đường khác thì không mở.
   - Chi tiết phải theo, đều ghi ở mục 2 trang Nền kỹ thuật, đoạn "Kho thật và kho thử": cột `che_do` mặc định là that, tệp kho có trước bước 0002 là kho thật và `goc_luc_tao` của nó để trống, không lệnh nào sửa hai cột; ba trigger (cấm sửa hai cột, cấm xoá dòng `ve_kho`, cấm ghi dòng thứ hai); gốc chưa có kho hệ thống thì không so `che_do` giữa các kho; kho ghi that ở gốc không mang tên kho thử thì mở ở đường nào cũng được, `goc_luc_tao` của kho thật chỉ để ghi nhận, không so (câu 248; có bài dời kho thật sang đường khác vẫn mở, mang nhãn câu 248, bài T1.16); kho ghi that ở gốc mang tên kho thử thì `KhoLa`. Gỡ lối nối bằng `pathlib`, lúc mở kho, không lúc dựng `NoiDuLieu`. Mỗi dòng trong tệp `.sql` không quá 120 chữ.
   - Bài T1.16 đang cấm chữ tên thư mục dữ liệu trong mọi tệp của `loi\kho\`, mà luật mới buộc `loi\kho\` so tên đó. Phiên được đổi bài ấy, đúng một chỗ: cho đúng một hằng tên thư mục `ZeroDuLieu-thu` ở `loi\kho\noi.py`; vẫn cấm ổ đĩa và đường dẫn đủ. Không tách chữ, không ghép chuỗi để qua bài.
   - Nhãn: bài kho thật và kho thử mang nhãn câu 237 và 248, đều là bài T1.16; bài đang giữ sự thật hiện tại của phần giữ chìa (không có chìa thì từ chối lưu), là bài T1.36, mang thêm nhãn câu 235 và 240.
   - Phiên này thêm khoảng hai mươi bảng cho mỗi lần tạo kho hệ thống. Tầng ghi vượt 55 giây thì gắn nhãn `cham` cho bài mới chậm nhất của chính phiên này và ghi vào bàn giao; không nâng trần 60 giây.
   - Không sửa `loi\kho\rac.py`.
   - Lệnh: `uv run dung\kiem.py lat 1.6`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-6b.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
8. Phiên nối 1.6c, lối mở và nơi dữ liệu (bản sửa thiết kế số 5; điểm L1 và NÊN SỬA 11 của báo cáo kiểm an toàn), chạy sau 1.6b. Viết bài trước, cho thấy đỏ, rồi làm đúng các việc sau:
   - `NoiDuLieu` thêm thuộc tính `thung_rac`, và thêm thư mục chìa do bên gọi đưa, không trùng và không nằm trong gốc dữ liệu; tệp chìa dời ra đó; tham số này được trống, khi trống thì kho khoá không mở. Bài: thư mục chìa nằm trong gốc dữ liệu thì từ chối.
   - `mo.py`: thêm lối riêng `mo_he_thong_cho_so_nguoi(noi)`, chỉ mở `he_thong.sqlite` đã có, không tạo kho, không nhận và không sinh `NguCanhNguoi`; kho mở bằng lối này để trống ô người và mang dấu do Sổ người mở. Bỏ tham số `thu_muc_doi` khỏi mọi hàm mở và khỏi `mo_kho_khoa`, bài của lát vá hằng `THU_MUC_DOI`. Thêm một hàm dồn tệp WAL của kho đang mở, để Sổ vết gọi sau khi bỏ chữ. Chưa siết ai mở được kho hệ thống: việc đó ở phiên nối 1.7c.
   - Phần "chỉ `mo.py` nối SQLite" của bài T1.16 quét cả `loi\`, không chỉ `loi\kho\`.
   - Lệnh: `uv run dung\kiem.py lat 1.6`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-6c.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
9. Phiên nối 1.6d, siết kho khoá, quyền tệp, cấu hình (bản sửa thiết kế số 5; điểm L4 và NÊN SỬA 10, 12, 14 của báo cáo kiểm an toàn), chạy sau 1.6c. Viết bài trước theo đúng ca người kiểm đã chạy, cho thấy đỏ, rồi làm đúng các việc sau:
   - Kho khoá: cấp khach không mở và không cất khoá nào; cất một khoá của bộ não đòi Quản lý của bộ não đó, cấp chu đang ở bộ não đó, hoặc chính chủ tài khoản của dòng; dòng có `chu_tai_khoan` chỉ ngữ cảnh của đúng người đó mở được; cất không bao giờ ghi đè dòng có sẵn của người khác. Khoá chung của cả hệ thống chỉ ngữ cảnh cấp chu mở; dòng có `ket_noi` là loi thì hàm mở công khai từ chối với mọi người. Bài: Thành viên, Chỉ hỏi, Quản lý mở khoá chung bị từ chối.
   - Quyền tệp: trên Windows xét cả chủ của tệp; xét thêm tệp `-wal`, `-shm`, các bản `.truoc-*`, thư mục `thung_rac`, `cau_hinh.json`, thư mục chìa.
   - Cấu hình: `ghi_cau_hinh` đòi `NguCanhNguoi` cấp chu, trừ đúng lần ghi đầu tiên khi chưa có tệp cấu hình nào (kể cả bản `.truoc`, bản `.hong`), là lần của bước cài đặt tại máy; `doc_cau_hinh` vẫn không đòi người; bản đang dùng không mở được sau đủ sáu lần đọc thì dừng và báo, không lùi về bản trước; chỉ nội dung hỏng mới lùi.
   - Công cụ khôi phục kho gỡ đoạn hai chấm và lối nối trước khi so đường dẫn.
   - Lệnh: `uv run dung\kiem.py lat 1.6`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-6d.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
10. Phiên nối 1.6e, hai hàm giữ chìa (câu 240, đổi câu 235; bản sửa thiết kế số 6 thu hẹp). Chạy SAU phiên 1.6f, ngay trước lát 1.10. Chỉ mở phiên khi anh đã tự nới móc an toàn cho đúng hai tệp `loi\kho\chia.py` và `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`; chưa nới thì không mở phiên này và không mở lát 1.10. Tên tắt của cơ chế đó chỉ được viết trong đúng hai tệp ấy; bàn giao và mọi tệp khác gọi nó là cơ chế giữ chìa của Windows. Móc chặn theo chữ trong lệnh, không chỉ theo tệp: lệnh máy, lời ghi vào git, lệnh tìm chữ của phiên cũng không được chứa tên tắt; bị móc chặn thì dừng và báo anh, không tách chữ, không đổi cách viết. Viết bài trước, cho thấy đỏ, rồi làm đúng các việc sau, không thêm việc nào:
   - Hai hàm gói và bóc chìa trên Windows ở `chia.py`, phạm vi người dùng hiện tại (điểm 6 ở trên). Hai bài: tệp chìa không chứa chìa thô ở dạng nào; sửa một byte của tệp chìa thì không bóc ra.
   - Bỏ chìa giả của bài ở mọi tệp bài kho khoá (các tệp khác ngoài hai tệp trên không cần viết tên tắt để bỏ) và bỏ bài giữ sự thật cũ "không có cách giữ chìa thì từ chối lưu"; các bài T1.36 và bài của `khoa_loi.py` chạy bằng chìa thật. Nhãn câu 240 và 235 chuyển sang bài mới.
   - Chạy lại bằng chìa thật nhóm bài mà các lượt kiểm an toàn mới đọc code được vì thiếu chìa: khách không mở; người Chỉ hỏi không đọc khoá chung; token có `chu_tai_khoan` chỉ đúng người đó mở, người khác không đọc và không ghi đè, kể cả cấp chu; dòng loi không ai mở hay cất bằng hàm công khai; `KhoKhoa` trên một bản chép của `Kho` bị từ chối; dấu của tệp chìa theo bước 11. Kết quả từng ca ghi vào bàn giao.
   - Không sửa `khoa_loi.py`, `mo.py`, `loi\vet\`, `loi\nguoi\`. Việc gì của bước 11 còn dở thì không làm bù ở đây: dừng, ghi bàn giao.
   - Lệnh: `uv run dung\kiem.py lat 1.6`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-6e.md`, kê từng bài cũ đã đổi và vì sao.
11. Phiên nối 1.6f, khoá của lõi và đường tạo lần đầu (bản sửa thiết kế số 6; lượt kiểm an toàn thứ hai mục NÊN SỬA 3; báo cáo kiểm bản sửa 6). Không viết tên tắt ở đâu, không cần anh nới móc: chạy được ngay, TRƯỚC 1.6e, với chìa giả của bài như các bài kho khoá đang dùng. Viết bài trước, cho thấy đỏ:
   - (a) Khoá của lõi (trang Nền kỹ thuật, M1, đoạn "Khoá của lõi", và mục 2, đoạn "Ai mở được kho nào"): tệp mới `khoa_loi.py`. Một lối riêng mở `khoa.sqlite` chỉ để đọc đúng dòng `ket_noi` là loi và chỉ trả các khoá con theo nhãn cố định, không trả bí mật gốc, không nhận và không sinh `NguCanhNguoi`. Bốn khoá con: băm định danh; ký `kiem_ngan`; ký mốc cuối của Sổ vết; mã hoá băm mật khẩu và bí mật hai lớp của tầng đăng nhập (khoá thứ tư là của bản sửa thiết kế số 6). Bài: bốn khoá con khác nhau; gọi lại không đổi; mất chìa thì không lấy được khoá nào; hàm mở và hàm cất công khai của kho khoá từ chối dòng loi với mọi ngữ cảnh.
   - (b) Lối riêng không tự nối SQLite: `loi\kho\mo.py` có thêm một lối mở riêng cho nó, qua đủ các bước xét của mọi lối mở (gốc là đường thật và không bắt đầu bằng hai gạch chéo, thư mục chìa, quyền tệp, đổi khuôn, dòng nhận mặt, bảng năm ô), không nhận, không sinh `NguCanhNguoi`, vì bài của lát này chỉ cho `mo.py` nối SQLite.
   - (c) Đường tạo lần đầu. Tạo kho khoá và tạo chìa bằng hàm công khai đều đòi cấp chu, mà lúc cài đặt chưa có người nào. Hàm cài đặt của `khoa_loi.py` là đường DUY NHẤT tạo kho khoá và tệp chìa mà không có người: chỉ chạy khi gốc chưa có kho hệ thống (chưa có Chủ), chưa có `khoa.sqlite` hoặc kho khoá chưa có dòng nào, và chưa có tệp chìa. Nó tạo `khoa.sqlite` bằng lối mở riêng của `mo.py` (lối này, khác lối của Sổ người, được tạo tệp trong đúng điều kiện trên), tạo tệp chìa, sinh bí mật 32 byte rồi ghi dòng loi. Kho đã có dòng mà mất chìa thì từ chối như `tao_chia`. Bài: gốc trống ra đủ ba thứ; chạy lần hai từ chối và không đổi gì; kho đã có khoá thì từ chối; gốc đã có kho hệ thống thì từ chối. Một bài quét giữ rằng trong mọi thư mục sản phẩm không tệp nào gọi lối riêng và hàm cài đặt này (chỗ gọi duy nhất sẽ là lối khởi động và bước cài đặt của lát 1.10, ở `loi\may_chu\`).
   - (d) Dấu của tệp chìa, để kho thử không dùng chung thư mục chìa của kho thật. Tệp chìa mang dấu thu hay that của gốc nó phục vụ. Dấu thu: mang thêm đường thật của gốc, lệch dấu hay lệch đường thì không bóc (câu 237). Dấu that: chỉ so dấu, gốc dời sang đường nào cũng bóc (câu 248). Đặt dấu ở phần đọc và ghi tệp chìa, không ở hai hàm gói và bóc. Bài: nơi dữ liệu ghép gốc thử với thư mục chìa của gốc thật không mở được kho khoá thử, và chiều ngược lại (đúng ca người kiểm lượt hai đã chạy); kho thật dời sang thư mục khác, giữ thư mục chìa, kho khoá vẫn mở; kho thử dời đi thì không.
   - (e) Hàm soát cho lúc khởi động: kê cả kho, kể cả dòng loi, chỉ trả mã của các khoá không giải được, không trả giá trị nào, không nhận và không sinh `NguCanhNguoi`; có bài. Hàm `soat` công khai vẫn chỉ kê khoá người gọi mở được.
   - (f) Hàm mới nào nhận `NguCanhNguoi` thì gọi `mo.can_nguoi(nguoi, goc)` có đưa gốc; `Kho` không còn ô người (đọc `ma_nguoi`, `cap`); không thêm tên công khai nào trả ra ngữ cảnh có dấu, `Kho` hay kết nối: bài chạy thật của lát 1.9 đang giữ điều đó. Còn chỗ trong 45 lần gọi công cụ thì đổi ô `nd` của `KhoKhoa` thành ô gạch dưới; không kịp thì ghi bàn giao.
   - Ghi vào bàn giao, không tự làm: hai gốc thật dùng chung một thư mục chìa thì dấu không phân biệt được (cấm hay nhận là hở: điều phối quyết); đường làm chìa mới khi mất chìa mà kho còn khoá; điều phiên thấy về việc đặt tệp neo của Sổ vết trong thư mục chìa (phiếu 1.8 bước 9).
   - Không sửa `loi\vet\`, `loi\nguoi\`: nối khoá của lõi vào Sổ người và Sổ vết là việc của lát 1.10. Lệnh: `uv run dung\kiem.py lat 1.6`, rồi `ghi`. Bàn giao: `ban-giao-1-6f.md`. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch.

## 4. Câu trả lời của anh áp dụng

> 11. **Bộ não có thấy dữ liệu của nhau không** (13/12): tách hẳn, kín hoàn toàn; chỉ anh hỏi chéo được từ bộ não của anh. Không có kho dùng chung (anh đã thấy lựa chọn đó và không chọn).

> 40. **Nhóm 31 và 35, Zero chạy ở đâu** (14/12): máy của anh trước, thiết kế sẵn để chuyển lên máy chủ khi phần khách và nhân viên chạy thật, không phải làm lại.

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 235. [Đã sửa hoặc làm rõ ở câu 240] Phần giữ chìa của kho khoá trên Windows (lát 1.6): móc an toàn của anh chặn tệp nhắc tới cơ chế đó; để phần này lại làm sau, chạy tiếp các lát khác. Cho tới khi làm, kho khoá từ chối lưu trên Windows.

> 237. [Đã sửa hoặc làm rõ ở câu 248] Kho thử nhận ra bằng gì: bằng dấu ghi trong kho lúc tạo và đúng đường dẫn của kho thử, lệch là không mở; kho nào đã từng có Chủ thật thì không bao giờ được coi là kho thử. Không nhận ra kho thử chỉ bằng tên thư mục.

> 240. Phần giữ chìa của kho khoá trên Windows (đổi câu 235): làm ngay trước lát 1.10. Chủ tự nới móc an toàn cho đúng hai tệp của Zero; chưa nới thì dừng ở trước lát 1.10.

> 248. Dữ liệu thật của Zero bị dời sang đường khác (đổi ổ, khôi phục sao lưu sang thư mục khác): kho mang dấu thật thì mở ở đường nào cũng được, không cần lệnh xác nhận. Kho thử thì vẫn theo câu 237.

## 5. Đoạn Nguyên lý áp dụng

**P3**

> ## P3. Trạng thái nằm ngoài model
> Phát biểu. Mọi thứ cần thiết để tiếp tục công việc (mục tiêu, kế hoạch, tiến độ, quyết định đã đưa ra, bài học, việc còn dở) phải được ghi ra một nơi lưu trữ bền bên ngoài model. Bài kiểm tra: nếu bạn tắt agent giữa chừng và khởi động một phiên hoàn toàn mới, thậm chí bằng một model khác, nó có tiếp tục đúng chỗ không?
> Vì sao. Model không có trạng thái (F7), ngữ cảnh sẽ bị nén hoặc cắt (F6), và nhiệm vụ dài vượt quá một phiên (F15). Các agent chạy dài hiệu quả đều dựa vào tệp tiến độ, danh sách việc có cấu trúc và lịch sử thay đổi [9][24]. Hợp nhất trạng thái thực thi với trạng thái nghiệp vụ giúp agent dễ dừng, tiếp tục, và kiểm tra [30].
> Hệ quả thiết kế.
> - Trạng thái công việc là dữ liệu có cấu trúc (danh sách việc, trạng thái từng việc), không phải đoạn văn tự do.
> - Mỗi phiên bắt đầu bằng việc đọc trạng thái, kết thúc bằng việc ghi trạng thái.
> - Tách rõ: trạng thái công việc (ngắn hạn), bộ nhớ sự kiện (đã xảy ra gì), tri thức (điều gì đúng), quy trình (cách làm).
> - Ưu tiên các thay đổi có thể đảo ngược và có lịch sử (phiên bản, nhật ký), để có thể quay về điểm tốt gần nhất.

**P6**

> ## P6. Ranh giới tin cậy và quyền tối thiểu
> Phát biểu. Harness phải phân biệt rõ ai được ra lệnh (người dùng hợp lệ, người vận hành) và cái gì chỉ là dữ liệu (nội dung web, email, tài liệu, kết quả công cụ). Mỗi agent chỉ được cấp đúng những quyền tối thiểu cần cho công việc, và không bao giờ đồng thời giữ cả ba yếu tố của bộ ba chết người mà không có kiểm soát [21].
> Vì sao. Model không tách được kênh lệnh và kênh dữ liệu (F22), có thể bị lợi dụng để rò rỉ dữ liệu (F23), và có thể hành động ngoài ý muốn dưới áp lực mục tiêu (F24). Danh sách OWASP xếp tiêm lệnh và cấp quyền quá mức (excessive agency) vào nhóm rủi ro hàng đầu [16].
> Hệ quả thiết kế.
> - Đánh dấu nguồn gốc mọi nội dung vào ngữ cảnh (tin cậy hay không tin cậy).
> - Quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly), không chỉ bằng chỉ dẫn trong prompt.
> - Khi agent đã tiếp xúc nội dung không tin cậy, thu hẹp quyền của các bước sau (đặc biệt là quyền gửi ra ngoài).
> - Bí mật (mật khẩu, khóa API) không bao giờ đi vào ngữ cảnh của model.

**C8.3**

> 3. Bí mật nằm ngoài ngữ cảnh. Mật khẩu, khóa API, token không bao giờ đi vào prompt hay kết quả công cụ. Công cụ tự lấy thông tin xác thực từ kho bí mật khi thực thi.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 32.36 | LỚN | Tệp cấu hình chống mất và chống ghi đè trống | Cấu hình ghi nguyên tử (ghi tệp tạm rồi thay) kèm bản .bak của bản tốt trước đó. Tệp đọc hỏng thì giữ lại bản hỏng để cứu tay, đọc lại tối đa 6 lần (phần mềm diệt virus hay khoá tệp thoáng qua trên Windows), rồi dùng .bak; không đọc được cả hai thì KHÔNG coi là máy mới (để giao diện không hiện lại trình cài đặt và lần lưu kế tiếp không xoá tài khoản, model, kênh). Cấu hình trống đè lên máy đã cài đặt bị từ chối. Khoá mã hoá bí mật bị lệch (mất tệp khoá) thì giá trị đã mã hoá không bị ghi rỗng đè, và log báo to những trường nào không giải mã được. | đang bật | config.py _doc_file_settings, _ghi_nguyen_tu, _chan_ghi_trang, _giu_secret_khong_giai_duoc |
| 35.69 | LỚN | Khoá độc quyền, từ chối tên bộ não lạ, so định danh theo đích đến | Mọi đường ghi tự động (học, curator, đồng bộ) phải giành khoá tệp .javis-learn.lock của bộ não, tránh đụng nhau giữa các tiến trình kể cả script sao lưu ngoài; tệp khoá không bao giờ đi theo xuất hay sao lưu. Tên bộ não không biết (không phải brain, thư mục trong brains, đường dẫn thư mục thật, hay mã vùng đã đăng ký) trả lỗi 404 ở mọi API HTTP và mọi cửa nội bộ (Kanban, nhắc việc, vòng lặp, webhook, đội, bot) thay vì âm thầm chạy trong bộ não mặc định; mỗi bộ não tạo hay nhập mới được cấp mã vùng trong sổ; không có sổ Harness thì không đổi gì. Cùng một bộ não có nhiều cách gọi (tên ngắn brain, đường dẫn tuyệt đối, path:...): bộ lọc bot, việc, bản ghi so theo đường dẫn thật chứ không so chuỗi, và bộ não không tồn tại không bị gộp vào mặc định. | đang bật | server/git_brain.py:1359-1426; harness_brain.py; brain_ident.py |
| 30.20 | LỚN | Mã hoá khoá bí mật lưu trên đĩa | API key, token bot, token GitHub trong cài đặt được mã hoá bằng khoá riêng của máy; mất tệp khoá thì phải nhập lại. Có dòng báo lớn lúc khởi động nếu có khoá không giải mã được. Mọi khoá và bí mật của kết nối lưu mã hoá trong kho kết nối; thông tin đăng nhập riêng của dịch vụ nằm ở thư mục connector-home. | đang bật | secrets_store.py; config.py _SECRET_PATHS, secret_paths_hong; mcp_store.py |
| 04.32 | NHỎ | Sao lưu kho nhóm trước khi nâng cấp | Lần đầu bản mới gặp kho nhóm cũ cần thêm cột hay bảng, kho được chép nguyên thành file .pre-0.140.0, .pre-0.154.0, .pre-0.283.0 (bản đã có thì không ghi đè, kho mới tinh không chép). Có công cụ khôi phục khi Javis đã tắt. | đang bật | team_migration.py; team_quality.py |

**Đọc kèm**
- 04.32: sao một bản trước khi đổi khuôn kho

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\kho\`
- `kiem_thu\p01\kho_du_lieu\`
- Riêng phiên nối 1.6g (đóng hai đường L1, L2 của lượt kiểm an toàn thứ năm ở kho khoá), thêm các thư mục bài của lát khác, chỉ để đổi cách gọi theo tên mới, không đổi điều bài đòi: `kiem_thu\p01\nguoi\`, `kiem_thu\p01\rac\`, `kiem_thu\p01\vet\`
- Riêng phiên ngắn sau lượt kiểm an toàn thứ hai (dấu niêm so gốc ở kho khoá và công cụ khôi phục), thêm một tệp bài của lát 1.9, chỉ để gỡ hai tên hàm khỏi danh sách chưa so gốc: `kiem_thu\p01\nguoi\test_lot_moi_luot_hai.py`

**Bốn phiên nối, tên từng tệp** (bản sửa thiết kế số 5; đều nằm trong hai thư mục trên)
- 1.6b, tệp mới: `loi\kho\doi\he_thong\0002_bang_loi.sql`, `loi\kho\doi\bo_nao\0002_bang_loi.sql`, `loi\kho\doi\rieng\0002_che_do.sql`, `loi\kho\doi\khoa\0002_che_do.sql`, `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py`, `kiem_thu\p01\kho_du_lieu\test_kho_thu.py`. Tệp sửa: `loi\kho\noi.py`, `loi\kho\mo.py`, `loi\kho\loi.py`, `kiem_thu\p01\kho_du_lieu\conftest.py`, `test_mo_kho.py`, `test_kho_khoa.py` (chỉ thêm nhãn)
- 1.6c, tệp sửa: `loi\kho\noi.py`, `loi\kho\mo.py`, `loi\kho\kho_khoa.py`, `loi\kho\loi.py`, `kiem_thu\p01\kho_du_lieu\conftest.py`, `test_mo_kho.py`, `test_kho_khoa.py`
- 1.6d, tệp sửa: `loi\kho\kho_khoa.py`, `loi\kho\quyen_tep.py`, `loi\kho\cau_hinh.py`, `loi\kho\doi_khuon.py`, `loi\kho\loi.py`, `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`, `test_cau_hinh.py`, `test_mo_kho.py`, `conftest.py`
- 1.6e (bản sửa thiết kế số 6 thu hẹp), tệp sửa: `loi\kho\chia.py`, `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`; và, chỉ để bỏ chìa giả của bài: `test_khoa_loi.py`, `conftest.py`
- 1.6f (bản sửa thiết kế số 6), tệp mới: `loi\kho\khoa_loi.py`, `kiem_thu\p01\kho_du_lieu\test_khoa_loi.py`. Tệp sửa: `loi\kho\mo.py` (lối mở riêng cho khoá của lõi), `loi\kho\chia.py` (dấu ở phần đọc, ghi tệp chìa; hôm nay tệp này chưa có tên tắt), `loi\kho\kho_khoa.py`, `loi\kho\noi.py` nếu cần, `kiem_thu\p01\kho_du_lieu\test_mo_kho.py`, `test_kho_thu.py`, `test_kho_khoa.py`
- Cả bốn phiên không đụng: `loi\kho\rac.py`, bốn tệp `0001_khoi_dau.sql`. Ba phiên đầu không đụng `loi\kho\chia.py`
- Chỉ đọc thêm: `loi\vet\so.py`, `loi\nguoi\bang.py`, `kiem_thu\p01\rac\`, `kiem_thu\p01\vet\`, `kiem_thu\p01\nguoi\`

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, hàng 30.20

**Code cũ để tham khảo**
- `server/config.py:622-745`: đọc, ghi tệp nguyên vẹn, có bản dự phòng
- `server/secrets_store.py:17-95`: mã hoá, chỉ lấy ý của `encrypt_required` (dòng 80)

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.8: Tệp cấu hình hỏng: dùng bản gần nhất, không về trống, không mở quyền.
- T1.16: Mở bất kỳ kho nào mà không đưa ra người đang dùng: không mở được.
- T1.36: Kho khoá, tệp chìa, `khoa_tai_may` và thư mục dữ liệu: quyền tệp cho thêm bất kỳ ai ngoài tài khoản chạy lõi, SYSTEM và nhóm quản trị (ví dụ Everyone, Users, Authenticated Users, một tài khoản lạ) thì lõi không mở kho, báo anh. Chìa giữ bằng DPAPI của đúng tài khoản đó, không nằm cạnh dữ liệu ở dạng đọc được. Chép `khoa.sqlite` sang chỗ khác mà không có chìa: không giải được khoá nào (219).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.6`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa làm sao lưu (Phần 13).
- Bốn phiên nối (bản sửa thiết kế số 5) không làm: bỏ phần tự tạo bảng trong `rac.py`, `loi\vet\so.py`, `loi\nguoi\bang.py` (việc của 1.7c, 1.8d, 1.9b); luật kho hệ thống chỉ cấp chu mở (1.7c); bước cài đặt tạo gốc dữ liệu và thư mục chìa (lát 1.10); nối khoá của lõi vào Sổ người, Sổ vết (lát 1.10); màn hình làm chìa mới khi mất chìa.
- Không đọc dữ liệu thật của Javis cũ.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.5 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
