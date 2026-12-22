---
type: project
created: 2026-12-21
updated: 2026-12-21
---
# Kiểm kê bổ sung: Javis có thêm gì sau danh mục gốc 13/12

Phục vụ câu 271: anh tích món nào mang sang Zero. Tệp này chỉ kê, không quyết thay anh. Người kiểm kê chỉ đọc code và nhật ký phát hành, không chạy Javis, không đọc dữ liệu thật.

## Ba điều phải biết trước khi đọc bảng

**1. Khoảng trống lớn hơn kế hoạch tưởng.** Kế hoạch chạy nhanh ghi "từ bản 0.723 tới 0.741". Đo lại thì danh mục gốc được đọc trên cây code ở commit `7abbf0f58`, và cây đó mang số bản **0.641.1** (bản gốc ngày 25/11), không phải 0.722. Từ đêm 15/12 máy anh chạy cây đã gộp bản gốc **0.741.0**. Vậy khoảng phải kê là **0.642.0 tới 0.741.0, tức 255 bản phát hành** (25/11 tới 15/12), không phải phần nhỏ trong số đó. Bằng chứng: danh mục gốc không có chữ nào về Muse, trang Trình duyệt, Google Maps, Supabase, Bàn với Agent; các tệp code của chúng không có ở `7abbf0f58` và có ở HEAD.

**2. Bản gốc đã ra tiếp tới 0.776.0 (21/12) nhưng máy anh CHƯA cài.** Kê riêng ở mục 6, không trộn vào danh sách chính, vì "Javis hiện tại" của anh là 0.741.

**3. Cây đang chạy đã MẤT một số thứ mà danh mục gốc ghi là "Javis có".** Lần đưa cây gộp lên máy đêm 15/12 bỏ toàn bộ code Harness cá nhân. Kê ở mục 5. Điều này đụng tới câu "mọi tính năng như Javis hiện tại": vài mã trong danh mục gốc nay không còn ở Javis.

Đếm: (a) 93 dòng tính năng người dùng thấy, trong đó 4 dòng trùng món anh đã bỏ, còn 89 món để tích. (b) 10 nhóm thay đổi bên trong, không cần tích. (c) 6 món cá nhân hoá của máy này.

Cách đọc cột: Nhóm là mã nhóm 01 tới 35 của danh mục gốc. Cỡ LỚN là thứ anh chọn riêng được, NHỎ là chi tiết đi kèm; "đổi" nghĩa là tính năng đã có trong danh mục gốc nhưng nay khác đáng kể. Cột Lát Zero là lát gần nhất trong `danh-sach-lat.md` sẽ mang nó; phần lớn các lát đó chưa biết tới món này, nên mang sang là phải thêm việc vào lát.

## 1. Bảng (a): tính năng người dùng thấy

### A. Trò chuyện, việc, thông báo, Telegram

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 1 | Thẻ "máy kiểm chưa đạt" ngay trong chat | Việc nền xong mà máy kiểm thấy chỗ chưa đạt thì chat (và Telegram) hiện thẻ cam: phần đã làm, từng chỗ chưa đạt có ô tích, nút Dùng kết quả và Làm lại. Lỗi vặt không còn chặn việc. | 08 | LỚN, đổi 08.9 | 0.664.2, 0.735.0, 0.739.0 | `dashboard/chat-check-card.js`, `dashboard/agent-jobs.js` | đang bật | 7.9, 4.7 |
| 2 | Thẻ "Cần bạn" và "Đang chờ" làm được ngay trên thẻ | Ở tab Công việc của cộng sự, thẻ nói rõ cần anh quyết gì, chờ bao lâu, có sẵn nút trả lời, Sửa lại, Nhận như vậy, Duyệt, Thử lại. | 08, 03 | NHỎ | 0.712.0 | `dashboard/agent-jobs.js` | đang bật | 7.8, 7.9 |
| 3 | Bước kiểm soát cả con số | Ba chỗ tự kiểm (việc nền, bước quy trình, vòng lặp) dùng chung 6 tiêu chí, có "số khớp nguồn" và "số khớp nhau"; chỉ đánh trượt khi chỉ ra được số sai. | 09, 08 | NHỎ | 0.714.0 | `server/verify_rubric.py` | đang bật | 4.5, 4.7 |
| 4 | Mục tiêu tự chạy, điều khiển bằng lời | Giao mục tiêu là Javis làm luôn ở nền, không còn bước "Đúng ý" hay "Cho phép ghi file". Thẻ mục tiêu trong chat còn một dòng. Nhắn "tạm dừng việc đó", "làm tiếp", "huỷ" là được. | 01 | LỚN, đổi 01.37 | 0.726.0 | `system/plugins/javis-goal/plugin.py`, `dashboard/chat-goal.js` | đang bật | 7.10 |
| 5 | Mục tiêu kẹt nói cách gỡ | Thẻ ghi phải đổi bộ não nào, có nút Đổi bộ não và Thử lại; kẹt 3 ngày thì tự đóng và báo. | 01, 08 | NHỎ | 0.678.0 | `dashboard/chat-goal.js` (chưa soi kỹ) | đang bật | 7.10 |
| 6 | Dòng trạng thái trên cùng | Một dòng ở thanh trên, trang nào cũng thấy: việc đang chạy ngầm (bấm ra danh sách), tin cần anh trượt xuống vài giây, đếm ngược tới lịch hẹn. | 06, 08 | LỚN | 0.670.0, 0.671.4 | `dashboard/status-line.js` | đang bật | 7.11, 5.2 |
| 7 | Chuông một danh sách có nút lọc | Bỏ ba tab cũ. Tin xếp theo Hôm nay, Hôm qua, Trước đó; lọc Cần bạn xử lý, Kết quả việc, Nhắc hẹn, Tin từ Javis; mỗi tin có nút chính và nút ba chấm. | 06 | LỚN, đổi 06.1 | 0.671.0, 0.671.1 | `dashboard/bell-panel.js` | đang bật | 7.11 |
| 8 | Thẻ nhắc việc và thói quen có ô tick trong chat | Lời nhắc hiện thẻ việc ngay trong chat: tick là xong cho hôm nay, có nút mở sang trang Nhiệm vụ. | 11 | NHỎ | 0.697.0, 0.697.1 | `dashboard/mine-cards.js` | đang bật | 7.12, 7.13 |
| 9 | Kết quả nhắc hẹn gọn thành một dải | Nhắc hẹn, vòng lặp chạy xong thu thành một dòng, chạm mới mở. Nhắc thuần (uống thuốc) chỉ vào chuông và điện thoại, không đẩy vào chat. | 07, 06 | NHỎ | 0.686.22 | `server/reminders.py` (chưa soi kỹ) | đang bật | 7.1, 7.11 |
| 10 | Đổi trợ lý phụ trách cho lịch có sẵn bằng lời | Nói "chuyển các lịch này sang trợ lý X" là đổi, không phải xoá tạo lại; danh sách lịch ghi ai đang chạy. | 07 | NHỎ | 0.706.0 | `system/plugins/javis-schedule/plugin.py` | đang bật | 7.2 |
| 11 | Xếp chat vào dự án bằng lời, và tự xếp | Nhắn "gợi ý xếp các chat chưa có dự án" hoặc "xếp chat này vào dự án X". Có công tắc "Tự xếp chat vào dự án" kèm nút Hoàn tác. | 02 | LỚN | 0.689.0 | `server/project_match.py`, `dashboard/sessions-ui.js` | bằng lời: bật; tự xếp: tắt sẵn | 5.14 |
| 12 | Tìm lịch sử mở đúng tin; xoá chat xoá luôn tệp | Bấm kết quả tìm là tới đúng tin có chữ đó và tô sáng. Xoá một hội thoại thì tệp đã gửi trong đó cũng bị xoá khỏi máy chủ. | 02 | NHỎ | 0.701.0, 0.712.5 | `dashboard/chat-search-jump.js`, `server/chat_delete_files.py` | đang bật | 5.12 |
| 13 | Video phát ngay trong chat | Link tới video trong bộ não phát được trong khung chat. | 01 | NHỎ | 0.712.5 | `dashboard/chat-render.js` | đang bật | 5.6 |
| 14 | Bớt tốn token khi quay lại chat cũ, và bảng "Vì sao tốn token" | Chat dài nghỉ hơn 1 giờ thì Javis mở mạch mới thay vì đọc lại cả mạch, báo một dòng. Trang Mức dùng có bảng chỉ ra token mất vì đâu. | 25 | NHỎ | 0.650.0 | `server/sessions.py`, `server/usage_waste.py` | đang bật | 4.3, 13.7 |
| 15 | Mức suy nghĩ mặc định là High | Chat, việc nền, trợ lý chưa chọn mức đều nghĩ ở High. | 24 | NHỎ | 0.663.0 | chưa soi tệp | đang bật | 3.10 |
| 16 | Javis Gate ghi vào bộ não có sao | Bỏ ô chọn bộ não riêng cho Gate: AI bên ngoài ghi vào bộ não mặc định. Kết quả Javis làm xong tự đi kèm lần gọi sau; việc gửi qua Gate mở chat riêng. | 01 | LỚN, đổi 01.85 | 0.665.0, 0.677.4, 0.731.12 | `server/mcp_hub.py` (chưa soi kỹ) | đang bật | 9.16 |
| 17 | Nút bấm dưới tin Telegram | Bản nháp hay câu hỏi Javis gửi qua Telegram có nút (Đăng, Sửa, Bỏ), bấm là làm. | 05 | LỚN | 0.711.0 | `server/telegram_reply_buttons.py` | đang bật | 8.4 |
| 18 | Tin thoại Telegram đúng dạng tin nhắn thoại | Javis đọc thành tiếng thì Telegram nhận tin thoại có sóng âm, tua nhanh được, không còn là tệp mp3. | 05, 26 | NHỎ | 0.707.0 | `server/voice_note.py` | đang bật (cần ffmpeg) | 8.9 |
| 19 | Công tắc dòng công cụ dưới câu trả lời | Dòng "⚙ ... 12s" dưới câu trả lời trên Telegram, Zalo nay là một ô bật tắt. | 05 | NHỎ | 0.655.0, 0.686.3 | `dashboard/i18n` khoá `ach.tool_trace` | tắt sẵn | 8.4 |
| 20 | Webhook chạy thẳng công cụ | Webhook có thêm lựa chọn gọi ngay một công cụ với dữ liệu sự kiện, không qua AI, không tốn token; có nút thử. | 10 | LỚN | 0.711.0 | `server/webhook_actions.py` | đang bật (là một lựa chọn) | 7.7 |

### B. Cộng sự, Team, trí nhớ, kỹ năng

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 21 | Cộng sự làm được nhiều dự án | Tab Lịch sử của mỗi cộng sự có thanh dự án như trang Trò chuyện; chat mới rơi đúng dự án đang chọn và nhận hướng dẫn, tài liệu của dự án. | 03, 02 | LỚN | 0.672.0 | `dashboard/sessions-ui.js` | đang bật | 5.14, 11.3 |
| 22 | Vòng màu quanh ảnh cộng sự | Xanh dương quay là đang trả lời, xanh lá là xong chưa xem, đỏ là cần anh. Cộng sự đang chạy và có tin chưa đọc lên đầu danh sách. | 03 | NHỎ | 0.651.1, 0.661.1, 0.691.0, 0.691.1 | trang Cộng sự trong `dashboard/` | đang bật | 11.15 |
| 23 | Trợ lý nhớ model và mức suy nghĩ anh chọn khi chat | Đổi model trong chat với một trợ lý là trợ lý đó giữ luôn cho các chat sau. ĐỤNG câu 178 (chat chuyên gia luôn theo model của bộ não). | 03, 24 | LỚN | 0.648.0, 0.651.0 | `server/model_routing.py` (chưa soi kỹ) | đang bật | 11.2 |
| 24 | Trợ lý mới tự được chọn model hợp việc | Trợ lý để "Mặc định" thì Javis tự chọn model mạnh, vừa hay nhẹ theo loại việc. TRÙNG MÓN ĐÃ BỎ (24.14, 24.15, câu 121, 134). | 24 | NHỎ | 0.648.0 | `server/agent_model_pick.py` | đang bật | không tích |
| 25 | Trí nhớ cộng sự tìm theo nhu cầu | Cộng sự có trí nhớ lớn không nạp cả tệp mỗi lượt: luôn nạp phần Luật, phần còn lại tìm theo câu hỏi. Tab "Đã học" báo khi luật quá dài. | 15, 03 | LỚN | 0.658.0 | `server/agent_recall.py` | đang bật | 11.3, 4.9 |
| 26 | Bài học của trợ lý phải có bằng chứng | Mỗi bài học ghi tình huống, cách làm và bằng chứng; đoán mò thì bỏ; trùng thì gộp. | 34 | NHỎ, đổi 34.14 | 0.713.0, 0.714.2 | `server/lesson_format.py` | đang bật | 11.8 |
| 27 | Trợ lý tự thả cảm xúc vào tin của anh | Ở chat riêng và trong Team, trợ lý thả emoji như người thật khi tin đáng có; hiện thành viên nhỏ kiểu Zalo. Liên quan câu 130 (bộ phán xử Team chỉ giữ dạng hẹp). | 03, 04 | LỚN | 0.673.0, 0.674.0, 0.677.3 | `dashboard/chat-reactions.js`, `server/main.py` | đang bật | 5.13, 11.17 |
| 28 | Ảnh đại diện: chọn khung và xem ảnh gốc | Tải ảnh xong được kéo, phóng to để chọn phần nằm trong vòng tròn; bấm ảnh để xem cả tấm. Cho trợ lý, Team, linh vật. | 03, 29 | NHỎ | 0.700.0 | `dashboard/avatar-upload.js` | đang bật | 11.2, 11.18 |
| 29 | Tab Công việc của cộng sự gọn hơn | Liệt kê cả việc định kỳ của trợ lý, việc đã xong gấp lại, bỏ nút Giao việc (giao trong chat). | 03 | NHỎ | 0.671.4, 0.686.15 | `dashboard/agent-jobs.js` | đang bật | 11.2 |
| 30 | Hỏi Wiki bằng công cụ tìm | Javis tìm trong wiki và nguồn rồi chỉ đọc đúng đoạn cần, đỡ token; hỏi "bản đồ wiki" ra số trang, trang mồ côi, link gãy. | 15 | LỚN | 0.692.0 | `server/wiki_recall.py` | đang bật | 4.9, 10.7 |
| 31 | Javis thấy đủ mọi skill và chọn theo trọn mô tả | Không còn ẩn skill khi bộ não có hơn 20 skill; mô tả dài tới 1.024 ký tự; Javis học cách anh gọi skill. | 17 | LỚN, đổi 17.7 | 0.649.0 | `server/skill_finder.py` | đang bật | 9.11 |
| 32 | Tự học chỉ chạy khi anh đang chat | Không còn đồng hồ tự mở mẻ học; không học hội thoại của khách với bot. Liên quan câu 104 (Zero đọc lại chat mỗi đêm). | 34 | NHỎ, đổi 34.4 | 0.704.0 | `server/self_improve.py` (chưa soi kỹ) | đang bật | 11.12 |
| 33 | Duyệt một lần cho cả việc khi chỉ đọc trang web | Trong Team cần duyệt, đã cho đọc một trang web công khai thì các bước sau không hỏi lại; hành động thật vẫn hỏi từng lần. | 33, 04 | NHỎ | 0.667.0 | chưa soi tệp | đang bật | 2.6 |

### C. Tệp và trình duyệt

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 34 | Xem Excel, Word và Bản đọc PDF ngay trong trang | Tệp .xlsx mở thành bảng có sheet, .docx hiện chữ và bảng, PDF có thêm Bản đọc chỉ chữ cho điện thoại. Chỉ xem, mở từ trang Tệp và từ link trong chat. | 13, 27 | LỚN | 0.724.0 | `server/doc_view.py`, `dashboard/doc-view.js` | đang bật | 10.4 |
| 35 | Thanh công cụ trình sửa gọn | Một hàng, nút ba chấm, bỏ nút Lưu (tự lưu, có dòng báo); trên điện thoại thanh định dạng nằm sát bàn phím. | 13 | LỚN, đổi | 0.675.0 | `dashboard/editor-bar.js` | đang bật | 10.5 |
| 36 | Trang Tệp: tải thư mục có phần trăm, gọn trên điện thoại | Tải cả thư mục có thanh tiến độ thật lúc nén; thanh nút điện thoại còn một dòng. | 13 | NHỎ | 0.724.2, 0.725.1, 0.726.2 | `dashboard/folder-download.js` | đang bật | 10.4 |
| 37 | Trang Trình duyệt | Một Chromium thật chạy trên máy Javis, hình hiện trong trang: gõ địa chỉ, bấm, tối đa 6 tab, dùng được trên điện thoại. Đăng nhập xong bấm Lưu đăng nhập là phiên vào trang Cookies. Tệp tải về nằm trong bộ não. | 18 | LỚN | 0.696.0, 0.698.0 | `server/browser_panel.py`, `server/routes/browser.py`, `server/cdp_client.py`, `dashboard/browser-panel.js` | đang bật | 6.8, 9.15 |

### D. Kết nối ứng dụng và Store

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 38 | Thêm MCP bằng dán một link | Dán link rồi bấm Kết nối: Javis tự dò, cần đăng nhập thì mở trang đăng nhập, cần khoá thì hiện một ô. Nhờ qua chat thì nhận link đăng nhập. | 16 | LỚN | 0.690.0 | `server/mcp_probe.py`, `dashboard/oauth-paste.js` | đang bật | 9.8 |
| 39 | API tuỳ chỉnh tự học mọi lệnh | Dán địa chỉ và khoá, Javis tự tìm tệp mô tả API, lưu thành bản đồ để AI tra đúng lệnh; ở mức Toàn quyền thì ghi được, có trần số lần ghi. | 16 | LỚN | 0.693.0 | `server/api_map.py`, `server/api_spec.py`, `dashboard/api-map-menu.js` | đang bật | 9.7 |
| 40 | Thẻ Google Workspace chính chủ Google | Gmail, Lịch, Drive, Docs, Sheets, Slides, Tasks, Chat, Danh bạ qua máy chủ của Google, một lần đăng nhập. Việc nhạy cảm Google hỏi lại, Javis đưa câu hỏi cho anh. ĐỤNG câu 207 (Zero đi Google qua Composio). | 16 | LỚN | 0.647.0 | `server/google_workspace_mcp.py` | đang bật | 9.6 |
| 41 | Thẻ Google Maps | Tìm quán, cửa hàng, đối thủ quanh một khu vực kèm link Maps, tính đường, thời tiết. Cần một khoá Google Cloud. | 16 | LỚN | 0.702.0 | `system/mcp-catalog.json` | có sẵn trong kho, cần khoá | 9.2 |
| 42 | Đọc số liệu Fanpage, bài viết, Instagram | Lượt xem, tương tác, theo dõi của Trang và từng bài; nối Facebook là có luôn Instagram. | 16 | LỚN | 0.656.0, 0.662.0 | `system/plugins/meta-pages-graph/plugin.py` | đang bật | 9.7 |
| 43 | Supabase mức Chỉ đọc chạy được câu SELECT | Trước đây bị chặn hẳn. | 16 | NHỎ | 0.656.0 | `server/mcp_hub.py` | đang bật | 2.2 |
| 44 | Facebook: báo trước ngày hết hạn, thêm Trang dễ hơn | Thẻ ghi đăng nhập dùng tới ngày nào, còn dưới 7 ngày thì chuông báo. Thêm Trang không phải dán lại App secret. Hộp Trang đã nối có ô tìm. | 16, 23 | NHỎ | 0.652.0, 0.669.0, 0.730.0 | `server/oauth_expiry.py`, `dashboard/console-apps.js` | đang bật | 9.3 |
| 45 | Trang Ứng dụng: tài khoản thành dòng, chọn nhiều | Mỗi dịch vụ là danh sách dòng có chấm trạng thái và màu quyền; tài khoản cần xử lý lên đầu; tích nhiều dòng để đổi quyền, tạm dừng, xoá một lượt. | 16 | LỚN, đổi | 0.727.0 | `dashboard/connect-accounts.js`, `dashboard/console-apps.js` | đang bật | 9.2, 9.3 |
| 46 | Nối Cloudflare trong một khối | Bấm Kết nối là thấy nút Đăng nhập Cloudflare; khoá API thành dòng phụ. | 16 | NHỎ | 0.730.5 | `system/mcp-catalog.json` | đang bật | 9.3 |
| 47 | Nút "Cập nhật tất cả" trong Store | Từ 2 gói có bản mới thì có một nút cập nhật hết, kèm danh sách bản cũ, bản mới. | 17 | NHỎ | 0.725.0 | `dashboard/packs.js` | đang bật | 9.10 |
| 48 | Gói Store thêm được kết nối quét QR | Như Zalo cá nhân; màn quét hiện cảnh báo, phải tích "đã đọc" mới hiện mã. | 17, 16 | LỚN | 0.681.0 | `server/qr_login.py` | đang bật | 9.10, 9.3 |
| 49 | Kênh khách cài từ gói Store đầy đủ hơn | Kênh của gói có logo riêng, form tài khoản do gói khai, cảnh báo khi hai kênh cùng trả lời một mạng, nút Mở Kết nối; chạy ngay không cần khởi động lại. | 23, 17 | LỚN | 0.653.0, 0.675.1, 0.684.0 | `server/channels/__init__.py`, `server/channel_accounts.py` | đang bật | 12.3 |

### E. Hộp thư khách và bot

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 50 | Bàn với Agent ngay trong cuộc chat của khách | Cột phải Hộp thư có khung hỏi Agent đứng sau bot: nên xử lý sao, soạn tin, dạy bot. Agent đã đọc sẵn cuộc chat, khách không thấy. Gửi được tin Agent soạn, tick "Bot học câu này", đính kèm tệp, đổi model, nút Dừng, nút Gọi. Khung này chỉ đọc. | 20 | LỚN | 0.676.0, 0.681.4, 0.683.0, 0.705.0, 0.715.0 | `server/inbox_agent_chat.py`, `dashboard/inbox-agent-chat.js` | đang bật | 12.17 |
| 51 | Thẻ "Việc cho Agent" và "Lời nhắc" trong Bàn với Agent | Agent đề xuất việc thành thẻ để anh duyệt: chạy ngay hay hẹn giờ, anh chọn mức quyền trên thẻ. | 20, 08 | LỚN | 0.717.0 | `server/inbox_agent_chat.py` | đang bật | 12.17 |
| 52 | Đổi cộng sự chăm riêng một cuộc chat | Chọn cộng sự khác chăm khách này; khách khác của bot vẫn do cộng sự cũ. | 20, 21 | LỚN | 0.695.0 | `dashboard/inbox-agent-chat.js`, `server/conversations.py` | đang bật | 12.22 |
| 53 | Đổi tên cuộc chat, đồng bộ hai chiều | Đổi tên trong Javis thì nhóm Zalo, tên gợi nhớ Zalo, nhóm Telegram đổi theo, và ngược lại. | 20, 22 | LỚN | 0.654.0 | `server/conversations.py`, `server/channels/zalo_personal.py` | đang bật | 12.22 |
| 54 | Thẻ bài quảng cáo ở đầu cuộc chat | Khách nhắn từ quảng cáo Facebook thì Hộp thư hiện ảnh và chữ của bài quảng cáo; bot biết khách hỏi về món nào. | 20, 23 | LỚN | 0.664.0 | `server/messenger_bot.py`, `server/conversations.py` | đang bật | 12.13 |
| 55 | Mỗi cuộc chat ghi mạng nó đến từ | Logo đúng mạng (Instagram, TikTok, Shopee, Lazada...), lọc Hộp thư theo mạng. | 20 | LỚN | 0.666.0, 0.677.0 | `dashboard/conversations-filters.js`, `server/channel_accounts.py` | đang bật | 12.7 |
| 56 | Bình luận TikTok, Shopee, Lazada vào Hộp thư | Kênh cài từ Store đưa bình luận công khai vào mục Bình luận, có thẻ bài viết và nút Trả lời. | 20, 23 | LỚN | 0.737.0 | `server/channels/__init__.py`, `server/conversations.py` | đang bật (cần gói kênh) | 12.13 |
| 57 | Link và thông báo mở thẳng một cuộc chat | Báo cáo có link tới đúng cuộc chat; bấm thông báo "bot cần người thật" là tới đúng khách. | 20 | NHỎ | 0.642.0, 0.655.0 | `dashboard/conversations.js` | đang bật | 12.7 |
| 58 | Vài chỉnh nhỏ ở Hộp thư | Số điện thoại và email khách tách hai dòng sửa tại chỗ; nút Nhắn riêng dưới bình luận mở hẳn khung chat riêng; thanh chế độ bỏ nút "Javis soạn". | 20 | NHỎ | 0.681.4, 0.683.0, 0.689.2 | `dashboard/conversations.js` | đang bật | 12.13, 12.18 |
| 59 | Bot trả lời sau vài giây ngẫu nhiên | Mặc định chờ 3 tới 10 giây, có hiện "đang soạn tin"; anh nhận cuộc chat trong lúc chờ thì bot thôi gửi. | 21 | LỚN | 0.694.0 | `server/channel_context.py`, `dashboard/chatbots.js` | đang bật | 12.9 |
| 60 | Form bot chọn Cộng sự thay cho "Bot là ai" | Bot mang tên cộng sự, chọn bằng ô tìm; khối "Trả lời ở" thành thẻ. | 21 | NHỎ | 0.694.0 | `dashboard/chatbots.js` | đang bật | 12.8 |
| 61 | Bot hết lượt hoặc model quá tải thì trả lời bằng model kế tiếp | Công tắc trong cài đặt từng bot. Đây là "model dự phòng riêng cho khách" anh đã chọn Làm luôn ở câu 6 trên 9. | 21, 24 | LỚN | 0.687.0, 0.726.3 | `server/chatbot_store.py` | tắt sẵn | 12.21 |
| 62 | Bot nhắn riêng và gắn tên người bình luận | Dưới bình luận Fanpage bot gắn tên người viết; bật ở thẻ Trang thì bot được nhắn riêng một tin cho họ. | 21, 23 | LỚN | 0.682.0, 0.688.0 | `server/bot_private_reply.py` | gắn tên: bật; nhắn riêng: tắt sẵn | 12.13 |
| 63 | Bot đoán anh hay chị qua ảnh đại diện | Lần đầu trả lời một khách, một model xem ảnh đại diện một lần để chọn cách xưng hô. | 21 | LỚN | 0.680.0 | `server/customer_avatar.py` | bật sẵn, tắt được | 12.9 |
| 64 | Bot gửi ảnh sản phẩm lấy từ POS | Khách xin ảnh thì bot tra sản phẩm và gửi ảnh công cụ trả về; không có thì nói thẳng. | 21 | LỚN | 0.659.0 | `server/chatbot_runtime.py` | đang bật | 12.20, 9.4 |
| 65 | Bot chờ khách nhắn xong rồi trả lời một lần, trên mọi kênh | Trước chỉ Zalo cá nhân. Bot cũng nhắn nhiều tin ngắn trên Messenger, Zalo OA, Telegram, và nhớ mình đang chờ khách trả lời. | 21 | LỚN, đổi | 0.645.0, 0.655.0 | `server/channel_context.py` (chưa soi kỹ) | đang bật | 12.9 |
| 66 | Mọi bot có ô "Câu khó: im lặng và báo tôi" | Trước chỉ bot có nhóm; chỉnh được khoảng cách giữa hai lần báo chuông. | 21 | NHỎ | 0.645.0, 0.655.0 | `server/bot_need_human.py` | đang bật | 12.11 |
| 67 | Mỗi nhóm chọn riêng lúc AI lên tiếng | Nhóm này "Mọi tin", nhóm kia "Được gọi tên", đổi ngay ở bảng Thông tin. | 21, 20 | LỚN | 0.708.0 | `server/conversations.py` | đang bật | 12.19 |
| 68 | Ngoại lệ theo cuộc chat: chọn được nhóm, tìm theo ID | Ô tìm có tab Người và Nhóm, hiện ID dưới tên, tìm bằng ID. | 21 | NHỎ | 0.660.0, 0.699.0, 0.710.0 | `dashboard/chatbots.js` | đang bật | 12.4, 12.8 |
| 69 | Giờ trực của bot có múi giờ | Mặc định theo hệ thống; bán cho khách nơi khác thì chọn múi giờ của khách. | 21 | NHỎ | 0.729.0 | `dashboard/chatbots.js` | đang bật | 12.8 |
| 70 | Bot đọc tài liệu Google dài hơn | Sheet, Doc tới 500.000 ký tự; thẻ bot báo khi tài liệu bị cắt. | 21 | NHỎ | 0.712.5 | `server/bot_linked_docs.py` | đang bật | 12.9 |
| 71 | Messenger cảnh báo khi tin khách không về | Thẻ bot báo khả năng Meta chỉ chuyển tin của người có vai trong app. | 23 | NHỎ | 0.643.0 | `server/messenger_bot.py` (chưa soi kỹ) | đang bật | 12.13 |

### F. Model và giọng nói

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 72 | Hạn mức gói trên thẻ Model | Thẻ Claude Code và ChatGPT có hai thanh: phiên 5 giờ và tuần, kèm phần trăm và giờ làm mới. Grok, Antigravity chuyển đỏ khi gói từ chối. | 24, 25 | LỚN | 0.732.0 | `dashboard/console-models.js` | đang bật | 3.10, 3.9 |
| 73 | Nút Cập nhật cho Claude Code, Codex, Grok Build, Antigravity | Thẻ hiện bản đang chạy, lần cập nhật gần nhất, công tắc tự cập nhật mỗi ngày, nút cập nhật ngay; xong thì đọc lại danh sách model. | 24, 32 | LỚN | 0.716.0, 0.732.0 | `server/cli_updates.py`, `server/cli_self_update.py`, `server/codex_update.py`, `dashboard/cli-updates.js` | đang bật, tự cập nhật bật sẵn | 3.10, 13.4 |
| 74 | Cầu dao khi tài khoản gói bị khoá | Nhà cung cấp báo khoá một tài khoản thì Javis ngắt cả thẻ, chuyển sang thẻ kế, chuông báo; anh quyết mở lại. Thẻ Antigravity ghi rõ rủi ro bị khoá. | 24 | LỚN | 0.703.1, 0.709.0, 0.709.1 | `server/plan_ban.py` | đang bật | 3.9, 3.7 |
| 75 | Thẻ Muse (Meta) | Thêm Muse làm model dự phòng hay model việc nền, nhiều tài khoản một thẻ. Đường dùng cookie tài khoản là không chính thức, có thể bị khoá, cần chạy thêm Muse Gateway. | 24 | LỚN | 0.646.0, 0.668.0, 0.686.19 | `server/muse.py` | thử nghiệm | chưa có lát nào (gần nhất 3.5) |
| 76 | Chọn nhà cung cấp có sẵn trên thẻ tương thích | Ô chọn Kimi Code, GLM, MiniMax, Qwen, xAI, Mistral...: chọn tên là địa chỉ tự điền, có link lấy khoá. | 24 | LỚN | 0.662.0 | `server/provider_presets.py`, `dashboard/provider-presets.js` | đang bật | 3.5, 3.10 |
| 77 | Kết nối Claude làm hai bước | Đăng nhập claude.ai trước rồi lấy token dài hạn làm dự phòng; thẻ ghi rõ email, gói đang chạy, có nút Đổi tài khoản. | 24 | NHỎ, đổi | 0.661.0, 0.686.18 | `server/claude_auth.py` | đang bật | 3.4 |
| 78 | Chọn mic và loa cho cuộc gọi | Trong Cài đặt, mục Giọng nói. | 26 | NHỎ | 0.643.0 | `dashboard/audio-devices.js` | đang bật | 8.10 |

### G. Giao diện, cài đặt, hệ thống

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trạng thái | Lát Zero |
|---|---|---|---|---|---|---|---|---|
| 79 | Màn chào có cảnh núi | Hội thoại mới và mọi màn trống có ngôi sao, lời chào và cảnh núi (ngày có mặt trời, đêm có trăng sao); gửi tin đầu là nền tự mất. | 29 | NHỎ | 0.719.0, 0.722.0, 0.723.6 | `dashboard/chat-scene-light.svg`, `chat-scene-dark.svg`, `chat-stars.svg` | đang bật | 5.2 |
| 80 | Chọn cỡ chữ cho cả app | Bốn mức Nhỏ, Vừa, Lớn, Rất lớn; đổi ngay, mỗi máy nhớ riêng. | 29 | LỚN | 0.718.0 | `dashboard/text-size-box.js` | đang bật | 5.15 |
| 81 | Menu trái xếp lại | Nhóm "Làm việc" (Nhiệm vụ, Cộng sự, Team, Chatbot) lên đầu; mỗi lúc mở một nhóm; "Kết nối" đổi tên thành Ứng dụng, "Tích hợp" thành Webhook & API. | 29 | NHỎ, đổi | 0.720.0, 0.723.4, 0.723.5, 0.723.6 | `dashboard/console.js` | đang bật | 5.16 |
| 82 | Giao diện gọn hơn | Bỏ hàng tiêu đề đầu mỗi trang; nút chính cùng màu cam; chuyển trang không còn mờ dần; thông báo ngắn là thẻ tối gọn; đầu trang điện thoại chỉ còn menu và chuông. | 29 | NHỎ | 0.658.6, 0.717.2, 0.718.1, 0.724.1, 0.729.2, 0.730.2 | nhiều tệp trong `dashboard/` | đang bật | 5.2 |
| 83 | Tài khoản không phải chủ dùng được web | Người khác đăng nhập bằng tên và mật khẩu riêng, chat trong một làn bị nhốt (không lệnh máy, không ghi tệp trực tiếp), chỉ đọc bộ não được cấp, chuông riêng, kết nối chỉ dùng tới mức chủ cấp. ĐỤNG câu 2 trên 9 và câu 219, 220 (bản dùng thử: người khác chỉ qua Telegram). | 30 | LỚN | 0.730.1 tới 0.741.0 (nhiều bản liền nhau) | `server/accounts.py`, `server/access.py`, `server/member_chat.py`, `server/identity.py`, `server/route_access.json` | lõi có sẵn nhưng cần gói quản lý người dùng cài thêm; máy một người không đổi gì | 1.13, 1.14, Phần 14 |
| 84 | Màn cài đặt lần đầu | Bước đầu chọn ngôn ngữ và múi giờ; cài mới không hỏi mã kích hoạt (ai mở link trước thành chủ). | 32, 30 | LỚN, đổi 32.1 | 0.715.1, 0.728.0 | `dashboard/setup.js`, `server/admin_setup.py` | đang bật | 13.9, 1.13 |
| 85 | Trang Tài nguyên máy | Tải máy (CPU, bộ nhớ, ổ, mạng), tiến trình, biểu đồ tới 30 ngày, ngưỡng cảnh báo, dọn cache cũ. | 32 | LỚN | 0.731.0 | `server/routes/resources.py`, `dashboard/resources.js` | đang bật | chưa có lát nào (gần nhất 13.9) |
| 86 | Sức khoẻ hệ thống thành một tab | Lỗi việc nền 24 giờ gom theo nguyên nhân và lỗi giao diện, nay là tab của trang Tài nguyên máy. | 08 | LỚN, đổi 08.17 | 0.723.0, 0.733.0 | `dashboard/resources.js` | đang bật | 13.9, 7.8 |
| 87 | Ổ lưu trữ: "Cái gì đang chiếm ổ" và nút Nhờ AI dọn | Thanh màu và danh sách từ lớn tới nhỏ, mỗi dòng ghi Dọn an toàn, Hỏi trước hay Giữ nguyên; ổ sắp đầy có băng cảnh báo; nút điền sẵn câu nhờ AI dọn. | 32 | LỚN | 0.733.0, 0.738.0 | `server/disk_usage.py`, `dashboard/resources.js` | đang bật | 13.9 |
| 88 | Javis trên Windows tự bật lại khi treo | Một tác vụ kiểm mỗi phút, ba lần không trả lời thì khởi động lại; tắt chủ động thì đứng yên. | 32 | LỚN | 0.657.0, 0.724.4 | `server/windows_watchdog.py`, `javis-watchdog.ps1` | bật theo mục "Tự bật khi mở máy" | 13.3 |
| 89 | Tự dọn thư mục code và nhật ký Codex cũ | Chat Dev nghỉ quá 30 phút trả lại thư mục làm việc (không mất việc); nhật ký Codex quá 7 ngày bị xoá, giữ dưới 3 GB. | 28, 32 | NHỎ | 0.734.0, 0.736.0 | `server/worktree_janitor.py`, `server/codex_log_janitor.py` | bật sẵn, tắt được | 6.4, 3.6 |
| 90 | Cập nhật hỏng thì nói vì sao | Bản mới không khởi động được thì màn Cập nhật hiện dòng lỗi thay vì chỉ "Bản mới lỗi". | 32 | NHỎ | 0.646.1 | chưa soi tệp | đang bật | 13.4 |

### H. Món trùng với thứ anh đã bỏ (không đưa vào danh sách tích)

| # | Tên | Anh thấy gì | Nhóm | Cỡ | Bản | Code chính | Trùng món đã bỏ |
|---|---|---|---|---|---|---|---|
| 91 | Sao lưu bộ não lớn lên GitHub, báo chuông khi sao lưu lỗi | Đồng bộ không còn bị cắt sau 30 giây; lỗi hai lần liên tiếp thì chuông báo. | 32 | NHỎ | 0.664.3 | `server/backup_alert.py` | 32.6, 32.14 (câu 99, 137) |
| 92 | Bộ cài Mac là tệp .zip | Thay cho .dmg. | 32 | NHỎ | 0.686.2 | `packaging/macos/` | 32.21 (câu 110) |
| 93 | WhatsApp và WeChat | Thẻ bài quảng cáo cho WhatsApp, gói WhatsApp cá nhân quét QR, nút menu WeChat. | 23 | NHỎ | 0.664.0, 0.681.0, 0.708.2 | `server/whatsapp_bot.py` | 23.14, 23.15 (câu 133) |

Dòng 24 ở bảng B cũng thuộc loại này.

## 2. Tách ba loại

### (a) Tính năng người dùng thấy
93 dòng ở mục 1.

### (b) Thay đổi bên trong, sửa lỗi, an toàn (không cần tích)

1. **Tốc độ khi dữ liệu lớn** (0.724.3, 0.726.1, 0.727.3, 0.729.3, 0.677.5, 0.679.0): cột Lịch sử, trang Cộng sự, Hộp thư, trang Việc, thống kê, tìm trong Team nhanh hơn nhiều lần ở kho 100.000 cuộc chat; Hộp thư chỉ tải lại khi có chuyện mới (`server/inbox_live.py`).
2. **Mở app nhẹ hơn** (0.722.1, 0.723.3, 0.728.1): trang Cài đặt, Model, Ứng dụng chỉ nạp khi mở.
3. **Bot trả lời khách, sửa lỗi** (0.642.5, 0.686.3, 0.686.10, 0.689.3, 0.689.4, 0.705.1, 0.711.0, 0.712.5, 0.713.1, 0.726.3): bot nhớ đủ cả cuộc chat, không gửi trùng, không trả lời như trợ lý lập trình, không chen lời nhân viên, không lọt đường dẫn máy chủ tới khách, không chèn chữ rác tiếng Trung, Messenger không lỡ tin và tự phục hồi sau lỗi Meta.
4. **Zalo, sửa lỗi** (0.658.7, 0.665.2, 0.671.2, 0.686.11, 0.689.5, 0.689.6, 0.708.1, 0.708.2, 0.713.2, 0.731.7): không gửi nhầm người tên na ná, đọc ảnh và PDF trong nhóm, đăng nhập lại ngay trên thẻ, chat mã hoá hiện một dòng rõ ràng, bot biết mình bị tag sau khi khởi động lại.
5. **Model, sửa lỗi** (0.642.2, 0.645.1, 0.658.1, 0.664.1, 0.671.3, 0.686.8, 0.691.2, 0.706.1, 0.712.7, 0.731.10): mỗi cửa sổ chat giữ model riêng, việc nền đi đúng Thứ tự dùng, Anthropic API không dừng giữa chừng với model mới, máy chỉ nối OpenRouter vẫn chạy, hỗ trợ Astra 6.3.
6. **An toàn** (0.647.0, 0.656.0, 0.683.1, 0.690.0, 0.706.3, 0.707.1, 0.709.0, 0.713.0, 0.714.1, 0.714.2, 0.714.3, 0.715.0, 0.716.1, 0.729.1): phiên đăng nhập lưu dạng băm; mật khẩu và token không lọt sang công cụ con (`server/child_env.py`); Bàn với Agent chỉ đọc và không tự lưu luật từ chữ của khách; trợ lý không nhận "luật" từ chữ người khác; MCP mức Chỉ đọc không chạy được công cụ ghi có tên lạ; gửi Gmail cần Toàn quyền; Team cần duyệt không dựng được kho git giả.
7. **Nền cho nhiều tài khoản** (0.730.1, 0.731.1, 0.731.3, 0.731.5, 0.731.9, 0.731.13, 0.732.1, 0.732.2): mỗi yêu cầu mang tên tài khoản, bảng khai ai được dùng từng đường (`server/route_access.json`), mỗi dòng dữ liệu ghi ai tạo. Phần anh thấy được là dòng 83.
8. **Plugin và gói** (0.675.1, 0.686.13, 0.712.3, 0.727.1, 0.731.2, 0.731.11): phần lõi plugin dựa vào có số riêng, plugin cần Javis mới hơn thì không nạp (`server/plugin_api.py`); cài gói trên Windows không lỗi đường dẫn sâu.
9. **Hạ tầng phát hành của chính Javis** (0.685.0 tới 0.686.20, 0.658.5): mã nguồn, cập nhật, Store đi qua git.javisos.com; ảnh Docker chuyển nơi lưu; mỗi thay đổi được Claude soát trước khi phát hành. Zero không dùng đường này.
10. **Windows, Docker, VPS, sửa lỗi** (0.642.3, 0.645.1, 0.646.1, 0.671.5, 0.671.6, 0.697.2, 0.705.2, 0.712.5, 0.717.1): không tự mất kết nối, chạy trên Python 3.15, trang Trình duyệt tắt theo Javis, tạo tệp trùng tên không xoá trắng tệp cũ.

### (c) Phần "Harness" và cá nhân hoá riêng của máy này (commit "Personal: ...")

Sau commit gốc có 18 commit "Personal:", gom thành 6 món. Zero đã thiết kế lại các thứ này theo cách của nó, nên không cần tích.

| # | Món | Commit | Code chính | Ở Zero |
|---|---|---|---|---|
| c1 | Tách bộ não: mỗi bộ não giữ riêng trạng thái, cài đặt, kết nối, năng lực, Store, đăng nhập, webhook, kênh, bot, model, tài khoản gói; trang việc, chuông, chat, Hộp thư, mức dùng chỉ hiện một bộ não | 15 commit ngày 15/12, từ `04ebd9148` tới `07b61ca8c` | `server/brain_isolation.py`, `brain_scope.py`, `brain_run.py`, `brain_kept.py`, `brain_only.py` | Bộ não tách sẵn từ thiết kế (lát 1.9 đã xong, 3.13, 8.2, 12.4) |
| c2 | Telegram chỉ gửi điều cần anh quyết, trên bot quản trị của từng bộ não | `01f28347a`, `c3faa2531` | `server/tg_owner_gate.py` | Lát 8.4 (mã gốc 05.7) |
| c3 | Vai từng người trên bot Telegram (chủ, cộng tác, chỉ hỏi, chưa khai) | `9d198352e`, `c3faa2531` | `server/tg_roles.py` | Lát 8.3 (mã gốc 05.12, 05.13) |
| c4 | Bot Telegram làm tiếp lượt bị khởi động lại cắt, đọc tin tới lúc tắt máy, tự gửi tệp được hỏi | `188abc462`, `4ae388b7b` | `server/channel_turns.py`, `server/telegram_bot.py` | Lát 8.5, 8.6 (mã gốc 05.19, 05.23) |
| c5 | Lời chị Nhi, anh Cường sửa trên Telegram thành luật sau khi anh duyệt | `1ee1d5641` | `server/tg_complaints.py` | Lát 11.8 (mã gốc 34.19) |
| c6 | Bộ não không được cấp đăng nhập Claude của máy thì luôn chạy bằng token; dòng chờ và nhật ký dùng tên trợ lý của bộ não | `577f0c058`, `f0417587f` (18/12) | `server/claude_auth.py`, `server/main.py` | Lát 3.13, 14.4 (mã gốc 05.25) |

## 3. Đánh dấu so với các câu trả lời cũ của anh

**Trùng 58 món đã bỏ, không vào danh sách tích:** dòng 24 (tự chọn model, mã 24.14 và 24.15), 91 (sao lưu GitHub, 32.6), 92 (bộ cài Mac, 32.21), 93 (WhatsApp, WeChat, 23.14 và 23.15). Ngoài ra vài sửa lỗi ở loại (b) cũng thuộc món đã bỏ: trợ lý bật Auto không làm việc ngoài vai (0.727.2, mã 03.47), Tailscale trên macOS (0.665.1, mã 31.7), cầu dao cho ChatGPT Live và vẽ ảnh bằng gói ChatGPT (0.709.1, mã 26.9 và 27.8).

**Không trùng 58 món nhưng đụng một câu trả lời khác của anh, vẫn để trong danh sách tích kèm ghi chú:**
- Dòng 23 (trợ lý nhớ model chọn khi chat): câu 178 nói chat chuyên gia luôn theo model của bộ não.
- Dòng 27 (trợ lý tự thả cảm xúc): câu 130 chỉ giữ bộ phán xử Team ở dạng hẹp.
- Dòng 32 (tự học chỉ khi anh chat): câu 104 chọn đọc lại chat mỗi đêm.
- Dòng 40 (Google Workspace chính chủ): câu 207 chọn Google qua Composio.
- Dòng 83 (tài khoản khác dùng web): câu 2 trên 9 chọn người khác chỉ qua Telegram; Zero có thiết kế người và cấp riêng.
- Dòng 4 (mục tiêu không còn bước duyệt): câu 3 trên 9 chọn chỉ hỏi thẻ cho tiền chi ra và xoá hẳn, nên hợp hướng.
- Dòng 81 (menu trái): câu 23 gộp bốn trang việc thành một trang Việc, nên menu Zero sẽ khác sẵn.

**Thêm rồi tự gỡ trong chính khoảng này, không kê:** "Bot hỏi người phụ trách rồi báo lại khách" thêm ở 0.644.0, bỏ ở 0.660.0. Con số cạnh mục Nhiệm vụ thêm ở 0.721.0, bỏ ở 0.723.4.

## 4. DANH SÁCH ĐỂ TÍCH

89 món, xếp theo mức anh hay chạm tới. Số trong ngoặc đầu dòng là số dòng ở bảng mục 1. Cuối dòng là ước lượng thô số phiên code nếu mang sang (một phiên là một buổi code nhỏ; có thể lệch một nửa). Tích hết thì khoảng 110 tới 130 phiên.

**Dùng hằng ngày trong chat và trang việc**
1. [ ] (1) Thẻ "máy kiểm chưa đạt" ngay trong chat và Telegram, có nút Dùng kết quả và Làm lại, tích chỗ cần làm lại. 2 phiên.
2. [ ] (6) Dòng trạng thái trên cùng: việc đang chạy ngầm, tin cần anh, đếm ngược lịch hẹn. 2 phiên.
3. [ ] (7) Chuông là một danh sách có nút lọc thay cho ba tab. 2 phiên.
4. [ ] (4) Mục tiêu tự chạy không bước duyệt, thẻ một dòng; dừng, tạm dừng, làm tiếp bằng lời. 2 phiên.
5. [ ] (2) Thẻ "Cần bạn" và "Đang chờ" nói rõ việc và làm được ngay trên thẻ. 1 phiên.
6. [ ] (8) Lời nhắc việc, thói quen hiện thẻ có ô tick ngay trong chat. 1 phiên.
7. [ ] (9) Kết quả nhắc hẹn gọn thành một dải; nhắc thuần chỉ vào chuông. 1 phiên.
8. [ ] (34) Xem Excel, Word và Bản đọc PDF ngay trong trang. 3 phiên.
9. [ ] (80) Chọn cỡ chữ cho cả app, bốn mức. 1 phiên.
10. [ ] (81) Menu trái: nhóm Làm việc lên đầu, mỗi lúc mở một nhóm, tên Ứng dụng và Webhook & API. Nửa phiên.
11. [ ] (79) Màn chào có cảnh núi ở hội thoại mới và các màn trống. Nửa phiên.
12. [ ] (82) Giao diện gọn: bỏ hàng tiêu đề trang, nút chính một màu, chuyển trang tức thì, thông báo ngắn dạng thẻ tối. Nửa phiên.
13. [ ] (12) Bấm kết quả tìm lịch sử là tới đúng tin; xoá chat thì xoá luôn tệp đã gửi. 1 phiên.
14. [ ] (13) Video trong bộ não phát ngay trong chat. Nửa phiên.
15. [ ] (11) Xếp chat vào dự án bằng lời, và công tắc tự xếp (tắt sẵn). 2 phiên.
16. [ ] (35) Thanh công cụ trình sửa một hàng, tự lưu không cần nút Lưu, thanh định dạng sát bàn phím điện thoại. 2 phiên.
17. [ ] (36) Tải cả thư mục có phần trăm thật; trang Tệp gọn trên điện thoại. 1 phiên.
18. [ ] (17) Nút bấm dưới tin Telegram (Đăng, Sửa, Bỏ). 1 phiên.
19. [ ] (18) Javis đọc thành tiếng thì Telegram nhận tin thoại thật. Nửa phiên.
20. [ ] (19) Công tắc hiện hay ẩn dòng công cụ dưới câu trả lời trên Telegram, Zalo. Nửa phiên.
21. [ ] (10) Đổi trợ lý phụ trách cho lịch có sẵn bằng một câu. Nửa phiên.
22. [ ] (3) Bước kiểm việc soát cả con số, chỉ đánh trượt khi chỉ ra được số sai. 1 phiên.
23. [ ] (5) Mục tiêu kẹt thì thẻ nói cách gỡ, tự đóng sau 3 ngày. Nửa phiên.
24. [ ] (15) Mức suy nghĩ mặc định là High. Dưới nửa phiên.

**Cộng sự, Team, trí nhớ**
25. [ ] (21) Một cộng sự làm được nhiều dự án, chat mới rơi đúng dự án. 2 phiên.
26. [ ] (22) Vòng màu quanh ảnh cộng sự cho biết đang làm, xong, hay cần anh. 1 phiên.
27. [ ] (25) Trí nhớ cộng sự tìm theo nhu cầu thay vì nạp cả tệp. 3 phiên.
28. [ ] (27) Trợ lý tự thả cảm xúc vào tin của anh, ở chat riêng và Team. Đụng câu 130. 2 phiên.
29. [ ] (28) Chọn khung khi tải ảnh đại diện, bấm ảnh xem cả tấm. 1 phiên.
30. [ ] (29) Tab Công việc của cộng sự liệt kê cả việc định kỳ, gấp việc đã xong. Nửa phiên.
31. [ ] (23) Trợ lý nhớ model và mức suy nghĩ anh chọn khi chat. Đụng câu 178: tích là đổi câu đó. 1 phiên.
32. [ ] (30) Hỏi Wiki bằng công cụ tìm, đỡ token; có bản đồ wiki. 2 phiên.
33. [ ] (31) Javis thấy đủ mọi skill và chọn theo trọn mô tả. 2 phiên.
34. [ ] (26) Bài học của trợ lý phải có bằng chứng mới được nhớ. 1 phiên.
35. [ ] (32) Tự học chỉ chạy khi anh đang chat, không học chat của khách. Đụng câu 104. Nửa phiên.
36. [ ] (33) Team cần duyệt: duyệt đọc một trang web một lần cho cả việc. Nửa phiên.

**Hộp thư khách và bot**
37. [ ] (50) Bàn với Agent ngay trong cuộc chat của khách: hỏi cách xử lý, nhờ soạn tin, dạy bot. 4 phiên.
38. [ ] (51) Trong Bàn với Agent, Agent đề xuất việc và lời nhắc thành thẻ để anh duyệt. 2 phiên.
39. [ ] (52) Đổi cộng sự chăm riêng một cuộc chat. 1 phiên.
40. [ ] (53) Đổi tên cuộc chat, đồng bộ hai chiều với Zalo và Telegram. 2 phiên.
41. [ ] (54) Khách nhắn từ quảng cáo thì Hộp thư hiện thẻ bài quảng cáo. 1 phiên.
42. [ ] (55) Mỗi cuộc chat hiện logo mạng nó đến từ, lọc theo mạng. 1 phiên.
43. [ ] (56) Bình luận TikTok, Shopee, Lazada vào Hộp thư. 2 phiên.
44. [ ] (57) Link và thông báo mở thẳng đúng cuộc chat của khách. Nửa phiên.
45. [ ] (58) Chỉnh nhỏ Hộp thư: tách số điện thoại và email, nút Nhắn riêng mở khung riêng. Nửa phiên.
46. [ ] (59) Bot chờ vài giây ngẫu nhiên rồi mới trả lời, có hiện đang soạn. 1 phiên.
47. [ ] (60) Form bot chọn Cộng sự thay cho ô "Bot là ai". Nửa phiên.
48. [ ] (61) Bot hết lượt hay model quá tải thì trả lời bằng model kế tiếp (tắt sẵn). 1 phiên.
49. [ ] (62) Bot gắn tên người bình luận, và được nhắn riêng cho họ (tắt sẵn). 2 phiên.
50. [ ] (63) Bot đoán anh hay chị qua ảnh đại diện của khách. 1 phiên.
51. [ ] (64) Bot gửi ảnh sản phẩm lấy từ POS khi khách xin. 1 phiên.
52. [ ] (65) Bot chờ khách nhắn xong rồi trả lời một lần, trên mọi kênh; nhắn nhiều tin ngắn. 2 phiên.
53. [ ] (66) Mọi bot có ô "Câu khó: im lặng và báo tôi". Nửa phiên.
54. [ ] (67) Mỗi nhóm chọn riêng lúc AI lên tiếng. 1 phiên.
55. [ ] (68) Ngoại lệ theo cuộc chat chọn được cả nhóm, tìm theo ID. 1 phiên.
56. [ ] (69) Giờ trực của bot có múi giờ riêng. Nửa phiên.
57. [ ] (70) Bot đọc Google Sheet, Doc dài tới 500.000 ký tự. Nửa phiên.
58. [ ] (71) Thẻ bot Messenger cảnh báo khi tin khách không về. Nửa phiên.

**Kết nối ứng dụng, Store, trình duyệt**
59. [ ] (45) Trang Ứng dụng: tài khoản thành dòng, tích nhiều dòng để đổi quyền, tạm dừng, xoá. 2 phiên.
60. [ ] (38) Thêm MCP bằng dán một link, đăng nhập một chạm. 2 phiên.
61. [ ] (39) API tuỳ chỉnh: dán địa chỉ và khoá là Javis tự học mọi lệnh. 3 phiên.
62. [ ] (40) Thẻ Google Workspace chính chủ Google. Đụng câu 207 (Composio). 2 phiên.
63. [ ] (41) Thẻ Google Maps: tìm quán, đối thủ, tính đường. Nửa phiên.
64. [ ] (42) Đọc số liệu Fanpage, từng bài viết và Instagram. 1 phiên.
65. [ ] (43) Supabase mức Chỉ đọc chạy được câu SELECT. Nửa phiên.
66. [ ] (44) Facebook: báo trước ngày hết hạn đăng nhập, thêm Trang không dán lại khoá, ô tìm Trang. 1 phiên.
67. [ ] (46) Nối Cloudflare gọn trong một khối. Nửa phiên.
68. [ ] (47) Nút "Cập nhật tất cả" trong kho gói. 1 phiên.
69. [ ] (48) Gói trong kho thêm được kết nối quét QR, có cảnh báo trước khi hiện mã. 2 phiên.
70. [ ] (49) Kênh khách cài từ gói: logo riêng, form tài khoản, cảnh báo trả lời trùng. 2 phiên.
71. [ ] (37) Trang Trình duyệt: Chromium thật trong trang, Lưu đăng nhập sang Cookies. 4 phiên.
72. [ ] (20) Webhook chạy thẳng một công cụ, không qua AI. 1 phiên.
73. [ ] (16) Cổng cho AI bên ngoài ghi vào bộ não mặc định, kết quả tự đi kèm lần gọi sau. 1 phiên.

**Model và giọng nói**
74. [ ] (72) Thẻ gói ở trang Model hiện hạn mức phiên 5 giờ và tuần. 2 phiên.
75. [ ] (73) Nút Cập nhật và tự cập nhật mỗi ngày cho Claude Code, Codex, Grok Build, Antigravity. 2 phiên.
76. [ ] (74) Cầu dao: tài khoản gói bị khoá thì ngắt thẻ, chuyển thẻ kế, báo chuông. 1 phiên.
77. [ ] (76) Ô chọn nhà cung cấp có sẵn (Kimi Code, GLM, MiniMax...) trên thẻ tương thích. 1 phiên.
78. [ ] (75) Thẻ Muse của Meta. Đường không chính thức, có rủi ro bị khoá tài khoản. 3 phiên.
79. [ ] (77) Kết nối Claude hai bước, thẻ ghi rõ email và gói. 1 phiên.
80. [ ] (78) Chọn mic và loa cho cuộc gọi. Nửa phiên.
81. [ ] (14) Chat cũ nghỉ hơn 1 giờ mở mạch mới cho đỡ token; bảng "Vì sao tốn token". 1 tới 2 phiên.

**Hệ thống và cài đặt**
82. [ ] (85) Trang Tài nguyên máy: tải máy, biểu đồ, ngưỡng cảnh báo. 2 phiên.
83. [ ] (87) Ổ lưu trữ: "Cái gì đang chiếm ổ", cảnh báo sắp đầy, nút Nhờ AI dọn. 2 phiên.
84. [ ] (86) Sức khoẻ hệ thống thành một tab của trang Tài nguyên máy. 1 phiên.
85. [ ] (88) Trên Windows tự bật lại khi máy chủ treo. 1 phiên.
86. [ ] (89) Tự dọn thư mục code của chat đã nghỉ và nhật ký Codex cũ. 1 phiên.
87. [ ] (90) Cập nhật hỏng thì nói rõ vì sao. Nửa phiên.
88. [ ] (84) Màn cài đặt lần đầu hỏi ngôn ngữ và múi giờ trước. 1 phiên.
89. [ ] (83) Người khác có tài khoản riêng dùng được web trong một làn bị nhốt. Đụng câu 2 trên 9; Zero đã có thiết kế người và cấp riêng. Từ 8 phiên trở lên.

## 5. Thứ danh mục gốc ghi "Javis có" nhưng cây đang chạy đã không còn

Đêm 15/12 cây gộp thay cây cũ (ghi nhận `reset` trên nhánh `ca-nhan`, 22:32). So `7abbf0f58` với HEAD, các tệp sau đã bị xoá khỏi kho, và tìm chữ trong `server/`, `dashboard/`, `system/` ở HEAD không còn thấy:
- 63 tệp `server/harness_*.py`, cả thư mục `server/loi/` (67 tệp), plugin `system/plugins/javis-harness`, `dashboard/harness-panel.js`: nút dừng khẩn, Bảng Harness, sổ việc AI, cổng kiểm plugin và skill của Harness.
- `server/cskh_output_gate.py` (cổng kiểm câu trả lời khách), `server/nini_chan.py`, `server/zalo_scope.py`.
- `dashboard/office.html` cùng thư viện 3D (trang Văn phòng AI 3D).
- `server/tg_auto_model.py` (tự chọn model cho tin Telegram, anh cũng đã bỏ ở câu 134).

Hệ quả cho kế hoạch: mục 2 của `ke-hoach-chay-nhanh.md` đề nghị làm "những thứ anh nhìn thấy ở Javis" gồm nút dừng khẩn 33.1, Bảng Harness 33.9, và lát 11.11 Văn phòng 3D, lát 12.10 cổng kiểm câu trả lời ghi "Javis có". Với Javis đang chạy hôm nay thì những món này không còn. Người kiểm kê KHÔNG soát từng mã trong 669 mã LỚN, chỉ thấy ở mức tệp; cần một lượt soát riêng nếu anh muốn danh mục gốc khớp Javis hiện tại.

## 6. Bản gốc đã ra tiếp 0.742.0 tới 0.776.0 (15/12 tới 21/12), máy anh chưa cài

Đọc từ tiêu đề bản phát hành trên nhánh `origin/main` đã tải sẵn trong kho; chưa soi code, chưa đưa vào danh sách tích. Nếu anh muốn, cần một lượt kiểm kê riêng.

- Nhiều người dùng chung một máy, làm tiếp rất mạnh (khoảng 20 bản): mỗi người có lịch sử chat, chuông, ngôn ngữ, menu, ảnh đại diện riêng; nối Telegram hay Zalo của mình; link mời và mật khẩu tạm; đặt nhắc hẹn, việc, vòng lặp từ chat của mình; đọc và trả lời chat khách được chủ chia; nhật ký hành động và mức dùng theo người.
- Bộ não con (Sub Brain): mỗi người một bộ não con riêng, dùng chung trợ lý, skill, quy trình của bộ não chính (0.748.3 tới 0.749.0, 0.766.0, 0.770.1).
- Người thật trong chat Team, mỗi tin ghi đúng người gửi (0.751.0).
- Câu trả lời dạng hình trong chat và danh sách tick nối với Việc của tôi (0.755.0).
- Plugin thêm được một mục menu mở trang của nó trong Javis (0.754.0).
- Gói Store có chữ ký và đường quay về bản trước; gói cài là bật, bỏ nút bật tắt (0.764.0, 0.768.0).
- Đổi tài khoản gói và khoá API ngay từ bảng mức dùng, kèm số dư khoá (0.759.0); nối tài khoản bằng khoá API và thử đường REST từ chat (0.762.0).
- Bot im khi nhân viên đã trả lời, giữ tin im lặng trong Hộp thư (0.756.0); gỡ nhiều Trang Facebook một lượt (0.747.0).
- Giới hạn dung lượng phiên Codex và hiện ngân sách ổ của AI trên máy (0.760.0, 0.763.0).
- Bot Telegram của chủ chỉ trả lời chat được phép (0.743.0); kiểm gói và plugin trước khi cập nhật lõi (0.746.0); đếm lượt cài hằng ngày, bật sẵn, có công tắc (0.767.0).

## 7. Chỗ không chắc

1. **Chưa chạy Javis.** Cột Trạng thái dựa trên nhật ký phát hành và mặc định trong code, không dựa trên cấu hình thật của máy anh. Một món ghi "đang bật" có thể đang tắt trên máy anh và ngược lại.
2. **Món chỉ thấy trong nhật ký, chưa tìm ra tệp code rõ ràng:** dòng 15 (mức suy nghĩ mặc định High), 33 (duyệt một lần cho cả việc), 90 (cập nhật hỏng nói vì sao). Các dòng ghi "chưa soi kỹ" (5, 9, 16, 23, 32, 65, 71) có tệp liên quan nhưng người kiểm kê chưa mở đọc hàm.
3. **Mức xác nhận trong code không đều.** Những dòng có tệp riêng mới (ví dụ `doc_view.py`, `browser_panel.py`, `muse.py`, `inbox_agent_chat.py`, `resources.js`, `status-line.js`) đã xác nhận tệp có ở HEAD và không có ở commit gốc. Các dòng còn lại xác nhận bằng chuỗi chữ giao diện trong `dashboard/i18n/vi.json` hoặc bằng tìm chữ, không đọc từng hàm.
4. **Phần Sửa lỗi và Bảo mật của nhật ký** chỉ đọc khoảng 100 ký tự đầu mỗi gạch đầu dòng. Có thể sót một thay đổi người dùng thấy nằm trong mục sửa lỗi.
5. **Cột Cỡ và cột Lát Zero là nhận định của người kiểm kê**, chưa ai đối chiếu với phiếu của từng lát. Vài món có thể đã nằm sẵn trong một lát dưới tên khác.
6. **Dòng 5** (mục tiêu kẹt): nhật ký gọi là "việc Auto". Người kiểm kê hiểu là mục tiêu /goal, không phải công tắc Auto của cộng sự (món anh đã bỏ, 03.47). Nếu hiểu sai thì dòng này thuộc món đã bỏ.
7. **Ngày chốt danh mục gốc.** Tệp gốc ghi tạo ngày 13/12 và commit `7abbf0f58` (12/12, bản 0.641.1). Nếu thật ra danh mục được đọc trên một cây khác mới hơn thì bảng này kê thừa; ba phép thử (Muse, trang Trình duyệt, Bàn với Agent đều vắng trong danh mục gốc) cho thấy không phải vậy.
8. **Mục 5** chỉ so ở mức tệp và tìm chữ. Một tính năng có thể đã được viết lại dưới tên tệp khác trong đợt tách bộ não mà người kiểm kê không nhận ra.
9. **Thư mục `changelog.d\`** chỉ còn tệp README, tức không có thay đổi nào chờ đánh số trên máy này. Không có khoảng thời gian nào trong 0.642.0 tới 0.741.0 bị bỏ không đọc.
10. **Ước lượng số phiên** là thô, chưa tính công thiết kế lại theo Nguyên lý của Zero.
