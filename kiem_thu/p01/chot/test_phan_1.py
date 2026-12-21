"""Lát 1.15, bước 4 (câu 90): `PHAN-1.md` ở gốc kho chép gọn mọi bàn giao của Phần 1 thành một trang cho phiên đọc
đối chiếu. Bài giữ cho trang đó không trôi khỏi kho: đủ lát, đủ mục, đủ mọi dòng hoãn, lệnh thử có thật."""

import re
from pathlib import Path

from dung import phu
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]
TRANG = KHO / "PHAN-1.md"
MUC = ("Zero có gì sau Phần 1", "Thử thế nào", "Danh sách hoãn", "Chỗ hở còn lại",
       "Chỗ tự chọn người dùng thấy", "Soát tính năng NHỎ")


@bai("T1.38", lat="1.15", ma=[], cau=[90], nguyen_ly=["C7.6"])
def test_trang_phan_1_du_lat_du_muc_du_dong_hoan_va_neu_cho_ho_truoc():
    chu = TRANG.read_text(encoding="utf-8")
    assert "\u2014" not in chu and "\u2013" not in chu
    tieu_de = re.findall(r"^## (.+)$", chu, re.M)
    for muc in MUC:
        assert any(t.startswith(muc) for t in tieu_de), f"thiếu mục: {muc}"
    # chỗ chưa làm, chỗ hở và danh sách hoãn được nêu ngay đầu trang, không vùi ở cuối
    dau = chu.split("\n## ")[0]
    assert "chưa" in dau.lower() and "hoãn" in dau.lower() and "chỗ hở" in dau.lower()
    # đủ mười lăm lát của Phần 1
    for so in range(1, 16):
        assert re.search(rf"(?<![\d.])1\.{so}(?!\d)", chu), f"thiếu lát 1.{so}"
    # mọi dòng hoãn của Phần 1 trong dung\hoan.tsv đều có mặt trong mục Danh sách hoãn, đúng loại, mã, lát
    hoan, loi = phu.doc_hoan(KHO / phu.TEP_HOAN)
    assert loi == [] and hoan
    muc_hoan = chu.split("\n## Danh sách hoãn")[1].split("\n## ")[0]
    hang = {tuple(o.strip() for o in d.strip().strip("|").split("|")[:3]) for d in muc_hoan.splitlines() if d.startswith("|")}
    thieu = [(h.loai, h.ma, h.lat) for h in hoan if h.lat.startswith("1.") and (h.loai, h.ma, h.lat) not in hang]
    assert thieu == [], f"dòng hoãn chưa chép vào PHAN-1.md: {thieu}"
    # lệnh thử nêu trong trang phải là lệnh có thật của kho
    lenh = set(re.findall(r"uv run (dung[/\x5c]\w+\.py|kiem_thu[/\x5c]bang[/\x5c]\w+\.py)", chu))
    assert {"dung\\chay.py", "dung\\kiem.py"} <= {x.replace("/", "\\") for x in lenh}
    assert all((KHO / x.replace("\\", "/")).is_file() for x in lenh)
    # soát NHỎ: đủ năm nhóm, mỗi mã NHỎ của năm nhóm trong bảng phủ có một dòng
    muc_nho = chu.split("\n## Soát tính năng NHỎ")[1]
    ma_nho = [d["Mã"].strip() for d in phu.doc_bang(KHO / "goc" / "phu-tinh-nang-nho.tsv")
              if d["Mã"].strip().split(".")[0] in ("12", "30", "32", "33", "35")]
    co = set(re.findall(r"^\| *(\d{2}\.\d+) *\|", muc_nho, re.M))
    assert ma_nho and sorted(set(ma_nho) - co) == [], "mã NHỎ chưa có dòng trong PHAN-1.md"
