"""Khung trò chuyện: tìm trong mọi cuộc, ghim, cất, thùng rác, chưa đọc; ghim và cảm xúc trên tin; nhắn thêm giữa chừng; tua lại; gợi ý; xuất."""
import json
import time

import pytest

from zero import kho, luot
from zero.mang import tro_chuyen


@pytest.fixture
def bo(tam):
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def cac(k, **q) -> dict[str, dict]:
    return {h["ma"]: h for h in k.http.get("/api/hoi-thoai", params=q).json()}


def cuoi(k, ht: str) -> list[dict]:
    return k.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]


# ---------- danh sách cuộc ----------
def test_tim_ra_dung_tin_trong_moi_cuoc_ke_ca_cuoc_da_cat(tam):
    ht, tin = tam.gui("Bún bò Huế nấu với sả và mắm ruốc")
    tam.nghe(tin)
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Món nước")
    tam.goi("PATCH", f"/api/cuoc/{ht}", cat=True)
    assert ht not in cac(tam) and ht in cac(tam, kho="cat")
    h = cac(tam, tim="mam ruoc")[ht]
    assert "mắm ruốc" in h["doan"] and h["tin"] == tin
    tam.goi("PATCH", f"/api/cuoc/{ht}", cat=False)
    assert ht in cac(tam)


def test_ghim_len_dau_va_xep_lai_duoc(tam):
    a, b, c = (tam.gui(f"cuộc {x}")[0] for x in "abc")
    for m in (a, b):
        tam.goi("PATCH", f"/api/cuoc/{m}", ghim=True)
    assert list(cac(tam))[:2] == [b, a]
    tam.goi("POST", "/api/cuoc/xep", cuoc=[a, b])
    assert list(cac(tam))[:3] == [a, b, c]
    for m in (a, b):
        tam.goi("PATCH", f"/api/cuoc/{m}", ghim=False)


def test_cuoc_mo_ra_ma_chua_gui_duoc_cau_nao_thi_khong_len_danh_sach(tam):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]  # câu đầu gửi đúng lúc rớt mạng
    assert ht not in cac(tam)
    tam.hoi("Giá bún hôm nay thế nào?", ht)
    assert cac(tam)[ht]["ten"] == "Giá bún hôm nay thế nào?"  # có câu rồi thì mang mấy chữ đầu của câu đó


def test_co_cau_tra_loi_moi_thi_chua_doc_toi_khi_mo(tam):
    ht, tin = tam.gui("câu để đọc")
    tam.nghe(tin)
    assert cac(tam)[ht]["chua_doc"]
    tam.goi("PATCH", f"/api/cuoc/{ht}", da_doc=True)
    assert not cac(tam)[ht]["chua_doc"]
    tam.hoi("hỏi thêm", ht)
    assert cac(tam)[ht]["chua_doc"]


def test_thung_rac_giu_30_ngay_roi_bo_han(tam, bo, nhi):
    ht, tin = tam.gui("cuộc sẽ xoá")
    tam.nghe(tin)
    assert "chưa ở thùng rác" in tam.goi("DELETE", f"/api/cuoc/{ht}", ma=409)["loi"]
    tam.goi("DELETE", f"/api/hoi-thoai/{ht}")
    assert ht in cac(tam, kho="rac") and ht not in cac(tam) and ht not in cac(tam, tim="cuộc sẽ xoá")
    tro_chuyen.don_rac()
    assert ht in cac(tam, kho="rac")
    kho.ghi(bo, "UPDATE cuoc SET rac_luc='2026-01-01T00:00:00+07:00' WHERE ma=?", ht)
    tro_chuyen.don_rac()
    assert ht not in cac(tam, kho="rac") and not kho.doc(bo, "SELECT 1 FROM tin WHERE hoi_thoai=?", ht)
    nhi.goi("GET", f"/api/hoi-thoai/{ht}", ma=404)


def test_xuat_ca_cuoc_ra_markdown(tam, nhi):
    ht, tin = tam.gui("Giá phở?")
    tam.nghe(tin)
    r = tam.http.get(f"/api/hoi-thoai/{ht}/xuat")
    assert r.text.startswith("# Giá phở?") and "## Tâm, " in r.text and "## Zero, " in r.text and "Đã nhận: Giá phở?" in r.text and ".md" in r.headers["content-disposition"]
    assert nhi.http.get(f"/api/hoi-thoai/{ht}/xuat").status_code == 404


def test_cau_dau_dai_thi_zero_tu_dat_ten_nguoi_da_doi_thi_thoi(tam, monkeypatch):
    monkeypatch.setattr(tro_chuyen, "DAT_TEN", True)
    dai = "So sánh giúp tôi doanh thu ba quán trong tuần này với tuần trước rồi chỉ ra quán nào giảm"
    ht, tin = tam.gui(dai)
    tam.nghe(tin)
    for _ in range(200):
        if (ten := cac(tam)[ht]["ten"]) == "Doanh thu ba quán":
            break
        time.sleep(0.05)
    assert ten == "Doanh thu ba quán"


# ---------- một tin ----------
def test_ghim_tin_tha_cam_xuc_va_cau_sau_zero_biet(tam, nhi):
    ht, tin = tam.gui("câu hay")
    tam.nghe(tin)
    tam.goi("POST", f"/api/tin/{tin}/ghim", bat=True)
    tam.goi("POST", f"/api/tin/{tin}/cam-xuc", ten="chua_tot")
    t = cuoi(tam, ht)[-1]
    assert t["ghim"] and t["cam_xuc"] == "chua_tot"
    assert 'đã thả "Chưa tốt" cho câu trả lời ngay trước' in tam.hoi("vao", ht)["chu"]
    nhi.goi("POST", f"/api/tin/{tin}/cam-xuc", ma=404, ten="thich")
    tam.goi("POST", f"/api/tin/{tin}/cam-xuc", ma=400, ten="la")


def test_trich_mot_doan_thi_zero_biet_dang_hoi_doan_nao(tam):
    ht, tin = tam.gui("Ba phương án: A, B, C")
    tam.nghe(tin)
    r = tam.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu="vao", trang={"trich": "Phương án B: thuê thêm người"})
    chu = tam.nghe(r["tin_zero"]["ma"])[-1]["tin"]["chu"]
    assert r["tin_nguoi"]["trich"] == "Phương án B: thuê thêm người" and "đang hỏi về đoạn đó:\nPhương án B: thuê thêm người" in chu


# ---------- nhắn thêm khi đang làm ----------
@pytest.mark.parametrize("kieu", ["", " không bước"])
def test_nhan_them_thi_vao_dung_cau_dang_lam(tam, tmp_path, kieu):
    moc = tmp_path / "moc.txt"
    ht, tin = tam.gui(f"doi tep {moc.as_posix()}{kieu}")
    while not luot.dang_chay[tin].vao_viec:
        time.sleep(0.02)
    r = tam.goi("POST", f"/api/hoi-thoai/{ht}/noi", chu="Ghi cả giá sỉ")
    assert "tin_zero" not in r and r["tin_nguoi"]["noi"] == tin
    moc.write_text("x")
    chu = tam.nghe(tin)[-1]["tin"]["chu"]
    assert "Ghi cả giá sỉ" in chu if not kieu else chu == "Đã nhận: Làm theo lời đó rồi viết lại trọn câu trả lời, giữ phần đã đúng, không nhắc tới việc viết lại."
    assert [t["vai"] for t in cuoi(tam, ht)] == ["nguoi", "zero", "nguoi"]
    r = tam.goi("POST", f"/api/hoi-thoai/{ht}/noi", chu="câu sau")  # không còn câu nào đang làm: thành câu mới
    assert tam.nghe(r["tin_zero"]["ma"])[-1]["tin"]["chu"] == "Đã nhận: câu sau"


def test_nhan_them_ma_cau_do_bi_dung_thi_cau_sau_van_nghe_thay(tam, tmp_path):
    ht, tin = tam.gui(f"doi tep {(tmp_path / 'khong-co').as_posix()}")
    while not luot.dang_chay[tin].vao_viec:
        time.sleep(0.02)
    tam.goi("POST", f"/api/hoi-thoai/{ht}/noi", chu="Nhớ trừ đơn huỷ")
    tam.goi("POST", f"/api/tin/{tin}/dung")
    assert "dừng trước khi kịp đọc:\nNhớ trừ đơn huỷ" in tam.hoi("vao", ht)["chu"]
    assert "dừng trước khi kịp đọc" not in tam.hoi("vao", ht)["chu"]


# ---------- tua lại ----------
def test_tua_lai_thanh_nhanh_moi_cuoc_cu_con_nguyen_tep_ve_ban_truoc(tam, nhi):
    ht, a = tam.gui('goi Write {"file_path": "gia.txt", "content": "x"}')
    tam.nghe(a)
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "gia.txt"
    goc.write_text("bản đầu", "utf-8")
    _, b = tam.gui('goi Write {"file_path": "gia.txt", "content": "bản hai"}', ht)
    tam.nghe(b)
    goc.write_text("bản hai", "utf-8")
    cau = cuoi(tam, ht)[2]["ma"]
    assert tam.goi("GET", f"/api/tin/{cau}/tua-lai") == {"tep": ["gia.txt"]}
    nhi.goi("POST", f"/api/tin/{cau}/tua-lai", ma=404, tra_tep=True)
    r = tam.goi("POST", f"/api/tin/{cau}/tua-lai", tra_tep=True)
    assert r["chu"].startswith("goi Write") and r["da_tra"] == ["gia.txt"] and goc.read_text("utf-8") == "bản đầu"
    assert cac(tam)[r["ma"]]["ten"] == "Nhánh: " + cac(tam)[ht]["ten"]
    assert len(cuoi(tam, ht)) == 4 and [t["vai"] for t in cuoi(tam, r["ma"])] == ["nguoi", "zero"]
    nho = tam.hoi("vao", r["ma"])["chu"]
    assert "Hội thoại trước đó" in nho and "bản hai" not in nho


def test_sua_cau_tai_cho_thi_cuoc_khong_doi_ban_cu_vao_da_cat_va_zero_quen_phan_da_bo(tam, nhi):
    ht, a = tam.gui("câu mở đầu riêng")
    tam.nghe(a)
    tam.hoi("câu viết nhầm", ht)
    tam.hoi("câu sau nữa", ht)
    ten, cau, so = cac(tam)[ht]["ten"], cuoi(tam, ht)[2]["ma"], len(cac(tam))
    nhi.goi("POST", f"/api/tin/{cau}/hoi-lai", ma=404, tra_tep=False, chu="x")
    tam.goi("POST", f"/api/tin/{cau}/hoi-lai", ma=400, tra_tep=False, chu="  ")
    r = tam.goi("POST", f"/api/tin/{cau}/hoi-lai", tra_tep=False, chu="câu đã sửa\nvao")
    dap = tam.nghe(r["tin_zero"]["ma"])[-1]["tin"]["chu"]
    assert r["tin_nguoi"]["chu"] == "câu đã sửa\nvao" and "câu mở đầu riêng" in dap and "câu viết nhầm" not in dap
    assert [t["ma"] for t in cuoi(tam, ht)][2:] == [r["tin_nguoi"]["ma"], r["tin_zero"]["ma"]]
    assert len(cac(tam)) == so and cac(tam)[ht]["ten"] == ten
    assert [t["chu"] for t in cuoi(tam, r["ban_truoc"])] == ["câu viết nhầm", "Đã nhận: câu viết nhầm", "câu sau nữa", "Đã nhận: câu sau nữa"]
    assert cac(tam, kho="cat")[r["ban_truoc"]]["ten"] == ten + ", bản trước"


def test_sua_cau_luc_zero_con_dang_tra_loi_thi_dung_cau_do_va_tep_ve_ban_truoc(tam):
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "sua-tai-cho.txt"
    goc.write_text("bản đầu", "utf-8")
    ht, a = tam.gui('goi Write {"file_path": "sua-tai-cho.txt", "content": "x"}')
    tam.nghe(a)
    goc.write_text("bản hai", "utf-8")
    _, b = tam.gui("ngu", ht)
    r = tam.goi("POST", f"/api/tin/{cuoi(tam, ht)[0]['ma']}/hoi-lai", tra_tep=True, chu="noi lại")
    assert tam.nghe(b)[-1]["tin"]["trang_thai"] == "dung" and tam.nghe(r["tin_zero"]["ma"])[-1]["tin"]["chu"] == "lại"
    assert r["da_tra"] == ["sua-tai-cho.txt"] and goc.read_text("utf-8") == "bản đầu" and len(cuoi(tam, ht)) == 2


# ---------- gợi ý ----------
@pytest.mark.parametrize("cau, goi, zero_noi", [
    ("Anh tả tiếp cái bàn ngoài hiên đi anh, lúc đó trời thế nào?", "anh", True), ("Anh thử đổi góc kể nhé anh", "anh", True), ("Chị cho em biết ngân sách", "chị", True),
    ("Em tính lại giúp anh theo giá mới", "anh", False), ("Làm bảng so sánh cho anh", "anh", False), ("Anh muốn thêm đoạn kể về Muối Mây", "anh", False), ("Xuất ra Excel giúp tôi", "", False)])
def test_cau_goi_y_viet_bang_giong_zero_thi_bo(cau, goi, zero_noi):
    from zero.mang import tro_chuyen
    assert tro_chuyen._giong_zero(cau, goi) is zero_noi


def test_goi_y_chi_hoi_model_mot_lan_va_tat_duoc(tam):
    ht, tin = tam.gui("doanh thu tuần này")
    tam.nghe(tin)
    dem = lambda: len((kho.goc / "phien-gia" / "lan-goi-y").read_text())  # noqa: E731
    assert tam.goi("POST", f"/api/tin/{tin}/goi-y")["cau"] == "Xuất ra Excel giúp tôi"
    truoc = dem()
    assert tam.goi("POST", f"/api/tin/{tin}/goi-y")["cau"] == "Xuất ra Excel giúp tôi" and dem() == truoc
    tam.goi("PATCH", "/api/tro-chuyen/dat", goi_y=False)
    assert tam.goi("POST", f"/api/tin/{tin}/goi-y")["cau"] == ""
    tam.goi("PATCH", "/api/tro-chuyen/dat", goi_y=True)


def test_cuoc_cu_tu_ban_truoc_khong_bi_coi_la_chua_doc(tmp_path):
    """Sổ của bản trước mở bằng bản này: cuộc cũ coi như đã đọc, cuộc đã xoá vào thùng rác từ hôm nay."""
    import sqlite3
    con = sqlite3.connect(tmp_path / "so.db")
    con.executescript(kho.NANG_SO[0] + """;INSERT INTO hoi_thoai(ma, nguoi, an, luc) VALUES('a','n',0,'x'),('b','n',1,'x');
        INSERT INTO tin(ma, hoi_thoai, vai, trang_thai, luc) VALUES('t','a','zero','xong','x');""" + tro_chuyen.BANG[0])
    assert con.execute("SELECT cuoc, doc_so FROM cuoc_cua").fetchall() == [("a", 1), ("b", 0)]
    assert len(json.dumps(con.execute("SELECT rac_luc FROM cuoc WHERE ma='b'").fetchone()[0])) > 10
