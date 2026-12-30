"""Hỏi lại bằng nút, làm đủ mọi phần, không quay vòng, kết quả dài không tràn."""
import json
import time
import types

import httpx
import pytest
from test_telegram import _may, may, tg  # noqa: F401

from zero import kho, luot, vong

HOI = 'zero hoi_lai {"cau": "Gửi cho Hùng nào?", "lua_chon": ["Hùng kho", "Hùng xe"]}'


def nhieu(*lenh: str) -> str:
    """Claude giả gọi lần lượt nhiều công cụ trong một lượt."""
    return "nhieu " + json.dumps(lenh, ensure_ascii=False)


# ---------- hỏi lại ----------
def test_hoi_lai_co_nut_va_cau_tra_loi_la_mot_tin_thuong(nhi):
    ht, ma = nhi.gui(HOI)
    tin = nhi.nghe(ma)[-1]["tin"]
    assert tin["mang"]["hoi"] == {"cau": "Gửi cho Hùng nào?", "chon": ["Hùng kho", "Hùng xe"]}
    assert "Gửi cho Hùng nào?" in tin["chu"] and tin["buoc"] == []  # câu hỏi luôn nằm trong chữ, nên gõ trả lời được và tìm lại được
    assert "Đã nhận: Hùng xe" in nhi.hoi("Hùng xe", ht)["chu"]
    assert nhi.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][1]["mang"]["hoi"]["chon"] == ["Hùng kho", "Hùng xe"]


def test_moi_luot_mot_cau_hoi(nhi):
    tin = nhi.hoi(nhieu(HOI, HOI.replace("Hùng nào", "ai")))
    assert "mỗi lượt chỉ hỏi một câu" in tin["chu"] and tin["mang"]["hoi"]["cau"] == "Gửi cho Hùng nào?"


def test_viec_theo_lich_thi_tu_chon_khong_hoi(nhi):
    v = nhi.goi("POST", "/api/viec", ten="Hỏi thử", kieu="lam", loi_giao=HOI, lich={"kieu": "ngay", "gio": "07:00"})
    nhi.goi("POST", f"/api/viec/{v['ma']}/chay")
    bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    for _ in range(300):
        t = kho.mot(bo, "SELECT chu, vet FROM tin WHERE vai='zero' AND lan IS NOT NULL AND trang_thai='xong' AND chu LIKE '%cách hiểu%'")
        if t:
            break
        time.sleep(0.02)
    assert "không có ai để trả lời" in t["chu"] and "mang" not in json.loads(t["vet"])


def test_telegram_bam_nut_la_tra_loi_tiep_trong_cung_cuoc(may):  # noqa: F811
    hoi = may.hoi(HOI, "Gửi cho Hùng nào?")
    cuoc = may.cuoc()
    assert "Hùng xe" in may.bam(hoi, "Hùng xe")["text"]
    assert may.tra("Đã nhận: Hùng xe") and may.cuoc() == cuoc and may.cau_cuoi() == "Hùng xe"
    assert not next(t for t in may.tin() if t["message_id"] == hoi["message_id"])["nut"]
    assert may.bam({**hoi}, "Hùng kho")["text"] == "Câu này trả lời rồi."  # nút cũ còn trên máy khác


# ---------- quay vòng ----------
def test_lap_nam_lan_thi_dung_va_noi_ket_o_dau(nhi):
    tin = nhi.hoi(nhieu(*['goi Read {"file_path": "x.txt"}'] * 8))
    assert tin["trang_thai"] == "loi" and len(tin["buoc"]) == 5
    assert 'Kẹt ở bước "Đọc x.txt", 5 lần' in tin["loi"] and "Không có tệp x.txt" in tin["loi"]
    bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert json.loads(kho.mot(bo, "SELECT vet FROM tin WHERE ma=?", tin["ma"])["vet"])["nguon_loi"] == "model"


def test_ghi_duoc_thu_moi_thi_doc_lai_cho_cu_khong_phai_lap(nhi):
    nhi.hoi('goi Write {"file_path": "x.txt", "content": "mới"}')
    lenh = [x for i in range(6) for x in (f'goi Write {{"file_path": "l{i}.txt", "content": "x"}}', 'goi Read {"file_path": "x.txt"}')]
    assert nhi.hoi(nhieu(*lenh))["trang_thai"] == "xong"


@pytest.fixture
def l():
    return types.SimpleNamespace(lap={}, lap_ma={}, du={}, ma="abc", bo_nao="aa", bi_mat=[], nha=None, ma_nguon=None)


def test_doi_that_thi_khong_bi_chan_oan(l, monkeypatch):
    gio = [1000.0]
    monkeypatch.setattr(vong, "time", types.SimpleNamespace(monotonic=lambda: gio[0]))  # chỉ đồng hồ của `vong`: vá `time.monotonic` chung thì máy chủ thử cùng tiến trình lệch giờ, rơi kết nối của bài sau
    for i in range(8):
        assert vong.dem(l, f"a{i}", "mcp__pos__trang_thai", {}, "đang làm", False) == 1  # cách nhau nửa phút
        gio[0] += 30
    for i in range(8):
        assert vong.dem(l, f"b{i}", "mcp__pos__trang_thai", {}, "đang làm", False) == 1
        assert vong.dem(l, f"c{i}", "Bash", {"command": "sleep 5"}, "", False) == 0
        gio[0] += 5
    assert [vong.dem(l, f"d{i}", "Bash", {"command": "sleep 5"}, "", False) for i in range(6)] == [0] * 6


def test_loi_y_het_thi_doi_roi_goi_lai_van_dem(l):
    for i in range(5):
        lan = vong.dem(l, f"a{i}", "mcp__pos__kho", {}, "mã 17", True)
        vong.dem(l, f"b{i}", "Bash", {"command": "sleep 30"}, "", False)
    assert lan == 5


def test_ba_lan_y_het_thi_nhac(l):
    lan = [vong.dem(l, str(i), "mcp__pos__kho", {}, "máy bận", True) for i in range(4)]
    assert lan == [1, 2, 3, 4] and not vong.loi_nhac(2) and "3 lần" in vong.loi_nhac(3)
    assert vong.dem(l, "3", "mcp__pos__kho", {}, "máy bận", True) == 4  # một bước báo từ hai nơi chỉ tính một
    assert vong.dem(l, "9", "mcp__pos__kho", {}, "máy khác", True) == 1


# ---------- kết quả dài ----------
def moc(l, **d) -> dict:
    luot.dang_chay["thu"] = l
    try:
        return httpx.post(f"http://127.0.0.1:{luot.cong}/api/moc/{l.chia}", json={"tool_use_id": "t1", "tool_input": {}, **d}, trust_env=False).json()
    finally:
        luot.dang_chay.pop("thu")


def test_ket_qua_dai_ra_tep_model_nhan_dau_cuoi(l, nhi, tmp_path):
    l.chia = "chia-thu"
    dai = "\n".join(f"dòng {i}" for i in range(9000))
    ra = moc(l, hook_event_name="PostToolUse", tool_name="mcp__pos__don", tool_response=[{"type": "text", "text": dai}])["hookSpecificOutput"]["updatedToolOutput"][0]["text"]
    assert len(ra) < 7000 and "9000 dòng" in ra and "dòng 0\n" in ra and ra.endswith("dòng 8999") and "… (còn " in ra
    tep, = vong.cho_kq("aa").glob("abc-*")
    assert str(tep) in ra and tep.read_text("utf-8") == dai
    vong.don(l)
    assert not tep.exists()
    assert moc(l, hook_event_name="PostToolUse", tool_name="mcp__pos__don", tool_response="ngắn", tool_use_id="t2") == {}
    # Claude Code đã tự ghi ra tệp thì dùng luôn tệp đó
    san = tmp_path / "mcp-pos-don.txt"
    san.write_text(dai, "utf-8")
    bao = f"Error: result (80,000 characters across 9000 lines) exceeds maximum allowed tokens. Output has been saved to {san}.\nFormat: Plain text"
    ra = moc(l, hook_event_name="PostToolUse", tool_name="mcp__pos__don", tool_response=bao, tool_use_id="t3")["hookSpecificOutput"]["updatedToolOutput"][0]["text"]
    assert str(san) in ra and "dòng 8999" in ra and not list(vong.cho_kq("aa").glob("abc-*"))


def test_nguoi_la_khong_goi_duoc_moc(dia_chi):
    assert httpx.post(f"{dia_chi}/api/moc/bay", json={"tool_name": "x"}, trust_env=False).json() == {}
