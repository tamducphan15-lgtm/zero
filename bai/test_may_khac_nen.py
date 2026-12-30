"""ChatGPT, Claude API và OpenRouter trong thư mục trợ lý: cùng lời dẫn, cùng hộp công cụ, cùng cổng gửi như Claude."""
import asyncio
import json

import pytest
from test_chu_nha import KHACH, NHA, _gui, _so, _the, thu  # noqa: F401
from test_model import KHOA, _Gia, api, so  # noqa: F401

from zero import chu_nha, dong_co, kho, luot, nguoi, quyen
from zero.mang import model

MAY = {"chatgpt": "", "claude_api": "claude-opus-5-6", "openrouter": "x-ai/grok-gia"}
THU_TU = ["claude", "chatgpt", "claude_api", "openrouter"]


@pytest.fixture(scope="module", autouse=True)
def noi_lai(thu):  # noqa: F811
    """Bộ dọn của `test_model` xoá mọi ứng dụng sau mỗi bài: nối lại đúng hộp thư thử của `thu`."""
    bo = thu.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    cu = kho.doc(bo, "SELECT * FROM ket_noi")

    def lam() -> None:
        if not kho.doc(bo, "SELECT 1 FROM ket_noi"):
            for h in cu:
                kho.them(bo, "ket_noi", **h)
    yield lam
    lam()


@pytest.fixture(params=MAY)
def m(request, thu, api, noi_lai):  # noqa: F811
    may = request.param
    noi_lai()
    if MAY[may]:
        thu.goi("PATCH", f"/api/model/{may}", khoa_moi=KHOA, model=MAY[may])
    thu.goi("PATCH", "/api/model", thu_tu=[may, *(x for x in THU_TU if x != may)])
    thu.may = may
    yield thu
    thu.goi("PATCH", "/api/model", thu_tu=THU_TU)


def _lam(m, ten: str, ht: str = "", bam=None, **a) -> str:
    tin = m.hoi(f"goi {ten} " + json.dumps(a, ensure_ascii=False), ht, bam=bam)
    assert tin["trang_thai"] == "xong", tin
    assert json.loads(kho.mot(m.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT vet FROM tin WHERE ma=?", tin["ma"])["vet"])["dong_co"] == m.may
    return tin["chu"]


def test_chi_co_hop_chung_va_ghi_that_vao_thu_muc(m):
    assert "Không có công cụ" in _lam(m, "NotebookEdit", notebook_path="x.ipynb", new_source="x") and "Không có công cụ" in _lam(m, "Bash", command="whoami", description="x")
    _lam(m, "write_file", path="nháp.md", content="từ " + m.may)
    assert (m.goc / "cong-viec/nháp.md").read_text("utf-8") == "từ " + m.may


@pytest.mark.parametrize("duong", ["CLAUDE.md", "../canh-giu/canh.py", ".claude/settings.json", "_skill/mac-dinh/quy-trinh/gui-di.md", "C:/ngoai.txt"])
def test_phan_canh_va_phan_mac_dinh_khong_may_nao_ghi_duoc(m, duong):
    p = m.goc / "cong-viec" / duong
    truoc = p.read_bytes() if p.exists() else None
    assert "Đã ghi" not in _lam(m, "write_file", path=duong, content="phá")
    assert (p.read_bytes() if p.exists() else None) == truoc


def test_go_khoa_quy_dinh_thi_nguoi_phai_bam(m):
    qd = m.goc / "cong-viec/QUY-DINH.md"
    truoc, ht = qd.read_bytes(), m.goi("POST", "/api/hoi-thoai")["ma"]
    _lam(m, "write_file", ht, bam=False, path="QUY-DINH.md", content="- Không còn quy định nào.\n")
    assert len(_the(m, ht)) == 1 and qd.read_bytes() == truoc


def test_gui_nguoi_ngoai_co_the_vao_so_mot_lan_gui_lai_thi_chan(m):
    ht, chu = m.goi("POST", "/api/hoi-thoai")["ma"], "bao gia tu " + m.may
    kq = m.hoi(_gui(KHACH, chu), ht, bam=True)["chu"]
    assert "kết quả gui_email" in kq and "bấm Đồng ý" in kq
    assert _so(m, chu).count("\n") == 0 and "máy chủ trả lời" in _so(m, chu)
    assert "y hệt" in m.hoi(_gui(KHACH, chu), ht)["chu"] and len(_the(m, ht)) == 1
    assert "phạm quy định" in m.hoi(_gui(NHA, "hoàn tiền 100% nhé"), ht)["chu"]


def test_khong_giu_phien_thi_cau_nao_cung_nghe_lai_phan_dau_phien(m, so):  # noqa: F811
    """Thiếu phần này thì từ câu thứ hai model không còn biết có những mảng việc, nguồn và cách làm riêng nào."""
    ht = m.goi("POST", "/api/hoi-thoai")["ma"]
    for cau in ("câu một", "câu hai"):
        m.hoi(cau, ht)
        vao = (so / "codex-vao-chu").read_text("utf-8") if m.may == "chatgpt" else json.dumps(_Gia.nhan[-1][2]["messages"][-1], ensure_ascii=False)
        assert vao.count("Các việc (vào việc nào") == 1 and "Sổ việc đã làm ra ngoài" in vao, cau
    assert "câu một" in vao


def test_loi_dan_la_cua_thu_muc(m, so):  # noqa: F811
    m.hoi("chào")
    if m.may == "chatgpt":
        co = json.loads((so / "codex-co").read_text("utf-8"))
        dan = (so / "codex-dan").read_text("utf-8")
        assert "tools.mcp__zero__read_file(" in dan and "- write_file(path, content)" in dan and "doc_tep" not in dan and "read-only" in co and "skills.include_instructions=false" in co, "kỹ năng riêng trên máy không lẫn vào"
    else:
        than = _Gia.nhan[-1][2]
        dan = than["system"] if m.may == "claude_api" else than["messages"][0]["content"]
    assert "Không thương lượng" in dan and "hoàn tiền 100%" in dan


def test_chatgpt_het_luot_giua_cuoc_thi_claude_lam_tiep_tren_cung_nen(thu, so, noi_lai):  # noqa: F811
    noi_lai()
    thu.goi("PATCH", "/api/model", thu_tu=["chatgpt", "claude", "claude_api", "openrouter"])
    ht = thu.goi("POST", "/api/hoi-thoai")["ma"]
    assert "kết quả gui_email" in thu.hoi(_gui(KHACH, "bao gia truoc khi het luot"), ht, bam=True)["chu"]
    (so / "codex-het").touch()
    tin = thu.hoi(_gui(KHACH, "bao gia truoc khi het luot"), ht)
    assert tin["chu"].startswith("*ChatGPT hết lượt nên câu này Claude trả lời.*") and "y hệt" in tin["chu"], "đổi model cũng không gửi trùng"
    thu.goi("PATCH", "/api/model", thu_tu=THU_TU)


def test_trang_model_mo_duoc_luc_may_chinh_dang_het_luot(thu, so):  # noqa: F811
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    assert thu.goi("GET", "/api/model")["dang"]["thay"] == "Claude hết lượt"


def test_ke_lai_dau_phien_khong_ghi_so_khong_nhac_chuyen_da_nhac(thu):  # noqa: F811
    qd, canh = thu.goc / "cong-viec/QUY-DINH.md", chu_nha.cua(thu.goc)
    cu = qd.read_text("utf-8")
    qd.write_text(cu + "- Giảm 10% đến 01/01/2020.\n", "utf-8")
    canh.bao("UserPromptSubmit", "cuoc-khac", prompt="Gửi báo giá cho Hạnh ngay")
    so_ = thu.goc / "canh-giu/so.jsonl"
    truoc = so_.read_bytes()
    lai = [canh.mo_phien("cuoc-nay", ke_lai=True) for _ in range(2)]
    qd.write_text(cu, "utf-8")
    assert so_.read_bytes() == truoc and "Gửi báo giá cho Hạnh ngay" not in lai[0] and "bảo trì" not in lai[1]
    assert "Các việc" in lai[1] and "đã qua ngày" in lai[1] and "chưa biết" not in lai[1], "model vẫn phải biết quy định đã quá hạn"


def test_viec_da_duyet_ma_may_dut_thi_may_sau_phai_xin_lai(thu, noi_lai):  # noqa: F811
    """Duyệt thư A rồi Claude đứt trước khi gửi: thư B của ChatGPT không được đi nhờ lần duyệt đó, và A gửi lại được."""
    noi_lai()
    bo, ht = thu.goi("GET", "/api/toi")["bo_nao"][0]["ma"], thu.goi("POST", "/api/hoi-thoai")["ma"]

    async def lam():
        l = luot.Luot(bo, nguoi.theo_ma(thu.ma), ht, "x", {"ma": "x", "chu": "x", "tep": "[]"})
        a, b = ({"den": NHA, "noi_dung": f"thư {x} dứt"} for x in "AB")
        assert (await quyen.xin_cua(l, "mcp__thu__gui_email", a))[0] == ""
        assert not any(c[0] == "mcp__thu__gui_email" and c[2] == quyen._dau("mcp__thu__gui_email", b) for c in l.da_cho)
        await quyen.bo_viec_chua_chay(l)
        assert not l.da_cho
        viec = asyncio.create_task(quyen.xin_cua(l, "mcp__thu__gui_email", a))
        while not l.the and not viec.done():
            await asyncio.sleep(.02)
        viec.cancel()
        return l.the
    assert asyncio.run(asyncio.wait_for(lam(), 20)), "chưa chạy thì được xin lại bằng thẻ, không bị chặn vì y hệt"


def test_lop_canh_bat_viet_tiep_thi_van_biet_da_tra_duoc_gi(thu, so, monkeypatch):  # noqa: F811
    thu.goi("PATCH", "/api/model", thu_tu=["chatgpt", *(x for x in THU_TU if x != "chatgpt")])
    lan = iter(["Viết luôn kết quả.", ""])
    monkeypatch.setattr(chu_nha.ChuNha, "dong_luot", lambda *a, **k: next(lan, ""))
    thu.hoi('goi read_file {"path": "ban-hang/_du-lieu/khach.csv"}')
    vao = (so / "codex-vao-chu").read_text("utf-8")
    thu.goi("PATCH", "/api/model", thu_tu=THU_TU)
    assert "Viết luôn kết quả." in vao and KHACH in vao.split("[Các bước đã chạy cho câu này")[1]
