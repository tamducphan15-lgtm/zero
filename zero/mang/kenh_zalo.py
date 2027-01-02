"""Kênh Zalo cá nhân bằng mã QR (câu 36). Zalo không có đường chính thức cho nick cá nhân: một chương trình riêng, chạy tách khỏi Zero, đóng vai Zalo trên trình duyệt. Nick có thể bị hạn chế hoặc khoá, trang nối nói rõ điều đó trước.

Chương trình là gói Node `javis-zalo` ghim đúng một bản (dựng trên thư viện zca-js). `login --json` in mã QR, `mcp start` giữ nick đang đăng nhập và mở các việc đọc, gửi tin qua MCP.
Mỗi nick một thư mục phiên riêng trong thư mục dữ liệu. Chỉ chạy khi người bấm nối, và chỉ một kết nối cho một nick: nick đang mở ở chương trình khác cùng kiểu thì hai bên đá nhau."""

import asyncio
import base64
import binascii
import json
import os
import re
import shutil
import subprocess
import tempfile
import time

from fastapi import APIRouter, Depends, Response
from mcp import ClientSession, StdioServerParameters, stdio_client

from .. import dong_co, kenh, kho, khoa, may as he_may, nhat_ky
from ..duong import bo, quan
from ..kenh import Den, Kenh, Noi
from ..loi import Loi

GOI = "https://git.javisos.com/javis-zalo/archive/v1.16.0.tar.gz"
NHIP = 2.0
HAN_MO, HAN_QR = 600, 100  # giây: tải và mở chương trình lần đầu, rồi một mã sống được bao lâu (thư viện zca-js tự huỷ mã đúng chừng này)
NODE = 20
CAI_NODE = f"Tải Node.js bản {NODE} trở lên ở nodejs.org, cài xong thì tắt Zero rồi mở lại."
_dang_nhap: dict[str, dict] = {}  # trợ lý: lần quét mã đang chạy {trang_thai, qr, het, loi, nha, viec}
_song: dict[str, ClientSession] = {}  # kênh: phiên đang mở, để gửi tin đi cùng đường với chỗ nghe


def _lenh() -> list[str]:
    if os.environ.get("ZERO_ZALO"):
        return json.loads(os.environ["ZERO_ZALO"])
    node, npx = shutil.which("node"), shutil.which("npx")
    cli = node and os.path.join(os.path.dirname(node), "node_modules", "npm", "bin", "npx-cli.js")
    if not npx or not cli or not os.path.isfile(cli):
        raise Loi("Máy này chưa có Node.js nên chưa nối được Zalo cá nhân.", CAI_NODE)
    try:
        ban = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=20, creationflags=he_may.AN).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        ban = ""
    if not (so := re.match(r"v(\d+)", ban)) or int(so[1]) < NODE:
        raise Loi(f"Node.js trên máy này là bản {ban.lstrip('v') or 'không đọc được'}, cũ quá để nối Zalo cá nhân.", CAI_NODE)
    return [node, cli, "-y", "--prefer-offline", GOI]


def _bien(nha: str) -> dict:
    return {**dong_co.bien_moi_truong(), "HOME": nha, "USERPROFILE": nha}


class Zalo(Kenh):
    ma, ten, tran, hinh, de, phut, can = "zalo", "Zalo cá nhân", 1900, "zalo", "Dễ", 5, ["nick phụ, vì Zalo có thể khoá"]
    rui_ro = "Zalo không cho phép cách nối này. Nick có thể bị hạn chế hoặc khoá bất cứ lúc nào, và không ai lấy lại giúp được. Chỉ nên dùng nick phụ của tiệm, đừng dùng nick chính của mình. Muốn chắc chắn thì dùng Zalo OA hoặc Zalo Bot."
    cac_buoc = [
        "Lần đầu, máy tải một chương trình riêng từ mạng về để nói chuyện với Zalo. Chương trình này do người ngoài viết, không phải của Zalo.",
        "Mở Zalo trên điện thoại bằng nick phụ, quét mã hiện ra ở đây. Mỗi mã dùng được chừng một phút rưỡi, hết thì bấm lấy mã mới.",
        "Nick đang nối ở chương trình khác kiểu này thì gỡ bên kia trước, vì mỗi nick chỉ giữ được một kết nối.",
    ]
    qr = True

    async def kiem(self, bi_mat: dict) -> dict:
        raise Loi("Zalo cá nhân nối bằng mã QR.", "Bấm Hiện mã QR.")

    async def song(self, n: Noi, nhan) -> None:
        """Mở chương trình giữ nick, rồi hỏi tin mới. Số thứ tự tin đếm lại từ đầu mỗi lần chương trình mở, nên chỉ nhớ trong phiên này."""
        lenh = _lenh()
        with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as nk:
            try:
                async with (
                    stdio_client(
                        StdioServerParameters(command=lenh[0], args=[*lenh[1:], "mcp", "start"], env=_bien(n.bi_mat["nha"])), errlog=nk
                    ) as (doc, viet),
                    ClientSession(doc, viet) as s,
                ):
                    await asyncio.wait_for(s.initialize(), 180)
                    _song[n.ma] = s
                    tu, ten = 0, {}
                    while True:
                        d = await _goi(s, "zalo_get_messages", limit=100, **({"since": tu} if tu else {}))
                        ds = d.get("messages") or []
                        if any(str(m.get("threadId")) not in ten for m in ds):
                            ten = {
                                str(x.get("threadId") or x.get("id")): x for x in (await _goi(s, "zalo_list_threads")).get("threads") or []
                            }
                        for m in ds:
                            if t := _den(m, ten.get(str(m.get("threadId"))) or {}):
                                await nhan(t)
                        tu = int(d.get("cursor") or d.get("nextCursor") or tu)
                        if not d.get("hasMore"):
                            await asyncio.sleep(NHIP)
            except Loi:
                raise
            except Exception as e:  # chương trình tắt: lý do nằm ở lời báo lỗi của nó
                nk.seek(0)
                loi = nk.read()[-600:]
                if "not logged in" in loi.lower() or "login" in loi.lower():
                    raise Loi("Zalo đã đăng xuất nick này khỏi Zero.", "Bấm Hiện mã QR rồi quét lại.") from None
                raise Loi(f"Chương trình nối Zalo vừa tắt ({type(e).__name__}).", "Zero đang tự mở lại.", loai="mang") from None
            finally:
                _song.pop(n.ma, None)

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        if not (s := _song.get(n.ma)):
            raise Loi("Nick Zalo này đang mất kết nối.", "Đợi Zero nối lại rồi gửi lại.")
        d = await _goi(s, "zalo_send_message", threadId=cuoc, text=chu, threadType=0)
        if d.get("success") is False or "messageId" in d and not d["messageId"]:
            raise Loi(f"Zalo không nhận tin: {d.get('error') or 'không có mã tin'}.")
        return str(d.get("messageId") or "")

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        with tempfile.TemporaryDirectory(prefix="zero-") as tam:
            p = os.path.join(tam, ten)
            with open(p, "wb") as f:
                f.write(du)
            ma, ra, loi = await _chay([*_lenh(), "--json", "msg", "send-image", cuoc, p, "-t", "0"], n.bi_mat["nha"], 120)
        if ma or '"error"' in ra:
            raise Loi(f"Zalo không nhận ảnh: {(loi or ra).strip()[-200:]}")
        return ""


async def _goi(s: ClientSession, ten: str, **ts) -> dict:
    kq = await s.call_tool(ten, ts)
    chu = "\n".join(getattr(k, "text", "") for k in kq.content)
    if kq.isError:
        raise Loi(f"Zalo báo lỗi: {chu[:300]}", loai="mang")
    try:
        d = json.loads(chu)
    except ValueError:
        d = {}
    return d if isinstance(d, dict) else {"messages": d, "threads": d}


def _den(m: dict, cuoc: dict) -> Den | None:
    """Chỉ chat riêng: nhóm trên nick cá nhân thường là chuyện nhà."""
    ma = str(m.get("threadId") or "")
    if not ma or m.get("isGroup") or str(m.get("threadType") or cuoc.get("type") or "").lower() in ("1", "group"):
        return None
    minh = any(m.get(k) is True for k in ("isSelf", "fromMe", "self"))
    loai, chu = str(m.get("type") or "text").lower(), m.get("text")
    anh = next(
        (
            u
            for u in (
                m.get("mediaUrl"),
                m.get("url"),
                (m.get("attachment") or {}).get("url") if isinstance(m.get("attachment"), dict) else "",
            )
            if u and ("image" in loai or "photo" in loai)
        ),
        "",
    )
    if not isinstance(chu, str) or loai not in ("text", "chat", "webchat") and not chu.strip():
        chu = "" if anh or minh else "[Khách gửi tệp, tin thoại hoặc nhãn dán]"
    return Den(
        ma,
        str(m.get("id") or m.get("msgId") or ""),
        chu,
        "" if minh else str(m.get("senderName") or cuoc.get("name") or ""),
        "nguoi" if minh else "khach",
        anh=[anh] if anh else [],
        luc=kenh.giay(m.get("ts") or m.get("timestamp")),
    )


async def _chay(lenh: list[str], nha: str, han: float) -> tuple[int, str, str]:
    p = await asyncio.create_subprocess_exec(
        *lenh,
        env=_bien(nha),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=he_may.AN,
        **he_may.NHOM,
    )
    cay = dong_co.CayTienTrinh(p.pid)
    try:
        ra, loi = await asyncio.wait_for(p.communicate(), han)
        return p.returncode, ra.decode("utf-8", "replace"), loi.decode("utf-8", "replace")
    except TimeoutError:
        raise Loi("Zalo quá lâu không trả lời. Ảnh có thể đã tới, xem trong Zalo rồi hãy gửi lại.", loai="mang") from None
    finally:
        cay.giet()


async def _quet(b: str, x: dict) -> None:
    """Một lần đăng nhập: chương trình in mã QR, rồi in tên nick khi điện thoại đã đồng ý."""
    p = await asyncio.create_subprocess_exec(
        *_lenh(),
        "login",
        "--json",
        env=_bien(x["nha"]),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        limit=2**24,
        creationflags=he_may.AN,
        **he_may.NHOM,
    )
    cay = dong_co.CayTienTrinh(p.pid)
    loi = asyncio.create_task(p.stderr.read())
    try:
        async with asyncio.timeout(HAN_MO) as han:
            async for dong in p.stdout:
                try:
                    d = json.loads(dong)
                except ValueError:
                    continue
                sk = str(d.get("event") or "").lower() if isinstance(d, dict) else ""
                if sk == "qr" and str(d.get("dataUrl") or d.get("image") or "").startswith("data:image"):
                    x |= {"qr": d.get("dataUrl") or d["image"], "trang_thai": "quet", "het": time.time() + HAN_QR}
                    han.reschedule(
                        asyncio.get_running_loop().time() + HAN_QR + 5
                    )  # chương trình tự báo hết hạn trước, đây chỉ là chốt sau cùng
                elif sk in ("error", "failed", "login_error"):
                    if re.match(r"Cannot get (scan|confirm) result", str(d.get("message"))):
                        raise TimeoutError
                    raise Loi(str(d.get("message") or "Zalo không cho đăng nhập."))
                elif sk in ("login", "login_success", "success", "logged_in", "ready", "authenticated"):
                    ma, ten = str(d.get("ownId") or d.get("own_id") or ""), str(d.get("name") or d.get("displayName") or "")
                    if not ma:
                        raise Loi("Zalo đã cho đăng nhập nhưng không cho biết là nick nào.")
                    x |= {"kenh": luu(b, ma, ten or "Zalo cá nhân", x["nha"]), "trang_thai": "xong", "qr": ""}
                    return
        raise Loi("Chương trình nối Zalo tắt trước khi đăng nhập xong. " + (await loi).decode("utf-8", "replace").strip()[-200:])
    except TimeoutError:
        x |= {
            "trang_thai": "loi",
            "loi": "Mã QR đã hết hạn." if x["qr"] else "Đợi mãi mà chương trình nối Zalo chưa mở được. Xem lại mạng rồi thử lại.",
            "qr": "",
        }
    except Loi as e:
        x |= {"trang_thai": "loi", "loi": e.loi, "qr": ""}
    finally:
        loi.cancel()
        cay.giet()


def luu(b: str, ma: str, ten: str, nha: str) -> str:
    """Quét lại đúng nick cũ thì thay phiên, các cuộc chat cũ còn nguyên."""
    for khac in kho.moi_bo_nao():
        if khac != b and kho.mot(khac, "SELECT 1 FROM kh_kenh WHERE loai='zalo' AND ngoai=? AND xoa=0", ma):
            raise Loi("Nick này đang nối ở trợ lý khác.", "Gỡ ở trợ lý kia trước.", 409)
    cu = kho.mot(b, "SELECT * FROM kh_kenh WHERE loai='zalo' AND ngoai=? ORDER BY xoa LIMIT 1", ma)
    cot = {"ten": ten[:80], "bi_mat": khoa.ma_hoa({"nha": nha}), "bat": 1, "xoa": 0, "trang_thai": "tot", "loi": "", "cach_sua": ""}
    k = cu["ma"] if cu else kho.ma_moi()
    kho.sua(b, "kh_kenh", k, **cot) if cu else kho.them(b, "kh_kenh", ma=k, loai="zalo", ngoai=ma, luc=kho.bay_gio(), **cot)
    nhat_ky.ghi(b, "Nối kênh khách", f"Zalo cá nhân: {ten}")
    return k


KENH = Zalo()
router = APIRouter(prefix="/api/khach/zalo", dependencies=[Depends(quan)])


@router.get("/may")
def _xem_may():
    """Máy này còn thiếu gì để nối, hỏi ngay khi mở trang nối. `loi` trống là đủ."""
    try:
        _lenh()
    except Loi as e:
        return {"loi": e.loi, "cach_sua": e.cach_sua}
    return {"loi": ""}


@router.post("/qr")
async def _mo_qr(b: str = Depends(bo)):
    await asyncio.to_thread(_lenh)
    if (x := _dang_nhap.get(b)) and not x["viec"].done():
        x["viec"].cancel()
    nha = kho.goc / "bo_nao" / b / "zalo" / kho.ma_moi()
    nha.mkdir(parents=True)
    x = _dang_nhap[b] = {"trang_thai": "mo", "qr": "", "het": 0, "loi": "", "kenh": "", "nha": str(nha), "luc": time.time()}
    x["viec"] = asyncio.create_task(_quet(b, x))
    return {}


@router.get("/qr")
def _xem_qr(b: str = Depends(bo)):
    x = _dang_nhap.get(b) or {"trang_thai": "", "qr": "", "het": 0, "loi": "", "kenh": ""}
    return {**{k: x[k] for k in ("trang_thai", "qr", "loi", "kenh")}, "con": max(0, round(x["het"] - time.time()))}


@router.get("/qr.png")
def _anh_qr(b: str = Depends(bo)):
    """Chính ảnh mã, để mở ở cửa sổ khác khi trang không vẽ được."""
    try:
        anh = base64.b64decode((_dang_nhap.get(b) or {}).get("qr", "").partition(",")[2], validate=True)
    except binascii.Error:
        anh = b""
    if not anh.startswith(b"\x89PNG"):
        raise Loi("Ảnh mã bị hỏng hoặc mã đã hết hạn.", "Quay lại Zero, bấm Lấy mã mới.", 404)
    return Response(anh, media_type="image/png", headers={"Cache-Control": "no-store"})


@router.delete("/qr")
def _thoi_qr(b: str = Depends(bo)):
    if x := _dang_nhap.pop(b, None):
        x["viec"].cancel()
    return {}
