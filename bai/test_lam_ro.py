"""Hỏi lại bằng nút, làm đủ mọi phần, không quay vòng, kết quả dài không tràn."""
import json
import time
import types

import httpx
import pytest
from ca_kiem import b
from test_telegram import _may, may, tg  # noqa: F401

from zero import kho, kiem, luot, vong
from zero.mang import lam_ro

HOI = 'zero hoi_lai {"cau": "Gửi cho Hùng nào?", "lua_chon": ["Hùng kho", "Hùng xe"]}'


def nhieu(*lenh: str) -> str:
    """Claude giả gọi lần lượt nhiều công cụ trong một lượt."""
    return "nhieu " + json.dumps(lenh, ensure_ascii=False)


def yeu_cau(*viec: tuple[str, str]) -> str:
    return "zero ghi_yeu_cau " + json.dumps({"viec": [{"viec": v, "loai": l} for v, l in viec]}, ensure_ascii=False)


def dau(*muc: tuple[int, str]) -> str:
    return "zero danh_dau " + json.dumps({"muc": [{"so": s, "ket": k, "vi_sao": "máy bận"} for s, k in muc]})


BA = yeu_cau(("Tính tổng", "tra_loi"), ("Ghi ra a.txt", "ghi"), ("Gửi cho Lan", "gui"))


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
    v = nhi.goi("POST", "/api/viec", ten="Hỏi thử", kieu="lam", loi_giao=HOI, gui_cho="khong", lich={"kieu": "ngay", "gio": "07:00"})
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


# ---------- đủ mọi phần ----------
def test_danh_dau_du_thi_khong_nhac(nhi):
    sk = nhi.nghe(nhi.gui(nhieu(BA, 'goi Write {"file_path": "a.txt", "content": "x"}', 'goi mcp__thu__send {"to": "Lan"}', dau((1, "xong"), (2, "xong"), (3, "xong"))))[1], bam=True)
    assert [y["ket"] for y in sk[-1]["tin"]["mang"]["yeu_cau"]] == ["xong"] * 3 and not [s for s in sk if s.get("trang_thai") == "lam_not"]
    assert "Đã đủ mọi phần" in sk[-1]["tin"]["chu"]


def test_viec_gui_khong_co_buoc_lam_chung_thi_khong_tinh(nhi):
    tin = nhi.hoi(nhieu(BA, 'goi Write {"file_path": "a.txt", "content": "x"}', dau((1, "xong"), (2, "xong"), (3, "xong"))))
    assert [y["ket"] for y in tin["mang"]["yeu_cau"]] == ["xong", "xong", "cho"]
    assert tin["chu"].endswith("**Phần chưa xong:**\n- Gửi cho Lan: chưa thấy bước nào làm xong việc này")


def test_buoc_gui_khong_lam_chung_cho_phan_ghi(nhi):
    tin = nhi.hoi(nhieu(BA, 'goi mcp__thu__send {"to": "Lan"}', dau((1, "xong"), (2, "xong"), (3, "xong"))), bam=True)
    assert [y["ket"] for y in tin["mang"]["yeu_cau"]] == ["xong", "cho", "xong"]


def test_con_thieu_thi_nhac_dung_mot_lan_roi_noi_ro_phan_chua_lam(nhi):
    ht, ma = nhi.gui(nhieu(BA, dau((1, "xong"))))
    sk = nhi.nghe(ma)
    assert sum(s.get("trang_thai") == "lam_not" for s in sk) == 1
    tin = sk[-1]["tin"]
    assert "**Phần chưa xong:**\n- Ghi ra a.txt\n- Gửi cho Lan" in tin["chu"] and "Tính tổng" not in tin["chu"].split("**Phần chưa xong:**")[1]


def test_nhac_xong_lam_not_thi_cau_tra_loi_moi_thay_cau_cu(nhi):
    tin = nhi.hoi(nhieu(yeu_cau(("Một", "tra_loi"), ("Hai", "tra_loi"), ("Ba làm nốt", "ghi")), dau((1, "xong"), (2, "xong"))))
    assert tin["chu"] == "Bản đủ ba phần." and [y["ket"] for y in tin["mang"]["yeu_cau"]] == ["xong"] * 3


def test_chi_quen_danh_dau_thi_giu_cau_dang_co(nhi):
    tin = nhi.hoi(nhieu(yeu_cau(("Một", "tra_loi"), ("Hai", "tra_loi"), ("Ba quên dấu", "tra_loi")), dau((1, "xong"), (2, "xong"))))
    assert tin["chu"].startswith("Kết quả:") and "GIỮ NGUYÊN" not in tin["chu"] and "chưa xong" not in tin["chu"]


# ---------- quay vòng ----------
def test_lap_nam_lan_thi_dung_va_noi_ket_o_dau(nhi):
    tin = nhi.hoi(nhieu(*['goi Read {"file_path": "x.txt"}'] * 8))
    assert tin["trang_thai"] == "loi" and len(tin["buoc"]) == 5
    assert 'Kẹt ở bước "Đọc x.txt", 5 lần' in tin["loi"] and "đã chạy Read" in tin["loi"]
    bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert json.loads(kho.mot(bo, "SELECT vet FROM tin WHERE ma=?", tin["ma"])["vet"])["nguon_loi"] == "model"


def test_ghi_duoc_thu_moi_thi_doc_lai_cho_cu_khong_phai_lap(nhi):
    lenh = [x for i in range(6) for x in (f'goi Write {{"file_path": "l{i}.txt", "content": "x"}}', 'goi Read {"file_path": "x.txt"}')]
    assert nhi.hoi(nhieu(*lenh))["trang_thai"] == "xong"


@pytest.fixture
def l():
    return types.SimpleNamespace(lap={}, lap_ma={}, du={}, ma="abc", bo_nao="aa", bi_mat=[], nha=None)


def test_doi_that_thi_khong_bi_chan_oan(l, monkeypatch):
    gio = [1000.0]
    monkeypatch.setattr(vong, "time", types.SimpleNamespace(monotonic=lambda: gio[0]))  # chỉ đồng hồ của `vong`: vá `time.monotonic` chung thì máy chủ thử cùng tiến trình lệch giờ, rơi kết nối của bài sau
    for i in range(8):
        assert vong.dem(l, f"a{i}", "mcp__pos__trang_thai", {}, "đang làm", False) == 1  # cách nhau nửa phút
        gio[0] += 30
    for i in range(8):
        assert vong.dem(l, f"b{i}", "mcp__pos__trang_thai", {}, "đang làm", False) == 1
        assert vong.dem(l, f"c{i}", "mcp__zero__doi", {"giay": 5}, "Đã đợi 5 giây.", False) == 0
        gio[0] += 5
    assert [vong.dem(l, f"d{i}", "Bash", {"command": "sleep 5"}, "", False) for i in range(6)] == [0] * 6


def test_loi_y_het_thi_doi_roi_goi_lai_van_dem(l):
    for i in range(5):
        lan = vong.dem(l, f"a{i}", "mcp__pos__kho", {}, "mã 17", True)
        vong.dem(l, f"b{i}", "mcp__zero__doi", {"giay": 30}, "Đã đợi 30 giây.", False)
    assert lan == 5


def test_doi_co_tran_moi_luot(nhi, monkeypatch):
    monkeypatch.setattr(lam_ro, "DOI_TOI_DA", 1)
    assert "không đợi thêm" in nhi.hoi(nhieu(*['zero doi {"giay": 60}'] * 2))["chu"]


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


# ---------- nói không có mà chưa tra ----------
@pytest.mark.parametrize("cau, tra, buoc, nghi", [
    ("Chị Lan có hợp đồng nào không?", "Không có hợp đồng nào của chị Lan.", [], True),
    ("Hôm nay tôi có lịch gì?", "Zero không thấy lịch nào hôm nay.", [], True),
    ("Hôm nay tôi có lịch gì?", "Zero không thấy lịch nào hôm nay.", [b("mcp__lich__list", "[]")], False),
    ("Hôm trước mình nói gì về thuê nhà?", "Không tìm thấy hội thoại nào về chuyện đó.", [b("mcp__zero__tim_hoi_thoai_cu", "Không tìm thấy.")], False),
    ("Đọc email mới giúp tôi", "Zero không có email nào vì chưa nối ứng dụng Gmail.", [], False),
    ("Câu này có số điện thoại không?", "Trong câu anh gửi không có thông tin liên hệ.", [], False),
    ("Nếu khách không trả tiền thì sao?", "Anh nên gọi trước. Nếu không có hợp đồng thì khó đòi.", [], False),
    ("Viết thư báo hết hàng", "Chào anh chị, bên em không có đơn nào mới.", [], False),
    ("Thủ đô nước Úc là gì?", "Canberra.", [], False),
])
def test_noi_khong_co_ma_chua_tra(tmp_path, cau, tra, buoc, nghi):
    assert bool(list(kiem.khong_tim(kiem.LuotXong(cau, tra, buoc, tmp_path)))) is nghi
