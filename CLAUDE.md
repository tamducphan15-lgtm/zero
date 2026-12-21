# Zero

Trợ lý AI riêng của anh Tâm, thay Javis cũ. Kế hoạch đã duyệt ngày 14/12/2026 (câu 199).

**Thứ tự căn cứ**: Nguyên lý Agent Harness 1.0 (`goc/nguyen-ly-ban-goc.md`), rồi câu trả lời của anh (`goc/phong-van.md`, câu sau sửa câu trước), rồi thiết kế và kế hoạch, rồi code.

## Một phiên, một phiếu

- Mỗi phiên làm đúng một phiếu trong `phieu/`, tên `phieu-<phần>-<lát>-<tên>.md`. Không tự mở việc khác, không nhận thêm việc giữa chừng.
- Đọc theo thứ tự: phiếu, rồi `goc/goc-ky-thuat.md`, rồi bàn giao của lát trước. Chỉ đọc và chỉ đụng tệp mà mục 7 của phiếu cho.
- `goc/` là bản gốc đã khoá, có vân tay ở `goc/van-tay.txt`. Không sửa. `bo_bai/`, `dung/van_tay_duyet.txt` và `dung/hoan.tsv` cũng không sửa. Chỉ phiên điều phối đổi, khi anh trả lời một câu mới.
- Gặp điều kế hoạch không nói tới, cần đổi hợp đồng, cần tệp ngoài phạm vi, hay cần quyết về tính năng: dừng, ghi vào bàn giao. Không tự quyết, không hỏi thẳng anh; phiên điều phối hỏi.
- Không sửa `D:\Javis`, không dùng cổng 7777, không gửi tin thật, không đọc bộ não thật, không đọc hay in mật khẩu, khoá, mã đăng nhập.
- Chỉ tắt chương trình do chính phiên này mở.

## Lệnh kiểm

- Viết bài nhanh trước, chạy cho thấy nó đỏ, rồi mới viết code. Mỗi bài mang nhãn `@bai(...)`. Không sửa bài cho dễ.
- `uv run dung\kiem.py ghi`: tầng ghi, dưới 60 giây. Móc pre-commit tự chạy lệnh này ở mỗi lần ghi vào git; không dùng `--no-verify`. Nó chỉ chạy bài của bộ gác, của lệnh kiểm và các thư mục bài trong mục 7 của phiếu đang làm; cả bộ thì chạy ở tầng lat.
- `uv run dung\kiem.py lat <mã lát>`: tầng cuối lát, trần 10 phút. Phải xanh trước khi báo lát xong.
- Bộ gác chạy trong cả hai tầng: vân tay `goc/`, khuôn phiếu, câu trích, phạm vi tệp, nhãn bài của lát. Xem riêng: `uv run dung\gac.py ghi`, `uv run dung\gac.py lat <mã lát>`.
- Tệp hoãn `dung\hoan.tsv`: lát, câu, mã, bài mà điều phối ghi ở đó thì chưa đòi bài, chưa đòi nhãn; bảng phủ đếm thành "mục hoãn", `kiem.py lat` in ra. Cần hoãn gì thì ghi vào bàn giao, không tự thêm dòng.
- Không tầng nào gọi model. Đỏ thì sửa ngay, không làm việc khác. Quá giờ cũng là đỏ.
- Lời ghi vào git: `<mã lát>: <đã làm gì>`.

## Khi nào dừng

- Móc ở `.claude/settings.json` đo mức đầy của phiên sau mỗi lần gọi công cụ.
- Tới 60%: bị nhắc. Ghi bàn giao vào `phieu/ban-giao-<phần>-<lát>.md` theo mục 11 của phiếu, rồi dừng.
- Tới 70%: mọi công cụ bị khoá, chỉ còn ghi được tệp bàn giao.
- Phiên không được nén. Định nén là bị chặn và lát tính là hỏng; phiên mới làm lại từ bàn giao gần nhất.
- Móc không đọc được mức đầy thì đếm số lần gọi công cụ, trần 30.
- Bàn giao ghi: đã làm gì kèm tệp, bài xanh và lệnh chạy lại, chưa làm gì, còn nghi gì, bước kế tiếp, số lần gọi công cụ và mức đầy.
- Không có bằng chứng chạy được thì không viết chữ "xong".

Chữ cho anh đọc: tiếng Việt có dấu, câu ngắn, không dùng gạch dài.
