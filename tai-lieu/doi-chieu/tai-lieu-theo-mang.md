# Tài liệu theo mảng việc

30/12/2026. Hỏi: một người có vài mảng việc thì lời dặn, tài liệu, sản phẩm của từng mảng nằm ở đâu. Chỉ đọc trang công khai qua tìm kiếm, không mở ứng dụng nào. Dáng trang của Claude và ChatGPT đã xem kỹ hơn ở `giao-dien-chung.md` mục 1.5.

| Ứng dụng | Làm gì | Nguồn |
|---|---|---|
| Claude | Mỗi dự án một trang: lời dặn và kho tài liệu của dự án nằm cùng chỗ, dùng cho mọi cuộc trong đó. Đang chuyển sang bản mới có thêm trí nhớ riêng | [bài 9519177](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects), [bài 14116274](https://support.claude.com/en/articles/14116274-organize-your-tasks-with-projects-in-claude-cowork) |
| ChatGPT | Dự án có hai thẻ Cuộc và Nguồn. Kho tệp chung (Library, nay là Space) lọc được "Tải lên" và "Máy làm ra", xếp vào thư mục | [Library](https://help.openai.com/en/articles/20001052-using-library-to-manage-files-in-chatgpt), [ghi chú bản mới](https://help.openai.com/en/articles/6825453) |
| ChatGPT, chỗ dở | Người dùng phàn nàn kho tệp và dự án là hai nơi không nối nhau: thư mục trong kho không gắn được làm nguồn của dự án. Đây là lời người dùng, không phải tài liệu của hãng | [diễn đàn](https://community.openai.com/t/chatgpt-spaces-pages-library-and-projects-fragmented-document-management-and-poor-integration/1430348) |
| Gemini | "My Stuff" gom thứ máy làm ra, bấm vào thì về cuộc đã làm ra nó. Notebooks có nguồn riêng, tách khỏi chat thường | [blog](https://blog.google/products-and-platforms/products/gemini/gemini-3-gemini-app/), [hỏi đáp](https://support.google.com/gemini/thread/400221624/how-to-find-image-generated-by-gemini-in-my-stuff?hl=en) |
| Grok | Workspace có lời dặn riêng và tệp kèm. Chỉ thấy bài của bên thứ ba, chưa thấy tài liệu của hãng | [bài báo](https://www.latestly.com/socially/technology/grok-workspaces-elon-musk-run-xai-introduces-new-feature-to-organise-files-and-chats-in-one-place-for-web-users-6791990.html) |
| Meta AI | Tìm không thấy chức năng này | |

## Zero lấy
- **Một mảng một trang, lời dặn nằm cạnh tài liệu** (Claude). Mở "Bán hàng" thấy quy định, nguồn, thứ đã làm ra, cách làm riêng.
- **Tách "nguồn" với "đã làm ra"** (ChatGPT). Trùng với `_du-lieu` và `_du-an` của harness, và là ranh giới quan trọng: Zero chỉ tra số ở nguồn.

## Zero làm khác
- **Một nơi duy nhất.** Kho tài liệu và mảng việc là cùng một thư mục, nên không có chuyện hai nơi không nối nhau.
- **Tự xếp.** Các ứng dụng kia bắt người dùng tạo dự án rồi thả đúng chỗ. Ở đây thả vào đâu cũng được, "Chưa xếp" có nút nhờ Zero xếp.

## Bỏ
- Thẻ Cuộc trong mảng việc: harness không ghi cuộc nào thuộc mảng nào. Có nút "Nhờ Zero" mở cuộc mới nói sẵn tên mảng.
- Lời dặn dạng một ô chữ dài. Mỗi quy định một dòng, sửa bỏ từng dòng.
