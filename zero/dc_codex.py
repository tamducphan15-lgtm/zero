"""ChatGPT qua Codex CLI đã cài và đã đăng nhập bằng gói ChatGPT. Codex chỉ được dùng model và tìm trên mạng: mọi công cụ khác của nó bị tắt, thay bằng `hop_cong_cu`.

Riêng `apply_patch` không có cờ tắt, chỉ bị chặn bởi `-s read-only`. Codex lên bản mới thì chạy `dung/soi_codex.py`, nó gọi thử thật."""

import asyncio
import json
import os
import shutil
import subprocess
import time
from collections.abc import AsyncIterator
from pathlib import Path

from . import dong_co, hop_cong_cu, may as he_may, vet
from .loi import Loi

_TAT = (
    "shell_tool",
    "unified_exec",
    "apps",
    "plugins",
    "remote_plugin",
    "view_image",
    "goals",
    "image_generation",
    "tool_suggest",
    "skill_mcp_dependency_install",
    "computer_use",
    "browser_use",
    "browser_use_external",
    "in_app_browser",
    "hooks",
    "memories",
    "model_catalog_lookup",
    "defer_async_user_messaging",
)
CHO_CLI, CHO_JSON, NHO_TINH_TRANG, NHO_MODEL = 20, 180, 60, 3600
DAN = """
## Công cụ ở máy này
Mọi công cụ nói ở trên gọi trong `exec`, tên có thêm `mcp__zero__` ở đầu, ví dụ `await tools.{vi_du}`. Tìm trên mạng bằng `web__run`. Không dùng công cụ nào khác, không hỏi người dùng bằng công cụ. Nơi chạy có ghi "read-only" là nói riêng công cụ sẵn của Codex, các công cụ dưới đây vẫn đọc và ghi bình thường trong thư mục làm việc.
Tên và tham số (dấu ? là không bắt buộc):
{ds}
"""
_nho: dict[str, tuple[float, object]] = {}


def _lenh() -> list[str]:
    if os.environ.get("ZERO_CODEX"):
        return json.loads(os.environ["ZERO_CODEX"])
    duong = shutil.which("codex")
    if not duong:
        raise dong_co.ChuaDung(
            "Máy này chưa cài Codex nên chưa dùng được ChatGPT.",
            f"Mở {he_may.CUA_LENH}, chạy: npm install -g @openai/codex, rồi gõ codex login.",
            503,
        )
    js = Path(duong).parent / "node_modules/@openai/codex/bin/codex.js"
    return ["node", str(js)] if js.is_file() else [duong]  # tệp .cmd làm hỏng dấu nháy trong tham số


async def _hoi_cli(*doi: str) -> tuple[int, str]:
    p = await asyncio.create_subprocess_exec(
        *_lenh(),
        *doi,
        env=dong_co.bien_moi_truong(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        creationflags=he_may.AN,
        **he_may.NHOM,
    )
    try:
        ra, _ = await asyncio.wait_for(p.communicate(), CHO_CLI)
    except TimeoutError:
        p.kill()
        raise dong_co.ChuaDung("Codex không trả lời.", f"Mở {he_may.CUA_LENH}, gõ codex xem có chạy không.", 503) from None
    return p.returncode, ra.decode("utf-8", "replace")


async def _nho_lai(khoa: str, han: float, ham):
    luc, gia = _nho.get(khoa, (0, None))
    if not luc or time.monotonic() - luc > han:
        gia = await ham()
        _nho[khoa] = (time.monotonic(), gia)
    return gia


async def tinh_trang() -> str:
    """Trống là dùng được, không thì lý do."""

    async def hoi():
        try:
            ma, _ = await _hoi_cli("login", "status")
        except dong_co.ChuaDung as e:
            return f"{e.loi} {e.cach_sua}"
        return f"Codex trên máy này chưa đăng nhập ChatGPT. Mở {he_may.CUA_LENH}, gõ codex login." if ma else ""

    return await _nho_lai("vao", NHO_TINH_TRANG, hoi)


async def cac_model() -> list[dict]:
    """[{ma, ten}] các model gói ChatGPT này đang cho dùng, model mặc định đứng đầu."""

    async def hoi():
        _, ra = await _hoi_cli("debug", "models")
        try:
            ds = json.loads(ra[ra.index("{") :])["models"]
        except (ValueError, KeyError):
            raise dong_co.ChuaDung("Codex không đưa ra danh sách model.", f"Mở {he_may.CUA_LENH}, gõ codex để xem.", 503) from None
        return [
            {"ma": m["slug"], "ten": m.get("display_name") or m["slug"]}
            for m in sorted(ds, key=lambda m: m.get("priority", 99))
            if m.get("visibility") == "list"
        ]

    return await _nho_lai("model", NHO_MODEL, hoi)


def _co(tam: Path, model: str, muc: str, loi_dan: str, mang: str) -> list[str]:
    tam.mkdir(parents=True, exist_ok=True)
    (tam / "loi_dan_codex.txt").write_text(loi_dan, "utf-8")
    dat = {
        "model_instructions_file": (tam / "loi_dan_codex.txt").as_posix(),
        "project_doc_max_bytes": 0,
        "web_search": mang,
        "approval_policy": "never",
        "skills.include_instructions": False,
        "include_environment_context": False,
        **({"model_reasoning_effort": muc} if muc else {}),
    }
    return [
        *_lenh(),
        "exec",
        "--json",
        "--ephemeral",
        "--ignore-user-config",
        "--ignore-rules",
        "--skip-git-repo-check",
        "--no-subagents",
        "-s",
        "read-only",
        "-C",
        str(tam),
        "-m",
        model,
        *(x for f in _TAT for x in ("--disable", f)),
        *(x for k, v in dat.items() for x in ("-c", f"{k}={json.dumps(v, ensure_ascii=False)}")),
    ]


async def chay(yc: "dong_co.YeuCau") -> AsyncIterator[tuple]:
    async for sk in dong_co.chay_voi_hop(yc, _than):
        yield sk


async def _than(yc: "dong_co.YeuCau", hop: "hop_cong_cu.Hop", phat) -> None:
    from . import luot

    model = yc.chon.model or (await cac_model())[0]["ma"]
    phat(("vet", {"model": model}))
    vi_du = (
        'mcp__zero__read_file({path: "so.xlsx"})'
        if "read_file" in hop.cong_cu
        else hop_cong_cu.ten_ngoai(next(iter(hop.cong_cu), "read_file")) + "({...})"
    )
    loi_dan = yc.loi_dan + DAN.format(
        vi_du=vi_du, ds="\n".join(f"- {hop_cong_cu.ten_ngoai(ten)}({_chu_ky(t.inputSchema)})" for ten, t in hop.cong_cu.items())
    )
    dat = {
        "url": f"http://127.0.0.1:{luot.cong}/mcp-hop/{hop.chia}",
        "default_tools_approval_mode": "approve",
        "startup_timeout_sec": 60,
        "tool_timeout_sec": 3600,
    }
    co = [x for k, v in dat.items() for x in ("-c", f"mcp_servers.zero.{k}={json.dumps(v)}")]
    mang = (
        "disabled" if yc.hop else "live" if yc.l and yc.l.ma_nguon else "cached"
    )  # "live" thì ChatGPT tự mở được địa chỉ nó ghép ra, không qua thẻ của `fetch_url`
    ra = await _nghe([*_co(yc.tam / "codex", model, yc.chon.muc, loi_dan, mang), *co, "-"], yc.tam / "codex", yc.chu, phat)
    phat(("xong", ra))


async def _nghe(lenh: list[str], tam: Path, vao: str, phat) -> str:
    """Chạy `codex exec`, phát chữ và bước tìm mạng, trả về đoạn chữ cuối."""
    p, cay, dua, doc_loi = await dong_co._mo(lenh, tam, dong_co.bien_moi_truong(), vao)
    cuoi, loi, xong = "", "", False
    try:
        async for dong in p.stdout:
            try:
                d = json.loads(dong)
            except ValueError:
                continue
            kieu, m = d.get("type"), d.get("item") or {}
            if kieu == "item.completed" and m.get("type") == "agent_message" and m.get("text"):
                cuoi = m["text"]
                if m.get("phase") != "commentary":  # lời kể việc đang làm: trang đã hiện các bước
                    phat(("doan",))
                    phat(("chu", cuoi))
            elif m.get("type") == "web_search" and kieu == "item.completed":
                phat(("goi", m["id"], "WebSearch", {"query": m.get("query") or (m.get("action") or {}).get("url") or ""}))
                phat(
                    (
                        "kq",
                        m["id"],
                        "\n\n".join(f"{r.get('title')}\n{r.get('url')}\n{r.get('snippet') or ''}" for r in m.get("results") or [])
                        or "(không có kết quả)",
                        False,
                    )
                )
            elif kieu == "turn.completed":
                xong, u = True, d.get("usage") or {}
                phat(
                    (
                        "vet",
                        {
                            "token_vao": u.get("input_tokens") or 0,
                            "token_dem": u.get("cached_input_tokens") or 0,
                            "token_ra": u.get("output_tokens") or 0,
                        },
                    )
                )
            elif kieu in ("error", "turn.failed"):
                loi = d.get("message") or (d.get("error") or {}).get("message") or loi
        await p.wait()
        if not xong:
            raise dich_loi(loi or (await doc_loi).decode("utf-8", "replace"))
        return cuoi
    finally:
        if p.returncode is None:
            cay.giet()
        dua.cancel()
        doc_loi.cancel()


def dich_loi(goc: str) -> Loi:
    goc = goc.strip()[-800:]
    thap = goc.lower()
    if any(c in thap for c in ("not logged in", "codex login", "401", "log out and sign in", "refresh token")):
        _nho.pop("vao", None)
        return dong_co.ChuaDung(
            "Codex trên máy này chưa đăng nhập ChatGPT, hoặc đăng nhập đã hết hạn.", f"Mở {he_may.CUA_LENH}, gõ codex login.", 503
        )
    if any(c in thap for c in ("usage limit", "rate limit", "out of credits", "429", "quota")):
        return dong_co.TamNghi(
            f"Gói ChatGPT đã hết lượt lúc này. ChatGPT báo: {goc}", "Đợi tới giờ có lượt lại rồi gửi lại câu này.", 503, "model"
        )
    if any(c in thap for c in ("stream disconnected", "error sending request", "connection", "timed out", "dns")):
        return dong_co.TamNghi(f"Không nối được tới ChatGPT. Codex báo: {goc}", "Kiểm tra mạng của máy rồi gửi lại.", 503, "mang")
    if any(c in thap for c in ("500", "502", "503", "high demand", "overloaded", "at capacity")):
        return dong_co.TamNghi(f"Máy chủ ChatGPT đang trục trặc. Codex báo: {goc}", "Đợi vài phút rồi gửi lại.", 503, "model")
    return Loi(
        "ChatGPT dừng giữa chừng." + (f" Lý do: {goc}" if goc else ""),
        "Gửi lại câu này. Nếu vẫn lỗi, chọn model khác ở trang Model.",
        503,
        "model",
    )


def _chu_ky(khuon: dict) -> str:
    bat_buoc = khuon.get("required") or []
    return ", ".join(k if k in bat_buoc else k + "?" for k in khuon.get("properties") or {})


async def hoi_json(chon: "dong_co.Chon", cau: str, loi_dan: str, khuon: dict, cwd: Path, vao_vet: dict | None = None) -> dict:
    with dong_co.thu_muc_tam() as tam:
        (tam / "khuon.json").write_text(json.dumps(dong_co.khuon_chat(khuon)), "utf-8")
        lenh = [
            *_co(tam, chon.model or (await cac_model())[0]["ma"], chon.muc, loi_dan, "disabled"),
            "--output-schema",
            str(tam / "khuon.json"),
            "-",
        ]
        try:
            return json.loads(
                await asyncio.wait_for(
                    _nghe(lenh, tam, cau, lambda sk: vet.cong(vao_vet, sk[1]) if vao_vet is not None and sk[0] == "vet" else None), CHO_JSON
                )
            )
        except TimeoutError:
            raise Loi("ChatGPT chấm quá ba phút chưa xong.", "Bấm Thử lại.", 503) from None
        except ValueError:
            raise Loi("ChatGPT không trả về đúng khuôn.", "Bấm Thử lại.", 503) from None
