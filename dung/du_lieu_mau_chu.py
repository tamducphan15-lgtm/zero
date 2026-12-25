"""Phần chữ của du_lieu_mau.py: tiệm cà phê Mây sau vài tuần dùng Zero. Dài ngắn cố ý lệch nhau để lộ chỗ vỡ bố cục. `gio` là cách đây mấy giờ."""

CHUYEN_GIA = [
    {"ten": "Kế toán Mây", "mo_ta": "Sổ thu chi, công nợ, thuế khoán của tiệm.", "vai": "Làm từ số trong tệp Kế toán, không ước lượng. Số nào chưa có thì nói rõ là chưa có. Tổng luôn tính lại một lần trước khi đưa.", "nhan": ["tiền", "thuế"], "ghim": True, "tai_lieu": ["Kế toán/Sổ chi hằng ngày.csv"]},
    {"ten": "Tư vấn khách", "mo_ta": "Trả lời khách nhắn hỏi món, giá, đặt bàn, giao hàng.", "vai": "Trả lời đúng điều khách hỏi trước, rồi gợi ý thêm một món. Giá lấy ở Bảng giá, không tự nhớ.", "nhan": ["khách", "bán hàng"], "ghim": True, "tai_lieu": ["Thực đơn/Bảng giá.csv", "Thực đơn/Định lượng.txt"]},
    {"ten": "Viết bài", "mo_ta": "Bài đăng Facebook, mô tả món, thư cảm ơn khách.", "vai": "Câu ngắn, giọng ấm, kể một chi tiết thật của tiệm. Không dùng quá một dấu chấm than. Đưa hai bản để chọn.", "nhan": ["tiếp thị"]},
    {"ten": "Pha chế trưởng kiêm người nghĩ món mới theo mùa", "mo_ta": "Công thức, định lượng, giá vốn từng ly và việc thử món mới trước khi đưa lên thực đơn. Biết rõ nguyên liệu nào đang có, nguyên liệu nào phải đặt trước.", "vai": "Công thức ghi theo gam và mililit. Mỗi món mới kèm giá vốn, giá bán gợi ý và cách pha dưới hai phút.", "nhan": ["món mới", "giá vốn", "công thức", "nguyên liệu"]},
    {"ten": "Nhân sự", "mo_ta": "Xếp ca, tính lương, nhận người mới.", "vai": "Xếp ca không ai làm quá 6 ngày một tuần. Tính lương theo giờ thật trong bảng.", "nhan": []},
    {"ten": "Luật", "mo_ta": "Đọc hợp đồng, chỉ chỗ bất lợi.", "vai": "Chỉ ra điều khoản bất lợi, viết lại câu dễ hiểu. Chuyện lớn thì khuyên hỏi luật sư.", "nhan": ["hợp đồng"]},
]

TEAM = [
    {"ten": "Mở quán thứ hai", "muc_dich": "Tính xem có nên mở thêm một quán ở Đà Lạt trong năm tới, chọn mặt bằng, lập ngân sách và kế hoạch tuyển người.", "cach": "cung_luc", "cg": ["Kế toán Mây", "Nhân sự", "Luật"], "nhi": True, "gio": 5,
     "tin": ["N:@Kế toán Mây @Luật xem giúp hai mặt bằng ở đường Trần Hưng Đạo và Hồ Tùng Mậu, nên chọn chỗ nào?",
             "Z@Kế toán Mây:Theo giá thuê và lượng khách ước chừng:\n\n| | Trần Hưng Đạo | Hồ Tùng Mậu |\n|---|---:|---:|\n| Tiền thuê một tháng | 38.000.000 đ | 26.000.000 đ |\n| Đặt cọc | 114.000.000 đ | 52.000.000 đ |\n| Số ly để hoà vốn mỗi ngày | 165 | 118 |\n\nHồ Tùng Mậu nhẹ vốn hơn **74 triệu** ở tháng đầu.",
             "Z@Luật:Hợp đồng ở Trần Hưng Đạo cho chủ nhà lấy lại mặt bằng sau 60 ngày báo trước, không đền tiền sửa sang. Nên xin đổi thành 6 tháng, hoặc ghi rõ mức đền.", "N:Vậy nghiêng về Hồ Tùng Mậu. Cuối tuần đi xem lại."],
     "viec": [{"de": "Lập ngân sách sáu tháng đầu cho quán ở Hồ Tùng Mậu, gồm cả tiền sửa sang và lương", "sao": "nghiem_thu", "gio": 4,
               "ket": "Sáu tháng đầu cần **486 triệu**, trong đó 210 triệu là sửa sang và máy móc.\n\n| Khoản | Số tiền |\n|---|---:|\n| Đặt cọc và thuê | 208.000.000 đ |\n| Sửa sang, máy móc | 210.000.000 đ |\n| Lương ba người | 68.000.000 đ |\n\nTháng thứ năm bắt đầu có lãi nếu bán đủ 130 ly một ngày.",
               "phan": [("Kế toán Mây", "Tính tiền thuê, sửa sang, máy móc sáu tháng đầu.", "Có tổng từng khoản\nTổng cộng khớp các dòng"), ("Nhân sự", "Tính lương ba người theo ca của quán mới.", "Ghi rõ số giờ mỗi người\nLương giờ lấy từ bảng lương")]},
              {"de": "So giấy phép cần có khi mở quán ở Đà Lạt", "sao": "xong", "gio": 50, "ket": "Cần ba giấy: đăng ký hộ kinh doanh, an toàn thực phẩm, cam kết phòng cháy. Làm xong trong khoảng 20 ngày.", "phan": [("Luật", "Liệt kê giấy phép và nơi nộp.", "Đủ tên giấy và thời hạn")]}]},
    {"ten": "Thực đơn mùa", "muc_dich": "Mỗi tháng ba món mới.", "cach": "lan_luot", "cg": ["Pha chế trưởng kiêm người nghĩ món mới theo mùa", "Viết bài"], "nhi": True, "gio": 27,
     "tin": ["N:Tháng sau nghĩ món gì hợp trời lạnh?", "Z:Ba món gợi ý: ca cao quế, trà gừng mật ong, latte khoai lang tím. Giá vốn đều dưới 14.000 đ một ly, pha dưới hai phút."]},
    {"ten": "Tết", "muc_dich": "", "cach": "cung_luc", "cg": ["Viết bài", "Kế toán Mây"], "nhi": False, "gio": 74, "tin": ["N:Quà Tết cho khách quen năm nay làm gì?", "Z:Gói 100 gam cà phê rang kèm thiệp viết tay. Giá vốn khoảng 32.000 đ một phần, 60 phần hết 1.920.000 đ."]},
]

DU_AN = [
    {"ten": "Quán thứ hai ở Đà Lạt", "hinh": "cua_hang", "huong_dan": "Tính tiền theo đồng, làm tròn tới nghìn. Mỗi lần so mặt bằng thì kèm số ly hoà vốn.", "thu_muc": "Hợp đồng", "chuyen_gia": "", "nguoi": True},
    {"ten": "Tết", "hinh": "dich", "huong_dan": "", "chuyen_gia": "Viết bài", "nguoi": False},
]

_DAI = [
    "N:Tôi muốn mở quán thứ hai ở Đà Lạt, bắt đầu nghĩ từ đâu?",
    "Z:Nên đi theo thứ tự này, xong bước trước mới tốn tiền cho bước sau.\n\n## 1. Tính xem quán hiện tại nuôi nổi không\n\nMỗi tháng tiệm đang dư khoảng **38 triệu**. Quán mới thường lỗ ba tới năm tháng đầu, nên cần sẵn ít nhất 180 triệu ngoài tiền sửa sang.\n\n## 2. Chọn khách trước, chọn chỗ sau\n\n- Khách du lịch: đông cuối tuần, vắng ngày thường, thích chỗ chụp ảnh.\n- Khách ở lâu và sinh viên: đều hơn, ngồi lâu, giá phải mềm.\n\n## 3. Xem mặt bằng vào ba buổi khác nhau\n\nĐếm người đi ngang lúc 8 giờ sáng, 3 giờ chiều, 8 giờ tối. Cùng một chỗ có thể lệch nhau bốn lần.",
    "N:Tôi nghiêng về khách ở lâu và sinh viên.", "Z:Vậy nên tìm quanh trường đại học hoặc đường Hồ Tùng Mậu. Giá một ly nên giữ dưới 40.000 đ, và cần nhiều ổ cắm, bàn rộng.",
    "N:Tiền sửa sang chừng bao nhiêu?", "Z:Với 80 mét vuông, chia ra:\n\n| Khoản | Thấp | Cao |\n|---|---:|---:|\n| Điện, nước, sơn | 45.000.000 đ | 70.000.000 đ |\n| Quầy và bàn ghế | 60.000.000 đ | 110.000.000 đ |\n| Máy pha, máy xay | 85.000.000 đ | 160.000.000 đ |\n| Bảng hiệu | 8.000.000 đ | 20.000.000 đ |\n\nTổng từ **198 tới 360 triệu**. Mua máy cũ còn bảo hành thì bớt được khoảng 40 triệu.",
    "N:Máy pha cũ mua có rủi ro gì không?", "Z:Có ba thứ phải thử tại chỗ: áp suất giữ ở 9 bar trong 30 giây, vòi hơi không rỉ, và xem lòng nồi hơi có cặn trắng dày không. Xin luôn phiếu bảo trì của năm gần nhất.",
    "N:Tuyển mấy người thì đủ?", "Z:Ba người cho hai ca, thêm một người làm cuối tuần. Quỹ lương khoảng 22 triệu một tháng.",
    "N:Ai quản quán đó khi tôi ở đây?", "Z:Nên có một ca trưởng đã làm ở tiệm hiện tại ít nhất sáu tháng. Khoa hợp nhất: đã quen công thức và từng nhận hàng, đối chiếu tiền cuối ngày.",
    "N:Khoa thì được, nhưng lên đó phải lo chỗ ở.", "Z:Phòng trọ gần Hồ Tùng Mậu khoảng 2,5 tới 3 triệu một tháng. Nếu tiệm trả một nửa thì mỗi năm thêm chừng 17 triệu.",
    "N:Tính giúp số ly phải bán để hoà vốn mỗi ngày.", "Z:Mỗi ly lãi gộp khoảng 21.000 đ. Chi cố định một tháng là 74 triệu: thuê 26, lương 22, điện nước 9, trả góp máy 12, khác 5.\n\n```\n74.000.000 / 21.000 / 30 = 117,5\n```\n\nCần bán **118 ly một ngày** là hoà vốn.",
    "N:Có rủi ro nào tôi chưa nghĩ tới?", "Z:Bốn điều hay bị quên:\n\n1. Mùa mưa từ tháng 5 tới tháng 10, khách ngồi ngoài gần như không có.\n2. Hạt rang ở độ cao khác thì phải chỉnh lại độ xay.\n3. Hợp đồng thuê dưới ba năm thì chưa kịp lấy lại tiền sửa sang.\n4. Anh chị đi lại mỗi tuần, tốn cả sức lẫn khoảng 3 triệu một tháng.",
    "N:Tóm lại nên làm không?", "Z:Nên làm nếu đủ ba điều: có sẵn **400 triệu** không phải vay, thuê được ít nhất ba năm, và Khoa đồng ý lên quản. Thiếu một điều thì đợi thêm, tiệm hiện tại vẫn còn chỗ để bán thêm buổi chiều.",
]

CUOC = [
    {"ten": "Kế hoạch mở quán thứ hai ở Đà Lạt", "gio": 3, "ghim": True, "du_an": "Quán thứ hai ở Đà Lạt", "tin": _DAI},
    {"ten": "Soát hợp đồng thuê nhà bà Hạnh, điều khoản tăng giá và lấy lại mặt bằng trước hạn", "gio": 21, "du_an": "Quán thứ hai ở Đà Lạt", "tin": ["N:Hợp đồng thuê có chỗ nào bất lợi không?", "Z:Có hai chỗ. Giá thuê tăng 10% mỗi năm mà không cần báo trước, và tiền cọc không nói rõ ngày trả lại."]},
    {"ten": "Thiệp cảm ơn khách quen", "gio": 30, "du_an": "Tết", "tin": ["N:Viết câu ghi thiệp, dưới 20 chữ", "Z@Viết bài:Cảm ơn anh chị đã ghé Mây suốt một năm. Tết ấm, và hẹn gặp lại bên ly cà phê đầu xuân."]},
    {"ten": "Bảng giá Tết", "gio": 0.4, "moi": True, "ghim": True, "tin": ["N:Làm bảng giá Tết, mỗi món cộng thêm 5.000 đ", "Z:Bảng giá Tết đã soạn xong, còn đợi anh chị đồng ý rồi mới ghi vào tệp.\n\n| Món | Giá thường | Giá Tết |\n|---|---:|---:|\n| Cà phê sữa đá | 29.000 đ | 34.000 đ |\n| Bạc xỉu | 32.000 đ | 37.000 đ |\n| Muối Mây | 39.000 đ | 44.000 đ |\n| Trà đào cam sả | 45.000 đ | 50.000 đ |"]},
    {"ten": "Doanh thu tuần này", "gio": 1.5, "moi": True, "tin": ["N:Tuần này bán được bao nhiêu?", "Z:Tuần này được **48.735.000 đ**, tăng 6,2% so với tuần trước. Thứ Bảy cao nhất, 9.120.000 đ. Buổi chiều các ngày trong tuần còn thấp.", "N:Chiều thấp vì sao?", "Z:Từ 14 tới 17 giờ chỉ bán được 21% số ly, trong khi giờ này thuê hai người. Có thể thử combo trà và bánh 59.000 đ trong hai tuần rồi so lại."]},
    {"ten": "Công thức Muối Mây", "gio": 6, "tin": ["N:Muối Mây pha thế nào nhỉ?", "Z:Cho một ly:\n\n1. 25 ml cà phê phin đậm, 20 ml sữa đặc, đá đầy ly.\n2. Đánh 40 ml kem béo với 1 gam muối tới khi vừa sánh.\n3. Rót kem lên mặt, rắc chút ca cao.\n\nGiá vốn 11.400 đ, bán 39.000 đ."]},
    {"ten": "Mã giảm giá trong Excel", "gio": 9, "tin": ["N:Viết công thức Excel: hoá đơn trên 200 nghìn giảm 10%, trên 500 nghìn giảm 15%", "Z:Hoá đơn ở ô B2 thì dùng:\n\n```excel\n=B2*(1-IF(B2>500000;15%;IF(B2>200000;10%;0)))\n```\n\nMáy để kiểu tiếng Anh thì thay dấu chấm phẩy bằng dấu phẩy."]},
    {"ten": "Trả lời đánh giá một sao", "gio": 23, "cg": "Viết bài", "tin": ["N:Khách chê đợi 25 phút, viết câu trả lời giúp", "Z@Viết bài:Dạ Mây xin lỗi anh vì đã để anh đợi lâu hôm đó. Chiều thứ Bảy tiệm thiếu một người đứng quầy, và đó là lỗi của tiệm. Lần tới anh ghé, cho Mây mời anh một ly ạ."]},
    {"ten": "Xếp ca khi Vy nghỉ", "gio": 26, "cg": "Nhân sự", "tin": ["N:Vy nghỉ thứ Năm và thứ Bảy, ai thay?", "Z@Nhân sự:Thứ Năm Khoa nhận ca chiều, thứ Bảy Nhi làm cả ngày. Tuần đó Khoa làm 44 giờ, chưa quá mức."]},
    {"ten": "Mấy giờ tiệm mở cửa mùng 2", "gio": 28, "tin": ["N:mùng 2 mình mở mấy giờ ta", "Z:Năm ngoái mở 8 giờ. Năm nay chưa thấy ghi, anh chị muốn giữ như cũ không?"]},
    {"ten": "Đổi nhà cung cấp sữa", "gio": 33, "tin": ["N:So sữa Bảo Lộc với chỗ mới giúp tôi", "Z:Chỗ mới rẻ hơn 1.500 đ một lít nhưng giao hai ngày một lần, còn Bảo Lộc giao mỗi sáng. Tiệm dùng 18 lít một ngày nên tiết kiệm được khoảng 810.000 đ một tháng, đổi lại phải có thêm một tủ mát."]},
    {"ten": "Đọc hoá đơn điện", "gio": 47, "hong": "Mất kết nối với Claude giữa chừng. Kiểm tra mạng rồi bấm Thử lại.", "tin": ["N:Hoá đơn điện tháng này sao cao vậy?", "Z:Đang mở hoá đơn tháng 12"]},
    {"ten": "Tính lương tháng 12", "gio": 50, "cg": "Kế toán Mây", "tin": ["N:Lương Khoa tháng này bao nhiêu?", "Z@Kế toán Mây:Khoa làm 168 giờ, 27.000 đ một giờ, thưởng 500.000 đ. Thực nhận **5.036.000 đ**."]},
    {"ten": "Bài đăng cuối tuần", "gio": 55, "tin": ["N:Viết bài đăng cho cuối tuần, có nhắc góc đọc sách", "Z:**Bản 1**\nMưa thì ghé Mây. Góc đọc sách vừa thêm hai kệ, đèn vàng, ghế êm, và một ly Muối Mây để cả buổi chiều.\n\n**Bản 2**\nCó người đến Mây chỉ để đọc nốt chương cuối. Cuối tuần này góc sách có thêm 40 cuốn mới."]},
    {"ten": "Ý tưởng tên món", "gio": 71, "tin": ["N:tên cho món latte khoai lang tím", "Z:Tím Mây, Chiều Tím, Khoai Khói. Hợp nhất với tiệm là Tím Mây."]},
    {"ten": "Sửa máy xay kêu to", "gio": 76, "tin": ["N:Máy xay kêu to, làm gì trước?", "Z:Tắt máy, tháo phễu, xem có sỏi hay hạt vỡ kẹt giữa hai lưỡi không. Vệ sinh rồi vẫn kêu thì lưỡi đã mòn, thường sau 400 tới 600 kg hạt."]},
    {"ten": "Quy định đổi trả đồ uống khi khách phàn nàn", "gio": 95, "tin": ["N:Khách nói cà phê chua thì đổi không?", "Z:Theo ghi chú Đổi món cho khách: đổi ngay một lần, không hỏi lý do, ghi vào sổ cuối ca."]},
    {"ten": "Đồ thị khách theo giờ", "gio": 120, "tin": ["N:Giờ nào đông nhất?", "Z:Từ 7 tới 9 giờ sáng, chiếm 38% số ly trong ngày. Giờ vắng nhất là 13 tới 15 giờ."]},
    {"ten": "Wifi cho khách", "gio": 144, "tin": ["N:Đặt tên wifi gì cho vui", "Z:May-Hom-Nay-Co-Banh. Ngắn, dễ gõ, và nhắc khách gọi bánh."]},
    {"ten": "Chuẩn bị kiểm tra an toàn thực phẩm", "gio": 190, "tin": ["N:Sắp có đoàn kiểm tra, cần giấy gì?", "Z:Chuẩn bị bốn thứ:\n\n- Giấy đăng ký hộ kinh doanh.\n- Giấy xác nhận tập huấn an toàn thực phẩm của từng người.\n- Giấy khám sức khoẻ còn hạn.\n- Hoá đơn mua nguyên liệu ba tháng gần nhất."]},
    {"ten": "Gửi báo giá tiệc 40 người", "gio": 240, "cat": True, "tin": ["N:Tính giá tiệc trà 40 người", "Z:Gói trà và bánh 85.000 đ một người, tổng 3.400.000 đ. Đã gồm bàn ghế, chưa gồm phí giao."]},
    {"ten": "Chọn máy in hoá đơn", "gio": 330, "cat": True, "tin": ["N:XP-80 hay loại 58mm?", "Z:Chọn khổ 80mm: in được cả tên món dài, giấy cũng dễ mua hơn."]},
    {"ten": "Tập thể dục buổi sáng", "gio": 400, "cat": True, "tin": ["N:Bài tập 10 phút cho người đứng nhiều", "Z:Xoay cổ chân, kiễng gót 20 lần, giãn bắp chân, gập người thả lỏng lưng. Mỗi động tác khoảng hai phút."]},
    {"ten": "abc", "gio": 410, "rac": True, "tin": ["N:abc", "Z:Anh chị cần gì ạ?"]},
    {"ten": "Thử hỏi thời tiết", "gio": 420, "rac": True, "tin": ["N:mai mưa không", "Z:Chưa nối dịch vụ thời tiết nên không chắc."]},
]

VIEC_TOI = [
    {"ten": "Báo doanh thu mỗi sáng", "loi_giao": "Đọc tệp doanh thu tháng này, báo doanh thu hôm qua và so với cùng ngày tuần trước, ba dòng.", "kieu": "lam", "lich": {"kieu": "ngay", "gio": "07:00"}, "cg": "Kế toán Mây", "quyen": "doc",
     "lan": [(54, "Hôm kia bán 212 ly, được 8.119.600 đ, tăng 4% so với cùng ngày tuần trước."), (30, "Hôm qua bán 187 ly, được 7.162.100 đ, giảm 3% so với cùng ngày tuần trước."), (6, "Hôm qua bán 201 ly, được **7.698.300 đ**, tăng 7,5% so với cùng ngày tuần trước. Món chạy nhất là cà phê sữa đá, 84 ly.")]},
    {"ten": "Tổng kết tuần, công nợ nhà cung cấp và những khoản phải trả trong bảy ngày tới", "loi_giao": "Từ tệp công nợ và sổ chi, viết một trang tổng kết tuần, khoản nào sắp tới hạn thì để lên đầu.", "kieu": "lam", "lich": {"kieu": "tuan", "thu": [6], "gio": "20:30"}, "quyen": "doc",
     "lan": [(110, "Tuần này chi 31.480.000 đ. Còn nợ Cà phê Cầu Đất **12.000.000 đ**, hạn trả thứ Tư.\n\n| Nhà cung cấp | Còn nợ | Hạn |\n|---|---:|---|\n| Cà phê Cầu Đất | 12.000.000 đ | thứ Tư |\n| Bao bì Tín Phát | 4.840.000 đ | cuối tháng |")]},
    {"ten": "Nộp thuế khoán", "loi_giao": "Tới hạn nộp thuế khoán của quý, xem lại giấy báo rồi nộp.", "kieu": "nhac", "lich": {"kieu": "thang", "ngay": 28, "gio": "09:00"}},
    {"ten": "Xem tồn kho cà phê hạt", "loi_giao": "Đọc sổ chi, ước lượng số cà phê hạt còn lại. Dưới 5 kg thì báo, còn đủ thì trả lời Không có gì mới.", "kieu": "lam", "lich": {"kieu": "moi", "phut": 720}, "quyen": "doc", "lan": [(12, "Còn khoảng 9 kg, đủ bốn ngày.")]},
    {"ten": "Nhắc lau máy pha", "loi_giao": "Xả nước vòi hơi, thay nước khay.", "kieu": "nhac", "lich": {"kieu": "tuan", "thu": [0, 2, 4], "gio": "21:30"}},
    {"ten": "Soạn bài đăng Muối Mây trở lại", "loi_giao": "Viết hai bản nháp bài đăng về Muối Mây, để vào thư mục Tiếp thị.", "kieu": "lam", "lich": {"kieu": "mot_lan", "sau_phut": 2900}, "cg": "Viết bài"},
    {"ten": "Đếm khách theo giờ", "loi_giao": "Tổng hợp số khách theo giờ từ sổ bán hàng.", "kieu": "lam", "lich": {"kieu": "ngay", "gio": "22:15"}, "tat": True, "quyen": "doc"},
]

VIEC_CU = [
    {"ten": "Dọn thư mục Ảnh", "giao": "Xem thư mục Ảnh, liệt kê ảnh mờ hay trùng.", "gio": 2, "ket": "Có một ảnh mờ là Ảnh mờ.jpg, đã đưa vào thùng rác. Không có ảnh trùng."},
    {"ten": "Viết mô tả năm món mới cho thực đơn treo tường, mỗi món một câu dưới 15 chữ", "giao": "Viết mô tả năm món mới, mỗi món dưới 15 chữ.", "gio": 8, "ket": "Đã viết xong năm câu:\n\n- **Muối Mây**: cà phê đậm, kem muối mịn.\n- **Tím Mây**: khoai lang tím, sữa ấm.\n- **Ca cao quế**: ấm, thơm, ít ngọt.\n- **Trà gừng mật ong**: gừng già, mật ong rừng.\n- **Bạc xỉu dừa**: sữa dừa, một chút cà phê."},
    {"ten": "So giá ống hút giấy", "giao": "So giá ba chỗ bán ống hút giấy.", "gio": 25, "ket": "Tín Phát rẻ nhất: 210 đ một ống khi mua từ 5.000 ống, giao tận nơi."},
    {"ten": "Đối chiếu hoá đơn sữa tháng 12", "giao": "Đối chiếu hoá đơn sữa với sổ chi.", "gio": 32, "ket": "Khớp 27 trên 28 ngày. Ngày 14 sổ ghi 18 lít mà hoá đơn là 20 lít, lệch 64.000 đ.", "kiem": {"ket_qua": "con_nghi", "dieu": [{"loai": "model", "chi_tiet": "Chưa thấy hoá đơn ngày 14 trong thư mục Kế toán nên con số 20 lít chưa có bằng chứng."}], "ms": 2100, "model": "haiku"}},
    {"ten": "Đọc hoá đơn điện gửi qua ảnh", "giao": "Đọc hoá đơn điện, so với tháng trước.", "gio": 4, "ket": "Chưa đọc được hoá đơn.", "hong": "Tệp Hoá đơn điện tháng 12.pdf là ảnh chụp mờ, không đọc được chỉ số cũ và mới. Chụp lại rõ hơn rồi bấm Chạy lại."},
    {"ten": "Gom địa chỉ nhà cung cấp", "giao": "Gom tên, địa chỉ, số điện thoại các nhà cung cấp vào một ghi chú.", "gio": 52, "ket": "Đã gom sáu nhà cung cấp vào ghi chú Danh bạ nhà cung cấp."},
    {"ten": "Tính giá vốn Tím Mây", "giao": "Tính giá vốn món latte khoai lang tím.", "gio": 75, "ket": "Giá vốn 13.650 đ một ly. Bán 45.000 đ thì lãi gộp 69,7%."},
]


def _b(loai: str, ten: str, giao: str = "", can: str = "", cg: str = "") -> dict:
    return {"loai": loai, "ten": ten, "giao": giao, "can_co": can, "chuyen_gia": cg}


QUY_TRINH = [
    {"ten": "Đăng bài lên trang", "mo_ta": "Chủ xem bản nháp trước, rồi mới chuẩn bị bản để đăng.", "buoc": [_b("duyet", "Chủ xem bản nháp", "Đọc bản nháp ở Tiếp thị/Bài đăng nháp.txt. Được thì bấm Nhận, chưa ưng thì ghi chỗ cần sửa."), _b("lam", "Chỉnh câu chữ", "Sửa lỗi chính tả, rút còn dưới 80 chữ.", "Dưới 80 chữ\nKhông lỗi chính tả", "Viết bài"), _b("kiem", "Soát lại giá", can="Giá khớp Bảng giá.csv")]},
    {"ten": "Tổng kết tuần", "mo_ta": "", "buoc": [_b("lam", "Cộng doanh thu", "Cộng doanh thu bảy ngày từ tệp tháng này.", "Có tổng tuần\nCó ngày cao nhất", "Kế toán Mây"), _b("lam", "Viết nhận xét", "Viết ba nhận xét ngắn, mỗi nhận xét một việc nên làm."), _b("kiem", "Kiểm số", can="Tổng khớp tệp doanh thu")],
     "ket": ["Bảy ngày được **48.735.000 đ**, 1.276 ly. Cao nhất là thứ Bảy, 9.120.000 đ.", "Chiều trong tuần vắng: thử combo trà và bánh. Muối Mây tăng 22%: đặt thêm kem béo. Thứ Hai thấp nhất: nên bớt một người ca chiều.", "1. ĐẠT: cộng lại bảy dòng trong tệp doanh thu ra đúng 48.735.000 đ."]},
    {"ten": "Nhận người mới, từ lúc đọc đơn xin việc tới hết tuần làm thử đầu tiên", "mo_ta": "Dùng cho cả pha chế lẫn phục vụ.", "buoc": [_b("lam", "Đọc đơn", "Tóm tắt đơn, chỉ ra kinh nghiệm liên quan.", cg="Nhân sự"), _b("duyet", "Chọn người hẹn gặp"), _b("lam", "Soạn câu hỏi", "Soạn tám câu hỏi theo vị trí.", "Đủ tám câu", "Nhân sự"), _b("lam", "Lập lịch tuần đầu", "Lập lịch học việc bảy ngày."), _b("duyet", "Chủ chốt lịch")]},
    {"ten": "Món mới", "mo_ta": "Từ ý tưởng tới thực đơn.", "buoc": [_b("lam", "Công thức và giá vốn", "Viết công thức theo gam, tính giá vốn.", "Có giá vốn từng nguyên liệu", "Pha chế trưởng kiêm người nghĩ món mới theo mùa"), _b("duyet", "Nếm thử"), _b("lam", "Viết mô tả món", "Một câu dưới 15 chữ.", cg="Viết bài")]},
    {"ten": "Trả công nợ", "mo_ta": "", "buoc": [_b("lam", "Liệt kê khoản tới hạn", "Từ tệp công nợ, liệt kê khoản phải trả trong bảy ngày.", "Có tên, số tiền, ngày", "Kế toán Mây"), _b("duyet", "Chủ duyệt danh sách")]},
]

SU_KIEN = [
    {"ten": "Đơn mới từ phần mềm bán hàng", "lam": "bao", "tin": [{"ma_don": "MB-1042", "khach": {"ten": "Chị Hoà"}, "tong_tien": 186_000, "mon": "2 Muối Mây, 2 Bạc xỉu"}, {"ma_don": "MB-1043", "khach": {"ten": "Anh Dũng"}, "tong_tien": 1_250_000, "mon": "25 cà phê sữa đá, giao văn phòng tầng 6"}]},
    {"ten": "Có đánh giá mới trên bản đồ, dưới ba sao thì soạn sẵn câu trả lời", "lam": "viec", "dich": {"giao": "Đọc đánh giá vừa tới, soạn một câu trả lời lịch sự dưới 60 chữ để anh chị xem."}, "loc": [{"o": ["sao"], "phep": "nho_hon", "gia": "3"}]},
    {"ten": "Camera báo cửa sau mở", "lam": "bao", "tat": True, "tin": [{"cua": "Cửa sau", "luc": "23:41"}]},
]

CUA_TOI = [
    {"loai": "viec", "ten": "Gọi thợ điện xem ổ cắm góc đọc sách", "tre": 2, "gio": "09:00", "sao": True},
    {"loai": "viec", "ten": "Trả sách mượn của chị Lan", "tre": 6},
    {"loai": "viec", "ten": "Đi ngân hàng đổi tiền lẻ", "sau": 0},
    {"loai": "viec", "ten": "Mua quà sinh nhật Nhi", "sau": 3, "gio": "17:00", "ghi_chu": "Thích đồ gốm, không thích đồ quá to. Năm ngoái đã tặng bộ ấm trà.", "sao": True, "nhac_truoc": 0},
    {"loai": "viec", "ten": "Chuẩn bị hồ sơ xin giấy an toàn thực phẩm cho quán, gồm giấy khám sức khoẻ của bốn người và hoá đơn nguyên liệu ba tháng gần nhất", "sau": 9, "buoc": [{"ten": "Giấy khám sức khoẻ", "xong": True}, {"ten": "Hoá đơn ba tháng", "xong": True}, {"ten": "Ảnh khu pha chế", "xong": False}, {"ten": "Đơn xin", "xong": False}]},
    {"loai": "viec", "ten": "Đóng tiền học cho bé", "lap": {"kieu": "thang", "ngay": 5, "gio": "08:00"}},
    {"loai": "viec", "ten": "Tìm chỗ in áo cho nhân viên"},
    {"loai": "viec", "ten": "Đọc lại hợp đồng thuê nhà", "xong": True},
    {"loai": "viec", "ten": "Thay bóng đèn bảng hiệu", "xong": True},
    {"loai": "hen", "ten": "Khám răng", "sau": 1, "gio": "10:30", "nhac_truoc": 60},
    {"loai": "hen", "ten": "Gặp bà Hạnh bàn gia hạn thuê nhà, mang theo hợp đồng cũ và hai phương án giá", "sau": 2, "gio": "15:00", "ghi_chu": "Quán của bà ở số 12 đường Phan Bội Châu, lầu 2."},
    {"loai": "hen", "ten": "Họp phụ huynh", "sau": 5, "gio": "18:30"},
    {"loai": "hen", "ten": "Nếm thử hạt mới ở Cầu Đất", "sau": 12, "gio": "08:00"},
    {"loai": "thoi_quen", "ten": "Đi bộ 30 phút", "nghi": 4, "ngay": [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 16, 17, 18]},
    {"loai": "thoi_quen", "ten": "Đọc sách", "ngay": [1, 2, 3, 7, 8, 9]},
    {"loai": "thoi_quen", "ten": "Tập lưng theo bài của bác sĩ", "thu": [0, 2, 4], "ngay": [2, 4, 7, 9, 11, 14]},
]

TRI_NHO = [
    {"loai": "ban_than", "chu": "Anh Tâm dậy lúc 5 giờ 30, ra tiệm trước 6 giờ 15."},
    {"loai": "ban_than", "chu": "Nhi là em gái, phụ trách ca sáng và đặt hàng."},
    {"loai": "ua_thich", "chu": "Thích câu trả lời ngắn, số đưa lên đầu."},
    {"loai": "ua_thich", "chu": "Tiền viết đủ số, có dấu chấm ngăn cách, không viết tắt thành k hay tr."},
    {"loai": "ua_thich", "chu": "Bài đăng không dùng quá một biểu tượng cảm xúc, không gọi khách là bạn, và luôn kể một chi tiết có thật của tiệm thay vì khen chung chung."},
    {"loai": "kinh_doanh", "chu": "Tiệm mở 6 giờ 30 tới 22 giờ, Chủ nhật đóng lúc 21 giờ."},
    {"loai": "kinh_doanh", "chu": "Mỗi ngày bán trung bình 190 ly, cuối tuần khoảng 260 ly."},
    {"loai": "kinh_doanh", "chu": "Giao hàng miễn phí trong 2 km với đơn từ 150.000 đ, xa hơn thu 20.000 đ."},
    {"loai": "quyet_dinh", "chu": "Không tăng giá cà phê sữa đá trước tháng 3, vì khách quen chủ yếu gọi món này."},
    {"loai": "quyet_dinh", "chu": "Bỏ ống hút nhựa từ ngày 01/11, chỉ dùng ống hút giấy."},
    {"loai": "nguoi", "ten": "Khoa", "goi_khac": ["Khoa râu"], "chu": "Pha chế, làm từ tháng 3, có thể lên làm ca trưởng."},
    {"loai": "cua_hang", "ten": "Tiệm cà phê Mây", "chu": "Số 48 đường Nguyễn Văn Trỗi, 14 bàn trong nhà, 5 bàn ngoài hiên."},
    {"loai": "nha_cung_cap", "ten": "Hợp tác xã Cà phê Cầu Đất", "goi_khac": ["Cầu Đất", "bác Ninh"], "chu": "Giao thứ Ba hằng tuần, trả tiền trong 7 ngày."},
    {"loai": "nha_cung_cap", "ten": "Bao bì Tín Phát", "chu": "Ly, nắp, ống hút giấy. Đặt trước ba ngày."},
    {"loai": "san_pham", "ten": "Muối Mây", "goi_khac": ["cà phê muối"], "chu": "Món bán chạy thứ hai, giá 39.000 đ, giá vốn 11.400 đ."},
]

BAI_HOC = [
    {"khi_nao": "Khi báo doanh thu", "dung_la": "Ghi đủ số tới hàng nghìn, có dấu chấm, không làm tròn thành triệu.", "sai_gi": "Viết 7,2 triệu", "cau_hoi": "Hôm qua bán được bao nhiêu?", "gio": 60, "dat": True, "vi_sao": "Số viết đủ 7.245.000 đ."},
    {"khi_nao": "Khi viết bài đăng", "dung_la": "Không mở đầu bằng câu hỏi, không quá một dấu chấm than.", "sai_gi": "Mở bài bằng Bạn đã thử chưa?", "cau_hoi": "Viết bài đăng cho Muối Mây", "gio": 130},
    {"khi_nao": "Khi khách hỏi giao hàng", "dung_la": "Hỏi địa chỉ trước rồi mới nói phí. Trong 2 km và đơn từ 150.000 đ thì miễn phí, xa hơn thu 20.000 đ, ngoài 6 km thì không giao mà gợi ý khách tự đặt xe.", "sai_gi": "Nói phí ngay khi chưa biết địa chỉ", "cau_hoi": "Ship bao nhiêu?", "gio": 200, "dat": False, "vi_sao": "Câu trả lời thử vẫn báo phí trước khi hỏi địa chỉ."},
    {"khi_nao": "Khi xếp ca", "dung_la": "Vy không làm ca sáng ngày thứ Tư.", "sai_gi": "Xếp Vy sáng thứ Tư", "cau_hoi": "Xếp lịch ca tuần sau", "gio": 260},
    {"khi_nao": "Khi tính giá vốn", "dung_la": "Cộng cả ly, nắp và ống hút, 1.900 đ một bộ.", "sai_gi": "Quên tiền ly nắp", "cau_hoi": "Giá vốn bạc xỉu?", "gio": 320, "tat": True},
    {"khi_nao": "Khi nói ngày", "dung_la": "Kèm thứ trong tuần.", "sai_gi": "Chỉ ghi ngày", "cau_hoi": "Hẹn thợ hôm nào?", "gio": 400, "tat": True},
]

KY_NANG = [
    {"ten": "Viết bài đăng Facebook", "nhom": "Tiếp thị", "khi_nao": "Khi nhờ viết bài đăng, chú thích ảnh cho trang của tiệm.", "chu": "1. Chọn một chi tiết thật: một món, một góc quán, một câu khách nói.\n2. Mở bằng chi tiết đó, không mở bằng câu hỏi.\n3. Dưới 80 chữ. Cuối bài ghi giờ mở cửa và địa chỉ.\n4. Đưa hai bản khác giọng để chọn."},
    {"ten": "Trả lời đánh giá xấu trên bản đồ và trên trang", "nhom": "Tiếp thị", "khi_nao": "Khi khách để lại đánh giá từ ba sao trở xuống và cần một câu trả lời công khai, lịch sự, nhận lỗi đúng chỗ mà không hứa quá điều tiệm làm được.", "chu": "1. Xin lỗi đúng điều khách nêu.\n2. Nói một lý do ngắn, không đổ lỗi.\n3. Mời khách quay lại hoặc nhắn riêng."},
    {"ten": "Tính giá vốn một ly", "nhom": "Bếp và quầy", "khi_nao": "Khi hỏi giá vốn, lãi gộp hay giá bán gợi ý của một món.", "chu": "1. Lấy định lượng ở Thực đơn/Định lượng.txt.\n2. Cộng 1.900 đ tiền ly, nắp, ống hút.\n3. Giá bán gợi ý bằng giá vốn chia 0,3, làm tròn lên nghìn."},
    {"ten": "Món mới theo mùa", "nhom": "Bếp và quầy", "khi_nao": "Khi nghĩ món mới.", "chu": "Mỗi món: tên, công thức theo gam, giá vốn, giá bán, thời gian pha dưới hai phút.", "tat": True},
    {"ten": "Báo cáo tuần", "nhom": "Sổ sách", "khi_nao": "Khi nhờ tổng kết tuần, so với tuần trước.", "chu": "Dòng đầu là tổng doanh thu và phần trăm so với tuần trước. Sau đó là ba nhận xét, mỗi nhận xét kèm một việc nên làm."},
    {"ten": "Đối chiếu công nợ", "nhom": "Sổ sách", "khi_nao": "Khi cần so sổ chi với hoá đơn của nhà cung cấp.", "chu": "So từng ngày. Lệch thì ghi ngày, số trong sổ, số trên hoá đơn, chênh lệch."},
    {"ten": "Xếp ca", "nhom": "Nhân sự", "khi_nao": "Khi lập lịch ca, có người nghỉ, đổi ca.", "chu": "Không ai quá 6 ngày một tuần. Cuối tuần ca chiều hai người."},
    {"ten": "Thư mời khách đặt tiệc", "nhom": "", "khi_nao": "Khi viết thư mời, báo giá tiệc trà.", "chu": "Ghi rõ số người, giá một người, gồm gì, chưa gồm gì, giữ giá tới ngày nào.", "tat": True},
]

CODE = [
    {"thu_muc": "trang-thuc-don", "ten": "Trang thực đơn của tiệm", "gio": 10, "tep": {"index.html": "<!doctype html>\n<html lang=\"vi\">\n<title>Tiệm cà phê Mây</title>\n<link rel=\"stylesheet\" href=\"kieu.css\">\n<h1>Thực đơn</h1>\n<ul id=\"mon\"></ul>\n<script src=\"mon.js\"></script>\n</html>\n", "kieu.css": "body { font-family: sans-serif; max-width: 40rem; margin: auto; }\n", "mon.js": "const mon = [[\"Muối Mây\", 39000], [\"Bạc xỉu\", 32000]];\nfor (const [ten, gia] of mon) {\n  const o = document.createElement(\"li\");\n  o.textContent = `${ten}: ${gia.toLocaleString(\"vi\")} đ`;\n  document.querySelector(\"#mon\").append(o);\n}\n"},
     "tin": ["N:Làm giúp trang thực đơn, giá đọc từ một danh sách", "Z:Trang đã có ở `index.html`. Danh sách món và giá nằm trong `mon.js`, thêm một dòng là thêm một món:\n\n```js\nconst mon = [[\"Muối Mây\", 39000], [\"Bạc xỉu\", 32000]];\n```\n\nMở thẳng tệp `index.html` bằng trình duyệt là xem được."]},
    {"thu_muc": "tinh-luong", "ten": "Tính lương theo giờ, có phụ cấp ca tối và thưởng cuối năm", "gio": 98, "tep": {"luong.py": "def luong(gio: float, moi_gio: int, thuong: int = 0) -> int:\n    return round(gio * moi_gio) + thuong\n", "test_luong.py": "from luong import luong\n\n\ndef test_luong_khoa():\n    assert luong(168, 27_000, 500_000) == 5_036_000\n"},
     "tin": ["N:Viết hàm tính lương theo giờ", "Z:Hàm nằm ở `luong.py`, kèm một bài kiểm với số của Khoa: 168 giờ, 27.000 đ một giờ, thưởng 500.000 đ ra đúng 5.036.000 đ."]},
]

CAU_THAT = [
    ("Bảng", "Lập bảng so bốn cách pha cà phê: phin, espresso, ủ lạnh, pour over, theo thời gian pha, độ đậm, giá vốn ước chừng một ly và hợp với khách nào. Trả lời ngay trong chat, không tạo tệp."),
    ("Đoạn mã", "Viết một hàm Python tính tiền hoá đơn: nhận danh sách món gồm tên, số lượng, đơn giá, giảm 10% khi tổng trên 200.000 đ. Kèm một ví dụ dùng. Chỉ đưa mã trong chat, không tạo tệp, không chạy."),
    ("Bài dài", "Viết một bài hướng dẫn nhân viên mới trong tuần đầu ở quán cà phê, khoảng 500 chữ, chia mục có tiêu đề. Trả lời ngay trong chat, không tạo tệp."),
    ("Danh sách", "Liệt kê 8 việc cần làm trước khi mở cửa quán buổi sáng, mỗi việc một dòng ngắn. Trả lời ngay trong chat."),
    ("Câu ngắn", "Một cân cà phê rang pha được khoảng bao nhiêu ly phin, mỗi ly 20 gam? Trả lời một câu."),
    ("Tệp Excel", "Đọc tệp Kế toán/Doanh thu tháng 12.xlsx trong thư mục làm việc rồi làm một tệp Excel mới tên Kế toán/Doanh thu theo tuần tháng 12.xlsx, mỗi tuần một dòng: số ly, tiền mặt, chuyển khoản, tổng, và một dòng cộng cuối cùng."),
]

VAN_BAN = {
    "html": "<!doctype html>\n<html lang=\"vi\">\n<meta charset=\"utf-8\">\n<title>Thực đơn Tiệm cà phê Mây</title>\n<style>body{font:18px/1.6 Georgia,serif;max-width:36rem;margin:3rem auto;color:#3b2a20;background:#fbf6ef}h1{text-align:center}li{display:flex;justify-content:space-between;border-bottom:1px dotted #b9a48f;padding:.4rem 0}ul{list-style:none;padding:0}</style>\n<h1>Tiệm cà phê Mây</h1>\n<ul><li><span>Cà phê sữa đá</span><b>29.000 đ</b></li><li><span>Bạc xỉu</span><b>32.000 đ</b></li><li><span>Muối Mây</span><b>39.000 đ</b></li><li><span>Trà đào cam sả</span><b>45.000 đ</b></li><li><span>Latte hạnh nhân</span><b>55.000 đ</b></li></ul>\n<p>Mở cửa 6 giờ 30 tới 22 giờ. Số 48 đường Nguyễn Văn Trỗi.</p>\n</html>\n",
    "svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 120 120\"><circle cx=\"60\" cy=\"60\" r=\"56\" fill=\"#7a543a\"/><path d=\"M34 72a14 14 0 0 1 4-27 20 20 0 0 1 38-4 16 16 0 0 1 8 31z\" fill=\"#fff\"/></svg>\n",
    "dinh_luong": "Cà phê sữa đá: 25 ml cà phê phin, 25 ml sữa đặc, đá đầy ly.\nBạc xỉu: 15 ml cà phê, 30 ml sữa đặc, 60 ml sữa tươi.\nMuối Mây: 25 ml cà phê, 20 ml sữa đặc, 40 ml kem béo, 1 g muối.\nTrà đào cam sả: 120 ml trà đen, 30 ml nước đào, 2 lát cam, 1 cây sả.\n",
    "bai_dang": "Mùa lạnh, Mây nấu ca cao quế.\nCa cao nguyên chất, sữa tươi hâm nóng, một thanh quế để anh chị tự khuấy. 49.000 đ một ly, bán từ 14 giờ mỗi ngày tới hết tháng 2.\n",
    "luat_su": "1. Chủ nhà lấy lại mặt bằng trước hạn thì đền thế nào?\n2. Thuê ba năm có cần công chứng không?\n3. Người góp vốn rút ra giữa chừng thì tính sao?\n",
}

KHACH = [
    {"ten": "Chị Thu Hà", "gio": 0.1, "nhan": ["khách quen"], "ghim": True, "ho_so": {"dien_thoai": "0901000201", "ghi": "Hay gọi bạc xỉu ít đường."}, "tin": ["K:Mây ơi, chiều nay còn bánh su kem không em?", "T:Dạ còn 12 cái chị ạ, chị lấy mấy cái để em giữ?", "K:Giữ chị 6 cái nha, 4 giờ chị ghé"]},
    {"ten": "Anh Quốc Bảo", "gio": 0.8, "nhan": ["văn phòng"], "ho_so": {"dien_thoai": "0901000202", "dia_chi": "Tầng 6, 21 Lê Lợi"}, "tin": ["K:Bên anh cần 25 ly cà phê sữa đá cho buổi họp sáng mai", "B:Dạ 25 ly cà phê sữa đá là 725.000 đ, giao trong 2 km miễn phí ạ. Anh cho em xin địa chỉ và giờ giao nhé.", "K:Tầng 6, 21 Lê Lợi. 9 giờ sáng mai giao giúp anh", "K:À mà có xuất hoá đơn được không em?"],
     "don": [{"mon": [("Cà phê sữa đá", 25, 29_000)], "luc": "9 giờ sáng mai", "toi": "Tầng 6, 21 Lê Lợi", "phi": 0, "sao": "nhap", "ghi": "Xuất hoá đơn công ty"}]},
    {"ten": "Ngọc", "gio": 1.2, "tin": ["K:trà đào nhiu z shop"], "nhap": "Dạ trà đào cam sả cỡ vừa 45.000 đ, cỡ lớn 52.000 đ ạ. Mình uống tại quán hay để em giao ạ?"},
    {"ten": "Công ty Tổ chức Sự kiện và Truyền thông Hoa Nắng Phương Nam", "gio": 2.6, "nhan": ["tiệc", "văn phòng"], "can": "Hỏi giá tiệc 80 người, vượt mức bot được báo", "ho_so": {"dien_thoai": "0901000204", "email": "lienhe@hoanang.vidu.vn"}, "nhap": "Dạ em đã báo quản lý, bên em sẽ gọi lại anh/chị trong sáng nay để tư vấn gói tiệc 80 người ạ.",
     "tin": ["K:Chào tiệm, bên mình đang chuẩn bị một buổi ra mắt sản phẩm khoảng 80 khách vào chiều thứ Sáu tuần sau. Mình cần trà, cà phê, bánh ngọt nhỏ, có người đứng quầy phục vụ trong 3 tiếng, địa điểm ở quận bên cạnh. Tiệm cho mình xin báo giá trọn gói, có mấy mức để chọn càng tốt, và cho biết cần đặt cọc bao nhiêu nhé.", "B:Dạ em nhận được yêu cầu rồi ạ. Tiệc 80 người em xin phép chuyển quản lý báo giá chính xác cho mình.", "K:Ok em, mình cần trước 5 giờ chiều nay"]},
    {"ten": "Bác Sáu", "gio": 3.2, "nhan": ["khách quen"], "tin": ["K:Chủ nhật này quán mở mấy giờ cháu?", "T:Dạ 6 giờ 30 bác ạ, Chủ nhật bên cháu đóng sớm hơn, 9 giờ tối ạ.", "K:Ừ cảm ơn cháu"]},
    {"ten": "Minh Thư", "gio": 5, "ho_so": {"dien_thoai": "0901000206", "dia_chi": "7 Trần Quý Cáp"}, "tin": ["K:Cho em 2 Muối Mây 1 bạc xỉu giao 7 Trần Quý Cáp ạ", "B:Dạ 2 Muối Mây và 1 bạc xỉu là 110.000 đ, phí giao 20.000 đ, tổng 130.000 đ. Mình cho em xin số điện thoại ạ.", "K:0901000206 nha"],
     "don": [{"mon": [("Muối Mây", 2, 39_000), ("Bạc xỉu", 1, 32_000)], "luc": "trước 11 giờ", "toi": "7 Trần Quý Cáp", "phi": 20_000, "sao": "nhap"}]},
    {"ten": "Anh Phúc", "gio": 7, "can": "Khách phàn nàn đồ uống", "tin": ["K:Ly latte sáng nay nguội ngắt, uống không nổi", "B:Dạ em xin lỗi anh. Em báo quản lý liên hệ anh ngay ạ.", "K:Nhanh giúp"]},
    {"ten": "Yến Nhi", "gio": 9, "nhan": ["đặt bàn"], "ho_so": {"dien_thoai": "0901000208"}, "tin": ["K:Đặt giúp em bàn 6 người tối mai 7 giờ, có sinh nhật ạ", "T:Dạ em giữ bàn góc trong cho mình, tối mai 7 giờ, 6 người nha chị."], "don": [{"kieu": "lich", "mon": [("Bàn 6 người", 1, None)], "luc": "7 giờ tối mai", "sao": "nhap", "ghi": "Có sinh nhật"}]},
    {"ten": "Tuấn Anh", "gio": 20, "ho_so": {"dien_thoai": "0901000209", "dia_chi": "105 Hai Bà Trưng"}, "tin": ["K:Lấy anh 10 trà đào cỡ vừa, trưa nay giao", "T:Dạ 10 trà đào là 450.000 đ, miễn phí giao. 11 giờ 30 em giao tới 105 Hai Bà Trưng nha anh.", "K:Ok em"], "don": [{"mon": [("Trà đào cam sả", 10, 45_000)], "luc": "11 giờ 30 hôm nay", "toi": "105 Hai Bà Trưng", "phi": 0, "sao": "chot"}]},
    {"ten": "Chị Diễm", "gio": 22, "nhan": ["khách quen", "ít ngọt"], "ghi": "Dị ứng đậu phộng, nhớ hỏi trước khi gợi ý bánh.", "tin": ["K:Sữa hạnh nhân có đường không em?", "T:Dạ loại không đường chị ạ."]},
    {"ten": "Hải", "gio": 26, "ho_so": {"dien_thoai": "0901000211"}, "tin": ["K:Mai mình qua lấy 3 gói cà phê rang nửa ký", "T:Dạ em để sẵn 3 gói, 480.000 đ anh nhé."], "don": [{"mon": [("Cà phê rang 500 g", 3, 160_000)], "luc": "sáng nay", "sao": "chot"}]},
    {"ten": "Khánh Vân", "gio": 29, "tin": ["K:Quán có chỗ để xe hơi không ạ", "T:Dạ có, bãi bên hông quán, để được 4 xe ạ."]},
    {"ten": "Anh Long", "gio": 34, "nhan": ["văn phòng"], "ho_so": {"dia_chi": "Toà nhà Sao Mai, 9 Pasteur"}, "tin": ["K:Hôm qua 15 ly ngon lắm, thứ Hai cho anh y vậy", "T:Dạ em ghi 15 ly cà phê sữa đá, thứ Hai 8 giờ 30 giao Sao Mai nha anh."], "don": [{"mon": [("Cà phê sữa đá", 15, 29_000)], "luc": "8 giờ 30 thứ Hai", "toi": "Toà nhà Sao Mai, 9 Pasteur", "phi": 0, "sao": "chot"}]},
    {"ten": "Bích Trâm", "gio": 40, "tin": ["K:Có tuyển nhân viên ca tối không ạ?", "T:Dạ có, bạn gửi giúp mình tên, tuổi và giờ rảnh nhé."]},
    {"ten": "Cô Lành", "gio": 49, "ho_so": {"dien_thoai": "0901000215", "dia_chi": "33/4 hẻm 12 Nguyễn Văn Trỗi"}, "tin": ["K:Giao cô 4 ly bạc xỉu như mọi khi", "T:Dạ 128.000 đ, em giao liền cô ơi."], "don": [{"mon": [("Bạc xỉu", 4, 32_000)], "luc": "", "toi": "33/4 hẻm 12 Nguyễn Văn Trỗi", "phi": 0, "sao": "giao"}]},
    {"ten": "Gia Huy", "gio": 53, "tin": ["K:Wifi mật khẩu gì shop", "B:Dạ mật khẩu ghi trên hoá đơn ạ, anh/chị xem giúp em nhé."]},
    {"ten": "Phương Linh", "gio": 58, "ho_so": {"dien_thoai": "0901000217", "dia_chi": "88 Lý Tự Trọng"}, "tin": ["K:Mình đặt 2 latte hạnh nhân, 1 ca cao quế", "T:Dạ tổng 159.000 đ, miễn phí giao ạ."], "don": [{"mon": [("Latte hạnh nhân", 2, 55_000), ("Ca cao quế", 1, 49_000)], "luc": "", "toi": "88 Lý Tự Trọng", "phi": 0, "sao": "giao"}]},
    {"ten": "Nam", "gio": 70, "tin": ["K:đặt 5 ly nha", "T:Dạ mình đặt món gì ạ?", "K:thôi để khi khác"], "don": [{"mon": [("Cà phê sữa đá", 5, 29_000)], "luc": "", "sao": "bo"}]},
    {"ten": "Trường mầm non Hoa Sen", "gio": 77, "nhan": ["tiệc"], "ho_so": {"dien_thoai": "0901000219"}, "tin": ["K:Cảm ơn tiệm buổi trà hôm thứ Tư, các cô rất thích", "T:Dạ tiệm cảm ơn các cô ạ. Hẹn gặp lại mùa hè."], "don": [{"mon": [("Set trà và bánh cho 30 người", 30, 85_000)], "luc": "14 giờ thứ Tư", "toi": "Trường mầm non Hoa Sen, 5 Võ Thị Sáu", "phi": 0, "sao": "giao"}]},
    {"ten": "Quỳnh Như", "gio": 98, "tin": ["K:Muối Mây có uống nóng được không?", "T:Dạ được ạ, bản nóng kem hơi tan hơn một chút."]},
    {"ten": "Đức Thịnh", "gio": 122, "tin": ["K:Có bán hạt rang cho máy pha tại nhà không?", "T:Dạ có, gói nửa ký 160.000 đ, em xay theo máy của mình ạ."]},
    {"ten": "Hồng Nhung", "gio": 150, "nhan": ["đặt bàn"], "tin": ["K:Hôm nay nhóm mình 8 người, 3 giờ chiều nha", "T:Dạ em ghép hai bàn cạnh cửa sổ ạ."], "don": [{"kieu": "lich", "mon": [], "luc": "3 giờ chiều", "sao": "giao"}]},
    {"ten": "Mr. Peter", "gio": 175, "nhan": ["khách nước ngoài"], "tin": ["K:Hi, do you have oat milk?", "T:Hi, yes, we do. Oat milk is 10,000 VND extra per cup."]},
    {"ten": "Thảo", "gio": 230, "tin": ["K:👍", "T:Dạ cảm ơn chị ạ."]},
    {"ten": "Anh Vinh giao đá", "gio": 300, "nhan": ["nhà cung cấp"], "tin": ["K:Mai anh giao trễ 30 phút nha", "T:Dạ được anh."]},
]

_CT, _QD, _NCC, _BH = "Công thức", "Quy định", "Nhà cung cấp", "Bán hàng"
WIKI = [
    (_CT, "Cà phê sữa đá", "25 ml cà phê phin đậm, 25 ml sữa đặc, đá đầy ly. Khuấy sữa với cà phê nóng trước rồi mới cho đá.\n\n- Giá vốn: 8.900 đ\n- Giá bán: 29.000 đ", ["Pha phin chuẩn", "Bảng định lượng"]),
    (_CT, "Bạc xỉu", "15 ml cà phê, 30 ml sữa đặc, 60 ml sữa tươi. Khách hay xin ít đường: bớt sữa đặc còn 20 ml.", ["Pha phin chuẩn", "Bảng định lượng", "Sữa Bảo Lộc"]),
    (_CT, "Muối Mây", "Món riêng của tiệm.\n\n1. Pha 25 ml cà phê phin, trộn 20 ml sữa đặc.\n2. Đánh 40 ml kem béo với 1 g muối tới khi sánh như sữa chua.\n3. Rót kem lên mặt, rắc ca cao.\n\n> Kem đánh quá tay sẽ tách nước. Dừng ngay khi que đánh để lại vệt.", ["Pha phin chuẩn", "Bảng định lượng", "Món bán chạy"]),
    (_CT, "Trà đào cam sả", "120 ml trà đen ủ 6 phút, 30 ml nước đào, 2 lát cam, 1 cây sả đập dập.", ["Ủ trà", "Bảng định lượng"]),
    (_CT, "Latte hạnh nhân", "Một shot espresso 30 ml, 180 ml sữa hạnh nhân hâm 60 độ.", ["Bảng định lượng", "Dị ứng và ăn chay"]),
    (_CT, "Ca cao quế", "20 g ca cao, 180 ml sữa tươi, một thanh quế.", ["Thực đơn theo mùa", "Sữa Bảo Lộc"]),
    (_CT, "Trà gừng mật ong", "10 g gừng già, 25 ml mật ong, 200 ml nước 85 độ. Không cho mật ong vào nước sôi.", ["Thực đơn theo mùa", "Ủ trà"]),
    (_CT, "Pha phin chuẩn", "## Tỉ lệ\n\n20 g bột cho 45 ml nước cốt.\n\n## Các bước\n\n1. Tráng phin bằng nước sôi.\n2. Ủ 30 ml nước 95 độ trong 40 giây.\n3. Rót thêm 60 ml, đợi 5 phút.\n\nNhỏ giọt nhanh hơn 3 phút là bột thô quá, chậm hơn 7 phút là mịn quá.", ["Chỉnh máy xay", "Cà phê Cầu Đất"]),
    (_CT, "Ủ trà", "Trà đen 6 phút ở 95 độ, trà lài 4 phút ở 80 độ. Ủ quá giờ thì chát.", ["Trà đào cam sả"]),
    (_CT, "Bảng định lượng", "| Món | Cà phê | Sữa đặc | Khác |\n|---|---:|---:|---|\n| Cà phê sữa đá | 25 ml | 25 ml | |\n| Bạc xỉu | 15 ml | 30 ml | 60 ml sữa tươi |\n| Muối Mây | 25 ml | 20 ml | 40 ml kem béo, 1 g muối |", ["Tính giá vốn"]),
    (_QD, "Mở cửa buổi sáng", "Bật máy pha trước 6 giờ, đợi 25 phút cho nóng đều. Đếm tiền lẻ, ghi vào sổ đầu ca.", ["Vệ sinh máy pha", "Giao ca", "Đóng cửa"]),
    (_QD, "Đóng cửa", "Tắt máy pha, khoá van nước, chụp ảnh tủ tiền gửi vào nhóm.", ["Giao ca", "Vệ sinh máy pha"]),
    (_QD, "Giao ca", "Hai người cùng đếm tiền, cùng ký. Lệch trên 50.000 đ thì gọi anh Tâm ngay.", ["Đóng cửa", "Nội quy nhân viên"]),
    (_QD, "Nội quy nhân viên", "Có mặt trước ca 10 phút. Nghỉ thì báo trước một ngày. Không dùng điện thoại ở quầy.", ["Xếp ca", "Đồng phục"]),
    (_QD, "Xếp ca", "Không ai làm quá 6 ngày một tuần. Cuối tuần ca chiều luôn có hai người.", ["Nội quy nhân viên", "Giờ đông khách"]),
    (_QD, "Đổi món cho khách", "Khách chê thì đổi ngay một lần, không hỏi lý do. Ghi vào sổ cuối ca món nào, vì sao.", ["Xử lý khách phàn nàn"]),
    (_QD, "Vệ sinh máy pha", "Xả vòi hơi sau mỗi lần đánh sữa. Cuối ngày chạy bột rửa, cuối tuần tháo lưới lọc ngâm 30 phút.", ["Chỉnh máy xay"]),
    (_QD, "Chỉnh máy xay", "Trời ẩm thì xay thô hơn nửa nấc. Đổi hạt mới phải pha thử ba ly.", ["Pha phin chuẩn"]),
    (_QD, "Đồng phục", "Áo nâu, tạp dề có tên. Giặt mỗi ngày.", []),
    (_QD, "An toàn thực phẩm và những giấy tờ phải có sẵn khi đoàn kiểm tra ghé tiệm", "Giấy khám sức khoẻ còn hạn, giấy tập huấn, hoá đơn nguyên liệu ba tháng. Tất cả để trong bìa xanh ở ngăn kéo dưới quầy.", ["Hạn dùng nguyên liệu", "Danh bạ nhà cung cấp"]),
    (_NCC, "Danh bạ nhà cung cấp", "| Tên | Hàng | Lịch giao |\n|---|---|---|\n| Cầu Đất | Hạt rang | Thứ Ba |\n| Bảo Lộc | Sữa tươi | Mỗi sáng |\n| Tín Phát | Bao bì | Đặt trước 3 ngày |", ["Cà phê Cầu Đất", "Sữa Bảo Lộc", "Bao bì Tín Phát", "Đá viên", "Bánh Lò Nhỏ"]),
    (_NCC, "Cà phê Cầu Đất", "Bác Ninh phụ trách. Giao thứ Ba, trả tiền trong 7 ngày. Rang vừa, độ ẩm dưới 12%.", ["Chọn hạt cà phê", "Danh bạ nhà cung cấp"]),
    (_NCC, "Sữa Bảo Lộc", "18 lít mỗi ngày, giao trước 6 giờ. Hạn dùng 5 ngày trong tủ mát.", ["Hạn dùng nguyên liệu", "Danh bạ nhà cung cấp"]),
    (_NCC, "Bao bì Tín Phát", "Ly 360 ml và 500 ml, nắp, ống hút giấy 210 đ một ống khi mua từ 5.000 ống.", ["Danh bạ nhà cung cấp", "Tính giá vốn"]),
    (_NCC, "Đá viên", "Anh Vinh, 40 kg mỗi ngày, cuối tuần 70 kg.", ["Danh bạ nhà cung cấp"]),
    (_NCC, "Bánh Lò Nhỏ", "Bánh su kem, bánh chuối. Đặt trước 8 giờ tối hôm trước.", ["Danh bạ nhà cung cấp", "Dị ứng và ăn chay"]),
    (_NCC, "Chọn hạt cà phê", "Ngửi trước, nhìn sau. Hạt bóng dầu nhiều là rang quá. Hỏi ngày rang, chỉ lấy trong vòng 14 ngày.", ["Cà phê Cầu Đất", "Pha phin chuẩn"]),
    (_NCC, "Hạn dùng nguyên liệu", "Sữa tươi mở nắp 2 ngày, kem béo 3 ngày, nước đào 7 ngày. Dán nhãn ngày mở lên từng hộp.", ["Sữa Bảo Lộc"]),
    (_NCC, "Sửa máy", "Anh Lực sửa máy pha và máy xay, tới trong ngày.", ["Vệ sinh máy pha", "Chỉnh máy xay"]),
    (_NCC, "Trả công nợ", "Thứ Sáu hằng tuần. Đối chiếu hoá đơn trước khi chuyển tiền.", ["Danh bạ nhà cung cấp", "Sổ thu chi"]),
    (_BH, "Món bán chạy", "Cà phê sữa đá 38%, Muối Mây 21%, bạc xỉu 14%, trà đào 12%.", ["Cà phê sữa đá", "Muối Mây", "Bạc xỉu", "Trà đào cam sả"]),
    (_BH, "Tính giá vốn", "Cộng nguyên liệu rồi cộng 1.900 đ tiền ly, nắp, ống hút. Giá bán gợi ý bằng giá vốn chia 0,3, làm tròn lên nghìn.", ["Bảng định lượng", "Món bán chạy"]),
    (_BH, "Giờ đông khách", "7 tới 9 giờ sáng chiếm 38% số ly. Chiều 13 tới 15 giờ vắng nhất.", ["Xếp ca", "Bán thêm buổi chiều"]),
    (_BH, "Bán thêm buổi chiều", "## Đã thử\n\n- Giảm 10% từ 14 tới 16 giờ: thêm 9 ly một ngày, lãi không đổi.\n- Tặng bánh nhỏ khi mua hai ly: thêm 17 ly.\n\n## Sắp thử\n\nCombo trà và bánh 59.000 đ trong hai tuần.", ["Giờ đông khách", "Bánh Lò Nhỏ", "Tính giá vốn"]),
    (_BH, "Xử lý khách phàn nàn", "Nghe hết, xin lỗi đúng điều khách nêu, đổi món, mời lại lần sau. Không giải thích dài.", ["Đổi món cho khách", "Trả lời đánh giá"]),
    (_BH, "Trả lời đánh giá", "Trả lời trong ngày. Dưới 60 chữ. Không tranh luận công khai.", ["Xử lý khách phàn nàn"]),
    (_BH, "Giao hàng", "Miễn phí trong 2 km với đơn từ 150.000 đ. Xa hơn thu 20.000 đ. Ngoài 6 km không giao.", ["Tiệc và đơn lớn"]),
    (_BH, "Tiệc và đơn lớn", "Từ 30 người thì báo giá theo gói 85.000 đ một người. Đặt cọc 30%, giữ giá 10 ngày.", ["Giao hàng", "Bánh Lò Nhỏ"]),
    (_BH, "Thực đơn theo mùa", "Mùa lạnh: ca cao quế, trà gừng. Mùa nóng: trà vải, cà phê dừa.", ["Ca cao quế", "Trà gừng mật ong", "Món bán chạy"]),
    (_BH, "Dị ứng và ăn chay", "Sữa hạnh nhân và bánh chuối có hạt. Hỏi trước khi gợi ý. Món thuần chay: trà đào, trà gừng.", ["Latte hạnh nhân", "Trà đào cam sả"]),
    (_BH, "Sổ thu chi", "Ghi ngay lúc chi, kèm người chi. Cuối ngày chụp ảnh sổ.", ["Trả công nợ", "Giao ca"]),
]
