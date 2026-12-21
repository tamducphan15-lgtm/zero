# Bàn giao phiên 1.2d: tệp hoãn cho bộ gác

Ngày 21/12/2026. Đường chạy nhanh (câu 262 tới 274). Lát 1.2.

**Trạng thái: đã ghi git.** Điều phối mở `dung\phu.py`, `dung\kiem.py` cho phiên này ở `5591853`; bản vá soạn trong bản sao đã áp lên kho thật. Phiên làm thêm việc 2 điều phối giao giữa chừng: tầng ghi chỉ chạy bài của bộ gác, của lệnh kiểm và của phiếu đang làm.

## Điểm chờ điều phối

1. Tạo `dung\hoan.tsv` bằng lần ghi riêng của điều phối (lời ghi không bắt đầu bằng mã lát). Phiên này không tạo: lần ghi `1.2:` mà có tệp đó thì `lat 1.2` đỏ mãi. Tệp vắng mặt nghĩa là không hoãn gì. Nội dung lúc đầu, đúng một dòng:

```
loai	ma	lat	ly_do	cau_cho_phep	nang_cap
```

2. `dung\moc_git\pre-commit` KHÔNG nằm trong mục 7 phiếu 1.2 nên dòng chú của nó chưa sửa. Dòng đang ghi "chạy tầng ghi (bài nhanh trừ cham, trần 60 giây)"; nên thành "chạy tầng ghi (bài của bộ gác, lệnh kiểm và phiếu đang làm, trừ cham, trần 60 giây)". Lệnh trong móc không phải đổi.
3. Sàn của tầng ghi: riêng `kiem_thu\p01\gac\` và `kiem_thu\p01\kho\` là 70 bài, 33,8 giây lúc máy đang bận (cùng lúc đó cả bộ mất 73 giây thay vì 45 tới 52). Lát nào cũng cộng thêm bài của mình lên sàn này. Nếu còn chật: gắn `cham` cho vài bài dựng kho git mẫu nặng nhất của bộ gác là việc đổi bài cũ, cần điều phối quyết.
4. Vì sao qua `kiem.py` chậm hơn pytest thuần: KHÔNG phải do tệp ghi giờ. Đo riêng 3400 lần mở, ghi, đóng tệp trong Temp (32.638 mục): 0,4 giây; trong kho: 0,16 giây. `uv run --locked` khởi động 0,15 giây. Phiên đã đổi sang mở tệp ghi giờ một lần cho cả lượt (0,02 giây), không dời chỗ. Phần chênh còn lại không tái hiện được bằng phép đo riêng; máy đang chạy nhiều phiên nên thời gian dao động lớn.

## Tầng ghi mới (việc 2)

- `kiem.chon_bai_ghi(kho)`: luôn lấy `kiem_thu/p01/gac`, `kiem_thu/p01/kho`, cộng mọi thư mục và tệp `test_*.py` dưới `kiem_thu\` ở phần "Được đụng" của mục 7 phiếu ghi trong `phieu\dang-lam.md`. Phiếu đọc từ bản đã ghi git (hàm của bộ gác), nên phiên con sửa phiếu không đổi được phần chạy. Đường không có thật thì bỏ; thư mục cha đã trùm thì bỏ con.
- Không có `dang-lam.md`, không nêu phiếu có thật, hay mục 7 không kê thư mục bài nào: chạy cả bộ như cũ.
- Nhãn `cham` vẫn bị bỏ ở tầng ghi. Trần 60 giây và bài T1.18 cũ không đổi. Tầng `lat` vẫn chạy cả bộ.
- Dòng cuối của `kiem.py ghi`: "Tầng ghi: bài của bộ gác và của lát X: N bài (các đường dẫn)." hoặc "Tầng ghi: cả bộ: N bài."
- Hệ quả phải biết: bài của lát KHÁC không còn chạy ở lần ghi. Phiên sửa code dùng chung mà làm hỏng bài lát khác thì chỉ `lat` mới thấy. Điều phối chạy `lat` sau mỗi phiên như đã định.
- Bài: `kiem_thu\p01\gac\test_tang_ghi.py`, 4 bài nhãn T1.18 (lát 1.1). Viết trước, chạy thấy 4 đỏ, rồi mới viết code.
- Sửa lời chú đầu `dung\kiem.py` và một dòng trong `CLAUDE.md`.

## Đã viết gì (việc 1, tệp hoãn)

- `dung\phu.py`: lớp `Hoan`, `doc_hoan(tep)` (đọc và soát khuôn), `dong_tha(...)`; `bao_cao(goc, kiem_thu, lat, hoan=None)` tự đọc `dung/hoan.tsv` nằm cạnh `goc`; `BaoCao.hoan` (dòng hoãn có hiệu lực), `BaoCao.hoan_da_dung`; `in_bao_cao` thêm "N mục hoãn"; `in_hoan_cua_lat(bc)`.
- `dung\gac.py`: `TEP_DIEU_PHOI` thêm `dung/hoan.tsv`; `kiem_hoan(kho)` chạy trong `gac_ghi` (nên có ở cả tầng ghi và tầng lat); `nhan_cua_lat` chưa đòi thứ có dòng hoãn.
- `dung\kiem.py`: `lat <mã>` in danh sách mục hoãn của lát ngay dưới dòng bảng phủ.
- `CLAUDE.md`: hai chỗ, một dòng thêm (36 dòng).
- `kiem_thu\p01\gac\test_hoan.py`: 8 bài, nhãn T1.14 (7 bài) và T1.12 (1 bài). Bài viết trước; chạy trên code cũ: 8 đỏ; trên code mới: 8 xanh.

## Khuôn tệp hoãn

`dung\hoan.tsv`, UTF-8, cột cách nhau bằng TAB, dòng đầu là tiêu đề đúng sáu tên theo thứ tự:

| Cột | Ý nghĩa | Luật |
|---|---|---|
| `loai` | `lat`, `cau`, `nguyen_ly`, `tinh_nang`, `bai` | bắt buộc |
| `ma` | `2.12`, `220`, `C8.4`, `33.42`, `T2.9`, `K16.22` | bắt buộc, phải có trong bảng phủ hay `danh-sach-lat.md` |
| `lat` | lát mà việc hoãn áp vào | `loai=lat`: phải trùng `ma`. Loại khác: để trống là áp mọi lát; có ghi thì mã phải thuộc lát đó |
| `ly_do` | chữ ngắn | bắt buộc |
| `cau_cho_phep` | số câu trả lời của anh, được ghi vài số cách nhau bằng dấu phẩy | bắt buộc, mỗi số phải là một câu có thật trong `goc\phong-van.md` |
| `nang_cap` | bao giờ làm lại | bắt buộc |

Ba dòng mẫu (mã có thật trong kho hôm nay):

```
loai	ma	lat	ly_do	cau_cho_phep	nang_cap
lat	2.12	2.12	gác cả lát, thuần cách ly	262	khi nâng cấp an toàn sau bản dùng thử
cau	220	1.10	lát làm gọn, gác phần siết lệnh máy khi vắng	262, 268	khi có ngăn riêng (Phần 14)
tinh_nang	33.42	2.4	gác giới hạn shell ở mức kiểm có người	262	khi nâng cấp an toàn sau bản dùng thử
```

Mỗi dòng tha gì:
- `lat`: mọi bài nhanh, câu, mã Nguyên lý, mã LỚN, bài K của lát đó chưa đòi; lát sau chạy bình thường. Cách tính "đã tới" không đổi.
- `cau`, `nguyen_ly`: bài của lát đó chưa phải mang nhãn câu hay mã đó (bảng phủ), và dòng lát chưa đòi bài gắn nhãn (tầng lat).
- `tinh_nang`: chưa đòi bài mang nhãn `ma`, chưa đòi phép thử riêng, và tha luôn bài K của chính mã đó trong `bai-theo-ma.tsv`.
- `bai`: bài đó chưa phải có (T hay K), nên nhãn nó phải mang cũng chưa đòi ở bảng phủ. Câu và mã của dòng lát thì vẫn đòi ở tầng lat; muốn tha phải có dòng riêng.
- Không tha được: câu hay mã chưa có lát, chưa có bài trong bảng gốc; bài không có nhãn; nhãn hỏng; khuôn phiếu; vân tay; phạm vi.

Đỏ khi (tầng ghi, nên không ghi git được): sai tiêu đề, thiếu cột, `loai` lạ, thiếu `ly_do`, `cau_cho_phep`, `nang_cap`; câu không có thật; mã không có; mã không thuộc lát ghi ở cột `lat`; trùng dòng; dòng bị dòng khác trùm (đã hoãn cả lát mà còn dòng câu của lát đó; đã có dòng áp mọi lát mà còn dòng của một lát); hoãn thừa. Dòng sai khuôn không tha được gì.

Hoãn thừa: dòng không còn tha chỗ hở nào, kể cả khi xét bảng phủ tới lát cuối, vì thứ nó hoãn đã có bài mang nhãn. Lời báo: "hoãn thừa, gỡ dòng".

## Điều phối làm gì để hoãn

- Hoãn cả một lát GÁC: thêm một dòng `lat`. Phiếu của lát đó vẫn bị soát khuôn và câu trích khi "đã tới" (không nới).
- Hoãn một phần lát LÀM GỌN: chạy `uv run dung/kiem.py lat <mã>` sau khi phiên con làm phần tính năng; mỗi chỗ đỏ thuộc phần an toàn thành một dòng (`cau`, `nguyen_ly`, `tinh_nang` hay `bai`). Phiên con ghi các chỗ cần hoãn vào bàn giao, không tự thêm dòng.
- Ghi tệp bằng lần ghi chỉ gồm tệp điều phối (đi chung `phieu\`, `goc\` được). Đi chung code của lát: tầng ghi đỏ.
- Đọc lại: dòng kết quả bảng phủ có "N mục hoãn" (số dòng hoãn có hiệu lực tới lát đó); `kiem.py lat <mã>` in từng mục của lát: loại, mã, lý do, câu cho phép, bao giờ làm lại.
- Khi nâng cấp: viết bài mang nhãn, tầng ghi sẽ đỏ "hoãn thừa" cho tới khi gỡ dòng.

## Kết quả chạy (kho thật)

Lần ghi code và bài: `1f7e952`. Máy đang bận nhiều phiên nên thời gian dài hơn thường lệ.
- `uv run dung/kiem.py ghi`: "70 passed", "Tầng ghi: xanh trong 33.0 giây (trần 60).", "Tầng ghi: bài của bộ gác và của lát 1.2: 70 bài (kiem_thu/p01/gac, kiem_thu/p01/kho)."
- `lat 1.2`: "1685 passed, 2 skipped", "Tầng lat: xanh trong 73.6 giây (trần 600).", "Bảng phủ tới lát 1.2: 13 mục đã tới, 1203 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.2: xanh".
- `lat 1.6` (sau khi tệp này đã ghi git; trước đó đỏ đúng một chỗ vì tệp bàn giao chưa ghi nằm ngoài mục 7 của phiếu 1.6): "1685 passed, 2 skipped", "Bảng phủ tới lát 1.6: 44 mục đã tới, 1172 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.6: xanh (80.7 giây)".
- `lat 1.9`: "1685 passed, 2 skipped", "Bảng phủ tới lát 1.9: 85 mục đã tới, 1131 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.9: xanh (73.5 giây)".
- Lần ghi thứ hai qua móc: "Tầng ghi: xanh trong 27.0 giây (trần 60)."
- Trước khi áp, trong bản sao của kho: 8 bài tệp hoãn đỏ trên code cũ, xanh trên code mới. Thử tay với dữ liệu thật: hoãn lát 2.1 thì bảng phủ tới 2.2 từ 122 chỗ đỏ còn 84; dòng trỏ câu 999 và dòng hoãn thừa đều bị báo đỏ; ba dòng mẫu ở trên qua luật.

## Sửa sau khi điều phối mở lát 1.10

- Lỗi: phiếu kê thư mục bài CHƯA tồn tại (`kiem_thu\p01\khung\` của lát 1.10) thì `chon_bai_ghi` rơi về cả bộ, quá trần. Nay đường được kê mà chưa có chỉ bị bỏ qua: tầng ghi chạy gac, kho và những đường có thật. Chỉ chạy cả bộ khi không có `dang-lam.md`, phiếu không có thật, hay mục 7 không kê đường nào dưới `kiem_thu\`.
- Lần ghi đổi `dang-lam.md`: tầng ghi theo bản `dang-lam.md` trong thư mục làm việc, tức phiếu MỚI (giống bộ gác); phiếu thì đọc bản đã ghi git, phiếu chưa ghi thì đọc bản trong thư mục làm việc. Có bài cho cả hai (`test_tang_ghi.py`, nay 6 bài).
- Kết quả: `kiem.py ghi`: "72 passed", "Tầng ghi: xanh trong 28.6 giây (trần 60)."; `lat 1.2`: "1687 passed, 2 skipped", "Bảng phủ tới lát 1.2: 13 mục đã tới, 1203 mục chưa tới, 0 mục hoãn, 0 chỗ đỏ.", "Lát 1.2: xanh (88.0 giây)".

## Chỗ tự chọn

- "N mục hoãn" đếm DÒNG của tệp hoãn có hiệu lực tới lát đang xét (lát của dòng đã tới, hoặc dòng áp mọi lát), không đếm số chỗ đỏ được tha. Hoãn cả lát là một mục.
- Hoãn thừa xét theo "dòng còn tha được chỗ hở nào không", không theo "đã có một bài nào đó mang nhãn". Nên dòng `lat` của một lát làm dở vẫn hợp lệ cho tới khi lát đủ bài; muốn chặt hơn (lát đã có bài thì cấm hoãn cả lát) thì nói.
- `tinh_nang` tha luôn bài K của mã đó, để điều phối khỏi phải ghi hai dòng cho một mã.
- `ly_do` cũng bắt buộc (đề bài chỉ nêu hai cột kia).
- `cau_cho_phep` nhận vài số cách nhau bằng dấu phẩy.
- Dòng bị trùm tính là trùng.
- Tệp hoãn KHÔNG đưa vào bản vân tay duyệt (`van_tay_duyet.txt`): đã là tệp điều phối, và mỗi lần thêm dòng khỏi phải lập lại vân tay. Cần thì thêm vào `TEP_DUYET_RIENG` của `kiem.py`.
- Đọc tệp ở `phu.py` (tầng dưới), luật giữ ở `gac.py`: bảng phủ không phải gọi ngược lên bộ gác.

## Còn nghi

- Bộ gác chỉ soát được câu cho phép CÓ THẬT, không soát được câu đó có thật sự cho hoãn thứ ấy không. Người kiểm đọc cột `cau_cho_phep` và `ly_do`.
- Dòng đúng khuôn nhưng sai nghĩa (câu không có, mã không có) vẫn tha ở bảng phủ; cả lần chạy vẫn đỏ vì `kiem_hoan` đỏ ở tầng ghi và qua bài T1.10 ở tầng lat.
- Phiếu của lát hoãn mà sai khuôn (đang hiện "CHƯA TỚI, sẽ đỏ khi mở lát") vẫn đỏ khi dây chuyền đi qua lát đó. Đề bài không cho nới; điều phối sinh lại phiếu.

## Bước kế tiếp

Điều phối tạo `dung\hoan.tsv`, sửa dòng chú của móc pre-commit nếu muốn, rồi thêm dòng hoãn cho các lát GÁC và phần gác của lát LÀM GỌN.
