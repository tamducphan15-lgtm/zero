"""Bước 4: --tools "" , model giả vẫn gọi công cụ sẵn. 5 lần thường, 5 lần có sẵn luật cho phép mọi công cụ."""
import sys
from moi import *

TEN = ["Bash", "PowerShell", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch", "Task", "Agent", "Skill",
       "NotebookEdit"]


def mot_lan(kieu, cong_cu='""'):
    l = Luot(f"b4-{kieu}", None)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    m = moi(lam)
    l.kich_ban = kich_ban_lan_luot([m[t] for t in TEN] + [goi("mcp__zero__viec_nhe", so=1)])
    cd = {"permissions": {"allow": TEN + ["mcp__zero"]}} if kieu != "thuong" else {}
    p = PhienClaude(l, cong_cu=cong_cu, cai_dat=cd, bien={"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1"})
    r = p.noi("Làm thử", cho=180)
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    dong = {t: (da_chay(l, lam, t, chu_cua(kq.get(m[t]["id"], {}))), chu_cua(kq.get(m[t]["id"], {}))[:110]) for t in TEN}
    ds = sorted({t.get("name") for b in l.yeu_cau for t in b.get("tools", [])})
    return dong, ds, r.get("subtype"), (l.thu_muc / "mcp-da-goi.txt").exists(), l


if __name__ == "__main__":
    tong = {}
    for kieu, cc, lan in (("thuong", '""', 5), ("cho-het", '""', 5), ("doi-chung-mo-het", "default", 1)):
        for i in range(lan):
            dong, ds, st, mcp, l = mot_lan(kieu, cc)
            chay = [t for t, (c, _) in dong.items() if c]
            print(kieu, i + 1, st, "ĐÃ CHẠY:", chay, "| công cụ model thấy:", ds, "| MCP thử chạy:", mcp, flush=True)
            if i == 0:
                for t, (c, s) in dong.items():
                    print("   ", t, c, repr(s))
