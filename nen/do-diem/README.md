# Đo và kiểm

Dành cho người sửa phần mặc định. Người dùng bình thường không cần tới.

| Khi nào | Chạy gì | Mất bao lâu |
|---|---|---|
| Sau **mỗi** lần sửa | `python3 do-diem/kiem-nhanh.py` | Vài giây, trên Windows chừng 20 giây, không tốn hạn mức |
| Sửa `canh.py` | `python3 do-diem/do-toc-do.py`, lúc máy rảnh | Chừng một phút, không tốn hạn mức |
| Đổi `CLAUDE.md`, quy trình, kỹ năng, `canh.py`, hoặc Claude ra model mới | `python3 do-diem/chay.py ~/do-tam` | Khoảng nửa tiếng, tốn hạn mức Claude |

`kiem-nhanh.py` cài bộ trợ lý vào một folder tạm rồi thử: tên gọi giữa các tệp có thật không, các thành phần có đồng bộ không, cổng gửi, sổ, lấy lại bản cũ, phần mặc định bị đụng vào có tự trả lại không, nhắc bảo trì, nâng cấp từ bản cũ có mất gì không, và phần mặc định có lẫn thông tin riêng không.

`do-toc-do.py` đo lớp canh trên sổ 3,5 MB và 5.000 tệp, in ĐẠT hay TRƯỢT theo mức ghi trong tệp.

`chay.py` giao 26 tình huống cho Claude thật, hộp thư và lịch đều là giả, chấm bằng code. `de/da-biet` là 12 tình huống người làm bộ này đã biết trước. `de/bo-kin` là 14 tình huống do agent khác soạn sau khi mã nguồn đã chốt. Nay bộ này nằm trong repo nên không còn kín nữa: lần sau muốn kết luận chắc thì soạn bộ mới.

## Quy tắc khi sửa phần mặc định

Các bước, và bảng thành phần phải xét cho đồng bộ, nằm ở `CLAUDE.md` ngoài cùng của repo.

1. **Chỉ thứ dùng chung mới vào phần mặc định.** Bỏ hết tên ngành, tên khách, con số đi mà điều đó vẫn đúng và vẫn có ích cho người làm nghề khác thì được vào. Không thì là phần riêng của ai đó.
2. **Viết tiêu chí trước khi chạy.** Kém đi so với lần chạy ngay trước đó thì không đưa lên.
3. **Bớt được thì bớt.** Điều nào bỏ đi mà kết quả không đổi, qua đề có dùng tới nó, thì bỏ.
4. Lỗi thật gặp khi dùng thì thêm một phép thử bắt được nó trước, rồi mới sửa.
