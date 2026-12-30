---
name: Zero
description: Trợ lý AI riêng chạy trên máy của anh; một tờ giấy ấm, yên, có một gia đình trứng sống trong đó.
colors:
  nen: "#FAF9F5"
  nen-ben: "#F5F4ED"
  mat: "#FFFFFF"
  mat-re: "#F0EEE6"
  mat-chon: "#E8E6DC"
  chu: "#141413"
  chu-than: "#3D3D3A"
  chu-phu: "#5E5D59"
  chu-mo: "#686760"
  nhan: "#D97757"
  nhan-chu: "#A34A26"
  nut: "#B5552F"
  nut-re: "#9C4522"
  tren-nut: "#FFFFFF"
  vong: "#C6613F"
  do: "#B53333"
  vang: "#7A5518"
  la: "#356A43"
  lien-ket: "#2F608B"
  code-bg: "#F0EEE6"
  nen-dark: "#262624"
  nen-ben-dark: "#1F1E1D"
  mat-dark: "#30302E"
  mat-re-dark: "#3A3A37"
  mat-chon-dark: "#454540"
  chu-dark: "#FAF9F5"
  chu-than-dark: "#E5E3DA"
  chu-phu-dark: "#C2C0B6"
  chu-mo-dark: "#B5B3AA"
  nhan-chu-dark: "#EE9F82"
  do-dark: "#F5A19B"
  vang-dark: "#E6BC72"
  la-dark: "#9CCBA8"
  lien-ket-dark: "#A3C4E0"
  code-bg-dark: "#1F1E1D"
typography:
  display:
    fontFamily: "'Source Serif 4', 'Sitka Text', Cambria, serif"
    fontSize: "40px"
    fontWeight: 400
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "'Source Serif 4', 'Sitka Text', Cambria, serif"
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  title:
    fontFamily: "'Source Serif 4', 'Sitka Text', Cambria, serif"
    fontSize: "20px"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  reading:
    fontFamily: "'Source Serif 4', 'Sitka Text', Cambria, serif"
    fontSize: "16.5px"
    fontWeight: 400
    lineHeight: 1.65
  body:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1.25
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
  16: "16px"
  20: "20px"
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
    backgroundColor: "{colors.nut}"
    textColor: "{colors.tren-nut}"
    rounded: "{rounded.10}"
    height: "36px"
    padding: "6px 16px"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.chu}"
    rounded: "{rounded.10}"
    height: "36px"
    padding: "6px 14px"
  chip:
    backgroundColor: "{colors.mat-re}"
    textColor: "{colors.chu-phu}"
    rounded: "{rounded.vien}"
    height: "32px"
  chip-active:
    backgroundColor: "{colors.chu}"
    textColor: "{colors.nen}"
    rounded: "{rounded.vien}"
  card:
    backgroundColor: "{colors.mat}"
    textColor: "{colors.chu}"
    rounded: "{rounded.12}"
    padding: "18px"
  dialog:
    backgroundColor: "{colors.mat}"
    rounded: "{rounded.16}"
    width: "560px"
  rail-item-active:
    backgroundColor: "{colors.mat-chon}"
    textColor: "{colors.chu}"
    rounded: "{rounded.8}"
---

# Design System: Zero

Ngày 25/12/2026 anh Tâm nói: "Tôi muốn giao diện giống claude hơn là javis." Từ đó hệ nhìn thôi kế thừa giao diện Javis cũ (câu 41) và theo cảm giác của ứng dụng Claude: nền giấy ấm, gần như phẳng, chữ có chân, một thanh bên có luôn các cuộc gần đây, ô soạn là trung tâm. Chỉ lấy cảm giác và cách bố trí; tên, hình, phông, lời của họ thì không. Bảng biến dùng được ngay nằm ở `web/mau.css`; phần đầu trang phía trên và tệp đó phải khớp nhau, có bài kiểm so.

## Overview

**Creative North Star: "Tờ giấy ấm có một quả trứng sống trong đó"**

Mở ra là một mặt giấy yên: nhiều khoảng thở, ít đường kẻ, một việc chính mỗi màn. Chữ có chân cho những gì Zero nói và tên của trang; chữ không chân cho mọi thứ để bấm. Màu duy nhất là cam đất nung, dành cho việc cần bấm. Phần sống là gia đình trứng và những thứ Zero đang làm thật.

Tông sáng ("giấy") là tông mẫu, thiết kế làm ở đó trước. Tông tối là "than ấm", cùng ngả vàng, không ngả xanh hay tím. Người mới theo tông của máy.

**Key Characteristics:**
- Trung tính nào cũng ngả ấm. Không tím, không ánh sáng nền, không kính mờ, không viền phát sáng.
- Mặt nổi tách khỏi nền bằng khác màu mặt và một đường kẻ mảnh, không bằng bóng.
- Tên trang, tiêu đề, câu trả lời của Zero: chữ có chân. Nút, nhãn, bảng số, câu của người: chữ không chân.
- Không có thanh trên trên máy tính. Mọi thứ của khung nằm ở thanh bên.
- Khi chưa biết làm sao: chọn cách yên hơn, ít nét hơn.

## Colors

Mọi màu đổi theo tông đều đi qua biến. Tên ngắn, tiếng Việt, theo vai chứ không theo màu.

### Mặt
- **`nen`** trang, **`nen-ben`** thanh bên, **`mat`** mặt nổi (thẻ, ô soạn, hộp thoại, thực đơn, ô nhập).
- **`mat-re`** khi rê, viên lọc, bong bóng câu của người. **`mat-chon`** đang chọn, đang nhấn.

### Chữ
- **`chu`** chữ chính và tiêu đề. **`chu-than`** thân câu trả lời và mục thanh bên. **`chu-phu`** dòng phụ. **`chu-mo`** giờ, gợi ý, số đếm. Cả bốn đủ 4,5:1 trên cả năm mặt (đo).

### Cam đất nung
- **`nhan`** tô hình: chấm, lòng đỏ, cột biểu đồ. Không mang chữ.
- **`nhan-chu`** cam dùng cho chữ. **`nut`** nền nút chính với chữ trắng (4,88:1), rê thì **`nut-re`**.
- Người dùng đổi được màu nhấn (sáu màu): bốn biến trên đổi theo, nên đừng gõ thẳng mã cam.

### Trạng thái và đường kẻ
- Chữ trong huy hiệu dùng **`--huy-do`**, **`--huy-vang`**, **`--huy-la`**, **`--huy-cam`**: tông tối cần sáng hơn một nấc vì nằm trên nền nhạt cùng màu.
- **`do`**, **`vang`**, **`la`**: lỗi hay nguy hiểm, cần để ý, xong. Mỗi màu kèm nền nhạt (`--do-nhat`) và viền (`--do-ke`). Chỉ dùng khi có nghĩa.
- **`--ke`** đường kẻ mảnh, **`--ke-nut`** viền nút phụ, **`--ke-dam`** viền ô nhập (đủ 3:1), **`vong`** vòng nhìn bàn phím.

### Named Rules
**Luật Một Nguồn Màu.** Màu nào đổi theo tông thì lấy từ biến trong `web/mau.css`. Gõ thẳng mã màu trong trang là một tông vỡ ở chỗ đó.

**Luật Cam Là Để Bấm.** Thứ đang chọn, đang xem thì dùng xám ấm hay mực đặc. Cam đặc chỉ ở nút chính, mỗi màn một nút, và nút Cuộc mới.

**Luật Mực Khác Nền Tô.** Chữ cam dùng `nhan-chu`, nút tô đặc dùng `nut` và `tren-nut`.

## Typography

**Chữ có chân:** Source Serif 4 (Adobe, giấy phép OFL, tệp ở `web/chu/`), dự phòng Sitka Text rồi Cambria, biến `--font-chu-chan`. **Không thêm Georgia, Charter, Iowan vào chuỗi:** các phông đó có trên máy mà thiếu dấu tiếng Việt nên chữ vỡ dấu.
**Chữ không chân:** Be Vietnam Pro, dự phòng Segoe UI. **Mã:** SF Mono, Fira Code, Consolas.

Biến là `--fs-<số>`, tự nhân theo cỡ chữ người dùng chọn.
- **Display** (có chân 400, 40px, điện thoại 28px): lời chào.
- **Headline** (có chân 500, 28px): tên trang, con số dẫn đầu (`.so-lon`).
- **Title** (có chân 500, 20px): tên nhóm, tên thẻ đứng một mình, tiêu đề hộp thoại.
- **Reading** (có chân 400, 16,5px, dòng 1,65, màu `chu-than`, `--fs-doc`): thân câu trả lời của Zero.
- **Body** (không chân 400, 16px): chữ thân trang. Tên từng dòng, từng thẻ trong danh sách: 16px đậm 600.
- **Label** (không chân, 14px): nút, thanh bên, viên, nhãn, dòng phụ.
- **Meta** (không chân, 12px): số đếm, huy hiệu, nhãn "Gần đây". Không xuống dưới bậc này.

Chữ có chân không đậm quá 500 ở tiêu đề. Số luôn đứng thẳng hàng (`lining-nums`), số trong bảng thêm đều cột. Trang đợi phông về rồi mới vẽ (tối đa 0,8 giây) nên không xô chữ.

## Layout

**Thanh bên** rộng 288px (kéo được 240 tới 360, thu còn 52px chỉ hình), từ trên xuống:
1. Logo rồi chữ Zero, nút thu. Logo là quả trứng cũng là số 0, đường nứt lúc nở là chữ Z: `web/bieu-tuong.svg`, mọi cỡ vẽ lại bằng `dung/ve_logo.py`. Đứng một mình trên nền trong suốt, không khung, không viền; chỉ ảnh cho iPhone và Android mới phủ màu kín ô vuông. Mặt trứng có mắt miệng là linh vật, không phải logo.
   Ngay dưới là **chỗ đổi trợ lý** (`doi-tro-ly.js`): hình, tên, ai dùng, tổng việc đang chờ ở trợ lý khác. Một trợ lý thì chỉ có hình và tên. Bấm mở danh sách, mỗi dòng một trợ lý kèm số việc đang chờ mình, cuối là Tạo trợ lý. Trợ lý trả lời khách mang nhãn "Trả lời khách" ở đây và trên ô soạn.
2. **Cuộc mới** (dòng cam duy nhất; ở trợ lý khách là "Dặn trợ lý này"), rồi Tìm (Ctrl K).
3. Các trang, theo loại trợ lý (`HANG` ở `cho-dung.js`). Trong nhà: Trò chuyện, Việc, Tài liệu, Đã gửi. Trả lời khách: Khách, Đơn, Tài liệu, Đã gửi. Trang còn lại nằm trong Cài đặt, hay tìm tới thì tự lên thanh bên.
4. **Dự án**: một dòng gập kèm số, mặc định gập, nhớ trạng thái; dấu cộng hiện khi rê.
5. **Gần đây**: chỉ tên, cuộc ghim đứng đầu với hình ghim nhỏ, rồi Xem tất cả. Có mặt ở mọi trang. Mục 3 tới 5 cuộn chung một dòng. Lúc mọi nhóm đều gập phải thấy trọn ít nhất 8 cuộc ở 1536x776, 9 ở 1280x800, 7 ở 1366x768, 5 ở 1280x600 (có bài kiểm): thêm gì vào thanh bên thì phải bớt thứ khác. Cửa sổ thấp dưới 700px thì dòng khít lại còn 28px.
6. Đáy, đứng yên: thẻ người dùng, chuông (có tin chưa đọc thì một chấm 8px ở góc hình, con số nằm trong lời rê và trong bảng). Bấm thẻ mở thực đơn: Đổi linh vật, Cài đặt, tông màu, Đăng xuất.

Con số "cần anh" là số cam ở mục Việc (bấm là tới đúng danh sách đó) và trên Bàn sáng nay. Lời báo nổi đứng giữa đáy phần trang, một dòng; trang có ô soạn ở đáy thì ngay trên ô soạn.

**Phần trang** (`dungKhung` ở `chinh.js`): tên trang, nút (i), nút chính bên phải; hàng thẻ con gạch chân mảnh; rồi nội dung. Tất cả chung một cột giữa trang: 56rem cho danh sách (`--cot-ds`), 46rem cho Trò chuyện (`--cot-doc`), rộng hơn cho Khách, Của tôi, Tệp. Mở riêng một mục (`.trang-con`): đường về danh sách, rồi tên mục 28px có chân đứng thẳng trên giấy, các phần sau ngăn bằng đường kẻ; thẻ chỉ còn cho danh sách nằm trong một phần. Thứ người ta mở ra để đọc đứng ngay dưới tên; phần phụ (đo đạc, tệp kèm, bản trước) là các dòng gập ở cuối (`.kn-gap`), tên bên trái, tình trạng bên phải. Đồ thị, Văn phòng, hộp thư, phiên code ăn hết phần dưới đầu trang. Trang Khách ở màn dưới 1440px tự thu thanh bên cho đủ ba cột.

**Trang danh sách** (`khungDs` ở `dom.js`): ô tìm hết bề rộng, một hàng viên lọc, rồi danh sách. Bày tối đa năm viên, luôn có Tất cả và viên đang chọn, phần còn lại vào viên Thêm; điện thoại thì cả hàng vuốt ngang. Viên có số 0 tự ẩn, viên đang chọn nằm trong địa chỉ. Danh sách là các dòng ngăn bằng đường kẻ mảnh, hoặc thẻ trắng viền mảnh; không lồng thẻ trong thẻ. Mỗi dòng bày một nút hay dùng, còn lại vào nút ba chấm. Danh sách dài mà chia nhóm (Kỹ năng): tên nhóm đứng ở lề trái như mục lục, mỗi mục một dòng gồm tên, một câu, công tắc nhỏ; đường kẻ chỉ có giữa hai nhóm; cái đang tắt gom xuống cuối.

**Trang trống**: mặt trứng 64px, một câu, một nút, đứng giữa cột (`conTrong`). Lọc không ra gì thì một dòng chữ.

**Màn chào**: lời chào có chân cạnh mặt trứng, ô soạn 46rem, hàng gợi ý, rồi Bàn sáng nay (Cần bấm, Khách đang đợi, Hôm nay, mỗi phần một con số dẫn đầu, nhiều nhất ba dòng bấm được ngay, còn nữa thì một dòng mờ "và 5 việc nữa"; hai mép ngoài thẳng với ô soạn). Thứ về muộn chỉ điền vào chỗ sẵn. Điện thoại: lời chào, gợi ý và Bàn cuộn chung, ô soạn đứng ở đáy.

**Trò chuyện**: câu của người có bong bóng `mat-re`; câu của Zero nằm thẳng trên trang, chữ có chân. Gửi xong thì câu hỏi lên đầu màn và màn đứng yên.

**Nút lùi** (`web/js/nac.js`): hộp thoại, Ctrl K, ngăn kéo, ngăn xem tệp, và mọi bảng chọn trên điện thoại đều đóng bằng nút lùi, trang phía sau đứng yên. Thứ gì mới phủ lên trang thì mở qua `hop`, `moHop` hay `lopMo`.

**Điện thoại** (từ 860px xuống, ngang hàng máy tính, câu 13): thanh bên thành ngăn kéo, vuốt trái là đóng, các trang xếp hai cột cho danh sách cuộc có chỗ. Thanh trên 52px chỉ có nút mở ngăn kéo, tên trang hay tên cuộc, nút Cuộc mới. Vùng chạm 44px.

**Nhịp**: 14px giữa hai thứ cùng nhóm, 32px giữa hai nhóm. Nút và ô nhập đứng cạnh nhau cùng cao 36px (`--ctl-h`), điện thoại 44px.

## Elevation & Depth

Gần như phẳng. Thẻ chỉ có viền mảnh (`--the-bong`), không bóng. Bóng `--bong-noi` (rất nhẹ: 4px xuống, 20px loang, 4% đen ở tông sáng) chỉ cho thứ thật sự nằm trên trang: ô soạn, hộp thoại, thực đơn, lời báo. Không dùng `backdrop-filter`. Màn che sau hộp thoại chỉ tối nhẹ, không nhoè.

## Motion

Thứ gì cũng có mặt ngay, chỉ mờ vào rất ngắn, đi quãng rất ngắn, và mỗi lúc chỉ một thứ động. Chỉ chuyển `transform` và `opacity`. Biến ở `web/mau.css`, không trang nào tự đặt số riêng.

| Biến | Giá trị | Dùng cho |
|---|---|---|
| `--ease-out` | `cubic-bezier(0.23, 1, 0.32, 1)` | hiện ra, mất đi, đáp lại tay người |
| `--ease-in-out` | `cubic-bezier(0.77, 0, 0.175, 1)` | thứ đang có trên màn dời chỗ hay co lại |
| `--ease-drawer` | `cubic-bezier(0.32, 0.72, 0, 1)` | ngăn kéo, thanh bên, ô soạn, ngăn xem tệp |
| `--t-ra` | 80ms | thực đơn, bảng nhỏ đi ra |
| `--t-nhan`, `--t-nho` | 120ms | nhấn, rê; thực đơn đi vào; hộp thoại, lời báo đi ra |
| `--t-vua` | 180ms | hộp thoại, lời báo, dòng mới đi vào |
| `--t-lon` | 280ms | ngăn kéo, ô soạn, ngăn xem tệp (thanh bên 220ms) |

- **Vào** từ `opacity 0`, `scale 0.98`; thực đơn nở từ đúng nút vừa bấm. **Ra** cùng đường, nhanh hơn.
- **Nhấn**: nút co 0,97; dòng, viên, mục thì sẫm nền ngay, không co; công tắc thì nút tròn dài ra 3px.
- **Lời báo**: chỉ lời mới nhất hiện đủ, lời trước ló mép phía sau, rê vào thì xoè ra. Quá ba lời thì lời có nút Hoàn tác và lời lỗi được giữ sau cùng. Việc gì đã đổi ngay trên màn thì không cần báo. Nhiều khách cùng đợi gom thành một lời.
- **Không chuyển động**: Ctrl K, đổi trang, phím tắt, gõ chữ.
- Hiện, tắt dùng transition với `@starting-style`; keyframes chỉ cho thứ lặp. Linh vật và thứ kéo thả theo lò xo ở `linh-vat/lo-xo.js`.
- Máy bật Giảm chuyển động thì mọi thứ hiện ngay.

## Shapes

8px cho dòng, 10px cho nút, ô nhập và khối mã, 12px cho thẻ, thực đơn, 16px cho hộp thoại và bong bóng, 20px cho ô soạn, tròn hẳn cho viên và chấm. Đường kẻ 1px. Hình là nét Lucide 18px, dày 1,75 ở thanh bên.

## Components

### Buttons
Cao 36px, chữ 14px đậm 500, bo 10px.
- **Nút chính** (`.nut-xac-nhan`): nền `nut`, chữ trắng, rê thì `nut-re`. Mỗi màn một nút.
- **Nút phụ** (`.nut`): nền trong, viền `--ke-nut`, rê thì `mat-re`. **Nguy hiểm** (`.nut-nguy`): chữ và viền đỏ.
- **Nút ba** (`.nut-chu`, `.nut-hinh`): chỉ chữ hay chỉ hình, rê thì `mat-re`.

### Inputs
- Nền `mat`, viền `--ke-dam`, bo 10px, chữ 16px. Đang gõ thì vòng 2px `vong`; sai thì viền đỏ và một câu ngay dưới ô.
- Viên lọc: nền `mat-re`; đang xem thì mực đặc (`chu` trên `nen`). Bộ chọn hai ba nấc (`.chon-tong`): nấc đang chọn nổi `mat`.
- Công tắc bật thì nền `nut`.

### Cards
- **Thẻ** (`.the-kinh`): nền `mat`, bo 12px, đệm 18px, viền mảnh. Bấm được thì rê viền đậm hơn, không nhấc lên. Đang tắt thì chữ mờ, vẫn đọc được.
- **Ô số** (`web/js/o-so.js`): nhãn 14px, con số có chân 28px, dòng so kỳ trước ("Thêm 19 so với 7 ngày trước"). Các ô là cột chữ ngăn bằng đường kẻ dọc như Bàn sáng nay, không nền; khối số dẫn đầu của trang số đứng thẳng trên giấy (`.tren-giay`), năm ô thì một hàng. Trang số mở đầu bằng một câu kết luận.
- **Logo ứng dụng** (`hinhUngDung(ud, cỡ)` ở `web/js/hinh-ung-dung.js`, dùng cho mọi chỗ vẽ ứng dụng): logo chính thức của hãng, đặt giữa ô bo góc, nền ô trắng (`--nen-logo`) ở cả hai tông với viền mảnh. Logo màu nhạt thì màu của hãng làm nền. Không tự vẽ, không đổi hình dạng. Chưa có logo chính thức thì chữ cái đầu trên nền nhạt. Cỡ 40px ở thẻ, 20px ở Ctrl K, 16px ở bước công cụ; ô giữ chỗ từ đầu.

### Navigation
- Mục thanh bên: cao 32px (điện thoại 44px), hình 18px, chữ 14px. Rê `mat-re`, đang ở `mat-chon` với chữ chính. Số chưa xem là viên xám, riêng việc cần người bấm thì số cam; không tô cam cả dòng. Thu gọn thì chỉ một chấm ở góc hình.

### Dialog
- Nền `mat`, bo 16px, đệm 24px, tiêu đề có chân 20px, không đường kẻ dưới đầu hộp. Màn đăng nhập là cổng: quả trứng đứng trên mép hộp, tới ô mật khẩu thì nhắm mắt.

### Tables
- Chỉ kẻ ngang mảnh, không kẻ dọc, đầu bảng chữ phụ đậm 500 không nền. Số canh phải, không chân, đều cột.

### Gia đình trứng (thành phần riêng, nét nhận ra Zero)
- Logo là quả trứng gốc còn khép. Zero của mỗi người là quả trứng đó đã nở: một bạn có loài (đủ 12 con giáp), màu, đồ đeo (nhiều thứ một lúc, một chiếc mũ), món ở cạnh (hai bên), hoa văn vỏ và tính nết riêng, vỏ in chữ Z. Chuyên gia tự mang đồ nghề theo tên của mình. Mỗi chuyên gia cũng là một bạn, không ai trùng ai. Ở đâu có tên người đó thì ở đó có mặt người đó: `matTrung(c, { co, tam })` ở `web/js/linh-vat/mat.js`. Bảy nét mặt: rảnh, nghĩ, làm, cần bấm, xong, lỗi, khuya. Hình tạc 3D rồi kết xuất sẵn ở `web/anh/nv` bằng `dung/tac_nhan_vat.py`; dưới 44px thì cắt sát mặt.
- Cỡ: 20px đầu câu trả lời, 22px trong dòng chữ, 30px ở thẻ người dùng, 32px ở danh sách, 48px ở thẻ, 72px ở hồ sơ, 96px ở màn đăng nhập.
- Người mới mở Zero lần đầu thì thấy logo nứt theo chữ Z và nở ra bạn của mình (`linh-vat/no.js`). Đổi bằng một câu nói, hay ở Cài đặt. Người có ảnh thì ảnh nằm ở chỗ khuôn mặt.
- Nét mặt theo việc thật (bảy tâm trạng `TAM`): đang làm thì cúi mày và khẽ lắc, xong thì cười, hỏng thì mếu, khuya thì lim dim. Đổi nét mặt thì nhún một cái. Rảnh thì đứng yên, không cử động cho vui mắt.
- Không nét nào chúc lông mày vào giữa (đọc ra cau có). Dưới 40px thì bỏ lông mày. Quả trứng cạnh lời chào chỉ bình thản hay lim dim, dù có bao nhiêu việc đợi bấm.

### Đồ thị tri thức (thành phần riêng)
- Khoang não kiểu galaxy (câu 79, câu 135) giữ hình và chuyển động, pha lại màu cho hợp giấy và than ấm: nền `--brain-bg`, mép `--brain-vignette`, nhãn `--brain-ink`, vùng nóng `--brain-ink-hot`, bảng nổi `--brain-glass`. Văn phòng 3D cũng vậy: tường, sàn nâu gỗ, đèn vàng.
- Thư mục từ năm ghi chú có tên chữ có chân 20px giữa cụm, chìm sau tên ghi chú. Thấy trọn đồ thị thì đậm 60%, thu nhỏ thì rõ lên, phóng gấp đôi thì tắt hẳn. Tên cụm đang hiện thì chỉ còn chừng sáu tên ghi chú.

### Điện thoại của khách (thành phần riêng)
- Bước Thử của Tạo chatbot, màn từ 1100px: cuộc thử nằm trong khung điện thoại cao tối đa 560px, bày đúng điều khách thấy ở kênh đã chọn. Màu của từng kênh ở `[data-kenh]` trong `web/mau.css`, giữ nguyên ở hai tông vì là màu của hãng. Nguồn câu trả lời và chỗ dạy nằm ngoài điện thoại, cạnh câu thử.

## Do's and Don'ts

### Do:
- **Do** lấy mọi màu, cỡ chữ, khoảng cách, góc bo từ biến trong `web/mau.css`, tên mới (`--chu`, `--mat`); tên cũ (`--text`, `--glass`) chỉ còn để trang cũ chạy.
- **Do** làm tông sáng trước, rồi thử tông tối, ở 390px và 1280px.
- **Do** dùng cam đặc cho đúng một việc chính trên mỗi màn.
- **Do** để một con số ở một chỗ. Trang đã bày thì chỗ khác thôi nhắc.
- **Do** để lời báo tránh nội dung đang đọc.

### Don't:
- **Don't** thêm màu, họ chữ, bậc chữ ngoài thang; không tím, kính mờ, ánh sáng nền, viền phát sáng, vệt sáng qua chữ.
- **Don't** đặt thẻ trong thẻ, hay đóng khung thứ chỉ cần một đường kẻ.
- **Don't** đặt đường cong hay thời lượng riêng trong một trang; lấy ở mục Motion.
- **Don't** làm mờ cả khối bằng `opacity` để nói "đang tắt"; đổi màu chữ và nền.
- **Don't** gõ thẳng mã màu trong trang, mảnh hay thuộc tính style.
- **Don't** dùng tên, logo, hình, phông, lời của Claude hay Anthropic trên giao diện.
- **Don't** thêm ngoại lệ cho bộ quét bằng lời miễn viết trong tệp, bỏ cả luật hay bỏ cả tệp.

### Phần người dùng tự chọn
Bộ màu, cỡ chữ ở trên là mặc định. Người dùng đổi được sáu màu nhấn (cam, hồng, xanh lá, xanh biển, vàng nắng, mực), bốn cỡ chữ, tên và logo; tất cả qua biến ở `web/mau.css` (`data-mau`, `data-co` trên thẻ html). Vì vậy:
- **Do** viết màu nhấn bằng `--nhan`, `--nhan-chu`, `--nut`, cỡ chữ bằng `--fs-*`. Gõ `16px` hay mã cam trong trang là chỗ đó không đổi theo.
- **Do** thử màn mới ở cỡ Rất lớn (hệ số 1,25) và một màu nhấn khác cam.
- Linh vật đứng suốt ở lề trang, cách mép màn 16px và không che nội dung; trong văn phòng 3D mỗi người là một tấm hình đứng ở bàn của mình. Nhân vật là gốc của Zero, không mượn nhân vật của hãng nào.

### Ba điều giữ
Ba điều anh dặn giữ. Phần tử nào thuộc ba điều này mà bộ quét giao diện kêu thì KHÔNG sửa cho hết kêu; nó thành ngoại lệ hẹp nhất có thể, thêm bằng `impeccable hooks ignore-value`, lý do viết đúng khuôn `Chủ quyết (câu N): <vì sao>`. Mọi chỗ khác bộ quét kêu thì sửa.

1. **Đủ các trang** trong `web/trang-cu.md` (câu 41), trong dáng giấy ấm kiểu Claude (lời anh ngày 25/12/2026).
2. **Điện thoại ngang máy tính** (câu 13): mọi màn dùng được ở màn hẹp, mốc 860px và 600px.
3. **Đồ thị tri thức kiểu galaxy có hiệu ứng, và các món nhỏ** (câu 79, câu 135): khoang não phát sáng, chuyển động của đồ thị; gợi ý tin kế tiếp, thả cảm xúc, âm thanh giao diện, chuỗi ngày, ngày sạch, huy hiệu, lời chúc.
