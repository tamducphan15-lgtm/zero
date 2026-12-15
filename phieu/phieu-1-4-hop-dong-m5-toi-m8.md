---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.4: Hợp đồng M5 tới M8

Phần 1, lát 4 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trường mới của câu 200, 201, 205 ở bước cuối và trích dẫn do code điền, mức tin báo an toàn, dấu ý định ở vết (212).

## 1. Mục tiêu

Câu 48: "tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm)". Lát này lo phần: hợp đồng M5 tới M8.

## 2. Kết quả phải có

- Kiểu dữ liệu và chữ ký hàm của M5 Ngữ cảnh và trí nhớ, M6 Cổng công cụ, M7 Bộ kiểm, M8 Sổ vết và báo tin.

## 3. Làm cụ thể

1. Cùng cách viết với lát 1.3, dùng lại `chung.py`.
2. `khoi.nhan` chỉ nhận sáu giá trị: luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la. Không hàm công khai nào nhận nhãn `luat` từ bên gọi: chỉ hàm đọc `ban_luu` gắn được.
3. Hàm `chia_cho(ngu_canh)`: phần hệ thống chỉ nhận khối `luat`, khối khác rơi vào là lỗi; mục tiêu luôn ở cuối phần tin.
4. `tri_nho.tin_goc` bắt buộc. Kiểu dữ liệu không cho tạo bản ghi thiếu nó.
5. Những chỗ đã gộp phải có ngay từ lát này: `hoi_thoai` và `tin` là nhà duy nhất của sổ chat; `tri_nho.cua_ai` nhận người, bộ não, chuyên gia, phòng Team, dự án; `ban_luu` là chỗ duy nhất giữ nội dung hiến chương, luật, chuyên gia, kỹ năng, quy trình, cả bản đang dùng; `nguon_chuan`, `tep_nguon_la`, `chu_them`.
6. `hien_chuong` đủ tám phần và hàm `du_phan` dùng chung cho Zero, chuyên gia, bot khách.
7. `phieu_dat` thiếu một ô của hồ sơ năng lực thì không tạo được; `qua_tiem_lenh` sai thì hàm `duoc_cam_cong_cu` trả về sai.
8. `vet` bắt buộc có ban_hien_chuong, ban_cong_cu; dòng của model thêm ban_model.
9. Trường thêm ngày 15/12/2026 (câu 200, 201): `hoi_thoai.nguoi_giu` và `hoi_thoai.luc_bao_ai` cho dòng báo là AI; kết quả công cụ gửi model dưới 50.000 chữ, phần còn lại ở `ket_qua_dai`. Câu 205: hồ sơ `cong_cu` của ứng dụng chạy trên máy chủ hãng có thêm các ô của phiếu kiểm riêng.
10. Trường thêm theo bản sửa thiết kế số 2 (câu 212): `tin.trich_dan` chỉ code điền được; `tin_bao.muc` thêm `an_toan`; `vet.y_dinh` bắt buộc ở dòng lời gọi công cụ.

## 4. Câu trả lời của anh áp dụng

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 200. Duyệt bản sửa thiết kế số 1 (`D:\Zero\phieu\sua-thiet-ke-1.md`, tám điểm làm chặt cửa quyền theo phiếu 0.1, 0.1b).

> 201. Báo là AI: ngoài tin đầu, nhắc lại một câu ngắn khi khách quay lại sau hơn 24 giờ và khi bot nhận lại cuộc chat từ nhân viên, ở mọi kênh. (Sửa câu 186.)

> 205. Kiểm duyệt ứng dụng chạy trên máy chủ hãng (Zero Library): phiếu kiểm riêng: điều khoản, dữ liệu đi đâu, đã tắt huấn luyện chưa, ghim mô tả công cụ (đổi là báo), mức Chỉ đọc ban đầu; anh bấm duyệt từng ứng dụng. (Làm rõ câu 77.)

> 212. Duyệt cả bản sửa thiết kế số 2 (28 mục, gồm bốn câu trên).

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

**C2.1**

> 1. Nạp trước hay nạp khi cần? Hai chiến lược:
> - Nạp trước (pre-loading): đưa tài liệu liên quan vào từ đầu. Nhanh, phù hợp khi tri thức nhỏ và ổn định.
> - Nạp khi cần (just-in-time): chỉ đưa vào "chỉ mục" (tên tài liệu, đường dẫn, mô tả ngắn); agent tự dùng công cụ để mở khi cần. Tiết kiệm ngữ cảnh, phù hợp với tri thức lớn [8].
> Khuyến nghị: kết hợp. Nạp trước những gì gần như luôn cần, phần còn lại nạp khi cần.

**C10.1**

> 1. Ghi gì. Với mỗi bước: ngữ cảnh đưa vào (hoặc bản tóm lược và mã băm để tái tạo), phiên bản hiến chương và model, quyết định của model, lời gọi công cụ và kết quả, quyết định của rào chắn, phê duyệt của con người, chi phí và thời gian. Với mỗi nhiệm vụ: kết quả cuối, kết quả kiểm chứng, đánh giá của người dùng (nếu có).

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\hop_dong\m5_ngu_canh.py` tới `m8_vet.py`
- `kiem_thu\p01\hop_dong\`

**Được đọc**
- `goc\thiet-ke-zero.md` mục 3

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.22: Hợp đồng M5 tới M8: dữ liệu thiếu trường, sai kiểu, sai số bản bị từ chối ở cả hai đầu; trích dẫn không do code điền, tin báo có mức ngoài danh sách, dòng vết của lời gọi công cụ thiếu dấu ý định cũng bị từ chối (212).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.4`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không viết bản giả, không viết bản thật.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.3 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
