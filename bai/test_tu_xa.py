"""Dùng từ xa: chỉ địa chỉ đã bật mới vào được, tắt là hết ngay, vào từ ngoài thì không có lệnh máy. Không bài nào mở máy này ra mạng: mạng nhà giả bằng 127.0.0.2,
Tailscale và cloudflared là chương trình giả."""
import json
import re
import sys
import time
from pathlib import Path

import httpx
import pytest
from fastapi import Request

from zero import duong, kho, luot
from zero.mang import tu_xa

HAM = Path(__file__).with_name("duong_ham_gia.py")


@pytest.fixture(scope="module")
def ngoai(dia_chi, tmp_path_factory):
    """Gọi vào Zero như từ một địa chỉ bên ngoài: cùng máy chủ, khác tên máy."""
    tep = tmp_path_factory.mktemp("ham") / "kich_ban.json"

    async def hoi_thu(url: str) -> httpx.Response:
        u = httpx.URL(url)
        async with httpx.AsyncClient() as c:
            return await c.get(dia_chi + u.path, headers={"Host": u.netloc.decode()})
    with pytest.MonkeyPatch.context() as m:
        m.setenv("ZERO_IP_NHA", "127.0.0.2")
        m.setenv("GIA_HAM", str(tep))
        for ten in ("tailscale", "cloudflared"):
            m.setenv(f"ZERO_{ten.upper()}", json.dumps([sys._base_executable, "-S", str(HAM), ten]))
        m.setattr(tu_xa, "NGO", 0.2)
        m.setattr(tu_xa, "_hoi_thu", hoi_thu)

        class Ngoai:
            def kich_ban(self, **kb):
                tep.write_text(json.dumps(kb), "utf-8")
                Path(str(tep) + ".so").write_text("", "utf-8")

            def da_goi(self):
                return [json.loads(d) for d in Path(str(tep) + ".so").read_text("utf-8").splitlines()]

            def khach(self, may: str, ten: str = "Tâm", **them):
                c = httpx.Client(base_url=dia_chi, headers={"Host": may, "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Version/18.0 Safari/604.1"}, timeout=20)
                r = c.post("/api/dang-nhap", json={"ten": ten, "mat_khau": "mat khau", **them})
                return c, r
        yield Ngoai()


def doi(khach, cach: str, trang_thai: str) -> dict:
    het = time.time() + 12
    while (c := next(x for x in khach.goi("GET", "/api/tu-xa")["ds"] if x["ma"] == cach))["trang_thai"] != trang_thai:
        assert time.time() < het, c
        time.sleep(0.05)
    return c


def test_chua_bat_thi_dia_chi_nao_cung_bi_tu_choi(dia_chi, tam, nhi, ngoai):
    for may in ("zero.vidu.com", "192.168.1.5:7801", "127.0.0.2:1"):
        assert httpx.get(dia_chi + "/", headers={"Host": may}).status_code == 403
    assert [c["bat"] for c in tam.goi("GET", "/api/tu-xa")["ds"]] == [False] * 3
    nhi.goi("GET", "/api/tu-xa", 403), nhi.goi("POST", "/api/tu-xa/nha", 403), nhi.goi("DELETE", "/api/tu-xa", 403)


def test_mang_nha(tam, ngoai):
    tam.goi("POST", "/api/tu-xa/nha")
    c = doi(tam, "nha", "thong")
    assert c["url"] == f"http://127.0.0.2:{luot.cong}" and not c["khach"]
    dt = httpx.Client(base_url=c["url"], headers={"User-Agent": "Mozilla/5.0 (Linux; Android 14) Chrome/130.0 Mobile Safari/537.36"}, timeout=20)
    r = dt.post("/api/dang-nhap", json={"ten": "Tâm", "mat_khau": "mat khau"})
    assert r.status_code == 200 and "Secure" not in r.headers["set-cookie"]  # http thì bánh có Secure sẽ không bao giờ được gửi lại
    assert dt.get("/api/hoi-thoai").status_code == 200 and doi(tam, "nha", "thong")["khach"]
    assert dt.post("/api/hoi-thoai", headers={"Origin": "http://trang-la.com"}).status_code == 403
    assert httpx.get(c["url"], headers={"Host": "zero.vidu.com"}).status_code == 403
    lk = tam.http.post("/api/chia-se", json={"duong": _tep(tam)}).json()
    assert lk["url"].startswith(c["url"]) and httpx.get(lk["url"]).status_code == 200
    tam.goi("DELETE", "/api/tu-xa/nha")
    with pytest.raises((httpx.ConnectError, httpx.ConnectTimeout)):
        httpx.get(c["url"], timeout=1)


def _tep(khach) -> str:
    t = kho.thu_muc_tep(khach.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "gui.txt"
    t.write_text("x", "utf-8")
    return t.name


def test_tu_ngoai_khong_co_lenh_may(tam, ngoai):
    ngoai.kich_ban(dong=["2026 INF Registered tunnel connection", _cau_hinh("zero.vidu.com", luot.cong)])
    tam.goi("POST", "/api/tu-xa/mien", ten_mien="https://Zero.ViDu.com/", ma_duong_ham=f"cloudflared.exe service install {MA}")
    doi(tam, "mien", "thong")
    goi = ngoai.da_goi()[0]
    assert goi["lenh"] == ["tunnel", "--no-autoupdate", "run"] and goi["ma"] == MA  # mã đi qua biến môi trường, không nằm trên dòng lệnh
    assert MA not in json.dumps(tam.goi("GET", "/api/tu-xa"))
    c, r = ngoai.khach("zero.vidu.com")
    assert r.status_code == 200 and "Secure" in r.headers["set-cookie"] and "Secure" not in tam.http.post("/api/dang-nhap", json={"ten": "Tâm", "mat_khau": "mat khau"}).headers["set-cookie"]
    banh = {"Cookie": r.headers["set-cookie"].split(";")[0]}  # httpx không gửi bánh Secure qua http, trình duyệt thật thì đang ở https
    ht = c.post("/api/hoi-thoai", headers=banh).json()["ma"]
    for khach, co_lenh in ((lambda *a, **k: c.request(*a, headers=banh, **k).json(), False), (lambda *a, **k: tam.http.request(*a, **k).json(), True)):
        tin = khach("POST", f"/api/hoi-thoai/{ht}/tin", json={"chu": "goi Bash {\"command\": \"echo co-lenh\", \"description\": \"thu\"}"})["tin_zero"]["ma"]
        tra = next(d for d in map(json.loads, c.get(f"/api/tin/{tin}/dong", headers=banh).text.splitlines()) if d["kieu"] == "xong")["tin"]
        assert ("co-lenh" in json.dumps(tra["buoc"][0]["ket_qua"])) == co_lenh, tra["buoc"]
    may = c.get("/api/phien", headers=banh).json()
    assert may[0] | {"ma": "", "dung": 0} == {"ma": "", "ten": "Safari trên iPhone", "tu": "Tên miền", "dung": 0, "may_nay": True}
    assert any(p["tu"] == "Máy chạy Zero" for p in may)
    xa = next(p for p in tam.goi("GET", "/api/phien") if p["tu"] == "Tên miền")
    assert all(p["ma"] != xa["ma"] for p in tam.goi("DELETE", "/api/phien/" + xa["ma"]))
    assert c.get("/api/hoi-thoai", headers=banh).status_code == 401
    tam.goi("DELETE", "/api/tu-xa")
    assert c.get("/").status_code == 403


MA = "eyJ" + "hIjoiYWJj" * 8


def _cau_hinh(ten: str, cong: int) -> str:
    return '2026 INF Updated to new configuration config="{\\"ingress\\":[{\\"hostname\\":\\"%s\\", \\"service\\":\\"http://localhost:%d\\"}, {\\"service\\":\\"http_status:404\\"}]}" version=3' % (ten, cong)


def test_ten_mien_tro_sai_thi_noi_ro(tam, ngoai):
    ngoai.kich_ban(dong=[_cau_hinh("khac.vidu.com", luot.cong)])
    tam.goi("POST", "/api/tu-xa/mien", 400, ten_mien="khong phai ten mien", ma_duong_ham=MA)
    tam.goi("POST", "/api/tu-xa/mien", 400, ten_mien="zero.vidu.com", ma_duong_ham="dan nham chu khac")
    tam.goi("POST", "/api/tu-xa/mien", ten_mien="zero.vidu.com", ma_duong_ham=MA)
    assert "chưa có tên zero.vidu.com" in doi(tam, "mien", "loi")["loi"]
    ngoai.kich_ban(dong=[_cau_hinh("zero.vidu.com", 7777)])
    tam.goi("POST", "/api/tu-xa/mien")  # mở lại, không phải dán lại mã
    c = doi(tam, "mien", "loi")
    assert "đang trỏ tới http://localhost:7777" in c["loi"] and f"localhost:{luot.cong}" in c["cach_sua"]
    ngoai.kich_ban(dong=["2026 ERR Provided Tunnel token is not valid."], tat=True)
    tam.goi("POST", "/api/tu-xa/mien")
    het = time.time() + 30
    while len(ngoai.da_goi()) < 2 and time.time() < het:  # tắt thì tự mở lại
        time.sleep(0.05)
    assert len(ngoai.da_goi()) >= 2 and "Provided Tunnel token is not valid" in doi(tam, "mien", "loi")["loi"]
    tam.goi("DELETE", "/api/tu-xa/mien")


def test_dia_chi_tam(tam, ngoai):
    ngoai.kich_ban(dong=["2026 INF Requesting new quick Tunnel on https://api.trycloudflare.com", "2026 INF |  https://mot-hai-ba.trycloudflare.com  |", "2026 INF Registered tunnel connection"])
    tam.goi("POST", "/api/tu-xa/mien", tam=True)
    assert doi(tam, "mien", "thong")["url"] == "https://mot-hai-ba.trycloudflare.com"
    assert list(duong.NGOAI) == ["mot-hai-ba.trycloudflare.com"] and ngoai.da_goi()[0]["lenh"][-1] == f"http://127.0.0.1:{luot.cong}"
    tam.goi("DELETE", "/api/tu-xa/mien")
    assert not duong.NGOAI


def test_tailscale(tam, ngoai):
    chay = {"BackendState": "Running", "Self": {"DNSName": "may.mang.ts.net."}}
    ngoai.kich_ban(status={"BackendState": "NeedsLogin"})
    tam.goi("POST", "/api/tu-xa/tailscale")
    assert "chưa đăng nhập" in doi(tam, "tailscale", "loi")["loi"]
    ngoai.kich_ban(status=chay, can_bat=True)
    het = time.time() + 8
    while not (c := doi(tam, "tailscale", "loi"))["bam"] and time.time() < het:
        time.sleep(0.05)
    assert c["bam"][1].startswith("https://login.tailscale.com/")
    # cổng 443 đang có chương trình khác dùng: để nguyên, lấy cổng sau
    ngoai.kich_ban(status=chay, serve={"TCP": {"443": {"HTTPS": True}}, "Web": {"may.mang.ts.net:443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:7777"}}}}})
    assert doi(tam, "tailscale", "thong")["url"] == "https://may.mang.ts.net:8443"
    c, r = ngoai.khach("may.mang.ts.net:8443")
    assert r.status_code == 200 and "Secure" in r.headers["set-cookie"]
    tam.goi("DELETE", "/api/tu-xa/tailscale")
    lenh = [g["lenh"] for g in ngoai.da_goi()]
    assert ["serve", "--bg", "--https=8443", f"http://127.0.0.1:{luot.cong}"] in lenh and lenh[-1] == ["serve", "--https=8443", "off"]
    assert c.get("/").status_code == 403


def test_ma_sau_so(tam, nhi, ngoai):
    assert tu_xa._ma_so("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ", 59 // 30) == "287082"  # ví dụ ở phụ lục B của RFC 6238
    r = nhi.goi("POST", "/api/hai-lop")
    assert r["uri"].startswith("otpauth://totp/Zero:Nhi?secret=" + r["khoa"])
    assert nhi.http.post("/api/hai-lop/bat", json={"ma": "000000x"}).status_code == 400
    assert nhi.goi("GET", "/api/hai-lop") == {"bat": False}
    so = lambda: tu_xa._ma_so(r["khoa"], int(time.time() // 30))
    assert nhi.http.post("/api/hai-lop/bat", json={"ma": so()}).status_code == 200
    ngoai.kich_ban(dong=["https://mot-hai-ba.trycloudflare.com", "Registered tunnel connection"])
    tam.goi("POST", "/api/tu-xa/mien", tam=True)
    doi(tam, "mien", "thong")
    may = "mot-hai-ba.trycloudflare.com"
    assert ngoai.khach(may, "Nhi")[1].status_code == 428
    assert ngoai.khach(may, "Nhi", ma_so="123")[1].status_code == 403
    assert ngoai.khach(may, "Nhi", ma_so=so()[:3] + " " + so()[3:])[1].status_code == 200
    assert ngoai.khach(may, "Tâm")[1].status_code == 200  # người không bật thì không bị hỏi
    assert nhi.http.post("/api/dang-nhap", json={"ten": "Nhi", "mat_khau": "mat khau"}).status_code == 200  # ngồi ở máy chạy Zero thì không cần mã
    nhi.goi("DELETE", "/api/hai-lop")
    assert ngoai.khach(may, "Nhi")[1].status_code == 200
    tam.goi("DELETE", "/api/tu-xa")


def test_gia_ten_may_nay_tu_mang_nha_khong_thanh_may_nay():
    """Ai trong mạng nhà cũng tự ghi được Host: localhost. Máy gọi tới không phải chính máy này thì vẫn là từ ngoài."""
    yc = lambda tu, *them: Request({"type": "http", "headers": [(b"host", b"127.0.0.1:7801"), *them], "client": (tu, 5), "path": "/", "method": "GET", "query_string": b"", "scheme": "http", "server": ("x", 1)})
    assert duong.tu_may_nay(yc("127.0.0.1")) and not duong.tu_may_nay(yc("192.168.1.9"))
    assert not duong.tu_may_nay(yc("127.0.0.1", (b"x-forwarded-for", b"1.2.3.4")))  # đường hầm đặt sai, đổi Host thành localhost


def test_mo_lai_zero_thi_mo_lai_cach_dang_bat(tam, ngoai):
    kho.ghi("", "UPDATE tu_xa SET bat=0")
    assert re.fullmatch(r"[0-9a-f]{16}", httpx.get(tam.http.base_url.join("/api/tu-xa/chao")).json()["dau"])
