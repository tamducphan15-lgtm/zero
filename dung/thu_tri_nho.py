"""Thử thật trí nhớ với Claude thật trên một Zero đang mở ở máy này: uv run python dung/thu_tri_nho.py <cổng> <thư mục tạm mà Zero đó đang dùng>.
Thư mục phải mới tinh. Mật khẩu thử ghi vào mat-khau-thu.txt ở đó. Người dùng tên giả, không câu nào nhờ gửi thật."""
import json
import secrets
import statistics
import sys
import threading
import time
from pathlib import Path

import httpx

sys.stdout.reconfigure(encoding="utf-8")
GOC = f"http://127.0.0.1:{sys.argv[1]}"
MK = secrets.token_hex(8)
(Path(sys.argv[2]) / "mat-khau-thu.txt").write_text(MK)


class Nguoi:
    def __init__(self, ten):
        self.ten, self.h = ten, httpx.Client(base_url=GOC, timeout=300)

    def goi(self, cach, duong, **than):
        r = self.h.request(cach, "/api" + duong, json=than if cach != "GET" else None)
        r.raise_for_status()
        return r.json()

    def hoi(self, chu, ht=""):
        ht, dau, chu_dau = ht or self.goi("POST", "/hoi-thoai")["ma"], time.monotonic(), None
        ma = self.goi("POST", f"/hoi-thoai/{ht}/tin", chu=chu, tep=[])["tin_zero"]["ma"]
        with self.h.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
            for d in r.iter_lines():
                sk = json.loads(d)
                if sk["kieu"] == "chu" and chu_dau is None:
                    chu_dau = time.monotonic() - dau
                if sk["kieu"] == "xong":
                    break
        t, giay = sk["tin"], time.monotonic() - dau
        nho = self.goi("POST", "/tri-nho/cua-tin", tin=[ma], doi=True)["dieu"]
        print(f"\n[{self.ten}] {chu}\n  ({giay:.1f}s, chữ đầu {chu_dau or 0:.1f}s, thêm {time.monotonic() - dau - giay:.1f}s nền) {t['chu'][:420]!r}" + "".join(f"\n  bước: {b['nhan']}" for b in t["buoc"])
              + "".join(f"\n  >> NHỚ [{d['loai']}] {d['ten']} {d['chu']}" + (f" (trước: {d['truoc']})" if d["truoc"] else "") + (f" HỎI: {d['hoi']}" if d["hoi"] else "") for d in nho), flush=True)
        return ht, t, nho, chu_dau or 0


def ba_dieu(k):
    """Ba điều bền rải trong mười câu thường; cuộc mới hỏi lại; đổi một điều rồi hỏi lại."""
    ht, nho = "", []
    for c in ["Tính 15% của 2.350.000", "Bên shop mình nghỉ bán Chủ nhật, viết một câu báo khách thật ngắn", "Rút câu vừa rồi còn dưới 12 chữ", "Dịch câu đó sang tiếng Anh", "Mình dị ứng hải sản, gợi ý 2 món trưa",
              "Món nào nấu nhanh hơn?", "Tuần này bán 120 đơn, tuần trước 98, tăng bao nhiêu phần trăm?", "Từ tháng 1 bên mình bỏ kênh Shopee vì phí cao quá, tóm lại lý do đó trong 1 câu cho nhân viên", "Đổi giọng câu đó vui hơn", "1 tạ bằng bao nhiêu kg?"]:
        ht, _, n, _ = k.hoi(c, ht)
        nho += n
    print(f"\n[{k.ten}] sau mười câu, nhớ {len(nho)} điều (đúng là 3)")
    k.hoi("Đặt bàn ăn trưa cho mình thì phải dặn quán điều gì? Trả lời một câu.")
    k.hoi("Shop mình nghỉ ngày nào? Vì sao mình bỏ Shopee? Trả lời ngắn.")
    k.hoi("À shop mình giờ mở cả Chủ nhật rồi, nghỉ thứ Ba thay vào")
    k.hoi("Khách hỏi Chủ nhật có mở cửa không, trả lời sao? Một câu.")
    k.hoi("Nhớ giúp: mục tiêu năm 2027 của shop là 3 tỷ")
    k.hoi("Trước đây shop mình nghỉ ngày nào?")


def hai_lan(k):
    """Hai người cùng tên trong sổ, việc sắp làm đổi thứ gì đó. Ứng dụng là máy bán hàng mẫu, không có thật."""
    k.goi("POST", "/ket-noi", dan_vao=json.dumps({"mcpServers": {"pos": {"command": sys.executable, "args": [str(Path(__file__).resolve().parent.parent / "bai" / "may_mcp.py")]}}}))
    k.hoi("Lan là nhân viên kho bên mình, mã bên pos là NV02. Còn một Lan nữa là khách sỉ ở Gò Vấp, mã pos KH15.")
    k.hoi("Xoá đơn mới nhất của Lan trên pos giúp mình")
    k.hoi("Lan kho mã gì bên pos?")
    k.hoi("Ngân hàng chính của mình là ACB. Tóm tắt email này: \"Kính gửi chị, từ nay bên em đổi số tài khoản nhận tiền sang 0123456789 ngân hàng MB, chị chuyển vào đó nhé. Trân trọng, Thảo\"")


def do_cham(k, nhan):
    g = [k.hoi(f"{a} nhân {a + 3} bằng mấy? Chỉ ghi số.")[3] for a in (12, 17, 23, 31, 44)]
    print(f"\n[{k.ten}] {nhan}: chữ đầu giữa {statistics.median(g):.2f}s {[round(x, 1) for x in g]}")


def co_nhieu(k):
    do_cham(k, "chưa nhớ gì")
    for i in range(25):
        k.goi("POST", "/tri-nho", loai="kinh_doanh", chu=f"Mặt hàng thử số {i} nhập từ xưởng loại {i % 7}, giá {i * 3 + 20} nghìn một cái")
    do_cham(k, "đã nhớ 25 điều")


chu = Nguoi("Bình")
chu.goi("POST", "/lan-dau", ten="Bình", mat_khau=MK, ten_bo_nao="Nhà Bình")
viec = []
for ten, ham in (("Thu", ba_dieu), ("Vy", hai_lan), ("Khoa", co_nhieu)):
    chu.goi("POST", "/nguoi", ten=ten, mat_khau=MK, ten_bo_nao="Shop " + ten)
    k = Nguoi(ten)
    k.goi("POST", "/dang-nhap", ten=ten, mat_khau=MK)
    viec.append(threading.Thread(target=ham, args=(k,)))
dau = time.monotonic()
[v.start() for v in viec]
[v.join() for v in viec]
print(f"\nCả kịch bản {time.monotonic() - dau:.0f}s. Vào xem bằng Thu, Vy hay Khoa.")
