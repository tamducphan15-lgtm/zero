"""Nói giá mới một lần: mọi chỗ của tiệm còn ghi giá, giờ, phí cũ hiện thành một thẻ dưới câu trả lời, bấm một lần là đổi hết, bấm lần nữa là về hệt như cũ. Bot nói số mới ngay."""
import io
import json
from datetime import date

import openpyxl
import pytest
from docx import Document
from openpyxl.styles import Font, PatternFill
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, so_gia
from zero.mang import bot_khach, don_khach, gia_moi, viec_khach

VIEC = "_du-an/ban-hang"
G = "/api/gia-moi"
MON = so_gia.SoMon({t: t for t in ("Cà phê sữa đá", "Bạc xỉu", "Muối Mây", "Trà đào cam sả")} | {"cà phê muối": "Muối Mây"})


# ---------- câu nào là đổi giá ----------
@pytest.mark.parametrize("cau,ra", [
    ("Muối Mây lên 42 nghìn", [("gia", "muoi may", "", 42000)]), ("từ nay cà phê muối lên 42 nha em", [("gia", "muoi may", "", 42000)]), ("muoi may len 42k", [("gia", "muoi may", "", 42000)]),
    ("Muối Mây cỡ vừa lên 42.000 đ, cỡ lớn 48.000 đ", [("gia", "muoi may", "M", 42000), ("gia", "muoi may", "L", 48000)]), ("Tăng giá Muối Mây lên 42k, bạc xỉu 35k", [("gia", "muoi may", "", 42000), ("gia", "bac xiu", "", 35000)]),
    ("Muối Mây từ 39 lên 42 nghìn, sửa menu giúp anh được không?", [("gia", "muoi may", "", 42000)]), ("phí giao lên 25 nghìn", [("phi", "", "", 25000)]), ("từ nay mở cửa 6 giờ tới 22 giờ 30", [("gio", "", "mo", 360), ("gio", "", "dong", 1350)]),
    ("nếu Muối Mây lên 42 nghìn thì lời bao nhiêu", []), ("Muối Mây lên 42 nghìn thì lời mấy phần trăm?", []), ("Muối Mây lên 42 nghìn được không em?", []), ("Giá vốn Muối Mây lên 12 nghìn", []), ("hôm qua bán 2 Muối Mây 84 nghìn", []),
    ("quán đối diện bán Muối Mây 42 nghìn", []), ("Muối Mây hôm nay khuyến mãi còn 30 nghìn", []), ("mai mở cửa trễ, 8 giờ", []), ("anh đang tính tăng Muối Mây lên 42 nghìn", []), ("cà phê đã lên 30 nghìn", [])])
def test_cau_nao_la_doi_gia(cau, ra):
    assert [(m.loai, m.ten, m.co, m.gia) for m in so_gia.cau_doi(cau, MON)] == ra


@pytest.mark.parametrize("dong,ra", [
    ("Muối Mây cỡ vừa 39.000 đ, cỡ lớn 45.000 đ.", [("M", 39000), ("L", 45000)]), ("Muối Mây 39k (M) / 45k (L)", [("M", 39000), ("L", 45000)]), ("Muối Mây 39k size M", [("M", 39000)]),
    ("Muối Mây: giá 39.000 đ, giá vốn 11.400 đ", [("", 39000)]), ("Muối Mây từ 35.000 đ lên 39.000 đ", [("", 39000)]), ("Muối Mây 39.000 đ, bánh flan 25.000 đ", [("", 39000)])])
def test_doc_gia_va_co_trong_mot_dong(dong, ra):
    assert [(s.co, s.gia) for s in so_gia.gia_trong_dong(dong, MON)] == ra


def test_gia_tu_mot_ngay_chua_toi_thi_noi_ro_ngay():
    m, = so_gia.cau_doi("từ 1/1 Muối Mây lên 42 nghìn", MON, date(2026, 12, 27))
    assert m.tu == "2027-01-01"


@pytest.mark.parametrize("cu,sau,moi,ra", [("39.000", " đ", 42000, "42.000"), ("39", "k", 42000, "42"), ("39000", "", 42500, "42500"), ("39", "", 42000, "42"), ("39,000", "", 42000, "42,000"), ("39", " nghìn", 42500, "42,5")])
def test_so_moi_viet_dung_kieu_so_cu(cu, sau, moi, ra):
    assert so_gia.viet_tien(cu, sau, moi) == ra


@pytest.mark.parametrize("cu,moi,ra", [("6h30", 420, "7h"), ("06:30", 420, "07:00"), ("6 giờ 30", 420, "7 giờ"), ("9 giờ tối", 1320, "10 giờ tối"), ("22h", 1350, "22h30")])
def test_gio_moi_viet_dung_kieu_gio_cu(cu, moi, ra):
    assert so_gia.viet_gio(so_gia.cac_gio(cu)[0][3], moi) == ra


@pytest.mark.parametrize("ma", ["utf-16", "utf-8-sig", "cp1258", "utf-8"])
def test_doi_so_giu_nguyen_bang_ma_va_dau_xuong_dong(tmp_path, ma):
    f, chu = tmp_path / "a.txt", "Phở bò 39.000 đ\r\nTrà 20.000 đ\r\n" if ma != "cp1258" else "Tra dao 39.000 \u20ab\r\nTr\xe0 20.000\r\n"
    f.write_bytes(chu.encode(ma))
    i = chu.index("39.000")
    assert gia_moi._ghi_chu_tho(f, [(i, i + 6, "42.000")]) == chu.replace("39.000", "42.000").encode(ma)


# ---------- một tiệm đủ mọi chỗ ----------
CSV = "Món;Cỡ vừa;Cỡ lớn\r\nCà phê sữa đá;29.000;35.000\r\nMuối Mây;39.000;45.000\r\n\"Trà đào; cam sả\";39.000;52.000\r\n"
TXT = "Tiệm cà phê Mây\r\nMở cửa 6 giờ 30 tới 21 giờ\r\nPhí giao 20.000đ, đơn từ 200.000đ miễn phí\r\nMuối Mây: cỡ vừa 39.000đ, cỡ lớn 45.000đ\r\n"
TRANG = "---\naliases: []\n---\n\n- Muối Mây cỡ vừa bán 39.000 đ[^1]\n- ~~Muối Mây 35.000 đ~~ (không còn đúng) [^1]\n- Muối Mây dừa 39.000 đ\n\n[^1]: Lời Tâm trong trò chuyện, ngày 01/11/2026: \"Muối Mây 39.000 đ\"\n"


def _excel() -> bytes:
    so, ra = openpyxl.Workbook(), io.BytesIO()
    t = so.active
    t.title = "Giá"
    for h in (["Món", "Giá vốn", "Cỡ vừa", "Cỡ lớn", "Lãi vừa"], ["Muối Mây", 11400, 39000, 45000, "=C2-B2"], ["Bạc xỉu", 9000, 39000, 45000, "=C3-B3"]):
        t.append(h)
    t["C2"].number_format, t["C2"].fill, t["C2"].font = '#,##0" đ"', PatternFill("solid", fgColor="FFF2CC"), Font(bold=True)
    so.save(ra)
    return ra.getvalue()


def _word() -> bytes:
    d, ra = Document(), io.BytesIO()
    d.add_heading("Muối Mây", 2)
    q = d.add_paragraph("Cà phê đậm, kem muối. ")
    q.add_run("39.").bold = True  # Word hay xé một con số ra làm hai mẩu
    q.add_run("000 đ một ly.")
    d.save(ra)
    return ra.getvalue()


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture
def tiem(tam, nao):
    goc = kho.thu_muc_tep(nao)
    if not (goc / VIEC).is_dir():
        tam.goi("POST", "/api/mang-viec", ten="Bán hàng", khi_nao="trả lời khách")
    nguon = {"Bảng giá.csv": b"\xef\xbb\xbf" + CSV.encode(), "Thông tin tiệm.txt": TXT.encode("utf-8-sig"), "Bảng giá quầy.xlsx": _excel(), "Giới thiệu món.docx": _word()}
    cac = {**{f"{VIEC}/_du-lieu/{d}": t for d, t in nguon.items()}, "Wiki/Giá Muối Mây.md": TRANG.encode(), "Nháp/Bảng giá cũ 2024.csv": "Món,Giá\nMuối Mây,39000\n".encode(), "Kế toán/Doanh thu.csv": "Ngày,Món,Giá\n1/12,Muối Mây,39000\n".encode()}
    for d, tho in cac.items():
        (goc / d).parent.mkdir(parents=True, exist_ok=True)
        (goc / d).write_bytes(tho)
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot giá", dat={"shop": "Tiệm", "viec": VIEC})["ma"]
    for so, (gia, tt) in enumerate(((39000, "nhap"), (39000, "bo"), (45000, "nhap")), 9001):
        kho.them(nao, "dk_don", ma=kho.ma_moi(), so=so, kieu="don", cuoc="", khach="", nd=json.dumps({"mon": [{"ten": "Muối Mây cỡ vừa", "sl": 2, "gia": gia, "ghi": ""}], "luc": "", "dia_chi": "", "phi": None}), trang_thai=tt, luc=kho.bay_gio())
    byte = lambda: {d.removeprefix(f"{VIEC}/_du-lieu/"): (goc / d).read_bytes() for d in cac}  # noqa: E731
    yield {"goc": goc / VIEC / "_du-lieu", "cac": nguon, "byte": byte, "biet": lambda: viec_khach.nguon(nao, bot_khach.lay(nao, bot)).chu}
    tam.goi("DELETE", f"/api/bot-khach/{bot}")
    for lenh in ("DELETE FROM dk_don", "DELETE FROM gia_moi", "DELETE FROM gia_da_doi"):
        kho.ghi(nao, lenh)
    for d in cac:
        (goc / d).unlink(missing_ok=True)


def _noi(tam, cau: str) -> tuple[str, dict]:
    ht, tin = tam.gui(cau)
    tam.nghe(tin)
    return tin, tam.goi("GET", f"{G}?tin={tin}")


DU = {"Bảng giá.csv", "Thông tin tiệm.txt", "Bảng giá quầy.xlsx", "Giới thiệu món.docx"}  # nguồn của việc là nơi duy nhất nói giá


def test_noi_mot_lan_thi_moi_noi_cung_doi_lay_lai_la_het_nhu_cu(tam, nao, tiem):
    truoc = tiem["byte"]()
    assert "39.000" in tiem["biet"]() and "42.000" not in tiem["biet"]()
    tin, r = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    assert [(d["nhan"], d["cu"], d["moi"]) for d in r["doi"]] == [("Muối Mây cỡ vừa", "39.000 đ", "42.000 đ")]
    assert {x["ten"] for x in r["cho"] if x["san"]} == DU and r["don"] == 1  # đơn đã bỏ, đơn giá khác thì không kể
    r = tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in r["cho"] if x["san"]])
    assert len(r["da"]["cho"]) == 4 and not [x for x in r["cho"] if x["san"]]

    sau = tiem["byte"]()
    assert sau["Bảng giá.csv"] == b"\xef\xbb\xbf" + CSV.replace("Muối Mây;39.000", "Muối Mây;42.000").encode()
    assert sau["Thông tin tiệm.txt"] == TXT.replace("vừa 39.000", "vừa 42.000").encode("utf-8-sig")
    t = openpyxl.load_workbook(tiem["goc"] / "Bảng giá quầy.xlsx")["Giá"]
    assert (t["C2"].value, t["C3"].value, t["E2"].value, t["C2"].number_format, t["C2"].fill.fgColor.rgb, t["C2"].font.b) == (42000, 39000, "=C2-B2", '#,##0" đ"', "00FFF2CC", True)
    assert openpyxl.load_workbook(tiem["goc"] / "Bảng giá quầy.xlsx", data_only=True)["Giá"]["E2"].value == 30600  # lãi tính lại theo giá mới
    assert [q.text for q in Document(tiem["goc"] / "Giới thiệu món.docx").paragraphs][1] == "Cà phê đậm, kem muối. 42.000 đ một ly."
    assert all(sau[d] == truoc[d] for d in ("Wiki/Giá Muối Mây.md", "Nháp/Bảng giá cũ 2024.csv", "Kế toán/Doanh thu.csv"))
    biet = tiem["biet"]()
    assert "42.000" in biet and "vừa 39.000" not in biet
    assert tam.goi("GET", f"/api/tep/ban?duong={VIEC}/_du-lieu/Bảng giá.csv")  # vẫn có bản trước ở trang Tệp

    assert tam.http.post(G + "/lay-lai", json={"ma": r["da"]["ma"]}).status_code == 200
    assert tiem["byte"]() == truoc and "42.000" not in tiem["biet"]()
    assert {x["ten"] for x in tam.goi("GET", f"{G}?tin={tin}")["cho"] if x["san"]} == DU


def test_bo_tich_mot_cho_thi_cho_do_giu_nguyen(tam, tiem):
    tin, r = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in r["cho"] if x["san"] and x["ten"] != "Giới thiệu món.docx"])
    assert tiem["byte"]()["Giới thiệu món.docx"] == tiem["cac"]["Giới thiệu món.docx"] and "42.000" in tiem["byte"]()["Bảng giá.csv"].decode()


def test_gio_va_phi_cung_doi(tam, tiem):
    tin, r = _noi(tam, "từ nay mở cửa 7 giờ tới 22 giờ, phí giao lên 25 nghìn")
    assert {(d["nhan"], d["cu"], d["moi"]) for d in r["doi"]} == {("Giờ mở cửa", "6 giờ 30", "7 giờ"), ("Giờ đóng cửa", "21 giờ", "22 giờ"), ("Phí giao", "20.000 đ", "25.000 đ")}
    tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in r["cho"] if x["san"]])
    b = tiem["byte"]()
    assert b["Thông tin tiệm.txt"].decode("utf-8-sig").split("\r\n")[1:3] == ["Mở cửa 7 giờ tới 22 giờ", "Phí giao 25.000đ, đơn từ 200.000đ miễn phí"]


def test_mon_hai_co_khong_noi_co_nao_thi_hoi_mot_cau(tam, tiem):
    _, r = _noi(tam, "Muối Mây lên 42 nghìn")  # cỡ lớn đang 45 nên "lên 42" chỉ có thể là cỡ vừa
    assert [d["nhan"] for d in r["doi"]] == ["Muối Mây cỡ vừa"] and not r["doi"][0]["chon"]
    tin, r = _noi(tam, "đổi giá Muối Mây thành 50 nghìn")
    assert [(c["co"], c["cu"]) for c in r["doi"][0]["chon"]] == [("M", "39.000 đ"), ("L", "45.000 đ")] and not r["cho"]
    r = tam.goi("POST", G + "/co", tin=tin, ten="muoi may", co="L")
    assert {x["ten"] for x in r["cho"] if x["san"]} == {"Bảng giá.csv", "Thông tin tiệm.txt", "Bảng giá quầy.xlsx"}


@pytest.mark.parametrize("cau", ["nếu Muối Mây lên 42 nghìn thì lời bao nhiêu", "Muối Mây lên 42 nghìn thì lời mấy phần trăm?", "Muối Mây cỡ vừa giá 39 nghìn nha", "Trà sữa lên 42 nghìn"])
def test_chi_hoi_hay_khong_co_gi_cu_thi_khong_hien_the(tam, tiem, cau):
    r = _noi(tam, cau)[1]
    assert not r["doi"] and not r["cho"]


def test_mot_tep_dang_mo_o_excel_thi_khong_cho_nao_doi(tam, tiem):
    truoc = tiem["byte"]()
    tin, r = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    khoa_ = tiem["goc"] / "~$Bảng giá quầy.xlsx"
    khoa_.write_bytes(b"x")
    try:
        l = tam.http.post(G, json={"tin": tin, "cho": [x["khoa"] for x in r["cho"] if x["san"]]})
    finally:
        khoa_.unlink()
    assert l.status_code == 409 and "Bảng giá quầy.xlsx đang mở" in l.json()["loi"] and tiem["byte"]() == truoc


def test_nguoi_khac_vua_sua_tep_thi_khong_de_len(tam, tiem):
    tin, r = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    f = tiem["goc"] / "Bảng giá.csv"
    f.write_bytes(f.read_bytes().replace("Muối Mây;39.000".encode(), "Muối Mây;40.000".encode()))
    l = tam.http.post(G, json={"tin": tin, "cho": [x["khoa"] for x in r["cho"] if x["san"]]})
    assert l.status_code == 409 and "vừa được sửa ở nơi khác" in l.json()["loi"] and "40.000" in f.read_text("utf-8-sig")
    f.write_bytes(tiem["cac"]["Bảng giá.csv"])
    da = tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in tam.goi("GET", f"{G}?tin={tin}")["cho"] if x["san"]])["da"]
    f.write_bytes(f.read_bytes() + "Trà gừng;30.000;\r\n".encode())
    assert tam.http.post(G + "/lay-lai", json={"ma": da["ma"]}).status_code == 200
    assert f.read_bytes() == tiem["cac"]["Bảng giá.csv"] + "Trà gừng;30.000;\r\n".encode()  # dòng Nhi viết thêm còn nguyên


def test_chinh_con_so_do_da_doi_tiep_thi_khong_lay_lai_mot_nua(tam, tiem):
    tin, r = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    da = tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in r["cho"] if x["san"]])["da"]
    f = tiem["goc"] / "Bảng giá.csv"
    f.write_bytes(f.read_bytes().replace(b"42.000", b"43.000"))
    truoc = tiem["byte"]()
    l = tam.http.post(G + "/lay-lai", json={"ma": da["ma"]})
    assert l.status_code == 409 and "Bảng giá.csv đã được sửa tiếp" in l.json()["loi"] and tiem["byte"]() == truoc


def test_doi_gia_roi_doi_gio_van_lay_lai_rieng_duoc_gia(tam, tiem):
    """Hai lần đổi cùng đụng một tệp: lấy lại lần đầu không được kéo theo lần sau, cũng không bị kẹt."""
    truoc = tiem["byte"]()
    ma = []
    for cau in ("Muối Mây cỡ vừa lên 42 nghìn", "từ nay mở cửa 7 giờ tới 22 giờ"):
        tin, r = _noi(tam, cau)
        ma.append(tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in r["cho"] if x["san"]])["da"]["ma"])
    assert tam.http.post(G + "/lay-lai", json={"ma": ma[0]}).status_code == 200
    b = tiem["byte"]()
    assert "vừa 39.000đ" in b["Thông tin tiệm.txt"].decode("utf-8-sig")
    assert "Mở cửa 7 giờ tới 22 giờ" in tiem["biet"]() and "42.000" not in tiem["biet"]()
    assert tam.http.post(G + "/lay-lai", json={"ma": ma[1]}).status_code == 200 and tiem["byte"]() == truoc


def test_noi_gia_khac_o_cau_sau_thi_the_cu_het_tac_dung(tam, tiem):
    tin, _ = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    _noi(tam, "à thôi, Muối Mây cỡ vừa lên 43 nghìn")
    assert not tam.goi("GET", f"{G}?tin={tin}")["cho"]


def test_cau_sau_noi_gia_tu_thang_toi_thi_the_hom_nay_van_con(tam, tiem):
    tin, _ = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    r = _noi(tam, "từ 1/1/2099 Muối Mây cỡ vừa lên 45 nghìn")[1]
    assert r["doi"][0]["tu"] == "2099-01-01" and tam.goi("GET", f"{G}?tin={tin}")["cho"]


def test_nguoi_khong_quan_thi_khong_thay_the(tam, nhi, nao, tiem):
    ma = kho.mot("", "SELECT ma FROM nguoi WHERE ten='Nhi'")["ma"]
    tam.goi("POST", f"/api/tro-ly/{nao}/nguoi", nguoi=ma, vao=True)
    try:
        tin, _ = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
        dau = {"x-bo-nao": nao}
        assert not nhi.http.get(f"{G}?tin={tin}", headers=dau).json()["cho"]
        assert nhi.http.post(G, json={"tin": tin, "cho": ["x"]}, headers=dau).status_code == 403
    finally:
        tam.goi("POST", f"/api/tro-ly/{nao}/nguoi", nguoi=ma, vao=False)


def test_doi_gia_xong_thi_cau_da_noi_voi_khach_cu_khong_con_lam_mau(tam, nao, tiem):
    tin, r = _noi(tam, "Muối Mây cỡ vừa lên 42 nghìn")
    luc = kho.bay_gio()
    assert not gia_moi.loi_gia_cu(nao)("Muối Mây 39k ạ", "2026-01-01")
    kho.ghi(nao, "UPDATE gia_moi SET luc=?", luc)
    tam.goi("POST", G, tin=tin, cho=[x["khoa"] for x in r["cho"] if x["san"]])
    la_cu = gia_moi.loi_gia_cu(nao)
    assert la_cu("Khách hỏi: Muối Mây nhiêu\nDạ 39k ạ", "2026-01-01") and not la_cu("Bạc xỉu 39k ạ", "2026-01-01") and not la_cu("Muối Mây 42k ạ", "2026-01-01") and not la_cu("Muối Mây 39k", "2099-01-01")


def test_don_da_bao_gia_cu_thi_khach_nhan_them_van_giu_gia_do():
    """Khách nhắn "giao 3 giờ nha" sau khi tiệm đổi giá: bot nghe lại cả đơn, giá đã báo không được nhảy theo."""
    mon = lambda gia, sl=2: {"ten": "Muối Mây cỡ vừa", "sl": sl, "gia": gia, "ghi": ""}  # noqa: E731
    assert don_khach._giu_gia([mon(42000, 3)], [mon(39000)], [mon(39000)]) == [mon(39000, 3)]
    assert don_khach._giu_gia([mon(42000)], [mon(39000)]) == [mon(42000)]  # đơn mới hẳn thì theo giá mới
