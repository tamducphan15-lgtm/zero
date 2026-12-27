"""Máy này: chỉ dừng được chương trình do chính Zero mở và còn sót, chỉ dọn tệp Zero tự sinh ra và đã quá hạn."""
import os
import subprocess
import sys
import time
from pathlib import Path

import psutil
import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import dong_co, kho

NGU = "import time; time.sleep(60)"


@pytest.fixture
def con_sot():
    """Một lệnh máy của Zero đã xong mà chương trình nó mở vẫn chạy, và một chương trình y hệt do người khác mở."""
    mo = f"import subprocess,sys; print(subprocess.Popen([sys.executable,'-S','-c','{NGU}'], creationflags=0x08000000).pid)"
    p = subprocess.Popen([sys._base_executable, "-S", "-c", f"input(); {mo}"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    cay = dong_co.CayTienTrinh(p.pid)
    con = int(p.communicate("\n")[0])
    cay.tha()
    ngoai = subprocess.Popen([sys._base_executable, "-S", "-c", NGU])
    yield con, ngoai
    ngoai.kill()
    if psutil.pid_exists(con):
        psutil.Process(con).kill()


def test_chi_dung_chuong_trinh_do_zero_mo(tam, nhi, con_sot):
    con, ngoai = con_sot
    ds = {c["pid"]: c for c in tam.goi("GET", "/api/may-nay")["con_sot"]}
    assert con in ds and ngoai.pid not in ds and "time.sleep" in ds[con]["lenh"] and not ds[con]["co_cua_so"]
    nhi.goi("POST", "/api/may-nay/dung", ma=403, pid=[con])
    assert tam.goi("POST", "/api/may-nay/dung", pid=[con, ngoai.pid, os.getpid()]) == {"so": 1}
    assert not psutil.pid_exists(con) and ngoai.poll() is None
    assert not tam.goi("GET", "/api/may-nay")["con_sot"]


def test_so_hieu_cu_roi_vao_chuong_trinh_khac_thi_khong_dung(tam, con_sot):
    _, ngoai = con_sot
    kho.them("", "mn_ct", pid=ngoai.pid, tao=1.0, ten="cu.exe", nao="", tin="", luc=kho.bay_gio())
    assert tam.goi("POST", "/api/may-nay/dung", pid=[ngoai.pid]) == {"so": 0}
    assert ngoai.poll() is None and not kho.mot("", "SELECT 1 FROM mn_ct WHERE pid=?", ngoai.pid)


def test_so_do_cua_may(tam):
    r = tam.goi("GET", "/api/may-nay")
    assert 0 < r["ram"]["dung"] < r["ram"]["tong"] and 0 <= r["cpu"] <= 100 and any(d["du_lieu"] and d["con"] > 0 for d in r["dia"])


def test_don_tep_tam_xem_truoc_va_chi_don_thu_qua_han(tam):
    cu, moi, nguoi = kho.goc / "tam/kq/aa/cu.txt", kho.goc / "tam/kq/aa/moi.txt", kho.goc / "bo_nao/aa/tep/cua-toi.txt"
    for t in (cu, moi, nguoi):
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_text("x" * 1000)
    lau = time.time() - 9 * 86400
    os.utime(cu, (lau, lau))
    os.utime(nguoi, (lau, lau))
    ds = tam.goi("GET", "/api/may-nay/tam")
    assert [x["duong"] for x in ds] == ["tam/kq/aa/cu.txt"] and ds[0]["co"] == 1000
    r = tam.goi("POST", "/api/may-nay/tam", tep=["tam/kq/aa/cu.txt", "tam/kq/aa/moi.txt", "bo_nao/aa/tep/cua-toi.txt", "../x"])
    assert r == {"so": 1, "co": 1000} and not cu.exists() and moi.exists() and nguoi.exists()


def test_hoi_nhom_luc_con_sinh_va_tat_lien_tuc_thi_khong_sap():
    """Cuối mỗi lượt Zero hỏi nhóm còn chương trình nào. Hỏi qua pywin32 thì thỉnh thoảng nhận danh sách hỏng và cả Zero sập ngang (24/12/2026)."""
    goc = Path(__file__).parents[1]
    p = subprocess.run([sys.executable, str(goc / "bai" / "sap_nhom.py"), "40"], capture_output=True, text=True, env=os.environ | {"PYTHONPATH": str(goc)}, timeout=120)
    assert p.returncode == 0, p.stderr[-400:]
    assert int(p.stdout.split()[1]) > 1


def test_mo_lai_trang_may_nay_thay_ngay_so_lan_truoc_roi_thay_tai_cho(p):  # noqa: F811
    p.goto("/#/may-nay")
    expect(p.locator(".cac-so")).to_be_visible()
    expect(p.get_by_role("button", name="Tắt Zero")).to_be_enabled()
    p.route("**/api/may-nay", lambda r: (p.wait_for_timeout(900), r.continue_()))
    p.goto("about:blank")
    p.add_init_script("window.__xo = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) __xo.push(e.value); }).observe({ type: 'layout-shift', buffered: true });")
    p.goto("/#/may-nay")
    expect(p.get_by_text("Số đo lúc")).to_be_visible(timeout=800)  # số mới chưa về
    expect(p.get_by_text("Máy mở đã")).to_be_visible()
    expect(p.get_by_text("Số đo lúc")).to_have_count(0)
    assert sum(p.evaluate("__xo")) < 0.02
    assert "lenh" not in p.evaluate("JSON.stringify(Object.entries(localStorage).filter(([k]) => k.startsWith('zero.may-nay')))").replace('"lenh\\":\\"\\"', "")
