"""Bot khách ở bộ não chạy trên thư mục trợ lý: đọc nguồn và theo quy định của một việc, sửa bảng giá bằng Excel thì câu kế đúng giá mới, điều vừa dạy nằm trong tệp của việc."""
import json

import openpyxl
import pytest
from playwright.sync_api import expect
from test_bot_khach import Khach, yen
from test_khach import hang, nao, noi  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import bot_khach, gia_moi, thu_muc

B, T, V = "/api/bot-khach", "/api/tao-chatbot", "_du-an/ban-hang"


def bang_gia(goc, polo: int) -> None:
    s = openpyxl.Workbook()
    for d in (("Món", "Giá bán", "Giá vốn"), ("Áo thun cotton", 150000, 61300), ("Áo thun polo", polo, 98700)):
        s.active.append(d)
    s.save(goc / V / "_du-lieu/bang-gia.xlsx")


@pytest.fixture(scope="module")
def lan(tam):
    tam.ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=True)
    tam.goc = thu_muc.cua(tam.ma) / "cong-viec"
    yield tam
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=False)


@pytest.fixture(scope="module")
def tiem(lan, nao, hang):  # noqa: F811
    lan.goi("POST", "/api/mang-viec", ten="Bán hàng", khi_nao="trả lời khách")
    goc = lan.goc
    (goc / "QUY-DINH.md").write_text('- Không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]\n', "utf-8")
    (goc / "_du-lieu").mkdir(exist_ok=True)
    (goc / "_du-lieu/giao-hang.md").write_text("- Nội thành 25.000đ\n", "utf-8")
    (goc / V / "_du-lieu").mkdir(exist_ok=True)
    (goc / V / "_du-lieu/gia-cu.csv").write_text("Món,Giá\nÁo thun polo,99000\n", "utf-8")
    (goc / V / "QUY-DINH.md").write_text("# Bán hàng\nKhi nào: trả lời khách\n\n- Mời khách ghé tiệm thử áo.\n\n## Nguồn\n- Phí giao: `_du-lieu/giao-hang.md`\n"
                                         f"- Không dùng: `{V}/_du-lieu/gia-cu.csv`, giá năm ngoái\n", "utf-8")
    bang_gia(goc, 250000)
    lan.goi("POST", "/api/tri-nho", loai="kinh_doanh", chu="Tiệm có chỗ gửi xe ở hẻm bên")
    lan.kenh = noi(lan, "messenger", trang="303", token="EAA-dung", bi_mat_app="app-mat")
    lan.bot = lan.goi("POST", B, ten="Lan", dat={"shop": "Tiệm May Lan", "gom": 0.05, "viec": V})
    lan.goi("PATCH", f"{B}/{lan.bot['ma']}", che_do="soan", kenh=[lan.kenh["ma"]])
    return lan


@pytest.fixture
def khach_moi(tiem, hang, nao):  # noqa: F811
    Khach.nao = nao
    return lambda: Khach(tiem.kenh, hang, tiem)


def thay(cau: str) -> str:
    """Mọi chữ tới tay model cho câu khách này."""
    ds = [json.loads(d) for d in (kho.goc / "phien-gia" / "vao-khach").read_text("utf-8").splitlines()]
    return next(json.dumps(d, ensure_ascii=False) for d in reversed(ds) if cau in d["vao"])


def test_bot_doc_nguon_cua_viec_khong_doc_wiki_tri_nho_gia_von_hay_tep_khong_dung(tiem, nao, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("polo sao em, đậu xe đâu đáp: Dạ áo thun polo 250.000đ ạ")
    assert k.san()["chu"] == "Dạ áo thun polo 250.000đ ạ"
    vao = thay("polo sao em, đậu xe đâu")
    assert all(x in vao for x in ("250000", "Nội thành 25.000đ"))
    assert not any(x in vao for x in ("61300", "98700", "99000", "gửi xe ở hẻm bên"))
    dan = bot_khach._loi_dan(nao, bot_khach.lay(nao, tiem.bot["ma"]), "rieng", "")
    assert "Không hứa hoàn tiền." in dan and "Mời khách ghé tiệm thử áo." in dan and "[kho" not in dan and "Phí giao: `" not in dan


def test_sua_excel_thi_cau_ke_dung_gia_moi(tiem, khach_moi):
    bang_gia(tiem.goc, 250000)
    k = khach_moi()
    k.nhan("polo nhiêu đáp: Dạ áo thun polo 250.000đ ạ")
    assert k.san()["zero"]["xem"] == ""
    bang_gia(tiem.goc, 270000)
    k.nhan("chắc giá chưa đáp: Dạ áo thun polo 250.000đ ạ")
    assert "250.000" in k.san()["zero"]["xem"]  # giá cũ nay không còn trong tài liệu nên người đọc được nhắc
    k.nhan("vậy là đáp: Dạ áo thun polo 270.000đ ạ")
    assert k.san()["zero"]["xem"] == "" and "270000" in thay("vậy là")
    bang_gia(tiem.goc, 250000)


def test_dieu_vua_day_vao_tep_cua_viec_va_cau_dang_doi_duoc_viet_lai(tiem, nao, khach_moi):  # noqa: F811
    hai = [khach_moi() for _ in range(2)]
    for k in hai:
        k.nhan('Có xuất hoá đơn không đáp: {"tra_loi": "", "goi_nguoi": "xuất hoá đơn", "cau_hoi": [{"hoi": "Có xuất hoá đơn không", "dap": "", "y": "xuất hoá đơn"}]} biết rồi [~mã số thuế]: Dạ có, mình gửi mã số thuế ạ')
        assert k.san()["zero"]["thieu_y"][0]["y"] == "xuất hoá đơn"
    c = hai[0].cuoc()
    r = tiem.goi("POST", f"{B}/soan/{c['ma']}", dien=[{"y": "xuất hoá đơn", "dap": "Có, khách gửi mã số thuế"}], nho=True)
    assert r["chu"] == "Dạ có, mình gửi mã số thuế ạ"
    tep = tiem.goc / V / "_du-lieu/dieu-da-day.md"
    assert "- Khách hỏi xuất hoá đơn: Có, khách gửi mã số thuế\n" in tep.read_text("utf-8")
    assert yen(hai[1], lambda c: c["nhap"] and not c["nhap"]["dang_lai"] and c["nhap"]["chu"])["nhap"]["chu"] == "Dạ có, mình gửi mã số thuế ạ"
    assert kho.mot(nao, "SELECT count(*) n FROM dieu WHERE chu LIKE '%mã số thuế%'")["n"] == 0
    assert tiem.goi("POST", f"{B}/{tiem.bot['ma']}/day", hoi="xuất hoá đơn", dap="Có, từ 200.000đ")["toi_bot"]
    chu = tep.read_text("utf-8")
    assert chu.lower().count("xuất hoá đơn:") == 1 and "từ 200.000đ" in chu, "dạy lại thì thay dòng cũ"
    assert not tiem.goi("POST", f"{B}/{tiem.bot['ma']}/day", hoi="giá sỉ", dap="Giá vốn 61.300đ")["toi_bot"]


def test_cau_pham_quy_dinh_co_khoa_thi_nhac_truoc_khi_bam_va_bam_thi_cong_chan(tiem, khach_moi):
    k = khach_moi()
    k.nhan("áo lỗi thì sao đáp: Dạ tiệm hoàn tiền 100% ạ")
    n = k.san()
    assert "Không hứa hoàn tiền" in n["zero"]["xem"]
    assert "Không hứa hoàn tiền" in tiem.goi("POST", f"/api/khach/cuoc/{k.cuoc()['ma']}/gui", 409, chu="Dạ tiệm hoàn tiền 100% ạ")["loi"]
    assert k.toi() == []


def test_nhan_vien_thay_bot_ma_khong_thay_duong_dan_thu_muc(tiem, nhi, nao):  # noqa: F811
    ma = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    tiem.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma, vao=True)
    nhi.http.headers["x-bo-nao"] = nao
    try:
        r = nhi.goi("GET", B)
        assert r["ds"][0]["viec"] == {"ten": "Bán hàng"} and r["viec"] is None and "_du-an" not in json.dumps(r)
        nhi.goi("PATCH", f"{B}/{tiem.bot['ma']}", 403, dat={"viec": V})
    finally:
        nhi.http.headers.pop("x-bo-nao")
        tiem.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma, vao=False)


def test_bao_gia_lech_chi_soat_tep_nguon_cua_viec(tiem, nao):  # noqa: F811
    for d in ("_du-lieu/bảng giá treo tường.csv", f"{V}/_du-lieu/to-roi.csv"):
        (tiem.goc / d).write_text("Món,Giá\nÁo thun polo,250000\n", "utf-8")
    try:
        cac = gia_moi._cac_tep(nao)
        assert set(cac) == {"_du-lieu/giao-hang.md", *(f"{V}/_du-lieu/{x}" for x in ("bang-gia.xlsx", "to-roi.csv", "dieu-da-day.md") if (tiem.goc / V / "_du-lieu" / x).exists())}
        mon = gia_moi._so_mon(nao, tiem.ma, cac)
        doi = [{"loai": "gia", "ten": next(iter(mon.tim("áo thun polo")))[2], "co": "", "nhan": "Áo thun polo", "moi": 270000, "cu": [250000], "nguon": "cau", "cau": "", "tu": "", "ngay": ""}]
        assert sorted(g["ten"] for g in gia_moi.cac_cho(nao, tiem.ma, doi)) == ["bang-gia.xlsx", "to-roi.csv"]
    finally:
        for d in ("_du-lieu/bảng giá treo tường.csv", f"{V}/_du-lieu/to-roi.csv"):
            (tiem.goc / d).unlink()


def test_lap_bot_phai_chon_viec_va_khong_sinh_chuyen_gia(tiem, nao):  # noqa: F811
    truoc = kho.mot(nao, "SELECT count(*) n FROM chuyen_gia")["n"]
    assert "Chọn một việc" in tiem.goi("POST", B, 400, ten="X", dat={"shop": "Y", "viec": "../ngoai"})["loi"]
    x = tiem.goi("POST", B, ten="Bot mới", chuyen_gia="moi", dat={"shop": "Tiệm", "viec": "moi"})
    assert x["viec"]["duong"] == V and x["chuyen_gia"] in (None, False)  # đã có việc Bán hàng thì dùng nó
    tiem.goi("DELETE", f"{B}/{x['ma']}")
    assert kho.mot(nao, "SELECT count(*) n FROM chuyen_gia")["n"] == truoc


def test_tao_chatbot_mot_mach_chu_va_tep_vao_viec_va_ghi_muc_nguon(tiem, nao, p):  # noqa: F811
    tiem.goi("DELETE", T)
    tiem.goi("POST", "/api/mang-viec", ten="Tiệm hoa", khi_nao="bán hoa")
    p.goto("/#/khach/tao")
    p.get_by_role("button", name="Zalo Bot").click()
    p.get_by_label("Tên tiệm").fill("Hoa Mây")
    p.get_by_label("Giờ mở cửa").fill("8 giờ tới 20 giờ")
    p.get_by_text("Thêm", exact=True).click()
    p.get_by_label("Việc bot đọc").select_option(label="Tiệm hoa")
    p.locator(".tb-tha input[type=file]").set_input_files({"name": "gia-hoa.csv", "mimeType": "text/csv", "buffer": "Món,Giá\nHoa hồng,20000\n".encode()})
    expect(p.get_by_text("Đã thêm gia-hoa.csv.")).to_be_visible()
    p.get_by_role("button", name="Lưu và thử").click()
    expect(p.get_by_text("Bot đọc được 1 món có giá.")).to_be_visible()
    q = (tiem.goc / "_du-an/tiem-hoa/QUY-DINH.md").read_text("utf-8")
    assert q.startswith("# Tiệm hoa\n") and "## Nguồn\n- Thông tin tiệm: `_du-an/tiem-hoa/_du-lieu/Thông tin Hoa Mây.md`\n- gia-hoa: `_du-an/tiem-hoa/_du-lieu/gia-hoa.csv`\n" in q
    ma = tiem.goi("GET", T)["bot"]
    p.goto("/#/khach/bot/" + ma)
    expect(p.get_by_role("heading", name="Bot đọc việc Tiệm hoa")).to_be_visible()
    expect(p.get_by_text("gia-hoa", exact=True)).to_be_visible()
    expect(p.get_by_role("link", name="Thêm tài liệu, quy định")).to_have_attribute("href", "#/tep/_du-an/tiem-hoa")
    tiem.goi("DELETE", f"{B}/{ma}")
    tiem.goi("DELETE", T)


def test_tat_thu_muc_tro_ly_thi_bot_doc_nhu_cach_cu(tiem, nao):  # noqa: F811
    tiem.goi("POST", "/api/tro-ly", nguoi=tiem.ma, bat=False)
    try:
        x = next(x for x in tiem.goi("GET", B)["ds"] if x["ma"] == tiem.bot["ma"])
        assert x["viec"] is None and x["mon"] == 0
    finally:
        tiem.goi("POST", "/api/tro-ly", nguoi=tiem.ma, bat=True)
