"""Mở Zero: lần sau không hỏi lại tệp nào, và sang bản mới là trang nạp đúng mã mới, không ai phải bấm Ctrl F5."""
import re
import shutil
from types import SimpleNamespace

import pytest
from playwright.sync_api import expect
from test_trang import trinh_duyet  # noqa: F401

from zero import trang_tinh
from zero.mang import thong_bao_day


@pytest.fixture
def web(tmp_path, monkeypatch):
    """Một bản `web/` riêng để sửa, và sổ ghi trình duyệt đã hỏi máy chủ những tệp mã nào."""
    ban = tmp_path / "web"
    shutil.copytree(trang_tinh.WEB, ban)
    monkeypatch.setattr(trang_tinh, "WEB", ban)
    hoi, that = [], trang_tinh.tra
    monkeypatch.setattr(trang_tinh, "tra", lambda duong, yc: (hoi.append(duong) if duong.endswith((".js", ".css", ".woff2")) else None) or that(duong, yc))
    return SimpleNamespace(goc=ban, hoi=hoi)


@pytest.fixture
def x(trinh_duyet, dia_chi):  # noqa: F811
    x = trinh_duyet.new_context(viewport={"width": 1280, "height": 720}, base_url=dia_chi)
    x.request.post("/api/dang-nhap", data={"ten": "Tâm", "mat_khau": "mat khau"})
    yield x
    x.close()


def mo(t) -> None:
    t.goto("/")
    expect(t.locator(".chao-ban h1")).to_contain_text("Tâm")
    t.wait_for_function("navigator.serviceWorker.controller")


def test_mo_lan_sau_khong_hoi_lai_tep_ma_nao(web, x):
    t = x.new_page()
    mo(t)
    assert len(web.hoi) > 100
    t.reload()  # lần này thợ giữ trang đã đứng ở cửa và cất đủ tệp
    mo(t)
    web.hoi.clear()
    t.reload()
    expect(t.locator(".chao-ban h1")).to_contain_text("Tâm")
    t.close()
    mo(x.new_page())
    assert web.hoi == []


def test_moi_tep_man_dau_can_deu_duoc_goi_ngay_tu_trang_goc(web, x):
    """Không tệp nào phải đợi tệp khác chạy xong mới biết là cần: hết thác nạp theo tầng."""
    html = x.request.get("/").text()
    goi = set(re.findall(r'<(?:link|script)[^>]+(?:href|src)="/web/([^"]+)"', html))
    t = x.new_page()
    dia_chi_da_hoi = []
    t.on("request", lambda r: "/web/" in r.url and re.search(r"\.(js|css|woff2)\b", r.url) and dia_chi_da_hoi.append(r.url.split("/web/")[1]))
    mo(t)
    assert set(dia_chi_da_hoi) <= goi, set(dia_chi_da_hoi) - goi
    assert len(dia_chi_da_hoi) == len(set(dia_chi_da_hoi))  # mỗi tệp một lượt


@pytest.mark.parametrize("tu_nap", [False, True], ids=["tải lại thường", "trang đang mở tự nạp"])
def test_sang_ban_moi_thi_trang_nap_dung_ma_moi(web, x, monkeypatch, tu_nap):
    t = x.new_page()
    mo(t)
    t.reload()
    mo(t)
    for duong, them in (("js/xung-ho.js", "\nwindow.maMoi = 'bản mới';\n"), ("nen.css", "\nbody { --ban: moi; }\n")):
        tep = web.goc / duong
        tep.write_text(tep.read_text("utf-8") + them, "utf-8")
    web.hoi.clear()
    if tu_nap:
        t.wait_for_timeout(300)
        monkeypatch.setattr(thong_bao_day, "BAN", "ban-moi")
        t.evaluate("document.activeElement.blur(); document.dispatchEvent(new Event('visibilitychange'))")
    else:
        t.reload()
    t.wait_for_function("window.maMoi === 'bản mới' && getComputedStyle(document.body).getPropertyValue('--ban').trim() === 'moi'")
    mo(t)
    assert sorted(set(web.hoi)) == ["js/xung-ho.js", "nen.css"]  # tệp không đổi thì không tải lại


def test_dia_chi_mang_dau_cua_ban_khac_thi_khong_duoc_giu(tam):
    """Đang giữa lúc cập nhật: trang của bản cũ hỏi tệp mà trên đĩa đã là bản mới."""
    dau = re.search(r"/web/js/goi\.js\?v=(\w+)", tam.http.get("/").text)[1]
    giu = lambda v: tam.http.get(f"/web/js/goi.js{v}").headers["cache-control"]  # noqa: E731
    assert "immutable" in giu(f"?v={dau}") and giu("?v=cu") == giu("") == tam.http.get("/").headers["cache-control"] == "no-cache"
    r = tam.http.get("/web/js/goi.js")
    assert r.headers["content-type"].startswith("text/javascript") and tam.http.get("/web/js/goi.js", headers={"If-None-Match": r.headers["etag"]}).status_code == 304
    assert tam.http.get("/web/../zero/kho.py").status_code == tam.http.get("/web/%2e%2e/zero/kho.py").status_code == 404
