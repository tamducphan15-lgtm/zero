# Đối chiếu 1: quyền của ứng dụng đã nối

Xem ngày 26/12/2026. So với bản đang làm ở `cay\qu` (`web/js/quyen-ung-dung.js`, `web/js/tin.js`).

## Kết luận
**Ba nấc của Zero đúng hướng, nhưng thẻ xin phép đang thiếu một nút.** Cả năm ứng dụng đều có đường "lần sau khỏi hỏi việc này" ngay trên thẻ. Thẻ của Zero lúc tôi xem chỉ có "Đồng ý" và "Không" (xem lại lúc 23:41 thì cây `qu` đã thêm nút này, đúng phạm vi). Ứng dụng nối mới bắt đầu ở "Hỏi trước" mà không có nút đó thì chủ tiệm bấm mãi, rồi bực mà đổi cả ứng dụng sang "Làm luôn". Như vậy còn kém an toàn hơn.

Hai tin mới làm đổi cách so:
- **GPT của ChatGPT đã dừng ngày 11/12/2026**, chuyển sang "plugin" (gói gồm kỹ năng và ứng dụng). [O3]
- **Gem của Gemini bị thay bằng kỹ năng**, tài khoản cá nhân mất Gem từ 17/12/2026 theo báo bên ngoài. [G4]

Nên "quyền của GPT, Gem" giờ là quyền của kỹ năng và ứng dụng đi kèm.

## Bảng so

| Việc | Claude | ChatGPT | Meta AI (Muse) | Gemini | Grok (Grok Bot) |
|---|---|---|---|---|---|
| **Các nấc** | Always allow, Needs approval, Always ask, Blocked [C1] | Bốn nấc: hỏi mọi thứ; đọc khỏi hỏi; việc ít rủi ro khỏi hỏi; cho hết [O1] | Hai nấc chung: "Always ask", hoặc "Ask for some actions" [M4, bên ngoài] | Hai nấc: Allow, Always ask [G1] | Bốn nấc: Always allow, Auto-review, Needs approval, Blocked, có từ 18/11/2026 [X2, X3] |
| **Mới nối thì mặc định** | Người dùng cá nhân: không tìm thấy lời chính thức. Vai trò mới ở gói Enterprise: Always ask [C3] | "Việc ít rủi ro khỏi hỏi" [O1] | "Ask for some actions": **mọi việc ghi đều hỏi**, đọc việc quan trọng cũng hỏi, đọc thường thì chạy luôn [M4] | Ứng dụng của Google: Allow [G1]. Ứng dụng khác: không tìm thấy | Không tìm thấy cho từng ứng dụng. Bộ xét tự động chung thì bật sẵn [X1] |
| **Thẻ xin phép có nút gì** | Allow once, Always allow [C1]; nút từ chối là Decline [C5, bên ngoài] | Từ chối; cho một lần; cho các việc ít rủi ro; luôn cho (chỉ ở tài khoản cá nhân đủ điều kiện) [O1] | Allow once, Allow for this task, Allow for this site, Always allow, Deny [M3, bên ngoài đọc từ trang trợ giúp Meta] | Don't allow, Allow once, Always allow [G1] | Allow once, Always allow, Deny. Không có luật nào để lưu thì chỉ có Allow [X1] |
| **"Luôn cho" phủ tới đâu** | Đúng một công cụ của ứng dụng đó, mọi cuộc, tới khi đổi lại [C1, C5] | Các việc về sau của đúng tài khoản đã nối. Không phủ giao dịch tài chính [O1] | Một loại việc của một ứng dụng. Mua hàng vẫn hỏi từng lần [M3] | Đúng việc đó, cuộc này và mọi cuộc sau; tự đổi luôn mục trong cài đặt [G1] | Lưu thành một luật bằng chữ, tối đa 20 luật cho, 20 luật hỏi; luật hỏi thắng [X1] |
| **Đổi lại ở đâu** | Trang của ứng dụng, mục Tool permissions [C1] | Settings, Plugins, chọn ứng dụng, Permission. Có nút về mặc định [O1] | Settings, Permissions, chia theo ứng dụng [M2, M4] | Customize, Connectors, chọn ứng dụng, Available actions [G1] | Trang của ứng dụng cho từng công cụ [X2]; luật chung ở Settings, General, Bot [X1] |
| **Cả ứng dụng hay từng việc** | Cả hai: đặt cả nhóm công cụ, hoặc mở ra đặt từng cái [C1] | Cả ứng dụng, hoặc từng tài khoản của ứng dụng [O1]. Từng việc: chỉ quản trị [O2] | Từng ứng dụng; nhiều ứng dụng chọn được "chỉ lấy dữ liệu" [M1] | Từng việc, mỗi việc một ô chọn [G1] | Từng công cụ [X2] |
| **Tách đọc và ghi** | Hai nhóm: chỉ đọc; ghi và xoá [C2] | Nằm ngay trong tên nấc: "chỉ công cụ đọc" [O1]. Quản trị bật riêng việc đọc, việc ghi [O2] | Có đường chỉ lấy dữ liệu [M1] | Không chia nhóm. Việc nhạy cảm không hiện trong cài đặt vì luôn hỏi [G1] | Không tìm thấy việc chia nhóm |
| **Luôn hỏi, dù đã cho** | Mua, đặt chỗ thì hỏi [C6] | Giao dịch tài chính; việc cần xét thêm thì hỏi hoặc từ chối [O1] | Mua hàng [M3] | Gửi thư và tin, xoá hẳn, trả tiền, đưa thông tin nhạy cảm ra ngoài [G1] | Thư chuyển tiếp, thư có tệp không đọc được [X1]. Mua hàng có công tắc riêng [X3] |
| **Thư gửi đi** | Không có luật riêng | Coi là việc có thể phải xét [O1] | Hỏi trước khi gửi [M1] | Luôn hỏi [G1] | **Để thành thư nháp chờ người gửi** theo mặc định [X1] |
| **Thẻ không ai bấm** | Không tìm thấy | Không tìm thấy | Không tìm thấy | Không tìm thấy | Việc nền: hết hạn sau 30 phút, không chạy, có đường làm lại. Trong chat thì đợi mãi [X1] |
| **Nhiều thẻ một lúc** | Không tìm thấy | Không tìm thấy | Không tìm thấy | Không tìm thấy | Xếp thành một chồng, duyệt một lần [X3] |
| **Quản trị chọn ai dùng** | Theo vai trò và nhóm, ở gói Enterprise. Luật chung là trần, vai trò chỉ siết thêm [C3] | Theo vai trò ở Enterprise, Edu. Gói Business chỉ bật tắt cho cả nhóm [O2] | Không tìm thấy | Quản trị Workspace bật tắt theo phòng ban hoặc nhóm [G3] | Quản trị thêm hoặc chặn; ứng dụng bị chặn có nhãn nói rõ [X3] |
| **Người thường muốn thêm** | Nút Request; Chủ duyệt, từ chối, hoặc từ chối và chặn [C2] | Thấy chữ "Disabled by admin" [O2] | Không áp dụng | Không tìm thấy | Thẻ nói quản trị phải cho phép [X3] |
| **Quyền của trợ lý con** | Không có chỗ đặt ứng dụng cho từng trợ lý; kỹ năng dùng quyền của người đang chat (suy ra, không thấy nói thẳng) | GPT cũ: quản trị cho hay không cho dùng ứng dụng [O3]. Plugin không mang theo quyền: ai dùng cũng tự đăng nhập [O2] | Không tìm thấy | Gem cũ: Viewer hoặc Editor khi chia sẻ [G2]. Quyền ứng dụng của Gem: không tìm thấy | Các bot chung một máy, chung đăng nhập, không ngăn nhau [X1] |

## Zero nên làm
Xếp theo lợi trên công.

1. **Thêm nút thứ ba trên thẻ xin phép: "Luôn đồng ý việc này".** Màn: thẻ trong chat (`tin.js`). Đặt giữa "Đồng ý" và "Không", kiểu nút phụ.
   - Phủ đúng một việc của đúng ứng dụng, ví dụ "Tạo đơn trong KiotViet". Không phủ cả ứng dụng.
   - Bấm xong hiện một dòng: "Từ giờ Zero tự tạo đơn trong KiotViet. Đổi lại ở Ứng dụng."
   - Chỉ Chủ và Quản lý thấy nút này. Đúng luật "nới thì phải là Chủ hay Quản lý" đã chốt.
   - Học: Claude và Gemini, cùng phạm vi. Vì sao tốt nhất: chủ tiệm quyết ngay lúc đang nhìn thấy việc thật, khỏi vào cài đặt đọc danh sách công cụ.
2. **Không hiện nút đó khi việc là xoá, trả tiền, chuyển tiền, hoàn tiền.** Thay bằng một dòng nhỏ: "Việc này lần nào cũng hỏi." Học: ChatGPT, Meta và Gemini đều giữ tiền và xoá ở ngoài. Khớp luật Zero đã có, chỉ thiếu lời nói ra.
3. **Trong chi tiết, chia công cụ làm hai nhóm có đầu mục: "Xem" và "Làm thay đổi".** Mỗi đầu mục ghi số việc và nấc chung của nhóm. Học: Claude. Vì sao: một ứng dụng có 40 công cụ thì hai dòng đọc được, 40 công tắc thì không. Chi tiết từng việc để gập.
4. **Giữ một danh sách "Việc đã bỏ hỏi" ngay dưới ba nấc,** mỗi việc có nút "Hỏi lại". Zero đang nói số ("3 việc đã được bỏ hỏi") nhưng chưa cho thấy là việc nào. Học: Grok Bot có bảng luật đã lưu. Có nút ở điều 1 thì phải có chỗ này đi cùng.
5. **Tin gửi cho khách và thư: để thành bản nháp, thẻ hiện nguyên lời sẽ gửi và cho sửa tại chỗ.** Nút đổi thành "Gửi" thay cho "Đồng ý". Học: Grok Bot. Vì sao: với tin gửi đi, điều chủ tiệm muốn không phải là cho hay cấm mà là sửa một chữ rồi gửi.
6. **Thẻ hết hạn: thêm nút "Làm lại".** Zero đã có hạn 24 giờ và chữ "Hết hạn, chưa chạy", hợp chủ tiệm hơn hạn 30 phút của Grok Bot. Chỉ thiếu đường làm lại ngay tại chỗ (theo mã `tin.js`, chưa thử trên màn). Học: Grok Bot.
7. **Người thường gặp ứng dụng bị chặn: nói ai chặn và làm gì tiếp.** Zero đã có "Nhờ quản lý nối". Thêm cho Quản lý ba lối: Đồng ý, Không, Không và đừng hỏi lại. Học: Claude.

## Đã làm, 27/12/2026
- **Điều 5, sửa lời ngay trên thẻ rồi bấm Gửi** (học Grok Bot). Khác Grok Bot: không để thành thư nháp ở hộp thư, mà sửa ngay trong thẻ, vì chủ tiệm đang ở chat. Người nhận và số tiền không sửa ở đây: đổi người nhận là việc khác, phải nhờ lại.
- **Điều 6, thẻ hết hạn có nút Làm lại** (học Grok Bot). Bấm thì thẻ hiện lại để đọc rồi mới bấm, không tự chạy, vì lời cũ một ngày có thể đã sai.

## Điều Zero đang định, ai đúng hơn
- **Ba nấc cho cả ứng dụng, chi tiết để gập: Zero đúng cho chủ tiệm.** Claude có bốn chữ gần nghĩa nhau (Needs approval khác Always ask ở chỗ nào thì phải đọc tài liệu). ChatGPT cũng đi theo nấc cả ứng dụng.
- **Mặc định "Hỏi trước" với việc làm thay đổi, đọc thì khỏi hỏi: Zero cẩn thận hơn ChatGPT và Gemini, gần y như mặc định của Meta (Muse), và nên giữ.** ChatGPT mặc định cho việc ít rủi ro chạy luôn, nhưng họ có bộ xét rủi ro đứng sau. Zero phân loại công cụ theo tên, không đủ chắc để làm vậy. Điều kiện để giữ được mặc định này là phải có điều 1.
- **"Ai dùng được" theo người: Zero đơn giản hơn và đúng cỡ.** Claude và ChatGPT bắt lập vai trò, nhóm rồi mới gán. Tiệm năm người không cần.
- **Chọn từng chuyên gia được dùng ứng dụng nào: không thấy hãng nào làm ở mức này.** Giữ, vì Grok Bot bị chính bài hướng dẫn nêu là điểm yếu (các bot dùng chung mọi đăng nhập). Nhưng đây là chỗ khó hiểu nhất của màn. Câu "cả người nhờ lẫn chuyên gia đều phải được chọn" nên thay bằng một câu có tên thật, ví dụ: "Lan nhờ Kế toán thì được. Lan nhờ Tiếp thị thì không."

## Zero không theo
- **Nấc "tự xét rủi ro" (Auto-review của Grok, low-risk của ChatGPT).** Chủ tiệm không đoán được lúc nào nó hỏi. Người dùng Grok đã lên diễn đàn đòi thẻ chắc chắn cho mọi việc ghi. [X4]
- **Luật viết bằng chữ, 20 cho và 20 hỏi (Grok).** Phải nghĩ như người viết luật.
- **Nhiều phạm vi trên một thẻ (Meta có năm nút).** Đang vội bán hàng mà đọc năm nút thì sẽ bấm bừa. Ba nút là đủ.
- **Vai trò và nhóm (Claude Enterprise, ChatGPT Enterprise).** Quá cỡ.
- **Bỏ qua mọi lần hỏi cho tất cả ứng dụng.** ChatGPT cũng không đưa nấc này vào mục chung.

## Nguồn
Xem 26/12/2026. "Chữ": đọc trang qua công cụ tóm lại, không thấy ảnh màn. "Tóm": chỉ có tóm tắt của máy tìm.
- C1 `claude.com/docs/connectors/getting-started` (chữ, chính hãng, đọc nguyên trang)
- C2 `support.claude.com/en/articles/11176164` (chữ, chính hãng)
- C3 `support.claude.com/en/articles/13930458` (chữ, chính hãng)
- C5 `aicodingpatterns.com/en/patterns/always-allow-vs-allow-once-claude/` (chữ, bên ngoài); chữ "Decline" từ `github.com/anthropics/claude-ai-mcp/issues/1223` (tóm)
- C6 `support.claude.com/en/articles/14730684` (tóm, chính hãng)
- O1 `help.openai.com/en/articles/20001495` (chữ, chính hãng, trang ghi sửa 23 ngày trước)
- O2 `help.openai.com/en/articles/11509118` (chữ, chính hãng)
- O3 `help.openai.com/en/articles/8555535` (chữ, chính hãng)
- M1 `meta.com/help/superintelligence/1687253048996149` (tóm; mở trực tiếp chỉ ra tiêu đề), `superagnt.com/muse/connectors` (chữ, bên ngoài)
- M2 bài hướng dẫn bên ngoài về Muse (tóm); các bài này không khớp nhau hoàn toàn về mặc định
- M3 `smartscope.blog`, bài về lịch sử và duyệt của Muse (chữ, bên ngoài)
- M4 `datacamp.com/tutorial/meta-muse-tutorial` (chữ, bên ngoài, có ảnh vài màn nhưng tôi chỉ đọc được lời)
- G1 `support.google.com/gemini/answer/18766567` (chữ, chính hãng)
- G2 `support.google.com/gemini/answer/16504957` (tóm, chính hãng)
- G3 `knowledge.workspace.google.com/admin/generative-ai/gemini-app/turn-google-apps-in-gemini-on-or-off` (tóm, chính hãng)
- G4 `androidpure.com/gemini-gems-read-only-skills`, `workflowowl.com/gemini-gems-to-skills` (tóm, bên ngoài; có một nguồn Nhật nói 2027)
- X1 `gaodong.ai/en/grok-bot/3-workflow/01-approvals` (chữ, bên ngoài, tóm lại tài liệu của xAI)
- X2 `bryantardal.substack.com/p/grok-bot-tool-permissions` (chữ, bên ngoài, 23/11/2026)
- X3 `gradually.ai/en/changelogs/grok-bot/` (chữ, bên ngoài, chép nhật ký bản mới)
- X4 `forum.cursor.com/t/173450` (tóm)

**Chỗ yếu:** tài liệu của xAI nay chuyển sang một địa chỉ thuộc `grok.com`, nằm trong danh sách không được mở, nên phần Grok chỉ dựa vào nguồn bên ngoài. Hai trang trợ giúp của Meta mở ra chỉ có tiêu đề. Không ứng dụng nào tôi thấy ảnh màn thật của thẻ xin phép.
