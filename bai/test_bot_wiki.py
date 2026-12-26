"""Bot khách chỉ nói điều người quản bot đã cho phép: mỗi ghi chú Wiki một dấu, mặc định tắt; phần thêm vào sau thì đợi; điều dặn Zero phải nói đúng chuyện khách hay hỏi."""
import asyncio
import json

import httpx
import pytest

from zero import ghi_chu, kho, tai_lieu
from zero.mang import bot_khach, cong_su, wiki

B = "/api/bot-khach"


@pytest.fixture
def tiem(tam, vao):
    """Mỗi bài một tiệm mới có một bot, bảng giá là tài liệu của bot."""
    ten = f"Chủ {kho.ma_moi()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Tiệm Mây")
    k = vao(ten)
    toi = k.goi("GET", "/api/toi")
    k.ma, k.bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"]
    k.goc = kho.thu_muc_tep(k.bo)
    k.cg = cong_su.them(k.bo, "Tư vấn", "Trả lời khách.", "Trả lời ngắn.")
    (k.goc / "gia.md").write_text("| Món | Giá |\n|---|---|\n| Cà phê sữa đá | 29.000đ |\n| Trà đào cam sả | 45.000đ |\n", "utf-8")
    tai_lieu.them(k.bo, k.cg, "gia.md")
    k.bot = k.goi("POST", B, ten="Bé Mây", chuyen_gia=k.cg, dat={"shop": "Tiệm Mây"})["ma"]
    return k


def viet(k, ten: str, chu: str) -> str:
    """Một trang Wiki viết từ bên ngoài, như Obsidian hay lệnh máy của Zero vừa lưu."""
    p = k.goc / "Wiki" / f"{ten}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(chu, "utf-8")
    ghi_chu._soat_luc.pop(k.bo, None)
    return f"Wiki/{ten}.md"


def trang(k, ten: str) -> dict:
    ghi_chu._soat_luc.pop(k.bo, None)
    return next(t for t in k.goi("GET", f"{B}/trang")["ds"] if t["ten"] == ten)


def cho(k, *ten: str) -> None:
    k.goi("PUT", f"{B}/trang", bat=[{"duong": t["duong"], "dau": t["dau"]} for t in (trang(k, x) for x in ten)])


def bot_thay(k, cau: str) -> str:
    """Mọi chữ tới tay model khi bot tự trả lời câu này, đo ở đúng đường của nút Thử bot."""
    ghi_chu._soat_luc.pop(k.bo, None)
    k.goi("POST", f"{B}/{k.bot}/thu", tin=[{"vai": "khach", "chu": cau}])
    ds = [json.loads(d)["vao"] for d in (kho.goc / "phien-gia" / "vao-khach").read_text("utf-8").splitlines()]
    return next(v for v in reversed(ds) if cau in v).split("# Các tin trước đó")[0]


def ghi_wiki(k, ten: str, *cac_y: str) -> dict:
    """Zero nạp một nguồn vào trang này."""
    return wiki.ghi_trang(k.bo, kho.ma_moi(), ten, "quy_dinh", [{"chu": c, "trich": c} for c in cac_y], "[nguon.txt](<nguon.txt>)", None, tu_dong=True)


# ---------- điều 1: mặc định không ----------
def test_trang_moi_thi_bot_khong_thay_cho_phep_roi_moi_thay(tiem):
    viet(tiem, "Giao hàng", "Giao trong 3 km phí 15.000 đ.\n")
    viet(tiem, "Hạt Robusta", "Robusta 86.000 đ, đặt 20 ký.\n")
    ghi_wiki(tiem, "Cold brew", "Cold brew ủ 60 g cà phê với 600 ml nước")
    cau = "Phí giao hàng, hạt Robusta, cold brew sao shop"
    assert not [x for x in ("15.000", "86.000", "600 ml") if x in bot_thay(tiem, cau)]
    assert not [t["ten"] for t in tiem.goi("GET", f"{B}/trang")["ds"] if t["bat"]]
    cho(tiem, "Giao hàng")
    vao = bot_thay(tiem, cau)
    assert "15.000" in vao and not [x for x in ("86.000", "600 ml") if x in vao]
    tiem.goi("PUT", f"{B}/trang", tat=["Wiki/Giao hàng.md"])
    assert "15.000" not in bot_thay(tiem, cau)


@pytest.mark.parametrize("them", ["zero", "ngoai", "gop"])
def test_trang_dang_bat_ma_co_them_chu_thi_phan_moi_doi_phan_cu_van_dung(tiem, them):
    viet(tiem, "Giao hàng", "- Giao trong 3 km phí 15.000 đ [^1]\n\n[^1]: Lời Tâm trong trò chuyện, ngày 01/12/2026: \"3 km phí 15.000\"\n")
    cho(tiem, "Giao hàng")
    if them == "zero":
        ghi_wiki(tiem, "Giao hàng", "Trả xe ôm 9.700 đ một chuyến giao hàng")
    elif them == "ngoai":
        viet(tiem, "Giao hàng", (tiem.goc / "Wiki/Giao hàng.md").read_text("utf-8") + "\nTrả xe ôm 9.700 đ một chuyến.\n")
    else:
        tu = viet(tiem, "Xe ôm", "- Trả xe ôm 9.700 đ một chuyến\n")
        wiki.xu_ly(tiem.bo, "gop", tu, "Wiki/Giao hàng.md")
    vao = bot_thay(tiem, "Giao hàng trong 3 km phí sao, xe ôm nào giao")
    assert "15.000" in vao and "9.700" not in vao
    t = trang(tiem, "Giao hàng")
    assert t["bat"] and len(t["moi"]) == 1 and "9.700" in t["moi"][0]
    tb = [x for x in tiem.goi("GET", "/api/bao")["ds"] if x["viec"] == "bot-khach/trang"]
    assert len(tb) == 1 and "Giao hàng có 1 dòng mới" in tb[0]["tieu_de"]
    cho(tiem, "Giao hàng")
    assert "9.700" in bot_thay(tiem, "Giao hàng trong 3 km phí sao, xe ôm nào giao") and not trang(tiem, "Giao hàng")["moi"]


def test_nguoi_quan_bot_tu_sua_thi_van_bat_con_phan_zero_them_van_doi(tiem):
    d = viet(tiem, "Giao hàng", "Giao trong 3 km phí 15.000 đ.\n")
    cho(tiem, "Giao hàng")
    ghi_wiki(tiem, "Giao hàng", "Trả xe ôm 9.700 đ một chuyến giao hàng")
    t = tiem.http.get("/api/tep/mo", params={"duong": d}).json()
    chu = (tiem.goc / d).read_text("utf-8").replace("15.000", "18.000") + "\nNgoài 6 km không giao.\n"
    tiem.http.put("/api/tep/chu", json={"duong": d, "chu": chu, "moc": t["moc"]}).raise_for_status()
    vao = bot_thay(tiem, "Giao hàng trong 3 km phí sao")
    assert "18.000" in vao and "Ngoài 6 km không giao" in vao and "9.700" not in vao and "15.000" not in vao
    assert [x for x in trang(tiem, "Giao hàng")["moi"] if "9.700" in x]


def test_doi_ten_hay_chuyen_cho_thi_ve_tat_trang_moi_mang_ten_cu_cung_tat(tiem):
    d = viet(tiem, "Giao hàng", "Giao trong 3 km phí 15.000 đ.\n")
    cho(tiem, "Giao hàng")
    tiem.http.post("/api/tep/doi-ten", json={"duong": d, "ten": "Phí giao"}).raise_for_status()
    assert not trang(tiem, "Phí giao")["bat"] and "15.000" not in bot_thay(tiem, "Phí giao sao")
    cho(tiem, "Phí giao")
    (tiem.goc / "Wiki/Phí giao.md").unlink()
    bot_thay(tiem, "Phí giao nữa sao")
    viet(tiem, "Phí giao", "Trả xe ôm 9.700 đ.\n")
    assert not trang(tiem, "Phí giao")["bat"]


def test_dong_bi_xoa_bi_gach_hay_dang_trai_nhau_thi_bot_thoi_noi(tiem):
    viet(tiem, "Giao hàng", "- Giao trong 3 km phí 15.000 đ [^1]\n- Giao tới 21 giờ mỗi tối [^1]\n- Giao cả Chủ nhật [^1]\n\n[^1]: Lời Tâm trong trò chuyện, ngày 01/12/2026: \"x\"\n")
    cho(tiem, "Giao hàng")
    hoi = "Giao hàng phí sao, giao tới mấy giờ, Chủ nhật có giao không"
    assert all(x in bot_thay(tiem, hoi) for x in ("15.000", "21 giờ", "Giao cả Chủ nhật"))
    r = wiki.ghi_trang(tiem.bo, kho.ma_moi(), "Giao hàng", "quy_dinh", [{"chu": "Giao trong 3 km phí 19.000 đ", "trich": "Giao trong 3 km phí 19.000 đ", "trai_voi": "Giao trong 3 km phí 15.000 đ"}], "[moi.txt](<moi.txt>)", None, tu_dong=True)
    assert r["trai"]
    vao = bot_thay(tiem, hoi)
    assert not [x for x in ("15.000", "19.000") if x in vao] and "Giao cả Chủ nhật" in vao
    p = tiem.goc / "Wiki/Giao hàng.md"
    viet(tiem, "Giao hàng", p.read_text("utf-8").replace("- Giao cả Chủ nhật", "- ~~Giao cả Chủ nhật~~").replace("- Giao tới 21 giờ mỗi tối [^1]\n", ""))
    vao = bot_thay(tiem, hoi)
    assert "Giao cả Chủ nhật" not in vao and "21 giờ mỗi" not in vao


def test_giao_ca_thu_muc_wiki_cho_chuyen_gia_thi_van_phai_cho_phep_tung_trang(tiem):
    viet(tiem, "Hạt Robusta", "Robusta 86.000 đ, đặt 20 ký.\n")
    viet(tiem, "Đậu xe", "Có bãi để xe hơi bên hông.\n")
    tai_lieu.them(tiem.bo, tiem.cg, "Wiki")
    assert "86.000" not in bot_thay(tiem, "Hạt Robusta giá sao, chỗ đậu xe ở đâu")
    tai_lieu.them(tiem.bo, tiem.cg, "Wiki/Đậu xe.md")
    assert "bãi để xe hơi" in bot_thay(tiem, "Hạt Robusta giá sao, đậu xe ở đâu")


# ---------- điều 2, 3: chỗ bật, ai được bật, gợi ý ----------
def test_dau_trang_ghi_chu_noi_bot_co_dung_khong_va_chi_nguoi_quan_bot_doi_duoc(tiem, tam, vao):
    d = viet(tiem, "Giao hàng", "Giao trong 3 km phí 15.000 đ.\n")
    ten = f"Bạn {kho.ma_moi()}"
    ban = tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Riêng")["ma"]
    tam.goi("POST", f"/api/bo-nao/{tiem.bo}/nguoi", nguoi=ban, vao=True)
    k = vao(ten)
    k.http.headers["X-Bo-Nao"] = tiem.bo
    assert tiem.goi("GET", f"/api/wiki/trang?ten={d}")["bot"]["bat"] is False
    b = k.goi("GET", f"/api/wiki/trang?ten={d}")["bot"]
    assert b["quan"] is False
    k.goi("PUT", f"{B}/trang", 403, bat=[{"duong": d, "dau": b["dau"]}])
    k.goi("GET", f"{B}/trang", 403)
    cho(tiem, "Giao hàng")
    k.http.put("/api/tep/chu", json={"duong": d, "chu": "Giao trong 3 km phí 15.000 đ.\nTrả xe ôm 9.700 đ.\n"}).raise_for_status()
    assert "9.700" not in bot_thay(tiem, "Giao trong 3 km phí sao")  # người không quản bot sửa thì cũng đợi
    viet(tiem, "../Ghi riêng", "Ngoài Wiki.\n")
    assert tiem.goi("GET", "/api/wiki/trang?ten=Ghi riêng.md")["bot"] is None
    tiem.goi("DELETE", f"{B}/{tiem.bot}")
    assert tiem.goi("GET", f"/api/wiki/trang?ten={d}")["bot"] is None


def test_trang_doi_dung_luc_dang_xem_thi_khong_cho_phep_nham_chu_chua_thay(tiem):
    viet(tiem, "Giao hàng", "Giao trong 3 km phí 15.000 đ.\n")
    viet(tiem, "Đậu xe", "Có bãi để xe hơi.\n")
    cu, xe = trang(tiem, "Giao hàng"), trang(tiem, "Đậu xe")
    viet(tiem, "Giao hàng", "Giao trong 3 km phí 15.000 đ.\nTrả xe ôm 9.700 đ.\n")
    r = tiem.goi("PUT", f"{B}/trang", 409, bat=[{"duong": t["duong"], "dau": t["dau"]} for t in (xe, cu)])
    assert "Giao hàng vừa đổi" in r["loi"] and not trang(tiem, "Đậu xe")["bat"]


def test_goi_y_trang_khach_hay_hoi_va_noi_vi_sao_nen_can_nhac_nhung_khong_tu_bat(tiem):
    cac = {"Giờ mở cửa": ("Mở 7 giờ tới 22 giờ, số 45 đường Lê Lợi.", True, ""), "Khuyến mãi tháng 12": ("Mua 2 tặng 1 từ 14 giờ.", True, ""), "Hạt Robusta": ("Sàng 18, 86.000 đ một ký, anh Lộc giao thứ Năm.", False, "giống giá mua"),
           "Cold brew cam": ("Ủ 60 g cà phê với 600 ml nước.", False, "giống công thức"), "Phụ cấp": ("Ca tối thêm 25.000 đ.", False, "giống chuyện nhân sự"), "Điện tháng 11": ("Hoá đơn điện 9.860.000 đ.", False, "giống tiền nhà"),
           "Giá mới": ("Từ 05/01/2099 cà phê sữa đá giá bán 31.000 đ.", False, "giá chưa tới ngày")}
    for ten, (chu, _, _) in cac.items():
        viet(tiem, ten, chu + "\n")
    ds = {t["ten"]: t for t in tiem.goi("GET", f"{B}/trang")["ds"]}
    assert {t: ds[t]["goi_y"] for t in cac if t != "Giá mới"} == {t: g for t, (_, g, _) in cac.items() if t != "Giá mới"}
    assert all(any(vi in n for n in ds[t]["nhac"]) if vi else not ds[t]["nhac"] for t, (_, _, vi) in cac.items())
    assert not any(t["bat"] for t in ds.values()) and ds["Giờ mở cửa"]["doan"].startswith("Mở 7 giờ")


def test_trang_da_cho_phep_thi_ve_mang_chu_chuyen_trong_nha_van_bi_bo(tiem):
    viet(tiem, "Trà đào", "- Trà đào ngâm từ sáng\n- Giá vốn trà đào 11.400 đ\n")
    cho(tiem, "Trà đào")
    vao = bot_thay(tiem, "Trà đào làm sao vậy shop")
    assert "ngâm từ sáng" in vao and "11.400" not in vao


# ---------- điều 4: câu soạn cho người duyệt ----------
def test_cau_soan_noi_ro_y_nao_lay_tu_trang_bot_chua_duoc_dung(tiem, monkeypatch):
    viet(tiem, "Tiệc", "Tiệc trà 85.000 đ một người, cọc 30%.\n")
    viet(tiem, "Đậu xe", "Có bãi để xe hơi bên hông.\n")
    cho(tiem, "Đậu xe")
    hoi = [{"hoi": "tiệc trà giá sao", "y": "giá tiệc", "dap": "tiệc trà 85.000đ một người", "nguon": "Tiệc: "}, {"hoi": "đậu xe ở đâu", "y": "đậu xe", "dap": "có bãi để xe hơi bên hông", "nguon": "Đậu xe: "}]

    def soan(khai: bool) -> list[dict]:
        async def model(vao, *_, **__):
            ma = lambda dau: vao.split(f"] {dau}")[0].rsplit("[", 1)[1] if khai else ""  # noqa: E731
            return {"tra_loi": "Dạ tiệc trà 85.000đ một người, có bãi để xe hơi bên hông ạ", "loai": "hoi", "goi_nguoi": "", "mon": [], "cau_hoi": [{**x, "nguon": ma(x["nguon"])} for x in hoi]}
        monkeypatch.setattr(bot_khach.dong_co, "hoi_json", model)
        return asyncio.run(bot_khach.soan(tiem.bo, bot_khach.lay(tiem.bo, tiem.bot), [{"vai": "khach", "chu": "tiệc trà giá sao, đậu xe ở đâu"}], ho=True, nguoi=tiem.ma))["nguon"]
    assert {x["ten"]: x.get("chua") for x in soan(True)} == {"Tiệc": 1, "Đậu xe": None}
    assert [(x["ten"], x["y"], x["chua"]) for x in soan(False)] == [("Tiệc", "số 85.000", 1)]  # model quên khai nguồn: con số chỉ có ở trang chưa cho phép vẫn được nhắc


def test_cau_nguoi_sua_tu_trang_chua_cho_phep_thi_doi_nguoi_cho_moi_thanh_dieu_da_hoc(tiem, dia_chi):
    kenh = tiem.goi("POST", "/api/khach/kenh", loai="web", o={"ten_mien": "tiem.vn", "loi_chao": "Dạ"})
    tiem.goi("PATCH", f"{B}/{tiem.bot}", kenh=[kenh["ma"]])

    def sua_roi_gui(cau: str, **nguon) -> dict:
        with httpx.Client(base_url=f"{dia_chi}/s/khung/{kenh['ngoai']}") as web:
            web.headers["X-Phien"] = web.post("/vao").json()["phien"]
            web.post("/tin", json={"chu": cau, "ma_tin": kho.ma_moi()}).raise_for_status()
        ma = kho.mot(tiem.bo, "SELECT ma FROM kh_cuoc ORDER BY rowid DESC LIMIT 1")["ma"]
        kho.sua(tiem.bo, "bk_bot", tiem.bot, che_do="soan")
        bot_khach.dat_nhap(tiem.bo, ma, "Dạ ủ lạnh với cam tươi ạ", bot=tiem.bot, kem={"thieu_y": [], "nguon": [{"y": "cách ủ", "loai": "wiki", "ten": "Cold brew", **nguon}]})
        tiem.goi("POST", f"/api/khach/cuoc/{ma}/gui", chu="Dạ cold brew bên em ủ chung với cam cho thơm ạ")
        kho.sua(tiem.bo, "bk_bot", tiem.bot, che_do="tat")
        return kho.mot(tiem.bo, "SELECT bat, vi_sao FROM bk_hoc WHERE hoi=?", cau)
    assert sua_roi_gui("Cold brew làm sao")["bat"] == 1
    assert sua_roi_gui("Cold brew ủ sao", chua=1) == {"bat": 0, "vi_sao": "có ý lấy từ Cold brew, bot chưa được dùng"}


# ---------- điều 5: điều đã dặn ----------
@pytest.mark.parametrize("loai, chu, thay", [
    ("kinh_doanh", "Hạt A 86.000 đ một ký, anh Lộc giao thứ Năm", False), ("kinh_doanh", "Hạt Robusta 86.000 đ", False), ("kinh_doanh", "gia nhap hat 86.000 d mot ky", False),
    ("kinh_doanh", "Cold brew cam ủ 60 g cà phê với 600 ml nước, 16 giờ", False), ("kinh_doanh", "Phụ cấp ca tối 25.000 đ từ tháng 1", False), ("kinh_doanh", "Hoá đơn điện tháng 11 là 9.860.000 đ", False),
    ("kinh_doanh", "Chuyển khoản cho Lộc trước thứ Năm", False), ("kinh_doanh", "Tuần này bán 1.240 ly", False), ("kinh_doanh", "Từ 05/01/2099 cà phê sữa đá lên 31.000 đ", False), ("kinh_doanh", "Chị Lan còn nợ 2 ly trà đào", False),
    ("kinh_doanh", "Pass wifi quầy là may2026", False), ("kinh_doanh", "Wi-Fi quầy khoá cf-2468-mk", False), ("kinh_doanh", "Wifi cho khách tên May, pass camon2026", True), ("kinh_doanh", "Đang tính mở chi nhánh hai ở quận 7", False), ("san_pham", "86.000 đ một ký, đặt tối thiểu 20 ký", False),
    ("kinh_doanh", "Tiệm mở 6 giờ 30 tới 22 giờ, Chủ nhật đóng lúc 21 giờ", True), ("kinh_doanh", "Giao hàng miễn phí trong 2 km với đơn từ 150.000 đ, xa hơn thu 20.000 đ", True), ("cua_hang", "Số 48 đường Nguyễn Văn Trỗi, 14 bàn trong nhà", True),
    ("kinh_doanh", "Trà đào cam sả cỡ lớn 52.000 đ", True), ("san_pham", "Món bán chạy, giá 39.000 đ", True), ("kinh_doanh", "Đặt bàn từ 8 người thì cọc 200.000 đ", True), ("kinh_doanh", "Có xuất hoá đơn điện tử", True), ("kinh_doanh", "mo cua 7 gio toi 22 gio", True)])
def test_dieu_da_dan_chi_toi_bot_khi_ro_la_chuyen_khach_hay_hoi(tiem, loai, chu, thay):
    tiem.goi("POST", "/api/tri-nho", loai=loai, chu=chu, ten="" if loai == "kinh_doanh" else "Mục A")
    assert (chu in bot_thay(tiem, f"Shop ơi {chu.split()[0]} {chu.split()[-1]} sao")) is thay


def test_dieu_da_dan_ma_bot_khong_tu_noi_thi_ban_cho_nguoi_duyet_van_co_kem_dau(tiem):
    for chu in ("Hạt A 86.000 đ một ký, anh Lộc giao thứ Năm", "Tiệm mở 7 giờ tới 22 giờ"):
        tiem.goi("POST", "/api/tri-nho", loai="kinh_doanh", chu=chu)
    assert {d["chu"][:5]: bool(d["bot"]) for d in bot_khach.nguon_them(tiem.bo, tiem.ma, "hạt A sao, mở mấy giờ") if d["loai"] == "nho"} == {"Hạt A": False, "Tiệm ": True}


def test_dieu_day_luc_tra_loi_khach_thi_toi_bot_zero_sua_lai_sau_do_thi_khong_con_la_loi_da_day(tiem):
    d = tiem.goi("POST", "/api/tri-nho", loai="kinh_doanh", chu="khắc tên lên ly: Được, đợi hai ngày")
    kho.them(tiem.bo, "bk_day", ma=d["ma"], nguoi=tiem.ma, cuoc="", y="khắc tên lên ly", dap="Được, đợi hai ngày", luc=kho.bay_gio())
    assert "đợi hai ngày" in bot_thay(tiem, "Khắc tên lên ly được không")
    from zero.mang import tri_nho
    tri_nho.thay(tiem.bo, tiem.ma, d["ma"], chu="Khắc tên lên ly: thợ Lộc lấy 9.700 đ một cái")
    assert "9.700" not in bot_thay(tiem, "Khắc tên lên ly nữa được không")


# ---------- điều 6: chọn đoạn, lời tự giới thiệu ----------
def test_tim_khong_bao_gio_tra_ve_doan_lien_quan_va_trang_ngan_thi_dua_ca_trang(tiem):
    viet(tiem, "Thẻ Mây", "- Tích 1 điểm cho mỗi 10.000 đ\n\n## Đổi điểm\n\n- 50 điểm đổi một bạc xỉu\n\n## Liên quan\n\n- [[Bảng giá bán]], [[Bánh Lò Nhỏ]]\n")
    viet(tiem, "Bảng giá bán", "Bạc xỉu 32.000 đ.\n")
    ghi_chu.dong_bo(tiem.bo, True)
    assert not [d for d in ghi_chu.tim(tiem.bo, "thẻ Mây dùng sao", 9) if d["goc"].startswith("Liên quan")]
    d = next(d for d in bot_khach.nguon_them(tiem.bo, tiem.ma, "Thẻ Mây dùng sao shop") if d["loai"] == "wiki" and d["ten"] == "Thẻ Mây")
    assert "Tích 1 điểm" in d["chu"] and "50 điểm đổi" in d["chu"] and "Bánh Lò Nhỏ" not in d["chu"]


@pytest.mark.parametrize("loi, bo_qua", [("Là Trang bên công ty Sao Việt", True), ("Mình là Trang bên công ty Sao Việt", True), ("Em tên Quân, bên Hoa Mai", True), ("Là bên mình có giao không", False), ("Tên bánh này là gì?", False), ("Anh là Bình, giao giúp anh 2 ly", False)])
def test_o_zero_chua_biet_khong_hoi_loi_khach_tu_gioi_thieu(loi, bo_qua):
    kq = {"cau_hoi": [{"hoi": loi, "dap": "", "y": ""}, {"hoi": "có phòng họp không", "dap": "", "y": "phòng họp"}]}
    sot = bot_khach._con_sot(kq, [{"chu": loi}], "Dạ em chào mình ạ", True)
    assert (loi in sot) is not bo_qua and "có phòng họp không" in sot
