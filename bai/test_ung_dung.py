"""Nối ứng dụng: API tự khai, ứng dụng nhiều việc, nối lại, kho, ứng dụng Zero tự viết, kết nối cũ."""
import json
import re

import hang_gia
import pytest
from hang_gia import dang_nhap, doc, noi
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, kho_ung_dung


@pytest.fixture(scope="module")
def hang():
    hg, may, _ = hang_gia.mo()
    yield hg
    may.should_exit = True


@pytest.fixture(autouse=True)
def _don(tam):
    yield
    for k in tam.goi("GET", "/api/ket-noi"):
        tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _so(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


# ---------- API tự khai ----------
CURL = """curl "{goc}/api-kho/v1/ton-kho?ma_hang=AO01" -H "X-Kho-Key: khoa-kho-556677"

curl -X POST {goc}/api-kho/v1/phieu -H "X-Kho-Key: khoa-kho-556677" -H "Content-Type: application/json" -d '{{"ma_hang": "AO01", "so_luong": 5}}'"""


def test_dan_tai_lieu_api_va_khoa_thi_thanh_ung_dung(tam, hang):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/api-kho/openapi.json")
    assert (k["ten"], k["kieu"], k["trang_thai"], k["can_khoa"]) == ("Kho Hoa Mai", "api", "can_khoa", ["X-Kho-Key"])
    k = tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bi_mat={"X-Kho-Key": "khoa-kho-556677"})
    assert k["trang_thai"] == "tot" and [c["hoi_truoc"] for c in k["cong_cu"]] == [False, True]
    chu = tam.hoi(f'goi mcp__kho-hoa-mai__{k["cong_cu"][0]["ten"]} {{"ma_hang": "AO01"}}')["chu"]
    assert '"con": 42' in chu.replace('"con":42', '"con": 42') and "khoa-kho-556677" not in chu and "khoa-kho-556677" not in tam.hoi("loi dan")["chu"]


def test_dan_lenh_curl_mau_kem_khoa(tam, hang):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=CURL.format(goc=hang.goc), ten="Kho")
    assert k["trang_thai"] == "tot" and len(k["cong_cu"]) == 2 and k["o_khoa"] == ["X-Kho-Key"]
    xem, tao = [c["ten"] for c in k["cong_cu"]]
    assert "42" in tam.hoi(f'goi mcp__kho__{xem} {{"ma_hang": "QU02"}}')["chu"] and hang.da_goi[-1][3] == {"ma_hang": "QU02"}
    assert "PN-1" in tam.hoi(f'goi mcp__kho__{tao} {{"ma_hang": "QU02", "so_luong": 9}}', bam=True)["chu"] and hang.da_goi[-1][3] == {"ma_hang": "QU02", "so_luong": 9}


# ---------- nhiều công cụ ----------
def test_ung_dung_hang_tram_viec_khong_lam_phinh_loi_dan(tam, hang):
    truoc = len(tam.hoi("loi dan")["chu"])
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/nhieu/mcp", ten="ERP")
    assert len(k["cong_cu"]) == 220
    dan = tam.hoi("loi dan")["chu"]
    assert len(dan) - truoc < 900 and "220 việc" in dan and "invoice" in dan and "list_invoice" not in dan
    assert "list_invoice" in tam.hoi('goi mcp__erp__tim_viec {"tu_khoa": "invoice list"}')["chu"].split("\n- ")[0]
    tin = tam.hoi('goi mcp__erp__lam_viec {"viec": "list_invoice", "tham_so": {"limit": 5}}')
    assert "đã chạy list_invoice" in tin["chu"] and tin["buoc"][0]["nhan"] == "ERP: List invoices with filters and paging"
    # việc nguy hiểm bên trong vẫn hỏi, thẻ nói đúng việc thật
    ht, ma = tam.gui('goi mcp__erp__lam_viec {"viec": "delete_customer", "tham_so": {"id": "K1"}}')
    the = next(s["the"] for s in tam.nghe(ma, bam=False) if s["kieu"] == "the")
    assert the["nhan"] == "ERP: Delete a customer permanently" and ("nhieu", None, "delete_customer", {"id": "K1"}) not in hang.da_goi


# ---------- sức khoẻ ----------
def test_dut_giua_chung_thi_noi_lai_mot_lan(tam, hang):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/hay-tat/mcp", ten="Kho")
    hang.da_goi.clear()
    hang.cat_ngang = 1
    assert "đã chạy doanh_thu" in tam.hoi("goi mcp__kho__doanh_thu {}")["chu"] and len(hang.da_goi) == 2
    hang.da_goi.clear()
    hang.cat_ngang = 1  # việc ghi đứt giữa chừng: có thể đã làm xong, không tự làm lại
    assert "chưa chắc đã làm xong" in tam.hoi("goi mcp__kho__xoa_don {}", bam=True)["chu"] and len(hang.da_goi) == 1
    hang.dang_tat = True
    chu = tam.hoi("goi mcp__kho__doanh_thu {}")["chu"]
    hang.dang_tat = False
    assert "Đã thử nối lại Kho mà chưa được" in chu and doc(tam, k["ma"])["trang_thai"] == "loi" and "503" in doc(tam, k["ma"])["goi_loi"]
    assert tam.goi("POST", f"/api/ket-noi/{k['ma']}/thu")["trang_thai"] == "tot"


# ---------- kho và nối từ chat ----------
def test_kho_noi_ro_cach_noi_va_nguon():
    assert len({m["ma"] for m in kho_ung_dung.KHO}) == len(kho_ung_dung.KHO)
    for m in kho_ung_dung.KHO:
        r = kho_ung_dung.ra(m["ma"])
        assert r["cach"] in ("dang_nhap", "khoa", "lenh", "ma_rieng", "khong_khoa") and m["nguon"].startswith("https://"), m["ma"]
        assert r["cach"] in ("dang_nhap", "khong_khoa") or r["lay"], m["ma"]
        assert r["cach"] not in ("khoa", "lenh") or r["khoa"], m["ma"]
        assert m.get("dung") or m["url"].startswith("https://") or m.get("lenh"), m["ma"]
    assert [kho_ung_dung.tim(t)[0]["ma"] for t in ("nối giúp tôi Notion", "google sheets", "Gmail", "facebook ads", "kiot viet", "bảng tính", "lark")] == ["notion", "google-trang-tinh", "gmail", "meta-ads", "kiotviet", "google-trang-tinh", "lark"]
    assert kho_ung_dung.tim("phần mềm lạ hoắc") == []


@pytest.mark.parametrize("dv,ten,gia,ra", [("github", "Authorization", "ghp_1", "Bearer ghp_1"), ("github", "Authorization", "Bearer ghp_1", "Bearer ghp_1"), ("pancake-pos", "X-Api-Key", "k", "k"), ("", "x", "k", "k"),
                                           ("woocommerce", "WP_API_URL", "https://shop.vn/", "https://shop.vn/wp-json/mcp/mcp-adapter-default-server"), ("woocommerce", "WP_API_URL", "shop.vn", "https://shop.vn/wp-json/mcp/mcp-adapter-default-server")])
def test_dan_khoa_tran_vao_dung_khuon_cua_hang(dv, ten, gia, ra):
    assert kho_ung_dung.boc(dv, ten, gia) == ra


def test_nho_noi_trong_chat_thi_hien_dung_the(tam, hang):
    tin = tam.hoi('zero noi_ung_dung {"ten": "Notion"}')
    assert tin["mang"]["ung_dung"] == [{"kho": "notion"}] and "Đăng nhập" in tin["chu"]
    tin = tam.hoi(f'zero noi_ung_dung {{"ten": "Phần mềm Hoa Sen", "dia_chi": "{hang.goc}/shop/mcp"}}')
    assert tin["mang"]["ung_dung"] == [{"dia_chi": hang.goc + "/shop/mcp", "ten": "Phần mềm Hoa Sen"}]
    assert "ung_dung" not in (tam.hoi('zero noi_ung_dung {"ten": "Phần mềm Hoa Sen", "dia_chi": "https://a.vn/mcp?key=abc"}').get("mang") or {})
    k = noi(tam, hang, "Shop")
    assert tam.hoi('zero noi_ung_dung {"ten": "shop"}')["mang"]["ung_dung"] == [{"ma": k["ma"]}]
    assert tam.hoi('zero noi_ung_dung {"ten": "shop", "them_tai_khoan": true}')["mang"]["ung_dung"] == [{"them": k["ma"]}]


def test_noi_tu_kho(tam, hang, monkeypatch):
    monkeypatch.setitem(kho_ung_dung.lay("notion"), "url", hang.goc + "/shop/mcp")
    k = tam.goi("POST", "/api/ung-dung/kho/notion")
    assert (k["ten"], k["dich_vu"], k["trang_thai"]) == ("Notion", "notion", "dang_nhap")
    assert tam.goi("POST", "/api/ung-dung/kho/notion")["ma"] == k["ma"]
    assert "Đã nối Notion" in dang_nhap(tam, k)
    assert any(m["ma"] == "gmail" and m["qua"] == "Composio" for m in tam.goi("GET", "/api/ung-dung/kho"))


# ---------- Zero tự viết ----------
MA = '''import os
from mcp.server.fastmcp import FastMCP
may = FastMCP("ty-gia")
@may.tool()
def xem_ty_gia(loai: str) -> str:
    """Tỷ giá hôm nay. Dùng khi hỏi tỷ giá. Không dùng khi hỏi giá vàng."""
    return f"{loai} 25.000, khoá {os.environ.get('KHOA_TY_GIA')}"
@may.tool()
def xoa_ty_gia() -> str:
    """Xoá bảng tỷ giá. Dùng khi được bảo xoá. Không dùng khi chỉ xem."""
    return "xong"
may.run()
'''


CA_TY_GIA = [{"viec": "xem_ty_gia", "tham_so": {"loai": "USD"}, "phai_co": ["USD 25.000"]}, {"viec": "xoa_ty_gia", "phai_co": []}]


def test_zero_tu_viet_ung_dung_nguoi_bam_moi_bat(tam, nhi):
    assert "Chỉ Chủ" in nhi.hoi("zero viet_ung_dung " + json.dumps({"ten": "Tỷ giá", "ma_nguon": MA}))["chu"]
    assert "sai ở dòng 1" in tam.hoi("zero viet_ung_dung " + json.dumps({"ten": "Tỷ giá", "ma_nguon": "def ("}))["chu"]
    tin = tam.hoi("zero viet_ung_dung " + json.dumps({"ten": "Tỷ giá", "ma_nguon": MA, "khoa": ["KHOA_TY_GIA"], "ca_thu": CA_TY_GIA}))
    assert "có 2 việc" in tin["chu"] and "USD 25.000" in tin["chu"] and "không chạy thử vì việc này làm đổi" in tin["chu"] and "đang TẮT" in tin["chu"]
    assert [c["dat"] for c in tin["mang"]["ca_thu"][0]["ca"]] == [True, None]
    k = tam.goi("GET", "/api/ket-noi")[0]
    assert (k["bat"], k["trang_thai"], k["can_khoa"]) == (False, "can_khoa", ["KHOA_TY_GIA"]) and tin["mang"]["ung_dung"] == [{"ma": k["ma"]}]
    assert "mcp__ty-gia" not in tam.hoi("loi dan")["chu"]
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bi_mat={"KHOA_TY_GIA": "khoa-ty-gia-1234"})
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bat=True)
    assert "EUR 25.000, khoá •••" in tam.hoi('goi mcp__ty-gia__xem_ty_gia {"loai": "EUR"}')["chu"]
    tam.hoi("zero viet_ung_dung " + json.dumps({"ten": "Tỷ giá", "khoa": ["KHOA_TY_GIA"], "ma_nguon": MA.replace("25.000", "26.000"), "ca_thu": [{"viec": "xem_ty_gia", "tham_so": {"loai": "USD"}, "phai_co": ["26.000"]}]}))
    k = tam.goi("GET", "/api/ket-noi")
    assert len(k) == 1 and not k[0]["bat"] and k[0]["trang_thai"] == "tot"  # mã mới thì phải bấm bật lại, khoá cũ vẫn giữ


def test_cong_cu_tu_viet_phai_noi_ro_luc_nao_dung_va_dung_ca_mau(tam):
    viet = lambda **a: tam.hoi("zero viet_ung_dung " + json.dumps({"ten": "Tính ship", **a}))["chu"]  # noqa: E731
    ma = MA.replace("xem_ty_gia", "tinh_ship").replace("xoa_ty_gia", "tinh_nhanh")
    ca = [{"viec": v, "tham_so": t, "phai_co": c} for v, t, c in (("tinh_ship", {"loai": "HN"}, ["hn  25.000"]), ("tinh_nhanh", {}, ["xong"]))]
    assert "chưa nói rõ lúc nào dùng" in viet(ma_nguon=ma.replace("Không dùng khi hỏi giá vàng", ""), ca_thu=ca)
    assert "Chưa có câu thử cho tinh_nhanh" in viet(ma_nguon=ma, ca_thu=ca[:1])
    assert "phải có ['30.000']" in viet(ma_nguon=ma, ca_thu=[{**ca[0], "phai_co": ["30.000"]}, ca[1]])
    assert "Sai câu thử" in viet(ma_nguon=ma, ca_thu=[{**ca[0], "phai_co": []}, ca[1]])  # không ghi phải thấy gì thì chưa kiểm được gì
    assert all(not k["bat"] for k in tam.goi("GET", "/api/ket-noi")) and "mcp__tinh-ship" not in tam.hoi("loi dan")["chu"]
    assert "Ca mẫu đúng 2 trên 2" in viet(ma_nguon=ma, ca_thu=ca)


# ---------- dữ liệu cũ ----------
def test_ket_noi_cu_van_chay(tam, hang):
    """Sổ trước bản này không giữ khuôn tham số và giờ liệt kê: lần gọi đầu tự lấy lại, không phải nối lại."""
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/hay-tat/mcp", ten="Kho")
    so = _so(tam)
    kho.ghi(so, "UPDATE cong_cu SET khuon='' WHERE ket_noi=?", k["ma"])
    kho.ghi(so, "UPDATE ket_noi SET liet_ke_luc='', muc='lam' WHERE ma=?", k["ma"])
    assert "đã chạy doanh_thu" in tam.hoi("goi mcp__kho__doanh_thu {}")["chu"]
    assert all(h["khuon"] for h in kho.doc(so, "SELECT khuon FROM cong_cu WHERE ket_noi=?", k["ma"]))


# ---------- nối xong thì làm tiếp câu đang dở ----------
@pytest.mark.parametrize("do", [True, False])
def test_noi_xong_trong_chat_thi_moi_lam_tiep_dung_mot_lan(p, tam, hang, do):  # noqa: F811
    p.locator(".soan textarea").fill("Doanh thu hôm qua của cửa hàng bao nhiêu\nzero noi_ung_dung " + json.dumps({"ten": "ERP", "dia_chi": hang.goc + "/nhieu/mcp", "viec_dang_do": do}))
    p.locator(".soan").get_by_role("button", name="Gửi", exact=True).click()
    the = p.locator(".noi-trong-chat")
    expect(the.get_by_role("button", name="Nối", exact=True)).to_be_visible()
    lam = the.get_by_role("button", name=re.compile("^Làm tiếp: Doanh thu hôm qua"))
    expect(lam).to_have_count(0)  # chưa nối thì chưa mời
    the.get_by_role("button", name="Nối", exact=True).click()
    if not do:  # họ chỉ nhờ nối thì nối xong là hết việc
        expect(the.locator("article[data-ma]")).to_be_visible()
        p.wait_for_timeout(700)
        expect(lam).to_have_count(0)
        return
    expect(lam).to_be_visible()
    ht = p.url.rsplit("/", 1)[-1]
    p2 = p.context.new_page()
    p2.goto(p.url)
    lam2 = p2.locator(".noi-trong-chat").get_by_role("button", name=re.compile("^Làm tiếp"))
    expect(lam2).to_be_visible()  # tải lại trang vẫn còn lối làm tiếp
    lam.dblclick()
    if lam2.count():
        lam2.click(timeout=3000)
    for t in (p, p2):
        expect(t.locator(".tin.zero").last).to_contain_text("2/2")
        expect(t.locator(".tin.zero").last.get_by_role("button", name="Việc khác với câu này")).to_be_visible()
        expect(t.locator(".lam-tiep")).to_have_count(0)
    c = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]
    assert len(c) == 2 and len(c[1]["ban"]) == 2
