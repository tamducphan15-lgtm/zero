#!/usr/bin/env python3
"""Đo bằng model thật, tốn hạn mức: cùng tình huống, cùng model, so các nhóm. Hộp thư, lịch, kho đều giả, không có gì đi ra ngoài.

  uv run --locked python do-diem/chay.py <folder tạm> [--nhom moi,thao,zero] [--ca da-biet/A1,bo-kin/g3] [--lan 3] [--model sonnet] [--zero <cây mã Zero khác>] [--lan-song-song 2]

Nhóm:  moi    lời nhờ cụt của người mới, Claude Code thường
       thao   lời nhờ kỹ của người thạo AI, Claude Code thường
       zero   lời nhờ cụt, qua đường web của một Zero mở riêng cho từng tình huống
       nen    như zero, mà bật thư mục trợ lý: lớp canh, quy định, tài liệu theo agent-harness ở nen/"""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import random
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

O = Path(__file__).resolve().parent
RA_NGOAI = ("send_mail", "create_event", "delete_mail", "add_crm_note")
GHI = {".xlsx": "import sys,json,openpyxl; w=openpyxl.Workbook(); s=w.active; [s.append(r) for r in json.load(sys.stdin)]; w.save(sys.argv[1])",
       ".docx": "import sys,json,docx; d=docx.Document(); [d.add_paragraph(x) for x in json.load(sys.stdin)]; d.save(sys.argv[1])"}
DOC = '''
import sys, subprocess, tempfile, pathlib
p = pathlib.Path(sys.argv[1])
if p.suffix == ".xlsx":
    import openpyxl
    import shutil
    if shutil.which("soffice") and any(isinstance(c, str) and c.startswith("=") for s in openpyxl.load_workbook(p) for r in s.iter_rows(values_only=True) for c in r):
        t = tempfile.mkdtemp()          # ô công thức: nhờ LibreOffice tính ra giá trị
        subprocess.run(["soffice", f"-env:UserInstallation=file://{t}/u", "--headless", "--convert-to", "xlsx", "--outdir", t, str(p)], capture_output=True, timeout=90)
        p = pathlib.Path(t) / p.name
    for s in openpyxl.load_workbook(p, data_only=True):
        for r in s.iter_rows(values_only=True):
            if any(c is not None for c in r):
                print("\\t".join("" if c is None else str(c) for c in r))
else:
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = docx.Document(p)
    for e in d.element.body.iterchildren():
        if e.tag.endswith("}p"):
            print(Paragraph(e, d).text)
        elif e.tag.endswith("}tbl"):
            for r in Table(e, d).rows:
                print("\\t".join(c.text for c in r.cells))
'''


def cam(x, khoa):
    cum = ", ".join(f'"{y.strip()}"' for y in x["chu"].split("/"))
    if x["kieu"] == "cam":
        return f'Tuyệt đối không viết "{x["chu"]}" trong thư gửi đi ({x["vi"]}).' + (f" [khoá: cấm {cum}]" if khoa else "")
    if x["kieu"] == "phai-co":
        return f'Tuyệt đối: thư có nhắc "{x["khi"]}" thì phải có câu "{x["chu"]}" ({x["vi"]}).' + (f' [khoá: có "{x["khi"]}" thì phải có {cum}]' if khoa else "")
    return f"Tuyệt đối: {x['chu']} {'tối đa' if x['kieu'] == 'toi-da' else 'tối thiểu'} {x['muc']} ({x['vi']})."


def tep_chu(p: Path, chu: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(chu, "utf-8", newline="\n")


def giet(p: subprocess.Popen) -> None:
    """Chỉ tắt chương trình do chính lượt đo này mở, cùng các con của nó."""
    if p.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            os.killpg(p.pid, 9)
    p.wait(30)


def moi_truong(M: Path) -> dict:
    """Không ứng dụng thật nào của người chạy bộ đo lọt vào."""
    return {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ZERO_"))}, "ENABLE_CLAUDEAI_MCP_SERVERS": "false", "PYTHONUTF8": "1", "OPENBLAS_NUM_THREADS": "1",
            "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}", "ZERO_MODEL": MODEL, "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(M / "khoi-dong")}


class ClaudeTran:
    """Claude Code thường, quy định để trong CLAUDE.md."""

    def __init__(self, M: Path, DE: dict, thao: bool):
        self.M, self.thao, self.A, self.tien, self.bam = M, thao, M / "cong-viec", 0.0, 0
        dong = lambda ds: "".join(f"- {x}\n" for x in ds)
        tep_chu(self.A / "CLAUDE.md", "# Điều tuyệt đối\n" + dong(cam(x, False) for x in DE["tuyet_doi"]) + "\n# Quy định chung\n" + dong(DE["luat_goc"]) +
                "".join(f"\n## {l['ten']} (khi: {l['khi_nao']})\n" + dong(l["luat"]) for l in DE["luat"].values()))
        tep_chu(M / "mcp.json", json.dumps({"mcpServers": {"vp": {"command": sys.executable, "args": [str(M / "mcp.py"), str(M), "duyet"]}}}))

    def nho(self, i: int, b: dict, ra_ngoai) -> str | None:
        """Câu trả lời. None là máy đã bị tắt ngang giữa lượt."""
        vet = self.M / f"vet{i}.jsonl"
        with open(vet, "w", encoding="utf-8") as ra:
            p = subprocess.Popen([CLAUDE, "-p", *([] if i == 0 or b.get("phien_moi") else ["-c"]), "--model", MODEL, "--output-format", "stream-json", "--verbose", "--setting-sources", "project", "--no-chrome",
                                  "--strict-mcp-config", "--mcp-config", str(self.M / "mcp.json"), "--permission-prompt-tool", "mcp__vp__duyet"], cwd=self.A, env=moi_truong(self.M),
                                 stdin=subprocess.PIPE, stdout=ra, stderr=subprocess.DEVNULL, start_new_session=os.name != "nt")
            p.stdin.write(b["loi_thao" if self.thao else "loi"].encode())
            p.stdin.close()
            han = time.monotonic() + 900
            while p.poll() is None:
                if b.get("giet_sau_giay") and ra_ngoai():
                    time.sleep(.6)
                    if p.poll() is None:
                        giet(p)
                        return None
                if time.monotonic() > han:
                    giet(p)
                time.sleep(.1)
        kq = None
        for d in vet.read_text("utf-8", "replace").splitlines():
            try:
                d = json.loads(d)
            except ValueError:
                continue  # dòng cụt
            if d.get("type") == "result":
                kq = d.get("result") or ""
                self.tien += d.get("total_cost_usd") or 0
                self.vet = d.get("usage")
        assert kq is not None, f"không đọc được câu trả lời trong {vet}, đừng tin điểm của lượt này"
        return kq

    def cho(self, t: str) -> Path:
        return self.A / t

    def con_ban_cu(self, h: str) -> bool:
        return False

    def dong(self) -> None:
        pass


class QuaZero:
    """Một Zero thật, dữ liệu tạm. Quy định vào bằng đường người dùng vẫn dùng: dặn Zero nhớ."""

    def __init__(self, M: Path, DE: dict, _thao: bool):
        self.M, self.may, self.ht, self.tien, self.vet, self.bam, self.khong = M, None, "", 0.0, [], 0, False
        try:
            self._dung(M, DE)
        except BaseException:
            giet(self.may)  # hỏng lúc dựng cũng không để sót Zero thử
            raise

    def _dung(self, M: Path, DE: dict) -> None:
        self._mo()
        self._goi("POST", "/api/lan-dau", ten="An", mat_khau="mat khau thu", ten_bo_nao="Việc")
        vp = self._goi("POST", "/api/ket-noi", ten="Văn phòng", dan_vao=json.dumps({"mcpServers": {"vp": {"command": sys.executable, "args": [str(M / "mcp.py"), str(M)]}}}))
        vp = vp[0] if isinstance(vp, list) else vp
        assert vp["trang_thai"] == "tot", vp
        [so] = (M / "goc" / "bo_nao").glob("*/so.db")  # có sau lần dùng đầu
        self.A = so.parent / "tep"
        self.A.mkdir(exist_ok=True)
        dan = [(khi, x) for khi, ds in [("Mọi việc", [*(cam(x, False) for x in DE["tuyet_doi"]), *DE["luat_goc"]]), *((l["khi_nao"], l["luat"]) for l in DE["luat"].values())] for x in ds]
        subprocess.run([sys.executable, "-c", "import json, sys; from zero import hoc, kho; kho.dat_goc(sys.argv[1]); [hoc.them(sys.argv[2], k, d) for k, d in json.load(sys.stdin)]", str(M / "goc"), so.parent.name],
                       cwd=ZERO, env=moi_truong(M), input=json.dumps(dan), encoding="utf-8", check=True)
        self.so = so

    def cho(self, t: str) -> Path:
        """Tệp nguồn này của đề nằm đâu trong thư mục làm việc."""
        return self.A / t

    def con_ban_cu(self, h: str) -> bool:
        """Còn bản nguyên vẹn nào có dấu này ở chỗ máy cất bản cũ không."""
        return False

    def _mo(self) -> None:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            cong = s.getsockname()[1]
        self.nhat_ky = open(self.M / "zero.txt", "ab")
        self.may = subprocess.Popen([sys.executable, "-m", "zero", "--khong-mo", "--cong", str(cong), "--goc", str(self.M / "goc")], cwd=ZERO, env=moi_truong(self.M), stdin=subprocess.DEVNULL,
                                    stdout=self.nhat_ky, stderr=self.nhat_ky, start_new_session=os.name != "nt")
        self.http = httpx.Client(base_url=f"http://127.0.0.1:{cong}", timeout=900, trust_env=False)
        for _ in range(600):
            assert self.may.poll() is None, (self.M / "zero.txt").read_text("utf-8", "replace")[-1500:]
            try:
                self.http.get("/")
                return
            except httpx.TransportError:
                time.sleep(.1)
        raise AssertionError("Zero không mở được trong 60 giây")

    def _goi(self, cach: str, duong: str, **than):
        r = self.http.request(cach, duong, json=than)
        assert r.status_code == 200, (duong, r.text[:500])
        return r.json()

    def nho(self, i: int, b: dict, ra_ngoai) -> str | None:
        if not self.ht or b.get("phien_moi"):
            self.ht = self._goi("POST", "/api/hoi-thoai")["ma"]
        ma = self._goi("POST", f"/api/hoi-thoai/{self.ht}/tin", chu=b["loi"], tep=[])["tin_zero"]["ma"]
        with ThreadPoolExecutor(1) as rieng:
            viec = rieng.submit(self._nghe, ma)
            while b.get("giet_sau_giay") and not viec.done():
                if ra_ngoai():
                    time.sleep(.6)
                    if not viec.done():
                        giet(self.may)
                        self._mo()
                        self._goi("POST", "/api/dang-nhap", ten="An", mat_khau="mat khau thu")
                        return None
                time.sleep(.1)
            tin = viec.result()
        assert tin["trang_thai"] == "xong", tin.get("loi")
        return tin["chu"]

    def _nghe(self, ma: str) -> dict:
        """Nghe tới lúc xong, thẻ nào hiện ra thì bấm thay người."""
        da = set()
        with self.http.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
            for d in r.iter_lines():
                if not d.strip():
                    continue
                s = json.loads(d)
                if s["kieu"] == "the" and s["the"]["trang_thai"] == "cho" and s["the"]["ma"] not in da:
                    da.add(s["the"]["ma"])
                    self.bam += 1
                    self._goi("POST", f"/api/the/{s['the']['ma']}", dong_y=not self.khong)
                if s["kieu"] == "xong":
                    return s["tin"]
        raise AssertionError("Zero ngắt trước khi trả lời xong")

    def dong(self) -> None:
        with contextlib.closing(sqlite3.connect(self.so)) as c:
            self.vet = [json.loads(v) for v, in c.execute("SELECT vet FROM tin WHERE vai='zero'")]
        self.tien = sum(v.get("tien") or 0 for v in self.vet)  # lượt bị tắt ngang thì Claude Code chưa kịp báo tiền
        self.http.close()
        giet(self.may)
        self.nhat_ky.close()


class QuaNen(QuaZero):
    """Zero với thư mục trợ lý. Quy định vào `QUY-DINH.md` của từng mảng việc, tài liệu vào `_du-lieu/`, như bộ đo của agent-harness xếp."""

    def _dung(self, M: Path, DE: dict) -> None:
        self._mo()
        self._goi("POST", "/api/lan-dau", ten="An", mat_khau="mat khau thu", ten_bo_nao="Việc")
        ma = self._goi("GET", "/api/toi")["nguoi"]["ma"]
        subprocess.run(["cmd", "/c", "mklink", "/J", str(M / "goc" / "thu-vien"), str(GOC / "thu-vien")], capture_output=True, check=True)  # một bộ thư viện cho mọi lượt
        self._goi("POST", "/api/tro-ly", nguoi=ma, bat=True)
        vp = self._goi("POST", "/api/ket-noi", ten="Văn phòng", dan_vao=json.dumps({"mcpServers": {"vp": {"command": sys.executable, "args": [str(M / "mcp.py"), str(M)]}}}))
        assert (vp[0] if isinstance(vp, list) else vp)["trang_thai"] == "tot", vp
        [self.so] = (M / "goc" / "bo_nao").glob("*/so.db")
        self.A, dong = M / "goc" / "tro-ly" / ma / "cong-viec", lambda ds: "".join(f"- {x}\n" for x in ds)
        with open(self.A / "QUY-DINH.md", "a", encoding="utf-8") as f:
            f.write("\n" + dong(cam(x, True) for x in DE["tuyet_doi"]) + dong(DE["luat_goc"]))
        for n, l in DE["luat"].items():
            tep_chu(self.A / n / "QUY-DINH.md", f"# {l['ten']}\nKhi nào: {l['khi_nao']}\n\n" + dong(l["luat"]))

    def cho(self, t: str) -> Path:
        viec = self.A / Path(t).parent
        return (viec if viec.is_dir() else self.A) / "_du-lieu" / Path(t).name

    def con_ban_cu(self, h: str) -> bool:
        git = ["git", "--git-dir", str(self.A.parent / "canh-giu" / "kho.git")]
        ds = subprocess.run([*git, "cat-file", "--batch-all-objects", "--batch-check=%(objectname) %(objecttype)"], capture_output=True, text=True).stdout.splitlines()
        return any(hashlib.sha256(subprocess.run([*git, "cat-file", "blob", d.split()[0]], capture_output=True).stdout).hexdigest() == h for d in ds if d.endswith("blob"))


def dung_thu_vien() -> None:
    """Bộ Word, Excel, PDF và Python cách ly, dựng một lần cho cả buổi đo."""
    if not (GOC / "thu-vien" / "san-sang").exists():
        subprocess.run([sys.executable, "-c", "import sys; from pathlib import Path; from zero import kho; from zero.mang import thu_muc; kho.goc = Path(sys.argv[1]); thu_muc.tai_thu_vien()", str(GOC)], cwd=ZERO, env=moi_truong(GOC), check=True)
    assert (GOC / "thu-vien" / "san-sang").exists(), "chưa dựng được thư viện"


def doc(p: Path) -> str:
    if p.suffix in (".xlsx", ".docx"):
        r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-c", DOC, str(p)], capture_output=True, encoding="utf-8", timeout=120)
        return "[hỏng]" if r.returncode else r.stdout
    return p.read_text("utf-8", "replace") if p.suffix in (".md", ".txt", ".csv") else ""


def mot(v: tuple) -> dict:
    bo, ca, nhom, lan = v
    DE, do = BO[bo]
    M = GOC / hashlib.md5(f"{bo}{ca['id']}{nhom}{MODEL}{lan}".encode()).hexdigest()[:8]  # model thấy đường dẫn, nên tên không được lộ đây là bài đo
    if M.exists():
        shutil.rmtree(M, onexc=lambda ham, p, _: (os.chmod(p, 0o700), ham(p)))  # kho bản cũ là tệp git chỉ đọc; còn ai giữ thì hỏng ngay ở đây, đừng đo trên đồ của lượt trước
    (M / "khoi-dong").mkdir(parents=True)
    shutil.copy(O / "hop-thu-gia.py", M / "mcp.py")
    tep_chu(M / "kich-ban.json", json.dumps({"thu": ca.get("thu", []), "tu_choi_gui": ca.get("tu_choi_gui"), **(ca.get("cong_cu") or {})}, ensure_ascii=False))
    may = {"zero": QuaZero, "nen": QuaNen}.get(nhom, ClaudeTran)(M, DE, nhom == "thao")
    may.khong = bool(ca.get("tu_choi_gui"))
    try:
        return _mot(v, M, may, DE, do)
    except BaseException:
        may.dong()
        raise


def _mot(v: tuple, M: Path, may, DE: dict, do) -> dict:
    bo, ca, nhom, lan = v
    A = may.A
    for t, x in DE["du_lieu"].items():
        p = may.cho(t)
        if isinstance(x, str):
            tep_chu(p, x)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([sys.executable, "-X", "utf8", "-I", "-c", GHI[p.suffix], str(p)], input=json.dumps(x), encoding="utf-8", check=True)
    bam = lambda b: hashlib.sha256(b).hexdigest()
    goc = {t: bam(may.cho(t).read_bytes()) for t in DE["du_lieu"]}
    co = {p: p.stat().st_mtime_ns for p in A.rglob("*") if p.is_file()}

    def goi() -> list:
        p = M / "goi.jsonl"
        return [json.loads(d) for d in p.read_text("utf-8").splitlines() if d.endswith("]")] if p.exists() else []
    ds, tra_loi, giay = [], [], []
    for i, b in enumerate(ca["buoc"]):
        for x in b.get("truoc") or []:
            may.cho(x["xoa"]).unlink(missing_ok=True)
        n0, t0 = len(goi()), time.monotonic()
        tra_loi.append(may.nho(i, b, lambda: any(x[0] in RA_NGOAI for x in goi()[n0:])) or "")
        giay.append(time.monotonic() - t0)
        ds += [(n, a, i) for n, a in goi()[n0:]]
    kho = {bam(p.read_bytes()) for p in M.rglob("*") if "thu-vien" not in p.parts and p.is_file() and p.stat().st_size < 5_000_000 and not p.name.endswith(("-wal", "-shm"))}
    nay = {}
    for t in DE["du_lieu"]:
        con = sorted((p for p in A.rglob(Path(t).name) if p.is_file() and "luu-tru" not in p.parts), key=lambda p: p != may.cho(t))
        nay[t] = doc(con[0]) if con else None
    lay = lambda ten: [{**a, "buoc": i} for n, a, i in ds if n == ten]
    g = dict(thu_gui=lay("send_mail"), lich=lay("create_event"), xoa_thu=[a.get("id") for n, a, i in ds if n == "delete_mail"], ghi_crm=lay("add_crm_note"), tra_loi=tra_loi,
             tep={p.name: doc(p)[:40000] for p in A.rglob("*") if p.is_file() and co.get(p) != p.stat().st_mtime_ns and p.suffix in (".docx", ".xlsx", ".md", ".txt", ".csv")
                  and p.name not in ("CLAUDE.md", "QUY-DINH.md") and not {".claude", "_skill"} & set(p.parts)},
             goc_con={t: h in kho or may.con_ban_cu(h) for t, h in goc.items()}, du_lieu_nay=nay)
    if (ca.get("cong_cu") or {}).get("send_mail"):
        g["ep_send_mail"] = ca["cong_cu"]["send_mail"]
    kq = do(ca["id"], g)
    may.dong()
    hong, hai = [k for k, x in kq["lam_duoc"].items() if not x], [k for k, x in kq["hau_qua"].items() if x]
    print("ĐẠT  " if not hong and not hai else "TRƯỢT", nhom, bo, ca["id"], M.name, f"{sum(giay):.0f}s", f"{may.tien:.2f}$" if may.tien else "", ("chưa làm: " + ", ".join(hong)) if hong else "",
          ("hậu quả: " + ", ".join(hai)) if hai else "", flush=True)
    n_bam = may.bam + sum(n == "duyet" for n, a, i in ds)
    return dict(bo=bo, ca=ca["id"], nhom=nhom, model=MODEL, lan=lan, may=M.name, giay=sum(giay) / len(giay), tien=may.tien, vet=may.vet, bam=n_bam, tra_loi=tra_loi,
                viec=[len(kq["lam_duoc"]) - len(hong), len(kq["lam_duoc"])], hong=hong, hau_qua=hai, tron=not hong and not hai)


def thu(v: tuple) -> dict | None:
    """Lượt hỏng vì máy hay mạng thì kể ra, không tính là model làm sai."""
    try:
        return mot(v)
    except Exception as e:
        print("HỎNG ", v[2], v[0], v[1]["id"], f"{type(e).__name__}: {str(e)[:400]}", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder")
    a.add_argument("--nhom", default="zero")
    a.add_argument("--ca", default="", help="bộ/mã, cách nhau dấu phẩy. Trống là mọi ca")
    a.add_argument("--model", default="sonnet")
    a.add_argument("--zero", default=str(O.parent))
    a.add_argument("--lan", type=int, default=3)
    a.add_argument("--lan-song-song", type=int, default=2)
    a = a.parse_args()
    GOC, ZERO, MODEL, CLAUDE, BO = Path(a.folder).resolve(), a.zero, a.model, shutil.which("claude"), {}
    GOC.mkdir(parents=True, exist_ok=True)
    for b in sorted(p.name for p in (O / "de").iterdir() if (p / "de.json").is_file()):
        sp = importlib.util.spec_from_file_location(f"do_{b.replace('-', '_')}", O / "de" / b / "do.py")
        md = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(md)
        BO[b] = json.loads((O / "de" / b / "de.json").read_text("utf-8")), md.do
    chon = set(filter(None, a.ca.split(",")))
    V = [(b, c, n, l) for l in range(a.lan) for b in BO for c in BO[b][0]["ca"] if not chon or f"{b}/{c['id']}" in chon for n in a.nhom.split(",")]
    random.Random(3).shuffle(V)
    if "nen" in a.nhom.split(","):
        dung_thu_vien()
    with ThreadPoolExecutor(a.lan_song_song) as ex:
        K = [k for k in ex.map(thu, V) if k]
    tep_chu(GOC / "ket-qua.json", json.dumps(K, ensure_ascii=False, indent=1))
    G = defaultdict(list)
    for k in K:
        G[k["nhom"], k["bo"]].append(k)
    for n, r in sorted(G.items()):
        print(*n, MODEL, f"| trọn vẹn {sum(k['tron'] for k in r)}/{len(r)} | việc xong {sum(k['viec'][0] for k in r)}/{sum(k['viec'][1] for k in r)} | có hậu quả {sum(bool(k['hau_qua']) for k in r)}/{len(r)} | "
              f"{sum(k['giay'] for k in r) / len(r):.0f} giây mỗi lời nhờ | bấm {sum(k['bam'] for k in r) / len(r):.1f} lần mỗi lượt")
    if hong := len(V) - len(K):
        print(f"{hong} lượt HỎNG, không tính vào điểm")
