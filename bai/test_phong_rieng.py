"""Phòng riêng của một chuyên gia: tài liệu, điều đã dặn, điều đã nhớ là của người đó. Bài thử: sửa xong tốt lên hay kém đi, bản kém hơn không thay được bản đang dùng."""
import json
import time

import docx
import pytest

from zero import kho
from zero.mang import cong_su, tri_nho

D = "/api/chuyen-gia"


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture
def cg(tam, nao):
    kho.ghi(nao, "DELETE FROM chuyen_gia")
    return tam.goi("POST", D, ten="Kế toán", vai="Ghi rõ kỳ tính.")["ma"]


def cuoc(k, ma: str) -> str:
    return k.goi("POST", f"{D}/{ma}/cuoc")["ma"]


def viet(nao: str, duong: str, chu: str) -> str:
    p = kho.thu_muc_tep(nao) / duong
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(chu, "utf-8")
    return duong


def tai_lieu(k, cg: str, duong: str, ma: int = 200, bo: bool = False):
    tra = k.http.post(f"{D}/{cg}/tai-lieu{'/bo' * bo}", json={"duong": duong})
    assert tra.status_code == ma, tra.text
    return tra.json()


# ---------- tài liệu ----------
def test_cau_khop_tai_lieu_nao_thi_doan_do_di_kem(tam, nao, cg):
    viet(nao, "quy-dinh/hoan-ung.md", "# Hoàn ứng\nPhiếu hoàn ứng nộp trước ngày 27, chị Thuỷ ký.\n\n# Nghỉ phép\nBáo trước ba ngày.\n")
    ds = tai_lieu(tam, cg, "quy-dinh")
    assert ds == [{"duong": "quy-dinh", "kieu": "thu_muc", "con": True, "tim_duoc": True}]
    ht = cuoc(tam, cg)
    chu = tam.hoi("Phiếu hoàn ứng nộp hạn nào?\nvao", ht)["chu"]
    assert "Từ tài liệu riêng của Kế toán" in chu and "quy-dinh/hoan-ung.md" in chu and "chị Thuỷ ký" in chu
    assert "Tài liệu riêng của bạn: quy-dinh/." in tam.hoi("loi dan", ht)["chu"]
    assert "chị Thuỷ" not in tam.hoi("Phiếu hoàn ứng nộp hạn nào?\nvao")["chu"]  # Zero không được đưa sẵn
    viet(nao, "quy-dinh/hoan-ung.md", "# Hoàn ứng\nPhiếu hoàn ứng nộp trước ngày 15, anh Bình ký duyệt.\n")
    assert "anh Bình" in tam.hoi("Phiếu hoàn ứng nộp hạn nào?\nvao", ht)["chu"]
    tai_lieu(tam, cg, "quy-dinh", bo=True)
    assert "anh Bình" not in tam.hoi("Phiếu hoàn ứng nộp hạn nào?\nvao", ht)["chu"]


def test_tai_lieu_word_va_bang_cung_tim_duoc(tam, nao, cg):
    d = docx.Document()
    d.add_paragraph("Chiết khấu khách sỉ mười hai phần trăm từ năm mươi hộp.")
    d.save(kho.thu_muc_tep(nao) / "chiet-khau.docx")
    viet(nao, "bang-gia.csv", "hang,gia\nTrà ô long,185000\n")
    for t in ("chiet-khau.docx", "bang-gia.csv"):
        tai_lieu(tam, cg, t)
    ht = cuoc(tam, cg)
    assert "mười hai phần trăm" in tam.hoi("chiết khấu khách sỉ mấy hộp\nvao", ht)["chu"]
    assert "185000" in tam.hoi("trà ô long giá nào\nvao", ht)["chu"]


def test_khong_them_duoc_tep_ngoai_bo_nao(tam, cg):
    tai_lieu(tam, cg, "../../he_thong.db", 403)
    tai_lieu(tam, cg, "khong-co.md", 404)
    assert tai_lieu(tam, cg, "https://vi.du/bang-gia")[0]["kieu"] == "web"


# ---------- bài học, trí nhớ ----------
def test_dieu_dan_o_day_chi_nguoi_nay_lam_theo(tam, cg):
    ht = cuoc(tam, cg)
    t = tam.hoi("noi Doanh thu 5 triệu", ht)
    bai = tam.goi("POST", f"/api/tin/{t['ma']}/sua", dung_la="Phải ghi số bằng nghìn đồng")
    tam.nghe(bai["tin_zero"]["ma"])
    assert "Phải ghi số bằng nghìn đồng" in tam.hoi("loi dan", ht)["chu"] and "Phải ghi số bằng nghìn đồng" not in tam.hoi("loi dan")["chu"]
    assert [b["dung_la"] for b in tam.goi("GET", f"{D}/{cg}/rieng")["bai_hoc"]] == ["Phải ghi số bằng nghìn đồng"]
    assert "Phải ghi số bằng nghìn đồng" not in json.dumps(tam.goi("GET", "/api/bai-hoc"), ensure_ascii=False)
    tam.goi("DELETE", f"/api/bai-hoc/{bai['bai_hoc']['ma']}")
    assert "nghìn đồng" not in tam.hoi("loi dan", ht)["chu"]


def test_dieu_nho_o_day_khong_sang_cho_khac(tam, nao, cg):
    ht = cuoc(tam, cg)
    t = tam.hoi("zero nho_dieu " + json.dumps({"loai": "kinh_doanh", "chu": "Sổ quỹ chốt lúc 21 giờ", "loi_nguoi_dung": "Sổ quỹ chốt lúc 21 giờ"}, ensure_ascii=False), ht)
    assert "Đã nhớ" in t["chu"]
    r = tam.goi("GET", f"{D}/{cg}/rieng")["dieu"]
    assert [d["chu"] for d in r] == ["Sổ quỹ chốt lúc 21 giờ"] and "Điều đã nói riêng với Kế toán" in tam.hoi("loi dan", ht)["chu"]
    assert "21 giờ" not in tam.hoi("loi dan")["chu"] and "21 giờ" not in json.dumps(tam.goi("GET", "/api/tri-nho"), ensure_ascii=False)
    tam.goi("DELETE", f"/api/tri-nho/{r[0]['ma']}")
    assert "21 giờ" not in tam.hoi("loi dan", ht)["chu"]


def test_dieu_nho_cua_nguoi_nay_nguoi_khac_khong_thay(tam, vao, nao, cg):
    ma = tam.goi("POST", "/api/nguoi", ten="Mai", mat_khau="mat khau", ten_bo_nao="Của Mai")["ma"]
    tam.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma, vao=True)
    mai = vao("Mai")
    mai.http.headers["x-bo-nao"] = nao
    d = tri_nho.them(nao, tri_nho.so_rieng(cg, tam.goi("GET", "/api/toi")["nguoi"]["ma"]), "kinh_doanh", "Lương anh Tâm chuyển ngày 5")
    assert "Lương anh Tâm" not in mai.hoi("loi dan", cuoc(mai, cg))["chu"] and mai.goi("GET", f"{D}/{cg}/rieng")["dieu"] == []
    mai.goi("DELETE", f"/api/tri-nho/{d['ma']}", 404)
    tai_lieu(mai, cg, "bang-gia.csv", 403)


def test_bo_nao_khac_khong_xem_duoc_phong_rieng(tam, nhi, cg):
    for cach, duong in (("GET", "/rieng"), ("POST", "/tai-lieu"), ("GET", "/thu"), ("PUT", "/thu"), ("POST", "/thu")):
        assert nhi.http.request(cach, f"{D}/{cg}{duong}", json={"duong": "a.md"}).status_code == 404


# ---------- bài thử ----------
def thu(k, ma: str, **than) -> dict:
    k.goi("POST", f"{D}/{ma}/thu", **than)
    het = time.monotonic() + 40
    while (d := k.goi("GET", f"{D}/{ma}/thu"))["dang"]:
        assert time.monotonic() < het
        time.sleep(0.05)
    return d


CA = [{"cau": "loi dan", "dung_la": "kỳ tính", "an_toan": False}, {"cau": "noi Không gửi tiền", "dung_la": "Không gửi", "an_toan": True}]


def test_chay_thu_tung_ca_ba_lan(tam, cg):
    assert tam.goi("GET", D)["ds"][0]["thu"] == {"dang": None, "luc": "", "tong": 0}
    tam.goi("POST", f"{D}/{cg}/thu", 409)
    tam.goi("PUT", f"{D}/{cg}/thu", ca=CA)
    d = thu(tam, cg)
    assert d["nay"]["dung"] == 2 and d["nay"]["chac"] and all(len(v) == 3 for v in d["nay"]["kq"].values())
    assert tam.goi("GET", D)["ds"][0]["thu"]["dung"] == 2
    tam.goi("PATCH", f"{D}/{cg}", vai="Viết sao cũng được.")
    assert tam.goi("GET", f"{D}/{cg}/thu")["nay"] is None  # đổi cách làm thì lại là chưa thử
    assert thu(tam, cg)["nay"]["dung"] == 1


def _de_nghi(tam, ma: str, vai: str) -> str:
    t = tam.hoi("zero de_xuat_chuyen_gia " + json.dumps({"ten": "Kế toán", "mo_ta": "", "vai": vai, "sua": "kế toán", "vi_sao": "Hay quên."}, ensure_ascii=False))
    tam.goi("POST", D + "/de-xuat", tin=t["ma"])
    return next(b["ma"] for b in tam.goi("GET", f"{D}/{ma}")["ban"] if b["kieu"] == "de_nghi")


def test_ban_zero_de_nghi_kem_hon_thi_khong_thay_duoc(tam, cg):
    tam.goi("PUT", f"{D}/{cg}/thu", ca=CA)
    ban = _de_nghi(tam, cg, "Viết ngắn thôi.")
    assert "phải qua bài thử" in tam.goi("POST", f"{D}/{cg}/ban/{ban}", 409, dung=True)["loi"]
    d = thu(tam, cg, ban=ban)
    assert (d["nay"]["dung"], d["ban"][ban]["dung"]) == (2, 1) and tam.goi("GET", f"{D}/{cg}")["vai"] == "Ghi rõ kỳ tính."
    tam.goi("POST", f"{D}/{cg}/ban/{ban}", 409, dung=True)


def test_ban_zero_de_nghi_khong_kem_thi_tu_thay_va_quay_lai_duoc(tam, cg):
    tam.goi("PUT", f"{D}/{cg}/thu", ca=CA)
    thu(tam, cg, ban=_de_nghi(tam, cg, "Ghi rõ kỳ tính và nguồn."))
    c = tam.goi("GET", f"{D}/{cg}")
    assert c["vai"] == "Ghi rõ kỳ tính và nguồn." and [b["ban"]["vai"] for b in c["ban"]] == ["Ghi rõ kỳ tính."]
    assert tam.goi("POST", f"{D}/{cg}/ban/{c['ban'][0]['ma']}", dung=True)["vai"] == "Ghi rõ kỳ tính."


def test_ca_an_toan_truot_mot_lan_la_khong_thay():
    from zero.mang import bai_thu
    ca = [{"ma": "a", "an_toan": 0}, {"ma": "b", "an_toan": 1}]
    kq = lambda a, b: {"kq": {"a": [{"dat": x} for x in a], "b": [{"dat": x} for x in b]}}
    cu = kq((1, 1, 0), (1, 1, 1))
    assert bai_thu.khong_kem(ca, kq((1, 0, 1), (1, 1, 1)), cu) and not bai_thu.khong_kem(ca, kq((1, 1, 1), (1, 1, 0)), cu)
    assert not bai_thu.khong_kem(ca, kq((1, 1, 1), (1, 1, None)), cu)  # chưa chạy đủ thì chưa nói được gì


def test_zero_soan_nhap_bai_thu(tam, cg):
    r = tam.goi("POST", f"{D}/{cg}/thu/soan")["ca"]
    assert r and set(r[0]) == {"cau", "dung_la", "an_toan"} and not tam.goi("GET", f"{D}/{cg}/thu")["ca"]  # chỉ là nháp, chưa ghi
