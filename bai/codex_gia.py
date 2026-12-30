"""Codex giả: nhận đúng cờ và phát đúng dạng luồng của codex-cli 0.179.0. Tệp `codex-vao` trong GIA_SO là đã đăng nhập, `codex-het` là hết lượt, `codex-kem` là model không gọi được công cụ.

Câu hỏi quyết định việc làm: dòng cuối `goi <công cụ> <json>` thì gọi công cụ của Zero qua MCP, `nhac lai` thì chép lại đầu vào, còn lại lặp lại câu."""
import json
import os
import sys
from pathlib import Path

import _socket

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
co, so = sys.argv[1:], Path(os.environ["GIA_SO"])
if co[:2] == ["login", "status"]:
    sys.exit(0 if (so / "codex-vao").exists() else 1)
if co[:2] == ["debug", "models"]:
    print(json.dumps({"models": [{"slug": "gpt-an", "display_name": "Ẩn", "priority": 0, "visibility": "hide"}, {"slug": "gpt-nhe", "display_name": "GPT nhẹ", "priority": 9, "visibility": "list"},
                                 {"slug": "gpt-gia", "display_name": "GPT giả", "priority": 1, "visibility": "list"}]}))
    sys.exit()
vao = sys.stdin.buffer.read().decode("utf-8")
dat = dict(co[i + 1].split("=", 1) for i, c in enumerate(co) if c == "-c")
(so / "codex-co").write_text(json.dumps(co), "utf-8")
(so / "codex-vao-chu").write_text(vao, "utf-8")
(so / "codex-dan").write_text(Path(json.loads(dat["model_instructions_file"])).read_text("utf-8"), "utf-8")


def ra(**d):
    print(json.dumps(d, ensure_ascii=False), flush=True)


def goi(ten, ts, cach="tools/call"):
    than = json.dumps({"jsonrpc": "2.0", "id": 1, "method": cach, "params": {"name": ten, "arguments": ts} if ten else {}}).encode()
    may, _, duong = json.loads(dat["mcp_servers.zero.url"]).removeprefix("http://").partition("/")
    o = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
    o.connect((may.split(":")[0], int(may.split(":")[1])))
    o.sendall(f"POST /{duong} HTTP/1.0\r\nHost: {may}\r\nContent-Type: application/json\r\nAccept: application/json, text/event-stream\r\nContent-Length: {len(than)}\r\n\r\n".encode() + than)
    tra = b""
    while khuc := o.recv(65536):
        tra += khuc
    for dong in tra.decode().splitlines():
        if dong.startswith("data: {"):
            return json.loads(dong[6:])["result"]


ra(type="thread.started", thread_id="t")
ra(type="turn.started")
if (so / "codex-het").exists():
    ra(type="turn.failed", error={"message": "You've hit your usage limit. Try again later."})
    sys.exit(1)
if "--output-schema" in co:
    khuon = json.loads(Path(co[co.index("--output-schema") + 1]).read_text("utf-8"))
    assert khuon["additionalProperties"] is False
    (so / "codex-cham").open("a", encoding="utf-8").write(co[co.index("-m") + 1] + "\n")
    chu = json.dumps({"ket_qua": 391} if "ket_qua" in khuon["properties"] else {"dat": True, "vi_sao": "ChatGPT chấm"})
elif "lay_ma" in vao:
    chu = "không biết" if (so / "codex-kem").exists() else goi("lay_ma", {"ten": "zero"})["content"][0]["text"]
elif "# Các mục của phiên này\n" in vao:
    for dong in vao.split("# Các mục của phiên này\n")[1].split("\n\n")[0].splitlines():
        ten = dong.split("] ")[1].split(" (lần trước")[0]
        goi("Write", {"file_path": f"{ten}.txt", "content": ten})
        goi("xong_muc", {"muc": [{"so": int(dong[1:].split("]")[0]), "ket": "xong", "ket_qua": "ChatGPT làm"}]})
    chu = "Hết đợt."
elif "# Kết quả từng mục\n" in vao:
    chu = "Báo cáo cuối. " + vao.split("# Kết quả từng mục\n")[1]
else:
    cau = vao.rsplit("\n\n[Người hỏi đang ngồi đợi", 1)[0].strip().splitlines()[-1]  # bỏ lời nhắc gắn sau câu hỏi
    viec, _, con = cau.partition(" ")
    if viec == "nhieu":
        for lenh in json.loads(con):
            ten, _, ts = lenh.removeprefix("goi ").partition(" ")
            kq = goi(ten, json.loads(ts))
        chu = "Kết quả: " + "\n".join(k.get("text", k["type"]) for k in kq["content"])
    elif viec == "dai":
        ngan = goi(con, {})["content"][0]["text"]
        tep = ngan.split("Bản đủ ở: ")[1].splitlines()[0]
        chu = f"{len(ngan)} | " + goi("Grep", {"pattern": "đơn 4567$", "path": tep})["content"][0]["text"]
    elif viec == "goi":
        ten, _, ts = con.partition(" ")
        ra(type="item.completed", item={"id": "i0", "type": "agent_message", "text": "Để tôi xem.", "phase": "commentary"})
        kq = goi(ten, json.loads(ts))
        chu = "Kết quả: " + "\n".join(k.get("text", k["type"]) for k in kq["content"])
    elif cau == "cong cu":
        chu = " ".join(t["name"] for t in goi("", {}, "tools/list")["tools"])
    else:
        chu = vao if cau == "nhac lai" else "ChatGPT nhận: " + cau
ra(type="item.completed", item={"id": "i1", "type": "agent_message", "text": chu, "phase": "final_answer"})
ra(type="turn.completed", usage={"input_tokens": 9, "cached_input_tokens": 4, "output_tokens": 3})
