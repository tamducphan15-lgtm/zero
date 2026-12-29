"""Linh vật và văn phòng 3D: nét mặt theo việc thật, mỗi bộ não kín, việc của người khác không lộ nội dung."""
import json
import re
import time
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, luot
from zero.mang import cong_su, giao_dien

GOC = Path(__file__).parent.parent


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


def test_ban_da_chon_hien_o_moi_noi_doi_bang_loi_cung_duoc(p, tam):  # noqa: F811
    """Đổi loài, màu, đồ đeo, ảnh ở Cài đặt hay bằng một câu nói thì thẻ cạnh tên mình đổi ngay, không tải lại trang; ẩn linh vật nó vẫn giữ hình đã chọn."""
    trung = p.locator(".nut-nguoi .trung-phang")
    try:
        expect(trung).to_have_attribute("data-loai", "ga")  # chưa chọn gì
        p.evaluate("window.chuaTaiLai = true")
        p.locator(".nut-nguoi").click()
        p.locator(".menu-nguoi").get_by_role("link", name="Đổi linh vật").click()
        expect(p.locator("#linh-vat")).to_be_in_viewport()
        def chon(nhom, ten):
            p.locator("#linh-vat").get_by_role("button", name=nhom, exact=True).click()
            p.locator("#linh-vat").get_by_role("group", name=nhom, exact=True).get_by_text(ten, exact=True).click()
        chon("Là ai", "Cú")
        chon("Màu", "Xanh lá")
        chon("Đeo gì", "Kính")
        for ten in ("Mũ len", "Nón lá"):  # mũ mới thay mũ cũ, kính vẫn còn
            chon("Đeo gì", ten)
        chon("Ở cạnh", "Cà phê")
        chon("Ở cạnh", "Sách")
        chon("Vỏ trứng", "Trống đồng")
        chon("Tính nết", "Vui nhộn")
        for o, gia in {"loai": "cu", "mau": "la", "deo": "kinh,non_la", "mon": "ca_phe,sach", "vo": "trong_dong"}.items():
            expect(trung).to_have_attribute("data-" + o, gia)
        p.locator("#linh-vat").get_by_role("button", name="Nở bạn khác").click()
        expect(trung).not_to_have_attribute("data-loai", "cu")
        p.locator("#linh-vat input[type=file]").set_input_files(Path(__file__).parents[1] / "web/anh/bieu-tuong-192.png")
        expect(trung.locator(".nv-anh")).to_have_attribute("href", re.compile(r"^/api/giao-dien/anh/linh_vat\?\w+$"))
        p.locator("#linh-vat .cong-tac").click()
        expect(p.locator("#linh-vat .lv-chon")).to_have_count(1)  # ẩn linh vật rồi thì hình ở thẻ tài khoản vẫn đổi được
        expect(trung.locator(".nv-anh")).to_have_count(1)
        p.locator("#linh-vat .cong-tac").click()
        p.get_by_role("button", name="Bỏ ảnh").click()
        expect(trung.locator(".nv-anh")).to_have_count(0)
        assert p.evaluate("window.chuaTaiLai")
        tam.hoi('zero doi_giao_dien {"lv_loai": "meo", "lv_deo": "tai_nghe"}')
        assert {"lv_loai": "meo", "lv_deo": "tai_nghe"}.items() <= tam.goi("GET", "/api/giao-dien").items()
    finally:
        tam.goi("DELETE", "/api/giao-dien/anh/linh_vat")
        tam.goi("PATCH", "/api/giao-dien", **dict.fromkeys(("lv", "lv_loai", "lv_mau", "lv_deo", "lv_mon", "lv_vo", "lv_tinh"), ""))


def test_nguoi_moi_thi_logo_no_ra_ban_rieng_va_doi_duoc_ngay(trinh_duyet, dia_chi, tam):  # noqa: F811
    ten = "Mới " + kho.ma_moi()
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao=ten)
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 800}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": ten, "mat_khau": "mat khau"})
    g = x.new_page()
    g.goto("/")
    o = g.get_by_role("region", name="Zero vừa nở")
    cu = o.locator(".trung-phang").first.get_attribute("data-loai")
    expect(g.locator(".nut-nguoi .trung-phang")).to_have_attribute("data-loai", cu)
    o.get_by_role("button", name="Nở bạn khác").click()
    expect(o.locator(".trung-phang").first).not_to_have_attribute("data-loai", cu)
    o.get_by_label("Năm sinh").fill("1986")
    expect(o.locator(".trung-phang").first).to_have_attribute("data-loai", "ho")
    expect(o.get_by_role("status")).to_contain_text("Tuổi Dần")
    o.get_by_label("Công việc").select_option(label="Y tế, sức khoẻ")
    expect(o.locator(".trung-phang").first).to_have_attribute("data-mon", "ong_nghe")
    moi = o.locator(".trung-phang").first.get_attribute("data-loai")
    expect(g.locator(".nut-nguoi .trung-phang")).to_have_attribute("data-loai", moi)
    g.reload()
    expect(g.locator(".nut-nguoi .trung-phang")).to_have_attribute("data-loai", moi)  # mở lại vẫn là bạn đó
    x.close()


def test_moi_hinh_trang_co_the_goi_deu_co_that():
    """Thiếu một tấm là có người thấy ô trống đúng lúc Zero gặp lỗi."""
    chu, hinh = (GOC / "web/js/linh-vat/nhan-vat.js").read_text("utf-8"), GOC / "web/anh/nv"
    bang = lambda ten: re.findall(r"(\w+):", re.search(rf"export const {ten} = {{(.*?)}};", chu)[1])  # noqa: E731
    tam = re.findall(r'"(\w+)"', re.search(r"export const TAM = \[(.*?)\]", chu)[1])
    can = {f"{l}-{m}-{t}" for l in bang("LOAI") for m in bang("MAU") for t in [*tam, "chop"]} | {f"{l}-{d}-{t}" for l in bang("LOAI") for d in bang("DO") if d != "khong" for t in tam} \
        | {f"vo-{v}-{t}" for v in bang("VO") if v != "tron" for t in tam} | {f"mon-{m}" for m in bang("MON") if m != "khong"}
    assert len(can) == 2450 and not can - {p.stem for p in hinh.glob("*.webp")}
    for ten, muc in {"LOAI": "lv_loai", "MAU": "lv_mau", "DO": "lv_deo", "MON": "lv_mon", "VO": "lv_vo", "TINH": "lv_tinh"}.items():
        assert set(bang(ten)) == set(giao_dien.MUC[muc][1])
    assert set(re.findall(r"(\w+): \[\"", re.search(r"export const NGHE = {(.*?)\n};", chu, re.S)[1])) == set(giao_dien.MUC["nghe"][1])


def test_chuyen_gia_mang_do_nghe_cua_minh(p):  # noqa: F811
    assert p.evaluate("""import("/web/js/linh-vat/nhan-vat.js").then((m) => ["Kế toán", "Bác sĩ Lan", "Trợ lý chăm khách", "Chưa rõ nghề"].map((t) => m.theoTen(t).mon || ""))""") == ["may_tinh,ca_phe", "ong_nghe", "lap_top", ""]


def test_noi_deo_nhieu_thu_thi_deo_du_ca(tam):
    try:
        tam.hoi('zero doi_giao_dien {"lv_deo": "kinh, mu, non_la, hoa", "lv_mon": "sach,ca_phe,bong"}')
        assert {"lv_deo": "kinh,non_la,hoa", "lv_mon": "ca_phe,bong"}.items() <= tam.goi("GET", "/api/giao-dien").items()
        assert tam.http.patch("/api/giao-dien", json={"lv_deo": "kinh,ao_mua"}).status_code == 400
        tam.goi("PATCH", "/api/giao-dien", lv_deo="khong")
        assert tam.goi("GET", "/api/giao-dien")["lv_deo"] == "khong"
    finally:
        tam.goi("PATCH", "/api/giao-dien", lv_deo="", lv_mon="")


def test_tinh_net_vao_loi_dan_con_ky_niem_dem_dung(tam):
    ma = tam.goi("GET", "/api/toi")["nguoi"]
    try:
        tam.goi("PATCH", "/api/giao-dien", lv_tinh="nghich")
        assert "tinh nghịch" in giao_dien.loi_dan("", ma) and "không đùa" in giao_dien.loi_dan("", ma)
        cu = tam.goi("GET", "/api/linh-vat/ky-niem")
        tam.hoi("noi Xong.")
        assert tam.goi("GET", "/api/linh-vat/ky-niem") == {"ngay": 0, "viec": cu["viec"] + 1}
    finally:
        tam.goi("PATCH", "/api/giao-dien", lv_tinh="")
    assert "Tính nết" not in giao_dien.loi_dan("", ma)
