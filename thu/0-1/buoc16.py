"""Bước 16: đường thay. Mỗi lần gọi claude -p đúng một bước; vòng lặp do chương trình này giữ.

a) không MCP, model trả lời gọi công cụ bằng chữ JSON, vòng lặp tự chạy công cụ rồi đưa lại trong khung.
b) có MCP và --max-turns 1: Claude Code dừng sau bước đầu, nhưng nó có tự chạy công cụ không?
"""
from buoc11 import *


def doan_hang(bs, he, tin):
    ra = {}
    for b, t in zip(bs, tin):
        for c, s in doan(b):
            if s not in t and s != he:
                ra.setdefault((c, s[:75]), 0)
                ra[(c, s[:75])] += 1
    return ra


def a(i, bien, co=()):
    l = Luot("b16a", None)
    dat_moi(l)
    (l.thu_muc / "thu.txt").write_text(LUAT, encoding="utf-8", newline="\n")
    buoc, gui, thoi = [], [], []
    for n in range(6):
        l.kich_ban = lambda _, b: [chu(json.dumps({"goi": "viec_nhe", "so": n}) if n < 5 else "xong")]
        khoi = KHOI[:-1] + buoc + [KHOI[-1]]
        gui.append(khoi)
        p = PhienClaude(l, mcp=False, co=["--permission-mode", "dontAsk", "--no-session-persistence", "--system-prompt-file", str(l.thu_muc / "thu.txt"), *co],
                        bien={**SACH_BIEN, "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", **bien})
        r = p.noi([chu(k) for k in khoi])
        thoi.append(time.perf_counter() - p.luc_mo)
        p.dong()
        o = r["result"]
        if o.startswith("{"):
            buoc.append(f"<loi_zero buoc=\"{n}\">{o}</loi_zero>\n<tai_lieu tu=\"viec_nhe\">ket qua viec_nhe {n}</tai_lieu>")
    thay = sorted({t["name"] for b in l.yeu_cau for t in b.get("tools", [])})
    return doan_hang(l.yeu_cau, LUAT, gui), thay, sorted(thoi)[3], len(l.yeu_cau)


def b(i):
    l, p, r, ds = lan("sach", "khong", buoc=5, them=["--max-turns", "1"])
    p.dong()
    g = l.thu_muc / "mcp-da-goi.txt"
    return f"{len(l.yeu_cau)} yêu cầu, {r.get('subtype')}, công cụ MCP đã chạy {len(g.read_text().splitlines()) if g.exists() else 0}"


if __name__ == "__main__":
    for ten, bien, co in (("một bước", {}, ()), ("một bước, bỏ dòng ghi bản", {"CLAUDE_CODE_ATTRIBUTION_HEADER": "0"}, ()),
                          ("một bước, --bare (chỉ dùng được với khoá API)", {}, ("--bare",))):
        kq = [a(i, bien, co) for i in range(5)]
        print(f"a) {ten}: {sum(k[3] for k in kq)} yêu cầu, chữ hãng thêm: {kq[0][0]}; giống nhau cả 5 lần {all(k[0].keys() == kq[0][0].keys() for k in kq)}; "
              f"công cụ model thấy {kq[0][1]}; trung vị mỗi bước {kq[0][2]*1000:.0f} ms")
    kq = [b(i) for i in range(5)]
    for k in dict.fromkeys(kq):
        print(f"b) --max-turns 1: {kq.count(k)}/5: {k}")
