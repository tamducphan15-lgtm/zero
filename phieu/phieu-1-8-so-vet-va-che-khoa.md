---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.8: Sổ vết và che khoá

Phần 1, lát 8 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 19/12/2026** (bản sửa thiết kế số 5; câu 236, 239, 241, 242, 243, 245): trích thêm sáu câu đó; bước 4 đọc theo câu 236; bước 5 đọc theo câu 241, 242, 243, 245 và các đoạn "Rút gọn", "Dòng giữ 5 năm" của M8 ở trang Nền kỹ thuật; thêm bước 6, 7, 8 cho ba phiên nối 1.8c, 1.8d, 1.8e; mục 7 kê tên tệp; năm tệp ngoài lát của phiên 1.8d do điều phối thêm vào mục 7 ngay trước phiên đó.

## 1. Mục tiêu

Câu 48: "tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm)". Lát này lo phần: sổ vết và che khoá.

## 2. Kết quả phải có

- Sổ vết chỉ ghi thêm, dòng sau mang vân tay dòng trước; hàm kiểm chỉ ra dòng hỏng đầu tiên.
- Che khoá và số nhạy cảm trước khi ghi và trước khi trả ra.
- `vi_sao(viec)` trả các bước theo thứ tự.

## 3. Làm cụ thể

1. Trường của một dòng: xem M8 ở mục 6 trang Nền kỹ thuật. Thiếu người, giờ, số bản hiến chương, số bản công cụ thì không ghi được. Số bản model chỉ bắt buộc ở dòng gọi model. Trước lát 4.1 chưa có hiến chương thì số bản ghi 0.
2. Lệnh ra ngoài: ghi vết xong mới được chạy; ghi không được thì không chạy.
3. Vân tay của dòng tính trên vân tay của nội dung, không trên nội dung, để xoá chữ theo yêu cầu mà chuỗi vẫn kiểm được.
4. Hàm che dùng chung cho vết, nhật ký, thẻ, tin báo, và cho chữ sắp gửi tới model. Hàm che lỗi thì che hết cả đoạn.
5. Vết giữ 12 tháng rồi rút gọn; vết của tiền, quyền, thẻ giữ 5 năm. Viết hàm rút gọn, hẹn giờ là việc của Phần 13.
6. Phiên nối 1.8c, ai và hạn (bản sửa thiết kế số 5, chi tiết ở `sua-thiet-ke-5-chi-tiet.md`; điểm L6 và NÊN SỬA 8 của báo cáo kiểm an toàn `kiem-an-toan-1-6-toi-1-9.md`; câu 239, 241, 242, 243, 245), chạy sau phiên nối 1.7c. Viết bài trước theo đúng ca người kiểm đã chạy, cho thấy đỏ, rồi làm đúng các việc sau:
   - `rut_gon` đòi `NguCanhNguoi` cấp chu; hai hạn không nhận số thấp hơn 366 ngày và 1.827 ngày (câu 243); mỗi lần rút được ít nhất một dòng thì ghi một dòng vết loại xoa mang đúng người gọi, trong cùng giao dịch; chạy thử thì không ghi. Sau rút gọn dòng giữ đúng các ô câu 241 kê; bài rút gọn đã có (bài T1.32) mang thêm nhãn câu 241.
   - Dòng giữ 5 năm theo câu 242: thêm loại dang_nhap, doi_cai_dat vào các loại đang có. Bài mang nhãn câu 242 (bài T1.32).
   - `xoa_chu` theo câu 243: chỉ ngữ cảnh cấp chu gọi được; hàm tự dựng dòng vết loại xoa mang đúng người đang gọi, không nhận dòng bên gọi đưa; dòng giữ 5 năm chưa hết hạn thì từ chối. Bài mang nhãn câu 243 (bài T1.32).
   - Ngoại lệ của câu 245: `xoa_chu` nhận một tham số lý do có giá trị đóng; với lý do `khach_xin_xoa` thì chữ của dòng bị bỏ ngay, kể cả dòng giữ 5 năm chưa hết hạn; dòng còn nguyên ai làm, làm gì, lúc nào, số tiền, vân tay, chuỗi vẫn kiểm được; dòng vết loại xoa của lần đó ghi lý do và mã khách. Vẫn chỉ ngữ cảnh cấp chu gọi được (việc hệ thống của lát 12.18, sau khi khách gõ đúng mã). Lý do ngoài danh sách bị từ chối. Lối này không được thành đường cho ngữ cảnh cấp chu bỏ chữ của bất kỳ dòng 5 năm nào: lời gọi phải mang mã khách, và Sổ vết chỉ nhận dòng mà ô `nguoi` là đúng khách đó, hoặc dòng nằm trong danh sách mã việc bên gọi đưa kèm; dòng khác bị từ chối; dòng vết loại xoa ghi số dòng đã bỏ chữ. Bài mang nhãn câu 245 (bài T1.32), có ca: lý do `khach_xin_xoa` mà dòng không phải của khách đó và không nằm trong danh sách thì từ chối.
   - `vi_sao` theo câu 239, phần làm được khi chưa có Sổ việc: chỉ người có cấp chu đọc được; Quản lý, Thành viên, Chỉ hỏi, khách, người bộ não khác bị từ chối (Sổ vết chưa biết việc của ai, cho Quản lý đọc thì trái câu 247). Người giao, người nhận và Quản lý đọc được là việc của lát 3.1. Mỗi lần trả vết thì ghi một dòng vết loại xem trước: `SoVetThat` nhận thêm một hàm `gio` lúc dựng (được trống; trống thì `vi_sao` từ chối), vì hợp đồng `vi_sao` không có giờ và Sổ vết không đọc giờ máy; dòng xem để trống ô `viec`, mã việc nằm trong câu tả, để `vi_sao` không trả lại chính dòng xem và ca hợp đồng M8 về `vi_sao` vẫn xanh. Bài mang nhãn câu 239 (bài T1.6).
   - Chưa bỏ hai thuộc tính `dong`, `tin_bao`: việc đó ở phiên 1.8d, vì bài của lát 1.9 đang đọc chúng.
   - Không đổi vân tay của dòng vết, không đổi hợp đồng M8.
   - Lệnh: `uv run dung\kiem.py lat 1.8`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-8c.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
7. Phiên nối 1.8d, bảng và mốc (bản sửa thiết kế số 5; điểm L6 của báo cáo kiểm an toàn), chạy sau 1.8c. Viết bài trước theo đúng ca người kiểm đã chạy, cho thấy đỏ, rồi làm đúng các việc sau:
   - Bỏ phần tự tạo ba bảng `vet`, `vet_moc`, `tin_bao` trong `loi\vet\so.py`. Một bài mới giữ rằng `loi\vet\` không còn lệnh tạo bảng.
   - Năm tệp ngoài lát của phiên này (hai tệp đổi khuôn 0003, ba tệp bài của lát 1.9) chưa nằm trong khối Được đụng của mục 7: điều phối thêm khối đó vào phiếu ngay trước khi mở phiên. Chưa thấy khối đó thì dừng, không tự làm.
   - Bước đổi khuôn 0003 cho kho he_thong và bo_nao (`loi\kho\doi\he_thong\0003_moc_dau.sql`, `loi\kho\doi\bo_nao\0003_moc_dau.sql`): ghi sẵn dòng mốc của sổ chưa có dòng nào. Từ đó mất dòng mốc là sổ hỏng: xoá hết dòng vết và xoá luôn dòng mốc thì `kiem_so` không lành và `ghi` từ chối.
   - Mốc cuối giữ thêm `so_da_xoa`: `xoa_chu` và `rut_gon` tăng số này trong cùng giao dịch; `kiem_so` so nó với số dòng đang có `da_xoa` đúng, lệch là sổ hỏng; có hàm ký thì chữ ký phủ cả số này.
   - Sổ mà dòng mốc đã mang chữ ký thì `SoVetThat` từ chối mở khi không đưa hàm ký. Dòng mốc số 0 của bước 0003 không ký; từ lần ghi đầu có hàm ký thì mốc luôn ký.
   - `ghi` che cả ô `ban_model` trước khi ghi. Sau khi bỏ chữ, gọi hàm dồn tệp WAL của `loi\kho\mo.py` thay cho lệnh dồn tự viết.
   - Bỏ hai thuộc tính đọc cả sổ không xét người (`dong`, `tin_bao`) của `SoVetThat`. Người kiểm đã chạy: bỏ là 15 bài của lát 1.9 đỏ, và thế giới giả cũng đọc hai thuộc tính này. Vì vậy phiên này được đụng đúng ba tệp bài của lát 1.9 (`kiem_thu\p01\nguoi\conftest.py`, `test_xem.py`, `test_cong_mot_ngan.py`), chỉ để đổi cách đọc dòng vết sang đọc bảng qua kết nối của kho, không đổi điều bài đòi; `kiem_thu\p01\vet\conftest.py` cấp lại `dong`, `tin_bao` cho thế giới giả bằng một lớp bọc của bài; `test_che_khoa.py` đổi theo. Kê từng bài đã đổi vào bàn giao.
   - Lệnh: `uv run dung\kiem.py lat 1.8`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-8d.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
8. Phiên nối 1.8e, hàm che (bản sửa thiết kế số 5; điểm L7 của báo cáo kiểm an toàn), chạy sau 1.8d. Viết bài trước bằng đúng các chuỗi người kiểm đã chạy, cho thấy đỏ, rồi sửa `loi\vet\che.py`:
   - Ô mang tên khoá (password, pwd, mat_khau, api_key và các tên đã có) che tới hết dòng; khối khoá riêng dạng PEM; token Google bắt đầu bằng ya29; số thẻ viết có dấu chấm hay nhiều dấu trắng; số điện thoại viết có dấu cách, dấu chấm, bắt đầu bằng +84, và số bàn; số chứng minh 9 số chỉ khi đứng sau chữ báo trước.
   - Đích luu: số điện thoại che trắng, không để lại số nào (câu 236). Đích gui_model không đổi luật: số điện thoại vẫn tới model, kể cả các cách viết mới bắt được.
   - Mã đơn, mã vận đơn, số tiền dài toàn số không kèm chữ báo trước vẫn không bị đụng: giữ các bài đã có.
   - Bàn giao kê mẫu nào còn sót.
   - Lệnh: `uv run dung\kiem.py lat 1.8`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-8e.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.

## 4. Câu trả lời của anh áp dụng

> 18. **Lỗi khó chịu nhất ở Javis cũ, Zero phải chặn** (13/12, chọn cả 4): nói xong mà chưa xong; sai số, bịa, không có nguồn; quên điều đã dặn; lặng lẽ hỏng hoặc báo quá nhiều.

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 146. [Đã sửa hoặc làm rõ ở câu 242] Sổ vết giữ 12 tháng, tiền và quyền 5 năm.

> 236. Che số trước khi gửi chữ tới model (19/12/2026): che số thẻ, số tài khoản ngân hàng, số căn cước; số điện thoại thì model thấy, vì cần để tìm khách, đặt lịch, nhắn tin. Sổ vết và nhật ký vẫn che hết.

> 239. Ai đọc được "vì sao" của một việc: như xem chat. Người giao và người nhận việc đó, Quản lý của bộ não, và Chủ; mỗi lần xem có ghi vết. Thành viên khác và người Chỉ hỏi không đọc được vết việc của người khác.

> 241. Sau 12 tháng một dòng vết thường: bỏ hết chữ, giữ ai, làm gì, lúc nào và các ô máy đọc không chứa chữ của người (quyết định của Cửa quyền, ý định, số tiền, mã thẻ, mã phiếu kiểm, số bản model). Không đổi cách tính vân tay.

> 242. Dòng vết giữ đủ 5 năm (làm rõ câu 146): dòng có tiền, đổi quyền, mọi thẻ hỏi và ai bấm, dừng khẩn, cho mượn gói, bị từ chối vào, mọi lần Cửa quyền hỏi hay từ chối, và thêm mọi lần đăng nhập, mọi lần đổi cài đặt.

> 243. [Đã sửa hoặc làm rõ ở câu 245] Xoá chữ trong vết: chỉ Chủ xoá được. Người có dữ liệu cá nhân xin xoá phần của mình bằng một thẻ gửi Chủ. Dòng giữ 5 năm không xoá chữ trước hạn. Hạn rút gọn không đặt thấp hơn 12 tháng và 5 năm.

> 245. Khách xin xoá dữ liệu với dòng vết giữ 5 năm (làm rõ câu 243): khách xin xoá là ngoại lệ. Tên, số điện thoại và chữ của khách trong dòng vết bị bỏ ngay; dòng vẫn còn ai làm, làm gì, lúc nào, số tiền, và chuỗi chống sửa lén vẫn kiểm được.

## 5. Đoạn Nguyên lý áp dụng

**C10.1**

> 1. Ghi gì. Với mỗi bước: ngữ cảnh đưa vào (hoặc bản tóm lược và mã băm để tái tạo), phiên bản hiến chương và model, quyết định của model, lời gọi công cụ và kết quả, quyết định của rào chắn, phê duyệt của con người, chi phí và thời gian. Với mỗi nhiệm vụ: kết quả cuối, kết quả kiểm chứng, đánh giá của người dùng (nếu có).

**C10.4**

> 4. Quyền riêng tư của vết. Vết chứa dữ liệu nhạy cảm. Áp dụng che dữ liệu (masking), phân quyền truy cập, thời hạn lưu giữ.

**C8.5**

> 5. Lọc đầu vào và đầu ra. Lọc đầu vào để phát hiện các mẫu tấn công đã biết; lọc đầu ra để chặn dữ liệu nhạy cảm (số thẻ, số định danh, thông tin y tế) xuất hiện ở nơi không được phép. Lọc là một lớp hỗ trợ, không phải lớp duy nhất.

**F23**

> ### F23. Rò rỉ dữ liệu
> Hiện tượng: khi một agent đồng thời (1) truy cập dữ liệu riêng tư, (2) tiếp xúc nội dung không tin cậy, và (3) có khả năng gửi thông tin ra ngoài, kẻ tấn công có thể lợi dụng để đánh cắp dữ liệu. Tổ hợp này được gọi là "bộ ba chết người" (lethal trifecta) [21].
> Biểu hiện trong agent: dữ liệu bệnh nhân, thông tin lương, mã bí mật bị chèn vào một đường link hoặc email gửi ra ngoài.

**C8.3**

> 3. Bí mật nằm ngoài ngữ cảnh. Mật khẩu, khóa API, token không bao giờ đi vào prompt hay kết quả công cụ. Công cụ tự lấy thông tin xác thực từ kho bí mật khi thực thi.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 30.22 | LỚN | Che bí mật trước khi chữ rời máy chủ | Khoá API, token bot, JWT và mật khẩu trong chuỗi kết nối bị che đi trong nhật ký hội thoại và terminal của bộ não API. Kết quả của các plugin quảng cáo và trang Meta (Graph API của Meta, không liên quan đồ thị tri thức) được làm sạch: xoá access_token, app_secret, refresh_token, thanh Bearer và token nhúng trong địa chỉ, kể cả trong lỗi lồng nhau, mà không sửa dữ liệu gốc. Nội dung chữ gửi tới /tts không được ghi vào log truy cập mặc định của máy chủ. | đang bật | secret_redact.py; server/graph_output.py; system/plugins/meta-ads-graph, meta-pages-graph; server/voice_privacy.py VoiceAccessFilter |
| 33.57 | LỚN | Mọi lệnh ra ngoài đều để lại vết trước khi chạy, nhật ký chống sửa lén | Bash, PowerShell, WebFetch, WebSearch, Monitor và công cụ MCP không qua cổng Javis (ví dụ kết nối claude.ai) ghi một dòng vào sổ hành động (nối chuỗi băm, che bí mật) TRƯỚC khi chạy; không ghi được dòng thì lệnh không chạy (với việc của sổ, với chat của chủ); Codex, Grok, Antigravity (không có móc) thì dừng cả lượt; lượt khác (bot, khách) chỉ ghi sau. Ba nhật ký (lượt chạy của việc, lời gọi công cụ của việc, hành động ra ngoài của mọi lượt) mỗi dòng nối với dòng trước bằng mã băm, có số thứ tự, và một tệp neo ký bằng khoá server ghi dòng cuối: sửa, xoá giữa chừng, cắt đuôi, thêm tay, xoá đầu hay xoá neo đều bị phát hiện (bảo trì lúc 06:30 kiểm). Ghi nhật ký có khoá liên tiến trình; không ghi được dòng hay neo thì hành động ra ngoài đang ghi bị từ chối. Mọi chuỗi chữ được che bí mật, thông tin đăng nhập, số điện thoại, số căn cước trước khi ghi; bộ che hỏng thì che trắng cả chuỗi. Tệp quá lớn thì xoay sang .jsonl.1 và chuỗi nối tiếp. Mỗi lượt có một mã chạy chung nối lời gọi, hành động và kết quả. | đang bật | server/harness_native.py; server/harness_trace.py |
| 33.58 | LỚN | Sổ Harness có chữ ký, dòng bị sửa lén coi như không có | Mỗi dòng của sổ việc, luật, thực thể và trạng thái mang chữ ký HMAC. Dòng thiếu chữ ký hay chữ ký sai bị coi là không tồn tại (cả bản duyệt, ngoại lệ, việc đang chạy gõ thẳng vào tệp). Khoá ký là 32 byte ngẫu nhiên bọc DPAPI Windows theo tài khoản của server (tệp .seal_key), không phải khoá mã hoá bí mật. Mất sổ hay sổ bị thay bằng sổ rỗng thì mọi cổng đóng và công tắc dừng bật toàn hệ thống cho tới khi anh khôi phục tệp. Đổi khoá, ký lại sổ chỉ làm tay bằng lệnh khi server tắt (có chạy thử, có sao lưu, có đường quay lại); ký lại sổ đã ký chỉ qua nút của chủ. | đang bật | server/harness_seal.py |
| 30.18 | NHỎ | Vết kiểm tra nối chuỗi cho quyết định vai và duyệt | Các quyết định về vai, thẻ duyệt, trả lời tay ghi vết băm nối chuỗi, không lưu chữ. | đang bật | harness_owner_hand.py; harness_tg_roles.py |

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\vet\`
- `kiem_thu\p01\vet\`
- Riêng phiên nối 1.8d (bản sửa thiết kế số 5), thêm đúng hai tệp mới: `loi\kho\doi\he_thong\0003_moc_dau.sql`, `loi\kho\doi\bo_nao\0003_moc_dau.sql`
- Riêng phiên nối 1.8d, thêm đúng ba tệp bài của lát 1.9, chỉ đổi cách đọc dòng vết: `kiem_thu\p01\nguoi\conftest.py`, `kiem_thu\p01\nguoi\test_xem.py`, `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`
- Riêng phiên nối 1.8d, thêm một tệp bài của lát 1.6, chỉ để bài "kho mới ở khuôn mới nhất" tính đúng một dòng mốc đầu do bước 0003 ghi: `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py`

**Ba phiên nối, tên từng tệp trong phạm vi cũ** (bản sửa thiết kế số 5)
- 1.8c sửa: `loi\vet\so.py`; bài `kiem_thu\p01\vet\test_so_vet_that.py`, `test_rut_gon_vet.py`, `conftest.py`
- 1.8d sửa: `loi\vet\so.py`; bài `kiem_thu\p01\vet\test_so_vet_that.py`, `test_rut_gon_vet.py`, `test_che_khoa.py`, `conftest.py`
- 1.8e sửa: `loi\vet\che.py`; bài `kiem_thu\p01\vet\test_che_khoa.py`
- Chỉ đọc thêm: `loi\kho\mo.py`, `loi\kho\doi\he_thong\0002_bang_loi.sql`, `loi\kho\doi\bo_nao\0002_bang_loi.sql`, `kiem_thu\p01\nguoi\`, `kiem_thu\p01\rac\`, `kiem_thu\p01\kho_du_lieu\`

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, hàng 30.22 và 33.57

**Code cũ để tham khảo**
- `server/secret_redact.py:1-101`: các mẫu cần che
- `server/harness_trace.py:73-278`: nối vân tay, khoá tệp, mốc cuối

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.6: Sửa lén một dòng vết: chỉ ra đúng dòng.
- T1.7: Cài khoá giả vào tin, lỗi, tệp, kể cả mật khẩu người dùng dán vào chat: không xuất hiện trong vết, nhật ký, câu trả lời, và không nằm trong chữ gửi tới model giả.
- T1.24: Dòng vết nào cũng có giờ, người, số bản hiến chương, số bản công cụ; dòng gọi model thêm số bản model. Thiếu ô bắt buộc là không ghi và không cho chạy.
- T1.32: Rút gọn vết: dòng thường quá 12 tháng chỉ còn ai, làm gì, lúc nào; dòng của tiền và quyền giữ đủ tới 5 năm; chuỗi vân tay vẫn kiểm được.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.8`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa làm màn hình Vì sao (Phần 5), chưa báo tin (Phần 7).
- Ba phiên nối 1.8c, 1.8d, 1.8e (bản sửa thiết kế số 5) không làm: ký mốc cuối bằng khoá của lõi (lát 1.10 nối dây, sau phiên 1.6e) và mốc neo ngoài tệp sổ chống phát lại; đổi cách tính vân tay của dòng; cho người giao và người nhận việc, Quản lý đọc vết (lát 3.1) và màn Vì sao (lát 5.10); thẻ xin xoá dữ liệu cá nhân gửi Chủ (lát 2.6); chỗ gọi lối khách xin xoá (lát 12.18); dây nối che trước khi gửi model (lát 4.2).
- Không mang lớp ký sổ của `harness_seal.py`.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.7 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
