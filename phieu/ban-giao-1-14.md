# Bàn giao lát 1.14: trang Người và cấp, công tắc tại máy (câu 266), người nghỉ

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 285). Một phiên.

**Trạng thái: A, B, C, D, E đã viết và có bài; kết quả tầng `lat` ở mục 12.** Bảy điều phải nói thẳng ngay đầu:

1. **Xoá THẬT thư mục `rieng\<người>\` chưa nối.** Hàm dọn người nghỉ tới hạn (`may_chu\duong\nguoi\don.py`) làm đủ thứ tự (ghi vết, chép câu gốc, xoá, đánh dấu) nhưng hàm xoá trên đĩa là thứ BÊN GỌI đưa vào. Lý do: bài quét T1.23 của lát 1.7 cấm mọi lệnh xoá ngoài `loi\kho\`, thùng rác lõi chỉ nhận bốn loại món (chat, tệp, ghi chú, bộ não), và phiếu 1.14 không mở `loi\kho\` (trừ thư mục đổi khuôn). Em không lách. Hôm nay Zero cũng chưa tạo thư mục `rieng\` nào và chưa có bộ hẹn giờ, nên chưa ai mất gì; nhưng tới khi có hàm xoá ở tầng kho thì sau 90 ngày phần riêng CHƯA bị xoá thật. Kế hoạch chạy nhanh, dòng lát 1.14, cũng ghi "gác việc tự xoá ngăn riêng sau 90 ngày". Em KHÔNG thêm dòng hoãn: `hoan.tsv` chỉ có loại `cau` và `tinh_nang`, mà câu 195 có bài thật ở lát này. Điều phối muốn một dòng thì thêm.
2. **Quyền bật tắt thêm mới chỉ được GHI vào sổ.** Trang cho chọn "Theo cấp, Bật thêm, Tắt bớt" cho 24 quyền; Cửa quyền (Phần 2) chưa có nên hôm nay lựa chọn đó chưa đổi điều gì người đó làm được. Trang không nói điều này: chờ điều phối quyết có thêm một dòng báo hay không.
3. **Hai bảng mới của công tắc và của dấu "đã dọn" nằm ngoài tầm nhìn của bài quét T1.37.** Bài quét chụp một danh sách bảng cố định (`BANG_SO`); em thêm bảng bằng bước đổi khuôn 0005 và phiếu chỉ cho em thêm TÊN vào bài cũ, nên bài quét không thấy hai bảng này đổi. Hàm đổi công tắc xếp loại `cua_minh` trong bảng `DUONG` (việc của chính Chủ) nhưng bên trong đòi cổng tại máy đúng như `tao_bo_nao`; em không xếp `chi_tai_may` vì bài cũ của loại đó khẳng định cứng "chỉ có `tao_bo_nao`" và đếm bộ não. Có bài riêng của lát này giữ luật của công tắc (mục 6). Lượt nâng cấp an toàn nên đưa hai bảng vào `BANG_SO` và thêm một loại riêng cho công tắc.
4. **Tầng ghi đỏ bốn lần trước khi xanh.** Ba lần lúc máy bận (phiên khác chạy bộ bài Javis ở `D:\Javis-wt`, em không đụng): hai lần quá trần 60 giây, và bài cũ `kho\test_kiem.py::test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay` (trần 2,5 giây cho một lần mở pytest con) đỏ cả ba lần. Vì trần, em gắn `cham` cho SÁU bài của chính em (những bài dựng cả máy chủ có đăng nhập), từng bài một, không thêm khối nào cho cả thư mục; ba bài còn lại của lát chạy ở tầng ghi. Khi bộ bài Javis chạy xong, tầng ghi hết 44,7 giây và bài cũ kia xanh lại. Lần đỏ thứ tư là thật và do em: bảng phủ đòi bài T1.29 mang câu 256 và bài T1.34 mang Nguyên lý C8.4; em thêm nhãn kèm phép khẳng định thật (mục 6). Một điều em hiểu sai giữa chừng, ghi lại cho khỏi lặp: chạy riêng bài `test_treo...` bằng `uv run pytest` thì nó LUÔN đỏ trên máy này, vì thư mục tạm khi đó nằm trong Temp của Windows (chậm); chỉ kết quả trong `kiem.py` mới có nghĩa. Em đã mất chừng mười phút chờ vì điều này.
5. **Đường dẫn mời dùng lại đúng cơ chế "mã cấp lại mật khẩu" của lát 1.11** (dùng một lần, 24 giờ, sổ chỉ cất bản băm). Người được mời mở đường dẫn thì thấy trang "Đặt mật khẩu mới" với câu "Anh chị đang dùng một mã cấp lại mật khẩu": đúng việc nhưng chữ chưa nói là lời mời. Trang đó nằm ở `web\trang\dang-nhap\`, phiếu không mở, em không sửa.
6. **Trang tài khoản hiện chữ `chi_hoi`** cho người cấp Chỉ hỏi (em thấy lúc thử tay): bảng tên cấp ở `web\trang\dang-nhap\goi.js` thiếu "Chỉ hỏi" và có một cấp "Nhân viên" không tồn tại. Tệp đó phiếu không mở; trang Người và cấp dùng bảng tên của riêng nó nên hiện đúng. Điều phối mở tệp thì sửa một dòng.
7. **Bốn bước Impeccable**: em đọc `shape.md`, `clarify.md`, `polish.md` (gần trọn), `craft-floor.md` (nửa đầu) và phần đầu `harden.md`; CHƯA đọc trọn `harden.md`. Không gọi lệnh nào của Impeccable ngoài bước quét của `kiem.py`. Không hỏi anh câu nào của `shape`: bản tóm ở mục 5.

Bài viết trước, thấy đỏ rồi mới viết code: lần chạy đầu đỏ ở `ModuleNotFoundError: No module named 'may_chu.duong.nguoi'`.

## 1. Lát 1.14 cho gì

- **Công tắc "Cho người khác dùng Zero"** (câu 266). Tắt (mặc định): y như trước, khoá "chưa có ngăn" còn nguyên, kể cả khi gọi thẳng đường máy chủ. Bật: người anh mời vào được Zero ở mọi cửa của họ, anh mời và đặt cấp được. Chỉ Chủ đổi được, chỉ ở cổng tại máy có dấu tại máy; mỗi lần bật hay tắt ghi một dòng vết. Tắt lại thì người đã mời bị chặn ngay ở lần nhận kế tiếp. Kho thử không đổi luật (câu 246, 249).
- **Trang Người và cấp** ở `/nguoi` (cả hai cổng): danh sách người; cấp ở từng bộ não; số quyền bật tắt thêm; cửa vào đã nối (chỉ nói loại: Web, Telegram, Zalo Bot...); người đang nghỉ kèm ngày sẽ xoá phần riêng. Chủ thấy mọi người; Quản lý chỉ thấy người có vai trong bộ não mình đang ở; cấp khác bị từ chối.
- **Mời**: tên (cũng là tên đăng nhập), bộ não, cấp; nhận một đường dẫn dùng một lần, hết hạn sau 24 giờ, chỉ hiện lần đó. Người nhận mở đường dẫn, đặt mật khẩu, đăng nhập, đọc dòng báo quyền xem, vào được.
- **Đổi cấp và quyền bật tắt thêm**: sổ ghi vết trước khi đổi (không ghi được vết thì không đổi); có hiệu lực ở yêu cầu kế tiếp của người đó. Hai mươi quyền trong `KHONG_BAT_DUOC` của hợp đồng (trong đó có bốn điều của bước 3: máy của anh, tiền và xoá hẳn không thẻ, mời người, đọc bộ não khác) không bật thêm được cho ai; tắt bớt thì quyền nào cũng nhận.
- **Người này nghỉ** (câu 195): khoá ngay ở mọi cửa, mọi phiên web bị thu hồi trong cùng giao dịch, hẹn xoá phần riêng sau 90 ngày; một dòng vết ghi mã người, không ghi tên, không ghi nội dung. **Mở lại** trước hạn: dùng lại như trước bằng mật khẩu cũ (phiên cũ không sống lại). Tới hạn rồi thì không mở lại.
- **Hàm "dọn người nghỉ đã tới hạn"** `don_nguoi_nghi_toi_han(so, nguoi_bam, luc, xoa_rieng, chep_cau_goc=None)`: giờ do bên gọi đưa (bài dùng đồng hồ giả). Xem điều 1.
- Trang tài khoản có thẻ "Người và cấp" dẫn sang trang này, hiện cho Chủ và Quản lý.

## 2. Từng lệnh để anh tự thử

Mở hai cửa sổ lệnh ở `D:\Zero`.

```
mkdir D:\ZeroThuTay
uv run dung\chay.py cai-dat --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
uv run dung\chay.py --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

Cửa sổ này đứng chờ (dừng bằng Ctrl+C). Ở cửa sổ thứ hai:

```
uv run dung\chay.py mo --goc D:\ZeroThuTay\ZeroDuLieu --chia D:\ZeroThuTay\ZeroChia
```

1. Trình duyệt mở ra: tạo tài khoản Chủ, đăng nhập, bấm "Tôi đã đọc".
2. Bấm "Tài khoản", kéo xuống thẻ "Người và cấp", bấm "Mở trang Người và cấp" (hoặc gõ `http://127.0.0.1:7801/nguoi`).
3. Thẻ "Mời người" đang khoá, kèm dòng "Chưa mời được ai: Zero đang chạy một ngăn...". Bấm "Bật, cho người anh mời dùng Zero".
4. Gõ một tên, chọn cấp, bấm "Tạo đường dẫn mời". Chép đường dẫn.
5. Mở một trình duyệt khác (hoặc cửa sổ ẩn danh), dán đường dẫn nhưng đổi phần đầu thành `http://localhost:7802` (cổng ngoài). Đặt mật khẩu, đăng nhập bằng tên vừa mời, bấm "Tôi đã đọc".
6. Về trình duyệt đầu, tải lại trang Người và cấp: bấm "Đổi cấp và quyền của <tên>", đổi cấp, bấm "Lưu cấp và quyền". Sang trình duyệt kia mở "Tài khoản": cấp đã đổi.
7. Bấm "Người này nghỉ", đồng ý. Ở trình duyệt kia bấm gì cũng bị đưa về trang đăng nhập và không đăng nhập lại được.
8. Bấm "Mở lại cho <tên>". Ở trình duyệt kia đăng nhập lại bằng mật khẩu cũ.
9. Thử `http://127.0.0.1:7802/nguoi` bằng tài khoản Chủ: không có nút đổi công tắc, mời và đổi cấp bị khoá kèm lý do.

Hai trình duyệt trên cùng một máy: dùng `127.0.0.1` cho một bên và `localhost` cho bên kia, vì bánh phiên không phân biệt cổng.

## 3. Thử tay em đã làm, bằng trình duyệt thật

Trên thư mục nháp ngoài kho, cổng 7801 và 7802, trình duyệt của công cụ, hai thẻ (`127.0.0.1:7801` cho Chủ có dấu tại máy, `localhost:7802` cho người được mời): tạo Chủ; trang Người và cấp lúc công tắc tắt (thẻ mời khoá, có dòng lý do); bật công tắc; mời "Người thử Nhi"; mở đường dẫn mời ở thẻ thứ hai, đặt mật khẩu, đăng nhập, bấm "Tôi đã đọc", trang chủ hiện "Xin chào Người thử Nhi... cấp Thành viên"; đổi cấp sang Chỉ hỏi kèm tắt bớt một quyền, thẻ thứ hai tải lại thấy cấp mới; cho nghỉ (trang hiện ngày xoá 21/03/2027), thẻ thứ hai bị đưa về trang đăng nhập; mở lại. Ở khổ 375 điểm bề ngang trang bằng đúng 375, không tràn, mọi nút cao 40 điểm. Lần chụp 375 đầu cho thấy thanh trên bị xuống dòng (nút Đăng xuất cao 58 điểm): em sửa trong `nguoi.css` rồi chụp lại.

Hai điều về cách thử: hộp hỏi lại của trình duyệt (`confirm`) em cho trả "đồng ý" bằng một dòng lệnh trong trang lúc thử, vì công cụ không bấm được hộp đó; đường dẫn mở tại máy em lấy bằng đúng hàm của lệnh `mo` với chỗ mở trình duyệt thay bằng ghi ra tệp (như lát 1.13). Nhật ký máy chủ không có mật khẩu, bánh phiên hay mã mời (đã dò). Em dừng đúng tiến trình mình mở (mã 34664), hai cổng không còn ai nghe. Tên và mật khẩu thử do em bịa, không ghi trong kho. Hai thẻ trình duyệt của công cụ còn mở (máy chủ đã tắt nên trang không còn chạy).

Ảnh chụp:
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-14\anh\nguoi-may-tinh.jpg`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-14\anh\nguoi-may-tinh-doi-cap-va-quyen.jpg`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-14\anh\nguoi-375.jpg`
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-14\anh\nguoi-may-tinh-cong-tac-tat-nua-co.jpg` (chụp nửa cỡ)
- `C:\Users\Admin\AppData\Local\Temp\claude\s\656396506090\scratchpad\1-14\anh\nguoi-375-danh-sach-truoc-khi-sua-thanh-tren.jpg` (phần danh sách ở 375; thanh trên trong ảnh này là bản TRƯỚC khi sửa)

CHƯA thử bằng trình duyệt: tắt công tắc rồi xem người đã mời bị chặn; trang nhìn bằng tài khoản Quản lý; đổi cấp cho người ở bộ não thứ hai (chưa có đường tạo bộ não trên web); bật thêm một quyền; lời báo khi tên trùng; đường dẫn mời dùng lần hai hay quá 24 giờ; tông sáng; phần "Quyền bật tắt thêm" ở khổ 375; thẻ "Người và cấp" trên trang tài khoản của Chủ (chỉ kiểm rằng nó ẩn với người cấp Chỉ hỏi); nút chép đường dẫn; Safari, Firefox, điện thoại thật. Các đường đằng sau có bài ở mục 6.

## 4. Đường và code thêm

`may_chu\duong\nguoi\duong.py` (mọi câu trả lời cấm lưu đệm; không đường nào khai `khoa_ai`):

| Phương thức, đường | Ai vào | Thân gửi | Trả |
|---|---|---|---|
| GET `/nguoi` | ai cũng được | | tệp trang tĩnh |
| GET `/nguoi/danh-sach` | Chủ, Quản lý | | `nguoi` (mã, tên, là Chủ, trạng thái, giờ nghỉ, hạn xoá, đã dọn, `cua`, `vai`), `bo_nao`, `cong_tac` (`bat`, `doi_duoc`), `moi_duoc`, `ly_do_khoa`, `cap`, `quyen`, `khong_bat_duoc`, `luc` |
| POST `/nguoi/cong-tac` | Chủ, chỉ khai ở cổng tại máy | `bat` | `bat`; 403 khi thiếu dấu tại máy |
| POST `/nguoi/moi` | Chủ | `ten`, `bo_nao`, `cap` | `nguoi`, `duong_dan`, `het_sau_gio`; 403 kèm câu khoá khi công tắc tắt hay không ở tại máy |
| POST `/nguoi/cap` | Chủ | `nguoi`, `bo_nao`, `cap`, `bat_tat` (tuỳ chọn; không gửi thì giữ lựa chọn cũ) | `dat` |
| POST `/nguoi/nghi` | Chủ | `nguoi` | `nghi`, `han_xoa_rieng` |
| POST `/nguoi/mo-lai` | Chủ | `nguoi` | `mo_lai` |

`loi\nguoi\so.py`, lớp `SoNguoiThat`, chỉ THÊM hàm (đều có tên trong bảng `DUONG`): `cong_tac_moi_nguoi()`, `dat_cong_tac_moi_nguoi(nguoi_bam, bat, luc)`, `nguoi_va_cap(nguoi, luc)`, `cho_nghi(nguoi_bam, nguoi, luc)`, `mo_lai(nguoi_bam, nguoi, luc)`, `nguoi_nghi_toi_han(luc)`, `sap_don_rieng(nguoi_bam, nguoi, luc)`, `ghi_da_don_rieng(nguoi_bam, nguoi, luc)`. Hàm có sẵn đổi đúng hai chỗ, đều là khoá "chưa có ngăn": `_cho_vao` (thêm vế đọc công tắc, chỉ ở kho thật) và dòng khoá trong `chon_nguon` (gọi `_cho_vao` thay cho hỏi thẳng `ngan_da_xong`). Dòng lọc gói theo ngăn trong `chon_nguon` giữ nguyên.

`loi\kho\doi\he_thong\0005_cong_tac_tai_may.sql`: hai bảng `cong_tac_tai_may` (tên, bật, giờ) và `nghi_da_don` (người, giờ). Kho đã có tự lên bước 5 lúc mở. Không bài đếm tệp đổi khuôn nào phải sửa.

`may_chu\duong\nguoi\don.py`: hàm dọn (điều 1).

Ai làm được gì do hàm của sổ quyết, đường chỉ đổi lời từ chối thành câu: mời, đặt cấp, mở lại đi qua `_duoc_doi` như cũ (chỉ Chủ, chỉ ở cổng tại máy, và phải qua cổng một ngăn hoặc công tắc); cho nghỉ là hàm lấy bớt quyền như `khoa_nguoi` (Chủ làm được từ cả cổng ngoài).

## 5. Giao diện, theo Impeccable

- Bản tóm của bước `shape` (em tự trả lời bằng mục 4 của phiếu, không hỏi anh): người dùng là Chủ, vào trang để xem ai đang dùng Zero và làm ba việc: mời, đổi cấp, cho nghỉ; Quản lý chỉ xem. Việc chính của trang lúc công tắc tắt là hiểu vì sao chưa mời được và bật ở đâu. Trạng thái phải có: công tắc tắt, chưa có ai khác, đang nghỉ, đã quá hạn, không ở tại máy, không có quyền xem. Giữ bố cục ba trang của lát 1.13 (thanh trên, thẻ, danh sách), không vẽ gì mới.
- Trang chỉ dùng biến của `web\mau.css` và luật chung `web\trang\dang-nhap\trang.css`; `web\trang\nguoi\nguoi.css` thêm luật cho ô chọn, dòng một người, lưới quyền, và thanh trên ở màn hẹp. Không màu, cỡ chữ, góc bo nào gõ thẳng.
- Bộ quét giao diện: 0 chỗ đỏ, không ngoại lệ nào. Như lát 1.13: bộ quét chỉ xét phần tử hiện sẵn trong tệp `.html`; huy hiệu và dòng người do JavaScript dựng thì nó không thấy.
- Mốc màn hẹp 600 điểm: lưới quyền về một cột, nút rộng hết bề ngang, chữ trên thanh trên nhỏ một bậc (14) để bốn mục vừa 375 điểm; thiếu chỗ thì phần mục cuộn ngang.

## 6. Bài

Bài mới, `kiem_thu\p01\trang_nguoi\`, nhãn `lat="1.14"`:

| Bài | Mã bài; câu; Nguyên lý | Tầng |
|---|---|---|
| công tắc tắt thì khoá còn nguyên, chỉ Chủ tại máy bật được, có vết (qua đường web) | T1.29; 219, 220, 266; P7 | lat |
| công tắc ở sổ: chỉ Chủ có dấu tại máy đổi được, tắt thì người khác Chủ không vào; mời và đặt cấp vẫn chỉ tại máy | T1.29; 256, 266; C8.4 | ghi |
| công tắc không đổi luật của kho thử | T1.29; 246, 249 | ghi |
| chỉ Chủ mời và đặt cấp và chỉ tại máy, đường dẫn dùng một lần, cấp đổi có hiệu lực ngay, có vết | T1.29; 5, 6, 50, 256; C6.7, C8.4 | lat |
| bật tắt từng quyền, quyền ngoài phạm vi cấp không bật được cho ai khác Chủ | T1.29; 6; P7, C8.4 | lat |
| Quản lý mở trang chỉ thấy người trong bộ não của mình | T1.29; 5; C8.4 | lat |
| trang là tệp tĩnh ở hai cổng, có luật màn hẹp, trang tài khoản có lối sang | T1.29; 13, 100 | lat |
| nghỉ khoá ngay ở mọi cửa và mọi phiên, Thành viên không cho ai nghỉ được, mở lại trước hạn là đủ | T1.34; 195; C4.6, C8.4, P7 | lat |
| ngày 89 chưa xoá gì, đủ 90 ngày chép câu gốc rồi xoá phần riêng, tệp chung còn nguyên | T1.34; 195; C4.6 | ghi |

Bài T1.34 thứ hai dùng một hàm xoá của BÀI (chỉ chạm `tmp_path`) và một hàm chép câu gốc của bài: nó giữ thứ tự, hạn, dấu đã dọn và dòng vết, không chứng minh việc xoá thật trên đĩa của sản phẩm (điều 1). "Việc của họ dừng" trong lời của T1.34: hôm nay chưa có Sổ việc; thứ có thật là mọi cửa và mọi phiên bị khoá.

Bài cũ đổi, từng bài và lý do:
- `nguoi\test_cong_mot_ngan.py`, bài `test_quet_moi_duong_va_cua_vao_co_duong_moi_la_tu_them`: bảng tham số `tham_so_doi` thêm một dòng cho hàm mới `mo_lai` (loại `doi_nguoi_khac`). Không đổi phép khẳng định nào.
- `nguoi\test_loi_dang_nhap.py`: KHÔNG đổi (em không thêm hàm nào vào lối đăng nhập).
- Không bài nào khẳng định khoá "chưa có ngăn" phải đổi: công tắc mặc định tắt nên mọi ca cũ chạy y nguyên.

## 7. Dòng hoãn

Không thêm dòng nào vào `dung\hoan.tsv`, nên không có lần ghi git `Hoan: `. Xem điều 1 về thứ đáng lẽ là một dòng hoãn mà tệp không có loại phù hợp.

## 8. Chỗ hở còn lại

1. Xoá thật phần riêng (điều 1). Phần sẽ nối khi các lát sau có: hàm `xoa_rieng` thật ở tầng kho (thư mục `rieng\<người>\`, chat riêng); hàm `chep_cau_goc` khi có trí nhớ chung; "việc của tôi" và "việc của họ dừng" khi có Sổ việc; bộ hẹn giờ gọi `don_nguoi_nghi_toi_han` theo lịch với ngữ cảnh của Chủ.
2. Quyền bật tắt thêm chưa có hiệu lực (điều 2). Tên tiếng Việt của 24 quyền em viết theo bảng 4.1 của thiết kế; bảy tên của bảng 4.2 và hai tên "Ghi trong bộ não", "Sửa luật của bộ não" là chữ của em.
3. Hai bảng mới ngoài tầm bài quét T1.37; hàm đổi công tắc xếp loại `cua_minh` (điều 3).
4. Công tắc bật thì người được mời vào được từ MỌI cửa đã nối và `chon_nguon` trả tài khoản cho họ, trong khi chưa có ngăn riêng: đây là đúng câu 266, và là phần an toàn đang gác (câu 262, 278).
5. Đường dẫn mời hiện theo địa chỉ trình duyệt của Chủ, tức `http://127.0.0.1:7801/...`: người ở máy khác không mở được cho tới khi Zero có đường vào từ ngoài (câu 283: hiện chỉ nghe ở máy).
6. Không có đường gỡ một người khỏi một bộ não, đổi tên người, tạo bộ não, gắn cửa Telegram hay Zalo trên trang này (Sổ người có `them_cua_vao`, `tao_bo_nao` nhưng phiếu không giao trang cho chúng). Người mời mà chưa mở đường dẫn trong 24 giờ: Chủ tạo đường dẫn mới bằng nút "Tạo mã cấp lại" ở trang tài khoản.
7. Quản lý không thấy Chủ trong danh sách (Chủ không có dòng vai): em chọn cách chặt nhất khớp chữ "chỉ xem người trong bộ não của mình".
8. Người đang nghỉ không cho nghỉ lần hai (hạn không dời); người đang bị khoá (trạng thái `khoa` của lát 1.9) thì cho nghỉ được, và mở lại sẽ đưa họ về "đang dùng".
9. Hộp hỏi lại dùng hộp của trình duyệt (như lát 1.13). Trang không có chính sách nội dung (CSP).
10. Chữ của trang đặt mật khẩu cho người được mời, và chữ `chi_hoi` ở trang tài khoản (điều 5, 6).

## 9. Chỗ tự chọn người dùng thấy, chờ điều phối nhận hoặc đổi

- Địa chỉ trang `/nguoi`; mục "Người" trên thanh trên của trang này (hai trang kia chưa có mục đó, chỉ có thẻ dẫn ở trang tài khoản).
- Tên công tắc "Cho người khác dùng Zero"; chữ hai nút "Bật, cho người anh mời dùng Zero", "Tắt, chỉ mình anh dùng Zero"; tắt thì có hỏi lại.
- Lúc công tắc tắt, dòng khoá là đúng câu của phiếu cộng một câu chỉ chỗ bật.
- Mọi chữ khác trên trang, kể cả câu "Bốn điều luôn chỉ thuộc về Chủ..." và ba lựa chọn "Theo cấp, Bật thêm, Tắt bớt".
- Cấp mặc định khi mời là Thành viên.
- Quản lý thấy thẻ dẫn sang trang này và thấy danh sách người của bộ não mình, không thấy nút nào.
- Chủ ở cổng ngoài: xem được, cho nghỉ được, không mời, không đổi cấp, không mở lại được.
- Đã quá hạn 90 ngày thì không còn nút "Mở lại".

## 10. Điều lát 1.15 phải biết

- Trang mới nạp `/mau.css`, `/trang/dang-nhap/trang.css`, và nếu cần ô chọn hay thanh trên bốn mục thì `/trang/nguoi/nguoi.css`.
- Thêm hàm công khai vào `SoNguoiThat`: phải có tên trong bảng `DUONG` kèm loại; loại `doc` không được có lệnh ghi bảng trong mã nguồn (ghi vết thì được); loại nào ngoài `cua_vao`, `doi_nguoi_khac` cũng phải chạy tới cùng ít nhất một lần trong bài quét (hàm "chưa tới lúc thì trả sai" thay cho ném lỗi); loại `doi_nguoi_khac` phải có dòng trong `tham_so_doi` của `test_cong_mot_ngan.py`. Hàm nhận ngữ cảnh ở tệp ngoài `so.py` mà tự xét kiểu `NguCanhNguoi` thì bài quét dấu niêm đòi gọi phép kiểm dấu: hoặc đừng xét kiểu, để sổ xét.
- Đường đòi cấp: `ai_duoc_vao=("chu", "quan_ly")` là "một trong hai".
- Bài cần Chủ đã đăng nhập ở cổng tại máy: `chu_tai_may`, `bat_cong_tac`, `moi` ở `kiem_thu\p01\trang_nguoi\conftest.py`.
- Mục 7 của phiếu mà kê `kiem_thu\p01\nguoi` hay `kho_du_lieu` thì tầng ghi gom cả hai thư mục đó, sát trần 60 giây khi máy bận.

## 11. Kết quả chạy thật trước khi ghi git

- Năm thư mục liên quan chạy đủ cả bài `cham` (`trang_nguoi`, `nguoi`, `kho_du_lieu`, `trang`, `giao_dien`, `dang_nhap`, `khung`, bài quét xoá): "593 passed, 2 warnings in 105.06s".
- `uv run dung/kiem.py ghi` lúc máy bận: hai lần "ĐỎ: tầng ghi quá trần 60 giây (60.0 giây)", một lần "ĐỎ: tầng ghi có bài hỏng (mã thoát 1)" (bài cũ `test_treo...`). Lúc máy rảnh, qua móc ghi git: "1 failed, 398 passed, 2 skipped, 107 deselected in 43.37s" (bảng phủ đòi câu 256 và C8.4), rồi sau khi thêm nhãn: "399 passed, 2 skipped, 107 deselected in 43.56s", "Tầng ghi: xanh trong 44.7 giây (trần 60).", "Quét giao diện: 5 tệp, 0 chỗ đỏ." Lần ghi code: `ec64db3`.
- Không tạo `D:\ZeroDuLieu`, `D:\ZeroChia`, `D:\ZeroThuTay`; không mở cổng 7777; không để lại tiến trình.
- Vân tay `C:\Users\Admin\.claude\settings.json` đầu phiên: `005d3663c73b11fa...`.

## 12. Kết quả tầng `lat`, băng phát lại, vân tay cuối phiên

Chạy trên `9d6acf5` (code ở `ec64db3`, tệp này vào git ở `9d6acf5`).

- Tầng ghi qua móc lúc ghi `9d6acf5`: "Tầng ghi: xanh trong 45.3 giây (trần 60)."
- `uv run dung/kiem.py lat 1.14`: "1857 passed, 2 skipped, 2 warnings in 98.92s (0:01:38)", "Tầng lat: xanh trong 100.0 giây (trần 600).", "Quét giao diện: 14 tệp, 0 chỗ đỏ.", "Bảng phủ tới lát 1.14: 123 mục đã tới, 1104 mục chưa tới, 17 mục hoãn, 0 chỗ đỏ.", "Lát 1.14: xanh (100.6 giây)."
- `uv run dung/kiem.py lat 1.13`: "1857 passed, 2 skipped, 2 warnings in 97.78s (0:01:37)", "Tầng lat: xanh trong 98.9 giây (trần 600).", "Quét giao diện: 14 tệp, 0 chỗ đỏ.", "Bảng phủ tới lát 1.13: 118 mục đã tới, 1109 mục chưa tới, 17 mục hoãn, 0 chỗ đỏ.", "Lát 1.13: xanh (99.4 giây)."
- `uv run kiem_thu/bang/phat_lai.py`: "Băng ngay-mau.jsonl: 40 sự kiện, khớp mong đợi, phát hai lần ra cùng một sổ."
- Hai bài bị bỏ qua là hai bài `ngan_8_3` tự bỏ qua trên ổ D. Sáu bài `cham` của lát này chạy ở tầng `lat` (1857 bài, lát 1.13 là 1848).
- Vân tay `C:\Users\Admin\.claude\settings.json` cuối phiên: `005d3663c73b11fa...`, y như đầu phiên.
- Cổng 7801, 7802 không còn ai nghe. Thư mục nháp còn dữ liệu thử (`ZeroDuLieu`, `ZeroChia` trong thư mục nháp ngoài kho) và nhật ký máy chủ thử; tệp chứa đường dẫn mở tại máy đã xoá.

## 13. Số lần gọi công cụ

Khoảng 75 (mốc của lời giao là 70). Phần vượt: bốn lần tầng ghi đỏ, hai lần chờ máy rảnh, và phần thử tay bằng trình duyệt (khoảng 15 lần).
