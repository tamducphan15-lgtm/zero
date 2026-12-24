---
name: ve-anh
description: "Khi nhờ vẽ, tạo, làm ảnh: poster, banner, thiệp, ảnh quảng cáo, ảnh bìa, ảnh sản phẩm; hoặc nhờ ghi chữ tiếng Việt lên một tấm ảnh có sẵn. Không dùng cho vẽ biểu đồ số liệu, sơ đồ, hay chỉ xem và tả ảnh."
metadata:
  ten: Vẽ ảnh có chữ tiếng Việt
  nhom: nội dung
---

# Chọn đường

1. Có ứng dụng vẽ đang nối (Recraft, Krea, fal...): dùng nó để vẽ.
2. Chưa nối cái nào: gọi `noi_ung_dung` với tên Recraft để hiện thẻ, nói một câu là cần tài khoản ở đó. Đừng vẽ thay bằng hình khối đơn giản rồi coi như xong.
3. Người dùng đưa ảnh sẵn và chỉ cần thêm chữ: bỏ qua phần vẽ, xuống thẳng Đặt chữ.

# Viết lời giao vẽ

Viết bằng tiếng Anh, một đoạn, đúng thứ tự: vật chính và nó đang làm gì; bối cảnh; góc máy và khoảng cách; ánh sáng; màu chủ đạo; chất liệu (ảnh chụp, tranh màu nước, 3D); chừa trống chỗ nào để đặt chữ. Nêu tỉ lệ khung: bài Facebook 4:5, story 9:16, bìa trang 16:9, vuông 1:1.

- Có ảnh mẫu thì đưa đúng ảnh đó vào ô ảnh tham chiếu của công cụ, đừng tả lại bằng lời.
- Ảnh sản phẩm thật (áo, túi của tiệm): giữ nguyên ảnh chụp, chỉ đổi nền. Vẽ lại sản phẩm là sai mẫu, sai màu.
- Vẽ hai phương án khác nhau về bố cục, không phải bốn cái na ná.

Ví dụ: "A folded beige linen shirt on a light oak table, morning window light from the left, soft shadows, top-down view, warm neutral palette, product photography, large empty area in the upper third for a headline, no text, no logo. Aspect ratio 4:5."

# Chữ tiếng Việt

Máy vẽ hay sai dấu: "Khuyến mãi" thành "Khuyển mai". Chọn theo độ dài:

- Một tới bốn chữ, làm tiêu đề lớn: thử cho máy vẽ luôn chữ, đặt chữ trong ngoặc kép. Vẽ xong mở ảnh ra đọc lại TỪNG CHỮ, từng dấu. Sai một dấu là bỏ, chuyển sang cách dưới, không vẽ lại lần nữa để cầu may.
- Dài hơn, hoặc có giá tiền, ngày, địa chỉ, số điện thoại: luôn vẽ nền KHÔNG chữ (ghi "no text" trong lời giao) rồi đặt chữ thật lên.

# Đặt chữ

Kịch bản `kich-ban/dat_chu.py` đặt chữ bằng phông thật của máy, tự co cho vừa ô, tự xuống dòng giữa hai chữ, và báo khi chữ khó đọc trên nền. Viết tệp khai rồi chạy:

```
python -X utf8 kich-ban/dat_chu.py khai.json
```

```json
{
  "nen": "nen.png",
  "ra": "poster.png",
  "chu": [
    {"chu": "XẢ HÀNG CUỐI NĂM", "o": [6, 5, 94, 22], "phong": "dam", "mau": "#7A2E1D", "can": "giua"},
    {"chu": "Giảm tới 40%, từ 26/12 đến hết 31/12", "o": [12, 23, 88, 31], "mau": "#3B2A20", "can": "giua"},
    {"chu": "Tiệm Mây, 12 Nguyễn Huệ. 0900 000 000", "o": [6, 90, 94, 97], "phong": "dam", "mau": "#FFFFFF", "tam": "#7A2E1D"}
  ]
}
```

- `o`: bốn số phần trăm của ảnh, trái, trên, phải, dưới. `phong`: `thuong`, `dam`, `chan` (có chân, sang), `chan_dam`. `can`: `trai`, `giua`, `phai`.
- `tam`: màu tấm nền dưới chữ, dùng khi nền rối. `co`: cỡ chữ lớn nhất tính theo phần trăm chiều cao ảnh, không ghi thì to vừa ô.
- Không có ảnh nền thì `"nen": {"rong": 1080, "cao": 1350, "mau": "#F4ECE2"}`.
- Tối đa ba cỡ chữ. Dòng quan trọng nhất to gấp đôi dòng kế. Chữ cách mép ít nhất 5%.

Chạy xong LUÔN mở ảnh ra xem: đúng từng dấu chưa, chữ có đè lên mặt người hay sản phẩm không, có đọc được ở cỡ điện thoại không. Kịch bản báo "khó đọc" thì thêm `tam` hay đổi màu rồi chạy lại.

Lượt không chạy được kịch bản: vẫn vẽ nền không chữ, đưa kèm nội dung chữ và chỗ đặt, nói rõ là chưa ghép chữ vào ảnh.

# Giao

Để ảnh trong thư mục làm việc, hiện ngay trong câu trả lời bằng `![tên](đường dẫn)`. Nói một câu ảnh vẽ bằng gì và chữ đặt bằng cách nào. Không tự đăng, không tự gửi.
