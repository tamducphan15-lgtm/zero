"""Dựng bản Zero công khai ra một thư mục: uv run --locked python dung/phat_hanh.py <thư mục ra> <chủ/kho trên GitHub>

Thư mục trống thì thành kho git mới tinh. Thư mục đang là bản công khai lần trước thì nối thêm một lần ghi, để máy đã cài bấm Cập nhật được.

Chỉ thứ có trong CHO mới đi. Lịch sử của kho này không đi theo. Còn dấu của ai hay của máy nào thì dừng và chỉ ra chỗ đó. Tệp này không đẩy gì lên mạng: người xem lại rồi tự đẩy."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
CHO = (".github", "zero", "harness", "nen", "web", "gioi-thieu", "Zero.cmd", "zero.sh", "cai.ps1", "cai.sh", "pyproject.toml", "uv.lock", ".gitignore", ".gitattributes", "LICENSE", "README.md")
TRU = ("web/trang-cu.md",)
CHU = {".py", ".js", ".md", ".css", ".html", ".json", ".toml", ".cmd", ".sh", ".ps1", ".txt", ".svg", ".frag", ".lock", ""}
MAU = ((r"[\w.+-]+@(?!2x)[\w-]+\.(?!example\b)[a-z]{2,}", "địa chỉ email"), (r"\b[C-Z]:\\+(?!Program Files|Windows|x\\|Tài liệu|\\?\\?\?)[\w-]+", "đường dẫn của một máy"), (r"/(?:home|Users)/(?!runner\b|\$)[a-z][\w-]+", "thư mục nhà của ai đó"),
       (r"(?<![\w/])\d{6,10}:[\w-]{35}\b|\bsk-[\w-]{20,}|\bgh[pousr]_\w{30,}|\bAKIA[0-9A-Z]{16}\b|-----BEGIN [A-Z ]*PRIVATE KEY", "khoá bí mật"), (r"\banh Tâm\b|\bJavis\b|\bcâu \d{3}\b", "chuyện riêng của người dựng"))
DUOC = re.compile(r"@(?:users\.noreply\.github\.com|anthropic\.com|example\.|claude|playwright|types|modelcontextprotocol)|^(?:git|name|ten|user|you|email|abc|a|x|shop|cskh|hotro|support|info|contact|sales|noreply|no-reply)@", re.I)


def tep_cong_khai() -> list[str]:
    ds = subprocess.run(["git", "ls-files", "-z", "--", *CHO], cwd=GOC, capture_output=True, check=True).stdout.decode().split("\0")
    return [d for d in ds if d and d not in TRU]


def soi(ds: list[str], goc: Path = GOC) -> list[str]:
    """Các chỗ còn dấu riêng, mỗi chỗ một dòng. Trống là sạch."""
    rieng = [re.escape(x) for k in ("user.name", "user.email") if (x := subprocess.run(["git", "config", k], cwd=GOC, capture_output=True, text=True).stdout.strip())]
    mau, ra = [*((re.compile(m), t) for m, t in MAU), *((re.compile(rf"\b{x}\b", re.I), "tên hay email của người đang giữ kho") for x in rieng)], []
    for d in ds:
        p = goc / d
        if p.suffix.lower() not in CHU or "/ngoai/" in d or d.startswith("web/3d/") or p.name == "uv.lock":
            continue
        for so, dong in enumerate(p.read_text("utf-8", "replace").splitlines(), 1):
            ra += [f"{d}:{so}: {ten}: {m[0][:60]}" for r, ten in mau for m in r.finditer(dong) if not DUOC.search(m[0])]
    return ra


def main() -> int:
    ra, kho = Path(sys.argv[1]).resolve(), sys.argv[2]
    git_day = lambda *a: subprocess.run(["git", *a], cwd=GOC, capture_output=True, text=True, encoding="utf-8").stdout.strip()  # noqa: E731
    cu = (ra / ".git").is_dir()
    if not cu and ra.exists() and any(ra.iterdir()):
        print(f"{ra} đang có tệp mà không phải bản công khai lần trước. Chọn thư mục trống.")
        return 1
    if git_day("status", "--porcelain"):
        print("Còn thay đổi chưa ghi. Ghi vào kho trước, bản công khai phải đúng bản đã kiểm.")
        return 1
    sys.path.insert(0, str(GOC))
    from zero.mang.cap_nhat import da_kiem
    dau = da_kiem("HEAD", GOC)
    if not dau:
        print("Bản này chưa qua bộ bài kiểm trên máy này.")
        return 1
    ds = tep_cong_khai()
    if con := soi(ds):
        print(f"Chưa công khai được, còn {len(con)} chỗ:", *con[:60], sep="\n")
        return 1
    git = lambda *a: subprocess.run(["git", "-c", "user.name=Zero", "-c", "user.email=zero@users.noreply.github.com", "-c", "core.autocrlf=false", "-c", "core.hooksPath=", *a], cwd=ra, check=True)  # noqa: E731
    if cu:
        git("rm", "-rq", "--ignore-unmatch", ".")
    for d in ds:
        (ra / d).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(GOC / d, ra / d)
    for d in ("README.md", "cai.ps1", "cai.sh"):
        p = ra / d
        p.write_text(p.read_text("utf-8").replace("CHU-KHO/zero", kho), "utf-8", newline="\n")
    if not cu:
        git("init", "-q", "-b", "main")
    git("add", "-A")
    git("update-index", "--chmod=+x", "zero.sh", "cai.sh", *(d for d in ds if d.startswith("nen/") and (d.endswith(".command") or d.rsplit("/", 1)[1] in ("so", "lay-lai", "mo"))))
    ban = re.search(r'^version = "(.+)"', (GOC / "pyproject.toml").read_text("utf-8"), re.M)[1]
    git("commit", "-q", "-m", f"Zero {ban}", "-m", f"Đã qua {dau['so']} bài kiểm.")
    print(f"Xong: {len(ds)} tệp ở {ra}. Xem lại, rồi tự đẩy lên {kho}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
