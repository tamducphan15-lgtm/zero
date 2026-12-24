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
