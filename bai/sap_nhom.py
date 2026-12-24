"""Chạy riêng một tiến trình: hỏi danh sách chương trình của một nhóm trong lúc nhóm sinh và tắt con liên tục. Sập thì mã thoát khác 0."""
import subprocess
import sys

from zero import dong_co

VONG = int(sys.argv[1])
CON = f"import subprocess,sys\nfor _ in range({VONG}):\n    [subprocess.Popen([sys.executable,'-S','-c','pass'], creationflags=0x08000000) for _ in range(6)]\n"
p = subprocess.Popen([sys.executable, "-S", "-c", f"input(); exec({CON!r})"], stdin=subprocess.PIPE, creationflags=0x08000000)
cay = dong_co.CayTienTrinh(p.pid)
p.stdin.write(b"\n")
p.stdin.flush()
lan = nhieu = 0
while p.poll() is None:
    ds = cay.con()
    lan, nhieu = lan + 1, max(nhieu, len(ds), sum(1 for x in ds if x))
cay.giet()
print(lan, nhieu)
