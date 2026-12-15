---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Nguồn của phiếu 0.7

Mọi trang đọc ngày **15/12/2026**, chỉ đọc, không đăng nhập. Cột "Ngày trang" là ngày hãng tự ghi; trống là trang không ghi. Trang đọc qua công cụ tóm tắt trang, nên câu trích cần đối chiếu lại trước khi dựa hẳn vào.

Đánh dấu riêng:
- **(trích tìm)**: trang của hãng chặn đọc tự động (lỗi 403), chỉ thấy đoạn trích của máy tìm kiếm. Chưa đọc trọn trang.
- **(thứ cấp)**: không phải trang của hãng. Không dùng làm căn cứ.

## Recraft

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| R1 | MCP chính hãng, chạy trên máy chủ hãng `mcp.recraft.ai/mcp`, đăng nhập OAuth, không có khoá. 24 công cụ: vẽ, ảnh theo ảnh, sửa, tô lại vùng, xoá nền, thay nền, phóng to, chuyển nét vector, video. Trừ tín dụng gói Studio, không trừ tiền API | | https://www.recraft.ai/docs/mcp-reference/remote-server |
| R2 | Danh sách công cụ MCP | | https://www.recraft.ai/docs/mcp-reference/tools |
| R3 | Ảnh theo ảnh "giữ được bố cục, màu, hay danh tính chủ thể", chỉnh độ mạnh 0 tới 1. Không nhắc mặt hay sản phẩm, không hứa giữ đúng | | https://www.recraft.ai/docs/api-reference/tools/image-to-image |
| R4 | **Bản V3: bộ chữ cố định, chữ ngoài bộ "sẽ không hiện"**. Bộ có Đ nhưng không có ă, â, ơ, ư, không có dấu thanh. V2 không vẽ chữ. V4, V4.1 không ghi | | https://www.recraft.ai/docs/recraft-studio/image-generation/working-with-text-and-prompts/adding-text-to-an-image |
| R5 | Giá API (USD): V4.1 0,035/ảnh, V4.1 Pro 0,21, Flash 0,007, V3 0,04; sửa ảnh 0,04; xoá nền 0,01 | | https://www.recraft.ai/docs/api-reference/pricing |
| R6 | Qua MCP: V4.1 tốn 2 tín dụng, Pro 10; nạp từ 800 tín dụng giá 10 USD | | https://www.recraft.ai/docs/plans-and-billing/credits |
| R7 | API trả trước, không hết hạn, không hoàn. Có tự nạp thêm trong trang API, mặc định bật hay tắt: không biết | | https://www.recraft.ai/docs/api-reference/api-portal |
| R8 | **Có thể dùng nội dung để huấn luyện, gồm cả nội dung qua MCP; tắt được trong hồ sơ**. Nội dung qua API và không gian nhóm thì không. Ảnh tải lên giữ tới khi xoá tài khoản. Xử lý ở Mỹ và nước khác | 20/10/2026 | https://www.recraft.ai/privacy |
| R9 | Hỏi đáp: lời nhắc nhận mọi chữ Unicode, tốt nhất là tiếng Anh | | https://www.recraft.ai/docs/support-and-faq/FAQ |
| R10 | Tài khoản miễn phí: 30 tín dụng/ngày, tối đa 100/tháng, dùng được qua MCP | | https://www.recraft.ai/docs/mcp-reference/remote-server |

## Ideogram

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| I1 | MCP chính hãng `mcp.ideogram.ai/mcp`, OAuth, không có gói cài. Công cụ: vẽ, sửa, tải ảnh lên, bộ sưu tập, huấn luyện model riêng, báo giá trước. Danh sách đủ: không biết. Các bản trên npm là của người khác | giá ghi 15/12/2026 | https://ideogram.ai/features/mcp/ |
| I2 | Model 4.6, 4.5, 4.0, 3.0 và model của hãng khác; sửa chính xác, tô lại vùng, đổi khung, xoá nền, tách lớp chữ, phóng to | 15/11/2026 | https://developer.ideogram.ai/ideogram-api/models |
| I3 | Ảnh mẫu nhân vật: 1 tới 5 ảnh. Hãng tự thử: mặt "vẫn nhận ra", ảnh thứ hai "có thể mang sản phẩm" nhưng tỉ lệ đổi, "không bảo đảm". Người thật phải có đồng ý của người đó | 17/11/2026 | https://ideogram.ai/blog/consistent-character-ai/ |
| I4 | **Chữ: tiếng Anh và chữ Latin khác, đúng nhất là tiếng Anh; "chữ có dấu có thể ra sai hoặc không ra"**. Tài khoản mở từ 26/11/2026 không có tín dụng miễn phí | 15/11/2026 | https://ideogram.ai/features/faq/ |
| I5 | Giá API 4.6: 0,008 tới 0,10 USD/ảnh tuỳ chất lượng; ảnh theo ảnh mức cao 0,22; nhân vật 0,10 tới 0,20 | 15/12/2026 | https://ideogram.ai/features/api-pricing |
| I6 | Trả trước, tối thiểu 10 USD, tối đa 2.000 USD, dùng trong 12 tháng. Tự nạp mặc định tắt. Hết tiền thì khoá ngừng, trả lỗi 402 | | https://developer.ideogram.ai/ideogram-api/api-setup |
| I7 | Điều khoản API: không huấn luyện trên dữ liệu API, trừ nội dung bị gắn cờ vi phạm | 14/8/2024 | https://ideogram.ai/legal/api-tos |
| I8 | Chính sách riêng tư: dữ liệu trong ứng dụng dùng để huấn luyện, không thấy cách tắt. Giữ "trong thời gian cần". Có thể xử lý ngoài nước người dùng | 15/1/2025 | https://ideogram.ai/legal/privacy |

## Canva

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| C1 | MCP chính hãng `mcp.canva.com/mcp`, OAuth. Máy khách chỉ nói stdio phải dùng `npx mcp-remote`, tải gói lúc chạy. Cần gói Pro trở lên **(trích tìm)** | | https://www.canva.com/help/mcp-agent-setup/ |
| C2 | Cổng cho nhà phát triển `api.canva.com/connect/v1/mcp`, OAuth từng người, phải đăng ký ứng dụng | 27/10/2026 | https://www.canva.dev/blog/developers/canva-mcp-ga/ |
| C3 | 45 công cụ, có `generate-image`, tạo và sửa thiết kế, xoá nền, tách lớp ảnh, xuất tệp. Trang này ghi đa số "mọi gói", trái với C1 | | https://www.canva.dev/docs/mcp/tools/ |
| C4 | Canva Craft: giữ cùng một người qua nhiều cảnh, tới 12 ảnh mẫu, đổi nền giữ nguyên mặt **(trích tìm)**. Công cụ MCP vẽ ảnh không nhắc ảnh mẫu | | https://www.canva.com/help/canva-craft/ |
| C5 | Chữ trong thiết kế là lớp chữ thật; hiện ô vuông là phông không hỗ trợ ngôn ngữ, chọn "phông theo ngôn ngữ của bạn". Canva AI có tiếng Việt | | https://www.canva.com/help/text-display/ , https://www.canva.com/newsroom/news/canva-ai-languages/ |
| C6 | Pro 18 USD/tháng. AI tính theo hạn mức tháng, không công bố số. Dùng thử Pro 30 ngày **(trích tìm)** | | https://www.canva.com/pricing/ , https://www.canva.com/help/ai-access/ |
| C7 | Hết hạn mức thì dừng tới kỳ sau; mua thêm một lần, hết hạn sau 90 ngày **(trích tìm)** | | https://www.canva.com/help/ai-top-ups/ |
| C8 | Tài khoản cá nhân: không huấn luyện trừ khi tự bật trong cài đặt riêng tư. Gói nhóm, doanh nghiệp: không bao giờ **(trích tìm)**. Nơi xử lý, thời gian giữ: không biết | | https://www.canva.com/trust/privacy/ |

## Figma

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| F1 | MCP chính hãng `mcp.figma.com/mcp`, đăng nhập Figma, chỉ nhận máy khách trong danh mục của Figma | | https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/ |
| F2 | Bản chạy trong ứng dụng máy tính `127.0.0.1:3845`, cần ghế trả tiền, không ghi lên bản vẽ được | | https://developers.figma.com/docs/figma-mcp-server/local-server-installation/ |
| F3 | `generate_image` chỉ ở bản trên mạng: vẽ ảnh hoặc thay ảnh trong một khung, trừ tín dụng AI | | https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/ |
| F4 | Trong ứng dụng: vẽ ảnh, sửa ảnh bằng lời và một ảnh mẫu. Không hứa giữ mặt, sản phẩm | | https://help.figma.com/hc/en-us/articles/24004542669463 |
| F5 | Miễn phí 150 tín dụng/ngày, tối đa 500/tháng; Professional ghế đầy đủ 16 USD, 3.000 tín dụng/tháng. Tín dụng mỗi ảnh: không cố định | | https://www.figma.com/pricing/ |
| F6 | Quản trị đặt được trần trả thêm theo tháng, trần riêng từng người | | https://help.figma.com/hc/en-us/articles/35865276858647 |
| F7 | **Gói miễn phí và Professional: huấn luyện trên nội dung bật sẵn**, quản trị tắt được, chỉ từ lúc tắt. Gói Organization trở lên: tắt sẵn. Hãng con (OpenAI, Google) không được huấn luyện, phải xoá sau khi xử lý | | https://help.figma.com/hc/en-us/articles/17725942479127 |

## Adobe

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| A1 | Kho của Adobe ghi: MCP `adobe-creativity.adobe.io/mcp` chỉ chạy trong ứng dụng Claude trên máy tính hoặc Cowork, Claude Code dòng lệnh bị 403. MCP `run-workflow.adobe.io/mcp` chỉ nhận tài khoản doanh nghiệp có Firefly Services | kiểm 15/11/2026 | https://github.com/adobe/skills |
| A2 | Bộ nối cho Claude ra mắt, hơn 50 công cụ Photoshop, Firefly, Express | 28/4/2026 | https://blog.adobe.com/en/publish/2026/04/28/adobe-for-creativity-connector |
| A3 | Firefly API có sửa theo lời, model riêng theo sản phẩm, ghép vật thể. Giá API không công bố | | https://developer.adobe.com/firefly-services/docs/firefly-api/ |
| A4 | Gói Firefly 9,99 / 19,99 / 49,99 USD, tín dụng cố định theo tháng **(trích tìm)** | | https://www.adobe.com/products/firefly/plans.html |
| A5 | Không huấn luyện Firefly trên nội dung người đăng ký; dữ liệu huấn luyện là Adobe Stock và nguồn mở | | https://business.adobe.com/products/firefly-business/firefly-ai-approach.html |
| A6 | Lời nhắc hơn 100 ngôn ngữ, máy dịch sang tiếng Anh. Không nói chữ trong ảnh | 12/7/2023 | https://news.adobe.com (thông cáo Firefly đa ngôn ngữ 2023) |

## Black Forest Labs (FLUX)

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| B1 | MCP chính hãng `mcp.bfl.ai`, OAuth, không khoá. Công cụ: vẽ 1 tới 8 ảnh, tô lại theo mặt nạ, thử đồ, biến thể, lịch sử, xem tín dụng, video. Tới 10 ảnh mẫu với FLUX 3.1 | | https://docs.bfl.ai/api_integration/mcp_integration |
| B2 | FLUX 3.1: sửa theo lời, ngoài vùng sửa "giữ nguyên", "giữ chủ thể nhất quán qua nhiều lần sửa", "giữ chi tiết xung quanh như nhãn" | 3/12/2026 | https://bfl.ai/blog/flux-3-1 |
| B3 | FLUX.2 "giữ được danh tính nhân vật (mặt, quần áo, tỉ lệ)" | | https://docs.bfl.ai/guides/usecases_editing_character_consistency |
| B4 | FLUX.2 "hiểu nhiều ngôn ngữ" ở lời nhắc. Không nói vẽ chữ tiếng Việt | | https://docs.bfl.ai/guides/prompting_guide_flux2 |
| B5 | FLUX 3.1 ảnh 1K: 0,015 USD nhanh, 0,03 chất lượng (giảm 50% tới 17/12); Klein 0,009; FLUX.2 pro 0,03 | | https://bfl.ai/pricing |
| B6 | Tín dụng trả trước, 1 tín dụng = 0,01 USD, không hoàn. **"Có thể dùng Đầu vào và Đầu ra để huấn luyện"**, trang điều khoản không có cách tắt | 4/8/2026 | https://bfl.ai/legal/flux-api-service-terms |
| B7 | Có tự nạp (ngưỡng từ 5 USD). Không thấy trần chi hay cảnh báo | | https://docs.bfl.ai/account_management/credits_billing |
| B8 | Muốn tắt huấn luyện: gửi thư tới hòm riêng tư của hãng, tiêu đề "Training Opt Out". Giữ "trong thời gian cần". Có thể chuyển ra ngoài châu Âu | 1/8/2026 | https://bfl.ai/legal/privacy-policy |
| B9 | Có cổng chỉ chạy ở châu Âu `api.eu.bfl.ai` | "6 tháng trước" | https://help.bfl.ai/articles/9532536301-which-api-endpoint-should-i-use |

## fal.ai

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| L1 | MCP chính hãng `mcp.fal.ai/mcp-relay`, OAuth, không cần cài. Công cụ: tìm model, xem giá, chạy model, gửi việc, lấy kết quả, tải tệp lên. MCP miễn phí | | https://fal.ai/docs/documentation/model-apis/mcp |
| L2 | Chợ model: FLUX 1 tới 3, Qwen Image, Seedream, GPT Image, Nano Banana, Ideogram, Grok Imagine | | https://fal.ai/models?categories=text-to-image |
| L3 | FLUX 3 sửa ảnh: ghép tới 10 ảnh mẫu, không hứa giữ mặt hay sản phẩm | | https://fal.ai/models/blackforestlabs/flux-3/edit-image/llms.txt |
| L4 | Giá: Kontext pro 0,04/ảnh; Seedream 4.5 0,04; Nano Banana 0,0398, Pro 0,15; FLUX 2 0,012/MP; Qwen 0,02/MP | | https://fal.ai/pricing |
| L5 | Trả trước, hết hạn sau 365 ngày, số dư dưới ngưỡng thì khoá | | https://fal.ai/docs/documentation/model-apis/faq |
| L6 | Cảnh báo chi và tự khoá theo nhóm, khoá: chỉ gói doanh nghiệp, "không phải trần chính xác" | | https://fal.ai/docs/documentation/organizations/spending-controls |
| L7 | Dữ liệu khách chỉ để chạy dịch vụ; model của hãng khác có thể kèm điều khoản riêng. Không ghi nơi xử lý | 8/9/2026 | https://fal.ai/terms |
| L8 | Giữ đầu vào, đầu ra 90 ngày; tắt được từng lần gọi bằng `X-Fal-Store-IO: 0`; có lệnh xoá. Tệp trên CDN công khai theo mặc định | | https://fal.ai/docs/documentation/model-apis/media-expiration |

## Replicate

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| P1 | MCP chính hãng `mcp.replicate.com/sse` với khoá API của Replicate; bản chạy tại máy `npx -y replicate-mcp` tải gói lúc chạy, chế độ code cần Deno | | https://replicate.com/docs/reference/mcp , https://mcp.replicate.com/ |
| P2 | Chợ model: FLUX, Qwen-Image, Seedream, Ideogram, Recraft, GPT Image, Nano Banana, Imagen | | https://replicate.com/collections/text-to-image |
| P3 | Kontext: "thay chữ trên biển, áp phích, nhãn", "giữ danh tính qua nhiều lần sửa" | | https://replicate.com/black-forest-labs/flux-kontext-pro |
| P4 | Giá: FLUX 1.1 Pro 0,04; FLUX Dev 0,025; Ideogram v3 0,09; Recraft V3 0,04 | | https://replicate.com/pricing |
| P5 | Khách mới không đặt được trần chi tháng (từ 1/7/2025); dùng quá thì tính tháng sau **(trích tìm)** | | https://replicate.com/changelog/2022-10-17-set-a-monthly-spend-limit , https://replicate.com/docs/topics/billing/prepaid-credit |
| P6 | Replicate được dùng dữ liệu khách để "huấn luyện và tạo model phái sinh của khách"; khách tự chịu điều khoản model của hãng khác | 1/4/2026 | https://replicate.com/terms |
| P7 | Lần chạy qua API: xoá sau 1 giờ theo mặc định; chạy trên web: giữ mãi | | https://replicate.com/docs/topics/predictions/data-retention |

## ComfyUI chạy tại máy, model mở, kỹ năng

| Mã | Điều lấy ra | Ngày trang | Trang |
|---|---|---|---|
| Y1 | ComfyUI: giấy phép GPL-3.0, 151,3 nghìn sao, bản v0.49.0 ngày 15/12/2026. Tự nói không tải gì nếu không yêu cầu; có cờ `--offline` | 15/12/2026 | https://github.com/Comfy-Org/ComfyUI |
| Y2 | Bản Desktop có công tắc gửi số liệu dùng; tài liệu cài đặt nói bật sẵn, chính sách riêng tư nói phải tự bật: hai trang trái nhau | | https://docs.comfy.org/installation/desktop/usage/settings , https://comfy.org/privacy/desktop |
| Y3 | Nút API trả tiền gửi lời nhắc và ảnh sang hãng thứ ba; tắt bằng `--disable-partner-nodes` | | https://docs.comfy.org/tutorials/api-nodes/overview |
| Y4 | `Comfy-Org/comfy-mcp`: chính hãng Comfy, AGPL-3.0 hoặc giấy phép thương mại, 405 sao, Beta, sửa cuối 12/12/2026. 43 công cụ, có tải model, cài nút, cập nhật ComfyUI, gọi nút trả tiền | 12/12/2026 | https://github.com/Comfy-Org/comfy-mcp |
| Y5 | `artokun/comfyui-mcp`: MIT, khoảng 1 nghìn sao, sửa cuối 15/12/2026. Ra mạng nhiều nơi (Hugging Face, CivitAI, GitHub, đường hầm cloudflared), tự ghi vào cài đặt của Claude, đọc nhiều khoá. Quyền rộng nhất | 15/12/2026 | https://github.com/artokun/comfyui-mcp |
| Y6 | `joenorton/comfyui-mcp-server`: Apache-2.0, 414 sao, sửa cuối 17/2/2026. Chỉ gọi ComfyUI tại máy cổng 8188, không tải gì, không ghi tệp. Quyền hẹp nhất | 17/2/2026 | https://github.com/joenorton/comfyui-mcp-server |
| Y7 | Qwen-Image: Apache-2.0, dùng thương mại được. Thẻ model chỉ nêu tiếng Anh, tiếng Trung. Tệp fp8 20,4 GB, tài liệu thử trên thẻ 24 GB | | https://huggingface.co/Qwen/Qwen-Image , https://docs.comfy.org/tutorials/image/qwen/qwen-image |
| Y8 | Qwen-Image-Edit-2511: Apache-2.0, nhận 2 ảnh vào, nêu thiết kế sản phẩm, thay chất liệu | | https://huggingface.co/Qwen/Qwen-Image-Edit-2511 |
| Y9 | FLUX.1 Kontext dev, FLUX.2 dev: giấy phép **không thương mại** cho model, ảnh ra thì dùng thương mại được | | https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev , https://huggingface.co/black-forest-labs/FLUX.2-dev |
| K1 | `anthropics/skills`, kỹ năng canvas-design: Apache 2.0. Làm ảnh bằng code (PNG, PDF), không phải model vẽ. Có thể tải phông | 4/12/2026 | https://github.com/anthropics/skills |

## Máy này

| Mã | Điều lấy ra | Lệnh |
|---|---|---|
| M1 | NVIDIA RTX 3080 Ti **12 GB**, RAM 32 GB | `nvidia-smi --query-gpu=name,memory.total --format=csv` |

Nguồn thứ cấp thấy khi tìm nhưng không dùng: mcpservers.org, aona.ai, Runware, AlphaSignal, WaveSpeed, diễn đàn Figma. Hai trang Runware, AlphaSignal nói FLUX 3 vẽ chữ nhiều ngôn ngữ; trang của BFL không nói vậy.
