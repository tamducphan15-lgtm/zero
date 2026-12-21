"""Khung máy chủ: hai ứng dụng, mỗi cổng một đối tượng (phiếu 1.10, bước 2, 3, 5).

- `dung_hai_ung_dung` dựng ứng dụng của cổng tại máy và của cổng ngoài, chỉ từ bảng khai đường. Cổng nào thì lớp
  `ChanTrangLa` của ứng dụng đó đóng dấu cổng đó vào yêu cầu (`request.state.cong`); dấu cổng không đọc từ tiêu đề
  hay địa chỉ nào của yêu cầu. 127.0.0.1 ở cổng ngoài không phải là tại máy.
- `la_tai_may`: vào cổng tại máy VÀ mang dấu đổi từ mã dùng một lần. `dau_hieu` dựng `DauHieu` cho cửa vào.
- `ChanTrangLa` (mã 30.24): `Host` méo hay tên lạ thì 400 ở mọi yêu cầu; yêu cầu ghi và mọi WebSocket mang `Origin`
  khác gốc thì 403. Trang ở localhost cổng khác cũng là trang lạ.
- Đường đòi người (đã đăng nhập, một cấp) do cửa vào của lõi xét (`Khung.cua_vao`, phiên 1.10c nối); chưa có cửa vào
  thì trả câu chưa mở."""

import json
import re
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, HTTPException, WebSocketException
from starlette.requests import HTTPConnection

from loi.hop_dong.m1_nguoi import DauHieu
from loi.may_chu.mo_tai_may import TEN_DAU
from may_chu.khung.khai import AI_CUNG_DUOC, CONG, TAI_MAY, Duong, kiem_du_khai

CAU_CHUA_MO = "Zero chưa mở cho anh chị ở cửa này."
TEN_TAI_CHO = ("127.0.0.1", "localhost")
_KHUON_HOST = re.compile(r"(?P<ten>[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?)(?::(?P<cong>[0-9]{1,5}))?")
_DOC = ("GET", "HEAD", "OPTIONS")


class Khung:
    """Thứ mọi hàm xử lý với tới qua `request.app.state.khung`: lõi đã khởi động, lối mở tại máy, và cửa vào của lõi
    (`cua_vao(kết nối, dòng Duong)`, ném lỗi HTTP khi từ chối; trống cho tới phiên 1.10c)."""

    def __init__(self, loi, mo_tai_may, cua_vao=None):
        self.loi, self.mo_tai_may, self.cua_vao = loi, mo_tai_may, cua_vao


def cong_cua(ket_noi: HTTPConnection) -> str:
    """Cổng mà yêu cầu này đi vào, do ứng dụng của cổng đó đóng dấu."""
    return ket_noi.app.state.cong


def cong_nguon(ket_noi: HTTPConnection) -> int | None:
    return ket_noi.client.port if ket_noi.client else None


def la_tai_may(ket_noi: HTTPConnection) -> bool:
    """Đúng khi yêu cầu vào cổng tại máy và mang dấu tại máy còn hiệu lực."""
    loi_mo = ket_noi.app.state.khung.mo_tai_may
    if loi_mo is None or cong_cua(ket_noi) != "tai_may":
        return False
    return loi_mo.co_dau(ket_noi.cookies.get(TEN_DAU), "tai_may", cong_nguon(ket_noi))


def dau_hieu(ket_noi: HTTPConnection, dinh_danh: str, **them) -> DauHieu:
    """`DauHieu` cho `nhan_dien`: cổng do khung đóng dấu, `co_chia_tai_may` do lối mở tại máy xét."""
    return DauHieu(dinh_danh=dinh_danh, cong=cong_cua(ket_noi), co_chia_tai_may=la_tai_may(ket_noi), **them)


def _tu_choi(ket_noi: HTTPConnection):
    if ket_noi.scope["type"] == "websocket":
        raise WebSocketException(code=1008, reason="chua mo")
    raise HTTPException(status_code=403, detail=CAU_CHUA_MO)


def _gac(d: Duong):
    async def gac(ket_noi: HTTPConnection):
        if AI_CUNG_DUOC in d.ai_duoc_vao:
            return
        if d.ai_duoc_vao == (TAI_MAY,):
            if not la_tai_may(ket_noi):
                _tu_choi(ket_noi)
            return
        cua_vao = ket_noi.app.state.khung.cua_vao
        if cua_vao is None:
            _tu_choi(ket_noi)
        await cua_vao(ket_noi, d)

    return gac


class ChanTrangLa:
    """Lớp ASGI ngoài cùng của một ứng dụng: đóng dấu cổng, kiểm `Host` và `Origin` cho cả HTTP lẫn WebSocket."""

    def __init__(self, app, cong: str, ten_mien=()):
        self.app, self.cong = app, cong
        self.ten_mien = tuple(t.lower() for t in ten_mien) if cong == "ngoai" else ()

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            return await self.app(scope, receive, send)
        scope.setdefault("state", {})["cong"] = self.cong
        tieu_de = [(k.lower(), v) for k, v in scope.get("headers", ())]
        host = [v for k, v in tieu_de if k == b"host"]
        ten_may = host[0].decode("latin-1").lower() if len(host) == 1 else ""
        if not self._host_duoc(ten_may, scope):
            return await self._tra(scope, send, 400, "Tên máy (Host) của yêu cầu không phải tên của Zero.")
        if scope["type"] == "websocket" or scope.get("method", "").upper() not in _DOC:
            goc = [v for k, v in tieu_de if k == b"origin"]
            if goc and not (len(goc) == 1 and self._cung_goc(goc[0].decode("latin-1"), ten_may)):
                return await self._tra(scope, send, 403, "Yêu cầu đến từ một trang khác, Zero không nhận.")
        return await self.app(scope, receive, send)

    def _host_duoc(self, ten_may: str, scope) -> bool:
        khop = _KHUON_HOST.fullmatch(ten_may)
        if khop is None:
            return False
        if khop["ten"] in TEN_TAI_CHO:
            cong_that = (scope.get("server") or (None, None))[1]
            return cong_that is not None and int(khop["cong"] or 80) == cong_that
        return khop["ten"] in self.ten_mien

    @staticmethod
    def _cung_goc(goc: str, ten_may: str) -> bool:
        try:
            p = urlsplit(goc)
        except ValueError:
            return False
        tai_cho = ten_may.split(":")[0] in TEN_TAI_CHO  # tại chỗ Zero chỉ nói http; tên miền thì qua đường hầm https
        return (p.scheme == ("http" if tai_cho else "https") and p.netloc.lower() == ten_may
                and not (p.path or p.query or p.fragment))

    @staticmethod
    async def _tra(scope, send, ma: int, cau: str):
        if scope["type"] == "websocket":
            return await send({"type": "websocket.close", "code": 1008})
        than = json.dumps({"detail": cau}, ensure_ascii=False).encode("utf-8")
        await send({"type": "http.response.start", "status": ma, "headers": [
            (b"content-type", b"application/json; charset=utf-8"), (b"content-length", str(len(than)).encode())]})
        await send({"type": "http.response.body", "body": than})


def dung_ung_dung(cong: str, khung: Khung, bang: dict, ten_mien=()):
    """Ứng dụng của một cổng: chỉ gồm các đường bảng khai cho cổng đó. Không trang tài liệu tự sinh nào."""
    ung = FastAPI(title="Zero", docs_url=None, redoc_url=None, openapi_url=None)
    ung.state.cong, ung.state.khung = cong, khung
    for cac in bang.values():
        for d in cac:
            if cong not in d.cong:
                continue
            if d.phuong_thuc == "WS":
                ung.add_api_websocket_route(d.duong_dan, d.ham, dependencies=[Depends(_gac(d))])
            else:
                ung.add_api_route(d.duong_dan, d.ham, methods=[d.phuong_thuc], dependencies=[Depends(_gac(d))])
    kiem_du_khai(ung, cong, bang)
    ung.add_middleware(ChanTrangLa, cong=cong, ten_mien=tuple(ten_mien))
    return ung


def dung_hai_ung_dung(khung: Khung, bang: dict, ten_mien=()) -> dict:
    """Hai ứng dụng riêng, cùng một `Khung`: tên cổng -> ứng dụng."""
    return {cong: dung_ung_dung(cong, khung, bang, ten_mien) for cong in CONG}
