---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bảng so sánh ứng dụng vẽ ảnh (phiếu 0.7)

Đọc ngày 15/12/2026. Mã trong ngoặc vuông là nguồn ở `nguon.md` cùng thư mục. Chưa vẽ thử ảnh nào: chưa có tài khoản. Giá tính bằng USD.

## 1. Năng lực

| Ứng cử viên | Vẽ mới | Sửa ảnh | Giữ mặt, sản phẩm theo ảnh mẫu | Chữ tiếng Việt có dấu |
|---|---|---|---|---|
| Recraft | Có, V4.1, V4, V3 [R1, R5] | Có: tô lại vùng, xoá, thay nền, phóng to, vector [R2] | Giữ "danh tính chủ thể" theo độ mạnh, không hứa với mặt hay sản phẩm [R3] | **V3: không**, bộ chữ thiếu ă, â, ơ, ư và dấu thanh [R4]. V4, V4.1: chưa rõ |
| Canva | Có, `generate-image` qua MCP [C3] | Qua MCP: xoá nền, tách lớp, sửa thiết kế; không có sửa ảnh bằng lời [C3] | Canva Craft hứa giữ cùng người, tới 12 ảnh mẫu, nhưng là trong ứng dụng; công cụ MCP không nhắc [C4] | Vẽ trong ảnh: chưa rõ. **Chữ đặt trong thiết kế là lớp chữ thật**, đúng dấu nếu chọn phông tiếng Việt [C5] |
| FLUX (BFL) | Có, FLUX 3.1, FLUX.2 [B1] | Có: sửa theo lời, tô theo mặt nạ, ngoài vùng giữ nguyên [B2] | Tới 10 ảnh mẫu; **hứa giữ mặt, quần áo [B3] và giữ nhãn sản phẩm [B2]** | Chưa rõ, chỉ nói hiểu lời nhắc nhiều ngôn ngữ [B4] |
| fal.ai | Có, chợ nhiều model [L2] | Có, tuỳ model [L2] | Tới 10 ảnh mẫu, không hứa [L3] | Chưa rõ [L2] |
| Figma | Có, chỉ MCP bản trên mạng [F3] | Qua MCP chỉ thay ảnh trong khung; sửa bằng lời ở ứng dụng [F3, F4] | Nhận ảnh mẫu, không hứa [F4] | Chưa rõ |
| Ideogram | Có, 4.6 và model hãng khác [I2] | Có: sửa chính xác, tô lại vùng, tách lớp chữ [I2] | 1 tới 5 ảnh mẫu, hãng tự nói "không bảo đảm"; người thật phải đồng ý [I3] | **Hãng nói chữ có dấu có thể ra sai hoặc không ra** [I4] |
| Replicate | Có, chợ nhiều model [P2] | Có; Kontext thay chữ trên nhãn [P3] | Kontext hứa giữ danh tính qua nhiều lần sửa [P3] | Chưa rõ |
| Adobe | Trong ứng dụng có; qua MCP chưa xác nhận [A1, A2] | Firefly API có [A3] | Model riêng theo sản phẩm, chỉ gói doanh nghiệp [A3] | Chưa rõ; lời nhắc được máy dịch sang tiếng Anh [A6] |
| ComfyUI tại máy | Có, theo model tải về [Y1] | Có: Qwen-Image-Edit, Kontext dev [Y8, Y9] | Qwen-Image-Edit nhận 2 ảnh, nêu sản phẩm [Y8]; FLUX.2 dev tới 10 ảnh [Y9] | Chưa rõ: Qwen-Image chỉ nêu tiếng Anh, tiếng Trung [Y7] |
| canvas-design (kỹ năng) | Không vẽ bằng model; làm PNG, PDF bằng code [K1] | Không | Không | Chữ là phông thật, đúng dấu nếu phông có tiếng Việt; phông đi kèm có tiếng Việt không: không biết [K1] |

## 2. Tiền

| Ứng cử viên | Giá một ảnh | Trần tiền đặt được ở hãng | Dùng thử anh tự bấm |
|---|---|---|---|
| Recraft | API: 0,035 (V4.1), 0,007 (Flash). Qua MCP trừ tín dụng Studio: 2 tín dụng/ảnh, 800 tín dụng giá 10 [R5, R6] | Không có trần tháng. API trả trước, tự nạp có, mặc định không biết [R7] | 30 tín dụng/ngày, tối đa 100/tháng, dùng được qua MCP [R10] |
| Canva | Không công bố; gói Pro 18/tháng [C6] | Hạn mức tháng cứng, hết thì dừng [C7] | Gói miễn phí, thử Pro 30 ngày [C6] |
| FLUX (BFL) | 0,015 tới 0,03 (FLUX 3.1, giá giảm tới 17/12) [B5] | Không thấy trần. Trả trước, tự nạp có [B6, B7] | Không thấy tín dụng ảnh miễn phí [B1] |
| fal.ai | 0,012 tới 0,15 tuỳ model [L4] | Trần chỉ ở gói doanh nghiệp và "không chính xác" [L6]. Trả trước, hết thì khoá [L5] | Có tín dụng miễn phí, số không ghi [L5] |
| Figma | Tín dụng mỗi ảnh không cố định; ghế 16/tháng, 3.000 tín dụng [F5] | **Có**: trần trả thêm theo tháng, từng người [F6] | Gói miễn phí 150 tín dụng/ngày [F5] |
| Ideogram | 0,008 tới 0,10; theo ảnh mẫu 0,10 tới 0,22 [I5] | Trả trước tối thiểu 10, tự nạp tắt sẵn, hết tiền thì dừng [I6] | Không: tài khoản mới không có tín dụng [I4] |
| Replicate | 0,025 tới 0,09 [P4] | **Không**: khách mới không đặt được trần, dùng quá tính tháng sau [P5] | Một số model chạy thử miễn phí (trích tìm) |
| Adobe | Gói 9,99 tới 49,99/tháng; API không công bố giá [A4, A3] | Tín dụng cố định theo tháng [A4] | Lượt vẽ miễn phí mỗi ngày trong ứng dụng [A4] |
| ComfyUI tại máy | Không mất tiền ảnh, tốn điện và máy [Y1] | Không cần, trừ khi bật nút trả tiền [Y3] | Không cần tài khoản |
| canvas-design | Không mất tiền ngoài model chat | Không cần | Không cần |

## 3. Kiểm duyệt Zero Library (câu 77)

| Ứng cử viên | Chạy ở đâu | Ảnh đi đâu, giữ bao lâu | Có huấn luyện trên ảnh không | Rủi ro kiểm duyệt |
|---|---|---|---|---|
| Recraft | Máy chủ hãng, OAuth [R1] | Mỹ và nước khác; ảnh giữ tới khi xoá tài khoản [R8] | **Qua MCP: có thể, tắt được trong hồ sơ**. Qua API: không [R8] | Không đọc được code máy chủ. Phải tắt huấn luyện trước, hoặc dùng API thay MCP |
| Canva | Máy chủ hãng, OAuth; bản stdio tải `mcp-remote` lúc chạy [C1] | Không biết | Tài khoản cá nhân: không, trừ khi tự bật [C8] | Không đọc được code. Trang gói và trang công cụ ghi gói cần dùng trái nhau [C1, C3] |
| FLUX (BFL) | Máy chủ hãng, OAuth; có cổng châu Âu ở API [B1, B9] | Có thể ra ngoài châu Âu; giữ "trong thời gian cần" [B8] | **Có, theo điều khoản API. Tắt phải gửi thư xin** [B6, B8] | Rủi ro dữ liệu cao nhất trong các hãng: ảnh sản phẩm, ảnh khách spa có thể bị dùng huấn luyện |
| fal.ai | Máy chủ hãng, OAuth [L1] | Giữ 90 ngày, tắt từng lần gọi được; tệp CDN công khai mặc định [L8] | fal: không. Model hãng khác: điều khoản riêng [L7] | Mỗi model là một hãng khác, phải kiểm từng model. Đường link ảnh công khai |
| Figma | Máy chủ hãng; chỉ máy khách trong danh mục Figma [F1] | Không ghi nơi; hãng con phải xoá sau khi xử lý [F7] | **Bật sẵn ở gói miễn phí và Professional**, quản trị tắt được [F7] | Có thể Zero không lọt danh mục máy khách của Figma: chưa rõ |
| Ideogram | Máy chủ hãng, OAuth [I1] | Có thể ngoài Việt Nam; giữ "trong thời gian cần" [I8] | API: không [I7]. Ứng dụng: có, không thấy cách tắt [I8]. MCP tính theo đường nào: không biết | Không biết MCP thuộc điều khoản API hay ứng dụng |
| Replicate | Máy chủ hãng; bản tại máy tải gói npm lúc chạy [P1] | API xoá sau 1 giờ; web giữ mãi [P7] | Có điều được dùng dữ liệu cho "model phái sinh của khách" [P6] | Không đặt được trần tiền [P5]; nhiều hãng model phía sau |
| Adobe | Máy chủ hãng | Không biết | Không huấn luyện Firefly trên nội dung người đăng ký [A5] | **Hiện không nối được**: Claude Code bị 403, đường kia chỉ cho doanh nghiệp [A1] |
| ComfyUI tại máy | Máy này, cổng 8188 [Y6] | Ở lại máy nếu chạy `--offline` và tắt nút trả tiền [Y1, Y3] | Không, nếu không ra mạng | Đọc được trọn code. ComfyUI GPL-3.0; MCP chọn joenorton (Apache-2.0, hẹp) hay comfy-mcp (AGPL, tải model, cài nút) [Y4, Y6]. **Máy có 12 GB, Qwen-Image fp8 nặng 20,4 GB**: chưa biết chạy nổi không [M1, Y7]. FLUX dev là giấy phép không thương mại [Y9] |
| canvas-design | Trong Zero, code chạy ở ngăn lệnh | Không ra ngoài, trừ lúc tải phông [K1] | Không | Đọc được trọn. Kho ghi là để minh hoạ, học tập [K1] |
