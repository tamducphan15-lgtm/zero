"""Hết lượt và đợi lâu: nói đúng model nào hết, mấy giờ có lại, model nào còn dùng được. Đổi model chỉ khi người bấm, chỉ cho câu này hay việc này. Đồng hồ, trạng thái, số mục luôn đúng với điều đang xảy ra."""
import asyncio
import json
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_model import so, vet  # noqa: F401
from test_mo_lai import sang
from test_trang import p, trinh_duyet  # noqa: F401
from test_viec_dai import cau, co_buoc, doi, tien

from zero import dc_codex, dong_co, hoi_thoai, kho, luot, viec_dai
from zero.mang import model

FABLE, OPUS = "claude-fable-5-2", "claude-opus-5-6"
GIO = 5 if time.localtime().tm_hour in (1, 2) else 2  # cùng luật với `gio_co_lai` ở claude_gia.py


@pytest.fixture
def fable(so, tam):  # noqa: F811
    """Bộ não của Tâm dùng Fable, Claude giả báo Fable hết lượt tới 2 giờ sáng. Máy không có ChatGPT nào để thay."""
    (so / "codex-vao").unlink()
    dc_codex._nho.pop("vao", None)
    for m in (FABLE, OPUS):
        kho.ghi("", "INSERT OR REPLACE INTO model_do VALUES('claude', ?, 1, 1, 0, '')", m)
    tam.goi("PATCH", "/api/model/claude", model=FABLE)
    yield so
    for l in list(luot.dang_chay.values()):
        tam.goi("POST", f"/api/tin/{l.ma}/dung")
    dc_codex._nho.pop("vao", None)


def hai_gio_sang() -> datetime:
    nay = datetime.now()
    luc = nay.replace(hour=GIO, minute=0, second=0, microsecond=0)
    return luc if luc > nay - timedelta(minutes=30) else luc + timedelta(days=1)


def model_nao(khach) -> str:
    return next(m for m in khach.goi("GET", "/api/model")["may"] if m["may"] == "claude")["model"]


def tin_cuoi(khach, ht: str) -> dict:
    return khach.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]


# ---------- giờ có lượt lại ----------
@pytest.mark.parametrize("goc, dung", [
    ("You've hit your Fable limit · resets 2am. Switch to another model to continue.", "2026-12-27 02:00"), ("You've hit your limit · resets 10:30pm (Asia/Saigon)", "2026-12-26 22:30"),
    ("You've hit your limit · resets 12am", "2026-12-27 00:00"), ("You've hit your usage limit · resets Dec 28, 9am", "2026-12-28 09:00"), ("resets Jan 2 at 3pm", "2027-01-02 15:00"), ("resets Mon 9am", "2026-12-28 09:00"),
    ("You've hit your limit · resets 6:40pm", "2026-12-26 18:40"),  # vừa qua chín phút: vẫn là giờ ấy, không phải tối mai
    ("You've hit your limit", ""), ("You've hit your limit · resets soon", ""), ("resets 14pm", ""), ("resets Feb 30, 2am", "")])
def test_doc_gio_co_luot_lai_khong_ra_thi_khong_doan(goc, dung):
    luc = dong_co.gio_co_lai(goc, datetime(2026, 12, 26, 18, 49))
    assert (f"{luc:%Y-%m-%d %H:%M}" if luc else "") == dung


# ---------- hết lượt giữa câu hỏi ----------
def test_mot_model_het_thi_noi_gio_va_loi_di_khong_tu_doi_bam_thi_chi_cau_do_doi(fable, tam):
    ht, ma = tam.gui("het fable")
    tin = tam.nghe(ma)[-1]["tin"]
    assert tin["trang_thai"] == "loi" and tin["chu"] == ""  # chưa ai bấm thì không model nào khác trả lời thay
    luc = hai_gio_sang()
    assert tin["loi"].startswith(f"Fable 5.2 đã hết lượt, có lại lúc 0{GIO}:00 ngày {luc:%d/%m}.") and "hit your" not in tin["loi"]
    n = tin["mang"]["nghi_may"]
    assert datetime.fromisoformat(n["co_lai"]).replace(tzinfo=None) == luc and "hit your Fable limit" in n["goc"] and n["doi"] == {"ma": OPUS, "ten": "Opus 5.6"}
    moi = tam.goi("POST", f"/api/model/tin/{ma}", model=OPUS)["tin_zero"]["ma"]
    dap = tam.nghe(moi)[-1]["tin"]
    assert dap["trang_thai"] == "xong" and dap["chu"] == "Đã nhận: het fable"
    assert [t["vai"] for t in tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]] == ["nguoi", "zero"]  # đúng câu đó, không hỏi lại lần hai
    assert model_nao(tam) == FABLE and "Fable" in tam.hoi("het fable", ht)["loi"]  # câu sau vẫn theo model của bộ não


def test_ca_goi_het_thi_khong_moi_doi_model_va_khong_nhan_model_la(fable, tam):
    tin = tam.hoi("het luot")
    n = tin["mang"]["nghi_may"]
    assert n["ten"] == "Gói Claude" and n["doi"] is None and n["co_lai"] and "hit your" not in tin["loi"]
    tam.goi("POST", f"/api/model/tin/{tin['ma']}", 400, model="gpt-gia")


def test_co_chatgpt_du_phong_thi_van_sang_chatgpt_nhu_cu(so, tam):  # noqa: F811
    tam.goi("PATCH", "/api/model/claude", model=FABLE)
    assert tam.hoi("het fable")["chu"].startswith("*Fable 5.2 hết lượt nên câu này ChatGPT (gpt-gia) trả lời.*")


def test_trang_noi_het_luot_bang_tieng_viet_va_mot_nut_tra_loi_bang_opus(fable, tam, p):  # noqa: F811
    ht, ma = tam.gui("het fable")
    tam.nghe(ma)
    sang(p, ht)
    o = p.locator(".nghi-may")
    expect(o.locator("strong")).to_have_text(re.compile(rf"^Fable 5\.2 hết lượt tới {GIO}:00 (sáng mai|sáng nay|khuya nay)\.$"))
    expect(p.locator(".zero .bao.loi")).to_have_count(0)
    assert "hit your" not in o.inner_text()
    o.get_by_text("Xem lời Claude báo").click()
    expect(o.locator(".nghi-goc")).to_contain_text("You've hit your Fable limit")
    p.wait_for_timeout(300)
    assert tin_cuoi(tam, ht)["trang_thai"] == "loi"
    o.get_by_role("button", name="Trả lời bằng Opus 5.6").click()
    expect(p.locator(".zero .van-ban")).to_have_text("Đã nhận: het fable")
    expect(p.locator(".bong-nguoi")).to_have_count(1)
    expect(o).to_have_count(0)


# ---------- hết lượt giữa việc dài ----------
def cho_doi(ma: str) -> None:
    doi(lambda: ma in luot.dang_chay and luot.dang_chay[ma].dai and luot.dang_chay[ma].dai["nghi"])


def test_viec_dai_het_luot_thi_noi_gio_tu_lam_tiep_bam_thi_ca_viec_sang_opus(fable, tam, p, monkeypatch):  # noqa: F811
    monkeypatch.setattr(viec_dai, "DOT", 3)
    ten = [f"sổ {i}" for i in range(1, 5)] + ["sổ hết fable 5"] + [f"sổ {i}" for i in range(6, 10)]
    ht, ma = tam.gui(cau(ten))
    cho_doi(ma)
    d = tin_cuoi(tam, ht)["dai"]
    luc = hai_gio_sang()
    assert d["xong"] == 4 and d["cho"] == f"Fable 5.2 đã hết lượt, có lại lúc 0{GIO}:00 ngày {luc:%d/%m}. Zero tự làm tiếp lúc đó."
    assert timedelta(0) <= datetime.fromisoformat(d["nghi"]["tiep"]).replace(tzinfo=None) - luc < timedelta(minutes=1)
    sang(p, ht)
    o = p.locator(".viec-dai .nghi-may")
    expect(o.locator("strong")).to_contain_text(f"Fable 5.2 hết lượt tới {GIO}:00")
    expect(o).to_contain_text(f"Zero tự làm tiếp lúc {GIO}:00")
    expect(o).to_contain_text("4 mục đã xong giữ nguyên")
    expect(p.locator(".zero .pha")).to_have_text(re.compile(rf"^Đang đợi lượt, tự làm tiếp lúc {GIO}:00"))
    expect(p.locator(".dang-chay").get_by_role("button", name="Làm ngay bằng Opus 5.6")).to_be_visible()
    p.wait_for_timeout(1500)
    assert tin_cuoi(tam, ht)["dai"]["xong"] == 4  # không bấm thì không tự đổi
    o.get_by_role("button", name="Làm tiếp ngay bằng Opus 5.6").click()
    expect(p.locator(".zero .van-ban")).to_contain_text("Xong 9 trên 9 mục.")
    chay = dict(d.split("|") for d in (fable / "dai-model").read_text("utf-8").splitlines() if d.startswith("sổ "))
    assert {chay[t] for t in ten[4:]} == {OPUS} and chay["sổ 1"] == FABLE and model_nao(tam) == FABLE


def test_viec_dai_da_doi_model_thi_tat_mo_lai_hay_dung_roi_lam_tiep_van_theo(fable, tam):
    ht, ma = tam.gui(cau([f"nhớ {i}" for i in range(1, 4)] + ["nhớ hết fable 4", "nhớ tắt 5", "nhớ 6"]))
    cho_doi(ma)
    tam.goi("POST", f"/api/model/tin/{ma}", model=OPUS)
    doi(lambda: tien(ma) == 4 and co_buoc(ma, "nhớ tắt 5"))
    may = luot.dang_chay[ma].viec.get_loop()
    asyncio.run_coroutine_threadsafe(luot.dung_het(luot.BI_TAT), may).result(10)
    luot.don_sau_khi_tat()
    asyncio.run_coroutine_threadsafe(viec_dai.mo_lai(), may).result(10)
    assert luot.dang_chay[ma].vet["doi_model"]["model"] == OPUS
    tam.goi("POST", f"/api/tin/{ma}/dung")
    tin = tam.nghe(tam.goi("POST", f"/api/tin/{ma}/thu-lai")["tin_zero"]["ma"])[-1]["tin"]
    assert tin["chu"].startswith("**Xong 6 trên 6 mục.**") and vet(tam, tin)["doi_model"]["model"] == OPUS


def test_dang_doi_ma_doi_model_o_trang_model_thi_viec_dai_chay_tiep(fable, tam):
    _, ma = tam.gui(cau([f"trang {i}" for i in range(1, 5)] + ["trang hết fable 5"]))
    cho_doi(ma)
    tam.goi("PATCH", "/api/model/claude", model=OPUS)
    assert tam.nghe(ma)[-1]["tin"]["chu"].startswith("**Xong 5 trên 5 mục.**")


def test_viec_tu_chay_lai_thi_khong_ghi_dang_doi_bam_va_the_xin_doi_tu_dong(so, tam, p, monkeypatch):  # noqa: F811
    """Thẻ "Làm tiếp bằng ChatGPT?" không giữ việc lại: Claude có lượt là việc tự chạy, lúc đó màn mà ghi đang đợi bấm là sai."""
    monkeypatch.setattr(viec_dai, "NGHI", (2, 2))
    monkeypatch.setattr(viec_dai, "DOT", 3)
    ht, ma = tam.gui(cau([f"thẻ {i}" for i in range(1, 4)] + ["thẻ hết lượt 4", "thẻ 5", "thẻ 6", "thẻ tắt 7"]))
    cho_doi(ma)
    sang(p, ht)
    expect(p.locator(".the-hoi")).to_contain_text("Làm tiếp việc này bằng ChatGPT")
    expect(p.locator(".zero .pha")).to_contain_text("Đang đợi lượt")
    expect(p.locator(".zero .pha")).to_have_text("Đang làm, xong 6 trên 7 mục")
    expect(p.locator(".the-hoi")).to_have_count(0)
    assert [t["trang_thai"] for t in tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"]] == ["het_han"]
    tam.goi("POST", f"/api/tin/{ma}/dung")


# ---------- số mục ----------
def test_so_muc_tang_tung_muc_du_model_ghi_so_ca_dot_mot_lan(tam):
    sk = tam.nghe(tam.gui(cau([f"dồn {i}" for i in range(1, 11)]))[1])
    dem = [(s["dai"]["xong"], s["dai"]["ghi"]) for s in sk if s["kieu"] == "dai"]
    tong = [a + b for a, b in dem]
    assert tong == sorted(tong) and set(range(8)) <= set(tong) and tong[-1] == 10  # đợt tám mục: mỗi mục một nấc, không nhảy từ 0 lên 8
    assert {a for a, _ in dem} == {0, 8, 10}  # sổ thì vẫn chỉ tin xong_muc
    assert sk[-1]["tin"]["chu"].startswith("**Xong 10 trên 10 mục.**") and sk[-1]["tin"]["dai"]["ghi"] == 0


def test_buoc_doc_hay_buoc_ghi_khong_neu_ten_thi_khong_tinh_la_xong(tam):
    """Chưa có bằng chứng thì số đứng yên: mục "lười" không có bước ghi nào."""
    sk = tam.nghe(tam.gui(cau([f"dồn lười {i}" for i in range(1, 6)]))[1])
    assert {s["dai"]["ghi"] for s in sk if s["kieu"] == "dai"} == {0}


# ---------- đồng hồ, trạng thái ----------
def giay(chu: str) -> int:
    m = re.search(r"(?:(\d+) phút )?(\d+) giây", chu)
    return int(m[1] or 0) * 60 + int(m[2]) if m else 0


def test_di_trang_khac_roi_ve_thi_dong_ho_dung_ngay_va_chay_tiep(p, tam, tmp_path):  # noqa: F811
    ht, ma = tam.gui(f"doi tep {(tmp_path / 'cho.txt').as_posix()}")
    luc = time.time()
    sang(p, ht)
    lau = p.locator(".dang-chay .nho")
    expect(lau).to_have_text(re.compile(r"[5-9] giây"))
    p.evaluate("location.hash = '#/tep'")
    expect(p.locator(".dau-trang h1")).to_have_text("Tài liệu")
    p.wait_for_timeout(4000)
    sang(p, ht)
    expect(lau).to_be_visible()
    a = giay(lau.inner_text())
    assert abs(a - (time.time() - luc)) < 2.5, a
    p.wait_for_timeout(2500)
    assert giay(lau.inner_text()) >= a + 2
    (tmp_path / "cho.txt").write_text("x")
    expect(p.locator(".zero .van-ban")).to_contain_text("Xong.")


def test_noi_lai_roi_thi_thoi_ghi_mat_ket_noi_du_chua_co_gi_moi(p, tam, tmp_path, monkeypatch):  # noqa: F811
    that, dut = luot.nghe, asyncio.Event()

    async def nghe(*a):  # luồng đầu đứt giữa chừng, luồng nối lại thì im vì model chưa gửi gì thêm
        lan = nghe.lan = nghe.lan + 1
        if lan == 1:
            await dut.wait()
            return
        async for sk in that(*a):
            yield sk
    nghe.lan = 0
    monkeypatch.setattr(luot, "nghe", nghe)
    ht, ma = tam.gui(f"im {(tmp_path / 'cho.txt').as_posix()}")
    sang(p, ht)
    expect(p.locator(".zero .pha")).to_have_text("Zero đang nghĩ")
    p.evaluate("""() => { window.__pha = []; new MutationObserver(() => window.__pha.push(document.querySelector(".zero .pha")?.textContent)).observe(document.querySelector(".chat"), { subtree: true, childList: true, characterData: true }); }""")
    luot.dang_chay[ma].vong.call_soon_threadsafe(dut.set)
    p.wait_for_function("window.__pha.includes('Mất kết nối, đang nối lại')")
    expect(p.locator(".zero .pha")).to_have_text("Zero đang nghĩ", timeout=4000)
    (tmp_path / "cho.txt").write_text("x")
    expect(p.locator(".zero .van-ban")).to_have_text("Xong sau lúc im.")


# ---------- đợi lâu ----------
@pytest.mark.parametrize("lenh, noi", [("im", "Đã hỏi mà Claude chưa đáp gì, có thể bên đó đang chậm."), ("nghi", "Claude vẫn đang nghĩ, chưa viết ra chữ nào."), ("goi-lai", "Máy chủ Claude đang bận, Zero tự gọi lại lần 3 trên 10.")])
def test_qua_mot_phut_thi_noi_dung_dieu_dang_xay_ra_kem_nut_dung(p, tam, tmp_path, monkeypatch, lenh, noi):  # noqa: F811
    monkeypatch.setattr("zero.dich_nghi.NguoiDich.bat_dau", lambda *a: None)  # chưa có dòng nghĩ nào hiện ra
    monkeypatch.setattr(luot.Luot, "nghi_ra", lambda *a: None)
    p.clock.install()
    ht, ma = tam.gui(f"{lenh} {(tmp_path / 'cho.txt').as_posix()}")
    p.goto(f"/#/tro-chuyen/{ht}")
    p.reload()
    expect(p.locator(".zero .pha")).to_be_visible()
    cau_ = p.locator(".cau-lau")
    if lenh != "goi-lai":
        p.clock.fast_forward(15_000)
        expect(cau_).to_contain_text("Câu này cần nghĩ kỹ")
        expect(cau_.get_by_role("button", name="Dừng")).to_be_hidden()
    p.clock.fast_forward(60_000)
    expect(cau_).to_contain_text(noi)
    expect(cau_).not_to_contain_text("cần nghĩ kỹ")
    expect(p.locator(".dang-chay .nho")).to_contain_text("1 phút")
    cau_.get_by_role("button", name="Dừng").click()
    expect(p.locator(".zero")).to_contain_text("Đã dừng theo yêu cầu.")


def test_xep_hang_sau_cau_dang_chay_o_noi_khac_thi_noi_la_dang_xep_hang(p, tam, tmp_path):  # noqa: F811
    cho = (tmp_path / "cho.txt").as_posix()
    ht, _ = tam.gui(f"im {cho}")
    _, sau = tam.gui("noi Câu sau", ht)
    assert tin_cuoi(tam, ht)["mang"]["cho"]["vi"] == "hang"
    (tmp_path / "cho.txt").write_text("x")
    tin = tam.nghe(sau)[-1]["tin"]
    assert tin["chu"] == "Câu sau" and "cho" not in tin["mang"]


# ---------- quay lại cuộc đang chạy ----------
def test_quay_lai_cuoc_dang_nap_thi_hien_ngay_khung_cu_so_khong_lui(p, tam, monkeypatch):  # noqa: F811
    monkeypatch.setattr(viec_dai, "DOT", 4)
    khac, _ = tam.gui("noi Cuộc khác đây")
    ht, ma = tam.gui(cau([f"về {i}" for i in range(1, 6)] + ["về tắt 6"]))
    doi(lambda: tien(ma) == 5 and co_buoc(ma, "về tắt 6"))
    sang(p, ht)
    dem = p.locator(".viec-dai .nho").first
    expect(dem).to_have_text("5 trên 6 mục")
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác đây")
    that = hoi_thoai.mo
    monkeypatch.setattr(hoi_thoai, "mo", lambda *a: (time.sleep(1.5), that(*a))[1])  # máy chủ trả lời chậm
    p.evaluate("""() => { window.__khung = []; const k = () => { const c = document.querySelector(".chat"), d = c?.querySelector(".viec-dai .nho");
        window.__khung.push(c.classList.contains("dang-mo") ? "trống" : d?.textContent || (c.querySelector(".tin") ? "cuộc khác" : "trống")); requestAnimationFrame(k); }; requestAnimationFrame(k); }""")
    t0 = time.monotonic()
    sang(p, ht)
    expect(dem).to_have_text("5 trên 6 mục", timeout=1200)
    assert time.monotonic() - t0 < 1.2
    expect(p.get_by_role("button", name="Dừng", exact=True).last).to_be_visible()
    p.wait_for_timeout(2200)
    assert set(p.evaluate("window.__khung")) <= {"cuộc khác", "5 trên 6 mục"}
    tam.goi("POST", f"/api/tin/{ma}/dung")
    expect(p.locator(".zero .van-ban")).to_contain_text("Xong 5 trên 6 mục.")  # khung mới vẫn theo tiếp luồng


# ---------- bài soạn hộ ----------
def test_bai_soan_ho_xuong_dong_du_chu_con_ma_thi_giu_khuon(p, tam):  # noqa: F811
    dai = "Cà phê ủ lạnh 16 giờ, lọc qua giấy hai lần cho trong, thêm si rô cam và hai lát cam vàng. Đó là Cold brew cam, món mới của tiệm mình từ Chủ nhật này."
    ht, ma = tam.gui("khoi " + json.dumps(f"Bài để chép:\n\n```\n{dai}\n\nMở 6 giờ 30.\n```\n\n```python\nx = '{dai}'\n```\n\n```\n├── a    b\n```", ensure_ascii=False))
    tam.nghe(ma)
    p.set_viewport_size({"width": 390, "height": 844})
    sang(p, ht)
    khoi = p.locator(".khoi-ma pre")
    expect(khoi).to_have_count(3)
    tran, phong = [khoi.nth(i).evaluate("(e) => e.scrollWidth > e.clientWidth + 1") for i in range(2)], [khoi.nth(i).locator("code").evaluate("(e) => getComputedStyle(e).fontFamily") for i in range(3)]
    assert tran == [False, True] and phong[0] == p.locator(".zero .van-ban > p").first.evaluate("(e) => getComputedStyle(e).fontFamily") and phong[1] == phong[2] != phong[0]


# ---------- nút cộng: ứng dụng ----------
def test_nut_cong_thay_ung_dung_da_noi_bam_thi_chen_ten_khong_gui(p, tam):  # noqa: F811
    cong, o = p.get_by_role("button", name="Thêm tệp"), p.locator(".soan textarea")
    bang = p.get_by_role("menu", name="Ứng dụng đã nối")

    def mo():
        cong.click()
        p.get_by_role("menuitem", name="Ứng dụng").click()
    mo()
    expect(bang).to_contain_text("Chưa nối ứng dụng nào")
    p.keyboard.press("Escape")
    b = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    try:
        k = tam.goi("POST", "/api/ket-noi", dan_vao=f'"{sys.executable}" "{Path(__file__).with_name("may_mcp.py")}"', ten="KiotViet")
        k = k[0] if isinstance(k, list) else k
        kho.them(b, "ket_noi", **{**kho.mot(b, "SELECT * FROM ket_noi WHERE ma=?", k["ma"]), "ma": "gmailthu", "ten": "Gmail", "trang_thai": "dang_nhap", "dich_vu": "gmail"})
        o.fill("Xem doanh thu ở giúp anh")
        o.evaluate("(e) => e.setSelectionRange(16, 16)")
        mo()
        dong = bang.locator(".bang-ud-dong")
        expect(dong).to_have_count(2)
        expect(dong.nth(0)).to_contain_text("KiotViet")
        expect(dong.nth(0)).to_contain_text("Đang chạy")
        expect(dong.nth(1)).to_contain_text("Gmail")
        expect(dong.nth(1)).to_contain_text("Cần đăng nhập")
        expect(dong.nth(1).locator(".hinh-ud.co-logo img")).to_have_count(1)
        expect(bang.get_by_role("menuitem").last).to_have_text("Nối thêm ứng dụng")
        dong.nth(0).get_by_role("menuitem", name="KiotViet").click()
        expect(o).to_have_value("Xem doanh thu ở KiotViet giúp anh")
        expect(o).to_be_focused()
        expect(p.locator(".tin")).to_have_count(0)
        mo()
        bang.get_by_role("menuitem", name="Nối thêm ứng dụng").click()
        expect(p.locator(".dau-trang h1")).to_have_text("Ứng dụng")
    finally:
        kho.ghi(b, "DELETE FROM ket_noi")
