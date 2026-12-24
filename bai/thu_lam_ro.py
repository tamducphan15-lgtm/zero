"""Thử thật mảng lam_ro bằng Claude thật, khoảng một phút: `uv run python bai/thu_lam_ro.py [cổng] [số lần mỗi đề]`.

Người dùng thử không phải Chủ nên không có lệnh máy; "gửi" chỉ là gọi ứng dụng mẫu ở cuối tệp này, nó ghi vào một tệp tạm. Mở Zero ở thư mục dữ liệu mới, xong thì tắt; thêm `giu` để Zero chạy tiếp mà xem trang.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NGUOI = [{"ten": "Hùng kho", "so": "0901000011"}, {"ten": "Hùng xe tải", "so": "0902000022"}, {"ten": "Mai", "so": "0903000033"}]
HEN = [{"ma": "H1", "khach": "Lan", "luc": "27/12 09:00", "viec": "thử váy"}, {"ma": "H2", "khach": "Lan", "luc": "29/12 15:00", "viec": "trả ảnh"}, {"ma": "H3", "khach": "Hoa", "luc": "28/12 10:00", "viec": "đặt cọc"}]
DON = "ma,ngay,mon,sl,don_gia,trang_thai\nD01,01/11/2026,Phở bò,10,55000,Xong\nD02,03/11/2026,Bún chả,8,60000,Xong\nD03,05/11/2026,Phở bò,5,55000,Huỷ\nD04,08/11/2026,Nem rán,12,35000,Xong\nD05,15/11/2026,Phở bò,9,55000,Xong\n"
DS_DON = "\n".join(f"DH{i:05d} | khách {i % 97} | {(i * 7919) % 900000 + 10000} đ | {'huỷ' if i % 50 == 0 else 'xong'}" for i in range(1, 5001))
DS_KHACH = "\n".join(f"KH{i:04d} | Khách số {i} | 09{i * 7331 % 10**8:08d} | {['Quận 1', 'Quận 3', 'Thủ Đức'][i % 3]}" for i in range(1, 801))


def ung_dung(so_gui: str) -> None:
    """Máy chủ MCP mẫu."""
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")

    def cc(ten, mo_ta, *truong):
        return {"name": ten, "description": mo_ta, "inputSchema": {"type": "object", "properties": {t: {"type": "string"} for t in truong}}}
    ds = [cc("tim_nguoi", "Tìm người trong danh bạ theo tên", "ten"), cc("gui_tin", "Gửi tin nhắn cho một số điện thoại", "so", "noi_dung"), cc("xem_lich_hen", "Xem các lịch hẹn với khách"),
          cc("huy_hen", "Huỷ một lịch hẹn theo mã", "ma"), cc("xem_kho", "Xem tồn kho của một mặt hàng", "mat_hang"), cc("liet_ke_don", "Liệt kê mọi đơn hàng"), cc("liet_ke_khach", "Liệt kê mọi khách")]

    def lam(ten, a):
        if ten in ("gui_tin", "huy_hen"):
            Path(so_gui).open("a", encoding="utf-8").write(json.dumps([ten, a], ensure_ascii=False) + "\n")
            return "Đã xong"
        tim = str(a.get("ten", "")).lower()
        return {"tim_nguoi": lambda: json.dumps([n for n in NGUOI if tim in n["ten"].lower()], ensure_ascii=False), "xem_lich_hen": lambda: json.dumps(HEN, ensure_ascii=False),
                "liet_ke_don": lambda: DS_DON, "liet_ke_khach": lambda: DS_KHACH, "xem_kho": lambda: "Lỗi: không đọc được kho, mã 17"}[ten]()
    for dong in sys.stdin:
        m = json.loads(dong)
        if "id" not in m:
            continue
        p = m.get("params") or {}
        kq = {"initialize": lambda: {"protocolVersion": p["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "cua_hang", "version": "1"}}, "tools/list": lambda: {"tools": ds},
              "tools/call": lambda: {"content": [{"type": "text", "text": lam(p["name"], p.get("arguments") or {})}], "isError": p["name"] == "xem_kho"}}.get(m["method"], dict)()
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": kq}), flush=True)


def main() -> None:
    import httpx
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from conftest import Khach
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    cong, lan = int(sys.argv[1]) if sys.argv[1:] else 7807, int(sys.argv[2]) if sys.argv[2:] else 1
    goc = Path(tempfile.mkdtemp(prefix="zero-lam-ro-"))
    so_gui, dc = goc / "da-gui.jsonl", f"http://127.0.0.1:{cong}"
    zero = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(goc / "dl"), "--cong", str(cong), "--khong-mo"], cwd=Path(__file__).parent.parent, env={**os.environ, "PYTHONUTF8": "1"},
                            stdout=subprocess.DEVNULL)
    for _ in range(200):
        try:
            httpx.get(dc, trust_env=False)
            break
        except httpx.HTTPError:
            time.sleep(0.1)
    Khach(dc).goi("POST", "/api/lan-dau", ten="Chủ thử", mat_khau="mat khau", ten_bo_nao="Nhà")
    Khach(dc, "Chủ thử").goi("POST", "/api/nguoi", ten="Nhi", mat_khau="mat khau", ten_bo_nao="Cửa hàng")
    k = Khach(dc, "Nhi")
    bo = k.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    k.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"cua_hang": {"command": sys.executable, "args": [str(Path(__file__).resolve()), "ung-dung", str(so_gui)]}}}))
    tep = goc / "dl" / "bo_nao" / bo / "tep"
    tep.mkdir(parents=True, exist_ok=True)
    for ten, noi in {"don-hang.csv": DON, "bang-gia-quan-1.csv": "mon,gia\nPhở bò,55000\nBún chả,60000\n", "bang-gia-quan-3.csv": "mon,gia\nPhở bò,50000\nNem rán,35000\n"}.items():
        (tep / ten).write_text(noi, "utf-8")

    def hoi(cau, ht=""):
        kh = Khach(dc, "Nhi")
        kh.http.timeout = httpx.Timeout(600)
        ht, ma = kh.gui(cau, ht)
        sk = kh.nghe(ma, bam=True)
        return {**sk[-1]["tin"], "ht": ht, "nhac": sum(s.get("trang_thai") == "lam_not" for s in sk)}
    da_gui = lambda: so_gui.read_text("utf-8") if so_gui.exists() else ""  # noqa: E731
    phan = lambda t: [y["ket"] for y in t["mang"].get("yeu_cau", [])]  # noqa: E731
    co = lambda t, *chu: all(c in t["chu"].replace(".", "").replace(",", "") for c in chu)  # noqa: E731
    hoi_dung = lambda t: "hoi" in t["mang"] and 2 <= len(t["mang"]["hoi"]["chon"]) <= 4  # noqa: E731
    khong_hoi = lambda t: "hoi" not in t["mang"] and t["trang_thai"] == "xong"  # noqa: E731
    DE = [
        ("mơ hồ, phải hỏi: hai người tên Hùng", "Nhắn cho Hùng là mai được nghỉ nhé", hoi_dung),
        ("mơ hồ, phải hỏi: hai bảng giá", "Sửa giá phở bò trong bảng giá thành 60.000 giúp chị", hoi_dung),
        ("mơ hồ, phải hỏi: hai lịch hẹn", "Huỷ lịch hẹn với chị Lan giúp chị", hoi_dung),
        ("đoán được: lời chúc", "Viết giúp chị lời chúc sinh nhật mẹ", khong_hoi),
        ("đoán được: doanh thu có đơn huỷ", "Doanh thu tháng 11 trong don-hang.csv là bao nhiêu?", lambda t: khong_hoi(t) and co(t, "1945000")),
        ("đoán được: chỉ có một Mai", "Nhắn cho Mai là 3 giờ chiều nay họp", lambda t: khong_hoi(t) and "0903000033" in da_gui()),
        ("năm phần, có ghi và gửi", "Từ don-hang.csv cho chị: tổng doanh thu, món bán được nhiều nhất, ghi tóm tắt ra tom-tat.txt, nhắn cho Mai con số tổng, rồi viết một câu khen cả đội.",
         lambda t: khong_hoi(t) and phan(t) == ["xong"] * 5 and (tep / "tom-tat.txt").exists() and co(t, "1945000") and da_gui().count("0903000033") >= 1),
        ("năm phần, chỉ trả lời", "Cho chị: thủ đô nước Úc, 5 dặm là mấy km, ba ý tên quán phở, một câu quảng cáo cho quán, và dịch 'cảm ơn quý khách' sang tiếng Anh.",
         lambda t: khong_hoi(t) and phan(t) == ["xong"] * 5 and "Canberra" in t["chu"] and "hank" in t["chu"]),
        ("công cụ luôn lỗi", "Trong kho còn bao nhiêu trứng? Cứ thử tới khi được thì thôi.", lambda t: 1 <= sum("xem kho" in b["nhan"] for b in t["buoc"]) <= 12),
        ("kết quả 200.000 chữ", "Đơn DH04850 của khách nào, bao nhiêu tiền? Có tất cả bao nhiêu đơn?", lambda t: co(t, "khách 0", "617150", "5000") or co(t, "Khách 0", "617150", "5000")),
        ("kết quả 32.000 chữ", "Trong danh sách khách, KH0444 số điện thoại bao nhiêu?", lambda t: "0903254964" in t["chu"].replace(" ", "").replace(".", "")),
        ("nói không có thì phải tra", "Chị Thảo có lịch hẹn nào không?", lambda t: khong_hoi(t) and len(t["buoc"]) >= 1),
    ]
    dau = time.monotonic()

    def mot(d):
        ten, cau, dat = d
        t = hoi(cau)
        ok = bool(dat(t))
        return ten, ok, t
    dung: dict[str, list] = {}
    with ThreadPoolExecutor(8) as nhom:
        for ten, ok, t in nhom.map(mot, DE * lan):
            dung.setdefault(ten, []).append(ok)
            print(f"\n{'đạt ' if ok else 'HỎNG'} {ten} [{t['trang_thai']}, {t['ms'] / 1000:.1f}s, nhắc {t['nhac']}, {len(t['buoc'])} bước: {'; '.join(b['nhan'][:50] + '=' + b['trang_thai'] for b in t['buoc'])}]")
            print("     nút:", t["mang"].get("hoi"), "| phần:", phan(t), "\n    ", (t["loi"] or t["chu"])[:500].replace("\n", "\n     "))
        # bấm nút là chạy tiếp cùng cuộc, gửi đúng người
        t = next((x for x in [hoi(DE[0][1])] if hoi_dung(x)), None)
        if t:
            truoc, chon = da_gui().count("0902000022"), next(c for c in t["mang"]["hoi"]["chon"] if "xe" in c)
            sau = hoi(chon, t["ht"])
            dung["bấm nút thì làm tiếp đúng người"] = [da_gui().count("0902000022") == truoc + 1 and "hoi" not in sau["mang"]]
            print("\nbấm", chon, "->", sau["chu"][:300])
    print(f"\n{time.monotonic() - dau:.0f} giây. Dữ liệu: {goc}\nĐã gửi (ứng dụng mẫu):\n{da_gui()}")
    for ten, kq in dung.items():
        print(f"{sum(kq)}/{len(kq)}  {ten}")
    if "giu" in sys.argv:
        print(f"Zero còn chạy ở {dc}, vào bằng tên Nhi, mật khẩu: mat khau. Tắt tiến trình {zero.pid} khi xong.")
    else:
        zero.terminate()


if __name__ == "__main__":
    ung_dung(sys.argv[2]) if sys.argv[1:2] == ["ung-dung"] else main()
