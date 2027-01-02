"""Đường web: giao kèo ở THIET-KE.md. Mỗi đường gọi thẳng một hàm nghiệp vụ."""

import asyncio
import json
import mimetypes
import time
from contextlib import asynccontextmanager
from pathlib import PurePath

from fastapi import Body, Depends, FastAPI, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from starlette.exceptions import HTTPException

from . import (
    ban_goc,
    bao,
    dong_co,
    hoi_thoai,
    ket_noi,
    kho,
    khoi_dong,
    luot,
    nguoi,
    nhat_ky,
    telegram,
    tg_bot,
    tg_noi,
    theo_lich,
    trang_tinh,
    trang_zero,
)
from . import mang
from .duong import BANH, ai, bo, can, chi_chu, duoc_vao, qua_https, quan, tu_may_nay, tuy
from .loi import Loi
from .nguoi import la_quan_ly
from .mang import ghi_am, tro_ly
from .mang import tep as tep_mang

WEB = trang_tinh.WEB
TRAN_TEP = 50 * 1024 * 1024
TRAN_GHI_AM = 1024 * 1024 * 1024  # một giờ họp ghi kiểu không nén đã hơn 300 MB


_claude = {"luc": 0.0, "kq": None, "viec": None}


async def _hoi_claude() -> None:
    _claude.update(kq=await dong_co.kiem_claude(), luc=time.monotonic())


async def tinh_trang_claude() -> dict | None:
    """Kết quả tốt nhớ 10 phút, kết quả hỏng nhớ 5 giây để sửa xong là thấy ngay. Hỏi lại ở nền: Claude Code có lúc mất cả chục giây mới đáp, đăng nhập và mở trang không đợi nó.
    Chưa biết là tốt thì nán thêm một giây, hết giây đó thì trả điều biết lần trước. Trống là chưa biết."""
    tot = _claude["kq"] and _claude["kq"]["san_sang"]
    if not _claude["kq"] or time.monotonic() - _claude["luc"] > (600 if tot else 5):
        if not _claude["viec"] or _claude["viec"].done():
            _claude["viec"] = asyncio.create_task(_hoi_claude())
        if not tot:
            await asyncio.wait({_claude["viec"]}, timeout=1)
    return _claude["kq"]


async def _toi(n: dict) -> dict:
    return {
        "nguoi": {
            "ma": n["ma"],
            "ten": n["ten"],
            "la_chu": bool(n["la_chu"]),
            "goi": n["goi"],
            "dang_nhap": n["dang_nhap"],
            "hoi_ten": bool(n["hoi_ten"]),
        },
        "bo_nao": [
            {
                **b,
                "quan_ly": la_quan_ly(b["ma"], n),
                "co_khach": bool(kho.mot(b["ma"], "SELECT 1 FROM kh_kenh WHERE xoa=0")),
                "ai": [
                    x["ten"]
                    for x in kho.doc(
                        "", "SELECT n.ten FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=? ORDER BY n.luc, n.rowid", b["ma"]
                    )
                ],
            }
            for b in nguoi.bo_nao_cua(n["ma"])
        ],
        "claude": await tinh_trang_claude(),
    }


async def _vao(yc: Request, n: dict) -> JSONResponse:
    tra = JSONResponse(await _toi(n))
    tra.set_cookie(BANH, nguoi.mo_phien(n["ma"]), max_age=nguoi.HAN_PHIEN, httponly=True, samesite="lax", path="/", secure=qua_https(yc))
    return tra


@asynccontextmanager
async def _song(app: FastAPI):
    ket_noi.vong = asyncio.get_running_loop()
    nen = [
        asyncio.create_task(v)
        for v in (*(ham() for _, ham in mang.gop("chay_nen")), tinh_trang_claude(), khoi_dong.giu_cong(), theo_lich.canh_gio())
    ]
    await tg_bot.mo_het()
    yield
    nen[-1].cancel()  # đang tắt thì thôi mở việc mới
    await tg_bot.tat_het()
    await luot.dung_het(luot.BI_TAT)
    for v in nen:
        v.cancel()


app = FastAPI(title="Zero", lifespan=_song, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def chi_nhan_tu_may_nay(yc: Request, tiep):
    """Trang web lạ mở trong cùng trình duyệt không gọi được vào Zero."""
    if not yc.url.path.startswith("/su-kien/") and not duoc_vao(yc):  # /su-kien là chỗ dịch vụ ngoài gọi vào, chìa là mã dài trong địa chỉ
        return JSONResponse(
            {
                "loi": "Zero chỉ nhận lời gọi từ chính trang của nó, trên máy này hay ở địa chỉ đã bật trong trang Dùng từ xa.",
                "cach_sua": None,
            },
            403,
        )
    tra = await tiep(yc)
    tra.headers.setdefault("X-Content-Type-Options", "nosniff")
    return tra


# ---------- trang ----------
# Đứng trước mọi đường khác: mở Zero lần đầu là hơn trăm tệp, tệp nào cũng phải dò qua mấy trăm đường khai trước nó thì mất gấp ba
@app.get("/")
def trang():
    if not (WEB / "index.html").exists():
        return HTMLResponse("<meta charset=utf-8><p>Zero đang chạy nhưng thiếu web/index.html.</p>", 503, {"Cache-Control": "no-cache"})
    return HTMLResponse(trang_tinh.trang_goc(), headers={"Cache-Control": "no-cache"})


@app.get("/web/{duong:path}")
async def tep_trang(duong: str, yc: Request):
    if not (tra := trang_tinh.tra(duong, yc)):
        raise Loi("Không có tệp này.", ma=404)
    return tra


def _tra_loi(loi: str, ma: int, cach_sua: str | None = None) -> JSONResponse:
    return JSONResponse({"loi": loi, "cach_sua": cach_sua}, ma)


@app.exception_handler(Loi)
async def _loi(yc: Request, e: Loi):
    return _tra_loi(e.loi, e.ma, e.cach_sua)


@app.exception_handler(RequestValidationError)
async def _loi_thieu(yc: Request, e: RequestValidationError):
    truong = ", ".join(".".join(str(p) for p in l["loc"][1:]) or "thân lời gọi" for l in e.errors())
    return _tra_loi(f"Lời gọi thiếu hoặc sai kiểu ở: {truong}.", 400)


@app.exception_handler(HTTPException)
async def _loi_http(yc: Request, e: HTTPException):
    return _tra_loi("Không có đường này." if e.status_code == 404 else str(e.detail), e.status_code)


@app.exception_handler(Exception)
async def _loi_la(yc: Request, e: Exception):
    nhat_ky.log.error("%s %s hỏng", yc.method, yc.url.path, exc_info=e)
    return _tra_loi(f"Zero gặp lỗi: {type(e).__name__}: {e}", 500, "Thử lại. Nếu vẫn lỗi, xem zero.log trong thư mục dữ liệu.")


# ---------- người và phiên ----------
@app.get("/api/toi")
async def toi(yc: Request):
    return {"lan_dau": True} if nguoi.chua_co_ai() else await _toi(ai(yc))


@app.put("/api/toi")
def doi_toi(goi: str | None = tuy(), ten: str | None = tuy(), n: dict = Depends(ai)):
    """Tên trước, cách gọi sau: cách gọi chép theo tên thì đổi cùng tên."""
    ra = {} if ten is None else {"ten": nguoi.doi_ten(n["ma"], ten), "goi": nguoi.theo_ma(n["ma"])["goi"]}
    return ra if goi is None else ra | {"goi": nguoi.doi_goi(n["ma"], goi)}


@app.post("/api/lan-dau")
async def lan_dau(yc: Request, ten: str = can(), mat_khau: str = can(), ten_bo_nao: str | None = tuy(), dang_nhap: str | None = tuy()):
    return await _vao(yc, await asyncio.to_thread(nguoi.tao, ten, mat_khau, ten_bo_nao, True, dang_nhap))


@app.post("/api/dang-nhap")
async def dang_nhap(yc: Request, ten: str = can(), mat_khau: str = can(), ma_so: str | None = tuy()):
    """`ten`: tên đăng nhập."""
    n = await asyncio.to_thread(nguoi.dang_nhap, ten, mat_khau, not tu_may_nay(yc))
    await asyncio.to_thread(mang.vao_cua, yc, n, ma_so or "")
    return await _vao(yc, n)


@app.post("/api/quen-mat-khau")
def quen_mat_khau(yc: Request, ten: str = can()):
    """Chỉ ngồi trước chính máy chạy Zero mới lấy được mã: mã hiện trên màn hình máy đó, không đi qua mạng."""
    if not tu_may_nay(yc):
        raise Loi("Đặt lại mật khẩu phải làm trên chính máy đang chạy Zero.", "Hoặc nhờ người quản lý máy đặt mật khẩu mới.", 403)
    nguoi.quen(ten)
    return {}


@app.post("/api/dat-lai-mat-khau")
async def dat_lai_mat_khau(yc: Request, ten: str = can(), ma_so: str = can(), moi: str = can()):
    if not tu_may_nay(yc):
        raise Loi("Đặt lại mật khẩu phải làm trên chính máy đang chạy Zero.", ma=403)
    return await _vao(yc, await asyncio.to_thread(nguoi.dat_lai, ten, ma_so, moi))


@app.post("/api/dang-xuat")
def dang_xuat(yc: Request):
    nguoi.dong_phien(yc.cookies.get(BANH, ""))
    tra = JSONResponse({})
    tra.delete_cookie(BANH, path="/")
    return tra


@app.get("/api/nguoi")
def ds_nguoi(n: dict = Depends(chi_chu)):
    return nguoi.danh_sach()


@app.post("/api/nguoi")
def them_nguoi(
    ten: str = can(),
    mat_khau: str = can(),
    ten_bo_nao: str | None = tuy(),
    dung_chung: str | None = tuy(),
    dang_nhap: str | None = tuy(),
    n: dict = Depends(chi_chu),
):
    """dang_nhap trống thì lấy từ tên. dung_chung: mã trợ lý cho người này vào chung, mở Zero là vào đó trước."""
    if dung_chung:
        tro_ly.quan_nguoi(dung_chung, n)  # không có, hay không ở trong đó, thì báo trước khi lập người
    ma = nguoi.tao(ten, mat_khau, ten_bo_nao, False, dang_nhap)["ma"]
    if dung_chung:
        tro_ly.cho_vao_truoc(dung_chung, ma)
    return next(x for x in nguoi.danh_sach() if x["ma"] == ma)


@app.delete("/api/nguoi/{ma}")
def xoa_nguoi(ma: str, n: dict = Depends(chi_chu)):
    nguoi.xoa(ma)
    return {}


@app.post("/api/mat-khau")
def mat_khau(yc: Request, cu: str = can(), moi: str = can(), n: dict = Depends(ai)):
    nguoi.doi_mat_khau(n["ma"], cu, moi, giu=yc.cookies.get(BANH, ""))
    return {}


# ---------- hội thoại ----------
@app.get("/api/hoi-thoai")
def ds_hoi_thoai(tim: str = "", kho: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    return hoi_thoai.danh_sach(b, n["ma"], tim, kho_=kho)


@app.post("/api/hoi-thoai")
def tao_hoi_thoai(n: dict = Depends(ai), b: str = Depends(bo)):
    return {"ma": hoi_thoai.tao(b, n["ma"])}


@app.get("/api/hoi-thoai/{ma}")
def mo_hoi_thoai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return JSONResponse(
        hoi_thoai.mo(b, n["ma"], ma)
    )  # trả thẳng: để FastAPI soi lại từng bước của một việc dài thì vòng sự kiện đứng cả trăm mili giây


@app.patch("/api/hoi-thoai/{ma}")
def doi_ten(ma: str, ten: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.doi(b, n["ma"], ma, ten=ten.strip()[:120])
    return {}


@app.delete("/api/hoi-thoai/{ma}")
def an_hoi_thoai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.doi(b, n["ma"], ma, an=1)
    return {}


@app.post("/api/hoi-thoai/{ma}/lay-lai")
def lay_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.doi(b, n["ma"], ma, an=0)
    return {}


@app.post("/api/hoi-thoai/{ma}/tin")
async def gui_tin(
    ma: str,
    chu: str | None = tuy(),
    tep: list[str] | None = tuy(),
    trang: dict | None = tuy(),
    thoai: bool | None = tuy(),
    n: dict = Depends(ai),
    b: str = Depends(bo),
):
    return await luot.gui(b, n, ma, chu or "", tep or [], trang=trang, thoai=bool(thoai))


@app.get("/api/tin/{ma}/dong")
async def dong_su_kien(ma: str, tu: int = 1, n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.lay_tin(b, n["ma"], ma)

    async def dong():
        async for sk in luot.nghe(b, ma, tu):
            yield json.dumps(sk, ensure_ascii=False) + "\n"

    return StreamingResponse(dong(), media_type="application/x-ndjson", headers={"Cache-Control": "no-store"})


@app.post("/api/tin/{ma}/dung")
async def dung_tin(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.lay_tin(b, n["ma"], ma)
    await luot.dung(ma, b)
    return {}


@app.post("/api/tin/{ma}/thu-lai")
async def thu_lai_tin(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return await luot.thu_lai(b, n, ma)


@app.post("/api/tin/{ma}/sua")
async def sua_tin(ma: str, dung_la: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    return await luot.sua_va_tra_loi_lai(b, n, ma, dung_la)


@app.post("/api/the/{ma}")
async def bam_the(
    ma: str, dong_y: bool = can(), luon: bool | None = tuy(), sua: list[dict] | None = tuy(), n: dict = Depends(ai), b: str = Depends(bo)
):
    return await luot.bam(b, n, ma, dong_y, luon=bool(luon), sua=sua)


# ---------- chuông, việc theo lịch ----------
@app.get("/api/bao")
def ds_bao(hoi_thoai: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    """Trang gọi vài giây một lần. `dau` đổi khi hội thoại đang mở có tin hay thẻ mới mà trang chưa thấy."""
    return {**bao.danh_sach(b, n["ma"]), "dau": luot.dau(b, hoi_thoai), "dau_ds": luot.dau_ds(b, n["ma"])}


@app.post("/api/bao/doc")
def doc_bao(ma: str | None = tuy(), n: dict = Depends(ai), b: str = Depends(bo)):
    bao.da_doc(b, n["ma"], ma)
    return {}


@app.get("/api/viec")
def ds_viec(n: dict = Depends(ai), b: str = Depends(bo)):
    return theo_lich.danh_sach(b, n["ma"])


@app.post("/api/viec")
def dat_viec(than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return theo_lich.ra(b, theo_lich.dat(b, n["ma"], **_truong_viec(than)))


@app.patch("/api/viec/{ma}")
def sua_viec(ma: str, than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return theo_lich.ra(b, theo_lich.sua(b, n["ma"], ma, **_truong_viec(than, "bat")))


def _truong_viec(than: dict, *them: str) -> dict:
    return {k: than.get(k) for k in ("ten", "loi_giao", "kieu", "lich", "gui_cho", "mau", "qua_telegram", "quyen", "mang", *them)}


@app.delete("/api/viec/{ma}")
def xoa_viec(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    theo_lich.dat_xoa(b, n["ma"], ma, True)
    return {}


@app.post("/api/viec/{ma}/lay-lai")
def lay_lai_viec(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    theo_lich.dat_xoa(b, n["ma"], ma, False)
    return {}


@app.post("/api/viec/{ma}/bo-qua")
def bo_qua_viec(ma: str, lay_lai: str | None = tuy(), n: dict = Depends(ai), b: str = Depends(bo)):
    """`lay_lai`: giờ của lần vừa bỏ qua, để đổi ý."""
    return theo_lich.giu_lai(b, n["ma"], ma, lay_lai) if lay_lai else theo_lich.bo_qua(b, n["ma"], ma)


@app.post("/api/viec/{ma}/chay")
async def chay_viec(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    await theo_lich.chay_ngay(b, n["ma"], ma)
    return {}


# ---------- Telegram ----------
@app.get("/api/telegram")
def xem_telegram(b: str = Depends(bo)):
    return tg_noi.ra(b)


@app.post("/api/telegram")
async def noi_telegram(token: str = can(), _: dict = Depends(quan), b: str = Depends(bo)):
    return await tg_noi.noi(b, token)


@app.post("/api/telegram/thu")
async def thu_telegram(_: dict = Depends(quan), b: str = Depends(bo)):
    return await tg_noi.noi_lai(b)


@app.delete("/api/telegram")
async def go_telegram(_: dict = Depends(quan), b: str = Depends(bo)):
    await tg_noi.go(b)
    return {}


@app.post("/api/telegram/ma")
def ma_telegram(n: dict = Depends(ai), b: str = Depends(bo)):
    return telegram.tao_ma(b, n["ma"])


@app.delete("/api/telegram/nguoi/{ma}")
def go_nguoi_telegram(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Điện thoại của mình thì tự gỡ, của người khác thì phải là Quản lý."""
    if not kho.mot(b, "SELECT 1 FROM tg_nguoi WHERE ma=? AND nguoi=?", ma, n["ma"]):
        quan(n, b)
    telegram.go_nguoi(b, ma)
    return {}


@app.get("/api/khoi-dong")
def xem_khoi_dong(n: dict = Depends(chi_chu)):
    return {"bat": khoi_dong.dang_bat()}


@app.post("/api/khoi-dong")
def dat_khoi_dong(bat: bool = can(), n: dict = Depends(chi_chu)):
    khoi_dong.dat(bat)
    return {"bat": khoi_dong.dang_bat()}


# ---------- tệp ----------
@app.post("/api/tep")
def gui_tep(tep: UploadFile, b: str = Depends(bo)):
    if not tep.size:
        raise Loi(
            f"Tệp {PurePath(tep.filename or '').name} trống, không có gì bên trong.", "Mở tệp trên máy xem lại, lưu xong rồi đính lại."
        )
    if (tep.size or 0) > (TRAN_GHI_AM if ghi_am.la_ghi_am(tep.filename or "") else TRAN_TEP):
        raise Loi(
            f"Tệp lớn hơn {'1 GB' if ghi_am.la_ghi_am(tep.filename or '') else '50 MB'}.",
            "Chép thẳng tệp vào thư mục của trợ lý rồi nói tên cho Zero.",
            413,
        )
    dich = luot.cho_tep(b, tep.filename or "")
    with open(dich, "wb") as f:
        while khuc := tep.file.read(1024 * 1024):
            f.write(khuc)
    return {"duong_dan": dich.relative_to(kho.thu_muc_tep(b)).as_posix(), "ten": dich.name, "co": dich.stat().st_size}


@app.get("/api/tep")
def lay_tep(duong_dan: str, b: str = Depends(bo)):
    tep = tep_mang._co(b, duong_dan)  # đã dời chỗ thì theo tới chỗ mới: ảnh trong câu cũ vẫn hiện
    if not tep.is_file():
        raise Loi(f"Không thấy tệp {duong_dan}.", ma=404)
    # Trang HTML do Zero làm ra chạy trong hộp riêng, không dùng được phiên đăng nhập. Trình xem PDF của trình duyệt thì không chạy trong hộp
    hop = {} if tep.suffix.lower() == ".pdf" else {"Content-Security-Policy": "sandbox allow-scripts"}
    return FileResponse(
        tep,
        media_type=mimetypes.guess_type(tep.name)[0] or "application/octet-stream",
        filename=tep.name,
        content_disposition_type="inline",
        headers={**hop, "Cache-Control": "no-cache"},
    )


# ---------- ứng dụng: ai cũng xem phần của mình, nối, gỡ, đổi thì phải là Quản lý ----------
@app.get("/api/ket-noi")
def ds_ket_noi(n: dict = Depends(ai), b: str = Depends(bo)):
    return ket_noi.danh_sach(b, None if la_quan_ly(b, n) else n)


@app.post("/api/ket-noi")
async def them_ket_noi(
    dan_vao: str = can(), ten: str | None = tuy(), bi_mat: dict[str, str] | None = tuy(), n: dict = Depends(quan), b: str = Depends(bo)
):
    return await ket_noi.them(b, dan_vao, ten or "", bi_mat, co_may=nguoi.co_may(n))


@app.patch("/api/ket-noi/{ma}")
async def sua_ket_noi(
    ma: str,
    bat: bool | None = tuy(),
    bi_mat: dict[str, str] | None = tuy(),
    ten: str | None = tuy(),
    n: dict = Depends(quan),
    b: str = Depends(bo),
):
    if not nguoi.co_may(n):
        ket_noi.khong_bien_may(*(bi_mat or {}).values())
    return await ket_noi.sua(b, ma, bat, bi_mat, ten)


@app.delete("/api/ket-noi/{ma}")
def xoa_ket_noi(ma: str, _: dict = Depends(quan), b: str = Depends(bo)):
    ket_noi.xoa(b, ma)
    return {}


@app.post("/api/ket-noi/{ma}/thu")
async def thu_ket_noi(ma: str, _: dict = Depends(quan), b: str = Depends(bo)):
    return await ket_noi.thu(b, ma)


@app.patch("/api/ket-noi/{ma}/cong-cu/{ten:path}")
def dat_hoi_truoc(ma: str, ten: str, hoi_truoc: bool = can(), _: dict = Depends(quan), b: str = Depends(bo)):
    ket_noi.dat_hoi_truoc(b, ma, ten, hoi_truoc)
    return {}


# ---------- mảng cắm thêm ----------
for _, r in mang.gop("router"):
    app.include_router(r)


@app.post("/api/truoc-buoc/{chia}")
def truoc_buoc(chia: str, d: dict = Body()):
    """Claude Code gọi vào đây ngay trước khi ghi tệp hay chạy lệnh máy, và đợi trả lời rồi mới làm."""
    if l := luot.theo_chia(chia):
        if cam := ban_goc.cam_ma(l, d.get("tool_name", ""), d.get("tool_input") or {}):
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": cam}}
        mang.truoc_buoc(l, d.get("tool_name", ""), d.get("tool_input") or {})
    return {}


@app.get("/api/mang")
def ds_mang():
    """Tệp giao diện của từng mảng để trang tự nạp, và tên trang, lời hướng dẫn của từng trang."""
    return {
        "js": sorted(f"/web/js/mang/{p.name}" for p in WEB.glob("js/mang/*.js")),
        "css": sorted(f"/web/mang/{p.name}" for p in WEB.glob("mang/*.css")),
        "huong_dan": {"trang": trang_zero.TRANG, "hop": trang_zero.HOP},
    }
