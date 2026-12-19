---
type: project
created: 2026-12-19
updated: 2026-12-19
---
# Bàn giao lát 1.6: Kho dữ liệu, cấu hình, kho khoá

**Lát CHƯA xong trọn.** T1.8 và T1.16 đủ. T1.36 mới được một phần: phần quyền tệp, phần mã hoá, phần "chép `khoa.sqlite` đi nơi khác không có chìa" đã có code và bài; **phần giữ chìa theo tài khoản của Windows (phiếu mục 3 điểm 6) chưa viết**, vì móc an toàn của máy chặn (mục "Chờ điều phối", điểm 1). Hệ quả thật: trên Windows hôm nay kho khoá mở được, đọc quyền được, nhưng chưa tạo được chìa nên từ chối lưu mọi khoá. Tầng ghi và tầng `lat 1.6` xanh, nhưng dòng xanh đó không có nghĩa T1.36 đã đủ: bảng phủ chỉ đếm bài mang nhãn. Bàn giao này ghi chung lần ghi của lát.

## Đã làm, kèm tệp

Code ở `loi\kho\` (7 tệp Python 709 dòng, tệp dài nhất 158 dòng; 4 tệp đổi khuôn):

- `noi.py`: `NoiDuLieu(goc)`. Mọi đường dẫn tính từ một thư mục gốc do bên gọi đưa, đúng sơ đồ mục 2 trang Nền kỹ thuật: `he_thong.sqlite`, `khoa.sqlite`, `bo_nao\<mã>\so.sqlite`, `rieng\<người>\so.sqlite`, `khoa_tai_may`. Không viết cứng ổ đĩa, không có gốc mặc định. Sổ bộ não và ngăn riêng chỉ gọi được bằng mã đúng khuôn.
- `mo.py`: `mo_he_thong`, `mo_so_bo_nao`, `mo_rieng`, và `mo_kho` chung. Chỗ duy nhất nối SQLite. Tham số `nguoi` bắt buộc, không có mặc định; không phải `NguCanhNguoi` hoặc trái hợp đồng thì `TuChoi`, không tạo tệp nào. Mỗi lần mở: xét người, xét quyền tệp, WAL, `foreign_keys=ON`, `busy_timeout` 5000, chạy đổi khuôn, so dòng nhận mặt của tệp (`ve_kho`). Kho chưa có thì `KhongCoKho`, chỉ tạo khi gọi `tao=True`.
- `doi_khuon.py` và `doi\<loại kho>\0001_khoi_dau.sql`: tệp đánh số liền nhau từ 0001, chạy lúc mở, mỗi bước trọn một giao dịch cùng `PRAGMA user_version`; hỏng thì lùi hết. Kho đã có dữ liệu thì chép `<tệp>.truoc-<số bước>` trước khi đổi; bản đã có không ghi đè; kho mới tinh không chép. Kho mới hơn code thì không mở. `khoi_phuc_truoc_doi` là công cụ khôi phục khi lõi đã tắt (còn ai mở thì từ chối, bản đang có được giữ lại).
- `cau_hinh.py`: `ghi_cau_hinh` (tệp tạm cạnh nó, `fsync`, `os.replace`, xoay ba bản `<tệp>`, `.truoc1`, `.truoc2`), `doc_cau_hinh` (hỏng thì lùi về bản gần nhất còn đọc được, trả kèm lời báo; cả ba hỏng là `CauHinhHong`; chưa từng có là `ChuaCoCauHinh`). Không bao giờ trả `{}`, không trộn mặc định.
- `quyen_tep.py`: chỉ đọc quyền. Windows đọc danh sách quyền bằng hàm của hệ điều hành (advapi32 qua `ctypes`), Linux đọc chủ và bit quyền. `nguoi_la` là hàm thuần; `can_sach` ném `QuyenTepLa` kèm lời nói rõ tệp nào đang cho ai.
- `kho_khoa.py`: `mo_kho_khoa`, `tao_chia`, lớp `KhoKhoa` có `cat`, `mo`, `soat`. AES-GCM của `cryptography`. Thiếu thư viện là `KhongMaHoaDuoc`, thiếu chìa là `ThieuChia`: từ chối lưu, không có dạng chữ thường.
- `chia.py`: tệp chìa. Linux: tệp quyền 600. **Windows: `goi`, `boc` từ chối, chưa viết.**
- `loi.py`: các lỗi của kho.

Bài ở `kiem_thu\p01\kho_du_lieu\`: `conftest.py`, `test_cau_hinh.py`, `test_mo_kho.py`, `test_kho_khoa.py`.

## Bài xanh, bài đỏ, lệnh chạy lại

- Viết bài trước. Lần chạy đầu đỏ: "24 failed, 42 errors" (`No module named 'loi.kho'`). Viết code xong: 95 xanh ngay, chỉ sửa một dòng bài tự sai (mã toàn chữ số nên `.lower()` không đổi gì; đổi sang ca tiền tố viết hoa, vẫn đòi `TuChoi`).
- `uv run pytest kiem_thu\p01\kho_du_lieu -q`: "95 passed in 3.87s".
- `uv run dung/kiem.py ghi`: "1113 passed in 19.01s", "Tầng ghi: xanh trong 19.7 giây (trần 60)."
- `uv run dung/kiem.py lat 1.6`: "1113 passed in 19.11s", "Tầng lat: xanh trong 19.8 giây (trần 600).", "Bảng phủ tới lát 1.6: 40 mục đã tới, 1135 mục chưa tới, 0 chỗ đỏ.", "Lát 1.6: xanh (19.9 giây)."
- Không bài nào mang nhãn `cham`. Không bài cũ nào bị sửa, xoá hay bỏ qua.

| Bài | Số ca | Nhãn | Giữ điều gì |
|---|---|---|---|
| T1.8 | 21 | ma 32.36, P3 | ba bản; lùi một, lùi hai; cả ba hỏng thì dừng (tám kiểu rác, kể cả `{}`); bản hỏng mang mức rộng hơn không được dùng; mất bản đang dùng không coi là máy mới; ghi trống bị từ chối; đứt giữa lúc ghi; bản hỏng không thành bản dự phòng; tệp bị khoá thì đọc lại đúng 6 lần |
| T1.16 | 45 | ma 35.69 hoặc 04.32, câu 11, 40, P6, P3 | bốn hàm mở nhân năm thứ không phải người; chữ ký hàm; chế độ SQLite; không tự tạo; mã bộ não lạ; phạm vi bộ não và ngăn riêng; tệp sổ chép sang bộ não khác; ghi đứt giữa chừng; đổi khuôn và bản sao (9 bài); luật viết code của `loi\kho\` |
| T1.36 | 29 | ma 30.20, câu 219, P6, C8.3 | xem dưới |

**T1.36, phần nào thử bằng gì:**
- Quyền thật (trong `tmp_path`, không đụng thư mục nào khác): thư mục dữ liệu mới tạo đọc ra sạch; cấp quyền đọc cho nhóm Everyone (`icacls ... /grant *S-1-1-0:R`) lần lượt trên `khoa.sqlite`, tệp chìa, `khoa_tai_may`, thư mục dữ liệu thì cả bốn hàm mở đều `QuyenTepLa`, lời báo có tên tệp; cấp trên tệp sổ của bộ não thì sổ đó không mở.
- Danh sách quyền giả đưa vào `nguoi_la`: Everyone, Users, Authenticated Users, Guests, Anonymous, hai tài khoản lạ, kiểu dòng không biết, và ba dạng Linux. Dòng cấm và dòng không cho quyền gì không tính.
- Không tạo tài khoản, không đụng nhóm hay tài khoản của máy.
- **Chìa trên Windows là bản giả trong bài** (`giu_chia_gia` đảo bit, chỉ để chạy phần mã hoá). Bài `test_windows_chua_co_cach_giu_chia_thi_tu_choi_luu` giữ sự thật hiện tại: không có bản giả thì `tao_chia` và `cat` từ chối, không có gì được ghi.
- Chưa thử được và không thử trong lát này: tài khoản Windows khác không bóc được chìa (cần tài khoản thứ hai); nhánh Linux của `quyen_tep.py` và `chia.py` chưa chạy lần nào (máy này là Windows), chờ `uv run dung\kiem.py linux`.

## Chưa làm

1. **Giữ chìa theo tài khoản Windows, phạm vi người dùng hiện tại** (phiếu mục 3 điểm 6; hai câu của T1.36: "chìa giữ bằng [cách đó] của đúng tài khoản đó", "không nằm cạnh dữ liệu ở dạng đọc được"). Chỗ phải viết: hai hàm `goi`, `boc` ở `loi\kho\chia.py` (khoảng 40 dòng `ctypes` gọi crypt32), cùng hai bài: tệp chìa không chứa chìa thô ở dạng nào, sửa một byte thì không bóc ra. Phần còn lại của kho khoá không phải đổi.
2. Làm lại chìa khi đã mất chìa mà kho còn khoá (xem điểm chờ 4).
3. Bảng của tám cơ chế: tệp `0001` chỉ có dòng nhận mặt, và bảng `khoa`. Lát của từng cơ chế thêm bảng bằng tệp đánh số kế tiếp.
4. Chưa chạy trên Linux.

## Bốn dòng danh mục, từng chi tiết

**32.36 Tệp cấu hình chống mất và chống ghi đè trống**
- Ghi nguyên tử, tệp tạm rồi thay: `ghi_cau_hinh`. Bản `.bak` của bản tốt trước đó: nay là hai bản `.truoc1`, `.truoc2` (phiếu đòi ba bản).
- Giữ lại bản hỏng để cứu tay: `<tệp>.hong-<8 chữ vân tay>`, cùng một bản hỏng chỉ giữ một lần.
- Đọc lại tối đa 6 lần khi tệp bị khoá thoáng qua: có (`SO_LAN_DOC`), chỉ với lỗi mở tệp; nội dung hỏng thì không đọc lại vì ghi đã nguyên tử.
- Không đọc được bản nào thì không coi là máy mới: `CauHinhHong`. Javis cũ còn một nhánh chạy bằng mặc định khi nội dung hỏng mà không có `.bak`; không mang nhánh đó (phiếu: không bao giờ trả cấu hình trống).
- Cấu hình trống đè lên máy đã cài bị từ chối: `ghi_cau_hinh` từ chối mọi cấu hình trống, cả lần đầu.
- Khoá mã hoá lệch thì giá trị đã mã hoá không bị ghi rỗng đè, log báo trường nào không giải được: ở Zero bí mật không nằm trong cấu hình mà ở `khoa.sqlite`. `cat` từ chối giá trị rỗng; `mo` không giải được thì ném lỗi, không trả rỗng; `soat` trả mã các khoá phải nhập lại. Dòng báo to lúc khởi động là việc của lát khởi động (gọi `soat`), chưa có trong lát này.

**35.69 Khoá độc quyền, từ chối tên bộ não lạ, so định danh theo đích đến**
- Khoá tệp `.javis-learn.lock` cho mọi đường ghi tự động: không mang tệp khoá. Thay bằng giao dịch SQLite (`BEGIN IMMEDIATE`, WAL, `busy_timeout`) trên từng tệp kho. Đường ghi vào `tep\` của bộ não (ghi chú, Wiki) chưa có ở lát này; lát viết phần đó phải tự lo khoá. "Tệp khoá không đi theo xuất hay sao lưu": Phần 13.
- Tên bộ não không biết thì từ chối thay vì chạy trong bộ não mặc định: `mo_so_bo_nao` chỉ nhận mã `bo_nao_` kèm ULID; mã chưa có sổ là `KhongCoKho`; không có bộ não mặc định. Lỗi 404 ở HTTP và ở các cửa nội bộ: lát máy chủ và từng cơ chế, không thuộc lát này.
- Mỗi bộ não tạo hay nhập mới được cấp mã vùng trong sổ: Zero dùng mã của bảng `bo_nao` (M1, lát Sổ người); ở lát này tệp sổ mới được ghi dòng nhận mặt mang mã đó.
- Nhiều cách gọi một bộ não, so theo đường dẫn thật: Zero chỉ có một cách gọi là mã; tên ngắn, đường dẫn, `path:...` đều bị từ chối. Thêm: tệp sổ chép sang thư mục bộ não khác thì `KhoLa`.

**30.20 Mã hoá khoá bí mật lưu trên đĩa**
- Khoá API, token mã hoá bằng khoá riêng của máy: `kho_khoa.py`, AES-GCM. **Chìa riêng của máy trên Windows: chưa làm.**
- Mất tệp khoá thì phải nhập lại: `mo` ném `ThieuChia`; đường làm chìa mới chưa có (điểm chờ 4).
- Dòng báo lớn lúc khởi động: `soat` sẵn, chỗ gọi là lát khởi động.
- Mọi khoá của kết nối lưu mã hoá trong kho kết nối: bảng `khoa`, đúng các trường của hợp đồng M6, qua `kiem`.
- Thông tin đăng nhập riêng của dịch vụ ở thư mục connector-home: không thuộc lát này (thư mục đăng nhập của từng gói là `goi.thu_muc`, phần model).
- Sửa theo hàng 30.20 trang ra-code: không mã hoá được thì không lưu (có); bí mật của bộ não nào chỉ lượt của bộ não đó dùng (có: `mo` xét `nguoi.bo_nao`, và bản mã hoá gắn với dòng).

**04.32 Sao lưu kho trước khi nâng cấp**
- Chép nguyên kho trước khi thêm cột hay bảng, bản đã có không ghi đè, kho mới tinh không chép: `doi_khuon.py`, tên `<tệp>.truoc-<số bước>`.
- Công cụ khôi phục khi đã tắt: `khoi_phuc_truoc_doi`. Mới là hàm, chưa có lệnh ở `dung\` (ngoài mục 7).

## Chỗ tự chọn về kỹ thuật

- Bản sao trước khi đổi làm bằng `VACUUM INTO`, không mở kết nối thứ hai.
- "Giữ ba bản" hiểu là bản đang dùng cộng hai bản trước.
- Bước đổi khuôn không được tự viết `BEGIN`, `COMMIT`, `ATTACH`, `VACUUM`.
- AES-GCM thay cho Fernet của Javis cũ, để gắn bản mã hoá với dòng (mã, kết nối, bộ não, chủ tài khoản).
- Dòng nhận mặt `ve_kho` trong mỗi tệp kho. Đây là một bảng ngoài lược đồ mục 6 (chỉ hai cột, không phải bản ghi của cơ chế nào).
- Quyền tệp Windows: dòng "quyền của chủ" (S-1-3-4) đổi ra đúng chủ của tệp rồi mới xét, vì Python 3.12 tạo thư mục `mode=0o700` bằng đúng dòng đó; dòng mẫu "người tạo" (S-1-3-0) được cho qua. Kiểu dòng không biết thì coi là người lạ. Ngoài bốn thứ phiếu kê, còn xét cả tệp kho đang mở và các thư mục cha của nó dưới gốc.
- Thư mục con tạo bằng `mode=0o700`, tệp kho tạo trước bằng quyền 600.
- Giờ (`luc`) và mã của dòng khoá do bên gọi đưa; `loi\kho\` không đọc giờ máy, không sinh mã.
- Chỉ lỗi mở tệp mới đọc lại 6 lần; chờ giữa các lần bằng `time.sleep`, bài đưa hàm chờ giả.

## Chờ điều phối

1. **Móc an toàn của máy chặn phần giữ chìa.** Lần gọi công cụ ghi tệp bài có tên của cách giữ chìa nêu ở phiếu mục 3 điểm 6 (năm chữ cái viết hoa) bị móc PreToolUse từ chối, với lý do: chữ đó chạm kho mật khẩu của trình duyệt, AI không đọc, chép hay giải mã, cần sửa thì báo anh Tâm. Em không lách (không tách chữ, không đổi cách viết để qua móc), không viết code gọi crypt32, và trong kho không tệp nào của lát mang chữ đó. Cần anh quyết: nới móc cho `D:\Zero\loi\kho\chia.py` và tệp bài của nó, hoặc một phiên khác được phép viết đúng hai hàm đó. Nguyên văn lời của móc nằm trong lời trả về của phiên.
2. **Tên và chỗ của tệp chìa, tệp cấu hình.** Sơ đồ mục 2 không có hai tệp này. Em đặt `chia_kho_khoa` và `cau_hinh.json` ngay dưới gốc dữ liệu. Dòng 26 trang Nền kỹ thuật ghi "chìa không nằm cạnh dữ liệu"; T1.36 ghi "không nằm cạnh dữ liệu ở dạng đọc được". Em theo T1.36 (tệp đã gói nằm cạnh dữ liệu). Nếu đọc chặt theo dòng 26 thì tệp chìa phải ra ngoài thư mục dữ liệu: đổi một dòng ở `noi.py`.
3. **Ai mở được gì, chỗ em chọn cách chặt nhất:** sổ của bộ não khác chỉ cấp chu mở (câu 11); ngăn riêng chỉ chính người đó, cả anh cũng không (việc hệ thống như xoá ngăn riêng sau 90 ngày sẽ cần một lối, chưa có); tạo kho hệ thống, kho khoá, sổ bộ não mới chỉ cấp chu; khoá chung của cả hệ thống chỉ cấp chu cất, ai có ngữ cảnh hợp lệ cũng mở được; khoá của một bộ não chỉ ngữ cảnh ở đúng bộ não đó cất và mở, anh đang ở bộ não khác cũng không. "Chỉ hàm của M6 mở được" (hợp đồng) chưa ép được bằng code ở lát này: `mo_kho_khoa` chỉ đòi người.
4. **Mất chìa mà kho còn khoá:** `tao_chia` từ chối. Làm chìa mới nghĩa là mọi khoá cũ phải nhập lại, là thứ anh thấy, nên em không tự làm.
5. **Thư mục dữ liệu thật.** Lõi không tự tạo gốc dữ liệu và không tự đổi quyền. Thư mục tạo tay trên ổ dữ liệu thường thừa hưởng quyền của Users, Authenticated Users, và lõi sẽ không mở kho nào cho tới khi quyền được thu lại. Cần một bước cài đặt tạo gốc với quyền hẹp (lát cài đặt, hoặc `dung\chay.py`): ngoài mục 7.
6. **Ngữ cảnh người của lần chạy đầu tiên.** Tạo `he_thong.sqlite` đòi cấp chu, mà bảng `nguoi` nằm trong chính tệp đó. Lát Sổ người phải dựng ngữ cảnh của anh trước khi có sổ.
7. `mo_kho`, `mo_he_thong` và các hàm mở có tham số `thu_muc_doi` để bài đưa bộ tệp đổi khuôn riêng. Nó không tắt bước nào, nhưng là một tham số chỉ bài dùng; điều phối muốn bỏ thì bài phải vá hằng `THU_MUC_DOI`.
8. Tệp cấu hình đọc không đòi `NguCanhNguoi` (đọc lúc khởi động, trước khi có người). Phiếu chỉ kê ba kho cho luật đó.

## Còn nghi ngờ, hợp đồng muốn đổi

- Không muốn đổi hợp đồng. `BanGhi.KHO` có bốn tên, khớp bốn loại kho ở `mo.LOAI_KHO`.
- Công cụ khôi phục dựa vào việc SQLite không cho rời WAL khi còn kết nối khác để biết "còn ai đang mở"; đã thử trên Windows, chưa thử trên Linux.
- Bảng phủ xanh cho T1.36 dù phần giữ chìa chưa có. Khi phần đó viết xong nên thêm bài, và bỏ bài "sự thật hiện tại" cùng bản giả `giu_chia_gia`.

## Bước kế tiếp

1. Anh và điều phối quyết điểm chờ 1. Sau đó một phiên nối 1.6b viết `goi`, `boc` cho Windows và hai bài, bỏ bản giả.
2. Điều phối quyết điểm 2 tới 8.
3. Chạy bộ bài trên Linux khi có WSL2.

## Số lần gọi công cụ và mức đầy lúc dừng

Khoảng 30 lần gọi công cụ tính cả lần ghi git, dưới mốc 45. Phiên chạy bằng agent trong phiên điều phối nên móc của `D:\Zero` không đo mức đầy.
