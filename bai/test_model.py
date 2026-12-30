"""Claude hết lượt hay hỏng thì câu đang hỏi vẫn được trả lời và nói rõ model nào trả lời, việc nặng đợi hoặc xin phép, máy nào cũng giữ đúng giới hạn của người đang hỏi."""
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from test_viec_dai import cau

from zero import dc_codex, dong_co, ket_noi, kho, viec_dai
from zero.mang import model

MAY_MCP = f'"{sys.executable}" "{Path(__file__).with_name("may_mcp.py")}"'
KHOA = "sk-khoa-that-cua-anh"


def noi_san(khach, lenh: str, ten: str) -> None:
    """Ứng dụng chạy bằng câu lệnh đã có sẵn trong bộ não của người này. Người không phải Chủ không tự dán câu lệnh được."""
    ma = ket_noi.cat(khach.goi("GET", "/api/toi")["bo_nao"][0]["ma"], ket_noi.hieu(lenh)[0] | {"ten": ten}, {})
    assert khach.goi("POST", f"/api/ket-noi/{ma}/thu")["trang_thai"] == "tot"


@pytest.fixture
def so(dia_chi, monkeypatch):
    """Thư mục điều khiển Codex giả. Mỗi bài bắt đầu với ChatGPT đã đăng nhập, không máy nào đang nghỉ."""
    monkeypatch.setattr(viec_dai, "NGHI", (3, 3))
    so = kho.goc / "phien-gia"
    (so / "codex-vao").touch()
    model._nghi.clear()
    dc_codex._nho.pop("vao", None)
    for ten in ("", "gpt-gia", "gpt-nhe"):  # đã đo từ trước; bài nào thử chính việc đo thì xoá đi
        kho.ghi("", "INSERT INTO model_do VALUES('chatgpt', ?, 1, 1, 0, '')", ten)
    yield so
    for ten in ("codex-vao", "codex-het", "codex-kem"):
        (so / ten).unlink(missing_ok=True)
    model._nghi.clear()
    kho.ghi("", "DELETE FROM model_do")
    for bo in kho.moi_bo_nao():
        kho.ghi(bo, "DELETE FROM model_may")
        kho.ghi(bo, "DELETE FROM model_dat")
        kho.ghi(bo, "DELETE FROM ket_noi")  # ứng dụng mẫu các bài này nối, kẻo bài sau đếm nhầm


def vet(khach, tin: dict) -> dict:
    return json.loads(kho.mot(khach.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT vet FROM tin WHERE ma=?", tin["ma"])["vet"])


# ---------- câu đang hỏi trong chat ----------
def test_het_luot_thi_chatgpt_tra_loi_va_noi_ro(so, tam):
    ht, ma = tam.gui("Mã đơn là K7")
    tam.nghe(ma)
    tin = tam.hoi("het luot", ht)
    assert tin["trang_thai"] == "xong"
    assert tin["chu"] == "*Claude hết lượt nên câu này ChatGPT (gpt-gia) trả lời.*\n\nChatGPT nhận: het luot"
    v = vet(tam, tin)
    assert (v["dong_co"], v["model"], v["muc"]) == ("chatgpt", "gpt-gia", "high") and v["token_vao"] > 9  # tính cả lần Claude thử rồi báo hết lượt
    assert "Mã đơn là K7" in tam.hoi("nhac lai", ht)["chu"]  # Claude còn nghỉ, ChatGPT nghe kể lại cuộc chat
    model._nghi.clear()
    lai = tam.hoi("nhac lai", ht)["chu"]
    assert "Mã đơn là K7" in lai and "ChatGPT nhận: het luot" in lai and "nên câu này" not in lai  # Claude có lại, vẫn biết những gì ChatGPT đã nói


def test_chi_mot_model_het_luot_thi_model_khac_cung_goi_van_chay_ngay_khi_doi_sang(so, tam):
    """26/12/2026: riêng Fable hết phần, anh Tâm đổi sang Opus ở trang Model mà Zero vẫn coi cả gói Claude hết lượt trong 5 phút."""
    fable, opus = "claude-fable-5-2", "claude-opus-5-6"
    for m in (fable, opus):
        kho.ghi("", "INSERT INTO model_do VALUES('claude', ?, 1, 1, 0, '')", m)
    tam.goi("PATCH", "/api/model/claude", model=fable)
    assert tam.hoi("het fable")["chu"].startswith("*Fable 5.2 hết lượt nên câu này ChatGPT (gpt-gia) trả lời.*")
    b = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert model._dang_nghi(b, "claude", fable) == "hết lượt" and not model._dang_nghi(b, "claude", opus)
    r = tam.goi("PATCH", "/api/model/claude", model=opus)
    assert next(m for m in r["may"] if m["may"] == "claude")["nghi"] == ""
    tin = tam.hoi("het fable")
    assert "nên câu này" not in tin["chu"] and vet(tam, tin)["dong_co"] == "claude"


def test_ca_goi_het_luot_ma_doi_model_thi_van_thu_lai_ngay(so, tam):
    kho.ghi("", "INSERT INTO model_do VALUES('claude', 'claude-opus-5-6', 1, 1, 0, '')")
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    tam.goi("PATCH", "/api/model/claude", model="claude-opus-5-6")
    assert "nên câu này" not in tam.hoi("chào")["chu"]


def test_dang_lam_do_thi_dut_may_sau_khong_lam_lai(so, tam):
    tin = tam.hoi("lam roi hong")
    assert "đang trục trặc nên câu này ChatGPT" in tin["chu"] and [b["nhan"] for b in tin["buoc"]] == ["Ghi a.txt"]
    assert "ChatGPT nhận: lam roi hong" in tin["chu"]


def test_khong_may_nao_thay_duoc_thi_bao_dung_loi_cua_claude(so, tam):
    (so / "codex-vao").unlink()
    dc_codex._nho.pop("vao", None)
    assert "Gói Claude đã hết lượt" in tam.hoi("het luot")["loi"]
    (so / "codex-vao").touch()
    dc_codex._nho.pop("vao", None)
    (so / "codex-het").touch()
    model._nghi.clear()
    assert "Gói Claude đã hết lượt" in tam.hoi("het luot")["loi"]


def test_may_khong_qua_bai_do_thi_khong_duoc_nhan_viec(so, tam):
    (so / "codex-kem").touch()
    kho.ghi("", "DELETE FROM model_do")
    assert tam.hoi("het luot")["trang_thai"] == "loi"
    assert "chưa qua lần thử" in tam.goi("PATCH", "/api/model", 409, thu_tu=["chatgpt", "claude", "claude_api", "openrouter"])["loi"]


# ---------- giới hạn của người đang hỏi ----------
def test_nguoi_khong_phai_chu_khong_co_lenh_may_o_moi_may(so, tam, nhi):
    for khach in (tam, nhi):
        noi_san(khach, MAY_MCP, "pos")
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    cua_nhi, cua_tam = nhi.hoi("cong cu")["chu"].split(), tam.hoi("cong cu")["chu"].split()
    assert "Bash" in cua_tam and "Bash" not in cua_nhi and "hoi_quyen" not in cua_tam
    assert {"Read", "Write", "doc_tep", "nho_bai_hoc", "mcp__pos__doanh_thu"} <= set(cua_nhi)
    co = json.loads((so / "codex-co").read_text("utf-8"))
    assert "read-only" in co and all(["--disable", t] == co[co.index(t) - 1:co.index(t) + 1] for t in ("shell_tool", "unified_exec", "apps", "view_image"))
    ngoai = nhi.hoi(f"goi Read {json.dumps({'file_path': str(kho.goc / 'khoa.bin')})}")
    assert ngoai["buoc"][0]["trang_thai"] == "loi" and "ngoài thư mục làm việc" in ngoai["chu"]
    assert "ngoài thư mục làm việc" in nhi.hoi(f"goi Grep {json.dumps({'pattern': 'a', 'path': str(kho.goc / 'khoa.bin')})}")["chu"]
    for mau in ("../**/*", "../../*.db"):
        assert "Không có tệp nào khớp" in nhi.hoi(f"goi Glob {json.dumps({'pattern': mau})}")["chu"]
    assert "Không có công cụ" in nhi.hoi('goi Bash {"command": "whoami", "description": "x"}')["chu"]
    assert "xin chào" in tam.hoi('goi Bash {"command": "echo xin chào", "description": "Chào"}')["chu"]


def test_xoa_van_hien_the_du_may_nao_goi(so, nhi):
    noi_san(nhi, MAY_MCP, "pos")
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    tin = nhi.hoi("goi mcp__pos__xoa_don {}", bam=False)
    assert "đã bấm Không" in tin["chu"] and tin["buoc"][0]["trang_thai"] == "tu_choi"


def test_doc_ghi_sua_tim_tep(so, nhi):
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    lam = lambda ten, **a: nhi.hoi(f"goi {ten} {json.dumps(a, ensure_ascii=False)}")["chu"]  # noqa: E731
    lam("Write", file_path="ghi/chu.md", content="một\nhai\nhai")
    assert "2\thai" in lam("Read", file_path="ghi/chu.md")
    assert "khớp 2 chỗ" in lam("Edit", file_path="ghi/chu.md", old_string="hai", new_string="ba")
    assert "Đã sửa 1 chỗ" in lam("Edit", file_path="ghi/chu.md", old_string="một", new_string="không")
    assert "ghi/chu.md:1: không" in lam("Grep", pattern="KHÔNG")
    lam("Write", file_path="ghi/so.txt", content="Không có gì")
    assert lam("Glob", pattern="ghi/{chu,so}.{md,txt}").count("ghi/") == 2 and lam("Grep", pattern="không", glob="*.{md,csv}").count("ghi/") == 1
    assert "Thiếu tham số file_path" in lam("Read", duong="ghi/chu.md")


def test_chan_lap_va_ket_qua_dai_o_moi_may(so, nhi):
    noi_san(nhi, MAY_MCP + " --don-dai", "kho")
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    ba = nhi.hoi("nhieu " + json.dumps(['goi Read {"file_path": "khong-co.txt"}'] * 3))
    assert ba["trang_thai"] == "xong" and "đã gọi y hệt 3 lần" in ba["chu"]
    tin = nhi.hoi("nhieu " + json.dumps(['goi Read {"file_path": "khong-co.txt"}'] * 8))
    assert tin["trang_thai"] == "loi" and "Kẹt ở bước" in tin["loi"]
    dai, thay = nhi.hoi("dai mcp__kho__liet_ke_don")["chu"].split(" | ")
    assert int(dai.split()[-1]) < 7000 and "4568: đơn 4567" in thay  # người nhà cũng đọc được bản đủ của chính lượt mình


# ---------- việc nặng ----------
def test_viec_dai_doi_roi_nguoi_bam_dong_y_thi_chatgpt_lam_tiep(so, nhi, monkeypatch):
    monkeypatch.setattr(viec_dai, "NGHI", (60, 60))  # máy chậm thì Claude cũng không kịp thử lại trước khi người bấm
    ten = [f"sang {i}" for i in range(1, 9)] + ["sang hết lượt 9", "sang 10"]
    tin = nhi.nghe(nhi.gui(cau(ten))[1], bam=True)[-1]["tin"]
    assert tin["trang_thai"] == "xong" and "Xong 10 trên 10 mục" in tin["chu"] and "ChatGPT làm" in tin["chu"]
    assert tin["chu"].startswith("*Claude hết lượt nên việc này ChatGPT (gpt-gia) làm.*")


def test_viec_dai_bam_khong_thi_doi_claude(so, nhi, monkeypatch):
    monkeypatch.setattr(viec_dai, "NGHI", (1, 1))
    ten = [f"chờ {i}" for i in range(1, 9)] + ["chờ hết lượt 9"]
    tin = nhi.nghe(nhi.gui(cau(ten))[1], bam=False)[-1]["tin"]
    assert "Xong 9 trên 9 mục" in tin["chu"] and "ChatGPT" not in tin["chu"]


def test_viec_theo_lich_da_bat_san_thi_sang_luon(so, tam):
    tam.goi("PATCH", "/api/model", nang=True)
    v = tam.goi("POST", "/api/viec", ten="Sáng", kieu="lam", loi_giao="het luot", lich={"kieu": "ngay", "gio": "07:00"}, gui_cho="khong")
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    het = time.monotonic() + 15
    while not (lan := kho.mot(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT c.*, t.chu FROM lan_chay c JOIN tin t ON t.ma=c.tin WHERE viec=? AND c.trang_thai<>'dang'", v["ma"])):
        assert time.monotonic() < het
        time.sleep(0.05)
    assert lan["trang_thai"] == "xong" and lan["chu"].endswith("*Claude hết lượt nên việc này ChatGPT (gpt-gia) làm.*")


# ---------- việc nhẹ ----------
def test_viec_nhe_sang_du_phong_va_khong_tu_cham_bai_minh(so, tam):
    tin = tam.hoi("het luot")
    bai = tam.goi("POST", f"/api/tin/{tin['ma']}/sua", dung_la="Luôn ghi kèm đơn vị")["bai_hoc"]
    assert "ChatGPT chấm" in tam.goi("POST", f"/api/bai-hoc/{bai['ma']}/thu")["vi_sao"]

    async def ds(tru):
        return [c async for c in model.lan_luot_nhe(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "sonnet", tru)]
    import asyncio
    assert [c.model for c in asyncio.run(ds("gpt-gia"))] == ["gpt-nhe"]


@pytest.mark.parametrize("lenh", ['Write {"file_path": "cam-gpt.txt", "content": "x"}', 'Bash {"command": "echo x > cam-gpt.txt", "description": "x"}', 'ghi_van_ban {"tep": "cam-gpt.docx", "noi_dung": "x"}'])
def test_viec_chi_doc_thi_chatgpt_cung_khong_ghi_duoc(so, tam, lenh):
    tam.goi("PATCH", "/api/model", thu_tu=["chatgpt", "claude", "claude_api", "openrouter"])
    v = tam.goi("POST", "/api/viec", ten="Ghi", kieu="lam", loi_giao="goi " + lenh, lich={"kieu": "lam_ngay"}, quyen="doc")
    for _ in range(1500):
        g = next(x for x in tam.goi("GET", "/api/viec") if x["ma"] == v["ma"])["gan_nhat"]
        if g and g["trang_thai"] not in ("dang", "cho_lai"):
            break
        time.sleep(0.02)
    tam.goi("DELETE", f"/api/viec/{v['ma']}")
    assert "Chỉ đọc" in g["chu"], g
    assert not list(kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]).glob("cam-gpt*"))


# ---------- chọn trên trang Cài đặt ----------
def test_dat_chatgpt_lam_model_chinh_va_muc_suy_luan(so, tam, nhi):
    d = tam.goi("PATCH", "/api/model", thu_tu=["chatgpt", "claude", "claude_api", "openrouter"], muc="max")
    assert d["may"][0]["may"] == "chatgpt" and d["muc"] == "max"
    tin = tam.hoi("chào")
    assert tin["chu"] == "ChatGPT nhận: chào" and vet(tam, tin)["muc"] == "max"
    assert 'model_reasoning_effort="max"' in json.loads((so / "codex-co").read_text("utf-8"))
    assert nhi.hoi("chào")["chu"] == "Đã nhận: chào"  # bộ não khác không đổi theo
    nhi.goi("GET", "/api/model", 403)
    (so / "codex-het").touch()
    assert tam.hoi("chào lại")["chu"].startswith("*ChatGPT hết lượt nên câu này Claude trả lời.*")


def test_chon_model_claude_va_nut_thu(so, tam):
    tam.goi("PATCH", "/api/model/claude", model="claude-fable-5-2")
    assert tam.goi("POST", "/api/model/chatgpt/thu") == {"goi": 1, "json": 1, "ms": pytest.approx(5000, abs=5000), "loi": ""}
    kq = tam.goi("POST", "/api/model/claude/thu")
    assert kq["goi"] == 1, kq
    d = {m["may"]: m for m in tam.goi("GET", "/api/model")["may"]}
    assert d["claude"]["model"] == "claude-fable-5-2" and d["chatgpt"]["do"]["goi"] == 1 and not d["claude_api"]["co_khoa"]
    assert "Chưa có khoá" in tam.goi("POST", "/api/model/openrouter/thu", 409)["loi"]


# ---------- hai máy gọi bằng khoá, máy chủ giả ----------
class _Gia(BaseHTTPRequestHandler):
    """Đóng vai api.anthropic.com và openrouter.ai: vòng đầu đòi gọi công cụ, vòng sau trả lời theo kết quả."""
    nhan: list = []
    tra_ma = 200

    def log_message(self, *_):
        pass

    def do_GET(self):
        ho_tro = ["tools", "structured_outputs"]
        self._gui(200, json.dumps({"data": [{"id": "x-ai/grok-gia", "name": "Grok giả", "pricing": {"prompt": "0.000002", "completion": "0.00001"}, "supported_parameters": ho_tro},
                                            {"id": "cu/khong-cong-cu", "name": "Grok cũ", "supported_parameters": []}]}))

    def do_POST(self):
        than = json.loads(self.rfile.read(int(self.headers["content-length"])))
        _Gia.nhan.append((self.path, dict(self.headers), than))
        if _Gia.tra_ma != 200:
            return self._gui(_Gia.tra_ma, json.dumps({"error": {"type": "x", "message": f"bad {KHOA}"}}))
        self._gui(200, "".join(f"data: {json.dumps(d)}\n\n" for d in (self._claude if self.path == "/v1/messages" else self._router)(than)))

    def _gui(self, ma, chu):
        self.send_response(ma)
        self.end_headers()
        self.wfile.write(chu.encode())

    @staticmethod
    def _viec(hoi, ten):
        if "lay_ma" in ten:
            return "lay_ma", '{"ten": "zero"}'
        if (cuoi := hoi.strip().splitlines()[-1]).startswith("goi "):
            return cuoi.split(" ", 2)[1:]
        return ("mcp__zero__doc_tep", '{"tep": "ban.csv"}') if "doc tep" in hoi else (None, None)

    def _claude(self, t):
        cuoi = t["messages"][-1]["content"]
        yield {"type": "message_start", "message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 5}}}
        if "format" in t.get("output_config", {}):
            chu, ten = '{"ket_qua": 391}', None
        elif isinstance(cuoi, list):
            assert t["messages"][-2]["content"][0] == {"type": "thinking", "thinking": "nghĩ", "signature": "ky"}
            chu, ten = "Thấy: " + "\n".join(k["text"] for k in cuoi[0]["content"]), None
        else:
            chu, (ten, ts) = "Claude API nhận.", self._viec(cuoi, [c["name"] for c in t.get("tools", [])])
        if ten:
            yield {"type": "content_block_start", "index": 0, "content_block": {"type": "thinking", "thinking": ""}}
            yield {"type": "content_block_delta", "index": 0, "delta": {"type": "thinking_delta", "thinking": "nghĩ"}}
            yield {"type": "content_block_delta", "index": 0, "delta": {"type": "signature_delta", "signature": "ky"}}
            yield {"type": "content_block_stop", "index": 0}
            yield {"type": "content_block_start", "index": 1, "content_block": {"type": "tool_use", "id": "t1", "name": ten, "input": {}}}
            for khuc in (ts[:4], ts[4:]):
                yield {"type": "content_block_delta", "index": 1, "delta": {"type": "input_json_delta", "partial_json": khuc}}
        else:
            yield {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}
            yield {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": chu}}
            yield {"type": "content_block_stop", "index": 0}
        if ten:
            yield {"type": "content_block_stop", "index": 1}
        yield {"type": "message_delta", "delta": {"stop_reason": "tool_use" if ten else "end_turn"}, "usage": {"output_tokens": 3}}

    def _router(self, t):
        cuoi = t["messages"][-1]
        if t.get("response_format"):
            chu, ten = '{"ket_qua": 391}', None
        elif cuoi["role"] == "tool":
            assert t["messages"][-2]["reasoning_details"] == [{"type": "reasoning.text", "index": 0, "text": "nghĩ kỹ"}]
            chu, ten = "Thấy: " + cuoi["content"], None
        else:
            chu, (ten, ts) = "OpenRouter nhận.", self._viec(cuoi["content"], [c["function"]["name"] for c in t.get("tools", []) if c["type"] == "function"])
        if ten:
            for khuc in ("nghĩ", " kỹ"):
                yield {"choices": [{"delta": {"reasoning_details": [{"type": "reasoning.text", "index": 0, "text": khuc}]}}]}
            yield {"choices": [{"delta": {"tool_calls": [{"index": 0, "id": "c1", "function": {"name": ten, "arguments": ""}}]}}]}
            yield {"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"arguments": ts}}]}}]}
        else:
            yield {"choices": [{"delta": {"content": chu}}]}
        yield {"choices": [{"delta": {}, "finish_reason": "tool_calls" if ten else "stop"}], "usage": {"prompt_tokens": 8, "completion_tokens": 2}}


@pytest.fixture
def api(so, monkeypatch):
    may = ThreadingHTTPServer(("127.0.0.1", 0), _Gia)
    threading.Thread(target=may.serve_forever, daemon=True).start()
    goc = f"http://127.0.0.1:{may.server_port}"
    monkeypatch.setenv("ZERO_CLAUDE_API", goc)
    monkeypatch.setenv("ZERO_OPENROUTER", goc + "/api/v1")
    monkeypatch.setattr(_Gia, "nhan", [])
    monkeypatch.setattr(_Gia, "tra_ma", 200)
    monkeypatch.setattr(model, "_or", (0, []))
    yield _Gia
    may.shutdown()


@pytest.mark.parametrize("may, ma_model, dau", [("claude_api", "claude-opus-5-6", "x-api-key"), ("openrouter", "x-ai/grok-gia", "authorization")])
def test_may_goi_bang_khoa_doc_tep_that_roi_tra_loi(api, tam, may, ma_model, dau):
    d = tam.goi("PATCH", f"/api/model/{may}", khoa_moi=KHOA, model=ma_model)
    assert KHOA not in json.dumps(d) and next(m for m in d["may"] if m["may"] == may)["bat"]
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert KHOA.encode() not in kho.mot(bo, "SELECT bi_mat FROM model_may WHERE may=?", may)["bi_mat"]
    (kho.thu_muc_tep(bo) / "ban.csv").write_text("ten,tien\nA,1250\n", "utf-8")
    tam.goi("PATCH", "/api/model", thu_tu=[may, *(m["may"] for m in d["may"] if m["may"] != may)], muc="low")
    tin = tam.hoi("doc tep ban.csv")
    assert tin["chu"].startswith("Thấy:") and "1250" in tin["chu"] and tin["buoc"][0]["nhan"] == "Đọc ban.csv"
    v = vet(tam, tin)
    assert (v["dong_co"], v["model"], v["muc"]) == (may, ma_model, "low") and v["token_vao"] >= 16
    gui = {k.lower(): g for k, g in api.nhan[-1][1].items()}
    assert KHOA in gui[dau]
    api.tra_ma = 401
    assert tam.hoi("chào")["chu"].startswith(f"*{model.TEN[may]} không nhận khoá nên câu này Claude trả lời.*")
    model._nghi.clear()
    api.tra_ma = 400
    loi = tam.hoi("chào")["loi"]
    assert "không nhận câu này" in loi and KHOA not in loi


def test_tim_model_openrouter_chi_hien_model_lam_duoc_viec(api, tam):
    assert [(m["ma"], m["vao"], m["ra"]) for m in tam.goi("GET", "/api/model/openrouter/ds?tim=grok")] == [("x-ai/grok-gia", 2.0, 10.0)]


def test_trang_model_noi_dung_model_cua_cau_ke_tiep_khong_theo_cau_cu(tam):
    t = tam.hoi("noi xong")
    kho.ghi(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "UPDATE tin SET vet=json_set(vet, '$.model', 'claude-haiku-5-5') WHERE ma=?", t["ma"])  # câu cũ chạy model khác
    tam.goi("PATCH", "/api/model/claude", model="")
    d = tam.goi("GET", "/api/model")["dang"]
    assert d["ten"] == "gia-1" and d["biet"] and not d["thay"]


def test_biet_model_nao_dang_dung_va_model_nao_da_viet_cau_nay(so, tam):
    may = lambda: tam.goi("GET", "/api/model/cuoc")[0]  # noqa: E731
    t = tam.hoi("noi xong")
    assert tam.goi("GET", "/api/model/tin?ma=" + t["ma"])[t["ma"]] and may()["dang"]
    cu = tam.goi("GET", "/api/model")["may"][0]["model"]
    tam.goi("PATCH", "/api/model/claude", model="claude-sonnet-5-6")
    assert may()["dang"] == "Sonnet 5.6"
    tam.goi("PATCH", "/api/model/claude", model=cu)
