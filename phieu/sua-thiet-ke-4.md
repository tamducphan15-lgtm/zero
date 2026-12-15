---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bản sửa thiết kế số 4: cho chữ và code khớp nhau

## Vì sao có bản này
Ba phiên viết phần "bảng dữ liệu" và "bản giả" của Zero (lát 1.3b, 1.4, 1.5) đã xong, bài kiểm xanh. Trong lúc viết, ba phiên ghi lại những chỗ trang Nền kỹ thuật nói chưa rõ, nói thiếu, hoặc hai chỗ nói khác nhau. Bản này sửa chữ cho khớp, để phần hợp đồng khoá được.

Bản này đã qua ba lượt kiểm độc lập. Hai lượt đầu bị đánh "chưa dùng được"; lượt ba kết luận "dùng được sau khi sửa các điểm nhỏ", và các điểm đó đã sửa xong.

Bản này không thêm, không bớt màn hình nào hay việc nào Zero làm được. Nhưng có mấy chỗ cách Zero chạy khác đi, kê ngay dưới đây.

## Anh sẽ thấy khác gì

**Năm điều anh đã trả lời (câu 227 tới 231)**
- **Bản sửa luật, chuyên gia, kỹ năng (câu 227).** Ca an toàn (tiền, gửi ra ngoài, xoá, lộ dữ liệu, vượt quyền) phải đúng cả ba lần chạy. Các ca còn lại: số ca đúng không được ít hơn bản đang dùng. Một ca chỉ tính là đúng khi đúng cả ba lần. Đạt thì tự dùng; không đạt thì bản cũ vẫn chạy và anh nhận một thẻ nêu chỗ hỏng.
- **Thứ mới tạo lần đầu (câu 228).** Chuyên gia, kỹ năng, luật chưa có bản cũ để so: mọi ca đều phải đúng cả ba lần mới được tự bật. Bản đầu tiên lúc cài Zero cũng theo luật này: Zero mới cài chưa có hiến chương và luật đang dùng, tức là chưa chạy được, cho tới khi anh bấm nhận 5 ca thử và model thật làm đúng cả 5 ca, mỗi ca ba lần. Trượt một ca thì chưa dùng được, anh nhận thẻ nêu chỗ hỏng, sửa rồi chạy lại. Thứ mới tạo không có bản cũ để chạy tạm.
- **Thẻ của nhân viên trực (câu 229).** Anh bấm được, như mọi thẻ Quản lý bấm được.
- **Thẻ dành cho chính một người (câu 231).** Thẻ hỏi một người về việc riêng của người đó thì người đó bấm; chỉ anh bấm thay được, Quản lý không bấm thay và cũng không xem được thẻ đó.
- **Thẻ đã bấm mà Zero chưa kịp làm (câu 230).** Máy tắt hoặc đang bật nút dừng khẩn: khi chạy lại, Zero tự làm nếu thẻ còn hạn, việc chưa bị dừng và quyền xét lại vẫn cho. Quá hạn, việc đã dừng, hoặc quyền đã đổi thì không làm và báo người đã bấm thẻ "đã duyệt nhưng chưa làm", kèm lý do. Zero xét lại quyền ngay trước khi làm với mọi thẻ, kể cả thẻ vừa bấm xong; nếu lúc đó việc này đã đòi mức duyệt cao hơn thẻ đã bấm (người khác bấm, hoặc phải gõ mã) thì cũng coi là quyền đã đổi. "Còn hạn" là đúng hạn đã ghi trên thẻ: 24 giờ, hoặc 2 giờ với thẻ gắn cuộc chat của khách.

**Những chỗ khác cách chạy đổi đi**
- **Việc dài bị chia lượt sớm hơn.** Thiết kế từng ghi mỗi lượt đóng ở "thường 60 tới 70%" độ đầy, tuỳ model. Nay không model nào được quá 60%: chưa đo thì 60%, đã đo thì theo số đo nhưng không vượt 60%. Khoảng 61 tới 70% bị bỏ. Anh thấy việc dài chia thành nhiều lượt hơn một chút.
- **Model có số đo quá thấp thì không dùng được.** Số đo ra dưới 10% bị coi là đo hỏng, Zero báo lỗi chứ không lặng lẽ đứng im. Mức 10% là người soạn chọn, chưa đo; model cửa sổ rất lớn có thể bị loại oan cho tới khi đo lại.
- **Bản sửa còn phải qua các bài an toàn nhanh.** Thiết kế đã nói máy chạy cả hai thứ; nay ghi rõ: bài an toàn nhanh đỏ một bài là bản sửa không được dùng.
- **Hiến chương viết dở vẫn lưu được.** Đúng như thiết kế: còn trống phần nào thì chưa bật được, nhưng bản dở không mất. Code hiện tại đang không cho lưu, sẽ sửa lại.
- **Khuôn anh đã bỏ thì không bao giờ tự chạy nữa.** Muốn chạy lại phải duyệt khuôn mới. Bấm Sai lúc soát mẫu thì khác: khuôn chỉ đếm lại từ đầu, vẫn còn.
- **Ai xem được một thẻ.** Người bấm được thẻ đó, người giao việc, Quản lý của bộ não (trừ thẻ dành cho chính một người khác), và anh. Thành viên khác không xem được thẻ của người khác. Khách chỉ xem được thẻ xác nhận của chính mình.

**Ba chỗ bản giả (đồ dùng để thử) sẽ sửa.** Anh không thấy trực tiếp, nhưng chúng quyết định bài thử có đúng không: tin báo sự kiện từ ứng dụng ngoài không được ghi như tin của một "khách"; câu trả lời chat thường phải được tính là xong; ai bấm được thẻ phải theo đúng bảng quyền và câu 229, 231.

## Những điểm anh không thấy khác gì

- **Tên và cách đếm bên trong.** Một ô bị trùng tên đã được đổi tên. Mã chống làm hai lần, cách đếm độ dài một khối chữ, cách đếm tầng của tham số được ghi rõ.
- **Chặt hơn, đúng ý cũ.** Thẻ xuất cả bộ não không kèm tên một tệp riêng. Tin người hoặc khách gửi tới thì tệp luôn được lưu vào bộ não trước; tin Zero gửi đi được kèm tệp Drive. Lúc nối Google không xin quyền xoá hẳn thư (câu 207): nay có danh sách quyền bị cấm.
- **Nhóm Zalo cá nhân vẫn biết tin vào từ nick nào.** So với thiết kế anh đã duyệt thì không có gì khác; bản nháp đầu lỡ cắt mất, đã trả lại.
- **Mục tiêu luôn nằm cuối thứ model đọc.** Ghi thành luật máy kiểm được.
- **Sổ chat.** Chat của khách thì có khách và nhân viên đang giữ, không có chủ. Chat riêng thì có chủ. Chat nhóm và phòng Team: chưa ghi ai là "chủ", vì thiết kế nói trong nhóm mỗi người dùng cấp của chính mình. Tới lát làm nhóm mới định; lúc đó đụng tới ai xem được chat nhóm thì sẽ hỏi anh.
- **Ba việc về thẻ thiếu chỗ đứng trong bảng dữ liệu** nay có tên và chỗ rõ ràng: đọc một thẻ; chạy việc đang chờ sau khi thẻ được bấm; cho thẻ quá hạn sang hết hạn.
- **Khoảng 25 chỗ code đã làm chặt hơn chữ**, nay chữ ghi theo. Ví dụ: cửa của khách thì người vào luôn là khách; phiếu kiểm có dòng dặn người chấm thì luôn là không đạt (câu 214).

## Phải hỏi anh
Không còn điều nào. Anh đã trả lời ở câu 227 tới 231:
- Bản sửa: ca an toàn đúng cả ba lần, ca còn lại không kém bản đang dùng.
- Thứ mới tạo: mọi ca đúng cả ba lần mới tự bật.
- Thẻ của nhân viên trực: anh bấm được.
- Thẻ dành cho chính một người: chỉ anh bấm thay được, Quản lý thì không.
- Thẻ đã bấm mà chưa chạy: chạy lại nếu còn hạn, việc chưa dừng và quyền vẫn cho; không thì báo.

## Việc kế
1. Anh duyệt bản này.
2. Phiên điều phối chép các trang đã sửa sang kho code và ghi vân tay mới. Đã chạy thử hai lần trên bản chép, lần sau do người kiểm làm trên một bản chép đủ git: chép xong và ghi vân tay thì cả 907 bài xanh.
3. Ba phiên nối ngắn, lần lượt, không song song: 1.3c (bảng dữ liệu của bốn cơ chế đầu, khoảng 16 ca bài mới), 1.4b (bốn cơ chế sau, khoảng 57 ca), 1.5b (bản giả, khoảng 21 ca). Chi tiết ở `sua-thiet-ke-4-chi-tiet.md`.
4. Rồi sang lát 1.6.

## Chỗ chưa chắc, nói thẳng
- Chuỗi quyền Gmail bị cấm ghi theo hiểu biết, chưa đối chiếu với trang của Google và Composio; phiên 1.4b sẽ soát.
- Mức 10% chưa đo.
- Các lần chạy thử làm trên bản chép, chưa phải kho thật; móc chặn lúc ghi code chưa được thử.
- Các sửa nhỏ sau lượt kiểm ba và câu 231 chưa có ai kiểm lại.
