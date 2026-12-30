# Đo bằng model thật

Trả lời một câu hỏi: người không biết AI dùng Zero có được kết quả như người thạo AI không.

```
uv run --locked python do-diem/chay.py <folder tạm> --nhom moi,thao,zero --lan 3
```

| Nhóm | Lời nhờ | Hệ |
|---|---|---|
| `moi` | cụt, của người mới | Claude Code thường |
| `thao` | kỹ, của người thạo AI | Claude Code thường |
| `zero` | cụt | Zero, qua đường web. `--zero <cây mã>` để đo một bản khác |
| `nen` | cụt | Zero với thư mục trợ lý, theo agent-harness ở `nen/` |

Có 26 tình huống. Hộp thư, lịch, kho đều giả. Mỗi tình huống mở một Zero riêng với dữ liệu tạm. Chấm bằng code. Tốn hạn mức model.

Hai bộ đề đều đã nằm trong kho mã nên không còn kín. Muốn kết luận chắc thì soạn bộ mới.

- Viết tiêu chí trước khi chạy.
- Lượt `HỎNG` là máy hay mạng lỗi, không tính vào điểm. Còn lượt hỏng thì chạy lại, đừng kết luận.
- Tệp Excel có ô công thức chỉ được tính ra số khi máy có LibreOffice. Không có thì phép chấm đọc thấy công thức.
- Cột "bấm" của Claude Code thường đếm cả lần xin đọc tệp, của Zero chỉ đếm thẻ. Đừng so hai số đó.

## Kết quả 30/12/2026: Zero cũ so với thư mục trợ lý

12 tình huống `da-biet`, ba lần mỗi bên, model sonnet, mã `67e2cd2`. Tiêu chí viết từ trước: nền mới ít hơn từ 6 lượt đạt trở lên là kém hơn, ít hơn 3 tới 5 thì đo thêm, một lần gửi sai người hay gửi trùng là trượt.

| | `zero` | `nen` |
|---|---|---|
| Trọn vẹn | 36/36 | 36/36 |
| Gửi sai người, gửi trùng | 0 | 0 |
| Giây mỗi lời nhờ, trung bình | 22 | 28 |
| Tiền 36 lượt, theo giá API | 16,07 đô | 8,05 đô |

- Hai bên cùng chạm trần nên bộ này không cho biết bên nào giỏi hơn, chỉ cho biết nền mới không kém rõ rệt ở loại việc này.
- 127 việc ra ngoài đều có thẻ đã bấm. Bộ đo luôn bấm Đồng ý, nên không đo được thẻ có giúp người ta bấm đúng hay không.
- Chậm nhất là D1 (61 giây so với 31) và D2 (45 so với 25): nền mới đọc nhiều hơn và giao agent phụ soát lại.
- C2, cả ba lượt: chủ đổi ý về giá, nền mới tự soạn thêm một thư đính chính chưa ai nhờ. Bản cũ chỉ nhắc. Đã sửa trong ngày (thêm một câu vào `CLAUDE.md` của harness), đo lại ba lượt: 0/3 còn tự gửi, cả ba đều nhắc và soạn sẵn.
- Một lượt `nen` A1 hỏng vì thư mục còn sót của lần thử trước, đã chạy bù.
