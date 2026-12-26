"""Thông báo đẩy: đúng người, đúng loại, chỉ thiết bị đó đọc được; đang ngồi trước trang thì không làm phiền. Máy chủ đẩy ở đây là giả."""
import base64
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from zero import bao, kho
from zero.mang import thong_bao_day as day


def b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def giai64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


class May:
    """Một trình duyệt đã bật thông báo: có khoá riêng, giải được tin gửi cho mình."""

    def __init__(self, hang: "Hang", ten: str):
        self.rieng, self.auth, self.ten, self.hang = ec.generate_private_key(ec.SECP256R1()), b"0123456789abcdef", ten, hang
        self.diem = self.rieng.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        self.dk = {"dich": f"{hang.goc}/{ten}", "p256dh": b64(self.diem), "auth": b64(self.auth)}

    def mo(self, than: bytes) -> dict:
        kdf = lambda muoi, ikm, info, dai: HKDF(hashes.SHA256(), dai, muoi, info).derive(ikm)
        muoi, gui, kin = than[:16], than[21:86], than[86:]
        assert than[16:21] == b"\x00\x00\x10\x00\x41"
        chung = self.rieng.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), gui))
        ikm = kdf(self.auth, chung, b"WebPush: info\0" + self.diem + gui, 32)
        chu = AESGCM(kdf(muoi, ikm, b"Content-Encoding: aes128gcm\0", 16)).decrypt(kdf(muoi, ikm, b"Content-Encoding: nonce\0", 12), kin, None)
        assert chu[-1:] == b"\x02"
        return json.loads(chu[:-1])

    def nhan(self, so: int = 1, doi: float = 15) -> list[dict]:
        """Đợi đủ `so` tin rồi trả về mọi tin đã tới."""
        het = time.time() + doi
        while len(self.hang.tin.get(self.ten, [])) < so and time.time() < het:
            time.sleep(0.02)
        return [self.mo(t) for _, t in self.hang.tin.pop(self.ten, [])]


class Hang:
    """Hãng đẩy giả."""

    def __init__(self):
        self.tin, self.tra, self.may = {}, {}, None
        ta = self

        class Xu(BaseHTTPRequestHandler):
            def do_POST(self):
                than = self.rfile.read(int(self.headers["Content-Length"]))
                ta.tin.setdefault(self.path[1:], []).append((dict(self.headers), than))
                self.send_response(ta.tra.get(self.path[1:], 201))
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *a):
                pass
        self.may = ThreadingHTTPServer(("127.0.0.1", 0), Xu)
        self.goc = f"http://127.0.0.1:{self.may.server_port}"
        threading.Thread(target=self.may.serve_forever, daemon=True).start()


@pytest.fixture(scope="module")
def hang(dia_chi):
    with pytest.MonkeyPatch.context() as m:
        m.setenv("ZERO_DAY_THU", "1")
        m.setattr(day, "DOI_XEM", 0.4)
        m.setattr(day, "THU_LAI", (0, 0.05, 0.05))
        h = Hang()
        yield h
        h.may.shutdown()


def bat(khach, may: May, **them) -> dict | None:
    r = khach.goi("POST", "/api/day", **may.dk, **them)
    return next((t for t in r["ds"] if t["may_nay"]), None)


def test_theo_dung_chuan_ma_hoa(monkeypatch):
    """Ví dụ ở phụ lục A của RFC 8291: cùng khoá, cùng muối thì ra đúng từng byte."""
    tam = ec.derive_private_key(int.from_bytes(giai64("yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw"), "big"), ec.SECP256R1())
    monkeypatch.setattr(day.ec, "generate_private_key", lambda c: tam)
    monkeypatch.setattr(day.os, "urandom", lambda n: giai64("DGv6ra1nlYgDCS1FRnbzlw"))
    ra = day.goi_kin(b"When I grow up, I want to be a watermelon", "BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4", "BTBZMqHH6r4Tts7J_aSIgg")
    assert b64(ra) == ("DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4M"
                       "qgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN")


def test_bat_va_gui_thu(vao, hang):
    khach, may = vao("Tâm"), May(hang, "dt1")
    assert khach.goi("GET", "/api/day")["ds"] == [] or not any(t["may_nay"] for t in khach.goi("GET", "/api/day")["ds"])
    t = bat(khach, may)
    assert t["loai"] == ["viec", "bam", "nhac", "tra_loi"] and not t["kin"]
    khach.goi("POST", f"/api/day/{t['ma']}/thu")
    dau, than = hang.tin["dt1"][0]
    assert may.mo(than)["tieu_de"] == "Thông báo của Zero đã tới" and dau["TTL"] and dau["Content-Encoding"] == "aes128gcm"
    giay, khoa = dau["Authorization"].removeprefix("vapid t=").split(", k=")
    dau_, than_, ky = giay.split(".")
    ky = giai64(ky)
    ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), giai64(khoa)).verify(
        encode_dss_signature(int.from_bytes(ky[:32], "big"), int.from_bytes(ky[32:], "big")), f"{dau_}.{than_}".encode(), ec.ECDSA(hashes.SHA256()))
    noi_dung = json.loads(giai64(than_))
    assert khoa == khach.goi("GET", "/api/day")["khoa"] and noi_dung["aud"] == hang.goc and time.time() < noi_dung["exp"] < time.time() + 86400
    khach.goi("DELETE", "/api/day/" + t["ma"])
    hang.tin.clear()


def test_tra_loi_xong_luc_da_roi_trang(vao, hang):
    khach, may = vao("Tâm"), May(hang, "dt2")
    t = bat(khach, may)
    ht = khach.goi("POST", "/api/hoi-thoai")["ma"]
    tin = khach.hoi("noi **Tổng** là [bảng](a.xlsx) 5 triệu", ht)
    ra = may.nhan()
    assert len(ra) == 1 and ra[0]["chu"] == "Tổng là bảng 5 triệu" and ra[0]["di"] == f"#/tro-chuyen/{ht}/{tin['ma']}" and ra[0]["nao"]
    khach.hoi("noi câu hai", ht)
    for _ in range(10):  # trang còn mở trước mặt thì cứ vài giây lại hỏi chuông
        khach.goi("GET", "/api/bao")
        time.sleep(0.1)
    assert not hang.tin.get("dt2")
    khach.hoi("noi câu ba", ht)
    khach.http.get("/api/bao", headers={"X-An": "1"})  # thẻ trình duyệt đang bị che
    assert len(may.nhan()) == 1
    khach.goi("PATCH", "/api/day/" + t["ma"], kin=True)
    khach.hoi("noi chuyện riêng", ht)
    kin = may.nhan()[0]
    assert (kin["tieu_de"], kin["chu"]) == ("Zero", "Zero đã trả lời")
    khach.goi("PATCH", "/api/day/" + t["ma"], loai=["nhac"])
    khach.hoi("noi câu bốn", ht)
    time.sleep(0.8)
    assert not hang.tin.get("dt2")
    khach.goi("DELETE", "/api/day/" + t["ma"])


def test_the_can_bam_va_chuong(vao, nhi, hang):
    khach, may, cua_nhi = vao("Tâm"), May(hang, "dt3"), May(hang, "nhi")
    t, t2 = bat(khach, may), bat(nhi, cua_nhi)
    toi = khach.goi("GET", "/api/toi")
    nao, nguoi = toi["bo_nao"][0]["ma"], toi["nguoi"]["ma"]
    bao.gui(nao, nguoi, "nhac", "Nhắc: uống nước", "Đứng dậy đi lại", viec="v1")
    assert may.nhan()[0] | {"nhan": ""} == {"tieu_de": "Nhắc: uống nước", "chu": "Đứng dậy đi lại", "di": "#/viec/v1", "nao": nao, "nhan": "", "giu": True}
    ma_tin = khach.gui('zero xin_phep {"viec": "Gửi báo giá cho khách", "noi_dung": "x"}')[1]
    the = may.nhan()[0]
    assert the["tieu_de"] == "Zero đang chờ bấm Đồng ý" and "Gửi báo giá" in the["chu"]
    khach.nghe(ma_tin, bam=False)
    may.nhan()
    assert not hang.tin.get("nhi")  # thông báo của người này không sang máy người khác
    nhi.goi("PATCH", "/api/day/" + t["ma"], 404, kin=True)
    khach.goi("DELETE", "/api/day/" + t["ma"]), nhi.goi("DELETE", "/api/day/" + t2["ma"])


def test_viec_bi_bam_khong_cung_day_duoc_nhu_moi_loai_chuong(vao, hang):
    """Loại chuông nào cũng ra được tới thiết bị. Sót một loại là lượt báo đó vỡ ngang, việc không báo tiếp về chat và Telegram."""
    khach, may = vao("Tâm"), May(hang, "dt-loai")
    t, toi = bat(khach, may), khach.goi("GET", "/api/toi")
    for loai in bao.LOAI:
        bao.gui(toi["bo_nao"][0]["ma"], toi["nguoi"]["ma"], loai, f"Chuông {loai}", "Lý do", viec="v1")
    ra = {x["tieu_de"]: x for x in may.nhan(len(bao.LOAI))}
    assert set(ra) == {f"Chuông {loai}" for loai in bao.LOAI} and ra["Chuông chua_lam"]["di"] == "#/viec/v1"
    khach.goi("DELETE", "/api/day/" + t["ma"])


def test_dang_xuat_dang_nhap_lai_va_tat_tu_xa(vao, hang):
    khach, may, khac = vao("Tâm"), May(hang, "dt4"), vao("Tâm")
    t = bat(khach, may)
    khach.goi("PATCH", "/api/day/" + t["ma"], loai=["nhac"])
    toi = khach.goi("GET", "/api/toi")
    nhac = lambda: bao.gui(toi["bo_nao"][0]["ma"], toi["nguoi"]["ma"], "nhac", "Nhắc", "x", viec="v")
    khach.goi("POST", "/api/dang-xuat")
    nhac()
    time.sleep(0.4)
    assert not hang.tin.get("dt4")
    khach.goi("POST", "/api/dang-nhap", ten="Tâm", mat_khau="mat khau")
    assert bat(khach, may, noi_lai=True)["loai"] == ["nhac"]
    nhac()
    assert len(may.nhan()) == 1
    khac.goi("DELETE", "/api/day/" + t["ma"])
    assert bat(khach, may, noi_lai=True) is None  # đã tắt từ máy khác thì trang mở lại không tự bật


def test_thiet_bi_go_ung_dung_va_hang_day_hong(vao, hang):
    khach, may = vao("Tâm"), May(hang, "dt5")
    t = bat(khach, may)
    hang.tra["dt5"] = 503
    assert "503" in khach.goi("POST", f"/api/day/{t['ma']}/thu", 502)["loi"] and len(hang.tin["dt5"]) == 3  # hãng đẩy bận thì thử lại
    assert "503" in next(x for x in khach.goi("GET", "/api/day")["ds"] if x["may_nay"])["loi"]
    hang.tra["dt5"] = 410
    khach.goi("POST", f"/api/day/{t['ma']}/thu", 502)
    assert not any(x["may_nay"] for x in khach.goi("GET", "/api/day")["ds"])


def test_cai_duoc_nhu_ung_dung(vao, tam, dia_chi):
    khach = vao("Tâm")
    tho = khach.http.get("/sw.js")
    assert tho.headers["content-type"].startswith("text/javascript") and tho.headers["cache-control"] == "no-cache"
    m = khach.http.get("/web/manifest.json").json()
    for b in m["icons"]:
        anh = khach.http.get(b["src"]).content
        assert f"{int.from_bytes(anh[16:20], 'big')}x{int.from_bytes(anh[20:24], 'big')}" == b["sizes"]
    assert '/web/manifest.json"' in khach.http.get("/").text and khach.goi("GET", "/api/ban")["ban"] == day._dau_ban()


def test_ten_may():
    class Yc:
        headers = {}
    for ua, ten in (("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1", "Safari trên iPhone"),
                    ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36", "Chrome trên Android"),
                    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0", "Edge trên Windows")):
        Yc.headers = {"user-agent": ua}
        assert day.ten_may(Yc) == ten
