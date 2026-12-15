"""T1.18: tầng ghi code quá 60 giây, tầng cuối lát quá 10 phút: đỏ, chỉ ra năm bài chậm nhất."""

import subprocess
from pathlib import Path

from dung import kiem
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]

NHAN = dict(lat="1.1", ma=[], cau=[82, 199], nguyen_ly=[])


@bai("T1.18", **NHAN)
def test_tran_cua_hai_tang():
    assert kiem.TRAN_GIAY["ghi"] == 60
    assert kiem.TRAN_GIAY["lat"] == 600


@bai("T1.18", **NHAN)
def test_qua_tran_la_do_va_chi_nam_bai_cham_nhat():
    gio = {f"kiem_thu/test_x.py::test_{i}": float(i) for i in range(1, 12)}
    dat, cham = kiem.danh_gia_gio(gio, tong_giay=66.0, tran=60)
    assert dat is False
    assert [n for n, _ in cham] == [f"kiem_thu/test_x.py::test_{i}" for i in (11, 10, 9, 8, 7)]
    dat, cham = kiem.danh_gia_gio(gio, tong_giay=59.0, tran=60)
    assert dat is True
    assert len(cham) == 5
    dat, _ = kiem.danh_gia_gio({}, tong_giay=601.0, tran=kiem.TRAN_GIAY["lat"])
    assert dat is False


def _viet_bai(thu_muc: Path, noi_dung: str) -> Path:
    tep = thu_muc / "test_tam.py"
    tep.write_text(noi_dung, encoding="utf-8")
    return tep


@bai("T1.18", **NHAN)
def test_chay_that_do_gio_tung_bai_va_in_bai_cham(tmp_path):
    _viet_bai(
        tmp_path,
        "import time\n"
        "def test_nhanh():\n    pass\n"
        "def test_cham_mot():\n    time.sleep(0.4)\n"
        "def test_cham_hai():\n    time.sleep(0.6)\n",
    )
    kq = kiem.chay_pytest("ghi", duong_bai=tmp_path, tran=60)
    assert kq.dat is True
    assert "test_cham_hai" in kq.cham_nhat[0][0] and "test_cham_mot" in kq.cham_nhat[1][0]
    assert kiem.danh_gia_gio(kq.gio_bai, tong_giay=kq.tong_giay, tran=0.5)[0] is False
    assert "test_cham_hai" in kq.bao_cao and "test_cham_mot" in kq.bao_cao


@bai("T1.18", **NHAN)
def test_treo_qua_tran_bi_dung_va_chi_bai_dang_chay(tmp_path):
    _viet_bai(tmp_path, "import time\ndef test_treo():\n    time.sleep(30)\n")
    kq = kiem.chay_pytest("ghi", duong_bai=tmp_path, tran=2.5)
    assert kq.dat is False
    assert kq.tong_giay < 15
    assert "test_treo" in kq.bao_cao


@bai("T1.18", **NHAN)
def test_tang_ghi_bo_bai_cham_tang_lat_chay_ca(tmp_path):
    _viet_bai(
        tmp_path,
        "import pytest\n"
        "def test_thuong():\n    pass\n"
        "@pytest.mark.cham\ndef test_cham_hong():\n    assert False\n",
    )
    assert kiem.chay_pytest("ghi", duong_bai=tmp_path, tran=60).dat is True
    assert kiem.chay_pytest("lat", duong_bai=tmp_path, tran=60).dat is False


@bai("T1.18", **NHAN)
def test_moc_git_goi_tang_ghi():
    moc = KHO / "dung" / "moc_git" / "pre-commit"
    assert "kiem.py ghi" in moc.read_text(encoding="utf-8")
    duong = subprocess.run(
        ["git", "config", "--get", "core.hooksPath"],
        cwd=KHO, capture_output=True, text=True,
    ).stdout.strip()
    assert duong.replace("\\", "/") == "dung/moc_git"
