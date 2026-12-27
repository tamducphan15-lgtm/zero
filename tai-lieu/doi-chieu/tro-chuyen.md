# Đối chiếu: trò chuyện, và tệp, trang, biểu đồ sinh ra trong cuộc

Xem ngày 27/12/2026. Phần Zero: thấy tận mắt ở cổng thử (phiếu vòng 15). Phần năm ứng dụng: chỉ đọc trang công khai, không mở ứng dụng nào. Dòng ghi "ghi chép cũ" lấy từ `giao-dien-chung.md` và `gemini-bo-sung.md`.

## Kết luận
**Zero ngang nhóm đầu ở phần trò chuyện, hơn ở chỗ biết tiệm.** Kém rõ ở ba chỗ:
1. Sửa bài viết ngay tại chỗ (Claude, ChatGPT, Gemini).
2. Có chữ sớm khi còn đang tra (ChatGPT, từ 7/10/2026).
3. Tìm cuộc cũ theo từ khoá: Zero đòi đúng cụm liền nhau.

**Tin mới của họ:**
- ChatGPT: "Intelligent UI", câu trả lời tự có so sánh, sơ đồ, máy tính nhỏ (7/10/2026). "Pages": biến cuộc thành một trang, sửa tay hoặc nhờ sửa (29/9/2026). [O1]
- Claude: chỉ vào một chỗ trong artifact rồi nói muốn đổi gì, mỗi lần một bản, có Undo. Thử nghiệm, một số tài khoản (30/11/2026). [C2]

## Bảng so: trò chuyện

| Việc | Claude | ChatGPT | Gemini | Grok | Meta AI (Muse) | Zero (đo, thấy) |
|---|---|---|---|---|---|---|
| **Có chữ sớm khi còn tra** | Chưa xác nhận | Viết phần đã có rồi bổ sung [O1] | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | **Kém ChatGPT.** Hiện từng bước, nhưng chữ đầu đợi 12 tới 44 giây với câu tra số |
| **Gõ thêm khi đang trả lời** | Ứng dụng trò chuyện: chưa xác nhận | Lái được khi nghiên cứu sâu; câu thường chưa xác nhận | Thêm lời giữa việc dài, không mất tiến độ (ghi chép cũ) | Chưa xác nhận | Chưa xác nhận | **Tốt.** Chọn "Nối vào câu đang làm" hay "Làm sau", bỏ được câu đang chờ |
| **Dừng, viết tiếp** | Có nút dừng (ghi chép cũ) | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | **Tốt.** Dừng 0,7 giây, giữ chữ, "Viết tiếp" |
| **Sửa câu đã gửi, lật bản** | Sửa câu cũ có thể thay mọi thứ sau nó [C1] | Lật bản bằng mũi tên (ghi chép cũ) | Có sửa; lật sau khi sửa: chưa xác nhận | Chưa xác nhận | Chưa xác nhận | **Ngang ChatGPT.** Có 2/2 |
| **Tìm cuộc cũ** | Nhờ bằng lời, Claude tự lục cuộc cũ [C4] | Theo từ khoá trong tên và nội dung, Ctrl K. Hiện chỉ khớp chính xác [O2] | Có ô tìm, không khớp chính xác (ghi chép cũ) | Chưa xác nhận | Chưa xác nhận | **Lẫn lộn.** Hỏi bằng lời thì ra. Ô tìm có đoạn khớp, nhưng "đổi sữa" không ra "Đổi nhà cung cấp sữa" |
| **Nhớ chuyện cũ** | Lục cuộc cũ và trí nhớ [C4] | Hỏi được trên cả lịch sử, gói trả tiền [O3] | Có (ghi chép cũ) | Chưa xác nhận | Nhớ điều nói một lần, bảo quên được [M1] | **Hơn khi đúng:** gộp cuộc cũ, Wiki, sổ việc. **Sai** vì không đọc được bước đã xong |
| **Câu gợi ý bấm Tab** | Chưa xác nhận | Có từ 4/12/2026 [O1] | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | **Ngang** |
| **Việc dài, bỏ đi rồi quay lại** | Chưa xác nhận | Có (ghi chép cũ) | Khung bước đã xong, đang làm (ghi chép cũ) | Thẻ tệp trong cuộc [X1] | Chạy tiếp khi đóng ứng dụng, có sổ việc đã làm [M1] | **Ngang.** Danh sách phần việc, chấm báo xong. Kém ở câu đầu còn lời làm dở |

## Bảng so: tệp, trang, biểu đồ

| Việc | Claude | ChatGPT | Gemini | Grok | Meta AI (Muse) | Zero (đo, thấy) |
|---|---|---|---|---|---|---|
| **Khung cạnh chat** | Artifacts [C1] | Canvas [O4]; Pages ở Space [O1] | Canvas [G1] | Studio chia đôi màn, 2025 [X2]; thẻ mở xem trước [X1] | Có "Artifacts" như bảng theo dõi chi tiêu [M2] | **Ngang.** Menu, Word, Excel mở cạnh chat |
| **Sửa đúng một đoạn** | Bôi đen, "Edit with Claude" [C1] | Chọn chữ rồi nói muốn đổi gì, hoặc gõ thẳng [O4] | Bôi đen, "Suggest edits" [G1] | Sửa được trong cửa sổ riêng, theo bài ngoài [X2] | Chưa xác nhận | **Kém.** Bài nằm trong chat, sửa thì trả về riêng một đoạn |
| **Bản trước** | Mỗi lần sửa một bản, có Undo [C2] | Có xem thay đổi, theo bài ngoài | Bản trước, bản sau [G1] | Chưa xác nhận | Chưa xác nhận | **Ngang với tệp** ("Các bản trước"). Bài trong chat thì không |
| **Biểu đồ trong câu trả lời** | Có, tương tác, mất khi cuộc trôi đi [C3] | Có, kèm phần bấm được [O1] | Đồ hoạ từ tài liệu [G1] | Báo cáo có biểu đồ từ bảng tính [X2] | Kèm biểu đồ, theo bài ngoài | **Ngang phần cột, đường,** có "Xem số". Không có thanh kéo thử |
| **Đọc bảng tính bẩn** | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | **Rất tốt.** Tự loại dòng huỷ, dòng trùng, nói rõ đã loại gì |
| **Xem Excel ngay cạnh chat** | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | Xem trước định dạng hỗ trợ [X1] | Chưa xác nhận | **Hỏng khi có ô chữ dài:** chỉ thấy cột đầu |
| **Xuất** | Word, PDF, Markdown, Google Docs [C1] | PDF, Word, Markdown [O4] | Google Docs, Slides, PDF [G1] | Lưu tệp, đẩy Drive [X1] | PDF, trang web [M2] | Tải tệp gốc, chia sẻ bằng liên kết |
| **Nối dữ liệu sống** | Artifact đọc, ghi ứng dụng đã nối [C1] | Bảng điều khiển từ plugin Data [O1] | Chưa xác nhận | Drive, OneDrive [X1] | Ứng dụng đã nối [M1] | **Hơn cho tiệm:** có sẵn khách, đơn, Wiki, lịch |

## Zero lấy gì
1. **Bài viết sửa tại chỗ (Claude, Gemini).** Bước đầu: mỗi lượt sửa đưa lại cả bài trong khối có Sao chép, tô đoạn vừa đổi. Vì sao: anh cần bài để đăng, không cần từng đoạn.
2. **Viết phần chắc trước, bổ sung sau (ChatGPT).** Không đụng mức suy luận. Phần bổ sung làm đổi con số thì phải nói rõ là sửa câu trên.
3. **Tìm theo từng từ.** ChatGPT hiện chỉ khớp chính xác, nên làm tốt là Zero hơn.
4. **Chỉ vào chỗ muốn đổi trên trang (Claude).** Để sau. Claude cũng đang thử.

## Zero không theo
- **Máy tính nhỏ, trò chơi trong câu trả lời (ChatGPT):** chủ tiệm cần con số của tiệm, không cần đồ chơi.
- **Biểu đồ mất khi cuộc trôi đi (Claude):** Zero giữ lại, đúng hơn.
- **Trang làm chung nhiều người (Pages):** tiệm đã có chia sẻ bằng liên kết.

## Zero có mà chưa thấy ai có
- Trả lời từ hộp thư khách, bảng giá, Wiki, sổ việc cùng lúc. Muse và Grok Bot đọc được ứng dụng đã nối, nhưng không có sẵn hộp thư và bot của tiệm (suy ra, chưa thử).
- Lỗi ở hoá đơn trong cuộc này được nhắc lại đúng lúc hỏi công nợ ở cuộc khác.
- Ba ý làm tiếp từ đây ở phiếu vòng 15: thẻ hàng khách và đổi giá một lần đã làm, chụp hoá đơn một nút là lo xong thì chưa.

## Nguồn
"Chữ": đọc trang qua công cụ, không thấy ảnh màn. "Tóm": chỉ có tóm tắt của máy tìm.
- C1 https://support.claude.com/en/articles/9487310-what-are-artifacts-and-how-do-i-use-them.md (chữ, chính hãng)
- C2 https://claude.com/changelog/ask-claude-inside-artifacts-beta (chữ, chính hãng, 30/11/2026)
- C3 https://claude.com/blog/claude-builds-visuals (tóm, chính hãng, tháng 3/2026)
- C4 https://support.claude.com/en/articles/11817273 (tóm, chính hãng)
- O1 https://help.openai.com/en/articles/6825453-chatgpt-release-notes (chữ, chính hãng, đọc phần đầu tới tháng 9/2026)
- O2 https://help.openai.com/en/articles/10056348-how-do-i-search-my-chat-history-in-chatgpt (tóm, chính hãng)
- O3 https://www.ghacks.net/2026/01/19/chatgpt-now-searches-your-full-chat-history-for-answers/ (tóm, bên ngoài)
- O4 https://help.openai.com/en/articles/9930697 (tóm, chính hãng, không ghi ngày). Canvas còn hay đã thay: chưa xác nhận. Có chủ đề trên diễn đàn OpenAI than Canvas bị bỏ, không rõ ngày
- G1 https://support.google.com/gemini/answer/16047321?hl=en (chữ, chính hãng)
- X1 https://docs.x.ai/grok-bot/files-and-results (tóm, chính hãng, về Grok Bot)
- X2 https://techcrunch.com/2025/04/15/grok-gains-a-canvas-like-tool-for-creating-docs-and-apps (tóm, bên ngoài, tháng 4/2025, có thể đã cũ)
- M1 https://www.datacamp.com/blog/muse-agent (chữ, bên ngoài, 9/9/2026)
- M2 https://www.techrepublic.com/article/news-meta-muse-ai-agent-us-launch/ (tóm, bên ngoài)

**Chỗ yếu:** Grok và Meta AI ít trang chính thức nên nhiều ô "chưa xác nhận". Chất lượng câu trả lời chỉ đo ở Zero, không có bài đo cùng câu hỏi ở năm ứng dụng kia.
