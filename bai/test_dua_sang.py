"""Đưa tệp sang trợ lý khác: chỉ người bấm mới chép, trợ lý khách không nhận cột kín, bản gốc đổi thì hai bên đều biết và thay đúng tệp cũ."""
import openpyxl
import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, mang
from zero.mang import dua_sang, thu_muc, viec_khach

V = "_du-an/ban-hang"
GOC = "_du-lieu/Bảng giá.xlsx"
BANG = [("Bảng giá tháng 12",), ("Món", "Giá nhập", "Giá bán"), ("Áo thun polo", 98700, 250000), ("Quần kaki", 150000, 390000)]


def excel(p, *dong) -> None:  # noqa: F811
    s = openpyxl.Workbook()
    for d in dong:
        s.active.append(d)
    p.parent.mkdir(parents=True, exist_ok=True)
    s.save(p)


class Hai:
    """Kho (người trong nhà) và Khách (trả lời khách), cùng một người dùng cả hai."""

    def __init__(self, k):
        self.k, duoi = k, kho.ma_moi()[:4]
        self.ten_nha, self.ten_khach = f"Kho {duoi}", f"Khách {duoi}"
        self.nha, self.khach = (k.goi("POST", "/api/tro-ly", ten=t, loai=loai)["ma"] for t, loai in ((self.ten_nha, "nha"), (self.ten_khach, "khach")))
        self.o_nha, self.o_khach = (thu_muc.nha(b) / "cong-viec" for b in (self.nha, self.khach))
        excel(self.o_nha / GOC, *BANG)

    def goi(self, cach, cho, ma=200, b="", k=None, **than):
        r = (k or self.k).http.request(cach, "/api/dua-sang" + cho, headers={"X-Bo-Nao": b or self.nha}, **({} if cach == "GET" else {"json": than}))
        assert r.status_code == ma, r.text
        return r.json()

    def dua(self, duong=GOC, ma=200, toi="", **than):
        than = {"viec_moi": "Bán hàng", "cot": [{"trang": "Sheet", "cot": "Giá nhập", "bo": True}], **than}
        return self.goi("POST", "", ma, duong=duong, toi=toi or self.khach, **than)

    def bao(self, b="", duong="", k=None):
        return self.goi("GET", f"/bao?duong={duong}", b=b, k=k)


@pytest.fixture
def hai(vao, tam):
    h = Hai(vao("Tâm"))
    yield h
    for b in (h.nha, h.khach):
        kho.sua("", "bo_nao", b, xoa_luc=kho.bay_gio())


def o_trong(p) -> list[tuple]:  # noqa: F811
    return [tuple(d) for d in openpyxl.load_workbook(p).active.iter_rows(values_only=True)]


# ---------- đưa sang ----------
def test_dua_bang_gia_sang_tro_ly_khach_thi_mat_cot_gia_nhap_va_bot_doc_duoc_ngay(hai):
    x = hai.goi("GET", f"?duong={GOC}")
    assert [(c["cot"], c["vi"]) for c in x["kin"]] == [("Giá nhập", "gia_von")]
    assert hai.dua(ma=409, cot=[])["loi"].startswith("Tệp vừa đổi")  # cột kín chưa ai chốt thì không đi đâu cả
    assert not (hai.o_khach / V).exists()
    r = hai.dua()
    assert r["duong"] == f"{V}/_du-lieu/Bảng giá.xlsx"
    assert o_trong(hai.o_khach / r["duong"])[1:] == [("Món", "Giá bán"), ("Áo thun polo", 250000), ("Quần kaki", 390000)]
    assert o_trong(hai.o_nha / GOC)[2] == BANG[2]
    assert f"## Nguồn\n- Bảng giá: `{r['duong']}`" in (hai.o_khach / V / "QUY-DINH.md").read_text("utf-8")
    assert list(viec_khach.doc_duoc(hai.khach, V)) == [r["duong"]]


def test_nguoi_quan_ly_giu_cot_kin_thi_ben_kia_khong_hoi_lai(hai):
    r = hai.dua(cot=[{"trang": "Sheet", "cot": "Giá nhập", "bo": False}])
    assert "98700" in viec_khach.doc_duoc(hai.khach, V)[r["duong"]] and not viec_khach.ke_tep(hai.khach, V)[0]["kin"]


def test_ghi_chu_co_dong_kin_thi_phai_dong_y_tung_dong(hai):
    (hai.o_nha / "_du-lieu/ghi.md").write_text("- Giá nhập áo polo 98.700đ\n- Áo polo bán 250.000đ\n", "utf-8")
    kin = hai.goi("GET", "?duong=_du-lieu/ghi.md")["kin"]
    assert len(kin) == 1
    hai.dua("_du-lieu/ghi.md", 409, cot=[])
    r = hai.dua("_du-lieu/ghi.md", cot=[{"trang": "", "cot": kin[0]["cot"], "bo": False}])
    assert r["duong"] in viec_khach.doc_duoc(hai.khach, V)


def test_sang_tro_ly_trong_nha_thi_giu_nguyen_moi_cot(hai):
    b = hai.k.goi("POST", "/api/tro-ly", ten="Kế toán " + kho.ma_moi()[:4])["ma"]
    r = hai.dua(toi=b, viec_moi="Công nợ", cot=[])
    assert o_trong(thu_muc.nha(b) / "cong-viec" / r["duong"])[2] == BANG[2]


def test_ben_kia_da_co_tep_trung_ten_thi_hoi_thay_hay_giu(hai):
    excel(hai.o_khach / V / "_du-lieu/Bảng giá.xlsx", ("Món", "Giá bán"), ("Áo cũ", 1000))
    (hai.o_khach / V / "QUY-DINH.md").write_text("# Bán hàng\n", "utf-8")
    than = {"viec_moi": None, "viec": V}
    assert hai.dua(**than) == {"trung": "Bảng giá.xlsx"}
    assert o_trong(hai.o_khach / V / "_du-lieu/Bảng giá.xlsx")[1] == ("Áo cũ", 1000)
    assert hai.dua(**than, thay=True)["duong"] == f"{V}/_du-lieu/Bảng giá.xlsx"
    assert len(list((hai.o_khach / V / "_du-lieu").glob("*.xlsx"))) == 1
    assert "đã có tệp này" in hai.dua(ma=409, **than)["loi"]


# ---------- bản gốc đổi ----------
def test_ban_goc_doi_thi_hai_ben_thay_dong_bao_va_ban_moi_van_bo_dung_cot_cu(hai):
    den = hai.dua()["duong"]
    assert not hai.bao() and not hai.bao(hai.khach)
    excel(hai.o_nha / GOC, *BANG, ("Áo khoác", 200000, 520000))
    assert o_trong(hai.o_khach / den)[2][1] == 250000 and len(o_trong(hai.o_khach / den)) == 4, "không tự chép"
    [o_nha], [o_khach] = hai.bao(), hai.bao(hai.khach, V)
    assert (o_nha["den"], o_nha["ben"], o_khach["den"], o_khach["ben"]) == (False, hai.ten_khach, True, hai.ten_nha)
    assert hai.bao(duong="_du-lieu") and not hai.bao(duong="_du-an")
    assert hai.goi("POST", f"/{o_nha['ma']}/lai", b=hai.khach) == {"ben": hai.ten_khach}
    assert o_trong(hai.o_khach / den)[1] == ("Món", "Giá bán") and o_trong(hai.o_khach / den)[-1] == ("Áo khoác", 520000)
    assert not hai.bao() and not hai.bao(hai.khach) and den in viec_khach.doc_duoc(hai.khach, V)
    ban = hai.k.http.get("/api/tep/ban", params={"duong": den}, headers={"X-Bo-Nao": hai.khach}).json()
    hai.k.http.post(f"/api/tep/ban/{ban[0]['ma']}/lay-lai", json={"duong": den}, headers={"X-Bo-Nao": hai.khach}).raise_for_status()
    assert len(o_trong(hai.o_khach / den)) == 4, "bản cũ lấy lại được"


def test_ban_moi_co_cot_moi_thi_hoi_ke_ca_cot_may_khong_thay_kin(hai):
    den = hai.dua()["duong"]
    excel(hai.o_nha / GOC, ("Món", "GN", "Giá vốn mới", "Giá bán"), ("Áo thun polo", 98700, 99000, 250000))  # Giá nhập đổi tên thành GN: máy không nhận ra
    ma = hai.bao()[0]["ma"]
    r = hai.goi("POST", f"/{ma}/lai")
    assert [(x["cot"], x["vi"]) for x in r["hoi"]] == [("GN", ""), ("Giá vốn mới", "gia_von")] and not r["sua_tay"]
    assert o_trong(hai.o_khach / den)[1] == ("Món", "Giá bán"), "chưa trả lời thì chưa thay"
    hai.goi("POST", f"/{ma}/lai", cot=[{"trang": "Sheet", "cot": c, "bo": True} for c in ("GN", "Giá vốn mới")])
    assert o_trong(hai.o_khach / den) == [("Món", "Giá bán"), ("Áo thun polo", 250000)]
    excel(hai.o_nha / GOC, ("Món", "Giá nhập", "GN", "Giá bán"), ("Áo thun polo", 1, 2, 260000))  # cột bỏ từ lần đầu trở lại
    assert "hoi" not in hai.goi("POST", f"/{ma}/lai") and o_trong(hai.o_khach / den)[1] == ("Áo thun polo", 260000)


def test_danh_sach_khach_them_dong_thi_van_bo_dung_cot(hai):
    dong = [("Khách hàng", "Địa chỉ giao", "Món hay mua"), ("Hạnh", "12 Lê Lợi", "Áo"), ("Lan", "7 Hàng Bông", "Quần")]
    excel(hai.o_nha / "_du-lieu/khach.xlsx", *dong)
    kin = hai.goi("GET", "?duong=_du-lieu/khach.xlsx")["kin"]
    assert [x["cot"] for x in kin] == ["Khách hàng", "Địa chỉ giao"]
    den = hai.dua("_du-lieu/khach.xlsx", cot=[{**x, "bo": True} for x in kin])["duong"]
    excel(hai.o_nha / "_du-lieu/khach.xlsx", *dong, ("Mai", "3 Hai Bà Trưng", "Váy"))
    assert "hoi" not in hai.goi("POST", f"/{hai.bao()[0]['ma']}/lai")
    assert o_trong(hai.o_khach / den) == [("Món hay mua",), ("Áo",), ("Quần",), ("Váy",)]


def test_ban_ben_kia_da_sua_tay_thi_noi_truoc_khi_thay(hai):
    den = hai.dua()["duong"]
    excel(hai.o_khach / den, ("Món", "Giá bán"), ("Áo thun polo", 240000))
    assert not hai.bao(), "bản gốc chưa đổi thì không nhắc"
    excel(hai.o_nha / GOC, *BANG[:3])
    ma = hai.bao()[0]["ma"]
    r = hai.goi("POST", f"/{ma}/lai")
    assert r["sua_tay"] and not r["hoi"] and o_trong(hai.o_khach / den)[1][1] == 240000
    excel(hai.o_khach / den, ("Món", "Giá bán"), ("Áo thun polo", 230000))  # sửa thêm sau khi hộp đã mở: phải nói lại
    assert hai.goi("POST", f"/{ma}/lai", biet_sua=r["sua_tay"])["sua_tay"] != r["sua_tay"]
    r = hai.goi("POST", f"/{ma}/lai")
    hai.goi("POST", f"/{ma}/lai", biet_sua=r["sua_tay"])
    assert o_trong(hai.o_khach / den)[2] == ("Áo thun polo", 250000)


def test_doi_ten_hai_ben_thi_van_theo_mat_ban_goc_thi_ben_nhan_biet(hai):
    den = hai.dua()["duong"]
    for b, d, ten in ((hai.nha, GOC, "Giá 2027.xlsx"), (hai.khach, den, "Giá.xlsx")):
        hai.k.http.post("/api/tep/doi-ten", json={"duong": d, "ten": ten}, headers={"X-Bo-Nao": b}).raise_for_status()
    excel(hai.o_nha / "_du-lieu/Giá 2027.xlsx", *BANG[:3])
    assert [x["ten"] for x in hai.bao() + hai.bao(hai.khach)] == ["Giá 2027.xlsx", "Giá.xlsx"]
    hai.goi("POST", f"/{hai.bao()[0]['ma']}/lai")
    assert len(o_trong(hai.o_khach / V / "_du-lieu/Giá.xlsx")) == 3
    (hai.o_nha / "_du-lieu/Giá 2027.xlsx").unlink()
    [x] = hai.bao(hai.khach)
    assert x["mat"] and not hai.bao()
    hai.goi("DELETE", f"/{x['ma']}")
    assert not hai.bao(hai.khach)


# ---------- ai được ----------
def test_chi_nguoi_vao_duoc_ca_hai_ben_moi_dua_va_thay_dong_bao(hai, nhi):
    ma_nhi = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    hai.k.goi("POST", f"/api/tro-ly/{hai.nha}/nguoi", nguoi=ma_nhi, vao=True)
    than = {"duong": GOC, "toi": hai.khach, "viec_moi": "Bán hàng"}
    assert hai.khach not in str(hai.goi("GET", f"?duong={GOC}", k=nhi))
    hai.goi("POST", "", 403, k=nhi, **than)
    hai.dua()
    excel(hai.o_nha / GOC, *BANG[:3])
    ma = hai.bao()[0]["ma"]
    assert not hai.bao(k=nhi)
    hai.goi("POST", f"/{ma}/lai", 404, k=nhi)
    hai.goi("DELETE", f"/{ma}", 404, k=nhi)
    hai.k.goi("POST", f"/api/tro-ly/{hai.khach}/nguoi", nguoi=ma_nhi, vao=True)
    assert len(hai.bao(k=nhi)) == 1
    (hai.o_nha / "_du-lieu/gia2.csv").write_text("Món,Giá nhập\nÁo,98700\n", "utf-8")
    giu = [{"trang": "csv", "cot": "Giá nhập", "bo": False}]
    assert "Chỉ người quản lý" in hai.goi("POST", "", 403, k=nhi, duong="_du-lieu/gia2.csv", toi=hai.khach, viec=V, cot=giu)["loi"]
    hai.goi("POST", "", k=nhi, duong="_du-lieu/gia2.csv", toi=hai.khach, viec=V, cot=[{**giu[0], "bo": True}])


def test_luot_cua_model_khong_co_cong_cu_nao_dua_sang():
    assert dua_sang not in mang.cong_cu().values()


# ---------- trên trang ----------
def sang(p, b: str) -> None:  # noqa: F811
    p.evaluate("(b) => localStorage.setItem('zero.bo_nao', b)", b)


def test_tren_trang_dua_sang_roi_bao_ban_goc_doi_o_hai_ben(hai, p):  # noqa: F811
    sang(p, hai.nha)
    p.goto("/#/tep")
    p.reload()
    p.get_by_role("button", name="Tuỳ chọn cho Bảng giá.xlsx").last.click()
    p.get_by_role("menuitem", name="Đưa sang trợ lý khác").click()
    d = p.get_by_role("dialog", name="Đưa Bảng giá.xlsx sang")
    expect(d.get_by_role("cell", name="Áo thun polo")).to_be_visible()
    d.get_by_role("radio", name=hai.ten_khach).check()
    expect(d.get_by_role("checkbox", name="Bỏ cột Giá nhập")).to_be_checked()
    expect(d.get_by_label("Tên việc mới")).to_have_value("Bán hàng")
    d.get_by_role("button", name="Đưa sang", exact=True).click()
    expect(p.get_by_text(f"Đã đưa Bảng giá.xlsx sang {hai.ten_khach}. Đã bỏ cột Giá nhập.")).to_be_visible()
    excel(hai.o_nha / GOC, ("Món", "Giá nhập", "Giá bán", "Tồn"), ("Áo thun polo", 98700, 260000, 5))
    p.reload()
    expect(p.get_by_text(f"Việc Bán hàng của {hai.ten_khach} đang dùng bản cũ của Bảng giá.xlsx.")).to_be_visible()
    sang(p, hai.khach)
    p.reload()
    p.goto("/#/tep/" + V + "/_du-lieu/Bảng giá.xlsx")
    p.get_by_role("button", name="Đưa bản mới của Bảng giá.xlsx").click()
    d = p.get_by_role("dialog", name="Đưa bản mới của Bảng giá.xlsx")
    expect(d.get_by_role("checkbox", name="Bỏ cột Tồn")).not_to_be_checked()
    d.get_by_role("button", name="Đưa bản mới").click()
    expect(p.get_by_role("cell", name="260.000")).to_be_visible()
    expect(p.get_by_text("Bản gốc đã đổi.")).to_have_count(0)
    assert o_trong(hai.o_khach / V / "_du-lieu/Bảng giá.xlsx")[0] == ("Món", "Giá bán", "Tồn")
