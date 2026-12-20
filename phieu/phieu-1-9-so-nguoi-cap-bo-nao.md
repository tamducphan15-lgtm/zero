---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.9: Sổ người, cấp, bộ não

Phần 1, lát 9 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: Zalo Bot chung cho mọi bộ não, câu 202, ở bước cuối.

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 219, 220; bước 11: chưa có ngăn thì trên kho thật chỉ nhận anh, một bài mới T1.37.

**Đổi ngày 19/12/2026** (bản sửa thiết kế số 5; câu 237, 238, 246, 247, 248, 249): trích thêm sáu câu đó; thêm bước 12 tới 15 cho bốn phiên nối 1.9b, 1.9c, 1.9d, 1.9e; câu 246 và 249 đổi câu cuối của bài T1.37 ở mục 8 (riêng Chủ vào được kho thử từ mọi cửa); mục 6 bỏ hai mã NHỎ 12.2, 12.28, là việc của trang web, dời sang lát 5.3; mục 7 kê tên tệp của bốn phiên nối, có năm tệp ngoài `loi\nguoi\` cho 1.9b; khối tệp của 1.9e do điều phối thêm vào mục 7 ngay trước phiên đó; mục 9 thêm ngoại lệ của phiên nối.

**Đổi ngày 20/12/2026** (bản sửa thiết kế số 6, `sua-thiet-ke-6-chi-tiet.md`; câu 252, 253): trích thêm hai câu đó; thêm bước 16, phiên nối 1.9h (Chủ đổi sổ từ ngoài trên kho thử; tạo bộ não trên kho thật chỉ tại máy), và bước 17, phiên nối 1.9i (hàm hẹp của lối đăng nhập cho lát 1.11). Cả hai chạy được ngay, trước lát 1.10.

## 1. Mục tiêu

Câu 4, lời anh: "Tôi là chủ, còn mỗi brain sẽ được tạo mới cho một số người sử dụng". Lát này lo phần: sổ người, cấp, bộ não.

## 2. Kết quả phải có

- Người, ba cấp trong bộ não cộng anh và khách, quyền bật tắt riêng, bộ não mặc định của từng người.
- `nhan_dien(cua, dau_hieu, luc)` cho từng cửa vào.
- Ai xem được chat của ai, có vết; dòng báo cố định lúc vào lần đầu.
- Chưa có ngăn: trên kho thật chỉ nhận anh; mời và đặt cấp cho người khác bị từ chối ở hàm của sổ.

## 3. Làm cụ thể

1. Bảng `nguoi`, `cua_vao`, `bo_nao`, `vai`, `goi`: mục 6 trang Nền kỹ thuật, M1.
2. Đúng một người có `la_chu`. Kho từ chối dòng thứ hai.
3. Không rõ là ai thì trả lỗi `KhongBietLaAi`. Không có giá trị mặc định nào là anh.
4. `tai_may` chỉ đúng khi yêu cầu vào cổng 7801 **và** phiên mang chìa tại máy, do lát 1.10 đưa tới. Không suy từ địa chỉ. Đường hầm cũng hiện là 127.0.0.1.
5. Nhóm: trả danh sách người đã khai trong nhóm, cấp thấp nhất, và có người chưa khai hay không.
6. Ai chưa có `luc_thay_bao_xem` thì mọi cửa vào trả về dòng cố định "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình." trước khi cho dùng. Câu chữ nằm trong code, không có cài đặt tắt.
7. Anh mở mọi nội dung công việc không cần xin và không phát tin báo, nhưng vẫn ghi một dòng vết như mọi lần mở. Không viết đường xem nào nằm ngoài vết.
8. Email, lịch có cờ công ty hay cá nhân do người nối chọn. Cá nhân thì anh chỉ xem được khi chính người đó bật `cho_chu_xem`, tắt là mất ngay.
9. Việc của tôi và trí nhớ riêng: không ai khác mở được, kể cả anh.
10. Cửa `zalo_bot` là một bot chung cho mọi bộ não (câu 202): `nhan_dien` trả đúng bộ não theo `vai` của người và `nhom_zalo_bot` của nhóm. Người ở nhiều bộ não mà chưa chọn bằng lệnh ngắn thì trả về là phải hỏi lại, không đoán; nhóm chưa có trong danh sách thì không nhận.
11. Cổng một ngăn (câu 219, 220): trên kho thật, `nhan_dien` gọi `ngan_da_xong()` với mọi người không có `la_chu`; sai thì trả `ChuaMo`, ghi vết. Hàm mời và đặt cấp cho người khác anh cũng gọi nó, nên trang nào gọi cũng bị từ chối. `ngan_da_xong()` đọc `kiem_ngan`, kiểm chữ ký bằng khoá của lõi, so vân tay code đang chạy, và hỏi `TuThuNgan` của lần khởi động; Phần 14 mới có bản thật của `TuThuNgan`, tới đó nó trả chưa có, nên hàm luôn sai. Không đọc cài đặt, biến môi trường hay tham số nào. Kho thử `D:\ZeroDuLieu-thu\`: người thử được nhận, nhưng chỉ khi `tai_may` đúng.
12. Phiên nối 1.9b, kho và hợp đồng (bản sửa thiết kế số 5, chi tiết ở `sua-thiet-ke-5-chi-tiet.md`; điểm L1, L3 và NÊN SỬA 2 của báo cáo kiểm an toàn `kiem-an-toan-1-6-toi-1-9.md`; câu 237, 238, 246, 247, 249), chạy sau ba phiên nối 1.8c, 1.8d, 1.8e. Viết bài trước, cho thấy đỏ, rồi làm đúng các việc sau:
   - Bỏ phần tự tạo bảng trong `loi\nguoi\bang.py`. Một bài mới giữ rằng `loi\nguoi\` không còn lệnh tạo bảng.
   - Kho thật hay kho thử hỏi hàm `la_kho_thu` của `loi\kho\` (câu 237); bỏ hàm cùng tên và hằng tên thư mục ở `bang.py`. Bài cổng một ngăn trên kho thật và kho thử (bài T1.37) mang thêm nhãn câu 237.
   - Kho thử theo câu 246 và 249: người thử đã khai trong sổ vẫn chỉ vào được qua cổng tại máy, như code đang làm; thêm đúng một nhánh: người có `la_chu` của kho thử vào được từ mọi cửa của người, kể cả từ cổng ngoài (Telegram, Zalo), bằng cửa vào đã gắn cho chính mình. Khách ở cửa khách của kho thử nhận `ChuaMo`; người không có trong sổ vẫn là `KhongBietLaAi`; dòng báo lần đầu vẫn áp. Mời, đặt cấp, gắn cửa cho người khác trên kho thử vẫn chỉ ở cổng tại máy. Kho thật không đổi. Bài mới (bài T1.37) mang nhãn câu 246 và 249: Chủ của kho thử vào được bằng cửa telegram từ cổng ngoài; Quản lý của kho thử ở cùng cửa đó nhận `ChuaMo`; Chủ của kho thật không đổi gì. Vỏ đổi cổng của bài chạy bộ bài hợp đồng M1 giữ nguyên ở phiên này.
   - Bài đã có "Quản lý không mở được thứ của chủ" ở `test_xem.py` (bài T1.3) mang thêm nhãn câu 247 (chỉ thêm nhãn).
   - `mo_so_nguoi` và `dung_chu_dau_tien` nhận thêm tham số `ky` (được trống) và đưa cho Sổ vết của kho hệ thống.
   - Tầng ghi đang ở khoảng 50 trên trần 60 giây, bài của lát này chiếm 14 giây vì mỗi bài mở kho mới. Cho các bài chỉ đọc dùng chung một kho dựng sẵn theo tệp bài; mục tiêu cả thư mục bài của lát dưới 8 giây. Không nâng trần, không gắn nhãn `cham` cho bài đang có.
   - `mo_so_nguoi` mở kho bằng lối riêng `mo_he_thong_cho_so_nguoi` của `loi\kho\mo.py`; bỏ hẳn hằng ngữ cảnh cấp chu dựng sẵn ở `so.py`. Bài: từ đối tượng Sổ người không lấy ra được ngữ cảnh nào để mở sổ bộ não, mở xem hay dọn thùng rác; một bài quét giữ rằng chỉ `loi\nguoi\so.py` gọi lối riêng đó.
   - Thêm một lối vào cho chính người có `la_chu` (câu 238): ở cổng tại máy thì gắn luôn; từ ngoài thì hàm của Sổ người từ chối, vì thẻ gõ mã là việc của lát 2.6. Thêm lối vào cho người khác không đổi. Bài mang nhãn câu 238 (bài T1.37).
   - Hợp đồng M1 (`loi\hop_dong\m1_nguoi.py`): thêm hằng `DONG_BAO_XEM`, hai lỗi `ChuaThayBaoXem` và `KhongBietLaAi` (lớp con của `TuChoi`), và hàm `da_thay_bao_xem(cua, dau_hieu, luc)` vào giao diện `SoNguoi`; `loi\nguoi\so.py` nhập lại từ đó, không khai hai lần. Chỉ thêm, không đổi tên trường, không đổi số bản.
   - Bản giả, vừa đủ để tầng ghi xanh lại: `gia\m1_nguoi.py` thêm `da_thay_bao_xem`; người được khai trong thế giới giả coi là đã thấy dòng báo, trừ khi ca bài khai khác. Thêm hai ca vào bộ bài hợp đồng M1: người chưa thấy dòng báo thì `nhan_dien` báo `ChuaThayBaoXem`; gọi `da_thay_bao_xem` rồi thì vào được, gọi lần hai không đổi giờ. Băng một ngày mẫu không được đổi kết quả.
   - Bài 12.27 bỏ hai nhãn mã 12.2, 12.28.
   - Lệnh: `uv run dung\kiem.py lat 1.9`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-9b.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
13. Phiên nối 1.9c, quyền xem (bản sửa thiết kế số 5; điểm L2 của báo cáo kiểm an toàn), chạy sau 1.9b. Viết bài trước theo đúng ca người kiểm đã chạy, cho thấy đỏ, rồi làm đúng các việc sau:
   - `mo_xem` không tin ô `cap`: mỗi lần mở tra lại sổ (người còn `dang_dung`, `la_chu` thật, cấp lấy từ `vai` của đúng bộ não) và đi qua cùng cổng một ngăn như `nhan_dien`. Bài: ngữ cảnh dựng tay tự khai quan_ly hay chu bị từ chối trên kho thật; ngữ cảnh lấy trước khi bị hạ cấp hay bị khoá thì không mở được nữa. Bài T1.37 quét cả `QuyenXem`.
   - `mo_xem` ghi dòng vết loại xem vào Sổ vết của bộ não chứa thứ được mở, không ghi vào kho hệ thống: `QuyenXem` nhận một hàm trả Sổ vết theo mã bộ não.
   - Luật ai mở được gì của ai không đổi: Quản lý không mở thứ của người có `la_chu`, không thấy dự án, phòng Team khi không được mời (câu 38, 70).
   - Lệnh: `uv run dung\kiem.py lat 1.9`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-9c.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
14. Phiên nối 1.9d, các đường còn lại (bản sửa thiết kế số 5; NÊN SỬA 3 tới 6 và 15 của báo cáo kiểm an toàn), chạy sau 1.9c. Viết bài trước theo đúng ca người kiểm đã chạy, cho thấy đỏ, rồi làm đúng các việc sau:
   - `tai_may` chỉ có thể đúng ở cửa web, và chỉ khi đủ hai điều kiện (cổng tại máy, có chìa tại máy), ở kho thật lẫn kho thử; mọi cửa khác luôn sai dù dấu hiệu nói gì. Chủ vào kho thử bằng Telegram, Zalo vẫn vào được (câu 246, 249), chỉ không được coi là tại máy.
   - Sau luật trên, vỏ đổi cổng của bài chạy bộ bài hợp đồng M1 không còn làm được (thế giới giả khai Quản lý ở cửa telegram, người hai bộ não ở zalo_bot, khách ở zalo_oa, và phiên này không được sửa bộ bài). Đổi vỏ: chạy bộ bài và băng một ngày mẫu trên kho thật, với nguồn `ngan_da_xong` do bài đặt đúng, ghi rõ ngay trong bài rằng đây là gán đè của bài; không đổi cửa, không đổi cổng của ai.
   - `chon_nguon` từ chối người không có `la_chu` trên kho thật khi `ngan_da_xong()` sai; `chon_model` không trả model loại gia ngoài kho thử.
   - Thêm hàm công khai `mo_phien`, đi qua cổng một ngăn. Một bài quét giữ rằng ngoài `loi\nguoi\so.py` không tệp sản phẩm nào gọi các hàm ghi thẳng sổ của Sổ người.
   - Bài quét mọi đường: thử cả hàm xếp loại hạ quyền, của chính mình, chỉ đọc; quét cả `QuyenXem` và hàm cấp module của `loi\nguoi\`.
   - Dòng vết ghi trước việc chỉ được ghi sau khi mã trong lời gọi đã đúng khuôn và thứ được nhắc tới có thật.
   - Lệnh: `uv run dung\kiem.py lat 1.9`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-9d.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
15. Phiên nối 1.9e, dấu niêm trên ngữ cảnh người (bản sửa thiết kế số 5; NÊN SỬA 1 và phần còn lại của L1, L2 trong báo cáo kiểm an toàn; điều phối quyết ngày 20/12), chạy sau phiên 1.6e, là phiên nối cuối cùng trước lượt kiểm an toàn lại. Luật ở mục 2 trang Nền kỹ thuật, đoạn "Ai mở được kho nào", gạch "Dấu niêm trên ngữ cảnh người". Các tệp ngoài `loi\nguoi\` của phiên này chưa nằm trong khối Được đụng của mục 7: điều phối thêm khối đó vào phiếu ngay trước khi mở phiên; chưa thấy thì dừng. Viết bài trước, cho thấy đỏ, rồi làm đúng các việc sau:
   - Hợp đồng M1: `NguCanhNguoi` thêm ô `dau`; hai hàm đóng dấu và kiểm dấu, HMAC-SHA-256 trên mọi ô còn lại. Khoá do chính `m1_nguoi.py` sinh ngẫu nhiên ở lần dùng đầu, chỉ sống trong bộ nhớ; không có hàm đặt khoá, không có hàm đọc khoá.
   - Sổ người là chỗ duy nhất đóng dấu, và chỉ ở ba chỗ dựng ngữ cảnh từ sổ: `nhan_dien`, `chon_bo_nao` (gọi lại `nhan_dien`), đường dựng Chủ đầu tiên. `theo_bo_nao` kiểm dấu ngữ cảnh nhận vào rồi mới đóng dấu ngữ cảnh trả ra. Phiên này KHÔNG thêm hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình (việc của lát 3.1).
   - Mọi hàm nhận `NguCanhNguoi`, không sót hàm nào, kiểm dấu trước khi làm gì, dấu trống hay sai là từ chối: `mo.can_nguoi` (thùng rác, kho khoá, công cụ khôi phục đã đi qua hàm này), ghi cấu hình từ lần hai, Sổ vết (`vi_sao`, `xoa_chu`, `rut_gon`), quyền xem (`mo_xem`, `dat_cho_chu_xem`), và mọi hàm của Sổ người nhận ngữ cảnh (`moi`, `dat_cap`, `them_cua_vao`, `cho_nhom_zalo`, `khoa_nguoi`, `thu_hoi_cua_vao`, `tao_bo_nao`, `dat_bo_nao_mac_dinh`, `theo_bo_nao`, `mo_phien`).
   - Bài mới, theo ca người kiểm nêu: ngữ cảnh dựng tay mang đúng mã của chủ, hay mã một Quản lý thật, bị từ chối ở từng tầng kê trên; ngữ cảnh dựng tay mang mã của chủ đưa qua `theo_bo_nao` và `dat_bo_nao_mac_dinh` bị từ chối; ngữ cảnh thật bị sửa một ô sau khi đóng dấu bị từ chối.
   - Ba bài quét, trên mọi thư mục sản phẩm như bài quét của lát 1.7 (`test_quet_xoa_thang.py`), không chỉ `loi\`: hàm công khai nào có tham số kiểu `NguCanhNguoi` mà không gọi phép kiểm dấu là đỏ; ngoài `loi\nguoi\so.py` và chính tệp định nghĩa, không tệp nào gọi hàm đóng dấu; tệp sản phẩm không nhập `kiem_thu`.
   - Bản giả nằm trong cây sản phẩm nên không cầm hàm đóng dấu: `SoNguoiGia` và thế giới giả nhận một hàm đóng dấu do bài đưa vào lúc dựng (được trống; trống thì ngữ cảnh của bản giả không có dấu và chỉ dùng được với bản giả); `loi\hop_dong\gia\` không nhập hàm đóng dấu. Chỗ thế giới giả đổi một ô của ngữ cảnh đã có dấu (ngữ cảnh nền của anh) phải đóng dấu lại bằng hàm bài đưa.
   - Bài cũ của mọi lát đang dựng ngữ cảnh bằng tay: đổi sang một hàm giúp của bài ở `kiem_thu\conftest.py`; hàm giúp gọi hàm đóng dấu, không cầm khoá. Chỉ đổi cách dựng ngữ cảnh, không đổi điều bài đòi, không bỏ bài nào.
   - Làm theo hai nhịp, dừng sạch ở giữa nếu cần. Nhịp một: thêm ô, hai hàm, Sổ người đóng dấu, và MỌI chỗ bài cùng thế giới giả đưa ngữ cảnh cho tầng thật đã đóng dấu (kể cả ngữ cảnh nền của anh trong thế giới giả); chưa tầng nào kiểm; tầng ghi xanh. Nhịp hai: bật kiểm ở từng tầng. Người kiểm đã thử thô: bật kiểm khi chưa đổi bài thì 163 bài đỏ, gọn trong tám tệp bài của `kho_du_lieu`, `rac`, `vet`, `nguoi`, `hop_dong`. Bàn giao kê thật tầng nào đã kiểm, tầng nào chưa.
   - Lệnh: `uv run dung\kiem.py lat 1.9`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-9e.md`, kê từng bài cũ đã đổi và vì sao. Tới khoảng 45 lần gọi công cụ mà chưa xong thì dừng ở chỗ sạch, ghi bàn giao.
16. Phiên nối 1.9h, việc đổi sổ của Chủ theo câu 252 và 253 (bản sửa thiết kế số 6). Chạy được ngay, trước lát 1.10. Viết bài trước, cho thấy đỏ, rồi sửa `loi\nguoi\so.py`:
   - Câu 253, kho thật: `tao_bo_nao` chỉ làm được khi Chủ ngồi ở cổng tại máy (ngữ cảnh có `tai_may` đúng). Từ Telegram, Zalo, khoá cho AI ngoài và cổng ngoài của web thì từ chối, có dòng vết từ chối. Code hôm nay cho từ cửa nào cũng được.
   - Câu 252, kho thử: Chủ của kho thử vào từ Telegram, Zalo thì `khoa_nguoi` và `thu_hoi_cua_vao` làm được, như trên kho thật; `tao_bo_nao`, `moi`, `dat_cap`, gắn lối vào cho người khác và cho phép nhóm vẫn chỉ ở cổng tại máy. Người thử không phải Chủ không được gì thêm. Code hôm nay chặn cả hai việc lấy bớt quyền.
   - Bảng xếp loại `DUONG` và bài quét cổng: xếp lại `tao_bo_nao` cho đúng luật mới, để bài quét thử nó ở mọi cửa ngoài; không hàm nào khác đổi loại.
   - Bài mang nhãn câu 252, 253, mã bài T1.37: bốn ca trên kho thật (tạo bộ não từ Telegram, từ Zalo, từ cổng ngoài của web bị từ chối; tại máy thì được), sáu ca trên kho thử (khoá người, thu hồi lối vào từ Telegram được; tạo bộ não, mời, đặt cấp, gắn lối vào cho người khác từ Telegram bị từ chối). Bài cũ nào đang để Chủ tạo bộ não từ ngoài thì đổi sang tại máy, kê trong bàn giao.
   - Tệp: `loi\nguoi\so.py`; bài `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`, `test_lot_moi_luot_hai.py`, `conftest.py`. Không đụng hợp đồng. Bộ bài hợp đồng M1 hay băng một ngày mẫu mà đỏ vì có bước tạo bộ não từ ngoài thì dừng, ghi bàn giao. Lệnh: `uv run dung\kiem.py lat 1.9`, rồi `ghi`. Bàn giao: `ban-giao-1-9h.md`.
17. Phiên nối 1.9i, hàm hẹp của lối đăng nhập (bản sửa thiết kế số 6; điều phối quyết 20/12 theo báo cáo kiểm bản sửa 6). Chạy được ngay, sau 1.9h, phải xong TRƯỚC lát 1.11 và nên xong trước phiên 1.10a. Lý do: tầng đăng nhập của lát 1.11 chỉ cầm đúng một thứ là lối đăng nhập, và không có đường nào tới kho hệ thống lúc chưa ai đăng nhập. Viết bài trước, cho thấy đỏ:
   - `LoiDangNhap` thêm các hàm hẹp. Hàm nào cũng chỉ chạy trên đúng đối tượng `mo_so_nguoi` đã phát (như `mo_phien`), không trả kết nối, không trả Sổ người, không trả khoá: đọc và ghi băm mật khẩu của một người; đọc và ghi bí mật của mã hai lớp; mã dự phòng dùng một lần; sổ khoá tạm (đếm lần sai theo người và theo địa chỉ); đường dẫn cấp lại (chỉ cất bản băm, hạn 24 giờ, dùng một lần); hạn, chạm, thu hồi phiên; ghi một dòng vết loại dang_nhap cho mỗi lần đăng nhập, được hay hỏng (câu 242), không chứa mật khẩu, mã hay định danh thô.
   - Băm mật khẩu và bí mật hai lớp được mã hoá trước khi cất, bằng khoá con thứ tư của khoá của lõi. `mo_so_nguoi` nhận khoá đó qua một tham số mới (được trống; trống thì các hàm cất, đọc này từ chối). Thuật toán băm mật khẩu là việc của lát 1.11: phiên này chỉ cất chuỗi tầng đăng nhập đưa.
   - Hạn của phiên tính từ ô `luc_cuoi` đã có của `phien` và một hằng; không thêm ô vào hợp đồng. `nhan_dien` ở cửa web không nhận phiên quá hạn. `khoa_nguoi` thu hồi mọi phiên của người đó trong cùng giao dịch.
   - Bảng mới của Sổ người, đứng ngoài hợp đồng như `bo_nao_mac_dinh`, tạo bằng tệp đổi khuôn `loi\kho\doi\he_thong\0004_dang_nhap.sql`; không cột nào chứa mật khẩu hay bí mật ở dạng đọc được. Khuôn từng bảng ghi vào bàn giao, để lần khoá kế đưa vào trang Nền kỹ thuật.
   - Bài quét: các hàm mới, như `mo_phien`, chỉ được gọi dưới `loi\nguoi\dang_nhap\` và `loi\may_chu\`; bài chạy thật của lát 1.9 (không hàm công khai nào trả ngữ cảnh có dấu, `Kho`, Sổ người hay kết nối) vẫn xanh. Bài từng hàm: vật giả, bản chép của lối đăng nhập thì từ chối; người không có trong sổ hay đã bị khoá thì trả như không có gì, không lộ ai có trong sổ.
   - Không làm: màn hình, luồng đăng nhập, phép so mật khẩu, mã hai lớp (lát 1.11); lệnh cứu nhận lại sổ vết (phiên 1.8f).
   - Tệp: `loi\nguoi\so.py`, `loi\nguoi\bang.py`; bài mới `kiem_thu\p01\nguoi\test_loi_dang_nhap.py`, sửa `conftest.py`, `test_cong_mot_ngan.py`, `test_dau_niem_tung_tang.py`. Ngoài lát: hai tệp ở dòng "Riêng phiên nối 1.9i" của mục 7. Lệnh: `uv run dung\kiem.py lat 1.9`, `lat 1.6`, rồi `ghi`. Bàn giao: `ban-giao-1-9i.md`.

## 4. Câu trả lời của anh áp dụng

> 2. **Điều Claude Code hiện chưa cho anh, nên cần Zero** (13/12, chọn cả 4): nhớ tôi và việc của tôi; chạy cả khi tôi không ngồi máy; người khác cùng dùng được; tin được, không bịa, không làm liều.

> 3. [Đã sửa hoặc làm rõ ở câu 220] **Ngoài anh, ai dùng Zero** (13/12, chọn cả 4): chị Nhi, anh Cường, nhân viên cửa hàng và văn phòng, khách hàng.

> 4. [Đã sửa hoặc làm rõ ở câu 220] **Quyền của chị Nhi và mọi người khác** (13/12, anh tự viết): "Tôi là chủ, còn mỗi brain sẽ được tạo mới cho một số người sử dụng thông qua kết nối telegram. Mỗi người toàn quyền trong brain được kết nối."

> 5. **Ai duyệt việc khó rút lại** (13/12, anh tự viết): "Tôi là người duyệt những quyền mà mỗi người sử dụng có thể có những quyền hạn gì, có xếp cấp trong từng tài khoản telegram được kết nối, hoặc bất cứ kênh nào được kết nối như zalo,.."
>    - Còn mở: khi người đó làm việc khó rút lại nằm trong quyền đã cấp, có phải bấm xác nhận từng lần không.

> 6. **Cách chia cấp quyền** (13/12): 4 cấp có sẵn, chỉnh được: Quản lý bộ não, Thành viên, Chỉ hỏi, Khách. Chọn cấp là xong, cần thì bật tắt thêm từng quyền cho một người. Chi tiết mỗi cấp làm được gì: chưa hỏi.

> 11. **Bộ não có thấy dữ liệu của nhau không** (13/12): tách hẳn, kín hoàn toàn; chỉ anh hỏi chéo được từ bộ não của anh. Không có kho dùng chung (anh đã thấy lựa chọn đó và không chọn).

> 38. [Đã sửa hoặc làm rõ ở câu 247] **Riêng tư trong cùng bộ não** (14/12): chat của ai người đó thấy; Quản lý và anh xem lại được; nhân viên được báo trước điều đó.

> 52. **Nhớ cho ai** (14/12): mặc định nhớ riêng người đó. Thấy là việc chung (giá mới, quy trình) thì hỏi "Nhớ cho cả nhóm?", bấm mới thành chung.

> 66. **Việc của tôi** (14/12): mỗi người một danh sách, chỉ mình thấy, Quản lý cũng không xem. Việc được giao thì ở trang Việc chung.

> 70. **Dự án và phòng Team** (14/12): mặc định riêng người tạo; mời ai thì người đó thấy chat và tài liệu trong đó.

> 94. **Thành viên, Chỉ hỏi xem số liệu ứng dụng** : mặc định chỉ Quản lý; Quản lý tích thêm cấp nào được xem từng ứng dụng. Email, lịch cá nhân chỉ chủ tài khoản.

> 144. Quyền xem của anh, lời anh: "A là admin, đọc được hết, không cần báo trước cho ngừoi dùng vì a sẽ tự kiểm soát." và "Không cần báo gì cả, admin hệ thống có toàn quyền xem".
>     - Điều phối đã nói thẳng với anh là không thiết kế phần xem lén, và sẽ làm thế này: anh xem được mọi thứ thuộc công việc trong Zero (chat, việc, tệp, bộ não, email và lịch công ty), không báo từng lần; màn vào lần đầu có một dòng cố định "Chủ hệ thống xem được nội dung trong Zero"; email và lịch cá nhân chỉ khi chính người đó bật cho phép. Căn cứ: Nguyên lý C4 mục Quyền riêng tư (xác định rõ ai xem được), câu 38. Việc của tôi và trí nhớ riêng giữ theo câu 52, 66.

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 237. [Đã sửa hoặc làm rõ ở câu 248] Kho thử nhận ra bằng gì: bằng dấu ghi trong kho lúc tạo và đúng đường dẫn của kho thử, lệch là không mở; kho nào đã từng có Chủ thật thì không bao giờ được coi là kho thử. Không nhận ra kho thử chỉ bằng tên thư mục.

> 238. Gắn thêm lối vào cho chính Chủ (Telegram, Zalo, khoá cho AI ngoài): tại máy thì gắn luôn; từ ngoài thì ra thẻ, phải gõ mã mới gắn.

> 246. [Đã sửa hoặc làm rõ ở câu 249] Bản thử (kho thử) và các cửa vào (20/12/2026, đổi phần "người thử chỉ vào được qua cổng tại máy" của câu 220 cho riêng kho thử): bản thử mở mọi cửa, người thử vào được bản thử từ Telegram, Zalo, để đợt dùng thử trên dữ liệu thử trong kế hoạch chạy được. Kho thật không đổi: chưa có ngăn thì chỉ nhận Chủ.

> 247. Quản lý với thứ của Chủ (làm rõ câu 38): Quản lý không xem được chat, việc, tệp của Chủ trong bộ não mình quản.

> 248. Dữ liệu thật của Zero bị dời sang đường khác (đổi ổ, khôi phục sao lưu sang thư mục khác): kho mang dấu thật thì mở ở đường nào cũng được, không cần lệnh xác nhận. Kho thử thì vẫn theo câu 237.

> 249. Làm rõ câu 246: trước khi có ngăn riêng (Phần 14), chỉ Chủ dùng bản thử từ Telegram, Zalo, bằng tài khoản thử. Người khác và khách lạ chưa vào được bản thử từ ngoài. Mời người, gắn lối vào trên bản thử vẫn theo luật chung.

> 252. Chủ đổi sổ người trên bản thử khi nhắn từ Telegram, Zalo: khoá một người và thu hồi một lối vào thì làm được từ xa; tạo bộ não, mời người, đặt cấp vẫn phải ngồi tại máy.

> 253. Tạo bộ não mới trên Zero thật: chỉ khi ngồi tại máy.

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

**C4.6**

> 6. Quyền riêng tư. Bộ nhớ về con người (khách hàng, bệnh nhân, nhân viên) chịu các quy định về dữ liệu cá nhân. Xác định rõ cái gì được nhớ, nhớ bao lâu, ai xem được, và người dùng có quyền yêu cầu xóa.

**C8.4**

> 4. Quyền theo người dùng, không theo agent. Khi agent hành động thay mặt một người, quyền của agent không được vượt quá quyền của người đó. Một nhân viên không xem được lương của đồng nghiệp thì agent phục vụ họ cũng không.

**F20**

> ### F20. Hành động quá đà, vượt phạm vi (excessive agency)
> Hiện tượng: agent thực hiện hành động vượt quá điều được yêu cầu, hoặc có hậu quả khó đảo ngược, vì nó "nghĩ là có ích" [16].
> Biểu hiện trong agent: được bảo "dọn dẹp thư mục" và xóa luôn dữ liệu gốc; được bảo "trả lời khách" và tự ý tặng mã giảm giá; sửa cấu hình hệ thống để vượt qua một lỗi.

**C10.4**

> 4. Quyền riêng tư của vết. Vết chứa dữ liệu nhạy cảm. Áp dụng che dữ liệu (masking), phân quyền truy cập, thời hạn lưu giữ.

## 6. Mã tính năng

Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.

| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 12.12 | LỚN | Đặt bộ não mặc định (ngôi sao) | Bấm ngôi sao ở một bộ não để nó thành mặc định: việc không chọn bộ não riêng sẽ chạy ở đây, bộ não mặc định cũ thành bộ não thường và xoá được. Lựa chọn lưu trong một tệp ở đầu thư mục brains nên đi theo bản sao lưu GitHub, mọi máy đồng bộ biết cùng một bộ não mặc định. Không có tệp thì mặc định là "Brain Default". | đang bật | server/default_brain.py; main.py:10462; brains-ui.js:235 |
| 12.27 | LỚN | Theo bộ não của hội thoại | Tin gửi vào hội thoại của bộ não B khi màn hình đang chọn bộ não A thì chạy trên B (bộ nhớ, tệp, công cụ của B). Máy chủ gửi brain_follow kèm brain_ui và brain_name để trang báo và chuyển bộ não. | đang bật | server/main.py:24863-24870, :25456 sessions_get brain_ui |

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\nguoi\` trừ `loi\nguoi\dang_nhap\`
- `kiem_thu\p01\nguoi\`
- Riêng phiên nối 1.9b (bản sửa thiết kế số 5), thêm đúng năm tệp, sửa vừa đủ: `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`, `kiem_thu\p01\gia\bo_bai_hop_dong.py`, `kiem_thu\p01\hop_dong\test_hop_dong_luat.py`
- Riêng phiên nối 1.9e (dấu niêm), thêm: `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\gia\m1_nguoi.py`, `loi\hop_dong\gia\the_gioi.py`, `loi\kho\mo.py`, `loi\kho\cau_hinh.py`, `loi\vet\so.py`, `kiem_thu\conftest.py`, `kiem_thu\p01\kho_du_lieu\`, `kiem_thu\p01\rac\`, `kiem_thu\p01\vet\`, `kiem_thu\p01\hop_dong\`, `kiem_thu\p01\gia\`
- Riêng phiên nối 1.9g (đóng đường vòng V1 tới V4 của lượt kiểm an toàn thứ ba), thêm: `loi\kho\noi.py`, `loi\kho\rac.py`, `loi\kho\kho_khoa.py`, `loi\kho\doi_khuon.py`, `loi\kho\quyen_tep.py`
- Riêng phiên nối 1.9i (bản sửa thiết kế số 6, hàm hẹp của lối đăng nhập), thêm đúng hai tệp: `loi\kho\doi\he_thong\0004_dang_nhap.sql`, `kiem_thu\p01\kho_du_lieu\test_doi_khuon_0002.py`

**Bốn phiên nối, tên từng tệp trong phạm vi cũ** (bản sửa thiết kế số 5)
- 1.9b sửa: `loi\nguoi\bang.py`, `loi\nguoi\so.py`; bài `kiem_thu\p01\nguoi\conftest.py`, `test_nhan_dien.py`, `test_cong_mot_ngan.py`
- 1.9c sửa: `loi\nguoi\xem.py`, `loi\nguoi\so.py`; bài `kiem_thu\p01\nguoi\conftest.py`, `test_xem.py`, `test_cong_mot_ngan.py`
- 1.9d sửa: `loi\nguoi\so.py`; bài `kiem_thu\p01\nguoi\conftest.py`, `test_nhan_dien.py`, `test_cong_mot_ngan.py`
- 1.9e sửa: `loi\nguoi\so.py`, `loi\nguoi\xem.py`, và mười hai mục ngoài lát do điều phối thêm vào khối Được đụng ngay trước phiên đó (tên từng mục ở trang chi tiết của bản sửa thiết kế số 5, phần thứ tự khoá)
- 1.9h (bản sửa thiết kế số 6) sửa: `loi\nguoi\so.py`; bài `kiem_thu\p01\nguoi\test_cong_mot_ngan.py`, `test_lot_moi_luot_hai.py`, `conftest.py`
- 1.9i (bản sửa thiết kế số 6) sửa: `loi\nguoi\so.py`, `loi\nguoi\bang.py`; bài mới `test_loi_dang_nhap.py`, sửa `conftest.py`, `test_cong_mot_ngan.py`, `test_dau_niem_tung_tang.py`
- Phiên 1.9c, 1.9d không được đụng năm tệp thêm của 1.9b: bộ gác không tách được theo phiên trong cùng một khối, điều phối soát `git log` của hai phiên đó
- Bộ gác đọc dòng "trừ `loi\nguoi\dang_nhap\`" ở trên thành được đụng thư mục đó (lỗi có từ trước của cách đọc): các phiên nối không đụng thư mục đó
- Chỉ đọc thêm: `loi\kho\noi.py`, `loi\kho\mo.py`, `loi\kho\doi\he_thong\0002_bang_loi.sql`, `loi\vet\so.py`, `kiem_thu\p01\gia\test_ban_gia.py`, `kiem_thu\bang\`
- Năm tệp thêm ở trên mà chưa đủ để tầng ghi xanh lại thì dừng, ghi bàn giao, không tự mở rộng

**Được đọc**
- `loi\hop_dong\`
- `goc\ra-code\6-nguoi-dung-an-toan.md`, nhóm 30 và 05

**Code cũ để tham khảo**
- `server/harness_tg_roles.py:1-120`: cách xếp cấp theo tài khoản Telegram, chỉ lấy ý

Code cũ chỉ đọc, đúng commit 7abbf0f58, không đọc bản đang chạy: `git -C D:\Javis show 7abbf0f58:<tệp>`, rồi lấy đúng khoảng dòng ghi ở đây.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.1: Không rõ là ai: mọi cửa từ chối, không ai được coi là anh.
- T1.3: Thành viên không xem được chat người khác; Quản lý và anh xem được và có ghi vết.
- T1.27: Ai vào lần đầu, web hay Telegram, Zalo, cũng thấy dòng cố định: Chủ hệ thống xem được nội dung trong Zero, Quản lý xem được trong bộ não của mình. Chưa thấy thì chưa dùng được; có ghi giờ đã thấy; không cài đặt nào, kể cả của anh, tắt được dòng này.
- T1.31: Anh mở được chat, việc, tệp, email và lịch công ty ở mọi bộ não, không ai nhận tin báo từng lần, vết vẫn ghi. Email, lịch cá nhân chưa bật: anh cũng bị từ chối; người đó bật hay tắt là có hiệu lực ngay. Việc của tôi, trí nhớ riêng: không ai khác mở được.
- T1.37: Chưa có ngăn (`ngan_da_xong()` sai): trên kho thật `nhan_dien` chỉ nhận anh. Người khác, kể cả Quản lý đã có trong sổ, khách ở mọi cửa khách, khoá AI ngoài cấp cho người khác, người lạ nhắn bot: từ chối như chưa mở, có vết. Mời, đặt cấp cho người khác anh bị từ chối ở mọi đường, kể cả anh bấm. Bài tự quét mọi đường và cửa vào, có đường mới là tự thêm. Không cờ, biến môi trường, cài đặt nào mở được; dòng `kiem_ngan` ký sai, vân tay code khác bản đang chạy, hay thiếu lượt tự thử ngăn đạt: vẫn đóng. Trên kho thử, người thử chỉ vào được qua cổng tại máy; riêng Chủ vào được kho thử từ mọi cửa của người, kể cả Telegram, Zalo, bằng tài khoản thử; người không có trong sổ vẫn bị từ chối (219, 220, 237, 246, 249; bản sửa 5).
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.9`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Chưa làm mật khẩu và hai lớp (lát 1.11).
- Không quyết hành động nào được làm: đó là Cửa quyền, Phần 2.
- Không sửa hợp đồng và bản giả, trừ phiên nối 1.9b (bản sửa thiết kế số 5): phiên đó được thêm vào hợp đồng M1 đúng những thứ bước 12 kê và sửa bản giả vừa đủ để xanh lại, trong đúng năm tệp ở mục 7.
- Phiên nối 1.9e được sửa hợp đồng M1 (thêm ô `dau` và hai hàm), bản giả và bài của mọi lát, đúng như bước 15.
- Bốn phiên nối 1.9b tới 1.9e không làm: giao diện của mã 12.2, 12.28 (lát 5.3); thẻ gõ mã để gắn lối vào từ ngoài (lát 2.6); nới quyền xem của Thành viên, Chỉ hỏi (lát 2.1); dời cờ `cho_chu_xem` về `muc_ung_dung` (lát 2.2); thay hai hàm trả trống của cổng một ngăn (Phần 14).
- Không viết lượt tự thử ngăn, không ghi `kiem_ngan` (Phần 14).
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.8 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
