"""Giao diện riêng từng người: chọn ở Cài đặt, đổi bằng lời trong chat, ảnh riêng, và điều Zero biết khi trả lời."""
import json

import pytest

DUONG = "/api/giao-dien"
ANH = b"\x89PNG\r\n\x1a\n" + b"0" * 40


@pytest.fixture(autouse=True)
def sach(tam, nhi):
    for k in (tam, nhi):
        k.goi("PATCH", DUONG, **{t: "" for t in k.goi("GET", DUONG) if t != "anh"})
        k.goi("DELETE", DUONG + "/anh/logo")


def doi(**moi) -> str:
    return "zero doi_giao_dien " + json.dumps(moi, ensure_ascii=False)


def test_moi_nguoi_mot_bo_lua_chon(tam, nhi):
    assert tam.goi("PATCH", DUONG, mau="la", co="lon") == {"mau": "la", "co": "lon", "anh": {}}
    assert nhi.goi("GET", DUONG) == {"anh": {}}
    assert tam.goi("PATCH", DUONG, mau="") == {"co": "lon", "anh": {}}  # trống là về như ban đầu


def test_lua_chon_khong_co_thi_noi_dang_co_gi_va_khong_ghi_nua_chung(tam):
    loi = tam.goi("PATCH", DUONG, ma=400, co="lon", mau="tím than")["loi"]
    assert "Màu nhấn không có lựa chọn tím than" in loi and "xanh" not in tam.goi("GET", DUONG) and "bien" in loi
    assert tam.goi("GET", DUONG) == {"anh": {}}


def test_doi_bang_loi_thi_trang_thay_ngay_va_tra_lai_duoc(tam, nhi):
    tam.goi("PATCH", DUONG, mau="bien")
    ht, ma = tam.gui(doi(mau="hong", tong="sang"))
    sk = tam.nghe(ma)
    the = next(s["du"] for s in sk if s["kieu"] == "mang" and s["ten"] == "giao_dien")
    assert the == {"cu": {"mau": "bien", "tong": ""}, "moi": {"mau": "hong", "tong": "sang", "anh": {}}}
    assert "màu nhấn hồng (trước là xanh biển)" in sk[-1]["tin"]["chu"]
    assert sk[-1]["tin"]["mang"]["giao_dien"] == the and nhi.goi("GET", DUONG) == {"anh": {}}


def test_ten_tien_mui_gio_di_vao_loi_dan(tam, nhi):
    tam.goi("PATCH", DUONG, ten="  Bông   Gòn ", tien="JPY", mui_gio="Asia/Tokyo")
    chu = tam.hoi("loi dan")["chu"]
    assert "Tâm đặt tên cho bạn là Bông Gòn." in chu and "yên Nhật" in chu and "Asia/Tokyo" in chu
    assert "Cách hiển thị" not in nhi.hoi("loi dan")["chu"]


def test_trang_gui_kem_gio_o_mui_gio_da_chon(tam):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    ma = tam.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu="nhac lai", tep=[], trang={"gio_noi_o": "09:12 thứ Năm, 24/12/2026"})["tin_zero"]["ma"]
    from zero import luot
    l = luot.dang_chay.get(ma) or luot.vua_xong[ma]
    assert "[Ở chỗ Tâm đang là 09:12 thứ Năm, 24/12/2026]" in l.kem
    tam.nghe(ma)


def test_anh_rieng_cua_ai_nguoi_do_thay(tam, nhi):
    def gui(ten, du, ma=200):
        tra = tam.http.post(DUONG + "/anh/logo", files={"tep": (ten, du)})
        assert tra.status_code == ma, tra.text
        return tra.json()
    dau = gui("logo.png", ANH)["anh"]["logo"]
    tra = tam.http.get(f"{DUONG}/anh/logo?{dau}")
    assert tra.content == ANH and tra.headers["content-type"] == "image/png"
    assert gui("logo.png", ANH + b"1")["anh"]["logo"] != dau  # đổi ảnh thì địa chỉ đổi, trình duyệt không giữ bản cũ
    assert "không phải ảnh" in gui("logo.png", b"<svg onload=x>", 400)["loi"]
    nhi.goi("GET", DUONG + "/anh/logo", ma=404)
    assert tam.goi("DELETE", DUONG + "/anh/logo") == {"anh": {}}
