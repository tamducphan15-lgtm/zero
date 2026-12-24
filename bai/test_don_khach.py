"""Đơn và lịch từ cuộc chat: bot chỉ lên nháp, giá do code tra, người xác nhận; đủ 50 đơn liền đúng mới được tự chốt."""
from test_bot_khach import bot, cg, kenh_bot, khach_moi, yen  # noqa: F401
from test_khach import hang, nao  # noqa: F401

from zero import kho
from zero.mang import don_khach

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


def lap(k, tam, **them) -> tuple[dict, str]:  # noqa: F811
    """Một khách với một đơn nháp 2 Bông lan. Trả (cuộc chat, mã đơn)."""
    k.nhan("đặt bánh")
    c = yen(k, lambda c: c["tin"])
    return c, don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [{"ten": "Bông lan", "sl": 2, "gia": 85000, "ghi": ""}], **TRONG, "phi": 20000, **them})


def test_don_doi_xac_nhan_la_viec_dang_cho_nguoi_o_moi_cho_dem(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    dem = lambda: tam.goi("GET", "/api/khach/dem")  # noqa: E731
    k.nhan("chào shop")
    k.tra()
    c = yen(k, lambda c: c["ai"] == "bot")
    truoc = dem()
    ma = don_khach._them(k.nao, "don", kho.mot(k.nao, "SELECT * FROM kh_cuoc WHERE ma=?", c["ma"]), {"mon": [], **TRONG})
    assert dem() == {"cho": truoc["cho"] + 1, "don": truoc["don"] + 1}
    loc = lambda ten: [x["ma"] for x in tam.goi("GET", "/api/khach/cuoc?loc=" + ten)["ds"]]  # noqa: E731
    assert c["ma"] in loc("cho") and c["ma"] not in loc("bot") and k.cuoc()["don_cho"] == 1
    assert "đợi người xác nhận" in tam.hoi('zero xem_khach {"loc": "cho"}')["chu"]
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
