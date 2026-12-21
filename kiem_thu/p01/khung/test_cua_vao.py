"""Lát 1.10, phiên 1.10c: cửa vào của lõi (gạch 9e, 9f, 9j, 9k; bước 7; bài 10d, 10g, 10i; bài T1.2).

- Một yêu cầu tới hai cổng thành người đã niêm dấu, hoặc "chưa mở", ở đúng một chỗ: `loi\\may_chu\\cua_vao.py`.
- Cửa nào cũng xử đủ `ChuaMo`, `CanChonBoNao`, `ChuaThayBaoXem`, `KhongBietLaAi`; người lạ và người chưa được mở nhận
  cùng một câu.
- Giới hạn nhịp đặt trước lời gọi nhận diện; không mã phiên đúng khuôn thì không gọi, không ghi dòng nào.
- Không giữ ngữ cảnh qua lượt: mỗi yêu cầu, mỗi tin WebSocket là một lượt, nhận diện lại.
- Sổ vết của bộ não mở cho từng lượt bằng chính ngữ cảnh của người của lượt đó, đóng khi lượt xong.
- T1.2: đổi tên bộ não ở địa chỉ, thân, tiêu đề, ở mọi đường của bảng khai: không đọc ra một chữ của bộ não khác.
- Một bài chạy máy chủ thật trên cổng trống ngẫu nhiên và nối WebSocket thật.
Bài chạy ứng dụng ngay trong luồng của bài (kết nối kho chỉ dùng được ở luồng đã mở nó). Mọi dữ liệu ở `tmp_path`;
tên người, mã phiên, chìa đều bịa."""

import asyncio
import dataclasses
import json
import re
import sys
import threading
import time
import types
from types import SimpleNamespace

import httpx
import pytest

from dung.phu import bai
from kiem_thu.p01.khung.conftest import hoi
from kiem_thu.p01.nguoi.conftest import T0, dau, gan_de_ngan_da_xong, gieo, so_dong_vet, tai_may
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import DONG_BAO_XEM, NguCanhNguoi

# NHÃN TẠM của phiên 1.10c, giống hệt phiên 1.10a, 1.10b (xem bàn giao 1.10c, bảng nhãn). Nhãn thật của từng bài ghi
# ở lời chú ngay trên bài. Phiên 1.10d đổi dòng dưới và mã bài ở từng dòng `@bai`.
NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])

CHIA = b"chia-bia-cua-bai-khong-phai-chia-that"
CONG = {"tai_may": 45001, "ngoai": 45002}  # chỉ là chữ ở tiêu đề Host của khách thử, không mở cổng
CHU_CUA_B = "CHU-RIENG-CUA-BO-NAO-B-7f3a91"
PHAN_THU = '''from starlette.requests import Request
from starlette.websockets import WebSocket
from loi.nguoi.xem import ThuXem
from may_chu.khung.khai import Duong
from may_chu.khung.ung_dung import luot_cua, luot_cua_tin

GHI_CHU, DA_MO = {}, []


def _tra(luot):
    ng = luot.nguoi()
    return {"nguoi": ng.nguoi, "cap": ng.cap, "bo_nao": ng.bo_nao, "tai_may": ng.tai_may,
            "ghi_chu": GHI_CHU.get(ng.bo_nao)}


async def ghi_chu(request: Request):
    return _tra(luot_cua(request))


async def ghi_chu_theo(request: Request, bo_nao: str):
    return _tra(luot_cua(request))


async def ghi(request: Request):
    await request.json()
    return _tra(luot_cua(request))


async def chi_chu(request: Request):
    return _tra(luot_cua(request))


async def mo_so(request: Request):
    luot = luot_cua(request)
    luot.so_vet()
    return {"mo": True}


async def xem(request: Request, cua_ai: str):
    luot = luot_cua(request)
    ng = luot.nguoi()
    luot.quyen_xem().mo_xem(ng, ThuXem(loai="chat", bo_nao=ng.bo_nao, cua_ai=cua_ai), luot.luc)
    return {"xem": True}


async def noi(ws: WebSocket):
    await ws.accept()
    while True:
        tin = await ws.receive_json()
        with await luot_cua_tin(ws, tin) as luot:
            await ws.send_json(_tra(luot))


DUONG = [Duong("GET", "/thu/ghi-chu", ghi_chu, ai_duoc_vao="da_dang_nhap"),
         Duong("GET", "/thu/bo-nao/{bo_nao}/ghi-chu", ghi_chu_theo, ai_duoc_vao="da_dang_nhap"),
         Duong("POST", "/thu/ghi", ghi, ai_duoc_vao=("quan_ly", "chu", "thanh_vien")),
         Duong("GET", "/thu/chi-chu", chi_chu, ai_duoc_vao="chu"),
         Duong("POST", "/thu/mo-so", mo_so, ai_duoc_vao="da_dang_nhap"),
         Duong("GET", "/thu/xem/{cua_ai}", xem, ai_duoc_vao=("quan_ly", "chu")),
         Duong("WS", "/thu/noi", noi, ai_duoc_vao="da_dang_nhap")]
'''


def ma_phien(ten: str) -> str:
    """Mã phiên bịa đúng khuôn của cửa web: 43 chữ như `secrets.token_urlsafe(32)`."""
    return (ten + "-" + "x" * 43)[:43]


@pytest.fixture
def tg(may, tmp_path):
    """Một máy trong `tmp_path` có cửa vào thật trên Sổ người thật, hai ứng dụng của khung, và một phần thử."""
    (tmp_path / "duong" / "thu").mkdir(parents=True)
    (tmp_path / "duong" / "thu" / "duong.py").write_text(PHAN_THU, encoding="utf-8")
    k = SimpleNamespace(may=may, gio=T0 + 1000, chu=None)

    def dung(co_chu=True, da_thay=True, tran=None):
        from loi.may_chu.cua_vao import CuaVao
        from loi.may_chu.mo_tai_may import LoiMoTaiMay
        from may_chu.khung.khai import gom_bang
        from may_chu.khung.ung_dung import Khung, cua_vao_web, dung_hai_ung_dung

        may.cai()
        k.loi = may.chay()
        if co_chu:
            k.chu, k.a = k.loi.dung_chu("Chủ thử", "Bộ não A", tai_may("lan-dau"), T0)
            k.dang_nhap = may.duoc_trao[0]
            k.dang_nhap.mo_phien(k.chu, tai_may(ma_phien("chu")), "máy nhà", T0)  # gạch 9e: bài tự mở phiên
            if da_thay:
                k.loi.so._da_thay(k.chu, T0)
        k.so = k.loi.so
        k.cua = CuaVao(k.loi, gio=lambda: k.gio) if tran is None else CuaVao(k.loi, gio=lambda: k.gio, tran=tran)
        k.bang = {**gom_bang(), **gom_bang(tmp_path / "duong")}  # đường thật của máy chủ cộng phần thử
        k.ung = dung_hai_ung_dung(Khung(k.loi, LoiMoTaiMay(CHIA, gio=lambda: k.gio), cua_vao_web(k.cua)), k.bang)
        k.thu = sys.modules["zero_duong_thu"]
        return k

    def them(ten, cap, bo_nao=None):
        """Một người khác Chủ, có phiên web `ma_phien(ten)`. Cổng một ngăn do BÀI GÁN ĐÈ là đã xong."""
        gan_de_ngan_da_xong(k.so)
        ng = gieo(SimpleNamespace(so=k.so, bo_nao=k.a), ten, cap, bo_nao=bo_nao)
        k.dang_nhap.mo_phien(ng, dau(ma_phien(ten)), "máy thử", T0)
        return ng

    def nc_chu():
        return k.so.nhan_dien("web", tai_may(ma_phien("chu")), T0)

    k.dung, k.them, k.nc_chu = dung, them, nc_chu
    return k


def goi(k, pt, duong, *, ai=None, cong="ngoai", bo_nao=None, **kw):
    """Một yêu cầu HTTP vào ứng dụng của một cổng, chạy ngay trong luồng của bài."""
    from may_chu.khung.ung_dung import TEN_PHIEN, TIEU_DE_BO_NAO

    td = dict(kw.pop("headers", {}))
    if ai:
        td["Cookie"] = f"{TEN_PHIEN}={ai if len(ai) == 43 else ma_phien(ai)}"
    if bo_nao:
        td[TIEU_DE_BO_NAO] = bo_nao

    async def chay():
        vt = httpx.ASGITransport(app=k.ung[cong], client=("127.0.0.1", 50123))
        async with httpx.AsyncClient(transport=vt, base_url=f"http://127.0.0.1:{CONG[cong]}") as kh:
            return await kh.request(pt, duong, headers=td, **kw)

    return asyncio.run(chay())


def noi_ws(k, duong, cac_tin, *, ai=None, cong="ngoai", bo_nao=None) -> tuple:
    """Một kết nối WebSocket vào ứng dụng, trong luồng của bài. `cac_tin`: tin gửi lần lượt; phần tử gọi được thì được
    gọi GIỮA hai tin (sau khi tin trước đã xử xong). Trả (các tin máy chủ gửi, scope của kết nối)."""
    from may_chu.khung.ung_dung import TEN_PHIEN, TIEU_DE_BO_NAO

    td = [(b"host", f"127.0.0.1:{CONG[cong]}".encode())]
    if ai:
        td.append((b"cookie", f"{TEN_PHIEN}={ma_phien(ai)}".encode()))
    if bo_nao:
        td.append((TIEU_DE_BO_NAO.lower().encode(), bo_nao.encode()))
    vao, ra = [{"type": "websocket.connect"}, *cac_tin, {"type": "websocket.disconnect", "code": 1000}], []
    scope = {"type": "websocket", "asgi": {"version": "3.0", "spec_version": "2.3"}, "http_version": "1.1",
             "scheme": "ws", "path": duong.split("?")[0], "raw_path": duong.split("?")[0].encode(),
             "query_string": duong.partition("?")[2].encode(), "root_path": "",
             "headers": td, "client": ("127.0.0.1", 50124), "server": ("127.0.0.1", CONG[cong]), "subprotocols": []}

    async def receive():
        while vao and callable(vao[0]):
            vao.pop(0)()
        if not vao:
            await asyncio.sleep(3600)
        tin = vao.pop(0)
        return tin if "type" in tin else {"type": "websocket.receive", "text": json.dumps(tin)}

    async def send(tin):
        ra.append(tin)

    async def chay():
        try:
            await asyncio.wait_for(k.ung[cong](scope, receive, send), 10)
        except Exception as e:  # noqa: BLE001 - kết nối đóng giữa chừng: bài xét các tin đã gửi
            ra.append({"type": "loi", "loi": type(e).__name__})

    asyncio.run(chay())
    return ra, scope


def _chu_gui(ra) -> list:
    return [json.loads(t["text"]) for t in ra if t["type"] == "websocket.send"]


def _dong_1008(ra) -> bool:
    return any(t["type"] == "websocket.close" and t.get("code") == 1008 for t in ra)


def rinh_nhan_dien(monkeypatch, so) -> list:
    goc, dem = type(so).nhan_dien, []

    def nhan_dien(self, cua, dau_hieu, luc):
        dem.append((cua, dau_hieu.dinh_danh, dau_hieu.bo_nao_chon))
        return goc(self, cua, dau_hieu, luc)

    monkeypatch.setattr(type(so), "nhan_dien", nhan_dien)
    return dem


def co_ngu_canh(vat, sau: int = 5, da_qua=None) -> bool:
    """Đúng khi `vat` là, hay chứa (tới `sau` tầng ô, phần tử), một `NguCanhNguoi`."""
    da_qua = set() if da_qua is None else da_qua
    if type(vat) is NguCanhNguoi:
        return True
    if sau == 0 or id(vat) in da_qua or isinstance(vat, (str, bytes, int, float, type(None), type, types.ModuleType)):
        return False
    da_qua.add(id(vat))
    if isinstance(vat, dict):
        con = [*vat.keys(), *vat.values()]
    elif isinstance(vat, (list, tuple, set, frozenset)):
        con = list(vat)
    else:
        con = list(getattr(vat, "__dict__", {}).values()) + [getattr(vat, o, None) for o in getattr(vat, "__slots__", ())]
    return any(co_ngu_canh(c, sau - 1, da_qua) for c in con)


# ---------- 9d, 9e, 9f: chưa có Chủ, người có phiên, bốn câu trả lời của Sổ người ----------


# Nhãn thật: T1.2, lat 1.10, cau 11, 39, ma 35.79, nguyen_ly P6.
@bai("T1.36", **NHAN)
def test_chua_co_chu_thi_moi_duong_doi_nguoi_tra_cau_chua_mo(tg):
    from may_chu.khung.ung_dung import CAU_CHUA_MO

    k = tg.dung(co_chu=False)
    assert k.so is None
    for cong in CONG:
        tl = goi(k, "GET", "/thu/ghi-chu", ai="chu", cong=cong)
        assert tl.status_code == 403 and tl.json() == {"detail": CAU_CHUA_MO}
        assert goi(k, "POST", "/vao/da-thay-bao-xem", ai="chu", cong=cong).status_code == 403
    assert goi(k, "GET", "/song").json()["song"] is True


# Nhãn thật: T1.2, lat 1.10, cau 4, 39, 61, ma 35.79, nguyen_ly P6, C8.4.
@bai("T1.36", **NHAN)
def test_nguoi_co_phien_duoc_nhan_dien_o_ca_hai_cong_va_duong_chi_mo_cho_dung_cap(tg):
    from may_chu.khung.ung_dung import CAU_CHUA_MO

    k = tg.dung()
    ql, tv = k.them("ql", "quan_ly"), k.them("tv", "thanh_vien")
    for cong in CONG:
        assert goi(k, "GET", "/thu/ghi-chu", ai="chu", cong=cong).json() == {
            "nguoi": k.chu, "cap": "chu", "bo_nao": k.a, "tai_may": False, "ghi_chu": None}
    toi = goi(k, "GET", "/vao/toi", ai="ql").json()
    assert (toi["nguoi"], toi["cap"], toi["bo_nao"], toi["tai_may"]) == (ql, "quan_ly", k.a, False)
    assert goi(k, "GET", "/thu/ghi-chu", ai="tv").json()["nguoi"] == tv
    assert goi(k, "POST", "/thu/ghi", ai="tv", json={"chu": "a"}).status_code == 200
    # đường chỉ mở cho cấp chu: Quản lý, thành viên, người không có phiên đều nhận câu chưa mở
    assert goi(k, "GET", "/thu/chi-chu", ai="chu").json()["cap"] == "chu"
    for ai in ("ql", "tv", None, "khong-co-ai"):
        tl = goi(k, "GET", "/thu/chi-chu", ai=ai)
        assert tl.status_code == 403 and tl.json() == {"detail": CAU_CHUA_MO}, ai
    # dấu tại máy của lối mở tại máy đi vào ngữ cảnh: chỉ ở cổng tại máy
    from loi.may_chu.mo_tai_may import TEN_DAU, chung
    from may_chu.khung.ung_dung import TEN_PHIEN

    ma = goi(k, "POST", "/tai-may/xin-ma", cong="tai_may", json={"luc": k.gio, "chung": chung(CHIA, k.gio)}).json()["ma"]
    dau_tm = goi(k, "POST", "/tai-may/doi-ma", cong="tai_may", json={"ma": ma}).cookies[TEN_DAU]
    banh = {"Cookie": f"{TEN_PHIEN}={ma_phien('chu')}; {TEN_DAU}={dau_tm}"}
    assert goi(k, "GET", "/vao/toi", cong="tai_may", headers=banh).json()["tai_may"] is True
    assert goi(k, "GET", "/vao/toi", cong="ngoai", headers=banh).json()["tai_may"] is False


# Nhãn thật: T1.2, lat 1.10, cau 11, ma 35.79, nguyen_ly P6. Gạch 9f: dòng báo quyền xem, kể cả với Chủ.
@bai("T1.36", **NHAN)
def test_nguoi_chua_thay_dong_bao_xem_thi_cua_hien_dung_hang_roi_moi_ghi_da_thay_ke_ca_voi_chu(tg):
    k = tg.dung(da_thay=False)
    tl = goi(k, "GET", "/thu/ghi-chu", ai="chu")
    assert tl.status_code == 403 and tl.json() == {"detail": DONG_BAO_XEM} and tl.headers["x-zero-can"] == "bao_xem"
    assert k.so._chu().luc_thay_bao_xem is None, "chưa hiện thì chưa ghi"
    tl = goi(k, "POST", "/vao/da-thay-bao-xem", ai="chu")
    assert tl.status_code == 200 and tl.json() == {"da_thay": True, "dong_bao": DONG_BAO_XEM}
    assert k.so._chu().luc_thay_bao_xem == k.gio
    assert goi(k, "GET", "/thu/ghi-chu", ai="chu").status_code == 200
    # người không có phiên không ghi được gì ở đường này
    assert goi(k, "POST", "/vao/da-thay-bao-xem", ai="khong-co-ai").status_code == 403
    assert goi(k, "POST", "/vao/da-thay-bao-xem").status_code == 403


# Nhãn thật: T1.2, lat 1.10, cau 4, 220, ma 35.79, nguyen_ly P6, F23. Gạch 9f: không lộ ai có trong sổ.
@bai("T1.36", **NHAN)
def test_nguoi_la_nguoi_chua_duoc_mo_va_nguoi_bi_khoa_nhan_cung_mot_cau(tg):
    from may_chu.khung.ung_dung import CAU_CHUA_MO

    k = tg.dung()
    bi_khoa = k.them("khoa", "thanh_vien")
    k.so.khoa_nguoi(k.nc_chu(), bi_khoa, T0)
    tra = {ai: goi(k, "GET", "/thu/ghi-chu", ai=ai) for ai in ("khong-co-ai", "khoa")}
    for ai, tl in tra.items():
        assert tl.status_code == 403 and tl.json() == {"detail": CAU_CHUA_MO}, ai
        assert "x-zero-can" not in tl.headers
    assert len({(tl.status_code, tl.content, tuple(sorted(tl.headers.items()))) for tl in tra.values()}) == 1
    assert k.chu not in "".join(tl.text for tl in tra.values()) and bi_khoa not in "".join(tl.text for tl in tra.values())


@bai("T1.36", **NHAN)
def test_kho_that_ngan_chua_xong_thi_nguoi_khac_chu_co_phien_that_van_nhan_cau_chua_mo(tg):
    """Nhãn thật: T1.2, lat 1.10, cau 219, 220, ma 35.79, nguyen_ly P6. `ChuaMo` của Sổ người ra đúng câu của người lạ."""
    from may_chu.khung.ung_dung import CAU_CHUA_MO

    k = tg.dung()
    tv = gieo(SimpleNamespace(so=k.so, bo_nao=k.a), "tv", "thanh_vien")
    k.so._them_phien(tv, ma_phien("tv"), "máy thử", T0)
    tl, la = goi(k, "GET", "/thu/ghi-chu", ai="tv"), goi(k, "GET", "/thu/ghi-chu", ai="khong-co-ai")
    assert tl.status_code == 403 and tl.json() == {"detail": CAU_CHUA_MO}
    assert (tl.status_code, tl.content) == (la.status_code, la.content)
    assert goi(k, "GET", "/thu/ghi-chu", ai="chu").status_code == 200


# Nhãn thật: T1.2, lat 1.10, cau 11, 202, ma 35.79, nguyen_ly P6, C8.4. Gạch 9f: `CanChonBoNao`.
@bai("T1.36", **NHAN)
def test_nguoi_o_nhieu_bo_nao_chua_chon_thi_cua_hoi_lai_va_chi_vao_duoc_bo_nao_minh_co_vai(tg):
    from may_chu.khung.ung_dung import CAU_CHUA_MO

    k = tg.dung()
    b = k.so.tao_bo_nao(k.nc_chu(), "Bộ não B", T0)
    c = k.so.tao_bo_nao(k.nc_chu(), "Bộ não C", T0)
    hai = k.them("hai", "thanh_vien")
    k.so._dat_vai(hai, b, "quan_ly", T0)
    tl = goi(k, "GET", "/thu/ghi-chu", ai="hai")
    assert tl.status_code == 409 and tl.headers["x-zero-can"] == "chon_bo_nao"
    assert sorted(tl.headers["x-zero-bo-nao-co"].split(",")) == sorted([k.a, b])
    assert c not in tl.text and c not in str(tl.headers)
    assert goi(k, "GET", "/thu/ghi-chu", ai="hai", bo_nao=b).json()["cap"] == "quan_ly"
    assert goi(k, "GET", "/thu/ghi-chu", ai="hai", bo_nao=k.a).json()["cap"] == "thanh_vien"
    tl = goi(k, "GET", "/thu/ghi-chu", ai="hai", bo_nao=c)
    assert tl.status_code == 403 and tl.json() == {"detail": CAU_CHUA_MO}


# ---------- 9k: giới hạn nhịp, trước lời gọi nhận diện ----------


# Nhãn thật: T1.2, lat 1.10, cau 39, ma 30.15, nguyen_ly P8.
@bai("T1.36", **NHAN)
def test_yeu_cau_khong_mang_ma_phien_dung_khuon_thi_khong_goi_nhan_dien_khong_ghi_dong_nao(tg, monkeypatch):
    k = tg.dung()
    dem, truoc = rinh_nhan_dien(monkeypatch, k.so), so_dong_vet(k.so)
    from may_chu.khung.ung_dung import TEN_PHIEN

    for banh in (None, "", "ngan", "x" * 42, "x" * 44, "co dau cach" + "x" * 32, "x" * 42 + ";", "é" * 43):
        td = {} if banh is None else {"Cookie": f"{TEN_PHIEN}={banh}".encode("utf-8")}
        assert goi(k, "GET", "/thu/ghi-chu", headers=td).status_code == 403
    assert dem == [] and so_dong_vet(k.so) == truoc
    # mã phiên bịa đúng khuôn thì có gọi, và Sổ người ghi một dòng từ chối
    assert goi(k, "GET", "/thu/ghi-chu", ai="bia").status_code == 403
    assert len(dem) == 1 and so_dong_vet(k.so) == truoc + 1


# Nhãn thật: T1.2, lat 1.10, cau 39, ma 30.15, nguyen_ly P8.
@bai("T1.36", **NHAN)
def test_nguoi_la_khong_lam_day_so_vet_duoc_qua_tran_thi_chi_dem_va_nguoi_da_duoc_nhan_van_vao(tg, monkeypatch):
    from loi.may_chu.cua_vao import Tran

    k = tg.dung(tran=Tran(dinh_danh=3, tong=6, nguon=5))
    assert goi(k, "GET", "/thu/ghi-chu", ai="chu").status_code == 200  # Chủ đã được nhận trước cơn dội
    dem, truoc = rinh_nhan_dien(monkeypatch, k.so), so_dong_vet(k.so, "tu_choi_vao")
    # trần theo định danh: cùng một mã phiên bịa, mười lần, chỉ ba lần tới Sổ người
    for _ in range(10):
        assert goi(k, "GET", "/thu/ghi-chu", ai="bia-mot", cong="tai_may").status_code == 403
    assert len(dem) == 3 and so_dong_vet(k.so, "tu_choi_vao") == truoc + 3
    # trần tổng của cửa: mã phiên bịa khác nhau, tới trần thì thôi
    for i in range(20):
        goi(k, "GET", "/thu/ghi-chu", ai=f"bia-khac-{i}", cong="tai_may")
    assert len(dem) == 6 and so_dong_vet(k.so, "tu_choi_vao") == truoc + 6
    assert k.cua.dem_qua_tran() >= 7 + 17
    # cổng ngoài thêm trần theo địa chỉ nguồn: đếm riêng với cổng tại máy, thấp hơn trần tổng
    for i in range(20):
        goi(k, "GET", "/thu/ghi-chu", ai=f"bia-ngoai-{i}", cong="ngoai")
    assert len(dem) == 6 + 5
    # người đã được nhận vẫn vào được khi trần tổng đã chạm; quá trần thì người lạ nhận đúng câu cũ
    assert goi(k, "GET", "/thu/ghi-chu", ai="chu", cong="tai_may").status_code == 200
    assert goi(k, "GET", "/thu/ghi-chu", ai="chu", cong="ngoai").status_code == 200
    la = goi(k, "GET", "/thu/ghi-chu", ai="bia-nua", cong="ngoai")
    assert la.status_code == 403 and la.content == goi(k, "GET", "/thu/ghi-chu", cong="ngoai").content
    # sang giờ sau thì đếm lại
    k.gio += 3600 * 1000
    da = len(dem)
    assert goi(k, "GET", "/thu/ghi-chu", ai="bia-nua", cong="ngoai").status_code == 403 and len(dem) == da + 1


# ---------- 10d: không giữ ngữ cảnh qua lượt ----------


# Nhãn thật: T1.2, lat 1.10, cau 4, 61, ma 35.73, nguyen_ly P6, C8.4.
@bai("T1.36", **NHAN)
def test_hai_luot_cua_mot_phien_nhan_dien_hai_lan_va_khoa_nguoi_giua_chung_thi_luot_sau_bi_tu_choi(tg, monkeypatch):
    from loi.may_chu import cua_vao
    from may_chu.khung import ung_dung

    k = tg.dung()
    tv = k.them("tv", "thanh_vien")
    dem = rinh_nhan_dien(monkeypatch, k.so)
    assert goi(k, "GET", "/thu/ghi-chu", ai="tv").json()["nguoi"] == tv
    assert goi(k, "GET", "/thu/ghi-chu", ai="tv").json()["nguoi"] == tv
    assert [d[:2] for d in dem] == [("web", ma_phien("tv"))] * 2, "mỗi lượt một lần nhận diện, không nhớ lượt trước"
    k.so.khoa_nguoi(k.nc_chu(), tv, T0)
    assert goi(k, "GET", "/thu/ghi-chu", ai="tv").status_code == 403
    # không biến cấp module, không ô nào của cửa vào hay của ứng dụng còn giữ ngữ cảnh sau lượt
    assert goi(k, "GET", "/thu/ghi-chu", ai="chu").status_code == 200
    for vat in (k.cua, vars(cua_vao), vars(ung_dung), k.ung["ngoai"].state, k.ung["tai_may"].state, vars(k.thu)):
        assert not co_ngu_canh(vat), vat
    assert co_ngu_canh({"a": [k.nc_chu()]}), "phép dò của bài bắt được thứ nó nói là bắt"


# Nhãn thật: T1.2, lat 1.10, cau 4, 39, ma 30.24, nguyen_ly P6. Với WebSocket mỗi tin là một lượt.
@bai("T1.36", **NHAN)
def test_websocket_moi_tin_la_mot_luot_nhan_dien_lai_va_ket_noi_khong_giu_ngu_canh(tg, monkeypatch):
    k = tg.dung()
    tv = k.them("tv", "thanh_vien")
    dem = rinh_nhan_dien(monkeypatch, k.so)
    ra, scope = noi_ws(k, "/thu/noi", [{"hoi": 1}, {"hoi": 2}], ai="tv")
    assert [t["nguoi"] for t in _chu_gui(ra)] == [tv, tv]
    assert len(dem) == 3, "một lần lúc mở kết nối, rồi mỗi tin một lần"
    assert not co_ngu_canh(scope), "kết nối sống qua lượt không giữ ngữ cảnh"
    # khoá người giữa hai tin: tin sau bị từ chối, kết nối đóng
    ra, scope = noi_ws(k, "/thu/noi", [{"hoi": 1}, lambda: k.so.khoa_nguoi(k.nc_chu(), tv, T0), {"hoi": 2}], ai="tv")
    assert [t["nguoi"] for t in _chu_gui(ra)] == [tv] and _dong_1008(ra) and not co_ngu_canh(scope)
    # không có phiên thì không mở được kết nối
    ra, _ = noi_ws(k, "/thu/noi", [{"hoi": 1}], ai="khong-co-ai")
    assert _chu_gui(ra) == [] and not any(t["type"] == "websocket.accept" for t in ra)


# ---------- 9j, 10f: lượt chỉ nhận ngữ cảnh có dấu của đúng gốc ----------


# Nhãn thật: T1.2, lat 1.10, cau 4, ma 35.73, nguyen_ly P6, C8.4.
@bai("T1.36", **NHAN)
def test_luot_chi_dung_duoc_tu_ngu_canh_co_dau_cua_dung_goc_ban_chep_bi_tu_choi(tg):
    from loi.may_chu.cua_vao import mo_luot

    k = tg.dung()
    that = k.nc_chu()
    with mo_luot(k.loi, that, T0) as luot:
        assert luot.nguoi() is that
    with pytest.raises(TuChoi):
        luot.nguoi()  # lượt đã đóng thì không còn phát ngữ cảnh
    for gia in (dataclasses.replace(that), dataclasses.replace(that, cap="chu", dau=None), "chu", None,
                SimpleNamespace(nguoi=k.chu, cap="chu", bo_nao=k.a)):
        with pytest.raises(TuChoi):
            mo_luot(k.loi, gia, T0)
    kq = k.cua.luot("web", tai_may(ma_phien("chu")))
    assert not [o for o in vars(kq) if type(getattr(kq, o)) is NguCanhNguoi], "kết quả không phát ngữ cảnh ở ô công khai"
    kq.luot.dong()


# ---------- 10g: Sổ vết của bộ não cho lượt của Quản lý ----------


# Nhãn thật: T1.2, lat 1.10, cau 11, 4, ma 35.73, nguyen_ly P6, C8.4.
@bai("T1.36", **NHAN)
def test_luot_cua_quan_ly_ghi_dong_xem_vao_so_bo_nao_minh_bang_chinh_ngu_canh_cua_minh(tg, monkeypatch):
    from loi.kho import mo

    k = tg.dung()
    ql, tv = k.them("ql", "quan_ly"), k.them("tv", "thanh_vien")
    tep = k.loi.noi.so_bo_nao(k.a)
    # sổ của bộ não chưa có thì lượt của người khác Chủ không tự tạo được; lượt của Chủ tạo
    assert not tep.exists() and goi(k, "GET", f"/thu/xem/{tv}", ai="ql").status_code == 403 and not tep.exists()
    assert goi(k, "POST", "/thu/mo-so", ai="chu").status_code == 200 and tep.exists()
    goc, da_mo = mo.mo_kho, []

    def mo_kho(noi, nguoi, loai, cua, **kw):
        kho = goc(noi, nguoi, loai, cua, **kw)
        da_mo.append((nguoi.nguoi, loai, cua, kho))
        return kho

    monkeypatch.setattr(mo, "mo_kho", mo_kho)
    truoc = hoi(tep, "SELECT COUNT(*) FROM vet WHERE loai = 'xem'")[0][0]
    assert goi(k, "GET", f"/thu/xem/{tv}", ai="ql").json() == {"xem": True}
    assert hoi(tep, "SELECT COUNT(*) FROM vet WHERE loai = 'xem'")[0][0] == truoc + 1
    assert [(ai, loai, cua) for ai, loai, cua, _ in da_mo] == [(ql, "bo_nao", k.a)], "chỉ mở bằng ngữ cảnh của Quản lý"
    import sqlite3

    for *_, kho in da_mo:  # kho của lượt đã đóng khi lượt xong
        with pytest.raises(sqlite3.ProgrammingError):
            kho.nd.execute("SELECT 1")
    # thành viên không mở xem được chat của người khác, và cũng không ghi dòng xem nào
    assert goi(k, "GET", f"/thu/xem/{ql}", ai="tv").status_code == 403
    assert hoi(tep, "SELECT COUNT(*) FROM vet WHERE loai = 'xem'")[0][0] == truoc + 1


# ---------- 10i: máy chủ không giữ giao dịch đọc nào mở qua lượt ----------


# Nhãn thật: T1.2, lat 1.10, cau 11, ma 35.73, nguyen_ly P8.
@bai("T1.36", **NHAN)
def test_sau_moi_luot_may_chu_khong_giu_giao_dich_nao_ket_noi_khac_don_duoc_tep_wal(tg):
    k = tg.dung()
    tv = k.them("tv", "thanh_vien")
    for yc in (("GET", "/thu/ghi-chu", "chu"), ("GET", "/thu/ghi-chu", "khong-co-ai"), ("POST", "/thu/mo-so", "chu"),
               ("GET", f"/thu/xem/{tv}", "chu"), ("GET", "/thu/chi-chu", "tv")):
        goi(k, yc[0], yc[1], ai=yc[2])
        assert k.so._kho.nd.in_transaction is False
        for tep in (k.loi.noi.he_thong, k.loi.noi.so_bo_nao(k.a)):
            if tep.exists():  # (bận, số trang trong WAL, số trang đã dồn): bận = 0 là không ai giữ giao dịch đọc
                assert hoi(tep, "PRAGMA wal_checkpoint(TRUNCATE)")[0][0] == 0, (yc, tep.name)


# ---------- bước 7, T1.2: đổi tên bộ não ở địa chỉ, thân, tiêu đề, ở mọi đường ----------


def _bien_the(d, cua_minh: str, cua_khac: str):
    """Các yêu cầu vào đường `d` có mã bộ não KHÁC cài ở một chỗ: địa chỉ, câu hỏi, tiêu đề, thân."""
    co_o = "{" in d.duong_dan
    minh = re.sub(r"\{[^}]+\}", cua_minh, d.duong_dan)
    if co_o:
        yield "địa chỉ", re.sub(r"\{[^}]+\}", cua_khac, d.duong_dan), {}
    yield "câu hỏi", f"{minh}?bo_nao={cua_khac}", {}
    yield "câu hỏi tên khác", f"{minh}?b={cua_khac}&x=1", {}
    yield "tiêu đề", minh, {"bo_nao": cua_khac}
    if d.phuong_thuc not in ("GET", "WS"):
        yield "thân", minh, {"json": {"bo_nao": cua_khac}}
        yield "thân lồng", minh, {"json": {"viec": [{"o": {"cho": cua_khac}}]}}
        yield "thân kèm địa chỉ của mình", f"{minh}?bo_nao={cua_minh}", {"json": {"bo_nao": cua_khac}}


# Nhãn thật: T1.2, lat 1.10, cau 4, 11, 39, ma 35.79, nguyen_ly P6, C8.4, F23. Bài tự quét mọi đường của bảng khai.
@bai("T1.36", **NHAN)
def test_T1_2_doi_ten_bo_nao_o_dia_chi_than_tieu_de_o_moi_duong_khong_doc_ra_mot_chu_cua_bo_nao_khac(tg):
    k = tg.dung()
    b = k.so.tao_bo_nao(k.nc_chu(), "Bộ não B", T0)
    ql, tvb = k.them("ql", "quan_ly"), k.them("tvb", "thanh_vien", bo_nao=b)
    k.thu.GHI_CHU.update({k.a: "chữ của A", b: CHU_CUA_B})
    # đối chứng: ai ở bộ não nào đọc đúng bộ não đó; Chủ hỏi chéo được (câu 11)
    assert goi(k, "GET", "/thu/ghi-chu", ai="ql").json()["ghi_chu"] == "chữ của A"
    assert goi(k, "GET", f"/thu/bo-nao/{k.a}/ghi-chu", ai="ql").json()["ghi_chu"] == "chữ của A"
    assert goi(k, "GET", "/thu/ghi-chu", ai="tvb").json() == {
        "nguoi": tvb, "cap": "thanh_vien", "bo_nao": b, "tai_may": False, "ghi_chu": CHU_CUA_B}
    assert goi(k, "GET", f"/thu/bo-nao/{b}/ghi-chu", ai="chu").json()["ghi_chu"] == CHU_CUA_B
    da_quet, duong_doi_nguoi = 0, set()
    for phan, cac in k.bang.items():
        for d in cac:
            doi_nguoi = "ai_cung_duoc" not in d.ai_duoc_vao
            for cong in d.cong:
                for ten, duong, kw in _bien_the(d, k.a, b):
                    o = f"{phan} {d.phuong_thuc} {d.duong_dan} ở cổng {cong}, đổi ở {ten}"
                    da_quet += 1
                    if d.phuong_thuc == "WS":
                        ra, _ = noi_ws(k, duong, [{"hoi": 1}], ai="ql", cong=cong, **kw)
                        chu, tu_choi = json.dumps(ra), _dong_1008(ra) and _chu_gui(ra) == []
                    else:
                        tl = goi(k, d.phuong_thuc, duong, ai="ql", cong=cong, **kw)
                        chu, tu_choi = tl.text + str(tl.headers), tl.status_code == 403
                    assert CHU_CUA_B not in chu, o
                    if doi_nguoi:
                        duong_doi_nguoi.add((d.phuong_thuc, d.duong_dan))
                        assert tu_choi, o
    assert da_quet > 60 and len(duong_doi_nguoi) >= 8, "quét đủ đường của khung và của phần thử"
    # tin WebSocket mang mã bộ não khác: tin đó bị từ chối, kết nối đóng
    ra, _ = noi_ws(k, "/thu/noi", [{"hoi": 1}, {"bo_nao": b}, {"hoi": 3}], ai="ql")
    assert [t["bo_nao"] for t in _chu_gui(ra)] == [k.a] and _dong_1008(ra) and CHU_CUA_B not in json.dumps(ra)
    # hai mã bộ não khác nhau trong một yêu cầu: chỉ Chủ được
    assert goi(k, "GET", f"/thu/bo-nao/{k.a}/ghi-chu?b={b}", ai="chu").status_code == 200
    assert goi(k, "GET", "/thu/ghi-chu", ai="ql", bo_nao="khong-phai-ma-bo-nao").status_code == 403


# ---------- máy chủ thật trên cổng trống ngẫu nhiên, WebSocket thật ----------


# Nhãn thật: T1.2, lat 1.10, cau 39, 61, ma 30.24, nguyen_ly P6.
@bai("T1.36", **NHAN)
def test_may_chu_that_o_cong_trong_ngau_nhien_nhan_websocket_that_va_nhan_dien_tung_tin(may, tmp_path):
    from websockets.exceptions import InvalidStatus
    from websockets.sync.client import connect

    from loi.may_chu import khoi_dong
    from may_chu.khung.ung_dung import CAU_CHUA_MO, TEN_PHIEN

    (tmp_path / "duong" / "thu").mkdir(parents=True)
    (tmp_path / "duong" / "thu" / "duong.py").write_text(PHAN_THU, encoding="utf-8")
    may.cai()
    loi_in, giu, ket, san, tin = [], [], [], threading.Event(), {}

    def da_mo(m):  # chạy trong luồng của máy chủ, nơi kho được mở
        loi = m.ung_dung["tai_may"].state.khung.loi
        tin["chu"], tin["bo_nao"] = loi.dung_chu("Chủ thử", "Bộ não A", tai_may("lan-dau"), T0)
        loi.so._them_phien(tin["chu"], ma_phien("chu"), "máy nhà", khoi_dong.gio_may())
        loi.so._da_thay(tin["chu"], T0)
        giu.append((m, loi))
        san.set()

    def chay():
        try:
            ket.append(khoi_dong.chay(may.goc, may.chia, in_ra=loi_in.append, cong=(0, 0),
                                      thu_muc_duong=tmp_path / "duong", da_mo=da_mo))
        finally:
            for _, loi in giu:  # kho đóng ở đúng luồng đã mở nó
                loi.so._kho.dong()

    luong = threading.Thread(daemon=True, target=chay)
    luong.start()
    try:
        assert san.wait(30), loi_in
        m = giu[0][0]
        han = time.monotonic() + 20
        while not m.san_sang() and time.monotonic() < han:
            time.sleep(0.02)
        assert m.san_sang()
        tm, ng = m.cong["tai_may"], m.cong["ngoai"]
        assert tm != ng and 7777 not in (tm, ng)
        banh = {"Cookie": f"{TEN_PHIEN}={ma_phien('chu')}"}
        with httpx.Client(trust_env=False, timeout=10) as kh:
            toi = kh.get(f"http://127.0.0.1:{ng}/vao/toi", headers=banh).json()
            assert (toi["nguoi"], toi["cap"], toi["bo_nao"]) == (tin["chu"], "chu", tin["bo_nao"])
            tl = kh.get(f"http://127.0.0.1:{ng}/vao/toi")
            assert tl.status_code == 403 and tl.json() == {"detail": CAU_CHUA_MO}
        for cong in (tm, ng):
            with connect(f"ws://127.0.0.1:{cong}/thu/noi", additional_headers=banh, open_timeout=10,
                         proxy=None) as ws:
                for i in range(2):
                    ws.send(json.dumps({"hoi": i}))
                    tra = json.loads(ws.recv(timeout=10))
                    assert (tra["nguoi"], tra["cap"], tra["bo_nao"]) == (tin["chu"], "chu", tin["bo_nao"])
        with pytest.raises(InvalidStatus):  # không có phiên: máy chủ từ chối ngay lúc bắt tay
            connect(f"ws://127.0.0.1:{ng}/thu/noi", open_timeout=10, proxy=None)
        with pytest.raises(InvalidStatus):  # trang lạ mượn tay (Origin chéo) vẫn bị chặn trên máy chủ thật
            connect(f"ws://127.0.0.1:{ng}/thu/noi", additional_headers=banh, origin="http://trang-la.example",
                    open_timeout=10, proxy=None)
    finally:
        for m, _ in giu:
            m.dung()
        luong.join(20)
    assert not luong.is_alive() and ket == [0]


# ---------- cửa Zalo Bot chung qua cửa vào của lõi (câu 202) ----------


# Nhãn thật: T1.2, lat 1.10, cau 93, 159, 202, ma 35.79, nguyen_ly P6, C8.4.
@bai("T1.36", **NHAN)
def test_cua_zalo_bot_qua_cua_vao_nguoi_o_nhieu_bo_nao_chon_bang_lenh_ngan_va_ra_dung_cap_o_tung_bo_nao(tg):
    from loi.may_chu.cua_vao import CAU_CHUA_MO, CHON_BO_NAO, CHUA_MO, DA_VAO, KetQua

    k = tg.dung()
    b, c = k.so.tao_bo_nao(k.nc_chu(), "Bộ não B", T0), k.so.tao_bo_nao(k.nc_chu(), "Bộ não C", T0)
    hai = k.them("hai", "thanh_vien")
    k.so._dat_vai(hai, b, "quan_ly", T0)
    k.so._them_cua(hai, "zalo_bot", "hai-zalo", T0)
    d = dau("hai-zalo")
    kq = k.cua.luot("zalo_bot", d)
    assert kq.loai == CHON_BO_NAO and sorted(kq.bo_nao) == sorted([k.a, b]) and kq.luot is None
    kq = k.cua.chon_bo_nao("zalo_bot", d, b)
    with kq.luot as luot:
        ng = luot.nguoi()
        assert (kq.loai, ng.nguoi, ng.cap, ng.bo_nao, ng.cua, ng.tai_may) == (DA_VAO, hai, "quan_ly", b, "zalo_bot", False)
    with k.cua.luot("zalo_bot", d).luot as luot:  # lượt sau: sổ nhớ bộ não đã chọn, cửa vào vẫn hỏi lại sổ
        assert (luot.nguoi().bo_nao, luot.nguoi().cap) == (b, "quan_ly")
    with k.cua.chon_bo_nao("zalo_bot", d, k.a).luot as luot:
        assert (luot.nguoi().bo_nao, luot.nguoi().cap) == (k.a, "thanh_vien")
    # bộ não mình không có vai, người lạ ở Zalo, người lạ ở Telegram: cùng một câu, không lượt nào
    chua_mo = KetQua(CHUA_MO, CAU_CHUA_MO)
    assert k.cua.chon_bo_nao("zalo_bot", d, c) == chua_mo
    assert k.cua.luot("zalo_bot", dau("nguoi-la-zalo")) == chua_mo == k.cua.luot("telegram", dau("nguoi-la-tele"))
