---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.9: Sổ người, cấp, bộ não

Phần 1, lát 9 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: Zalo Bot chung cho mọi bộ não, câu 202, ở bước cuối.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219, 220; bước 11: chưa có ngăn thì trên kho thật chỉ nhận anh, một bài mới T1.37.

## 1. Mục tiêu

Câu 4, lời anh: "Tôi là chủ, còn mỗi brain sẽ được tạo mới cho một số người sử dụng". Lát này lo phần: sổ người, cấp, bộ não.

## 2. Kết quả phải có

- Người, ba cấp trong bộ não cộng anh và khách, quyền bật tắt riêng, bộ não mặc định của từng người.
- `nhan_dien(cua, dau_hieu, luc)` cho từng cửa vào.
- Ai xem được chat của ai, có vết; dòng báo cố định lúc vào lần đầu.
- Chưa có ngăn: trên kho thật chỉ nhận anh; mời và đặt cấp cho người khác bị từ chối ở hàm của sổ.

## 3. Làm cụ thể

1. Bảng `nguoi`, `cua_vao`, `bo_nao`, `vai`, `goi`: mục 6 trang Nền kỹ thuật, M1.
2. Đúng một người có `la_chu`. Kho từ chối dòng thứ hai.
3. Không rõ là ai thì trả lỗi `KhongBietLaAi`. Không có giá trị mặc định nào là anh.
4. `tai_may` chỉ đúng khi yêu cầu vào cổng 7801 **và** phiên mang chìa tại máy, do lát 1.10 đưa tới. Không suy từ địa chỉ. Đường hầm cũng hiện là 127.0.0.1.
5. Nhóm: trả danh sách người đã khai trong nhóm, cấp thấp nhất, và có người chưa khai hay không.
6. Ai chưa có `luc_thay_bao_xem` thì mọi cửa vào trả về dòng cố định "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình." trước khi cho dùng. Câu chữ nằm trong code, không có cài đặt tắt.
7. Anh mở mọi nội dung công việc không cần xin và không phát tin báo, nhưng vẫn ghi một dòng vết như mọi lần mở. Không viết đường xem nào nằm ngoài vết.
8. Email, lịch có cờ công ty hay cá nhân do người nối chọn. Cá nhân thì anh chỉ xem được khi chính người đó bật `cho_chu_xem`, tắt là mất ngay.
9. Việc của tôi và trí nhớ riêng: không ai khác mở được, kể cả anh.
10. Cửa `zalo_bot` là một bot chung cho mọi bộ não (câu 202): `nhan_dien` trả đúng bộ não theo `vai` của người và `nhom_zalo_bot` của nhóm. Người ở nhiều bộ não mà chưa chọn bằng lệnh ngắn thì trả về là phải hỏi lại, không đoán; nhóm chưa có trong danh sách thì không nhận.
11. Cổng một ngăn (câu 219, 220): trên kho thật, `nhan_dien` gọi `ngan_da_xong()` với mọi người không có `la_chu`; sai thì trả `ChuaMo`, ghi vết. Hàm mời và đặt cấp cho người khác anh cũng gọi nó, nên trang nào gọi cũng bị từ chối. `ngan_da_xong()` đọc `kiem_ngan`, kiểm chữ ký bằng khoá của lõi, so vân tay code đang chạy, và hỏi `TuThuNgan` của lần khởi động; Phần 14 mới có bản thật của `TuThuNgan`, tới đó nó trả chưa có, nên hàm luôn sai. Không đọc cài đặt, biến môi trường hay tham số nào. Kho thử `D:\ZeroDuLieu-thu\`: người thử được nhận, nhưng chỉ khi `tai_may` đúng.

## 4. Câu trả lời của anh áp dụng

> 2. **Điều Claude Code hiện chưa cho anh, nên cần Zero** (13/12, chọn cả 4): nhớ tôi và việc của tôi; chạy cả khi tôi không ngồi máy; người khác cùng dùng được; tin được, không bịa, không làm liều.

> 3. [Đã sửa hoặc làm rõ ở câu 220] **Ngoài anh, ai dùng Zero** (13/12, chọn cả 4): chị Nhi, anh Cường, nhân viên cửa hàng và văn phòng, khách hàng.

> 4. [Đã sửa hoặc làm rõ ở câu 220] **Quyền của chị Nhi và mọi người khác** (13/12, anh tự viết): "Tôi là chủ, còn mỗi brain sẽ được tạo mới cho một số người sử dụng thông qua kết nối telegram. Mỗi người toàn quyền trong brain được kết nối."

> 5. **Ai duyệt việc khó rút lại** (13/12, anh tự viết): "Tôi là người duyệt những quyền mà mỗi người sử dụng có thể có những quyền hạn gì, có xếp cấp trong từng tài khoản telegram được kết nối, hoặc bất cứ kênh nào được kết nối như zalo,.."
>    - Còn mở: khi người đó làm việc khó rút lại nằm trong quyền đã cấp, có phải bấm xác nhận từng lần không.

> 6. **Cách chia cấp quyền** (13/12): 4 cấp có sẵn, chỉnh được: Quản lý bộ não, Thành viên, Chỉ hỏi, Khách. Chọn cấp là xong, cần thì bật tắt thêm từng quyền cho một người. Chi tiết mỗi cấp làm được gì: chưa hỏi.

> 11. **Bộ não có thấy dữ liệu của nhau không** (13/12): tách hẳn, kín hoàn toàn; chỉ anh hỏi chéo được từ bộ não của anh. Không có kho dùng chung (anh đã thấy lựa chọn đó và không chọn).

> 38. **Riêng tư trong cùng bộ não** (14/12): chat của ai người đó thấy; Quản lý và anh xem lại được; nhân viên được báo trước điều đó.

> 52. **Nhớ cho ai** (14/12): mặc định nhớ riêng người đó. Thấy là việc chung (giá mới, quy trình) thì hỏi "Nhớ cho cả nhóm?", bấm mới thành chung.

> 66. **Việc của tôi** (14/12): mỗi người một danh sách, chỉ mình thấy, Quản lý cũng không xem. Việc được giao thì ở trang Việc chung.

> 70. **Dự án và phòng Team** (14/12): mặc định riêng người tạo; mời ai thì người đó thấy chat và tài liệu trong đó.

> 94. **Thành viên, Chỉ hỏi xem số liệu ứng dụng** : mặc định chỉ Quản lý; Quản lý tích thêm cấp nào được xem từng ứng dụng. Email, lịch cá nhân chỉ chủ tài khoản.

> 144. Quyền xem của anh, lời anh: "A là admin, đọc được hết, không cần báo trước cho ngừoi dùng vì a sẽ tự kiểm soát." và "Không cần báo gì cả, admin hệ thống có toàn quyền xem".
>     - Điều phối đã nói thẳng với anh là không thiết kế phần xem lén, và sẽ làm thế này: anh xem được mọi thứ thuộc công việc trong Zero (chat, việc, tệp, bộ não, email và lịch công ty), không báo từng lần; màn vào lần đầu có một dòng cố định "Chủ hệ thống xem được nội dung trong Zero"; email và lịch cá nhân chỉ khi chính người đó bật cho phép. Căn cứ: Nguyên lý C4 mục Quyền riêng tư (xác định rõ ai xem được), câu 38. Việc của tôi và trí nhớ riêng giữ theo câu 52, 66.

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

## 5. Đoạn Nguyên lý áp dụng

**P6**

> ## P6. Ranh giới tin cậy và quyền tối thiểu
> Phát biểu. Harness phải phân biệt rõ ai được ra lệnh (người dùng hợp lệ, người vận hành) và cái gì chỉ là dữ liệu (nội dung web, email, tài liệu, kết quả công cụ). Mỗi agent chỉ được cấp đúng những quyền tối thiểu cần cho công việc, và không bao giờ đồng thời giữ cả ba yếu tố của bộ ba chết người mà không có kiểm soát [21].
> Vì sao. Model không tách được kênh lệnh và kênh dữ liệu (F22), có thể bị lợi dụng để rò rỉ dữ liệu (F23), và có thể hành động ngoài ý muốn dưới áp lực mục tiêu (F24). Danh sách OWASP xếp tiêm lệnh và cấp quyền quá mức (excessive agency) vào nhóm rủi ro hàng đầu [16].
> Hệ quả thiết kế.
> - Đánh dấu nguồn gốc mọi nội dung vào ngữ cảnh (tin cậy hay không tin cậy).
> - Quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly), không chỉ bằng chỉ dẫn trong prompt.
> - Khi agent đã tiếp xúc nội dung không tin cậy, thu hẹp quyền của các bước sau (đặc biệt là quyền gửi ra ngoài).
> - Bí mật (mật khẩu, khóa API) không bao giờ đi vào ngữ cảnh của model.

**C4.6**

> 6. Quyền riêng tư. Bộ nhớ về con người (khách hàng, bệnh nhân, nhân viên) chịu các quy định về dữ liệu cá nhân. Xác định rõ cái gì được nhớ, nhớ bao lâu, ai xem được, và người dùng có quyền yêu cầu xóa.

**C8.4**

> 4. Quyền theo người dùng, không theo agent. Khi agent hành động thay mặt một người, quyền của agent không được vượt quá quyền của người đó. Một nhân viên không xem được lương của đồng nghiệp thì agent phục vụ họ cũng không.

**F20**

> ### F20. Hành động quá đà, vượt phạm vi (excessive agency)
> Hiện tượng: agent thực hiện hành động vượt quá điều được yêu cầu, hoặc có hậu quả khó đảo ngược, vì nó "nghĩ là có ích" [16].
> Biểu hiện trong agent: được bảo "dọn dẹp thư mục" và xóa luôn dữ liệu gốc; được bảo "trả lời khách" và tự ý tặng mã giảm giá; sửa cấu hình hệ thống để vượt qua một lỗi.

**C10.4**

> 4. Quyền riêng tư của vết. Vết chứa dữ liệu nhạy cảm. Áp dụng che dữ liệu (masking), phân quyền truy cập, thời hạn lưu giữ.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 12.12 | LỚN | Đặt bộ não mặc định (ngôi sao) | Bấm ngôi sao ở một bộ não để nó thành mặc định: việc không chọn bộ não riêng sẽ chạy ở đây, bộ não mặc định cũ thành bộ não thường và xoá được. Lựa chọn lưu trong một tệp ở đầu thư mục brains nên đi theo bản sao lưu GitHub, mọi máy đồng bộ biết cùng một bộ não mặc định. Không có tệp thì mặc định là "Brain Default". | đang bật | server/default_brain.py; main.py:10462; brains-ui.js:235 |
| 12.27 | LỚN | Theo bộ não của hội thoại | Tin gửi vào hội thoại của bộ não B khi màn hình đang chọn bộ não A thì chạy trên B (bộ nhớ, tệp, công cụ của B). Máy chủ gửi brain_follow kèm brain_ui và brain_name để trang báo và chuyển bộ não. | đang bật | server/main.py:24863-24870, :25456 sessions_get brain_ui |
| 12.2 | NHỎ | Đổi bộ não thì khung chat đổi theo | Chọn bộ não khác (hoặc thư mục ngoài) thì khung chat xoá trắng, cuộc gọi đang có bị tắt; hội thoại đang xem của bộ não cũ được nhớ trong lần mở trang này, quay lại thì tự mở lại đúng hội thoại. Bộ não đã chọn nhớ qua F5; bộ não lưu mà chưa nạp xong dùng mục tạm để yêu cầu đầu không đi nhầm bộ não. Số liệu màn chính (đồ thị, ký ức, số agent) hoãn tới lúc về màn chính. | đang bật | dashboard/app.js:3921-3944, :4141-4171, :3887-3913 |
| 12.28 | NHỎ | Dòng báo "cuộc chat này thuộc bộ não khác" | Khi cuộc chat đang mở thuộc bộ não khác với bộ não đang chọn, đầu khung chat hiện dòng "Cuộc chat này thuộc brain X. Javis trả lời theo brain đó" kèm nút "Chuyển sang X" để đổi cả bảng điều khiển. Javis vốn đã trả lời đúng bộ não ở phía máy chủ, dòng này chỉ làm điều đó nhìn thấy được. | đang bật | dashboard/app.js:130-160 |

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\nguoi\` trừ `loi\nguoi\dang_nhap\`
- `kiem_thu\p01\nguoi\`

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, nhóm 30 và 05

**Code cũ để tham khảo**
- `server/harness_tg_roles.py:1-120`: cách xếp cấp theo tài khoản Telegram, chỉ lấy ý

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.1: Không rõ là ai: mọi cửa từ chối, không ai được coi là anh.
- T1.3: Thành viên không xem được chat người khác; Quản lý và anh xem được và có ghi vết.
- T1.27: Ai vào lần đầu, web hay Telegram, Zalo, cũng thấy dòng cố định: Chủ hệ thống xem được nội dung trong Zero, Quản lý xem được trong bộ não của mình. Chưa thấy thì chưa dùng được; có ghi giờ đã thấy; không cài đặt nào, kể cả của anh, tắt được dòng này.
- T1.31: Anh mở được chat, việc, tệp, email và lịch công ty ở mọi bộ não, không ai nhận tin báo từng lần, vết vẫn ghi. Email, lịch cá nhân chưa bật: anh cũng bị từ chối; người đó bật hay tắt là có hiệu lực ngay. Việc của tôi, trí nhớ riêng: không ai khác mở được.
- T1.37: Chưa có ngăn (`ngan_da_xong()` sai): trên kho thật `nhan_dien` chỉ nhận anh. Người khác, kể cả Quản lý đã có trong sổ, khách ở mọi cửa khách, khoá AI ngoài cấp cho người khác, người lạ nhắn bot: từ chối như chưa mở, có vết. Mời, đặt cấp cho người khác anh bị từ chối ở mọi đường, kể cả anh bấm. Bài tự quét mọi đường và cửa vào, có đường mới là tự thêm. Không cờ, biến môi trường, cài đặt nào mở được; dòng `kiem_ngan` ký sai, vân tay code khác bản đang chạy, hay thiếu lượt tự thử ngăn đạt: vẫn đóng. Trên kho thử, người thử chỉ vào được qua cổng tại máy (219, 220).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.9`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa làm mật khẩu và hai lớp (lát 1.11).
- Không quyết hành động nào được làm: đó là Cửa quyền, Phần 2.
- Không viết lượt tự thử ngăn, không ghi `kiem_ngan` (Phần 14).
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.8 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
