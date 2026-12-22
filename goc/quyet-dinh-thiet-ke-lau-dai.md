---
type: project
created: 2026-12-21
updated: 2026-12-21
---
# Quyết định thiết kế lâu dài của Zero khác chữ Nguyên lý 2.0

**Trạng thái:** bản chốt của phiên soạn tài liệu, chờ điều phối soát rồi đưa vào bản gốc khoá vân tay.

Tệp này ghi bốn chỗ Chủ đã chọn cách làm khác chữ bản Word "Nguyên Lý Agent Harness 2.0" và chọn giữ LÂU DÀI. Chúng không có hạn và không nằm trong tờ ngoại lệ có hạn (`to-ngoai-le-an-toan.md`). Căn cứ xếp loại: câu 290 cho câu 279 và 284; câu 296 và 298 là câu Chủ trả lời sau đó, cùng loại.

Mã `H2-` là mã trong `nhap-2-0\bang-ma-2-0.tsv`. Chữ trong ngoặc kép sau mã là nguyên văn cột `trich` của bảng mã.

Vì sao được phép khác: bản Word xếp ba lớp tài liệu, lớp trên thắng lớp dưới (H2-1.b6), và "nới bộ kiểm là sửa chuẩn, chỉ chủ duyệt" (H2-TH4). Bốn chỗ dưới đây đều do Chủ duyệt bằng một câu trả lời có số. Mỗi quyết định vẫn có ngày rà trong sổ ngưỡng (21/03/2027) để Chủ xem lại bằng số đo thật; rà không có nghĩa là hết hạn.

## QĐ-1. Việc lặp, việc theo lịch có gửi ra ngoài: năm lần bấm tay rồi tự chạy (câu 279)

**Chủ chọn.** Năm lần đầu Zero soạn, Chủ xem và bấm gửi; đúng năm lần liền thì Chủ bấm cho tự chạy. Bỏ bước chạy thử không gửi của bản 2.0. Số 5 ghi vào sổ ngưỡng. Việc trong chat không bị ràng. Câu này thay phần "gửi thật ngay" của câu 265 cho việc lặp và việc theo lịch.

**Khác điều 2.0 nào.**

| Mã | Chữ bản Word | Zero khác ở đâu |
|---|---|---|
| H2-muc.C0 | "AI chỉ làm nháp, người làm thật" cho việc mới định nghĩa | Zero không có giai đoạn chỉ làm nháp: ngay lần đầu Zero soạn và, khi Chủ bấm, chính Zero gửi |
| H2-N1.c1 | Vòng đời việc bắt đầu bằng trạng thái chỉ chạy bóng | Việc mới vào thẳng trạng thái "bấm tay từng lần" |
| H2-B3.c8, H2-18.d8 | Lượt bóng ghi vào vùng thử, được chấm như chạy thật; đo nền và chạy bóng trước | Không có lượt bóng, không có vùng thử cho việc lặp |
| H2-6.cong.2, H2-6.cong.6 | Hai vế của cổng sẵn sàng: phần ghi đã chấm ở vùng thử; đủ lượt bóng với tỷ lệ khớp người | Hai vế này thay bằng "năm lần liền Chủ bấm mà không sửa" |

Phần KHÔNG khác: năm lần bấm tay chính là mức H2-muc.C1 ("Người kiểm 100% trước khi giao"). Trần H2-6.tran vẫn giữ: chi tiền, hoàn tiền, xoá hẳn luôn có người bấm (câu 281); tin gửi khách do AI soạn luôn có người bấm (câu 296). Các vế còn lại của cổng sẵn sàng (H2-6.cong.3, .4, .5, .8, .9) không thuộc quyết định này: chúng đang gác có hạn ở tờ ngoại lệ, dòng NL-27.

**Lý do.** Câu 279: làm "như thiết kế Zero đã duyệt" (câu 187, 188, 209, 217). Mỗi lần bấm tay Chủ nhìn đúng nội dung sẽ gửi và đúng người nhận, nên năm lần bấm đã là năm lần người chấm trên dữ liệu thật; thêm một giai đoạn chạy thử không gửi chỉ lặp lại việc xem đó.

**Code giữ thế nào.**
- Bộ đếm nằm ở dòng khuôn của việc trong Sổ việc; chỉ hàm bấm duy nhất của Thẻ hỏi tăng nó. Sửa nội dung ở bất kỳ lần nào thì đếm lại từ đầu (bài T7.28).
- Số 5 đọc từ sổ ngưỡng (mã N-01), không viết thẳng trong code.
- Đủ năm lần thì Zero HỎI; chỉ lần bấm của Chủ mới chuyển việc sang tự chạy, và lần bấm đó là một dòng vết.
- Lệch khuôn (người nhận khác, số ngoài khoảng) thì dừng và ra thẻ dù đang tự chạy (bài T7.2).
- Việc chỉ đọc và báo trên web tự chạy ngay (câu 187); không đi qua bộ đếm.
- Lát: 7.2, 7.18. Bài: T7.2, T7.28.

## QĐ-2. Sổ vết: dòng không bao giờ xoá, chữ trong dòng cũ được bỏ (câu 284)

**Chủ chọn.** Giữ như đã làm: dòng không bao giờ xoá hay đổi thứ tự; chữ trong dòng được bỏ sau 12 tháng hoặc khi khách xin xoá; việc bỏ chữ cũng thành một dòng mới. Tài liệu hiện thực ghi "chỉ ghi thêm" áp cho dòng.

**Khác điều 2.0 nào.**

| Mã | Chữ bản Word | Zero khác ở đâu |
|---|---|---|
| H2-B4.4 | "Log chỉ ghi thêm, nằm ngoài môi trường chạy: môi trường hỏng thì thay mới mà không mất lịch sử." | Zero đọc "chỉ ghi thêm" là áp cho DÒNG. Ô chữ của người trong một dòng cũ được làm rỗng; các ô máy đọc (ai, làm gì, lúc nào, quyết định của Cửa quyền, số tiền, mã thẻ) giữ nguyên |

Điều bản Word đỡ cho lựa chọn này: H2-RB2 (tuân thủ pháp luật, không lệnh nào nới được), H2-N1.tr10 (dữ liệu cá nhân có hạn giữ), H2-B4.c2 (vết che dữ liệu nhạy cảm trước khi lưu).

**Lý do.** Câu 241, 243, 245: quyền của khách được xoá dữ liệu của mình và hạn giữ 12 tháng cho chữ của người; dòng có tiền, quyền, thẻ hỏi giữ đủ 5 năm (câu 242, 255).

**Code giữ thế nào.**
- Sổ vết không có hàm xoá dòng và không có hàm đổi thứ tự. Bỏ chữ là một hàm riêng, chỉ Chủ gọi được (câu 243), và mỗi lần gọi ghi một dòng vết mới: ai bỏ, lúc nào, bao nhiêu dòng; dòng đó giữ 5 năm (câu 255).
- Chuỗi vân tay chống sửa lén tính trên các ô không bị bỏ, nên sau khi bỏ chữ chuỗi vẫn kiểm được (câu 241 "Không đổi cách tính vân tay", câu 245).
- Sàn: hạn rút gọn không đặt thấp hơn 12 tháng và 5 năm (câu 243). Khách xin xoá là ngoại lệ duy nhất của sàn 5 năm, và chỉ bỏ tên, số điện thoại, chữ của khách (câu 245).
- Hai số 12 tháng và 5 năm đọc từ sổ ngưỡng (mã N-31, N-32).
- Lát: 1.8 (đã xong), 12.18 (khách xin xoá), 13.3. Bài: T1.32, T12.9.
- Chỗ còn gác, không thuộc quyết định này: mốc neo ngoài sổ vết (tờ ngoại lệ NL-14).

## QĐ-3. Việc theo lịch gửi tin cho khách: câu mẫu đã duyệt thì được tự chạy (câu 296)

**Chủ chọn.** Tin là câu mẫu đã duyệt, chỉ điền tên, giờ, số, thì sau năm lần bấm được tự chạy. Tin AI tự soạn cho khách thì luôn có người bấm trước khi gửi.

**Khác điều 2.0 nào.**

| Mã | Chữ bản Word | Zero khác ở đâu |
|---|---|---|
| H2-6.tran | "nhắn khách, hoàn tiền, xoá, chi tiền tối đa C1 hoặc cấm" | Một loại tin nhắn khách (câu mẫu cố định đã duyệt, code điền ô trống) được lên mức tự chạy, tức vượt C1 |
| H2-muc.C1 | "Người kiểm 100% trước khi giao" | Với câu mẫu, người kiểm chữ một lần lúc duyệt mẫu và năm lần đầu; sau đó không kiểm từng tin |

Phần KHÔNG khác: tin AI tự soạn cho khách giữ đúng H2-6.tran. Hoàn tiền, chi tiền, xoá giữ đúng (câu 281).

**Lý do.** Câu 296. Chữ của câu mẫu đã được người duyệt nguyên văn; phần thay đổi giữa các lần gửi chỉ là dữ liệu do code điền, không có phần nào do model viết mới.

**Code giữ thế nào.**
- Khuôn mang một cờ "mẫu cố định". Cờ chỉ đúng khi mọi chữ ngoài ô trống trùng từng chữ với bản Chủ đã duyệt (so vân tay nội dung mẫu); đổi một chữ là mất duyệt và đếm lại năm lần.
- Ô trống do code điền từ dữ liệu, không qua model. Giá trị điền bị soát dạng: tên ngắn, chỉ chữ cái và khoảng trắng; giờ và số đúng khuôn; sai dạng thì ra thẻ (bài T7.27).
- Tin có bất kỳ đoạn nào do model viết thì hàm quyết trả "ra thẻ" khi người nhận là khách, dù khuôn đã qua năm lần (bài đề nghị T7.31).
- Tin vẫn qua cổng đầu ra (H2-B2.c12: soát người nhận, dữ liệu nhạy cảm) và ghi sổ vết trước khi gửi.
- Trong bản dùng thử, bot trả lời khách để tắt (câu 294); quyết định này chỉ nói về việc THEO LỊCH gửi khách (nhắc lịch hẹn, chúc mừng sinh nhật).
- Lát: 7.18. Bài: T7.27, T7.28, T7.31.

## QĐ-4. Lời dặn bằng chữ: đếm, và thêm mới phải có Chủ duyệt (câu 298, cùng câu 285)

**Chủ chọn.** Zero đếm số lời dặn bằng chữ. Thêm lời dặn mới, do AI hay người khác đề xuất, thì hiện thẻ cho Chủ duyệt, kèm lý do vì sao không sửa được bằng code. Chủ tự thêm được.

**Khác điều 2.0 nào.**

| Mã | Chữ bản Word | Zero khác ở đâu |
|---|---|---|
| H2-B5.6 | "Lỗi lặp lần thứ ba bắt buộc thành phép kiểm tự động; số chỗ có bài học bằng chữ chỉ được giảm." | Nửa đầu Zero làm đúng chữ (câu 285). Nửa sau Zero không chặn cứng: số lời dặn ĐƯỢC tăng khi Chủ duyệt, hoặc khi Chủ tự thêm |
| H2-PM2 | Phản mẫu: "Thêm một dòng lời dặn thay cho một phép kiểm" | Vẫn có thể xảy ra, nhưng chỉ qua một thẻ có lý do và có Chủ bấm |

Phần KHÔNG khác: H2-B5.1 (sửa ở tầng thấp nhất làm được) vẫn là mặc định; thẻ buộc người đề xuất nói vì sao không làm được bằng code. Dấu hiệu H2-16.dau-hieu (số dòng luật bằng chữ giảm, số phép kiểm tăng) vẫn được đo và báo.

**Lý do.** Câu 298. Có điều chỉ nói được bằng chữ (cách xưng hô, giọng văn, ưu tiên của Chủ); cấm tăng tuyệt đối sẽ buộc xoá một lời dặn đang cần để thêm một lời dặn khác.

**Code giữ thế nào.**
- Một bộ đếm do code tính từ kho bản (luật, chuyên gia, kỹ năng, bài học): mỗi lời dặn bằng chữ là một mục có mã; con số hiện ở Bảng Harness và ghi vào sổ mỗi lần đổi.
- Đường ghi duy nhất của kho bản từ chối một bản làm tăng số lời dặn nếu không kèm mã thẻ đã được Chủ bấm; bản do chính Chủ sửa tay thì qua, có dòng vết (bài đề nghị T11.35).
- Thẻ có ô bắt buộc "vì sao không sửa được bằng code"; để trống thì thẻ không tạo được.
- Lỗi cùng loại tới lần ba: Zero phải đưa bản sửa bằng code hay quy tắc máy kiểm, Chủ bấm duyệt (câu 285; bài T11.24).
- Mỗi lần số lời dặn tăng, Zero báo Chủ một dòng trong chuông (câu 285 "báo khi tăng").
- Lát: 11.8, 11.9. Bài: T11.24, T11.35.

## QĐ-5. Nấc "chỉ báo khi có chuyện lạ" cho cả việc gửi ra ngoài (câu 301, 304)

**Khác chữ bản 2.0 ở đâu.** H2-6.tran đặt trần cho việc nhắn khách, hoàn tiền, xoá, chi tiền. Câu 301 cho mọi việc đã ổn lâu lên nấc cao nhất (H2-muc.C3), kể cả việc gửi ra ngoài.

**Phần KHÔNG khác.** Chi tiền, hoàn tiền, xoá hẳn không bao giờ lên nấc này (câu 281). Tin AI tự soạn cho khách luôn có người bấm (câu 296), nên cũng không lên được; với khách chỉ câu mẫu đã duyệt mới lên được.

**Lý do.** Câu 301, 304: bớt tin báo cho việc đã chạy ổn 30 ngày, ít nhất 20 lần, không lỗi.

**Code giữ thế nào.** Mức nằm ở dòng khai việc (lát 2.15, bài T2.50). Chỉ Chủ bấm mới lên. Một lỗi thì code đưa về báo từng lần; lỗi nặng thì về bấm tay, 5 lần liền (câu 300).

## Bài soát tệp này (đề nghị T1.42 ở lát đổi gốc 1.16)

Tệp có trong `goc\`, đúng vân tay; có đủ năm mục QĐ-1 tới QĐ-5; mỗi mục nhắc đúng số câu (279, 284, 296, 298, 301) và câu 290; mỗi mục có ít nhất một mã `H2-` có trong bảng mã, một đoạn "Lý do" và một đoạn "Code giữ thế nào"; không quyết định nào trùng một dòng NL của tờ ngoại lệ.
