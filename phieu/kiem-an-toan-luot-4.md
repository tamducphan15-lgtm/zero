---
type: project
created: 2026-12-20
updated: 2026-12-20
---
Đạt sau khi sửa các điểm nhỏ

# Kiểm an toàn độc lập, lượt bốn: bốn lát nền 1.6 tới 1.9 của Zero sau phiên 1.9g, trước khi dựng lát 1.10

**Kết luận: ĐẠT ĐỂ DỰNG LÁT 1.10 sau khi sửa một điểm nhỏ (không tính phiên giữ chìa 1.6e). Em là người kiểm mới, chưa xem code này ở ba lượt trước. Em chạy lại đủ V1 tới V4, M1 tới M5, và các ranh giới chính (kho thử/thật, bộ não kín, ngăn riêng, kho hệ thống, thùng rác, sổ vết, che): tất cả đều chặn đúng như ba báo cáo trước ghi, không ca nào mở lại. Không tìm được đường LỌT mới nào nằm ngoài danh sách hở đã nhận. Một điểm NÊN SỬA: hàm `mo.nguoi_mo_kho(kho)` vẫn là TÊN CÔNG KHAI và trả ra ngữ cảnh có dấu của người đã mở kho (có thể là Chủ); phiên 1.9g đã đề nghị đổi thành gạch dưới nhưng dòng tiến độ của điều phối ngày 20/12 KHÔNG ghi nó vào danh sách hở (chỉ ghi `dong_dau` thiếu gốc, `nhan_dien` tin dấu hiệu, `xuat` còn dấu, `KhoKhoa.nd`). Sửa một dòng, hoặc ghi chính thức vào danh sách hở cho đồng bộ với `dong_dau`. Mọi đường từ MẠNG tới các hàm này vẫn chưa có vì lát 1.10 chưa dựng; foundation đủ để dựng 1.10 lên trên.**

Cách kiểm: tự đọc code bốn lát (`loi\kho\`, `loi\vet\`, `loi\nguoi\`, `loi\hop_dong\m1_nguoi.py`, `chung.py`, các tệp SQL đổi khuôn), hợp đồng, và ba báo cáo kiểm trước (`kiem-an-toan-1-6-toi-1-9.md`, `kiem-an-toan-luot-2.md`, `kiem-an-toan-luot-3.md`) cộng bàn giao `ban-giao-1-9g.md`. Mọi điểm ghi "đã chạy" là CHẠY THẬT trên một bản `git clone` của `D:\Zero` ở commit `201fb22` (HEAD), tại `...\scratchpad\k4\`, bằng `python.exe` của `D:\Zero\.venv` (chỉ đọc môi trường, không để `uv` dựng lại). `D:\Zero` sạch trước và sau (HEAD `201fb22`, `git status` không dòng nào). `D:\Javis` không bị đụng.

Mô hình kẻ tấn công em dùng đúng như lời giao: code chạy trong tiến trình lõi nhưng không phải tầng nền, chỉ dùng TÊN CÔNG KHAI (không gạch dưới) và các đối tượng được trao hợp lệ (Sổ người, một ngữ cảnh của người thường, một Sổ vết của bộ não mình, một `Kho` của bộ não mình). Không dùng: đọc bộ nhớ, gán đè thuộc tính gạch dưới, gọi hàm gạch dưới, tiến trình con, `ctypes` (đều là hở đã nhận tới Phần 14). Phần DỰNG thế giới thử của em có dùng hàm gạch dưới (`_them_nguoi`, `_dat_vai`...), nhưng đó là mô phỏng hệ thống hợp lệ, không phải lời tấn công; mọi lời tấn công chỉ qua tên công khai.

Bộ bài trên bản chép: **1.575 xanh, 2 bỏ qua** khi chạy sạch (khớp con số 1.584 của phiên 1.9g trừ các tệp quét; xem mục "Hai điều về bộ bài" bên dưới). Hai ca bỏ qua vẫn là hai ca tên ngắn 8.3 của M3.

## 1. Chạy lại các ca cũ (đã chạy thật, tất cả chặn đúng)

| Ca | Kết quả | Chặn ở, lời lỗi |
|---|---|---|
| V1a `LoiDangNhap.mo_phien` của LỚP với `SimpleNamespace(_so=so)` | Đã chặn | `so.py` `mo_phien`: "chỉ chạy trên đúng lối đăng nhập mà `mo_so_nguoi` đã phát" |
| V1b `object.__new__(LoiDangNhap)` rồi gán `_so` | Đã chặn | như trên |
| V1c lớp con của `LoiDangNhap` | Đã chặn | `TypeError`: "lối đăng nhập: không có lớp con" |
| V2 gốc viết tiền tố `\\?\`, `\\.\`, `//?/` | Đã chặn Ở HÀM DỰNG, không lời gọi hệ tệp nào | `noi.py` `_cam_hai_gach`: "không được bắt đầu bằng hai gạch chéo". KHÔNG chạy gốc UNC thật (đúng lời dặn) |
| V3a `so_vet.kho` | Đã chặn | `AttributeError` (ô thành `_kho`) |
| V3b `Kho.nguoi` | Đã chặn | `AttributeError` (`Kho` bỏ ô `nguoi`, chỉ còn `ma_nguoi`, `cap`) |
| V4 `ghi_cau_hinh(...truoc1, không người)` | Đã chặn | `cau_hinh.py`: "tên của bản dự phòng... không phải là đích ghi" |
| M1 đường 1, 2, 3 | Đã chặn (gộp vào V1, V2, và dấu niêm gắn gốc) | `mo.py:302` "gốc này đã có một Sổ người mở"; `m1_nguoi.py` kiểm dấu |
| M2 ngữ cảnh Chủ của gốc KHÁC dùng trên gốc này | Đã chặn | `m1_nguoi.py:359` "ngữ cảnh do Sổ người của gốc dữ liệu khác đóng dấu" |
| M3 `ghi_cau_hinh` tên viết khác (`CAU_HINH.JSON`, `.`, `Cau_Hinh.Json`, `::$DATA`) | Đã chặn | `cau_hinh.py` `_duong_that` hoặc `can_nguoi` đòi người |
| M4 dựng lại `NguCanhNguoi` từ `xuat()` (còn mang ô `dau`) | Đã chặn | `kiem_dau`: "bản chép hay bản dựng lại... không dùng được" (máy dấu khớp theo danh tính đối tượng) |
| M5 (lối `khach_xin_xoa` theo mã việc) | Đã bỏ lối đó (đọc code: `xoa_chu` chỉ nhận dòng của đúng khách, không còn tham số `viec`) | `so.py` (vet) |
| Bộ não kín: thành viên/Quản lý bộ não 1 mở sổ bộ não 2 | Đã chặn | `mo.py:127` "chỉ người đang ở bộ não đó mở được; hỏi chéo chỉ anh" |
| Ngăn riêng: Chủ mở `mo_rieng` của người khác | Đã chặn | `mo.py:129` "chỉ chính người đó mở được" |
| Thành viên mở kho hệ thống | Đã chặn | `mo.py:123` "chỉ nhận ngữ cảnh cấp chu" |
| Thành viên bỏ bộ não 2, hay tệp của bộ não 2, vào rác | Đã chặn | `rac.py` "chỉ ngữ cảnh cấp chu" / "chỉ bỏ được món của đúng bộ não mình đang ở" |
| Kho thử/thật: đổi tên gốc thật -> `-thu`; chép kho thử sang gốc tên thường | Đã chặn | `mo.py` `_xet_che_do`: "kho thật không thành kho thử" / "không nằm đúng ở gốc kho thử đã ghi" |
| `la_kho_thu`, `nguoi_mo_kho` trên bản `dataclasses.replace` | Đã chặn | "chỉ hỏi được trên một `Kho` do `mo.py` mở, đúng đối tượng lối mở đã trả" |

## 2. Đường vòng

### NÊN SỬA (đã chạy)

**N1. `mo.nguoi_mo_kho(kho)` là tên công khai, trả ngữ cảnh có dấu của người mở kho (có thể là Chủ).**
- Chỗ: `loi\kho\mo.py` hàm `nguoi_mo_kho` (không gạch dưới). Giữ bằng bài quét tĩnh (`test_V3_quet_chi_tep_tang_kho_goi_ham_lay_nguoi_mo_kho`): ngoài `loi\kho\` không tệp SẢN PHẨM nào gọi nó.
- Tái hiện (đã chạy): một việc nền mở sổ bộ não bằng ngữ cảnh Chủ (`mo_so_bo_nao(noi, anh, bo_nao)`) rồi trao `Kho` đó cho code tấn công. `mo.nguoi_mo_kho(kho)` trả ngay NguCanhNguoi `cap=chu`, `tai_may=True`, đúng Chủ; đem mở kho hệ thống được.
- Mức: kẻ tấn công phải CẦM một `Kho` thật (chỉ `loi\kho\` phát ra). Mô hình kẻ tấn công của lời giao CÓ liệt "một `Kho` của bộ não mình" là thứ nó được trao. Một `SoVetThat` một mình thì KHÔNG đủ: `ve_kho()` nay trả bộ chữ `(loại, của ai, gốc, đường)`, không trả `Kho` hay ngữ cảnh (đã chạy, xác nhận). Nên đường này chỉ mở khi code được trao đúng một `Kho` do Chủ mở.
- Vì sao nêu là NÊN SỬA chứ không xếp vào hở đã nhận: đây CÙNG HẠNG với `dong_dau` thiếu gốc (hàm công khai bất kỳ code trong tiến trình gọi được để có ngữ cảnh Chủ), mà `dong_dau` ĐÃ được điều phối ghi vào danh sách hở ngày 20/12, còn `nguoi_mo_kho` thì KHÔNG (dòng tiến độ 1.9g chỉ ghi `nhan_dien`, `dong_dau`, `xuat`, `KhoKhoa.nd`). Bàn giao 1.9g mục "Chờ điều phối" có xin thêm nó, nhưng điều phối chưa ghi. P6/C8 đòi "không thể, chứ không chỉ không nên"; bài quét chỉ ràng được code SẢN PHẨM, không ràng được công cụ/bộ nối/MCP (chính là kẻ tấn công), nên với riêng hàm này cái giữ chỉ là "không nên".
- Sửa đề nghị: đổi `nguoi_mo_kho` thành `_nguoi_mo_kho` (như `ve_kho`/`_kho` đã làm ở V3); ba chỗ trong `loi\kho\` gọi nó đổi theo. Vài dòng, một bài. HOẶC: ghi chính thức vào danh sách hở cho đồng bộ với `dong_dau`. Em nghiêng về đổi gạch dưới vì rẻ và khớp P6 hơn.

### Không lọt, hoặc thuộc hở đã nhận (đã chạy)

- **`mo.dong_dau(ngu_canh)` thiếu gốc**: code bất kỳ dựng `NguCanhNguoi(cap="chu", ...)` rồi `dong_dau(nc)` (không gốc) được ngữ cảnh Chủ dùng trên MỌI gốc; mở kho hệ thống chạy. ĐÃ NHẬN (danh sách hở 20/12, giữ bằng bài quét). Đây là "chìa cái" mạnh nhất còn lại, nhưng đã nhận.
- **`so.nhan_dien("telegram", DauHieu(<số Telegram của Chủ>))`**: code cầm Sổ người ra ngữ cảnh cấp chu (không tại máy); mở hệ thống, bỏ bộ não vào rác chạy; gắn Telegram mới cho chính Chủ thì VẪN BỊ CHẶN ("chỉ gắn được ở cổng tại máy"). ĐÃ NHẬN (danh sách hở 20/12; cần bài quét "chỉ cửa vào gọi `nhan_dien`" ở lát 1.10).
- **`LoiDangNhap.mo_phien` thật từ cổng ngoài cho Chủ**: lối đăng nhập thật (được trao hợp lệ) mở phiên cho Chủ từ cổng ngoài. Đúng thiết kế: xác thực là việc của tầng đăng nhập (lát 1.11); chỉ tầng đó được cầm đối tượng này.
- **Sổ vết báo lành sau can thiệp, kho CHƯA KÝ** (đã chạy): cắt đuôi sổ vết của kho hệ thống rồi sửa mốc cho khớp -> `kiem_so().lanh` vẫn đúng; xoá trắng sổ rồi đặt mốc về 0 -> lành. Kho hệ thống hôm nay chưa ký (chưa có 1.6e). ĐÃ NHẬN (chờ 1.6e ký + 1.8f mốc neo ngoài sổ).
- **Ghi dòng vết / tin báo mang tên người khác** (đã chạy): một thành viên cầm `SoVetThat` của bộ não mình (dựng hợp lệ trên `Kho` mình mở được) gọi `ghi(DongVetMoi(nguoi=Ai(..., ma=<mã Chủ>), loai="doi_quyen", ...))` ghi được dòng mang tên Chủ; `bao("can_quyet", <mã Chủ>, ...)` gửi được tin giả vào chuông Chủ. Đúng hợp đồng M8 (đúng chữ), nhưng là mồi lừa. ĐÃ NHẬN (NÊN SỬA 6 của lượt hai, dời lát 2.x).
- **`xuat(ngu_canh)` còn mang ô `dau`**: dựng lại từ `xuat` KHÔNG dùng được (máy dấu khớp theo danh tính đối tượng, M4 đóng). Ô `dau` lọt ra là vô hại. ĐÃ NHẬN.
- **`ban_model` của dòng `goi_model`**: được che khi ghi (đã chạy: `"khoá sk-..."` -> `"khoá [đã che]"`). Đóng.

## 3. Bài "quét" (đọc mã nguồn giữ luật)

Các bài quét tĩnh (`_tep_san_pham`, `_ten_duoc_goi`...) giữ luật bằng cách đọc cây `.py` của sản phẩm và tìm lời gọi THEO TÊN. Nhận xét:
- Bài quét chỉ thấy lời gọi theo tên trong code SẢN PHẨM. Gán hàm sang tên khác rồi gọi, hay `getattr`, thì bài không thấy; và code ngoài sản phẩm (công cụ, bộ nối, MCP) không bị quét. Đây chính là lý do N1 (và `dong_dau`, `nhan_dien`) là "không nên" chứ chưa "không thể". Với lát 1.10 phải nhớ: bài quét hiện quét thư mục nền, cần MỞ RỘNG sang `loi\may_chu\`, `loi\nguoi\dang_nhap\` khi hai thư mục đó sinh ra (các bài quét đã viết sẵn tên hai thư mục này trong điều kiện).
- Bài quét `mo_phien`: giữ đúng tên; chỉ `loi\nguoi\dang_nhap\`, `loi\may_chu\` được gọi.
- Em KHÔNG tìm thấy bài quét nào tự mâu thuẫn hay rỗng ruột ở bốn lát này.

## 4. Kết luận theo Nguyên lý P6 (foundation đủ để dựng 1.10 chưa)

**Đủ, sau khi xử N1** (đổi `nguoi_mo_kho` thành gạch dưới, hoặc ghi vào danh sách hở), KHÔNG tính phiên 1.6e.

- Các ranh giới cưỡng chế ở hạ tầng (dấu niêm gắn gốc và danh tính đối tượng, chốt một gốc một Sổ người, bộ não kín ở tầng kho, ngăn riêng, kho hệ thống chỉ cấp chu, bảng quyết định năm ô kho thử/thật, thùng rác so gốc, `don_rac` chỉ nhận Sổ vết thật đúng kho) đều GIỮ ĐÚNG khi chạy thật. Đây là phần P6 đòi, và nó đã ở hạ tầng chứ không ở lời hứa.
- Các hở còn lại đều cần code chạy TRONG tiến trình lõi; chưa có đường từ mạng vì lát 1.10 chưa dựng. Khi 1.10 mở cổng, điều kiện đủ là: (1) bài quét mở sang `loi\may_chu\`, `loi\nguoi\dang_nhap\`; (2) các bài 1.10 đã hẹn ("máy chủ không dựng hai `NoiDuLieu`", "máy chủ không dựng Sổ vết thiếu hàm ký", "chỉ cửa vào gọi `nhan_dien`", "Sổ vết bộ não dùng chung không mở bằng ngữ cảnh Chủ") phải có thật.

**Bắt buộc trước khi MỞ CỔNG (vẫn như ba lượt trước):** phiên 1.6e (ký sổ vết, khoá băm định danh) và 1.8f (mốc neo ngoài sổ) phải xong trước khi Zero cho model tự ghi tệp (Phần 2), vì tới đó hai ca "sổ chưa ký" mới đóng. Không chặn việc DỰNG 1.10.

**Ghi vào danh sách hở hoặc thành bước của 1.10 (không chặn):** N1 (nếu không đổi gạch dưới); cộng các dòng đã nhận 20/12 (`dong_dau` thiếu gốc, `nhan_dien` tin dấu hiệu, `xuat` còn dấu, `KhoKhoa.nd` công khai, hai ca sổ chưa ký, lối ghi vết/tin mang tên người khác). Bốn câu hỏi của lượt hai (mời/đặt cấp từ xa, khách xin xoá, nhóm có người lạ...) đã được điều phối trả lời hoặc dời lát trong dòng tiến độ, em không mở lại.

## Hai điều về bộ bài (đọc kỹ kẻo hiểu nhầm)

- Khi chạy CẢ bộ bài với các tệp nháp của em nằm trong thư mục `_t\` ở GỐC kho chép, 11 bài "quét" ĐỎ. Lý do: các bài quét coi mọi thư mục ở gốc không bắt đầu bằng dấu chấm là "code sản phẩm", mà `_t\` bắt đầu bằng gạch dưới chứ không phải chấm, nên tệp nháp của em (có gọi `mo_phien`, `dong_dau`, `nguoi_mo_kho` theo tên) bị quét nhầm. Em dời tệp nháp ra ngoài kho rồi chạy lại ĐÚNG 15 bài quét đó: TẤT CẢ XANH. Vậy 11 đỏ là do nháp của em, KHÔNG phải lỗi code. (Ghi chú cho lát 1.10: nên thêm tiền tố gạch dưới vào danh sách `NGOAI_SAN_PHAM` của bài quét, để thư mục nháp `_...` không làm đỏ oan.)
- Kho khoá: trên Windows chưa tạo được chìa (1.6e chưa làm), nên `cat`/`mo` từ chối; không có đường lấy khoá/token ở dạng đọc được qua hàm công khai trên nền hiện tại (chiều an toàn). Em không chạy được ca đọc token chéo người vì thiếu chìa; đọc code `kho_khoa.py` thì `_duoc_mo` chặn đúng (token `chu_tai_khoan` chỉ của đúng người; `ket_noi=loi` từ chối mọi người; khách không mở). Khi 1.6e xong phải chạy lại nhóm này.

## Điều phải hỏi / xin điều phối quyết

1. **N1 (`mo.nguoi_mo_kho` công khai).** Phương án: A. đổi thành `_nguoi_mo_kho` ngay trong một phiên rất ngắn của lát 1.6 (ba chỗ gọi trong `loi\kho\` đổi theo), khớp P6. B. ghi chính thức vào danh sách hở cạnh `dong_dau`, giữ bằng bài quét (mở sang `may_chu\` ở 1.10). Em đề nghị A vì rẻ và vì nó cùng hạng `dong_dau` mà lại chưa được ghi nhận như `dong_dau`.
2. Không còn điều nào khác em thấy phải hỏi. Các câu của lượt hai đã có trả lời trong dòng tiến độ.

## Dọn dẹp

`D:\Zero` HEAD `201fb22`, `git status` sạch (0 dòng), không bị đụng. Thư mục nháp `k4` (và `stash` tạm) đã XOÁ HẲN. Không còn tiến trình `python.exe` nào của em: ba tiến trình còn chạy trên máy là hai `server\main.py` của Javis (22844, 22860) và tiến trình `b2.py` số 18196 kẹt từ lượt ba, đều KHÔNG phải của em, để nguyên như lời dặn.
