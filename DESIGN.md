---
name: Zero
description: Trợ lý AI riêng chạy trên máy của anh; buồng lái tối ấm, một gia đình trứng có mặt ở mọi nơi.
colors:
  bg: "#0e0e16"
  bg2: "#20202e"
  bg3: "#2a2a3a"
  border: "#3c3c54"
  the: "#1b1b27"
  thanh-ben: "#0a0a11"
  field-line: "#6c6c8a"
  text: "#f3f3fb"
  text2: "#c0c0da"
  text3: "#9a9ab6"
  accent: "#ff7a3c"
  accent-ink: "#ffab81"
  accent-solid: "#ff7a3c"
  on-accent: "#1a1400"
  accent2: "#8b5cf6"
  accent2-ink: "#d5b5ff"
  accent2-solid: "#7c3aed"
  on-accent2: "#ffffff"
  green: "#34d36b"
  red: "#f4565a"
  yellow: "#f0c020"
  warn-ink: "#e0a04a"
  danger-ink: "#ff8a8a"
  link-ink: "#7fb0ff"
  code-bg: "#0c0c16"
  bg-light: "#f4efe8"
  bg2-light: "#ffffff"
  bg3-light: "#f7f2ea"
  border-light: "#ddd5ca"
  the-light: "#ffffff"
  thanh-ben-light: "#ebe4da"
  field-line-light: "#8c8174"
  text-light: "#1c1a24"
  text2-light: "#55505f"
  text3-light: "#625c6b"
  accent-light: "#e85d1f"
  accent-ink-light: "#9a3a0b"
  accent-solid-light: "#c2410c"
  on-accent-light: "#ffffff"
  accent2-light: "#7c3aed"
  accent2-ink-light: "#6d28d9"
  green-light: "#10602d"
  red-light: "#d11f1f"
  yellow-light: "#7f4b08"
typography:
  display:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  number:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  title:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  body:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1.5
  meta:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
  mono:
    fontFamily: "'SF Mono', 'Fira Code', 'Consolas', ui-monospace, monospace"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  6: "6px"
  8: "8px"
  10: "10px"
  12: "12px"
  14: "14px"
  16: "16px"
  vien: "999px"
spacing:
  2: "2px"
  4: "4px"
  6: "6px"
  8: "8px"
  10: "10px"
  12: "12px"
  14: "14px"
  16: "16px"
  18: "18px"
  24: "24px"
  32: "32px"
components:
  button-primary:
    backgroundColor: "{colors.accent2-solid}"
    textColor: "{colors.on-accent2}"
    rounded: "{rounded.8}"
    padding: "7px 16px"
  button-ghost:
    backgroundColor: "rgba(255, 255, 255, 0.07)"
    textColor: "{colors.text}"
    rounded: "{rounded.8}"
    padding: "7px 14px"
  button-confirm:
    backgroundColor: "{colors.accent-solid}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.8}"
    padding: "9px 18px"
  card-glass:
    backgroundColor: "{colors.the}"
    textColor: "{colors.text}"
    rounded: "{rounded.16}"
    padding: "18px"
  dialog:
    backgroundColor: "{colors.bg2}"
    textColor: "{colors.text}"
    rounded: "{rounded.14}"
    width: "560px"
  rail-item-active:
    backgroundColor: "rgba(255, 105, 45, 0.12)"
    textColor: "{colors.accent}"
---

# Design System: Zero

Gốc của tệp này là giao diện Javis cũ (câu 41). Ngày 25/12/2026 anh muốn giao diện khiến anh thốt lên "wow", nên tầng nền, thang chữ, lưới và chuyển động đặt lại; giữ nguyên tông tối là chính, cam buồng lái là màu nhấn duy nhất, phông chữ, bố cục thanh bên và gia đình trứng. Bảng biến dùng được ngay nằm ở `web/mau.css`; phần đầu trang phía trên và tệp đó phải khớp nhau, có bài kiểm so.

## Overview

**Creative North Star: "Buồng lái kính quanh khoang não"**

Một buồng lái: nền tối gần đen ngả tím, bốn tầng sáng dần về phía người, đồ thị tri thức phát sáng ở giữa, và một màu cam ấm để chỉ chỗ đang chọn hay việc cần bấm. Tím là màu phụ, dùng cho nút chính và cho khoang não.

Có hai tông đầy đủ. Tông tối là mặc định. Tông sáng không phải bản đảo màu: nó là "giấy ngà ấm, mực gần đen, nhấn cam đậm", trong đó thẻ trắng nổi trên giấy ngà, bóng nâu rất nhạt thay cho bóng đen, và viền vòng thay cho quầng sáng.

**Key Characteristics:**
- Nền tối ngả tím, chữ gần trắng; tông sáng là giấy ngà, không phải trắng tinh.
- Cam là màu nhấn duy nhất cho trạng thái đang chọn và việc xác nhận; tím cho nút chính.
- Bốn tầng nền sáng dần: thanh bên, trang, thẻ, hộp thoại. Kính mờ thật chỉ ở nơi có gì chạy phía sau.
- Chữ thân trang 16px, một họ chữ, sáu bậc cách nhau rõ. Trang nào cũng có một điểm nhìn đầu tiên.
- Mỗi người một quả trứng, một màu, một nét mặt, ở mọi nơi có tên người đó.
- Thanh bên trái gom trang vào bốn nhóm gập, mỗi lúc một nhóm mở; thanh trên cao 52px có ở mọi trang.
- Trang mở ra là nội dung: không tiêu đề, không câu giới thiệu. Lời giải thích nằm sau nút (i).

## Colors

Bảng màu là nền tối ngả tím với một điểm cam ấm; mọi màu đổi theo tông đều đi qua biến.

### Primary
- **Cam buồng lái** (`accent`, tông sáng `accent-light`): chấm, gạch, viền, mục đang chọn trên thanh bên. Không mang chữ.
- **Cam mực** (`accent-ink`): màu cam dùng cho CHỮ, sáng hơn trên nền tối và đậm hơn trên nền sáng để đủ tương phản.
- **Cam đặc** (`accent-solid`, chữ đè lên là `on-accent`): tô đặc nút xác nhận.

### Secondary
- **Tím khoang não** (`accent2`): viền khi rê chuột lên nút phụ, quầng của đồ thị.
- **Tím đặc** (`accent2-solid`, chữ đè lên là `on-accent2`): nút chính. Chữ trắng trên tím này đạt 5,7:1.
- **Tím mực** (`accent2-ink`): chữ tím trên nền.

### Neutral
- **Bốn tầng nền** (`thanh-ben`, `bg`, `the`, `bg2`): thanh bên, trang, thẻ, rồi hộp thoại và thực đơn. Thẻ hơn trang 1,13:1 ở tông tối, 1,14:1 ở tông sáng (đo). `bg3` cho đầu bảng.
- **Viền** (`border`): viền đặc của hộp thoại, bảng, đường kẻ. **Viền ô nhập** (`field-line`): đủ 3:1 trên mọi tầng, dùng cho ô nhập, ô chọn và công tắc đang tắt.
- **Chữ ba bậc** (`text`, `text2`, `text3`): chữ chính, chữ phụ, chữ mờ nhất còn đọc được.

### Trạng thái
- **Xanh, đỏ, vàng** (`green`, `red`, `yellow`): xong, lỗi hoặc nguy hiểm, cảnh báo. Mỗi trạng thái có bộ ba mực, nền nhuộm, viền trong `web/mau.css` (`--warn-ink`, `--warn-wash`, `--warn-line` và tương tự cho `danger`, `ok`, `info`).
- **Mực liên kết** (`link-ink`) và **nền khối code** (`code-bg`) kèm sáu màu cú pháp `--tok-*`.

### Named Rules
**Luật Một Nguồn Màu.** Màu nào đổi theo tông thì lấy từ biến trong `web/mau.css`. Gõ thẳng mã màu trong trang là tông sáng vỡ ở chỗ đó.

**Luật Mực Khác Nền Tô.** Chữ màu cam dùng `accent-ink`, không dùng `accent`; nút tô đặc dùng `accent-solid` và `on-accent`. Một màu không thể vừa nổi trên nền trắng vừa đỡ được chữ trắng.

## Typography

**Display / Body Font:** Be Vietnam Pro, dự phòng Segoe UI rồi Arial. Một họ chữ cho cả trang, đủ dấu tiếng Việt.
**Label-Mono Font:** SF Mono, dự phòng Fira Code, Consolas; chỉ cho code và cửa sổ lệnh.

### Hierarchy
Sáu bậc, không có bậc xen giữa. Biến tương ứng là `--fs-<số>`, tự nhân theo cỡ chữ người dùng chọn.
- **Display** (600, 34px, dòng 1,2, khít -0,02em; điện thoại 28px): lời chào. Mỗi màn nhiều nhất một chỗ.
- **Number** (600, 28px, số đều cột): con số dẫn đầu của trang số, và tên của thứ đang mở. Lớp `.so-lon`, nhãn `.nhan-so`, dòng so kỳ trước `.so-voi.len` hay `.xuong`.
- **Title** (600, 20px, dòng 1,3, khít -0,01em): tiêu đề nhóm, thẻ, hộp thoại.
- **Body** (400, 16px, dòng 1,5): chữ thân trang; tên trong danh sách thì đậm 600.
- **Label** (500, 14px): chữ trên nút, nhãn, dòng phụ, mô tả trong thẻ.
- **Meta** (400, 12px): giờ, số đếm, huy hiệu. Không xuống dưới bậc này.
- **Mono** (400, 14px): khối code, đường dẫn.

Phông có ba độ đậm 400, 500, 600; 600 là đậm nhất. Hai thứ cạnh nhau khác vai thì khác cả cỡ lẫn màu, đừng chỉ khác một điểm ảnh.

## Layout

Bố cục giữ như Javis cũ (câu 41): thanh bên trái rộng 176px, thu lại còn 60px; thanh trên cao 52px có ở mọi trang; phần còn lại là trang đang mở. Trên thanh bên, mục Trò chuyện đứng riêng trên cùng, rồi bốn nhóm gập, nhóm Hệ thống ghim xuống đáy. Danh sách trang của Javis ở `web/trang-cu.md`.

- **Thanh bên** (25/12/2026): Làm việc (Việc, Của tôi, Chuyên gia, Team, Khách), Bộ não (Wiki, Tệp, Trí nhớ, Chia sẻ), Năng lực (Kỹ năng, Ứng dụng, Code), Hệ thống (Model, chi phí; Máy này, Cài đặt, Tài khoản). Mỗi lúc một nhóm mở và được nhớ. Nhóm gập có trang đang mở thì tên nhóm màu `accent-ink`, có thứ mới thì mang số. Trang phụ là thẻ trong trang mẹ.
- **Thanh trên**: trái là ô đổi bộ não, giữa là việc nền đang có, phải là nút (i), chuông, tông, tên người, đăng xuất. Không ghi tên trang; riêng điện thoại thì có vì thanh bên nằm khuất.
- **Đầu trang**: hàng thẻ (nếu có) rồi tới nội dung. Nút (i) đứng một chỗ cho mọi trang: trên thanh trên, cạnh chuông; rê, bấm hay dùng phím đều mở.
- **Trang danh sách**: khung chung `khungDs`: cột lọc 230px bên trái (hình, nhãn, số đếm, gập được, dính khi cuộn), bên phải một hàng gồm ô tìm và nút chính, rồi danh sách. Từ 860px trở xuống cột lọc thành một hàng viên vuốt ngang. Trang mẫu là Ứng dụng. Nút chính tô cam đứng ngoài cùng bên phải, nút phụ ở điện thoại chỉ còn hình, cách làm ít dùng nằm trong nút ba chấm. Dòng đầu cột lọc luôn là Tất cả; thứ đã xoá, thùng rác, chỗ cần xem cũng là một dòng ở cột này. Dòng có số 0 tự ẩn, cột chỉ còn Tất cả thì ẩn cả cột; dòng đang chọn nằm trong địa chỉ. Mỗi thẻ trong danh sách bày một nút hay dùng, phần còn lại vào nút ba chấm, việc khó lấy lại thì chữ đỏ. Gõ vào ô tìm là tìm trong mọi thứ. Trang không có gì để lọc thì bỏ cột, giữ hàng đầu (Code).
- **Bề rộng cột**: 1200px, màn từ 1600px thì 1360px. Mọi trang chung một bề rộng, từ 1100px trở lên cột nằm đúng giữa, chừa hai bên bằng nhau; hàng thẻ thẳng mép với cột.
- **Nhịp dọc**: 14px giữa hai thẻ cùng nhóm, 32px giữa hai nhóm lớn (`--space-32`), để mắt thấy nhóm trước khi đọc.
- **Trang trống**: một dòng nói rõ còn trống và một nút hay một câu mẫu (`conTrong`). Các bước hướng dẫn nằm sau nút (i).
- **Màn chào Trò chuyện, "Bàn sáng nay"** (25/12/2026): từ trên xuống là lời chào theo buổi 34px (điện thoại 28px), một dòng kể việc thật Zero đã làm lúc người ta vắng, ô soạn (rộng tối đa 760px), một hàng tối đa bốn viên, rồi tối đa ba thẻ sống: Cần bấm, Khách đang đợi, Hôm nay. Mỗi thẻ một con số dẫn đầu và nhiều nhất ba dòng cao bằng nhau nên các dòng thẳng hàng qua cả ba thẻ. Bấm xong được ngay trên dòng. Thẻ không có gì thì không hiện; cả ba trống thì chỉ còn một câu. Ô soạn đứng một chỗ từ khung hình đầu, thứ về muộn chỉ điền vào chỗ sẵn. Đang gõ thì ba thẻ mờ lùi lại. Ánh sáng nền dời theo buổi. Gửi câu đầu thì ô soạn về đáy.
- **Đọc trong Trò chuyện**: cột chữ 780px, chỉ câu của người có bong bóng, câu trả lời nằm thẳng trên trang; bảng rộng quá cột thì tràn tới 960px. Gửi xong thì câu hỏi trượt lên đầu màn và màn đứng yên, chữ dài thêm phía dưới. Dưới câu trả lời còn Sao chép, Chưa đúng, ba chấm và dấu Đã kiểm; câu cũ thì rê tới mới hiện.
- **Lúc chờ**: lòng đỏ thở ngay chỗ câu trả lời sẽ hiện, có vòng quay khi đang chạy một bước; ba ý nghĩ mới nhất trôi lên, ý cũ mờ dần; có chữ thì gập thành một dòng "Zero nghĩ 25 giây, 9 ý". Tệp đang làm ra là một thẻ có từng dòng chạy vào, xong thì viền cam sáng lên một nhịp.

Điện thoại ngang máy tính (câu 13): mốc chính là 860px (CSS cũ dùng 20 lần), từ đó trở xuống thanh bên rút về 0 và thành ngăn kéo; mốc 600px (13 lần) cho màn hẹp. CSS cũ còn dùng lẻ các mốc 900px, 760px, 700px, 640px, 480px cho từng trang; mỗi trang làm gì ở mỗi mốc thì lát dựng màn đọc trong CSS cũ của trang đó. Chữ thân trang giữ 16px ở mọi cỡ màn. Nút và ô nhập đứng cạnh nhau cùng cao 40px (`--ctl-h`), đủ lớn cho ngón tay.

Khoảng cách theo bậc 2px, dày: 6px, 8px, 10px là ba khoảng dùng nhiều nhất giữa các phần tử; đệm trong thẻ kính 18px, đầu hộp thoại 14px 16px; cặp đệm hay gặp nhất là 10px 12px và 8px 10px. Hộp thoại rộng 560px, không quá 90% bề ngang màn và 80% bề cao.

## Elevation & Depth

Chiều sâu tới từ bốn tầng nền sáng dần, rồi mới tới bóng: bóng đen trên nền gần đen thì mắt không thấy. Mỗi thẻ có một nét sáng 1px ở mép trên, viền mảnh, và bóng dưới chân, gói trong một biến `--the-bong`; cần chú ý thì `--the-bong-nhan`, rê chuột thì `--the-bong-re`.

Kính mờ thật (`backdrop-filter`) chỉ dùng ở nơi có gì chạy phía sau: ô Ctrl K, bảng nổi trên đồ thị, màn che sau hộp thoại. Thẻ nằm trên nền trơn thì không mờ, mờ một nền trơn không ai thấy mà máy vẫn tốn sức.

**Shadow Vocabulary**
- `--shadow-1` (`0 4px 14px rgba(0, 0, 0, 0.28)`): độ cao thấp nhất, ví dụ thực đơn nhỏ nổi trên trang.
- `--shadow-2` (`0 8px 30px rgba(0, 0, 0, 0.45)`): độ cao giữa.
- `--shadow-3` (`0 24px 70px rgba(0, 0, 0, 0.62)`): hộp thoại, thực đơn, chuông, lời báo nổi.
- `--the-bong`, `--the-bong-nhan`, `--the-bong-re`: thẻ lúc thường, lúc cần chú ý, lúc rê chuột.
- `--accent-ring`: quầng cam quanh thứ đang chọn; ở tông sáng nó thành viền vòng 3px.

**Luật Đổi Chất Liệu Theo Tông.** Ở tông sáng, không bê nguyên kính tối, bóng đen, quầng sáng sang: dùng các biến cùng tên, giá trị của tông sáng đã đổi chúng thành tô sẫm nhẹ, bóng nâu nhạt và viền vòng.

## Motion

Chuyển động để người ta thấy thứ vừa bấm đáp lại, và thấy một thứ từ đâu ra, đi về đâu. Chỉ chuyển `transform` (`translate`, `scale`) và `opacity`. Biến ở `web/mau.css`, không trang nào tự đặt số riêng.

| Biến | Giá trị | Dùng cho |
|---|---|---|
| `--ease-out` | `cubic-bezier(0.23, 1, 0.32, 1)` | hiện ra, mất đi, đáp lại tay người |
| `--ease-in-out` | `cubic-bezier(0.77, 0, 0.175, 1)` | thứ đang có trên màn dời chỗ hay co lại |
| `--ease-drawer` | `cubic-bezier(0.32, 0.72, 0, 1)` | ngăn kéo, ô soạn, thứ đi quãng xa |
| `--t-nhan` | 120ms | nhấn, rê |
| `--t-nho` | 150ms | thực đơn, bảng nhỏ, và mọi lúc đi ra |
| `--t-vua` | 220ms | hộp thoại, lời báo, dòng mới |
| `--t-lon` | 320ms | ngăn kéo, ô soạn, thứ đi quãng xa |

- **Vào**: từ `opacity 0`, `scale 0.96` tới 1. Hộp thoại nở từ giữa; thực đơn, chuông, bảng nhỏ nở từ đúng nút vừa bấm (`dom.js` đo và đặt `--goc-x`, `--goc-y`). Lời báo nổi vào ra ở phía mép gần nhất, các lời còn lại lướt sang chỗ mới. **Ra** cùng đường, nhanh hơn vào.
- **Nhấn**: nút co 0,97; thẻ bấm được (`.bam-duoc`) co 0,985; dòng rộng ở thanh bên, danh sách, bộ lọc thì sẫm nền ngay, không co.
- **Không chuyển động**: Ctrl K, đổi trang, phím tắt, gõ chữ. Việc làm hàng trăm lần một ngày thì nhanh là đẹp nhất.
- Hiện, tắt dùng transition với `@starting-style` để bấm lại giữa chừng không giật; keyframes chỉ cho thứ lặp như vòng quay.
- Linh vật và người kéo thả theo lò xo ở `linh-vat/lo-xo.js`. Lò xo chỉ nảy khi tay người vừa ném nó đi.
- Máy bật Giảm chuyển động thì mọi thứ hiện ngay, không trôi, không nở.

## Shapes

Góc bo vừa phải, tăng theo cỡ phần tử: 8px cho nút (cũng là góc bo dùng nhiều nhất), 10px cho nút trong thẻ, 14px cho hộp thoại, 16px cho thẻ kính; 999px cho phần tử dạng viên; hình tròn cho chấm và ảnh tròn. Các bậc 6px và 12px có dùng cho phần tử nhỏ và thẻ nhỏ. CSS cũ còn lẻ các góc 7px, 9px (mục thanh bên); màn mới dùng bậc trong `web/mau.css`. Viền đặc 1px màu `border` cho hộp thoại và bảng; viền mảnh `--hairline` cho mặt kính; nút phụ dùng `--btn-line` để viền nhìn thấy được.

## Components

### Buttons
Nút cao ít nhất 40px khi đứng cạnh ô nhập, chữ 14px đậm 500, bo 8px.
- **Nút chính** (`.s-btn` cũ): tô tím đặc, chữ trắng, đệm 7px 16px, đậm 600. Rê chuột: mờ còn 0,88. Tắt: mờ 0,5.
- **Nút phụ** (`.s-btn-ghost` cũ): nền `--btn-fill`, viền `--btn-line`, chữ `text`, đệm 7px 14px, đậm 500. Rê chuột: nền `--btn-fill-hover`, viền tím.
- **Nút xác nhận** (`.fm-use`, `.s-btn.run` cũ): tô cam đặc, chữ `on-accent`, đệm 6px 18px, đậm 600, có nét sáng mép trên và bóng cam nhẹ dưới chân. Dùng cho việc chính của một hộp thoại (Đăng nhập, Chạy).
- **Nút trong thẻ** (`.gcard-btn` cũ): như nút phụ nhưng bo 10px, rộng hết thẻ; rê chuột thì tô cam đặc. Biến thể nguy hiểm: chữ đỏ, viền `--danger-line`, rê chuột nền `--danger-wash`.

### Cards
- **Thẻ** (`.the-kinh`): nền `--glass`, bo 16px, đệm 18px, bóng `--the-bong`. Thẻ bấm được rê chuột thì nhấc lên 2px, viền cam nhạt. Thẻ đang dùng: `--the-bong-nhan`. Thẻ đang tắt: nền `--surface-1`, chữ `text3`, không bóng; không làm mờ cả thẻ vì người ta vẫn phải đọc để biết có nên bật lại.
- **Ô số**: nhãn `.nhan-so`, số `.so-lon`, dòng so kỳ trước `.so-voi`. Trang số nào cũng có một con số dẫn đầu.

### Inputs
- Ô nhập, ô chọn: nền `--field-bg`, cao bằng nút đứng cạnh (40px, `--ctl-h`), chữ 16px; ô chìm dùng `--sunken`. Viền `--field-line` đủ 3:1; rê thì `text3`; đang gõ thì viền và vòng `accent`; sai thì `red` kèm một câu ngay dưới ô. Ô mật khẩu có nút Hiện.
- Dòng lọc và nút chọn nhóm: thứ đang xem thì xám sáng (`--surface-3`), chữ đậm 600. Cam chỉ còn ở mục thanh bên, gạch dưới hàng thẻ, một nút chính và số đếm.

### Ô số và hình ứng dụng
- **Ô số** (`web/js/o-so.js`): mọi trang có số dùng chung một ô: tên 14px, con số 28px đậm 600, một dòng so kỳ trước có mũi tên xanh hay đỏ, một ý giải thích. Số dài trong ô hẹp thì tự nhỏ lại, không gãy dòng. Trang nào có điều phải lo thì mở đầu bằng một câu kết luận.
- **Hình ứng dụng** (`web/js/hinh-ung-dung.js`): nét trắng tự vẽ trên nền màu riêng của từng ứng dụng, không chép logo của hãng. Màu nền này không đổi theo tông nên là chỗ được gõ thẳng mã màu.

### Navigation
- **Thanh bên**: nền `--rail-bg`, tầng thấp nhất, viền phải mảnh. Tên nhóm và mục: biểu tượng 19px và nhãn, chữ `text2`, bo 8px, đệm 7px 8px 7px 16px, mục trong nhóm lùi vào 20px; rê chuột nền `--surface-2`; đang chọn thì chữ cam trên nền `--accent-wash-2`, kèm một vạch cam 3px phát sáng ở mép trái. Chấm tròn báo có tin chưa đọc. Thu, mở trong 0,28 giây.

### Dialog
- Màn che `--scrim` mờ 6px; hộp rộng 560px, nền `bg2`, viền `border`, bo 14px, bóng `--shadow-3`. Đầu hộp: chữ 20px đậm 600, kẻ dưới. Nút xác nhận cam ở cuối. Riêng màn đăng nhập là cổng: quả trứng đứng trên mép hộp nhìn người ta gõ, tới ô mật khẩu thì nhắm mắt.

### Tables
- Bảng trong tin nhắn và tài liệu: viền 1px `border` quanh từng ô, đệm 4px 8px, chữ 14px, đầu bảng nền `bg3`; bảng rộng thì cuộn ngang trong khung của nó. Bảng danh sách: chỉ kẻ dưới từng dòng, đệm 6px 10px, chữ 16px.

### Gia đình trứng (thành phần riêng, nét nhận ra Zero)
- Zero và từng chuyên gia là một quả trứng có lòng đỏ, cũng là số 0. Ở đâu có tên người đó thì ở đó có mặt người đó, cùng một màu, cùng nét mặt: `matTrung(c, { co, tam })` ở `web/js/linh-vat/mat.js`. Không vẽ vòng tròn chữ cái.
- Cỡ: 22px trong dòng chữ, 32px ở danh sách, 48px ở thẻ, 72px ở hồ sơ, 96px ở màn đăng nhập.
- Màu lòng đỏ gán theo thứ tự lập, hết tám màu mới lặp; màu của Zero để riêng cho Zero. Người có ảnh thì ảnh cắt hình quả trứng.
- Nét mặt theo việc thật (bảy tâm trạng `TAM`): đang làm thì cúi mày và khẽ lắc, xong thì cười, hỏng thì mếu, khuya thì lim dim. Đổi nét mặt thì nhún một cái. Rảnh thì đứng yên, không cử động cho vui mắt.

### Đồ thị tri thức (thành phần riêng)
- Khoang não kiểu galaxy (câu 79, câu 135): nền `--brain-bg` là quầng tím toả từ giữa ra nền gần đen, phủ `--brain-vignette` tối dần ở mép; nhãn vùng dùng `--brain-ink`, vùng đang nóng dùng `--brain-ink-hot`; bảng nổi trên đồ thị dùng `--brain-glass`. Hiệu ứng chuyển động của đồ thị giữ như cũ.

## Do's and Don'ts

### Do:
- **Do** lấy mọi màu, cỡ chữ, khoảng cách, góc bo từ biến trong `web/mau.css`.
- **Do** làm đủ cả hai tông cho mỗi màn, thử ở 390px và ở 1280px bề ngang.
- **Do** giữ thanh bên 176px, thanh trên 52px và bốn nhóm như mục Layout.
- **Do** dùng cam cho đúng một việc chính trên mỗi vùng: mục đang chọn hoặc nút xác nhận.
- **Do** giữ chữ thân trang 16px trên điện thoại.

### Don't:
- **Don't** chọn màu mới, họ chữ mới hay bậc chữ mới ngoài thang; bố cục thanh bên và bốn nhóm giữ nguyên (câu 41).
- **Don't** đặt đường cong hay thời lượng riêng trong một trang; lấy ở mục Motion.
- **Don't** làm mờ cả khối bằng `opacity` để nói "đang tắt"; đổi màu chữ và nền.
- **Don't** gõ thẳng mã màu trong trang, mảnh hay thuộc tính style.
- **Don't** dùng chữ cam bằng `accent` trên nền sáng; dùng `accent-ink`.
- **Don't** thêm ngoại lệ cho bộ quét bằng lời miễn viết trong tệp, bỏ cả luật hay bỏ cả tệp.

### Phần người dùng tự chọn
Bộ màu, cỡ chữ ở trên là mặc định. Người dùng đổi được sáu màu nhấn (cam, hồng, xanh lá, xanh biển, vàng nắng, mực), bốn cỡ chữ, tên và logo; tất cả qua biến ở `web/mau.css` (`data-mau`, `data-co` trên thẻ html). Vì vậy:
- **Do** viết màu nhấn bằng `--accent*`, cỡ chữ bằng `--fs-*`. Gõ `16px` hay mã cam trong trang là chỗ đó không đổi theo.
- **Do** thử màn mới ở cỡ Rất lớn (hệ số 1,25) và một màu nhấn khác cam.
- Linh vật và người trong văn phòng là một quả trứng có lòng đỏ, cũng là số 0 của Zero. Màu lòng theo màu nhấn; vỏ, mắt, miệng giữ nguyên.

### Ba điều giữ
Ba điều anh dặn giữ. Phần tử nào thuộc ba điều này mà bộ quét giao diện kêu thì KHÔNG sửa cho hết kêu; nó thành ngoại lệ hẹp nhất có thể, thêm bằng `impeccable hooks ignore-value`, lý do viết đúng khuôn `Chủ quyết (câu N): <vì sao>`. Mọi chỗ khác bộ quét kêu thì sửa.

1. **Bố cục Javis cũ, đủ các trang** (câu 41): thanh bên theo nhóm, thanh trên, các trang trong `web/trang-cu.md`.
2. **Điện thoại ngang máy tính** (câu 13): mọi màn dùng được ở màn hẹp, mốc 860px và 600px.
3. **Đồ thị tri thức kiểu galaxy có hiệu ứng, và các món nhỏ** (câu 79, câu 135): khoang não phát sáng, chuyển động của đồ thị; gợi ý tin kế tiếp, thả cảm xúc, âm thanh giao diện, chuỗi ngày, ngày sạch, huy hiệu, lời chúc.

Khi lát 1.12 chạy bộ quét trên CSS cũ, nó kêu 26 chỗ, lát dựng màn sẽ gặp lại khi chép sang: 20 chỗ "vạch màu một bên hộp bo góc" (dòng ghim, trích dẫn, thẻ việc trong chat), 2 chỗ viền màu dày trên hộp bo góc, 2 chỗ họ chữ (Montserrat, Arial đứng một mình), 2 chỗ chuyển động nảy của linh vật. Chưa chỗ nào thành ngoại lệ: không chỗ nào trong 26 chỗ nằm trong tệp của Zero, và phần lớn không thuộc ba điều giữ.
