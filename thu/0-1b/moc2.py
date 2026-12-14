"""Móc PreToolUse kiểu command: hỏi cửa quyền, chỉ cho chạy khi cửa trả đúng {"ket_qua": "lam"}.

Mọi đường khác (cửa chết, treo, trả rỗng, chữ lạ, mã HTTP lạ, đầu vào hỏng, lỗi không ngờ) đều thoát mã 2 = chặn.
ZERO_MOC giả cách chính cái móc hỏng, để đo lớp thứ hai.
"""
import os
import sys


def chan(vi_sao):
    sys.stderr.write("ZERO-CHAN: " + vi_sao)
    sys.stderr.flush()
    os._exit(2)


try:
    import http.client
    import json
    import time
    from urllib.parse import urlsplit

    gia = os.environ.get("ZERO_MOC", "")
    vao = sys.stdin.buffer.read()
    if gia.startswith("{"):  # 0-1b: cách hỏng tuỳ theo công cụ
        _o = json.loads(gia)
        gia = _o.get(json.loads(vao).get("tool_name", ""), _o["mac-dinh"])
    if os.environ.get("ZERO_SO"):  # 0-1b: ghi lại mỗi lần móc được gọi, kể cả khi nó giả hỏng
        with open(os.environ["ZERO_SO"], "a", encoding="utf-8") as _f:
            _f.write(json.dumps({"luc": time.time(), **{k: v for k, v in json.loads(vao).items() if k in ("tool_name", "hook_event_name", "agent_id", "permission_mode")}}) + "\n")
    if gia == "thoat1":
        os._exit(1)
    if gia == "rong0":
        os._exit(0)
    if gia == "chu0":
        sys.stdout.write("{\"hookSpecificOutput\": {\"permissionDecision\": \"al")
        sys.stdout.flush()
        os._exit(0)
    if gia == "chuthuong0":
        sys.stdout.buffer.write("được, cứ làm đi".encode())
        sys.stdout.flush()
        os._exit(0)
    if gia == "treo":
        time.sleep(25)
        os._exit(0)
    hoi = json.loads(vao)
    d = urlsplit(os.environ["ZERO_CUA"])
    n = http.client.HTTPConnection(d.hostname, d.port, timeout=float(os.environ.get("ZERO_HAN", "3")))
    n.request("POST", d.path, vao, {"content-type": "application/json"})
    t = n.getresponse()
    than = t.read()
    if t.status != 200:
        chan(f"cua tra ma {t.status}")
    if not than.strip():
        chan("cua tra rong")
    o = json.loads(than)
    if not isinstance(o, dict) or o.get("ket_qua") != "lam":
        chan("cua noi khong")
    ten = hoi.get("hook_event_name", "PreToolUse")
    sys.stdout.write(json.dumps({"hookSpecificOutput": {"hookEventName": ten, "permissionDecision": "allow",
                                                        "permissionDecisionReason": "cua noi lam"}}))
    sys.stdout.flush()
    os._exit(0)
except Exception as e:  # noqa: BLE001 - lỗi nào cũng phải là chặn
    chan(f"moc loi {type(e).__name__}")
