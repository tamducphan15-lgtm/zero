---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.3: Hợp đồng M1 tới M4

Phần 1, lát 3 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trường mới của câu 200, 202, 203 ở bước 9 và hằng cửa vào chung, trạng thái mục việc, thẻ sửa luật, thiếu mức ứng dụng là chưa nối (208, 212).

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 218, 219, 220; bước 11 thêm hợp đồng cho ngăn, để Phần 14 không phải sửa hợp đồng.

## 1. Mục tiêu

Câu 48: "tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm)". Lát này lo phần: hợp đồng M1 tới M4.

## 2. Kết quả phải có

- Kiểu dữ liệu và chữ ký hàm của M1 Sổ người, M2 Cửa quyền, M3 Thẻ hỏi, M4 Sổ việc.
- Hàm kiểm ở cả hai đầu: bên gửi và bên nhận.

## 3. Làm cụ thể

1. Viết đúng trường ở mục 6 của trang Nền kỹ thuật. Không thêm, không bớt, không đổi tên.
2. Những chỗ đã gộp phải có ngay từ lát này, vì sau đây hợp đồng khoá: `canh` cho mọi kiểu canh; `viec.hoi_thoai` thay bảng hẹn báo khách; hai cột `loc` trong `goi_y`; không bảng mục tiêu riêng; bốn bảng ngăn riêng dùng đồng hồ của Sổ việc; `tinh_hinh_viec` là hàm đọc duy nhất.
3. `bang_chung` là kiểu con trỏ ba loại, không phải chuỗi chữ. Kiểu dữ liệu không cho gán chữ tự do.
4. `dem_dung` là bộ đếm duy nhất cho khuôn, đơn, lịch, shop mới, bậc model; không kiểu nào khác có ô đếm. Mức 0 và bậc model không cần người bấm; các loại còn lại phải đủ và có người bấm. `ranh_gioi` là ba danh sách, bắt buộc với mọi việc.
5. `khuon.kieu_noi_dung` bắt buộc. Viết luôn hàm `khuon_con_hieu_luc(khuon, tinh_trang)` trả về đúng hay sai kèm điều còn thiếu.
6. Dùng `dataclass(frozen=True)` và một hàm `kiem(ban_ghi)` mỗi kiểu; không thêm thư viện.
7. Mỗi hợp đồng có số bản. Sai số bản là từ chối, có lời nói rõ bản nào.
8. Mỗi cơ chế một tệp: `m1_nguoi.py`, `m2_quyen.py`, `m3_the.py`, `m4_viec.py`. Giao diện là `Protocol` để bản giả và bản thật cùng theo.
9. Trường thêm ngày 15/12/2026 (câu 200, 202, 203): `cua_vao.bo_nao_dang_chon` và bảng `nhom_zalo_bot` cho Zalo Bot dùng chung, một nhóm đúng một bộ não; `the.hoi_thoai` để code đặt hạn thẻ (gắn cuộc chat khách thì nhắc 15 phút, hết 2 giờ; còn lại 4 giờ, 24 giờ); `lan_chay.ly_do_ket_thuc` đọc từ lý do kết thúc thật của Claude Code, không từ chữ thành công.
10. Trường thêm theo bản sửa thiết kế số 2 (câu 208, 212): hằng `CUA` ở `loi\hop_dong\cua.py` là danh sách cửa vào duy nhất; `muc_viec.trang_thai` đúng năm giá trị; `the.loai` thêm `sua_luat` bắt buộc nguyên văn luật cũ và đúng hai phương án; bộ não thiếu dòng `muc_ung_dung` cho một ứng dụng là chưa nối. Lập bảng đổi tên `dung\doi_ten_cong_cu.json` từ 74 tên công cụ của ứng dụng giả, đưa điều phối duyệt.
11. Hợp đồng cho ngăn (câu 219, 220): hằng `NGAN` và bảng `NGAN_CHO` ở `loi\hop_dong\ngan.py` đúng như mục 3 và 6 trang Nền kỹ thuật, `chung` là tên duy nhất chạy được trước Phần 14; `goi.ngan` chỉ nhận tên trong hằng; bảng `kiem_ngan` và chữ ký `ngan_da_xong() -> bool`; `tinh_trang.co_ngan` do code đặt, không ai truyền vào; kết quả `ChuaMo` của `nhan_dien`; giao diện `TuThuNgan` (kết quả tự thử ngăn của lần khởi động: đạt, không đạt, chưa có) và giao diện chạy `chay(ngan, loai_luot, ...)` dạng `Protocol`. Chỉ khai, không viết cách chạy ở ngăn nào.

## 4. Câu trả lời của anh áp dụng

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 200. Duyệt bản sửa thiết kế số 1 (`D:\Zero\phieu\sua-thiet-ke-1.md`, tám điểm làm chặt cửa quyền theo phiếu 0.1, 0.1b).

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 203. Thẻ duyệt liên quan tới khách: nhắc sau 15 phút, hết hạn sau 2 giờ; quá hạn thì báo Quản lý và xin lỗi khách, hẹn người liên hệ. Thẻ khác giữ câu 51. (Làm rõ câu 51.)

> 208. [Đã sửa hoặc làm rõ ở câu 216] Lời trong chat trái luật đã lưu (ví dụ luật "không giảm quá 10%", anh nói "giảm 15% cho chị Lan"): Zero mở thẻ sửa luật in nguyên văn luật cũ, hỏi đổi luật luôn hay chỉ ngoại lệ lần này; anh bấm. Lời trong chat không tự đè luật. (Mục 9.)

> 212. Duyệt cả bản sửa thiết kế số 2 (28 mục, gồm bốn câu trên).

> 216. [Đã sửa hoặc làm rõ ở câu 218] Người không đặt luật mà nói trái luật đã lưu (ví dụ Thành viên đòi giảm 15% khi luật Quản lý đặt là 10%): Zero từ chối, nói rõ luật; người đó được nút xin Quản lý duyệt ngoại lệ. Chỉ người đặt luật, Quản lý hoặc anh mới được thẻ sửa luật. (Làm rõ câu 208.)

> 218. Thành viên xin ngoại lệ với luật do chính anh đặt: anh duyệt. Luật của ai thì người đó duyệt ngoại lệ. (Làm rõ câu 216.)

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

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

**P9**

> ## P9. Đơn giản tối thiểu đủ
> Phát biểu. Bắt đầu với kiến trúc đơn giản nhất có thể giải quyết vấn đề, và chỉ thêm thành phần (thêm công cụ, thêm bước, thêm agent) khi có bằng chứng đo lường rằng nó cải thiện kết quả [7].
> Vì sao. Mỗi thành phần thêm vào là thêm token, thêm điểm hỏng, thêm khó quan sát. Hệ đa agent đặc biệt dễ đổ vỡ phối hợp (F25) và tốn kém [6][11][22]. Nhiều công cụ trùng lặp làm tăng lỗi chọn công cụ (F18) [10].
> Hệ quả thiết kế.
> - Thứ tự ưu tiên: một lần gọi model với ngữ cảnh tốt → luồng công việc cố định nhiều bước → một agent với vòng lặp → nhiều agent.
> - Ít công cụ nhưng mỗi công cụ làm trọn một việc có ý nghĩa nghiệp vụ.
> - Dùng đa agent khi công việc thật sự song song được, tách biệt được, và giá trị đủ lớn để bù chi phí [11].

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\m2_quyen.py`, `loi\hop_dong\m3_the.py`, `loi\hop_dong\m4_viec.py`, `loi\hop_dong\chung.py`
- `kiem_thu\p01\hop_dong\`
- `loi\hop_dong\ngan.py`
- `loi\hop_dong\cua.py`
- `dung\doi_ten_cong_cu.json` (lập xong thì dừng, điều phối duyệt rồi mới ghi vân tay; không sửa `dung\van_tay_duyet.txt`)
- `loi\__init__.py`, `loi\hop_dong\__init__.py`

**Được đọc**
- `goc\thiet-ke-zero.md` mục 3 và 4

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.21: Hợp đồng M1 tới M4: dữ liệu thiếu trường, sai kiểu, sai số bản bị từ chối ở cả hai đầu; cửa vào ngoài hằng `CUA`, trạng thái mục việc ngoài năm giá trị, thẻ sửa luật thiếu nguyên văn luật cũ cũng bị từ chối (212); ngăn ngoài hằng `NGAN` cũng bị từ chối (219).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.3`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không viết bản giả (lát 1.5), không viết bản thật.
- Không thêm cơ chế thứ chín.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.2 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
