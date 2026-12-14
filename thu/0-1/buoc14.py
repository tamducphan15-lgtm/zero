"""Bước 14: đọc usage ngay trong luồng, dừng ở 60% cửa sổ, mở lượt mới với bản tóm. 5 lần."""
from buoc11 import *

CUA_SO = 1_000_000
NGUONG = 0.6


def muc_day(u):
    return sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))


def lan14(i):
    khai = []

    def usage(n, b):
        t = 100_000 + 47_000 * n + 1_000 * i
        khai.append(t + 300)
        return {"input_tokens": 5, "cache_creation_input_tokens": 2000, "cache_read_input_tokens": t - 2005, "output_tokens": 300}
    l = Luot(f"b14-{i}", lambda n, b: [goi("mcp__zero__viec_nhe", so=n)], usage=usage, ghi=False)
    dat_moi(l)
    (l.thu_muc / "thu.txt").write_text(LUAT, encoding="utf-8", newline="\n")
    co = ["--permission-mode", "dontAsk", "--system-prompt-file", str(l.thu_muc / "thu.txt"), "--include-partial-messages"]
    cd = {"permissions": {"allow": ["mcp__zero"]}}
    p = PhienClaude(l, co=co, bien=SACH_BIEN, cai_dat=cd)
    doc = {}

    def toi_nguong(o):
        if o.get("type") == "stream_event" and o["event"]["type"] == "message_start":
            doc["dau"] = o["event"]["message"]["usage"]
        if o.get("type") == "stream_event" and o["event"]["type"] == "message_delta":
            doc.setdefault("so", []).append(muc_day({**doc["dau"], **o["event"]["usage"]}))
            return doc["so"][-1] >= NGUONG * CUA_SO
        if o.get("type") == "assistant":
            doc.setdefault("tu_assistant", []).append(muc_day(o["message"]["usage"]))
    o = p.noi([chu(k) for k in KHOI], khi=toi_nguong)
    luc = time.perf_counter()
    p.p.stdin.write((json.dumps({"type": "control_request", "request_id": "dung1", "request": {"subtype": "interrupt"}}) + "\n").encode())
    p.p.stdin.flush()
    r = p.cho(30)
    tre = (time.perf_counter() - luc) * 1000
    p.dong()
    n1 = len(l.yeu_cau)
    lech = max(abs(a - b) / b * 100 for a, b in zip(doc["so"], khai))
    lech2 = max(abs(a - b) / b * 100 for a, b in zip(doc["tu_assistant"], khai))
    # lượt mới: tiến trình mới, phiên mới, đúng các khối cộng bản tóm
    tom = "<loi_zero>\nTOM-VIEC-DO: đã làm 11 bước, bước kế: tóm tắt.\n</loi_zero>"
    l.kich_ban = lambda n, b: [chu("xong")]
    p2 = PhienClaude(l, co=co, bien=SACH_BIEN, cai_dat=cd, cau_hinh=p.cau_hinh)
    khoi2 = KHOI[:-1] + [tom, KHOI[-1]]
    p2.noi([chu(k) for k in khoi2])
    p2.dong()
    moi_ = l.yeu_cau[n1:]
    nguoi = [t for c, t in doan(moi_[0]) if c == "user"]
    cu = any("ket qua viec_nhe" in json.dumps(b, ensure_ascii=False) for b in moi_)
    return (f"dừng ở {doc['so'][-1]/CUA_SO:.1%}, sau {n1} yêu cầu, dừng kiểu {r.get('subtype')}/{r.get('terminal_reason')} sau {tre:.0f} ms; lệch message_delta {lech:.2f}%, "
            f"lệch dòng assistant {lech2:.2f}%; lượt mới: {len(moi_)} yêu cầu, tin người đúng khối {nguoi == khoi2}, lịch sử cũ {cu}"), nguoi


if __name__ == "__main__":
    for i in range(5):
        s, nguoi = lan14(i)
        print(s)
    print(nguoi)
