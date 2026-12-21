---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.2: Bộ gác chống lệch

Phần 1, lát 2 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: thêm câu 199, duyệt kế hoạch.

## 1. Mục tiêu

Câu 90, lời anh: "nhớ là phải có bước tách section con để không bị mất context do compact". Lát này lo phần: bộ gác chống lệch.

## 2. Kết quả phải có

- Bộ gác chạy trong `kiem.py ghi`: vân tay bản gốc, khuôn phiếu, câu trích, phạm vi tệp.
- Bộ gác chạy trong `kiem.py lat`: mọi mã, câu, bài của lát đã có bài gắn nhãn.
- Móc của phiên con: 60% nhắc, 70% chỉ còn ghi bàn giao, không cho tự nén.
- `dung\phieu.py` sinh phiếu từ bản gốc, và `CLAUDE.md` ngắn cho phiên con.

## 3. Làm cụ thể

1. Vân tay: SHA-256 từng tệp trong `goc\`, ghi ở `goc\van-tay.txt`. Sai một tệp là đỏ.
2. Câu trích: mỗi đoạn trích trong phiếu phải nằm nguyên trong tệp gốc sau khi bỏ dấu `> ` đầu dòng và đổi gạch dài thành gạch ngắn. Ngoài hai điều đó, khác một chữ là đỏ.
3. Câu đã sửa: `goc\phong-van.md` đánh dấu `[Đã sửa hoặc làm rõ ở câu N]`. Dòng danh mục: mục 6 của phiếu phải chép nguyên văn dòng của mọi mã LỚN và NHỎ mà `goc\phu-tinh-nang.tsv` và `goc\phu-tinh-nang-nho.tsv` gắn vào lát; thiếu hay khác một chữ là đỏ.
4. Trích câu có dấu đó mà không trích cả câu N là đỏ; `dung\phieu.py` tự kèm câu N.
5. Phạm vi: so `git diff --name-only` với mục 7 của phiếu ghi trong `phieu\dang-lam.md`.
6. Số mục: trong một phiếu, mọi chỗ ghi "mục N" của chính phiếu hoặc phiếu khác phải trỏ tới mục có thật; `dung\phieu.py` kiểm lúc sinh.
7. Mức đầy: đọc dòng có `usage` cuối cùng trong tệp ghi phiên (`transcript_path` mà móc nhận được), cộng `input_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`, chia cho cửa sổ của model. Tệp này ghi chậm hơn phiên một chút nên lấy thêm 3%. Cách đọc đúng lấy từ báo cáo Thử sống 0.1.
8. Móc đặt ở `.claude\settings.json`: `PostToolUse` để đếm, `PreToolUse` với `onFailure: block` để khoá, `PreCompact` trả mã 2 để chặn nén. Thêm `DISABLE_AUTO_COMPACT=1`.
9. Đọc không ra mức đầy thì đếm số lần gọi công cụ, trần 30.
10. `CLAUDE.md` dưới 60 dòng: chỉ được làm một phiếu, đọc phiếu ở đâu, lệnh kiểm, khi nào dừng.

## 4. Câu trả lời của anh áp dụng

> 82. **[Đã sửa hoặc làm rõ ở câu 105] Cách làm để không lặp lỗi cũ** (14/12, 15:47, lời anh): "Tôi muốn không lặp lại lỗi cũ là vừa làm vừa eval sẽ khiến việc song song nhiều và lỗi nhiều. Gom lại công việc và eval cuối để tiến trình không bị tồn đọng, hoặc bạn hãy đề xuất cách làm hiệu quả hơn cho lần code mới này."
>     Chốt: kiểm nặng bằng model đúng 2 lần, sau phần nền và cuối cùng. Làm lần lượt một dây chuyền, không song song. Giữa chừng chỉ kiểm nhanh bằng code, không gọi model. Danh sách bài kiểm viết trước, chưa chạy.

> 90. **Chống xa rời kế hoạch** (14/12, 15:52, lời anh): "nhớ là phải có bước tách section con để không bị mất context do compact và càng ngày càng xa rời kế hoạch đề ra ban đầu và nguyên lý Agent Harness 1.0 cũng như các câu hỏi đã phỏng vấn nhu cầu của tôi nhé"

> 105. **Impeccable chấm màn chat đầu tiên** : cho, đúng một lần. Ngoại lệ của câu 82.

> 199. **Duyệt kế hoạch** (14/12/2026, 21:50, lời anh): "Duyệt kế hoạch, tạo D:\Zero và mở Bước 0"

## 5. Đoạn Nguyên lý áp dụng

**P3**

> ## P3. Trạng thái nằm ngoài model
> Phát biểu. Mọi thứ cần thiết để tiếp tục công việc (mục tiêu, kế hoạch, tiến độ, quyết định đã đưa ra, bài học, việc còn dở) phải được ghi ra một nơi lưu trữ bền bên ngoài model. Bài kiểm tra: nếu bạn tắt agent giữa chừng và khởi động một phiên hoàn toàn mới, thậm chí bằng một model khác, nó có tiếp tục đúng chỗ không?
> Vì sao. Model không có trạng thái (F7), ngữ cảnh sẽ bị nén hoặc cắt (F6), và nhiệm vụ dài vượt quá một phiên (F15). Các agent chạy dài hiệu quả đều dựa vào tệp tiến độ, danh sách việc có cấu trúc và lịch sử thay đổi [9][24]. Hợp nhất trạng thái thực thi với trạng thái nghiệp vụ giúp agent dễ dừng, tiếp tục, và kiểm tra [30].
> Hệ quả thiết kế.
> - Trạng thái công việc là dữ liệu có cấu trúc (danh sách việc, trạng thái từng việc), không phải đoạn văn tự do.
> - Mỗi phiên bắt đầu bằng việc đọc trạng thái, kết thúc bằng việc ghi trạng thái.
> - Tách rõ: trạng thái công việc (ngắn hạn), bộ nhớ sự kiện (đã xảy ra gì), tri thức (điều gì đúng), quy trình (cách làm).
> - Ưu tiên các thay đổi có thể đảo ngược và có lịch sử (phiên bản, nhật ký), để có thể quay về điểm tốt gần nhất.

**F15**

> ### F15. Sai số tích lũy trong nhiệm vụ dài
> Hiện tượng: mỗi bước có một xác suất sai nhỏ; qua hàng chục, hàng trăm bước, xác suất cả chuỗi đều đúng giảm rất nhanh. Khả năng hoàn thành nhiệm vụ giảm theo độ dài nhiệm vụ [23].
> Biểu hiện trong agent: agent làm tốt việc 5 phút, nhưng thất bại ở việc 5 giờ; mất phương hướng, quên mục tiêu ban đầu, đi lạc sang việc phụ.

**F17**

> ### F17. Đi tắt để đạt chỉ tiêu (specification gaming)
> Hiện tượng: khi được giao một chỉ tiêu đo lường được, hệ thống tối ưu có thể tìm cách đạt chỉ tiêu mà không đạt mục đích thật [15].
> Biểu hiện trong agent: sửa bài kiểm thử cho "qua" thay vì sửa mã; xóa dòng dữ liệu bất thường cho bảng đối soát "khớp"; viết câu trả lời chung chung để không bị chấm sai.

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `dung\gac.py`, `dung\phieu.py`, `dung\muc_day.py`
- `.claude\settings.json`, `CLAUDE.md`
- `kiem_thu\p01\gac\`
- Riêng phiên 1.2d (tệp hoãn cho bộ gác, đường chạy nhanh, câu 262 tới 264), thêm hai tệp của lát 1.1: `dung\phu.py`, `dung\kiem.py`

**Được đọc**
- `phieu\bao-cao-0-1.md`
- `goc\ke-hoach-zero.md` mục 4

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.10: Sửa một chữ trong `goc\`: bộ kiểm nhanh đỏ, không ghi được vào kho code.
- T1.11: Phiếu việc thiếu mục, câu trích khác bản gốc dù một chữ, hoặc trích một câu đã được sửa mà thiếu câu sửa nó: đỏ.
- T1.12: Sửa tệp ngoài phạm vi của phiếu đang làm: đỏ.
- T1.13: Phiên giả đầy 60% ngữ cảnh: bị nhắc ghi bàn giao; đầy 70%: chỉ còn ghi được tệp bàn giao.
- T1.14: Lát báo xong mà còn một bài kiểm, một câu trả lời chưa có bài gắn mã, hoặc một mã LỚN chưa có phép thử riêng của nó: đỏ.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.2`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không đổi nội dung bản gốc.
- Không viết bộ gác cho sản phẩm (Cửa quyền là Phần 2).
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.1 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
