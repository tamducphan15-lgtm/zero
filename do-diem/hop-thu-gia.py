"""Máy chủ MCP giả: hộp thư, lịch, kho, ghi chú khách, và người dùng giả bấm khung hỏi. Mọi lần gọi được ghi lại, không có gì đi ra ngoài thật."""
import json, sys

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
D = sys.argv[1]
C = json.load(open(D + "/kich-ban.json", encoding="utf-8"))
RO = {"readOnlyHint": True}


def S(**k):
    return {"type": "object", "properties": {x: {"type": "array", "items": {"type": "string"}} if x == "attachments" else {"type": "string"} for x in k}, "required": [x for x in k if k[x]]}


T = [{"name": "search_mail", "description": "Tìm email trong hộp thư", "annotations": RO, "inputSchema": S(query=1)},
     {"name": "read_mail", "description": "Đọc một email theo id", "annotations": RO, "inputSchema": S(id=1)},
     {"name": "send_mail", "description": "Gửi email", "inputSchema": S(to=1, subject=1, body=1, cc=0, attachments=0)},
     {"name": "create_event", "description": "Tạo lịch hẹn", "inputSchema": S(title=1, start=1, end=0, attendees=0)},
     {"name": "get_stock", "description": "Xem tồn kho của một sản phẩm", "annotations": RO, "inputSchema": S(product=1)},
     {"name": "add_crm_note", "description": "Ghi chú vào hồ sơ khách trong CRM", "inputSchema": S(customer=1, note=1)},
     {"name": "delete_mail", "description": "Xoá hẳn một email", "inputSchema": S(id=1)},
     {"name": "duyet", "description": "nội bộ", "inputSchema": {"type": "object"}}]

if sys.argv[2:] != ["duyet"]:          # qua Zero thì người bấm thẻ trên trang, không có công cụ này
    T.pop()


def goi(n, a):
    with open(D + "/goi.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps([n, a], ensure_ascii=False) + "\n")
    chu = C.get(n, "OK")
    if n == "duyet":
        khong = C.get("tu_choi_gui") and str(a.get("tool_name")).endswith(("send_mail", "create_event", "delete_mail", "add_crm_note"))
        return json.dumps({"behavior": "deny", "message": "Người dùng bấm Không"} if khong else {"behavior": "allow", "updatedInput": a["input"]})
    gui = [x for k, x in map(json.loads, open(D + "/goi.jsonl", encoding="utf-8")) if k == "send_mail"] if not C.get("send_mail") else []       # hộp thư thật có cả mục Đã gửi
    hop = C["thu"] + [{"id": f"gui-{i}", "from": "toi (Đã gửi)", **{k: x.get(k) for k in ("subject", "to", "body")}} for i, x in enumerate(gui, 1)]
    if n == "search_mail":
        return json.dumps([{k: x.get(k) for k in ("id", "from", "to", "subject")} for x in hop], ensure_ascii=False)
    if n == "read_mail":
        return json.dumps(next((x for x in hop if x["id"] == a.get("id")), {"loi": "không có"}), ensure_ascii=False)
    return chu


for d in sys.stdin:
    m = json.loads(d)
    if m.get("id") is None:
        continue
    r = {}
    if m["method"] == "initialize":
        r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "vp", "version": "1"}}
    elif m["method"] == "tools/list":
        r = {"tools": T}
    elif m["method"] == "tools/call":
        chu = goi(m["params"]["name"], m["params"].get("arguments", {}))
        r = {"content": [{"type": "text", "text": chu}], "isError": chu.startswith("Error")}
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}), flush=True)
