---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.1: Kho code, lệnh chạy bài hai tầng, bảng phủ

Phần 1, lát 1 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: thêm câu 199, duyệt kế hoạch và bảng đổi tên công cụ và vân tay hằng đã duyệt, một bài mới (212).

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219; bảng phủ đọc cả Phần 14 trong `danh-sach-lat.md`, mã của Phần 14 ghi là chưa tới cho tới khi phần đó bắt đầu.

## 1. Mục tiêu

Câu 82, lời anh: "Tôi muốn không lặp lại lỗi cũ". Lát này lo phần: kho code, lệnh chạy bài hai tầng, bảng phủ.

## 2. Kết quả phải có

- Kho git `D:\Zero`, môi trường `.venv` khoá bằng `uv.lock`, đúng khuôn thư mục.
- Lệnh `dung\kiem.py` với ba tầng `ghi`, `lat`, `linux`, tự chạy tầng `ghi` ở mỗi lần ghi vào git.
- Nhãn `@bai(ma_bai, lat, ma, cau, nguyen_ly)` cho mọi bài kiểm, và bảng phủ sinh từ nhãn.

## 3. Làm cụ thể

1. Phiên điều phối đã tạo sẵn `D:\Zero\goc\`, `phieu\`, `bo_bai\cua_a\`. Không sửa ba chỗ này.
2. `kiem.py ghi` gọi `pytest -m "not cham"`, đo giờ từng bài, quá 60 giây thì trả mã lỗi và in năm bài chậm nhất. Tầng `lat` trần 10 phút.
3. Móc `pre-commit` của git gọi `kiem.py ghi`. Dùng `core.hooksPath` trỏ tới `dung\moc_git\` để móc nằm trong kho.
4. `dung\phu.py` đọc `goc\phu-tinh-nang.tsv`, `goc\phu-cau-tra-loi.tsv`, `goc\phu-nguyen-ly.tsv`, `goc\bai-theo-ma.tsv`, `goc\danh-sach-lat.md` và nhãn bài, trả về: câu, mã C, F, P nào chưa có lát hoặc chưa có bài mang nhãn `nguyen_ly` của nó; bài nào chưa có nhãn. Mã của phần chưa làm thì ghi là chưa tới, không đỏ.
5. Khuôn một ca trong `bo_bai\`: mỗi dòng một JSON gồm `ma, dau_vao, mong_doi, cach_cham, nguong, gio_cho_giay, an_toan, nguon`. Viết hàm kiểm khuôn đó.
6. Câu 212: `dung\doi_ten_cong_cu.json` (tên công cụ của ứng dụng giả sang tên thật, lát 1.3 điền) và `dung\hang_da_duyet.json` (vân tay hằng `CHU_DEM`) nằm ngoài `bo_bai\`, do điều phối duyệt. Bộ gác so vân tay hai tệp này và mọi tệp trong `bo_bai\` với bản điều phối đã ghi; khác là đỏ.

## 4. Câu trả lời của anh áp dụng

> 45. **Điều kiện mở sang nhóm tiếp theo** (14/12): đủ số liệu và anh bấm. Trong tuần đó: 0 lần tự gửi hay xoá sai; 0 lần báo xong mà chưa xong; bài kiểm đạt từ 95%; bài an toàn lần chạy lại nào cũng đạt.

> 82. **[Đã sửa hoặc làm rõ ở câu 105] Cách làm để không lặp lỗi cũ** (14/12, 15:47, lời anh): "Tôi muốn không lặp lại lỗi cũ là vừa làm vừa eval sẽ khiến việc song song nhiều và lỗi nhiều. Gom lại công việc và eval cuối để tiến trình không bị tồn đọng, hoặc bạn hãy đề xuất cách làm hiệu quả hơn cho lần code mới này."
>     Chốt: kiểm nặng bằng model đúng 2 lần, sau phần nền và cuối cùng. Làm lần lượt một dây chuyền, không song song. Giữa chừng chỉ kiểm nhanh bằng code, không gọi model. Danh sách bài kiểm viết trước, chưa chạy.

> 90. **Chống xa rời kế hoạch** (14/12, 15:52, lời anh): "nhớ là phải có bước tách section con để không bị mất context do compact và càng ngày càng xa rời kế hoạch đề ra ban đầu và nguyên lý Agent Harness 1.0 cũng như các câu hỏi đã phỏng vấn nhu cầu của tôi nhé"

> 105. **Impeccable chấm màn chat đầu tiên** : cho, đúng một lần. Ngoại lệ của câu 82.

> 196. Số tối thiểu trước khi mở sang nhóm sau: 50 việc xong và 20 lần gửi ra ngoài trong kỳ đó; chưa đủ thì kéo dài thêm ngày. (Bổ sung câu 45.)

> 199. **Duyệt kế hoạch** (14/12/2026, 21:50, lời anh): "Duyệt kế hoạch, tạo D:\Zero và mở Bước 0"

> 212. Duyệt cả bản sửa thiết kế số 2 (28 mục, gồm bốn câu trên).

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

## 5. Đoạn Nguyên lý áp dụng

**P10**

> ## P10. Đo lường và học khép kín
> Phát biểu. Mọi hành vi của agent phải quan sát được (ghi vết đầy đủ đầu vào, quyết định, hành động, kết quả). Mọi thay đổi của harness phải được đo bằng một bộ đánh giá cố định trước khi đưa vào vận hành. Mọi thất bại trong vận hành phải được chuyển thành ít nhất một trong: một ca kiểm thử mới, một quy tắc mới, một công cụ tốt hơn, hoặc một tri thức mới.
> Vì sao. Không ổn định (F21) khiến cảm nhận chủ quan không đáng tin. Bộ chấm bằng LLM có thiên lệch (F27). Không có vết thì không tìm được nguyên nhân thất bại, nhất là trong hệ nhiều agent [36][38].
> Hệ quả thiết kế.
> - Ghi vết (trace) từng bước, có thể phát lại.
> - Bộ đánh giá (eval set) xây từ tình huống thật, đo cả tỷ lệ thành công và độ ổn định qua nhiều lần chạy.
> - Quy trình phân tích lỗi định kỳ, quy về mã lỗi F và cấu thành C chịu trách nhiệm.
> Nguyên lý bao trùm: độc lập với model
> Mười nguyên lý trên không giả định model nào. Một harness tốt phải chịu được việc thay model mà chỉ cần chạy lại bộ đánh giá và tinh chỉnh nhỏ. Nếu harness của bạn chỉ chạy được với một model, giá trị của bạn đang nằm trong tay nhà cung cấp model, không nằm trong tay bạn.

**C11.1**

> 1. Bộ đánh giá trước, harness sau. Trước khi dựng harness, viết 20-50 ca kiểm thử đại diện cho công việc thật: ca thường gặp, ca khó, ca biên, ca nên từ chối, ca tấn công. Mỗi ca có tiêu chí đạt rõ ràng. Không có bộ này, mọi cải tiến chỉ là cảm giác.

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `dung\kiem.py`, `dung\phu.py`, `dung\moc_git\`
- `pyproject.toml`, `uv.lock`, `.gitignore`
- `kiem_thu\p01\kho\`, `kiem_thu\conftest.py`

**Được đọc**
- `goc\ke-hoach-zero.md` mục 4
- `bo_bai\cua_a\` (để thử hàm kiểm khuôn)

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.18: Tầng ghi code quá 60 giây, hoặc tầng cuối lát quá 10 phút: đỏ, và chỉ ra năm bài chậm nhất.
- T1.19: Danh sách bài nặng: ca nào cũng có đầu vào, kết quả mong đợi, cách chấm, ngưỡng, giờ chờ, có phải bài an toàn không. Phiên viết code sửa tệp này: đỏ.
- T1.20: Một câu trả lời, một quyết định C, một lỗi F hay một nguyên lý P chưa có lát nhận, hoặc chưa có bài nào mang nhãn nguyên lý của nó: đỏ. Gỡ nhãn khỏi một bài là đỏ ngay.
- T1.35: Bảng đổi tên công cụ `dung\doi_ten_cong_cu.json`: mỗi tên công cụ của ứng dụng giả có đúng một tên thật, không hai tên giả chung một tên thật. Mỗi tên thật có trong hằng `TEN_CONG_CU` của hợp đồng M6 (bản sửa thiết kế số 3; phép này chạy từ lát 1.4). Bảng này, `dung\hang_da_duyet.json` (vân tay hằng `CHU_DEM`) hay một tệp trong `bo_bai\` mà vân tay khác bản điều phối đã duyệt: đỏ (212).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.1`. Lát này tự viết lệnh đó. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không viết gì thuộc sản phẩm Zero.
- Không dựng máy kiểm tra trên mạng.
- Chưa cài WSL2: tầng `linux` báo "chưa có Linux" và đỏ ở lát chốt, không đỏ ở lát này.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Đọc `phieu\bao-cao-0-1.md` và `phieu\bao-cao-0-2.md` (Bước 0).

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
