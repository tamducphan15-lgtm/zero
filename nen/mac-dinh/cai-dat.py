"""Tạo hoặc cập nhật trợ lý ở ~/tro-ly-ai. Chạy lại bao nhiêu lần cũng được. Tài liệu và quy định của người dùng không bao giờ bị ghi đè.
Chương trình khác gọi thì đặt sẵn: TRO_LY (folder), TEN, THU_VIEN (folder thư viện, nhiều trợ lý dùng chung được). KHONG_TAI=1 thì chưa tải thư viện, CHI_THU_VIEN=1 thì chỉ tải thư viện. Có đủ thì không hỏi gì."""
import csv, json, os, re, shlex, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path
sys.dont_write_bytecode = True
if not sys.flags.utf8_mode:         # Windows mặc định đọc ghi theo bảng mã của máy
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

MAU = Path(__file__).resolve().parent
DICH = Path(os.environ.get("TRO_LY") or Path.home() / "tro-ly-ai").resolve()
TV = Path(os.environ.get("THU_VIEN") or DICH / "thu-vien").resolve()
py = TV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
CANH, VIEC = DICH / "canh-giu", DICH / "cong-viec"
CAT = DICH / "ban-cu" / f"{datetime.now():%Y%m%d-%H%M%S}"
if str(DICH).startswith("/mnt/") or MAU in (DICH, *DICH.parents):
    sys.exit(f"Không đặt trợ lý ở {DICH} được.")
if DICH.is_dir() and any(DICH.iterdir()) and not CANH.is_dir():
    sys.exit(f"Đã có folder {DICH} nhưng không phải của trợ lý. Đổi tên folder đó rồi cài lại, để không lẫn đồ của bạn.")


def cat_di(p):
    if os.path.lexists(p):
        dich = CAT / p.relative_to(DICH)
        dich.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(dich))
        return dich


def tai_thu_vien():
    if py.exists() and not subprocess.run([str(py), "-c", "import docx, openpyxl, reportlab, matplotlib, pypdf, pptx"], capture_output=True).returncode:
        return
    print("Tải thư viện Word, Excel, PowerPoint, PDF, biểu đồ...")
    for lenh in ([sys.executable, "-m", "venv", "--clear", str(TV)], [str(py), "-m", "pip", "install", "-q", "python-docx", "openpyxl", "reportlab", "matplotlib", "pypdf", "python-pptx"]):
        if (r := subprocess.run(lenh, capture_output=True, text=True)).returncode:
            return print("Chưa tải được thư viện, trợ lý chưa tự tạo được Word, Excel. Chạy lại bộ cài khi có mạng.\n" + (r.stderr or r.stdout)[-300:])


if os.environ.get("CHI_THU_VIEN"):
    sys.exit(tai_thu_vien())


def go_hook_cu():
    """Bản 1 gắn hook vào cài đặt chung của Claude Code. Gỡ đúng phần đó, giữ mọi thứ khác."""
    tep = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "settings.json"
    if not tep.is_file() or "/canh-giu/hooks/" not in tep.read_text():
        return
    shutil.copy2(tep, tep.with_name(f"settings.json.truoc-tro-ly-{datetime.now():%Y%m%d%H%M%S}"))
    d = json.loads(tep.read_text())
    hooks = {sk: [h for h in ds if "/canh-giu/hooks/" not in json.dumps(h)] for sk, ds in d.get("hooks", {}).items()}
    d["hooks"] = {sk: ds for sk, ds in hooks.items() if ds}
    tep.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


def luat_tu_khoa_cu(chu):
    """luat-khoa của bản 1: kiểu | cụm / cụm | điều kiện hoặc mức | lời nhắc."""
    ra = []
    for d in chu.splitlines():
        o = [x.strip() for x in d.split("|")]
        if d.lstrip().startswith("#") or len(o) != 4:
            continue
        cum = ", ".join(f'"{x.strip()}"' for x in o[1].split("/"))
        khoa = f" [khoá: cấm {cum}]" if o[0] == "cam" and o[2] == "-" else f' [khoá: có "{o[2]}" thì phải có {cum}]' if o[0] == "phai-co" and o[2] != "-" else ""
        muc = f"{o[1]}: {'tối đa' if o[0] == 'toi-da' else 'tối thiểu'} {o[2]}. " if o[0].startswith("toi-") else "" if khoa else f"{o[0]}: {o[1]} ({o[2]}). "
        ra.append(f"- Tuyệt đối: {muc}{o[3]}{khoa}")
    return ra


def nang_tu_ban_1():
    go_hook_cu()
    for x in (".git", ".gitignore"):
        cat_di(DICH / x)
    cu, so = cat_di(CANH), cat_di(DICH / "agent-logs")
    CANH.mkdir()
    for x in ("_cong-cu", "_cho-duyet"):
        cat_di(VIEC / x)
    if (cu / "noi-sao-luu").is_file():
        shutil.copyfile(cu / "noi-sao-luu", CANH / "noi-sao-luu")
    if (cu / ".ban-mau.json").is_file():
        (CANH / "ten").write_text(json.loads((cu / ".ban-mau.json").read_text()).get("ten") or "")
    luat = luat_tu_khoa_cu((cu / "luat-khoa").read_text()) if (cu / "luat-khoa").is_file() else []
    if luat:
        with open(VIEC / "LUAT.md", "a") as f:
            f.write("\n" + "\n".join(luat) + "\n")
    skill = VIEC / ".claude" / "skills"                         # bản 1 nối skill trong cây vào đây bằng đường tắt
    for p in [p for p in skill.iterdir() if p.is_symlink()] if skill.is_dir() else []:
        p.unlink()
    for p in [p for p in (VIEC / "_skill").iterdir()] if (VIEC / "_skill").is_dir() else []:         # cách làm dùng chung của người dùng
        (VIEC / "_skill" / "rieng").mkdir(exist_ok=True)
        p.rename(VIEC / "_skill" / "rieng" / p.name)
    tep = VIEC / ".claude" / "settings.local.json"
    if tep.is_file():
        phep = json.loads(tep.read_text()).get("permissions", {}).get("allow", [])
        tep.write_text(json.dumps({"permissions": {"allow": phep}}, ensure_ascii=False, indent=2) + "\n")
    if so and (so / "da-lam-ngoai.csv").is_file():              # không có sổ cũ thì trợ lý sẽ tưởng là chưa gửi
        with open(so / "da-lam-ngoai.csv", newline="") as f, open(CANH / "so.jsonl", "a") as g:
            for i, o in enumerate(csv.reader(f)):
                try:
                    vao = json.loads(o[3])
                except (ValueError, IndexError):
                    continue
                goc = {"luc": o[0].replace("T", " ")[:19], "ma": f"ban1-{i}", "phien": f"ban1-{i}"}
                dong = [{**goc, "buoc": "xin", "bam": "", "cong_cu": o[1], "vao": vao if isinstance(vao, dict) else {"nội dung": vao}, "nho": o[5] if len(o) > 5 else ""}]
                if o[2] in ("OK", "LOI"):
                    dong.append({**goc, "buoc": "tra" if o[2] == "OK" else "loi", "chu": o[4] or o[2]})
                else:
                    dong.append({**goc, "buoc": "het" if o[2] == "KHONG DUYET" else "mo"})
                g.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in dong)
    print(f"Đã nâng từ bản 1. Tài liệu và quy định giữ nguyên chỗ cũ. Đồ của bản cũ cất ở {CAT}." + (f" {len(luat)} quy định có khoá đã chuyển vào QUY-DINH.md, xem lại giúp: khoá theo số nay chỉ còn là lời dặn." if luat else ""))


def doi_ten_quy_dinh():
    """Trước đây tệp này tên là LUAT.md. Đổi tên, nội dung giữ nguyên. Lỡ có cả hai thì gộp, không bỏ dòng nào."""
    for cu in sorted(p for p in VIEC.rglob("LUAT.md") if p.is_file()):
        moi, chu = cu.with_name("QUY-DINH.md"), cu.read_text()
        chu = chu.replace("# Luật của bạn\n\nMỗi dòng một luật, dùng cho mọi việc. Luật riêng của một việc thì để trong `LUAT.md` ở folder của việc đó.",
                          "# Quy định của bạn\n\nMỗi dòng một quy định, dùng cho mọi việc. Quy định riêng của một việc thì để trong `QUY-DINH.md` ở folder của việc đó.")
        chu = chu.replace("# Luật chung\nMỗi dòng một luật, áp dụng cho mọi việc.", "# Quy định của bạn\nMỗi dòng một quy định, áp dụng cho mọi việc.")
        if moi.exists():
            co = set(moi.read_text().splitlines())
            chu = moi.read_text().rstrip() + "\n" + "".join(d + "\n" for d in chu.splitlines() if d.strip() and d not in co)
        moi.write_text(chu)
        cu.unlink()


moi = not VIEC.exists()
if (CANH / "hooks").is_dir():
    if not VIEC.is_dir():
        sys.exit(f"Bản đang cài quá cũ. Đổi tên folder {DICH} rồi cài lại, sau đó thả tài liệu cũ vào folder _tha-vao-day.")
    nang_tu_ban_1()
if not moi:
    doi_ten_quy_dinh()
for p in (CANH, VIEC / "_tha-vao-day", VIEC / ".claude", VIEC / "_skill"):
    p.mkdir(parents=True, exist_ok=True)

def hoi(cau):
    """Không có người ngồi đó thì coi như bỏ qua. Windows coi cả đầu vào rỗng là bàn phím, nên phải bắt thêm EOFError."""
    try:
        return input(cau).strip() if sys.stdin.isatty() else ""
    except EOFError:
        return ""


if os.environ.get("TEN") or not (CANH / "ten").is_file():
    (CANH / "ten").write_text(os.environ.get("TEN") or hoi("Tên bạn là gì (trợ lý sẽ gọi bạn như vậy)? ") or "tôi")
if not (CANH / "noi-sao-luu").is_file():
    noi = hoi("Muốn mỗi ngày tự sao lưu ra đâu? Kéo thả một folder vào đây (ổ ngoài, OneDrive...), hoặc nhấn Enter để bỏ qua: ")
    noi = shlex.split(noi)[0] if noi and os.name != "nt" and not re.match(r"[A-Za-z]:", noi) else noi.strip('"')
    if os.name != "nt" and (m := re.match(r"([A-Za-z]):[\\/](.*)", noi)):              # đường dẫn Windows nhìn từ WSL
        noi = f"/mnt/{m[1].lower()}/" + m[2].replace("\\", "/")
    if noi and not Path(noi).is_dir():
        print(f"Không thấy folder {noi} nên chưa bật sao lưu. Chạy lại bộ cài để chọn lại.")
    elif noi:
        (CANH / "noi-sao-luu").write_text(noi + "\n")

thay = {"{TEN}": (CANH / "ten").read_text().strip(), "{GOC}": DICH.as_posix(), "{PY}": Path(sys.executable).as_posix(), "{TV}": TV.as_posix(),          # dấu \ của Windows làm hỏng settings.json
        "{GOC_LUAT}": re.sub(r"^([A-Za-z]):", lambda m: "/" + m[1].lower(), DICH.as_posix()),          # luật quyền của Claude Code viết ổ D: là /d
        "{PY_TV}": f"../{py.relative_to(DICH).as_posix()}" if py.is_relative_to(DICH) else py.as_posix()}
def dien(p):
    s = p.read_text()
    for a, b in thay.items():
        s = s.replace(a, b)
    return s


# Đồ mặc định: luôn thay bằng bản mới
for x in ("canh.py", "so", "lay-lai", "mo"):
    shutil.copy(MAU / "canh-giu" / x, CANH / x)
    (CANH / x).chmod(0o755)
if os.name == "nt":                      # Windows thường không có python3: mỗi lệnh có một cửa cho Git Bash, một cửa cho cmd và PowerShell
    for x in ("so", "lay-lai"):
        shutil.copy(MAU / "canh-giu" / x, CANH / f"{x}.py")
        (CANH / x).write_bytes(f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" -B "$(dirname "$0")/{x}.py" "$@"\n'.encode())
        (CANH / f"{x}.cmd").write_text(f'@echo off\nchcp 65001 >nul\n"{sys.executable}" -B "%~dp0{x}.py" %*\n')
if (CANH / "ban-goc").is_dir():          # người dùng lỡ sửa hay để đồ trong phần mặc định: chuyển sang phần riêng trước khi thay
    subprocess.run([sys.executable, "-B", "-c", "import canh; canh.giu_mac_dinh()"], cwd=CANH, check=True)
(VIEC / "CLAUDE.md").write_text(dien(MAU / "cong-viec" / "CLAUDE.md"))
quyen = json.loads(dien(MAU / "canh-giu" / "quyen.json"))
if os.name == "nt":                      # Claude Code không có vùng cách ly trên Windows: tắt lệnh máy, không chạy trần
    del quyen["sandbox"]
    quyen["permissions"]["allow"] = [x for x in quyen["permissions"]["allow"] if not x.startswith("Bash")]
    quyen["permissions"]["deny"] += ["Bash", "PowerShell"]
(VIEC / ".claude" / "settings.json").write_text(json.dumps(quyen, ensure_ascii=False, indent=2) + "\n")
for x in ("quy-trinh", "ky-nang", "nguyen-ly", "agent-phu.md"):         # bản sáng 28/12/2026 để phần mặc định ngay dưới _skill/
    p = VIEC / "_skill" / x
    if p.is_dir():
        shutil.rmtree(p)
    else:
        p.unlink(missing_ok=True)
if (VIEC / "_skill" / "cua-ban").is_dir() and not (VIEC / "_skill" / "rieng").exists():
    (VIEC / "_skill" / "cua-ban").rename(VIEC / "_skill" / "rieng")
(VIEC / "_skill" / "rieng").mkdir(parents=True, exist_ok=True)
giu = VIEC / "_skill" / "mac-dinh"
shutil.rmtree(giu, ignore_errors=True)
shutil.copytree(MAU / "cong-viec" / "_skill" / "mac-dinh", giu, dirs_exist_ok=True)          # tệp đang mở thì Windows chưa xoá được
shutil.rmtree(CANH / "ban-goc", ignore_errors=True)       # bản đối chiếu, để máy biết phần mặc định có bị đụng vào không
shutil.copytree(giu, CANH / "ban-goc" / "_skill" / "mac-dinh", dirs_exist_ok=True)
shutil.copy(VIEC / "CLAUDE.md", CANH / "ban-goc" / "CLAUDE.md")
# Đồ của người dùng: chỉ tạo khi chưa có
if not (VIEC / "QUY-DINH.md").exists():
    shutil.copy(MAU / "cong-viec" / "QUY-DINH.md", VIEC / "QUY-DINH.md")

if not os.environ.get("KHONG_TAI"):
    tai_thu_vien()

man = Path.home() / "Desktop"
if man.is_dir() and os.name != "nt" and not os.environ.get("TRONG_WINDOWS"):        # Windows do cai-dat-windows.ps1 tạo
    for ten, toi in (("Tha tai lieu vao day", VIEC / "_tha-vao-day"), ("Tai lieu tro ly", VIEC)):
        if (man / ten).is_symlink():
            (man / ten).unlink()
        if not (man / ten).exists():
            (man / ten).symlink_to(toi)
    if sys.platform == "darwin":
        (man / "Tro ly.command").write_text(f"#!/bin/bash\nexec {shlex.quote(str(CANH / 'mo'))}\n")
        (man / "Tro ly.command").chmod(0o755)

# Gọi thật lớp canh vừa cài một lần
r = subprocess.run([sys.executable, "-B", str(CANH / "canh.py")], input=json.dumps({"session_id": "cai-dat", "cwd": str(VIEC), "hook_event_name": "SessionStart"}), capture_output=True, text=True, encoding="utf-8")
if r.returncode or "Bây giờ là" not in r.stdout or not (CANH / "kho.git" / "HEAD").is_file():
    sys.exit(f"LỚP CANH CHƯA CHẠY ĐƯỢC. Đừng dùng vội, chụp màn hình này gửi người hỗ trợ.\n{r.stderr[-400:]}")
print(f"\nXONG. {'Đã tạo' if moi else 'Đã cập nhật'} trợ lý ở {DICH}. Dữ liệu chỉ nằm trên máy này.")
