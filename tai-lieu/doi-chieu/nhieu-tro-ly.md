# Đối chiếu: nhiều trợ lý trên một giao diện

Xem ngày 30/12/2026. **Tất cả chỉ đọc tả, không thấy tận mắt màn nào.** Số lần bấm là đếm từ lời hướng dẫn.

## Kết luận
Hướng đã duyệt đúng. Grok Bot là bài học ngược: nhiều bot chung một máy, và hãng tự dặn đừng coi bot riêng là ranh giới bảo mật. [X2]
Zero hiện còn hai đường làm lẫn dữ liệu giữa các trợ lý: điểm 1 và 2 ở mục "Nên sửa".

## Đổi chỗ và tạo mới

| Ứng dụng | Đổi ở đâu, mấy lần bấm | Lúc tạo hỏi gì |
|---|---|---|
| Claude | Tài khoản: tên ở góc dưới trái, 2 lần, dấu xanh ở cái đang dùng [C1]. Dự án: trang Projects, cái đã ghim nằm ở thanh bên [C2] | Tên, mô tả; gói nhóm hỏi thêm ai thấy [C2] |
| ChatGPT | Workspace: menu hồ sơ, tên workspace, chọn: 3 lần. Điện thoại: thanh bên [O1, O2]. Dự án ở thanh bên [O3] | Tên; hình và màu tuỳ chọn [O3] |
| Gemini | Tài khoản: ảnh ở góc trên phải, 2 lần [G1, diễn đàn]. Notebook ở thanh bên [G2] | Tên, câu mở đầu, thêm nguồn [G2] |
| Grok | Workspace: góc dưới trái [X1]. Bot: ngay thanh bên, ghim được [X3] | Bot: tên, hình, màu. Việc của bot thì nói ở tin đầu [X3]. Projects: không tìm thấy trang chính hãng |
| Meta Business | Danh sách ở đầu trang [M1, tóm] | Không tìm thấy |
| Slack | Hình góc trên trái, 2 lần. Bật cột hình thì còn 1 lần. Có phím tắt, kéo để xếp [S1] | Không tìm thấy |
| Notion | Tên ở cuối thanh bên, 2 lần, có phím tắt [N1] | Không tìm thấy [N1] |

Slack hiện số ở từng workspace có tin chưa đọc. [S2]

## Thêm người thì họ thấy gì
- **Claude:** thấy tài liệu và chỉ dẫn, trò chuyện vẫn riêng. Có thư báo tên dự án và mức quyền. [C3]
- **ChatGPT:** thấy cả trò chuyện, tệp, danh sách người. Hai bên đều nhận thư. [O3]
- **Gemini Notebook:** người xem đọc được mọi nguồn và ghi chú. [G3]
- **Grok Team Bot:** trò chuyện riêng, chủ bot cũng không đọc được. Mọi người dùng chung ứng dụng chủ đã nối. [X4]
- **Slack:** thêm người vào tin nhắn nhóm thì chọn cho xem lại bao nhiêu chuyện cũ. [S3]
- **Meta:** người kia phải nhận lời, mặc định quyền cơ bản. [M1, tóm]
- **Notion:** thư mời có liên kết. [N1] Lời báo họ thấy gì: không tìm thấy.

## Đưa tệp sang chỗ khác
- **Notion:** tên là "Move to" nhưng thật ra là chép, bản gốc ở nguyên. Phải bấm "I understand, duplicate". Bản gốc đổi về sau: trang không nói. [N2]
- **ChatGPT:** đổi workspace không mang dữ liệu theo. Chép sang Business thì không chọn được từng tệp. [O1]
- **Claude:** đưa tệp giữa hai dự án: không tìm thấy. Google Docs trong dự án tự cập nhật. [C4, tóm]
- **Gemini Notebook:** nguồn từ Drive tự cập nhật sau vài phút. Mất quyền ở bản gốc thì mất nguồn. [G4]
- **Grok, Meta, Slack:** không tìm thấy.

Không tìm thấy hãng nào báo "bản gốc đã đổi" rồi để người dùng quyết.

## Trợ lý trả lời khách
- **Meta Business Agent:** dạy bằng thông tin tiệm, câu hỏi hay gặp, tệp, website. [M2] Có thể tự nhớ điều mới từ tin chủ trả lời tay. [M3] Thử với danh sách số chọn trước. [M4] Tệp cũ không xoá thì cả hai bản cùng sống. [M5, bên ngoài] Cách tách dữ liệu nội bộ: không tìm thấy.
- **ChatGPT Business Agent:** dựng từ website và bảng hàng, không dùng dữ liệu của plugin ChatGPT riêng. Xem lại, thử, rồi mở. Bật tự mở thì ba ngày sau tự chạy. [O4]
- **OpenAI Presence:** chỉ có hiểu biết và quyền cần cho một việc. [O5, tóm]
- **Google:** CX Agent Studio chỉ tra trong kho đã chọn. [G5] Business Agent lấy từ Merchant Center và website. [G6, tóm]

## Zero lấy gì
1. **Dấu ở cái đang dùng, tối đa 2 lần bấm** (Claude): biết mình ở đâu.
2. **Số việc chờ trên từng trợ lý** (Slack): biết phải vào đâu.
3. **Trò chuyện riêng khi thêm người** (Claude, Grok): ChatGPT mở hết, dễ lộ.
4. **Nói thẳng là chép** (Notion): khỏi tưởng bản gốc đã đi.
5. **Thử trước, người bấm mới mở** (Meta, ChatGPT).

## Zero bỏ gì
- **Tự đồng bộ tệp** (Gemini): sửa bảng nội bộ là lộ cho khách.
- **Tự mở sau ba ngày** (ChatGPT): chủ chưa duyệt.
- **Tự học từ tin chủ trả lời** (Meta): phải hỏi rồi mới nhớ.
- **Máy và đăng nhập chung** (Grok): trái với tách hẳn.
- **Nhiều mức quyền:** cần giấu thì tạo trợ lý khác.

## Nên sửa trong thiết kế
Xếp theo mức đáng làm. Điểm 1, 2 đọc từ mã, chưa chạy thử.

1. **Bỏ `hoi_bo_nao_khac`** (`zero/mang/bo_nao.py`). Công cụ này cho lượt của Chủ đọc mọi bộ não, kể cả nơi Chủ không vào. Trái với "chỉ thấy tên và ai dùng". Bài kiểm phải quét cả công cụ của model, không chỉ đường API.
2. **Chữ đang gõ ở lại trợ lý cũ.** `doiNao` (`web/js/chinh.js`) đang mang chữ sang trợ lý mới. Chữ nội bộ có thể rơi vào trợ lý khách.
3. **Trợ lý khách phải thử rồi mới bật.** Thiết kế chưa có. Thêm "Thử như khách" và "Bật trả lời khách".
4. **Lời báo lúc thêm người phải kể cả ứng dụng.** Mẫu: "Lan sẽ thấy 12 tài liệu và dùng được KiotViet đã nối ở đây. Lan không thấy trò chuyện riêng của bạn."
5. **"Đưa bản mới" thay bản cũ và soát lại.** Giữ các cột đã bỏ, có cột mới thì hỏi. Dòng báo chỉ hiện cho người vào được cả hai bên, để không lộ tên trợ lý gốc.
6. **Đổi chấm báo thành số ở từng dòng.** Chỉ đếm việc chờ chính người đó bấm.
7. **Ba câu lúc tạo, chỉ câu đầu bắt buộc.** "Ai dùng" mặc định "Chỉ mình tôi", tài liệu để sau được.
8. **Trợ lý khách có nhãn "Trả lời khách" ở chỗ đổi và ô soạn.** Suy luận, không lấy từ hãng nào.

Giữ nguyên: chỗ đổi ở góc trên như Slack, thùng rác 30 ngày. Claude xoá dự án là mất hẳn. [C2]

## Nguồn
"Tóm": chỉ đọc tóm tắt của máy tìm. Còn lại đọc trang chính hãng qua công cụ.
- C1 `support.claude.com/en/articles/9267400`; C2 `.../9519177`; C3 `.../9519189`; C4 `.../10166901`
- O1 `help.openai.com/en/articles/8801848`; O2 `.../8265430` (tóm); O3 `.../10169521`; O4 `.../20001635`; O5 `openai.com/index/introducing-openai-presence`
- G1 `support.google.com/gemini/thread/444044411` (tóm); G2 `support.google.com/gemini/answer/16972047`; G3 `support.google.com/notebooklm/answer/16206563`; G4 `.../16215270`; G5 `docs.cloud.google.com/gemini-enterprise-cx/cx-agent-studio/tool/data-store`; G6 `support.google.com/merchants/answer/16410382`
- X1 `docs.grok.com/grok/user-guide`; X2 `docs.grok.com/grok-bot/faq.md`; X3 `.../bots.md`; X4 `.../team-bots.md`
- M1 `facebook.com/business/help/2169003770027706` và `194409588912570`; M2 `developers.facebook.com/documentation/meta-business-agent/capabilities`; M3 `faq.whatsapp.com/1868464300583929`; M4 `developers.facebook.com/.../meta-business-agent/get-started`; M5 `eesel.ai/blog/meta-muse-for-knowledge-base-management` (hãng khác viết)
- S1 `slack.com/help/articles/1500002200741`; S2 `.../360025446073`; S3 `.../1500002969782`
- N1 `notion.com/help/create-delete-and-switch-workspaces`; N2 `notion.com/help/transfer-content-to-another-account`
