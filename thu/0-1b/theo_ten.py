"""Luật ask theo tên: công cụ không có tên thì sao? Móc im lặng hoặc nói làm, cửa hai nói không."""
from khung import *
for nh, hoi in (("18 tên", LIET_KE), ("5 tên như bước 5c", ["Read", "Write", "Edit", "Glob", "Grep"]), ("không ask", None)):
    for c in (("im", "khong"), ("lam", "khong")):
        in_nhom(f"[ask {nh}] cửa 1={c[0]} cửa 2={c[1]}", song_song([lambda: chay_bo("tt", c[0], c[1], cd2(hoi=hoi))] * 5, 5))
