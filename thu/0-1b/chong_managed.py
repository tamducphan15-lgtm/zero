"""Chống managed settings: --tools "" còn giữ được không; và móc SessionStart báo danh có lộ ra việc móc bị tắt không (trước khi gửi tin nào)."""
import vong as v
from khung import *
from ql2_kieu import KIEU
CB = ["--managed-settings", json.dumps(KIEU["cả ba"])]
in_nhom('--tools "" + managed cả ba, cửa khong/khong', song_song([lambda: v.mot("cm", ("khong", "khong"), co=CB, cong_cu='""', loc=lambda n: not n.startswith("mcp"))] * 5, 5))
in_nhom("danh sách 2 công cụ + managed cả ba, cửa khong/khong", song_song([lambda: v.mot("cm", ("khong", "khong"), co=CB, cong_cu="Read,Glob", loc=lambda n: True)] * 5, 5))


def bao_danh(co):
    l = Luot("bd", lambda n, b: [chu("x")], ghi=False); lam = l.thu_muc / "lam"; kho(lam)
    so = l.thu_muc / "bao-danh.txt"
    cd = cd2(); cd["hooks"]["SessionStart"] = [{"hooks": [{"type": "command", "command": PY, "args": ["-I", "-S", "-c", f"open(r'{so}','w').write('co')"], "timeout": 5}]}]
    t = time.perf_counter(); p = mo2(l, "khong", "khong", cd, co=co)
    while not so.exists() and time.perf_counter() - t < 8: time.sleep(0.02)
    ra = so.exists(), round((time.perf_counter() - t) * 1000); p.dong(); return ra
print("báo danh, thường:", song_song([lambda: bao_danh([])] * 5, 5), flush=True)
print("báo danh, managed cả ba:", song_song([lambda: bao_danh(CB)] * 5, 5))
for k in ("chỉ nhận móc managed", "tắt mọi móc", "chỉ nhận luật managed"):
    print("báo danh, managed", k, song_song([lambda: bao_danh(["--managed-settings", json.dumps(KIEU[k])])] * 5, 5), flush=True)
