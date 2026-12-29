"""Quay lại một cuộc: cuộc đang chạy việc dài hiện đúng chỗ đang làm trong một lần vẽ, cuộc đã mở thì hiện ngay và đứng đúng chỗ đang đọc."""
import json
import time

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401
from test_viec_dai import cau, co_buoc, doi, tien

from zero import hoi_thoai, luot, viec_dai

# Ghi lại mọi con số tiến độ, số bước, số chữ mà mắt thấy ở từng khung hình
GHI = """() => { window.__thay = []; const k = () => {
  const chat = document.querySelector(".chat");
  if (!chat?.classList.contains("dang-mo")) { const n = [document.querySelector(".viec-dai .nho")?.textContent, document.querySelectorAll(".cac-buoc .buoc").length, document.querySelector(".zero .van-ban")?.textContent.length || 0];
    if (n[0] && String(n) !== String(window.__thay.at(-1))) window.__thay.push(n); }
  requestAnimationFrame(k); }; requestAnimationFrame(k); }"""


@pytest.fixture(autouse=True)
def nhanh(monkeypatch):
    monkeypatch.setattr(viec_dai, "DOT", 4)


def sang(p, ma: str) -> None:  # noqa: F811
    p.evaluate("(m) => { location.hash = '#/tro-chuyen/' + m; }", ma)


def test_mo_lai_giua_viec_dai_la_dung_cho_dang_lam_khong_chay_lai_tu_dau(p, tam):  # noqa: F811
    khac, _ = tam.gui("noi Cuộc khác đây")
    ten = [f"quay {i}" for i in range(1, 11)] + ["quay tắt 11", "quay 12"]
    ht, ma = tam.gui(cau(ten))
    doi(lambda: tien(ma) == 10 and co_buoc(ma, "quay tắt 11"))
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác đây")
    p.evaluate(GHI)
    for _ in range(2):  # lần đầu mở, rồi sang cuộc khác và quay lại
        p.evaluate("window.__thay.length = 0")
        sang(p, ht)
        expect(p.locator(".viec-dai .nho").first).to_have_text("10 trên 12 mục")
        p.wait_for_timeout(700)
        thay = p.evaluate("window.__thay")
        assert len(thay) == 1 and thay[0][0] == "10 trên 12 mục" and thay[0][1] >= 11, thay
        sang(p, khac)
        expect(p.locator(".viec-dai")).to_have_count(0)
    sang(p, ht)
    expect(p.locator(".viec-dai .nho").first).to_have_text("10 trên 12 mục")
    p.wait_for_timeout(700)  # trang vẽ xong mới bấm, như các lượt ở trên
    p.locator(".xem-buoc").click()
    p.locator(".buoc", has_text="Ghi quay 3.txt").locator("summary").click()
    expect(p.locator(".buoc[open] .buoc-than")).to_contain_text("đã chạy Write")  # ruột của bước mở ra mới vẽ
    tam.goi("POST", f"/api/tin/{ma}/dung")
    expect(p.locator(".zero .van-ban")).to_contain_text("Xong 10 trên 12 mục.")  # vẫn nghe tiếp phần sau


def test_may_chu_gui_thang_trang_thai_hien_tai_roi_chi_ke_phan_sau(tam):
    ht, ma = tam.gui(cau([f"thẳng {i}" for i in range(1, 6)] + ["thẳng tắt 6"]))
    doi(lambda: tien(ma) == 5 and co_buoc(ma, "thẳng tắt 6"))
    t = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]
    assert t["trang_thai"] == "dang" and t["dai"]["xong"] == 5 and len([b for b in t["buoc"] if b["nhan"].startswith("Ghi thẳng")]) == 6
    tam.goi("POST", f"/api/tin/{ma}/dung")
    sau, ca = tam.nghe(ma, t["tiep"]["den"] + 1), tam.nghe(ma)
    assert sau[0]["n"] == t["tiep"]["den"] + 1 and sau == ca[-len(sau):] and len(sau) < len(ca) / 2


def test_mo_lai_luc_dang_viet_thi_chu_noi_tiep_khong_go_lai_khong_lap(p, tam, tmp_path):  # noqa: F811
    cho = tmp_path / "cho.txt"
    khac, _ = tam.gui("noi Cuộc khác đây")
    ht, ma = tam.gui(f"soan {cho.as_posix()}")
    doi(lambda: any(b["trang_thai"] == "dang" for b in tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["buoc"]))
    sang(p, ht)
    expect(p.locator(".zero .buoc.dang")).to_have_count(1)
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác đây")
    sang(p, ht)
    expect(p.locator(".zero .buoc.dang")).to_have_count(1)
    cho.write_text("x")
    expect(p.locator(".zero .van-ban")).to_have_text("Lãi 19.720 đ mỗi ly.")
    expect(p.locator(".zero .buoc")).to_have_count(1)


def test_viec_dai_thi_dong_trang_thai_va_may_doc_noi_tien_do_khong_noi_dang_nghi(p, tam):  # noqa: F811
    ht, ma = tam.gui(cau([f"tiến {i}" for i in range(1, 6)] + ["tiến tắt 6"]))
    doi(lambda: tien(ma) == 5 and co_buoc(ma, "tiến tắt 6"))
    sang(p, ht)
    expect(p.locator(".zero .pha")).to_have_text("Đang làm, xong 5 trên 6 mục")
    expect(p.locator(".chat > .an-mat[role=status]")).to_have_text("Đọc hoá đơn, xong 5 trên 6 mục")
    p.wait_for_timeout(2500)
    expect(p.locator(".chat > .an-mat[role=status]")).to_have_text("Đọc hoá đơn, xong 5 trên 6 mục")  # không đọc từng bước, không đọc đồng hồ
    tam.goi("POST", f"/api/tin/{ma}/dung")


def test_sang_trang_khac_roi_ve_cuoc_dang_chay_thi_khong_tai_lai(p, tam):  # noqa: F811
    ht, ma = tam.gui(cau([f"trang {i}" for i in range(1, 6)] + ["trang tắt 6"]))
    doi(lambda: tien(ma) == 5 and co_buoc(ma, "trang tắt 6"))
    sang(p, ht)
    expect(p.locator(".viec-dai .nho").first).to_have_text("5 trên 6 mục")
    p.evaluate("location.hash = '#/tep'")
    expect(p.locator(".dau-trang h1")).to_have_text("Tài liệu")
    hoi = []
    p.on("request", lambda r: hoi.append(r.url) if f"/hoi-thoai/{ht}" in r.url else None)
    sang(p, ht)
    expect(p.locator(".viec-dai .nho").first).to_have_text("5 trên 6 mục")
    assert hoi == []
    tam.goi("POST", f"/api/tin/{ma}/dung")
    expect(p.locator(".zero .van-ban")).to_contain_text("Xong 5 trên 6 mục.")


def test_quay_lai_cuoc_da_mo_thi_hien_ngay_dung_cho_dang_doc_roi_moi_cap_nhat(p, tam, monkeypatch):  # noqa: F811
    dai = json.dumps("\n\n".join(f"Đoạn {i} của bài khá dài để phải cuộn." for i in range(80)), ensure_ascii=False)
    ht = tam.gui("khoi " + dai)[0]
    khac, _ = tam.gui("noi Cuộc khác đây")
    doi(lambda: all(t["trang_thai"] == "xong" for m in (ht, khac) for t in tam.goi("GET", f"/api/hoi-thoai/{m}")["tin"]))
    sang(p, ht)
    expect(p.locator(".zero .van-ban")).to_contain_text("Đoạn 79")
    p.locator(".cuon").evaluate("(e) => { e.scrollTop = 500; }")
    p.wait_for_timeout(200)
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác đây")
    tam.hoi("noi Câu mới ở máy khác", ht)
    that = hoi_thoai.mo
    monkeypatch.setattr(hoi_thoai, "mo", lambda *a: (time.sleep(1.5), that(*a))[1])  # máy chủ đang bận
    t0 = time.monotonic()
    sang(p, ht)
    expect(p.locator(".zero .van-ban").first).to_contain_text("Đoạn 79")
    assert time.monotonic() - t0 < 1.2 and abs(p.locator(".cuon").evaluate("(e) => e.scrollTop") - 500) < 3
    expect(p.locator(".zero .van-ban").last).to_have_text("Câu mới ở máy khác")
    assert abs(p.locator(".cuon").evaluate("(e) => e.scrollTop") - 500) < 3


def test_qua_lai_hai_cuoc_thi_dau_trang_mang_dung_ten_cuoc_dang_mo(p, tam):  # noqa: F811
    """Nút Cất đi và Xoá nằm ngay cạnh tên này nên tên sai là cất nhầm, xoá nhầm."""
    ma = {}
    for ten in ("Sổ quầy", "Thực đơn Tết"):
        ma[ten], tin = tam.gui("noi Chào " + ten)
        tam.nghe(tin)
        tam.goi("PATCH", f"/api/hoi-thoai/{ma[ten]}", ten=ten)
    p.reload()
    for ten in ("Sổ quầy", "Thực đơn Tết", "Sổ quầy", "Thực đơn Tết"):
        sang(p, ma[ten])
        expect(p.locator(".zero .van-ban")).to_have_text("Chào " + ten)
        p.wait_for_timeout(700)  # lời gọi về muộn cũng không được đổi tên thành sai
        expect(p.locator(".ten-cuoc")).to_have_text(ten)


def test_di_roi_quay_lai_thi_the_viec_dai_ke_xong_gi_tu_luc_do(p, tam):  # noqa: F811
    khac, _ = tam.gui("noi Cuộc khác nữa đây")
    ten = [f"đi {i}" for i in range(1, 5)] + ["đi tắt 5", "đi 6", "đi 7", "đi 8"]
    ht, ma = tam.gui(cau(ten))
    doi(lambda: tien(ma) == 4 and co_buoc(ma, "đi tắt 5"))
    sang(p, ht)
    expect(p.locator(".viec-dai .nho").first).to_have_text("4 trên 8 mục")
    tu = p.locator(".dai-tu")
    p.wait_for_timeout(300)
    expect(tu).to_be_hidden()  # lần đầu thấy thẻ thì không có gì để kể
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác nữa đây")
    sang(p, ht)
    expect(p.locator(".viec-dai")).to_be_visible()
    p.wait_for_timeout(300)
    expect(tu).to_be_hidden()  # đi mà không có gì mới
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác nữa đây")
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    viec = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["dai"]["ma"]
    for so, ket in ((6, "xong"), (7, "xong"), (8, "bo")):
        viec_dai._ghi(nao, viec, so, trang_thai=ket, luc=f"2026-12-31T09:00:0{so}.000+07:00")
    luot.dang_chay[ma].dai = viec_dai._xem(nao, viec_dai._lay(nao, viec))
    sang(p, ht)
    expect(tu).to_have_text("Từ lúc anh chị đi: xong 2 mục (đi 6, đi 7), bỏ qua 1 mục.")
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác nữa đây")
    p.evaluate("(k) => { const x = JSON.parse(localStorage.getItem(k)); x.tep = x.tep.filter((t) => !t.endsWith('đi 4.txt')); localStorage.setItem(k, JSON.stringify(x)); }", f"zero.dai.{viec}")  # như thể lúc đi thì tệp này chưa ra
    sang(p, ht)
    expect(tu).to_have_text("Từ lúc anh chị đi: ra 1 tệp (đi 4.txt).")
