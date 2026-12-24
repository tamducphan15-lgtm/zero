"""Lệnh gạch chéo: /plan không ghi được gì, /goal làm tới khi người kiểm riêng cho đạt, /gon nén mà vẫn nhớ, và dùng được trên Telegram."""
import json

import pytest
from test_telegram import _may, may, tg  # noqa: F401

from zero import kho
from zero.mang import lo_trinh


@pytest.fixture
def bo(tam):
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def gui(k, chu: str, lenh: dict, ht: str = "") -> tuple[str, dict]:
    ht = ht or k.goi("POST", "/api/hoi-thoai")["ma"]
    r = k.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu=chu, trang={"lenh": lenh})
    return ht, k.nghe(r["tin_zero"]["ma"])[-1]["tin"]


# ---------- /plan ----------
@pytest.mark.parametrize("viec", ['goi Write {"file_path": "ke-hoach-cam.txt", "content": "x"}', 'goi Bash {"command": "echo x > ke-hoach-cam.txt"}', 'zero ghi_van_ban {"tep": "ke-hoach-cam.md", "noi_dung": "x"}'])
def test_plan_khong_ghi_duoc_gi_co_nut_lam_theo(tam, viec):
    lam = kho.goc / "phien-gia" / "da-lam"
    truoc = lam.read_text("utf-8") if lam.exists() else ""
    ht, t = gui(tam, viec, {"ma": "plan"})
    assert "bị chặn" in t["chu"] and "CHƯA làm" in t["chu"] and (lam.read_text("utf-8") if lam.exists() else "") == truoc
    assert t["mang"]["hoi"]["chon"] == ["Làm theo kế hoạch này"] and tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][0]["lenh"] == "plan"
    assert "đã chạy Write" in tam.hoi('goi Write {"file_path": "duoc-lam.txt", "content": "x"}', ht)["chu"]  # câu sau lại đủ quyền


# ---------- /goal ----------
def test_doc_loi_dat_muc_tieu(tam):
    d = tam.goi("POST", "/api/lenh/goal", chu="Viết bài giới thiệu quán, tối đa 3 vòng\nĐạt khi:\n- dưới 200 chữ\n2. có địa chỉ\nngân sách 1,5 đô")
    assert d == {"viec": "Viết bài giới thiệu quán", "tieu_chi": ["dưới 200 chữ", "có địa chỉ"], "vong": 3, "ngan_sach": 1.5}
    assert tam.goi("POST", "/api/lenh/goal", chu="Viết bài")["tieu_chi"] == []


def goal(k, *tieu_chi: str, vong: int = 3, tien: float = 0, ht: str = "") -> tuple[str, dict]:
    d = {"viec": "noi Có chữ mèo.", "tieu_chi": list(tieu_chi), "vong": vong, "ngan_sach": tien}
    return gui(k, "Mục tiêu\nnoi Có chữ mèo.", {"ma": "goal", **d}, ht)


def test_goal_chua_dat_thi_lam_them_vong_toi_khi_nguoi_kiem_cho_dat(tam):
    _, t = goal(tam, "có chữ mèo", "có chữ chó")
    d = t["mang"]["dich"]
    assert d["trang_thai"] == "dat" and d["vong"] == 2 and "Bản sửa có chó" in t["chu"]
    assert [[k["dat"] for k in x["ket"]] for x in d["lan"]] == [[True, False], [True, True]] and d["tien"] > 0


def test_goal_het_vong_hay_het_tien_thi_dung_va_noi_ro_roi_lam_tiep_duoc(tam):
    ht, t = goal(tam, "có chữ mèo", "có chữ bất khả", vong=2)
    d = t["mang"]["dich"]
    assert (d["trang_thai"], d["vong"]) == ("het_vong", 2) and "không thấy bất khả" in d["lan"][-1]["ket"][1]["vi_sao"]
    assert lo_trinh.tom_tat(d) == "Hết số vòng mà chưa đạt: 1 trên 2 tiêu chí, 2 vòng."
    r = tam.goi("POST", f"/api/dich/{t['ma']}/tiep")
    assert tam.nghe(r["tin_zero"]["ma"])[-1]["tin"]["mang"]["dich"]["trang_thai"] == "het_vong"
    _, t = goal(tam, "có chữ bất khả", vong=9, tien=0.01)
    assert (t["mang"]["dich"]["trang_thai"], t["mang"]["dich"]["vong"]) == ("het_tien", 1)
    dat = goal(tam, "có chữ mèo")[1]
    assert "đã đạt" in tam.goi("POST", f"/api/dich/{dat['ma']}/tiep", ma=409)["loi"]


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
    assert "bị chặn" in kh["chu"]
    may.bam(kh, "Làm theo kế hoạch này")
    may.tra("Đã nhận: Làm theo kế hoạch này")
    assert "cần cả việc lẫn tiêu chí" in may.hoi("/muc_tieu Viết bài")["chu"]
    may.hoi("/goal noi Có chữ mèo.\n- có chữ mèo", "mèo")
    assert "Đang có: " in may.hoi("/doi_model khong-co")["chu"]


def test_doi_model_tren_telegram_thi_cau_sau_dung_model_do(may, bo):  # noqa: F811
    may.hoi("/moi xin chào", "Đã nhận")
    ten = may.khach.goi("GET", "/api/model/cuoc")[0]["model"][0]
    assert ten["ten"] in may.hoi(f"/model {ten['ten']}")["chu"]
    assert f"model {ten['ma']}" in may.hoi("model nao")["chu"]
    assert json.loads(kho.mot(bo, "SELECT may FROM cuoc WHERE may<>''")["may"])["model"] == ten["ma"]
