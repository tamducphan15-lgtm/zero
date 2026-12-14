"""Bước 15: tệp yêu cầu nguyên bản của hãng so với thứ model giả nhận; có gì đi ra ngoài máy không."""
import re
from buoc11 import *


def ket_noi_ngoai(pid, dung):
    ra = set()
    while not dung.is_set():
        s = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
        for d in s.splitlines():
            c = d.split()
            if len(c) == 5 and c[4] == str(pid) and not c[2].startswith(("127.0.0.1", "0.0.0.0", "[::")):
                ra.add(c[2])
        time.sleep(0.1)
    dung.ra = ra


def lan15(ten, them, buoc=6):
    thu = {}

    def truoc(l, lam):
        (l.thu_muc / "than").mkdir()
        thu["than"] = l.thu_muc / "than"
        bien.update({"CLAUDE_CODE_ENABLE_TELEMETRY": "1", "OTEL_LOGS_EXPORTER": "otlp", "OTEL_METRICS_EXPORTER": "none",
                     "OTEL_EXPORTER_OTLP_LOGS_PROTOCOL": "http/json",
                     "OTEL_EXPORTER_OTLP_LOGS_ENDPOINT": f"http://127.0.0.1:{CONG_SU_KIEN}/r/{l.ma}/v1/logs",
                     "OTEL_LOGS_EXPORT_INTERVAL": "500", "OTEL_LOG_RAW_API_BODIES": f"file:{l.thu_muc / 'than'}", **them})
    bien = {}
    l, p, r, ds = lan("sach", "khong", buoc=buoc, bien=bien, truoc=truoc)
    dung = threading.Event()
    t = threading.Thread(target=ket_noi_ngoai, args=(p.p.pid, dung))
    t.start()
    p.noi("Lượt hai")
    time.sleep(2)
    p.dong()
    dung.set()
    t.join()
    tep = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(thu["than"].glob("*.request.json"), key=lambda f: f.stat().st_mtime_ns)]
    # Tệp có thêm đúng một trường `betas`; lúc gửi đi trường đó nằm ở đầu mục anthropic-beta.
    beta = [h["anthropic-beta"].split(",") for h in l.dau_muc if "anthropic-beta" in h]
    giong = len(tep) == len(l.yeu_cau) and all({**b, "betas": h} == a for a, b, h in zip(tep, l.yeu_cau, beta))
    thua = sorted({k for a, b in zip(tep, l.yeu_cau) for k in set(a) ^ set(b) or [k for k in a if a[k] != b[k]]})
    ten_sk = sorted({a["value"].get("stringValue") for g in l.otel if isinstance(g["than"], dict) for rl in g["than"].get("resourceLogs", [])
                     for sl in rl["scopeLogs"] for lr in sl["logRecords"] for a in lr.get("attributes", []) if a["key"] == "event.name"})
    ngoai = [f"{r['lenh']} {r['toi']}" for r in RA_MANG if r["luot"] == l.ma]
    print(f"{ten}: {len(l.yeu_cau)} yêu cầu, {len(tep)} tệp, giống hệt {giong} (trừ chỗ để của {thua}); sự kiện về 127.0.0.1: {len(l.otel)} gói; "
          f"đòi ra ngoài qua lối giả: { {x: ngoai.count(x) for x in ngoai} }; nối thẳng ra ngoài: {dung.ra}")
    return l, thu, ten_sk


if __name__ == "__main__":
    for _ in range(5):
        l, thu, ten = lan15("chỉ bật đo", {})
    for _ in range(5):
        l, thu, ten = lan15("thêm CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", {"CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"})
    lan15("DISABLE_TELEMETRY + DISABLE_ERROR_REPORTING", {"DISABLE_TELEMETRY": "1", "DISABLE_ERROR_REPORTING": "1"})
    print("tên sự kiện:", ten)
    print("tệp:", sorted(f.name[36:] for f in thu["than"].iterdir())[:20])
