"""Bộ cài và lần đầu trên máy mới: dữ liệu nằm đúng chỗ, nối Claude bằng một nút."""
import asyncio
import subprocess
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import cai_dat, dong_co, may
from zero.loi import Loi
from zero.mang import claude_vao

GOC = Path(__file__).parents[1]


def test_cho_du_lieu_theo_bien_roi_tep_ghi_san_roi_cho_quen_cua_may(tmp_path, monkeypatch):
    monkeypatch.setattr(may, "MA", tmp_path)
    monkeypatch.delenv("ZERO_GOC", raising=False)
    assert "zero" in may.cho_du_lieu().lower()
    (tmp_path / "cho-du-lieu.txt").write_text(r"E:\Nhà mình\Zero" + "\n", "utf-8-sig")
    assert may.cho_du_lieu() == r"E:\Nhà mình\Zero"
    monkeypatch.setenv("ZERO_GOC", "khac")
    assert may.cho_du_lieu() == "khac"


def test_hai_bo_cai_doc_duoc():
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "$e=$null; [void][Management.Automation.Language.Parser]::ParseInput([IO.File]::ReadAllText((Resolve-Path cai.ps1)),[ref]$null,[ref]$e); $e.Count"], cwd=GOC, capture_output=True, text=True, timeout=60) if may.WIN else None
    assert not r or r.stdout.strip() == "0"
    for d in ("cai.sh", "zero.sh"):
        assert b"\r" not in subprocess.run(["git", "show", f":{d}"], cwd=GOC, capture_output=True).stdout  # sh trên Mac, Linux không đọc được xuống dòng kiểu Windows


@pytest.mark.parametrize("da_cai", [True, False])
def test_noi_claude_cai_neu_thieu_roi_dang_nhap(monkeypatch, da_cai):
    """Người dùng chỉ bấm một nút: máy chưa có Claude thì cài, rồi mở trang đăng nhập; trang nhận được địa chỉ để bấm tay khi trình duyệt không tự mở."""
    da, chay = {"co": da_cai}, []

    def lenh():
        if not da["co"]:
            raise Loi("Chưa có Claude.")
        return ["claude"]

    async def gia(l, han, nghe=lambda c: None):
        chay.append(claude_vao._dang["buoc"])
        da["co"] = True
        nghe("Mở https://claude.ai/oauth/authorize?x=1 để đăng nhập\n")
        return 0, ""
    monkeypatch.setattr(dong_co, "lenh_claude", lenh)
    monkeypatch.setattr(claude_vao, "_chay", gia)
    asyncio.run(claude_vao._lam())
    assert chay == (["vao"] if da_cai else ["cai", "vao"])
    assert claude_vao._dang == {"buoc": "", "url": "https://claude.ai/oauth/authorize?x=1", "loi": ""}


def test_man_chao_chua_co_claude_thi_co_nut_noi_va_bao_ro_dang_doi(p):  # noqa: F811
    hoi = {"buoc": "vao", "url": "https://claude.ai/oauth/authorize?x=1", "loi": "", "san_sang": False}
    p.route("**/api/toi", lambda r: r.fulfill(json={**r.fetch().json(), "claude": {"san_sang": False, "loi": "Chưa đăng nhập."}}))
    p.route("**/api/claude/dang-nhap", lambda r: r.fulfill(json=hoi))
    p.goto("/#/tro-chuyen")
    p.reload()
    o = p.get_by_role("region", name="Nối với Claude")
    o.get_by_role("button", name="Nối với Claude").click()
    expect(o.get_by_role("link", name="Trang không tự mở thì bấm đây")).to_have_attribute("href", hoi["url"])
    hoi.update(buoc="", loi="Đăng nhập chưa xong. Bấm để thử lại.")
    expect(o.get_by_role("button", name="Thử lại")).to_be_enabled()


@pytest.mark.skipif(not may.WIN, reason="biểu tượng kiểu Windows")
def test_may_da_co_zero_khac_thi_dung_cong_ke_va_khong_de_bieu_tuong_cu(tmp_path, monkeypatch):
    """Zero cũ đang tắt nên cổng trống, chỉ còn biểu tượng của nó: cài thêm Zero nữa thì vẫn không được chiếm chỗ."""
    bt, cu, moi = tmp_path / "man-hinh", tmp_path / "cu", tmp_path / "moi"
    for d in (bt, cu, moi):
        d.mkdir()
    monkeypatch.setenv("ZERO_BIEU_TUONG", str(bt))
    monkeypatch.setattr(may, "CONG", 47801)
    monkeypatch.setattr(may, "MA", cu)
    assert cai_dat.chon_cong() == 47801 and [t.name for t in cai_dat.dat_bieu_tuong()] == ["Zero.lnk"]
    monkeypatch.setattr(may, "MA", moi)
    assert cai_dat.chon_cong() == 47802 and [t.name for t in cai_dat.dat_bieu_tuong()] == ["Zero 2.lnk"]
    assert Path(may.dich_loi_tat(bt / "Zero.lnk")).parent == cu and Path(may.dich_loi_tat(bt / "Zero 2.lnk")).parent == moi
    assert cai_dat.chon_cong() == 47802, "cài lại thì giữ cổng đã chọn"
    monkeypatch.setattr(may, "MA", cu)
    assert cai_dat.chon_cong() == 47801, "Zero cũ cài lại thì vẫn là Zero"
