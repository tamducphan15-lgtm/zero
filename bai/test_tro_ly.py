"""Bật cách làm việc mới: Claude trả lời theo CLAUDE.md và QUY-DINH.md của thư mục trợ lý, làm việc bằng hộp công cụ của Zero, trang Quy định sửa thẳng tệp."""
import json
import re

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import hoc, kho
from zero.mang import thu_muc

QD = '# Quy định của bạn\r\n\r\nNgười trong nhà:\r\n\r\n- Tuyệt đối không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]\r\n- Xưng em.\r\n'


@pytest.fixture(scope="module")
def tl(tam):
    toi = tam.goi("GET", "/api/toi")
    tam.ma, tam.bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"]
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=True)
    tam.v = thu_muc.cua(tam.ma) / "cong-viec"
    (tam.v / "ban-hang/_du-lieu").mkdir(parents=True)
    (tam.v / "ban-hang/QUY-DINH.md").write_text("# Bán hàng\nKhi nào: báo giá\n\n- Hiệu lực 15 ngày.\n", "utf-8")
    yield tam
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=False)


@pytest.fixture
def qd(tl):
    (tl.v / "QUY-DINH.md").write_bytes(QD.encode())
    return tl.v / "QUY-DINH.md"


def test_loi_dan_la_cua_thu_muc_khong_con_lop_cu(tl, qd):
    dan = tl.hoi("loi dan")["chu"]
    assert "Không thương lượng" in dan and "Tuyệt đối không hứa hoàn tiền" in dan and "@QUY-DINH.md" not in dan and "sent_log" in dan
    assert not re.search(r"wiki|nho_dieu|nho_bai_hoc|mo_bai|chia_muc|bộ não", dan, re.I)
    assert "ban-hang/: Bán hàng" in tl.hoi("vao")["chu"], "lớp canh kể các mảng việc ở đầu cuộc"


def test_ghi_tep_hien_dung_buoc_va_mo_duoc_o_trang_tai_lieu(tl, qd):
    tin = tl.hoi("zero write_file " + json.dumps({"path": "ban-hang/_du-an/thư.md", "content": "Kính gửi"}))
    [b] = tin["buoc"]
    assert b["trang_thai"] == "xong" and b["nhan"] == "Ghi thư.md" and b["tep"]["duong"] == "ban-hang/_du-an/thư.md"
    assert (tl.v / "ban-hang/_du-an/thư.md").read_text("utf-8") == "Kính gửi" and "Kính gửi" in tl.http.get("/api/tep/tai", params={"duong": "ban-hang/_du-an/thư.md"}).text
    assert "phần mặc định" in tl.hoi("zero write_file " + json.dumps({"path": "CLAUDE.md", "content": "x"}))["chu"]


def test_buoc_khong_hien_ten_tep_cua_harness(tl, qd):
    nhan = lambda duong: tl.hoi("zero read_file " + json.dumps({"path": duong}))["buoc"][0]["nhan"]  # noqa: E731
    assert (nhan("_skill/mac-dinh/quy-trinh/gui-di.md"), nhan("ban-hang/QUY-DINH.md")) == ("Xem cách làm tốt nhất", "Xem quy định")


def test_go_khoa_quy_dinh_thi_hien_the_bam_dong_y_moi_doi(tl, qd):
    lenh = "zero edit_file " + json.dumps({"path": "QUY-DINH.md", "old_string": ' [khoá: cấm "hoàn tiền 100%"]', "new_string": ""}, ensure_ascii=False)
    tl.hoi(lenh, bam=False)
    assert "khoá" in qd.read_text("utf-8")
    tl.hoi(lenh, bam=True)
    assert "khoá" not in qd.read_text("utf-8")


def test_cau_ke_tiep_noi_dung_phien_cu(tl, qd):
    ht = tl.goi("POST", "/api/hoi-thoai")["ma"]
    tl.hoi("noi câu một", ht)
    assert "câu một" in tl.hoi("nhac lai", ht)["chu"]


def test_trang_quy_dinh_sua_dong_nao_tep_chi_doi_dong_do(tl, qd):
    r = tl.goi("GET", "/api/quy-dinh")
    chung, ban = r["nhom"]
    assert (chung["ten"], ban["ten"], ban["cho"]) == ("Mọi việc", "Bán hàng", "ban-hang") and [d["chu"] for d in chung["dong"]] == ["Tuyệt đối không hứa hoàn tiền.", "Xưng em."] and chung["dong"][0]["cam"] == ["hoàn tiền 100%"]
    d = chung["dong"][1]
    tl.goi("PATCH", "/api/quy-dinh", tep=chung["tep"], so=d["so"], goc=d["goc"], chu="Xưng em, gọi anh chị.", cam=["giao trong ngày"])
    assert qd.read_bytes().decode() == QD.replace("- Xưng em.", '- Xưng em, gọi anh chị. [khoá: cấm "giao trong ngày"]')
    tl.goi("PATCH", "/api/quy-dinh", 409, tep=chung["tep"], so=d["so"], goc=d["goc"], chu="đè", cam=[])
    tl.goi("POST", "/api/quy-dinh", tep=ban["tep"], chu="Không giảm quá 5%.", cam=[])
    assert (tl.v / ban["tep"]).read_text("utf-8").endswith("- Hiệu lực 15 ngày.\n- Không giảm quá 5%.\n")
    x = tl.goi("GET", "/api/quy-dinh")["nhom"][1]["dong"][1]
    tl.goi("DELETE", "/api/quy-dinh", tep=ban["tep"], so=x["so"], goc=x["goc"])
    assert "5%" not in (tl.v / ban["tep"]).read_text("utf-8")
    tl.goi("PUT", "/api/quy-dinh/trong-nha", chu="tuan@nha.example")
    assert "Người trong nhà: tuan@nha.example\r\n" in qd.read_bytes().decode()
    tl.goi("POST", "/api/quy-dinh", 400, tep="CLAUDE.md", chu="x", cam=[])


def test_dung_trang_quy_dinh_nhu_nguoi_that(tl, qd, p):  # noqa: F811
    p.goto("/#/bai-hoc")
    chung = p.locator("section", has=p.get_by_role("heading", name="Mọi việc"))
    expect(chung.get_by_text("Máy chặn, không gửi thứ gì có chữ")).to_be_visible()
    chung.get_by_role("button", name="Thêm quy định").click()
    p.get_by_label("Quy định", exact=True).fill("Luôn chào bằng tên khách.")
    p.get_by_role("button", name="Thêm", exact=True).click()
    expect(chung.get_by_text("Luôn chào bằng tên khách.")).to_be_visible()
    dong = chung.locator("li", has_text="Xưng em.")
    dong.get_by_role("button", name="Bỏ").click()
    expect(dong).to_have_count(0)
    p.get_by_role("button", name="Hoàn tác").click()
    expect(chung.locator("li", has_text="Xưng em.")).to_have_count(1)
    assert "- Xưng em." in qd.read_text("utf-8") and "Luôn chào" in qd.read_text("utf-8")


def test_bo_nao_chung_va_nguoi_chua_bat_thi_nhu_cu(tl, nhi):
    chung = tl.goi("POST", "/api/bo-nao", ten="Chung")["ma"]
    assert thu_muc.nha(tl.ma, tl.bo) and not thu_muc.nha(tl.ma, chung)
    tl.goi("POST", "/api/tro-ly", nguoi=nhi.goi("GET", "/api/toi")["nguoi"]["ma"], bat=False)  # người thêm sau khi Chủ đã bật thì vào thẳng cách mới
    assert nhi.goi("GET", "/api/quy-dinh") is None and "mo_bai" in nhi.hoi("loi dan")["chu"]
    kho.ghi("", "UPDATE bo_nao SET xoa_luc='x' WHERE ma=?", chung)


def test_tep_da_xep_cho_khac_thi_the_va_loi_cu_van_mo_duoc(tl, qd, p):  # noqa: F811
    (tl.v / "bảng giá.csv").write_text("Sofa,9500000\n", "utf-8")
    ht = tl.goi("POST", "/api/hoi-thoai")["ma"]
    tin = tl.hoi("zero move_file " + json.dumps({"path": "bảng giá.csv", "new_path": "ban-hang/_du-lieu/bảng giá.csv"}, ensure_ascii=False), ht)
    assert tl.http.get("/api/tep/mo", params={"duong": "bảng giá.csv"}).json()["duong"] == "ban-hang/_du-lieu/bảng giá.csv", "tệp đính kèm ở câu hỏi trỏ chỗ cũ"
    assert tin["mang"]["tep"] == [{"duong": "ban-hang/_du-lieu/bảng giá.csv", "tu": "bảng giá.csv", "vao": "Bán hàng"}]
    p.goto(f"/#/tro-chuyen/{ht}")
    the = p.get_by_role("region", name="Tệp bảng giá.csv")
    expect(the.get_by_text("Đã xếp vào Bán hàng")).to_be_visible()
    the.get_by_role("button", name="Hoàn tác").click()
    expect(the.get_by_text("Đã về chỗ cũ")).to_be_visible()
    assert (tl.v / "bảng giá.csv").is_file() and not (tl.v / "ban-hang/_du-lieu/bảng giá.csv").exists()


def test_zero_xoa_thi_vao_thung_rac(tl, qd):
    (tl.v / "bỏ đi.md").write_text("cũ", "utf-8")
    tl.hoi("zero delete_file " + json.dumps({"path": "bỏ đi.md"}))
    [r] = [r for r in tl.goi("GET", "/api/tep/rac") if r["duong"] == "bỏ đi.md"]
    tl.http.post("/api/tep/lay-lai", json={"ma": [r["ma"]]})
    assert (tl.v / "bỏ đi.md").read_text("utf-8") == "cũ"


def test_trang_tai_lieu_khong_bay_va_khong_cho_dung_phan_cua_may(tl, qd):
    ten = [m[0] for m in tl.goi("GET", "/api/tep/mo")["muc"]]
    assert "ban-hang" in ten and not {".claude", "CLAUDE.md", "QUY-DINH.md", "_skill"} & set(ten)
    assert not [t for t in tl.goi("GET", "/api/tep/thu-muc") if t.startswith(("_skill", ".claude"))]
    assert "Không thương lượng" not in tl.http.get("/api/tep/tim", params={"q": "Không thương lượng", "trong": 1}).text
    for duong in ("CLAUDE.md", "QUY-DINH.md", "_skill/mac-dinh", ".claude/settings.json"):
        assert tl.http.post("/api/tep/xoa", json={"duong": [duong]}).status_code == 403


def test_thu_mot_cau_khong_dung_tep_that(tl, qd):
    (tl.v / "thư.md").write_text("bản thật", "utf-8")
    ma = hoc.them(tl.bo, "Khi viết thư", "Viết ngắn.", cau_hoi="zero write_file " + json.dumps({"path": "thư.md", "content": "đè"}), chu=tl.ma)["ma"]
    tl.http.post(f"/api/bai-hoc/{ma}/thu")
    kho.ghi(tl.bo, "UPDATE bai_hoc SET xoa=1 WHERE ma=?", ma)
    assert (tl.v / "thư.md").read_text("utf-8") == "bản thật"


def test_phien_code_va_viec_dai_dang_do_van_theo_cach_cu(tl, qd):
    ht = tl.goi("POST", "/api/hoi-thoai")["ma"]
    assert thu_muc.nha(tl.ma, tl.bo, ht)
    kho.them(tl.bo, "ma_phien", hoi_thoai=ht, goc="x", thu_muc="x")
    assert not thu_muc.nha(tl.ma, tl.bo, ht)
    kho.ghi(tl.bo, "DELETE FROM ma_phien WHERE hoi_thoai=?", ht)


def test_bam_sua_thi_loi_dung_vao_tep_quy_dinh(tl, qd):
    tin = tl.hoi("vao")
    r = tl.goi("POST", f"/api/tin/{tin['ma']}/sua", dung_la="Giá đã gồm VAT.")
    assert r["bai_hoc"] is None
    cau = tl.nghe(r["tin_zero"]["ma"])[-1]["tin"]["chu"]
    assert "Giá đã gồm VAT." in cau and "QUY-DINH.md" in cau, "lượt trả lời lại được giao ghi vào tệp"


def test_chu_cam_co_dau_phay_va_dong_nguoi_trong_nha(tl, qd):
    qd.write_bytes('- Giữ giá. [khoá: cấm "giảm 1,5%"]\r\n- Người trong nhà được giảm 10%.\r\n**Người trong nhà:** a@nha.example\r\n'.encode("utf-16"))
    r = tl.goi("GET", "/api/quy-dinh")
    ds = r["nhom"][0]["dong"]
    assert [d["chu"] for d in ds] == ["Giữ giá.", "Người trong nhà được giảm 10%."] and r["trong_nha"] == "a@nha.example"
    tl.goi("PATCH", "/api/quy-dinh", tep="QUY-DINH.md", so=ds[0]["so"], goc=ds[0]["goc"], chu="Giữ đúng giá.", cam=ds[0]["cam"])
    assert '- Giữ đúng giá. [khoá: cấm "giảm 1,5%"]\r\n- Người' in qd.read_bytes().decode("utf-16"), "bảng mã giữ nguyên, cụm có dấu phẩy không bị xé"


def test_mat_tep_quy_dinh_chung_van_them_lai_duoc(tl, qd):
    qd.unlink()
    assert tl.goi("GET", "/api/quy-dinh")["nhom"][0]["ten"] == "Mọi việc"
    tl.goi("POST", "/api/quy-dinh", tep="QUY-DINH.md", chu="Xưng em.", cam=[])
    assert "- Xưng em." in qd.read_text("utf-8")
    tl.goi("POST", "/api/quy-dinh", 404, tep="khong-co/QUY-DINH.md", chu="x", cam=[])


def test_bat_lai_van_dung_bo_nao_cu_va_tep_dang_cho_khach_di_theo(tl, qd):
    tl.goi("POST", "/api/tro-ly", nguoi=tl.ma, bat=False)
    cu = kho.goc / "bo_nao" / tl.bo / "tep"
    (cu / "khách").mkdir(parents=True, exist_ok=True)
    (cu / "khách/bảng giá.md").write_text("Sofa 9.500.000", "utf-8")
    kho.ghi(tl.bo, "INSERT INTO rieng_tep(chu, duong, luc) VALUES('bot', 'khách', 'x')")
    khac = tl.goi("POST", "/api/bo-nao", ten="Mới hơn")["ma"]
    tl.goi("POST", "/api/tro-ly", nguoi=tl.ma, bat=True)
    assert thu_muc.nha(tl.ma, tl.bo) and not thu_muc.nha(tl.ma, khac) and (tl.v / "khách/bảng giá.md").is_file()
    kho.ghi(tl.bo, "DELETE FROM rieng_tep WHERE chu='bot'")
    kho.ghi("", "UPDATE bo_nao SET xoa_luc='x' WHERE ma=?", khac)


def test_khoi_phuc_rieng_mot_bo_nao_thi_tai_lieu_ve_theo_con_so_da_gui_thi_khong_lui(tl, qd):
    from zero import luu
    (tl.v / "hợp đồng.md").write_text("bản đầu", "utf-8")
    ban = luu.chup("tay")["ten"]
    (tl.v / "hợp đồng.md").write_text("lỡ tay", "utf-8")
    so = tl.v.parent / "canh-giu/so.jsonl"
    with so.open("a", encoding="utf-8") as f:
        f.write('{"o": "sau-ban-chup"}\n')
    luu.khoi_phuc(luu.trong_may(), ban, tl.bo)
    assert (tl.v / "hợp đồng.md").read_text("utf-8") == "bản đầu"
    luu.khoi_phuc(luu.trong_may(), ban)
    assert "sau-ban-chup" in so.read_text("utf-8"), "lùi sổ là quên thư đã gửi, rồi gửi lần hai"
    assert thu_muc.nha(tl.ma, tl.bo) and kho.thu_muc_tep(tl.bo) == tl.v


def test_loi_dan_toi_trang_quy_dinh_bam_duoc(tl, qd, p):  # noqa: F811
    ht = tl.goi("POST", "/api/hoi-thoai")["ma"]
    tl.hoi("noi Xem ở [trang Quy định](#/bai-hoc).", ht)
    p.goto(f"/#/tro-chuyen/{ht}")
    p.get_by_role("link", name="trang Quy định").click()
    expect(p.get_by_role("heading", name="Người trong nhà")).to_be_visible()


def test_bi_nhac_don_thi_nguoi_dung_chi_thay_ban_viet_lai_va_the_noi_dung_cho(tl, p):  # noqa: F811
    ht = tl.goi("POST", "/api/hoi-thoai")["ma"]
    (tl.v / "_du-an").mkdir(exist_ok=True)
    chu = tl.hoi("zero write_file " + json.dumps({"path": "_du-an/lạc.txt", "content": "x"}, ensure_ascii=False), ht)["chu"]
    assert "viết lại trọn câu trả lời" in chu, "Claude giả đọc lại lời lớp canh vừa bảo"
    (tl.v / "_du-an/don-hang").mkdir()
    (tl.v / "_du-an/don-hang/QUY-DINH.md").write_text("# Đơn hàng\n", "utf-8")
    tl.hoi("zero move_file " + json.dumps({"path": "_du-an/lạc.txt", "new_path": "_du-an/don-hang/lạc.txt"}, ensure_ascii=False), ht)
    p.goto(f"/#/tro-chuyen/{ht}")
    expect(p.get_by_text("Đã xếp vào Đơn hàng")).to_be_visible()
    assert "x" in tl.hoi('zero sent_log {"talks": true, "full": true}', ht)["chu"] and "## " in tl.hoi('zero sent_log {"talks": true, "full": true}', ht)["chu"]
