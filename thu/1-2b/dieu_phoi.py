"""Thử 1.2b, việc 3: tệp của điều phối, trên một bản chép có git của kho thật ở thư mục tạm.

Bản chép không cài móc pre-commit (chạy `kiem.py ghi` ở đó phải dựng lại môi trường), nên trước mỗi lần ghi
script gọi thẳng `dung\\gac.py ghi` của bản chép, đúng thứ mà móc gọi qua bài T1.10. Không đụng kho thật.

Chạy: `uv run python thu\\1-2b\\dieu_phoi.py`
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KHO = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> int:
    tam = Path(tempfile.mkdtemp(prefix="zero-1-2b-dp-"))
    k = tam / "kho"

    def git(*lenh: str, noi=k) -> str:
        return subprocess.run(["git", "-C", str(noi), "-c", "core.quotepath=false", *lenh], capture_output=True,
                              check=True).stdout.decode("utf-8", "replace")

    def gac(*lenh: str) -> tuple[int, list[str]]:
        kq = subprocess.run([sys.executable, str(k / "dung" / "gac.py"), *lenh], capture_output=True)
        return kq.returncode, [d for d in kq.stdout.decode("utf-8", "replace").splitlines() if d.startswith("ĐỎ")]

    def ghi(tep: str, chu: str, noi_them=False) -> None:
        p = k / tep
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(((p.read_bytes().decode("utf-8") if noi_them and p.exists() else "") + chu).encode("utf-8"))

    sai = 0

    def xet(ten: str, dung: bool, them: str = "") -> None:
        nonlocal sai
        sai += not dung
        print(f"{'ĐẠT ' if dung else 'HỎNG'} {ten}{(': ' + them) if them else ''}")

    try:
        git("clone", "-q", str(KHO), str(k), noi=KHO)
        git("config", "user.email", "thu@zero.invalid")
        git("config", "user.name", "Thu")
        for dong in git("status", "--porcelain", "-uall", noi=KHO).splitlines():  # chép bản đang sửa, chưa ghi
            ten = dong[3:].strip().strip('"')
            if (KHO / ten).is_file():
                (k / ten).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(KHO / ten, k / ten)
        git("add", "-A")
        if git("status", "--porcelain").strip():
            git("commit", "-q", "-m", "1.2: bản đang làm")
        phieu = next((k / "phieu").glob("phieu-1-3-*.md")).name
        sys.path.insert(0, str(k))
        from dung import gac as bo_gac
        dau = bo_gac.pham_vi(bo_gac.doc(k / "phieu" / phieu))[0]
        cua_lat = dau + "x_thu_1_2b.py" if dau.endswith("/") else dau

        ghi("phieu/dang-lam.md", f"Đang làm: `{phieu}`\n")
        git("add", "-A")
        ma, do = gac("ghi")
        xet("1. Điều phối ghi phieu/dang-lam.md để mở lát 1.3: tầng ghi xanh", ma == 0, "; ".join(do))
        git("commit", "-q", "-m", "Dieu phoi mo lat 1.3")

        ghi("phieu/so-tien-do.md", "\n- dòng thử của điều phối\n", noi_them=True)
        ghi("dung/van_tay_duyet.txt", "", noi_them=True)
        ghi(".gitattributes", "# thử\n", noi_them=True)
        ghi("phieu/phieu-1-4-" + next((k / "phieu").glob("phieu-1-4-*.md")).name[10:], "\n", noi_them=True)
        git("add", "-A")
        ma, do = gac("ghi")
        xet("2. Lát 1.3 đang mở, điều phối ghi sổ, phiếu 1.4, .gitattributes: tầng ghi xanh", ma == 0, "; ".join(do))
        git("commit", "-q", "-m", "Dieu phoi ghi so")

        ghi(cua_lat, "x = 1\n", noi_them=True)
        git("add", "-A")
        ma, do = gac("ghi")
        xet(f"3. Phiên con sửa {cua_lat} (trong mục 7): tầng ghi xanh", ma == 0, "; ".join(do))
        ghi("dung/kiem.py", "\n# thử\n", noi_them=True)
        ma, do = gac("ghi")
        xet("4. Phiên con sửa thêm dung/kiem.py (ngoài mục 7): tầng ghi đỏ",
            ma == 1 and any("dung/kiem.py" in d for d in do), "; ".join(do)[:200])
        git("checkout", "-q", "--", "dung/kiem.py")

        ghi("phieu/so-tien-do.md", "- dòng phiên con tự ghi\n", noi_them=True)
        git("add", "-A")
        ma, do = gac("ghi")
        xet("5. Lần ghi lẫn tệp của lát với phieu/so-tien-do.md: tầng ghi đỏ",
            ma == 1 and any("phieu/so-tien-do.md" in d for d in do), "; ".join(do)[:200])
        git("commit", "-q", "-m", "1.3: làm và tự sửa sổ")  # bản chép không có móc, nên lần ghi này lọt để thử tầng lat
        ma, do = gac("lat", "1.3")
        dp = [d for d in do if "điều phối" in d]
        xet("6. Lần ghi `1.3:` đụng phieu/so-tien-do.md: tầng lat đỏ", ma == 1 and len(dp) == 1, "; ".join(dp))
        ma, do = gac("lat", "1.2")
        xet("7. Tầng lat của lát 1.2 không bị vạ lây", not any("phạm vi" in d for d in do), "; ".join(do)[:200])
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    print(f"{7 - sai}/7 đạt")
    return 1 if sai else 0


if __name__ == "__main__":
    sys.exit(main())
