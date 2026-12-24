"""Thử thật mảng Code, Chi phí, Máy này, Sao lưu, YouTube bằng Claude thật: uv run python dung/thu_may_tinh.py <cổng trống>. Tự mở một Zero ở thư mục tạm mới, xong thì tắt đúng Zero đó.
1. Kho mẫu có một lỗi thật, Zero sửa trong cây riêng cho bài kiểm xanh, thư mục gốc không đổi, rồi trả về mốc đúng từng byte.
2. Video YouTube có phụ đề công khai: câu trả lời phải nêu được ý và mốc thời gian.
3. Tổng ở trang Chi phí khớp vết từng câu cộng sổ việc nền.
4. Sao lưu, làm hỏng dữ liệu, khôi phục, so từng tệp; bản mã hoá ở ngoài mở lại được.
Không câu nào nhờ gửi, đăng hay điều khiển ứng dụng."""
import json
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from zero import kho_git  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
CONG, THU = sys.argv[1], Path(tempfile.mkdtemp(prefix="zero-thu-mt-"))
KHO, DU = THU / "gio-hang", THU / "du-lieu"
k = httpx.Client(base_url=f"http://127.0.0.1:{CONG}", timeout=300)
hong, dau = [], time.monotonic()
MA = '''def tam_tinh(mon):
    return sum(m["gia"] * m["so_luong"] for m in mon)


def giam_gia(tien, phan_tram):
    """Giảm theo phần trăm, tối đa 50.000 đồng."""
    return tien - max(tien * phan_tram // 100, 50_000)
'''
BAI = '''import unittest
from gio_hang import giam_gia


class Bai(unittest.TestCase):
    def test_duoi_tran(self):
        self.assertEqual(giam_gia(100_000, 10), 90_000)

    def test_cham_tran(self):
        self.assertEqual(giam_gia(2_000_000, 10), 1_950_000)
'''


def xem(ten: str, dat: bool, them="") -> None:
    print(f"[{time.monotonic() - dau:4.0f}s] {'ĐẠT ' if dat else 'HỎNG'} {ten} {them}", flush=True)
    if not dat:
        hong.append(ten)


def hoi(chu: str, ht: str = "") -> dict:
    ht = ht or k.post("/api/hoi-thoai").json()["ma"]
    ma = k.post(f"/api/hoi-thoai/{ht}/tin", json={"chu": chu}).json()["tin_zero"]["ma"]
    with k.stream("GET", f"/api/tin/{ma}/dong") as r:
        for d in r.iter_lines():
            sk = json.loads(d)
    return sk["tin"]


def bai_kiem(cho: Path) -> bool:
    return subprocess.run(["python", "-m", "unittest", "-q"], cwd=cho, env=kho_git.bien_sach(), capture_output=True).returncode == 0


def so(tep: Path, lenh: str) -> list[tuple]:
    with closing(sqlite3.connect(tep)) as con:  # không đóng thì Zero không thay được sổ lúc khôi phục
        return con.execute(lenh).fetchall()


def thu_code() -> None:
    KHO.mkdir()
    (KHO / "gio_hang.py").write_text(MA, "utf-8")
    (KHO / "test_gio_hang.py").write_text(BAI, "utf-8")
    for d in (["init", "-q", "-b", "main"], ["config", "user.name", "Thu"], ["config", "user.email", "thu@example.com"], ["add", "-A"], ["commit", "-qm", "ban dau"]):
        kho_git.git(KHO, *d)
    ma = k.post("/api/ma-nguon", json={"thu_muc": str(KHO), "ten": "Sửa giảm giá", "cay": True}).json()["ma"]
    cay = Path(k.get(f"/api/ma-nguon/{ma}").json()["thu_muc"])
    truoc = {p.name: p.read_bytes() for p in cay.glob("*.py")}
    xem("Kho mẫu đang đỏ", not bai_kiem(cay))
    t = hoi("Bài kiểm trong kho này đang trượt. Tìm nguyên nhân, sửa cho đúng, chạy lại bài kiểm. Đừng sửa bài kiểm.", ma)
    xem("Zero sửa cho bài kiểm xanh", t["trang_thai"] == "xong" and bai_kiem(cay) and (cay / "test_gio_hang.py").read_bytes() == truoc["test_gio_hang.py"], f"{t['ms'] / 1000:.0f} giây, đổi {t['mang'].get('ma_nguon', {}).get('tep')}")
    xem("Thư mục gốc không đổi", (KHO / "gio_hang.py").read_text("utf-8") == MA)
    k.post(f"/api/ma-nguon/{ma}/ve", json={"moc": t["mang"]["ma_nguon"]["moc"]}).raise_for_status()
    xem("Trả về trước lượt đúng từng byte", {p.name: p.read_bytes() for p in cay.glob("*.py")} == truoc)


def thu_youtube() -> None:
    t = hoi("Trong video https://www.youtube.com/watch?v=jNQXAC9IVRw người ta nói gì về con voi? Trả lời một câu, kèm mốc thời gian.")
    xem("YouTube: đọc phụ đề thật", any(b["ten"].endswith("doc_youtube") and b["trang_thai"] == "xong" for b in t["buoc"]) and "vòi" in t["chu"].lower() and "0:0" in t["chu"], t["chu"][:160].replace("\n", " "))


def thu_nho() -> None:
    hoi("Tôi là chủ một cửa hàng hoa ở Đà Lạt, sáng nào cũng nhập hoa lúc năm giờ, nên báo cáo gửi trước giờ đó thì tôi mới đọc kịp.")


def tep() -> dict:
    return {p.relative_to(DU / "bo_nao").as_posix(): p.read_bytes() for p in (DU / "bo_nao").glob("*/tep/**/*") if p.is_file()}


def thu_sao_luu() -> None:
    nao = k.get("/api/toi").json()["bo_nao"][0]["ma"]
    cho = DU / "bo_nao" / nao / "tep"
    for i in range(200):
        t = cho / f"Sổ {i % 7}" / f"ghi chú {i}.md"
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_bytes(f"# Ghi chú {i}\r\n{'chữ có dấu ' * (i % 50)}\n".encode())
    (cho / "anh.bin").write_bytes(os.urandom(9_000_000))
    ngoai = THU / "Google Drive"
    ngoai.mkdir()
    mk = secrets.token_hex(8)
    k.put("/api/sao-luu/ngoai", json={"thu_muc": str(ngoai), "mat_khau": mk}).raise_for_status()
    luc = time.monotonic()
    r = k.post("/api/sao-luu").json()
    lau, truoc = time.monotonic() - luc, tep()
    xem("Sao lưu trong máy và ra ngoài", not r["trong"]["loi"] and not r["ngoai"]["loi"], f"{len(truoc)} tệp, {lau:.1f} giây")
    r2 = k.post("/api/sao-luu/thu").json()
    xem("Mở lại thử cả hai bản", not r2["thu_trong"]["loi"] and not r2["thu_ngoai"]["loi"], f"{r2['thu_trong']['giay']} và {r2['thu_ngoai']['giay']} giây")
    shutil.rmtree(cho / "Sổ 3")
    (cho / "Sổ 1/ghi chú 1.md").write_text("ghi đè nhầm", "utf-8")
    (cho / "tệp mới.txt").write_text("có sau", "utf-8")
    luc = time.monotonic()
    ds = k.post("/api/sao-luu/xem", json={"thu_muc": str(ngoai), "mat_khau": mk}).json()
    kq = k.post("/api/sao-luu/khoi-phuc", json={"ban": ds[0]["ten"], "bo_nao": nao, "thu_muc": str(ngoai), "mat_khau": mk}).json()
    xem("Khôi phục từ bản mã hoá, so từng tệp", tep() == truoc, f"{time.monotonic() - luc:.1f} giây, {kq}")


def mo() -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(DU), "--cong", CONG, "--khong-mo"], env={**os.environ, "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9", "ZERO_KHOI_DONG": str(THU)},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(300):
        try:
            k.get("/api/toi")
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("Zero không mở được")


zero = mo()
try:
    k.post("/api/lan-dau", json={"ten": "Thử", "mat_khau": secrets.token_hex(8), "ten_bo_nao": "Nhà"}).raise_for_status()
    with ThreadPoolExecutor(3) as nhom:
        for f in [nhom.submit(h) for h in (thu_code, thu_youtube, thu_nho)]:
            f.result()
    for _ in range(60):  # việc nền sau câu cuối: nhặt điều cần nhớ
        nen = so(DU / "he_thong.db", "SELECT viec, model, token_vao, tien FROM cp_nen")
        if nen:
            break
        time.sleep(1)
    time.sleep(1)
    c = k.get("/api/chi-phi?ngay=7").json()
    vet = sum(json.loads(v).get("tien", 0) for p in DU.glob("bo_nao/*/so.db") for (v,) in so(p, "SELECT vet FROM tin WHERE vai='zero'"))
    tien_nen = sum(x[3] or 0 for x in so(DU / "he_thong.db", "SELECT viec, model, token_vao, tien FROM cp_nen"))
    xem("Tổng chi phí khớp vết và sổ nền", abs(c["ca_may"] - vet - tien_nen) < 1e-3 and tien_nen > 0, f"trang {c['ca_may']}, vết {vet:.4f}, nền {tien_nen:.4f} ({nen})")
    xem("Gói Claude có số", bool(c["goi"]), str([(g["ten"], g["dung"]) for g in c["goi"]]))
    m = k.get("/api/may-nay").json()
    xem("Máy này có số đo", m["ram"]["dung"] > 0 and bool(m["dia"]), f"RAM {m['ram']['dung'] / 2**30:.1f} GB, CPU {m['cpu']}%, Zero dùng {m['zero']['ram'] / 2**20:.0f} MB")
    thu_sao_luu()
finally:
    zero.kill()
    zero.wait()
    time.sleep(1)
    kho_git.chay(["cmd", "/c", "rmdir", "/s", "/q", str(THU)], Path(__file__).parent, bo_loi=True)
print(f"Xong sau {time.monotonic() - dau:.0f} giây. " + ("HỎNG: " + ", ".join(hong) if hong else "Đạt hết."))
