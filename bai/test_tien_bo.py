"""Zero giỏi lên có đo được: bài học bị nhắc lại, đề xuất ở lần thứ ba, chạy cả bộ ca, số câu phải sửa, nhắc khi đổi model."""
import time

import pytest

from zero import kho


@pytest.fixture
def hoa(dia_chi, tam, vao):
    """Mỗi bài một bộ não sạch, để số đếm không lẫn nhau."""
    ten = "Hoa " + kho.ma_moi()
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao=ten)
    return vao(ten)


def doi(k, dieu_kien, giay=10.0):
    het = time.monotonic() + giay
    while time.monotonic() < het:
        if dieu_kien(t := k.goi("GET", "/api/hoc")):
            return t
        time.sleep(0.05)
    raise AssertionError(t)


def sua(k, dung_la: str, tin: str = "", cau: str = "Giá phở bao nhiêu?") -> dict:
    """Hỏi (hoặc lấy câu trả lời đã có), chê, trả về lời đáp của máy chủ cho lần sửa đó."""
    tin = tin or k.hoi(cau)["ma"]
    kq = k.goi("POST", f"/api/tin/{tin}/sua", dung_la=dung_la)
    k.nghe(kq["tin_zero"]["ma"])
    return kq


def test_sua_trung_dieu_da_dan_thi_tinh_la_nhac_lai_khong_de_them_bai(hoa):
    lan, tin = [], ""
    for loi in ("Tiền viết gọn theo nghìn đồng", "Phải viết gọn theo nghìn chứ", "tiền dài quá, cùng ý hôm trước", "Tiền phải kèm chữ đồng và ngày bán"):
        lan.append(sua(hoa, loi, tin))
        tin = lan[-1]["tin_zero"]["ma"]
    goc, theo_chu, theo_model, khac = (kq["bai_hoc"] for kq in lan)
    assert (theo_chu["ma"], theo_chu["lan"], theo_model["ma"], theo_model["lan"]) == (goc["ma"], 1, goc["ma"], 2)
    assert khac["ma"] != goc["ma"] and khac["lan"] == 0
    ds = {b["ma"]: b["tai_pham"] for b in hoa.goi("GET", "/api/bai-hoc")}
    assert ds == {goc["ma"]: 2, khac["ma"]: 0}
    assert "cùng ý hôm trước" in hoa.hoi("loi dan")["chu"]  # lời nhắc mới nhất cũng vào lời dẫn, không mất chữ nào


@pytest.mark.parametrize("dung_la, kieu", [("Tiền viết gọn theo nghìn", "bai_hoc"), ("Tiền viết gọn, có đuôi đ", "code")])
def test_lan_thu_ba_thi_co_de_xuat_va_nguoi_quyet(hoa, dung_la, kieu):
    kq = sua(hoa, dung_la)
    ma = kq["bai_hoc"]["ma"]
    for i in range(3):
        assert not hoa.goi("GET", "/api/hoc")["de_xuat"]
        kq = sua(hoa, dung_la, kq["tin_zero"]["ma"])
        assert kq["bai_hoc"]["lan"] == i + 1
    d = doi(hoa, lambda t: t["de_xuat"])["de_xuat"][0]
    assert (d["kieu"], d["bai_hoc"], d["trang_thai"], d["vi_sao"]) == (kieu, ma, "cho", "3 lần nhắc")
    hoa.goi("POST", f"/api/de-xuat/{d['ma']}", nhan=True)
    bai, con = hoa.goi("GET", "/api/bai-hoc")[0], hoa.goi("GET", "/api/hoc")["de_xuat"]
    if kieu == "bai_hoc":
        assert (bai["dung_la"], con) == ("Bản rõ hơn", [])
    else:  # cần viết code: bài học giữ nguyên, yêu cầu nằm lại trên trang tới khi bỏ
        assert bai["dung_la"] == dung_la and (con[0]["trang_thai"], con[0]["yeu_cau"]) == ("nhan", "kiểm bằng code")
        hoa.goi("POST", f"/api/de-xuat/{d['ma']}", nhan=False)
        assert not hoa.goi("GET", "/api/hoc")["de_xuat"]


def test_che_trong_chat_dung_dieu_da_dan_thi_cung_tinh(hoa):
    ma = sua(hoa, "Ghi tiền theo triệu đồng")["bai_hoc"]["ma"]
    ht, tin = hoa.gui("Doanh thu?")
    hoa.nghe(tin)
    cuoi = hoa.nghe(hoa.gui('Sai rồi, phải ghi theo triệu đồng\nzero nho_bai_hoc {"khi_nao": "Khi nói tiền", "dung_la": "Ghi theo triệu đồng", '
                            '"loi_nguoi_dung": "phải ghi theo triệu đồng", "sai_gi": "ghi đủ số"}', ht)[1])
    assert next(s["bai_hoc"] for s in cuoi if s["kieu"] == "nho")["lan"] == 1
    assert [b["ma"] for b in hoa.goi("GET", "/api/bai-hoc")] == [ma]
    assert hoa.goi("GET", "/api/hoc")["tuan"][-1]["sua"] == 2


def test_chay_ca_bo_ca_dem_dat_va_nhac_khi_doi_model(hoa):
    assert "Chưa có quy định" in hoa.goi("POST", "/api/bai-hoc/thu-het", ma=409)["loi"]
    for loi in ("Giá phở", "bao nhiêu"):
        sua(hoa, loi)
    sua(hoa, "Không bao giờ có trong câu trả lời", cau="Giá bún?")
    t = hoa.goi("POST", "/api/bai-hoc/thu-het")
    assert (t["dang"], t["tong"]) == (True, 3)
    t = doi(hoa, lambda t: not t["thu_het"]["dang"])
    assert (t["thu_het"]["xong"], t["thu_het"]["dat"], t["nhac"]) == (3, 2, None)
    bo = hoa.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.ghi(bo, "UPDATE lan_thu SET may='gia-0, Claude Code 9.8'")
    assert hoa.goi("GET", "/api/hoc")["nhac"] == {"cu": "gia-0, Claude Code 9.8", "moi": "gia-1, Claude Code 9.9"}


def test_so_cau_phai_sua_theo_tuan(hoa):
    for _ in range(3):
        hoa.hoi("Câu thường")
    sua(hoa, "Khác đi")
    tuan = hoa.goi("GET", "/api/hoc")["tuan"]
    assert len(tuan) == 8 and (tuan[-1]["tra_loi"], tuan[-1]["sua"]) == (5, 1) and tuan[0]["tra_loi"] == 0


def test_dong_da_nho_con_do_khi_mo_lai_va_xoa_thi_lay_lai_duoc(hoa):
    kq = sua(hoa, "Ghi giá có dấu chấm")
    ma, ht = kq["bai_hoc"]["ma"], hoa.goi("GET", "/api/hoi-thoai")[0]["ma"]

    def o_tin():
        return [b["dung_la"] for b in hoa.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["bai_hoc"]]
    assert o_tin() == ["Ghi giá có dấu chấm"]
    hoa.goi("DELETE", f"/api/bai-hoc/{ma}")
    assert o_tin() == [] and not hoa.goi("GET", "/api/bai-hoc") and "dấu chấm" not in hoa.hoi("loi dan")["chu"]
    hoa.goi("POST", f"/api/bai-hoc/{ma}/lay-lai")
    assert o_tin() == ["Ghi giá có dấu chấm"] and "dấu chấm" in hoa.hoi("loi dan")["chu"]
