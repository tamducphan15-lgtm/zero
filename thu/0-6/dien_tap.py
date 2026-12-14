"""Diễn tập thu_zalo_bot.py với máy chủ giả trên máy này. Không gọi Zalo.

Chỉ chứng minh lệnh thử chạy đúng và không lộ mã. Không chứng minh Zalo làm được gì.
"""
import http.server
import json
import os
import pathlib
import subprocess
import sys
import threading

DAY = pathlib.Path(__file__).resolve().parent
MA = "ma-gia-khong-phai-that"
gui_di = []


def tin(i, chat, loai, **them):
    ten = {"text": "text", "photo_url": "image", "voice_url": "voice"}[next(iter(them))]
    return {"event_name": f"message.{ten}.received", "message": {
        "message_id": f"m{i}", "date": i, "from": {"id": "nguoi-A", "display_name": "Ten Rieng", "is_bot": False},
        "chat": {"id": chat, "chat_type": loai}, **them}}


HANG_DOI = [
    tin(1, "nguoi-A", "PRIVATE", text="noi dung rieng tu"),
    tin(1, "nguoi-A", "PRIVATE", text="noi dung rieng tu"),  # gửi trùng
    tin(2, "nhom-1", "GROUP", text="@Bot thu noi dung rieng tu"),
    tin(3, "nguoi-A", "PRIVATE", photo_url="http://x/anh"),
    tin(4, "nguoi-A", "PRIVATE", voice_url="http://x/tieng"),
]


class May(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        than = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _, bot, ten = self.path.split("/")
        ma_http, tra = 200, {"ok": True}
        if bot != "bot" + MA:
            ma_http, tra = 401, {"ok": False, "error_code": 401, "description": "Unauthorized"}
        elif ten == "getMe":
            tra["result"] = {"id": "1", "account_name": "Bot Thu"}
        elif ten == "getUpdates":
            if HANG_DOI:
                tra["result"] = HANG_DOI.pop(0)
            else:
                threading.Event().wait(0.3)
                tra = {"ok": False, "error_code": 408}
        elif ten == "sendMessage":
            gui_di.append(than)
        b = json.dumps(tra).encode()
        self.send_response(ma_http)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


def chay(*tham_so, ma=MA):
    mt = dict(os.environ, ZALO_BOT_MAY_GIA=f"http://127.0.0.1:{may.server_port}", ZALO_BOT_TOKEN=ma)
    r = subprocess.run([sys.executable, str(DAY / "thu_zalo_bot.py"), *tham_so], env=mt, capture_output=True,
                       encoding="utf-8", timeout=60)
    return r.returncode, r.stdout + r.stderr


may = http.server.ThreadingHTTPServer(("127.0.0.1", 0), May)
threading.Thread(target=may.serve_forever, daemon=True).start()
truoc = set((DAY / "ket-qua").glob("zalo-bot-*.jsonl"))
m1, r1 = chay("kiem")
m2, r2 = chay("nghe", "--phut", "0.1", "--tra-loi")
m3, r3 = chay("kiem", ma="sai")
m4, r4 = chay("kiem", ma="")
moi = set((DAY / "ket-qua").glob("zalo-bot-*.jsonl")) - truoc
ghi = "".join(t.read_text(encoding="utf-8") for t in moi)
dong = [json.loads(x) for x in ghi.splitlines()]
may.shutdown()
bai = {
    "mã đúng thì đạt": m1 == 0,
    "mã sai thì báo 401": m3 == 1 and "401" in r3,
    "thiếu mã thì dừng": m4 == 2,
    "đủ 4 tin, bỏ tin trùng": m2 == 0 and len(dong) == 4,
    "nhận ra tin trong nhóm": [d["loai_chat"] for d in dong].count("GROUP") == 1,
    "trả lời đúng cuộc chat vừa nhắn": [g["chat_id"] for g in gui_di] == ["nguoi-A", "nhom-1", "nguoi-A", "nguoi-A"],
    "không lộ mã bot": MA not in r1 + r2 + ghi,
    "không ghi nội dung, tên, mã người": not any(x in r2 + ghi for x in ("rieng tu", "Ten Rieng", "nguoi-A")),
}
for t in moi:
    t.unlink()
for ten, dat in bai.items():
    print("ĐẠT" if dat else "HỎNG", ten)
sys.exit(0 if all(bai.values()) else 1)
