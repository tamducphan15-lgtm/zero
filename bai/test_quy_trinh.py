"""Quy trình nhiều bước: chạy đúng thứ tự, bước kiểm trượt thì làm lại, bước duyệt đợi người, tắt máy thì làm tiếp, không gửi hai lần."""
import json
import time

import pytest

from test_theo_lich import GUI_THU, DongHo
from zero import dong_co, kho, luot, theo_lich
from zero.mang import cong_su, quy_trinh


@pytest.fixture
def gio(tam, monkeypatch):
    g = DongHo(tam)
    monkeypatch.setattr(theo_lich, "dong_ho", lambda: g.nay)
    yield g
    for v in tam.goi("GET", "/api/viec"):
        tam.goi("DELETE", f"/api/viec/{v['ma']}")
    kho.ghi(g.bo_nao(), "DELETE FROM quy_trinh")


def lam(ten: str, giao: str = "", **them) -> dict:
    return {"ten": ten, "loai": "lam", "giao": giao or f"noi {ten} đây", **them}


def kiem(*tieu_chi: str) -> dict:
    return {"ten": "Kiểm", "loai": "kiem", "can_co": list(tieu_chi)}


DUYET = {"ten": "Anh duyệt", "loai": "duyet", "giao": "Bài được chưa?"}


def chay(tam, *buoc, dau_vao: str = "Bài về áo thun") -> str:
    """Lập rồi chạy ngay, trả mã việc."""
    q = tam.goi("POST", "/api/quy-trinh", ten=f"Ra bài {time.monotonic_ns()}", mo_ta="Viết bài bán hàng", buoc=list(buoc))
    return tam.goi("POST", f"/api/quy-trinh/{q['ma']}/chay", dau_vao=dau_vao)["viec"]


def cho(gio, viec: str, *trang_thai: str) -> list[dict]:
    """Đợi lần chạy tới một trạng thái, trả các bước của nó."""
    for _ in range(2000):
        c = kho.mot(gio.bo_nao(), "SELECT * FROM lan_chay WHERE viec=? ORDER BY rowid DESC LIMIT 1", viec)
        if c and c["trang_thai"] in (trang_thai or ("xong",)):
            return quy_trinh.cac_buoc(gio.bo_nao(), c["ma"])
        time.sleep(0.02)
    raise AssertionError(f"chờ mãi: {c} {c and quy_trinh.cac_buoc(gio.bo_nao(), c['ma'])}")


def vao_cua(gio, b: dict) -> str:
    """Đúng những gì Claude nhận ở lần chạy gần nhất của bước này."""
    phien = kho.mot(gio.bo_nao(), "SELECT phien FROM hoi_thoai WHERE ma=?", b["hoi_thoai"])["phien"]
    return (kho.goc / "phien-gia" / phien).read_text("utf-8")


# ---------- lập ----------
def test_lap_bang_loi_trong_chat_roi_xem_lai(tam, gio):
    t = tam.hoi("zero lap_quy_trinh " + json.dumps({"ten": "Ra bài mới", "buoc": [lam("Tìm ý"), lam("Viết"), kiem("đúng chính tả"), DUYET]}, ensure_ascii=False))
    assert "1. [Làm] Tìm ý" in t["chu"] and "3. [Kiểm] Kiểm (cần có: đúng chính tả)" in t["chu"] and "4. [Duyệt] Anh duyệt" in t["chu"] and t["buoc"][0]["nhan"] == "Lập quy trình: Ra bài mới"
    q, = tam.goi("GET", "/api/quy-trinh")
    assert [b["loai"] for b in q["buoc"]] == ["lam", "lam", "kiem", "duyet"] and q["trang_thai"] == "dung" and q["so_lan"] == 0
    assert t["mang"]["quy_trinh"] == [{"ma": q["ma"], "ten": "Ra bài mới", "sua": False}]  # dưới câu trả lời có lối mở và chạy
    assert "Ra bài mới" in tam.hoi("loi dan")["chu"] and q["ma"] in tam.hoi("zero xem_quy_trinh {}")["chu"]
    assert "Đã có quy trình tên" in tam.goi("POST", "/api/quy-trinh", ma=409, ten="ra bai moi", buoc=[lam("x")])["loi"]


@pytest.mark.parametrize("buoc,loi", [([], "từ 1 tới 20"), ([{"ten": "x", "loai": "lam"}], "chưa có lời giao"), ([lam("a"), {"ten": "k", "loai": "kiem"}], "ít nhất một tiêu chí"),
                                      ([kiem("x")], "chưa có bước làm nào"), ([lam("a", chuyen_gia="Luật sư")], "không có chuyên gia Luật sư")])
def test_buoc_sai_thi_noi_ro_sai_gi(tam, buoc, loi):
    assert loi in tam.goi("POST", "/api/quy-trinh", ma=400, ten="Sai", buoc=buoc)["loi"]


def test_nguoi_khac_bo_nao_khong_thay_khong_chay(tam, nhi, gio):
    ma = tam.goi("POST", "/api/quy-trinh", ten="Riêng", buoc=[lam("a")])["ma"]
    assert nhi.goi("GET", "/api/quy-trinh") == []
    for cach, duong in (("POST", "/chay"), ("GET", "/xuat"), ("DELETE", "")):
        nhi.goi(cach, f"/api/quy-trinh/{ma}{duong}", ma=404)


# ---------- chạy ----------
def test_buoc_sau_thay_loi_giao_goc_va_phieu_cua_buoc_truoc(tam, gio):
    ma = chay(tam, lam("Tìm ý", "noi Ý một: áo mát"), lam("Viết", "nhac lai", can_co=["có giá"]))
    a, b = cho(gio, ma)
    v = vao_cua(gio, b)
    assert "Viết bài bán hàng" in v and "Bài về áo thun" in v and "## Bước 1: Tìm ý\nÝ một: áo mát" in v and "- có giá" in v and "Bài về áo thun" in vao_cua(gio, a)
    bao = next(x for x in tam.goi("GET", "/api/bao")["ds"] if x["viec"] == ma)
    assert bao["loai"] == "ket_qua" and bao["hoi_thoai"] == ""  # bấm chuông là mở trang Việc, nơi thấy đủ các bước
    assert a["hoi_thoai"] not in {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}


def test_hai_buoc_khong_doi_nhau_thi_chay_cung_luc(tam, gio):
    ma = chay(tam, lam("A", "ngu"), lam("B", "ngu", cung=True), lam("C", "nhac lai"))
    for _ in range(300):
        dang = [l for l in luot.dang_chay.values() if l.lan and l.chu]
        if len(dang) == 2:
            break
        time.sleep(0.02)
    assert len(dang) == 2
    assert [b["trang_thai"] for b in cho(gio, ma, "dang")] == ["dang", "dang", "cho"]
    tam.goi("POST", f"/api/tin/{dang[0].ma}/dung")  # Dừng một bước là dừng cả lần chạy
    assert [b["trang_thai"] for b in cho(gio, ma, "dung")] == ["dung", "dung", "cho"]


def test_kiem_truot_thi_buoc_truoc_lam_lai_kem_ly_do(tam, gio):
    ma = chay(tam, lam("Viết", "sua Bài không giá | Bài có giá 120.000đ"), kiem("có chữ 120.000đ"), lam("Đăng", "noi xong"))
    b = cho(gio, ma)
    assert [x["trang_thai"] for x in b] == ["xong"] * 3 and b[1]["so_lan"] == 1 and b[0]["chu"] == "Bài có giá 120.000đ"
    v = vao_cua(gio, b[0])
    assert "có chữ 120.000đ: không thấy 120.000đ" in v and "Bài không giá" in v


def test_truot_qua_hai_lan_thi_hoi_nguoi_roi_di_tiep_theo_loi_nguoi(tam, gio):
    ma = chay(tam, lam("Viết", "noi thiếu giá"), kiem("có chữ 99k"), lam("Đăng", "noi đã soạn"))
    b = cho(gio, ma, "cho_nguoi")
    assert b[1]["trang_thai"] == "hoi" and "Đã làm lại 2 lần" in b[1]["loi"] and b[2]["trang_thai"] == "cho"
    assert next(x for x in tam.goi("GET", "/api/bao")["ds"] if x["viec"] == ma)["loai"] == "can_quyet"
    tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", viec="sua", chu="nhớ ghi 99k")
    b = cho(gio, ma, "cho_nguoi")
    assert "Tâm đã dặn thêm cho bước này\n- nhớ ghi 99k" in vao_cua(gio, b[0])
    tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", viec="nhan")
    assert [x["trang_thai"] for x in cho(gio, ma)] == ["xong"] * 3
    assert "đã có người quyết" in tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", ma=409, viec="nhan")["loi"]


def test_nguoi_kiem_bo_sot_tieu_chi_thi_khong_coi_la_dat(tam, gio):
    b = cho(gio, chay(tam, lam("Viết"), kiem("có chữ Viết", "bỏ chấm")), "cho_nguoi")
    assert "không chấm đủ" in b[1]["loi"]


@pytest.mark.parametrize("chu,ra", [("1. ĐẠT: ở tệp a\n2. ĐẠT", (True, False, [])), ("**1. CHƯA ĐẠT**: thiếu giá\n2. đạt: rồi", (False, False, [(1, "thiếu giá")])),
                                    ("Tôi thấy ổn.", (False, True, [])), ("1) KHÔNG ĐẠT: x\n2. ĐẠT", (False, False, [(1, "x")]))])
def test_doc_loi_cham(chu, ra):
    assert quy_trinh.doc_cham(chu, 2) == ra


def test_duyet_nhan_sua_lai_dung(tam, nhi, gio):
    ma = chay(tam, lam("Viết", "sua Bản đầu | Bản sửa"), DUYET, lam("Soạn bản đăng", "nhac lai"))
    b = cho(gio, ma, "cho_nguoi")
    assert b[1]["loi"] == "Bài được chưa?" and not luot.dang_chay
    nhi.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", ma=404, viec="nhan")
    assert "Chưa viết cần sửa gì" not in b[1]["loi"]
    tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", viec="sua", chu="ngắn lại")
    b = cho(gio, ma, "cho_nguoi")
    assert b[0]["chu"] == "Bản sửa" and "ngắn lại" in vao_cua(gio, b[0])
    tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", viec="nhan", chu="thêm số điện thoại")
    b = cho(gio, ma)
    assert "Dặn thêm: thêm số điện thoại" in vao_cua(gio, b[2])
    ma = chay(tam, lam("Viết"), DUYET, lam("Đăng"))
    b = cho(gio, ma, "cho_nguoi")
    tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", viec="dung")
    assert [x["trang_thai"] for x in cho(gio, ma, "dung")] == ["xong", "dung", "cho"]


def test_model_truc_trac_thi_lam_lai_dung_buoc_do_sau_muoi_phut(tam, gio):
    ma = chay(tam, lam("Tìm ý"), lam("Viết", "hong lan dau"))
    cho(gio, ma, "cho_lai")
    gio.toi("2031-03-03T06:10:00")
    a, b = cho(gio, ma)
    assert "Lần này được" in b["chu"]
    assert kho.mot(gio.bo_nao(), "SELECT count(*) n FROM tin WHERE hoi_thoai=? AND vai='zero'", a["hoi_thoai"])["n"] == 1  # bước đã xong thì không chạy lại


# ---------- gửi ra ngoài ----------
def test_buoc_gui_thi_hien_the_va_dem_nam_lan_nhu_viec_thuong(tam, gio):
    q = tam.goi("POST", "/api/quy-trinh", ten="Gửi thư", buoc=[lam("Soạn"), lam("Gửi", GUI_THU % "chào")])
    v = gio.dat("", {"kieu": "ngay", "gio": "07:00"}, quy_trinh=q["ma"])
    assert v["ten_quy_trinh"] == "Gửi thư" and v["loi_giao"] == "Chạy trọn quy trình."
    for i in (1, 2):
        tam.goi("POST", f"/api/viec/{v['ma']}/chay")
        tam.goi("POST", f"/api/the/{gio.cho_the(v['ma'])['ma']}", dong_y=True)
        assert "đã chạy mcp__thu__send_email" in cho(gio, v["ma"])[1]["chu"] and gio.cho(v["ma"], i, "xong")["bam_lien"] == i


def test_the_bam_muon_thi_quy_trinh_doi_roi_di_tiep(tam, gio, monkeypatch):
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    ma = chay(tam, lam("Gửi", GUI_THU % "chào"), lam("Báo", "noi báo xong"))
    b = cho(gio, ma, "cho_nguoi")
    assert b[0]["trang_thai"] == "hoi" and "Đang đợi bấm thẻ" in b[0]["loi"] and b[1]["trang_thai"] == "cho"
    the = kho.mot(gio.bo_nao(), "SELECT ma FROM the WHERE hoi_thoai=?", b[0]["hoi_thoai"])["ma"]
    tam.goi("POST", f"/api/the/{the}", dong_y=True)
    assert [x["trang_thai"] for x in cho(gio, ma)] == ["xong", "xong"]
    ma = chay(tam, lam("Gửi", GUI_THU % "chào nữa"), lam("Báo", "noi báo xong"))
    b = cho(gio, ma, "cho_nguoi")
    tam.goi("POST", f"/api/the/{kho.mot(gio.bo_nao(), 'SELECT ma FROM the WHERE hoi_thoai=?', b[0]['hoi_thoai'])['ma']}", dong_y=False)
    assert "bấm Không" in cho(gio, ma, "cho_nguoi")[0]["loi"]


@pytest.mark.parametrize("cac_buoc,the,ket", [([], None, "xong"), ([{"ten": "Write", "trang_thai": "xong"}], None, "xong"), ([{"ten": "mcp__thu__send_email", "trang_thai": "xong"}], None, "hoi"),
                                              ([{"ten": "mcp__thu__send_email", "trang_thai": "dang"}], None, "hoi"), ([{"ten": "mcp__thu__send_email", "trang_thai": "dang"}], "het_han", "xong")])
def test_tat_may_giua_buoc_hai_thi_lam_tiep_tu_do_va_khong_gui_hai_lan(tam, gio, cac_buoc, the, ket):
    bo, dem = gio.bo_nao(), kho.goc / "phien-gia"
    ma = chay(tam, lam("Tìm ý"), DUYET, lam("Làm", "noi làm nốt"), lam("Cuối"))
    lan = kho.mot(bo, "SELECT ma FROM lan_chay WHERE viec=?", ma) or cho(gio, ma, "cho_nguoi") and kho.mot(bo, "SELECT ma FROM lan_chay WHERE viec=?", ma)
    b = cho(gio, ma, "cho_nguoi")
    # dựng đúng cảnh Zero vừa bị rút điện lúc bước ba đang chạy
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    kho.them(bo, "tin", ma="n" + ma, hoi_thoai=ht, vai="nguoi", chu="noi làm nốt", trang_thai="xong", luc=kho.bay_gio(), lan=lan["ma"])
    kho.them(bo, "tin", ma="z" + ma, hoi_thoai=ht, vai="zero", trang_thai="dang", luc=kho.bay_gio(), tra_loi_cho="n" + ma, lan=lan["ma"],
             cac_buoc=json.dumps([{"ma": "b1", "nhan": "thu: send email", "tham_so": {}, "ket_qua": "", **x} for x in cac_buoc]))
    if the:
        kho.them(bo, "the", ma="t" + ma, tin="z" + ma, hoi_thoai=ht, nhan="x", cong_cu="x", tham_so="{}", trang_thai=the, luc="2020-01-01", lan=lan["ma"], buoc="b1")
    kho.sua(bo, "qt_buoc", b[1]["ma"], trang_thai="xong")
    kho.sua(bo, "qt_buoc", b[2]["ma"], trang_thai="dang", tin="z" + ma, hoi_thoai=ht)
    kho.sua(bo, "lan_chay", lan["ma"], trang_thai="dang")
    luot.don_sau_khi_tat()
    sau = cho(gio, ma, "xong" if ket == "xong" else "cho_nguoi")
    assert sau[2]["trang_thai"] == ket and sau[0]["tin"] == b[0]["tin"]
    if ket == "hoi":
        assert "để không gửi hai lần" in sau[2]["loi"] and sau[3]["trang_thai"] == "cho"
        tam.goi("POST", f"/api/quy-trinh/buoc/{sau[2]['ma']}", viec="nhan")
        assert cho(gio, ma)[3]["trang_thai"] == "xong"
    assert dem.exists()


# ---------- mang đi, mang về ----------
def test_mang_cong_thuc_sang_bo_nao_khac_kem_chuyen_gia_can_dung(tam, nhi, gio):
    kho.ghi(gio.bo_nao(), "DELETE FROM chuyen_gia")
    cong_su.them(gio.bo_nao(), "Viết bài", "Viết bài bán hàng", "Câu ngắn.")
    ma = tam.goi("POST", "/api/quy-trinh", ten="Ra bài", mo_ta="Bài tuần", buoc=[lam("Viết", chuyen_gia="viet bai"), kiem("có giá")])["ma"]
    goi_ = tam.goi("GET", f"/api/quy-trinh/{ma}/xuat")
    assert goi_["buoc"][0]["chuyen_gia"] == "Viết bài" and "nguoi" not in goi_
    q = nhi.goi("POST", "/api/quy-trinh/nhap", goi=goi_)
    assert q["chuyen_gia_moi"] == ["Viết bài"] and q["buoc"][0]["nguoi_lam"] == "Viết bài" and q["ten"] == "Ra bài"
    assert nhi.goi("POST", "/api/quy-trinh/nhap", goi=goi_)["ten"] == "Ra bài (2)"
    assert "không phải công thức" in nhi.goi("POST", "/api/quy-trinh/nhap", ma=400, goi={"a": 1})["loi"]



# ---------- giao việc nền từ chat ----------
def test_lam_giup_roi_bao_toi_thi_chay_ngay_va_tra_ve_dung_cuoc(tam, gio):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    t = tam.hoi('zero dat_viec {"ten": "Đếm kho", "loi_giao": "noi Còn 12 cái", "lich": {"kieu": "lam_ngay"}}', ht)
    assert "Đã giao việc" in t["chu"] and "chạy ở phía sau" in t["chu"]
    v = next(v for v in tam.goi("GET", "/api/viec") if v["ten"] == "Đếm kho")
    gio.cho(v["ma"], 1, "xong")
    cuoi = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]
    assert cuoi["vai"] == "zero" and cuoi["chu"] == "**Việc nền đã xong: Đếm kho**\n\nCòn 12 cái"
    assert "Còn 12 cái" in tam.hoi("nhac lai", ht)["chu"]  # câu sau trong cuộc đó biết kết quả
    v = next(x for x in tam.goi("GET", "/api/viec") if x["ma"] == v["ma"])
    assert not v["bat"] and v["lich_chu"] == "Làm ngay, chạy phía sau"


def test_dat_viec_cho_chuyen_gia_doi_nguoi_bang_ten(tam, gio):
    kho.ghi(gio.bo_nao(), "DELETE FROM chuyen_gia")
    for ten in ("Kế toán", "Viết bài"):
        cong_su.them(gio.bo_nao(), ten, "", "Vai " + ten)
    v = gio.dat("noi xong", {"kieu": "ngay", "gio": "07:00"}, chuyen_gia="ke toan")
    assert v["nguoi_lam"] == "Kế toán"
    assert "Viết bài làm" in tam.hoi(f'zero sua_viec {{"ma": "{v["ma"]}", "chuyen_gia": "viết bài"}}')["chu"]
    assert "Không có chuyên gia Luật sư" in tam.goi("PATCH", f"/api/viec/{v['ma']}", ma=400, chuyen_gia="Luật sư")["loi"]
    assert tam.goi("PATCH", f"/api/viec/{v['ma']}", chuyen_gia="")["nguoi_lam"] == "Zero"
