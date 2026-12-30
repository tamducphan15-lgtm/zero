"""Logo của ứng dụng: cất sẵn cho mọi mục trong kho, tự tìm cho ứng dụng nối ngoài kho theo đúng thứ tự, hình lạ được soát, trang nào vẽ ứng dụng cũng có. Không bài nào ra mạng: DNS và trang của hãng đều giả ở đây."""
import asyncio
import base64
import io
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import pytest
from hang_gia import doc
from PIL import Image
from playwright.sync_api import expect, sync_playwright

from zero import hinh_ung_dung as hinh
from zero import kho, kho_ung_dung

MAY = [sys.executable, str(Path(__file__).with_name("may_mcp.py"))]


def _png(co: int = 64, mau: str = "#c02020", loai: str = "PNG", hinh_nho: bool = False) -> bytes:
    a = Image.new("RGBA", (co, co), (0, 0, 0, 0) if hinh_nho else mau)
    if hinh_nho:
        a.paste(mau, (co // 4, co // 4, co * 3 // 4, co * 3 // 4))
    ra = io.BytesIO()
    (a.convert("RGB") if loai == "JPEG" else a).save(ra, loai)
    return ra.getvalue()


SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8"><path d="M0 0h8v8z" fill="#c02020"/></svg>'


@pytest.fixture
def mang(monkeypatch):
    """Mạng giả: `mang.trang[tên miền + đường]` là (mã, đầu, ruột), `mang.ip` là DNS. Phần soát địa chỉ và chuyển hướng là của Zero."""
    class Mang:
        trang, ip, hoi, dut = {}, {}, [], False

    m = Mang()
    m.trang, m.ip, m.hoi = {}, {}, []

    async def phan_giai(may):
        if m.dut:
            raise OSError("mất mạng")
        return m.ip.get(may, ["93.184.216.34"])

    def tra(yc: httpx.Request) -> httpx.Response:
        may = yc.extensions["sni_hostname"]
        assert yc.url.host in m.ip.get(may, ["93.184.216.34"]) and yc.headers["host"] == may  # gọi đúng IP vừa soát
        m.hoi.append((may + yc.url.path, yc.headers))
        ma, dau, du = m.trang.get(may + yc.url.path, (404, {}, b""))
        return httpx.Response(ma, headers={**dau, "set-cookie": "dau=1"}, content=du)
    monkeypatch.setattr(hinh, "_phan_giai", phan_giai)
    monkeypatch.setattr(hinh, "_khach", lambda: httpx.AsyncClient(transport=httpx.MockTransport(tra)))
    return m


@pytest.fixture
def so(tam):
    """Sổ của Tâm. `so(địa chỉ hay câu lệnh, ...)` thêm một kết nối đã có từ trước, chưa ai tìm logo cho nó."""
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]

    def them(dia_chi: str, ten: str, khai: dict | None = None, **cot) -> str:
        ma, http = kho.ma_moi(), dia_chi.startswith("http")
        kho.them(bo, "ket_noi", ma=ma, ten=ten, kieu="http" if http else "lenh", dia_chi=dia_chi, trang_thai="tot", luc=kho.bay_gio(),
                 dong_lenh=json.dumps({"truyen": "http", "url": dia_chi} if http else {"truyen": "stdio", "command": dia_chi.split()[0], "args": dia_chi.split()[1:]}), **cot)
        if khai is not None:
            kho.ghi(bo, "INSERT INTO ud_hinh(ket_noi, khai) VALUES(?,?)", ma, json.dumps({"ten": [], "icons": [], **khai}))
        return ma

    def tim(ma: str) -> dict:
        with ThreadPoolExecutor(1) as luong:  # luồng riêng: trình duyệt thử đang giữ vòng sự kiện của luồng này
            luong.submit(asyncio.run, hinh._tim(bo, ma)).result()
        return kho.mot(bo, "SELECT * FROM ud_hinh WHERE ket_noi=?", ma)
    them.bo, them.tim = bo, tim
    yield them
    for k in tam.goi("GET", "/api/ket-noi"):
        tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _doi(viec, cho: float = 15):
    het = time.monotonic() + cho
    while not (ra := viec()):
        assert time.monotonic() < het
        time.sleep(0.05)
    return ra


# ---------- cất sẵn ----------
def test_moi_ung_dung_trong_kho_co_logo_cat_san_va_dong_nguon_goc(tam):
    cac = {m["ma"] for m in kho_ung_dung.KHO} | {"telegram"} | set(kho_ung_dung.KENH) - {"web"} | {c["ma"] for c in kho_ung_dung.CHUA}
    assert cac == set(hinh.nguon())  # thêm ứng dụng vào kho mà chưa có logo thì bài này trượt
    for ma, d in hinh.nguon().items():
        assert d["lay_o"].startswith("https://") and d["trang"].startswith("https://") and re.fullmatch(r"\d{4}-\d\d-\d\d", d["ngay"]) and len(d["ghi_chu"]) > 30, ma
        loai, du = hinh.cat_san(f"kho:{ma}")
        assert loai in ("image/svg+xml", "image/png") and len(du) < 60_000, ma
    for m in tam.goi("GET", "/api/ung-dung/kho"):
        tra = tam.http.get(m["hinh"])
        assert tra.status_code == 200 and tra.headers["content-type"].startswith("image/") and "default-src 'none'" in tra.headers["content-security-policy"] and "immutable" in tra.headers["cache-control"]
    assert tam.http.get("/api/ung-dung/hinh-theo-ten/notion").status_code == 200 and tam.http.get("/api/ung-dung/hinh-theo-ten/ten-la").status_code == 204  # ứng dụng đã gỡ thì bước cũ trong chat vẫn nhận ra
    assert "CC0 1.0" in (hinh.GOC / "simple-icons-LICENSE.md").read_text("utf-8")


def test_logo_vang_nhat_thi_mau_cua_hang_lam_nen():
    assert b'fill="#FFE01B" d="M0 0h24' in hinh.cat_san("kho:mailchimp")[1] and b'fill="#fff" d="M0 0h24' in hinh.cat_san("kho:github")[1]


# ---------- khớp tên và tên miền ----------
@pytest.mark.parametrize("may,ten,ra", [
    ("mcp.notion.com", (), "kho:notion"), ("api.githubcopilot.com", (), "kho:github"), ("mcp.trello.com", (), "kho:trello"), ("mcp-pos.pancake.biz", (), "kho:pancake-pos"), ("mcp-crm.pancake.biz", (), "kho:pancake-crm"), ("pancake.biz", (), "kho:pancake"), ("mcp.canva.com", (), "kho:canva"), ("mcp.vercel.com", (), "vercel"), ("api.kiotviet.vn", (), "kho:kiotviet"),
    ("", ("github",), "kho:github"), ("", ("Notion MCP Server",), "kho:notion"), ("", ("Slack 2",), "kho:slack"), ("", ("postgres",), "postgresql"), ("", ("Google Trang tính",), "kho:google-trang-tinh"),
    # tên người ta tự đặt hay tên miền của ai khác thì không nhận bừa logo một hãng
    ("mcp.notion.xyz", ("notion",), ""), ("mcp.shop.com", ("shop",), ""), ("127.0.0.1", ("Shop",), ""), ("", ("Hộp",), ""), ("calendar.googleapis.com", (), ""), ("", ("Tính ship",), "")])
def test_khop_logo_cat_san(may, ten, ra):
    assert hinh.khop(may, *ten) == ra


@pytest.mark.parametrize("may,ra", [("mcp.notion.com", "notion.com"), ("mcp.cuahang.com.vn", "cuahang.com.vn"), ("a.b.sapo.vn", "sapo.vn"), ("x.kho.vercel.app", "kho.vercel.app"),
                                    ("127.0.0.1", ""), ("localhost", ""), ("may-nha.local", ""), ("::1", "")])
def test_ten_mien_goc(may, ra):
    assert hinh.mien_goc(may) == ra


# ---------- thứ tự a, b, c, d ----------
def test_thu_tu_may_chu_khai_roi_cat_san_roi_trang_cua_hang_roi_khong_co(so, mang):
    khai = {"ten": ["Trello"], "icons": [{"src": "https://static.trello.com/to.png", "sizes": ["64x64"]}, {"src": "https://static.trello.com/nho.png", "sizes": ["16x16"]}]}
    mang.trang = {"static.trello.com/to.png": (200, {}, _png()), "static.trello.com/nho.png": (200, {}, _png(16)), "hoasen.vn/": (200, {}, b'<link rel="icon" href="/be.png" sizes="32x32"><link rel="apple-touch-icon" href="/to.png">'),
                  "hoasen.vn/be.png": (200, {}, _png(32)), "hoasen.vn/to.png": (200, {}, _png(180, "#2020c0"))}
    a = so.tim(so("https://mcp.trello.com/mcp", "A", khai))
    assert (a["nguon"], a["tu"], a["loai"]) == ("may_chu", "https://static.trello.com/to.png", "image/png")
    mang.hoi.clear()
    b = so.tim(so("https://mcp.trello.com/v2", "B", {}))
    assert (b["nguon"], b["tu"]) == ("bo_san", "kho:trello") and not mang.hoi  # có sẵn thì không gọi mạng
    c = so.tim(so("https://mcp.hoasen.vn/mcp", "C", {}))
    assert (c["nguon"], c["tu"]) == ("trang", "https://hoasen.vn/to.png")
    d = so.tim(so("https://mcp.khongco.vn/mcp", "D", {}))
    assert (d["nguon"], d["du"], d["hong"]) == ("", None, 0)


def test_bieu_tuong_khai_kem_trong_loi_chao_dung_duoc_ca_voi_cau_lenh(so, mang):
    kem = "data:image/svg+xml;base64," + base64.b64encode(SVG).decode()
    a = so.tim(so("uvx cong-cu-la", "A", {"icons": [{"src": kem}]}))
    assert a["nguon"] == "may_chu" and a["loai"] == "image/svg+xml"
    b = so.tim(so("uvx mcp-server-github", "B", {"icons": [{"src": "https://la.vn/x.png"}]}))  # câu lệnh không có tên miền để đối chiếu
    assert (b["nguon"], b["tu"]) == ("bo_san", "kho:github") and not mang.hoi


def test_bieu_tuong_trong_manifest(so, mang):
    mang.trang = {"hoasen.vn/": (200, {}, b'<link rel="manifest" href="/m.json"><link rel="icon" href="/be.png">'), "hoasen.vn/m.json": (200, {}, json.dumps({"icons": [{"src": "/m512.png", "sizes": "512x512"}]}).encode()),
                  "hoasen.vn/m512.png": (200, {}, _png(512)), "hoasen.vn/be.png": (200, {}, _png(32))}
    assert so.tim(so("https://hoasen.vn/mcp", "C", {}))["tu"] == "https://hoasen.vn/m512.png"


# ---------- an toàn ----------
@pytest.mark.parametrize("ip", ["127.0.0.1", "192.168.1.9", "10.0.0.5", "169.254.169.254", "100.64.0.1", "::1", "fd00::1", "::ffff:127.0.0.1", "0.0.0.0"])
def test_ten_mien_tro_vao_mang_trong_nha_thi_khong_goi(so, mang, ip):
    mang.ip["hoasen.vn"] = ["93.184.216.34", ip]
    mang.trang["hoasen.vn/favicon.ico"] = (200, {}, _png())
    assert so.tim(so("https://hoasen.vn/mcp", "C", {}))["nguon"] == "" and not mang.hoi


@pytest.mark.parametrize("den", ["https://127.0.0.1/x.png", "http://hoasen.vn/x.png", "https://trong.hoasen.vn/x.png", "https://noi-khac.vn/x.png", "https://hoasen.vn:8443/x.png", "file:///c:/x.png"])
def test_chuyen_huong_ra_ngoai_ten_mien_hay_vao_trong_nha_thi_dung(so, mang, den):
    mang.ip["trong.hoasen.vn"] = ["192.168.1.9"]
    mang.trang = {"hoasen.vn/favicon.ico": (302, {"location": den}, b""), "noi-khac.vn/x.png": (200, {}, _png()), "trong.hoasen.vn/x.png": (200, {}, _png()), "hoasen.vn/x.png": (200, {}, _png())}
    assert so.tim(so("https://hoasen.vn/mcp", "C", {}))["nguon"] == ""
    assert {d for d, _ in mang.hoi} == {"hoasen.vn/", "hoasen.vn/apple-touch-icon.png", "hoasen.vn/favicon.ico"}


def test_loi_goi_lay_hinh_khong_mang_gi_cua_nguoi_dung(so, mang):
    mang.trang = {"hoasen.vn/": (200, {}, b""), "hoasen.vn/favicon.ico": (200, {}, _png())}
    so.tim(so("https://hoasen.vn/mcp", "C", {}, bi_mat=None))
    assert len(mang.hoi) == 3 and all(set(d) <= {"host", "user-agent", "accept", "accept-encoding", "connection"} for _, d in mang.hoi)


@pytest.mark.parametrize("du", [b"<html>khong phai hinh</html>", _png() + b"0" * (301 * 1024), b"GIF89a" + b"0" * 40, _png()[:60], _png(8), b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + (90000).to_bytes(4, "big") * 2,
                                SVG.replace(b"<path", b"<script>alert(1)</script><path"), SVG.replace(b"<path", b'<path onload="x()"'), SVG.replace(b"<path", b'<image href="https://la.vn/x.png"/><path'),
                                SVG.replace(b"<path", b"<foreignObject/><path"), SVG.replace(b"<path", b"<style>@import 'https://la.vn'</style><path"), b'<!DOCTYPE svg [<!ENTITY a "b">]>' + SVG], ids=range(12))
def test_hinh_la_sai_loai_qua_to_hay_co_ma_thi_khong_nhan(du):
    assert hinh.chuan_hoa(du) is None


@pytest.mark.parametrize("loai", ["PNG", "JPEG", "ICO", "WEBP"])
def test_anh_diem_duoc_ve_lai_thanh_png(loai):
    ra = hinh.chuan_hoa(_png(48, loai=loai))
    assert ra[0] == "image/png" and Image.open(io.BytesIO(ra[1])).size == (48, 48)


def test_logo_nen_trong_duoc_dat_giua_o_trang_logo_trang_thi_o_toi():
    goc = lambda du: Image.open(io.BytesIO(hinh.chuan_hoa(du)[1])).getpixel((1, 1))  # noqa: E731
    assert goc(_png(hinh_nho=True)) == (255, 255, 255) and goc(_png(mau="#ffffff", hinh_nho=True)) == (31, 31, 31) and goc(_png(mau="#c02020")) == (192, 32, 32)


# ---------- lấy lại, bù, lúc nối ----------
def test_mat_mang_thi_lan_mo_trang_sau_lay_lai(tam, so, mang, monkeypatch):
    mang.dut = True
    ma = so("https://hoasen.vn/mcp", "Hoa Sen", {})
    h = so.tim(ma)
    assert (h["nguon"], h["hong"]) == ("", 1)
    mang.dut, mang.trang = False, {"hoasen.vn/favicon.ico": (200, {}, _png())}
    tam.goi("GET", "/api/ung-dung/kho")
    assert not doc(tam, ma)["hinh"]  # vừa hỏng xong thì chưa hỏi dồn
    monkeypatch.setattr(hinh, "LAI_KHI_MO", hinh.timedelta(0))
    monkeypatch.setattr(hinh.bu, "__defaults__", (hinh.timedelta(0),))
    tam.goi("GET", "/api/ung-dung/kho")
    k = _doi(lambda: (x := doc(tam, ma))["hinh"] and not x["hinh_cho"] and x)
    assert tam.http.get(k["hinh"]).headers["content-type"] == "image/png"


def test_ket_noi_co_tu_truoc_duoc_bu_logo_khi_zero_mo(tam, so, mang, monkeypatch):
    mang.trang = {"hoasen.vn/favicon.ico": (200, {}, _png())}
    cu = [so("https://mcp.trello.com/mcp", "Bảng việc"), so("https://hoasen.vn/mcp", "Hoa Sen"), so("https://mcp.notion.com/mcp", "Notion", dich_vu="notion")]
    monkeypatch.setattr(hinh, "CHO_LUC_MO", 0)

    async def mot_vong():
        viec = asyncio.create_task(hinh.chay_nen())
        while not hinh._dang and not viec.done():
            await asyncio.sleep(0.01)
        await asyncio.gather(*hinh._dang.values())
        viec.cancel()
    asyncio.run(mot_vong())
    a, b, c = (doc(tam, ma) for ma in cu)
    assert a["hinh"] and b["hinh"] and c["hinh"].startswith("/api/ung-dung/hinh/notion?v=")
    assert kho.mot(so.bo, "SELECT nguon FROM ud_hinh WHERE ket_noi=?", cu[0])["nguon"] == "bo_san" and not kho.mot(so.bo, "SELECT 1 FROM ud_hinh WHERE ket_noi=?", cu[2])


def test_ket_noi_cu_duoc_hoi_lai_bieu_tuong_may_chu_tu_khai(so, monkeypatch, mang):
    """Bù cũng theo đúng thứ tự: mở một phiên để nghe máy chủ tự khai trước đã."""
    monkeypatch.setattr(hinh, "_hoi_may_chu", HOI_THAT)
    ma = so(" ".join(MAY + ["--co-hinh"]), "pos cũ")
    h = so.tim(ma)
    assert h["nguon"] == "may_chu" and json.loads(h["khai"])["ten"] == ["pos"]


def test_noi_moi_thi_tu_co_logo_va_go_di_la_mat(tam, so):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Sổ quán": {"command": MAY[0], "args": [MAY[1], "--co-hinh"]}}}))
    assert k["trang_thai"] == "tot"
    k = _doi(lambda: (x := doc(tam, k["ma"]))["hinh"] and not x["hinh_cho"] and x)
    tra = tam.http.get(k["hinh"])
    assert tra.headers["content-type"] == "image/svg+xml" and "sandbox" in tra.headers["content-security-policy"] and tra.headers["x-content-type-options"] == "nosniff"
    assert tam.http.get("/api/ung-dung/hinh-theo-ten/so-quan").content == tra.content
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")
    assert not kho.mot(so.bo, "SELECT 1 FROM ud_hinh WHERE ket_noi=?", k["ma"]) and tam.http.get(k["hinh"]).status_code == 204


def test_nguoi_khac_khong_xem_duoc_hinh_cua_bo_nao_nay(so, nhi, mang):
    ma = so("https://mcp.trello.com/mcp", "Riêng", {})
    so.tim(ma)
    assert nhi.http.get(f"/api/ket-noi/{ma}/hinh?bo_nao={so.bo}").status_code == 403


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
    x.add_init_script("window.__xo = 0; new PerformanceObserver((d) => { for (const e of d.getEntries()) if (!e.hadRecentInput) window.__xo += e.value; }).observe({ type: 'layout-shift', buffered: true });")
    t = x.new_page()
    yield t
    x.close()


XONG = "(e) => { const i = e.querySelector('img'); return !!i && i.complete && i.naturalWidth > 0 && getComputedStyle(i).opacity === '1'; }"


def _co_logo(o) -> None:
    o.wait_for()
    _doi(lambda: o.evaluate(XONG))


def test_trang_ung_dung_ve_logo_va_khong_xo_lech_luc_hinh_ve(p, so):
    so.tim(so("https://mcp.trello.com/mcp", "Bảng việc", {}))
    p.route("**/api/**/hinh**", lambda r: (time.sleep(0.05), r.continue_()))
    p.goto("/#/ung-dung")
    _co_logo(p.locator(".kho-muc", has_text="KiotViet").locator(".hinh-ud"))
    _co_logo(p.locator(".ung-dung", has_text="Bảng việc").locator(".hinh-ud"))
    _co_logo(p.locator(".telegram .hinh-ud"))
    assert p.locator(".kho-muc .hinh-ud").evaluate_all("(ds) => ds.filter((e) => e.offsetParent).length > 10 && ds.every((e) => !e.offsetParent || e.offsetWidth === 40 && e.offsetHeight === 40)") and p.evaluate("window.__xo") < 0.02
    p.evaluate("document.documentElement.dataset.theme = 'dark'")
    assert p.locator(".kho-muc", has_text="GitHub").locator(".hinh-ud").evaluate("(e) => getComputedStyle(e).backgroundColor") == "rgb(255, 255, 255)"  # logo đen vẫn thấy trên giấy tối


def test_chua_co_logo_thi_o_chu_cai_cung_co(p, so, mang):
    so.tim(so("https://mcp.khongco.vn/mcp", "Kho Hoa", {}))
    p.goto("/#/ung-dung")
    o = p.locator(".ung-dung", has_text="Kho Hoa").locator(".hinh-ud")
    expect(o).to_have_text("K")
    assert o.locator("img").count() == 0 and o.evaluate("(e) => e.offsetWidth") == 28


def test_logo_o_buoc_cong_cu_the_noi_trong_chat_va_ctrl_k(p, tam, so):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"pos": {"command": MAY[0], "args": [MAY[1], "--co-hinh"]}}}))
    _doi(lambda: (x := doc(tam, k["ma"]))["hinh"] and not x["hinh_cho"])
    ht, ma = tam.gui("goi mcp__pos__doanh_thu {}")
    tam.nghe(ma)
    tam.nghe(tam.gui('zero noi_ung_dung {"ten": "Notion", "viec_dang_do": ""}', ht)[1])
    p.goto(f"/#/tro-chuyen/{ht}")
    gom = p.locator(".zero").first.locator(".gom > summary")
    _co_logo(gom.locator(".gom-ud .hinh-ud"))  # dòng gập nói ngay đã dùng ứng dụng nào
    gom.click()
    buoc = p.locator(".buoc", has_text="doanh thu").first
    _co_logo(buoc.locator("summary .hinh-ud"))
    assert buoc.locator(".hinh-ud").evaluate("(e) => [e.offsetWidth, e.offsetHeight]") == [16, 16]
    expect(p.locator(".noi-trong-chat h2")).to_have_text("Nối Notion")
    _co_logo(p.locator(".noi-trong-chat .hinh-ud"))
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill("gmail")
    o = p.locator(".tn-ds").get_by_role("option", name="Gmail").locator(".hinh-ud")
    _co_logo(o)
    assert o.evaluate("(e) => e.offsetWidth") == 20


HOI_THAT = hinh._hoi_may_chu
