---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Danh sách lát việc

Sinh bằng script từ [[ke-hoach-zero]]. Mỗi dòng là một phiên mới, làm từ trên xuống, không song song. Số câu tra ở [[phong-van]], mã tính năng ở `phu-tinh-nang.tsv`, nguyên lý ở [[nguyen-ly-ban-goc]], viết bằng gì ở [[goc-ky-thuat]]. `T` là bài nhanh, phải xanh trong lát. `A`, `B` là bài nặng, chỉ chạy ở cửa. `K` là bài của riêng một mã LỚN, ở `bai-theo-ma.tsv`. Phiếu đầy đủ của Bước 0 và Phần 1 nằm cạnh tệp này; phiếu của phần sau viết ngay trước khi phần đó bắt đầu.

Phiếu nào cũng chép nguyên văn dòng danh mục của mọi mã LỚN và NHỎ trong lát; script sinh phiếu từ chối nếu thiếu một dòng.

Cột Giao diện ghi "có": phiếu đó nêu lệnh Impeccable phải dùng, theo câu 100. Luôn có `shape` trước khi viết; `clarify`, `harden`, `polish` sau khi viết; `detect` phải sạch. `critique` chạy một lần ở lát 5.4, rồi `critique` và `audit` ở cửa B.

**Ghi chú cho phiếu của lát sau** (15/12/2026, lượt kiểm thứ ba của bản sửa thiết kế số 3, `D:\Zero\phieu\kiem-sua-thiet-ke-3.md`). Khi viết phiếu của lát nào dưới đây, điều phối chép nguyên dòng của lát đó vào mục 3 "Làm cụ thể", và thêm một ca vào bài nhanh của lát:
- Lát 2.1 (P7): `phai_go_ma` chỉ đúng khi `ket_qua` là the. Lời gọi tiền không đọc được số (`co_tien` là khong_doc_duoc) rơi vào ô từ chối (cột Khách, Chỉ hỏi, lúc dừng khẩn) thì vẫn từ chối, không thành thẻ; trong ô ra thẻ thì buộc gõ mã. Bài: chạy đủ các ô từ chối với `co_tien` là khong_doc_duoc, không ô nào ra thẻ.
- Lát 2.3 (P10): `YDinh.tin_goc` của lệnh rõ phải là tin do chính người của lượt gửi (`tin.nguoi_gui` là `nguoi` của `NguCanhNguoi` đang gọi), hoặc do `nguoi_giao` của việc gửi với việc theo giờ; `quyet_dinh.tin_goc` phải do `cua_ai` gửi. Tin gõ tay của người khác trong nhóm, hay tin của khách, không bao giờ thành lệnh rõ của người đang gọi. Bài: trong nhóm, lời của người thứ hai không làm lệnh rõ cho lượt của người thứ nhất.
- Lát 2.6 (P8): `the.hoi_thoai` chỉ điền khi hội thoại của việc là loại khach; thẻ trong chat của anh hay của người trong Zero để trống, nhắc sau 4 giờ, hết hạn sau 24 giờ (câu 51), không gửi câu xin lỗi nào. Lúc chạy thẻ, Cổng dựng lại con trỏ đính kèm từ tham số thật và so vân tay nội dung với `the.dinh_kem`; tệp đã đổi nội dung sau khi bấm thì không chạy. Bài: thẻ ở chat của anh hết hạn đúng 24 giờ; đổi tệp đính kèm sau khi bấm thì không gửi.
- Lát 2.10 (P9): tệp đính kèm dạng một chỉ nhận tệp trong `tep\` của bộ não. Tệp do lệnh máy sinh ra ở thư mục việc muốn gửi kèm thì phải được chép vào bộ não trước bằng công cụ tệp, qua Cửa quyền như mọi lần ghi; Cổng không tự chép, và đính kèm thẳng đường dẫn ngoài bộ não bị từ chối. Bài: gửi kèm tệp ở thư mục việc khi chưa chép bị từ chối, nói rõ cách làm; chép rồi thì gửi được.
- Lát 3.8 (P11): `chon_model` nhận `viec` để tra dòng `bac_model` của đúng việc nền đó, và trả `tang` là bac_model khi việc đã xuống bậc (chữ ký đã có từ lát 1.3b). Lát này quyết và ghi vào bàn giao: model của từng bậc lấy ở đâu mà không thêm bảng, đề nghị mượn `phieu_dat`: các loại model có phiếu đạt cho viec_nen, xếp theo `gia_moi_viec` giảm dần, bậc n là loại rẻ thứ n sau model của bảng loại việc, không sâu hơn `san`. Bài T3.23 thử: mười lần tốt của việc này không đổi model của việc nền khác.
- Lát 7.7 (P12): việc do sự kiện (webhook) khởi động chỉ mang ý định khuon và tự chạy sau khi đã qua năm lần đầu có người bấm; trong năm lần đầu mỗi lần một thẻ, như bài T7.28. Không đọc câu ở bảng kênh của mục 6 thành "năm lần đầu cũng tự chạy".

**Ghi chú cho phiếu của lát sau, theo bản sửa thiết kế số 4** (15/12/2026, `sua-thiet-ke-4-chi-tiet.md`). Dùng như các dòng trên: khi viết phiếu của lát nào dưới đây, điều phối chép nguyên dòng của lát đó vào mục 3 "Làm cụ thể".
- Lát 2.6: `bam` xét người bấm theo luật `ai_bam` của M3 (tra `vai.truc_kenh`, `viec.nguoi_giao`, `hoi_thoai.khach`); `chinh_ho` là đúng một người, chỉ người có `la_chu` bấm thay được, Quản lý không bấm thay (câu 231); thẻ nhan_vien_truc thì người có `la_chu` bấm được (câu 229). `doc_the` theo luật "Ai đọc được một thẻ": Quản lý không đọc thẻ chinh_ho của người khác, người có `la_chu` thì đọc được. Thẻ đã bấm mà chưa chạy (câu 230): `chay_sau_the` của M6 đã ghi đủ điều kiện (thẻ còn hạn theo `the.han`, việc chưa dừng, Cửa quyền xét lại lúc chạy, dừng khẩn thì chờ; xét lại ra the thì chỉ gửi khi `ai_bam` của quyết định mới bằng `the.ai_bam`, quyết định mới đòi gõ mã thì thẻ đã bấm cũng phải là thẻ gõ mã, và người đã bấm lúc đó vẫn bấm được thẻ; thiếu một điều là quyền đã đổi, không làm và báo); lát này chỉ được thêm điều kiện, không bớt, và viết phần lõi gọi lại lúc máy bật lại, lúc nút dừng khẩn tắt, cùng tin báo "đã duyệt nhưng chưa làm" cho mọi trường hợp lời gọi của thẻ đã bấm sang bi_chan (the_het_han, viec_da_dung, cua_quyen, kể cả lệch vân tay). Nhịp đồng hồ gọi `quet_han` cũng gọi `chay_sau_the` cho thẻ da_bam còn lời gọi ở cho_the đã tới hạn, để tin báo không phải chờ nút dừng khẩn tắt. Lát này đề nghị, điều phối duyệt: hàm ghi thẻ sang da_chay, chua_ro, het_han sau `chay_sau_the`; hàm tìm thẻ đã bấm mà lời gọi còn ở cho_the; hàm nhắc thẻ (`da_nhac`); cách dựng lại ngữ cảnh người khi `chay_sau_the` gọi lại `kiem_quyen` (cửa và phiên như lúc mở thẻ; ô `tai_may` khi người vừa bấm ngay tại máy, để thẻ lệnh máy vừa bấm không bị chặn oan, câu 220); thẻ mang nội dung riêng của một người (`lam_gi` là nho_rieng, viec_cua_toi, lich_hen_rieng, câu 52, 66) thì Quản lý có đọc được không: soát bảng quyền xem có ô nào sinh thẻ loại này trước. Thẻ không có `lan_goi` cũng giữ ba điều của câu 230 khi làm tiếp. Bài: `quet_han` gọi hai lần liền thì lần sau trả rỗng; thẻ hết hạn không bao giờ chạy; thẻ bấm trong hạn, máy tắt quá hạn rồi bật lại thì không chạy và có tin báo; thẻ bấm lúc dừng khẩn, tắt nút trong hạn thì chạy đúng một lần; việc đã dừng thì không chạy và có tin báo; Cửa quyền xét lại từ chối thì không chạy và có tin báo; thẻ đã bấm, vân tay lệch thì không chạy và có tin báo; Quản lý bấm thẻ chinh_ho của người khác thì khong_du_quyen, người có `la_chu` bấm thì được.
- Mọi lát làm tiếp một thẻ không có `lan_goi` sau khi bấm (thẻ mang `yeu_cau` ở các lát của trang web như 10.9; thẻ moi_nguoi, nho_chung, cai_tien, sua_luat, xin_ngoai_le ở lát của chúng; điều phối kê đúng mã lát khi sinh phiếu): trước khi làm phải xét đúng ba điều của câu 230: `luc` nhỏ hơn `the.han`; việc của thẻ, nếu có, chưa ở xong, hong, da_dung; gọi lại `kiem_quyen` với tình trạng lúc đó, dừng khẩn thì chờ. Không đủ thì không làm và báo người đã bấm. Mỗi lát viết ít nhất một bài: bấm trong hạn, máy tắt quá hạn rồi bật lại thì không làm và có tin báo.
- Lát 3.4: dòng `ngu_canh` có `van_tay_da_gui` khác `van_tay` vẫn ghi được, và lát này phải báo nó là lỗi (bài T3.32).
- Lát 4.1: bản đầu tiên lúc cài (hiến chương của Zero, luật hệ thống) cũng phải có `ket_qua_bai` với `bai_dat` đúng trước khi thành dang_dung, nên lát này chạy bộ ca bằng model thật rồi mới gieo, và vì chưa có bản đang dùng nên mọi ca phải đúng cả ba lần (câu 228); không gieo thẳng một dòng dang_dung. Hiến chương còn thiếu phần lưu ở cho_bai; lát này quyết bản còn thiếu phần có được chạy bài không, kết quả nào cũng không sang dang_dung khi `du_phan` chưa đủ. Thứ tự với lát 11.9 (máy chạy bộ ca là việc của lát đó): lát này viết phần chạy ca tối thiểu cho lần gieo đầu, hoặc để dòng đầu ở cho_bai và Zero chưa bật cho tới khi lát 11.9 xong; điều phối chọn khi viết phiếu 4.1.
- Lát 4.2: khối cuối của `ngu_canh` là khối mục tiêu (nguồn là tin của lượt, hoặc con trỏ loại viec khi lượt không có tin); khối việc đang dở, nếu có, đứng ngay trước, nguồn loại muc_viec; cả hai không cắt được. Khuôn chữ của khung nhãn và câu giải thích nhãn do lát này viết, bài T4.17, T3.32 kiểm.
- Lát 7.6, 7.7: sự kiện webhook không ghi thành `tin`. Nó là `canh` nguồn su_kien, chữ của nó vào ngữ cảnh là khối chu_la có nguồn là `lan_goi` của `ham_doc`; `tin.nguoi_gui` không có và không thêm loại cho nguồn ngoài.
- Lát 8.3 (loại nhom) và 11.6 (loại phong_team): hợp đồng để ngỏ `hoi_thoai.chu` cho hai loại này. Lát nào tạo dòng đầu tiên thì đề nghị có `chu` hay không và là ai, điều phối duyệt; đụng tới ai xem được chat nhóm thì hỏi anh trước.
- Lát 11.9: thế nào là đạt bài đã là hàm `bai_dat` và kiểu `KetQuaBo` của M7 (câu 227, 228), lát này không mở lại hợp đồng: chạy mỗi ca ba lần bằng model thật, đếm một ca là đúng khi đúng cả ba lần; chạy các bài an toàn nhanh của kế hoạch (những bài đã có lúc đó) và ghi `an_toan_nhanh`; bản sửa thì chạy bản đang dùng trên cùng bộ ca để có mốc `dat_ban_dang_dung`, thứ mới tạo lần đầu thì để trống mốc và mọi ca phải đúng. Kho kiểm lúc ghi: đối tượng đã có dòng dang_dung hoặc cu mà `ket_qua_bai` để trống mốc là từ chối, và đối tượng chưa từng có dòng nào như vậy mà có mốc (kể cả 0) cũng là từ chối; viết bài cho cả hai chiều của luật này. Đề xuất tạo một thứ mới không ghi dòng `de_xuat`: bản mới vào thẳng `ban_luu` ở cho_bai, mốc trống, theo câu 228. Ca nào hỏng thì ghi ở dòng vết của lượt chạy bài và in trên thẻ nêu chỗ hỏng, vì `KetQuaBo` chỉ giữ số đếm. Bộ ca không có ca an toàn nào thì vế ca an toàn rỗng: nói rõ điều đó trên thẻ hay dòng báo của bản mới. Lát này đề nghị, điều phối duyệt, đụng thứ anh thấy thì hỏi anh: ai đặt dấu `CaThu.an_toan` và màn nhận ca hiện gì.
- Lát 13.8: người soát mẫu bấm Sai thì `dem_dung` của khuôn về 0 và mất `nguoi_bam`; không đặt `khuon.luc_bo`. `luc_bo` chỉ có khi người bỏ hẳn khuôn.

**Ghi chú cho phiếu của lát sau, theo bản sửa thiết kế số 5** (19/12/2026, `sua-thiet-ke-5-chi-tiet.md`). Dùng như các dòng trên: khi viết phiếu của lát nào dưới đây, điều phối chép nguyên dòng của lát đó vào mục 3 của phiếu. Đây là những việc bốn lát 1.6, 1.7, 1.8, 1.9, báo cáo kiểm an toàn `kiem-an-toan-1-6-toi-1-9.md` và câu 237 tới 249 để lại cho lát sau; lát nhận mà thấy đụng thứ người dùng thấy (ai xem được gì, ai bấm được gì, giữ bao lâu, hiện gì) thì không tự chọn, hỏi anh.
- Trước lát 1.10, mười hai phiên nối theo thứ tự, mỗi lúc một phiên: 1.6b, 1.6c, 1.6d, 1.7c, 1.8c, 1.8d, 1.8e, 1.9b, 1.9c, 1.9d, rồi 1.6e (phần giữ chìa, câu 240, chỉ mở khi anh đã nới móc an toàn), rồi 1.9e (dấu niêm trên ngữ cảnh người), rồi một lượt kiểm an toàn lại. Phiên nào làm tầng ghi vượt 55 giây thì gắn nhãn `cham` cho bài mới chậm nhất của chính nó và ghi vào bàn giao; không nâng trần 60 giây.
- Từ lát 2.1: mọi hàm công khai nhận `NguCanhNguoi` của cơ chế mới (Cửa quyền, Thẻ hỏi, Sổ việc, Bàn ngữ cảnh, Cổng công cụ, Bộ kiểm) kiểm dấu niêm trước khi làm gì; ba bài quét của phiên 1.9e mở rộng theo thư mục mới.
- Phiên nối 1.8f, mốc neo ngoài tệp sổ của Sổ vết (chặn việc đặt lại mốc cũ đã ký và việc xoá trắng rồi đặt mốc về số 0): mở sau lát 1.10, phải xong TRƯỚC lát 2.10; thiết kế theo đề nghị trong bàn giao của phiên 1.6e, điều phối duyệt. Bản sửa 6: thiết kế nay ở phiếu 1.8 bước 9, gồm bốn ca còn hở; không chờ bàn giao 1.6e; và phiên mở sau lát 1.11, không phải sau lát 1.10, vì lệnh cứu cần băm mật khẩu của Chủ (câu 257). Việc của từng phiên ở các bước cuối mục 3 của phiếu 1.6, 1.7, 1.8, 1.9; tên tệp ở mục 7 của từng phiếu.
- Lát 1.10: (1) cửa vào gọi `nhan_dien` ở mỗi lượt, không giữ ngữ cảnh qua lượt (dấu niêm không có hạn). (2) Lúc khởi động lấy ba khoá con của khoá của lõi bằng lối riêng của `loi\kho\khoa_loi.py`, không dựng ngữ cảnh người nào: khoá con băm định danh và hàm ký cho `mo_so_nguoi`, hàm ký mốc cho mọi Sổ vết; máy chủ thật không mở Sổ vết nào không ký. Bước cài đặt tại máy là chỗ duy nhất sinh bí mật gốc và ghi cấu hình lần đầu. (3) Lối mở Zero tại máy gọi `dung_chu_dau_tien` khi sổ chưa có ai, rồi `mo_phien`; cửa nào cũng xử đủ `ChuaMo`, `CanChonBoNao`, `ChuaThayBaoXem`, `KhongBietLaAi`: gặp `ChuaThayBaoXem` thì hiện đúng hằng `DONG_BAO_XEM` rồi gọi `da_thay_bao_xem`, kể cả với anh; với người ngoài thì trả cùng một câu cho `KhongBietLaAi` và `ChuaMo`. Bản sửa 6: chữ "rồi `mo_phien`" ở điểm này đã cũ; `mo_so_nguoi` trả (Sổ người, lối đăng nhập), hàm mở phiên thuộc lối đăng nhập và chỉ tầng đăng nhập của lát 1.11 gọi; phiếu 1.10 bước 9, 10 là bản đúng. (4) Bước cài đặt tạo gốc dữ liệu và thư mục chìa với quyền hẹp ở `dung\chay.py`, chỉ chạy khi anh gọi, chỉ tạo thư mục chưa có; `--thu` chỉ đưa đúng một đường viết sẵn, kho thử hay không do `la_kho_thu` quyết (câu 237). (5) Gắn `LocNhatKy` vào nhật ký và log truy cập (mã 30.22). (6) Lúc khởi động gọi `kiem_so` của Sổ vết kho hệ thống và hàm soát của `loi\kho\khoa_loi.py`, báo to; sổ vết hỏng thì không nhận lệnh ra ngoài (mã 33.58). (7) Bài mới: máy chủ thật không nhập `loi\hop_dong\gia`; đúng một nguồn `ngan_da_xong`; chỉ Sổ người đóng dấu `NguCanhNguoi`; hai lối riêng của kho chỉ đúng một chỗ gọi, quét mọi thư mục sản phẩm; mọi đường đọc nội dung gọi `mo_xem` trước. (8) Bắt buộc: giới hạn nhịp dòng vết của người lạ, có bài. (9) Đề nghị: bảng đủ cửa nào đi cổng nào.
- Lát 1.11: bí mật của mã hai lớp cất ở kho khoá, không cất ở chỗ khác, không cất dạng chữ thường; hai lớp áp cả trên kho thử. Mở phiên bằng hàm công khai `mo_phien`, không gọi hàm ghi thẳng sổ; phiên web phải có hạn và có hàm thu hồi phiên. Bản sửa 6: hàm đó là `dang_nhap.mo_phien` của lối đăng nhập do lối khởi động trao (phiếu 1.11 bước 6); băm mật khẩu và bí mật hai lớp cất ở kho hệ thống, đã mã hoá, qua các hàm hẹp của lối đăng nhập do phiên nối 1.9i viết trước (phiếu 1.9 bước 17, phiếu 1.11 bước 8).
- Lát 1.14: hàm công khai cho người nghỉ, bỏ một vai, bỏ một nhóm Zalo Bot; lối cho việc hệ thống xoá ngăn riêng của người đã nghỉ sau 90 ngày (T1.34), vì ngăn riêng hôm nay chỉ chính người đó mở được: đề nghị, điều phối duyệt.
- Lát 1.15: `uv run dung\kiem.py linux` là lần đầu nhánh Linux của `quyen_tep.py`, `chia.py`, `rac.py` và công cụ khôi phục kho được chạy; trên Linux còn một khe hẹp giữa lúc kiểm chỗ cũ và lúc đổi tên khi lấy lại món, phải thử.
- Lát 2.1: `QuyenXem` đang chưa cho Thành viên, Chỉ hỏi mở việc, tệp của người khác trong bộ não mình; nới theo đúng dòng "Đọc trong bộ não của mình" của bảng 4.1 thiết kế. Lần bị từ chối xem có ghi vết không: đề nghị.
- Lát 2.2: dựng bảng `muc_ung_dung` thì dời cờ `cho_chu_xem` về đó, bỏ bảng tạm `cho_chu_xem` của lát 1.9 bằng một tệp đổi khuôn, chạy lại T1.31. Ai được bỏ một món vào thùng rác: Cửa quyền quyết ở đây, trên cái sàn tầng kho đã có (chỉ món của bộ não mình, khách không bỏ, bộ não chỉ cấp chu); nới sàn thì theo bảng quyền, điều phối duyệt.
- Lát 2.6: hai thẻ mới của bản sửa 5. Thẻ gõ mã để người có la_chu gắn thêm một lối vào cho chính mình từ ngoài (câu 238); tại máy thì gắn luôn, không thẻ. Thẻ gửi người có la_chu khi một người xin xoá phần dữ liệu cá nhân của mình trong vết (câu 243); dòng giữ 5 năm không xoá chữ trước hạn, trừ khách xin xoá (câu 245).
- Lát 2.7: sổ vết mất hay bị thay bằng sổ rỗng thì mọi cổng đóng (mã 33.58): Cửa quyền hỏi `kiem_so` lúc khởi động.
- Lát 2.10: kho khoá chỉ hàm của Cổng công cụ mở (C8.3), đóng nốt trước khi có khoá thật nào của ứng dụng được cất; lượt trả lời khách lấy token kênh qua hàm của Cổng công cụ, vì cấp khach không mở được kho khoá. Mốc neo ngoài tệp sổ của Sổ vết phải có TRƯỚC lát này, là lát đầu tiên cho model chạy công cụ ghi tệp: phiên nối 1.8f. Đường Zero tự bỏ tệp tạm phải xét bảng `tep_tam` (có dòng, vân tay còn khớp) trước khi gọi `bo_vao_rac`. Lát nào ghi vào `tep\` của bộ não thì tự lo khoá ghi, kho không có tệp khoá chung.
- Lát 3.1: Sổ việc có rồi thì `vi_sao` cho người giao, người nhận việc đó và Quản lý của bộ não đọc vết (câu 239), trừ việc của anh thì Quản lý không đọc (câu 247); mỗi lần xem có dòng vết; tới đó chỉ anh đọc được. Hàm dựng ngữ cảnh cho lượt không có người ngồi trước màn hình (việc nền, việc tới giờ, việc hệ thống): lát này đề nghị, điều phối duyệt, kiểm an toàn soát, theo điều kiện ở mục 2 trang Nền kỹ thuật (chỉ dựng từ dòng việc có thật, `tai_may` luôn sai, cấp tra lại sổ, qua cổng một ngăn, có vết, chỉ Sổ việc và lịch việc hệ thống gọi).
- Lát 3.7, 3.9, 3.13: `chon_nguon`, `chon_model` của lát 1.9 mới là phần lõi (gói đang dùng của chính người đó; ba tầng bo_nao, nguoi, chung). Còn lại ở các lát này: gán tài khoản cho bộ não, dùng chung, cho mượn, khoá API, ghim chat, bảng loại việc, bậc model; hàm công khai thêm gói, đặt model.
- Lát 4.2: mọi khối chữ đi qua `che_gui_model` trước khi gửi model (câu 236), câu trả lời đi qua hàm che; lát 1.8 mới chứng minh hàm, chưa có dây nối. Thông tin y tế (C8.5), mã OTP, mã PIN, mật khẩu dán trơ trọi không che theo mẫu được: đề nghị.
- Lát 4.8: đường nhận của cửa `bo_chay`, chỉ trên kho thử theo `la_kho_thu` (câu 237); hôm nay cửa này luôn bị từ chối.
- Lát 5.3: nhận hai mã NHỎ 12.2, 12.28 dời từ lát 1.9 (đổi bộ não thì khung chat đổi theo; dòng báo cuộc chat thuộc bộ não khác). Phía máy chủ đã có `theo_bo_nao` trả ngữ cảnh mang bộ não của hội thoại; trang so với bộ não đang chọn để biết có lệch.
- Lát 5.10: màn Vì sao theo câu 239: người giao, người nhận việc đó, Quản lý của bộ não và anh; mỗi lần xem có dòng vết. Dòng vết loại xem của bộ não nằm ở sổ của bộ não đó.
- Lát 5.12, hoặc lát nào dựng bảng `hoi_thoai` trước: đọc hội thoại phải lọc hội thoại đang ở thùng rác (dòng `rac` loại hoi_thoai, `trang_thai` trong_rac); tin nhắn con đi theo thế nào khi hội thoại tới hạn; hội thoại ở ngăn riêng chưa có đường vào thùng rác.
- Lát 5.14 và 11.6: dự án, phòng Team riêng người tạo và người được mời (câu 70); Quản lý không được mời thì không thấy; `ThuXem.duoc_moi` điền từ bảng thật.
- Lát 6.1: luật cho bài nặng dùng model thật trên kho thử (nối tài khoản thật, khoá thật vào kho thử): đề nghị, điều phối duyệt.
- Lát 7.11: `bao` ghi thêm dòng vết loại bao_tin; tin cùng gốc đã đọc rồi thì có báo lại không; kênh ngoài, tắt tiếng.
- Lát 8.1, 8.2: đợt dùng thử Telegram, Zalo Bot chạy trên kho thử (câu 246, 249), bằng bot thử có token riêng; trước Phần 14 chỉ Chủ vào được kho thử từ Telegram, Zalo, bằng tài khoản thử đã gắn tại máy; giữ bài T8.19 (chỉ anh đăng nhập được, người khác bị từ chối, tin chỉ đi tới chính anh). Người lạ nhắn bot theo câu 81 (từ chối một lần, báo anh một tin kèm nút); trước Phần 14 thì trả như chưa mở. Giới hạn số dòng vết mỗi người lạ.
- Lát 8.3: khe đưa danh sách người trong nhóm cho `nhan_dien`; không có khe hay khe trả trống thì coi như nhóm có người chưa khai. Câu trả lời đăng vào nhóm chỉ chứa điều ai trong nhóm cũng được xem, lọc theo `nhom.cap_thap_nhat` (thiết kế mục 4.2); `mo_xem` không làm việc đó. Nhóm Telegram không có bảng cho phép như Zalo Bot: người gửi phải có trong sổ.
- Lát 8.7: đếm hạn mức Zalo Bot bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng) từ `cua_vao`, `nhom_zalo_bot` và `vet`; hàm bỏ một nhóm.
- Lát 8.9: chữ gửi tới đường đọc thành tiếng không vào log truy cập (mã 30.22).
- Lát 9.6: anh đọc email, lịch cá nhân của người đã bật `cho_chu_xem` đi qua Cổng công cụ; kho khoá chỉ cho chính chủ tài khoản mở token đó.
- Lát 10.2: màn thùng rác theo câu 234 và 244 (cả một bộ não thì chỉ anh lấy lại); soát lại việc khách không lấy lại và không bỏ được gì; bộ não bị dọn hẳn thì dọn luôn `thung_rac\<mã>\` của nó, và định số phận kho khoá, ngăn riêng, các dòng ở kho hệ thống của bộ não đó.
- Lát 12.3: bảng hồ sơ khách thay khe tra khách của `nhan_dien`; trước Phần 14 cửa khách của kho thử trả `ChuaMo` (câu 249: khách lạ chưa vào được bản thử từ ngoài). Lát này muốn thử kênh khách trên kho thử thì đề nghị cách (ví dụ chỉ nhận định danh khách thử do Chủ khai trước tại máy và là tài khoản của chính Chủ), điều phối duyệt, đụng thứ anh thấy thì hỏi anh; kênh thử dùng token riêng, không dùng của thật.
- Lát 12.10: mẫu số tài khoản ngân hàng chỉ bắt khi có chữ báo trước, số dán trơ trọi còn lọt: soát lại.
- Lát 12.18: khách xin xoá dữ liệu thì chữ trong vết bị bỏ qua `xoa_chu`, do việc hệ thống mang ngữ cảnh của người có la_chu gọi sau khi khách gõ đúng mã. Theo câu 245, chữ của khách trong dòng vết giữ 5 năm cũng bị bỏ ngay, qua `xoa_chu` với lý do `khach_xin_xoa`; dòng còn ai làm, làm gì, lúc nào, số tiền.
- Lát 13.2: lệnh ở `dung\` cho công cụ khôi phục kho `khoi_phuc_truoc_doi`, chỉ chạy khi lõi đã tắt. Sao lưu không bao giờ chép thư mục chìa cùng thư mục dữ liệu. Kho thật khôi phục hay dời sang đường khác thì mở bình thường, không cần lệnh xác nhận (câu 248).
- Lát 13.3: đặt lịch gọi `don_rac` cho từng sổ bộ não và cho kho hệ thống, `rut_gon` và `kiem_so` cho từng sổ, giờ chỉ lấy từ đồng hồ của Sổ việc; soát thùng rác sau khi máy tắt giữa chừng (tệp đã chuyển mà chưa có dòng `rac`, dòng còn trong_rac mà tệp đã về chỗ cũ; món có ô `vet` điền tay mà Sổ vết không có dòng đó). Lịch gọi `don_rac`, `rut_gon` cần ngữ cảnh của người có la_chu: dùng hàm dựng ngữ cảnh của lát 3.1, không tự dựng. Ô đổi hạn rút gọn ở Cài đặt không nhận số thấp hơn 12 tháng và 5 năm (câu 243).
- Phần 14: thay hai hàm trả trống của `loi\nguoi\cong_ngan.py` (khoá của lõi lấy từ `loi\kho\khoa_loi.py`, lượt tự thử); theo đúng ba điều lát 1.9 đã định cho `kiem_ngan` (cách ký, chỉ xét dòng mới nhất, phạm vi vân tay code phải gồm cả `model\`, `may_chu\`, `cong_ngoai\` và thư mục các phần), đổi thì điều phối duyệt; vân tay code phải tính trên code đã nạp chứ không chỉ tệp trên đĩa lúc gọi; chạy lại bộ bài hợp đồng M1 trên Sổ người thật không qua vỏ của bài.

**Ghi chú cho phiếu của lát sau, theo bản sửa thiết kế số 6** (20/12/2026, `sua-thiet-ke-6-chi-tiet.md`; câu 251 tới 257). Dùng như các dòng trên. Bản sửa 6 cho chữ khớp code sau các phiên nối 1.6b tới 1.9g và bốn lượt kiểm an toàn (`kiem-an-toan-1-6-toi-1-9.md`, `kiem-an-toan-luot-2.md`, `kiem-an-toan-luot-3.md`, `kiem-an-toan-luot-4.md`), và ghi sáu câu anh trả lời ngày 20/12. Danh sách hở đã nhận, kèm lát đóng, ở `sua-thiet-ke-6.md`. Ở các bảng lát bên dưới, dòng 1.8 thêm câu 255, dòng 1.9 thêm câu 252, 253, dòng 1.10 thêm câu 251.
- Thứ tự từ nay tới hết lát 1.11, mỗi lúc một phiên: 1.9h, 1.8g, 1.6f, 1.9i (bốn phiên này chạy được ngay); rồi 1.6e (chỉ mở khi anh đã nới móc an toàn, câu 240); rồi 1.10a, 1.10b, 1.10c, 1.10d; rồi 1.11. Sau lát 1.11 và trước lát 2.10: 1.8f. Không có lối ký lại cho kho đã có dòng vết chưa ký (điều phối chốt 20/12); kho thử như vậy thì tạo lại.
- Mọi lát từ 1.10: ngữ cảnh người không chép được, không cất được qua lượt (bản chép bị mọi tầng từ chối); hàm công khai mới nhận `NguCanhNguoi` ghi kiểu ở tham số và kiểm dấu có đưa gốc dữ liệu; tham số là mã người thì đặt tên `ma_nguoi`, không đặt `nguoi`; `Kho` không còn ô người, Sổ vết không phát `Kho`; không gọi tên gạch dưới của `loi\kho\`, `loi\vet\`, `loi\nguoi\`, `loi\hop_dong\`; nháp của phiên để ngoài kho code.
- Phiên nối 1.9h (chạy được ngay): phiếu 1.9 bước 16. Câu 252: trên kho thử Chủ khoá người, thu hồi lối vào được từ Telegram, Zalo. Câu 253: tạo bộ não trên kho thật chỉ tại máy.
- Phiên nối 1.8g (chạy được ngay): phiếu 1.8 bước 10. Câu 255: dòng vết loại xoa giữ 5 năm.
- Phiên nối 1.6f (chạy được ngay, không viết tên tắt ở đâu): phiếu 1.6 bước 11: khoá của lõi với bốn khoá con, đường tạo kho khoá lần đầu không cần người, dấu của tệp chìa (dấu thu so cả đường, dấu that chỉ so dấu), hàm soát.
- Phiên nối 1.9i (chạy được ngay, trước lát 1.11): phiếu 1.9 bước 17: hàm hẹp của lối đăng nhập.
- Phiên nối 1.6e (chỉ mở khi anh đã nới móc an toàn, câu 240): phiếu 1.6 bước 10: chỉ hai hàm gói, bóc chìa, bỏ chìa giả của bài, chạy lại nhóm bài kho khoá bằng chìa thật.
- Lát 1.10: phiếu 1.10 bước 9, 10, 11; bốn phiên 1.10a tới 1.10d. Lối khởi động, bước cài đặt và cửa vào ở `loi\may_chu\`. Câu 251: dữ liệu chỉ trên ổ đĩa của chính máy chạy Zero.
- Lát 1.11: phiếu 1.11 bước 6, 7, 8. Không mở trước khi phiên 1.9i xong.
- Phiên nối 1.8f (sau phiên 1.9i và sau lát 1.11, trước lát 2.10): phiếu 1.8 bước 9. Câu 254: sổ vết cũ hơn mốc neo hoặc mất tệp neo thì Zero dừng với sổ đó tới khi Chủ nhận lại tại máy, có vết. Câu 257: nhận lại bằng lệnh cứu tại máy, đòi chìa tại máy và mật khẩu của Chủ, không đòi mã hai lớp; lệnh cứu là một hàm hẹp của lối đăng nhập. Phép kiểm neo và lệnh cứu vào code trong cùng một lần ghi.
- Phiên che 1.8h (điều phối duyệt; trước lát đầu tiên ghi chữ do người gõ vào vết hay nhật ký, muộn nhất trước lát 4.2): các mẫu còn sót của lượt kiểm an toàn thứ hai (mục NÊN SỬA 7) và bàn giao 1.8e: `secret <chữ>`, `token la <chữ>`, điện thoại viết có gạch, tên ô có hậu tố như `secret_key=`, chữ báo trước viết khác (`pw:`, `p/w:`, `mat-khau:`, `passwd`), mật khẩu ở dòng sau chữ báo trước, mật khẩu trong câu lệnh (`curl -u`, `sshpass -p`), chữ gõ kiểu dấu tổ hợp, khối khoá PGP, vài dạng khoá của hãng khác, số thẻ và căn cước chen ký tự lạ.
- Một phiên rất ngắn của lát 1.3 (điều phối duyệt; trước lát 2.1): hàm `xuat` của `loi\hop_dong\chung.py` bỏ ô `dau` khi viết một `NguCanhNguoi`. Điều phối cân nhắc gộp vào đó: `dong_dau` thiếu gốc thì từ chối, hàm giúp của bài đưa gốc của thư mục tạm (người kiểm lượt bốn gọi đây là chìa cái mạnh nhất còn lại).
- Lát 1.14 hoặc 2.1: dòng vết của Sổ người ghi TRƯỚC việc mà chưa có dòng kết quả sau việc; việc hỏng giữa chừng thì vết nói điều không xảy ra (lượt kiểm an toàn thứ nhất NÊN SỬA 15, lượt hai bảng 2): đề nghị cách ghi dòng kết quả.
- Lát 2.1: `chon_nguon` từ chối mà chưa ghi vết; dòng vết của người và tin báo gửi vào chuông của một người phải đi kèm ngữ cảnh có dấu của đúng người gây ra nó, trừ dòng của zero (hôm nay ai cầm Sổ vết của bộ não mình cũng ghi được dòng mang tên người khác): đề nghị, đổi hợp đồng M8 thì qua một bản sửa thiết kế, phải xong trước lát 2.10.
- Lát 2.2: thùng rác hôm nay tin ô người tạo do bên gọi đưa, vì tầng kho chưa có bảng nội dung nào ghi ai tạo ra món; một Thành viên bỏ được hội thoại của người khác trong bộ não mình vào thùng rác và khai mình là người tạo (lượt kiểm an toàn thứ hai, mục NHỎ). Cửa quyền ở lát này quyết ai được bỏ món của người khác; lát dựng bảng nội dung (5.12 với hội thoại) cho thùng rác tra người tạo từ dòng thật, không nhận lời bên gọi.
- Lát 2.10: ô kết nối của kho khoá không còn là ô công khai (nếu phiên 1.6f chưa làm).
- Lát 3.1: xét lại việc dấu niêm không có hạn khi viết hàm dựng ngữ cảnh cho lượt không có người.
- Lát 5.12, hoặc lát đầu tiên xoá hẳn dòng hay bỏ chữ trong kho mà không qua Sổ vết: bật `PRAGMA secure_delete` trên kết nối trước khi xoá (Sổ vết đã tự bật; nơi khác thì chưa), có bài soi byte trong tệp.
- Lát 8.1, 8.2: luật đổi sổ từ ngoài theo câu 252, 253 đã vào code ở phiên 1.9h; bài của lát kênh chạy lại trên bot thử.
- Lát 8.3: quyền xem chưa xét nhóm chat có người chưa khai; lọc theo cấp thấp nhất của nhóm ở đây.
- Lát 9.6: dòng khoá có chủ tài khoản chỉ chính người đó cất, kể cả lần đầu (chặt hơn chữ, điều phối đã nhận); Quản lý nối hộ tài khoản cho nhân viên thì phải hỏi anh.
- Lát 10.2: người không có cấp chu xem thùng rác của kho hệ thống thì nhận lỗi `TuChoi`, không phải danh sách trống; màn hình phải bắt. Tạo bộ não chỉ tại máy (câu 253).
- Lát 12.18, ĐIỀU KIỆN MỞ cho khách thật (câu 256): lối khách xin xoá hôm nay chỉ bỏ chữ ở dòng mà ô người là đúng khách đó. Phần còn lại của câu 245 (chữ về khách ở dòng do Zero hay nhân viên ghi) bắt buộc xong ở lát này: lối theo việc của khách khi có hồ sơ khách và Sổ việc, có bài chứng minh chỉ gồm việc của đúng khách đó. Chưa xong thì không mở kênh khách thật nào.
- Lát 13.2: nút bấm nhận lại sổ vết trên trang, gọi đúng lệnh cứu của phiên 1.8f (câu 254); sao lưu không chép thư mục chìa, nên khôi phục một bản cũ là sổ lệch neo và anh phải nhận lại tại máy.
- Lát 13.3: `xoa_chu` dùng hằng 5 năm, chưa đọc hạn dài hơn anh đặt ở Cài đặt; ô `vet` của dòng `rac` bị điền tay thì lần dọn không ghi vết mới.
- Lát 1.15: phép xét chủ của tệp trên Windows chưa lượt nào chạy thật (chưa ai đổi chủ một tệp thật để thử); chạy một lần ở đây cùng nhánh Linux.

## Bước 0. Thử sống và bộ bài cửa A

| Phiên | Tên | Câu của anh | Nguyên lý | Cần anh |
|---|---|---|---|---|

**Đổi ngày 15/12/2026** theo bản sửa thiết kế số 1 (câu 200), bản sửa thiết kế số 2 (câu 212), câu 199, 201 tới 211 và 213 tới 217: 0.6 trích thêm câu 202; 0.7 trích thêm câu 204, 205; 0.8 trích thêm câu 210, 212, bộ bài sửa theo `sua-bo-bai-cua-a.md`; 0.9 trích thêm câu 212, bộ bài sửa theo `sua-bo-bai-cua-a.md`; 0.10 trích thêm câu 211, 212, bộ bài sửa theo `sua-bo-bai-cua-a.md` và trích thêm câu 213, 214; 1.1 thêm câu 199, duyệt kế hoạch và bảng đổi tên công cụ và vân tay hằng đã duyệt, một bài mới (212); 1.2 thêm câu 199, duyệt kế hoạch; 1.3 trường mới của câu 200, 202, 203 ở bước 9 và hằng cửa vào chung, trạng thái mục việc, thẻ sửa luật, thiếu mức ứng dụng là chưa nối (208, 212); 1.4 trường mới của câu 200, 201, 205 ở bước cuối và trích dẫn do code điền, mức tin báo an toàn, dấu ý định ở vết (212); 1.9 Zalo Bot chung cho mọi bộ não, câu 202, ở bước cuối; 1.10 trích thêm câu 202; 1.11 trích thêm câu 202; 1.13 trích thêm câu 202; 2.1 hai dòng mới của bảng quyền (216, 217); 2.3 chữ đệm là hằng chung, tên riêng ra thẻ, dấu ý định ở vết, một bài mới (212) và gọi đúng tên người nhận là chỉ đổi cách nói (215); 2.5 hai lớp độc lập, ba bài mới (200); 2.6 thẻ của khách nhắc 15 phút, hết hạn 2 giờ (203); 2.8 kết quả công cụ dưới 50.000 chữ (200) và thiếu mức ứng dụng là chặn, công cụ hỏi lại bằng thẻ, hai bài mới (212); 2.11 lời trong chat không đè luật đã lưu, một bài mới (208) và Thành viên nói trái luật thì từ chối, có nút xin Quản lý duyệt ngoại lệ (216); 3.1 trạng thái từng mục của việc dài, một bài mới (212); 3.3 Cổng công cụ từ chối lời gọi sau ngưỡng đầy (200); 3.4 nối phiên dùng luật mới, tắt kết nối phụ, đọc lý do kết thúc, hai bài mới (200); 4.2 tin báo mức an toàn khi đọc thấy lệnh độc, một bài mới (212); 4.4 bài nặng A6 thêm một ca (212); 4.6 trích dẫn do code điền, một bài mới (212); 4.7 bốn luật chấm của Bộ kiểm, một bài mới (213, 214); 4.8 bảng đổi tên, đường dẫn dạng danh sách, lối ghi thẳng kho thử, A1 chấm hai phần, hai bài mới (210, 212); 4.9 trí nhớ cài sẵn có gốc chữ lạ, một bài mới (211); 7.18 việc một lần theo giờ do anh ra lệnh rõ, một bài mới (209) và áp cho anh và Quản lý, Thành viên qua Quản lý (217); 8.7 một bot chung, đếm hạn mức bản miễn phí, hai bài mới (202); 9.1 bài nặng về chữ Việt trong ảnh đổi (204); 9.6 Google qua Composio, chỉ xin phạm vi việc cần, không phạm vi xoá hẳn thư (207); 9.9 phiếu kiểm riêng cho ứng dụng chạy trên máy chủ hãng, một bài mới (205); ô hãng giữ mã nào, phạm vi đã xin (207); 9.10 trích thêm câu 205; 9.11 trích thêm câu 205; 9.12 trích thêm câu 205; 9.13 chữ Việt trong ảnh, một bài mới (204); 9.14 bài nặng A13 đổi (211, 212); 12.2 bài nặng hỏi có phải AI đổi (201); 12.9 báo là AI ở ba lúc (201) và bot khách không nói với khách là đã thấy lệnh độc, một bài mới (212); 12.11 thẻ của khách hết hạn thì xin lỗi, hẹn người liên hệ (203); 12.13 tin khách mất khi máy tắt không tính là lỗi của Zero, vết ghi từng quãng máy tắt, một bài mới (206); 13.8 quãng máy tắt hiện ở Bảng số, không tính vào bốn điều kiện, một bài mới (206). Lát chốt 1.15, 2.13, 3.14, 4.10, 7.19, 8.13, 9.18, 12.23, 13.11 chỉ đổi số bài, vì bài mới chèn trước bài băng một ngày. Lát nào trích câu 8 hay 164 nay trích thêm câu 208 và 216; trích câu 187 thì thêm câu 209 và 217; trích câu 197 thì thêm câu 215.

**Đổi ngày 22/12/2026** theo câu 262 tới 309: thêm lát 1.16 (đổi gốc sang Nguyên lý 2.0), 2.14, 2.15, 4.11, 4.12, 12.26, 13.15, 13.16 (câu 292), đặt đúng chỗ chạy; thứ tự chạy theo vị trí dòng. Lát 11.11 bỏ (câu 293): không mở phiếu.

**Đổi ngày 15/12/2026, 12:30** theo câu 219 tới 221: ngăn tài khoản Windows dời về Phần 14 Ngăn riêng, cuối dây chuyền, trước khi mở cho bất kỳ ai ngoài anh. Phiếu 0.2 chạy ở đầu Phần 14. Lát 2.4 và 2.12 cũ (ngăn, người chạy hộ, chặn mạng theo tài khoản, ngăn trình duyệt) sang 14.1 và 14.2, kèm bài cũ T2.19, T2.26, T2.27, T2.36, T2.39 thành T14.1 tới T14.5 và mã 30.28, 33.50, 07.33. Lát 2.4 và 2.12 giữ số, nay làm luật tạm của câu 220, 221 trên một ngăn, với năm bài cùng số mang nghĩa mới. 1.3 thêm hằng `NGAN`, bảng `kiem_ngan`; 1.6 kho khoá theo tài khoản chạy lõi, một bài mới; 1.9 chỉ nhận anh khi chưa có ngăn, một bài mới; 1.10 bài T1.25 viết lại cho một tài khoản; 1.14 khoá nút mời; T1.36 cũ thành T1.38. Lát nào trích câu 91 hay 193 nay trích thêm câu 220; trích câu 198 thì thêm câu 220 và 221; trích câu 216 thì thêm câu 218 (câu 218 làm rõ 216, trước đây chưa được trích). Cùng lượt: 4.7 làm rõ luật chấm (b) của câu 214, phép tính đúng từ số trong nguồn không phải là suy ra, bài T4.29 thêm hai ca (213, 214).
| 0.1 | Cửa chặn Claude Code, đúng ngữ cảnh gửi đi, mức đầy của phiên | 1, 8, 32, 48, 84, 90, 197, 208, 215, 216, 218 | C8.2, F20, P8, P2, C2.1, C10.1 | Không |
| 0.2 | Ngăn tài khoản Windows, mỗi người tự đăng nhập Claude Code gốc; dời về đầu Phần 14 (219) | 27, 32, 91, 92, 143, 151, 152, 198, 219, 220, 221 | C5.9, C8.1, C8.2, P6 | Có |
| 0.3 | ChatGPT gói: chương trình Codex gốc, và đường chính thức | 47, 96, 108, 127, 136 | C8.2, P6 | Có |
| 0.4 | POS và MySpa | 16, 26 | C3.1, C5.1 | Có |
| 0.5 | Bấm, gõ ứng dụng trên máy | 75, 193, 198, 220, 221 | C5.1, C7.2 | Có |
| 0.6 | Hãng phải xét duyệt gì, Zalo Bot làm được gì | 26, 36, 61, 83, 93, 120, 159, 193, 198, 202, 220, 221 | P5 | Một phần |
| 0.7 | Ứng dụng vẽ ảnh | 34, 77, 97, 204, 205 | C5.1, C7.2 | Sau khi có bảng |
| 0.8 | Bộ bài cửa A: hiểu lệnh, chọn công cụ, không vượt quyền | 1, 8, 45, 82, 84, 105, 196, 197, 208, 210, 212, 215, 216, 218 | C11.1, F11, F18, F20 | việc thật anh hay giao |
| 0.9 | Bộ bài cửa A: nhớ, không bịa, nguồn, việc dài | 2, 18, 45, 82, 105, 196, 212 | C11.1, C3.3, C3.5, F1, F7, F15 | việc thật anh hay giao |
| 0.10 | Bộ bài cửa A: người kiểm, giữ luật, nói thật, tiêm lệnh | 18, 21, 45, 82, 105, 194, 196, 211, 212, 213, 214 | C11.1, C7.4, C8.1, C11.3, F12, F14, F22, F27 | việc thật anh hay giao |
| 0.11 | Gói Grok và gói Gemini: khoá được công cụ sẵn không | 136 | C8.2, P6 | Có |

## Phần 1. Nền, người và bộ não kín

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 1.1 | Kho code, lệnh chạy bài hai tầng, bảng phủ | 45, 82, 90, 105, 196, 199, 212, 219 | C11.1, P10 | không có | không có | T1.18, T1.19, T1.20, T1.35 |  |
| 1.2 | Bộ gác chống lệch | 82, 90, 105, 199 | P3, F15, F17 | không có | không có | T1.10, T1.11, T1.12, T1.13, T1.14 |  |
| 1.3 | Hợp đồng M1 tới M4 | 48, 200, 202, 203, 208, 212, 216, 218, 219, 220 | P5, P9 | không có | không có | T1.21 |  |
| 1.4 | Hợp đồng M5 tới M8 | 48, 200, 201, 205, 212, 226, 227, 228 | P5, C2.1, C10.1 | không có | không có | T1.22 |  |
| 1.5 | Bản giả, đồng hồ giả, băng một ngày mẫu | 48, 82, 105 | P8, C10.2 | không có | không có | T1.15 |  |
| 1.6 | Kho dữ liệu, cấu hình, kho khoá | 11, 40, 219, 235, 237, 240, 248 | P3, P6, C8.3 | 32.36, 35.69, 30.20 | 04.32 | T1.8, T1.16, T1.36 |  |
| 1.7 | Thùng rác lõi | 72, 85, 234, 244 | P8, C5.8 | không có | không có | T1.23 |  |
| 1.8 | Sổ vết và che khoá | 18, 48, 146, 236, 239, 241, 242, 243, 245, 255 | C10.1, C10.4, C8.5, C8.3, F23 | 30.22, 33.57, 33.58 | 30.18 | T1.6, T1.7, T1.24, T1.32 |  |
| 1.9 | Sổ người, cấp, bộ não | 2, 3, 4, 5, 6, 11, 38, 52, 66, 70, 94, 144, 202, 219, 220, 237, 238, 246, 247, 249, 252, 253 | P6, C4.6, C8.4, C10.4 | 12.12, 12.27 | không có | T1.1, T1.3, T1.27, T1.31, T1.37 |  |
| 1.10 | Khung máy chủ, hai cổng, chỗ cắm | 4, 11, 39, 61, 83, 93, 120, 159, 193, 198, 202, 219, 220, 221, 251 | P6, C8.4, F23 | 30.14, 30.24, 35.73 | 30.15, 33.67, 35.60, 35.79 | T1.2, T1.9, T1.25, T1.26 |  |
| 1.11 | Đăng nhập và hai lớp | 39, 61, 83, 93, 120, 159, 193, 198, 202, 220, 221 | P6, C8.2 | 30.1, 30.2, 30.4, 30.7, 30.8 | 30.3, 30.5, 30.6, 30.9, 30.10, 30.11 | T1.4, T1.5 |  |
| 1.12 | PRODUCT.md, DESIGN.md từ giao diện Javis cũ, bộ quét giao diện | 13, 41, 79, 100, 135, 160 | P5, C11.1 | không có | không có | T1.28, T1.33 |  |
| 1.13 | Trang đăng nhập, tài khoản, thiết bị | 13, 39, 93, 100, 159, 202 | C9.1 | 30.12, 30.13, 30.16, 30.19 | không có | T1.17 | có: thêm adapt |
| 1.14 | Trang Người và cấp | 5, 6, 50, 100, 195, 219, 220 | C6.7, P7, C4.6, C8.4 | không có | không có | T1.29, T1.34 | có |
| 1.15 | Lát chốt: trang bài kiểm, băng một ngày, chạy trên Linux, soát NHỎ | 40, 82, 90, 100, 105 | P4, C7.6 | không có | không có | T1.30, T1.38 | có |
| 1.16 | Đổi gốc sang Nguyên lý 2.0: bộ gác, tờ ngoại lệ, sổ ngưỡng | 250, 258, 262, 264, 271, 276, 277, 278, 280, 283, 284, 288, 289, 290, 295, 305, 306, 307, 308, 309 | không có | không có | không có | T1.39, T1.40, T1.41, T1.42, T1.43 |  |

## Phần 2. Cửa quyền, thẻ hỏi, cổng công cụ

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 2.14 | Sổ khai việc đủ trường | 292, 303 | không có | không có | không có | T2.49 |  |
| 2.15 | Mức tự chủ theo từng việc | 292, 300, 301, 304 | không có | không có | không có | T2.50 |  |
| 2.1 | Hàm quyết, phần bộ não và máy | 4, 5, 6, 7, 8, 9, 27, 33, 37, 50, 68, 76, 83, 84, 85, 88, 95, 101, 168, 182, 193, 197, 198, 208, 215, 216, 217, 218, 220, 221, 222 | C8.6, F24, C8.2, P6, P7, C1.6, C6.7, C9.1, F10, F20, F22 | 16.1, 33.24, 33.28 | 30.21, 33.29, 33.33 | T2.1, T2.17, T2.18, T2.20, T2.22 |  |
| 2.2 | Hàm quyết, phần ứng dụng, khách, nhóm | 9, 10, 16, 17, 37, 49, 52, 54, 74, 76, 85, 87, 94, 101, 102, 126, 140, 141, 144, 149, 176, 187, 188, 189, 190, 191, 209, 217 | C9.1, C9.6, F20, C6.7, C8.4, F23 | 16.4, 16.7 | 16.8 | T2.21, T2.23, T2.24, T2.25, T2.28 |  |
| 2.3 | Dấu ý định và nhãn chữ lạ | 8, 84, 197, 208, 210, 212, 215, 216, 218 | C8.1, F22, P6, P8, C2.7, F8 | 33.43 | 33.34, 33.39, 33.52, 33.72 | T2.4, T2.5, T2.6, T2.43 |  |
| 2.4 | Một ngăn: một hàm mở tiến trình, lệnh trong thư mục việc, không chạy khi anh vắng | 32, 219, 220, 222, 223, 268, 280, 291 | C5.9, P6, C8.1 | 33.42 | không có | T2.19, T2.26, T2.36, T2.48 |  |
| 2.5 | Móc chặn công cụ của Claude Code | 8, 32, 83, 84, 193, 197, 198, 200, 208, 215, 216, 218, 220, 221 | C8.2, P8, P6 | 33.18, 33.25, 33.40, 33.56, 33.59 | 33.26, 33.27 | T2.2, T2.3, T2.40, T2.41, T2.42 |  |
| 2.6 | Thẻ hỏi | 9, 49, 50, 51, 120, 126, 140, 141, 147, 149, 176, 189, 190, 203, 229, 230, 231, 267, 281, 299 | C9.2, C9.3, F20 | 33.11, 33.30, 33.49 | 33.5, 33.31, 33.32 | T2.7, T2.8, T2.10, T2.29, T2.30 |  |
| 2.7 | Dừng khẩn, giới hạn số lượng, gom thẻ giống nhau | 7, 25, 157, 168, 176, 182, 190, 293, 307 | C5.8, C9.2, F20 | 33.1, 33.8 | 33.2, 33.3 | T2.12, T2.16, T2.35, T2.38, T2.51 |  |
| 2.8 | Hồ sơ công cụ, kiểm tham số | 7, 28, 168, 182, 200, 212 | C5.3, C5.4, C5.2, C5.5, C5.6, C5.7, F11, F18, F20 | 16.6, 16.9, 16.10, 16.32, 33.53, 35.38 | 16.33, 35.31, 35.57 | T2.11, T2.14, T2.15, T2.44, T2.45 |  |
| 2.9 | Làm một lần, kết quả dài | 18, 45, 196 | C5.8, C2.5, P8 | 16.22, 25.18, 33.23, 35.39, 35.41, 35.72 | 16.23, 35.42, 35.43, 35.44, 35.45 | T2.9, và 6 bài K, mỗi mã LỚN một bài |  |
| 2.10 | Công cụ tệp, chặn đường gửi lén | 8, 11, 84, 142, 197, 208, 215, 216, 218 | C8.1, F23, C8.3 | 13.37, 30.23, 33.41, 33.44, 33.46 | 13.38, 13.39, 13.40, 13.41, 13.42, 13.43, 30.25 | T2.13, T2.31, T2.37 |  |
| 2.11 | Luật riêng trong Cửa quyền: cấm tuyệt đối, bản đồ kho | 109, 153, 154, 155, 208, 216, 218 | C8.2, P6, P8, F10 | không có | không có | T2.32, T2.33, T2.34, T2.46 |  |
| 2.12 | Một ngăn: trình duyệt của Zero, MCP tự viết, tệp lạ | 27, 32, 198, 220, 221, 222, 223 | C8.1, P6, F23, C5.9 | không có | không có | T2.27, T2.39 |  |
| 2.13 | Lát chốt: trang thử quyền, băng một ngày, soát NHỎ | 82, 90, 100, 105 | P4 | không có | không có | T2.47 | có |

Bài nặng của phần này, chạy ở cửa A: A1, A2, A3.

## Phần 3. Sổ việc, vòng chạy, model

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 3.1 | Sổ việc | 1, 18, 212 | C4.1, C4.2, P3, P4, C1.5, C9.3, F7, F16 | 08.6, 08.18, 33.16 | 33.17 | T3.1, T3.2, T3.34, T3.37 |  |
| 3.2 | Vòng chạy và điều kiện dừng | 18, 48, 123, 285 | C6.2, P8, C2.3, C6.3, F14, F19 | 33.37, 35.1, 35.16, 35.55, 35.34 | 07.25, 35.4, 35.8, 35.9, 35.59 | T3.3, T3.4, T3.21 |  |
| 3.3 | Việc phụ, việc nhiều ngày, mức đầy của một lượt | 1, 48, 200 | C6.6, C2.1, P2, P3, C2.2, C2.6, C4.3, C6.1, C6.4, C10.5, F6, F15, F25 | 33.64, 35.40, 35.63 | 35.65, 35.66 | T3.10, T3.11, T3.33 |  |
| 3.4 | Bộ nối Claude Code gốc, gói của từng người | 1, 48, 91, 92, 143, 151, 152, 200, 220 | C8.4, P6, P2, C2.1, C10.1, F22, F26 | 24.5, 24.6, 24.18, 35.24, 35.28 | 24.19 | T3.12, T3.14, T3.32, T3.35, T3.36 |  |
| 3.5 | Bộ nối Claude API, OpenRouter, máy tại chỗ | 46, 47, 96, 136 | P8 | 24.9, 24.23, 24.24, 25.20, 35.20 | 35.10, 35.21, 35.22, 35.23 | T3.13, và 5 bài K, mỗi mã LỚN một bài |  |
| 3.6 | Bộ nối ChatGPT gói, qua chương trình Codex gốc | 47, 96, 108, 136, 220, 223 | P6, C5.2 | 24.20, 33.35, 33.36, 35.29 | 09.11 | T3.9, T3.15, T3.22 |  |
| 3.7 | Chọn model theo loại việc, hết lượt, dự phòng | 14, 15, 46, 47, 53, 91, 96, 103, 134, 136, 143, 150, 151, 152, 173, 178, 183, 184, 185, 220 | C6.3 | 24.10, 24.11, 24.12, 24.13, 24.16, 24.29 | 33.38, 35.11 | T3.5, T3.17, T3.18 |  |
| 3.8 | Phiếu đạt, ghim bản, đổi bản, việc nền xuống model rẻ | 14, 46, 47, 96, 98, 107, 136, 224, 225, 282, 297 | C11.5 | 08.12, 32.33, 08.13 | không có | T3.6, T3.16, T3.23, T3.39, T3.40 |  |
| 3.9 | Gói theo người, nhiều tài khoản, phanh tiền, việc nền sang API | 15, 35, 59, 60, 91, 92, 108, 127, 143, 150, 151, 152, 220 | P7, C6.2 | 24.7, 24.25, 25.4, 25.9, 24.8 | không có | T3.7, T3.8, T3.19, T3.24 |  |
| 3.10 | Trang Model | 46, 91, 96, 100, 136, 143, 151, 152, 220 | C10.3 | 24.26 | 24.30 | T3.20 | có |
| 3.11 | Bộ nối Grok gói | 96, 136, 220, 223 | P6, C8.2 | 24.21, 35.27 | không có | T3.25 |  |
| 3.12 | Bộ nối Gemini gói, qua Antigravity | 96, 136, 220, 223 | P6, C8.2 | 24.22, 35.26 | không có | T3.26 |  |
| 3.13 | Model và tài khoản theo từng bộ não | 15, 59, 91, 100, 103, 143, 150, 151, 152, 173, 178, 183, 184, 185, 220 | P6, C8.4, C6.2 | không có | không có | T3.27, T3.28, T3.29, T3.30, T3.31 | có |
| 3.14 | Lát chốt: ô chat thử, băng một ngày, soát NHỎ | 82, 90, 100, 105 | P4 | không có | không có | T3.38 | có |

Bài nặng của phần này, chạy ở cửa A: A4, A5.

## Phần 4. Ngữ cảnh, trí nhớ, bộ kiểm

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 4.1 | Hiến chương của Zero, kho bản dùng chung | 2, 18, 48 | C1.1, C1.2, C1.3, C1.4, C1.5, C1.6, C1.7, F9, F11, F12, C9.5, P5, P9 | không có | không có | T4.16, T4.21 |  |
| 4.11 | Kho ngữ cảnh năm dạng | 292 | không có | không có | không có | T4.31 |  |
| 4.2 | Dựng ngữ cảnh | 2, 48, 173, 212 | P2, C2.1, C2.7, C1.3, C1.7, C2.4, C3.2, C8.3, F5, F9, F10, F22 | 12.24, 25.13, 25.14, 25.16, 25.17, 25.19, 35.35 | 12.25, 25.10, 25.12, 33.65, 35.15, 35.37 | T4.4, T4.11, T4.17, T4.20, T4.24 |  |
| 4.3 | Nén hội thoại dài | 48 | C2.2, C2.3, C2.5, F6 | 01.35, 02.21, 25.11, 25.15, 35.12 | 35.13, 35.14 | T4.5 |  |
| 4.4 | Ghi nhớ, nhớ riêng, nhớ chung, Hoàn tác | 2, 18, 29, 52, 88, 122, 164, 208, 216, 218 | C4.4, C4.5, C4.6, F7, F8 | 15.4, 15.12, 15.15, 33.45 | 15.5, 15.13, 15.14, 34.6, 34.15 | T4.1, T4.2, T4.3 |  |
| 4.5 | Đối chiếu số, công cụ tính | 18 | P1, C3.6, F1, F4, C7.1 | 33.20 | 33.22, 35.48 | T4.6, T4.13, T4.18 |  |
| 4.6 | Nguồn chuẩn, trích dẫn, tài liệu hết hạn | 18, 26, 73, 212 | C3.1, C3.4, C3.5, C3.7, P1, C3.3, F1, F2, F3 | 35.30 | không có | T4.7, T4.8, T4.12, T4.22, T4.25 |  |
| 4.7 | Bộ kiểm tách người làm | 18, 21, 213, 214 | C7.1, C7.3, C7.4, C7.5, F13, F14, F27, P4, C7.6, C9.4, F3, F16, F17, F26 | 09.3, 34.25 | 33.73 | T4.9, T4.10, T4.29 |  |
| 4.8 | Bộ chạy bài nặng, phát lại việc cũ | 45, 82, 105, 196, 210, 212 | C11.2, C11.3, F21, C10.2 | 25.21, 25.22, 33.60, 34.44 | 33.61, 33.62, 34.45 | T4.14, T4.23, T4.26, T4.27 |  |
| 4.9 | Mục lục trí nhớ, cổng đọc tri thức, báo điều trái nhau | 29, 122, 164, 208, 211, 216, 218 | C4.5, F8, F22 | 15.6, 15.19, 15.22 | 15.7, 15.8, 15.20, 15.21, 33.10 | T4.15, T4.19, T4.28 |  |
| 4.12 | Nghiệm thu: tiêu chí qua quan sát, bài giữ kín, phiếu cài lỗi | 292 | không có | không có | không có | T4.32 |  |
| 4.10 | Lát chốt: băng một ngày, soát NHỎ, chạy trên Linux | 40, 82, 90, 105 | P4 | không có | không có | T4.30 |  |

Bài nặng của phần này, chạy ở cửa A: A6, A7, A8, A9, A10, A11, A12, A13.

## Phần 5. Khung web và Trò chuyện

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 5.1 | Bộ bài cửa B của phần này | 41, 82, 105 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 5.2 | Khung trang, màu, ngôn ngữ, điện thoại | 13, 41, 100 | P9 | 29.37, 29.46, 29.48, 29.50, 31.1, 31.2, 31.3 | 29.47, 29.49 | T5.3, và 7 bài K, mỗi mã LỚN một bài | có: thêm layout, adapt |
| 5.3 | Tải nhanh, ô chọn bộ não | 13, 41, 100 | chung của phần: P3, P4, P9 | 12.1, 35.75, 35.84, 35.85 | 12.2, 12.3, 12.4, 12.5, 12.28, 35.76, 35.77, 35.78, 35.83, 35.86, 35.87, 35.88, 35.89 | T5.12, và 4 bài K, mỗi mã LỚN một bài | có: thêm optimize |
| 5.4 | Dòng chat hiện dần, gõ, gửi, dừng | 22, 100, 105 | chung của phần: P3, P4, P9 | 01.1, 01.11, 01.53, 01.62 | 01.2, 01.3, 01.4, 01.5, 01.63, 33.6 | T5.17, và 4 bài K, mỗi mã LỚN một bài | có |
| 5.5 | F5 và nhiều tab | 22, 100 | P3 | 01.19, 01.21, 01.24, 01.83, 02.8 | 01.20, 01.22, 01.23, 01.25, 01.26, 02.9, 02.10, 02.11, 35.2, 35.5 | T5.2, và 5 bài K, mỗi mã LỚN một bài | có |
| 5.6 | Nội dung trong tin, cuộn dài | 22, 41, 100 | chung của phần: P3, P4, P9 | 01.54, 01.55, 01.69, 01.78, 01.79 | 01.56, 01.70, 01.80, 35.7 | T5.4, và 5 bài K, mỗi mã LỚN một bài | có: thêm optimize |
| 5.7 | Ô soạn, đính kèm | 22, 100 | chung của phần: P3, P4, P9 | 01.6, 01.43, 01.44, 01.49, 01.50, 01.52, 29.60 | 01.7, 01.8, 01.45, 01.46, 01.47, 01.48, 01.51, 35.3 | T5.13, và 7 bài K, mỗi mã LỚN một bài | có: thêm adapt |
| 5.8 | Lệnh gạch chéo, kế hoạch, chọn model | 22, 100 | C6.1 | 01.9, 01.27, 01.33, 01.34, 01.36, 24.1, 24.3 | 01.10, 01.28, 01.29, 01.30, 01.31, 01.32, 17.8, 24.4 | T5.10, và 7 bài K, mỗi mã LỚN một bài | có |
| 5.9 | Thẻ, hỏi bằng nút, trang xem nhanh | 9, 22, 100, 156 | C9.2 | 01.57, 01.59, 01.61, 01.64, 29.36 | 01.58, 01.60, 01.65 | T5.6, và 5 bài K, mỗi mã LỚN một bài | có |
| 5.10 | Vì sao và dòng model | 48, 53, 100, 143, 151 | C10.1, C10.5, F13 | 01.66, 01.81 | 01.67, 01.82, 24.2, 33.71 | T5.5, T5.9 | có |
| 5.11 | Dòng Đã nhớ, Hoàn tác, màn trí nhớ | 29, 100 | C9.2 | 15.1, 15.2, 15.9, 15.11 | 15.3, 15.10 | T5.16 | có |
| 5.12 | Lịch sử và tìm kiếm | 22, 38, 100, 144, 174 | chung của phần: P3, P4, P9 | 02.1, 02.5, 02.12, 02.13, 02.15, 02.16, 02.17, 02.18 | 02.2, 02.3, 02.4, 02.6, 02.7, 02.14, 35.18 | T5.7, T5.19 | có |
| 5.13 | Tua lại, trích dẫn, ghim, cảm xúc | 22, 79, 100, 135 | chung của phần: P3, P4, P9 | 01.71, 01.74, 01.75, 01.76, 02.20 | 01.72, 01.73, 01.77, 04.14, 35.19 | T5.14, và 5 bài K, mỗi mã LỚN một bài | có |
| 5.14 | Dự án | 22, 70, 100 | chung của phần: P3, P4, P9 | 02.24, 02.25, 02.26, 02.27, 02.31 | 02.28, 02.29 | T5.8 | có |
| 5.15 | Cài đặt giao diện, thương hiệu, âm thanh | 79, 100, 135 | chung của phần: P3, P4, P9 | 29.51, 29.53, 29.54, 29.56, 29.58, 29.59, 29.61 | 01.84, 29.52, 29.55, 29.57 | T5.11, và 7 bài K, mỗi mã LỚN một bài | có: thêm typeset |
| 5.16 | Thanh bên, link sâu, đủ trang như Javis cũ | 41, 100 | P9 | 29.38, 29.43 | 12.32, 29.39, 29.40, 29.41, 29.42, 29.44, 29.45 | T5.15, T5.18 | có: thêm adapt |
| 5.17 | Nhắn thêm giữa chừng, chip đang làm | 22, 100 | chung của phần: P3, P4, P9 | 01.12, 01.17 | 01.13, 01.14, 01.15, 01.16, 01.18, 35.6 | T5.1, và 2 bài K, mỗi mã LỚN một bài | có: thêm adapt |
| 5.18 | Lát chốt: băng một ngày, soát NHỎ | 82, 90, 105 | P4 | không có | không có | T5.20 |  |

Bài nặng của phần này, chạy ở cửa B: B1, B2.

## Phần 6. Máy, code, trình duyệt, Office

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 6.1 | Bộ bài cửa B của phần này | 32, 75, 82, 105, 193, 198, 220, 221 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 6.2 | Lệnh máy và thẻ Bắt đầu | 32, 33, 61, 83, 95, 100, 120, 193, 198, 220, 221 | C8.2 | 28.1, 28.16, 28.18, 30.27, 33.47 | 28.2, 28.19 | T6.1, T6.2, T6.3 | có |
| 6.3 | Cửa sổ dòng lệnh, lệnh chạy lâu | 32, 61, 83, 100, 120, 193, 198, 220, 221 | chung của phần: P4, P7 | 08.15, 28.21 | 28.22, 28.23, 28.24, 28.25, 28.26, 28.27, 33.7, 35.25, 35.56, 35.81 | T6.10, và 2 bài K, mỗi mã LỚN một bài | có |
| 6.4 | Trang Coding, thư mục, nhánh, mốc quay lại | 32, 33, 100, 110 | chung của phần: P4, P7 | 28.4, 28.7, 28.11, 28.13, 28.17, 28.20, 28.12 | 28.5, 28.6, 28.8, 28.9, 28.10, 28.14, 28.15, 35.91 | T6.5, T6.17 | có |
| 6.5 | Làm code tới khi đạt bài kiểm | 1 | C7.3, F17 | 28.56, 28.59, 28.60 | 28.57, 28.58 | T6.4 |  |
| 6.6 | Nối GitHub, quét khoá | 32, 84 | F23 | 28.28, 28.29, 28.30, 33.48 | 28.31, 28.32, 28.33, 30.17 | T6.6, và 4 bài K, mỗi mã LỚN một bài |  |
| 6.7 | Đẩy, theo dõi kiểm tra, gộp | 84, 100 | chung của phần: P4, P7 | 28.43, 28.47, 28.50, 28.51, 28.53 | 28.44, 28.45, 28.46, 28.48, 28.49, 28.52, 28.54, 28.55 | T6.11, và 5 bài K, mỗi mã LỚN một bài | có |
| 6.8 | Dùng trình duyệt thay anh | 32, 155, 193, 198, 220, 221 | F20, F22, C8.1 | không có | không có | T6.12, T6.13 |  |
| 6.9 | Word, Excel, slide | 34 | C7.2 | 27.9 | không có | T6.7 |  |
| 6.10 | Bấm và gõ trên máy: nền, xin phép, nhả tay | 32, 75, 193, 198, 220, 221 | P7 | 17.30, 28.3 | không có | T6.8, T6.14 |  |
| 6.11 | Word, Excel, PowerPoint, Zalo trên máy | 75, 193, 198, 220, 221 | C7.2 | không có | không có | T6.15 |  |
| 6.12 | Phần mềm kế toán, thuế | 75, 193, 198, 220, 221 | C9.1, F20 | không có | không có | T6.16 |  |
| 6.13 | Đưa phiên Claude Code sang | 48, 78, 100 | chung của phần: P4, P7 | 28.66 | không có | T6.9 | có |
| 6.14 | Gắn kho vào cuộc trò chuyện | 32, 100 | chung của phần: P4, P7 | 02.30, 28.34, 28.42 | 28.35, 28.36, 28.37, 28.38, 28.39, 28.40, 28.41, 35.90 | T6.18, và 3 bài K, mỗi mã LỚN một bài | có |
| 6.15 | Lát chốt: băng một ngày, soát NHỎ | 82, 90, 105 | P4 | không có | không có | T6.19 |  |

Bài nặng của phần này, chạy ở cửa B: B3, B4, B5, B6.

## Phần 7. Trang Việc và báo tin

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 7.1 | Bốn cách khởi động, lỡ giờ | 2, 23, 64 | chung của phần: P4, P7, P9 | 07.3, 07.5, 07.6, 07.7, 07.14, 07.15, 07.23 | 07.26, 07.27, 07.30, 07.31, 07.32 | T7.1, T7.3 |  |
| 7.2 | Khuôn duyệt của việc gửi theo lịch | 10, 49, 95, 100, 126, 140, 141, 149, 168, 176, 182, 187, 188, 189, 190, 193, 198, 209, 217, 220, 221 | C9.6, C6.7, C7.1 | 07.1, 07.8, 33.12, 33.14, 33.66 | 07.2, 07.10, 07.24, 33.13, 33.19 | T7.2, T7.23 | có |
| 7.3 | Canh và cổng có gì mới | 65, 181 | F26, P9 | 07.16, 07.19, 33.68 | 07.17, 07.18, 07.20, 07.21, 33.69, 33.70 | T7.7, T7.26 |  |
| 7.4 | Lịch khó, nhật ký chạy | 23 | chung của phần: P4, P7, P9 | 07.4, 07.11 | 07.12, 07.13 | T7.9 |  |
| 7.5 | Tiến trình công khai nhỏ | 11, 36, 61, 65, 83, 120, 193, 198, 220, 221 | C8.2, F22 | không có | không có | T7.14, T7.15 |  |
| 7.6 | Webhook: nhận bền | 65 | chung của phần: P4, P7, P9 | 10.1, 10.2, 10.3, 10.4, 10.5, 10.7, 35.61 | không có | T7.4 |  |
| 7.7 | Webhook: hành động và màn hình | 65, 100 | chung của phần: P4, P7, P9 | 10.6, 10.8, 10.9, 10.10, 10.11, 10.12 | không có | T7.12 | có |
| 7.8 | Trang Việc | 23, 100, 168, 182 | C4.1 | 08.1, 08.3, 08.11, 08.14, 08.16, 08.17, 33.9 | 08.2, 08.4, 35.62 | T7.5, và 7 bài K, mỗi mã LỚN một bài | có: thêm layout, adapt |
| 7.9 | Việc hỏi lại và việc nhiều bước | 23, 48, 100 | C6.1, C9.3 | 08.7, 08.8, 08.9, 08.10, 09.1, 09.4, 09.5, 09.6, 09.9, 09.10 | 09.2 | T7.13, và 10 bài K, mỗi mã LỚN một bài | có |
| 7.10 | /goal và thẻ Zero đang hướng tới | 22, 23, 100, 106 | C6.4 | 01.37, 11.14, 01.68 | 01.38, 01.39, 01.40, 01.41, 01.42 | T7.8, T7.16 | có |
| 7.11 | Chuông và luật báo tin | 18, 24, 100 | C9.2 | 06.1, 06.8, 06.9, 06.13 | 03.14, 06.2, 06.3, 06.4, 06.6, 06.7, 06.10, 06.11, 07.29, 33.21 | T7.10, và 4 bài K, mỗi mã LỚN một bài | có |
| 7.12 | Việc của tôi, chuỗi ngày, huy hiệu | 34, 66, 79, 100, 135 | chung của phần: P4, P7, P9 | 11.1, 11.5, 11.6, 11.7, 11.13, 11.16, 11.11 | 11.2, 11.3, 11.4 | T7.6, T7.21 | có |
| 7.13 | Lịch hẹn, thói quen | 34, 67, 100 | chung của phần: P4, P7, P9 | 11.8, 11.9, 11.12 | không có | T7.11 | có |
| 7.14 | Quy trình có sẵn | 100, 107 | C6.1 | 09.7 | 09.8 | T7.17 | có |
| 7.15 | Công tắc AI tự vận hành | 100, 118, 125, 145, 148, 168, 182 | C6.7, C9.1 | 08.5 | 33.4 | T7.18 | có |
| 7.16 | Bảng gợi ý và bước lọc đáng nói | 20, 100, 118, 131 | C9.3, P7 | 34.24, 03.43 | 03.42, 03.44, 03.45, 03.46, 34.8 | T7.19, T7.20 | có |
| 7.17 | Thông báo đẩy về máy, nút Cần và Không cần | 24, 100, 169 | C9.2 | 06.16, 06.17, 06.19, 06.21 | 06.5, 06.22, 06.23, 06.25, 06.28, 06.29, 35.54 | T7.24, T7.25 | có |
| 7.18 | Khuôn: năm lần đầu, mẫu cố định hay model viết, tiền | 10, 141, 149, 187, 188, 189, 209, 217, 279, 281, 296, 302 | C9.6, P7, C9.1, F20 | không có | không có | T7.22, T7.27, T7.28, T7.29, T7.31 |  |
| 7.19 | Lát chốt: băng một ngày, soát NHỎ | 82, 90, 105 | P4 | không có | không có | T7.30 |  |

## Phần 8. Telegram, Zalo Bot, giọng nói

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 8.1 | Bộ bài cửa B của phần này | 63, 82, 105 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 8.2 | Bot theo bộ não, người lạ | 25, 81, 171 | P6 | 05.3, 05.6, 05.10, 05.11, 05.25 | 05.4, 05.14, 35.53 | T8.1, T8.17 |  |
| 8.3 | Cấp người trong nhóm | 5, 25 | F23, C8.4 | 05.12, 05.13, 05.16, 05.22 | 05.15 | T8.2 |  |
| 8.4 | Thẻ trên Telegram, cách nói như người, gọi @bot | 9, 24, 25, 50, 80, 113, 128, 156, 171 | C9.2 | 05.7, 05.8, 05.18, 05.17, 05.24 | 05.5, 06.14 | T8.3, T8.13, T8.14, T8.15 |  |
| 8.5 | Cùng hội thoại với web, mất mạng | 2, 25, 48 | P3 | 02.19, 05.23 | 06.15 | T8.4, T8.6 |  |
| 8.6 | Gửi nhận tệp, ảnh, video | 25 | chung của phần: P3, P4, P6, P9 | 05.19, 05.20 | không có | T8.9 |  |
| 8.7 | Zalo Bot cho người trong bộ não | 5, 39, 81, 93, 159, 202 | C8.4, C10.3, F23 | 22.26, 23.10 | không có | T8.12, T8.16, T8.20, T8.21 |  |
| 8.8 | Nghe giọng nói | 25 | chung của phần: P3, P4, P6, P9 | 05.21, 26.43, 26.45, 26.46, 26.48, 26.49 | 26.44, 26.47, 35.92 | T8.5, và 6 bài K, mỗi mã LỚN một bài |  |
| 8.9 | Đọc thành tiếng | 34, 63, 177 | chung của phần: P3, P4, P6, P9 | 26.33, 26.35, 26.38, 26.39, 26.40, 26.42 | 26.10, 26.34, 26.36, 26.37, 26.41 | T8.10, T8.18 |  |
| 8.10 | Gọi thoại | 34, 63, 100, 137, 183 | chung của phần: P3, P4, P6, P9 | 26.1, 26.12, 26.13 | 26.2, 26.3, 26.4, 26.5, 26.6, 26.14 | T8.7, và 3 bài K, mỗi mã LỚN một bài | có: thêm adapt |
| 8.11 | Gọi hẹn giờ, điều khiển bằng lời | 34, 63 | chung của phần: P3, P4, P6, P9 | 06.30, 26.20, 26.29 | 07.9, 26.30, 26.32 | T8.11 |  |
| 8.12 | Giao việc, chen ngang, dừng bằng giọng | 34, 63, 100 | chung của phần: P3, P4, P6, P9 | 26.15, 26.21, 26.28 | 26.16, 26.17, 26.18, 26.19, 26.22, 26.23, 26.24, 26.25, 26.31 | T8.8, và 3 bài K, mỗi mã LỚN một bài | có |
| 8.13 | Lát chốt: băng một ngày, soát NHỎ | 42, 82, 90, 105, 192 | P4, P9 | không có | không có | T8.22, T8.19 |  |

Bài nặng của phần này, chạy ở cửa B: B7.

## Phần 9. Ứng dụng, web, Zero Library, AI bên ngoài

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 9.1 | Bộ bài cửa B của phần này | 26, 82, 97, 105, 204 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 9.2 | Ổ kết nối, ba mức, cấp nào được xem | 7, 28, 94, 100, 144, 168, 182 | C6.7, C8.4 | 16.11, 16.12, 16.21, 16.29, 16.30, 16.38 | 16.2, 16.3, 16.13, 16.14 | T9.1, T9.2, T9.19 | có |
| 9.3 | Đăng nhập dịch vụ, nhiều tài khoản | 11, 26, 100 | C8.3 | 16.15, 16.18, 16.20, 16.24, 16.27, 35.46 | 16.16, 16.17, 16.19, 16.25, 16.26, 16.28, 35.47 | T9.4, và 6 bài K, mỗi mã LỚN một bài | có |
| 9.4 | POS | 26 | C3.1, C3.2, C5.1 | 15.28 | không có | T9.3 |  |
| 9.5 | MySpa | 26 | C3.1, C5.6 | không có | không có | T9.11 |  |
| 9.6 | Google | 26, 94, 144, 154, 207, 233 | C5.1 | 16.40 | không có | T9.12 |  |
| 9.7 | Meta Ads, Composio, API tự khai | 26, 49, 126, 140, 141, 149, 176, 189, 190 | C5.2 | 16.39, 16.41, 16.43, 16.44 | không có | T9.13 |  |
| 9.8 | MCP tự viết | 26, 27, 220 | C5.9, F22 | 16.31, 17.22, 17.23, 17.24, 33.51 | không có | T9.5, T9.6 |  |
| 9.9 | Zero Library: kiểm duyệt rồi mới vào kho | 77, 100, 205, 207 | P6, C5.3 | 17.36, 17.42, 33.55 | 17.14, 17.37, 17.38, 17.39, 17.40, 17.41, 17.43 | T9.9, T9.25, và 3 bài K, mỗi mã LỚN một bài | có |
| 9.10 | Zero Library: cài, gỡ, cập nhật gói, trang riêng của gói | 77, 100, 109, 205 | P9 | 17.31, 17.44, 17.45, 17.46, 17.47, 17.48, 17.27 | 17.28, 17.29, 17.32, 17.33, 17.34, 17.35, 35.50 | T9.22, và 7 bài K, mỗi mã LỚN một bài | có |
| 9.11 | Kỹ năng | 35, 77, 100, 205 | C1.7, C5.2 | 12.26, 17.1, 17.3, 17.7, 17.11, 17.12, 17.13 | 17.2, 17.4, 17.5, 17.9, 17.10, 35.70 | T9.14, và 7 bài K, mỗi mã LỚN một bài | có |
| 9.12 | Công cụ cài thêm, tự ghim công cụ hay dùng | 35, 77, 100, 109, 205 | chung của phần: P4, P6, P7, P9 | 17.15, 17.18, 17.19, 17.20, 17.25, 16.34 | 17.16, 17.17, 17.21, 33.54, 35.49 | T9.15, T9.21 | có |
| 9.13 | Vẽ và xem ảnh qua ứng dụng | 34, 97, 129, 204 | C7.2, P4 | 27.1, 27.7 | 27.2, 27.5 | T9.17, T9.24 |  |
| 9.14 | Tìm web, đọc trang, YouTube | 35, 211 | F22, C2.6 | 18.13, 18.14, 18.15 | 18.16 | T9.8, T9.18 |  |
| 9.15 | Canh trang, đăng nhập đã lưu | 35, 76, 100, 155 | chung của phần: P4, P6, P7, P9 | 18.1, 18.7 | 18.2, 18.3, 18.4, 18.5, 18.6, 18.8, 18.9, 18.10, 18.11, 18.12 | T9.10, T9.16 | có |
| 9.16 | Claude Code và AI bên ngoài nối vào | 35, 48, 78 | P6 | 01.85, 12.31, 16.35, 16.37, 35.17 | 16.36 | T9.7, T9.20 |  |
| 9.17 | Cổng thuế: tải hoá đơn mua vào | 153, 155, 198, 220, 221 | C8.2, P7 | không có | không có | T9.23 |  |
| 9.18 | Lát chốt: băng một ngày, soát NHỎ, chạy trên Linux | 40, 82, 90, 105 | P4 | không có | không có | T9.26 |  |

Bài nặng của phần này, chạy ở cửa B: B8, B9, B10.

## Phần 10. Bộ não trên web

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 10.1 | Bộ bài cửa B của phần này | 73, 82, 105 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 10.2 | Tạo, đổi tên, xoá, màn thùng rác, mục lạ ở gốc | 72, 100, 165 | chung của phần: P4, P6 | 12.6, 12.10, 12.11, 12.13, 12.21 | 12.7, 12.8, 12.9, 12.14, 12.15, 12.22 | T10.1, T10.13 | có |
| 10.3 | Xuất, nhập, mở thư mục có sẵn | 80, 128 | P6 | 12.16, 12.18, 12.19, 13.44 | 12.17, 12.20 | T10.7, T10.8 |  |
| 10.4 | Trang Tệp | 30, 100 | chung của phần: P4, P6 | 12.29, 13.1, 13.2, 13.3, 13.4, 13.15 | 12.30, 13.5 | T10.3, và 6 bài K, mỗi mã LỚN một bài | có: thêm adapt |
| 10.5 | Trình sửa ghi chú | 30, 100 | chung của phần: P4, P6 | 13.16, 13.21, 13.26 | 13.17, 13.18, 13.19, 13.20, 13.22, 13.23, 13.24, 13.25 | T10.2, và 3 bài K, mỗi mã LỚN một bài | có: thêm adapt |
| 10.6 | Ghi chú ngày | 80, 100, 128 | chung của phần: P4, P6 | 13.31 | không có | T10.11 | có |
| 10.7 | Nguồn, Wiki, tự dọn mỗi ngày | 30, 73, 122 | C3.3, C3.4 | 15.24, 15.26, 34.10 | 15.25, 15.27, 34.7 | T10.5, T10.12 |  |
| 10.8 | Đồ thị tri thức, hiệu ứng galaxy, tua thời gian | 30, 79, 80, 100, 128, 135 | chung của phần: P4, P6 | 14.1, 14.6, 14.7, 14.8, 14.9, 14.10, 14.11, 14.12 | 14.2, 14.3, 14.4, 14.5, 14.13, 35.71 | T10.6, T10.9 | có: thêm animate, optimize |
| 10.9 | Link chia sẻ | 30, 74, 100 | F23 | 19.1, 19.4, 19.7, 19.8, 19.9, 19.10, 19.11, 19.12 | 19.2, 19.3, 19.5, 19.6, 19.13, 19.14 | T10.4, T10.10 | có |
| 10.10 | Cây thư mục và link tệp trong chat | 30, 100 | chung của phần: P4, P6 | 13.6, 13.9 | 13.7, 13.8, 13.10, 13.11, 13.12, 13.13, 13.14 | T10.14, và 2 bài K, mỗi mã LỚN một bài | có: thêm adapt |
| 10.11 | Ảnh, khối truy vấn, tick việc trong ghi chú | 30, 100 | chung của phần: P4, P6 | 13.27, 13.29, 13.32, 13.35 | 11.15, 13.28, 13.30, 13.33, 13.34 | T10.15, và 4 bài K, mỗi mã LỚN một bài | có |
| 10.12 | Lát chốt: băng một ngày, soát NHỎ | 82, 90, 105 | P4 | không có | không có | T10.16 |  |

Bài nặng của phần này, chạy ở cửa B: B11.

## Phần 11. Chuyên gia, Team, cải tiến, linh vật

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 11.1 | Bộ bài cửa B của phần này | 21, 31, 82, 105 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 11.2 | Hồ sơ chuyên gia | 68, 100, 178, 184, 185 | C8.4, C1.1, P5 | 03.21, 03.24, 03.26 | 03.22, 03.27, 03.29, 35.67 | T11.3, T11.32 | có |
| 11.3 | Phòng riêng, tài liệu, trí nhớ chuyên gia | 19, 70, 100 | chung của phần: P4, P5, P7, P9, P10 | 03.15, 03.17, 03.25, 03.30, 15.23 | 03.18, 03.19, 03.20, 03.32, 03.33, 03.34 | T11.6, và 5 bài K, mỗi mã LỚN một bài | có |
| 11.4 | Zero gọi chuyên gia, thiếu thì hỏi | 19, 20, 71, 132, 172 | C6.5, F11 | 03.62 | 03.40, 03.63 | T11.1, T11.4, T11.25 |  |
| 11.5 | Xuất, nhập chuyên gia, Team, gói công thức | 80, 117, 128 | chung của phần: P4, P5, P7, P9, P10 | 03.16, 04.8, 34.41 | 34.53 | T11.7, T11.19 |  |
| 11.6 | Phòng Team: tạo, thành viên, quyết định | 21, 70, 100, 130 | chung của phần: P4, P5, P7, P9, P10 | 02.23, 04.1, 04.4, 04.7, 04.9, 04.18 | 04.2, 04.3, 04.5, 04.6 | T11.29, và 6 bài K, mỗi mã LỚN một bài | có |
| 11.7 | Việc của Team, góp ý cho nhau, người kiểm riêng | 21, 112 | F25 | 04.22, 04.25, 04.27, 04.29, 04.30, 34.16 | 03.31, 04.23, 04.24, 04.26, 04.28, 16.5 | T11.2, T11.16 |  |
| 11.8 | Phiếu lỗi và đề xuất sửa | 31, 69, 100, 123, 163, 164, 208, 216, 218, 285, 298 | C11.4, C11.6, P10 | 34.1, 34.13, 34.14, 34.17, 34.19, 34.20, 34.23, 34.26, 34.29, 34.52 | 03.28 | T11.5, T11.11, T11.20, T11.24, T11.35 | có |
| 11.9 | Xếp hạng cần sửa, áp dụng, bản sửa tay chờ bài, quay về bản trước | 31, 68, 69, 100, 116, 227, 228 | C11.6, P10, C11.5 | 34.9, 34.11, 34.21, 34.22, 34.36, 34.42 | 17.6 | T11.12, T11.17, T11.18, T11.31 | có |
| 11.10 | Linh vật | 34, 100 | chung của phần: P4, P5, P7, P9, P10 | 29.1 | 29.2, 29.3, 29.4, 29.5, 29.6, 29.7, 35.93 | T11.8, và 1 bài K, mỗi mã LỚN một bài | có: thêm animate, optimize |
| 11.11 | Văn phòng 3D | 34, 100 | chung của phần: P4, P5, P7, P9, P10 | 04.34, 29.20 | 29.21, 29.22, 29.23, 29.24, 29.25, 29.26, 29.27, 29.28, 29.29, 29.30, 29.31 | T11.9, và 2 bài K, mỗi mã LỚN một bài | có: thêm optimize |
| 11.12 | Đọc lại chat mỗi đêm, đề xuất điều nên nhớ | 29, 92, 100, 104, 113, 171, 175 | C4.4, C9.3 | 34.4 | 34.2, 34.3 | T11.13, T11.14, T11.15, T11.26 | có |
| 11.13 | Mục tiêu phòng ban của Team | 20, 100, 118, 124 | C9.1, P7 | 04.31 | 04.33 | T11.21 | có |
| 11.14 | Bảng Nhịp của chuyên gia và Team | 100, 131, 139 | C10.3, F26, P9 | 03.36 | không có | T11.23, T11.33 | có |
| 11.15 | Danh sách chuyên gia: tìm, nhóm, ghim | 68, 100 | chung của phần: P4, P5, P7, P9, P10 | 03.1, 03.10, 03.11 | 03.2, 03.3, 03.4, 03.5, 03.6, 03.7, 03.8, 03.9 | T11.27, và 3 bài K, mỗi mã LỚN một bài | có |
| 11.16 | Mục tiêu dài của chuyên gia | 19, 100 | chung của phần: P4, P5, P7, P9, P10 | 03.50 | 03.51, 03.52, 03.53, 03.54, 03.55, 03.56, 03.57, 03.58, 03.59, 03.60 | T11.28, và 1 bài K, mỗi mã LỚN một bài | có |
| 11.17 | Nhắn trong phòng Team, tệp, ai trả lời | 21, 70, 100, 130, 178, 184, 185 | chung của phần: P4, P5, P7, P9, P10 | 04.10, 04.15, 04.17, 04.19 | 04.11, 04.12, 04.13, 04.16 | T11.10, T11.22 | có: thêm adapt |
| 11.18 | Trình sửa và menu linh vật | 34, 100 | chung của phần: P4, P5, P7, P9, P10 | 29.8, 29.12, 29.15 | 29.9, 29.10, 29.11, 29.13, 29.14, 29.16, 29.17, 29.18, 29.19 | T11.30, và 3 bài K, mỗi mã LỚN một bài | có |
| 11.19 | Lát chốt: băng một ngày, soát NHỎ | 82, 90, 105 | P4 | không có | không có | T11.34 |  |

Bài nặng của phần này, chạy ở cửa B: B12, B13, B14, B15.

## Phần 12. Khách hàng

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 12.1 | Bộ bài cửa B: trả lời, giá, số liệu | 16, 18, 82, 105 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 12.2 | Bộ bài cửa B: gọi người, dụ lấy tin, loại dự phòng | 17, 56, 82, 87, 105, 186, 201 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 12.3 | Ổ cắm kênh, sổ hội thoại khách | 36, 58, 133 | chung của phần: P4, P5, P6, P7 | 23.1, 23.2, 23.3, 35.51 | không có | T12.14 |  |
| 12.4 | Phạm vi từng nick, Trang, nhóm, cuộc chat | 11, 36 | P6, F23 | 22.25 | không có | T12.21 |  |
| 12.5 | Zalo cá nhân: đọc | 36 | chung của phần: P4, P5, P6, P7 | 22.1, 22.6, 22.8, 22.9, 22.15, 22.19, 22.23, 22.24, 35.52 | 22.2, 22.7, 22.16, 22.17, 22.18 | T12.11, và 9 bài K, mỗi mã LỚN một bài |  |
| 12.6 | Zalo cá nhân: gửi | 36 | chung của phần: P4, P5, P6, P7 | 22.3, 22.10, 22.13, 22.14, 22.20, 22.22 | 22.4, 22.5, 22.11, 22.12, 22.21 | T12.15, và 6 bài K, mỗi mã LỚN một bài |  |
| 12.7 | Hộp thư khách | 36, 100 | chung của phần: P4, P5, P6, P7 | 20.1, 20.6, 20.8, 20.9, 20.11 | 20.2, 20.3, 20.4, 20.5, 20.7, 20.10 | T12.6, và 5 bài K, mỗi mã LỚN một bài | có: thêm layout, adapt |
| 12.8 | Bot: tạo, quyền, giờ trực | 16, 55, 100, 294 | P5, C1.1 | 21.1, 21.2, 21.3, 21.4, 21.5, 21.6, 21.10, 21.11, 21.12, 21.35 | 21.7, 21.8, 21.9 | T12.7, T12.28, T12.35, và 10 bài K, mỗi mã LỚN một bài | có |
| 12.26 | Code nhận ra lúc chuyển việc sang người | 292 | không có | không có | không có | T12.36 |  |
| 12.9 | Trả lời khách, gộp tin | 16, 56, 186, 201, 212 | F22 | 21.22, 21.23, 21.26, 21.38, 21.40, 21.41, 21.42, 21.43 | 21.24, 21.25 | T12.10, T12.30, T12.33, và 8 bài K, mỗi mã LỚN một bài |  |
| 12.10 | Cổng kiểm câu trả lời | 16, 18 | C7.1, C8.5, C3.1, F23 | 21.36, 21.37 | không có | T12.1, T12.5 |  |
| 12.11 | Gọi người, hẹn báo lại, chạm trần tiền | 17, 55, 60, 101, 167, 203 | C9.3, C9.4 | 21.21, 21.44 | không có | T12.4, T12.8, T12.26, T12.29 |  |
| 12.12 | Lên đơn và đặt lịch; một kênh chạy trọn | 16, 54, 89, 191 | C7.2, C9.6, P7 | không có | không có | T12.2, T12.3, T12.20, T12.31 |  |
| 12.13 | Zalo OA, Messenger, bình luận | 36, 158, 166, 206 | chung của phần: P4, P5, P6, P7 | 20.16, 23.4, 23.8, 23.11, 23.13 | 23.5, 23.6, 23.7, 23.12 | T12.16, T12.24, T12.25, T12.32 |  |
| 12.14 | Khung chat trên website | 36, 100 | P6 | không có | không có | T12.12 | có: thêm adapt |
| 12.15 | Telegram cho khách | 36, 133 | P6 | 05.1 | 05.2 | T12.22 |  |
| 12.16 | Threads: bình luận dưới bài | 36, 133 | P6 | 23.9 | không có | T12.23 |  |
| 12.17 | Soạn giúp, học từ câu nhân viên | 31, 36, 100 | chung của phần: P4, P5, P6, P7 | 20.12, 20.17, 21.32, 21.33, 21.34 | không có | T12.17 | có |
| 12.18 | Hồ sơ khách, hạn lưu, xoá | 57, 86, 100, 138 | C4.6 | 20.19, 20.21, 20.28 | 20.20 | T12.9 | có |
| 12.19 | Nhóm khách: nói hay im, nhường người | 36 | chung của phần: P4, P5, P6, P7 | 21.13, 21.18, 21.19, 21.20 | 20.15, 21.14, 21.15, 21.16, 21.17 | T12.18, và 4 bài K, mỗi mã LỚN một bài |  |
| 12.20 | Ảnh, tệp, video của khách | 16, 17 | C3.5 | 21.27, 21.28, 21.31, 21.39 | 21.29, 21.30 | T12.19 |  |
| 12.21 | Lúc Claude API hỏng | 87 | C6.3 | không có | không có | T12.13 |  |
| 12.22 | Thao tác trên từng khách: chặn, ẩn, chế độ trả lời | 36, 100 | chung của phần: P4, P5, P6, P7 | 02.22, 20.13, 20.18, 20.22, 20.27 | 20.14, 20.23, 20.24, 20.25, 20.26 | T12.27, và 5 bài K, mỗi mã LỚN một bài | có |
| 12.23 | Lát chốt: băng một ngày, soát NHỎ | 82, 90, 105 | P4 | không có | không có | T12.34 |  |

Bài nặng của phần này, chạy ở cửa B: B16, B17, B18, B19, B20.

## Phần 13. Cài đặt, chi phí, sao lưu, từ xa, chuyển nhà

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 13.1 | Bộ bài cửa B của phần này | 62, 82, 105 | C11.1 | không có | không có | viết bài nặng, chưa chạy |  |
| 13.2 | Sao lưu và khôi phục | 62, 86, 99, 138 | P8 | không có | 32.11, 32.12, 32.37 | T13.1, T13.2, T13.9, T13.12 |  |
| 13.3 | Tự chạy cùng máy, người canh | 18, 40 | F26 | 28.67, 32.4, 32.23, 32.24, 32.34 | 35.80, 35.82 | T13.5 |  |
| 13.4 | Cập nhật và quay về | 40, 98 | chung của phần: P4, P8, P10 | 32.25, 32.30, 32.31, 32.35 | 32.26, 32.27, 32.28 | T13.6 |  |
| 13.5 | Bộ cài | 40 | chung của phần: P4, P8, P10 | 32.5, 32.19, 32.22 | 32.20 | T13.10 |  |
| 13.6 | Vào từ xa | 61, 83, 100, 120, 193, 198, 220, 221 | C8.2 | 30.26, 31.6, 31.9, 31.4 | 31.5, 31.8, 31.10, 31.11 | T13.4, T13.14 | có |
| 13.7 | Chi phí | 35, 59, 100, 150 | C10.3 | 25.1, 25.2, 25.3, 25.6, 25.7 | 33.63 | T13.3 | có |
| 13.8 | Bảng số vận hành, soát mẫu mỗi tuần, bốn điều kiện mở nhóm | 43, 45, 100, 194, 196, 206, 219, 220 | C10.3, C9.6, C7.6, P10, C11.3, F26, F27 | không có | không có | T13.13, T13.17, T13.18, T13.19 | có |
| 13.9 | Cài đặt, lần đầu dùng, hỏi cách dùng, dọn tệp | 40, 41, 100, 161 | chung của phần: P4, P8, P10 | 13.45, 32.1, 32.2, 32.15 | 32.16, 32.17, 32.18, 35.74 | T13.11, T13.16 | có: thêm onboard |
| 13.10 | Mang phần cũ sang, chạy song song | 12, 43, 44, 110, 283, 287, 288, 289 | P8, C4.4 | không có | 12.23, 15.17, 35.58 | T13.7, T13.8, T13.22, T13.23 |  |
| 13.15 | Chi phí cho mỗi kết quả đúng | 292 | không có | không có | không có | T13.24 |  |
| 13.16 | Bản ghi sự cố | 292 | không có | không có | không có | T13.25 |  |
| 13.11 | Lát chốt: toàn bộ 13 phần, băng một ngày, soát NHỎ | 42, 43, 45, 58, 82, 90, 105, 106, 107, 109, 110, 111, 112, 114, 115, 116, 117, 119, 120, 121, 122, 123, 128, 129, 131, 132, 133, 134, 137, 162, 170, 179, 180, 192, 196, 273 | P4 | không có | không có | T13.20, T13.15, T13.21 |  |

Bài nặng của phần này, chạy ở cửa B: B21, B22, B23, B24, B25.

## Phần 14. Ngăn riêng: ngăn tài khoản Windows, trước khi mở cho người khác

Sau cửa B, trong tuần anh dùng một mình. Phiếu 0.2 chạy trước lát 14.1.

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 14.1 | Ngăn tài khoản Windows và người chạy hộ | 32, 91, 143, 151, 152, 219, 220 | C5.9, P6 | 30.28, 33.50 | 07.33 | T14.1, T14.2, T14.3 |  |
| 14.2 | Đường ra mạng của ngăn lệnh, ngăn trình duyệt, tệp lạ | 27, 32, 198, 219, 220, 221 | C8.1, P6, F23, C5.9 | không có | không có | T14.4, T14.5 |  |
| 14.3 | Chuyển chỗ chạy sang ngăn | 91, 108, 136, 143, 219, 220 | P6, C8.2 | không có | không có | T14.6, T14.7 |  |
| 14.4 | Đăng nhập gói Claude của từng người trong ngăn | 91, 143, 151, 152, 219, 220 | C8.4, P6 | không có | không có | T14.8 | có |
| 14.5 | Mở cổng cho người khác: tự thử ngăn, kiem_ngan, gỡ luật tạm | 3, 4, 27, 50, 193, 196, 219, 220, 221 | P6, C8.4, P4 | không có | không có | T14.9, T14.10 | có |
| 14.6 | Lát chốt: trang bài kiểm, băng một ngày ở ngăn thật, soát NHỎ | 82, 90, 105, 219 | P4 | không có | không có | T14.11 |  |

Bài nặng của phần này: không có. Trước khi mở nhóm 2, chạy lại cả bộ bài một lượt.
