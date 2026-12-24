"""Chương trình Zalo cá nhân giả: `login --json` in mã QR rồi báo đã vào, `mcp start` giữ nick và đọc tin từ tệp `den` trong thư mục phiên, `msg send-image` ghi lại ảnh đã gửi. Tin gửi đi nằm ở tệp `di`."""
import json
import os
import sys
import time
from pathlib import Path

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
nha, co = Path(os.environ["HOME"]), sys.argv[1:]
if "login" in co:
    print("đang mở")
    print(json.dumps({"event": "qr", "dataUrl": "data:image/png;base64,AAAA"}))
    while not (nha / "da-quet").exists():
        time.sleep(0.02)
    if (nha / "da-quet").read_text("utf-8") == "loi":
        print(json.dumps({"event": "login_error", "message": "Điện thoại từ chối"}))
        sys.exit(1)
    (nha / "phien").write_text("x")
    print(json.dumps({"event": "login_success", "ownId": "nick1", "name": "May Lan phụ"}))
    sys.exit()
if "send-image" in co:
    (nha / "di").open("a", encoding="utf-8").write(json.dumps({"toi": co[co.index("send-image") + 1], "anh": os.path.getsize(co[co.index("send-image") + 2])}) + "\n")
    print(json.dumps({"ok": True}))
    sys.exit()
if not (nha / "phien").exists():
    sys.exit("Not logged in")
CONG_CU = [{"name": t, "description": t, "inputSchema": {"type": "object"}} for t in ("zalo_get_messages", "zalo_list_threads", "zalo_send_message")]


def goi(ten: str, a: dict):
    if ten == "zalo_get_messages":
        ds = [json.loads(d) for d in (nha / "den").read_text("utf-8").splitlines()] if (nha / "den").exists() else []
        return {"messages": ds[a.get("since", 0):], "cursor": len(ds), "hasMore": False}
    if ten == "zalo_list_threads":
        return {"threads": [{"threadId": "k1", "name": "Chị Thu", "type": "user"}, {"threadId": "n1", "name": "Nhóm nhà", "type": "group"}]}
    (nha / "di").open("a", encoding="utf-8").write(json.dumps({"toi": a["threadId"], "chu": a["text"]}, ensure_ascii=False) + "\n")
    return {"success": True, "messageId": f"zg{time.time_ns()}"}


for dong in sys.stdin:
    m = json.loads(dong)
    if "id" not in m:
        continue
    kq = {"initialize": lambda: {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "zalo", "version": "1"}}, "tools/list": lambda: {"tools": CONG_CU},
          "tools/call": lambda: {"content": [{"type": "text", "text": json.dumps(goi(m["params"]["name"], m["params"].get("arguments") or {}), ensure_ascii=False)}]}}.get(m["method"], dict)()
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": kq}, ensure_ascii=False), flush=True)
