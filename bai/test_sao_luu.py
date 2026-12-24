"""Sao lưu rồi khôi phục: từng tệp giống hệt, bộ não khác không đụng, bản ở ngoài không mật khẩu thì không đọc được, hỏng thì báo chứ không khôi phục nửa chừng."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

import pytest

from zero import kho, luu, nguoi
from zero.mang import bang_viec, bo_nao, sao_luu


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(scope="module")
def nao_nhi(nhi) -> str:
    return nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def chup_tep(goc) -> dict:
    return {p.relative_to(goc).as_posix(): p.read_bytes() for p in goc.rglob("*") if p.is_file()}


def phuc(tam, ban, ma=200, **kem):
    return tam.goi("POST", "/api/sao-luu/khoi-phuc", ma=ma, ban=ban, **kem)


@pytest.fixture
def du_lieu(tam, nao, nao_nhi):
    tep, nhi_tep = kho.thu_muc_tep(nao), kho.thu_muc_tep(nao_nhi)
    (tep / "Báo giá").mkdir(exist_ok=True)
    (tep / "Báo giá/tháng 12.md").write_bytes("# Giá\r\nPhở 45.000đ\n".encode())
    (tep / "lon.bin").write_bytes(bytes(range(256)) * 20_000)  # hơn một khúc
    (tep / "trong.txt").write_bytes(b"")
    (nhi_tep / "nhi.txt").write_text("của Nhi", "utf-8")
    ht = tam.gui("noi câu trước khi chụp")[0]
    tam.hoi("noi thêm", ht)
    yield tep, nhi_tep, ht


def test_khoi_phuc_mot_bo_nao_giong_tung_tep_va_doi_y_quay_lai_duoc(tam, nao, nao_nhi, du_lieu):
    tep, nhi_tep, ht = du_lieu
    lan = tam.goi("POST", "/api/sao-luu")
    ban, truoc = lan["trong"]["ban"], chup_tep(tep)
    assert not lan["trong"]["loi"] and lan["trong"]["bo_lai"] == []
    (tep / "Báo giá/tháng 12.md").write_text("ghi đè nhầm", "utf-8")
    (tep / "lon.bin").unlink()
    (tep / "moi.txt").write_text("có sau", "utf-8")
    (nhi_tep / "nhi.txt").write_text("Nhi sửa tiếp", "utf-8")
    sau, ht2 = chup_tep(tep), tam.gui("noi câu sau khi chụp")[0]
    tam.hoi("noi xong", ht2)
    r = phuc(tam, ban, bo_nao=nao)
    assert chup_tep(tep) == truoc and r["bo"] == 1
    assert (nhi_tep / "nhi.txt").read_text("utf-8") == "Nhi sửa tiếp"
    cuoc = {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}
    assert ht in cuoc and ht2 not in cuoc
    assert bang_viec.che_do(nao) == "tat" and bang_viec.che_do(nao_nhi) == "chay"  # để việc theo lịch khỏi làm lại
    phuc(tam, r["truoc"], bo_nao=nao)
    assert chup_tep(tep) == sau and ht2 in {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}


def test_chi_chep_phan_moi_va_mo_lai_thu_duoc(tam, du_lieu):
    tep, *_ = du_lieu
    tam.goi("POST", "/api/sao-luu")
    khoi = {p for p in luu.trong_may().goc.glob("khoi/*/*")}
    (tep / "them.txt").write_text("một tệp mới", "utf-8")
    luu.chup("tay")
    moi = {p for p in luu.trong_may().goc.glob("khoi/*/*")} - khoi
    assert sum(p.stat().st_size for p in moi) < 1_000_000 and len(moi) <= 5  # tệp mới và các sổ vừa đổi
    kq = tam.goi("POST", "/api/sao-luu/thu")["thu_trong"]
    assert not kq["loi"] and kq["so_tep"] >= 7


def test_ban_hong_thi_bao_va_khong_khoi_phuc_nua_chung(tam, nao, du_lieu):
    tep, *_ = du_lieu
    ban = luu.chup("tay")["ten"]
    dau = luu.trong_may().lay(ban)["tep"][f"bo_nao/{nao}/tep/lon.bin"][0]
    khoi = luu.trong_may()._cho(dau)
    lanh = khoi.read_bytes()
    khoi.write_bytes(lanh[:-40] + bytes(40))
    (tep / "lon.bin").write_bytes(b"khac")
    (tep / "Báo giá/tháng 12.md").write_text("đang dùng", "utf-8")
    try:
        assert tam.goi("POST", "/api/sao-luu/thu")["thu_trong"]["loi"]
        assert any(b["tieu_de"] == "Mở thử bản trong máy chưa được" for b in tam.goi("GET", "/api/bao")["ds"])
        assert "hỏng" in phuc(tam, ban, 409, bo_nao=nao)["loi"]
        assert (tep / "Báo giá/tháng 12.md").read_text("utf-8") == "đang dùng" and (tep / "lon.bin").read_bytes() == b"khac"
    finally:
        khoi.write_bytes(lanh)


def test_ban_ngoai_ma_hoa_va_mo_duoc_o_may_moi(tam, nhi, nao, du_lieu, tmp_path, monkeypatch):
    tep, nhi_tep, ht = du_lieu
    (tep / "Báo giá/tháng 12.md").write_text("Phở bò giá bí mật", "utf-8")
    nhi.goi("PUT", "/api/sao-luu/ngoai", ma=403, thu_muc=str(tmp_path), mat_khau="mat khau dai")
    tam.goi("PUT", "/api/sao-luu/ngoai", ma=400, thu_muc=str(tmp_path), mat_khau="ngan")
    tam.goi("PUT", "/api/sao-luu/ngoai", ma=400, thu_muc=str(kho.goc / "bo_nao"), mat_khau="mat khau dai")
    noi = kho.Path(tam.goi("PUT", "/api/sao-luu/ngoai", thu_muc=str(tmp_path), mat_khau="mat khau dai")["thu_muc"])
    lan = tam.goi("POST", "/api/sao-luu")
    assert not lan["ngoai"]["loi"] and lan["ngoai"]["khoi"] > 5
    het = b"".join(p.read_bytes() for p in noi.rglob("*") if p.is_file())
    assert "bí mật".encode() not in het and b"SQLite" not in het and b"so.db" not in het
    assert not tam.goi("POST", "/api/sao-luu/thu")["thu_ngoai"]["loi"]
    tam.goi("POST", "/api/sao-luu/xem", ma=403, thu_muc=str(tmp_path), mat_khau="sai mat khau")
    ban = tam.goi("POST", "/api/sao-luu/xem", thu_muc=str(tmp_path), mat_khau="mat khau dai")[0]["ten"]
    truoc, truoc_nhi = chup_tep(tep), chup_tep(nhi_tep)
    cu, bi_mat = kho.goc, (kho.goc / "khoa.bin").read_bytes()
    try:  # máy mới: Zero vừa cài, một tài khoản trống
        kho.dat_goc(tmp_path / "may-moi")
        n = nguoi.tao("Tâm", "khac", "Mới", la_chu=True)
        moi = nguoi.bo_nao_cua(n["ma"])[0]["ma"]
        luu.khoi_phuc(luu.KhoLuu(noi, luu.khoa_tu_mat_khau(noi, "mat khau dai")), ban)
        assert chup_tep(kho.goc / "bo_nao" / nao / "tep") == truoc
        assert any(chup_tep(p) == truoc_nhi for p in kho.goc.glob("bo_nao/*/tep"))
        assert nguoi.dang_nhap("Tâm", "mat khau") and {x["ten"] for x in nguoi.danh_sach()} == {"Tâm", "Nhi"}
        assert (kho.goc / "khoa.bin").read_bytes() == bi_mat and moi not in kho.moi_bo_nao()
        assert kho.mot(nao, "SELECT 1 FROM hoi_thoai WHERE ma=?", ht)
    finally:
        kho.dat_goc(cu)
    tam.goi("DELETE", "/api/sao-luu/ngoai")


def test_chuong_trinh_khac_dang_giu_so_thi_chua_doi_gi(tam, nao, du_lieu, monkeypatch):
    tep, *_ = du_lieu
    ban = luu.chup("tay")["ten"]
    (tep / "trong.txt").write_text("đang dùng", "utf-8")
    monkeypatch.setattr(kho, "time", type("Gio", (), {"monotonic": staticmethod(iter(range(0, 9999, 20)).__next__), "sleep": staticmethod(lambda _: None)}))
    with closing(sqlite3.connect(kho.goc / "bo_nao" / nao / "so.db")) as con:
        con.execute("SELECT count(*) FROM tin").fetchone()
        assert "chương trình khác" in phuc(tam, ban, 409, bo_nao=nao)["loi"]
    monkeypatch.undo()
    assert (tep / "trong.txt").read_text("utf-8") == "đang dùng" and tam.goi("GET", "/api/hoi-thoai")
    phuc(tam, ban, bo_nao=nao)
    assert (tep / "trong.txt").read_bytes() == b""


def test_bo_nao_mo_tu_thu_muc_co_san(tam, tmp_path):
    (tmp_path / "ghi.md").write_text("bản đầu", "utf-8")
    ma = tam.goi("POST", "/api/bo-nao", thu_muc=str(tmp_path))["ma"]
    ban = luu.chup("tay")["ten"]
    (tmp_path / "ghi.md").write_text("bản sai", "utf-8")
    phuc(tam, ban, bo_nao=ma)
    assert (tmp_path / "ghi.md").read_text("utf-8") == "bản đầu"
    # Ổ đĩa chưa cắm lúc chụp: phần đã chụp lần trước vẫn theo sang bản mới, và nói ra
    ben = tmp_path.with_name("rut-ra")
    tmp_path.rename(ben)
    b = luu.chup("tay")
    assert f"ngoai/{ma}/ghi.md" in luu.trong_may().lay(b["ten"])["tep"] and str(tmp_path) in [x[0] for x in b["bo_lai"]]
    phuc(tam, ban, 409, bo_nao=ma)
    ben.rename(tmp_path)


def test_lay_lai_bo_nao_da_xoa_han(tam, nao):
    ma = tam.goi("POST", "/api/bo-nao", ten="Thử nghiệm")["ma"]
    (kho.thu_muc_tep(ma) / "a.txt").write_text("còn đây", "utf-8")
    ban = luu.chup("tay")["ten"]
    kho.ghi("", "UPDATE bo_nao SET xoa_luc='2026-01-01' WHERE ma=?", ma)
    bo_nao.bo_han()  # quá 30 ngày trong thùng rác
    assert not (kho.goc / "bo_nao" / ma).exists()
    phuc(tam, ban, bo_nao=ma)
    assert ma in {b["ma"] for b in tam.goi("GET", "/api/toi")["bo_nao"]} and (kho.thu_muc_tep(ma) / "a.txt").read_text("utf-8") == "còn đây"


def test_giu_theo_tang_va_het_sau_ba_muoi_ngay():
    nay = datetime(2026, 12, 24, 3).astimezone()
    ds = [{"ten": f"d{i}", "luc": (nay - timedelta(days=i)).isoformat(), "vi": "dem", "chi_so": False} for i in range(60)]
    ds += [{"ten": f"t{i}", "luc": (nay - timedelta(days=i, hours=1)).isoformat(), "vi": "tay", "chi_so": False} for i in (1, 20, 31)]
    giu = luu.giu_lai(ds, nay)
    assert {f"d{i}" for i in range(7)} <= giu and {"t1", "t20"} <= giu and "t31" not in giu
    tuan = sorted(int(t[1:]) for t in giu if t[0] == "d" and int(t[1:]) >= 7)
    assert 3 <= len(tuan) <= 5 and max(tuan) <= 30 and all(b - a == 7 for a, b in zip(tuan[1:], tuan[2:]))
    assert luu.giu_lai([ds[50]], nay) == {"d50"}  # chỉ còn một bản cũ thì không bỏ


def test_ban_sao_luu_kieu_cu_van_khoi_phuc_duoc(tam, nao):
    m = kho.goc / "sao_luu" / "2026-12-20"
    (m / "bo_nao" / nao).mkdir(parents=True)
    for t in ("he_thong.db", f"bo_nao/{nao}/so.db"):
        with closing(sqlite3.connect(kho.goc / t)) as a, closing(sqlite3.connect(m / t)) as b:
            a.backup(b)
    with closing(sqlite3.connect(m / f"bo_nao/{nao}/so.db")) as con:
        con.execute("UPDATE hoi_thoai SET ten='tên hồi đó'")
        con.commit()
    assert luu.nhan_ban_cu() == 1 and not m.exists()
    phuc(tam, "2026-12-20_020000-cu", bo_nao=nao)
    assert {h["ten"] for h in tam.goi("GET", "/api/hoi-thoai")} == {"tên hồi đó"}
    assert kho.mot("", "SELECT 1 FROM nguoi WHERE ten='Tâm'")


def test_moi_dem_mot_ban_may_tat_thi_luc_mo_lam_bu(tam):
    nay = datetime.now().astimezone().replace(hour=9)
    if not sao_luu.toi_han(nay):
        luu.trong_may().bot(set())
    assert sao_luu.toi_han(nay)
    luu.chup("mo", chi_so=True)
    assert sao_luu.toi_han(nay)  # bản chỉ có sổ không tính là bản của đêm
    luu.chup("dem")
    assert not sao_luu.toi_han(datetime.now().astimezone()) and sao_luu.toi_han(datetime.now().astimezone() + timedelta(days=1, hours=3))
    assert json.dumps(tam.goi("GET", "/api/sao-luu")["ban"])
