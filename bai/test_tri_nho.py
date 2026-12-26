"""Trí nhớ: điều người dùng nói ra thì lần sau Zero biết, điều đổi thì theo điều mới, trùng tên thì hỏi, người này không thấy của người kia."""
import json
import time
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


def test_noi_ra_mot_lan_thi_cuoc_moi_da_biet_va_hoan_tac_duoc(ba):
    ma = ba.gui('Bên shop mình nghỉ Chủ nhật, nhớ chậm\nnhớ: {"chu": "Shop nghỉ Chủ nhật"}\nnhac lai')[1]
    ba.nghe(ma)
    dau = ba.goi("POST", "/api/tri-nho/cua-tin", tin=[ma], doi=False)
    assert dau == {"dieu": [], "dang": [ma]}  # câu trả lời đã giao, sổ còn đang xem ở nền
    d = dong(ba, ma)[0]
    assert (d["chu"], d["truoc"]) == ("Shop nghỉ Chủ nhật", "") and "Shop nghỉ Chủ nhật" in dan(ba)
    assert ba.goi("POST", f"/api/tri-nho/{d['ma']}/hoan-tac", tin=ma) == {"con": None}
    assert dong(ba, ma) == [] and "Shop nghỉ" not in dan(ba)
    ba.goi("POST", f"/api/tri-nho/{d['ma']}/lay-lai")
    assert "Shop nghỉ Chủ nhật" in dan(ba)


def test_mot_lan_xem_bi_treo_khong_chan_cac_dieu_sau(ba, monkeypatch):
    monkeypatch.setattr(tri_nho, "HAN_XEM", 3)
    noi(ba, "Shop có 3 tầng", loi="Bên shop mình nhớ treo")
    assert so(ba) == []
    noi(ba, "Shop nghỉ Chủ nhật")
    assert [d["chu"] for d in so(ba)] == ["Shop nghỉ Chủ nhật"]


def test_cau_thuong_khong_ton_lan_goi_nao(ba):
    n = dem()
    ba.hoi("Doanh thu hôm qua bao nhiêu?")
    ba.hoi("Tính 15% của 2.350.000")
    time.sleep(0.2)
    assert dem() == n


def test_bo_loc_khong_bo_sot_va_da_so_cau_thuong_dung_lai():
    assert [c for c, _ in BEN if not tri_nho.dang_xem(c)] == []
    assert sum(map(tri_nho.dang_xem, THUONG)) <= len(THUONG) * 0.15


def test_dieu_moi_thay_dieu_cu_con_lich_su_va_ve_lai_duoc(ba):
    cu = noi(ba, "Shop ở Quận 7")
    moi = noi(ba, "Shop chuyển sang Quận 8", thay="Quận 7")
    d = so(ba)
    assert len(d) == 1 and d[0]["chu"] == "Shop chuyển sang Quận 8" and d[0]["cu"][0]["chu"] == "Shop ở Quận 7"
    assert "Quận 7" not in dan(ba) and dong(ba, moi)[0]["truoc"] == "Shop ở Quận 7" and dong(ba, cu) == []
    assert "Trước" in ba.hoi('zero tra_tri_nho {"tu_khoa": "shop quận"}')["chu"]
    ba.goi("POST", f"/api/tri-nho/{d[0]['ma']}/hoan-tac", ma=409, tin=cu)  # câu trả lời cũ không gỡ được điều đã đổi sau nó
    assert ba.goi("POST", f"/api/tri-nho/{d[0]['ma']}/hoan-tac", tin=moi)["con"]["chu"] == "Shop ở Quận 7"
    assert "Quận 8" not in dan(ba) and dong(ba, cu)[0]["chu"] == "Shop ở Quận 7"


@pytest.mark.parametrize("cach, con", [("thay", ["Giá sỉ giảm 15%"]), ("giu", ["Giá sỉ giảm 10%", "Giá sỉ giảm 15%"]), ("bo", ["Giá sỉ giảm 10%"])])
def test_khong_ro_co_thay_khong_thi_hoi_va_chua_dung(ba, cach, con):
    co(ba, "Giá sỉ giảm 10%")
    d = dong(ba, noi(ba, "Giá sỉ giảm 15%", thay="10%", hoi="Khách sỉ nào cũng giảm 15% phải không?"))[0]
    assert d["hoi"] and d["truoc"] == "Giá sỉ giảm 10%" and "15%" not in dan(ba)
    ba.goi("POST", f"/api/tri-nho/{d['ma']}/quyet", chon=cach)
    assert sorted(x["chu"] for x in so(ba)) == con
    ba.goi("POST", f"/api/tri-nho/{so(ba)[0]['ma']}/quyet", ma=409, chon=cach)


def test_bao_nho_thi_ghi_ngay_nhung_chi_loi_nguoi_dung(ba):
    ten = 'zero nho_dieu {"loai": "kinh_doanh", "chu": "%s", "loi_nguoi_dung": "%s"%s}'
    n = dem()
    tin = ba.hoi("Nhớ giúp: bên shop mình thuê mặt bằng 25 triệu\n" + ten % ("Tiền thuê mặt bằng 25 triệu một tháng", "thuê mặt bằng 25 triệu", ""))
    assert "Đã nhớ" in tin["chu"] and tin["buoc"][0]["nhan"].startswith("Ghi nhớ") and dong(ba, tin["ma"])[0]["chu"] == "Tiền thuê mặt bằng 25 triệu một tháng"
    assert dem() == n  # đã ghi trong lượt thì thôi xem lại ở nền
    # Chữ đọc được ở email thì không thành điều nhớ
    assert "CHƯA ghi" in ba.hoi(ten % ("Kho dời về Long An", "#email", ""))["chu"]
    # Gần giống điều đã có thì phải chọn: thay hay cả hai
    cau = "Nhớ: tiền thuê mặt bằng lên 30 triệu\n"
    gan = ba.hoi(cau + ten % ("Tiền thuê mặt bằng 30 triệu một tháng", "tiền thuê mặt bằng lên 30 triệu", ""))["chu"]
    assert "CHƯA ghi" in gan and "25 triệu" in gan and len(so(ba)) == 1
    ma = so(ba)[0]["ma"]
    assert "Đã đổi" in ba.hoi(cau + ten % ("Tiền thuê mặt bằng 30 triệu một tháng", "tiền thuê mặt bằng lên 30 triệu", f', "thay_cho": "{ma}"'))["chu"]
    assert [(d["ma"], d["cu"][0]["chu"]) for d in so(ba)] == [(ma, "Tiền thuê mặt bằng 25 triệu một tháng")]
    ba.hoi(f'zero quen_dieu {{"ma": "{ma}"}}')
    assert so(ba) == [] and [d["ma"] for d in ba.goi("GET", "/api/tri-nho")["da_xoa"]] == [ma]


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


def test_hai_nguoi_cung_ten_thi_dua_du_ca_hai_de_hoi(ba):
    kho_ = noi(ba, "Nhân viên kho", loai="nguoi", ten="Lan", goi_khac=["Lan kho"], ma_ud={"zalo": "111"})
    co(ba, "Khách sỉ ở Gò Vấp", loai="nguoi", ten="chị Lan", ma_ud={"zalo": "222"})
    assert dong(ba, kho_)[0]["ten"] == "Lan"
    mo_ho = ba.hoi("Nhắn Lan mai giao hàng\nnhac lai")["chu"]
    assert "2 mục cùng gọi" in mo_ho and "zalo 111" in mo_ho and "zalo 222" in mo_ho and "CHƯA làm" in mo_ho
    ro = ba.hoi("Nhắn Lan kho mai giao hàng\nnhac lai")["chu"]
    assert "zalo 111" in ro and "zalo 222" not in ro
    assert "zalo" not in ba.hoi("Tính lại một lần nữa\nnhac lai")["chu"]  # "lần" không phải "Lan"
    assert "2 mục cùng gọi" in ba.hoi("nhan lan mai giao hang\nnhac lai")["chu"]  # gõ không dấu vẫn nhận ra
    assert "2 mục cùng gọi" in ba.hoi('zero tra_tri_nho {"tu_khoa": "Lan"}')["chu"]


def test_biet_them_ve_mot_muc_so_thi_cong_don(ba):
    co(ba, "Bán vải", loai="nha_cung_cap", ten="Hồng", goi_khac=["chị Hồng vải"])
    noi(ba, "", loai="nha_cung_cap", ten="Hồng", ma_ud={"pos": "NCC04"}, thay="Hồng", trich="Bên shop mình")
    d = so(ba)
    assert len(d) == 1 and (d[0]["chu"], d[0]["goi_khac"], d[0]["ma_ud"]) == ("Bán vải", ["chị Hồng vải"], {"pos": "NCC04"})


def test_qua_han_thi_noi_ro_va_bam_van_dung_la_het(ba):
    co(ba, "Giá vốn áo 85 nghìn")
    ma = so(ba)[0]["ma"]
    kho.sua(ba.bo, "dieu", ma, soat="2026-01-01", luc="2025-10-02T08:00:00+07:00")
    assert "Giá vốn áo 85 nghìn (ghi từ 02/10/2025, có thể đã đổi)" in dan(ba) and so(ba)[0]["qua_han"]
    ba.goi("PATCH", f"/api/tri-nho/{ma}", van_dung=True)
    assert "có thể đã đổi)" not in dan(ba) and not so(ba)[0]["qua_han"]


def test_loi_dan_co_tran_phan_con_lai_di_theo_cau_hoi_va_nhanh(ba):
    bo, nguoi = ba.bo, ba.ma
    with kho.mo(bo) as con:
        for i in range(1000):
            con.execute("INSERT INTO dieu(ma, nguoi, loai, chu, luc, soat) VALUES(?,?,?,?,?,?)", (f"m{i:011}", nguoi, "kinh_doanh", f"Mặt hàng số {i} nhập từ xưởng loại {i % 37} giá {i * 3} nghìn", kho.bay_gio(), "2099-01-01"))
        con.execute("INSERT INTO dieu(ma, nguoi, loai, chu, luc, soat) VALUES('nen', ?, 'kinh_doanh', 'Nến quế lấy của lò Bảy Hiền', '2026-01-01', '2020-01-01')", (nguoi,))
    ds = tri_nho._song(bo, nguoi)
    doan = [tri_nho._dong(d) for d in tri_nho.cot_loi(ds)]
    assert 1000 < sum(map(len, doan)) <= tri_nho.TRAN_COT_LOI and not any("Nến quế" in d for d in doan)
    co(ba, "Mình thích họp buổi sáng (ghi nhận ngày 24/12/2026).", loai="ua_thich")
    sau = [tri_nho._dong(d) for d in tri_nho.cot_loi(tri_nho._song(bo, nguoi))]
    assert sau[:-1] == [d for d in doan if d in sau] and "họp buổi sáng." in sau[-1]  # điều mới nằm cuối, phần trước giữ nguyên thứ tự
    assert "Nến quế lấy của lò Bảy Hiền (ghi từ 01/01/2026, có thể đã đổi)" in ba.hoi("Nến quế đặt ở đâu\nnhac lai")["chu"]

    class L:
        bo_nao, hoi, chung, phong, chuyen_gia, rieng = bo, {"chu": "Nến quế đặt ở đâu?"}, False, "", "", ()
    L.nguoi = {"ma": nguoi, "ten": "Ba"}
    dau = time.thread_time()  # giờ CPU của riêng luồng này: máy đang bận việc khác không làm bài này đỏ
    for _ in range(20):
        tri_nho.kem_cau(L)
    assert (time.thread_time() - dau) / 20 < 0.04  # nghìn điều. Máy rảnh đo được khoảng 10 ms


def test_dia_chi_tiem_va_so_nguoi_co_san_o_moi_cau_du_cau_hoi_khong_goi_ten(ba):
    """Hỏi "địa chỉ tiệm" thì chẳng chữ nào trùng với mục "Tiệm Mây: Số 48 đường...": mục đó phải nằm sẵn trong lời dẫn, không đợi ai tra."""
    co(ba, "Số 48 đường Nguyễn Văn Trỗi", loai="cua_hang", ten="Tiệm Mây")
    co(ba, "Pha chế, có thể lên làm ca trưởng", loai="nguoi", ten="Khoa")
    thay = dan(ba)
    assert "Tiệm Mây (cửa hàng): Số 48 đường Nguyễn Văn Trỗi" in thay and "Khoa (người): Pha chế" in thay and "Đó là toàn bộ trí nhớ" in thay
    assert "Tiệm Mây (cửa hàng)" in ba.hoi('zero tra_tri_nho {"tu_khoa": "hộp thư góp ý"}')["chu"]  # tra trượt thì được chỉ mục nào đang có, không kết luận là chưa ghi
    with kho.mo(ba.bo) as con:  # nhớ cả nghìn điều thì mục cửa hàng vẫn còn chỗ
        for i in range(300):
            con.execute("INSERT INTO dieu(ma, nguoi, loai, chu, luc, soat) VALUES(?,?,?,?,?,?)", (f"k{i:011}", ba.ma, "kinh_doanh", f"Mặt hàng số {i} nhập từ xưởng loại {i % 37}", kho.bay_gio(), "2099-01-01"))
    thay = dan(ba)
    assert "Số 48 đường Nguyễn Văn Trỗi" in thay and "Pha chế, có thể" not in thay and "Đó là toàn bộ trí nhớ" not in thay


def test_so_lay_tu_tri_nho_khong_bi_nghi_la_bia(ba):
    co(ba, "Tiền thuê mặt bằng là 27.350.000đ một tháng")
    assert not ba.hoi("Tiền thuê bao nhiêu?\nnoi Tiền thuê mặt bằng là 27.350.000đ một tháng.")["kiem"]["dieu"]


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


def test_bai_hoc_gan_giong_thi_de_nghi_gop_nguoi_bam_moi_lam(ba):
    cu = bai(ba, "Khi tính doanh thu", "Trừ đơn huỷ và đơn hoàn ra khỏi doanh thu")
    moi = bai(ba, "Khi báo doanh thu", "Trừ đơn huỷ, đơn hoàn khỏi doanh thu tháng")
    bai(ba, "Khi viết giá", "Viết có dấu chấm ngăn nghìn")
    assert {m: g["voi"] for m, g in goi_y(ba).items()} == {moi: cu}
    assert all(b["bat"] for b in ba.goi("GET", "/api/bai-hoc"))
    ba.goi("PATCH", f"/api/bai-hoc/{moi}", giu=True)
    assert goi_y(ba) == {}


def test_bai_hoc_ba_thang_khong_khop_cau_nao_thi_de_nghi_tat(ba):
    lau, dung, chung = bai(ba, "Khi làm hoá đơn xuất khẩu", "Ghi hai thứ tiếng", 100), bai(ba, "Khi tính doanh thu", "Trừ đơn huỷ", 100), bai(ba, "Khi trả lời khách", "Xưng em", 100)
    ht = ba.goi("POST", "/api/hoi-thoai")["ma"]
    for i in range(hoc.DU_CAU):
        assert goi_y(ba) == {}  # ít câu quá thì chưa nói được gì
        kho.them(ba.bo, "tin", ma=kho.ma_moi(), hoi_thoai=ht, vai="nguoi", chu=f"Tính doanh thu ngày {i}", trang_thai="xong", luc=kho.bay_gio())
    assert goi_y(ba) == {lau: {"kieu": "lau"}} and dung != chung
    ba.goi("PATCH", f"/api/bai-hoc/{lau}", giu=True)
    assert goi_y(ba) == {}


def test_bai_hoc_qua_tran_thi_giu_bai_da_phai_nhac_bai_con_lai_theo_cau_hoi(ba, monkeypatch):
    nhac = bai(ba, "Khi nói tiền", "Ghi theo triệu đồng")
    xa = bai(ba, "Khi soạn hợp đồng", "Thêm điều khoản phạt chậm giao")
    moi = bai(ba, "Khi viết giá", "Có dấu chấm ngăn nghìn")
    kho.them(ba.bo, "tai_pham", ma="x", bai_hoc=nhac, tin="x", loi="triệu đồng", luc=kho.bay_gio())
    monkeypatch.setattr(hoc, "TRAN_LOI_DAN", 190)
    assert hoc.cho_loi_dan(ba.bo, ba.ma)[1] == [nhac, moi]
    assert [b["ma"] for b in ba.goi("GET", "/api/bai-hoc") if b["ngoai"]] == [xa]
    assert "phạt chậm giao" in ba.hoi("Soạn hợp đồng cho khách\nnhac lai")["chu"] and "phạt chậm" not in ba.hoi("Chào buổi sáng\nnhac lai")["chu"]
