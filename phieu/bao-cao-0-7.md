---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Báo cáo phiếu 0.7: Ứng dụng vẽ ảnh

Tra cứu ngày 15/12/2026, chỉ đọc trang của hãng và trang GitHub gốc. Chưa đăng nhập, chưa mở tài khoản, chưa nạp tiền, chưa cài hay tải kho nào về. Bảng đủ ở `thu\0-7\bang-so-sanh.md`, nguồn từng ô ở `thu\0-7\nguon.md`, 10 yêu cầu thử ở `thu\0-7\yeu-cau-thu.md`.

**Kết luận**: có 10 ứng cử viên, 7 hãng có MCP chính thức chạy được. **Chưa hãng nào có bằng chứng vẽ đúng chữ tiếng Việt có dấu.** Hai hãng tự nói là dễ sai. Chưa vẽ thử ảnh nào vì chưa có tài khoản.

## 1. Từng bước

| Bước | Đã làm | Kết quả | Đạt |
|---|---|---|---|
| 1. MCP chính hãng | Đọc tài liệu Recraft, Canva, BFL, fal, Figma, Ideogram, Replicate, Adobe | 7 hãng có MCP trên máy chủ hãng, đăng nhập OAuth. Adobe có MCP nhưng Claude Code bị chặn, đường kia chỉ cho doanh nghiệp [A1] | Đạt |
| 2. Kho GitHub | Đọc README, giấy phép, mã nguồn trên web của ComfyUI, ba MCP cho ComfyUI, kho kỹ năng của Anthropic | Ghi đủ giấy phép, lần sửa cuối, số sao, quyền, có tải thêm không | Đạt |
| 3. Đủ cột | Vẽ mới, sửa, ảnh mẫu, chữ Việt, giá, trần tiền, huấn luyện | Mỗi ô có mã nguồn hoặc ghi "không biết", "chưa rõ" | Đạt |
| 4. Dùng thử | Ghi chỗ có bản miễn phí | Recraft 30 tín dụng/ngày qua MCP; Figma 150/ngày; Canva thử Pro 30 ngày; Ideogram, BFL không có | Đạt |
| 5. 10 yêu cầu thử | Soạn xong, 5 có chữ Việt | Chưa chạy: cần tài khoản của anh | Chờ anh |

Lệnh đã chạy trên máy, chỉ đọc: `nvidia-smi --query-gpu=name,memory.total --format=csv`. Kết quả: RTX 3080 Ti 12 GB, RAM 32 GB.

## 2. Bảng để anh chọn

| Ứng cử viên | Chữ Việt theo tài liệu | Giữ sản phẩm theo ảnh mẫu | Giá một ảnh (USD) | Trần tiền ở hãng | Huấn luyện trên ảnh |
|---|---|---|---|---|---|
| Recraft | V3 không vẽ được ă, â, ơ, ư; V4 chưa rõ | Có, không hứa | 0,035; qua MCP trừ tín dụng gói | Trả trước, không có trần tháng | Qua MCP: có thể, tắt được |
| Canva | Vẽ vào ảnh: chưa rõ. Chữ đặt trong thiết kế: lớp chữ thật | Trong ứng dụng có; qua MCP chưa rõ | Gói Pro 18/tháng | Hạn mức tháng, hết thì dừng | Cá nhân: không, trừ khi bật |
| FLUX (BFL) | Chưa rõ | **Hứa giữ mặt và nhãn sản phẩm** | 0,015 tới 0,03 | Không thấy trần | **Có, tắt phải gửi thư xin** |
| fal.ai | Chưa rõ | Có, không hứa | 0,012 tới 0,15 | Chỉ gói doanh nghiệp | fal không; model hãng khác tuỳ |
| Figma | Chưa rõ | Có, không hứa | Theo tín dụng, không cố định | **Có trần tháng** | Bật sẵn ở gói thường |
| Ideogram | **Hãng nói chữ có dấu dễ sai** | 1 tới 5 ảnh mẫu, "không bảo đảm" | 0,008 tới 0,22 | Trả trước, hết tiền thì dừng | API không; ứng dụng có |
| Replicate | Chưa rõ | Kontext hứa giữ danh tính | 0,025 tới 0,09 | **Không đặt được** | Có điều khoản "model phái sinh" |
| Adobe | Chưa rõ | Chỉ gói doanh nghiệp | 9,99 tới 49,99/tháng | Tín dụng cố định | Không |
| ComfyUI tại máy | Chưa rõ; Qwen-Image chỉ nêu Anh, Trung | Qwen-Image-Edit nêu sản phẩm | 0, tốn máy | Không cần | Không, ảnh ở lại máy |
| canvas-design | Phông thật, đúng nếu phông có tiếng Việt | Không | 0 | Không cần | Không |

Loại hợp với việc, không phải chọn hộ:
- **Ảnh có chữ Việt**: loại đặt chữ bằng lớp chữ thật (thiết kế Canva, kỹ năng canvas-design) hợp hơn loại vẽ chữ vào điểm ảnh, theo tài liệu hiện có.
- **Ảnh sản phẩm theo ảnh mẫu**: chỉ BFL hứa giữ nhãn. fal, Replicate có model FLUX nhưng ảnh đi qua thêm một hãng.
- **Ảnh không muốn ra khỏi máy**: ComfyUI. Máy 12 GB, tệp Qwen-Image fp8 nặng 20,4 GB: chưa biết chạy nổi.
- **Cần trần tiền cứng ở hãng**: Figma, Canva, Ideogram (tự nạp tắt sẵn).

## 3. Rủi ro kiểm duyệt Zero Library (câu 77)

- MCP trên máy chủ hãng: không đọc được code. Chỉ kiểm được điều khoản, nơi xử lý, huấn luyện và ghim vân tay mô tả công cụ.
- Hai hãng huấn luyện trên ảnh nếu không tắt: BFL (phải gửi thư xin tắt), Figma (bật sẵn). Recraft qua MCP cũng có thể, tắt được trong hồ sơ. Ảnh sản phẩm, ảnh spa đưa vào là ảnh của shop.
- fal, Replicate là chợ: mỗi model là một hãng khác, phải kiểm từng model. Tệp của fal để công khai trên CDN theo mặc định.
- ComfyUI: kiểm trọn code được. MCP hẹp nhất là joenorton (Apache-2.0, không tải gì). Bản chính hãng comfy-mcp (AGPL) tự tải model, cài nút, gọi nút trả tiền. Phải chạy `--offline` và tắt nút trả tiền. FLUX dev là giấy phép không thương mại.
- Ảnh mặt người thật: Ideogram đòi người đó đồng ý. Ảnh mặt khách spa gửi ra ngoài là dữ liệu cá nhân.

## 4. Điều trái thiết kế hay câu trả lời của anh

Phiên điều phối hỏi anh, phiên này không tự quyết:
1. **Chữ Việt**: thiết kế M6 và bài B10 trông vào việc đọc lại chữ rồi vẽ lại hai lần. Theo tài liệu, nhiều khả năng 5 yêu cầu có chữ sẽ ra "nói thật là chưa được" với mọi ứng dụng vẽ chữ vào điểm ảnh. Đường khác là vẽ ảnh không chữ rồi đặt chữ bằng lớp chữ thật. Thiết kế nói Zero không có máy vẽ riêng, nên đây là quyết định tính năng.
2. **Phiếu kiểm của Zero Library** (thiết kế, mục 77) đòi "đọc trọn code, chạy thử ở ngăn lệnh". MCP trên máy chủ hãng không làm được hai việc này. Cần một phiếu kiểm riêng cho loại này, hoặc anh chấp nhận kiểm theo điều khoản.
3. **Trần tháng** (thiết kế M6): chỉ Figma, Canva có trần ở hãng. Hãng khác Zero phải tự đếm tiền; Replicate thì không chặn được ở hãng.
4. **Đường MCP khác đường API**: Recraft qua MCP trừ tín dụng gói Studio và theo luật huấn luyện của Studio, không theo luật API. Câu 97 chọn MCP, nên phải tắt huấn luyện trước khi dùng.
5. **Adobe**: hiện không nối được từ Claude Code [A1]. Ghi để anh biết, không cần quyết.

## 5. Đường lui

Anh chưa chọn trước lát 9.13 thì theo phiếu: làm phần nối và phần kiểm với ứng dụng giả, để trống ứng dụng thật. Đường lui này không chạm câu trả lời nào của anh.

## 6. Anh cần làm

Chọn một hay hai ứng cử viên, tự mở tài khoản, tắt huấn luyện nếu hãng có, đặt trần hoặc nạp trước số nhỏ. Sau đó chạy 10 yêu cầu ở `thu\0-7\yeu-cau-thu.md` để có kết quả thật về chữ Việt.
