"""Đồ dùng cho bài của lát 1.13 (trang đăng nhập, tài khoản, thiết bị). Máy có đăng nhập thật lấy từ đồ dùng của lát
1.11; thêm một đường WebSocket của bài để thử "cho một thiết bị ra" lúc kết nối đang mở. Mọi dữ liệu ở `tmp_path`;
tên người, mật khẩu, địa chỉ đều do bài bịa."""

import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest
from starlette.websockets import WebSocket

from kiem_thu.p01.dang_nhap.conftest import (CHIA_BIA, CONG_BIA, MK, MK_HAI, NHE, TEN_WEB, Khach,  # noqa: F401
                                             _moi_bai_mot_tien_trinh, co_chu, may)
from kiem_thu.p01.giao_dien.conftest import *  # noqa: F401,F403 - đồ dùng `kho`, `ghim` của bước quét giao diện
from kiem_thu.p01.nguoi.conftest import gan_de_ngan_da_xong, gieo


async def _noi(ws: WebSocket):
    from may_chu.khung.ung_dung import luot_cua_tin

    await ws.accept()
    while True:
        tin = await ws.receive_json()
        with await luot_cua_tin(ws, tin) as luot:
            await ws.send_json({"nguoi": luot.nguoi().nguoi})


@pytest.fixture
def tk(may):
    """Như đồ dùng `tk` của lát 1.11, thêm một đường WebSocket đòi người ở `/thu/noi` (phần `thu`, của bài)."""
    from loi.may_chu import khoi_dong
    from loi.may_chu.cua_vao import CuaVao
    from loi.may_chu.mo_tai_may import LoiMoTaiMay
    from may_chu.khung.khai import DA_DANG_NHAP, Duong, gom_bang, xet_bang
    from may_chu.khung.ung_dung import Khung, cua_vao_web, dung_hai_ung_dung

    may.cai()
    k = SimpleNamespace(may=may, gio=khoi_dong.gio_may)
    may.loi = k.loi = khoi_dong.khoi_dong_co_dang_nhap(may.goc, may.chia, bao=may.bao.append, tham_so_bam=NHE)
    k.tang = k.loi.dang_nhap
    bang = dict(gom_bang())
    bang["thu"] = xet_bang("thu", __file__, [Duong("WS", "/thu/noi", _noi, ai_duoc_vao=DA_DANG_NHAP)])
    k.ung = dung_hai_ung_dung(Khung(k.loi, LoiMoTaiMay(CHIA_BIA, gio=k.gio), cua_vao_web(CuaVao(k.loi, gio=k.gio))),
                              bang)
    return k


class KhachTu(Khach):
    """Trình duyệt giả mà bài chọn được địa chỉ của kết nối (để thử mạng lần đầu thấy)."""

    def __init__(self, k, dia_chi: str, cong: str = "ngoai"):
        super().__init__(k, cong)
        self.dia_chi = dia_chi

    def goi(self, pt, duong, **kw):
        td = dict(kw.pop("headers", {}))
        if self.banh:
            td["Cookie"] = "; ".join(f"{ten}={gt}" for ten, gt in self.banh.items())

        async def chay():
            vt = httpx.ASGITransport(app=self.k.ung[self.cong], client=(self.dia_chi, 50123))
            async with httpx.AsyncClient(transport=vt, base_url=f"http://127.0.0.1:{CONG_BIA[self.cong]}") as kh:
                return await kh.request(pt, duong, headers=td, **kw)

        tl = asyncio.run(chay())
        for dong in tl.headers.get_list("set-cookie"):
            ten, _, gt = dong.split(";")[0].partition("=")
            if gt.strip('"') and "max-age=0" not in dong.lower():
                self.banh[ten.strip()] = gt
        return tl


def vao_da_thay(k, ten=TEN_WEB, mk=MK, khach=None, **them) -> Khach:
    """Một trình duyệt mới ở cổng ngoài, đã đăng nhập và đã bấm qua dòng báo quyền xem."""
    kh = khach or Khach(k)
    tl = kh.vao(ten, mk, **them)
    assert tl.status_code == 200, tl.text
    kh.da_thay()
    return kh


def them_nguoi(k, chu: Khach, ten: str, cap: str, mk: str) -> str:
    """Một người khác Chủ đặt thẳng vào sổ (cổng một ngăn do BÀI GÁN ĐÈ là đã xong), rồi Chủ cấp mã cấp lại qua
    đường web và người đó tự đặt mật khẩu `mk`. Trả mã người."""
    gan_de_ngan_da_xong(k.loi.so)
    bo_nao = chu.goi("GET", "/tai-khoan/toi").json()["bo_nao"]
    ma_nguoi = gieo(SimpleNamespace(so=k.loi.so, bo_nao=bo_nao), ten, cap)
    tl = chu.goi("POST", "/tai-khoan/cap-lai", json={"nguoi": ma_nguoi})
    assert tl.status_code == 200, tl.text
    tl = Khach(k).goi("POST", "/tai-khoan/dat-lai", json={"ma": tl.json()["ma"], "mat_khau_moi": mk})
    assert tl.status_code == 200, tl.text
    return ma_nguoi


def noi_ws(k, duong, cac_tin, banh: dict, cong="ngoai") -> list:
    """Một kết nối WebSocket vào ứng dụng, trong luồng của bài, mang bánh của một trình duyệt giả. `cac_tin`: tin gửi
    lần lượt; phần tử là hàm `async` thì được chờ GIỮA hai tin (sau khi tin trước đã xử xong). Trả các tin máy chủ gửi."""
    td = [(b"host", f"127.0.0.1:{CONG_BIA[cong]}".encode()),
          (b"cookie", "; ".join(f"{t}={g}" for t, g in banh.items()).encode())]
    vao, ra = [{"type": "websocket.connect"}, *cac_tin, {"type": "websocket.disconnect", "code": 1000}], []
    scope = {"type": "websocket", "asgi": {"version": "3.0", "spec_version": "2.3"}, "http_version": "1.1",
             "scheme": "ws", "path": duong, "raw_path": duong.encode(), "query_string": b"", "root_path": "",
             "headers": td, "client": ("127.0.0.1", 50124), "server": ("127.0.0.1", CONG_BIA[cong]),
             "subprotocols": []}

    async def receive():
        while vao and callable(vao[0]):
            await vao.pop(0)()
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
    return ra


async def goi_trong_vong(k, banh: dict, pt, duong, cong="ngoai", **kw):
    """Một yêu cầu HTTP gọi từ trong vòng lặp đang chạy (giữa hai tin của một kết nối WebSocket)."""
    vt = httpx.ASGITransport(app=k.ung[cong], client=("127.0.0.1", 50123))
    td = {"Cookie": "; ".join(f"{t}={g}" for t, g in banh.items())}
    async with httpx.AsyncClient(transport=vt, base_url=f"http://127.0.0.1:{CONG_BIA[cong]}") as kh:
        return await kh.request(pt, duong, headers=td, **kw)
