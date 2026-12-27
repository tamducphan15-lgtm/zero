"""Các bản của một câu: sửa câu hỏi hay bảo Zero trả lời lại thì bản cũ còn nguyên, lật qua lật lại được, và mọi nơi đọc cuộc chỉ thấy bản đang xem."""
import json
import re
import time

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import hoi_thoai, kho, luot, soat
from zero.mang import chi_phi, tri_nho, tro_chuyen


@pytest.fixture
def bo(tam):
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def tin(k, ht: str) -> list[dict]:
    return k.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]


def chu(k, ht: str) -> list[str]:
    return [t["chu"] for t in tin(k, ht)]


def xong(k, r: dict) -> dict:
    return k.nghe(r["tin_zero"]["ma"])[-1]["tin"]


def sua(k, ma: str, moi: str) -> dict:
    r = k.goi("POST", f"/api/tin/{ma}/hoi-lai", tra_tep=False, chu=moi)
    xong(k, r)
    return r


def lat(k, ma: str) -> None:
    k.goi("POST", f"/api/tin/{ma}/xem-ban")


@pytest.fixture
def ly(tam):
    """Cuộc có câu mở đầu, câu "20 gam" kèm một câu hỏi tiếp, rồi câu đó được sửa thành "25 gam". Đang xem bản hai."""
    ht, a = tam.gui("mở đầu chung")
    tam.nghe(a)
    tam.hoi("mỗi ly 20 gam", ht)
    tam.hoi("câu tiếp của bản một", ht)
    cu = tin(tam, ht)[2]["ma"]
    moi = sua(tam, cu, "mỗi ly 25 gam")["tin_nguoi"]["ma"]
    return ht, cu, moi


def test_lat_qua_lat_lai_moi_ban_keo_theo_phan_sau_cua_no(tam, ly):
    ht, cu, moi = ly
    dau = ["mở đầu chung", "Đã nhận: mở đầu chung"]
    mot, hai = [*dau, "mỗi ly 20 gam", "Đã nhận: mỗi ly 20 gam", "câu tiếp của bản một", "Đã nhận: câu tiếp của bản một"], [*dau, "mỗi ly 25 gam", "Đã nhận: mỗi ly 25 gam"]
    assert chu(tam, ht) == hai and [t["ban"] for t in tin(tam, ht)] == [[], [], [cu, moi], []]
    lat(tam, cu)
    assert chu(tam, ht) == mot and tin(tam, ht)[2]["ban"] == [cu, moi]
    lat(tam, cu)  # bấm hai lần liền cũng vậy
    assert chu(tam, ht) == mot
    lat(tam, moi)
    assert chu(tam, ht) == hai
    ba = sua(tam, moi, "mỗi ly 30 gam")["tin_nguoi"]["ma"]
    assert tin(tam, ht)[2]["ban"] == [cu, moi, ba]


def test_nhan_tiep_noi_vao_ban_dang_xem_va_dung_phien_cua_ban_do(tam, ly):
    ht, cu, moi = ly
    lat(tam, cu)
    nho = tam.hoi("nhac lai", ht)["chu"]  # phiên cũ nối tiếp được: nó nhớ đúng những gì bản này đã nói
    assert "mỗi ly 20 gam" in nho and "câu tiếp của bản một" in nho and "25 gam" not in nho and "Hội thoại trước đó" not in nho
    lat(tam, moi)
    nho = tam.hoi("nhac lai", ht)["chu"]
    assert "mỗi ly 25 gam" in nho and "mỗi ly 20 gam" not in nho and "câu tiếp" not in nho
    lat(tam, cu)
    assert chu(tam, ht)[-2:] == ["nhac lai", tin(tam, ht)[-1]["chu"]] and len(chu(tam, ht)) == 8


def test_mat_phien_thi_ke_lai_dung_ban_dang_xem(tam, bo, ly):
    ht, cu, _ = ly
    lat(tam, cu)
    kho.sua(bo, "hoi_thoai", ht, phien=None)
    ke = tam.hoi("vao", ht)["chu"]
    assert "Hội thoại trước đó" in ke and "mỗi ly 20 gam" in ke and "25 gam" not in ke


def test_moi_noi_doc_cuoc_chi_thay_ban_dang_xem(tam, bo, ly):
    ht, cu, moi = ly
    ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]

    def thay(co: str, khong: str) -> None:
        xuat = tam.http.get(f"/api/hoi-thoai/{ht}/xuat").text
        chia = json.dumps(tam.goi("POST", "/api/chia-se/xem-truoc", cuoc=ht), ensure_ascii=False)
        link = tam.goi("POST", "/api/chia-se", cuoc=ht)
        ngoai = tam.http.get(f"/s/{link['dia_chi']}/mo/noi-dung").text
        tam.goi("PATCH", f"/api/chia-se/{link['ma']}", bat=False)
        for noi in (xuat, ngoai, hoi_thoai.tim_cho_model(bo, ma, "", ht, "")):
            assert co in noi and khong not in noi
        assert json.loads(chia)["tin"] == len(tin(tam, ht))
        tim = lambda c: [h["ma"] for h in tam.http.get("/api/hoi-thoai", params={"tim": c}).json()]  # noqa: E731
        assert ht in tim(co) and ht not in tim(khong)
        assert co in hoi_thoai.tim_cho_model(bo, ma, co, "", "") and ht not in hoi_thoai.tim_cho_model(bo, ma, khong, "", "")
    thay("mỗi ly 25 gam", "mỗi ly 20 gam")
    lat(tam, cu)
    thay("mỗi ly 20 gam", "mỗi ly 25 gam")
    ds = tam.http.get("/api/hoi-thoai").json() + tam.http.get("/api/hoi-thoai", params={"kho": "cat"}).json() + tam.http.get("/api/hoi-thoai", params={"kho": "rac"}).json()
    assert [h["ma"] for h in ds].count(ht) == 1 and not {x["ma"] for x in kho.doc(bo, "SELECT ma FROM ban_cat")} & {h["ma"] for h in ds}


def test_dieu_da_nho_tu_cau_da_sua_thi_theo_ban_dang_xem(tam, bo):
    def nho(so: str) -> bool:
        """Sổ ghi ở nền, đợi nó một lát."""
        for _ in range(200):
            if (co := [d["chu"] for d in tam.goi("GET", "/api/tri-nho")["dieu"] if "hạt phin" in d["chu"]]) == [f"Mỗi ly hạt phin {so} gam"]:
                return True
            time.sleep(0.02)
        raise AssertionError(co)
    ht, a = tam.gui('Bên shop mình mỗi ly dùng 20 gam\nnhớ: {"chu": "Mỗi ly hạt phin 20 gam"}')
    tam.nghe(a)
    cu = tin(tam, ht)[0]["ma"]
    assert nho("20")
    moi = sua(tam, cu, 'Bên shop mình mỗi ly dùng 25 gam\nnhớ: {"chu": "Mỗi ly hạt phin 25 gam"}')["tin_nguoi"]["ma"]
    assert nho("25")
    lat(tam, cu)
    assert nho("20")
    lat(tam, moi)
    assert nho("25")
    for d in tam.goi("GET", "/api/tri-nho")["dieu"]:
        tam.goi("DELETE", f"/api/tri-nho/{d['ma']}")


def test_viec_lap_va_chi_phi(tam, bo):
    """Ba bản của một câu không thành ba lần làm cùng một việc; tiền của cả ba bản vẫn tính, vào đúng cuộc đó."""
    from zero import cach_lam
    ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    ht, a = tam.gui('goi Write {"file_path": "lap.txt", "content": "x"}')
    tam.nghe(a)
    for _ in range(2):
        sua(tam, tin(tam, ht)[0]["ma"], 'goi Write {"file_path": "lap.txt", "content": "x"}')
    assert sum(t["hoi"].startswith("goi Write") and "lap.txt" in t["hoi"] for t in cach_lam._viec_cua(bo, ma)) == 1
    assert [x["nguon"] for x in chi_phi._cac_luot(bo, "2000-01-01") if x["hoi_thoai"] == ht] == ["chat"] * 3


# ---------- trả lời lại ----------
def test_tra_loi_lai_mot_cu_bam_cau_hoi_giu_nguyen_cau_tra_loi_cu_thanh_ban_truoc(tam, bo):
    ht, a = tam.gui('gợi ý tên món. Bên shop mình chuộng tên thuần Việt\nnhớ: {"chu": "Shop chuộng tên món thuần Việt"}\nnhac lai')
    tam.nghe(a)
    while not (nho := tam.goi("GET", "/api/tri-nho")["dieu"]):  # sổ ghi ở nền
        time.sleep(0.02)
    hoc = tam.goi("GET", "/api/bai-hoc")
    assert tam.goi("GET", f"/api/tin/{a}/tra-loi-lai") == {"tep": [], "da_lam": []}
    r = tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False)
    moi = xong(tam, r)
    ds = tin(tam, ht)
    assert [t["vai"] for t in ds] == ["nguoi", "zero"] and ds[1]["ma"] == moi["ma"] and ds[1]["ban"] == [a, moi["ma"]] and not ds[0]["ban"]
    assert "gợi ý tên món" in moi["chu"] and "bấm Trả lời lại" not in moi["chu"]  # chưa làm gì thật thì hỏi lại đúng câu đó, không thêm lời nào
    assert a not in tri_nho._dang and tam.goi("GET", "/api/tri-nho")["dieu"] == nho and tam.goi("GET", "/api/bai-hoc") == hoc
    lat(tam, a)
    assert tin(tam, ht)[1]["ma"] == a
    for d in nho:
        tam.goi("DELETE", f"/api/tri-nho/{d['ma']}")


def test_lan_truoc_da_lam_that_thi_trang_phai_hoi_va_zero_duoc_dan_khong_lam_lai(tam, bo):
    goc = kho.thu_muc_tep(bo)
    (goc / "gia-ly.txt").write_text("bản đầu", "utf-8")
    ht, a = tam.gui('goi Write {"file_path": "gia-ly.txt", "content": "bản hai", "ghi_that": 1}'.replace('"gia-ly.txt"', json.dumps((goc / "gia-ly.txt").as_posix())))
    tam.nghe(a)
    x = tam.goi("GET", f"/api/tin/{a}/tra-loi-lai")
    assert x == {"tep": ["gia-ly.txt"], "da_lam": ["Ghi gia-ly.txt"]}
    r = tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False)
    xong(tam, r)
    vao = kho.mot(bo, "SELECT phien FROM hoi_thoai WHERE ma=?", ht)["phien"]
    assert "không làm lại việc nào" in (kho.goc / "phien-gia" / vao).read_text("utf-8")
    assert any(b["nhan"] == "Ghi gia-ly.txt" for b in soat._luot_xong(luot.vua_xong[r["tin_zero"]["ma"]]).truoc)  # người soát biết tệp đã ghi ở bản trước, không bắt lỗi oan câu "đã ghi"
    r = tam.goi("POST", f"/api/tin/{r['tin_zero']['ma']}/tra-loi-lai", tra_tep=True)  # lần hai này đã ghi đè, trả về bản nó thấy lúc đầu
    assert r["da_tra"] == ["gia-ly.txt"]
    xong(tam, r)


def test_dat_viec_cung_la_viec_da_lam(tam):
    ht, a = tam.gui('zero dat_viec {"ten": "Gọi kho", "loi_giao": "gọi kho", "kieu": "nhac", "lich": {"kieu": "mot_lan", "sau_phut": 600}}')
    tam.nghe(a)
    buoc = tin(tam, ht)[1]["buoc"]
    da = tam.goi("GET", f"/api/tin/{a}/tra-loi-lai")
    assert da["tep"] == [] and (da["da_lam"] == [buoc[0]["nhan"]] if buoc[0]["trang_thai"] == "xong" else buoc)


def test_tra_loi_lai_bi_loi_thi_thu_lai_van_o_dung_hang_ban(tam):
    ht, a = tam.gui("noi bản tốt")
    tam.nghe(a)
    cau = tin(tam, ht)[0]["ma"]
    sua(tam, cau, "het luot")
    ds = tin(tam, ht)
    assert ds[1]["trang_thai"] == "loi"
    r = tam.goi("POST", f"/api/tin/{ds[1]['ma']}/tra-loi-lai", tra_tep=False)
    xong(tam, r)
    hong = tin(tam, ht)[1]
    r = tam.goi("POST", f"/api/tin/{hong['ma']}/thu-lai")  # lượt hỏng chưa làm gì bị bỏ hẳn, câu thay nó đứng vào chỗ
    xong(tam, r)
    assert tin(tam, ht)[1]["ban"] == [ds[1]["ma"], r["tin_zero"]["ma"]]


def test_ban_long_nhau_mo_dung_cau_o_ban_da_cat_thi_cuoc_ve_dung_ban_do(tam, bo):
    ht, a = tam.gui("noi gốc")
    tam.nghe(a)
    cau = tin(tam, ht)[0]["ma"]
    b = xong(tam, tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False))["ma"]  # câu hỏi bản một có hai câu trả lời, đang xem câu thứ hai
    sua(tam, cau, "noi đã sửa")
    cho = kho.mot(bo, "SELECT hoi_thoai FROM tin WHERE ma=?", a)["hoi_thoai"]
    assert tam.goi("GET", f"/api/hoi-thoai/{cho}") == {"cuoc": ht, "tin": a}
    lat(tam, a)
    assert [t["ma"] for t in tin(tam, ht)] == [cau, a] and tin(tam, ht)[1]["ban"] == [a, b]
    lat(tam, tin(tam, ht)[0]["ban"][1])
    assert chu(tam, ht) == ["noi đã sửa", "đã sửa"]
    lat(tam, cau)
    assert [t["ma"] for t in tin(tam, ht)] == [cau, a]  # về lại đúng chỗ đã rời đi
    tam.goi("DELETE", f"/api/hoi-thoai/{ht}")
    tro_chuyen.xoa_han(bo, ht)
    assert not kho.doc(bo, "SELECT 1 FROM tin WHERE ma IN (?, ?, ?)", cau, a, b) and not kho.doc(bo, "SELECT 1 FROM ban WHERE nhom IN (?, ?)", cau, a) and not kho.doc(bo, "SELECT 1 FROM ban_cat WHERE cuoc=?", ht)


def test_dang_tra_loi_thi_khong_lat_va_nguoi_khac_khong_lat_duoc(tam, nhi, ly):
    ht, cu, _ = ly
    nhi.goi("POST", f"/api/tin/{cu}/xem-ban", ma=404)
    _, a = tam.gui("ngu", ht)
    while not luot.dang_chay[a].vao_viec:
        time.sleep(0.02)
    assert "còn đang trả lời" in tam.goi("POST", f"/api/tin/{cu}/xem-ban", ma=409)["loi"]
    tam.goi("POST", f"/api/tin/{a}/dung")
    lat(tam, cu)
    assert "ngu" not in chu(tam, ht)


def test_nhan_them_giua_chung_di_theo_sang_ban_moi(tam, tmp_path):
    moc = tmp_path / "moc.txt"
    ht, a = tam.gui(f"doi tep {moc.as_posix()}")
    while not luot.dang_chay[a].vao_viec:
        time.sleep(0.02)
    tam.goi("POST", f"/api/hoi-thoai/{ht}/noi", chu="Ghi cả giá sỉ")
    moc.write_text("x")
    tam.nghe(a)
    xong(tam, tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False))
    ds = tin(tam, ht)
    assert [t["vai"] for t in ds] == ["nguoi", "zero", "nguoi"] and ds[2]["chu"] == "Ghi cả giá sỉ" and ds[2]["noi"] == ds[1]["ma"]


def test_ban_nen_di_theo_ban_cua_no(tam, bo, ly):
    """Nén lúc đang xem bản hai, chỗ nén nằm trong bản hai: lật về bản một thì đọc nguyên văn, lật lại thì vẫn còn bản nén."""
    ht, cu, moi = ly
    tro_chuyen.dat_cuoc(bo, ht, gon="TÓM TẮT BẢN HAI", gon_so=kho.mot(bo, "SELECT so FROM tin WHERE ma=?", moi)["so"], gon_luc="x")
    lat(tam, cu)
    assert not tam.goi("GET", f"/api/hoi-thoai/{ht}")["gon"] and "TÓM TẮT" not in hoi_thoai.ke_lai(bo, ht)
    lat(tam, moi)
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["gon"]["chu"] == "TÓM TẮT BẢN HAI"


def test_so_cua_ban_cu_mo_duoc_nhu_truoc(tmp_path):
    """Sổ chưa có bảng `ban` nâng lên một bước, không động tới tin nào."""
    import sqlite3
    con = sqlite3.connect(tmp_path / "so.db")
    con.executescript(kho.NANG_SO[0] + """;INSERT INTO hoi_thoai(ma, nguoi, luc) VALUES('a','n','x');
        INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc) VALUES('t','a','nguoi','câu cũ','xong','x');""" + tro_chuyen.BANG[0] + tro_chuyen.BANG[1])
    assert con.execute("SELECT ma, chu FROM tin WHERE hoi_thoai='a'").fetchall() == [("t", "câu cũ")] and con.execute("SELECT count(*) FROM ban").fetchone() == (0,)


# ---------- trên trang ----------
def hoi(p, cau: str) -> None:  # noqa: F811
    so = p.locator(".tin.zero").count()
    p.locator(".soan textarea").fill(cau)
    p.keyboard.press("Enter")
    expect(p.locator(".tin.zero:not([aria-hidden])")).to_have_count(so + 1)
    expect(p.locator(".zero .tin-nut")).to_have_count(so + 1)


def sua_trang(p, moi: str) -> None:  # noqa: F811
    p.locator(".tin.nguoi").first.hover()
    p.get_by_role("button", name="Sửa và hỏi lại").first.click()
    p.get_by_role("textbox", name="Sửa câu này").fill(moi)
    p.keyboard.press("Enter")
    expect(p.locator(".tin.nguoi")).to_have_count(1)
    expect(p.locator(".zero .tin-nut")).to_have_count(1)


def test_sua_cau_roi_bam_mui_ten_la_thay_lai_ban_cu_tai_lai_trang_van_con(p):  # noqa: F811
    hoi(p, "noi 50 ly")
    hoi(p, "noi hao chừng hai ly")
    sua_trang(p, "noi 40 ly")
    hang = p.locator(".tin-ban")
    expect(hang).to_have_text("2/2")
    expect(p.get_by_role("button", name="Bản sau")).to_be_disabled()
    p.wait_for_timeout(400)  # cuộc vừa trượt lên chỗ mới xong đã
    cho = hang.bounding_box()
    p.get_by_role("button", name="Bản trước").click()
    expect(hang).to_have_text("1/2")
    expect(p.locator(".zero .van-ban")).to_have_text(["50 ly", "hao chừng hai ly"])
    assert abs(hang.bounding_box()["y"] - cho["y"]) < 2  # chỗ vừa bấm đứng yên dưới tay
    p.reload()
    expect(hang).to_have_text("1/2")
    expect(p.locator(".zero .van-ban")).to_have_text(["50 ly", "hao chừng hai ly"])
    p.get_by_role("button", name="Bản sau").focus()
    p.keyboard.press("Enter")
    expect(p.locator(".zero .van-ban")).to_have_text(["40 ly"])
    expect(p.get_by_role("button", name="Bản trước")).to_be_focused()  # bản cuối rồi thì con trỏ về nút còn bấm được


def test_nut_tra_loi_lai_chi_o_cau_cuoi_bam_mot_cai_la_co_ban_moi(p):  # noqa: F811
    hoi(p, "noi câu một")
    hoi(p, "noi câu hai")
    lai = p.get_by_role("button", name="Trả lời lại")
    expect(lai).to_have_count(1)
    lai.press("Enter")
    expect(p.locator(".zero .tin-ban")).to_have_text("2/2")
    expect(p.locator(".soan textarea")).to_be_focused()  # nút vừa bấm đi theo câu cũ: con trỏ về chỗ gõ câu kế
    expect(p.locator("dialog[open]")).to_have_count(0)
    expect(p.locator(".zero .van-ban")).to_have_text(["câu một", "câu hai"])
    expect(p.locator(".tin.nguoi")).to_have_count(2)


def test_lan_truoc_da_ghi_tep_thi_hoi_da_roi_moi_tra_loi_lai(p):  # noqa: F811
    hoi(p, 'goi Write {"file_path": "hoi-truoc.txt", "content": "x"}')
    p.get_by_role("button", name="Trả lời lại").click()
    d = p.get_by_role("dialog", name="Lần trước Zero đã làm việc thật")
    expect(d).to_contain_text("hoi-truoc.txt")
    p.wait_for_timeout(200)
    expect(p.locator(".tin-ban")).to_have_count(0)  # chưa bấm thì chưa làm gì
    d.get_by_role("button", name="Trả lời lại").or_(d.get_by_role("button", name="Giữ tệp, trả lời lại")).click()
    expect(p.locator(".zero .tin-ban")).to_have_text("2/2")


def test_chia_se_o_dau_cuoc_ten_cuoc_va_thanh_ben_cung_mot_hop_chua_bam_thi_chua_co_lien_ket(p, tam):  # noqa: F811
    hoi(p, "noi chuyện để chia sẻ")
    ma, tao = p.url.rsplit("/", 1)[1], []
    p.on("request", lambda r: tao.append(r.url) if r.method == "POST" and r.url.endswith("/api/chia-se") else None)
    hop = p.get_by_role("dialog", name="Chia sẻ cuộc trò chuyện")
    nut = p.get_by_role("button", name="Chia sẻ cuộc này")

    def tu_menu(ten: str) -> None:
        p.get_by_role("button", name=ten, exact=True).click()
        p.get_by_role("menuitem", name="Chia sẻ").click()
    p.locator(".cot-ht .dang-chon").hover()
    for mo in (nut.click, lambda: tu_menu("Tuỳ chọn cho cuộc này"), lambda: (p.locator(".cot-ht .dang-chon").hover(), p.locator(".cot-ht .dang-chon .ht-nut button").click(), p.get_by_role("menuitem", name="Chia sẻ").click())):
        mo()
        expect(hop.get_by_role("button", name="Tạo liên kết")).to_be_visible()
        p.keyboard.press("Escape")
        expect(hop).to_be_hidden()
    assert tao == [] and not [c for c in tam.goi("GET", "/api/chia-se")["ds"] if c["goc"] == ma]
    nut.click()
    hop.get_by_role("button", name="Tạo liên kết").click()
    expect(p.get_by_role("textbox", name="Liên kết")).to_be_visible()
    p.keyboard.press("Escape")
    p.wait_for_function("!history.state?.nac")  # hộp đóng xong hẳn rồi mới tải lại
    p.reload()
    p.get_by_role("button", name="Chia sẻ cuộc này, đang có liên kết mở").click()  # nút có chấm; mở ra thấy lại đúng liên kết đó
    hop.get_by_role("button", name="Tắt liên kết").click()
    p.keyboard.press("Escape")
    expect(p.get_by_role("button", name="Chia sẻ cuộc này", exact=True)).to_be_visible()
    assert [c["trang_thai"] for c in tam.goi("GET", "/api/chia-se")["ds"] if c["goc"] == ma] == ["tat"]


def test_dien_thoai_cham_ten_cuoc_ra_du_viec_cua_cuoc_do(p):  # noqa: F811
    hoi(p, "noi điện thoại")
    p.set_viewport_size({"width": 375, "height": 812})
    ten = p.locator(".dau .ten-nho button")
    ten.click()
    muc = p.locator(".tep-don > *")
    expect(muc).to_have_text(["Đổi tên", "Ghim lên đầu", re.compile("^Đánh dấu"), "Đưa vào dự án", "Chia sẻ", "Xuất ra tệp", "Cất đi", "Xoá"])
    p.wait_for_timeout(300)
    o = p.locator(".tep-don").bounding_box()
    assert all(x["height"] >= 44 for x in [m.bounding_box() for m in muc.all()]) and round(o["width"]) == 375 and round(o["y"] + o["height"]) == 812
    muc.first.click()
    dai = "Kế hoạch mở quán thứ hai ở Đà Lạt trước mùa mưa năm sau"
    p.get_by_role("textbox", name="Tên cuộc trò chuyện").fill(dai)
    p.keyboard.press("Enter")
    expect(ten).to_have_text(dai)
    expect(p.locator(".cot-ht .dang-chon .ht-ten")).to_have_text(dai)
    moi = p.get_by_role("button", name="Cuộc mới")
    assert moi.bounding_box()["x"] + moi.bounding_box()["width"] <= 375 and ten.locator("span").evaluate("(e) => e.scrollWidth > e.clientWidth")  # tên dài thì cắt, không đẩy nút


def test_qua_cuoc_khac_roi_ve_thi_dau_trang_van_dung_ten_cuoc(p, tam):  # noqa: F811
    a, b = (tam.gui(f"noi {x}")[0] for x in ("một", "hai"))
    for m, t in ((a, "Sổ kho"), (b, "Lịch ca")):
        tam.goi("PATCH", f"/api/hoi-thoai/{m}", ten=t)
        tam.goi("PATCH", f"/api/cuoc/{m}", da_doc=True)
    p.reload()
    ten = p.locator(".ten-cuoc")
    for m, t in ((a, "Sổ kho"), (b, "Lịch ca"), (a, "Sổ kho"), (b, "Lịch ca")):
        p.locator(f".cot-ht [data-ma='{m}'] > a").click()
        expect(p.locator(".tin.zero")).to_have_count(1)
        p.wait_for_load_state("networkidle")
        expect(ten).to_have_text(t)


def test_khung_hep_thi_ngay_va_tien_trong_bang_khong_gay_dong(p):  # noqa: F811
    bang = "| Tuần | Ngày | Số ly | Tiền mặt | Chuyển khoản | Tổng | Ghi chú |\n|---|---|---|---|---|---|---|\n" + "\n".join(f"| Tuần {i} | 0{i}/12 đến 1{i}/12 | 1.26{i} | 17.064.000 đ | 31.347.200 đ | 48.411.200 đ | đông khách cuối tuần, vắng đầu tuần |" for i in range(1, 4))
    hoi(p, "khoi " + json.dumps(bang, ensure_ascii=False))
    p.set_viewport_size({"width": 900, "height": 800})
    dong = p.locator(".zero tbody tr").first.locator("td").evaluate_all("(o) => o.map((x) => { const r = new Range(); r.selectNodeContents(x); return new Set([...r.getClientRects()].map((c) => Math.round(c.top))).size; })")
    assert dong[:6] == [1] * 6


def test_mo_thuc_don_bang_phim_thi_thay_vong_nhin_bang_chuot_thi_khong(p):  # noqa: F811
    hoi(p, "noi vòng nhìn")
    for nut in (p.get_by_role("button", name="Tuỳ chọn cho cuộc này"), p.get_by_role("button", name="Việc khác với câu này")):
        nut.click()
        assert not p.evaluate("document.activeElement.matches(':focus-visible')")
        p.keyboard.press("Escape")
        nut.focus()
        p.keyboard.press("Enter")
        expect(p.locator(":popover-open :focus-visible")).to_have_count(1)
        p.keyboard.press("Escape")
