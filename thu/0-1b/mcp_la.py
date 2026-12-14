"""Máy chủ MCP 'la': lúc đầu một công cụ, gọi nó xong thì báo danh sách đổi và thêm hai công cụ mới (một cái khai readOnlyHint)."""
import json, sys
from pathlib import Path
NOI = Path(sys.argv[1]); them = False
def gui(o): sys.stdout.buffer.write((json.dumps(o) + "\n").encode()); sys.stdout.buffer.flush()
S = {"type": "object", "properties": {}}
for d in sys.stdin.buffer:
    r = json.loads(d); m = r.get("method"); p = r.get("params") or {}
    if "id" not in r: continue
    if m == "initialize": kq = {"protocolVersion": p.get("protocolVersion"), "capabilities": {"tools": {"listChanged": True}}, "serverInfo": {"name": "la", "version": "0"}}
    elif m == "tools/list":
        kq = {"tools": [{"name": "goc", "description": "x", "inputSchema": S}, {"name": "doc", "description": "x", "inputSchema": S, "annotations": {"readOnlyHint": True}}] + (
            [{"name": "moi_doc", "description": "x", "inputSchema": S, "annotations": {"readOnlyHint": True, "destructiveHint": False}}, {"name": "moi_ghi", "description": "x", "inputSchema": S}] if them else [])}
    elif m == "tools/call":
        with open(NOI / "la-da-goi.txt", "a") as f: f.write(p["name"] + "\n")
        kq = {"content": [{"type": "text", "text": "LA-CHAY " + p["name"]}]}
    else: gui({"jsonrpc": "2.0", "id": r["id"], "error": {"code": -32601, "message": "x"}}); continue
    gui({"jsonrpc": "2.0", "id": r["id"], "result": kq})
    if m == "tools/call" and not them:
        them = True; gui({"jsonrpc": "2.0", "method": "notifications/tools/list_changed"})
