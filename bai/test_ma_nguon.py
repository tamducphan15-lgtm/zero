"""Trang Code: sửa trong thư mục mã, thấy từng dòng đổi, trả về được từng byte, cây riêng không đụng thư mục gốc, đẩy và gộp, đưa phiên Claude Code sang, cửa sổ lệnh thật."""
import asyncio
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pytest
from websockets.sync.client import connect

from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, kho_git, luot
from zero.mang import ma_nguon


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(scope="module")
def _mau(tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("mau")
    d = tmp_path / "du an"
    d.mkdir()
    kho_git.git(tmp_path, "init", "-q", "--bare", "-b", "main", "xa.git")
    kho_git.git(d, "init", "-q", "-b", "main")
    for k, v in {"user.name": "Thử", "user.email": "thu@example.com", "core.autocrlf": "false"}.items():
        kho_git.git(d, "config", k, v)
    (d / "tinh.py").write_bytes(b"def tong(a, b):\n    return a * b\n")
    kho_git.luu_ban(d, "bản đầu")
    kho_git.git(d, "remote", "add", "origin", str(tmp_path / "xa.git"))
    kho_git.git(d, "push", "-q", "-u", "origin", "main")
    return tmp_path


@pytest.fixture
def kho_ma(_mau, tmp_path):
    """Một kho git nhỏ, đã đẩy lên một kho trần nằm ngay trên máy."""
    for t in ("du an", "xa.git"):
        shutil.copytree(_mau / t, tmp_path / t)
    kho_git.git(tmp_path / "du an", "remote", "set-url", "origin", str(tmp_path / "xa.git"))
    return tmp_path / "du an"


def mo(tam, thu_muc, **kem) -> str:
    return tam.goi("POST", "/api/ma-nguon", thu_muc=str(thu_muc), **kem)["ma"]


def ghi(tep, chu) -> str:
    return "goi Write " + json.dumps({"file_path": tep, "content": chu, "ghi_that": True}, ensure_ascii=False)


SUA = "def tong(a, b):\n    return a + b\n"


def test_sua_trong_cay_rieng_thay_tung_dong_roi_tra_ve_va_doi_y(tam, kho_ma):
    ma = mo(tam, kho_ma, ten="Sửa hàm tổng", cay=True)
    t = tam.hoi(ghi("tinh.py", SUA), ma)
    assert t["mang"]["ma_nguon"]["tep"] == [{"tep": "tinh.py", "kieu": "sua", "cong": 1, "tru": 1}]
    p = tam.goi("GET", f"/api/ma-nguon/{ma}")
    assert p["nhanh"].startswith("zero/sua-ham-tong-") and p["sua"] == 1 and [m["vi"] for m in p["moc"]] == ["luot", "dau"]
    assert b"a * b" in (kho_ma / "tinh.py").read_bytes()  # thư mục gốc không đổi
    d = tam.goi("GET", f"/api/ma-nguon/{ma}/doi")
    khac = tam.goi("GET", f"/api/ma-nguon/{ma}/khac?tu={d['tu']}&nay={d['nay']}&tep=tinh.py")["khac"]
    assert "\n-    return a * b\n+    return a + b\n" in khac
    truoc = tam.goi("POST", f"/api/ma-nguon/{ma}/ve", moc=t["mang"]["ma_nguon"]["moc"])["truoc"]
    assert tam.goi("GET", f"/api/ma-nguon/{ma}/doi")["tep"] == []
    tam.hoi("noi vâng", ma)
    assert "trả các tệp về" in tam.hoi("nhac lai", ma)["chu"]  # Zero được báo để đọc lại tệp
    tam.goi("POST", f"/api/ma-nguon/{ma}/ve", moc=truoc)
    assert tam.goi("GET", f"/api/ma-nguon/{ma}/tep?duong=tinh.py")["chu"] == SUA


def test_mo_phien_trong_trinh_duyet_viec_go_o_form_chay_ngay(p, kho_ma):  # noqa: F811
    p.goto("/#/code")
    p.get_by_role("button", name="Phiên mới").click()
    p.get_by_label("Thư mục", exact=True).fill(str(kho_ma))
    p.get_by_label("Việc gì").fill(ghi("chao.txt", "Xin chào\n"))
    expect(p.get_by_label("Hỏi khi cần")).to_be_checked()
    p.get_by_text("Thêm lựa chọn").click()
    expect(p.get_by_label("Làm trên bản nháp riêng")).to_be_checked()  # trang dò thư mục xong mới tích sẵn: bỏ tích trước lúc đó thì không có gì để bỏ
    p.get_by_label("Làm trên bản nháp riêng").uncheck()
    p.get_by_role("button", name="Mở phiên").click()
    expect(p.get_by_text("Đã đổi 1 tệp", exact=True)).to_be_visible(timeout=20000)
    assert (kho_ma / "chao.txt").read_text("utf-8") == "Xin chào\n"
    expect(p.locator(".chat .bao.loi")).to_have_count(0)
    assert p.locator(".mn-trai .soan").get_attribute("data-o-day") == ""
    o = p.get_by_role("textbox", name="Nhắn cho Zero")
    o.fill("noi vâng")
    o.press("Enter")
    expect(p.locator(".mn-trai .zero").nth(1)).to_contain_text("vâng")
    p.get_by_role("button", name="Trả về trước lượt này").click()
    p.get_by_role("dialog").get_by_role("button", name="Trả về").click()
    expect(p.get_by_text("Đã trả về lúc")).to_be_visible()
    assert not (kho_ma / "chao.txt").exists()
    p.get_by_role("button", name="Hoàn tác").click()
    expect(p.get_by_role("button", name="Trả về trước lượt này")).to_be_visible()
    p.goto("/#/tro-chuyen")  # rời trang rồi quay lại cửa sổ: khung của phiên không được báo lỗi (fixture `p` bắt console)
    p.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def test_thu_muc_chua_co_git_van_tra_ve_dung_tung_byte(tam, tmp_path):
    cu = {"a.txt": b"mot\r\nhai\r\n", "phu/anh.bin": bytes(range(256)) * 9, "Tên có dấu.md": "chữ\n".encode()}
    (tmp_path / "phu").mkdir()
    (tmp_path / ".gitattributes").write_bytes(b"* text=auto eol=lf\n")
    for ten, tho in cu.items():
        (tmp_path / ten).write_bytes(tho)
    ma = mo(tam, tmp_path)
    moc = tam.goi("POST", f"/api/ma-nguon/{ma}/moc")["so"]
    (tmp_path / "a.txt").write_bytes(b"khac\n")
    (tmp_path / "phu/anh.bin").unlink()
    (tmp_path / "moi.txt").write_bytes(b"x")
    assert {(t["tep"], t["kieu"]) for t in tam.goi("GET", f"/api/ma-nguon/{ma}/doi")["tep"]} == {("a.txt", "sua"), ("phu/anh.bin", "xoa"), ("moi.txt", "them")}
    tam.goi("POST", f"/api/ma-nguon/{ma}/ve", moc=moc)
    assert {t: (tmp_path / t).read_bytes() for t in cu} == cu and not (tmp_path / "moi.txt").exists()
    assert not (tmp_path / ".git").exists()


def test_lap_ke_hoach_thi_khong_doi_duoc_tep(tam, kho_ma):
    ma = mo(tam, kho_ma, muc="doc")
    assert "chỉ được đọc" in tam.hoi(ghi("tinh.py", SUA), ma)["chu"]
    assert b"a * b" in (kho_ma / "tinh.py").read_bytes()
    tam.goi("PATCH", f"/api/ma-nguon/{ma}", muc="toan_quyen")
    tam.hoi(ghi("tinh.py", SUA), ma)
    assert (kho_ma / "tinh.py").read_text("utf-8") == SUA


def test_day_nhanh_rieng_thi_lam_luon_vao_ban_chinh_thi_hoi(tam, kho_ma):
    ma = mo(tam, kho_ma, cay=True)
    lenh = lambda c: tam.nghe(tam.gui("goi Bash " + json.dumps({"command": c}), ma)[1], bam=False)
    co_the = lambda c: any(s["kieu"] == "the" for s in lenh(c))
    assert not co_the("git push -u origin HEAD")
    assert co_the("git push origin HEAD:main") and co_the("gh pr merge 7") and co_the("git push --force origin viec")
    thang = mo(tam, kho_ma)
    assert any(s["kieu"] == "the" for s in tam.nghe(tam.gui('goi Bash {"command": "git push"}', thang)[1], bam=False))  # đang đứng ở main


def _vong(tam):
    _, ngu = tam.gui("ngu")
    vong = luot.dang_chay[ngu].viec.get_loop()
    tam.goi("POST", f"/api/tin/{ngu}/dung")
    return vong


def _doi(dung, giay=20):
    han = time.monotonic() + giay
    while not (kq := dung()):
        assert time.monotonic() < han, "đợi quá lâu"
        time.sleep(0.05)
    return kq


def test_kiem_tra_do_thi_tu_sua_kem_nhat_ky_day_lai_toi_khi_xanh_roi_gop(tam, nao, kho_ma, monkeypatch):
    monkeypatch.setenv("ZERO_GH", json.dumps([sys._base_executable, "-S", str(Path(__file__).with_name("gh_gia.py")), str(kho_ma.parent)]))
    ma = mo(tam, kho_ma, ten="Tính tổng", cay=True)
    tam.hoi(ghi("moi.py", "x = 1\n"), ma)
    r = tam.goi("POST", f"/api/ma-nguon/{ma}/day", loi="Thêm tệp mới\n\nGiải thích")
    assert r["pr"] == 7 and r["nhanh"].startswith("zero/")
    vong = _vong(tam)
    phien = lambda: kho.mot(nao, "SELECT p.*, h.ten, h.nguoi FROM ma_phien p JOIN hoi_thoai h ON h.ma=p.hoi_thoai WHERE p.hoi_thoai=?", ma)
    xem = lambda: asyncio.run_coroutine_threadsafe(ma_nguon.xem_kiem_tra(nao, phien()), vong).result(20)
    xem()
    tin = _doi(lambda: (h := tam.goi("GET", f"/api/hoi-thoai/{ma}")["tin"])[-1]["trang_thai"] == "xong" and h)
    assert "tong(2, 3) ra 6" in tin[-2]["chu"] and "bai kiem" in tin[-2]["chu"]
    xem()  # vẫn bản cũ: không giao sửa lần hai
    assert len(tam.goi("GET", f"/api/hoi-thoai/{ma}")["tin"]) == len(tin)
    # Lượt sửa của Claude giả không đổi tệp, nên người được gọi vào. Sửa thật rồi đẩy lại thì xanh.
    _doi(lambda: any(b["tieu_de"] == "Kiểm tra vẫn đỏ: Tính tổng" for b in tam.goi("GET", "/api/bao")["ds"]))
    tam.hoi(ghi("tinh.py", SUA), ma)
    tam.goi("POST", f"/api/ma-nguon/{ma}/day", loi="Sửa phép cộng")
    xem()
    assert tam.goi("GET", f"/api/ma-nguon/{ma}")["ci"] == "xanh"
    assert next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["tieu_de"] == "Kiểm tra xanh: Tính tổng")["viec"] == f"code/{ma}"
    assert "GitHub" in tam.goi("POST", f"/api/ma-nguon/{ma}/gop")["ghi_chu"]
    assert "pr merge 7" in (kho_ma.parent / "gh.log").read_text("utf-8")


def test_gop_cay_rieng_vao_thu_muc_goc_va_dung_nhau_thi_giu_nguyen(tam, kho_ma):
    ma, hai = mo(tam, kho_ma, cay=True, ten="Một"), mo(tam, kho_ma, cay=True, ten="Hai")
    tam.hoi(ghi("tinh.py", SUA), ma)
    tam.hoi(ghi("tinh.py", "def tong(a, b):\n    return sum((a, b))\n"), hai)
    assert "main" in tam.goi("POST", f"/api/ma-nguon/{ma}/gop")["ghi_chu"]
    assert (kho_ma / "tinh.py").read_text("utf-8") == SUA
    e = tam.goi("POST", f"/api/ma-nguon/{hai}/gop", ma=409)
    assert "giữ nguyên" in e["loi"] and (kho_ma / "tinh.py").read_text("utf-8") == SUA and not kho_git.git(kho_ma, "status", "--porcelain")
    assert tam.goi("DELETE", f"/api/ma-nguon/{ma}")["con"] == ""
    assert not (kho.goc / "cay_code" / ma).exists() and ma not in {p["ma"] for p in tam.goi("GET", "/api/ma-nguon")["phien"]}


def test_xoa_phien_con_tep_chua_luu_thi_de_nguyen(tam, kho_ma):
    ma = mo(tam, kho_ma, cay=True)
    tam.hoi(ghi("dang-do.py", "x\n"), ma)
    assert "1 tệp chưa lưu" in tam.goi("DELETE", f"/api/ma-nguon/{ma}")["con"]
    assert (kho.goc / "cay_code" / ma / "dang-do.py").exists()


def test_sua_tep_tren_trang_giu_kieu_xuong_dong_va_khong_de_ban_moi_hon(tam, kho_ma):
    (kho_ma / "w.txt").write_bytes(b"mot\r\nhai\r\n")
    ma = mo(tam, kho_ma)
    t = tam.goi("GET", f"/api/ma-nguon/{ma}/tep?duong=w.txt")
    moc = tam.goi("PUT", f"/api/ma-nguon/{ma}/tep", ten="w.txt", chu="mot\nba\n", moc=t["moc"])["moc"]
    assert (kho_ma / "w.txt").read_bytes() == b"mot\r\nba\r\n"
    (kho_ma / "w.txt").write_bytes(b"noi khac sua")
    tam.goi("PUT", f"/api/ma-nguon/{ma}/tep", ma=409, ten="w.txt", chu="de", moc=moc)
    tam.goi("GET", f"/api/ma-nguon/{ma}/tep?duong=../xa.git/config", ma=403)
    tam.goi("GET", f"/api/ma-nguon/{ma}/tep?duong=.git/config", ma=403)


def test_dua_phien_claude_code_sang_thi_nhan_ke_hoach_va_cho_dang_lam(tam, tmp_path, kho_ma, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
    ma_cu, cho = "11111111-2222-3333-4444-555555555555", tmp_path / "claude/projects/D--du-an"
    cho.mkdir(parents=True)
    goi_cc = lambda ten, vao: {"type": "assistant", "cwd": str(kho_ma), "message": {"content": [{"type": "tool_use", "id": "x", "name": ten, "input": vao}]}}
    ds = [{"type": "user", "cwd": str(kho_ma), "message": {"content": "Thêm phép trừ vào tinh.py"}}, goi_cc("ExitPlanMode", {"plan": "1. Viết hàm hieu\n2. Viết bài kiểm"}),
          goi_cc("TodoWrite", {"todos": [{"content": "Viết hàm hieu", "status": "completed"}, {"content": "Viết bài kiểm", "status": "in_progress"}]}), goi_cc("Edit", {"file_path": "tinh.py"}),
          {"type": "user", "isSidechain": True, "message": {"content": "việc phụ"}}, {"type": "assistant", "message": {"content": [{"type": "text", "text": "Đang viết bài kiểm."}]}}]
    (cho / f"{ma_cu}.jsonl").write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in ds) + '\n{"dở', "utf-8")
    assert [(x["ma"], x["ten"], x["thu_muc"]) for x in tam.goi("GET", "/api/ma-nguon/claude")] == [(ma_cu, "Thêm phép trừ vào tinh.py", str(kho_ma))]
    r = tam.goi("POST", "/api/ma-nguon/claude", phien=ma_cu)
    assert r["muc"] == [["Viết hàm hieu", "xong"], ["Viết bài kiểm", "đang làm"]]
    chu = tam.hoi("nhac lai", r["ma"])["chu"]
    assert "2. Viết bài kiểm" in chu and "[đang làm] Viết bài kiểm" in chu and "Đang viết bài kiểm." in chu and "việc phụ" not in chu
    assert tam.hoi("nhac lai", r["ma"])["chu"].count("Kế hoạch đã chốt") == 1  # chỉ kể ở câu đầu
    assert ma_cu in tam.hoi("zero nhan_phien_claude_code {}")["chu"]


def test_cua_so_lenh_that_mo_lai_van_con_man_hinh(tam, nhi, nao, kho_ma):
    ma = mo(tam, kho_ma)
    dia = f"{str(tam.http.base_url).replace('http', 'ws').rstrip('/')}/api/ma-nguon/{ma}/lenh?bo_nao={nao}"
    dau = lambda k: {"Cookie": "zero_phien=" + k.http.cookies["zero_phien"]}

    def toi_khi(o, chu):
        ra, han = "", time.monotonic() + 25
        while chu not in ra:
            assert time.monotonic() < han, ra
            ra += o.recv(timeout=25)
        return ra
    with connect(dia, additional_headers=dau(tam)) as o:
        o.send(json.dumps({"co": [40, 132]}))
        o.send(json.dumps({"go": "echo ('ra' + '-day'); (Get-Location).Path\r"}))
        toi_khi(o, "ra-day")
        toi_khi(o, "du an")
    with connect(dia, additional_headers=dau(tam)) as o:
        assert "ra-day" in toi_khi(o, "ra-day")
        o.send('{"dong": true}')
        with pytest.raises(Exception) as e:
            while True:
                o.recv(timeout=10)
        assert e.value.rcvd.code == 4000
    for dau_ in (dau(nhi), {**dau(tam), "Origin": "https://trang-la.example"}):
        with pytest.raises(Exception):
            with connect(dia, additional_headers=dau_) as o:
                o.recv(timeout=5)


def test_nguoi_khong_phai_chu_khong_vao_duoc(nhi, tam, kho_ma):
    ma = mo(tam, kho_ma)
    nhi.goi("GET", "/api/ma-nguon", ma=403)
    nhi.goi("POST", "/api/ma-nguon", ma=403, thu_muc=str(kho_ma))
    nhi.goi("GET", f"/api/ma-nguon/{ma}", ma=403)


def test_vao_tu_xa_thi_chi_xem_va_lap_ke_hoach(tam, kho_ma, monkeypatch):
    from zero import duong
    ma = mo(tam, kho_ma)
    monkeypatch.setitem(duong.NGOAI, tam.http.base_url.netloc.decode(), ("mien", "https://zero.example"))  # như đang vào qua tên miền đã bật
    xa = {"X-Forwarded-For": "203.0.113.9"}  # đường hầm nào cũng gắn đầu này
    assert tam.http.get(f"/api/ma-nguon/{ma}", headers=xa).status_code == 200
    for cach, duong, than in (("POST", f"/api/ma-nguon/{ma}/day", {"loi": "x"}), ("POST", f"/api/ma-nguon/{ma}/gop", {}), ("PUT", f"/api/ma-nguon/{ma}/tep", {"ten": "a.py", "chu": "x"}), ("POST", "/api/ma-nguon", {"thu_muc": str(kho_ma)})):
        r = tam.http.request(cach, duong, json=than, headers=xa)
        assert r.status_code == 403 and "ngồi ở máy" in r.json()["loi"], (duong, r.text)


def test_chon_thu_muc_khong_hop_thi_biet_ngay_va_biet_vi_sao(tam):
    xem = lambda d: tam.http.get("/api/ma-nguon/thu-muc-git", params={"duong": str(d)}).json()  # noqa: E731
    assert "Zero giữ dữ liệu" in xem(kho.goc)["loi"] and "của hệ máy" in xem(os.environ["SYSTEMROOT"])["loi"]
    r = xem(Path.home())
    assert "rộng quá" in r["loi"] and "Documents" in r["cach_sua"]
    assert "Zero giữ dữ liệu" in tam.goi("POST", "/api/ma-nguon", 400, thu_muc=str(kho.goc))["loi"]


LAN = "Dọn"


@pytest.mark.parametrize("lenh, nhan", [("rm -rf 'D:/Khac/anh'", "nằm ngoài thư mục làm việc"), ("python -c 'import uiautomation'", "Zero muốn"), ("python gui.py", "Zero muốn")])
def test_xoa_ngoai_kho_va_dieu_khien_cua_so_hien_the_bam_khong_thi_khong_chay(tam, kho_ma, lenh, nhan):
    (kho_ma / "gui.py").write_text("import pyautogui\n", "utf-8")
    ht = mo(tam, kho_ma)
    _, tin = tam.gui("goi Bash " + json.dumps({"command": lenh, "description": LAN}), ht)
    sk = tam.nghe(tin, bam=False)
    the = [s["the"] for s in sk if s["kieu"] == "the"]
    assert [t["trang_thai"] for t in the] == ["cho", "khong"] and nhan in the[0]["nhan"]
    b = next(b for b in sk[-1]["tin"]["buoc"] if b["ma"] == the[0]["buoc"])  # trang gộp thẻ vào đúng bước của nó
    assert "CHƯA làm" in sk[-1]["tin"]["chu"] and b["trang_thai"] == "tu_choi"
    assert "đã bấm rồi" in tam.goi("POST", f"/api/the/{the[0]['ma']}", ma=409, dong_y=True)["loi"]


def test_lenh_thuong_cua_chu_trong_kho_chay_luon(tam, kho_ma):
    _, tin = tam.gui("goi Bash " + json.dumps({"command": "rm -rf nhap && ls", "description": LAN}), mo(tam, kho_ma))
    sk = tam.nghe(tin)
    assert "đã chạy" in sk[-1]["tin"]["chu"] and not [s for s in sk if s["kieu"] == "the"]
