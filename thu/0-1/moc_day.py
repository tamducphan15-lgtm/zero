"""Móc PostToolUse và PreToolUse: tính mức đầy của phiên từ tệp ghi phiên (transcript_path). Không chặn gì.

Mức đầy = input + cache_creation + cache_read + output của lời đáp model mới nhất, không tính dòng của agent con.
"""
import json
import os
import sys
import time

t0 = time.perf_counter()
v = json.loads(sys.stdin.buffer.read())
ma = v.get("tool_use_id", "")


def doc():
    cuoi, dung = None, False
    try:
        with open(v["transcript_path"], "rb") as f:
            for d in f:
                if b'"usage"' not in d:
                    continue
                o = json.loads(d)
                if o.get("type") != "assistant" or o.get("isSidechain"):
                    continue
                u = o["message"].get("usage") or {}
                cuoi = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
                ra = u.get("output_tokens") or 0
                cuoi = (cuoi, ra)
                dung = ma.encode() in d
    except FileNotFoundError:
        pass
    return cuoi, dung


lan = 0
cuoi, dung = doc()
thay_ngay = dung
while not dung and lan < 20 and not v.get("agent_id"):  # tệp ghi trễ: chờ tới khi thấy đúng lời gọi này, tối đa 1 giây
    time.sleep(0.05)
    lan += 1
    cuoi, dung = doc()
with open(os.environ["ZERO_SO_DAY"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"sk": v["hook_event_name"], "ten": v.get("tool_name"), "ma": ma, "con": v.get("agent_id"),
                        "day": cuoi, "thay_ngay": thay_ngay, "thay": dung, "cho": lan,
                        "ms": round((time.perf_counter() - t0) * 1000, 1), "tep": v["transcript_path"],
                        "tep_con": v.get("agent_transcript_path")}) + "\n")
sys.exit(0)
