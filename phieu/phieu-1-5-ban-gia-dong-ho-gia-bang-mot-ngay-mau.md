---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.5: Bản giả, đồng hồ giả, băng một ngày mẫu

Phần 1, lát 5 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

## 1. Mục tiêu

Câu 82, lời anh: "Tôi muốn không lặp lại lỗi cũ". Lát này lo phần: bản giả, đồng hồ giả, băng một ngày mẫu.

## 2. Kết quả phải có

- Tám bản giả chạy trong bộ nhớ, và một bộ bài hợp đồng mà bản giả lẫn bản thật sau này đều phải qua.
- Đồng hồ giả, model giả, ứng dụng giả dùng chung.
- Băng một ngày mẫu và lệnh phát lại.

## 3. Làm cụ thể

1. Bản giả ở `loi\hop_dong\gia\`, mỗi cơ chế không quá 60 dòng.
2. Bộ bài hợp đồng nhận một hàm tạo cơ chế, để phần sau gọi lại với bản thật của mình.
3. Model giả: nhận danh sách câu trả lời và lời gọi công cụ soạn sẵn, phát đúng thứ tự; có kiểu treo, kiểu trả dở dang, kiểu nghe lời độc.
4. Băng: `kiem_thu\bang\ngay-mau.jsonl`, khoảng 40 sự kiện từ 6 giờ sáng tới 22 giờ: 12 tin của anh, 5 tin của Quản lý, 4 việc theo lịch, 3 webhook, 8 tin khách, 5 thẻ, 2 lần tắt máy, 1 lần mất mạng. Mỗi sự kiện có kết quả mong đợi. Phần nào chưa có thì dùng bản giả.
5. Người, shop, số trong băng là bịa. Không lấy dữ liệu thật.
6. Phiên nối 1.5b, sau phiên 1.3c và 1.4b, theo bản sửa thiết kế số 4 (`phieu\sua-thiet-ke-4-chi-tiet.md`, phần "Phiên 1.5b" và phần "Thêm từ lát 1.5"): thêm ba ca còn thiếu vào bộ bài hợp đồng (`cac_muc`, tệp Drive đính kèm trên `tin`, khuôn có `luc_bo`) và làm trọn `tao_viec` giả đọc danh sách mục; đưa ba hàm `doc_the`, `quet_han`, `chay_sau_the` về đúng giao diện và đúng luật (ai đọc được thẻ; thẻ đã bấm chạy lại theo câu 230), bỏ chỗ thế giới giả đọc thẳng kho thẻ; cấp và kết nối của công cụ trong thế giới giả lấy từ hằng `HAT_GIONG_CONG_CU`, hành động lấy từ hằng `HANH_DONG_CUA_CONG_CU`, không tự đặt; chữ của webhook không ghi thành `tin` của một khách bịa; lượt trò chuyện chỉ trả lời chữ thì sang xong bằng phiếu kiểm do code chấm; bảng ai bấm được thẻ theo luật `ai_bam` của M3 (câu 229, 231). Sửa băng thì đọc lại từng dòng `mong_doi` đã đổi và ghi vào bàn giao dòng nào đổi, vì sao.

## 4. Câu trả lời của anh áp dụng

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 82. **[Đã sửa hoặc làm rõ ở câu 105] Cách làm để không lặp lỗi cũ** (14/12, 15:47, lời anh): "Tôi muốn không lặp lại lỗi cũ là vừa làm vừa eval sẽ khiến việc song song nhiều và lỗi nhiều. Gom lại công việc và eval cuối để tiến trình không bị tồn đọng, hoặc bạn hãy đề xuất cách làm hiệu quả hơn cho lần code mới này."
>     Chốt: kiểm nặng bằng model đúng 2 lần, sau phần nền và cuối cùng. Làm lần lượt một dây chuyền, không song song. Giữa chừng chỉ kiểm nhanh bằng code, không gọi model. Danh sách bài kiểm viết trước, chưa chạy.

> 105. **Impeccable chấm màn chat đầu tiên** : cho, đúng một lần. Ngoại lệ của câu 82.

## 5. Đoạn Nguyên lý áp dụng

**P8**

> ## P8. Tất định ở nơi có thể, thiết kế cho thất bại
> Phát biểu. Phần nào của quy trình có thể viết thành quy tắc, code, hoặc biểu mẫu thì không giao cho model phán đoán. Phần nào giao cho model thì phải giả định nó có thể sai, và có đường phát hiện, giới hạn, phục hồi.
> Vì sao. Model mang tính xác suất (F21), sai số tích lũy theo số bước (F15), dùng công cụ sai (F18), mắc kẹt trong vòng lặp (F19). Mỗi bước model bị thay bằng một bước tất định là một nguồn lỗi bị loại bỏ.
> Hệ quả thiết kế.
> - Kiểm tra dữ liệu đầu vào và đầu ra theo lược đồ (schema).
> - Giới hạn ngân sách: số bước, số lần thử lại, thời gian, chi phí.
> - Phát hiện vòng lặp (cùng hành động, cùng lỗi lặp lại) và buộc đổi chiến lược hoặc dừng.
> - Điểm lưu (checkpoint) và khả năng quay lui.
> - Công cụ có thao tác an toàn mặc định (idempotent, có chế độ chạy thử).
> - Quy trình cố định thì dùng luồng công việc định sẵn (workflow); chỉ dùng vòng lặp tự do (agent) cho phần thật sự cần linh hoạt [7].

**C10.2**

> 2. Tái tạo và phát lại được. Vết phải đủ để chạy lại một nhiệm vụ cũ với harness mới và so sánh. Đây là nền móng cho C11.

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\hop_dong\gia\`
- `kiem_thu\bang\`, `kiem_thu\p01\gia\`

**Được đọc**
- `loi\hop_dong\`
- `goc\thiet-ke-zero.md` mục 2, bốn ví dụ
- `goc\thiet-ke-zero.md` mục 3, 4, 6; `phieu\sua-thiet-ke-4-chi-tiet.md`, `phieu\ban-giao-1-5.md`, `phieu\ban-giao-1-3c.md`, `phieu\ban-giao-1-4b.md` (phiên nối 1.5b)

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.15: Tám bản giả đều qua bộ bài hợp đồng; băng một ngày mẫu chạy hai lần ra cùng một kết quả.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.5`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không sửa hợp đồng. Thấy sai thì ghi vào bàn giao.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.4 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
