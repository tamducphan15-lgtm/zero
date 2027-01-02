"""Cổng ứng dụng: máy trả lời nào (Claude, ChatGPT, máy gọi bằng khoá) cũng gọi ứng dụng qua đây, nên khoá không rời khỏi Zero, và chỗ này lo nối lại, làm mới đăng nhập, ghi sức khoẻ.

Danh sách công cụ lấy từ sổ nên ứng dụng chỉ mở khi có lời gọi đầu tiên. Phiên sống theo lượt. Claude Code vào bằng MCP ở /mcp-ung-dung/{chìa}/{ứng dụng}, máy khác thì `hop_cong_cu` gọi thẳng `UngDung`.
Ứng dụng nhiều công cụ thì chỉ hiện hai công cụ: `tim_viec` để tra tên và khuôn, `lam_viec` để chạy."""

import asyncio
import json
import re
import tempfile
from datetime import timedelta
from difflib import get_close_matches
from pathlib import Path

import anyio
import httpx
import mcp.types as mt
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.shared.exceptions import McpError
from starlette.responses import Response

from . import api_khai, dang_nhap, gan_harness, ket_noi, kho, khoa, luot, nhat_ky, quyen
from .kho_ung_dung import LAM, TIM
from .loi import Loi

CHO_MO, CHO_GOI, NGHI = 60, timedelta(seconds=1800), 0.4
TU_CHOI = {
    403: ("báo tài khoản đang nối thiếu quyền cho việc này", "Đăng nhập lại bằng tài khoản có quyền."),
    429: ("báo đã hết lượt tạm thời", "Đợi một lát rồi thử lại, có hãng tới hôm sau mới mở lại."),
}  # nối vẫn tốt, gọi lại ngay cũng vậy
GOP = [
    mt.Tool(
        name=TIM,
        description="Tìm việc làm được trong ứng dụng này. Trả về tên việc, mô tả và khuôn tham số để gọi `lam_viec`. Gọi trước khi dùng một việc lần đầu.",
        annotations=mt.ToolAnnotations(readOnlyHint=True),
        inputSchema={
            "type": "object",
            "properties": {
                "tu_khoa": {
                    "type": "string",
                    "description": "Vài từ về việc cần làm, bằng thứ tiếng của tên việc (thường là tiếng Anh), ví dụ: order list. Trống thì trả về tên mọi việc.",
                }
            },
        },
    ),
    mt.Tool(
        name=LAM,
        description="Chạy một việc của ứng dụng này, tên và khuôn tham số lấy từ `tim_viec`.",
        inputSchema={
            "type": "object",
            "properties": {
                "viec": {"type": "string", "description": "Tên việc, đúng như tim_viec trả về."},
                "tham_so": {"type": "object", "description": "Tham số của việc đó, đúng khuôn."},
            },
            "required": ["viec", "tham_so"],
        },
    ),
]
GOP[1].inputSchema["properties"][gan_harness.O_BIET] = gan_harness.KHUON_BIET
for c in GOP:
    c.meta = {"anthropic/alwaysLoad": True}


class ChuaRo(Loi):
    """Mất nối đúng lúc đang làm: có thể đã xong, có thể chưa."""


class _Dut(Exception):
    """Đứt nối. `chua_chay`: chắc chắn ứng dụng chưa nhận lời gọi này, gọi lại không sợ làm hai lần."""

    def __init__(self, loi, chua_chay: bool):
        super().__init__(str(loi))
        self.loi, self.chua_chay = loi, chua_chay


class _Phien:
    """Phiên nối sống trong một việc riêng, vì thư viện đòi mở và đóng ở cùng một chỗ."""

    def __init__(self, bo_nao: str, h: dict, cwd: Path):
        self.san, self.het, self.dut, self.loi = asyncio.get_running_loop().create_future(), asyncio.Event(), asyncio.Event(), None
        self.viec = asyncio.create_task(self._giu(bo_nao, h, cwd))

    async def _giu(self, bo_nao: str, h: dict, cwd: Path) -> None:
        try:
            with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as nk:
                async with ket_noi.phien(bo_nao, h, cwd, nk, self.dut.set) as s:
                    self.san.set_result(s)
                    await self.het.wait()
        except Exception as e:
            self.loi = ket_noi.goc_loi(e)
        finally:
            if not self.san.done():
                self.san.set_result(None)

    async def mo(self):
        try:
            s = await asyncio.wait_for(asyncio.shield(self.san), CHO_MO)
        except TimeoutError:
            raise _Dut("chờ quá lâu mà ứng dụng chưa trả lời", True) from None
        if s is None:
            raise self._vi_sao(True)
        return s

    async def goi(self, ten: str, a: dict) -> mt.CallToolResult:
        s = await self.mo()
        if self.viec.done() or self.dut.is_set():
            raise self._vi_sao(True)
        viec, dut = asyncio.create_task(s.call_tool(ten, a, read_timeout_seconds=CHO_GOI)), asyncio.create_task(self.dut.wait())
        try:
            await asyncio.wait({viec, dut, self.viec}, return_when=asyncio.FIRST_COMPLETED)
            await asyncio.wait({viec}, timeout=NGHI)  # câu trả lời có thể tới ngay trước lúc đứt
            if not viec.done():
                raise self._vi_sao(False)
            return viec.result()
        except (anyio.ClosedResourceError, anyio.BrokenResourceError):
            raise self._vi_sao(True) from None
        except McpError as e:
            if e.error.message in ("Connection closed", "Session terminated"):
                await asyncio.wait({self.viec}, timeout=NGHI)
                raise self._vi_sao(e.error.message == "Session terminated") from None
            return mt.CallToolResult(content=[_chu(e.error.message)], isError=True)
        finally:
            viec.cancel()
            dut.cancel()

    def _vi_sao(self, chua_chay: bool) -> Exception:
        e = self.loi
        if isinstance(e, Loi):
            return e
        if isinstance(e, httpx.HTTPStatusError):
            chua_chay = chua_chay or e.response.status_code in (401, 403, 404, 429, 503)
        elif isinstance(e, (httpx.ConnectError, httpx.ConnectTimeout)):
            chua_chay = True
        return _Dut(e or "ứng dụng tắt giữa chừng", chua_chay)

    async def dong(self) -> None:
        self.het.set()
        await asyncio.wait({self.viec}, timeout=5)
        self.viec.cancel()


class UngDung:
    """Một ứng dụng trong một lượt."""

    def __init__(self, bo_nao: str, slug: str, cwd: Path):
        self.bo_nao, self.slug, self.cwd = bo_nao, slug, cwd
        self.phien: _Phien | None = None
        self.khoa, self.da_dong, self._ds = asyncio.Lock(), False, None

    def hang(self) -> dict:
        h = ket_noi.theo_slug(self.bo_nao, self.slug)
        if not h or not h["bat"]:
            raise Loi("Ứng dụng này vừa bị tắt hoặc gỡ.", "Bật lại ở trang Ứng dụng.")
        return h

    async def cong_cu(self) -> list[mt.Tool]:
        """Công cụ thật của ứng dụng. Sổ cũ chưa giữ khuôn tham số thì mở ứng dụng một lần để lấy."""
        if self._ds is None:
            h = self.hang()
            self._ds = ket_noi.cong_cu_da_luu(self.bo_nao, h["ma"])
            if not self._ds and h["kieu"] != "api":
                await self._mo(h)
                self._ds = ket_noi.cong_cu_da_luu(self.bo_nao, h["ma"])
            self._ds = [
                t for t in self._ds if ket_noi.lam_sach(t.name) not in (TIM, LAM)
            ]  # sổ ghi từ trước còn có thể mang hai tên của cổng
        return self._ds

    async def cong_cu_ra(self) -> list[mt.Tool]:
        """Công cụ như model thấy: tên đã làm sạch, ứng dụng nhiều việc thì gộp còn hai."""
        ds = await self.cong_cu()
        if self.hang()["ma"] in ket_noi.cac_app_gop(self.bo_nao):
            return GOP
        return [
            t.model_copy(
                update={"name": ket_noi.lam_sach(t.name)}
                | ({} if quyen.chac_xem(*ket_noi.khai(t)) else {"inputSchema": _them_o_biet(t.inputSchema)})
            )
            for t in ds
        ]

    async def goi(self, ten: str, a: dict, dem: bool = True) -> mt.CallToolResult:
        """`ten` là tên model thấy. Hỏng thì ném Loi với lời cho người đọc. `dem`: tính là một lần dùng, máy tự kiểm thì không."""
        ds = await self.cong_cu()
        if ten == TIM:
            return mt.CallToolResult(content=[_chu(_tim(ds, str(a.get("tu_khoa") or "")))])
        if ten == LAM:
            ten, a = ket_noi.lam_sach(str(a.get("viec") or "")), a.get("tham_so") or {}
        cc = next((t for t in ds if ket_noi.lam_sach(t.name) == ten), None)
        if not cc:
            gan = get_close_matches(ten, [ket_noi.lam_sach(t.name) for t in ds], 5, 0.4)
            raise Loi(
                f"Ứng dụng không có việc {ten}." + (f" Gần giống: {', '.join(gan)}." if gan else ""),
                "Gọi tim_viec để xem tên đúng." if len(ds) > ket_noi.IT else None,
            )
        h, loi = self.hang(), None
        try:
            if h["kieu"] == "api":
                kq = await api_khai.goi(json.loads(h["dong_lenh"]), ket_noi.khoa_that(h), cc.name, a, self.cwd)
            else:
                kq = await self._goi(h, cc, a)
            loi = " ".join(k.text for k in kq.content if isinstance(k, mt.TextContent))[:300] if kq.isError else None
            return kq
        except Loi as e:
            loi = e.loi
            if isinstance(e, (dang_nhap.CanDangNhap, ket_noi.CanKhoa)):
                ket_noi.ghi_trang_thai(self.bo_nao, h["ma"], e)
            raise
        finally:
            if dem and not self.da_dong:
                kho.sua(self.bo_nao, "ket_noi", h["ma"], goi_luc=kho.bay_gio(), goi_loi=khoa.che(loi, ket_noi.bi_mat_cua(h)))

    async def _goi(self, h: dict, cc: mt.Tool, a: dict) -> mt.CallToolResult:
        chi_doc = quyen.chac_xem(*ket_noi.khai(cc))
        for lan in (1, 2):
            p = None
            try:
                p = await self._mo(h)
                return await p.goi(cc.name, a)
            except Loi:  # cần đăng nhập, sai khoá: phiên này bỏ, lần sau mở phiên mới
                await self._bo(p)
                raise
            except _Dut as e:
                nhat_ky.log.warning("%s đứt nối lần %s: %s", h["ten"], lan, e)
                await self._bo(p)
                if self.da_dong:
                    raise Loi("Lượt này đã dừng.") from None
                if not e.chua_chay and not chi_doc:
                    raise ChuaRo(
                        f"{h['ten']} mất nối đúng lúc đang làm việc này, chưa chắc đã làm xong hay chưa.",
                        "Xem lại trong ứng dụng xem việc đã có chưa rồi mới làm lại, để không làm hai lần.",
                    ) from None
                if (ma := e.loi.response.status_code if isinstance(e.loi, httpx.HTTPStatusError) else 0) in TU_CHOI:
                    raise Loi(f"{h['ten']} {TU_CHOI[ma][0]} (mã {ma}).", TU_CHOI[ma][1]) from None
                if lan == 1:
                    await asyncio.sleep(NGHI)
        # Đã nối lại một lần mà vẫn hỏng: thử nối để có lý do thật, trang Ứng dụng cũng thấy
        k = await ket_noi.thu(self.bo_nao, h["ma"])
        raise Loi(
            f"Đã thử nối lại {h['ten']} mà chưa được: {k['loi'] or 'ứng dụng cứ tắt giữa chừng'}",
            k["cach_sua"] or "Bấm Thử ở trang Ứng dụng.",
        )

    async def _mo(self, h: dict) -> _Phien:
        async with self.khoa:
            if self.da_dong:
                raise Loi("Lượt này đã dừng.")
            if not self.phien:
                self.phien = p = _Phien(self.bo_nao, h, self.cwd)
                try:
                    s = await p.mo()
                    if ket_noi.danh_sach_cu(h) or not self._ds:
                        ket_noi.luu_cong_cu(self.bo_nao, h["ma"], await asyncio.wait_for(ket_noi.liet_ke(s), CHO_MO))
                except BaseException as e:
                    self.phien = None
                    await p.dong()
                    if isinstance(e, (_Dut, Loi, asyncio.CancelledError)):
                        raise
                    raise _Dut(e, True) from e
            return self.phien

    async def _bo(self, p: _Phien | None) -> None:
        if p and self.phien is p:
            self.phien = None
            await p.dong()

    async def dong(self) -> None:
        self.da_dong = True
        if self.phien:
            await self.phien.dong()


def _them_o_biet(k: dict) -> dict:
    return {**k, "properties": {**(k.get("properties") or {}), gan_harness.O_BIET: gan_harness.KHUON_BIET}}


def _chu(chu: str) -> mt.TextContent:
    return mt.TextContent(type="text", text=chu)


def _tim(ds: list[mt.Tool], tu_khoa: str, toi_da: int = 8) -> str:
    tu = [t for t in quyen.tach_tu(tu_khoa).split() if len(t) > 1]
    if not tu:
        return f"{len(ds)} việc: {', '.join(ket_noi.lam_sach(t.name) for t in ds)}\nGọi lại với tu_khoa để lấy mô tả và khuôn tham số."

    def diem(t: mt.Tool) -> float:
        ten, mo_ta = quyen.tach_tu(t.name).split(), kho.bo_dau(t.description or "")
        return (
            sum(3 if k in ten else 2 if any(k in w or w in k and len(w) > 3 for w in ten) else 1 if k in mo_ta else 0 for k in tu)
            - len(ten) / 100
        )

    hang = sorted(((diem(t), i, t) for i, t in enumerate(ds)), key=lambda x: (-x[0], x[1]))
    trung = [t for d, _, t in hang if d >= 0.9]
    if not trung:
        return f'Không thấy việc nào khớp "{tu_khoa}". Thử từ khác, hoặc để trống tu_khoa để xem tên mọi việc.'
    dong = [
        f"- {ket_noi.lam_sach(t.name)}: {re.sub(r'\s+', ' ', t.description or '')[:400]}\n  tham số: {json.dumps(_gon(t.inputSchema), ensure_ascii=False)[:2500]}"
        for t in trung[:toi_da]
    ]
    con = [ket_noi.lam_sach(t.name) for t in trung[toi_da : toi_da + 30]]
    return "\n".join(dong) + (f"\nCũng khớp: {', '.join(con)}" if con else "")


def _gon(k):
    """Bỏ phần không giúp model điền tham số."""
    if isinstance(k, dict):
        return {
            a: _gon(b)
            for a, b in k.items()
            if a not in ("$schema", "title", "additionalProperties") or a == "title" and isinstance(b, dict)
        }
    return [_gon(x) for x in k] if isinstance(k, list) else k


def cua(l: "luot.Luot", slug: str) -> UngDung:
    if slug not in l.app:
        l.app[slug] = UngDung(l.bo_nao, slug, l.cwd)
    return l.app[slug]


async def dong_het(l: "luot.Luot") -> None:
    await asyncio.gather(*(u.dong() for u in l.app.values()), return_exceptions=True)


async def goi(l: "luot.Luot", slug: str, ten: str, a: dict) -> tuple[list, bool]:
    """Lời gọi từ một máy trả lời: kết quả hay lỗi đều thành chữ cho model. Cần đăng nhập lại thì hiện luôn nút dưới câu trả lời."""
    cam, a, ma = await quyen.qua_cua(l, f"mcp__{slug}__{ten}", a)
    if cam:
        return [_chu(cam)], True
    canh_giu, chu = gan_harness.cua(l), lambda khoi: khoa.che(" ".join(k.text for k in khoi if isinstance(k, mt.TextContent)), l.bi_mat)
    try:
        kq = await cua(l, slug).goi(ten, a)
    except Loi as e:
        if ma and not isinstance(e, ChuaRo):  # chưa rõ thì để sổ dừng ở "đã cho chạy", lần sau không gửi lại
            await asyncio.to_thread(canh_giu.ket_qua, ma, khoa.che(e.loi, l.bi_mat), loi=True)
        if isinstance(e, (dang_nhap.CanDangNhap, ket_noi.CanKhoa)) and (h := ket_noi.theo_slug(l.bo_nao, slug)):
            hien(l, {"ma": h["ma"]})
        return [_chu(f"{e.loi} {e.cach_sua or ''}".strip()), *([_chu(CHUA_XEM)] if l.nha and not ma else [])], True
    khoi = kq.content or [
        _chu(json.dumps(kq.structuredContent, ensure_ascii=False) if kq.structuredContent else "(xong, không có chữ trả về)")
    ]
    if ma:
        await asyncio.to_thread(canh_giu.ket_qua, ma, chu(khoi), loi=bool(kq.isError))
    await asyncio.to_thread(canh_giu.vua_doc, gan_harness.phien(l), chu(khoi))
    if l.nha and not ma and kq.isError:
        khoi = [*khoi, _chu(CHUA_XEM)]
    if l.nha and ma in l.nguoi_bam and not kq.isError:  # ứng dụng chỉ trả "OK": không nói thì model tưởng việc tự chạy mà chưa ai duyệt
        khoi = [*khoi, _chu(f"(Zero: {l.goc.nguoi['ten']} vừa đọc thẻ và bấm Đồng ý cho việc này.)")]
    return khoi, bool(kq.isError)


# Cùng lời với lớp canh khi một ứng dụng chỉ đọc báo lỗi
CHUA_XEM = "(Zero: ứng dụng báo lỗi nên chưa xem được. Đừng kết luận là không có. Thử lại một lần, vẫn lỗi thì nói rõ ứng dụng nào không xem được và phần nào của câu trả lời còn thiếu vì vậy.)"


def hien(l: "luot.Luot", the: dict) -> None:
    """Thẻ ứng dụng dưới câu trả lời: {ma} của ứng dụng đã có, {kho} của mục trong kho, hay {dia_chi} để nối mới."""
    cu = l.vet.get("mang", {}).get("ung_dung") or []
    if the not in cu:
        l.ke("ung_dung", [*cu, the])


# ---------- cho Claude Code vào bằng MCP ----------
may = Server("ung-dung")


@may.list_tools()
async def _danh_sach() -> list[mt.Tool]:
    l, slug = _cua_loi_goi()
    if not (h := ket_noi.theo_slug(l.bo_nao, slug)) or not ket_noi.luot_dung_duoc(l, h):
        return []
    try:
        return await cua(l, slug).cong_cu_ra()
    except Exception as e:
        nhat_ky.log.warning("Cổng ứng dụng không mở được %s: %r", slug, e)
        ket_noi.hong_luc_chay(l.bo_nao, slug)
        raise


@may.call_tool(validate_input=False)
async def _chay(ten: str, a: dict) -> mt.CallToolResult:
    khoi, loi = await goi(*_cua_loi_goi(), ten, a or {})
    return mt.CallToolResult(content=khoi, isError=loi)


def _cua_loi_goi() -> tuple["luot.Luot", str]:
    p = may.request_context.request.path_params
    if not (l := luot.theo_chia(p["chia"])):
        raise Loi("Lượt này đã kết thúc.")
    return l, p["slug"]


class DuongMCP:
    ql: StreamableHTTPSessionManager | None = None

    async def chay(self) -> None:
        self.ql = StreamableHTTPSessionManager(may, stateless=True)
        async with self.ql.run():
            await asyncio.Event().wait()

    async def __call__(self, scope, receive, send):
        l = luot.theo_chia(scope["path_params"]["chia"])
        if not l or not ket_noi.theo_slug(l.bo_nao, scope["path_params"]["slug"]):
            return await Response(status_code=404)(scope, receive, send)
        await self.ql.handle_request(scope, receive, send)


duong_mcp = DuongMCP()
