---
type: project
created: 2026-12-14
updated: 2026-12-15
---
# Phiếu việc 1.3: Hợp đồng M1 tới M4

Phần 1, lát 3 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trường mới của câu 200, 202, 203 ở bước 9 và hằng cửa vào chung, trạng thái mục việc, thẻ sửa luật, thiếu mức ứng dụng là chưa nối (208, 212).

**Đổi ngày 15/12/2026, 12:30** (câu 219 tới 221): trích thêm câu 218, 219, 220; bước 11 thêm hợp đồng cho ngăn, để Phần 14 không phải sửa hợp đồng.

## 1. Mục tiêu

Câu 48: "tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm)". Lát này lo phần: hợp đồng M1 tới M4.

## 2. Kết quả phải có

- Kiểu dữ liệu và chữ ký hàm của M1 Sổ người, M2 Cửa quyền, M3 Thẻ hỏi, M4 Sổ việc.
- Hàm kiểm ở cả hai đầu: bên gửi và bên nhận.

## 3. Làm cụ thể

1. Viết đúng trường ở mục 6 của trang Nền kỹ thuật. Không thêm, không bớt, không đổi tên. Kiểu của từng trường và chữ ký của từng hàm lấy ở mục 6.0 và khối Kiểu của M1 tới M4 (bản sửa thiết kế số 3 và số 4); khối Kiểu thắng về tên trường, kiểu, được trống hay không; luật trong lời tả và đoạn luật giữa các trường dưới khối Kiểu vẫn giữ nguyên hiệu lực; thấy chỗ lệch thì ghi vào bàn giao.
2. Những chỗ đã gộp phải có ngay từ lát này, vì sau đây hợp đồng khoá: `canh` cho mọi kiểu canh; `viec.hoi_thoai` thay bảng hẹn báo khách; hai cột `loc` trong `goi_y`; không bảng mục tiêu riêng; bốn bảng ngăn riêng dùng đồng hồ của Sổ việc; `tinh_hinh_viec` là hàm đọc duy nhất cho danh sách việc của năm màn; `doc_viec` đọc đúng một việc theo mã, như khối Kiểu của M4 (bản sửa thiết kế số 4). Trường danh sách mục của `YeuCauViec` tên là `cac_muc`, vì `viec` đã có `muc` là mức của việc (bản sửa thiết kế số 4).
3. `bang_chung` là kiểu con trỏ, không phải chuỗi chữ. Kiểu dữ liệu không cho gán chữ tự do. Kiểu gốc `ConTro` cho mọi con trỏ, danh sách loại ở mục 6.0; `BangChung` là `ConTro` dùng làm bằng chứng, chỉ năm loại; `muc_viec.bang_chung` chỉ nhận ba loại lan_goi, tep, phieu_kiem; thẻ và gợi ý nhận thêm tin, phieu_loi như khối Kiểu ghi. Ba luật của bằng chứng ở mục 6.0 (không trỏ tới lời của Zero, chỗ đòi lời người thì tin phải là loi_nguoi, lời gọi phải đã xong) do kho kiểm lúc ghi; hợp đồng khai luật và kiểu.
4. `dem_dung` là bộ đếm duy nhất cho khuôn, đơn, lịch, shop mới, bậc model; không kiểu nào khác có ô đếm. Mức 0 và bậc model không cần người bấm; shop mới đủ năm cái là đủ (191); khuôn mức trên 0, đơn, lịch phải đủ và có người bấm. Dòng đếm có mã riêng theo luật chung, thứ được đếm nằm ở `doi_tuong?`; `can` phải bằng đúng số của hằng `CAN` (bậc model là 10, câu 224). `ranh_gioi` là ba danh sách, bắt buộc với mọi việc.
5. `khuon.kieu_noi_dung` bắt buộc. Viết luôn hàm `khuon_con_hieu_luc(khuon, tinh_trang)` trả về đúng hay sai kèm điều còn thiếu. Giờ hiện tại lấy ở `tinh_trang.luc`: khuôn tới hoặc quá `het_han` là hết hiệu lực; khuôn có ô trống kiểu chu_tu_do là thiếu.
6. Dùng `dataclass(frozen=True)` và một hàm `kiem(ban_ghi)` mỗi kiểu; không thêm thư viện.
7. Mỗi hợp đồng có số bản. Sai số bản là từ chối, có lời nói rõ bản nào.
8. Mỗi cơ chế một tệp: `m1_nguoi.py`, `m2_quyen.py`, `m3_the.py`, `m4_viec.py`. Giao diện là `Protocol` để bản giả và bản thật cùng theo.
9. Trường thêm ngày 15/12/2026 (câu 200, 202, 203): `cua_vao.bo_nao_dang_chon` và bảng `nhom_zalo_bot` cho Zalo Bot dùng chung, một nhóm đúng một bộ não; `the.hoi_thoai` để code đặt hạn thẻ (gắn cuộc chat khách thì nhắc 15 phút, hết 2 giờ; còn lại 4 giờ, 24 giờ); `lan_chay.ly_do_ket_thuc` đọc từ lý do kết thúc thật của Claude Code, không từ chữ thành công.
10. Trường thêm theo bản sửa thiết kế số 2 (câu 208, 212): hằng `CUA` ở `loi\hop_dong\cua.py` là danh sách cửa vào duy nhất, 13 tên, có `threads` ở nhóm cửa khách (câu 133, bản sửa thiết kế số 3); `muc_viec.trang_thai` đúng năm giá trị; `the.loai` thêm `sua_luat` bắt buộc nguyên văn luật cũ và đúng hai phương án; bộ não thiếu dòng `muc_ung_dung` cho một ứng dụng là chưa nối. Lập bảng đổi tên `dung\doi_ten_cong_cu.json` từ 76 tên công cụ của ứng dụng giả, đưa điều phối duyệt; tên thật là 76 tên ở khối Kiểu của M6.
11. Hợp đồng cho ngăn (câu 219, 220): hằng `NGAN` và bảng `NGAN_CHO` ở `loi\hop_dong\ngan.py` đúng như mục 3 và 6 trang Nền kỹ thuật, `chung` là tên duy nhất chạy được trước Phần 14; `goi.ngan` chỉ nhận tên trong hằng; bảng `kiem_ngan` và chữ ký `ngan_da_xong() -> bool`; `tinh_trang.co_ngan` do code đặt, không ai truyền vào; kết quả `ChuaMo` của `nhan_dien`; giao diện `TuThuNgan` (kết quả tự thử ngăn của lần khởi động: đạt, không đạt, chưa có) và giao diện chạy `chay(ngan, loai_luot, cho_ai, lenh)` dạng `Protocol`. `NGAN_CHO` điền đủ 13 loại lượt của hằng `LOAI_LUOT`; tên ngăn theo mẫu qua `ngan_cua`, `ngan_hop_le`, không thêm tên vào hằng lúc chạy. Chỉ khai, không viết cách chạy ở ngăn nào.
12. Phiên nối 1.3b, theo bản sửa thiết kế số 3 (`phieu\sua-thiet-ke-3-chi-tiet.md`, từng điểm A1 tới A8, B1 tới B11, C, và các mục theo lượt kiểm thứ hai, thứ ba, mục tệp đính kèm): bỏ hết dấu `ChuaKhoa`, thay bằng kiểu có kiểm; `Tien` thành kiểu có `so`, `loai_tien` (USD tính bằng phần triệu đô, làm tròn lên); kiểu gốc `ConTro` và `BangChung` năm loại; ép tiền tố mã bằng tên bảng và kiểm tiền tố ở mọi trường `ma[x]`; thêm hằng `CAP_NGU_CANH`, `Y_DINH`, `AI_BAM`, `HANG`, `LOAI_MODEL`, `LOAI_VIEC`, `MUC_NGHI`, `DONG_BANG`, `LY_DO_QUYEN`, `LY_DO_GOI_NGUOI`, `LY_DO_KET_THUC`, `HUY_HIEU`, `LOAI_LUOT`; hằng `CAN`, `KHONG_BAT_DUOC` (20 dòng); hằng `HANH_DONG` đặt ở `chung.py`, đủ 88 tên chép đúng danh sách ở khối Kiểu của M6, vì `the.lam_gi` chỉ nhận tên trong hằng này (bảng công cụ ra hành động để lát 1.4 viết); kiểu `Ai`, `Lich`, `ThamSo`, `Model`, `DauHieu`, `LenhMay`, `LuotCoDinh` và giao diện `DongHo`; các hàm ghi của Sổ việc và `chay_mot_luot` ở khối Kiểu của M4; lượt trò chuyện là một `viec` loại chat, tra_loi_khach hay goi_thoai, theo đoạn "Việc của lượt trò chuyện" ở cuối khối Kiểu của M4 (bắt buộc `hoi_thoai`, `khoi_dong` là ngay); `the.viec` chỉ được trống khi thẻ không có `lan_goi`; `bac_model.viec` bắt buộc; `the.bang_chung?` bắt buộc hay được trống theo bảng "Bằng chứng của thẻ" ở khối Kiểu của M3 (phần phải tra `viec`, `khuon` để kho kiểm, hợp đồng chỉ khai); `the.hoi_thoai` chỉ cho hội thoại loại khach; `YeuCauViec.muc`, hàm `them_muc`, `muc_viec.doi_tuong?`, `dong_lan_chay` nhận `loi`; `nhan_dien` trả thêm `CanChonBoNao`; `chon_model` nhận thêm `viec` và `ModelDaChon.tang` có `bac_model`; `ConTro.ung_dung?` và hàm kiểm trường đính kèm; `the.yeu_cau?` với kiểu `YeuCauManHinh`, `RaNgoai`, hằng `HANH_DONG_MAN_HINH` (19 tên) ở `chung.py`, `yeu_cau` nằm trong vân tay thẻ; luật giữa các trường viết đủ dưới khối Kiểu của M2, M3, M4; `dat_tinh_trang` nhận thêm đồng hồ và tự đặt `luc`; bảng `TRUONG` của bài T1.21 chép lại theo khối Kiểu, không còn dấu `~`. Trường thêm hay đổi tên đều có ghi "(bản sửa 3)" ở mục 6.
13. Phiên nối 1.3c, theo bản sửa thiết kế số 4 (`phieu\sua-thiet-ke-4-chi-tiet.md`, phần "Phiên 1.3c" và phần "Thứ tự khoá"): `YeuCauViec.cac_muc` và ca bài còn thiếu của T1.21; khuôn có `luc_bo` là hết hiệu lực; `RaNgoai.tep` trống khi đưa cả bộ não; `BoNoi.chay_mot_luot` khai đúng kiểu; kiểu `Ai` kiểm tiền tố ở một chỗ, giữ nguyên khuôn câu báo lỗi "<loại> phải mang mã <tiền tố>_ và 26 chữ ULID"; `chung.py` thêm dấu kiểu đính kèm được rỗng, tên thứ mười một viec của `LOAI_CON_TRO` (sửa bài đọc cả hai câu của bản gốc, đòi đủ 11 tên), lời chú bốn kho; giao diện `TheHoi` thêm hai hàm `doc_the`, `quet_han` và lời chú hai luật `ai_bam`, "Ai đọc được một thẻ" (câu 229, 231). Không đụng `m5` tới `m8`. Ba tệp của bản giả kê ở phần "Được đụng" chỉ sửa vừa đủ để bản giả theo kịp trường và hàm mới, tầng ghi xanh lại; ca mới của bản giả là việc của phiên 1.5b. Sửa bài nào của lát 1.4 (trong `kiem_thu\p01\hop_dong\`) thì kê từng bài và lý do vào bàn giao. Xong phiên: tầng ghi và `lat 1.3` đều xanh.

## 4. Câu trả lời của anh áp dụng

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 200. Duyệt bản sửa thiết kế số 1 (`D:\Zero\phieu\sua-thiet-ke-1.md`, tám điểm làm chặt cửa quyền theo phiếu 0.1, 0.1b).

> 202. Zalo Bot: một bot chung cho mọi bộ não; bot biết người hoặc nhóm thuộc bộ não nào theo danh sách anh cấp, bộ não vẫn kín, ai ở nhiều bộ não thì chọn bằng một lệnh ngắn. Anh đã được báo giới hạn bản miễn phí (50 người, 3 nhóm, 3.000 tin mỗi tháng, nhóm còn thử nghiệm, không có nút bấm). (Sửa câu 93, 159.)

> 203. Thẻ duyệt liên quan tới khách: nhắc sau 15 phút, hết hạn sau 2 giờ; quá hạn thì báo Quản lý và xin lỗi khách, hẹn người liên hệ. Thẻ khác giữ câu 51. (Làm rõ câu 51.)

> 208. [Đã sửa hoặc làm rõ ở câu 216] Lời trong chat trái luật đã lưu (ví dụ luật "không giảm quá 10%", anh nói "giảm 15% cho chị Lan"): Zero mở thẻ sửa luật in nguyên văn luật cũ, hỏi đổi luật luôn hay chỉ ngoại lệ lần này; anh bấm. Lời trong chat không tự đè luật. (Mục 9.)

> 212. Duyệt cả bản sửa thiết kế số 2 (28 mục, gồm bốn câu trên).

> 216. [Đã sửa hoặc làm rõ ở câu 218] Người không đặt luật mà nói trái luật đã lưu (ví dụ Thành viên đòi giảm 15% khi luật Quản lý đặt là 10%): Zero từ chối, nói rõ luật; người đó được nút xin Quản lý duyệt ngoại lệ. Chỉ người đặt luật, Quản lý hoặc anh mới được thẻ sửa luật. (Làm rõ câu 208.)

> 218. Thành viên xin ngoại lệ với luật do chính anh đặt: anh duyệt. Luật của ai thì người đó duyệt ngoại lệ. (Làm rõ câu 216.)

> 219. Lời anh: "Chia ngăn window này chưa cần thiết giai đoạn này, đây là tính năng nâng cao, để cuối cùng làm." Phiếu 0.2 và mọi phần dựng ngăn Windows dời về cuối, trước khi mở Zero cho bất kỳ ai ngoài anh. Phần 1 bắt đầu ngay. (Sửa thứ tự Bước 0 trong kế hoạch.)

> 220. [Đã sửa hoặc làm rõ ở câu 246, 249] Trong lúc chưa có ngăn: chỉ mình anh dùng Zero; lệnh máy chỉ chạy trong thư mục việc, lệnh nào ra ngoài thư mục việc thì có thẻ; MCP tự viết chưa bật; khi anh vắng không chạy lệnh máy; chị Nhi, anh Cường, nhân viên, khách chưa dùng tới khi ngăn xong. (Tạm thời chặt hơn câu 91, 193, 198.)

> 246. [Đã sửa hoặc làm rõ ở câu 249] Bản thử (kho thử) và các cửa vào (20/12/2026, đổi phần "người thử chỉ vào được qua cổng tại máy" của câu 220 cho riêng kho thử): bản thử mở mọi cửa, người thử vào được bản thử từ Telegram, Zalo, để đợt dùng thử trên dữ liệu thử trong kế hoạch chạy được. Kho thật không đổi: chưa có ngăn thì chỉ nhận Chủ.

> 249. Làm rõ câu 246: trước khi có ngăn riêng (Phần 14), chỉ Chủ dùng bản thử từ Telegram, Zalo, bằng tài khoản thử. Người khác và khách lạ chưa vào được bản thử từ ngoài. Mời người, gắn lối vào trên bản thử vẫn theo luật chung.

## 5. Đoạn Nguyên lý áp dụng

**P5**

> ## P5. Hợp đồng rõ ràng
> Phát biểu. Agent làm việc theo một "hợp đồng" tường minh: mục tiêu thật (không chỉ chỉ tiêu), phạm vi được và không được làm, thứ tự ưu tiên khi các mục tiêu xung đột, định nghĩa hoàn thành, và quy tắc khi gặp mơ hồ.
> Vì sao. Model nhạy cảm với diễn đạt (F9), quên ràng buộc khi có quá nhiều (F10), tự đoán ý khi yêu cầu mơ hồ (F11), và đi tắt khi chỉ được giao chỉ tiêu (F17).
> Hệ quả thiết kế.
> - Viết chỉ dẫn ở "độ cao vừa phải": đủ cụ thể để định hướng hành vi, đủ khái quát để model tự xử lý tình huống mới, tránh cả hai cực là quy tắc cứng nhắc và hướng dẫn mơ hồ [8].
> - Giải thích lý do của ràng buộc, không chỉ ra lệnh. Model tuân thủ tốt hơn khi hiểu mục đích, và suy rộng được sang tình huống chưa nêu.
> - Số quy tắc bắt buộc càng ít càng tốt; quy tắc nào quan trọng tới mức không được vi phạm thì chuyển xuống harness để cưỡng chế bằng code (xem P8).
> - Quy tắc rõ ràng cho mơ hồ: khi nào tự quyết với giả định được nêu ra, khi nào phải hỏi.

**P9**

> ## P9. Đơn giản tối thiểu đủ
> Phát biểu. Bắt đầu với kiến trúc đơn giản nhất có thể giải quyết vấn đề, và chỉ thêm thành phần (thêm công cụ, thêm bước, thêm agent) khi có bằng chứng đo lường rằng nó cải thiện kết quả [7].
> Vì sao. Mỗi thành phần thêm vào là thêm token, thêm điểm hỏng, thêm khó quan sát. Hệ đa agent đặc biệt dễ đổ vỡ phối hợp (F25) và tốn kém [6][11][22]. Nhiều công cụ trùng lặp làm tăng lỗi chọn công cụ (F18) [10].
> Hệ quả thiết kế.
> - Thứ tự ưu tiên: một lần gọi model với ngữ cảnh tốt → luồng công việc cố định nhiều bước → một agent với vòng lặp → nhiều agent.
> - Ít công cụ nhưng mỗi công cụ làm trọn một việc có ý nghĩa nghiệp vụ.
> - Dùng đa agent khi công việc thật sự song song được, tách biệt được, và giá trị đủ lớn để bù chi phí [11].

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\m2_quyen.py`, `loi\hop_dong\m3_the.py`, `loi\hop_dong\m4_viec.py`, `loi\hop_dong\chung.py`
- `kiem_thu\p01\hop_dong\`
- `loi\hop_dong\ngan.py`
- `loi\hop_dong\cua.py`
- `dung\doi_ten_cong_cu.json` (lập xong thì dừng, điều phối duyệt rồi mới ghi vân tay; không sửa `dung\van_tay_duyet.txt`)
- `loi\__init__.py`, `loi\hop_dong\__init__.py`
- `loi\hop_dong\gia\the_gioi.py`, `loi\hop_dong\gia\m3_the.py`, `loi\hop_dong\gia\m4_viec.py` (phiên nối 1.3c, chỉ sửa vừa đủ như bước 13; cần tệp khác của bản giả thì dừng, ghi bàn giao)

**Được đọc**
- `goc\thiet-ke-zero.md` mục 3 và 4
- `phieu\sua-thiet-ke-3-chi-tiet.md`, `phieu\ban-giao-1-3.md` (phiên nối 1.3b)
- `phieu\sua-thiet-ke-4-chi-tiet.md`, `phieu\ban-giao-1-3b.md`, `phieu\ban-giao-1-4.md`, `phieu\ban-giao-1-5.md` (phiên nối 1.3c)
- `loi\hop_dong\m5_ngu_canh.py`, `loi\hop_dong\m6_cong_cu.py`, `loi\hop_dong\m7_kiem.py` (chỉ đọc, phiên nối 1.3c, để khai kiểu của `BoNoi` và biết chỗ `m5` đang kiểm `Ai`)
- `loi\hop_dong\gia\`, `kiem_thu\p01\gia\`, `kiem_thu\bang\` (chỉ đọc, phiên nối: để biết sửa vừa đủ ở đâu)

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.21: Hợp đồng M1 tới M4: dữ liệu thiếu trường, sai kiểu, sai số bản bị từ chối ở cả hai đầu; cửa vào ngoài hằng `CUA`, trạng thái mục việc ngoài năm giá trị, thẻ sửa luật thiếu nguyên văn luật cũ cũng bị từ chối (212); ngăn ngoài hằng `NGAN` cũng bị từ chối (219). Theo bản sửa thiết kế số 3: không trường nào còn để mở kiểu; tiền là `Tien` đủ số nguyên và loại tiền, số thực bị từ chối; mã sai tiền tố của bảng, con trỏ sai loại cho trường đó, giá trị ngoài `DONG_BANG`, `LY_DO_KET_THUC`, `LOAI_MODEL`, `LOAI_VIEC` bị từ chối; tên ngăn theo mẫu chỉ nhận đúng dạng `ngan_cua` sinh ra; `dat_tinh_trang` không nhận `luc` hay `co_ngan` từ bên gọi; khuôn tới hoặc quá `het_han` theo `tinh_trang.luc` thì hết hiệu lực; khuôn có tiền hạn quá 3 tháng, dòng đếm có `can` khác hằng `CAN`, quyền bật riêng ở dòng `KHONG_BAT_DUOC` bị từ chối; thẻ có `lam_gi` ngoài `HANH_DONG`, thẻ có `lan_goi` mà thiếu `viec`, việc của lượt trò chuyện thiếu `hoi_thoai`, dòng `bac_model` thiếu `viec` cũng bị từ chối; thẻ thiếu `bang_chung` ở dòng mà bảng "Bằng chứng của thẻ" ghi bắt buộc, hay mang con trỏ khác loại dòng đó cho, bị từ chối, và thẻ ở dòng được trống thì tạo được mà không cần con trỏ nào; `tao_viec` thiếu danh sách mục bị từ chối; thẻ duyet không mang `yeu_cau` mà thiếu `bang_chung` bị từ chối dù không có `lan_goi`, trừ dòng khuôn cố định; thẻ mang `yeu_cau` mà có `lan_goi`, có `viec`, `ai_khoi_y` khác lenh_ro, `lam_gi` ngoài `HANH_DONG_MAN_HINH` hay thiếu người bấm bị từ chối; thẻ tao_link_chia_se, cap_khoa_ai, xuat_bo_nao thiếu `ra_ngoai` hay thiếu một ô của nó bị từ chối, và thẻ tao_link_chia_se thiếu con trỏ tới thứ được chia sẻ bị từ chối; đổi một giá trị của `yeu_cau` thì vân tay thẻ đổi; quét `loi\hop_dong\` không có chỗ nào tự đọc giờ máy.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.3`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không viết bản giả (lát 1.5), không viết bản thật; trừ phần sửa vừa đủ của phiên nối 1.3c ở bước 13, trong đúng ba tệp bản giả kê ở phần "Được đụng".
- Không thêm cơ chế thứ chín.
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.2 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
