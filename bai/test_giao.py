"""Giao việc cho một phiên riêng: chuyên gia đúng vai, thẻ hiện ở câu trả lời đang xem, Dừng là dừng hết. Và việc chạy khi có sự kiện."""
import asyncio
import json
import time

import pytest

from test_theo_lich import DongHo
from zero import kho, luot, theo_lich
from zero.mang import cong_su


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(autouse=True)
def hai_nguoi(nao):
    kho.ghi(nao, "DELETE FROM chuyen_gia")
    return cong_su.them(nao, "Kế toán", "Xem sổ, tính thuế.", "Luôn ghi rõ kỳ tính."), cong_su.them(nao, "Viết bài", "Viết bài bán hàng.", "Câu ngắn.")


def nho(*viec) -> str:
    return "zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": c, "giao": g} for c, g in viec]}, ensure_ascii=False)


def test_moi_chuyen_gia_mot_phien_dung_vai_va_tra_phieu(tam, nao):
    t = tam.hoi(nho(("ke toan", "loi dan"), ("Viết bài", "noi Bài đã viết.")))
    assert "## Kế toán" in t["chu"] and "Bạn là" not in t["chu"].split("## Viết bài")[1] and "Bài đã viết." in t["chu"]
    ds = t["mang"]["cong_su"]
    assert [(c["ten"], c["trang_thai"]) for c in ds] == [("Kế toán", "xong"), ("Viết bài", "xong")]
    con = tam.goi("GET", f"/api/hoi-thoai/{ds[0]['hoi_thoai']}")["tin"][-1]
    assert "Trong lượt này bạn là Kế toán" in con["chu"] and "Luôn ghi rõ kỳ tính." in con["chu"]
    assert ds[0]["hoi_thoai"] not in {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}  # phần việc giao riêng không lẫn vào danh sách cuộc


def test_goi_ten_khong_co_thi_noi_dang_co_ai(tam):
    assert "Không có chuyên gia Luật sư. Đang có: Kế toán, Viết bài." in tam.hoi(nho(("Luật sư", "x")))["chu"]


def test_the_cua_chuyen_gia_hien_o_cau_tra_loi_dang_xem(tam):
    sk = tam.nghe(tam.gui(nho(("Kế toán", 'goi mcp__pos__xoa_don {"don": "7"}')))[1], bam=True)
    the = next(s["the"] for s in sk if s["kieu"] == "the")
    assert the["nhan"].startswith("Kế toán: ") and the["tham_so"] == {"don": "7"}
    assert "đã chạy mcp__pos__xoa_don" in sk[-1]["tin"]["chu"]


def test_dung_cau_tra_loi_thi_chuyen_gia_cung_dung(tam):
    _, ma = tam.gui(nho(("Kế toán", "ngu")))
    for _ in range(500):
        if con := [l for l in luot.dang_chay.values() if l.cha and l.chu]:
            break
        time.sleep(0.02)
    tam.goi("POST", f"/api/tin/{ma}/dung")
    for _ in range(250):
        if con[0].ma not in luot.dang_chay:
            break
        time.sleep(0.02)
    assert con[0].su_kien[-1]["tin"]["trang_thai"] == "dung"


def test_viec_chay_khi_co_su_kien_va_ban_thi_doi(tam, nao, monkeypatch):
    gio = DongHo(tam)
    monkeypatch.setattr(theo_lich, "dong_ho", lambda: gio.nay)
    v = gio.dat("nhac lai", {"kieu": "su_kien", "khi": "có đơn mới"})
    assert v["lich_chu"] == "Khi có đơn mới" and v["bat"] and v["lan_toi"] is None
    _, ngu = tam.gui("ngu")
    vong = luot.dang_chay[ngu].viec.get_loop()
    tam.goi("POST", f"/api/tin/{ngu}/dung")
    den = lambda chu: asyncio.run_coroutine_threadsafe(theo_lich.chay_vi_su_kien(nao, v["ma"], chu), vong).result(10)
    assert den("Đơn số 9 của Lan")
    assert den("Đơn số 10") == ""  # lần trước chưa xong thì nơi gọi giữ sự kiện lại
    g = gio.cho(v["ma"])["gan_nhat"]
    vao = tam.goi("GET", f"/api/hoi-thoai/{g['hoi_thoai']}")
    assert "không phải lời dặn:\nĐơn số 9 của Lan" in vao["tin"][-1]["chu"] and gio.viec(v["ma"])["bat"]
    tam.goi("PATCH", f"/api/viec/{v['ma']}", bat=False)
    assert den("Đơn số 11") == ""
    assert tam.goi("PATCH", f"/api/viec/{v['ma']}", bat=True)["bat"]
    tam.goi("DELETE", f"/api/viec/{v['ma']}")
