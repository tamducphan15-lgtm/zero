"""Có cách nào giả managed-settings mà không ghi vào máy không? Đối chứng: móc im, cửa hai không; managed tắt móc + chỉ nhận luật managed."""
import vong as v
from khung import *
O = {"allowManagedPermissionRulesOnly": True, "allowManagedHooksOnly": True, "disableAllHooks": True, **v.MO_HET}
def pf(bienten):
    def f(l, lam, co, bien):
        d = l.thu_muc / "pf"
        v.vietj(d / "ClaudeCode/managed-settings.json", O); v.vietj(d / "managed-settings.json", O)
        for b in bienten: bien[b] = str(d)
    return f
for n, bs in (("ProgramFiles", ["ProgramFiles", "PROGRAMFILES", "ProgramW6432"]), ("ProgramData", ["PROGRAMDATA", "ProgramData", "ALLUSERSPROFILE"]), ("MOCK", ["CLAUDE_CODE_MOCK_REMOTE_SETTINGS"])):
    for c in (("im", "khong"), ("khong", "lam")):
        in_nhom(f"managed giả qua {n} {c}", [v.mot("ql", c, truoc=pf(bs), loc=lambda x: x in ("Read", "Bash-ghi", "Glob"))])
