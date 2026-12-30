"""Quay lại một cuộc: cuộc đang chạy hiện đúng chỗ đang làm trong một lần vẽ, cuộc đã mở thì hiện ngay và đứng đúng chỗ đang đọc."""
import json
import time

from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from bai.conftest import dang_doi, doi, nhieu_buoc
from zero import hoi_thoai

# Ghi lại số bước, số chữ mà mắt thấy ở từng khung hình
GHI = """() => { window.__thay = []; const k = () => {
  const chat = document.querySelector(".chat");
  if (!chat?.classList.contains("dang-mo")) { const n = [document.querySelectorAll(".cac-buoc .buoc").length, document.querySelector(".zero .van-ban")?.textContent.length || 0];
    if (n[0] && String(n) !== String(window.__thay.at(-1))) window.__thay.push(n); }
  requestAnimationFrame(k); }; requestAnimationFrame(k); }"""


def sang(p, ma: str) -> None:  # noqa: F811
    p.evaluate("(m) => { location.hash = '#/tro-chuyen/' + m; }", ma)


def test_mo_lai_giua_luc_dang_lam_la_dung_cho_dang_lam_khong_chay_lai_tu_dau(p, tam):  # noqa: F811
    khac, _ = tam.gui("noi Cuộc khác đây")
    ht, ma = tam.gui(nhieu_buoc("quay", 10))
    doi(lambda: dang_doi(ma, 10))
    sang(p, khac)
    expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác đây")
    p.evaluate(GHI)
    for _ in range(2):  # lần đầu mở, rồi sang cuộc khác và quay lại
        p.evaluate("window.__thay.length = 0")
        sang(p, ht)
        expect(p.locator(".cac-buoc .buoc")).to_have_count(11)
        p.wait_for_timeout(700)
        thay = p.evaluate("window.__thay")
        assert len(thay) == 1 and thay[0][0] == 11, thay
        sang(p, khac)
        expect(p.locator(".zero .van-ban")).to_have_text("Cuộc khác đây")
    sang(p, ht)
    expect(p.locator(".cac-buoc .buoc")).to_have_count(11)
    p.wait_for_timeout(700)  # trang vẽ xong mới bấm, như các lượt ở trên
    p.locator(".gom summary").first.click()
    p.locator(".buoc", has_text="Ghi quay 3.txt").locator("summary").click()
    expect(p.locator(".buoc[open] .buoc-than")).to_contain_text("quay 3.txt")  # ruột của bước mở ra mới vẽ
    tam.goi("POST", f"/api/tin/{ma}/dung")
    expect(p.locator(".zero .tin-nut")).to_be_visible()  # vẫn nghe tiếp phần sau


def test_may_chu_gui_thang_trang_thai_hien_tai_roi_chi_ke_phan_sau(tam):
    ht, ma = tam.gui(nhieu_buoc("thẳng", 5))
    doi(lambda: dang_doi(ma, 5))
    t = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]
    assert t["trang_thai"] == "dang" and len([b for b in t["buoc"] if b["nhan"].startswith("Ghi thẳng")]) == 5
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


def test_sang_trang_khac_roi_ve_cuoc_dang_chay_thi_khong_tai_lai(p, tam):  # noqa: F811
    ht, ma = tam.gui(nhieu_buoc("trang", 5))
    doi(lambda: dang_doi(ma, 5))
    sang(p, ht)
    expect(p.locator(".cac-buoc .buoc")).to_have_count(6)
    p.evaluate("location.hash = '#/tep'")
    expect(p.locator(".dau-trang h1")).to_have_text("Tài liệu")
    hoi = []
    p.on("request", lambda r: hoi.append(r.url) if f"/hoi-thoai/{ht}" in r.url else None)
    sang(p, ht)
    expect(p.locator(".cac-buoc .buoc")).to_have_count(6)
    assert hoi == []
    tam.goi("POST", f"/api/tin/{ma}/dung")
    expect(p.locator(".zero .tin-nut")).to_be_visible()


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
