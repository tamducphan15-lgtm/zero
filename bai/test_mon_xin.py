"""Hỏi giá không phải là mua: món mới chỉ vào đơn đang có khi khách nói lấy, hay ừ đúng câu tiệm hỏi lấy thêm. "Như lần trước" thì lấy từ đơn cũ của đúng khách đó."""
from test_bot_khach import bot, cg, goi_model, kenh_bot, khach_moi, yen  # noqa: F401
from test_khach import hang, nao  # noqa: F401
from test_xet_don import CHOT, MOT, dat, doi_xong, don

import json
import time
from pathlib import Path

import pytest

from zero import kho, mon_xin
from zero.mang import don_khach, xet_don

MENU = ["Cà phê sữa đá", "Bạc xỉu", "Muối Mây", "Trà đào cam sả", "Latte hạnh nhân", "Bánh su kem"]
CU = [{"ten": "Muối Mây cỡ lớn", "sl": 3, "gia": 45000}]


def nghe(*noi: str, mon=("Muối Mây cỡ lớn", 3), them=(), truoc=CU):
    """Khách đã đặt 3 Muối Mây ở tin 1, rồi các tin sau xen kẽ tiệm, khách; model nghe ra `mon` cộng `them`."""
    tin = [{"vai": "khach", "chu": "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai", "so": 1}, {"vai": "bot", "chu": "Dạ em ghi 3 Muối Mây cỡ lớn ạ", "so": 2}, *({"vai": "bot" if i % 2 else "khach", "chu": c, "so": i + 3} for i, c in enumerate(noi))]
    moi = [{"ten": t, "sl": sl, "gia": 1} for t, sl in ([mon] if mon else [])] + [{"ten": t, "sl": 1, "gia": 1} for t in them]
    ra, xin, _ = mon_xin.loc(truoc, moi, mon_xin.doc(tin, 1, MENU))
    return [(m["ten"], m["sl"]) for m in ra], xin and [m["ten"] for m in xin]


MM = ("Muối Mây cỡ lớn", 3)


@pytest.mark.parametrize("noi", [
    ("à mà trà đào lớn với latte hạnh nhân nhiu shop", "Dạ Trà đào cam sả 52.000đ, Latte hạnh nhân 55.000đ ạ", "ok cảm ơn shop"),
    ("tra dao lon voi latte bao nhieu vay", "Dạ 52.000đ và 55.000đ ạ", "ok shop"),
    ("có trà đào không em, latte hạnh nhân giá sao", "Dạ có ạ. Mình lấy thêm không ạ?", "thôi khỏi, cảm ơn em"),
    ("trà đào với latte hạnh nhân ngon không", "Dạ ngon ạ", "ừ biết rồi")])
def test_hoi_gia_roi_ok_cam_on_thi_don_giu_nguyen(noi):
    assert nghe(*noi, them=("Trà đào cam sả", "Latte hạnh nhân")) == ([MM], None)


@pytest.mark.parametrize("noi, them", [
    (("bạc xỉu lớn nhiu em", "Dạ 39.000đ ạ", "vậy thêm 1 ly luôn"), "Bạc xỉu"), (("bạc xỉu lớn nhiu em", "Dạ 39.000đ ạ, mình lấy thêm bạc xỉu không ạ?", "ừ em"), "Bạc xỉu"),
    (("thêm 2 bánh su kem nữa nha",), "Bánh su kem"), (("cho chị 1 latte nữa",), "Latte hạnh nhân")])
def test_noi_lay_hay_u_dung_cau_hoi_lay_them_thi_mon_vao_don(noi, them):
    assert nghe(*noi, them=(them,)) == ([MM, (them, 1)], None)


@pytest.mark.parametrize("noi", [("bạc xỉu lớn nhiu em", "Dạ 39.000đ ạ, mình lấy thêm bạc xỉu không ạ?", "ok cảm ơn em"), ("lấy thêm bạc xỉu thì tổng nhiêu em",)])
def test_khong_chac_thi_de_nguoi_quyet(noi):
    assert nghe(*noi, them=("Bạc xỉu",)) == ([MM], ["Muối Mây cỡ lớn", "Bạc xỉu"])


def test_mon_dang_co_khong_mat_khong_doi_so_khi_khach_khong_noi_gi():
    assert nghe("bạc xỉu nhiu em", mon=("Muối Mây cỡ lớn", 5)) == ([MM], None)
    assert nghe("thêm 1 bạc xỉu nha", mon=None, them=("Bạc xỉu",))[0] == [("Bạc xỉu", 1), MM]  # model quên chép món cũ
    assert nghe("đổi muối mây qua 2 bạc xỉu đi em", mon=None, them=("Bạc xỉu",))[0] == [("Bạc xỉu", 1)]
    assert nghe("đổi thành 5 ly nha", mon=("Muối Mây cỡ lớn", 5))[0] == [("Muối Mây cỡ lớn", 5)]


CAU_CHOT = json.loads(Path(__file__).with_name("cau_chot.json").read_text("utf-8"))


@pytest.mark.parametrize("chot", [*CAU_CHOT["chot"], "2 nha em", "2", "ok giao 5 Lê Lai 3h chiều mai nha", "4 ly hết nhiêu em"])
def test_hoi_gia_roi_chot_kieu_nao_cung_khong_mat_don(chot):
    """Các câu trong tệp do một model viết khi chưa hề thấy mã. Model đã nghe ra là đặt thì mã không được biến thành không có gì."""
    tin = [{"vai": "khach", "chu": "muối mây lớn nhiu shop", "so": 1}, {"vai": "nguoi", "chu": "Dạ 45.000đ một ly ạ", "so": 2}, {"vai": "khach", "chu": chot, "so": 3}]
    loi = mon_xin.doc(tin, 0, MENU, "Tiệm cà phê Mây")
    ra, xin, _ = mon_xin.loc([], [{"ten": "Muối Mây", "sl": 2, "gia": 45000}], loi)
    assert "Muối Mây" in [m["ten"] for m in ra]
    ra, xin, _ = mon_xin.loc([{"ten": "Bạc xỉu cỡ lớn", "sl": 1, "gia": 39000}], [{"ten": "Bạc xỉu cỡ lớn", "sl": 1, "gia": 39000}, {"ten": "Muối Mây", "sl": 2, "gia": 45000}], loi)
    assert "Muối Mây" in [m["ten"] for m in xin or ra]  # đang có đơn khác: vào đơn, hay ít nhất nằm ở "khách xin"


def test_dau_chua_chac_chi_hien_khi_that_su_chua_ro():
    """Gắn tràn thì không ai đọc nữa."""
    def xem(hoi: str, dap: str, *mon: str) -> list[str]:
        tin = [{"vai": "khach", "chu": hoi, "so": 1}, {"vai": "nguoi", "chu": "Dạ 45.000đ ạ", "so": 2}, {"vai": "khach", "chu": dap, "so": 3}]
        return mon_xin.loc([], [{"ten": m, "sl": 1, "gia": 45000} for m in mon], mon_xin.doc(tin, 0, MENU))[2]
    con = [c for c in CAU_CHOT["chot"] if xem("muối mây lớn nhiu shop", c, "Muối Mây")]
    assert con == ["ok e", "oke quán, ít đá nhiều kem nha 😋"]
    assert xem("muối mây với bạc xỉu nhiu", "chốt nha", "Muối Mây", "Bạc xỉu") == ["Muối Mây", "Bạc xỉu"]


def test_noi_ro_mon_kem_chu_nhu_lan_truoc_thi_doc_nhu_don_thuong(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan("chốt 2 áo thun polo rộng như lần trước nha, 5 Hàng Bông đọc ra: " + dat())
    yen(k, lambda c: c["don"])
    assert don(k) == MOT


def test_chua_co_don_ma_chi_hoi_gia_thi_khong_co_don_khach_goi_ten_tat_thi_van_co():
    hoi = lambda *noi, mon: [m["ten"] for m in mon_xin.loc([], [{"ten": mon, "sl": 1, "gia": 1}], mon_xin.doc([{"vai": "bot" if i % 2 else "khach", "chu": c, "so": i + 1} for i, c in enumerate(noi)], 0, MENU))[0]]  # noqa: E731
    assert hoi("trà đào lớn nhiu shop", "Dạ 52.000đ ạ", "ok cảm ơn shop", mon="Trà đào cam sả") == []
    assert hoi("cho mình 5 ly giao 6 Lê Lai 3h chiều mai nha", mon="Cà phê sữa đá") == [mon_xin.CHUA_RO]  # có đặt mà chưa nói món gì: vẫn lên nháp, nhưng không nhận món model tự nghĩ ra
    assert hoi("cho mình 5 ly giao 6 Lê Lai nha", "Dạ mình lấy món gì, cỡ nào ạ?", "bạc xỉu lớn nha em", mon="Bạc xỉu") and hoi("cho 2 mm lớn với 1 bạc xỉu", mon="Muối Mây")
    assert hoi("cho chị 2 mm lớn", mon="Muối Mây") and hoi("muối mây lớn nhiu", "Dạ 45.000đ ạ", "4 ly nha em", mon="Muối Mây")


# ---------- như lần trước ----------
def don_xong(k, tam, sl: int = 2, dia_chi: str = "5 Hàng Bông", gia: int = 200_000) -> int:  # noqa: F811
    c = kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ngoai=?", k.ma)
    ma = don_khach._them(k.nao, "don", c, {"mon": [{"ten": "Áo thun polo", "sl": sl, "gia": gia, "ghi": ""}], "luc": "9 giờ 10/12", "ghi": "", "ten": "Hoa", "dien_thoai": "0912000111", "dia_chi": dia_chi, "phi": 0, "lay": False})
    kho.sua(k.nao, "dk_don", ma, trang_thai="chot", chot_luc="2026-12-10T09:00:00+07:00", giao_luc="2026-12-10T10:00:00+07:00", luc="2026-12-10T08:00:00+07:00")
    return don_khach.lay(k.nao, ma)["so"]


def quen(k, tam, **them) -> int:  # noqa: F811
    k.nhan("chào shop")
    yen(k, lambda c: c["tin"])
    return don_xong(k, tam, **them)


def test_nhu_lan_truoc_thi_mon_noi_giao_lay_o_don_cu_gio_o_loi_moi_gia_hom_nay(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    so = quen(k, tam)
    k.nhan('chiều mốt 4 giờ cho chị y như lần trước nha em đọc ra: {"ket": "dat", "mon": [], "luc": "chiều mốt 4 giờ"}')
    d = yen(k, lambda c: any(d["trang_thai"] == "nhap" for d in c["don"]))["don"][0]
    assert (d["mon"][0]["ten"], d["mon"][0]["sl"], d["mon"][0]["gia"], d["dia_chi"], d["dien_thoai"], d["nhu"]) == ("Áo thun polo", 2, 250_000, "5 Hàng Bông", "0912000111", so)
    assert d["hen"].startswith("chiều mốt") and "9 giờ" not in d["hen"]
    vao = (kho.goc / "phien-gia" / "vao-doc-don").read_text("utf-8")
    assert "# Đơn cũ khách muốn lấy lại\n- 2 Áo thun polo" in vao and "9 giờ 10/12" not in vao


def test_nhieu_don_cu_khac_nhau_thi_hoi_lai_khach_chi_ro_moi_len_don(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("chào shop")
    k.tra()
    don_xong(k, tam)
    don_xong(k, tam, 5, "9 Hàng Gai")
    k.nhan("như lần trước nha đáp: Dạ mình muốn giống đơn nào ạ?")
    assert k.tra(2)[1] == "Dạ mình muốn giống đơn nào ạ?"
    vao = [x for x in goi_model() if "như lần trước nha đáp" in x["vao"]][-1]["vao"]
    assert "5 Hàng Bông" in vao and "9 Hàng Gai" in vao and "Đừng đoán" in vao
    doi_xong(k)
    assert not [d for d in k.cuoc()["don"] if d["trang_thai"] == "nhap"]
    k.nhan('cái giao 9 Hàng Gai đó em đáp: Dạ vâng ạ đọc ra: {"ket": "dat", "mon": []}')
    d = yen(k, lambda c: any(d["trang_thai"] == "nhap" for d in c["don"]))["don"][0]
    assert (d["mon"][0]["sl"], d["dia_chi"]) == (5, "9 Hàng Gai")


def test_nguoi_dang_lo_cuoc_ma_chua_ro_lan_truoc_nao_thi_chuong_bao(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    quen(k, tam)
    don_xong(k, tam, 5, "9 Hàng Gai")
    k.nhan("như mọi khi nha em")
    ma = kho.mot(k.nao, "SELECT ma FROM kh_cuoc WHERE ngoai=?", k.ma)["ma"]
    doi_xong(k)
    b = [x for x in tam.goi("GET", "/api/bao")["ds"] if x["viec"] == f"khach/{ma}" and "như lần trước" in x["tieu_de"]]
    assert b and "9 Hàng Gai" in b[0]["chu"] and "5 Hàng Bông" in b[0]["chu"]


def test_giao_cho_cu_thi_don_ghi_dia_chi_that(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    quen(k, tam)
    k.nhan("cho mình 4 áo thun polo giao chỗ cũ nha đọc ra: " + dat(4, "chỗ cũ"))
    yen(k, lambda c: any(d["trang_thai"] == "nhap" for d in c["don"]))
    assert don(k)[0] == ("Áo thun polo", 4, 250_000, "5 Hàng Bông")


def test_bam_xac_nhan_bao_khach_thi_bot_van_truc(tam, bot, khach_moi):  # noqa: F811
    """Tin xác nhận là câu soạn sẵn của Zero. Trước đây bấm nút đó là bot nhường 60 phút, khách đặt tiếp mà không ai đáp."""
    bot["bat"]()
    k = khach_moi()
    k.nhan(CHOT)
    k.tra()
    ma = yen(k, lambda c: c["don"])["don"][0]["ma"]
    tam.goi("PATCH", f"/api/don-khach/{ma}", phi=0)
    yen(k, lambda c: not c["don"][0]["soat"])
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)
    assert k.cuoc()["ai"] == "bot"
    k.nhan("shop còn mở không đáp: Dạ còn ạ")
    assert k.tra(3)[2] == "Dạ còn ạ"


def test_hoi_gia_mon_khac_roi_cam_on_thi_don_trong_so_khong_them_mon(tam, bot, khach_moi, monkeypatch):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan(CHOT)
    yen(k, lambda c: c["don"])

    async def phinh(b, bot_, cuoc, tin, bat_buoc=False):
        mon = [{"ten": t, "sl": sl, "gia": gia, "ghi": ""} for t, sl, gia in (("Áo thun polo", 2, 250_000), ("Áo thun cotton", 1, 150_000))]
        return {"ket": "dat", "don": {"kieu": "don", "mon": mon, "luc": "", "chot": False, "lay": False, "tong": 0, "uoc": 0}, "ho_so": {}}
    with monkeypatch.context() as m:
        m.setattr(xet_don, "_doc_cuoc", phinh)  # model cộng luôn món khách mới hỏi giá
        k.nhan("à mà áo thun cotton nhiu shop")
        doi_xong(k)
    doi_xong(k)
    assert [m["ten"] for m in k.cuoc()["don"][0]["mon"]] == ["Áo thun polo"]

    async def nghe_huy(b, bot_, cuoc, tin, bat_buoc=False):
        return {"ket": "huy", "don": None, "ho_so": {}}
    with monkeypatch.context() as m:
        m.setattr(xet_don, "_doc_cuoc", nghe_huy)
        k.nhan("vậy thôi khỏi, cảm ơn em")
        doi_xong(k)
    assert k.cuoc()["don"][0]["trang_thai"] == "nhap"  # thôi món vừa hỏi, không phải huỷ đơn


@pytest.mark.parametrize("cau, ca, cho", [("chiều mốt 4 giờ cho chị y như lần trước nha em", 1, 0), ("như cũ nha em", 1, 0), ("cho anh như mọi khi", 1, 0), ("nhu lan truoc di shop", 1, 0), ("lấy giống hôm bữa nha", 1, 0), ("y như bữa trước mà 5 ly", 1, 0), ("giao chỗ cũ nha", 0, 1),
                                          ("như trên hình đó", 0, 0), ("cho 2 ly lớn", 0, 0), ("lần trước giao trễ quá", 0, 0), ("giao như hẹn nha", 0, 0)])
def test_nhan_ra_loi_nhac_don_truoc(cau, ca, cho):
    from zero.kiem_khach import gon
    assert bool(xet_don._CHO_CU.search(gon(cau))) == bool(cho) and bool(xet_don._NHU_CU.search(xet_don._CHO_CU.sub(" ", gon(cau)))) == bool(ca)


def doc_ra(monkeypatch, *mon: tuple[str, int], dia_chi: str = "5 Hàng Bông") -> None:
    """Model đọc cuộc chat nghe ra đơn này. Không viết đơn vào lời khách: chữ trong đó sẽ thành lý do để đọc."""
    async def doc(b, bot_, cuoc, tin, bat_buoc=False):
        return {"ket": "dat", "ho_so": {"dia_chi": dia_chi}, "don": {"kieu": "don", "mon": [{"ten": t, "sl": sl, "gia": 250_000, "ghi": ""} for t, sl in mon], "luc": "", "chot": False, "lay": False, "tong": 0, "uoc": 0}}
    monkeypatch.setattr(xet_don, "_doc_cuoc", doc)


@pytest.mark.parametrize("hoi, dap", [("Dạ mình lấy món gì, cỡ nào ạ?", "áo thun polo nha em"), ("Dạ mình lấy size nào ạ", "lớn hết")])
def test_khach_dap_tron_cau_tiem_hoi_thi_van_doc(tam, bot, khach_moi, monkeypatch, hoi, dap):  # noqa: F811
    """Người đang giữ cuộc. Câu đáp không mang chữ mua nào, nhưng tiệm vừa hỏi và cuộc đang có chuyện mua dở."""
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan("giao 5 Hàng Bông 3h chiều mai được không")
    doi_xong(k)
    tam.goi("POST", f"/api/khach/cuoc/{k.cuoc()['ma']}/gui", chu=hoi)
    doc_ra(monkeypatch, ("Áo thun polo", 5))
    k.nhan(dap)
    yen(k, lambda c: c["don"])
    assert don(k) == [("Áo thun polo", 5, 250_000, "5 Hàng Bông")]


def test_goi_ten_mon_tron_hay_co_ban_nhap_dang_mo_thi_doc(tam, bot, khach_moi, monkeypatch):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    doc_ra(monkeypatch, ("Áo thun polo", 1))
    k.nhan("áo thun polo nha em")
    yen(k, lambda c: c["don"])
    doc_ra(monkeypatch, ("Áo thun polo", 1), dia_chi="7 Hàng Mã")
    k.nhan("à nhà chị ở Hàng Mã em ơi")
    yen(k, lambda c: c["don"][0]["dia_chi"] == "7 Hàng Mã")
    assert len(don(k)) == 1


def test_mien_phi_giao_cua_don_truoc_khong_sang_don_sau(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan(CHOT)
    ma = yen(k, lambda c: c["don"])["don"][0]["ma"]
    tam.goi("POST", f"/api/khach/cuoc/{k.cuoc()['ma']}/gui", chu="Dạ đơn này em giao miễn phí ạ")
    assert yen(k, lambda c: c["don"][0]["phi"] == 0 and not c["don"][0]["soat"])
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)
    time.sleep(1.1)  # giờ trong sổ tính tới giây
    k.nhan("đặt thêm một đơn nữa, 4 áo thun polo giao 7 Hàng Mã đọc ra: " + dat(4, "7 Hàng Mã", ket="them"))
    d = yen(k, lambda c: len(c["don"]) == 2)["don"][0]
    assert d["dia_chi"] == "7 Hàng Mã" and d["phi"] is None
    tam.goi("POST", f"/api/khach/cuoc/{k.cuoc()['ma']}/gui", chu="Dạ phí giao tới Hàng Mã 20.000đ ạ")
    assert yen(k, lambda c: c["don"][0]["phi"] == 20_000)


def test_cho_cu_ma_chua_co_noi_nao_thi_de_trong(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan("cho mình 4 áo thun polo giao chỗ cũ nha đọc ra: " + dat(4, "chỗ cũ"))
    d = yen(k, lambda c: c["don"])["don"][0]
    assert d["dia_chi"] == "" and "địa chỉ" in d["thieu"] and k.cuoc()["ho_so"]["dia_chi"] == ""


def test_them_1_ly_ngay_sau_khi_hoi_gia_mon_khac_la_mon_vua_hoi():
    assert nghe("bạc xỉu lớn nhiu em", "Dạ 39.000đ ạ", "vậy thêm 1 ly luôn nha", mon=("Muối Mây cỡ lớn", 4))[0] == [MM, ("bac xiu", 1)]


@pytest.mark.parametrize("chu, phi", [("Đơn dưới 150.000đ nên thu thêm 20.000đ phí giao ạ", 20_000), ("Tổng 155.000đ, đã gồm 20.000đ phí giao ạ", 20_000), ("Thu thêm 20.000đ phí giao, nhân viên sẽ xác nhận ạ", 20_000), ("Tổng 155.000đ gồm 20.000đ tiền ship nha", 20_000),
                                      ("Đơn dưới 150.000đ thu thêm 20.000đ phí giao ạ", None), ("Ngoài 2 km thu 20.000đ phí giao ạ", None), ("Tiền món 135.000đ, phí giao em báo sau ạ", None), ("Tiền món 135.000đ phí giao 20.000đ", 20_000)])
def test_so_tien_dung_truoc_chu_phi_giao_cung_la_phi(chu, phi):
    from zero.mang.bot_khach import phi_giao
    assert phi_giao([chu]) == phi


@pytest.mark.parametrize("loi, lay", [("Giữ chị 6 cái nha, 4 giờ chị ghé", True), ("4h anh ghé lấy", True), ("mai em ghé quán nhận", True), ("lấy 2 cái ghế giao 5 Lê Lai", False), ("chị ghé rồi mà quên, giao giúp chị 5 Lê Lai", False), ("có chị ghế em bé không", False)])
def test_noi_ghe_la_toi_lay(loi, lay):
    from zero.mang.bot_khach import _tu_lay
    assert _tu_lay(loi) == lay


def test_khach_huy_roi_doi_y_thi_dau_xin_huy_het_va_bot_dap_tiep(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan(CHOT)
    ma = yen(k, lambda c: c["don"])["don"][0]["ma"]
    k.tra()
    tam.goi("PATCH", f"/api/don-khach/{ma}", dien_thoai="0911000222")  # người đã sửa đơn: khách huỷ thì chỉ nhắc
    k.nhan('thôi cho mình huỷ đơn nha đáp: {"tra_loi": "Dạ vâng", "loai": "huy_doi_hoan"}')
    k.tra(2)
    yen(k, lambda c: c["can"])
    don_khach.khach_huy(k.nao, k.cuoc()["ma"], 10**9)
    kho.ghi(k.nao, "UPDATE dk_don SET hua=json_set(hua, '$.tin', 0), tin=0 WHERE ma=?", ma)
    assert k.cuoc()["don"][0]["xin_huy"]
    k.nhan("à thôi chị vẫn lấy nha em đáp: Dạ em giữ đơn cho mình ạ")
    c = yen(k, lambda c: not c["don"][0]["xin_huy"] and not c["can"])
    assert c["don"][0]["trang_thai"] == "nhap" and k.tra(3)[2] == "Dạ em giữ đơn cho mình ạ"


def test_ten_tiem_trong_cau_chao_khong_phai_la_mon():
    chat = [("khach", "chào shop"), ("bot", "Em là trợ lý AI của Tiệm cà phê Mây ạ."), ("khach", "cho mình 5 ly giao 6 Lê Lai 3h chiều mai nha")]
    loi = mon_xin.doc([{"vai": v, "chu": c, "so": i} for i, (v, c) in enumerate(chat, 1)], 0, MENU, "Tiệm cà phê Mây")
    assert not loi.lay and loi.chua_ten and mon_xin.loc([], [{"ten": "Cà phê sữa đá", "sl": 5, "gia": None}], loi)[0][0]["ten"] == mon_xin.CHUA_RO


def test_don_chua_chac_thi_khong_tu_chot_va_dau_con_toi_khi_khach_noi_ro(tam, bot, khach_moi, monkeypatch):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    monkeypatch.setattr(don_khach, "tu_chot", lambda b, kieu: True)
    monkeypatch.setattr(don_khach, "DAU_TAY", 0)
    k.nhan("chào shop đáp: Dạ em chào ạ")
    k.tra()
    c = kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ngoai=?", k.ma)
    b = kho.mot(k.nao, "SELECT * FROM bk_bot")
    b = {**b, "dat": json.loads(b["dat"])}
    monkeypatch.setattr(don_khach.khach, "chay", lambda viec: viec.close())  # gọi thẳng ngoài vòng chạy: không gửi tin xác nhận
    day_du = {"kieu": "don", "mon": [{"ten": "Áo thun polo", "sl": 1, "gia": 250_000, "ghi": ""}], "luc": "", "chot": True, "lay": True, "tong": 0, "uoc": 0, "ten": "Hoa", "dien_thoai": "0912000111", "dia_chi": ""}
    ma = don_khach.tu_bot(k.nao, b, c["ma"], {**day_du, "xem": ["Áo thun polo"]}, 10**6)
    assert don_khach.lay(k.nao, ma)["trang_thai"] == "nhap"
    don_khach.tu_bot(k.nao, b, c["ma"], day_du, 10**6 + 1)  # tin sau không nói gì tới món: dấu còn
    assert don_khach.lay(k.nao, ma)["trang_thai"] == "nhap" and k.cuoc()["don"][0]["xem"] == ["Áo thun polo"]
    don_khach.tu_bot(k.nao, b, c["ma"], {**day_du, "xem": []}, 10**6 + 2)  # khách nói lấy rõ ràng
    assert don_khach.lay(k.nao, ma)["trang_thai"] == "chot"
