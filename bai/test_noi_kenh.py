"""Nối fanpage, Instagram, WhatsApp, Zalo OA bằng nút: chọn nhiều Trang một lượt, bảng kiểm nói đúng chỗ hỏng, Zero tự khai địa chỉ và không giành của chương trình khác."""
import json
from urllib.parse import parse_qs, urlsplit

import kenh_gia
import pytest
from test_khach import NGOAI, cuoc, doi, ds, gui, hang, nao, noi  # noqa: F401

from zero import duong, khoa, kho
from zero.mang import khach

MIEN = "zero.maylan.vn"


@pytest.fixture(autouse=True)
def mien(monkeypatch, tam, hang, nao):  # noqa: F811
    monkeypatch.setitem(duong.NGOAI, MIEN, ("mien", f"https://{MIEN}"))
    hang.khai.clear()
    hang.gan.clear()
    hang.token_hong, hang.goi_oa = False, "Tăng trưởng"
    yield
    for k in tam.goi("GET", "/api/khach/kenh")["ds"]:
        tam.goi("DELETE", f"/api/khach/kenh/{k['ma']}")
    kho.ghi(nao, "DELETE FROM kh_ung")


def ban(k: dict, tin: tuple[bytes, dict], ma: int = 200):
    """Hãng gọi vào địa chỉ ở tên miền. Tên miền giả nên gõ thẳng cửa Zero, tên máy vẫn là tên miền."""
    from zero import luot
    tho, dau = tin
    r = NGOAI.post(f"http://127.0.0.1:{luot.cong}{urlsplit(k['dia_chi']).path}", content=tho, headers={"Host": MIEN, **dau})
    assert r.status_code == ma, r.text


def ve(tam, dia: str, hang_: str, **ts):  # noqa: F811
    """Trình duyệt quay về từ trang của hãng: ở tên miền, chưa đăng nhập Zero."""
    return NGOAI.get(f"{str(tam.http.base_url).rstrip('/')}/s/ve/{hang_}", params=ts, headers={"Host": MIEN})


def dang_nhap_fb(tam, code: str = "ma-dung", **mo) -> dict:  # noqa: F811
    tam.goi("PUT", "/api/khach/noi/meta", app="77", bi_mat_app="app-mat")
    q = parse_qs(urlsplit(tam.goi("POST", "/api/khach/noi/meta/mo", **mo)["url"]).query)
    ve(tam, "", "meta", state=q["state"][0], code=code)
    return q


def kenh_ten(tam, ten: str) -> dict:  # noqa: F811
    return next(k for k in tam.goi("GET", "/api/khach/kenh")["ds"] if k["ten"] == ten)


def bang(tam, k: dict) -> dict:  # noqa: F811
    r = tam.goi("GET", f"/api/khach/kenh/{k['ma']}/soat")
    return r | {"dong": {d["ten"]: d for d in r["dong"]}}


def test_dang_nhap_facebook_chon_nhieu_trang_zero_tu_khai_dia_chi(tam, hang):  # noqa: F811
    q = dang_nhap_fb(tam)
    assert q["redirect_uri"] == [f"https://{MIEN}/s/ve/meta"] and "pages_messaging" in q["scope"][0] and "instagram" not in q["scope"][0]
    x = tam.goi("GET", "/api/khach/noi/meta")
    assert [t["ten"] for t in x["trang"]] == ["Tiệm May Lan", "May Lan Quận 3", "Lan Kids"]  # hai trang kết quả của Meta, đọc đủ
    assert "EAA" not in json.dumps(x) and "app-mat" not in json.dumps(x)  # mã không ra trình duyệt
    ra = tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101", "202"])
    assert [r["loi"] for r in ra] == ["", ""]
    a, b = kenh_ten(tam, "Tiệm May Lan"), kenh_ten(tam, "May Lan Quận 3")
    assert hang.khai["page"]["callback_url"] == a["dia_chi"] == b["dia_chi"] and "messages" in hang.gan["101"] and "feed" in hang.gan["202"]
    ban(a, hang.tin_messenger("k1", "hỏi áo ở tiệm chính", trang="101"))
    ban(a, hang.tin_messenger("k1", "hỏi áo ở quận ba", trang="202"))
    assert cuoc(tam, "tiệm chính")["kenh"] == a["ma"] and cuoc(tam, "quận ba")["kenh"] == b["ma"]
    tam.goi("DELETE", f"/api/khach/kenh/{a['ma']}")  # gỡ Trang này thì Trang kia vẫn nhận được tin
    ban(b, hang.tin_messenger("k2", "còn áo dài lụa không", trang="202"))
    assert cuoc(tam, "áo dài lụa")["kenh"] == b["ma"]


def test_ma_dang_nhap_dung_mot_lan_sai_thi_noi_ro_va_khong_noi_gi(tam, hang):  # noqa: F811
    q = dang_nhap_fb(tam, code="ma-sai")
    assert "Meta không nhận" in tam.goi("GET", "/api/khach/noi/meta")["loi"]
    for state in (q["state"][0], "tu-bia-ra"):
        assert "đã cũ hoặc không phải do Zero mở" in ve(tam, "", "meta", state=state, code="ma-dung").text
    tam.goi("POST", "/api/khach/noi/meta/chon", 409, messenger=["101"])
    q = parse_qs(urlsplit(tam.goi("POST", "/api/khach/noi/meta/mo")["url"]).query)
    ve(tam, "", "meta", state=q["state"][0], error="access_denied")
    assert "từ chối" in tam.goi("GET", "/api/khach/noi/meta")["loi"] and not tam.goi("GET", "/api/khach/kenh")["ds"]
    tam.goi("PUT", "/api/khach/noi/meta", 400, app="77", bi_mat_app="sai")


def test_nguoi_khac_khong_thay_trang_cua_nguoi_dang_noi_va_nhan_vien_khong_noi_duoc(tam, nhi, hang):  # noqa: F811
    dang_nhap_fb(tam)
    assert nhi.goi("GET", "/api/khach/noi/meta")["trang"] == []
    nhi.goi("POST", "/api/khach/noi/meta/chon", 409, messenger=["101"])


def test_bang_kiem_messenger_noi_dung_cho_hong_va_sua_giup(tam, hang):  # noqa: F811
    dang_nhap_fb(tam)
    tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101"])
    k = kenh_ten(tam, "Tiệm May Lan")
    b = bang(tam, k)
    assert all(b["dong"][t]["dat"] for t in ("Zero có tên miền riêng", "Mã truy cập còn dùng được", "Quyền nhắn tin", "Quyền bình luận", "Meta gửi tin về Zero", "Trang đã gắn với ứng dụng"))
    assert b["dong"]["Bot của Meta đã tắt"]["dat"] is None and "Meta Business Agent" in b["dong"]["Bot của Meta đã tắt"]["sua"]
    tam.goi("PATCH", f"/api/khach/kenh/{k['ma']}", dat={"mba_tat": True})  # chủ tiệm bấm Đã tắt rồi
    assert bang(tam, k)["dong"]["Bot của Meta đã tắt"]["dat"]
    assert b["dong"]["Khách lạ nhắn được"]["dat"] is None and "App Review" in b["dong"]["Khách lạ nhắn được"]["sua"] and not b["sua_giup"]
    hang.duyet.add("pages_messaging")
    assert bang(tam, k)["dong"]["Khách lạ nhắn được"]["dat"]
    hang.khai.clear()
    hang.gan.clear()
    hang.quyen.discard("pages_messaging")
    b = bang(tam, k)
    assert b["sua_giup"] and b["dong"]["Meta gửi tin về Zero"]["dat"] is False and b["dong"]["Trang đã gắn với ứng dụng"]["dat"] is False and "pages_messaging" in b["dong"]["Quyền nhắn tin"]["sua"]
    hang.quyen.add("pages_messaging")
    r = tam.goi("POST", f"/api/khach/kenh/{k['ma']}/soat")
    assert not r["sua_giup"] and hang.khai["page"]["callback_url"] == k["dia_chi"]
    hang.token_hong = True
    assert bang(tam, k)["dong"]["Mã truy cập còn dùng được"]["dat"] is False
    hang.duyet.clear()


def test_mat_quyen_giua_chung_thi_the_kenh_bao_hong_toi_khi_dang_nhap_lai(tam, hang, nao):  # noqa: F811
    dang_nhap_fb(tam)
    tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101"])
    k = kenh_ten(tam, "Tiệm May Lan")
    ban(k, hang.tin_messenger("mq1", "Còn khăn len không"))
    c = cuoc(tam, "khăn len")
    hang.token_hong = True
    assert gui(tam, c, "Dạ còn")["trang_thai"] == "hong"
    ban(k, hang.tin_messenger("mq1", "Shop ơi"))  # tin khách vẫn về, nhưng kênh chưa khỏi
    doi(lambda: len(tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")["tin"]) == 3)
    x = kenh_ten(tam, "Tiệm May Lan")
    assert x["trang_thai"] == "loi" and "Đăng nhập lại" in x["cach_sua"]
    assert any("không gửi được cho khách" in d["tieu_de"] for d in kho.doc(nao, "SELECT tieu_de FROM bao"))
    hang.token_hong = False
    dang_nhap_fb(tam)
    tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101"])
    assert kenh_ten(tam, "Tiệm May Lan")["trang_thai"] == "tot" and gui(tam, c, "Dạ còn ạ")["trang_thai"] == "xong"


def test_ung_dung_meta_dang_gui_cho_chuong_trinh_khac_thi_khong_tu_gianh(tam, hang):  # noqa: F811
    hang.khai["page"] = {"object": "page", "callback_url": "https://javis.maylan.vn/messenger/webhook", "active": True, "fields": [{"name": "messages"}]}
    dang_nhap_fb(tam)
    r = tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101"])[0]
    assert "javis.maylan.vn" in r["loi"] and hang.khai["page"]["callback_url"].startswith("https://javis")
    k = kenh_ten(tam, "Tiệm May Lan")
    assert bang(tam, k)["gianh"] and not bang(tam, k)["sua_giup"]
    tam.goi("POST", f"/api/khach/kenh/{k['ma']}/soat", gianh=True)
    assert hang.khai["page"]["callback_url"] == k["dia_chi"] and kenh_ten(tam, "Tiệm May Lan")["trang_thai"] == "tot"


def test_ten_mien_bat_sau_hay_doi_thi_zero_tu_khai_lai(tam, hang, monkeypatch):  # noqa: F811
    monkeypatch.delitem(duong.NGOAI, MIEN)
    k = noi(tam, "messenger", trang="101", token="EAA-dung", bi_mat_app="app-mat")
    assert not k["ngoai_duoc"] and "page" not in hang.khai
    monkeypatch.setattr(khach, "NHIP_SOAT", 0.05)
    monkeypatch.setitem(duong.NGOAI, "moi.maylan.vn", ("mien", "https://moi.maylan.vn"))
    assert doi(lambda: hang.khai.get("page"))["callback_url"].startswith("https://moi.maylan.vn/su-kien/")


def test_instagram_tin_rieng_binh_luan_va_nhan_rieng(tam, hang):  # noqa: F811
    dang_nhap_fb(tam, instagram=True)
    ra = tam.goi("POST", "/api/khach/noi/meta/chon", instagram=["101", "303"])
    assert ra[0]["ten"] == "@tiemmaylan" and "chưa nối với tài khoản Instagram" in ra[1]["loi"]
    k = kenh_ten(tam, "@tiemmaylan")
    assert hang.khai["instagram"]["callback_url"] == k["dia_chi"]
    ban(k, hang.tin_instagram("ig-mai", "Áo len này còn không"))
    c = cuoc(tam, "Áo len này")
    assert c["ten_kenh"] == "@tiemmaylan" and "24 giờ" in c["luat"]
    gui(tam, c, "Dạ còn ạ")
    assert hang.gui[-1]["toi"] == "ig-mai" and hang.gui[-1]["duong"] == "101/messages"
    ban(k, hang.tin_instagram("ig-mai", "Giá sao shop", bl="bl77"))
    c = cuoc(tam, "Giá sao shop")
    assert c["kieu"] == "binh_luan" and c["ten"] == "@maitran" and "Nhắn riêng được một tin" in c["luat"]
    gui(tam, c, "Dạ em nhắn riêng ạ")
    assert hang.gui[-1]["duong"] == "bl77/replies"
    tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/nhan-rieng", chu="Dạ 250.000đ ạ")
    assert hang.gui[-1]["toi"] == "bl77" and hang.gui[-1]["duong"] == "101/messages"
    ban(k, (b"{}", {"X-Hub-Signature-256": "sha256=sai"}), 401)


def test_whatsapp_nhan_va_tra_loi_ca_anh(tam, hang, nao):  # noqa: F811
    k = noi(tam, "whatsapp", so="9001", waba="8001", token="EAA-dung", app="77", bi_mat_app="app-mat")
    assert k["ten"] == "Tiệm May Lan +84 90 000 0001" and hang.khai["whatsapp_business_account"]["callback_url"] == k["dia_chi"]
    assert "không phải của WhatsApp" in noi(tam, "whatsapp", 400, so="1", waba="8001", token="EAA-dung", app="77", bi_mat_app="app-mat")["loi"]
    ban(k, hang.tin_whatsapp("8490111", "Cho xem áo khoác", ma="w1"))
    ban(k, hang.tin_whatsapp("8490111", "Cho xem áo khoác", ma="w1"))  # Meta gọi lại
    ban(k, hang.tin_whatsapp("8490111", "mẫu này", anh="media1"))
    c = doi(lambda: (x := cuoc(tam, "áo khoác")) and len(x["tin"]) > 1 and x["tin"][1]["tep"] and x)
    assert c["ten"] == "Chị Mai" and len(c["tin"]) == 2
    (kho.thu_muc_tep(nao) / "ao.png").write_bytes(kenh_gia.PNG)
    assert gui(tam, c, "Dạ có ạ", ["ao.png"])["trang_thai"] == "xong"
    assert [g["anh"] for g in hang.gui[-2:]] == [kenh_gia.PNG, None] and hang.gui[-1]["chu"] == "Dạ có ạ"
    assert bang(tam, k)["dong"]["Số của tiệm đã gắn với ứng dụng"]["dat"]


def test_zalo_oa_cap_quyen_bang_nut_dien_ma_ky_sau(tam, hang):  # noqa: F811
    tam.goi("PUT", "/api/khach/noi/zalo", app="88", bi_mat_app="app-mat", xac_thuc="zalo_verifierXYZ789.html")
    assert 'content="XYZ789"' in tam.http.get("/zalo_verifierXYZ789.html").text  # xác thực được tên miền trước khi có kênh
    q = parse_qs(urlsplit(tam.goi("POST", "/api/khach/noi/zalo/mo")["url"]).query)
    hang.thach = q["code_challenge"][0]
    assert "Đã cấp quyền" in ve(tam, "", "zalo", state=q["state"][0], code="ma-oa", oa_id="oa9").text
    x = tam.goi("GET", "/api/khach/noi/zalo")
    assert x["trang_thai"] == "xong"
    k = next(k for k in tam.goi("GET", "/api/khach/kenh")["ds"] if k["ma"] == x["kenh"])
    assert k["thieu"] == ["bi_mat_oa"]
    tho, dau = hang.tin_oa("z1", "Zalo thử địa chỉ")
    ban(k, (tho, {}))  # Zalo thử địa chỉ, chưa ký: nhận mà không ghi tin nào
    assert ds(tam, tim="Zalo thử địa chỉ") == []
    b = bang(tam, k)["dong"]
    assert b["Zalo gọi được tới Zero"]["dat"] and b["OA Secret Key"]["dat"] is False and b["Gói OA có mở API (Tăng trưởng)"]["dat"]
    tam.goi("PATCH", f"/api/khach/kenh/{k['ma']}", dien={"bi_mat_oa": "sai"})
    ban(k, (tho, dau), 401)
    assert "OA Secret Key đang sai" in bang(tam, k)["dong"]["Zalo gọi được tới Zero"]["sua"]
    tam.goi("PATCH", f"/api/khach/kenh/{k['ma']}", dien={"bi_mat_oa": "oa-mat", "bi_mat_app": "chen-vao"})
    ban(k, hang.tin_oa("z1", "Hỏi giá khăn lụa"))
    c = cuoc(tam, "khăn lụa")
    assert c["luat"].startswith("Miễn phí tới") and "oa-mat" not in json.dumps(k)
    hang.goi_oa = "Cơ bản"
    assert bang(tam, k)["dong"]["Gói OA có mở API (Cơ bản)"]["dat"] is False


def test_zalo_oa_qua_bay_ngay_moi_bao_het_han(tam, hang, nao):  # noqa: F811
    k = noi(tam, "zalo_oa", app="88", bi_mat_app="app-mat", bi_mat_oa="oa-mat", lam_moi=next(iter(hang.lam_moi)), xac_thuc="")
    ban(k, hang.tin_oa("z7", "Hỏi khăn choàng"))
    c = cuoc(tam, "khăn choàng")
    for luc, het in (("2020-01-01T08:00:00+07:00", True), (kho.bay_gio(), False)):
        kho.ghi(nao, "UPDATE kh_tin SET luc=? WHERE cuoc=?", luc, c["ma"])
        x = tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")
        assert bool(x["het_han"]) is het and bool(x["luat"]) is not het
    from datetime import datetime, timedelta
    kho.ghi(nao, "UPDATE kh_tin SET luc=? WHERE cuoc=?", (datetime.now().astimezone() - timedelta(days=3)).isoformat(timespec="seconds"), c["ma"])
    x = tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")
    assert not x["het_han"] and "55đ" in x["luat"]


def test_app_secret_doi_thi_moi_trang_cung_ung_dung_doi_theo_va_trang_rieng_tu(tam, hang, nao):  # noqa: F811
    assert tam.http.get("/s/tiem/quyen-rieng-tu").status_code == 404
    dang_nhap_fb(tam)
    assert "xoá dữ liệu" in tam.http.get("/s/tiem/quyen-rieng-tu").text
    tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101", "202"])
    b = kenh_ten(tam, "May Lan Quận 3")
    h = kho.mot(nao, "SELECT bi_mat FROM kh_kenh WHERE ma=?", b["ma"])
    kho.sua(nao, "kh_kenh", b["ma"], bi_mat=khoa.ma_hoa(khoa.giai(h["bi_mat"]) | {"bi_mat_app": "cu"}))
    dang_nhap_fb(tam)
    tam.goi("POST", "/api/khach/noi/meta/chon", messenger=["101"])
    assert khoa.giai(kho.mot(nao, "SELECT bi_mat FROM kh_kenh WHERE ma=?", b["ma"])["bi_mat"])["bi_mat_app"] == "app-mat"
