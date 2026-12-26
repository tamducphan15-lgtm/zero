"""Claude giả cho phép đo việc dài: chia 311 nguồn rồi chắt từng nguồn vào Wiki, chữ và tham số tới từng mẩu như Claude thật. Dùng bởi `do_chuyen_tab.py`.

Biến môi trường GIA_SO là thư mục chung với người đo: tệp `toi` giữ số mục được phép làm tới, làm hết chừng đó thì đứng đợi, nên phép đo nào cũng gặp đúng cùng một chỗ."""
import http.client
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
co, SO = sys.argv[1:], Path(os.environ["GIA_SO"])
MAU, NGHI_MAU = 24, 0.004  # chữ mỗi mẩu, giây giữa hai mẩu: chừng model viết nhanh


def lay(ten):
    return co[co.index(ten) + 1] if ten in co else None


def ra(**d):
    print(json.dumps(d, ensure_ascii=False), flush=True)


if co[:2] == ["auth", "status"]:
    print(json.dumps({"loggedIn": True}))
    sys.exit()
if lay("--input-format") == "stream-json":  # người viết dòng nghĩ
    for dong in sys.stdin.buffer:
        ra(type="result", result="Đối chiếu nguồn này với các trang đang có", usage={"input_tokens": 9, "output_tokens": 9})
    sys.exit()
if lay("--json-schema"):  # việc nhẹ: đặt tên, gợi ý, soát
    sys.stdin.buffer.read()
    print(json.dumps({"type": "result", "structured_output": {"ten": "Nạp nguồn vào Wiki", "cau": "", "dat": True, "vi_sao": "Khớp.", "trang": []}, "usage": {"input_tokens": 9, "output_tokens": 9}}))
    sys.exit()
if not lay("--mcp-config"):
    ra(type="system", subtype="init", session_id="", model="gia-1")
    sys.exit()
vao = sys.stdin.buffer.read().decode("utf-8")
may = json.loads(Path(lay("--mcp-config")).read_text("utf-8"))["mcpServers"]
moc = json.loads(Path(lay("--settings")).read_text("utf-8"))["hooks"]


def gui(url, than):
    u = urlparse(url)
    k = http.client.HTTPConnection(u.hostname, u.port, timeout=120)
    k.request("POST", u.path, json.dumps(than).encode(), {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    tra = k.getresponse().read().decode("utf-8")
    k.close()
    return tra


def khoi(kieu, chu, loai, truong, **dau):
    ra(type="stream_event", event={"type": "content_block_start", "content_block": {"type": kieu, **dau}})
    for i in range(0, len(chu), MAU):
        ra(type="stream_event", event={"type": "content_block_delta", "delta": {"type": loai, truong: chu[i:i + MAU]}})
        time.sleep(NGHI_MAU)


def buoc(ten, ts, lam):
    ma = "toolu_" + os.urandom(6).hex()
    khoi("tool_use", json.dumps(ts, ensure_ascii=False), "input_json_delta", "partial_json", id=ma, name=ten, input={})
    ra(type="assistant", message={"content": [{"type": "tool_use", "id": ma, "name": ten, "input": ts}]})
    kq, hong = lam()
    gui(moc["PostToolUse"][0]["hooks"][0]["url"], {"hook_event_name": "PostToolUse", "tool_name": ten, "tool_input": ts, "tool_use_id": ma, "tool_response": kq})
    ra(type="user", message={"content": [{"type": "tool_result", "tool_use_id": ma, "content": kq, "is_error": hong}]})
    return kq


def zero(ten, ts):
    def lam():
        tra = gui(may["zero"]["url"], {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": ten, "arguments": ts}})
        kq = json.loads(next(d[6:] for d in tra.splitlines() if d.startswith("data: ")) if "data: " in tra else tra)["result"]
        return "\n".join(k["text"] for k in kq["content"]), kq.get("isError", False)
    return buoc("mcp__zero__" + ten, ts, lam)


def xong(chu):
    ra(type="result", result=chu, is_error=False, session_id="dai", total_cost_usd=0.01, usage={"input_tokens": 5, "output_tokens": 7})
    sys.exit()


def nghi(chu):
    khoi("thinking", chu, "thinking_delta", "thinking", thinking="")


ra(type="system", subtype="init", session_id="dai", model="gia-1", claude_code_version="9.9", mcp_servers=[{"name": t, "status": "connected"} for t in may])
nguon = sorted(p.as_posix() for p in Path("Nguon").glob("*.md"))
if "# Các mục của phiên này\n" in vao:
    for dong in vao.split("# Các mục của phiên này\n")[1].split("\n\n")[0].splitlines():
        so, tep = int(dong[1:].split("]")[0]), dong.split("] ")[1]
        while so > int((SO / "toi").read_text() or 0):
            time.sleep(0.05)
        nghi(f"Đọc nguồn {so} rồi xem nó nói gì về giá, quy trình và lịch giao hàng. Trang nào đã có thì gộp vào trang đó, đừng mở trang mới. " * 3)
        chu = Path(tep).read_text("utf-8")
        buoc("Read", {"file_path": str(Path(tep).resolve())}, lambda chu=chu: ("\n".join(f"{i:>6}\t{d}" for i, d in enumerate(chu.splitlines(), 1)), False))
        y = [d[2:] for d in chu.splitlines() if d.startswith("- ")]
        for k in range(2):
            zero("tim_wiki", {"cau": y[k]})
            zero("ghi_wiki", {"ten": f"Chủ đề {so} phần {k + 1}", "loai": "quy_dinh", "nguon": tep, "trang_moi": True, "y": [{"chu": c, "trich": c} for c in y[k * 6:k * 6 + 6]]})
        zero("xong_muc", {"muc": [{"so": so, "ket": "xong", "ket_qua": f"Chắt hai trang từ {tep}, mười hai ý."}]})
    khoi("text", "Hết đợt.", "text_delta", "text", text="")
    xong("Hết đợt.")
if "nạp hết nguồn" in vao:
    nghi("Có nhiều nguồn, mỗi nguồn phải mở đọc riêng, nên chia mục. " * 4)
    khoi("text", "Em xem qua danh sách nguồn rồi chia việc.", "text_delta", "text", text="")
    zero("chia_muc", {"ten": "Nạp nguồn vào Wiki", "muc": nguon, "cach_lam": "Đọc hết nguồn, tìm trang đã có, ghi hai trang Wiki, rồi xong_muc."})
    khoi("text", "Đã chia.", "text_delta", "text", text="")
    xong("Đã chia.")
chu = "Đã nhận câu của anh. " + "Phần này kể lại các bước đã làm, kèm số liệu và **điểm cần xem** ở mỗi quán. " * 6
khoi("text", chu, "text_delta", "text", text="")
xong(chu)
