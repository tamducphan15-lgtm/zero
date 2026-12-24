"""Cập nhật: bản mới phải qua bài kiểm mới được chuyển, chuyển rồi mà không mở được thì mã và dữ liệu về như cũ. Thử trên hai kho mẫu."""
import json
import subprocess
import sys

import pytest

from zero import kho, kho_git, nguoi
from zero.loi import Loi
from zero.mang import cap_nhat


@pytest.fixture
def hai_kho(tmp_path, monkeypatch):
    """`xa` là nơi viết code, `may` là bản đang chạy."""
    cu = kho.goc
    kho.dat_goc(tmp_path / "du-lieu")
    nguoi.tao("Tâm", "mat khau", "", la_chu=True)
    xa, may = tmp_path / "xa", tmp_path / "may"
    xa.mkdir()
    kho_git.git(xa, "init", "-q", "-b", "main")
    kho_git.git(xa, "config", "user.name", "Thử")
    kho_git.git(xa, "config", "user.email", "thu@example.com")

    def viet(ten: str, kiem: str = "") -> None:
        (xa / "ban.txt").write_text(ten, "utf-8")
        (xa / "kiem.py").write_text(kiem or "import sys", "utf-8")
        kho_git.luu_ban(xa, ten)
    viet("bản 1")
    kho_git.git(tmp_path, "clone", "-q", str(xa), str(may))
    monkeypatch.setenv("ZERO_KIEM_BAN", json.dumps([[sys._base_executable, "kiem.py"], [sys._base_executable, "kiem.py"]]))
    yield viet, may
    kho.dat_goc(cu)


def ban(may) -> str:
    return (may / "ban.txt").read_text("utf-8")


def test_kiem_dat_roi_chuyen_va_mo_duoc_thi_bo_duong_ve(hai_kho):
    viet, may = hai_kho
    assert cap_nhat.tinh_hinh(may)["den"] == ""
    viet("bản 2")
    t = cap_nhat.tinh_hinh(may)
    assert t["moi"] == ["bản 2"] and not t["ly_do"]
    cap_nhat.kiem(t["den"], may)
    assert ban(may) == "bản 1" and "cap-nhat" not in kho_git.git(may, "worktree", "list")
    cap_nhat.chuyen(t["den"], may)
    assert ban(may) == "bản 2" and (may / "ve-ban-cu.cmd").exists() and cap_nhat.luc_mo(may) == "moi"


def test_ban_moi_truot_bai_kiem_thi_giu_ban_dang_chay(hai_kho):
    viet, may = hai_kho
    viet("bản hỏng", "raise SystemExit('bài thuế trượt')")
    with pytest.raises(Loi) as e:
        cap_nhat.kiem(cap_nhat.tinh_hinh(may)["den"], may)
    assert "bài thuế trượt" in e.value.loi and ban(may) == "bản 1" and not (may / "ve-ban-cu.cmd").exists()


def test_ban_moi_khong_mo_duoc_thi_ma_va_so_ve_nhu_cu(hai_kho):
    viet, may = hai_kho
    kho.ghi("", "UPDATE nguoi SET ten='Tâm cũ'")
    viet("bản 2")
    cap_nhat.chuyen(cap_nhat.tinh_hinh(may)["den"], may)
    kho.ghi("", "UPDATE nguoi SET ten='bản mới đã đổi'")
    kho.dong()
    subprocess.run(["cmd", "/c", str(may / "ve-ban-cu.cmd")], env=kho_git.bien_sach(), check=True, creationflags=subprocess.CREATE_NO_WINDOW)  # việc Zero.cmd làm khi Zero tắt vì lỗi
    assert ban(may) == "bản 1"
    assert cap_nhat.luc_mo(may) == "ve_cu" and not (may / "ve-ban-cu.cmd").exists() and kho.mot("", "SELECT ten FROM nguoi")["ten"] == "Tâm cũ"
    assert cap_nhat.luc_mo(may) == ""


def test_co_thay_doi_rieng_hay_dang_sua_do_thi_khong_chuyen(hai_kho):
    viet, may = hai_kho
    viet("bản 2")
    (may / "ban.txt").write_text("sửa dở", "utf-8")
    t = cap_nhat.tinh_hinh(may)
    assert "đang sửa dở" in t["ly_do"]
    with pytest.raises(Loi):
        cap_nhat.chuyen(t["den"], may)
    assert ban(may) == "sửa dở"
    kho_git.git(may, "-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-qam", "riêng")
    assert "thay đổi riêng" in cap_nhat.tinh_hinh(may)["ly_do"]
