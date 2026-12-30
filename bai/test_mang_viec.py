"""Trang Tài liệu theo mảng việc: đọc thẳng thư mục trợ lý, không bản sao nào trong sổ, người dùng chỉ thấy tên tiếng Việt."""
import io
import re
import time
import zipfile

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import chu_nha
from zero.mang import tep, thu_muc

QD = "# Bán hàng\nKhi nào: Báo giá, trả lời khách\n\n- Giảm tối đa 5%.\n"


@pytest.fixture(scope="module")
def tl(tam):
    tam.ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    tam.v = thu_muc.nha(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "cong-viec"
    yield tam


@pytest.fixture
def cay(tl):
    for d, chu in {"ban-hang/QUY-DINH.md": QD, "ban-hang/_du-lieu/bảng giá.csv": "Ghế,1250000\n", "ban-hang/_du-lieu/2026/khách.csv": "Hạnh\n", "ban-hang/_du-an/báo giá Hạnh.md": "Kính gửi",
                   "ban-hang/_skill/bao-gia-nhanh.md": "# Báo giá nhanh\nKhi nào: khách hỏi giá gấp\n\n1. Tra giá.\n", "ban-hang/khach-si/QUY-DINH.md": "# Khách sỉ\n", "ban-hang/khach-si/_du-lieu/sỉ.csv": "x\n",
                   "ke-toan/_du-an/sổ.md": "sổ", "_du-lieu/tiệm.md": "địa chỉ", "_skill/rieng/thu-cam-on.md": "# Thư cảm ơn\nKhi nào: xong đơn\n", "lạc.txt": "chưa xếp", "_tha-vao-day/mới.csv": "y\n"}.items():
        (tl.v / d).parent.mkdir(parents=True, exist_ok=True)
        (tl.v / d).write_text(chu, "utf-8", newline="\n")
    return tl


def _mang(tl, duong: str = ""):
    return tl.http.get("/api/mang-viec", params={"duong": duong}).json()


def test_trang_dau_chia_theo_mang_ten_tieng_viet(cay):
    r = _mang(cay)
    ban = next(m for m in r["mang"] if m["duong"] == "ban-hang")
    assert (ban["ten"], ban["khi_nao"], ban["nguon"], ban["da_lam"], ban["quy_dinh"], ban["cach_lam"]) == ("Bán hàng", "Báo giá, trả lời khách", 3, 1, 1, 1)
    assert {m["ten"] for m in r["mang"]} == {"Bán hàng", "Ke toan"}, "phần của máy, chỗ thả tệp không phải mảng việc"
    assert {x["duong"] for x in r["chua_xep"]} == {"lạc.txt", "_tha-vao-day/mới.csv"} and [x["duong"] for x in r["nguon"]] == ["_du-lieu/tiệm.md"]


def test_mo_mot_mang_thay_du_cac_phan(cay):
    r = _mang(cay, "ban-hang")
    assert {x["duong"] for x in r["nguon"]} == {"ban-hang/_du-lieu/bảng giá.csv", "ban-hang/_du-lieu/2026/khách.csv"} and [x["duong"] for x in r["da_lam"]] == ["ban-hang/_du-an/báo giá Hạnh.md"]
    assert [(x["ten"], x["khi_nao"]) for x in r["cach_lam"]] == [("Báo giá nhanh", "khách hỏi giá gấp")] and [(x["ten"], x["nguon"]) for x in r["con"]] == [("Khách sỉ", 1)]
    assert _mang(cay, "ban-hang/_du-lieu") is None and _mang(cay, "khong-co") is None


def test_sua_bang_explorer_thi_lan_mo_sau_trang_doi_theo(cay):
    (cay.v / "ban-hang/QUY-DINH.md").write_text(QD.replace("# Bán hàng", "# Bán lẻ"), "utf-8")
    (cay.v / "ban-hang/_du-lieu/bảng giá.csv").unlink()
    ban = next(m for m in _mang(cay)["mang"] if m["duong"] == "ban-hang")
    assert (ban["ten"], ban["nguon"]) == ("Bán lẻ", 2)


def test_tao_doi_ten_mang_chi_dung_hai_dong(cay):
    assert cay.goi("POST", "/api/mang-viec", ten="Nhập hàng: Đà Nẵng", khi_nao="đặt hàng xưởng") == {"duong": "_du-an/nhap-hang-da-nang"}
    cay.goi("POST", "/api/mang-viec", 409, ten="Nhập hàng: Đà Nẵng")
    (cay.v / "ban-hang/QUY-DINH.md").write_bytes(QD.replace("\n", "\r\n").encode())
    assert cay.http.patch("/api/mang-viec", json={"duong": "ban-hang", "ten": "Bán hàng online", "khi_nao": "chốt đơn"}).status_code == 200
    assert (cay.v / "ban-hang/QUY-DINH.md").read_bytes().decode() == QD.replace("\n", "\r\n").replace("# Bán hàng", "# Bán hàng online").replace("Báo giá, trả lời khách", "chốt đơn")
    assert cay.http.patch("/api/mang-viec", json={"duong": "../canh-giu", "ten": "x", "khi_nao": ""}).status_code == 404


def test_xoa_tren_trang_thi_harness_chup_truoc_va_ban_cu_lay_lai_duoc(cay):
    d = "ban-hang/_du-lieu/bảng giá.csv"
    chu_nha.cua(cay.v.parent).chup("bản đầu")
    (cay.v / d).write_text("Ghế,1300000\n", "utf-8", newline="\n")
    cay.http.post("/api/tep/xoa", json={"duong": ["ke-toan/_du-an/sổ.md"]})  # trang đổi gì cũng chụp trước, nên bản 1.300.000 có trong kho
    (cay.v / d).write_text("Ghế,9\n", "utf-8", newline="\n")
    ds = [b for b in cay.http.get("/api/tep/ban", params={"duong": d}).json() if b["ma"].startswith("git-")]
    chu = [cay.http.get("/api/tep/ban/" + b["ma"], params={"duong": d}).json()["chu"] for b in ds]
    assert chu[:2] == ["Ghế,1300000\n", "Ghế,1250000\n"]
    assert cay.http.post(f"/api/tep/ban/{ds[1]['ma']}/lay-lai", json={"duong": d}).status_code == 200
    assert (cay.v / d).read_text("utf-8") == "Ghế,1250000\n"
    assert cay.http.get("/api/tep/ban/git-0000000", params={"duong": d}).status_code == 404


def test_nhan_goi_cach_lam_xem_truoc_roi_moi_ghi(cay):
    o = io.BytesIO()
    with zipfile.ZipFile(o, "w") as z:
        z.writestr("goi/viet-bien-hieu/SKILL.md", "---\nname: viet-bien-hieu\ndescription: khi viết bảng hiệu\n---\nBước một.\n")
        z.writestr("goi/viet-bien-hieu/../../../canh-giu/canh.py", "phá")
    gui = lambda **k: cay.http.post("/api/cach-lam-rieng/goi", files={"goi": ("g.zip", o.getvalue())}, data=k)  # noqa: E731
    assert gui().json()["ds"][0]["ten"] == "viet-bien-hieu" and not (cay.v / "_skill/rieng/viet-bien-hieu").exists()
    assert gui(ghi="true").status_code == 200
    [x] = [x for x in cay.goi("GET", "/api/cach-lam-rieng")["ds"] if x["duong"].endswith("viet-bien-hieu/SKILL.md")]
    assert (x["khi_nao"], x["mang"], x["xoa"]) == ("khi viết bảng hiệu", "", "_skill/rieng/viet-bien-hieu") and "phá" not in (cay.v.parent / "canh-giu/canh.py").read_text("utf-8")
    assert cay.http.post("/api/cach-lam-rieng/goi", files={"goi": ("g.zip", b"khong phai zip")}).status_code == 400


def test_tat_cach_lam_thi_ai_khong_thay_nua_bat_lai_thi_ve_dung_cho(cay):
    ds = lambda: {x["duong"]: x for x in cay.goi("GET", "/api/cach-lam-rieng")["ds"]}  # noqa: E731
    ke = lambda: chu_nha.cua(cay.v.parent).mo_phien("tat-bat")  # noqa: E731, điều AI được đọc lúc mở cuộc
    tat = lambda duong, co: cay.http.post("/api/cach-lam-rieng/tat", json={"duong": duong, "tat": co}).status_code  # noqa: E731
    (cay.v / "_skill/rieng/goi-anh").mkdir(parents=True, exist_ok=True)
    (cay.v / "_skill/rieng/goi-anh/SKILL.md").write_text("# Gói ảnh\nKhi nào: cần ảnh\n", "utf-8")
    (cay.v / "_skill/rieng/goi-anh/kem.md").write_text("kèm", "utf-8")
    for x, cho in (("_skill/rieng/thu-cam-on.md", "luu-tru/cach-lam-tat/rieng/thu-cam-on.md"), ("ban-hang/_skill/bao-gia-nhanh.md", "ban-hang/luu-tru/cach-lam-tat/bao-gia-nhanh.md"), ("_skill/rieng/goi-anh", "luu-tru/cach-lam-tat/rieng/goi-anh")):
        chinh = "" if x.endswith(".md") else "/SKILL.md"
        assert x in ke() and not ds()[x + chinh]["tat"]
        assert tat(x, True) == 200
        assert x not in ke() and cho not in ke() and ds()[cho + chinh]["tat"] and x + chinh not in ds()
        assert tat(cho, False) == 200
        assert x in ke() and not ds()[x + chinh]["tat"]
    assert tat("_skill/mac-dinh/ky-nang/viet.md", True) == 400
    assert "Viết" in [x["ten"] for x in cay.goi("GET", "/api/cach-lam-rieng")["san"]]


def test_so_da_gui_noi_dung_tinh_trang(cay):
    c = chu_nha.cua(cay.v.parent)
    xin = lambda ma, chu: c.xin("p1", "l", ma, "mcp__thu__send_mail", {"to": "hanh@anphat.example", "subject": chu, "body": "x"}, kenh="thu", ai="Tâm")  # noqa: E731
    xin("a1", "Báo giá ghế")
    c.da_bam("a1", True)
    c.ket_qua("a1", "OK")
    xin("a2", "Nhắc nợ")
    c.da_bam("a2", False)
    ds = cay.goi("GET", "/api/da-gui")["ds"]
    assert [(v["vao"]["subject"], v["tinh_trang"], v["nhan"]) for v in ds[:2]] == [("Nhắc nợ", "khong", ["hanh@anphat.example"]), ("Báo giá ghế", "tra", ["hanh@anphat.example"])]


def test_nam_nghin_tep_van_nhanh(cay):
    d = cay.v / "ke-toan/_du-lieu/cu"
    d.mkdir(parents=True, exist_ok=True)
    for i in range(5000):
        (d / f"hoá đơn {i}.txt").touch()
    _mang(cay)
    for duong in ("", "ke-toan"):
        luc = time.monotonic()
        r = _mang(cay, duong)
        assert time.monotonic() - luc < 1.5, "mức thật là 300 ms, ở đây nới vì máy chạy nhiều bài cùng lúc"
    assert r["so"]["nguon"] == 5000 and len(r["nguon"]) == 200
    for i in range(5000):
        (d / f"hoá đơn {i}.txt").unlink()


# ---------- như người dùng ----------
RUOT = re.compile(r"_du-|_skill|_tha-vao|ban-hang|ke-toan|QUY-DINH|CLAUDE|\.md\b(?! )")


def test_di_tu_tai_lieu_vao_mang_viec_khong_thay_ten_may(cay, p):  # noqa: F811
    p.goto("/#/tep")
    p.get_by_role("region", name="Mảng việc").get_by_role("link", name="Bán hàng").click()
    expect(p.get_by_role("heading", name="Bán hàng", exact=True)).to_be_visible()
    for ten in ("Quy định", "Nguồn", "Đã làm ra", "Cách làm riêng", "Việc con"):
        expect(p.get_by_role("region", name=ten, exact=True)).to_be_visible()
    expect(p.get_by_role("region", name="Quy định").get_by_text("Giảm tối đa 5%.")).to_be_visible()
    expect(p.get_by_role("link", name="Wiki")).to_have_count(0)
    chu = p.locator("main, .trang").first.inner_text()
    assert not RUOT.search(chu.replace("báo giá Hạnh.md", "")), chu


def test_tha_tep_o_trang_dau_thi_vao_chua_xep_roi_nho_zero_xep(cay, p):  # noqa: F811
    p.goto("/#/tep")
    p.locator("input[type=file]").first.set_input_files({"name": "mẫu thư.txt", "mimeType": "text/plain", "buffer": b"x"})
    chua = p.get_by_role("region", name="Chưa xếp")
    expect(chua.get_by_text("mẫu thư.txt")).to_be_visible()
    assert (cay.v / "_tha-vao-day/mẫu thư.txt").is_file()
    chua.get_by_role("button", name="Nhờ Zero xếp").click()
    expect(p.locator(".tin").filter(has_text="Đã nhận: Xếp giúp 3 tệp chưa xếp vào đúng chỗ.")).to_be_visible()


def test_them_quy_dinh_va_nguon_ngay_trong_mang(cay, p):  # noqa: F811
    p.goto("/#/tep/ban-hang")
    qd = p.get_by_role("region", name="Quy định")
    qd.get_by_role("button", name="Thêm quy định").click()
    p.get_by_role("textbox", name="Quy định", exact=True).fill("Luôn ghi phí ship.")
    p.get_by_role("button", name="Thêm", exact=True).last.click()
    expect(qd.get_by_text("Luôn ghi phí ship.")).to_be_visible()
    assert (cay.v / "ban-hang/QUY-DINH.md").read_text("utf-8") == QD + "- Luôn ghi phí ship.\n"
    p.locator("input[type=file]").first.set_input_files({"name": "tồn kho.csv", "mimeType": "text/csv", "buffer": b"x"})
    expect(p.get_by_role("region", name="Nguồn").get_by_text("tồn kho.csv")).to_be_visible()
    assert (cay.v / "ban-hang/_du-lieu/tồn kho.csv").is_file()


def test_trang_da_gui_va_cach_lam(cay, p):  # noqa: F811
    p.goto("/#/da-gui")
    p.locator("summary", has_text="Báo giá ghế").click()
    expect(p.get_by_text("Ứng dụng trả lời: OK")).to_be_visible()
    expect(p.locator("details[open]").get_by_text("Tiêu đề", exact=True)).to_be_visible()
    p.goto("/#/ky-nang")
    expect(p.get_by_text("Thư cảm ơn")).to_be_visible()
    expect(p.get_by_role("heading", name="Bán hàng")).to_be_visible()


def test_tat_bat_ky_nang_ngay_tren_trang(cay, p):  # noqa: F811
    p.goto("/#/ky-nang")
    p.get_by_role("button", name="Tắt Thư cảm ơn").click()
    tat = p.locator("section", has=p.get_by_role("heading", name="Đang tắt"))
    expect(tat).to_contain_text("Thư cảm ơn")
    tat.get_by_role("button", name="Bật lại Thư cảm ơn").click()
    expect(tat).to_have_count(0)
    expect(p.get_by_role("button", name="Tắt Thư cảm ơn")).to_be_visible()
    p.get_by_text(re.compile(r"^Zero có sẵn \d+ kỹ năng$")).click()
    expect(p.get_by_text("Nhớ quy định", exact=True)).to_be_visible()


# ---------- không mất, không hỏng ----------
def test_lay_lai_ban_cu_khong_lan_tep_khac_va_theo_duoc_tep_da_doi_ten(cay):
    v, c = cay.v / "ban-hang/_du-lieu", chu_nha.cua(cay.v.parent)
    for ten, chu in (("giá[1].csv", "của [1]"), ("giá1.csv", "của 1")):
        (v / ten).write_text(chu + " đầu", "utf-8")
        c.chup("một")
        (v / ten).write_text(chu + " sau", "utf-8")
        c.chup("hai")
    d = "ban-hang/_du-lieu/giá[1].csv"
    d = cay.http.post("/api/tep/doi-ten", json={"duong": d, "ten": "giá mới.csv"}).json()["duong"]
    ds = [b for b in cay.http.get("/api/tep/ban", params={"duong": d}).json() if b["ma"].startswith("git-")]
    assert [cay.http.get("/api/tep/ban/" + b["ma"], params={"duong": d}).json()["chu"] for b in ds] == ["của [1] đầu"], "bản đang dùng không kể lại, bản của giá1.csv không lẫn vào"
    cay.http.post(f"/api/tep/ban/{ds[0]['ma']}/lay-lai", json={"duong": d})
    assert (cay.v / d).read_text("utf-8") == "của [1] đầu"


def test_tep_qua_lon_lay_lai_ban_cu_thi_ban_dang_dung_van_con_trong_kho(cay, monkeypatch):
    monkeypatch.setattr("zero.mang.tep.TRAN_BAN", 10)
    d, c = "ban-hang/_du-lieu/lớn.txt", chu_nha.cua(cay.v.parent)
    (cay.v / d).write_text("bản một dài hơn mười chữ", "utf-8")
    c.chup("một")
    (cay.v / d).write_text("bản hai sửa ngoài Zero", "utf-8")
    ma = next(b["ma"] for b in cay.http.get("/api/tep/ban", params={"duong": d}).json())
    cay.http.post(f"/api/tep/ban/{ma}/lay-lai", json={"duong": d})
    chu = [cay.http.get("/api/tep/ban/" + b["ma"], params={"duong": d}).json()["chu"] for b in cay.http.get("/api/tep/ban", params={"duong": d}).json()]
    assert (cay.v / d).read_text("utf-8") == "bản một dài hơn mười chữ" and "bản hai sửa ngoài Zero" in chu


def test_goi_mang_quy_dinh_hay_hong_giua_chung_thi_khong_de_lai_gi(cay):
    def goi(**tep):
        o = io.BytesIO()
        with zipfile.ZipFile(o, "w") as z:
            for d, chu in tep.items():
                z.writestr(d.replace("__", "/"), chu)
        return cay.http.post("/api/cach-lam-rieng/goi", files={"goi": ("g.zip", o.getvalue())}, data={"ghi": "true"}).status_code
    cho = cay.v / "_skill/rieng"
    assert goi(**{"goi-la__SKILL.md": "Bước một.", "goi-la__QUY-DINH.md": '- x [khoá: cấm "a"]', "goi-la__CLAUDE.md": "x"}) == 200
    assert [p.name for p in (cho / "goi-la").iterdir()] == ["SKILL.md"], "gói không được mang quy định vào"
    assert goi(**{"goi-dai__SKILL.md": "Bước một.", "goi-dai__" + "a" * 200 + ".md": "x"}) == 400 and not (cho / "goi-dai").exists()


def test_ten_mang_trung_ten_cua_may_va_tep_bi_khoa_khong_lam_hong_trang(cay, monkeypatch):
    assert cay.goi("POST", "/api/mang-viec", ten="Lưu trữ")["duong"] == "_du-an/luu-tru-viec" and "Lưu trữ" in {m["ten"] for m in _mang(cay)["mang"]}
    that = tep.doc_chu
    monkeypatch.setattr(tep, "doc_chu", lambda p: (_ for _ in ()).throw(PermissionError()) if "ban-hang" in str(p) else that(p))
    assert "Ban hang" in {m["ten"] for m in _mang(cay)["mang"]} and _mang(cay, "ban-hang")["cach_lam"]


def test_xoa_mang_thi_bien_ngay_hoan_tac_thi_ve(cay, p):  # noqa: F811
    p.goto("/#/tep/ke-toan")
    p.get_by_role("button", name="Tuỳ chọn cho Ke toan").click()
    p.get_by_text("Xoá mảng việc").click()
    p.get_by_role("button", name="Xoá", exact=True).last.click()
    mang = p.get_by_role("region", name="Mảng việc")
    expect(mang).to_be_visible()
    expect(mang.get_by_role("link", name="Ke toan")).to_have_count(0)
    p.get_by_role("button", name="Hoàn tác").click()
    expect(p.get_by_role("heading", name="Ke toan")).to_be_visible()
    assert (cay.v / "ke-toan/_du-an/sổ.md").is_file()


def test_chuyen_sang_mang_khac_thi_nguon_van_la_nguon(cay, p):  # noqa: F811
    p.goto("/#/tep/ban-hang")
    p.get_by_role("button", name="Tuỳ chọn cho bảng giá.csv").click()
    p.get_by_text("Chuyển chỗ").click()
    p.get_by_role("button", name="Ke toan › Nguồn").click()
    expect(p.get_by_text("Đã chuyển vào Ke toan › Nguồn.")).to_be_visible()
    assert (cay.v / "ke-toan/_du-lieu/bảng giá.csv").is_file()


def test_the_gui_co_tep_kem_bam_mo_xem_truoc(cay, p):  # noqa: F811
    p.goto("/")
    chu = p.evaluate("""async () => { const { veThamSo } = await import("/web/js/tin.js"); return veThamSo({ to: "a@b.example", attachments: ["ban-hang/_du-an/báo giá Hạnh.md"], cc: ["x@b.example", "y@b.example"] }).innerText; }""")
    assert "Tệp kèm" in chu and "báo giá Hạnh.md" in chu and "_du-an" not in chu and "x@b.example, y@b.example" in chu


def test_thung_rac_goi_mang_viec_bang_ten_nguoi_dat(cay, p):  # noqa: F811
    cay.http.post("/api/tep/xoa", json={"duong": ["ban-hang"]})
    p.goto("/#/tep/" + ":rac".replace(":", "%3A"))
    expect(p.locator(".tep-rac").first).to_contain_text("Bán hàng")


# ---------- cách sắp của harness 30/12/2026: việc nằm trong _du-an, mục Nguồn chỉ chỗ lấy số ----------
def test_viec_trong_du_an_bay_nguon_da_lam_va_cho_lay_so(tl, p):  # noqa: F811
    v = tl.v
    for d, chu in {"_du-lieu/02 Giá/bang-gia.csv": "Ghế,1", "_du-an/bao-gia/QUY-DINH.md": "# Báo giá\nKhi nào: khách hỏi giá\n\n- Hiệu lực 15 ngày.\n\n## Nguồn\n- Giá bán: `_du-lieu/02 Giá/bang-gia.csv`, bản từ 01/12/2026\n"
                   "- Tồn kho: ứng dụng `Google Drive`, bảng Kho\n- Không dùng: `_du-lieu/gia-cu.csv`, đã hết hạn\n- Khách: `_du-lieu/khach.csv`\n",
                   "_du-an/bao-gia/an-phat.docx": "x", "_du-an/bao-gia/2026/le.docx": "x", "_du-an/bao-gia/_du-lieu/rieng.csv": "a", "_du-an/_MUC-LUC.md": "<!-- Máy tự viết -->"}.items():
        (v / d).parent.mkdir(parents=True, exist_ok=True)
        (v / d).write_text(chu, "utf-8")
    m = tl.goi("GET", "/api/mang-viec?duong=_du-an/bao-gia")
    assert (m["ten_mang"], [x["duong"] for x in m["nguon"]], sorted(x["duong"] for x in m["da_lam"]), m["khac"]) == ("Báo giá", ["_du-an/bao-gia/_du-lieu/rieng.csv"], ["_du-an/bao-gia/2026/le.docx", "_du-an/bao-gia/an-phat.docx"], [])
    assert [(x["nhan"], x["ten"], x["duong"], x["con"], x["mat"], x["khong"]) for x in m["lay_so"]] == [
        ("Giá bán", "bang-gia.csv", "_du-lieu/02 Giá/bang-gia.csv", "bản từ 01/12/2026", False, False), ("Tồn kho", "", "", "ứng dụng Google Drive, bảng Kho", False, False),
        ("Không dùng", "gia-cu.csv", "", "đã hết hạn", True, True), ("Khách", "khach.csv", "", "", True, False)]
    dau = tl.goi("GET", "/api/mang-viec")
    assert next(x for x in dau["mang"] if x["duong"] == "_du-an/bao-gia")["quy_dinh"] == 1 and not any("_MUC-LUC" in x["duong"] for k in ("chua_xep", "da_lam", "nguon") for x in dau[k])
    p.goto("/#/tep/_du-an/bao-gia")
    khoi = p.get_by_role("region", name="Nguồn", exact=True)
    expect(khoi.get_by_role("link", name="bang-gia.csv")).to_be_visible()
    expect(khoi.get_by_text("Không thấy tệp này nữa")).to_have_count(1)
    expect(p.get_by_role("region", name="Quy định").get_by_text("Giá bán")).to_have_count(0)


def test_them_quy_dinh_nam_tren_muc_nguon(tl):
    r = tl.goi("POST", "/api/mang-viec", ten="Vận chuyển", khi_nao="giao hàng")
    assert r["duong"] == "_du-an/van-chuyen"
    q = tl.v / "_du-an/van-chuyen/QUY-DINH.md"
    q.write_text(q.read_text("utf-8") + "- Phí: `_du-lieu/phi.csv`\n", "utf-8")
    for chu in ("Giao trong tuần.", "Gọi trước khi giao."):
        tl.goi("POST", "/api/quy-dinh", tep="_du-an/van-chuyen/QUY-DINH.md", chu=chu, cam=[])
    assert q.read_text("utf-8") == "# Vận chuyển\nKhi nào: giao hàng\n\n- Giao trong tuần.\n- Gọi trước khi giao.\n\n## Nguồn\n- Phí: `_du-lieu/phi.csv`\n"
    nhom = next(n for n in tl.goi("GET", "/api/quy-dinh")["nhom"] if n["cho"] == "_du-an/van-chuyen")
    assert [d["chu"] for d in nhom["dong"]] == ["Giao trong tuần.", "Gọi trước khi giao."]


def test_xoa_viec_trong_du_an_bang_explorer_thi_ke_mot_dong(tl):
    import shutil
    from zero import chu_nha
    c = chu_nha.cua(tl.v.parent)
    (tl.v / "_du-an/mua-hang").mkdir(parents=True)
    (tl.v / "_du-an/mua-hang/QUY-DINH.md").write_text("# Mua hàng\n\n- A.\n", "utf-8")
    (tl.v / "_du-an/mua-hang/don.txt").write_text("đơn", "utf-8")
    c.chup("có")
    shutil.rmtree(tl.v / "_du-an/mua-hang")
    assert [(x["ten"], x["so"], x["mang"]) for x in tl.goi("GET", "/api/tep/mat") if "mua-hang" in x["duong"]] == [("Mua hàng", 2, True)]
    tl.http.post("/api/tep/mat/lay-lai", json={"duong": "_du-an/mua-hang"})
    assert (tl.v / "_du-an/mua-hang/don.txt").is_file()


def test_doi_ten_nguon_bang_explorer_thi_mo_trang_la_thay_ten_moi(tl, p):  # noqa: F811
    from zero import chu_nha
    for d, chu in {"_du-lieu/giá thuê.csv": "Bàn,90000", "_du-an/thue-ban/QUY-DINH.md": "# Thuê bàn\nKhi nào: thuê\n\n## Nguồn\n- Giá thuê: `_du-lieu/giá thuê.csv`\n"}.items():
        (tl.v / d).parent.mkdir(parents=True, exist_ok=True)
        (tl.v / d).write_text(chu, "utf-8")
    chu_nha.cua(tl.v.parent).chup("trước khi đổi tên")
    (tl.v / "_du-lieu/giá thuê.csv").rename(tl.v / "_du-lieu/giá thuê 2027.csv")
    [x] = tl.goi("GET", "/api/mang-viec?duong=_du-an/thue-ban")["lay_so"]
    assert (x["ten"], x["mat"]) == ("giá thuê 2027.csv", False)
    p.goto("/#/tep/_du-an/thue-ban")
    duong = p.get_by_role("navigation", name="Đang ở")
    expect(duong.get_by_role("link", name="Tài liệu")).to_be_visible()
    expect(duong.get_by_text("Đã làm ra")).to_have_count(0)


def test_lay_lai_quy_dinh_cu_thi_giu_muc_nguon_dang_co(tl):
    q = tl.v / "_du-an/nguon-hang/QUY-DINH.md"
    q.parent.mkdir(parents=True)
    from zero import chu_nha
    c = chu_nha.cua(tl.v.parent)
    q.write_text("# Nguồn hàng\nKhi nào: nhập\n\n- Hỏi hai nơi.\n- Trả sau.\n", "utf-8")
    c.chup("cũ")
    q.write_text("# Nguồn hàng\nKhi nào: nhập\n\n- Hỏi hai nơi.\n\n## Nguồn\n- `_du-lieu/phi.csv`: phí giao\n- **Giá**: `_du-lieu/a.csv` và `_du-lieu/b.csv`\n---\n", "utf-8")
    nhom = next(n for n in tl.goi("GET", "/api/quy-dinh")["nhom"] if n["cho"] == "_du-an/nguon-hang")
    assert [d["chu"] for d in nhom["dong"]] == ["Hỏi hai nơi."], "tiêu đề Nguồn hàng không phải mục Nguồn"
    assert [(x["nhan"], x["ten"], x["con"], x["mat"]) for x in tl.goi("GET", "/api/mang-viec?duong=_du-an/nguon-hang")["lay_so"]] == [("phí giao", "phi.csv", "", True), ("Giá", "a.csv", "và b.csv", True)]
    [ban] = tl.goi("GET", "/api/quy-dinh/ban?tep=_du-an/nguon-hang/QUY-DINH.md")
    assert tl.http.post("/api/quy-dinh/ban", json={"tep": "_du-an/nguon-hang/QUY-DINH.md", "ma": ban["ma"]}).status_code == 200
    chu = q.read_text("utf-8")
    assert "- Trả sau.\n\n## Nguồn\n- `_du-lieu/phi.csv`" in chu


def test_chuyen_tep_va_ten_cho_theo_cach_sap_moi(tl, p):  # noqa: F811
    tl.goi("POST", "/api/mang-viec", ten="Tuyển người")
    (tl.v / "_du-an/tuyen-nguoi/tin tuyển.docx").write_text("x", "utf-8")
    tl.goi("POST", "/api/mang-viec", ten="Đào tạo")
    p.goto("/#/tep/_du-an/tuyen-nguoi")
    p.get_by_role("button", name="Tuỳ chọn cho tin tuyển.docx").click()
    p.get_by_role("menuitem", name="Chuyển").click()
    p.get_by_role("dialog").get_by_role("button", name="Đào tạo", exact=True).click()
    expect(p.get_by_text("Đã chuyển vào Đào tạo.")).to_be_visible()
    assert (tl.v / "_du-an/dao-tao/tin tuyển.docx").is_file()
