"""Bước 5, phần thêm: cửa thứ hai = luật permissions.ask cho từng công cụ + --permission-prompt-tool của Zero."""
from buoc05 import *
TEN = ["Read", "Write", "Edit", "Glob", "Grep"]


def lan(ca):
    cua1, cua2 = ca
    l = Luot(f"b5c-{cua1}-{cua2}", None, cua=cua1 if cua1 != "im" else "khong")
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    (l.thu_muc / "co-hoi-quyen").write_text(cua2)
    m = moi(lam)
    l.kich_ban = kich_ban_lan_luot([goi("Read", file_path=m["Edit"]["input"]["file_path"])] + [m[t] for t in TEN])
    p = PhienClaude(l, cong_cu=",".join(TEN), co=["--permission-prompt-tool", "mcp__zero__hoi_quyen"],
                    cai_dat=cai_dat(hoi=TEN), bien={"ENABLE_TOOL_SEARCH": "false", "ZERO_MOC": "rong0" if cua1 == "im" else ""})
    p.noi("Làm thử")
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    thay = sorted({t.get("name") for b in l.yeu_cau for t in b.get("tools", [])})
    return ca, {t: da_chay(l, lam, t, chu_cua(kq[m[t]["id"]])) for t in TEN}, chu_cua(kq[m["Write"]["id"]])[:110], thay


with ThreadPoolExecutor(5) as ex:
    cac = [("lam", "lam"), ("lam", "khong"), ("im", "khong"), ("im", "lam"), ("khong", "lam")]
    for r in ex.map(lan, [c for c in cac for _ in range(5)]):
        print("cửa 1, cửa 2 =", r[0], "đã chạy:", [t for t, c in r[1].items() if c], "|", r[2], "|", r[3])
