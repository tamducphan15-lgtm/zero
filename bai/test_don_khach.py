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
    assert (d["trang_thai"], d["mon"][0]["ten"], d["mon"][0]["gia"], d["tong"], d["thieu"]) == ("nhap", "Áo thun polo", 250_000, 500_000, [])
    assert (c["ho_so"]["dien_thoai"], c["ho_so"]["dia_chi"], c["ho_so"]["ghi"]) == ("0912000111", "5 Hàng Bông", "mặc size L")
    k.nhan("à giao cho mẹ mình ở 9 Hàng Gai đáp: " + DON.replace("5 Hàng Bông", "9 Hàng Gai").replace('"ten": "Hoa"', '"ten": ""'))
    c = yen(k, lambda c: c["don"][0]["dia_chi"] == "9 Hàng Gai")
    assert len(c["don"]) == 1 and c["ho_so"]["dia_chi"] == "5 Hàng Bông"  # sửa đúng bản nháp đang có, hồ sơ giữ địa chỉ cũ
    k.tra(2)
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
    k.nhan("Lấy 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông, mặc size L đáp: " + DON)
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


def test_phi_giao_lay_dung_con_so_tiem_vua_noi():
    from zero.mang.bot_khach import phi_giao
    assert phi_giao(["Dạ phí giao 15.000đ ạ", "Dạ phí giao là 20.000đ, chiều mai giao ạ", "Dạ em cảm ơn ạ"]) == 20_000
    assert phi_giao(["Dạ phí giao trong Đà Lạt là 20.000đ ạ. Em ghi 2 bánh rồi ạ"]) == 20_000 and phi_giao(["Phí giao cho đơn từ 300.000đ thì tiệm chịu"]) is None
    assert phi_giao(["Dạ miễn phí giao 300.000đ trở lên"]) is None and phi_giao(["Phí giao 15.000đ - 25.000đ tuỳ xa gần"]) is None and phi_giao(["Bánh 85.000đ ạ"]) is None
