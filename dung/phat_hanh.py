"""Dựng bản Zero công khai ra một thư mục: uv run --locked python dung/phat_hanh.py <thư mục ra> <chủ/kho trên GitHub>

Thư mục trống thì thành kho git mới tinh. Thư mục đang là bản công khai lần trước thì nối thêm một lần ghi, để máy đã cài bấm Cập nhật được.

Chỉ thứ có trong `soi_rieng.CHO` mới đi. Lịch sử của kho này không đi theo. Còn dấu của ai hay của máy nào thì dừng và chỉ ra chỗ đó. Tệp này không đẩy gì lên mạng: người xem lại rồi tự đẩy."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

from soi_rieng import GOC, soi, ten_rieng, tep_cong_khai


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
    if not ten_rieng():
        print("Máy này chưa có danh sách tên riêng nên không biết tên ai để dò. Ghi tên, email, tên khách vào .git/ten-rieng.txt, mỗi dòng một tên.")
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
        for k, v in (("user.name", "Zero"), ("user.email", "zero@users.noreply.github.com"), ("core.hooksPath", ".githooks")):  # ghi tiếp trong kho này cũng không lộ tên, và vẫn bị quét
            git("config", k, v)
    shutil.copyfile(GOC / git_day("rev-parse", "--git-common-dir") / "ten-rieng.txt", ra / ".git/ten-rieng.txt")
    git("add", "-A")
    git("update-index", "--chmod=+x", "zero.sh", "cai.sh", *(d for d in ds if d.startswith("nen/") and (d.endswith(".command") or d.rsplit("/", 1)[1] in ("so", "lay-lai", "mo"))))
    ban = re.search(r'^version = "(.+)"', (GOC / "pyproject.toml").read_text("utf-8"), re.M)[1]
    git("commit", "-q", "-m", f"Zero {ban}", "-m", f"Đã qua {dau['so']} bài kiểm.")
    print(f"Xong: {len(ds)} tệp ở {ra}. Xem lại, rồi tự đẩy lên {kho}.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
