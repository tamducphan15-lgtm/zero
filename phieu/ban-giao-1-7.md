---
type: project
created: 2026-12-19
updated: 2026-12-19
---
# Bàn giao lát 1.7: Thùng rác lõi

Năm điểm của mục 3 phiếu đã có code và bài. T1.23 xanh, tầng ghi xanh, tầng `lat 1.7` xanh. Có bảy điểm chờ điều phối (mục cuối), trong đó hai điểm chạm thứ anh thấy: ai được lấy lại, và bảng `rac` chưa nằm trong tệp đổi khuôn. Bàn giao này ghi chung lần ghi của lát.

## Đã làm, kèm tệp

Code: `loi\kho\rac.py` (455 dòng). Không sửa tệp nào khác của `loi\kho\`.

- `bo_vao_rac(noi, nguoi, *, ma, loai, cho_cu, nguoi_tao, luc, bo_nao=None)`: bốn loại món `hoi_thoai`, `tep`, `ghi_chu`, `bo_nao`. Mỗi món một dòng bảng `rac`, giữ đủ sáu thứ của mục 3 điểm 1: `loai`, `cho_cu`, `nguoi_tao`, `nguoi_xoa`, `luc_xoa`, `han` (giờ xoá cộng 30 ngày); thêm `bo_nao`, `trang_thai` (`trong_rac`, `da_lay_lai`, `da_don`), `so_tep`, `dung_luong`, `luc_xong`, `vet`.
  - `tep`, `ghi_chu`: `cho_cu` là đường tương đối dưới `bo_nao\<mã>\tep\`, viết bằng gạch chéo xuôi. Tệp hay cả thư mục chuyển sang `thung_rac\<bo_nao>\<mã món>\<tên cũ>`.
  - `hoi_thoai`: `cho_cu` là mã hội thoại. Bản ghi trong sổ không bị xoá, không bị sửa; dấu là dòng `rac` đang `trong_rac`.
  - `bo_nao`: `cho_cu` là mã bộ não. Cả thư mục `bo_nao\<mã>\` chuyển sang `thung_rac\<mã>\<mã món>\<mã>\`; dòng `rac` nằm ở `he_thong.sqlite` (vì sổ của bộ não đi theo thư mục).
- `lay_lai(noi, nguoi, ma, luc, *, so="bo_nao", bo_nao=None)`: chỉ người đã xoá món đó; trước hạn; chỗ cũ đang có thứ khác thì `ChoCuDaCo`, không ghi đè, món vẫn ở thùng rác; thư mục cha đã mất thì dựng lại.
- `liet_ke_rac(noi, nguoi, *, so="bo_nao", bo_nao=None)`: cấp chu thấy hết; Quản lý thấy hết thùng rác của bộ não mình; người khác chỉ thấy món mình xoá. Món đã lấy lại, đã dọn không hiện.
- `don_rac(noi, nguoi, so_vet, luc, *, so="bo_nao", bo_nao=None, toi_da=100, chay_thu=False)`: xoá hẳn món có `han <= luc`, cũ trước; mỗi món đúng một dòng vết loại `xoa`, người là `zero`, ghi qua `so_vet.ghi` (giao diện `SoVet` của M8, bên gọi đưa vào). Trả `KetQuaDon(da_don, hong, con_lai, chay_thu)`.
- Chuyển tệp (`_chuyen`): đo số tệp và dung lượng trước, đổi tên (cùng ổ thì không có lúc nào bản cũ mất mà bản mới chưa đủ), đo lại; lệch thì đưa về và báo `ChuyenHong`. Bị khoá (`PermissionError`) thì thử lại nhiều nhất 5 lần, chờ 0,2 giây nhân số lần. Khác ổ (`EXDEV`) thì chép, đo đủ cả hai bản rồi mới bỏ bản cũ; bản chép thiếu thì bỏ bản chép, bản cũ còn nguyên.
- Xoá hẳn (`_xoa_han`): đích phải nằm hẳn trong `thung_rac\<bo_nao>\`, không phải chính nó, không là lối tắt hay lối nối, so sau khi `resolve()` cả hai vế (theo `purge.py:59-80` của code cũ).
- An toàn mặc định (C5.8): cùng mã món gọi hai lần trả món đã có; `lay_lai` hai lần không làm gì thêm; `don_rac` gọi lại không ghi vết lần hai; có `chay_thu`; `toi_da` từ 1 tới 500.

Bài ở `kiem_thu\p01\rac\`: `conftest.py`, `test_thung_rac.py` (45 ca), `test_quet_xoa_thang.py` (2 ca).

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu đỏ: "46 failed, 1 passed" (`rac.py` chưa có; ca xanh duy nhất là bài tự thử của bộ quét). Viết code xong: 45 xanh, 2 đỏ do chính bản giả trong bài sai (hàm chép giả không nhận lời gọi lồng của `copytree`); sửa bản giả, không nới điều bài đòi. Thêm một lần sửa bài: ca lối tắt đổi từ `os.symlink` (máy này không cho tạo) sang lối nối thư mục để ca đó chạy thật, và đòi thêm hai điều.
- `uv run pytest kiem_thu\p01\rac -q`: "47 passed in 4.10s".
- `uv run dung/kiem.py ghi`: "1160 passed in 21.42s", "Tầng ghi: xanh trong 22.1 giây (trần 60)."
- `uv run dung/kiem.py lat 1.7`: "1160 passed in 21.65s", "Tầng lat: xanh trong 22.3 giây (trần 600).", "Bảng phủ tới lát 1.7: 43 mục đã tới, 1132 mục chưa tới, 0 chỗ đỏ.", "Lát 1.7: xanh (22.4 giây)."
- Không bài nào mang nhãn `cham`. Không bài cũ nào bị sửa, xoá hay bỏ qua. Mọi dữ liệu bài tạo nằm trong `tmp_path`.

Mọi ca mang `@bai("T1.23", lat="1.7", ma=[], cau=[72] hoặc [72, 85], nguyen_ly=["P8"] hoặc ["P8", "C5.8"])`.

| Câu của T1.23 | Ca giữ |
|---|---|
| Xoá hội thoại, tệp, ghi chú: vào thùng rác | tệp và sáu thứ của món; cả thư mục đủ số tệp, dung lượng; hội thoại chỉ bị đánh dấu; 12 kiểu `cho_cu` ra ngoài `tep\` bị từ chối và không đụng gì; đường dẫn đủ, chữ ổ đĩa bị từ chối; 7 kiểu món sai; không đưa người thì cả bốn hàm từ chối; bộ não |
| Người xoá lấy lại được trong 30 ngày | lấy lại ở mili giây cuối của hạn; đúng hạn thì `HetHan`; người tạo, Quản lý, anh, người bộ não khác không lấy lại được món người khác xoá; hội thoại gỡ dấu; chỗ cũ đã có thứ khác; thư mục cha đã mất; gọi hai lần |
| Quản lý thấy cả thùng rác của bộ não | Quản lý và anh thấy cả ba món, mỗi thành viên chỉ thấy món mình xoá, Chỉ hỏi không thấy gì, Quản lý bộ não khác bị từ chối, anh ở bộ não khác vẫn xem được |
| Hết hạn thì máy xoá | trước hạn không đụng; tới hạn xoá tệp và bản ghi, mỗi món một dòng vết, chuỗi vết lành; gọi lại không gấp đôi; chạy thử và giới hạn; chỉ cấp chu; không ghi được vết thì không xoá; xoá hỏng giữa chừng lần sau dọn tiếp vẫn một dòng vết; không xoá ra ngoài thùng rác (sáu đích lạ và một lối nối thật) |
| Chuyển tệp | khoá hai lần rồi qua; khoá mãi thì dừng sau đúng 5 lần, bản cũ nguyên; khác ổ thì chép và kiểm; bản chép thiếu tệp, thiếu dung lượng thì không bỏ bản cũ |
| Mục 3 điểm 5 | bài quét: ngoài `loi\kho\` không tệp `.py`, `.sql` nào của sản phẩm có `unlink(`, `rmtree`, `os.remove`, `os.rmdir`, `.rmdir(`, `removedirs`, `DELETE FROM`, `DROP TABLE`, `TRUNCATE`, `send2trash`; kèm bài tự thử của bộ quét trên 10 mẫu xấu và 6 mẫu lành |

Chưa thử được: nhánh Linux (máy này là Windows); lối tắt kiểu symlink (máy không cho tạo, bài dùng lối nối thư mục thay); khoá thật của Windows (bài dùng `PermissionError` giả).

## Chưa làm

1. Bảng `rac` chưa nằm trong tệp đổi khuôn (điểm chờ 1).
2. Chưa có ai gọi `don_rac` theo lịch: đó là lát của việc hệ thống. Chưa có cơ chế nào gọi `bo_vao_rac`: các lát của tệp, hội thoại, ghi chú, bộ não.
3. Lọc hội thoại đang ở thùng rác khi đọc: lát của hội thoại tự lọc theo dòng `rac` (`loai='hoi_thoai' AND cho_cu=<mã> AND trang_thai='trong_rac'`). Lát này không có hàm đọc hội thoại.
4. Chưa chạy trên Linux.

## Danh mục ở mục 6

Mục 6 của phiếu ghi "Không có mã": lát này không có dòng danh mục nào để kê chi tiết. Hai đoạn code cũ ở mục 7 dùng thế này:
- `server/main.py:10393-10432` (chuyển bộ não vào thùng rác, có thử lại trên Windows): giữ 30 ngày (có), chỉ trong thư mục các bộ não (có: `cho_cu` phải là mã, đích tính từ gốc dữ liệu), thử lại khi bị khoá (có, 5 lần), ghi sổ hỏng thì đưa bộ não trở lại (có: sổ không ghi được thì món về chỗ cũ). Không mang: gõ lại tên để xác nhận, chặn xoá bộ não mặc định (Cửa quyền và thẻ, Phần 2; Zero không có bộ não mặc định), giấy báo tử và đẩy lên kho đồng bộ (không thuộc lát này).
- `server/purge.py:59-80` (chặn xoá ra ngoài thư mục): mang nguyên ý vào `_xoa_han`, thêm từ chối lối tắt và lối nối.

## Chỗ tự chọn về kỹ thuật

- Cùng ổ thì đổi tên chứ không chép: đổi tên không có lúc nào bản cũ đã mất mà bản mới chưa đủ; vẫn đo trước và sau. Chỉ khi khác ổ mới chép, đo, rồi bỏ.
- Bảng `rac` tạo bằng `CREATE TABLE IF NOT EXISTS` mỗi lần mở (mục 7 không cho đụng `loi\kho\doi\`).
- Giờ và mã món do bên gọi đưa, như lát 1.6. Mã món: `rac_` kèm 26 chữ ULID.
- Dòng `rac` không bao giờ bị xoá: món đã lấy lại hay đã dọn vẫn còn dòng, đổi `trang_thai`.
- Để mỗi món đúng một dòng vết kể cả khi xoá hỏng giữa chừng: ghi vết trước, cất mã dòng vết vào cột `vet`, rồi mới xoá; lần sau thấy `vet` đã có thì không ghi nữa.
- Dòng vết: `nguoi` là `Ai(loai="zero")`, `cua` lấy của ngữ cảnh gọi, `ban_hien_chuong` và `ban_cong_cu` ghi 0, chữ gồm loại, chỗ cũ, bộ não, mã món, người tạo, người xoá, giờ xoá, hạn, số tệp, dung lượng.
- `nguoi_tao` nhận mã người, mã khách, hoặc `zero`.
- Lỗi của thùng rác (`LoiRac`, `KhongCoMon`, `HetHan`, `ChoCuDaCo`, `ChuyenHong`) nằm ngay trong `rac.py`, vì `loi.py` ngoài mục 7.
- Thư mục dưới `thung_rac\` tạo từng cấp với `mode=0o700`.
- Bài quét loại các thư mục không phải sản phẩm (`kiem_thu`, `dung`, `goc`, `phieu`, `bo_bai`, `thu`, thư mục bắt đầu bằng dấu chấm) và quét theo chữ, không phân biệt dữ liệu của người với tệp tạm: lát sau cần xoá tệp tạm của chính mình thì phải đi qua `loi\kho\` hoặc xin điều phối nới bài.

## Chờ điều phối

1. **Bảng `rac` không có trong lược đồ mục 6 trang Nền kỹ thuật và không có trong `0001_khoi_dau.sql`.** Em không thêm tệp đổi khuôn (ngoài mục 7); `rac.py` tự tạo bảng lúc gọi, ở cả sổ bộ não và kho hệ thống. Cần quyết: dời về tệp đổi khuôn đánh số kế tiếp của `bo_nao` và `he_thong` (khi đó tệp `0002` phải viết `CREATE TABLE IF NOT EXISTS`, hoặc bỏ dòng tự tạo trong `rac.py` cùng lúc), và có ghi bảng này vào trang Nền kỹ thuật không. Chưa có kiểu hợp đồng (`BanGhi`) cho món rác; `MonRac` là lớp dữ liệu thường trong `rac.py`.
2. **Ai lấy lại được.** Phiếu: "Người xoá lấy lại được của mình. Quản lý và anh thấy hết". Em chọn cách chặt nhất khớp chữ: chỉ người đã xoá lấy lại; Quản lý, anh và cả người tạo chỉ thấy, không lấy lại được món người khác xoá. Hệ quả anh sẽ thấy: Quản lý xoá đồ của Nhi (câu 85) thì chỉ Quản lý đó lấy lại được, Nhi thì không; người xoá đã nghỉ thì không ai lấy lại được. Nới là sửa một dòng ở `lay_lai`.
3. **`don_rac` chỉ nhận ngữ cảnh cấp chu** (việc hệ thống mang ngữ cảnh của người có `la_chu`, theo lời chú ở `NguCanhNguoi`). Phiếu không nói ai gọi.
4. **Hội thoại tới hạn:** `don_rac` chạy `DELETE FROM hoi_thoai WHERE ma=?`. Bảng `hoi_thoai` thật chưa có (bài dựng bảng bịa hai cột). Khi lát hội thoại thêm bảng và bảng tin nhắn, phải quyết tin nhắn con đi theo thế nào (khoá ngoại có `ON DELETE CASCADE`, hay `rac.py` xoá theo danh sách bảng). Hội thoại ở ngăn riêng (`rieng\`) chưa có đường vào thùng rác: `so` chỉ nhận `bo_nao`, `he_thong`.
5. **Bộ não nằm trong thùng rác:** thùng rác riêng của nó (`thung_rac\<mã>\<món khác>`) và bảng `rac` trong sổ của nó không được dọn trong lúc đó, vì sổ đã đi theo thư mục. Khi bộ não bị dọn hẳn, `don_rac` chỉ xoá `thung_rac\<mã>\<mã món của bộ não>\`; các món tệp cũ của bộ não đó còn sót trong `thung_rac\<mã>\`, không còn sổ nào trỏ tới. Cần quyết: dọn bộ não thì dọn luôn cả `thung_rac\<mã>\`, hay để lát bộ não lo. Ngoài ra `bo_vao_rac` loại `bo_nao` không xét cấp (phiếu mục 9: Cửa quyền quyết), và kho khoá, ngăn riêng, dòng ở `he_thong.sqlite` của bộ não đó không được đụng tới.
6. **Sập giữa chừng:** tệp đã chuyển mà máy tắt trước khi sổ ghi xong thì tệp nằm ở `thung_rac\<bo_nao>\<mã món>\` không có dòng `rac` (không mất, nhưng không hiện trong danh sách). Ngược lại ở `lay_lai`: tệp đã về chỗ cũ mà dòng còn `trong_rac`; lần dọn sau chỉ đổi trạng thái, không xoá gì của người. Trường hợp khác ổ mà bản cũ bị khoá khi đang bỏ dở: món vẫn được ghi vào thùng rác (bản đủ là bản chép), phần sót ở chỗ cũ để nguyên. Chưa có bước soát khi khởi động.
7. **`NoiDuLieu` chưa có thuộc tính `thung_rac`** (`noi.py` ngoài mục 7): `rac.py` tự tính `goc\thung_rac\<bo_nao>\`. `quyen_tep.can_sach` chưa xét thư mục này. Bảng `tep_tam` của M1 ("Zero chỉ tự bỏ vào thùng rác những tệp có dòng ở đây và vân tay còn khớp") là luật cho đường Zero tự xoá, chưa có ở lát này: lát viết đường đó phải xét trước khi gọi `bo_vao_rac`.

## Còn nghi ngờ, hợp đồng muốn đổi

- Không muốn đổi hợp đồng. `DongVetMoi` loại `xoa` đủ dùng.
- Khách (cấp `khach`) không bị chặn riêng ở đây: nếu Cửa quyền cho, khách bỏ được món và thấy món mình xoá. Em không chặn vì phiếu mục 9 giao việc đó cho Cửa quyền.
- Thư mục có tệp chỉ đọc trên Windows: `shutil.rmtree` sẽ hỏng, món nằm lại trong `hong` mỗi lần dọn. Chưa xử.

## Bước kế tiếp

1. Điều phối quyết bảy điểm chờ, trước hết điểm 1 và 2.
2. Lát của hội thoại, tệp, ghi chú, bộ não gọi `bo_vao_rac` thay cho mọi lời xoá thẳng; bài quét đã chặn sẵn.
3. Lát việc hệ thống đặt lịch gọi `don_rac` cho từng sổ bộ não và cho `he_thong`.

## Số lần gọi công cụ và mức đầy lúc dừng

Khoảng 26 lần gọi công cụ tính cả lần ghi git, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.

## Phiên nối 1.7b: ai lấy lại được một món (câu 234)

Anh đã trả lời điểm chờ 2 bằng câu 234: "người đã xoá và người tạo ra món đó lấy lại được; Quản lý của bộ não và Chủ lấy lại được mọi món của bộ não". Điểm chờ 2 ở trên đã đóng; chữ của nó ở các mục trên là của lần ghi trước, đọc theo mục này.

**Đã làm**
- `loi\kho\rac.py`: thêm `_duoc_lay_lai(nguoi, mon)`. `lay_lai` cho người đã xoá, người tạo ra món, Quản lý của đúng bộ não của món, và cấp chu (kể cả đang ở bộ não khác). Từ chối thành viên khác, Chỉ hỏi, khách, Quản lý và thành viên của bộ não khác.
- `liet_ke_rac`: ai lấy lại được món nào thì thấy món đó. Thay đổi thật: người tạo ra món nay thấy món của mình do người khác xoá. Quản lý và cấp chu như cũ.
- Bộ não trong thùng rác (`so="he_thong"`): Quản lý của chính bộ não bị xoá thấy và lấy lại được; Quản lý của bộ não khác thì không.

**Bài viết trước, thấy đỏ:** "6 failed, 46 passed" rồi mới sửa code. Sau khi sửa: `uv run pytest kiem_thu\p01\rac -q` ra "52 passed in 4.67s".

**Bài cũ đã đổi theo câu 234** (tệp `kiem_thu\p01\rac\test_thung_rac.py`):
1. `test_nguoi_khac_khong_lay_lai_duoc_mon_khong_phai_minh_xoa` (đòi người tạo, Quản lý, anh đều bị từ chối) bỏ, thay bằng hai bài: `test_nguoi_xoa_nguoi_tao_quan_ly_cua_bo_nao_va_chu_lay_lai_duoc` (5 ca: người xoá, người tạo, Quản lý, anh, anh ở bộ não khác; mỗi ca đòi thấy món trước rồi lấy lại được) và `test_thanh_vien_khac_chi_hoi_khach_va_quan_ly_bo_nao_khac_khong_lay_lai_duoc`. Hai điều cũ còn giữ ở bài sau: Quản lý bộ não khác bị từ chối, mã món lạ là `KhongCoMon`.
2. `test_quan_ly_va_anh_thay_ca_thung_rac_nguoi_khac_chi_thay_mon_minh_xoa` đổi tên thêm `_hay_minh_tao`; dòng `ds(nhi) == ca[:1]` thành Nhi thấy cả món Nhi tạo mà Quản lý đã xoá.
3. `test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc`: lần lấy lại bộ não trước do anh làm, nay do Quản lý của chính bộ não đó làm; thêm Quản lý của bộ não khác không thấy và không lấy lại được.
4. `test_nguoi_xoa_lay_lai_duoc_cua_minh_trong_30_ngay`: chỉ thêm nhãn.

**Nhãn:** năm bài của luật này mang `cau=[72, 85, 234]`. Bảng phủ trỏ câu 234 tới lát 10.2 nhưng nhãn không làm tầng nào đỏ.

**Kết quả chạy**
- `uv run dung/kiem.py ghi`: "1165 passed in 21.38s", "Tầng ghi: xanh trong 22.1 giây (trần 60)."
- `uv run dung/kiem.py lat 1.7`: "1165 passed in 21.39s", "Tầng lat: xanh trong 22.1 giây (trần 600).", "Bảng phủ tới lát 1.7: 43 mục đã tới, 1134 mục chưa tới, 0 chỗ đỏ.", "Lát 1.7: xanh (22.2 giây)."

**Chỗ em tự chọn, chờ điều phối**
- Khách: từ chối hẳn, kể cả khi khách đó là người tạo ra món (bài có ca này). Câu 234 nói "người tạo ra món", lời giao việc nói từ chối khách; em theo cách chặt hơn. Khách vẫn thấy món do chính mình xoá như trước (không hẹp lại quyền xem).
- Chỉ hỏi: bị từ chối khi không phải người xoá hay người tạo (bài có ca này). Nếu Chỉ hỏi chính là người xoá hay người tạo thì lấy lại được, đúng chữ câu 234; chưa có bài riêng cho trường hợp đó.
- Người tạo là `zero`: không ai lấy lại bằng tư cách người tạo; người xoá, Quản lý và anh vẫn lấy lại được.

Phiên nối: khoảng 5 lần gọi công cụ.
