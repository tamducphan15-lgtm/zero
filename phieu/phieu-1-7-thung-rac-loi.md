---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.7: Thùng rác lõi

Phần 1, lát 7 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 19/12/2026** (bản sửa thiết kế số 5; câu 234, 244): trích thêm hai câu đó, bước 3 đọc theo chúng; thêm bước 6 cho phiên nối 1.7c; mục 7 thêm hai tệp được đụng và kê tên tệp của phiên nối.

## 1. Mục tiêu

Câu 72: "vào thùng rác 30 ngày, ai xoá đồ của mình thì lấy lại được". Lát này lo phần: thùng rác lõi.

## 2. Kết quả phải có

- Hàm `bo_vao_rac`, `lay_lai`, `liet_ke_rac`, `don_rac` cho hội thoại, tệp, ghi chú, bộ não.
- Không chỗ nào khác trong code được xoá thẳng dữ liệu của người.

## 3. Làm cụ thể

1. Mỗi món giữ: loại, chỗ cũ, người tạo, người xoá, giờ xoá, hạn 30 ngày.
2. Tệp chuyển sang `thung_rac\<bo_nao>\<ma>\`, kiểm dung lượng và số tệp rồi mới bỏ bản cũ. Bản ghi trong sổ thì đánh dấu, không xoá.
3. Người xoá lấy lại được của mình. Quản lý và anh thấy hết thùng rác của bộ não.
4. `don_rac` xoá món quá hạn, ghi một dòng vết mỗi món.
5. Bài quét: ngoài `loi\kho\`, không tệp nào gọi `unlink`, `rmtree`, `os.remove`, `DELETE FROM` lên dữ liệu người.
6. Phiên nối 1.7c (bản sửa thiết kế số 5, chi tiết ở `sua-thiet-ke-5-chi-tiet.md`; điểm L5 và L4 của báo cáo kiểm an toàn `kiem-an-toan-1-6-toi-1-9.md`), chạy sau ba phiên nối 1.6b, 1.6c, 1.6d. Bước 3 đọc theo câu 234 và 244: người đã xoá, người tạo ra món, Quản lý của đúng bộ não và anh lấy lại được chat, tệp, ghi chú; cả một bộ não thì chỉ anh lấy lại. Viết bài trước theo đúng ca người kiểm đã chạy, cho thấy đỏ, rồi làm đúng các việc sau:
   - Bỏ phần tự tạo bảng `rac` trong `rac.py`: bảng nay do bước đổi khuôn 0002 tạo. Một bài mới giữ rằng `rac.py` không còn lệnh tạo bảng. Dùng `NoiDuLieu.thung_rac` thay cho đường tự tính.
   - Sàn ở tầng kho cho `bo_vao_rac`: chỉ bỏ được món của đúng bộ não mình đang ở, trừ người có cấp chu; món loại bo_nao chỉ ngữ cảnh cấp chu bỏ được; cấp khach không bỏ được món nào.
   - Dòng `rac` đọc lại từ sổ không được tin: mã món phải đúng khuôn, `bo_nao` của dòng phải đúng khuôn và bằng bộ não của sổ đang mở (với sổ hệ thống thì bằng `cho_cu`); nền để xoá tính từ gốc dữ liệu cộng mã đã kiểm. Bài: một dòng `rac` ghi tay có `bo_nao` là hai chấm thì `don_rac` từ chối và không xoá gì ngoài thùng rác.
   - Lấy lại và liệt kê món loại bo_nao (câu 244): chỉ ngữ cảnh cấp chu. Bài của phiên 1.7b cho Quản lý của chính bộ não đó lấy lại được thì đổi theo, mang nhãn câu 244 (bài T1.23), kê vào bàn giao.
   - Thư mục `tep\` hay `thung_rac\<bo_nao>\` của một bộ não là lối nối, lối tắt thì mọi hàm của thùng rác từ chối, không gỡ lối nối rồi làm tiếp. Bài: `tep\` của một bộ não là lối nối trỏ sang thư mục khác thì `bo_vao_rac` từ chối và không chuyển tệp nào.
   - `loi\kho\mo.py`, đúng một luật: hàm mở kho hệ thống chỉ nhận ngữ cảnh cấp chu. Không sửa gì khác ở tệp đó.
   - Thêm bài còn thiếu của câu 234: người cấp Chỉ hỏi mà chính là người xoá, hay chính là người tạo, thì thấy và lấy lại được món đó.
   - Dọn một món có tệp chỉ đọc trên Windows: gỡ cờ chỉ đọc của tệp nằm trong thùng rác rồi xoá, không đụng tệp nào ngoài thư mục của món.
   - Không thêm loại món.
   - Lệnh: `uv run dung\kiem.py lat 1.7`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-7c.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.

## 4. Câu trả lời của anh áp dụng

> 72. [Đã sửa hoặc làm rõ ở câu 234] **Xoá chat, tệp, ghi chú** (14/12): vào thùng rác 30 ngày, ai xoá đồ của mình thì lấy lại được, Quản lý thấy thùng rác của bộ não.

> 85. **Thành viên xoá đồ do mình tạo** (14/12): xoá luôn, vào thùng rác 30 ngày. Đồ người khác thì Quản lý duyệt.

> 234. [Đã sửa hoặc làm rõ ở câu 244] Thùng rác 30 ngày, ai lấy lại được một món (làm rõ câu 72): người đã xoá và người tạo ra món đó lấy lại được; Quản lý của bộ não và Chủ lấy lại được mọi món của bộ não.

> 244. Lấy lại cả một bộ não đã xoá (làm rõ câu 234): chỉ Chủ. Quản lý vẫn lấy lại được chat, tệp, ghi chú trong bộ não mình.

## 5. Đoạn Nguyên lý áp dụng

**P8**

> ## P8. Tất định ở nơi có thể, thiết kế cho thất bại
> Phát biểu. Phần nào của quy trình có thể viết thành quy tắc, code, hoặc biểu mẫu thì không giao cho model phán đoán. Phần nào giao cho model thì phải giả định nó có thể sai, và có đường phát hiện, giới hạn, phục hồi.
> Vì sao. Model mang tính xác suất (F21), sai số tích lũy theo số bước (F15), dùng công cụ sai (F18), mắc kẹt trong vòng lặp (F19). Mỗi bước model bị thay bằng một bước tất định là một nguồn lỗi bị loại bỏ.
> Hệ quả thiết kế.
> - Kiểm tra dữ liệu đầu vào và đầu ra theo lược đồ (schema).
> - Giới hạn ngân sách: số bước, số lần thử lại, thời gian, chi phí.
> - Phát hiện vòng lặp (cùng hành động, cùng lỗi lặp lại) và buộc đổi chiến lược hoặc dừng.
> - Điểm lưu (checkpoint) và khả năng quay lui.
> - Công cụ có thao tác an toàn mặc định (idempotent, có chế độ chạy thử).
> - Quy trình cố định thì dùng luồng công việc định sẵn (workflow); chỉ dùng vòng lặp tự do (agent) cho phần thật sự cần linh hoạt [7].

**C5.8**

> 8. An toàn mặc định. Công cụ ghi nên idempotent (gọi hai lần không gây hậu quả gấp đôi), có chế độ chạy thử (dry-run) cho thao tác lớn, có giới hạn khối lượng (không xóa quá N bản ghi một lần).

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\kho\rac.py`
- `kiem_thu\p01\rac\`
- Riêng phiên ngắn sau lượt kiểm an toàn thứ hai (thùng rác so gốc khi kiểm dấu, `don_rac` chỉ nhận Sổ vết thật), thêm một tệp bài của lát 1.9, chỉ để gỡ tên khỏi danh sách chưa so gốc: `kiem_thu\p01\nguoi\test_lot_moi_luot_hai.py`
- Riêng phiên nối 1.7c (bản sửa thiết kế số 5), thêm đúng hai tệp, sửa vừa đủ: `loi\kho\mo.py`, `kiem_thu\p01\kho_du_lieu\test_mo_kho.py`

**Phiên nối 1.7c, tên từng tệp trong phạm vi cũ** (bản sửa thiết kế số 5)
- Tệp sửa: `loi\kho\rac.py`
- Bài: `kiem_thu\p01\rac\test_thung_rac.py`, `kiem_thu\p01\rac\conftest.py`
- Chỉ đọc thêm: `loi\kho\noi.py`, `loi\kho\doi\he_thong\0002_bang_loi.sql`, `loi\kho\doi\bo_nao\0002_bang_loi.sql`, `kiem_thu\p01\vet\`, `kiem_thu\p01\nguoi\`

**Được đọc**
- `loi\hop_dong\`
- `loi\kho\` (đọc)

**Code cũ để tham khảo**
- `server/main.py:10393-10432`: chuyển bộ não vào thùng rác, có thử lại trên Windows
- `server/purge.py:59-80`: chặn xoá ra ngoài thư mục

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.23: Xoá hội thoại, tệp, ghi chú: vào thùng rác; người xoá lấy lại được trong 30 ngày; Quản lý thấy cả thùng rác của bộ não; hết hạn thì máy xoá.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.7`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa có màn hình (Phần 10).
- Phiên nối 1.7c (bản sửa thiết kế số 5) không làm: tin nhắn con của hội thoại tới hạn và hội thoại ở ngăn riêng; thùng rác riêng của một bộ não đã vào rác; soát tệp mồ côi sau khi máy tắt giữa chừng; đặt lịch gọi `don_rac`. Các việc này đã ghi cho lát nhận ở `danh-sach-lat.md`.
- Không quyết ai được xoá: đó là Cửa quyền, Phần 2.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.6 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
