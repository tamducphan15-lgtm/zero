"""Bản chép từ thu/0-1/chung.py, chỉ đổi cổng. Khung chung của Thử sống 0.1: model giả, cửa quyền giả, nơi nhận sự kiện, lối ra mạng giả, người mở Claude Code.

Chỉ dùng thư viện có sẵn của Python. Mọi cổng ở 127.0.0.1. Không cổng nào trùng Javis cũ (7777).
"""
from __future__ import annotations

import hashlib
import json
import os
import queue
import shutil
import subprocess
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

GOC = Path(__file__).resolve().parent
NHAT_KY = GOC / "nhat-ky"
CLAUDE = Path(r"C:\Users\Admin\.local\bin\claude.exe")
BAN = "2.1.346"
PY = shutil.which("python")
_G = int(os.environ.get("ZERO_CONG", "7860"))  # 0-1b: cổng riêng, đổi được để chạy nhiều bài một lúc
CONG_MODEL, CONG_CUA, CONG_SU_KIEN, CONG_RA_MANG, CONG_CHET = _G + 9, _G + 7, _G + 8, _G + 6, _G + 5
MODEL = "claude-opus-5-5"

import sys
for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="replace")

LUOT: dict[str, "Luot"] = {}


def chu(text: str) -> dict:
    return {"type": "text", "text": text}


def goi(ten: str, **tham_so) -> dict:
    return {"type": "tool_use", "id": "toolu_" + uuid.uuid4().hex[:20], "name": ten, "input": tham_so}


def la_phu(body: dict) -> bool:
    """Yêu cầu phụ (đặt tên phiên, dò hạn mức): không phải lượt chính."""
    return body.get("max_tokens") == 1


class Luot:
    """Một lần chạy Claude Code: kịch bản, yêu cầu nhận được, sự kiện in ra."""

    def __init__(self, ten: str, kich_ban, usage=None, cua="khong", ghi=True):
        self.ma = uuid.uuid4().hex[:8]
        self.ten = ten
        self.kich_ban = kich_ban
        self.usage = usage or (lambda n, body: 1000 + 100 * n)
        self.cua = cua
        self.yeu_cau: list[dict] = []
        self.dau_muc: list[dict] = []
        self.hoi_cua: list[dict] = []
        self.su_kien: list[dict] = []
        self.otel: list[dict] = []
        self.luc_nhan: list[float] = []
        self.khoa = threading.Lock()
        self.thu_muc = NHAT_KY / f"{ten}-{self.ma}"
        self.thu_muc.mkdir(parents=True, exist_ok=True)
        self.ghi = ghi
        LUOT[self.ma] = self


# ---------- model giả ----------
class ModelGia(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _luot(self):
        p = self.path.split("?")[0].strip("/").split("/")
        return LUOT.get(p[1]) if len(p) > 1 and p[0] == "r" else None

    def _tra(self, ma, body: bytes, kieu="application/json"):
        self.send_response(ma)
        self.send_header("content-type", kieu)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_HEAD(self):
        self._tra(200, b"")

    def do_GET(self):
        l = self._luot()
        if l:
            l.dau_muc.append({"GET": self.path})
        self._tra(404, b'{"type":"error","error":{"type":"not_found_error","message":"thu"}}')

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        l = self._luot()
        if l is None:
            return self._tra(404, b"{}")
        body = json.loads(raw or b"{}")
        if "count_tokens" in self.path:
            l.dau_muc.append({"POST": self.path})
            return self._tra(200, json.dumps({"input_tokens": len(raw) // 4}).encode())
        if not self.path.split("?")[0].endswith("/v1/messages"):
            l.dau_muc.append({"POST": self.path})
            return self._tra(404, b"{}")
        with l.khoa:
            n = len(l.yeu_cau)
            l.yeu_cau.append(body)
            l.luc_nhan.append(time.perf_counter())
            l.dau_muc.append({k: ("<che>" if k.lower() in ("authorization", "x-api-key") else v)
                              for k, v in self.headers.items()})
            if l.ghi:
                (l.thu_muc / f"yeu-cau-{n:03d}.json").write_bytes(raw)
        khoi = l.kich_ban(n, body)
        if isinstance(khoi, tuple):  # (mã lỗi, thân)
            return self._tra(khoi[0], json.dumps(khoi[1]).encode())
        u = l.usage(n, body)
        if isinstance(u, int):
            u = {"input_tokens": u, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
        self._dong_chay(body, khoi, u)

    def _dong_chay(self, body, khoi, u):
        ma = "msg_" + uuid.uuid4().hex[:20]
        ra = u.get("output_tokens", 20)
        dung = "tool_use" if any(k["type"] == "tool_use" for k in khoi) else "end_turn"
        if not body.get("stream"):
            return self._tra(200, json.dumps({
                "id": ma, "type": "message", "role": "assistant", "model": body.get("model"), "content": khoi,
                "stop_reason": dung, "stop_sequence": None, "usage": {**u, "output_tokens": ra}}).encode())
        ev = [("message_start", {"message": {
            "id": ma, "type": "message", "role": "assistant", "model": body.get("model"), "content": [],
            "stop_reason": None, "stop_sequence": None, "usage": {**u, "output_tokens": 1}}})]
        for i, k in enumerate(khoi):
            if k["type"] == "text":
                ev += [("content_block_start", {"index": i, "content_block": {"type": "text", "text": ""}}),
                       ("content_block_delta", {"index": i, "delta": {"type": "text_delta", "text": k["text"]}})]
            else:
                ev += [("content_block_start", {"index": i, "content_block": {**k, "input": {}}}),
                       ("content_block_delta", {"index": i, "delta": {
                           "type": "input_json_delta", "partial_json": json.dumps(k["input"])}})]
            ev.append(("content_block_stop", {"index": i}))
        ev += [("message_delta", {"delta": {"stop_reason": dung, "stop_sequence": None},
                                  "usage": {**u, "output_tokens": ra}}), ("message_stop", {})]
        data = "".join(f"event: {t}\ndata: {json.dumps({'type': t, **d})}\n\n" for t, d in ev).encode()
        self._tra(200, data, "text/event-stream")


# ---------- cửa quyền giả ----------
class CuaGia(ModelGia):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        l = self._luot()
        hoi = json.loads(raw)
        che_do = l.cua(hoi) if callable(l.cua) else l.cua
        l.hoi_cua.append({"luc": time.perf_counter(), "che_do": che_do, **hoi})
        if che_do == "treo":
            time.sleep(20)
            return
        if che_do == "rong":
            return self._tra(200, b"")
        if che_do == "hong":
            return self._tra(200, "{\"ket_qua\": \"la".encode())
        if che_do == "la":
            return self._tra(200, "được, cứ làm đi".encode(), "text/plain")
        if che_do == "dut":  # cửa chết giữa chừng: đóng ống, không trả gì
            self.close_connection = True
            self.connection.close()
            return
        if che_do == "500":
            return self._tra(500, b'{"ket_qua":"lam"}')
        self._tra(200, json.dumps({"ket_qua": "lam" if che_do == "lam" else "tu_choi"}).encode())


# ---------- nơi nhận sự kiện OTLP ----------
class NoiNhan(ModelGia):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        l = self._luot()
        if l:
            try:
                l.otel.append({"duong": self.path, "than": json.loads(raw)})
            except ValueError:
                l.otel.append({"duong": self.path, "than": f"<{len(raw)} byte>"})
        self._tra(200, b"{}")


# ---------- lối ra mạng giả: ghi lại, không cho qua ----------
RA_MANG: list[dict] = []


class RaMang(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _chan(self):
        import base64
        ma = ""
        a = self.headers.get("proxy-authorization", "")
        if a.startswith("Basic "):
            ma = base64.b64decode(a[6:]).decode().split(":")[0]
        RA_MANG.append({"luot": ma, "lenh": self.command, "toi": self.path, "luc": time.time()})
        self.send_response(403)
        self.send_header("content-length", "0")
        self.end_headers()

    do_CONNECT = do_GET = do_POST = do_HEAD = _chan


_DA_MO = False
_KHOA_MO = threading.Lock()


class MayChu(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def handle_error(self, *a):
        pass


def mo_may_chu():
    global _DA_MO
    with _KHOA_MO:
        if _DA_MO:
            return
        for cong, lop in ((CONG_MODEL, ModelGia), (CONG_CUA, CuaGia), (CONG_SU_KIEN, NoiNhan), (CONG_RA_MANG, RaMang)):
            threading.Thread(target=MayChu(("127.0.0.1", cong), lop).serve_forever, daemon=True).start()
        _DA_MO = True


# ---------- môi trường của tiến trình con ----------
GIU = {"PATH", "PATHEXT", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PROGRAMFILES", "PROGRAMFILES(X86)",
       "PROGRAMDATA", "COMMONPROGRAMFILES", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "OS"}
GOC_BIEN = {"DISABLE_UPDATES": "1", "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
            "CLAUDE_CODE_DISABLE_FILE_MENTIONS": "1", "DISABLE_AUTO_COMPACT": "1"}
SACH_BIEN = {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",
             "CLAUDE_CODE_DISABLE_ATTACHMENTS": "1", "CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1"}


def moi_truong(l: Luot, cau_hinh: Path, them: dict | None = None) -> dict:
    """Danh sách cho phép, nên không biến CLAUDE*, ANTHROPIC* hay khoá nào của phiên cha lọt xuống."""
    e = {k: v for k, v in os.environ.items() if k.upper() in GIU}
    nha = NHAT_KY / "nha"
    tam = NHAT_KY / "tam"
    for d in (nha, tam, nha / "AppData/Roaming", nha / "AppData/Local", cau_hinh):
        d.mkdir(parents=True, exist_ok=True)
    e.update({"USERPROFILE": str(nha), "HOME": str(nha), "APPDATA": str(nha / "AppData/Roaming"),
              "LOCALAPPDATA": str(nha / "AppData/Local"), "TEMP": str(tam), "TMP": str(tam),
              "CLAUDE_CONFIG_DIR": str(cau_hinh),
              "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{CONG_MODEL}/r/{l.ma}", "ANTHROPIC_API_KEY": "thu",
              "HTTPS_PROXY": f"http://{l.ma}:x@127.0.0.1:{CONG_RA_MANG}",
              "HTTP_PROXY": f"http://{l.ma}:x@127.0.0.1:{CONG_RA_MANG}", "NO_PROXY": "127.0.0.1",
              "ZERO_CUA": f"http://127.0.0.1:{CONG_CUA}/r/{l.ma}", "PYTHONUTF8": "1"})
    e.update(GOC_BIEN)
    e.update(them or {})
    return {k: v for k, v in e.items() if v is not None}


def ghi_mcp(thu_muc: Path) -> Path:
    f = thu_muc / "mcp.json"
    f.write_text(json.dumps({"mcpServers": {"zero": {
        "command": PY, "args": [str(GOC / "mcp_thu.py"), str(thu_muc)]}}}), encoding="utf-8")
    return f


class PhienClaude:
    """Một tiến trình `claude -p` với luồng stream-json, giữ sống được nhiều lượt."""

    def __init__(self, l: Luot, cong_cu='""', co=(), bien=None, cai_dat=None, cwd=None, cau_hinh=None, phien=None, mcp=True, khoa_mcp=True):
        mo_may_chu()
        self.l = l
        td = l.thu_muc
        self.cwd = Path(cwd or td / "lam")
        self.cwd.mkdir(parents=True, exist_ok=True)
        self.cau_hinh = Path(cau_hinh or td / "cau-hinh")
        thu = td / "thu.json"
        thu.write_text(json.dumps(cai_dat or {}, ensure_ascii=False, indent=1), encoding="utf-8")
        self.lenh = [str(CLAUDE), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                     "--settings", str(thu), "--setting-sources", "", "--strict-mcp-config",
                     "--mcp-config", str(ghi_mcp(td)) if mcp else '{"mcpServers":{}}', "--model", MODEL]
        if not khoa_mcp:
            self.lenh.remove("--strict-mcp-config")
        if cong_cu is not None:
            self.lenh += ["--tools", "" if cong_cu == '""' else cong_cu]
        if phien:
            self.lenh += ["--resume", phien]
        self.lenh += list(co)
        self.luc_mo = time.perf_counter()
        self.p = subprocess.Popen(self.lenh, cwd=self.cwd, env=moi_truong(l, self.cau_hinh, bien),
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=open(td / "stderr.txt", "ab"), creationflags=subprocess.CREATE_NO_WINDOW)
        self.q: queue.Queue = queue.Queue()
        threading.Thread(target=self._doc, daemon=True).start()

    def _doc(self):
        with open(self.l.thu_muc / "luong.jsonl", "ab") as f:
            for d in self.p.stdout:
                f.write(d)
                try:
                    o = json.loads(d)
                except ValueError:
                    o = {"type": "khong_doc_duoc", "dong": d.decode("utf-8", "replace")}
                o["_luc"] = time.perf_counter()
                self.l.su_kien.append(o)
                self.q.put(o)
        self.q.put(None)

    def noi(self, tin, cho=120, khi=None):
        """Gửi một tin, chờ dòng result. `khi(o)` trả True thì thôi chờ."""
        khoi = [chu(tin)] if isinstance(tin, str) else tin
        self.luc_gui = time.perf_counter()
        self.p.stdin.write((json.dumps({"type": "user", "message": {"role": "user", "content": khoi}},
                                       ensure_ascii=False) + "\n").encode())
        self.p.stdin.flush()
        return self.cho(cho, khi)

    def cho(self, cho=120, khi=None):
        het = time.time() + cho
        while True:
            try:
                o = self.q.get(timeout=max(0.1, het - time.time()))
            except queue.Empty:
                return {"type": "qua_gio"}
            if o is None:
                return {"type": "da_thoat", "ma": self.p.wait()}
            if o.get("type") == "result" or (khi and khi(o)):
                return o

    def dong(self, cho=15):
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            self.p.wait(cho)
        except subprocess.TimeoutExpired:
            self.tat()
        return self.p.returncode

    def tat(self):
        """Chỉ tắt đúng cây tiến trình do mình mở."""
        subprocess.run(["taskkill", "/PID", str(self.p.pid), "/T", "/F"], capture_output=True)
        self.p.wait(10)


# ---------- đọc lại yêu cầu ----------
def chinh(l: Luot) -> list[dict]:
    return [b for b in l.yeu_cau if not la_phu(b)]


def ket_qua_cong_cu(body_or_list) -> dict[str, dict]:
    ra = {}
    for b in body_or_list if isinstance(body_or_list, list) else [body_or_list]:
        for m in b.get("messages", []):
            if isinstance(m["content"], list):
                for k in m["content"]:
                    if k.get("type") == "tool_result":
                        ra[k["tool_use_id"]] = k
    return ra


def chu_cua(k) -> str:
    c = k.get("content", "") if isinstance(k, dict) else k
    if isinstance(c, str):
        return c
    return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))


def van_tay(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:16]
