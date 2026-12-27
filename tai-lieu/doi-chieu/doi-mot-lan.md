# Đối chiếu: duyệt một thay đổi nằm ở nhiều chỗ

Xem ngày 27/12/2026, chỉ đọc trang trợ giúp công khai, không mở ứng dụng nào. Phục vụ thẻ "Muối Mây 39.000 đ thành 42.000 đ, còn ghi giá cũ ở 4 chỗ".

## Họ làm gì

| Ứng dụng | Xin duyệt | Xem trước và sau | Bỏ từng chỗ | Lấy lại |
|---|---|---|---|---|
| **Shopify Sidekick** [1] | Gom mọi thay đổi vào một thẻ "Store changes", tiệm thật chưa đổi tới khi bấm "Publish all changes". Tối đa 50 thay đổi, nháp hết hạn sau 10 ngày | Ba ví dụ ngay trên thẻ, mở danh sách đủ có nút "Show original" | Trang không tả cách bỏ một dòng: sửa dòng đó, hoặc bỏ cả gói | Không tự lấy lại được sau khi đăng. Phải nhờ Sidekick đặt lại số cũ |
| **Gemini trong Sheets** [2] | Thẻ xem trước một việc, bấm Apply | Thẻ tả việc sắp làm | Không thấy nói | Nút Undo ngay sau khi làm, mất khi có thay đổi khác |
| **Gemini trong Docs** [3] | Từng gợi ý một, dấu tích là nhận | Gợi ý nằm ngay trong bài | Có, vì duyệt từng cái | Lịch sử phiên bản của Docs (chưa xác nhận cho riêng gợi ý) |
| **Notion** [4] | Chế độ lập kế hoạch: viết kế hoạch trước, đợi duyệt, phải tự bật. Chỉ đọc đoạn trích ở kết quả tìm, trang chính không mở ra được phần này | Lịch sử phiên bản tô phần vừa sửa | Chưa xác nhận | "Luôn hoàn tác được", trang không tả cách làm |
| **ChatGPT canvas** [5] | Sửa thẳng trong một bài | Nút "Show changes" | Không áp dụng, một bài một lúc | Lùi từng phiên bản của bài đó |
| **Claude Cowork** [6] | Hỏi theo từng công cụ, hai chế độ Auto và Manual; xoá hẳn thì luôn hỏi | Không thấy nói | Không thấy nói | Trang khuyên tự giữ bản sao lưu, không nói tới nút lấy lại |

Chỗ chung còn trống: không trang nào nói ứng dụng tự nhận ra "anh vừa nói giá mới, còn bốn chỗ ghi giá cũ". Đây là suy ra từ trang trợ giúp, chưa thử tận tay.

## Zero lấy gì
- **Một thẻ gom hết, một nút** (Shopify). Thẻ nằm ngay dưới câu trả lời, không sang trang khác.
- **Dòng nào cũng xem được trước và sau** (Shopify "Show original"), bấm vào dòng là mở ra tại chỗ.
- **Nút lấy lại đứng đúng chỗ nút vừa bấm** (Gemini trong Sheets).

## Zero làm khác, và vì sao
- **Bỏ tích được từng chỗ.** Shopify bắt bỏ cả gói. Tiệm hay có một tờ cố ý giữ giá cũ.
- **Lấy lại cả gói một lần, kể cả ngày hôm sau.** Shopify không có, Gemini mất nút khi sửa tiếp.
- **Không dùng model để tìm chỗ sửa.** Một con số sai là tiền thật, nên máy so tên món, cỡ và số. Chỗ nào chưa chắc thì để riêng, chưa tích.
- **Nói thẳng chỗ không sửa được** (PDF, ô có công thức) và đơn đã báo giá cũ thì giữ nguyên.
- **Được hết hay không đổi gì.** Một tệp đang mở ở Excel thì chưa chỗ nào đổi, để tiệm không rơi vào cảnh hai giá.

## Zero bỏ gì
- Nháp hết hạn sau 10 ngày: thẻ tính lại từ tệp thật mỗi lần mở, nên không có gì để hết hạn.
- Chế độ lập kế hoạch phải tự bật (Notion): chủ tiệm sẽ không biết mà bật.

## Nguồn
1. https://help.shopify.com/en/manual/ai-powered-tools/sidekick/help-and-guidance (đọc trang)
2. https://support.google.com/docs/answer/14356410?hl=en (đọc trang)
3. https://support.google.com/docs/answer/17133843 (đọc đoạn trích ở kết quả tìm)
4. https://www.notion.com/en-gb/help/review-and-approve-plans-before-notion-ai-runs, https://www.notion.com/en-gb/help/notion-agent (đọc đoạn trích ở kết quả tìm)
5. https://help.openai.com/en/articles/9930697-what-is-the-canvas-feature-in-chatgpt (đọc đoạn trích; có tin canvas vừa đổi trong năm 2026, chưa xác nhận)
6. https://claude.com/docs/cowork/safety (đọc trang)
