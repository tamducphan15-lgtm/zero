"""Lát 1.13: ba trang tĩnh (đăng nhập, tài khoản, thiết bị) ở `web\\trang\\`, phục vụ qua bảng khai đường.

- Trang là tệp tĩnh, JavaScript là module của trình duyệt, không tải gì từ mạng, dùng được ở khổ 375 điểm (câu 13).
- Trang chỉ dùng biến của `web\\mau.css`; bộ quét giao diện không kêu chỗ nào, không còn trang nợ (câu 100).
- Trang chủ dẫn sang đăng nhập; không còn ô tắt đăng nhập (đọc kèm của mã 30.12)."""

import re

import pytest

from dung import kiem
from dung.phu import bai

from .conftest import Khach, co_chu, vao_da_thay

TRANG = {"/dang-nhap": "web/trang/dang-nhap/index.html", "/tai-khoan": "web/trang/tai-khoan/index.html",
         "/thiet-bi": "web/trang/tai-khoan/thiet-bi.html"}


def _tep_trang(kho) -> list:
    return sorted(t.relative_to(kho).as_posix() for t in (kho / "web" / "trang").rglob("*") if t.is_file())


@bai("T1.17", lat="1.13", ma=["30.12", "30.13"], cau=[13], nguyen_ly=[])
def test_ba_trang_tinh_o_ca_hai_cong_chi_nap_tep_cua_chinh_zero_va_co_luat_cho_man_hep(tk, kho):
    for cong in ("ngoai", "tai_may"):
        kh = Khach(tk, cong)
        for duong, tep in TRANG.items():
            tl = kh.goi("GET", duong)
            assert tl.status_code == 200 and tl.headers["content-type"].startswith("text/html"), (cong, duong)
            assert tl.text == (kho / tep).read_text(encoding="utf-8")
            assert 'name="viewport"' in tl.text and 'lang="vi"' in tl.text and 'href="/mau.css"' in tl.text
            # mọi tệp trang nhắc tới đều là tệp của Zero, có thật, và máy chủ đưa được
            nhac = re.findall(r'(?:href|src)="([^"#]+)"', tl.text)
            assert nhac and all(n.startswith("/") and not n.startswith("//") for n in nhac), nhac
            for n in nhac:
                con = kh.goi("GET", n)
                assert con.status_code == 200, (duong, n)
            assert re.search(r'<script type="module" src="/trang/[a-z-]+/[a-z-]+\.js"></script>', tl.text)
            assert "<script>" not in tl.text and "style=" not in tl.text
    kh = Khach(tk)
    assert kh.goi("GET", "/mau.css").headers["content-type"].startswith("text/css")
    assert kh.goi("GET", "/trang/dang-nhap/dang-nhap.js").headers["content-type"].startswith("text/javascript")
    # tên lạ, tên leo thư mục, đuôi lạ: không có
    for la in ("/trang/dang-nhap/khong-co.js", "/trang/dang-nhap/..%2f..%2fmau.css", "/trang/..%2fmanh/_khung/cong.js",
               "/trang/dang-nhap/index.py", "/trang/khong-co/index.html", "/trang/dang-nhap/.an.js"):
        assert kh.goi("GET", la).status_code == 404, la
    tep = _tep_trang(kho)
    assert all(t.endswith((".html", ".css", ".js")) for t in tep) and len(tep) >= 6
    for t in tep:
        ma = (kho / t).read_text(encoding="utf-8")
        assert not re.search(r"https?://|@import|url\(", ma), f"{t}: trang không tải gì từ mạng"
        assert "\u2014" not in ma and "\u2013" not in ma, t
    css = "".join((kho / t).read_text(encoding="utf-8") for t in tep if t.endswith(".css"))
    assert "@media (max-width: 600px)" in css and "var(--ctl-h)" in css
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", css), "trang chỉ dùng biến màu của mau.css"


@bai("T1.17", lat="1.13", ma=["30.12"], cau=[100], nguyen_ly=[])
def test_bo_quet_giao_dien_khong_keu_cho_nao_o_ba_trang_va_khong_con_trang_no(kho):
    ghim = kiem.doc_ghim(kiem.TEP_GHIM)
    tep = _tep_trang(kho)
    assert set(TRANG.values()) <= set(tep) and set(tep) <= set(kiem.tep_giao_dien(kho))
    assert kiem.quet_tep(kho, tep, ghim) == []
    assert kiem.TRANG_NO_GIAO_DIEN == ()
    assert not (kho / "may_chu" / "duong" / "tai_khoan" / "trang.html").exists(), "trang tối thiểu của lát 1.11 đã thay"


@bai("T1.17", lat="1.13", ma=["30.12"], cau=[39], nguyen_ly=[])
def test_trang_chu_dan_sang_dang_nhap_va_khong_trang_nao_co_o_tat_dang_nhap(tk, kho):
    chu_nha = co_chu(tk)
    for kh in (Khach(tk), chu_nha):
        trang = kh.goi("GET", "/").text
        assert 'href="/dang-nhap"' in trang and 'src="/trang/dang-nhap/chu.js"' in trang
    # chưa đăng nhập: đường của trang tài khoản trả 401, trang (tệp tĩnh) tự dẫn về trang đăng nhập
    assert Khach(tk).goi("GET", "/tai-khoan/toi").status_code == 403
    for t in ("web/trang/dang-nhap/chu.js", "web/trang/tai-khoan/tai-khoan.js", "web/trang/tai-khoan/thiet-bi.js"):
        assert "/dang-nhap" in (kho / t).read_text(encoding="utf-8"), t
    chu = vao_da_thay(tk)
    assert chu.goi("GET", "/tai-khoan/toi").json()["cap"] == "chu"
    # ai cũng phải đăng nhập (câu 39): không trang nào, không đường nào để tắt đăng nhập
    chu_trang = "".join((kho / t).read_text(encoding="utf-8") for t in _tep_trang(kho)).lower()
    assert "tắt đăng nhập" not in chu_trang
    assert chu.goi("POST", "/tai-khoan/tat-dang-nhap").status_code in (404, 405)
    with pytest.raises(StopIteration):
        next(d for cac in __import__("may_chu.khung.khai", fromlist=["gom_bang"]).gom_bang().values() for d in cac
             if "tat-dang-nhap" in d.duong_dan or "/auth/disable" in d.duong_dan)
