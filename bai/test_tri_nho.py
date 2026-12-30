"""Trí nhớ: điều người dùng nói ra thì lần sau Zero biết, điều đổi thì theo điều mới, trùng tên thì hỏi, người này không thấy của người kia."""
import json
from datetime import datetime, timedelta

import pytest
from ca_tri_nho import BEN, THUONG

from zero import hoc, kho
from zero.loi import Loi
from zero.mang import tri_nho


@pytest.fixture
def ba(tam, vao):
    """Mỗi bài một người mới, bộ não trống."""
    ten = f"Ba {kho.ma_moi()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Nhà Ba")
    k = vao(ten)
    toi = k.goi("GET", "/api/toi")
    k.ma, k.bo, k.ten = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"], ten
    return k


def noi(k, chu: str, ht: str = "", loi: str = "Bên shop mình là thế này", **d) -> str:
    """Nói một điều bền, đợi người giữ sổ xem xong. Trả về mã câu trả lời."""
    ma = k.gui(f'{loi}\nnhớ: {json.dumps({"chu": chu, **d}, ensure_ascii=False)}\nnhac lai', ht)[1]
    assert k.nghe(ma)[-1]["tin"]["trang_thai"] == "xong"
    dong(k, ma)
    return ma


def co(k, chu: str, loai: str = "kinh_doanh", **d) -> str:
    """Có sẵn một điều, ghi thẳng vào sổ cho nhanh. Trả về mã điều nhớ."""
    return tri_nho.them(k.bo, k.ma, loai, chu, **d)["ma"]


def dong(k, tin: str, doi=True) -> list[dict]:
    return k.goi("POST", "/api/tri-nho/cua-tin", tin=[tin], doi=doi)["dieu"]


def so(k) -> list[dict]:
    return k.goi("GET", "/api/tri-nho")["dieu"]


def dan(k) -> str:
    return k.hoi("loi dan")["chu"]


def dem() -> int:
    tep = kho.goc / "phien-gia" / "lan-nhat"
    return len(tep.read_text()) if tep.exists() else 0


def test_bo_loc_khong_bo_sot_va_da_so_cau_thuong_dung_lai():
    assert [c for c, _ in BEN if not tri_nho.dang_xem(c)] == []
    assert sum(map(tri_nho.dang_xem, THUONG)) <= len(THUONG) * 0.15


def test_rieng_tung_nguoi_du_chung_bo_nao(ba, tam):
    kho.ghi("", "INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?, ?, 'chu')", tam.goi("GET", "/api/toi")["nguoi"]["ma"], ba.bo)
    co(ba, "Shop mình lời 40%")
    tam.http.headers["x-bo-nao"] = ba.bo
    try:
        assert so(tam) == [] and "40%" not in dan(tam)
        tam.goi("DELETE", f"/api/tri-nho/{so(ba)[0]['ma']}", ma=404)
    finally:
        del tam.http.headers["x-bo-nao"]
        kho.ghi("", "DELETE FROM vai WHERE bo_nao=? AND nguoi<>?", ba.bo, ba.ma)


def test_sua_tay_them_tay_xoa_lay_lai_trong_ba_muoi_ngay(ba):
    d = ba.goi("POST", "/api/tri-nho", loai="cua_hang", chu="Mở 9 giờ", ten="Lê Lợi", goi_khac=[" quán 1 ", ""], ma_ud={"pos": "CH1"})
    assert d["goi_khac"] == ["quán 1"]
    ba.goi("POST", "/api/tri-nho", ma=400, loai="cua_hang", chu="Không tên")
    ba.goi("PATCH", f"/api/tri-nho/{d['ma']}", chu="Mở 8 giờ")
    assert so(ba)[0]["ma_ud"] == {"pos": "CH1"} and so(ba)[0]["cu"][0]["chu"] == "Mở 9 giờ"
    ba.goi("DELETE", f"/api/tri-nho/{d['ma']}")
    assert so(ba) == [] and len(ba.goi("GET", "/api/tri-nho")["da_xoa"]) == 1
    ba.goi("POST", f"/api/tri-nho/{d['ma']}/lay-lai")
    ba.goi("DELETE", f"/api/tri-nho/{d['ma']}")
    kho.sua(ba.bo, "dieu", d["ma"], xoa_luc=(datetime.now().astimezone() - timedelta(days=31)).isoformat())
    assert ba.goi("GET", "/api/tri-nho")["da_xoa"] == []


@pytest.mark.parametrize("cau,xep,ra", [
    ("Tiệm nghỉ mùng 1 Tết", {"loai": "quyet_dinh", "chu": ""}, ("quyet_dinh", "", "Tiệm nghỉ mùng 1 Tết", False)),
    ("Hạt Rang giao cà phê hạt thứ Hai", {"loai": "nha_cung_cap", "ten": "Hạt Rang", "chu": "Giao cà phê hạt thứ Hai"}, ("nha_cung_cap", "Hạt Rang", "Giao cà phê hạt thứ Hai", False)),
    ("Tiệm mở 7 giờ", {"loai": "cua_hang", "ten": "Quán Mây", "chu": "Mở 7 giờ"}, ("kinh_doanh", "", "Tiệm mở 7 giờ", False)),  # tên model tự nghĩ ra thì không vào sổ
    ("Tiệm mở 7 giờ", None, ("kinh_doanh", "", "Tiệm mở 7 giờ", True))])
def test_viet_mot_cau_thi_zero_tu_xep_loai_model_nghi_van_nho(ba, monkeypatch, cau, xep, ra):
    async def gia(*a, **k):
        if xep is None:
            raise Loi("Model nghỉ")
        return xep
    monkeypatch.setattr(tri_nho.dong_co, "hoi_json", gia)
    d = ba.goi("POST", "/api/tri-nho/tu-xep", chu=cau)
    assert (d["loai"], d["ten"], d["chu"], d["xep_tam"]) == ra and [x["ma"] for x in so(ba)] == [d["ma"]]
    ba.goi("POST", "/api/tri-nho/tu-xep", ma=400, chu="  ")


# ---------- bài học: trần và dọn ----------
def bai(k, khi_nao, dung_la, ngay_truoc=0):
    b = hoc.them(k.bo, khi_nao, dung_la)
    kho.sua(k.bo, "bai_hoc", b["ma"], luc=(datetime.now().astimezone() - timedelta(days=ngay_truoc)).isoformat(timespec="seconds"))
    return b["ma"]


def goi_y(k) -> dict:
    return {b["ma"]: b["goi_y"] for b in k.goi("GET", "/api/bai-hoc") if b["goi_y"]}
