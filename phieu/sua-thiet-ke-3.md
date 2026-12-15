---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bản sửa thiết kế số 3: điền cho đủ bảng dữ liệu

## Thiếu gì
Zero có một trang ghi nó lưu những gì: người, quyền, thẻ hỏi, việc, trí nhớ, công cụ, phiếu kiểm, sổ vết. Phiên viết phần này (lát 1.3) phải dừng, vì trang còn khoảng 35 ô chỉ có tên mà chưa nói bên trong gồm gì, vài danh sách giá trị chưa kể hết, và 8 chỗ hai trang nói khác nhau. Phần này làm xong là khoá, nên phải đủ ngay bây giờ.

## Đã điền gì
- **Tiền**: luôn là số nguyên kèm loại tiền, không có số lẻ. Tiền đô ghi tới phần triệu đô và luôn làm tròn lên, để trần API 50 đô không bao giờ bị đếm thiếu.
- **Giờ**: cả Zero xem chung một đồng hồ, không chỗ nào tự xem giờ máy hay tin giờ do trình duyệt, model đưa.
- **Danh sách đóng thay cho chữ gõ tự do**: lý do từ chối, lý do một lượt dừng, 12 lý do gọi người, 88 tên hành động in trên thẻ (hành động lạ luôn bị coi là loại nguy hiểm nhất), loại model, loại việc, lịch lặp, và 44 dòng của bảng quyền nay đều có tên cố định.
- **Con trỏ thay cho câu chữ**: mọi chỗ "bằng chứng", "của ai", "đọc thấy ở đâu" trỏ tới một thứ có thật trong sổ. Lời của chính Zero không bao giờ được làm bằng chứng hay nguồn của con số.
- **Tệp đính kèm**: tệp gửi kèm trên thẻ và trong tin luôn trỏ tới một tệp có thật, hoặc nằm trong bộ não, hoặc là tệp của một ứng dụng đã nối như Drive. Không nhận tên tệp gõ tự do, không nhận đường dẫn ra ngoài bộ não.
- **Bộ não kín hơn**: khuôn đã duyệt và danh sách tên miền của việc nằm trong sổ riêng của từng bộ não, không chung tệp.
- **Chốt chặn ghi thành luật**: khuôn có tiền hết hạn sau đúng 3 tháng; số lần phải đúng liên tiếp (5, 3, 50) là số cố định; quyền bật riêng cho một người không mở được tiền, xoá hẳn, máy của anh, mời người, email và lịch cá nhân của người khác.
- **Trò chuyện có vết như việc, nhưng không tính là việc**: mỗi lượt chat, mỗi câu bot trả lời khách, mỗi lượt gọi thoại được ghi sổ đủ bước như một việc. Chúng không hiện ở trang Việc và không đếm vào mốc 50 việc xong trước khi mở nhóm (câu 196).
- **Việc theo sự kiện vẫn tự chạy như anh đã chọn**: sự kiện từ hệ thống ngoài khởi động việc theo khuôn anh đã duyệt, sau năm lần đầu (câu 187). Chỉ nội dung của sự kiện bị coi là chữ lạ.
- **Việc nền xuống model rẻ tính riêng từng việc**: mười lần tốt của việc nào thì chỉ việc đó thử model rẻ (câu 224).
- **Ngăn Windows**: tên ngăn cho người thêm sau theo một luật cố định.
- **Cửa vào**: đủ mọi kênh anh đã chọn, kể cả Threads cho khách (câu 133).
- **Tên công cụ**: một danh sách 76 tên thật, khớp một đổi một với 76 tên trong bộ bài kiểm. Không tên nào trong bộ bài là công cụ không nên có.
- **Tám chỗ lệch**: xử theo Nguyên lý trước, rồi tới câu trả lời của anh. Ví dụ shop mới nối: năm đơn đầu có người bấm, đủ năm là xong, đúng câu 191.
- **Soát trước nửa còn lại** (trí nhớ, công cụ, bộ kiểm, sổ vết), để lát kế không dừng vì cùng lý do.

## Không đổi tính năng nào
Zero làm gì cho anh vẫn y như bản đã duyệt. Vài ô được thêm chỉ để luật anh đã duyệt ghi được thành dữ liệu, ví dụ số tiền in trên thẻ, phương án anh đã bấm, ai đang trực kênh nào. Một phiên kiểm độc lập đã soát bản sửa này hai lượt (`kiem-sua-thiet-ke-3.md`). Lượt một: 4 điểm chặn đã sửa hết, 26 điểm nên sửa đã sửa, trong đó 2 điểm làm khác lời người kiểm một phần, có ghi lý do ở bản chi tiết. Lượt hai tìm ra 2 điểm chặn mới do chính các chỗ sửa sinh ra (một câu làm việc theo sự kiện không bao giờ tự chạy được; lượt chat bị tính là việc) và 10 điểm nên sửa: cả 2 điểm chặn và 8 điểm nên sửa đã sửa trong bản làm việc, không điểm nào bị bác; 2 điểm còn lại là việc của phiên điều phối và của bộ bài kiểm (ghi ba dòng có hạn vào sổ tiến độ; thêm Threads vào danh sách cửa của bộ bài). Lượt ba còn đúng 1 điểm chặn: ô bằng chứng của thẻ bị bắt buộc cả với loại thẻ không có gì để trỏ tới (lời mời, yêu cầu do người bấm trên màn hình, thẻ lặp lại một mẫu đã duyệt). Đã sửa bằng một bảng cố định cho từng loại thẻ; thẻ duyệt việc gửi, tiền, xoá vẫn luôn phải có bằng chứng. 12 điểm nên sửa của lượt ba đã ghi vào đúng chỗ lát của nó sẽ đọc. Lượt xác nhận còn 3 điểm chặn nhỏ trên chính bảng đó, đã sửa theo cách chặt: thẻ do người bấm trên màn hình phải mang tên người đã đăng nhập và đúng điều họ bấm, Zero không tự mở được thẻ loại này; thẻ có tệp kèm luôn phải có bằng chứng; thẻ tạo link chia sẻ, xuất bộ não, cấp khoá cho AI ngoài ghi rõ cái gì rời đi, cho ai, tới bao giờ, và bấm xong chỉ chạy đúng điều đã ghi.

## Hai điều anh đã quyết
1. Việc nền chạy tốt 10 lần liền thì Zero thử sang model rẻ hơn (câu 224).
2. Model rẻ làm hỏng thì quay về model cũ; chỉ thử lại khi có bản model mới đã qua bài kiểm (câu 225).

Không còn điều nào chờ anh.

## Việc kế
1. Chép bản làm việc sang bản gốc và ghi vân tay mới.
2. Một phiên viết bài sửa bộ bài kiểm theo `sua-bo-bai-cua-a-2.md`: bốn chỗ nhỏ, không ca nào đổi đáp án.
3. Một phiên nối (1.3b) sửa phần code đã viết cho khớp, rồi tới lát 1.4. Chi tiết từng điểm cho phiên đó: `sua-thiet-ke-3-chi-tiet.md`.
