"""Máy chủ giả của các hãng: Messenger (Graph API), Threads, Zalo OA, Zalo Bot. Giữ đúng những chỗ hay hỏng: app secret sai thì chê, quá 24 giờ thì mã 10, mã làm mới dùng một lần, hết giờ chờ trả về như lỗi.

Bài kiểm đóng vai khách bằng cách gọi vào địa chỉ nhận tin của Zero, rồi đọc `gui` xem Zero đã trả lời gì. Chạy tay: `python bai/kenh_gia.py <cổng>`."""
import hashlib
import hmac
import itertools
import json
import socket
import sys
import threading
import time

import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 40


class KenhGia:
    def __init__(self):
        self.gui: list[dict] = []  # mọi tin Zero đã gửi: {kenh, toi, chu, anh}
        self.hong: dict | None = None  # lỗi trả cho lần gửi kế tiếp
        self.so, self.cho_bot, self.lam_moi, self.token_oa, self.lan_cap = itertools.count(1), [], {"lam-moi-1"}, "tk0", 0
        self.dau: list[dict] = []
        self.may = Starlette(routes=[Route("/anh.png", lambda yc: Response(PNG, media_type="image/png")), Route("/meta/{duong:path}", self._meta, methods=["GET", "POST"]), Route("/threads/{duong:path}", self._threads, methods=["GET", "POST"]),
                                     Route("/oa/{duong:path}", self._oa, methods=["GET", "POST"]), Route("/zbot/bot{token}/{phuong}", self._zbot, methods=["POST"])])

    def _hong(self):
        h, self.hong = self.hong, None
        return h

    async def _meta(self, yc):
        duong = yc.path_params["duong"]
        self.dau.append(dict(yc.headers))
        if "EAA-dung" not in yc.headers.get("authorization", ""):
            return JSONResponse({"error": {"code": 190, "message": "Invalid OAuth access token"}}, 400)
        if yc.method == "GET":
            if ky := yc.query_params.get("appsecret_proof"):
                if ky != hmac.new(b"app-mat", b"EAA-dung", hashlib.sha256).hexdigest():
                    return JSONResponse({"error": {"code": 100, "message": "Invalid appsecret_proof provided in the API argument"}}, 400)
                return JSONResponse({"id": duong, "name": "Tiệm May Lan"})
            return JSONResponse({"first_name": "Mai", "last_name": "Trần", "id": duong})
        if duong.endswith("subscribed_apps"):
            return JSONResponse({"success": True})
        if h := self._hong():
            return JSONResponse({"error": h}, 400)
        if "multipart" in yc.headers["content-type"]:
            f = await yc.form()
            tep = f.get("filedata") or f.get("source")
            self.gui.append({"kenh": "messenger", "toi": json.loads(f["recipient"])["id"] if "recipient" in f else duong.split("/")[0], "chu": "", "anh": await tep.read()})
        else:
            d = await yc.json()
            if d.get("sender_action"):
                return JSONResponse({"recipient_id": "x"})
            self.gui.append({"kenh": "messenger", "toi": (d.get("recipient") or {}).get("id") or (d.get("recipient") or {}).get("comment_id") or duong.split("/")[0], "chu": d["message"] if isinstance(d["message"], str) else d["message"]["text"], "anh": None, "duong": duong})
        so = next(self.so)
        return JSONResponse({"id": f"bl{so}"} if duong.endswith("comments") else {"message_id": f"m{so}", "recipient_id": "psid-rieng"})

    async def _threads(self, yc):
        duong, q = yc.path_params["duong"], yc.query_params
        if yc.method == "GET":
            return JSONResponse({"id": "777", "username": "tiemmaylan"})
        if duong.endswith("/threads"):
            self._khung = q["text"], q["reply_to_id"]
            return JSONResponse({"id": "khung1"})
        self.gui.append({"kenh": "threads", "toi": self._khung[1], "chu": self._khung[0], "anh": None})
        return JSONResponse({"id": f"th{next(self.so)}"})

    async def _oa(self, yc):
        duong = yc.path_params["duong"]
        if duong == "cap":
            f = await yc.form()
            self.lan_cap += 1
            if f["refresh_token"] not in self.lam_moi or yc.headers.get("secret_key") != "app-mat":
                return JSONResponse({"error": -14014, "error_description": "Invalid refresh token"})
            self.lam_moi = {f"lam-moi-{self.lan_cap + 1}"}
            self.token_oa = f"tk{self.lan_cap}"
            return JSONResponse({"access_token": self.token_oa, "refresh_token": next(iter(self.lam_moi)), "expires_in": "90000"})
        if yc.headers.get("access_token") != self.token_oa:
            return JSONResponse({"error": -216, "message": "Access token is invalid"})
        if duong.endswith("getoa"):
            return JSONResponse({"error": 0, "data": {"oa_id": "oa9", "name": "May Lan OA"}})
        if duong.endswith("user/detail"):
            return JSONResponse({"error": 0, "data": {"display_name": "Chị Hoa"}})
        if duong.endswith("upload/image"):
            return JSONResponse({"error": 0, "data": {"attachment_id": "anh1"}})
        if h := self._hong():
            return JSONResponse(h)
        d = await yc.json()
        self.gui.append({"kenh": "zalo_oa", "toi": d["recipient"]["user_id"], "chu": d["message"].get("text", ""), "anh": (d["message"].get("attachment") or {}).get("payload")})
        return JSONResponse({"error": 0, "data": {"message_id": f"oa{next(self.so)}"}})

    async def _zbot(self, yc):
        import asyncio
        if yc.path_params["token"] != "12:dung":
            return JSONResponse({"ok": False, "error_code": 401, "description": "Unauthorized"})
        d, phuong = await yc.json(), yc.path_params["phuong"]
        if phuong == "getMe":
            return JSONResponse({"ok": True, "result": {"id": "zb1", "account_name": "Bot May Lan", "can_join_groups": False}})
        if phuong == "getUpdates":
            for _ in range(40):
                if self.cho_bot:
                    return JSONResponse({"ok": True, "result": self.cho_bot.pop(0)})
                await asyncio.sleep(0.02)
            return JSONResponse({"ok": False, "error_code": 408, "description": "Request timeout"})
        if phuong == "sendMessage":
            self.gui.append({"kenh": "zalo_bot", "toi": d["chat_id"], "chu": d["text"], "anh": None})
        return JSONResponse({"ok": True, "result": {"message_id": f"z{next(self.so)}"}})

    # ---------- khách ----------
    def tin_messenger(self, ai: str, chu: str = "", trang: str = "101", **them) -> tuple[bytes, dict]:
        """Thân và đầu thư đúng như Meta gửi. them: anh, echo, mid."""
        t = {"mid": them.get("mid") or f"mid{next(self.so)}", **({"text": chu} if chu else {})}
        if them.get("anh"):
            t["attachments"] = [{"type": "image", "payload": {"url": them["anh"]}}]
        if them.get("echo"):
            t["is_echo"] = True
        nguoi, page = {"id": ai}, {"id": trang}
        return self._ky_meta({"object": "page", "entry": [{"id": trang, "messaging": [{"sender": page if them.get("echo") else nguoi, "recipient": nguoi if them.get("echo") else page, "timestamp": int(time.time() * 1000), "message": t}]}]})

    def binh_luan(self, chu: str, ma: str = "", cha: str = "", ai: str = "u5", ten: str = "Hạnh", trang: str = "101") -> tuple[bytes, dict]:
        v = {"item": "comment", "verb": "add", "comment_id": ma or f"55_{next(self.so)}", "post_id": f"{trang}_55", "parent_id": cha or f"{trang}_55", "from": {"id": ai, "name": ten}, "message": chu, "created_time": int(time.time()), "post": {"message": "Áo mới về"}}
        return self._ky_meta({"object": "page", "entry": [{"id": trang, "changes": [{"field": "feed", "value": v}]}]})

    def tin_threads(self, chu: str, ma: str, cha: str = "", ai: str = "kh1") -> tuple[bytes, dict]:
        return self._ky_meta({"target_id": "777", "values": {"field": "replies", "value": {"id": ma, "username": ai, "text": chu, "root_post": {"id": "bai1", "owner_id": "777"}, "replied_to": {"id": cha or "bai1"}}}})

    @staticmethod
    def _ky_meta(d: dict, mat: bytes = b"app-mat") -> tuple[bytes, dict]:
        tho = json.dumps(d).encode()
        return tho, {"X-Hub-Signature-256": "sha256=" + hmac.new(mat, tho, hashlib.sha256).hexdigest(), "Content-Type": "application/json"}

    def tin_oa(self, ai: str, chu: str, ma: str = "", cua_oa: bool = False) -> tuple[bytes, dict]:
        d = {"app_id": "88", "event_name": "oa_send_text" if cua_oa else "user_send_text", "timestamp": str(int(time.time() * 1000)), "sender": {"id": "oa9" if cua_oa else ai}, "recipient": {"id": ai if cua_oa else "oa9"}, "message": {"msg_id": ma or f"zm{next(self.so)}", "text": chu}}
        tho = json.dumps(d, ensure_ascii=False).encode()
        return tho, {"X-ZEvent-Signature": "mac=" + hashlib.sha256(b"88" + tho + d["timestamp"].encode() + b"oa-mat").hexdigest(), "Content-Type": "application/json"}

    def tin_zbot(self, ai: str, chu: str, ma: str = "", ten: str = "Ted") -> None:
        self.cho_bot.append({"event_name": "message.text.received", "message": {"from": {"id": ai, "display_name": ten}, "chat": {"id": ai, "chat_type": "PRIVATE"}, "text": chu, "message_id": ma or f"zb{next(self.so)}", "date": int(time.time() * 1000)}})


def mo(cong: int = 0) -> tuple[KenhGia, str, uvicorn.Server]:
    if not cong:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            cong = s.getsockname()[1]
    k = KenhGia()
    may = uvicorn.Server(uvicorn.Config(k.may, host="127.0.0.1", port=cong, log_level="error", timeout_graceful_shutdown=1))
    luong = threading.Thread(target=may.run, daemon=True)
    luong.start()
    while luong.is_alive() and not may.started:
        time.sleep(0.01)
    return k, f"http://127.0.0.1:{cong}", may


if __name__ == "__main__":
    print(mo(int(sys.argv[1]))[1], flush=True)
    threading.Event().wait()
