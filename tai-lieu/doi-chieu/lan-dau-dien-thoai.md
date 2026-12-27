# Đối chiếu 5: lần đầu mở ứng dụng trên điện thoại

Xem ngày 27/12/2026. So với Zero ở cây `kiem15`, bản 6fc6062. Chỉ đọc trang trợ giúp, trang công bố và báo; không mở ứng dụng nào. Dòng ghi "tóm tắt" là đọc qua bản tóm tắt của công cụ tìm, chưa mở tận trang.

## Kết luận
**Zero ngang các hãng về số bước, và có một thứ đáng khoe hơn: đưa bảng giá một lần là cuộc sau nhớ.** Nhưng Zero không nói điều đó với người mới.

**Ba điều học được:**
1. Bớt cửa trước câu hỏi đầu. ChatGPT cho hỏi khi chưa đăng nhập. Zero cần tài khoản vì giữ dữ liệu tiệm, nên giữ, và đã gọn còn hai ô.
2. Cho Zero biết mình ngay từ đầu. Meta AI hỏi vài câu và lấy hồ sơ sẵn có; Gemini và Claude cho mang trí nhớ từ nơi khác sang. Việc tương đương của một tiệm là gửi menu, bảng giá.
3. Câu mẫu phải bấm là chạy. Viên "Tóm tắt một tệp" của Zero chưa làm được vậy.

## Bảng so

| Việc | Claude | ChatGPT | Gemini | Meta AI | Grok | Zero |
|---|---|---|---|---|---|---|
| **Cần tài khoản mới hỏi được** | Có; vào bằng email, Google hay Apple (tóm tắt) [C2] | Không bắt buộc; bản tháng 5/2026 nhắc người chưa đăng nhập trên web, iOS, Android (tóm tắt) [O2]. Tuỳ nơi vẫn có thể bị đòi [O1] | Có, tài khoản Google [G1] | Tài khoản Meta, lập bằng email, Facebook hay Instagram; trang này viết cho kính AI (tóm tắt) [M2] | Báo năm 2025 ghi là không cần (tóm tắt) [X1]. Hiện nay: chưa xác nhận | Có: tên và mật khẩu, hai ô |
| **Chưa đăng nhập thì mất gì** | Không áp dụng | Chỉ một cuộc mỗi lúc, không lưu lại (tóm tắt) [O1] | Không áp dụng | Chưa xác nhận | Chưa xác nhận | Không áp dụng |
| **Hỏi về mình lúc đầu** | Chưa xác nhận | Chưa xác nhận | Chưa xác nhận | Có, vài câu cá nhân (tóm tắt) [M3] | Chưa xác nhận | Một câu: gọi là anh, chị hay bạn |
| **Biết sẵn về mình** | Mang trí nhớ từ AI khác sang [C1] | Chưa xác nhận | Mang trí nhớ và cuộc cũ sang, bản Android có từ tháng 3/2026 (tóm tắt) [G2] | Lấy từ hồ sơ Facebook, Instagram; lúc ra mắt chỉ ở Mỹ và Canada [M1] | Chưa xác nhận | Đọc tệp, ảnh menu rồi nhớ. **Không mách** |
| **Câu mẫu** | Trang trợ giúp khuyên bắt đầu bằng câu đơn giản, cụ thể [C1] | Chưa xác nhận | Chưa xác nhận | Có câu mẫu và mục Discover xem người khác hỏi gì [M1] | Chưa xác nhận | Bốn viên, chung chung |
| **Ảnh, tệp** | Nút cộng [C1] | Có, tính lượt riêng (tóm tắt) [O3] | Nút cộng: chụp, ảnh, tệp [G1] | Chưa xác nhận | Chưa xác nhận | Nút cộng, rồi "Đính tệp hoặc ảnh" |
| **Nói** | Chưa xác nhận | Chưa xác nhận | Nút mic, mở tối đa 5 phút [G1] | Có, bật mặc định được [M1] | Chưa xác nhận | Nút mic; lần đầu hỏi nghe bằng cách nào |

## Zero nên làm
1. Thẻ chào thêm "Chụp menu hay gửi bảng giá, từ đó Zero trả lời đúng giá của tiệm", nút "Gửi bảng giá". `web/js/goi-y.js:33`.
2. Viên "Tóm tắt một tệp" mở chỗ chọn tệp ngay. `web/js/goi-y.js:22`.
3. Nhân viên được mời thì vào thẳng bộ não của tiệm. Năm ứng dụng kia làm cho một người dùng nên không có mẫu để theo; đây là chỗ Zero phải tự làm tốt.

## Điều Zero đang định, ai đúng hơn
- **Hỏi cách gọi ở màn chào:** Zero đúng. Một chạm, bỏ qua được, và thấy ngay ở câu trả lời đầu.
- **Hỏi cách nghe ở lần đầu bấm mic:** giữ. Có nói tiếng đi đâu. Chữ "máy này" nên đổi thành "máy tính chạy Zero".

## Zero không theo
- **Dùng thử không cần tài khoản:** Zero giữ khách, đơn, tiền của tiệm.
- **Mục Discover:** Zero là của riêng một nhà.
- **Bài hỏi nhiều câu lúc đầu:** ảnh menu cho Zero biết nhiều hơn mà nhanh hơn.

## Nguồn
- C1: https://support.claude.com/en/articles/8114491-get-started-with-claude (đã mở)
- C2: https://www.tomsguide.com/how-to-use-claude-ai-on-your-smartphone (tóm tắt)
- O1: https://help.openai.com/en/articles/9125172-the-chatgpt-home-page (tóm tắt)
- O2: https://help.openai.com/en/articles/6825453-chatgpt-rate-limits (tóm tắt, trang ghi chú phát hành)
- O3: https://help.openai.com/en/articles/9275245-using-chatgpt-without-logging-in (tóm tắt, nói về gói miễn phí)
- G1: https://support.google.com/gemini/answer/14554984?hl=en (đã mở, thẻ Android; thẻ iPhone chưa đọc được)
- G2: https://jetstream.blog/en/android-gemini-import-memory-rollout/ (tóm tắt)
- M1: https://about.fb.com/news/2025/04/introducing-meta-ai-app-new-way-access-ai-assistant/ (đã mở, bài tháng 4/2025)
- M2: https://www.meta.com/help/ai-glasses/268464909446763/ (tóm tắt)
- M3: https://www.macrumors.com/2025/04/29/meta-launches-new-ai-app/ (tóm tắt)
- X1: https://www.idownloadblog.com/2025/01/09/xai-debuts-standalone-grok-iphone-app/ (tóm tắt, cũ)

## Chưa đối chiếu được
Số bước và số giây thật của từng ứng dụng, vì không mở ứng dụng nào. Màn đầu hiện nay của Grok và Meta AI: nguồn tìm được đều từ năm 2025.
