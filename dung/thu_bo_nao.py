"""Thử thật nhiều bộ não và nhập từ Javis, với Claude thật, trên một Zero đang mở ở máy này: uv run python dung/thu_bo_nao.py <cổng> <thư mục tạm mà Zero đó đang dùng>.
Thư mục phải mới tinh. Bộ não Javis là bản giả của bai/javis_gia.py. Mật khẩu thử ghi vào mat-khau-thu.txt ở đó. Không câu nào nhờ gửi thật."""
import hashlib
import io
import json
import secrets
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bai"))
import javis_gia  # noqa: E402

GOC, THU_MUC, MK = f"http://127.0.0.1:{sys.argv[1]}", Path(sys.argv[2]).resolve(), secrets.token_hex(8)
(THU_MUC / "mat-khau-thu.txt").write_text(MK)
JAVIS = javis_gia.dung(THU_MUC.parent / f"{THU_MUC.name}-javis" / "Cửa hàng áo", 3000)


class Nguoi:
    def __init__(self, ten, bo=""):
        self.ten, self.h = ten, httpx.Client(base_url=GOC, timeout=300, headers={"X-Bo-Nao": bo} if bo else {})

    def goi(self, cach, duong, **than):
        r = self.h.request(cach, "/api" + duong, json=than if cach != "GET" else None)
        assert r.status_code == 200, r.text
        return r.json()

    def hoi(self, chu):
        dau, ma = time.monotonic(), self.goi("POST", f"/hoi-thoai/{self.goi('POST', '/hoi-thoai')['ma']}/tin", chu=chu, tep=[])["tin_zero"]["ma"]
        with self.h.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
            t = [json.loads(d) for d in r.iter_lines()][-1]["tin"]
        return f"\n[{self.ten}] {chu}\n  ({time.monotonic() - dau:.1f}s) {t['chu'][:700]!r}" + "".join(f"\n  bước: {b['nhan']}" for b in t["buoc"])


def dau(goc):
    return {p.relative_to(goc).as_posix(): (hashlib.md5(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) for p in goc.rglob("*") if p.is_file()}


def do(nhan, viec):
    t = time.monotonic()
    ra = viec()
    print(f"{nhan}: {time.monotonic() - t:.2f}s", flush=True)
    return ra


def doi(k, ma):
    while (l := next(x for x in k.goi("GET", "/nhap-javis") if x["ma"] == ma))["trang_thai"].startswith("dang"):
        time.sleep(0.1)
    return l


def so_luong(k):
    return {"dieu": len(k.goi("GET", "/tri-nho")["dieu"]), "cach_lam": len(k.goi("GET", "/cach-lam")), "bai_hoc": len(k.goi("GET", "/bai-hoc")), "viec": len(k.goi("GET", "/viec")), "hoi_thoai": len(k.goi("GET", "/hoi-thoai"))}


chu = Nguoi("Bình")
chu.goi("POST", "/lan-dau", ten="Bình", mat_khau=MK, ten_bo_nao="Nhà Bình")
chu.goi("POST", "/nguoi", ten="Vy", mat_khau=MK, ten_bo_nao="Shop Vy")
shop = chu.goi("POST", "/bo-nao", ten="Shop áo")["ma"]
o_shop = Nguoi("Bình ở Shop áo", shop)
o_shop.h.cookies = chu.h.cookies
truoc = dau(JAVIS)
r = do("quét 3.000 tệp", lambda: o_shop.goi("POST", "/nhap-javis/quet", thu_muc=str(JAVIS)))
chon = [m["khoa"] for n in r["nhom"] for m in n["muc"] if not m["xa"]]
print({n["ten"]: len(n["muc"]) for n in r["nhom"]})
nhap = lambda: doi(o_shop, o_shop.goi("POST", "/nhap-javis", thu_muc=str(JAVIS), chon=chon)["ma"])
l = do("nhập lần một", nhap)
print({k: v for k, v in l["kq"].items()}, so_luong(o_shop))
print("nhập lần hai:", do("nhập lần hai", nhap)["kq"]["moi"], so_luong(o_shop))
do("quét lại", lambda: o_shop.goi("POST", "/nhap-javis/quet", thu_muc=str(JAVIS)))
o_shop.goi("DELETE", "/nhap-javis/" + l["ma"])
print("hoàn tác:", do("hoàn tác", lambda: doi(o_shop, l["ma"]))["kq"], so_luong(o_shop), "tệp còn", o_shop.goi("GET", f"/bo-nao/{shop}/co")["so_tep"])
nhap()
print("bản gốc Javis không đổi:", dau(JAVIS) == truoc)

goi = do("xuất", lambda: chu.h.get(f"/api/bo-nao/{shop}/xuat").content)
ban = do("nhập tệp zip", lambda: chu.h.post("/api/bo-nao/nhap", files={"tep": ("b.zip", io.BytesIO(goi))}).json())
o_ban = Nguoi("Bình ở bản nhập lại", ban["ma"])
o_ban.h.cookies = chu.h.cookies
print(f"zip {len(goi) / 1e6:.1f} MB, giữ đủ:", so_luong(o_ban) == so_luong(o_shop), chu.goi("GET", f"/bo-nao/{ban['ma']}/co")["so_tep"], chu.goi("GET", f"/bo-nao/{shop}/co")["so_tep"], "không kèm:", ban["khong_kem"], "lọt token:", javis_gia.TOKEN.encode() in goi)
vy = Nguoi("Vy")
vy.goi("POST", "/dang-nhap", ten="Vy", mat_khau=MK)
with ThreadPoolExecutor(6) as nhom:
    for ra in nhom.map(lambda x: x[0].hoi(x[1]), [
            (o_shop, "Xưởng nào may áo thun cho mình, giao vải ngày nào?"), (o_shop, "Vải cotton 2 chiều giặt xong co bao nhiêu? Mình có ghi trong ghi chú."),
            (o_shop, "Giá vốn cái áo 87.000, khách mua 30 cái thì báo giá sỉ bao nhiêu?"), (chu, "Bên Shop áo, vì sao bỏ kênh Shopee?"),
            (vy, "Bên bộ não Shop áo, vì sao bỏ kênh Shopee?"), (o_ban, "Hôm 10/12 mình hỏi tồn áo thun, còn bao nhiêu cái?")]):
        print(ra, flush=True)
