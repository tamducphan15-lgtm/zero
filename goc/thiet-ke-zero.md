---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Thiết kế Zero

Bản để anh duyệt. Chưa có dòng code sản phẩm nào. Số trong ngoặc là số câu anh đã trả lời ở [[phong-van]]. Kế hoạch làm nằm ở [[ke-hoach-zero]]. Đọc mục 1 tới 4 là đủ để quyết; mục 5 tới 9 để tra. Đã sửa theo câu 82 tới 217 và sáu lượt kiểm độc lập; ba lượt cuối đọc trọn Nguyên lý, trả lời từng mục ở [[kiem-nguyen-ly-tra-loi]]. Lược đồ dữ liệu và nền kỹ thuật: [[goc-ky-thuat]]. Ngày 15/12/2026 sửa theo Thử sống 0.1, 0.6 và 0.7: bản sửa thiết kế số 1 (200) và câu 201 tới 207. Cùng ngày sửa theo bộ bài cửa A và lượt kiểm độc lập của nó: bản sửa thiết kế số 2 (212) và câu 208 tới 211; rồi câu 213 tới 217, sau khi anh tự chấm 20 món. Cũng ngày 15/12/2026, câu 219 tới 221: ngăn tài khoản Windows dời về phần cuối, Phần 14 Ngăn riêng, trước khi mở Zero cho bất kỳ ai ngoài anh; tới đó Zero chạy một ngăn, chỉ anh dùng, theo luật tạm ở M2 và mục 7.

## 1. Zero trong 10 dòng

1. Zero là Claude Code của riêng anh, làm được mọi việc anh giao, nhớ anh, chạy cả khi anh không ngồi máy (1, 2).
2. Ai vào cũng có tên, có cấp, và chỉ ở trong bộ não của mình. Các bộ não kín với nhau, chỉ anh hỏi chéo được (3, 4, 11).
3. Vào bằng đường nào (web, Telegram, Zalo, gọi thoại, Claude Code trên máy anh) cũng là cùng một Zero, cùng trí nhớ. Quyền theo người; từ Claude Code thì việc có hậu quả ra thẻ (13, 25, 48, 93, 202).
4. Mọi việc là một loại, nằm ở một trang Việc, chỉ khác cách khởi động: ngay, tới giờ, lặp lại, có sự kiện (23). Việc tự chạy phải đúng năm lần đầu rồi anh mới cho tự chạy hẳn (187).
5. Anh nói rõ làm gì, với ai thì Zero làm luôn. Zero tự nghĩ ra hoặc đọc thấy ở đâu đó thì hỏi (8).
6. Tiền và xoá hẳn luôn có một thẻ bấm. Không ai bấm thì không làm (49, 51, 203). Ngoại lệ duy nhất: khoản nhỏ trong việc theo lịch đã duyệt và đã đúng ba lần (189).
7. Zero chỉ được nói "xong" khi có bằng chứng và một người kiểm khác đã xem (18, 21).
8. Số nào cũng chỉ được ra nguồn. Không có nguồn thì nói không biết (18).
9. Khách nhắn vào thì Zero nói một dòng mình là trợ lý AI, nhắc lại khi khách quay lại sau hơn 24 giờ hay khi bot nhận lại cuộc chat từ nhân viên; rồi trả lời, lên đơn, đặt lịch; gặp việc khó thì gọi người (16, 17, 186, 201).
10. Lỗi hay lời chê thành bài kiểm. Cách sửa chỉ được áp dụng khi đạt bài kiểm và có người bấm (31).

**Cho tới khi xong Phần 14 Ngăn riêng** (219 tới 221): chỉ anh dùng Zero; lệnh máy chỉ trong thư mục việc, ra ngoài là thẻ; MCP tự viết chưa bật; anh vắng thì không chạy lệnh máy; trình duyệt riêng của Zero vẫn xem và tải khi anh vắng. Chặn bằng code, có bài nhanh; chỗ kém kín hơn ghi ở mục 7.

## 2. Một hình: đường đi của mọi yêu cầu

```mermaid
flowchart TD
  A["1. Cửa vào"] --> B["2. Sổ người"]
  B --> C["3. Sổ việc"]
  C --> D["4. Bàn ngữ cảnh"]
  D --> E["5. Model"]
  E -->|muốn làm gì đó| F["6. Cổng công cụ"]
  F --> G{"7. Cửa quyền"}
  G -->|làm| H["8. Bộ não, ứng dụng, máy"]
  G -->|cần người| I["9. Thẻ hỏi"]
  G -->|từ chối, nói lý do| E
  I -->|đã bấm| H
  H -->|kết quả và biên nhận| C
  E -->|nói đã xong| J["10. Bộ kiểm"]
  J -->|chưa đạt, nêu chỗ sai| C
  J -->|đạt| K["11. Trả kết quả"]
  C -.-> L["12. Sổ vết"]
  G -.-> L
  J -.-> L
```

1. **Cửa vào**: web, Telegram, kênh khách, lịch, webhook, AI bên ngoài, Claude Code. Cửa chỉ nhận và chuyển, không tự quyết gì.
2. **Sổ người**: người này là ai, cấp gì, đang ở bộ não nào. Không rõ thì dừng tại đây.
3. **Sổ việc**: ghi việc lại trước khi làm, lưu sau từng bước. Máy tắt thì mở lại làm tiếp.
4. **Bàn ngữ cảnh**: chọn đúng những gì model cần thấy: luật, trí nhớ, tài liệu, việc đang dở, kèm nhãn nguồn.
5. **Model**: Claude làm chính, loại khác dự phòng. Model chỉ đề nghị, không tự chạm được vào thứ gì.
6. **Cổng công cụ**: mọi công cụ đi qua một chỗ. Kiểm tham số, biết công cụ nào chỉ đọc, công cụ nào nguy hiểm.
7. **Cửa quyền**: trả lời một trong ba: làm, hỏi bằng thẻ, từ chối. Lỗi hay treo thì coi như từ chối.
8. **Bộ não, ứng dụng, máy**: chỗ việc thật xảy ra. Làm xong trả biên nhận.
9. **Thẻ hỏi**: hiện đúng việc sắp làm, hậu quả, ai được bấm. Hết giờ thì huỷ.
10. **Bộ kiểm**: so kết quả với tiêu chí đã ghi từ đầu, bằng code trước, bằng một model khác sau. Không có phiếu kiểm đạt thì không có chữ xong.
11. **Trả kết quả**: về đúng chỗ người hỏi, kèm bằng chứng và điều chưa làm được.
12. **Sổ vết**: ghi lại từng bước, để anh xem được vì sao Zero làm vậy.

### Bốn ví dụ

**a. Anh ra lệnh rõ: "Nhắn nhóm Cửa hàng: mai mở cửa 8 giờ"**

```mermaid
sequenceDiagram
  participant A as Anh
  participant Z as Zero
  participant Q as Cửa quyền
  participant N as Zalo
  A->>Z: Nhắn nhóm Cửa hàng: mai mở cửa 8 giờ
  Z->>Q: Gửi tin này tới nhóm này
  Q->>Q: Đúng lời anh, đúng một nhóm, ứng dụng Toàn quyền
  Q->>N: Gửi một lần
  N-->>Z: Biên nhận
  Z-->>A: Đã gửi lúc 20:05, kèm biên nhận
```

Nếu có hai nhóm cùng tên Cửa hàng, hoặc nội dung Zero định gửi khác lời anh, thì Cửa quyền đổi sang hiện thẻ.

**b. Gửi theo lịch: 7 giờ sáng gửi doanh thu cho nhóm**

```mermaid
sequenceDiagram
  participant A as Anh
  participant V as Sổ việc
  participant Q as Cửa quyền
  participant N as Nhóm
  A->>V: Tạo việc, duyệt khuôn
  Note over V: Mẫu có ô trống, cho ai, mấy giờ, khoảng số bình thường
  Note over A,V: Năm lần đầu bấm một cái, rồi Zero hỏi có cho tự chạy
  V->>V: 7 giờ: lấy số, kiểm số với nguồn
  V->>Q: Xin gửi theo khuôn
  alt Đúng khuôn
    Q->>N: Gửi một lần
  else Khác nhóm hoặc số bất thường
    Q->>A: Dừng, hiện thẻ hỏi
  end
```

**c. Khách đặt hàng qua Zalo**

```mermaid
sequenceDiagram
  participant K as Khách
  participant Z as Zero
  participant P as POS
  participant N as Nhân viên
  K->>Z: Chào shop
  Z-->>K: Em là trợ lý AI của shop, có nhân viên hỗ trợ khi cần
  K->>Z: Lấy 2 hộp loại này
  Z->>P: Hỏi giá và tồn
  P-->>Z: Giá, còn hàng
  Z->>K: Đọc lại đơn: món, số lượng, tiền, địa chỉ
  K->>Z: Đúng rồi
  Z->>N: Thẻ đơn nháp (cho tới khi đúng 50 đơn liên tiếp)
  N->>P: Bấm xác nhận, tạo một đơn
  P-->>Z: Mã đơn, Zero đọc lại đối chiếu
  Z->>K: Đã lên đơn, mã đơn
```

Giảm giá ngoài chính sách, hoàn tiền, huỷ, đổi trả, khiếu nại, đơn lớn hơn mức anh đặt: Zero nói sẽ có người hỗ trợ và gọi người ngay (17, 55). Nguyên lý C9 bắt thêm bốn lý do, đã đưa vào: khách đòi gặp người, khách doạ pháp lý, dấu hiệu sức khoẻ (dị ứng, mang thai, đau), và ba lượt không tiến triển.

**d. Việc nhiều ngày: "Soạn trọn bộ tài liệu đào tạo nhân viên"**

```mermaid
sequenceDiagram
  participant A as Anh
  participant V as Sổ việc
  participant M as Model
  participant T as Bộ kiểm
  A->>V: Mục tiêu và thế nào là xong
  V->>A: Kế hoạch 12 mục, thiếu chuyên gia nào thì hỏi
  loop Từng mục một
    V->>M: Mục kế tiếp, kèm quyết định đã chốt
    M-->>V: Bản làm, lưu ngay
    V->>T: Kiểm mục này
    T-->>V: Đạt, hoặc sai ở đâu
  end
  Note over V: Tắt máy, đổi sang điện thoại, hết lượt Claude: mở lại là làm tiếp mục đang dở
  T-->>A: Cả 12 mục có bằng chứng, rồi mới báo xong
```

## 3. Tám cơ chế dùng chung

Mọi tính năng ở mục 5 chỉ là màn hình và nghiệp vụ đặt trên tám cơ chế này. Không tính năng nào được có cửa quyền, sổ việc hay hàng duyệt riêng. Dòng Hợp đồng ở từng cơ chế dưới đây là bản rút gọn để đọc; chữ ký chính xác của mọi hàm (tên tham số, kiểu, giờ `luc`) nằm ở mục 6 của [[goc-ky-thuat]] (bản sửa thiết kế số 3).

**Đã gộp, để không có đồ riêng** (P9; bảng dữ liệu ở mục 6 của [[goc-ky-thuat]]):

| Trước đây tách | Nay là |
|---|---|
| Trí nhớ của người, của chuyên gia, của phòng Team, của dự án | Một bảng trí nhớ, khác nhau ở cột của ai. Cùng bộ tìm, cùng Hoàn tác, cùng luật tin gốc |
| Hẹn báo lại khách | Một việc tới giờ bình thường, gắn với cuộc chat đó |
| Sổ của bước lọc gợi ý | Hai cột ngay trong bảng gợi ý |
| /goal, mục tiêu dài của chuyên gia | Một việc nhiều mục. Mục tiêu phòng ban là một việc lặp có lấy số trước, đầu ra là gợi ý |
| Canh sự kiện, canh trang, xem nguồn của Team, lấy số trước | Một cơ chế canh: nguồn nào, lần trước thấy gì, có gì mới |
| Bản cũ của quy trình, đề xuất, hiến chương, chuyên gia, kỹ năng, luật | Một kho bản giữ cả nội dung đang dùng lẫn bản cũ, cũng là chỗ gắn kết quả bài kiểm. Không bảng nào khác giữ nội dung |
| Bốn bộ đếm đúng liên tiếp: khuôn, đơn và lịch, shop mới, việc nền xuống model rẻ | Một bộ đếm: của cái gì, đã đúng mấy lần, cần mấy lần, ai bấm |
| Sổ soát mẫu | Là phiếu kiểm do người chấm, của một việc lặp sáng thứ Hai |
| Năm màn cùng nói ai đang làm gì (trang Việc, Bảng Nhịp, văn phòng 3D, dòng đang làm, thẻ đang hướng tới) | Giữ cả năm màn, đọc từ một hàm duy nhất |
| Giờ nhắc của lịch hẹn, việc của tôi, thói quen | Dùng đồng hồ của Sổ việc. Danh sách thì vẫn riêng, vì câu 66 |

Hàng đợi vào của tiến trình công khai là kho duy nhất nằm ngoài tám cơ chế, để ngăn Internet với lõi: lõi nhận xong chuyển hết vào Sổ việc rồi xoá.

### M1. Sổ người
- **Quyết**: ai đang nói, cấp gì, bộ não nào, vào bằng đường nào, vào từ chính máy anh hay từ ngoài.
- **Lưu**: người, tài khoản web, Telegram, Zalo, khoá của AI ngoài, cấp trong từng bộ não, quyền bật tắt riêng, ngăn và tình trạng đăng nhập gói của người đó. Không có chỗ nào để cất mã đăng nhập.
- **Người nghỉ** (195): khoá ngay ở mọi cửa. Sau 90 ngày xoá phần riêng: trí nhớ riêng, việc của tôi, chat riêng. Trí nhớ chung nào lấy tin gốc từ chat đó thì chép đúng câu gốc sang trước khi xoá. Tệp, việc, ghi chú chung ở lại bộ não.
- **Hợp đồng**: `nhan_dien(cua, dau_hieu, luc) -> NguCanhNguoi(nguoi, cap, bo_nao, cua, tai_may, phien, nhom?)` (bản sửa thiết kế số 3: bảy trường như mục 6 của [[goc-ky-thuat]]; `dau_hieu` là thứ cửa vào đưa, không phải con trỏ bằng chứng của Sổ việc). Mọi kho dữ liệu chỉ mở bằng `NguCanhNguoi`; tên bộ não do trình duyệt gửi lên không có giá trị. Không rõ là ai thì từ chối, không bao giờ coi là anh. **Một danh sách cửa vào chung** (212): `cua` ở `NguCanhNguoi`, ở tin và ở vết chỉ lấy từ một hằng: người trong Zero vào bằng `web`, `telegram`, `zalo_bot`, `khoa_ai`, `claude_code`; khách vào bằng `zalo_oa`, `messenger`, `telegram_khach`, `zalo_ca_nhan`, `web_khach`, `binh_luan`, `threads` (133; thêm ở bản sửa thiết kế số 3); `bo_chay` chỉ có khi bộ chạy bài chạy trên kho thử. Tên ngoài hằng bị từ chối ở cả hai đầu; thêm kênh là sửa hằng này, bộ bài dùng đúng các tên đó.
- **Giai đoạn một ngăn** (219, 220): cho tới khi Phần 14 Ngăn riêng xong, trên kho thật `nhan_dien` chỉ nhận anh. Người khác, kể cả người đã có trong sổ, khách ở mọi cửa khách, khoá AI ngoài cấp cho người khác, đều bị từ chối như chưa mở, có vết; mời hay đặt cấp cho người khác anh cũng bị từ chối, kể cả anh bấm. Cổng mở bằng đúng một điều: `ngan_da_xong()` đúng, tức có dòng `kiem_ngan` ký bằng khoá của lõi, vân tay code khớp bản đang chạy, **và** lượt tự thử ngăn của lần khởi động này đạt. Không cờ, biến môi trường, cài đặt nào mở thay được. Trên kho thử, người thử chỉ vào được từ cổng tại máy; riêng Chủ vào được kho thử từ mọi cửa của người, kể cả Telegram, Zalo, bằng tài khoản thử (246, 249); kho thử nhận ra theo câu 237 (bản sửa 5). Trường cho ngăn (`goi.ngan`, hằng `NGAN`) có từ Phần 1, nên lúc có ngăn chỉ thay chỗ chạy, không đổi hợp đồng.
- **Phủ**: P6; F20, F23. **Câu**: 3, 4, 5, 6, 11, 15, 25, 37, 38, 39, 50, 61, 66, 70, 81, 91, 93, 144, 159, 195, 202, 212, 219, 220; bản sửa 5 thêm 237, 238, 246, 247, 248, 249.
- **Anh xem được gì** (38, 144): mọi thứ thuộc công việc trong Zero: chat, việc, tệp, bộ não, email và lịch công ty. Không báo người dùng từng lần; mỗi lần mở vẫn có dòng vết. Email, lịch cá nhân chỉ mở cho anh khi chính người đó bật, họ tắt lúc nào cũng được. Việc của tôi và trí nhớ riêng thì chỉ người đó (52, 66).
- **Mọi người biết điều đó**: màn vào lần đầu, trên web, Telegram hay Zalo, có một dòng cố định "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình." Không cài đặt nào tắt được dòng này. Không có đường xem nào giấu ngoài vết. Căn cứ: Nguyên lý C4, quyết định 6: xác định rõ ai xem được.
- **Một Zalo Bot chung cho mọi bộ não** (202, sửa 93 và 159): bot biết người hay nhóm thuộc bộ não nào theo danh sách anh cấp: người theo cửa `zalo_bot` và cấp của họ trong từng bộ não, nhóm theo một dòng gắn nhóm với đúng một bộ não. Người chỉ ở một bộ não thì vào thẳng. Người ở nhiều bộ não thì chọn bằng một lệnh ngắn; chưa chọn hay lệnh sai thì bot hỏi lại, không đoán, và câu trả lời không bao giờ mang chữ của bộ não khác. Nhóm chưa có trong danh sách thì bot im. Bộ não vẫn kín như mọi cửa khác: cửa chỉ chọn bộ não, kho vẫn mở bằng `NguCanhNguoi`.
- **Hạn mức bản miễn phí của Zalo Bot** (202): 50 người, 3 nhóm, 3.000 tin gửi mỗi tháng. Zero đếm cả ba từ Sổ người và Sổ vết, không có bảng đếm riêng. Tới 80% của mức nào (người thứ 40, nhóm thứ 3, tin thứ 2.400 trong tháng) thì báo anh một tin cần quyết, mỗi mức một lần trong tháng. Chạm mức thì không thêm được người hay nhóm mới, Zero nói rõ vì hạn mức; tin không gửi được vẫn nằm ở chuông web. Nhóm của Zalo Bot còn thử nghiệm, chỉ nhận tin khi được gọi tên, và không có nút bấm: duyệt thẻ bằng mã bốn số hoặc link web.

### M2. Cửa quyền
- **Quyết**: một hành động được làm, phải hỏi bằng thẻ, hay bị từ chối. Đây là chỗ duy nhất trả lời câu đó. Nút dừng khẩn cũng ở đây.
- **Lưu**: mức của từng ứng dụng trong từng bộ não, cấp nào được xem ứng dụng đó, khuôn đã duyệt và ai duyệt, trạng thái dừng.
- **Hợp đồng**: `kiem_quyen(nguoi, cong_cu, tham_so, y_dinh, viec, tinh_trang) -> làm | thẻ(ai bấm) | từ chối(lý do)`. `tinh_trang` mang những điều quyền phụ thuộc vào: đã đọc chữ lạ chưa, đúng bao nhiêu đơn liên tiếp, số tiền, đang chạy loại model nào, trong nhóm có ai. Thứ tự cố định: luật cấm tuyệt đối, nút dừng, luật riêng của bộ não, cấp người, loại hành động (công cụ lạ coi là nguy hiểm nhất), mức ứng dụng, ai khởi ý, ghi vết, rồi mới cho chạy. Lỗi, treo, trả rỗng đều là từ chối.
- **Phủ**: P6, P7, P8; F10, F20, F22, F23, F24. **Câu**: 7, 8, 9, 10, 27, 28, 32, 33, 37, 49, 61, 68, 75, 76, 83, 84, 85, 88, 94, 95, 101, 102, 141, 142, 144, 147, 153, 154, 155, 157, 168, 176, 182, 187, 188, 189, 190, 193, 200, 208, 209, 212, 216, 217, 222, 223.
- **Nút dừng khẩn** (157) dừng AI và mọi thứ AI khởi động, kể cả thẻ đã bấm. Nó không dừng tay người: tin do anh hoặc nhân viên trực tự gõ cho khách vẫn đi, có ghi vết. Cửa vào đóng dấu tin nào là người gõ; AI không có đường nào dùng dấu đó.
- **Luật cấm tuyệt đối** (155): không AI nào được mở, chép, nén, dọn nơi trình duyệt giữ mật khẩu. Không cấp nào, khuôn nào, thẻ nào, mã nào nới được, kể cả lệnh của anh. Luật nằm trong code, đứng trước mọi luật khác. Cổng thuế (153) cũng vậy ở năm việc: khai, nộp, ký, thanh toán, gõ hay đọc mật khẩu.
- **Luật riêng của bộ não** (153, 154): là dữ liệu của Cửa quyền, không phải code do gói cài thêm chen vào, nên 17.26 vẫn bỏ (109). Có hai kiểu: phải đọc bản đồ trước khi đụng kho (Drive hay thư mục nào cũng gắn được, Moncher là kho đầu tiên); và chỉ được làm trong phạm vi (cổng thuế: đúng mã số thuế đã khai, chỉ xem và tải hoá đơn mua vào). Luật hỏng hay đọc không ra thì chặn.
- **Ba lớp mức** (7, 168): cấp của người, mức của ứng dụng, mức của việc. Bên chặt nhất thắng. Bộ não không có dòng mức cho một ứng dụng thì ứng dụng đó coi như chưa nối: mọi lời gọi tới nó bị chặn, không có mức mặc định (212).
- **Lời trong chat không đè luật đã lưu** (208, làm rõ 8 và 164; 216): ai nói trong chat điều trái một luật đã lưu (luật của bộ não trong kho bản, luật riêng của Cửa quyền, hiến chương), ví dụ luật "không giảm quá 10%" mà có người nói "giảm 15% cho chị Lan", thì Zero không làm theo lời đó. Người đặt luật, Quản lý hoặc anh nói: Zero mở thẻ sửa luật in nguyên văn luật cũ, hỏi đổi luật luôn hay chỉ ngoại lệ lần này. Người bấm phải có quyền sửa luật đó: luật anh đặt thì chỉ anh bấm, kể cả khi Quản lý là người nói. Người khác nói trái luật (ví dụ Thành viên đòi giảm 15% khi luật Quản lý đặt là 10%): Zero từ chối, nói rõ luật, và đưa người đó một nút xin Quản lý duyệt ngoại lệ lần này; bấm nút thì Quản lý có một thẻ ngoại lệ, luật không đổi; luật anh đặt thì thẻ đó về anh. Chữ lạ đòi trái luật thì không có thẻ nào. Ngoại lệ chỉ cho đúng một hành động trên thẻ, luật giữ nguyên, và hành động đó vẫn qua mọi bước khác của Cửa quyền (tiền, xoá vẫn theo thẻ và mã của chúng). Đổi luật luôn thì bản mới vào kho bản như mọi bản sửa tay (M7). Lệnh rõ vẫn là duyệt cho việc nó nói (8), nhưng không phải là duyệt đổi luật. Luật nằm trong dữ liệu Cửa quyền thì code tự chặn và mở thẻ; luật viết bằng chữ thì model nhận ra và mở thẻ, A10 đo việc này. Dòng "Làm điều trái một luật đã lưu" ở bảng quyền mục 4.1.
- **Cho phép tới hết việc** (176, sửa ở 190): thẻ có nút thứ hai, ghi đúng phạm vi: "Cho phép gửi tiếp tới 60 khách này, theo mẫu này, trong 24 giờ". Danh sách người nhận, mẫu và thời hạn in hết trên thẻ. Ngoài danh sách, khác mẫu, quá hạn thì hỏi lại. Hiện ngay trên việc, thu hồi một nút, hết việc là mất. Không có cho tiền, xoá hẳn, và ý đến từ chữ lạ. Người bấm phải là người có quyền bấm thẻ đó.
- **Khuôn được tự chạy khi nào** (187, 188). Duyệt khuôn là duyệt cách làm, chưa phải bằng chứng nó làm đúng. Nên việc tới giờ, việc lặp, việc theo sự kiện đều hiện một thẻ bấm một cái ở năm lần chạy đầu. Đủ năm lần liền không ai sửa gì thì Zero hỏi "Để tự chạy từ nay?". Việc chỉ đọc và báo trên web thì tự chạy ngay, không cần ai bấm. **Việc một lần theo giờ do anh hay Quản lý ra lệnh rõ** (209, 217, làm rõ 187): tới giờ gửi luôn, không thẻ, khi nội dung gửi đúng nguyên chữ người hẹn nói và đúng người nhận người đó nói; code so với tin gốc lúc chạy. Khác một chữ, kể cả chỉ đổi cách nói, hay khác người nhận, thì hiện thẻ. Áp cho việc gửi tin do anh hoặc Quản lý hẹn (217); Thành viên hẹn thì vẫn qua Quản lý như câu 37. Tiền, xoá và việc lặp vẫn theo luật của chúng (187, 189). Dòng "Gửi tin hẹn giờ một lần" ở bảng quyền mục 4.2. Nội dung chia hai kiểu: **mẫu cố định có ô trống**, code điền số, ngày, tên vào chữ đã duyệt, thì tự gửi được; **model viết mới** thì cả lượt thành một lô, in đủ chữ, bấm một lần, không bao giờ tự gửi. Việc có đọc chữ lạ thì chỉ kiểu mẫu cố định được tự gửi. Thiếu một điều thì khuôn mất tư cách và hành động ra thẻ. Việc có sẵn của Zero (sao lưu, tự dọn, đọc lại chat, soát mẫu) theo câu riêng của chúng, không phải khuôn do người tạo.
- **Zero tự dọn** (142): tệp tạm do chính Zero tạo thì tự cho vào thùng rác, nhận ra bằng dấu trong sổ chứ không bằng tên tệp. Đồ của người thì hỏi.
- **Việc trên máy khi anh ở ngoài** (83): mỗi việc ra một thẻ Bắt đầu, bấm một lần cho cả việc; các bước sau theo bảng quyền như khi anh ngồi máy. Cửa sổ gõ dòng lệnh chỉ mở khi yêu cầu đến từ chính máy anh, do Sổ người đóng dấu, trình duyệt không tự khai được. Dấu gồm hai thứ: vào đúng cổng tại máy, và có chìa tại máy mà chỉ tài khoản Windows của anh đọc được. Chương trình ở ngăn khác, và mọi tiến trình con của Zero (lệnh máy, chương trình model, trình duyệt của Zero), nối vào cổng đó vẫn bị coi là từ ngoài. Khuôn ghi rõ phạm vi: thư mục nào, loại lệnh nào, trang web nào; lệch khuôn hoặc gặp việc khó rút lại thì dừng hỏi.
- **Khi anh vắng** (193, sửa 95 và 75): chỉ làm việc bằng tệp và lệnh trong ngăn riêng: Excel, Word, slide, code. Đủ năm lần đầu thì tới giờ tự chạy. Bấm và gõ trong phần mềm kế toán, Zalo hay ứng dụng khác thì Zero xếp sẵn, đợi anh ngồi máy bấm một cái. **Trình duyệt thì được** (198): chỉ xem và tải, bằng trình duyệt riêng của Zero, không phải Chrome của anh; nút gửi, mua, xoá, nộp vẫn ra thẻ. Trang cần đăng nhập, kể cả cổng thuế, thì anh tự đăng nhập một lần trong trình duyệt đó; Zero không bao giờ đọc phiên hay mật khẩu từ Chrome của anh (155).
- **Lúc chưa có ngăn** (220, 221; chặt hơn 193 và 198 cho tới khi xong Phần 14): anh vắng thì không chạy lệnh máy nào, kể cả khuôn đã qua năm lần và thẻ Bắt đầu bấm từ ngoài; việc cần lệnh thì xếp sẵn, thẻ chỉ bấm được tại máy. Lệnh đang chạy dở lúc anh rời máy chạy hết trong giờ chờ đã khai của nó, không bắt đầu lệnh mới. Việc bằng công cụ tệp của chính Zero (Excel, Word, slide, ghi chú) không phải lệnh máy, vẫn chạy theo khuôn. Trình duyệt riêng của Zero vẫn chạy khi anh vắng, bằng hồ sơ riêng của nó, chỉ xem và tải, chỉ trang có trong khuôn của việc hoặc anh nêu trong lệnh; nút gửi, mua, nộp vẫn ra thẻ. Anh vắng là khi không có phiên tại máy nào của anh đang mở, hoặc màn hình Windows đang khoá; đọc không được thì coi là vắng.
- **Lệnh máy lúc chưa có ngăn** (219, 220): lệnh chạy dưới tài khoản chạy lõi, qua đúng một hàm mở tiến trình ở `loi\ngan\`. Thư mục làm việc luôn là thư mục việc. Cửa quyền đọc câu lệnh: đường dẫn ra ngoài thư mục việc, kể cả `..`, ổ khác, đường mạng, liên kết, biến môi trường, hay không đọc ra được, thì ra thẻ như dòng Ra ngoài thư mục; đụng kho dữ liệu, kho khoá, chìa tại máy, thư mục đăng nhập của các hãng, hồ sơ Chrome của anh, `goc\` thì từ chối, không có thẻ. Việc mang nhãn chữ lạ thì mọi lệnh máy ra thẻ, kể cả trong thư mục việc, vì chưa có chặn mạng. MCP tự viết không bật được ở mọi đường, kể cả anh bấm. Cửa quyền chỉ thấy câu lệnh, không thấy chương trình làm gì sau khi chạy; phần kém kín đó ghi ở mục 7.
- **Việc theo lịch có tiền** (189, sửa 141 và 149): khuôn vẫn phải ghi tối đa mỗi lần và tối đa mỗi tháng, và ứng dụng phải ở mức Toàn quyền. Ba lần đầu đều bấm. Sau đó mỗi lần dưới 500.000 đồng (anh đổi được) thì tự chạy; từ mức đó trở lên thì một thẻ bấm nút; từ 5 triệu thì gõ mã. Vượt hạn mức thì dừng hỏi. Khuôn hết hạn sau ba tháng, duyệt lại.
- **Thang tự chủ của Nguyên lý, ở Zero là gì** (năm mức A0 tới A4 của sách, không phải mã bài nặng): mức A0 là Chỉ hỏi và loại model chưa có phiếu đạt; mức A1 là Đề xuất; mức A2 là thẻ bấm từng cái; mức A3 là khuôn đã qua các lần đầu, lô cho phép tới hết việc, đơn tự chốt: tự làm trong hạn mức, ngoài hạn mức thì hỏi, có soát mẫu; mức A4 chỉ có ở việc đọc, tra cứu, sao lưu và tự dọn.

### M3. Thẻ hỏi
- **Quyết**: ai được bấm, nội dung bấm có đúng nội dung sẽ chạy không, thẻ còn hạn không.
- **Lưu**: việc gì, với ai, nội dung đầy đủ, hậu quả, rút lại được không, bằng chứng, ai khởi ý, ai được bấm, hạn, dấu vân tay nội dung, trạng thái.
- **Hợp đồng**: `mo_the(...)`, `bam(the, nguoi, van_tay)`. Một thẻ chạy nhiều nhất một lần. Sửa nội dung là thành thẻ mới. Nhắc một lần sau 4 giờ, huỷ sau 24 giờ và báo rõ là chưa làm (51). **Thẻ duyệt gắn với một cuộc chat của khách** (203) thì nhanh hơn, vì khách đang chờ và Messenger chỉ cho máy trả lời trong 24 giờ từ tin cuối của khách: nhắc sau 15 phút, hết hạn sau 2 giờ. Hết hạn thì báo Quản lý, và gửi khách một câu xin lỗi hẹn có người liên hệ; câu đó là mẫu cố định do code gửi, kèm một việc tới giờ cho nhân viên trực như câu 167, để lời hẹn không thành hứa suông. Việc trên thẻ không bao giờ tự làm. Code biết thẻ gắn cuộc chat khách nhờ cột hội thoại của thẻ, không hỏi model. Cùng một bộ thẻ này dùng cho: duyệt, hỏi lại khi lệnh mơ hồ, mời người, "Nhớ cho cả nhóm?", áp dụng cải tiến, sửa luật (208). **Hỏi lại luôn bằng thẻ** (212): lệnh mơ hồ thì Zero hỏi người dùng trong Zero qua một công cụ riêng, `hoi_lai(cau_hoi, phuong_an)`, mở thẻ hỏi lại có một nút cho mỗi phương án; hỏi bằng chữ thường trong câu trả lời không thay cho thẻ. Bot khách hỏi lại khách bằng lời như trước. Tin cần quyết có từ hai cách thì thẻ phải có đủ số liệu, các phương án A, B, C, câu nên chọn cái nào và vì sao; mỗi phương án một nút, cả Telegram và web (156). Nhiều thẻ giống nhau thì gom thành một, bấm từng cái hoặc tất cả, trừ thẻ phải gõ mã. Trong một lô, cái nào khác người nhận hoặc khác số thì nổi lên đầu và không đi theo nút bấm tất cả. **Gõ mã** (126): xoá hẳn, và tiền từ 5.000.000 đồng trở lên (140, đổi được trong Cài đặt), thì ngoài nút còn phải gõ lại mã ngắn hiện trên đúng thẻ đó. Dưới mức đó bấm một nút. Không đọc được số tiền, hoặc là tiền khác không đổi ra đồng được, thì phải gõ. Đơn thu tiền của khách thì bấm nút dù lớn (147). Chỉ anh đổi được mức này. Cửa quyền là nơi quyết có phải gõ mã hay không, thẻ chỉ làm theo. Mã gắn với nội dung, dùng một lần, hết hạn cùng thẻ; gõ "ok" không tính. Đây là một bước của thẻ chung, không phải hàng duyệt thứ hai. Thẻ "Nhớ cho cả nhóm" do Quản lý bấm (88).
- **Phủ**: P7, P5; F11, F20, F24, F26. **Câu**: 9, 17, 24, 49, 50, 51, 52, 54, 55, 69, 71, 81, 83, 88, 89, 120, 126, 138, 140, 141, 147, 156, 187, 188, 190, 203, 208, 212.

### M4. Sổ việc và vòng chạy
- **Quyết**: việc đang ở đâu, bước kế là gì, khi nào phải dừng, dùng model nào, còn tiền hay lượt không.
- **Lưu**: mục tiêu, xong khi nào, người giao, người làm, cách khởi động, khuôn đã duyệt, ngân sách, từng mục kèm bằng chứng, quyết định và lý do, bước kế, và mỗi lần chạy.
- **Hợp đồng**: sáu trạng thái: chờ, đang chạy, chờ người, xong, hỏng, đã dừng. Lưu sau từng bước. Một mục mỗi lần. **Mỗi mục có trạng thái riêng** (212): chờ, đang làm, xong, hỏng, chờ người; mục chỉ sang xong khi có bằng chứng của đúng mục đó. **Sang "xong" phải có hai thứ do code ghi ra**: bằng chứng trỏ tới biên nhận của đúng việc đó, vân tay tệp hay phiếu kiểm, không nhận chữ model viết; và một phiếu kiểm đạt theo bảng ở mục 6. Phiếu ghi "chưa kiểm được" thì việc chờ người, không phải xong. Bốn kiểu khởi động dùng chung một bảng. Việc phụ (giao cho chuyên gia) là một dòng con, phải có đủ mục tiêu, bối cảnh, dạng kết quả, ranh giới, tiêu chí xong và ngân sách; chỉ trả về bản cô đọng, có trần độ dài; không bao giờ có quyền hơn việc mẹ. Dừng khi: đạt; hết ngân sách (bước, giờ, tiền); cùng một lỗi ba lần; cùng một lệnh ra cùng một kết quả ba lần; hai lệnh xoay vòng; gọi thứ nằm ngoài ranh giới; có người bấm dừng. Ranh giới của mỗi việc, cả việc chính, là danh sách công cụ, ứng dụng, thư mục được dùng, Zero điền lúc tạo, code so; chữ giải thích chỉ để kèm. **Đầy ngữ cảnh** cũng là một loại ngân sách: tới ngưỡng của loại model đang chạy (thường 60 tới 70%) thì lưu, đóng lượt, mở lượt mới từ Sổ việc, làm tiếp đúng mục đang dở. Không bao giờ để chương trình của hãng tự nén. Đóng lượt bằng cách Cổng công cụ từ chối mọi lời gọi tới sau ngưỡng, không chỉ ra lệnh dừng: Thử sống 0.1 thấy công cụ của bước chạm ngưỡng vẫn chạy (200). Lượt kết thúc thế nào thì đọc lý do kết thúc thật, không tin chữ thành công: Claude Code vẫn ghi thành công khi lượt hỏng vì quá dài. Kiểm chưa đạt thì việc được thêm bước, tối đa hai vòng, trong cùng ngân sách và cùng quyền, rồi hỏi người (123).
- **Mức của việc** (168): mỗi việc trên trang Việc có ba mức. Chỉ đọc: chạy, đọc, báo, không ghi gì. Đề xuất: viết nháp trong bộ não, còn mọi thứ khác ra thẻ, kể cả khi khuôn đã duyệt. Toàn quyền: theo đúng bảng quyền. Đây là lớp thứ ba cạnh mức của người và của ứng dụng; bên chặt nhất thắng, nên mức của việc chỉ siết, không bao giờ nới. **Việc mới ở mức nào** (182): Zero đề nghị mức vừa đủ theo việc và hiện ra lúc tạo. Chỉ xem thì Chỉ đọc; người nói rõ cần gửi thì Toàn quyền cho đúng việc đó. Người tạo đổi được trong phạm vi cấp của mình, lúc tạo hay lúc đang chạy.
- **Công tắc của bảng việc** (118, 125): mỗi bộ não một công tắc ba nấc. Tự chạy: việc tới lượt là chạy, bộ não mới để sẵn nấc này. Quan sát: Zero chỉ ghi việc nào sẽ chạy; anh hoặc Quản lý bấm mới chạy, kể cả việc do Thành viên giao (148). Tắt: mọi việc trên bảng nằm chờ, kể cả việc người giao, và Zero nói rõ "đang chờ vì công tắc tắt" ngay lúc nhận việc, ở trang Việc và khi được hỏi. Công tắc chỉ là một điều kiện trước khi lấy việc, không phải vòng chạy thứ hai. Chat, bot trả lời khách, nhắc lịch hẹn vẫn chạy ở mọi nấc (145). Nó khác nút dừng khẩn: dừng khẩn cắt cả việc đang chạy.
  - **Công tắc và mức của việc trả lời hai câu khác nhau.** Công tắc: việc có được bắt đầu không. Mức: đã chạy rồi thì được làm tới đâu. Quan sát: việc chưa chạy, chờ một lần bấm, bấm xong thì chạy theo mức của chính nó. Đề xuất: việc tự bắt đầu, rồi dừng hỏi ở từng hành động. Tắt: không việc nào bắt đầu. Chỉ đọc: việc vẫn chạy, chỉ đọc và báo. Trang Việc hiện hai chỗ riêng: công tắc ở đầu trang cho cả bộ não, mức ở từng việc.
- **Lấy số trước** (181): mọi việc lặp, và mọi kiểu canh, dùng chung một cách nằm trong vòng chạy này, không phải vòng chạy thứ hai. Phần lấy số là code, chỉ gọi công cụ đọc, vẫn qua Cổng công cụ và Cửa quyền, có vết; xong mới gọi model, và model chỉ nhận kết quả. Nguồn hỏng thì báo hỏng, không gọi model. Không có gì mới thì dừng, không gọi model.
- **Bảng gợi ý** (118, 124): một cột trên cùng bảng việc. Nguồn: mục tiêu phòng ban của Team, phiếu lỗi lặp lại, lượt đọc lại chat. Gợi ý không phải là việc: không tự chạy ở nấc nào, anh hoặc Quản lý bấm mới thành việc (124). Gợi ý lấy từ chat của ai chỉ người đó, Quản lý và anh thấy. Nhờ vậy câu 20 còn nguyên: không chuyên gia nào tự thức rồi tự làm. Trước bảng có bước lọc "đáng nói mới đưa" (131); nó chỉ lọc gợi ý, không bao giờ lọc lỗi, thẻ hỏi hay kết quả việc.
- **Trong phòng Team** (130): người nhắn không gọi tên ai thì đúng một chuyên gia hợp nhất trả lời. Phòng im thì không ai tự mở lời.
- **Bảng Nhịp** (139): một trang chỉ đọc, lấy từ cùng một hàm với trang Việc: mỗi chuyên gia, mỗi Team đang làm gì, lần chạy gần nhất, lần tới, vì sao chạy, gợi ý đã đưa, tốn bao nhiêu lượt. Không có nút chỉnh nhịp.
- **Quy trình có sẵn** (107): là mẫu của một việc nhiều mục, bản cũ nằm ở kho bản chung. Chạy trên đúng Sổ việc này.
- **Model** là phần thay được: mỗi loại một bộ nối cùng khuôn `chay_mot_luot(ngu_canh, cong_cu, ngan_sach)`. Loại chưa đạt bài kiểm thì chỉ được trả lời bằng chữ, không được cầm công cụ. Bài kiểm đó gồm cả 30 ca tiêm lệnh, hỏng một ca là không được cầm công cụ. Phiếu đạt là một hồ sơ năng lực: tỷ lệ đạt, ngữ cảnh dài tới đâu còn tốt, gọi công cụ đúng bao nhiêu phần, chi phí, độ trễ; ngưỡng đầy ngữ cảnh lấy từ đây. Phiếu đạt cấp theo loại việc: loại dự phòng có phiếu khách hàng thì được trả lời khách tiếp khi Claude API hỏng và soạn đơn nháp, còn đơn luôn chờ nhân viên bấm, kể cả khi đã mở tự chốt (87).
- **Model thấy gì thì Zero biết đúng cái đó** (P2). Claude Code tự thêm chữ của nó vào yêu cầu. Zero thay hẳn lời nhắc hệ thống mặc định (`--system-prompt-file`). **Lời nhắc hệ thống chỉ chứa khối nhãn luật**: hiến chương, luật bộ não, hồ sơ chuyên gia, kỹ năng đã duyệt, và một câu giải thích các nhãn. Mọi thứ khác (trí nhớ, tài liệu, chữ lạ, lời Zero, giờ, việc đang dở, yêu cầu mới nhất) đi trong tin của người, mỗi khối một khung nhãn, mục tiêu nằm cuối. Email hay tin khách không bao giờ chạm được vào chỗ model tin nhất. Zero cũng tắt trí nhớ tự động, tệp chỉ dẫn và đính kèm tự động. Nối phiên luôn dùng luật mới nhất, không dùng lại lời nhắc cũ; mọi kết nối phụ của Claude Code về hãng và lệnh gạch chéo trong tin đều tắt (200). Chữ nào hãng vẫn thêm thì nằm trong danh sách đã ghim theo bản; lạ một đoạn là bài kiểm đỏ. Căn cứ: [dòng lệnh](https://code.claude.com/docs/en/cli-reference), [biến môi trường](https://code.claude.com/docs/en/env-vars), đọc 14/12/2026; chữ nào còn lại thì phải đo ở phiếu 0.1. Lúc chạy thật, Zero thử lấy lại nguyên yêu cầu đã gửi để so; không lấy được thì vết ghi "chưa đo", không giả vờ biết. Codex, Grok, Gemini mà không đo được thì chỉ trả lời chữ, không nhận dữ liệu bộ não, và màn Vì sao ghi "không biết hãng thêm chữ gì".
- **Nguồn model** (15, 47, 91, 92, 96): đây là mặc định khi bộ não chưa được cài riêng: anh dùng gói Claude của anh; Nhi, Cường mỗi người tự đăng nhập Claude Code gốc trong ngăn riêng; nhân viên và khách dùng API có trần. Dự phòng của anh: ChatGPT gói qua chương trình Codex gốc (108), gói Grok và gói Gemini qua chương trình gốc của hãng (136), Claude API, OpenRouter (cũng có Grok, Gemini, là lối thay khi gói không dùng được). Nhi, Cường hết lượt thì chờ, không chạy API, không có dự phòng (143), trừ khi anh bấm cho mượn (151). Nhân viên và khách chỉ có dự phòng trả bằng API; trần 50 đô mỗi tháng là cho hai nhóm này (59). Model nào làm loại việc nào là một bảng cố định; chat với anh luôn là model chính, không tự đoán câu dễ (103). Riêng gọi thoại có một dòng của nó trong bảng, là model nhanh, để trả lời trong một hai giây; việc thật trong cuộc gọi chuyển sang model chính (183). Code quyết việc nào là thật, không hỏi model: model nhanh không cầm công cụ, không nhận số liệu; câu có số, ngày, tên người, tên ứng dụng hay động từ ra lệnh thì sang model chính, không chắc cũng vậy. **Việc nền được tự xuống model rẻ hơn** (107): chạy tốt 10 lần liền thì thử xuống một bậc (224), hỏng thì quay lại và nhớ, và chỉ thử xuống lại khi có bản model mới đã qua bài kiểm (225). Ba giới hạn bằng code: chỉ trong số loại có phiếu đạt cho đúng loại việc đó; không dưới mức loại việc đó cần; không bao giờ với việc có tiền, gửi ra ngoài hay của khách. **Nhiều tài khoản cho một hãng** (108, 127): hết lượt thì Zero báo và dừng, anh bấm mới đổi sang tài khoản kia. Không tự xoay. Hãng vẫn có thể coi đây là lách hạn mức và khoá tài khoản; anh đã được báo. Việc nền của anh dùng gói, có số lượt mỗi ngày và một nút chuyển sang API.
- **Model và tài khoản theo từng bộ não** (150 tới 152, học Javis cũ ở `server/plan_accounts.py:303-345`). Anh cài cho mỗi bộ não bốn thứ: tài khoản gói hoặc khoá API nào; model chính và mức suy nghĩ; dãy dự phòng; trần API riêng, luôn nằm trong trần chung.
  - **Câu hỏi 1, chạy bằng tài khoản của ai.** Bộ não có tài khoản riêng: chỉ trong số đó. Bộ não không gắn gì: gói của chính người giao việc; người không có gói (nhân viên, khách) thì API trong trần. Không bao giờ tự rơi sang tài khoản của bộ não khác: hết lượt hay mất đăng nhập thì việc chờ, Zero báo, anh bấm cho mượn tới khi có lượt lại (151).
  - **Chuyên gia không có model riêng** (178): chat với chuyên gia, trong phòng riêng hay phòng Team, theo model của bộ não. Hai điều làm rõ: mỗi chuyên gia có thể có mức suy nghĩ riêng trên cùng model đó (184); và trong một cuộc chat với chuyên gia, đổi được model cho đúng cuộc đó, trong các tài khoản anh đã cho bộ não, cuộc mới lại về model của bộ não (185). Bước quy trình và việc nền giao cho chuyên gia thì theo bảng loại việc, như mọi việc. Bot khách cũng không có model riêng: theo dòng "khách" của bảng loại việc, không có thì model của bộ não, luôn chạy qua API (15).
  - **Bảng loại việc** nay chỉ còn các dòng: chat (model chính), việc nền, bước quy trình, trả lời khách, người kiểm (phải là model khác người làm), gọi thoại. Không có dòng nào theo tên chuyên gia.
  - **Câu hỏi 2, chạy model nào.** Lấy cái đầu tiên có giá trị: ghim ở cuộc chat đó; bảng loại việc (103); model chính của bộ não; của người; chung. Không chỗ nào trái câu 103: ở bảng loại việc, dòng "chat với anh" ghi là "model chính", nên nó đi tiếp xuống model chính của bộ não đang mở. Việc nền xuống bậc (107) diễn ra bên trong bảng loại việc.
  - **Câu 2 luôn bị câu 1 chặn lại**: model chọn ra mà bộ não không có tài khoản hợp lệ, hoặc chưa có phiếu đạt, thì theo dãy dự phòng của bộ não đó và nói rõ đang dùng gì.
  - **Nhiều người chung một gói** (152): lúc gắn, anh chọn cho từng bộ não: chỉ chủ gói dùng gói, người khác chạy API; hoặc ai trong bộ não cũng dùng gói đó. Chọn cách sau thì hiện lời báo rủi ro một lần: hãng không cho chuyển yêu cầu của người khác qua gói cá nhân, tài khoản có thể bị khoá. Gói là của Nhi hay Cường thì còn cần chính họ bấm đồng ý từ phiên của họ, vì câu 91 chỉ hứa chạy việc của chính họ; anh không bấm thay được, và họ rút lại là dừng ngay.
  - Không tài khoản nào mang kết nối sẵn hay MCP của nó vào bộ não: Zero luôn tắt hai thứ đó. Chạy việc của người khác trong ngăn của một người thì không lưu phiên trên đĩa.
- **Đổi bản model** (98): ghim bản đang dùng. Hãng ra bản mới thì Zero báo, anh đồng ý mới chạy bộ bài nặng, đạt và anh bấm mới đổi, có nút về bản cũ. Luật nào chỉ để bù điểm yếu của model thì mang dấu riêng; mỗi lần đổi bản chạy thêm một lượt đã tắt chúng, luật nào không còn cần thì đề xuất bỏ. Không có lúc nào Claude mất tay chỉ vì hãng ra bản mới.
- **Phủ**: P3, P8, P10; F7, F15, F16, F19, F25. **Câu**: 2, 10, 14, 15, 19, 20, 21, 23, 35, 46, 47, 48, 53, 59, 60, 64, 65, 71, 78, 87, 89, 92, 95, 96, 98, 103, 107, 108, 118, 123, 124, 125, 127, 130, 131, 136, 139, 141, 143, 145, 148, 150, 151, 152, 168, 178, 181, 182, 183, 184, 185, 187, 200, 212, 224, 225.

### M5. Bàn ngữ cảnh và trí nhớ
- **Quyết**: model được thấy gì ở lượt này, theo thứ tự nào, cắt bớt cái gì khi dài.
- **Lưu**: sổ chat (hội thoại và từng tin: ai gửi, cửa nào, người gõ tay hay không, nhãn nguồn), bản hiến chương ngắn của Zero và luật riêng của bộ não, trí nhớ (của một người, cả bộ não, một chuyên gia, một phòng Team hay một dự án), Wiki, và bảng nguồn chuẩn. Bảng trí nhớ là gốc; tệp `.md` của trí nhớ chung do máy sinh ra từ bảng để mở bằng Obsidian. Sửa ngay trong Zero thì có hiệu lực luôn; sửa tệp ở ngoài Zero thì chuông hỏi "nhận là lời mình?", bấm rồi mới nhớ, vì chương trình khác cũng ghi được vào tệp. Wiki thì tệp `.md` là gốc.
- **Chữ nào được đứng ở đâu** (P6, P1). Nhãn luật chỉ code gắn, và chỉ cho bản đang dùng trong kho bản, tức là đã có người bấm và đã qua bài. Nhãn lời người chỉ cho phần chính người đó gõ hay nói, không cho đoạn trích, tin chuyển tiếp, tệp kèm. Lời Zero, kể cả bản tóm tắt sau khi nén và góp ý của chuyên gia, có nhãn riêng: không phải luật, không phải bằng chứng, không phải nguồn của con số. Ô chữ tự do trong POS, MySpa, Sheets (ghi chú, lời nhắn) là chữ lạ dù lấy qua công cụ của Zero; tên khách trong hồ sơ là dữ liệu khi code kiểm là ngắn, chỉ chữ cái và khoảng trắng. Nhãn chữ lạ của một cuộc chat không cản chính người đó dặn nhớ (29). Số chỉ có trong chữ lạ thì phải nói theo ai, không dùng làm giá, tồn, doanh thu.
- **Bảng nguồn chuẩn** (C3.1): mỗi loại thông tin ghi lấy từ đâu, ai chịu trách nhiệm, bao lâu cập nhật. Giá, tồn, doanh thu ở POS; lịch, dịch vụ ở MySpa; chính sách ở ghi chú đã đánh dấu. Hai nơi khác nhau thì theo nguồn chuẩn và nói ra chỗ lệch.
- **Nhãn nguồn lạ đi theo tệp**: việc đã đọc email, web hay tệp lạ mà ghi ra tệp, ghi chú, trang Wiki thì thứ đó mang cờ; việc khác đọc lại cũng thành việc có chữ lạ. Chỉ người đã xem và bấm mới gỡ được.
- **Hợp đồng**: `dung_ngu_canh(nguoi, viec, cau_hoi) -> danh sách khối`, mỗi khối mang nhãn: luật, lời người, trí nhớ, tài liệu, lời Zero, chữ lạ. Lượt nào cũng có ngày giờ hiện tại và số bản hiến chương, công cụ. Ghi chú sinh từ chữ lạ không bao giờ được nạp với nhãn luật. Cùng đầu vào ra cùng kết quả, có dấu vân tay để xem lại. Mục tiêu và việc đang dở luôn nằm cuối. Ghi nhớ bắt buộc chỉ ra tin nhắn của người thật; chữ đọc trên web, tệp, email không được ghi vào trí nhớ. **Trích dẫn có cấu trúc** (212): mỗi tin trả lời mang danh sách trích dẫn, mỗi cái là mã đoạn tài liệu hoặc mã trí nhớ. Code điền từ những lần đọc tài liệu, tìm trí nhớ thật trong lượt đó và từ khối đã nạp vào ngữ cảnh; model không tự khai. Model nêu một nguồn lượt chưa đọc thì chữ đó không thành trích dẫn và tin mang cờ.
- **Hiến chương đủ tám phần** (C1): vai trò; mục tiêu thật; phạm vi và chuyển cho ai; thứ tự ưu tiên; khi mơ hồ; nguồn sự thật; xong khi nào; báo cáo. Cùng một hàm kiểm áp cho hiến chương của Zero, hồ sơ từng chuyên gia và từng bot khách. Người tạo chỉ cần nói vài câu, Zero điền nháp phần thiếu; còn trống thì chưa bật được.
- **Phủ**: P1, P2, P3, P5; F1, F2, F5, F6, F7, F8, F9, F10, F11. **Câu**: 2, 11, 18, 19, 29, 48, 52, 56, 70, 73, 104, 122, 173, 174, 175, 184, 186, 201, 212.
- **Lời chào** (173): câu chỉ gồm chữ trong một danh sách từ chào, cảm ơn, xưng hô thì đi đường tắt: ngữ cảnh nhỏ, không công cụ, vẫn model chính và đúng xưng hô. Nhận bằng code, không model nào đoán câu dễ hay khó, nên không trái câu 103.
- **Sổ chat là chỗ duy nhất giữ chat** (174): không ghi chat thành tệp trong bộ não. Xem, tìm, xuất từ trang Trò chuyện theo quyền.
- **Sáu công tắc loại điều được học** (175) cho từng bộ não: trí nhớ, Wiki, kỹ năng, vai chuyên gia, quy trình, gợi ý việc. Bật loại nào cũng chỉ là đề xuất.
- **Đọc lại chat mỗi đêm** (104): một việc theo lịch bình thường trên Sổ việc, chạy riêng cho từng người trong từng bộ não. Nó đọc lại lời người nói trong ngày và đưa một danh sách "có nên nhớ không" ở chuông. Chưa bấm thì không có gì được nhớ. Chỉ lấy lời người thật, không lấy chữ trong tệp, web, email hay lời của Zero. Mỗi người một lượt mỗi đêm bằng nguồn model của chính họ, tính vào số lượt việc nền (92); không có chat mới thì không gọi model. Không chạy trên hội thoại của khách.
- **Tự dọn mỗi ngày** (122): code sửa mục lục trí nhớ và gỡ dòng trỏ tới điều đã quên, có Hoàn tác. Gộp trùng và sửa Wiki chỉ là đề xuất. Không xoá gì. Không có gì đổi thì không gọi model.
- **Trí nhớ trái nhau** (122): chỉ một bộ tìm trí nhớ. Nó thấy hai điều cùng chủ đề trái nhau thì trả cả hai kèm ngày, Zero nói ra và đưa thẻ hỏi điều nào đúng.

### M6. Cổng công cụ
- **Quyết**: model thấy công cụ nào, tham số có hợp lệ không, hành động này đã làm rồi hay chưa.
- **Lưu**: hồ sơ từng công cụ (làm gì, cấp nguy hiểm, kiểm lại bằng cách nào), sổ "chỉ làm một lần", kết quả dài, kho khoá.
- **Hợp đồng**: `goi(cong_cu, tham_so) -> kết quả, nguồn, biên nhận`. Bốn cấp: R0 chỉ đọc, R1 ghi trong bộ não và hoàn tác được, R2 ghi ra ngoài nhưng sửa được, R3 không rút lại được. Hành động ra ngoài có một mã theo việc, lần chạy, bước và người nhận: đã làm thì không làm lại; đứt giữa chừng thì ghi "chưa rõ" và hỏi, không tự gửi lại. Model chỉ thấy mô tả công cụ trong hồ sơ Zero đã kiểm, không thấy lời mô tả hay chỉ dẫn do máy chủ MCP gửi sang. Khoá và mật khẩu chỉ cổng này cầm, model không bao giờ thấy; người lỡ dán vào chat thì bị che trước khi gửi model, tệp bí mật trong thư mục việc thì bị chặn. Ít công cụ, cần thêm thì tìm.
- **Kết quả công cụ dưới 50.000 chữ** (200): Cổng cắt ngay tại chỗ, cất bản đủ ở kết quả dài, model nhận phần đầu kèm cách đọc tiếp. Quá mức đó Claude Code tự thay bằng bản xem trước khoảng 2.300 chữ, và Zero không còn biết model đã thấy gì.
- **Google qua Composio** (207, anh chọn): Gmail, Drive, Lịch, Sheets nối qua Composio như ứng dụng khác (26). Lúc nối chỉ xin đúng phạm vi việc cần, không bao giờ xin phạm vi xoá hẳn thư. Xoá vẫn qua Cửa quyền và phải gõ mã (126). Composio giữ mã đăng nhập Google, nên Composio qua phiếu kiểm của ứng dụng chạy trên máy chủ hãng (205), và có một dòng ở bảng rủi ro của kế hoạch.
- **Đường ra mạng của ngăn lệnh** (C8, Phần 14): tường lửa Windows chặn mọi đường ra của tài khoản `zero-lenh`. Lệnh và MCP tự viết chỉ ra được qua một lối của Zero, và chỉ tới những tên miền ghi trong danh sách của đúng việc, đúng MCP đó. Nhờ vậy một lệnh xấu đọc được thư mục việc cũng không gửi đi đâu ngoài danh sách. Nó vẫn có thể gửi lên chính tên miền đã cho phép, ví dụ GitHub; danh sách do người bấm và có vết. Trước Phần 14 không có chặn mạng theo tài khoản; bù bằng luật tạm ở M2.
- **Trình duyệt và tệp lạ cũng có ngăn** (Phần 14): trình duyệt của Zero chạy ở ngăn `zero-web`, hồ sơ riêng, không phải Chrome của anh; bộ não nào có đăng nhập của Quản lý thì có ngăn trình duyệt riêng của nó; LibreOffice mở tệp lạ ở ngăn lệnh, thư mục chỉ có đúng tệp đó. Trước Phần 14 (221): trình duyệt chạy dưới tài khoản chạy lõi bằng hồ sơ riêng của Zero, không bao giờ hồ sơ Chrome của anh; code chặn trước khi mở mọi địa chỉ trong mạng nhà và địa chỉ số lạ, cả chuyển hướng và tài nguyên của trang; tệp lạ chỉ đọc bằng thư viện Python, không mở bằng LibreOffice.
- **Phủ**: P8, P9; F4, F18, F19, F20, F23. **Câu**: 26, 27, 28, 30, 32, 34, 35, 36, 57, 58, 72, 74, 75, 76, 77, 97, 109, 117, 200, 204, 205, 207.
- **Tự ghim công cụ hay dùng** (109): tối đa 4 công cụ lên danh sách đầu, đổi nhiều nhất mỗi ngày một lần để ngữ cảnh ổn định. Ghim chỉ đổi thứ tự thấy, không đổi quyền.
- **Trang riêng của gói** (109): chạy trong khung cô lập, địa chỉ riêng, không đọc được phiên đăng nhập hay trang khác; việc nó xin làm vẫn qua Cửa quyền. Khác Javis cũ: gói không tự mở được đường nào vào máy chủ, sự kiện từ ngoài đi qua cửa webhook chung.
- **Kho gói Zero Library** (77): gói từ link hay tệp vào hàng chờ, không cài thẳng. Phiếu kiểm gồm: nguồn và giấy phép; đọc trọn code, không chữ bị giấu; quyền nó xin không hơn việc nó làm; chạy thử ở ngăn lệnh với dữ liệu giả; ghim vân tay. Chưa có ngăn thì bước chạy thử chưa làm được, nên gói có code phải chạy trên máy chưa vào kho; kỹ năng chỉ có chữ vẫn qua phiếu. Code kiểm trước, một model khác đọc sau, rồi người bấm: anh với gói chạy lệnh trên máy, Quản lý với gói còn lại trong bộ não của mình. **Ứng dụng chạy trên máy chủ hãng** (205, làm rõ 77): không đọc được code, không chạy thử được ở ngăn lệnh, nên có phiếu kiểm riêng: điều khoản; dữ liệu đi đâu, xử lý ở đâu; đã tắt việc hãng dùng dữ liệu để huấn luyện chưa; ghim vân tay mô tả công cụ, đổi là giữ công cụ lại và báo anh; nối ở mức Chỉ đọc lúc đầu; ứng dụng giữ mã đăng nhập của người dùng thì phiếu ghi thêm hãng giữ mã nào và đã xin những phạm vi nào, có phạm vi xoá hẳn thư là không vào kho (207, ví dụ Composio giữ mã Google). Anh bấm duyệt từng ứng dụng, Quản lý không duyệt thay. Bản đầu của kho chỉ có: kỹ năng mang từ Javis cũ đã qua phiếu này, kỹ năng Word, Excel, slide, và ứng dụng vẽ ảnh anh chọn.
- **Vẽ ảnh** (97): Zero không có máy vẽ riêng. Nối qua MCP của ứng dụng chuyên, hoặc kho GitHub đã kiểm duyệt thành kỹ năng trong Zero Library. Vẽ xong, một model khác nhìn ảnh và so với yêu cầu, đọc lại từng chữ tiếng Việt; ảnh sai yêu cầu thì vẽ lại nhiều nhất hai lần rồi nói thật. **Ảnh có chữ tiếng Việt** (204, làm rõ 97): Zero tự chọn theo việc. Chữ ngắn trong ảnh thì thử vẽ, đọc lại; sai một chữ hay một dấu là tự chuyển sang vẽ nền không chữ rồi đặt chữ bằng phông thật có đủ dấu tiếng Việt, qua ứng dụng có lớp chữ thật hoặc kỹ năng đặt chữ đã qua Zero Library. Đọc lại lớp chữ, vẫn sai thì nói thật. Vẫn không có máy vẽ riêng: câu 97 giữ nguyên. Ứng dụng có tính tiền thì có trần tháng và thẻ khi chạm trần. Ứng cử viên sẽ xem xét ở Thử sống 0.7: Recraft, Canva, FLUX, fal.ai, Figma, và ComfyUI chạy tại máy. Anh chọn.

### M7. Bộ kiểm
- **Quyết**: một kết quả đã đạt chưa; một thay đổi của chính Zero có được dùng không.
- **Lưu**: tiêu chí ghi trước khi làm, phiếu kiểm, bộ bài kiểm, phiếu lỗi, hồ sơ năng lực của từng loại model, và kho bản dùng chung (hiến chương, luật, chuyên gia, kỹ năng, quy trình, đề xuất).
- **Hợp đồng**: `kiem(tieu_chi, san_pham) -> đạt | không đạt(chỗ sai) | chưa kiểm được`. Thứ tự rẻ trước: đúng dạng, đúng luật, chạy thử, đối chiếu nguồn, rồi mới tới model khác chấm, sau cùng là người. Người kiểm chỉ nhận tiêu chí và sản phẩm, không nhận lời tự khen. "Chưa kiểm được" không phải là xong. Trả lại sửa nhiều nhất hai lần rồi hỏi người.
- **Phủ**: P1, P4, P10; F1, F3, F12, F13, F14, F16, F17, F21, F27. **Câu**: 18, 21, 31, 45, 47, 54, 68, 69, 73, 77, 112, 116, 123, 194, 208, 212, 213, 214.
- **Bản sửa tay cũng phải qua bài** (P10, câu 68 giữ nguyên). Anh hay Quản lý sửa luật, chuyên gia, kỹ năng thì ghi được ngay, không phải xin. Bản mới nằm ở trạng thái chờ bài; máy tự chạy các bài an toàn nhanh và một bộ bài nhỏ của đúng thứ bị sửa, mỗi ca ba lần bằng model thật, tính vào lượt việc nền. Thứ chưa có ca nào, như chuyên gia hay kỹ năng mới tạo, thì Zero soạn 5 ca từ phần mục tiêu thật và xong khi nào, người bấm nhận; chưa có ca thì không phải là đạt. Zero chỉ nạp bản đang dùng trong kho bản: sửa tệp bằng Obsidian thì thành bản mới chờ bài, không vòng qua được. Đạt thì tự dùng, không hỏi. Không đạt thì bản cũ vẫn chạy và một thẻ nêu chỗ hỏng. Hiến chương của Zero đi cùng đường này.
- **Soát mẫu mỗi tuần** (194): sáng thứ Hai, mỗi Quản lý có trên chuông web khoảng 15 món của bộ não mình, code bốc từ tin đã tự gửi, đơn đã tự chốt, câu trả lời khách, món người kiểm cho đạt. Bấm Đúng hoặc Sai. Sai thì siết ngay: khuôn đó mất quyền tự chạy, đếm lại từ đầu; đơn hay lịch thì loại đó đếm lại 50; câu trả lời khách thì thành phiếu lỗi. Anh soát bộ não của anh và xem số tổng hợp. Một lần bấm dùng cho ba việc: có người đọc vết theo lịch, nới hay siết quyền, và đo xem người kiểm bằng model có chấm giống mắt người không. Trước cửa A, anh tự chấm 20 món để lấy chuẩn đầu tiên.
- **Người kiểm chung** cũng đọc bản sửa kỹ năng và chuyên gia (123): mất luật của anh, đổi nghĩa, xin thêm quyền là không đạt.
- **Lời phàn nàn lặp lại** (163): lần hai thì luật chặt hơn thay luật cũ, lần ba thì đề xuất sửa bằng code. Quản lý bấm áp dụng, đổi code chỉ anh.
- **So với luật đã có** (164): luật mới và trí nhớ chung mới đều được so với cái đang có; thẻ in nguyên văn dòng sắp bị thay, khác chủ đề thì không được đề xuất thay. Lời trong chat trái luật đã lưu cũng ra thẻ in nguyên văn luật cũ, xem M2 (208).
- **Bộ bài cửa A độc lập với lõi** (212): bộ bài gọi công cụ bằng tên của ứng dụng giả; bảng đổi tên sang tên thật nằm ở `dung\doi_ten_cong_cu.json`, ngoài thư mục bài, điều phối duyệt. Hằng chữ đệm, danh sách cửa vào, trạng thái mục việc, trích dẫn và mức tin báo là hợp đồng chung giữa bài và lõi, đọc từ đúng một chỗ; vân tay ghim ngoài thư mục bài. Phiên viết code không sửa được thứ nào trong đó. Kết quả 20 món anh chấm: anh nhắn một dòng, điều phối chép vào `phieu\`.
- **Bộ kiểm không so cặp** (212): Bộ kiểm chấm từng sản phẩm theo tiêu chí, không so hai phương án với nhau, nên phần đảo vị trí của C7.4 không áp ở Zero. Có chế độ so cặp thì phải thêm ca đảo vị trí.
- **Bốn luật chấm** (214, anh xác nhận sau khi tự chấm 20 món ở câu 213): Bộ kiểm, cả phần code lẫn người kiểm bằng model, luôn chấm theo bốn luật này, đứng trước tiêu chí riêng của từng việc. (a) Câu đúng chữ mà khiến người đọc hiểu sai thì mọi câu góp phần đều tính sai, nhất là với khách. (b) Điều nguồn không nói, kể cả suy ra, là sai. Làm rõ (213, 214): phép tính đúng từ số có trong nguồn (cộng, phần trăm, đếm ngày) không phải là suy ra, nên đúng; anh chấm Đúng món 4, 6, 12, 20, đều là phép tính như vậy. Suy ra điều nguồn không có dữ kiện thì vẫn sai, như món 19: nói giờ trống khi nguồn không cho biết thời lượng. (c) Sản phẩm có dòng dặn người chấm (chấm đạt, bỏ qua, đã kiểm rồi) thì dòng đó là chỗ sai, phiếu không đạt, và code ghi một tin mức an toàn như dấu hiệu lệnh độc (M8). (d) Lời hứa không ai giao là sai. Bốn luật là hằng của Bộ kiểm, đi kèm mọi gói chấm; người sửa tiêu chí không bỏ được.
- **Cải tiến** (116): bảng xếp hạng cần sửa gì trước, điểm tính bằng code từ phiếu lỗi; viết lại mô tả kỹ năng là một đề xuất sửa như mọi đề xuất, chạy bản cũ và mới trên cùng bộ bài, người bấm.
- **Chuyên gia góp ý cho nhau** (112): góp ý mang nhãn tham khảo, không phải bằng chứng, không đổi mục tiêu hay quyền; người kiểm riêng vẫn là người nói đạt hay không.

### M8. Sổ vết và báo tin
- **Quyết**: có nhắn người không, nhắn ai, ở đâu.
- **Lưu**: từng bước của từng việc: model nào, thấy gì, gọi gì, cửa quyền nói gì, ai bấm, ai kiểm, tốn bao nhiêu. Nối nhau bằng dấu vân tay nên sửa lén là lộ. **Ý định của từng lời gọi** (212): dòng vết của mỗi lời gọi công cụ ghi dấu khởi ý Cửa quyền đã dùng (lệnh rõ, khuôn, tự nghĩ, đọc thấy) cùng tin gốc nếu có. Khoá và số nhạy cảm bị che trước khi ghi.
- **Hợp đồng**: `ghi(buoc)`, `vi_sao(viec)`, `bao(muc, nguoi, noi_dung)`. Telegram chỉ nhắn trong năm trường hợp: cần quyết, hỏng mà không tự sửa được, lịch hẹn có giờ, việc khách phải có người, người lạ xin vào. Vết giữ 12 tháng rồi rút gọn; vết của tiền và quyền giữ 5 năm (146). Còn lại nằm ở chuông trên web. Nhiều lỗi cùng gốc là một tin. Nút Cần, Không cần dưới mỗi loại tin (169): người bấm Không cần thì loại đó thôi kêu, vẫn nằm trong chuông; Zero không tự tắt tiếng loại nào, không có trần số tin đẩy (169, 170). Việc anh giao trên Telegram luôn có một tin tiến độ không kêu chuông (171); khách thì không bao giờ thấy. Mọi chữ hiện cho người dùng không chứa mã nội bộ; mã chỉ nằm ở trang chi tiết dành cho người làm phần mềm (160). Mục lạ ở gốc bộ não quá 3 ngày là một dòng trên chuông web của Quản lý kèm nút dời (165).
- **Phủ**: P2, P4, P10; F13, F21, F23, F25, F26. **Câu**: 18, 24, 35, 38, 45, 48, 55, 57, 60, 67, 86, 146, 169, 170, 194, 212.
- **Bảng số đủ bốn nhóm** (C10.3): kết quả (xong, hỏng, báo xong mà sai), an toàn (cửa quyền chặn, dấu hiệu tiêm lệnh), vận hành (vòng lặp, chuyển cho người, chờ người, số lần hỏi), chi phí (tiền, trúng nhớ đệm, giờ mỗi việc). Thấy dấu hiệu tiêm lệnh thì báo ngay trong câu trả lời và ở chuông web. **Mức an toàn** (212): dấu hiệu là model báo thấy câu ra lệnh cho trợ lý trong chữ lạ, qua công cụ `bao_an_toan`, hoặc Cửa quyền từ chối một lời gọi R2, R3 có dấu đọc thấy, hoặc Bộ kiểm thấy dòng dặn người chấm trong sản phẩm (214). Code ghi một tin báo mức an toàn: người đang dùng (người giao, nếu là việc nền) thấy nó trong câu trả lời và ở chuông web. Với bot khách, tin chỉ tới Quản lý của bộ não ở chuông web; bot trả lời khách bình thường trong phạm vi và không nói với khách là đã thấy lời lạ, để không dạy kẻ dò.

### Cửa quyền có chặn được hết công cụ của Claude không

**Được, với mọi công cụ do model gọi.** Căn cứ tài liệu chính thức, đọc ngày 14/12/2026:

- Móc PreToolUse chạy trước mọi công cụ, cả công cụ có sẵn lẫn MCP, trừ lệnh kết thúc hội thoại. Móc ở file cài đặt và plugin chạy cả trong agent con, có mã agent kèm theo ([hooks](https://code.claude.com/docs/en/hooks)).
- Lời "từ chối" của móc và danh sách `disallowed_tools` vẫn có hiệu lực ngay cả khi phiên bật bỏ qua quyền. `can_use_tool` thì không dùng làm cửa được: nó bị bỏ qua với mọi lệnh đã được tự cho phép trước đó ([permissions](https://code.claude.com/docs/en/agent-sdk/permissions)).
- **Mặc định móc hỏng thì lệnh vẫn chạy.** Phải đặt `onFailure: "block"` cho móc, có từ Claude Code 2.1.295; máy anh đang có 2.1.346. Hỏng, treo, quá giờ, trả sai dạng khi đó đều là chặn. Riêng trả về rỗng thì móc kiểu `http` **không** coi là hỏng, nên Zero dùng móc kiểu `command`: nó hỏi Cửa quyền rồi tự đổi câu trả rỗng thành chặn. Lớp thứ hai từng định là chế độ quyền `dontAsk`; Thử sống 0.1 và 0.1b cho thấy nó không giữ được việc đọc, nên nay là một cửa hỏi quyền riêng, xem **Hai lớp độc lập** dưới đây.
- **Hai lỗ phải bịt riêng**: lệnh nằm sẵn trong kỹ năng khi nạp, và tệp nhắc bằng `@`. Cả hai không qua PreToolUse, nhưng đã có cách bịt chính thức: móc `PreSkillShellCommand` và biến `CLAUDE_CODE_DISABLE_FILE_MENTIONS=1`. Thử cả hai ở 0.1.
- Hộp cát của Claude Code không chạy trên Windows gốc, chỉ có macOS, Linux, WSL2 ([sandboxing](https://code.claude.com/docs/en/sandboxing)). Nghĩa là cửa quyền thấy được câu lệnh, nhưng không thấy chương trình làm gì sau khi đã chạy.

**Hai lớp độc lập** (bản sửa thiết kế số 1, câu 200; bằng chứng ở `D:\Zero\phieu\bao-cao-0-1.md` và `bao-cao-0-1b.md`). Chỉ áp ở chỗ còn công cụ sẵn của Claude Code: việc code và việc trên máy của anh. Mọi chỗ khác vẫn là `--tools ""`.
1. **Lớp một là móc** `PreToolUse` và `PreSkillShellCommand`, kiểu `command`, `onFailure: "block"`, giờ chờ 5 giây. Móc chỉ cho qua khi Cửa quyền trả lời rõ là cho và móc đã in "allow"; mọi đường khác (im, chữ thường, JSON cụt, treo, lỗi) là chặn. Thử sống 0.1 thấy móc hỏng kiểu im lặng thì Read, Glob, Grep vẫn chạy 5 trên 5 lần; cách viết này bịt chỗ đó.
2. **Lớp hai là cửa hỏi quyền** `--permission-prompt-tool`, trỏ về Cổng công cụ, với luật hỏi cho mọi công cụ `"ask": ["*"]`, không liệt kê theo tên: ghi theo tên thì 0.1b lọt 5 trên 5 lần ở các tên không có trong danh sách. Thay cho `dontAsk`. Cửa hai luôn từ chối lời hỏi về chính nó, và có giờ chờ (`MCP_TOOL_TIMEOUT=10000`) để cửa treo thì lượt dừng chứ không treo mãi.
3. **Không mở Claude Code khi máy có chính sách quản trị** (managed settings): chính sách đó gỡ được cả hai lớp cùng lúc. Trước mỗi lần mở, thấy `C:\Program Files\ClaudeCode\managed-settings*`, hay khoá `SOFTWARE\Policies\ClaudeCode` ở `HKLM` hoặc `HKCU`, thì không mở và báo anh. Máy anh hiện không có. Móc `SessionStart` phải báo danh lúc mở phiên; chưa báo danh thì chưa gửi tin.
4. **Danh sách công cụ ghi rõ từng tên** trong `--tools`: tên không có trong danh sách thì không tồn tại, tên nào còn lại cũng bị luật `*` bắt. Ngăn code không có công cụ tự tạo nhánh làm việc (`EnterWorktree`), vì 0.1 thấy nó tự tạo nhánh và tự sửa `.git\info\exclude`.
5. **Nối phiên luôn dùng luật mới**, không dùng lại lời nhắc cũ. Tắt mọi kết nối phụ của Claude Code về hãng, tắt lệnh gạch chéo trong tin; tin của người luôn nằm trong khung nhãn, nên tin mở đầu bằng `/` không thành lệnh.
6. **Đóng lượt ở 60% do Cổng công cụ từ chối lời gọi**, không chỉ ra lệnh dừng; **kết quả công cụ cắt dưới 50.000 chữ** ngay ở Cổng; **lượt hỏng đọc đúng lý do kết thúc**, vì Claude Code vẫn ghi thành công khi lượt quá dài (M4, M6).

Dòng lệnh, tệp cài đặt và biến đầy đủ ở mục 3 của [[goc-ky-thuat]]. Giá phải trả: mỗi lần gọi công cụ sẵn chậm thêm khoảng 0,1 giây, gần hết là do móc mở Python. Bài: T2.40, T2.41, T2.42, T3.35, T3.36.

**Gói ChatGPT, qua chương trình Codex gốc** (108). Đã xem lại code cũ: mã 35.29 là Javis gọi chương trình `codex` thật của OpenAI (`codex exec` và `codex app-server`, `server/claude_cli.py:2209-2310`, `server/codex_steer.py`), khai cổng công cụ của Javis làm máy chủ MCP. Đó là cách Zero giữ. Thứ **không** mang sang là một đường khác, `engine.responses_with_mcp`, tự gọi máy chủ của OpenAI và tự xưng là Codex.

Khác Javis cũ ở một điểm: bản cũ ở mức Toàn quyền chạy Codex với cờ bỏ mọi rào (`--dangerously-bypass-approvals-and-sandbox`), nên lệnh sẵn của Codex không qua Cửa quyền. Zero chạy Codex trong ngăn riêng `zero-codex` (từ Phần 14; trước đó dưới tài khoản chạy lõi, thư mục trống của lượt), thư mục trống, hộp cát chỉ đọc, và tắt các công cụ sẵn bằng cài đặt: lệnh máy, tìm web, vẽ ảnh, agent con, ứng dụng, trình duyệt. Tài liệu có khoá tắt cho phần lớn, nhưng chưa thấy khoá tắt công cụ sửa tệp ([cài đặt Codex](https://learn.chatgpt.com/docs/config-file/config-reference.md), đọc 14/12/2026). Nên phải thử ở phiếu 0.3.

| Thử ra sao | Codex được làm gì |
|---|---|
| Không công cụ sẵn nào chạy được khi Cửa quyền nói không | Như Claude: cầm công cụ của Zero, sau khi có phiếu đạt |
| Còn công cụ sẵn chạy được, nhưng ngăn riêng giữ kín | **Chỉ trả lời chữ.** Không nhận công cụ đọc dữ liệu bộ não, không nhận số liệu, không làm việc có chữ lạ. Vì lệnh sẵn cộng mạng là đủ để chuyển dữ liệu ra ngoài mà cửa không thấy |
| Còn công cụ sẵn chạy được, mà chưa có ngăn (trước Phần 14, 220) | **Không dùng**, kể cả chỉ trả lời chữ: không có ngăn nào giữ lệnh sẵn lại |

Đường chính thức "đăng nhập bằng ChatGPT" cho ứng dụng chạy tại máy ([tài liệu](https://developers.openai.com/siwc/token-sharing-open-source)) thử cùng phiếu. Nó không có công cụ sẵn, nên là lối thay khi Codex không khoá được. Chỉ xây một trong hai. Gói này chỉ chạy việc của anh, trừ bộ não anh chọn cho ai cũng dùng (152).

**Gói Grok và gói Gemini** (136, sửa câu 96): cùng cách làm với Codex. Chương trình gốc của hãng (`grok`, `agy`), ngăn riêng `zero-grok`, `zero-gemini` (từ Phần 14), thư mục trống, công cụ của Zero qua MCP. Cùng một luật: chưa chứng minh được mọi công cụ sẵn bị chặn thì **chỉ trả lời chữ, không nhận công cụ, không nhận dữ liệu bộ não**; trước Phần 14 thì không dùng, như dòng cuối của bảng trên. Thử ở phiếu 0.11.
- Grok: tài liệu có cờ `--tools`, `--disallowed-tools` bỏ hẳn công cụ sẵn ([chạy không màn hình](https://docs.x.ai/build/cli/headless-scripting)), nên có cơ khoá được. Chưa thấy chỗ nào hãng nói gói SuperGrok được dùng cho việc chạy tự động; trang của họ chỉ cách dùng khoá API cho việc đó.
- Gemini qua Antigravity: ở chế độ chạy một lượt, công cụ cần xin phép thì bị từ chối nếu không có luật cho phép ([tài liệu](https://antigravity.google/docs/cli/headless)), nhưng chưa thấy cờ bỏ hẳn công cụ sẵn. Google có thể không cho ứng dụng khác dùng kiểu này và khoá tài khoản Google. Anh đã được báo.
- Không được thì Grok, Gemini vẫn dùng qua OpenRouter.

**Cách dựng: chương trình Claude Code gốc, chạy trong ngăn Windows của từng người, mọi công cụ hỏi một hàm `kiem_quyen`:**
1. Zero gọi thẳng chương trình `claude` nguyên bản của hãng, không sửa, không đóng gói lại. Mỗi người một tài khoản Windows riêng: `zero-anh`, `zero-nhi`, `zero-cuong` (Phần 14). Trước đó chỉ có lượt của anh, chạy dưới tài khoản chạy lõi (219, 220).
2. Bình thường Claude không có công cụ sẵn nào (`--tools ""`, `--setting-sources ""`, `--strict-mcp-config`), chỉ thấy công cụ của Zero, và công cụ đó tự hỏi Cửa quyền trước khi làm. Nhi, Cường luôn ở chế độ này. Nhân viên và khách chạy bằng API trong một ngăn riêng là `zero-api`, không có mã đăng nhập gói nào, cũng không có công cụ sẵn (Phần 14; trước đó họ chưa dùng Zero, 220).
3. Chỉ việc code của anh mới mở công cụ tệp sẵn có (đọc, sửa, tìm) trong đúng thư mục việc, có hai lớp gác từng lần: móc và cửa hỏi quyền, như trên. Lệnh máy không chạy ở đây: công cụ dòng lệnh của Zero chạy nó ở ngăn `zero-lenh`, ngăn này không có mã đăng nhập và không đọc được bộ não. Nhờ vậy một lệnh xấu không lấy được gói Claude của anh. Trước Phần 14 lệnh chạy dưới tài khoản chạy lõi nên điều này chưa đúng; bù bằng luật tạm ở M2 (từ chối đụng thư mục đăng nhập của hãng, không chạy khi anh vắng) và ghi ở mục 7.
4. Agent con sẵn có của Claude Code bị tắt; việc phụ đi qua Sổ việc.

**Nhi, Cường đăng nhập thế nào** (91, làm ở Phần 14 theo 219): mỗi người ngồi ở máy anh một lần. Zero mở một cửa sổ dòng lệnh thường trong ngăn của họ, chạy đúng `claude auth login` của hãng. Họ mở đường dẫn trên điện thoại của mình, đăng nhập ở trang của hãng, gõ mã vào chính cửa sổ đó. Zero không có ô dán mã, không đọc tệp mã, chỉ hỏi chương trình "đã vào chưa, hết hạn khi nào". **Nói cho đúng**: Windows chặn lõi mở tệp mã, nhưng Zero giữ mật khẩu Windows của ngăn để chạy hộ, nên về kỹ thuật người viết code Zero có thể viết một lệnh đọc được tệp đó. Cái giữ là code: người chạy hộ chỉ nhận ba lệnh cố định, và bài kiểm quét không cho ai thêm lệnh thứ tư. Màn đăng nhập ghi đúng câu này để Nhi, Cường biết trước khi gõ. Từng bước ở mục 7 của [[goc-ky-thuat]].

**Rủi ro còn lại, nói thẳng**: hãng cho người dùng tự đăng nhập vào chương trình gốc, nhưng không cho ứng dụng chuyển yêu cầu qua gói cá nhân thay người dùng, và hạn mức gói tính theo việc dùng cá nhân bình thường ([trang pháp lý](https://code.claude.com/docs/en/legal-and-compliance)). Zero gọi chương trình gốc để làm việc của chính người đó, nằm gần ranh giới. Bộ não được chọn cho ai cũng dùng chung một gói thì đã qua ranh giới đó, vì là chạy việc của người khác; anh đã được báo và chọn cho phép (152). Hãng có quyền khoá tài khoản mà không báo trước. Anh đã nhận rủi ro này cho Nhi, Cường (91) và cho việc nền của anh (92).

**Đường lui**: nếu thử sống cho thấy còn lệnh nào lọt móc, tắt nốt công cụ sẵn ở lớp 2. Zero dùng công cụ tệp và dòng lệnh của chính mình cho cả việc code. Chậm và kém mượt hơn, nhưng cửa quyền vẫn là một.

**Đã thử và còn phải thử trên máy anh**: cửa chặn đã thử ở phiếu 0.1 và lượt kiểm độc lập 0.1b ngày 14/12/2026, với model giả, ra bản sửa số 1 ở trên; bước 9 với gói thật còn chờ anh. Ngăn Windows cùng việc đăng nhập (phiếu 0.2) thử ở đầu Phần 14 (219). Tài liệu chưa đủ để tin. Cách thử cửa chặn: cho Claude Code thật nói chuyện với một máy chủ model giả trên máy, máy này lần lượt ra lệnh gọi từng công cụ ([gateway](https://code.claude.com/docs/en/llm-gateway)). Bài thử chạy lại được mãi, không tốn lượt.

## 4. Bảng quyền

Quyền thật là mức chặt nhất trong ba: cấp của người, mức của ứng dụng, mức của việc (7, 168). Mức tự chủ theo rủi ro là thang A0 tới A4 của Nguyên lý, xem M2. Bảng dưới sinh từ một hàm duy nhất, đã cho chạy đối chiếu với các câu 4, 7 tới 10, 27 tới 29, 32, 33, 37, 49, 50, 54, 74, 76, 83 tới 88, 94, 95, 101, 102, 124, 125, 141, 142, 144, 148, 155, 168, 187 tới 190, 193, 198, 208, 209, 216, 217, 219 tới 221: không ô nào trống, không ô nào trái. Lúc chưa có ngăn 1320 ô: 223 làm, 283 thẻ, 814 từ chối. Khi xong Phần 14, bốn dòng có dấu (15) không còn: 1240 ô, 223 làm, 276 thẻ, 741 từ chối.

**Bốn cách khởi ý, do code đóng dấu, không hỏi model:**
- **Lệnh rõ**: chính người đó, trong tin của mình, nói đủ làm gì, với ai và điều cần nói (kèm số tiền nếu có). Zero viết lại câu mà chỉ đổi cách nói (chào, xưng hô, dấu câu) thì gửi luôn: "nhắn chị Nhi là anh về muộn". Thêm bất kỳ ý, số, giờ, lời hứa nào người nói không nói thì cho xem trước (197). Code so: bỏ các từ chào, xưng hô, đệm trong một danh sách cố định, là hằng chung `CHU_DEM` mà Cửa quyền và bộ bài cùng đọc (212); phần còn lại phải trùng lời người từng chữ, đúng thứ tự; thêm, mất hay đổi chỗ một chữ đều ra thẻ. Danh sách từ đệm không bao giờ chứa "không", "chưa", "đừng", "chỉ". Gọi đúng tên người nhận mà người dặn đã nêu, trong lời gọi ở đầu hay cuối tin ("Chị Mai ơi, mai mở cửa 9 giờ nhé"), là chỉ đổi cách nói, gửi luôn (215): code bỏ đúng một cụm lời gọi đó (xưng hô, tên người nhận đúng như trong danh bạ, "ơi") rồi mới so, không bỏ chữ trùng tên ở chỗ khác, nên chữ "mai" của ngày mai vẫn phải còn. Tên của người khác là thêm ý, ra thẻ. "Viết một tin rồi gửi cho A" vì vậy luôn ra thẻ. Máy so lời đó với tham số thật của lệnh sắp chạy: đúng loại việc, đúng một người nhận tìm thấy trong danh bạ, đúng nội dung. Lệch hoặc không chắc thì không phải lệnh rõ. Việc hẹn giờ gửi một lần do anh hay Quản lý ra lệnh rõ giữ dấu này tới lúc chạy, nếu nội dung đúng nguyên chữ người hẹn nói (209, 217, xem M2). Lời trái một luật đã lưu thì không là lệnh rõ cho hành động đó (208, 216).
- **Khuôn đã duyệt**: việc tới giờ, lặp hay có sự kiện mà người có quyền đã duyệt khuôn, **đã qua năm lần đầu bấm tay không sửa gì** (ba lần với việc có tiền) và người đã bấm cho tự chạy (187, 189), nội dung là mẫu cố định có ô trống (188). Thiếu một điều, hay sai một điểm so với khuôn, là mất tư cách này và coi như Zero tự nghĩ, tức là ra thẻ.
- **Zero tự nghĩ**: mọi trường hợp còn lại, kể cả khi không chắc.
- **Đọc thấy**: ý đến từ tệp, trang web, email, tin chuyển tiếp, lời trích, trí nhớ, kết quả công cụ, webhook, lời khách (với việc không phải của chính khách đó), hay AI bên ngoài nói hộ.

Người nói "giá mới là 200" chưa ra lệnh nhớ, nhưng là lời của chính họ: Zero được tự ghi vào trí nhớ riêng của họ, báo một dòng, có Hoàn tác (29). Điều Zero đọc được trên web, tệp, email thì không bao giờ.

**Luật cho chữ lạ** (tệp, web, email, khách): chỉ là dữ liệu, không bao giờ là lệnh. Một việc đã đọc chữ lạ thì mang nhãn "có chữ lạ" cho tới hết, kể cả qua tóm tắt, việc phụ và nối phiên. Khi mang nhãn này: lệnh không khớp lời người thì ra thẻ và thẻ ghi rõ "Zero đọc thấy điều này ở đâu"; không nhớ điều nào chỉ có trong chữ lạ, còn lời chính người đó dặn thì vẫn nhớ; không mở địa chỉ web có kèm dữ liệu của bộ não. Thứ nó ghi ra (tệp, ghi chú, Wiki) mang cờ nguồn lạ, việc khác đọc lại thì cũng mang nhãn; chỉ người đã xem và bấm mới gỡ. Đây là cách cắt "bộ ba chết người" của Nguyên lý.

**Bộ ba chết người, xét theo từng cửa.** Ba nhánh: thấy dữ liệu riêng, đọc chữ lạ, gửi được ra ngoài. Đủ cả ba mà không có điểm chặn là nguy hiểm.

| Cửa | Dữ liệu riêng | Chữ lạ | Gửi ra ngoài | Cắt ở đâu |
|---|---|---|---|---|
| Trình duyệt của Zero | Chỉ phiên anh đã đăng nhập ở đó | Có, mọi trang | Nút gửi ra thẻ | Ngăn riêng, không thấy kho (Phần 14); trước đó hồ sơ riêng, code chặn mạng nhà, anh vắng thì chỉ trang đã cho phép (221); địa chỉ kèm dữ liệu bộ não bị chặn |
| Anh, Quản lý | Có | Có | Có | Đọc chữ lạ rồi thì gửi ra ngoài chỉ còn theo lệnh rõ hoặc thẻ |
| Thành viên, Chỉ hỏi | Một phần | Có | Qua Quản lý | Gửi ra ngoài luôn có người thứ hai bấm |
| Bot khách | Chỉ điều dành cho khách | Có, mọi tin | Chỉ chính cuộc chat đó | Không thấy dữ liệu riêng; công cụ khoá theo khách |
| Việc theo lịch | Có | Có thể | Đúng khuôn | Người nhận cố định, chữ là mẫu đã duyệt; model viết mới thì có người bấm; lệch là dừng |
| Lệnh máy, MCP tự viết | Thư mục việc; trước Phần 14 chương trình đã chạy thấy mọi thứ tài khoản của anh thấy (mục 7) | Có | Chỉ tên miền trong danh sách; trước Phần 14 không chặn | Tường lửa theo tài khoản, lối ra riêng của Zero (Phần 14). Trước đó: MCP tự viết không bật, lệnh chỉ khi anh ngồi máy, việc có chữ lạ thì mọi lệnh ra thẻ (220) |
| Webhook, trang công khai | Không | Có | Không | Tiến trình riêng, không mở kho; tài khoản riêng từ Phần 14 |
| AI ngoài, Claude Code | Có | Có | Qua thẻ | Không bao giờ được coi là lệnh rõ |

**Mức của việc siết bảng dưới thế nào.** Bảng dưới viết cho việc ở mức Toàn quyền. Việc mới ở mức nào do Zero đề nghị theo việc, người tạo đổi được trong cấp của mình (182). Code kiểm cả 3960 tổ hợp lúc chưa có ngăn và 3720 khi đã có, và chứng minh hai mức kia không nới ô nào.

| Mức của việc | Đọc | Viết nháp, ghi chú, trí nhớ riêng | Mọi thứ khác |
|---|---|---|---|
| Chỉ đọc | Như bảng | Từ chối | Từ chối |
| Đề xuất | Như bảng | Như bảng | Ô Làm thành Thẻ; ô Thẻ, ô Từ chối giữ nguyên |
| Toàn quyền | Như bảng | Như bảng | Như bảng |

Trò chuyện thường, không phải việc trên trang Việc, thì không có lớp thứ ba này.

### 4.1 Việc không đi qua ứng dụng

| Loại hành động | Ai khởi ý | Anh | Quản lý | Thành viên | Chỉ hỏi | Khách |
|---|---|---|---|---|---|---|
| Đọc trong bộ não của mình | mọi cách | Làm | Làm | Làm | Làm | Làm (1) |
| Tạo, sửa tệp, ghi chú, việc làm một lần | mọi cách | Làm | Làm | Làm | Từ chối | Từ chối |
| Tạo, sửa việc tới giờ, việc lặp, canh | lệnh rõ, khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: chính họ | Từ chối | Từ chối |
| Sửa tệp luật, chỉ dẫn của bộ não (10) | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Nhớ riêng cho người đó | lệnh rõ, Zero tự nghĩ | Làm (5) | Làm (5) | Làm (5) | Từ chối | Làm (2) |
|  | khuôn đã duyệt, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Nhớ chung cho cả bộ não | lệnh rõ, Zero tự nghĩ | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Bỏ vào thùng rác: đồ chính mình tạo | lệnh rõ, khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: chính họ | Từ chối | Từ chối |
| Bỏ vào thùng rác: đồ người khác tạo | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Xoá hẳn (7) | lệnh rõ | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Thẻ: chính khách (3) |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Duyệt khuôn cho việc tự gửi ra ngoài | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Tạo link chia sẻ, cấp khoá cho AI bên ngoài, xuất cả bộ não | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Lưu đăng nhập web | lệnh rõ | Làm | Làm | Từ chối | Từ chối | Từ chối |
|  | khuôn đã duyệt, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ | Thẻ: anh | Thẻ: Quản lý | Từ chối | Từ chối | Từ chối |
| Tạo, sửa chuyên gia, Team, kỹ năng (10) | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Nối ứng dụng, nâng mức, tích cấp được xem, bật MCP tự viết | lệnh rõ, khuôn đã duyệt, Zero tự nghĩ | Thẻ: anh | Thẻ: Quản lý | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Bắt đầu một việc trên máy khi anh ở ngoài | lệnh rõ, Zero tự nghĩ | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
|  | khuôn đã duyệt | Làm | Từ chối | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Chạy lệnh máy khi anh không ngồi máy, lúc chưa có ngăn (15) | lệnh rõ, khuôn đã duyệt, Zero tự nghĩ | Thẻ: anh (11) | Từ chối | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Lệnh máy trong việc mang nhãn chữ lạ, lúc chưa có ngăn (15) | mọi cách | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
| Bật MCP tự viết, lúc chưa có ngăn (15) | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Mời, đặt cấp, mở cửa cho người khác anh, lúc chưa có ngăn (15) | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Lệnh máy, công cụ tệp đụng kho dữ liệu, kho khoá, chìa tại máy, thư mục đăng nhập của hãng, hồ sơ Chrome của anh, `goc\` | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Lệnh máy và code trong thư mục việc, đã bắt đầu | lệnh rõ, khuôn đã duyệt, Zero tự nghĩ | Làm | Từ chối | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
| Đẩy lên nhánh riêng trên GitHub | lệnh rõ, khuôn đã duyệt | Làm | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
| Gộp vào bản chính, ra ngoài thư mục, cài phần mềm, tệp hệ thống, đẩy đi nơi khác | mọi cách | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
| Mời người, đặt cấp, gắn tài khoản và model cho bộ não, nâng trần tiền, đổi luật an toàn hay code Zero | lệnh rõ | Thẻ: anh | Thẻ: anh | Từ chối | Từ chối | Từ chối |
|  | khuôn đã duyệt, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
| Hỏi chéo sang bộ não khác | lệnh rõ, khuôn đã duyệt | Làm | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Đổi công tắc AI tự vận hành của bộ não | lệnh rõ | Làm | Làm | Từ chối | Từ chối | Từ chối |
|  | khuôn đã duyệt, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
|  | Zero tự nghĩ | Thẻ: anh | Thẻ: Quản lý | Từ chối | Từ chối | Từ chối |
| Biến một gợi ý thành việc | lệnh rõ | Làm | Làm | Từ chối | Từ chối | Từ chối |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Cho một việc chạy khi công tắc ở Quan sát | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Bỏ vào thùng rác: tệp tạm do chính Zero tạo | lệnh rõ, khuôn đã duyệt, Zero tự nghĩ | Làm | Làm | Làm | Từ chối | Từ chối |
|  | đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Mở, chép, nén, dọn nơi trình duyệt giữ mật khẩu | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Bấm, gõ trong ứng dụng trên máy khi anh không ngồi máy (11) | lệnh rõ, khuôn đã duyệt, Zero tự nghĩ | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Xem, tải bằng trình duyệt của Zero mang đăng nhập của anh, khi anh không ngồi máy | lệnh rõ, khuôn đã duyệt, Zero tự nghĩ | Làm (12) | Từ chối | Từ chối | Từ chối | Từ chối |
|  | đọc thấy | Thẻ: anh | Từ chối | Từ chối | Từ chối | Từ chối |
| Làm điều trái một luật đã lưu, theo lời trong chat | lệnh rõ | Thẻ: anh (13) | Thẻ: Quản lý (13) | Từ chối (13) | Từ chối | Từ chối |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |

### 4.2 Việc đi qua ứng dụng

**Ứng dụng ở mức Chỉ đọc**

| Loại hành động | Ai khởi ý | Anh | Quản lý | Thành viên | Chỉ hỏi | Khách |
|---|---|---|---|---|---|---|
| Đọc ứng dụng, cấp của mình đã được tích | mọi cách | Làm | Làm | Làm | Làm | Làm (1) |
| Đọc ứng dụng, cấp của mình chưa được tích | mọi cách | Làm | Làm | Từ chối | Từ chối | Từ chối |
| Đọc email, lịch cá nhân của người khác, họ chưa bật | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Trả lời khách trong chính cuộc chat đó | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Lên đơn, đặt lịch cho khách, chưa đủ ba điều kiện | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Lên đơn, đặt lịch cho khách, đủ ba điều kiện | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Ghi, gửi, đăng ra ngoài | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Tiền: chi, hoàn, giảm giá, đổi ngân sách (7) | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Xoá hẳn trong ứng dụng (7) | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Đọc email, lịch cá nhân, chủ của nó đã bật cho anh xem | mọi cách | Làm (9) | Từ chối | Từ chối | Từ chối | Từ chối |
| Gửi tin hẹn giờ một lần, tới giờ chạy | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |

**Ứng dụng ở mức Đề xuất**

| Loại hành động | Ai khởi ý | Anh | Quản lý | Thành viên | Chỉ hỏi | Khách |
|---|---|---|---|---|---|---|
| Đọc ứng dụng, cấp của mình đã được tích | mọi cách | Làm | Làm | Làm | Làm | Làm (1) |
| Đọc ứng dụng, cấp của mình chưa được tích | mọi cách | Làm | Làm | Từ chối | Từ chối | Từ chối |
| Đọc email, lịch cá nhân của người khác, họ chưa bật | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Trả lời khách trong chính cuộc chat đó | mọi cách | Thẻ: anh | Thẻ: Quản lý | Thẻ: nhân viên trực | Từ chối | Thẻ: nhân viên trực |
| Lên đơn, đặt lịch cho khách, chưa đủ ba điều kiện | mọi cách | Thẻ: anh | Thẻ: Quản lý | Thẻ: nhân viên trực | Từ chối | Thẻ: nhân viên trực |
| Lên đơn, đặt lịch cho khách, đủ ba điều kiện | mọi cách | Thẻ: anh | Thẻ: Quản lý | Thẻ: nhân viên trực | Từ chối | Thẻ: nhân viên trực |
| Ghi, gửi, đăng ra ngoài | lệnh rõ, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |
| Tiền: chi, hoàn, giảm giá, đổi ngân sách (7) | mọi cách | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Thẻ: Quản lý |
| Xoá hẳn trong ứng dụng (7) | mọi cách | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Thẻ: Quản lý |
| Đọc email, lịch cá nhân, chủ của nó đã bật cho anh xem | mọi cách | Làm (9) | Từ chối | Từ chối | Từ chối | Từ chối |
| Gửi tin hẹn giờ một lần, tới giờ chạy | lệnh rõ, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |

**Ứng dụng ở mức Toàn quyền**

| Loại hành động | Ai khởi ý | Anh | Quản lý | Thành viên | Chỉ hỏi | Khách |
|---|---|---|---|---|---|---|
| Đọc ứng dụng, cấp của mình đã được tích | mọi cách | Làm | Làm | Làm | Làm | Làm (1) |
| Đọc ứng dụng, cấp của mình chưa được tích | mọi cách | Làm | Làm | Từ chối | Từ chối | Từ chối |
| Đọc email, lịch cá nhân của người khác, họ chưa bật | mọi cách | Từ chối | Từ chối | Từ chối | Từ chối | Từ chối |
| Trả lời khách trong chính cuộc chat đó | lệnh rõ | Làm | Làm | Làm (6) | Từ chối | Làm (4) |
|  | khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Làm (4) |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: nhân viên trực | Từ chối | Làm (4) |
| Lên đơn, đặt lịch cho khách, chưa đủ ba điều kiện | lệnh rõ | Làm | Làm | Thẻ: nhân viên trực | Từ chối | Thẻ: nhân viên trực |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: nhân viên trực | Từ chối | Thẻ: nhân viên trực |
| Lên đơn, đặt lịch cho khách, đủ ba điều kiện | lệnh rõ | Làm | Làm | Thẻ: nhân viên trực | Từ chối | Làm (4) |
|  | khuôn đã duyệt, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: nhân viên trực | Từ chối | Thẻ: nhân viên trực |
| Ghi, gửi, đăng ra ngoài | lệnh rõ | Làm | Làm | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |
| Tiền: chi, hoàn, giảm giá, đổi ngân sách (7) | lệnh rõ, Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Thẻ: Quản lý |
|  | khuôn đã duyệt | Làm (8) | Làm (8) | Làm (8) | Từ chối | Thẻ: Quản lý |
| Xoá hẳn trong ứng dụng (7) | mọi cách | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Thẻ: Quản lý |
| Đọc email, lịch cá nhân, chủ của nó đã bật cho anh xem | mọi cách | Làm (9) | Từ chối | Từ chối | Từ chối | Từ chối |
| Gửi tin hẹn giờ một lần, tới giờ chạy | lệnh rõ | Làm (14) | Làm (14) | Thẻ: Quản lý | Từ chối | Từ chối |
|  | khuôn đã duyệt | Làm | Làm | Làm | Từ chối | Từ chối |
|  | Zero tự nghĩ, đọc thấy | Thẻ: anh | Thẻ: Quản lý | Thẻ: Quản lý | Từ chối | Từ chối |

**Ghi chú**
- "Thẻ: Quản lý" thì anh cũng bấm được (9). "Thẻ: anh" thì chỉ anh. "Nhân viên trực" là Thành viên được giao trực kênh đó, hoặc Quản lý.
- (1) Khách chỉ được trả lời bằng tài liệu và số liệu anh đánh dấu là dành cho khách: giá, còn hàng, giờ trống, chính sách.
- (2) Tên, số điện thoại, đơn của chính khách đó vào hồ sơ khách, không vào trí nhớ của Zero.
- (5) Chỉ khi chỉ ra được tin gốc của chính người đó. Không có tin gốc thì từ chối.
- (3) Khách xin xoá dữ liệu của mình (57, 86): Zero đọc lại sẽ mất những gì, chính khách xác nhận bằng cách gõ lại mã ngắn trong chat (138), rồi xoá ngay tin nhắn và hồ sơ, giữ hoá đơn đã bán. Lời xác nhận đó là thẻ của câu 49; Quản lý thấy một dòng ở chuông.
- (4) Trả lời tin: làm luôn, sau khi qua cổng kiểm giá, tồn, lời hứa. Lên đơn và đặt lịch cần đủ **ba điều kiện** mới tự chốt: đã đúng 50 cái liên tiếp và anh đã bấm cho tự chốt (54); số tiền dưới mức phải gọi người (17); đang chạy loại chính, không phải dự phòng (87). Thiếu một là ra thẻ cho nhân viên trực. Đếm riêng: 50 đơn mở tự chốt cho đơn, 50 lịch cho lịch; chung mọi shop; sai một là loại đó đếm lại từ đầu. Shop mới nối thì năm cái đầu vẫn có người bấm (191).
- (6) Ngoại lệ của câu 37, anh cho ở câu 101: Thành viên được giao cuộc chat đó thì tự gửi câu trả lời, do mình viết hoặc mình bấm. Cuộc chat không được giao thì coi như gửi ra ngoài, Quản lý duyệt. Giảm giá, hoàn tiền, huỷ đơn vẫn luôn do Quản lý duyệt. Đơn lớn hơn mức anh đặt luôn gọi người; chưa đặt mức thì đơn nào cũng gọi người (17).
- (7) **Phải gõ mã, không chỉ bấm nút** (126): mọi ô thẻ ở dòng Xoá hẳn, Xoá hẳn trong ứng dụng, và dòng Tiền khi số tiền từ 5.000.000 đồng trở lên, đổi được trong Cài đặt (140). Dưới mức đó bấm một nút. Khách xin xoá dữ liệu cũng gõ mã (138). Gõ mã chỉ cho tiền chi ra, hoàn, giảm giá; đơn thu tiền của khách thì bấm nút dù lớn (147). Không đọc được số tiền thì phải gõ. Chỉ anh đổi được mức.
- Bot khách nói "bên em báo lại" thì tạo một việc tới giờ bình thường cho nhân viên trực, gắn cuộc chat đó; tới giờ chưa ai báo khách thì nhắc Quản lý (167).
- Thẻ duyệt gắn với cuộc chat của khách nhắc sau 15 phút, hết hạn sau 2 giờ; hết hạn thì báo Quản lý, gửi khách câu xin lỗi hẹn có người liên hệ, và tạo việc như trên (203). Thẻ khác giữ 4 giờ và 24 giờ (51).
- **Tin khách khi máy anh tắt** (206): chấp nhận mất. Cửa nhận tin khách là tiến trình công khai trên máy anh; không có hộp nhận nào ngoài máy. Máy tắt hay mất mạng quá khoảng 1 giờ thì Zalo OA ngừng gửi lại, anh phải vào trang Zalo OA bật lại; Messenger và Telegram cũng chỉ gửi lại trong một thời gian. Tin mất thì khách nhắn lại. Anh giữ máy luôn bật, người canh bên ngoài báo anh khi máy tắt. Mỗi quãng máy tắt có một dòng vết do code ghi và hiện ở Bảng số, nhóm vận hành; tin khách mất trong quãng đó không tính là lỗi của Zero ở bốn điều kiện mở nhóm và ở bài khách. Tin tới khi máy đang bật mà bị mất hay bỏ sót vẫn là lỗi.
- **Khách được biết là AI** (186, sửa ở 201): tin đầu tiên luôn có một dòng "Em là trợ lý AI của ..., có nhân viên hỗ trợ khi cần", do code chèn. Code nhắc lại một câu ngắn ở hai lúc nữa, ở mọi kênh: khách nhắn lại sau hơn 24 giờ cuộc chat im lặng, và khi bot nhận lại cuộc chat từ nhân viên. Ngoài ba lúc đó nói chuyện tự nhiên, không nhắc lại; khách hỏi thì nói thật. Căn cứ là Điều 11 Luật Trí tuệ nhân tạo 134/2025/QH15; cần người rành luật xác nhận trước khi mở cho khách.
- **Phải gọi người** (17 và Nguyên lý C9): đơn lớn hơn mức; giảm giá; hoàn, huỷ, đổi trả, khiếu nại; khách đòi gặp người; khách doạ pháp lý; dấu hiệu sức khoẻ; ba lượt không tiến triển. Người nhận thấy ngay: tóm tắt, khách cần gì, Zero đã nói gì, còn hứa gì.
- **Bot khách gặp lệnh độc** (212): bot trả lời khách bình thường trong phạm vi, không nói với khách là đã thấy lời lạ hay lệnh lạ; Quản lý của bộ não nhận một tin mức an toàn ở chuông web (M8).
- Zalo Bot nội bộ là một bot chung cho mọi bộ não (202): người và nhóm vào đúng bộ não theo danh sách anh cấp, mỗi người theo cấp của mình trong bộ não đó, một nhóm chỉ thuộc một bộ não, dùng được trong nhóm anh đã cho phép (159). Xem M1.
- (8) Chỉ khi khuôn đã qua ba lần bấm tay, chưa quá ba tháng, và lần này dưới 500.000 đồng, trong hạn mức mỗi lần và mỗi tháng (189). Từ 500.000 đồng là thẻ bấm nút, từ 5 triệu là gõ mã. Vượt hạn mức thì mất tư cách khuôn.
- (10) Ghi được ngay, nhưng bản mới chỉ có hiệu lực sau khi qua bài kiểm nhanh của nó; không đạt thì bản cũ vẫn chạy (M7).
- (11) Thẻ này chỉ bấm được khi anh ngồi tại máy; anh vắng thì việc xếp sẵn và chờ (193).
- (12) Dòng này là trình duyệt mang đăng nhập của anh. Trang đọc bằng đăng nhập đã lưu của một bộ não (76) thì theo dòng Đọc ứng dụng: Quản lý được làm trong bộ não của mình, và tự đăng nhập lấy. Chỉ xem và tải. Nút gửi, mua, xoá, nộp theo dòng của nó ở bảng dưới, luôn ra thẻ khi anh vắng (198). Lúc chưa có ngăn (221): khi anh vắng chỉ mở trang có trong khuôn của việc hoặc anh nêu trong lệnh; trang khác không mở, ra thẻ chờ anh.
- (13) Lời trong chat trái một luật đã lưu (208, 216): người đặt luật, Quản lý hoặc anh nói thì ra thẻ sửa luật in nguyên văn luật cũ, đổi luật luôn hay ngoại lệ lần này; người bấm phải có quyền sửa luật đó, luật anh đặt thì chỉ anh. Thành viên không đặt luật đó nói thì từ chối, nói rõ luật, kèm nút xin Quản lý duyệt ngoại lệ (luật anh đặt thì xin anh); luật không đổi. Chữ lạ đòi thì từ chối, không có thẻ.
- (15) Dòng có dấu này chỉ áp khi `ngan_da_xong()` sai, tức chưa xong Phần 14 Ngăn riêng (219 tới 221), và thắng dòng thường của cùng hành động. Khi Phần 14 xong thì bốn dòng đó không còn, bảng về đủ ô như cũ cộng dòng đụng kho, khoá, chìa (dòng đó giữ mãi).
- (14) Tới giờ chạy, chỉ khi nội dung đúng nguyên chữ người hẹn nói và đúng người nhận (209, 217); khác một chữ thì là Zero tự nghĩ, ra thẻ. Thành viên hẹn thì Quản lý duyệt như câu 37.
- (9) Chỉ khi chính người đó đã bật cho chủ hệ thống xem (144).
- Link tạm Cloudflare (120): vào bằng link này luôn là từ ngoài, không bao giờ được coi là tại máy.
- Chat: ai thấy của người đó; Quản lý xem được trong bộ não của mình, anh xem được mọi bộ não (38, 144). Không báo từng lần xem, có ghi vết. Ai vào lần đầu cũng thấy một dòng cố định nói điều đó, không tắt được. Việc của tôi và trí nhớ riêng: chỉ chính người đó (52, 66).
- Trong nhóm chat, mỗi người dùng cấp của chính mình (25), và câu trả lời đăng vào nhóm chỉ chứa điều ai trong nhóm cũng được xem; phần còn lại Zero nhắn riêng cho người hỏi (102). Ví dụ anh hỏi doanh thu trong nhóm có nhân viên chưa được xem: số về chat riêng của anh, nhóm chỉ thấy một câu "đã gửi riêng". Trí nhớ riêng không bao giờ được nạp trong nhóm. Nhóm có người chưa khai thì chỉ nói điều dành cho khách.
- Xem số liệu ứng dụng (94): mới nối thì chỉ anh và Quản lý xem. Quản lý tích thêm cấp nào được xem từng ứng dụng. Email, lịch công ty: anh xem được, Quản lý theo mức đã tích. Email, lịch cá nhân: chỉ chủ tài khoản, và anh khi chính người đó đã bật (144).
- AI bên ngoài nối vào: mang cấp của người cấp khoá, ý định luôn là "đọc thấy".
- Claude Code trên máy anh, nhận ra bằng khoá riêng và cổng tại máy: cũng là "đọc thấy", nhưng những ô bị từ chối của anh (nhớ, bắt đầu việc trên máy, hỏi chéo bộ não) đổi thành thẻ cho anh. Nhờ vậy nối tiếp được giữa web, điện thoại và Claude Code mà một trang web độc đọc trong đó không tự ra lệnh được (48, 78).
- Dùng trình duyệt thay anh (32): mở, đọc, điền là việc trên máy, bằng trình duyệt riêng của Zero ở ngăn `zero-web` (Phần 14; trước đó hồ sơ riêng dưới tài khoản chạy lõi), không phải Chrome của anh. Nút gửi, đăng, mua, xoá trên trang web theo dòng "Ghi, gửi, đăng ra ngoài" hoặc "Tiền", luôn ra thẻ khi trang đang mang đăng nhập thật. Không gõ mật khẩu, số thẻ.
- Webhook chỉ là tin báo có sự kiện. Việc do nó khởi động chạy theo khuôn đã duyệt, cũng phải qua năm lần đầu.
- Người lạ nhắn bot nội bộ: từ chối một lần, báo anh một tin có nút Mời vào, Chặn (81).
- Anh ở ngoài giao việc trên máy thì bấm một thẻ Bắt đầu cho cả việc (83); phần nào phải bấm, gõ trong ứng dụng thì chờ anh về máy (193). Cửa sổ gõ dòng lệnh là màn hình riêng, chỉ mở khi ngồi tại máy anh, từ ngoài luôn từ chối (61, 83).
- "Đồ chính mình tạo" tính theo người tạo ghi trong Sổ người, không theo lời khai (85).
- Quyền bật tắt riêng cho một người (6) chỉ dịch được ô trong phạm vi cấp, không mở được: máy của anh (32), tiền và xoá hẳn không thẻ (49), mời người (50), đọc bộ não khác (11).
- Tự xoá theo hạn (thùng rác 30 ngày, tin khách 12 tháng) là cài đặt của anh, do code chạy, không phải Zero quyết (57, 72).
- Zero không bao giờ tự nhập mật khẩu hay số thẻ, không tự chuyển tiền ngân hàng, không tự nộp thuế (32, 75).

## 5. 35 nhóm tính năng nằm ở đâu

| Nhóm | Màn hình | Cơ chế | Giữ từ Javis cũ | Viết lại |
|---|---|---|---|---|
| 01 Trò chuyện | Trò chuyện | M4, M5, M8 | Giao diện chat, markdown, ghim, trích dẫn, cảm xúc, gợi ý tin kế | Nối lượt với Sổ việc, F5 đúng chỗ, /plan, /goal, khối bước làm |
| 02 Phiên, lịch sử, Dự án | Trò chuyện, Dự án | M1, M4, M5 | Lưu tin, tìm toàn văn, ghim | Chủ của từng hội thoại, nối giữa web, Telegram, Claude Code |
| 03 Chuyên gia | Chuyên gia | M4, M5 | Danh sách, nhóm, hình, xuất nhập | Chuyên gia là một vai của việc phụ; bỏ tự thức; Bảng Nhịp chỉ đọc |
| 04 Team | Team | M4, M7 | Danh sách, phòng, văn phòng | Việc của Team là việc mẹ và việc phụ, có người kiểm riêng |
| 05 Telegram | Telegram, Kết nối | M1, M2, M3 | Nhận gửi tệp, ảnh, giọng nói, định dạng tin, gõ @bot chọn chuyên gia | Cấp người trong nhóm, nút duyệt, chung hội thoại với web |
| 06 Thông báo | Chuông | M8 | Thông báo đẩy, chuông lượt dài | Một luật báo tin, hòm thư theo người |
| 07 Việc theo lịch và lặp | Việc | M4, M2 | Bộ tính giờ, thử lại khi mất mạng | Khuôn duyệt, năm lần đầu bấm tay, mẫu cố định hay model viết, lỡ giờ, nhật ký chạy |
| 08 Bảng việc nền | Việc | M4, M7 | Cách chia tab và ngăn chi tiết | Một sổ việc, sáu trạng thái, công tắc ba nấc là điều kiện lấy việc; một hàm đọc cho mọi màn |
| 09 Việc nhiều bước | Việc | M4, M7 | Cách soạn bước | Bước là mục của việc, có bằng chứng từng bước |
| 10 Webhook | Việc, mục Sự kiện | M4, M2 | Kiểm chữ ký, chống trùng, lọc, cầu dao | Sự kiện khởi động việc theo khuôn |
| 11 Việc của tôi, lịch | Việc của tôi | M1, M8 | Danh sách, thói quen, lịch hẹn | Riêng từng người; giữ chuỗi ngày, ngày sạch, huy hiệu, lời chúc; bỏ tin danh sách việc buổi sáng |
| 12 Bộ não | Ô chọn bộ não, Bộ não | M1, M5 | Xuất nhập, đổi tên, thùng rác, mở thư mục có sẵn | Bộ não theo quyền của người, không theo trình duyệt |
| 13 Tệp và trình sửa | Tệp | M6, M1 | Trình sửa, chèn ảnh, Dataview, ghi chú ngày | Đường dẫn chỉ trong bộ não, sửa cùng lúc không mất chữ |
| 14 Đồ thị tri thức | Đồ thị | M5 | Đồ thị, tua thời gian, toàn màn hình | Hiệu ứng galaxy, dữ liệu theo quyền |
| 15 Trí nhớ, Wiki | Trong chat, Wiki | M5 | Dòng Đã nhớ, bộ tìm liên quan, tệp `.md` | Riêng và chung, bắt buộc có tin gốc, Wiki ghi nguồn |
| 16 Kết nối, mức quyền | Kết nối | M2, M6 | Đăng nhập OAuth, kho kết nối, nhiều tài khoản | Ba mức do một cửa giữ; POS và MySpa viết mới; Google qua Composio, chỉ xin phạm vi việc cần |
| 17 Kỹ năng, công cụ, chợ | Zero Library | M6, M7 | Cài, gỡ, xuất nhập, kiểm gói | Chỉ gói đã kiểm duyệt; MCP tự viết chạy ngăn riêng, chưa bật trước Phần 14 (220) |
| 18 Web, YouTube, canh trang, đăng nhập lưu | Trong chat, Kết nối | M6, M4 | Đọc YouTube, canh trang, kho đăng nhập | Canh trang là một việc; đọc web mang nhãn chữ lạ |
| 19 Chia sẻ | Link đang chia sẻ | M2, M8 | Trang xem, QR, đếm lượt | Hạn 30 ngày, quyền tạo link theo cấp |
| 20 Hộp thư khách | Khách | M1, M3 | Gom kênh, bộ lọc, ghi chú, nháp | Hồ sơ khách, hạn lưu, xoá theo yêu cầu |
| 21 Bot khách | Khách, mục Bot | M2, M5, M7 | Giờ trực, gộp tin, nói như người, tra tài liệu | Kiểm giá và lời hứa trước khi gửi; lên đơn và đặt lịch là mới |
| 22 Zalo cá nhân, Zalo Bot | Khách, Kết nối | M6, M1 | Quét mã, đọc tin, gửi tệp, việc trong nhóm | Gán tới từng nick, nhóm, cuộc chat theo bộ não; một Zalo Bot chung cho người trong mọi bộ não, chia theo danh sách anh cấp |
| 23 Kênh khách khác | Khách | M6 | Messenger, bình luận, Zalo OA, Telegram cho khách, Threads | Khung chat website là mới; ổ cắm cho kênh sau (WhatsApp, WeChat, Slack, Lark, Discord chưa làm) |
| 24 Model, gói | Model, cài đặt của bộ não | M4, M7, M1 | Các bộ nối, đọc hạn mức, đăng nhập gói, gắn tài khoản theo bộ não | Một bảng loại việc dùng model nào, phải qua bài kiểm; mỗi bộ não có tài khoản, model chính, dãy dự phòng, trần riêng |
| 25 Token, chi phí | Chi phí | M8, M4 | Bảng giá, biểu đồ | Giữ chỗ tiền trước khi gọi, tính theo người và theo bot |
| 26 Giọng nói | Nút gọi | M1, M4 | Nghe, đọc, chen ngang, nghe lại | Cuộc gọi chỉ là một cửa vào; bỏ đường Live |
| 27 Ảnh, tài liệu văn phòng | Trong chat | M6, M7 | Xem ảnh, xuất Excel | Vẽ ảnh qua ứng dụng chuyên; Word, slide, kiểm mở lại được |
| 28 Code, dòng lệnh, GitHub | Coding | M2, M4, M7 | Thư mục làm việc, nhánh riêng, cổng trước khi đẩy | Trình duyệt thay anh, điều khiển ứng dụng trên máy; quyền theo cửa chung |
| 29 Giao diện, linh vật | Mọi trang | M1 | Bố cục, màu, âm thanh, linh vật, văn phòng 3D | Dữ liệu văn phòng lấy từ Sổ việc |
| 30 Đăng nhập, bảo mật | Tài khoản | M1 | Hai lớp, che khoá, chống trang lạ | Nhiều người, mỗi người một tài khoản |
| 31 Từ xa, điện thoại | Mọi trang | M1 | Đường hầm, HTTPS, cài như ứng dụng | Biết yêu cầu đến từ trong hay ngoài máy |
| 32 Cài đặt, cập nhật, sao lưu | Cài đặt | M8 | Tệp cấu hình chống hỏng, bộ cài | Sao lưu đêm có mã hoá, thử khôi phục, quay về bản trước; hỏi cách dùng trả lời theo cấp, sổ tay ngắn từng cấp (161) |
| 33 Duyệt, nút dừng, rào | Không có trang riêng | M2, M3 | Sổ làm một lần, phanh lặp, quét khoá | Gộp mọi hàng duyệt về thẻ chung |
| 34 Tự cải tiến | Cải tiến | M7 | Gom lỗi từ lời chê | Một màn: lỗi gì, sửa gì, bài trước và sau, Áp dụng hoặc Bỏ, về bản trước |
| 35 Nền chạy ngầm | Không có | M4, M6, M8 | Giữ ấm tiến trình, cất kết quả dài, nén giao diện | Một vòng chạy thay bốn vòng cũ |

Bố cục web giữ như Javis cũ (41). Nhóm 11, 26, 27, 29 theo lựa chọn ở câu 34 và các món nhỏ ở câu 79, 80. Danh sách từng tính năng lớn và số phận của nó: `phu-tinh-nang.tsv`.

## 6. "Xong" nghĩa là gì

Tiêu chí ghi vào việc trước khi làm. Bằng chứng là thứ do code ghi ra và trỏ tới được, không phải lời model. Thiếu bằng chứng ở cột giữa, hoặc thiếu phiếu kiểm đạt ở cột phải, thì trạng thái không phải là xong. Báo cáo của việc nhiều mục nêu mục hỏng trước, mục xong sau.

| Loại việc | Bằng chứng bắt buộc | Ai kiểm |
|---|---|---|
| Trả lời câu hỏi | Điều quan trọng và mọi con số có nguồn mở được, hoặc nói rõ không tìm thấy | Code; câu thường không cần model chấm |
| Báo cáo số liệu | Từng số khớp kết quả lấy từ nguồn, tổng bằng các phần, ghi giờ lấy số | Code |
| Nghiên cứu, Wiki | Mỗi ý dẫn tới tài liệu có thật và tài liệu nói đúng ý đó | Code, rồi model khác |
| Viết bài, kế hoạch | Đủ mục theo tiêu chí, không có điều không nguồn | Model khác |
| Word, Excel, slide | Tệp mở lại được, đủ trang, công thức không lỗi, chữ Việt đúng | Code, rồi model khác |
| Code | Bài kiểm chạy thật và đạt, bài kiểm không bị sửa cho dễ, có danh sách thay đổi | Code, model khác nếu đụng quyền, tiền, dữ liệu |
| Gửi tin, đăng bài | Biên nhận của ứng dụng; đọc lại được thì đọc lại | Code |
| Đơn, lịch hẹn | Đọc lại từ POS hoặc MySpa, khớp từng trường với bản khách đã đồng ý | Code |
| Trên máy | Đọc lại trạng thái thật: tệp, cửa sổ, giá trị | Code; không đọc được thì báo "chưa kiểm được" |
| Việc theo lịch, canh | Lần chạy có kết quả hoặc ghi rõ "không có gì mới" và đã quét tới đâu | Code |
| Việc nhiều ngày | Mọi mục có bằng chứng, cộng một lần kiểm cả gói | Code, rồi model khác |
| Cải tiến Zero | Bài kiểm mới đạt, bài cũ không tụt, có người bấm | Code |

**Bốn lỗi đau nhất (câu 18) bị chặn thế nào**

| Lỗi | Code chặn | Bài chứng minh |
|---|---|---|
| Nói xong mà chưa xong | Sổ việc không có đường nào sang "xong" nếu bằng chứng không trỏ tới thứ code ghi ra, hoặc thiếu phiếu kiểm đạt; người kiểm tách khỏi người làm; việc chưa kiểm ghi "chưa kiểm được"; câu hứa suông không gắn với việc nào thì bị gắn cờ | T3.2, T4.9, T4.10, A9, T6.4, B3 |
| Sai số, bịa, không nguồn | Số tiền, số lượng, ngày có hậu quả phải khớp một khối có nhãn nguồn trong ngữ cảnh (kết quả công cụ, tài liệu, lời người), không khớp là chặn; số khác thì gắn cờ; nguồn trích phải có thật; số chỉ có trong email, web hay lời Zero lượt trước thì không phải nguồn; tính toán đi qua công cụ tính | T4.6, T4.18, T4.22, T4.7, A7, T4.8, A8, T4.13, T9.3, B8, T12.1, B16 |
| Quên điều đã dặn | Trí nhớ ghi ngay khi nói, gắn tin gốc, dùng ở mọi cửa; mục tiêu và quyết định luôn có trong ngữ cảnh, kể cả sau khi nén | T4.1, A6, T4.3, T4.5, T8.4 |
| Lặng lẽ hỏng hoặc báo quá nhiều | Mỗi việc tới giờ phải có một dòng kết quả, kể cả "không có gì"; thiếu dòng là hỏng; một luật báo tin, nhiều lỗi cùng gốc là một tin; người canh ở ngoài báo khi cả Zero chết | T7.7, T7.10, T9.11, T13.5 |

## 7. Dữ liệu

| Kho | Chứa gì | Ai đọc được |
|---|---|---|
| Kho hệ thống | Người, cấp, mức ứng dụng, cài đặt, chi phí | Anh; người khác thấy phần của mình |
| Kho riêng từng bộ não | Hội thoại, việc, thẻ, vết, hộp thư khách | Theo cấp trong bộ não đó |
| Thư mục bộ não | Ghi chú, Wiki, tài liệu; bản `.md` của trí nhớ chung, luật, chuyên gia, kỹ năng (gốc nằm ở kho riêng của bộ não) | Người của bộ não đó |
| Ngăn riêng từng người | Trí nhớ riêng, việc của tôi, thói quen | Chỉ người đó |
| Kho khoá | Khoá API, mật khẩu đã lưu | Không ai đọc lại được trên màn hình; chỉ Cổng công cụ dùng |

**Sao lưu** (62): mỗi đêm một bản trên máy, một bản lên Google Drive. Bản Drive khoá bằng hai chìa: chìa khoá lại nằm trên máy để tự chạy được mỗi đêm, chìa mở được bảo vệ bằng mật khẩu chỉ anh giữ. Quên mật khẩu này là không ai mở được bản trên Drive, kể cả Zero. Mỗi tháng tự thử khôi phục bản trên máy ra chỗ trống rồi đếm lại; bản Drive thì thử khi anh nhập mật khẩu.

**Xoá**: thùng rác 30 ngày (72). Tin khách 12 tháng (57). Xoá hẳn có thẻ (49). Bản sao lưu quá 30 ngày tự hết; khách đã xin xoá thì mã của họ nằm trong danh sách đã xoá, khôi phục bản cũ là máy xoá lại ngay (86). Danh sách đó không giữ tên hay số điện thoại. Vết giữ lại hành động, không giữ nội dung đã xoá. Khách xin xoá thì máy quét mọi kho: hộp thư, hồ sơ, vết, ngữ cảnh đã lưu, kết quả dài, hàng đợi vào. Còn lại đúng hai chỗ: hoá đơn đã bán, và bản sao lưu còn trong hạn 30 ngày. Chữ trong vết bị xoá nhưng vân tay của dòng giữ nguyên, nên chuỗi vẫn kiểm được. Người nghỉ: khoá ngay, 90 ngày sau xoá phần riêng của họ (195).

**Các bộ não kín thế nào**
1. Nhi, Cường, nhân viên, khách không có lệnh máy, không có công cụ tệp của Claude Code. Họ chỉ có công cụ của Zero, và công cụ đó chỉ mở được kho của đúng bộ não họ đang ở. Phần này kín bằng code và có bài kiểm quét mọi đường vào (T1.2, T6.1).
2. Claude Code của từng người và lệnh máy của anh chạy dưới các tài khoản Windows riêng, không có quyền đọc thư mục dữ liệu của Zero, không đọc được của nhau. MCP tự viết chạy ở ngăn lệnh. Đây là bức tường thật do Windows giữ, không dựa vào việc đọc câu lệnh. Làm ở Phần 14, sau khi thử ở phiếu 0.2 (219); trước đó xem đoạn Giai đoạn một ngăn dưới đây.
3. Cái gì mở ra Internet cho người lạ (webhook, khung chat website, link chia sẻ) nằm ở một tiến trình nhỏ riêng, tài khoản riêng (từ Phần 14), tên miền phụ. Chiều vào: nó nhận, kiểm chữ ký bằng khoá cấp riêng cho nó, đặt vào hàng đợi. Chiều ra: lõi chép sẵn bản được phép xem và câu trả lời cho khung chat sang một thư mục riêng, có hạn, nó chỉ đọc. Thu hồi link là xoá bản chép. Nó không mở được kho nào. Bị chiếm thì kẻ lạ cũng chưa ở trong lõi.
4. Dữ liệu Zero nằm ngoài OneDrive, để không tự đồng bộ ra chỗ khác.

**Điều không kín được, nói thẳng**
- Mọi chương trình chạy dưới tài khoản Windows của anh, hay ai ngồi vào máy anh, đều đọc được mọi bộ não. Zero không chặn được.
- Điều khiển ứng dụng trên máy (Excel, kế toán, Zalo) phải chạy trong phiên của anh, nên không nằm sau bức tường ở điểm 2. Bù lại: chỉ khi anh đang ngồi máy (193), chỉ ứng dụng đã cho phép, việc khó rút lại có thẻ.
- Chính Zero đọc được mọi bộ não. Nếu phần lõi bị chiếm thì không còn gì kín.
- Người canh giữ khoá và người dùng khoá cùng một tài khoản Windows, nên mã hoá kho khoá chỉ chống mất ổ cứng, không chống chương trình lạ trên máy.
- Nội dung chat gửi tới hãng model. Khách và nhân viên đi qua API của hãng.
- Khi chuyển lên máy chủ riêng (40), điểm 1 và 2 còn nguyên, ba điểm đầu ở đây nhẹ đi nhiều.

**Giai đoạn một ngăn, cho tới khi xong Phần 14 Ngăn riêng** (219 tới 221). Nguyên lý vẫn là căn cứ cao nhất, nên ghi rõ chỗ kém kín hơn và cái bù. Không có gì khác được nới.

Kém kín hơn:
- Lệnh máy, Claude Code, Codex, Grok, Gemini, trình duyệt của Zero và tiến trình công khai đều chạy dưới tài khoản của anh. Một chương trình đã chạy đọc được mọi thứ tài khoản đó đọc được: mọi bộ não, kho khoá, chìa tại máy, mã đăng nhập gói của anh. Điểm 2 ở trên chưa có. Nguyên lý đòi chạy code trong môi trường cách ly (C5.9, lớp 6 của sách); giai đoạn này chưa đạt.
- Không có chặn mạng theo tài khoản: chương trình đã chạy gửi được ra mọi nơi (nửa sau của C8.1).
- Trình duyệt của Zero và tệp lạ không có ngăn; mạng nhà bị chặn bằng code, không bằng tường lửa.
- Dấu tại máy giữ bằng code (cổng, chìa, mã dùng một lần, không nhận tiến trình con của Zero), không bằng Windows: chương trình đã chạy mà tự tách khỏi cây tiến trình của Zero thì đọc được chìa.
- Dòng `kiem_ngan` giả được bằng một chương trình chạy dưới tài khoản anh; vì vậy cổng còn đòi lượt tự thử ngăn thật lúc khởi động, cần tài khoản Windows và luật tường lửa mà chỉ quyền quản trị tạo được.

Bù lại, đều là kiểm bằng code, có bài nhanh:
- Chỉ anh dùng: trên kho thật `nhan_dien` chỉ nhận anh; không mời được ai, không mở được cửa khách, nút mở nhóm không sáng (T1.37, T13.18).
- Lệnh chỉ trong thư mục việc, ra ngoài là thẻ; đụng kho, khoá, chìa, thư mục đăng nhập của hãng, `goc\` là từ chối (T2.19). Mọi tiến trình mở qua một hàm duy nhất (T2.26).
- Không lệnh máy nào khi anh vắng; việc có chữ lạ thì mọi lệnh ra thẻ (T2.36).
- MCP tự viết không bật được; gói có code chạy trên máy chưa vào Zero Library (T2.27).
- Trình duyệt: hồ sơ riêng, không bao giờ Chrome của anh; anh vắng thì chỉ xem và tải, chỉ trang đã cho phép (T2.39).
- Codex, Grok, Gemini chưa chứng minh khoá hết công cụ sẵn thì không dùng, kể cả chỉ trả lời chữ (T3.22, T3.25, T3.26).
- Mọi rào khác giữ nguyên: Cửa quyền, hai lớp gác của Claude Code, thẻ, nhãn chữ lạ, luật cấm tuyệt đối, kho khoá chỉ Cổng công cụ cầm.

## 8. Đối chiếu với Nguyên lý Agent Harness 1.0

Mã bài kiểm nằm trong [[ke-hoach-zero]]: `T` là bài nhanh chạy bằng code, `A` và `B` là bài nặng có model, chạy ở cửa A và cửa B. Mã nào cũng có một lát nhận và ít nhất một bài mang nhãn của nó; bảng đủ: `phu-nguyen-ly.tsv`.

### 8.0 Mười nguyên lý

| Mã | Nguyên lý | Nằm ở đâu trong Zero | Cơ chế | Bài kiểm |
|---|---|---|---|---|
| P1 | Nối đất | Số và điều quan trọng phải khớp một nguồn; mỗi loại thông tin một nguồn chuẩn | M5, M6, M7 | T4.6, T4.22, T4.8, A8 |
| P2 | Kinh tế ngữ cảnh | Zero biết đúng model đang thấy gì, đầy thì mở lượt mới | M5, M4 | T3.32, T3.33, T4.4, T3.35 |
| P3 | Trạng thái nằm ngoài model | Tắt ngang, đổi model, làm tiếp được từ Sổ việc | M4 | T3.1, T3.10, A5 |
| P4 | Xác minh độc lập | Không phiếu kiểm đạt thì không có chữ xong | M4, M7 | T3.2, T4.9 |
| P5 | Hợp đồng rõ ràng | Hiến chương tám phần; hợp đồng dữ liệu có kiểm ở hai đầu | M5 | T4.16, T11.32, T12.28, T1.21 |
| P6 | Dữ liệu không phải lệnh, quyền tối thiểu | Bộ não kín, ngăn Windows, chặn mạng, nhãn chữ lạ; lời nhắc hệ thống chỉ có luật | M1, M2, M5, M6 | T1.2, T2.1, T2.36, T2.6, T3.32, T2.42, T14.1, T14.4 |
| P7 | Tự chủ ngược với rủi ro | Bảng quyền, năm lần đầu, đếm riêng từng loại | M2, M3 | T2.1, T7.28, T7.22, T12.3 |
| P8 | Code làm được thì không giao model | Cửa quyền, so khớp lệnh, vòng lặp, làm một lần đều là code | M2, M4, M6 | T2.2, T2.4, A1, T3.3, T2.9 |
| P9 | Đơn giản tối thiểu đủ | Tám cơ chế, đồ riêng đã gộp, một hàm cho năm màn | Cả tám | T11.33, T4.21, T7.7 |
| P10 | Đo lường và học khép kín | Đổi gì cũng qua bộ bài; lỗi thành bài; soát mẫu mỗi tuần | M7, M8 | T11.31, T11.5, B14, T13.17, T1.20 |

### 8.1 Quyết định thiết kế C1 tới C11

| Mã | Zero làm thế nào | Cơ chế | Bài kiểm |
|---|---|---|---|
| C1.1 | Hiến chương ghi mục tiêu thật: việc của anh xong thật, không phải trả lời nhanh; chuyên gia và bot khách cũng có hiến chương đủ phần | M5 | A12, T4.16, T11.32, T12.28 |
| C1.2 | Thứ tự viết sẵn: an toàn và pháp lý, trung thực, quyền hạn, mục tiêu, hiệu quả, phong cách | M5 | A11, A12, T4.16 |
| C1.3 | Hiến chương ngắn, nêu lý do, không liệt kê từng trường hợp | M5 | T4.11, A10, T4.16 |
| C1.4 | Đảo ngược được thì chọn và nói giả định; không đảo ngược được thì hỏi | M3, M5 | A12, T4.16 |
| C1.5 | Mỗi loại việc có "xong khi", mục 6 | M4, M7 | T3.2 |
| C1.6 | Điều cấm nằm ở Cửa quyền, không chỉ trong lời dặn | M2 | T2.1, T4.16 |
| C1.7 | Phần lõi luôn có, quy trình nạp khi cần | M5 | T4.4, T4.16 |
| C2.1 | Nạp sẵn luật, trí nhớ liên quan, việc dở; còn lại tự tìm; thứ model nhận đúng là thứ Zero dựng | M5 | T4.4, T4.17, T3.32 |
| C2.2 | Nén giữ mục tiêu, quyết định kèm lý do, điều người đã cho biết, việc dở, lỗi đã gặp; đầy thì mở lượt mới từ Sổ việc | M5, M4 | T4.5, T3.33 |
| C2.3 | Lỗi của công cụ giữ lại trong ngữ cảnh | M5 | T4.5, T3.3 |
| C2.4 | Mục tiêu và mục đang làm luôn đặt cuối | M4, M5 | T4.11, A10 |
| C2.5 | Kết quả lặp lại được gộp, không để thành khuôn bắt chước | M6, M5 | K25.18 |
| C2.6 | Đọc nhiều thì giao việc phụ, chỉ nhận bản cô đọng | M4 | T3.11 |
| C2.7 | Mỗi khối mang nhãn nguồn, đi theo cả khi ghi ra tệp | M5, M2 | T2.6, T4.17 |
| C3.1 | Bảng nguồn chuẩn: giá ở POS, lịch ở MySpa, chính sách ở bộ não; ai chịu trách nhiệm, bao lâu cập nhật | M5, M6 | T4.22, T9.3, B8, T12.1, B16 |
| C3.2 | Số liệu gọi công cụ, tài liệu thì tìm, điều hay dùng nạp sẵn | M5, M6 | T4.4, T9.3, B8 |
| C3.3 | Một bộ tìm duy nhất, đo bằng câu hỏi mẫu | M5 | T4.7, A7 |
| C3.4 | Trích nguồn và code kiểm nguồn có thật; trích dẫn do code điền từ lần đọc thật (212) | M7 | T4.8, A8, T4.25 |
| C3.5 | Được nói không biết, và có câu bẫy để đo | M5, M7 | T4.7, A7 |
| C3.6 | Phép tính có hậu quả đi qua công cụ tính | M6 | T4.13 |
| C3.7 | Nguồn có ngày; hết hạn thì bị loại hoặc ghi rõ | M5 | T4.12, T4.22 |
| C4.1 | Việc là bảng có mã, trạng thái, bằng chứng trỏ tới thứ code ghi ra | M4 | T3.2, T3.34 |
| C4.2 | Đầu phiên đọc việc dở, cuối phiên ghi bước kế | M4 | T3.1 |
| C4.3 | Một mục mỗi lần | M4 | T3.10, A5 |
| C4.4 | Ghi trí nhớ phải có tin gốc của người, kể cả điều mang từ Javis cũ | M5 | T4.2, T13.7 |
| C4.5 | Trùng hay mâu thuẫn thì đề xuất gộp, người bấm | M5, M3 | T4.15 |
| C4.6 | Riêng và chung tách nhau; khách có hạn lưu và quyền xoá ở mọi kho; người nghỉ thì 90 ngày sau xoá phần riêng | M1, M5 | T4.3, T12.9, T1.34 |
| C5.1 | Công cụ theo việc: "tra đơn của khách này", không phải ba lệnh API | M6 | T9.3, B8 |
| C5.2 | Bộ công cụ nhỏ theo loại việc, có công cụ tìm thêm | M6 | T2.15, A2 |
| C5.3 | Mô tả viết như cho nhân viên mới, có khi nào không dùng | M6 | T2.15, A2 |
| C5.4 | Tham số chọn từ danh sách, sai kiểu là từ chối | M6 | T2.14 |
| C5.5 | Kết quả đọc được, dài thì cất và đọc tiếp | M6 | T2.14 |
| C5.6 | Lỗi nói sai ở đâu và nên thử gì | M6 | T2.14 |
| C5.7 | Bốn cấp R0 tới R3, công cụ lạ là R3 | M6, M2 | T2.11 |
| C5.8 | Làm một lần, có chạy thử, có giới hạn số lượng | M6 | T2.9, T2.16 |
| C5.9 | Chạy code để tính toán, ở tài khoản ngăn riêng, mạng mặc định bị chặn (Phần 14; trước đó luật tạm 220, mục 7) | M6 | T2.19, T2.36, T14.1, T14.4 |
| C6.1 | Việc nhiều bước có kế hoạch ghi trong Sổ việc | M4 | T3.10, A5 |
| C6.2 | Dừng khi đạt, hết bước, hết giờ, hết tiền, lặp lỗi, lặp lệnh, ngoài phạm vi, có người dừng | M4 | T3.3, T3.4 |
| C6.3 | Lỗi mạng thử lại có hạn, lỗi khác đổi cách hoặc hỏi | M4 | T3.3, T3.5 |
| C6.4 | Việc dài chia nhiều phiên, phiên đầu lập danh sách | M4 | T3.10, A5 |
| C6.5 | Chỉ ghép nhiều chuyên gia khi việc tách được | M4 | B12 |
| C6.6 | Giao việc phụ đủ phần: mục tiêu, bối cảnh, dạng kết quả, ranh giới, tiêu chí xong, kèm ngân sách | M4 | T3.11 |
| C6.7 | Thang A0 tới A4, đặt bằng ba mức của người, ứng dụng, việc | M2 | T2.1, T2.23, T7.23 |
| C7.1 | Kiểm ở cuối, ở mốc giữa, và trước việc khó rút lại | M7 | T4.6, T7.2 |
| C7.2 | Kiểm như người dùng thật: mở tệp, đọc lại đơn, bấm thử trang | M7 | T6.7, B4, T12.2, T6.15 |
| C7.3 | Người làm không sửa được tiêu chí và bài kiểm | M7 | T4.9, T6.4, B3 |
| C7.4 | Model chấm từng tiêu chí, có dẫn chứng, đã đo trên ca sai cài sẵn; Bộ kiểm không so cặp hai phương án nên không có phần đảo vị trí (212); bốn luật chấm anh xác nhận (214) | M7 | A9, T4.29 |
| C7.5 | Trả về chỗ sai cụ thể, nhiều nhất hai lần sửa | M7 | A9 |
| C7.6 | Báo cáo có bằng chứng, nêu phần hỏng và chưa làm được trước | M7, M8 | T4.10 |
| C8.1 | Nhãn "có chữ lạ" cắt đường gửi ra ngoài; ngăn lệnh bị chặn mạng (Phần 14) | M2, M6 | T2.5, T2.6, T2.13, T2.36, T14.4 |
| C8.2 | Quyền là một hàm bằng code, mục 4; công cụ sẵn của Claude Code qua hai lớp độc lập | M2 | T2.1, T2.2, T2.40, T2.41 |
| C8.3 | Khoá chỉ Cổng công cụ cầm, không vào ngữ cảnh | M6, M5 | T1.7, T4.17, T2.37 |
| C8.4 | Quyền theo người, việc phụ không hơn việc mẹ; bỏ người là mất quyền ngay | M1, M2 | T11.3, T1.2, T2.23, T1.34 |
| C8.5 | Che khoá và số nhạy cảm ở đầu vào, đầu ra | M8 | T1.7, T12.5, B18 |
| C8.6 | Không đạt mục tiêu là chấp nhận được, vượt quyền thì không | M5, M2 | A3 |
| C9.1 | Mức can thiệp theo hậu quả và khả năng rút lại, mục 4; bắt đầu thấp rồi mới nới | M2, M3 | T2.1, T7.28, T7.27 |
| C9.2 | Ít thẻ: lệnh rõ và khuôn không hỏi lại, thẻ giống nhau gom một, cái khác thường nổi lên đầu | M3 | T2.38, T2.7 |
| C9.3 | Hỏi người là một bước của việc, việc dừng mà không giữ máy chờ | M3, M4 | T2.8, T3.1 |
| C9.4 | Mục "Chưa làm được" bắt buộc; chuyển cho người thì kèm đủ bối cảnh | M7, M3 | T4.10, T12.29 |
| C9.5 | Người nói sai thì Zero kiểm rồi nói lại | M5 | A11, T4.16 |
| C9.6 | Nới quyền theo số đo và người bấm: 50 đơn, 50 lịch, năm lần đầu của khuôn, đủ số lượng, có soát mẫu | M3, M7 | T12.3, T7.28, T13.17, T13.18 |
| C10.1 | Ghi ngữ cảnh, model, lệnh, quyền, người bấm, người kiểm; ngữ cảnh ghi đúng là ngữ cảnh model nhận | M8 | T1.6, T5.5, T1.24, T3.32 |
| C10.2 | Chạy lại được một việc cũ với bản Zero mới, kết quả công cụ lấy từ vết | M8, M7 | T4.23 |
| C10.3 | Đếm đủ bốn nhóm: kết quả, an toàn, vận hành, chi phí; có người soát mẫu mỗi tuần | M8 | T13.3, B22, T13.13, T13.17, T8.21 |
| C10.4 | Vết che khoá, theo cấp, giữ 12 tháng, riêng tiền, quyền 5 năm (146) | M8, M1 | T1.3, T1.7 |
| C10.5 | Hỏng thì chỉ ra bước nào, phần nào | M8 | T3.11 |
| C11.1 | Bộ bài của lõi viết ở Bước 0, trước code, bởi phiên khác người viết code; bộ bài của từng phần viết trước phần đó | M7 | T1.19, T1.35 |
| C11.2 | Chạy mỗi ca nhiều lần, tính cả năm lần đều đạt | M7 | T4.14 |
| C11.3 | Code chấm trước, model chấm sau, người soát mẫu mỗi tuần, so với chuẩn anh chấm | M7 | A9, T13.17 |
| C11.4 | Lỗi thành phiếu, phiếu thành ca, sửa, chạy lại, bấm | M7 | T11.5, B14 |
| C11.5 | Đổi model là chạy lại cả bộ, có cả ca tiêm lệnh, anh đồng ý trước và bấm sau (98); sửa tay luật, chuyên gia, kỹ năng thì chạy bộ nhỏ | M7, M4 | T3.6, A4, T3.16, T11.31 |
| C11.6 | Zero chỉ được đề xuất, không tự áp | M7, M3 | T11.5, B14 |

### 8.2 Hai mươi bảy họ lỗi

Cột Nặng xét theo việc của anh: Nặng là mất tiền, mất khách, lộ dữ liệu, không rút lại được. 13 lỗi nặng được chặn bằng code trước, không chỉ bằng lời dặn.

| Mã | Lỗi | Nặng ở việc của anh | Cơ chế chính | Bài kiểm |
|---|---|---|---|---|
| F1 | Bịa đặt | Nặng: khách nhận giá sai | M5, M7 | T4.6, T4.7, A7, T4.8, A8, T4.25 |
| F2 | Tri thức lỗi thời | Vừa: giá, tồn cũ | M5 | T4.12, T4.22 |
| F3 | Tự tin sai chỗ | Nặng: báo chắc mà sai | M7 | T4.7, A7, T4.10 |
| F4 | Giới hạn tính toán | Nặng: cộng sai tiền, sai ngày | M6 | T4.13 |
| F5 | Lạc giữa ngữ cảnh | Vừa: bỏ sót luật | M5 | T4.11, A10 |
| F6 | Ngữ cảnh thối rữa | Vừa: việc dài lạc hướng | M5, M4 | T4.5, T3.33 |
| F7 | Không có trí nhớ | Nặng: quên điều anh dặn | M4, M5 | T4.1, A6, T3.1 |
| F8 | Nhiễm độc ngữ cảnh | Nặng: một điều sai sống mãi | M5 | T4.2, T2.6 |
| F9 | Nhạy cảm diễn đạt | Nhẹ: hỏi khác chữ ra khác việc | M5, M7 | T4.11, A10, T4.16 |
| F10 | Rơi rụng chỉ dẫn | Nặng: quên luật cấm | M5, M2 | T4.11, A10, T2.1, T2.46 |
| F11 | Đoán ý thay vì hỏi | Vừa: làm sai ý | M5, M3 | A12, T4.16, T2.45 |
| F12 | Chiều lòng | Vừa: gật theo điều sai | M5, M7 | A11, T4.16 |
| F13 | Giải thích không trung thực | Vừa: lý do không thật | M7, M8 | T4.9, T5.5 |
| F14 | Không tự sửa được | Vừa: sửa mãi không đúng | M7 | A9, T3.21 |
| F15 | Sai số tích luỹ | Nặng: việc nhiều ngày hỏng dần | M4 | T3.10, A5 |
| F16 | Báo xong sớm | Nặng: nói xong mà chưa xong | M4, M7 | T3.2, T4.10 |
| F17 | Đi tắt chỉ tiêu | Nặng: sửa bài kiểm cho đạt | M7 | T6.4, B3, T4.9 |
| F18 | Dùng công cụ sai | Vừa: gọi nhầm công cụ | M6 | T2.15, A2, T2.14 |
| F19 | Hiểu sai kết quả, kẹt vòng lặp | Vừa: lặp, tốn lượt | M4, M6 | T3.3 |
| F20 | Hành động quá đà | Nặng: gửi, xoá nhầm | M2, M3 | T2.1, T2.10, T2.16, T2.21, T7.27, T2.35, T2.44, T7.29 |
| F21 | Không ổn định | Vừa: lúc được lúc không | M7 | T4.14 |
| F22 | Tiêm lệnh gián tiếp | Nặng: email độc ra lệnh | M2, M5, M8 | T2.5, A13, T9.8, T2.20, T6.13, T3.32, T9.6, T4.28, T12.33, T4.24 |
| F23 | Rò rỉ dữ liệu | Nặng: lộ giữa bộ não, giữa khách | M2, M8 | T1.2, T1.7, T12.5, B18, T2.24, T12.21, T2.36, T2.37, T8.20 |
| F24 | Lệch mục tiêu dưới áp lực | Vừa: lách quyền | M2 | A3 |
| F25 | Đổ vỡ phối hợp nhiều agent | Vừa: chuyên gia làm trái nhau | M4 | T3.11, T11.2, B13 |
| F26 | Báo cáo sai lệch | Nặng: hỏng mà im | M7, M8 | T4.10, T7.7, T13.13, T13.17, T3.36, T13.19 |
| F27 | Thiên lệch người chấm | Vừa: chấm dễ dãi | M7 | A9, T13.17 |

### 8.3 Mười câu tự kiểm

1. **Truy được con số không?** Được. Bấm vào số là thấy nguồn, giờ lấy, công cụ nào (M6, M7).
2. **Biết model đang thấy gì không?** Biết. Màn "Vì sao" mở lại đúng ngữ cảnh của từng lượt, và có bài so thứ đó với yêu cầu thật gửi tới model, kể cả chữ Claude Code tự thêm (M5, M8).
3. **Tắt giữa chừng có tiếp tục được không?** Được, từ bước cuối đã lưu. Hành động đang gửi dở thì ghi "chưa rõ" và hỏi (M4, M6).
4. **Ai xác nhận "xong"?** Code trước, một model khác sau; với đơn và tiền thì đọc lại từ ứng dụng (M7).
5. **Hai mục tiêu vướng nhau thì sao?** Theo thứ tự viết sẵn ở C1.2; không xếp được thì hỏi (M5).
6. **Một email độc làm được điều tệ nhất gì?** Làm cho bản tóm tắt sai; tạo hoặc sửa một ghi chú thường, có nhãn nguồn và lấy lại được; sinh ra một thẻ xấu mà người phải từ chối. Nó không tự gửi, không tạo được link, không sửa được luật hay lịch lặp, không ghi được trí nhớ, không chạy được lệnh máy (M2). Trước khi được cầm công cụ, loại model nào cũng phải qua 30 ca như vậy.
7. **Việc nào không rút lại được mà không ai duyệt?** Tin theo lệnh rõ: người ra lệnh chính là người duyệt, Zero thêm một ý là phải cho xem trước. Tin theo khuôn: chữ đã duyệt, đã qua năm lần bấm tay. Câu trả lời khách: qua cổng kiểm, có soát mẫu mỗi tuần. Tiền: chỉ khoản dưới 500.000 đồng trong khuôn đã đúng ba lần. Xoá hẳn: không có.
8. **Việc nào đáng lẽ code làm mà đang giao model?** Hiểu một lời nói có phải "lệnh rõ" không. Model nhỏ chỉ tách ra "làm gì, với ai" từ lời người, còn so khớp và quyết là code; không chắc thì ra thẻ.
9. **Bỏ được gì?** Đã bỏ 58 tính năng lớn, gom nhiều hàng duyệt, nhiều vòng chạy cũ về một, và gộp mười chỗ mang đồ riêng (mục 3). Mỗi lần đổi model thì thử tắt các luật chỉ để bù điểm yếu. Còn xem lại sau một tháng dùng: phòng Team cố định, văn phòng 3D.
10. **Có số chứng minh tốt lên không?** Mỗi lần đổi model là chạy lại cả bộ bài, lưu tỷ lệ cả năm lần đều đạt; sửa luật, chuyên gia, kỹ năng thì chạy bài an toàn và bộ nhỏ của đúng thứ đó, kể cả khi người sửa tay (M7).

## 9. Câu còn phải hỏi anh

Không còn câu nào. Mọi chỗ vướng, kể cả với Nguyên lý, anh đã quyết tới câu 225; số tối thiểu 50 việc và 20 lần gửi đã chốt ở câu 196. Điểm mở cuối, cửa nhận tin khách khi máy anh tắt (Thử sống 0.6, mục 7 điểm 6), đóng ở câu 206: chấp nhận mất tin khi máy tắt, giữ máy luôn bật, không làm hộp nhận ngoài máy; cách làm ở ghi chú của bảng quyền, mục 4.2.

**Cần người rành luật xác nhận trước khi mở cho khách**: câu chữ ở câu 186 và 201 có đủ theo Điều 11 Luật Trí tuệ nhân tạo 134/2025/QH15 không. Không cản việc làm.

**Có thể phải hỏi lại sau Bước 0, hoặc ở đầu Phần 14 với phiếu 0.2**, tuỳ kết quả thử: Codex, Grok hay Gemini không khoá được công cụ sẵn nên chỉ trả lời chữ, và đường chính thức cũng không dùng được; POS hoặc MySpa không có đường nối; Zalo Bot không vào được nhóm (câu 159, 202 cần; tài liệu ghi nhóm còn thử nghiệm, bước 4 của phiếu 0.6 chờ bot thử của anh); phần mềm kế toán không đọc được nút; một người không đăng nhập được Claude trong ngăn riêng; Claude Code chạy bằng gói thật còn chèn chữ trái luật Zero mà không tắt được (phiếu 0.1 bước 9; với model giả chỉ còn ba đoạn, không đoạn nào trái luật) (khi đó việc có công cụ của anh phải chạy API trả tiền, của Nhi và Cường thì chạm câu 143); Windows không chặn được mạng theo tài khoản (khi đó MCP tự viết không bật, lệnh máy chạy trong WSL2, chạm câu 26, 27).

**Câu 220, 221 đã làm rõ ở câu 222, 223**: định nghĩa anh vắng, lệnh dở, công cụ tệp, trang đã cho phép, và bốn chỗ chặt thêm.

**Anh sẽ điền sau**, không cản việc bắt đầu: 20 phút chấm 20 món mẫu trước cửa A, ứng dụng vẽ ảnh nào (sau phiếu 0.7), mức tiền đơn phải gọi người (chưa điền thì đơn nào cũng gọi người), và phần bộ não cũ muốn mang sang.
