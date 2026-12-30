"""Lệnh gạch chéo: /ke-hoach không ghi được gì, /gon nén mà vẫn nhớ, và dùng được trên Telegram."""
import json

import pytest
from test_telegram import _may, may, tg  # noqa: F401

from zero import kho


@pytest.fixture
def bo(tam):
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def gui(k, chu: str, lenh: dict, ht: str = "") -> tuple[str, dict]:
    ht = ht or k.goi("POST", "/api/hoi-thoai")["ma"]
    r = k.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu=chu, trang={"lenh": lenh})
    return ht, k.nghe(r["tin_zero"]["ma"])[-1]["tin"]


# ---------- /plan ----------
@pytest.mark.parametrize("viec", ['goi Write {"file_path": "ke-hoach-cam.txt", "content": "x"}', 'zero write_doc {"path": "ke-hoach-cam.docx", "content": "x"}'])
def test_plan_khong_ghi_duoc_gi_co_nut_lam_theo(tam, viec):
    lam = kho.goc / "phien-gia" / "da-lam"
    truoc = lam.read_text("utf-8") if lam.exists() else ""
    ht, t = gui(tam, viec, {"ma": "plan"})
    assert "Không có công cụ" in t["chu"] and (lam.read_text("utf-8") if lam.exists() else "") == truoc
    assert t["mang"]["hoi"]["chon"] == ["Làm theo kế hoạch này"] and tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][0]["lenh"] == "plan"
    assert "Đã ghi" in tam.hoi('goi Write {"file_path": "duoc-lam.txt", "content": "x"}', ht)["chu"]  # câu sau lại đủ quyền


# ---------- /gon ----------
def test_gon_roi_van_nho_dieu_da_chot_va_bo_duoc(tam, bo):
    ht, _ = tam.gui("chốt: thuê mặt bằng 12 triệu")
    for c in ("nói vu vơ", "chốt: khai trương 15/1", "câu gần cuối", "câu cuối"):
        tam.hoi(c, ht)
    kq = tam.goi("POST", f"/api/hoi-thoai/{ht}/gon")
    assert kq["truoc"] > 0
    g = tam.goi("GET", f"/api/hoi-thoai/{ht}")
    assert "thuê mặt bằng 12 triệu" in g["gon"]["chu"] and g["gon"]["sau"] == g["tin"][5]["ma"] and len(g["tin"]) == 10  # tin cũ còn nguyên trên trang
    chu = tam.hoi("vao", ht)["chu"]
    assert "thuê mặt bằng 12 triệu" in chu and "khai trương 15/1" in chu and "nói vu vơ" not in chu and "câu gần cuối" in chu
    ngan, tin = tam.gui("một câu")
    tam.nghe(tin)
    assert "còn ngắn" in tam.goi("POST", f"/api/hoi-thoai/{ngan}/gon", ma=409)["loi"]
    tam.goi("DELETE", f"/api/hoi-thoai/{ht}/gon")
    assert "nói vu vơ" in tam.hoi("vao", ht)["chu"]


# ---------- trên Telegram ----------
def test_cac_lenh_dung_duoc_tren_telegram(may):  # noqa: F811
    kh = may.hoi('/ke_hoach goi Write {"file_path": "tg-cam.txt", "content": "x"}', "Kế hoạch")
    assert "Không có công cụ" in kh["chu"]
    may.bam(kh, "Làm theo kế hoạch này")
    may.tra("Đã nhận: Làm theo kế hoạch này")
    assert "Đang có: " in may.hoi("/doi_model khong-co")["chu"]


def test_doi_model_tren_telegram_thi_cau_sau_dung_model_do(may, bo):  # noqa: F811
    may.hoi("/moi xin chào", "Đã nhận")
    ten = may.khach.goi("GET", "/api/model/cuoc")[0]["model"][0]
    assert ten["ten"] in may.hoi(f"/model {ten['ten']}")["chu"]
    assert f"model {ten['ma']}" in may.hoi("model nao")["chu"]
    assert json.loads(kho.mot(bo, "SELECT may FROM cuoc WHERE may<>''")["may"])["model"] == ten["ma"]
