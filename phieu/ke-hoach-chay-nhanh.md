---
type: project
created: 2026-12-21
updated: 2026-12-21
---
# Kế hoạch chạy nhanh của Zero

Căn cứ: câu 262, 263, 264 của [[phong-van]] (21/12/2026, 09:28). Tệp này là bản ĐỀ NGHỊ của người lập kế hoạch, chưa được anh duyệt. Nó không sửa [[ke-hoach-zero]], [[thiet-ke-zero]] hay `danh-sach-lat.md`; nó chỉ xếp lại các lát chưa làm thành bốn loại và nêu những điều phải hỏi anh.

## Tóm tắt cho anh (10 dòng)

1. Zero hôm nay mới có tầng nền (kho dữ liệu, thùng rác, sổ vết, sổ người). Chưa có máy chủ, chưa nối model, chưa có màn hình nào. Còn 197 lát chưa làm, cộng 23 việc nợ và việc kiểm.
2. Xếp lại 220 dòng: LÀM 133, LÀM GỌN 50, GÁC 32, KHÔNG CẦN CHO BẢN DÙNG THỬ 5.
3. Tức là vẫn phải viết 172 lát tính năng. Gác an toàn chỉ bớt được 21 lát, hai cửa kiểm nặng, các lượt kiểm an toàn và các phiên nối. Phần lớn công là tính năng, không phải an toàn.
4. Ước lượng: khoảng 230 tới 290 phiên code nhỏ, chừng 3 tới 5 tuần nếu chạy đều một dây chuyền. Con số có thể lệch một nửa; số thật có sau Phần 3.
5. Cả 35 nhóm tính năng của Javis đều có lát mang. Không nhóm nào bị bỏ trống.
6. Nhưng "mọi tính năng như Javis" còn ba lỗ: 58 tính năng anh đã tự bỏ (nhiều món Javis đang chạy); các tính năng Javis thêm sau ngày kiểm kê 13/12 (bản 0.723 tới 0.741) chưa có trong danh mục; và vài chỗ Zero làm khác Javis theo lời anh (vẽ ảnh, gọi thoại, một trang Việc).
7. Gác an toàn làm vỡ hai thứ phải xử ngay: kho khoá trên Windows đang từ chối lưu (cần chìa tạm bằng tệp, như Javis đang làm), và Zero thật hiện chỉ nhận mình anh (chị Nhi, anh Cường, khách chưa vào được).
8. Đề nghị giữ mọi thứ đã xây ở Phần 1 và giữ mười ranh giới ở mục 7, để sau này nâng cấp an toàn không phải viết lại.
9. Có 9 điều phải hỏi anh ở mục 6, quan trọng nhất: dùng thử trên dữ liệu thật hay thử, ai được dùng, và có thẻ hỏi hay làm luôn như Javis.
10. Cần anh có mặt ba buổi ngắn: trước Phần 3 (đăng nhập model), trước Phần 8 và 9 (bot, ứng dụng), trước Phần 12 và 13 (kênh khách, sao lưu, mang dữ liệu cũ sang).

## 1. Bảng mọi lát chưa làm

Bốn loại:
- **LÀM**: lát tính năng mà Javis có, làm đủ như phiếu.
- **LÀM GỌN**: làm phần để tính năng chạy, gác phần siết. Cột lý do nói gác gì.
- **GÁC**: thuần an toàn, kiểm, cách ly. Không làm ở đường chạy nhanh.
- **KHÔNG CẦN**: Javis hiện không có, hoặc anh đã cho để sau.

Cột Nhóm là mã nhóm trong [[tinh-nang-javis-cu]] (01 tới 35). Việc mới do tệp này đề nghị thêm ghi chữ "mới".

### Việc nợ, phiên nối, Bước 0, các cửa kiểm

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 1.6e | Phần giữ chìa của kho khoá bằng cơ chế giữ chìa của Windows | GÁC | | Thuần an toàn; thay tạm bằng 1.6t, không cần anh nới móc. |
| 1.6t | mới: chìa tạm bằng tệp có quyền hẹp, lệnh làm chìa mới tại máy | LÀM GỌN | 30, 16 | Không có chìa thì không lưu được khoá API, token ứng dụng; Javis cũng giữ chìa bằng tệp trên máy (mã 30.20). |
| khoá chữ | Lần khoá kế cho chữ theo code, khoá câu 262 tới 264, tệp hoãn của bộ gác | LÀM GỌN | | Bộ gác so vân tay bản gốc và bảng phủ; gác bản sửa thiết kế có kiểm độc lập, điều phối tự khoá. |
| 1.10 trước | Phiên nối trước 1.11: Sổ người so mật khẩu, tên đăng nhập, ô Giữ đăng nhập (câu 259) | LÀM GỌN | 30 | Cần để đăng nhập; gác sổ khoá tạm và mọi lệnh cứu. |
| 1.8f | Mốc neo ngoài sổ vết, lệnh nhận lại sổ (câu 254, 257) | GÁC | | Thuần chống quay lùi sổ vết. |
| 1.8h | Che thêm các mẫu khoá còn sót | GÁC | | Thuần an toàn; hàm che đã có vẫn chạy. |
| 1.3 ngắn | Hàm `xuat` bỏ ô dấu của ngữ cảnh người | GÁC | | Thuần an toàn. |
| kết nối trần | Bỏ kết nối trần của kho trước 2.10 | GÁC | | Thuần an toàn. |
| lệnh cứu | Lệnh cứu khi mất chìa bằng mã khôi phục (câu 260, 261) | GÁC | | Bản tạm đã gộp vào 1.6t: mất chìa thì làm chìa mới và nhập lại khoá, như Javis. |
| 0.1 bước 9 | Thử cửa chặn với Claude Code thật | LÀM GỌN | 24 | Gộp vào lát 3.4 khi anh đăng nhập Claude; không tính phiên riêng. |
| 0.2 | Ngăn tài khoản Windows từng người | GÁC | | Thuộc Phần 14. |
| 0.3 | Thử sống ChatGPT gói qua Codex | LÀM | 24 | Phải biết chạy được trước lát 3.6; cần anh 15 phút. |
| 0.4 | Thử sống POS và MySpa | LÀM | 16 | Phải biết nối bằng gì trước lát 9.4, 9.5; cần tên phần mềm. |
| 0.5 | Thử bấm, gõ ứng dụng trên máy | KHÔNG CẦN | | Đi theo lát 6.11, 6.12 là thứ Javis chưa có. |
| 0.6 bước 4 | Tạo Zalo Bot thử | LÀM | 22, 23 | Cần trước lát 8.7. |
| 0.7 | Chọn ứng dụng vẽ ảnh | LÀM | 27 | Cần trước lát 9.13; anh chọn và mở tài khoản. |
| 0.11 | Gói Grok và gói Gemini | LÀM GỌN | 24 | Thử chạy được là đủ; gác phần "khoá hết công cụ sẵn mới cho dùng" (câu 223). |
| 0.8 tới 0.10 | Thay ca mẫu của bộ bài cửa A bằng việc thật của anh | GÁC | | Chỉ phục vụ cửa A. |
| cửa A | Cửa kiểm nặng sau Phần 4 | GÁC | | Câu 264; xem câu hỏi 9 ở mục 6 về phần đo chất lượng. |
| cửa B | Cửa kiểm nặng sau Phần 13 | GÁC | | Như trên. |
| kiểm an toàn | Các lượt kiểm an toàn độc lập | GÁC | | Câu 264. |
| đọc đối chiếu | Phiên đọc đối chiếu sau mỗi phần | LÀM GỌN | | Gộp vào lát chốt: chỉ soát đủ tính năng và đúng câu trả lời, không soát Nguyên lý, không phá thử bài. |
| thử sống | mới: phiên thử sống ở năm mốc (sau Phần 4, 8, 9, 12, 13) | LÀM GỌN | | Mọi bài nhanh chạy với model giả; không thử bằng model và tài khoản thật thì ngày anh mở lên dễ hỏng hàng loạt. |

### Phần 1, còn lại

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 1.10 | Khung máy chủ, hai cổng, chỗ cắm (bốn phiên a tới d) | LÀM GỌN | 30, 35 | Không có máy chủ thì không có gì chạy; gác giới hạn nhịp vết của người lạ và việc đóng cổng khi sổ vết lệch mốc. |
| 1.11 | Đăng nhập và hai lớp | LÀM GỌN | 30 | Đăng nhập mật khẩu và phiên như Javis; hai lớp là tuỳ chọn như Javis, gác luật bắt buộc (câu 61). |
| 1.12 | PRODUCT.md, DESIGN.md, bộ quét giao diện | LÀM | 29 | Khoảng 50 màn sau dựng theo đây; bỏ thì giao diện loạn. |
| 1.13 | Trang đăng nhập, tài khoản, thiết bị | LÀM | 30 | Javis có. |
| 1.14 | Trang Người và cấp | LÀM GỌN | 05, 30 | Javis có bảng vai Telegram; gác việc tự xoá ngăn riêng sau 90 ngày; nút mời mở hay khoá tuỳ câu hỏi 2. |
| 1.15 | Lát chốt Phần 1 | LÀM GỌN | | Giữ băng một ngày và soát mã NHỎ; gác chạy trên Linux và trang bài kiểm. |

### Phần 2. Cửa quyền, thẻ hỏi, cổng công cụ

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 2.1 | Hàm quyết, phần bộ não và máy | LÀM GỌN | 16, 33 | Làm bảng cấp người nhân ba nấc, bên chặt hơn thắng, như Javis; gác luật tạm một ngăn và mọi ô ra thẻ tuỳ câu hỏi 3. |
| 2.2 | Hàm quyết, phần ứng dụng, khách, nhóm | LÀM GỌN | 16 | Làm trần quyền theo lượt và mỗi nấc chặn gì; gác các ô chỉ để siết. |
| 2.3 | Dấu ý định và nhãn chữ lạ | GÁC | | Javis không phân biệt lệnh rõ với điều tự nghĩ; ô ý định vẫn nằm trong hợp đồng, điền giá trị mặc định. |
| 2.4 | Một ngăn: một hàm mở tiến trình | LÀM GỌN | 33 | Giữ đúng một hàm mở tiến trình (ranh giới để sau này cắm ngăn); gác luật "anh vắng thì không chạy lệnh máy" tuỳ câu hỏi 4. |
| 2.5 | Móc chặn công cụ của Claude Code | LÀM GỌN | 33 | Làm một lớp móc để công cụ sẵn của Claude Code đi qua Cổng và giữ ghi tệp trong bộ não như Javis; gác lớp thứ hai độc lập (câu 200). |
| 2.6 | Thẻ hỏi | LÀM GỌN | 33 | Javis có thẻ duyệt và thẻ xin duyệt của Team; làm mở thẻ, bấm, hết hạn; gác gõ mã, vân tay đính kèm, phép xét lại nhiều điều kiện. |
| 2.7 | Dừng khẩn, giới hạn số lượng, gom thẻ | LÀM GỌN | 33 | Làm nút dừng khẩn (Javis có); gác giới hạn số lượng và gom thẻ. |
| 2.8 | Hồ sơ công cụ, kiểm tham số | LÀM | 16, 33, 35 | Đây là trung tâm kết nối chung cho mọi model của Javis. |
| 2.9 | Làm một lần, kết quả dài | LÀM | 16, 25, 33, 35 | Chống gửi trùng và cất kết quả lớn, Javis có. |
| 2.10 | Công cụ tệp, chặn đường gửi lén | LÀM GỌN | 13, 30, 33 | Làm công cụ tệp trong bộ não; gác phần chặn gửi lén và việc đóng kho khoá chỉ cho Cổng mở. |
| 2.11 | Luật riêng: cấm tuyệt đối, bản đồ kho | LÀM GỌN | 33 | Làm ba luật anh đang dùng ở Javis (cổng thuế chỉ tải, bản đồ kho Drive, cấm đụng nơi Chrome giữ mật khẩu); gác thẻ sửa luật và xin ngoại lệ. |
| 2.12 | Một ngăn: trình duyệt của Zero, MCP tự viết, tệp lạ | GÁC | | Toàn luật tạm của câu 220 tới 223. |
| 2.13 | Lát chốt Phần 2 | LÀM GỌN | | Giữ băng một ngày và soát NHỎ; gác trang thử quyền. |

### Phần 3. Sổ việc, vòng chạy, model

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 3.1 | Sổ việc | LÀM | 08, 33 | Vòng đời việc nền của Javis. |
| 3.2 | Vòng chạy và điều kiện dừng | LÀM | 07, 33, 35 | Lượt chat là việc của máy chủ, phanh khi kẹt vòng. |
| 3.3 | Việc phụ, việc nhiều ngày, mức đầy | LÀM | 33, 35 | Javis có trinh sát nền và việc do nền tảng khởi động. |
| 3.4 | Bộ nối Claude Code gốc | LÀM | 24, 35 | Model chính; cần anh đăng nhập. |
| 3.5 | Bộ nối Claude API, OpenRouter, máy tại chỗ | LÀM | 24, 25, 35 | Javis có nhiều nhà API. |
| 3.6 | Bộ nối ChatGPT gói qua Codex | LÀM GỌN | 24, 33, 35 | Javis có; gác luật "chưa khoá hết công cụ thì chưa dùng". |
| 3.7 | Chọn model theo loại việc, hết lượt, dự phòng | LÀM | 24 | Javis có thứ tự chính và dự phòng. |
| 3.8 | Phiếu đạt, ghim bản, việc nền xuống model rẻ | LÀM GỌN | 08, 32 | Làm tự thử lại, nghỉ khi hết lượt, bậc model; gác phiếu đạt bắt buộc trước khi dùng một model. |
| 3.9 | Gói theo người, nhiều tài khoản, phanh tiền | LÀM | 24, 25 | Javis có. |
| 3.10 | Trang Model | LÀM | 24 | Javis có. |
| 3.11 | Bộ nối Grok gói | LÀM GỌN | 24, 35 | Như 3.6. |
| 3.12 | Bộ nối Gemini gói qua Antigravity | LÀM GỌN | 24, 35 | Như 3.6. |
| 3.13 | Model và tài khoản theo từng bộ não | LÀM | 24 | Javis có (câu 150). |
| 3.14 | Lát chốt Phần 3: ô chat thử | LÀM GỌN | 01 | Đây là lần đầu chat được với Zero; giữ ô chat thử, băng, soát NHỎ. |

### Phần 4. Ngữ cảnh, trí nhớ, bộ kiểm

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 4.1 | Hiến chương của Zero, kho bản dùng chung | LÀM GỌN | 35 | Zero phải có lời chỉ dẫn gốc; gác việc chạy bộ ca ba lần bằng model thật trước khi gieo. |
| 4.2 | Dựng ngữ cảnh | LÀM | 12, 25, 35 | Javis có; nối luôn hàm che đã viết vì không tốn thêm. |
| 4.3 | Nén hội thoại dài | LÀM | 01, 02, 25, 35 | Javis có. |
| 4.4 | Ghi nhớ, nhớ riêng, nhớ chung, Hoàn tác | LÀM | 15, 33, 34 | Javis có. |
| 4.5 | Đối chiếu số, công cụ tính | LÀM | 33, 35 | Chất lượng, không phải khoá: chặn sai số là điều anh khó chịu nhất (câu 18). |
| 4.6 | Nguồn chuẩn, trích dẫn, tài liệu hết hạn | LÀM | 35 | Như trên. |
| 4.7 | Bộ kiểm tách người làm | LÀM GỌN | 09, 34 | Làm bước kiểm chứng của quy trình và việc như Javis; gác phiếu kiểm bắt buộc cho mọi việc và bốn luật chấm bằng bộ ca. |
| 4.8 | Bộ chạy bài nặng, phát lại việc cũ | GÁC | | Chỉ phục vụ hai cửa; mã 25.21 (số liệu từng việc) dời sang lát 13.7. |
| 4.9 | Mục lục trí nhớ, cổng đọc tri thức, báo điều trái nhau | LÀM | 15 | Javis có. |
| 4.10 | Lát chốt Phần 4 | LÀM GỌN | | Gác chạy trên Linux. |

### Phần 5. Khung web và Trò chuyện

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 5.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 5.2 | Khung trang, màu, ngôn ngữ, điện thoại | LÀM | 29, 31 | Javis có. |
| 5.3 | Tải nhanh, ô chọn bộ não | LÀM | 12, 35 | Javis có; lát to (17 mã), dễ phải tách đôi. |
| 5.4 | Dòng chat hiện dần, gõ, gửi, dừng | LÀM | 01 | Javis có. |
| 5.5 | F5 và nhiều tab | LÀM | 01, 02 | Javis có; lát to. |
| 5.6 | Nội dung trong tin, cuộn dài | LÀM | 01 | Javis có. |
| 5.7 | Ô soạn, đính kèm | LÀM | 01, 29 | Javis có; lát to. |
| 5.8 | Lệnh gạch chéo, kế hoạch, chọn model | LÀM | 01, 17, 24 | Javis có; lát to. |
| 5.9 | Thẻ, hỏi bằng nút, trang xem nhanh | LÀM | 01, 29 | Javis có. |
| 5.10 | Vì sao và dòng model | LÀM | 01, 24 | Javis có dòng nguồn và huy hiệu model. |
| 5.11 | Dòng Đã nhớ, Hoàn tác, màn trí nhớ | LÀM | 15 | Javis có. |
| 5.12 | Lịch sử và tìm kiếm | LÀM | 02 | Javis có. |
| 5.13 | Tua lại, trích dẫn, ghim, cảm xúc | LÀM | 01, 02 | Javis có. |
| 5.14 | Dự án | LÀM | 02 | Javis có. |
| 5.15 | Cài đặt giao diện, thương hiệu, âm thanh | LÀM | 29 | Javis có. |
| 5.16 | Thanh bên, link sâu, đủ trang như Javis cũ | LÀM | 12, 29 | Javis có (câu 41). |
| 5.17 | Nhắn thêm giữa chừng, chip đang làm | LÀM | 01 | Javis có. |
| 5.18 | Lát chốt Phần 5 | LÀM GỌN | | Băng và soát NHỎ. |

### Phần 6. Máy, code, trình duyệt, Office

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 6.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 6.2 | Lệnh máy và thẻ Bắt đầu | LÀM GỌN | 28, 30, 33 | Làm lệnh máy, rào chặn lệnh phá máy, cửa sổ lệnh chỉ tại máy như Javis; gác thẻ Bắt đầu cho mỗi việc khi anh ở ngoài. |
| 6.3 | Cửa sổ dòng lệnh, lệnh chạy lâu | LÀM | 08, 28 | Javis có. |
| 6.4 | Trang Coding, thư mục, nhánh, mốc quay lại | LÀM | 28 | Javis có; lát to. |
| 6.5 | Làm code tới khi đạt bài kiểm | LÀM | 28 | Javis có. |
| 6.6 | Nối GitHub, quét khoá | LÀM | 28, 33 | Javis có cả phần quét khoá trong diff. |
| 6.7 | Đẩy, theo dõi kiểm tra, gộp | LÀM | 28 | Javis có. |
| 6.8 | Dùng trình duyệt thay anh | LÀM GỌN | 28, 18 | Cần cho canh trang và cổng thuế; gác hồ sơ trình duyệt riêng theo ngăn, giữ luật cấm nơi Chrome giữ mật khẩu. |
| 6.9 | Word, Excel, slide | LÀM | 27 | Javis có. |
| 6.10 | Bấm và gõ trên máy: nền, xin phép, nhả tay | LÀM GỌN | 17, 28 | Làm khu Phần mềm trên máy, mở và đóng ứng dụng như Javis; gác phần xin phép từng ứng dụng. |
| 6.11 | Word, Excel, PowerPoint, Zalo trên máy | KHÔNG CẦN | | Javis chưa có việc bấm gõ trong các ứng dụng này; câu hỏi 6. |
| 6.12 | Phần mềm kế toán, thuế | KHÔNG CẦN | | Như trên. |
| 6.13 | Đưa phiên Claude Code sang | LÀM | 28 | Javis có. |
| 6.14 | Gắn kho vào cuộc trò chuyện | LÀM | 02, 28 | Javis có. |
| 6.15 | Lát chốt Phần 6 | LÀM GỌN | | Băng và soát NHỎ. |

### Phần 7. Trang Việc và báo tin

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 7.1 | Bốn cách khởi động, lỡ giờ | LÀM | 07 | Nhắc hẹn, lịch lặp, vòng lặp của Javis. |
| 7.2 | Khuôn duyệt của việc gửi theo lịch | LÀM GỌN | 07, 33 | Làm đặt lịch bằng lời và ba mức quyền của việc, mặc định Toàn quyền như Javis; gác khuôn duyệt và cổng sẵn sàng. |
| 7.3 | Canh và cổng có gì mới | LÀM | 07, 33 | Javis có. |
| 7.4 | Lịch khó, nhật ký chạy | LÀM | 07 | Javis có. |
| 7.5 | Tiến trình công khai nhỏ | GÁC | | Thuần cách ly; webhook và link chia sẻ tạm do máy chủ chính nhận, code vẫn để riêng một thư mục. |
| 7.6 | Webhook: nhận bền | LÀM | 10, 35 | Javis có. |
| 7.7 | Webhook: hành động và màn hình | LÀM | 10 | Javis có. |
| 7.8 | Trang Việc | LÀM | 08, 33 | Javis có. |
| 7.9 | Việc hỏi lại và việc nhiều bước | LÀM | 08, 09 | Javis có; lát to (10 mã LỚN). |
| 7.10 | /goal và thẻ Zero đang hướng tới | LÀM | 01, 11 | Javis có. |
| 7.11 | Chuông và luật báo tin | LÀM | 03, 06 | Javis có. |
| 7.12 | Việc của tôi, chuỗi ngày, huy hiệu | LÀM | 11 | Javis có. |
| 7.13 | Lịch hẹn, thói quen | LÀM | 11 | Javis có. |
| 7.14 | Quy trình có sẵn | LÀM | 09 | Javis có. |
| 7.15 | Công tắc AI tự vận hành | LÀM | 08 | Javis có. |
| 7.16 | Bảng gợi ý và bước lọc đáng nói | LÀM | 03, 34 | Javis có (câu 118, 131). |
| 7.17 | Thông báo đẩy về máy, nút Cần và Không cần | LÀM | 06 | Javis có. |
| 7.18 | Khuôn: năm lần đầu, mẫu cố định hay model viết, tiền | GÁC | | Thuần siết việc theo lịch; Javis chạy luôn. |
| 7.19 | Lát chốt Phần 7 | LÀM GỌN | | Băng và soát NHỎ. |

### Phần 8. Telegram, Zalo Bot, giọng nói

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 8.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 8.2 | Bot theo bộ não, người lạ | LÀM GỌN | 05 | Làm bot riêng từng bộ não và từ chối người lạ; gác giới hạn nhịp vết; ai được nhắn bot tuỳ câu hỏi 2. |
| 8.3 | Cấp người trong nhóm | LÀM | 05 | Bốn vai Telegram của Javis. |
| 8.4 | Thẻ trên Telegram, cách nói như người, gọi @bot | LÀM | 05, 06 | Javis có, gồm cả luật chỉ nhắn điều cần anh quyết. |
| 8.5 | Cùng hội thoại với web, mất mạng | LÀM | 02, 05 | Javis có. |
| 8.6 | Gửi nhận tệp, ảnh, video | LÀM | 05 | Javis có. |
| 8.7 | Zalo Bot cho người trong bộ não | LÀM | 22, 23 | Javis có. |
| 8.8 | Nghe giọng nói | LÀM | 05, 26 | Javis có. |
| 8.9 | Đọc thành tiếng | LÀM | 26 | Javis có. |
| 8.10 | Gọi thoại | LÀM | 26 | Bản cơ bản theo câu 63. |
| 8.11 | Gọi hẹn giờ, điều khiển bằng lời | LÀM | 06, 26 | Javis có. |
| 8.12 | Giao việc, chen ngang, dừng bằng giọng | LÀM | 26 | Javis có; lát to. |
| 8.13 | Lát chốt Phần 8 | LÀM GỌN | | Băng và soát NHỎ; đợt anh dùng thử giữa đường (câu 192) bỏ theo câu 264, thay bằng phiên thử sống. |

### Phần 9. Ứng dụng, web, Zero Library, AI bên ngoài

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 9.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 9.2 | Ổ kết nối, ba mức, cấp nào được xem | LÀM | 16 | Javis có. |
| 9.3 | Đăng nhập dịch vụ, nhiều tài khoản | LÀM | 16, 35 | Javis có. |
| 9.4 | POS | LÀM | 15, 16 | Anh dùng hằng ngày; cần tên phần mềm. |
| 9.5 | MySpa | LÀM | 16 | Câu 26 ghi bắt buộc; chưa chắc Javis đang nối, xem mục "chưa chắc" ở cuối. |
| 9.6 | Google | LÀM | 16 | Qua Composio (câu 207). |
| 9.7 | Meta Ads, Composio, API tự khai | LÀM | 16 | Javis có. |
| 9.8 | MCP tự viết | LÀM GỌN | 16, 17, 33 | Làm thêm MCP, tạo công cụ từ chat, ghim mô tả công cụ như Javis; gác luật tạm "chưa bật khi chưa có ngăn". |
| 9.9 | Zero Library: kiểm duyệt rồi mới vào kho | LÀM GỌN | 17, 33 | Làm cài gói hai bước và kiểm tài sản mới như Javis; gác phiếu kiểm riêng cho ứng dụng chạy trên máy chủ hãng (câu 205). |
| 9.10 | Zero Library: cài, gỡ, cập nhật gói | LÀM | 17 | Javis có; lát to. |
| 9.11 | Kỹ năng | LÀM | 12, 17 | Javis có. |
| 9.12 | Công cụ cài thêm, tự ghim công cụ hay dùng | LÀM | 16, 17 | Javis có. |
| 9.13 | Vẽ và xem ảnh qua ứng dụng | LÀM | 27 | Khác Javis theo câu 97; cần anh chọn ứng dụng vẽ. |
| 9.14 | Tìm web, đọc trang, YouTube | LÀM | 18 | Javis có. |
| 9.15 | Canh trang, đăng nhập đã lưu | LÀM | 18 | Javis có. |
| 9.16 | Claude Code và AI bên ngoài nối vào | LÀM | 01, 12, 16, 35 | Javis có. |
| 9.17 | Cổng thuế: tải hoá đơn mua vào | LÀM | 18 | Việc anh đang chạy thật ở Javis (câu 153). |
| 9.18 | Lát chốt Phần 9 | LÀM GỌN | | Gác chạy trên Linux. |

### Phần 10. Bộ não trên web

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 10.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 10.2 | Tạo, đổi tên, xoá, màn thùng rác, mục lạ ở gốc | LÀM | 12 | Javis có. |
| 10.3 | Xuất, nhập, mở thư mục có sẵn | LÀM | 12, 13 | Javis có. |
| 10.4 | Trang Tệp | LÀM | 12, 13 | Javis có. |
| 10.5 | Trình sửa ghi chú | LÀM | 13 | Javis có. |
| 10.6 | Ghi chú ngày | LÀM | 13 | Javis có. |
| 10.7 | Nguồn, Wiki, tự dọn mỗi ngày | LÀM | 15, 34 | Javis có. |
| 10.8 | Đồ thị tri thức, hiệu ứng galaxy, tua thời gian | LÀM | 14 | Javis có; lát to. |
| 10.9 | Link chia sẻ | LÀM | 19 | Javis có; tạm do máy chủ chính phục vụ vì 7.5 gác. |
| 10.10 | Cây thư mục và link tệp trong chat | LÀM | 13 | Javis có. |
| 10.11 | Ảnh, khối truy vấn, tick việc trong ghi chú | LÀM | 11, 13 | Javis có. |
| 10.12 | Lát chốt Phần 10 | LÀM GỌN | | Băng và soát NHỎ. |

### Phần 11. Chuyên gia, Team, cải tiến, linh vật

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 11.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 11.2 | Hồ sơ chuyên gia | LÀM | 03 | Javis có. |
| 11.3 | Phòng riêng, tài liệu, trí nhớ chuyên gia | LÀM | 03, 15 | Javis có. |
| 11.4 | Zero gọi chuyên gia, thiếu thì hỏi | LÀM | 03 | Javis có. |
| 11.5 | Xuất, nhập chuyên gia, Team, gói công thức | LÀM | 03, 04, 34 | Javis có. |
| 11.6 | Phòng Team: tạo, thành viên, quyết định | LÀM | 02, 04 | Javis có. |
| 11.7 | Việc của Team, góp ý cho nhau, người kiểm riêng | LÀM | 04, 34 | Javis có. |
| 11.8 | Phiếu lỗi và đề xuất sửa | LÀM | 34 | Javis có; lát to (10 mã LỚN). |
| 11.9 | Xếp hạng cần sửa, áp dụng, quay về bản trước | LÀM GỌN | 34 | Làm áp dụng và quay về; gác việc chạy bộ ca ba lần bằng model thật, thay bằng người bấm áp dụng. |
| 11.10 | Linh vật | LÀM | 29 | Javis có. |
| 11.11 | Văn phòng 3D | LÀM | 04, 29 | Javis có; lát to. |
| 11.12 | Đọc lại chat mỗi đêm, đề xuất điều nên nhớ | LÀM | 34 | Javis có (câu 104). |
| 11.13 | Mục tiêu phòng ban của Team | LÀM | 04 | Javis có. |
| 11.14 | Bảng Nhịp của chuyên gia và Team | LÀM | 03 | Javis có. |
| 11.15 | Danh sách chuyên gia: tìm, nhóm, ghim | LÀM | 03 | Javis có. |
| 11.16 | Mục tiêu dài của chuyên gia | LÀM | 03 | Javis có. |
| 11.17 | Nhắn trong phòng Team, tệp, ai trả lời | LÀM | 04 | Javis có. |
| 11.18 | Trình sửa và menu linh vật | LÀM | 29 | Javis có. |
| 11.19 | Lát chốt Phần 11 | LÀM GỌN | | Băng và soát NHỎ. |

### Phần 12. Khách hàng

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 12.1 | Bộ bài cửa B: trả lời, giá, số liệu | GÁC | | Chỉ phục vụ cửa B. |
| 12.2 | Bộ bài cửa B: gọi người, dụ lấy tin | GÁC | | Chỉ phục vụ cửa B. |
| 12.3 | Ổ cắm kênh, sổ hội thoại khách | LÀM | 23, 35 | Javis có. |
| 12.4 | Phạm vi từng nick, Trang, nhóm, cuộc chat | LÀM | 22 | Javis có. |
| 12.5 | Zalo cá nhân: đọc | LÀM | 22 | Javis có; lát to (9 mã LỚN). |
| 12.6 | Zalo cá nhân: gửi | LÀM | 22 | Javis có. |
| 12.7 | Hộp thư khách | LÀM | 20 | Javis có. |
| 12.8 | Bot: tạo, quyền, giờ trực | LÀM | 21 | Javis có; lát to (10 mã LỚN). |
| 12.9 | Trả lời khách, gộp tin | LÀM | 21 | Javis có; lát to. |
| 12.10 | Cổng kiểm câu trả lời | LÀM GỌN | 21 | Làm cổng kiểm như Javis; gác phần soát mẫu số tài khoản còn lọt. |
| 12.11 | Gọi người, hẹn báo lại, chạm trần tiền | LÀM | 21 | Javis có. |
| 12.12 | Lên đơn và đặt lịch; một kênh chạy trọn | LÀM GỌN | 21 | Bot Javis lên đơn được qua ứng dụng; làm đơn nháp có nhân viên bấm; gác bộ đếm 50 đơn. |
| 12.13 | Zalo OA, Messenger, bình luận | LÀM | 20, 23 | Javis có; chờ hãng xét duyệt. |
| 12.14 | Khung chat trên website | KHÔNG CẦN | | Javis chưa có kênh này; câu hỏi 6. |
| 12.15 | Telegram cho khách | LÀM | 05 | Javis có (câu 133). |
| 12.16 | Threads: bình luận dưới bài | LÀM | 23 | Javis có (câu 133). |
| 12.17 | Soạn giúp, học từ câu nhân viên | LÀM | 20, 21 | Javis có. |
| 12.18 | Hồ sơ khách, hạn lưu, xoá | LÀM GỌN | 20 | Làm hồ sơ khách và thống kê; gác khách gõ mã xin xoá và việc bỏ chữ trong vết (câu 245, 256). |
| 12.19 | Nhóm khách: nói hay im, nhường người | LÀM | 20, 21 | Javis có. |
| 12.20 | Ảnh, tệp, video của khách | LÀM | 21 | Javis có. |
| 12.21 | Lúc Claude API hỏng | KHÔNG CẦN | | Đường dự phòng riêng cho khách là mới; dự phòng chung đã có ở lát 3.7. |
| 12.22 | Thao tác trên từng khách: chặn, ẩn, chế độ trả lời | LÀM | 02, 20 | Javis có. |
| 12.23 | Lát chốt Phần 12 | LÀM GỌN | | Băng và soát NHỎ. |

### Phần 13. Cài đặt, chi phí, sao lưu, từ xa, chuyển nhà

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 13.1 | Bộ bài cửa B của phần này | GÁC | | Chỉ phục vụ cửa B. |
| 13.2 | Sao lưu và khôi phục | LÀM GỌN | 32 | Làm sao lưu mỗi đêm và khôi phục; gác nút nhận lại sổ vết và việc thử khôi phục định kỳ. |
| 13.3 | Tự chạy cùng máy, người canh | LÀM | 28, 32, 35 | Javis có. |
| 13.4 | Cập nhật và quay về | LÀM | 32 | Javis có. |
| 13.5 | Bộ cài | LÀM | 32 | Javis có. |
| 13.6 | Vào từ xa | LÀM GỌN | 30, 31 | Làm link tạm, chặn robot như Javis; gác hai lớp bắt buộc khi vào từ ngoài tuỳ câu hỏi 8. |
| 13.7 | Chi phí | LÀM | 25 | Javis có; nhận thêm mã 25.21 từ lát 4.8. |
| 13.8 | Bảng số vận hành, soát mẫu, bốn điều kiện mở nhóm | GÁC | | Thuần cửa mở nhóm; Javis không có. |
| 13.9 | Cài đặt, lần đầu dùng, hỏi cách dùng, dọn tệp | LÀM | 13, 32 | Javis có. |
| 13.10 | Mang phần cũ sang, chạy song song | LÀM | 12, 15 | Không mang sang thì anh không có dữ liệu thật để dùng; anh tích từng phần (câu 12). |
| 13.11 | Lát chốt toàn bộ | LÀM GỌN | | Soát đủ 611 mã LỚN còn giữ, băng một ngày; gác phần đếm bài an toàn. |

### Phần 14. Ngăn riêng

| Mã | Tên | Loại | Nhóm | Lý do |
|---|---|---|---|---|
| 14.1 | Ngăn tài khoản Windows và người chạy hộ | GÁC | | Thuần cách ly; ở Javis hai mã 30.28, 33.50 cũng đang tắt sẵn. |
| 14.2 | Đường ra mạng của ngăn lệnh, ngăn trình duyệt, tệp lạ | GÁC | | Thuần cách ly. |
| 14.3 | Chuyển chỗ chạy sang ngăn | GÁC | | Thuần cách ly. |
| 14.4 | Đăng nhập gói Claude của từng người trong ngăn | GÁC | | Thuần cách ly. |
| 14.5 | Mở cổng cho người khác: tự thử ngăn, gỡ luật tạm | GÁC | | Thuần cách ly; việc mở cho người khác xem câu hỏi 2. |
| 14.6 | Lát chốt Phần 14 | GÁC | | Đi theo cả phần. |

### Tổng

| Khối | LÀM | LÀM GỌN | GÁC | KHÔNG CẦN | Cộng |
|---|---|---|---|---|---|
| Nợ, Bước 0, cửa kiểm | 4 | 7 | 11 | 1 | 23 |
| Phần 1 còn lại | 2 | 4 | 0 | 0 | 6 |
| Phần 2 | 2 | 9 | 2 | 0 | 13 |
| Phần 3 | 9 | 5 | 0 | 0 | 14 |
| Phần 4 | 6 | 3 | 1 | 0 | 10 |
| Phần 5 | 16 | 1 | 1 | 0 | 18 |
| Phần 6 | 8 | 4 | 1 | 2 | 15 |
| Phần 7 | 15 | 2 | 2 | 0 | 19 |
| Phần 8 | 10 | 2 | 1 | 0 | 13 |
| Phần 9 | 14 | 3 | 1 | 0 | 18 |
| Phần 10 | 10 | 1 | 1 | 0 | 12 |
| Phần 11 | 16 | 2 | 1 | 0 | 19 |
| Phần 12 | 15 | 4 | 2 | 2 | 23 |
| Phần 13 | 6 | 3 | 2 | 0 | 11 |
| Phần 14 | 0 | 0 | 6 | 0 | 6 |
| **Cộng** | **133** | **50** | **32** | **5** | **220** |

Riêng 197 lát của Phần 1 tới 14: LÀM 129, LÀM GỌN 43, GÁC 21, KHÔNG CẦN 4.

## 2. Soát ngược: từng nhóm tính năng Javis nằm ở lát nào

Nguồn: `phu-tinh-nang.tsv` (669 mã LỚN). Số trong ngoặc ở cột Lát là số mã LỚN lát đó mang. Cột cuối ghi món anh đã bỏ kèm số câu, và chỗ đường chạy nhanh làm gọn hay gác.

| Nhóm | Số LỚN | Lát mang | Anh đã bỏ hay đổi (số câu) | Chạy nhanh đụng gì |
|---|---|---|---|---|
| 01 Trò chuyện | 40 | 4.3, 5.4 tới 5.10, 5.13, 5.17, 7.10, 9.16 | Không bỏ món LỚN nào | Đủ |
| 02 Phiên, lịch sử, dự án | 20 | 4.3, 5.5, 5.12, 5.13, 5.14, 6.14, 8.5, 11.6, 12.22 | Nhật ký chat thành tệp (mã NHỎ 15.16) bỏ, câu 174 | Đủ |
| 03 Chuyên gia | 19 | 7.16, 11.2 tới 11.5, 11.14, 11.15, 11.16 | Bỏ 03.12 Javis Core (106); 03.35 hạn mức gợi ý (131); 03.41, 03.47 chuyên gia tự thức (20, 132). Chat chuyên gia luôn theo model của bộ não (178) | Đủ phần còn giữ |
| 04 Team | 17 | 11.5, 11.6, 11.7, 11.11, 11.13, 11.17 | 04.19 chỉ giữ dạng hẹp (130) | Đủ |
| 05 Telegram | 20 | 8.2 tới 8.6, 8.8, 12.15 | Bỏ 05.9 tự chọn model theo tin (103, 134). Mỗi bộ não một bot (25) | 8.2 làm gọn; ai được nhắn tuỳ câu hỏi 2 |
| 06 Thông báo | 10 | 7.11, 7.17, 8.11 | Bỏ 06.20 tắt tiếng từng trợ lý (106); mã NHỎ 06.18, 06.24 (169), 06.26, 06.12, 06.27 (170). Không có bản tin sáng (24) | Đủ phần còn giữ |
| 07 Việc theo lịch và lặp | 13 | 7.1 tới 7.4 | Mã NHỎ 07.22 (179), 07.28 (180) bỏ. Gộp một trang Việc (23) | 7.2 làm gọn; 7.18 gác: việc theo lịch chạy luôn như Javis |
| 08 Bảng việc nền | 16 | 3.1, 3.8, 6.3, 7.8, 7.9, 7.15 | Không bỏ | 3.8 làm gọn |
| 09 Quy trình nhiều bước | 8 | 4.7, 7.9, 7.14 | Không bỏ | 4.7 làm gọn |
| 10 Webhook | 13 | 7.6, 7.7 | Bỏ 10.13 công cụ dòng lệnh (123) | 7.5 gác: máy chủ chính nhận webhook |
| 11 Việc của tôi và lịch | 12 | 7.10, 7.12, 7.13 | Bỏ 11.10 chương trình buổi sáng (107) | Đủ phần còn giữ |
| 12 Bộ não | 15 | 1.9 (xong), 4.2, 5.3, 9.11, 9.16, 10.2, 10.3, 10.4 | Không bỏ. Chép bộ não lên GitHub bỏ (99) | Tạo bộ não chỉ tại máy (253): chặt hơn Javis, đề nghị giữ |
| 13 Tệp và trình sửa | 19 | 2.10, 10.3 tới 10.6, 10.10, 10.11, 13.9 | Bỏ 13.36 chữa tệp hỏng bản cũ (110) | 2.10 làm gọn |
| 14 Đồ thị tri thức | 8 | 10.8 | Không bỏ | Đủ |
| 15 Bộ nhớ, Wiki | 15 | 4.4, 4.9, 5.11, 9.4, 10.7, 11.3 | Bỏ 15.18 điều quan trọng phải duyệt mới nhớ (122). Chỉ nhớ điều người nói (29) | Đủ |
| 16 Kết nối ứng dụng, mức quyền | 29 | 2.1, 2.2, 2.8, 2.9, 9.2, 9.3, 9.6, 9.7, 9.8, 9.12, 9.16 | Bỏ 16.42 Substack (119). Google qua Composio (207) | 2.1, 2.2 làm gọn: ba nấc như Javis |
| 17 Skill, plugin, chợ | 25 | 6.10, 9.8 tới 9.12 | Bỏ 17.26 móc quanh mỗi lệnh gọi công cụ (109) | 9.9 làm gọn |
| 18 Đọc web, canh trang | 5 | 9.14, 9.15 | Không bỏ | Đủ |
| 19 Chia sẻ | 8 | 10.9 | Không bỏ | Đủ |
| 20 Hộp thư khách | 15 | 12.7, 12.13, 12.17, 12.18, 12.22 | Không bỏ | 12.18 làm gọn |
| 21 Bot trả lời khách | 34 | 12.8 tới 12.11, 12.17, 12.19, 12.20 | Bỏ 21.45 nhãn bot trên việc nền (111) | Chạy được hay không tuỳ câu hỏi 2 |
| 22 Zalo cá nhân | 16 | 8.7, 12.4, 12.5, 12.6 | Không bỏ | Đủ |
| 23 Kênh khách khác | 17 | 8.7, 12.3, 12.13, 12.16 | Bỏ 8 món: WhatsApp, WeChat, Slack, Lark, Discord (133), 23.18 (122), 23.20, 23.21 Botcake (119) | Đủ phần còn giữ |
| 24 Model và gói | 25 | 3.4 tới 3.7, 3.9 tới 3.12, 5.8 | Bỏ 24.14 (134), 24.15, 24.27, 24.28 (121). Chat chuyên gia theo model bộ não (178) | 3.6, 3.11, 3.12 làm gọn |
| 25 Token và chi phí | 20 | 2.9, 3.5, 3.9, 4.2, 4.3, 13.7 | Bỏ 25.5 báo cáo token thứ Hai, 25.8 giữ ấm bộ nhớ đệm (122) | 25.21 dời sang 13.7; 25.22 (công cụ đo cho người làm phần mềm) gác theo 4.8 |
| 26 Giọng nói | 23 | 8.8 tới 8.12 | Bỏ 26.7, 26.9, 26.11, 26.26: các đường gọi Live (137); mã NHỎ 26.50 (179) | Đủ phần còn giữ |
| 27 Ảnh, tài liệu văn phòng | 5 | 6.9, 9.13 | Bỏ 27.6, 27.8 (129). Vẽ qua ứng dụng, không qua gói ChatGPT (97, 204) | Cần anh chọn ứng dụng vẽ |
| 28 Coding, terminal, GitHub | 28 | 6.2 tới 6.7, 6.10, 6.13, 6.14, 13.3 | Bỏ 28.61 javis-cli (128) | 6.2 làm gọn |
| 29 Giao diện, linh vật | 21 | 5.2, 5.7, 5.9, 5.15, 5.16, 11.10, 11.11, 11.18 | Bỏ 29.32 lời mời sao GitHub (128) | Đủ |
| 30 Đăng nhập và bảo mật | 17 | 1.6, 1.8 (xong), 1.10, 1.11, 1.13, 2.10, 6.2, 13.6, 14.1 | Không bỏ | 30.28 nằm ở 14.1, gác (Javis cũng đang tắt) |
| 31 Dùng từ xa, điện thoại | 7 | 5.2, 13.6 | Bỏ 31.7 Tailscale (120) | 13.6 làm gọn |
| 32 Cài đặt, cập nhật, sao lưu | 20 | 1.6 (xong), 3.8, 13.3, 13.4, 13.5, 13.9 | Bỏ 32.6, 32.14 sao lưu GitHub (99, 137); 32.21 bộ cài Mac (110); 32.32 (111); mã NHỎ 32.3, 32.29 (180) | 13.2 làm gọn |
| 33 Duyệt, nút dừng, rào an toàn | 40 | 1.8 (xong), 2.1 tới 2.10, 3.1, 3.2, 3.3, 3.6, 4.4, 4.5, 4.8, 6.2, 6.6, 7.2, 7.3, 7.8, 9.8, 9.9, 14.1 | Bỏ 33.15 chờ hai tuần ổn (111) | Nhóm bị đụng nhiều nhất, xem dưới bảng |
| 34 Tự học, tự cải tiến | 38 | 4.7, 4.8, 7.16, 10.7, 11.5, 11.7, 11.8, 11.9, 11.12 | Bỏ 15 món: 34.5 (104, 113), 34.12, 34.18 (112), 34.27, 34.28, 34.34 (115), 34.30, 34.31, 34.37 (114), 34.39 (117), 34.40 (116), 34.43, 34.46, 34.49, 34.51 (123) | 34.44 (bộ ca thử) gác theo 4.8; 11.9 làm gọn |
| 35 Nền tảng chạy ngầm | 31 | 1.6 (xong), 1.10, 2.8, 2.9, 3.2 tới 3.6, 3.11, 3.12, 4.2, 4.3, 4.6, 5.3, 7.6, 9.3, 9.16, 12.3, 12.5 | Bỏ 35.32, 35.33 (123) | Đủ |

**Kết luận của bảng**: không nhóm nào trong 35 nhóm bị bỏ trống. 611 trên 669 mã LỚN có lát mang. Sau khi gác, có 7 mã LỚN mà Javis có nhưng bản chạy nhanh chưa có: 33.42, 33.43 (theo lát 2.3, 2.4 phần gác), 33.60, 34.44, 25.22 (theo lát 4.8), 30.28, 33.50 (theo lát 14.1, ở Javis cũng đang tắt sẵn). Cả bảy đều là rào an toàn hay công cụ đo, không phải thứ anh bấm hằng ngày.

**Nhóm 33 nói riêng.** Đây là nhóm an toàn của chính Javis. Đề nghị: làm những thứ anh nhìn thấy và bấm được ở Javis (nút dừng khẩn 33.1, thẻ duyệt 33.11, thẻ xin duyệt của Team 33.30, Bảng Harness trên trang Việc 33.9, ba nấc quyền, sổ làm một lần 33.23, quét khoá khi đẩy GitHub 33.48, rào chặn lệnh phá máy 33.47, nghiệm thu trước khi giao 33.20). Phần còn lại của nhóm này làm ở mức như Javis, không siết thêm theo thiết kế mới.

### Ba lỗ so với "mọi tính năng như Javis"

**Lỗ 1. 58 mã LỚN anh đã tự bỏ.** Kê đủ ở cột thứ tư của bảng trên và ở mục 7 của [[ke-hoach-zero]]. Những món Javis đang chạy mà anh sẽ thấy thiếu ngay: Javis Core (106); chuyên gia tự thức, công tắc Auto (20, 132); chương trình buổi sáng (107); tự chọn model nhẹ cho câu dễ (103, 134); gọi Live qua ChatGPT hay Gemini (137); vẽ ảnh bằng gói ChatGPT hiện thẳng trong chat (97, 129); kênh WhatsApp, WeChat, Slack, Lark, Discord (119, 133); sao lưu bộ não lên GitHub (99); Tailscale (120); javis-cli (128); móc của plugin quanh mỗi lệnh gọi công cụ (109); 15 món của nhóm tự cải tiến. Câu 263 nói "tất cả tính năng tương tự Javis hiện tại": có mở lại 58 món này không là câu hỏi 5.

**Lỗ 2. Tính năng Javis thêm sau ngày kiểm kê.** Danh mục chốt lúc 20:44 ngày 13/12/2026. Từ đó Javis lên tới bản 0.741 (15/12). Đọc nhật ký phát hành thấy các món chưa có trong danh mục:
- Trang Tài nguyên máy: tải máy, tab Sức khoẻ hệ thống, tab Ổ lưu trữ với thẻ "Cái gì đang chiếm ổ" và nút Nhờ AI dọn (0.731, 0.733, 0.738).
- Xem tệp Excel, Word và Bản đọc của PDF ngay trong trang (0.724).
- Thẻ "máy kiểm chưa đạt" trong khung chat, hai nút Dùng kết quả và Làm lại, tích chỗ cần làm lại (0.735, 0.739).
- Tài khoản đã đăng nhập mà không phải chủ chat được trên web trong một làn riêng, chỉ đọc bộ não được cấp (0.740, 0.741).
- Kênh cài từ Store đưa bình luận TikTok, Shopee, Lazada vào Hộp thư (0.737).
- Thẻ gói ở trang Model hiện hạn mức phiên 5 giờ và tuần; nút Cập nhật cho Grok Build và Antigravity (0.732).
- Dừng, tạm dừng, làm tiếp việc nền bằng lời (0.726); nút Cập nhật tất cả trong Store (0.725); ô Múi giờ của giờ trực bot (0.729); chọn nhiều tài khoản để làm một lần (0.727); tự dọn nhật ký Codex và thư mục code cũ (0.734, 0.736).
Chưa ai đối chiếu từng món với 197 lát; vài món có thể đã nằm sẵn trong một lát dưới tên khác. Xử thế nào là câu hỏi 7.

**Lỗ 3. Chỗ Zero làm khác Javis theo lời anh.** Không phải thiếu, nhưng ngày đầu dùng anh sẽ thấy khác: bốn trang việc gộp thành một trang Việc (23); mỗi bộ não một bot Telegram và Telegram chỉ nhắn điều cần quyết (24, 25); Zalo Bot một bot chung (202); model theo bảng loại việc, không tự đoán câu dễ (103); gọi thoại chỉ có cách cơ bản (63); vẽ ảnh qua ứng dụng (97); ghi nhớ chỉ điều người nói kèm dòng Đã nhớ (29); bộ não bắt đầu sạch, anh tích phần mang sang (12).

## 3. Thứ gác lại làm vỡ tính năng nào, và cách tạm

Nguyên tắc đề nghị: **giữ mọi thứ đã xây ở Phần 1, chỉ gác thứ chưa xây.** Thứ đã xây không tốn thêm việc, và gỡ nó ra mới là việc phải làm. Chỉ nới ở đúng ba chỗ nêu dưới đây.

**(a) Kho khoá trên Windows đang từ chối lưu.** `loi\kho\chia.py` từ chối tạo và bóc chìa trên Windows vì chưa có phần giữ chìa. Hệ quả: không cất được khoá API, token bot, token ứng dụng, bí mật hai lớp; khoá của lõi cũng không có nên sổ vết không ký được. Không có bước này thì Phần 3 trở đi không chạy.
- Cách tạm (phiên 1.6t): chìa là một tệp ngẫu nhiên trong thư mục chìa, chỉ tài khoản Windows của anh đọc được (hàm quyền tệp đã có ở `quyen_tep.py`). Tệp chìa mang dấu "tạm". Đây đúng là cách Javis đang làm (mã 30.20: mã hoá bằng khoá riêng của máy, mất tệp khoá thì nhập lại).
- Kèm một lệnh tại máy "làm chìa mới": xoá khoá cũ không giải được, anh nhập lại khoá. Chưa có mã khôi phục (câu 261), gác.
- Nâng cấp sau: phiên 1.6e bọc lại đúng tệp chìa đó bằng cơ chế giữ chìa của Windows, không đổi chỗ gọi nào. Anh không cần nới móc an toàn lúc này.
- Yếu hơn thiết kế ở đâu: ai dùng được tài khoản Windows của anh, hay một lệnh máy do AI chạy dưới tài khoản đó, đọc được tệp chìa.

**(b) Cổng một ngăn chỉ nhận Chủ trên kho thật.** `loi\nguoi\cong_ngan.py` có hàm `ngan_da_xong()` luôn trả sai cho tới Phần 14, nên Zero thật chỉ nhận mình anh. Javis hôm nay có chị Nhi và anh Cường nhắn qua Telegram, và chatbot trả lời khách. Nếu giữ nguyên: Phần 12 (khách) và phần nhiều người của Phần 8 viết xong nhưng không dùng được trên dữ liệu thật.
- Đây là câu hỏi cho anh (câu hỏi 2), không phải việc kỹ thuật tự quyết, vì nó đổi câu 220 và 249.
- Nếu anh mở: không sửa `ngan_da_xong()`. Thêm một công tắc riêng "dùng thử không ngăn", chỉ anh bật tại máy, có ghi vết, ghi rõ mở cho nhóm nào (người trong bộ não, hay cả khách). Bài T1.37 và các bài "chỉ nhận anh khi chưa có ngăn" phải được điều phối viết lại nghĩa cho đúng công tắc mới. Phần 14 sau này tắt công tắc và dùng lại `ngan_da_xong()`.

**(c) Sổ vết chưa ký.** Máy chủ thật không mở sổ vết không ký, và khoá ký lấy từ khoá của lõi trong kho khoá. Vì vậy (c) tự hết khi (a) xong: có chìa tạm thì có khoá của lõi, sổ vết ký từ dòng đầu. Thứ còn gác là mốc neo ngoài sổ (1.8f): việc quay lùi hay xoá trắng sổ vết sẽ không bị phát hiện. Kho thử nào đã có dòng chưa ký thì tạo lại, không có lối ký lại.

**(d) Đăng nhập web.** Javis hiện đăng nhập bằng tên và mật khẩu của tài khoản quản trị; hai lớp bằng ứng dụng mã là tuỳ chọn anh tự bật; quên mật khẩu thì chạy một tệp đặt lại tại máy; có token cho script. Bản chạy nhanh làm đúng vậy: mật khẩu, ô Giữ đăng nhập theo câu 259, hai lớp tuỳ chọn. Gác: hai lớp bắt buộc cho anh và Quản lý (câu 61), sổ khoá tạm, các lệnh cứu. Có bắt buộc hai lớp khi vào từ ngoài không là câu hỏi 8.

**(e) Thẻ hỏi và mức quyền.** Javis hôm nay chạy Toàn quyền không hỏi (anh bỏ luật cũ ngày 10/09/2026), chỉ ra thẻ ở mức Đề xuất và ở vài việc nhạy cảm. Thiết kế Zero thì có thẻ ở nhiều chỗ hơn hẳn (Zero tự nghĩ ra thì hỏi, tiền và xoá hẳn luôn có thẻ, từ 5 triệu gõ mã, năm lần đầu của việc theo lịch). Đề nghị cho bản chạy nhanh: vẫn dựng Cửa quyền và Thẻ hỏi thật (một hàm quyết, một bảng thẻ), nhưng bảng quyền chỉ gồm cấp người nhân ba nấc của ứng dụng và của việc, bên chặt hơn thắng; ở Toàn quyền thì làm luôn. Thẻ chỉ ra ở mức Đề xuất. Mức nào ra thẻ là thứ anh thấy mỗi ngày, nên là câu hỏi 3.

**(f) Các bài quét của Phần 1.** Giữ hết: chỉ `loi\may_chu\` gọi các hàm khởi động; không nối SQLite ngoài `mo.py`; không gọi tên gạch dưới của tầng khác; ngữ cảnh người không chép, không cất qua lượt; chỉ Sổ người đóng dấu. Các luật này chỉ buộc cách viết, không tốn phiên, và chính là thứ giữ code không loạn. Chỗ buộc phải nới:
1. `chia.py` nhánh Windows: thêm cách giữ chìa tạm (mục a).
2. Cổng một ngăn: chỉ khi anh chọn mở cho người khác (mục b).
3. Bảng phủ của bộ gác: hôm nay đòi mọi câu trả lời và mọi mã có bài gắn. Lát bị gác thì bài của nó không tồn tại, bộ gác sẽ đỏ ở lát chốt. Cần một tệp hoãn kê từng lát và từng bài được hoãn theo câu 262 tới 264; bộ gác đọc tệp đó. Không tắt bộ gác.
4. Trần 60 giây của tầng ghi: hiện đã 1669 bài. Thêm 170 lát thì chắc chắn vượt; dùng nhãn `cham` để đẩy bài chậm sang tầng cuối lát như đã làm, không nâng trần.
5. Ba luật chặt hơn Javis đã vào code: tạo bộ não, mời người, đặt cấp chỉ tại máy (câu 253, 256); gắn lối vào chỉ tại máy; chỉ anh đọc "vì sao". Đề nghị giữ, vì anh ngồi tại máy khi cài; nếu anh cần làm các việc này từ điện thoại thì phải nới.

## 4. Thứ tự chạy và ước lượng

Giữ thứ tự phụ thuộc của kế hoạch: một dây chuyền, không song song (câu 82).

| Chặng | Lát chạy | Lát | Phiên ước | Cần anh |
|---|---|---|---|---|
| 0. Mở đường | 1.6t, khoá chữ và tệp hoãn, phiên nối đăng nhập | 3 | 3 | Trả lời 9 câu ở mục 6 |
| 1. Xong Phần 1 | 1.10a tới 1.10d, 1.11, 1.12, 1.13, 1.14, 1.15 | 6 | 10 | Không |
| 2. Phần 2 | 2.1, 2.2, 2.4 tới 2.11, 2.13 | 11 | 14 | Không |
| 3. Phần 3 | 0.3, 0.11, rồi 3.1 tới 3.14 | 14 | 20 | Buổi 1: đăng nhập model |
| 4. Phần 4 | 4.1 tới 4.7, 4.9, 4.10, thử sống lần 1 | 9 | 12 | Không |
| 5. Phần 5 | 5.2 tới 5.18 | 17 | 23 | Không |
| 6. Phần 6 | 6.2 tới 6.10, 6.13, 6.14, 6.15 | 12 | 15 | Token GitHub |
| 7. Phần 7 | 7.1 tới 7.4, 7.6 tới 7.17, 7.19 | 17 | 21 | Không |
| 8. Phần 8 | 0.6 bước 4, rồi 8.2 tới 8.13, thử sống lần 2 | 12 | 16 | Buổi 2: bot Telegram, Zalo Bot |
| 9. Phần 9 | 0.4, 0.7, rồi 9.2 tới 9.18, thử sống lần 3 | 17 | 24 | Buổi 2: POS, MySpa, Google, Meta, ứng dụng vẽ |
| 10. Phần 10 | 10.2 tới 10.12 | 11 | 14 | Không |
| 11. Phần 11 | 11.2 tới 11.19 | 18 | 23 | Không |
| 12. Phần 12 | 12.3 tới 12.13, 12.15 tới 12.20, 12.22, 12.23, thử sống lần 4 | 19 | 27 | Buổi 3: Zalo cá nhân, OA, Trang |
| 13. Phần 13 | 13.2 tới 13.7, 13.9, 13.10, 13.11, thử sống lần 5 | 9 | 13 | Buổi 3: sao lưu, tên miền, tích phần mang sang |
| Sửa sau thử sống | | | 10 | Không |
| **Cộng** | | **175** | **khoảng 245** | |

Cách tính: 172 lát LÀM và LÀM GỌN của Phần 1 tới 13, cộng 3 việc mở đường; lát 1.10 là bốn phiên; 5 phiên Bước 0; 5 phiên thử sống; khoảng một phần tư số lát phải nối thêm một phiên; 10 phiên sửa sau thử sống. Mỗi phiên khoảng 45 lần gọi công cụ.

**Khoảng tin được: 230 tới 290 phiên.** Lý do để rộng: Phần 1 thực tế dùng khoảng 45 phiên cho 9 lát, phần lớn vì các lượt nối an toàn; bỏ phần đó thì còn khoảng 1,3 tới 1,5 phiên mỗi lát. Số thật có sau Phần 3; lệch quá 50% thì báo anh.

**Thời gian**: 30 tới 45 phút một phiên, một dây chuyền, chừng 3 tới 5 tuần chạy đều. Không gồm: chờ anh ở ba buổi, chờ Meta và Zalo OA xét duyệt, và sửa khi thử sống cho kết quả xấu.

**So với kế hoạch đã duyệt**: bớt 21 lát gác và 4 lát không cần (25 trên 197), bớt hai cửa (khoảng 20 phiên và 3 tới 9 ngày máy chạy), bớt các lượt kiểm an toàn và phiên nối sau mỗi lượt (ở Phần 1 là hơn nửa số phiên), bớt 14 phiên đọc đối chiếu. Ước bớt một phần ba tổng công còn lại. Hai phần ba còn lại là viết tính năng, không rút được bằng cách gác an toàn.

**Lát chắc phải tách đôi khi viết phiếu** (quá 10 mã LỚN hoặc quá 15 dòng danh mục): 5.3, 5.5, 5.7, 5.8, 6.4, 7.9, 8.12, 9.10, 10.8, 11.8, 11.11, 12.5, 12.8, 12.9. Đã tính trong phần "nối thêm".

### Cần anh có mặt hay cung cấp, gom ba buổi

**Buổi 1, trước chặng 3 (khoảng 45 phút):**
- Đăng nhập Claude Code tại máy cho Zero (5 phút).
- Khoá API của Anthropic và OpenRouter.
- Đăng nhập ChatGPT cho Codex (15 phút); Grok và Antigravity (20 phút) nếu anh muốn có ngay.

**Buổi 2, trước chặng 8 và 9 (khoảng 60 tới 90 phút):**
- Token bot Telegram cho từng bộ não anh muốn có (tạo bot mới, không dùng lại bot của Javis đang chạy, để hai bên không giành tin).
- Tạo Zalo Bot.
- Tên phần mềm POS và cách vào (khoá API hay tài khoản); MySpa cũng vậy.
- Tài khoản Composio và nối Google (Gmail, Drive, Lịch, Sheets).
- Tài khoản Meta Ads.
- Chọn ứng dụng vẽ ảnh và mở tài khoản (phiếu 0.7 đã có bảng so).
- Token GitHub (cần từ chặng 6, có thể đưa sớm ở buổi 1).
- Khoá của dịch vụ nghe và đọc giọng nói, nếu Zero dùng dịch vụ ngoài.

**Buổi 3, trước chặng 12 và 13 (khoảng 60 phút):**
- Quét mã QR Zalo cá nhân; Zalo OA và Trang Facebook (hồ sơ xét duyệt nộp càng sớm càng tốt vì chờ hãng).
- Thư mục Google Drive và mật khẩu cho bản sao lưu.
- Tên miền hay link tạm để vào từ xa.
- Cho phép đọc bộ não Javis thật và tích từng phần mang sang (câu 12).
- Tự đăng nhập cổng thuế (Zero không gõ mật khẩu).

## 5. Quy trình rút gọn

Anh từng dừng dự án ngày 13/12 vì code loạn và không đúng nhu cầu. Vì vậy thứ được bỏ là các lớp kiểm an toàn, không phải kỷ luật viết code.

| Việc trong quy trình hiện nay | Chạy nhanh | Vì sao |
|---|---|---|
| Một phiên một phiếu, mốc 60% thì bàn giao, không nén | GIỮ | Đây là thứ chống xa rời kế hoạch (câu 90). |
| Phiếu 11 mục, script chép nguyên văn câu trả lời và dòng danh mục | GIỮ | Không tốn công; chính dòng danh mục bảo đảm đủ tính năng như Javis. |
| Bài trước rồi code; tầng ghi dưới 60 giây; cuối lát phải xanh | GIỮ | Giữ code không vỡ khi chồng 170 lát lên nhau. |
| Bài theo mã K (mỗi mã LỚN một bài) và soát mã NHỎ ở lát chốt | GIỮ | Là bằng chứng duy nhất rằng không sót tính năng. |
| Bộ gác: vân tay bản gốc, phạm vi tệp, nhãn bài | GIỮ, thêm tệp hoãn | Xem mục 3 điểm (f) số 3. |
| Điều phối chạy lại bài của lát rồi mới mở lát sau | GIỮ | Một lệnh, vài phút. |
| Băng một ngày ở lát chốt | GIỮ | Đã có sẵn, chạy tự động. |
| Impeccable: `shape` trước, `detect` sạch, một lần `critique` ở lát 5.4 | GIỮ | Giữ khoảng 50 màn đồng bộ. |
| Kiểm an toàn độc lập sau mỗi cụm lát, rồi các phiên nối đóng lỗ | BỎ | Câu 264. |
| Bản sửa thiết kế có hai, ba lượt kiểm độc lập và anh duyệt | GỌN | Điều phối ghi "sổ lệch" (chỗ code khác chữ thiết kế, lý do); chỉ hỏi anh khi đụng thứ anh thấy; gom duyệt mỗi phần một lần. |
| Phiên đọc đối chiếu sau mỗi phần (từng câu, từng mã Nguyên lý, phá thử bài) | GỌN | Gộp vào lát chốt: chỉ đối chiếu danh mục tính năng và câu trả lời của anh. |
| Hai cửa kiểm nặng A, B; bài an toàn chạy mười lần | BỎ | Câu 264; riêng phần đo chất lượng xem câu hỏi 9. |
| Chạy trên Linux ở lát chốt Phần 1, 4, 9 | BỎ | Anh dùng thử trên máy Windows; làm khi lên máy chủ. |
| Thử sống bằng model và tài khoản thật | THÊM, năm lần | Thay hai cửa ở mức tối thiểu: điều phối mở Zero trên kho thử, chạy 10 tới 20 việc mẫu của các nhóm tính năng vừa xong, ghi lỗi thành phiếu, sửa rồi đi tiếp. Không chấm điểm, không chặn đường quá một ngày. |

**Phiếu của Phần 2 trở đi chưa có.** Thư mục `phieu-viec\` chỉ có 11 phiếu Bước 0 và 15 phiếu Phần 1. Kế hoạch đã định phiếu phần sau viết ngay trước khi phần đó bắt đầu. Cách sinh: `uv run dung\phieu.py <mã lát>` trong `D:\Zero` dựng phiếu đủ 11 mục từ dòng của lát trong `goc\danh-sach-lat.md`, tự chép mục 4 (câu trả lời), mục 5 (đoạn Nguyên lý), mục 6 (dòng danh mục), rồi chạy bộ gác của phiếu. Điều phối viết tay mục 1, 2, 3, 7, 9. Với đường chạy nhanh, điều phối thêm vào mục 9 "Không làm trong lát này" đúng phần gác ghi ở cột lý do của bảng mục 1, và chép các ghi chú cho lát sau ở đầu `danh-sach-lat.md` trừ những ghi chú thuần an toàn. Sinh theo từng phần, không sinh cả 170 phiếu một lúc, vì mục 10 (bàn giao lát trước) và tệp được đọc phụ thuộc phần trước.

Trước khi sinh phiếu đầu tiên, điều phối phải khoá lại bản gốc: câu 262 tới 264 đã vào `phong-van.md` nhưng `D:\Zero\goc\` còn bản cũ, bộ gác sẽ đỏ vì lệch vân tay.

## 6. Điều phải hỏi anh

Chín câu, mỗi câu ghi phương án nhanh nhất và phương án an toàn hơn.

**Câu hỏi 1. Bản dùng thử chạy trên dữ liệu nào?**
- A. Dữ liệu thật ngay từ ngày đầu, gửi thật. (Nhanh nhất tới việc dùng thật.)
- B. Dữ liệu thật, nhưng tuần đầu mọi lệnh gửi ra ngoài (tin, đơn, tiền) chỉ soạn nháp chờ anh bấm. (An toàn hơn; đề nghị.)
- C. Vài ngày trên kho thử với tài khoản thử, rồi mới sang dữ liệu thật. (An toàn nhất, chậm nhất.)

**Câu hỏi 2. Khi chưa có ngăn riêng, ai được dùng bản dùng thử?** (Hiện câu 220, 249: chỉ anh.)
- A. Chỉ anh. (An toàn hơn; không phải nới gì. Phần khách và phần nhiều người viết xong nhưng chưa dùng thật.)
- B. Anh, chị Nhi, anh Cường qua Telegram, mỗi người một bộ não, như Javis hiện nay.
- C. Thêm cả nhân viên và chatbot trả lời khách. (Giống Javis nhất; rủi ro cao nhất vì mọi lượt chạy dưới tài khoản Windows của anh.)

**Câu hỏi 3. Zero có hỏi trước khi làm việc khó rút lại không?**
- A. Như Javis: ở Toàn quyền thì làm luôn, thẻ chỉ ra ở mức Đề xuất. (Nhanh nhất.)
- B. Như A, thêm thẻ bấm nút cho tiền chi ra và xoá hẳn; chưa có gõ mã. (An toàn hơn; đề nghị; thêm khoảng 2 phiên.)
- C. Đủ như thiết kế đã duyệt: lệnh rõ thì làm, Zero tự nghĩ ra thì hỏi, từ 5 triệu gõ mã, năm lần đầu của việc theo lịch có thẻ. (Thêm khoảng 6 tới 8 phiên.)

**Câu hỏi 4. Khi anh không ngồi máy, Zero có được chạy lệnh máy không?** (Luật tạm câu 220 tới 223 đang cấm.)
- A. Được, như Javis: việc nền và việc theo lịch chạy lệnh máy cả khi anh vắng. (Giống Javis; nhanh nhất.)
- B. Chỉ lệnh trong thư mục của việc; lệnh ra ngoài thư mục thì chờ anh. (Ở giữa.)
- C. Giữ luật tạm: anh vắng thì chỉ làm việc bằng tệp và ứng dụng, không lệnh máy. (An toàn hơn.)

**Câu hỏi 5. 58 tính năng anh đã bỏ, nhiều món Javis đang chạy, có đưa lại không?**
- A. Giữ nguyên là bỏ. (Nhanh nhất; đề nghị, vì từng món đều do anh quyết.)
- B. Em gửi danh sách 58 món, anh tích món muốn đưa lại.
- C. Đưa lại hết. (Thêm ước 25 tới 35 phiên; vài món vướng điều khoản của hãng.)

**Câu hỏi 6. Mấy thứ mới của Zero mà Javis chưa có** (bấm gõ trong Excel, Word, PowerPoint, Zalo trên máy; phần mềm kế toán, thuế; khung chat trên website; đường dự phòng riêng cho khách khi Claude API hỏng):
- A. Để sau bản dùng thử. (Nhanh nhất; đề nghị.)
- B. Làm luôn trong đợt này. (Thêm khoảng 5 tới 7 phiên, và buổi thử ứng dụng trên máy 30 phút.)
- C. Anh chọn từng món.

**Câu hỏi 7. Tính năng Javis thêm sau ngày kiểm kê 13/12** (Tài nguyên máy và dọn ổ, xem Excel Word PDF trong trang, thẻ "máy kiểm chưa đạt", tài khoản không phải chủ chat trên web, bình luận TikTok Shopee Lazada, hạn mức gói trên thẻ Model, và các món nhỏ khác):
- A. Lấy danh mục 13/12 làm chuẩn, không thêm. (Nhanh nhất.)
- B. Kiểm kê bổ sung khoảng 2 phiên, rồi anh tích món cần. (Đề nghị.)
- C. Mang hết sang. (Chưa ước được số phiên trước khi kiểm kê.)

**Câu hỏi 8. Hai lớp khi đăng nhập:**
- A. Như Javis: tuỳ chọn, anh tự bật khi muốn. (Nhanh nhất.)
- B. Bắt buộc cho anh mỗi khi vào từ ngoài máy; tại máy thì không. (An toàn hơn; đề nghị nếu anh mở vào từ xa.)
- C. Bắt buộc cho anh và mọi Quản lý, như câu 61.

**Câu hỏi 9. Bỏ hai cửa kiểm nặng thì trước ngày anh dùng không ai đo Zero có bịa, sai số, quên điều dặn không** (bốn lỗi anh nêu ở câu 18):
- A. Bỏ hẳn; anh tự thấy khi dùng, thấy gì bấm Góp ý. (Nhanh nhất.)
- B. Giữ riêng phần đo chất lượng (không bịa, đúng số, nhớ điều dặn, báo xong là xong), bỏ phần tiêm lệnh và phần an toàn; chạy một lần cuối, 1 tới 3 ngày máy chạy. (Đề nghị.)
- C. Giữ cả hai cửa như kế hoạch.

## 7. Rủi ro nói thẳng

1. **Zero sẽ có đủ tay nhưng thiếu rào.** Nó gửi tin, lên đơn, chạy lệnh, đụng tiền qua ứng dụng; một lệnh hiểu sai, hay một dòng chữ lạ trong email, trang web, tin khách, có thể thành hành động thật mà không ai bấm duyệt. Javis hôm nay cũng chạy Toàn quyền, nên về thiết kế mức rủi ro ngang Javis. Khác ở chỗ Zero là code mới chưa qua ngày dùng thật nào, nên những tuần đầu lỗi sẽ nhiều hơn Javis.
2. **Khoá cất bằng tệp chìa trên đĩa.** Ai dùng được tài khoản Windows của anh, hay một lệnh máy AI chạy dưới tài khoản đó, đọc được mọi khoá API và token. Javis hiện cũng vậy.
3. **Nếu mở cho người khác khi chưa có ngăn** (câu hỏi 2, phương án B hay C): ranh giới giữa các bộ não chỉ do code của Zero giữ, chưa có lớp của hệ điều hành. Một lỗi ở Cổng công cụ là người này thấy dữ liệu người kia, hoặc khách khiến bot làm việc ngoài phạm vi.
4. **Sổ vết ký nhưng chưa neo.** Mọi việc vẫn có vết; nhưng nếu sổ bị quay lùi hay xoá trắng thì chưa có gì phát hiện.
5. **Chưa ai đo chất lượng trước anh.** Bài nhanh chỉ chứng minh code chạy đúng với model giả. Tỷ lệ bịa, sai số, báo xong mà chưa xong chỉ lộ ra khi dùng thật, trừ khi anh chọn phương án B ở câu hỏi 9.
6. **Hai hệ cùng sống.** Javis cũ và Zero cùng nối một kênh hay một ứng dụng là gửi trùng. Giữ luật câu 44: tắt một việc ở Javis, kiểm đã tắt, rồi mới cho Zero gửi thật; bot Telegram của Zero là bot mới.

### Mười ranh giới phải giữ ngay từ bây giờ

Giữ được mười điều này thì nâng cấp an toàn sau này là cắm thêm, không phải viết lại. Mỗi điều có một bài quét, như các bài quét của Phần 1.

1. Mọi lời gọi công cụ, của model nào cũng vậy, đi qua đúng một Cổng công cụ; Cổng luôn gọi hàm quyết của Cửa quyền trước khi chạy, kể cả khi hôm nay hàm đó trả "làm luôn".
2. Mọi lượt mang ngữ cảnh người có dấu của Sổ người; không chỗ nào tự dựng.
3. Mọi tiến trình con (lệnh, Claude Code, Codex, Grok, Antigravity, trình duyệt) mở qua đúng một hàm. Phần 14 sau này chỉ thay hàm đó.
4. Mọi khoá và token nằm trong kho khoá; không khoá nào ở tệp cài đặt hay biến môi trường. Chìa tạm mang dấu "tạm" để phiên 1.6e bọc lại.
5. Mọi hành động ra ngoài ghi sổ vết trước khi chạy và qua sổ "làm một lần".
6. Dữ liệu chỉ mở qua `mo.py`; mỗi bộ não một kho riêng; không có bảng dùng chung giữa các bộ não.
7. Hợp đồng tám cơ chế giữ nguyên chữ ký. Phần gác thì trả giá trị mặc định (ý định là lệnh rõ, phiếu kiểm để trống), không xoá ô, không thêm đường tắt.
8. Chữ lạ (web, email, tệp, tin khách, kết quả công cụ) vào ngữ cảnh luôn mang nhãn nguồn, dù hôm nay chưa có luật nào dùng nhãn đó.
9. Mọi đường công khai (webhook, link chia sẻ, kênh khách) nằm trong một thư mục riêng, không gọi thẳng kho dữ liệu, để sau này tách thành tiến trình công khai nhỏ.
10. Thẻ hỏi là một bảng và một hàm bấm duy nhất cho web, Telegram, Zalo; không màn nào tự làm nút duyệt riêng.

## Chỗ người lập kế hoạch chưa chắc

- **Số phiên.** Khoảng 245 là ước từ tỷ lệ của Phần 1 sau khi trừ phần an toàn; chưa có lát giao diện nào chạy thật nên Phần 5 tới 12 có thể lệch nhiều.
- **Lỗ 2.** Chỉ đọc nhật ký phát hành của Javis từ 13/12 tới 15/12, chưa đối chiếu từng món với 197 lát, và chưa biết danh mục chốt đúng ở bản nào.
- **MySpa (9.5), trình duyệt thay anh (6.8), lên đơn (12.12).** Ba lát này không có mã danh mục; xếp LÀM hay LÀM GỌN vì câu 16, 26, 32 và vì Javis làm được qua công cụ sẵn có, nhưng chưa kiểm Javis của anh có đang nối MySpa không.
- **Các nhà API trực tiếp** (OpenAI, Gemini, Groq, DeepSeek, Ollama Cloud): Javis có 11 bộ não; lát 3.5 ghi "Claude API, OpenRouter, máy tại chỗ" và mã 24.23 "dán khoá cho các nhà API". Chưa đọc phiếu để chắc cả năm nhà này đều có bộ nối riêng hay đi qua OpenRouter.
- **Dịch vụ giọng nói.** Chưa xem lát 8.8, 8.9 cần khoá của hãng nào.
- **Luật tạm câu 220 tới 223.** Tệp này coi chúng là yêu cầu an toàn được gác theo câu 262, nhưng đó là lời anh trả lời riêng; vì vậy mới hỏi lại ở câu hỏi 2 và 4.
- **Phân loại ở mức lát, chưa ở mức mã.** Cột lý do của lát LÀM GỌN nói gác gì theo tên việc; khi viết phiếu, điều phối phải kê lại từng mã LỚN và NHỎ của lát là làm hay gác.
