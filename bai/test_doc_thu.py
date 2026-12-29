"""Đọc thư, soạn sẵn: hộp thư nối xong thì màn chào mời một câu, bật là Zero đọc ngay, và không thư nào tự đi."""
import json
import time

import pytest
from playwright.sync_api import expect
from test_nguoi_ngoai import MAY
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import doc_thu


def noi(k, *co):
    return k.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Thư văn phòng": {"command": MAY[0], "args": [MAY[1], *co]}}}))


@pytest.fixture
def thu(tam):
    k = noi(tam, "--hop-thu")
    yield k["ma"]
    for v in tam.goi("GET", "/api/doc-thu"):
        if v["ma"] == k["ma"] and v["viec"]:
            tam.goi("DELETE", f"/api/viec/{v['viec']}")
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_ung_dung_khong_phai_hop_thu_thi_khong_moi(tam):
    k = noi(tam)
    assert k["ma"] not in [x["ma"] for x in tam.goi("GET", "/api/doc-thu")]
    tam.goi("POST", f"/api/doc-thu/{k['ma']}", 404, bat=True)
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_bat_la_doc_ngay_moi_lan_gui_deu_cho_bam_tat_la_thoi(tam, thu):
    b = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    viec = tam.goi("POST", f"/api/doc-thu/{thu}", bat=True)["viec"]
    assert tam.goi("POST", f"/api/doc-thu/{thu}", bat=True)["viec"] == viec, "bấm hai lần vẫn một việc"
    v = kho.mot(b, "SELECT quyen, bat FROM viec WHERE ma=?", viec)
    assert v["quyen"] == "de_xuat" and v["bat"]
    assert kho.mot(b, "SELECT 1 FROM lan_chay WHERE viec=?", viec), "không đợi tới thư mới: lần đầu chạy ngay"
    assert next(x for x in tam.goi("GET", "/api/doc-thu") if x["ma"] == thu)["bat"]
    tam.goi("POST", f"/api/doc-thu/{thu}", bat=False)
    x = next(x for x in tam.goi("GET", "/api/doc-thu") if x["ma"] == thu)
    assert not x["bat"] and not x["moi"]


def test_man_chao_moi_mot_lan_de_sau_thi_thoi(p, thu):  # noqa: F811
    p.goto("/#/tro-chuyen")
    o = p.get_by_role("region", name="Đọc thư, soạn sẵn")
    expect(o).to_contain_text("Không thư nào tự đi")
    o.get_by_role("button", name="Để sau").click()
    expect(o).to_have_count(0)
    p.reload()
    expect(p.locator(".goi-y li").first).to_be_visible()
    expect(o).to_have_count(0)


# ---------- chuẩn bị trước cuộc hẹn ----------
@pytest.fixture
def lich(tam):
    k = noi(tam, "--lich")
    yield k["ma"]
    for v in tam.goi("GET", "/api/viec"):
        if v["ten"] == doc_thu.TEN_HEN:
            tam.goi("DELETE", f"/api/viec/{v['ma']}")
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_noi_lich_thi_moi_chuan_bi_cuoc_hen_bat_la_chay_ngay_roi_moi_sang(p, tam, lich):  # noqa: F811
    p.goto("/#/tro-chuyen")
    o = p.get_by_role("region", name="Chuẩn bị cuộc hẹn")
    expect(o).to_contain_text("Không nhắn cho ai")
    o.get_by_role("button", name="Bật").click()
    expect(o.get_by_role("status")).to_contain_text("đang xem lịch hôm nay")
    [v] = [v for v in tam.goi("GET", "/api/viec") if v["ten"] == doc_thu.TEN_HEN]
    assert v["bat"] and v["quyen"] == "de_xuat" and v["lich"] == {"kieu": "ngay", "gio": doc_thu.GIO_HEN}
    b = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert kho.mot(b, "SELECT 1 FROM lan_chay WHERE viec=?", v["ma"])
    tam.goi("POST", f"/api/doc-thu/{lich}", bat=False)
    assert not next(x for x in tam.goi("GET", "/api/viec") if x["ma"] == v["ma"])["bat"]


def test_dong_de_sau_duoc_hien_o_man_chao(tam, thu):
    b, ma = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    viec = tam.goi("POST", f"/api/doc-thu/{thu}", bat=True)["viec"]
    het = time.monotonic() + 20
    while not (t := kho.mot(b, "SELECT t.* FROM lan_chay c JOIN tin t ON t.ma=c.tin WHERE c.viec=? AND c.trang_thai='xong'", viec)):
        assert time.monotonic() < het
        time.sleep(0.05)
    assert doc_thu.de_sau(b, ma) is None
    kho.ghi(b, "UPDATE tin SET chu=? WHERE ma=?", "Đã soạn cho chị Hạnh.\n\n- **Để sau được:** thư mời hội thảo, hoá đơn điện tháng 12.", t["ma"])
    assert tam.goi("GET", "/api/ban-sang")["sau"] == {"chu": "thư mời hội thảo, hoá đơn điện tháng 12.", "den": f"tro-chuyen/{t['hoi_thoai']}/{t['ma']}"}
