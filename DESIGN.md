---
name: Zero
description: Trợ lý AI riêng chạy trên máy của anh; giao diện ghi lại từ Javis cũ, không vẽ mới.
colors:
  bg: "#0e0e16"
  bg2: "#181822"
  bg3: "#22222e"
  border: "#36364c"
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
  bg-light: "#fbf9f7"
  bg2-light: "#ffffff"
  bg3-light: "#f7f4ef"
  border-light: "#e7e1da"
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
  title:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.25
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
    backgroundColor: "rgba(22, 22, 31, 0.55)"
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

Tệp này GHI LẠI giao diện Javis cũ (commit 7abbf0f58 của kho Javis: `dashboard/style.css`, `dashboard/console.css`, một hộp thoại trong `dashboard/index.html`) để khoảng 50 màn của Zero dựng theo. Không màu, kiểu chữ hay kích thước nào ở đây là chọn mới. Bảng biến dùng được ngay nằm ở `web/mau.css`; phần đầu trang phía trên và `web/mau.css` phải khớp nhau, có bài kiểm so. Sau lát 1.12 tệp này khoá như bản gốc.

## Overview

**Creative North Star: "Buồng lái kính quanh khoang não"**

Tên này ghép từ chính lời chú trong CSS cũ ("cockpit", "glassmorphism và glow", "khoang não"); anh chưa đặt tên, điều phối hỏi anh nhận hay đổi. Giao diện cũ là một buồng lái: nền tối gần đen ngả tím, các mặt kính mờ chồng lên nhau, đồ thị tri thức phát sáng ở giữa, và một màu cam ấm để chỉ chỗ đang chọn hay việc cần bấm. Tím là màu phụ, dùng cho nút chính và cho khoang não.

Có hai tông đầy đủ. Tông tối là mặc định. Tông sáng không phải bản đảo màu: nó là "giấy ngà ấm, mực gần đen, nhấn cam đậm", trong đó mặt kính trắng mờ thay cho kính tối, bóng nâu rất nhạt thay cho bóng đen, và viền vòng thay cho quầng sáng.

**Key Characteristics:**
- Nền tối ngả tím, chữ gần trắng; tông sáng là giấy ngà, không phải trắng tinh.
- Cam là màu nhấn duy nhất cho trạng thái đang chọn và việc xác nhận; tím cho nút chính.
- Mặt kính mờ có viền mảnh, tách lớp bằng bóng ba độ cao.
- Chữ thân trang 16px, một họ chữ cho cả trang.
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
- **Nền ba bậc** (`bg`, `bg2`, `bg3`): nền trang, nền thẻ và hộp thoại, nền đầu bảng.
- **Viền** (`border`): viền đặc của hộp thoại, bảng, đường kẻ.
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
- **Title** (600, 18px, dòng 1,25): tiêu đề trang và tiêu đề hộp thoại. Cỡ lớn hơn (20px, 22px) hiếm, chỉ ở vài chỗ mở đầu.
- **Body** (400, 16px, dòng 1,5): chữ thân trang, chữ trên nút (nút dùng 500 hoặc 600, dòng 1,25). 16px là cỡ dùng nhiều nhất trong CSS cũ.
- **Label** (600, 13px): nhãn, dòng phụ, chữ trong bảng dày. Các cỡ 14px, 15px, 12px, 11px có dùng cho dòng phụ và huy hiệu; không xuống dưới 11px.
- **Mono** (400, 14px): khối code, đường dẫn.

Độ đậm 600 là độ đậm của hầu hết nhãn và tiêu đề; 700 để nhấn; 500 cho chữ trên nút phụ.

## Layout

Bố cục giữ như Javis cũ (câu 41): thanh bên trái rộng 176px, thu lại còn 60px; thanh trên cao 52px có ở mọi trang; phần còn lại là trang đang mở. Trên thanh bên, mục Trò chuyện đứng riêng trên cùng, rồi bốn nhóm gập, nhóm Hệ thống ghim xuống đáy. Danh sách trang của Javis ở `web/trang-cu.md`.

- **Thanh bên** (25/12/2026): Làm việc (Việc, Của tôi, Chuyên gia, Team, Khách), Bộ não (Wiki, Tệp, Trí nhớ, Chia sẻ), Năng lực (Kỹ năng, Ứng dụng, Code), Hệ thống (Model, chi phí; Máy này, Cài đặt, Tài khoản). Mỗi lúc một nhóm mở và được nhớ. Nhóm gập có trang đang mở thì tên nhóm màu `accent-ink`, có thứ mới thì mang số. Trang phụ là thẻ trong trang mẹ.
- **Thanh trên**: trái là ô đổi bộ não, giữa là việc nền đang có, phải là nút (i), chuông, tông, tên người, đăng xuất. Không ghi tên trang; riêng điện thoại thì có vì thanh bên nằm khuất.
- **Đầu trang**: hàng thẻ (nếu có) rồi tới nội dung. Nút (i) đứng một chỗ cho mọi trang: trên thanh trên, cạnh chuông; rê, bấm hay dùng phím đều mở.
- **Trang danh sách**: khung chung `khungDs`: cột lọc 230px bên trái (hình, nhãn, số đếm, gập được, dính khi cuộn), bên phải một hàng gồm ô tìm và nút chính, rồi danh sách. Từ 860px trở xuống cột lọc thành một hàng viên vuốt ngang. Trang mẫu là Ứng dụng. Nút chính tô cam đứng ngoài cùng bên phải, nút phụ ở điện thoại chỉ còn hình, cách làm ít dùng nằm trong nút ba chấm. Dòng đầu cột lọc luôn là Tất cả; thứ đã xoá, thùng rác, chỗ cần xem cũng là một dòng ở cột này. Dòng có số 0 tự ẩn, cột chỉ còn Tất cả thì ẩn cả cột; dòng đang chọn nằm trong địa chỉ. Mỗi thẻ trong danh sách bày một nút hay dùng, phần còn lại vào nút ba chấm, việc khó lấy lại thì chữ đỏ. Gõ vào ô tìm là tìm trong mọi thứ. Trang không có gì để lọc thì bỏ cột, giữ hàng đầu (Code).
- **Bề rộng cột**: 1080px, màn từ 1600px thì 1360px. Mọi trang chung một bề rộng.
- **Trang trống**: một dòng nói rõ còn trống và một nút hay một câu mẫu (`conTrong`). Các bước hướng dẫn nằm sau nút (i).
- **Màn chào Trò chuyện, "Bàn sáng nay"** (25/12/2026): từ trên xuống là lời chào theo buổi 34px (điện thoại 28px), một dòng kể việc thật Zero đã làm lúc người ta vắng, ô soạn (rộng tối đa 760px), một hàng tối đa bốn viên, rồi tối đa ba thẻ sống: Cần bấm, Khách đang đợi, Hôm nay. Mỗi thẻ một con số dẫn đầu và nhiều nhất ba dòng cao bằng nhau nên các dòng thẳng hàng qua cả ba thẻ. Bấm xong được ngay trên dòng. Thẻ không có gì thì không hiện; cả ba trống thì chỉ còn một câu. Ô soạn đứng một chỗ từ khung hình đầu, thứ về muộn chỉ điền vào chỗ sẵn. Đang gõ thì ba thẻ mờ lùi lại. Ánh sáng nền dời theo buổi. Gửi câu đầu thì ô soạn về đáy.

Điện thoại ngang máy tính (câu 13): mốc chính là 860px (CSS cũ dùng 20 lần), từ đó trở xuống thanh bên rút về 0 và thành ngăn kéo; mốc 600px (13 lần) cho màn hẹp. CSS cũ còn dùng lẻ các mốc 900px, 760px, 700px, 640px, 480px cho từng trang; mỗi trang làm gì ở mỗi mốc thì lát dựng màn đọc trong CSS cũ của trang đó. Chữ thân trang giữ 16px ở mọi cỡ màn. Nút và ô nhập đứng cạnh nhau cùng cao 40px (`--ctl-h`), đủ lớn cho ngón tay.

Khoảng cách theo bậc 2px, dày: 6px, 8px, 10px là ba khoảng dùng nhiều nhất giữa các phần tử; đệm trong thẻ kính 18px, đầu hộp thoại 14px 16px; cặp đệm hay gặp nhất là 10px 12px và 8px 10px. Hộp thoại rộng 560px, không quá 90% bề ngang màn và 80% bề cao.

## Elevation & Depth

Có chiều sâu, kiểu kính: mặt nổi là nền mờ nửa trong, có viền mảnh, và mờ phần phía sau (thanh bên mờ 18px, thẻ mờ 8px, màn che sau hộp thoại mờ 6px).

**Shadow Vocabulary**
- `--shadow-1` (`0 4px 14px rgba(0, 0, 0, 0.28)`): độ cao thấp nhất, ví dụ thực đơn nhỏ nổi trên trang.
- `--shadow-2` (`0 8px 30px rgba(0, 0, 0, 0.45)`): độ cao giữa, nằm trong bóng của thẻ kính.
- `--shadow-3` (`0 24px 70px rgba(0, 0, 0, 0.62)`): hộp thoại.
- `--glow`: viền mảnh 1px cộng `--shadow-2`, bóng mặc định của thẻ kính.
- `--accent-ring`: quầng cam quanh thứ đang chọn; ở tông sáng nó thành viền vòng 3px.

**Luật Đổi Chất Liệu Theo Tông.** Ở tông sáng, không bê nguyên kính tối, bóng đen, quầng sáng sang: dùng các biến cùng tên, giá trị của tông sáng đã đổi chúng thành tô sẫm nhẹ, bóng nâu nhạt và viền vòng.

## Shapes

Góc bo vừa phải, tăng theo cỡ phần tử: 8px cho nút (cũng là góc bo dùng nhiều nhất), 10px cho nút trong thẻ, 14px cho hộp thoại, 16px cho thẻ kính; 999px cho phần tử dạng viên; hình tròn cho chấm và ảnh tròn. Các bậc 6px và 12px có dùng cho phần tử nhỏ và thẻ nhỏ. CSS cũ còn lẻ các góc 7px, 9px (mục thanh bên); màn mới dùng bậc trong `web/mau.css`. Viền đặc 1px màu `border` cho hộp thoại và bảng; viền mảnh `--hairline` cho mặt kính; nút phụ dùng `--btn-line` để viền nhìn thấy được.

## Components

### Buttons
Nút cao ít nhất 40px khi đứng cạnh ô nhập, chữ 16px, bo 8px.
- **Nút chính** (`.s-btn` cũ): tô tím đặc, chữ trắng, đệm 7px 16px, đậm 600. Rê chuột: mờ còn 0,88. Tắt: mờ 0,5.
- **Nút phụ** (`.s-btn-ghost` cũ): nền `--btn-fill`, viền `--btn-line`, chữ `text`, đệm 7px 14px, đậm 500. Rê chuột: nền `--btn-fill-hover`, viền tím.
- **Nút xác nhận** (`.fm-use`, `.s-btn.run` cũ): tô cam đặc, chữ `on-accent`, đệm 9px 18px, chữ 15px đậm 600. Dùng cho việc chính của một hộp thoại (Đăng nhập, Chạy).
- **Nút trong thẻ** (`.gcard-btn` cũ): như nút phụ nhưng bo 10px, rộng hết thẻ; rê chuột thì tô cam đặc. Biến thể nguy hiểm: chữ đỏ, viền `--danger-line`, rê chuột nền `--danger-wash`.

### Cards
- **Thẻ kính** (`.gcard` cũ): nền `--glass`, viền mảnh, bo 16px, đệm 18px, bóng `--glow`, mờ phía sau 8px. Rê chuột: nhấc lên 2px, viền cam nhạt. Thẻ đang dùng: viền cam.

### Inputs
- Ô nhập, ô chọn: nền `--field-bg`, cao bằng nút đứng cạnh (40px, `--ctl-h`), chữ 16px; ô chìm dùng `--sunken`. Ô mật khẩu có nút con mắt. Lát 1.12 chưa đọc luật viền và trạng thái đang gõ của ô nhập trong CSS cũ: lát dựng màn đầu tiên có ô nhập đọc rồi báo điều phối bổ sung vào đây.

### Navigation
- **Thanh bên**: nền `--rail-bg` mờ 18px, viền phải mảnh. Tên nhóm và mục: biểu tượng 19px và nhãn, chữ `text2`, bo 8px, đệm 7px 8px 7px 16px, mục trong nhóm lùi vào 20px; rê chuột nền `--surface-2`; đang chọn thì chữ cam trên nền `--accent-wash-2`, kèm một vạch cam 3px phát sáng ở mép trái. Chấm tròn báo có tin chưa đọc. Thu, mở trong 0,28 giây.

### Dialog
- Màn che `--scrim` mờ 6px; hộp rộng 560px, nền `bg2`, viền `border`, bo 14px, bóng `--shadow-3`. Đầu hộp: đệm 14px 16px, chữ 16px đậm 600, kẻ dưới. Nút xác nhận cam ở cuối. Riêng màn đăng nhập là cổng: nền đặc `bg`, không cho thấy trang phía sau.

### Tables
- Bảng trong tin nhắn và tài liệu: viền 1px `border` quanh từng ô, đệm 4px 8px, chữ 14px, đầu bảng nền `bg3`; bảng rộng thì cuộn ngang trong khung của nó. Bảng danh sách: chỉ kẻ dưới từng dòng, đệm 6px 10px, chữ 16px.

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
- **Don't** chọn màu mới, họ chữ mới hay vẽ lại bố cục; chỗ rối muốn sửa thì nêu cho điều phối hỏi anh (câu 41).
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
