<p align="center"><img src="web/anh/bieu-tuong-512.png" width="96" alt="Logo Zero"></p>
<h1 align="center">Zero</h1>
<p align="center">Trợ lý AI chạy trên máy của bạn, cho người giỏi việc của mình mà không rành AI.</p>
<p align="center"><img src="gioi-thieu/linh-vat.webp" width="760" alt="Mỗi người một Zero riêng"></p>

Bạn nói một câu ngắn như nói với đồng nghiệp. Zero tự tìm tài liệu, tính lại cho chắc, soạn sẵn, rồi đợi bạn bấm trước khi gửi đi đâu.

- **Sáng mở ra đã có việc làm sẵn.** Nối hộp thư, bấm Bật: Zero đọc thư mới, soạn thư trả lời, nhắc những gì bạn đã hứa.
- **Không gửi bừa.** Mỗi ứng dụng, mỗi người trong đó một mức: Chỉ đọc, Đề xuất, Toàn quyền. Không gửi trùng, không tự gửi số thẻ hay mã OTP.
- **Dặn một lần là nhớ.** Nói "từ nay..." là Zero ghi thành quy định. Điều "không bao giờ" thì máy chặn.
- **Làm ra tệp thật**: Excel, Word, đọc được PDF, ảnh hoá đơn. Sửa sai lấy lại được bản cũ.
- **Tự chạy theo giờ, theo dõi giúp**, trả lời khách trên Zalo, Messenger, Telegram, website.
- **Dữ liệu nằm trên máy bạn.**

<p align="center"><img src="gioi-thieu/ban-sang.webp" width="760" alt="Màn chào buổi sáng: thư đã soạn sẵn, việc đã hứa"></p>

## Cài
Cần có gói Claude Pro trở lên. Zero tự lo phần còn lại.

**Windows 10, 11, cách dễ nhất**
1. Ở đầu trang này bấm nút **Code** màu xanh, chọn **Download ZIP**.
2. Mở tệp vừa tải, bấm **Extract all** để giải nén.
3. Trong thư mục vừa giải nén, bấm đúp **CAI-DAT-WINDOWS.bat**. Windows hỏi thì bấm **More info**, rồi **Run anyway**.

Quen dùng PowerShell thì dán một dòng này thay cho ba bước trên:
```powershell
irm https://raw.githubusercontent.com/tamducphan15-lgtm/zero/main/cai.ps1 | iex
```
**Mac, Linux** (bản thử nghiệm): mở Terminal rồi dán:
```sh
curl -fsSL https://raw.githubusercontent.com/tamducphan15-lgtm/zero/main/cai.sh | sh
```
Vài phút sau Zero mở trong trình duyệt. Đặt tên, mật khẩu, bấm **Nối với Claude** là dùng được. Lần sau bấm biểu tượng Zero.

## Câu hỏi hay gặp
- **Tốn tiền không?** Zero miễn phí. Nó dùng gói Claude của bạn, tính vào hạn mức của gói.
- **Dữ liệu đi đâu?** Trò chuyện, tài liệu, sổ nằm trong thư mục Zero trên máy. Nội dung câu hỏi và phần tài liệu cần đọc được gửi tới Claude để trả lời, như khi bạn dùng Claude.
- **Máy tắt thì sao?** Zero nghỉ theo. Việc tới giờ lúc máy tắt thì mở máy lên làm bù.
- **Cập nhật**: trang Cài đặt, mục Cập nhật. Zero thử bản mới trước, hỏng thì tự về bản cũ.
- **Zero nằm ở đâu?** Trong đúng một thư mục Zero, bạn chọn chỗ lúc cài. Mở ra thấy ngay thư mục của từng trợ lý. Phần của máy ở `he-thong`.
- **Gỡ**: trang Máy này, bấm Tắt Zero, rồi xoá thư mục `he-thong` trong thư mục Zero. Tài liệu của bạn nằm ngoài thư mục đó nên vẫn còn.

## Cho người viết mã
Python 3.12, FastAPI, SQLite, web không khung. `nen/` là agent-harness, nền của mọi lượt: lớp canh, cổng gửi, sổ, quy định có khoá. Mỗi trợ lý một thư mục riêng. `zero/` là máy chủ, mỗi tính năng một tệp trong `zero/mang/`. `web/` là giao diện. Chạy từ mã: `uv sync` rồi `uv run python -m zero`.

Giấy phép MIT. Logo, nhân vật của Zero vẽ riêng cho dự án này. Logo các ứng dụng là của hãng đó, chỉ dùng để chỉ đúng ứng dụng.
