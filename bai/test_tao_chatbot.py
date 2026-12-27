"""Tạo chatbot một mạch: nối, viết vài điều về tiệm, thử, bật. Bỏ dở thì quay lại đúng bước; bot mới luôn soạn chờ duyệt; câu bot chưa biết gom một chỗ, dạy một lần dùng mãi."""
import re
import shutil
from datetime import datetime

import pytest
from playwright.sync_api import expect
from test_khach import cuoc, gui, hang, nao, noi  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import ghi_chu, kho, kiem_khach
from zero.kenh import Den
from zero.mang import bot_khach, cong_su, khach

T, B = "/api/tao-chatbot", "/api/bot-khach"
TIEM = {"shop": "Tiệm May Lan", "ban": "Áo linen 390.000đ\nVáy lụa 650.000đ", "gio": "8 giờ tới 21 giờ mỗi ngày", "dia_chi": "12 Lê Lợi", "giao": "Nội thành 25.000đ"}


@pytest.fixture(autouse=True)
def don(tam):
    yield
    tam.goi("DELETE", T)
    for x in tam.goi("GET", B)["ds"]:
        tam.goi("DELETE", f"{B}/{x['ma']}")
    for k in tam.goi("GET", "/api/khach/kenh")["ds"]:
        tam.goi("DELETE", f"/api/khach/kenh/{k['ma']}")


@pytest.fixture
def kenh_zbot(tam, hang):  # noqa: F811
    return noi(tam, "zalo_bot", token="12:dung")


def test_di_het_mach_thi_bot_truc_va_soan_cho_duyet_bo_do_thi_ve_dung_buoc(tam, hang, nao):  # noqa: F811
    buoc = lambda: tam.goi("GET", T)["buoc"]  # noqa: E731
    assert buoc() == 1 and not tam.goi("GET", T)["dang_do"]
    tam.goi("PUT", T, loai="zalo_bot")
    assert buoc() == 2
    assert "chưa có gì để nói" in tam.goi("POST", T + "/bot", 400, shop="Tiệm May Lan")["loi"]
    r = tam.goi("POST", T + "/bot", **TIEM)
    assert r["buoc"] == 3 and r["dien"]["gio"] == TIEM["gio"]
    x = tam.goi("GET", B)["ds"][0]
    assert x["che_do"] == "tat" and x["mon"] == 2 and x["kenh"] == []
    assert tam.goi("GET", f"{B}/{x['ma']}/cau-thu") == ["Áo linen giá bao nhiêu shop?", "Shop mở cửa mấy giờ?", "Giao hàng phí bao nhiêu?", "Shop có bán lốp xe tải không?", "Cho mình gặp nhân viên"]
    tep = kho.thu_muc_tep(nao) / r["tep"]
    assert "Áo linen 390.000đ" in tep.read_text("utf-8") and tep.parent.name == "Tài liệu"
    r2 = tam.goi("POST", T + "/bot", **(TIEM | {"ban": "Áo linen 420.000đ"}))  # quay lại sửa: vẫn đúng bot và tệp đó
    assert r2["bot"] == r["bot"] and r2["tep"] == r["tep"] and "390.000" not in tep.read_text("utf-8") and len(tam.goi("GET", B)["ds"]) == 1
    tam.goi("PUT", T, thu=True)
    assert buoc() == 4  # bot đã lập và thử được, chỉ còn nối
    assert "Chưa nối kênh" in tam.goi("POST", T + "/xong", 409, kieu="soan")["loi"]
    k = noi(tam, "zalo_bot", token="12:dung")
    assert tam.goi("PUT", T, kenh=k["ma"])["buoc"] == 5
    assert tam.goi("POST", T + "/xong", kieu="soan") == {"bot": r["bot"], "kenh": k["ma"]}
    x = tam.goi("GET", B)["ds"][0]
    assert x["che_do"] == "soan" and [y["ma"] for y in x["kenh"]] == [k["ma"]] and buoc() == 1


def test_bot_co_san_thi_chi_gan_them_kenh_khong_bi_ghi_de(tam, hang, kenh_zbot, nao):  # noqa: F811
    cg = cong_su.them(nao, "Tư vấn Tiệm May Lan", "", "Mềm mỏng.")
    x = tam.goi("POST", B, ten="Bé Lan", chuyen_gia=cg, dat={"shop": "Tiệm cũ"})
    tam.goi("PUT", T, kenh=kenh_zbot["ma"])
    r = tam.goi("PUT", T, bot=x["ma"], thu=True)
    assert r["buoc"] == 5 and r["co_san"] and [k["ma"] for k in tam.goi("GET", B)["ds"][0]["kenh"]] == [kenh_zbot["ma"]]
    moi = tam.goi("POST", T + "/bot", **TIEM)  # đổi ý, viết bot mới: bot cũ và chuyên gia trùng tên không bị đụng
    ds_ = {y["ma"]: y for y in tam.goi("GET", B)["ds"]}
    assert moi["bot"] != x["ma"] and ds_[x["ma"]]["ten"] == "Bé Lan" and ds_[x["ma"]]["dat"]["shop"] == "Tiệm cũ" and ds_[moi["bot"]]["chuyen_gia"]["ma"] != cg


def test_chon_tu_tra_loi_o_buoc_cuoi_thi_van_phai_qua_bo_de(tam, hang, kenh_zbot):  # noqa: F811
    tam.goi("PUT", T, 404, loai="khong-co")
    tam.goi("PUT", T, kenh=kenh_zbot["ma"])
    ma = tam.goi("POST", T + "/bot", **TIEM)["bot"]
    gio = {"thu": [0, 1, 2, 3, 4], "tu": "08:00", "den": "21:00"}
    tam.goi("POST", T + "/xong", 400, kieu="ngoai_gio", gio={"thu": [], "tu": "08:00", "den": "21:00"})
    tam.goi("POST", T + "/xong", kieu="ngoai_gio", gio=gio)
    x = tam.goi("GET", B)["ds"][0]
    assert x["che_do"] == "soan" and x["dat"]["ngoai_gio"] == gio
    assert "bộ đề" in str(tam.goi("GET", B)["ds"][0]["chua_tu"]).lower()
    assert tam.http.patch(f"{B}/{ma}", json={"che_do": "tu"}).status_code >= 400 and tam.goi("GET", B)["ds"][0]["che_do"] == "soan"


@pytest.mark.parametrize(("luc", "che"), [(datetime(2026, 12, 28, 10), "soan"), (datetime(2026, 12, 28, 23), "tu"), (datetime(2026, 12, 27, 10), "tu")])  # thứ Hai trong giờ, thứ Hai khuya, Chủ nhật
def test_tu_tra_loi_ngoai_gio_thi_trong_gio_chi_soan(tam, hang, kenh_zbot, nao, monkeypatch, luc, che):  # noqa: F811
    tam.goi("PUT", T, kenh=kenh_zbot["ma"])
    ma = tam.goi("POST", T + "/bot", **TIEM)["bot"]
    tam.goi("PATCH", f"{B}/{ma}", dat={"ngoai_gio": {"thu": [0, 1, 2, 3, 4], "tu": "08:00", "den": "21:00"}})
    kho.sua(nao, "bk_bot", ma, che_do="tu")

    class Gio(datetime):
        @classmethod
        def now(cls, tz=None):
            return luc
    monkeypatch.setattr(bot_khach, "datetime", Gio)
    assert bot_khach.che_do_cua(nao)({"bot": ma, "che_do": "", "kieu": "rieng", "nhan": "[]", "nguoi_luc": ""}) == che


def test_dien_ho_chi_lay_dieu_noi_duoc_voi_khach_va_khong_bat_trang_nao(tam, hang, nao):  # noqa: F811
    wiki = {"Giờ mở cửa": "- Mở 6 giờ 30 tới 22 giờ, Chủ nhật đóng lúc 21 giờ", "Bảng giá đồ uống": "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Cà phê sữa đá | 29.000đ | 35.000đ |", "Hạt Robusta Buôn Hồ": "- Sàng 18, 86.000 đ một ký\n- Đặt tối thiểu 20 ký, anh Lộc giao thứ Năm",
            "Bảng giá nhập": "- Sữa tươi 31.500 đ một lít", "Phụ cấp 2027": "- Ca tối thêm 25.000 đ một ca", "Cold brew cam": "- 60 g cà phê với 600 ml nước, ủ 16 giờ", "Giao hàng": "- Miễn phí trong 2 km với đơn từ 150.000 đ\n- Trả anh Bảy xe ôm 12.500 đ một cuốc", "Địa chỉ": "- Số 48 đường Nguyễn Văn Trỗi"}
    wiki |= {"Phí giao": "- Đơn từ 150.000 đ thì miễn phí trong 2 km", "Khách than phiền": "- Nghe hết, xin lỗi đúng điều khách nêu, đổi món hoặc hoàn tiền", "Bảng dán": "1\tMón\tCỡ vừa\tCỡ lớn\n4\tMuối Mây\t39000\t45000"}
    goc = kho.thu_muc_tep(nao) / ghi_chu.WIKI / "Điền hộ"
    goc.mkdir(parents=True, exist_ok=True)
    for ten, chu in wiki.items():
        (goc / f"{ten}.md").write_text(f"# {ten}\n{chu}\n", "utf-8")
    try:
        r = tam.goi("GET", T + "/dien-ho")
        assert r["o"]["ban"] == {"chu": "Cà phê sữa đá: cỡ vừa 29.000đ, cỡ lớn 35.000đ", "tu": ["Bảng giá đồ uống"]}
        assert "6 giờ 30" in r["o"]["gio"]["chu"] and r["o"]["gio"]["tu"] == ["Giờ mở cửa"] and "48 đường Nguyễn Văn Trỗi" in r["o"]["dia_chi"]["chu"]
        assert not [x for x in ("86.000", "31.500", "25.000", "600 ml", "12.500", "Lộc", "anh Bảy") if x in str(r["o"])]
        assert not [x for x in ("\t", "39000", "xin lỗi", "khách nêu") if x in "".join(o["chu"] for o in r["o"].values())]  # dòng bảng dán, câu dặn người làm
        assert r["o"]["giao"]["chu"].count("150.000") == 1  # một ý ghi ở hai trang
        assert kho.doc(nao, "SELECT * FROM bk_trang WHERE duong LIKE '%Điền hộ%'") == []
    finally:
        shutil.rmtree(goc)
        ghi_chu.dong_bo(nao)


def _dien_ho(tam, nao, wiki: dict) -> dict:  # noqa: F811
    goc = kho.thu_muc_tep(nao) / ghi_chu.WIKI / "Điền hộ"
    goc.mkdir(parents=True, exist_ok=True)
    for ten, chu in wiki.items():
        (goc / f"{ten}.md").write_text(f"# {ten}\n{chu}\n", "utf-8")
    ghi_chu.dong_bo(nao, True)
    try:
        return tam.goi("GET", T + "/dien-ho")
    finally:
        shutil.rmtree(goc)
        ghi_chu.dong_bo(nao)


def test_dien_ho_bo_tung_dong_chu_khong_bo_ca_trang_va_noi_da_bo_gi(tam, hang, nao):  # noqa: F811
    r = _dien_ho(tam, nao, {"Giao hàng": "- Miễn phí trong 2 km với đơn từ 150.000 đ[^1]\n- Ngoài 6 km không giao\n- Từ 02/01/2099 phí giao xa là 25.000 đ\n\n[^1]: Nguồn/giao.md",
                            "Giờ mở cửa": "- Mở 6 giờ 30 tới 22 giờ [^3]\n- Mật khẩu két ở quầy: 2468\n- Nghỉ Tết từ mùng 1",
                            "Bảng giá bán": "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Muối Mây | 39.000đ | 45.000đ |\n\nXem thêm [[Tính giá vốn]].\n\nMỗi ly từ 30.000 đ được một dấu"})
    giao, gio = r["o"]["giao"]["chu"], r["o"]["gio"]["chu"]
    assert "Ngoài 6 km không giao" in giao and "150.000" in giao and "25.000" not in giao
    assert "6 giờ 30" in gio and "Nghỉ Tết" in gio and "2468" not in str(r)
    assert r["o"]["ban"]["chu"] == "Muối Mây: cỡ vừa 39.000đ, cỡ lớn 45.000đ" and "[^" not in str(r["o"])
    assert [(k, [(x["ten"], x["so"], x["ca"]) for x in r["bo"][k]]) for k in ("giao", "gio", "ban")] == [("giao", [("Giao hàng", 1, False)]), ("gio", [("Giờ mở cửa", 1, False)]), ("ban", [("Bảng giá bán", 1, False)])]
    assert r["bo"]["giao"][0]["vi_sao"] == "giá chưa tới ngày áp dụng" and r["bo"]["giao"][0]["duong"].endswith("Giao hàng.md")


@pytest.mark.parametrize("ten, chu, cam", [
    ("Bảng giá bán", "- Muối Mây 43.000đ\n- Cà phê sữa đá 33.000đ\n- Bánh 20.000đ\nÁp dụng từ 05/01/2099", ["43.000", "33.000"]),  # ngày nằm riêng một dòng: cả đoạn là giá sắp tới
    ("Bảng giá bán", "## Giá đang bán\n- Muối Mây 39.000đ\n- Bạc xỉu 32.000đ\n## Giá từ 05/01/2099\n- Muối Mây 43.000đ\n- Bạc xỉu 35.000đ", ["43.000", "35.000"]),
    ("Bảng giá bán", "| Món | Giá vốn |\n|---|---|\n| Muối Mây | 14.000đ |\n| Bạc xỉu | 11.000đ |\n\n| Món | Giá |\n|---|---|\n| Trà đào | 45.000đ |\n| Sữa hạt | 30.000đ |\n| Trà vải | 41.000đ |\n| Trà sen | 42.000đ |", ["14.000", "11.000"]),
    ("Giờ mở cửa", "- Mở 7 giờ tới 22 giờ\n- Nghỉ mùng 1 Tết\nDự định cho mùa hè:\n- Mở cửa tới 24 giờ", ["24 giờ"]),
    ("Khuyến mãi", "- Mua 2 tặng 1 từ 14 giờ\n- Sinh nhật giảm 20%\n- Chưa nói với khách", ["Mua 2", "20%"]),
    ("Giao hàng", "- Trả anh Bảy 12.500 đ một cuốc\n- Lấy của xưởng 9.000 đ một kg\n- Miễn phí trong 2 km", ["Miễn phí"])])  # quá nửa là chuyện trong nhà: cả trang
def test_bo_tung_dong_ma_dong_con_lai_khong_lot_chuyen_chua_noi_duoc(ten, chu, cam):
    giu, bo = kiem_khach.loc_dong(ten, chu)
    assert bo and not [c for c in cam if c in "\n".join(giu)]


def test_quy_dinh_co_tien_khong_phai_la_mon():
    n = kiem_khach.doc_nguon("- Mỗi ly từ 30.000 đ được một dấu\n- Cứ 10.000 đ được 1 điểm\n- Muối Mây 39.000đ\n- Thêm trân châu 5.000đ")
    assert [m.ten for m in n.mon if m.hang] == ["Muối Mây", "Thêm trân châu"]


def test_nhan_vien_khong_tao_duoc_bot_khong_day_duoc(tam, nhi, hang):  # noqa: F811
    nhi_bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    nao_tam = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert nhi_bo != nao_tam
    for cach, d, than in (("GET", T, {}), ("PUT", T, {"loai": "telegram"}), ("POST", T + "/bot", TIEM)):
        assert nhi.http.request(cach, d, json=than if cach != "GET" else None, headers={"X-Bo-Nao": nao_tam}).status_code == 403


# ---------- câu bot chưa biết ----------
def _kq(goi: str = "", **them) -> dict:
    return {"goi": goi, "nhom": "", "sot": [], "thieu_y": [], "model": "", "ms": 1, "tien": 0, **them}


def khach_hoi(tam, nao, ai: str, chu: str) -> dict:  # noqa: F811
    """Một khách nhắn vào Zalo Bot, vào thẳng sổ: bài này không nói về đường nhận tin."""
    khach.nhan(nao, kho.mot(nao, "SELECT * FROM kh_kenh WHERE loai='zalo_bot' AND xoa=0"), Den(ai, kho.ma_moi(), chu, "Ted"))
    return cuoc(tam, chu)


@pytest.fixture
def bot_lan(tam, kenh_zbot):
    tam.goi("PUT", T, kenh=kenh_zbot["ma"])
    return tam.goi("POST", T + "/bot", **TIEM)["bot"]


def test_cau_bot_chua_biet_gom_theo_dieu_day_mot_lan_thi_bot_biet(tam, nhi, hang, bot_lan, nao):  # noqa: F811
    for i, hoi in enumerate(("À mà có xuất hoá đơn được không em?", "xuất hoá đơn được không shop")):
        c = khach_hoi(tam, nao, f"bi{i}", hoi)
        bot_khach._ghi_luot(nao, bot_khach.lay(nao, bot_lan), c["ma"], "goi", "", _kq(f"Bot chưa rõ: {hoi}"))
        bot_khach._ghi_luot(nao, bot_khach.lay(nao, bot_lan), c["ma"], "goi", "", _kq(f"Bot chưa rõ: {hoi}"))  # hỏi lại trong cùng cuộc thì vẫn là một khách
    bot_khach._ghi_luot(nao, bot_khach.lay(nao, bot_lan), c["ma"], "goi", "", _kq("Khách phàn nàn", nhom="khieu_nai"))
    b = tam.goi("GET", B + "/bi")
    assert [(x["y"], x["lan"]) for x in b] == [("xuất hoá đơn", 2)] and b[0]["cuoc"] == c["ma"]
    nho = lambda: "\n".join(d["chu"] for d in bot_khach.nguon_them(nao, "", "xuất hoá đơn được không", tra=False, bot=bot_khach.lay(nao, bot_lan)))  # noqa: E731
    assert "mã số thuế" not in nho()
    assert tam.goi("POST", f"{B}/bi/{b[0]['ma']}", dap="Dạ có, khách gửi mã số thuế qua tin nhắn ạ") == {"toi_bot": True}
    assert "mã số thuế" in nho() and tam.goi("GET", B + "/bi") == []
    tam.goi("POST", f"{B}/bi/{b[0]['ma']}", 409, dap="lần nữa")


def test_day_chuyen_trong_nha_thi_bot_van_khong_noi_bo_qua_lay_lai_duoc(tam, hang, bot_lan, nao):  # noqa: F811
    c = khach_hoi(tam, nao, "bi9", "Sỉ thì shop lấy giá sao")
    bot_khach._ghi_luot(nao, bot_khach.lay(nao, bot_lan), c["ma"], "ho", "", _kq("thiếu", thieu_y=[{"y": "giá sỉ", "hoi": "Sỉ thì shop lấy giá sao"}]))
    ma = tam.goi("GET", B + "/bi")[0]["ma"]
    tam.goi("DELETE", f"{B}/bi/{ma}")
    assert tam.goi("GET", B + "/bi") == []
    tam.goi("POST", f"{B}/bi/{ma}/lay-lai")
    assert tam.goi("POST", f"{B}/bi/{ma}", dap="Giá vốn 86.000đ, nhà cung cấp là anh Lộc") == {"toi_bot": False}
    assert "86.000" not in "\n".join(d["chu"] for d in bot_khach.nguon_them(nao, "", "giá sỉ", tra=False, bot=bot_khach.lay(nao, bot_lan)))


def test_sua_cau_ngay_luc_thu_thi_bot_biet_chuyen_trong_nha_thi_khong(tam, nhi, hang, bot_lan, nao):  # noqa: F811
    assert tam.goi("POST", f"{B}/{bot_lan}/day", hoi="Shop có gói quà không?", dap="Dạ có, gói quà 15.000đ một hộp ạ") == {"toi_bot": True}
    assert tam.goi("POST", f"{B}/{bot_lan}/day", hoi="Lương nhân viên bao nhiêu?", dap="Lương nhân viên 7 triệu") == {"toi_bot": False}
    tam.goi("POST", f"{B}/{bot_lan}/day", 400, hoi="Còn hàng không", dap=" ")
    b = bot_khach.lay(nao, bot_lan)
    assert bot_khach._lay_o_dau(nao, b, "Áo linen giá bao nhiêu?", "Dạ áo linen 390.000đ ạ")[0].startswith("Thông tin Tiệm May Lan")
    assert bot_khach._lay_o_dau(nao, b, "Có gói quà không", "Dạ có gói quà, 15.000đ một hộp ạ") == ["điều đã dặn Zero"]
    assert bot_khach._lay_o_dau(nao, b, "alo", "Dạ em chào anh chị ạ") == []


def test_nguoi_vua_tra_loi_thi_noi_bot_nhan_lai_luc_nao(tam, hang, bot_lan, nao):  # noqa: F811
    tam.goi("PATCH", f"{B}/{bot_lan}", che_do="soan")
    c = khach_hoi(tam, nao, "bi30", "Áo linen còn không ạ")
    gui(tam, c, "Dạ còn ạ")
    c = tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")
    assert re.fullmatch(r"\d+:\d\d (hôm nay|ngày \d+/\d+)", c["nhan_lai"])
    tam.goi("PATCH", f"{B}/{bot_lan}", dat={"nhuong": 0})
    assert tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")["nhan_lai"] == ""


def test_khach_xin_xoa_thi_loi_cua_ho_khong_con_trong_cau_bot_chua_biet(tam, hang, bot_lan, nao):  # noqa: F811
    c = khach_hoi(tam, nao, "bi10", "Nhà chị Hạnh số 8 có giao không")
    bot_khach._ghi_luot(nao, bot_khach.lay(nao, bot_lan), c["ma"], "ho", "", _kq("thiếu", thieu_y=[{"y": "khu vực giao hàng", "hoi": "Nhà chị Hạnh số 8 có giao không"}]))
    tam.goi("DELETE", f"/api/khach/ho-so/{c['ho_so']['ma']}")
    x = tam.goi("GET", B + "/bi")
    assert x[0]["y"] == "khu vực giao hàng" and x[0]["hoi"] == "" and x[0]["cuoc"] is None


# ---------- trên trang ----------
def test_tao_chatbot_tren_trang_tu_kenh_trong_toi_luc_bot_truc(p, tam, hang):  # noqa: F811
    p.goto("/#/khach/kenh")
    expect(p.locator(".nk-the")).to_have_count(9)
    expect(p.locator(".nk-the img").first).to_be_visible()
    p.get_by_role("link", name="Tạo chatbot").click()
    p.get_by_role("button", name="Zalo Bot").click()
    p.get_by_label("Tên tiệm").fill("Tiệm May Lan")
    p.get_by_label("Bán gì, giá bao nhiêu").fill(TIEM["ban"])
    p.get_by_role("button", name="Lưu và thử").click()
    expect(p.get_by_text("Bot đọc được 2 món có giá.")).to_be_visible()
    p.get_by_role("link", name="Sửa lời bot").click()
    expect(p.get_by_label("Bán gì, giá bao nhiêu")).to_have_value(TIEM["ban"])
    p.get_by_role("link", name="Thử").click()
    giu = []
    p.route("**/thu", lambda r: giu.append(r))
    p.get_by_role("button", name="Giao hàng phí bao nhiêu?").click()
    expect(p.get_by_text("Bot đang soạn")).to_be_visible()
    expect(p.get_by_role("button", name="Shop mở cửa mấy giờ?")).to_be_disabled()  # một câu một lúc, không thì câu trả lời lẫn vào nhau
    giu[0].fulfill(status=200, body="đứt giữa chừng")  # trả mã lỗi thì trình duyệt tự ghi một dòng đỏ, bài nào có dòng đỏ là trượt
    expect(p.get_by_label("Câu của khách")).to_have_value("Giao hàng phí bao nhiêu?")  # hỏng thì câu về lại ô
    expect(p.locator(".bk-thu > li")).to_have_count(0)
    p.get_by_label("Câu của khách").fill("")
    p.unroute("**/thu")
    p.get_by_role("button", name="Shop mở cửa mấy giờ?").click()
    p.get_by_role("button", name="Sửa câu này").click()
    p.get_by_label("Câu trả lời đúng").fill("Dạ tiệm mở cửa 9 giờ tới 20 giờ ạ")
    p.get_by_role("button", name="Dạy", exact=True).click()
    expect(p.get_by_text("Đã dạy. Bot trả lời lại:")).to_be_visible()
    expect(p.locator(".bk-thu .ra")).to_have_count(2)
    p.get_by_role("button", name="Bot nói ổn, tiếp").click()
    expect(p.get_by_role("heading", name="Nối Zalo Bot")).to_be_visible()
    p.goto("/#/khach/bot")  # bỏ dở ở chỗ nối, sang chỗ khác
    expect(p.get_by_text("Bot đã sẵn sàng, còn nối Zalo Bot.")).to_be_visible()
    p.get_by_role("link", name="Làm tiếp").click()
    p.get_by_label("Mã của bot").fill("12:dung")
    p.get_by_role("button", name="Nối", exact=True).click()
    expect(p.get_by_role("radio", name="Nên bắt đầu bằng cách này")).to_be_checked()
    p.get_by_text("Chỉ tự trả lời ngoài giờ").click()
    expect(p.get_by_text("Giờ có người ngồi trả lời")).to_be_visible()
    p.get_by_role("radio", name="Nên bắt đầu bằng cách này").check()
    p.get_by_role("button", name="Cho bot trực").click()
    expect(p.get_by_role("heading", name="Bot Tiệm May Lan đang trực ở Bot May Lan")).to_be_visible()
    p.goto("/#/khach/kenh")
    expect(p.get_by_role("link", name="Bot Tiệm May Lan trực, soạn chờ duyệt")).to_be_visible()


def test_chon_trang_wiki_giua_mach_thi_luu_xong_ve_dung_buoc_thu(p, tam, hang, nao):  # noqa: F811
    f = kho.thu_muc_tep(nao) / ghi_chu.WIKI / "Giờ mở cửa.md"
    f.parent.mkdir(exist_ok=True)
    f.write_text("- Mở 7 giờ tới 22 giờ\n", "utf-8")
    ghi_chu.dong_bo(nao, True)
    tam.goi("PUT", T, loai="zalo_bot")
    tam.goi("POST", T + "/bot", **TIEM)
    p.goto("/#/khach/tao")
    p.get_by_role("link", name="Cho bot đọc thêm Wiki").click()
    p.get_by_role("checkbox", name="Giờ mở cửa").check()
    p.get_by_role("button", name="Lưu cho bot").click()
    expect(p.get_by_role("button", name="Bot nói ổn, tiếp")).to_be_visible()
    expect(p.get_by_text("Cho bot đọc thêm Wiki (1 trên")).to_be_visible()
    f.unlink()
    kho.ghi(nao, "DELETE FROM bk_trang")
    ghi_chu.dong_bo(nao, True)


def test_kenh_chua_co_bot_giao_mot_cu_bam_va_day_cau_bot_chua_biet_tren_trang(p, tam, hang, bot_lan, nao, kenh_zbot):  # noqa: F811
    tam.goi("DELETE", T)
    tam.goi("PATCH", f"/api/khach/kenh/{kenh_zbot['ma']}", bot="")
    c = khach_hoi(tam, nao, "bi20", "Có gói quà không shop")
    bot_khach._ghi_luot(nao, bot_khach.lay(nao, bot_lan), c["ma"], "ho", "", _kq("thiếu", thieu_y=[{"y": "gói quà", "hoi": "Có gói quà không shop"}]))
    p.goto("/#/khach/kenh")
    p.get_by_role("button", name="Giao cho Bot Tiệm May Lan").click()
    expect(p.get_by_role("link", name="Bot Tiệm May Lan trực, đang tắt")).to_be_visible()
    p.goto("/#/khach/bot")
    expect(p.get_by_role("heading", name="Khách hỏi mà bot chưa biết (1)")).to_be_visible()
    p.get_by_label("Trả lời cho: gói quà").fill("Dạ có, gói quà 15.000đ một hộp ạ")
    p.get_by_role("button", name="Dạy", exact=True).click()
    expect(p.get_by_text("Bot biết rồi")).to_be_visible()
    expect(p.get_by_role("heading", name="Khách hỏi mà bot chưa biết")).to_have_count(0)


def test_messenger_dang_nhap_chon_trang_tren_trang(p, tam, hang, monkeypatch, dia_chi):  # noqa: F811
    from urllib.parse import parse_qs, urlsplit

    from zero import duong
    monkeypatch.setitem(duong.NGOAI, "zero.maylan.vn", ("mien", "https://zero.maylan.vn"))
    p.context.route("https://www.facebook.com/**", lambda r: r.fulfill(status=302, headers={"Location": f"{dia_chi}/s/ve/meta?state={parse_qs(urlsplit(r.request.url).query)['state'][0]}&code=ma-dung"}))
    p.goto("/#/khach/kenh/messenger")
    p.get_by_role("textbox", name="App ID").first.fill("77")
    p.get_by_label("App secret").first.fill("app-mat")
    p.get_by_role("button", name="Lưu và tiếp").click()
    p.get_by_role("button", name="Đăng nhập Facebook").click()
    p.get_by_label("Lan Kids").uncheck()
    p.get_by_role("button", name="Nối", exact=True).click()
    for ten in ("Tiệm May Lan", "May Lan Quận 3"):
        expect(p.locator("article", has=p.get_by_role("heading", name=ten))).to_be_visible()
    the = p.locator("article", has=p.get_by_role("heading", name="Tiệm May Lan"))
    the.get_by_role("button", name="Kiểm tra kết nối").click()
    expect(the.get_by_text("Kết nối ổn.")).to_be_visible()
    expect(the.get_by_text("Vào App Review xin quyền")).to_be_visible()
    assert "app-mat" not in p.content() and "EAA" not in p.locator("article").first.inner_text()


def _dap(p, **theo) -> None:  # noqa: F811
    """Bot trả lời thử theo sẵn: chữ có trong câu khách → phần đè lên câu trả lời thường."""
    def tra(r):
        cau = r.request.post_data_json["tin"][-1]["chu"]
        r.fulfill(json={"chu": "Dạ tiệm mở 8 giờ tới 21 giờ mỗi ngày ạ.", "goi": "", "nhom": "", "chua_biet": False, "dung_vay": False, "lay_o": ["Thông tin Tiệm May Lan"], "nhap": "", "don": None, "tra": None,
                        "mo_dau": "Em là trợ lý AI của Tiệm May Lan, có nhân viên hỗ trợ khi cần ạ.\n"} | next((v for k, v in theo.items() if k in cau), {}))
    p.route("**/thu", tra)


def _toi_buoc_thu(p, tam, loai: str = "zalo_bot"):  # noqa: F811
    tam.goi("PUT", T, loai=loai)
    tam.goi("POST", T + "/bot", **TIEM)
    p.goto("/#/khach/tao")
    expect(p.get_by_role("heading", name="Thử nhắn cho bot")).to_be_visible()


@pytest.mark.parametrize("co_san", [False, True])
def test_kenh_chua_co_ten_mien_thi_khong_noi_bot_dang_truc(p, tam, hang, nao, co_san):  # noqa: F811
    if co_san:
        cg = cong_su.them(nao, "Tư vấn Tiệm May Lan", "", "Mềm mỏng.")
        tam.goi("PATCH", f"{B}/{tam.goi('POST', B, ten='Bé Lan', chuyen_gia=cg, dat={'shop': 'Tiệm May Lan'})['ma']}", che_do="soan")
    tam.goi("PUT", T, kenh=noi(tam, "web", ten_mien="maylan.vn", loi_chao="Dạ em chào anh chị")["ma"])
    if co_san:
        p.goto("/#/khach/tao")
        p.get_by_role("button", name="Giao cho Bé Lan").click()
        expect(p.get_by_text("Đã giao maylan.vn cho Bé Lan. Bật tên miền xong thì khách mới nhắn tới được.")).to_be_visible()
        expect(p.get_by_text("Bé Lan trực ở maylan.vn.")).to_have_count(0)
        return
    tam.goi("POST", T + "/bot", **TIEM)
    tam.goi("PUT", T, thu=True)
    p.goto("/#/khach/tao/4")
    expect(p.get_by_text("Còn 1 điều phải sửa.")).to_be_visible()
    tiep = p.get_by_role("link", name="Tiếp", exact=True)
    expect(tiep).not_to_have_class(re.compile("nut-xac-nhan"))  # việc chính lúc này là bật tên miền
    tiep.click()
    p.get_by_role("button", name="Cho bot trực").click()
    expect(p.get_by_role("heading", name="Bot đã sẵn sàng, còn thiếu tên miền")).to_be_visible()
    expect(p.get_by_text("đang trực ở")).to_have_count(0)
    expect(p.get_by_role("link", name="Để sau")).to_be_visible()
    p.get_by_role("link", name="Bật tên miền").click()
    expect(p).to_have_url(re.compile("#/tu-xa$"))


def test_di_bang_phim_thi_moi_buoc_con_tro_o_ten_buoc_va_bam_cau_mau_xong_o_o_go(p, tam, hang):  # noqa: F811
    _dap(p)
    ten = lambda chu: p.get_by_role("heading", name=re.compile(rf"^{re.escape(chu)}"))  # noqa: E731
    p.goto("/#/khach/tao")
    expect(ten("Bước 1 trên 5: Nơi trực.")).to_be_focused()
    expect(p).to_have_title(re.compile("Tạo chatbot · Khách"))
    expect(p.locator("h1")).to_have_count(1)
    p.get_by_role("button", name="Zalo Bot").press("Enter")
    expect(ten("Bước 2 trên 5: Bot nói gì.")).to_be_focused()
    p.get_by_label("Tên tiệm").fill("Tiệm May Lan")
    p.get_by_label("Bán gì, giá bao nhiêu").fill(TIEM["ban"])
    p.get_by_role("button", name="Lưu và thử").press("Enter")
    expect(ten("Bước 3 trên 5: Thử.")).to_be_focused()
    p.get_by_role("button", name="Shop mở cửa mấy giờ?").press("Enter")
    expect(p.get_by_label("Câu của khách")).to_be_focused()
    expect(p.get_by_role("button", name="Sửa câu này")).to_be_visible()
    expect(p.get_by_label("Câu của khách")).to_be_focused()
    p.get_by_role("button", name="Bot nói ổn, tiếp").press("Enter")
    expect(ten("Bước 4 trên 5: Nối kênh.")).to_be_focused()
    p.get_by_label("Mã của bot").fill("12:dung")
    p.get_by_label("Mã của bot").press("Enter")
    expect(ten("Bước 5 trên 5: Bật.")).to_be_focused()
    p.get_by_role("button", name="Cho bot trực").press("Enter")
    expect(ten("Bot Tiệm May Lan đang trực")).to_be_focused()


@pytest.mark.parametrize("rong", [1280, 390])
def test_o_day_bot_chu_vua_doc_va_esc_la_thoi(p, tam, hang, rong):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": 800})
    _dap(p)
    _toi_buoc_thu(p, tam)
    p.get_by_role("button", name="Shop mở cửa mấy giờ?").click()
    sua, o = p.get_by_role("button", name="Sửa câu này"), p.get_by_label("Câu trả lời đúng")
    sua.click()
    expect(o).to_be_focused()
    assert o.evaluate("(e) => parseFloat(getComputedStyle(e).fontSize)") >= 16  # nhỏ hơn thì iPhone tự phóng cả trang
    p.keyboard.press("Escape")
    expect(o).to_have_count(0)
    expect(sua).to_be_focused()
    sua.click()
    o.fill("Dạ tiệm mở từ 9 giờ ạ")
    p.keyboard.press("Escape")
    expect(o).to_have_value("Dạ tiệm mở từ 9 giờ ạ")  # đã gõ dở thì không mất


def test_cau_mau_ma_goi_nguoi_moi_dung_thi_bao_la_dung(tam, hang, bot_lan, monkeypatch):  # noqa: F811
    async def soan(b, bot, ds):
        return _kq("Bot chưa rõ") | {"chu": "Dạ câu này em chưa rõ ạ."} | ({"nhom": "gap_nguoi"} if "nhân viên" in ds[-1]["chu"] else {"nhom": "hong"} if len(ds) > 1 else {})
    monkeypatch.setattr(bot_khach, "soan", soan)
    thu = lambda *chu: tam.goi("POST", f"{B}/{bot_lan}/thu", tin=[{"vai": "khach", "chu": c} for c in chu])  # noqa: E731
    lop, nguoi = tam.goi("GET", f"{B}/{bot_lan}/cau-thu")[-2:]
    assert thu(lop)["dung_vay"] and thu(nguoi)["dung_vay"]
    assert not thu("Có gói quà không shop")["dung_vay"]  # câu khách hỏi thật mà bot chưa biết thì vẫn phải dạy
    assert not thu("alo", lop)["dung_vay"]  # máy hỏng nên gọi người thì không phải là bot làm đúng


def test_bot_goi_nguoi_o_cau_ngoai_tai_lieu_la_dung_khong_bat_day(p, tam, hang):  # noqa: F811
    _dap(p, lốp={"chu": "Dạ câu này em chưa rõ ạ.", "goi": "Bot chưa rõ", "chua_biet": True, "dung_vay": True, "lay_o": []})
    _toi_buoc_thu(p, tam)
    p.get_by_role("button", name="Shop có bán lốp xe tải không?").click()
    expect(p.get_by_text("Đúng rồi: bot không biết thì gọi người, không bịa.")).to_be_visible()
    expect(p.get_by_text("Bot chưa biết câu này")).to_have_count(0)
    expect(p.get_by_label("Câu trả lời đúng")).to_have_count(0)
    p.get_by_role("button", name="Vẫn muốn dạy").click()
    expect(p.get_by_label("Câu trả lời đúng")).to_be_focused()
    p.keyboard.press("Escape")
    expect(p.get_by_role("button", name="Vẫn muốn dạy")).to_be_focused()


@pytest.mark.parametrize(("rong", "cao"), [(1280, 800), (390, 844)])
def test_thu_may_cau_thi_nut_di_tiep_van_trong_man(p, tam, hang, rong, cao):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": cao})
    _dap(p)
    _toi_buoc_thu(p, tam)
    tiep = p.get_by_role("button", name="Bot nói ổn, tiếp")
    for i, cau in enumerate(("Áo linen giá bao nhiêu shop?", "Shop mở cửa mấy giờ?", "Giao hàng phí bao nhiêu?"), 1):
        p.get_by_role("button", name=cau).click()
        expect(p.get_by_role("button", name="Sửa câu này")).to_have_count(i)
        expect(tiep).to_be_in_viewport(ratio=1)


def test_man_rong_thi_cuoc_thu_nam_trong_dien_thoai_dung_nhu_khach_thay(p, tam, hang):  # noqa: F811
    _dap(p, quà={"chu": "Dạ câu này em chưa rõ ạ.", "goi": "Bot chưa rõ", "chua_biet": True, "lay_o": []})
    p.set_viewport_size({"width": 1280, "height": 800})
    _toi_buoc_thu(p, tam, "zalo_oa")
    may, cau = p.get_by_role("region", name="Khách nhìn thấy ở Zalo OA"), p.get_by_role("list", name="Câu thử")
    expect(may).to_be_in_viewport(ratio=1)
    expect(may.locator("header")).to_contain_text("Tiệm May Lan")
    cau.get_by_role("button", name="Shop mở cửa mấy giờ?").click()
    expect(may).to_contain_text("Em là trợ lý AI của Tiệm May Lan")  # khách thật nhận câu này ở tin đầu
    giua = lambda q: (lambda k: k["x"] + k["width"] / 2)(may.locator(q).first.bounding_box())  # noqa: E731
    assert giua(".kh-bong.vao .kh-than-bong") > giua(".kh-bong.ra .kh-than-bong")  # khách cầm máy nên lời của họ ở bên phải
    expect(may.get_by_text("Lấy từ")).to_have_count(0)  # khách không thấy nguồn, không thấy nút sửa
    dong = cau.get_by_role("listitem").filter(has=p.get_by_role("button", name="Shop mở cửa mấy giờ?"))
    expect(dong).to_contain_text("Ổn")
    dong.get_by_role("button", name="Sửa câu này").click()
    p.get_by_label("Câu trả lời đúng").fill("Dạ tiệm mở 9 giờ ạ")
    p.get_by_label("Câu của khách").fill("Có gói quà không")
    p.get_by_role("button", name="Nhắn", exact=True).click()
    moi = cau.get_by_role("listitem").filter(has_text="Có gói quà không")  # câu tự gõ cũng vào danh sách để dạy
    expect(moi).to_contain_text("Cần xem")
    expect(moi.get_by_label("Câu trả lời đúng")).to_be_visible()
    expect(dong.get_by_label("Câu trả lời đúng")).to_have_value("Dạ tiệm mở 9 giờ ạ")  # câu khác trả lời xong thì chữ đang gõ dạy còn nguyên
    p.set_viewport_size({"width": 390, "height": 844})  # đổi bề rộng giữa chừng: về một cột, cuộc thử còn nguyên
    expect(may).to_have_count(0)
    expect(p.locator(".bk-thu > li")).to_have_count(4)
    expect(p.locator(".bk-thu").get_by_label("Câu trả lời đúng")).to_have_count(2)


def test_cau_mo_dau_o_ban_thu_la_dung_cau_khach_that_nhan(tam, hang, bot_lan, monkeypatch):  # noqa: F811
    async def soan(b, bot, ds):
        return _kq() | {"chu": "Dạ 8 giờ ạ."}
    monkeypatch.setattr(bot_khach, "soan", soan)
    r = tam.goi("POST", f"{B}/{bot_lan}/thu", tin=[{"vai": "khach", "chu": "mấy giờ mở cửa"}])
    assert r["mo_dau"] == "Em là trợ lý AI của Tiệm May Lan, có nhân viên hỗ trợ khi cần ạ.\n" and r["chu"] == "Dạ 8 giờ ạ."


def test_dien_ho_khong_lay_cau_noi_gia_khac_bang_gia_va_so_lieu_ban_hang(tam, hang, nao):  # noqa: F811
    r = _dien_ho(tam, nao, {
        "Bảng giá thử": "| Món | Giá |\n|---|---|\n| Kem trứng muối | 39.000 đ |",
        "Khuyến mãi thử": "- Kem trứng muối giảm còn 42.000 đ dịp Tết\n- Tặng bánh nhỏ khi mua hai ly kem trứng muối: thêm 17 ly một tuần\n- Mua thêm 2 ly kem trứng muối được tặng một bánh nhỏ",
    })["o"]
    chu = "\n".join(x["chu"] for x in r.values())
    assert "39.000" in chu and "42.000" not in chu and "17 ly" not in chu and "Mua thêm 2 ly" in chu


def test_dien_ho_hai_noi_ghi_hai_gia_thi_hoi_khong_dua_ca_hai(tam, hang, nao):  # noqa: F811
    r = _dien_ho(tam, nao, {
        "Bảng giá bán": "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Kem muối | 39.000đ | 45.000đ |\n| Trà vải | 41.000đ | 47.000đ |",
        "Bảng giá mới": "- Kem muối cỡ vừa giá 42.000 đ, cỡ lớn giá 45.000 đ.\n- Trà vải cỡ vừa: 41.000đ",
        "Giao hàng": "- Phí giao 20.000 đ ngoài 2 km",
        "Giao hàng mới": "- Phí giao 25.000 đ ngoài 2 km\n- Trong 2 km miễn phí"})
    assert "Kem muối" not in r["o"]["ban"]["chu"] and "Trà vải: cỡ vừa 41.000đ, cỡ lớn 47.000đ" in r["o"]["ban"]["chu"]
    ban, giao = (next(x for x in r["lech"] if x["o"] == k) for k in ("ban", "giao"))
    assert ban["ten"] == "Kem muối" and [(c["chu"], c["tu"]) for c in ban["chon"]] == [("Kem muối: cỡ vừa 39.000đ, cỡ lớn 45.000đ", "Bảng giá bán"), ("Kem muối: cỡ vừa 42.000đ, cỡ lớn 45.000đ", "Bảng giá mới")]
    assert {c["chu"][9:15] for c in giao["chon"]} == {"20.000", "25.000"} and "000" not in r["o"]["giao"]["chu"]


def test_dien_ho_dieu_da_dan_noi_gia_khac_bang_gia_thi_cung_hoi(tam, hang, nao):  # noqa: F811
    dan = [tam.goi("POST", "/api/tri-nho", loai="san_pham", ten=t, chu=c)["ma"] for t, c in (("Kem muối", "Món bán chạy, giá 42.000 đ."), ("Trà vải", "Giá 41.000 đ."))]
    r = _dien_ho(tam, nao, {"Bảng giá bán": "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Kem muối | 39.000đ | 45.000đ |\n| Trà vải | 41.000đ | 47.000đ |"})
    kho.ghi(nao, f"DELETE FROM dieu WHERE ma IN ('{dan[0]}', '{dan[1]}')")
    assert [(x["ten"], [c["tu"] for c in x["chon"]]) for x in r["lech"]] == [("Kem muối", ["Bảng giá bán", "điều đã dặn Zero"])] and "Trà vải" in r["o"]["ban"]["chu"]
