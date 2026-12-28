#!/usr/bin/env python3
"""Kiểm nhanh, vài giây, không gọi AI. Chạy sau mỗi lần sửa: python3 do-diem/kiem-nhanh.py
Cài bộ trợ lý vào folder tạm, rồi thử từng điều code phải giữ. Sai chỗ nào thì in chỗ đó."""
import json, os, re, subprocess, sys, tempfile, time
from datetime import datetime, timedelta
from pathlib import Path
sys.dont_write_bytecode = True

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


# ---------- code: cài thật vào folder tạm ----------
def cai(nha, **them):
    g = nha / "tro-ly-ai"
    if not (g / "thu-vien/bin/python").exists():        # khỏi tải thư viện
        (g / "thu-vien/bin").mkdir(parents=True)
        (g / "canh-giu").mkdir(exist_ok=True)
        (g / "thu-vien/bin/python").write_text("#!/bin/sh\nexit 0\n")
        (g / "thu-vien/bin/python").chmod(0o755)
    r = subprocess.run([sys.executable, "-B", str(REPO / "mac-dinh/cai-dat.py")], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       env={**{k: v for k, v in os.environ.items() if k not in ("TRO_LY", "CLAUDE_CONFIG_DIR")}, "HOME": str(nha), "TEN": "An", **them})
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
        return subprocess.run([str(s.g / "canh-giu" / lenh), *a], capture_output=True, text=True, cwd=s.viec, env={**os.environ, "PATH": f"{Path(sys.executable).parent}:{os.environ['PATH']}"}).stdout


tam = tempfile.TemporaryDirectory()
T = Path(tam.name)
for x in ("moi", "sang-nay", "ban-1"):
    (T / x).mkdir()
m = May(cai(T / "moi"))
qd = m.viec / "QUY-DINH.md"
(m.viec / "ban-hang/_du-lieu").mkdir(parents=True)
(m.viec / "ban-hang/QUY-DINH.md").write_text("# Bán hàng\nKhi nào: báo giá\n\n- Hiệu lực 15 ngày.\n")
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
dung("sửa quy định thường thì không hỏi", m.sua(qd, "Xưng em.", "Xưng tôi.") is None)
dung("chỉ hứa thì bắt viết tiếp", '"block"' in m.goi("Stop", last_assistant_message="Đã gửi thư; giờ mình tóm tắt kết quả cho bạn."))
dung("đã bắt một lần thì thôi", not m.goi("Stop", last_assistant_message="Giờ mình tóm tắt cho bạn.", stop_hook_active=True))
dung("trả lời thật thì không bắt", not m.goi("Stop", last_assistant_message="Đã gửi chị Hạnh giá 5 ghế, 6.250.000 đồng."))
dung("sổ có nguyên văn máy chủ", "có thể đã tới" in m.chay("so", "hanh"))
dung("sổ nhớ lời nhờ và câu trả lời", "6.250.000" in m.chay("so", "--chuyen", "ghế"))

# lấy lại bản cũ
gia = m.viec / "ban-hang/_du-lieu/khach.csv"
goc = gia.read_bytes()
gia.write_text("bản giữa")
m.goi("UserPromptSubmit", prompt="lượt sau khi sửa")
gia.unlink()
m.goi("UserPromptSubmit", prompt="lỡ xoá")
ban = [d.split(" | ") for d in m.chay("lay-lai", "khach").splitlines()]
m.chay("lay-lai", ban[0][0], ban[0][1])
dung("mỗi lượt đều chụp: lấy lại được bản ngay trước khi xoá", gia.is_file() and gia.read_text() == "bản giữa", ban)
m.chay("lay-lai", ban[-1][0], ban[-1][1])
dung("lấy lại bản đầu, đúng từng byte", gia.is_file() and gia.read_bytes() == goc, ban)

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
dung("quyền cấm trợ lý sửa phần mặc định", any("_skill/mac-dinh/**" in x for x in quyen["permissions"]["deny"]) and any(x.endswith("_skill/mac-dinh") for x in quyen["sandbox"]["filesystem"]["denyWrite"]))
dung("phần mặc định nguyên vẹn thì im", "Phần mặc định vừa" not in m.goi("SessionStart", phien="s3"))

# bảo trì
SO = m.g / "canh-giu/so.jsonl"
SO.write_text("".join(d + "\n" for d in SO.read_text().splitlines() if "nhac-bao-tri" not in d))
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

# nâng cấp: đồ của người dùng không được mất
g = T / "sang-nay/tro-ly-ai"
cai(T / "sang-nay")
v = g / "cong-viec"
(v / "QUY-DINH.md").rename(v / "LUAT.md")
(v / "LUAT.md").write_text("# Luật\n- Xưng em.\n")
(v / "_skill/rieng").rename(v / "_skill/cua-ban")
(v / "_skill/cua-ban/cua-toi.md").write_text("riêng")
(v / "_skill/mac-dinh").rename(v / "_skill/quy-trinh")
import shutil
shutil.rmtree(g / "canh-giu/ban-goc")
cai(T / "sang-nay")
dung("đổi tên LUAT.md giữ nội dung", "Xưng em" in (v / "QUY-DINH.md").read_text() and not (v / "LUAT.md").exists())
dung("cách làm riêng cũ được giữ", (v / "_skill/rieng/cua-toi.md").is_file() and not (v / "_skill/quy-trinh").exists())
(v / "CLAUDE.md").write_text("tôi tự sửa")
cai(T / "sang-nay")
dung("sửa tay vào phần mặc định thì cất lại khi cập nhật", (v / "_skill/rieng/ban-sua-CLAUDE.md").read_text() == "tôi tự sửa" and "An" in (v / "CLAUDE.md").read_text())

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
