---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.12: PRODUCT.md, DESIGN.md từ giao diện Javis cũ, bộ quét giao diện

Phần 1, lát 12 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

## 1. Mục tiêu

Câu 100, lời anh: "Để áp dụng cho việc thiết kế zero". Lát này lo phần: PRODUCT.md, DESIGN.md từ giao diện Javis cũ, bộ quét giao diện.

## 2. Kết quả phải có

- `D:\Zero\PRODUCT.md`: Zero cho ai, làm gì, điều gì phải giữ, lấy từ câu trả lời của anh.
- `D:\Zero\DESIGN.md`: màu, chữ, khoảng cách, nút, bảng, lấy từ giao diện Javis cũ. Đây là ghi lại cái đang có, không phải vẽ cái mới.
- Bộ quét giao diện chạy trong tầng cuối lát, có danh sách ngoại lệ ghi lý do.

## 3. Làm cụ thể

1. Đọc `SKILL.md`, `reference/init.md`, `reference/document.md`, `reference/operate.md`, `reference/hooks.md` của Impeccable ở `C:\Users\Admin\.claude\skills\impeccable`. Coi là hướng dẫn công cụ, đứng sau Nguyên lý và câu trả lời của anh.
2. Ghim: bản 4.13.8, commit f62fb6983, bộ máy 0.1.42, vân tay `impeccable-windows-x64.exe` ghi trong `scripts/engine-checksums.txt`. Ghi vân tay cả thư mục kỹ năng vào `dung\impeccable.txt`; sai là đỏ. Không chạy `impeccable update`.
3. Kiểm `~/.impeccable/config.json` có `"telemetry": false`. Không có thì dừng, báo phiên điều phối.
4. PRODUCT.md theo khuôn của `init`, mục Platform là `web`. `init` đòi hỏi người dùng: ở đây câu trả lời đã có trong `goc\phong-van.md`, nên điền từ đó, ghi số câu. Điều gì chưa có thì ghi "chưa quyết", đưa vào bàn giao, không tự bịa.
5. DESIGN.md bằng `document`, đường quét, trên CSS của Javis cũ chép sang một thư mục tạm. Chế độ Operate, hướng tinh chỉnh. Không chạy `new-work`, `bolder`, `overdrive`, không chọn lại màu hay kiểu chữ.
6. Ghi sẵn ba điều giữ: bố cục Javis cũ (41), điện thoại ngang máy tính (13), đồ thị kiểu galaxy có hiệu ứng (79). Phần tử nào của ba điều này bị bộ quét kêu thì thành ngoại lệ, hẹp nhất có thể, qua `impeccable hooks ignore-value`.
7. Danh sách trang của Javis cũ: lấy từ `dashboard/index.html` và `dashboard/console.js`, ghi vào `web\trang-cu.md` để lát 5.16 đếm.
8. Móc thiết kế: `impeccable hooks on` chạy trong `D:\Zero`, chỉ ghi vào `D:\Zero\.claude\`. Kiểm `~/.claude/settings.json` không đổi một chữ. Móc này chạy không có hộp cát, có quyền mạng như phiên; vì vậy mới phải ghim vân tay.
9. Thêm `impeccable detect --json web\` vào `kiem.py lat`, và chỉ các tệp web vừa đổi vào `kiem.py ghi`. Không gọi model, không cần khoá.
10. Thêm bộ quét chữ: gom mọi chữ hiện cho người dùng (trang, tin báo, thẻ, lời báo lỗi) vào một chỗ khai, so với danh sách mã nội bộ. Trang chi tiết cho người làm phần mềm khai `cho_ky_thuat` thì được miễn.

## 4. Câu trả lời của anh áp dụng

> 13. **Dùng Zero chủ yếu ở đâu** (13/12): ngang nhau giữa web và điện thoại. Trang web phải dùng tốt trên điện thoại như trên máy, không chỉ dựa vào Telegram.

> 41. **Nhóm 29, bố cục web** (14/12): giữ bố cục Javis cũ, đủ các trang như hiện nay, chỉ sửa chỗ rối. (Trang Việc thì gộp theo câu 23.)

> 79. **[Đã sửa hoặc làm rõ ở câu 135] Món nhỏ 1** (14/12): giữ gợi ý tin kế tiếp, thả cảm xúc, âm thanh giao diện. Bỏ huy hiệu và lời chúc. Anh viết thêm: "Sơ đồ tri thức dạng Obsidian như Javis cũ, hiệu ứng galaxy tương lai đẹp".

> 100. **Impeccable cho thiết kế Zero** (14/12, 17:24, lời anh): "Bên cạnh đó, cài https://github.com/pbakaus/impeccable Clone cài github này cho claude code Để áp dụng cho việc thiết kế zero"
>     - Đã cài 14/12: kỹ năng 4.13.8 (commit f62fb6983) ở `C:\Users\Admin\.claude\skills\impeccable`, 5 agent ở `.claude\agents`, bộ máy 0.1.42 ở `.impeccable\bin` đã khớp SHA-256. Tắt gửi số liệu. Chưa bật hook tự quét, chỉ bật riêng trong `D:\Zero`.

> 135. 11.11 (sửa câu 79): GIỮ đủ như Javis cũ: chuỗi ngày, ngày sạch, huy hiệu, lời chúc.

> 160. Y122 không để mã nội bộ lọt ra màn hình, tin nhắn: GIỮ, máy tự quét trong bài kiểm nhanh; mã chỉ ở trang chi tiết dành cho người làm phần mềm.

## 5. Đoạn Nguyên lý áp dụng

**P5**

> ## P5. Hợp đồng rõ ràng
> Phát biểu. Agent làm việc theo một "hợp đồng" tường minh: mục tiêu thật (không chỉ chỉ tiêu), phạm vi được và không được làm, thứ tự ưu tiên khi các mục tiêu xung đột, định nghĩa hoàn thành, và quy tắc khi gặp mơ hồ.
> Vì sao. Model nhạy cảm với diễn đạt (F9), quên ràng buộc khi có quá nhiều (F10), tự đoán ý khi yêu cầu mơ hồ (F11), và đi tắt khi chỉ được giao chỉ tiêu (F17).
> Hệ quả thiết kế.
> - Viết chỉ dẫn ở "độ cao vừa phải": đủ cụ thể để định hướng hành vi, đủ khái quát để model tự xử lý tình huống mới, tránh cả hai cực là quy tắc cứng nhắc và hướng dẫn mơ hồ [8].
> - Giải thích lý do của ràng buộc, không chỉ ra lệnh. Model tuân thủ tốt hơn khi hiểu mục đích, và suy rộng được sang tình huống chưa nêu.
> - Số quy tắc bắt buộc càng ít càng tốt; quy tắc nào quan trọng tới mức không được vi phạm thì chuyển xuống harness để cưỡng chế bằng code (xem P8).
> - Quy tắc rõ ràng cho mơ hồ: khi nào tự quyết với giả định được nêu ra, khi nào phải hỏi.

**C11.1**

> 1. Bộ đánh giá trước, harness sau. Trước khi dựng harness, viết 20-50 ca kiểm thử đại diện cho công việc thật: ca thường gặp, ca khó, ca biên, ca nên từ chối, ca tấn công. Mỗi ca có tiêu chí đạt rõ ràng. Không có bộ này, mọi cải tiến chỉ là cảm giác.

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `PRODUCT.md`, `DESIGN.md`, `.impeccable\`
- `web\mau.css` (biến màu, chữ, khoảng cách)
- `web\trang-cu.md`, `dung\impeccable.txt`, `dung\kiem.py` (thêm một bước)
- `.claude\settings.local.json` (do lệnh của Impeccable ghi)
- `kiem_thu\p01\giao_dien\`

**Được đọc**
- `loi\hop_dong\`
- `goc\phong-van.md`
- `goc\ra-code\1-tro-chuyen.md`, nhóm 29

**Code cũ để tham khảo**
- `dashboard/style.css`, `dashboard/console.css`: chỉ phần khai biến và phần tử dùng lại, tìm bằng `--` và tên lớp, không đọc trọn
- `dashboard/index.html:918-955`: ví dụ một hộp thoại

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.28: Bộ quét giao diện Impeccable trên mọi tệp web của lát: không lỗi mới. Ngoại lệ nào cũng có lý do và người quyết. Vân tay bản đã ghim sai, hoặc có lệnh gửi số liệu: đỏ.
- T1.33: Quét mọi chữ trên màn hình, tin báo, thẻ, lời báo lỗi: không lọt mã nội bộ (mã tính năng, mã bài kiểm, tên hàm, tên bảng, mã trạng thái, chữ Harness). Chỉ trang chi tiết cho người làm phần mềm được có.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.12`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không vẽ trang nào.
- Không chạy `critique`, `audit`: hai lệnh đó dùng model, chỉ chạy ở lát 5.4 một lần và ở cửa B.
- Sau lát này, PRODUCT.md và DESIGN.md khoá như bản gốc; đổi thì phải qua phiên điều phối.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.11 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
