"""Chia sẻ bằng liên kết: người ngoài xem đúng thứ được chia sẻ và chỉ thứ đó, thu hồi là hết ngay, bộ não nào thấy liên kết của bộ não đó."""
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

import httpx
import openpyxl
import pytest

from zero import kho
from zero.mang import chia_se

WEB = Path(__file__).resolve().parent.parent / "web"


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(scope="module")
def o(nao) -> Path:
    """Một thư mục có ghi chú kèm ảnh, bảng, trang HTML, và những tệp không được lộ."""
    goc = kho.thu_muc_tep(nao)
    (goc / "chung" / "anh").mkdir(parents=True)
    (goc / "chung" / "anh" / "quầy hàng.png").write_bytes(b"\x89PNG anh")
    (goc / "chung" / "anh" / "khac.png").write_bytes(b"\x89PNG khac")
    (goc / "nhung.png").write_bytes(b"\x89PNG nhung")
    (goc / "chung" / "ghi chú.md").write_text("# Quầy\n![q](<anh/quầy hàng.png>) ![[nhung.png]] [mật](mat.txt) ![x](../../../so.db)", "utf-8")
    (goc / "chung" / "mat.txt").write_text("BI MAT", "utf-8")
    (goc / "trang" / "phan").mkdir(parents=True)
    (goc / "trang" / "index.html").write_text("<script src=./phan/a.js></script>", "utf-8")
    (goc / "trang" / "phan" / "a.js").write_text("1", "utf-8")
    (goc / "trang" / ".env").write_text("K=1", "utf-8")
    (goc / "goc.html").write_text('<script>fetch("./so-lieu.json")</script>', "utf-8")
    (goc / "so-lieu.json").write_text("{}", "utf-8")
    w = openpyxl.Workbook()
    w.active.append(["Mã", 5])
    w.save(goc / "chung" / "gia.xlsx")
    return goc


@pytest.fixture(scope="module")
def la(dia_chi):
    """Người chưa đăng nhập."""
    return httpx.Client(base_url=dia_chi, timeout=20)


def post(khach, duong_api: str, mong: int = 200, **than) -> dict:
    """Như Khach.goi, dùng cho thân có trường tên là duong."""
    tra = khach.http.post(duong_api, json=than)
    assert tra.status_code == mong, tra.text
    return tra.json()


def ma(la, duong: str) -> int:
    return la.get(duong).status_code


def test_ghi_chu_kem_anh_va_khong_gi_khac(tam, la, o):
    c = post(tam, "/api/chia-se", duong="chung/ghi chú.md", dia_chi="Quầy hàng Tết")
    assert c["url"].endswith("/s/quay-hang-tet") and 29 < (c["het_han"] - time.time()) / 86400 <= 30
    trang = la.get("/s/quay-hang-tet")
    assert trang.status_code == 200 and "<title>ghi chú.md</title>" in trang.text and trang.headers["cache-control"] == "no-store"
    nd = la.get("/s/quay-hang-tet/mo/noi-dung").json()
    assert nd["tep"]["chu"].startswith("# Quầy") and "ban" not in nd["tep"]
    assert set(nd["kem"]) == {"chung/ghi chú.md", "chung/anh/quầy hàng.png", "nhung.png"}
    goc = "/s/quay-hang-tet/mo"
    assert la.get(f"{goc}/tep/chung/anh/quầy hàng.png").content == b"\x89PNG anh"
    assert la.get(f"{goc}/api/wiki/tep?ten=nhung.png").json() == {"duong": "nhung.png"}
    for d in ("chung/mat.txt", "chung/anh/khac.png", "chung/anh/../mat.txt", "../so.db", "..%2fso.db", "chung", "", "C:/Windows/win.ini", "chung/ghi chú.md/../mat.txt", "chung/mat.txt::$DATA", "chung/gia.xlsx"):
        assert ma(la, f"{goc}/tep/{d}") >= 400, d
        assert la.get(f"{goc}/api/tep/mo", params={"duong": d}).status_code >= 400, d
    assert ma(la, "/api/chia-se") == 401 and ma(la, "/api/tep?duong_dan=chung/mat.txt") == 401


def test_dem_luot_xem_va_thu_hoi_ngay(tam, la, o):
    c = post(tam, "/api/chia-se", duong="chung/gia.xlsx", ten="Báo giá")
    dia = f"/s/{c['dia_chi']}"
    lay = lambda: next(x for x in tam.goi("GET", "/api/chia-se")["ds"] if x["ma"] == c["ma"])
    la.get(dia + "/mo/noi-dung"), la.get(dia + "/mo/noi-dung"), la.get(dia + "/mo/noi-dung?lai=1"), tam.http.get(dia + "/mo/noi-dung")
    assert lay()["luot_xem"] == 2 and lay()["xem_cuoi"]
    assert la.get(dia + "/mo/api/tep/bang?duong=chung/gia.xlsx").json()["hang"][0][1][0][0] == "Mã"
    tam.goi("PATCH", "/api/chia-se/" + c["ma"], bat=False)
    assert [ma(la, dia + x) for x in ("", "/mo/noi-dung", "/mo/tep/chung/gia.xlsx", "/mo/api/tep/bang?duong=chung/gia.xlsx")] == [410] * 4
    assert lay()["trang_thai"] == "tat"
    tam.goi("PATCH", "/api/chia-se/" + c["ma"], bat=True, so_ngay=90, dia_chi="bao-gia")
    assert ma(la, dia) == 404 and ma(la, "/s/bao-gia/mo/noi-dung") == 200
    kho.sua("", "chia_se", c["ma"], het_han=1)
    assert ma(la, "/s/bao-gia/mo/noi-dung") == 410 and lay()["trang_thai"] == "het_han"
    assert post(tam, "/api/chia-se", duong="chung/mat.txt", dia_chi="bao-gia")["dia_chi"] == "bao-gia"  # địa chỉ của liên kết đã hết hạn dùng lại được
    post(tam, "/api/chia-se", 409, duong="chung/mat.txt", dia_chi="bao gia")


def test_mat_khau(tam, la, o):
    c = post(tam, "/api/chia-se", duong="chung/mat.txt", mat_khau="mua xuan")
    dia = f"/s/{c['dia_chi']}"
    assert "mat.txt" not in la.get(dia).text and ma(la, dia + "/mo/noi-dung") == 403
    assert la.post(dia + "/mo", json={"mat_khau": "sai"}).status_code == 403
    khoa = la.post(dia + "/mo", json={"mat_khau": "mua xuan"}).json()["khoa"]
    assert la.get(f"{dia}/{khoa}/noi-dung").json()["tep"]["chu"] == "BI MAT"
    tam.goi("PATCH", "/api/chia-se/" + c["ma"], mat_khau="mua he 2")
    assert ma(la, f"{dia}/{khoa}/noi-dung") == 403


def test_trang_html_doc_duoc_tep_canh_no(tam, la, o):
    dia = f"/s/{post(tam, '/api/chia-se', duong='trang/index.html')['dia_chi']}/mo/tep"
    tra = la.get(dia + "/trang/phan/a.js", headers={"Origin": "null"})  # trang chạy trong hộp riêng nên trình duyệt gửi nguồn là null
    assert tra.status_code == 200 and tra.headers["access-control-allow-origin"] == "*"
    assert la.get(dia + "/trang/index.html").headers["content-security-policy"] == "sandbox allow-scripts"
    assert ma(la, dia + "/trang/.env") == 404 and ma(la, dia + "/chung/mat.txt") == 404
    assert la.post("/api/dang-xuat", headers={"Origin": "null"}).status_code == 403
    x = post(tam, "/api/chia-se/xem-truoc", duong="goc.html")  # nằm ở thư mục gốc: chỉ kèm tệp mà trang gọi tên
    assert x["kem"] == ["so-lieu.json"]


def test_ban_song_va_ban_chup(tam, la, o):
    (o / "chung" / "doi.md").write_text("cũ ![q](<anh/quầy hàng.png>)", "utf-8")
    song, chup = (post(tam, "/api/chia-se", duong="chung/doi.md", song=s)["dia_chi"] for s in (True, False))
    (o / "chung" / "doi.md").write_text("mới", "utf-8")
    chu = lambda d: la.get(f"/s/{d}/mo/noi-dung").json()["tep"]["chu"]
    assert chu(song) == "mới" and chu(chup).startswith("cũ")
    moi = post(tam, "/api/tep/doi-ten", duong="chung/doi.md", ten="doi 2.md")["duong"]
    assert la.get(f"/s/{song}/mo/noi-dung").json()["tep"]["duong"] == moi  # đổi tên trong Zero thì liên kết đi theo
    (o / moi).unlink()
    assert ma(la, f"/s/{song}/mo/noi-dung") == 404 and ma(la, f"/s/{chup}/mo/tep/chung/anh/quầy hàng.png") == 200
    assert next(c for c in tam.goi("GET", "/api/chia-se")["ds"] if c["dia_chi"] == song)["mat_tep"]


def test_chat_chi_co_hoi_dap_va_tep(tam, la, nao, o):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    dau = tam.hoi(f"noi Xem [bảng](chung/gia.xlsx) ở {o}\\chung\\gia.xlsx và C:\\Users\\Admin\\ghi chép.txt, đã gọi mcp__zero__doc_tep", ht)
    tam.hoi("câu sau", ht)
    c = post(tam, "/api/chia-se", tin=dau["ma"], het_cuoc=False)
    nd = la.get(f"/s/{c['dia_chi']}/mo/noi-dung").json()
    assert [t["vai"] for t in nd["tin"]] == ["nguoi", "zero"] and set(nd["tin"][1]) == {"vai", "chu", "tep", "luc"}
    assert nd["tin"][1]["chu"] == "Xem [bảng](chung/gia.xlsx) ở chung\\gia.xlsx và ghi chép.txt, đã gọi công cụ của Zero"
    assert nd["kem"] == ["chung/gia.xlsx"] and ma(la, f"/s/{c['dia_chi']}/mo/tep/chung/gia.xlsx") == 200
    tam.hoi("câu nữa", ht)
    het = post(tam, "/api/chia-se", tin=dau["ma"], het_cuoc=True, kem_tep=False)
    nd = la.get(f"/s/{het['dia_chi']}/mo/noi-dung").json()
    assert len(nd["tin"]) == 6 and nd["kem"] == [] and ma(la, f"/s/{het['dia_chi']}/mo/tep/chung/gia.xlsx") == 404


def test_tao_va_thu_hoi_bang_loi(tam, nhi, la, o):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    tham = json.dumps({"tep": "chung/gia.xlsx", "so_ngay": 7, "dia_chi": "gia-moi"})
    khong = tam.hoi(f"zero tao_lien_ket {tham}", ht, bam=False)
    assert ma(la, "/s/gia-moi") == 404 and "CHƯA làm" in json.dumps(khong["buoc"], ensure_ascii=False)
    tin = tam.gui(f"zero tao_lien_ket {tham}", ht)[1]
    sk = tam.nghe(tin, bam=True)
    the = next(s["the"] for s in sk if s["kieu"] == "the")
    assert the["nhan"] == "Cho người có liên kết xem tệp gia.xlsx. Hạn 7 ngày, không mật khẩu"
    kq = json.dumps(sk[-1]["tin"]["buoc"], ensure_ascii=False)
    assert "/s/gia-moi" in kq and "chỉ mở được trên chính máy đang chạy Zero" in kq and "thì người dùng vào trang Dùng từ xa" in kq and ma(la, "/s/gia-moi") == 200
    (kho.thu_muc_tep(nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "cua-nhi.txt").write_text("x", "utf-8")
    sk = nhi.nghe(nhi.gui('zero tao_lien_ket {"tep": "cua-nhi.txt"}')[1], bam=True)
    assert "nhờ Chủ vào trang Dùng từ xa" in json.dumps(sk[-1]["tin"]["buoc"], ensure_ascii=False)  # trang đó chỉ Chủ có
    tam.hoi('zero thu_hoi_lien_ket {"dia_chi": "http://127.0.0.1/s/gia-moi"}', ht)
    assert ma(la, "/s/gia-moi") == 410


def test_moi_bo_nao_chi_thay_lien_ket_cua_minh(tam, nhi, la, o):
    c = post(tam, "/api/chia-se", duong="chung/mat.txt")
    assert all(x["ma"] != c["ma"] for x in nhi.goi("GET", "/api/chia-se")["ds"])
    nhi.goi("PATCH", "/api/chia-se/" + c["ma"], 404, bat=False)
    post(nhi, "/api/chia-se", 404, duong="chung/mat.txt")
    post(nhi, "/api/chia-se", 403, duong="../../x")
    tin = tam.hoi("riêng")["ma"]
    post(nhi, "/api/chia-se", 404, tin=tin)


def test_don_lien_ket_cu(tam, nao, o):
    c = post(tam, "/api/chia-se", duong="chung/gia.xlsx", song=False)
    cho = kho.goc / "bo_nao" / nao / "chia_se" / c["ma"]
    assert (cho / "tep/chung/gia.xlsx").is_file()
    chia_se._bo_han(kho.doc("", "SELECT * FROM chia_se WHERE ma=?", c["ma"]))
    assert not cho.exists() and all(x["ma"] != c["ma"] for x in tam.goi("GET", "/api/chia-se")["ds"])


@pytest.mark.skipif(not shutil.which("node"), reason="máy này không có node")
def test_ma_qr_dung_chuan():
    """Hai mã đầy ắp, đã đối chiếu từng ô với thư viện segno 1.6.6 ngày 24/12/2026."""
    chu = "https://zero.vn/" + "aB3-k" * 50
    lenh = f"import {{ maQr }} from {json.dumps((WEB / 'js/qr.js').as_uri())}; console.log(JSON.stringify([26, 213].map((n) => maQr({json.dumps(chu)}.slice(0, n)).map((d) => d.map(Number).join('')).join(''))))"
    ra = json.loads(subprocess.run(["node", "--input-type=module", "-e", lenh], capture_output=True, text=True, check=True).stdout)
    assert [hashlib.sha256(x.encode()).hexdigest()[:16] for x in ra] == ["d6570df7d3d17568", "1d615137dc63dd68"]
