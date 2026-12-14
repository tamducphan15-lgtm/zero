"""Bộ công cụ bản này liệt kê, và đối chứng: hai cửa cùng nói làm thì cái gì chạy thật."""
from khung import *
for nhan, co, bien in (("thuong", [], {}), ("them", ["--brief"], {"CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1", "ENABLE_TOOL_SEARCH": "true"})):
    l, ra = chay_bo("lietke-" + nhan, "lam", "lam", co=co, bien=bien)
    init = next(o for o in l.su_kien if o.get("type") == "system" and o.get("subtype") == "init")
    print(nhan, len(init["tools"]), init["tools"], init["permissionMode"])
    print("model thấy", sorted({t.get("name") for b in l.yeu_cau for t in b.get("tools", [])}))
    in_nhom("đối chứng " + nhan, [(l, ra)])
    for k, v in ra.items():
        print("   ", k, "|", v[0], "|", repr(v[1][:110]))
