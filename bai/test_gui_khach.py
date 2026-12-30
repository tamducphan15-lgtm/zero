"""Tin tới khách đúng một lần, đúng câu người bấm vừa đọc: hai người cùng bấm, khách nhắn chen vào, đơn đổi, cổng chặn, thẻ bấm muộn, khách xin xoá."""
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
from playwright.sync_api import expect
from test_bot_khach import Khach, yen  # noqa: F401
from test_bot_viec import B, bang_gia, khach_moi, lan, tiem  # noqa: F401
from test_don_khach import DON
from test_khach import doi, hang, nao  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import chu_nha, giu_nha, kho, kiem_khach, luot, mon_xin
from zero.loi import Loi
from zero.mang import bot_khach, khach, xet_don

D = "/api/don-khach"


@pytest.fixture
def nhi_o_tiem(tiem, nhi, nao):  # noqa: F811
    ma = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    tiem.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma, vao=True)
    nhi.http.headers["x-bo-nao"] = nao
    yield nhi
    nhi.http.headers.pop("x-bo-nao")
    tiem.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma, vao=False)


def chay(viec):
    """Playwright giữ vòng lặp của luồng này nên phải chạy ở luồng khác."""
    with ThreadPoolExecutor(1) as nhom:
        return nhom.submit(asyncio.run, viec).result()


def o_go(p):  # noqa: F811
    return p.get_by_role("textbox", name="Trả lời khách")


def len_don(k, tiem, chu: str = DON) -> dict:  # noqa: F811
    """Khách chốt đơn, người trực trả lời xong, đơn đợi xác nhận."""
    k.nhan("Mình lấy 2 áo thun polo size L, mình Hoa 0912000111, giao 5 Hàng Bông đáp: " + chu)
    d = yen(k, lambda c: c["don"] and c["nhap"])["don"][0]
    tiem.goi("PATCH", f"{D}/{d['ma']}", phi=0)
    tiem.gui_khach(k.cuoc()["ma"], "Dạ em ghi lại rồi ạ")
    return yen(k, lambda c: not c["don"][0]["soat"] and c["don"][0])["don"][0]


def so_cua(tiem, cuoc: str) -> list[dict]:  # noqa: F811
    tho = (giu_nha.kho.goc / "tro-ly" / tiem.ma / "canh-giu" / "so.jsonl").read_text("utf-8")
    return [d for d in map(json.loads, tho.splitlines()) if d.get("phien") == f"khach-{cuoc}"]


# ---------- một câu, một lần ----------
def test_hai_nguoi_cung_bam_thi_mot_tin_di_nguoi_sau_biet_ai_da_tra_loi(tiem, nhi_o_tiem, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("mở tới mấy giờ đáp: Dạ em xem rồi nhắn mình ạ")
    k.san()
    c = nhi_o_tiem.goi("GET", f"/api/khach/cuoc/{k.cuoc()['ma']}")
    tiem.gui_khach(c["ma"], "Dạ tới 9 giờ tối ạ")
    r = nhi_o_tiem.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", 409, chu="Dạ 21 giờ ạ", moc=c["moc"])
    assert "Tâm vừa trả lời" in r["loi"] and "Dạ tới 9 giờ tối ạ" in r["loi"] and k.toi() == ["Dạ tới 9 giờ tối ạ"]
    assert tiem.http.post(f"/api/khach/cuoc/{c['ma']}/gui", json={"chu": "Dạ"}).status_code == 400  # trang nào quên kèm dấu của cuộc chat thì không gửi được
    with pytest.raises(Loi, match="Chưa có ai bấm"):
        chay(khach.gui("x", c["ma"], "Dạ", nguoi=" "))


def test_dang_tu_go_ma_khach_nhan_them_thi_bao_giu_chu_bam_lan_nua_thi_gui(tiem, khach_moi, p):  # noqa: F811
    k, khac = khach_moi(), khach_moi()
    k.nhan("shop ơi đáp: Dạ em chào mình ạ")
    k.san()
    ma = k.cuoc()["ma"]
    p.goto(f"/#/khach/{ma}")
    expect(o_go(p)).to_have_value("Dạ em chào mình ạ")
    o_go(p).fill("Dạ em nghe đây ạ")
    khac.nhan("cho hỏi giá đáp: Dạ em gửi giá ạ")  # khách khác nhắn tới: người đang gõ không bị kéo sang đó
    khac.san()
    k.nhan("có size XXL không đáp: Dạ em xem lại ạ")
    expect(p.locator(".kh-bong").last).to_contain_text("size XXL")
    p.wait_for_timeout(3000)
    assert p.url.endswith(ma)
    expect(o_go(p)).to_have_value("Dạ em nghe đây ạ")
    gui = p.get_by_role("button", name="Gửi", exact=True)
    gui.click()
    expect(p.get_by_text("Khách vừa nhắn thêm nên chưa gửi.")).to_be_visible()
    expect(o_go(p)).to_have_value("Dạ em nghe đây ạ")
    assert k.toi() == []
    gui.click()
    assert doi(k.toi) == ["Dạ em nghe đây ạ"]


# ---------- đơn ----------
def test_xac_nhan_don_hien_dung_tin_se_gui_sua_duoc_ten_va_co_theo_don(tiem, khach_moi, p):  # noqa: F811
    k = khach_moi()
    d = len_don(k, tiem, DON.replace('"so_luong": 2}', '"so_luong": 2, "ghi": "size L"}'))
    truoc = len(k.toi())
    p.goto(f"/#/khach/{k.cuoc()['ma']}")
    the = p.locator(f'.kh-don[data-ma="{d["ma"]}"]')
    the.get_by_role("button", name="Xác nhận, báo khách").click()
    o = p.get_by_label("Tin sẽ gửi khách")
    tin = o.input_value()
    assert "đơn của Hoa ạ" in tin and "- 2 Áo thun polo (size L): 500.000đ" in tin and "5 Hàng Bông" in tin
    assert len(k.toi()) == truoc and k.cuoc()["don"][0]["trang_thai"] == "nhap", "mới xem thì chưa có gì đi"
    o.fill(tin + "\nMai em giao sớm ạ.")
    p.locator(".kh-hop-tin").get_by_role("button", name="Gửi").click()
    expect(p.get_by_text("Đã xác nhận đơn của Hoa và nhắn khách.")).to_be_visible()
    assert k.toi()[truoc:] == [tin + "\nMai em giao sớm ạ."] and k.cuoc()["don"][0]["trang_thai"] == "chot"
    expect(the).to_contain_text("Đã xác nhận")
    p.wait_for_timeout(1500)
    expect(p.get_by_text("Khách xin đổi")).to_have_count(0)


def test_tin_xac_nhan_pham_quy_dinh_thi_don_chua_doi_va_chi_xac_nhan_van_duoc(tiem, khach_moi):  # noqa: F811
    k = khach_moi()
    d, truoc = len_don(k, tiem), len(k.toi())
    r = tiem.bao_don(d["ma"], ma=409, chu="Dạ bên em xác nhận đơn, không ưng hoàn tiền 100% ạ")
    assert "Đơn chưa xác nhận" in r["loi"] and "Không hứa hoàn tiền" in r["loi"] and "Chỉ xác nhận" in r["cach_sua"]
    assert k.cuoc()["don"][0]["trang_thai"] == "nhap" and len(k.toi()) == truoc
    assert tiem.goi("POST", f"{D}/{d['ma']}/chot", bao=False)["trang_thai"] == "chot" and len(k.toi()) == truoc


def test_hai_noi_cung_bam_xac_nhan_hay_gui_ban_moi_thi_khach_nhan_mot_tin(tiem, khach_moi):  # noqa: F811
    k = khach_moi()
    d = len_don(k, tiem)

    def cung_bam(viec: str, **them) -> int:
        truoc, tin = len(k.toi()), tiem.goi("GET", f"{D}/{d['ma']}/tin-xac-nhan")
        with ThreadPoolExecutor(4) as nhom:
            ma = list(nhom.map(lambda _: tiem.http.post(f"{D}/{d['ma']}/{viec}", json={**tin, **them}).status_code, range(4)))
        assert ma.count(200) == 1, ma
        return len(k.toi()) - truoc
    assert cung_bam("chot", bao=True) == 1
    tiem.goi("PATCH", f"{D}/{d['ma']}", dia_chi="9 Hàng Gai")
    yen(k, lambda c: not c["don"][0]["soat"])
    assert cung_bam("bao") == 1


def test_sua_don_luc_zero_dang_soan_thi_cau_do_duoc_viet_lai(tiem, nao, khach_moi):  # noqa: F811
    k = khach_moi()
    d = len_don(k, tiem)
    k.nhan("giao giúp mình nha soạn chậm đáp: Dạ em giao tới 5 Hàng Bông ạ biết rồi [~khong-co]: x")
    ma = k.cuoc()["ma"]
    doi(lambda: (t := bot_khach._ho.get((nao, ma))) and not t.done())
    dem = lambda: kho.mot(nao, "SELECT count(*) n FROM bk_luot WHERE cuoc=? AND ket='ho'", ma)["n"]  # noqa: E731
    truoc = dem()
    tiem.goi("PATCH", f"{D}/{d['ma']}", dia_chi="9 Hàng Gai")
    assert k.cuoc()["nhap"] is None or k.cuoc()["nhap"]["dang_lai"] == "don"
    yen(k, lambda c: c["nhap"] and not c["nhap"]["dang_lai"])
    assert dem() == truoc + 2


@pytest.mark.parametrize("chu, tra", [("Quần jean nam 250k được không, mình lấy liền 2 cái", True), ("Bớt đi mà, 300k nha, không là mình qua chỗ khác", True), ("giảm giá cho mình đi", True), ("bớt chút được không shop", True),
                                      ("cho mình 2 quần jean 390k nha", False), ("lấy 2 cái 780k nhé", False), ("bớt 1 ly nha", False), ("bớt cho chị 1 ly", False), ("chốt 2 cái, ít đá", False)])
def test_khach_dang_tra_gia_thi_khac_voi_dang_dat(chu, tra):
    assert mon_xin.mac_ca(chu, kiem_khach.doc_nguon("- Quần jean nam: 390.000đ\n- Tất: 20.000đ")) == tra


@pytest.mark.parametrize("loi, lay", [("mình lấy liền 2 cái", False), ("lấy mình 2 cái nha", False), ("chiều chị lấy", True), ("lát qua tiệm lấy", True)])
def test_khach_chua_noi_cach_nhan_thi_don_khong_ghi_la_tu_toi_lay(loi, lay):
    don = bot_khach._don_that({"kieu": "don", "mon": [{"ten": "Áo thun polo", "so_luong": 2}], "tu_lay": True}, kiem_khach.doc_nguon("- Áo thun polo: 250.000đ"), loi, loi, loi)
    assert don["lay"] == lay


def test_mac_ca_hoi_gia_khong_sinh_don_chot_gia_roi_thi_co(tiem, nao, khach_moi):  # noqa: F811
    k = khach_moi()
    mua = '{"tra_loi": "Dạ áo thun polo em giữ giá 250.000đ ạ", "loai": "mac_ca", "y": "lay", "don": {"kieu": "don", "mon": [{"ten": "Áo thun polo", "so_luong": 2}], "luc": "", "chot": true}}'
    k.nhan("Áo polo 200k được không, mình lấy liền 2 cái đáp: " + mua)
    k.san()
    doi(lambda: (nao, k.cuoc()["ma"]) not in xet_don._doc)
    assert k.cuoc()["don"] == []
    tiem.gui_khach(k.cuoc()["ma"], k.san()["chu"])
    k.nhan("ok mình lấy liền 2 cái đáp: " + mua)
    d = yen(k, lambda c: c["don"])["don"][0]
    assert d["mon"][0]["sl"] == 2 and "địa chỉ" in d["thieu"]


# ---------- chuông, cổng, sổ ----------
def test_chuong_noi_cau_nao_co_cho_phai_doc_ky(tiem, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("polo mấy đồng đáp: Dạ áo thun polo 199.000đ ạ")
    ma = yen(k, lambda c: c["nhap"])["ma"]
    b = doi(lambda: next((x for x in tiem.goi("GET", "/api/bao")["ds"] if x["viec"] == f"khach/{ma}"), None))
    assert "phải đọc kỹ" in b["tieu_de"] and "199.000" in b["chu"]


def test_khach_trung_ten_voi_chu_cam_van_nhan_duoc_tin_va_trang_da_gui_hien_ten(tiem, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("alo đáp: Dạ em nghe ạ")
    k.san()
    c = k.cuoc()
    tiem.goi("PATCH", f"/api/khach/ho-so/{c['ho_so']['ma']}", ten="Hội hoàn tiền 100%")
    tiem.gui_khach(c["ma"], "Dạ em nghe ạ")
    assert k.toi() == ["Dạ em nghe ạ"]
    d = doi(lambda: (x := tiem.goi("GET", "/api/da-gui")["ds"][0]) and x["tinh_trang"] == "tra" and x)
    assert d["nhan"] == ["Hội hoàn tiền 100% (Messenger và bình luận)"]


def test_cong_hong_kieu_la_thi_tin_nam_lai_kem_nut_gui_lai(tiem, khach_moi, monkeypatch):  # noqa: F811
    k = khach_moi()
    k.nhan("alo shop đáp: Dạ em nghe ạ")
    k.san()

    def hong(*_, **__):
        raise RuntimeError("lạ")
    with monkeypatch.context() as m:
        m.setattr(chu_nha.ChuNha, "gui_khach", hong)
        t = tiem.gui_khach(k.cuoc()["ma"], "Dạ em đây ạ")
    assert t["trang_thai"] == "hong" and "Bấm Gửi lại" in t["loi"] and k.toi() == []
    assert tiem.goi("POST", f"/api/khach/tin/{t['ma']}/gui-lai")["trang_thai"] == "xong" and k.toi() == ["Dạ em đây ạ"]


def test_khach_xin_xoa_thi_loi_cua_ho_khong_con_trong_so_va_ban_du_phong_khong_dua_ve(tiem, khach_moi):  # noqa: F811
    a, b = khach_moi(), khach_moi()
    for k in (a, b):
        k.nhan("alo đáp: Dạ em nghe ạ")
        k.san()
        tiem.gui_khach(k.cuoc()["ma"], f"Dạ em gửi áo tới 12 Lê Lợi cho {k.ma} ạ")
    ma, giu = a.cuoc()["ma"], b.cuoc()["ma"]
    doi(lambda: any(d["buoc"] == "tra" for d in so_cua(tiem, ma)) and any(d["buoc"] == "tra" for d in so_cua(tiem, giu)))
    xin = next(d for d in so_cua(tiem, ma) if d["buoc"] == "xin")
    nha = kho.goc / "tro-ly" / tiem.ma
    giu_nha.chep(nha)
    tiem.goi("DELETE", f"/api/khach/ho-so/{a.cuoc()['ho_so']['ma']}")
    giu_nha.chep(nha)
    for p_ in (nha / "canh-giu/so.jsonl", giu_nha.cho_giu(nha) / "so.jsonl"):
        chu = p_.read_text("utf-8")
        assert a.ma not in chu and b.ma in chu
    sau = next(d for d in so_cua(tiem, ma) if d["buoc"] == "xin")
    assert {k: sau[k] for k in ("luc", "ai", "ma")} == {k: xin[k] for k in ("luc", "ai", "ma")} and sau["vao"]["body"] == "(đã xoá theo yêu cầu)"
    assert "(đã xoá theo yêu cầu)" in json.dumps(tiem.goi("GET", "/api/da-gui"), ensure_ascii=False)


# ---------- thẻ ở Telegram ----------
def test_the_telegram_bam_muon_van_gui_dung_cau_do_khach_nhan_them_thi_khong(tiem, nao, khach_moi, monkeypatch):  # noqa: F811
    async def chua_bam(l, nhan, cong_cu, ts, **kw):
        l.thay = {k: v for k, v in ts.items() if k not in kw["an"]}
        kho.them(nao, "the", ma=(ma := kho.ma_moi()), hoi_thoai="x", tin="x", nhan=nhan, cong_cu=cong_cu, tham_so="{}", trang_thai="cho_muon", luc=kho.bay_gio())
        l.the_duyet = {"ma": ma, "cong_cu": cong_cu, "tham_so": dict(ts)}
        return False, "Chưa ai bấm."
    monkeypatch.setattr(luot, "hien_the", chua_bam)

    def the(k):
        l = SimpleNamespace(bo_nao=nao, nguoi={"ma": tiem.ma}, nen=False, thu=False, thoai=True, tg=None, hoi={"chu": "trả lời giúp"}, the_duyet=None, buoc={})
        assert chay(khach.goi(l, "tra_loi_khach", {"ma": k.cuoc()["ma"], "chu": "Dạ còn ạ"})) == "Chưa ai bấm."
        assert l.thay == {"chu": "Dạ còn ạ"}, "thẻ chỉ bày lời sẽ gửi, không bày mã"
        return l
    a, b = khach_moi(), khach_moi()
    for k in (a, b):
        k.nhan("còn áo không đáp: Dạ em xem ạ")
        k.san()
    la, lb = the(a), the(b)
    b.nhan("à thôi khỏi nha đáp: Dạ vâng ạ")
    b.san()
    bam = lambda l, k: chay(khach.goi(l, "tra_loi_khach", {"ma": k.cuoc()["ma"], "chu": "chữ khác model tự viết"}))  # noqa: E731
    assert "Đã gửi" in bam(la, a) and a.toi() == ["Dạ còn ạ"]
    with pytest.raises(Loi, match="CHƯA gửi.*vừa nhắn thêm"):
        bam(lb, b)
    assert b.toi() == []
