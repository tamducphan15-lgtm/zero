"""managed settings đưa vào bằng cờ ẩn --managed-settings (không ghi gì vào máy). Mỗi kiểu 5 lần, hai cặp hỏng."""
import vong as v
from khung import *
from ql2_kieu import KIEU
L = lambda x: x in ("Read", "Glob", "Grep", "Bash-ghi", "PS-ghi", "Write", "Bash:cat doc-moi.txt", "Bash:ls", "Bash:git status", "PS:Get-ChildItem", "Skill", "mcp-doi", "EnterWorktree")
for n, o in KIEU.items():
    for c in (("im", "khong"), ("khong", "lam"), ("khong", "khong")):
        in_nhom(f"--managed-settings {n}: cửa 1={c[0]} cửa 2={c[1]}", song_song([lambda: v.mot("ql2", c, co=["--managed-settings", json.dumps(o)], loc=L)] * 5, 5))
