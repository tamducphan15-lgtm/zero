"""Telegram giả, giữ đúng những chỗ hay hỏng của Bot API thật: offset và giữ máy, chỗ nghe sau đá chỗ nghe trước (409), 429, HTML sai thì 400, sửa và xoá tin,
nút bấm, tải tệp vào tối đa 20 MB, gửi tệp ra tối đa 50 MB, tin thoại phải là Ogg Opus, nhóm.

Bài kiểm đóng vai người dùng bằng `nhan`, `bam`, rồi đọc `tin(chat)`. Chạy tay: `python bai/telegram_gia.py 7806`, điều khiển qua /gia/...
"""
import asyncio
import itertools
import re
import socket
import sys
import threading
import time
from html import unescape

import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

THE = {"b", "strong", "i", "em", "u", "ins", "s", "strike", "del", "code", "pre", "a", "blockquote", "tg-spoiler"}
MB = 1024 * 1024


class Loi(Exception):
    def __init__(self, ma: int, chu: str, **them):
        self.ma, self.chu, self.them = ma, chu, them


def doc_html(chu: str) -> str:
    """Trả về chữ người thấy. Sai một thẻ là Telegram từ chối cả tin."""
    mo, ra, i = [], [], 0
    while i < len(chu):
        if chu[i] == "<":
            m = re.match(r"<(/?)([a-z-]+)((?:\s+[a-z]+(?:=\"[^\"<>]*\")?)*)\s*>", chu[i:])
            if not m or m[2] not in THE:
                raise Loi(400, f"Bad Request: can't parse entities: Unsupported start tag at byte offset {i}")
            if m[1] and (not mo or mo.pop() != m[2]):
                raise Loi(400, f"Bad Request: can't parse entities: Unmatched end tag at byte offset {i}")
            if not m[1]:
                mo.append(m[2])
            i += len(m[0])
        elif chu[i] == "&" and (m := re.match(r"&(?:lt|gt|amp|quot|#\d+);", chu[i:])):
            ra.append(unescape(m[0]))
            i += len(m[0])
        else:
            ra.append(chu[i])
            i += 1
    if mo:
        raise Loi(400, f"Bad Request: can't parse entities: Can't find end tag corresponding to start tag {mo[-1]}")
    return "".join(ra)


class TelegramGia:
    def __init__(self):
        self.bot: dict[str, dict] = {}  # token: {ten_dung, cho: [cập nhật], webhook, doi: chuông của lượt đang giữ máy, ke_khac, lenh}
        self.tin_het: dict[tuple[str, str], list[dict]] = {}
        self.tep: dict[str, tuple[bytes, int]] = {}
        self.nhat_ky: list[tuple[str, str, dict]] = []  # (giờ, phương thức, tham số)
        self.hong: list = []  # lỗi sẽ ném cho những lời gọi tới: (phương thức hoặc "", Loi)
        self.dut, self.so = False, itertools.count(1000)
        self.giu: list[dict] = []
        self.nut: dict[str, dict] = {}
        self.may = Starlette(routes=[Route("/bot{token}/{phuong}", self._goi, methods=["GET", "POST"]), Route("/file/bot{token}/{duong:path}", self._tep),
                                     Route("/gia/{viec}", self._tay, methods=["GET", "POST"])])

    # ---------- người dùng ----------
    def them_bot(self, token: str, ten_dung: str = "zero_thu_bot", ten: str = "Zero thử") -> str:
        self.bot[token] = {"ten_dung": ten_dung, "ten": ten, "cho": [], "webhook": "", "doi": None, "ke_khac": False, "lenh": [], "da_mo": set()}
        return token

    def nhan(self, token: str, ai: int = 501, chu: str = "", ten: str = "Nhi", cach: float = 0, tep: dict | None = None, giu: bool = False, nhom: str = "", vao: dict | None = None, **them) -> int:
        """Người `ai` nhắn cho bot. `tep`: {"document": (tên, nội dung)} hoặc photo, video, audio, voice; nội dung là số thì chỉ là cỡ tệp. `giu`: tới cùng lúc với tin sau.
        `nhom`: tên nhóm, nhắn trong nhóm đó. `vao`: trả lời vào tin này của bot."""
        so = next(self.so)
        t = {"message_id": so, "date": int(time.time() - cach), "from": {"id": ai, "is_bot": False, "first_name": ten},
             "chat": self._noi(ai, nhom), **them}
        if vao:
            t["reply_to_message"] = {"message_id": vao["message_id"], "text": vao["chu"], "from": {"id": int(token.split(":")[0]), "is_bot": True, "first_name": "Zero"}}
        for kieu, (ten_tep, noi_dung) in (tep or {}).items():
            ma, co = f"tep{so}", noi_dung if isinstance(noi_dung, int) else len(noi_dung)
            self.tep[ma] = (b"" if isinstance(noi_dung, int) else noi_dung, co)
            self.tep["nho" + ma] = (b"anh nho", 7)
            o = {"file_id": ma, "file_unique_id": ma, "file_size": co}
            t[kieu] = [{**o, "file_id": "nho" + ma, "file_size": 7, "width": 90, "height": 60}, {**o, "width": 1280, "height": 960}] if kieu == "photo" else {
                **o, **({"file_name": ten_tep} if ten_tep else {})}
        if chu:
            t["caption" if tep else "text"] = chu
        self.bot[token]["da_mo"].add(str(t["chat"]["id"]))
        self._toi(token, {"message": t}, giu)
        return so

    @staticmethod
    def _noi(ai: int, nhom: str) -> dict:
        return {"id": -1000 - sum(nhom.encode()), "type": "supergroup", "title": nhom} if nhom else {"id": ai, "type": "private"}

    def bam(self, token: str, nut: dict, ai: int = 501, nhom: str = "") -> str:
        """Bấm một nút (lấy từ `nut_cua`)."""
        ma = f"cq{next(self.so)}"
        self.nut[ma] = {}
        self._toi(token, {"callback_query": {"id": ma, "from": {"id": ai, "is_bot": False, "first_name": "Nhi"}, "data": nut["callback_data"],
                                             "message": {"message_id": nut["tin"], "date": 1, "chat": self._noi(ai, nhom)}}})
        return ma

    def _toi(self, token: str, cap_nhat: dict, giu: bool = False) -> None:
        b = self.bot[token]
        self.giu.append({"update_id": next(self.so), **cap_nhat})
        if giu:
            return
        b["cho"] += self.giu
        self.giu = []
        if b["doi"]:
            b["doi"][0].call_soon_threadsafe(b["doi"][1].set)

    def tin(self, token: str, ai: int = 501, nhom: str = "") -> list[dict]:
        return [dict(t) for t in self.tin_het.get((token, str(self._noi(ai, nhom)["id"])), [])]

    @staticmethod
    def nut_cua(t: dict, chu: str) -> dict:
        return next({**n, "tin": t["message_id"]} for h in t["nut"] for n in h if n["text"] == chu)

    def goi_toi(self, phuong: str) -> list[dict]:
        return [ts for _, p, ts in self.nhat_ky if p == phuong]

    # ---------- Bot API ----------
    async def _goi(self, yc):
        token, phuong = yc.path_params["token"], yc.path_params["phuong"]
        if self.dut:
            return Response("<html>Bad Gateway</html>", 502)
        kieu = yc.headers.get("content-type", "")
        ts = await yc.json() if "json" in kieu else dict(await yc.form(max_part_size=100 * MB)) if "form" in kieu else dict(yc.query_params)
        self.nhat_ky.append((f"{time.time():.2f}", phuong, {k: v for k, v in ts.items() if isinstance(v, str | int | bool | dict | list)}))
        try:
            if token not in self.bot:
                raise Loi(401, "Unauthorized")
            if loi := next((x for x in self.hong if x[0] in ("", phuong)), None):
                self.hong.remove(loi)
                raise loi[1]
            return JSONResponse({"ok": True, "result": await getattr(self, "p_" + phuong)(token, self.bot[token], ts)})
        except Loi as e:
            return JSONResponse({"ok": False, "error_code": e.ma, "description": e.chu, **({"parameters": e.them} if e.them else {})}, e.ma)

    async def p_getMe(self, token, b, ts):
        return {"id": int(token.split(":")[0]), "is_bot": True, "first_name": b["ten"], "username": b["ten_dung"]}

    async def p_getWebhookInfo(self, token, b, ts):
        return {"url": b["webhook"], "pending_update_count": len(b["cho"])}

    async def p_setMyCommands(self, token, b, ts):
        if (ts.get("scope") or {}).get("type") == "all_group_chats":
            b["lenh_nhom"] = ts["commands"]
            return True
        assert all(re.fullmatch(r"[a-z0-9_]{1,32}", c["command"]) and 1 <= len(c["description"]) <= 256 for c in ts["commands"])
        b["lenh"] = ts["commands"]
        return True

    async def p_sendChatAction(self, token, b, ts):
        return True

    async def p_getUpdates(self, token, b, ts):
        if b["webhook"]:
            raise Loi(409, "Conflict: can't use getUpdates method while webhook is active; use deleteWebhook to delete the webhook first")
        if b["doi"]:  # chỗ gọi sau thắng: lượt đang giữ máy nhận 409
            b["doi"][2]["bi_da"] = True
            b["doi"][1].set()
        if ts.get("offset"):
            b["cho"] = [u for u in b["cho"] if u["update_id"] >= int(ts["offset"])]
        han, toi = time.monotonic() + float(ts.get("timeout") or 0), {"bi_da": False}
        da_giu = time.monotonic()
        while not b["cho"]:
            con = han - time.monotonic()
            if toi["bi_da"] or b["ke_khac"] and time.monotonic() - da_giu > 0.05:
                raise Loi(409, "Conflict: terminated by other getUpdates request; make sure that only one bot instance is running")
            if con <= 0:
                break
            chuong = asyncio.Event()
            b["doi"] = (asyncio.get_running_loop(), chuong, toi)
            try:
                await asyncio.wait_for(chuong.wait(), min(con, 0.05))
            except TimeoutError:
                pass
            finally:
                if b["doi"] and b["doi"][2] is toi:
                    b["doi"] = None
        return b["cho"][:100]

    def _chat(self, token, b, ts):
        if str(ts["chat_id"]) not in b["da_mo"]:
            raise Loi(403, "Forbidden: bot can't initiate conversation with a user")
        return self.tin_het.setdefault((token, str(ts["chat_id"])), [])

    @staticmethod
    def _chu(ts, toi_da: int = 4096) -> str:
        chu = doc_html(ts["text"]) if ts.get("parse_mode") == "HTML" else ts["text"]
        if not chu.strip():
            raise Loi(400, "Bad Request: message text is empty")
        if len(chu.encode("utf-16-le")) // 2 > toi_da:
            raise Loi(400, "Bad Request: message is too long")
        return chu

    @staticmethod
    def _nut(ts) -> list:
        nut = (ts.get("reply_markup") or {}).get("inline_keyboard") or []
        if any(not 1 <= len(n["callback_data"].encode()) <= 64 for h in nut for n in h):
            raise Loi(400, "Bad Request: BUTTON_DATA_INVALID")
        return nut

    def _gui(self, ds, ts, **them) -> dict:
        t = {"message_id": next(self.so), "im": str(ts.get("disable_notification")).lower() == "true", "nut": self._nut(ts), "chu": "", "ma": ts.get("text", ""), "sua": 0, "vao": (ts.get("reply_parameters") or {}).get("message_id"), **them}
        ds.append(t)
        return {"message_id": t["message_id"], "date": int(time.time()), "chat": {"id": ts["chat_id"], "type": "private"}}

    async def p_sendMessage(self, token, b, ts):
        ds = self._chat(token, b, ts)
        return self._gui(ds, ts, chu=self._chu(ts))

    def _tim(self, token, b, ts, loi: str) -> dict:
        t = next((t for t in self._chat(token, b, ts) if t["message_id"] == int(ts["message_id"])), None)
        if not t:
            raise Loi(400, f"Bad Request: message to {loi} not found")
        return t

    async def p_editMessageText(self, token, b, ts):
        t, chu, nut = self._tim(token, b, ts, "edit"), self._chu(ts), self._nut(ts)
        if (t["chu"], t["nut"]) == (chu, nut):
            raise Loi(400, "Bad Request: message is not modified: specified new message content and reply markup are exactly the same")
        t.update(chu=chu, ma=ts["text"], nut=nut, sua=t["sua"] + 1)
        return True

    async def p_editMessageReplyMarkup(self, token, b, ts):
        self._tim(token, b, ts, "edit")["nut"] = self._nut(ts)
        return True

    async def p_deleteMessage(self, token, b, ts):
        self._chat(token, b, ts).remove(self._tim(token, b, ts, "delete"))
        return True

    async def p_answerCallbackQuery(self, token, b, ts):
        if ts["callback_query_id"] not in self.nut:
            raise Loi(400, "Bad Request: query is too old and response timeout expired or query ID is invalid")
        self.nut[ts["callback_query_id"]].update(ts)
        return True

    async def _gui_tep(self, token, b, ts, o, toi_da):
        ds, tep = self._chat(token, b, ts), ts[o]
        noi_dung = await tep.read()
        if len(noi_dung) > toi_da:
            raise Loi(413 if o == "document" else 400, "Request Entity Too Large" if o == "document" else "Bad Request: PHOTO_INVALID_DIMENSIONS")
        if not noi_dung:
            raise Loi(400, "Bad Request: file must be non-empty")
        return self._gui(ds, ts, loai=o, ten=tep.filename, noi_dung=noi_dung)

    async def p_sendDocument(self, token, b, ts):
        return await self._gui_tep(token, b, ts, "document", 50 * MB)

    async def p_sendPhoto(self, token, b, ts):
        return await self._gui_tep(token, b, ts, "photo", 10 * MB)

    async def p_sendVideo(self, token, b, ts):
        return await self._gui_tep(token, b, ts, "video", 50 * MB)

    async def p_sendAudio(self, token, b, ts):
        return await self._gui_tep(token, b, ts, "audio", 50 * MB)

    async def p_sendVoice(self, token, b, ts):
        if b"OpusHead" not in (dau := await ts["voice"].read(64)) or not dau.startswith(b"OggS"):
            raise Loi(400, "Bad Request: wrong file format")
        await ts["voice"].seek(0)
        return await self._gui_tep(token, b, ts, "voice", 50 * MB)

    async def p_getFile(self, token, b, ts):
        noi_dung, co = self.tep[ts["file_id"]]
        if co > 20 * MB:
            raise Loi(400, "Bad Request: file is too big")
        return {"file_id": ts["file_id"], "file_size": co, "file_path": f"documents/{ts['file_id']}"}

    async def _tep(self, yc):
        return Response(self.tep[yc.path_params["duong"].split("/")[-1]][0], media_type="application/octet-stream")

    # ---------- chạy tay: đóng vai người dùng bằng lời gọi ----------
    async def _tay(self, yc):
        viec, ts = yc.path_params["viec"], (await yc.json()) if yc.method == "POST" else dict(yc.query_params)
        token = ts.pop("token", None) or next(iter(self.bot), "")
        if viec == "bot":
            return JSONResponse(self.them_bot(token, ts.get("ten_dung", "zero_thu_bot")))
        if viec == "nhan":
            tep = {k: (v[0], open(v[1], "rb").read()) for k, v in (ts.pop("tep", None) or {}).items()}
            return JSONResponse(self.nhan(token, tep=tep, **ts))
        if viec == "bam":
            t = next(t for t in reversed(self.tin(token)) if any(n["text"] == ts["chu"] for h in t["nut"] for n in h))
            return JSONResponse(self.bam(token, self.nut_cua(t, ts["chu"])))
        if viec == "dat":
            self.bot[token].update(ts)
        return JSONResponse([{k: v if not isinstance(v, bytes) else len(v) for k, v in t.items()} for t in self.tin(token, int(ts.get("ai", 501)), ts.get("nhom", ""))])


def mo(cong: int = 0) -> tuple[TelegramGia, str, uvicorn.Server]:
    if not cong:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            cong = s.getsockname()[1]
    tg = TelegramGia()
    may = uvicorn.Server(uvicorn.Config(tg.may, host="127.0.0.1", port=cong, log_level="error", timeout_graceful_shutdown=1))
    luong = threading.Thread(target=may.run, daemon=True)
    luong.start()
    while luong.is_alive() and not may.started:
        time.sleep(0.01)
    return tg, f"http://127.0.0.1:{cong}", may


if __name__ == "__main__":
    tg, dia_chi, _ = mo(int(sys.argv[1]))
    print(dia_chi, "token:", tg.them_bot("7000000001:" + "THU_khong_phai_token_that_abcdefghi"), flush=True)
    threading.Event().wait()
