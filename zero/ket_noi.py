"""Ứng dụng nối qua MCP: hiểu đoạn dán vào, cất khoá, nối thử, liệt kê công cụ, dựng cấu hình cho Claude."""
import asyncio
import json
import os
import re
import shlex
import shutil
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse

import anyio
import httpx
from mcp import ClientSession, StdioServerParameters, stdio_client
from mcp.client.sse import sse_client
from mcp.client.streamable_http import streamable_http_client

from . import dong_co, kho, khoa, nhat_ky, quyen
from .loi import Loi

CHO_LENH, CHO_HTTP, NGHI_THU_LAI = 180, 30, 300
CACH_DAN = "Dán một trong ba: địa chỉ MCP (https://...), câu lệnh (npx ..., uvx ..., python ...), hoặc đoạn JSON có mcpServers."
_TEN_KHOA = r"[\w-]*(?:key|token|secret|password|passwd|auth)[\w-]*"
_GIU_CHO = re.compile(r"^\s*$|\$\{[^}]*\}|<[^<>]+>|\byour[-_ ]|\bmy[-_](?:api|token|key|secret)|x{4,}|\.\.\.|^\*+$|[-_ ]here\b|\bchange[-_ ]?me\b", re.I)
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
        return {"ten": ten or _ten_tu_url(url), "truyen": "sse" if sse else "http", "url": url, "bi_mat": dict(s.get("headers") or {})}
    lenh, doi = s.get("command"), [str(a) for a in s.get("args") or []]
    if not isinstance(lenh, str) or not lenh.strip():
        raise Loi(f"Mục {ten or 'này'} không có địa chỉ (url) cũng không có câu lệnh (command).", CACH_DAN)
    if not doi and " " in lenh and not Path(lenh).exists():
        lenh, *doi = _cat_lenh(lenh)
    return {"ten": ten or _ten_tu_lenh(lenh, doi), "truyen": "stdio", "command": lenh, "args": doi,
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
        raise Loi("Zero không hiểu đoạn vừa dán" + (f", và máy này không có lệnh {tu[0]}." if len(tu) > 1 else "."), CACH_DAN)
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


def _ten_tu_url(url: str) -> str:
    u = urlparse(url)
    phan = [p for p in (u.hostname or "").split(".") if p not in ("mcp", "www", "api", "com", "net", "org", "io", "app", "dev", "ai", "vn", "co")]
    return f"{u.hostname}-{u.port}" if u.hostname in ("localhost", "127.0.0.1") else (phan[-1] if phan else u.hostname or "ung-dung")


def _ten_tu_lenh(lenh: str, doi: list[str]) -> str:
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
def _slug(ten: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", kho.bo_dau(ten)).strip("-") or "ung-dung"


def _lam_sach(ten: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", ten)


def ra(bo_nao: str, ma: str) -> dict:
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
    if not h:
        raise Loi("Không có ứng dụng này.", ma=404)
    cc = kho.doc(bo_nao, "SELECT ten, mo_ta, hoi_truoc FROM cong_cu WHERE ket_noi=? ORDER BY rowid", ma)
    return {**{k: h[k] for k in ("ma", "ten", "kieu", "trang_thai", "loi", "cach_sua")}, "bat": bool(h["bat"]),
            "dia_chi": re.sub(r"\$\{\w+\}", "•••", h["dia_chi"]), "can_khoa": json.loads(h["can_khoa"]),
            "cong_cu": [{**c, "hoi_truoc": bool(c["hoi_truoc"])} for c in cc]}


def danh_sach(bo_nao: str) -> list[dict]:
    return [ra(bo_nao, h["ma"]) for h in kho.doc(bo_nao, "SELECT ma FROM ket_noi ORDER BY rowid")]


async def them(bo_nao: str, dan_vao: str, ten: str = "", bi_mat: dict | None = None) -> dict | list[dict]:
    muc = hieu(dan_vao)
    if ten and len(muc) == 1:
        muc[0]["ten"] = ten.strip()
    ma = [_cat(bo_nao, m, bi_mat or {}) for m in muc]
    await asyncio.gather(*(thu(bo_nao, m) for m in ma))
    kq = [ra(bo_nao, m) for m in ma]
    return kq[0] if len(kq) == 1 else kq


def _cat(bo_nao: str, m: dict, bi_mat: dict) -> str:
    """Dán lại đúng ứng dụng cũ thì cập nhật nó, không đẻ thêm bản trùng."""
    bm = {**m.pop("bi_mat"), **bi_mat}
    ten = m.pop("ten")
    dia_chi = m.get("url") or " ".join([m["command"], *m["args"]])
    cu = kho.mot(bo_nao, "SELECT ma FROM ket_noi WHERE dia_chi=?", dia_chi)
    cot = {"kieu": "lenh" if m["truyen"] == "stdio" else "http", "dia_chi": dia_chi, "dong_lenh": json.dumps(m, ensure_ascii=False),
           "bi_mat": khoa.ma_hoa(bm)}
    if cu:
        kho.sua(bo_nao, "ket_noi", cu["ma"], **cot)
        return cu["ma"]
    da_co = {_slug(h["ten"]) for h in kho.doc(bo_nao, "SELECT ten FROM ket_noi")} | {"zero"}
    so, goc = 2, ten
    while _slug(ten) in da_co:
        ten, so = f"{goc} {so}", so + 1
    ma = kho.ma_moi()
    kho.them(bo_nao, "ket_noi", ma=ma, ten=ten, **cot, luc=kho.bay_gio())
    return ma


async def sua(bo_nao: str, ma: str, bat: bool | None, bi_mat: dict | None) -> dict:
    ra(bo_nao, ma)
    if bat is not None:
        kho.sua(bo_nao, "ket_noi", ma, bat=int(bat))
    if bi_mat:
        cu = khoa.giai(kho.mot(bo_nao, "SELECT bi_mat FROM ket_noi WHERE ma=?", ma)["bi_mat"])
        kho.sua(bo_nao, "ket_noi", ma, bi_mat=khoa.ma_hoa({**cu, **{k: str(v).strip() for k, v in bi_mat.items()}}))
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
        if _slug(h["kn"]) == slug and _lam_sach(h["ten"]) == ten:
            return h["kn"], h["ten"], bool(h["hoi_truoc"]), h["mo_ta"]
    return slug, ten, quyen.nen_hoi_truoc(ten, "", None, None), ""


def cau_hinh(bo_nao: str) -> tuple[dict, dict, list[str]]:
    """Cấu hình MCP cho Claude. Khoá không nằm trong tệp cấu hình mà đi bằng biến môi trường của riêng lượt đó."""
    ra_, bien, bi_mat = {}, {}, []
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY rowid"):
        if h["trang_thai"] != "tot":
            if h["trang_thai"] == "loi" and time.monotonic() - _lan_thu.get(h["ma"], -1e9) > NGHI_THU_LAI:
                _thu_nen(bo_nao, h["ma"])
            continue
        gia = {}
        bm = _khoa_that(h)
        for i, (k, v) in enumerate(bm.items()):
            bien[f"ZK_{h['ma']}_{i}"] = v
            gia[k] = f"${{ZK_{h['ma']}_{i}}}"
        ra_[_slug(h["ten"])] = _cho_claude(json.loads(h["dong_lenh"]), gia)
        bi_mat += [v for v in bm.values() if len(v) >= 8]
    return ra_, bien, sorted(bi_mat, key=len, reverse=True)


def _thu_nen(bo_nao: str, ma: str) -> None:
    _lan_thu[ma] = time.monotonic()
    viec = asyncio.get_running_loop().create_task(thu(bo_nao, ma))
    _viec_nen.add(viec)
    viec.add_done_callback(_viec_nen.discard)


_viec_nen: set = set()


def hong_luc_chay(bo_nao: str, slug: str) -> str:
    """Claude báo không nối được ứng dụng này: nối thử lại ở nền để trang Ứng dụng có lý do thật."""
    for h in kho.doc(bo_nao, "SELECT ma, ten FROM ket_noi"):
        if _slug(h["ten"]) == slug:
            _thu_nen(bo_nao, h["ma"])
            return h["ten"]
    return slug


def dong_loi_dan(bo_nao: str) -> str:
    dong = []
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY rowid"):
        if h["trang_thai"] == "tot":
            ten = [c["ten"] for c in kho.doc(bo_nao, "SELECT ten FROM cong_cu WHERE ket_noi=? LIMIT 40", h["ma"])]
            dong.append(f"- {h['ten']} (công cụ mcp__{_slug(h['ten'])}__*): {', '.join(ten)}")
        else:
            dong.append(f"- {h['ten']}: đang không dùng được ({h['loi']}). Cần tới nó thì nói rõ lý do này.")
    return "\n".join(dong)


def _khoa_that(h: dict) -> dict:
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


def _cho_claude(m: dict, gia: dict) -> dict:
    """gia: tên khoá thành giá trị (khi nối thử) hoặc thành tham chiếu biến môi trường (khi giao cho Claude)."""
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
    bm, m = _khoa_that(h), json.loads(h["dong_lenh"])
    kq = {"trang_thai": "tot", "loi": None, "cach_sua": None, "can_khoa": []}
    thieu = [k for k, v in bm.items() if _GIU_CHO.search(v) and (v.strip() or re.search(_TEN_KHOA, k, re.I))]
    try:
        if thieu:
            raise CanKhoa(thieu)
        cong_cu = await _noi(_cho_claude(m, bm), kho.thu_muc_tep(bo_nao))
        _luu_cong_cu(bo_nao, ma, cong_cu)
    except CanKhoa as e:
        kq = {"trang_thai": "can_khoa", "loi": e.loi, "cach_sua": e.cach_sua, "can_khoa": e.ten}
    except Loi as e:
        kq = {"trang_thai": "loi", "loi": e.loi, "cach_sua": e.cach_sua, "can_khoa": []}
    except Exception as e:
        nhat_ky.log.exception("Nối thử %s hỏng", h["ten"])
        kq = {"trang_thai": "loi", "loi": f"{type(e).__name__}: {e}", "cach_sua": "Bấm Thử lại. Nếu vẫn lỗi, kiểm lại đoạn đã dán.", "can_khoa": []}
    kq = khoa.che(kq, sorted((v for v in bm.values() if len(v) >= 8), key=len, reverse=True))
    kho.sua(bo_nao, "ket_noi", ma, **{**kq, "can_khoa": json.dumps(kq["can_khoa"])})
    nhat_ky.ghi(bo_nao, f"Nối {h['ten']}: {kq['trang_thai']}", kq["loi"] or "", loi=kq["trang_thai"] == "loi")
    return ra(bo_nao, ma)


class CanKhoa(Loi):
    def __init__(self, ten: list[str], loi: str = "", cach_sua: str = ""):
        super().__init__(loi or f"Ứng dụng này cần khoá: {', '.join(ten)}.", cach_sua or "Lấy khoá trong trang cài đặt của ứng dụng đó rồi điền vào đây.")
        self.ten = ten


def _luu_cong_cu(bo_nao: str, ma: str, cong_cu: list) -> None:
    with kho.mo(bo_nao) as con:
        tay = {h["ten"]: h["hoi_truoc"] for h in con.execute("SELECT ten, hoi_truoc FROM cong_cu WHERE ket_noi=? AND nguoi_dat=1", (ma,))}
        con.execute("DELETE FROM cong_cu WHERE ket_noi=?", (ma,))
        for c in cong_cu:
            chu_thich, mo_ta = c.annotations, (c.description or "").strip()
            hoi = quyen.nen_hoi_truoc(c.name, mo_ta, chu_thich and chu_thich.readOnlyHint, chu_thich and chu_thich.destructiveHint)
            con.execute("INSERT OR REPLACE INTO cong_cu VALUES(?,?,?,?,?)", (ma, c.name, mo_ta[:600], tay.get(c.name, int(hoi)), int(c.name in tay)))


async def _noi(c: dict, cwd: Path) -> list:
    return await (_noi_lenh(c, cwd) if c["type"] == "stdio" else _noi_http(c))


async def _liet_ke(doc, viet) -> list:
    async with ClientSession(doc, viet) as s:
        await s.initialize()
        ds, tiep = [], None
        while True:
            trang = await s.list_tools(cursor=tiep)
            ds += trang.tools
            tiep = trang.nextCursor
            if not tiep:
                return ds


async def _noi_lenh(c: dict, cwd: Path) -> list:
    if not (shutil.which(c["command"]) or Path(c["command"]).exists()):
        cai = _CAI.get(c["command"], "Cài chương trình đó, hoặc dán đường dẫn đầy đủ tới nó")
        raise Loi(f"Máy này chưa có lệnh {c['command']}.", f"{cai}, mở lại Zero rồi bấm Thử lại.")
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as nk:
        try:
            with anyio.fail_after(CHO_LENH):
                async with stdio_client(StdioServerParameters(command=c["command"], args=c["args"], cwd=cwd,
                                                              env={**dong_co.bien_moi_truong(), **c["env"]}), errlog=nk) as (doc, viet):
                    return await _liet_ke(doc, viet)
        except Exception as e:
            nk.seek(0)
            noi = nk.read()[-3000:].strip()
            loi = _goc_loi(e)
            can = [b for b in dict.fromkeys(_BIEN_THIEU.findall(noi)) if b not in c["env"]]
            if can and re.search(r"requir|missing|not set|must|provide|undefined|need|thiếu|cần", noi, re.I):
                raise CanKhoa(can[:4], f"Ứng dụng báo thiếu {', '.join(can[:4])}.") from e
            if isinstance(loi, TimeoutError):
                raise Loi(f"Chờ {CHO_LENH // 60} phút mà ứng dụng chưa trả lời. {noi[-400:]}", "Kiểm tra mạng rồi bấm Thử lại, lần đầu nó phải tải về.") from e
            raise Loi(f"Chương trình tắt ngay khi mở. Nó báo: {noi[-600:] or loi}", "Đọc dòng báo ở trên, sửa câu lệnh rồi dán lại.") from e


async def _noi_http(c: dict) -> list:
    async def bang(kieu: str) -> list:
        with anyio.fail_after(CHO_HTTP):
            if kieu == "sse":
                async with sse_client(c["url"], headers=c["headers"]) as (doc, viet):
                    return await _liet_ke(doc, viet)
            async with httpx.AsyncClient(headers=c["headers"], timeout=CHO_HTTP) as k, streamable_http_client(c["url"], http_client=k) as (doc, viet, _):
                return await _liet_ke(doc, viet)
    try:
        return await bang(c["type"])
    except Exception as e:
        raise await _vi_sao_http(c, _goc_loi(e)) from e


async def _vi_sao_http(c: dict, loi: BaseException) -> Loi:
    """Gõ cửa một lần bằng HTTP trần để biết lý do thật."""
    may = urlparse(c["url"]).netloc
    try:
        than = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "zero", "version": "1"}}}
        async with httpx.AsyncClient(timeout=15) as k, k.stream(
                "GET" if c["type"] == "sse" else "POST", c["url"], json=None if c["type"] == "sse" else than,
                headers={**c["headers"], "Accept": "application/json, text/event-stream"}) as t:
            if not t.is_success:
                await t.aread()
    except httpx.HTTPError as e:
        return Loi(f"Không nối được tới {may}: {e or type(e).__name__}.", "Kiểm tra địa chỉ, và ứng dụng đó có đang chạy không.")
    if t.status_code in (401, 403):
        ten = next((k for k in c["headers"]), "Authorization")
        if c["headers"]:
            return CanKhoa([ten], f"{may} không nhận khoá này (mã {t.status_code}).", "Kiểm lại khoá còn hạn và đủ quyền, rồi dán lại.")
        if "resource_metadata" in t.headers.get("www-authenticate", ""):
            return CanKhoa([ten], f"{may} đòi đăng nhập qua trình duyệt (OAuth), Zero chưa đăng nhập kiểu này được.",
                           f"Nếu ứng dụng cho tạo mã truy cập (API key, token) thì dán mã đó vào đây. Không có thì dán câu lệnh này thay cho địa chỉ, "
                           f"trình duyệt sẽ mở ra để đăng nhập: npx -y mcp-remote {c['url']}")
        return CanKhoa([ten], f"{may} đòi mã đăng nhập.", "Lấy mã truy cập (API key, token) trong trang cài đặt của ứng dụng rồi dán vào đây.")
    if t.status_code == 404:
        return Loi(f"{may} không có máy chủ MCP ở địa chỉ này (mã 404).", "Xem lại đuôi địa chỉ, thường là /mcp hoặc /sse.")
    if "html" in t.headers.get("content-type", ""):
        return Loi("Địa chỉ này là trang web thường, không phải máy chủ MCP.", "Tìm chữ MCP trong tài liệu của ứng dụng để lấy đúng địa chỉ.")
    if t.is_success:
        return Loi(f"{may} có trả lời nhưng không theo chuẩn MCP: {loi}", "Kiểm lại địa chỉ rồi bấm Thử lại.")
    return Loi(f"{may} báo lỗi {t.status_code}: {t.text[:300]}", "Đợi một lát rồi bấm Thử lại.")


def _goc_loi(e: BaseException) -> BaseException:
    while isinstance(e, BaseExceptionGroup):
        e = e.exceptions[0]
    return e
