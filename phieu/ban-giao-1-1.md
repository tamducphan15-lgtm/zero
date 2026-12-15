---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Bàn giao lát 1.1: Kho code, lệnh chạy bài hai tầng, bảng phủ

Lát chưa xong trọn: tầng ghi xanh, 21 bài nhanh xanh, nhưng `kiem.py lat 1.1` còn đỏ đúng một chỗ: chưa có bản vân tay điều phối duyệt. Chỗ này điều phối phải quyết (mục "Còn nghi ngờ", điều 1).

## Đã làm, kèm tệp
- `pyproject.toml`, `uv.lock`: Python 3.12.10 của máy, `.venv` trong `D:\Zero`, bộ đệm của uv ở `D:\Zero\.uv-cache`. Không cài gì ra ngoài kho. Đã ghim mọi thư viện của `goc-ky-thuat.md` mục 1. Thư viện chưa có số bản trong gốc nay khoá ở: python-docx 1.2.0, python-pptx 1.0.2, playwright 1.66.0 (chưa tải trình duyệt), uiautomation 2.0.29 (chỉ trên Windows), pytest 9.2.0.
- `.gitignore`: thêm `.uv-cache/`, `.tam_kiem/`.
- `dung\kiem.py`: ba tầng `ghi` (trừ `cham`, trần 60 giây), `lat <mã>` (cả `cham`, cộng bộ gác, trần 10 phút), `linux` (chưa ở Linux thì in "chưa có Linux" và đỏ). Đo giờ từng bài bằng plugin pytest ghi từng dòng. Quá trần thì dừng tiến trình, đỏ, in năm bài chậm nhất, kể cả bài đang chạy dở. Có thêm hàm kiểm khuôn ca bài nặng, bảng đổi tên công cụ, vân tay. Lệnh `kiem.py van-tay` chỉ in vân tay, không ghi tệp nào.
- `dung\phu.py`: nhãn `bai(ma_bai, lat=, ma=, cau=, nguyen_ly=)` và bảng phủ. Nhãn được đọc bằng cây cú pháp, không chạy code bài. Lệnh: `uv run dung\phu.py [--lat 1.1]`.
- `dung\moc_git\pre-commit`: gọi `uv run --locked dung/kiem.py ghi`. Đã đặt `git config core.hooksPath dung/moc_git`.
- `kiem_thu\conftest.py`: bài nào thiếu nhãn `@bai` thì pytest dừng ngay ở bước gom bài.
- `kiem_thu\p01\kho\`: `test_kiem.py` (T1.18), `test_bo_bai.py` (T1.19), `test_phu.py` (T1.20), `test_van_tay.py` (T1.35).

## Bài xanh, bài đỏ, lệnh chạy lại
- Viết bài trước. Lần chạy đầu đỏ cả bốn tệp vì chưa có `dung.kiem`, `dung.phu` (ImportError).
- `uv run dung\kiem.py ghi`: 21 bài xanh trong khoảng 6,4 giây (trần 60).
- `uv run dung\kiem.py lat 1.1`: 21 bài xanh; bảng phủ tới lát 1.1 có 10 mục đã tới, 1155 mục chưa tới, 0 chỗ đỏ; bộ bài cửa A đúng khuôn, 367 ca. **Đỏ**: "chưa có bản vân tay điều phối duyệt (dung/van_tay_duyet.txt)".
- Đã phá thử trên kho thật rồi trả lại như cũ. Gỡ `P10` khỏi nhãn T1.20 thì tầng ghi đỏ. Gỡ hẳn `@bai` khỏi một bài T1.35 thì tầng ghi đỏ ngay ở bước gom bài.
- Bảng phủ đọc đủ câu 1 tới 223 của `goc\phu-cau-tra-loi.tsv`; bài T1.20 kiểm đúng điều đó.

## Chưa làm
- Bản vân tay duyệt `dung\van_tay_duyet.txt`: phiên viết code không được tự ghi.
- Tầng `linux` chưa tự gọi WSL2 hay Docker: chỉ chạy khi lệnh được gõ bên trong Linux. Phiếu cho phép điều này ở lát này.
- `dung\doi_ten_cong_cu.json` và `dung\hang_da_duyet.json` chưa có (lát 1.3 và lát có `CHU_DEM` lập). Bộ gác đã sẵn: có tệp thì kiểm một đổi một và so vân tay.
- Không đọc được `phieu\bao-cao-0-2.md`: tệp không có, vì phiếu 0.2 đã dời về đầu Phần 14 (câu 219).

## Còn nghi ngờ, hợp đồng muốn đổi
1. **Bản vân tay điều phối duyệt chưa có chỗ**. Phiếu ghi "bản điều phối đã ghi" nhưng không nói tệp nào. Em đặt đường dẫn `dung\van_tay_duyet.txt`, cùng khuôn với `goc\van-tay.txt` (`<sha256> *./<đường dẫn>`). Tệp này phủ mọi tệp trong `bo_bai\` cùng hai tệp `dung\doi_ten_cong_cu.json`, `dung\hang_da_duyet.json` khi chúng có. Thiếu tệp này thì bộ gác đỏ, không coi là chưa tới. Điều phối cần quyết hai điều: đường dẫn, và có ghi tệp đó không. Muốn ghi thì soát bằng `uv run dung\kiem.py van-tay`, thấy đúng thì tự ghi vào tệp. Ghi xong là `lat 1.1` xanh. Muốn đổi đường dẫn thì chỉ sửa hằng `BAN_DUYET` ở `dung\kiem.py`.
2. **Khuôn bảng đổi tên** em tự giả định là một đối tượng JSON phẳng, dạng `{"tên giả": "tên thật"}`, khoá là đúng 71 tên trong `cong_cu` của `ung_dung_gia.json`. Lát 1.3 cần theo đúng khuôn này, hoặc điều phối đổi hợp đồng.
3. **Cách hiểu "chưa tới"**: em xét theo từng lát, theo thứ tự trong `danh-sach-lat.md`, không xét theo cả phần. Nếu xét theo cả phần thì ở lát 1.1 mọi mã của Phần 1 đều đỏ. Một mục được coi là đã tới khi lát sớm nhất của nó không nằm sau lát hiện tại. Khi đã tới, mỗi bài nhanh ghi cho mục đó phải có và mang nhãn của nó, nếu bài thuộc lát đã tới. Bài nặng A, B không xét. Hệ quả: câu 90, 105, 196, 219 đã tới ở lát 1.1 mà chưa có bài nào bị đòi, vì bài của chúng thuộc lát sau. Riêng câu 105 chỉ có bài nặng B2, nên bảng phủ không bao giờ đòi bài nhanh cho câu này.
4. Lát của Bước 0 không được tính vào thứ tự lát của phần code. Hiện không bảng nào trỏ tới lát 0.x. Phần 14 nằm cuối thứ tự nên là chưa tới, đúng câu 219.
5. **Lát hiện tại** ở tầng ghi được suy từ nhãn lát lớn nhất mà một bài đang mang. `ZERO_LAT` chỉ nâng được lát lên, không hạ được.
6. `core.hooksPath` là cấu hình git tại máy, không đi theo kho. Chép kho sang chỗ khác thì phải đặt lại. Bài T1.18 có kiểm điều này.
7. Gõ thẳng `uv run pytest` vẫn chạy được, nhưng chậm khoảng 7 giây mỗi lần chạy lồng: pytest dò cả thư mục Temp của Windows. `kiem.py` đã đặt thư mục tạm trong kho (`.tam_kiem`) để tránh chỗ chậm này.
8. Cỡ lát: code mới khoảng 655 dòng, nhỉnh hơn mức 600 dòng của kế hoạch mục 4, tính cả chú thích. Bài kiểm khoảng 400 dòng.

## Bước kế tiếp
- Điều phối quyết điều 1 và điều 2. Sau đó chạy lại `uv run dung\kiem.py lat 1.1`. Xanh thì ghi lát 1.1 vào sổ tiến độ.
- Lát 1.2, bộ gác chống lệch: dùng lại `dung\kiem.py gac()` và `dung\phu.py`; so vân tay `goc\` với `goc\van-tay.txt` ở tầng ghi.

## Số lần gọi công cụ và mức đầy lúc dừng
Khoảng 30 lần gọi công cụ. Mức đầy ước khoảng 45%, chưa tới mốc 60%.
