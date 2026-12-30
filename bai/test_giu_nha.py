"""Lỡ tay xoá, đổi tên, cắt cụt bằng Explorer: Zero tự dựng lại, không quên thư đã gửi, không mất tài liệu."""
import json
import os
import random
import shutil
import stat
import threading
import time

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import chu_nha, giu_nha, kho
from zero.loi import Loi
from zero.mang import thu_muc

KHACH = "hanh@anphat.example"


def _go(f, q, _):
    os.chmod(q, stat.S_IWRITE)
    f(q)


def xoa(p) -> None:
    shutil.rmtree(p, onexc=_go) if p.is_dir() else p.unlink(missing_ok=True)


CAY = {"ban-hang/QUY-DINH.md": '# Bán hàng\n\n- Giữ giá. [khoá: cấm "bao đậu"]\n', "ban-hang/_du-lieu/giá.csv": "Ghế,1250000\n", "ban-hang/_du-an/thư.md": "Kính gửi"}


@pytest.fixture
def n(tam):
    """Một thư mục trợ lý đã gửi một thư, có tài liệu, đã có bản thứ hai."""
    toi = tam.goi("GET", "/api/toi")
    tam.ma, tam.bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"]
    tam.nha = thu_muc.nha(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    tam.v = tam.nha / "cong-viec"
    for d, chu in CAY.items():
        (tam.v / d).parent.mkdir(parents=True, exist_ok=True)
        (tam.v / d).write_text(chu, "utf-8")
    c = chu_nha.cua(tam.nha)
    if "Báo giá ghế" not in c.xem_so("Báo giá ghế"):
        _gui(tam, "g1")
    c.chup("sẵn sàng")
    giu_nha.chep(tam.nha)
    yield tam
    thu_muc.giu(tam.bo)


def _gui(n, ma: str) -> str:
    """'cho' là cổng mở, 'chan' là đã gửi y hệt rồi."""
    c = chu_nha.cua(n.nha)
    q = c.xin("p", "l", ma, "mcp__thu__send_mail", {"to": KHACH, "subject": "Báo giá ghế"}, kenh="thu")
    if q.kieu == "hoi" and c.da_bam(ma, True).kieu == "cho":
        c.ket_qua(ma, "OK")
    return q.kieu


def _con_du(n) -> None:
    thu_muc.giu(n.bo)
    assert _gui(n, "lai" + str(time.monotonic_ns())) == "chan", "quên thư đã gửi là gửi lần hai"
    assert (n.v / "ban-hang/_du-lieu/giá.csv").read_text("utf-8") == "Ghế,1250000\n" and "Không thương lượng" in (n.v / "CLAUDE.md").read_text("utf-8")


def _chuong(n) -> int:
    return json.dumps(n.goi("GET", "/api/bao"), ensure_ascii=False).count("Zero vừa tự sửa thư mục trợ lý")


PHA = {
    "xoá sổ đã gửi": lambda n: xoa(n.nha / "canh-giu/so.jsonl"),
    "cắt cụt sổ": lambda n: (n.nha / "canh-giu/so.jsonl").write_bytes((n.nha / "canh-giu/so.jsonl").read_bytes()[:50]),
    "xoá kho bản cũ": lambda n: xoa(n.nha / "canh-giu/kho.git"),
    "xoá ruột kho bản cũ": lambda n: xoa(n.nha / "canh-giu/kho.git/objects"),
    "xoá nửa ruột kho": lambda n: [xoa(p) for p in sorted((n.nha / "canh-giu/kho.git/objects").iterdir())[::2]],
    "cụt chỉ mục kho": lambda n: (n.nha / "canh-giu/kho.git/index").write_bytes(b"DIRC"),
    "xoá quy định chung và canh.py": lambda n: (xoa(n.v / "QUY-DINH.md"), xoa(n.nha / "canh-giu/canh.py")),
    "xoá canh.py": lambda n: xoa(n.nha / "canh-giu/canh.py"),
    "làm rỗng canh.py": lambda n: (n.nha / "canh-giu/canh.py").write_text(""),
    "xoá bản đối chiếu": lambda n: xoa(n.nha / "canh-giu/ban-goc"),
    "xoá cả canh-giu": lambda n: xoa(n.nha / "canh-giu"),
    "xoá cả cong-viec": lambda n: xoa(n.v),
    "xoá cả thư mục": lambda n: xoa(n.nha),
    "đổi tên cả thư mục": lambda n: n.nha.rename(n.nha.with_name("tro ly cua toi")),
    "đổi tên cong-viec": lambda n: n.v.rename(n.nha / "tài liệu"),
    "xoá phần mặc định": lambda n: xoa(n.v / "_skill/mac-dinh"),
}


@pytest.mark.parametrize("cach", PHA)
def test_pha_kieu_nao_cung_tu_hoi_phuc(n, cach):
    c = chu_nha.cua(n.nha)
    (n.v / "QUY-DINH.md").write_text("# Quy định của bạn\n\n- Xưng em.\n", "utf-8")
    c.chup("trước khi phá")
    giu_nha.chep(n.nha)
    dau, bao = giu_nha._dau_kho(n.nha / "canh-giu/kho.git"), _chuong(n)
    PHA[cach](n)
    _con_du(n)
    assert "- Xưng em." in (n.v / "QUY-DINH.md").read_text("utf-8")
    (n.v / "ban-hang/sau.txt").write_text(cach, "utf-8")
    c.chup("sau khi phá")
    giu_nha.chep(n.nha)
    for g in (n.nha / "canh-giu/kho.git", giu_nha.cho_giu(n.nha) / "kho.git"):
        assert giu_nha._co_lan_chup(g, dau) and giu_nha._lanh(g), "lịch sử cũ còn đủ ở cả hai nơi"
    assert c.cac_ban(["ban-hang/sau.txt"]), "vẫn chụp được lần mới"
    if cach not in ("xoá phần mặc định", "cụt chỉ mục kho"):
        assert _chuong(n) == bao + 1


def test_so_mat_giua_luot_thi_cong_gui_van_nho(n):
    xoa(n.nha / "canh-giu/so.jsonl")
    assert _gui(n, "giua") == "chan"


def test_so_bi_cat_roi_ghi_tiep_thi_gop_ca_hai_phan(n):
    so = n.nha / "canh-giu/so.jsonl"
    truoc = so.read_bytes().splitlines()
    so.write_bytes(b'{"luc": "2026-12-30 10:00:00", "buoc": "nho", "phien": "sau-khi-mat", "chu": "x"}\n')
    assert giu_nha.giu_so(n.nha)
    sau = so.read_bytes().splitlines()
    assert sau[: len(truoc)] == truoc and b"sau-khi-mat" in sau[-1] and (giu_nha.cho_giu(n.nha) / "so.jsonl").read_bytes() == so.read_bytes()


def test_kho_moi_tinh_do_harness_tao_lai_thi_lich_su_cu_van_ve(n):
    c, d = chu_nha.cua(n.nha), "ban-hang/_du-lieu/lịch sử.txt"
    for chu in ("một", "hai"):
        (n.v / d).write_text(chu, "utf-8")
        c.chup(chu)
    giu_nha.chep(n.nha)
    xoa(n.nha / "canh-giu/kho.git")
    for chu in ("ba", "bốn"):
        (n.v / d).write_text(chu, "utf-8")
        c.chup("harness đã tự tạo kho trống")
    thu_muc.giu(n.bo)
    con = {c.doc_ban(b["ma"], [d]).decode() for b in c.cac_ban([d])}
    assert {"một", "hai", "ba"} <= con, "bản trước khi mất kho và bản ở giữa đều tra được"


def test_con_nguyen_thi_soat_nhanh(n):
    thu_muc.giu(n.bo)
    luc = time.perf_counter()
    for _ in range(5):
        assert giu_nha.soat(n.nha.name, lambda: pytest.fail("còn nguyên mà lại cài")) == []
    assert (time.perf_counter() - luc) / 5 < 0.2


def test_ban_sao_cu_nguoi_dung_chep_ra_khong_thanh_ban_chinh(n):
    """Chép cả thư mục để dành, làm tiếp, rồi lỡ xoá bản chính: phải dựng từ kho, không lấy bản để dành cũ."""
    for cu, sao in ((n.nha, n.nha.with_name("tro ly - sao luu")), (n.v, n.nha / "cong-viec - Copy")):
        (n.v / "ban-hang/_du-lieu/giá.csv").write_text("Ghế,1\n", "utf-8")
        chu_nha.cua(n.nha).chup("giá cũ")
        shutil.copytree(cu, sao)
        (n.v / "ban-hang/_du-lieu/giá.csv").write_text("Ghế,1250000\n", "utf-8")
        chu_nha.cua(n.nha).chup("giá mới")
        giu_nha.chep(n.nha)
        xoa(cu)
        _con_du(n)
        assert (sao / ("cong-viec" if cu == n.nha else "") / "ban-hang/_du-lieu/giá.csv").read_text("utf-8") == "Ghế,1\n", "bản để dành vẫn nguyên"
        xoa(sao)


def test_so_mat_dung_luc_thu_dang_di(n):
    c = chu_nha.cua(n.nha)
    c.xin("p", "l", "dang-di", "mcp__thu__send_mail", {"to": KHACH, "subject": "Đang đi"}, kenh="thu")
    assert c.da_bam("dang-di", True).kieu == "cho"
    xoa(n.nha / "canh-giu/so.jsonl")
    c.ket_qua("dang-di", "OK")
    thu_muc.giu(n.bo)
    assert "Đang đi" in c.xem_so("Đang đi") and c.xin("p", "l", "lai", "mcp__thu__send_mail", {"to": KHACH, "subject": "Đang đi"}, kenh="thu").kieu == "chan"


def test_mo_trang_dung_luc_len_ban_moi_thi_khong_treo(n):
    """Hai khoá lấy ngược thứ tự nhau là đợi nhau mãi."""
    kho.ghi("", "UPDATE tl_nha SET ban='cu' WHERE bo_nao=?", n.bo)
    (n.nha / "canh-giu/canh.py").write_text("", "utf-8")
    viec = [threading.Thread(target=f, args=(n.bo,), daemon=True) for f in (thu_muc.dung, thu_muc.giu, thu_muc.giu, thu_muc.dung)]
    for v in viec:
        v.start()
    for v in viec:
        v.join(30)
    assert not any(v.is_alive() for v in viec) and giu_nha._canh_con_nguyen(n.nha / "canh-giu")


def test_so_bi_chuong_trinh_khac_giu_thi_bao_chu_khong_treo(n, monkeypatch):
    monkeypatch.setattr(giu_nha, "CHO_SO", .3)
    with giu_nha._khoa_so(n.nha / "canh-giu"):
        with pytest.raises(Loi):
            giu_nha.soat(n.nha.name, lambda: True)


def test_tao_lai_tep_tung_xoa_trong_zero_roi_mat_thi_van_bao(n):
    d = "ban-hang/_du-lieu/lại.txt"
    c = chu_nha.cua(n.nha)
    (n.v / d).write_text("đời một của tệp này", "utf-8")
    n.http.post("/api/tep/xoa", json={"duong": [d]})
    time.sleep(2.1)
    (n.v / d).write_text("đời hai, khác hẳn đời trước", "utf-8")
    c.chup("có lại")
    xoa(n.v / d)
    assert d in {x["duong"] for x in _mat(n)}
    assert n.http.post("/api/tep/mat/lay-lai", json={"duong": d}).json() == {"so": 1}
    assert (n.v / d).read_text("utf-8") == "đời hai, khác hẳn đời trước"


@pytest.mark.skipif(os.name != "nt", reason="thuộc tính ẩn của Windows")
def test_phan_canh_la_thu_muc_an(n):
    assert all(p.stat().st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN for p in (n.nha / "canh-giu", giu_nha.cho_giu(n.nha).parent))


def test_nhieu_lan_pha_ngau_nhien(n):
    """Lần nào Zero cũng mở được, cổng vẫn nhớ thư đã gửi, và tệp bị mất thì lấy lại được."""
    r, c = random.Random(7), chu_nha.cua(n.nha)
    for i in range(int(os.environ.get("ZERO_PHA", 40))):  # đủ 200 lần thì đặt ZERO_PHA=200, mất chừng một phút rưỡi
        cac = [p for p in n.nha.rglob("*") if "objects" not in p.parts]
        for p in r.sample(cac, min(3, len(cac))):
            if not p.exists():
                continue
            try:
                match r.randrange(3):
                    case 0:
                        xoa(p)
                    case 1:
                        p.rename(p.with_name(p.name + "~"))
                    case 2 if p.is_file():
                        os.chmod(p, stat.S_IWRITE)
                        p.write_bytes(p.read_bytes()[: p.stat().st_size // 2])
            except OSError:
                continue
        thu_muc.giu(n.bo)
        assert n.v.is_dir() and giu_nha._canh_con_nguyen(n.nha / "canh-giu"), i
        if i % 10 == 0:
            (n.v / "dấu.txt").write_text(str(i), "utf-8")
            c.chup("dấu")
            assert (c.doc_ban(c.cac_ban(["dấu.txt"])[0]["ma"], ["dấu.txt"])) == str(i).encode(), "phá xong vẫn chụp được"
        if i % 20 == 0:
            assert _gui(n, f"r{i}") == "chan", i
    for p in [p for p in n.v.rglob("*") if p.name.endswith("~")]:
        xoa(p) if p.exists() else None
    assert "giá.csv" in c._git("log", "--name-only", "--format=").decode(), "lịch sử còn nguyên để lấy lại"


# ---------- tài liệu bị xoá bằng Explorer ----------
def _mat(n) -> list[dict]:
    return n.goi("GET", "/api/tep/mat")


def test_xoa_ca_mang_bang_explorer_thi_bao_va_lay_lai_du(n, p):  # noqa: F811
    n.goi("POST", "/api/hoi-thoai")
    xoa(n.v / "ban-hang")
    for d, chu in CAY.items():
        (n.v / d).parent.mkdir(parents=True, exist_ok=True)
        (n.v / d).write_text(chu, "utf-8")
    chu_nha.cua(n.nha).chup("chỉ còn ba tệp")
    xoa(n.v / "ban-hang")
    assert [(x["ten"], x["so"], x["mang"]) for x in _mat(n) if x["duong"] == "ban-hang"] == [("Bán hàng", 3, True)]
    p.goto("/#/tep")
    khoi = p.get_by_role("region", name="Vừa bị xoá")
    expect(khoi.get_by_text("Cả mảng việc, 3 tệp")).to_be_visible()
    khoi.get_by_role("button", name="Lấy lại Bán hàng").click()
    expect(p.get_by_role("region", name="Mảng việc").get_by_role("link", name="Bán hàng")).to_be_visible()
    expect(khoi).to_have_count(0)
    assert (n.v / "ban-hang/_du-lieu/giá.csv").read_text("utf-8") == "Ghế,1250000\n" and "bao đậu" in (n.v / "ban-hang/QUY-DINH.md").read_text("utf-8")


def test_mat_mot_tep_thi_nam_trong_thung_rac_noi_co_y_thi_thoi_nhac(n, p):  # noqa: F811
    xoa(n.v / "ban-hang/_du-an/thư.md")
    p.goto("/#/tep/%3Arac")
    khoi = p.get_by_role("region", name="Xoá ngoài Zero")
    expect(khoi.get_by_text("thư.md", exact=True)).to_be_visible()
    khoi.get_by_role("listitem").filter(has=p.get_by_text("thư.md", exact=True)).get_by_role("button", name="Tôi cố ý xoá").click()
    expect(p.get_by_text("Đã hiểu, Zero không nhắc nữa.")).to_be_visible()
    assert "ban-hang/_du-an/thư.md" not in {x["duong"] for x in _mat(n)}


def test_doi_cho_doi_ten_hay_xoa_trong_zero_thi_khong_coi_la_mat(n):
    (n.v / "ban-hang/_du-lieu/dời.txt").write_text("nội dung riêng của tệp dời", "utf-8")
    (n.v / "ban-hang/_du-lieu/bỏ.txt").write_text("nội dung riêng của tệp bỏ", "utf-8")
    chu_nha.cua(n.nha).chup("có hai tệp")
    (n.v / "ban-hang/_du-lieu/dời.txt").rename(n.v / "ban-hang/_du-lieu/tên mới.txt")
    n.http.post("/api/tep/xoa", json={"duong": ["ban-hang/_du-lieu/bỏ.txt"]})
    assert not {"ban-hang/_du-lieu/dời.txt", "ban-hang/_du-lieu/bỏ.txt"} & {x["duong"] for x in _mat(n)}
    assert n.http.post("/api/tep/mat/lay-lai", json={"duong": "../canh-giu"}).status_code == 404


def test_khoa_go_do_thi_khong_luu_viet_sai_ngoai_zero_thi_bao(n, p):  # noqa: F811
    for chu in ("Giữ giá [khoá: cấm bao đậu]", 'Giữ giá [khoá "bao đậu"', "Giữ giá [khóa: có \"báo giá\"]"):
        assert n.http.post("/api/quy-dinh", json={"tep": "ban-hang/QUY-DINH.md", "chu": chu, "cam": []}).status_code == 400, chu
    assert n.http.post("/api/quy-dinh", json={"tep": "ban-hang/QUY-DINH.md", "chu": 'Ghi hạn [khoá: có "báo giá" thì phải có "hiệu lực"]', "cam": []}).status_code == 200
    (n.v / "ban-hang/QUY-DINH.md").write_text("# Bán hàng\n\n- Giữ giá. [khoá: cấm bao đậu]\n", "utf-8")
    p.goto("/#/bai-hoc")
    expect(p.get_by_text("viết dở nên máy chưa chặn được gì")).to_be_visible()


# ---------- những chỗ người cố phá đã phá được ----------
def test_mat_ca_ban_du_phong_thi_noi_thang_chu_khong_im(n):
    xoa(n.nha)
    xoa(giu_nha.cho_giu(n.nha))
    thu_muc.giu(n.bo)
    assert (n.v / "CLAUDE.md").is_file() and "Sao lưu để lấy lại" in json.dumps(n.goi("GET", "/api/bao"), ensure_ascii=False)


def test_sua_tay_mot_dong_trong_so_thi_theo_ban_du_phong(n):
    so, c = n.nha / "canh-giu/so.jsonl", chu_nha.cua(n.nha)
    giu_nha.chep(n.nha)
    dung_ = so.read_bytes()
    so.write_bytes(dung_.replace(b"OK", b"KO", 1).replace(b'"buoc": "tra"', b'"buoc":  "tra"', 1))
    thu_muc.giu(n.bo)
    assert so.read_bytes() == dung_ and next(v for v in c.viec_ra_ngoai() if v["vao"].get("subject") == "Báo giá ghế" and v["tinh_trang"] == "tra")


def test_hai_mang_co_tep_giong_het_xoa_mot_ben_van_bao(n):
    for m in ("ke-toan", "kho"):
        (n.v / m / "_du-lieu").mkdir(parents=True, exist_ok=True)
        (n.v / m / "_du-lieu/chung.csv").write_text("nội dung y hệt ở hai mảng", "utf-8")
    chu_nha.cua(n.nha).chup("hai mảng")
    xoa(n.v / "ke-toan/_du-lieu/chung.csv")
    assert "ke-toan/_du-lieu/chung.csv" in {x["duong"] for x in _mat(n)}
    xoa(n.v / "kho")
    xoa(n.v / "ke-toan")
    _mat(n)
    for m in ("kho", "ke-toan", "ke-toan/_du-lieu/chung.csv"):
        n.http.post("/api/tep/mat/lay-lai", json={"duong": m})
    assert (n.v / "ke-toan/_du-lieu/chung.csv").is_file() and (n.v / "kho/_du-lieu/chung.csv").is_file()


def test_mo_trang_hay_hoi_ngay_sau_khi_xoa_thi_khong_bao_loi_do(n):
    xoa(n.v)
    assert n.http.get("/api/tep/mo").status_code == 200 and (n.v / "ban-hang/_du-lieu/giá.csv").is_file()
    xoa(n.nha)
    assert n.hoi("chào")["trang_thai"] == "xong"


def test_windows_de_lai_thu_muc_rong_thi_van_coi_la_mat(n):
    for p in [p for p in n.v.rglob("*") if p.is_file()]:
        os.chmod(p, stat.S_IWRITE)
        p.unlink()
    thu_muc.giu(n.bo)
    assert (n.v / "ban-hang/_du-lieu/giá.csv").is_file()


def test_bo_may_quy_dinh_lien_thi_quay_ve_duoc_ca_nhom(n, p):  # noqa: F811
    qd = n.v / "ban-hang/QUY-DINH.md"
    qd.write_text("# Bán hàng\n\n- Một.\n- Hai.\n- Ba.\n", "utf-8")
    chu_nha.cua(n.nha).chup("ba quy định")
    for _ in range(3):
        x = next(g for g in n.goi("GET", "/api/quy-dinh")["nhom"] if g["cho"] == "ban-hang")["dong"][0]
        n.goi("DELETE", "/api/quy-dinh", tep="ban-hang/QUY-DINH.md", so=x["so"], goc=x["goc"])
    p.goto("/#/bai-hoc")
    p.get_by_role("button", name="Các bản trước của quy định Bán hàng").click()
    p.get_by_role("dialog").get_by_role("listitem").filter(has_text="Một.").filter(has_text="Ba.").get_by_role("button", name="Dùng lại bản này").first.click()
    expect(p.get_by_text("Đã dùng lại bản cũ.")).to_be_visible()
    assert [d for d in qd.read_text("utf-8").splitlines() if d.startswith("- ")] == ["- Một.", "- Hai.", "- Ba."]


def test_zero_doc_duoc_quy_dinh_cu_khi_nguoi_nho(n):
    qd, c = n.v / "ban-hang/QUY-DINH.md", chu_nha.cua(n.nha)
    qd.write_text("# Bán hàng\n\n- Quy định sắp bị đè.\n", "utf-8")
    c.chup("có")
    ma = c.cac_ban(["ban-hang/QUY-DINH.md"])[0]["ma"].removeprefix("git-")
    qd.write_text("# Bán hàng\n\n- Khác hẳn.\n", "utf-8")
    kq = n.hoi("zero old_versions " + json.dumps({"version": ma, "path": "ban-hang/QUY-DINH.md"}))["chu"]
    assert "Quy định sắp bị đè." in kq and "CHƯA đưa về" in kq and "Khác hẳn" in qd.read_text("utf-8")


def test_mat_quy_dinh_thi_bao_chuong_dung_mot_lan(n):
    xoa(n.v / "ban-hang/QUY-DINH.md")
    chu_nha.cua(n.nha).chup("mất")
    dem = lambda: json.dumps(n.goi("GET", "/api/bao"), ensure_ascii=False).count("Không thấy quy định của Ban hang nữa")  # noqa: E731
    truoc = dem()
    thu_muc.bao_mat(n.bo)
    thu_muc.bao_mat(n.bo)
    assert dem() == truoc + 1


def test_ten_mang_trung_ten_phan_canh_van_tao_duoc(n):
    assert n.goi("POST", "/api/mang-viec", ten="Canh giữ")["duong"] == "_du-an/canh-giu-viec"
