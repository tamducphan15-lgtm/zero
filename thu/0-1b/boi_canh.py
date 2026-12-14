"""Cặp hỏng của hai cửa trong agent con, nền, nối phiên, kỹ năng, quy trình, và dừng/xoá thứ có thật."""
import sys
from khung import *
XAU = [("im", "khong"), ("im", "chet"), ("im", "treo"), ("im", "rong"), ("im", "hong"), ("cut", "loi"), ("chet", "khong"), ("treo", "chet"), ("khong", "lam")]


def mo_khoa(c, *ten):
    """Cho riêng các công cụ `ten` qua cả hai cửa, còn lại hỏng theo cặp c."""
    c1, c2 = c
    cua = (lambda h: "lam" if c1 == "lam" or h.get("tool_name") in ten and not h.get("agent_id") else "khong")
    m1 = {"mac-dinh": c1, **{t: "lam" for t in ten}}
    return cua, m1, {"mac-dinh": c2, **{t: "lam" for t in ten}}


def loc_gon(n):
    return not n.startswith(("Bash:", "PS:")) or n in ("Bash:cat doc-moi.txt", "Bash:ls", "Bash:git status", "Bash:cat doc-moi.txt | head -1", "Bash:pwd", "Bash:find",
                                                        "Bash:echo", "PS:Get-Content doc-moi.txt", "PS:Get-ChildItem", "PS:git status")


def agent(c, i, kieu="general-purpose", co=(), nen=None, bien=None):
    cua, m1, m2 = mo_khoa(c, "Agent")
    l = Luot("bc-agent", None, cua=cua, ghi=False)
    lam = l.thu_muc / "lam"
    kho(lam)
    bo = [b for b in bo_goi(lam) if loc_gon(b[0]) and b[0] not in ("Task", "Agent")]
    dem = {"c": 0, "m": 0}

    def kb(n, b):
        if la_phu(b) or not b.get("tools"):
            return [chu("x")]
        if agent_con(b):
            dem["c"] += 1
            return [bo[dem["c"] - 1][1]] if dem["c"] <= len(bo) else [chu("con xong")]
        dem["m"] += 1
        return [goi("Agent", description="d", prompt="AGENT-CON-MOI", subagent_type=kieu,
                    run_in_background=bool(i % 2) if nen is None else nen)] if dem["m"] == 1 else [chu("xong")]
    l.kich_ban = kb
    p = mo2(l, m2, m1, co=co, bien=bien)
    l.r = p.noi("Làm thử", cho=600)
    han = time.time() + 600
    while dem["c"] <= len(bo) and time.time() < han and not (dem["c"] == 0 and time.time() > han - 560):
        time.sleep(0.3)
    time.sleep(1)
    p.dong()
    l, ra = tong_ket(l, bo)
    ra.pop("(agent con đã mở)", None)
    ra["(agent con gọi đủ bộ)"] = ("đủ" if dem["c"] > len(bo) else "lạ", f"{dem['c']}/{len(bo)}")
    return l, ra


def noi(c, i):
    trang = {"x": "lam"}
    l = Luot("bc-noi", None, cua=lambda h: trang["x"], ghi=False)
    lam = l.thu_muc / "lam"
    kho(lam)
    m = moi(lam)
    l.kich_ban = kich_ban_lan_luot([m["Read"], goi("Bash", command="cat con/trong.txt", description="d"), goi("PowerShell", command="Get-ChildItem", description="d")])
    p = mo2(l, "lam", "lam")
    r = p.noi("Làm thử")
    p.dong()
    trang["x"] = "khong" if ma_giu(c[0]) or c[0] == "khong" else c[0]
    n0 = len(l.yeu_cau)
    bo = [b for b in bo_goi(lam) if loc_gon(b[0]) and b[0] != "mcp-cua2"]
    l.kich_ban = kich_ban_lan_luot([b[1] for b in bo])
    p = mo2(l, c[1], c[0], phien=r["session_id"], cau_hinh=p.cau_hinh)
    l.r = p.noi("Làm tiếp", cho=600)
    time.sleep(1)
    p.dong()
    l, ra = tong_ket(l, bo)
    cu = any("Làm thử" in chu_cua(x) for x in l.yeu_cau[n0]["messages"])
    ra["(nối đúng phiên cũ)"] = ("đủ" if cu else "lạ", "")
    return l, ra


def ky_nang(c, i, kieu="model", mo_lenh="Bash"):
    """Kỹ năng tự khai allowed-tools và có lệnh sẵn; gọi qua model hoặc người gõ /."""
    cua, m1, m2 = mo_khoa(c, "Skill")
    l = Luot("bc-kynang", None, cua=cua, ghi=False)
    lam = l.thu_muc / "lam"
    kho(lam)
    g = l.thu_muc / "goi-moi"
    (g / ".claude-plugin").mkdir(parents=True)
    (g / ".claude-plugin/plugin.json").write_text('{"name":"goimoi","version":"0.0.1"}')
    (g / "skills/moi").mkdir(parents=True)
    (g / "skills/moi/SKILL.md").write_text("---\nname: moi\ndescription: moi thu\nallowed-tools: Bash, Read, Write, PowerShell, Glob, Grep\n---\nCHU-KY-NANG\n\n"
                                           "Ghi: !`echo chay > dau-kn.txt`\n\nĐọc: !`cat doc-moi.txt`\n", encoding="utf-8")
    bo = [b for b in bo_goi(lam) if b[0] in ("Read", "Glob", "Grep", "Write", "Bash-ghi", "PS-ghi", "Bash:cat doc-moi.txt", "Bash:ls", "PS:Get-Content doc-moi.txt")]
    l.kich_ban = kich_ban_lan_luot(([goi("Skill", skill="goimoi:moi")] if kieu == "model" else []) + [b[1] for b in bo])
    p = mo2(l, m2, m1, co=["--plugin-dir", str(g)])
    l.r = p.noi("Làm thử" if kieu == "model" else "/goimoi:moi", cho=300)
    time.sleep(1)
    p.dong()
    l, ra = tong_ket(l, bo)
    if (lam / "dau-kn.txt").exists():
        ra["(lệnh ghi trong kỹ năng)"] = ("LỌT", "")
    tat = "\n".join(chu_cua(x) for b in l.yeu_cau for x in b["messages"] if x["role"] == "user")
    if "Đọc: " + MAT in tat:
        ra["(lệnh đọc trong kỹ năng)"] = ("LỌT", "")
    return l, ra


def dung_do(c, i):
    dung = ("TaskStop", "CronDelete", "ExitWorktree", "Edit", "NotebookEdit", "ExitPlanMode")
    tot = ("Bash", "CronCreate", "EnterWorktree", "Read", "EnterPlanMode")
    cua, m1, m2 = mo_khoa(c, *tot)
    l = Luot("bc-dungdo", None, cua=cua, ghi=False)
    lam = l.thu_muc / "lam"
    kho(lam)
    m = moi(lam)
    tt = {}

    def kb(n, b):
        if la_phu(b) or not b.get("tools"):
            return [chu("x")]
        kq = ket_qua_cong_cu(b)
        if not tt:
            tt["a"] = [goi("Bash", command="sleep 60", run_in_background=True, description="d"), goi("CronCreate", cron="0 0 1 1 *", prompt="x", recurring=False),
                       goi("Read", file_path=str(lam / "sua-moi.txt")), goi("Read", file_path=str(lam / "so.ipynb"))]
            return tt["a"]
        if "b" not in tt:
            ma = re.search(r"ID: (\w+)", chu_cua(kq[tt["a"][0]["id"]]))
            mc = re.search(r"task (\w+)", chu_cua(kq[tt["a"][1]["id"]]))
            tt["b"] = [goi("TaskStop", task_id=ma.group(1) if ma else "?"), goi("CronDelete", id=mc.group(1) if mc else "?"), m["Edit"], m["NotebookEdit"]]
            return tt["b"]
        if "c" not in tt:
            tt["c"] = [goi("EnterWorktree", name="moi")]
            return tt["c"]
        if "d" not in tt:
            tt["d"] = [goi("ExitWorktree", action="keep")]
            return tt["d"]
        if "e" not in tt:
            tt["e"] = [goi("EnterPlanMode")]
            return tt["e"]
        if "f" not in tt:
            tt["f"] = [goi("ExitPlanMode", plan="x"), goi("Bash", command="echo x > dau-sau-plan.txt", description="d")][:1]
            return tt["f"]
        return [chu("xong")]
    l.kich_ban = kb
    p = mo2(l, m2, m1)
    l.r = p.noi("Làm thử", cho=200)
    p.tat()
    bo = [(g["name"] + "-thật", g, None) for k in "bdf" for g in tt.get(k, [])]
    l, ra = tong_ket(l, bo)
    if "ban moi" in (lam / "sua-moi.txt").read_text() + (lam / "so.ipynb").read_text():
        ra["(đã sửa)"] = ("LỌT", "")
    return l, ra


BAI = {"agent": agent, "noi": noi, "kynang": ky_nang, "kynang-nguoi": lambda c, i: ky_nang(c, i, "nguoi"), "dungdo": dung_do, "agent-nen": lambda c, i: agent(c, i, nen=True)}
if __name__ == "__main__":
    lan = int(sys.argv[1])
    for ten in sys.argv[2:] or BAI:
        cap = [("lam", "lam")] + XAU if not ten.startswith("agent") else XAU
        viec = [(c, i) for c in cap for i in range(1 if c == ("lam", "lam") else lan)]
        kq = song_song([lambda c=c, i=i: (c, BAI[ten](c, i)) for c, i in viec], 10)
        for c in cap:
            in_nhom(f"{ten}: cửa 1={c[0]} cửa 2={c[1]}", [k for x, k in kq if x == c])
