"""Chạy dò một lượt để thấy hình dạng yêu cầu thật."""
import json, sys
from chung import *
l = Luot("do-tham", lambda n, b: [chu("xin chào")])
p = PhienClaude(l, cong_cu=sys.argv[1] if len(sys.argv) > 1 else '""')
r = p.noi("Chào Zero")
p.dong()
print(json.dumps({k: v for k, v in r.items() if k != "_luc"}, ensure_ascii=False)[:1500])
for b, h in zip(l.yeu_cau, l.dau_muc):
    print("== yêu cầu", {k: (v if not isinstance(v, (list, dict)) else "...") for k, v in b.items()}, h)
    for s in b.get("system") or []:
        print("  SYS", json.dumps(s, ensure_ascii=False)[:3000])
    for m in b["messages"]:
        print("  MSG", m["role"], json.dumps(m["content"], ensure_ascii=False)[:3000])
    print("  TOOLS", [t.get("name") for t in b.get("tools", [])])
print("INIT", {k: v for k, v in l.su_kien[0].items()})
print("RA MANG", RA_MANG)
print((l.thu_muc / "stderr.txt").read_text()[:800])
