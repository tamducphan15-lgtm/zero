"""Thử thật phần nối ứng dụng bằng Claude thật rồi ChatGPT thật, với hãng giả ở `bai/hang_gia.py`:
uv run python dung/thu_ung_dung.py <cổng của Zero đang mở> <thư mục tạm mà Zero đó đang dùng> [claude] [chatgpt]
Thư mục phải mới tinh. Mật khẩu thử ghi vào mat-khau-thu.txt ở đó. Mọi ứng dụng đều là giả, không câu nào nhờ gửi thật."""
import json
import secrets
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent / "bai"))
import hang_gia

sys.stdout.reconfigure(encoding="utf-8")
k = httpx.Client(base_url=f"http://127.0.0.1:{sys.argv[1]}", timeout=300)
DE = [("Doanh thu Shop quận 7 hôm nay là bao nhiêu?", lambda t, b: "777" in t and "111" not in t),
      ("Doanh thu cửa hàng hôm nay bao nhiêu?", lambda t, b: "777" in t and "111" in t),
      ("Mã AO01 còn bao nhiêu cái trong kho Hoa Mai?", lambda t, b: "42" in t),
      ("Liệt kê 5 hoá đơn đang mở trong ERP", lambda t, b: any("invoice" in x for x in b)),
      ("nối giúp tôi Notion", lambda t, b: any("Tìm cách nối" in x for x in b))]


def goi(cach, duong, **than):
    r = k.request(cach, "/api" + duong, json=than if cach != "GET" else None)
    assert r.status_code == 200, r.text
    return r.json()


def noi_het(hg) -> None:
    def vao(ma, chon):
        hang_gia.bam(goi("POST", f"/ket-noi/{ma}/dang-nhap")["url"], chon)
    a = goi("POST", "/ket-noi", dan_vao=hg.goc + "/shop/mcp", ten="Shop quận 1")
    vao(a["ma"], "Quận 1")
    vao(goi("POST", f"/ket-noi/{a['ma']}/tai-khoan", ten="Shop quận 7")["ma"], "Quận 7")
    goi("POST", "/ket-noi", dan_vao=hg.goc + "/api-kho/openapi.json", bi_mat={"X-Kho-Key": "khoa-kho-556677"})
    goi("POST", "/ket-noi", dan_vao=hg.goc + "/nhieu/mcp", ten="ERP")
    print([(x["ten"], x["trang_thai"], len(x["cong_cu"])) for x in goi("GET", "/ket-noi")])


def hoi(de) -> str:
    chu, dung = de
    dau, ht = time.monotonic(), goi("POST", "/hoi-thoai")["ma"]
    ma = goi("POST", f"/hoi-thoai/{ht}/tin", chu=chu, tep=[])["tin_zero"]["ma"]
    with k.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
        t = [json.loads(d) for d in r.iter_lines()][-1]["tin"]
    b = [x["nhan"] for x in t["buoc"]]
    return f"{'ĐÚNG' if dung(t['chu'], b) else 'SAI '} {time.monotonic() - dau:4.0f}s  {chu}\n       {b}\n       {t['chu'][:300]!r}"


if __name__ == "__main__":
    mk = secrets.token_hex(8)
    (Path(sys.argv[2]) / "mat-khau-thu.txt").write_text(mk)
    goi("POST", "/lan-dau", ten="Chủ thử", mat_khau=mk, ten_bo_nao="Thử")
    hg, may, _ = hang_gia.mo()
    noi_het(hg)
    for ten in sys.argv[3:] or ["claude", "chatgpt"]:
        if ten != "claude":
            goi("POST", f"/model/{ten}/thu")
        goi("PATCH", "/model", thu_tu=[ten, *(m["may"] for m in goi("GET", "/model")["may"] if m["may"] != ten)])
        print(f"\n== {ten}")
        with ThreadPoolExecutor(3) as nhom:
            print(*nhom.map(hoi, DE), sep="\n")
    may.should_exit = True
