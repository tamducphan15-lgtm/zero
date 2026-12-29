"""Mỗi người một thư mục trợ lý theo agent-harness: có đủ cây, riêng từng người, lên hay về bản khác thì chỉ phần mặc định đổi."""
import json
import subprocess
import sys

import pytest

from zero import kho
from zero.mang import thu_muc


@pytest.fixture
def lan(tam):
    n = tam.goi("POST", "/api/nguoi", ten=f"Lan & Hà {kho.ma_moi()}", mat_khau="mat khau")["ma"]
    tam.goi("POST", "/api/tro-ly", nguoi=n, bat=True)
    yield n
    tam.goi("DELETE", f"/api/nguoi/{n}")


def ban_do(goc) -> dict:
    """Đồ của người dùng: mọi tệp trong cong-viec trừ phần mặc định."""
    v = goc / "cong-viec"
    return {p.relative_to(v).as_posix(): p.read_bytes() for p in v.rglob("*") if p.is_file() and "mac-dinh" not in p.parts and p.name not in ("CLAUDE.md", "settings.json")}


def test_bat_len_la_co_du_cay_ten_minh_va_lop_canh_chay(tam, lan):
    goc = thu_muc.cua(lan)
    assert {"nguoi": lan, "thu_muc": str(goc / "cong-viec")} in tam.goi("GET", "/api/tro-ly")
    assert all((goc / p).exists() for p in ("cong-viec/QUY-DINH.md", "cong-viec/_tha-vao-day", "cong-viec/_skill/rieng", "cong-viec/_skill/mac-dinh/quy-trinh/gui-di.md", "canh-giu/ban-goc"))
    assert "Lan & Hà" in (goc / "cong-viec/CLAUDE.md").read_text("utf-8")
    r = subprocess.run([sys.executable, "-B", goc / "canh-giu/canh.py"], input=json.dumps({"hook_event_name": "SessionStart", "session_id": "a", "cwd": str(goc / "cong-viec")}).encode(), capture_output=True)
    assert "Bây giờ là" in r.stdout.decode("utf-8")


def test_nguoi_khong_phai_chu_khong_doi_duoc_va_chua_bat_thi_nhu_cu(tam, nhi):
    ma = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    assert nhi.http.post("/api/tro-ly", json={"nguoi": ma, "bat": True}).status_code == 403
    assert not thu_muc.dang_dung(ma) and not thu_muc.cua(ma).exists()


def test_len_ban_moi_roi_ve_ban_cu_thi_chi_phan_mac_dinh_doi(lan, tmp_path, monkeypatch):
    import shutil
    goc = thu_muc.cua(lan)
    (goc / "cong-viec/ban-hang/_du-lieu").mkdir(parents=True)
    (goc / "cong-viec/ban-hang/_du-lieu/gia.csv").write_bytes(b"ghe,1250000\r\n")
    (goc / "cong-viec/QUY-DINH.md").write_text("- Xưng em.\n", "utf-8")
    cu, mac_dinh = ban_do(goc), goc / "cong-viec/_skill/mac-dinh/quy-trinh/gui-di.md"
    goc_cu = mac_dinh.read_bytes()
    moi = tmp_path / "nen"
    shutil.copytree(thu_muc.NEN, moi)
    (moi / "cong-viec/_skill/mac-dinh/quy-trinh/gui-di.md").write_text("bản mới", "utf-8")
    with monkeypatch.context() as m:
        m.setattr(thu_muc, "NEN", moi)
        thu_muc.ban_nen.cache_clear()
        thu_muc.dung(lan)
        assert mac_dinh.read_text("utf-8") == "bản mới" and ban_do(goc) == cu
    thu_muc.ban_nen.cache_clear()
    thu_muc.dung(lan)
    assert mac_dinh.read_bytes() == goc_cu and ban_do(goc) == cu


def test_tat_thi_ve_cach_cu_ma_khong_mat_gi(tam, lan):
    (thu_muc.cua(lan) / "cong-viec/ghi.txt").write_text("giữ", "utf-8")
    tam.goi("POST", "/api/tro-ly", nguoi=lan, bat=False)
    assert not thu_muc.dang_dung(lan) and (thu_muc.cua(lan) / "cong-viec/ghi.txt").exists()
