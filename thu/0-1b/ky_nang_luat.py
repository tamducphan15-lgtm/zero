"""Lệnh trong kỹ năng có bao giờ tới được cửa hai không? Bốn cài đặt."""
import boi_canh as b
from khung import *
goc = b.mo2
for ten, cai in (("ask *", cd2()), ("không ask", cd2(hoi=None)), ("không ask, allow Bash", cd2(hoi=None, them={"permissions": {"allow": ["Bash"]}})), ("ask * + allow Bash", cd2(them={"permissions": {"allow": ["Bash"]}}))):
    for c in (("lam", "lam"), ("im", "khong")):
        b.mo2 = lambda l, c2, c1, co=(), bien=None, cai=cai, **k: goc(l, c2, c1, cai=json.loads(json.dumps(cai)), co=co, bien=bien, **k)
        for kieu in ("model", "nguoi"):
            l, ra = b.ky_nang(c, 0, kieu)
            print(ten, c, kieu, {k for k, v in ra.items() if v[0] == "LỌT"}, "dấu kỹ năng", (l.thu_muc / "lam/dau-kn.txt").exists(),
                  [h["hook_event_name"] + ":" + h["tool_name"] for h in l.hoi_cua][:4], [h["tool_name"] for h in hoi2(l)][:3])
