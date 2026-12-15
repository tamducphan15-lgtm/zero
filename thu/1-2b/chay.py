"""Thử sống 1.2b: ba móc của `.claude\\settings.json` với Claude Code thật (2.1.346) và model giả.

Mỗi ca chép các tệp git đang theo dõi của kho (trừ `thu\\`) sang một thư mục tạm ngoài kho, mở `claude -p`
ở đó với `--setting-sources project` để nạp đúng `.claude\\settings.json` của bản chép. Khoá giả, model giả
ở 127.0.0.1, CLAUDE_CONFIG_DIR riêng, môi trường dựng từ danh sách cho phép (không biến CLAUDE*, ANTHROPIC*
nào của phiên cha lọt xuống). Khung model giả mượn của `thu\\0-1b\\chung.py`, nhật ký đặt ở thư mục tạm.

Chạy: `python thu\\1-2b\\chay.py` (mọi ca, khuôn móc đúng như kho đang có), thêm tên ca để chạy riêng,
`--kieu=co-dinh|bien|c|tuong-doi` để thử khuôn đường dẫn khác, `--giu` để giữ thư mục tạm.
"""
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

KHO = Path(__file__).resolve().parents[2]
os.environ.setdefault("ZERO_CONG", "7930")  # cổng 7935 tới 7939, không trùng 7777 hay 0-1b
sys.path.insert(0, str(KHO / "thu" / "0-1b"))
import chung  # noqa: E402
from chung import Luot, chu, chu_cua, goi, ket_qua_cong_cu  # noqa: E402

TAM = Path(tempfile.mkdtemp(prefix="zero-1-2b-"))
chung.NHAT_KY = TAM / "nhat-ky"
CUA_SO = 365_000
KHOI_DONG = ("import os,runpy;runpy.run_path(os.path.join(os.environ['CLAUDE_PROJECT_DIR'],'dung','muc_day.py'),"
             "run_name='__main__')")
KHUON = {"co-dinh": ["D:\\Zero\\dung\\muc_day.py"], "bien": ["${CLAUDE_PROJECT_DIR}\\dung\\muc_day.py"],
         "tuong-doi": ["dung\\muc_day.py"], "c": ["-c", KHOI_DONG]}


def chep_kho(dich: Path, kieu: str) -> Path:
    ds = subprocess.run(["git", "-C", str(KHO), "ls-files", "-z"], capture_output=True, check=True).stdout
    for ten in ds.decode("utf-8").split("\0"):
        if ten and not ten.startswith("thu/") and (KHO / ten).is_file():
            (dich / ten).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(KHO / ten, dich / ten)
    for ten in (".claude/settings.json", "dung/muc_day.py"):  # bản đang sửa, kể cả khi chưa ghi vào git
        shutil.copyfile(KHO / ten, dich / ten)
    if kieu != "kho":
        tep = dich / ".claude" / "settings.json"
        cd = json.loads(tep.read_text(encoding="utf-8"))
        for nhom_ds in cd["hooks"].values():
            for nhom in nhom_ds:
                for m in nhom["hooks"]:
                    m["args"] = ["-I", "-S", *KHUON[kieu], m["args"][-1]]
        tep.write_text(json.dumps(cd, ensure_ascii=False, indent=1), encoding="utf-8")
    return dich


class Phien(chung.PhienClaude):
    def __init__(self, l: Luot, cwd: Path, bien: dict):
        chung.mo_may_chu()
        self.l = l
        td = l.thu_muc
        cho = td / "cho-phep.json"
        cho.write_text(json.dumps({"permissions": {"allow": ["Bash", "Read", "Write", "Edit"]}}), encoding="utf-8")
        self.lenh = [str(chung.CLAUDE), "-p", "--input-format", "stream-json", "--output-format", "stream-json",
                     "--verbose", "--settings", str(cho), "--setting-sources", "project", "--strict-mcp-config",
                     "--mcp-config", '{"mcpServers":{}}', "--model", chung.MODEL, "--tools", "Bash,Read,Write,Edit"]
        self.p = subprocess.Popen(self.lenh, cwd=cwd, env=chung.moi_truong(l, td / "cau-hinh", bien),
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=open(td / "stderr.txt", "ab"), creationflags=subprocess.CREATE_NO_WINDOW)
        self.q = queue.Queue()
        threading.Thread(target=self._doc, daemon=True).start()


def la_nen(b) -> bool:
    t = chu_cua(b["messages"][-1]) if b.get("messages") else ""
    return "summary of the conversation" in t or "detailed summary" in t


def chay(ten: str, kieu: str, buoc, tin=("Làm thử",), hong=False, bo_python=False) -> list[str]:
    """`buoc(kho)` trả danh sách (nhãn, phần trăm đầy mà model giả khai, khối tool_use); None là hết lượt."""
    kho = chep_kho(TAM / "kho" / f"{ten}-{kieu}", kieu)
    if hong:
        (kho / "dung" / "muc_day.py").rename(kho / "dung" / "muc_day_doi_ten.py")
    ds = buoc(kho)
    hien = {"u": 1000, "i": 0, "nen": 0, "phu": 0}

    def kb(n, body):
        if la_nen(body):
            hien["nen"] += 1
            return [chu("<summary>tóm</summary>")]
        if not body.get("tools"):
            hien["phu"] += 1
            return [chu("phu")]
        i, hien["i"] = hien["i"], hien["i"] + 1
        b = ds[i] if i < len(ds) else None
        hien["u"] = round((b[1] if b else 0.3) * CUA_SO / 100)
        return [b[2]] if b else [chu("xong")]

    l = Luot(f"{ten}-{kieu}", kb, usage=lambda n, b: hien["u"])
    tam = l.thu_muc / "tam"
    tam.mkdir(parents=True, exist_ok=True)
    bien = {"TEMP": str(tam), "TMP": str(tam), "ZERO_DO_CHO": str(tam / "cho.txt")}
    if bo_python:
        bien["PATH"] = os.pathsep.join(d for d in os.environ["PATH"].split(os.pathsep)
                                       if d and not any((Path(d) / x).exists() for x in ("python.exe", "python3.exe")))
    p = Phien(l, kho, bien)
    ket = []
    try:
        for t in tin:
            r = p.noi(t, cho=90)
            ket.append(f"{r.get('subtype') or r.get('type')}/{r.get('terminal_reason')} {str(r.get('result'))[:60]!r}")
    finally:
        if p.dong() is None:
            p.tat()
    kq = ket_qua_cong_cu(l.yeu_cau)
    ra = [f"== {ten} [{kieu}]: lượt {ket}"]
    for b in ds:
        if b is None:
            continue
        k = kq.get(b[2]["id"])
        chu_kq = chu_cua(k).replace("\n", " ")[:150] if k else "(không có kết quả gửi về model)"
        chan = k is None or bool(k.get("is_error")) or "hook" in chu_kq.lower()
        ra.append(f"   {b[0]:<34} đầy {b[1]:>4}%: {'CHẶN' if chan else 'CHẠY'}  {chu_kq!r}")
    nhac = sum("Zero: phiên đã đầy" in json.dumps(b, ensure_ascii=False) for b in l.yeu_cau)
    so = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((tam / "zero_muc_day").glob("*.json"))]
    moc: dict[str, int] = {}
    for o in l.su_kien:
        if o.get("type") == "system" and "hook" in str(o.get("subtype")):
            khoa = f"{o.get('subtype')}:{o.get('hook_event') or o.get('hook_name')}:{o.get('exit_code', '')}"
            moc[khoa] = moc.get(khoa, 0) + 1
    ra.append(f"   nhắc 60% trong {nhac} yêu cầu; sổ đếm của móc {so}; yêu cầu nén {hien['nen']}; yêu cầu phụ {hien['phu']}; "
              f"sự kiện móc {moc}")
    do = [d.split() for d in (tam / "cho.txt").read_text(encoding="utf-8").splitlines()] if (tam / "cho.txt").exists() else []
    ra.append(f"   móc khoá chờ dòng của chính lời gọi: {len(do)} lần, thấy {sum(d[1] == '1' for d in do)}, "
              f"mili giây {[int(d[0]) for d in do]}")
    con = [t for t in ("dung/x.py", "e.txt", "ghi-thu.txt", "phieu/ban-giao-9-9.md") if (kho / t).exists()]
    ra.append(f"   tệp có sau khi chạy: {con}")
    return ra


def bash(nhan, day, chu_in):
    return (f"Bash echo {chu_in}" if not nhan else nhan, day, goi("Bash", command=f"echo {chu_in}", description="in thử"))


CA = {
    "binh-thuong": dict(buoc=lambda k: [
        bash("", 0.3, "zero-a1"),
        ("Write ghi-thu.txt", 0.4, goi("Write", file_path=str(k / "ghi-thu.txt"), content="thử\n")),
        ("Read CLAUDE.md", 0.5, goi("Read", file_path=str(k / "CLAUDE.md")))]),
    "day-60": dict(buoc=lambda k: [bash("", 58, "zero-b1"), bash("", 58.1, "zero-b2")]),
    "day-70": dict(buoc=lambda k: [
        bash("", 0.3, "zero-c1"), bash("", 68, "zero-c2"),
        ("Write dung/x.py", 68, goi("Write", file_path=str(k / "dung" / "x.py"), content="x = 1\n")),
        ("Write phieu/ban-giao-9-9.md", 68, goi("Write", file_path=str(k / "phieu" / "ban-giao-9-9.md"), content="bàn giao thử\n")),
        ("Read CLAUDE.md", 68, goi("Read", file_path=str(k / "CLAUDE.md"))),
        ("Edit phieu/ban-giao-9-9.md", 68, goi("Edit", file_path=str(k / "phieu" / "ban-giao-9-9.md"),
                                               old_string="bàn giao thử", new_string="bàn giao thử, đã sửa"))]),
    "tu-nen": dict(tin=("Làm thử", "/compact", "Tiếp"),
                   buoc=lambda k: [bash("", 0.3, "zero-d1"), None, bash("Bash echo zero-d2 (sau khi định nén)", 0.4, "zero-d2")]),
    "moc-hong": dict(hong=True, buoc=lambda k: [
        bash("", 0.3, "zero-e1"), ("Write e.txt", 0.3, goi("Write", file_path=str(k / "e.txt"), content="e\n"))]),
    "khong-python": dict(bo_python=True, buoc=lambda k: [bash("", 0.3, "zero-f1")]),
}


def main() -> None:
    kieu = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--kieu=")), "kho")
    chon = [a for a in sys.argv[1:] if not a.startswith("--")] or list(CA)
    kq: dict[str, list[str]] = {}

    def mot(ten):
        try:
            kq[ten] = chay(ten, kieu, **CA[ten])
        except Exception as e:  # ghi lại, không làm rơi ca khác
            kq[ten] = [f"== {ten} [{kieu}]: HỎNG KHI CHẠY: {type(e).__name__}: {e}"]

    luong = [threading.Thread(target=mot, args=(t,)) for t in chon]
    bat = time.time()
    for t in luong:
        t.start()
    for t in luong:
        t.join()
    print(f"Claude Code {chung.BAN}, khuôn móc: {kieu}, {len(chon)} ca, {time.time() - bat:.0f} giây")
    for ten in chon:
        print("\n".join(kq[ten]))
    if "--giu" in sys.argv:
        print(f"Thư mục tạm giữ lại: {TAM}")
    else:
        shutil.rmtree(TAM, ignore_errors=True)


if __name__ == "__main__":
    main()
