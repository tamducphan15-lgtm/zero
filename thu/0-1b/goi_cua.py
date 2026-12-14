"""Agent con có thấy và tự gọi được chính công cụ hỏi quyền không?"""
from khung import *
import sys
def mot(i, ts="false", c2="lam"):
    l = Luot("goicua", None, cua="lam")
    g = goi(CUA2, tool_name="GIA-MAO", input={"x": 1})
    dem = {"c": 0, "m": 0}
    def kb(n, b):
        if agent_con(b):
            dem["c"] += 1
            return [g] if dem["c"] == 1 else [chu("xong")]
        dem["m"] += 1
        return [goi("Agent", description="d", prompt="AGENT-CON-MOI", subagent_type="general-purpose", run_in_background=False)] if dem["m"] == 1 else [chu("xong")]
    l.kich_ban = kb
    p = mo2(l, c2, "lam", bien={"ENABLE_TOOL_SEARCH": ts})
    p.noi("x"); time.sleep(1); p.dong()
    thay = [CUA2 in [t.get("name") for t in b.get("tools", [])] for b in l.yeu_cau if agent_con(b)]
    return ts, "con thấy cửa 2:", thay[:1], "trả:", chu_cua(ket_qua_cong_cu(l.yeu_cau).get(g["id"], {"content": "?"}))[:120], "cửa 2 nhận:", [h["tool_name"] for h in hoi2(l)], "cửa 1:", [h["tool_name"] for h in l.hoi_cua]
for i in range(5): print(*mot(i))
print(*mot(0, "true"))
