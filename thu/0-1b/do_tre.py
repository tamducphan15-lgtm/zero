"""Đo độ chậm mỗi lần gọi: không cửa, một cửa, hai cửa. Chạy lúc máy rảnh. Thời gian = từ lúc model giả trả lời gọi tới lúc nhận kết quả."""
import statistics
from khung import *
CAI = {"không cửa": (None, None, {"permissions": {"allow": ["Read", "Bash"]}}), "chỉ móc": (1, None, {}), "chỉ cửa hai": (None, ["*"], {}), "hai cửa": (1, ["*"], {})}
for ten, (moc, hoi, them) in CAI.items():
    for cc in ("Read", "Bash"):
        tre, moc_, c2 = [], [], []
        for _ in range(3):
            l = Luot("tre", None, cua="lam", ghi=False); lam = l.thu_muc / "lam"; kho(lam)
            (lam / "nhieu").mkdir()
            for i in range(20): (lam / f"nhieu/{i}.txt").write_text("x")
            g = [goi("Read", file_path=str(lam / f"nhieu/{i}.txt")) if cc == "Read" else goi("Bash", command="echo x", description="d") for i in range(20)]
            l.kich_ban = kich_ban_lan_luot(g)
            p = mo2(l, "lam", "lam", cd2(moc=moc, hoi=hoi, them=them)); p.noi("x"); p.dong()
            t = l.luc_nhan[-21:]
            tre += [(b - a) * 1000 for a, b in zip(t[1:], t[2:])]   # bỏ lần đầu (khởi động vỏ lệnh)
        print(f"{ten} | {cc} | {len(tre)} lần | trung vị {statistics.median(tre):.0f} ms | p95 {sorted(tre)[int(len(tre)*.95)]:.0f} | lớn nhất {max(tre):.0f} | hỏi cửa 1 {len(l.hoi_cua)}, cửa 2 {len(hoi2(l))}", flush=True)
