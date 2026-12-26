"""Chuông gọi người đang xem đúng cách họ chọn, kể cả dòng ghi từ trước, và mỗi khách đang đợi chỉ một dòng."""
import sqlite3

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import bao, kho


@pytest.fixture
def cho(tam):
    toi = tam.goi("GET", "/api/toi")
    nao, ma = toi["bo_nao"][0]["ma"], toi["nguoi"]["ma"]
    yield nao, ma
    kho.ghi(nao, "DELETE FROM bao")
    tam.goi("PUT", "/api/toi", goi="")


def test_doi_cach_goi_thi_dong_cu_o_chuong_doi_theo(tam, cho):
    nao, ma = cho
    bao.gui(nao, ma, "moi", f"Nhi mời {bao.NGUOI_XEM} vào dự án Tết", "Dự án nằm ở thanh bên, mục Dự án.", viec="du-an/x")
    for goi, ra in (("anh", "anh"), ("Chị", "chị"), ("cô Ba", "cô Ba"), ("", "anh chị")):
        tam.goi("PUT", "/api/toi", goi=goi)
        assert tam.goi("GET", "/api/bao")["ds"][0]["tieu_de"] == f"Nhi mời {ra} vào dự án Tết"


def test_mot_khach_doi_lau_la_mot_dong_moi_nhat(tam, cho):
    nao, ma = cho
    for i, (viec, tieu_de) in enumerate((("khach/a", "Ngọc đợi 32 phút chưa ai trả lời"), ("khach/b", "Lan cần người trả lời"), ("khach/a", "Ngọc đợi hơn hai giờ chưa ai trả lời"))):
        bao.gui(nao, ma, "can_quyet", tieu_de, "x", viec=viec, ma=f"m{i}", gop=viec)
    bao.gui(nao, ma, "can_quyet", "Ngọc muốn đặt hàng", "2 trà đào", viec="khach/a")
    r = tam.goi("GET", "/api/bao")
    assert [b["tieu_de"] for b in r["ds"]] == ["Ngọc muốn đặt hàng", "Ngọc đợi hơn hai giờ chưa ai trả lời", "Lan cần người trả lời"]
    assert kho.mot(nao, "SELECT count(*) n FROM bao WHERE da_doc=0")["n"] == 3


def test_nhan_cua_loi_moi_va_cua_khach_doi(p, tam, cho):  # noqa: F811
    nao, ma = cho
    tam.goi("PUT", "/api/toi", goi="chị")
    bao.gui(nao, ma, "moi", f"Nhi mời {bao.NGUOI_XEM} vào dự án Tết", "Dự án nằm ở thanh bên, mục Dự án.", viec="du-an/x")
    bao.gui(nao, ma, "can_quyet", "Ngọc đợi 32 phút chưa ai trả lời", "x", viec="khach/a", gop="khach/a")
    p.locator(".nut-chuong").click()
    dong = p.locator(".chuong-ds li")
    expect(dong.filter(has_text="Nhi mời chị vào dự án Tết")).to_contain_text("Lời mời ·")
    expect(dong.filter(has_text="Ngọc đợi 32 phút")).to_contain_text("Khách đợi ·")


def test_so_cu_chuyen_mot_lan_khong_mat_dong_nao(tmp_path, monkeypatch):
    monkeypatch.setattr(kho, "goc", tmp_path)
    monkeypatch.setattr(kho, "_da_nang", {})
    so_buoc = next(i for i, b in enumerate(kho.NANG_SO) if "bao_gop" in b)
    con = sqlite3.connect(tmp_path / "dung.db")
    con.create_function("bo_dau", 1, kho.bo_dau, deterministic=True)
    con.executescript("".join(b + ";" for b in kho.NANG_SO[:so_buoc]) + f"PRAGMA user_version={so_buoc};")
    cu = [("ket_qua", "Tâm mời anh chị vào dự án Quán vào dự án mới", "Mở trang Trò chuyện, dự án nằm ở cột bên trái.", "", "du-an/d"),
          ("ket_qua", "Tâm mời anh chị vào team Ra mắt", "Lo ngày khai trương", "h1", ""),
          ("can_quyet", "Team Ra mắt: Viết bài có phần cần chị quyết", "x", "h1", "v1"),
          ("can_quyet", "Team Ra mắt: Viết bài xong, đợi anh chị nghiệm thu", "x", "h1", "v2"),
          ("can_quyet", "Chưa đạt, cần anh xem: Bảng tuần, bước Soát", "x", "", "v3"),
          ("ket_qua", "Kho a/b có bản mới", "Kỹ năng hay ứng dụng anh chị lấy từ đó vừa được tác giả sửa. Vào Kho Zero để xem khác gì rồi mới cập nhật.", "", ""),
          ("can_quyet", "Ngọc đợi 1 giờ 12 phút chưa ai trả lời", "x", "", "khach/a"),
          ("can_quyet", "Ngọc đợi hơn hai giờ chưa ai trả lời", "x", "", "khach/a"),
          ("can_quyet", "Ngọc muốn đặt hàng", "x", "", "khach/a"),
          ("nhac", "Nhắc: mời anh chị Lan vào dự án", "Mẹ dặn mời anh chị sang", "", "v4")]
    for i, (loai, tieu_de, chu, ht, viec) in enumerate(cu):
        con.execute("INSERT INTO bao(ma, nguoi, loai, tieu_de, chu, hoi_thoai, viec, luc) VALUES(?, 'n1', ?, ?, ?, ?, ?, '2026-12-25T10:00:00+07:00')", (f"b{i}", loai, tieu_de, chu, ht, viec))
    con.commit()
    con.close()
    (tmp_path / "bo_nao" / "cu").mkdir(parents=True)
    (tmp_path / "dung.db").rename(tmp_path / "bo_nao" / "cu" / "so.db")
    monkeypatch.setattr(bao, "anh", lambda _: "sếp")
    ds = bao.danh_sach("cu", "n1")["ds"]
    assert [b["tieu_de"] for b in ds] == ["Nhắc: mời anh chị Lan vào dự án", "Ngọc muốn đặt hàng", "Ngọc đợi hơn hai giờ chưa ai trả lời", "Kho a/b có bản mới", "Chưa đạt, cần sếp xem: Bảng tuần, bước Soát",
                                          "Team Ra mắt: Viết bài xong, đợi sếp nghiệm thu", "Team Ra mắt: Viết bài có phần cần sếp quyết", "Tâm mời sếp vào team Ra mắt", "Tâm mời sếp vào dự án Quán vào dự án mới"]
    assert [b["loai"] for b in ds[-2:]] == ["moi", "moi"] and ds[-1]["chu"] == "Dự án nằm ở thanh bên, mục Dự án." and ds[-2]["chu"] == "Lo ngày khai trương"
    assert ds[3]["chu"].startswith("Kỹ năng hay ứng dụng sếp lấy từ đó") and ds[0]["chu"] == "Mẹ dặn mời anh chị sang"
    assert kho.mot("cu", "SELECT count(*) n FROM bao")["n"] == len(cu)  # dòng cũ hơn của cùng một khách vẫn còn trong sổ
    kho.dong()
