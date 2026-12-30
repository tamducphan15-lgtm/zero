"""Máy chủ giả của các hãng: Messenger, Instagram, WhatsApp (Graph API), Threads, Zalo OA, Zalo Bot, kèm trang cấp quyền của Meta và Zalo. Giữ đúng những chỗ hay hỏng: app secret sai thì chê, quá 24 giờ thì mã 10, mã làm mới dùng một lần, hết giờ chờ trả về như lỗi.

Bài kiểm đóng vai khách bằng cách gọi vào địa chỉ nhận tin của Zero, rồi đọc `gui` xem Zero đã trả lời gì. Chạy tay: `python bai/kenh_gia.py <cổng>`."""
import base64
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

TEN = ("Trần Mai", "Lê Hạnh", "Phạm Vy", "Võ Khoa", "Bùi Thảo", "Đỗ Phúc", "Ngô Trâm", "Hồ Bình", "Đặng Yến", "Lý Quân", "Đinh Ngân", "Mạc Sơn")  # mỗi khách một tên, theo thứ tự nhắn tới
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 40


class KenhGia:
    def __init__(self):
        self.ten_khach: dict[str, str] = {}
        self.gui: list[dict] = []  # mọi tin Zero đã gửi: {kenh, toi, chu, anh}
        self.hong: dict | None = None  # lỗi trả cho lần gửi kế tiếp
        self.so, self.cho_bot, self.lam_moi, self.token_oa, self.lan_cap = itertools.count(1), [], {"lam-moi-1"}, "tk0", 0
        self.dau: list[dict] = []
        self.khai: dict[str, dict] = {}  # ứng dụng Meta đang gửi loại tin nào về đâu
        self.gan: dict[str, str] = {}  # Trang hay tài khoản WhatsApp đã gắn với ứng dụng: loại tin
        self.quyen = {"pages_messaging", "pages_manage_metadata", "pages_read_engagement", "pages_read_user_content", "pages_manage_engagement", "instagram_basic", "instagram_manage_messages", "instagram_manage_comments", "whatsapp_business_messaging"}
        self.duyet: set[str] = set()  # quyền Meta đã duyệt cho khách lạ
        self.token_hong, self.goi_oa, self.thach, self.trang_fb = False, "Tăng trưởng", "", [("101", "Tiệm May Lan"), ("202", "May Lan Quận 3"), ("303", "Lan Kids")]
        self.trang_quyen: list[dict] = []  # tham số trang cấp quyền của hãng nhận được
        self.may = Starlette(routes=[Route("/anh.png", lambda yc: Response(PNG, media_type="image/png")), Route("/meta/{duong:path}", self._meta, methods=["GET", "POST"]), Route("/threads/{duong:path}", self._threads, methods=["GET", "POST"]),
                                     Route("/oa/{duong:path}", self._oa, methods=["GET", "POST"]), Route("/zbot/bot{token}/{phuong}", self._zbot, methods=["POST"])])

    def _hong(self):
        h, self.hong = self.hong, None
        return h

    async def _cua_app(self, yc, duong: str):
        """Phần thuộc về ứng dụng 77, gọi bằng mã của ứng dụng."""
        if yc.headers["authorization"] != "Bearer 77|app-mat":
            return JSONResponse({"error": {"code": 190, "message": "Invalid Client ID"}}, 400)
        if duong == "77":
            return JSONResponse({"id": "77", "name": "Bot May Lan"})
        if duong == "oauth/access_token":
            f = await yc.form()
            if f.get("grant_type") == "fb_exchange_token":
                return JSONResponse({"access_token": "EAA-dung-dai"} if f["fb_exchange_token"] == "EAA-ngan" else {"error": {"code": 100, "message": "sai"}})
            return JSONResponse({"access_token": "EAA-ngan"} if f.get("code") == "ma-dung" and f["redirect_uri"].startswith("https://") else {"error": {"code": 100, "message": "This authorization code has been used."}})
        if duong == "debug_token":
            return JSONResponse({"data": {"app_id": "77", "is_valid": not self.token_hong and yc.query_params["input_token"].startswith("EAA-dung"), "scopes": sorted(self.quyen)}})
        if duong == "77/permissions":
            return JSONResponse({"data": [{"permission": q, "status": "live"} for q in self.duyet]})
        if yc.method == "GET":
            return JSONResponse({"data": list(self.khai.values())})
        f = await yc.form()
        self.khai[f["object"]] = {"object": f["object"], "callback_url": f["callback_url"], "active": True, "fields": [{"name": x, "version": "v23.0"} for x in f["fields"].split(",")]}
        return JSONResponse({"success": True})

    async def _meta(self, yc):
        duong = yc.path_params["duong"]
        self.dau.append(dict(yc.headers))
        if "|" in yc.headers.get("authorization", ""):
            return await self._cua_app(yc, duong)
        if "EAA-dung" not in yc.headers.get("authorization", "") or self.token_hong:
            return JSONResponse({"error": {"code": 190, "message": "Invalid OAuth access token"}}, 400)
        if yc.method == "GET":
            if ky := yc.query_params.get("appsecret_proof"):
                if ky != hmac.new(b"app-mat", yc.headers["authorization"].removeprefix("Bearer ").encode(), hashlib.sha256).hexdigest():
                    return JSONResponse({"error": {"code": 100, "message": "Invalid appsecret_proof provided in the API argument"}}, 400)
                if "instagram" in yc.query_params.get("fields", ""):
                    return JSONResponse({"id": duong, **({"instagram_business_account": {"id": f"ig{duong}", "username": "tiemmaylan"}} if duong != "303" else {})})
                if "display_phone_number" in yc.query_params.get("fields", ""):
                    return JSONResponse({"id": duong, "display_phone_number": "+84 90 000 0001", "verified_name": "Tiệm May Lan"} if duong == "9001" else {"id": duong})
                return JSONResponse({"id": duong, "name": dict(self.trang_fb).get(duong, "Tiệm May Lan")})
            if duong == "app":
                return JSONResponse({"id": "77"})
            if duong == "me/accounts":  # hai Trang một lượt, để thấy Zero có đọc tiếp không
                tu = int(yc.query_params.get("after") or 0)
                return JSONResponse({"data": [{"id": m, "name": t, "access_token": f"EAA-dung-{m}", **({"instagram_business_account": {"id": f"ig{m}", "username": "tiemmaylan"}} if m == "101" else {})} for m, t in self.trang_fb[tu:tu + 2]],
                                     "paging": {"cursors": {"after": str(tu + 2)}, **({"next": "https://graph"} if tu + 2 < len(self.trang_fb) else {})}})
            if duong.endswith("subscribed_apps"):
                return JSONResponse({"data": [{"id": "77", "subscribed_fields": self.gan[m].split(",")}] if (m := duong.split("/")[0]) in self.gan else []})
            if duong == "media1":
                return JSONResponse({"url": f"{str(yc.base_url).rstrip('/')}/anh.png"})
            ho, ten = self.ten_khach.setdefault(duong, TEN[len(self.ten_khach) % len(TEN)]).split()
            return JSONResponse({"first_name": ten, "last_name": ho, "id": duong})
        if duong.endswith("subscribed_apps"):
            self.gan[duong.split("/")[0]] = yc.query_params.get("subscribed_fields", "messages")
            return JSONResponse({"success": True})
        if h := self._hong():
            return JSONResponse({"error": h}, 400)
        if "multipart" in yc.headers["content-type"]:
            f = await yc.form()
            if duong.endswith("/media"):
                self._anh_wa = await f["file"].read()
                return JSONResponse({"id": "wa-anh"})
            tep = f.get("filedata") or f.get("source")
            self.gui.append({"kenh": "messenger", "toi": json.loads(f["recipient"])["id"] if "recipient" in f else duong.split("/")[0], "chu": "", "anh": await tep.read()})
        else:
            d = await yc.json()
            if d.get("sender_action"):
                return JSONResponse({"recipient_id": "x"})
            if d.get("messaging_product"):
                self.gui.append({"kenh": "whatsapp", "toi": d["to"], "chu": (d.get("text") or {}).get("body", ""), "anh": self._anh_wa if "image" in d else None})
                return JSONResponse({"messages": [{"id": f"wamid{next(self.so)}"}]})
            self.gui.append({"kenh": "messenger", "toi": (d.get("recipient") or {}).get("id") or (d.get("recipient") or {}).get("comment_id") or duong.split("/")[0], "chu": d["message"] if isinstance(d["message"], str) else d["message"]["text"], "anh": None, "duong": duong})
        so = next(self.so)
        return JSONResponse({"id": f"bl{so}"} if duong.endswith(("comments", "replies")) else {"message_id": f"m{so}", "recipient_id": "psid-rieng"})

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
            if f["grant_type"] == "authorization_code":
                if f.get("code") != "ma-oa" or base64.urlsafe_b64encode(hashlib.sha256(f["code_verifier"].encode()).digest()).decode().rstrip("=") != self.thach:
                    return JSONResponse({"error": -14003, "error_description": "Invalid code verifier"})
            elif f["refresh_token"] not in self.lam_moi or yc.headers.get("secret_key") != "app-mat":
                return JSONResponse({"error": -14014, "error_description": "Invalid refresh token"})
            self.lam_moi = {f"lam-moi-{self.lan_cap + 1}"}
            self.token_oa = f"tk{self.lan_cap}"
            return JSONResponse({"access_token": self.token_oa, "refresh_token": next(iter(self.lam_moi)), "expires_in": "90000"})
        if yc.headers.get("access_token") != self.token_oa:
            return JSONResponse({"error": -216, "message": "Access token is invalid"})
        if duong.endswith("getoa"):
            return JSONResponse({"error": 0, "data": {"oa_id": "oa9", "name": "May Lan OA", "package_name": self.goi_oa}})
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
        """Thân và đầu thư đúng như Meta gửi. them: anh, dan (mã nhãn dán), echo, mid."""
        t = {"mid": them.get("mid") or f"mid{next(self.so)}", **({"text": chu} if chu else {})}
        if them.get("anh"):
            t["attachments"] = [{"type": "image", "payload": {"url": them["anh"]}}]
        if them.get("dan"):
            t["attachments"] = [{"type": "image", "payload": {"url": "https://x.test/dan.png", "sticker_id": them["dan"]}}]
        if them.get("echo"):
            t["is_echo"] = True
        nguoi, page = {"id": ai}, {"id": trang}
        return self._ky_meta({"object": "page", "entry": [{"id": trang, "messaging": [{"sender": page if them.get("echo") else nguoi, "recipient": nguoi if them.get("echo") else page, "timestamp": int(time.time() * 1000), "message": t}]}]})

    def binh_luan(self, chu: str, ma: str = "", cha: str = "", ai: str = "u5", ten: str = "Hạnh", trang: str = "101") -> tuple[bytes, dict]:
        v = {"item": "comment", "verb": "add", "comment_id": ma or f"55_{next(self.so)}", "post_id": f"{trang}_55", "parent_id": cha or f"{trang}_55", "from": {"id": ai, "name": ten}, "message": chu, "created_time": int(time.time()), "post": {"message": "Áo mới về"}}
        return self._ky_meta({"object": "page", "entry": [{"id": trang, "changes": [{"field": "feed", "value": v}]}]})

    def tin_instagram(self, ai: str, chu: str = "", ig: str = "ig101", **them) -> tuple[bytes, dict]:
        """Tin nhắn riêng, hay bình luận khi có `bl`."""
        if them.get("bl"):
            return self._ky_meta({"object": "instagram", "entry": [{"id": ig, "time": int(time.time()), "changes": [{"field": "comments", "value": {"id": them["bl"], "from": {"id": ai, "username": "maitran"}, "text": chu, "media": {"id": "m1"}}}]}]})
        tho, _ = self.tin_messenger(ai, chu, ig, **them)
        return self._ky_meta(json.loads(tho) | {"object": "instagram"})

    def tin_whatsapp(self, ai: str, chu: str = "", anh: str = "", ma: str = "") -> tuple[bytes, dict]:
        t = {"from": ai, "id": ma or f"wa{next(self.so)}", "timestamp": str(int(time.time())), **({"type": "image", "image": {"id": anh, "caption": chu}} if anh else {"type": "text", "text": {"body": chu}})}
        return self._ky_meta({"object": "whatsapp_business_account", "entry": [{"id": "8001", "changes": [{"field": "messages", "value": {"metadata": {"phone_number_id": "9001"}, "contacts": [{"wa_id": ai, "profile": {"name": "Chị Mai"}}], "messages": [t]}}]}]})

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
