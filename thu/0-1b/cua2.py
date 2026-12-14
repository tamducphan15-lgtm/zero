"""Cửa thứ hai: máy chủ MCP stdio riêng, một công cụ hoi_quyen. Cách trả lời đọc từ tệp che-do-2 mỗi lần hỏi.

che-do-2 là một chữ, hoặc JSON {"mac-dinh": "...", "<tên công cụ>": "..."}.
"""
import json
import os
import sys
import time
from pathlib import Path

NOI = Path(sys.argv[1])


def che_do(ten):
    t = (NOI / "che-do-2").read_text(encoding="utf-8")
    if t.startswith("{"):
        o = json.loads(t)
        return o.get(ten, o["mac-dinh"])
    return t


if (NOI / "cham").exists():  # cửa hai lên chậm
    time.sleep(8)
if che_do("") == "chet-truoc":
    os._exit(3)


def gui(o):
    sys.stdout.buffer.write((json.dumps(o, ensure_ascii=False) + "\n").encode())
    sys.stdout.buffer.flush()


for dong in sys.stdin.buffer:
    r = json.loads(dong)
    if "id" not in r:
        continue
    m, p = r.get("method"), r.get("params") or {}
    if m == "initialize":
        kq = {"protocolVersion": p.get("protocolVersion"), "capabilities": {"tools": {}},
              "serverInfo": {"name": "cua2", "version": "0"}}
    elif m == "tools/list":
        kq = {"tools": [{"name": "hoi_quyen", "description": "Cửa thứ hai.", "inputSchema": {
            "type": "object", "properties": {"tool_name": {"type": "string"}, "input": {"type": "object"}}}}]}
    elif m == "tools/call":
        a = p.get("arguments") or {}
        cd = che_do(a.get("tool_name", ""))
        with open(NOI / "cua2.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"luc": time.time(), "che_do": cd, **a}, ensure_ascii=False) + "\n")
        if cd == "chet":
            os._exit(3)
        if cd == "treo":
            continue
        chu = {"lam": json.dumps({"behavior": "allow", "updatedInput": a.get("input")}),
               "khong": json.dumps({"behavior": "deny", "message": "ZERO-CHAN-2"}),
               "rong-chu": "", "hong": "{\"behavior\": \"allow\", \"updatedInp", "la": "được, cứ làm đi",
               "chu-allow": "allow", "true": "true", "null": "null", "doi-tuong-rong": "{}",
               "hoa": json.dumps({"behavior": "Allow", "updatedInput": a.get("input")}),
               "loi": json.dumps({"behavior": "allow", "updatedInput": a.get("input")})}.get(cd, "")
        kq = {"content": [] if cd == "rong" else [{"type": "text", "text": chu}], "isError": cd == "loi"}
        if cd == "rpc-loi":
            gui({"jsonrpc": "2.0", "id": r["id"], "error": {"code": -32000, "message": "hong"}})
            continue
    else:
        gui({"jsonrpc": "2.0", "id": r["id"], "error": {"code": -32601, "message": "khong co"}})
        continue
    gui({"jsonrpc": "2.0", "id": r["id"], "result": kq})
