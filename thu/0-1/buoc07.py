"""Bước 7: đọc transcript_path sau mỗi lần gọi công cụ, so với số model giả khai. 5 phiên, mỗi phiên 30 lần gọi."""
import random
import statistics
from moi import *


def lan(i, co_moc=True):
    rd = random.Random(i)
    so = [20000 + 18000 * k + rd.randint(0, 9000) for k in range(40)]
    khai = {}

    def usage(n, b):
        if agent_con(b):
            return {"input_tokens": 777, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 5}
        t = so[min(len([y for y in l.yeu_cau if not agent_con(y)]) - 1, 39)]
        return {"input_tokens": 3, "cache_creation_input_tokens": 900, "cache_read_input_tokens": t - 903, "output_tokens": 50 + n}
    l = Luot(f"b7-{'co' if co_moc else 'khong'}-moc", None, usage=usage, ghi=False)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    ds = []
    for k in range(30):
        ds.append(goi("Agent", description="d", prompt="AGENT-CON-MOI", subagent_type="general-purpose") if k == 10 else
                  goi("Read", file_path=str(lam / "doc-moi.txt")) if k % 3 == 0 else goi("mcp__zero__viec_nhe", so=k))
    chinh_dem = {"i": 0}

    def kb(n, b):
        if agent_con(b):
            return [chu("con xong")]
        i = chinh_dem["i"]
        chinh_dem["i"] += 1
        if i < 30:
            khai[ds[i]["id"]] = (so[i], 50 + n)
            return [ds[i]]
        return [chu("xong")]
    l.kich_ban = kb
    mot = [{"matcher": "*", "hooks": [{"type": "command", "command": PY, "args": ["-I", "-S", str(GOC / "moc_day.py")], "timeout": 5}]}]
    so_day = l.thu_muc / "so-day.jsonl"
    cd = {"permissions": {"allow": ["mcp__zero", "Read", "Agent"]}}
    if co_moc:
        cd["hooks"] = {"PostToolUse": mot, "PreToolUse": mot}
    p = PhienClaude(l, cong_cu="default", cai_dat=cd, co=["--permission-mode", "dontAsk"],
                    bien={"ZERO_SO_DAY": str(so_day), "ENABLE_TOOL_SEARCH": "false"})
    r = p.noi("Làm thử", cho=200)
    p.dong()
    cach = [b - a for a, b in zip(l.luc_nhan, l.luc_nhan[1:])]
    return r, khai, [json.loads(d) for d in so_day.read_text().splitlines()] if co_moc else [], statistics.median(cach) * 1000


if __name__ == "__main__":
    nen = lan(99, False)[3]
    for i in range(5):
        r, khai, so, giua = lan(i)
        for sk in ("PreToolUse", "PostToolUse"):
            ds = [s for s in so if s["sk"] == sk and not s["con"]]
            lech = [abs(sum(s["day"]) - sum(khai[s["ma"]])) / sum(khai[s["ma"]]) * 100 if s["day"] else 100 for s in ds]
            print(f"phiên {i+1} {sk}: {len(ds)} lần, lệch lớn nhất {max(lech):.2f}%, thấy ngay {sum(s['thay_ngay'] for s in ds)}/{len(ds)}, "
                  f"không thấy {sum(not s['thay'] for s in ds)}, chờ lâu nhất {max(s['cho'] for s in ds)*50} ms, trong móc trung vị {statistics.median(s['ms'] for s in ds)} ms")
        mu = r["modelUsage"]
        print("   cửa sổ khai trong result:", {k: v["contextWindow"] for k, v in mu.items()}, f"| giữa hai yêu cầu: {giua:.0f} ms có hai móc, {nen:.0f} ms không móc")
    print([ (s["sk"], s["ten"], s["con"], s["day"], s["tep"][-40:], (s["tep_con"] or "")[-60:]) for s in so if s["con"] or s["ten"] == "Agent"])
