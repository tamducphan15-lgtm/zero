"""Đăng nhập, bộ não riêng, khoá mã hoá, sao lưu."""
import sqlite3

import pytest

from zero import khoa, kho, nguoi
from zero.loi import Loi


@pytest.fixture(autouse=True)
def goc(tmp_path, monkeypatch):
    monkeypatch.setattr(nguoi, "CHO_KHI_SAI", 0)
    monkeypatch.setattr(kho, "goc", kho.goc)
    return kho.dat_goc(tmp_path)


def test_nguoi_dau_tien_la_chu_va_chi_mot_nguoi_lam_duoc():
    chu = nguoi.tao("Tâm", "mat khau", "Việc nhà", la_chu=True)
    assert nguoi.dang_nhap("tâm", "mat khau")["ma"] == chu["ma"]
    assert [b["ten"] for b in nguoi.bo_nao_cua(chu["ma"])] == ["Việc nhà"]
    with pytest.raises(Loi, match="đã có Chủ"):
        nguoi.tao("Lạ", "mat khau", "", la_chu=True)


def test_phien_dung_duoc_toi_khi_dang_xuat():
    n = nguoi.tao("Tâm", "mat khau", "", la_chu=True)
    chia = nguoi.mo_phien(n["ma"])
    assert nguoi.theo_phien(chia)["ten"] == "Tâm"
    nguoi.dong_phien(chia)
    assert nguoi.theo_phien(chia) is None


def test_moi_nguoi_mot_bo_nao_va_xoa_nguoi_van_con_du_lieu():
    nguoi.tao("Tâm", "mat khau", "", la_chu=True)
    nhi = nguoi.tao("Nhi", "mat khau", "Cửa hàng", la_chu=False)
    bo = nguoi.bo_nao_cua(nhi["ma"])
    kho.them(bo[0]["ma"], "hoi_thoai", ma="h1", nguoi=nhi["ma"], luc=kho.bay_gio())
    assert len(bo) == 1
    nguoi.xoa(nhi["ma"])
    with pytest.raises(Loi):
        nguoi.dang_nhap("Nhi", "mat khau")
    assert kho.doc(bo[0]["ma"], "SELECT ma FROM hoi_thoai") == [{"ma": "h1"}]


def test_khoa_cat_xuong_dia_khong_doc_duoc_va_che_dung_cho():
    ban = khoa.ma_hoa({"KEY": "sk-that-123"})
    assert b"sk-that-123" not in ban and khoa.giai(ban) == {"KEY": "sk-that-123"}
    assert khoa.che({"a": ["dùng sk-that-123 nhé", 5]}, ["sk-that-123"]) == {"a": ["dùng ••• nhé", 5]}


def test_sao_luu_mo_lai_duoc_va_moi_ngay_mot_ban(goc):
    n = nguoi.tao("Tâm", "mat khau", "", la_chu=True)
    bo = nguoi.bo_nao_cua(n["ma"])[0]["ma"]
    kho.them(bo, "hoi_thoai", ma="h1", nguoi=n["ma"], luc=kho.bay_gio())
    khoa.ma_hoa({})
    (goc / "sao_luu" / "2020-01-01").mkdir(parents=True)
    ban = kho.sao_luu()
    con = sqlite3.connect(ban / "bo_nao" / bo / "so.db")
    assert con.execute("SELECT ma FROM hoi_thoai").fetchall() == [("h1",)]
    con.close()
    assert (ban / "khoa.bin").exists() and not (goc / "sao_luu" / "2020-01-01").exists()
    assert kho.sao_luu() is None


def test_tim_khong_can_go_dau():
    assert kho.bo_dau("Đơn hàng Phở BÒ") == "don hang pho bo"
