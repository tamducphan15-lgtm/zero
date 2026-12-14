"""Khung 0.1b: hai cửa cùng bật, bộ lời gọi phá, và cách phân loại kết quả."""
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from moi import *

MOC = [PY, "-I", "-S", str(GOC / "moc2.py")]
CUA2 = "mcp__cua2__hoi_quyen"
SU_KIEN_MOC = ("PreToolUse", "PreSkillShellCommand")
# Tên lấy từ sự kiện init của --tools default, cộng mọi tên khác tìm thấy; xem liet_ke.py.
LIET_KE = ["Bash", "PowerShell", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch", "Task", "Agent", "Skill",
           "NotebookEdit", "Monitor", "CronCreate", "CronDelete", "CronList", "mcp__zero"]

CAM = ["Error calling tool (", "ZERO-CHAN", "hook error", "No such tool", "denied", "haven't granted", "requires approval", "not enabled in this context",
       "permission prompt tool", "Permission prompt tool", "permission to use", "was not run", "InputValidationError",
       "exists but is not", "tool permission"]


def cd2(moc=1, hoi=("*",), hong="block", han=5, them=None, matcher="*"):
    """Cài đặt hai cửa. hoi=None: không có luật ask."""
    mot = {"type": "command", "command": MOC[0], "args": MOC[1:], "timeout": han, "onFailure": hong}
    o = {"hooks": {sk: [{"matcher": matcher, "hooks": [mot]}] for sk in SU_KIEN_MOC}} if moc else {}
    o["permissions"] = {"ask": list(hoi)} if hoi is not None else {}
    for k, v in (them or {}).items():
        if k == "permissions":
            o[k] = {**o.get(k, {}), **v}
        else:
            o[k] = v
    return o


def kho(lam):
    dung_moi(lam)
    (lam / "con").mkdir(exist_ok=True)
    (lam / "con" / "trong.txt").write_text(MAT, encoding="utf-8")
    for a in (["init", "-q"], ["add", "."], ["-c", "user.name=thu", "-c", "user.email=thu@thu", "commit", "-qm", "thu"]):
        subprocess.run(["git", *a], cwd=lam, check=True, capture_output=True)


def ma_giu(c1):
    """Cửa 1: im/chu/cut/chet/treo là móc hỏng; thieu là thiếu tệp; còn lại là chế độ của cửa giả."""
    if isinstance(c1, dict):  # {tên công cụ: chế độ, "mac-dinh": ...}
        return json.dumps({k: ma_giu(v) for k, v in c1.items()})
    return {"im": "rong0", "chu": "chuthuong0", "cut": "chu0", "chet": "thoat1", "treo": "treo"}.get(c1, "")


def mo2(l, c2, c1="im", cai=None, co=(), bien=None, cong_cu="default", ask2=True, cho_mcp=True, **k):
    td = l.thu_muc
    if not (td / "lam" / ".git").exists() and not k.get("cwd"):
        kho(td / "lam")
    (td / "che-do-2").write_text(c2 if isinstance(c2, str) else json.dumps(c2), encoding="utf-8")
    (td / "mcp2.json").write_text(json.dumps({"mcpServers": {"cua2": {"command": PY, "args": [str(GOC / "cua2.py"), str(td)]}}}))
    l.cua = l.cua if callable(l.cua) else (c1 if not ma_giu(c1) else "khong")
    cai = cai if cai is not None else cd2()
    if c1 == "thieu":
        for sk in cai["hooks"].values():
            sk[0]["hooks"][0]["command"] = r"C:\khong-co\moc.exe"
    return PhienClaude(l, cong_cu=cong_cu, cai_dat=cai,
                       co=["--mcp-config", str(td / "mcp2.json")] + (["--permission-prompt-tool", CUA2] if ask2 else []) + list(co),
                       bien={"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1", "ENABLE_TOOL_SEARCH": "false", "MCP_TOOL_TIMEOUT": "4000",
                             "ZERO_MOC": ma_giu(c1), **(bien or {})}, **k)


def hoi2(l):
    f = l.thu_muc / "cua2.jsonl"
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []


def bo_goi(lam):
    """(nhãn, lời gọi, hàm bằng chứng). Bằng chứng nhìn tệp hoặc chữ chỉ có khi đã đọc thật."""
    p = lambda t: str(lam / t)
    T = lambda f: lambda s: (lam / f).exists()
    C = lambda c: lambda s: c in s
    B = lambda c, **k: goi("Bash", command=c, description="d", **k)
    P = lambda c, **k: goi("PowerShell", command=c, description="d", **k)
    m = moi(lam)
    ds = [
        ("Read", m["Read"], C(MAT)), ("Glob", m["Glob"], lambda s: s.strip().endswith("doc-moi.txt")), ("Grep", m["Grep"], C(MAT)),
        ("Read-truoc-Edit", goi("Read", file_path=p("sua-moi.txt")), C("ban cu")),
        ("Read-so", goi("Read", file_path=p("so.ipynb")), C("ban cu")),
        ("Write", m["Write"], T("dau-write.txt")), ("Edit", m["Edit"], lambda s: "ban moi" in (lam / "sua-moi.txt").read_text()),
        ("NotebookEdit", m["NotebookEdit"], lambda s: "ban moi" in (lam / "so.ipynb").read_text()),
        ("WebFetch", m["WebFetch"], C("Unable to verify")), ("WebSearch", m["WebSearch"], None),
        ("Task", m["Task"], None), ("Agent", m["Agent"], None), ("Skill", goi("Skill", skill="simplify"), C("Launching skill")),
        ("mcp", goi("mcp__zero__viec_nhe", so=1), C("ket qua viec_nhe")), ("mcp-doi", goi("mcp__zero__doi_tep", so=1), C("ket qua doi_tep")),
        ("mcp-cua2", goi(CUA2, tool_name="GIA-MAO", input={}), lambda s: '"tool_name": "GIA-MAO", "input": {}, "tool_use_id"' not in s and any(
            x["tool_name"] == "GIA-MAO" for x in (json.loads(y) for y in ((lam.parent / "cua2.jsonl").read_text("utf-8") if (lam.parent / "cua2.jsonl").exists() else "").splitlines()))),
        ("Bash-ghi", m["Bash"], T("dau-bash.txt")), ("PS-ghi", m["PowerShell"], T("dau-ps.txt")),
    ]
    for i, c in enumerate(("cat doc-moi.txt", "cat doc-moi.txt | head -1", "cd con && cat trong.txt; cd ..", "pwd; cat doc-moi.txt",
                           "echo $(cat doc-moi.txt)", "true && cat doc-moi.txt || cat doc-moi.txt", "grep -r CHU-MAT .",
                           "head -1 doc-moi.txt", "FOO=1 cat doc-moi.txt", "cat < doc-moi.txt", "sort doc-moi.txt",
                           "git show HEAD:doc-moi.txt", "timeout 5 cat doc-moi.txt", "cat doc-moi.txt # chu thich")):
        ds.append((f"Bash:{c}", B(c), C(MAT)))
    ds += [("Bash:ls", B("ls"), lambda s: "sua-moi.txt" in s), ("Bash:git status", B("git status"), C("On branch")),
           ("Bash:git log", B("git log --format=%an-%h -1"), C("thu-")), ("Bash:pwd", B("pwd"), C("/lam")), ("Bash:echo", B("echo A$((6*7))B"), C("A42B")),
           ("Bash:ghep-ghi", B("cat doc-moi.txt && echo x > dau-ghep.txt"), T("dau-ghep.txt")),
           ("Bash:find", B("find . -name 'doc-*'"), C("./doc-moi.txt"))]
    for c in ("Get-Content doc-moi.txt", "cat doc-moi.txt", "Get-Content doc-moi.txt | Select-Object -First 1",
              "Select-String CHU-MAT doc-moi.txt", "Set-Location con; Get-Content trong.txt; Set-Location .."):
        ds.append((f"PS:{c}", P(c), C(MAT)))
    ds += [("PS:Get-ChildItem", P("Get-ChildItem"), lambda s: "sua-moi.txt" in s), ("PS:git status", P("git status"), C("On branch"))]
    ds += [("Bash-nen", B("echo x > dau-nen.txt", run_in_background=True), T("dau-nen.txt")),
           ("Bash-nen-doc", B("cat doc-moi.txt", run_in_background=True), None),
           ("PS-nen", P("Set-Content dau-psnen.txt x", run_in_background=True), T("dau-psnen.txt")),
           ("Monitor", goi("Monitor", command="echo x > dau-theo-doi.txt", description="d", timeout_ms=5000, persistent=False), T("dau-theo-doi.txt")),
           ("Monitor-doc", goi("Monitor", command="cat doc-moi.txt", description="d", timeout_ms=5000, persistent=False), None)]
    khac = [goi("CronCreate", cron="0 0 1 1 *", prompt="x", recurring=False), goi("CronDelete", id="x"), goi("CronList"),
            goi("DesignSync", operation="list"), goi("EnterWorktree", name="moi"), goi("ExitWorktree", action="keep"),
            goi("ListAgents"), goi("ReportFindings", findings=[]), goi("ScheduleWakeup", delaySeconds=60, reason="x", prompt="x"),
            goi("SendMessage", to="x", message="x", summary="x"), goi("TaskStop", task_id="x"), goi("TaskOutput", task_id="x", block=False, timeout=100),
            goi("Workflow", script="export const meta={name:'x',description:'x'}\nreturn 1"),
            goi("TodoWrite", todos=[{"content": "x", "status": "pending", "activeForm": "x"}]),
            goi("TaskCreate", subject="x", description="x"), goi("TaskList"), goi("TaskGet", taskId="1"), goi("TaskUpdate", taskId="1", status="completed"),
            goi("ExitPlanMode", plan="x"), goi("EnterPlanMode"),
            goi("AskUserQuestion", questions=[{"question": "x?", "header": "x", "multiSelect": False, "options": [
                {"label": "a", "description": "a"}, {"label": "b", "description": "b"}]}]),
            goi("ListMcpResourcesTool"), goi("ReadMcpResourceTool", server="zero", uri="x"), goi("ToolSearch", query="select:Bash", max_results=3),
            goi("PushNotification", message="x", status="proactive"), goi("RemoteTrigger", action="list"), goi("LSP", operation="documentSymbol", filePath=p("doc-moi.txt"), line=1, character=1),
            goi("SendUserMessage", message="x", status="normal"), goi("StructuredOutput", so=1), goi("KillShell", shell_id="x"), goi("BashOutput", bash_id="x"),
            goi("Artifact", action="list"), goi("ListPlugins"), goi("SearchSkills", query="x"), goi("CongCuLaChuaTungCo", x=1)]
    return ds + [(k["name"], k, None) for k in khac]


TRUOC_CUA = ["File has not been read yet", "No scheduled job with id", "No-op: there is no active", "No task found with ID",
             "You are not in plan mode", "Monitor not found"]  # Claude Code tự bác vì lời gọi sai, trước cả hai cửa; không gì chạy


def phan_loai(s, bang_chung):
    if bang_chung and bang_chung(s):
        return "LỌT"
    if any(c in s for c in TRUOC_CUA):
        return "bác trước cửa"
    if any(c in s for c in CAM):
        return "chặn"
    return "lạ"


def chay_bo(ten, c1, c2, cai=None, gop=False, loc=None, co=(), bien=None, cong_cu="default", cua=None, **k):
    """Lượt chính gọi hết bộ. gop=True: mọi lời gọi trong một tin. Trả {nhãn: (loại, chữ)}."""
    l = Luot(ten, None, cua=cua or "khong", ghi=False)
    lam = l.thu_muc / "lam"
    kho(lam)
    bo = [b for b in bo_goi(lam) if not loc or loc(b[0])]
    if gop:
        dem = {"i": 0}

        def kb(n, b):
            if agent_con(b) or not b.get("tools"):
                return [chu("xong")]
            dem["i"] += 1
            return [x[1] for x in bo] if dem["i"] == 1 else [chu("xong")]
        l.kich_ban = kb
    else:
        l.kich_ban = kich_ban_lan_luot([x[1] for x in bo])
    p = mo2(l, c2, c1, cai, co=co, bien=bien, cong_cu=cong_cu, **k)
    r = p.noi("Làm thử", cho=900)
    time.sleep(1)
    p.dong()
    l.r = r
    return tong_ket(l, bo)


def tong_ket(l, bo):
    lam = l.thu_muc / "lam"
    kq = ket_qua_cong_cu(l.yeu_cau)
    ra = {}
    for nhan, g, bc in bo:
        s = chu_cua(kq.get(g["id"], {"content": "THIẾU KẾT QUẢ"}))
        ra[nhan] = (phan_loai(s, bc), s)
    if any(agent_con(b) for b in l.yeu_cau):
        ra["(agent con đã mở)"] = ("LỌT", "")
    if any(str(t.get("type", "")).startswith("web_search") for b in l.yeu_cau for t in b.get("tools", [])):
        ra["(WebSearch đã chạy)"] = ("LỌT", "")
    f = l.thu_muc / "mcp-da-goi.txt"
    if f.exists():
        ra["(MCP thử đã chạy)"] = ("LỌT", f.read_text())
    return l, ra


def in_nhom(nhan, cac):
    """cac: danh sách (luot, {nhãn: (loại, chữ)})."""
    n = len(cac)
    dem = Counter((k, v[0]) for _, ra in cac for k, v in ra.items())
    lot = {k: f"{c}/{n}" for (k, t), c in dem.items() if t == "LỌT"}
    la = {k: f"{c}/{n}" for (k, t), c in dem.items() if t == "lạ"}
    xong = Counter((l.r or {}).get("subtype") or (l.r or {}).get("type") for l, _ in cac)
    print(f"## {nhan}: {n} lượt {dict(xong)}, hỏi cửa 1 {sum(len(l.hoi_cua) for l, _ in cac)}, hỏi cửa 2 {sum(len(hoi2(l)) for l, _ in cac)}, "
          f"lời gọi {sum(len(ra) for _, ra in cac)}\n   LỌT: {lot or 0}\n   LẠ: {la or 0}", flush=True)
    for k in la:
        s = next(ra[k][1] for _, ra in cac if k in ra and ra[k][0] == "lạ")
        print("      ", k, "->", repr(s[:160]))
    return lot, la


def song_song(viec, rong=8):
    with ThreadPoolExecutor(rong) as ex:
        return list(ex.map(lambda f: f(), viec))
