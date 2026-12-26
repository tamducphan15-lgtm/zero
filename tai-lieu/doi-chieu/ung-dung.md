# Đối chiếu 3: trang Ứng dụng

Xem ngày 26/12/2026. So với ảnh `v13-anh\ud\sau\` (1440-toi-trang, hop-sepay, da-noi, cuoi, tim-shopee) và mã ở `cay\ud`.

## Kết luận
**Trang Ứng dụng của Zero đã ngang các hãng, có hai chỗ hơn hẳn:** thẻ nói trước cách nối ("Đăng nhập là xong", "Cần chép một mã"), và gõ Shopee thì được nói thật vì sao chưa nối cùng đường thay thế. Không hãng nào có hai thứ này.

**Ba chỗ còn kém:**
1. Ứng dụng của mình không đứng đầu trang. Claude vừa đổi để làm đúng việc này.
2. Nối xong từ trong chat thì việc đang dở không tự chạy tiếp.
3. Ứng dụng hỏng thì chỉ biết khi vào trang.

**Tin mới:** từ 20/11/2026 Claude gộp ba trang Kỹ năng, Kết nối, Plugin thành **một trang "Plugins"**: đồ của mình ở trên, kho ở dưới, lọc nhanh kỹ năng hay kết nối, nhãn Verified hoặc Community. [C1] ChatGPT cũng gom vào một trang Plugins. [O1] Gemini gom vào "Customize" có ba thẻ. [G1] Zero có nên gộp không: xem mục "Ai đúng hơn".

## Bảng so

| Việc | Claude | ChatGPT | Meta AI (Muse) | Gemini | Grok (Grok Bot) |
|---|---|---|---|---|---|
| **Vào từ đâu** | "Plugins" trên thanh bên, thay cho "Customize" [C1] | "Plugins" trên thanh bên [O1] | Settings, Connectors [M1] | "Customize" trên thanh bên, thẻ Connectors [G2] | "Connect apps" cuối thanh bên, có phím tắt [X1] |
| **Thứ tự trên trang** | Đồ của mình trước, có "Show all"; kho ở dưới [C1, C5] | Bốn phạm vi: Public, Your workspace, Personal, Installed [O1] | Một danh sách dịch vụ [M1] | Ba thẻ: Discover, Connectors, Skills [G1] | Hàng "Recommended for you" trước, rồi các kệ theo loại [X1]. Mục cần đăng nhập đứng đầu danh sách của mình [X2] |
| **Xếp nhóm** | Theo phòng ban, ngành, đời sống [C5] | "Popular", "New & Noteworthy" và nhóm [O1] | Không tìm thấy | Không tìm thấy | Viên lọc theo loại, có kệ Travel & lifestyle [X1, X2] |
| **Nổi bật** | Trang công khai: mười cái dùng nhiều nhất, đánh số; "Trending" [C3]. Xếp theo mức dùng, không nhận tiền [C2] | Gợi ý theo việc và mức dùng [O1] | Không tìm thấy | Discover là hàng gợi ý [G1] | "Recommended for you" [X1] |
| **Thẻ ghi gì** | Logo, tên, một câu, nhãn hạng, kiểu nối [C4] | Huy hiệu "OpenAI Verified" [O1] | Tên và nút Connect [M1] | Tên và nút Add [G2] | Logo, tên ngắn, một câu; dòng đã cài hiện trạng thái [X2] |
| **Tìm** | Ô tìm theo tên trong danh mục [C6] | Không thấy trang trợ giúp nhắc | Không tìm thấy | Không tìm thấy | Mở ra là gõ được ngay; khớp tên lên trước [X1] |
| **Trang chi tiết** | Một câu, nút thêm, loại, hãng làm, ngày vào kho, cách đăng nhập; **bốn câu hỏi mẫu**; danh sách công cụ chia Đọc, Tìm, Ghi; lời nhắc tin cậy; ứng dụng liên quan [C4] | Mô tả, kỹ năng, ứng dụng kèm, cần gì để dùng [O1] | Màn nói ứng dụng làm được gì trước khi bấm Continue [M1] | Mô tả đủ, **làm được gì và không làm được gì**, câu mẫu [G2] | Nút Connect ở đầu; quyền từng công cụ; nhiều tài khoản [X1] |
| **Luồng nối** | Chọn, bấm Connect to Claude hoặc Add, đăng nhập ở trang hãng, quay về là xong [C6] | Install plugin, Connect, đăng nhập [O1] | Connect, đọc, Continue, đăng nhập [M1] | Add rồi làm theo hướng dẫn [G2] | Connect, "Connecting…", "Connected". Quá 10 phút thì hỏi "Still signing in?" [X1] |
| **Báo hỏng** | Dòng ứng dụng hiện nút **Reconnect** [C6] | Nút Reconnect; thiếu quyền thì nói rõ phải tích hết [O2] | Không tìm thấy | Không tìm thấy | Nói rõ lý do; hãng nghẽn thì bảo thử lại sau chứ không bắt đăng nhập lại. **Việc theo lịch mất đăng nhập thì nghỉ và hiện thẻ nối lại trong chat** [X1, X2] |
| **Gợi ý nối ngay trong chat** | Có, kể cả ứng dụng chưa nối; nhiều cái hợp thì cho chọn; tắt được trong cài đặt [C2] | Có gợi ý theo việc [O1] | Nói "nối Gmail" là được dẫn qua các bước [M1] | Gõ @ chọn ứng dụng chưa nối thì nó nối luôn hoặc xin phép [G2] | Thẻ nối hiện ngay trong câu trả lời; **nối xong làm tiếp luôn lượt đó** [X2] |
| **Chọn ứng dụng cho cuộc** | Nút cộng, Connectors, công tắc từng cái [C6] | Gõ @ hoặc nút cộng [O1] | Không tìm thấy | Gõ @ [G2] | Gõ @, cả ứng dụng chưa nối [X1] |
| **Thêm ngoài kho** | Nút Add, Custom, Web: tên và địa chỉ [xem tệp 1, C2] | Dành cho người dựng plugin [O1] | Nhờ Muse tự dựng trong chat; Meta không soát [M1] | Dán địa chỉ máy chủ MCP [G2] | Có, kèm danh sách lỗi đã biết [X1] |

## Zero nên làm
Xếp theo lợi trên công.

1. **Đưa "Đã nối" lên đầu trang, dạng dòng gọn.** Màn: thẻ "Mọi ứng dụng", bộ lọc Tất cả.
   - Trên "Hay dùng" là mục "Của tiệm": mỗi ứng dụng một dòng gồm logo, tên, trạng thái, nấc quyền, dùng gần nhất. Bấm mới mở thẻ chi tiết.
   - Cái cần đăng nhập lại đứng trên cùng, chữ vàng, có nút "Đăng nhập lại" ngay trên dòng.
   - Chưa nối gì thì không hiện mục này.
   - Hiện nay mỗi ứng dụng đã nối là một khối cao gần 230px, mở sẵn mọi nút, kể cả "Gỡ" đỏ. Nối năm cái là phải cuộn ba màn.
   - Học: Claude (đồ của mình trước), Grok Bot (cái cần đăng nhập đứng đầu).
2. **Nối xong từ thẻ trong chat thì làm tiếp việc đang dở.** Zero đã có thẻ nối trong chat, đây là điểm mạnh. Nhưng nối xong chỉ hiện "Dùng được ngay trong chat", người dùng phải hỏi lại. Nên có: nối xong, dưới thẻ hiện nút "Làm tiếp: Doanh thu hôm qua", bấm là chạy lại đúng câu hỏi. Học: Grok Bot chạy tiếp luôn trong lượt. Zero nên để một nút, vì có người chỉ nối chứ chưa muốn hỏi.
3. **Ứng dụng mất đăng nhập mà đang có việc theo lịch dùng tới: báo ở "Cần anh chị".** Một thẻ, một lần: "KiotViet hết đăng nhập, báo cáo 7 giờ sáng đang nghỉ", nút "Đăng nhập lại". Học: Grok Bot, kể cả luật không báo lặp. Vì sao tốt nhất: chủ tiệm không vào trang Ứng dụng để kiểm.
4. **Giấu địa chỉ máy chủ và chữ kỹ thuật trên thẻ đã nối.** Dòng `https://api.vietqr.io`, "Client ID", "Client secret" không nói gì với chủ tiệm. Địa chỉ đưa vào "Đổi tên, khoá". Tên công cụ kiểu "tao don", "xoa don" (ảnh `qu\8-tung-viec-hoi`) cần có dấu: lấy câu tả làm dòng chính, tên máy bỏ. Không hãng nào phơi địa chỉ ở màn chính.
5. **Hộp chi tiết trước khi nối: thêm logo cạnh tên và mục "Không làm được gì".** Hộp SePay đã có câu mẫu, chia Xem và Làm thay đổi, đúng như trang của Claude. Hai thứ còn thiếu: logo ở đầu hộp (đang chỉ có chữ "Nối SePay"), và lời giới hạn thành một dòng cố định như Gemini, ví dụ "Không làm được: xem số dư".
6. **Câu mẫu trong hộp bấm được.** Sau khi nối, bấm câu mẫu là mở cuộc mới với câu đó. Vì sao: nối xong mà không biết hỏi gì thì ứng dụng nằm không. Học: Claude và Gemini đều dùng câu mẫu để nói "nó làm được gì".
7. **Tách khối "Nhắn với Zero qua Telegram" ra khỏi cuối trang kho.** Nó là một mẫu điền dài nằm dưới 54 ứng dụng, dễ nhầm với thẻ Telegram "Khách nhắn bot" ở trên. Nên thành một dòng trong mục "Của tiệm" hoặc nằm ở Cài đặt, bấm mới mở các bước.
8. **Gói Zalo OA phải ghi một giá.** Trang Ứng dụng ghi "2,5 triệu/năm", mạch Tạo chatbot ghi "1.400.000đ sáu tháng". Có thể cả hai đều đúng, nhưng người đọc sẽ tưởng sai. Ghi giống nhau ở cả hai nơi.

## Đã làm, 27/12/2026
- **Điều 1, 4, 5, 6, 7, 8 và thẻ "Dọn bớt công cụ"**: mục "Của tiệm" đứng đầu, mỗi thứ một dòng, cái hỏng trên cùng (Claude, Grok Bot); địa chỉ, tên máy rời màn chính; hộp trước khi nối có logo và dòng "Không làm được" (Gemini); câu mẫu bấm được sau khi nối (Claude, Gemini); Telegram là một dòng; giá Zalo OA một câu.
- **Điều 3, hỏng mà việc theo lịch sắp cần thì báo trước** (học Grok Bot, cả luật không báo lặp). Khác họ: Zero báo trước giờ chạy chứ không đợi việc hỏng.
- **Điều 2, nối xong trong chat thì có nút "Làm tiếp"** (học Grok Bot, nhưng để người bấm). Chỉ hiện khi thẻ nối hiện ra vì việc đang nhờ cần ứng dụng; họ chỉ nhờ nối thì không hiện.

## Điều Zero đang định, ai đúng hơn
- **Giữ Kỹ năng và Ứng dụng là hai trang: Zero đúng cho chủ tiệm.** Claude, ChatGPT gộp vì họ bán "gói" gồm cả hai thứ và kho có hàng nghìn món. Chủ tiệm hiểu "ứng dụng" là KiotViet, "kỹ năng" là cách làm; trộn vào một danh sách phải thêm viên lọc mới hiểu. Nhưng nên học phần chung: hai trang cùng một khung (của mình trên, kho dưới). Hiện Kỹ năng tách thẻ "Kho Zero", còn Ứng dụng trộn trong một thẻ.
- **"Đăng nhập là xong" hay "Cần chép một mã" ngay trên thẻ: Zero hơn tất cả.** Claude chỉ ghi ở trang chi tiết.
- **Nhãn "Chính hãng" chỉ hiện trong hộp, không hiện ở danh sách: đồng ý.** Claude hiện ở thẻ vì có hàng nghìn mục của người lạ. Zero tự chọn 67 mục.
- **Thẻ "Dọn bớt công cụ" đứng ngang "Mọi ứng dụng": sai chỗ.** Claude có đúng việc này (Tool access) nhưng để Auto và giấu trong menu. Chủ tiệm không cần biết công cụ chiếm chỗ. Nên đưa vào ba chấm của trang, hoặc chỉ hiện khi thật sự có nhiều công cụ.
- **Hàng "Hay dùng" sáu cái do Zero chọn: tốt.** Mười cái đánh số của Claude dựa trên lượt dùng thật, Zero không có số đó nên đừng gọi là "phổ biến nhất".

## Zero không theo
- **Kho mở cho người lạ đăng (Claude có Community).** Phải nuôi khâu soát, và chủ tiệm không tự phân biệt được.
- **Công tắc từng ứng dụng cho từng cuộc.** Lợi ít với tiệm nối ba tới năm cái.
- **Hỏi chọn ứng dụng mỗi lần có hai cái hợp (Claude).** Tiệm chỉ có một phần mềm bán hàng. Chỉ hỏi khi có hai tài khoản cùng loại.
- **Muse tự dựng kết nối rồi không ai soát.** Zero đã chỉ cho Chủ bấm Bật, giữ vậy.

## Nguồn
Xem 26/12/2026. "Chữ": đọc trang qua công cụ, không thấy ảnh màn. "Tóm": chỉ có tóm tắt của máy tìm.
- C1 `claude.com/changelog/plugins-page` (chữ, chính hãng, 20/11/2026)
- C2 `claude.com/docs/connectors/directory` (chữ, chính hãng, đọc nguyên trang)
- C3 `claude.com/marketplace` (chữ, chính hãng, trang công khai, không phải màn trong ứng dụng)
- C4 `claude.com/connectors/trello` (chữ, chính hãng, trang công khai)
- C5 `viktor.com/blog/claude-plugins-page-skills-connectors` (chữ, bên ngoài, 4/12/2026)
- C6 `claude.com/docs/connectors/getting-started` (chữ, chính hãng, đọc nguyên trang)
- O1 `help.openai.com/en/articles/20001256` (chữ, chính hãng)
- O2 `help.openai.com/en/articles/20001494` (tóm, chính hãng)
- M1 `superagnt.com/muse/connectors`, `smartscope.blog` (chữ, bên ngoài)
- G1 `neoteo.com` và Android Authority (chữ và tóm, bên ngoài, tháng 10/2026)
- G2 `support.google.com/gemini/answer/13695044` (chữ, chính hãng)
- X1 `grokbotwiki.com/guides/grok-bot-plugins-mcp` (chữ, bên ngoài)
- X2 `gradually.ai/en/changelogs/grok-bot/` (chữ, bên ngoài, chép nhật ký bản mới tháng 11 và 12/2026)

**Chỗ yếu:** không thấy ảnh màn thật nào của năm ứng dụng, nên không nói được về khoảng cách, cỡ chữ, màu. Bố cục trang trong ứng dụng của Claude lấy từ lời tả.
