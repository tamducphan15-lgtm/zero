"""Claude API và OpenRouter: Zero tự hỏi model qua HTTP, chạy công cụ trong `hop_cong_cu` rồi hỏi tiếp tới khi model trả lời xong."""

import asyncio
import json
import os
from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import mcp.types as mt

from . import dong_co, goi_web, khoa, vet
from .loi import Loi

VONG, CHO_JSON, RA_NHIEU_NHAT = 200, 180, 64_000
CLAUDE = "https://api.anthropic.com"
OPENROUTER = "https://openrouter.ai/api/v1"
TEN = {"claude_api": "Claude API", "openrouter": "OpenRouter"}


async def chay(yc: "dong_co.YeuCau") -> AsyncIterator[tuple]:
    async for sk in dong_co.chay_voi_hop(yc, _than):
        yield sk


async def _than(yc: "dong_co.YeuCau", hop, phat) -> None:
    hoi = _LOAI[yc.chon.may](yc.chon, yc.loi_dan, yc.chu, hop.cong_cu)
    hoi.tim_mang = not yc.hop
    phat(("vet", {"model": yc.chon.model}))
    async with _khach() as k:
        for _ in range(VONG):
            goi = await hoi.vong(k, phat)
            if goi is None:
                break
            hoi.them(list(zip(goi, await asyncio.gather(*(_mot(hop, g) for g in goi)))))
        else:
            raise Loi(f"Model gọi công cụ quá {VONG} lần mà chưa trả lời.", "Chia nhỏ việc rồi gửi lại.", 503, "model")
    phat(("vet", hoi.token))
    phat(("xong", hoi.chu))


async def _mot(hop, g: dict) -> tuple[list, bool]:
    if not isinstance(g["tham_so"], dict):
        return [mt.TextContent(type="text", text="Tham số không phải JSON hợp lệ. Gọi lại.")], True
    return await hop.goi(g["ten"], g["tham_so"])


async def hoi_json(chon: "dong_co.Chon", cau: str, loi_dan: str, khuon: dict, cwd: Path, vao_vet: dict | None = None) -> dict:
    hoi = _LOAI[chon.may](chon, loi_dan, cau, {}, dong_co.khuon_chat(khuon))
    try:
        async with asyncio.timeout(CHO_JSON), _khach() as k:
            await hoi.vong(k, lambda _: None)
        if vao_vet is not None:
            vet.cong(vao_vet, hoi.token)
        return json.loads(hoi.chu)
    except TimeoutError:
        raise Loi(f"{TEN[chon.may]} chấm quá ba phút chưa xong.", "Bấm Thử lại.", 503) from None
    except ValueError:
        raise Loi(f"{TEN[chon.may]} không trả về đúng khuôn.", "Bấm Thử lại.", 503) from None


def goc_openrouter() -> str:
    return os.environ.get("ZERO_OPENROUTER", OPENROUTER)


def _khach() -> httpx.AsyncClient:
    return goi_web.khach(timeout=httpx.Timeout(30, read=600))


class _Hoi:
    """Một cuộc hỏi đáp. `vong` hỏi một lần: trả về các lời gọi công cụ cần chạy, None là model đã nói xong."""

    def __init__(self, chon: "dong_co.Chon", loi_dan: str, chu: str, cong_cu: dict[str, mt.Tool], khuon: dict | None = None):
        self.chon, self.loi_dan, self.khuon = chon, loi_dan, khuon
        self.tin = [{"role": "user", "content": chu}]
        self.goc = {t[:64]: t for t in cong_cu}  # hai nơi đều nhận tên dài nhất 64 chữ
        self.cong_cu = {t[:64]: c for t, c in cong_cu.items()}
        self.tim_mang = True
        self.chu, self.token = "", {"token_vao": 0, "token_dem": 0, "token_ra": 0}

    def _cong(self, vao: int, dem: int, ra: int) -> None:
        for k, v in zip(self.token, (vao, dem, ra)):
            self.token[k] += v or 0

    async def _dong(self, k: httpx.AsyncClient, url: str, dau: dict, than: dict) -> AsyncIterator[dict]:
        """Gửi và đọc luồng SSE. Nơi kia bận thì thử lại hai lần trước khi báo."""
        for lan in range(3):
            try:
                async with k.stream("POST", url, headers=dau, json=than) as t:
                    if t.status_code == 429 or t.status_code >= 500:
                        cho = float(ra) if (ra := t.headers.get("retry-after", "")).isdigit() else 2**lan
                        if lan < 2 and cho <= 10 and t.headers.get("x-should-retry") != "false":
                            await asyncio.sleep(cho)
                            continue
                    if not t.is_success:
                        raise self._loi(t.status_code, (await t.aread()).decode("utf-8", "replace"))
                    async for dong in t.aiter_lines():
                        if dong.startswith("data:") and (chu := dong[5:].strip()) != "[DONE]":
                            yield json.loads(chu)
                    return
            except httpx.HTTPError as e:
                raise dong_co.TamNghi(
                    f"Không nối được tới {TEN[self.chon.may]}: {e or type(e).__name__}.", "Kiểm tra mạng của máy rồi gửi lại.", 503, "mang"
                ) from e

    def _loi(self, ma, than) -> Loi:
        """`ma`: mã HTTP, hoặc loại lỗi báo giữa luồng."""
        ten = TEN[self.chon.may]
        try:
            goc = json.loads(than) if isinstance(than, str) else than
            goc = (goc.get("error") or goc).get("message") or str(goc)
        except (ValueError, AttributeError):
            goc = str(than)
        goc = khoa.che(goc.strip()[:600], [self.chon.khoa] if self.chon.khoa else [])
        thap = goc.lower()
        if ma == 401 or ma == "authentication_error":
            return dong_co.ChuaDung(f"{ten} không nhận khoá đang dùng.", "Mở trang Model, dán lại khoá.", 503)
        if ma in (402, "billing_error") or ma == 400 and any(c in thap for c in ("credit balance", "usage limits", "spend limit")):
            return dong_co.TamNghi(
                f"Tài khoản {ten} đã hết tiền hoặc chạm mức chi. {ten} báo: {goc}",
                "Nạp thêm, hoặc đổi sang model khác ở trang Model.",
                503,
                "model",
            )
        if ma in (429, "rate_limit_error"):
            return dong_co.TamNghi(f"{ten} đã hết lượt lúc này. {ten} báo: {goc}", "Đợi một lát rồi gửi lại.", 503, "model")
        if ma in ("overloaded_error", "api_error", "timeout_error") or isinstance(ma, int) and ma >= 500:
            return dong_co.TamNghi(f"Máy chủ {ten} đang trục trặc. {ten} báo: {goc}", "Đợi vài phút rồi gửi lại.", 503, "model")
        return Loi(f"{ten} không nhận câu này: {goc}", "Nếu lặp lại, chọn model khác ở trang Model.", 503, "model")


def _doc_tham_so(chu: str):
    try:
        return json.loads(chu or "{}")
    except ValueError:
        return chu


class _ClaudeAPI(_Hoi):
    async def vong(self, k, phat):
        than = {
            "model": self.chon.model,
            "max_tokens": RA_NHIEU_NHAT,
            "stream": True,
            "system": self.loi_dan,
            "messages": self.tin,
            "cache_control": {"type": "ephemeral"},
        }
        dau_ra = {
            **({"effort": self.chon.muc} if self.chon.muc else {}),
            **({"format": {"type": "json_schema", "schema": self.khuon}} if self.khuon else {}),
        }
        if dau_ra:
            than["output_config"] = dau_ra
        if self.cong_cu:
            than["tools"] = [
                *([{"type": "web_search_20250305", "name": "web_search"}] if self.tim_mang else []),
                *({"name": t, "description": c.description or "", "input_schema": c.inputSchema} for t, c in self.cong_cu.items()),
            ]
        khoi, tho, dung, truoc = {}, {}, None, ""
        dau = {"x-api-key": self.chon.khoa, "anthropic-version": "2026-10-21"}
        async for d in self._dong(k, os.environ.get("ZERO_CLAUDE_API", CLAUDE) + "/v1/messages", dau, than):
            kieu, i = d.get("type"), d.get("index")
            if kieu == "message_start":
                u = d["message"].get("usage") or {}
                self._cong(
                    sum(u.get(x) or 0 for x in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
                    u.get("cache_read_input_tokens"),
                    0,
                )
            elif kieu == "content_block_start":
                khoi[i], tho[i] = d["content_block"], ""
                if khoi[i]["type"] == "text" and truoc != "text":  # câu có dẫn nguồn bị cắt thành nhiều khối liền nhau, vẫn là một đoạn
                    self.chu = ""
                    phat(("doan",))
                elif khoi[i]["type"] == "web_search_tool_result":
                    kq = khoi[i].get("content")
                    hong = not isinstance(kq, list)
                    phat(
                        (
                            "kq",
                            khoi[i]["tool_use_id"],
                            f"Không tìm được: {kq}" if hong else "\n".join(f"{r.get('title')}\n{r.get('url')}" for r in kq),
                            hong,
                        )
                    )
                truoc = khoi[i]["type"]
            elif kieu == "content_block_delta":
                x, b = d["delta"], khoi[i]
                if x["type"] == "text_delta":
                    b["text"] = b.get("text", "") + x["text"]
                    self.chu += x["text"]
                    phat(("chu", x["text"]))
                elif x["type"] == "input_json_delta":
                    tho[i] += x["partial_json"]
                elif x["type"] == "citations_delta":
                    b["citations"] = [*(b.get("citations") or []), x["citation"]]
                elif x["type"] in ("thinking_delta", "signature_delta"):  # gửi lại nguyên vẹn ở vòng sau, đổi một chữ là bị từ chối
                    ten = x["type"].removesuffix("_delta")
                    b[ten] = b.get(ten, "") + x[ten]
            elif kieu == "content_block_stop" and khoi[i]["type"] in ("tool_use", "server_tool_use"):
                if tho[i]:
                    khoi[i]["input"] = _doc_tham_so(tho[i])
                if khoi[i]["type"] == "server_tool_use":
                    phat(("goi", khoi[i]["id"], "WebSearch", {"query": khoi[i]["input"].get("query", "")}))
            elif kieu == "message_delta":
                dung = d["delta"].get("stop_reason")
                self._cong(0, 0, (d.get("usage") or {}).get("output_tokens"))
            elif kieu == "error":
                raise self._loi(d["error"].get("type"), d)
        goi = [
            {"ma": b["id"], "ten": self.goc.get(b["name"], b["name"]), "tham_so": b["input"]}
            for b in khoi.values()
            if b["type"] == "tool_use"
        ]
        if dung == "refusal":
            raise Loi("Claude từ chối trả lời câu này.", "Viết lại câu hỏi cho rõ việc cần làm rồi gửi lại.", 503, "model")
        if dung in ("max_tokens", "model_context_window_exceeded"):
            raise Loi(
                "Cuộc trò chuyện hoặc câu trả lời quá dài, Claude không viết hết được.", "Bấm Cuộc mới, hoặc chia nhỏ việc.", 503, "model"
            )
        if dung is None:
            raise dong_co.TamNghi("Claude API ngắt giữa chừng.", "Gửi lại câu này.", 503, "mang")
        for b in khoi.values():  # tham số hỏng vẫn phải gửi lại ở dạng đối tượng
            if b["type"] == "tool_use" and not isinstance(b["input"], dict):
                b["input"] = {}
        self.tin.append({"role": "assistant", "content": list(khoi.values())})
        return goi if dung == "tool_use" else [] if dung == "pause_turn" else None

    def them(self, kq: list) -> None:
        if kq:  # pause_turn: chỉ gửi lại nguyên hội thoại để Claude làm tiếp
            self.tin.append(
                {
                    "role": "user",
                    "content": [
                        {"type": "tool_result", "tool_use_id": g["ma"], "is_error": loi, "content": [_khoi_claude(k) for k in khoi]}
                        for g, (khoi, loi) in kq
                    ],
                }
            )


def _khoi_claude(k) -> dict:
    if isinstance(k, mt.ImageContent):
        return {"type": "image", "source": {"type": "base64", "media_type": k.mimeType, "data": k.data}}
    if _la_pdf(k):
        return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": k.resource.blob}}
    return {"type": "text", "text": _ra_chu(k)}


def _la_pdf(k) -> bool:
    return isinstance(k, mt.EmbeddedResource) and k.resource.mimeType == "application/pdf" and hasattr(k.resource, "blob")


def _ra_chu(k) -> str:
    return getattr(k, "text", None) or getattr(getattr(k, "resource", None), "text", None) or f"[{k.type}]"


class _OpenRouter(_Hoi):
    def __init__(self, *a):
        super().__init__(*a)
        self.tin.insert(0, {"role": "system", "content": self.loi_dan})

    async def vong(self, k, phat):
        than = {"model": self.chon.model, "stream": True, "messages": self.tin, "usage": {"include": True}}
        if self.chon.muc:
            than["reasoning"] = {"effort": self.chon.muc}
        if self.khuon:
            than["response_format"] = {"type": "json_schema", "json_schema": {"name": "tra_loi", "strict": True, "schema": self.khuon}}
            than["provider"] = {"require_parameters": True}
        if self.cong_cu:
            than["tools"] = [
                *([{"type": "openrouter:web_search"}] if self.tim_mang else []),
                *(
                    {"type": "function", "function": {"name": t, "description": c.description or "", "parameters": c.inputSchema}}
                    for t, c in self.cong_cu.items()
                ),
            ]
        chu, goi, nghi, dung = "", {}, [], None
        async for d in self._dong(k, goc_openrouter() + "/chat/completions", {"authorization": f"Bearer {self.chon.khoa}"}, than):
            if d.get("error"):
                raise self._loi(d["error"].get("code"), d)
            if u := d.get("usage"):
                self._cong(u.get("prompt_tokens"), (u.get("prompt_tokens_details") or {}).get("cached_tokens"), u.get("completion_tokens"))
            for c in d.get("choices") or []:
                x, dung = c.get("delta") or {}, c.get("finish_reason") or dung
                if x.get("content"):
                    if not chu:
                        phat(("doan",))
                    chu += x["content"]
                    phat(("chu", x["content"]))
                for r in x.get("reasoning_details") or []:
                    _noi_nghi(nghi, r)
                for g in x.get("tool_calls") or []:
                    o, ham = goi.setdefault(g.get("index", len(goi)), {"ma": "", "ten": "", "tho": ""}), g.get("function") or {}
                    o["ma"], o["ten"], o["tho"] = (
                        g.get("id") or o["ma"],
                        ham.get("name") or o["ten"],
                        o["tho"] + (ham.get("arguments") or ""),
                    )
        if dung is None:
            raise dong_co.TamNghi("OpenRouter ngắt giữa chừng.", "Gửi lại câu này.", 503, "mang")
        if dung == "length":
            raise Loi("Câu trả lời quá dài, model không viết hết được.", "Chia nhỏ việc, hoặc bấm Cuộc mới.", 503, "model")
        if dung == "content_filter":
            raise Loi("Model từ chối trả lời câu này.", "Viết lại câu hỏi, hoặc chọn model khác ở trang Model.", 503, "model")
        self.chu = chu or self.chu
        if not goi:
            return None
        self.tin.append(
            {
                "role": "assistant",
                "content": chu or None,
                **({"reasoning_details": nghi} if nghi else {}),
                "tool_calls": [
                    {"id": g["ma"], "type": "function", "function": {"name": g["ten"], "arguments": g["tho"] or "{}"}} for g in goi.values()
                ],
            }
        )
        return [{"ma": g["ma"], "ten": self.goc.get(g["ten"], g["ten"]), "tham_so": _doc_tham_so(g["tho"])} for g in goi.values()]

    def them(self, kq: list) -> None:
        kem = []  # kết quả công cụ chỉ nhận chữ: ảnh và PDF đi trong một tin riêng ngay sau
        for g, (khoi, _) in kq:
            self.tin.append(
                {
                    "role": "tool",
                    "tool_call_id": g["ma"],
                    "content": "\n".join(
                        "(xem ở tin ngay dưới)" if isinstance(k, mt.ImageContent) or _la_pdf(k) else _ra_chu(k) for k in khoi
                    ),
                }
            )
            for k in khoi:
                if isinstance(k, mt.ImageContent):
                    kem.append({"type": "image_url", "image_url": {"url": f"data:{k.mimeType};base64,{k.data}"}})
                elif _la_pdf(k):
                    kem.append(
                        {
                            "type": "file",
                            "file": {
                                "filename": Path(g["tham_so"].get("file_path", "tep.pdf")).name,
                                "file_data": f"data:application/pdf;base64,{k.resource.blob}",
                            },
                        }
                    )
        if kem:
            self.tin.append({"role": "user", "content": [{"type": "text", "text": "[Tệp vừa mở bằng công cụ]"}, *kem]})


def _noi_nghi(nghi: list, r: dict) -> None:
    """Phần suy nghĩ tới từng mẩu: mẩu cùng số thứ tự nối vào nhau, để gửi lại đúng như model đã viết."""
    if nghi and r.get("index") is not None and (nghi[-1].get("index"), nghi[-1].get("type")) == (r["index"], r.get("type")):
        for k, v in r.items():
            nghi[-1][k] = (nghi[-1].get(k) or "") + v if k in ("text", "summary", "data") and v else v if v is not None else nghi[-1].get(k)
    else:
        nghi.append(dict(r))


_LOAI = {"claude_api": _ClaudeAPI, "openrouter": _OpenRouter}
