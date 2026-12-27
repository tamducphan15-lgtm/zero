"""Đơn và lịch từ cuộc chat: bot chỉ lên nháp, giá do code tra, người xác nhận; đủ 50 đơn liền đúng mới được tự chốt."""
import time
from datetime import datetime, timedelta

from test_bot_khach import bot, cg, goi_model, kenh_bot, khach_moi, yen  # noqa: F401
from test_khach import hang, nao  # noqa: F401

import pytest

from zero import kho, kiem_khach
from zero.mang import bot_khach, don_khach, khach

DON = '{"tra_loi": "Dạ em ghi lại rồi ạ, nhân viên sẽ xác nhận ạ", "loai": "mua", "ho_so": {"ten": "Hoa", "dien_thoai": "0912000111", "dia_chi": "5 Hàng Bông", "ghi": "mặc size L"}, "don": {"kieu": "don", "mon": [{"ten": "áo thun polo", "so_luong": 2}], "luc": "", "chot": true}}'


def test_bot_len_don_nhap_gia_do_code_tra_nguoi_xac_nhan_moi_bao_khach(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("Lấy 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông, mặc size L đáp: " + DON.replace('"loai"', '"goi_nguoi": "Nhân viên xác nhận đơn", "loai"'))
    k.tra()  # model xin người xác nhận đơn thì không phải là gọi người: bot còn phải hỏi cho đủ số, địa chỉ
    c = yen(k, lambda c: c["don"])
    d, = c["don"]
    assert (d["trang_thai"], d["mon"][0]["ten"], d["mon"][0]["gia"], d["tong"], d["thieu"]) == ("nhap", "Áo thun polo", 250_000, 500_000, ["phí giao"])
    assert (c["ho_so"]["dien_thoai"], c["ho_so"]["dia_chi"], c["ho_so"]["ghi"]) == ("0912000111", "5 Hàng Bông", "mặc size L")
    k.nhan("à giao cho mẹ mình ở 9 Hàng Gai đáp: " + DON.replace("5 Hàng Bông", "9 Hàng Gai").replace('"ten": "Hoa"', '"ten": ""'))
    c = yen(k, lambda c: c["don"][0]["dia_chi"] == "9 Hàng Gai")
    assert len(c["don"]) == 1 and c["ho_so"]["dia_chi"] == "5 Hàng Bông"  # sửa đúng bản nháp đang có, hồ sơ giữ địa chỉ cũ
    k.tra(2)
    assert "phí giao" in tam.goi("POST", f"/api/don-khach/{d['ma']}/chot", 400, bao=True)["loi"] and len(k.tra(2)) == 2  # có địa chỉ mà chưa biết phí giao thì chưa có tổng để báo khách
    tam.goi("PATCH", f"/api/don-khach/{d['ma']}", phi=0)
    assert not kho.mot(k.nao, "SELECT sua FROM dk_don WHERE ma=?", d["ma"])["sua"]  # điền chỗ bot chưa biết không phải là bot lên sai
    yen(k, lambda c: not c["don"][0]["soat"])
    r = tam.goi("POST", f"/api/don-khach/{d['ma']}/chot", bao=True)
    assert r["trang_thai"] == "chot" and "2 Áo thun polo: 500.000đ" in k.tra(3)[2]
    tam.goi("POST", f"/api/don-khach/{d['ma']}/chot", 409, bao=False)


def test_du_50_don_dung_lien_moi_duoc_tu_chot_sua_mot_don_la_ve_bam_tay(tam, bot, khach_moi, nao):  # noqa: F811
    kho.ghi(nao, "DELETE FROM dk_don")
    kenh = kho.mot(nao, "SELECT ma FROM kh_kenh WHERE ngoai='303'")["ma"]
    for i in range(49):
        kho.them(nao, "dk_don", ma=f"d{i}", so=i, kieu="don", cuoc="", khach="", kenh=kenh, nd='{"mon": [], "luc": "", "ten": "", "dien_thoai": "", "dia_chi": "", "ghi": ""}', trang_thai="chot", dung=1, chot_luc=kho.bay_gio(), luc=kho.bay_gio())
    assert "49 trên 50" in tam.goi("PUT", "/api/don-khach/tu-chot/don", 409, bat=True)["loi"]
    kho.them(nao, "dk_don", ma="d50", so=50, kieu="don", cuoc="", khach="", kenh=kenh, nd='{"mon": [], "luc": "", "ten": "", "dien_thoai": "", "dia_chi": "", "ghi": ""}', trang_thai="chot", dung=1, chot_luc=kho.bay_gio(), luc=kho.bay_gio())
    assert don_khach.chuoi(nao, "lich") == 0  # đơn và lịch đếm riêng
    tam.goi("PUT", "/api/don-khach/tu-chot/don", bat=True)
    bot["bat"]()
    k = khach_moi()
    k.nhan("Lấy 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông, mặc size L đáp: " + DON.replace("Dạ em ghi lại rồi ạ", "Dạ em ghi lại rồi ạ, phí giao 25.000đ"))
    assert any("xác nhận đơn" in t for t in k.tra(2))
    d = yen(k, lambda c: c["don"])["don"][0]
    assert d["trang_thai"] == "chot" and d["tu_chot"]
    tam.goi("PATCH", f"/api/don-khach/{d['ma']}", mon=[{"ten": "Áo thun polo", "sl": 1, "gia": 250000}])
    r = tam.goi("GET", "/api/don-khach?loc=")
    assert r["tu_chot"]["don"] == {"bat": False, "chuoi": 0}


def test_gio_hen_da_qua_thi_hoi_lai_truoc_khi_nhan(tam, bot, khach_moi, nao):  # noqa: F811
    k = khach_moi()
    k.nhan("đặt trà")
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE ngoai=?", k.ma)
    qua = (datetime.now() - timedelta(days=1)).replace(hour=23, minute=0)  # giờ trước 12 không nói sáng hay chiều thì hiểu là tối, nên bài chạy buổi sáng phải tránh
    nd = {"mon": [{"ten": "Trà", "sl": 1, "gia": 30000, "ghi": ""}], "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True}
    cu, moi = (don_khach._them(nao, "don", c, {**nd, "luc": luc}) for luc in (f"{qua:%H:%M} ngày {qua:%d/%m}", "9 giờ sáng mai"))
    ds = {d["ma"]: d for d in tam.goi("GET", "/api/don-khach")["ds"]}
    assert ds[cu]["qua_gio"].startswith(f"{qua:%H:%M}") and not ds[moi]["qua_gio"]
    assert "đã qua" in tam.goi("POST", f"/api/don-khach/{cu}/chot", 409, bao=False)["loi"]
    assert tam.goi("POST", f"/api/don-khach/{cu}/chot", bao=False, van_nhan=True)["trang_thai"] == "chot"
    tam.goi("POST", f"/api/don-khach/{moi}/chot", bao=False)


TRONG = {"luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "5 Trần Phú", "ghi": ""}


def test_sua_don_sai_dang_thi_giu_nguyen_mon_va_noi_sai_o_dau(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("đặt bánh")
    c = yen(k, lambda c: c["tin"])
    ma = don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}], **TRONG})
    sua = lambda ma_tra=200, **t: tam.goi("PATCH", f"/api/don-khach/{ma}", ma_tra, **t)  # noqa: E731
    assert "Món 1" in sua(400, mon=[{"sl": 3, "ten": "", "gia": None}])["loi"]
    assert "Số lượng của Bông lan" in sua(400, mon=[{"sl": "ba", "ten": "Bông lan", "gia": 85000}])["loi"]
    assert "Giá của Bông lan" in sua(400, mon=[{"sl": 3, "ten": "Bông lan", "gia": "tám lăm"}])["loi"]
    assert "ít nhất một món" in sua(400, mon=[])["loi"]
    d = next(d for d in tam.goi("GET", "/api/don-khach")["ds"] if d["ma"] == ma)
    assert (d["mon"][0]["sl"], d["tong"], d["phi"]) == (2, 170_000, None)  # đơn cũ chưa có phí giao vẫn mở được
    d = sua(mon=[{"sl": 3, "ten": "Bông lan", "gia": 85000}], phi=20000, luc="chiều 25/12")
    assert (d["tong"], d["phai_tra"], d["hen"]) == (255_000, 275_000, "chiều 25/12")
    tam.goi("POST", f"/api/don-khach/{ma}/giao", 409, roi=True)
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)
    tin = k.tra()[-1]
    assert all(x in tin for x in ("Tiền hàng: 255.000đ", "Phí giao: 20.000đ", "Tổng: 275.000đ", "Giao lúc: chiều 25/12", "Giao tới: 5 Trần Phú"))
    ds = lambda loc: [x["ma"] for x in tam.goi("GET", "/api/don-khach?loc=" + loc)["ds"]]  # noqa: E731
    tam.goi("POST", f"/api/don-khach/{ma}/giao", roi=True)
    assert ma in ds("giao") and ma not in ds("chot")
    tam.goi("POST", f"/api/don-khach/{ma}/giao", roi=False)
    assert ma in ds("chot")


def test_don_chua_du_de_tinh_tong_thi_khong_xac_nhan_duoc(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("đặt bánh")
    c = yen(k, lambda c: c["tin"])
    ma = don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}, {"ten": "Bánh tart", "sl": 1, "gia": None, "ghi": ""}], **TRONG, "phi": 20000})
    chot = lambda ma_tra, bao: tam.goi("POST", f"/api/don-khach/{ma}/chot", ma_tra, bao=bao)  # noqa: E731
    assert "giá cho Bánh tart" in chot(400, True)["loi"] and "giá cho Bánh tart" in chot(400, False)["loi"]
    sua = lambda ma_tra=200, **t: tam.goi("PATCH", f"/api/don-khach/{ma}", ma_tra, **t)  # noqa: E731
    mon = lambda gia: [{"sl": 2, "ten": "Bông lan", "gia": 85000}, {"sl": 1, "ten": "Bánh tart", "gia": gia}]  # noqa: E731
    assert "Bánh tart chưa có giá" in sua(400, mon=mon(None))["loi"]
    assert not k.hang.gui or not [g for g in k.hang.gui if g["toi"] == k.ma]
    assert sua(mon=mon(0))["chan"] == ""  # tặng kèm: giá 0 là đã biết giá
    chot(200, True)
    assert "- 1 Bánh tart: tặng" in k.tra()[-1] and "Tổng: 190.000đ" in k.tra()[-1]


def test_sua_don_da_xac_nhan_thi_gui_khach_ban_moi_bang_mot_lan_bam(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("đặt bánh")
    c = yen(k, lambda c: c["tin"])
    ma = don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}], **TRONG, "phi": 20000})
    goi = lambda duong, ma_tra=200, **t: tam.goi("POST", f"/api/don-khach/{ma}/{duong}", ma_tra, **t)  # noqa: E731
    goi("bao", 409)
    assert goi("chot", bao=True)["bao"] == ""
    sua = lambda sl: tam.goi("PATCH", f"/api/don-khach/{ma}", mon=[{"sl": sl, "ten": "Bông lan", "gia": 85000}])  # noqa: E731
    assert sua(2)["bao"] == "" and goi("bao", 409)  # lưu mà không đổi gì
    assert sua(3)["bao"] == "moi"
    assert goi("bao")["bao"] == ""
    assert k.tra(2)[-1].startswith("Dạ bên em cập nhật đơn") and "Tổng: 275.000đ" in k.tra(2)[-1]
    goi("bao", 409)


def test_phi_giao_lay_dung_con_so_tiem_vua_noi():
    from zero.mang.bot_khach import phi_giao
    assert phi_giao(["Dạ phí giao 15.000đ ạ", "Dạ phí giao là 20.000đ, chiều mai giao ạ", "Dạ em cảm ơn ạ"]) == 20_000
    assert phi_giao(["Dạ phí giao trong Đà Lạt là 20.000đ ạ. Em ghi 2 bánh rồi ạ"]) == 20_000 and phi_giao(["Phí giao cho đơn từ 300.000đ thì tiệm chịu"]) is None
    assert phi_giao(["Dạ miễn phí giao 300.000đ trở lên"]) is None and phi_giao(["Phí giao 15.000đ - 25.000đ tuỳ xa gần"]) is None and phi_giao(["Bánh 85.000đ ạ"]) is None
    for chu in ("Dạ phí giao quận 1 là 20.000đ ạ. Chị cho em xin số điện thoại nhé", "Tiền bánh 105.000đ, phí giao tới 5 Pasteur, quận 3 là 20.000đ ạ", "Dạ giao quận 1 phí 20k ạ", "Dạ ship quận 7 20.000đ ạ"):
        assert phi_giao([chu]) == 20_000, chu
    for chu in ("Phí giao quận 1 là 20.000đ, quận 3 là 30.000đ ạ", "Phí giao em báo sau, bánh kem 85.000đ ạ", "Dạ giao 2 bánh 85.000đ chiều mai ạ"):
        assert phi_giao([chu]) is None, chu


def lap(k, tam, **them) -> tuple[dict, str]:  # noqa: F811
    """Một khách với một đơn nháp 2 Bông lan. Trả (cuộc chat, mã đơn)."""
    k.nhan("đặt bánh")
    c = yen(k, lambda c: c["tin"])
    return c, don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}], **TRONG, "phi": 20000, **them})


def test_tin_xac_nhan_co_ghi_chu_cua_don(tam, bot, khach_moi):  # noqa: F811
    c, ma = lap(khach_moi(), tam, ghi="Xuất hoá đơn công ty")
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)
    assert "Ghi chú: Xuất hoá đơn công ty" in tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")["tin"][-1]["chu"]


def test_don_doi_xac_nhan_dem_rieng_khach_da_duoc_tra_loi_thi_khong_con_la_khach_dang_doi(tam, bot, khach_moi):  # noqa: F811
    """Hộp thư, thanh bên, màn chào cùng một con số, chuông không đếm khách: trả lời hết là về 0, dù đơn chưa ai xác nhận."""
    bot["bat"]()
    k = khach_moi()
    dem = lambda: {k: v for k, v in tam.goi("GET", "/api/khach/dem").items() if k != "doi"}  # noqa: E731
    k.nhan("chào shop")
    k.tra()
    c = yen(k, lambda c: c["ai"] == "bot")
    truoc = dem()
    ma = don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [], **TRONG})
    assert dem() == {"cho": truoc["cho"], "don": truoc["don"] + 1}
    ban_ = tam.goi("GET", "/api/ban-sang")["khach"]
    assert ban_["so"] == truoc["cho"] == tam.goi("GET", "/api/khach/cuoc?loc=cho")["dem"]["cho"] and c["ma"] not in [x["ma"] for x in ban_["ds"]]
    so = tam.goi("GET", "/api/bao")["chua_doc"]
    khach._dang_mo.clear()  # vừa mở cuộc này ở trên thì dòng báo tự tắt
    khach.bao_nguoi(k.nao, c["ma"], "Khách muốn đặt hàng", "1 áo", "chuong-dem")
    r = tam.goi("GET", "/api/bao")
    assert r["chua_doc"] == so and [x for x in r["ds"] if x["viec"] == f"khach/{c['ma']}" and not x["da_doc"]]
    loc = lambda ten: [x["ma"] for x in tam.goi("GET", "/api/khach/cuoc?loc=" + ten)["ds"]]  # noqa: E731
    assert c["ma"] not in loc("cho") and c["ma"] in loc("bot") and k.cuoc()["don_cho"] == 1
    assert "đợi người xác nhận" in tam.hoi('zero xem_khach {"loc": "bot"}')["chu"]
    k.nhan("còn đó không shop")
    assert len(k.tra(2)) == 2  # bot vẫn trả lời khách như thường
    tam.goi("POST", f"/api/don-khach/{ma}/bo")
    assert dem() == truoc and c["ma"] in loc("bot")


def test_tiem_hua_doi_gio_thi_don_nhac_sua_roi_doi_theo(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="5 giờ chiều mai (1/1)")
    don = lambda: k.cuoc()["don"][0]  # noqa: E731
    k.nhan("đổi sang 6 giờ được không")
    doc = lambda chu: tam.goi("POST", "/api/don-khach/doi-theo-cau", cuoc=c["ma"], chu=chu)["don"]  # noqa: E731
    assert doc("Dạ tiệm mở cửa cả tuần ạ") is None and don()["hua"] is None
    d = doc("Dạ em đổi giờ giao sang 6 giờ chiều nay ạ")
    assert d["hua"]["moi"].startswith("giao lúc 6 giờ chiều nay (") and d["hua"]["cu"] == "giao lúc 5 giờ chiều mai (1/1)"
    assert don()["hua"] is None  # chưa gửi thì chưa hứa gì
    tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu="Dạ em đổi giờ giao sang 6 giờ chiều nay ạ")
    d = yen(k, lambda c: c["don"][0]["hua"])["don"][0]
    assert d["hen"] == "5 giờ chiều mai (1/1)"
    d = tam.goi("PATCH", f"/api/don-khach/{ma}", **d["hua"]["doi"])
    assert d["hen"].startswith("6 giờ chiều nay (") and d["hua"] is None
    tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu="Dạ em thêm 3 Bánh su ạ")
    d = yen(k, lambda c: c["don"][0]["hua"])["don"][0]
    assert d["hua"]["moi"] == "2 Bông lan và 3 Bánh su" and [m["gia"] for m in d["hua"]["doi"]["mon"]] == [85000, None]
    k.nhan("thêm trà nữa")
    tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu="Dạ em thêm 1 Trà đào ạ")
    assert yen(k, lambda c: "Trà" in c["don"][0]["hua"]["moi"])["don"][0]["hua"]["moi"] == "2 Bông lan, 3 Bánh su và 1 Trà đào"  # đơn chưa kịp sửa thì lời hứa sau cộng tiếp lời hứa trước
    tam.goi("PATCH", f"/api/don-khach/{ma}", 400, mon=d["hua"]["doi"]["mon"])  # chưa có giá thì người điền
    assert tam.goi("POST", f"/api/don-khach/{ma}/bo-hua")["hua"] is None
    tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu="Dạ em đổi giờ giao sang 7 giờ tối nay ạ")
    yen(k, lambda c: c["don"][0]["hua"])
    assert tam.goi("PATCH", f"/api/don-khach/{ma}", luc="8 giờ tối nay")["hua"] is None  # người đã tự quyết giờ khác thì thôi nhắc


def gui(tam, c, chu):  # noqa: F811
    return tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu=chu)


def test_cau_vua_gui_chua_so_xong_voi_don_thi_chua_xac_nhan_duoc(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="6 giờ chiều 1/1")
    don, chot = lambda: k.cuoc()["don"][0], lambda ma_tra=200: tam.goi("POST", f"/api/don-khach/{ma}/chot", ma_tra, bao=True)  # noqa: E731
    gui(tam, c, "Dạ soát chậm, em đổi giờ giao sang 8 giờ sáng 1/1 ạ")
    assert "đang so" in chot(409)["loi"] and don()["soat"] == "dang"
    d = yen(k, lambda c: c["don"][0]["hua"])["don"][0]
    assert "8 giờ sáng 1/1" in chot(409)["loi"] and len(k.tra()) == 1  # khách chỉ có câu hứa, chưa có tin xác nhận nào trái với nó
    assert yen(k, lambda c: not c["don"][0]["soat"])
    tam.goi("PATCH", f"/api/don-khach/{ma}", **d["hua"]["doi"])
    chot()
    assert "Giao lúc: 8 giờ sáng 1/1" in k.tra(2)[1]


def test_khong_so_duoc_cau_vua_gui_thi_mo_lai_nut_va_nhac(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam)
    gui(tam, c, "Dạ soát hỏng, em giao đúng giờ ạ")
    yen(k, lambda c: c["don"][0]["soat"] == "chua")
    assert tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)["soat"] == ""


def test_bot_ghi_nhan_khach_xin_doi_thi_don_doi_nguoi_chon(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    c, ma = lap(k, tam, luc="5 giờ chiều 1/1")
    tam.goi("PATCH", f"/api/don-khach/{ma}", dien_thoai="0911000222")  # người đã sửa tay nên bot không tự ghi vào nháp nữa
    k.nhan("Đổi giờ giao sang 6 giờ chiều 1/1 được không đáp: Dạ em ghi nhận đổi sang 6 giờ chiều 1/1 ạ, nhân viên sẽ xác nhận lại ạ")
    d = yen(k, lambda c: c["don"][0]["hua"])["don"][0]
    assert d["hua"]["xin"] and d["hua"]["moi"] == "giao lúc 6 giờ chiều 1/1"
    assert "Khách xin đổi" in tam.goi("POST", f"/api/don-khach/{ma}/chot", 409, bao=True)["loi"]
    d = tam.goi("POST", f"/api/don-khach/{ma}/bo-hua")
    assert d["hua"] is None and "vẫn giữ giao lúc 5 giờ chiều 1/1" in d["cau_bao"]
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=False)


def test_khach_xin_doi_don_da_xac_nhan_thi_nhac_o_don_do_khong_de_them_don(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    c, ma = lap(k, tam, luc="5 giờ chiều 1/1")
    han = time.monotonic() + 20
    while tam.http.post(f"/api/don-khach/{ma}/chot", json={"bao": False}).status_code == 409:  # bot còn đang đọc câu "đặt bánh": làm như người dùng, đợi vài giây rồi bấm lại
        assert time.monotonic() < han
        time.sleep(0.2)
    assert k.cuoc()["don"][0]["trang_thai"] != "nhap"
    k.nhan('Đổi sang 6 giờ chiều 1/1 nhé đáp: {"tra_loi": "Dạ em ghi nhận đổi sang 6 giờ chiều 1/1 ạ, nhân viên sẽ xác nhận lại ạ", "don": {"kieu": "don", "mon": [{"ten": "Bông lan", "so_luong": 2}], "luc": "6 giờ chiều 1/1", "chot": true}}')
    c = yen(k, lambda c: c["don"][0]["hua"])
    assert len(c["don"]) == 1 and c["don"][0]["hua"]["xin"]


def test_phi_giao_da_noi_voi_khach_thi_vao_don_nguoi_go_so_khac_thi_don_nhac(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, phi=None)
    assert k.cuoc()["don"][0]["thieu"] == ["phí giao"]
    gui(tam, c, "Dạ phí giao quận 1 là 20.000đ ạ")
    d = yen(k, lambda c: not c["don"][0]["soat"])["don"][0]
    assert (d["phi"], d["phi_lech"], d["thieu"]) == (20_000, False, [])
    d = tam.goi("PATCH", f"/api/don-khach/{ma}", phi=35_000)
    assert d["phi_lech"] and d["phi_bao"] == 20_000
    assert not tam.goi("PATCH", f"/api/don-khach/{ma}", phi=None)["phi_lech"]  # để trống là theo số đã báo
    tam.goi("PATCH", f"/api/don-khach/{ma}", phi=35_000)
    assert not tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)["phi_lech"]  # tin xác nhận đã báo số mới


def test_so_dien_thoai_go_o_don_thi_vao_ho_so_dang_trong(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam)
    tam.goi("PATCH", f"/api/don-khach/{ma}", dien_thoai="0911000333")
    assert k.cuoc()["ho_so"]["dien_thoai"] == "0911000333"


def test_dang_nhin_trang_don_thi_don_moi_khong_noi_loi_bao(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()

    def bao_moi():
        k = khach_moi()
        k.nhan("Lấy 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông, mặc size L đáp: " + DON)
        k.tra()  # không mở cuộc chat: mở là chuông của cuộc đó coi như đã đọc
        ma = kho.mot(k.nao, "SELECT ma FROM kh_cuoc WHERE ngoai=?", k.ma)["ma"]
        return next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == f"khach/{ma}" and "muốn đặt hàng" in b["tieu_de"])
    don_khach._xem_don.clear()
    assert not bao_moi()["da_doc"]
    tam.goi("GET", "/api/don-khach")
    assert bao_moi()["da_doc"]


def test_khach_toi_lay_thi_khong_doi_dia_chi_va_goi_dung_chi(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="9 giờ sáng mai, lấy tại tiệm", dia_chi="", phi=None)
    d = k.cuoc()["don"][0]
    assert d["lay"] and d["thieu"] == [] and d["chan"] == ""  # đơn cũ chưa có ô tới lấy vẫn hiểu đúng
    tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu="Dạ vâng chị Lan ạ")
    assert "địa chỉ" in tam.goi("PATCH", f"/api/don-khach/{ma}", lay=False)["thieu"]
    d = tam.goi("PATCH", f"/api/don-khach/{ma}", lay=True, dia_chi="5 Trần Phú", phi=20000)
    assert (d["phi"], d["dia_chi"], d["thieu"]) == (None, "", [])
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)
    tin = k.tra(2)[-1]
    assert "đơn của chị ạ" in tin and "Lấy tại tiệm: 9 giờ sáng mai" in tin and "Giao" not in tin and "anh/chị" not in tin


def test_gio_noi_theo_hom_nay_thi_kem_ngay():
    from datetime import datetime
    nay = datetime(2026, 12, 25, 10)
    for vao, ra in {"6 giờ chiều mai": "6 giờ chiều mai (26/12)", "mai 9h30": "mai 9h30 (26/12)", "tối nay": "tối nay (25/12)", "sáng mốt": "sáng mốt (27/12)", "chiều 26/12": "chiều 26/12", "cuối tuần": "cuối tuần", "giao chị Mai": "giao chị Mai"}.items():
        assert don_khach._ngay(vao, nay) == ra
    assert don_khach._cung_ngay("3 giờ chiều", "2 giờ chiều mai (26/12)") == "3 giờ chiều (26/12)"
    assert don_khach._cung_ngay("3 giờ chiều nay (25/12)", "2 giờ chiều mai (26/12)") == "3 giờ chiều nay (25/12)" and don_khach._cung_ngay("3 giờ chiều", "") == "3 giờ chiều"


def test_giu_nhu_cu_roi_xac_nhan_luon_thi_tin_xac_nhan_noi_ro_tiem_giu_gio_cu(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="10 giờ sáng 1/1")
    goi = lambda duong, ma_tra=200, **t: tam.goi("POST", f"/api/don-khach/{ma}/{duong}", ma_tra, **t)  # noqa: E731
    gui(tam, c, "Dạ em dời giờ giao sang 2 giờ chiều 1/1 ạ")
    yen(k, lambda c: c["don"][0]["hua"])
    d = goi("bo-hua")
    assert d["giu"] == {"nghi": "giao lúc 2 giờ chiều 1/1", "that": "giao lúc 10 giờ sáng 1/1"}
    gui(tam, c, "Dạ em cảm ơn ạ")  # câu khác xen vào thì khách vẫn chưa biết
    goi("chot", bao=True)
    tin = k.tra(3)[-1]
    assert tin.startswith("Dạ em xin lỗi ") and "giao lúc 10 giờ sáng 1/1, không phải giao lúc 2 giờ chiều 1/1" in tin.split("\n")[0]
    assert "Giao lúc: 10 giờ sáng 1/1" in tin and k.cuoc()["don"][0]["giu"] is None
    # Đơn đã xác nhận rồi mà lại hứa rồi giữ như cũ: khách chưa có bản đúng, và bản gửi lại cũng nói rõ
    gui(tam, c, "Dạ em dời giờ giao sang 3 giờ chiều 1/1 ạ")
    yen(k, lambda c: c["don"][0]["hua"])
    assert goi("bo-hua")["bao"] == "moi"
    goi("bao")
    assert "không phải giao lúc 3 giờ chiều 1/1" in k.tra(5)[-1] and goi("bao", 409)


def test_da_gui_cau_bao_lai_thi_tin_xac_nhan_khoi_xin_loi_lan_nua_sua_gio_khac_thi_van_noi_ro(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="10 giờ sáng 1/1")
    gui(tam, c, "Dạ em dời giờ giao sang 2 giờ chiều 1/1 ạ")
    yen(k, lambda c: c["don"][0]["hua"])
    gui(tam, c, tam.goi("POST", f"/api/don-khach/{ma}/bo-hua")["cau_bao"])
    assert yen(k, lambda c: not c["don"][0]["soat"])["don"][0]["giu"] is None
    gui(tam, c, "Dạ em dời giờ giao sang 3 giờ chiều 1/1 ạ")
    yen(k, lambda c: c["don"][0]["hua"])
    assert tam.goi("PATCH", f"/api/don-khach/{ma}", luc="4 giờ chiều 1/1")["giu"]["nghi"] == "giao lúc 3 giờ chiều 1/1"
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=True)
    assert "giao lúc 4 giờ chiều 1/1, không phải giao lúc 3 giờ chiều 1/1" in k.tra(4)[-1]


def test_hua_noi_vong_thi_tinh_ra_gio_moi_tu_gio_cua_don(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="9 giờ sáng 1/1")
    gui(tam, c, "Dạ vậy em giao trễ 60 phút so với giờ mình đặt nha")
    d = yen(k, lambda c: c["don"][0]["hua"])["don"][0]
    assert d["hua"]["moi"] == "giao lúc 10 giờ sáng 1/1" and d["hen"] == "9 giờ sáng 1/1"


def test_doi_gio_theo_so_phut():
    from datetime import datetime
    nay = datetime(2026, 12, 31, 8)
    for (luc, lech), ra in {("9 giờ sáng mai (1/1)", 60): "10 giờ sáng mai (1/1)", ("9 giờ sáng mai (1/1)", -30): "8 giờ rưỡi sáng mai (1/1)", ("11 giờ trưa nay (31/12)", 120): "1 giờ chiều nay (31/12)", ("5 giờ chiều 1/1", 90): "6 giờ rưỡi chiều 1/1", ("5 giờ chiều 1/1", 120): "7 giờ tối 1/1", ("14h30 1/1", 45): "15h15 1/1",
                          ("9:30 mai (1/1)", 30): "10:00 mai (1/1)", ("9 giờ sáng mai (1/1)", 1440): "9 giờ sáng 2/1", ("chiều mai (1/1)", 60): "chiều mai (1/1), trễ hơn 1 tiếng", ("", -30): "chưa có giờ, sớm hơn 30 phút", ("3 giờ tới 4 giờ chiều", 60): "3 giờ tới 4 giờ chiều, trễ hơn 1 tiếng"}.items():
        assert don_khach._cong_gio(luc, lech, nay) == ra, luc


def test_khach_xin_doi_luc_nguoi_dang_lo_cuoc_thi_don_van_nhac(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="3 giờ chiều 1/1")
    gui(tam, c, "Dạ em chào Lan ạ")
    assert not k.cuoc()["don"][0]["soat"]
    k.nhan("soát chậm, cho mình đổi sang 4 giờ chiều 1/1 ạ")
    d = yen(k, lambda c: c["don"][0]["soat"] == "dang")["don"][0]
    assert d["soat_khach"] and "Khách vừa nhắn" in tam.goi("POST", f"/api/don-khach/{ma}/chot", 409, bao=True)["loi"]
    d = yen(k, lambda c: c["don"][0]["hua"])["don"][0]
    assert d["hua"]["xin"] and d["hua"]["moi"] == "giao lúc 4 giờ chiều 1/1"
    tam.goi("POST", f"/api/don-khach/{ma}/chot", 409, bao=True)


def test_cau_xa_giao_thi_khong_khoa_nut_xac_nhan(tam, khach_moi):  # noqa: F811
    k = khach_moi()
    c, ma = lap(k, tam, luc="3 giờ chiều 1/1")
    d, doc = don_khach.lay(k.nao, ma), lambda chu: don_khach._can_doc(k.nao, d, chu, "nguoi")
    for chu in ("Dạ em chào chị Lan ạ.", "Em cảm ơn chị đã đặt bánh bên em ạ.", "Chị đợi em một chút nha.", "Chúc chị buổi sáng vui vẻ ạ.", "Dạ vâng ạ."):
        assert not doc(chu), chu
    for chu in ("Dạ chiều nha chị", "Dạ em đổi một chút nha", "Dạ em giao một bánh nha", "Dạ trễ xíu nha chị", "Dạ em bớt cho chị một cái ạ", "Dạ em đến buổi sáng nha"):
        assert doc(chu), chu
    k.nhan("đổi sang 6 giờ được không")
    yen(k, lambda c: any("6 giờ" in t["chu"] for t in c["tin"]))
    assert doc("Dạ vâng ạ.") and not doc("Dạ em chào chị ạ")  # nhận lời trơn thì điều nhận nằm ở tin khách vừa nhắn


def test_don_bot_vua_len_thi_xac_nhan_duoc_ngay_khong_ai_gui_gi_thi_khong_hien_dang_so(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("Lấy 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông đáp: " + DON.replace("Dạ em ghi lại rồi ạ", "Dạ soát chậm, em ghi lại rồi ạ, phí giao 25.000đ"))
    k.tra()
    assert yen(k, lambda c: c["don"])["don"][0]["soat"] == ""


def test_chuong_ghi_dung_tong_cua_don_va_thoi_doi_bam_khi_don_da_xong(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("Lấy 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông đáp: " + DON.replace("Dạ em ghi lại rồi ạ", "Dạ em ghi lại rồi ạ, phí giao 25.000đ"))
    k.tra()
    ma_cuoc = kho.mot(k.nao, "SELECT ma FROM kh_cuoc WHERE ngoai=?", k.ma)["ma"]
    dong = lambda: next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == f"khach/{ma_cuoc}" and "2 Áo thun polo" in b["chu"])  # noqa: E731
    d = kho.mot(k.nao, "SELECT ma, so FROM dk_don WHERE cuoc=?", ma_cuoc)
    assert dong()["loai"] == "can_quyet" and "Tổng 525.000đ, gồm phí giao 25.000đ" in dong()["chu"]
    assert tam.goi("PATCH", f"/api/don-khach/{d['ma']}", luc="8 giờ sáng 1/1", phi=30_000)["phai_tra"] == 530_000
    assert "Tổng 530.000đ" in dong()["chu"] and "8 giờ sáng 1/1" in dong()["chu"]
    yen(k, lambda c: not c["don"][0]["soat"])
    tam.goi("POST", f"/api/don-khach/{d['ma']}/chot", bao=False)
    b = dong()
    assert b["loai"] == "da_xong" and b["da_doc"] and b["tieu_de"].startswith(f"Đơn {d['so']} của ") and b["tieu_de"].endswith("đã xác nhận")


HAI_GIA = "1\tMón\tCỡ vừa\tCỡ lớn\n2\tTrà đào cam sả\t45000\t52000\n3\tBạc xỉu\t32000\t39000"


@pytest.mark.parametrize("bang", [HAI_GIA, "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Trà đào cam sả | 45.000đ | 52.000đ |\n\n| Bạc xỉu | 32.000đ | 39.000đ |", "- Trà đào cam sả: cỡ vừa 45.000đ, cỡ lớn 52.000đ\n- Bạc xỉu size M 32k, size L 39k"])
def test_khach_noi_co_nao_thi_don_lay_dung_gia_co_do(bang):
    n = kiem_khach.doc_nguon(bang)
    don = lambda hoi, *mon: bot_khach._don_that({"kieu": "don", "mon": [{"ten": t, "so_luong": sl, "ghi": g} for t, sl, g in mon]}, n, hoi, hoi)  # noqa: E731
    d = don("8 trà đào cam sả cỡ lớn ít đá với 5 bạc xỉu cỡ vừa", ("Trà đào cam sả", 8, "cỡ lớn, ít đá"), ("Bạc xỉu", 5, "cỡ vừa"))
    assert d["tong"] == 576_000 and [(m["gia"], m["ghi"]) for m in d["mon"]] == [(52_000, "ít đá"), (32_000, "")] and "lớn" in d["mon"][0]["ten"]
    assert don("lấy 2 ly to nha", ("trà đào", 2, ""))["tong"] == 104_000  # model quên ghi cỡ, cả cuộc khách chỉ nói một cỡ
    m, = don("lấy 2 bạc xỉu, vừa nãy em hỏi đó", ("Bạc xỉu", 2, ""))["mon"]
    assert m["gia"] is None and [c["gia"] for c in m["chon"]] == [32_000, 39_000]
    assert don("lấy 2 bạc xỉu", ("Bạc xỉu", 2, "cỡ lớn"))["mon"][0]["gia"] is None  # cỡ do model tự nghĩ ra thì không nhận


def test_khach_chua_noi_co_thi_bam_mot_co_la_xong_va_bot_khong_xoa_mat(tam, khach_moi, nao):  # noqa: F811
    k = khach_moi()
    k.nhan("Đặt 2 bạc xỉu, 0909")
    c = kho.mot(nao, "SELECT * FROM kh_cuoc WHERE ngoai=?", k.ma)
    mon = {"ten": "Bạc xỉu", "sl": 2, "gia": None, "ghi": "ít đường", "chon": [{"ten": "Bạc xỉu cỡ vừa", "co": "Cỡ vừa", "gia": 32_000}, {"ten": "Bạc xỉu cỡ lớn", "co": "Cỡ lớn", "gia": 39_000}]}
    ma = don_khach._them(nao, "don", c, {"mon": [mon], "luc": "", "ten": "Lan", "dien_thoai": "0900000001", "dia_chi": "", "ghi": "", "lay": True})
    assert "giá" in tam.goi("POST", f"/api/don-khach/{ma}/chot", 400, bao=False)["loi"]
    r = tam.goi("POST", f"/api/don-khach/{ma}/chon", mon=0, chon=1)
    assert (r["tong"], r["thieu"], r["chan"], r["mon"][0]["ten"], r["mon"][0]["ghi"]) == (78_000, [], "", "Bạc xỉu cỡ lớn", "ít đường")
    don_khach.tu_bot(nao, {"dat": {"muc_tien": 0}}, c["ma"], {"kieu": "don", "mon": [mon], "luc": "", "chot": False, "lay": True})  # khách nhắn thêm, bot nghe lại đơn mà vẫn không rõ cỡ
    assert don_khach.ra(nao, don_khach.lay(nao, ma))["tong"] == 78_000
    tam.goi("POST", f"/api/don-khach/{ma}/chon", 409, mon=0, chon=0)
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=False)
    assert kho.mot(nao, "SELECT dung FROM dk_don WHERE ma=?", ma)["dung"] == 1  # điền chỗ khách chưa nói thì không phải bot lên sai


def test_chon_co_xong_thi_cau_de_san_viet_lai_theo_don(tam, khach_moi, bot):  # noqa: F811
    """Trước đây chọn cỡ rồi mà câu trong ô vẫn hỏi khách cỡ nào."""
    k = khach_moi()
    k.nhan("Lấy 2 áo thun đáp: Dạ mình lấy loại nào ạ")
    c = yen(k, lambda c: c["tin"])
    chon = [{"ten": f"Áo thun {t}", "co": t, "gia": g} for t, g in (("cotton", 150000), ("polo", 250000))]
    ma = don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [{"ten": "Áo thun", "sl": 2, "gia": None, "ghi": "", "chon": chon}], **TRONG})
    tam.goi("POST", f"/api/bot-khach/soan/{c['ma']}", san=True)
    luc = kho.mot(k.nao, "SELECT count(*) n FROM bk_luot WHERE cuoc=? AND ket<>'doc'", c["ma"])["n"]
    tam.goi("POST", f"/api/don-khach/{ma}/chon", mon=0, chon=1)
    assert k.cuoc()["nhap"]["dang_lai"] == "don"
    yen(k, lambda c: not c["nhap"]["dang_lai"])
    vao = [x for x in goi_model() if "Lấy 2 áo thun đáp" in x["vao"]][-1]["vao"]
    assert "- 2 Áo thun polo, 250.000đ một cái" in vao.split("# Đơn đang mở")[1]
    assert kho.mot(k.nao, "SELECT count(*) n FROM bk_luot WHERE cuoc=? AND ket<>'doc'", c["ma"])["n"] == luc + 1
    tam.goi("PATCH", f"/api/don-khach/{ma}", ghi="")  # lưu mà không đổi gì thì câu để yên
    assert not k.cuoc()["nhap"]["dang_lai"]
    tam.goi("POST", f"/api/don-khach/{ma}/bo")


def test_model_chep_so_luong_vao_ten_mon_thi_van_la_mon_dang_co(tam, monkeypatch):
    import asyncio
    import json

    async def hoi(*_, **__):
        return {"ket": "xin", "mon": [{"ten": "3 Muối Mây cỡ lớn", "so_luong": 3}]}
    monkeypatch.setattr(don_khach.dong_co, "hoi_json", hoi)
    nao = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    nd = {"mon": [{"ten": "Muối Mây cỡ lớn", "sl": 3, "gia": 45000, "ghi": ""}], "luc": "", "dia_chi": "", "phi": None}
    ra = asyncio.run(don_khach._doc_cau(nao, {"nd": json.dumps(nd), "hua": "", "cuoc": "khong-co", "kieu": "don"}, "ok cảm ơn shop", "khach", None))
    assert ra["mon"] == nd["mon"]
