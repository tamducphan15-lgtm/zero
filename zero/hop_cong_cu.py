"""Hộp công cụ cho động cơ không phải Claude Code: công cụ của Zero, của ứng dụng đang nối, và đọc, ghi, tìm tệp, chạy lệnh. Mọi lời gọi qua đúng cửa `quyen.hoi_quyen`.

ChatGPT lấy hộp qua MCP ở /mcp-hop/{chìa}, còn Claude API và OpenRouter thì Zero tự gọi hộp giữa hai lần hỏi model."""
import asyncio
import base64
import fnmatch
import json
import mimetypes
import os
import re
import secrets
import shutil
import subprocess
import tempfile
from datetime import timedelta
from pathlib import Path

import httpx
import mcp.types as mt
import pywintypes
from mcp import ClientSession, StdioServerParameters, stdio_client
from mcp.client.sse import sse_client
from mcp.client.streamable_http import streamable_http_client
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.responses import Response

from . import dong_co, mang, mcp_zero, nhat_ky, quyen, vong
from .loi import Loi

CHO_NOI, CHO_LENH, CAT = 60, 120, 60_000
ANH = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
BO_QUA = {".git", "node_modules", "__pycache__", ".venv"}
_mo: dict[str, "Hop"] = {}
_da_liet_ke: dict[str, list[mt.Tool]] = {}  # công cụ của từng ứng dụng, để lượt sau khỏi phải mở ứng dụng mới biết nó có gì


def _cc(ten: str, mo_ta: str, bat_buoc: list[str], **truong) -> mt.Tool:
    return mt.Tool(name=ten, description=mo_ta, inputSchema=mcp_zero._khuon(bat_buoc, **truong))


_SO, _CO = {"type": "integer"}, {"type": "boolean"}
MAY = [
    _cc("Read", "Đọc một tệp chữ, ảnh hoặc PDF. Tệp văn phòng thì dùng doc_tep.", ["file_path"], file_path="Đường dẫn, tính từ thư mục làm việc.", offset={**_SO, "description": "Đọc từ dòng này."}, limit={**_SO, "description": "Số dòng, mặc định 2000."}),
    _cc("Write", "Ghi trọn một tệp chữ, đè tệp cũ nếu có.", ["file_path", "content"], file_path="Đường dẫn, tính từ thư mục làm việc.", content="Nội dung trọn vẹn."),
    _cc("Edit", "Thay một đoạn chữ trong tệp.", ["file_path", "old_string", "new_string"], file_path="Đường dẫn.", old_string="Đoạn cũ, phải khớp đúng một chỗ.", new_string="Đoạn mới.", replace_all={**_CO, "description": "Thay mọi chỗ khớp."}),
    _cc("Glob", "Tìm tệp theo tên.", ["pattern"], pattern="Mẫu tên như **/*.xlsx.", path="Thư mục bắt đầu, trống là thư mục làm việc."),
    _cc("Grep", "Tìm chữ trong các tệp chữ.", ["pattern"], pattern="Biểu thức chính quy, không phân biệt hoa thường.", path="Tệp hoặc thư mục, trống là thư mục làm việc.", glob="Chỉ tìm trong tệp có tên khớp mẫu này."),
]
LENH = _cc("Bash", "Chạy một lệnh máy bằng bash.", ["command", "description"], command="Câu lệnh.", description="Vài chữ nói lệnh này làm gì.", timeout={**_SO, "description": "Mili giây, mặc định 120000, tối đa 1800000."})


class Hop:
    """`async with Hop(yc, phat)`: mở công cụ cho một lượt. `phat` nhận sự kiện goi, kq, may_chu như `dong_co.chay` phát ra."""

    def __init__(self, yc: "dong_co.YeuCau", phat):
        self.yc, self.l, self.phat = yc, yc.l, phat
        self.chia = secrets.token_urlsafe(24)
        self.cwd = yc.cwd.resolve()
        self.cong_cu: dict[str, mt.Tool] = {}
        self.rieng = {t.name: ham for t, ham in yc.them}
        self.app: dict[str, tuple[_UngDung, str]] = {}
        self._app: list[_UngDung] = []

    async def __aenter__(self) -> "Hop":
        for t, _ in self.yc.them:
            self.cong_cu[t.name] = t
        if self.l:
            for t in MAY if not self.yc.chi_doc else [c for c in MAY if c.name in dong_co.CONG_CU_DOC]:
                self.cong_cu[t.name] = t
        if self.l and not self.yc.chi_doc:
            if self.yc.la_chu:
                self.cong_cu["Bash"] = LENH
            for t in [*mcp_zero.CONG_CU, *(c for _, ds in mang.gop("CONG_CU") for c in ds)]:
                if t.name != "hoi_quyen":
                    self.cong_cu["mcp__zero__" + t.name] = t
            await self._mo_ung_dung()
        _mo[self.chia] = self
        return self

    async def _mo_ung_dung(self) -> None:
        self._app = [_UngDung(slug, _dien(c, self.yc.bien), self.cwd) for slug, c in self.yc.mcp.items() if slug != "zero"]
        ds = await asyncio.gather(*(a.liet_ke() for a in self._app), return_exceptions=True)
        for a, cc in zip(self._app, ds):
            if isinstance(cc, BaseException):
                nhat_ky.log.warning("Hộp công cụ không nối được %s: %r", a.slug, cc)
            else:
                for t in cc:
                    ten = f"mcp__{a.slug}__{re.sub(r'[^a-zA-Z0-9_-]', '_', t.name)}"
                    self.cong_cu[ten], self.app[ten] = t, (a, t.name)
        self.phat(("may_chu", [{"name": a.slug, "status": "failed" if isinstance(cc, BaseException) else "connected"} for a, cc in zip(self._app, ds)]))

    async def __aexit__(self, *_) -> None:
        _mo.pop(self.chia, None)
        await asyncio.gather(*(a.dong() for a in self._app), return_exceptions=True)

    async def goi(self, ten: str, a: dict) -> tuple[list, bool]:
        """Chạy một công cụ. Trả về (các khối nội dung MCP, có lỗi không)."""
        if ten not in self.cong_cu:
            return [_chu(f"Không có công cụ {ten}.")], True
        ma = "hop_" + secrets.token_hex(6)
        self.phat(("goi", ma, ten, a))
        try:
            khoi, loi = await self._lam(ten, a, ma)
        except asyncio.CancelledError:
            raise
        except Loi as e:
            khoi, loi = [_chu(f"{e.loi} {e.cach_sua or ''}".strip())], True
        except Exception as e:
            khoi, loi = [_chu(f"{type(e).__name__}: {e}")], True
        chu, nhac = "\n".join(k.text if isinstance(k, mt.TextContent) else f"[{k.type}]" for k in khoi), ""
        if self.l:  # Claude Code làm hai việc này qua móc, xem mảng lam_ro
            nhac = vong.loi_nhac(vong.dem(self.l, ma, ten, a, chu, loi))
            if ten in self.app and not loi and all(isinstance(k, mt.TextContent) for k in khoi) and (ngan := vong.rut_gon(self.l, ten, chu)):
                khoi, chu = [_chu(ngan)], ngan
        self.phat(("kq", ma, chu, loi))
        return [*khoi, _chu(nhac)] if nhac else khoi, loi

    async def _lam(self, ten: str, a: dict, ma: str) -> tuple[list, bool]:
        khuon = self.cong_cu[ten].inputSchema
        if thieu := [k for k in khuon.get("required") or [] if k not in a]:
            raise Loi(f"Thiếu tham số {', '.join(thieu)}. Khuôn đúng: {json.dumps(khuon, ensure_ascii=False)}")
        if ten in self.rieng:
            return [_chu(self.rieng[ten](a))], False
        if ten.startswith("mcp__zero__"):
            chu, loi = await mcp_zero.goi(self.l, ten.removeprefix("mcp__zero__"), a)
            return [_chu(chu)], loi
        if ten in ("Glob", "Grep"):
            a = {**a, "path": a.get("path") or "."}
        if ten in self.app or ten == "Bash" or not self.yc.la_chu:  # Chủ đọc, ghi tệp thì khỏi hỏi, y như Claude Code đang chạy
            ly_do, a = await quyen.hoi_quyen(self.l, ten, a, ma)
            if ly_do:
                return [_chu(ly_do)], True
        if ten in self.app:
            ung_dung, goc = self.app[ten]
            kq = await (await ung_dung.noi()).call_tool(goc, a, read_timeout_seconds=timedelta(seconds=1800))
            return kq.content or [_chu(json.dumps(kq.structuredContent, ensure_ascii=False) if kq.structuredContent else "(xong, không có chữ trả về)")], bool(kq.isError)
        if self.l and ten in ("Write", "Edit", "Bash"):  # Claude Code báo việc này qua móc, xem dong_co
            await asyncio.to_thread(mang.truoc_buoc, self.l, ten, a)
        if ten == "Bash":
            return await _bash(a, self.cwd)
        return await asyncio.to_thread(getattr(self, "_" + ten.lower()), a), False

    # ---------- tệp ----------
    def _read(self, a: dict) -> list:
        tep = self._tep(a["file_path"])
        duoi = tep.suffix.lower()
        if duoi in ANH:
            return [mt.ImageContent(type="image", data=base64.b64encode(tep.read_bytes()).decode(), mimeType=mimetypes.types_map.get(duoi, "image/webp"))]
        if duoi == ".pdf":
            return [mt.EmbeddedResource(type="resource", resource=mt.BlobResourceContents(uri=tep.as_uri(), mimeType="application/pdf", blob=base64.b64encode(tep.read_bytes()).decode()))]
        dong, tu = _chu_tep(tep).splitlines(), max(int(a.get("offset") or 1), 1)
        lay = dong[tu - 1:tu - 1 + int(a.get("limit") or 2000)]
        con = len(dong) - (tu - 1) - len(lay)
        return [_chu(_gon("\n".join(f"{i}\t{d[:2000]}" for i, d in enumerate(lay, tu))) + (f"\n(còn {con} dòng, đọc tiếp bằng offset)" if con > 0 else "") or "(tệp trống)")]

    def _write(self, a: dict) -> list:
        tep = self.cwd / a["file_path"]
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(a["content"], "utf-8", newline="")
        return [_chu(f"Đã ghi {a['file_path']}, {len(a['content'])} chữ.")]

    def _edit(self, a: dict) -> list:
        tep, cu = self._tep(a["file_path"]), a["old_string"]
        chu = tep.read_bytes().decode("utf-8")
        if "\r\n" in chu and "\r\n" not in cu:
            cu, a = cu.replace("\n", "\r\n"), {**a, "new_string": a["new_string"].replace("\n", "\r\n")}
        n = chu.count(cu) if cu else 0
        if n == 0 or n > 1 and not a.get("replace_all"):
            raise Loi("Không thấy đoạn cũ trong tệp." if not n else f"Đoạn cũ khớp {n} chỗ. Đưa đoạn dài hơn, hoặc đặt replace_all.")
        tep.write_bytes(chu.replace(cu, a["new_string"]).encode("utf-8"))
        return [_chu(f"Đã sửa {n} chỗ trong {a['file_path']}.")]

    def _glob(self, a: dict) -> list:
        return [_chu("\n".join(self._ten(t) for t in self._khop(a["path"], a["pattern"])[:300]) or "Không có tệp nào khớp.")]

    def _grep(self, a: dict) -> list:
        mau, ra = re.compile(a["pattern"], re.I), []
        goc = self.cwd / a["path"]
        for t in [goc] if goc.is_file() else self._khop(a["path"], "**/*"):
            if a.get("glob") and not any(fnmatch.fnmatch(t.name, m.rsplit("/", 1)[-1]) for m in _mo_ngoac(a["glob"])) or t.stat().st_size > 10_000_000:
                continue
            try:
                ra += [f"{self._ten(t)}:{i}: {d.strip()[:400]}" for i, d in enumerate(_chu_tep(t).splitlines(), 1) if mau.search(d)]
            except Loi:
                continue
            if len(ra) >= 300:
                break
        return [_chu("\n".join(ra[:300]) or "Không thấy.")]

    def _tep(self, duong: str) -> Path:
        tep = self.cwd / duong
        if not tep.is_file():
            raise Loi(f"Không có tệp {duong}.", "Dùng Glob để xem tên đúng.")
        return tep

    def _khop(self, tu: str, mau: str) -> list[Path]:
        """Người không phải Chủ chỉ thấy tệp trong thư mục làm việc, kể cả khi mẫu tên có `..`."""
        ds = [t for m in _mo_ngoac(mau) for t in (self.cwd / tu).glob(m) if t.is_file() and not BO_QUA & set(t.parts) and (self.yc.la_chu or t.resolve().is_relative_to(self.cwd))]
        return sorted(set(ds), key=lambda t: -t.stat().st_mtime)

    def _ten(self, t: Path) -> str:
        return (t.relative_to(self.cwd) if t.is_relative_to(self.cwd) else t).as_posix()


def _chu(chu: str) -> mt.TextContent:
    return mt.TextContent(type="text", text=chu)


def _mo_ngoac(mau: str) -> list[str]:
    """`*.{md,txt}` thành `*.md` và `*.txt`: model quen viết vậy mà pathlib không hiểu."""
    if not (n := re.search(r"\{([^{}]*)\}", mau)):
        return [mau]
    return [r for x in n[1].split(",") for r in _mo_ngoac(mau[:n.start()] + x + mau[n.end():])]


def _gon(chu: str) -> str:
    return chu if len(chu) <= CAT else f"{chu[:CAT // 2]}\n… (đã cắt {len(chu) - CAT} chữ) …\n{chu[-CAT // 2:]}"


def _chu_tep(tep: Path) -> str:
    tho = tep.read_bytes()
    if b"\0" in tho[:4000]:
        raise Loi("Tệp này không phải tệp chữ.", "Excel, Word, PowerPoint thì đọc bằng doc_tep.")
    return tho.decode("utf-8-sig", "replace")


def _dien(vat, bien: dict):
    """Cấu hình của lượt để khoá ở dạng ${tên biến}: điền giá trị thật."""
    if isinstance(vat, str):
        return re.sub(r"\$\{(\w+)\}", lambda m: bien.get(m[1], m[0]), vat)
    if isinstance(vat, dict):
        return {k: _dien(v, bien) for k, v in vat.items()}
    return [_dien(v, bien) for v in vat] if isinstance(vat, list) else vat


# ---------- lệnh máy ----------
def _duong_bash() -> str:
    git = shutil.which("git")
    ds = [os.environ.get("CLAUDE_CODE_GIT_BASH_PATH", ""), *([str(Path(git).parents[i] / "bin" / "bash.exe") for i in (1, 2)] if git else []), r"C:\Program Files\Git\bin\bash.exe"]
    if duong := next((d for d in ds if d and Path(d).is_file()), None):  # `bash` trong PATH của Windows thường là WSL, không thấy tệp của máy
        return duong
    raise Loi("Máy này chưa có Git Bash nên không chạy được lệnh.", "Cài Git ở git-scm.com.")


async def _bash(a: dict, cwd: Path) -> tuple[list, bool]:
    p = await asyncio.create_subprocess_exec(_duong_bash(), "-c", a["command"], cwd=cwd, env=dong_co.bien_moi_truong(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                             stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        cay = dong_co.CayTienTrinh(p.pid)
    except pywintypes.error:  # lệnh ngắn đã chạy xong trước khi kịp buộc
        cay = None
    cho = min(int(a.get("timeout") or CHO_LENH * 1000), 1_800_000) / 1000
    try:
        ra, _ = await asyncio.wait_for(p.communicate(), cho)
        if cay:
            cay.tha()
    except TimeoutError:
        raise Loi(f"Lệnh chạy quá {cho:.0f} giây nên đã dừng.") from None
    finally:
        if p.returncode is None:
            cay.giet() if cay else p.kill()
    chu = _gon(ra.decode("utf-8", "replace").strip())
    return [_chu(f"{chu}\n(mã thoát {p.returncode})" if p.returncode else chu or "(xong, không in gì)")], bool(p.returncode)


# ---------- ứng dụng đang nối ----------
class _UngDung:
    """Một ứng dụng MCP. Phiên nối sống trong một việc riêng, vì thư viện đòi mở và đóng ở cùng một chỗ."""

    def __init__(self, slug: str, c: dict, cwd: Path):
        self.slug, self.c, self.cwd = slug, c, cwd
        self.san: asyncio.Future | None = None
        self.viec: asyncio.Task | None = None
        self.het = asyncio.Event()

    async def liet_ke(self) -> list[mt.Tool]:
        khoa = json.dumps(self.c, sort_keys=True)
        if khoa not in _da_liet_ke:
            s, ds, tiep = await self.noi(), [], None
            while True:
                trang = await s.list_tools(cursor=tiep)
                ds, tiep = ds + trang.tools, trang.nextCursor
                if not tiep:
                    break
            _da_liet_ke[khoa] = ds
        return _da_liet_ke[khoa]

    async def noi(self) -> ClientSession:
        if not self.viec:
            self.san = asyncio.get_running_loop().create_future()
            self.viec = asyncio.create_task(self._giu())
        return await asyncio.wait_for(asyncio.shield(self.san), CHO_NOI)

    async def _giu(self) -> None:
        try:
            if self.c["type"] == "stdio":
                with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as nk:
                    async with stdio_client(StdioServerParameters(command=self.c["command"], args=self.c["args"], cwd=self.cwd, env={**dong_co.bien_moi_truong(), **self.c["env"]}), errlog=nk) as (doc, viet):
                        await self._phien(doc, viet)
            elif self.c["type"] == "sse":
                async with sse_client(self.c["url"], headers=self.c["headers"]) as (doc, viet):
                    await self._phien(doc, viet)
            else:
                async with httpx.AsyncClient(headers=self.c["headers"], timeout=httpx.Timeout(30, read=1800)) as k, streamable_http_client(self.c["url"], http_client=k) as (doc, viet, _):
                    await self._phien(doc, viet)
        except Exception as e:
            if not self.san.done():
                self.san.set_exception(e)

    async def _phien(self, doc, viet) -> None:
        async with ClientSession(doc, viet) as s:
            await s.initialize()
            if not self.san.done():
                self.san.set_result(s)
            await self.het.wait()

    async def dong(self) -> None:
        self.het.set()
        if self.viec:
            await asyncio.wait([self.viec], timeout=5)
            self.viec.cancel()
            if self.san.done() and not self.san.cancelled():
                self.san.exception()  # đã báo ở may_chu, đừng để asyncio kêu lần nữa


# ---------- cho ChatGPT mượn hộp qua MCP ----------
may = Server("zero")


def ten_ngoai(ten: str) -> str:
    return ten.removeprefix("mcp__zero__")


@may.list_tools()
async def _danh_sach() -> list[mt.Tool]:
    return [mt.Tool(name=ten_ngoai(ten), description=t.description, inputSchema=t.inputSchema) for ten, t in _cua_loi_goi().cong_cu.items()]


@may.call_tool(validate_input=False)
async def _chay(ten: str, a: dict) -> mt.CallToolResult:
    hop = _cua_loi_goi()
    khoi, loi = await hop.goi(ten if ten in hop.cong_cu else "mcp__zero__" + ten, a or {})
    return mt.CallToolResult(content=khoi, isError=loi)


def _cua_loi_goi() -> Hop:
    return _mo[may.request_context.request.path_params["chia"]]


class DuongMCP:
    """Đường MCP của hộp, mảng `model` gắn vào máy chủ. `chay()` sống cùng máy chủ."""
    ql: StreamableHTTPSessionManager | None = None

    async def chay(self) -> None:
        self.ql = StreamableHTTPSessionManager(may, stateless=True)
        async with self.ql.run():
            await asyncio.Event().wait()

    async def __call__(self, scope, receive, send):
        if scope["path_params"]["chia"] not in _mo:
            return await Response(status_code=404)(scope, receive, send)
        await self.ql.handle_request(scope, receive, send)


duong_mcp = DuongMCP()
