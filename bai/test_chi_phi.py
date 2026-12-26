"""Chi phí: tổng khớp vết từng câu kể cả lượt nền, tách đúng nguồn, nhắc trần đúng một lần, người khác không xem được."""
import json
import time

import pytest

from zero import kho
from zero.mang import bang_viec, cong_su


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def doi(dung):
    han = time.monotonic() + 15
    while not (kq := dung()):
        assert time.monotonic() < han, "đợi quá lâu"
        time.sleep(0.03)
    return kq


def bao(tam, chu):
    return [b for b in tam.goi("GET", "/api/bao")["ds"] if chu in b["tieu_de"]]


def test_tong_khop_vet_va_tach_dung_nguon(tam, nhi, nao):
    ke = cong_su.them(nao, "Kế toán", "Xem sổ.", "Ghi rõ kỳ.")
    ht, _ = tam.gui("noi chào")
    doi(lambda: tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["trang_thai"] == "xong")
    tam.hoi("noi thêm", ht)
    tam.hoi("zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": "Kế toán", "giao": "noi Lãi 5%."}]}, ensure_ascii=False))
    v = tam.goi("POST", "/api/viec", ten="Bảng sáng", loi_giao="noi Không có gì mới.", kieu="lam", lich={"kieu": "ngay", "gio": "03:00"})
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    doi(lambda: (next(x for x in tam.goi("GET", "/api/viec") if x["ma"] == v["ma"])["gan_nhat"] or {}).get("trang_thai") == "xong")
    tam.hoi("Từ nay báo cáo gửi trước chín giờ sáng nhé, tôi cần đọc sớm.\nnhớ: " + json.dumps({"chu": "báo cáo gửi trước chín giờ sáng"}, ensure_ascii=False))
    doi(lambda: kho.mot("", "SELECT 1 FROM cp_nen WHERE viec='Nhặt điều cần nhớ'"))
    nhi.hoi("noi việc của Nhi")
    time.sleep(0.2)
    r = tam.goi("GET", "/api/chi-phi?ngay=7")
    vet = lambda b: sum(json.loads(t["vet"]).get("tien", 0) for t in kho.doc(b, "SELECT vet FROM tin WHERE vai='zero'"))
    nen = lambda b: kho.mot("", "SELECT ifnull(sum(tien), 0) t FROM cp_nen WHERE nao=?", b)["t"]
    nao_nhi = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert r["tong"] == pytest.approx(vet(nao) + nen(nao), abs=1e-4) and r["tong"] > 0.05
    assert r["ca_may"] == pytest.approx(r["tong"] + vet(nao_nhi) + nen(nao_nhi), abs=1e-4) == pytest.approx(r["hom_nay"], abs=1e-4)
    assert sum(x["tien"] for x in r["nguon"]) == pytest.approx(r["tong"], abs=1e-4) == pytest.approx(sum(x["tien"] for x in r["ngay"]), abs=1e-4)
    assert {x["ten"] for x in r["nguon"]} == {"Trò chuyện", "Phần việc giao", "Việc theo lịch", "Việc nền"}
    assert {"Bảng sáng", "Nhặt điều cần nhớ"} <= {x["ten"] for x in r["viec"]} and {"Zero", "Kế toán"} == {x["ten"] for x in r["chuyen_gia"]}
    assert "Nhi" not in json.dumps({k: v for k, v in r.items() if k != "bo_nao"}, ensure_ascii=False) and len(r["ton"]) == 3
    assert ke and nhi.goi("GET", "/api/chi-phi", ma=403)


def test_tien_tra_loi_khach_nam_trong_chi_phi(tam, nao):
    r = tam.goi("GET", "/api/chi-phi?ngay=7")
    kho.them(nao, "bk_luot", bot="b", cuoc="c", ket="gui", model="haiku", ms=1, tien=0.06, luc=kho.bay_gio())
    kho.them(nao, "bk_luot", bot="b", cuoc="", ket="thu", model="", ms=0, tien=0.004, luc=kho.bay_gio())
    s = tam.goi("GET", "/api/chi-phi?ngay=7")
    assert s["tong"] - r["tong"] == pytest.approx(0.064) == pytest.approx(s["ca_may"] - r["ca_may"]) == pytest.approx(s["hom_nay"] - r["hom_nay"])
    assert "Bot khách" in {x["ten"] for x in s["nguon"]}
    from zero.mang import chi_phi
    kho.ghi(nao, "UPDATE bk_luot SET vi_sao='35 câu', tien=9 WHERE bot='b' AND ket='thu'")
    assert chi_phi.tong_hop(nao, 7)["ton"][0]["gom"] in ("Trả lời khách 1 câu, chạy bộ đề của bot khách 1 lượt (35 câu mỗi lượt)", "Chạy bộ đề của bot khách 1 lượt (35 câu mỗi lượt), trả lời khách 1 câu")
    kho.ghi(nao, "DELETE FROM bk_luot WHERE bot='b'")


def test_viec_hay_chay_ma_khong_co_gi_moi_thi_khuyen_gian_lich():
    from zero.mang import chi_phi
    x = {"tien": 0.2, "vao": 9000, "dem": 0, "ra": 10, "nguon": "lich", "viec": "v1", "ten_viec": "Canh giá", "hoi_thoai": "h", "cuoc": "", "model": "m"}
    t = chi_phi.ton_nhat([{**x, "im": i > 1} for i in range(8)], 7)[0]
    assert t["ten"] == "Canh giá" and "6 trong 8 lần" in t["cach"] and "Giãn lịch" in t["cach"] and t["mo"] == "#/viec/v1"


def test_cham_tran_thi_nhac_mot_lan_va_tat_viec_tu_chay_khi_duoc_bat(tam, nao):
    tam.hoi("noi một câu")
    tam.goi("PUT", "/api/chi-phi/tran", ngay=0.001, phanh=True)
    assert len(bao(tam, "hôm nay đã tới 100%")) == 1 and bang_viec.che_do(nao) == "tat"
    tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    tam.hoi("noi thêm câu nữa")
    time.sleep(0.3)
    assert len(bao(tam, "hôm nay đã tới")) == 1 and bang_viec.che_do(nao) == "chay"  # người đã bật lại thì để yên
    tam.goi("PUT", "/api/chi-phi/tran", ma=400, ngay=-1)
    tam.goi("PUT", "/api/chi-phi/tran")


def test_goi_thang_da_dung_bao_nhieu_va_nhac_khi_gan_het(tam):
    het = int(time.time()) + 7200
    cau = lambda phan: tam.hoi("goi-thang " + json.dumps({"five_hour": {"utilization": phan, "resetsAt": het}, "seven_day": {"utilization": 0.36, "resetsAt": het + 9}}))
    cau(0.5)
    assert [(g["ten"], g["dung"], g["da_qua"]) for g in tam.goi("GET", "/api/chi-phi")["goi"]] == [("Cửa sổ 5 giờ", 0.5, False), ("Cả tuần", 0.36, False)]
    assert not bao(tam, "Gói Claude")
    cau(0.83)
    cau(0.85)
    assert [b["tieu_de"] for b in bao(tam, "Gói Claude")] == ["Gói Claude đã dùng 83% cửa sổ 5 giờ"]


def test_tien_soan_san_cho_khach_dem_rieng_voi_bot(tam, nao):
    for tien in (0.02, 0.04):
        kho.them(nao, "bk_luot", bot="s", cuoc="c", ket="ho", model="sonnet", ms=1, tien=tien, luc=kho.bay_gio())
    r = tam.goi("GET", "/api/chi-phi?ngay=1")
    x = next(x for x in r["nguon"] if x["ten"] == "Soạn sẵn cho khách")
    assert (x["tien"], x["lan"]) == (0.06, 2) and "Bot khách" not in {x["ten"] for x in r["nguon"]}
    from zero.mang import chi_phi
    t = next(t for t in chi_phi.ton_nhat([{"tien": 9.0, "vao": 0, "ra": 0, "dem": 0, "nguon": "soan", "viec": "", "ten_viec": "", "hoi_thoai": "", "cuoc": "Soạn sẵn cho khách", "model": "sonnet", "im": 0}] * 2, 7))
    assert t["gom"] == "2 câu, chừng 9,00 đô một câu" and "Tự soạn sẵn" in t["cach"] and t["mo"] == "#/khach/bot"
    kho.ghi(nao, "DELETE FROM bk_luot WHERE bot='s'")
