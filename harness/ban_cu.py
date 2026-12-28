"""Chụp thư mục làm việc trước mỗi lượt vào một kho git riêng, để lỡ xoá hay lỡ sửa vẫn lấy lại được. Kho nằm ngoài thư mục của người dùng."""
import os
import subprocess
import threading
from pathlib import Path

from .chu import gon, khong_dau
from .thu_muc import Cay

QUA_LON = 20_000_000


class KhoCu:
    def __init__(self, kho: Path, viec: Path):
        self.kho, self.viec, self.khoa = kho, viec, threading.Lock()

    def _git(self, *a: str, vao: bytes = b"") -> subprocess.CompletedProcess:
        moi_truong = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        return subprocess.run(["git", "--git-dir", str(self.kho), "--work-tree", str(self.viec), "-c", "core.quotepath=off", "-c", "core.autocrlf=false", "-c", "core.longpaths=true",
                               "-c", "user.name=tro-ly", "-c", "user.email=tro-ly@localhost", *a], cwd=self.viec, input=vao, capture_output=True, env=moi_truong,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def _chay(self, *a: str, vao: bytes = b"") -> str:
        r = self._git(*a, vao=vao)
        if r.returncode:
            raise OSError(f"Không chụp được thư mục làm việc: {r.stderr.decode('utf-8', 'replace')[-300:]}")
        return r.stdout.decode("utf-8", "replace")

    def chup(self, vi: str, cay: Cay) -> None:
        """Chụp nếu có gì đổi. Bị tắt ở đâu cũng được: lần sau chụp lại từ thứ đang có."""
        with self.khoa:
            if not (self.kho / "HEAD").exists():
                self.kho.mkdir(parents=True, exist_ok=True)
                self._chay("init", "-q")
                (self.kho / "info").mkdir(exist_ok=True)
                (self.kho / "info" / "attributes").write_text("* -text -filter\n")  # giữ đúng từng byte, kể cả khi thư mục có .gitattributes riêng
            (self.kho / "index.lock").unlink(missing_ok=True)  # đang giữ khoá, nên chỉ có thể là đồ sót
            ten = [t.ten for t in cay.tep if t.co <= QUA_LON]
            self._chay("update-index", "--add", "--remove", "-z", "--stdin", vao=b"".join(t.encode() + b"\0" for t in ten))  # không dùng `git add`: nó so từng tên với mọi tệp
            co = {t for t in self._chay("ls-files", "-z").split("\0") if t}
            if mat := [t for t in co - set(ten) if not os.path.lexists(self.viec / t)]:  # quá lớn hay vừa đẩy lên mây thì vẫn còn đó, không phải đã xoá
                self._chay("update-index", "--force-remove", "-z", "--stdin", vao=b"\0".join(t.encode() for t in mat))
            if self._git("diff", "--cached", "--quiet").returncode:
                self._chay("commit", "-qm", gon(vi, 80) or "chụp")

    def cac_ban(self, tu: str = "") -> list[dict]:
        """Các bản cũ, mới trước: {ma, tep, kieu, luc, vi}. `ma` đưa thẳng cho `lay_lai`."""
        if not (self.kho / "HEAD").exists():
            return []
        r, ra = self._git("log", "--no-renames", "--name-status", "--format=%x01%h|%cd|%s", "--date=format:%d/%m/%Y %H:%M"), []
        for k in r.stdout.decode("utf-8", "replace").split("\x01")[1:]:
            dau, *ds = k.strip().splitlines()
            ma, luc, vi = dau.split("|", 2)
            for kieu, ten in (d.split("\t", 1) for d in ds if d):
                if all(x in khong_dau(ten) for x in khong_dau(tu).split()):
                    ra.append({"ma": f"{ma}~1" if kieu == "D" else ma, "tep": ten, "kieu": {"D": "xoa", "A": "moi"}.get(kieu, "sua"), "luc": luc, "vi": vi})
        return ra

    def lay_lai(self, ma: str, tep: str) -> Path:
        """Đưa đúng bản đó về chỗ cũ, giống từng byte."""
        if not any(b["ma"] == ma and b["tep"] == tep for b in self.cac_ban()):  # mã và tên có khi do model đưa vào
            raise FileNotFoundError(f"Bản {ma} không có {tep}.")
        r = self._git("show", f"{ma}:{tep}")
        if r.returncode:
            raise FileNotFoundError(f"Bản {ma} không có {tep}.")
        dich = self.viec / tep
        dich.parent.mkdir(parents=True, exist_ok=True)
        dich.write_bytes(r.stdout)
        return dich
