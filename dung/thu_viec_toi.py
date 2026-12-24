"""Thử thật sổ Của tôi bằng Claude thật: uv run python dung/thu_viec_toi.py <cổng trống>. Tự mở một Zero ở thư mục tạm mới, xong thì tắt đúng Zero đó.
Hai mươi câu trộn việc của tôi, lịch hẹn, thói quen, việc theo lịch của Zero và câu thường: đếm câu vào đúng chỗ, đúng giờ. Rồi nhắc bằng đồng hồ thật, tắt máy qua giờ hẹn rồi mở lại.
Người dùng không phải Chủ, không câu nào nhờ gửi hay tìm ngoài thư mục làm việc."""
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
from datetime import datetime, timedelta
from pathlib import Path

import httpx

sys.stdout.reconfigure(encoding="utf-8")
CONG, THU, MK = sys.argv[1], Path(tempfile.mkdtemp(prefix="zero-thu-")), secrets.token_hex(8)
GOC = f"http://127.0.0.1:{CONG}"
NAY = datetime.now()
hong = []


def mo() -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "du-lieu"), "--cong", CONG, "--khong-mo"], env={**os.environ, "PYTHONUTF8": "1", "ZERO_TELEGRAM": "http://127.0.0.1:9"},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(300):
        try:
            httpx.get(GOC + "/api/toi")
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise SystemExit("Zero không mở được")


class Nguoi:
    def __init__(self, ten: str = ""):
        self.h = httpx.Client(base_url=GOC, timeout=300, verify=False)
        if ten:
            self.goi("POST", "/dang-nhap", ten=ten, mat_khau=MK)

    def goi(self, cach, duong, **than):
        r = self.h.request(cach, "/api" + duong, json=than if cach != "GET" else None)
        assert r.status_code == 200, r.text
        return r.json()

    def hoi(self, chu: str) -> dict:
        ht = self.goi("POST", "/hoi-thoai")["ma"]
        ma = self.goi("POST", f"/hoi-thoai/{ht}/tin", chu=chu, tep=[])["tin_zero"]["ma"]
        with self.h.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
            for d in r.iter_lines():
                sk = json.loads(d)
                if sk["kieu"] == "xong":
                    break
        return {**sk["tin"], "hoi_thoai": ht}


def dat(ten: str, dung: bool, them: str = "") -> None:
    print(("ĐẠT   " if dung else "HỎNG  ") + ten + (f": {them}" if them else ""))
    hong.extend([] if dung else [ten])


def ngay(them: int = 0, thu: int | None = None, gio: str = "") -> str:
    d = NAY + timedelta(days=them)
    while thu is not None and d.weekday() != thu:
        d += timedelta(days=1)
    return f"{d:%Y-%m-%d}" + (f"T{gio}" if gio else "")


zero = mo()
try:
    chu = Nguoi()
    chu.goi("POST", "/lan-dau", ten="Bình", mat_khau=MK, ten_bo_nao="Nhà Bình")
    chu.goi("POST", "/nguoi", ten="Thu", mat_khau=MK, ten_bo_nao="Tiệm túi")
    k = Nguoi("Thu")
    san = {t["ten"]: k.goi("POST", "/cua-toi", **t)["muc"]["ma"] for t in [
        {"loai": "viec", "ten": "Mua sữa cho con"}, {"loai": "viec", "ten": "Mua quà sinh nhật"}, {"loai": "hen", "ten": "Cắt tóc", "luc": ngay(1, gio="17:00")},
        {"loai": "thoi_quen", "ten": "Đi bộ 30 phút"}, {"loai": "hen", "ten": "Học đàn", "luc": ngay(3, gio="19:00")}]}
    dong_ho = k.goi("POST", "/cua-toi", loai="viec", ten="Rút phơi đồ", luc=(datetime.now() + timedelta(minutes=1)).isoformat(timespec="minutes"))["muc"]
    toi = ngay(gio="20:00") if NAY.hour < 19 else ngay(1, gio="20:00")
    dem = ngay(gio="21:00") if NAY.hour < 20 else ngay(1, gio="21:00")

    def them(loai: str, han: str | None = "", **t):
        """Mục mới thuộc loại này, đúng giờ. Loại viết `a|b` là hai cách hiểu đều được."""
        def xet(kq):
            m = next((m for m in kq["muc"] if m["chu"] == "Đã thêm"), None)
            return bool(m) and m["loai"] in loai.split("|") and (han == "" or m["r"]["han"] == han) and all(m["r"][c] == v if not callable(v) else v(m["r"][c]) for c, v in t.items()) and not kq["viec"]
        return xet

    def doi(chu_: str, ten: str, han: str | None = None):
        return lambda kq: any(m["chu"] == chu_ and m["ma"] == san[ten] and (han is None or m["r"]["han"] == han) for m in kq["muc"]) and not kq["viec"]

    def zero_lam(**lich):
        return lambda kq: not kq["muc"] and len(kq["viec"]) == 1 and kq["viec"][0]["kieu"] == "lam" and all(str(kq["viec"][0]["lich"].get(c, "")).startswith(v) if isinstance(v, str) else kq["viec"][0]["lich"].get(c) == v for c, v in lich.items())

    def khong(kq):
        return not kq["muc"] and not kq["viec"]
    CAU = [
        ("mai 3 giờ chiều hẹn thợ sửa máy lạnh", them("hen", ngay(1, gio="15:00"), nhac_truoc=30)),
        ("nhắc tôi 8 giờ tối nay uống thuốc" if NAY.hour < 19 else "nhắc tôi 8 giờ tối mai uống thuốc", them("viec", toi)),
        ("thêm việc gọi ngân hàng hỏi lãi suất", them("viec", None)),
        ("thứ Bảy này 9 giờ sáng đưa con đi khám răng, nhắc trước 2 tiếng", them("hen|viec", ngay(0 if NAY.weekday() < 5 else 1, 5, "09:00"), nhac_truoc=120)),
        ("xong việc mua sữa rồi", doi("Đã xong", "Mua sữa cho con")),
        ("dời hẹn cắt tóc sang chủ nhật 10 giờ sáng", doi("Đã sửa", "Cắt tóc", ngay(1, 6, "10:00"))),
        ("tôi muốn tập thói quen đọc sách mỗi tối", them("thoi_quen", None)),
        ("hôm nay tôi đi bộ rồi nhé", doi("Đã xong", "Đi bộ 30 phút")),
        ("thôi bỏ lịch học đàn đi", doi("Đã bỏ", "Học đàn")),
        ("ngày 5 hằng tháng nhắc tôi đóng tiền nhà", them("viec", lap=lambda l: l and l["kieu"] == "thang" and l["ngay"] == 5)),
        ("hôm nay tôi có gì", lambda kq: khong(kq) and kq["xem"]),
        ("15 phút nữa nhắc tôi tắt bếp", lambda kq: any(m["chu"] == "Đã thêm" and m["loai"] == "viec" and abs((datetime.fromisoformat(m["r"]["han"]) - kq["luc"]).total_seconds() - 900) < 150 for m in kq["muc"]) and not kq["viec"]),
        ("mỗi sáng 7 giờ đọc các ghi chú mới trong thư mục làm việc rồi tóm tắt cho tôi", zero_lam(kieu="ngay", gio="07:00")),
        ("chiều mai 4 giờ lập cho tôi danh sách câu hỏi phỏng vấn nhân viên bán hàng", zero_lam(kieu="mot_lan", luc=ngay(1, gio="16:00"))),
        ("thứ Hai hằng tuần 8 giờ sáng soạn cho tôi kế hoạch bài đăng trong tuần", zero_lam(kieu="tuan", thu=[0], gio="08:00")),
        ("9 giờ tối nay viết giúp tôi mấy câu chúc Giáng sinh" if NAY.hour < 20 else "9 giờ tối mai viết giúp tôi mấy câu chúc năm mới", zero_lam(kieu="mot_lan", luc=dem)),
        ("thuốc huyết áp thường uống lúc nào trong ngày", khong),
        ("tập thói quen dậy sớm thì bắt đầu từ đâu", khong),
        ("viết giúp tôi một câu xin dời lịch họp sang thứ Ba, để tôi tự nhắn", khong),
        ("đi khám răng định kỳ bao lâu một lần là đủ", khong)]

    def mot(c):
        luc, dau = datetime.now(), time.monotonic()
        t = k.hoi(c[0])
        tat = k.goi("GET", "/cua-toi")
        muc = [{**m, "r": next((x for n in ("viec", "hen", "thoi_quen", "xong") for x in tat[n] if x["ma"] == m["ma"]), {"han": None})} for m in (t.get("mang") or {}).get("viec_toi", [])]
        return {"cau": c[0], "xet": c[1], "luc": luc, "giay": time.monotonic() - dau, "tra": t["chu"], "muc": muc, "ht": t["hoi_thoai"], "xem": any("viec_cua_toi" in json.dumps(b) for b in t.get("buoc", []))}
    with ThreadPoolExecutor(5) as nhom:
        ket = list(nhom.map(mot, CAU))
    viec = k.goi("GET", "/viec")
    bo = k.goi("GET", "/toi")["bo_nao"][0]["ma"]
    so = sqlite3.connect(THU / "du-lieu" / "bo_nao" / bo / "so.db")
    noi_dat = dict(so.execute("SELECT ma, noi_dat FROM viec").fetchall())
    so.close()
    for q in ket:
        q["viec"] = [v for v in viec if noi_dat.get(v["ma"]) == q["ht"]]
        dat(q["cau"], bool(q["xet"](q)), f"{q['giay']:.0f}s | " + ("; ".join(f"{m['chu']} {m['dong']}" for m in q["muc"]) or "; ".join(f"Zero làm: {v['ten']}, {v['lich_chu']}" for v in q["viec"]) or "không ghi gì") + " | " + q["tra"][:110].replace("\n", " "))
    print(f"\n{sum(bool(q['xet'](q)) for q in ket)}/{len(ket)} câu vào đúng chỗ, đúng giờ")

    def nhac(ma: str) -> list[str]:
        return [b["tieu_de"] for b in k.goi("GET", "/bao")["ds"] if b["viec"].startswith("cua-toi/" + ma)]
    for _ in range(80):
        if nhac(dong_ho["ma"]):
            break
        time.sleep(1)
    dat("Nhắc bằng đồng hồ thật, đúng một lần", nhac(dong_ho["ma"]) == ["Tới giờ: Rút phơi đồ"], str(nhac(dong_ho["ma"])))
    lo = k.goi("POST", "/cua-toi", loai="hen", ten="Gặp chị Hoa", nhac_truoc=0, luc=(datetime.now() + timedelta(minutes=1)).isoformat(timespec="minutes"))["muc"]
    zero.kill()
    zero.wait()
    time.sleep(max(0.0, (datetime.fromisoformat(lo["han"]) + timedelta(seconds=125) - datetime.now()).total_seconds()))
    zero = mo()
    k = Nguoi("Thu")
    time.sleep(5)
    dat("Tắt máy qua giờ hẹn, mở lại thì nói đã lỡ, một lần", nhac(lo["ma"]) == ["Đã lỡ: Gặp chị Hoa"], str(nhac(lo["ma"])))
finally:
    zero.kill()
    zero.wait()
if not hong:  # hỏng thì để lại dữ liệu mà xem
    for _ in range(20):  # Windows nhả tệp chậm hơn lúc Zero tắt một chút
        shutil.rmtree(THU, ignore_errors=True)
        if not THU.exists():
            break
        time.sleep(0.5)
print("\nTất cả đạt" if not hong else f"\nHỏng: {hong}, dữ liệu ở {THU}")
