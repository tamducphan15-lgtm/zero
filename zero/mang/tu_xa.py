"""Dùng từ xa: ba cách mở Zero ra ngoài chính máy này, danh sách thiết bị đang đăng nhập, và mã sáu số khi vào từ ngoài.

Zero luôn chỉ nghe ở 127.0.0.1. Mỗi cách là một việc nền do Chủ bấm mở: `nha` nghe thêm ở địa chỉ mạng nhà, `mien` chạy cloudflared trỏ vào.
Địa chỉ nào đang mở thì nằm trong `duong.NGOAI`, ngoài danh sách đó `duong.duoc_vao` từ chối. Zero không tự tải hay cài chương trình nào."""

import asyncio
import base64
import contextlib
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import shutil
import socket
import struct
import subprocess
import time
from urllib.parse import quote

import httpx
import uvicorn
from fastapi import APIRouter, Depends, Request

from .. import bao, dong_co, duong, goi_web, kho, khoa, luot, may as he_may, nguoi, nhat_ky
from ..duong import BANH, NGOAI, ai, can, chi_chu, tuy
from ..loi import Loi
from .thong_bao_day import ten_may

BANG_CHUNG = [
    """CREATE TABLE tu_xa(cach TEXT PRIMARY KEY, bat INTEGER NOT NULL DEFAULT 0, dia_chi TEXT NOT NULL DEFAULT '', khoa BLOB);
       CREATE TABLE hai_lop(nguoi TEXT PRIMARY KEY REFERENCES nguoi(ma) ON DELETE CASCADE, khoa BLOB NOT NULL, bat INTEGER NOT NULL DEFAULT 0);
       ALTER TABLE phien ADD COLUMN ten TEXT NOT NULL DEFAULT '';
       ALTER TABLE phien ADD COLUMN tu TEXT NOT NULL DEFAULT '';
       ALTER TABLE phien ADD COLUMN dung REAL NOT NULL DEFAULT 0""",
]
CACH = ("nha", "mien")
NGO = 20.0  # giây giữa hai lần ngó lại một cách đang mở
router = APIRouter()
_viec: dict[str, asyncio.Task] = {}
_tt: dict[str, dict] = {}  # cách → {trang_thai: dang|thong|loi, loi, cach_sua, url, bam: [chữ, địa chỉ]}
_khach: dict[str, float] = {}  # cách → lần gần nhất có máy khác mở Zero bằng địa chỉ đó
_ngo: dict[str, float] = {}  # phiên → lần gần nhất đã ghi vào sổ
DAU = secrets.token_hex(8)  # để biết đầu bên kia đúng là Zero này


# ---------- trạng thái ----------
def _dat(cach: str, trang_thai: str, loi: str = "", cach_sua: str = "", **them) -> None:
    if loi and loi != _tt.get(cach, {}).get("loi"):
        nhat_ky.log.warning("Từ xa, %s: %s", cach, loi)
    _tt[cach] = {"trang_thai": trang_thai, "loi": loi, "cach_sua": cach_sua, "url": "", "bam": None, **them}


def _mo_cua(cach: str, url: str) -> None:
    _dong_cua(cach)
    NGOAI[url.split("://", 1)[1].lower()] = (cach, url)


def _dong_cua(cach: str) -> None:
    for may in [m for m, (c, _) in NGOAI.items() if c == cach]:
        NGOAI.pop(may)


async def _hoi_thu(url: str) -> httpx.Response:
    async with goi_web.khach(timeout=10) as c:
        return await c.get(url)


async def _thong(cach: str, url: str) -> bool:
    """Tự gọi vào Zero bằng chính địa chỉ bên ngoài: thấy đúng dấu của mình là đã thông cả đường."""
    ly_do = ""
    try:
        r = await _hoi_thu(url + "/api/tu-xa/chao")
        if r.is_success and r.json().get("dau") == DAU:
            _dat(cach, "thong", url=url)
            return True
        ly_do = f"địa chỉ này trả lời {r.status_code}" if not r.is_success else "địa chỉ này đang trỏ tới chương trình khác"
    except (httpx.HTTPError, ValueError) as e:
        ly_do = {"ConnectError": "chưa tìm thấy địa chỉ này", "ConnectTimeout": "gọi vào không ai trả lời"}.get(
            type(e).__name__, f"gọi vào bị lỗi {type(e).__name__}"
        )
    _dat(
        cach,
        "dang",
        f"Đã mở nhưng chưa thông: {ly_do}.",
        {"nha": "Tường lửa của máy có thể đang chặn.", "mien": "Địa chỉ mới cần vài phút để cả mạng nhận ra. Zero tự thử lại."}[cach],
        url=url,
    )
    return False


# ---------- mạng nhà ----------
def _ip_nha() -> str:
    if thu := os.environ.get("ZERO_IP_NHA"):
        return thu
    ds = []
    with contextlib.suppress(OSError), socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("192.0.2.1", 9))  # chỉ hỏi Windows sẽ đi đường nào, không gửi gì
        ds.append(s.getsockname()[0])
    with contextlib.suppress(OSError):
        ds += socket.gethostbyname_ex(socket.gethostname())[2]
    return next((x for x in ds if (i := ipaddress.ip_address(x)).is_private and not i.is_loopback and not i.is_link_local), "")


class _MayPhu(uvicorn.Server):
    """Máy chủ thứ hai của cùng một ứng dụng: không giành phím Ctrl+C của máy chủ chính."""

    capture_signals = contextlib.nullcontext


async def _nha(d: dict) -> None:
    from ..may_chu import app

    while True:
        if not (ip := _ip_nha()):
            _dat("nha", "loi", "Máy này chưa vào mạng nào.", "Nối Wi-Fi hoặc cắm dây mạng, Zero tự mở lại.")
            await asyncio.sleep(NGO)
            continue
        may = None
        try:
            o = socket.create_server((ip, luot.cong))
            may = _MayPhu(
                uvicorn.Config(
                    app, log_level="warning", lifespan="off", server_header=False, headers=[("Server", "zero")], timeout_graceful_shutdown=1
                )
            )
            chay = asyncio.create_task(may.serve(sockets=[o]))
            url = f"http://{ip}:{luot.cong}"
            _mo_cua("nha", url)
            while not may.started:
                await asyncio.sleep(0.02)
            await _thong("nha", url)
            while _ip_nha() == ip and not chay.done():
                await asyncio.sleep(NGO)
        except OSError as e:
            _dat("nha", "loi", f"Không mở được cổng {luot.cong} ở địa chỉ {ip}: {e.strerror}.", "Có chương trình khác đang giữ cổng này.")
            await asyncio.sleep(NGO)
        finally:
            _dong_cua("nha")
            if may:
                may.should_exit = True
                await asyncio.wait([chay], timeout=3)


# ---------- chương trình ngoài ----------
def _tim(ten: str, *cho: str) -> list[str]:
    if thu := os.environ.get(f"ZERO_{ten.upper()}"):
        return json.loads(thu)
    duong_ = shutil.which(ten) or next((p for p in (os.path.expandvars(c) for c in cho) if os.path.isfile(p)), "")
    return [duong_] if duong_ else []


def cloudflared() -> list[str]:
    return _tim(
        "cloudflared",
        r"%ProgramFiles(x86)%\cloudflared\cloudflared.exe",
        r"%ProgramFiles%\cloudflared\cloudflared.exe",
        r"%LOCALAPPDATA%\Microsoft\WinGet\Links\cloudflared.exe",
    )


async def _mo_trinh(lenh: list[str], **them) -> asyncio.subprocess.Process:
    return await asyncio.create_subprocess_exec(
        *lenh,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        limit=2**20,
        creationflags=he_may.AN,
        **he_may.NHOM,
        **them,
    )


async def _chay(lenh: list[str], han: float = 20) -> tuple[int | None, str]:
    """Mã thoát và chữ in ra. Quá giờ thì tắt nó, mã là None, chữ đã in vẫn còn."""
    p, ra = await _mo_trinh(lenh), bytearray()
    try:
        async with asyncio.timeout(han):
            while khuc := await p.stdout.read(4096):
                ra += khuc
            await p.wait()
    except TimeoutError:
        pass
    finally:
        if p.returncode is None:
            with contextlib.suppress(ProcessLookupError):
                p.kill()
    return p.returncode, ra.decode("utf-8", "replace").strip()


def _json(chu: str) -> dict:
    try:
        return json.loads(chu[chu.index("{") :])
    except ValueError:
        return {}


# ---------- tên miền qua Cloudflare Tunnel ----------
def _tro_ve_day(dich: str) -> bool:
    m = re.match(r"https?://(localhost|127\.0\.0\.1|\[::1\]):(\d+)", dich.lower())
    return bool(m) and int(m[2]) == luot.cong


def _doc_cau_hinh(dong: str) -> dict[str, str] | None:
    """Tên miền → nơi trỏ tới, đúng như đặt trên trang Cloudflare; cloudflared in ra mỗi lần nhận cấu hình."""
    if "Updated to new configuration" not in dong:
        return None
    khoi = re.findall(r"\{[^{}]*\}", dong.replace('\\"', '"'))
    lay = lambda ten, k: (re.search(rf'"{ten}"\s*:\s*"([^"]+)"', k) or ["", ""])[1]
    return {lay("hostname", k).lower(): lay("service", k) for k in khoi if lay("hostname", k)}


async def _mien(d: dict) -> None:
    cf, bi_mat, lan = cloudflared(), khoa.giai(d["khoa"]).get("khoa", ""), 0
    if not cf:
        return _dat("mien", "loi", "Chưa thấy cloudflared trên máy này.", "Cài theo bước 1 rồi bấm Mở lại.")
    bien = {k: v for k, v in os.environ.items() if k != "TUNNEL_TOKEN"}
    lenh = [*cf, "tunnel", "--no-autoupdate"] + (["run"] if bi_mat else ["--url", f"http://127.0.0.1:{luot.cong}"])
    while True:
        _dat("mien", "dang")
        thu, cuoi, url, sai = None, "", d["dia_chi"], ""
        try:
            p = await _mo_trinh(lenh, env={**bien, **({"TUNNEL_TOKEN": bi_mat} if bi_mat else {})})
        except OSError as e:
            return _dat("mien", "loi", f"Không chạy được cloudflared: {e}")
        cay = dong_co.CayTienTrinh(p.pid)  # Zero tắt ngang thì cloudflared cũng tắt, không để cửa mở bỏ đó
        try:
            if url:
                _mo_cua("mien", url)
            async for tho in p.stdout:
                dong = tho.decode("utf-8", "replace").strip()
                if " ERR " in dong or " error" in dong.lower():
                    cuoi = re.sub(r"^\S+ ERR ", "", dong).replace(bi_mat or "\0", "•••")[:300]
                if not bi_mat and (m := re.search(r"https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com", dong)):
                    url = m[0]
                    _mo_cua("mien", url)
                if (co := _doc_cau_hinh(dong)) is not None:
                    may = url.split("://")[1]
                    sai = (
                        f"Trên trang Cloudflare, đường hầm này chưa có tên {may}."
                        if may not in co
                        else ""
                        if _tro_ve_day(co[may])
                        else f"Trên trang Cloudflare, {may} đang trỏ tới {co[may]}."
                    )
                    if sai:
                        if thu:
                            thu.cancel()
                        _dat("mien", "loi", sai, f"Ở bước 4, đặt Service là http://localhost:{luot.cong}. Sửa xong Zero tự nhận.", url=url)
                if (co or "Registered tunnel connection" in dong) and url and not sai and not (thu and not thu.done()):
                    lan, thu = 0, asyncio.create_task(_canh("mien", url))
            _dat(
                "mien",
                "loi",
                "cloudflared vừa tắt" + (f": {cuoi}" if cuoi else "."),
                "Zero tự mở lại. Nếu cứ tắt mãi thì chép lại mã đường hầm từ trang Cloudflare." if bi_mat else "Zero tự mở lại.",
            )
        finally:
            if thu:
                thu.cancel()
            _dong_cua("mien")
            cay.giet()
        lan += 1
        await asyncio.sleep(min(60, NGO / 10 * 2**lan))


async def _canh(cach: str, url: str) -> None:
    while True:
        await asyncio.sleep(NGO * 15 if await _thong(cach, url) else NGO / 4)


# ---------- mở, tắt ----------
GIU = {"nha": _nha, "mien": _mien}


def _dong(cach: str) -> dict:
    return kho.mot("", "SELECT * FROM tu_xa WHERE cach=?", cach) or {"cach": cach, "bat": 0, "dia_chi": "", "khoa": None}


async def _giu(cach: str) -> None:
    try:
        await GIU[cach](_dong(cach))
    except Loi as e:
        _dat(cach, "loi", e.loi, e.cach_sua or "")
    except Exception as e:
        nhat_ky.log.exception("Từ xa, %s hỏng", cach)
        _dat(cach, "loi", f"Zero gặp lỗi khi mở: {type(e).__name__}: {e}")


async def _ngung(cach: str) -> None:
    if v := _viec.pop(cach, None):
        v.cancel()
        await asyncio.wait([v], timeout=5)
    _dong_cua(cach)
    _tt.pop(cach, None)


async def _bat(cach: str) -> None:
    await _ngung(cach)
    _dat(cach, "dang")
    _viec[cach] = asyncio.create_task(_giu(cach))


async def tat(cach: str) -> None:
    kho.ghi("", "UPDATE tu_xa SET bat=0 WHERE cach=?", cach)
    await _ngung(cach)


def _ngung_tailscale() -> None:
    """Cách vào bằng Tailscale đã bỏ từ 1/2027. Ai đang dùng thì được báo một lần ở chuông, kèm cách thay."""
    if not (d := kho.mot("", "SELECT dia_chi FROM tu_xa WHERE cach='tailscale' AND bat=1")):
        return
    kho.ghi("", "DELETE FROM tu_xa WHERE cach='tailscale'")
    cong = d["dia_chi"].rsplit(":", 1)[1] if d["dia_chi"].count(":") > 1 else "443"
    for c in kho.doc("", "SELECT ma FROM nguoi WHERE la_chu=1"):
        for x in nguoi.bo_nao_cua(c["ma"])[:1]:
            bao.gui(
                x["ma"],
                c["ma"],
                "moi",
                "Zero đã ngừng cách vào bằng Tailscale",
                f"Từ ngoài thì dùng tên miền riêng, ở nhà thì dùng mạng nhà, mở ở trang Dùng từ xa. Muốn gỡ hẳn địa chỉ cũ: gõ tailscale serve --https={cong} off trên máy chạy Zero.",
            )


async def chay_nen() -> None:
    """Cách nào đang mở lúc tắt Zero thì mở lại."""
    try:
        _ngung_tailscale()
        for d in kho.doc("", "SELECT cach FROM tu_xa WHERE bat=1"):
            await _bat(d["cach"])
        await asyncio.Event().wait()
    finally:
        for v in _viec.values():
            v.cancel()


def _ra(cach: str) -> dict:
    d = _dong(cach)
    co = cach == "nha" or bool(cloudflared())
    return {
        "ma": cach,
        "bat": bool(d["bat"]),
        "co_cai": co,
        "co_khoa": bool(d["khoa"]),
        "ten_mien": d["dia_chi"].removeprefix("https://") if cach == "mien" else "",
        "khach": _khach.get(cach),
        **({"trang_thai": "tat", "loi": "", "cach_sua": "", "url": "", "bam": None} | (_tt.get(cach, {}) if d["bat"] else {})),
    }


@router.get("/api/tu-xa")
def xem(n: dict = Depends(chi_chu)):
    return {"cong": luot.cong, "ds": [_ra(c) for c in CACH]}


@router.get("/api/tu-xa/chao")
def chao():
    """Để Zero tự gọi vào từ ngoài, và để điện thoại xem có tới đúng nơi không."""
    return {"dau": DAU}


def _cach(cach: str) -> str:
    if cach not in CACH:
        raise Loi("Không có cách này.", ma=404)
    return cach


@router.post("/api/tu-xa/{cach}")
async def bat(
    cach: str, ten_mien: str | None = tuy(), ma_duong_ham: str | None = tuy(), tam: bool | None = tuy(), n: dict = Depends(chi_chu)
):
    """Mở một cách. Với tên miền: `ten_mien` kèm `ma_duong_ham`, hoặc `tam` để lấy địa chỉ tạm; không gửi gì là mở lại như lần trước."""
    d = _dong(_cach(cach))
    dia_chi, bi_mat = d["dia_chi"], d["khoa"]
    if cach == "mien" and tam:
        dia_chi, bi_mat = "", None
    elif cach == "mien" and ten_mien:
        ten = re.sub(r"^https?://|/.*$", "", ten_mien.strip().lower())
        if not re.fullmatch(r"([a-z0-9-]+\.)+[a-z]{2,}", ten):
            raise Loi("Tên miền chưa đúng dạng.", "Ví dụ: zero.tenmien.com")
        if ma_duong_ham and not (m := re.search(r"eyJ[A-Za-z0-9+/_=-]{40,}", ma_duong_ham)):  # dán cả câu lệnh cài của Cloudflare cũng được
            raise Loi("Không thấy mã đường hầm trong chữ vừa dán.", "Mã là chuỗi dài bắt đầu bằng eyJ, nằm trong câu lệnh ở bước 3.")
        if not ma_duong_ham and not bi_mat:
            raise Loi("Chưa dán mã đường hầm.", "Mã nằm trong câu lệnh ở bước 3.")
        dia_chi, bi_mat = f"https://{ten}", khoa.ma_hoa({"khoa": m[0]}) if ma_duong_ham else bi_mat
    elif cach == "mien" and dia_chi and not bi_mat:
        raise Loi("Chưa có tên miền và mã đường hầm.")
    kho.ghi(
        "",
        "INSERT INTO tu_xa(cach, bat, dia_chi, khoa) VALUES(?,1,?,?) ON CONFLICT(cach) DO UPDATE SET bat=1, dia_chi=excluded.dia_chi, khoa=excluded.khoa",
        cach,
        dia_chi,
        bi_mat,
    )
    nhat_ky.ghi("", "Mở Zero ra ngoài", cach)
    await _bat(cach)
    return xem(n)


@router.post("/api/tu-xa/{cach}/kiem")
async def kiem(cach: str, n: dict = Depends(chi_chu)):
    if url := _tt.get(_cach(cach), {}).get("url"):
        await _thong(cach, url)
    elif cach not in _viec or _viec[cach].done():
        raise Loi("Cách này chưa mở được nên chưa có gì để kiểm.")
    return xem(n)


@router.delete("/api/tu-xa/{cach}")
async def tat_mot(cach: str, n: dict = Depends(chi_chu)):
    await tat(_cach(cach))
    nhat_ky.ghi("", "Tắt đường vào từ ngoài", cach)
    return xem(n)


@router.delete("/api/tu-xa")
async def tat_het(n: dict = Depends(chi_chu)):
    for r in await asyncio.gather(*(tat(c) for c in CACH), return_exceptions=True):
        if isinstance(r, Exception):
            raise r
    nhat_ky.ghi("", "Tắt mọi đường vào từ ngoài")
    return xem(n)


# ---------- thiết bị đang đăng nhập ----------
def _phien(yc) -> str:
    return hashlib.sha256(yc.cookies.get(BANH, "").encode()).hexdigest()


def co_loi_goi(yc, n: dict) -> None:
    ngoai = NGOAI.get(yc.headers.get("host", "").lower())
    if ngoai:
        _khach[ngoai[0]] = time.time()
    p = _phien(yc)
    if time.monotonic() - _ngo.get(p, -999) > 300:
        _ngo[p] = time.monotonic()
        tu = {"nha": "Mạng nhà", "mien": "Tên miền"}[ngoai[0]] if ngoai else "Máy chạy Zero"
        kho.ghi("", "UPDATE phien SET ten=?, tu=?, dung=? WHERE bam=?", ten_may(yc), tu, time.time(), p)


@router.get("/api/phien")
def cac_phien(yc: Request, n: dict = Depends(ai)):
    nay = _phien(yc)
    return [
        {"ma": p["bam"][:16], "ten": p["ten"] or "Thiết bị chưa rõ", "tu": p["tu"], "dung": p["dung"], "may_nay": p["bam"] == nay}
        for p in kho.doc("", "SELECT * FROM phien WHERE nguoi=? AND het_han>? ORDER BY bam=? DESC, dung DESC", n["ma"], time.time(), nay)
    ]


@router.delete("/api/phien/{ma}")
def dang_xuat_mot(ma: str, yc: Request, n: dict = Depends(ai)):
    if len(ma) != 16 or not kho.ghi("", "DELETE FROM phien WHERE nguoi=? AND substr(bam,1,16)=?", n["ma"], ma):
        raise Loi("Thiết bị này đã đăng xuất rồi.", ma=404)
    return cac_phien(yc, n)


@router.delete("/api/phien")
def dang_xuat_het(yc: Request, n: dict = Depends(ai)):
    kho.ghi("", "DELETE FROM phien WHERE nguoi=? AND bam<>?", n["ma"], _phien(yc))
    return cac_phien(yc, n)


# ---------- mã sáu số ----------
def _ma_so(bi_mat: str, buoc: int) -> str:
    """RFC 6238, mỗi mã sống 30 giây."""
    dam = hmac.new(base64.b32decode(bi_mat), struct.pack(">Q", buoc), hashlib.sha1).digest()
    o = dam[-1] & 15
    return f"{(struct.unpack('>I', dam[o : o + 4])[0] & 0x7FFFFFFF) % 10**6:06}"


def _dung_ma(bi_mat: str, ma: str) -> bool:
    ma, nay = re.sub(r"[^0-9]", "", ma or ""), int(time.time() // 30)
    return any(hmac.compare_digest(_ma_so(bi_mat, nay + d), ma) for d in (0, -1, 1))  # đồng hồ điện thoại lệch nửa phút vẫn được


def _hai_lop(nguoi_: str) -> dict | None:
    return kho.mot("", "SELECT * FROM hai_lop WHERE nguoi=?", nguoi_)


def vao_cua(yc, n: dict, ma_so: str) -> None:
    """Mật khẩu đã đúng. Vào từ ngoài mà có bật thì đòi thêm mã; ngồi ở máy chạy Zero thì không, nên mất điện thoại vẫn vào được để tắt."""
    if duong.tu_may_nay(yc) or not (d := _hai_lop(n["ma"])) or not d["bat"]:
        return
    if not ma_so:
        raise Loi("Nhập mã sáu số trong ứng dụng xác thực trên điện thoại.", ma=428)
    nguoi._dang_khoa(dem := "hai lớp " + n["ma"])
    if not _dung_ma(khoa.giai(d["khoa"])["khoa"], ma_so):
        nguoi._dem_sai(dem)
        raise Loi(
            "Mã sáu số không đúng hoặc đã hết hạn.",
            "Xem mã mới nhất trong ứng dụng. Mất điện thoại thì đăng nhập ngay trên máy chạy Zero, ở đó không cần mã.",
            403,
        )


@router.get("/api/hai-lop")
def xem_hai_lop(n: dict = Depends(ai)):
    d = _hai_lop(n["ma"])
    return {"bat": bool(d and d["bat"])}


@router.post("/api/hai-lop")
def tao_hai_lop(n: dict = Depends(ai)):
    if (d := _hai_lop(n["ma"])) and d["bat"]:
        raise Loi("Mã sáu số đang bật rồi.", ma=409)
    bi_mat = base64.b32encode(secrets.token_bytes(20)).decode()
    kho.ghi(
        "", "INSERT INTO hai_lop VALUES(?,?,0) ON CONFLICT(nguoi) DO UPDATE SET khoa=excluded.khoa", n["ma"], khoa.ma_hoa({"khoa": bi_mat})
    )
    return {"khoa": bi_mat, "uri": f"otpauth://totp/Zero:{quote(n['ten'])}?secret={bi_mat}&issuer=Zero"}


@router.post("/api/hai-lop/bat")
def bat_hai_lop(ma: str = can(), n: dict = Depends(ai)):
    if not (d := _hai_lop(n["ma"])) or not _dung_ma(khoa.giai(d["khoa"])["khoa"], ma):
        raise Loi("Mã sáu số không đúng.", "Xem lại mã đang hiện trong ứng dụng rồi nhập lại.")
    kho.ghi("", "UPDATE hai_lop SET bat=1 WHERE nguoi=?", n["ma"])
    return {"bat": True}


@router.delete("/api/hai-lop")
def tat_hai_lop(n: dict = Depends(ai)):
    kho.ghi("", "DELETE FROM hai_lop WHERE nguoi=?", n["ma"])
    return {"bat": False}
