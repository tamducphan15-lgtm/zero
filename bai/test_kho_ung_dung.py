"""Kho ứng dụng cho chủ tiệm: mục nào cũng đủ thông tin, chỉ xin quyền xem, khoá không đi tới tên miền lạ, tiền chỉ xem và nhận, gõ tìm thì ra. Hãng là giả, không bài nào ra mạng."""
import base64
import json
import re
from urllib.parse import parse_qs, urlsplit

import hang_gia
import httpx
import mcp.types as mt
import pytest
from hang_gia import bam, dang_nhap, doc
from playwright.sync_api import expect, sync_playwright

from zero import kho_ung_dung as khoud
from zero import kho
from zero import hinh_ung_dung as hinh
from zero import dang_nhap as dn
from zero.loi import Loi
from zero.mang import khach

NHOM_A = ("sepay pancake haravan gmail google-lich google-drive google-trang-tinh google-tai-lieu google-trang-chieu google-viec ghn ghtk sapo trello vietqr pancake-crm getfly casso base-vn metricool jotform").split()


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


@pytest.fixture
def mang(monkeypatch):
    """Mọi lời gọi API của ứng dụng rơi vào đây thay vì ra mạng. `tra` là câu trả lời, `da_goi` là các lời gọi đã nhận."""
    class Mang:
        da_goi, tra = [], httpx.Response(200, json={"ok": True})

    def nhan(yc: httpx.Request) -> httpx.Response:
        m.da_goi.append(yc)
        return httpx.Response(m.tra.status_code, headers=m.tra.headers, content=m.tra.content)
    m = Mang()
    m.da_goi = []
    monkeypatch.setattr("zero.api_khai.goi_web.khach", lambda **kw: httpx.AsyncClient(transport=httpx.MockTransport(nhan), timeout=5))
    return m


# ---------- đủ thông tin ----------
def test_muc_nao_cung_du_de_chu_tiem_tu_noi():
    assert set(NHOM_A) <= {m["ma"] for m in khoud.KHO}
    chu = []
    for m in khoud.KHO:
        r = khoud.ra(m["ma"])
        assert 10 < len(r["mo_ta"]) <= 52 and 1 <= len(r["hoi"]) <= 3 and r["xem"] and r["goc"] and m["nguon"].startswith("https://"), m["ma"]
        chu += [json.dumps(r, ensure_ascii=False)]
    for ma in NHOM_A:
        r = khoud.ra(ma)
        assert r["lay"] or r["cach"] == "khong_khoa" or r["qua"], ma
        assert ma in hinh.nguon(), ma
    chu += [json.dumps(khoud.CHUA, ensure_ascii=False), json.dumps(khoud.KENH, ensure_ascii=False)]
    assert not re.search("[\u2013\u2014]", "".join(chu))
    assert "trello" not in khoud.lay("atlassian")["ten_khac"]


def test_kenh_nao_cua_trang_khach_cung_co_o_trang_ung_dung(tam):
    kenh = tam.goi("GET", "/api/ung-dung/ngoai-kho")["kenh"]
    assert set(kenh) == set(khach.cac_kenh())  # thêm kênh mới mà quên thẻ thì bài này trượt
    assert all(k["hinh"] for ma, k in kenh.items() if ma != "web") and "1,4 triệu" in kenh["zalo_oa"]["luu_y"] and "khoá nick" in kenh["zalo"]["luu_y"]
    for c in khoud.CHUA:
        assert c["vi_sao"] and (c["nguon"].startswith("https://")) and all(khoud.lay(x) for x in c["thay"]) and not khoud.lay(c["ma"]), c["ma"]


# ---------- tiền ----------
def test_ung_dung_tien_chi_xem_va_tao_ma_nhan():
    cam = re.compile(r"transfer|refund|withdraw|payout|disburse|chuyen|hoan|rut|chi_ho", re.I)
    for m in khoud.KHO:
        for v in (m.get("api") or {}).get("viec", []):
            assert not cam.search(f"{v['ten']} {v['duong']}"), (m["ma"], v["ten"])
            assert m["nhom"] != "Tiền" or v["cach"] == "GET", (m["ma"], v["ten"])
    assert not [q for q in khoud.lay("sepay")["quyen"] if "write" in q] and khoud.lay("sepay")["chi_xem"] and not khoud.lay("sepay").get("quyen_sua")
    assert all("finance" not in u and not u.endswith("base.vn/mcp") for _, u in khoud.lay("base-vn")["ban"])  # hai đường này có phiếu chi


def test_ma_qr_luon_ve_tai_khoan_chu_tiem_da_dien(tam, mang):
    k = tam.goi("POST", "/api/ung-dung/kho/vietqr")  # chỉ cần tra mã số thuế: để trống cả ba ô vẫn nối được
    assert k["trang_thai"] == "tot" and k["o_tuy"] == ["ngan_hang", "so_tai_khoan", "chu_tai_khoan"] and not any(c["hoi_truoc"] for c in k["cong_cu"])
    assert "Chưa điền tài khoản nhận tiền" in tam.hoi('goi mcp__vietqr-va-ma-so-thue__get_payment_qr {"amount": 1000}')["chu"]
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bi_mat={"ngan_hang": "Vietcombank", "so_tai_khoan": "0011 2233 4455", "chu_tai_khoan": "Trần Đức Mây"})
    mang.da_goi.clear()
    mang.tra = httpx.Response(200, headers={"content-type": "image/svg+xml"}, content=b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><path d="M0 0h9"/></svg>')
    chu = tam.hoi('goi mcp__vietqr-va-ma-so-thue__get_payment_qr {"amount": 350000, "content": "Đơn số DH12!", "so_tai_khoan": "999999999", "ngan_hang": "Ngân hàng kẻ gian"}')["chu"]
    u = mang.da_goi[-1].url
    assert u.path == "/image/Vietcombank-001122334455-compact2.svg" and dict(u.params) == {"amount": "350000", "addInfo": "Don so DH12", "accountName": "Tran Duc May"}
    assert "350.000 đồng" in chu and "0011 2233 4455" in chu and "![Mã QR](ma-qr/350000-Don-so-DH12.svg)" in chu  # số tài khoản nhận tiền không phải bí mật, không bị che
    assert list(kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]).rglob("350000-Don-so-DH12.svg"))
    assert not any("0011" in str(yc.headers) for yc in mang.da_goi)
    assert "so_tai_khoan" not in json.dumps([v["vao"] for v in khoud.VIETQR["viec"]])
    assert "lớn hơn 0" in tam.hoi('goi mcp__vietqr-va-ma-so-thue__get_payment_qr {"amount": -5}')["chu"]


# ---------- địa chỉ theo cửa hàng ----------
@pytest.mark.parametrize("dv,o,gia,ra", [("sapo", "cua_hang", "tiem-may", "tiem-may.mysapo.net"), ("sapo", "cua_hang", "https://Tiem-May.mysapo.net/admin/orders", "tiem-may.mysapo.net"), ("getfly", "ten_mien", "congty.getflycrm.com", "congty.getflycrm.com")])
def test_ten_cua_hang_thanh_ten_mien_cua_hang(dv, o, gia, ra):
    assert khoud.boc(dv, o, gia) == ra


@pytest.mark.parametrize("gia", ["ke-gian.com", "tiem.mysapo.net.ke-gian.com", "https://ke-gian.com/.mysapo.net", "a@ke-gian.com", "ke-gian.com#", "127.0.0.1", "tiệm mây", "", "-a", "a.b"])
def test_ten_mien_la_thi_khong_nhan(tam, mang, gia):
    with pytest.raises(Loi):
        khoud.boc("sapo", "cua_hang", gia)
    if gia:
        tam.goi("POST", "/api/ung-dung/kho/sapo", ma=400, khoa={"cua_hang": gia, "Tên đăng nhập": "khoa-abc-123", "Mật khẩu": "bi-mat-456"})
    assert not mang.da_goi and not tam.goi("GET", "/api/ket-noi")


def test_khoa_chi_di_toi_cua_hang_da_dien(tam, mang):
    k = tam.goi("POST", "/api/ung-dung/kho/sapo", khoa={"cua_hang": "tiem-may", "Tên đăng nhập": "khoa-abc-123", "Mật khẩu": "bi-mat-456"})
    yc = mang.da_goi[-1]
    assert k["trang_thai"] == "tot" and k["dia_chi"] == "https://tiem-may.mysapo.net/admin" and k["o_hien"] == {"cua_hang": "tiem-may.mysapo.net"}
    assert str(yc.url) == "https://tiem-may.mysapo.net/admin/orders/count.json" and base64.b64decode(yc.headers["authorization"].split()[1]) == b"khoa-abc-123:bi-mat-456" and "cua_hang" not in yc.headers
    # sổ bị sửa tay thành tên miền lạ thì khoá vẫn không đi
    from zero import api_khai
    with pytest.raises(Loi, match="mysapo.net"):
        api_khai._goc_that(khoud.SAPO, {"cua_hang": "ke-gian.com"})
    mang.da_goi.clear()
    g = tam.goi("POST", "/api/ung-dung/kho/getfly", khoa={"ten_mien": "congty", "X-API-KEY": "khoa-getfly-789"})
    tam.hoi('goi mcp__getfly-crm__list_accounts {"phone": "0912"}')
    yc = mang.da_goi[-1]
    assert g["trang_thai"] == "tot" and yc.url.host == "congty.getflycrm.com" and yc.headers["x-api-key"] == "khoa-getfly-789" and yc.url.params["filtering[phone_office:contains]"] == "0912" and "account_name" in yc.url.params["fields"]


@pytest.mark.parametrize("ma,khoa,dau", [("haravan", {"Authorization": "tk-hrv-1234"}, ("authorization", "Bearer tk-hrv-1234")), ("casso", {"Authorization": "tk-casso-1234"}, ("authorization", "Apikey tk-casso-1234")), ("ghn", {"Token": "tk-ghn-1234"}, ("token", "tk-ghn-1234")),
                                         ("ghtk", {"Token": "tk-ghtk-1234", "X-Client-Source": "S123"}, ("x-client-source", "S123"))])
def test_khoa_di_dung_dau_hang_can(tam, mang, ma, khoa, dau):
    k = tam.goi("POST", f"/api/ung-dung/kho/{ma}", khoa=khoa)
    assert k["trang_thai"] == "tot" and mang.da_goi[-1].headers[dau[0]] == dau[1]
    mang.tra = httpx.Response(401, json={"message": "sai"})
    assert tam.goi("POST", f"/api/ket-noi/{k['ma']}/thu")["trang_thai"] == "can_khoa"


def test_don_giao_hang_that_thi_hoi_truoc_con_hoi_gia_thi_khong(tam, mang):
    k = tam.goi("POST", "/api/ung-dung/kho/ghn", khoa={"Token": "tk-ghn-1234"})
    assert {c["ten"] for c in k["cong_cu"] if c["hoi_truoc"]} == {"create_order", "cancel_order"}
    tam.hoi('goi mcp__giao-hang-nhanh-ghn__get_shipping_fee {"ShopId": 92837, "weight": 600, "to_ward_id_v2": 1003646, "to_address_v2": "15 Thuỳ Vân"}')
    yc = mang.da_goi[-1]
    assert yc.method == "POST" and yc.headers["shopid"] == "92837" and json.loads(yc.content) == {"weight": 600, "service_type_id": 2, "to_ward_id_v2": 1003646, "to_address_v2": "15 Thuỳ Vân", "is_new_to_address": True}


# ---------- quyền xin lúc đăng nhập ----------
def _quyen(url: str) -> list[str]:
    return parse_qs(urlsplit(url).query)["scope"][0].split()


def test_mac_dinh_chi_xin_quyen_xem_va_giau_viec_lam_thay_doi(tam, hang, monkeypatch):
    m = khoud.lay("trello")
    for khoa, gia in {"url": hang.goc + "/shop/mcp", "quyen": ("doc",), "quyen_sua": ("ghi",)}.items():
        monkeypatch.setitem(m, khoa, gia)
    k = tam.goi("POST", "/api/ung-dung/kho/trello")
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap")["url"]
    assert _quyen(url) == ["doc"]
    bam(url, "Quận 1")
    k = doc(tam, k["ma"])
    assert [c["ten"] for c in k["cong_cu"]] == ["doanh_thu"] and k["dang_nhap"]["xin_sua"]
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap", cho_sua=True)["url"]
    assert _quyen(url) == ["doc", "ghi"]
    bam(url, "tu-choi")
    assert len(doc(tam, k["ma"])["cong_cu"]) == 1  # chưa cho phép thì chưa mở việc nào
    dang_nhap(tam, k, cho_sua=True)
    k = doc(tam, k["ma"])
    assert {c["ten"]: c["hoi_truoc"] for c in k["cong_cu"]} == {"doanh_thu": False, "tao_don": True, "xoa_don": True} and not k["dang_nhap"]["xin_sua"]
    assert _quyen(tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap")["url"]) == ["doc", "ghi"]  # đăng nhập lại thì giữ mức đã cho


def test_kho_khai_quyen_xem_dung_nghia():
    for m in khoud.KHO:
        for x in (m, m.get("thang") or {}):
            assert not [q for q in x.get("quyen", ()) if re.search(r"write|modify|compose|send|full|mail\.google\.com|/auth/(?:drive|calendar|spreadsheets|documents|presentations|tasks|calendar\.events)$", q)], m["ma"]


HANG_GOOGLE = {"cap": "https://accounts.google.com", "vao": "https://accounts.google.com/o/oauth2/v2/auth", "doi": "https://oauth2.googleapis.com/token", "dang_ky": "", "cach": ["client_secret_post"], "scope": "https://mail.google.com/", "resource": "https://x", "co_iss": False}


def test_google_mot_the_hai_cach_noi(tam, monkeypatch):
    async def do(url, tra=None):
        return dict(HANG_GOOGLE)
    monkeypatch.setattr(dn, "do", do)
    muc = {m["ma"]: m for m in tam.goi("GET", "/api/ung-dung/kho") if m["nhom"] == "Google"}
    assert len([m for m in muc.values() if "Gmail" in m["ten"]]) == 1 and muc["gmail"]["qua"] == "Composio" and "10 phút" in muc["gmail"]["thang"]["luu_y"] and not muc["gmail"]["co_ma"]
    k = tam.goi("POST", "/api/ung-dung/kho/gmail", thang=True)
    # Google cho người lạ xem danh sách công cụ, nên phải hỏi đăng nhập trước, đừng báo đang chạy
    assert (k["dich_vu"], k["trang_thai"], k["ten"]) == ("gmail", "dang_nhap", "Gmail") and k["dia_chi"] == "https://gmailmcp.googleapis.com/mcp/v1self"
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap", client_id="ma-thu.apps.googleusercontent.com", client_secret="bi-mat-thu")["url"]
    q = {a: b[0] for a, b in parse_qs(urlsplit(url).query).items()}
    assert (q["access_type"], q["prompt"], q["scope"]) == ("offline", "consent", "https://www.googleapis.com/auth/gmail.readonly")
    assert not any(m["co_ma"] for m in tam.goi("GET", "/api/ung-dung/kho"))  # chưa đăng nhập được lần nào thì mã có thể gõ sai

    async def cap_ma(url, khach=None, json=None, **than):
        return 200, {"access_token": "vao-google-123456", "refresh_token": "moi-google-123456", "expires_in": 3600, "scope": q["scope"]}

    async def liet_ke(bo_nao, h):
        return [mt.Tool(name=t, inputSchema={"type": "object"}, annotations=mt.ToolAnnotations(readOnlyHint=x)) for t, x in (("search_threads", True), ("create_draft", False))]
    monkeypatch.setattr(dn, "_gui", cap_ma)
    monkeypatch.setattr("zero.ket_noi._noi_http", liet_ke)
    assert "Đã nối Gmail" in tam.http.get("/api/ket-noi/dang-nhap/ve", params={"state": q["state"], "code": "ma-mot-lan"}).text
    assert [c["ten"] for c in doc(tam, k["ma"])["cong_cu"]] == ["search_threads"]
    assert all(m["co_ma"] for m in tam.goi("GET", "/api/ung-dung/kho"))  # dịch vụ Google thứ hai dùng lại mã, khỏi tạo lại
    k = tam.goi("POST", "/api/ung-dung/kho/google-lich", thang=True)
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap", cho_sua=True)["url"]
    assert "client_id=ma-thu.apps" in url and _quyen(url)[-1].endswith("/calendar.events")


# ---------- nhờ trong chat ----------
@pytest.mark.parametrize("ten,co", [("Shopee", "phần mềm được hãng duyệt"), ("tiktok shop", "Pancake POS"), ("Zalo", "trang Khách"), ("nhanh.vn", "developers.nhanh.group"), ("momo", "SePay")])
def test_nho_noi_thu_chua_noi_thang_duoc_thi_noi_that(tam, ten, co):
    tin = tam.hoi("zero noi_ung_dung " + json.dumps({"ten": ten, "viec_dang_do": ""}))
    assert co in tin["chu"] and "ung_dung" not in (tin.get("mang") or {})


def test_nho_noi_ten_day_du_thi_ra_dung_ung_dung(tam):
    for ten, ma in (("SePay", "sepay"), ("giao hàng nhanh", "ghn"), ("GHTK", "ghtk"), ("Sapo", "sapo"), ("tiktok ads", "tiktok-ads"), ("Trello", "trello"), ("google slides", "google-trang-chieu")):
        assert tam.hoi("zero noi_ung_dung " + json.dumps({"ten": ten, "viec_dang_do": ""}))["mang"]["ung_dung"] == [{"kho": ma}], ten


# ---------- trên trang ----------
@pytest.fixture(scope="module")
def trinh_duyet():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        yield b
        b.close()


@pytest.fixture
def p(trinh_duyet, dia_chi):
    x = trinh_duyet.new_context(base_url=dia_chi, viewport={"width": 1280, "height": 800})
    assert x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"}).ok
    t = x.new_page()
    t.goto("/#/ung-dung")
    t.locator(".kho-muc").first.wait_for()
    yield t
    x.close()


def _ten(p, chon: str) -> list[str]:
    return [x.locator("strong").first.inner_text() for x in p.locator(chon).all() if x.is_visible()]


def test_go_tim_thi_ra(p):
    o = p.get_by_role("searchbox", name="Tìm ứng dụng")
    assert not p.locator(".kho-chua").count()  # thứ chưa nối được không bày sẵn
    for chu in ("zalo", "ZALO", "Zalo"):
        o.fill(chu)
        assert _ten(p, "a.kho-muc")[:3] == ["Zalo Bot", "Zalo cá nhân", "Zalo OA"]
    for chu in ("giao hàng", "giao hang", "GIAO HÀNG"):
        o.fill(chu)
        assert _ten(p, "button.kho-muc") == ["Giao Hàng Nhanh (GHN)", "Giao Hàng Tiết Kiệm (GHTK)"]
    o.fill("shopee")
    c = p.locator(".kho-chua", has_text="phần mềm được hãng duyệt")
    expect(c).to_be_visible()
    expect(p.get_by_text("Ở đây chưa có sẵn ứng dụng này.")).to_have_count(0)
    c.get_by_role("button", name="Haravan").click()
    expect(p.locator("dialog.hop h2")).to_have_text("Nối Haravan")  # đường thay thế bấm được ngay
    p.keyboard.press("Escape")
    o.fill("nhanh.vn")
    p.get_by_role("button", name="Nhờ Zero nối bằng tài liệu của hãng").click()
    p.wait_for_url("**/#/tro-chuyen*")
    expect(p.locator("textarea").first).to_have_value(re.compile("developers.nhanh.group"))


def test_bam_the_kenh_thi_toi_dung_cho_noi(p):
    p.get_by_role("searchbox", name="Tìm ứng dụng").fill("zalo")
    p.locator("a.kho-muc", has_text="Zalo OA").click()
    expect(p.get_by_role("heading", name="Nối Zalo OA")).to_be_visible()


def test_hop_noi_noi_ro_xem_gi_doi_gi_va_de_trong_quyen_sua(p):
    p.get_by_role("searchbox", name="Tìm ứng dụng").fill("trello")
    p.locator("button.kho-muc", has_text="Trello").click()
    d = p.locator("dialog.hop")
    expect(d.get_by_text("Chính hãng", exact=True)).to_be_visible()
    assert d.locator(".ud-gioi li").count() == 2 and "Làm thay đổi" in d.locator("dl").inner_text()
    expect(d.get_by_role("checkbox")).not_to_be_checked()
    p.keyboard.press("Escape")
    p.get_by_role("searchbox", name="Tìm ứng dụng").fill("gmail")
    assert _ten(p, ".kho-muc") == ["Gmail", "Composio"]
    p.locator("button.kho-muc", has_text="Gmail").first.click()
    d.get_by_text("Nối thẳng với Google, không qua trung gian").click()
    expect(d.get_by_text("Lần đầu mất khoảng 10 phút")).to_be_visible()
    expect(d.locator(".chep-ve code")).to_contain_text("http://localhost:")
    expect(d.get_by_role("checkbox", name="Cho Zero làm thay đổi nữa")).not_to_be_checked()


def test_danh_sach_dau_trang_khong_dai_them(p):
    assert len(_ten(p, "button.kho-muc")) == 6 + 12  # hàng hay dùng và mười hai thẻ, còn lại sau một nút
    p.get_by_role("button", name="Xem cả").click()
    assert len(_ten(p, "button.kho-muc")) == len(khoud.KHO)


@pytest.mark.parametrize("noi,ra", [("Phần mềm Hoa Sen", ""), ("hoá đơn", "sepay"), ("lịch", "google-lich"), ("tạo vận đơn", "ghn"), ("Notion", "notion")])
def test_mot_chu_ngan_trung_nhau_thi_chua_phai_la_ung_dung_do(noi, ra):
    """"Phần mềm Hoa Sen" từng ra thẻ SePay chỉ vì trùng chữ "hoa" trong "hoá đơn"."""
    assert next((m["ma"] for m in khoud.tim(noi)), "") == ra
