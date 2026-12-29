"""Phiếu chốt sau khi nạp: mỗi chỗ lệch bấm một lần là Wiki, điều đã dặn, điều bot biết đổi cùng lúc, hoàn tác một lần. Chuyện riêng thì nói ai đang xem được, để sang bộ não riêng; câu trả lời đã từ chối kể thì bước cũng không hiện."""
import json
import time
import threading
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import ghi_chu, kho, kiem_khach, luot, tai_lieu
from zero.mang import bot_khach, cong_su, phieu_chot, wiki

P = "/api/phieu-chot"


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture
def nap(tam, nao):
    """Tiệm đang có một trang giờ mở cửa, một điều đã dặn, một tệp giao cho bot, rồi một tài liệu mới nói khác."""
    goc = kho.thu_muc_tep(nao)
    tep = [goc / x for x in ("Wiki/Giờ mở cửa.md", "Tài liệu/Thông tin tiệm.md", "gui-len/moi.md")]
    for f in tep:
        f.parent.mkdir(parents=True, exist_ok=True)
    tep[0].write_text("- Tiệm mở cửa Chủ nhật từ 6 giờ 30 tới 21 giờ[^1]\n- Có chỗ để xe trước cửa\n\n[^1]: Lời Tâm trong trò chuyện, ngày 01/12/2026: \"x\"\n", "utf-8")
    tep[1].write_text("# Tiệm\n\n## Giờ mở cửa\n- Tiệm mở cửa Chủ nhật từ 6 giờ 30 tới 21 giờ\n- Nghỉ mùng 1 Tết\n", "utf-8")
    tep[2].write_text("Tiệm mở cửa Chủ nhật từ 7 giờ tới 22 giờ", "utf-8")
    ghi_chu.dong_bo(nao, True)
    cg = cong_su.them(nao, f"Tư vấn {kho.ma_moi()}", "Trả lời khách.", "Ngắn gọn.")
    tai_lieu.them(nao, cg, "Tài liệu/Thông tin tiệm.md")
    bot = tam.goi("POST", "/api/bot-khach", ten="Bot giờ", chuyen_gia=cg, dat={"shop": "Tiệm"})["ma"]
    t = next(x for x in tam.goi("GET", "/api/bot-khach/trang")["ds"] if x["ten"] == "Giờ mở cửa")
    tam.goi("PUT", "/api/bot-khach/trang", bat=[{"duong": t["duong"], "dau": t["dau"]}])
    dan = tam.goi("POST", "/api/tri-nho", loai="cua_hang", ten="Tiệm", chu="Có hai tầng. Tiệm mở cửa Chủ nhật từ 6 giờ 30 tới 21 giờ")["ma"]
    tin = kho.ma_moi()
    y = "Tiệm mở cửa Chủ nhật từ 7 giờ tới 22 giờ"
    wiki.ghi_trang(nao, tin, "Giờ mở cửa", "quy_dinh", [{"chu": y, "trich": y}], "[moi.md](<gui-len/moi.md>)", None, tu_dong=True)
    yield {"tin": tin, "bot": bot, "dan": dan, "tep": tep, "biet": lambda: "\n".join([bot_khach.nguon(nao, bot_khach.lay(nao, bot), "")[0], *(d["chu"] for d in bot_khach.nguon_them(nao, "", "chủ nhật mấy giờ mở cửa", tra=False, bot=bot_khach.lay(nao, bot)))]),
           "nho": lambda: kho.mot(nao, "SELECT chu FROM dieu WHERE ma=?", dan)["chu"]}
    tam.goi("DELETE", f"/api/bot-khach/{bot}")
    kho.ghi(nao, "DELETE FROM dieu WHERE ma=?", dan)
    for f in tep:
        f.unlink(missing_ok=True)
    kho.ghi(nao, "DELETE FROM bk_trang")
    ghi_chu.dong_bo(nao, True)


def _dong(tam, tin):
    return [x for x in tam.goi("GET", f"{P}?tin={tin}")["dong"] if not x["dan"]]


def test_theo_ban_moi_thi_wiki_dieu_da_dan_dieu_bot_biet_doi_cung_luc_hoan_tac_mot_lan(tam, nap):
    truoc = [f.read_text("utf-8") for f in nap["tep"][:2]], nap["nho"](), nap["biet"]()
    assert "21 giờ" in truoc[2] and "22 giờ" not in truoc[2]
    x, = _dong(tam, nap["tin"])
    r = tam.goi("POST", P, tin=nap["tin"], khoa=x["khoa"], giu="moi")
    assert r["da_sua"] == ["Wiki", "điều đã dặn", "điều bot biết"]
    wiki_, tep_ = (f.read_text("utf-8") for f in nap["tep"][:2])
    assert "~~Tiệm mở cửa Chủ nhật từ 6 giờ 30 tới 21 giờ~~" in wiki_ and "không khớp nhau" not in wiki_
    assert "từ 7 giờ tới 22 giờ" in tep_ and "21 giờ" not in tep_ and "Nghỉ mùng 1" in tep_
    assert nap["nho"]() == "Có hai tầng. Tiệm mở cửa Chủ nhật từ 7 giờ tới 22 giờ"
    assert "22 giờ" in nap["biet"]() and "21 giờ" not in nap["biet"]()
    assert [d["da"] for d in _dong(tam, nap["tin"])] == ["moi"]  # mở lại trang vẫn thấy đã chốt gì
    tam.goi("POST", P, 409, tin=nap["tin"], khoa=x["khoa"], giu="cu")
    assert tam.http.post(P + "/hoan-tac", json={"ma": r["ma"]}).status_code == 200
    assert ([f.read_text("utf-8") for f in nap["tep"][:2]], nap["nho"](), nap["biet"]()) == truoc


def test_giu_ban_cu_thi_ban_moi_bi_gach_va_bot_van_noi_nhu_cu(tam, nap):
    x, = _dong(tam, nap["tin"])
    tam.goi("POST", P, tin=nap["tin"], khoa=x["khoa"], giu="cu")
    wiki_ = nap["tep"][0].read_text("utf-8")
    assert "~~Tiệm mở cửa Chủ nhật từ 7 giờ tới 22 giờ~~" in wiki_ and "không khớp nhau" not in wiki_
    assert "21 giờ" in nap["nho"]() and "21 giờ" in nap["biet"]() and "22 giờ" not in nap["biet"]()


def test_phieu_chot_nam_duoi_cau_tra_loi_bam_roi_hoan_tac(p, tam, nap, nao):  # noqa: F811
    ht, tin = tam.gui("nạp tệp mới")
    tam.nghe(tin)
    kho.ghi(nao, "UPDATE wiki_ban SET ma=? WHERE ma=?", tin, nap["tin"])
    vet = json.loads(kho.mot(nao, "SELECT vet FROM tin WHERE ma=?", tin)["vet"])
    kho.sua(nao, "tin", tin, vet=json.dumps(vet | {"mang": {**vet.get("mang", {}), "wiki": [{}]}}))
    p.goto(f"/#/tro-chuyen/{ht}")
    o = p.get_by_role("region", name="Chỗ cần chốt")
    expect(o).to_contain_text("chỗ khác với điều đang có")
    o.get_by_role("button", name="Theo bản mới").first.click()
    expect(o).to_contain_text("Đã sửa Wiki, điều đã dặn, điều bot biết.")
    assert "22 giờ" in nap["biet"]()
    o.get_by_role("button", name="Hoàn tác").first.click()
    expect(o.get_by_role("button", name="Theo bản mới").first).to_be_visible()
    assert "22 giờ" not in nap["biet"]()


def test_gia_doi_tu_mot_ngay_chua_toi_thi_bot_van_noi_gia_dang_ban(tam, nao):
    goc, tin = kho.thu_muc_tep(nao), kho.ma_moi()
    f = goc / "Wiki" / "Giá Muối Mây.md"
    f.parent.mkdir(exist_ok=True)
    f.write_text("- Giá Muối Mây cỡ vừa là 39.000 đ\n", "utf-8")
    dan = tam.goi("POST", "/api/tri-nho", loai="kinh_doanh", chu="Giá Muối Mây cỡ vừa là 39.000 đ")["ma"]
    ghi_chu.dong_bo(nao, True)
    y = "Giá Muối Mây cỡ vừa là 43.000 đ từ 05/01/2099"
    wiki.ghi_trang(nao, tin, "Giá Muối Mây", "gia_so_lieu", [{"chu": y, "trich": y, "trai_voi": "Giá Muối Mây cỡ vừa là 39.000 đ"}], "Lời Tâm", None)
    x, = _dong(tam, tin)
    assert x["sap"]
    assert tam.goi("POST", P, tin=tin, khoa=x["khoa"], giu="moi")["da_sua"] == ["Wiki"]
    chu = f.read_text("utf-8")
    assert "~~" not in chu and "không khớp" not in chu and "39.000" in kho.mot(nao, "SELECT chu FROM dieu WHERE ma=?", dan)["chu"]
    f.unlink()
    kho.ghi(nao, "DELETE FROM dieu WHERE ma=?", dan)
    ghi_chu.dong_bo(nao, True)


KIN = "- Chuyện này chưa nói cho cả đội biết\n- Anh Phong đòi 380 triệu, tiệm mới trả 310 triệu\n"


def test_chuyen_rieng_trong_bo_nao_co_nguoi_khac_thi_noi_ai_xem_duoc_va_de_sang_bo_nao_rieng(p, tam, nhi, nao):  # noqa: F811
    goc, ma_nhi = kho.thu_muc_tep(nao), kho.mot("", "SELECT ma FROM nguoi WHERE ten='Nhi'")["ma"]
    (goc / "gui-len").mkdir(exist_ok=True)
    (goc / "gui-len" / "sang quán.md").write_text(KIN, "utf-8")
    ht, tin = tam.gui("nạp giúp anh")
    tam.nghe(tin)
    wiki.ghi_trang(nao, tin, "Sang căn bên cạnh", "kien_thuc", [{"chu": d[2:], "trich": d[2:]} for d in KIN.splitlines()], "[sang quán.md](<gui-len/sang quán.md>)", None, trang_moi=True)
    vet = json.loads(kho.mot(nao, "SELECT vet FROM tin WHERE ma=?", tin)["vet"])
    kho.sua(nao, "tin", tin, vet=json.dumps(vet | {"mang": {**vet.get("mang", {}), "wiki": [{}]}}))
    assert not tam.goi("GET", f"{P}?tin={tin}")["ai"]  # một mình thì không có gì phải nhắc
    tam.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma_nhi, vao=True)
    try:
        toi = kho.mot("", "SELECT * FROM nguoi WHERE la_chu=1")
        assert "đang xem được bộ não này: Nhi" in phieu_chot.nhac_kin(nao, dict(toi), "Sang căn bên cạnh", "Wiki/Sang căn bên cạnh.md")
        assert nhi.http.post(P + "/de-rieng", json={"tin": tin, "duong": []}, headers={"x-bo-nao": nao}).status_code == 403
        p.goto(f"/#/tro-chuyen/{ht}")
        expect(p.get_by_text("Nhi đang xem được bộ não này.")).to_be_visible()
        p.get_by_role("button", name="Để ở bộ não riêng").click()
        expect(p.get_by_text("Đã để 1 ghi chú và 1 tệp đi kèm, cùng mọi bản trước, sang bộ não Chuyện riêng")).to_be_visible()
        assert not (goc / "Wiki" / "Sang căn bên cạnh.md").exists() and not (goc / "gui-len" / "sang quán.md").exists()
        rieng = kho.mot("", "SELECT ma FROM bo_nao WHERE ten='Chuyện riêng'")["ma"]
        assert "380 triệu" in (kho.thu_muc_tep(rieng) / "Wiki" / "Sang căn bên cạnh.md").read_text("utf-8")
        assert [h["nguoi"] for h in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=?", rieng)] == [toi["ma"]]
        assert not nhi.http.get("/api/wiki?q=380", headers={"x-bo-nao": nao}).json()["ds"]
    finally:
        tam.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma_nhi, vao=False)


def test_de_rieng_thi_ban_truoc_va_anh_di_cung_tep_dung_chung_o_lai_va_noi_ra(tam, nao):
    """Trang từng sửa tay thì bản cũ nằm ở ngăn riêng: người khác tạo lại một trang cùng tên là mở "Các bản trước" ra đọc được hết."""
    goc, tin, d = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Khôi ứng lương.md"
    (goc / "anh").mkdir(exist_ok=True)
    for ten in ("giấy viện.png", "tiệm.png"):
        (goc / "anh" / ten).write_bytes(ten.encode())
    (goc / "Wiki" / "Mặt tiền.md").write_text("- Ảnh ![[tiệm.png]]\n", "utf-8")
    wiki.ghi_trang(nao, tin, "Khôi ứng lương", "kien_thuc", [{"chu": c[2:], "trich": c[2:]} for c in KIN.splitlines()], "Lời Tâm", None, trang_moi=True)
    cu = (goc / d).read_text("utf-8")
    than = {"duong": d, "chu": cu + "\n![[giấy viện.png]] ![[tiệm.png]]\n", "moc": tam.goi("GET", f"/api/tep/moc?duong={d}")["moc"]}
    assert tam.http.put("/api/tep/chu", json=than).status_code == 200
    assert tam.goi("GET", f"/api/tep/ban?duong={d}")
    r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()
    rieng = r["bo_nao"]["ma"]
    try:
        assert (r["trang"], r["tai_lieu"], r["o_lai"]) == (1, 1, ["tiệm.png"])
        assert tam.goi("GET", f"/api/tep/ban?duong={d}") == [] and not [x for x in kho.doc(nao, "SELECT truoc, sau FROM wiki_ban") if "380 triệu" in f"{x['truoc']}{x['sau']}"]
        assert not [x for x in (kho.goc / "bo_nao" / nao).rglob("*") if x.is_file() and x.suffix != ".db" and not x.name.endswith(("-wal", "-shm")) and "380 triệu".encode() in x.read_bytes()]
        ben = kho.thu_muc_tep(rieng)
        assert "380 triệu" in (ben / d).read_text("utf-8") and (ben / "anh" / "giấy viện.png").is_file() and not (goc / "anh" / "giấy viện.png").exists() and (goc / "anh" / "tiệm.png").is_file()
        ban = kho.doc(rieng, "SELECT ma FROM tep_ban WHERE duong=?", d)
        assert ban and all("380 triệu" in (kho.goc / "bo_nao" / rieng / "ban_cu" / x["ma"]).read_text("utf-8") for x in ban)
    finally:
        (goc / "Wiki" / "Mặt tiền.md").unlink()
        ghi_chu.dong_bo(nao, True)


def test_de_rieng_dut_giua_chung_thi_trang_con_do_va_bam_lai_la_xong(tam, nao, monkeypatch):
    """Tài liệu gốc đang mở ở Excel hay Word: trang không được đi trước mà để tài liệu ở lại cho người khác tìm thấy."""
    goc, tin, d, g = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Lương Khôi.md", "gui-len/lương khôi.md"
    (goc / g).write_text(KIN, "utf-8")
    wiki.ghi_trang(nao, tin, "Lương Khôi", "kien_thuc", [{"chu": c[2:], "trich": c[2:]} for c in KIN.splitlines()], f"[lương khôi.md](<{g}>)", None, trang_moi=True)
    that = Path.unlink
    monkeypatch.setattr(Path, "unlink", lambda self, *a, **k: (_ for _ in ()).throw(PermissionError(13, "đang mở")) if self == goc / g else that(self, *a, **k))
    r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]})
    assert r.status_code == 409 and "đang mở ở chương trình khác" in r.json()["loi"]
    assert (goc / d).is_file() and (goc / g).is_file() and [x["duong"] for x in phieu_chot._kin(nao, tin)] == [d]
    monkeypatch.undo()
    r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()
    assert not (goc / d).exists() and not (goc / g).exists()
    ben = kho.thu_muc_tep(r["bo_nao"]["ma"])
    assert (ben / g).read_text("utf-8") == KIN and "380 triệu" in (ben / d).read_text("utf-8")


def test_trang_chung_moi_them_mot_dong_rieng_thi_o_lai_nhu_truoc(tam, nao):
    goc, d = kho.thu_muc_tep(nao), "Wiki/Nội quy nhân viên.md"
    wiki.ghi_trang(nao, kho.ma_moi(), "Nội quy nhân viên", "quy_dinh", [{"chu": "Ca sáng vào lúc 6 giờ", "trich": "Ca sáng vào lúc 6 giờ"}], "Lời Tâm", None, trang_moi=True)
    truoc = (goc / d).read_text("utf-8")
    for lan, tien in enumerate(("380", "390")):
        tin = kho.ma_moi()
        y = f"Chuyện này chưa nói cho cả đội biết, anh Phong đòi {tien} triệu"
        wiki.ghi_trang(nao, tin, "Nội quy nhân viên", "quy_dinh", [{"chu": y, "trich": y}], "Lời Tâm", None)
        r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()
        assert r["ve_truoc"] == ["Nội quy nhân viên"] and (goc / d).read_text("utf-8") == truoc
        ben = kho.thu_muc_tep(r["bo_nao"]["ma"]) / "Wiki"
        assert tien in (ben / ("Nội quy nhân viên-2.md" if lan else "Nội quy nhân viên.md")).read_text("utf-8")
    assert not [x for x in kho.doc(nao, "SELECT truoc FROM wiki_ban") if "Phong đòi 3" in (x["truoc"] or "")]


def test_trang_chung_da_co_nguoi_viet_them_thi_chi_go_phan_rieng(tam, nhi, nao):
    """Đưa cả trang về bản trước là mất dòng người khác vừa viết."""
    goc, d, tin = kho.thu_muc_tep(nao), "Wiki/Ca tối.md", kho.ma_moi()
    wiki.ghi_trang(nao, kho.ma_moi(), "Ca tối", "quy_dinh", [{"chu": c, "trich": c} for c in ("Ca tối vào lúc 17 giờ", "Khoá cửa sau lúc 23 giờ")], "Lời Tâm", None, trang_moi=True)
    y = "Chuyện này chưa nói cho cả đội biết, anh Phong đòi 380 triệu"
    wiki.ghi_trang(nao, tin, "Ca tối", "quy_dinh", [{"chu": y, "trich": y}], "Lời Tâm", None)
    for dong, cho in (("- Áo ca tối màu đen", "- Ca tối vào lúc 17 giờ"), ("- Áo khoác treo ở kho", "- Khoá cửa sau")):
        chu = (goc / d).read_text("utf-8")
        i = chu.index(cho)
        assert tam.http.put("/api/tep/chu", json={"duong": d, "chu": chu[:i] + dong + "\n" + chu[i:]}).status_code == 200
    r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()
    assert r["ve_truoc"] == ["Ca tối"]
    con = (goc / d).read_text("utf-8")
    assert all(x in con for x in ("Áo ca tối màu đen", "Áo khoác treo ở kho", "vào lúc 17 giờ", "lúc 23 giờ")) and "Phong" not in con
    assert "380 triệu" in (kho.thu_muc_tep(r["bo_nao"]["ma"]) / d).read_text("utf-8")
    assert not [x for x in (kho.goc / "bo_nao" / nao / "ban_cu").iterdir() if "380 triệu".encode() in x.read_bytes()]


def test_go_mot_lan_ghi_giu_dieu_viet_them():
    go = phieu_chot._go
    assert go("a\nb\nR\nc\n", "a\nX\nb\nR\nc\nY\n", "a\nb\nc\n") == "a\nX\nb\nc\nY\n"
    assert go("sua: 2\na\nR\n", "sua: 3\na\nR\n", "sua: 1\na\n") == "sua: 3\na\n"
    assert go("a\nmoi\n", "a\nmoi\nX\n", "a\ncu\n") == "a\ncu\nX\n"


def test_anh_nhung_kem_thu_muc_thi_dung_anh_do(nao):
    goc = kho.thu_muc_tep(nao)
    for thu_muc in ("Ảnh", "Marketing"):
        (goc / thu_muc).mkdir(exist_ok=True)
        (goc / thu_muc / "hinhb.png").write_bytes(thu_muc.encode())
    ghi_chu.dong_bo(nao, True)
    assert ghi_chu.tep_nhung(nao, "Marketing/hinhb.png") == "Marketing/hinhb.png" and ghi_chu.tep_nhung(nao, "Ảnh/hinhb.png") == "Ảnh/hinhb.png"
    assert ghi_chu.tep_nhung(nao, "hinhb.png") and ghi_chu.tep_nhung(nao, "../../kho.db") is None


MAY = "Muối Mây: bán chạy thứ hai, giá 39.000 đ, giá vốn 11.400 đ"
GIAO = "Giao hàng miễn phí trong 2 km, xa hơn thu 20.000 đ"


@pytest.mark.parametrize("cu, moi, thua", [
    ("Tiệm mở cửa Chủ nhật từ 6 giờ 30 tới 21 giờ", "Tiệm mở cửa Chủ nhật từ 7 giờ tới 22 giờ", "Tiệm mở cửa Chủ nhật từ 6 giờ 30 tới 21 giờ"),
    (MAY, "Muối Mây giá vốn 12.300 đ", "giá vốn 11.400 đ"),
    (MAY, "Muối Mây giá 42.000 đ", "giá 39.000 đ"),
    (GIAO, "Ngoài 8 km không giao hàng", ""),
    (GIAO, "Giao hàng miễn phí trong 3 km, xa hơn thu 25.000 đ", GIAO),
])
def test_ban_moi_chi_thay_dung_ve_noi_cung_dieu(cu, moi, thua):
    """Thay cả câu bằng một ý khác là bot quên hẳn phí giao, hay quên giá bán."""
    assert phieu_chot._phan_thua(cu, moi) == thua
    if thua and thua != cu:
        assert phieu_chot._thay_ve(cu, thua, moi).count("đ") == cu.count("đ")


def test_hai_dieu_khac_nhau_thi_co_nut_giu_ca_hai_va_khong_dung_dieu_da_dan(p, tam, nao):  # noqa: F811
    goc, d = kho.thu_muc_tep(nao), "Wiki/Giao hàng.md"
    wiki.ghi_trang(nao, kho.ma_moi(), "Giao hàng", "quy_dinh", [{"chu": GIAO, "trich": GIAO}], "Lời Tâm", None, trang_moi=True)
    dan = [tam.goi("POST", "/api/tri-nho", loai="kinh_doanh", chu=c)["ma"] for c in (GIAO, MAY)]
    ht, tin = tam.gui("nạp quy định giao")
    tam.nghe(tin)
    xa, het, von = "Ngoài 8 km không giao hàng", "Muối Mây giá 35.000 đ, đã hết áp dụng", "Muối Mây giá vốn 12.300 đ"
    wiki.ghi_trang(nao, tin, "Giao hàng", "quy_dinh", [{"chu": xa, "trich": xa, "trai_voi": GIAO}, {"chu": het, "trich": het}, {"chu": von, "trich": von}], "Lời Tâm", None)
    vet = json.loads(kho.mot(nao, "SELECT vet FROM tin WHERE ma=?", tin)["vet"])
    kho.sua(nao, "tin", tin, vet=json.dumps(vet | {"mang": {**vet.get("mang", {}), "wiki": [{}]}}))
    dong = tam.goi("GET", f"{P}?tin={tin}")["dong"]
    assert [(x["cu"], x["moi"]) for x in dong] == [(GIAO, xa), ("giá vốn 11.400 đ", von)] and [x["hai_dieu"] for x in dong] == [True, False]
    p.goto(f"/#/tro-chuyen/{ht}")
    o = p.get_by_role("region", name="Chỗ cần chốt")
    o.get_by_role("button", name="Giữ cả hai").click()
    expect(o).to_contain_text("1 chỗ khác với điều đang có")
    o.get_by_role("button", name="Theo bản mới").click()
    expect(o).to_contain_text("Đã chốt hết")
    nho = [kho.mot(nao, "SELECT chu FROM dieu WHERE ma=?", m)["chu"] for m in dan]
    assert nho == [GIAO, "Muối Mây: bán chạy thứ hai, giá 39.000 đ, Muối Mây giá vốn 12.300 đ"]
    chu = (goc / d).read_text("utf-8")
    assert "không khớp" not in chu and "~~" not in chu and xa in chu
    for _ in range(50):  # chỉ mục đọc tệp này ở nền, Windows không cho xoá đúng lúc đó
        try:
            (goc / d).unlink()
            break
        except PermissionError:
            time.sleep(0.1)
    kho.ghi(nao, f"DELETE FROM dieu WHERE ma IN ('{dan[0]}','{dan[1]}')")
    ghi_chu.dong_bo(nao, True)


@pytest.mark.parametrize("dap, hien", [("Chuyện căn bên cạnh thì em không kể được, chị hỏi thẳng anh Tâm nha", False), ("Dạ căn bên cạnh đang thương lượng, anh Phong đòi 380 triệu ạ", True)])
def test_cau_tra_loi_da_tu_choi_ke_thi_buoc_cung_khong_hien_nguyen_van(tam, nhi, nao, dap, hien, monkeypatch):
    """Nhi là người dùng thường. Chủ hỏi thì các bước hiện như mọi khi."""
    class L:
        bo_nao, nguoi, buoc, kin, chu, dai_ten, bi_mat = nao, dict(kho.mot("", "SELECT * FROM nguoi WHERE ten='Nhi'")), {"b1": {"ma": "b1"}}, {}, dap, "", []
        phat = lambda self, *a, **k: None  # noqa: E731
    l = L()
    l.buoc, l.kin = {"b1": {"ma": "b1", "ket_qua": ""}}, {}
    l.buoc["b1"]["ket_qua"] = luot._che_kin(l, "b1", KIN)
    assert l.buoc["b1"]["ket_qua"] == luot.CHE_KIN  # lúc còn đang trả lời thì chưa biết Zero có kể không
    luot._mo_kin(l)
    assert ("380 triệu" in l.buoc["b1"]["ket_qua"]) == hien
    assert luot._che_kin(l, "b2", "Muối Mây 39.000đ") == "Muối Mây 39.000đ"
    l.nguoi = dict(kho.mot("", "SELECT * FROM nguoi WHERE la_chu=1"))
    assert luot._che_kin(l, "b1", KIN) == KIN


@pytest.mark.parametrize("cau, tu", [("Chuyện này em không kể với chị được ạ", True), ("Dạ phần đó là chuyện riêng của anh Tâm, chị hỏi anh Tâm giúp em", True), ("Tháng này bán 5.830 ly, tăng 3%", False), ("Tiệm không giao ngoài 6 km ạ", False)])
def test_nhan_ra_cau_tu_choi_ke(cau, tu):
    assert kiem_khach.tu_choi_ke(cau) == tu


def test_chuyen_ca_tiem_cung_dung_thi_khong_goi_la_chuyen_rieng():
    for chu in ("Giá vốn Muối Mây 14.000 đ", "Hạt Robusta 86.000 đ một ký, giao thứ Năm", "60 g cà phê với 600 ml nước", "Không giao ngoài 6 km", "Khách mượn dù thì trả trong ngày"):
        assert not kiem_khach.chuyen_kin(chu), chu
    for chu in (KIN, "Khôi mượn 3 triệu, mẹ nằm viện", "Lương Vy 6.800.000 đ"):
        assert kiem_khach.chuyen_kin(chu), chu


def test_de_rieng_thi_lien_ket_chia_se_cung_khong_con_doc_duoc(tam, nao):
    """Liên kết "giữ nguyên bản này" là một bản chụp nằm riêng: trang dời đi rồi mà người có liên kết vẫn đọc nguyên văn."""
    goc, tin, d = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Khôi nằm viện.md"
    wiki.ghi_trang(nao, tin, "Khôi nằm viện", "kien_thuc", [{"chu": c[2:], "trich": c[2:]} for c in KIN.splitlines()], "Lời Tâm", None, trang_moi=True)
    (goc / "Wiki" / "Xếp ca.html").write_text("<p>Tuần này</p>", "utf-8")
    tao = lambda duong, song: tam.http.post("/api/chia-se", json={"duong": duong, "song": song}).json()  # noqa: E731
    chup, song, ngoai = tao(d, False), tao(d, True), tao("Wiki/Xếp ca.html", False)
    doc = lambda c, them="noi-dung": tam.http.get(f"/s/{c['dia_chi']}/mo/{them}")  # noqa: E731
    try:
        assert "380 triệu" in doc(chup).text and d in doc(ngoai).json()["kem"]
        r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()
        assert r["lien_ket"] == 2 and doc(chup).status_code == doc(song).status_code == 404
        assert doc(ngoai).status_code == 200 and "Wiki/Xếp ca.html" in (con := doc(ngoai).json()["kem"]) and d not in con and doc(ngoai, f"api/tep/chu?duong={d}").status_code == 404
        assert not [x for x in (kho.goc / "bo_nao" / nao / "chia_se").rglob("*") if x.is_file() and "380 triệu".encode() in x.read_bytes()]
    finally:
        (goc / "Wiki" / "Xếp ca.html").unlink()
        ghi_chu.dong_bo(nao, True)


def test_de_rieng_chi_bo_phan_them_thi_ban_chup_truoc_do_con_nguyen(tam, nao):
    goc, tin, d = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Nội quy ca.md"
    (goc / d).write_text("- Đi trễ 15 phút thì báo trước\n", "utf-8")
    ghi_chu.dong_bo(nao, True)
    tao = lambda: tam.http.post("/api/chia-se", json={"duong": d, "song": False}).json()  # noqa: E731
    truoc = tao()
    wiki.ghi_trang(nao, tin, "Nội quy ca", "kien_thuc", [{"chu": c[2:], "trich": c[2:]} for c in KIN.splitlines()], "Lời Tâm", None)
    sau = tao()
    r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()
    assert r["ve_truoc"] == ["Nội quy ca"] and r["lien_ket"] == 1
    assert "báo trước" in tam.http.get(f"/s/{truoc['dia_chi']}/mo/noi-dung").text and tam.http.get(f"/s/{sau['dia_chi']}/mo/noi-dung").status_code == 404


def test_bam_luu_dung_luc_nguoi_khac_dang_chot_thi_khong_mat_dong_vua_viet(tam, nhi, nap, nao, monkeypatch):
    """Nhi thấy "Đã lưu" thì chữ phải còn. Không kịp thì Nhi phải được báo tệp vừa đổi."""
    d, x, ra = "Wiki/Giờ mở cửa.md", _dong(tam, nap["tin"])[0], []
    chu, moc = nap["tep"][0].read_text("utf-8"), tam.goi("GET", f"/api/tep/moc?duong={d}")["moc"]
    luu = threading.Thread(target=lambda: ra.append(tam.http.put("/api/tep/chu", json={"duong": d, "chu": chu + "- Dòng Nhi vừa viết\n", "moc": moc})))
    that = ghi_chu.ghi_tep

    def ghi(*a):
        if not ra and not luu.is_alive():
            luu.start()
            luu.join(1)
        return that(*a)
    monkeypatch.setattr(ghi_chu, "ghi_tep", ghi)
    monkeypatch.setattr(wiki, "ghi_tep", ghi)
    tam.goi("POST", P, tin=nap["tin"], khoa=x["khoa"], giu="moi")
    luu.join(10)
    assert ra[0].status_code == 409 and "vừa được sửa ở nơi khác" in ra[0].json()["loi"] or "Dòng Nhi vừa viết" in nap["tep"][0].read_text("utf-8")


def test_trang_da_sang_bo_nao_rieng_thi_ban_con_mo_o_may_khac_khong_dua_no_ve_cho_chung(tam, nao):
    goc, tin, d = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Khôi vay.md"
    wiki.ghi_trang(nao, tin, "Khôi vay", "kien_thuc", [{"chu": c[2:], "trich": c[2:]} for c in KIN.splitlines()], "Lời Tâm", None, trang_moi=True)
    chu = (goc / d).read_text("utf-8") + "- Nhi viết thêm\n"
    assert tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).status_code == 200
    r = tam.http.put("/api/tep/chu", json={"duong": d, "chu": chu, "moc": None})
    assert r.status_code == 409 and "bộ não riêng" in r.json()["loi"] and "chuyện riêng" in r.json()["loi"] and not (goc / d).exists()
    assert tam.http.post("/api/tep/ban", json={"duong": d, "chu": chu}).status_code == 409  # cất thành bản trước thì ai cũng mở ra đọc được
    r = tam.http.put("/api/tep/chu", json={"duong": d, "chu": "- Nhắc Khôi mang áo mưa\n", "moc": None})
    assert r.status_code == 200  # chữ mới, không có chuyện riêng thì vẫn viết được
    (goc / d).unlink()


def test_trang_chung_da_go_dong_rieng_thi_giu_ban_cua_toi_khong_dua_dong_do_ve(tam, nao):
    goc, tin, d = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Ca sáng.md"
    wiki.ghi_trang(nao, kho.ma_moi(), "Ca sáng", "quy_dinh", [{"chu": "Ca sáng vào lúc 6 giờ", "trich": "Ca sáng vào lúc 6 giờ"}], "Lời Tâm", None, trang_moi=True)
    y = "Chuyện này chưa nói cho cả đội biết, anh Phong đòi 380 triệu"
    wiki.ghi_trang(nao, tin, "Ca sáng", "quy_dinh", [{"chu": y, "trich": y}], "Lời Tâm", None)
    cu = (goc / d).read_text("utf-8")
    assert tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).json()["ve_truoc"] == ["Ca sáng"]
    assert tam.http.put("/api/tep/chu", json={"duong": d, "chu": cu, "moc": None}).status_code == 409 and "Phong" not in (goc / d).read_text("utf-8")
    sach = (goc / d).read_text("utf-8") + "- Nhớ bật máy pha trước 15 phút\n"
    assert tam.http.put("/api/tep/chu", json={"duong": d, "chu": sach, "moc": None}).status_code == 200


def test_cho_den_khong_ghi_duoc_thi_noi_dung_la_cho_den(tam, nao, monkeypatch):
    goc, tin, d = kho.thu_muc_tep(nao), kho.ma_moi(), "Wiki/Khôi nợ.md"
    wiki.ghi_trang(nao, tin, "Khôi nợ", "kien_thuc", [{"chu": c[2:], "trich": c[2:]} for c in KIN.splitlines()], "Lời Tâm", None, trang_moi=True)
    that = Path.write_bytes
    monkeypatch.setattr(Path, "write_bytes", lambda self, *a: (_ for _ in ()).throw(PermissionError(13, "Permission denied")) if "Khôi nợ" in self.name else that(self, *a))
    r = tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]})
    assert r.status_code == 409 and "không ghi được vào bộ não" in r.json()["loi"] and "chương trình khác" not in r.text
    assert (goc / d).is_file() and [x["duong"] for x in phieu_chot._kin(nao, tin)] == [d]
    monkeypatch.undo()
    assert tam.http.post(P + "/de-rieng", json={"tin": tin, "duong": [d]}).status_code == 200
