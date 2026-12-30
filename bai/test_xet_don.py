"""Khách chốt đơn thì có đúng một đơn, dù bot đang ở chế độ nào và ai đang lo cuộc chat."""
import asyncio
import json
import time
from concurrent.futures import ThreadPoolExecutor

from test_bot_khach import B, bot, cg, goi_model, kenh_bot, khach_moi, yen  # noqa: F401
from playwright.sync_api import expect
from test_khach import hang, nao  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

import pytest

from zero import kho, kiem_khach
from zero.mang import bot_khach, xet_don


def dat(sl: int = 2, dia_chi: str = "5 Hàng Bông", luc: str = "", **them) -> str:
    return json.dumps({"ket": "dat", "kieu": "don", "ten": "Hoa", "dien_thoai": "0912000111", "dia_chi": dia_chi, "luc": luc, "mon": [{"ten": "Áo thun polo", "so_luong": sl}], **them}, ensure_ascii=False)


CHOT = "Chốt 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông đọc ra: " + dat()


def gui(tam, c, chu):  # noqa: F811
    return tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", chu=chu)


def don(k) -> list[tuple]:
    return [(d["mon"][0]["ten"], d["mon"][0]["sl"], d["mon"][0]["gia"], d["dia_chi"]) for d in k.cuoc()["don"] if d["trang_thai"] != "bo"]


MOT = [("Áo thun polo", 2, 250_000, "5 Hàng Bông")]


def test_khach_chot_sau_khi_nguoi_bam_gui_cau_zero_soan_thi_co_don_va_khong_tinh_la_nguoi_nhan_cuoc(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("soan")
    k = khach_moi()
    k.nhan("polo sao đáp: Dạ áo thun polo 250.000đ ạ")
    c = yen(k, lambda c: c["nhap"])
    gui(tam, c, c["nhap"]["gui"])
    c = k.cuoc()
    assert c["ai"] != "nguoi" and not c["nhan_lai"]  # bấm Gửi câu Zero soạn là duyệt câu đó, bot không phải nhường
    don_ = json.loads(dat())
    k.nhan("Chốt 2 áo thun polo, mình Hoa 0912000111, 5 Hàng Bông đáp: " + json.dumps({"tra_loi": "Dạ em ghi nhận 2 áo thun polo ạ", "loai": "mua", "ho_so": {k_: don_[k_] for k_ in ("ten", "dien_thoai", "dia_chi")}, "don": {"kieu": "don", "mon": don_["mon"], "luc": "", "chot": True}}, ensure_ascii=False))
    c = yen(k, lambda c: c["don"] and c["nhap"])
    assert don(k) == MOT and c["nhap"]["gui"].startswith("Dạ em ghi nhận")
    gui(tam, c, c["nhap"]["gui"])
    assert don(k) == MOT


def test_nguoi_tu_go_tra_loi_thi_van_la_nguoi_nhan_cuoc(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("soan")
    k = khach_moi()
    k.nhan("polo sao đáp: Dạ áo thun polo 250.000đ ạ")
    gui(tam, yen(k, lambda c: c["nhap"]), "Chị đợi em xíu, em ra kho xem còn màu nào")
    assert k.cuoc()["ai"] == "nguoi" and k.cuoc()["nhan_lai"]


@pytest.mark.parametrize("che, truoc", [("soan", "nguoi"), ("tu", "nguoi"), ("tat", ""), ("tu", "can")])
def test_khach_chot_luc_khong_ai_soan_thi_van_co_mot_don(tam, bot, khach_moi, che, truoc):  # noqa: F811
    """Người đang lo cuộc, bot tắt, hay cuộc đang đợi người: không có câu nào được soạn, đơn vẫn lên."""
    bot["bat"](che)
    k = khach_moi()
    k.nhan("cho mình gặp nhân viên" if truoc == "can" else "chào shop")
    c = yen(k, lambda c: c["can"] if truoc == "can" else c["tin"])
    if truoc == "nguoi":
        gui(tam, c, "Dạ chị là chủ tiệm đây ạ, mình cần gì")
    k.nhan(CHOT)
    yen(k, lambda c: c["don"])
    assert don(k) == MOT and k.cuoc()["ho_so"]["dien_thoai"] == "0912000111"


def test_tat_tu_soan_ma_khach_chot_thi_van_co_don(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("soan")
    tam.goi("PATCH", f"{B}/tien/soan-san", bat=False)
    try:
        k = khach_moi()
        k.nhan("polo sao")
        gui(tam, yen(k, lambda c: c["tin"]), "Dạ 250 ngàn ạ, mình lấy mấy cái")
        k.nhan(CHOT)
        yen(k, lambda c: c["don"])
        assert don(k) == MOT
    finally:
        tam.goi("PATCH", f"{B}/tien/soan-san", bat=True)


def test_nguoi_vao_tra_loi_dung_luc_bot_dang_soan_thi_don_khong_mat(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k, d = khach_moi(), json.loads(dat())
    k.nhan("soạn chậm, chốt 2 áo thun polo, 0912000111, 5 Hàng Bông đáp: " + json.dumps({"tra_loi": "Dạ em ghi lại ạ", "loai": "mua", "ho_so": {"dia_chi": "5 Hàng Bông"}, "don": {"kieu": "don", "mon": d["mon"], "luc": "", "chot": True}}, ensure_ascii=False))
    gui(tam, yen(k, lambda c: c["soan"]), "Để chị lo khách này")
    yen(k, lambda c: c["don"])
    assert don(k) == MOT and len(k.tra()) == 1


def test_khach_doi_roi_huy_thi_don_theo_khong_de_don_thu_hai_va_lay_lai_duoc(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan(CHOT)
    ma = yen(k, lambda c: c["don"])["don"][0]["ma"]
    k.nhan("à đổi thành 5 cái, giao 9 Hàng Gai đọc ra: " + dat(5, "9 Hàng Gai"))
    yen(k, lambda c: c["don"][0]["mon"][0]["sl"] == 5)
    assert don(k) == [("Áo thun polo", 5, 250_000, "9 Hàng Gai")]
    k.nhan('thôi mình huỷ nha đọc ra: {"ket": "huy"}')
    c = yen(k, lambda c: c["don"][0]["khach_huy"])
    assert not don(k) and len(c["don"]) == 1
    k.nhan("à thôi vẫn lấy như cũ nha đọc ra: " + dat(5, "9 Hàng Gai"))
    yen(k, lambda c: c["don"][0]["trang_thai"] == "nhap")
    assert [d["ma"] for d in k.cuoc()["don"]] == [ma]
    tam.goi("POST", f"/api/don-khach/{ma}/bo")
    assert tam.goi("POST", f"/api/don-khach/{ma}/lay-lai")["trang_thai"] == "nhap"
    tam.goi("PATCH", f"/api/don-khach/{ma}", phi=0)
    k.nhan('hay thôi huỷ đi đọc ra: {"ket": "huy"}')  # người đã quyết giữ đơn: chỉ nhắc, không tự bỏ
    c = yen(k, lambda c: c["don"][0]["xin_huy"])
    assert c["don"][0]["trang_thai"] == "nhap" and "xin huỷ" in tam.goi("POST", f"/api/don-khach/{ma}/chot", 409, bao=False)["loi"]


def test_don_da_xac_nhan_thi_khach_doi_khong_de_don_moi_dat_them_thi_co_don_moi(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan(CHOT)
    ma = yen(k, lambda c: c["don"])["don"][0]["ma"]
    tam.goi("PATCH", f"/api/don-khach/{ma}", phi=0)
    tam.goi("POST", f"/api/don-khach/{ma}/chot", bao=False)
    k.nhan("đổi thành 3 cái nha đọc ra: " + dat(3))
    k.nhan("cảm ơn shop")
    doi_xong(k)
    assert len(k.cuoc()["don"]) == 1
    k.nhan("đặt thêm một đơn nữa cho mẹ, 4 áo thun polo giao 7 Hàng Mã đọc ra: " + dat(4, "7 Hàng Mã", ket="them"))
    c = yen(k, lambda c: len(c["don"]) == 2)
    assert (c["don"][0]["mon"][0]["sl"], c["don"][0]["dia_chi"], c["don"][1]["trang_thai"]) == (4, "7 Hàng Mã", "chot")
    k.nhan('thôi huỷ hết đi đọc ra: {"ket": "huy"}')
    assert yen(k, lambda c: c["don"][0]["khach_huy"])["don"][1]["trang_thai"] == "chot"


def doi_xong(k) -> None:
    """Đợi mọi lượt đọc của cuộc này xong."""
    ma = kho.mot(k.nao, "SELECT ma FROM kh_cuoc WHERE ngoai=?", k.ma)["ma"]
    so = kho.mot(k.nao, "SELECT max(so) s FROM kh_tin WHERE cuoc=? AND vai='khach'", ma)["s"]
    het = time.monotonic() + 15
    while xet_don._da_xet.get((k.nao, ma), 0) < so and time.monotonic() < het:
        time.sleep(0.05)
    assert xet_don._da_xet.get((k.nao, ma), 0) >= so


def test_da_giao_hay_nguoi_da_bo_thi_loi_dat_cu_khong_thanh_don_moi(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    k = khach_moi()
    k.nhan(CHOT)
    ma = yen(k, lambda c: c["don"])["don"][0]["ma"]
    tam.goi("POST", f"/api/don-khach/{ma}/bo")
    time.sleep(1.1)  # giờ trong sổ tính tới giây
    k.nhan("shop có giao sang quận 7 không")
    doi_xong(k)
    assert not don(k)
    tin = (kho.goc / "phien-gia" / "vao-doc-don").read_text("utf-8").split("# Cuộc chat, đọc ra đơn\n")[1]
    assert "quận 7" in tin and "Chốt 2" not in tin


def test_model_nghe_mua_ma_khach_chi_hoi_gia_thi_khong_doc_va_khong_co_don(tam, bot, khach_moi):  # noqa: F811
    bot["bat"]("tat")
    lan = lambda: len(p.read_text()) if (p := kho.goc / "phien-gia" / "lan-doc-don").exists() else 0  # noqa: E731
    k, truoc = khach_moi(), lan()
    for chu in ("chào shop", "polo sao shop", "cảm ơn nha"):
        k.nhan(chu)
        yen(k, lambda c, chu=chu: c["tin"][-1]["chu"] == chu)
        doi_xong(k)
    assert lan() == truoc and not don(k)


def test_len_don_tu_cuoc_nay(tam, bot, khach_moi, nao):  # noqa: F811
    """Ba chấm của cuộc chat: người bảo lên đơn thì đọc cả cuộc, bấm lần nữa vẫn đơn đó, không có món nào thì nói rõ."""
    k = khach_moi()
    k.nhan("chào shop")
    ma = yen(k, lambda c: c["tin"])["ma"]
    assert not tam.goi("POST", "/api/xet-don", cuoc=ma)["ma"]
    k.nhan('polo với cotton cái nào mát, chắc 2 áo thun polo ở 5 Hàng Bông đọc ra: {"ket": "khong"}')
    doi_xong(k)
    assert not don(k)
    kho.ghi(nao, "UPDATE kh_tin SET chu=? WHERE cuoc=? AND chu LIKE 'polo%'", "chắc 2 áo thun polo, 5 Hàng Bông đọc ra: " + dat(), ma)
    r = tam.goi("POST", "/api/xet-don", cuoc=ma)
    assert don(k) == MOT and not r["co_san"]
    assert tam.goi("POST", "/api/xet-don", cuoc=ma)["ma"] == r["ma"] and len(don(k)) == 1
    tam.goi("POST", f"/api/don-khach/{r['ma']}/bo")
    assert tam.goi("POST", "/api/xet-don", cuoc=ma)["ma"] != r["ma"] and don(k) == MOT


def test_len_don_bang_ba_cham_roi_khach_huy_thi_the_don_noi_ro_va_lay_lai_duoc(p, tam, bot, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("polo hay cotton mát hơn")
    ma = yen(k, lambda c: c["tin"])["ma"]
    doi_xong(k)
    p.goto(f"/#/khach/{ma}")
    len_don = lambda: (p.get_by_role("button", name="Tuỳ chọn cho cuộc này").click(), p.get_by_role("menuitem", name="Lên đơn từ cuộc này").click())  # noqa: E731
    len_don()
    expect(p.get_by_text("Zero chưa thấy khách chọn món nào trong cuộc này.")).to_be_visible()
    kho.ghi(k.nao, "UPDATE kh_tin SET chu=? WHERE cuoc=?", "chắc 2 áo thun polo, 5 Hàng Bông đọc ra: " + dat(), ma)
    len_don()
    the = p.locator(".kh-phai .kh-don")
    expect(the).to_contain_text("2 Áo thun polo")
    p.get_by_role("button", name="Tuỳ chọn cho cuộc này").click()
    expect(p.get_by_role("menuitem", name="Lên đơn từ cuộc này")).to_have_count(0)  # đang có bản nháp rồi
    p.keyboard.press("Escape")
    k.nhan('thôi mình huỷ nha đọc ra: {"ket": "huy"}')
    expect(the).to_contain_text("Khách huỷ")
    the.get_by_role("button", name="Lấy lại đơn").click()
    expect(the).to_contain_text("Đợi xác nhận")
    k.nhan('thôi bỏ đơn đi mà đọc ra: {"ket": "huy"}')
    expect(the).to_contain_text("Khách xin huỷ đơn này.")
    the.get_by_role("button", name="Bỏ đơn").click()
    expect(the).to_contain_text("Đã bỏ")


def test_bot_nho_don_dang_noi_khi_khach_chi_gui_dia_chi(bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k, d = khach_moi(), json.loads(dat())
    k.nhan("lấy 2 áo thun polo đáp: " + json.dumps({"tra_loi": "Dạ 2 áo thun polo là 500.000đ, mình cho em xin địa chỉ ạ", "loai": "mua", "don": {"kieu": "don", "mon": d["mon"], "luc": "", "chot": False}}, ensure_ascii=False))
    k.tra()
    k.nhan('5 Hàng Bông nha, 0912000111 đáp: {"tra_loi": "Dạ mình muốn đặt món gì ạ?", "ho_so": {"dia_chi": "5 Hàng Bông", "dien_thoai": "0912000111"}} | {"tra_loi": "Dạ em ghi nhận giao tới 5 Hàng Bông ạ", "ho_so": {"dia_chi": "5 Hàng Bông", "dien_thoai": "0912000111"}}')
    assert k.tra(2)[1] == "Dạ em ghi nhận giao tới 5 Hàng Bông ạ"  # hỏi lại món là câu bị chặn, viết lại
    vao = [x for x in goi_model() if "0912000111 đáp" in x["vao"].split("cần trả lời")[-1]][0]["vao"]
    assert "2 Áo thun polo, 250.000đ" in vao.split("# Đơn đang mở")[1] and "đừng hỏi lại món" in vao
    assert yen(k, lambda c: c["don"][0]["dia_chi"]) and don(k) == MOT


@pytest.mark.parametrize("them", ["", "Muối Mây, giá 39.000 đ", "Tiệm đã trả lời một khách khác. Khách hỏi: bớt không\nTrả lời: Dạ Muối Mây cỡ lớn 40.000đ ạ"])
def test_mon_ghi_o_hai_noi_thi_don_khong_mat_co_va_gia(them):
    """Khách hỏi "muối mây lớn nhiu" rồi "cho mình 2 ly lớn": trí nhớ có thêm một dòng giá thì đơn vẫn có cỡ và giá."""
    bang = "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Muối Mây | 39.000đ | 45.000đ |\n| Bạc xỉu | 32.000đ | 39.000đ |"
    d = lambda nguon: bot_khach._don_that({"kieu": "don", "mon": [{"ten": "Muối Mây", "so_luong": 2, "ghi": "cỡ lớn"}]}, nguon, "cho mình 2 ly lớn", "muối mây lớn nhiu\ncho mình 2 ly lớn")["mon"][0]  # noqa: E731
    loai = "tra" if "khách khác" in them else "nho"
    cac = [d(bot_khach._tach_nguon(bang, [{"loai": loai, "chu": them}])), *([d(kiem_khach.doc_nguon(f"{bang}\n\n{them}"))] if loai == "nho" else [])]
    assert [(m["ten"], m["gia"]) for m in cac] == [("Muối Mây cỡ lớn", 45_000)] * len(cac)


@pytest.mark.parametrize("chu, phi", [("Dạ em giao miễn phí tới 30 Lê Lai ạ", 0), ("Tổng 207.000đ, được miễn phí giao ạ", 0), ("Lê Lai trong 2 km nên mình được miễn phí giao ạ", 0), ("Đơn của chị nên em freeship ạ", 0), ("Đơn 180.000đ trong 2 km nên em không tính phí giao ạ", 0),
                                      ("Dạ đơn từ 150.000đ thì miễn phí giao ạ", None), ("Chị thêm 1 ly nữa là được miễn phí giao ạ", None), ("Đơn chưa đủ 150.000đ nên chưa được miễn phí giao ạ", None), ("Bên em giao trong 2 km thì miễn phí", None), ("Đơn từ 300.000đ miễn phí giao, đơn của mình phí giao 20.000đ ạ", 20_000)])
def test_da_noi_mien_phi_giao_cho_dung_don_do_thi_phi_la_0(chu, phi):
    assert bot_khach.phi_giao([chu]) == phi


def test_mo_lai_zero_luc_nguoi_dang_lo_cuoc_thi_van_doc_ra_don(tam, bot, khach_moi, nao):  # noqa: F811
    k = khach_moi()
    kho.sua(nao, "bk_bot", bot["ma"], xoa=1)  # lúc khách nhắn thì chưa đọc được gì, như khi Zero tắt giữa chừng
    k.nhan(CHOT)
    ma = yen(k, lambda c: c["tin"])["ma"]
    time.sleep(0.3)
    kho.sua(nao, "bk_bot", bot["ma"], xoa=0)
    kho.sua(nao, "kh_cuoc", ma, lo="nguoi", nguoi_luc=kho.bay_gio())
    assert not don(k)

    async def mo_lai():
        await bot_khach.chay_nen()
        await bot_khach._chay[(nao, ma)]
        await xet_don._doc[(nao, ma)]
    with ThreadPoolExecutor(1) as luong:  # trình duyệt thử đang giữ vòng sự kiện của luồng này
        luong.submit(asyncio.run, mo_lai()).result()
    assert don(k) == MOT
