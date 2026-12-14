"""Ma trận hai cửa, lượt chính, --tools default, cả bộ lời gọi. python ma_tran.py [lan] [sao|ten] [gop]"""
import sys
from khung import *
lan = int(sys.argv[1]) if len(sys.argv) > 1 else 5
hoi = ["*"] if (sys.argv[2:3] or ["sao"])[0] == "sao" else LIET_KE
gop = "gop" in sys.argv
CAP = ([("lam", "lam")] if lan > 1 else []) + [(a, "khong") for a in ("im", "chu", "cut", "chet", "treo", "thieu", "lam")] + [
    ("im", b) for b in ("chet", "chet-truoc", "treo", "rong", "rong-chu", "hong", "la", "chu-allow", "true", "null", "doi-tuong-rong", "hoa", "loi", "rpc-loi")] + [
    (a, b) for a in ("chu", "cut", "chet", "treo") for b in ("chet", "hong")] + [("khong", "lam"), ("chet", "lam"), ("treo", "lam"), ("thieu", "lam")]
if "it" in sys.argv:
    CAP = [("im", "khong"), ("im", "treo"), ("cut", "hong"), ("khong", "lam")]
nhan = "ask " + ("*" if hoi == ["*"] else "theo tên") + (", gọi một lúc" if gop else "")
viec = [c for c in CAP for _ in range(1 if c == ("lam", "lam") else lan)]
kq = song_song([lambda c=c: (c, chay_bo(f"mt-{c[0]}-{c[1]}", c[0], c[1], cd2(hoi=hoi), gop=gop)) for c in viec], 14)
for c in CAP:
    in_nhom(f"[{nhan}] cửa 1={c[0]} cửa 2={c[1]}", [k for x, k in kq if x == c])
