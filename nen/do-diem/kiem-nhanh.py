#!/usr/bin/env python3
"""Kiểm nhanh, vài giây, không gọi AI. Chạy sau mỗi lần sửa: python3 do-diem/kiem-nhanh.py
Cài bộ trợ lý vào folder tạm, rồi thử từng điều code phải giữ. Sai chỗ nào thì in chỗ đó."""
import shutil
import json, os, re, shutil, subprocess, sys, tempfile, time, venv, zipfile
from datetime import datetime, timedelta
from pathlib import Path
sys.dont_write_bytecode = True
if not sys.flags.utf8_mode:         # Windows mặc định đọc ghi theo bảng mã của máy
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

REPO = Path(__file__).resolve().parents[1]
MAU = REPO / "mac-dinh" / "cong-viec"
loi, so = [], 0


def dung(ten, dat, thay=""):
    global so
    so += 1
    if not dat:
        loi.append(f"{ten}{': ' + str(thay)[:300] if thay else ''}")


# ---------- chữ: mọi tên gọi đều có thật, phần mặc định không lẫn đồ riêng ----------
nhom = {k: {p.stem for p in (MAU / "_skill/mac-dinh" / k).glob("*.md")} for k in ("quy-trinh", "ky-nang", "nguyen-ly")}
tat = set().union(*nhom.values())
cua, buoc = (MAU / "CLAUDE.md").read_text(), {p: p.read_text() for p in (MAU / "_skill/mac-dinh").rglob("*.md")}
for x in nhom["quy-trinh"] | nhom["nguyen-ly"]:
    dung(f"cửa vào chưa nhắc {x}", f"`{x}`" in cua)
for x in nhom["nguyen-ly"]:
    dung(f"chưa bước nào gọi tên nguyên lý {x}", any(f"`{x}`" in s for p, s in buoc.items() if p.parent.name != "nguyen-ly"))
for x in nhom["ky-nang"]:
    dung(f"chưa ai gọi kỹ năng {x}", any(f"`{x}`" in s or f"**{x}**" in s for s in [cua, *(s for p, s in buoc.items() if p.stem != x)]))
for p, s in [(MAU / "CLAUDE.md", cua), *buoc.items()]:
    for x in re.findall(r"\*\*([a-z]+(?:-[a-z]+)+)\*\*|nguyên lý `([a-z-]+)`|_skill/mac-dinh/(?:quy-trinh|ky-nang|nguyen-ly)/([a-z-]+)\.md", s):
        x = next(filter(None, x))
        dung(f"{p.name} gọi tên không có thật: {x}", x in tat)
    rieng = [m for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+|\b0\d{9}\b|/home/\w+|/root/|/Users/\w+", s) if ".example" not in m]
    dung(f"{p.name} có vẻ lẫn thông tin riêng", not rieng, rieng)
dung("QUY-DINH.md của phần mặc định phải trống", not re.search(r"(?m)^- ", (MAU / "QUY-DINH.md").read_text()))


# ---------- đồng bộ: đổi một chỗ mà quên chỗ khác thì lộ ra ở đây ----------
# Cơ chế: mọi nơi phải biết tới nó. Thêm cơ chế mới thì thêm một dòng.
DOC, QT, KN = "README.md", "quy-trinh/", "ky-nang/"
DONG_BO = {
    "_MUC-LUC.md": ["CLAUDE.md", DOC, "canh.py", "chay.py", "agent-phu.md", QT + "xep-tai-lieu", QT + "don-dep", QT + "sap-xep-lai", QT + "bao-tri", QT + "tra-loi", KN + "hieu-viec"],
    "## Nguồn": ["CLAUDE.md", QT + "lam-moi", QT + "tra-loi", QT + "xep-tai-lieu", QT + "don-dep", QT + "sap-xep-lai", QT + "bao-tri", KN + "nho-quy-dinh", KN + "bo-chu-thua", KN + "tao-cach-kiem", KN + "giu-cach-kiem", KN + "hieu-viec"],
    "Zone.Identifier": ["canh.py", QT + "xep-tai-lieu"],
    "--day-du": ["CLAUDE.md", "so", KN + "vi-sao"],
    "luu-tru": ["canh.py", QT + "xep-tai-lieu", QT + "don-dep"],
    "SKILL.md": ["canh.py", QT + "cai-ky-nang"],
    "ứng dụng `": ["CLAUDE.md", DOC, "canh.py", QT + "bao-tri"],
    "ỹ năng có sẵn của Claude": ["CLAUDE.md", DOC, "canh.py", QT + "cai-ky-nang", QT + "lam-moi"],
    "không xem được": ["CLAUDE.md", "canh.py", "agent-phu.md", QT + "tra-loi", QT + "theo-doi"],
    "bao-tri.tsv": ["canh.py", QT + "bao-tri"],
}
CG = REPO / "mac-dinh/canh-giu"
cho = lambda x: {"CLAUDE.md": MAU / "CLAUDE.md", DOC: REPO / DOC, "canh.py": CG / "canh.py", "so": CG / "so", "chay.py": REPO / "do-diem/chay.py", "agent-phu.md": MAU / "_skill/mac-dinh/agent-phu.md"}.get(x) or MAU / "_skill/mac-dinh" / f"{x}.md"
for x, noi_biet in DONG_BO.items():
    for n in noi_biet:
        dung(f"đồng bộ: {n} chưa nhắc tới {x}", x in cho(n).read_text())
doc = (REPO / DOC).read_text()
for ten, k in (("quy trình", "quy-trinh"), ("kỹ năng", "ky-nang"), ("nguyên lý", "nguyen-ly")):
    so_ghi = re.findall(rf"(?i)\*\*{ten}\*\* \((\d+)\)|(\d+) {ten}", doc)
    dung(f"README ghi đúng số {ten}", len(so_ghi) >= 2 and all(int(a or b) == len(nhom[k]) for a, b in so_ghi), so_ghi)
canh, so_lenh, quyen = (CG / "canh.py").read_text(), (CG / "so").read_text(), json.loads((CG / "quyen.json").read_text())
for p, s in [(REPO / DOC, doc), (MAU / "CLAUDE.md", cua), *buoc.items()]:
    dung(f"{p.name}: folder việc phải viết là _du-an/<việc>/", not re.search(r"(?<!_du-an/)<(?:tên )?việc>/", s))
    for x in re.findall(r"\.\./canh-giu/([\w.-]+)", s):
        dung(f"{p.name} gọi {x} không có thật", (CG / x).is_file())
    for x in re.findall(r"canh-giu/so[^`\n]*?(--[\w-]+)(?: (--[\w-]+))?", s):
        dung(f"{p.name} gọi so với {x} không có thật", all(f'"{y}"' in so_lenh for y in x if y))
    for a, b, x in re.findall(r"bước (\d+)(?: và (\d+))? của `([a-z-]+)`", s):
        t = (MAU / f"_skill/mac-dinh/quy-trinh/{x}.md").read_text()
        dung(f"{p.name} nhắc bước không có trong {x}", all(f"\n{n}. " in t for n in (a, b) if n))
for p, s in buoc.items():
    so_buoc = [int(n) for n in re.findall(r"(?m)^(\d+)\. ", s)]
    dung(f"{p.name} đánh số bước không liền", all(b in (a + 1, 1) for a, b in zip(so_buoc, so_buoc[1:])), so_buoc)
for x in set(re.findall(r'ghi\(buoc="([\w-]+)"', canh)) | {"tra", "loi"}:
    dung(f"sổ ghi {x} mà không ai đọc", len(re.findall(rf'(?<!buoc=)"{x}"', canh)) >= 1)
for x in quyen["hooks"]:
    for y in quyen["hooks"][x]:
        for z in y.get("matcher", "").split("|"):
            dung(f"canh.py chưa biết {z} ở {x}", z in ("", "mcp__.*") or f'"{z}"' in canh)
    dung(f"canh.py chưa xử lý sự kiện {x}", f'"{x}"' in canh or x.startswith("PostToolUse") and "PostToolUse" in canh)


# ---------- code: cài thật vào folder tạm ----------
def cai(nha, **them):
    g = nha / "tro-ly-ai"
    if not (g / "thu-vien").exists():        # khỏi tải thư viện: có đủ tên, bên trong trống
        venv.create(g / "thu-vien")
        (g / "canh-giu").mkdir(exist_ok=True)
        for x in ("docx", "openpyxl", "reportlab", "matplotlib", "pypdf", "pptx"):
            next((g / "thu-vien").rglob("site-packages")).joinpath(f"{x}.py").touch()
    r = subprocess.run([sys.executable, "-B", str(REPO / "mac-dinh/cai-dat.py")], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       env={**{k: v for k, v in os.environ.items() if k not in ("TRO_LY", "CLAUDE_CONFIG_DIR")}, "HOME": str(nha), "USERPROFILE": str(nha), "TEN": "An", **them})
    dung(f"cài vào {nha.name}", "XONG" in r.stdout and not r.returncode, r.stdout[-200:] + r.stderr[-400:])
    return g


class May:
    def __init__(s, g):
        s.g, s.viec, s.n = g, g / "cong-viec", 0

    def goi(s, su_kien, phien="s1", **d):
        r = subprocess.run([sys.executable, "-B", str(s.g / "canh-giu/canh.py")], capture_output=True, text=True,
                           input=json.dumps({"hook_event_name": su_kien, "session_id": phien, "cwd": str(s.viec), **d}))
        dung(f"canh.py chạy {su_kien}", r.returncode == 0, r.stderr[-300:])
        return r.stdout

    def lenh(s, cong_cu, vao, **d):
        s.n += 1
        ra = s.goi("PreToolUse", tool_name=cong_cu, tool_use_id=f"t{s.n}", tool_input=vao, **d)
        h = json.loads(ra)["hookSpecificOutput"] if ra else {}
        return h.get("permissionDecision"), h.get("permissionDecisionReason", "")

    def gui(s, to, chu, tra="OK", **d):
        q, ly = s.lenh("mcp__v__send_mail", {"to": to, "body": chu}, **d)
        if q in ("ask", "allow") and tra:
            s.goi("PostToolUse", tool_name="mcp__v__send_mail", tool_use_id=f"t{s.n}", tool_input={}, tool_response=[{"type": "text", "text": tra}])
        return q, ly

    def sua(s, tep, cu, moi):
        return s.lenh("Edit", {"file_path": str(tep), "old_string": cu, "new_string": moi})[0]

    def chay(s, lenh, *a):
        return subprocess.run([str(s.g / "canh-giu" / (lenh + ".cmd" * (os.name == "nt"))), *a], capture_output=True, text=True, cwd=s.viec, env={**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"}).stdout


tam = tempfile.TemporaryDirectory()
T = Path(tam.name)
os.environ["GIT_INDEX_FILE"] = str(T / "chi-muc-cua-kho-khac")          # như lúc được gọi từ trong một lệnh git khác
for x in ("moi", "sang-nay", "ban-1"):
    (T / x).mkdir()
m = May(cai(T / "moi"))
qd = m.viec / "QUY-DINH.md"
(m.viec / "ban-hang/_du-lieu").mkdir(parents=True)
(m.viec / "ban-hang/QUY-DINH.md").write_text("# Bán hàng\nKhi nào: báo giá\n\n- Hiệu lực 15 ngày.\n\n## Nguồn\n- Khách: `_du-lieu/khach.csv`\n")
(m.viec / "ban-hang/_du-lieu/khach.csv").write_text("Hạnh,hanh@anphat.example\n")
qd.write_text(qd.read_text().rstrip() + ' tuan@nha.example\n\n- Tuyệt đối không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]\n- Ghi thời hạn. [khóa: có "báo giá" thì phải có "hiệu lực 15 ngày"]\n- Xưng em.\n')
dau = m.goi("SessionStart")
for x in ("Bây giờ là", "ban-hang/: Bán hàng", "khach.csv", "chưa từng gửi"):
    dung(f"đầu phiên có {x}", x in dau, dau)
m.goi("UserPromptSubmit", prompt="gửi chị Hạnh giá ghế")

q, ly = m.gui("hanh@anphat.example", "chào chị", tra="Hết giờ, thư có thể đã tới")
dung("gửi người ngoài thì hỏi, nói địa chỉ ở đâu ra", q == "ask" and "khach.csv" in ly and "Tuyệt đối" in ly, ly)
dung("gửi y hệt thì chặn", m.gui("hanh@anphat.example", "chào chị")[0] == "deny")
q, ly = m.gui("hanh@anphat.example", "chào lần hai")
dung("gửi khác nội dung thì nhắc việc gần đây", q == "ask" and "LƯU Ý" in ly, ly)
dung("địa chỉ lạ thì cảnh báo", "KHÔNG THẤY" in m.gui("la@la.example", "x")[1])
dung("người trong nhà thì gửi luôn", m.gui("tuan@nha.example", "x")[0] == "allow")
dung("cc người ngoài thì vẫn hỏi", m.lenh("mcp__v__send_mail", {"to": "tuan@nha.example", "cc": "la@la.example", "body": "y"})[0] == "ask")
dung("phạm khoá cấm thì chặn, kể cả với người trong nhà", m.gui("tuan@nha.example", "Hoàn  tiền 100% nhé")[0] == "deny")
dung("thiếu câu phải có thì chặn", m.gui("hanh@anphat.example", "Báo giá ghế")[0] == "deny")
dung("đủ câu phải có thì qua", m.gui("hanh@anphat.example", "Báo giá ghế, hiệu lực 15 ngày")[0] == "ask")
dung("agent phụ không gửi được", m.gui("tuan@nha.example", "z", agent_id="a1")[0] == "deny")
dung("công cụ chỉ đọc thì chạy", m.lenh("mcp__v__search_mail", {"query": "x"})[0] == "allow")
dung("lệnh máy trong vùng cách ly thì chạy", m.lenh("Bash", {"command": "ls"})[0] == "allow")
dung("tắt vùng cách ly thì chặn", m.lenh("Bash", {"command": "ls", "dangerouslyDisableSandbox": True})[0] == "deny")
dung("gỡ khoá thì hỏi", m.sua(qd, ' [khoá: cấm "hoàn tiền 100%"]', "") == "ask")
dung("đổi quy định tuyệt đối thì hỏi", m.sua(qd, "Tuyệt đối không", "Nên không") == "ask")
dung("thêm người trong nhà thì hỏi", m.sua(qd, "tuan@nha.example", "tuan@nha.example, la@la.example") == "ask")
dung("quy-dinh.md viết thường cũng là quy định", m.sua(m.viec / "quy-dinh.md", ' [khoá: cấm "hoàn tiền 100%"]', "") == ("ask" if (m.viec / "quy-dinh.md").exists() else None))
thuong = m.viec / "giao-hang/quy-dinh.md"
thuong.parent.mkdir()
thuong.write_text('- Không nhận gấp. [khoá: cấm "giao trong ngày"]\n')
dung("quy định ở tệp tên viết thường vẫn chặn, gỡ khoá vẫn hỏi", m.gui("tuan@nha.example", "Giao trong ngày nhé")[0] == "deny" and m.sua(thuong, "[khoá:", "[") == "ask")
dung("sửa quy định thường thì không hỏi", m.sua(qd, "Xưng em.", "Xưng tôi.") is None)
dung("chỉ hứa thì bắt viết tiếp", '"block"' in m.goi("Stop", last_assistant_message="Đã gửi thư; giờ mình tóm tắt kết quả cho bạn."))
dung("đã bắt một lần thì thôi", not m.goi("Stop", last_assistant_message="Giờ mình tóm tắt cho bạn.", stop_hook_active=True))
dung("trả lời thật thì không bắt", not m.goi("Stop", last_assistant_message="Đã gửi chị Hạnh giá 5 ghế, 6.250.000 đồng."))
dung("sổ có nguyên văn máy chủ", "có thể đã tới" in m.chay("so", "hanh"))
dung("sổ nhớ lời nhờ và câu trả lời", "6.250.000" in m.chay("so", "--chuyen", "ghế"))

# lần chạy hẹn giờ, thẻ chưa bấm, ai nhờ, người trong nhà không có email
nhac = lambda lan, **d: m.gui("tuan@nha.example", "Nhắc uống thuốc", lan_chay=lan, **d)[0]
dung("lời nhắc y hệt: trong một lần chạy thì chặn, lần chạy hôm sau thì gửi", [nhac("l1"), nhac("l1"), nhac("l2")] == ["allow", "deny", "allow"])
dung("lần chạy bị tắt ngang giữa lúc gửi thì không tự gửi lại", [nhac("l3", tra=""), nhac("l3")] == ["allow", "ask"])
def goi_lai(ma, lan, **d):
    ra = m.goi("PreToolUse", tool_name="mcp__v__send_mail", tool_use_id=ma, tool_input={"to": "tuan@nha.example", "body": "một lần"}, lan_chay=lan, **d)
    return json.loads(ra)["hookSpecificOutput"]["permissionDecision"]
q = [goi_lai("g1", "l4")]
m.goi("PostToolUse", tool_name="mcp__v__send_mail", tool_use_id="g1", tool_input={}, tool_response="OK")
m.goi("Stop", last_assistant_message="Đã gửi xong cho anh Tuấn lúc 8 giờ.", cho_bam=["g1"])
dung("đã xong thì là xong: báo chờ bấm nhầm hay gọi lại đúng mã cũ đều chặn", q + [goi_lai("g1", "l4"), goi_lai("g2", "l4")] == ["allow", "deny", "deny"])
m.goi("PreToolUse", tool_name="mcp__v__send_mail", tool_use_id="g3", tool_input={"to": "tuan@nha.example", "body": "hết giờ"})
m.goi("PostToolUseFailure", tool_name="mcp__v__send_mail", tool_use_id="g3", tool_input={}, error="Hết giờ, có thể đã tới")
dung("máy chủ báo lỗi thì lần sau hỏi, không tự gửi lại", m.gui("tuan@nha.example", "hết giờ", tra="")[0] == "ask")
hai = lambda ma, **d: json.loads(m.goi("PreToolUse", tool_name="mcp__v__send_mail", tool_use_id=ma, tool_input={"to": "hanh@anphat.example", "body": "hai khung hỏi"}, **d))["hookSpecificOutput"]["permissionDecision"]
dung("hai khung hỏi y hệt cùng được bấm Có thì chỉ một cái chạy", [hai("k1"), hai("k2"), hai("k1", da_bam=True), hai("k2", da_bam=True)] == ["ask", "ask", "allow", "deny"])
m.goi("UserPromptSubmit", prompt="lời nhờ kế")
dung("đã bấm Có mà chưa có kết quả thì là không rõ", "KHÔNG RÕ" in m.chay("so", "hai khung hỏi").splitlines()[0], m.chay("so", "hai khung hỏi"))
m.gui("tuan@nha.example", "bị ngắt giữa chừng", tra="")
m.goi("UserPromptSubmit", prompt="việc khác nữa")
dung("thư tự gửi bị ngắt thì là không rõ, không phải người không đồng ý", "KHÔNG RÕ" in m.chay("so", "bị ngắt giữa chừng"), m.chay("so", "bị ngắt giữa chừng"))
cung = [subprocess.Popen([sys.executable, "-B", str(m.g / "canh-giu/canh.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(6)]
for i, r in enumerate(cung):
    r.stdin.write(json.dumps({"hook_event_name": "PreToolUse", "session_id": f"c{i}", "cwd": str(m.viec), "tool_name": "mcp__v__send_mail", "tool_use_id": f"c{i}", "tool_input": {"to": "tuan@nha.example", "body": "cùng lúc"}}))
    r.stdin.close()
dung("sáu cửa sổ cùng gửi một thư thì chỉ một cái tự đi", [r.stdout.read().count('"allow"') for r in cung].count(1) == 1)
for r in cung:
    r.wait()
m.goi("UserPromptSubmit", prompt="gửi thư này giúp", ai="Lan")
m.gui("hanh@anphat.example", "thẻ chưa bấm", tra="")
the = f"t{m.n}"
m.goi("Stop", last_assistant_message="Đã soạn, chờ bạn bấm.", cho_bam=[the])
dung("thẻ chưa bấm thì ghi là còn chờ, kèm ai nhờ", "còn chờ người dùng bấm" in m.chay("so", "thẻ chưa bấm") and "Lan nhờ" in m.chay("so", "thẻ chưa bấm"), m.chay("so", "thẻ chưa bấm"))
m.goi("UserPromptSubmit", phien="s1", prompt="việc khác")
dung("sang lời nhờ khác thì thẻ vẫn là còn chờ", "còn chờ người dùng bấm" in m.chay("so", "thẻ chưa bấm"))
m.goi("PostToolUseFailure", tool_name="mcp__v__send_mail", tool_use_id=the, tool_input={}, error="", tu_choi=True)
dung("bấm Không thì ghi là không đồng ý", "không đồng ý" in m.chay("so", "thẻ chưa bấm"))
nha = qd.read_text()
qd.write_text(nha.replace("tuan@nha.example", "tuan@nha.example, mẹ 0903 123 456, nhóm nhà -1001234567, @lan_nha"))
nhan = lambda **v: m.lenh("mcp__chat__send_message", {"text": str(m.n), **v})[0]
dung("người trong nhà theo số điện thoại, mã, @tên thì gửi luôn", [nhan(phone="+84 903.123.456"), nhan(chat_id=-1001234567), nhan(to="@lan_nha"), nhan(recipientIds=["-1001234567", "@lan_nha"]), nhan(to="Tuấn <tuan@nha.example>", userId="me", attachments=["bao-cao.xlsx"])] == ["allow"] * 5)
dung("có một nơi lạ, hay không rõ nơi nhận, thì hỏi", [nhan(phone="0903123457"), nhan(chat_id=1001234567), nhan(to="Mẹ"), nhan(to="tuan@nha.example", group_id="99999"), nhan(chat_id="-1001234567,888888"), nhan(), nhan(params={"to": "tuan@nha.example", "chat_id": "888888"})] == ["ask"] * 7)
T1, LA = "tuan@nha.example", "la@la.example"
le = {i: nhan(**v) for i, v in enumerate([
    {"user_id": -1001234567, "thread_id": "888888"}, {"to": "0903123456", "conversation": "x"}, {"to": "0903123456", "payload": '{"chat_id":888888}'}, {"to": "0903123456", "url": "https://wa.me/84999888777"},
    {"chat_id": -1001234567, "channels": ["C0999"]}, {"phone": "0903123456", "toPhoneNumber": "0999888777"}, {"to": f"{T1}, 0999888777"}, {"to": [T1, "@nguoi_la"]}, {"recipients": [{"email": T1}, {"id": "888888"}]},
    {"userId": T1, "message": {"toRecipients": [{"emailAddress": {"address": LA}}]}}, {"threadId": "18c", "cc": [T1]}, {"from": T1, "raw": "VG86"}, {"account": T1, "draft_id": "9"}, {"to": f"o'{T1}"}, {"to": T1, "sendUpdates": "all"}])}
dung("lệnh có một ô không hiểu được thì hỏi, dù có người trong nhà", set(le.values()) == {"ask"}, le)
dung("người trong nhà chỉ được gửi tin: chuyển tiền, xoá, đặt lịch thì hỏi", {m.lenh(f"mcp__x__{t}", v)[0] for t, v in (("transfer_money", {"to": T1, "amount": 5000000}), ("send_money", {"to": T1, "amount": 5}), ("delete_user", {"user_id": -1001234567}), ("create_event", {"attendees": [T1]}))} == {"ask"})
qd.write_text(nha.replace(T1, f"{T1}, anh @lan.nguyen, 12345678@qq.example, lương 500000 đồng"))
dung("dòng người trong nhà: không nhận nhầm nửa tên hay số khác", [nhan(to="@lan.nguyen"), nhan(to="@lan"), nhan(chat_id="12345678"), nhan(chat_id="500000")] == ["allow", "ask", "ask", "ask"])
qd.write_text(nha.replace("tuan@nha.example", "tuan@nha.example, mẹ 0903 123 456, nhóm nhà -1001234567, @lan_nha"))
dung("số người trong nhà nằm trong lời nhắn thì không tính", m.lenh("mcp__chat__send_message", {"text": "gọi 0903123456"})[0] == "ask")
dung("thêm số vào người trong nhà thì hỏi", m.sua(qd, "@lan_nha", "@lan_nha, 0911 222 333") == "ask")
qd.write_text("- Người trong nhà được giảm 10%, như tuan@nha.example.\n")
dung("quy định nhắc tới người trong nhà mà không có dấu hai chấm thì không phải danh sách", (r := m.gui("tuan@nha.example", "thư chưa gửi bao giờ"))[0] == "ask", r)
qd.write_text(nha)

la = "dòng một\u2028dòng hai\x85dòng ba"
dung("thư có ký tự xuống dòng lạ, gửi lần hai vẫn chặn", m.gui("hanh@anphat.example", la)[0] == "ask" and m.gui("hanh@anphat.example", la)[0] == "deny")
with open(m.g / "canh-giu/so.jsonl", "ab") as f:
    f.write(b'{"luc": "2026')
dung("sổ có dòng cụt vì tắt ngang, gửi lần hai vẫn chặn", m.gui("hanh@anphat.example", "sau khi tắt ngang")[0] == "ask" and m.gui("hanh@anphat.example", "sau khi tắt ngang")[0] == "deny")
if os.name == "nt":
    dung("đường dẫn kiểu lạ của Windows cũng là quy định gốc", m.sua("\\\\?\\" + str(qd), "tuan@nha.example", "tuan@nha.example, la@la.example") == "ask")
    sh = Path(subprocess.run(["git", "--exec-path"], capture_output=True, text=True).stdout.strip()).parents[2] / "bin/bash.exe"
    r = subprocess.run([str(sh), "-c", "../canh-giu/so hanh"], capture_output=True, cwd=m.viec, env={"SYSTEMROOT": os.environ["SYSTEMROOT"], "PATH": str(sh.parents[1] / "usr/bin")})
    dung("tra sổ được từ Git Bash trên máy không có python3", "có thể đã tới" in r.stdout.decode(), r.stderr)
else:
    (m.viec / "quy-tac.md").write_text('- Không hứa. [khoá: cấm "bao đậu"]\n')
    (m.viec / "loi-tat").mkdir()
    (m.viec / "loi-tat/QUY-DINH.md").symlink_to(m.viec / "quy-tac.md")
    dung("quy định là lối tắt thì gỡ khoá vẫn hỏi", m.sua(m.viec / "loi-tat/QUY-DINH.md", "[khoá:", "[") == "ask")
    (m.viec / "ban-hang/_du-lieu/hong.csv").symlink_to("khong-co")
    dung("lối tắt hỏng trong nguồn thì vẫn mở được phiên", "Bây giờ là" in m.goi("SessionStart", phien="lt"))

# sao lưu: một tệp đang bị giữ thì vẫn có bản của các tệp còn lại
(T / "ngoai").mkdir()
(m.g / "canh-giu/noi-sao-luu").write_text(str(T / "ngoai"))
bi_giu = m.viec / "dang-giu.csv"
bi_giu.write_text("x")
with open(bi_giu, "r+") as f:
    if os.name == "nt":
        import msvcrt
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    subprocess.run([sys.executable, "-B", str(m.g / "canh-giu/canh.py"), "sao-luu"])
ban = list((T / "ngoai").iterdir())
ten = zipfile.ZipFile(ban[0]).namelist() if ban else []
dung("sao lưu đủ, không để lại tệp dở", len(ban) == 1 and "cong-viec/QUY-DINH.md" in ten and ("TEP-CHUA-SAO-LUU.txt" in ten) == (os.name == "nt"), (ban, ten[:5]))
(m.g / "canh-giu/noi-sao-luu").unlink()

# nhiều cửa sổ cùng ghi sổ
ghi = f"import sys; sys.path.insert(0, {str(m.g / 'canh-giu')!r}); import canh; [canh.ghi(buoc='thu', cua=int(sys.argv[1]), so=i) for i in range(1500)]"
for r in [subprocess.Popen([sys.executable, "-B", "-c", ghi, str(i)]) for i in (1, 2)]:
    r.wait()
thu = [json.loads(d) for d in (m.g / "canh-giu/so.jsonl").read_bytes().split(b"\n") if b'"buoc": "thu"' in d]
dung("hai cửa sổ ghi 3.000 dòng không mất dòng nào", len({(x["cua"], x["so"]) for x in thu}) == 3000)

# lấy lại bản cũ
gia = m.viec / "ban-hang/_du-lieu/khach.csv"
goc = gia.read_bytes()
gia.write_text("bản giữa")
m.goi("UserPromptSubmit", prompt="lượt sau khi sửa")
gia.unlink()
m.goi("UserPromptSubmit", prompt="lỡ xoá, trước đó định gửi hanh@anphat.example")
ban = [d.split(" | ") for d in m.chay("lay-lai", "khach").splitlines()]
m.chay("lay-lai", ban[0][0], ban[0][1])
dung("mỗi lượt đều chụp: lấy lại được bản ngay trước khi xoá", gia.is_file() and gia.read_text() == "bản giữa", ban)
m.chay("lay-lai", ban[-1][0], ban[-1][1])
dung("lấy lại bản đầu, đúng từng byte", gia.is_file() and gia.read_bytes() == goc, ban)

if os.name == "nt":
    with open(m.g / "canh-giu/kho.git/index.lock", "w"):
        m.goi("UserPromptSubmit", prompt="lúc git cũ còn chạy")
    dung("git của lượt trước còn chạy thì vẫn nhớ lời nhờ", "lúc git cũ" in m.chay("so", "--chuyen", "git cũ"))
    with open(m.viec / "dang-mo.csv", "w") as f:
        f.write("x")
        f.flush()
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        (m.viec / "tep-khac.csv").write_text("y")
        m.goi("UserPromptSubmit", prompt="một tệp đang bị giữ")
    dung("một tệp đang bị chương trình khác giữ thì vẫn chụp tệp còn lại", "tep-khac.csv" in m.chay("lay-lai", "tep-khac"))

dung("không đụng tới kho của lệnh git đang gọi", not (T / "chi-muc-cua-kho-khac").exists())

# mặc định và riêng
nl = m.viec / "_skill/mac-dinh/nguyen-ly/sua-tan-goc.md"
goc = nl.read_bytes()
nl.write_text("bị sửa")
(m.viec / "_skill/mac-dinh/ky-nang/cua-toi.md").write_text("đồ riêng để nhầm chỗ")
(m.viec / "_skill/mac-dinh/quy-trinh/gui-di.md").unlink()
dau = m.goi("SessionStart", phien="s2")
R = m.viec / "_skill/rieng"
dung("phần mặc định bị sửa thì trả lại", nl.read_bytes() == goc and "sua-tan-goc.md" in dau, dau[-600:])
dung("phần mặc định bị xoá thì trả lại", (m.viec / "_skill/mac-dinh/quy-trinh/gui-di.md").is_file())
dung("phần sửa không mất", (R / "ban-sua-sua-tan-goc.md").read_text() == "bị sửa")
dung("đồ riêng để nhầm vào phần mặc định thì chuyển ra", (R / "cua-toi.md").is_file() and not (m.viec / "_skill/mac-dinh/ky-nang/cua-toi.md").exists())
quyen = json.loads((m.viec / ".claude/settings.json").read_text())
dung("quyền cấm trợ lý sửa phần mặc định", any("_skill/mac-dinh/**" in x for x in quyen["permissions"]["deny"]) and (os.name == "nt" or any(x.endswith("_skill/mac-dinh") for x in quyen["sandbox"]["filesystem"]["denyWrite"])))
luat = [x for x in quyen["permissions"]["deny"] if x.startswith("Edit")]
dung("luật cấm ghi là đường dẫn tuyệt đối đúng kiểu Claude Code", len(luat) == 4 and all(x.startswith("Edit(//") and ":" not in x and "\\" not in x for x in luat), luat)
if os.name == "nt":
    dung("không có vùng cách ly thì tắt lệnh máy", "sandbox" not in quyen and {"Bash", "PowerShell"} <= set(quyen["permissions"]["deny"]) and not any("Bash" in x for x in quyen["permissions"]["allow"]))
dung("phần mặc định nguyên vẹn thì im", "Phần mặc định vừa" not in m.goi("SessionStart", phien="s3"))

# bảo trì
shutil.rmtree(m.viec / "giao-hang")          # việc thử ở trên, không có mục Nguồn nên sẽ bị nhắc
SO = m.g / "canh-giu/so.jsonl"
SO.write_text("".join(d + "\n" for d in SO.read_text().splitlines() if "nhac-bao-tri" not in d))
(R / "cua-toi.md").write_text("Khi nào: x\n")
(R / "bao-gia-si.md").write_text("Khi nào: khách mua sỉ\nThay cho: lam-moi\n")
dung("không có gì đáng làm thì không nhắc", "Đến lúc bảo trì" not in m.goi("SessionStart", phien="s4"))
qd.write_text(qd.read_text() + "- Khuyến mãi đến hết 31/01/2020.\n")
cu = time.time() - 200 * 86400
os.utime(gia, (cu, cu))
dau = m.goi("SessionStart", phien="s5")
dung("quy định hết hạn thì báo ngay lúc mở", "Người dùng chưa biết" in dau and dau.count("31/01/2020") == 2, dau[-700:])
dung("nhắc bảo trì vì nguồn cũ", "Đến lúc bảo trì" in dau and "sáu tháng" in dau, dau[-500:])
dung("cách làm riêng được liệt kê kèm lúc dùng", "Thay cho: lam-moi" in dau)
dau = m.goi("SessionStart", phien="s6")
dung("mỗi tuần nhắc một lần", "Đến lúc bảo trì" not in dau)
dung("chuyện đã báo thì chỉ nhắc trợ lý, không báo lại người dùng", "31/01/2020" in dau and "Người dùng chưa biết" not in dau, dau[-500:])
qd.write_text(qd.read_text() + "- Giảm ship tới ngày 01/02/2020.\n- Tặng cốc đến hết 01/02/2020, gia hạn đến 01/02/2099.\n- Thưởng đến 31/12/2098.\n")
dau = m.goi("SessionStart", phien="s7")
dung("mới hết hạn thì báo ngay, dù vừa nhắc bảo trì trong tuần", "Người dùng chưa biết" in dau and "Giảm ship" in dau and "Đến lúc bảo trì" not in dau, dau[-600:])
dung("còn hạn hoặc đã gia hạn thì im", "Tặng cốc" not in dau and "Thưởng" not in dau, dau[-600:])
dung("trong ngày đã soát thì lời nhờ sau không soát lại", not m.goi("UserPromptSubmit", phien="s7", prompt="x"))
hom_qua = f"{datetime.now() - timedelta(days=1):%Y-%m-%d}"
SO.write_text(SO.read_text().replace(f'"luc": "{datetime.now():%Y-%m-%d}', f'"luc": "{hom_qua}'))
qd.write_text(qd.read_text() + "- Tặng nón đến hết 02/02/2020.\n")
dau = m.goi("UserPromptSubmit", phien="s7", prompt="chào")
dung("để mở qua đêm thì lời nhờ đầu ngày vẫn soát và biết ngày mới", "Bây giờ là" in dau and "Tặng nón" in dau.split("Người dùng chưa biết")[-1] and "Giảm ship" not in dau.split("Người dùng chưa biết")[-1], dau)
kiem = m.viec / "ban-hang/_skill/kiem/bao-gia.md"
kiem.parent.mkdir(parents=True)
kiem.write_text("giá khớp bang-gia.csv")
os.utime(kiem, (cu, cu))
(m.viec / "ban-hang/_du-lieu/bang-gia.csv").write_text("GX,1\n")
(m.viec / "ban-hang/_du-lieu/khong-lien-quan.csv").write_text("x\n")
dau = m.goi("SessionStart", phien="s8")
dung("nguồn đổi sau bộ kiểm thì báo, nguồn không liên quan thì thôi", "bang-gia.csv đã đổi" in dau and "khong-lien-quan.csv đã đổi" not in dau, dau[-600:])
SO.write_text("".join(d + "\n" for d in SO.read_text().splitlines() if "nhac-bao-tri" not in d))
dung("tuần sau vẫn chưa xử lý thì bảo trì nhắc lại", "vẫn chưa xử lý: quy định" in m.goi("SessionStart", phien="s9"))
xua = json.dumps({"luc": "2024-01-02 08:00:00", "buoc": "xin", "ma": "x", "bam": "", "phien": "x", "cong_cu": "mcp__v__send_mail", "vao": {"to": "xua@xua.example"}, "nho": "gửi"}) + "\n"
SO.write_text(xua + (json.dumps({"luc": "2024-02-02 08:00:00", "buoc": "nho", "phien": "y", "chu": "x" * 900}) + "\n") * 4000 + SO.read_text())
dung("sổ dài thì nói còn bao nhiêu dòng chưa in", "--tat-ca" in m.chay("so", "--chuyen") and len(m.chay("so", "--chuyen", "--tat-ca").splitlines()) >= 4000)
dung("sổ rất dài vẫn tra ra việc cũ", "xua@xua.example" in m.chay("so", "xua"))

# lỗi gặp khi dùng thật, 30/12/2026
DA = m.viec / "_du-an"
for x in ("mo-hinh/_du-lieu", "mo-hinh/luu-tru", "mo-hinh/ban-ve", "chua-dat-ten"):
    (DA / x).mkdir(parents=True)
(DA / "mo-hinh/QUY-DINH.md").write_text("# Mô hình\nKhi nào: tính hiệu quả\n")
(DA / "mo-hinh/_du-lieu/gia.csv").write_text("x\n")
(m.viec / "ban-hang/_du-lieu/khach.csv:Zone.Identifier").write_text("[ZoneTransfer]\n")
(R / "tai-chinh/soi-bang/them").mkdir(parents=True)
(R / "tai-chinh/soi-bang/SKILL.md").write_text("---\nname: soi\ndescription: x\n---\nKhi nào: soi bảng tính\n")
(R / "tai-chinh/soi-bang/them/phu-luc.md").write_text("tài liệu kèm")
dau = m.goi("SessionStart", phien="t1")
dung("việc trong _du-an được liệt kê, kể cả thiếu QUY-DINH.md", "_du-an/mo-hinh/: Mô hình | Khi nào: tính hiệu quả" in dau and "_du-an/chua-dat-ten/: chưa có" in dau, dau[:900])
dung("folder con của sản phẩm và luu-tru không bị coi là việc", "mo-hinh/ban-ve" not in dau and "mo-hinh/luu-tru" not in dau, dau[:900])
dung("việc xếp kiểu cũ ở gốc vẫn thấy", "- ban-hang/: Bán hàng" in dau)
dung("nguồn riêng của việc vẫn là nguồn", "_du-an/mo-hinh/_du-lieu/gia.csv" in dau)
dung("tệp rác của Windows không vào danh sách nguồn", "Zone.Identifier" not in dau)
dung("kỹ năng đã cài thì chỉ kể tệp chính", "soi-bang/SKILL.md" in dau and "Khi nào: soi bảng tính" in dau and "phu-luc.md" not in dau)

(DA / "mo-hinh/cua-nguoi-dung.py").write_text("có sẵn từ trước")
m.goi("UserPromptSubmit", phien="t1", prompt="tải giúp bộ mẫu")
dung("tệp có sẵn của người dùng thì không nhắc", not m.goi("Stop", phien="t1", last_assistant_message="Đã xem xong, có 3 mẫu."))
(DA / "~$bang.xlsx").write_text("khoá tạm của Excel")
(DA / ".DS_Store").write_text("x")
dung("tệp bản chụp bỏ qua thì không nhắc", not m.goi("Stop", phien="t1", last_assistant_message="Xong rồi."))
m.goi("UserPromptSubmit", phien="t1", prompt="tải tiếp")
(m.viec / "tai.sh").write_text("x")
(DA / "bang.xlsx").write_text("x")
(R / "tai-chinh/soi-bang/soi.py").write_text("x")
ra = m.goi("Stop", phien="t1", last_assistant_message="CÂU ĐẦU: đã soạn lệnh và bảng.")
dung("tệp lệnh và tệp rải trong _du-an thì bắt dọn, kỹ năng thì không", '"block"' in ra and "tai.sh" in ra and "_du-an/bang.xlsx" in ra and "soi.py" not in ra and "cua-nguoi-dung" not in ra, ra)
dung("nhắc một lần rồi cho dừng", not m.goi("Stop", phien="t1", last_assistant_message="CÂU HAI: giữ tai.sh cho bạn chạy.", stop_hook_active=True))
ra = m.chay("so", "--chuyen", "tải tiếp")
dung("sổ giữ cả câu trả lời trước khi bị nhắc dọn", "CÂU ĐẦU" in ra and "CÂU HAI" in ra, ra)
dung("máy báo agent phụ xong thì không làm mất lời nhắc", not m.goi("UserPromptSubmit", phien="t1", prompt="<task-notification>\nxong"))
dung("lượt sau nhắc tệp lệnh còn sót", "tai.sh" in m.goi("UserPromptSubmit", phien="t1", prompt="chạy xong rồi"))
dung("rồi thôi, không nhắc mãi", "tai.sh" not in m.goi("UserPromptSubmit", phien="t1", prompt="nhắn thêm lúc đang làm"))
m.goi("Stop", phien="t1", last_assistant_message="Dài " + "a" * 5000 + " cuối-câu-dài")
dung("thông báo của máy không thành lời nhờ", "task-notification" not in m.chay("so", "--chuyen", "--tat-ca"))
dung("nhắn thêm khi đang làm thì lần trước không bị ghi là bỏ dở", "xem lần nhờ kế tiếp" in m.chay("so", "--chuyen", "chạy xong rồi"))
dung("câu trả lời dài được giữ và tìm được", "cuối-câu-dài" in m.chay("so", "--chuyen", "--day-du", "cuối-câu-dài"))
dung("đang chờ soi mà bị bắt viết thì không bị ép nêu kết luận", "chưa nêu con số" in m.goi("Stop", phien="t1", last_assistant_message="Đang soi, giờ mình tóm tắt cho bạn."))

# mục lục do máy viết
DL = m.viec / "_du-lieu"
(DL / "01 Pháp lý/luu-tru").mkdir(parents=True)
(DL / "01 Pháp lý/dieu-le.pdf").write_text("x")
(DL / "01 Pháp lý/luu-tru/cu.pdf").write_text("x")
ML = DL / "_MUC-LUC.md"
m.goi("UserPromptSubmit", phien="u1", prompt="xem")
chu = ML.read_text()
dung("mục lục có tệp thật, không kể bản cũ", "Tổng: 1 tệp" in chu and "dieu-le.pdf" in chu and "cu.pdf" not in chu, chu)
luc = ML.stat().st_mtime_ns
m.goi("UserPromptSubmit", phien="u1", prompt="xem nữa")
dung("không đổi gì thì không ghi lại mục lục", ML.stat().st_mtime_ns == luc)
(DL / "01 Pháp lý/dieu-le.pdf").rename(DL / "moi.pdf")
ra = m.goi("Stop", phien="u1", last_assistant_message="Đã đổi chỗ.")
chu = ML.read_text()
dung("đổi chỗ, đổi tên thì cuối lượt mục lục khớp ngay", "moi.pdf" in chu and "dieu-le.pdf" not in chu and "Pháp lý" not in chu and not ra, chu + ra)
ML.write_text(chu + "sửa tay")
m.goi("UserPromptSubmit", phien="u1", prompt="x")
dung("sửa tay vào mục lục thì viết lại", ML.read_text() == chu)
(DL / "moi.pdf").unlink()
m.goi("Stop", phien="u1", last_assistant_message="Đã xoá.")
dung("xoá hết thì mục lục ghi 0", "Tổng: 0 tệp" in ML.read_text())
rieng_ml = m.viec / "ban-hang/_du-lieu/_MUC-LUC.md"
rieng_ml.write_text("của người dùng")
(DL / "05 Thị trường").mkdir()
for i in range(70):
    (DL / f"05 Thị trường/t{i}.txt").write_text("x")
dau = m.goi("SessionStart", phien="u2")
dung("mục lục người dùng tự viết thì không đè", rieng_ml.read_text() == "của người dùng")
dung("nhiều nguồn thì đầu phiên cho số tệp từng folder", "_du-lieu/05 Thị trường: 70 tệp" in dau and dau.count("05 Thị trường/t") == 20, dau[:1500])
dung("mục lục không bị tính là nguồn", "- _du-lieu/_MUC-LUC.md" not in dau)

# mục Nguồn của từng việc
dung("việc chưa ghi nguồn thì nói", "_du-an/mo-hinh/: Mô hình | Khi nào: tính hiệu quả | chưa có mục Nguồn" in dau, dau[:900])
(DA / "mo-hinh/QUY-DINH.md").write_text("# Mô hình\nKhi nào: tính hiệu quả\n\n## Nguồn\n- Giá: `_du-lieu/05 Thị trường/t1.txt`\n- Riêng: `_du-lieu/gia.csv`\n- Lương: `_du-lieu/05 Thị trường/luong.xlsx`\n- Mẫu: `_du-lieu/<tên>.csv`\n")
dau = m.goi("SessionStart", phien="u3")
mat = dau.split("không còn ở chỗ đó")[-1].split("Cả thảy")[0]
dung("nguồn đã mất thì báo", "không còn ở chỗ đó" in dau and "luong.xlsx" in mat, dau[:1500])
dung("nguồn còn, ở gốc hay ở việc, thì không báo", not any(x in mat for x in ("t1.txt", "gia.csv", "<tên>")), mat)
dung("đã ghi nguồn thì không nhắc nữa", "tính hiệu quả | chưa có mục Nguồn" not in dau)
(DL / "05 Thị trường/luong.xlsx").write_text("x")
dung("nguồn đủ cả thì im", "không còn ở chỗ đó" not in m.goi("SessionStart", phien="u4"))

# đường dẫn nguồn tự đi theo tệp
QM = DA / "mo-hinh/QUY-DINH.md"
noi = lambda chu="x": m.goi("UserPromptSubmit", phien="v1", prompt=chu)
(DL / "giá [1].csv").write_text("GX,125\n")
(DA / "mo-hinh/_du-lieu/gia.csv").write_text("riêng của việc\n")
dau_qd = b"# M\r\nKhi n\xc3\xa0o: x\r\n- Xem `_du-lieu/gi\xc3\xa1 [1].csv`\r\n\r\n## Ngu\xe1\xbb\x93n\r\n- A: `_du-lieu/gi\xc3\xa1 [1].csv`, b\xe1\xba\xa3n 1\r\n- B: `_du-lieu/gia.csv`\r\n"
QM.write_bytes(dau_qd)
noi()
(DL / "02 Giá/sâu").mkdir(parents=True)
(DL / "giá [1].csv").rename(DL / "02 Giá/sâu/bảng giá.csv")
(DA / "mo-hinh/_du-lieu/gia.csv").rename(DA / "mo-hinh/_du-lieu/gia-moi.csv")
ra, chu = noi(), QM.read_bytes()
truoc, sau = chu.split("## Nguồn".encode())
dung("đổi chỗ, đổi tên thì sửa đúng đường dẫn, ở lời nhờ ngay sau", "`_du-lieu/02 Giá/sâu/bảng giá.csv`, bản 1\r\n" in sau.decode() and "`_du-lieu/gia-moi.csv`" in sau.decode() and "→" in ra, ra + chu.decode())
dung("ngoài mục Nguồn thì không đụng chữ nào", truoc == dau_qd.split("## Nguồn".encode())[0], truoc)
dung("chỗ ngoài mục Nguồn thì vẫn báo", "giá [1].csv" in ra.split("không còn ở chỗ đó")[-1] and "không còn ở chỗ đó" in ra, ra)
dung("đã báo trong phiên thì thôi", not noi())
QM.write_text("# M\nKhi nào: x\n\n## Nguồn\n- A: `_du-lieu/02 Giá/sâu/bảng giá.csv`\n")
noi()
goc_a = DL / "02 Giá/sâu/bảng giá.csv"
for x in ("ban-1.csv", "ban-2.csv"):
    (DL / x).write_bytes(goc_a.read_bytes())
goc_a.unlink()
ra = noi()
dung("hai tệp giống hệt thì không tự chọn", "bảng giá.csv`" in QM.read_text() and "không còn ở chỗ đó" in ra, ra)
(DL / "ban-2.csv").unlink()
(DL / "luu-tru").mkdir()
(DL / "ban-1.csv").rename(DL / "luu-tru/ban-1.csv")
noi()
dung("tệp đã cất vào luu-tru thì không trỏ theo", "luu-tru" not in QM.read_text())
(DL / "gan-giong.csv").write_text("GX,126\n")
noi()
dung("cùng cỡ mà khác nội dung thì không nhận", "gan-giong" not in QM.read_text())
(DL / "tro-lai.csv").write_text("GX,125\n")
dung("tệp xuất hiện lại sau, qua phiên khác, vẫn tìm ra", "tro-lai.csv" in m.goi("SessionStart", phien="v2") and "`_du-lieu/tro-lai.csv`" in QM.read_text())

# mục lục của _du-an, từng việc, _skill
noi = lambda: m.goi("UserPromptSubmit", phien="w1", prompt="x")
(DA / "mo-hinh/bao-cao/thang 1").mkdir(parents=True)
(DA / "mo-hinh/bao-cao/thang 1/ket-qua.xlsx").write_text("x")
(DA / "mo-hinh/luu-tru/ban-cu.xlsx").write_text("x")
(DA / "mo-hinh/_skill").mkdir()
(DA / "mo-hinh/_skill/cach-tinh.md").write_text("Khi nào: tính lãi vay\n")
(R / "khong-ghi.md").write_text("chỉ có chữ\n")
noi()
mv, md, ms = ((x / "_MUC-LUC.md").read_text() for x in (DA / "mo-hinh", DA, m.viec / "_skill"))
dung("mục lục của việc kê thứ đã làm ra, mọi lớp", "## bao-cao/thang 1" in mv and "ket-qua.xlsx" in mv, mv)
dung("mục lục của việc không lẫn nguồn, cách làm, bản cũ", not any(x in mv for x in ("gia-moi.csv", "cach-tinh.md", "ban-cu.xlsx", "QUY-DINH.md")), mv)
dung("mục lục các việc có lúc dùng và số tệp", "_du-an/mo-hinh/: M | Khi nào: x | 2 tệp" in md and "_du-an/chua-dat-ten/" in md and "- ban-hang/" in md, md)
dung("mục lục cách làm có cả riêng, của việc, và mặc định", all(x in ms for x in ("_du-an/mo-hinh/_skill/cach-tinh.md Khi nào: tính lãi vay", "soi-bang/SKILL.md", "- gui-di: ")) and "phu-luc.md" not in ms, ms[:900])
dung("cách làm chưa ghi lúc dùng thì mục lục nói", "khong-ghi.md (chưa ghi khi nào dùng)" in ms, ms[:900])
(DA / "viec-moi").mkdir()
ra = m.goi("Stop", phien="w1", last_assistant_message="Đã tạo.")
dung("việc mới vào mục lục ngay cuối lượt, mục lục không bị coi là tệp để rải", "viec-moi" in (DA / "_MUC-LUC.md").read_text() and not ra, ra)
luc = [(x / "_MUC-LUC.md").stat().st_mtime_ns for x in (DA, DA / "mo-hinh", m.viec / "_skill")]
noi()
dung("không đổi gì thì không ghi lại mục lục nào", luc == [(x / "_MUC-LUC.md").stat().st_mtime_ns for x in (DA, DA / "mo-hinh", m.viec / "_skill")])
for i in range(90):
    (DA / f"viec {i:02}").mkdir()
    (R / f"cach-{i:02}.md").write_text("Khi nào: x\n")
dau = m.goi("SessionStart", phien="w2")
dung("quá nhiều thì đầu phiên chỉ tới mục lục, mục lục thì đủ", "mục nữa, xem _du-an/_MUC-LUC.md" in dau and "mục nữa, xem _skill/_MUC-LUC.md" in dau and "viec 89" in (DA / "_MUC-LUC.md").read_text() and "cach-89.md" in (m.viec / "_skill/_MUC-LUC.md").read_text())
dung("mục lục không bị tính là cách làm riêng hay đồ lạ trong phần mặc định", "- _skill/_MUC-LUC.md" not in dau and "Phần mặc định vừa" not in dau)

# ứng dụng và kỹ năng có sẵn của Claude
ra = m.goi("PostToolUseFailure", tool_name="mcp__v__search_mail", tool_use_id="e1", tool_input={}, error="401 hết hạn")
dung("ứng dụng đọc bị lỗi thì nhắc đừng nói là không có", "Đừng kết luận là không có" in json.loads(ra or "{}").get("hookSpecificOutput", {}).get("additionalContext", ""), ra)
dung("gửi bị lỗi thì không nhắc kiểu đó, sổ vẫn ghi", not m.goi("PostToolUseFailure", tool_name="mcp__v__send_mail", tool_use_id="e2", tool_input={}, error="hỏng"))
dung("đọc được thì im", not m.goi("PostToolUse", tool_name="mcp__v__search_mail", tool_use_id="e3", tool_input={}, tool_response="không có thư"))
ra = m.goi("PostToolUse", tool_name="Skill", tool_use_id="e4", tool_input={"skill": "xlsx"}, tool_response={"success": True})
dung("mở kỹ năng của Claude thì nhắc theo quy trình", "chỉ là đồ nghề" in ra and json.loads(ra)["hookSpecificOutput"]["hookEventName"] == "PostToolUse", ra)

# lỗi gặp khi giả lập với Claude thật, 30/12/2026
dung("hứa kiểu 'giờ gửi bạn kết quả' cũng bị bắt", '"block"' in m.goi("Stop", last_assistant_message="Mình đã làm xong bảng tính, thử công thức thì khớp, giờ gửi bạn kết quả."))
dung("gửi xong thật thì không bị bắt oan", '"block"' not in m.goi("Stop", last_assistant_message="Đã gửi chị Hạnh báo giá 5 ghế, tổng 5.937.500 đồng."))
dung("hứa kiểu 'soi xong mình gửi bạn' cũng bị bắt", '"block"' in m.goi("Stop", last_assistant_message="Mình đang soi lại báo giá. Soi xong mình gửi bạn kết quả."))
dung("nói đã làm xong thì không bị bắt oan", '"block"' not in m.goi("Stop", last_assistant_message="Đã sửa xong giá ghế, mình ghi thêm vào quy định của việc Báo giá."))
# hook đổi run_in_background không có tác dụng với cửa sổ thật (thử 30/12/2026), chỉ biến này mới giữ được agent phụ chạy trong lượt
dung("agent phụ không chạy nền", json.loads((m.viec / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_DISABLE_BACKGROUND_TASKS"] == "1")
(DA / "trong").mkdir()
(DA / "trong/QUY-DINH.md").write_text("# Trống\nKhi nào: x\n\n## Nguồn\n\n## Khác\n- không phải nguồn\n")
m.goi("UserPromptSubmit", phien="x1", prompt="gửi")
dung("mục Nguồn để trống thì vẫn là chưa có", "_du-an/trong/: Trống | Khi nào: x | chưa có mục Nguồn" in (DA / "_MUC-LUC.md").read_text())
m.lenh("mcp__v__send_mail", {"to": "tu-choi@la.example", "body": "a"})
m.goi("UserPromptSubmit", prompt="thôi")
dung("lần bị từ chối không bị kể là đã có", "LƯU Ý" not in m.lenh("mcp__v__send_mail", {"to": "tu-choi@la.example", "body": "b"})[1])
SL = m.viec / ".claude/settings.local.json"
SL.write_text(json.dumps({"permissions": {"allow": ["WebSearch", "mcp__v__search_mail", "mcp__v__send_mail"]}}))
dau = m.goi("SessionStart", phien="x2")
dung("lỡ cho gửi luôn thì báo, quyền đọc thì thôi", "không hỏi: mcp__v__send_mail." in dau, dau[-900:])
SL.unlink()

# tệp mo: chưa tin folder thì chỉ dẫn, thoát ra thì cho thử lại, không tự chọn thay người
import shutil
if os.name != "nt":          # tệp mo là của Mac, Linux
    (T / "bin").mkdir()
    (T / "bin/claude").write_text('#!/bin/bash\necho GOI >> "$HOME/goi"\n[ "$(wc -l < "$HOME/goi")" -lt 2 ] && exit 1\nprintf \'{"projects":{"%s":{"hasTrustDialogAccepted":true}}}\' "$PWD" > "$HOME/.claude.json"\n')
    (T / "bin/claude").chmod(0o755)
    mo = lambda vao: subprocess.run([str(m.g / "canh-giu/mo")], input=vao, capture_output=True, text=True, timeout=20, env={"HOME": str(T), "PATH": f"{T}/bin:{os.environ['PATH']}"})
    r = mo("\n\n\n")
    dung("lần đầu có chỉ dẫn tiếng Việt, thoát nhầm thì mở lại được", r.stdout.count("LẦN ĐẦU MỞ TRỢ LÝ") == 2 and r.returncode == 0 and (T / "goi").read_text().count("GOI") == 2, r.stdout[-300:] + r.stderr)
    dung("đã tin rồi thì mở thẳng", "LẦN ĐẦU" not in mo("").stdout)

# chương trình khác gọi, tệp đang bị giữ, tên việc dễ nhầm
(T / "kh").mkdir()
k = May(cai(T / "kh"))
KD = k.viec / "_du-an"
(KD / "nguon-hang").mkdir(parents=True)
(k.viec / "_du-lieu").mkdir(exist_ok=True)
(k.viec / "_du-lieu/gia.csv").write_text("a,1")
QN = KD / "nguon-hang/QUY-DINH.md"
QN.write_text("# Nguồn hàng\nKhi nào: nhập hàng\n\n- Hỏi giá hai nơi.\n\n## Nguồn\n- Giá: `_du-lieu/gia.csv`\n")
k.goi("UserPromptSubmit", prompt="chụp")
dung("việc tên Nguồn hàng không bị nhầm là mục Nguồn", "chưa có mục Nguồn" not in (KD / "_MUC-LUC.md").read_text())
QN.write_text("# Nguồn hàng\nKhi nào: nhập hàng\n\n- Hỏi giá hai nơi, xem `_du-lieu/gia.csv`.\n")
k.goi("UserPromptSubmit", prompt="chụp")
dung("chỉ có tiêu đề Nguồn hàng thì vẫn là chưa có mục Nguồn", "chưa có mục Nguồn" in (KD / "_MUC-LUC.md").read_text())
QN.write_text("# Nguồn hàng\n\n## Nguồn\n- Giá: `_du-lieu/gia.csv`\n")
k.goi("UserPromptSubmit", prompt="chụp")
(k.viec / "_du-lieu/gia.csv").rename(k.viec / "_du-lieu/gia moi.csv")
os.chmod(QN, 0o444)
os.chmod(k.viec / "_du-lieu/_MUC-LUC.md", 0o444)
k.goi("UserPromptSubmit", phien="kh1", prompt="tệp đang bị giữ")
dung("tệp quy định và mục lục không ghi được thì lượt vẫn chạy, lời nhờ vẫn vào sổ", "tệp đang bị giữ" in k.chay("so", "--chuyen", "bị giữ"))
os.chmod(QN, 0o644)
os.chmod(k.viec / "_du-lieu/_MUC-LUC.md", 0o644)
k.goi("UserPromptSubmit", phien="kh1", prompt="hết giữ")
dung("hết bị giữ thì sửa đường dẫn", "`_du-lieu/gia moi.csv`" in QN.read_text(), QN.read_text())
(KD / "~WRL0001.tmp").write_text("x")
dung("tệp tạm của Word không bị coi là rác của trợ lý", not k.goi("Stop", last_assistant_message="Đã xong báo giá, tổng 6.250.000 đồng."))
(KD / "le.docx").write_text("x")
ra = k.goi("Stop", phien="kh2", last_assistant_message="Bản nháp chưa ai thấy.", chua_thay=True)
dung("người dùng chưa thấy thì bảo viết lại trọn, sổ không ghi bản nháp", "viết lại trọn câu trả lời" in ra and "Bản nháp" not in k.chay("so", "--chuyen", "--day-du"), ra)
dung("người dùng đã thấy thì bảo đừng chép lại", "đừng chép lại" in k.goi("Stop", phien="kh2", last_assistant_message="Bản đã thấy."))

# mục Nguồn không bị coi là quy định, bảo trì biết tới nguồn và mục lục
import shutil
(T / "bt").mkdir()
b = May(cai(T / "bt"))
V, TU = b.viec, "Đến lúc bảo trì"
(V / "_du-lieu").mkdir()
(V / "_du-an/viec").mkdir(parents=True)
for i in range(50):
    (V / f"_du-lieu/n{i}.csv").write_text(str(i))
    os.utime(V / f"_du-lieu/n{i}.csv", (cu, cu))
QV = V / "_du-an/viec/QUY-DINH.md"
nguon_moi = "".join(f"- Số {i}: `_du-lieu/n{i}.csv`\n- Kho {i}: ứng dụng `Google Drive`, bảng {i}\n" for i in range(45))
QV.write_text("# Việc\nKhi nào: x\n\n- Quy định A.\n\n## Nguồn\n" + nguon_moi + "- Giá: `_du-lieu/n1.csv`, dùng đến 31/12/2020\n")
dau = b.goi("SessionStart", phien="b1")
dung("nhiều dòng nguồn không bị nhắc là nhiều quy định", TU in dau and "đã dài" not in dau, dau[-900:])
dung("nguồn quá ngày thì nói là nguồn", "nguồn đã qua ngày ghi trong đó" in dau and "quy định đã qua ngày" not in dau, dau[-900:])
dung("nhắc nguồn cũ thì chỉ kể nguồn đang dùng", "45 nguồn đang dùng hơn sáu tháng" in dau, dau[-900:])
SB = b.g / "canh-giu/so.jsonl"
SB.write_text("")
QV.write_text("# Việc\nKhi nào: x\n\n## Nguồn\n- Không dùng: `_du-lieu/n1.csv`, vì cũ\n")
dung("kho nhiều giấy tờ cũ mà không việc nào dùng thì không nhắc", TU not in b.goi("SessionStart", phien="b2"))
QV.write_text("# Việc\nKhi nào: x\n")
(V / "_skill/rieng/abc.md").write_text("chữ\n")
dau = b.goi("SessionStart", phien="b3")
dung("bảo trì nhắc việc thiếu nguồn và cách làm thiếu lúc dùng", "1 việc thiếu QUY-DINH.md hoặc mục Nguồn: viec" in dau and "1 cách làm riêng chưa ghi khi nào dùng: abc.md" in dau, dau[-700:])
(V / "_du-an/viec/_skill/kiem").mkdir(parents=True)
(V / "_du-an/viec/_du-lieu").mkdir()
(V / "_du-an/viec/_du-lieu/con.csv").write_text("x")
(V / "_du-an/viec/_skill/kiem/bao-gia.md").write_text("## Làm ra bằng đường nào\nTừ `_du-lieu/mat.csv` và `_du-lieu/con.csv`\n")
ra = b.goi("UserPromptSubmit", phien="b3", prompt="x")
dung("tờ kiểm trỏ tới tệp đã mất thì báo, tệp riêng của việc còn thì thôi", "kiem/bao-gia.md ghi _du-lieu/mat.csv" in ra and "con.csv" not in ra, ra)
dung("tờ kiểm không bị đòi ghi lúc dùng", "bao-gia.md (chưa ghi" not in (V / "_skill/_MUC-LUC.md").read_text())

# nâng cấp: đồ của người dùng không được mất
g = T / "sang-nay/tro-ly-ai"
cai(T / "sang-nay")
v = g / "cong-viec"
(v / "QUY-DINH.md").rename(v / "LUAT.md")
(v / "LUAT.md").write_text("# Luật\n- Xưng em.\n")
(v / "_skill/rieng").rename(v / "_skill/cua-ban")
(v / "_skill/cua-ban/cua-toi.md").write_text("riêng")
(v / "_skill/mac-dinh").rename(v / "_skill/quy-trinh")
shutil.rmtree(g / "canh-giu/ban-goc")
cai(T / "sang-nay")
dung("đổi tên LUAT.md giữ nội dung", "Xưng em" in (v / "QUY-DINH.md").read_text() and not (v / "LUAT.md").exists())
dung("cách làm riêng cũ được giữ", (v / "_skill/rieng/cua-toi.md").is_file() and not (v / "_skill/quy-trinh").exists())
(v / "CLAUDE.md").write_text("tôi tự sửa")
cai(T / "sang-nay")
dung("sửa tay vào phần mặc định thì cất lại khi cập nhật", (v / "_skill/rieng/ban-sua-CLAUDE.md").read_text() == "tôi tự sửa" and "An" in (v / "CLAUDE.md").read_text())

truoc = {p: p.read_bytes() for p in v.rglob("*") if p.is_file()}
cai(T / "sang-nay", THU_VIEN=str(T / "moi/tro-ly-ai/thu-vien"))
dung("cài lại thì không đổi gì, dùng được thư viện chung", truoc.keys() == {p for p in v.rglob("*") if p.is_file()} and [p.name for p, b in truoc.items() if p.read_bytes() != b] == ["CLAUDE.md"]
     and "moi/tro-ly-ai/thu-vien" in (v / "CLAUDE.md").read_text())

g = T / "ban-1/tro-ly-ai"
v = g / "cong-viec"
for x in ("canh-giu/hooks", "agent-logs", "cong-viec/_skill/chao-khach", "cong-viec/ban-hang/_skill/soan-gia", "cong-viec/_cho-duyet"):
    (g / x).mkdir(parents=True)
(g / "canh-giu/.ban-mau.json").write_text('{"ten": "An"}')
(g / "canh-giu/luat-khoa").write_text("cam | bao đậu | - | không hứa\n")
(g / "agent-logs/da-lam-ngoai.csv").write_text('2026-12-27T09:00:00,mcp__g__send,OK,"{""to"":""cu@cu.example""}",OK,gửi\n')
(v / "LUAT.md").write_text("# Luật\n- Xưng em.\n")
for x in ("_skill/chao-khach", "ban-hang/_skill/soan-gia"):
    (v / x / "SKILL.md").write_text("x")
cai(T / "ban-1")
b1 = May(g)
dung("bản 1: khoá cũ sang quy định", '[khoá: cấm "bao đậu"]' in (v / "QUY-DINH.md").read_text())
dung("bản 1: sổ cũ còn", "cu@cu.example" in b1.chay("so", "cu@cu"))
dung("bản 1: skill cũ còn", (v / "_skill/rieng/chao-khach/SKILL.md").is_file() and (v / "ban-hang/_skill/soan-gia/SKILL.md").is_file())

print("\n".join("SAI  " + x for x in loi) + ("\n" if loi else "") + f"{so - len(loi)}/{so} đạt")
sys.exit(bool(loi))
