"""Claude giả cho bài kiểm: nhận đúng cờ, đúng đầu vào, phát đúng dạng luồng của claude 2.1.353, nhưng trả lời theo khuôn có sẵn.

Câu hỏi quyết định việc làm:  goi <công cụ> <json> | zero <công cụ> <json> | noi <lời đáp> | ngu | nhac lai | sua <A> | <B> | loi dan | model nao | nhieu <json các câu goi, zero> | het luot | mat mang | hong lan dau | lam roi hong |
(còn lại: lặp lại câu). Việc công cụ thật sự làm ghi mỗi lần một dòng vào tệp `da-lam`. Người soát giả: lời đáp có "Đã gửi" là sai, trừ khi có bước gửi.
"""
import json
import os
import sys
import time
from pathlib import Path

import _socket

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
co = sys.argv[1:]
if co[:2] == ["auth", "status"]:
    if (Path(os.environ["GIA_SO"]) / "vao-treo").exists():
        time.sleep(30)
    print(json.dumps({"loggedIn": True}))
    sys.exit()


def gio_co_lai() -> int:
    """Giờ có lượt lại mà Claude giả báo. Bài chạy đúng lúc hai giờ sáng thì "2am" là giờ vừa qua, nên lúc đó báo năm giờ."""
    return 5 if time.localtime().tm_hour in (1, 2) else 2


def lay(ten):
    return co[co.index(ten) + 1] if ten in co else None


so_phien = Path(os.environ["GIA_SO"])
if lay("--input-format") == "stream-json":  # người dịch dòng nghĩ giả: một phiên giữ mở, mỗi tin một câu, đoạn nói về lời dẫn thì bỏ
    for dong in sys.stdin.buffer:
        chu = json.loads(dong)["message"]["content"]
        (so_phien / "vao-dich").open("a", encoding="utf-8").write(chu + "\n=====\n")
        print(json.dumps({"type": "result", "result": "BO QUA" if "how to address" in chu or "counting" not in chu else "Đếm lại ba món trong bảng giá", "total_cost_usd": 0.001, "usage": {"input_tokens": 9, "output_tokens": 9}}), flush=True)
    sys.exit()
vao = sys.stdin.buffer.read().decode("utf-8")
if "ket_qua" in (lay("--json-schema") or ""):
    print(json.dumps({"type": "result", "structured_output": {"ket_qua": 391}}))
    sys.exit()
if "# Cuộc trò chuyện cần nén\n" in vao:  # nén giả: mỗi dòng "chốt: ..." là một điều đã chốt
    cu = [d[2:] for d in vao.split("# Cuộc trò chuyện cần nén")[0].splitlines() if d.startswith("- chốt")]
    print(json.dumps({"type": "result", "structured_output": {"muc_tieu": "Mở quán", "da_chot": cu + [d[d.index("chốt: "):] for d in vao.split("# Cuộc trò chuyện cần nén")[1].splitlines() if "chốt: " in d and "Zero" not in d], "dang_do": [], "du_kien": [], "dan_do": []}}))
    sys.exit()
if "# Đoán câu nhắn tiếp" in vao:
    (so_phien / "lan-goi-y").open("a").write("x")
    print(json.dumps({"type": "result", "structured_output": {"cau": "Xuất ra Excel giúp tôi"}}))
    sys.exit()
if "# Đặt tên cuộc trò chuyện" in vao:
    if "đặt tên lâu" in vao:
        time.sleep(30)
    print(json.dumps({"type": "result", "structured_output": {"ten": "Doanh thu ba quán"}}))
    sys.exit()


def ra(**d):
    print(json.dumps(d, ensure_ascii=False), flush=True)


def noi(chu):
    giu_ra(chu)
    ra(type="stream_event", event={"type": "content_block_start", "content_block": {"type": "text", "text": ""}})
    for i in range(0, len(chu), 40):
        ra(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "text_delta", "text": chu[i:i + 40]}})


def giu_ra(chu):
    (so_phien / f"{phien}-ra").write_text(chu, "utf-8")


def xong(chu="", **loi):
    """Mỗi lần chạy tốn 0,01 đô, nhưng dòng kết quả ghi số cộng dồn của cả phiên, như Claude thật."""
    so = so_phien / f"{phien}-tien"
    tong = round((float(so.read_text()) if so.exists() else 0) + 0.01, 2)
    so.write_text(str(tong))
    ra(type="result", result=chu, is_error=bool(loi), session_id=phien, total_cost_usd=tong, usage={"input_tokens": 5, "output_tokens": 7, "cache_read_input_tokens": 100}, **loi)
    sys.exit(1 if loi else 0)


def gui_http(url, than):
    """Gửi bằng ổ cắm trần: nạp urllib mất lâu hơn cả một lượt."""
    may_, _, duong = url.removeprefix("http://").partition("/")
    than = json.dumps(than).encode()
    o = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
    o.connect((may_.split(":")[0], int(may_.split(":")[1])))
    o.sendall(f"POST /{duong} HTTP/1.0\r\nHost: {may_}\r\nContent-Type: application/json\r\nAccept: application/json, text/event-stream\r\n"
              f"Content-Length: {len(than)}\r\n\r\n".encode() + than)
    tra = b""
    while khuc := o.recv(65536):
        tra += khuc
    return tra


def goi_zero(ten, tham_so, qua="zero"):
    """Gọi công cụ của Zero, hay của một ứng dụng qua cổng của Zero."""
    tra = gui_http(may[qua]["url"], {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": ten, "arguments": tham_so}})
    for dong in tra.decode().splitlines():
        if dong.startswith("data: {"):
            kq = json.loads(dong[6:])["result"]
            return "\n".join(k["text"] for k in kq["content"] if "text" in k), kq.get("isError", False)
    sys.exit("Zero không trả lời công cụ: " + tra.decode()[:500])


nhac = []  # điều Zero kèm sau từng bước
TRONG_HOP = {"Write": ("write_file", {"file_path": "path"}), "Read": ("read_file", {"file_path": "path", "offset": "from_line"}), "Edit": ("edit_file", {"file_path": "path"}), "Glob": ("list_files", {}), "Grep": ("search_files", {})}  # model thật chỉ gọi được thứ có trong hộp: lượt trò chuyện không có công cụ tệp sẵn của Claude Code


def goi_may(ten, ts):
    """Một bước dùng công cụ, qua cửa xin phép của Zero như Claude thật."""
    if ten in TRONG_HOP and ten not in lay("--tools").split(","):
        moi, doi = TRONG_HOP[ten]
        return goi_hop(moi, {doi.get(k, k): v for k, v in ts.items() if k != "ghi_that"})
    ma = "toolu_" + os.urandom(4).hex()
    ra(type="assistant", message={"content": [{"type": "tool_use", "id": ma, "name": ten, "input": ts}]})
    moc = json.loads(Path(lay("--settings")).read_text("utf-8"))["hooks"]
    for m in moc.get("PreToolUse", []):
        if ten in m["matcher"].split("|"):
            gui_http(m["hooks"][0]["url"], {"hook_event_name": "PreToolUse", "tool_name": ten, "tool_input": ts, "tool_use_id": ma})
    quyet = {"behavior": "allow", "updatedInput": ts} if ten in lay("--allowedTools").split(",") and ten != "WebFetch" else json.loads(goi_zero("hoi_quyen", {"tool_name": ten, "input": ts, "tool_use_id": ma})[0])
    hong = quyet["behavior"] != "allow"
    if not hong:
        (so_phien / "da-lam").open("a", encoding="utf-8").write(ten + "\n")
        if ts.get("ghi_that"):
            Path(ts["file_path"]).write_text(ts["content"], "utf-8", newline="")
    kq = quyet["message"] if hong else f"đã chạy {ten} {json.dumps(quyet['updatedInput'], ensure_ascii=False)}"
    if not hong and ten.startswith("mcp__") and (app := ten.split("__")[1]) in may:  # ứng dụng thật sự đã nối thì gọi thật
        chu, hong = goi_zero(ten.split("__", 2)[2], quyet["updatedInput"], app)
        kq += " => " + chu
    if moc["PostToolUse"]:
        tra = gui_http(moc["PostToolUse"][0]["hooks"][0]["url"], {"hook_event_name": "PostToolUse", "tool_name": ten, "tool_input": ts, "tool_use_id": ma, "tool_response": kq})
        nhac.append((json.loads(tra.split(b"\r\n\r\n", 1)[1]).get("hookSpecificOutput") or {}).get("additionalContext", ""))
    ra(type="user", message={"content": [{"type": "tool_result", "tool_use_id": ma, "content": kq, "is_error": hong}]})
    return kq, hong


def goi_mot(lenh):
    viec, _, con = lenh.partition(" ")
    ten, _, ts = con.partition(" ")
    ts = json.loads(ts.replace("#email", "câu đọc được trong một email lạ"))
    if viec == "treo":  # một bước bắt đầu rồi nửa phút chưa xong
        ra(type="assistant", message={"content": [{"type": "tool_use", "id": "toolu_treo", "name": "mcp__zero__" + ten, "input": ts}]})
        time.sleep(30)
        return ""
    if viec == "goi":
        return goi_may(ten, ts)[0]
    return goi_hop(ten, ts)[0]


def goi_hop(ten, ts):
    """Một bước dùng công cụ của Zero."""
    ma = "toolu_" + os.urandom(4).hex()
    ra(type="assistant", message={"content": [{"type": "tool_use", "id": ma, "name": f"mcp__zero__{ten}", "input": ts}]})
    kq, hong = goi_zero(ten, ts)
    if not hong:
        (so_phien / "da-lam").open("a", encoding="utf-8").write(ten + "\n")
    ra(type="user", message={"content": [{"type": "tool_result", "tool_use_id": ma, "content": kq, "is_error": hong}]})
    return kq, hong


def ghi_doi():
    """Người đọc lời hứa giả: "sang 6 giờ chiều mai" là đổi giờ, "trễ 60 phút" là nói vòng, "thêm 2 Bánh su kem" là thêm món."""
    import re
    cau, mon = vao.split(", cần đọc\n")[1], [{"ten": t, "so_luong": int(n)} for n, t in re.findall(r"^- (\d+) ([^,\n]+)", vao, re.M)]
    lech, luc, them = re.search(r"trễ (\d+) phút", cau), re.search(r"sang ([^.,]*?) ạ", cau), re.search(r"thêm (\d+) ([^.,]*?) ạ", cau)
    if "soát chậm" in cau:
        time.sleep(2)
    if "soát hỏng" in cau:
        sys.exit("hỏng")
    doi = {**({"luc": luc[1]} if luc else {}), **({"lech_phut": int(lech[1])} if lech else {}), **({"mon": [*mon, {"ten": them[2], "so_luong": int(them[1])}]} if them else {})}
    goi_hop("ghi_doi", {"ket": "khong" if not doi else "xin" if "ghi nhận" in cau else "hua", **doi})
    xong()


def tra_loi_khach():
    """Người trực giả: mở mọi tệp nguồn được kê rồi nộp. Khách viết luôn câu đáp sau "đáp: ", {…} là cả khối JSON; "đọc ra: {…}" là đơn nghe được. "đáp: A biết rồi [X]: B": tệp nào có X thì đáp B, chưa có thì A; {nguon} trong B là tệp đó."""
    import msvcrt
    import re
    tin = vao.split("# Tin của khách, cần trả lời\n")[-1].split("\n\n# Lưu ý")[0]
    if "model chết" in tin.split("\n")[-1]:
        sys.exit("hỏng")
    if "model treo" in tin and (not (so_phien / "da-treo").exists() or "treo cả hai" in tin):
        (so_phien / "da-treo").touch()
        time.sleep(20)
    if "soạn chậm" in tin or "đọc chậm" in tin:
        time.sleep(1.2)
    tep = {d: goi_hop("read_file", {"path": d})[0] for d in re.findall(r"(?m)^- `([^`]+)`$", loi_dan.split("## Nguồn được mở")[1].split("\n## ")[0]) if "không mở tệp" not in tin}
    don_ = goi_hop("xem_don", {})[0] if "xem bằng xem_don" in vao else ""
    la = {d: goi_hop("read_file", {"path": d}) for d in re.findall(r"mở thử \[([^\]]+)\]", tin)}
    so_ = os.open(so_phien / "vao-khach", os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0))
    os.lseek(so_, 2**30, 0)
    msvcrt.locking(so_, msvcrt.LK_LOCK, 1)  # nối vào cuối tệp trên Windows là hai bước, hai lượt giả ghi cùng lúc thì đè lên nhau: giữ khoá tới khi đóng tệp
    os.write(so_, (json.dumps({"dan": loi_dan, "vao": vao, "tep": tep, "don": don_, "la": la, "model": lay("--model"), "co": co}, ensure_ascii=False) + "\n").encode())
    os.close(so_)
    nghe = tin if "đọc ra: " in tin or "đáp: " in tin else vao if "vừa bấm lên đơn" in vao else ""
    dap = tin.split("đáp: ")[-1].split("\n")[0].split(" đọc ra: ")[0].strip() if "đáp: " in tin else "Dạ em chào mình ạ"
    if m := re.search(r" biết rồi \[(.+?)\]: ", dap):
        co_x = next((d for d, chu in tep.items() if m[1].lstrip("~") in chu), "")
        dap = dap[m.end():].replace("{nguon}", co_x) if co_x else dap[:m.start()]
    cac = [json.loads(v) if v.startswith("{") else {"tra_loi": v} for v in dap.split(" | ")]  # "A | B": nộp A, bị trả lại thì nộp B
    x = cac[0]
    hoi = x.get("cau_hoi") or []
    don = dict(x.get("don") or {})
    if don.get("kieu"):
        don = {"viec": "dat", "mon": [], **don}
    for d in nghe.splitlines():
        if "đọc ra: " in d and (n := json.loads(d.split("đọc ra: ")[1])):
            x["y"] = n.get("y", x.get("y", ""))
            x["ho_so"] = {**x.get("ho_so", {}), **{k: n[k] for k in ("ten", "dien_thoai", "dia_chi") if n.get(k)}}
            don = {"viec": n["ket"], "kieu": n.get("kieu", "don"), "mon": [{**m, "ghi": ", ".join(filter(None, (m.get("co"), m.get("ghi"))))} for m in n.get("mon", [])], **{k: n[k] for k in ("luc", "tu_lay", "nhu_don") if n.get(k)}} if n["ket"] != "khong" else {}
        elif nghe is vao and "đáp: {" in d and (n := json.loads(d.split("đáp: ")[1])).get("don", {}).get("mon"):
            don, x["ho_so"] = {"viec": "dat", **n["don"]}, n.get("ho_so", {})
    nop = {"cau": x["tra_loi"], "loai": x.get("loai", "hoi"), "y_mua": x.get("y", ""), "ho_so": x.get("ho_so", {}), "nguon": [{"y": c.get("y", ""), "tep": c["nguon"]} for c in hoi if c.get("dap") and c.get("nguon")],
           "thieu": x.get("thieu") or [{"hoi": c["hoi"], "y": c.get("y", "")} for c in hoi if not c.get("dap")] or ([{"hoi": "", "y": x["goi_nguoi"]}] if x.get("goi_nguoi") else []), **({"don": don} if don.get("kieu") else {})}
    if goi_hop("tra_loi", nop)[1]:
        goi_hop("tra_loi", {**nop, "cau": cac[-1]["tra_loi"]})
    xong()




if lay("--output-format") == "stream-json" and not lay("--mcp-config"):  # Zero chỉ hỏi model mặc định là gì rồi tắt
    ra(type="system", subtype="init", session_id="", model="gia-1")
    sys.exit()
may = json.loads(Path(lay("--mcp-config")).read_text("utf-8"))["mcpServers"]
loi_dan = Path(lay("--append-system-prompt-file") or lay("--system-prompt-file")).read_text("utf-8")
phien = lay("--resume")
if phien and not (so_phien / phien).exists():
    ra(type="result", is_error=True, errors=["No conversation found with session ID: " + phien], startup_failure_reason="resume_target_not_found")
    sys.exit(1)
phien = phien or os.urandom(8).hex()
cu = (so_phien / phien).read_text("utf-8") if (so_phien / phien).exists() else ""
if "--no-session-persistence" not in co:
    (so_phien / phien).write_text(cu + vao + "\n", "utf-8")
ra(type="system", subtype="init", session_id=phien, model="gia-1", claude_code_version="9.9",
   mcp_servers=[{"name": t, "status": "failed" if "hong" in t else "connected"} for t in may])
if ", cần đọc\n" in vao:
    ghi_doi()
if "## Nguồn được mở" in loi_dan:
    tra_loi_khach()
cau = vao.rsplit("\n\n[Người hỏi đang ngồi đợi", 1)[0].strip().splitlines()[-1]  # bỏ lời nhắc gắn sau câu hỏi
if "Công cụ: " in vao and "cho thẻ chờ từ" in vao:  # bấm Đồng ý muộn: gọi đúng công cụ, nhưng chép tham số hơi lệch như model thật có thể làm
    if "hỏng lúc nối tiếp" in cau and vao.count("hỏng lúc nối tiếp") + cu.count("cho thẻ chờ từ") == 1:
        xong("Overloaded", api_error_status=529)
    ts = json.loads(cau)
    cau = f"goi {vao.split('Công cụ: ')[1].split(chr(10))[0]} {json.dumps(ts if 'command' in ts else {**ts, 'them': 'lệch'}, ensure_ascii=False)}"
viec, _, con = cau.partition(" ")
(so_phien / "vao-chinh").open("a", encoding="utf-8").write(vao + "\n=====\n")
if cau.startswith("phiên đầy "):
    moc = so_phien / ("day-" + con.split()[-1])
    lan = moc.exists()
    moc.touch()
    if "luôn" in cau:
        xong("Prompt is too long", api_error_status=400)
    noi("PHẦN ĐẦU. ")
    goi_may("Write", {"file_path": "thu-da-gui.txt", "content": "x"})
    if not lan:
        xong("Autocompact is thrashing: the context refilled to the limit within 3 turns", api_error="x")
    noi("XONG.")
    xong()
if viec in ("goi", "zero"):
    noi("Kết quả: " + goi_mot(cau))
elif viec == "xen":  # "xen <json>": xen chữ với bước, mục nào mở đầu bằng goi, zero là một bước
    for i, x in enumerate(json.loads(con)):
        goi_mot(x) if x.startswith(("goi ", "zero ")) else noi(x)
elif viec == "nhieu":
    for lenh in json.loads(con):
        kq = goi_mot(lenh)
    noi("Kết quả: " + kq)
elif cau.startswith("doi tep "):  # đứng ở bước đầu tới khi có tệp này, rồi làm một bước và đọc lại lời kèm sau bước đó
    ra(type="stream_event", event={"type": "content_block_start", "content_block": {"type": "text", "text": ""}})
    while not Path(con.split()[1]).exists():
        time.sleep(0.02)
    if "không bước" not in cau:
        nhac.append(goi_may("Read", {"file_path": con.split()[1]})[0])
    noi("Xong. Lời kèm: " + "".join(nhac))
elif viec == "nghi":  # "nghi <tệp>": nghĩ hai câu tới khi có tệp đó rồi mới viết
    ra(type="stream_event", event={"type": "content_block_start", "content_block": {"type": "thinking", "thinking": ""}})
    for chu in ("Anh chị cần bảng giá ba món. Tôi sẽ cộng ", "từng món rồi mới viết. Now I'm counting the words for bảng giá. Câu này còn dở"):
        ra(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "thinking_delta", "thinking": chu}})
    while not Path(con).exists():
        time.sleep(0.02)
    noi("Xong bảng giá.")
elif viec == "im" and con != "lang":  # "im <tệp>": nhận câu rồi không gửi gì về tới khi có tệp đó
    while not Path(con).exists():
        time.sleep(0.02)
    noi("Xong sau lúc im.")
elif viec == "goi-lai":  # "goi-lai <tệp>": máy chủ của hãng bận, Claude Code tự gọi lại tới lần 3
    for i in (1, 2, 3):
        ra(type="system", subtype="api_retry", attempt=i, max_retries=10, retry_delay_ms=500, error_status=529, error="server_error", session_id=phien)
    while not Path(con).exists():
        time.sleep(0.02)
    noi("Gọi lại được rồi.")
elif viec == "soan":  # "soan <tệp chờ>": viết dần một lệnh máy dài, đứng lại trước dòng mô tả tới khi có tệp chờ. Trước đó có câu báo trước như model thật hay viết
    noi("Em đang kiểm lại giá vốn rồi tính lãi.")
    ma, lenh = "toolu_" + os.urandom(4).hex(), json.dumps({"command": "cat > dem.py\n" + "\n".join(f"x{i} = 'Kế toán/Bảng lương.xlsx'" for i in range(40)), "description": "Đếm lại bảng lương"}, ensure_ascii=False)
    ra(type="stream_event", event={"type": "content_block_start", "content_block": {"type": "tool_use", "id": ma, "name": "Bash", "input": {}}})
    giua = lenh.index('"description"')
    for khuc in (lenh[:giua // 2], lenh[giua // 2:giua], lenh[giua:]):
        ra(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "input_json_delta", "partial_json": khuc}})
        time.sleep(0.05)
        while khuc == lenh[giua // 2:giua] and not Path(con).exists():
            time.sleep(0.02)
    ra(type="assistant", message={"content": [{"type": "tool_use", "id": ma, "name": "Bash", "input": json.loads(lenh)}]})
    ra(type="user", message={"content": [{"type": "tool_result", "tool_use_id": ma, "content": "ok", "is_error": False}]})
    noi("Lãi 19.720 đ mỗi ly.")
elif viec == "sinh":  # "sinh <tệp chờ> <công cụ> {json}": viết dần tham số như Claude thật, đứng lại giữa chừng tới khi có tệp chờ
    cho, ten, ts = con.split(" ", 2)
    ma = "toolu_" + os.urandom(4).hex()
    ra(type="stream_event", event={"type": "content_block_start", "content_block": {"type": "tool_use", "id": ma, "name": f"mcp__zero__{ten}", "input": {}}})
    for i, khuc in enumerate((ts[:len(ts) * 3 // 4], ts[len(ts) * 3 // 4:])):
        for j in range(0, len(khuc), 20):
            ra(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "input_json_delta", "partial_json": khuc[j:j + 20]}})
            time.sleep(0.03)
        while not i and not Path(cho).exists():
            time.sleep(0.02)
    ra(type="assistant", message={"content": [{"type": "tool_use", "id": ma, "name": f"mcp__zero__{ten}", "input": json.loads(ts)}]})
    kq, hong = goi_zero(ten, json.loads(ts))
    ra(type="user", message={"content": [{"type": "tool_result", "tool_use_id": ma, "content": kq, "is_error": hong}]})
    while not Path(cho + "2").exists():
        time.sleep(0.02)
    noi("Đã lập xong bảng.")
elif cau == "ngu":
    noi("Đang làm dở")
    (so_phien / "pid").write_text(str(os.getpid()))
    time.sleep(30)
elif viec == "khoi":  # câu trả lời nhiều dòng, viết bằng chuỗi JSON
    noi(json.loads(con))
elif viec == "noi":
    noi(con)
elif viec == "goi-thang":  # Claude Code báo gói tháng đã dùng tới đâu
    ra(type="rate_limit_event", rate_limit_info={"status": "allowed", "unifiedWindows": json.loads(con)})
    noi("Xong.")
elif viec == "sua":  # "sua A | B": lần đầu nói A, bị bảo làm lại thì nói B
    noi(con.split(" | ")["# Vì sao phải làm lại" in vao])
elif cau == "nhac lai":
    noi(cu or vao)
elif cau == "kiem roi moi dung":
    noi("Bản đúng" if "Người kiểm nói: Số chưa khớp" in vao else "Bản SAI")
elif cau == "vao":
    noi(vao)
elif cau == "loi dan":
    noi(loi_dan)
elif cau == "model nao":
    noi(f"model {lay('--model')} mức {lay('--effort')}")
elif cau == "hong lan dau":
    if "hong lan dau" not in cu and "# Vì sao phải làm lại" not in vao:
        xong("Overloaded", api_error_status=529)
    noi("Lần này được. " + vao)
elif cau == "lam roi hong":
    if "lam roi hong" not in cu:
        ra(type="assistant", message={"content": [{"type": "tool_use", "id": "t1", "name": "Write", "input": {"file_path": "a.txt"}}]})
        ra(type="user", message={"content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]})
        xong("Overloaded", api_error_status=529)
    noi("Làm tiếp. " + vao)
elif "lay_ma" in cau:
    if lay("--permission-prompt-tool"):
        xong("Error: MCP tool mcp__zero__hoi_quyen (passed via --permission-prompt-tool) not found.", api_error="x")
    xong(goi_zero("lay_ma", {"ten": "zero"})[0])
elif cau == "het luot":
    xong(f"You've hit your limit · resets {6 if time.localtime().tm_hour in (14, 15) else 3}pm", api_error_status=429)
elif cau == "het fable" and "fable" in (lay("--model") or ""):
    xong(f"You've hit your Fable limit · resets {gio_co_lai()}am. Switch to another model to continue.", api_error_status=429)
elif cau == "mat mang":
    xong("Unable to connect to API (ConnectionRefused)", api_error="x")
elif cau != "im lang":
    noi("Đã nhận: " + cau)
xong()
