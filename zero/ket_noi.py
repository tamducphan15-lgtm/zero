"""Ứng dụng: hiểu đoạn dán vào, cất khoá, nối thử, liệt kê công cụ, mở phiên. Lúc chạy trong một lượt thì đi qua `cong_ung_dung`, đăng nhập ở `dang_nhap`, API tự khai ở `api_khai`."""
import asyncio
import json
import os
import re
import shlex
import shutil
import tempfile
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import anyio
import httpx
import mcp.types as mt
from mcp import ClientSession, StdioServerParameters, stdio_client
from mcp.client.sse import sse_client
from mcp.client.streamable_http import streamable_http_client

from . import api_khai, dang_nhap, dong_co, goi_web, hinh_ung_dung, kho, kho_ung_dung, khoa, nhat_ky, quyen
from .loi import Loi

CHO_LENH, CHO_HTTP, NGHI_THU_LAI = 180, 30, 300
NHIEU, TRAN_TONG, IT = 40, 120, 10  # số công cụ: quá mức đầu thì gộp ứng dụng đó, mọi ứng dụng cộng lại quá mức sau thì gộp dần từ ứng dụng nhiều nhất
TIM, LAM = "tim_viec", "lam_viec"  # hai công cụ thay cho cả ứng dụng đã gộp, xem cong_ung_dung
CHUA_DIEN = "<chưa điền>"  # ô khoá đang đợi người điền, dù tên ô không giống tên một khoá
LAM_MOI_SAU = timedelta(days=1)  # danh sách công cụ cũ hơn chừng này thì lần mở tới lấy lại
CACH_DAN = "Dán một trong bốn: địa chỉ (https://...), câu lệnh (npx ..., uvx ..., python ...), đoạn JSON có mcpServers, hoặc lệnh mẫu bắt đầu bằng curl."
_TEN_KHOA = r"[\w-]*(?:key|token|secret|password|passwd|auth)[\w-]*"
GIU_CHO = re.compile(r"^\s*$|\$\{[^}]*\}|<[^<>]+>|\byour[-_ ]|\bmy[-_](?:api|token|key|secret)|x{4,}|\.\.\.|^\*+$|[-_ ]here\b|\bchange[-_ ]?me\b", re.I)
_BIEN_THIEU = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*_?(?:KEY|TOKEN|SECRET|PASSWORD|PASS|ID|URL|HOST|EMAIL|DOMAIN)\b")
_CAI = {"npx": "Cài Node.js ở nodejs.org", "node": "Cài Node.js ở nodejs.org", "uvx": "Cài uv ở docs.astral.sh/uv",
        "uv": "Cài uv ở docs.astral.sh/uv", "docker": "Cài Docker Desktop", "bunx": "Cài Bun ở bun.sh", "python": "Cài Python ở python.org"}
_lan_thu: dict[str, float] = {}


# ---------- hiểu đoạn dán vào ----------
def hieu(chu: str) -> list[dict]:
    """Mỗi mục: {ten, truyen: http|sse|stdio, url | command+args, bi_mat}. Khoá trong url, args thay bằng ${tên}."""
    chu = re.sub(r"^```\w*\s*|\s*```$", "", (chu or "").strip()).strip()
    if not chu:
        raise Loi("Chưa dán gì.", CACH_DAN)
    if api_khai.la_mau(chu):
        return [api_khai.tu_chu(chu)]
    if re.fullmatch(r"https?://\S+", chu):
        muc = [_muc("", {"url": chu})]
    elif re.match(r'\{|"[^"]+"\s*:', chu):  # "D:\\x\\may.exe" trong nháy là câu lệnh, "ten": {...} mới là JSON
        muc = _tu_json(chu)
    else:
        muc = [_tu_lenh(chu)]
    return [_tach_khoa(m) for m in muc]


def _tu_json(chu: str) -> list[dict]:
    sach = re.sub(r",(\s*[}\]])", r"\1", re.sub(r"^\s*//.*$", "", chu, flags=re.M))
    if sach.startswith('"'):
        sach = "{" + sach.rstrip(", \n") + "}"
    try:
        d = json.loads(sach)
    except ValueError as e:
        raise Loi(f"Đoạn JSON bị hỏng: {e}.", "Chép lại trọn đoạn, từ dấu { đầu tới dấu } cuối.") from None
    for vo in ("mcp", "mcpServers", "mcp_servers", "servers"):
        if isinstance(d.get(vo), dict):
            d = d[vo]
    if any(k in d for k in ("command", "url", "serverUrl", "httpUrl")):
        d = {"": d}
    muc = [_muc(ten, s) for ten, s in d.items() if isinstance(s, dict)]
    if not muc:
        raise Loi("Đoạn JSON không có máy chủ MCP nào.", CACH_DAN)
    return muc


def _muc(ten: str, s: dict) -> dict:
    url = s.get("url") or s.get("serverUrl") or s.get("httpUrl")
    if url:
        sse = s.get("type") == "sse" or re.search(r"/sse/?($|\?)", url)
        return {"ten": ten or ten_tu_url(url), "truyen": "sse" if sse else "http", "url": url, "bi_mat": dict(s.get("headers") or {})}
    lenh, doi = s.get("command"), [str(a) for a in s.get("args") or []]
    if not isinstance(lenh, str) or not lenh.strip():
        raise Loi(f"Mục {ten or 'này'} không có địa chỉ (url) cũng không có câu lệnh (command).", CACH_DAN)
    if not doi and " " in lenh and not Path(lenh).exists():
        lenh, *doi = _cat_lenh(lenh)
    return {"ten": ten or ten_tu_lenh(lenh, doi), "truyen": "stdio", "command": lenh, "args": doi,
            "bi_mat": {k: str(v) for k, v in (s.get("env") or {}).items()}}


def _cat_lenh(chu: str) -> list[str]:
    tach = shlex.shlex(re.sub(r"[\\`^]\s*\n", " ", chu), posix=True, punctuation_chars=False)
    tach.escape, tach.commenters, tach.whitespace_split = "", "", True
    try:
        return list(tach)
    except ValueError:
        raise Loi("Câu lệnh thiếu dấu nháy đóng.", "Chép lại trọn câu lệnh.") from None


def _tu_lenh(chu: str) -> dict:
    tu, bien = _cat_lenh(chu), {}
    if len(tu) > 3 and tu[1:3] == ["mcp", "add"]:
        return _tu_mcp_add(tu[3:])
    while tu and re.fullmatch(r"[A-Za-z_]\w*=.*", tu[0], re.S):
        k, _, v = tu.pop(0).partition("=")
        bien[k] = v
    if not tu or not (shutil.which(tu[0]) or Path(tu[0]).exists() or tu[0] in _CAI):
        giong_lenh = len(tu) > 1 and chu.isascii() and re.search(r"[-./@]", chu)
        raise Loi("Zero không hiểu đoạn vừa dán" + (f", và máy này không có lệnh {tu[0]}." if giong_lenh else "."), CACH_DAN)
    return _muc("", {"command": tu[0], "args": tu[1:], "env": bien})


def _tu_mcp_add(tu: list[str]) -> dict:
    """Câu `claude mcp add [cờ] tên địa_chỉ` hoặc `... tên -- lệnh`, hay gặp trong tài liệu các hãng."""
    kieu, bi_mat, con = "", {}, []
    while tu:
        t = tu.pop(0)
        if t == "--":
            con += tu
            break
        co, _, gia = t.partition("=") if t.startswith("--") else (t, "", "")
        if co in ("-t", "--transport", "-s", "--scope", "-e", "--env", "-H", "--header"):
            gia = gia or (tu.pop(0) if tu else "")
            if co in ("-t", "--transport"):
                kieu = gia
            elif co in ("-e", "--env", "-H", "--header"):
                k, _, v = gia.partition(":" if "H" in co or "header" in co else "=")
                bi_mat[k.strip()] = v.strip()
        else:
            con.append(t)
    if len(con) < 2:
        raise Loi("Câu mcp add thiếu tên hoặc địa chỉ.", CACH_DAN)
    if re.match(r"https?://", con[1]):
        return _muc(con[0], {"url": con[1], "type": kieu, "headers": bi_mat})
    return _muc(con[0], {"command": con[1], "args": con[2:], "env": bi_mat})


def ten_tu_url(url: str) -> str:
    u = urlparse(url)
    phan = [p for p in (u.hostname or "").split(".") if p not in ("mcp", "www", "api", "com", "net", "org", "io", "app", "dev", "ai", "vn", "co")]
    return f"{u.hostname}-{u.port}" if u.hostname in ("localhost", "127.0.0.1") else (phan[-1] if phan else u.hostname or "ung-dung")


def ten_tu_lenh(lenh: str, doi: list[str]) -> str:
    chu = [a for a in doi if not a.startswith("-") and a not in ("/c", "/k", "run", "dlx", "npx", "uvx", "tool")]
    goi = Path(lenh).stem.lower()
    if goi in ("npx", "uvx", "uv", "bunx", "bun", "node", "deno", "python", "python3", "py", "cmd", "docker") and chu:
        lenh = chu[-1 if goi == "docker" else 0]
    cuoi = re.split(r"[/\\]", lenh)[-1]
    cuoi = re.sub(r"@[\w.^~-]+$", "", cuoi) or cuoi
    return re.sub(r"\.(py|js|mjs|ts|exe|cmd)$|^(mcp[-_])?server[-_]|^mcp[-_]|[-_]mcp([-_]server)?$", "", cuoi) or cuoi


def _tach_khoa(m: dict) -> dict:
    """Khoá nằm lẫn trong địa chỉ hay tham số lệnh: rút ra phần bí mật, để lại ${tên}."""
    bm = m["bi_mat"]

    def cat(ten: str, gia: str) -> str:
        ten = re.sub(r"\W+", "_", ten.strip("-")) or "khoa"
        while ten in bm and bm[ten] != gia:
            ten += "_"
        bm[ten] = gia
        return "${" + ten + "}"

    if "url" in m:
        m["url"] = re.sub(rf"(?<=[?&])({_TEN_KHOA})=([^&#]+)", lambda k: f"{k[1]}={cat(k[1], k[2])}", m["url"], flags=re.I)
        m["url"] = re.sub(r"(?<=/)(?=[\w-]*\d)[\w-]{20,}(?=/|$|\?)", lambda k: cat("khoa_trong_dia_chi", k[0]), m["url"])
        return m
    ra = []
    for i, a in enumerate(m["args"]):
        if k := re.fullmatch(rf"(--?{_TEN_KHOA})=(.+)", a, re.I | re.S):
            a = f"{k[1]}={cat(k[1], k[2])}"
        elif i and re.fullmatch(rf"--?(?:{_TEN_KHOA}|header|H)", m["args"][i - 1], re.I) and not a.startswith("-"):
            a = cat(m["args"][i - 1], a)
        elif re.search(r"://[^/\s:@]+:[^@\s]+@", a):
            a = cat("chuoi_ket_noi", a)
        elif re.search(r"<[^<>]+>", a) and not re.search(r"\s", a.strip("<>")):
            a = cat(a.strip("<>"), a)
        ra.append(a)
    m["args"] = ra
    return m


# ---------- cất và lấy ----------
def slug_cua(ten: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", kho.bo_dau(ten)).strip("-") or "ung-dung"


def lam_sach(ten: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", ten)


def ra(bo_nao: str, ma: str) -> dict:
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    if not h:
        raise Loi("Không có ứng dụng này.", ma=404)
    cc = kho.doc(bo_nao, "SELECT ten, mo_ta, hoi_truoc FROM cong_cu WHERE ket_noi=? ORDER BY rowid", ma)
    bm = khoa.giai(h["bi_mat"])
    o_tuy = kho_ung_dung.o_tuy(h["dich_vu"])
    o_khoa = list(dict.fromkeys([*bm, *o_tuy]))
    return {**{k: h[k] for k in ("ma", "ten", "kieu", "trang_thai", "loi", "cach_sua", "dich_vu", "goi_luc", "goi_loi")}, "bat": bool(h["bat"]),
            "dia_chi": re.sub(r"\$\{\w+\}", "•••", re.sub(r"\{(\w+)\}", lambda m: bm.get(m[1]) or m[0], h["dia_chi"]) if h["kieu"] == "api" else h["dia_chi"]), "can_khoa": json.loads(h["can_khoa"]), "o_khoa": o_khoa, "o_tuy": o_tuy, "o_hien": {k: bm.get(k, "") for k in o_khoa if k in kho_ung_dung.CONG_KHAI}, "nhan": {k: kho_ung_dung.nhan(h["dich_vu"], k) for k in {*o_khoa, *json.loads(h["can_khoa"]), "Authorization"}},
            "dang_nhap": dang_nhap.ra(h) if h["dang_nhap"] else None, **hinh_ung_dung.dia_chi(bo_nao, h), "cong_cu": [{**c, "hoi_truoc": bool(c["hoi_truoc"])} for c in cc]}


def danh_sach(bo_nao: str) -> list[dict]:
    return [ra(bo_nao, h["ma"]) for h in kho.doc(bo_nao, "SELECT ma FROM ket_noi ORDER BY rowid")]


async def them(bo_nao: str, dan_vao: str, ten: str = "", bi_mat: dict | None = None) -> dict | list[dict]:
    muc = hieu(dan_vao)
    if ten and len(muc) == 1:
        muc[0]["ten"] = ten.strip()
    kq = await asyncio.gather(*(them_muc(bo_nao, m, bi_mat or {}, tu_dat=not ten and dan_vao.lstrip()[:1] not in ("{", '"')) for m in muc))
    return kq[0] if len(kq) == 1 else kq


async def them_muc(bo_nao: str, muc: dict, bi_mat: dict, dich_vu: str = "", tu_dat: bool = False) -> dict:
    ma = cat(bo_nao, muc, bi_mat, dich_vu, tu_dat)
    await _thu_hoac_doc(bo_nao, ma)
    return ra(bo_nao, ma)


async def them_tai_khoan(bo_nao: str, ma: str, ten: str) -> dict:
    """Thêm một tài khoản của đúng dịch vụ này: cùng địa chỉ, khoá và đăng nhập riêng."""
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    if not h:
        raise Loi("Không có ứng dụng này.", ma=404)
    if not ten.strip():
        raise Loi("Chưa đặt tên cho tài khoản.", "Đặt tên dễ phân biệt, ví dụ Shop quận 1.")
    if ten_trong(bo_nao, ten.strip()) != ten.strip()[:60]:
        raise Loi("Đã có ứng dụng tên này.", "Đặt tên khác để Zero không nhầm hai tài khoản.", 409)
    moi = kho.ma_moi()
    kho.them(bo_nao, "ket_noi", ma=moi, ten=ten.strip()[:60], **{k: h[k] for k in ("kieu", "dia_chi", "dong_lenh", "dich_vu")}, bi_mat=khoa.ma_hoa({k: CHUA_DIEN for k in khoa.giai(h["bi_mat"])}), luc=kho.bay_gio())
    return await thu(bo_nao, moi)


async def _thu_hoac_doc(bo_nao: str, ma: str) -> None:
    """Địa chỉ dán vào không phải máy chủ MCP thì xem nó có phải tài liệu API không."""
    if (await thu(bo_nao, ma))["trang_thai"] != "loi":
        return
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    m = json.loads(h["dong_lenh"])
    if m["truyen"] != "http" or not (ban := await api_khai.tim(cach_noi(h)["url"])):
        return
    bm, ten = {**ban.pop("bi_mat"), **khoa.giai(h["bi_mat"])}, ban.pop("ten")
    kho.sua(bo_nao, "ket_noi", ma, kieu="api", dong_lenh=json.dumps(ban, ensure_ascii=False), bi_mat=khoa.ma_hoa(bm),
            **({"ten": ten_trong(bo_nao, ten)} if ten and h["ten"] == ten_tu_url(m["url"]) else {}))
    await thu(bo_nao, ma)


def cat(bo_nao: str, m: dict, bi_mat: dict, dich_vu: str = "", tu_dat: bool = False) -> str:
    """Dán lại đúng ứng dụng cũ thì cập nhật nó, không đẻ thêm bản trùng. Người dùng đặt tên khác kèm khoá khác thì đó là một tài khoản nữa. `tu_dat`: tên do Zero đoán ra."""
    bm = {**m.pop("bi_mat"), **bi_mat}
    ten = m.pop("ten")
    dia_chi = m.get("url") or m.get("goc") or " ".join([m["command"], *m["args"]])
    cung = kho.doc(bo_nao, "SELECT ma, ten, bi_mat FROM ket_noi WHERE dia_chi=? ORDER BY rowid", dia_chi)
    cu = next((h for h in cung if slug_cua(h["ten"]) == slug_cua(ten)), None) or next((h for h in cung if tu_dat or not any(bm.values()) or khoa.giai(h["bi_mat"]) == bm), None)
    cot = {"kieu": {"stdio": "lenh", "api": "api"}.get(m["truyen"], "http"), "dia_chi": dia_chi, "dong_lenh": json.dumps(m, ensure_ascii=False), "bi_mat": khoa.ma_hoa(bm)}
    if cu:
        cot["bi_mat"] = khoa.ma_hoa({**khoa.giai(cu["bi_mat"]), **{k: v for k, v in bm.items() if v}})
        if any(bm.values()) and cot["kieu"] == "http":
            dang_nhap.quen(bo_nao, cu["ma"])
        kho.sua(bo_nao, "ket_noi", cu["ma"], **cot, **({"dich_vu": dich_vu} if dich_vu else {}))
        return cu["ma"]
    ma = kho.ma_moi()
    kho.them(bo_nao, "ket_noi", ma=ma, ten=ten_trong(bo_nao, ten), **cot, dich_vu=dich_vu, luc=kho.bay_gio())
    return ma


def ten_trong(bo_nao: str, ten: str, tru: str = "") -> str:
    da_co = {slug_cua(h["ten"]) for h in kho.doc(bo_nao, "SELECT ten FROM ket_noi WHERE ma<>?", tru)} | {"zero"}
    ten = goc = ten[:60]
    so = 2
    while slug_cua(ten) in da_co:
        ten, so = f"{goc} {so}", so + 1
    return ten


async def sua(bo_nao: str, ma: str, bat: bool | None = None, bi_mat: dict | None = None, ten: str | None = None) -> dict:
    h = ra(bo_nao, ma)
    if ten is not None and ten.strip() and ten.strip() != h["ten"]:
        if ten_trong(bo_nao, ten.strip(), ma) != ten.strip()[:60]:
            raise Loi("Đã có ứng dụng tên này.", "Đặt tên khác để Zero không nhầm hai tài khoản.", 409)
        kho.sua(bo_nao, "ket_noi", ma, ten=ten.strip()[:60])
    if bat is not None:
        kho.sua(bo_nao, "ket_noi", ma, bat=int(bat))
    if bi_mat:
        cu = khoa.giai(kho.mot(bo_nao, "SELECT bi_mat FROM ket_noi WHERE ma=?", ma)["bi_mat"])
        moi = {k: kho_ung_dung.boc(h["dich_vu"], k, str(v).strip()) for k, v in bi_mat.items()}
        if h["kieu"] == "http":
            dang_nhap.quen(bo_nao, ma)
        kho.sua(bo_nao, "ket_noi", ma, bi_mat=khoa.ma_hoa({**cu, **moi}))
        await thu(bo_nao, ma)
    return ra(bo_nao, ma)


def xoa(bo_nao: str, ma: str) -> None:
    if not kho.ghi(bo_nao, "DELETE FROM ket_noi WHERE ma=?", ma):
        raise Loi("Không có ứng dụng này.", ma=404)


def dat_hoi_truoc(bo_nao: str, ma: str, ten: str, hoi_truoc: bool) -> None:
    if not kho.ghi(bo_nao, "UPDATE cong_cu SET hoi_truoc=?, nguoi_dat=1 WHERE ket_noi=? AND ten=?", int(hoi_truoc), ma, ten):
        raise Loi("Không có công cụ này.", ma=404)


# ---------- dùng trong một lượt ----------
def tra_cong_cu(bo_nao: str, ten_day_du: str) -> tuple[str, str, bool, str]:
    """mcp__<ứng dụng>__<công cụ> thành (tên ứng dụng, tên công cụ, có hỏi trước không, mô tả)."""
    _, slug, ten = ten_day_du.split("__", 2)
    for h in kho.doc(bo_nao, "SELECT k.ten kn, c.ten, c.hoi_truoc, c.mo_ta FROM cong_cu c JOIN ket_noi k ON k.ma=c.ket_noi"):
        if slug_cua(h["kn"]) == slug and lam_sach(h["ten"]) == ten:
            return h["kn"], h["ten"], bool(h["hoi_truoc"]), h["mo_ta"]
    h = theo_slug(bo_nao, slug)
    return h["ten"] if h else slug, ten, quyen.nen_hoi_truoc(ten, "", None, None), ""


def mo_goi(cong_cu: str, tham_so: dict) -> tuple[str, dict]:
    """Ứng dụng đã gộp chạy mọi việc qua `lam_viec`: trả về tên và tham số của việc thật, để nhãn, quyền và bước kiểm nhìn đúng thứ đang làm."""
    if cong_cu.startswith("mcp__") and not cong_cu.startswith("mcp__zero__") and cong_cu.endswith("__" + LAM) and isinstance(tham_so.get("viec"), str):
        ts = tham_so.get("tham_so")
        return f"{cong_cu.removesuffix(LAM)}{lam_sach(tham_so['viec'])}", ts if isinstance(ts, dict) else {}
    return cong_cu, tham_so


def cau_hinh(bo_nao: str, cong: str) -> tuple[dict, list[str]]:
    """Cấu hình MCP cho máy trả lời: ứng dụng nào cũng là một đường qua cổng của Zero, nên khoá không rời khỏi Zero. Kèm danh sách khoá để che."""
    ra_, bi_mat = {}, []
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY rowid"):
        if h["trang_thai"] != "tot":
            if h["trang_thai"] == "loi" and time.monotonic() - _lan_thu.get(h["ma"], -1e9) > NGHI_THU_LAI:
                _thu_nen(bo_nao, h["ma"])
            continue
        ra_[slug_cua(h["ten"])] = {"type": "http", "url": f"{cong}/{slug_cua(h['ten'])}"}
        bi_mat += bi_mat_cua(h)
    return ra_, sorted(set(bi_mat), key=len, reverse=True)


def bi_mat_cua(h: dict) -> list[str]:
    return [v for v in (*(v for bm in (khoa_that(h), khoa.giai(h["bi_mat"])) for k, v in bm.items() if k not in kho_ung_dung.CONG_KHAI), *dang_nhap.bi_mat(h)) if len(v) >= 8]


def theo_slug(bo_nao: str, slug: str) -> dict | None:
    return next((h for h in kho.doc(bo_nao, "SELECT * FROM ket_noi") if slug_cua(h["ten"]) == slug), None)


def cac_app_gop(bo_nao: str) -> set[str]:
    """Mã các ứng dụng nhiều công cụ: model chỉ thấy hai công cụ tìm và làm, để lời dẫn không phình."""
    dem = sorted(((h["n"], h["ma"]) for h in kho.doc(bo_nao, "SELECT k.ma, count(*) n FROM cong_cu c JOIN ket_noi k ON k.ma=c.ket_noi WHERE k.bat=1 AND k.trang_thai='tot' AND c.giau=0 GROUP BY k.ma")), reverse=True)
    gop = {ma for n, ma in dem if n > NHIEU}
    con = sum(n for n, ma in dem if ma not in gop)
    for n, ma in dem:
        if con > TRAN_TONG and ma not in gop and n > IT:
            gop.add(ma)
            con -= n
    return gop


def _thu_nen(bo_nao: str, ma: str) -> None:
    _lan_thu[ma] = time.monotonic()
    viec = asyncio.get_running_loop().create_task(thu(bo_nao, ma))
    _viec_nen.add(viec)
    viec.add_done_callback(_viec_nen.discard)


_viec_nen: set = set()


def hong_luc_chay(bo_nao: str, slug: str) -> str:
    """Claude báo không nối được ứng dụng này: nối thử lại ở nền để trang Ứng dụng có lý do thật."""
    for h in kho.doc(bo_nao, "SELECT ma, ten FROM ket_noi"):
        if slug_cua(h["ten"]) == slug:
            _thu_nen(bo_nao, h["ma"])
            return h["ten"]
    return slug


def dong_loi_dan(bo_nao: str) -> str:
    dong, nhom, gop = [], {}, cac_app_gop(bo_nao)
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY rowid"):
        if h["trang_thai"] == "tot":
            nhom.setdefault(h["dich_vu"] or h["dia_chi"], []).append(h["ten"])
            ten, dau = [c["ten"] for c in kho.doc(bo_nao, "SELECT ten FROM cong_cu WHERE ket_noi=? AND giau=0", h["ma"])], f"mcp__{slug_cua(h['ten'])}__"
            dong.append(f"- {h['ten']} ({len(ten)} việc, tìm bằng {dau}{TIM} rồi chạy bằng {dau}{LAM}): {_nhom_viec(ten)}" if h["ma"] in gop else f"- {h['ten']} (công cụ {dau}*): {', '.join(ten)}")
        else:
            dong.append(f"- {h['ten']}: đang không dùng được ({h['loi']}). Cần tới nó thì nói rõ lý do này" + (", và gọi `noi_ung_dung` để hiện nút Đăng nhập." if h["trang_thai"] == "dang_nhap" else "."))
    for ds in nhom.values():
        if len(ds) > 1:
            dong.append(f"- {', '.join(ds)} là {len(ds)} tài khoản riêng của cùng một dịch vụ. Dùng đúng tài khoản người dùng nêu và nói rõ đã dùng tài khoản nào. Câu hỏi không nói tài khoản nào: "
                        "việc chỉ xem thì xem cả hai rồi trả lời riêng từng tài khoản, việc gửi hay sửa thì gọi `hoi_lai` cho họ chọn, không đoán.")
    return "\n".join(dong)


_TU_CHUNG = {"api", "id", "by", "v1", "v2", "all", "and", "for", "with", "from", "the", "one", "many", "bulk", "batch", "new"}


def _nhom_viec(ten: list[str]) -> str:
    """Các từ hay gặp trong tên việc, để model biết ứng dụng có gì mà không phải đọc cả danh sách."""
    dem: dict[str, int] = {}
    for t in ten:
        for tu in {w for w in quyen.tach_tu(t).split() if len(w) > 2 and w not in _TU_CHUNG and not (quyen.CHI_DOC.match(w) or quyen.LAM_THAT.search(w) or quyen.HOI_TRUOC.search(w))}:
            dem[tu] = dem.get(tu, 0) + 1
    return ", ".join(sorted(dem, key=lambda w: (-dem[w], w))[:25])


def khoa_that(h: dict) -> dict:
    """Khoá đã điền, kể cả ${TÊN} lấy từ biến môi trường của máy và mã trần thêm chữ Bearer."""
    kq = {}
    for k, v in khoa.giai(h["bi_mat"]).items():
        v = re.sub(r"\$\{(?:env:)?(\w+)\}", lambda m: os.environ.get(m[1], m[0]), v)
        if k.lower() == "authorization" and v and " " not in v:
            v = "Bearer " + v
        kq[k] = v
    return kq


def _thay(chu: str, gia: dict) -> str:
    return re.sub(r"\$\{(\w+)\}", lambda m: gia.get(m[1], m[0]), chu)


def cach_noi(h: dict) -> dict:
    """Địa chỉ hay câu lệnh thật của một ứng dụng, khoá đã điền."""
    m, gia = json.loads(h["dong_lenh"]), khoa_that(h)
    goc = m.get("url") or " ".join(m["args"])
    rieng = {k: v for k, v in gia.items() if "${" + k + "}" not in goc}
    if "url" in m:
        return {"type": m["truyen"], "url": _thay(m["url"], gia), "headers": rieng}
    lenh, *dau = lenh_that(m["command"])
    return {"type": "stdio", "command": lenh, "args": [*dau, *(_thay(a, gia) for a in m["args"])], "env": rieng}


def lenh_that(lenh: str) -> list[str]:
    """npx, uvx trên Windows là tệp .cmd: chạy thẳng node khi được, không thì qua cmd /c. Tệp .py, .js thì mở bằng python, node."""
    if Path(lenh).suffix.lower() in (".py", ".js", ".mjs"):
        return [*lenh_that("python" if lenh.lower().endswith(".py") else "node"), lenh]
    duong = shutil.which(lenh, path=dong_co.bien_moi_truong()["PATH"]) or lenh
    if not duong.lower().endswith((".cmd", ".bat")):
        return [duong]
    node, cli = Path(duong).with_name("node.exe"), Path(duong).parent / "node_modules/npm/bin" / f"{Path(duong).stem}-cli.js"
    return [str(node), str(cli)] if node.exists() and cli.exists() else ["cmd", "/c", duong]


# ---------- nối thử ----------
async def thu(bo_nao: str, ma: str) -> dict:
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    if not h:
        raise Loi("Không có ứng dụng này.", ma=404)
    _lan_thu[ma] = time.monotonic()
    bm, loi = khoa_that(h), None
    thieu = [k for k, v in bm.items() if GIU_CHO.search(v) and (v.strip() or re.search(_TEN_KHOA, k, re.I) or h["kieu"] == "api")]
    try:
        if thieu:
            raise CanKhoa(thieu)
        if h["kieu"] == "api":
            m = json.loads(h["dong_lenh"])
            await api_khai.thu(m, bm)
            luu_cong_cu(bo_nao, ma, api_khai.cong_cu(m))
        else:
            luu_cong_cu(bo_nao, ma, await (_noi_lenh if h["kieu"] == "lenh" else _noi_http)(bo_nao, h))
    except Loi as e:
        loi = e
    except Exception as e:
        nhat_ky.log.exception("Nối thử %s hỏng", h["ten"])
        loi = Loi(f"Không nối được {h['ten']}.", "Bấm Thử lại. Nếu vẫn lỗi, kiểm lại đoạn đã dán.")
    ghi_trang_thai(bo_nao, ma, loi)
    hinh_ung_dung.goi_tim(bo_nao, ma)
    return ra(bo_nao, ma)


def ghi_trang_thai(bo_nao: str, ma: str, loi: Loi | None) -> None:
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    if not h:
        return
    tt = "tot" if not loi else "dang_nhap" if isinstance(loi, dang_nhap.CanDangNhap) else "can_khoa" if isinstance(loi, CanKhoa) else "loi"
    kq = khoa.che({"loi": loi and loi.loi, "cach_sua": loi and loi.cach_sua}, sorted(bi_mat_cua(h), key=len, reverse=True))
    kho.sua(bo_nao, "ket_noi", ma, trang_thai=tt, **kq, can_khoa=json.dumps(loi.ten if isinstance(loi, CanKhoa) else []))
    nhat_ky.ghi(bo_nao, f"Nối {h['ten']}: {tt}", kq["loi"] or "", loi=tt == "loi")


class CanKhoa(Loi):
    def __init__(self, ten: list[str], loi: str = "", cach_sua: str = ""):
        super().__init__(loi or f"Ứng dụng này cần khoá: {', '.join(ten)}.", cach_sua or "Lấy khoá trong trang cài đặt của ứng dụng đó rồi điền vào đây.")
        self.ten = ten


_XEM = re.compile(r"\b(?:get|list|search|read|find|fetch|query|describe|count|view|suggest|download|lookup)\b")


def chi_doc(c: mt.Tool) -> bool:
    """Việc này chỉ xem: theo lời khai của máy chủ, không khai thì theo tên."""
    if c.annotations and c.annotations.readOnlyHint is not None:
        return c.annotations.readOnlyHint
    tu = quyen.tach_tu(c.name)
    return bool(_XEM.search(tu)) and not (quyen.LAM_THAT.search(tu) or quyen.HOI_TRUOC.search(tu))


def luu_cong_cu(bo_nao: str, ma: str, cong_cu: list[mt.Tool]) -> None:
    with kho.mo(bo_nao) as con:
        cu = {h["ten"]: dict(h) for h in con.execute("SELECT ten, hoi_truoc, nguoi_dat, giau, mo_ta_rieng FROM cong_cu WHERE ket_noi=?", (ma,))}
        tay = {t: h["hoi_truoc"] for t, h in cu.items() if h["nguoi_dat"]}
        h = dict(con.execute("SELECT dich_vu, dang_nhap FROM ket_noi WHERE ma=?", (ma,)).fetchone())
        hoi_ghi = kho_ung_dung.khai(h["dich_vu"]).get("hoi_ghi")
        if dang_nhap.chi_xem(h):
            cong_cu = [c for c in cong_cu if chi_doc(c)] or cong_cu  # tên việc không cho biết gì thì để nguyên, hãng tự chặn
        con.execute("DELETE FROM cong_cu WHERE ket_noi=?", (ma,))
        for c in cong_cu:
            chu_thich, mo_ta = c.annotations, (c.description or "").strip()
            hoi = quyen.nen_hoi_truoc(c.name, mo_ta, chu_thich and chu_thich.readOnlyHint, chu_thich and chu_thich.destructiveHint) or bool(hoi_ghi) and not chi_doc(c)
            con.execute("INSERT OR REPLACE INTO cong_cu(ket_noi, ten, mo_ta, hoi_truoc, nguoi_dat, khuon, giau, mo_ta_rieng) VALUES(?,?,?,?,?,?,?,?)",
                        (ma, c.name, mo_ta[:600], tay.get(c.name, int(hoi)), int(c.name in tay), c.model_dump_json(exclude_none=True, by_alias=True, exclude={"icons", "outputSchema", "execution"}),
                         cu.get(c.name, {}).get("giau", 0), cu.get(c.name, {}).get("mo_ta_rieng", "")))
        con.execute("UPDATE ket_noi SET liet_ke_luc=? WHERE ma=?", (kho.bay_gio(), ma))


def cong_cu_da_luu(bo_nao: str, ma: str) -> list[mt.Tool]:
    """Trống là sổ cũ chưa giữ khuôn tham số, hoặc chưa nối lần nào."""
    ds = kho.doc(bo_nao, "SELECT khuon, mo_ta_rieng FROM cong_cu WHERE ket_noi=? AND giau=0 ORDER BY rowid", ma)
    return [mt.Tool.model_validate_json(h["khuon"]).model_copy(update={"description": h["mo_ta_rieng"]} if h["mo_ta_rieng"] else {}) for h in ds] if all(h["khuon"] for h in ds) else []


def danh_sach_cu(h: dict) -> bool:
    return not h["liet_ke_luc"] or datetime.now().astimezone() - datetime.fromisoformat(h["liet_ke_luc"]) > LAM_MOI_SAU


# ---------- mở phiên ----------
@asynccontextmanager
async def phien(bo_nao: str, h: dict, cwd: Path, nk, dut=None):
    """Một phiên MCP tới ứng dụng. `nk` là tệp nhận lời báo lỗi của câu lệnh, `dut()` được gọi khi máy chủ cắt ngang câu trả lời."""
    c = cach_noi(h)
    auth = dang_nhap.KemToken(bo_nao, h["ma"]) if h["dang_nhap"] and khoa.giai(h["dang_nhap"]).get("token") else None

    async def canh(tra: httpx.Response) -> None:
        if dut and "event-stream" in tra.headers.get("content-type", "") and tra.request.method == "POST" and b'"tools/call"' in tra.request.content:
            tra.stream = _CanhDut(tra.stream, dut)
    if c["type"] == "stdio":
        mo = stdio_client(StdioServerParameters(command=c["command"], args=c["args"], cwd=cwd, env={**dong_co.bien_moi_truong(), **c["env"]}), errlog=nk)
    elif c["type"] == "sse":
        mo = sse_client(c["url"], headers=c["headers"], timeout=CHO_HTTP, sse_read_timeout=1800, auth=auth)
    else:
        mo = _http(c, auth, canh)
    async with mo as (doc, viet, *_), ClientSession(doc, viet) as s:
        hinh_ung_dung.nho(bo_nao, h["ma"], (await s.initialize()).serverInfo)
        yield s


@asynccontextmanager
async def _http(c: dict, auth, canh):
    async with goi_web.khach(headers=c["headers"], timeout=httpx.Timeout(CHO_HTTP, read=1800), auth=auth, event_hooks={"response": [canh]}) as k, streamable_http_client(c["url"], http_client=k) as kenh:
        yield kenh


class _CanhDut(httpx.AsyncByteStream):
    """Thư viện MCP nuốt mất chuyện máy chủ tắt giữa câu trả lời rồi đợi mãi. Máy chủ có đánh số sự kiện (`id:`) thì để thư viện tự nối tiếp."""

    def __init__(self, goc, dut):
        self.goc, self.dut = goc, dut

    async def __aiter__(self):
        co_so = False
        try:
            async for khuc in self.goc:
                co_so = co_so or bool(re.search(rb"(?:^|\n)id:", khuc))
                yield khuc
        except httpx.HTTPError:
            if not co_so:
                self.dut()
            raise
        if not co_so:
            self.dut()

    async def aclose(self) -> None:
        await self.goc.aclose()


async def liet_ke(s: ClientSession) -> list[mt.Tool]:
    ds, tiep = [], None
    while True:
        trang = await s.list_tools(cursor=tiep)
        ds += trang.tools
        tiep = trang.nextCursor
        if not tiep:
            return ds


async def _noi_lenh(bo_nao: str, h: dict) -> list:
    c = cach_noi(h)
    if not (shutil.which(c["command"]) or Path(c["command"]).exists()):
        cai = _CAI.get(c["command"], "Cài chương trình đó, hoặc dán đường dẫn đầy đủ tới nó")
        raise Loi(f"Máy này chưa có lệnh {c['command']}.", f"{cai}, mở lại Zero rồi bấm Thử lại.")
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as nk:
        try:
            with anyio.fail_after(CHO_LENH):
                async with phien(bo_nao, h, kho.thu_muc_tep(bo_nao), nk) as s:
                    return await liet_ke(s)
        except Exception as e:
            nk.seek(0)
            noi = nk.read()[-3000:].strip()
            loi = goc_loi(e)
            can = [b for b in dict.fromkeys(_BIEN_THIEU.findall(noi)) if b not in c["env"]]
            if can and re.search(r"requir|missing|not set|must|provide|undefined|need|thiếu|cần", noi, re.I):
                raise CanKhoa(can[:4], f"Ứng dụng báo thiếu {', '.join(can[:4])}.") from e
            if isinstance(loi, TimeoutError):
                raise Loi(f"Chờ {CHO_LENH // 60} phút mà ứng dụng chưa trả lời. {noi[-400:]}", "Kiểm tra mạng rồi bấm Thử lại, lần đầu nó phải tải về.") from e
            raise Loi(f"Chương trình tắt ngay khi mở. Nó báo: {noi[-600:] or loi}", "Đọc dòng báo ở trên, sửa câu lệnh rồi dán lại.") from e


async def _noi_http(bo_nao: str, h: dict) -> list:
    if (urlparse(h["dia_chi"]).hostname or "").endswith("mcp.googleapis.com") and not khoa.giai(h["dang_nhap"]).get("token") and not khoa.giai(h["bi_mat"]):
        # Google cho người lạ xem danh sách công cụ, tới lúc gọi mới từ chối: không hỏi trước thì thẻ báo đang chạy mà câu nào cũng hỏng
        if hang := await dang_nhap.do(cach_noi(h)["url"]):
            dang_nhap.nho_hang(bo_nao, h["ma"], hang)
        raise dang_nhap.CanDangNhap(f"{h['ten']} cần đăng nhập.", "Bấm Đăng nhập, trang của Google mở ra, bấm cho phép là xong.")
    try:
        with anyio.fail_after(CHO_HTTP):
            async with phien(bo_nao, h, kho.thu_muc_tep(bo_nao), None) as s:
                return await liet_ke(s)
    except Exception as e:
        loi = goc_loi(e)
        raise loi if isinstance(loi, Loi) else await _vi_sao_http(bo_nao, h, loi) from e


async def _vi_sao_http(bo_nao: str, h: dict, loi: BaseException) -> Loi:
    """Gõ cửa một lần bằng HTTP trần để biết lý do thật."""
    c = cach_noi(h)
    may, da_vao = urlparse(c["url"]).netloc, bool(h["dang_nhap"] and khoa.giai(h["dang_nhap"]).get("token"))
    try:
        if da_vao:
            c["headers"] = {**c["headers"], "Authorization": f"Bearer {await dang_nhap.token(bo_nao, h['ma'])}"}
        than = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "zero", "version": "1"}}}
        async with goi_web.khach(timeout=15) as k, k.stream(
                "GET" if c["type"] == "sse" else "POST", c["url"], json=None if c["type"] == "sse" else than,
                headers={**c["headers"], "Accept": "application/json, text/event-stream"}) as t:
            if not t.is_success:
                await t.aread()
    except Loi as e:
        return e
    except httpx.HTTPError as e:
        nhat_ky.log.warning("Gõ cửa %s hỏng: %s", may, e or type(e).__name__)
        return Loi(f"Không nối được tới {may}.", "Kiểm tra địa chỉ, và ứng dụng đó có đang chạy không.")
    if t.status_code in (401, 403):
        if da_vao:
            return dang_nhap.CanDangNhap(f"{h['ten']} không nhận đăng nhập này nữa (mã {t.status_code}).", "Bấm Đăng nhập lại, chọn đúng tài khoản có quyền.")
        if c["headers"]:
            return CanKhoa([next(iter(c["headers"]))], f"{may} không nhận khoá này (mã {t.status_code}).", "Kiểm lại khoá còn hạn và đủ quyền, rồi dán lại.")
        if hang := await dang_nhap.do(c["url"], t):
            dang_nhap.nho_hang(bo_nao, h["ma"], hang)
            return dang_nhap.CanDangNhap(f"{h['ten']} cần đăng nhập.", "Bấm Đăng nhập, trang của hãng mở ra, bấm cho phép là xong.")
        return CanKhoa(["Authorization"], f"{may} đòi mã đăng nhập.", "Lấy mã truy cập (API key, token) trong trang cài đặt của ứng dụng rồi dán vào đây.")
    if t.status_code == 404:
        return Loi(f"{may} không có máy chủ MCP ở địa chỉ này (mã 404).", "Xem lại đuôi địa chỉ, thường là /mcp hoặc /sse.")
    if "html" in t.headers.get("content-type", ""):
        return Loi("Địa chỉ này là trang web thường, không phải máy chủ MCP.", "Tìm chữ MCP trong tài liệu của ứng dụng để lấy đúng địa chỉ.")
    if t.is_success:
        nhat_ky.log.warning("%s trả lời không theo chuẩn MCP: %s", may, loi)
        return Loi(f"{may} có trả lời nhưng không theo chuẩn MCP.", "Kiểm lại địa chỉ rồi bấm Thử lại.")
    return Loi(f"{may} báo lỗi {t.status_code}: {t.text[:300]}", "Đợi một lát rồi bấm Thử lại.")


def goc_loi(e: BaseException) -> BaseException:
    while isinstance(e, BaseExceptionGroup):
        e = e.exceptions[0]
    return e
