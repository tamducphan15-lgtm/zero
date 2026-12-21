---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.11: Đăng nhập và hai lớp

Phần 1, lát 11 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trích thêm câu 202.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 220, 221, vì câu 193, 198 đã được hai câu này làm chặt tạm.

**Đổi ngày 20/12/2026** (bản sửa thiết kế số 6, `sua-thiet-ke-6-chi-tiet.md`): thêm bước 6, 7, 8 theo code sau các phiên nối 1.9f, 1.9g và bốn lượt kiểm an toàn: mở phiên bằng lối đăng nhập do lối khởi động của lát 1.10 trao, không phải bằng hàm của Sổ người; mọi thứ tầng này cất hay đọc đi qua các hàm hẹp của lối đăng nhập, do phiên nối 1.9i viết TRƯỚC lát này (phiếu 1.9 bước 17); khối tệp thêm ba thư mục được đọc.

**Đổi ngày 21/12/2026** (đường chạy nhanh, câu 262 tới 285; điều phối ghi):
- Câu 272 THAY bước 2: hai lớp là TUỲ CHỌN như Javis, với mọi người kể cả anh và Quản lý; ai bật thì đăng nhập hỏi mã, ai chưa bật thì vào thẳng. Không có trang ép bật. Tắt hai lớp được (cần mật khẩu).
- Câu 259: ô "giữ tôi đăng nhập". Không tick: phiên tối đa 24 giờ, không dùng 4 giờ thì hết. Tick: không dùng 30 ngày thì hết, trần 90 ngày.
- Lát chia ba phiên, mỗi lúc một phiên: 1.11a (lõi đăng nhập ở `loi\nguoi\dang_nhap\`: tạo Chủ lần đầu, mật khẩu, phiên theo câu 259, khoá tạm, tìm người theo tên đăng nhập không phân hoa thường và bỏ khoảng trắng đầu cuối, cấp lại mật khẩu, link cấp lại chết khi mật khẩu đổi; kèm các hàm công khai còn thiếu ở Sổ người); 1.11b (hai lớp tuỳ chọn, mã dự phòng, tắt hai lớp); 1.11c (đường ở `may_chu\duong\tai_khoan\`, nối vào khung và cửa vào của lát 1.10, đổi nhãn tạm sang nhãn thật, bàn giao gộp, `lat 1.11` xanh).
- Bài của hai phiên đầu mang NHÃN TẠM như lát 1.10 đã làm; phiên cuối đổi sang nhãn thật. Thứ thuần siết an toàn mà tốn công thì không làm, thành dòng hoãn (`cau_cho_phep` 262); dòng hoãn ghi ở một lần ghi git RIÊNG chỉ có `dung\hoan.tsv`, lời ghi bắt đầu `Hoan: `.

## 1. Mục tiêu

Câu 61: "Anh và Quản lý bắt buộc xác thực hai lớp. Lệnh máy chỉ mở khi vào từ chính máy anh". Lát này lo phần: đăng nhập và hai lớp.

## 2. Kết quả phải có

- Tạo tài khoản anh lần đầu, chỉ qua cổng tại máy và có chìa tại máy.
- Đăng nhập, hai lớp, mã dự phòng, khoá tạm, cấp lại mật khẩu.
- Phiên đăng nhập gắn một người.

## 3. Làm cụ thể

1. Mật khẩu băm bằng `hashlib.scrypt`, muối riêng từng người. Phiên lưu vân tay của mã, không lưu mã.
2. Hai lớp bắt buộc với anh và Quản lý: chưa bật thì chỉ vào được trang bật.
3. Sai 5 lần trong 15 phút: khoá 15 phút theo người và theo địa chỉ. Câu báo giống nhau dù người đó có tồn tại hay không.
4. Anh quên mật khẩu: lệnh cứu chạy tại máy. Người khác quên: anh bấm cấp lại, đường dẫn dùng một lần, hết hạn sau 24 giờ.
5. Mã hai lớp mỗi bước chỉ dùng một lần.
6. Mở phiên (bản sửa thiết kế số 6). Tầng đăng nhập nhận ĐÚNG đối tượng lối đăng nhập mà `mo_so_nguoi` đã trả cho lối khởi động của lát 1.10: nhận từ lối khởi động, lúc dựng tầng hoặc ngay sau khi Chủ đầu tiên được dựng; không lấy từ biến của tầng khác, không bọc, không chép (bản chép không mở được phiên). SAU khi đã biết chắc là ai (mật khẩu đúng, và hai lớp đúng với anh và Quản lý) mới gọi `dang_nhap.mo_phien(ma_nguoi, dau_hieu, thiet_bi, luc)`, trả mã phiên; từ đó mỗi lượt cửa vào gọi `so.nhan_dien("web", dau_hieu, luc)`. Đường dẫn cấp lại chỉ cho đặt mật khẩu mới; sau đó đăng nhập như thường, hai lớp vẫn đòi với anh và Quản lý (câu 61). Hàm `mo_phien` không xác thực gì và không nhận ngữ cảnh: mọi đường tới nó trong `loi\nguoi\dang_nhap\` phải đi qua phép xác thực. Bài: sai mật khẩu, thiếu hay sai mã hai lớp, mã đã dùng, đang bị khoá tạm, hay chỉ có đường dẫn cấp lại thì sổ không thêm dòng `phien` nào; lỗi `ChuaMoNgan` và `TuChoi` của `mo_phien` trả ra ngoài bằng cùng một câu như sai mật khẩu. Mỗi lần đăng nhập, được hay hỏng, có một dòng vết loại dang_nhap (câu 242), ghi bằng hàm hẹp của lối đăng nhập. Không gọi hàm ghi thẳng sổ của Sổ người (bài quét của lát 1.9 đỏ). `dung_chu_dau_tien` chỉ được gọi dưới `loi\may_chu\`: màn tạo tài khoản anh lần đầu gọi hàm dựng Chủ của lối khởi động, không tự gọi.
7. Phiên và ngữ cảnh (bản sửa thiết kế số 6). Phiên web có hạn và thu hồi được; khoá một người thì mọi phiên của người đó bị thu hồi cùng lúc. Hạn, chạm, thu hồi phiên là hàm hẹp của lối đăng nhập và của Sổ người, do phiên nối 1.9i viết trước; lát này không tự sửa `loi\nguoi\so.py`. Tầng đăng nhập không giữ `NguCanhNguoi` nào qua lượt và không tự dựng ngữ cảnh: chỉ Sổ người đóng dấu. Hàm công khai mới nhận `NguCanhNguoi` thì ghi kiểu ở tham số và gọi `kiem_dau(nguoi, goc)` có đưa gốc. Hai lớp áp cả trên kho thử. Thân yêu cầu đăng nhập, mật khẩu, mã hai lớp, mã dự phòng, mã phiên thô không bao giờ vào nhật ký, vết hay lời lỗi; có bài soi nhật ký sau một lần đăng nhập sai và một lần lỗi giữa chừng. Bài: người vừa bị khoá thì lượt kế bị từ chối dù trình duyệt còn giữ mã phiên; bài quét của lát 1.10 (chỉ tệp cửa vào gọi `nhan_dien`, cửa vào không giữ ngữ cảnh qua lượt) vẫn xanh khi có thư mục này.
8. Nơi cất và đường tới nơi cất (bản sửa thiết kế số 6; điều phối quyết 20/12). Băm mật khẩu, bí mật của mã hai lớp, mã dự phòng, sổ khoá tạm, đường dẫn cấp lại nằm ở kho hệ thống; bí mật hai lớp và băm mật khẩu được mã hoá bằng một khoá con riêng của khoá của lõi. Tầng đăng nhập không cầm kết nối nào, không mở kho nào, không cầm khoá nào: nó chỉ gọi các hàm hẹp của lối đăng nhập (đọc, ghi băm mật khẩu; đọc, ghi bí mật hai lớp; mã dự phòng; sổ khoá tạm; đường dẫn cấp lại; hạn, chạm, thu hồi phiên; ghi dòng dang_nhap). Không cất gì dạng chữ thường, không cất gì trong `cau_hinh.json`. Thiếu một hàm hẹp thì dừng, ghi bàn giao; không tự thêm lối mở kho, không sửa `loi\nguoi\so.py`, `loi\kho\`. Lát này không mở trước khi phiên nối 1.9i xong.

## 4. Câu trả lời của anh áp dụng

> 39. **[Đã sửa hoặc làm rõ ở câu 93] Nhóm 30, người khác vào bằng đường nào** (14/12): ai cũng có tài khoản web, mỗi người một đăng nhập, thấy đúng phần của mình. (Ngoài Telegram, Zalo.)

> 61. **[Đã sửa hoặc làm rõ ở câu 83, 120] Vào web từ ngoài** (14/12): một tên miền cho tất cả, không cài gì. Anh và Quản lý bắt buộc xác thực hai lớp. Lệnh máy chỉ mở khi vào từ chính máy anh. (Anh tự mua tên miền.)

> 83. [Đã sửa hoặc làm rõ ở câu 193] **Việc trên máy khi anh ở ngoài** (14/12): được, mỗi việc bấm một thẻ Bắt đầu. Cửa sổ gõ dòng lệnh chỉ ở máy anh. Làm rõ câu 61.

> 93. [Đã sửa hoặc làm rõ ở câu 202] **Người trong bộ não nhắn qua Zalo** : có ở bản đầu, qua Zalo Bot chính thức, xếp cấp như Telegram. (Mã 22.26, 23.10 giữ lại.)

> 120. **Vào từ xa và xác nhận**: CÓ 31.4 link tạm Cloudflare, 33.49 bắt gõ mã để xác nhận (việc nào: hỏi ở câu 125). BỎ 31.7 Tailscale.

> 159. [Đã sửa hoặc làm rõ ở câu 202] Y093 Zalo Bot nội bộ dùng trong nhóm anh cho phép, mỗi người theo cấp, lưu cài đặt không làm mất danh sách nhóm. (Sửa câu 93: không chỉ nhắn riêng.)

> 193. [Đã sửa hoặc làm rõ ở câu 220] Việc trên máy khi anh vắng: chỉ việc bằng tệp và lệnh trong ngăn riêng. Bấm, gõ trong phần mềm kế toán, Zalo thì xếp sẵn, đợi anh ngồi máy.

> 198. [Đã sửa hoặc làm rõ ở câu 220, 221] Trình duyệt theo lịch khi anh vắng: được, chỉ xem và tải, bằng trình duyệt riêng của Zero, không phải Chrome của anh; nút gửi, mua, xoá, nộp vẫn hiện thẻ. (Làm rõ câu 193.)

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 221. Trình duyệt khi anh vắng, lúc chưa có ngăn: vẫn chạy bằng hồ sơ trình duyệt riêng của Zero (không phải Chrome của anh), chỉ xem và tải, chỉ trang đã cho phép; nút gửi, mua, nộp vẫn có thẻ. (Làm rõ câu 198 cho giai đoạn này.)

> 246. [Đã sửa hoặc làm rõ ở câu 249] Bản thử (kho thử) và các cửa vào (20/12/2026, đổi phần "người thử chỉ vào được qua cổng tại máy" của câu 220 cho riêng kho thử): bản thử mở mọi cửa, người thử vào được bản thử từ Telegram, Zalo, để đợt dùng thử trên dữ liệu thử trong kế hoạch chạy được. Kho thật không đổi: chưa có ngăn thì chỉ nhận Chủ.

> 249. Làm rõ câu 246: trước khi có ngăn riêng (Phần 14), chỉ Chủ dùng bản thử từ Telegram, Zalo, bằng tài khoản thử. Người khác và khách lạ chưa vào được bản thử từ ngoài. Mời người, gắn lối vào trên bản thử vẫn theo luật chung.

## 5. Đoạn Nguyên lý áp dụng

**P6**

> ## P6. Ranh giới tin cậy và quyền tối thiểu
> Phát biểu. Harness phải phân biệt rõ ai được ra lệnh (người dùng hợp lệ, người vận hành) và cái gì chỉ là dữ liệu (nội dung web, email, tài liệu, kết quả công cụ). Mỗi agent chỉ được cấp đúng những quyền tối thiểu cần cho công việc, và không bao giờ đồng thời giữ cả ba yếu tố của bộ ba chết người mà không có kiểm soát [21].
> Vì sao. Model không tách được kênh lệnh và kênh dữ liệu (F22), có thể bị lợi dụng để rò rỉ dữ liệu (F23), và có thể hành động ngoài ý muốn dưới áp lực mục tiêu (F24). Danh sách OWASP xếp tiêm lệnh và cấp quyền quá mức (excessive agency) vào nhóm rủi ro hàng đầu [16].
> Hệ quả thiết kế.
> - Đánh dấu nguồn gốc mọi nội dung vào ngữ cảnh (tin cậy hay không tin cậy).
> - Quyền hạn cưỡng chế ở tầng công cụ và hạ tầng (danh sách cho phép, phạm vi dữ liệu, môi trường cách ly), không chỉ bằng chỉ dẫn trong prompt.
> - Khi agent đã tiếp xúc nội dung không tin cậy, thu hẹp quyền của các bước sau (đặc biệt là quyền gửi ra ngoài).
> - Bí mật (mật khẩu, khóa API) không bao giờ đi vào ngữ cảnh của model.

**P8**

> ## P8. Tất định ở nơi có thể, thiết kế cho thất bại
> Phát biểu. Phần nào của quy trình có thể viết thành quy tắc, code, hoặc biểu mẫu thì không giao cho model phán đoán. Phần nào giao cho model thì phải giả định nó có thể sai, và có đường phát hiện, giới hạn, phục hồi.
> Vì sao. Model mang tính xác suất (F21), sai số tích lũy theo số bước (F15), dùng công cụ sai (F18), mắc kẹt trong vòng lặp (F19). Mỗi bước model bị thay bằng một bước tất định là một nguồn lỗi bị loại bỏ.
> Hệ quả thiết kế.
> - Kiểm tra dữ liệu đầu vào và đầu ra theo lược đồ (schema).
> - Giới hạn ngân sách: số bước, số lần thử lại, thời gian, chi phí.
> - Phát hiện vòng lặp (cùng hành động, cùng lỗi lặp lại) và buộc đổi chiến lược hoặc dừng.
> - Điểm lưu (checkpoint) và khả năng quay lui.
> - Công cụ có thao tác an toàn mặc định (idempotent, có chế độ chạy thử).
> - Quy trình cố định thì dùng luồng công việc định sẵn (workflow); chỉ dùng vòng lặp tự do (agent) cho phần thật sự cần linh hoạt [7].

**C8.2**

> 2. Chính sách hành động viết bằng code. Định nghĩa chính sách dạng: công cụ X được phép với tham số trong phạm vi Y, cho người dùng có vai trò Z. Ví dụ: hoàn tiền tối đa 500.000 đồng mỗi đơn; chỉ gửi email tới địa chỉ đã có trong CRM; chỉ ghi vào thư mục dự án. Chính sách được thực thi bởi code, không phụ thuộc vào việc model có "nhớ" hay không.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 30.1 | LỚN | Tạo tài khoản quản trị lần đầu | Màn đầu tiên hỏi tên đăng nhập và mật khẩu (tối thiểu 8 ký tự), không còn mã thiết lập; chạy trên máy chủ công khai thì bắt buộc đặt mật khẩu. Máy đã từng có tài khoản chủ mà mật khẩu biến mất thì trang tạo tài khoản KHÔNG mở cho thiết bị khác (tránh người lạ chiếm máy, sự cố 22/11/2026): chỉ mở lại 24 giờ khi chủ chạy công cụ đặt lại ngay trên máy, và dùng hết khi một tài khoản được tạo. Tắt đăng nhập có chủ ý (kèm mật khẩu và mã 2FA) thì trang tạo tài khoản về như lần đầu. Mọi lần ghi cấu hình không bao giờ làm rơi mật khẩu chủ: ghi thiếu thì khôi phục từ tệp trên đĩa, cảnh báo ở nhật ký an ninh. | đang bật | main.py POST /auth/setup; config.py setup_locked, release_owner, _keep_owner_account |
| 30.2 | LỚN | Đặt sẵn hoặc đặt lại tài khoản chủ bằng biến môi trường | Trên VPS hoặc Docker, chủ đặt JAVIS_ADMIN_PASSWORD (và JAVIS_ADMIN_USER, mặc định "admin") ở cấu hình máy. Lúc khởi động: chưa có tài khoản thì tạo (đóng luôn form tạo tài khoản); đã có và giá trị biến ĐỔI so với lần trước thì đặt lại mật khẩu, giữ 2FA, đăng xuất các phiên khác; giá trị không đổi thì không làm gì để mật khẩu chủ đổi trong app không bị hoàn nguyên. Nếu tài khoản biến mất khi máy chủ đang chạy thì tự dựng lại ngay từ biến này và ghi nhật ký an ninh. Mật khẩu bị cắt khoảng trắng hai đầu; băm 120.000 vòng. Log nhắc nên xoá biến mật khẩu sau khi tài khoản đã đặt. Tệp mã thiết lập cũ được dọn. | cần cấu hình | config.py provision_admin_from_env, restore_admin_from_env, verify_password; server/main.py |
| 30.4 | LỚN | Đăng nhập bằng mật khẩu | Hộp đăng nhập có tên đăng nhập (không phân biệt hoa thường), mật khẩu có nút con mắt hiện hoặc ẩn (cắt khoảng trắng thừa do bàn phím điện thoại; đăng nhập chấp nhận cả dạng có và không có dấu cách), ô mã 2FA (mã 6 số hoặc mã khôi phục) tự hiện và nhảy con trỏ vào khi mật khẩu đúng mà còn thiếu mã. Mỗi lần sai bị chậm nửa giây, sai 8 lần thì khoá địa chỉ đó 5 phút (đọc đúng IP khi đi qua Cloudflare). Trình duyệt không giữ được phiên thì có báo. Có nút Đăng xuất. Socket bị từ chối mà phiên hết hạn, hoặc lời gọi nhận 401 ngoài đường /auth, thì hiện lại màn đăng nhập kèm dòng nói phiên đã hết (tránh chat vẫn chạy nhưng ảnh trống, danh sách đứng). | đang bật (trùng khu Bảo mật) | dashboard/app.js initAuth, initAuthGate, _checkLoginAfterRefusal; main.py POST /auth/login, _login_fail; dashboard/fetch-gop.js isSessionLost; index.html |
| 30.7 | LỚN | Quên mật khẩu | Không có gửi email. Trên màn đăng nhập có khối gập hướng dẫn: máy cá nhân bấm đúp file reset-auth.bat (Mac: .command) trong thư mục cài; máy chủ Docker đổi biến JAVIS_ADMIN_PASSWORD rồi Redeploy (2FA giữ nguyên). Trang Tài khoản có khối "Quên mật khẩu hiện tại?" theo nơi chạy: máy cá nhân có nút mở thư mục cài với file xoá mật khẩu đã chọn sẵn (mật khẩu cũ và 2FA bị xoá, mọi thiết bị đăng nhập phải đăng nhập lại); Docker hoặc Hostinger đặt JAVIS_ADMIN_PASSWORD rồi Redeploy; Linux sửa .env và restart dịch vụ; truy cập từ xa thì chỉ bảo ra máy. Công cụ tools/reset_auth.py chạy trên chính máy chủ: xoá tên, mật khẩu và 2 lớp nhưng giữ mọi cài đặt khác, xoá cả dòng JAVIS_ADMIN_PASSWORD và JAVIS_ADMIN_USER trong tệp .env (Mac, Linux) nếu không lần khởi động sau mật khẩu cũ quay lại; giữ nguyên đã cài xong lần đầu nên trình hướng dẫn không mở lại; mọi thiết bị bị đăng xuất ngay; không đọc được tệp cài đặt thì không sửa gì; có thể chỉ thư mục trạng thái khác bằng tham số. 24 giờ sau đó form tạo tài khoản mở lại cho mọi thiết bị; không cần khởi động lại. | đang bật | index.html; console.js; tools/reset_auth.py; main.py GET /auth/reset-help, POST /auth/reset-help/open |
| 30.8 | LỚN | Xác thực hai lớp (2FA) bằng app Authenticator | Bật bằng mã QR để quét (máy chủ thiếu thư viện segno thì nhập tay khoá), chờ nhập một mã 6 số đúng rồi mới bật (phiên chờ giữ 15 phút trong bộ nhớ); mỗi mã chỉ dùng một lần; tên hiện trong app lấy từ tên người dùng. Chỉ làm được từ trình duyệt đã đăng nhập, không dùng token. Dòng 2FA gọn trong Cài đặt nhanh có bốn trạng thái: phải đặt mật khẩu trước; đang bật (còn N mã khôi phục, kèm "sắp hết"); khoá hỏng (nút "Sửa ngay"); chưa bật (nút "Bật ngay"). Khoá hỏng thì báo và cho bật lại bằng khoá mới; sắp hết mã khôi phục thì nhắc. | đang bật | main.py POST /auth/2fa/start, /enable; totp.py; console.js |
| 30.3 | NHỎ | Tắt xác thực hai lớp một lần bằng biến môi trường | Quên thiết bị 2FA thì đặt JAVIS_RESET_2FA=<giá trị bất kỳ>, triển khai lại, đăng nhập rồi xoá biến. Mỗi giá trị chỉ áp một lần (nhớ bản băm của giá trị), nên biến để quên không xoá 2FA mới đặt sau đó; muốn dùng lại thì đổi giá trị. Các giá trị 0, false, no, off và rỗng không làm gì. Mọi phiên khác bị đăng xuất và ghi nhật ký. Bản mô tả khác ghi: tắt 2FA và huỷ mọi phiên, chủ phải bật lại 2FA rồi xoá biến. | đang bật | config.py reset_2fa_from_env |
| 30.5 | NHỎ | Ô "Giữ tôi đăng nhập" trên thiết bị này | Tích sẵn và nhớ lựa chọn cuối trên máy (máy mượn bỏ tick thì lần sau vẫn bỏ). Có tick thì phiên sống 30 ngày và tự gia hạn khi dùng. Bỏ tick thì phiên hết khi đóng trình duyệt, tối đa 24 giờ và nghỉ quá 4 giờ là bị đăng xuất. Chữ giải thích trên màn ghi: dù tích hay không, để yên 4 giờ không dùng hoặc quá 24 giờ thì tự đăng xuất. | đang bật | config.py _SESSION_TTL, _SHORT_SESSION_*; main.py _session_cookie; index.html |
| 30.6 | NHỎ | Tự bắt buộc đăng nhập khi mở ra ngoài | Khi Javis nghe ra ngoài (VPS, Docker, tunnel) mọi chức năng bị chặn tới khi đăng nhập; chạy trên máy cá nhân thì không ép. Ép bật hoặc tắt bằng một biến môi trường. | đang bật | config.py require_login, gate_active |
| 30.9 | NHỎ | Mã khôi phục cho xác thực 2 lớp | Khi bật hiện 10 mã khôi phục một lần duy nhất, có "Chép tất cả" và "Tôi đã lưu xong"; mỗi mã dùng một lần rồi bị xoá, vào được thay mã 6 số. Tạo bộ mới cần mật khẩu và bộ cũ hết hiệu lực ngay. Dùng mã khôi phục được ghi vào nhật ký an ninh. | đang bật | main.py POST /auth/2fa/recovery; config.py totp_dung_ma_khoi_phuc |
| 30.10 | NHỎ | Tắt xác thực 2 lớp | Đòi cả mật khẩu và một mã đúng (hoặc mã khôi phục), có hỏi lại, vì đây là thao tác hạ bảo mật. | đang bật | main.py POST /auth/2fa/disable |
| 30.11 | NHỎ | Cứu hộ khi khoá 2 lớp bị hỏng | Nếu tệp khoá bí mật bị mất hoặc đổi nên không giải mã được 2 lớp, Javis vẫn hỏi mã (không âm thầm bỏ qua) và chỉ cho vào bằng mã khôi phục. Có biến môi trường đặt lại 2 lớp đúng một lần lúc khởi động. | đang bật | config.py totp_hong, reset_2fa_from_env; main.py |

**Đọc kèm**
- 30.6: Zero luôn bắt đăng nhập, kể cả tại máy

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\nguoi\dang_nhap\`
- `may_chu\duong\tai_khoan\`
- `kiem_thu\p01\dang_nhap\`
- Điều phối mở 21/12 cho lát 1.11, sửa vừa đủ: `loi\nguoi\so.py` (chỉ THÊM hàm công khai: kiểm Sổ vết kho hệ thống; đọc loại cửa của một cửa vào; hàm mà đăng nhập cần và bàn giao 1.10 mục 8 nêu), `loi\may_chu\khoi_dong.py` và `loi\may_chu\cua_vao.py` (chỉ đổi chỗ đang đọc ô gạch dưới sang hàm công khai mới, và nối lối đăng nhập), `may_chu\khung\duong.py` (thu hồi khoá AI chỉ nhận cửa loại khoá AI), `kiem_thu\p01\nguoi\` và `kiem_thu\p01\khung\` (bài cho đúng các thay đổi đó), `dung\hoan.tsv` (chỉ thêm dòng của lát 1.11), `dung\chay.py` (chỉ thêm lệnh cứu mật khẩu và cứu hai lớp tại máy, gọi hàm đã có)

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, hàng 30.1 tới 30.8
- `loi\nguoi\`, `loi\kho\`, `loi\may_chu\` (bản sửa thiết kế số 6: đọc và gọi hàm công khai, không sửa)
- Bản sửa thiết kế số 6: `may_chu\duong\` chạy như gói không có tệp `__init__`; tệp `__init__` ở `may_chu\` hay `may_chu\duong\` nằm ngoài khối được đụng, tạo ra là bộ gác đỏ

**Code cũ để tham khảo**
- `server/totp.py:36-175`: mang gần nguyên
- `server/config.py:1462-1530`: băm và so mật khẩu
- `server/config.py:1654-1680`: dùng mã dự phòng một lần
- `server/config.py:1717-1900`: phiên và thiết bị
- `server/main.py:2066-2245`: luồng tạo và đăng nhập, chỉ lấy ý khoá tạm

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.4: Anh, Quản lý chưa bật hai lớp: không vào được.
- T1.5: Sai mật khẩu nhiều lần: khoá tạm, không lộ người đó có tồn tại.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.11`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa vẽ trang (lát 1.13).
- Không mang nút tắt đăng nhập.
- Bản sửa thiết kế số 6: không sửa `loi\nguoi\so.py`, `loi\kho\`, `loi\vet\`; không gọi `mo_so_nguoi`, `dung_chu_dau_tien`, hàm ghi thẳng sổ; không dựng, không chép lối đăng nhập.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.10 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
