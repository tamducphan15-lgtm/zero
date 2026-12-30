# Product

<!-- impeccable:product-schema 1 -->

Sự thật về sản phẩm Zero, theo quyết định ở `tai-lieu/phong-van.md` câu 328 tới 334. Cách làm ở `THIET-KE.md`, giao diện ở `DESIGN.md`.

## Platform

web, chạy trên máy của người dùng (Windows; Mac và Linux là bản thử nghiệm)

## Users

- Người làm văn phòng, chủ cửa tiệm, người có nghề: giỏi việc của mình, muốn dùng AI, không giỏi thiết lập, không biết AI chạy thế nào, không có thời gian học.
- Người trong nhà hay trong nhóm dùng chung một máy: mỗi người một tài khoản, chỉ thấy phần của mình.
- Dùng máy tính và điện thoại ngang nhau.

## Product Purpose

- Người dùng nói một câu ngắn, Zero làm tới nơi: tự tìm tài liệu, tính lại, soạn sẵn, đợi bấm trước khi gửi.
- Bốn điều phải chặn: nói xong mà chưa xong; sai số, bịa, không có nguồn; quên điều đã dặn; lặng lẽ hỏng hoặc báo quá nhiều.
- Đo bằng: một người mới tự làm được năm việc văn phòng quen thuộc mà không ai chỉ.

## Positioning

- Một ứng dụng đóng gói, dán một dòng là cài xong. Không sửa tệp cấu hình, không điền mã số.
- `nen/` (agent-harness) là cách làm việc duy nhất: cổng gửi, sổ, quy định có khoá, cách làm có sẵn.
- Lấy điều hay nhất của Claude chat, Cowork, Projects, Code và Duet, gói lại cho người không rành công nghệ.

## Operating Context

- Ba mức cho từng ứng dụng và từng người trong ứng dụng: Chỉ đọc, Đề xuất, Toàn quyền. Mặc định là Đề xuất.
- Dữ liệu nằm trên máy người dùng. Phần cần đọc được gửi tới Claude để trả lời.
- Việc theo giờ và việc canh chạy khi máy bật; máy tắt thì làm bù lúc mở lại.

## Capabilities and Constraints

- Thêm tính năng thì đặt vào chỗ người dùng đang đứng, không thêm trang mới.
- Không để mã nội bộ, tên biến, chữ kỹ thuật lọt ra màn hình.
- Bản công khai dựng bằng `dung/phat_hanh.py`, không mang dữ liệu, tên hay lịch sử của ai.
- Giao diện tiếng Việt. Ngôn ngữ khác: chưa quyết.

## Brand Commitments

- Tên Zero. Logo là quả trứng có đường nứt chữ Z.
- Zero của mỗi người là quả trứng đó đã nở: con vật, màu, đồ đeo, món ở cạnh, vỏ và tính nết riêng.
- Dáng chung theo ứng dụng Claude, không lấy tên, logo, phông riêng của họ.

## Design Principles

Theo thứ tự: trọn vẹn, dễ hiểu, gọn gàng, ấn tượng.
