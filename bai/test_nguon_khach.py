"""Câu soạn cho khách chỉ mang số đang đúng và chỉ nói chuyện của khách này: giá cũ, danh sách khách, giá vốn, điều dạy cho món khác đều không lọt vào."""
import time

import openpyxl
import pytest
from playwright.sync_api import expect
from test_bot_khach import Khach, yen
from test_bot_viec import B, V, bang_gia, khach_moi, lan, thay, tiem  # noqa: F401
from test_khach import doi, hang, nao  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import viec_khach


def excel(duong, *dong) -> None:
    s = openpyxl.Workbook()
    for d in dong:
        s.active.append(d)
    s.save(duong)


def doc(tmp_path, ten: str, *dong) -> str:
    """Chữ bot được đọc từ một tệp."""
    p = tmp_path / ten
    if ten.endswith(".xlsx"):
        excel(p, *dong)
    else:
        p.write_text("\n".join(dong), "utf-8")
    return "\n".join(viec_khach._cat(viec_khach._doc(p, tmp_path)))


# ---------- danh sách người, giá vốn ----------
@pytest.mark.parametrize("dong", [
    [("Tên khách", "SĐT", "Email"), ("Hạnh", "0903111222", "hanh@anphat.example")],
    [("KH", "Liên hệ"), ("Hạnh", "0903111222")],
    [("Ho ten", "So DT"), ("Hạnh", "0903111222")],
    [("Khách hàng", "Địa chỉ giao"), ("Hạnh", "12 Lê Lợi"), ("Lan", "7 Hàng Bông")],
    [("Khach", "ĐT di động"), ("Hạnh", 903111222)],
    [("Sổ tháng 12", None), ("Ai", "Ghi"), ("Hạnh", "0903111222"), ("Lan", "0903.111.333"), ("Mai", "+84 903 111 444")],
    [("Ai", "Ghi"), ("Hạnh", "hanh@a.example"), ("Lan", "lan@a.example"), ("Mai", "mai@a.example")]])
def test_danh_sach_khach_khong_toi_tay_bot(tmp_path, dong):
    chu = doc(tmp_path, "khach.xlsx", *dong)
    assert not any(x in chu for x in ("Hạnh", "Lan", "0903", "903111222", "hanh@"))


def test_danh_sach_khach_go_bang_tay_cung_khong_toi(tmp_path):
    chu = doc(tmp_path, "khach.md", "Khách quen", "- Hạnh 0903111222", "- Lan 0903111333, thích màu đỏ", "- Mai: 0903 111 444", "- Hotline tiệm 0901234567")
    assert "0901234567" in chu and not any(x in chu for x in ("Hạnh", "Lan", "Mai"))


def test_bang_chi_nhanh_hotline_va_bang_gia_thi_con_nguyen(tmp_path):
    chu = doc(tmp_path, "chi-nhanh.csv", "Chi nhánh,Địa chỉ,Điện thoại", "Quận 3,48 Lê Lai,0903777881", "Quận 5,2 An Dương Vương,0903777882", "Quận 7,9 Nguyễn Thị Thập,0903777883")
    assert all(x in chu for x in ("48 Lê Lai", "0903777881", "0903777883"))
    chu = doc(tmp_path, "xe.xlsx", ("Xe", "Giá"), ("Xe A", 350000000), ("Xe B", 780000000), ("Xe C", 999000000))
    assert "350000000" in chu and "999000000" in chu


@pytest.mark.parametrize("cot", ["Giá mua", "Vốn", "Giá gốc", "gia von", "Giá sỉ nhập", "Cost", "Giá NCC", "GIÁ NHẬP (đ)"])
def test_cot_gia_von_goi_kieu_nao_cung_bo_gia_si_cho_khach_thi_giu(tmp_path, cot):
    chu = doc(tmp_path, "gia.xlsx", ("Bảng giá tháng 12/2026",), ("Món", cot, "Giá bán", "Giá sỉ"), ("Áo thun polo", 98700, 250000, 210000))
    assert "250000" in chu and "210000" in chu and "98700" not in chu


# ---------- bảng dài, nhiều tệp ----------
def test_bang_gia_dai_thi_bot_doc_het_va_khong_nghe_loi_cua_bo_doc(tmp_path):
    chu = doc(tmp_path, "dai.xlsx", ("Món", "Giá bán"), *((f"Áo mẫu số {i}", 100000 + i * 1000) for i in range(1, 1501)))
    assert "Áo mẫu số 1500\t1600000" in chu and "Đọc tiếp" not in chu and "CHÚ Ý" not in chu
    assert all("Giá bán" in d for d in viec_khach._cat(viec_khach._doc(tmp_path / "dai.xlsx", tmp_path))), "đoạn giữa bảng đứng một mình vẫn biết cột nào là giá"


def test_nghin_tep_thi_cau_thu_hai_gom_nguon_duoi_nua_giay_va_tep_mat_thi_quen(tiem, nao):  # noqa: F811
    d = tiem.goc / V / "_du-lieu/mau"
    d.mkdir()
    try:
        for i in range(1000):
            (d / f"mau-{i}.md").write_text(f"- Áo mẫu {i}: {100 + i}.000đ\n", "utf-8")
        assert sum("Áo mẫu" in x["chu"] for x in viec_khach.doan(nao, V)) == 1000
        lau = []
        for _ in range(3):
            t = time.perf_counter()
            viec_khach.dau(nao, V), viec_khach.doan(nao, V)
            lau.append(time.perf_counter() - t)
        assert min(lau) < 0.5, lau
        (d / "mau-7.md").unlink()
        assert not any("Áo mẫu 7:" in x["chu"] for x in viec_khach.doan(nao, V)) and len(viec_khach._da_doc[str(tiem.goc / V)]) < 1010
    finally:
        for t in d.iterdir():
            t.unlink()
        d.rmdir()


def test_tep_qua_dai_thi_trang_bot_noi_tep_nao_doc_thieu(tiem, nao, p, monkeypatch):  # noqa: F811
    monkeypatch.setattr(viec_khach, "TRAN_CHU", 3000)
    t = tiem.goc / V / "_du-lieu/Kho vải.csv"
    t.write_text("Món,Giá bán\n" + "\n".join(f"Vải số {i},{100 + i}000" for i in range(400)), "utf-8")
    try:
        p.goto(f"/#/khach/bot/{tiem.bot['ma']}")
        expect(p.locator("li", has_text="Kho vải")).to_contain_text("dài quá nên bot mới đọc phần đầu")
    finally:
        t.unlink()


# ---------- con số cũ ----------
def test_cau_tiem_da_tra_loi_co_gia_cu_thi_khong_toi_model_va_khong_lam_chung(tiem, nao, khach_moi):  # noqa: F811
    bang_gia(tiem.goc, 250000)
    a = khach_moi()
    a.nhan("polo bao nhiêu vậy shop đáp: Dạ áo thun polo 250.000đ ạ")
    tiem.gui_khach(a.cuoc()["ma"], a.san()["chu"])
    kho.them(nao, "bk_hoc", ma="hoc1", bot=tiem.bot["ma"], hoi="polo sỉ sao", dap="Áo thun polo 250.000đ nha", bat=1, luc=kho.bay_gio())
    bang_gia(tiem.goc, 290000)
    try:
        k = khach_moi()
        k.nhan("giá polo giờ sao shop đáp: Dạ áo thun polo 250.000đ ạ")
        assert "250.000" in k.san()["zero"]["xem"], "câu cũ không được làm chứng cho giá cũ"
        vao = thay("giá polo giờ sao shop")
        assert "290000" in vao and "250.000" not in vao.split("đáp:")[0]
    finally:
        kho.ghi(nao, "DELETE FROM bk_hoc WHERE ma='hoc1'")
        bang_gia(tiem.goc, 250000)


def test_sua_bang_gia_thi_cau_dang_de_san_khong_gui_duoc_va_duoc_viet_lai(tiem, khach_moi, p):  # noqa: F811
    bang_gia(tiem.goc, 250000)
    k = khach_moi()
    k.nhan("áo polo lấy giá nào đáp: Dạ áo polo 250.000đ ạ biết rồi [~270000]: Dạ áo polo 270.000đ ạ")
    ma, cu = k.cuoc()["ma"], k.san()["chu"]
    p.goto(f"/#/khach/{ma}")
    o = p.get_by_role("textbox", name="Trả lời khách")
    expect(o).to_have_value("Dạ áo polo 250.000đ ạ")
    bang_gia(tiem.goc, 270000)
    try:
        assert k.cuoc()["nhap"]["dang_lai"] == "nguon"
        r = tiem.gui_khach(ma, cu, 409)
        assert "vừa đổi" in r["loi"] and k.toi() == []
        expect(o).to_have_value("Dạ áo polo 270.000đ ạ")
        p.get_by_role("button", name="Gửi", exact=True).click()
        assert doi(k.toi) == ["Dạ áo polo 270.000đ ạ"]
    finally:
        bang_gia(tiem.goc, 250000)


def test_gia_doi_ma_nguoi_da_tu_sua_loi_thi_van_gui_duoc(tiem, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("polo giá gì đáp: Dạ áo thun polo 250.000đ ạ")
    k.san()
    bang_gia(tiem.goc, 260000)
    try:
        tiem.gui_khach(k.cuoc()["ma"], "Dạ áo thun polo 260.000đ ạ")
        assert k.toi() == ["Dạ áo thun polo 260.000đ ạ"]
    finally:
        bang_gia(tiem.goc, 250000)


# ---------- điều đã dạy ----------
CHUA = '{"tra_loi": "", "goi_nguoi": "thời gian may", "cau_hoi": [{"hoi": "bao lâu xong", "dap": "", "y": "thời gian may"}]}'


def test_day_kem_dung_mon_khach_hoi_mon_khac_thi_khong_nghe_dieu_do(tiem, nao, khach_moi, p):  # noqa: F811
    a, b, truoc = khach_moi(), khach_moi(), khach_moi()
    truoc.nhan(f"May đồ cưới bao lâu xong? đáp: {CHUA}")
    a.nhan(f"May đồ cưới bao lâu xong? đáp: {CHUA}")
    n = a.san()["zero"]["thieu_y"][0]
    assert "May đồ cưới" in n["day"], "điều sẽ nhớ phải có tên món"
    assert [x["lan"] for x in tiem.goi("GET", B + "/bi") if "đồ cưới" in x["y"]] == [2] or doi(lambda: any("đồ cưới" in x["y"] and x["lan"] == 2 for x in tiem.goi("GET", B + "/bi")))
    p.goto(f"/#/khach/{a.cuoc()['ma']}")
    p.locator(".kh-dien input[type=text]").first.fill("khoảng 3 tuần")
    nho = p.get_by_label("Nhớ khi khách hỏi")
    expect(nho).to_have_value(n["day"])
    nho.fill("may đồ cưới bao lâu")
    p.get_by_role("button", name="Viết lại").click()
    tep = tiem.goc / V / "_du-lieu/dieu-da-day.md"
    doi(lambda: tep.exists() and "- Khách hỏi may đồ cưới bao lâu: khoảng 3 tuần\n" in tep.read_text("utf-8"))
    assert not [x for x in tiem.goi("GET", B + "/bi") if "đồ cưới" in x["y"]], "dạy rồi thì thôi nằm ở mục chưa biết"
    b.nhan(f"May áo dài bao lâu xong? đáp: {CHUA}")
    b.san()
    assert "3 tuần" not in thay("May áo dài bao lâu xong"), "điều dạy cho đồ cưới không phải là câu trả lời cho áo dài"
    b.nhan("À mà may đồ cưới thì bao lâu đáp: Dạ khoảng 3 tuần ạ")
    assert b.san()["zero"]["xem"] == "" and "3 tuần" in thay("À mà may đồ cưới thì bao lâu")


def test_day_mot_dieu_khong_bat_cau_khac_viet_lai_day_lai_thi_co(tiem, nao, khach_moi):  # noqa: F811
    k = khach_moi()
    k.nhan("polo sao shop đáp: Dạ áo thun polo 250.000đ ạ")
    k.san()
    tiem.goi("POST", f"{B}/{tiem.bot['ma']}/day", hoi="Có gói quà không", dap="Có, miễn phí")
    assert k.cuoc()["nhap"]["dang_lai"] == ""
    k.nhan('Có gói quà không đáp: {"tra_loi": "Dạ gói quà miễn phí ạ", "cau_hoi": [{"hoi": "Có gói quà không", "dap": "gói quà miễn phí", "y": "gói quà", "nguon": "N1"}]}')
    assert k.san()["zero"]["nguon"][0]["ten"] == "Điều đã dạy"
    tiem.goi("POST", f"{B}/{tiem.bot['ma']}/day", hoi="Có gói quà không", dap="Có, 10.000đ một hộp")
    assert k.cuoc()["nhap"]["dang_lai"] == "nguon", "câu dựa vào điều vừa dạy lại thì phải viết lại"


# ---------- việc đổi tên, bị xoá ----------
def test_doi_ten_viec_trong_zero_thi_bot_theo_mat_ngoai_zero_thi_bao_mot_lan(tiem, nao, khach_moi, p):  # noqa: F811
    doi_ten = lambda duong, ten: tiem.http.post("/api/tep/doi-ten", json={"duong": duong, "ten": ten}).raise_for_status().json()  # noqa: E731
    bot = lambda: next(x for x in tiem.goi("GET", B)["ds"] if x["ma"] == tiem.bot["ma"])  # noqa: E731
    mon, r = bot()["mon"], doi_ten(V, "ban-le")
    try:
        assert (x := bot())["viec"]["duong"] == r["duong"] == "_du-an/ban-le" and x["mon"] == mon > 0
    finally:
        doi_ten("_du-an/ban-le", "ban-hang")
    cho = tiem.goc / "_du-an/cat-tam"
    (tiem.goc / V).rename(cho)
    try:
        for chu in ("còn mở không shop", "có ai không"):
            k = khach_moi()
            k.nhan(f"{chu} đáp: Dạ có ạ")
            yen(k, lambda c: c["nhap"])
        assert sum("không thấy tài liệu" in x["tieu_de"] for x in tiem.goi("GET", "/api/bao")["ds"]) == 1
        assert "Không thấy việc" in tiem.goi("POST", f"{B}/{tiem.bot['ma']}/day", 409, hoi="giá ship", dap="25.000đ")["loi"] and not (tiem.goc / V).exists()
        p.goto(f"/#/khach/bot/{tiem.bot['ma']}")
        expect(p.get_by_text("Không thấy việc này nữa. Bấm Sửa ở trên để chọn việc khác.")).to_be_visible()
    finally:
        cho.rename(tiem.goc / V)
