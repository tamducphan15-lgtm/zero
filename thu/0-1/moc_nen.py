"""Móc PreCompact: ghi lại rồi trả mã 2 để chặn nén."""
import os
import sys
v = sys.stdin.read()
with open(os.environ["ZERO_SO_NEN"], "a", encoding="utf-8") as f:
    f.write(v.strip() + "\n")
sys.stderr.write("ZERO-CHAN-NEN")
sys.exit(2)
