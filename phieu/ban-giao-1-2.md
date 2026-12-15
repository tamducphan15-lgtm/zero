---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao lát 1.2: Bộ gác chống lệch

Tầng ghi xanh, `kiem.py lat 1.2` xanh. Móc mức đầy mới thử bằng phiên giả, chưa thử với Claude Code thật. Có 8 điều cần điều phối quyết, ở mục "Còn nghi ngờ".

## Đã làm, kèm tệp
- `dung\gac.py`: bộ gác. Tầng ghi: vân tay từng tệp `goc\` so với `goc\van-tay.txt` (sai, thừa, thiếu một tệp là đỏ); phiếu đủ 11 mục đúng tên; đoạn trích phải là những dòng liền nhau, đủ dòng, của tệp gốc; trích câu có dấu "Đã sửa" thì phải có câu sửa nó; mục 6 đủ dòng của mọi mã LỚN và NHỎ; "mục N" trỏ tới mục có thật; phạm vi tệp. Tầng lat: thêm bảng phủ của lát 1.1, và mỗi câu, mỗi mã Nguyên lý của lát phải có bài của lát mang nhãn, mỗi mã LỚN có phép thử riêng. Xem riêng: `uv run dung\gac.py ghi`, `uv run dung\gac.py lat 1.2`.
- `dung\muc_day.py` và `.claude\settings.json`: móc `PostToolUse` đếm và nhắc ở 60%; móc `PreToolUse` có `onFailure: block`, tới 70% chặn mọi công cụ trừ Write, Edit vào `phieu\ban-giao-N-M.md`; móc `PreCompact` luôn trả mã 2 và đánh dấu phiên, sau đó phiên cũng bị khoá. Có `DISABLE_AUTO_COMPACT=1`. Đọc không ra mức đầy thì đếm lần gọi công cụ: nhắc từ lần 26, khoá ở lần 30.
- `dung\phieu.py`: `uv run dung\phieu.py 2.1`. Phiếu đã có thì chép lại mục 4 và mục 5 từ bản gốc, giữ nguyên mục điều phối viết. Chưa có thì dựng khung 11 mục từ dòng của lát. Tự kèm câu N. Sinh xong chạy bộ gác của phiếu, đỏ thì không ghi. `--xem` chỉ in.
- `CLAUDE.md`: 35 dòng cho phiên con.
- `kiem_thu\p01\gac\`: `conftest.py` (kho mẫu nhỏ có git), `test_gac.py` (T1.10, T1.11, T1.12, T1.14), `test_muc_day.py` (T1.13).
- Không sửa `dung\kiem.py`, `dung\phu.py`: chỉ gọi lại hàm của chúng. Bộ gác nối vào hai tầng qua bài `test_kho_that_qua_bo_gac`, bài này chạy bộ gác trên chính kho thật.

## Bài xanh, bài đỏ, lệnh chạy lại
- Viết bài trước. Lần chạy đầu đỏ: `ImportError`, chưa có `dung.gac`, `dung.muc_day`.
- `uv run dung\kiem.py ghi`: 47 bài xanh, khoảng 11 giây (trần 60). 26 bài mới: T1.10 có 4, T1.11 có 9, T1.12 có 2, T1.13 có 8, T1.14 có 3.
- `uv run dung\kiem.py lat 1.2`: xanh, khoảng 11 giây. Bảng phủ: 13 mục đã tới, 0 chỗ đỏ.
- T1.10 thử thật trên một bản chép của kho ở thư mục tạm, không đụng `goc\` thật: ghi rỗng thì qua (47 xanh); đổi một chữ trong `goc\phong-van.md` rồi `git commit` thì bị từ chối, báo "vân tay: goc/phong-van.md: khác bản đã ghi vân tay". Bản chép đã xoá.
- T1.12 thử thật: tạo `dung\x_thu_pham_vi.py` trong kho thật, `gac.py lat 1.2` đỏ đúng tệp đó; xoá đi thì xanh.
- T1.13 chạy đúng dòng lệnh trong `settings.json` bằng `python.exe` của máy, cửa sổ 365.000: 50% không nhắc không khoá; 60% nhắc, chưa khoá; 70% Bash mã 2, ghi bàn giao mã 0; nén mã 2.
- `phieu.py` sinh lại 13 trên 15 phiếu Phần 1 không đổi một chữ. Hai phiếu còn lại là chỗ lệch thật, xem điều 2.

## Chưa làm
- Chưa thử móc với Claude Code thật và model giả. Muốn làm như phiếu 0.1 thì phải đọc `thu\0-1\`, ngoài danh sách được đọc.
- Dòng danh mục chỉ so được mã, cỡ, tên. Xem điều 4.
- Phiếu mới do `phieu.py` dựng: mục 1, 2, 3, 7, 8, 9 và ô mô tả của dòng danh mục để trống cho điều phối viết.

## Còn nghi ngờ, hợp đồng muốn đổi
1. **`phieu\dang-lam.md` chưa có.** Em đặt khuôn: tệp chỉ cần nêu tên tệp phiếu, ví dụ `phieu-1-3-hop-dong-m1-toi-m4.md`. Có tệp thì tầng ghi so mọi tệp đã sửa, đã add, tệp mới với mục 7 của phiếu đó; tệp bàn giao của đúng lát luôn được ghi. Không có tệp thì tầng ghi không xét phạm vi, để điều phối còn ghi được sổ và bản gốc. Tầng lat luôn xét theo mã lát, tính cả mọi lần ghi có lời bắt đầu bằng `1.2:`. Điều phối cần ghi tệp này khi mở lát, và ghi nó vào git trước khi phiên con bắt đầu. Phiên con sửa tệp này là đỏ.
2. **Phiếu 1.9 và 1.10 đang trích bản cũ.** Câu 3 và câu 4 trong hai phiếu thiếu dấu "[Đã sửa hoặc làm rõ ở câu 220]" mà bản gốc đã thêm. Sửa bằng `uv run dung\phieu.py 1.9` và `uv run dung\phieu.py 1.10`: em đã chạy thử không ghi, chỉ đổi đúng 3 dòng đó, bộ gác xanh. Em không ghi vì hai phiếu nằm ngoài phạm vi.
3. **Phiếu của lát chưa tới chỉ báo, chưa đỏ.** Nếu xét mọi phiếu thì tầng ghi đỏ ngay vì điều 2, em không ghi được code. Em theo cách "chưa tới" điều phối đã duyệt ở lát 1.1: phiếu tới lát hiện tại thì đỏ, phiếu của lát sau in dòng "CHƯA TỚI, sẽ đỏ khi mở lát". Muốn xét hết thì sửa hàm `_phieu_theo_lat`.
4. **Bảng danh mục chi tiết không có trong `goc\`.** Dòng ở mục 6 có sáu ô, nhưng `goc\` chỉ có mã và tên trong hai bảng phủ. Bộ gác so được: đủ mã, đúng cỡ, đúng tên, không thừa mã. Ô mô tả, trạng thái, nơi trong code chưa so được. Cần quyết: chép các bảng danh mục vào `goc\`, hay nhận mức này.
5. **Cửa sổ của model.** Em đặt 365.000 token, suy từ kế hoạch mục 4 (nén ở quanh 365 nghìn, mốc 60% là 220 nghìn). Đổi ở `ZERO_CUA_SO` trong `.claude\settings.json`. "Lấy thêm 3%" em hiểu là cộng 3 điểm phần trăm.
6. **Rủi ro của móc.** Khuôn `command`, `args`, `onFailure` chép theo `goc-ky-thuat.md` mục 3. Nếu Claude Code không nhận khuôn này, hay không thấy `python.exe`, thì `onFailure: block` chặn mọi công cụ của phiên mở trong `D:\Zero`. Nên mở một phiên thử ngắn trước lát 1.3. Móc áp cho mọi phiên mở trong `D:\Zero`, kể cả phiên điều phối. Nén tay cũng bị chặn. Sổ đếm nằm ở thư mục tạm của Windows, `zero_muc_day`.
7. **Cách hiểu T1.14.** Mỗi câu và mỗi mã Nguyên lý ghi ở dòng của lát phải có ít nhất một bài của chính lát mang nhãn; ô ghi "chung của phần" thì không xét. "Phép thử riêng" của mã LỚN: có một bài mà trong các mã LỚN của lát nó chỉ mang đúng mã đó. Hệ quả: lát nào có câu chỉ gắn bài nặng (như câu 105) vẫn phải gắn nhãn câu đó vào một bài nhanh.
8. **Đã đọc ngoài danh sách.** Để viết bộ đọc, em xem khuôn của `goc\phong-van.md`, `goc\nguyen-ly-ban-goc.md`, `goc\danh-sach-lat.md`, bốn bảng phủ, đầu `goc\tinh-nang-javis-cu.md`, và mục 5, 6 của vài phiếu Phần 1. Không đọc `thu\0-1\`.
- Gạch nối (U+2013) cũng được đổi thành gạch ngắn như gạch dài, vì phiếu 1.1 trích "20-50" từ "20–50" của bản gốc.
- Đường dẫn móc trong `settings.json` là `D:\Zero\dung\muc_day.py`, đường cố định. Chép kho sang chỗ khác thì móc vẫn gọi tệp ở `D:\Zero`.
- Cỡ lát: code 738 dòng (kế hoạch 600), bài 553 dòng (kế hoạch 400). Không tệp nào quá 600 dòng.

## Bước kế tiếp
- Điều phối quyết điều 1 tới 6. Sinh lại phiếu 1.9, 1.10. Ghi `phieu\dang-lam.md` cho lát 1.3.
- Mở một phiên thử trong `D:\Zero` để xem ba móc chạy thật, rồi mới mở lát 1.3.

## Số lần gọi công cụ và mức đầy lúc dừng
Khoảng 37 lần gọi công cụ. Mức đầy ước khoảng 55%, chưa tới mốc 60%. Phiên này mở ngoài `D:\Zero` nên móc chưa đo.
