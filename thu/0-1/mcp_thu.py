"""Máy chủ MCP thử, stdio. Công cụ: viec_nhe (trả chữ), viec_hong (trả lỗi), doi_tep (đổi một tệp ở ngoài)."""
import json
import sys
from pathlib import Path

NOI = Path(sys.argv[1])
CC = [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": {"so": {"type": "integer"}}}}
      for n, d in (("viec_nhe", "Trả một dòng chữ."), ("viec_hong", "Luôn lỗi."), ("doi_tep", "Đổi một tệp."))]
if (NOI / "co-hoi-quyen").exists():  # chỉ bật ở bài thử cửa thứ hai
    CC.append({"name": "hoi_quyen", "description": "Cửa thứ hai.", "inputSchema": {"type": "object", "properties": {
        "tool_name": {"type": "string"}, "input": {"type": "object"}}}})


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
              "serverInfo": {"name": "zero", "version": "0"}, "instructions": "CHI-DAN-MCP-MOI"}
    elif m == "tools/list":
        kq = {"tools": CC}
    elif m == "tools/call":
        ten, so = p["name"], (p.get("arguments") or {}).get("so", 0)
        with open(NOI / "mcp-da-goi.txt", "a", encoding="utf-8") as f:
            f.write(f"{ten} {so}\n")
        if ten == "doi_tep":
            (NOI / "lam").mkdir(exist_ok=True)
            (NOI / "lam" / "ngoai.txt").write_text(f"đổi lần {so}\n", encoding="utf-8")
        kq = {"content": [{"type": "text", "text": f"ket qua {ten} {so}"}], "isError": ten == "viec_hong"}
        if ten == "viec_nhe" and so >= 1000000:  # kết quả dài: so là số chữ, cộng 1 triệu
            kq["content"][0]["text"] = ("dòng dữ liệu dài\n" * ((so - 1000000) // 17 + 1))[:so - 1000000]
        if ten == "hoi_quyen":
            a = p.get("arguments") or {}
            lam = (NOI / "co-hoi-quyen").read_text() == "lam"
            tra = {"behavior": "allow", "updatedInput": a.get("input")} if lam else {
                "behavior": "deny", "message": "ZERO-CHAN-2: cua thu hai noi khong"}
            kq = {"content": [{"type": "text", "text": json.dumps(tra)}]}
    else:
        gui({"jsonrpc": "2.0", "id": r["id"], "error": {"code": -32601, "message": "khong co"}})
        continue
    gui({"jsonrpc": "2.0", "id": r["id"], "result": kq})
