"""Tầng ghi chỉ chạy bài của bộ gác, của lệnh kiểm và của phiếu đang làm (phiên 1.2d); tầng lat vẫn chạy cả bộ."""

from pathlib import Path

from dung import kiem
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]
NHAN = dict(lat="1.1", ma=[], cau=[82, 199], nguyen_ly=[])

BAI_XANH = "def test_xanh():\n    pass\n"
BAI_DO = "def test_do():\n    assert False\n"
BAI_CHAM_DO = "import pytest\n\n\n@pytest.mark.cham\ndef test_cham_do():\n    assert False\n"


def _dung_bai(kho, muc_7: str) -> None:
    """Kho mẫu có bốn thư mục bài; điều phối ghi mục 7 của phiếu 1.2 và mở lát."""
    (kho.duong / "kiem_thu" / "p01" / "test_a.py").unlink()
    for thu_muc, noi_dung in (("gac", BAI_XANH), ("kho", BAI_XANH), ("a", BAI_XANH), ("b", BAI_DO)):
        kho.ghi(f"kiem_thu/p01/{thu_muc}/test_{thu_muc}.py", noi_dung)
    kho.ghi("kiem_thu/p01/a/test_cham.py", BAI_CHAM_DO)
    kho.thay(kho.phieu, "- `kiem_thu\\p01\\`", muc_7)
    kho.ghi("phieu/dang-lam.md", "Đang làm: `phieu-1-2-lat-hai.md`\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi mo lat")


@bai("T1.18", **NHAN)
def test_tang_ghi_chay_bai_cua_bo_gac_va_cua_phieu_dang_lam_khong_chay_thu_muc_khac(kho):
    _dung_bai(kho, "- `kiem_thu\\p01\\a\\`")
    chon, lat = kiem.chon_bai_ghi(kho.duong)
    assert chon == ["kiem_thu/p01/gac", "kiem_thu/p01/kho", "kiem_thu/p01/a"] and lat == "1.2"
    kq = kiem.chay_pytest("ghi", duong_bai=[kho.duong / t for t in chon], tran=60)
    assert kq.dat is True and len(kq.gio_bai) == 3  # gac, kho, a; bài đỏ của b không chạy; bài cham của a bị bỏ
    assert "bài của bộ gác và của lát 1.2: 3 bài" in kiem.dong_pham_vi_ghi(chon, lat, len(kq.gio_bai))
    assert "kiem_thu/p01/a" in kiem.dong_pham_vi_ghi(chon, lat, 3)
    assert kiem.chay_pytest("lat", duong_bai=kho.duong / "kiem_thu", tran=60).dat is False  # tầng lat chạy cả bộ: thấy b đỏ
    kho.thay(kho.phieu, "- `kiem_thu\\p01\\a\\`", "- `kiem_thu\\p01\\a\\`, `kiem_thu\\p01\\b\\`")
    assert kiem.chon_bai_ghi(kho.duong)[0] == chon  # phiên con sửa phiếu trong thư mục làm việc: không đổi được phần chạy


@bai("T1.18", **NHAN)
def test_tang_ghi_chay_ca_bo_khi_khong_co_dang_lam_hay_phieu_khong_ke_thu_muc_bai(kho):
    assert kiem.chon_bai_ghi(kho.duong) == ([], None)  # không có dang-lam.md
    assert "cả bộ: 7 bài" in kiem.dong_pham_vi_ghi([], None, 7)
    _dung_bai(kho, "- `loi\\c.py`")  # mục 7 không kê thư mục bài nào
    assert kiem.chon_bai_ghi(kho.duong) == ([], None)
    kho.ghi("phieu/dang-lam.md", "Chưa mở lát nào.\n")
    assert kiem.chon_bai_ghi(kho.duong) == ([], None)


@bai("T1.18", **NHAN)
def test_tang_ghi_nhan_tep_bai_le_bo_thu_muc_khong_co_va_khong_chay_trung(kho):
    _dung_bai(kho, "- `kiem_thu\\p01\\a\\test_a.py`, `kiem_thu\\p01\\khong_co\\`, `kiem_thu\\p01\\gac\\`, `kiem_thu\\p01\\a\\conftest.py`")
    assert kiem.chon_bai_ghi(kho.duong)[0] == ["kiem_thu/p01/gac", "kiem_thu/p01/kho", "kiem_thu/p01/a/test_a.py"]
    kho.thay(kho.phieu, "- `kiem_thu\\p01\\a\\test_a.py`", "- `kiem_thu\\p01\\`, `kiem_thu\\p01\\a\\test_a.py`")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi noi muc 7")
    assert kiem.chon_bai_ghi(kho.duong)[0] == ["kiem_thu/p01"]  # thư mục cha đã trùm gac, kho và tệp lẻ


@bai("T1.18", **NHAN)
def test_phieu_ke_thu_muc_bai_chua_co_thi_tang_ghi_van_chi_chay_bo_gac_khong_roi_ve_ca_bo(kho):
    _dung_bai(kho, "- `kiem_thu\\p01\\khung\\`, `kiem_thu\\p01\\khung\\test_moi.py`")  # lát mới, chưa viết bài nào
    assert kiem.chon_bai_ghi(kho.duong) == (["kiem_thu/p01/gac", "kiem_thu/p01/kho"], "1.2")
    kho.ghi("kiem_thu/p01/khung/test_moi.py", BAI_XANH)  # phiên con viết bài đầu tiên: vào phần chạy ngay
    assert kiem.chon_bai_ghi(kho.duong)[0] == ["kiem_thu/p01/gac", "kiem_thu/p01/kho", "kiem_thu/p01/khung"]


@bai("T1.18", **NHAN)
def test_dieu_phoi_doi_dang_lam_sang_phieu_khac_thi_tang_ghi_theo_phieu_moi(kho):
    _dung_bai(kho, "- `kiem_thu\\p01\\a\\`")
    moi = kho.doc(kho.phieu).replace("- `kiem_thu\\p01\\a\\`", "- `kiem_thu\\p01\\kho\\`, `kiem_thu\\p01\\c\\`, `kiem_thu\\p01\\gac\\test_gac.py`")
    kho.ghi("phieu/phieu-1-3-lat-ba.md", moi)  # phiếu mới chưa ghi git: đọc bản trong thư mục làm việc
    kho.ghi("phieu/dang-lam.md", "Đang làm: `phieu-1-3-lat-ba.md`\n")  # lần ghi chỉ gồm tệp điều phối, đổi phiếu đang làm
    chon, lat = kiem.chon_bai_ghi(kho.duong)
    assert chon == ["kiem_thu/p01/gac", "kiem_thu/p01/kho"] and lat == "1.3"  # theo phiếu MỚI; không chạy a của phiếu cũ
    kq = kiem.chay_pytest("ghi", duong_bai=[kho.duong / t for t in chon], tran=60)
    assert kq.dat is True and len(kq.gio_bai) == 2  # chạy được dưới trần, không đụng bài đỏ của b
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "Dieu phoi: mo lat 1.3")
    kho.ghi("kiem_thu/p01/c/test_c.py", BAI_XANH)
    assert kiem.chon_bai_ghi(kho.duong) == (["kiem_thu/p01/gac", "kiem_thu/p01/kho", "kiem_thu/p01/c"], "1.3")


@bai("T1.18", **NHAN)
def test_tang_ghi_cua_kho_that_luon_co_bai_cua_bo_gac_va_lenh_kiem():
    chon, lat = kiem.chon_bai_ghi(KHO)
    assert not chon or (lat and all(any(t == c or t.startswith(c + "/") for c in chon) for t in kiem.BAI_LUON_CHAY))
    assert "tầng lat" not in kiem.dong_pham_vi_ghi(chon, lat, 1) and kiem.TRAN_GIAY["ghi"] == 60
