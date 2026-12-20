---
type: project
created: 2026-12-20
updated: 2026-12-20
---
Đạt để dựng lát 1.10

# Kiểm an toàn độc lập, lượt sáu: chạy lại L1, L2, S1 sau phiên 1.6g và tìm đường vòng quanh chỗ vừa sửa

**Kết luận: ĐẠT ĐỂ DỰNG LÁT 1.10 (không tính phiên giữ chìa 1.6e).**

- Ba ca L1, L2, S1 chạy lại bằng đúng cách của lượt năm: CẢ BA ĐÃ CHẶN.
- Có một đường vòng còn mở, đã chạy thật: **lệnh `ATTACH` của SQLite trên ô `nd` của BẤT KỲ `Kho` nào** (ví dụ `Kho` của bộ não mình). Qua đó một Chỉ hỏi xoá trắng được bảng khoá, một Thành viên lấy được bí mật gốc của lõi (ghép với `doc_chia`) và ký lại được mốc sổ vết. Hậu quả của L1 và S1 vì vậy vẫn tới được bằng cửa khác.
- Em xếp đường này vào hở ĐÃ NHẬN "mở thẳng tệp dữ liệu" (nhóm 1, hạn Phần 14), vì nó là mở tệp SQLite bằng một câu SQL. Nhưng nó dùng một vật được trao hợp lệ và không gọi `noi_tho`, và chưa tài liệu nào nhắc tới. Câu "còn đúng một ngoại lệ là `mo.noi_tho`" của bàn giao 1.6g vì vậy chưa đủ.
- Không chặn việc DỰNG lát 1.10: trước Phần 2 không code nào ngoài tầng nền cầm một `Kho`, và chưa có đường từ mạng. Phải ghi vào danh sách hở và quyết trước lát 2.x (xem cuối).

## Cách kiểm

- Đọc: bàn giao `ban-giao-1-6g.md`, toàn bộ phần đổi của `loi\kho\` giữa `79a7a2d` và HEAD, `doi_khuon.py`, tệp bài `test_lot_luot_nam.py`.
- CHẠY THẬT trên một bản `git clone` mới của `D:\Zero` ở commit `39731d3`, tại `...\scratchpad\k5b\`, bằng `python.exe` của `D:\Zero\.venv`, không dùng `uv`, lệnh nào cũng có giới hạn thời gian. Nháp ở `k5b\.nhap\`.
- Bộ bài trên bản chép: 1.664 xanh, 1 đỏ. Bài đỏ là `test_kho_that_qua_bo_gac`, lời đỏ là "`.nhap/tg.py` nằm ngoài mục 7 của phiếu 1.6": do tệp nháp của em nằm trong bản chép lúc chạy, không phải lỗi code.
- Phần dựng thế giới thử dùng chìa giả của bài và vài hàm gạch dưới để gieo người. "Lối khởi động" được mô phỏng bằng một lần lấy đủ bốn khoá con ngay sau cài đặt. Lời tấn công chỉ dùng tên công khai; chỗ nào em phải ra ngoài mô hình (đọc thẳng tệp) đều ghi rõ.
- Không đưa đường mạng nào xuống hệ tệp.

## 1. Chạy lại đúng ba ca (đã chạy thật)

| Ca | Kết quả | Chặn ở, lời lỗi |
|---|---|---|
| L1: Thành viên, Chỉ hỏi, Quản lý, Chủ gọi `mo.mo_kho(noi, nc, "khoa", "khoa")`, có và không cờ tạo | Đã chặn | `mo.py` `mo_kho`: "kho khoá: không mở bằng hàm mở công khai, với bất kỳ ai" |
| L1: loại là lớp con của `str` mang chữ khoa; loại viết HOA; loại he_thong với tên khoa | Đã chặn | Cùng câu trên; "loại kho hay cờ tạo không đúng"; "không có kho 'he_thong' của 'khoa'" |
| L2 bước 1: `mo.mo_khoa_cho_loi`, `khoa_loi.mo_khoa_cho_loi` | Đã chặn | `AttributeError`: tên không còn |
| L2 bước 4: `mo.mo_kho(noi2, nc2, "khoa", "khoa", tao=True)` | Đã chặn | Như L1 |
| L2 bước 5, khi em tự chép bản mã bằng kết nối thẳng (ngoài mô hình) để thử riêng lớp tệp chìa | Đã chặn | `chia.py` `_tach_dau`: "tệp chìa phục vụ một kho khoá khác (mã riêng ... không khớp)". `soat` kê mọi mã |
| L2: khoá con của lõi qua gốc giả; cài đặt lần đầu vào thư mục chìa thật qua gốc giả mới | Đã chặn | `ThieuChia` như trên; "đã có tệp chìa" |
| S1: lấy lại cả bốn việc, bằng cùng `NoiDuLieu` và bằng `NoiDuLieu` tự dựng | Đã chặn | `khoa_loi.py`: "đã được lấy một lần trong tiến trình này, không trả lần hai" |
| S1: cắt hai dòng cuối sổ vết đã ký rồi xin khoá ký mốc để ký lại | Đã chặn | Không lấy được khoá; `kiem_so().lanh` sai, "mốc cuối: chữ ký không khớp" |
| Chỗ nhỏ: cài đặt trong thư mục con của gốc thật | Đã chặn, không tệp nào sinh ra | "gốc nằm bên trong một thư mục đã có kho hệ thống hay kho khoá" |

Tên công khai còn lại của bốn mô-đun (đã liệt kê bằng máy): `mo` còn `mo_kho`, `mo_he_thong`, `mo_so_bo_nao`, `mo_rieng`, `mo_he_thong_cho_so_nguoi`, `noi_tho`, `can_nguoi`, `don_wal`, `la_kho_da_mo`, `la_kho_thu`, `Kho`. `khoa_loi` còn đúng ba hàm. `chia` còn `doc_chia`, `tao_chia_tep`. `KhoKhoa` chỉ có `cat`, `mo`, `soat`, `dong`, `duong`.

## 2. Đường vòng quanh chỗ vừa sửa

### Còn mở (đã chạy thật)

**V1. `ATTACH` trên ô `nd` của một `Kho` bất kỳ là một `noi_tho` thứ hai.**
- Chỗ: ô `nd` của `Kho` loại bộ não, hệ thống, ngăn riêng là ô công khai theo thiết kế (`mo.py`, lớp `Kho`). Kết nối SQLite nào cũng nhận lệnh `ATTACH DATABASE <đường tệp>`.
- Tái hiện 1, kho thử, Chỉ hỏi: `kb = mo.mo_so_bo_nao(NoiDuLieu(goc), nc, bo_nao)`; `kb.nd.execute("ATTACH DATABASE ? AS k", (đường khoa.sqlite,))`; `DELETE FROM k.khoa`. Kết quả: bảng khoá còn 0 dòng, kể cả dòng khoá của lõi; Chủ không mở được khoá chung. Đây đúng là hậu quả của L1.
- Tái hiện 2, kho thử, Thành viên: cũng `ATTACH`, đọc `k.ma_rieng` và dòng loi; `chia.doc_chia(noi.chia, "thu", goc, mã riêng)` ra chìa thô; giải ra bí mật gốc; dẫn ra đúng khoá ký mốc. Ký lại mốc của sổ vết đã cắt đuôi: `kiem_so().lanh` là đúng. Chốt "lấy một lần" của S1 không dính tới đường này.
- Tái hiện 3, cùng Thành viên: `ATTACH` tệp `he_thong.sqlite`, đọc được bảng `nguoi`. Tức bộ não kín và "kho hệ thống chỉ cấp chu" cũng vòng được bằng lệnh này (điều này có từ trước 1.6g).
- Trigger của `ma_rieng` chặn `UPDATE` qua `ATTACH`, nhưng `DROP TRIGGER k.ma_rieng_khong_sua` rồi sửa thì được (đã chạy).
- Xếp hạng: cùng hạng "mở thẳng tệp dữ liệu, không qua Zero" đã nhận. Khác ở chỗ: không gọi `noi_tho`, không gọi `sqlite3.connect`, chỉ cần một `Kho` được trao hợp lệ, mà mô hình kẻ tấn công của lời giao CÓ trao. Em đã tìm trong bốn báo cáo kiểm, bản sửa 6 và trang Nền kỹ thuật: không chỗ nào có chữ `ATTACH`.
- Hệ quả cho câu hỏi về `noi_tho`: xem mục 2.3.

**V2. Chép cả `khoa.sqlite` thật sang gốc giả: làm được CHỈ bằng tên công khai.**
- Người sửa xếp ca này vào "mở thẳng tệp trên đĩa". Với mô hình của em vẫn làm được mà không đọc tệp bằng tay: cầm `Kho` của một bộ não trên gốc thật (ví dụ do việc nền của Chủ mở rồi trao cho công cụ), chạy `ATTACH DATABASE <khoa.sqlite thật> AS k` rồi `VACUUM k INTO <gốc giả>\khoa.sqlite`.
- Sau đó như L2 cũ: `dung_chu_dau_tien` trên gốc giả với mã Chủ và mã bộ não thật, `mo_so_nguoi`, `mo_phien`, `da_thay_bao_xem`, `nhan_dien`, `mo_kho_khoa(noi_gia, nc_gia).mo(mã)`. Kết quả chạy: ra đúng giá trị thật của khoá chung và token riêng. Bản chép mang mã riêng thật nên chìa bóc được.
- Khoá con của lõi qua bản chép: bị chốt S1 chặn (theo mã riêng), vì lối khởi động đã lấy cả bốn việc.
- Em cũng chạy ca chép bằng `shutil` (ngoài mô hình): kết quả y hệt.

**V3. Chốt "lấy một lần" (S1): ba chỗ còn hở.**
- Việc lối khởi động CHƯA lấy thì người khác lấy được: em cho lối khởi động lấy ba việc, bỏ `ky_kiem_ngan`; code khác tự dựng `NoiDuLieu` lấy ngay được khoá đó. Lối khởi động phải lấy ĐỦ bốn việc, kể cả việc chưa dùng.
- Ai lấy TRƯỚC thì được: em cho code khác lấy `ky_moc_vet` trước lối khởi động. Nó cầm khoá; lối khởi động nhận `TuChoi` "đã được lấy một lần". Zero có dừng hay không là việc của lát 1.10, hôm nay chưa có code nào để thử. Lời lỗi là `TuChoi` chung, không có lớp riêng để lối khởi động nhận ra "có kẻ lấy trước".
- `importlib.reload(loi.kho.khoa_loi)` đặt lại sổ chốt: sau lệnh đó em lấy lại đủ bốn khoá con, đúng bằng khoá thật. Cùng họ với "thay hàm, gán đè" đã nhận ở nhóm 1, nhưng là hàm của thư viện chuẩn trên một tên công khai, và nay ba chốt theo tiến trình (một Sổ người một gốc, lấy khoá con một lần, cài đặt nối tiếp) đều dựa vào biến cấp mô-đun.
- `importlib.reload(loi.kho.mo)`: Sổ người đang chạy hỏng ngay (`la_kho_thu` không nhận `Kho` cũ). Sổ người thứ hai trên cùng gốc thì trong lần chạy của em bị dừng ở cổng một ngăn ("cần kho hệ thống đã mở"); em không đi tiếp bằng cách nạp lại thêm mô-đun khác.

### Đã chặn (đã chạy thật)

- Gốc viết HOA, gốc có đoạn hai chấm, gốc qua lối nối: `noi.py` `goc_that` từ chối trước khi tới chốt.
- Gốc thật ghép thư mục chìa khác (rỗng): `ThieuChia`, không tiêu lần lấy.
- Tám luồng cùng xin lại một việc đã lấy: cả tám `TuChoi`.
- Mã riêng: `Kho` loại khác mang ô `ma_rieng` rỗng; không tên công khai nào trả mã riêng của kho khoá. `doc_chia` với mã sai hay mã trống: `ThieuChia`. Ghi đè mã riêng của kho giả bằng mã thật qua kết nối thẳng: trigger chặn (muốn qua phải bỏ trigger, tức đã cầm kết nối thô).
- "Ghi mã riêng trùng mã thật trước khi trigger có hiệu lực": bảng, mã và trigger sinh trong CÙNG một giao dịch của bước đổi khuôn 0003 (đọc `doi_khuon.py`: mỗi bước chạy trọn trong một `BEGIN IMMEDIATE ... COMMIT`), nên không có khe giữa. Muốn có tệp kho giả mang mã thật thì phải tự dựng tệp, hoặc chép cả tệp (V2).

### 2.3. Về `mo.noi_tho`

- Nhận: `noi_tho(duong: Path, cho_ms=5000)`, trả `sqlite3.connect(duong, ...)`. Không xét người, không xét gốc, không xét loại kho, không xét quyền tệp. Đã chạy: `mo.noi_tho(noi.khoa)` trả kết nối, đọc được bảng khoá.
- Ai đưa được đường của kho khoá: bất kỳ code nào biết thư mục gốc (đường nằm trong cấu hình và trong ô `duong`, `goc` của mọi `Kho`, trong kết quả `ve_kho()` của Sổ vết). Không cần ngữ cảnh, không cần `NoiDuLieu`.
- Ba chỗ gọi trong sản phẩm, đều ở `loi\kho\`: `mo.py` hai chỗ, `doi_khuon.py` một chỗ.
- Có nên đóng trước lát 1.10: NÊN, vì rẻ (đổi thành tên gạch dưới, ba chỗ gọi) và nó là cửa duy nhất cho code KHÔNG cầm `Kho` nào. Nhưng phải nói thật: đóng `noi_tho` không đóng được hạng này, vì V1 cho cùng thứ đó tới bất kỳ ai cầm một `Kho`. Không bắt buộc trước 1.10.

## 3. Bài mới của phiên 1.6g

Em đọc cả 11 ca. Các ca L1, L2 (mã riêng), S1, chỗ nhỏ, nhiều luồng thử đúng điều tên nói. Ba chỗ cần biết:

1. `test_quet_chay_that_khong_ten_cong_khai_nao_cua_tang_kho_tra_kho_loai_khoa_hay_ket_noi_toi_khoa_sqlite`: vật bị coi là lọt chỉ gồm `Kho` loại khoa và kết nối có tệp CHÍNH tên `khoa.sqlite`. Một `Kho` loại hệ thống hay bộ não được coi là sạch, trong khi ô `nd` của nó tới được `khoa.sqlite` bằng `ATTACH` (V1). Tên bài nói rộng hơn điều bài chứng minh. Lời chú của bài có ghi "ô `nd` của `Kho` loại khác không thuộc bài này", nhưng không nói vì sao điều đó vẫn dẫn tới kho khoá.
2. `test_S1_moi_viec_chi_lay_khoa_con_mot_lan_..._loi_khoi_dong_lay_truoc_thi_khong_ai_lay_lai`: không có ca "lối khởi động bỏ sót một việc" và ca "kẻ khác lấy trước" (V3). Bàn giao có ghi bài không tái hiện ca cắt đuôi; em đã chạy ca đó, nay chặn.
3. `test_L2_goc_thu_hai_...`: bước lấy và đặt bản mã được thay bằng đọc, ghi thẳng tệp. Bàn giao có nói rõ; cách đó đúng để thử riêng lớp tệp chìa. Không phải lỗi.

Bài `test_L2_chep_ca_tep_...` khẳng định đúng sự thật "bản chép giải được", nhưng lời chú xếp nó vào "mở thẳng tệp trên đĩa"; V2 cho thấy không cần mở tệp bằng tay.

## 4. Kết luận lại theo Nguyên lý P6

- Ba điểm của lượt năm đã đóng ĐÚNG ở chỗ em đã chỉ: tầng kho không còn tên công khai nào phát `Kho` của kho khoá; tệp chìa gắn với đúng tệp kho; khoá con lấy một lần.
- Cái còn lại không phải lỗi của phiên 1.6g mà là giới hạn của cả cách làm "trao kết nối thô cho tầng trên": chừng nào `Kho.nd` còn là kết nối SQLite trần thì mọi ranh giới giữa các TỆP kho (kho khoá, kho hệ thống, bộ não khác, ngăn riêng người khác) đối với code cầm một `Kho` chỉ là "không nên". Với code KHÔNG cầm `Kho` nào thì các ranh giới đó là "không thể", trừ `noi_tho`.
- Nền đủ để dựng lát 1.10 và 1.11: hai lát đó không trao `Kho` cho code nào ngoài tầng nền, và chưa có công cụ, bộ nối nào chạy trong tiến trình.

**Không có gì bắt buộc đóng trước lát 1.10.**

**Nên làm trong một phiên ngắn lát 1.6, trước hay song song lát 1.10 (rẻ, thu hẹp thật):**
- `noi_tho` thành tên gạch dưới.
- `doc_chia`, `tao_chia_tep` thành tên gạch dưới (chỉ `kho_khoa.py`, `khoa_loi.py` gọi). Khi đó `ATTACH` chỉ còn cho bản mã và quyền phá, không cho chìa thô.
- Chốt "một tệp chìa chỉ phục vụ một gốc trong một tiến trình" ở `chia.py` (điểm chờ 4 của bàn giao 1.6g). Khi đó V2 gãy ở bước bóc chìa.
- Sau ba việc đó, thứ còn lại của V1 là: đọc bản mã, và XOÁ hay SỬA dòng của kho khoá, kho hệ thống (phá, không lộ khoá).

**Thành bước bắt buộc của phiếu 1.10:**
- Lối khởi động lấy đủ BỐN khoá con ở một chỗ, trước mọi việc khác của tiến trình; một lời từ chối "đã được lấy một lần" là dừng hẳn và báo to, không chạy tiếp, không thử lại. Có bài cho cả hai ca của V3.
- Bước cài đặt không gọi `khoa_con_cua_loi` để dò "đã cài chưa" (bàn giao 1.6g đã dặn).
- Không tệp nào dưới `loi\may_chu\` gọi `importlib.reload` hay sửa `sys.modules`; có bài quét.
- Không trao `Kho` cho code ngoài tầng nền.

**Phải quyết trước lát 2.x, khi công cụ và bộ nối bắt đầu chạy trong tiến trình và cầm `Kho` (xem câu hỏi 1).**

**Ghi vào danh sách hở (`sua-thiet-ke-6.md`, nhóm 1):**
- `ATTACH` (và `VACUUM INTO`) trên `Kho.nd`: ai cầm một `Kho` là tới được mọi tệp kho của gốc. Cùng dòng với `noi_tho`.
- Nạp lại mô-đun (`importlib.reload`) đặt lại các chốt theo tiến trình.
- Sửa câu của bàn giao 1.6g "còn đúng một ngoại lệ là `mo.noi_tho`".
- Ghi chú cho 1.8f giữ nguyên: mốc neo không được chỉ dựa vào chữ ký bằng `ky_moc_vet`.

## Điều phải hỏi chủ dự án

1. **Kết nối thô `Kho.nd` trao cho tầng trên.**
   - A. Giữ tới Phần 14 như danh sách hở đang ghi, thêm chữ `ATTACH`; trước Phần 14 không trao `Kho` cho công cụ hay bộ nối nào, có bài quét ở từng lát. Rẻ nhất, là "không nên".
   - B. Trước lát 2.10 (lúc model tự gọi công cụ), tầng kho không trao kết nối trần ra ngoài `loi\`: tầng trên nhận một vỏ chỉ chạy được các câu lệnh đã đăng ký. Khớp P6 ("không thể"), tốn một lát riêng.
   - C. Lớp chặn rẻ ở giữa: mỗi kết nối do `mo.py` mở gắn bộ xét lệnh cấm `ATTACH`, `DETACH`, `VACUUM INTO`. Chặn được lỗi vô ý và code bị lừa, nhưng code cố ý gỡ được bộ xét bằng một lời gọi công khai của chính kết nối. Chỉ là thêm một lớp, không thay A hay B.
   - Em đề nghị A cộng C ngay, và B trước lát 2.10. Phương án khớp Nguyên lý là B.
2. **`noi_tho`, `doc_chia`, `tao_chia_tep` thành tên gạch dưới, và chốt một tệp chìa một gốc**: làm ngay trong một phiên ngắn (em đề nghị), hay để tới Phần 14.
3. **Kẻ khác lấy khoá con trước lối khởi động**: Zero dừng hẳn và đòi khởi động lại (em đề nghị, khớp P6: hỏng thì dừng, báo to), hay chạy tiếp ở chế độ hạn chế.

Ba câu 3, 4, 5 của báo cáo lượt năm (lệnh cứu khi mất chìa hay mất dòng khoá của lõi; phép so mật khẩu và mã hai lớp; trần tuyệt đối của phiên) vẫn chưa có trả lời trong tài liệu em đọc được.

## Dọn dẹp

`D:\Zero` ở HEAD `39731d3`, `git status` không dòng nào, không bị đụng. `D:\Javis` không bị đụng. Thư mục `k5b` đã xoá hẳn. Không còn tiến trình `python.exe` nào của em: ba tiến trình còn lại là 22844, 22860 (`server\main.py` của Javis) và 18196 (`b2.py` kẹt từ lượt ba), để nguyên.
