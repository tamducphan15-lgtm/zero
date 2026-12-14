"""Bước 10: từ lúc gọi tới chữ đầu tiên. Model giả trả ngay, nên đây là phần trễ của riêng chương trình hãng."""
import statistics
from chung import *
CO = ["--include-partial-messages"]


def chu_dau(o):
    return o.get("type") == "stream_event" and o["event"].get("type") == "content_block_delta"


moi_mo, giu, toi_yc = [], [], []
for i in range(10):
    l = Luot("b10", lambda n, b: [chu("xin chào")], ghi=False)
    p = PhienClaude(l, co=CO)
    o = p.noi("Chào", khi=chu_dau)
    moi_mo.append((o["_luc"] - p.luc_mo) * 1000)
    toi_yc.append((l.luc_nhan[0] - p.luc_mo) * 1000)
    p.cho()
    for _ in range(3):
        o = p.noi("Chào nữa", khi=chu_dau)
        giu.append((o["_luc"] - p.luc_gui) * 1000)
        p.cho()
    p.dong()
for t, d in (("mở mới, tới chữ đầu", moi_mo), ("mở mới, tới lúc model nhận yêu cầu", toi_yc), ("giữ sống, tới chữ đầu", giu)):
    print(f"{t}: {len(d)} lần, trung vị {statistics.median(d):.0f} ms, nhỏ nhất {min(d):.0f}, lớn nhất {max(d):.0f}")
