"""Bản công khai: người lạ tải về không thấy dữ liệu, tên hay đường dẫn máy của ai."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "dung"))
import phat_hanh


def test_ban_cong_khai_khong_con_dau_rieng_cua_ai():
    ds = phat_hanh.tep_cong_khai()
    assert {"README.md", "LICENSE", "cai.ps1", "cai.sh", "zero.sh", "Zero.cmd"} <= set(ds)
    assert not [d for d in ds if d.startswith((".audit", ".claude", ".githooks", "bai/", "dung/", "tai-lieu/")) or d in ("CLAUDE.md", "PRODUCT.md")]
    assert phat_hanh.soi(ds) == []


def test_con_dau_rieng_thi_chi_ra_dung_cho(tmp_path):
    (tmp_path / "a.py").write_text('thu = "lan.nguyen@congty.vn"\ngoc = r"D:\\DuLieuNha"\nkhoa = "123456789:' + "A" * 35 + '"\nsach = 1\n', "utf-8")
    ra = phat_hanh.soi(["a.py"], tmp_path)
    assert [d.split(":")[1] for d in ra] == ["1", "2", "3"]
