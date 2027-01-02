"""Đăng nhập vào ứng dụng qua trang của hãng, theo chuẩn MCP Authorization bản 2026-07-28 (modelcontextprotocol.io/specification/2026-07-28/basic/authorization).

Dò (RFC 9728, RFC 8414), tự đăng ký ứng dụng khách (RFC 7591) nếu hãng cho, PKCE S256, `resource` (RFC 8707), so `iss` (RFC 9207), tự làm mới token.
Lớp `OAuthClientProvider` của thư viện không hợp ở đây: nó chờ người đăng nhập ngay trong lời gọi, và mở lại chương trình là quên hạn của token. Mượn các hàm dò của nó.
Mọi thứ nằm mã hoá trong cột `dang_nhap`: {hang, khach, cho, token, cho_sua}. `cho_sua`: người dùng đã cho cả quyền sửa, không có thì mục khai `quyen` trong kho chỉ được xem."""

import asyncio
import json
import re
import secrets
import time
from urllib.parse import quote, urlencode, urlsplit

import httpx
from mcp.client.auth import utils as chuan
from mcp.client.auth.oauth2 import PKCEParameters
from mcp.shared.auth_utils import check_resource_allowed, resource_url_from_server_url

from . import goi_web, ket_noi, kho, kho_ung_dung, khoa, luot
from .loi import Loi

DUONG_VE = "/api/ket-noi/dang-nhap/ve"
HAN_CHO, SOM = 1800, 60  # giây: đợi người đăng nhập, làm mới sớm hơn hạn
GOOGLE = "https://accounts.google.com"
_khoa: dict[str, asyncio.Lock] = {}
_dang_doi: set[str] = set()  # ứng dụng đang đổi mã lấy token và nối thử


class CanDangNhap(Loi):
    def __init__(self, loi: str, cach_sua: str = "Mở trang Ứng dụng, bấm Đăng nhập ở ứng dụng này."):
        super().__init__(loi, cach_sua)


class CanMaUngDung(Loi):
    """Hãng không cho Zero tự đăng ký: người dùng tạo một ứng dụng ở trang của hãng rồi dán mã vào."""


def dia_chi_ve() -> str:
    return f"http://localhost:{luot.cong}{DUONG_VE}"


def _an_toan(url) -> bool:
    u = urlsplit(url) if isinstance(url, str) else None
    return bool(u and u.hostname and (u.scheme == "https" or u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1")))


# ---------- dò ----------
async def do(url: str, tra: httpx.Response | None = None) -> dict | None:
    """Máy chủ MCP này đăng nhập ở đâu. Trống là nó không đăng nhập qua trình duyệt. `tra` là câu trả lời 401 của nó, nếu có."""
    async with goi_web.khach(timeout=15, follow_redirects=True) as k:
        prm, resource, scope = None, "", chuan.extract_scope_from_www_auth(tra) if tra else None
        for d in chuan.build_protected_resource_metadata_discovery_urls(
            chuan.extract_resource_metadata_from_www_auth(tra) if tra else None, url
        ):
            if (
                (j := await _json(k, d))
                and j.get("authorization_servers")
                and check_resource_allowed(resource_url_from_server_url(url), str(j.get("resource") or url))
            ):
                prm, resource = j, str(j.get("resource") or "")
                break
        noi_cap = str(prm["authorization_servers"][0]) if prm else ""
        for d in chuan.build_oauth_authorization_server_metadata_discovery_urls(noi_cap or None, url):
            j = await _json(k, d)
            if (
                j
                and _an_toan(j.get("authorization_endpoint"))
                and _an_toan(j.get("token_endpoint"))
                and (not noi_cap or chuan.issuers_match(str(j.get("issuer")), noi_cap))
            ):
                break
        else:
            return None
    scope = scope or " ".join((prm or {}).get("scopes_supported") or []) or None
    if scope and "offline_access" in (j.get("scopes_supported") or []) and "offline_access" not in scope.split():
        scope += " offline_access"
    return {
        "cap": str(j.get("issuer") or noi_cap),
        "vao": j["authorization_endpoint"],
        "doi": j["token_endpoint"],
        "dang_ky": j["registration_endpoint"] if _an_toan(j.get("registration_endpoint")) else "",
        "cach": j.get("token_endpoint_auth_methods_supported"),
        "scope": scope,
        "resource": resource or resource_url_from_server_url(url).rstrip("/"),
        "co_iss": bool(j.get("authorization_response_iss_parameter_supported")),
    }


async def _json(k: httpx.AsyncClient, url: str) -> dict | None:
    if not _an_toan(url):
        return None
    try:
        tra = await k.send(chuan.create_oauth_metadata_request(url))
        j = tra.json() if tra.status_code == 200 else None
    except (httpx.HTTPError, ValueError):
        return None
    return j if isinstance(j, dict) else None


# ---------- sổ ----------
def _doc(bo_nao: str, ma: str) -> tuple[dict, dict]:
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    if not h:
        raise Loi("Không có ứng dụng này.", ma=404)
    return h, khoa.giai(h["dang_nhap"])


def _ghi(bo_nao: str, ma: str, dn: dict) -> None:
    kho.sua(bo_nao, "ket_noi", ma, dang_nhap=khoa.ma_hoa(dn))


def bi_mat(h: dict) -> list[str]:
    """Những chữ không được lọt ra màn hình hay nhật ký."""
    dn = khoa.giai(h["dang_nhap"])
    return [v for v in ((dn.get("token") or {}).get("vao"), (dn.get("token") or {}).get("moi"), (dn.get("khach") or {}).get("bi_mat")) if v]


def ra(h: dict) -> dict:
    """Phần trang cần biết: đã đăng nhập chưa, có phải tự nhập mã ứng dụng không."""
    dn = khoa.giai(h["dang_nhap"])
    cho = dn.get("cho")
    return {
        "dang_cho": h["ma"] in _dang_doi or bool(cho) and time.time() - cho["luc"] < HAN_CHO,
        "da_vao": bool(dn.get("token")),
        "xin_sua": bool(dn.get("token") and kho_ung_dung.khai(h["dich_vu"])["quyen_sua"]) and not dn.get("cho_sua"),
        "can_ma": bool(dn.get("hang")) and not dn["hang"]["dang_ky"] and not dn.get("khach"),
        "ve": dia_chi_ve(),
    }


def _duoc_sua(h: dict, dn: dict) -> bool:
    khai = kho_ung_dung.khai(h["dich_vu"])
    return not khai.get("chi_xem") and (bool(dn.get("cho_sua")) or not khai["quyen_sua"])


def chi_xem(h: dict) -> bool:
    """Kết nối này mới được cho quyền xem: công cụ làm thay đổi thì giấu đi, vì hãng sẽ từ chối."""
    dn = khoa.giai(h["dang_nhap"])
    return bool(dn.get("token")) and not _duoc_sua(h, dn)


def khach_chung(bo_nao: str, cap: str) -> dict | None:
    """Mã ứng dụng Google mà người dùng đã đăng nhập được ở một dịch vụ Google khác: mọi dịch vụ dùng chung một cặp mã. Mã chưa đăng nhập được lần nào thì có thể gõ sai, không dùng lại."""
    if cap.rstrip("/") != GOOGLE:
        return None
    cac = [khoa.giai(h["dang_nhap"]) for h in kho.doc(bo_nao, "SELECT dang_nhap FROM ket_noi ORDER BY rowid DESC")]
    return next(
        (
            k
            for k in (dn["khach"] for dn in cac if dn.get("token"))
            if k["tu_nhap"] and k["cap"].rstrip("/") == GOOGLE and k["ve"] == dia_chi_ve()
        ),
        None,
    )


def nho_hang(bo_nao: str, ma: str, hang: dict) -> None:
    _, dn = _doc(bo_nao, ma)
    _ghi(bo_nao, ma, {**dn, "hang": hang})


# ---------- đăng nhập ----------
async def bat_dau(bo_nao: str, ma: str, ma_ud: str = "", bi_mat_ud: str = "", cho_sua: bool = False) -> str:
    """Địa chỉ trang đăng nhập của hãng để mở cho người dùng. Mục trong kho có khai quyền thì chỉ xin đúng các quyền đó, và chỉ xin quyền xem trừ khi có `cho_sua`."""
    h, dn = _doc(bo_nao, ma)
    hang = await do(json.loads(h["dong_lenh"])["url"]) or dn.get("hang")
    if not hang:
        raise Loi(
            f"{h['ten']} không có trang đăng nhập cho ứng dụng ngoài.", "Dán mã truy cập (API key, token) của ứng dụng vào ô bên dưới."
        )
    khai, cho_sua = kho_ung_dung.khai(h["dich_vu"]), cho_sua or bool(dn.get("cho_sua"))
    if khai["quyen"]:
        them = [
            q
            for q in (dn.get("xin_them") or "").split()
            if cho_sua and khai["quyen_sua"] or "write" not in q and q not in khai["quyen_sua"]
        ]
        hang["scope"] = " ".join(dict.fromkeys([*khai["quyen"], *(khai["quyen_sua"] if cho_sua else ()), *them]))
    else:
        hang["scope"] = (
            " ".join(dict.fromkeys(f"{hang['scope'] or ''} {(dn.get('hang') or {}).get('scope') or ''} {dn.get('xin_them') or ''}".split()))
            or None
        )
    ve, khach = dia_chi_ve(), dn.get("khach")
    if ma_ud:
        khach = {
            "ma": ma_ud.strip(),
            "bi_mat": bi_mat_ud.strip(),
            "cach": _cach(hang["cach"], bool(bi_mat_ud.strip())),
            "cap": hang["cap"],
            "ve": ve,
            "tu_nhap": True,
        }
    elif khach and (khach["cap"] != hang["cap"] or khach["ve"] != ve and not khach["tu_nhap"]):
        khach = None
    if not khach and not hang["dang_ky"]:
        khach = khach_chung(bo_nao, hang["cap"])
    if not khach:
        if not hang["dang_ky"]:
            _ghi(bo_nao, ma, {**dn, "hang": hang})
            raise CanMaUngDung(
                f"{h['ten']} chưa cho Zero tự đăng ký.",
                f"Tạo một ứng dụng ở trang nhà phát triển của {h['ten']}, đặt địa chỉ quay về là {ve}, rồi dán Client ID vào đây.",
            )
        khach = await _dang_ky(
            h["ten"], {**hang, "scope": " ".join([*khai["quyen"], *khai["quyen_sua"]]) or hang["scope"]}, ve
        )  # đăng ký đủ cả hai mức để sau này xin thêm không phải đăng ký lại
    pkce, state = PKCEParameters.generate(), f"{bo_nao}.{ma}.{secrets.token_urlsafe(24)}"
    _ghi(
        bo_nao,
        ma,
        {**dn, "hang": hang, "khach": khach, "cho": {"state": state, "pkce": pkce.code_verifier, "luc": time.time(), "cho_sua": cho_sua}},
    )
    hoi = {
        "response_type": "code",
        "client_id": khach["ma"],
        "redirect_uri": ve,
        "state": state,
        "code_challenge": pkce.code_challenge,
        "code_challenge_method": "S256",
        "resource": hang["resource"],
    }
    if hang["scope"]:
        hoi |= {"scope": hang["scope"]} | ({"prompt": "consent"} if "offline_access" in hang["scope"].split() else {})
    if hang["cap"].rstrip("/") == GOOGLE:  # không xin offline thì Google không đưa mã làm mới, mỗi giờ lại phải đăng nhập
        hoi |= {"access_type": "offline", "prompt": "consent"}
    return hang["vao"] + ("&" if "?" in hang["vao"] else "?") + urlencode(hoi, quote_via=quote)


def _cach(nhan: list | None, co_bi_mat: bool) -> str:
    if not co_bi_mat:
        return "none"
    return "client_secret_post" if nhan and "client_secret_post" in nhan else "client_secret_basic"


async def _dang_ky(ten: str, hang: dict, ve: str) -> dict:
    than = {
        "client_name": "Zero",
        "redirect_uris": [ve],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "application_type": "native",
    }
    if hang["cach"]:
        than["token_endpoint_auth_method"] = next(
            (c for c in ("none", "client_secret_post", "client_secret_basic") if c in hang["cach"]), "none"
        )
    if hang["scope"]:
        than["scope"] = hang["scope"]
    ma, j = await _gui(hang["dang_ky"], json=than)
    if ma not in (200, 201) or not j.get("client_id"):
        raise Loi(
            f"{ten} không nhận Zero đăng ký (mã {ma}). {_ly_do(j)}".strip(),
            "Dùng khoá hoặc mã truy cập của ứng dụng thay cho đăng nhập, hoặc bấm Đăng nhập lại sau ít phút.",
        )
    bm = j.get("client_secret") or ""
    return {
        "ma": j["client_id"],
        "bi_mat": bm,
        "cach": j.get("token_endpoint_auth_method") or _cach(hang["cach"], bool(bm)),
        "cap": hang["cap"],
        "ve": ve,
        "tu_nhap": False,
    }


async def ve(state: str, code: str, iss: str, loi: str, chi_tiet: str) -> tuple[str, bool]:
    """Người dùng từ trang của hãng quay về. `state` là bằng chứng duy nhất, vì trình duyệt mở trang này có thể chưa vào Zero. Trả về (lời cho người, được không)."""
    m = re.fullmatch(r"(\w+)\.(\w+)\.[\w-]+", state)
    try:
        h, dn = _doc(m[1], m[2]) if m and (kho.goc / "bo_nao" / m[1]).is_dir() else (None, {})
    except Loi:
        h, dn = None, {}
    cho = dn.get("cho")
    if not cho or not secrets.compare_digest(cho["state"], state) or time.time() - cho["luc"] > HAN_CHO:
        return "Lần đăng nhập này đã cũ hoặc không phải do Zero mở. Quay lại Zero, bấm Đăng nhập lần nữa.", False
    bo_nao, ma = m[1], m[2]
    dn.pop("cho")  # mỗi lần mở chỉ dùng được một lần
    _ghi(bo_nao, ma, dn)
    _dang_doi.add(ma)
    try:
        return await _doi_ma(bo_nao, ma, h, dn, cho, code, iss, loi, chi_tiet)
    finally:
        _dang_doi.discard(ma)


async def _doi_ma(bo_nao: str, ma: str, h: dict, dn: dict, cho: dict, code: str, iss: str, loi: str, chi_tiet: str) -> tuple[str, bool]:
    hang, khach = dn["hang"], dn["khach"]
    if iss and iss != hang["cap"] or not iss and hang["co_iss"]:
        return "Câu trả lời không phải từ đúng nơi vừa đăng nhập nên Zero không nhận. Quay lại Zero, bấm Đăng nhập lần nữa.", False
    if loi or not code:
        chu = (
            f"Đã bấm từ chối ở trang của hãng nên {h['ten']} {'vẫn dùng tài khoản cũ' if dn.get('token') else 'chưa được nối'}."
            if loi == "access_denied"
            else f"{h['ten']} không cho đăng nhập: {(chi_tiet or loi or 'không nói lý do')[:200]}."
        )
        if not dn.get("token"):
            kho.sua(bo_nao, "ket_noi", ma, trang_thai="dang_nhap", loi=chu, cach_sua="Muốn nối thì bấm Đăng nhập lại rồi bấm cho phép.")
        return chu, False
    st, j = await _gui(
        hang["doi"],
        khach,
        grant_type="authorization_code",
        code=code,
        redirect_uri=khach["ve"],
        code_verifier=cho["pkce"],
        resource=hang["resource"],
    )
    if st != 200 or not j.get("access_token"):
        chu = f"{h['ten']} không đổi được mã đăng nhập (mã {st}). {_ly_do(j)}".strip()
        if not dn.get("token"):
            kho.sua(
                bo_nao,
                "ket_noi",
                ma,
                trang_thai="dang_nhap",
                loi=chu,
                cach_sua="Bấm Đăng nhập lại. Nếu tự nhập Client ID thì kiểm lại mã đó.",
            )
        return chu, False
    dn.pop("xin_them", None)
    sua = kho_ung_dung.khai(h["dich_vu"])["quyen_sua"]
    dn["cho_sua"] = bool(cho.get("cho_sua")) and (
        not sua or not j.get("scope") or any(q in j["scope"].split() for q in sua)
    )  # ở trang của hãng người ta bỏ tích được
    _cat_token(bo_nao, ma, dn, j)
    bm = {k: v for k, v in khoa.giai(h["bi_mat"]).items() if k.lower() != "authorization"}
    kho.sua(bo_nao, "ket_noi", ma, bi_mat=khoa.ma_hoa(bm), bat=1)
    k = await ket_noi.thu(bo_nao, ma)
    return (
        (f"Đã nối {h['ten']}. Đóng trang này và quay lại Zero.", True)
        if k["trang_thai"] == "tot"
        else (f"Đã đăng nhập nhưng {h['ten']} chưa chạy: {k['loi']}", False)
    )


def _cat_token(bo_nao: str, ma: str, dn: dict, j: dict) -> str:
    cu = dn.get("token") or {}
    han = j.get("expires_in")
    dn["token"] = {
        "vao": j["access_token"],
        "moi": j.get("refresh_token") or cu.get("moi"),
        "het": time.time() + float(han) if han else None,
    }
    _ghi(bo_nao, ma, dn)
    for l in luot.dang_chay.values():  # lượt đang chạy cũng phải che token mới
        if l.bo_nao == bo_nao:
            l.bi_mat = sorted({*l.bi_mat, *(v for v in (dn["token"]["vao"], dn["token"]["moi"]) if v)}, key=len, reverse=True)
    return j["access_token"]


# ---------- dùng và làm mới ----------
async def token(bo_nao: str, ma: str, hong: str = "") -> str:
    """Token đang dùng được. Sắp hết hạn, hay `hong` là token vừa bị từ chối, thì làm mới trước. Hai lời gọi cùng lúc chỉ làm mới một lần."""
    async with _khoa.setdefault(ma, asyncio.Lock()):
        h, dn = _doc(bo_nao, ma)
        t = dn.get("token")
        if not t:
            raise CanDangNhap(f"{h['ten']} cần đăng nhập.")
        if t["vao"] != hong and not (t["het"] and t["het"] - SOM < time.time()):
            return t["vao"]
        if not t["moi"]:
            _bo_token(bo_nao, ma, dn)
            raise CanDangNhap(f"Đăng nhập của {h['ten']} đã hết hạn.")
        st, j = await _gui(
            dn["hang"]["doi"], dn["khach"], grant_type="refresh_token", refresh_token=t["moi"], resource=dn["hang"]["resource"]
        )
        if st == 200 and j.get("access_token"):
            return _cat_token(bo_nao, ma, dn, j)
        if st in (400, 401, 403):
            if j.get("error") in ("invalid_client", "unauthorized_client") and not dn["khach"]["tu_nhap"]:
                dn.pop("khach")  # hãng đã quên Zero: lần đăng nhập tới thì đăng ký lại
            _bo_token(bo_nao, ma, dn)
            raise CanDangNhap(f"Đăng nhập của {h['ten']} đã hết hạn hoặc bị thu hồi.")
        raise Loi(f"{h['ten']} chưa làm mới được đăng nhập (mã {st}).", "Đợi vài phút rồi thử lại, chưa cần đăng nhập lại.", 503, "mang")


def _bo_token(bo_nao: str, ma: str, dn: dict) -> None:
    dn.pop("token", None)
    _ghi(bo_nao, ma, dn)


def quen(bo_nao: str, ma: str) -> None:
    """Người dùng chuyển sang dán khoá: bỏ token, giữ phần đã đăng ký."""
    _, dn = _doc(bo_nao, ma)
    if dn.get("token"):
        _bo_token(bo_nao, ma, dn)


class KemToken(httpx.Auth):
    """Kèm token vào từng lời gọi, bị từ chối thì làm mới rồi gửi lại đúng một lần."""

    def __init__(self, bo_nao: str, ma: str):
        self.bo_nao, self.ma = bo_nao, ma

    async def async_auth_flow(self, yc: httpx.Request):
        t = await token(self.bo_nao, self.ma)
        yc.headers["Authorization"] = f"Bearer {t}"
        tra = yield yc
        if tra.status_code == 401:
            yc.headers["Authorization"] = f"Bearer {await token(self.bo_nao, self.ma, hong=t)}"
            tra = yield yc
        h, dn = _doc(self.bo_nao, self.ma)
        if tra.status_code == 401:
            _bo_token(self.bo_nao, self.ma, dn)
            raise CanDangNhap(f"{h['ten']} không nhận đăng nhập này nữa.")
        if tra.status_code == 403 and chuan.extract_field_from_www_auth(tra, "error") == "insufficient_scope":
            _ghi(self.bo_nao, self.ma, {**dn, "xin_them": chuan.extract_scope_from_www_auth(tra) or ""})
            raise CanDangNhap(f"{h['ten']} cần thêm quyền cho việc này.", "Mở trang Ứng dụng, bấm Đăng nhập lại rồi cho phép thêm quyền.")


async def _gui(url: str, khach: dict | None = None, json: dict | None = None, **than) -> tuple[int, dict]:
    """Gửi tới máy chủ đăng nhập. Trả về (mã, thân JSON). Mất mạng thì báo là mạng, không bắt đăng nhập lại."""
    auth = None
    if khach:
        if khach["cach"] == "client_secret_basic" and khach["bi_mat"]:
            auth = (quote(khach["ma"], safe=""), quote(khach["bi_mat"], safe=""))
        else:
            than |= {"client_id": khach["ma"]} | ({"client_secret": khach["bi_mat"]} if khach["bi_mat"] else {})
    try:
        async with goi_web.khach(timeout=30) as k:
            tra = await k.post(url, json=json, data=None if json else than, auth=auth, headers={"Accept": "application/json"})
    except httpx.HTTPError as e:
        raise Loi(f"Không nối được tới {urlsplit(url).hostname}: {type(e).__name__}.", "Kiểm tra mạng rồi thử lại.", 503, "mang") from e
    try:
        j = tra.json()
    except ValueError:
        j = {}
    return tra.status_code, j if isinstance(j, dict) else {}


def _ly_do(j: dict) -> str:
    return str(j.get("error_description") or j.get("error") or "")[:200]
