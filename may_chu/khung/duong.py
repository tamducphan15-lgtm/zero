"""Đường của chính khung (phần `_khung`): trang báo máy chủ đang sống, lối mở tại máy, và hai đường của cửa vào
(người của phiên này là ai; ghi đã thấy dòng báo quyền xem). Lát này chưa có trang nào khác (phiếu 1.10, mục 9)."""

from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse

from loi.hop_dong.m1_nguoi import DONG_BAO_XEM
from loi.may_chu.mo_tai_may import DUONG_DOI_MA, DUONG_VAO, DUONG_XIN_MA, LENH_MO, TEN_DAU
from may_chu.khung.khai import AI_CUNG_DUOC, DA_DANG_NHAP, Duong
from may_chu.khung.ung_dung import CAU_CHUA_MO, cong_cua, cong_nguon, la_tai_may, luot_cua

_KHUON = ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, '
          'initial-scale=1"><title>Zero</title></head><body style="font-family:system-ui,sans-serif;max-width:40rem;'
          'margin:3rem auto;padding:0 1rem;line-height:1.5"><h1>{tieu_de}</h1>{than}</body></html>')
_TRANG_VAO = _KHUON.format(tieu_de="Zero đang sống", than=(
    '<p id="loi">Đang mở Zero trên máy này...</p><script>\n'
    "const ma = new URLSearchParams(location.hash.slice(1)).get('ma');\n"
    "history.replaceState(null, '', location.pathname);\n"
    "const hong = () => { document.getElementById('loi').textContent = 'Mã mở đã dùng hoặc đã quá 60 giây. Chạy lại "
    "lệnh mở Zero trên máy: " + LENH_MO.replace("\\", "\\\\") + "'; };\n"
    "if (!ma) hong(); else fetch('" + DUONG_DOI_MA + "', {method: 'POST', headers: {'Content-Type': 'application/json'},"
    " body: JSON.stringify({ma})}).then(tl => { if (tl.ok) location.replace('/'); else hong(); }).catch(hong);\n"
    "</script>"))


async def song(request: Request):
    return {"song": True, "cong": cong_cua(request), "tai_may": la_tai_may(request)}


async def trang_song(request: Request):
    dong = []
    if la_tai_may(request):
        dong.append("Anh đang ở tại máy.")
        loi = request.app.state.khung.loi
        tt = None if loi is None else loi.tinh_trang()
        if tt is not None and not tt.co_chu:
            dong.append("Chưa có Chủ: Zero chưa có tài khoản nào.")
        elif tt is not None:
            dong.append("Đã có Chủ. Sổ vết của kho hệ thống: " + ("lành." if tt.so_vet_lanh else "HỎNG."))
    return HTMLResponse(_KHUON.format(tieu_de="Zero đang sống", than="".join(f"<p>{d}</p>" for d in dong)))


async def trang_vao(request: Request):
    return HTMLResponse(_TRANG_VAO, headers={"Cache-Control": "no-store"})


async def _than(request: Request) -> dict:
    try:
        than = await request.json()
    except Exception:
        return {}
    return than if isinstance(than, dict) else {}


def _khong() -> JSONResponse:
    return JSONResponse({"detail": CAU_CHUA_MO}, status_code=403, headers={"Cache-Control": "no-store"})


async def xin_ma(request: Request):
    than = await _than(request)
    ma = request.app.state.khung.mo_tai_may.xin_ma(than.get("luc"), than.get("chung"), cong_cua(request),
                                                    cong_nguon(request))
    return _khong() if ma is None else JSONResponse({"ma": ma}, headers={"Cache-Control": "no-store"})


async def doi_ma(request: Request):
    than = await _than(request)
    dau = request.app.state.khung.mo_tai_may.doi_ma(than.get("ma"), cong_cua(request), cong_nguon(request))
    if dau is None:
        return _khong()
    tl = JSONResponse({"tai_may": True}, headers={"Cache-Control": "no-store"})
    tl.set_cookie(TEN_DAU, dau, httponly=True, samesite="strict", path="/")
    return tl


async def toi(request: Request):
    """Người của phiên này, theo Sổ người, ở lượt này."""
    ng = luot_cua(request).nguoi()
    return JSONResponse({"nguoi": ng.nguoi, "cap": ng.cap, "bo_nao": ng.bo_nao, "cua": ng.cua, "tai_may": ng.tai_may},
                        headers={"Cache-Control": "no-store"})


async def ghi_da_thay(request: Request):
    """Màn hình gọi SAU KHI đã hiện đúng dòng báo quyền xem cho người của phiên này."""
    cua_vao = request.app.state.khung.cua_vao
    if cua_vao is None or not hasattr(cua_vao, "da_hien_bao_xem") or not cua_vao.da_hien_bao_xem(request):
        return _khong()
    return JSONResponse({"da_thay": True, "dong_bao": DONG_BAO_XEM}, headers={"Cache-Control": "no-store"})


# Lối mở tại máy chỉ có ở cổng tại máy. Ba đường đó để `ai_cung_duoc` vì chính chúng là chỗ lấy dấu: thứ được xét là
# lời chứng của chìa và mã dùng một lần, trong `loi\may_chu\mo_tai_may.py`.
DUONG = [
    Duong("GET", "/", trang_song, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", "/song", song, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", DUONG_VAO, trang_vao, ai_duoc_vao=AI_CUNG_DUOC, cong=("tai_may",)),
    Duong("POST", DUONG_XIN_MA, xin_ma, ai_duoc_vao=AI_CUNG_DUOC, cong=("tai_may",)),
    Duong("POST", DUONG_DOI_MA, doi_ma, ai_duoc_vao=AI_CUNG_DUOC, cong=("tai_may",)),
    # Cửa vào. Đường ghi đã thấy dòng báo để `ai_cung_duoc` vì người chưa thấy dòng báo thì chưa qua được bộ gác nào:
    # chính cửa vào của lõi xét phiên của họ.
    Duong("GET", "/vao/toi", toi, ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/vao/da-thay-bao-xem", ghi_da_thay, ai_duoc_vao=AI_CUNG_DUOC),
]
