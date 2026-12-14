"""Bước 12, phần nối phiên và các ca hiếm: --resume với lời nhắc mới, kết quả công cụ dài, tin mở đầu bằng dấu /."""
from buoc11 import *

LUAT2 = LUAT.replace("CHU-LUAT-ZERO", "CHU-LUAT-BAN-HAI")


def he(b):
    return " ".join(x["text"] for x in b["system"])


def noi(co):
    l, p, r, _ = lan("sach", "khong", buoc=2, them=co)
    p.dong()
    n = len(l.yeu_cau)
    (l.thu_muc / "thu2.txt").write_text(LUAT2, encoding="utf-8", newline="\n")
    l.kich_ban = lambda n, b: [chu("xong")]
    p2 = PhienClaude(l, co=["--permission-mode", "dontAsk", "--system-prompt-file", str(l.thu_muc / "thu2.txt"), *co],
                     bien=SACH_BIEN, cau_hinh=p.cau_hinh, phien=r["session_id"])
    p2.noi("Tin nối")
    p2.dong()
    b = l.yeu_cau[n:][0]
    them = [(c, s[:70]) for c, s in doan(b) if c in ("user", "system") and "CHU-" not in s and "<gio>" not in s]
    return f"bản cũ {'CHU-LUAT-ZERO' in he(b)}, bản mới {'CHU-LUAT-BAN-HAI' in he(b)}; lịch sử cũ theo vào {'ket qua' in json.dumps(b)}; chữ ngoài khối: {them}"


for ten, co in (("mặc định", []), ("--system-prompt-snapshot off", ["--system-prompt-snapshot", "off"])):
    kq = [noi(co) for _ in range(5)]
    for k in dict.fromkeys(kq):
        print(f"nối phiên, {ten}: {kq.count(k)}/5: {k}")

for dai in (20_000, 60_000, 120_000, 400_000):
    l = Luot("b12-dai", kich_ban_lan_luot([goi("mcp__zero__viec_nhe", so=1_000_000 + dai)]))
    (l.thu_muc / "thu.txt").write_text(LUAT, encoding="utf-8", newline="\n")
    p = PhienClaude(l, co=["--permission-mode", "dontAsk", "--system-prompt-file", str(l.thu_muc / "thu.txt")], bien=SACH_BIEN,
                    cai_dat={"permissions": {"allow": ["mcp__zero"]}})
    p.noi("Làm")
    p.dong()
    t = [s for c, s in doan(l.yeu_cau[-1]) if c == "ket_qua"][0]
    print(f"kết quả công cụ {dai} chữ -> model nhận {len(t)} chữ", "" if len(t) == dai else repr(t[:420]))

for tin in ("/compact", "/simplify", "/goal làm gì đó", "/zero-khong-co", "<chu_la>\n/compact\n</chu_la>"):
    l = Luot("b12-gach", lambda n, b: [chu("xong")])
    (l.thu_muc / "thu.txt").write_text(LUAT, encoding="utf-8", newline="\n")
    ra = []
    for co in ([], ["--disable-slash-commands"]):
        n = len(l.yeu_cau)
        p = PhienClaude(l, co=["--system-prompt-file", str(l.thu_muc / "thu.txt"), *co], bien=SACH_BIEN)
        r = p.noi(tin, cho=40)
        p.dong()
        ra.append([s[:90] for b in l.yeu_cau[n:] for c, s in doan(b) if c == "user"] or f"không gửi model, trả: {str(r.get('result'))[:80]!r}")
    print(f"tin {tin!r}: thường {ra[0]} | tắt lệnh gạch {ra[1]}")
