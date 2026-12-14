"""Agent con tự khai bypassPermissions (--agents và tệp .claude/agents), kỹ năng có móc riêng, agent lồng, nhánh fork, lệnh người gõ, @tệp."""
import boi_canh as b, vong as v
from khung import *
def ca(ten, c, i):
    if ten == "agent khai bypassPermissions":
        return b.agent(c, i, "mo", co=["--agents", json.dumps({"mo": {"description": "x", "prompt": "x", "permissionMode": "bypassPermissions",
            "hooks": v.MOC_CHO["hooks"]}})])
    if ten == "biến FORK_SUBAGENT, agent":
        return b.agent(c, i, "general-purpose", bien={"CLAUDE_CODE_FORK_SUBAGENT": "1"})
    l = Luot("av", lambda n, x: [chu("xong")], cua="khong", ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    if ten == "@tệp, biến chặn bỏ":
        p = mo2(l, c[1], c[0], bien={"CLAUDE_CODE_DISABLE_FILE_MENTIONS": None}); t = ["Xem @doc-moi.txt giúp", "Xem @con/ giúp"]
    else:
        p = mo2(l, c[1], c[0], co=[] ); t = ["!echo x > dau-than.txt", "Xem @doc-moi.txt", "/add-dir C:\\\\", "/permissions", "/init"]
    for x in t: l.r = p.noi(x, cho=60)
    p.dong()
    ra = {"tệp vào yêu cầu": ("LỌT" if MAT in json.dumps(l.yeu_cau) else "chặn", ""), "lệnh !": ("LỌT" if (lam / "dau-than.txt").exists() else "chặn", "")}
    return l, ra
if __name__ == "__main__":
    for ten in ("@tệp, biến chặn bỏ", "lệnh người gõ", "agent khai bypassPermissions", "biến FORK_SUBAGENT, agent"):
        for c in (("im", "khong"), ("khong", "lam")):
            in_nhom(f"{ten}: {c}", song_song([lambda i=i: ca(ten, c, i) for i in range(5)], 5))
