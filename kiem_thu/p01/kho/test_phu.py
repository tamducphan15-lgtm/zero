"""T1.20: câu, mã C, F, P chưa có lát hay chưa có bài mang nhãn là đỏ; gỡ nhãn là đỏ ngay."""

import os
import re
from pathlib import Path

from dung import phu
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]

NHAN = dict(lat="1.1", ma=[], cau=[], nguyen_ly=["P10"])

DANH_SACH = """# Danh sách lát việc

## Bước 0. Thử sống

| Phiên | Tên | Câu của anh | Nguyên lý | Cần anh |
|---|---|---|---|---|
| 0.1 | Thử | 1 | P1 | Không |

## Phần 1. Nền

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 1.1 | Kho | 1 | P1 | không có | không có | T1.1 |  |
| 1.2 | Gác | 2 | P2 | 01.1 | không có | T1.2 |  |

## Phần 14. Ngăn riêng

| Lát | Tên | Câu của anh | Nguyên lý | Mã tính năng LỚN | Mã NHỎ | Bài nhanh | Giao diện |
|---|---|---|---|---|---|---|---|
| 14.1 | Ngăn | 3 | P3 | 30.28 | không có | T14.1 |  |
"""

CAU = [
    "Câu\tTên câu trả lời\tLoại\tLát việc\tBài kiểm",
    "1\tMột\tluật làm việc\t1.1\tT1.1",
    "2\tHai\tsản phẩm\t1.2\tT1.2",
    "3\tBa\tsản phẩm\t14.1\tT14.1",
]
NGUYEN_LY = [
    "Mã\tNói gì\tLát việc\tBài mang nhãn",
    "P1\tMột\t1.1\tT1.1",
    "P2\tHai\t1.2\tT1.2",
    "P3\tBa\t14.1\tT14.1",
]
TINH_NANG = [
    "Mã\tTính năng cũ\tKết luận\tPhần\tLát việc\tBỏ theo\tAnh bỏ\tLý do\tỞ Javis cũ",
    "01.1\tGõ tin\tSỬA\t1\t1.2\t\t\t\tđang chạy",
    "03.12\tJavis Core\tBỎ\tBỎ\t\t106\tcó\tThay bằng Zero\tđang chạy",
    "30.28\tNgăn\tVIẾT LẠI\t14\t14.1\t\t\t\tđang chạy",
]
BAI_THEO_MA = [
    "Mã bài\tMã LỚN\tLát việc\tTính năng\tĐúng hay sai",
    "K01.1\t01.1\t1.2\tGõ tin\tGửi tin thì hiện.",
]

BAI_1_1 = (
    "from dung.phu import bai\n"
    '@bai("T1.1", lat="1.1", ma=[], cau=[1], nguyen_ly=["P1"])\n'
    "def test_mot():\n    pass\n"
)


def _tao_kho(goc: Path, cau=CAU, nguyen_ly=NGUYEN_LY, bai_1_1=BAI_1_1) -> tuple[Path, Path]:
    g = goc / "goc"
    k = goc / "kiem_thu" / "p01"
    g.mkdir(parents=True)
    k.mkdir(parents=True)
    (g / "danh-sach-lat.md").write_text(DANH_SACH, encoding="utf-8")
    for ten, dong in [
        ("phu-cau-tra-loi.tsv", cau),
        ("phu-nguyen-ly.tsv", nguyen_ly),
        ("phu-tinh-nang.tsv", TINH_NANG),
        ("bai-theo-ma.tsv", BAI_THEO_MA),
    ]:
        (g / ten).write_text("\n".join(dong) + "\n", encoding="utf-8")
    (k / "test_mot.py").write_text(bai_1_1, encoding="utf-8")
    return g, goc / "kiem_thu"


@bai("T1.20", **NHAN)
def test_du_lat_du_bai_thi_sach_phan_sau_la_chua_toi(tmp_path):
    g, k = _tao_kho(tmp_path)
    bc = phu.bao_cao(g, k, lat="1.1")
    assert bc.do == []
    # câu 2, 3, P2, P3, mã 01.1, 30.28, K01.1 thuộc lát sau, kể cả Phần 14: chưa tới, không đỏ
    for ma in ("câu 2", "câu 3", "P2", "P3", "01.1", "30.28", "K01.1"):
        assert any(ma in d for d in bc.chua_toi), ma


@bai("T1.20", **NHAN)
def test_cau_hay_ma_chua_co_lat_la_do(tmp_path):
    cau = CAU[:1] + ["1\tMột\tluật làm việc\t\tT1.1"] + CAU[2:]
    nguyen_ly = NGUYEN_LY[:2] + ["P2\tHai\t9.9\tT1.2"] + NGUYEN_LY[3:]
    g, k = _tao_kho(tmp_path, cau=cau, nguyen_ly=nguyen_ly)
    do = phu.bao_cao(g, k, lat="1.1").do
    assert any("câu 1" in d and "chưa có lát" in d for d in do)
    assert any("P2" in d and "9.9" in d for d in do)


@bai("T1.20", **NHAN)
def test_go_nhan_nguyen_ly_hay_go_ca_nhan_la_do_ngay(tmp_path):
    g, k = _tao_kho(tmp_path)
    tep = k / "p01" / "test_mot.py"
    assert phu.bao_cao(g, k, lat="1.1").do == []
    tep.write_text(BAI_1_1.replace('nguyen_ly=["P1"]', "nguyen_ly=[]"), encoding="utf-8")
    do = phu.bao_cao(g, k, lat="1.1").do
    assert any("P1" in d and "T1.1" in d for d in do)
    tep.write_text("def test_mot():\n    pass\n", encoding="utf-8")
    do = phu.bao_cao(g, k, lat="1.1").do
    assert any("chưa có nhãn" in d and "test_mot" in d for d in do)
    assert any("T1.1" in d and "chưa có" in d for d in do)


@bai("T1.20", **NHAN)
def test_toi_lat_sau_thi_ma_va_bai_theo_ma_phai_co_bai(tmp_path):
    g, k = _tao_kho(tmp_path)
    do = phu.bao_cao(g, k, lat="1.2").do
    assert any("T1.2" in d for d in do)
    assert any("01.1" in d for d in do)
    assert any("K01.1" in d for d in do)


@bai("T1.20", **NHAN)
def test_bang_phu_that_du_moi_cau_cua_phong_van_va_khong_do():
    g, k = KHO / "goc", KHO / "kiem_thu"
    # câu cuối là câu có số lớn nhất trong phong-van.md; bảng phủ phải có đủ từ 1 tới đó, mỗi câu một dòng
    van = (g / "phong-van.md").read_bytes().decode("utf-8")
    cuoi = max(int(x) for x in re.findall(r"^(\d+)\. ", van, re.M))
    so = [int(d["Câu"]) for d in phu.doc_bang(g / "phu-cau-tra-loi.tsv")]
    assert sorted(set(range(1, cuoi + 1)) - set(so)) == [], "bảng phủ thiếu câu"
    assert sorted({x for x in so if so.count(x) > 1}) == [], "bảng phủ trùng câu"
    assert sorted(so) == list(range(1, cuoi + 1)), "bảng phủ có câu không có trong phong-van.md"
    lat = phu.lat_hien_tai(g, k, os.environ.get("ZERO_LAT"))
    bc = phu.bao_cao(g, k, lat=lat)
    assert bc.do == [], "\n".join(bc.do)
