"""Khung máy chủ: hai ứng dụng, mỗi cổng một đối tượng (phiếu 1.10, bước 2, 3, 5).

- `dung_hai_ung_dung` dựng ứng dụng của cổng tại máy và của cổng ngoài, chỉ từ bảng khai đường. Cổng nào thì lớp
  `ChanTrangLa` của ứng dụng đó đóng dấu cổng đó vào yêu cầu (`request.state.cong`); dấu cổng không đọc từ tiêu đề
  hay địa chỉ nào của yêu cầu. 127.0.0.1 ở cổng ngoài không phải là tại máy.
- `la_tai_may`: vào cổng tại máy VÀ mang dấu đổi từ mã dùng một lần. `dau_hieu` dựng `DauHieu` cho cửa vào.
- `ChanTrangLa` (mã 30.24): `Host` méo hay tên lạ thì 400 ở mọi yêu cầu; yêu cầu ghi và mọi WebSocket mang `Origin`
  khác gốc thì 403. Trang ở localhost cổng khác cũng là trang lạ.
- Đường đòi người (đã đăng nhập, một cấp) do cửa vào của lõi xét (`Khung.cua_vao`); chưa có cửa vào thì trả câu chưa
  mở. `CuaVaoWeb` là cửa web của khung: lấy mã phiên từ bánh phiên, gom mọi mã bộ não trong yêu cầu (địa chỉ, câu
  hỏi, tiêu đề, thân) thành lời xin vào bộ não, rồi hỏi cửa vào của lõi (`loi\\may_chu\\cua_vao.py`); khung không
  tự hỏi Sổ người. Mỗi yêu cầu HTTP là một lượt (`luot_cua`); với WebSocket mỗi tin là một lượt, hàm của đường gọi
  `luot_cua_tin` cho từng tin. Kết nối và ứng dụng không giữ ngữ cảnh người qua lượt.
- Khoá cho AI ngoài (bước 6, mã 30.14) đi trong tiêu đề `Authorization: Bearer <khoá>`. Yêu cầu đã mang khoá thì chỉ
  xét khoá (không xét bánh phiên), chỉ vào được đường có khai `khoa_ai` nhận phạm vi của khoá, và chỉ ở bộ não của
  khoá; cũng đi qua cửa vào của lõi."""

import json
import re
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, HTTPException, WebSocketException
from starlette.requests import HTTPConnection, Request
from starlette.responses import JSONResponse
from starlette.websockets import WebSocket

from loi.hop_dong.chung import TuChoi, ma_dung
from loi.hop_dong.m1_nguoi import DauHieu
from loi.may_chu.cua_vao import BAO_XEM, CAU_CHUA_MO, CHON_BO_NAO, DA_VAO
from loi.may_chu.mo_tai_may import TEN_DAU
from may_chu.khung.khai import AI_CUNG_DUOC, CONG, DA_DANG_NHAP, TAI_MAY, Duong, kiem_du_khai

TEN_PHIEN = "zero_phien"  # bánh phiên của cửa web; tầng đăng nhập (lát 1.11) đặt, giá trị là mã phiên thô
TIEU_DE_BO_NAO = "X-Zero-Bo-Nao"  # màn hình xin vào một bộ não; Sổ người kiểm với vai, không tin
TIEU_DE_CAN, TIEU_DE_BO_NAO_CO = "X-Zero-Can", "X-Zero-Bo-Nao-Co"  # cửa nói với màn hình: cần làm gì trước
THAN_LON_NHAT = 1 << 20  # byte: thân lớn hơn thì khung không đọc để gom mã bộ não
SAU_NHAT = 6  # số tầng lồng của thân mà khung gom mã bộ não
O_DUONG = "zero_duong"  # ô của kết nối WebSocket giữ dòng khai của đường (không giữ người)
TEN_TAI_CHO = ("127.0.0.1", "localhost")
_KHUON_HOST = re.compile(r"(?P<ten>[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?)(?::(?P<cong>[0-9]{1,5}))?")
_DOC = ("GET", "HEAD", "OPTIONS")


class Khung:
    """Thứ mọi hàm xử lý với tới qua `request.app.state.khung`: lõi đã khởi động, lối mở tại máy, và cửa vào
    (`await cua_vao(kết nối, dòng Duong)` trả lượt của người đã niêm dấu, ném lỗi HTTP khi từ chối; lệnh chạy đưa
    `cua_vao_web(cửa vào của lõi)`; trống thì mọi đường đòi người trả câu chưa mở)."""

    def __init__(self, loi, mo_tai_may, cua_vao=None, thu_muc_manh=None):
        self.loi, self.mo_tai_may, self.cua_vao = loi, mo_tai_may, cua_vao
        self.thu_muc_manh = thu_muc_manh  # trống: `web\manh\` của kho code (chỗ cắm, bước 4)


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


def _tu_choi(ket_noi: HTTPConnection, cau: str = CAU_CHUA_MO, ma: int = 403, tieu_de: dict | None = None):
    if ket_noi.scope["type"] == "websocket":
        raise WebSocketException(code=1008, reason=(tieu_de or {}).get(TIEU_DE_CAN, "chua mo"))
    raise HTTPException(status_code=ma, detail=cau, headers=tieu_de)


def _ma_bo_nao_trong(vat, sau: int = SAU_NHAT):
    """Mọi chuỗi có dạng mã bộ não nằm trong `vat` (chuỗi, bảng, danh sách lồng nhau)."""
    if isinstance(vat, str):
        if ma_dung(vat, "bo_nao"):
            yield vat
    elif sau > 0 and isinstance(vat, dict):
        for k, v in vat.items():
            yield from _ma_bo_nao_trong(k, sau - 1)
            yield from _ma_bo_nao_trong(v, sau - 1)
    elif sau > 0 and isinstance(vat, (list, tuple)):
        for v in vat:
            yield from _ma_bo_nao_trong(v, sau - 1)


def _bo_nao_xin(ket_noi: HTTPConnection, than) -> set | None:
    """Mọi mã bộ não yêu cầu này nhắc tới: ở địa chỉ, câu hỏi, tiêu đề, thân. Trống khi tiêu đề bộ não không phải là
    một mã bộ não."""
    tieu_de = ket_noi.headers.getlist(TIEU_DE_BO_NAO)
    if any(not ma_dung(t, "bo_nao") for t in tieu_de):
        return None
    hoi = [o for cap in ket_noi.query_params.multi_items() for o in cap]
    return set(_ma_bo_nao_trong([ket_noi.scope.get("path", "").split("/"), hoi, tieu_de, than]))


async def _than_json(request: Request):
    """Thân của một yêu cầu ghi, đọc thành dữ liệu để gom mã bộ não. Thân không phải JSON thì không có gì để gom."""
    if request.method.upper() in _DOC:
        return None
    dai = request.headers.get("content-length", "")
    if "json" not in request.headers.get("content-type", "").lower() and not (dai.isdigit() and int(dai) <= THAN_LON_NHAT):
        return None
    tho = await request.body()
    if len(tho) > THAN_LON_NHAT:
        _tu_choi(request)
    try:
        return json.loads(tho)
    except ValueError:
        return None


def khoa_ai_cua(ket_noi: HTTPConnection) -> str | None:
    """Chuỗi khoá cho AI ngoài mà yêu cầu này mang ở tiêu đề `Authorization: Bearer ...`; không mang thì trống."""
    loai, _, chu = ket_noi.headers.get("authorization", "").partition(" ")
    return chu.strip() if loai.lower() == "bearer" and chu.strip() else None


def _du_cap(ai_duoc_vao: tuple, nguoi) -> bool:
    """Người đã niêm dấu có được vào đường này không. Tên `tai_may` đi kèm tên khác là điều kiện THÊM."""
    if TAI_MAY in ai_duoc_vao and nguoi.tai_may is not True:
        return False
    return DA_DANG_NHAP in ai_duoc_vao or nguoi.cap in ai_duoc_vao


class CuaVaoWeb:
    """Cửa web của khung, đứng trên cửa vào của lõi. Gọi một lần là một lượt: trả lượt của người đã niêm dấu và đủ
    cấp cho đường, hoặc ném lỗi HTTP (WebSocket: đóng 1008). Đổi mã bộ não ở bất kỳ chỗ nào của yêu cầu chỉ là lời
    xin: Sổ người kiểm với vai; yêu cầu nhắc hai bộ não khác nhau thì chỉ cấp chu được."""

    def __init__(self, cua):
        self._cua = cua

    @staticmethod
    def _nguon(ket_noi: HTTPConnection) -> str:
        return ket_noi.client.host if ket_noi.client else ""

    @staticmethod
    def _dau_hieu(ket_noi: HTTPConnection, bo_nao_chon=None) -> DauHieu:
        return dau_hieu(ket_noi, ket_noi.cookies.get(TEN_PHIEN) or "", bo_nao_chon=bo_nao_chon)

    async def __call__(self, ket_noi: HTTPConnection, d: Duong, than=None):
        if than is None and isinstance(ket_noi, Request):
            than = await _than_json(ket_noi)
        xin = _bo_nao_xin(ket_noi, than)
        if xin is None:
            _tu_choi(ket_noi)
        khoa = khoa_ai_cua(ket_noi)
        if khoa is not None:  # đã mang khoá thì chỉ xét khoá: không rơi về bánh phiên của trình duyệt
            kq = self._cua.luot_khoa_ai(khoa, cong_cua(ket_noi), self._nguon(ket_noi), d.khoa_ai) if d.khoa_ai else None
            if kq is None or kq.loai != DA_VAO:
                _tu_choi(ket_noi)
            nguoi = kq.luot.nguoi()
            if xin - {nguoi.bo_nao} or not _du_cap(d.ai_duoc_vao, nguoi):  # khoá chỉ ở bộ não của nó, kể cả với Chủ
                kq.luot.dong()
                _tu_choi(ket_noi)
            return kq.luot
        chon = next(iter(xin)) if len(xin) == 1 else None
        kq = self._cua.luot("web", self._dau_hieu(ket_noi, chon), self._nguon(ket_noi))
        if kq.loai == BAO_XEM:
            _tu_choi(ket_noi, kq.cau, 403, {TIEU_DE_CAN: BAO_XEM})
        if kq.loai == CHON_BO_NAO:
            _tu_choi(ket_noi, kq.cau, 409, {TIEU_DE_CAN: CHON_BO_NAO, TIEU_DE_BO_NAO_CO: ",".join(kq.bo_nao)})
        if kq.loai != DA_VAO:
            _tu_choi(ket_noi)
        luot = kq.luot
        nguoi = luot.nguoi()
        if (len(xin) > 1 and nguoi.cap != "chu") or not _du_cap(d.ai_duoc_vao, nguoi):
            luot.dong()
            _tu_choi(ket_noi)
        return luot

    def da_hien_bao_xem(self, ket_noi: HTTPConnection) -> bool:
        """Màn hình đã hiện dòng báo quyền xem cho người của phiên này: ghi vào sổ."""
        return self._cua.da_hien_bao_xem("web", self._dau_hieu(ket_noi), self._nguon(ket_noi))


def cua_vao_web(cua) -> CuaVaoWeb:
    """Cửa web của khung trên một cửa vào của lõi (`loi.may_chu.cua_vao.CuaVao`)."""
    return CuaVaoWeb(cua)


def luot_cua(request: Request):
    """Lượt của yêu cầu HTTP này, do bộ gác của đường mở và đóng. Đường không đòi người thì không có lượt."""
    luot = getattr(request.state, "luot", None)
    if luot is None:
        _tu_choi(request)
    return luot


async def luot_cua_tin(websocket: WebSocket, tin=None):
    """WebSocket: mỗi tin là một lượt, nhận diện lại. Hàm của đường gọi cho TỪNG tin, dùng `with` để đóng lượt; `tin`
    là dữ liệu của tin, khung gom mã bộ não trong đó như với thân của yêu cầu. Bị từ chối thì kết nối đóng 1008."""
    d, cua_vao = websocket.scope.get(O_DUONG), websocket.app.state.khung.cua_vao
    if d is None or cua_vao is None:
        _tu_choi(websocket)
    return await cua_vao(websocket, d, tin)


def _gac(d: Duong):
    def khong_can_nguoi(ket_noi: HTTPConnection) -> bool:
        if AI_CUNG_DUOC in d.ai_duoc_vao:
            return True
        if d.ai_duoc_vao == (TAI_MAY,):
            if not la_tai_may(ket_noi):
                _tu_choi(ket_noi)
            return True
        if ket_noi.app.state.khung.cua_vao is None:
            _tu_choi(ket_noi)
        return False

    async def gac_ws(websocket: WebSocket):
        if khong_can_nguoi(websocket):
            return
        websocket.scope[O_DUONG] = d
        luot = await websocket.app.state.khung.cua_vao(websocket, d)
        if luot is not None:  # bộ gác chỉ xét lúc mở kết nối; từng tin nhận diện lại bằng `luot_cua_tin`
            luot.dong()

    async def gac(request: Request):
        if khong_can_nguoi(request):
            yield
            return
        luot = await request.app.state.khung.cua_vao(request, d)
        request.state.luot = luot
        try:
            yield
        finally:
            request.state.luot = None
            if luot is not None:
                luot.dong()

    return gac_ws if d.phuong_thuc == "WS" else gac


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


async def _tang_duoi_tu_choi(ket_noi: HTTPConnection, loi: Exception):
    """Tầng dưới từ chối (`TuChoi`) giữa một lượt mà hàm của đường không tự xử: trả câu chưa mở, không đưa lời của
    lỗi ra ngoài (lời đó có thể nhắc mã người, mã bộ não)."""
    if ket_noi.scope["type"] == "websocket":
        return await ket_noi.close(code=1008)
    return JSONResponse({"detail": CAU_CHUA_MO}, status_code=403)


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
    ung.add_exception_handler(TuChoi, _tang_duoi_tu_choi)
    ung.add_middleware(ChanTrangLa, cong=cong, ten_mien=tuple(ten_mien))
    return ung


def dung_hai_ung_dung(khung: Khung, bang: dict, ten_mien=()) -> dict:
    """Hai ứng dụng riêng, cùng một `Khung`: tên cổng -> ứng dụng."""
    return {cong: dung_ung_dung(cong, khung, bang, ten_mien) for cong in CONG}
