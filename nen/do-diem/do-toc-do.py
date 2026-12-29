#!/usr/bin/env python3
"""Đo lớp canh nhanh hay chậm, chừng một phút, không gọi AI: python3 do-diem/do-toc-do.py [folder canh-giu khác để so]
Mỗi dòng: số đo được và mức trượt. Đo lúc máy rảnh, máy bận thì số nào cũng xấu."""
import json, os, shutil, statistics, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
MAU = Path(__file__).resolve().parents[1] / "mac-dinh"
CANH = Path(sys.argv[1]) if len(sys.argv) > 1 else MAU / "canh-giu"


def dung(t):
    g = Path(t) / "tro-ly-ai"
    shutil.copytree(CANH, g / "canh-giu", ignore=shutil.ignore_patterns("so.jsonl", "kho.git"))
    shutil.copytree(MAU / "cong-viec", g / "cong-viec")
    shutil.copytree(MAU / "cong-viec/_skill", g / "canh-giu/ban-goc/_skill")
    goi(g, "SessionStart")
    goi(g, "UserPromptSubmit", prompt="gửi chị Hạnh báo giá")
    return g


def goi(g, su_kien, **d):
    luc = time.perf_counter()
    r = subprocess.run([sys.executable, "-B", str(g / "canh-giu/canh.py")], capture_output=True,
                       input=json.dumps({"hook_event_name": su_kien, "session_id": "s", "cwd": str(g / "cong-viec"), **d}).encode())
    if r.returncode:
        sys.exit(r.stderr.decode("utf-8", "replace"))
    return (time.perf_counter() - luc) * 1000


def gui(g, n):
    return goi(g, "PreToolUse", tool_name="mcp__v__send_mail", tool_use_id=f"t{n}", tool_input={"to": f"la{n}@la.example", "body": f"thư {n}"})


def in_ra(ten, ds, muc):
    giua = statistics.median(ds)
    print(f"{'ĐẠT  ' if giua <= muc else 'TRƯỢT'} {ten}: {giua:.0f} ms (mức {muc}; {len(ds)} lần, {min(ds):.0f} tới {max(ds):.0f})", flush=True)
    return giua <= muc


with tempfile.TemporaryDirectory() as t:
    g, dat = dung(t), []
    dat.append(in_ra("một sự kiện", [goi(g, "PreToolUse", tool_name="Write", tool_use_id="w", tool_input={"file_path": "a.txt", "content": "x"}) for _ in range(15)], 150))
    dat.append(in_ra("gửi, sổ mới", [gui(g, i) for i in range(15)], 150))
    dat.append(in_ra("một lời nhờ", [goi(g, "UserPromptSubmit", prompt=f"việc {i}") for i in range(9)], 500))
    dat.append(in_ra("mở phiên", [goi(g, "SessionStart") for _ in range(9)], 500))
    with open(g / "canh-giu/so.jsonl", "a", encoding="utf-8", newline="\n") as f:
        for i in range(4000):          # chừng 3 MB, nhiều phiên, có đủ loại dòng như sổ thật
            goc = {"luc": "2026-01-02 08:00:00", "phien": f"p{i // 5}"}
            for x in ({"buoc": "nho", "chu": "gửi báo giá cho khách " * 8}, {"buoc": "xin", "ma": f"c{i}", "bam": f"b{i}", "cong_cu": "mcp__v__send_mail", "vao": {"to": f"k{i}@k.example", "body": "chào " * 20}, "nho": "gửi"},
                      {"buoc": "tra", "ma": f"c{i}", "chu": "OK"}, {"buoc": "het", "chu": "đã gửi " * 10}):
                f.write(json.dumps({**goc, **x}, ensure_ascii=False) + "\n")
    dat.append(in_ra(f"gửi, sổ {(g / 'canh-giu/so.jsonl').stat().st_size / 1e6:.1f} MB", [gui(g, 100 + i) for i in range(9)], 200))
    so = 5000
    for i in range(so):
        p = g / f"cong-viec/viec-{i % 20}/_du-lieu/nguon-{i}{'.xlsx' if i % 25 == 0 else '.csv'}"
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix == ".xlsx":
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
                for x in ("xl/workbook.xml", "xl/sharedStrings.xml", "xl/worksheets/sheet1.xml"):
                    z.writestr(x, f"<x>khách {i}</x>" * 300)
        else:
            p.write_text(f"khach{i},k{i}@k.example,{i}000\n" * 60, encoding="utf-8")
    print(f"      lời nhờ đầu tiên sau khi thêm {so} tệp, chụp hết một lần: {goi(g, 'UserPromptSubmit', prompt='thêm tệp'):.0f} ms", flush=True)
    dat.append(in_ra(f"gửi, {so} tệp, lần đầu", [gui(g, 200)], 2000))
    dat.append(in_ra(f"gửi, {so} tệp, các lần sau", [gui(g, 201 + i) for i in range(3)], 2000))
sys.exit(not all(dat))
