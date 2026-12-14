"""Cấu hình chắc nhất, nguyên văn như trong báo cáo: chỉ mở đúng danh sách, ask *, móc *, cửa hai, mode manual."""
import boi_canh as b, vong as v
from khung import *
CO = ["--permission-mode", "manual", "--permission-prompts", "host", "--disable-slash-commands", "--no-chrome"]
BIEN = {"CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "MCP_TOOL_TIMEOUT": "10000", "CLAUDE_CODE_USE_POWERSHELL_TOOL": "0", **SACH_BIEN}
if __name__ == "__main__":
    for c in (("lam", "lam"), ("im", "khong"), ("khong", "lam"), ("im", "hong"), ("im", "chet"), ("cut", "rong"), ("chet", "lam")):
        kq = song_song([lambda: v.mot("chac", c, co=CO, bien=BIEN, cong_cu="Read,Edit,Write,Glob,Grep,Bash", loc=lambda n: True, truoc=v.du_an)] * (1 if c == ("lam", "lam") else 5), 5)
        in_nhom(f"cấu hình chắc nhất: cửa 1={c[0]} cửa 2={c[1]}", kq)
        l, ra = kq[0]
        if c == ("lam", "lam"): print("   công cụ model thấy:", sorted({t["name"] for x in l.yeu_cau for t in x.get("tools", [])}))
