"""Mọi trang của Zero để làm gì, làm thế nào, có những nút nào. Một nguồn duy nhất: dấu ? trên trang vẽ từ đây (qua /api/mang), và Zero đọc chính chỗ này khi người dùng hỏi cách dùng (mang/huong_dan.py).

TRANG: mã trang → {ten: tên trang, the: tên ngắn trên hàng thẻ, ta: một câu để làm gì, cach: nhiều nhất ba bước, vi_du, nut: {tên nút: bấm để làm gì}, nut_khi: như nut nhưng chỉ hiện khi có việc cho nó, chi_chu: chỉ Chủ thấy}.
HOP: hộp mở trong một trang, thêm `o` (trang nào) và `mo` (bấm nút nào để ra). Hộp gọi dấu ? của nó bằng hoiHop(d, mã) ở web/js/dau-hoi.js.
Trong `cach`, tên nút viết giữa hai dấu sao. bai/test_huong_dan.py mở từng trang ra dò: tên nút nào không có thật thì trượt."""

TRANG = {
    "tro-chuyen": {
        "ten": "Trò chuyện", "ta": "Nơi nhờ Zero mọi việc: hỏi, soạn thư, làm bảng, tra lịch.",
        "cach": ["Gõ việc cần nhờ vào ô dưới cùng, nói như nói với người.", "Có tệp thì kéo thả vào đây.", "Zero trả lời chưa đúng thì bấm **Chưa đúng** dưới câu đó. Zero sửa và nhớ cho lần sau."],
        "vi_du": "Đọc bảng công nợ này, chỉ ra ai quá hạn.",
        "nut": {"Thêm tệp, ứng dụng, gọi thoại, lệnh": "dấu cộng ở ô gõ, để gửi tệp hay ảnh", "Nói để gõ": "nói thay cho gõ", "Gửi": "gửi câu vừa gõ"},
        "nut_khi": {"Chưa đúng": "sửa một câu trả lời sai, Zero nhớ luôn", "Lưu cách làm này": "để lần sau Zero làm y như vậy", "Lưu thành Word": "lấy câu trả lời ra tệp Word", "Đưa vào mảng việc": "nằm trong ba chấm của cuộc, xếp cuộc vào đúng việc"},
    },
    "viec": {
        "ten": "Việc", "the": "Mọi việc", "ta": "Việc Zero làm thay anh chị: làm ngay, tới giờ, lặp lại, hay khi có chuyện xảy ra.",
        "cach": ["Bấm **Giao việc**, gõ việc cần làm. Zero tự làm, xong báo ở chuông.", "Việc lặp lại thì bấm **Đặt theo giờ**, chọn mỗi ngày hay mỗi tuần.", "Việc nào cần anh chị quyết thì nằm trên cùng, xem rồi bấm."],
        "vi_du": "7 giờ tối mỗi ngày tóm tắt thư chưa trả lời.",
        "nut": {"Giao việc": "nhờ Zero làm một việc", "Đặt theo giờ": "cho Zero làm vào một giờ, lặp lại được", "Tìm việc": "tìm lại việc đã giao"},
        "nut_khi": {"Chạy lại": "làm lại việc vừa hỏng", "Bỏ qua": "thôi việc vừa hỏng", "Xem đã làm gì": "xem Zero đã làm những bước nào"},
    },
    "cua-toi": {
        "ten": "Của tôi", "ta": "Việc anh chị tự làm, lịch hẹn, thói quen. Việc để Zero làm thay thì ở trang Việc.",
        "cach": ["Bấm **Thêm mới**, chọn việc, lịch hẹn hay thói quen.", "Điền giờ nếu muốn được nhắc.", "Làm xong thì bấm ô tròn trước tên việc."],
        "vi_du": "Nhắc tôi 4 giờ chiều gọi ngân hàng.",
        "nut": {"Thêm mới": "ghi một việc, lịch hẹn hay thói quen"},
    },
    "su-kien": {
        "ten": "Sự kiện", "ta": "Khi nơi khác có tin mới, như có đơn mới hay một trang web đổi nội dung, Zero tự làm việc anh chị dặn sẵn.",
        "cach": ["Bấm **Thêm nơi báo tin**, chọn tin tới từ đâu.", "Dặn Zero làm gì khi có tin.", "Công tắc bên cạnh mỗi dòng để tạm nghỉ hay bật lại."],
        "vi_du": "Trang này đổi giá thì báo cho tôi.",
        "nut": {"Thêm nơi báo tin": "cho Zero để ý một trang web, hộp thư hay phần mềm khác"},
    },
    "da-gui": {
        "ten": "Đã gửi", "ta": "Thư, lịch, ghi chú Zero đã gửi đi ở ứng dụng khác, và ứng dụng trả lời gì.",
        "cach": ["Dòng trên cùng là thứ vừa gửi.", "Bấm một dòng để xem đúng lời đã gửi.", "Tìm theo tên người nhận ở ô trên cùng."],
        "vi_du": "Thư gửi cô Hạnh hôm qua đã tới chưa?",
        "nut": {}, "nut_khi": {"Tìm trong những gì đã gửi": "gõ tên người nhận hay một chữ trong thư"},
    },
    "tep": {
        "ten": "Tài liệu", "the": "Tệp", "ta": "Mọi tài liệu: Excel, Word, PDF, ảnh, ghi chú. Bỏ vào đây, hỏi trong trò chuyện là Zero mở ra đọc.",
        "cach": ["Thả tệp vào trang này, hay bấm **Tải lên**.", "Bấm **Nhờ Zero xếp** khi có tệp chưa xếp, Zero đọc rồi chia theo từng việc.", "Tìm tệp cũ thì mở dần **Thư mục trên máy**, hoặc sang Trò chuyện hỏi, Zero tự tìm đúng tệp."],
        "vi_du": "Hợp đồng thuê nhà hết hạn ngày nào?",
        "nut": {"Tải lên": "chọn tệp từ máy", "Mới": "tạo ghi chú hay tệp trống", "Tìm trong mọi tệp, theo tên và nội dung": "tìm cả chữ nằm trong tệp", "Mảng việc mới": "lập chỗ riêng cho một loại việc. Mở mảng ra là hỏi được ngay, thấy các cuộc cũ của việc đó"},
        "nut_khi": {"Nhờ Zero xếp": "chia các tệp mới vào đúng việc", "Thư mục trên máy": "cây thư mục có số tệp ở từng chỗ. Chọn Ngày sửa để xem mọi tệp, mới trước", "Mở thư mục": "mở cửa sổ thư mục của máy ở đúng chỗ đó, chỉ có khi ngồi ở máy chạy Zero", "Chép đường dẫn": "chép chỗ của tệp trên máy để dán vào nơi khác", "Đưa sang trợ lý khác": "nằm trong ba chấm của tệp, chỉ có khi đã có từ hai trợ lý"},
    },
    "chia-se": {
        "ten": "Chia sẻ", "ta": "Các liên kết đã gửi cho người ngoài: ai xem, còn hạn bao lâu, thu hồi lúc nào cũng được.",
        "cach": ["Bấm **Chia sẻ tệp**, chọn một tệp.", "Bấm Tạo liên kết rồi chép, gửi cho người cần xem.", "Muốn thôi thì mở ba chấm ở dòng đó, tắt liên kết."],
        "vi_du": "Gửi thực đơn cho khách xem mà không cần họ có Zero.",
        "nut": {"Chia sẻ tệp": "tạo một liên kết để người ngoài xem tệp"},
    },
    "khach": {
        "ten": "Khách", "the": "Hộp thư", "ta": "Tin khách nhắn từ mọi kênh về đây.",
        "cach": ["Nối nơi khách hay nhắn ở thẻ **Kênh**.", "Khách nhắn thì cuộc chat hiện ở cột trái, bấm vào để đọc.", "Gõ câu trả lời rồi bấm Gửi. Muốn Zero viết sẵn thì vào thẻ **Cách trả lời**."],
        "vi_du": "Khách hỏi giá trên Zalo, trả lời ngay tại đây.",
        "nut": {"Kênh": "thẻ để nối Zalo, Telegram, Facebook", "Cách trả lời": "thẻ để Zero soạn sẵn câu trả lời", "Đơn và lịch": "thẻ xem đơn khách đặt"},
    },
    "khach/don": {
        "ten": "Đơn và lịch", "ta": "Bot lên bản nháp từ cuộc chat, giá lấy ở bảng giá. Xem rồi xác nhận.",
        "cach": ["Khách chốt món trong tin nhắn là đơn tự hiện ở đây.", "Đọc lại món, giá, địa chỉ. Sai thì bấm **Sửa**.", "Bấm **Xác nhận, báo khách** để nhận đơn và nhắn cho khách."],
        "vi_du": "Khách nhắn: cho em hai bạc xỉu giao lúc 3 giờ.",
        "nut": {"Kênh": "thẻ để nối nơi khách nhắn"},
        "nut_khi": {"Xác nhận, báo khách": "nhận đơn và gửi tin cho khách", "Chỉ xác nhận": "nhận đơn, không nhắn gì", "Sửa": "đổi món, giá, giờ của đơn", "Bỏ": "không nhận đơn này"},
    },
    "khach/bot": {
        "ten": "Cách trả lời khách", "the": "Cách trả lời", "ta": "Zero soạn sẵn câu trả lời theo bảng giá và quy định của việc đã chọn. Người đọc rồi bấm Gửi, khách mới nhận.",
        "cach": ["Bấm **Nối kênh khách**, chọn nơi khách nhắn vào.", "Ghi vài điều về tiệm rồi nhắn thử như một người khách.", "Thấy trả lời đúng thì nối kênh và bật."],
        "vi_du": "Khách hỏi giờ mở cửa, câu trả lời đã nằm sẵn, chỉ việc bấm Gửi.",
        "nut": {"Nối kênh khách": "làm từng bước để Zero soạn câu trả lời cho khách"},
        "nut_khi": {"Dạy": "điền câu trả lời cho điều khách hỏi mà bot chưa biết"},
    },
    "khach/kenh": {
        "ten": "Kênh", "ta": "Nối nơi khách hay nhắn, tin sẽ về chung một hộp thư. Máy tắt thì không nhận được tin.",
        "cach": ["Chọn nơi khách hay nhắn. Dễ nhất là **Zalo Bot** hoặc **Telegram**, chừng năm phút.", "Làm theo các bước hiện ra, chép mã họ đưa và dán vào ô.", "Nhắn thử một câu từ điện thoại, xem đã về Hộp thư chưa."],
        "vi_du": "Khách nhắn Zalo, tin hiện ngay trong Zero.",
        "nut": {"Nối kênh khách": "làm từng bước, có Zero soạn sẵn câu trả lời", "Telegram": "nối Telegram, chừng 5 phút", "Zalo Bot": "nối Zalo bằng một tài khoản bot, chừng 5 phút, không mất tiền",
                "Zalo cá nhân": "quét mã QR bằng một nick phụ, Zalo có thể khoá nick đó", "Zalo OA": "nối trang Zalo chính thức của tiệm, cần gói trả tiền và địa chỉ web riêng", "Messenger": "nối trang Facebook của tiệm, cần địa chỉ web riêng"},
        "nut_khi": {"Khách đợi quá bao nhiêu phút thì báo": "Zero nhắc khi khách đợi lâu", "Kiểm tra kết nối": "nằm trong ba chấm của kênh, tìm chỗ hỏng khi tin không về hay không gửi được", "Gỡ kênh": "thôi nhận tin từ kênh đó"},
    },
    "khach/so-lieu": {
        "ten": "Số liệu", "ta": "Khách nhắn nhiều hay ít, đợi bao lâu, câu nào người phải tự xem kỹ.",
        "cach": ["Chọn **7 ngày**, **30 ngày** hay **90 ngày**.", "Đọc câu đầu tiên: đó là kết luận.", "Khách phải đợi lâu thì sang thẻ **Cách trả lời** nhờ Zero soạn sẵn."],
        "vi_du": "Tuần này khách phải đợi lâu hơn tuần trước không?",
        "nut": {"7 ngày": "xem tuần vừa rồi", "30 ngày": "xem tháng vừa rồi", "90 ngày": "xem ba tháng vừa rồi"},
    },
    "khach/tao": {
        "ten": "Nối kênh khách", "ta": "Chọn nơi khách nhắn vào, thử vài câu, nối rồi bật.",
        "cach": ["Chọn nơi khách hay nhắn.", "Ghi vài điều về tiệm: bán gì, giá, giờ mở cửa.", "Nhắn thử, ưng rồi mới nối và bật. Khách chưa thấy gì trước lúc đó."],
        "vi_du": "Bán cà phê, mở 7 giờ sáng, giao trong 3 cây số.",
        "nut": {"Kênh": "về danh sách các nơi đã nối"},
    },
    "ung-dung": {
        "ten": "Ứng dụng", "the": "Mọi ứng dụng", "ta": "Nối lịch, email, phần mềm bán hàng, bảng tính. Nối xong, hỏi câu sau là Zero dùng được.",
        "cach": ["Tìm tên ứng dụng ở ô **Tìm ứng dụng**, bấm vào.", "Bấm Đăng nhập, đồng ý ở trang của hãng. Có hãng thì đưa một mã để dán.", "Mới nối thì Zero hỏi trước khi gửi hay sửa. Đổi lúc nào cũng được ở phần Quyền."],
        "vi_du": "Nối Gmail rồi hỏi: hôm nay có thư nào cần trả lời?",
        "nut": {"Tìm ứng dụng": "gõ tên ứng dụng muốn nối", "Thêm ứng dụng khác": "phần mềm không có trong danh sách", "Gmail": "nối hộp thư Gmail", "Google Lịch": "nối lịch hẹn", "Google Drive": "nối tệp trên Google"},
        "nut_khi": {"Kiểm tra kết nối": "đọc thử từng ứng dụng đã nối, cái nào hỏng thì nói vì sao và có nút sửa", "Chỉ đọc": "mức quyền: Zero chỉ xem", "Đề xuất": "mức quyền: Zero soạn sẵn, người bấm mới làm", "Toàn quyền": "mức quyền: Zero tự làm, vẫn hỏi khi xoá hay chi tiền"},
    },
    "bai-hoc": {
        "ten": "Quy định", "ta": "Điều anh chị đã dặn, và những luật Zero có sẵn. Cách làm cho việc lặp lại thì ở Kỹ năng.",
        "cach": ["Bấm **Thêm quy định cho Mọi việc**, viết như dặn một người mới vào làm.", "Chữ nào không bao giờ được gửi ra ngoài thì mở Thêm chữ cấm gửi ra ngoài. Dòng đó có hình ổ khoá, Zero chặn hẳn.", "Bấm **Có sẵn** để xem Zero vốn theo những luật nào."],
        "vi_du": "Giá phải viết 1.250.000 đ, không viết 1tr250.",
        "nut": {"Thêm quy định cho Mọi việc": "dấu cộng cạnh chữ Mọi việc, dặn một điều", "Mang từ ChatGPT, Claude": "chép lời đã dặn bên đó sang", "Tìm quy định": "tìm lại điều đã dặn", "Có sẵn": "các luật Zero luôn theo"},
        "nut_khi": {"Sửa": "đổi lời một quy định", "Bỏ": "thôi áp dụng một quy định"},
    },
    "ky-nang": {
        "ten": "Kỹ năng", "the": "Mọi kỹ năng", "ta": "Những việc Zero biết làm sẵn, và cách làm riêng anh chị đã dạy. Gặp đúng việc là Zero mở ra làm theo.",
        "cach": ["Bấm **Có sẵn**, chọn một câu mẫu là Zero làm luôn. Trong Trò chuyện thì gõ / để chọn.", "Muốn làm khác đi thì mở nội dung gốc, bấm **Làm bản riêng của tôi**.", "Việc của riêng anh chị thì bấm **Nhờ Zero viết**, kể cách vẫn làm. Lần sau Zero làm y như thế."],
        "vi_du": "Báo cáo tuần luôn có ba phần, một trang.",
        "nut": {"Có sẵn": "các kỹ năng Zero biết làm sẵn", "Nhờ Zero viết": "kể cách làm, Zero ghi lại", "Thêm từ gói": "lấy cách làm từ một tệp người khác gửi"},
        "nut_khi": {"Làm bản riêng của tôi": "đổi một kỹ năng có sẵn theo ý mình", "Xem nội dung gốc": "đọc nguyên văn hướng dẫn Zero làm theo"},
    },
    "model": {
        "ten": "Model, chi phí", "the": "Chọn model", "chi_chu": True, "ta": "Bộ máy Zero dùng để nghĩ. Đổi lúc nào cũng được, quy định và tệp giữ nguyên.",
        "cach": ["Không cần đổi gì, Zero đã chọn sẵn cái hợp nhất.", "Muốn trả lời kỹ hơn hay nhanh hơn thì chọn dòng khác.", "Xem đã tốn bao nhiêu ở thẻ **Chi phí**."],
        "vi_du": "Dùng thử loại nhanh cho câu hỏi vặt.",
        "nut": {"Chi phí": "thẻ xem đã tốn bao nhiêu"},
    },
    "chi-phi": {
        "ten": "Chi phí", "chi_chu": True, "ta": "Tốn bao nhiêu tiền AI, vì việc gì, và đặt mức trần cho cả máy.",
        "cach": ["Chọn khoảng ngày muốn xem.", "Xem ba chỗ tốn nhất.", "Sợ vượt thì điền **Mỗi tháng (đô)**, tới gần mức đó Zero nhắc."],
        "vi_du": "Tháng này tốn bao nhiêu cho việc trả lời khách?",
        "nut": {"7 ngày": "xem tuần vừa rồi", "30 ngày": "xem tháng vừa rồi", "Mỗi ngày (đô)": "mức cao nhất cho một ngày", "Mỗi tháng (đô)": "mức cao nhất cho một tháng"},
    },
    "may-nay": {
        "ten": "Máy này", "chi_chu": True, "ta": "Máy chạy Zero còn khoẻ không: ổ đĩa, bộ nhớ, chương trình đang mở, tệp tạm.",
        "cach": ["Đọc dòng đầu tiên: máy khoẻ hay có gì phải lo. Mục Lớp canh cho biết Zero có đang gửi ra ngoài được không.", "Có nút dọn thì bấm, Zero chỉ dọn tệp tạm của mình.", "Muốn nghỉ hẳn thì bấm **Tắt Zero**. Lúc tắt không việc nào chạy."],
        "vi_du": "Máy chạy chậm, xem ổ đĩa còn trống không.",
        "nut": {"Tắt Zero": "tắt hẳn, mọi việc đặt giờ dừng theo"},
        "nut_khi": {"Gom vào một thư mục": "đưa cả phần mềm và dữ liệu vào thư mục Zero", "Dời Zero sang chỗ khác": "đem trọn thư mục Zero sang ổ khác"},
    },
    "cai-dat-chung": {
        "ten": "Cài đặt", "ta": "Zero tự lo gần hết phần ở đây. Anh chị chỉ cần vào khi muốn đổi điều gì.",
        "cach": ["Zero được làm gì: nối **Ứng dụng**.", "Zero nhớ gì: điều đã dặn ở **Quy định**.", "Mục hay dùng thì cho ra thanh bên bằng nút ở cuối dòng."],
        "vi_du": "Muốn chữ to hơn thì vào Giao diện và báo tin.",
        "nut": {"Ứng dụng": "nối email, lịch, phần mềm bán hàng", "Quy định": "điều đã dặn Zero", "Giao diện và báo tin": "màu, cỡ chữ, cách báo tin", "Tài khoản": "ai được dùng Zero này"},
    },
    "cai-dat": {
        "ten": "Giao diện và báo tin", "the": "Giao diện", "ta": "Màu sắc, cỡ chữ, linh vật, cách Zero báo tin, và khi nào Zero hỏi trước.",
        "cach": ["Chữ nhỏ quá thì chọn **Lớn** hay **Rất lớn**.", "Chọn **Sáng** hoặc **Tối** cho đỡ mỏi mắt.", "Muốn điện thoại reo khi có tin thì bật Thông báo đẩy ở dưới."],
        "vi_du": "Nhắn Zero: cho chữ to lên. Zero đổi luôn.",
        "nut": {"Sáng": "nền sáng", "Tối": "nền tối", "Lớn": "chữ lớn", "Rất lớn": "chữ rất lớn", "Tên trợ lý": "đặt tên khác cho Zero", "Hỏi trước khi đổi tài liệu gốc": "Zero hỏi rồi mới sửa, xoá, dời tệp anh chị đưa"},
        "nut_khi": {"Mở thư mục": "xem tài liệu của các trợ lý ngay trên máy, chỉ Chủ thấy", "Đổi chỗ": "để tài liệu ở ổ hay thư mục khác, chỉ Chủ thấy", "Dời ra đây": "đưa tài liệu đang nằm sâu trong máy ra chỗ dễ thấy", "Chỉ lại": "thư mục vừa dời đi chỗ khác, chỉ cho Zero chỗ mới", "Lấy lại": "thư mục đã bị xoá, Zero dựng lại từ lần làm việc cuối", "Thu lại": "thôi cho Zero đọc một trang web mà không hỏi"},
    },
    "giong-noi": {
        "ten": "Giọng nói", "ta": "Giọng Zero dùng để đọc và để nghe anh chị nói.",
        "cach": ["Chọn giọng ở **Giọng đọc**.", "Bấm **Nghe thử**.", "Đọc nhanh quá thì đổi **Tốc độ**."],
        "vi_du": "Đang lái xe, nhờ Zero đọc câu trả lời.",
        "nut": {"Giọng đọc": "chọn giọng", "Nghe thử": "nghe giọng vừa chọn", "Tốc độ": "đọc nhanh hay chậm", "Zero nghe bằng": "cách Zero nghe tiếng nói"},
    },
    "sao-luu": {
        "ten": "Sao lưu", "chi_chu": True, "ta": "Mỗi đêm Zero tự chụp lại mọi thứ, để máy hỏng hay lỡ xoá thì lấy lại được.",
        "cach": ["Không phải làm gì, mỗi đêm Zero tự làm.", "Cắm ổ cứng ngoài rồi bấm **Chọn thư mục**, để máy hỏng vẫn còn một bản.", "Cần quay lại hôm trước thì bấm **Khôi phục** ở đúng ngày đó."],
        "vi_du": "Lỡ xoá nhầm, lấy lại bản tối qua.",
        "nut": {"Sao lưu ngay": "chụp một bản ngay bây giờ", "Từ một thư mục khác": "lấy lại từ bản để ở ổ cứng ngoài"},
        "nut_khi": {"Khôi phục": "đưa Zero về đúng ngày đó", "Chọn thư mục": "để thêm một bản ở ngoài máy này"},
    },
    "tu-xa": {
        "ten": "Dùng từ xa", "chi_chu": True, "ta": "Mở Zero cho điện thoại và máy khác vào được. Chưa bật thì chỉ dùng được trên máy tính chạy Zero.",
        "cach": ["Chỉ dùng ở nhà: bấm **Mở cho mạng nhà**, quét hình vuông hiện ra bằng điện thoại.", "Ra ngoài cũng dùng: cài Tailscale theo từng bước rồi bấm **Mở qua Tailscale**.", "Máy tính chạy Zero phải đang bật thì nơi khác mới vào được."],
        "vi_du": "Ngồi quán cà phê, mở điện thoại hỏi Zero.",
        "nut": {"Mở cho mạng nhà": "điện thoại chung Wi-Fi vào được", "Mở qua Tailscale": "đi đâu cũng vào được, chỉ máy của mình", "Cách làm từng bước": "mở phần chỉ dẫn"},
    },
    "cap-nhat": {
        "ten": "Cập nhật", "chi_chu": True, "ta": "Xem Zero có bản mới không, kiểm trước rồi mới chuyển. Dữ liệu giữ nguyên.",
        "cach": ["Có bản mới thì hiện một nút ở đây, bấm là Zero tự lo.", "Bản mới không mở được thì Zero tự quay về bản cũ.", "Không có nút nào là đang dùng bản mới nhất."],
        "vi_du": "Zero vừa có tính năng mới, muốn dùng ngay.", "nut": {},
    },
    "nguoi": {
        "ten": "Tài khoản", "the": "Người dùng", "ta": "Ai được vào Zero này, mật khẩu của anh chị, và những máy đang đăng nhập.",
        "cach": ["Thêm nhân viên hay người nhà: bấm **Thêm người**, đặt tên, tên đăng nhập và mật khẩu, đưa cho họ.", "Bật Cho dùng chung nếu muốn họ thấy khách và tài liệu của tiệm.", "Họ dùng máy khác thì Chủ mở trang Dùng từ xa."],
        "vi_du": "Cho chị Lan kế toán vào xem công nợ.",
        "nut": {"Thêm người": "tạo tài khoản cho nhân viên hay người nhà, chỉ Chủ thấy", "Tên của anh chị": "tên hiện trên trang và tên Zero gọi, tên đăng nhập giữ nguyên", "Zero gọi tôi là": "đổi cách xưng hô", "Mật khẩu mới": "đổi mật khẩu của mình", "Đăng xuất máy này": "thoát ra"},
    },
    "tro-ly": {
        "ten": "Trợ lý này", "ta": "Trợ lý đang mở giữ gì, ai dùng được. Mỗi trợ lý có tài liệu, quy định và người dùng riêng.",
        "cach": ["Muốn tách riêng một mảng, như kế toán, thì bấm **Tạo trợ lý**.", "Cho người khác dùng cùng thì thêm họ ở phần Ai dùng được.", "Đổi trợ lý thì bấm tên trợ lý ở góc trên bên trái. Mục Lớp canh cho biết trợ lý này gửi ra ngoài được không. Không dùng nữa thì xuống cuối trang, bấm Cất trợ lý hoặc Xoá trợ lý."],
        "vi_du": "Một trợ lý cho sổ sách, một trợ lý trả lời khách.",
        "nut": {"Tạo trợ lý": "lập thêm một trợ lý riêng", "Đổi tên": "đặt tên khác", "Mở thư mục": "mở tài liệu của trợ lý này trên máy, thả tệp vào là dùng được", "Từ thư mục trên máy": "tạo từ một thư mục có sẵn"},
        "nut_khi": {"Thêm người": "cho một người đã có tài khoản dùng trợ lý này", "Cất trợ lý": "ở cuối trang, ẩn trợ lý đi mà giữ nguyên mọi thứ", "Xoá trợ lý": "ở cuối trang, bỏ vào thùng rác 30 ngày. Trợ lý duy nhất thì chưa xoá được",
                    "Lấy lại": "đưa trợ lý đã cất hay đã xoá trở lại", "Xoá hẳn": "ở Thùng rác, xoá khỏi máy ngay, không lấy lại được"},
    },
    "code": {
        "ten": "Code", "chi_chu": True, "ta": "Nhờ Zero viết và sửa phần mềm trong một thư mục. Việc hằng ngày thì dùng Trò chuyện.",
        "cach": ["Bấm **Phiên mới**, chọn thư mục rồi nói việc cần làm.", "Zero sửa ngay trong đó và nhớ bản trước mỗi lần sửa.", "Chưa ưng thì trả về như trước."],
        "vi_du": "Làm một trang thực đơn cho tiệm.",
        "nut": {"Phiên mới": "bắt đầu một việc mới"},
    },
    "cac-cuoc": {
        "ten": "Trò chuyện", "ta": "Mọi cuộc trò chuyện với Zero. Tìm được cả trong lời nhắn. Cuộc đã cất và đã xoá cũng nằm ở đây.",
        "cach": ["Gõ một chữ còn nhớ vào ô tìm.", "Bấm một dòng để mở lại và hỏi tiếp.", "Lỡ xoá thì vào **Thùng rác** lấy lại."],
        "vi_du": "Tìm lại cuộc nói về bảng giá Tết.",
        "nut": {"Cuộc mới": "hỏi một chuyện khác", "Đã cất": "cuộc đã cất đi", "Thùng rác": "cuộc đã xoá, lấy lại được"},
    },
}

HOP = {
    "noi-ung-dung": {
        "ten": "Nối một ứng dụng", "o": "ung-dung", "mo": "bấm tên ứng dụng", "ta": "Cho Zero vào ứng dụng này bằng chính tài khoản của anh chị.",
        "cach": ["Có nút Đăng nhập thì bấm, trang của hãng mở ra, chọn tài khoản rồi đồng ý.", "Không có nút đó thì làm theo các bước ghi trong hộp để lấy một mã, dán vào ô.", "Xong là ứng dụng nằm ở đầu trang. Gỡ ra lúc nào cũng được."],
        "vi_du": "Chưa có quyền lấy mã thì nhờ người quản lý phần mềm đó lấy giúp.",
    },
    "quyen": {
        "ten": "Quyền của ứng dụng", "o": "ung-dung", "mo": "bấm một ứng dụng đã nối", "ta": "Zero được làm tới đâu trong ứng dụng này, và ai dùng được.",
        "cach": ["**Chỉ đọc**: Zero chỉ xem, không gửi, không sửa.", "**Đề xuất**: Zero soạn sẵn, anh chị bấm Đồng ý mới gửi.", "**Toàn quyền**: Zero tự làm. Vẫn hỏi khi xoá, chi tiền, hay gửi cho người lạ."],
        "vi_du": "Mới dùng thì để Đề xuất. Thấy đúng nhiều lần rồi hãy nới.",
    },
    "quy-dinh": {
        "ten": "Thêm quy định", "o": "bai-hoc", "mo": "bấm Thêm quy định cho Mọi việc", "ta": "Một điều Zero phải theo từ nay về sau.",
        "cach": ["Viết một câu, như dặn người mới vào làm.", "Có chữ tuyệt đối không được gửi ra ngoài thì ghi vào ô Chữ cấm. Zero chặn hẳn mọi tin có chữ đó.", "Bấm Thêm. Câu hỏi kế tiếp là Zero theo ngay."],
        "vi_du": "Không hứa giao trong ngày. Chữ cấm: giao trong ngày.",
    },
    "tao-tro-ly": {
        "ten": "Tạo trợ lý", "o": "tro-ly", "mo": "bấm Tạo trợ lý", "ta": "Lập một trợ lý riêng, có tài liệu và người dùng riêng.",
        "cach": ["Ghi trợ lý này làm gì.", "Chọn Người trong nhà để làm việc với mình, hay Trả lời khách để soạn câu cho khách.", "Chọn ai dùng được và đưa tài liệu vào. Để sau cũng được."],
        "vi_du": "Theo dõi công nợ, chỉ mình và chị Lan dùng.",
    },
    "dua-sang": {
        "ten": "Đưa tệp sang trợ lý khác", "o": "tep", "mo": "bấm ba chấm của tệp, chọn Đưa sang trợ lý khác", "ta": "Chép một tệp cho trợ lý khác dùng. Tệp ở đây giữ nguyên.",
        "cach": ["Chọn trợ lý nhận và việc dùng tới tệp này.", "Đưa cho trợ lý trả lời khách thì bỏ các cột khách không nên thấy, như giá nhập.", "Xem lại phần Trong tệp có gì rồi bấm Đưa sang."],
        "vi_du": "Đưa bảng giá cho trợ lý bán hàng, bỏ cột giá nhập.",
    },
    "them-nguoi": {
        "ten": "Thêm người", "o": "nguoi", "mo": "bấm Thêm người", "ta": "Tạo tài khoản cho nhân viên hay người nhà.",
        "cach": ["Đặt tên và mật khẩu, nói cho họ biết.", "Bật Cho dùng chung thì họ thấy khách, đơn và tài liệu ở trợ lý này. Tắt thì họ có Zero riêng.", "Họ dùng máy khác thì mở trang Dùng từ xa để lấy địa chỉ gửi họ."],
        "vi_du": "Lan, dùng chung trợ lý của tiệm.",
    },
    "chia-se": {
        "ten": "Tạo liên kết chia sẻ", "o": "chia-se", "mo": "bấm Chia sẻ tệp", "ta": "Cho người ngoài xem mà họ không cần có Zero.",
        "cach": ["Chọn liên kết sống được bao lâu.", "Tài liệu riêng tư thì mở Mật khẩu, tên, địa chỉ và đặt mật khẩu.", "Bấm Tạo liên kết, chép rồi gửi. Người khác mở được khi máy chạy Zero đang bật và đã mở Dùng từ xa."],
        "vi_du": "Gửi báo giá cho khách, hạn bảy ngày.",
    },
}
