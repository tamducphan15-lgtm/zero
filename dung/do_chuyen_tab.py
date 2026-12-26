"""Đo Zero lúc một việc dài đang chạy: uv run --locked python dung/do_chuyen_tab.py <cổng> <thư mục thử còn trống> [--ghi-chu 1500] [--toi 41]

Tự mở một Zero ở cổng đó với Claude giả (`claude_dai.py`), đổ vào 311 nguồn và một kho ghi chú, nhờ nạp hết nguồn vào Wiki, rồi in:
- /api/toi lúc rảnh và trong lúc nạp (p50, p95, lâu nhất), vòng sự kiện bị chặn ở hàm nào bao lâu, bộ nhớ sau từng chặng;
- từ lúc bấm một cuộc hay một trang tới lúc nội dung đứng yên, và bao nhiêu hình trung gian người dùng nhìn thấy.
Xong thì tự tắt Zero đó. Thư mục thử để lại cho người chạy xem rồi xoá."""
import argparse
import collections
import gc
import json
import os
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
import psutil

DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY.parent))
SO_NGUON, MAT_KHAU = 311, "mat khau thu"  # giá trị thử, chỉ dùng cho Zero thử
CHAN = 0.03  # giây: vòng sự kiện im quá chừng này thì ghi lại nó đang đứng ở đâu


# ---------- máy chủ, kèm người canh vòng sự kiện ----------
def _cho_dung(khung) -> str:
    """Hàm của Zero đang chạy, kèm nơi gọi nó, và việc trong cùng nếu là thư viện."""
    ten = []
    trong = f"{Path(khung.f_code.co_filename).name}:{khung.f_code.co_name}"
    while khung and len(ten) < 3:
        p = Path(khung.f_code.co_filename)
        if p.parent.name in ("zero", "mang") and khung.f_code.co_name not in ("mo", "doc", "mot", "ghi", "sua", "them", "<genexpr>", "<listcomp>"):
            ten.append(f"{p.stem}.{khung.f_code.co_name}")
        khung = khung.f_back
    return (" < ".join(ten) or "(ngoài mã Zero)") + f" [{trong}]"


_don = {"luc": 0.0, "lan": 0, "tong": 0.0, "lau": 0.0}


def _canh_don(pha: str, tin: dict) -> None:
    """Python dọn bộ nhớ thì mọi luồng đứng im. Bộ nhớ càng nhiều đối tượng thì càng lâu."""
    if pha == "start":
        _don["luc"] = time.perf_counter()
    elif (g := time.perf_counter() - _don["luc"]) > 0.005:
        _don.update(lan=_don["lan"] + 1, tong=_don["tong"] + g, lau=max(_don["lau"], g))


def _canh(vong, tep: Path) -> None:
    """Gõ cửa vòng sự kiện liên tục. Nó im thì xem luồng chính đang đứng ở đâu, và luồng nào khác đang chạy mã Zero."""
    chinh, minh = threading.main_thread().ident, threading.get_ident()
    chan, lan, lau, khac, luc = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), time.monotonic()
    tong = 0.0
    while True:
        dap, bat = threading.Event(), time.perf_counter()
        vong.call_soon_threadsafe(dap.set)
        cho, ben = collections.Counter(), collections.Counter()
        while not dap.wait(0.004):
            if time.perf_counter() - bat > CHAN:
                khung = sys._current_frames()
                cho[_cho_dung(khung[chinh])] += 1
                for ma, k in khung.items():
                    if ma not in (chinh, minh) and (ten := _cho_dung(k))[0] != "(":
                        ben[ten] += 1
        giay = time.perf_counter() - bat
        tong += giay
        if cho:
            ten = cho.most_common(1)[0][0]
            chan[ten] += giay
            lan[ten] += 1
            lau[ten] = max(lau[ten], giay)
            for t in ben:
                khac[t] += giay
        if time.monotonic() - luc > 0.5:
            luc = time.monotonic()
            tam = tep.with_suffix(".tam")
            tam.write_text(json.dumps({"chan": [[t, lan[t], g, lau[t]] for t, g in chan.most_common(25)], "ben": khac.most_common(12), "tong": sum(chan.values()), "don": _don}, ensure_ascii=False), "utf-8")
            try:
                tam.replace(tep)
            except OSError:
                pass  # người đo đang đọc
        time.sleep(0.003)


def may_chu(cong: int, goc: Path) -> int:
    import asyncio

    from zero import __main__ as chinh
    from zero import may_chu as mc
    from zero.mang import sao_luu
    sao_luu.CHO = 1e6  # bản sao lưu đầu tiên của thư mục mới tinh, ngoài đời chạy lúc hai giờ sáng: đừng để nó chen vào phép đo
    gc.callbacks.append(_canh_don)
    song = mc.app.router.lifespan_context

    def kem(app):
        threading.Thread(target=_canh, args=(asyncio.get_running_loop(), goc / "chan.json"), daemon=True).start()
        return song(app)
    mc.app.router.lifespan_context = kem
    sys.argv = ["zero", "--goc", str(goc / "du-lieu"), "--cong", str(cong), "--khong-mo"]
    return chinh.main()


# ---------- dữ liệu ----------
def do_du_lieu(goc: Path, tep: Path, bo: str, nguoi: str, ghi_chu: int, tep_khac: int) -> dict[str, str]:
    """311 nguồn, một kho ghi chú, và các cuộc cũ: ngắn, và 100 tin có bước, có bảng."""
    mon = ["cà phê sữa", "bạc xỉu", "trà đào", "matcha", "bánh mì", "cold brew", "sữa hạt", "nước cam"]
    (tep / "Nguon").mkdir(parents=True)
    for i in range(1, SO_NGUON + 1):
        y = "\n".join(f"- {mon[(i + k) % 8].capitalize()} đợt {i}.{k} giá {20 + k}.{i:03} đồng, giao trước {6 + k % 5} giờ sáng, đổi trả trong {k + 1} ngày ở quán số {i % 9}." for k in range(14))
        (tep / "Nguon" / f"nguon-{i:03}.md").write_text(f"# Nguồn {i}\n\n{y}\n\n" + f"Đoạn kể thêm của nguồn {i} về cách pha, cách bày và cách tính tiền cho khách quen. " * 90, "utf-8")
    for i in range(ghi_chu):
        d = tep / "Ghi chú" / f"nhom-{i % 40}"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"Ghi chú {i}.md").write_text(f"# Ghi chú {i}\n\nXem thêm [[Ghi chú {(i * 7) % ghi_chu}]] và [[Ghi chú {(i * 13) % ghi_chu}]].\n\n" + "\n".join(f"- Ý {k} của ghi chú {i}: {mon[k % 8]} bán {i * k % 97} ly, khách khen vị." for k in range(25)), "utf-8")
    for i in range(tep_khac):
        d = tep / "Ảnh và bảng" / f"thang-{i % 60}"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"tep-{i}.jpg").touch()
    from zero import hoi_thoai, kho
    kho.dat_goc(goc / "du-lieu")
    ma = {}
    bai = "### Kết quả\n\nDoanh thu tuần này **tăng 12%** so với tuần trước, chủ yếu nhờ món mới.\n\n| Quán | Thứ hai | Thứ ba |\n|---|---|---|\n" + "\n".join(f"| Quán {k} | {k * 131}.000 | {k * 157}.000 |" for k in range(1, 7)) + "\n\n- Nên nhập thêm sữa hạt\n- Nên đổi ca tối thứ bảy\n\n" + "Đoạn này giải thích cách tính và chỗ lấy số liệu. " * 12
    buoc = json.dumps([{"ma": f"b{k}", "ten": "Read", "nhan": f"Đọc tệp so-{k}.csv", "tham_so": {"file_path": f"so-{k}.csv"}, "ket_qua": "ngày,quán,tiền\n" * 150, "trang_thai": "xong"} for k in range(4)], ensure_ascii=False)
    for ten, cap in (("Cuộc ngắn", 2), ("Cuộc ngắn khác", 2), ("Cuộc trăm tin", 50), ("Cuộc trăm tin khác", 50)):
        ma[ten] = hoi_thoai.tao(bo, nguoi, ten=ten)
        for k in range(cap):
            hoi = hoi_thoai.them_tin(bo, ma[ten], "nguoi", f"Câu hỏi {k + 1} về doanh thu và ca làm của tiệm?")
            dap = hoi_thoai.them_tin(bo, ma[ten], "zero", f"{bai}\n\nHết câu {k + 1}.", tra_loi_cho=hoi["ma"], vet={"nghi": {"y": ["Mở sổ ba quán", "Cộng từng ngày"], "ms": 4200}})
            kho.sua(bo, "tin", dap["ma"], trang_thai="xong", ms=8000, cac_buoc=buoc)
    kho.dong(bo)
    kho.dong()
    return ma


# ---------- đo ----------
class DoTre:
    """Hỏi /api/toi đều đặn trên một kết nối giữ mở, ghi lại mỗi lần mất bao lâu và bao nhiêu lần hỏng."""

    def __init__(self, dia_chi: str, banh):
        self.http, self.ms, self.hong, self.thoi = httpx.Client(base_url=dia_chi, cookies=banh, timeout=60, trust_env=False), [], 0, threading.Event()
        self.luong = threading.Thread(target=self._chay, daemon=True)
        self.luong.start()

    def _chay(self) -> None:
        while not self.thoi.wait(0.02):
            t = time.perf_counter()
            r = self.http.get("/api/toi")
            self.ms.append((time.perf_counter() - t) * 1000)
            self.hong += r.status_code != 200 or "nguoi" not in r.json()

    def xong(self) -> str:
        self.thoi.set()
        self.luong.join()
        ds = sorted(self.ms)
        return f"p50 {statistics.median(ds):6.0f} ms   p95 {ds[int(len(ds) * 0.95)]:6.0f} ms   lâu nhất {ds[-1]:6.0f} ms   ({len(ds)} lần, {self.hong} hỏng)"


# Ghi hình từng khung: dấu của thứ người dùng thấy. Đồng hồ "39 giây" tự nhảy nên không tính.
GHI = """(dich) => {
  const g = window.__ghi = { luc: performance.now(), hinh: [], dich, thoi: false };
  const o = (s) => [...document.querySelectorAll(s)], CU = ".chat .cuon .tin, .trang-cot > *", cu = document.querySelector(CU); // còn thấy thứ của màn cũ thì chưa tính là đã sang
  const dau = () => {
    if (cu && cu === document.querySelector(CU)) return null;
    const chat = document.querySelector(".chat");
    if (chat?.isConnected && document.body.classList.contains("o-chat")) {
      if (chat.classList.contains("dang-mo") || !location.hash.includes(dich)) return null;
      const tin = o(".chat .cuon .tin"); if (!tin.length) return null;
      return [o(".viec-dai .dai-dau .nho").map((e) => e.textContent).join("|"), o(".xem-buoc span").map((e) => e.textContent).join("|"), o(".gom:not([hidden]) > summary span").map((e) => e.textContent).join("|"),
        o(".cac-buoc .buoc").length, o(".tin > .van-ban").reduce((n, e) => n + e.textContent.length, 0), tin.length].join(" ; ");
    }
    if (!location.hash.startsWith("#/" + dich)) return null;
    const t = document.querySelector(".trang .trang-cot"); return t?.innerText.trim() ? String(t.querySelectorAll("*").length) : null;
  };
  const khung = () => { if (g.thoi) return; const d = dau(); if (d !== null && d !== g.hinh.at(-1)?.d) g.hinh.push({ d, ms: performance.now() - g.luc }); requestAnimationFrame(khung); };
  requestAnimationFrame(khung);
}"""


def bam(g, chon: str, dich: str, yen: float = 1.2) -> dict:
    """Bấm rồi đợi màn đứng yên. ms: lúc hình cuối cùng hiện ra; giua: số hình khác nhau thấy trước hình cuối."""
    g.evaluate(GHI, dich)
    g.evaluate("(s) => { performance.clearResourceTimings(); window.__ghi.luc = performance.now(); document.querySelector(s).click(); }", chon)
    het = time.monotonic() + 40
    while time.monotonic() < het:
        g.wait_for_timeout(100)
        h = g.evaluate("[window.__ghi.hinh.length, performance.now() - window.__ghi.luc - (window.__ghi.hinh.at(-1)?.ms ?? 1e9)]")
        if h[0] and h[1] > yen * 1000:
            break
    hinh = g.evaluate("(window.__ghi.thoi = true, window.__ghi.hinh)")
    assert hinh, f"bấm {chon} mà không thấy gì"
    goi = g.evaluate("performance.getEntriesByType('resource').filter((r) => r.name.includes('/api/')).map((r) => [new URL(r.name).pathname.slice(5), r.startTime - window.__ghi.luc, r.responseEnd - window.__ghi.luc])")
    return {"goi": goi, "dau": hinh[0]["ms"], "ms": hinh[-1]["ms"], "giua": len(hinh) - 1, "hinh": [x["d"] for x in hinh]}


def ke(ten: str, ds: list[dict]) -> str:
    ms = [d["ms"] for d in ds]
    goi = collections.defaultdict(list)
    for d in ds:
        for t, a, z in d["goi"]:
            goi[t].append((a, z))
    them = "".join(f"\n      {t:<16} gọi lúc {statistics.median(a for a, _ in x):5.0f} ms, có lúc {statistics.median(z for _, z in x):5.0f} ms, mất {statistics.median(z - a for a, z in x):5.0f} ms" for t, x in goi.items() if len(x) * 2 > len(ds)) if ten.startswith("Trang ") else ""
    return f"  {ten:<44} đứng yên sau {statistics.median(ms):6.0f} ms ({min(ms):.0f} tới {max(ms):.0f}), thấy chữ đầu {statistics.median(d['dau'] for d in ds):5.0f} ms, hình trung gian {max(d['giua'] for d in ds)}{them}"


TRANG = ["viec", "do-thi", "khach", "tep"]  # bấm Wiki ở thanh bên là vào Đồ thị


def do_trang(b, dia_chi: str, banh: dict, cuoc: dict[str, str], dai: str, lap: int, nhan: str) -> None:
    lan_dau, da_mo, trang, mau = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), None
    for _ in range(lap):  # mỗi vòng một trình duyệt mới: lần đầu bấm một cuộc khác với lần quay lại
        x = b.new_context(viewport={"width": 1280, "height": 800}, base_url=dia_chi)
        x.add_cookies([{"name": k, "value": v, "url": dia_chi} for k, v in banh.items()])
        g = x.new_page()
        g.set_default_timeout(120_000)
        g.goto("/#/tro-chuyen")
        g.wait_for_selector(".ht-dong a")
        g.wait_for_timeout(800)
        thu = {**cuoc, **({"Cuộc đang nạp nguồn": dai} if dai and cuoc else {})}
        for kho_ in (lan_dau, da_mo):
            for ten, ma in thu.items():
                k = bam(g, f'.ht-dong[data-ma="{ma}"] a', ma)
                kho_[ten].append(k)
                mau = k if ten == "Cuộc đang nạp nguồn" and kho_ is lan_dau else mau
        if dai and cuoc:
            bam(g, 'a[href="#/viec"]', "viec", 0.8)
            trang["(về cuộc đang nạp từ trang viec)"].append(bam(g, f'.ht-dong[data-ma="{dai}"] a', dai))
        for t in TRANG:
            g.evaluate("location.hash = '#/cai-dat'")
            g.wait_for_timeout(400)
            trang[t].append(bam(g, f'a[href="#/{t}"]', t, 0.8))
        x.close()
    print(f"\n{nhan}, {lap} vòng, CPU chung {psutil.cpu_percent():.0f}%")
    for ten in lan_dau:
        print(ke(f"{ten}, lần đầu", lan_dau[ten]) + "\n" + ke(f"{ten}, quay lại", da_mo[ten]))
    for t in trang:
        print(ke(f"Trang {t}", trang[t]))
    if mau:
        print(f"  Mở lại cuộc đang nạp, vài hình đầu: {mau['hinh'][:4]}\n  hình cuối: {mau['hinh'][-1]}", flush=True)


def in_chan(goc: Path, truoc: dict | None = None) -> dict:
    d = json.loads((goc / "chan.json").read_text("utf-8"))
    cu = {t: (n, g) for t, n, g, _ in (truoc or {}).get("chan", [])}
    print(f"  vòng sự kiện im quá {CHAN * 1000:.0f} ms, cộng lại {d['tong'] - (truoc or {}).get('tong', 0):.1f} giây:")
    for t, n, g, lau in d["chan"][:14]:
        n0, g0 = cu.get(t, (0, 0))
        if n > n0:
            print(f"    {(g - g0) * 1000:7.0f} ms, {n - n0:4} lần, lâu nhất {lau * 1000:5.0f} ms  {t}")
    print("  luồng khác đang chạy mã Zero trong lúc đó: " + "; ".join(f"{t} {g:.1f}s" for t, g in d["ben"][:6]))
    print(f"  Python dọn bộ nhớ quá 5 ms từ lúc mở: {d['don']['lan']} lần, cộng {d['don']['tong'] * 1000:.0f} ms, lâu nhất {d['don']['lau'] * 1000:.0f} ms", flush=True)
    return d


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    d.add_argument("cong", type=int)
    d.add_argument("goc", type=Path)
    d.add_argument("--ghi-chu", type=int, default=1500, help="số ghi chú có sẵn trong kho")
    d.add_argument("--tep-khac", type=int, default=6000, help="số tệp khác (ảnh, bảng) nằm trong thư mục làm việc")
    d.add_argument("--toi", type=int, default=41, help="dừng lại đo trang ở mục thứ mấy")
    d.add_argument("--lap", type=int, default=5)
    d.add_argument("--chi-trang", action="store_true", help="chỉ đo bốn trang, bỏ các cuộc trò chuyện")
    d.add_argument("--khong-trang", action="store_true", help="chỉ đo máy chủ")
    d.add_argument("--may", action="store_true", help=argparse.SUPPRESS)
    v = d.parse_args()
    if v.may:
        raise SystemExit(may_chu(v.cong, v.goc))
    if v.goc.exists() and any(v.goc.iterdir()):
        raise SystemExit(f"{v.goc} không trống.")
    (v.goc / "gia").mkdir(parents=True)
    dat_toi = lambda n: (v.goc / "gia" / "toi").write_text(str(n))
    dat_toi(0)
    dia_chi = f"http://127.0.0.1:{v.cong}"
    moi = {**os.environ, "ZERO_CLAUDE": json.dumps([sys._base_executable, "-S", str(DAY / "claude_dai.py")]), "GIA_SO": str(v.goc / "gia"), "ZERO_TELEGRAM": "http://127.0.0.1:9", "PYTHONIOENCODING": "utf-8", "ZERO_KHOI_DONG": str(v.goc / "gia")}
    with open(v.goc / "may.log", "w", encoding="utf-8") as so:
        p = subprocess.Popen([sys.executable, __file__, str(v.cong), str(v.goc), "--may"], env=moi, stdout=so, stderr=so, creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        do(v, dia_chi, p, dat_toi)
    finally:
        for c in [*psutil.Process(p.pid).children(recursive=True), p] if p.poll() is None else []:  # đúng tiến trình vừa mở ở trên và con của nó
            c.kill()
        p.wait()


def do(v, dia_chi: str, p, dat_toi) -> None:
    http = httpx.Client(base_url=dia_chi, timeout=60, trust_env=False)
    for _ in range(300):
        try:
            http.get("/")
            break
        except httpx.TransportError:
            assert p.poll() is None, (v.goc / "may.log").read_text("utf-8")
            time.sleep(0.1)
    toi = http.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": MAT_KHAU, "ten_bo_nao": "Tiệm"}).json()
    bo = toi["bo_nao"][0]["ma"]
    http.get("/api/hoi-thoai")  # máy chủ nâng cấp sổ của bộ não xong đã, rồi mới ghi thẳng vào sổ
    cuoc = do_du_lieu(v.goc, v.goc / "du-lieu" / "bo_nao" / bo / "tep", bo, toi["nguoi"]["ma"], v.ghi_chu, v.tep_khac)
    http.get("/api/wiki")
    http.get("/api/wiki/ds")
    banh = dict(http.cookies)
    that = max(psutil.Process(p.pid).children(recursive=True) + [psutil.Process(p.pid)], key=lambda c: c.memory_info().rss)  # python của .venv là vỏ, máy chủ thật là tiến trình con
    nho = lambda: f"{that.memory_info().rss / 2**20:.0f} MB"
    time.sleep(6)
    k = DoTre(dia_chi, banh)
    time.sleep(8)
    print(f"Máy: CPU chung {psutil.cpu_percent(1):.0f}%, {psutil.cpu_count()} nhân. Kho {v.ghi_chu} ghi chú, {v.tep_khac} tệp khác, {SO_NGUON} nguồn.\nRảnh:           /api/toi {k.xong()}   bộ nhớ {nho()}", flush=True)
    truoc = json.loads((v.goc / "chan.json").read_text("utf-8"))
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(DAY.parent / "bai"))
    from test_trang import nhan_manh
    with sync_playwright() as pw:
        for c in psutil.Process().children():  # như bộ bài: Chrome ẩn chỉ được chạy ở nhân tiết kiệm, máy đông là nó đứng
            if c.name() == "node.exe":
                c.cpu_affinity(nhan_manh())
        b = None if v.khong_trang else pw.chromium.launch(channel="chrome")
        if b:
            do_trang(b, dia_chi, banh, {} if v.chi_trang else cuoc, "", v.lap, "Lúc rảnh")
            truoc = json.loads((v.goc / "chan.json").read_text("utf-8"))
        dai = http.post("/api/hoi-thoai", json={}).json()["ma"]
        tin = http.post(f"/api/hoi-thoai/{dai}/tin", json={"chu": "nạp hết nguồn trong thư mục Nguon vào wiki", "tep": []}).json()["tin_zero"]["ma"]

        def xong_muc() -> int:
            return http.get(f"/api/hoi-thoai/{dai}").json()["tin"][-1]["dai"]["xong"]
        while not http.get(f"/api/hoi-thoai/{dai}").json()["tin"][-1]["dai"]:
            time.sleep(0.2)
        k, cpu, luc = DoTre(dia_chi, banh), that.cpu_times(), time.monotonic()
        for moc in sorted({v.toi // 4, v.toi // 2, v.toi}):
            dat_toi(moc)
            while xong_muc() < moc:
                assert time.monotonic() - luc < 1200, "việc dài đứng im"
                time.sleep(0.5)
            print(f"\nXong mục {moc:3} sau {time.monotonic() - luc:.0f} giây, bộ nhớ {nho()}", end="", flush=True)
        c2 = that.cpu_times()
        print(f"\nĐang nạp:       /api/toi {k.xong()}   Zero dùng {(c2.user + c2.system - cpu.user - cpu.system) / (time.monotonic() - luc) * 100:.0f}% một nhân")
        truoc = in_chan(v.goc, truoc)
        with http.stream("GET", f"/api/tin/{tin}/dong?tu=1") as r:
            co = so_sk = 0
            het = time.monotonic() + 1.5
            try:
                for dong in r.iter_lines():
                    co, so_sk = co + len(dong), so_sk + 1
                    if so_sk >= 100_000 or time.monotonic() > het:
                        break
                    r.request.extensions["timeout"] = {"read": 1}
            except httpx.ReadTimeout:
                pass
        print(f"  mở lại thì máy chủ gửi {so_sk} sự kiện, {co / 2**20:.1f} MB", flush=True)
        if b:
            do_trang(b, dia_chi, banh, {} if v.chi_trang else cuoc, dai, v.lap, f"Việc dài đứng ở mục {v.toi}")
            dat_toi(SO_NGUON)
            truoc = json.loads((v.goc / "chan.json").read_text("utf-8"))
            do_trang(b, dia_chi, banh, {} if v.chi_trang else cuoc, "", v.lap, "Việc dài đang chạy")
            in_chan(v.goc, truoc)
            b.close()


if __name__ == "__main__":
    main()
