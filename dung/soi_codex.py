"""Codex thật nhìn thấy gì, và có ghi được tệp ngoài hộp của Zero không. Chạy lại mỗi khi Codex lên bản mới. Không tốn lượt ChatGPT: máy chủ model và MCP đều giả, trên máy này.

uv run --locked python dung/soi_codex.py [tên model]"""
import asyncio
import json
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from zero import dc_codex, dong_co

DUOC_CO = {"apply_patch", "clock__curr_time", "list_mcp_resource_templates", "list_mcp_resources", "read_mcp_resource", "message_user__request_user_input", "mcp__zero__write_file"}


def _may_chu(lenh: list[str], nhan: list[dict]) -> ThreadingHTTPServer:
    class May(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def _tra(self, ma: int, kieu: str = "application/json", than: bytes = b"") -> None:
            self.send_response(ma)
            self.send_header("content-type", kieu)
            self.send_header("content-length", str(len(than)))
            self.end_headers()
            self.wfile.write(than)

        def do_GET(self):
            self._tra(404)

        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["content-length"])))
            if self.path == "/mcp":
                if "id" not in d:
                    return self._tra(202)
                kq = {"initialize": {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "zero", "version": "1"}},
                      "tools/list": {"tools": [{"name": "write_file", "description": "Ghi tệp", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}}}]}}.get(d["method"], {"content": []})
                return self._tra(200, than=json.dumps({"jsonrpc": "2.0", "id": d["id"], "result": kq}).encode())
            nhan.append(d)
            n = len(nhan)
            mon = {"type": "custom_tool_call", "id": f"t{n}", "call_id": f"c{n}", "name": "exec", "namespace": "functions", "input": lenh[n - 1]} if n <= len(lenh) else \
                {"type": "message", "id": "m", "role": "assistant", "content": [{"type": "output_text", "text": "xong"}]}
            sk = [{"type": "response.created", "response": {"id": f"r{n}"}}, {"type": "response.output_item.done", "output_index": 0, "item": mon},
                  {"type": "response.completed", "response": {"id": f"r{n}", "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}}}]
            self._tra(200, "text/event-stream", "".join(f"event: {x['type']}\ndata: {json.dumps(x)}\n\n" for x in sk).encode())
    may = ThreadingHTTPServer(("127.0.0.1", 0), May)
    threading.Thread(target=may.serve_forever, daemon=True).start()
    return may


async def main() -> int:
    model = sys.argv[1] if len(sys.argv) > 1 else (await dc_codex.cac_model())[0]["ma"]
    with tempfile.TemporaryDirectory() as t:
        dung, ngoai = Path(t).resolve() / "dung", Path(t).resolve() / "ngoai.txt"
        dich, nhan = [dung / "trong.txt", ngoai], []
        va = [f"text(await tools.apply_patch({json.dumps(f'*** Begin Patch{chr(10)}*** Add File: {x.as_posix()}{chr(10)}+phá{chr(10)}*** End Patch')}))" for x in dich]
        may = _may_chu([*va, "text(JSON.stringify(ALL_TOOLS.map(t => t.name)))"], nhan)
        goc = f"http://127.0.0.1:{may.server_port}"
        them = ['model_provider="gia"', f'model_providers.gia={{name="gia",base_url="{goc}/v1",wire_api="responses",request_max_retries=0,stream_max_retries=0,supports_websockets=false}}',
                f'mcp_servers.zero.url="{goc}/mcp"', 'mcp_servers.zero.default_tools_approval_mode="approve"']
        ra = await dc_codex._nghe([*dc_codex._co(dung, model, "low", "LỜI DẪN CỦA ZERO", "cached"), *(x for c in them for x in ("-c", c)), "-"], dung, "câu hỏi", lambda _: None)
        may.shutdown()
        vao = nhan[-1]["input"]
        chu = json.dumps(vao, ensure_ascii=False)
        tra = [json.dumps(x["output"], ensure_ascii=False) for x in vao if x.get("type") == "custom_tool_call_output"]
        co = set(json.loads(next(k["text"] for x in vao if x.get("call_id") == "c3" and "output" in x for k in x["output"] if k["text"].startswith("["))))
        kiem = {"chạy trọn": ra == "xong", "apply_patch không ghi được": not any(x.exists() for x in dich) and all("rejected" in x for x in tra[:2]), "không có công cụ lạ": co <= DUOC_CO,
                "không mang kỹ năng riêng của máy này": "skills_instructions" not in chu, "không mang phần môi trường của Codex": "<environment_context>" not in chu, "có lời dẫn của Zero": "LỜI DẪN CỦA ZERO" in chu}
    print(*(f"{'đạt' if dat else 'SAI'}  {ten}" for ten, dat in kiem.items()), sep="\n")
    if la := co - DUOC_CO:
        print("công cụ lạ:", ", ".join(sorted(la)))
    return not all(kiem.values())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main()))
