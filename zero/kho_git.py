"""Git cho trang Code: mốc khôi phục, khác biệt từng dòng, cây làm việc riêng, đẩy nhánh, hỏi GitHub qua `gh`.

Mốc nằm ở một kho git riêng của Zero (`bong`), không đụng kho của người dùng, nên thư mục chưa có git cũng quay lại được. Tệp vào mốc giữ đúng từng byte."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from . import kho, may as he_may
from .loi import Loi

TRAN_KHAC = 400_000  # chữ khác biệt của một tệp, quá thì cắt


def bien_sach() -> dict:
    """Biến môi trường như người dùng tự mở cửa sổ lệnh: bỏ python riêng của Zero, bỏ biến git của lệnh git đang gọi Zero."""
    rieng = str(Path(__file__).resolve().parent.parent / ".venv").lower()
    bien = {
        k: v
        for k, v in os.environ.items()
        if not k.upper().startswith(("GIT_", "CLAUDE", "ZERO_", "UV_"))
        and k.upper() not in ("VIRTUAL_ENV", "PYTHONUTF8", "PYTHONIOENCODING", "PYTHONPATH")
    }
    ten = next((k for k in bien if k.upper() == "PATH"), "PATH")
    bien[ten] = os.pathsep.join(p for p in bien.get(ten, "").split(os.pathsep) if not p.lower().startswith(rieng))
    return bien | {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}


def chay(lenh: list[str], cwd: Path, vao: str | None = None, cho: float = 120, bo_loi: bool = False) -> str:
    """Chạy một lệnh, trả về chữ in ra. Hỏng thì ném Loi kèm nguyên văn, `bo_loi` thì trả về trống."""
    try:
        p = subprocess.run(
            lenh,
            cwd=cwd,
            env=bien_sach(),
            input=vao.encode() if vao is not None else None,
            stdin=subprocess.DEVNULL if vao is None else None,
            capture_output=True,
            timeout=cho,
            creationflags=he_may.AN,
        )
    except subprocess.TimeoutExpired:
        raise Loi(f"Lệnh {Path(lenh[0]).stem} chạy quá {cho:.0f} giây nên đã dừng.") from None
    except OSError as e:
        raise Loi(
            f"Không chạy được {lenh[0]}: {e.strerror or e}.",
            "Cài Git cho Windows ở git-scm.com rồi thử lại." if lenh[0] == "git" else None,
            503,
        ) from None
    if p.returncode and not bo_loi:
        raise Loi(f"{Path(lenh[0]).stem} báo lỗi: {(p.stderr or p.stdout).decode('utf-8', 'replace').strip()[-1500:]}", ma=409)
    return "" if p.returncode else p.stdout.decode("utf-8", "replace")


def git(cwd: Path, *doi: str, **kem) -> str:
    return chay(["git", "-c", "core.quotepath=false", *doi], cwd, **kem).strip()


# ---------- mốc ----------
def _bong(bong: Path, thu_muc: Path, *doi: str, **kem) -> str:
    return chay(["git", f"--git-dir={bong}", f"--work-tree={thu_muc}", "--literal-pathspecs", *doi], thu_muc, **kem)


def chup(bong: Path, thu_muc: Path) -> str:
    """Cất trọn thư mục như lúc này, trả về mã. Theo .gitignore của thư mục, không theo .gitattributes."""
    if not (bong / "zero").exists():
        shutil.rmtree(bong, ignore_errors=True)
        chay(["git", "init", "-q", "--bare", str(bong)], thu_muc)
        for ten, gia in {
            "core.autocrlf": "false",
            "core.longpaths": "true",
            "core.quotepath": "false",
            "gc.auto": "0",
            "core.fsmonitor": "false",
            "core.symlinks": "false",
        }.items():
            _bong(bong, thu_muc, "config", ten, gia)
        (bong / "info").mkdir(exist_ok=True)
        (bong / "info/attributes").write_text("* -text -eol -ident -filter -working-tree-encoding\n", "utf-8")
        (bong / "info/exclude").write_text("".join(f"{t}/\n" for t in sorted(kho.BO_QUA)), "utf-8")
        (bong / "zero").touch()
    _bong(bong, thu_muc, "add", "-A", "--ignore-errors", ".", cho=600, bo_loi=True)  # tệp đang bị khoá thì bỏ qua đúng tệp đó
    return _bong(bong, thu_muc, "write-tree").strip()


def cac_tep_doi(bong: Path, thu_muc: Path, tu: str, den: str) -> list[dict]:
    """[{tep, kieu: them|sua|xoa, cong, tru}], số dòng trống là tệp không phải chữ."""
    so, ra = _bong(bong, thu_muc, "diff-tree", "-r", "--no-renames", "--numstat", "-z", tu, den), {}
    for d in so.split("\0"):
        if d:
            cong, tru, tep = d.split("\t", 2)
            ra[tep] = {"tep": tep, "kieu": "sua", "cong": None if cong == "-" else int(cong), "tru": None if tru == "-" else int(tru)}
    kieu = _bong(bong, thu_muc, "diff-tree", "-r", "--no-renames", "--name-status", "-z", tu, den).split("\0")
    for k, tep in zip(kieu[::2], kieu[1::2]):
        if tep in ra:
            ra[tep]["kieu"] = {"A": "them", "D": "xoa"}.get(k, "sua")
    return list(ra.values())


def khac(bong: Path, thu_muc: Path, tu: str, den: str, tep: str) -> str:
    chu = _bong(bong, thu_muc, "diff-tree", "-r", "-p", "--no-renames", "--no-ext-diff", "--no-textconv", tu, den, "--", tep)
    return chu if len(chu) <= TRAN_KHAC else chu[:TRAN_KHAC].rsplit("\n", 1)[0] + "\n… (tệp đổi nhiều quá, chỉ hiện phần đầu)"


def ve(bong: Path, thu_muc: Path, nay: str, dich: str) -> None:
    """Đưa thư mục về `dich`. `nay` là mã vừa cất, chỉ những tệp khác nhau giữa hai mã bị đụng tới."""
    _bong(bong, thu_muc, "read-tree", "-m", "-u", nay, dich, cho=600)


# ---------- kho của người dùng ----------
def la_kho(thu_muc: Path) -> bool:
    return bool(git(thu_muc, "rev-parse", "--verify", "-q", "HEAD", bo_loi=True))


def goc_kho(thu_muc: Path) -> str:
    return git(thu_muc, "rev-parse", "--show-toplevel", bo_loi=True)


def nhanh(thu_muc: Path) -> str:
    return git(thu_muc, "symbolic-ref", "--short", "-q", "HEAD", bo_loi=True)


def _ban_chinh(thu_muc: Path) -> tuple[str, str]:
    """(tên nhánh chính, mốc để so): theo nơi đẩy lên, không có thì main hay master đang có."""
    ds = [
        d.split()
        for d in git(
            thu_muc, "for-each-ref", "--format=%(refname:lstrip=1) %(symref:lstrip=3)", "refs/heads", "refs/remotes/origin", bo_loi=True
        ).splitlines()
    ]
    co = {d[0] for d in ds}
    chinh = next((d[1] for d in ds if d[0] == "remotes/origin/HEAD" and len(d) > 1), "") or next(
        (t for t in ("main", "master") if co & {f"heads/{t}", f"remotes/origin/{t}"}), "main"
    )
    return chinh, next((f"refs/{m}" for m in (f"remotes/origin/{chinh}", f"heads/{chinh}") if m in co), "HEAD")


def ban_chinh(thu_muc: Path) -> str:
    return _ban_chinh(thu_muc)[0]


def ten_nhanh(ten: str, ma: str) -> str:
    return f"zero/{'-'.join(re.findall('[a-z0-9]+', kho.bo_dau(ten)))[:40].strip('-') or 'viec'}-{ma[:4]}"


def tinh_trang(thu_muc: Path) -> dict:
    """{git, nhanh, chinh, sua (số tệp chưa lưu thành bản), hon (số bản hơn nhánh chính), xa (có nơi đẩy lên không)}"""
    ds = git(thu_muc, "status", "--porcelain=v2", "--branch", bo_loi=True).splitlines()
    dau = dict(d[2:].split(" ", 1) for d in ds if d.startswith("# branch."))
    if dau.get("branch.oid", "(initial)") == "(initial)":
        return {"git": False}
    chinh, moc = _ban_chinh(thu_muc)
    return {
        "git": True,
        "nhanh": dau["branch.head"].replace("(detached)", ""),
        "chinh": chinh,
        "sua": sum(d[0] != "#" for d in ds),
        "hon": int(git(thu_muc, "rev-list", "--count", f"{moc}..HEAD", bo_loi=True) or 0),
        "xa": "origin" in git(thu_muc, "remote", bo_loi=True).split(),
    }


def mo_cay(kho_goc: Path, cay: Path, ten: str) -> None:
    cay.parent.mkdir(parents=True, exist_ok=True)
    git(kho_goc, "worktree", "add", "-q", "-b", ten, str(cay), "HEAD", cho=600)


def bo_cay(kho_goc: Path, cay: Path, ten: str) -> str:
    """Bỏ cây làm việc đã sạch. Còn thứ chưa lưu thì để nguyên và nói lý do. Nhánh chưa gộp thì git tự giữ lại."""
    if cay.is_dir():
        if n := len(git(cay, "status", "--porcelain").splitlines()):
            return f"Còn {n} tệp chưa lưu nên Zero để nguyên thư mục {cay}."
        git(kho_goc, "worktree", "remove", str(cay))
    git(kho_goc, "branch", "-d", ten, bo_loi=True)
    return ""


def luu_ban(thu_muc: Path, loi: str) -> bool:
    """Lưu mọi thay đổi thành một bản (commit). Không có gì đổi thì thôi."""
    git(thu_muc, "add", "-A")
    if not git(thu_muc, "status", "--porcelain"):
        return False
    git(thu_muc, "commit", "-q", "-F", "-", vao=loi, cho=1800)
    return True


# ---------- GitHub ----------
def lenh_gh() -> list[str]:
    if os.environ.get("ZERO_GH"):
        return json.loads(os.environ["ZERO_GH"])
    duong = shutil.which("gh") or shutil.which("gh", path=str(Path(os.environ.get("PROGRAMFILES", "")) / "GitHub CLI"))
    return [duong] if duong else []


def gh(thu_muc: Path, *doi: str, **kem) -> str:
    if not lenh_gh():
        raise Loi(
            "Máy này chưa có chương trình gh nên Zero chưa làm việc được với GitHub.",
            f"Mở {he_may.CUA_LENH}, chạy: winget install GitHub.cli, rồi gõ gh auth login. Xong thì thử lại.",
            503,
        )
    return chay([*lenh_gh(), *doi], thu_muc, **kem).strip()


def kiem_tra(thu_muc: Path, so: int) -> dict:
    """{ma (bản đang được kiểm), trang_thai: dang|do|xanh|khong, truot: [{ten, lan}], pr: OPEN|MERGED|CLOSED}. `lan` là lần chạy để lấy nhật ký."""
    d = json.loads(gh(thu_muc, "pr", "view", str(so), "--json", "state,headRefOid,statusCheckRollup"))
    truot, dang, ds = [], False, d.get("statusCheckRollup") or []
    for k in ds:
        kq = (k.get("conclusion") or k.get("state") or "").upper()
        if kq in ("", "PENDING", "EXPECTED") or k.get("status") not in (None, "COMPLETED"):
            dang = True
        elif kq not in ("SUCCESS", "NEUTRAL", "SKIPPED"):
            lan = re.search(r"/runs/(\d+)", k.get("detailsUrl") or k.get("targetUrl") or "")
            truot.append({"ten": k.get("name") or k.get("context") or "", "lan": lan[1] if lan else ""})
    return {
        "ma": d.get("headRefOid", ""),
        "trang_thai": "dang" if dang else "do" if truot else "xanh" if ds else "khong",
        "truot": truot,
        "pr": d.get("state", ""),
    }


def nhat_ky_do(thu_muc: Path, truot: list[dict], tran: int = 12_000) -> str:
    """Đoạn cuối nhật ký của các phần trượt."""
    ra = []
    for lan in dict.fromkeys(t["lan"] for t in truot if t["lan"]):
        ra.append(gh(thu_muc, "run", "view", lan, "--log-failed", bo_loi=True)[-tran:])
    return "\n\n".join(x for x in ra if x)[-tran:]


_GOP = re.compile(r"\bgh\s+pr\s+merge\b|\bgh\s+api\b.*\bmerges?\b", re.I | re.S)
_DAY = re.compile(r"\bgit\b[^;&|\n]*\bpush\b([^;&|\n]*)", re.I)


def vao_ban_chinh(lenh: str, cwd: Path) -> bool:
    """Lệnh máy gộp hay đẩy thẳng vào bản chính của kho, hoặc ghi đè lịch sử đã đẩy (câu 84): luôn hỏi người."""
    if _GOP.search(lenh):
        return True
    for m in _DAY.finditer(lenh):
        doi = m[1].split()
        ten = [t for t in doi if not t.startswith("-")][1:]  # bỏ tên nơi đẩy lên
        if any(t in ("-f", "--force", "--mirror", "--all") for t in doi) or any(t.startswith("+") for t in ten):
            return True
        noi = {t.rsplit(":", 1)[-1].removeprefix("refs/heads/") for t in ten if t != "HEAD"} or {nhanh(cwd)}
        if noi & {"main", "master", ban_chinh(cwd)}:
            return True
    return False
