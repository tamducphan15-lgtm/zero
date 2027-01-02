"""Thông báo đẩy tới điện thoại và máy tính (Web Push), và phần làm Zero cài được như ứng dụng.

Mỗi trình duyệt đã bật là một dòng trong `thiet_bi_day`, gắn với phiên đăng nhập của nó: đăng xuất là hết đẩy. Tin được mã hoá cho riêng thiết bị (RFC 8291), hãng đẩy (Google, Apple,
Mozilla, Microsoft) chỉ chuyển chứ không đọc được."""

import asyncio
import base64
import hashlib
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse

from .. import goi_web, kho, khoa, nhat_ky
from ..duong import BANH, ai, can, tuy
from ..loi import Loi
from ..xung_ho import anh

WEB = Path(__file__).resolve().parents[2] / "web"
BANG_CHUNG = [
    """CREATE TABLE khoa_day(rieng BLOB NOT NULL);
       CREATE TABLE thiet_bi_day(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL REFERENCES nguoi(ma) ON DELETE CASCADE, phien TEXT NOT NULL, ten TEXT NOT NULL,
        dich TEXT NOT NULL UNIQUE, p256dh TEXT NOT NULL, auth TEXT NOT NULL, loai TEXT NOT NULL, kin INTEGER NOT NULL DEFAULT 0, loi TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL)""",
]
LOAI = {
    "viec": "Việc Zero làm xong hoặc bị hỏng",
    "bam": "Zero đang chờ bấm Đồng ý",
    "nhac": "Lời nhắc tới giờ",
    "tra_loi": "Zero trả lời xong lúc đã rời trang",
}
CUA_CHUONG = {
    "ket_qua": "viec",
    "moi": "viec",
    "chua_lam": "viec",
    "hong": "viec",
    "can_quyet": "bam",
    "nhac": "nhac",
}  # loại ở chuông (bao.LOAI) → loại ở đây
KIN = {"viec": "Có việc vừa xong", "bam": "Có việc đang chờ {} bấm", "nhac": "Tới giờ một lời nhắc", "tra_loi": "Zero đã trả lời"}
DOI_XEM = 9.0  # giây chờ xem người dùng còn ở trang không; trang đang mở trước mặt hỏi máy chủ 4 giây một lần
THU_LAI = (0, 5, 60)  # mạng chập chờn hay hãng đẩy bận: đợi chừng này giây rồi gửi lại
router = APIRouter()
_xem_luc: dict[str, float] = {}  # người → lúc gần nhất trang của họ hỏi máy chủ mà đang hiện trước mặt
_nen: set[asyncio.Task] = set()


# ---------- mã hoá ----------
def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _giai64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _diem(khoa_rieng) -> bytes:
    return khoa_rieng.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)


def _khoa_rieng():
    """Khoá VAPID của Zero này, tự sinh lần đầu. Đổi khoá thì mọi thiết bị phải bật lại."""
    with kho.mo() as con:
        con.execute("BEGIN IMMEDIATE")
        if not (d := con.execute("SELECT rieng FROM khoa_day").fetchone()):
            so = ec.generate_private_key(ec.SECP256R1()).private_numbers().private_value
            d = (khoa.ma_hoa({"d": f"{so:x}"}),)
            con.execute("INSERT INTO khoa_day VALUES(?)", d)
    return ec.derive_private_key(int(khoa.giai(d[0])["d"], 16), ec.SECP256R1())


def _hkdf(muoi: bytes, ikm: bytes, info: bytes, dai: int) -> bytes:
    return HKDF(hashes.SHA256(), dai, muoi, info).derive(ikm)


def goi_kin(chu: bytes, p256dh: str, auth: str) -> bytes:
    """Thân tin đẩy theo RFC 8291 (aes128gcm, một mảnh)."""
    may, tam, muoi = _giai64(p256dh), ec.generate_private_key(ec.SECP256R1()), os.urandom(16)
    chung = tam.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), may))
    ikm = _hkdf(_giai64(auth), chung, b"WebPush: info\0" + may + _diem(tam), 32)
    kin = AESGCM(_hkdf(muoi, ikm, b"Content-Encoding: aes128gcm\0", 16)).encrypt(
        _hkdf(muoi, ikm, b"Content-Encoding: nonce\0", 12), chu + b"\x02", None
    )
    return muoi + (4096).to_bytes(4, "big") + bytes([65]) + _diem(tam) + kin


def _the_vapid(dich: str) -> str:
    """Giấy Zero trình cho hãng đẩy: tôi là người đã đăng ký thiết bị này."""
    rieng, u = _khoa_rieng(), urlparse(dich)
    than = ".".join(
        _b64(json.dumps(x, separators=(",", ":")).encode())
        for x in (
            {"typ": "JWT", "alg": "ES256"},
            {"aud": f"{u.scheme}://{u.netloc}", "exp": int(time.time()) + 12 * 3600, "sub": "mailto:zero@example.com"},
        )
    )
    r, s = decode_dss_signature(rieng.sign(than.encode(), ec.ECDSA(hashes.SHA256())))
    return f"vapid t={than}.{_b64(r.to_bytes(32, 'big') + s.to_bytes(32, 'big'))}, k={_b64(_diem(rieng))}"


# ---------- gửi ----------
async def _gui_mot(t: dict, tin: dict) -> str:
    """Gửi tới một thiết bị. Trả lý do hỏng, trống là được. Thiết bị đã gỡ thì bỏ dòng."""
    than = goi_kin(json.dumps(tin, ensure_ascii=False).encode(), t["p256dh"], t["auth"])
    loi = ""
    for doi in THU_LAI:
        await asyncio.sleep(doi)
        try:
            async with goi_web.khach(timeout=15) as c:
                r = await c.post(
                    t["dich"],
                    content=than,
                    headers={
                        "Authorization": _the_vapid(t["dich"]),
                        "Content-Encoding": "aes128gcm",
                        "Content-Type": "application/octet-stream",
                        "TTL": "86400",
                        "Urgency": "high",
                    },
                )
            if r.status_code in (404, 410):
                kho.ghi("", "DELETE FROM thiet_bi_day WHERE ma=?", t["ma"])
                return "Thiết bị này đã tắt thông báo. Bật lại ở đây là dùng tiếp được."
            loi = "" if r.is_success else f"Hãng đẩy trả lời {r.status_code}: {r.text[:200]}"
            if r.status_code < 500 and r.status_code != 429:
                break
        except httpx.HTTPError as e:
            loi = f"Không gọi được hãng đẩy: {type(e).__name__}"
    if loi != t["loi"]:
        kho.sua("", "thiet_bi_day", t["ma"], loi=loi)
    if loi:
        nhat_ky.log.warning("Đẩy tới %s hỏng: %s", t["ten"], loi)
    return loi


def _thiet_bi(nguoi: str, loai: str = "") -> list[dict]:
    ds = kho.doc("", "SELECT t.* FROM thiet_bi_day t JOIN phien p ON p.bam=t.phien WHERE t.nguoi=? AND p.het_han>?", nguoi, time.time())
    return [t for t in ds if not loai or loai in json.loads(t["loai"])]


def _tin(t: dict, loai: str, tieu_de: str, chu: str, di: str, bo_nao: str, nhan: str) -> dict:
    """`nhan` giống nhau thì tin sau thay tin trước trên màn khoá, không xếp chồng."""
    kin = (
        {"tieu_de": "Zero", "chu": KIN[loai].format(anh(t["nguoi"]))}
        if t["kin"]
        else {"tieu_de": tieu_de[:120], "chu": " ".join(re.sub(r"[*_`#>|]+|\[([^\]]*)\]\([^)]*\)", r"\1", chu).split())[:220]}
    )
    return {**kin, "di": di, "nao": bo_nao, "nhan": nhan, "giu": loai in ("bam", "nhac")}


async def _day(nguoi: str, loai: str, tieu_de: str, chu: str, di: str, bo_nao: str, nhan: str, neu_roi: float | None = None) -> None:
    """`neu_roi`: lúc xảy ra chuyện. Sau lúc đó trang còn mở trước mặt người dùng thì thôi, họ đã thấy rồi."""
    if not (ds := await asyncio.to_thread(_thiet_bi, nguoi, loai)):
        return
    if neu_roi is not None:
        await asyncio.sleep(DOI_XEM)
        if _xem_luc.get(nguoi, 0) > neu_roi:
            return
    await asyncio.gather(*(_gui_mot(t, _tin(t, loai, tieu_de, chu, di, bo_nao, nhan)) for t in ds))


_vong: asyncio.AbstractEventLoop | None = None


async def chay_nen() -> None:
    global _vong
    _vong = asyncio.get_running_loop()


def _mo_viec(viec) -> None:
    """`bao` chạy cả ở luồng phụ lẫn luồng chính."""
    if not _vong or _vong.is_closed():
        return viec.close()

    def lam():
        t = _vong.create_task(viec)
        _nen.add(t)
        t.add_done_callback(_nen.discard)

    _vong.call_soon_threadsafe(lam)


def bao_moi(bo_nao: str, dong: dict) -> None:
    """Chuông vừa có dòng mới."""
    di = (
        f"#/tro-chuyen/{dong['hoi_thoai']}" + (f"/{dong['tin']}" if dong["tin"] else "")
        if dong["hoi_thoai"]
        else "#/" + ("/".join(dong["viec"].split("/")[:2]) if "/" in dong["viec"] else f"viec/{dong['viec']}")
    )
    loai, luc = CUA_CHUONG[dong["loai"]], time.monotonic()
    _mo_viec(
        _day(
            dong["nguoi"],
            loai,
            dong["tieu_de"],
            dong["chu"],
            di,
            bo_nao,
            dong["the"] or dong["tin"] or dong["ma"],
            luc if loai == "viec" else None,
        )
    )


def _cho(l) -> str:
    return f"#/tro-chuyen/{l.hoi_thoai}/{l.ma}"


def co_loi_goi(yc, n: dict) -> None:
    if yc.url.path == "/api/bao" and "x-an" not in yc.headers:
        _xem_luc[n["ma"]] = time.monotonic()


def the_moi(l, the: dict) -> None:
    """Thẻ hiện giữa câu trả lời: người đã rời trang thì không thấy, chuông thì mười phút sau mới báo."""
    if not (l.nen or l.tg):
        _mo_viec(_day(l.nguoi["ma"], "bam", "Zero đang chờ bấm Đồng ý", the["nhan"], _cho(l), l.bo_nao, the["ma"], time.monotonic()))


def sau_luot(l, trang_thai: str) -> None:
    if trang_thai in ("xong", "loi") and not (l.nen or l.tg or l.thoai):  # việc nền đã có dòng riêng ở chuông
        ten = kho.mot(l.bo_nao, "SELECT ten FROM hoi_thoai WHERE ma=?", l.hoi_thoai)
        chu = l.chu if trang_thai == "xong" else "Câu này bị lỗi, mở ra để thử lại."
        _mo_viec(_day(l.nguoi["ma"], "tra_loi", (ten and ten["ten"]) or "Zero đã trả lời", chu, _cho(l), l.bo_nao, l.ma, time.monotonic()))


# ---------- đường web ----------
TEN_MAY = [
    (r"iPhone", "iPhone"),
    (r"iPad", "iPad"),
    (r"Android", "Android"),
    (r"Windows", "Windows"),
    (r"Mac OS X", "Mac"),
    (r"Linux", "Linux"),
]
TEN_TRINH_DUYET = [
    (r"Edg", "Edge"),
    (r"OPR", "Opera"),
    (r"SamsungBrowser", "Samsung Internet"),
    (r"coc_coc", "Cốc Cốc"),
    (r"Firefox|FxiOS", "Firefox"),
    (r"Chrome|CriOS", "Chrome"),
    (r"Safari", "Safari"),
]


def ten_may(yc: Request) -> str:
    """ "Chrome trên Windows": đủ để người dùng nhận ra máy của mình."""
    ua = yc.headers.get("user-agent", "")
    may, td = (next((ten for mau, ten in ds if re.search(mau, ua)), "") for ds in (TEN_MAY, TEN_TRINH_DUYET))
    return f"{td or 'Trình duyệt'} trên {may}" if may else td or "Thiết bị lạ"


def _ra(t: dict, phien: str) -> dict:
    return {
        "ma": t["ma"],
        "ten": t["ten"],
        "loai": json.loads(t["loai"]),
        "kin": bool(t["kin"]),
        "loi": t["loi"],
        "may_nay": t["phien"] == phien,
    }


def _phien(yc: Request) -> str:
    return hashlib.sha256(yc.cookies.get(BANH, "").encode()).hexdigest()


@router.get("/api/day")
def xem(yc: Request, n: dict = Depends(ai)):
    return {"khoa": _b64(_diem(_khoa_rieng())), "loai": LOAI, "ds": [_ra(t, _phien(yc)) for t in _thiet_bi(n["ma"])]}


@router.post("/api/day")
def bat(yc: Request, dich: str = can(), p256dh: str = can(), auth: str = can(), noi_lai: bool = tuy(), n: dict = Depends(ai)):
    """Bật ở thiết bị này. `noi_lai`: trang tự gọi sau khi đăng nhập lại, giữ nguyên lựa chọn cũ; thiết bị đã bị tắt từ nơi khác thì không tự bật lại."""
    if not dich.startswith("https://") and not os.environ.get("ZERO_DAY_THU"):
        raise Loi("Địa chỉ đẩy không hợp lệ.")
    try:
        ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), _giai64(p256dh))
        assert len(_giai64(auth)) == 16
    except (ValueError, AssertionError):
        raise Loi("Khoá đẩy của trình duyệt không hợp lệ.", "Tắt thông báo rồi bật lại.") from None
    cu = kho.mot("", "SELECT ma, nguoi FROM thiet_bi_day WHERE dich=?", dich)
    if cu and cu["nguoi"] == n["ma"]:
        kho.sua("", "thiet_bi_day", cu["ma"], phien=_phien(yc), ten=ten_may(yc), p256dh=p256dh, auth=auth, loi="")
    elif not noi_lai:  # người khác đăng nhập trên cùng trình duyệt thì thiết bị là của người đó
        kho.ghi("", "DELETE FROM thiet_bi_day WHERE dich=? OR phien=?", dich, _phien(yc))
        kho.them(
            "",
            "thiet_bi_day",
            ma=kho.ma_moi(),
            nguoi=n["ma"],
            phien=_phien(yc),
            ten=ten_may(yc),
            dich=dich,
            p256dh=p256dh,
            auth=auth,
            loai=json.dumps(list(LOAI)),
            luc=kho.bay_gio(),
        )
    return xem(yc, n)


def _cua(ma: str, n: dict) -> dict:
    t = kho.mot("", "SELECT * FROM thiet_bi_day WHERE ma=? AND nguoi=?", ma, n["ma"])
    if not t:
        raise Loi("Thiết bị này không còn bật thông báo.", ma=404)
    return t


@router.patch("/api/day/{ma}")
def doi(yc: Request, ma: str, loai: list[str] | None = tuy(), kin: bool | None = tuy(), n: dict = Depends(ai)):
    _cua(ma, n)
    if loai is not None:
        kho.sua("", "thiet_bi_day", ma, loai=json.dumps([x for x in LOAI if x in loai]))
    if kin is not None:
        kho.sua("", "thiet_bi_day", ma, kin=int(kin))
    return xem(yc, n)


@router.delete("/api/day/{ma}")
def tat(yc: Request, ma: str, n: dict = Depends(ai)):
    kho.ghi("", "DELETE FROM thiet_bi_day WHERE ma=? AND nguoi=?", ma, n["ma"])
    return xem(yc, n)


@router.post("/api/day/{ma}/thu")
async def thu(ma: str, n: dict = Depends(ai)):
    t = _cua(ma, n)
    if loi := await _gui_mot(t, _tin(t, "viec", "Thông báo của Zero đã tới", "Bấm vào đây là mở Zero.", "#/tro-chuyen", "", "thu")):
        raise Loi(loi, ma=502)
    return {}


@router.get("/sw.js")
def tho():
    """Phải nằm ở gốc thì mới trông được cả trang."""
    return FileResponse(WEB / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})


def _dau_ban() -> str:
    b = hashlib.sha256()
    for t in sorted(p for p in WEB.rglob("*") if p.suffix in (".js", ".css", ".html")):
        b.update(t.read_bytes())
    return b.hexdigest()[:12]


BAN = _dau_ban()  # tính một lần lúc mở Zero


@router.get("/api/ban")
def ban():
    """Ứng dụng cài trên điện thoại có thể nằm mở nhiều ngày: trang hỏi câu này mỗi lần được mở lại, khác bản nó đang chạy thì tự tải lại."""
    return {"ban": BAN}
