"""Linh vật và văn phòng 3D: nét mặt theo việc thật, mỗi bộ não kín, việc của người khác không lộ nội dung."""
import json
import re
import time
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, luot
from zero.mang import cong_su


def doi(k, dung, duong="/api/linh-vat"):
    """Hỏi lại tới khi thấy điều cần thấy."""
    for _ in range(400):
        if dung(r := k.goi("GET", duong)):
            return r
        time.sleep(0.02)
    raise AssertionError(r)


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture
def ke_toan(nao) -> str:
    kho.ghi(nao, "DELETE FROM chuyen_gia")
    return cong_su.them(nao, "Kế toán", "Xem sổ, tính thuế.")


def ban(k, ma):
    return next(c for c in k.goi("GET", "/api/van-phong") if c["ma"] == ma)


def test_net_mat_theo_viec_that(tam, nhi):
    assert doi(tam, lambda r: not r["dang"])["trang_thai"] == "ranh"
    _, ma = tam.gui("ngu")
    r = doi(tam, lambda r: r["dang"] == 1)
    assert r["trang_thai"] in ("nghi", "lam") and nhi.goi("GET", "/api/linh-vat")["dang"] == 0
    tam.goi("POST", f"/api/tin/{ma}/dung")
    assert doi(tam, lambda r: not r["dang"])["vua"] == {"ma": ma, "trang_thai": "dung"}
    ma = tam.hoi("noi Xong rồi.")["ma"]
    assert tam.goi("GET", "/api/linh-vat")["vua"] == {"ma": ma, "trang_thai": "xong"}


def test_dang_doi_bam_the_thi_linh_vat_goi_nguoi(tam):
    _, ma = tam.gui('goi mcp__pos__xoa_don {"don": "9"}')
    r = doi(tam, lambda r: r["trang_thai"] == "can")
    assert r["buoc"] == "Đợi anh chị bấm" and r["can"] >= 1
    tam.nghe(ma, bam=True)
    assert doi(tam, lambda r: not r["dang"])["trang_thai"] == "ranh"


def test_doi_giao_dien_o_noi_khac_thi_dau_doi(tam):
    dau = tam.goi("GET", "/api/linh-vat")["dau"]
    tam.goi("PATCH", "/api/giao-dien", co="lon")
    assert tam.goi("GET", "/api/linh-vat")["dau"] != dau
    tam.goi("PATCH", "/api/giao-dien", co="")
    assert tam.goi("GET", "/api/linh-vat")["dau"] == dau


def test_van_phong_cho_thay_ai_dang_lam_viec_gi(tam, nao, ke_toan):
    assert ban(tam, ke_toan) == {"ma": ke_toan, "ten": "Kế toán", "mo_ta": "Xem sổ, tính thuế.", "anh": "", "dang": [], "gan": None, "toi": None}
    _, ma = tam.gui("zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": "Kế toán", "giao": "ngu"}]}))
    c = doi(tam, lambda ds: any(x["ma"] == ke_toan and x["dang"] for x in ds), "/api/van-phong")
    zero, kt = c[0], next(x for x in c if x["ma"] == ke_toan)
    assert zero["ma"] == "" and zero["dang"][0]["tin"] == ma and kt["dang"][0]["viec"] == "ngu"
    con = kt["dang"][0]
    assert tam.goi("GET", f"/api/hoi-thoai/{con['hoi_thoai']}")["ma"] == con["hoi_thoai"]  # bấm vào là mở được đúng phần việc đó
    tam.goi("POST", f"/api/tin/{ma}/dung")
    c = doi(tam, lambda ds: not any(x["dang"] for x in ds), "/api/van-phong")
    assert next(x for x in c if x["ma"] == ke_toan)["gan"]["trang_thai"] == "dung"


def test_zero_lam_theo_cach_cua_ai_thi_nguoi_do_cung_sang_den(tam, ke_toan):
    _, ma = tam.gui("nhieu " + json.dumps(['zero theo_chuyen_gia {"chuyen_gia": "ke toan"}', 'goi mcp__pos__xoa_don {"don": "8"}']))
    doi(tam, lambda r: r["trang_thai"] == "can")  # lượt đứng đợi bấm nên không lỡ mất
    kt = ban(tam, ke_toan)
    assert kt["dang"][0]["buoc"] == "Zero đang làm theo cách của người này" and kt["dang"][0]["tin"] == ma
    tam.nghe(ma, bam=False)
    assert not doi(tam, lambda ds: not any(x["dang"] for x in ds), "/api/van-phong")[1]["dang"]


def test_viec_cua_nguoi_khac_chi_thay_la_dang_ban(tam, nhi, nao, ke_toan):
    ma_nhi = nhi.goi("GET", "/api/toi")["nguoi"]
    assert [c["ma"] for c in nhi.goi("GET", "/api/van-phong")] == [""]  # bộ não khác thì không thấy chuyên gia của nhau
    kho.ghi("", "INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?,?,?)", ma_nhi["ma"], nao, "nguoi")
    try:
        _, ma = tam.gui("zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": "Kế toán", "giao": "ngu"}]}))
        doi(tam, lambda ds: any(x["ma"] == ke_toan and x["dang"] for x in ds), "/api/van-phong")
        r = nhi.http.get("/api/van-phong", headers={"X-Bo-Nao": nao}).json()
        assert next(x for x in r if x["ma"] == ke_toan)["dang"] == [{"trang_thai": "lam", "buoc": "", "viec": "Đang làm việc cho Tâm", "hoi_thoai": "", "tin": ""}]
        assert r[0]["dang"][0]["viec"] == "Đang làm việc cho Tâm"
        assert nhi.http.get("/api/linh-vat", headers={"X-Bo-Nao": nao}).json()["dang"] == 0
        tam.goi("POST", f"/api/tin/{ma}/dung")
        doi(tam, lambda ds: not any(x["dang"] for x in ds), "/api/van-phong")
    finally:
        kho.ghi("", "DELETE FROM vai WHERE nguoi=? AND bo_nao=?", ma_nhi["ma"], nao)


def test_trung_o_the_tai_khoan_theo_linh_vat_da_chon(p, tam):  # noqa: F811
    """Đổi dáng, kiểu, màu, ảnh ở Cài đặt thì quả trứng cạnh tên mình đổi ngay, không tải lại trang; tắt linh vật nó vẫn giữ hình đã chọn."""
    trung = p.locator(".nut-nguoi .trung-phang")
    vo, long, anh = trung.locator("path").first, trung.locator("circle").first, trung.locator("image")
    try:
        expect(long).to_have_attribute("fill", "#D97757")  # chưa chọn gì thì là màu của Zero
        mac_dinh = vo.get_attribute("d")
        p.evaluate("window.chuaTaiLai = true")
        p.locator(".nut-nguoi").click()
        p.locator(".menu-nguoi").get_by_role("link", name="Đổi hình quả trứng").click()
        expect(p.locator("#linh-vat")).to_be_in_viewport()
        expect(p.locator("#linh-vat")).to_contain_text("Quả trứng ở thẻ tài khoản")
        chon = lambda ten: p.locator("#linh-vat").get_by_text(ten, exact=True).click()  # noqa: E731
        chon("Giọt nước")
        expect(vo).not_to_have_attribute("d", mac_dinh)
        giot = vo.get_attribute("d")
        chon("Xanh lá")
        expect(long).to_have_attribute("fill", "#6FAE7F")
        chon("Đất nặn")
        expect(vo).to_have_attribute("fill", "#6FAE7F")  # cả quả một màu, không còn lòng đỏ
        chon("Tròn")
        expect(vo).not_to_have_attribute("d", giot)
        chon("Lòng đỏ")
        p.locator("#linh-vat input[type=file]").set_input_files(Path(__file__).parents[1] / "web/anh/bieu-tuong-192.png")
        expect(anh).to_have_attribute("href", re.compile(r"^/api/giao-dien/anh/linh_vat\?\w+$"))
        expect(p.locator("#linh-vat .lv-anh image")).to_have_attribute("href", anh.get_attribute("href"))  # ảnh to để xem thử, ngay cạnh nút đổi ảnh
        assert p.locator("#linh-vat .lv-anh image").bounding_box()["width"] >= 48 and anh.bounding_box()["width"] >= 18
        for dang in ("Quả trứng", "Hạt đậu", "Giọt nước", "Tròn"):  # dáng nào ảnh cũng nằm gọn trong vỏ
            chon(dang)
            expect(p.locator("#linh-vat input[name=lv_dang]:checked + span")).to_have_text(dang)
            assert p.evaluate("""() => { const s = document.querySelector('.nut-nguoi .trung-phang'), vo = s.querySelector('path'), o = s.querySelector('clipPath circle'), [x, y, r] = ['cx', 'cy', 'r'].map((k) => +o.getAttribute(k));
                return Array.from({ length: 60 }, (_, i) => { const g = i * Math.PI / 30, d = s.createSVGPoint(); d.x = x + Math.cos(g) * (r + 1); d.y = y + Math.sin(g) * (r + 1); return vo.isPointInFill(d); }).every(Boolean); }"""), dang
        p.locator("#linh-vat .cong-tac").click()
        expect(p.locator("#linh-vat .lv-chon")).to_have_count(3)  # ẩn linh vật rồi thì quả trứng ở thẻ tài khoản vẫn đổi được
        expect(anh).to_have_count(1)
        expect(long).to_have_attribute("fill", "#6FAE7F")
        p.locator("#linh-vat .cong-tac").click()
        p.get_by_role("button", name="Bỏ ảnh").click()
        expect(anh).to_have_count(0)
        assert p.evaluate("window.chuaTaiLai")
    finally:
        tam.goi("DELETE", "/api/giao-dien/anh/linh_vat")
        tam.goi("PATCH", "/api/giao-dien", **dict.fromkeys(("lv", "lv_dang", "lv_da", "lv_mau"), ""))
