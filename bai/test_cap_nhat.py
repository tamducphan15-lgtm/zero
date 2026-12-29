"""Cập nhật: bản mới phải qua bài kiểm mới được chuyển, chuyển rồi mà không mở được thì mã và dữ liệu về như cũ. Bài kiểm đã qua lúc ghi thì không chạy lại. Thử trên kho mẫu."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import expect

from test_trang import p, trinh_duyet  # noqa: F401
from zero import kho, kho_git, khoi_dong, luot, nguoi
from zero.loi import Loi
from zero.mang import cap_nhat


MO = "import sys, pathlib; pathlib.Path({chay!r}).open('a').write('mo ' + sys.prefix + chr(10))"


@pytest.fixture
def kho_mau(tmp_path, monkeypatch):
    """`xa` là nơi viết code, `may` là bản đang chạy: hai cây làm việc của một kho như trên máy thật. `viet` ghi một bản mới, `da_chay` kể bản mới đã bị đem chạy những gì."""
    xa, may, chay = tmp_path / "xa", tmp_path / "may", tmp_path / "chay.txt"
    (xa / "zero").mkdir(parents=True)
    kho_git.git(xa, "init", "-q", "-b", "main")
    kho_git.git(xa, "config", "user.name", "Thử")
    kho_git.git(xa, "config", "user.email", "thu@example.com")
    (xa / "pyproject.toml").write_text('[project]\nname = "mau"\nversion = "1"\nrequires-python = ">=3.12"\n', "utf-8")

    def viet(ten: str, kiem: str = "", mo: str = "") -> None:
        (xa / "ban.txt").write_text(ten, "utf-8")
        (xa / "kiem.py").write_text(kiem or f"open({str(chay)!r}, 'a').write('bai\\n')", "utf-8")
        (xa / "zero/__main__.py").write_text(mo or MO.format(chay=str(chay)), "utf-8")
        kho_git.luu_ban(xa, ten)
    viet("bản 1")
    kho_git.git(xa, "worktree", "add", "-q", "--detach", str(may))
    monkeypatch.setenv("ZERO_KIEM_BAN", json.dumps([sys._base_executable, "kiem.py"]))
    viet.xa, viet.da_chay = xa, lambda: chay.read_text().splitlines() if chay.exists() else []
    return viet, may


@pytest.fixture
def hai_kho(kho_mau, tmp_path):
    cu = kho.goc
    kho.dat_goc(tmp_path / "du-lieu")
    nguoi.tao("Tâm", "mat khau", "", la_chu=True)
    yield kho_mau
    kho.dat_goc(cu)


@pytest.fixture
def hook(kho_mau, tmp_path, monkeypatch):
    """Bật hook thật của kho cho `xa`. `uv` giả đứng thay cả bộ bài kiểm: in kết quả như thật, chạy thêm `lam`, thoát với `ma`."""
    viet, _ = kho_mau
    (tmp_path / "bin").mkdir()
    monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    shutil.copy(Path(__file__).parents[1] / ".githooks/pre-commit", hooks)

    def bat(ma: int = 0, lam: str = "") -> None:
        (viet.xa / "bai").mkdir(exist_ok=True)
        (tmp_path / "bin/uv").write_text(f"#!/bin/sh\n{lam}\necho 'test_a: 1100 passed, 2 skipped in 9.1s'\necho 'test_b: 58 passed in 3s'\nexit {ma}\n", "utf-8", newline="")
        kho_git.git(viet.xa, "config", "core.hooksPath", str(hooks))
    bat.tat = lambda: kho_git.git(viet.xa, "config", "core.hooksPath", str(tmp_path / "khong-co"))
    return bat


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


def test_da_qua_bai_kiem_luc_ghi_thi_khong_chay_lai_chi_mo_thu(hai_kho, hook):
    viet, may = hai_kho
    hook()
    viet("bản 2")
    t = cap_nhat.tinh_hinh(may)
    assert t["da_kiem"]["so"] == 1158 and abs(time.time() - t["da_kiem"]["luc"]) < 60
    cap_nhat.kiem(t["den"], may)
    assert viet.da_chay() == [f"mo {sys.prefix}"]  # python của bản đang chạy, không dựng bộ thư viện mới
    hook.tat()
    viet("bản 3")  # dấu của bản 2 không tính cho bản 3
    t = cap_nhat.tinh_hinh(may)
    assert t["da_kiem"] is None
    cap_nhat.kiem(t["den"], may)
    assert viet.da_chay()[1:] == ["bai", f"mo {sys.prefix}"]


def test_ban_cong_khai_khong_mang_bai_kiem_van_cap_nhat_duoc(hai_kho):
    """Máy người lạ không có bộ bài kiểm: lời ghi của bản phát hành nói đã qua mấy bài, Zero chỉ còn mở thử trên dữ liệu của máy đó."""
    viet, may = hai_kho
    viet("bản 2")
    kho_git.git(viet.xa, "commit", "-q", "--amend", "-m", "Zero 1.1", "-m", "Đã qua 3000 bài kiểm.")
    t = cap_nhat.tinh_hinh(may)
    assert t["moi"] == ["Zero 1.1"] and t["da_kiem"]["so"] == 3000
    buoc = []
    cap_nhat.kiem(t["den"], may, buoc.append)
    assert not [b for b in buoc if "bài kiểm" in b]


def test_da_qua_bai_kiem_ma_khong_mo_duoc_du_lieu_cua_may_nay_thi_khong_dat(hai_kho, hook):
    viet, may = hai_kho
    hook()
    viet("bản 2", mo="raise SystemExit('không đọc được sổ')")
    with pytest.raises(Loi) as e:
        cap_nhat.kiem(cap_nhat.tinh_hinh(may)["den"], may)
    assert "không đọc được sổ" in e.value.loi and ban(may) == "bản 1"


def test_thu_vien_doi_thi_mo_thu_bang_bo_thu_vien_cua_ban_moi(hai_kho, hook):
    viet, may = hai_kho
    subprocess.run([shutil.which("uv"), "lock", "-q"], cwd=viet.xa, env=kho_git.bien_sach(), check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    hook()
    viet("bản 2")
    cap_nhat.kiem(cap_nhat.tinh_hinh(may)["den"], may)
    mo, = viet.da_chay()
    assert "cap-nhat-" in mo and mo.endswith(".venv")


def test_hook_chi_de_dau_khi_bai_kiem_qua_va_kiem_dung_thu_sap_ghi(kho_mau, hook):
    viet, may = kho_mau
    dau = lambda: cap_nhat.tinh_hinh(may)["da_kiem"]  # noqa: E731
    hook(ma=1)
    with pytest.raises(Loi):
        viet("bản trượt")
    assert cap_nhat.tinh_hinh(may)["den"] == "" and not (viet.xa / ".git/zero-da-kiem").exists()  # vẫn chặn, không để dấu
    hook(lam="echo sua >> ban.txt")
    viet("bản bị sửa trong lúc kiểm")
    assert dau() is None
    hook()
    (viet.xa / "quen.py").write_text("tệp mới quên đưa vào", "utf-8")
    kho_git.git(viet.xa, "commit", "-q", "-am", "thiếu một tệp")
    assert dau() is None
    kho_git.luu_ban(viet.xa, "đủ")
    assert dau()["so"] == 1158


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


# ---------- bấm nút ----------
@pytest.fixture
def nut(kho_mau, tam, monkeypatch):
    """Máy chủ thật, kho mã là kho mẫu. Tắt để mở lại thì chỉ ghi nhận, kẻo tắt luôn máy chủ của bài kiểm."""
    viet, may = kho_mau
    mo_lai = []
    monkeypatch.setattr(cap_nhat, "GOC_MA", may)
    monkeypatch.setattr(khoi_dong, "mo_lai", lambda: mo_lai.append(ban(may)))
    monkeypatch.setenv("ZERO_CMD", "1")
    sach = dict(cap_nhat._viec)

    def doi(dung) -> dict:
        for _ in range(600):
            if dung(r := tam.goi("GET", "/api/cap-nhat")):
                return r
            time.sleep(0.05)
        raise AssertionError(r)
    yield viet, may, mo_lai, doi
    cap_nhat._viec.update(sach)
    cap_nhat._so().unlink(missing_ok=True)


def test_ban_co_dau_thi_mot_lan_bam_la_chuyen_va_mo_lai(tam, nut, hook):
    viet, may, mo_lai, doi = nut
    hook()
    viet("bản 2")
    tam.goi("POST", "/api/cap-nhat/kiem", chuyen=True)
    r = doi(lambda r: mo_lai)
    assert mo_lai == ["bản 2"] and r["viec"]["dang"] and r["viec"]["thu"] == r["viec"]["tong"] == 4  # còn báo đang làm tới khi Zero tắt


def test_ban_chua_co_dau_thi_doi_nguoi_bam_chuyen(tam, nut):
    viet, may, mo_lai, doi = nut
    viet("bản 2")
    tam.goi("POST", "/api/cap-nhat/kiem", chuyen=True)
    r = doi(lambda r: not r["viec"]["dang"])
    assert r["viec"]["san"] == r["den"] and ban(may) == "bản 1" and not mo_lai
    tam.goi("POST", "/api/cap-nhat/chuyen", den=r["den"])
    doi(lambda r: mo_lai)
    assert mo_lai == ["bản 2"]


def test_co_cau_tra_loi_vua_chay_thi_khong_tat_ngang(tam, nut, hook, monkeypatch):
    viet, may, mo_lai, doi = nut
    hook()
    viet("bản 2", mo="import time; time.sleep(1)")
    tam.goi("POST", "/api/cap-nhat/kiem", chuyen=True)
    monkeypatch.setitem(luot.dang_chay, "x", None)  # người khác hỏi Zero trong lúc đang mở thử
    r = doi(lambda r: not r["viec"]["dang"])
    assert "chạy dở" in r["viec"]["loi"] and r["viec"]["san"] == r["den"] and ban(may) == "bản 1" and not mo_lai


LAU = 60_000  # mỗi lần trang hỏi có bản mới không là chục lệnh git: cả bộ cùng chạy thì quá 5 giây mặc định


def test_trang_noi_ban_da_kiem_luc_nao_hoi_mot_lan_va_ke_tung_buoc(p, nut, hook):  # noqa: F811
    viet, may, mo_lai, doi = nut
    hook()
    viet("Bản 2: sửa nút")
    p.set_default_timeout(LAU)
    p.goto("/#/cap-nhat")
    expect(p.get_by_text(re.compile(r"^Bản này đã qua 1\.158 bài kiểm lúc \d{1,2}:\d\d( hôm qua)? trên máy này\.$"))).to_be_visible(timeout=LAU)
    p.get_by_role("button", name="Cập nhật", exact=True).click()
    assert ban(may) == "bản 1" and not mo_lai
    p.get_by_role("dialog").get_by_role("button", name="Cập nhật", exact=True).click()
    expect(p.get_by_text("Bước 4 trên 4: Đang mở lại Zero")).to_be_visible(timeout=LAU)
    expect(p.get_by_text(re.compile(r"^Đã mất \d+ giây\. Zero mở lại xong thì trang tự tải lại\.$"))).to_be_visible(timeout=LAU)
    with p.expect_navigation():  # bản mới trả lời: không còn việc nào đang làm
        cap_nhat._viec.update(dang=False)
    expect(p.get_by_text("Đây là bản mới nhất.")).to_be_visible(timeout=LAU)
