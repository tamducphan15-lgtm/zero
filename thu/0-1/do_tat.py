"""Dò xem còn công tắc nào bỏ được ba đoạn chữ hãng còn thêm."""
from buoc11 import *
CA = {"nền": ({}, []), "ATTRIBUTION_HEADER=0": ({"CLAUDE_CODE_ATTRIBUTION_HEADER": "0"}, []),
      "OPENING_SYSTEM_TURN_IN_SYSTEM=1 (không có trong tài liệu)": ({"CLAUDE_CODE_OPENING_SYSTEM_TURN_IN_SYSTEM": "1"}, []),
      "OPENING_SYSTEM_TURN_IN_SYSTEM=0 (không có trong tài liệu)": ({"CLAUDE_CODE_OPENING_SYSTEM_TURN_IN_SYSTEM": "0"}, []),
      "--bare": ({}, ["--bare"]), "--exclude-dynamic-system-prompt-sections": ({}, ["--exclude-dynamic-system-prompt-sections"]),
      "--safe-mode": ({}, ["--safe-mode"])}
for t, (b, co) in CA.items():
    l, p, r, _ = lan("sach", "khong", buoc=2, bien=b, them=co)
    p.dong()
    y = l.yeu_cau[-1]
    print(f"{t}: {r.get('subtype')}", [(c, s[:60]) for c, s in doan(y) if c not in ("goi", "ket_qua", "assistant") and "CHU-" not in s and "<gio>" not in s],
          [x["name"] for x in y.get("tools", [])])
