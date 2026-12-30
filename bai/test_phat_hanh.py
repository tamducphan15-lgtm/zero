"""Bản công khai: người lạ tải về không thấy dữ liệu, tên hay đường dẫn máy của ai. Dữ liệu riêng bị chặn ngay trước lần ghi git."""
import io
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / "dung"))
import soi_rieng

from zero import kho_git

KHOA = "123456789:" + "A" * 35
EMAIL = "lan.nguyen@" + "congty.vn"


def test_ban_cong_khai_khong_con_dau_rieng_cua_ai():
    ds = soi_rieng.tep_cong_khai()
    assert {"README.md", "LICENSE", "cai.ps1", "cai.sh", "zero.sh", "Zero.cmd"} <= set(ds)
    assert not [d for d in ds if d.startswith((".audit", ".claude", "bai/", "tai-lieu/")) or d in ("CLAUDE.md", "PRODUCT.md")]
    assert soi_rieng.soi(ds) == []


def _nen(ten: str, chu: str) -> bytes:
    ra = io.BytesIO()
    with zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(ten, chu)
    return ra.getvalue()


@pytest.fixture(scope="module")
def kho_thu(tmp_path_factory):
    """Một kho git mới, có đúng hook và bộ quét của bản công khai, và danh sách tên của người giữ kho."""
    k = tmp_path_factory.mktemp("kho")
    for d in (".githooks/pre-commit", "dung/soi_rieng.py", "dung/anh-da-xem.txt"):
        (k / d).parent.mkdir(exist_ok=True)
        shutil.copyfile(GOC / d, k / d)
    git = lambda *a: subprocess.run(["git", "-c", "user.name=Zero", "-c", "user.email=zero@users.noreply.github.com", *a], cwd=k, env=kho_git.bien_sach(), capture_output=True, text=True, encoding="utf-8")  # noqa: E731
    git("init", "-q")
    git("config", "core.hooksPath", ".githooks")
    (k / ".git/ten-rieng.txt").write_text("Tiệm Gỗ Bảy Hiền\nTrần Thị Lụa\n", "utf-8")
    k.joinpath("web").mkdir()
    return k, git


CA = {
    "email": ("web/a.py", f'thu = "{EMAIL}"'), "khoa": ("web/b.yml", f"token: {KHOA}"), "duong_dan": ("web/c.bat", "cd D:\\DuLieuNha"), "nha": ("web/d.sh", "ls /Users/hoaphan/tep"),
    "so_dt": ("web/e.csv", "Hoa,0987 214 605"), "ten": ("web/f.md", "Khách quen của Tiệm gỗ Bảy Hiền"), "utf16": ("web/g.txt", "Trần Thị Lụa".encode("utf-16")),
    "word": ("web/h.docx", _nen("word/document.xml", "<w:t>Trần Thị Lụa</w:t>")), "nen": ("web/i.zip", _nen("trong/k.txt", KHOA)), "ten_tep": ("web/Trần Thị Lụa.md", "x"),
    "anh": ("web/l.png", b"\x89PNG\r\n\x1a\n\0\0"), "pdf": ("web/m.pdf", b"%PDF-1.4\0"),
}


@pytest.mark.parametrize("ca", CA)
def test_ghi_du_lieu_rieng_vao_kho_thi_bi_chan(kho_thu, ca):
    k, git = kho_thu
    ten, chu = CA[ca]
    (k / ten).write_bytes(chu if isinstance(chu, bytes) else chu.encode())
    git("add", ten)
    r = git("commit", "-m", "x")
    git("rm", "-q", "--cached", ten)
    assert r.returncode and ten.split("/")[1] in r.stderr, r.stdout + r.stderr


def test_quet_dung_ban_sap_ghi_chu_khong_phai_ban_tren_dia(kho_thu):
    k, git = kho_thu
    (k / "web/n.md").write_text(EMAIL, "utf-8")
    git("add", "web/n.md")
    (k / "web/n.md").write_text("sạch", "utf-8")
    assert git("commit", "-m", "x").returncode
    git("add", "web/n.md")
    r = git("commit", "-m", "x")
    assert not r.returncode, r.stdout + r.stderr
