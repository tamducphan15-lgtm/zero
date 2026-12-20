---
type: project
created: 2026-12-20
updated: 2026-12-20
---
# Bản sửa thiết kế số 6: cho chữ khớp code sau bốn lượt kiểm an toàn, trước khi làm phần trang web

## Vì sao có bản này
Bản sửa 5 giao mười hai phiên sửa code cho bốn phần nền của Zero (kho dữ liệu, thùng rác, sổ vết, sổ người). Thực tế đã chạy mười tám phiên (mười ba phiên nối, năm phiên ngắn) và một lần sửa nhỏ, xen giữa là ba lượt kiểm an toàn nữa. Code bây giờ chặt hơn chữ trong trang Nền kỹ thuật và trong các phiếu việc sắp tới.

Bản này làm bốn việc:
- Viết lại chữ của trang Nền kỹ thuật và phiếu việc cho khớp code.
- Gom mọi chỗ hở đã nhận về một danh sách duy nhất, ghi rõ phần nào sẽ đóng nó.
- Ghi bảy câu anh vừa trả lời (câu 251 tới 257) thành luật, và giao phiên sửa cho ba chỗ code chưa theo kịp.
- Chia nhỏ các phiên sắp tới, để phiên nào cũng vừa sức và thời gian anh phải nới móc an toàn ngắn nhất.

Bản soạn đầu không đổi tính năng nào. Sau bảy câu trả lời của anh thì có mấy chỗ đổi nhỏ, kê ở mục "Anh sẽ thấy khác gì".

Bản này đã qua một lượt kiểm độc lập: dùng được sau khi sửa, 2 điểm chặn, 13 điểm nên sửa, 13 điểm nhỏ. Lần sửa này đã xử các điểm đó; phiên điều phối sẽ soát lại.

## Bốn lượt kiểm an toàn đã tìm ra gì, và đóng thế nào
Mỗi lượt do một phiên độc lập làm: đọc code, rồi chạy thật các cách vượt rào trên một bản chép. Kẻ vượt rào trong cả bốn lượt là **một phần mềm con chạy bên trong Zero**. Chưa lượt nào tìm ra đường từ mạng vào, vì Zero chưa có trang web.

**Lượt một (tối 19/12): chưa đạt, 7 nhóm đường vượt rào.** Đây là 7 nhóm anh đã đọc ở bản sửa 5: phần mềm con cầm được "tư cách của anh"; tự khai là Quản lý thì xem được chat người khác; đổi tên thư mục là Zero tưởng đang chạy bản thử; khách đọc được khoá chung; khách bỏ được cả một bộ não khác vào thùng rác; xoá trắng sổ vết mà sổ vẫn báo lành; mật khẩu nhiều chữ chỉ bị che chữ đầu. Mười một phiên sửa đã đóng cả 7. Lượt hai chạy lại từng đường: không đường nào còn đi được theo cách cũ.

**Lượt hai (15 giờ): 7 nhóm cũ đã đóng, nhưng có 5 đường mới.** Nặng nhất là hai đường làm cho câu em đã viết với anh ở bản sửa 5 chưa đúng. Em viết: dấu chống giả chặn được việc tự xưng là anh, chỉ thua phần mềm cố ý moi khoá từ bộ nhớ. Người kiểm cho thấy không cần moi gì:
- Gọi ba hàm thường là có "tư cách của anh" thật, rồi gắn được một Telegram lạ vào tài khoản anh.
- Tư cách cấp ở bản thử dùng được trên dữ liệu thật, nếu cùng một lần chạy.
- Ghi đè được cài đặt của máy mà không cần ai, chỉ bằng cách viết tên tệp khác hoa thường.
- Dấu chống giả hiện nguyên trong chữ in ra, chép lại là dùng được.
- Lối "khách xin xoá" bỏ được chữ của cả dòng tiền, dòng đổi quyền, bằng một mã khách bịa.

Đã đóng cả năm trong một phiên và hai phiên ngắn:
- Việc mở phiên đăng nhập bị tách khỏi sổ người. Chỉ phần đăng nhập sau này cầm được.
- Mỗi lần chạy, mỗi nơi dữ liệu chỉ có một sổ người.
- Dấu chống giả gắn với đúng nơi dữ liệu và nhớ đúng "tấm thẻ" đã đóng dấu. Bản chép của tấm thẻ không dùng được.
- Cài đặt của máy so tên thật trên đĩa.
- Lối khách xin xoá chỉ còn bỏ chữ ở dòng của đúng khách đó.

**Lượt ba (16 giờ 25): 5 đường đó đã chặn, nhưng quanh chỗ vừa sửa còn 4 đường vòng.** Ba đường mở lại đúng hậu quả cũ (phần mềm con thành anh), mà không cần moi gì từ bộ nhớ:
- Gọi thẳng việc mở phiên bằng một vật giả.
- Viết đường dẫn thư mục dữ liệu theo một kiểu khác để mở sổ người thứ hai.
- Lấy tấm thẻ của anh từ một chỗ cất công khai trong kho.

Đường thứ tư: đặt sẵn một bản dự phòng giả của cài đặt. Một phiên đã đóng cả bốn.

Lượt này để lại một tiến trình kiểm bị treo trên máy anh. Nó không thuộc Zero hay Javis, chỉ giữ ba tệp dữ liệu bịa trong thư mục nháp. Nó hết khi máy khởi động lại.

**Lượt bốn (17 giờ 15, người kiểm mới, chưa xem code này bao giờ): đạt để dựng phần trang web, sau một điểm nhỏ.** Người kiểm chạy lại hết các ca của ba lượt trước, tất cả đều chặn. Không tìm ra đường mới nào ngoài danh sách hở đã nhận. Điểm nhỏ: một hàm còn mang tên công khai mà trả ra tấm thẻ của người đã mở kho. Đã sửa ngay, có bài kiểm.

Con số: 1.340 bài kiểm lúc bắt đầu, nay 1.585 bài xanh và 2 bài tự bỏ qua (chỉ chạy được trên ổ đĩa có tên ngắn). Mỗi đường vượt rào có ít nhất một bài tái hiện đúng cách người kiểm đã chạy, đỏ trên code cũ, xanh sau khi sửa.

Điều chưa xong: **phần giữ chìa của kho khoá** chưa làm, vì chờ anh nới móc an toàn. Vì chưa có chìa nên sổ vết chưa được ký, và một nhóm bài của kho khoá cả bốn lượt mới đọc code được chứ chưa chạy thật được.

## Anh đã trả lời ở câu 251 tới 257
- **Dữ liệu của Zero nằm ở đâu (251).** Chỉ trên ổ đĩa của chính máy chạy Zero; ổ nào, thư mục nào cũng được. Không đặt trên ổ mạng hay ổ chia sẻ. Code đã làm đúng như vậy.
- **Trên bản thử, từ Telegram, Zalo anh làm được gì với sổ người (252).** Khoá một người và thu hồi một lối vào thì làm được từ xa. Tạo bộ não, mời người, đặt cấp vẫn phải ngồi tại máy. Code đang chặn cả hai việc đầu: một phiên sửa ngắn sẽ mở, trước phần trang web.
- **Tạo bộ não mới trên Zero thật (253).** Chỉ khi ngồi tại máy. Code đang cho từ đâu cũng được: cùng phiên sửa ngắn đó sẽ siết lại.
- **Sổ vết cũ hơn mốc, hoặc mất tệp mốc (254).** Zero dừng với sổ đó, tới khi anh ngồi tại máy bấm nhận lại; lần bấm được ghi vết. Dời dữ liệu sang chỗ khác thì vẫn không cần xác nhận. Câu này đổi một phần câu 248: khôi phục một bản sao lưu cũ thì nay anh phải nhận lại.
- **Dòng vết ghi việc xoá chữ hay rút gọn sổ vết (255).** Giữ 5 năm. Code đang giữ 12 tháng: một phiên sửa ngắn sẽ đổi.
- **Xác nhận hai lựa chọn (256).** Một: khách xin xoá hiện chỉ bỏ chữ ở dòng do chính khách tạo; phần còn lại bắt buộc xong ở phần Khách hàng (Phần 12), trước khi có khách thật. Hai: mời người và đặt cấp trên Zero thật chỉ khi ngồi tại máy, cả sau khi có ngăn riêng.
- **Lệnh nhận lại sổ vết chạy bằng gì (257).** Một lệnh cứu chạy trên chính máy, đòi chìa tại máy và mật khẩu của anh; không đòi mã hai lớp. Người dùng được tài khoản Windows của anh mà không biết mật khẩu thì không nhận lại được sổ.

Điều thứ ba phiên điều phối đã chọn theo người kiểm, cũng để anh biết: sửa code ngay để việc mở phiên chỉ phần đăng nhập cầm được, thay vì để nguyên chờ ngăn riêng.

## Anh sẽ thấy khác gì
Gần như không gì hôm nay, vì Zero chưa có màn hình nào. Những điều sau anh sẽ gặp khi Zero chạy:

- **Dữ liệu của Zero phải nằm trên ổ đĩa của máy, và đường dẫn phải viết đúng từng chữ** (câu 251). Ổ mạng, ổ gán tên và đường viết kiểu đặc biệt đều bị từ chối.
- **Mời người, đặt cấp, gắn lối vào cho người khác, tạo bộ não: chỉ khi anh ngồi tại máy**, trên Zero thật lẫn bản thử, kể cả sau khi có ngăn riêng (câu 253, 256). Khoá một người, thu hồi một lối vào thì anh làm được từ điện thoại, ở cả hai nơi (câu 252). Việc của riêng anh, như chọn bộ não mặc định, thì ở đâu cũng làm được.
- **Khôi phục một bản sao lưu cũ, hoặc mất tệp mốc của sổ vết: Zero dừng và chờ anh** (câu 254). Anh ngồi tại máy chạy một lệnh nhận lại và gõ mật khẩu của anh (câu 257); sau này là một nút bấm trên trang. Lần nhận lại được ghi vết. Việc này có hiệu lực từ khi phần mốc ngoài sổ vào code, tức sau phần đăng nhập; lệnh nhận lại vào code cùng lúc, nên không có lúc nào Zero dừng mà anh không có lối mở lại.
- **Dòng vết "ai đã xoá chữ, ai đã rút gọn" giữ 5 năm** (câu 255).
- **Mỗi lần chạy, Zero chỉ mở một nơi dữ liệu.** Bản thử là một lần chạy riêng, không chung với Zero thật. Sổ người hỏng giữa lúc mở thì phải khởi động lại Zero.
- **Khách xin xoá dữ liệu**: hôm nay code mới bỏ được chữ ở những dòng do chính khách đó tạo ra. Phần còn lại là điều kiện bắt buộc trước khi mở kênh khách thật nào (câu 256). Chưa có khách nào nên chưa ai bị ảnh hưởng.
- **Email, lịch cá nhân**: khoá đăng nhập của ai thì chính người đó nối. Quản lý và anh không nối hộ được. Chặt hơn chữ cũ một chút, đúng tinh thần câu 94. Chưa có màn hình nào cho việc này.

## Việc cần anh
1. **Nới móc an toàn cho phần giữ chìa** (câu 240, anh đã nói sẽ nới rồi báo). Tên tắt của cơ chế giữ chìa của Windows chỉ cần viết trong hai tệp: `loi\kho\chia.py` và `kiem_thu\p01\kho_du_lieu\test_kho_khoa.py`. Móc của anh chặn theo chữ trong câu lệnh chứ không chỉ theo tệp, nên phạm vi nới do anh quyết. Phiên viết phần này không tìm cách lách; bị chặn thì dừng và báo anh. Em đã chia phần giữ chìa làm hai: phiên cần anh nới móc nay chỉ còn hai hàm và bài của chúng, nên thời gian phải nới ngắn. Bốn phiên khác chạy được ngay, không chờ anh. Chưa nới thì mọi việc dừng ở trước phần trang web.
2. **Duyệt bản này.**

## Chỗ hở đã nhận, một danh sách duy nhất
Danh sách này thay danh sách ở bản sửa 5. Nó gồm mọi chỗ bốn lượt kiểm và các phiên sửa đã nêu mà chưa đóng. Không chỗ nào có đường từ mạng tới, vì chưa có trang web. Tên hàm của từng dòng nằm ở trang chi tiết.

**Nhóm 1. Phần mềm chạy ngay bên trong Zero mà cố ý phá. Kín hẳn ở phần Ngăn riêng (Phần 14).**
Từ nay tới Phần 14 không phần mềm lạ nào được chạy bên trong Zero (câu 220).
- Mở thẳng tệp dữ liệu, không qua Zero: đọc được mọi sổ của mọi bộ não và ngăn riêng; sau khi có chìa thì giải được cả khoá đã cất, vì chìa gói theo tài khoản Windows mà nó đang chạy dưới đó.
- Đọc khoá của dấu chống giả từ bộ nhớ; thay hàm kiểm dấu; thay hàm nói "ngăn đã xong"; gọi các hàm bên trong; bỏ rào trong tệp kho; ghi thẳng vào bảng người và cấp; tự mở một tiến trình con với sổ người riêng. Cái giữ: bài quét đọc mã nguồn, và phần trang web thêm bài quét cho thư mục của nó.
- Hàm đóng dấu là hàm công khai; gọi thiếu nơi dữ liệu thì ra tấm thẻ nơi nào cũng nhận. Người kiểm lượt bốn gọi đây là "chìa cái mạnh nhất còn lại". Cái giữ: bài quét, sản phẩm chỉ gọi bốn chỗ và chỗ nào cũng đưa nơi dữ liệu. Phiên điều phối cân nhắc đóng sớm trong một phiên rất ngắn trước phần Cửa quyền (Phần 2); không thì tới Phần 14.
- Sổ người tin dấu hiệu do nơi gọi đưa. Số Telegram, Zalo của anh không bí mật, nên phần mềm con cầm sổ người có thể xưng là anh ở lối Telegram. Tư cách đó không được coi là tại máy: không mời người, không gắn lối vào được, nhưng làm được gần hết việc còn lại của anh: đọc mọi sổ, bỏ cả một bộ não vào thùng rác, ghi đè cài đặt, khoá người, xoá chữ trong vết. Cái giữ từ phần trang web (lát 1.10): bài quét "chỉ tệp cửa vào được gọi".
- Bài quét chỉ thấy lời gọi theo tên, trong code sản phẩm. Thư mục lệnh chạy đứng ngoài bài quét; phần trang web thêm tệp khởi chạy vào.
- Ô kết nối của kho khoá còn là ô công khai. Đóng: phiên 1.6f nếu kịp, không thì ở phần Cổng công cụ (lát 2.10).
- Hàm chép dữ liệu còn mang ô dấu. Chữ đó không dùng lại được. Đóng: một phiên rất ngắn trước Phần 2; phần trang web không ghi tấm thẻ xuống sổ hay nhật ký, có bài.

**Nhóm 2. Tư cách và quyền xem.**
- Dấu chống giả không có hạn. Tấm thẻ đã cấp cho người vừa bị khoá hay hạ cấp còn mở được sổ, thùng rác và kho khoá của bộ não tới khi Zero khởi động lại. Sổ người và quyền xem thì tra lại sổ nên chặn ngay. Cái giữ: phần trang web hỏi lại "ai đây" ở mỗi lượt, không giữ tấm thẻ qua lượt, có bài (lát 1.10, 1.11). Xét lại ở phần Sổ việc (lát 3.1).
- Quyền xem còn tin lời tả của nơi gọi về thứ đang mở là của ai. Đóng: từng phần có bảng nội dung thật, từ phần Trò chuyện (Phần 5); từ lát 1.10 mỗi phần có bài giữ.
- Thùng rác tin lời nơi gọi về việc ai tạo ra một món. Một Thành viên bỏ được hội thoại của người khác trong bộ não mình vào thùng rác và khai mình là người tạo. Em đã xét: chưa phải đóng trước phần trang web. Lý do: tầng kho hôm nay chưa có bảng nội dung nào ghi ai tạo ra món, nên chưa có gì để tra; bảng hội thoại chưa có, nên việc này chưa xảy ra được trên dữ liệu thật; trước Phần 14 chỉ mình anh dùng; và kẻ khai gian không được thêm quyền lấy lại nào so với quyền của người đã xoá. Đóng: phần Cửa quyền (lát 2.2) quyết ai được bỏ món của người khác; phần Trò chuyện (lát 5.12) cho thùng rác tra người tạo từ dòng thật.
- Ai cầm sổ vết của bộ não mình cũng ghi được một dòng vết, hay gửi được một tin báo, mang tên người khác, kể cả tên anh. Đóng: lát 2.1 đề nghị, phải xong trước lát 2.10.
- Quyền xem chưa xét nhóm chat có người lạ. Đóng: phần Telegram, Zalo (lát 8.3).
- Anh là quản trị Windows của máy, nên mở thẳng được tệp "việc của tôi" và trí nhớ riêng của người khác bằng tay. Code không đóng được. Nên nói thật với chị Nhi, anh Cường khi mở cho họ.

**Nhóm 3. Sổ vết.**
- Sổ vết chưa ký cho tới khi có chìa. Người sửa được tệp sổ thì sửa được dòng rồi tính lại cả chuỗi. Đóng: hai phiên giữ chìa và phần trang web (lát 1.10) nối hàm ký.
- Có ký rồi vẫn còn bốn ca: đặt lại một mốc cũ đã ký; xoá trắng rồi đặt mốc về số 0; hạ số khuôn của kho rồi xoá trắng; xoá chữ ký của mốc rồi mở không ký. Đóng: phiên 1.8f (mốc cất ngoài sổ, theo câu 254, 257), sau phần đăng nhập và trước khi Zero cho model tự ghi tệp (lát 2.10). Ca thứ tư đóng một nửa ngay ở lát 1.10.
- Sổ người ghi dòng vết trước khi làm việc, mà chưa ghi dòng kết quả sau việc. Việc hỏng giữa chừng thì vết nói một điều không xảy ra. Đóng: lát 1.14 hoặc 2.1 đề nghị.
- Giờ do nơi gọi đưa. Dọn thùng rác, rút gọn sổ vết, xoá chữ tin giờ đó; giờ sai tới tương lai thì xoá sớm. Cái giữ: chỉ việc hệ thống mang tư cách của anh gọi được. Đóng: phần Cài đặt và sao lưu (lát 13.3), giờ lấy từ một đồng hồ duy nhất.
- Khách xin xoá: chữ nhắc tới khách ở dòng không do khách tạo chưa bỏ được. Đóng: lát 12.18, là điều kiện mở cho khách thật (câu 256).
- Xoá tệp kho hệ thống rồi dựng một "anh" mới. Cần quyền sửa tệp trên máy. Đóng: phiên 1.8f nếu kịp; kín hẳn ở Phần 14.

**Nhóm 4. Hàm che.**
Vẫn không bắt được, có bài ghi lại sự thật này:
- Dán trơ trọi, không kèm chữ báo trước: mật khẩu, mã OTP, mã PIN, số tài khoản, số chứng minh 9 số.
- Chữ báo trước không có dấu hai chấm hay dấu bằng, hoặc viết kiểu khác thường.
- Điện thoại viết có gạch, hay chia nhóm lạ.
- Tên ô có thêm đuôi; mật khẩu nằm ở dòng dưới chữ báo trước; mật khẩu nằm trong một câu lệnh; chữ "mật khẩu" gõ kiểu dấu rời.
- Khối khoá PGP và vài dạng khoá của hãng khác.
- Số thẻ, số căn cước chen ký tự lạ.
- Che nhầm câu thường có chữ "pass", "mk", "token:".

Danh sách đủ từng kiểu ở báo cáo kiểm an toàn lượt hai. Đóng: một phiên che nữa (1.8h), trước phần đầu tiên ghi chữ do người gõ vào vết hay nhật ký, muộn nhất trước lát 4.2; lát 12.10 soát lại số tài khoản. Mật khẩu, mã OTP, mã PIN dán trơ trọi thì không mẫu nào bắt được: lát 4.2 đề nghị cách khác.

**Nhóm 5. Bản thử.**
- Chép hay nối tay thư mục tệp của bộ não thật vào bản thử.
- Dán khoá thật, token bot thật, tài khoản ứng dụng thật vào bản thử; gõ chuyện thật vào bot thử.
- Bản thử chạy dưới cùng tài khoản Windows với dữ liệu thật.
- Bản thử còn dùng chung được thư mục chìa với Zero thật, nếu người chạy đưa nhầm.

Đóng: điều cuối ở phiên 1.6f; luật bằng code cho việc nối tài khoản thật vào bản thử ở lát 6.1; còn lại là luật cho người vận hành, và Phần 14.

**Nhóm 6. Máy và tệp.**
- Quyền tệp chưa xét hết: thư mục cha của nơi dữ liệu, các thư mục con bên trong. Đóng: bước cài đặt của lát 1.10 tạo thư mục với quyền hẹp; lát 1.15 soát.
- Phép xét "ai là chủ của tệp" trên Windows chưa lượt nào chạy thật: chưa ai đổi chủ một tệp thật để thử. Đóng: lát 1.15.
- Nhánh chạy trên Linux chưa chạy lần nào. Đóng: lát 1.15.
- Cổng "chưa có ngăn" kiểm code bằng tệp trên đĩa, không phải code đã nạp. Đóng: Phần 14.

## Việc kế
1. Phiên điều phối soát lần sửa này; anh duyệt.
2. Phiên điều phối chép các trang đã sửa sang kho code, ghi vân tay mới. Em đã chạy thử trên một bản chép: cả 1.587 bài kiểm xanh, bộ gác xanh. Riêng thời gian thì bản chép của em chạy 61 giây, vượt mức trần 60, nên lệnh kiểm tầng ghi báo đỏ vì giờ ở đó; kho thật trên ổ D chạy 37 giây. Chậm do chỗ em đặt bản chép, không do chữ của bản này.
3. Bốn phiên sửa ngắn chạy được ngay, lần lượt: việc đổi sổ theo câu 252, 253; dòng vết xoá giữ 5 năm theo câu 255; phần giữ chìa không cần nới móc; các hàm hẹp cho phần đăng nhập.
4. Anh nới móc an toàn. Phiên 1.6e viết hai hàm giữ chìa và chạy lại nhóm bài kho khoá bằng chìa thật.
5. Phần trang web: lát 1.10 chia bốn phiên (khởi động và cài đặt; khung hai cổng; cửa vào; chỗ cắm), rồi lát 1.11 (đăng nhập).
6. Sau lát 1.11 và trước lát 2.10: phiên 1.8f (mốc cất ngoài sổ, cùng lệnh nhận lại). Lệnh nhận lại cần mật khẩu của anh, mà mật khẩu chỉ có từ phần đăng nhập, nên phiên này lùi ra sau lát 1.11. Cùng quãng đó: một phiên che nữa, một phiên rất ngắn cho hàm chép dữ liệu.

Chi tiết và danh sách phiên đánh số ở `sua-thiet-ke-6-chi-tiet.md`.

## Chỗ chưa chắc, nói thẳng
- Lần sửa này chưa ai soát.
- Em không chạy lại ca vượt rào nào. Em đọc code và tin bốn báo cáo kiểm; lượt bốn là lượt chạy lại gần nhất.
- Ba chỗ code chưa theo câu trả lời của anh (câu 252, 253, 255) mới là chữ; ba phiên sửa chưa chạy.
- Cái mốc cất ngoài sổ chưa qua người kiểm an toàn nào. Nó cũng không chống được người quay lui được cả sổ lẫn mốc trên cùng máy.
- Nếu anh quên mật khẩu đúng lúc sổ vết của hệ thống bị lệch mốc thì lệnh nhận lại không chạy được, và lệnh cứu quên mật khẩu cũng phải ghi vết. Hai lệnh cứu gặp nhau ở đó thế nào thì chưa có chữ; phiên 1.8f phải nêu trong bàn giao.
- Câu 255 nói dòng xoá chữ và dòng rút gọn. Trong code, dòng của lần dọn thùng rác cùng một loại với hai dòng đó, nên cũng sẽ giữ 5 năm. Giữ lâu hơn là phía an toàn; em ghi ra để anh biết.
- Nhóm bài kho khoá chưa lượt kiểm nào chạy thật được, vì chưa có chìa.
- Theo bản sửa 5, các tài liệu cũ còn năm dòng viết tên tắt của cơ chế giữ chìa của Windows: hai dòng ở trang Nền kỹ thuật, hai dòng ở phiếu việc 1.6, một dòng ở phiếu việc 1.8. Bản này không đụng năm dòng đó, vì móc an toàn của anh.
