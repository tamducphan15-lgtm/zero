"""Kho mẫu nhỏ cho bài của bộ gác: có goc\\, phiếu 1.2 đúng khuôn, bài có nhãn, và là một kho git."""

import hashlib
import os
import subprocess
from pathlib import Path

import pytest

PHONG_VAN = """# Phỏng vấn

1. **Câu một** (lời anh): "alpha — beta"
2. **[Đã sửa hoặc làm rõ ở câu 3] Câu hai** (lời anh): "cũ"
    Chốt: dòng hai của câu hai.
3. **Câu ba**: mới, sửa câu 2.
4. **Câu bốn**: không dùng ở lát hai.
"""

NGUYEN_LY = """# Nguyên lý
## P3. Trạng thái nằm ngoài model
Phát biểu. Ghi ra ngoài.
- Hệ quả một.
## P4. Khác
Phát biểu khác.
### F15. Sai số tích lũy
Hiện tượng: sai dần sau 20–50 bước.
### F17. Đi tắt
Hiện tượng: đi tắt.
## C11. Đánh giá
Chặn lỗi: F9.
### Các quyết định thiết kế
1. Bộ đánh giá trước.
2. Đo độ ổn định.
### Checklist C11
"""

DANH_SACH = """# Danh sách lát

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 1.1 | Lát một | 1 | P3 | không có | không có | T1.1 |  |
| 1.2 | Lát hai | 1, 2, 3 | F15, C11.1 | 01.1, 01.5 | 01.2 | T1.2 |  |
| 1.3 | Lát ba | 4 | F17 | không có | không có | T1.3 |  |
"""

BANG = {
    "phu-tinh-nang.tsv": "Mã\tTính năng cũ\tKết luận khi rà code\tPhần (1 tới 13, hoặc BỎ)\tLát việc\n"
    "01.1\tGõ và gửi tin\tSỬA\t1\t1.2\n01.5\tNút Dừng\tSỬA\t1\t1.2\n",
    "phu-tinh-nang-nho.tsv": "Mã\tTính năng nhỏ\tĐi theo mã LỚN\tPhần (1 tới 13, hoặc BỎ)\tLát việc\tKết cục\n"
    "01.2\tÔ soạn tự giãn theo chữ\t01.1\t1\t1.2\tvào lát\n",
    "phu-cau-tra-loi.tsv": "Câu\tTên câu trả lời\tLoại\tLát việc\tBài kiểm\n"
    "1\tMột\tluật\t1.1, 1.2\tT1.1\n2\tHai\tluật\t1.2\tT1.2\n3\tBa\tluật\t1.2\tT1.2\n4\tBốn\tluật\t1.3\tT1.3\n",
    "phu-nguyen-ly.tsv": "Mã\tNói gì\tLát việc\tBài mang nhãn\n"
    "P3\ta\t1.1\tT1.1\nF15\tb\t1.2\tT1.2\nC11.1\tc\t1.2\tT1.2\nF17\td\t1.3\tT1.3\n",
    "bai-theo-ma.tsv": "Mã bài\tMã LỚN\tLát việc\tTính năng\tĐúng hay sai\nK01.5\t01.5\t1.2\tNút Dừng\tBấm là dừng.\n",
}

DANH_MUC = """Nhóm trò chuyện.

| Mã | Cỡ | Tính năng | Nó làm gì | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 01.1 | LỚN | Gõ và gửi tin | Gõ rồi gửi. | đang bật | a.py:1 |
| 01.2 | NHỎ | Ô soạn tự giãn theo chữ | Giãn. | đang bật | a.py:3 |
| 01.5 | LỚN | Nút Dừng | Bấm là dừng \u2014 ngay. | đang bật | a.py:2 |
| 01.7 | NHỎ | Không thuộc lát nào | Thừa. | đang bật | a.py:4 |
"""

BAI = '''from dung.phu import bai


@bai("T1.1", lat="1.1", ma=[], cau=[1], nguyen_ly=["P3"])
def test_mot():
    pass


@bai("T1.2", lat="1.2", ma=["01.1", "01.2"], cau=[1, 2, 3], nguyen_ly=["F15", "C11.1"])
def test_hai():
    pass


@bai("K01.5", lat="1.2", ma=["01.5"], cau=[], nguyen_ly=[])
def test_k():
    pass
'''

PHIEU = """# Phiếu việc 1.2: Lát hai

Phần 1, lát 2 trên 3. Tới 60% thì ghi mục 11 rồi dừng. Đọc `goc\\nguyen-ly-ban-goc.md` trước.

## 1. Mục tiêu

Làm lát hai.

## 2. Kết quả phải có

- Một tệp.

## 3. Làm cụ thể

1. Viết `loi\\a.py`.

## 4. Câu trả lời của anh áp dụng

> 1. **Câu một** (lời anh): "alpha - beta"

> 2. **[Đã sửa hoặc làm rõ ở câu 3] Câu hai** (lời anh): "cũ"
>     Chốt: dòng hai của câu hai.

> 3. **Câu ba**: mới, sửa câu 2.

## 5. Đoạn Nguyên lý áp dụng

**F15**

> ### F15. Sai số tích lũy
> Hiện tượng: sai dần sau 20-50 bước.

**C11.1**

> 1. Bộ đánh giá trước.

## 6. Mã tính năng

| Mã | Cỡ | Tính năng | Nó làm gì | Trạng thái | Nơi trong code |
|---|---|---|---|---|---|
| 01.1 | LỚN | Gõ và gửi tin | Gõ rồi gửi. | đang bật | a.py:1 |
| 01.5 | LỚN | Nút Dừng | Bấm là dừng - ngay. | đang bật | a.py:2 |
| 01.2 | NHỎ | Ô soạn tự giãn theo chữ | Giãn. | đang bật | a.py:3 |

## 7. Tệp được đụng, tệp được đọc

**Được đụng**
- `loi\\a.py`, `loi\\b.py`
- `kiem_thu\\p01\\`

**Được đọc**
- `goc\\phong-van.md`

## 8. Bài kiểm phải xanh

- T1.2: chạy được.

## 9. Không làm trong lát này

- Không đụng `goc\\`.

## 10. Bàn giao của lát trước

Chưa có.

## 11. Bàn giao của lát này

- Đã làm, kèm tệp:
"""


class KhoMau:
    def __init__(self, duong: Path):
        self.duong = duong
        self.goc = duong / "goc"
        self.phieu = duong / "phieu" / "phieu-1-2-lat-hai.md"
        self.bai = duong / "kiem_thu" / "p01" / "test_a.py"

    def ghi(self, tep: str, noi_dung: str) -> Path:
        p = self.duong / tep
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(noi_dung.encode("utf-8"))
        return p

    def doc(self, tep) -> str:
        return (self.duong / tep).read_bytes().decode("utf-8")

    def thay(self, tep, cu: str, moi: str) -> None:
        van = self.doc(tep)
        assert cu in van, f"không thấy {cu!r} trong {tep}"
        self.ghi(str(tep), van.replace(cu, moi, 1))

    def git(self, *lenh: str) -> str:
        return subprocess.run(["git", "-C", str(self.duong), *lenh], check=True, capture_output=True,
                              text=True, encoding="utf-8").stdout

    def ghi_van_tay(self) -> None:
        dong = []
        for p in sorted(self.goc.rglob("*")):
            if p.is_file() and p.name != "van-tay.txt":
                dong.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()} *./{p.relative_to(self.goc).as_posix()}\n")
        self.ghi("goc/van-tay.txt", "".join(dong))


@pytest.fixture
def kho(tmp_path, monkeypatch):
    for bien in [b for b in os.environ if b.startswith("GIT_")] + ["ZERO_LAT"]:
        monkeypatch.delenv(bien, raising=False)  # móc pre-commit đặt GIT_INDEX_FILE của kho thật
    k = KhoMau(tmp_path / "kho")
    k.ghi("goc/phong-van.md", PHONG_VAN)
    k.ghi("goc/nguyen-ly-ban-goc.md", NGUYEN_LY)
    k.ghi("goc/danh-sach-lat.md", DANH_SACH)
    for ten, noi_dung in BANG.items():
        k.ghi(f"goc/{ten}", noi_dung)
    k.ghi("goc/tinh-nang/01-tro-chuyen.md", DANH_MUC)
    k.ghi_van_tay()
    k.ghi("phieu/phieu-1-2-lat-hai.md", PHIEU)
    k.ghi("kiem_thu/p01/test_a.py", BAI)
    k.ghi("loi/a.py", "A = 1\n")
    k.git("init", "-q")
    k.git("config", "user.email", "thu@zero.invalid")
    k.git("config", "user.name", "Thu")
    k.git("config", "core.autocrlf", "false")
    k.git("add", "-A")
    k.git("commit", "-q", "-m", "mo kho mau")
    return k
