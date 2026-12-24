"""Linh vật và văn phòng 3D: nét mặt theo việc thật, mỗi bộ não kín, việc của người khác không lộ nội dung."""
import json
import time

import pytest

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
