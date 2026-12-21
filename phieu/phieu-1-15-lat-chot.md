---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.15: Lát chốt: trang bài kiểm, băng một ngày, chạy trên Linux, soát NHỎ

Phần 1, lát 15 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): bài băng một ngày đổi số thành T1.38, vì T1.36 và T1.37 mới chèn trước nó.

**Đổi ngày 21/12/2026** (đường chạy nhanh, câu 262 tới 286; điều phối ghi):
- Câu 286: KHÔNG chạy bộ bài trên Linux ở lát này (máy chưa có WSL, Docker; không cài gì). Bước 2 thành dòng hoãn. Bước 3 (bài quét T1.30: bài có `D:\`, `powershell`, `\\` mà không mang nhãn `chi_windows` là đỏ) VẪN làm.
- Lệnh của Impeccable: CHỈ qua bước quét của `kiem.py`. CẤM mọi lệnh khác của nó. Đầu và cuối phiên so vân tay `C:\Users\Admin\.claude\settings.json`; lệch thì dừng.
- Thêm vào lát này các chỗ sót của lát 1.14 (bàn giao 1.14 mục 9, 10 và báo cáo phiên): (a) người được mời thấy câu "đang dùng một mã cấp lại mật khẩu": đổi cho đúng là lời mời; (b) trang tài khoản hiện chữ `chi_hoi`: thêm tên cấp trong `goi.js`; (c) trang Người và cấp: các quyền bật tắt thêm hiện có một dòng nói rõ "có hiệu lực khi phần quyền hạn làm xong" vì hôm nay chỉ được ghi vào sổ; (d) xoá thật thư mục `rieng\<người>\` khi người nghỉ tới hạn: đi qua thùng rác hay hàm xoá của `loi\kho\` (thêm loại món nếu cần), không lách bài quét T1.23.
- Mục 10 chưa chép bàn giao 1.14: đọc thẳng `phieu\ban-giao-1-14.md`.
- Dòng hoãn ghi ở lần ghi git riêng chỉ có `dung\hoan.tsv`, lời ghi `Hoan: `, `cau_cho_phep` 262 (riêng bước 2 dùng 286).

## 1. Mục tiêu

Câu 82, lời anh: "Tôi muốn không lặp lại lỗi cũ". Lát này lo phần: lát chốt: trang bài kiểm, băng một ngày, chạy trên Linux, soát NHỎ.

## 2. Kết quả phải có

- Một trang cho thấy bài nào xanh, bài nào đỏ, chạy lúc nào, mất bao lâu.
- Băng một ngày mẫu chạy được với bản giả của các phần chưa có.
- Bộ bài nhanh chạy trên Linux.
- Soát các tính năng NHỎ của nhóm 12, 30, 32, 33, 35 thuộc nền.

## 3. Làm cụ thể

1. Tính năng NHỎ: mỗi mã ghi một trong hai: đã có, ở bài nào; hoặc phần nào sẽ làm.
2. Linux: chạy trong WSL2 hoặc Docker. Chưa cài thì dừng, báo phiên điều phối xin anh.
3. Bài quét: bài nào có `D:\`, `powershell`, `\\` mà không mang nhãn `chi_windows` là đỏ.
4. Chép lại mọi bàn giao của Phần 1 thành một trang cho phiên đọc đối chiếu: có gì, thử thế nào.

**Giao diện, theo Impeccable (câu 100)**
- Chạy `impeccable context` một lần, đọc `PRODUCT.md`, `DESIGN.md`. Chế độ Operate, hướng tinh chỉnh: giữ bố cục Javis cũ, chỉ sửa chỗ rối.
- Trước khi viết: `shape`. Câu hỏi của `shape` trả lời bằng mục 4 của phiếu này; thiếu thì ghi vào bàn giao, không hỏi thẳng anh, không tự quyết.
- Viết code theo `DESIGN.md`, đọc `reference/craft-floor.md` trước khi sửa.
- Sau khi viết: `clarify` (lời tiếng Việt), `harden` (chữ dài, trống, lỗi, dấu tiếng Việt), rồi `polish`.
- Quét: `impeccable detect` trên tệp đã sửa, không lỗi mới. Ngoại lệ phải hẹp và có lý do. Không chạy `critique`, `audit`.

## 4. Câu trả lời của anh áp dụng

> 40. **Nhóm 31 và 35, Zero chạy ở đâu** (14/12): máy của anh trước, thiết kế sẵn để chuyển lên máy chủ khi phần khách và nhân viên chạy thật, không phải làm lại.

> 82. **[Đã sửa hoặc làm rõ ở câu 105] Cách làm để không lặp lỗi cũ** (14/12, 15:47, lời anh): "Tôi muốn không lặp lại lỗi cũ là vừa làm vừa eval sẽ khiến việc song song nhiều và lỗi nhiều. Gom lại công việc và eval cuối để tiến trình không bị tồn đọng, hoặc bạn hãy đề xuất cách làm hiệu quả hơn cho lần code mới này."
>     Chốt: kiểm nặng bằng model đúng 2 lần, sau phần nền và cuối cùng. Làm lần lượt một dây chuyền, không song song. Giữa chừng chỉ kiểm nhanh bằng code, không gọi model. Danh sách bài kiểm viết trước, chưa chạy.

> 90. **Chống xa rời kế hoạch** (14/12, 15:52, lời anh): "nhớ là phải có bước tách section con để không bị mất context do compact và càng ngày càng xa rời kế hoạch đề ra ban đầu và nguyên lý Agent Harness 1.0 cũng như các câu hỏi đã phỏng vấn nhu cầu của tôi nhé"

> 100. **Impeccable cho thiết kế Zero** (14/12, 17:24, lời anh): "Bên cạnh đó, cài https://github.com/pbakaus/impeccable Clone cài github này cho claude code Để áp dụng cho việc thiết kế zero"
>     - Đã cài 14/12: kỹ năng 4.13.8 (commit f62fb6983) ở `C:\Users\Admin\.claude\skills\impeccable`, 5 agent ở `.claude\agents`, bộ máy 0.1.42 ở `.impeccable\bin` đã khớp SHA-256. Tắt gửi số liệu. Chưa bật hook tự quét, chỉ bật riêng trong `D:\Zero`.

> 105. **Impeccable chấm màn chat đầu tiên** : cho, đúng một lần. Ngoại lệ của câu 82.

## 5. Đoạn Nguyên lý áp dụng

**P4**

> ## P4. Xác minh độc lập: "xong" phải được chứng minh
> Phát biểu. Không có kết quả nào được coi là hoàn thành chỉ vì model nói vậy. Mọi kết quả quan trọng phải đi qua một tín hiệu kiểm chứng độc lập với chính model đã tạo ra nó: kiểm thử tự động, quy tắc tất định, đối chiếu với nguồn, một model khác với chỉ dẫn khác, hoặc con người.
> Vì sao. Model có xu hướng tuyên bố hoàn thành sớm (F16), báo cáo dễ chịu (F12, F26), lời giải thích không đáng tin làm bằng chứng (F13), và không tự sửa được nếu thiếu tín hiệu ngoài (F14). Phản hồi thật từ môi trường mới là thứ giúp agent tiến bộ trong vòng lặp [12][13].
> Hệ quả thiết kế.
> - Mỗi nhiệm vụ có tiêu chí hoàn thành kiểm tra được (máy kiểm tra được thì càng tốt).
> - Ưu tiên kiểm chứng theo thứ tự: tất định > đối chiếu nguồn > model độc lập > con người. Con người là tài nguyên đắt nhất, dùng cho điều máy không phán đoán được.
> - Báo cáo kết quả kèm bằng chứng (kết quả kiểm thử, ảnh chụp, đường dẫn bản ghi), không chỉ lời khẳng định.
> - Người chấm (validator) không được có khả năng sửa tiêu chí chấm. Ai làm bài thì không được sửa đề (F17).

**C7.1**

> 1. Kiểm chứng cái gì, ở đâu. Không phải bước nào cũng cần kiểm chứng nặng. Kiểm chứng tại: đầu ra cuối cùng; trước mọi hành động R2, R3; ở các mốc giữa của nhiệm vụ dài; khi agent tuyên bố "xong" một việc trong danh sách.

**C7.6**

> 6. Báo cáo kèm bằng chứng. Kết quả cuối gửi người dùng gồm: điều đã làm, bằng chứng kiểm chứng, điều chưa làm được, điều chưa chắc chắn. Lỗi và ngoại lệ được nêu ở đầu, không vùi ở cuối (chống F26).

**F16**

> ### F16. Tuyên bố hoàn thành sớm
> Hiện tượng: agent kết luận nhiệm vụ đã xong khi mới làm được một phần, hoặc khi chưa kiểm chứng [9]. Một dạng liên quan là cố làm tất cả trong một lần (one-shotting), hết ngữ cảnh giữa chừng và để lại công việc dở dang.
> Biểu hiện trong agent: "Tôi đã sửa xong lỗi" nhưng chưa chạy lại kiểm thử; "Đã gửi email cho 50 khách hàng" nhưng thực tế chỉ gửi 12.

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `kiem_thu\p01\chot\` (bài mới của lát; điều phối thu hẹp 21/12 từ cả thư mục bài Phần 1 để tầng ghi không chạy cả bộ. Bài quét T1.30 đọc mọi tệp bài nhưng KHÔNG sửa tệp bài cũ: bài nào chỉ chạy trên Windows thì kê trong một danh sách ở `kiem_thu\p01\chot\`, có lý do từng dòng; phải sửa tệp bài cũ thì dừng, báo điều phối tệp và dòng)
- `kiem_thu\p01\trang_nguoi\` (bài cho các chỗ sót của lát 1.14)
- `web\trang\bai-kiem\`
- chỗ sai tìm thấy trong mọi thư mục của Phần 1
- Điều phối mở 21/12: `web\trang\` (sửa chữ, tên cấp, dòng quyền), `may_chu\duong\nguoi\`, `loi\kho\rac.py` và `loi\kho\` hàm xoá (chỉ thêm loại món phần riêng của người nghỉ), `dung\hoan.tsv` (chỉ dòng của lát 1.15), `dung\kiem.py` (chỉ nếu trang bài kiểm cần đọc kết quả chạy), `PHAN-1.md` ở gốc kho (trang chép mọi bàn giao của Phần 1, bước 4)

**Được đọc**
- `loi\hop_dong\`
- Bàn giao của các lát 1.1 tới 1.14
- `goc\tinh-nang-javis-cu.md`, mục NHỎ của năm nhóm trên

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.30: Bộ bài nhanh không có đường dẫn, lệnh nào chỉ chạy được trên Windows mà không được đánh dấu.
- T1.38: Băng một ngày mẫu: phát lại một ngày làm việc ghi sẵn bằng model giả, kết quả khớp sổ; mọi mã tính năng của phần đã có bài gắn mã.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.15`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không thêm tính năng.
- Không chạy bài nặng nào.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.14 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
