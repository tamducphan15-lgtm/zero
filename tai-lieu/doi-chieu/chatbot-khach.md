# Đối chiếu 2: lập con bot nói chuyện với khách

Xem ngày 26/12/2026. So với mạch "Tạo chatbot" đang làm ở `cay\cb`, theo ảnh `v13-anh\cb\1440-toi-mess-1` tới `mess-6`.

## Kết luận
**Đổi thứ tự năm bước: cho bot nói và thử trước, nối kênh sau.** Theo ảnh, Zero bắt nối ở bước 2 (xem lại lúc 23:41 thì cây `cb` đã đổi sang đúng thứ tự này). Với Messenger, đó là 20 phút tạo ứng dụng Meta, cần tên miền. Chủ tiệm sẽ bỏ ở đó, chưa thấy con bot nói câu nào. Chatbase, công cụ chuyên lập bot, thử xong mới nối kênh. Meta thì khỏi nối vì bot nằm sẵn trong Trang.

**Đối thủ gần nhất là Meta Business Agent:** miễn phí lúc đầu, bật ngay trong Trang, bản tiếng Việt trên Messenger đang thử nghiệm từ 8/4/2026. [M6] Zero không thắng được về nối nhanh. Zero thắng ở bốn chỗ: có Zalo; soạn chờ duyệt; chặn câu sai giá trước khi gửi; danh sách câu bot chưa biết để dạy một lần.

**ChatGPT, Claude, Grok không có bot trực khách cho chủ tiệm.** Cột của ba hãng này phần lớn là "không có", đó là sự thật chứ không phải tìm sót.

## Bảng so: năm ứng dụng

| Việc | Meta (Business Agent) | Google (Business Profile, thử nghiệm) | ChatGPT | Claude | Grok |
|---|---|---|---|---|---|
| **Có bot nói thẳng với khách không** | Có: WhatsApp, Messenger, khung chat website; Instagram mở dần [M1] | Có, chỉ theo thư mời, khách nhắn từ Tìm kiếm và Bản đồ [G1] | Không có bản làm sẵn. ChatKit là khung chat cho người viết mã; Agent Builder đã đóng 30/11/2026 [O1]. GPT không nhúng được vào web [O2] | Không thấy bản làm sẵn. Bộ cho tiệm nhỏ thì soạn câu trả lời, chủ duyệt rồi mới gửi [C1] | Không thấy bot cho khách ngoài. Grok Bot làm việc trong phần mềm chăm khách, không phải kênh chat [X1] |
| **Vào từ đâu** | WhatsApp Business: thẻ Tools. Messenger: Business Suite, All tools, Meta Business Agent [M1, M2] | Mục Messages của hồ sơ, có chấm đỏ rồi màn chào [G1] | Không áp dụng | Không áp dụng | Không áp dụng |
| **Các bước** | Xác nhận Trang, nhận điều khoản; điền thông tin tiệm; thêm món và giá; giọng và điều cấm; trả lời ai, giờ nào; thử; bật [M2] | Màn chào dẫn đi từng bước [G2] | Không áp dụng | Không áp dụng | Không áp dụng |
| **Dạy bằng gì** | Danh mục hàng, bảng giá, câu hỏi hay gặp, giờ mở, website, bài đăng, **tin nhắn cũ** [M1]. Trên WhatsApp chia năm ô: thông tin tiệm, món bán chạy, cách mua, câu trả lời mẫu, tệp và liên kết [M3] | Lấy từ hồ sơ tiệm có sẵn: giờ, dịch vụ, vùng phục vụ, thực đơn, giá [G1] | Không áp dụng | Tài liệu và ứng dụng đã nối [C1] | Không áp dụng |
| **Thử ở đâu** | Chat thử như khách trước khi bật [M1]; bài khác khuyên dùng một tài khoản cá nhân khác [M2] | Bài hướng dẫn khuyên thử năm câu thật, có một câu ngoài hồ sơ [G1] | Không áp dụng | Không áp dụng | Không áp dụng |
| **Bật theo mức nào** | WhatsApp có bốn mức: nghỉ nhưng vẫn học; chỉ khách từ quảng cáo; mọi khách trừ danh bạ; mọi khách mới [M3] | Không tìm thấy mức | Không áp dụng | Luôn chờ duyệt, chủ chọn hỏi nhiều hay ít [C1] | Thư và tin gửi ra thành nháp chờ người [xem tệp 1] |
| **Soạn chờ duyệt** | Có: "See AI reply" ở mức vẫn học [M3]; một bài của Pancake tả chế độ nháp trong Business Suite [M4] | Không tìm thấy | Không áp dụng | Có [C1] | Có |
| **Khi nào chuyển người** | Khách đòi gặp người; bot không chắc; chủ đề chủ đánh dấu [M1]. Một nguồn khác nói luật này không chỉnh được | Câu không trả lời được [G1] | Không áp dụng | Không áp dụng | Không áp dụng |
| **Người nhảy vào thì sao** | Bot im trong cuộc đó tới khi bật lại [M1, M3] | Bot nghỉ 24 giờ sau khi chủ trả lời; chủ không trả lời trong một giờ thì bot nhận lại và bảo khách gọi điện [G3, tóm] | Không áp dụng | Không áp dụng | Không áp dụng |
| **Chủ xem lại** | Danh sách cuộc đã chuyển người; sửa câu sai thì lần sau khá hơn; trang xem hết điều bot biết [M3]; bản tin sáng về đêm qua (tuỳ tài khoản) [M1] | Không có chỗ xem riêng, bài hướng dẫn khuyên đọc vài tuần đầu [G2] | Không áp dụng | Không áp dụng | Không áp dụng |
| **Khách có biết là AI không** | Có: báo lần đầu và nhãn ở từng tin [M3] | Không tìm thấy | Không áp dụng | Không áp dụng | Không áp dụng |
| **Bất ngờ khó chịu** | Bật lên thì tắt lời chào, tin vắng mặt; ngắt thiết bị đang nối; muốn lấy lại phải xoá bot [M3, M5] | Chỉ chạy với khách có máy và mạng hỗ trợ tin RCS [G1] | | | |

## Bảng so: công cụ chuyên lập bot

| Việc | Botcake (Pancake, Việt Nam) | ManyChat | Chatbase (thêm để so mạch) |
|---|---|---|---|
| **Thứ tự** | Chuẩn bị dữ liệu, tạo Agent, viết lời dặn, đặt vào luồng tin, thử, chạy [B1] | Dạy, bật cho bình luận và tin nhắn, thử, Go Live [N1] | Dạy, chọn vai, **thử, rồi mới nối kênh** [K1] |
| **Nối kênh lúc nào** | Không tìm thấy thứ tự rõ; có Messenger, Instagram, Zalo OA, TikTok, WhatsApp, Telegram [B2] | Không tìm thấy trong bài đã đọc | Bước cuối. Lúc đầu chỉ hỏi "sẽ đặt ở đâu", được bỏ qua [K1] |
| **Dạy bằng gì** | Sản phẩm lấy từ Pancake POS; tài liệu ít đổi thì tải lên kho tệp [B1] | Một liên kết hoặc gõ chữ [N1] | Điền website là đủ đi tiếp; thêm tệp, chữ, hỏi đáp [K1] |
| **Thử** | Khung xem thử của Agent, khuyên thử viết tắt và sai chính tả [B3] | Nút "Test AI" góc trên phải. **Hỏi câu chưa biết thì nó đề nghị thêm ngay tại chỗ.** Có biểu tượng mở nguồn của câu trả lời [N1, N2] | Khung thử, so hai bản cạnh nhau [K1] |
| **Chuyển người** | Ghi trong lời dặn và nhánh của luồng, kèm chuyện khách đã nói [B1] | Chọn sẵn ai nhận cuộc bot không trả lời được [N2] | Việc "Escalations" hoặc email trong lời dặn [K1] |
| **Xem lại** | Không tìm thấy | Chấm điểm câu trả lời [N2] | Trang Activity, nút "Revise answer": sửa một câu là thành hỏi đáp mới [K1] |

## Zero nên làm
Xếp theo lợi trên công.

1. **Đổi thứ tự năm bước.** Màn: `tao_chatbot.js`.
   - Mới: (1) Nơi trực, (2) Bot nói gì, (3) Thử, (4) Nối kênh, (5) Bật.
   - Bước 1 giữ nguyên lưới kênh, vì chủ tiệm nghĩ bằng "bot cho fanpage". Nhưng chỉ chọn, chưa nối.
   - Bỏ dở ở bước nối thì bot đã lập xong và thử được. Dải "Đang tạo chatbot dở" có câu mạnh hơn: "Bot đã sẵn sàng, còn nối Messenger."
   - Kênh nối trong 3 phút (Telegram, Zalo Bot) cũng đi thứ tự này, để một mạch duy nhất.
   - Học: Chatbase. Vì sao tốt nhất: thấy bot nói đúng giá tiệm mình rồi thì mới có động lực qua 20 phút khó.
2. **Ngay trong khung thử, câu trả lời chưa ổn thì sửa tại chỗ.** Màn: bước Thử và trang bot.
   - Dưới mỗi câu bot nói: "Lấy từ: Bảng giá" và "Sửa câu này". Sửa xong là dạy luôn, dùng đúng chỗ dạy đã có ở "Khách hỏi mà bot chưa biết".
   - Bot không biết thì hiện ngay ô "Câu trả lời" và nút "Dạy", không bắt quay lại bước điền.
   - Học: ManyChat (đề nghị thêm khi hỏi trúng chỗ trống), Chatbase (sửa câu thành hỏi đáp).
3. **Bộ câu thử gồm năm nút, chọn theo điều hay hỏng.** Hiện có ba câu. Nên có: giá một món có thật của tiệm; giờ mở; phí giao; một món tiệm không bán; "Cho mình gặp nhân viên". Nút đầu lấy tên món vừa điền. Thử đủ thì có dấu xong. Học: danh sách thử của các bài về Meta và Google, bài nào cũng khuyên có một câu ngoài tài liệu và một câu đòi gặp người.
4. **Bước "Bot nói gì": điền hộ trước, bảo chủ tiệm soát lại.** Zero đã biết tiệm: Wiki, bảng giá, giờ mở, phần mềm bán hàng đã nối. Hiện sẵn chữ trong ô, ghi "Lấy từ Bảng giá, soát lại giúp". Không có gì thì cho dán liên kết fanpage hoặc website. Chữ khoá "Khách sẽ được nghe những điều này" giữ nguyên. Học: Google (dùng hồ sơ có sẵn), Meta (danh mục và website), Chatbase (một địa chỉ web là đi tiếp).
5. **Bảng kiểm Messenger thêm một dòng: "Trang này đang bật bot của Meta không?"** Trang bật Meta Business Agent rồi nối thêm Zero thì có nguy cơ hai con bot cùng trả lời một khách. Meta còn tắt lời chào và tin vắng mặt khi bật bot của họ. Nếu mã không hỏi được Meta, để thành câu hỏi có hai nút và chỉ đường tắt. Ảnh `kiem-bi-gianh` cho thấy đã nghĩ tới việc bị giành: cần nói rõ tên "Meta Business Agent".
6. **Màn xong: thêm bản tin sáng.** Một dòng công tắc, mặc định bật: "Sáng mai Zero kể lại: bao nhiêu khách nhắn, bot soạn mấy câu, câu nào chưa biết, ai đang đợi." Học: Meta. Zero đã có Việc theo giờ và số liệu nên công nhỏ. Vì sao tốt nhất: chủ tiệm không vào trang thống kê, nhưng đọc một tin buổi sáng.
7. **Mức giữa cho người chưa dám "Tự trả lời": "Chỉ tự trả lời ngoài giờ".** Zero có đủ mảnh (giờ trực, soạn chờ duyệt) nhưng phải tự ghép ở phần sâu. Đưa thành lựa chọn thứ ba ở bước Bật: trong giờ thì soạn chờ duyệt, ngoài giờ thì tự trả lời. Bộ đề 30 câu vẫn bắt buộc. Học: Meta có mức nới dần thay vì chỉ bật và tắt.

## Điều Zero đang định, ai đúng hơn
- **Mặc định "Soạn chờ duyệt": Zero đúng.** Các bài về Meta đều khuyên bắt đầu bằng chế độ nháp hoặc học, trong khi mạch của Meta kết thúc bằng bật cho khách.
- **Bộ đề hơn 30 câu trước khi tự trả lời: Zero hơn hẳn.** Meta chỉ có bộ chấm điểm ở đường nối cho người viết mã. [M7]
- **Trần tiền, gọi người khi đơn lớn, đợi khách nhắn hết ý: không thấy hãng nào nêu.** Giữ, nhưng để ở phần sâu như hiện nay.
- **Người trả lời xong thì bot nhường 60 phút: hợp lý.** Meta im tới khi bật lại, dễ quên. Google 24 giờ, quá dài. Ở cuộc chat nên hiện "Bot nhận lại lúc 15:20" để người trả lời biết.
- **Lưới chọn kênh ghi khó dễ, mấy phút, mất tiền gì, cần gì: chưa thấy ai nói thẳng vậy.** Giữ. Nên xếp Telegram, Zalo Bot, website lên hàng đầu dưới nhãn "Dễ, xong trong 5 phút"; Messenger, Zalo OA vẫn ở ngay trên cùng vì là thứ người ta tìm. Một cách gọn: thêm dấu "Hay dùng" cho hai thẻ đó.
- **Người bị che mặt:** Zero đã cho bot tự nói là trợ lý AI ở tin đầu. Đúng, Meta cũng vậy.

## Zero không theo
- **Bật mặc định cho mọi khách mới (Meta).** Sai một câu giá là tiệm mất tiền thật.
- **Học lặng lẽ từ tin nhắn cũ và câu nhân viên trả lời tay (Meta).** Chính bài hướng dẫn phải khuyên mỗi tuần vào xoá điều học nhầm. Bot của Zero từng nói giá mua cho khách, nên chỉ dạy khi người bấm.
- **Vẽ luồng tin nhắn, khối, nhánh (Botcake, ManyChat).** Là công việc của người chuyên làm bot, không phải chủ tiệm.
- **Bắt chọn model, độ sáng tạo (Chatbase).** Để ở phần sâu.
- **Để bot tự tạo đơn trong phần mềm bán hàng (Botcake).** Ngoài phạm vi anh Tâm đã chốt: bot chỉ đọc.

## Nguồn
Xem 26/12/2026. "Chữ": đọc trang qua công cụ tóm lại, không thấy ảnh màn. "Tóm": chỉ có tóm tắt của máy tìm.
- M1 `metricool.com/meta-business-agent` (chữ, bên ngoài)
- M2 `instantdm.com/blog/meta-business-agent-facebook-page` (chữ, bên ngoài)
- M3 `intura.co/en/blog/meta-business-agent-whatsapp` (chữ, bên ngoài)
- M4 `pancake.vn/blog/how-to-set-up-meta-business-ai-on-messenger` (chữ, bên ngoài; tả màn khác các bài kia, có thể là bản cũ)
- M5 `chatpalbot.com/guides/turn-meta-ai-on-or-off-in-whatsapp-business` (chữ, bên ngoài, dẫn trang trợ giúp Meta đọc 5/12/2026)
- M6 `vietnamnews.vn/Sci-Tech/1779103`, `vovworld.vn` (tóm, báo Việt Nam, tháng 4/2026)
- M7 `docs.ycloud.com/en/documentation/meta-business-agent/test-and-evaluate` (chữ, đối tác)
- G1 `offbuddy.com/blog/google-business-profile-ai-messaging` (chữ, bên ngoài, 18/11/2026)
- G2 `eldoradigital.com/insights/google-business-profile-ai-messaging` (chữ, bên ngoài)
- G3 bài bên ngoài khác về cùng tính năng (tóm; mấy con số một giờ và 24 giờ chỉ có một nguồn)
- O1 `stewie.io/blog/openai-customer-service-agent` (chữ, bên ngoài, dẫn thông báo của OpenAI)
- O2 `agentkit.ai/blog/custom-gpt-vs-chatbot-platform` (tóm; công ty này bán đồ cạnh tranh). GPT cũng đã dừng 11/12/2026
- C1 `anthropic.com/news/claude-for-small-business` và bài đối tác RingCentral (tóm)
- X1 `eesel.ai/blog/en/grok-bot-for-customer-support` (chữ; công ty này bán đồ cạnh tranh)
- B1 `pancake.id/blog/chatbot-ai-messenger...`, bản tiếng Việt ở `botcake.io` (tóm, chính hãng; trang quá nặng không mở được)
- B2 `docs.pancake.biz/botcake/intro` (chữ, chính hãng, chỉ đọc được mục lục)
- B3 `botcake.io/blog/huong-dan-thiet-lap-chatbot-ai-cho-shop-thoi-trang-2026` (tóm, chính hãng)
- N1 `help.manychat.com/.../23018283889180` (tóm, chính hãng; trang chặn máy đọc)
- N2 `community.manychat.com/product-updates` hai bài về AI Playground (tóm, chính hãng; trang chặn máy đọc)
- K1 `chatbase.co/docs/user-guides/quick-start/your-first-agent` (chữ, chính hãng)

**Chỗ yếu:** không mở được trang trợ giúp chính của Meta về Business Agent, nên toàn bộ cột Meta là nguồn bên ngoài, và các nguồn không khớp nhau về việc luật chuyển người có chỉnh được không. Không tìm thấy giá cho Việt Nam. Fchat, AhaChat, Smax, Preny: chỉ có bài cũ hoặc chung chung nên không đưa vào bảng.
