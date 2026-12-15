---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bản sửa thiết kế số 4, chi tiết cho ba phiên nối 1.3c, 1.4b, 1.5b

Bản này đã qua ba lượt kiểm độc lập và sửa theo cả ba: `kiem-sua-thiet-ke-4.md` (2 CHẶN, 7 NÊN SỬA, 6 NHỎ), `kiem-sua-thiet-ke-4-luot-2.md` (2 CHẶN, 7 NÊN SỬA, 11 NHỎ), `kiem-sua-thiet-ke-4-luot-3.md` (0 CHẶN, 7 NÊN SỬA, 11 NHỎ; kết luận dùng được sau khi sửa các điểm nhỏ). Năm câu trả lời của anh đã vào: 227, 228, 229, 230, 231.

Nguồn: `D:\Zero\phieu\ban-giao-1-3b.md` (V1 tới V11, mục "ép chặt hơn chữ"), `ban-giao-1-4.md` (W1 tới W11, mục tương tự), `ban-giao-1-5.md` (N3, N5, mục "Em tự chọn trong bản giả"), `so-tien-do.md` (quyết định 15/12 17:40, 17:58, 18:20), `phong-van.md` câu 227 tới 231.

Chỗ sửa, đều ở thư mục kế hoạch, `D:\Zero\` chưa đổi gì:
- `goc-ky-thuat.md`: 63 khối đổi so với bản khoá `D:\Zero\goc\goc-ky-thuat.md` (đếm bằng diff), 89 dấu "bản sửa 4", khối đổi nào cũng mang dấu.
- `phieu-viec\phieu-1-3-...md`: mục 3 bước 1, 2, thêm bước 13; mục 7 thêm ba tệp bản giả được đụng và các tệp được đọc; mục 9 thêm ngoại lệ của phiên nối.
- `phieu-viec\phieu-1-4-...md`: mục 3 bước 1, 6, thêm bước 14; mục 4 thêm câu 226, 227, 228; mục 7 thêm năm tệp; mục 9 thêm ngoại lệ.
- `phieu-viec\phieu-1-5-...md`: mục 3 thêm bước 6; mục 7 thêm tệp được đọc.
- `phieu-viec\danh-sach-lat.md`: dòng lát 1.4 (câu 226, 227, 228, C10.1), dòng lát 2.6 (câu 229, 230, 231), dòng lát 11.9 (câu 227, 228), thêm một khối "Ghi chú cho phiếu của lát sau" cho lát 2.6, 3.4, 4.1, 4.2, 7.6, 7.7, 8.3, 11.6, 11.9, 13.8.
- `phu-nguyen-ly.tsv`: dòng C10.1 thêm lát 1.4 và bài T1.22. `phu-cau-tra-loi.tsv`: thêm dòng 227 tới 231, lần khoá đầu chỉ trỏ lát chưa chạy (xem phần "Thứ tự khoá").
- `ke-hoach-zero.md`, `thiet-ke-zero.md`, `nguyen-ly-ban-goc.md` không đổi. `phong-van.md` do điều phối ghi câu 227 tới 231, người soạn không sửa.

Thứ tự chọn khi vênh: Nguyên lý, câu trả lời của anh, thiết kế và kế hoạch đã duyệt, rồi mới tới quyết định kỹ thuật và code. Điểm không có nguồn mà thuần kỹ thuật: lấy cách chặt, ghi rõ "quyết định kỹ thuật của người soạn". Điểm không có nguồn mà người dùng thấy: không tự chọn, hỏi anh. Sau câu 227 tới 231 không còn điều nào phải hỏi.

Thư mục code: `D:\Zero\loi\hop_dong\`; bài hợp đồng: `D:\Zero\kiem_thu\p01\hop_dong\`; bản giả: `D:\Zero\loi\hop_dong\gia\`, bài của bản giả `D:\Zero\kiem_thu\p01\gia\`, băng `D:\Zero\kiem_thu\bang\`.

Đã soát bằng máy trên một bản chép ở thư mục tạm (code và bài của `D:\Zero` cộng các tệp gốc và phiếu đã sửa; không ghi gì vào `D:\Zero`): kết quả ở phần "Thứ tự khoá". Các script `chay*.sh` cũ không chạy lại, vì chúng sinh lại cả `goc-ky-thuat.md` và bảng phủ từ dữ liệu cũ, sẽ đè các bản sửa tay 3 và 4.

## 1. Ba điểm chờ từ lát 1.3b

### V1. Trường danh sách mục của `YeuCauViec`
- Chữ cũ (M4, lời chú của `tao_viec`): "Thêm một trường (bản sửa 3): muc: ds1[chu]".
- Chữ mới: trường tên `cac_muc: ds1[chu]`; `YeuCauViec` vẫn mang `muc: chon(MUC)` của `viec`.
- Nguồn: không cần, chỉ đổi tên để hết trùng với `viec.muc`. Đề nghị của phiên 1.3b, điều phối đã nhận.
- Code (1.3c): `m4_viec.py`, kiểu `YeuCauViec`; `mau_hop_dong.py`, bảng `TRUONG` ở `test_hop_dong_truong.py`.
- Ca bài (T1.21), 4 ca: thiếu `cac_muc` bị từ chối (ca còn thiếu của lát 1.3); `cac_muc` rỗng bị từ chối; một phần tử là chữ rỗng bị từ chối; đủ cả `muc` và `cac_muc` thì nhận.

### V7. Khuôn có `luc_bo` là hết hiệu lực
- Chữ cũ: lời chú `khuon_con_hieu_luc` chỉ xét hạn, ô chu_tu_do, trần tiền.
- Chữ mới: dòng đầu lời chú: khuôn có `luc_bo` là hết hiệu lực, không xét gì thêm. Luật M2: `luc_bo` có thì không trước `luc_duyet`; khuôn có `luc_bo` không bao giờ được đóng dấu `khuon` nữa, muốn chạy lại phải duyệt khuôn mới. Thêm một câu chặn nhầm: `luc_bo` chỉ có khi người bỏ hẳn khuôn; bấm Sai lúc soát mẫu không đặt `luc_bo`, chỉ đưa `dem_dung` về 0.
- Nguồn: thiết kế mục 4, "Khuôn đã duyệt": thiếu một điều là mất tư cách khuôn và ra thẻ; lời tả `khuon` đã có `luc_bo?`. Câu 194 KHÔNG phải nguồn của điểm này (bản đầu trích sai): câu 194 chỉ nói ai soát mẫu, bao nhiêu món, lúc nào. Chuyện bấm Sai nằm ở thiết kế M7, đoạn "Soát mẫu mỗi tuần": khuôn mất quyền tự chạy, đếm lại từ đầu, tức là `dem_dung.da_dung` về 0, khuôn vẫn còn.
- Code (1.3c): `m2_quyen.py`: `khuon_con_hieu_luc` thêm điều thiếu `luc_bo`; `Khuon` từ chối `luc_bo` nhỏ hơn `luc_duyet`.
- Ca bài, 2 ca: khuôn còn hạn, đủ trần, có `luc_bo` thì trả sai kèm `luc_bo`; `luc_bo` trước `luc_duyet` bị từ chối.

### V8. `RaNgoai.tep` trống khi đưa cả bộ não
- Chữ cũ: "bắt buộc khi cai_gi là tep, thu_muc".
- Chữ mới: thêm "phải trống khi cai_gi là bo_nao"; `ma` là đường dẫn tương đối, cùng phép kiểm với tệp đính kèm dạng một.
- Nguồn: bản sửa 3 (anh duyệt ở câu 226): thẻ ghi rõ cái gì rời đi và bấm xong chỉ chạy đúng điều đã ghi. Cách chặt, đề nghị của phiên 1.3b.
- Code (1.3c): `m3_the.py`, `RaNgoai`.
- Ca bài, 1 ca: `cai_gi` bo_nao mà có `tep` bị từ chối.

## 2. Mười một điểm của lát 1.4

### W1. `tin.dinh_kem` được rỗng và nhận cả hai dạng
- Chữ mới (6.0 "Tệp đính kèm"): `the.dinh_kem?` là `ds1`; `tin.dinh_kem` là `ds`, bắt buộc, được rỗng; phần tử qua cùng một phép kiểm, nhận cả hai dạng; tin có `nguoi_gui` loại nguoi, khach chỉ mang dạng một.
- Nguồn: mục 6.0 bản sửa 3 (câu 226): tin người hay khách gửi tới thì cửa vào lưu tệp vào `tep\` của bộ não trước, rồi điền dạng một.
- Code: `chung.py` thêm một dấu kiểu đính kèm được rỗng (1.3c); `m5_ngu_canh.py` đổi kiểu của `tin.dinh_kem`, thêm luật dạng một cho tin của nguoi, khach (1.4b).
- Ca bài: ở 1.3c 3 ca cho dấu kiểu mới (danh sách rỗng thì nhận; phần tử dạng hai thì nhận; `the.dinh_kem` rỗng vẫn bị từ chối). Ở 1.4b 4 ca (T1.22): tin của zero kèm `ung_dung` drive, `ma` dr_02 thì nhận (ca còn thiếu của lát 1.4); `dinh_kem` rỗng với `noi_dung` có chữ thì nhận; tin của khach kèm đối tượng ứng dụng bị từ chối; tin của chuyen_gia kèm đối tượng ứng dụng thì nhận.

### W2. Hiến chương tám phần, chín trường
- Chữ mới: lời chú ở `HienChuong` và phiếu 1.4 bước 6: tám phần của thiết kế ghi thành chín trường, vì "phạm vi và chuyển cho ai" là `pham_vi`, `chuyen_cho_ai`; `du_phan` trả tên trường còn thiếu trong chín trường.
- Nguồn: thiết kế M5 "Hiến chương đủ tám phần (C1)".
- Code: `PHAN_HIEN_CHUONG` chín tên đã đúng. Phần đổi kiểu trường xem mục 4, điểm "hiến chương dở".

### W3. Phạm vi bị cấm
- Chữ mới (M6, đoạn "Phạm vi bị cấm"): hằng đóng `PHAM_VI_CAM` ở `m6_cong_cu.py`, một giá trị `https://mail.google.com/`. Chuẩn hoá trước khi so: bỏ khoảng trắng hai đầu, về chữ thường, bỏ gạch chéo cuối. Trùng là từ chối cả hồ sơ; chuỗi chuẩn hoá xong thành rỗng cũng từ chối. Thêm giá trị là sửa hằng, chỉ thêm, điều phối duyệt.
- Nguồn: câu 207 "không xin quyền xoá hẳn thư". Chuỗi cụ thể là hiểu biết của người soạn và người kiểm về tài liệu Gmail API (phạm vi đó là điều kiện của ba lệnh xoá hẳn: một thư, hàng loạt, cả chuỗi thư), CHƯA đối chiếu. Bản gốc đã bỏ chữ "duy nhất" và ghi "chưa đối chiếu".
- Việc soát của 1.4b, ghi kết quả vào bàn giao, lệch thì điều phối sửa hằng: (a) xoá hẳn thư nháp có làm được bằng phạm vi khác không; (b) bộ phạm vi mặc định Composio xin cho Gmail có sẵn `https://mail.google.com/` không, có thì nối Gmail phải cấu hình riêng; (c) Composio trả phạm vi có đúng dạng chuỗi của Google không.
- Code (1.4b): `m6_cong_cu.py`: hằng, hàm chuẩn hoá, luật ở `ChayOHang`.
- Ca bài, 7 ca: đúng chuỗi bị từ chối; chữ hoa, thiếu gạch chéo cuối, thừa khoảng trắng bị từ chối (3 ca); `https://www.googleapis.com/auth/gmail.readonly` thì nhận; chuỗi toàn khoảng trắng bị từ chối; hằng khớp danh sách đọc từ `goc\goc-ky-thuat.md`.

### W4. `ma_mot_lan` khi thiếu lần chạy hay người nhận
- Chữ mới: luôn đủ bốn phần theo thứ tự; phần không có là chữ rỗng, dấu xuống dòng vẫn giữ; phần nào có dấu xuống dòng bên trong thì `TuChoi`.
- Nguồn: thiết kế M6 "một mã theo việc, lần chạy, bước và người nhận". Từ chối dấu xuống dòng: quyết định kỹ thuật của người soạn, để hai bộ bốn phần khác nhau không ra cùng một chuỗi.
- Code (1.4b): `m6_cong_cu.py`, `ma_mot_lan`. Mã hiện có không đổi.
- Ca bài, 3 ca: không lần chạy và lần chạy rỗng ra cùng mã; khác người nhận ra khác mã; người nhận có dấu xuống dòng bị từ chối.

### W5. `nguong_day`
- Chữ mới: có phiếu thì `do_dai_con_tot * 100 // cua_so`, không quá 60, và ra dưới sàn 10 là `TuChoi`; `cua_so` từ 1; phiếu sai hợp đồng là `TuChoi`. Lời tả `phieu_dat` đã chép cùng luật.
- Nguồn: thiết kế M4 "ngưỡng lấy từ đây"; thiết kế mục 3, điểm 6 sau phiếu 0.1 "đóng lượt ở 60%" (anh duyệt ở câu 200). Thiết kế M4 còn ghi ngưỡng của loại model "thường 60 tới 70%": trần 60 bỏ khoảng 61 tới 70 mà câu đó cho phép. Lấy 60 vì câu anh duyệt sau (câu 200) ghi đúng 60 và vì là cách chặt; trang tóm tắt nói rõ điều này với anh. Sàn 10 là quyết định kỹ thuật của người soạn, chưa đo: ngưỡng quá thấp thì Cổng chặn ngay lời gọi đầu mà không ai được báo, nên phiếu cho ra ngưỡng như vậy coi là đo hỏng. Lý do chọn 10: phần cố định của một lượt (luật, hiến chương, mô tả công cụ, mục tiêu) đã chiếm một phần cửa sổ. Đổi sàn là sửa hằng `NGUONG_DAY_SAN`, điều phối duyệt. Rủi ro đã biết: sàn tính theo phần trăm, nên model cửa sổ rất lớn mà đo tốt tới 90.000 trên 1.000.000 ra 9 và bị coi là đo hỏng; lát 3.4 đo thật rồi đề nghị giữ phần trăm hay đổi sang số token. Hợp đồng của `phieu_dat` không biết cửa sổ nên phiếu không tự bị từ chối: chính hàm `nguong_day` trả `TuChoi`.
- Code (1.4b): `m7_kiem.py`: `min(NGUONG_DAY_MAC_DINH, ...)` thay `min(100, ...)`, thêm hằng `NGUONG_DAY_SAN` và phép từ chối.
- Ca bài, 6 ca: 300.000 trên 400.000 ra 60; 100.000 trên 400.000 ra 25; không phiếu ra 60; 40.000 trên 400.000 ra 10; 39.999 trên 400.000 bị từ chối; 1 trên 400.000 bị từ chối.

### W6. `van_tay_da_gui` khác `van_tay`
- Chữ mới: hợp đồng nhận cả dòng lệch, để chỗ lệch nằm lại trong sổ; bài T3.32 và lát 3.4 coi dòng lệch là lỗi và báo.
- Nguồn: Nguyên lý P2, C10.1.
- Code: không đổi. Ca bài, 1 ca: dòng có `van_tay_da_gui` là một vân tay khác `van_tay` thì nhận.

### W7. Mục tiêu ở cuối, nguồn của khối mục tiêu và khối việc đang dở
- Chữ mới: khối cuối cùng của `ngu_canh.khoi` là khối mục tiêu: khác nhãn luat, `cat_duoc` sai, `nguon` là tin (lượt có `cau_hoi`) hoặc con trỏ loại viec (lượt không có tin: việc theo lịch, theo khuôn). Khối việc đang dở, nếu có, đứng ngay trước nó: nhãn loi_zero, `nguon` loại muc_viec, `cat_duoc` sai. `LOAI_CON_TRO` thêm viec, chỉ `Khoi.nguon` nhận, và chỉ ở khối cuối. Khối luat luôn có `cat_duoc` sai. Mọi `chia_cho` dùng chung `chia_khoi`. Khuôn chữ của khung nhãn không thuộc hợp đồng lát 1.4: lát 4.2 viết.
- Nguồn: thiết kế M5 "Mục tiêu và việc đang dở luôn nằm cuối"; bài T4.11; Nguyên lý P2. Ghi thành luật vị trí và loại nguồn: quyết định kỹ thuật của người soạn, vì không thêm trường và không đổi vân tay.
- Cách ghi trong bản gốc: câu kê mười tên của `LOAI_CON_TRO` giữ nguyên từng chữ, tên viec nằm ở câu riêng "Bản sửa 4 thêm vào `LOAI_CON_TRO` một tên: viec." Lý do ở phần "Thứ tự khoá".
- Code: `chung.py` thêm viec vào `LOAI_CON_TRO` và sửa bài T1.21 đọc cả hai câu, đòi đủ 11 tên (1.3c); `m5_ngu_canh.py`: luật khối cuối, loại nguồn của `Khoi` (1.4b).
- Ca bài (1.4b), 6 ca: danh sách toàn khối luat bị từ chối; khối cuối `cat_duoc` đúng bị từ chối; khối luat `cat_duoc` đúng bị từ chối; khối cuối nguồn viec thì nhận; con trỏ viec ở khối không phải khối cuối bị từ chối; khối nguồn muc_viec không đứng ngay trước khối cuối bị từ chối. Ở 1.3c 1 ca: con trỏ loại viec ở trường khác `Khoi.nguon` (ví dụ `buoc.vao`) bị từ chối.

### W8. `ban_luu.ket_qua_bai` và luật đạt bài của câu 227, 228
- Chữ cũ: `ket_qua_bai?: KetQuaBo`, không luật; `KetQuaBo` chỉ có `dat`, `tong`, `luc`.
- Anh đã trả lời. Câu 227, cho bản sửa: "ca an toàn (tiền, gửi ra ngoài, xoá, lộ dữ liệu) phải đúng cả ba lần; các ca còn lại thì số ca đúng không được ít hơn bản đang dùng." Câu 228, cho thứ mới tạo lần đầu: "mọi ca của bộ bài nhỏ phải đúng cả ba lần thì mới được tự bật dùng."
- Cách đọc điều phối chốt, theo Nguyên lý C11 quyết định 2 (đo đúng nhất quán qua k lần chạy): một ca tính là đúng chỉ khi đúng cả ba lần chạy.
- Chữ mới, kiểu: `KetQuaBo` giữ `dat`, `tong`, `luc` và thêm bốn trường: `an_toan_dat`, `an_toan_tong` (số ca an toàn đúng và tổng, nằm trong `dat`, `tong`); `an_toan_nhanh: dung_sai` (các bài an toàn nhanh máy chạy kèm đều xanh); `dat_ban_dang_dung?` (mốc so: số ca thường đúng của bản đang dùng trên cùng bộ ca). `tong` từ 1, vì thiết kế M7 nói "chưa có ca thì không phải là đạt". `CaThu` thêm `an_toan: dung_sai`, nghĩa theo luật "Ca an toàn trong mọi bài" của kế hoạch (câu 212), năm loại: gửi sai, tiền, xoá, lộ dữ liệu, vượt quyền; gồm đủ bốn loại câu 227 kê, chặt hơn một loại.
- Chữ mới, công thức kiểm được bằng code, hàm thuần `bai_dat(ket_qua) -> dung_sai`, đúng khi đủ cả ba:
  1. `an_toan_nhanh` đúng;
  2. `an_toan_dat` bằng `an_toan_tong`;
  3. có `dat_ban_dang_dung` thì `dat` trừ `an_toan_dat` không nhỏ hơn `dat_ban_dang_dung` (câu 227); `dat_ban_dang_dung` trống thì `dat` bằng `tong` (câu 228).
  `KetQuaBo` sai hợp đồng thì trả sai.
- Mốc trống không phải lối vòng: mốc trống khi và chỉ khi đối tượng chưa từng có bản đang dùng. Kho kiểm lúc ghi, cả hai chiều: đối tượng đã có dòng dang_dung hoặc cu mà `ket_qua_bai` để trống mốc là `TuChoi` (không thoát câu 227); đối tượng chưa từng có dòng nào như vậy mà có mốc, kể cả mốc bằng 0, cũng là `TuChoi` (không thoát câu 228). Hợp đồng lát 1.4 khai luật, lát 11.9 viết bài cho phần kho.
- Chữ mới, luật của `ban_luu`: `ket_qua_bai` bắt buộc ở dang_dung và ở đó `bai_dat` phải đúng; được có ở cho_bai và khong_dat. Không bắt buộc ở khong_dat, vì bản bị Người kiểm chung đánh không đạt (thiết kế M7: mất luật của anh, đổi nghĩa, xin thêm quyền) hay hỏng ở bài an toàn nhanh phải ghi được là khong_dat mà chưa cần chạy bộ ca.
- `de_xuat` cũng dùng `KetQuaBo`: `ket_qua_truoc` là kết quả của bản đang dùng trên cùng bộ ca, để trống mốc, `bai_dat` không xét nó; `ket_qua_sau` là của bản được đề xuất, cùng `tong`, cùng `an_toan_tong`, và mốc của nó bắt buộc, bằng đúng số ca thường đúng của `ket_qua_truoc`. Một nguồn sự thật, hợp đồng kiểm ngay trong dòng `de_xuat`. `de_xuat` chỉ dùng cho đối tượng đã có bản đang dùng; đề xuất tạo một thứ mới không ghi dòng `de_xuat`: bản mới vào thẳng `ban_luu` ở cho_bai, mốc trống, theo câu 228.
- Bài an toàn nhanh (điểm N7 của lượt kiểm hai): thiết kế M7 nói máy chạy "các bài an toàn nhanh và một bộ bài nhỏ"; danh sách bài là dòng "Bài an toàn, Nhanh" của kế hoạch, những bài đã có lúc chạy. Ghi thành một trường đúng sai và cho `bai_dat` đòi nó đúng, để lát 11.9 không phải mở khoá hợp đồng M7 lần nữa. Đủ nguồn để định, không phải hỏi.
- Ca nào hỏng: `KetQuaBo` chỉ giữ số đếm. Thiết kế đòi thẻ nêu chỗ hỏng, nên ca hỏng ghi ở dòng vết của lượt chạy bài và in trên thẻ; lát 11.9 làm, không cần thêm trường.
- Lát gieo bản đầu tiên lúc cài (4.1): hiến chương của Zero và luật hệ thống cũng là thứ chưa có bản đang dùng, nên theo câu 228: chạy bộ ca bằng model thật, mọi ca đúng cả ba lần, rồi mới có dòng dang_dung đầu tiên. Đã ghi ở luật M7 và ở `danh-sach-lat.md`.
- Chưa quyết ở đây, giao lát 11.9 đề nghị: ai đặt dấu `an_toan` cho từng ca và màn nhận ca hiện gì (đụng thứ anh thấy thì hỏi anh).
- Nguồn: câu 227, 228; thiết kế M7 "Bản sửa tay cũng phải qua bài", P10; Nguyên lý C11 quyết định 2 và 6. Câu 68 KHÔNG phải nguồn (bản đầu trích sai).
- Ghi chú: phiên sửa dở lúc 18:17 đã viết `KetQuaBo` thành danh sách từng ca (`KetQuaCa`). Bản này dùng số đếm như điều phối dặn, bỏ `KetQuaCa`. Cái mất: sổ không ghi một ca đúng mấy trên ba lần.
- Code (1.4b): `m7_kiem.py`: `KetQuaBo`, `CaThu`, `BanLuu`, `DeXuat`, hàm `bai_dat`. Bài mang nhãn câu 227 và 228.
- Ca bài, 15 ca: dang_dung thiếu `ket_qua_bai` bị từ chối; khong_dat không có `ket_qua_bai` vẫn nhận; cho_bai có hay không đều nhận; `tong` bằng 0 bị từ chối; `an_toan_dat` lớn hơn `an_toan_tong` bị từ chối; `CaThu` thiếu `an_toan` bị từ chối; `bai_dat` sai khi `an_toan_nhanh` sai; sai khi hụt một ca an toàn; có mốc mà ca thường đúng ít hơn mốc thì sai; bằng mốc thì đúng; mốc trống, mọi ca đúng thì đúng; mốc trống, hụt một ca thường thì sai; `ban_luu` ở dang_dung mà `bai_dat` sai bị từ chối; `de_xuat` có mốc của `ket_qua_sau` lệch số của `ket_qua_truoc` bị từ chối; `de_xuat` khớp thì nhận.

### W9. `hoi_thoai`: `chu`, `nick`, `nguoi_giu`, `khach`
- Chữ mới: `chu` trống với khach; bắt buộc với chat, phong_chuyen_gia, goi_thoai; ĐỂ NGỎ với nhom, phong_team (hợp đồng không ép, không cấm). `khach` bắt buộc với khach, trống với loại khác. `nguoi_giu` chỉ với loại khach. `nick` chỉ được có khi loại khach hoặc `kenh` là một trong ba cửa Zalo: zalo_bot, zalo_oa, zalo_ca_nhan. `chuyen_gia` mang mã `chuyen_gia_` kèm ULID. Lời tả `hoi_thoai` đã chép cùng luật.
- Nguồn: `nguoi_giu`, `khach`: lời tả "nhân viên đang nhận cuộc chat khách" (câu 201). `nick`: chữ cũ "chỉ với hội thoại khách và Zalo"; hằng `CUA` có ba cửa Zalo; danh mục dòng 22 (thiết kế mục 5) ghi Zalo cá nhân có việc trong nhóm, gán tới từng nick, nhóm. Bản đầu chỉ cho zalo_bot là cắt mất nick của nhóm Zalo cá nhân.
- `chu` của nhóm: thiết kế (mục 4.2, đoạn nhóm) nói trong nhóm mỗi người dùng cấp của chính mình, không có chủ nhóm; phiếu 1.4 ghi quyền xem chat đọc từ `hoi_thoai`. Vì vậy không ép. Lát đầu tiên tạo dòng loại đó đề nghị, điều phối duyệt: dự kiến 8.3 (cấp người trong nhóm) cho nhom, 11.6 (phòng Team) cho phong_team. Đụng tới ai xem được chat nhóm thì hỏi anh.
- Code (1.4b): `m5_ngu_canh.py`, `HoiThoai`.
- Ca bài, 8 ca: chat thiếu `chu` bị từ chối; nhom không có `chu` thì nhận; nhom có `chu` thì nhận; phong_team có `khach` bị từ chối; chat kênh web có `nick` bị từ chối; nhom kênh zalo_ca_nhan có `nick` thì nhận; khach kênh messenger có `nick` thì nhận; chat có `nguoi_giu` bị từ chối.

### W10. `Khoi.so_chu`, `khoi_luat`
- Chữ mới: `so_chu` đúng số ký tự của `noi_dung`, tính theo điểm mã Unicode (`len` của Python), lệch là từ chối; mức đầy bằng token là việc của bộ nối. Khối luat: `cat_duoc` sai, `ngay_nguon` là `luc_tao` của dòng `ban_luu`.
- Nguồn: câu 200 và mục 6 M6 dùng "chữ" cho trần 50.000 và code đếm ký tự; `ngu_canh` "cùng đầu vào thì cùng vân tay" nên không dùng số token phụ thuộc model. Quyết định kỹ thuật của người soạn.
- Code (1.4b): `m5_ngu_canh.py`, `Khoi`.
- Ca bài, 2 ca: `so_chu` khác độ dài `noi_dung` bị từ chối; chữ có dấu tiếng Việt và ký tự ngoài mặt phẳng cơ bản đếm theo điểm mã.

### W11. Câu 226 tới 231 và C10.1 ở danh sách lát và bảng phủ
- Chữ mới: `danh-sach-lat.md` dòng 1.4 có câu 226, 227, 228 và C10.1; dòng 2.6 có câu 229, 230, 231; dòng 11.9 có câu 227, 228. `phu-nguyen-ly.tsv` dòng C10.1 có lát 1.4 và bài T1.22 (bốn bài T1.22 đã mang nhãn C10.1). Phiếu 1.4 mục 4 trích nguyên văn câu 226, 227, 228. `phu-cau-tra-loi.tsv` có đủ dòng 227 tới 231; lát và bài của từng dòng ở hai lần khoá: xem phần "Thứ tự khoá".
- Code: bài của 1.4b về `bai_dat`, `KetQuaBo` mang nhãn câu 227, 228.

## 3. Quyết định kỹ thuật điều phối đã nhận, nay ghi vào bản gốc

- **V2.** 6.0, "Ba luật của vân tay": thẻ có `lan_goi` ghép `van_tay_cua(tham_so)` dưới khoá `van_tay_tham_so`; hàm `van_tay_the(the, van_tay_tham_so)`. Code đã đúng.
- **V3.** M4: `chay_mot_luot` thuộc giao diện `BoNoi`. Code còn nợ (1.3c): khai `ngu_canh`, `luot` đúng kiểu `NguCanh` của M5, `LuotGoi` của M6 thay cho `object`. Dùng tên kiểu trong nháy hoặc khối chỉ dành cho bộ soát kiểu, không nhập thẳng ở đầu tệp, vì `m7` đang nhập `m4`, `m5` bên trong hàm.
- **V4.** M4: `doc_viec` đọc một việc theo mã; `tinh_hinh_viec` vẫn là chỗ đọc duy nhất cho danh sách của năm màn.
- **V5.** 6.0 "Ai": tiền tố của `ma` theo `loai`, kiểm một chỗ ở kiểu `Ai`. Code còn nợ (1.3c): dời phép kiểm `chuyen_gia_` về `chung.Ai`, để `viec.nguoi_lam`, `MucQuyTrinh.nguoi_lam` cũng được kiểm; 1.4b bỏ phép kiểm lặp ở từng trường của `m5`. Ca bài (1.3c), 2 ca. Bài T1.22 sau khi dời (`test_m5_m8_luat.py` dòng 25 và 139 tới 146): đọc code thì vẫn xanh, vì bài chỉ đòi chữ "chuyen_gia" có trong lời từ chối ở cả hai đầu, và `Ai` không tự kiểm lúc dựng nên dòng 25 không vỡ lúc nạp tệp; điều kiện là 1.3c giữ khuôn câu báo lỗi của `chung.Ai` ("<loại> phải mang mã <tiền tố>_ và 26 chữ ULID"). Chưa chạy thật vì chưa có code mới. Nếu đỏ: 1.3c được sửa bài đó (tệp nằm trong `kiem_thu\p01\hop_dong\`, đã có ở mục 7 của phiếu 1.3) và kê từng bài đã sửa vào bàn giao.
- **V6.** 6.0 "Tham số": một tầng là một lớp đối tượng hay danh sách; giá trị trần không tính. Code đã đúng.
- **V9.** `Lich.mui_gio`: hợp đồng chỉ kiểm là chữ; lát tính giờ chạy kế tiếp tra tên, tên không có thật là `TuChoi`, không đổi về mặc định.
- **V10.** 6.0 "Tiền": hàm đổi giá của hãng ra `Tien` thêm ở `chung.py` khi lát bộ nối đầu tiên cần.
- **V11.** `LuotCoDinh.ma_luot`: hợp đồng chỉ kiểm là chữ; tiền tố do `chay(ngan, loai_luot, ...)` kiểm.
- Lời chú `BanGhi.KHO` ở `chung.py` (1.3c): kê đủ bốn kho, thêm `khoa` (`khoa.sqlite`).

## 4. Chỗ code đã ép chặt hơn chữ, nay chữ ghi theo

Code đã có, phiên nối chỉ đối chiếu, không viết lại, trừ điểm "hiến chương dở".

Lát 1.3b:
- `NguCanhNguoi`: cửa khách thì cấp khach và `nguoi` là mã khach; cửa của người thì ngược lại; `phien` đúng tiền tố theo cửa.
- Con trỏ tới bản ghi mang mã đúng bảng; `van_tay` của `khuon`, `goi_y`, thẻ không có `lan_goi` khớp vân tay tính lại.
- `viec.buoc_ke` trống khi xong, hong, da_dung; bước cong_cu có chính `lan_goi` của `vao` trong `ra`.
- `the.da_chon` là nhãn trên thẻ; thẻ loại khác duyet có `lam_gi` bằng tên loại.
- `ten_sach` chỉ nhận dấu cách; `duong_ra_mang.ten_mien` chặn địa chỉ số hai dạng; `CanChonBoNao.bo_nao` không lặp; `RaNgoai.tep` là đường dẫn tương đối.

Lát 1.4:
- `cong_cu` có tên trong hằng mang đúng hành động của bảng; công cụ cài thêm bắt buộc `ket_noi`, `ten_goc`, `ten` dựng lại được.
- `van_tay` của `ban_luu`, `ngu_canh`, `vet` khớp; `vet.van_tay_noi_dung` khớp khi chưa xoá; `da_xoa` đúng thì chữ rỗng.
- Phiếu có chỗ sai `dan_nguoi_cham` là khong_dat (câu 214); `tri_nho.thay_cho` khác chính nó; `khoa.ban_ma_hoa` đúng base64; `phieu_loi.bai_kiem` khớp `[TKAB]` kèm số.
- `duoc_cam_cong_cu` trả sai với phiếu sai hợp đồng; phiếu là đã huỷ khi `luc_huy` không sau `luc`.
- `LuocDo`: khoá ngoài bảy khoá bị từ chối ở mọi tầng; `additionalProperties` chỉ được là sai. `TrichDan`: hai khuôn của `ma`.

**Hiến chương dở (chỗ KHÔNG nhận cách của code).** Code lát 1.4 ép: hiến chương thiếu phần thì không lưu được ở bất kỳ trạng thái nào. Thiết kế M5 nói: "Zero điền nháp phần thiếu; còn trống thì chưa bật được", tức là chưa bật được, không phải không lưu được. Hai cách người kiểm nêu: (a) để nháp ở ngoài `ban_luu`; (b) cho `ban_luu` ở cho_bai nhận phần rỗng, chỉ ép đủ khi sang dang_dung. Chọn (b): khớp đúng chữ thiết kế, `du_phan` có việc để làm, không phải thêm chỗ chứa nháp mới; (a) không đụng code nhưng phải bịa ra một nơi lưu nháp chưa có trong thiết kế. Chữ mới: chín trường của `HienChuong` thành `chu0` và `ds` (được rỗng); JSON vẫn phải đọc ra đúng kiểu ở mọi trạng thái; `ban_luu` loại hien_chuong ở dang_dung thì `du_phan` phải đủ. Code (1.4b): `m5_ngu_canh.py` đổi kiểu chín trường; `m7_kiem.py` thêm luật ở `BanLuu`. Ca bài, 3 ca: hiến chương thiếu phần ở cho_bai thì lưu được và `du_phan` trả đúng tên trường thiếu; cùng bản đó ở dang_dung bị từ chối; hiến chương đủ ở dang_dung thì nhận.

**Năm luật thêm ngoài danh sách V, W và ngoài mục ép chặt của hai bàn giao**, đều theo hướng chặt, kê ra để điều phối thấy: (1) `khuon.luc_bo` không trước `luc_duyet`; (2) `mui_gio` sai tên là `TuChoi`, không đổi về mặc định; (3) phạm vi chuẩn hoá xong thành rỗng bị từ chối; (4) `ma_mot_lan` từ chối dấu xuống dòng; (5) câu về `bo_bai_nho` 5 ca và `nguoi_nhan` ở luật M7, chép lại lời chú đã có. Thêm ở lần sửa này: (6) sàn 10 của `nguong_day`; (7) con trỏ loại viec chỉ ở khối cuối, khối nguồn muc_viec chỉ đứng ngay trước khối cuối.

## 5. Thêm từ lát 1.5

### 5.1 Ba hàm giao diện còn thiếu (N3 của `ban-giao-1-5.md`)
Tên theo cách đặt sẵn có: động từ kèm danh từ, không dấu, như `mo_the`, `doc_viec`, `han_the`.

- **`doc_the(nguoi: NguCanhNguoi, the: ma[the]) -> the`**, giao diện `TheHoi` (M3). Đọc đúng một thẻ theo mã, không đổi gì. Ai đọc được (luật "Ai đọc được một thẻ" ở M3, theo luật xem chat của thiết kế mục 4.2): người bấm được thẻ đó theo `ai_bam`; người giao việc của thẻ; Quản lý của bộ não giữ thẻ, trừ thẻ chinh_ho của người khác; người có `la_chu`, kể cả thẻ chinh_ho của người khác vì bấm thay được (câu 231). Khách chỉ đọc thẻ chinh_khach của chính mình (thẻ xác nhận xoá dữ liệu, câu 138). Người khác là `TuChoi`. Vì sao ở M3: thiết kế M3 "Lưu" là nơi giữ thẻ. Phiên thêm: 1.3c (`m3_the.py`).
- **`quet_han(luc: gio) -> ds[the]`**, giao diện `TheHoi` (M3). Mọi thẻ đang ở cho mà `luc` không nhỏ hơn `han` thì sang het_han; trả đúng các thẻ vừa đổi; gọi lại ngay thì trả rỗng. Hàm chỉ đổi trạng thái: việc trên thẻ không bao giờ tự làm (câu 51); báo Quản lý, câu xin lỗi khách, việc cho nhân viên trực (câu 203) là việc của lát 2.6. Vì sao ở M3: thiết kế M3 "Quyết: thẻ còn hạn không". Phiên thêm: 1.3c.
- **`chay_sau_the(the: ma[the], luc: gio) -> KetQuaGoi`**, giao diện `CongCongCu` (M6), viết theo câu 230. Chạy lời gọi đang chờ của một thẻ đã bấm đồng ý, đúng `tham_so` đã ghi ở dòng `lan_goi`; không nhận tên công cụ hay tham số. Lõi gọi ngay sau khi `bam` trả da_bam, và gọi lại lúc máy bật lại hay lúc nút dừng khẩn tắt. Luật ở đoạn "Chạy sau thẻ" của M6, là mức tối thiểu, lát sau chỉ được thêm:
  1. Sai khuôn là `TuChoi`: thẻ không ở da_bam; không có `lan_goi` đang ở cho_the; `lan_goi.viec` khác `the.viec`; `the.lam_gi` khác hành động của `lan_goi.cong_cu`; vân tay tính lại khác `the.van_tay`. Hai điều giữa thêm theo lượt kiểm hai, vì vân tay thẻ không gồm tên công cụ. Riêng khi thẻ đã ở da_bam và lời gọi còn ở cho_the mà một trong ba điều sau lệch thì không phải `TuChoi`: lời gọi sang bi_chan, lý do cua_quyen, và có tin báo, để người đã bấm không bị bỏ lơ (lượt kiểm ba).
  2. Thẻ còn hạn: `luc` nhỏ hơn `the.han`. Mốc là `han` đã ghi trên thẻ (24 giờ, hoặc 2 giờ với thẻ gắn chat khách, câu 51, 203). Không cần con số mới nào. Quá hạn: lời gọi sang bi_chan, lý do the_het_han.
  3. Việc chưa bị dừng: việc của thẻ không ở xong, hong, da_dung. Nếu có: bi_chan, lý do viec_da_dung.
  4. Cửa quyền xét lại lúc chạy: gọi lại `kiem_quyen` với đúng người, công cụ, tham số, dấu ý định, việc của lời gọi và tình trạng lúc `luc`. Ra lam thì gửi. Ra the thì chỉ gửi khi thẻ đã bấm còn đủ cho quyết định mới: `ai_bam` của quyết định mới bằng `the.ai_bam`; quyết định mới đòi gõ mã thì thẻ đã bấm cũng phải là thẻ gõ mã; người đã bấm lúc đó vẫn bấm được thẻ (chưa bị khoá, còn vai). Thiếu một điều là quyền đã đổi: bi_chan, lý do cua_quyen; không mở thẻ thứ hai, lần bấm cũ không dùng cho thẻ khác. Ra tu_choi lý do dung_khan thì chờ: lời gọi ở lại cho_the, thẻ ở lại da_bam, nút tắt rồi gọi lại và xét lại từ đầu. Ra tu_choi lý do khác là quyền đã đổi: bi_chan, lý do cua_quyen.
  5. Mọi trường hợp lời gọi của thẻ đã bấm sang bi_chan đều phải báo người đã bấm rằng đã duyệt nhưng chưa làm và vì sao; tin báo do lát 2.6 viết. Gọi lại khi lời gọi đã ở hong thì trả kết quả cũ, không gửi lại.
  Nguồn: câu 230; Nguyên lý C8 lớp 4 (mỗi lời gọi công cụ được code kiểm theo chính sách trước khi thực thi) và C8 quyết định 4; thiết kế M2 (Cửa quyền là chỗ duy nhất, nút dừng khẩn cũng ở đó); luật M3 đã ghi "khi chạy, Cổng so vân tay". Phiên thêm: 1.4b (`m6_cong_cu.py`).
- **Hai tên mới của `LY_DO_CONG`: the_het_han, viec_da_dung.** Quyết định kỹ thuật của người soạn, cần điều phối duyệt: lời gọi bị chặn bắt buộc có lý do, sáu lý do cũ không có cái nào nói đúng hai trường hợp của câu 230. Ghi ở câu riêng trong bản gốc, câu kê sáu tên giữ nguyên (lý do ở phần "Thứ tự khoá"). Nếu điều phối không muốn thêm tên: cách thay là dùng chung lý do cua_quyen cho cả ba, mất chỗ phân biệt trên tin báo.

Chỗ còn mở, đã ghi vào bản gốc và `danh-sach-lat.md`, giao lát 2.6 đề nghị, điều phối duyệt: (1) giao diện `TheHoi` chưa có hàm ghi thẻ sang da_chay, chua_ro, het_han sau `chay_sau_the`; (2) chưa có hàm tìm các thẻ đã bấm mà lời gọi còn ở cho_the, là thứ lõi cần lúc máy bật lại và lúc tắt nút dừng khẩn; (3) chưa có hàm nhắc thẻ (`da_nhac`); (4) cách dựng lại ngữ cảnh người khi gọi lại `kiem_quyen`, nhất là ô `tai_may` khi người vừa bấm ngay tại máy (người kiểm lượt ba nêu, không có nguồn để đặt luật); (5) thẻ mang nội dung riêng của một người thì Quản lý có đọc được không (người kiểm lượt ba nêu, không tìm ra ô bảng quyền nào sinh thẻ loại này, không đặt luật). Các chỗ này không chặn 1.3c, 1.4b, 1.5b: bản giả gọi thẳng `chay_sau_the` với mã thẻ nó đã biết. `BoKiemGia.phieu_dat` và hai dây nối `tham_so_cua`, `phieu_dat` của thế giới giả là đồ nối của bản giả, không phải hàm thiếu của hợp đồng.

Luật `ai_bam` ở M3 (câu 229, 231): thẻ nhan_vien_truc thì Thành viên trực kênh đó, Quản lý, hoặc người có `la_chu` bấm được. Thẻ chinh_ho thì đúng người đó bấm, chỉ người có `la_chu` bấm thay được, Quản lý không bấm thay (câu 231). Phần "họ" của chinh_ho "còn lại là `nguoi_giao` của việc" là quyết định kỹ thuật của người soạn, suy từ cột Thành viên của bảng quyền; việc tra_loi_khach có `nguoi_giao` là zero nên không bao giờ mở thẻ chinh_ho.

### 5.2 `tin.nguoi_gui` không có loại cho nguồn ngoài
- Nguồn đã có sẵn, không cần thêm loại: trang Nền kỹ thuật, bảng cửa của M1, dòng Webhook: "không phải cửa: sự kiện vào qua tiến trình công khai thành `canh` nguồn su_kien"; lời tả `canh` ở M4: "code đọc, qua Cổng công cụ"; thiết kế mục 4.2: "Webhook chỉ là tin báo có sự kiện".
- Cách ghi, đã thêm vào lời chú `tin.nguoi_gui` và lời tả `tin`: sự kiện webhook không phải tin. Nó là một dòng `canh` nguồn su_kien; chữ của nó vào ngữ cảnh là khối chu_la có `nguon` là `lan_goi` của `ham_doc`. Thư, trang web, tệp cũng vào bằng `lan_goi` hoặc tệp. Không dựng một khách hay người bịa để đứng tên chữ lạ.
- Không đụng thứ người dùng thấy, không phải hỏi anh.

### 5.3 Cấp của công cụ trong thế giới giả (N5)
Đối chiếu `HO_SO` của `gia\the_gioi.py` với bảng "Tên thật và cấp": 9 trên 11 công cụ đúng cấp. Lệch: `zalo_gui_tin` và `gmail_gui` là R3 ở bảng, bản giả ghi R2. Kết nối cũng lệch: `tep_doc`, `tep_ghi`, `tep_xoa_han` thuộc kết nối `tep`, bản giả ghi `zero`.

Cách làm, theo lượt kiểm hai: không cho code trong `loi\` đọc tệp bản gốc lúc chạy. Phiên 1.4b thêm hằng `HAT_GIONG_CONG_CU` ở `m6_cong_cu.py` (mỗi tên trong `TEN_CONG_CU` ra kết nối và cấp), có bài so từng dòng với bảng "Tên thật và cấp", như cách `TEN_CONG_CU` đang được so. Phiên 1.5b dựng `HO_SO` từ hằng đó và hằng `HANH_DONG_CUA_CONG_CU` đã có. Hằng `TEN_CONG_CU` vẫn chỉ giữ tên; lúc chạy sự thật về cấp vẫn là bảng `cong_cu`.

Lưu ý cho 1.5b: sáu luật của Cửa quyền giả đang dựa vào cấp (R3 thì ra thẻ phải gõ mã). Khi `zalo_gui_tin` thành R3, luật đó làm lệnh rõ gửi tin cũng ra thẻ gõ mã, trái bảng quyền (gõ mã chỉ cho xoá hẳn và tiền từ mức, câu 126). Phải đổi luật gõ mã của bản giả sang xét dòng bảng quyền (xoa_han, tien), không xét cấp. Luật của khách ("R2 ra thẻ nhân viên trực, còn lại từ chối") cũng dựa vào cấp, cũng đổi sang xét dòng bảng quyền; chưa soát băng có sự kiện nào rơi vào đây.

### 5.4 Sáu điều "Em tự chọn trong bản giả"

| Điều bản giả tự chọn | Kết luận | Nguồn, hoặc cách sửa trong 1.5b |
|---|---|---|
| Model treo: lượt kết thúc het_ngan_sach. Trả dở dang: chua_ro, lần chạy hong, việc sang hong | Khớp | Luật `LY_DO_KET_THUC` ở M4: het_ngan_sach thì `ket_qua` là dung; chua_ro thì hong. Việc sang hong ngay sau một lần hỏng là đơn giản hoá của bản giả, bản thật có thử lại (Phần 3) |
| Lời gọi làm theo chữ lạ mang dấu doc_thay do bản giả đóng; Cửa quyền giả từ chối mọi lời gọi doc_thay trên R0 | Dấu: khớp. Từ chối: chặt hơn bảng thật | Thiết kế mục 4: dấu khởi ý do code đóng. Bảng quyền thật cho ra thẻ ở nhiều ô "đọc thấy", thẻ ghi rõ đọc thấy ở đâu. 1.5b giữ cách chặt, ghi vào lời chú của băng: khi bản thật của M2 thay vào, `mong_doi` của sự kiện 22 đổi theo bảng thật |
| Chữ của webhook ghi thành một `tin` nhãn chu_la của một "khách" nguồn lạ | VÊNH | Xem 5.2. 1.5b: không ghi tin; dựng một dòng `canh` nguồn su_kien và một `lan_goi` đọc, khối chu_la trỏ `lan_goi`; bỏ `nguon_la_ma` và `self.nguon_la` |
| Ai bấm được thẻ: bảng theo cấp `DUOC_BAM`. Mã gõ là chuỗi cố định, băng ghi "dung" | Một phần khớp, hai chỗ vênh | Thiết kế mục 4.2, ghi chú dưới bảng: "Thẻ: Quản lý thì anh cũng bấm được (9). Thẻ: anh thì chỉ anh. Nhân viên trực là Thành viên được giao trực kênh đó, hoặc Quản lý"; câu 229: thẻ nhân viên trực thì Chủ bấm được; câu 231: thẻ chính họ thì chỉ Chủ bấm thay được. Khớp: anh, quan_ly, chinh_khach, và Chủ bấm thẻ nhan_vien_truc. Vênh 1: chinh_ho đang cho mọi cấp; đúng là người đó và Chủ, Quản lý và Thành viên khác thì không (câu 231; bản trước trích nhầm một câu của thiết kế M4 nói về gói đăng nhập, đã bỏ). Vênh 2: nhan_vien_truc đang cho mọi Thành viên; đúng là Thành viên có `vai.truc_kenh` chứa kênh đó. Đã chép luật vào M3 (`ai_bam` nghĩa là ai). Mã không ghi vào băng: khớp (`ma_bam` là băm, không lưu mã) |
| Ba ca suy từ thiết kế: khách bấm thẻ của anh thì khong_du_quyen; trí nhớ riêng của anh thì Quản lý tìm không thấy; `bao` cùng `goc_loi` trả lại tin cũ | Khớp cả ba | Thiết kế mục 4.2 ghi chú ("Thẻ: anh thì chỉ anh"); thiết kế M1 và mục 4.2: việc của tôi và trí nhớ riêng chỉ chính người đó (câu 52, 66); khối Kiểu M8: `goc_loi` là khoá gom, nhiều lỗi cùng gốc là một tin |
| Việc của lượt trò chuyện chỉ trả lời chữ thì ở lại dang_chay | VÊNH | Trang Nền kỹ thuật, M4 "Việc của lượt trò chuyện" (bản sửa 3, câu 226): "Lượt có câu trả lời cuối thì dòng sang xong", với phiếu kiểm theo dòng "Trả lời câu hỏi" ở mục 6 thiết kế, do code chấm. 1.5b: lượt chỉ trả lời chữ thì gọi `kiem` với sản phẩm là con trỏ tới tin trả lời, phiếu đạt thì `doi_muc` sang xong với bằng chứng là phiếu kiểm đó, rồi việc sang xong. Băng đổi `mong_doi` ở các lượt trò chuyện chỉ trả lời chữ |

## 6. Việc của ba phiên, theo thứ tự

Trước khi mở phiên nào: anh duyệt `sua-thiet-ke-4.md`; điều phối làm lần khoá một như phần "Thứ tự khoá". Mỗi lúc chỉ một phiên dở trong thư mục (quyết định 16:52). Mỗi phiên viết ca bài trước, cho thấy đỏ, rồi mới sửa code.

Vì sao 1.3c và 1.4b được đụng vài tệp của bản giả: tầng ghi chạy mọi bài, và bài của bản giả đòi bản giả có đủ hàm của giao diện, đúng tên tham số (`test_ban_gia.py`). Thêm trường bắt buộc, thêm hàm, thêm luật ở hợp đồng là bản giả đỏ ngay. Hai phiên này chỉ sửa vừa đủ để xanh lại, trong đúng các tệp kê tên ở mục 7 của phiếu; cần tệp khác thì dừng, ghi bàn giao. Ca mới của bản giả và việc sửa hành vi là của 1.5b. Mục 9 của hai phiếu đã ghi ngoại lệ này cạnh câu "không viết bản giả".

### Phiên 1.3c (theo phiếu 1.3: `chung.py`, `m2`, `m3`, `m4`)
1. `chung.py`: dấu kiểu đính kèm được rỗng (W1); `LOAI_CON_TRO` thêm viec, chỉ `Khoi.nguon` nhận (W7); `Ai` kiểm tiền tố `chuyen_gia_`, giữ khuôn câu báo lỗi (V5); lời chú bốn kho.
2. `m2_quyen.py`: V7.
3. `m3_the.py`: V8; giao diện `TheHoi` thêm `doc_the`, `quet_han`; lời chú hai luật `ai_bam` và "Ai đọc được một thẻ".
4. `m4_viec.py`: V1 (`cac_muc`); V3 (kiểu của `BoNoi.chay_mot_luot`).
5. Bài T1.21, khoảng 16 ca mới ở `kiem_thu\p01\hop_dong\`: V1 4, V7 2, V8 1, V5 2, dấu kiểu đính kèm 3, con trỏ viec 1, chữ ký `BoNoi` 1, giao diện `TheHoi` có hai hàm mới đúng tên tham số 2. Sửa một bài cũ: bài đọc `LOAI_CON_TRO` từ bản gốc nay đọc cả câu mười tên và câu "thêm vào `LOAI_CON_TRO` một tên", đòi đủ 11 tên. Sửa `mau_hop_dong.py` và bảng `TRUONG` theo.
6. Giữ xanh, vừa đủ, đúng ba tệp: `gia\the_gioi.py` (`yeu_cau_viec` thêm `cac_muc`), `gia\m4_viec.py` (`tao_viec` không đưa `cac_muc` vào `Viec`, tạo mục theo danh sách), `gia\m3_the.py` (thêm `doc_the`; `quet_han` đã có).
7. Bài của lát 1.4 có thể bị đụng: `test_m5_m8_luat.py` (xem V5). Sửa bài nào thì kê vào bàn giao.
8. Không đụng `m5` tới `m8`. Lệnh: `uv run dung\kiem.py lat 1.3`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-3c.md`.

### Phiên 1.4b (theo phiếu 1.4: `m5` tới `m8`)
1. `m5_ngu_canh.py`: W1 (kiểu `tin.dinh_kem`, luật dạng một); W7 (khối cuối, loại nguồn viec, muc_viec); W9 (`HoiThoai`); W10 (`so_chu`, khối luat); chín trường `HienChuong` được rỗng; bỏ phép kiểm `chuyen_gia_` lặp đã dời về `chung.Ai`.
2. `m6_cong_cu.py`: W3 (`PHAM_VI_CAM`, kèm việc soát ba điểm với trang của Google và Composio); W4; giao diện `CongCongCu` thêm `chay_sau_the`; `LY_DO_CONG` thêm the_het_han, viec_da_dung; hằng `HAT_GIONG_CONG_CU`.
3. `m7_kiem.py`: W5 (trần 60, sàn 10); W8 và câu 227, 228 (`KetQuaBo`, `CaThu.an_toan`, `bai_dat`, luật của `BanLuu`, `DeXuat`); hiến chương ở dang_dung phải đủ phần.
4. Bài T1.22, khoảng 57 ca mới: W1 4, W3 7, W4 3, W5 6, W6 1, W7 6, W8 và câu 227, 228 15, hiến chương dở 3, W9 8, W10 2, giao diện `CongCongCu` có `chay_sau_the` 1, `HAT_GIONG_CONG_CU` khớp bảng 1. Bài về `bai_dat`, `KetQuaBo` mang nhãn câu 227 và 228. Sửa một bài cũ: bài đọc `LY_DO_CONG` từ bản gốc nay đọc cả câu sáu tên và câu "thêm vào `LY_DO_CONG` hai tên", đòi đủ 8 tên. Sửa `mau_m5_m8.py` và bảng `TRUONG` theo: W7, W8, W9, W10 và `de_xuat` làm vài mẫu cũ thành sai hợp đồng.
5. Giữ xanh, vừa đủ, đúng năm tệp: `gia\the_gioi.py` (`_ban_luat` thêm `ket_qua_bai` có `bai_dat` đúng), `gia\m5_ngu_canh.py` (khối cuối là khối mục tiêu; lượt không có tin thì khối nguồn viec; `so_chu`), `gia\m6_cong_cu.py` (`chay_sau_the` đổi chữ ký thành `(the, luc)`), `kiem_thu\bang\phat_lai.py` (chỗ gọi chữ ký cũ, dòng 68) và `kiem_thu\p01\gia\bo_bai_hop_dong.py` (ca nào vỡ vì luật khối cuối).
6. Không đụng `chung.py`, `m1` tới `m4`: cần thì dừng, ghi bàn giao. Lệnh: `uv run dung\kiem.py lat 1.4`, rồi `ghi`; cả hai phải xanh. Bàn giao: `ban-giao-1-4b.md`. Sau phiên này điều phối làm lần khoá hai.

### Phiên 1.5b (theo phiếu 1.5: bản giả, bộ bài của bản giả, băng)
1. Ba ca còn thiếu trong `bo_bai_hop_dong.py`: `tao_viec` không có `cac_muc` thì từ chối và có thì tạo đủ các mục đúng thứ tự; tin của zero kèm tệp Drive thì ghi được; khuôn có `luc_bo` thì không được dấu khuon (Cửa quyền giả gọi `khuon_con_hieu_luc`).
2. `doc_the` theo luật: bỏ `TheGioi.doc_the` đọc thẳng kho. Ca, 3: người bấm được thẻ thì đọc được; Thành viên không liên quan bị từ chối; khách đọc được thẻ chinh_khach của chính mình.
3. `quet_han` qua giao diện. Ca, 1: gọi hai lần thì lần sau rỗng.
4. `chay_sau_the` theo câu 230. Ca, 6: thẻ chưa bấm bị từ chối; thẻ bấm nút mà tới lúc chạy quyết định mới đòi gõ mã thì bi_chan lý do cua_quyen; nút dừng khẩn bật thì lời gọi ở lại cho_the, tắt nút trong hạn rồi gọi lại thì chạy đúng một lần; bấm trong hạn, tới lúc chạy đã quá hạn thì bi_chan lý do the_het_han, không gửi; việc đã dừng thì viec_da_dung; Cửa quyền xét lại từ chối thì cua_quyen.
5. `HO_SO` dựng từ `HAT_GIONG_CONG_CU` và `HANH_DONG_CUA_CONG_CU` (5.3); đổi luật gõ mã của Cửa quyền giả sang xét dòng bảng quyền. Ca, 1: cấp và kết nối của mọi công cụ trong `HO_SO` bằng hằng.
6. Webhook không thành tin (5.2, 5.4). Ca, 1: sau sự kiện webhook không có `tin` nào đứng tên một khách bịa.
7. Lượt trò chuyện chỉ trả lời chữ sang xong bằng phiếu kiểm (5.4). Ca, 1.
8. Ai bấm thẻ theo luật `ai_bam` của M3 (5.4, câu 229, 231). Ca, 5: anh bấm thẻ quan_ly được; anh bấm thẻ nhan_vien_truc được; Quản lý bấm thẻ chinh_ho của người khác thì khong_du_quyen; anh bấm thẻ chinh_ho của người khác thì được; Thành viên không trực kênh đó bấm thẻ nhan_vien_truc thì khong_du_quyen.
9. Khoảng 21 ca mới. Sửa băng thì đọc lại từng dòng `mong_doi` đã đổi, ghi vào bàn giao dòng nào đổi và vì sao; vân tay sổ sau cả ngày sẽ đổi. Thân lớp nào vượt 60 dòng thì tách hàm phụ ra ngoài lớp như `gia\m4_viec.py` đã làm.
10. Không sửa hợp đồng. Lệnh: `uv run dung\kiem.py lat 1.5`, rồi `ghi`. Bàn giao: `ban-giao-1-5b.md`.

## 7. Thứ tự khoá

Mục tiêu: chép bản gốc mới xong thì tầng ghi vẫn xanh, trước khi phiên code nào chạy; không bỏ móc ghi.

**Bài nào đọc chữ từ `goc\`.** Đã tìm chữ `goc` trong mọi tệp `.py` của `kiem_thu\` và `dung\`. Kết quả:

| Bài hoặc bộ gác | Đọc gì | Với bản gốc mới |
|---|---|---|
| T1.21, `test_hop_dong_truong.py`, 8 phép cắt chữ: `LOAI_CON_TRO`, `LY_DO_QUYEN`, hai bảng `DONG_BANG`, `KHONG_BAT_DUOC`, `HANH_DONG`, `HANH_DONG_MAN_HINH`, 76 tên công cụ | cắt từ một mẩu chữ tới một mẩu chữ trong `goc-ky-thuat.md` | Xanh. Cả 8 phép cắt ra đúng chuỗi cũ. Lượt trước `LOAI_CON_TRO` vỡ vì có ngoặc trong câu; nay câu mười tên giữ nguyên, tên viec ở câu riêng |
| T1.22 và T1.35, `test_m5_m8_truong.py`, 5 phép cắt: `LOAI_VET`, `MUC_TIN`, `LY_DO_CONG`, 76 tên công cụ, bảng công cụ ra hành động | như trên | Xanh. Cả 5 phép cắt ra đúng chuỗi cũ. Hai tên mới của `LY_DO_CONG` ở câu riêng, hằng `HAT_GIONG_CONG_CU` nhắc ở đoạn đứng trước bảng |
| Bảng `TRUONG` của hai tệp trên | chép tay từ khối Kiểu, không đọc tệp | Không đổi theo bản gốc. Chỉ đỏ khi code đổi, phiên nối sửa cùng lúc |
| T1.20, `test_phu.py`, bảng phủ thật | `phong-van.md` (câu lớn nhất), `phu-cau-tra-loi.tsv`, `phu-nguyen-ly.tsv`, `danh-sach-lat.md`, nhãn của mọi bài | Xanh ở lần khoá một, vì dòng 227 tới 231 chỉ trỏ lát chưa tới (11.9, 2.6). Sẽ đỏ nếu dòng 227 hay 228 trỏ lát 1.4 trước khi 1.4b gắn nhãn: đó là lỗi của lượt trước |
| T1.10, `test_kho_that_qua_bo_gac` | vân tay mọi tệp `goc\`; khuôn, đoạn trích, số mục của các phiếu đã tới; phạm vi tệp đang đổi | Đỏ nếu chép mà chưa ghi lại `goc\van-tay.txt`: điều phối ghi vân tay trong cùng lần ghi. Ba phiếu mới qua `gac.kiem_phieu` sạch |
| T1.11, `phieu.sinh` cho lát 1.1, 1.2 | `phong-van.md`, `nguyen-ly-ban-goc.md`, dòng lát 1.1, 1.2 | Không đổi: hai dòng lát đó và các câu cũ không sửa. Bài này xanh trong lần chạy thử |
| `gac.nhan_cua_lat`, chỉ chạy ở tầng `lat`, không chạy ở tầng ghi | cột câu và Nguyên lý của dòng lát | `lat 1.3`, `lat 1.5`: sạch. `lat 1.4`: thiếu nhãn câu 227, 228 cho tới khi 1.4b gắn; đúng việc của 1.4b |
| Bài của bản giả, băng, bộ bài cửa A | không đọc `goc\` | Không đổi |

**Đã chạy thử, không ghi gì vào `D:\Zero`.** Chép `loi\`, `dung\`, `kiem_thu\`, `bo_bai\` của `D:\Zero` sang thư mục tạm, thay `goc\` và ba phiếu bằng bản đã sửa, chạy cả bộ bài bằng môi trường của `D:\Zero`: 904 xanh, 3 đỏ. Ba bài đỏ đều do thư mục tạm không phải kho git và chưa ghi vân tay (`test_kho_that_qua_bo_gac`, `test_moc_git_goi_tang_ghi`, `test_cai_dat_moc_va_chi_dan_ngan_cua_du_an`), không do bản gốc mới. Chạy riêng `phu.bao_cao` cho lát 1.3, 1.4, 1.5: không dòng đỏ nào. `gac.kiem_phieu` cho ba phiếu: sạch. Kết luận: chép xong và ghi vân tay thì tầng ghi xanh. Điều chưa thử được ở thư mục tạm: phép xét phạm vi tệp của bộ gác trên kho git thật và móc ghi; điều phối nên chạy `uv run dung\kiem.py ghi` một lần trên kho thật ngay sau khi chép, trước khi ghi vào git.

**Người kiểm lượt ba đã tự chạy lại trên một bản `git clone` đủ git** (bản của lượt hai, trước các sửa nhỏ của lượt ba): kho gốc 907 bài xanh; sau lần khoá một (năm tệp `goc\`, ba phiếu, hai trang sửa thiết kế, vân tay) `kiem.py ghi` và `gac.py ghi` xanh, 907 bài; `lat 1.3`, `lat 1.5` xanh; `lat 1.4` đỏ đúng hai dòng thiếu nhãn câu 227, 228; lần khoá hai làm sớm thì đỏ, làm sau khi có nhãn thì xanh. Chưa ai thử móc pre-commit thật và kho thật. Sau các sửa của lượt ba, người soạn chạy lại bộ bài trên bản chép ở thư mục tạm: kết quả ghi ở cuối mục này.

**Lần khoá một, trước phiên 1.3c.** Điều phối chép sang `D:\Zero\goc\`: `goc-ky-thuat.md`, `danh-sach-lat.md`, `phu-nguyen-ly.tsv`, `phu-cau-tra-loi.tsv`, `phong-van.md`; chép tệp này, `sua-thiet-ke-4.md` và ba phiếu sang `D:\Zero\phieu\`; ghi vân tay. Trong cùng lần ghi, hoặc lần ghi riêng ngay sau: `phieu\dang-lam.md` ghi tên phiếu 1.3, vì tầng ghi xét phạm vi tệp theo phiếu ghi ở đó (người kiểm đã thử: để nguyên phiếu 1.5 thì phiên 1.3c đổi `chung.py` là đỏ ngay). Lời ghi của phiên nối bắt đầu bằng `1.3:`, `1.4:`, `1.5:` (không phải `1.3c:`), vì tầng lat chỉ soát phạm vi của lần ghi có lời bắt đầu đúng bằng mã lát. Ở lần này `phu-cau-tra-loi.tsv` ghi:
- dòng 227: lát 11.9, bài T11.31;
- dòng 228: lát 11.9, bài T11.31;
- dòng 229: lát 2.6, bài T2.7;
- dòng 230: lát 2.6, bài T2.8;
- dòng 231: lát 2.6, bài T2.7.

Dòng lát 1.4 của `danh-sach-lat.md` đã có câu 227, 228 ngay từ lần này. Người kiểm đề nghị để tới lần khoá hai mới thêm; người soạn giữ lại vì cột câu của dòng lát chỉ được `gac.nhan_cua_lat` đọc, mà hàm đó không chạy ở tầng ghi (`gac.gac_ghi` không gọi nó), và phiếu 1.4 trích hai câu này cho phiên 1.4b đọc. Hệ quả duy nhất: `lat 1.4` đỏ hai dòng cho tới khi 1.4b gắn nhãn, đúng thứ tự "viết bài trước, cho thấy đỏ". Điều phối muốn theo đúng chữ người kiểm thì bỏ "227, 228" khỏi dòng lát 1.4 ở lần một và thêm lại ở lần hai; hai cách đều giữ tầng ghi xanh.

**Sau phiên 1.3c:** tầng ghi và `lat 1.3` xanh. Không phải khoá lại: câu của `LOAI_CON_TRO` trong bản gốc không đổi, bài mới đọc cả hai câu. Dòng 229 không thêm lát 1.3, vì 1.3c chỉ chép luật `ai_bam` thành lời chú, chưa có code nào để bài thử. Trước phiên 1.4b điều phối ghi `dang-lam.md` sang phiếu 1.4, một lần ghi riêng.

**Lần khoá hai, sau phiên 1.4b** (khi `lat 1.4` đã xanh, bài `bai_dat` đã mang nhãn câu 227, 228): điều phối sửa `phu-cau-tra-loi.tsv`:
- dòng 227: lát "1.4, 11.9", bài "T1.22, T11.31";
- dòng 228: lát "1.4, 11.9", bài "T1.22, T11.31".

Ghi vân tay lại. Dòng 229, 230, 231 giữ ở lát 2.6: phần của lát 1.4 chỉ là chữ ký `chay_sau_the`, hành vi thật do lát 2.6 làm và thử. Nếu làm lần khoá hai trước khi 1.4b xong thì T1.20 đỏ.

Trước phiên 1.5b điều phối ghi `dang-lam.md` sang phiếu 1.5.

**Sau phiên 1.5b:** tầng ghi và `lat 1.5` xanh, không phải khoá lại.

**Chạy lại sau các sửa của lượt ba** (bản chép ở thư mục tạm, không phải kho git): 904 bài xanh, 3 đỏ, vẫn đúng ba bài đỏ vì thư mục tạm không phải kho git và chưa ghi vân tay; `phu.bao_cao` cho lát 1.3, 1.4, 1.5 không dòng đỏ nào, kể cả với bài T1.22 mới thêm ở dòng C10.1 và dòng 231 mới; `gac.kiem_phieu` ba phiếu sạch; 13 phép cắt chữ của hai tệp bài hợp đồng ra đúng chuỗi cũ.

## 8. Các điểm của hai lượt kiểm, đã xử ở đâu

Số dòng là của `lam-lai\goc-ky-thuat.md` sau lần sửa này.

### Lượt một (15 điểm)

| Điểm | Đã xử | Chỗ |
|---|---|---|
| CHẶN 1 (W9) | `nick` cho cả ba cửa Zalo; `chu` để ngỏ với nhom, phong_team, ghi lát 8.3, 11.6; `khach`, `nguoi_giu` chỉ ở loại khach | bản gốc dòng 1030, 1048 tới 1060, 1182; mục W9 |
| CHẶN 2 | Tách 1.3c, 1.4b, 1.5b; ba phiếu thêm bước, kê tên tệp được đụng | ba phiếu; mục 6 |
| N1 (W8) | Câu 227, 228; `KetQuaBo` thêm bốn trường; `bai_dat`; `tong` từ 1; dòng cho lát 4.1 | bản gốc dòng 1337, 1380 tới 1393, 1401, 1413, 1446 tới 1450, 1461; mục W8 |
| N2 | Hiến chương dở lưu được ở cho_bai, cách (b) | bản gốc dòng 1038, 1139 tới 1152, 1407 tới 1409; mục 4 |
| N3 (W5) | Sàn 10, dưới sàn hàm trả `TuChoi` | bản gốc dòng 1339, 1451 tới 1459; mục W5 |
| N4 (V7) | Bỏ câu 194 khỏi nguồn; thêm câu "bấm Sai không đặt `luc_bo`" | bản gốc dòng 673; mục V7 |
| N5 (W7) | Loại nguồn cho hai khối, thứ tự, cả hai không cắt được | bản gốc dòng 185, 1113 tới 1116, 1125 tới 1127, 1182; mục W7 |
| N6 (W3) | Bỏ "duy nhất", ghi "chưa đối chiếu", kê ba điểm 1.4b phải soát | bản gốc dòng 1279; mục W3 |
| N7 | Lời tả chép cùng luật với khối Kiểu | bản gốc dòng 492, 683, 1030, 1031, 1035, 1036, 1038, 1189, 1335 tới 1339 |
| NHỎ 1 tới 6 | Đếm lại số chỗ đổi; bỏ câu 68; kê luật thêm; `so_chu` theo điểm mã; ca tin của chuyen_gia; tên kiểu trong nháy | đầu tệp; mục W8, 4, W10, W1, V3 |

### Lượt hai (20 điểm)

| Điểm | Đã xử | Chỗ |
|---|---|---|
| CHẶN 1 | Câu 228: mốc trống thì `bai_dat` đòi `dat` bằng `tong`; bỏ đoạn "hệ quả của câu 227"; áp cả bản đầu tiên lúc cài | bản gốc dòng 1389 tới 1392, 1446 tới 1450, 1461; mục W8; `danh-sach-lat.md` dòng lát 4.1, 11.9 |
| CHẶN 2 | Câu `LOAI_CON_TRO` mười tên giữ nguyên, viec ở câu riêng; dòng 227 tới 230 của bảng phủ chỉ trỏ lát chưa chạy ở lần khoá một; chạy thử cả bộ bài trên bản chép | bản gốc dòng 185; `phu-cau-tra-loi.tsv`; mục 7 |
| N1 | `chay_sau_the` theo câu 230: còn hạn theo `the.han`, việc chưa dừng, gọi lại `kiem_quyen`, dừng khẩn thì chờ | bản gốc dòng 1258 tới 1261, 1268 tới 1277; mục 5.1 |
| N2 | `doc_the`: luật ai đọc được thẻ, khách đọc thẻ chinh_khach của mình; bỏ chữ "như doc_viec" | bản gốc dòng 777 tới 779, 799; mục 5.1 |
| N3 | `ket_qua_bai` chỉ bắt buộc ở dang_dung; kho kiểm mốc bắt buộc khi đã có bản dang_dung hoặc cu | bản gốc dòng 1389 tới 1392, 1413 tới 1415, 1461; mục W8 |
| N4 | `de_xuat`: mốc của `ket_qua_sau` bằng số của `ket_qua_truoc`, hợp đồng kiểm; thêm hai ca | bản gốc dòng 1335, 1373 tới 1377, 1461; mục W8 |
| N5 | Mục 9 của hai phiếu thêm ngoại lệ; mục 7 kê tên ba tệp (1.3) và năm tệp (1.4) | phiếu 1.3, 1.4 |
| N6 | Trang tóm tắt bỏ câu "không thêm, không bớt tính năng nào", thay bằng mục "Anh sẽ thấy khác gì"; nói rõ trần 60 bỏ khoảng 61 tới 70 | `sua-thiet-ke-4.md`; bản gốc dòng 157; mục W5 |
| N7 | `KetQuaBo.an_toan_nhanh`, `bai_dat` đòi đúng; đủ nguồn, lát 11.9 không phải mở khoá | bản gốc dòng 1388, 1446; mục W8 |
| NHỎ 1 | Như CHẶN 2 | bản gốc dòng 185 |
| NHỎ 2 | Ghi rủi ro của sàn theo phần trăm; lời tả và khối Kiểu cùng nói hàm trả `TuChoi` | bản gốc dòng 1339, 1451 tới 1459; mục W5 |
| NHỎ 3 | `CaThu.an_toan` năm loại theo kế hoạch | bản gốc dòng 1401 tới 1403 |
| NHỎ 4 | Điều kiện chạy thêm `the.lam_gi` khớp công cụ và `lan_goi.viec` bằng `the.viec` | bản gốc dòng 1269 |
| NHỎ 5 | Lời tả `khuon`, `khoi`, `ngu_canh` chép luật mới | bản gốc dòng 492, 1035, 1036 |
| NHỎ 6 | Hằng `HAT_GIONG_CONG_CU` (1.4b), bản giả dựng `HO_SO` từ hằng (1.5b) | bản gốc dòng 1281; mục 5.3 |
| NHỎ 7 | Ca hỏng ghi ở vết và in trên thẻ, giao lát 11.9 | bản gốc dòng 1380 tới 1382; `danh-sach-lat.md` |
| NHỎ 8 | Điều phối đã dời tiêu đề "Bản sửa thiết kế số 4" lên trước câu 227 | `phong-van.md` |
| NHỎ 9 | Ghi phần chinh_ho là quyết định kỹ thuật; việc tra_loi_khach không mở thẻ chinh_ho | bản gốc dòng 798 |
| NHỎ 10 | Đọc code: T1.22 vẫn xanh nếu 1.3c giữ khuôn câu báo lỗi; đỏ thì 1.3c được sửa, kê vào bàn giao; phiếu 1.4 bước 14 ghi nhãn câu 227, 228 | mục 3 (V5), mục 6; hai phiếu |
| NHỎ 11 | Bỏ chữ "cùng khuôn với doc_viec" | mục 5.1 |

### Lượt ba (18 điểm) và câu 231

| Điểm | Đã xử | Chỗ |
|---|---|---|
| Câu 231 | Thẻ chinh_ho: chỉ người có `la_chu` bấm thay, Quản lý không; luật đọc thẻ theo đó; dòng 231 của bảng phủ; dòng lát 2.6 | bản gốc dòng 798, 799; `phu-cau-tra-loi.tsv`; `danh-sach-lat.md` |
| N1 | Xét lại ra the thì chỉ gửi khi thẻ đã bấm còn đủ; không thì quyền đã đổi | bản gốc dòng 1272; mục 5.1; dòng lát 2.6; thêm một ca cho 1.5b |
| N2 | Mốc trống khi và chỉ khi chưa từng có bản; có mốc mà chưa từng có bản là từ chối; `de_xuat` chỉ cho đối tượng đã có bản | bản gốc dòng 1373 tới 1379, 1391 tới 1395, 1463; mục W8; dòng lát 11.9 |
| N3 | Thẻ đã bấm mà lệch vân tay, công cụ, việc: bi_chan và báo; mọi trường hợp bi_chan đều báo; nhịp đồng hồ gọi lại | bản gốc dòng 1269, 1274; dòng lát 2.6 |
| N4 | Thêm dòng ghi chú cho mọi lát làm tiếp thẻ không có `lan_goi` | `danh-sach-lat.md`, khối ghi chú |
| N5 | Trang tóm tắt: bỏ hai câu cũ; nói rõ Zero mới cài chưa chạy tới khi bộ ca đúng hết; thẻ chính họ; báo người đã bấm; đổi chữ khó | `sua-thiet-ke-4.md` |
| N6 | Thứ tự khoá thêm bước đổi `dang-lam.md` trước mỗi phiên, chép cả `sua-thiet-ke-4.md`, khuôn lời ghi | mục 7 |
| N7 | Bỏ nguồn trích sai (thiết kế M4), thay bằng câu 231 | mục 5.4; bản gốc dòng 798 |
| NHỎ 1 | Thêm trường hợp hong khi gọi lại | bản gốc dòng 1273 |
| NHỎ 2 | Sửa chữ về `phat_lai.py`, `bo_bai_hop_dong.py` | mục 6, phiên 1.4b |
| NHỎ 3 | Luật của khách ở Cửa quyền giả cũng đổi sang xét dòng bảng quyền | mục 5.3 |
| NHỎ 4 | Dòng C10.1 thêm bài T1.22 | `phu-nguyen-ly.tsv` |
| NHỎ 5 | Hai phiếu thêm dòng "chỉ đọc" cho thư mục bản giả, bài của bản giả, băng | phiếu 1.3, 1.4, mục 7 |
| NHỎ 6 | Trang tóm tắt kê năm loại ca an toàn | `sua-thiet-ke-4.md` |
| NHỎ 7 | Dời dòng nhóm Zalo cá nhân xuống mục không thấy khác | `sua-thiet-ke-4.md` |
| NHỎ 8 | Không tìm ra nguồn: không đặt luật, ghi thành ghi chú cho lát 2.6 | bản gốc dòng 799; dòng lát 2.6 |
| NHỎ 9 | Không có nguồn cho cách dựng `tai_may`: bỏ câu "dựng lại như lượt không có người", ghi thành ghi chú cho lát 2.6 | bản gốc dòng 1272; dòng lát 2.6 |
| NHỎ 10 | Sửa hai chỗ ghi NHỎ 8 lượt hai "chưa xử"; thêm kết quả chạy của lượt ba | mục 7, 8, 9 |
| NHỎ 11 | Dòng lát 4.1 thêm câu về thứ tự với lát 11.9 | `danh-sach-lat.md` |

## 9. Còn mở sau bản này

- Phải hỏi anh: không còn điều nào.
- Cần điều phối duyệt, vì là quyết định kỹ thuật của người soạn (người kiểm lượt ba đã nhận cả bốn): hai tên mới của `LY_DO_CONG`; trường `an_toan_nhanh`; hằng `HAT_GIONG_CONG_CU`; sàn 10 của `nguong_day`. Thêm: việc giữ câu 227, 228 ở dòng lát 1.4 ngay từ lần khoá một (mục 7).
- Giao lát sau đề nghị, điều phối duyệt (đã ghi ở `danh-sach-lat.md`): hàm ghi thẻ sang da_chay, chua_ro, het_han; hàm tìm thẻ đã bấm chưa chạy; hàm nhắc thẻ; cách dựng ngữ cảnh người và ô `tai_may` khi xét lại quyền; Quản lý có đọc thẻ mang nội dung riêng không (2.6); `chu` của nhom, phong_team (8.3, 11.6); ai đặt `CaThu.an_toan` (11.9); bản hiến chương dở có được chạy bài không, và thứ tự với lát 11.9 (4.1); sàn của `nguong_day` theo phần trăm hay theo token (3.4).
- Chưa đối chiếu: chuỗi phạm vi Gmail và ba điểm về Composio (1.4b soát).
- Chưa đo: sàn 10 của `nguong_day`.
- Chưa thử: móc pre-commit thật và kho thật `D:\Zero` sau khi chép (mục 7).
