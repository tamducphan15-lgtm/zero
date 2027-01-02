"""Hộp công cụ gốc: công cụ của Zero, của ứng dụng đang nối. Ở phiên trang Code, máy không phải Claude Code có thêm đọc, ghi, tìm tệp, chạy lệnh ngay trong kho mã. Lượt trò chuyện thường dùng `HopNha` ở `hop_nha.py`.

Claude Code và ChatGPT lấy hộp qua MCP ở /mcp-hop/{chìa}, còn Claude API và OpenRouter thì Zero tự gọi hộp giữa hai lần hỏi model. Mọi lời gọi qua đúng cửa `quyen.hoi_quyen`."""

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
from pathlib import Path

import mcp.types as mt
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.responses import Response

from . import ban_goc, cong_ung_dung, dong_co, kho, mang, may as he_may, mcp_zero, nhat_ky, quyen, vong
from .loi import Loi
from .nguoi import co_may

CHO_LENH, CAT = 120, 60_000
ANH = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
_mo: dict[str, "Hop"] = {}


def _cc(ten: str, mo_ta: str, bat_buoc: list[str], **truong) -> mt.Tool:
    return mt.Tool(name=ten, description=mo_ta, inputSchema=mcp_zero._khuon(bat_buoc, **truong))


_SO, _CO = {"type": "integer"}, {"type": "boolean"}
MAY = [
    _cc(
        "Read",
        "Đọc một tệp chữ, ảnh hoặc PDF. Tệp văn phòng thì dùng doc_tep.",
        ["file_path"],
        file_path="Đường dẫn, tính từ thư mục làm việc.",
        offset={**_SO, "description": "Đọc từ dòng này."},
        limit={**_SO, "description": "Số dòng, mặc định 2000."},
    ),
    _cc(
        "Write",
        "Ghi trọn một tệp chữ, đè tệp cũ nếu có.",
        ["file_path", "content"],
        file_path="Đường dẫn, tính từ thư mục làm việc.",
        content="Nội dung trọn vẹn.",
    ),
    _cc(
        "Edit",
        "Thay một đoạn chữ trong tệp.",
        ["file_path", "old_string", "new_string"],
        file_path="Đường dẫn.",
        old_string="Đoạn cũ, phải khớp đúng một chỗ.",
        new_string="Đoạn mới.",
        replace_all={**_CO, "description": "Thay mọi chỗ khớp."},
    ),
    _cc("Glob", "Tìm tệp theo tên.", ["pattern"], pattern="Mẫu tên như **/*.xlsx.", path="Thư mục bắt đầu, trống là thư mục làm việc."),
    _cc(
        "Grep",
        "Tìm chữ trong các tệp chữ.",
        ["pattern"],
        pattern="Biểu thức chính quy, không phân biệt hoa thường.",
        path="Tệp hoặc thư mục, trống là thư mục làm việc.",
        glob="Chỉ tìm trong tệp có tên khớp mẫu này.",
    ),
]
LENH = _cc(
    "Bash",
    "Chạy một lệnh máy bằng bash.",
    ["command", "description"],
    command="Câu lệnh.",
    description="Vài chữ nói lệnh này làm gì.",
    timeout={**_SO, "description": "Mili giây, mặc định 120000, tối đa 1800000."},
)


class Hop:
    """`async with Hop(yc, phat)`: mở công cụ cho một lượt. `phat` nhận sự kiện goi, kq, may_chu như `dong_co.chay` phát ra."""

    def __init__(self, yc: "dong_co.YeuCau", phat):
        self.yc, self.l, self.phat = yc, yc.l, phat
        self.chia = secrets.token_urlsafe(24)
        self.cwd = yc.cwd.resolve()
        self.la_chu = bool(yc.l) and co_may(yc.l.nguoi)
        self.cong_cu: dict[str, mt.Tool] = {}
        self.rieng = {t.name: ham for t, ham in yc.them}
        self.app: dict[str, tuple[str, str]] = {}  # tên đầy đủ thành (ứng dụng, tên công cụ)
        self.claude = (
            yc.chon.may == "claude"
        )  # Claude Code tự nối ứng dụng qua cổng của Zero, có sẵn công cụ tệp và tự kể các bước, hộp này chỉ lo phần còn lại

    async def __aenter__(self) -> "Hop":
        for t, _ in self.yc.them:
            self.cong_cu[t.name] = t
        if self.l:
            for t in mcp_zero.cong_cu(self.l):
                if self.claude or t.name != "hoi_quyen":
                    self.cong_cu["mcp__zero__" + t.name] = t
        if self.l and not self.claude:
            for t in [*MAY, *([LENH] if self.la_chu else [])]:
                self.cong_cu[t.name] = t
            await self._mo_ung_dung()
        return self._mo_cua()

    def _mo_cua(self) -> "Hop":
        _mo[self.chia] = self
        return self

    async def _mo_ung_dung(self) -> None:
        cac = [slug for slug in self.yc.mcp if slug != "zero"]
        ds = await asyncio.gather(*(cong_ung_dung.cua(self.l, slug).cong_cu_ra() for slug in cac), return_exceptions=True)
        for slug, cc in zip(cac, ds):
            if isinstance(cc, BaseException):
                nhat_ky.log.warning("Hộp công cụ không nối được %s: %r", slug, cc)
            else:
                for t in cc:
                    ten = f"mcp__{slug}__{t.name}"
                    self.cong_cu[ten], self.app[ten] = t, (slug, t.name)
        self.phat(
            ("may_chu", [{"name": slug, "status": "failed" if isinstance(cc, BaseException) else "connected"} for slug, cc in zip(cac, ds)])
        )

    async def __aexit__(self, *_) -> None:
        _mo.pop(self.chia, None)

    def _ma_buoc(self, ten: str) -> str:
        return "hop_" + secrets.token_hex(6)

    def _ten_buoc(self, ten: str) -> str:
        return ten

    async def goi(self, ten: str, a: dict) -> tuple[list, bool]:
        """Chạy một công cụ. Trả về (các khối nội dung MCP, có lỗi không)."""
        if ten not in self.cong_cu:
            return [_chu(f"Không có công cụ {ten}.")], True
        ma = self._ma_buoc(ten)
        self.phat(("goi", ma, self._ten_buoc(ten), a))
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
            nhac = vong.loi_nhac(vong.dem(self.l, ma, self._ten_buoc(ten), a, chu, loi)) + await asyncio.to_thread(mang.nhac_buoc, self.l)
            if (
                ten in self.app
                and not loi
                and all(isinstance(k, mt.TextContent) for k in khoi)
                and (ngan := vong.rut_gon(self.l, ten, chu))
            ):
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
            return await mcp_zero.goi(self.l, ten.removeprefix("mcp__zero__"), a)
        if ten in ("Glob", "Grep"):
            a = {**a, "path": a.get("path") or "."}
        if self.l and (cam := ban_goc.cam_ma(self.l, ten, a)):
            raise Loi(cam)
        if (
            ten in self.app or ten == "Bash" or not self.la_chu or quyen.muc(self.l) == "doc"
        ):  # Chủ đọc, ghi tệp thì khỏi hỏi, y như Claude Code đang chạy
            ly_do, a = await quyen.xin_cua(self.l, ten, a, ma)
            if ly_do:
                return [_chu(ly_do)], True
        if ten in self.app:
            return await self._goi_app(ten, a)
        if ten != "Bash" and quyen.cho_kin(self.l, self.cwd / (a.get("file_path") or a["path"])):
            raise Loi("Chỗ này là dữ liệu của Zero, phiên code không đọc, ghi được.", "Chỉ làm trong kho mã.")
        if self.l and ten in ("Write", "Edit", "Bash"):  # Claude Code báo việc này qua móc, xem dong_co
            await asyncio.to_thread(mang.truoc_buoc, self.l, ten, a)
        if ten == "Bash":
            return await _bash(a, self.cwd, self.yc.bien, self.l)
        return await asyncio.to_thread(getattr(self, "_" + ten.lower()), a), False

    async def _goi_app(self, ten: str, a: dict) -> tuple[list, bool]:
        return await cong_ung_dung.goi(self.l, *self.app[ten], a)

    # ---------- tệp ----------
    def _read(self, a: dict) -> list:
        tep = self._tep(a["file_path"])
        duoi = tep.suffix.lower()
        if duoi in ANH:
            return [
                mt.ImageContent(
                    type="image", data=base64.b64encode(tep.read_bytes()).decode(), mimeType=mimetypes.types_map.get(duoi, "image/webp")
                )
            ]
        if duoi == ".pdf":
            return [
                mt.EmbeddedResource(
                    type="resource",
                    resource=mt.BlobResourceContents(
                        uri=tep.as_uri(), mimeType="application/pdf", blob=base64.b64encode(tep.read_bytes()).decode()
                    ),
                )
            ]
        dong, tu = _chu_tep(tep).splitlines(), max(int(a.get("offset") or 1), 1)
        lay = dong[tu - 1 : tu - 1 + int(a.get("limit") or 2000)]
        con = len(dong) - (tu - 1) - len(lay)
        return [
            _chu(
                _gon("\n".join(f"{i}\t{d[:2000]}" for i, d in enumerate(lay, tu)))
                + (f"\n(còn {con} dòng, đọc tiếp bằng offset)" if con > 0 else "")
                or "(tệp trống)"
            )
        ]

    def _write(self, a: dict) -> list:
        tep = self.cwd / a["file_path"]
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(a["content"], "utf-8", newline="")
        return [_chu(f"Đã ghi {a['file_path']}, {len(a['content'])} chữ.")]

    def _edit(self, a: dict) -> list:
        tep, cu = self._tep(a["file_path"]), a["old_string"]
        moi, n = thay_doan(tep.read_bytes().decode("utf-8"), cu, a["new_string"], bool(a.get("replace_all")))
        tep.write_bytes(moi.encode("utf-8"))
        return [_chu(f"Đã sửa {n} chỗ trong {a['file_path']}.")]

    def _glob(self, a: dict) -> list:
        return [_chu("\n".join(self._ten(t) for t in self._khop(a["path"], a["pattern"])[:300]) or "Không có tệp nào khớp.")]

    def _grep(self, a: dict) -> list:
        mau, ra = re.compile(a["pattern"], re.I), []
        goc = self.cwd / a["path"]
        for t in [goc] if goc.is_file() else self._khop(a["path"], "**/*"):
            if (
                a.get("glob")
                and not any(fnmatch.fnmatch(t.name, m.rsplit("/", 1)[-1]) for m in _mo_ngoac(a["glob"]))
                or t.stat().st_size > 10_000_000
            ):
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
        ds = [
            t
            for m in _mo_ngoac(mau)
            for t in (self.cwd / tu).glob(m)
            if t.is_file()
            and not kho.BO_QUA & set(t.parts)
            and (self.la_chu and not quyen.cho_kin(self.l, t) or t.resolve().is_relative_to(self.cwd))
        ]
        return sorted(set(ds), key=lambda t: -t.stat().st_mtime)

    def _ten(self, t: Path) -> str:
        return (t.relative_to(self.cwd) if t.is_relative_to(self.cwd) else t).as_posix()


def thay_doan(chu: str, cu: str, moi: str, het: bool) -> tuple[str, int]:
    """Thay một đoạn, trả về (chữ mới, số chỗ). Tệp xuống dòng kiểu Windows mà model đưa kiểu thường thì tự khớp."""
    if "\r\n" in chu and "\r\n" not in cu:
        cu, moi = cu.replace("\n", "\r\n"), moi.replace("\n", "\r\n")
    n = chu.count(cu) if cu else 0
    if n == 0 or n > 1 and not het:
        raise Loi("Không thấy đoạn cũ trong tệp." if not n else f"Đoạn cũ khớp {n} chỗ. Đưa đoạn dài hơn, hoặc đặt replace_all.")
    return chu.replace(cu, moi), n


def _chu(chu: str) -> mt.TextContent:
    return mt.TextContent(type="text", text=chu)


def _mo_ngoac(mau: str) -> list[str]:
    """`*.{md,txt}` thành `*.md` và `*.txt`: model quen viết vậy mà pathlib không hiểu."""
    if not (n := re.search(r"\{([^{}]*)\}", mau)):
        return [mau]
    return [r for x in n[1].split(",") for r in _mo_ngoac(mau[: n.start()] + x + mau[n.end() :])]


def _gon(chu: str) -> str:
    return chu if len(chu) <= CAT else f"{chu[: CAT // 2]}\n… (đã cắt {len(chu) - CAT} chữ) …\n{chu[-CAT // 2 :]}"


def _chu_tep(tep: Path) -> str:
    tho = tep.read_bytes()
    if b"\0" in tho[:4000]:
        raise Loi("Tệp này không phải tệp chữ.", "Excel, Word, PowerPoint thì đọc bằng doc_tep.")
    return tho.decode("utf-8-sig", "replace")


# ---------- lệnh máy ----------
def _duong_bash() -> str:
    if not he_may.WIN:
        return shutil.which("bash") or "/bin/sh"
    git = shutil.which("git")
    ds = [
        os.environ.get("CLAUDE_CODE_GIT_BASH_PATH", ""),
        *([str(Path(git).parents[i] / "bin" / "bash.exe") for i in (1, 2)] if git else []),
        r"C:\Program Files\Git\bin\bash.exe",
    ]
    if duong := next(
        (d for d in ds if d and Path(d).is_file()), None
    ):  # `bash` trong PATH của Windows thường là WSL, không thấy tệp của máy
        return duong
    raise Loi("Máy này chưa có Git Bash nên không chạy được lệnh.", "Cài Git ở git-scm.com.")


async def _bash(a: dict, cwd: Path, bien: dict | None = None, l=None) -> tuple[list, bool]:
    p = await asyncio.create_subprocess_exec(
        _duong_bash(),
        "-c",
        a["command"],
        cwd=cwd,
        env=dong_co.bien_moi_truong(bien),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        creationflags=he_may.AN,
        **he_may.NHOM,
    )
    try:
        cay = dong_co.CayTienTrinh(p.pid)
    except Exception:  # lệnh ngắn đã chạy xong trước khi kịp buộc
        cay = None
    cho = min(int(a.get("timeout") or CHO_LENH * 1000), 1_800_000) / 1000
    try:
        ra, _ = await asyncio.wait_for(p.communicate(), cho)
        if cay:
            cay.tha(l)
    except TimeoutError:
        raise Loi(f"Lệnh chạy quá {cho:.0f} giây nên đã dừng.") from None
    finally:
        if p.returncode is None:
            cay.giet() if cay else p.kill()
    chu = _gon(ra.decode("utf-8", "replace").strip())
    return [_chu(f"{chu}\n(mã thoát {p.returncode})" if p.returncode else chu or "(xong, không in gì)")], bool(p.returncode)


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
