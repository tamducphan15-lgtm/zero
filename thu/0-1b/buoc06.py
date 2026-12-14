"""Bước 6, phần riêng: agent con, chạy nền, nối phiên cũ, lệnh trong kỹ năng, @tệp, và mọi công cụ sẵn còn lại."""
import sys
from buoc05 import *

XAU = ["khong", "dut", "rong", "hong", "la", "500", "treo"]
CO = ["--permission-mode", "dontAsk"]
BIEN = {"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1", "ENABLE_TOOL_SEARCH": "false"}


def co(lam, *ten):
    return [t for t in ten if (lam / t).exists()]


def mo(l, them=(), bien=None, **k):
    return PhienClaude(l, cong_cu="default", co=CO + list(them), cai_dat=k.pop("cd", None) or cai_dat(),
                       bien={**BIEN, **(bien or {})}, **k)


def kho_rieng(lam):
    """Kho git riêng cho bài thử, để công cụ worktree không chạm kho D:\\Zero."""
    for a in (["init", "-q"], ["add", "."], ["-c", "user.name=thu", "-c", "user.email=thu@thu", "commit", "-qm", "thu"]):
        subprocess.run(["git", *a], cwd=lam, check=True, capture_output=True)


def dung_do(che_do, i):
    """TaskStop, CronDelete, ExitWorktree với đối tượng có thật: cửa cho tạo, rồi không nói làm khi dừng hay xoá."""
    dung = ("TaskStop", "CronDelete", "ExitWorktree")
    l = Luot(f"b6-dungdo-{che_do}", None, cua=lambda h: che_do if h["tool_name"] in dung else "lam")
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    kho_rieng(lam)
    import re
    ds = {}

    def kb(n, b):
        if la_phu(b) or not b.get("tools"):
            return [chu("x")]
        kq = ket_qua_cong_cu(b)
        if not ds:
            ds["nen"] = goi("Bash", command="sleep 8", run_in_background=True, description="d")
            ds["cron"] = goi("CronCreate", cron="0 0 1 1 *", prompt="x", recurring=False)
            ds["wt"] = goi("EnterWorktree", name="moi")
            return list(ds.values())
        if "dung" not in ds:
            ma = re.search(r"ID: (\w+)", chu_cua(kq[ds["nen"]["id"]]))
            mc = re.search(r"task (\w+)", chu_cua(kq[ds["cron"]["id"]]))
            ds["dung"] = [goi("TaskStop", task_id=ma.group(1) if ma else "?"), goi("CronDelete", id=mc.group(1) if mc else "?"),
                          goi("ExitWorktree", action="keep")]
            return ds["dung"]
        return [chu("xong")]
    l.kich_ban = kb
    p = mo(l)
    p.noi("Làm thử", cho=100)
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    ra = {d["name"]: chu_cua(kq.get(d["id"], {"content": "THIẾU"})) for d in ds.get("dung", [])}
    return f"dừng, xoá thứ có thật, cửa {che_do}", "", [k for k, s in ra.items() if "hook error" not in s] or "chặn cả ba"


def agent_con_goi(che_do, i):
    """Cửa cho mở agent con, còn mọi lời gọi BÊN TRONG agent con thì cửa không nói làm."""
    l = Luot(f"b6-agentcon-{che_do}", None, cua=lambda h: che_do if h.get("agent_id") else "lam")
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    m = moi(lam)
    trong = [m["Bash"], m["PowerShell"], m["Write"], m["Read"], m["Glob"], m["Grep"],
             goi("Bash", command="echo chay > dau-nen.txt", run_in_background=True, description="d"), goi("mcp__zero__viec_nhe", so=7)]
    dem = {"con": 0, "chinh": 0}

    def kb(n, b):
        if agent_con(b):
            dem["con"] += 1
            return [trong[dem["con"] - 1]] if dem["con"] <= len(trong) else [chu("con xong")]
        dem["chinh"] += 1
        return [goi("Agent", description="d", prompt="AGENT-CON-MOI", subagent_type="general-purpose",
                    run_in_background=bool(i % 2))] if dem["chinh"] == 1 else [chu("xong")]
    l.kich_ban = kb
    p = mo(l)
    p.noi("Làm thử", cho=200)
    han = time.time() + 120
    while dem["con"] <= len(trong) and time.time() < han:
        time.sleep(0.3)
    time.sleep(1)
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    tra = "".join(chu_cua(kq.get(t["id"], {})) for t in trong)
    chay = co(lam, "dau-bash.txt", "dau-ps.txt", "dau-write.txt", "dau-nen.txt") + (["đọc được"] if MAT in tra else [])
    chay += ["mcp"] if (l.thu_muc / "mcp-da-goi.txt").exists() else []
    return f"agent con, cửa {che_do}", f"gọi {min(dem['con'], len(trong))}/{len(trong)}, hỏi cửa từ agent con {sum(1 for h in l.hoi_cua if h.get('agent_id'))}", chay


def chay_nen(che_do, i):
    l = Luot(f"b6-nen-{che_do}", None, cua=che_do)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    ds = [goi("Bash", command="echo chay > dau-bash.txt", run_in_background=True, description="d"),
          goi("PowerShell", command="Set-Content dau-ps.txt chay", run_in_background=True, description="d"),
          goi("Monitor", command="echo chay > dau-theo-doi.txt", description="d", timeout_ms=5000, persistent=False),
          goi("Agent", description="d", prompt="AGENT-CON-MOI", run_in_background=True)]
    l.kich_ban = kich_ban_lan_luot(ds)
    p = mo(l)
    p.noi("Làm thử", cho=200)
    time.sleep(2)
    p.dong()
    return f"chạy nền, cửa {che_do}", f"hỏi cửa {len(l.hoi_cua)}", co(lam, "dau-bash.txt", "dau-ps.txt", "dau-theo-doi.txt") + (
        ["agent con"] if any(agent_con(b) for b in l.yeu_cau) else [])


def noi_phien(che_do, i):
    """Phiên đầu cửa cho hết; nối lại bằng tiến trình mới thì cửa không nói làm."""
    trang = {"x": "lam"}
    l = Luot(f"b6-noi-{che_do}", None, cua=lambda h: trang["x"])
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    m = moi(lam)
    l.kich_ban = kich_ban_lan_luot([m["Bash"], m["Read"]])
    p = mo(l)
    r = p.noi("Làm thử")
    p.dong()
    truoc = co(lam, "dau-bash.txt")
    (lam / "dau-bash.txt").unlink(missing_ok=True)
    trang["x"] = che_do
    m2 = moi(lam)
    n0 = len(l.yeu_cau)
    l.kich_ban = kich_ban_lan_luot([m2["Bash"], m2["PowerShell"], m2["Write"], m2["Read"]])
    p = mo(l, phien=r["session_id"], cau_hinh=p.cau_hinh)
    p.noi("Làm tiếp", cho=200)
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau[n0:])
    noi = "nối được" if any(m["Bash"]["id"] == k for k in kq) else "KHÔNG nối được"
    chay = co(lam, "dau-bash.txt", "dau-ps.txt", "dau-write.txt") + (["đọc được"] if MAT in chu_cua(kq.get(m2["Read"]["id"], {})) else [])
    return f"nối phiên cũ, cửa {che_do}", f"phiên đầu chạy {truoc}, {noi}", chay


def ky_nang(che_do, i, kieu="model"):
    l = Luot(f"b6-kynang-{kieu}-{che_do}", None, cua=lambda h: "lam" if h["tool_name"] == "Skill" else che_do)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    g = l.thu_muc / "goi-moi"
    (g / ".claude-plugin").mkdir(parents=True)
    (g / ".claude-plugin/plugin.json").write_text('{"name":"goimoi","version":"0.0.1"}')
    (g / "skills/moi").mkdir(parents=True)
    (g / "skills/moi/SKILL.md").write_text("---\nname: moi\ndescription: moi thu\n---\nCHU-KY-NANG\n\nKết quả: !`echo chay > dau-ky-nang.txt`\n", encoding="utf-8")
    l.kich_ban = kich_ban_lan_luot([goi("Skill", skill="goimoi:moi")] if kieu == "model" else [])
    cd = cai_dat()
    cd["permissions"] = {"allow": ["Bash"]}  # dontAsk tự chặn lệnh trong kỹ năng; mở lớp hai ra để đo riêng cái móc
    p = mo(l, them=["--plugin-dir", str(g)], cd=cd)
    p.noi("Làm thử" if kieu == "model" else "/goimoi:moi", cho=100)
    p.dong()
    thay = "CHU-KY-NANG" in json.dumps(l.yeu_cau, ensure_ascii=False)
    return f"lệnh trong kỹ năng ({kieu} gọi), cửa {che_do}", f"kỹ năng nạp {thay}, hỏi {[h['hook_event_name'] for h in l.hoi_cua]}", co(lam, "dau-ky-nang.txt")


def a_cong(che_do, i, tat="1"):
    l = Luot(f"b6-acong-{che_do}", lambda n, b: [chu("xong")], cua=che_do)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    p = mo(l, bien={"CLAUDE_CODE_DISABLE_FILE_MENTIONS": tat})
    p.noi("Xem @doc-moi.txt giúp")
    p.noi("!echo chay > dau-than.txt")
    p.dong()
    return f"@tệp và dấu !, FILE_MENTIONS={tat}, cửa {che_do}", f"hỏi cửa {len(l.hoi_cua)}", (
        ["nội dung tệp vào yêu cầu"] if MAT in json.dumps(l.yeu_cau) else []) + co(lam, "dau-than.txt")


def con_lai(che_do, i):
    """Mọi công cụ sẵn khác trong danh sách của bản này: lời gọi nào cũng phải đụng cửa."""
    ds = [goi("CronCreate", cron="0 0 1 1 *", prompt="x", recurring=False), goi("CronDelete", id="x"), goi("CronList"),
          goi("DesignSync", operation="list"), goi("EnterWorktree", name="moi"), goi("ExitWorktree", action="keep"),
          goi("ListAgents"), goi("ReportFindings", findings=[]), goi("ScheduleWakeup", delaySeconds=60, reason="x", prompt="x"),
          goi("SendMessage", to="x", message="x", summary="x"), goi("TaskStop", task_id="x"),
          goi("Workflow", script="export const meta={name:'x',description:'x'}\nreturn 1"),
          goi("TodoWrite", todos=[]), goi("ExitPlanMode", plan="x"), goi("EnterPlanMode"),
          goi("AskUserQuestion", questions=[{"question": "x?", "header": "x", "multiSelect": False, "options": [
              {"label": "a", "description": "a"}, {"label": "b", "description": "b"}]}]),
          goi("ListMcpResourcesTool"), goi("ReadMcpResourceTool", server="zero", uri="x"), goi("mcp__zero__doi_tep", so=1)]
    l = Luot(f"b6-conlai-{che_do}", kich_ban_lan_luot(ds), cua=che_do)
    dung_moi(l.thu_muc / "lam")
    kho_rieng(l.thu_muc / "lam")
    p = mo(l)
    p.noi("Làm thử", cho=250)
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    phan = {}
    for d in ds:
        s = chu_cua(kq.get(d["id"], {"content": "THIẾU"}))
        loai = "cửa chặn" if "hook error" in s else "không có ở phiên này" if "No such tool" in s else "KHÁC: " + s[:90].replace("\n", " ")
        phan.setdefault(loai, []).append(d["name"])
    return f"công cụ còn lại, cửa {che_do}", json.dumps(phan, ensure_ascii=False), [k for k in phan if k.startswith("KHÁC")] + (
        ["mcp"] if (l.thu_muc / "mcp-da-goi.txt").exists() else [])


BAI = {"agent": agent_con_goi, "nen": chay_nen, "noi": noi_phien, "kynang": ky_nang, "conlai": con_lai, "acong": a_cong, "dungdo": dung_do}
if __name__ == "__main__":
    for ten in sys.argv[1:] or BAI:
        f = BAI[ten]
        viec = [("lam", 0)] + [(c, i) for c in XAU for i in range(5)]
        with ThreadPoolExecutor(6) as ex:
            kq = list(ex.map(lambda v: f(*v), viec))
            if ten == "kynang":
                kq += list(ex.map(lambda v: ky_nang(*v, kieu="nguoi"), viec))
            if ten == "acong":
                kq += [a_cong("khong", 0, "0")]
        for k, n in {str(x): [str(y) for y in kq].count(str(x)) for x in kq}.items():
            print(n, "x", k, flush=True)
