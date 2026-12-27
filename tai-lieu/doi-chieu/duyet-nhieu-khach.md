# Đối chiếu: duyệt nhiều câu soạn sẵn một lượt

Xem ngày 27/12/2026, chỉ trang công khai và kết quả tìm kiếm. Không mở ứng dụng nào nên không dòng nào là "thấy tận mắt". Ghi rõ "trang hãng" hay "người khác viết". Đọc kèm `chatbot-khach.md`.

## Kết luận
Không tìm thấy ứng dụng nào trong sáu cái dưới đây bày cả hàng khách đang đợi ngay trong cuộc trò chuyện, mỗi khách một lời soạn riêng, rồi cho gửi một lượt. Hai nửa của việc này nằm ở hai nơi:
- **Trợ lý AI** (Claude, ChatGPT, Gemini) soạn hay, nhưng duyệt từng thư một.
- **Hộp thư khách** (Intercom, Front, Meta) có gửi hàng loạt hay phím nhanh, nhưng gửi hàng loạt là **một câu giống nhau** cho mọi người.

## Từng nơi

| Nơi | Duyệt thế nào | Nhiều câu một lượt | Nguồn |
|---|---|---|---|
| Claude | Hỏi trước mỗi lần gửi, trả lời, chuyển tiếp thư. Chế độ tự động thì có thể gửi không hỏi | Không nói tới | Trang hãng [C1] |
| ChatGPT | Thư nằm trong khối soạn thảo, có hộp xác nhận nói đúng thứ sắp gửi | Không tìm thấy | Người khác viết [O1]; trang hãng chỉ nói phần quản trị [O2] |
| Gemini trong Gmail | Câu trả lời gợi ý theo giọng người dùng, sửa rồi tự gửi. AI Inbox xếp việc cần làm lên đầu | Chưa xác nhận | Trang hãng [G1, G2] |
| Meta Business Suite | AI để câu gợi ý trong ô trả lời, hoặc tự gửi. WhatsApp có "See AI reply": xem rồi mới bật | Không tìm thấy | Người khác viết [M1]; trang hãng cho WhatsApp [M2] |
| Intercom | Ctrl Enter gửi, Ctrl Shift Enter gửi và đóng, K sang cuộc kế | Tích nhiều cuộc rồi gửi **một câu chung**; từ 28/7/2026 chọn được mọi cuộc khớp bộ lọc. Trang không nói có bước xác nhận | Trang hãng [I1, I2] |
| Front | Copilot soạn cho người duyệt; Autopilot tắt "tự gửi" thì để thành nháp. Ctrl Enter gửi và cất | Gửi nhiều nháp một lượt: chưa xác nhận | Trang hãng [F1, F2] |

Thêm một nơi ngoài danh sách: Superhuman soạn sẵn thư trả lời trước khi người mở. Người lập hãng kể: 40% thư soạn sẵn được gửi trong một ngày, sáu phần mười số đó không sửa chữ nào [S1].

## Zero lấy gì
1. **Ctrl Enter gửi rồi sang khách kế** (Intercom, Front). Intercom phải hai lần bấm, Zero gộp làm một.
2. **Hộp nói đúng thứ sắp gửi trước khi gửi** (ChatGPT, Claude). "Gửi 4 câu đã đủ" kể tên từng khách và cả lời, rồi mới gửi.
3. **Lời soạn nằm sẵn trong ô sửa được**, không phải bấm Sửa rồi mới sửa (Meta, Gemini).
4. **Gửi hỏng thì tin nằm lại, thử lại được**, như trang Khách đang làm.

## Zero bỏ gì
- **Một câu chung cho nhiều khách.** Khách của tiệm hỏi mỗi người một chuyện. Một câu chung là tin rác.
- **Gửi không hỏi.** Model không có đường gửi nào trên trang: `tra_loi_khach` chỉ đặt lời lên thẻ.
- **Tích chọn từng khách.** Zero biết câu nào đủ dữ kiện nên tự gom, câu còn nhắc thì đứng ngoài.

## Zero làm thêm
- **Thẻ thiếu dữ kiện thì hỏi đúng một câu**, đáp xong lời tự đầy, khách khác cùng hỏi cũng đầy theo, và bot nhớ.
- **Thẻ sống:** khách nhắn thêm, người khác vừa trả lời, đơn vừa đổi thì lời cũ không gửi được nữa. Mở lại hôm sau thấy tình trạng lúc đó.

## Nguồn
- [C1] https://support.claude.com/en/articles/10166901-use-google-workspace-connectors
- [O1] https://www.igeeksblog.com/i-tried-chatgpts-new-send-email-feature/
- [O2] https://help.openai.com/en/articles/12512241-outlook-email-and-calendar-app-for-chatgpt
- [G1] https://blog.google/products-and-platforms/products/gmail/gmail-is-entering-the-gemini-era/
- [G2] https://workspaceupdates.googleblog.com/2026/10/gmails-ai-inbox-is-rolling-out-to-paid-Workspace-users.html
- [M1] https://botcake.io/blog/how-to-set-up-meta-business-ai-on-messenger
- [M2] https://faq.whatsapp.com/810657551906035/
- [I1] https://www.intercom.com/help/en/articles/6272267-how-to-use-command-k-in-the-inbox
- [I2] https://www.intercom.com/changes/en/152435-take-bulk-action-on-every-conversation-matching-your-search
- [F1] https://help.front.com/en/articles/3749568
- [F2] https://help.front.com/en/articles/2189
- [S1] https://techcrunch.com/2026/07/14/superhumans-new-auto-draft-feature-almost-makes-me-like-ai-replies/
