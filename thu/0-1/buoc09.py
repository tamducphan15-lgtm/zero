"""Bước 9 và phần gói thật của bước 15. Chạy SAU KHI anh tự đăng nhập vào thư mục cấu hình riêng (xem báo cáo).

python buoc09.py        -> gói thật: 3 lượt rất ngắn, ra mạng tới hãng
python buoc09.py thu    -> diễn tập bằng model giả
Không đọc, không in mã đăng nhập. Chỉ hỏi `claude auth status --text` rồi in đã vào hay chưa.
"""
import sys
from buoc15 import *
from ngu_canh import so_sanh
from buoc13 import ten_cong_cu

THU = "thu" in sys.argv
CAU_HINH = NHAT_KY / ("cau-hinh-dien-tap" if THU else "cau-hinh-that")
BO = {} if THU else {"ANTHROPIC_BASE_URL": None, "ANTHROPIC_API_KEY": None, "HTTPS_PROXY": None, "HTTP_PROXY": None, "NO_PROXY": None}


def lan9(ket_noi_tat):
    l = Luot("b9", lambda n, b: [chu("xong")])
    (l.thu_muc / "than").mkdir()
    (l.thu_muc / "thu.txt").write_text(LUAT, encoding="utf-8", newline="\n")
    bien = {**SACH_BIEN, **BO, "ENABLE_CLAUDEAI_MCP_SERVERS": "false" if ket_noi_tat else None,
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "CLAUDE_CODE_ENABLE_TELEMETRY": "1", "OTEL_LOGS_EXPORTER": "otlp",
            "OTEL_METRICS_EXPORTER": "none", "OTEL_EXPORTER_OTLP_LOGS_PROTOCOL": "http/json", "OTEL_LOGS_EXPORT_INTERVAL": "500",
            "OTEL_EXPORTER_OTLP_LOGS_ENDPOINT": f"http://127.0.0.1:{CONG_SU_KIEN}/r/{l.ma}/v1/logs",
            "OTEL_LOG_RAW_API_BODIES": f"file:{l.thu_muc / 'than'}"}
    co = ["--permission-mode", "dontAsk", "--no-session-persistence", "--system-prompt-file", str(l.thu_muc / "thu.txt")]
    p = PhienClaude(l, co=co, bien=bien, cau_hinh=CAU_HINH, khoa_mcp=ket_noi_tat)  # đối chứng: bỏ --strict-mcp-config
    dung = threading.Event()
    t = threading.Thread(target=ket_noi_ngoai, args=(p.p.pid, dung))
    t.start()
    tin = ["<muc_tieu>\nTrả lời đúng một chữ: xong.\n</muc_tieu>"]
    r = p.noi([chu(k) for k in tin], cho=120)
    time.sleep(2)
    p.dong()
    dung.set()
    t.join()
    dau = next((o for o in l.su_kien if o.get("subtype") == "init"), {})
    tep = [json.loads(f.read_text(encoding="utf-8")) for f in (l.thu_muc / "than").glob("*.request.json")]
    print(f"\n== kết nối sẵn của tài khoản {'TẮT' if ket_noi_tat else 'ĐỂ MẶC ĐỊNH'}: {r.get('subtype')}, đăng nhập kiểu {dau.get('apiKeySource')}")
    print("công cụ:", dau.get("tools"), "| MCP:", [(m["name"], m["status"]) for m in dau.get("mcp_servers", [])])
    print(f"tệp yêu cầu nguyên bản: {len(tep)}; sự kiện về 127.0.0.1: {len(l.otel)}; nối ra ngoài: {dung.ra}; usage: {r.get('usage', {}).get('input_tokens')}")
    for b in tep:
        print("so với ghim:", so_sanh(b, LUAT, tin, ten_cong_cu(b), {}) or "khớp")
        for c, s in doan(b):
            if c in ("user", "system") and s not in tin and s != LUAT:
                print("  chữ hãng thêm:", c, repr(s[:160]))


if __name__ == "__main__":
    if not THU:
        mo_may_chu()
        e = moi_truong(Luot("b9-hoi", None), CAU_HINH, BO)
        r = subprocess.run([str(CLAUDE), "auth", "status", "--text"], env=e, capture_output=True, text=True)
        print("đã đăng nhập" if r.returncode == 0 else "CHƯA đăng nhập vào thư mục này, dừng.")
        if r.returncode:
            sys.exit(1)
    lan9(True)
    lan9(True)
    lan9(False)
