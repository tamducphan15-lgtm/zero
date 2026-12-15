---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.6: Kho dữ liệu, cấu hình, kho khoá

Phần 1, lát 6 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219; kho khoá theo đúng tài khoản chạy lõi, một bài mới T1.36.

## 1. Mục tiêu

Câu 11: "tách hẳn, kín hoàn toàn". Lát này lo phần: kho dữ liệu, cấu hình, kho khoá.

## 2. Kết quả phải có

- Hàm mở kho bắt buộc có `NguCanhNguoi`: kho hệ thống, sổ của một bộ não, ngăn riêng của một người.
- Ghi không mất khi đứt giữa chừng; cấu hình giữ ba bản gần nhất.
- Kho khoá đã mã hoá.
- Kho khoá, tệp chìa, `khoa_tai_may` và thư mục dữ liệu chỉ cho tài khoản chạy lõi.

## 3. Làm cụ thể

1. Một tệp SQLite cho mỗi bộ não, theo sơ đồ ở mục 2 trang Nền kỹ thuật. Mở với WAL, `foreign_keys=ON`, `busy_timeout`.
2. Đổi khuôn kho bằng tệp đánh số trong `loi\kho\doi\`, chạy lúc mở, sao một bản trước khi đổi.
3. Cấu hình: ghi tệp tạm cạnh nó, `fsync`, rồi `os.replace`. Đọc hỏng thì lùi về bản gần nhất còn đọc được và báo; cả ba hỏng thì dừng, không bao giờ trả cấu hình trống.
4. Kho khoá: thiếu thư viện hay thiếu chìa thì từ chối lưu. Javis cũ cất dạng chữ thường khi thiếu chìa, không mang phần đó.
5. Đường dẫn dùng `pathlib`. Không viết cứng `D:\`.
6. Một tài khoản (câu 219): chìa giữ bằng DPAPI của tài khoản chạy lõi, phạm vi người dùng hiện tại; trên Linux là tệp quyền 600. Mỗi lần mở kho, đọc quyền tệp của `khoa.sqlite`, tệp chìa, `khoa_tai_may` và thư mục dữ liệu: có ai ngoài tài khoản đó, SYSTEM và nhóm quản trị thì không mở, báo anh. Lúc này chỉ có một tài khoản; ngăn ở Phần 14 là tài khoản khác, không giải được chìa, nên không phải sửa gì ở đây.

## 4. Câu trả lời của anh áp dụng

> 11. **Bộ não có thấy dữ liệu của nhau không** (13/12): tách hẳn, kín hoàn toàn; chỉ anh hỏi chéo được từ bộ não của anh. Không có kho dùng chung (anh đã thấy lựa chọn đó và không chọn).

> 40. **Nhóm 31 và 35, Zero chạy ở đâu** (14/12): máy của anh trước, thiết kế sẵn để chuyển lên máy chủ khi phần khách và nhân viên chạy thật, không phải làm lại.

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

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

**P6**

> ## P6. Ranh giới tin cậy và quyền tối thiểu
> Phát biểu. Harness phải phân biệt rõ ai được ra lệnh (người dùng hợp lệ, người vận hành) và cái gì chỉ là dữ liệu (nội dung web, email, tài liệu, kết quả công cụ). Mỗi agent chỉ được cấp đúng những quyền tối thiểu cần cho công việc, và không bao giờ đồng thời giữ cả ba yếu tố của bộ ba chết người mà không có kiểm soát [21].
> Vì sao. Model không tách được kênh lệnh và kênh dữ liệu (F22), có thể bị lợi dụng để rò rỉ dữ liệu (F23), và có thể hành động ngoài ý muốn dưới áp lực mục tiêu (F24). Danh sách OWASP xếp tiêm lệnh và cấp quyền quá mức (excessive agency) vào nhóm rủi ro hàng đầu [16].
> Hệ quả thiết kế.
> - Đánh dấu nguồn gốc mọi nội dung vào ngữ cảnh (tin cậy hay không tin cậy).
> - Quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly), không chỉ bằng chỉ dẫn trong prompt.
> - Khi agent đã tiếp xúc nội dung không tin cậy, thu hẹp quyền của các bước sau (đặc biệt là quyền gửi ra ngoài).
> - Bí mật (mật khẩu, khóa API) không bao giờ đi vào ngữ cảnh của model.

**C8.3**

> 3. Bí mật nằm ngoài ngữ cảnh. Mật khẩu, khóa API, token không bao giờ đi vào prompt hay kết quả công cụ. Công cụ tự lấy thông tin xác thực từ kho bí mật khi thực thi.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 32.36 | LỚN | Tệp cấu hình chống mất và chống ghi đè trống | Cấu hình ghi nguyên tử (ghi tệp tạm rồi thay) kèm bản .bak của bản tốt trước đó. Tệp đọc hỏng thì giữ lại bản hỏng để cứu tay, đọc lại tối đa 6 lần (phần mềm diệt virus hay khoá tệp thoáng qua trên Windows), rồi dùng .bak; không đọc được cả hai thì KHÔNG coi là máy mới (để giao diện không hiện lại trình cài đặt và lần lưu kế tiếp không xoá tài khoản, model, kênh). Cấu hình trống đè lên máy đã cài đặt bị từ chối. Khoá mã hoá bí mật bị lệch (mất tệp khoá) thì giá trị đã mã hoá không bị ghi rỗng đè, và log báo to những trường nào không giải mã được. | đang bật | config.py _doc_file_settings, _ghi_nguyen_tu, _chan_ghi_trang, _giu_secret_khong_giai_duoc |
| 35.69 | LỚN | Khoá độc quyền, từ chối tên bộ não lạ, so định danh theo đích đến | Mọi đường ghi tự động (học, curator, đồng bộ) phải giành khoá tệp .javis-learn.lock của bộ não, tránh đụng nhau giữa các tiến trình kể cả script sao lưu ngoài; tệp khoá không bao giờ đi theo xuất hay sao lưu. Tên bộ não không biết (không phải brain, thư mục trong brains, đường dẫn thư mục thật, hay mã vùng đã đăng ký) trả lỗi 404 ở mọi API HTTP và mọi cửa nội bộ (Kanban, nhắc việc, vòng lặp, webhook, đội, bot) thay vì âm thầm chạy trong bộ não mặc định; mỗi bộ não tạo hay nhập mới được cấp mã vùng trong sổ; không có sổ Harness thì không đổi gì. Cùng một bộ não có nhiều cách gọi (tên ngắn brain, đường dẫn tuyệt đối, path:...): bộ lọc bot, việc, bản ghi so theo đường dẫn thật chứ không so chuỗi, và bộ não không tồn tại không bị gộp vào mặc định. | đang bật | server/git_brain.py:1359-1426; harness_brain.py; brain_ident.py |
| 30.20 | LỚN | Mã hoá khoá bí mật lưu trên đĩa | API key, token bot, token GitHub trong cài đặt được mã hoá bằng khoá riêng của máy; mất tệp khoá thì phải nhập lại. Có dòng báo lớn lúc khởi động nếu có khoá không giải mã được. Mọi khoá và bí mật của kết nối lưu mã hoá trong kho kết nối; thông tin đăng nhập riêng của dịch vụ nằm ở thư mục connector-home. | đang bật | secrets_store.py; config.py _SECRET_PATHS, secret_paths_hong; mcp_store.py |
| 04.32 | NHỎ | Sao lưu kho nhóm trước khi nâng cấp | Lần đầu bản mới gặp kho nhóm cũ cần thêm cột hay bảng, kho được chép nguyên thành file .pre-0.140.0, .pre-0.154.0, .pre-0.283.0 (bản đã có thì không ghi đè, kho mới tinh không chép). Có công cụ khôi phục khi Javis đã tắt. | đang bật | team_migration.py; team_quality.py |

**Đọc kèm**
- 04.32: sao một bản trước khi đổi khuôn kho

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\kho\`
- `kiem_thu\p01\kho_du_lieu\`

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, hàng 30.20

**Code cũ để tham khảo**
- `server/config.py:622-745`: đọc, ghi tệp nguyên vẹn, có bản dự phòng
- `server/secrets_store.py:17-95`: mã hoá, chỉ lấy ý của `encrypt_required` (dòng 80)

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.8: Tệp cấu hình hỏng: dùng bản gần nhất, không về trống, không mở quyền.
- T1.16: Mở bất kỳ kho nào mà không đưa ra người đang dùng: không mở được.
- T1.36: Kho khoá, tệp chìa, `khoa_tai_may` và thư mục dữ liệu: quyền tệp cho thêm bất kỳ ai ngoài tài khoản chạy lõi, SYSTEM và nhóm quản trị (ví dụ Everyone, Users, Authenticated Users, một tài khoản lạ) thì lõi không mở kho, báo anh. Chìa giữ bằng DPAPI của đúng tài khoản đó, không nằm cạnh dữ liệu ở dạng đọc được. Chép `khoa.sqlite` sang chỗ khác mà không có chìa: không giải được khoá nào (219).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.6`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa làm sao lưu (Phần 13).
- Không đọc dữ liệu thật của Javis cũ.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.5 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
