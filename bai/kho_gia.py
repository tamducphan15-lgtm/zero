"""GitHub giả: hỏi nhánh theo đường của git và tải zip đúng một commit. Dùng cho bài kiểm và cho lần thử thật với kho mẫu tự dựng.
uv run python bai/kho_gia.py <thư mục>: mỗi thư mục con <thư mục>/<tên>/<số bản> là một bản của kho mau/<tên>, số lớn nhất là mới nhất."""
import hashlib
import io
import sys
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Kho:
    def __init__(self, cong: int = 0):
        self.ban: dict[str, dict[str, dict]] = {}  # kho -> commit -> {đường dẫn: chữ}
        self.nhanh: dict[str, dict[str, str]] = {}
        self.so_lan_tai = 0
        kho = self

        class Tra(BaseHTTPRequestHandler):
            def do_GET(self):
                phan = self.path.split("?")[0].strip("/").split("/")
                repo, viec = "/".join(phan[:2]), phan[2:]
                than = None
                if viec == ["info", "refs"] and repo in kho.nhanh:
                    ds = kho.nhanh[repo]
                    dong = [f"{ds['main']} HEAD\0symref=HEAD:refs/heads/main", *(f"{b} refs/heads/{n}" for n, b in ds.items())]
                    than = ("001e# service=git-upload-pack\n0000" + "".join(f"{len(d) + 5:04x}{d}\n" for d in dong) + "0000").encode()
                elif viec[:1] == ["zip"] and viec[1] in kho.ban.get(repo, {}):
                    kho.so_lan_tai += 1
                    ra = io.BytesIO()
                    with zipfile.ZipFile(ra, "w") as z:
                        for d, chu in kho.ban[repo][viec[1]].items():
                            z.writestr(f"{phan[1]}-{viec[1]}/{d}", chu)
                    than = ra.getvalue()
                self.send_response(200 if than is not None else 404)
                self.end_headers()
                self.wfile.write(than or b"")

            def log_message(self, *_):
                pass
        self.may = ThreadingHTTPServer(("127.0.0.1", cong), Tra)
        self.dia_chi = f"http://127.0.0.1:{self.may.server_port}"
        threading.Thread(target=self.may.serve_forever, daemon=True).start()

    def day(self, repo: str, tep: dict, nhanh: str = "main") -> str:
        """Thêm một commit vào nhánh, trả mã commit."""
        ma = hashlib.sha1(repr((nhanh, sorted(tep.items()), len(self.ban.get(repo, {})))).encode()).hexdigest()
        self.ban.setdefault(repo, {})[ma] = tep
        self.nhanh.setdefault(repo, {})[nhanh] = ma
        return ma


if __name__ == "__main__":
    k = Kho(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    goc = Path(sys.argv[1])
    print(k.dia_chi, flush=True)
    for dong in ["", *sys.stdin]:  # mỗi dòng "<tên> <số bản>" đẩy thêm một bản
        for ten, so in [dong.split()] if dong.split() else [(d.name, "1") for d in goc.iterdir() if d.is_dir()]:
            t = goc / ten / so
            print(ten, so, k.day(f"mau/{ten}", {p.relative_to(t).as_posix(): p.read_bytes() for p in sorted(t.rglob("*")) if p.is_file()}), flush=True)
