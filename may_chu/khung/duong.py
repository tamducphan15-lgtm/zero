"""Đường của chính khung (phần `_khung`): trang báo máy chủ đang sống, lối mở tại máy, và hai đường của cửa vào
(người của phiên này là ai; ghi đã thấy dòng báo quyền xem), ba đường của chỗ cắm (bước 4), và hai đường của khoá cho
AI ngoài (bước 6: tạo, thu hồi). Lát này chưa có trang nào khác (phiếu 1.10, mục 9)."""

from starlette.requests import Request
import re
from pathlib import Path

from starlette.responses import HTMLResponse, JSONResponse, Response

from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import DONG_BAO_XEM
from loi.may_chu.cua_vao import HAN_KHOA_AI, HAN_KHOA_AI_DAI_NHAT, NGAY, PHAM_VI_KHOA_AI, khoa_ai_moi
from loi.may_chu.mo_tai_may import DUONG_DOI_MA, DUONG_VAO, DUONG_XIN_MA, LENH_MO, TEN_DAU
from may_chu.khung import cho_cam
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


# Tệp tĩnh của các trang (lát 1.13): bảng biến `web\\mau.css` và các tệp `.html`, `.css`, `.js` ngay dưới một thư mục của
# `web\\trang\\`. Tên thư mục và tên tệp chỉ gồm chữ thường, số, gạch nối: không có đường leo ra ngoài.
_WEB = Path(__file__).resolve().parents[2] / "web"
_TEN_TEP = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
_KIEU_TEP = {"html": "text/html; charset=utf-8", "css": "text/css; charset=utf-8",
             "js": "text/javascript; charset=utf-8"}
_TIEU_DE_TEP = {"Cache-Control": "no-cache", "X-Content-Type-Options": "nosniff"}
DUONG_DANG_NHAP = "/dang-nhap"
# Trang chủ dẫn sang trang đăng nhập (lát 1.13): chưa vào thì module dưới đây tự chuyển sang trang đăng nhập, vào
# rồi thì nó thay dòng này bằng lời chào kèm tên theo sổ.
THE_CHAO = ('<p id="chao"><a href="' + DUONG_DANG_NHAP + '">Đăng nhập</a></p>'
            '<script type="module" src="/trang/dang-nhap/chu.js"></script>')
CHO_CAM_TRANG_SONG = "_khung"  # chỗ cắm của trang báo sống: mảnh nằm ở `web\\manh\\_khung\\`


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
    than = "".join(f"<p>{d}</p>" for d in dong) + THE_CHAO + cho_cam.the_cho_cam(CHO_CAM_TRANG_SONG) + cho_cam.THE_NAP
    return HTMLResponse(_KHUON.format(tieu_de="Zero đang sống", than=than))


def _khong_co_tep() -> JSONResponse:
    return JSONResponse({"detail": "Không có tệp này."}, status_code=404, headers=_TIEU_DE_TEP)


def _dua_tep(tep: Path, duoi: str) -> Response:
    try:
        return Response(tep.read_bytes(), media_type=_KIEU_TEP[duoi], headers=_TIEU_DE_TEP)
    except OSError:
        return _khong_co_tep()


async def mau_css(request: Request):
    """Bảng biến màu, chữ, khoảng cách mà mọi trang nạp."""
    return _dua_tep(_WEB / "mau.css", "css")


async def tep_trang(request: Request, trang: str, tep: str):
    """Một tệp tĩnh của một trang: `web\\trang\\<trang>\\<tên>.<html, css hay js>`."""
    ten, _, duoi = tep.rpartition(".")
    if duoi not in _KIEU_TEP or not _TEN_TEP.fullmatch(ten) or not _TEN_TEP.fullmatch(trang):
        return _khong_co_tep()
    return _dua_tep(_WEB / "trang" / trang / f"{ten}.{duoi}", duoi)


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


def _sai(cau: str) -> JSONResponse:
    return JSONResponse({"detail": cau}, status_code=400, headers={"Cache-Control": "no-store"})


async def tao_khoa_ai(request: Request):
    """Tạo một khoá cho AI ngoài ở bộ não của lượt này, cho chính người bấm hoặc cho người nêu ở ô `nguoi`. Ai tạo được
    cho ai là luật của Sổ người (chỉ Chủ; cho chính Chủ thì phải ngồi tại máy). Chuỗi thô trả về đúng lần này; Sổ
    người chỉ giữ bản băm. Đường này không khai `khoa_ai`: khoá không tạo được khoá khác."""
    luot, than = luot_cua(request), await _than(request)
    ng, pham_vi, han_ngay = luot.nguoi(), than.get("pham_vi"), than.get("han_ngay", HAN_KHOA_AI // NGAY)
    if type(pham_vi) is not str or pham_vi not in PHAM_VI_KHOA_AI:
        return _sai("Phạm vi của khoá phải là một trong: " + ", ".join(PHAM_VI_KHOA_AI) + ".")
    if type(han_ngay) is not int or not 0 < han_ngay <= HAN_KHOA_AI_DAI_NHAT // NGAY:
        return _sai(f"Hạn của khoá tính bằng ngày, từ 1 tới {HAN_KHOA_AI_DAI_NHAT // NGAY}.")
    cho_ai = than.get("nguoi", ng.nguoi)
    if type(cho_ai) is not str:
        return _sai("Ô người phải là mã của một người.")
    khoa = khoa_ai_moi(pham_vi, ng.bo_nao, luot.luc, han_ngay * NGAY)
    ma = request.app.state.khung.loi.so.them_cua_vao(ng, cho_ai, "khoa_ai", khoa, luot.luc)
    return JSONResponse({"ma": ma, "khoa": khoa, "nguoi": cho_ai, "bo_nao": ng.bo_nao, "pham_vi": pham_vi,
                         "het_han": luot.luc + han_ngay * NGAY}, headers={"Cache-Control": "no-store"})


async def thu_hoi_khoa_ai(request: Request, ma: str):
    """Thu hồi một khoá theo mã cửa vào của nó: lượt kế của khoá đó bị từ chối. Ai thu hồi được là luật của Sổ người.
    Chỉ nhận cửa loại khoá AI: mã của cửa Telegram, Zalo hay cửa khác thì trả như không có (lát 1.11)."""
    luot, so = luot_cua(request), request.app.state.khung.loi.so
    ng = luot.nguoi()
    if so.loai_cua_vao(ma) != "khoa_ai":
        return _khong()
    try:
        so.thu_hoi_cua_vao(ng, ma, luot.luc)
    except TuChoi:
        return _khong()
    return JSONResponse({"thu_hoi": True}, headers={"Cache-Control": "no-store"})


# Lối mở tại máy chỉ có ở cổng tại máy. Ba đường đó để `ai_cung_duoc` vì chính chúng là chỗ lấy dấu: thứ được xét là
# lời chứng của chìa và mã dùng một lần, trong `loi\may_chu\mo_tai_may.py`.
DUONG = [
    Duong("GET", "/", trang_song, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", "/song", song, ai_duoc_vao=AI_CUNG_DUOC),
    # Tệp tĩnh của các trang (lát 1.13): code của giao diện, không mang dữ liệu của ai.
    Duong("GET", "/mau.css", mau_css, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", "/trang/{trang}/{tep}", tep_trang, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", DUONG_VAO, trang_vao, ai_duoc_vao=AI_CUNG_DUOC, cong=("tai_may",)),
    Duong("POST", DUONG_XIN_MA, xin_ma, ai_duoc_vao=AI_CUNG_DUOC, cong=("tai_may",)),
    Duong("POST", DUONG_DOI_MA, doi_ma, ai_duoc_vao=AI_CUNG_DUOC, cong=("tai_may",)),
    # Cửa vào. Đường ghi đã thấy dòng báo để `ai_cung_duoc` vì người chưa thấy dòng báo thì chưa qua được bộ gác nào:
    # chính cửa vào của lõi xét phiên của họ.
    Duong("GET", "/vao/toi", toi, ai_duoc_vao=DA_DANG_NHAP, khoa_ai=PHAM_VI_KHOA_AI),
    Duong("POST", "/vao/da-thay-bao-xem", ghi_da_thay, ai_duoc_vao=AI_CUNG_DUOC),
    # Chỗ cắm (bước 4): tệp nạp, danh sách mảnh của một chỗ cắm, tệp của một mảnh. Mảnh là code của giao diện.
    Duong("GET", cho_cam.DUONG_NAP, cho_cam.nap, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", cho_cam.DUONG_DS, cho_cam.ds_manh, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", cho_cam.DUONG_MANH, cho_cam.tep_manh, ai_duoc_vao=AI_CUNG_DUOC),
    # Khoá cho AI ngoài (bước 6). Hai đường này không khai `khoa_ai`: khoá không tạo, không thu hồi được khoá.
    Duong("POST", "/khoa-ai", tao_khoa_ai, ai_duoc_vao=DA_DANG_NHAP),
    Duong("DELETE", "/khoa-ai/{ma}", thu_hoi_khoa_ai, ai_duoc_vao=DA_DANG_NHAP),
]
