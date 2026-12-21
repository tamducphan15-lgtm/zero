"""Lát 1.10, phiên 1.10b: khung hai cổng (bước 2, 3, 5, 8; bài T1.25; gạch 9h phần mã một lần).

- Hai ứng dụng riêng, mỗi cổng một đối tượng; cổng nào đóng dấu cổng đó vào yêu cầu.
- Tại máy = vào cổng tại máy VÀ có dấu đổi từ mã dùng một lần (mã xin bằng chìa tại máy, sống 60 giây, dùng một lần).
  Qua cổng ngoài thì không bao giờ là tại máy, dù địa chỉ là 127.0.0.1, dù giả tiêu đề, giả tên máy, hay mang dấu.
- Kiểm `Origin`, `Host` cho mọi yêu cầu ghi và mọi WebSocket (mã 30.24).
- Một bài chạy hai cổng thật trên cổng trống ngẫu nhiên: mã một lần và dấu không nằm trong log truy cập.
Mọi dữ liệu ở `tmp_path`; chìa trong bài là chìa bịa."""

import logging
import threading
import time
from types import SimpleNamespace

import pytest

from dung.phu import bai


CHIA = b"chia-bia-cua-bai-khong-phai-chia-that"
TM, NG = "http://127.0.0.1:45001", "http://127.0.0.1:45002"  # chỉ là chữ ở tiêu đề Host của khách thử, không mở cổng
NOI_TM = "ws://127.0.0.1:45001/thu/noi"  # khách thử nối WebSocket phải đưa đủ địa chỉ, không thì Host là tên giả của nó
PHAN_THU = '''from starlette.requests import Request
from starlette.websockets import WebSocket
from may_chu.khung.khai import Duong
from may_chu.khung.ung_dung import dau_hieu

DA_GHI, DA_NOI = [], []


async def ai(request: Request):
    d = dau_hieu(request, "dinh-danh-bia")
    return {"cong": d.cong, "co_chia": d.co_chia_tai_may}


async def chi_tai_may(request: Request):
    return {"duoc": True}


async def ghi(request: Request):
    DA_GHI.append(1)
    return {"ghi": len(DA_GHI)}


async def noi(ws: WebSocket):
    DA_NOI.append(1)
    await ws.accept()
    await ws.send_json({"cong": ws.state.cong})
    await ws.close()


DUONG = [Duong("GET", "/thu/ai", ai, ai_duoc_vao="ai_cung_duoc"),
         Duong("GET", "/thu/chi-tai-may", chi_tai_may, ai_duoc_vao="tai_may"),
         Duong("POST", "/thu/ghi", ghi, ai_duoc_vao="ai_cung_duoc"),
         Duong("WS", "/thu/noi", noi, ai_duoc_vao="ai_cung_duoc")]
'''


@pytest.fixture
def khung(tmp_path):
    """Hai ứng dụng trên một lối mở tại máy có đồng hồ bịa và hàm tra tiến trình bịa; không mở cổng nào."""
    from starlette.testclient import TestClient

    from loi.may_chu.mo_tai_may import LoiMoTaiMay, chung
    from may_chu.khung.khai import gom_bang
    from may_chu.khung.ung_dung import Khung, dung_hai_ung_dung

    (tmp_path / "duong" / "thu").mkdir(parents=True)
    (tmp_path / "duong" / "thu" / "duong.py").write_text(PHAN_THU, encoding="utf-8")
    k = SimpleNamespace(gio=1_800_000_000_000, tra=[True])
    k.loi_mo = LoiMoTaiMay(CHIA, gio=lambda: k.gio)
    loi = SimpleNamespace(tinh_trang=lambda: SimpleNamespace(co_chu=False, so_vet_lanh=None))
    k.ung = dung_hai_ung_dung(Khung(loi, k.loi_mo), gom_bang(tmp_path / "duong"), ten_mien=("zero.bia.example",))
    k.tm = TestClient(k.ung["tai_may"], base_url=TM)
    k.ng = TestClient(k.ung["ngoai"], base_url=NG)

    def xin(khach=None, luc=None, chia=CHIA):
        luc = k.gio if luc is None else luc
        return (khach or k.tm).post("/tai-may/xin-ma", json={"luc": luc, "chung": chung(chia, luc)})

    def lay_dau() -> str:
        from loi.may_chu.mo_tai_may import TEN_DAU

        tl = k.tm.post("/tai-may/doi-ma", json={"ma": xin().json()["ma"]})
        assert tl.status_code == 200
        return tl.cookies[TEN_DAU]

    k.xin, k.lay_dau = xin, lay_dau
    return k


def _mang_dau(dau: str) -> dict:
    from loi.may_chu.mo_tai_may import TEN_DAU

    return {"Cookie": f"{TEN_DAU}={dau}"}


# ---------- bước 2: hai cổng ----------


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[61], nguyen_ly=["P6"])
def test_hai_ung_dung_rieng_moi_cong_dong_dau_cong_cua_no(khung):
    assert khung.ung["tai_may"] is not khung.ung["ngoai"]
    assert khung.tm.get("/song").json() == {"song": True, "cong": "tai_may", "tai_may": False}
    assert khung.ng.get("/song").json() == {"song": True, "cong": "ngoai", "tai_may": False}
    for khach in (khung.tm, khung.ng):
        trang = khach.get("/")
        assert trang.status_code == 200 and "Zero đang sống" in trang.text
    # Lối mở tại máy chỉ có ở cổng tại máy.
    assert khung.tm.get("/tai-may/vao").status_code == 200
    for duong in ("/tai-may/vao", "/tai-may/xin-ma", "/tai-may/doi-ma"):
        assert khung.ng.get(duong).status_code == 404 and khung.ng.post(duong, json={}).status_code == 404
    assert khung.tm.get("/docs").status_code == 404 and khung.tm.get("/openapi.json").status_code == 404


# ---------- bước 3: chìa tại máy, mã một lần, dấu ----------


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[61, 83], nguyen_ly=["P6"])
def test_doi_ma_mot_lan_lay_dau_roi_moi_la_tai_may(khung):
    from loi.may_chu.mo_tai_may import TEN_DAU

    assert khung.tm.get("/thu/chi-tai-may").status_code == 403, "vào cổng tại máy mà không có dấu thì như cổng ngoài"
    assert khung.tm.get("/thu/ai").json() == {"cong": "tai_may", "co_chia": False}
    tl = khung.tm.post("/tai-may/doi-ma", json={"ma": khung.xin().json()["ma"]})
    dat = tl.headers["set-cookie"].lower()
    assert TEN_DAU in dat and "httponly" in dat and "samesite=strict" in dat
    assert khung.tm.get("/song").json()["tai_may"] is True
    assert khung.tm.get("/thu/chi-tai-may").json() == {"duoc": True}
    assert khung.tm.get("/thu/ai").json() == {"cong": "tai_may", "co_chia": True}
    assert "tại máy" in khung.tm.get("/").text


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[61, 83], nguyen_ly=["P6"])
def test_vao_cong_ngoai_khong_bao_gio_la_tai_may_du_gia_dia_chi_tieu_de_ten_may_hay_mang_dau(khung):
    dau = khung.lay_dau()
    assert khung.loi_mo.co_dau(dau, "tai_may") and not khung.loi_mo.co_dau(dau, "ngoai")
    gia = {"X-Forwarded-For": "127.0.0.1", "X-Real-IP": "127.0.0.1", "Forwarded": "for=127.0.0.1;host=127.0.0.1:45001",
           "X-Forwarded-Host": "127.0.0.1:45001", "X-Zero-Tai-May": "1", **_mang_dau(dau)}
    assert khung.ng.get("/song", headers=gia).json() == {"song": True, "cong": "ngoai", "tai_may": False}
    assert khung.ng.get("/thu/ai", headers=gia).json() == {"cong": "ngoai", "co_chia": False}
    assert khung.ng.get("/thu/chi-tai-may", headers=gia).status_code == 403
    assert "tại máy" not in khung.ng.get("/", headers=gia).text
    # Giả tên máy: Host của cổng tại máy gửi vào cổng ngoài bị từ chối ngay ở khung.
    assert khung.ng.get("/thu/chi-tai-may", headers={**gia, "Host": "127.0.0.1:45001"}).status_code == 400
    # Cổng ngoài không xin được mã, không đổi được mã, kể cả gọi thẳng lối mở.
    khung.gio += 1
    assert khung.loi_mo.xin_ma(khung.gio, _chung(khung.gio), "ngoai") is None
    ma = khung.xin().json()["ma"]
    assert khung.loi_mo.doi_ma(ma, "ngoai") is None
    assert khung.loi_mo.doi_ma(ma, "tai_may") is not None, "lần thử ở cổng ngoài không làm mất mã của người tại máy"


def _chung(luc, chia=CHIA):
    from loi.may_chu.mo_tai_may import chung

    return chung(chia, luc)


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[61], nguyen_ly=["P6", "P8"])
def test_ma_da_dung_ma_qua_60_giay_chia_sai_gio_lech_hay_chung_gui_lai_deu_khong_duoc(khung):
    # Mã đã dùng.
    ma = khung.xin().json()["ma"]
    assert khung.tm.post("/tai-may/doi-ma", json={"ma": ma}).status_code == 200
    khung.tm.cookies.clear()
    assert khung.tm.post("/tai-may/doi-ma", json={"ma": ma}).status_code == 403
    assert khung.tm.get("/song").json()["tai_may"] is False
    # Mã quá 60 giây.
    khung.gio += 1000
    ma = khung.xin().json()["ma"]
    khung.gio += 60_001
    assert khung.tm.post("/tai-may/doi-ma", json={"ma": ma}).status_code == 403
    # Mã bịa, thân hỏng.
    for than in ({"ma": "ma-bia"}, {"ma": None}, {"ma": 5}, {}, []):
        assert khung.tm.post("/tai-may/doi-ma", json=than).status_code == 403
    assert khung.tm.post("/tai-may/doi-ma", content=b"khong phai json").status_code == 403
    # Không có chìa, chìa sai, giờ lệch quá 60 giây, thân hỏng: không xin được mã.
    assert khung.xin(chia=b"chia-khac").status_code == 403
    assert khung.xin(luc=khung.gio - 60_001).status_code == 403 and khung.xin(luc=khung.gio + 60_001).status_code == 403
    for than in ({}, {"luc": "x", "chung": "y"}, {"luc": khung.gio, "chung": "é"}, {"luc": True, "chung": _chung(1)}, []):
        assert khung.tm.post("/tai-may/xin-ma", json=than).status_code == 403
    # Một lời chứng chỉ xin được một mã.
    khung.gio += 5
    assert khung.xin().status_code == 200 and khung.xin().status_code == 403
    # Dấu bịa.
    assert khung.tm.get("/song", headers=_mang_dau("dau-bia")).json()["tai_may"] is False


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[219], nguyen_ly=["P6"])
def test_ham_tra_tien_trinh_noi_khong_hay_khong_tra_duoc_thi_khong_bao_gio_la_tai_may(khung):
    """Bước 8, bản gọn: lối mở có chỗ cắm hàm tra tiến trình sở hữu kết nối. Hàm nói không (tiến trình con của Zero),
    trả trống hay hỏng (không tra được) thì kết nối đó không xin được mã, không đổi được mã, dấu đang có không dùng
    được. Hàm tra thật trên Windows là dòng hoãn của phiên."""
    from loi.may_chu.mo_tai_may import LoiMoTaiMay

    da_tra = []

    def tra(cong_nguon):
        da_tra.append(cong_nguon)
        if isinstance(khung.tra[0], Exception):
            raise khung.tra[0]
        return khung.tra[0]

    khung.ung["tai_may"].state.khung.mo_tai_may = khung.loi_mo = LoiMoTaiMay(CHIA, gio=lambda: khung.gio,
                                                                         xet_tien_trinh=tra)
    dau = khung.lay_dau()
    assert da_tra and all(isinstance(c, int) for c in da_tra), "hàm tra nhận cổng nguồn của kết nối"
    assert khung.tm.get("/song").json()["tai_may"] is True
    khung.gio += 1
    ma = khung.xin().json()["ma"]
    for xau in (False, None, "co", 1, OSError("không tra được")):
        khung.tra[0] = xau
        khung.gio += 1
        assert khung.tm.get("/song").json()["tai_may"] is False
        assert khung.tm.get("/thu/chi-tai-may").status_code == 403
        assert khung.xin().status_code == 403
        assert khung.tm.post("/tai-may/doi-ma", json={"ma": ma}).status_code == 403
        assert not khung.loi_mo.co_dau(dau, "tai_may", 50000)
    khung.tra[0] = True
    assert khung.tm.get("/song").json()["tai_may"] is True


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[219], nguyen_ly=["P6"])
def test_chia_tai_may_tao_luc_cai_dat_quyen_hep_va_quyen_cho_them_ai_thi_loi_khong_khoi_dong(may, monkeypatch):
    from loi.kho import quyen_tep
    from loi.may_chu import khoi_dong, mo_tai_may

    may.cai()
    tep = may.goc / "khoa_tai_may"
    chia = tep.read_bytes()
    assert len(chia) == 32
    chu, cac_quyen = quyen_tep.doc_chu_va_quyen(tep)
    toi = quyen_tep.tai_khoan_chay_loi()
    assert not quyen_tep.chu_la(chu, toi) and not quyen_tep.nguoi_la(cac_quyen, toi)
    noi = khoi_dong.dung_noi(may.goc, may.chia)
    assert mo_tai_may.chia_tai_may(noi) == chia and tep.read_bytes() == chia, "đã có thì không tạo lại"
    that = quyen_tep.doc_chu_va_quyen

    def doc_rong(duong):  # GÁN ĐÈ CỦA BÀI: coi như tệp chìa tại máy bị cho thêm nhóm "mọi người"
        chu, cac = that(duong)
        return (chu, (*cac, quyen_tep.Quyen("S-1-1-0", True, 1))) if duong == tep else (chu, cac)

    monkeypatch.setattr(quyen_tep, "doc_chu_va_quyen", doc_rong)
    with pytest.raises(khoi_dong.DungKhoiDong) as e:
        mo_tai_may.chia_tai_may(noi)
    assert "khoa_tai_may" in str(e.value) and "S-1-1-0" in str(e.value)
    loi_in, da_mo = [], []
    assert khoi_dong.chay(may.goc, may.chia, in_ra=loi_in.append, cong=(0, 0), da_mo=da_mo.append) == 2
    assert da_mo == [] and any("ZERO KHÔNG KHỞI ĐỘNG" in d for d in loi_in)
    assert tep.read_bytes() == chia, "lõi không tự sửa, không tạo lại chìa"


# ---------- bước 5: Origin, Host ----------


@bai("T1.25", lat="1.10", ma=["30.24"], cau=[], nguyen_ly=["P6"])
def test_yeu_cau_ghi_co_origin_cheo_bi_403_cung_goc_va_khong_origin_thi_duoc(khung):
    import sys

    da_ghi = next(m for t, m in sys.modules.items() if t.endswith("zero_duong_thu")).DA_GHI
    da_ghi.clear()
    for goc in ("http://trang-la.example", "https://127.0.0.1:45001", "http://127.0.0.1:3000", "http://localhost:45001",
                "http://127.0.0.1", "null", "http://127.0.0.1:45001/x", "khong-phai-goc", "http://127.0.0.1:45002"):
        assert khung.tm.post("/thu/ghi", headers={"Origin": goc}).status_code == 403, goc
        assert khung.tm.post("/tai-may/xin-ma", json={"luc": khung.gio, "chung": _chung(khung.gio)},
                             headers={"Origin": goc}).status_code == 403
    assert da_ghi == []
    assert khung.tm.post("/thu/ghi", headers={"Origin": "http://127.0.0.1:45001"}).status_code == 200
    assert khung.tm.post("/thu/ghi").status_code == 200, "công cụ dòng lệnh không gửi Origin"
    assert khung.ng.post("/thu/ghi", headers={"Origin": "http://127.0.0.1:45002"}).status_code == 200
    # Đọc thì không xét Origin (trang khác không đọc được câu trả lời).
    assert khung.tm.get("/song", headers={"Origin": "http://trang-la.example"}).status_code == 200
    # Tên miền anh khai chỉ có ở cổng ngoài.
    ten = {"Host": "zero.bia.example"}
    assert khung.ng.post("/thu/ghi", headers={**ten, "Origin": "https://zero.bia.example"}).status_code == 200
    assert khung.ng.post("/thu/ghi", headers={**ten, "Origin": "https://khac.bia.example"}).status_code == 403
    assert khung.ng.post("/thu/ghi", headers={**ten, "Origin": "http://zero.bia.example"}).status_code == 403
    assert khung.tm.get("/song", headers=ten).status_code == 400


@bai("T1.25", lat="1.10", ma=["30.24"], cau=[], nguyen_ly=["P6"])
@pytest.mark.parametrize("ten", ["trang-la.example", "127.0.0.1:3000", "127.0.0.1", "localhost:45002", "127.0.0.1:45001@x",
                                 "a/b", "x y", "", "[::1]:45001", "127.0.0.1:45001:1", "zero.bia.example.x"])
def test_host_meo_hay_ten_la_bi_400_o_moi_duong_ke_ca_doc(khung, ten):
    assert khung.tm.get("/song", headers={"Host": ten}).status_code == 400
    assert khung.tm.post("/thu/ghi", headers={"Host": ten}).status_code == 400
    assert khung.tm.get("/song", headers={"Host": "localhost:45001"}).status_code == 200


@bai("T1.25", lat="1.10", ma=["30.24"], cau=[], nguyen_ly=["P6"])
def test_websocket_co_origin_cheo_hay_host_la_bi_chan_truoc_khi_vao_ham(khung):
    import sys

    from starlette.websockets import WebSocketDisconnect

    da_noi = next(m for t, m in sys.modules.items() if t.endswith("zero_duong_thu")).DA_NOI
    da_noi.clear()
    for tieu_de in ({"Origin": "http://trang-la.example"}, {"Origin": "http://127.0.0.1:3000"}, {"Origin": "null"},
                    {"Host": "trang-la.example"}, {"Host": "127.0.0.1:45002"}):
        with pytest.raises(WebSocketDisconnect):
            with khung.tm.websocket_connect(NOI_TM, headers=tieu_de) as ws:
                ws.receive_json()
    assert da_noi == []
    with khung.tm.websocket_connect(NOI_TM, headers={"Origin": "http://127.0.0.1:45001"}) as ws:
        assert ws.receive_json() == {"cong": "tai_may"}
    with khung.ng.websocket_connect("ws://127.0.0.1:45002/thu/noi") as ws:
        assert ws.receive_json() == {"cong": "ngoai"}
    assert len(da_noi) == 2


# ---------- chạy thật: lệnh chạy đứng chờ ở hai cổng, lệnh mở, log truy cập ----------


@pytest.mark.cham  # phiên 1.11b: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.25", lat="1.10", ma=["35.73"], cau=[61, 83], nguyen_ly=["P6"])
def test_lenh_chay_dung_cho_that_o_hai_cong_lenh_mo_doi_duoc_dau_va_ma_khong_nam_trong_log_truy_cap(may):
    import socket

    import httpx

    from loi.may_chu import khoi_dong, mo_tai_may

    may.cai()
    dong, loi_in, giu, ket, san = [], [], [], [], threading.Event()

    class Hung(logging.Handler):
        def emit(self, record):
            dong.append(record.getMessage())

    hung = Hung()
    for ten in ("uvicorn.access", "uvicorn.error"):
        logging.getLogger(ten).addHandler(hung)

    def da_mo(m):
        giu.append(m)
        san.set()

    luong = threading.Thread(daemon=True, target=lambda: ket.append(
        khoi_dong.chay(may.goc, may.chia, in_ra=loi_in.append, cong=(0, 0), da_mo=da_mo)))
    luong.start()
    try:
        assert san.wait(30), loi_in
        m = giu[0]
        han = time.monotonic() + 20
        while not m.san_sang() and time.monotonic() < han:
            time.sleep(0.02)
        assert m.san_sang()
        tm, ng = m.cong["tai_may"], m.cong["ngoai"]
        assert tm != ng and 7777 not in (tm, ng)
        dia_chi = []
        assert mo_tai_may.mo(may.goc, may.chia, in_ra=loi_in.append, cong=tm, mo_trinh_duyet=dia_chi.append) == 0
        assert dia_chi[0].startswith(f"http://127.0.0.1:{tm}/tai-may/vao#ma=")
        ma = dia_chi[0].split("#ma=")[1]
        with httpx.Client(trust_env=False, timeout=10) as k:
            assert k.get(f"http://127.0.0.1:{tm}/song").json() == {"song": True, "cong": "tai_may", "tai_may": False}
            assert k.get(f"http://127.0.0.1:{ng}/song").json() == {"song": True, "cong": "ngoai", "tai_may": False}
            assert "Zero đang sống" in k.get(f"http://127.0.0.1:{tm}/tai-may/vao").text
            tl = k.post(f"http://127.0.0.1:{tm}/tai-may/doi-ma", json={"ma": ma},
                        headers={"Origin": f"http://127.0.0.1:{tm}"})
            assert tl.status_code == 200
            dau = tl.cookies[mo_tai_may.TEN_DAU]
            mang = {"Cookie": f"{mo_tai_may.TEN_DAU}={dau}"}
            assert k.get(f"http://127.0.0.1:{tm}/song", headers=mang).json()["tai_may"] is True
            assert k.get(f"http://127.0.0.1:{ng}/song", headers=mang).json()["tai_may"] is False
            assert "Chưa có Chủ" in k.get(f"http://127.0.0.1:{tm}/", headers=mang).text
            assert k.post(f"http://127.0.0.1:{tm}/tai-may/doi-ma", json={"ma": ma}).status_code == 403
        # Lệnh mở trỏ vào cổng ngoài thì không xin được mã: nói rõ, không mở trình duyệt.
        assert mo_tai_may.mo(may.goc, may.chia, in_ra=loi_in.append, cong=ng, mo_trinh_duyet=dia_chi.append) == 2
        assert len(dia_chi) == 1 and any("KHÔNG MỞ ĐƯỢC ZERO" in d for d in loi_in)
        ca = "\n".join(dong)
        assert "/tai-may/doi-ma" in ca and "/song" in ca, "log truy cập có chạy"
        assert ma not in ca and dau not in ca and ma not in "\n".join(loi_in)
    finally:
        for m in giu:
            m.dung()
        luong.join(20)
        for ten in ("uvicorn.access", "uvicorn.error"):
            logging.getLogger(ten).removeHandler(hung)
    assert not luong.is_alive() and ket == [0]
    for cong in (tm, ng):  # hai cổng đã nhả: chiếm lại được ngay
        thu = socket.socket()
        try:
            thu.bind(("127.0.0.1", cong))
        finally:
            thu.close()
