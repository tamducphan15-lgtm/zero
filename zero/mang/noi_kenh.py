"""Nối kênh bằng nút của hãng thay cho dán mã: đăng nhập Facebook rồi chọn Trang, cấp quyền Zalo OA.

App ID và App secret của ứng dụng cất mã hoá ở `kh_ung`, dùng lại cho mọi Trang, mọi lần cấp quyền sau. Mã vừa được cấp chỉ nằm trong bộ nhớ tới khi người chọn Trang, không ra trình duyệt.
Người quay về ở tên miền của Zero, nơi trình duyệt có khi chưa đăng nhập, nên `state` là bằng chứng duy nhất: ngẫu nhiên, 15 phút, dùng một lần.

Meta: developers.facebook.com/docs/facebook-login/guides/advanced/manual-flow. Zalo: OAuth v4 kèm PKCE."""

import base64
import hashlib
import html
import secrets
import time
from datetime import datetime
from urllib.parse import urlencode

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse

from .. import duong, kho, khoa, nhat_ky
from ..duong import bo, can, quan, tuy
from ..loi import Loi
from . import khach, kenh_messenger as meta, kenh_zalo_oa as zalo
from .ung_dung import _TRANG

HAN = 900  # giây từ lúc bấm nút tới lúc chọn xong Trang
QUYEN = {"tin": ("pages_show_list", "pages_messaging", "pages_manage_metadata", "business_management"), "binh_luan": meta.QUYEN_BL}
HANG = {"meta": "Facebook", "zalo": "Zalo"}
TRAN_TRANG = 500
_cho: dict[str, dict] = {}  # state → {hang, b, nguoi, ung, ve, pkce, het}
_ket: dict[
    tuple[str, str, str], dict
] = {}  # (trợ lý, người, hãng) → lần cấp quyền gần nhất: {trang_thai: cho | chon | xong | loi, loi, trang, het}


def _ung(b: str, hang: str) -> dict:
    h = kho.mot(b, "SELECT bi_mat FROM kh_ung WHERE hang=?", hang)
    return khoa.giai(h["bi_mat"]) if h else {}


def _hang(hang: str) -> str:
    if hang not in HANG:
        raise Loi("Không có cách nối này.", ma=404)
    return hang


def _goc() -> str:
    """Địa chỉ https mà hãng gọi tới được. Trống là chưa bật tên miền."""
    cach, goc = duong.dia_chi_gui()
    return goc if cach == "mien" and goc.startswith("https://") else ""


def _don() -> None:
    nay = time.monotonic()
    for so in (_cho, _ket):
        for k in [k for k, v in so.items() if v["het"] < nay]:
            del so[k]


# ---------- đường web ----------
router = APIRouter()


@router.get("/api/khach/noi/{hang}")
def xem(hang: str, n: dict = Depends(quan), b: str = Depends(bo)):
    """Đã khai ứng dụng chưa, hai địa chỉ phải dán ở trang của hãng, và lần cấp quyền đang tới đâu."""
    _don()
    u, goc, k = _ung(b, _hang(hang)), _goc(), _ket.get((b, n["ma"], hang), {})
    return {
        "app": u.get("app", ""),
        "co_bi_mat": bool(u.get("bi_mat_app")),
        "xac_thuc": u.get("xac_thuc", ""),
        "goc": goc,
        "tam": ".trycloudflare.com" in goc,
        "ve": f"{goc}/s/ve/{hang}" if goc else "",
        "rieng_tu": f"{goc}/s/tiem/quyen-rieng-tu" if goc else "",
        "trang_thai": k.get("trang_thai", ""),
        "loi": k.get("loi", ""),
        "kenh": k.get("kenh", ""),
        "trang": [
            {
                "ma": t["id"],
                "ten": t.get("name") or t["id"],
                "anh": ((t.get("picture") or {}).get("data") or {}).get("url", ""),
                "da_noi": _da_noi(b, t),
            }
            for t in k.get("trang", [])
        ],
    }


def _da_noi(b: str, t: dict) -> list[str]:
    return ["messenger"] if kho.mot(b, "SELECT 1 FROM kh_kenh WHERE loai='messenger' AND ngoai=? AND xoa=0", str(t["id"])) else []


@router.put("/api/khach/noi/{hang}", dependencies=[Depends(quan)])
async def khai(hang: str, app: str = can(), bi_mat_app: str = can(), xac_thuc: str | None = tuy(), b: str = Depends(bo)):
    """Cất ứng dụng của tiệm. Meta thì gọi thử ngay; Zalo không có cách thử trước khi cấp quyền."""
    app, bi_mat_app, cu = app.strip(), bi_mat_app.strip(), _ung(b, _hang(hang))
    if not bi_mat_app and app == cu.get("app"):
        bi_mat_app = cu["bi_mat_app"]  # chỉ sửa ô khác: không bắt dán lại mã bí mật
    if not app.isdigit() or not bi_mat_app:
        raise Loi("App ID là một dãy số, App secret không được trống.")
    if hang == "meta":
        await meta.goi(meta.cua_app({"app": app, "bi_mat_app": bi_mat_app}), "GET", app, params={"fields": "id,name"})
    du = {"app": app, "bi_mat_app": bi_mat_app} | (
        {"xac_thuc": zalo.ma_xac_thuc(xac_thuc.strip()) if xac_thuc is not None else cu.get("xac_thuc", "")} if hang == "zalo" else {}
    )
    kho.ghi(b, "INSERT OR REPLACE INTO kh_ung(hang, bi_mat, luc) VALUES(?,?,?)", hang, khoa.ma_hoa(du), kho.bay_gio())
    return {}


@router.post("/api/khach/noi/{hang}/mo")
def mo(hang: str, binh_luan: bool | None = tuy(), n: dict = Depends(quan), b: str = Depends(bo)):
    """Địa chỉ trang cấp quyền của hãng, để mở ở thẻ mới."""
    _don()
    u, goc = _ung(b, _hang(hang)), _goc()
    if not u:
        raise Loi("Chưa có App ID và App secret.")
    if not goc:
        raise Loi(f"{HANG[hang]} chỉ quay về được một địa chỉ https.", "Bật tên miền riêng ở trang Dùng từ xa trước.")
    ve, state, pkce = f"{goc}/s/ve/{hang}", secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    _cho[state] = {"hang": hang, "b": b, "nguoi": n["ma"], "ung": u, "ve": ve, "pkce": pkce, "het": time.monotonic() + HAN}
    _ket[(b, n["ma"], hang)] = {"trang_thai": "cho", "het": time.monotonic() + HAN}
    if hang == "zalo":
        thach = base64.urlsafe_b64encode(hashlib.sha256(pkce.encode()).digest()).decode().rstrip("=")
        return {
            "url": "https://oauth.zaloapp.com/v4/oa/permission?"
            + urlencode({"app_id": u["app"], "redirect_uri": ve, "code_challenge": thach, "state": state})
        }
    quyen = [*QUYEN["tin"], *(QUYEN["binh_luan"] if binh_luan is not False else ())]
    return {
        "url": f"https://www.facebook.com/{meta.GOC.rsplit('/', 1)[1]}/dialog/oauth?"
        + urlencode(
            {
                "client_id": u["app"],
                "redirect_uri": ve,
                "state": state,
                "response_type": "code",
                "auth_type": "rerequest",
                "scope": ",".join(quyen),
            }
        )
    }


@router.get("/s/ve/{hang}")
async def ve(hang: str, state: str = "", code: str = "", error: str = "", error_description: str = ""):
    """Người vừa bấm đồng ý ở trang của hãng quay về đây."""
    _don()
    c = _cho.pop(state, None)
    if not c or c["hang"] != hang:
        return _trang(False, "Lần cấp quyền này đã cũ hoặc không phải do Zero mở. Quay lại Zero, bấm lần nữa.")
    ket = _ket[(c["b"], c["nguoi"], hang)] = {"trang_thai": "loi", "loi": "", "het": time.monotonic() + HAN}
    if error or not code:
        ket["loi"] = (
            "Đã bấm từ chối, chưa nối gì cả."
            if error in ("access_denied", "")
            else f"{HANG[hang]} không cho: {error_description or error}"[:300]
        )
        return _trang(False, ket["loi"])
    try:
        if hang == "zalo":
            cap = await zalo.doi_ma(
                c["ung"], "Quay lại Zero, bấm Cấp quyền lần nữa.", code=code, grant_type="authorization_code", code_verifier=c["pkce"]
            )
            k = await khach.noi_kenh(
                c["b"],
                "zalo_oa",
                {
                    "app": c["ung"]["app"],
                    "bi_mat_app": c["ung"]["bi_mat_app"],
                    "xac_thuc": c["ung"].get("xac_thuc", ""),
                    "lam_moi": cap["lam_moi"],
                },
                them=cap,
            )
            ket |= {"trang_thai": "xong", "kenh": k["ma"]}
            return _trang(True, f"Đã nối {k['ten']}. Quay lại Zero làm nốt bước nhận tin.")
        ds = await _cac_trang(c["ung"], code, c["ve"])
        if not ds:
            raise Loi(
                "Tài khoản này không quản lý Trang nào, hoặc chưa tích Trang nào trên màn của Facebook.",
                "Đăng nhập lại, bấm chọn Trang rồi đồng ý.",
            )
        ket |= {"trang_thai": "chon", "trang": ds, "ung": c["ung"]}
        return _trang(True, f"Facebook cho Zero thấy {len(ds)} Trang. Quay lại Zero để chọn.")
    except Loi as e:
        ket["loi"] = " ".join(filter(None, (e.loi, e.cach_sua)))
        return _trang(False, ket["loi"])


def _trang(tot: bool, chu: str) -> HTMLResponse:
    return HTMLResponse(
        _TRANG.format(
            tieu_de="Đã cấp quyền" if tot else "Chưa nối được", chu=html.escape(chu), dong="setTimeout(() => close(), 1500)" if tot else ""
        ),
        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Robots-Tag": "noindex"},
    )


async def _cac_trang(u: dict, code: str, ve_: str) -> list[dict]:
    """Mã đăng nhập → mã dài hạn của người → các Trang họ quản lý kèm mã riêng từng Trang. Mã đi trong thân, không nằm trong địa chỉ."""
    app = {"client_id": u["app"], "client_secret": u["bi_mat_app"]}
    ngan = await meta.goi(meta.cua_app(u), "POST", "oauth/access_token", data={**app, "redirect_uri": ve_, "code": code})
    dai = await meta.goi(
        meta.cua_app(u),
        "POST",
        "oauth/access_token",
        data={**app, "grant_type": "fb_exchange_token", "fb_exchange_token": ngan["access_token"]},
    )
    ds, sau = [], ""
    while len(ds) < TRAN_TRANG:
        d = await meta.goi(
            {"token": dai["access_token"]},
            "GET",
            "me/accounts",
            params={"fields": "id,name,access_token,picture{url}", "limit": 100, **({"after": sau} if sau else {})},
        )
        ds += [t for t in d.get("data") or [] if t.get("access_token")]
        sau = ((d.get("paging") or {}).get("cursors") or {}).get("after") if (d.get("paging") or {}).get("next") else ""
        if not sau:
            break
    return ds


@router.post("/api/khach/noi/meta/chon")
async def chon(messenger: list[str] | None = tuy(), n: dict = Depends(quan), b: str = Depends(bo)):
    """Nối các Trang vừa chọn. Trang nào hỏng thì nói riêng Trang đó, các Trang khác vẫn nối."""
    _don()
    ket = _ket.get((b, n["ma"], "meta"), {})
    if ket.get("trang_thai") != "chon":
        raise Loi("Lần đăng nhập này đã cũ.", "Bấm Đăng nhập Facebook lần nữa.", 409)
    trang, ra = {t["id"]: t for t in ket["trang"]}, []
    for ma in messenger or []:
        if not (t := trang.get(ma)):
            continue
        try:
            k = await khach.noi_kenh(
                b,
                "messenger",
                {"trang": ma, "token": t["access_token"], "bi_mat_app": ket["ung"]["bi_mat_app"]},
                them={"app": ket["ung"]["app"]},
            )
            ra.append({"ma": k["ma"], "ten": k["ten"], "loi": k["loi"], "cach_sua": k["cach_sua"]})
        except Loi as e:
            ra.append({"ma": "", "ten": t.get("name") or ma, "loi": e.loi, "cach_sua": e.cach_sua or ""})
    if not ra:
        raise Loi("Chưa chọn Trang nào.")
    if any(x["ma"] for x in ra):
        del _ket[(b, n["ma"], "meta")]
        nhat_ky.ghi(b, "Nối Trang Facebook", ", ".join(x["ten"] for x in ra if x["ma"]))
    return ra


@router.get("/s/tiem/quyen-rieng-tu")
def rieng_tu():
    """Meta và Zalo đòi một trang chính sách trước khi cho ứng dụng chạy thật."""
    if not any(kho.mot(b, "SELECT 1 FROM kh_ung") for b in kho.moi_bo_nao()):
        raise Loi("Không có trang này.", ma=404)
    y = [
        "Khi khách nhắn tin hay bình luận, tiệm lưu nội dung, tên hiển thị, và số điện thoại, địa chỉ nếu khách tự cho.",
        "Dữ liệu chỉ dùng để trả lời khách và làm đơn khách đặt. Một trợ lý AI có thể soạn hoặc gửi câu trả lời.",
        f"Tin nhắn được giữ tối đa {khach.GIU_THANG} tháng rồi tự xoá. Tiệm không bán dữ liệu cho ai.",
        "Muốn xoá dữ liệu của mình, khách nhắn cho tiệm câu: xoá dữ liệu của tôi. Tiệm xoá tin, ảnh và hồ sơ của khách đó.",
    ]
    return HTMLResponse(
        _TRANG.format(
            tieu_de="Chính sách quyền riêng tư", chu="<br><br>".join(y) + f"<br><br>Cập nhật {datetime.now():%m/%Y}.", dong=""
        ).replace("text-align:center", "text-align:left")
    )
