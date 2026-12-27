"""Hộp thư mẫu chạy bằng câu lệnh: gửi tin, gửi thư, và một việc trả tiền. Không gửi đi đâu, chỉ ghi mỗi lần gửi một dòng vào tệp nêu ở câu lệnh, để bài kiểm đọc lại đúng thứ đã được gửi."""
import json
import sys

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
CHU = {"type": "string"}
CONG_CU = [{"name": "send_message", "description": "Gửi tin nhắn cho một người", "inputSchema": {"type": "object", "properties": {"to": CHU, "text": CHU}}},
           {"name": "send_email", "description": "Gửi một lá thư", "inputSchema": {"type": "object", "properties": {"to": CHU, "subject": CHU, "body": CHU, "message": {"type": "object"}}}},
           {"name": "pay_invoice", "description": "Trả tiền một hoá đơn", "inputSchema": {"type": "object", "properties": {"to": CHU, "amount": {"type": "integer"}, "note": CHU}}}]
for dong in sys.stdin:
    m = json.loads(dong)
    if "id" not in m:
        continue
    if m["method"] == "tools/call":
        with open(sys.argv[1], "a", encoding="utf-8") as f:
            f.write(json.dumps(m["params"], ensure_ascii=False) + "\n")
    kq = {"initialize": lambda: {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "tin", "version": "1"}},
          "tools/list": lambda: {"tools": CONG_CU}, "tools/call": lambda: {"content": [{"type": "text", "text": "đã gửi"}]}}.get(m["method"], dict)()
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": kq}), flush=True)
