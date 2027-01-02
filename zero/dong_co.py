"""Động cơ của một lượt: chọn máy nào chạy, và Claude Code (dựng lệnh, đọc luồng sự kiện, giết cả cây tiến trình, dịch lỗi ra lời). ChatGPT ở `dc_codex`, hai máy gọi bằng khoá ở `dc_api`."""

import asyncio
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import AsyncIterator, Callable
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from pathlib import Path

from . import goc_zero, may as he_may, vet
from .loi import Loi
from .nguoi import co_may

CONG_CU_CHU = "Bash,Read,Write,Edit,NotebookEdit,Glob,Grep,WebFetch,WebSearch,Task,TaskStop,ToolSearch"
CONG_CU_XA = "Read,Write,Edit,Glob,Grep,WebSearch,ToolSearch"  # Chủ mở trang Code từ xa: không có lệnh máy
MODEL_CHAM = "sonnet"
THE_DOI_MODEL = "doi_model"  # thẻ xin cho việc nặng sang máy dự phòng
DOI_NGUOI_BAM = float(os.environ.get("ZERO_DOI_BAM", 600))
_GIU_BIEN = {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_GIT_BASH_PATH"}


@dataclass(frozen=True)
class Chon:
    """Máy và model cho một lần hỏi. Để trống `model`, `muc` là theo mặc định của máy đó."""

    may: str = "claude"  # claude | chatgpt | claude_api | openrouter
    model: str = ""
    muc: str = ""  # mức suy luận: low, medium, high, xhigh, max
    khoa: str = field(default="", repr=False)
    thay: str = ""  # câu nói cho người dùng khi đây là máy dự phòng


@dataclass
class YeuCau:
    chu: str
    cwd: Path
    loi_dan: str
    tam: Path
    mcp: dict
    bien: dict
    phien: str | None = None
    chon: Chon = Chon()
    ke: Callable[[], str] | None = None  # kể lại hội thoại, cho máy không còn giữ phiên. Trống là cố ý bắt đầu mới
    l: "object | None" = None  # lượt đang chạy, để hộp công cụ biết hỏi quyền ai
    them: list = field(default_factory=list)  # [(mt.Tool, hàm)] thêm vào hộp công cụ, dùng khi đo khả năng của máy
    hop: "Callable | None" = None  # hộp công cụ riêng: lượt chỉ có đúng các công cụ trong đó, không tìm trên mạng, và `loi_dan` là toàn bộ lời dẫn. Xem luot_khach


_NHAC_TEP, _LENH_DAU = re.compile(r"(?<![\w\u200b])@"), re.compile(r"\A([\s\ufeff]*)/")
_NHAC_TEP_XA = re.compile(r"(?<![\w\u200b\"'(,])@(?=\"[^\"]*(?:\.\.|:)|[\"'(]?(?:[A-Za-z]:|[\\/~.])|\S*\.\.[\\/])")


def chi_la_chu(chu: str) -> str:
    """Chữ có thể do người ngoài viết (khách, webhook, thành viên khác). Claude Code tự mở tệp khi thấy `@đường-dẫn`, không qua công cụ nào nên không danh sách nào chặn được: thêm một dấu vô hình trước nó là hết.
    Đã thử 29/12/2026: khách gõ `@đường dẫn` là model đọc ra được nội dung tệp trên máy."""
    return _NHAC_TEP.sub("\u200b@", _LENH_DAU.sub("\\1\u200b/", chu))


def chan_tep_xa(chu: str) -> str:
    """Câu của Chủ cũng mang theo lời khách, webhook, kết quả lần trước. Chỉ chặn `@` dẫn ra ngoài thư mục làm việc, để mã Chủ dán vào như `@property`, `@types/node` còn nguyên. Chủ cần tệp ở xa thì Claude tự mở bằng Read."""
    return _NHAC_TEP_XA.sub("\u200b@", chu)


def _exe_that(duong: str) -> list[str]:
    """Claude cài bằng npm là tệp .cmd: cmd.exe cắt lời dẫn ở dấu xuống dòng đầu tiên nên việc phụ hỏng hết. Tìm chương trình thật đứng sau nó."""
    if not duong.lower().endswith((".cmd", ".bat")):
        return [duong]
    goc = Path(duong).parent / "node_modules/@anthropic-ai/claude-code"
    if exe := next((e for e in (goc / "bin/claude.exe", goc / "claude.exe") if e.is_file()), None):
        return [str(exe)]
    if (goc / "cli.js").is_file() and (node := shutil.which("node")):
        return [node, str(goc / "cli.js")]
    return [duong]


def lenh_claude() -> list[str]:
    if os.environ.get("ZERO_CLAUDE"):
        return json.loads(os.environ["ZERO_CLAUDE"])
    duong = shutil.which("claude") or shutil.which("claude", path=str(Path.home() / ".local" / "bin"))
    if not duong:
        raise chua_noi()
    return _exe_that(duong)


def bien_moi_truong(them: dict | None = None) -> dict:
    """Biến môi trường sạch: bỏ dấu vết phiên Claude Code khác, thêm python của Zero vào đầu PATH."""
    bien = {
        k: v
        for k, v in os.environ.items()
        if k in _GIU_BIEN or not (k.startswith(("CLAUDE", "MCP_")) or k in ("ANTHROPIC_BASE_URL", "VIRTUAL_ENV", "OPENBLAS_NUM_THREADS"))
    }
    doi = str(int(DOI_NGUOI_BAM + 300) * 1000)
    bien |= (
        dict(
            PATH=f"{he_may.VENV}{os.pathsep}{bien.get('PATH', '')}",
            PYTHONUTF8="1",
            PYTHONIOENCODING="utf-8",
            DISABLE_AUTOUPDATER="1",
            CLAUDE_CODE_DISABLE_AUTO_MEMORY="1",
            CLAUDE_CODE_DISABLE_BACKGROUND_TASKS="1",
            BASH_MAX_TIMEOUT_MS="1800000",
            MCP_TIMEOUT="60000",
            MCP_TOOL_TIMEOUT=doi,
            CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT=doi,
        )
        | goc_zero.bien_cong_cu()
        | (them or {})
    )
    return bien


class CayTienTrinh(he_may.CayTienTrinh):
    def tha(self, l=None) -> None:
        """Lượt xong bình thường: chương trình Zero mở giúp người dùng (Excel, trình duyệt) được sống tiếp, và có tên trong sổ để dọn được ở trang Máy này."""
        if con := self.con():
            _bao_so("may_nay", "ghi_so", con, l)
        self.tha_ra()


async def _mo(lenh: list[str], cwd: Path, bien: dict, vao: str):
    try:
        p = await asyncio.create_subprocess_exec(
            *lenh,
            cwd=cwd,
            env=bien,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            limit=2**27,
            creationflags=he_may.AN,
            **he_may.NHOM,
        )
    except OSError as e:
        raise Loi(f"Không mở được Claude Code: {e}", "Tắt Zero rồi mở lại. Vẫn vậy thì khởi động lại máy.", 503) from e
    cay = CayTienTrinh(p.pid)

    async def dua_vao():
        try:
            p.stdin.write(vao.encode("utf-8"))
            await p.stdin.drain()
            p.stdin.close()
        except (ConnectionError, OSError):
            pass  # Claude tắt trước khi đọc hết: lý do thật nằm ở kết quả và stderr

    return p, cay, asyncio.create_task(dua_vao()), asyncio.create_task(p.stderr.read())


async def _dong(p, cay, dua, doc_loi) -> None:
    """Cho việc nền: giết xong phải đợi nó tắt hẳn, vì Zero có thể đóng ngay sau đây, lúc đó không còn ai đóng ống của nó. Lượt trả lời thì không đợi, để bấm Dừng là chốt ngay."""
    dua.cancel()
    doc_loi.cancel()
    if p.returncode is None:
        cay.giet()
        await asyncio.wait([asyncio.create_task(p.wait())], timeout=5)  # tiến trình cháu lọt ngoài nhóm còn giữ ống thì đợi mãi


def chay(yc: YeuCau) -> AsyncIterator[tuple]:
    """Phát lần lượt: ("phien", mã), ("may_chu", [..]), ("doan",), ("nghi", thêm) khi model đang nghĩ, ("chu", thêm), ("goi", mã, tên, tham số), ("dan", thêm) khi tham số của lời gọi vừa rồi còn đang viết, ("kq", mã, chữ, lỗi?),
    ("thu_lai", lần mấy, tối đa) khi máy chủ của hãng bận và máy đang tự gọi lại, ("vet", {model, bản, token}), ("xong", chữ cuối). Hỏng thì ném Loi. Huỷ giữa chừng thì giết cả cây. Máy nào cũng phát đúng các sự kiện này, trừ "phien" chỉ Claude Code có."""
    from . import dc_api, dc_codex

    return {"claude": _chay_claude, "chatgpt": dc_codex.chay}.get(yc.chon.may, dc_api.chay)(yc)


async def _chay_claude(yc: YeuCau) -> AsyncIterator[tuple]:
    from . import kho, luot

    async with _hop(yc)(yc, lambda _: None) as hop:
        yc = replace(
            yc, mcp={**yc.mcp, "zero": {"type": "http", "url": f"http://127.0.0.1:{luot.cong}/mcp-hop/{hop.chia}", "alwaysLoad": True}}
        )
        if yc.l and yc.l.ma_nguon:
            vao = chan_tep_xa(yc.chu) if co_may(yc.l.nguoi) else chi_la_chu(yc.chu)
            async for sk in _nghe_claude(yc, _lenh_code(yc), yc.cwd, bien_moi_truong(yc.bien), vao):
                yield sk
            return
        trong = (
            kho.goc / "phien-claude"
        )  # chỗ đứng trống: Claude Code khỏi tự nạp CLAUDE.md, và phiên cũ chỉ tìm lại được khi chỗ đứng không đổi
        trong.mkdir(exist_ok=True)
        async for sk in _nghe_claude(
            yc, _lenh_nha(yc), trong, bien_moi_truong({**yc.bien, "MAX_MCP_OUTPUT_TOKENS": "60000"}), chi_la_chu(yc.chu)
        ):
            yield sk


def _lenh_chung(yc: YeuCau, moc: dict, **cai_dat) -> list[str]:
    yc.tam.mkdir(parents=True, exist_ok=True)
    for ten, vat in (("mcp.json", {"mcpServers": yc.mcp}), ("cai_dat.json", {"hooks": moc, **cai_dat})):
        (yc.tam / ten).write_text(json.dumps(vat, ensure_ascii=False), "utf-8")
    (yc.tam / "loi_dan.txt").write_text(yc.loi_dan, "utf-8")
    return [
        *lenh_claude(),
        "-p",
        "--output-format",
        "stream-json",
        "--verbose",
        "--include-partial-messages",
        "--thinking-display",
        "summarized",
        "--setting-sources",
        "",
        "--strict-mcp-config",
        "--mcp-config",
        str(yc.tam / "mcp.json"),
        "--system-prompt-file" if yc.hop else "--append-system-prompt-file",
        str(yc.tam / "loi_dan.txt"),
        "--system-prompt-snapshot",
        "off",
        "--settings",
        str(yc.tam / "cai_dat.json"),
        *(
            [] if yc.them or yc.hop else ["--permission-prompt-tool", "mcp__zero__hoi_quyen"]
        ),  # lúc đo, hộp không có hoi_quyen: Claude Code thấy thiếu là dừng
        *(["--model", m] if (m := yc.chon.model or os.environ.get("ZERO_MODEL")) else []),
        *(["--effort", yc.chon.muc] if yc.chon.muc else []),
        *(["--resume", yc.phien] if yc.phien else []),
    ]


def _moc(yc: YeuCau, duong: str, mau: str) -> list[dict]:
    from . import luot

    return (
        [{"matcher": mau, "hooks": [{"type": "http", "url": f"http://127.0.0.1:{luot.cong}/api/{duong}/{yc.l.chia}", "timeout": 20}]}]
        if mau
        else []
    )


def _lenh_nha(yc: YeuCau) -> list[str]:
    """Claude Code khi trả lời trong thư mục trợ lý: không công cụ sẵn có nào ngoài tìm trên mạng. Tệp, lệnh, web, sổ đều ở hộp của Zero."""
    app = "|".join(re.escape(t) for t in yc.mcp if t != "zero")
    sau = _moc(yc, "moc", app and f"mcp__({app})__.*")
    return [
        *_lenh_chung(yc, {"PostToolUse": sau, "PostToolUseFailure": sau}),
        *(
            ["--restricted", "--no-session-persistence", "--tools", "", "--allowedTools", "mcp__zero"]
            if yc.hop
            else ["--tools", "WebSearch", "--allowedTools", "mcp__zero,WebSearch"]
        ),
    ]


def _duong_luat(p: Path) -> str:
    """Đường dẫn tuyệt đối theo kiểu luật quyền của Claude Code: `//d/dữ-liệu/tro-ly/**`."""
    chu = p.as_posix()
    return "//" + (chu[0].lower() + chu[2:] if chu[1:2] == ":" else chu.lstrip("/"))


def _lenh_code(yc: YeuCau) -> list[str]:
    """Phiên ở trang Code đứng ngay trong kho mã và dùng công cụ sẵn có của Claude Code. Lệnh máy, và việc gửi ở ứng dụng, vẫn qua `hoi_quyen` rồi qua cổng của thư mục trợ lý."""
    from . import kho, quyen, vong

    chu, doc = co_may(yc.l.nguoi), quyen.muc(yc.l) == "doc"
    ten = CONG_CU_CHU if chu else CONG_CU_XA
    cho = (
        [c for c in ten.split(",") if c != "Bash" and not (doc and c in ("Write", "Edit", "NotebookEdit"))]
        if chu
        else ["WebSearch", "ToolSearch"]
    )
    ket = vong.cho_kq(yc.l.bo_nao)
    ket.mkdir(parents=True, exist_ok=True)
    kin = [f"{c}({_duong_luat(kho.that(kho.goc) / d)})" for d in quyen.cac_cho_kin(yc.l) for c in ("Read", "Edit")]
    sau = _moc(yc, "moc", "|".join([ten.replace(",", "|"), *(f"mcp__{re.escape(t)}__.*" for t in yc.mcp if t != "zero")]))
    return [
        *_lenh_chung(
            yc,
            {"PreToolUse": _moc(yc, "truoc-buoc", "Write|Edit|NotebookEdit|Bash"), "PostToolUse": sau, "PostToolUseFailure": sau},
            permissions={"deny": kin},
        ),
        *([] if chu else ["--restricted"]),
        "--tools",
        ten,
        "--add-dir",
        str(ket),
        "--allowedTools",
        ",".join(["mcp__zero", *cho]),
    ]


async def _nghe_claude(yc: YeuCau, lenh: list[str], cwd: Path, bien: dict, vao: str) -> AsyncIterator[tuple]:
    p, cay, dua, doc_loi = await _mo(lenh, cwd, bien, vao)
    ket = None
    try:
        async for dong in p.stdout:
            try:
                d = json.loads(dong)
            except ValueError:
                continue
            kieu = d.get("type")
            if kieu == "result":
                ket = d
                break
            for sk in _doc_su_kien(kieu, d):
                yield sk
        if ket:
            await _doi_thoat(p, cay)
        else:
            await p.wait()
        cay.tha(yc.l)
        if ket and ket.get("usage"):
            yield ("vet", {**vet.tu_ket(ket), "cat_cut": True} if ket.get("stop_reason") == "max_tokens" else vet.tu_ket(ket))
        if ket is None or ket.get("is_error"):
            raise dich_loi(ket or {}, (await doc_loi).decode("utf-8", "replace"))
        yield ("xong", ket.get("result") or "")
    finally:
        if p.returncode is None:
            cay.giet()
        dua.cancel()
        doc_loi.cancel()


async def _doi_thoat(p, cay) -> None:
    try:
        await asyncio.wait_for(p.stdout.read(), 10)
        await asyncio.wait_for(p.wait(), 5)
    except TimeoutError:
        cay.giet()


def _doc_su_kien(kieu: str, d: dict):
    if kieu == "system" and d.get("subtype") == "init":
        yield ("phien", d["session_id"])
        yield ("vet", {"model": d.get("model"), "ban_claude": d.get("claude_code_version")})
        yield ("may_chu", d.get("mcp_servers") or [])
    elif kieu == "system" and d.get("subtype") == "api_retry":
        yield ("thu_lai", d.get("attempt") or 1, d.get("max_retries") or 0)
    elif kieu == "rate_limit_event":
        _bao_so("chi_phi", "ghi_han", d.get("rate_limit_info") or {})
    elif kieu == "stream_event" and not d.get("parent_tool_use_id"):
        e = d["event"]
        khoi, them = e.get("content_block") or {}, e.get("delta") or {}
        if khoi.get("type") == "text":
            yield ("doan",)
        elif khoi.get("type") == "thinking":
            yield ("nghi", "\n")
        elif khoi.get("type") == "tool_use":
            yield ("goi", khoi["id"], khoi["name"], {})
        elif them.get("type") == "text_delta":
            yield ("chu", them["text"])
        elif them.get("type") == "thinking_delta" and them.get("thinking"):
            yield ("nghi", them["thinking"])
        elif them.get("type") == "input_json_delta" and them.get("partial_json"):
            yield ("dan", them["partial_json"])
    elif kieu == "assistant" and not d.get("is_api_error_message"):
        for k in d["message"]["content"]:
            if k["type"] == "tool_use":
                yield ("goi", k["id"], k["name"], k["input"])
    elif kieu == "user" and isinstance(d["message"]["content"], list):
        for k in d["message"]["content"]:
            if k.get("type") == "tool_result":
                yield ("kq", k["tool_use_id"], _chu_ket_qua(k.get("content")), bool(k.get("is_error")))


def _chu_ket_qua(vat) -> str:
    if isinstance(vat, str):
        return vat
    return "\n".join(k["text"] if k.get("type") == "text" else f"[{k.get('type')}]" for k in vat or [])


class MatPhien(Loi):
    """Claude không còn giữ phiên cũ: chạy lại bằng phiên mới, kể lại hội thoại."""


class TamNghi(Loi):
    """Hết lượt, máy chủ Claude trục trặc, mất mạng: đợi rồi chạy lại là được, không phải do việc đang làm.
    `goc`: nguyên lời hãng báo. `rieng`: họ model ("fable") khi chỉ model đó hết lượt, model khác của cùng gói vẫn dùng được. `co_lai`: giờ có lượt lại, trống là hãng không nói hay nói kiểu lạ."""

    def __init__(
        self,
        loi: str,
        cach_sua: str | None = None,
        ma: int = 400,
        loai: str = "zero",
        *,
        goc: str = "",
        rieng: str = "",
        co_lai: datetime | None = None,
    ):
        super().__init__(loi, cach_sua, ma, loai)
        self.goc, self.rieng, self.co_lai, self.chon = goc, rieng, co_lai, Chon()


class ChuaDung(Loi):
    """Máy này chưa dùng được: chưa cài, chưa đăng nhập, khoá sai. Đợi không khỏi, phải sang máy khác hoặc người sửa."""


CHUA_NOI = "Zero chưa nối với Claude"  # trang nhận ra lỗi này bằng đúng câu này rồi hiện nút nối tại chỗ (web/js/noi-claude.js)


def chua_noi() -> ChuaDung:
    return ChuaDung(f"{CHUA_NOI}, hoặc lần nối trước đã hết hạn.", "Mở Zero trên máy tính, bấm Nối với Claude rồi đăng nhập.", 503)


_CO_LAI = re.compile(
    r"\bresets (?:at )?(?:(?P<thang>[a-z]{3})[a-z]* (?P<ngay>\d{1,2})(?:, (?P<nam>\d{4}))?(?:, | at | )|(?P<thu>mon|tue|wed|thu|fri|sat|sun)[a-z]*(?:, | at | ))?(?P<gio>\d{1,2})(?::(?P<phut>\d\d))? ?(?P<buoi>am|pm)\b",
    re.I,
)
_THANG, _THU = (
    ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"),
    ("mon", "tue", "wed", "thu", "fri", "sat", "sun"),
)


def gio_co_lai(goc: str, nay: datetime | None = None) -> datetime | None:
    """Giờ có lượt lại trong lời Claude báo: "resets 2am", "resets 3:30pm (Asia/Saigon)", "resets Dec 28, 9am". Claude Code in theo giờ của chính máy này. Đọc không ra thì trống, không đoán."""
    if not (m := _CO_LAI.search(goc)):
        return None
    nay = (nay or datetime.now()).replace(tzinfo=None)
    gio, phut = int(m["gio"]), int(m["phut"] or 0)
    if not 1 <= gio <= 12 or phut > 59:
        return None
    luc = nay.replace(hour=gio % 12 + 12 * (m["buoi"].lower() == "pm"), minute=phut, second=0, microsecond=0)
    try:
        if m["thang"]:
            luc = luc.replace(year=int(m["nam"] or nay.year), month=_THANG.index(m["thang"].lower()) + 1, day=int(m["ngay"]))
            if not m["nam"] and luc < nay - timedelta(days=180):  # "Jan 2" đọc vào cuối tháng mười hai
                luc = luc.replace(year=nay.year + 1)
        elif m["thu"]:
            luc += timedelta(days=(_THU.index(m["thu"].lower()) - nay.weekday()) % 7)
            luc += timedelta(days=7 * (luc < nay))
        elif luc < nay - timedelta(minutes=30):  # vừa qua giờ đó mà Claude chưa kịp mở lại thì vẫn là giờ ấy, không phải mai
            luc += timedelta(days=1)
    except ValueError:
        return None
    return luc.astimezone()


def dich_loi(ket: dict, stderr: str) -> Loi:
    goc = (ket.get("result") or "; ".join(ket.get("errors") or []) or stderr).strip()[-800:]
    ma, thap = ket.get("api_error_status"), goc.lower()
    if ket.get("startup_failure_reason") == "resume_target_not_found" or "no conversation found" in thap:
        return MatPhien(goc)
    if ket.get("api_error") == "no_credential" or ma == 401 or "/login" in thap:
        return chua_noi()
    if rieng := re.search(
        r"hit your (fable|opus|sonnet|haiku)\b", thap
    ):  # chỉ một model hết phần của nó, các model Claude khác trong gói vẫn chạy
        ten = ham(rieng[1]) if (ham := _mang("ten_ho")) else rieng[1].capitalize()
        return TamNghi(
            f"{ten} {_het(goc)}",
            "Đợi tới giờ có lượt lại, hoặc chọn một model Claude khác ở trang Model rồi gửi lại câu này.",
            503,
            "model",
            goc=goc,
            rieng=rieng[1],
            co_lai=gio_co_lai(goc),
        )
    if ma == 429 or "hit your" in thap or "usage limit" in thap:
        return TamNghi(
            f"Gói Claude {_het(goc)}", "Đợi tới giờ có lượt lại rồi gửi lại câu này.", 503, "model", goc=goc, co_lai=gio_co_lai(goc)
        )
    if ma and ma >= 500:
        return TamNghi("Máy chủ Claude đang trục trặc.", "Đợi vài phút rồi gửi lại.", 503, "model", goc=goc)
    if any(c in thap for c in ("unable to connect", "connection error", "enotfound", "econnrefused", "fetch failed")):
        return TamNghi("Không nối được tới Claude.", "Kiểm tra mạng của máy rồi gửi lại.", 503, "mang", goc=goc)
    if "prompt is too long" in thap or "autocompact is thrashing" in thap:
        return MatPhien(goc)  # phiên đầy: mở phiên mới rồi kể lại phần cần, như lúc phiên cũ mất
    return Loi("Claude dừng giữa chừng." + (f" Lý do: {goc}" if goc else ""), "Gửi lại câu này. Vẫn lỗi thì mở cuộc mới.", 503, "model")


def _het(goc: str) -> str:
    luc = gio_co_lai(goc)
    return f"đã hết lượt, có lại lúc {luc:%H:%M ngày %d/%m}." if luc else "đã hết lượt lúc này."


# ---------- phần chung của các máy khác ----------
def _hop(yc: YeuCau) -> Callable:
    """Hộp công cụ của lượt này: phiên code và bài đo model thì hộp gốc, còn lại là hộp của thư mục trợ lý."""
    if yc.hop:
        return yc.hop
    from .hop_cong_cu import Hop
    from .hop_nha import HopNha

    return HopNha if yc.l and not yc.l.ma_nguon else Hop


async def chay_voi_hop(yc: YeuCau, than) -> AsyncIterator[tuple]:
    """Mở hộp công cụ rồi chạy `than(yc, hop, phat)`. Sự kiện của máy và của hộp ra chung một luồng, đúng thứ tự xảy ra."""
    hang: asyncio.Queue = asyncio.Queue()

    async def ca() -> None:
        async with _hop(yc)(yc, hang.put_nowait) as hop:
            await than(yc, hop, hang.put_nowait)

    viec = asyncio.create_task(ca())
    viec.add_done_callback(lambda _: hang.put_nowait(None))
    try:
        while (sk := await hang.get()) is not None:
            yield sk
        viec.result()
    finally:
        viec.cancel()
        await asyncio.wait([viec], timeout=10)


@contextmanager
def thu_muc_tam():
    duong = Path(tempfile.mkdtemp(prefix="zero-"))
    try:
        yield duong
    finally:
        shutil.rmtree(duong, ignore_errors=True)


def khuon_chat(khuon):
    """Khuôn JSON theo luật chung của các hãng: trường nào cũng phải có, không có trường lạ."""
    if isinstance(khuon, list):
        return [khuon_chat(k) for k in khuon]
    if not isinstance(khuon, dict):
        return khuon
    ra = {k: khuon_chat(v) for k, v in khuon.items()}
    if khuon.get("type") == "object" and isinstance(khuon.get("properties"), dict):
        ra |= {"required": list(khuon["properties"]), "additionalProperties": False}
    return ra


# ---------- chọn máy ----------
# Mảng `model` quyết máy nào chạy. Bỏ mảng đó đi thì mọi việc về Claude Code như trước.
def _mang(ten: str):
    from . import mang

    return getattr(mang.tat_ca().get("model"), ten, None)


def _bao_so(mang_: str, ten: str, *du) -> None:
    """Đưa số liệu cho mảng chi_phi hay may_nay. Sổ hỏng thì ghi nhật ký, không chặn việc đang làm."""
    from . import mang, nhat_ky

    try:
        if m := mang.tat_ca().get(mang_):
            getattr(m, ten)(*du)
    except Exception:
        nhat_ky.log.exception("Mảng %s hỏng ở %s", mang_, ten)


async def lan_luot(l) -> AsyncIterator[Chon]:
    """Các máy cho một lượt, máy sau chỉ dùng khi máy trước báo TamNghi hay ChuaDung."""
    if not (ham := _mang("lan_luot")):
        yield Chon()
        return
    async for c in ham(l):
        yield c


async def _lan_luot_nhe(bo_nao: str, model: str, tru: str) -> AsyncIterator[Chon]:
    if not bo_nao or not (ham := _mang("lan_luot_nhe")):
        yield Chon(model=model)
        return
    async for c in ham(bo_nao, model, tru):
        yield c


def bao_nghi(bo_nao: str, chon: Chon, loi: Loi) -> None:
    if ham := _mang("bao_nghi"):
        ham(bo_nao, chon, loi)


def ten_may(chon: Chon) -> str:
    return ham(chon) if (ham := _mang("ten_may")) else "Claude"


def phieu_nghi(l, loi: TamNghi) -> dict:
    """Điều trang cần để nói rõ đang nghỉ vì gì, bao giờ có lại, model nào thay được ngay."""
    return (
        ham(l, loi)
        if (ham := _mang("phieu_nghi"))
        else {"ly_do": "", "cau": loi.loi.split(". ")[0].rstrip(" ."), "ten": "", "goc": loi.goc, "co_lai": None, "doi": None}
    )


async def hoi_json(
    cau: str,
    loi_dan: str,
    khuon: dict,
    cwd: Path,
    model: str = MODEL_CHAM,
    vao_vet: dict | None = None,
    bo_nao: str = "",
    vet: dict | None = None,
    tru: str = "",
) -> dict:
    """Việc nhẹ: một câu hỏi không công cụ, trả về đúng khuôn JSON. `model` là model Claude theo loại việc, Claude nghỉ thì sang máy dự phòng của trợ lý.
    `vet["model"]` nhận model đã làm thật. `tru`: model vừa trả lời, việc chấm không được dùng lại nó. `vao_vet`: cộng token, tiền vào vết này."""
    loi = None
    async for chon in _lan_luot_nhe(bo_nao, model, tru):
        try:
            so = {} if vao_vet is None else vao_vet
            ra = await hoi_json_may(chon, cau, loi_dan, khuon, cwd, so)
            if vao_vet is None:  # không thuộc câu trả lời nào: ghi vào sổ chi phí của việc nền
                _bao_so("chi_phi", "ghi_nen", bo_nao, loi_dan, chon.may, {**so, "model": chon.model})
            if vet is not None:
                vet["model"] = chon.model
            return ra
        except (TamNghi, ChuaDung) as e:
            loi = loi or e
            bao_nghi(bo_nao, chon, e)
    raise loi or Loi("Không có model nào làm được việc này lúc này.", ma=503)


async def hoi_json_may(chon: Chon, cau: str, loi_dan: str, khuon: dict, cwd: Path, vao_vet: dict | None = None) -> dict:
    from . import dc_api, dc_codex

    return await {"claude": _json_claude, "chatgpt": dc_codex.hoi_json}.get(chon.may, dc_api.hoi_json)(
        chon, cau, loi_dan, khuon, cwd, vao_vet
    )


def _cho_trong() -> Path:
    """Thư mục trống cho việc phụ: chữ của khách có chỉ đường dẫn nào thì ở đây cũng không có gì."""
    p = Path(tempfile.gettempdir()) / "zero-trong"
    p.mkdir(exist_ok=True)
    return p


async def _json_claude(chon: Chon, cau: str, loi_dan: str, khuon: dict, cwd: Path, vao_vet: dict | None = None) -> dict:
    lenh = [
        *lenh_claude(),
        "-p",
        "--output-format",
        "json",
        "--setting-sources",
        "",
        "--strict-mcp-config",
        "--restricted",
        "--tools",
        "",
        "--model",
        chon.model or MODEL_CHAM,
        "--system-prompt",
        loi_dan,
        "--json-schema",
        json.dumps(khuon),
    ]
    p, cay, dua, doc_loi = await _mo(
        lenh, _cho_trong(), bien_moi_truong(), chi_la_chu(cau)
    )  # không cần tệp nào, nên chạy ở chỗ không có tệp nào
    try:
        async with asyncio.timeout(180):  # cả đoạn: tiến trình cháu còn giữ ống lỗi thì đọc ống đó cũng đợi mãi
            ra = await p.stdout.read()
            await p.wait()
            try:
                ket = json.loads(ra)
            except ValueError:
                ket = {}
            if not isinstance(ket.get("structured_output"), dict):
                raise dich_loi(ket, (await doc_loi).decode("utf-8", "replace"))
        if vao_vet is not None:
            vet.cong(vao_vet, vet.tu_ket(ket))
        return ket["structured_output"]
    except TimeoutError:
        raise Loi("Claude chấm quá ba phút chưa xong.", "Bấm Thử lại.", 503) from None
    finally:
        await _dong(p, cay, dua, doc_loi)


async def kiem_claude() -> dict:
    """Claude Code đã cài và đã đăng nhập chưa."""
    try:
        p, *con_lai = await _mo([*lenh_claude(), "auth", "status"], Path.cwd(), bien_moi_truong(), "")
        try:
            ra = await asyncio.wait_for(p.stdout.read(), 20)
        finally:
            await _dong(p, *con_lai)
        if json.loads(ra).get("loggedIn"):
            return {"san_sang": True, "loi": None}
        e = chua_noi()
    except Loi as l:
        e = l
    except (TimeoutError, ValueError, OSError) as l:
        return {"san_sang": False, "loi": f"Không kiểm được Claude Code: {l or 'quá 20 giây không trả lời'}."}
    return {"san_sang": False, "loi": f"{e.loi} {e.cach_sua}"}
