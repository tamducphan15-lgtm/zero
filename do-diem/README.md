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
