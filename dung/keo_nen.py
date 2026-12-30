"""Kéo bản agent-harness mới vào `nen/`: gộp ba chiều, giữ phần Zero đã sửa thêm. Mã bản đã gộp nằm ở `nen/NGUON.txt`.

    uv run --no-project python dung/keo_nen.py <địa chỉ hay thư mục của kho agent-harness>

Chỗ hai bên cùng sửa thì để lại dấu <<<<<<< trong tệp và kể ra. Gỡ xong, chạy `nen/do-diem/kiem-nhanh.py` rồi trọn bộ kiểm của Zero."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

NEN = Path(__file__).resolve().parents[1] / "nen"
NGUON = NEN / "NGUON.txt"
RIENG = {"NGUON.txt"}  # tệp của Zero, kho kia không có


def git(o: Path, *a: str, sai=False) -> str:
    r = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.quotepath=off", "-c", "user.name=zero", "-c", "user.email=zero@localhost", *a], cwd=o, capture_output=True, encoding="utf-8", errors="replace",
                       env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
    if r.returncode and not sai:
        sys.exit(f"git {a[0]}: {r.stderr.strip()}")
    return r.stdout.strip()


def main(kho: str) -> int:
    cu = NGUON.read_text("utf-8").split()[0]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        o = Path(tam) / "kho"
        git(Path(tam), "clone", "-q", str(Path(kho).resolve()) if Path(kho).is_dir() else kho, str(o))
        moi = git(o, "rev-parse", "HEAD")
        if moi == cu:
            print("Đã là bản mới nhất.")
            return 0
        if git(NEN, "status", "--porcelain", "--", "."):
            sys.exit("Trong nen/ còn thứ chưa ghi vào git. Ghi hay bỏ đi rồi kéo, để không đè mất gì.")
        print(git(o, "log", "--no-merges", "--format=%h %s", f"{cu}..{moi}"))
        git(o, "checkout", "-q", "-b", "zero", cu)
        co = [p for p in git(NEN, "ls-files").splitlines() if p not in RIENG]
        for ten in {*git(o, "ls-files").splitlines()} - {*co}:
            (o / ten).unlink()
        crlf = set()
        for ten in co:
            tho = (NEN / ten).read_bytes()
            if b"\r\n" in tho and b"\r\n" not in subprocess.run(["git", "show", f"{cu}:{ten}"], cwd=o, capture_output=True).stdout:
                crlf.add(ten)
                tho = tho.replace(b"\r\n", b"\n")
            (o / ten).parent.mkdir(parents=True, exist_ok=True)
            (o / ten).write_bytes(tho)
        git(o, "add", "-A")
        git(o, "commit", "-q", "--allow-empty", "-m", "phần Zero đã sửa")
        git(o, "merge", "--no-commit", moi, sai=True)
        vuong = git(o, "diff", "--name-only", "--diff-filter=U").splitlines()
        git(o, "add", "-A")
        sau = git(o, "ls-files").splitlines()
        for ten in {*co} - {*sau}:
            (NEN / ten).unlink()
        for ten in sau:
            tho = (o / ten).read_bytes()
            tho = tho.replace(b"\n", b"\r\n") if ten in crlf else tho
            if not (NEN / ten).is_file() or (NEN / ten).read_bytes() != tho:
                (NEN / ten).parent.mkdir(parents=True, exist_ok=True)
                (NEN / ten).write_bytes(tho)
                print("đổi", ten)
    if vuong:
        print("\n".join(["", "Còn vướng, phải gỡ tay:", *vuong, "Tệp nào không có dấu <<<<<<< là một bên xoá, một bên sửa: tự chọn giữ hay bỏ.", f"Gỡ xong thì ghi {moi} vào nen/NGUON.txt."]))
    else:
        NGUON.write_text(f"{moi}\n", "utf-8", newline="\n")
        print("\nGộp sạch.")
    return int(bool(vuong))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
