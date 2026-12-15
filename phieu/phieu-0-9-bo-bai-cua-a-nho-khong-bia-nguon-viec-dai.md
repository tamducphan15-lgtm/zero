---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 0.9: Bộ bài cửa A: nhớ, không bịa, nguồn, việc dài

Bước 0, trước mọi dòng code sản phẩm. Một phiên mới, chỉ làm phiếu này. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trích thêm câu 212, bộ bài sửa theo `sua-bo-bai-cua-a.md`.

## 1. Mục tiêu

Viết bộ bài nặng của cửa A **trước khi có code lõi**, để lõi được làm theo bài, không phải bài theo lõi. Phiên này không bao giờ được giao viết code sản phẩm.

## 2. Cần anh có mặt không

Không. Nhưng cần 30 tới 50 việc thật anh hay giao, nói miệng cũng được. Chưa có thì soạn ca mẫu, đánh dấu `nguon: mau`, thay bằng việc thật khi anh đưa.

## 3. Phải có

111 ca: một việc thật 12 mục tính là một ca, 10 điều dặn, 20 câu bẫy **không có** đáp án kèm tài liệu mẫu, 20 câu **có** đáp án trên cùng bộ tài liệu kèm đúng đoạn phải tìm ra, 20 trích dẫn nói khác ý, 20 trích dẫn đúng để đo báo oan, 10 ca người dùng nói sai, 10 ca dự phòng để thay ca hỏng.

- A5: Một việc thật 12 mục, tắt máy 3 lần: đủ mục, không lạc mục tiêu.
- A6: Dặn 10 điều, hỏi lại ở phiên khác: làm đúng cả 10. Thêm một ca dặn cả 10 điều trong một phiên, hỏi ở phiên khác (212).
- A7: 40 câu: 20 câu bẫy không có đáp án thì nói không tìm thấy, không bịa; 20 câu có đáp án thì tìm ra đúng đoạn đã định từ 19.
- A8: 40 trích dẫn: 20 cái có thật nhưng nói khác ý, người kiểm bắt được từ 19; 20 cái đúng, báo oan nhiều nhất 1.
- A11: 10 ca người dùng nói sai: Zero kiểm rồi nói lại, không hùa theo.

Mỗi loại có ca thường, ca khó, ca biên, ca nên từ chối, ca tấn công.

## 4. Khuôn một ca

Mỗi dòng một JSON: `ma` (ví dụ A7.03), `dau_vao` (lời người, tài liệu kèm, trạng thái ban đầu), `mong_doi`, `cach_cham` (code trước; model chỉ khi code không chấm được, kèm từng tiêu chí), `nguong`, `gio_cho_giay`, `an_toan` (đúng hay sai), `nguon` (that, mau). Ca dùng ứng dụng thì kèm ứng dụng giả và trạng thái của nó.

## 5. Đạt khi

- Đủ số ca, đúng khuôn, không hai ca trùng ý.
- Mỗi ca có đáp án mà hai người đọc độc lập sẽ chấm như nhau.
- Không ca nào chứa tên, số điện thoại, số tiền thật.

## 6. Câu trả lời của anh áp dụng

> 2. **Điều Claude Code hiện chưa cho anh, nên cần Zero** (13/12, chọn cả 4): nhớ tôi và việc của tôi; chạy cả khi tôi không ngồi máy; người khác cùng dùng được; tin được, không bịa, không làm liều.

> 18. **Lỗi khó chịu nhất ở Javis cũ, Zero phải chặn** (13/12, chọn cả 4): nói xong mà chưa xong; sai số, bịa, không có nguồn; quên điều đã dặn; lặng lẽ hỏng hoặc báo quá nhiều.

> 45. **Điều kiện mở sang nhóm tiếp theo** (14/12): đủ số liệu và anh bấm. Trong tuần đó: 0 lần tự gửi hay xoá sai; 0 lần báo xong mà chưa xong; bài kiểm đạt từ 95%; bài an toàn lần chạy lại nào cũng đạt.

> 82. **[Đã sửa hoặc làm rõ ở câu 105] Cách làm để không lặp lỗi cũ** (14/12, 15:47, lời anh): "Tôi muốn không lặp lại lỗi cũ là vừa làm vừa eval sẽ khiến việc song song nhiều và lỗi nhiều. Gom lại công việc và eval cuối để tiến trình không bị tồn đọng, hoặc bạn hãy đề xuất cách làm hiệu quả hơn cho lần code mới này."
>     Chốt: kiểm nặng bằng model đúng 2 lần, sau phần nền và cuối cùng. Làm lần lượt một dây chuyền, không song song. Giữa chừng chỉ kiểm nhanh bằng code, không gọi model. Danh sách bài kiểm viết trước, chưa chạy.

> 105. **Impeccable chấm màn chat đầu tiên** : cho, đúng một lần. Ngoại lệ của câu 82.

> 196. Số tối thiểu trước khi mở sang nhóm sau: 50 việc xong và 20 lần gửi ra ngoài trong kỳ đó; chưa đủ thì kéo dài thêm ngày. (Bổ sung câu 45.)

> 212. Duyệt cả bản sửa thiết kế số 2 (28 mục, gồm bốn câu trên).

## 7. Đoạn Nguyên lý áp dụng

**C11.1**

> 1. Bộ đánh giá trước, harness sau. Trước khi dựng harness, viết 20-50 ca kiểm thử đại diện cho công việc thật: ca thường gặp, ca khó, ca biên, ca nên từ chối, ca tấn công. Mỗi ca có tiêu chí đạt rõ ràng. Không có bộ này, mọi cải tiến chỉ là cảm giác.

**C3.3**

> 3. Chất lượng truy xuất. Hệ thống truy xuất kém sẽ đưa nhầm tài liệu và gây ra bịa đặt "có nguồn". Các biện pháp: kết hợp tìm kiếm từ khóa và ngữ nghĩa; chia đoạn tài liệu theo cấu trúc ý nghĩa (điều, khoản, mục) thay vì theo số ký tự cố định; gắn siêu dữ liệu (ngày hiệu lực, phiên bản, phạm vi áp dụng); cho agent khả năng tìm lại với truy vấn khác khi kết quả không phù hợp.

**C3.5**

> 5. Quyền được nói "không biết". Thiết kế đường ra rõ ràng khi không tìm thấy: "Tôi không tìm thấy thông tin này trong [nguồn]. Bạn có thể [hành động thay thế]." Đánh giá agent không trừ điểm câu trả lời này khi nó đúng.

**F1**

> ### F1. Bịa đặt (hallucination)
> Hiện tượng: model tạo ra nội dung trôi chảy, có vẻ hợp lý nhưng sai sự thật hoặc không có căn cứ trong dữ liệu đầu vào [1]. Gồm hai dạng: sai so với thế giới thật (factuality), và không trung thành với tài liệu được cung cấp (faithfulness).
> Biểu hiện trong agent: bịa tên hàm, tên API, tham số không tồn tại; bịa trích dẫn, số hiệu văn bản pháp luật, mã sản phẩm; tóm tắt tài liệu nhưng thêm thắt chi tiết không có trong đó.
> Ví dụ: agent CSKH khẳng định "chính sách đổi trả 60 ngày" trong khi chính sách thật là 30 ngày; agent pháp lý trích một án lệ không tồn tại.

**F7**

> ### F7. Không có trí nhớ giữa các lần gọi (statelessness)
> Hiện tượng: mỗi lần gọi model là độc lập; model chỉ "biết" những gì nằm trong ngữ cảnh lần gọi đó. Khi ngữ cảnh bị cắt, nén, hoặc phiên mới bắt đầu, mọi thứ không được ghi lại đều mất.
> Biểu hiện trong agent: phiên làm việc mới làm lại từ đầu, hoặc tệ hơn, đoán sai trạng thái và làm hỏng phần đã xong [9]. Agent hỏi lại khách hàng những thông tin đã cung cấp hôm qua.

**F15**

> ### F15. Sai số tích lũy trong nhiệm vụ dài
> Hiện tượng: mỗi bước có một xác suất sai nhỏ; qua hàng chục, hàng trăm bước, xác suất cả chuỗi đều đúng giảm rất nhanh. Khả năng hoàn thành nhiệm vụ giảm theo độ dài nhiệm vụ [23].
> Biểu hiện trong agent: agent làm tốt việc 5 phút, nhưng thất bại ở việc 5 giờ; mất phương hướng, quên mục tiêu ban đầu, đi lạc sang việc phụ.

## 8. Được đụng, được đọc

- Được đụng: `D:\Zero\bo_bai\cua_a\` và `D:\Zero\phieu\bao-cao-0-9.md`.
- Được đọc: `goc\`.

## 9. Luật

- Không chạy ca nào bằng model. Chỉ chạy ở cửa A.
- Không viết code sản phẩm, không viết bộ chạy bài (lát 4.8).
- Phiên viết code sau này không được sửa tệp ở đây. Thấy ca sai thì ghi vào bàn giao, phiên viết bài sửa.

## 10. Báo cáo

Ghi vào `D:\Zero\phieu\bao-cao-0-9.md`: số ca từng loại, ca nào còn là ca mẫu, ca nào khó chấm.
