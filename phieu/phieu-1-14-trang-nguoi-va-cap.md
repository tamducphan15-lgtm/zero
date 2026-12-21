---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.14: Trang Người và cấp

Phần 1, lát 14 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219, 220; chưa có ngăn thì nút mời và đặt cấp cho người khác anh bị khoá.

**Đổi ngày 21/12/2026** (đường chạy nhanh, câu 262 tới 285; điều phối ghi):
- Câu 266 THAY bước 6 cho bản dùng thử: khi chưa có ngăn riêng, anh, chị Nhi, anh Cường dùng Zero, mỗi người một bộ não như Javis; anh BẬT bằng một CÔNG TẮC TẠI MÁY (chỉ ở cổng tại máy có dấu tại máy, chỉ Chủ). Công tắc tắt thì giữ hành vi bước 6 (nút Mời và đặt cấp hiện khoá kèm dòng giải thích, gọi thẳng đường máy chủ cũng bị từ chối). Công tắc bật thì Chủ mời được người, đặt cấp được. Bật hay tắt công tắc ghi một dòng vết. Chưa có nhân viên khác, chưa có chatbot trả lời khách.
- Lệnh của Impeccable: CHỈ `impeccable detect` (qua bước quét của `kiem.py`). CẤM `impeccable hooks on`, `impeccable context`, `impeccable update` và mọi lệnh khác của nó. Các bước `shape`, `clarify`, `harden`, `polish`: đọc tệp hướng dẫn trong thư mục kỹ năng rồi tự làm theo. Đầu và cuối phiên so vân tay `C:\Users\Admin\.claude\settings.json`; lệch thì dừng, báo điều phối, không tự sửa tệp đó.
- Thứ thuần an toàn mà tốn công thì thành dòng hoãn (`cau_cho_phep` 262), ghi ở lần ghi git riêng chỉ có `dung\hoan.tsv`, lời ghi `Hoan: `.

## 1. Mục tiêu

Câu 6: "Chọn cấp là xong, cần thì bật tắt thêm từng quyền cho một người". Lát này lo phần: trang Người và cấp.

## 2. Kết quả phải có

- Nút Người này nghỉ: khoá ngay, hẹn xoá phần riêng sau 90 ngày, mở lại được trước hạn.
- Trang Người và cấp: danh sách người, cấp ở từng bộ não, quyền bật tắt thêm, cửa vào đã nối.
- Đường máy chủ cho các việc đó, chỉ anh gọi được.

## 3. Làm cụ thể

1. Mời: nhập tên, chọn bộ não, chọn cấp, nhận một đường dẫn dùng một lần, hết hạn sau 24 giờ.
2. Đổi cấp có hiệu lực ngay ở yêu cầu kế tiếp và ghi vết trước khi đổi.
3. Bốn điều không bật được cho ai khác anh: máy của anh, tiền và xoá hẳn không thẻ, mời người, đọc bộ não khác.
4. Quản lý mở trang này chỉ xem được người trong bộ não của mình.
5. Nghỉ (câu 195): `trang_thai` thành `nghi`, mọi phiên và cửa vào mất quyền ngay, `han_xoa_rieng` cộng 90 ngày. Hàm xoá chạy bằng đồng hồ giả trong bài; trước khi xoá thì chép câu gốc sang trí nhớ chung nào trỏ về chat đó; xoá `rieng\<nguoi>\` và chat riêng, không đụng tệp, việc, ghi chú chung. Một dòng vết ghi ai, ngày nào, không ghi nội dung.
6. Chưa có ngăn (câu 219, 220): nút Mời và đặt cấp cho người khác anh hiện khoá, kèm một dòng "Chưa mời được ai: Zero đang chạy một ngăn, chờ làm xong ngăn riêng cho từng người." Khoá nằm ở hàm của sổ (lát 1.9); trang chỉ hiện, gọi thẳng đường máy chủ cũng bị từ chối. Trên kho thử vẫn tạo được người thử.

**Giao diện, theo Impeccable (câu 100)**
- Chạy `impeccable context` một lần, đọc `PRODUCT.md`, `DESIGN.md`. Chế độ Operate, hướng tinh chỉnh: giữ bố cục Javis cũ, chỉ sửa chỗ rối.
- Trước khi viết: `shape`. Câu hỏi của `shape` trả lời bằng mục 4 của phiếu này; thiếu thì ghi vào bàn giao, không hỏi thẳng anh, không tự quyết.
- Viết code theo `DESIGN.md`, đọc `reference/craft-floor.md` trước khi sửa.
- Sau khi viết: `clarify` (lời tiếng Việt), `harden` (chữ dài, trống, lỗi, dấu tiếng Việt), rồi `polish`.
- Quét: `impeccable detect` trên tệp đã sửa, không lỗi mới. Ngoại lệ phải hẹp và có lý do. Không chạy `critique`, `audit`.

## 4. Câu trả lời của anh áp dụng

> 5. **Ai duyệt việc khó rút lại** (13/12, anh tự viết): "Tôi là người duyệt những quyền mà mỗi người sử dụng có thể có những quyền hạn gì, có xếp cấp trong từng tài khoản telegram được kết nối, hoặc bất cứ kênh nào được kết nối như zalo,.."
>    - Còn mở: khi người đó làm việc khó rút lại nằm trong quyền đã cấp, có phải bấm xác nhận từng lần không.

> 6. **Cách chia cấp quyền** (13/12): 4 cấp có sẵn, chỉnh được: Quản lý bộ não, Thành viên, Chỉ hỏi, Khách. Chọn cấp là xong, cần thì bật tắt thêm từng quyền cho một người. Chi tiết mỗi cấp làm được gì: chưa hỏi.

> 50. **Ai mời người và đặt cấp** (14/12): chỉ anh. Quản lý muốn thêm người thì xin, anh bấm một nút trên Telegram.

> 100. **Impeccable cho thiết kế Zero** (14/12, 17:24, lời anh): "Bên cạnh đó, cài https://github.com/pbakaus/impeccable Clone cài github này cho claude code Để áp dụng cho việc thiết kế zero"
>     - Đã cài 14/12: kỹ năng 4.13.8 (commit f62fb6983) ở `C:\Users\Admin\.claude\skills\impeccable`, 5 agent ở `.claude\agents`, bộ máy 0.1.42 ở `.impeccable\bin` đã khớp SHA-256. Tắt gửi số liệu. Chưa bật hook tự quét, chỉ bật riêng trong `D:\Zero`.

> 195. Người nghỉ: khoá ngay, 90 ngày sau xoá phần riêng (trí nhớ riêng, việc của tôi, chat riêng); tệp, việc, ghi chú chung giữ lại cho bộ não.

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 246. [Đã sửa hoặc làm rõ ở câu 249] Bản thử (kho thử) và các cửa vào (20/12/2026, đổi phần "người thử chỉ vào được qua cổng tại máy" của câu 220 cho riêng kho thử): bản thử mở mọi cửa, người thử vào được bản thử từ Telegram, Zalo, để đợt dùng thử trên dữ liệu thử trong kế hoạch chạy được. Kho thật không đổi: chưa có ngăn thì chỉ nhận Chủ.

> 249. Làm rõ câu 246: trước khi có ngăn riêng (Phần 14), chỉ Chủ dùng bản thử từ Telegram, Zalo, bằng tài khoản thử. Người khác và khách lạ chưa vào được bản thử từ ngoài. Mời người, gắn lối vào trên bản thử vẫn theo luật chung.

## 5. Đoạn Nguyên lý áp dụng

**C6.7**

> 7. Tự chủ có thể điều chỉnh. Cùng một agent có thể chạy ở nhiều chế độ: chỉ đề xuất; làm và xin duyệt từng bước quan trọng; tự làm trong hạn mức. Chế độ là tham số của harness, không phải viết lại agent.

**P7**

> ## P7. Tự chủ tỷ lệ nghịch với rủi ro
> Phát biểu. Mức độ được tự quyết của agent phải được thiết kế theo hai trục: mức độ thiệt hại nếu sai và khả năng đảo ngược. Hành động đọc, nháp, đề xuất có thể tự động hoàn toàn. Hành động không thể đảo ngược hoặc có tác động ra bên ngoài (gửi, thanh toán, xóa, công bố, cam kết với khách hàng) cần con người phê duyệt, cho tới khi có bằng chứng đo lường đủ để nới dần.
> Vì sao. Mọi lỗi trong Chương 2 đều có xác suất khác không. Với hành động đảo ngược được, chi phí lỗi là thời gian sửa; với hành động không đảo ngược được, chi phí lỗi có thể là tiền, uy tín, sức khỏe, pháp lý (F20, F24).
> Hệ quả thiết kế.
> - Phân loại mọi công cụ theo cấp rủi ro (xem C9).
> - Thiết kế điểm phê duyệt sao cho con người phê duyệt nhanh và đúng: trình bày rõ hành động, đối tượng, hậu quả, bằng chứng.
> - Nới quyền theo dữ liệu: chỉ tăng mức tự chủ khi tỷ lệ phê duyệt nguyên trạng cao và ổn định trong một khoảng thời gian đủ dài.

**C4.6**

> 6. Quyền riêng tư. Bộ nhớ về con người (khách hàng, bệnh nhân, nhân viên) chịu các quy định về dữ liệu cá nhân. Xác định rõ cái gì được nhớ, nhớ bao lâu, ai xem được, và người dùng có quyền yêu cầu xóa.

**C8.4**

> 4. Quyền theo người dùng, không theo agent. Khi agent hành động thay mặt một người, quyền của agent không được vượt quá quyền của người đó. Một nhân viên không xem được lương của đồng nghiệp thì agent phục vụ họ cũng không.

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `web\trang\nguoi\`
- `may_chu\duong\nguoi\`
- `kiem_thu\p01\trang_nguoi\`
- Điều phối mở 21/12, sửa vừa đủ, từng tệp: `loi\nguoi\so.py` (công tắc câu 266; hàm nghỉ, mở lại, xoá phần riêng nếu sổ chưa có; chỉ THÊM hàm, sửa hàm có sẵn chỉ ở chỗ khoá "chưa có ngăn" để nó đọc công tắc), `loi\kho\doi\he_thong\` (thêm MỘT tệp đổi khuôn mới nếu cần cột hay bảng; không sửa tệp cũ), `kiem_thu\p01\nguoi\test_loi_dang_nhap.py`, `kiem_thu\p01\nguoi\test_cong_mot_ngan.py` (chỉ thêm tên hàm mới vào bảng tên), `kiem_thu\p01\nguoi\` các tệp bài đang khẳng định khoá "chưa có ngăn" (chỉ đổi cho đúng câu 266, giữ ca công tắc tắt), `kiem_thu\p01\kho_du_lieu\` tệp bài đếm tệp đổi khuôn nếu có, `web\trang\tai-khoan\` (chỉ thêm lối sang trang Người và cấp cho Chủ), `dung\hoan.tsv` (chỉ dòng của lát 1.14)

**Được đọc**
- `loi\hop_dong\`
- `goc\thiet-ke-zero.md` mục 4

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.29: Trang Người và cấp: chỉ anh mời, đặt cấp, bật tắt từng quyền; quyền nằm ngoài phạm vi cấp thì không bật được. Chưa có ngăn: nút mời và đặt cấp cho người khác anh bị khoá, ghi rõ chờ Phần 14 Ngăn riêng (220).
- T1.34: Người nghỉ: khoá ngay ở mọi cửa, việc của họ dừng. Đủ 90 ngày thì trí nhớ riêng, việc của tôi, chat riêng của họ bị xoá; tệp, việc, ghi chú chung còn nguyên. Ngày thứ 89 thì chưa xoá gì, mở lại là đủ. Trí nhớ chung nào trỏ tin gốc về chat riêng sắp xoá thì câu gốc đó được chép vào trí nhớ chung trước.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.14`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Nút "xin thêm người" của Quản lý là thẻ, làm ở lát 2.6.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.13 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
