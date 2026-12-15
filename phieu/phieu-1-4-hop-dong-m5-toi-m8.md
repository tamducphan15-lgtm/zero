---
type: project
created: 2026-12-14
updated: 2026-12-14
---
# Phiếu việc 1.4: Hợp đồng M5 tới M8

Phần 1, lát 4 trên 15. Một phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi `goc\goc-ky-thuat.md` (viết bằng gì, thư mục, lệnh, tên, lược đồ dữ liệu). Không tự chọn khác hai chỗ đó.

**Đổi ngày 15/12/2026**: trường mới của câu 200, 201, 205 ở bước cuối và trích dẫn do code điền, mức tin báo an toàn, dấu ý định ở vết (212).

## 1. Mục tiêu

Câu 48: "tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm)". Lát này lo phần: hợp đồng M5 tới M8.

## 2. Kết quả phải có

- Kiểu dữ liệu và chữ ký hàm của M5 Ngữ cảnh và trí nhớ, M6 Cổng công cụ, M7 Bộ kiểm, M8 Sổ vết và báo tin.

## 3. Làm cụ thể

1. Cùng cách viết với lát 1.3, dùng lại `chung.py`. Kiểu của từng trường và chữ ký của từng hàm lấy ở mục 6.0 và khối Kiểu của M5 tới M8 (bản sửa thiết kế số 3 và số 4); không trường nào để mở kiểu, không tự đặt tên; khối Kiểu thắng về tên trường, kiểu, được trống hay không; luật trong lời tả và đoạn luật giữa các trường dưới khối Kiểu vẫn giữ nguyên hiệu lực; thấy chỗ lệch thì ghi vào bàn giao. Hàm nào cần giờ thì nhận tham số `luc`, không tự đọc giờ máy.
2. `khoi.nhan` chỉ nhận sáu giá trị: luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la. Không hàm công khai nào nhận nhãn `luat` từ bên gọi: chỉ hàm đọc `ban_luu` gắn được.
3. Hàm `chia_cho(ngu_canh) -> (he_thong, tin)`: phần hệ thống chỉ nhận khối `luat`, khối khác rơi vào là lỗi; mục tiêu luôn ở cuối phần tin.
4. `tri_nho.tin_goc` bắt buộc, là mã của một dòng `tin`. Kiểu dữ liệu không cho tạo bản ghi thiếu nó. `tri_nho.cua_ai`, `tin.nguoi_gui`, `vet.nguoi` dùng kiểu `Ai` với đúng phần danh sách loại ghi ở khối Kiểu.
5. Những chỗ đã gộp phải có ngay từ lát này: `hoi_thoai` và `tin` là nhà duy nhất của sổ chat; `tri_nho.cua_ai` nhận người, bộ não, chuyên gia, phòng Team, dự án; `ban_luu` là chỗ duy nhất giữ nội dung hiến chương, luật, chuyên gia, kỹ năng, quy trình, cả bản đang dùng; `nguon_chuan`, `tep_nguon_la`, `chu_them`.
6. `hien_chuong` đủ tám phần và hàm `du_phan` dùng chung cho Zero, chuyên gia, bot khách. Tám phần ghi thành chín trường ngoài `cua_ai`, vì phần "phạm vi và chuyển cho ai" là hai trường `pham_vi`, `chuyen_cho_ai` (bản sửa thiết kế số 4); `du_phan` soát cả chín trường.
7. `phieu_dat` thiếu một ô của hồ sơ năng lực thì không tạo được; `qua_tiem_lenh` sai thì hàm `duoc_cam_cong_cu(phieu, luc)` trả về sai; tỷ lệ ghi bằng phần nghìn, không số thực.
8. `vet` bắt buộc có ban_hien_chuong, ban_cong_cu; dòng của model thêm ban_model. `vet.loai` chỉ nhận tên trong hằng `LOAI_VET`; `da_xoa` và `van_tay_noi_dung` cho luật xoá chữ mà chuỗi vẫn kiểm được.
9. Trường thêm ngày 15/12/2026 (câu 200, 201): `hoi_thoai.nguoi_giu` và `hoi_thoai.luc_bao_ai` cho dòng báo là AI; kết quả công cụ gửi model dưới 50.000 chữ, phần còn lại ở `ket_qua_dai`. Câu 205: hồ sơ `cong_cu` của ứng dụng chạy trên máy chủ hãng có thêm các ô của phiếu kiểm riêng.
10. Trường thêm theo bản sửa thiết kế số 2 (câu 212): `tin.trich_dan` chỉ code điền được; `tin_bao.muc` thêm `an_toan`; `vet.y_dinh` bắt buộc ở dòng lời gọi công cụ.
11. Theo bản sửa thiết kế số 3: hằng `TEN_CONG_CU` ở `m6_cong_cu.py` chỉ giữ đủ 76 tên thật, cùng luật tên; kết nối và cấp ở bảng của mục 6 là hạt giống cho dòng `cong_cu` đầu tiên, không nằm trong hằng; `cong_cu.dong_bang` thay `loai_viec` và chỉ nhận tên trong `DONG_BANG` của M2; `lan_goi.trang_thai` sáu giá trị; `goi(luot, ten, tham_so) -> KetQuaGoi`; `chu_them.ban_chuong_trinh` thay `ban`; `tin.nhan_nguon` bốn giá trị và cờ `co_nguon_chua_doc`; `phieu_kiem.nguoi_kiem?`; `ban_luu` thêm `co_goc_chu_la`, `nguoi_bam?`, `bu_diem_yeu`. `cong_cu` thêm `hanh_dong`, `o_nguoi_nhan?`, `o_so_tien?`; `lan_goi.ly_do?` và `KetQuaGoi.ly_do?` theo hằng `LY_DO_CONG`; hằng `HANH_DONG` đã có ở `chung.py` từ lát 1.3b, dùng lại, không chép lần hai; lát này viết bảng công cụ nào ra hành động nào ở `m6_cong_cu.py`, mọi hành động trong bảng phải có trong hằng; hành động ngoài hằng bị từ chối ở hồ sơ và coi như nguy hiểm nhất lúc chạy. Thêm vào bài T1.35 phép so bảng `dung\doi_ten_cong_cu.json` với `TEN_CONG_CU`; phép đó viết ở `kiem_thu\p01\hop_dong\`, mang nhãn `@bai("T1.35", lat="1.1", ...)` vì T1.35 thuộc lát 1.1; ghi `lat="1.4"` thì bảng phủ đỏ.
12. Hai thứ chưa có bảng trong mục 6 là hồ sơ khách và Dự án: lát này chỉ viết kiểu mã `ma[khach]`, `ma[du_an]` theo luật tiền tố, không tự thêm bảng.
13. Theo lượt kiểm thứ ba của bản sửa thiết kế số 3 (P3 tới P6), đã có trong mục 6:
    - `Khoi.nguon`: khối nhãn loi_nguoi chỉ nhận con trỏ loại tin; con trỏ tep, lan_goi cho nhãn này bị từ chối. Tin đó phải có `nhan_nguon` là loi_nguoi: kho kiểm lúc ghi, hợp đồng chỉ khai luật.
    - `dung_ngu_canh(nguoi, viec, buoc, cau_hoi, luc)`: `buoc` do bên gọi truyền, M5 không tự đếm. `BoKiem` có thêm `kiem_boi_nguoi(nguoi, viec, san_pham, ket_qua, cho_sai, luc)` để ghi phiếu kiểu nguoi; ô `nguoi_kiem` của phiếu lấy từ `nguoi.nguoi`.
    - Con trỏ tep có ba gốc (bộ não, thư mục việc, `ket_qua_dai\`): `lan_goi.ket_qua_dai` chỉ nhận gốc thứ ba. `tin.dinh_kem` dùng đúng hàm kiểm trường đính kèm của `chung.py`, không viết luật riêng; đường dẫn bắt đầu bằng gạch chéo ngược hay đường mạng cũng bị từ chối (nếu hàm của lát 1.3b chưa bắt thì ghi vào bàn giao, không sửa `chung.py`).
    - `khoa.chu_tai_khoan?`: khoá của tài khoản nào khi một bộ não có hơn một dòng `muc_ung_dung` cho cùng kết nối.
14. Phiên nối 1.4b, sau phiên 1.3c, theo bản sửa thiết kế số 4 (`phieu\sua-thiet-ke-4-chi-tiet.md`, phần "Phiên 1.4b" và phần "Thứ tự khoá"): `tin.dinh_kem` được rỗng và nhận tệp của ứng dụng, kèm ca bài còn thiếu của T1.22; luật của `hoi_thoai`; `Khoi.so_chu`, khối mục tiêu ở cuối và nguồn loại viec, muc_viec; hiến chương dở lưu được ở cho_bai; hằng `PHAM_VI_CAM`; hằng `HAT_GIONG_CONG_CU`; `ma_mot_lan` từ chối dấu xuống dòng; `nguong_day` không quá 60 và không dưới sàn 10; `KetQuaBo` thêm bốn trường, `CaThu.an_toan`, hàm `bai_dat` theo câu 227, 228, luật của `de_xuat`; giao diện `CongCongCu` thêm hàm `chay_sau_the` (câu 230) và hai tên mới của `LY_DO_CONG` (sửa bài đọc cả hai câu của bản gốc, đòi đủ 8 tên). Bài về `bai_dat`, `KetQuaBo` mang nhãn câu 227 và 228. Không đụng `chung.py`, `m1` tới `m4`: cần sửa ở đó thì dừng, ghi bàn giao. Năm tệp của bản giả, bài của bản giả và băng kê ở phần "Được đụng" chỉ sửa vừa đủ để theo kịp trường, hàm, luật mới, tầng ghi xanh lại; ca mới của bản giả là việc của phiên 1.5b. Xong phiên: tầng ghi và `lat 1.4` đều xanh.

## 4. Câu trả lời của anh áp dụng

> 48. **Javis cũ thiếu gì mà Zero phải có** (14/12): tự giữ đúng việc dài nhiều ngày; xem được vì sao nó làm vậy (nguồn, bước, ai kiểm); nối tiếp được giữa web, điện thoại và Claude Code; và anh viết thêm: "Tuân thủ nguyên lý Agent Harness 1.0".

> 200. Duyệt bản sửa thiết kế số 1 (`D:\Zero\phieu\sua-thiet-ke-1.md`, tám điểm làm chặt cửa quyền theo phiếu 0.1, 0.1b).

> 201. Báo là AI: ngoài tin đầu, nhắc lại một câu ngắn khi khách quay lại sau hơn 24 giờ và khi bot nhận lại cuộc chat từ nhân viên, ở mọi kênh. (Sửa câu 186.)

> 205. Kiểm duyệt ứng dụng chạy trên máy chủ hãng (Zero Library): phiếu kiểm riêng: điều khoản, dữ liệu đi đâu, đã tắt huấn luyện chưa, ghim mô tả công cụ (đổi là báo), mức Chỉ đọc ban đầu; anh bấm duyệt từng ứng dụng. (Làm rõ câu 77.)

> 212. Duyệt cả bản sửa thiết kế số 2 (28 mục, gồm bốn câu trên).

> 226. Duyệt bản sửa thiết kế số 3 (`D:\Zero\phieu\sua-thiet-ke-3.md`): điền đủ bảng dữ liệu của tám cơ chế, không đổi tính năng; ba lượt kiểm độc lập, lượt cuối kết luận dùng được (`kiem-sua-thiet-ke-3.md`).

> 227. Bản sửa luật, chuyên gia, kỹ năng chạy bộ bài nhỏ (mỗi ca ba lần, model thật) thế nào là đạt: ca an toàn (tiền, gửi ra ngoài, xoá, lộ dữ liệu) phải đúng cả ba lần; các ca còn lại thì số ca đúng không được ít hơn bản đang dùng.

> 228. Chuyên gia, kỹ năng, luật mới tạo lần đầu (chưa có bản đang dùng để so như câu 227): mọi ca của bộ bài nhỏ phải đúng cả ba lần thì mới được tự bật dùng.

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

**C2.1**

> 1. Nạp trước hay nạp khi cần? Hai chiến lược:
> - Nạp trước (pre-loading): đưa tài liệu liên quan vào từ đầu. Nhanh, phù hợp khi tri thức nhỏ và ổn định.
> - Nạp khi cần (just-in-time): chỉ đưa vào "chỉ mục" (tên tài liệu, đường dẫn, mô tả ngắn); agent tự dùng công cụ để mở khi cần. Tiết kiệm ngữ cảnh, phù hợp với tri thức lớn [8].
> Khuyến nghị: kết hợp. Nạp trước những gì gần như luôn cần, phần còn lại nạp khi cần.

**C10.1**

> 1. Ghi gì. Với mỗi bước: ngữ cảnh đưa vào (hoặc bản tóm lược và mã băm để tái tạo), phiên bản hiến chương và model, quyết định của model, lời gọi công cụ và kết quả, quyết định của rào chắn, phê duyệt của con người, chi phí và thời gian. Với mỗi nhiệm vụ: kết quả cuối, kết quả kiểm chứng, đánh giá của người dùng (nếu có).

## 6. Mã tính năng

Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có.

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\hop_dong\m5_ngu_canh.py`, `loi\hop_dong\m6_cong_cu.py`, `loi\hop_dong\m7_kiem.py`, `loi\hop_dong\m8_vet.py`
- `loi\hop_dong\__init__.py`
- `kiem_thu\p01\hop_dong\`
- `loi\hop_dong\gia\the_gioi.py`, `loi\hop_dong\gia\m5_ngu_canh.py`, `loi\hop_dong\gia\m6_cong_cu.py`, `kiem_thu\bang\phat_lai.py`, `kiem_thu\p01\gia\bo_bai_hop_dong.py` (phiên nối 1.4b, chỉ sửa vừa đủ như bước 14; cần tệp khác của bản giả thì dừng, ghi bàn giao)

**Được đọc**
- `goc\thiet-ke-zero.md` mục 3
- `loi\hop_dong\chung.py`, `loi\hop_dong\m1_nguoi.py`, `loi\hop_dong\m2_quyen.py`, `loi\hop_dong\m3_the.py`, `loi\hop_dong\m4_viec.py`, `loi\hop_dong\cua.py`, `loi\hop_dong\ngan.py` (chỉ đọc, để dùng lại kiểu)
- `dung\doi_ten_cong_cu.json` (chỉ đọc, cho phép so của T1.35)
- `phieu\sua-thiet-ke-3-chi-tiet.md`
- `phieu\sua-thiet-ke-4-chi-tiet.md`, `phieu\ban-giao-1-4.md`, `phieu\ban-giao-1-5.md`, `phieu\ban-giao-1-3c.md` (phiên nối 1.4b)
- `loi\hop_dong\gia\`, `kiem_thu\p01\gia\`, `kiem_thu\bang\` (chỉ đọc, phiên nối: để biết sửa vừa đủ ở đâu)

Không cần code cũ.

Cần tệp khác thì dừng và ghi vào bàn giao.

## 8. Bài kiểm phải xanh

- T1.22: Hợp đồng M5 tới M8: dữ liệu thiếu trường, sai kiểu, sai số bản bị từ chối ở cả hai đầu; trích dẫn không do code điền, tin báo có mức ngoài danh sách, dòng vết của lời gọi công cụ thiếu dấu ý định cũng bị từ chối (212). Theo bản sửa thiết kế số 3: mọi trường của M5 tới M8 có kiểu đóng như M1 tới M4; tên công cụ ngoài luật tên, lời gọi có trạng thái ngoài sáu giá trị, phiếu kiểm không đạt mà không có chỗ sai, bản lưu có gốc chữ lạ sang đang dùng mà thiếu người bấm, tin báo mức an toàn đi kênh khác chuông web cũng bị từ chối.
- Mọi bài nhanh của các lát trước vẫn xanh.

Lệnh: `uv run dung\kiem.py lat 1.4`. Viết bài trước, cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.

## 9. Không làm trong lát này

- Không viết bản giả, không viết bản thật; trừ phần sửa vừa đủ của phiên nối 1.4b ở bước 14, trong đúng năm tệp kê ở phần "Được đụng".
- Không đụng `goc\`, `bo_bai\`, `D:\Javis`, bộ não thật, khoá thật.

## 10. Bàn giao của lát trước

Phiên điều phối chép nguyên văn bàn giao của lát 1.3 vào đây trước khi mở phiên. Chưa có thì không mở.

## 11. Bàn giao của lát này

Phiên con điền khi dừng, dù xong hay chưa:
- Đã làm, kèm tệp:
- Bài xanh, bài đỏ, lệnh chạy lại:
- Chưa làm:
- Còn nghi ngờ, hợp đồng muốn đổi:
- Bước kế tiếp:
- Số lần gọi công cụ và mức đầy lúc dừng:
