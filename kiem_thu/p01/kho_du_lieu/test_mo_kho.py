"""T1.16: mở bất kỳ kho nào mà không đưa ra người đang dùng thì không mở được. Kèm: mỗi bộ não một tệp, bộ não lạ
không rơi vào bộ não khác, đổi khuôn kho bằng tệp đánh số và sao một bản trước khi đổi (04.32)."""

import inspect
import re
import shutil
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import NguCanhNguoi

NHAN = dict(lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P6"])
NHAN_DOI = dict(lat="1.6", ma=["04.32"], cau=[], nguyen_ly=["P3"])
KHO_CODE = Path(__file__).resolve().parents[3] / "loi" / "kho"


def _cac_ham_mo():
    from loi.kho import kho_khoa, mo
    return {"he_thong": lambda noi, ng, **k: mo.mo_he_thong(noi, ng, **k),
            "bo_nao": lambda noi, ng, **k: mo.mo_so_bo_nao(noi, ng, "bo_nao_" + "0" * 25 + "1", **k),
            "rieng": lambda noi, ng, **k: mo.mo_rieng(noi, ng, "nguoi_" + "0" * 25 + "1", **k),
            "khoa": lambda noi, ng, **k: kho_khoa.mo_kho_khoa(noi, ng, **k)}


def _nguoi_sai_khuon():
    """Một `NguCanhNguoi` dựng được nhưng trái hợp đồng: cấp không có trong danh sách."""
    return NguCanhNguoi(nguoi="nguoi_" + "0" * 25 + "1", cap="trum", bo_nao="bo_nao_" + "0" * 25 + "1", cua="web",
                        tai_may=True, phien="phien_" + "0" * 25 + "1")


KHONG_PHAI_NGUOI = {
    "trong": lambda: None,
    "chu": lambda: "chu",
    "tu_dien": lambda: {"nguoi": "nguoi_" + "0" * 25 + "1", "cap": "chu"},
    "vat_giong": lambda: SimpleNamespace(nguoi="nguoi_" + "0" * 25 + "1", cap="chu", bo_nao="bo_nao_" + "0" * 25 + "1",
                                         cua="web", tai_may=True, phien="phien_" + "0" * 25 + "1", nhom=None),
    "sai_khuon": _nguoi_sai_khuon,
}


@pytest.mark.parametrize("gia", sorted(KHONG_PHAI_NGUOI))
@pytest.mark.parametrize("kho", ["he_thong", "bo_nao", "rieng", "khoa"])
@bai("T1.16", **NHAN)
def test_khong_dua_ra_nguoi_dang_dung_thi_khong_mo_duoc(noi, kho, gia):
    with pytest.raises(TuChoi):
        _cac_ham_mo()[kho](noi, KHONG_PHAI_NGUOI[gia](), tao=True)
    assert list(noi.goc.iterdir()) == [], "không mở được thì cũng không được tạo ra tệp nào"


@bai("T1.16", **NHAN)
def test_ham_mo_nao_cung_bat_buoc_tham_so_nguoi_khong_co_mac_dinh():
    from loi.kho import kho_khoa, mo
    for ham in (mo.mo_he_thong, mo.mo_so_bo_nao, mo.mo_rieng, mo.mo_kho, kho_khoa.mo_kho_khoa, kho_khoa.tao_chia):
        ts = inspect.signature(ham).parameters
        assert list(ts)[:2] == ["noi", "nguoi"], ham.__name__
        assert ts["nguoi"].default is inspect.Parameter.empty, ham.__name__
    # không có lối mở kho nào khác trong `loi\kho\`: chỉ `mo.py` gọi sqlite3.connect
    goi = [t.name for t in KHO_CODE.rglob("*.py") if "sqlite3.connect" in t.read_text(encoding="utf-8")]
    assert goi == ["mo.py"]


@pytest.mark.parametrize("kho", ["he_thong", "bo_nao", "rieng", "khoa"])
@bai("T1.16", **NHAN)
def test_co_nguoi_thi_mo_duoc_dung_cho_dung_che_do(noi, anh, kho):
    k = _cac_ham_mo()[kho](noi, anh, tao=True)
    nd = k.nd
    assert nd.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert nd.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert nd.execute("PRAGMA busy_timeout").fetchone()[0] >= 1000
    mong = {"he_thong": noi.goc / "he_thong.sqlite", "khoa": noi.goc / "khoa.sqlite",
            "bo_nao": noi.goc / "bo_nao" / anh.bo_nao / "so.sqlite",
            "rieng": noi.goc / "rieng" / anh.nguoi / "so.sqlite"}[kho]
    assert k.duong == mong and mong.is_file()
    k.dong()


@pytest.mark.parametrize("kho", ["he_thong", "bo_nao", "rieng", "khoa"])
@bai("T1.16", **NHAN)
def test_kho_chua_co_thi_khong_tu_tao(noi, anh, kho):
    from loi.kho.loi import KhongCoKho
    with pytest.raises(KhongCoKho):
        _cac_ham_mo()[kho](noi, anh)
    assert list(noi.goc.iterdir()) == []


@bai("T1.16", **NHAN)
def test_bo_nao_la_bi_tu_choi_khong_roi_vao_bo_nao_khac(noi, anh, tao_nguoi, tao_ma):
    from loi.kho import mo
    from loi.kho.loi import KhongCoKho
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    for ten in ("brain", "", "..", "bo_nao_../x", str(noi.goc), "path:" + anh.bo_nao, anh.bo_nao.replace("bo_nao_", "BO_NAO_"),
                None):
        with pytest.raises(TuChoi):
            mo.mo_so_bo_nao(noi, anh, ten, tao=True)
    with pytest.raises(KhongCoKho):  # mã đúng khuôn nhưng chưa có bộ não đó: không gộp vào bộ não đang có
        mo.mo_so_bo_nao(noi, anh, tao_ma("bo_nao", 9))
    assert sorted(p.name for p in (noi.goc / "bo_nao").iterdir()) == [anh.bo_nao]


@bai("T1.16", **NHAN)
def test_so_cua_bo_nao_chi_nguoi_cua_bo_nao_do_mo_rieng_anh_mo_cheo_duoc(noi, anh, tao_nguoi, tao_ma):
    from loi.kho import mo
    a, b = tao_ma("bo_nao", 1), tao_ma("bo_nao", 2)
    for m in (a, b):
        k = mo.mo_so_bo_nao(noi, anh, m, tao=True)
        k.nd.execute("CREATE TABLE thu (x TEXT)")
        k.nd.execute("INSERT INTO thu VALUES (?)", (m,))
        k.dong()
    quan_ly_a = tao_nguoi("quan_ly", bo_nao=1, nguoi=2)
    with pytest.raises(TuChoi):
        mo.mo_so_bo_nao(noi, quan_ly_a, b)
    with pytest.raises(TuChoi):
        mo.mo_so_bo_nao(noi, tao_nguoi("khach", bo_nao=1, nguoi=3), b)
    with pytest.raises(TuChoi):  # chỉ anh tạo được sổ của một bộ não mới
        mo.mo_so_bo_nao(noi, tao_nguoi("quan_ly", bo_nao=3, nguoi=2), tao_ma("bo_nao", 3), tao=True)
    k = mo.mo_so_bo_nao(noi, quan_ly_a, a)
    assert k.nd.execute("SELECT x FROM thu").fetchall() == [(a,)]  # hai bộ não không chung tệp
    k.dong()
    k = mo.mo_so_bo_nao(noi, anh, b)  # anh ở bộ não 1 hỏi chéo sang bộ não 2 (câu 11)
    assert k.nd.execute("SELECT x FROM thu").fetchall() == [(b,)]
    k.dong()


@bai("T1.16", **NHAN)
def test_ngan_rieng_chi_chinh_nguoi_do_mo(noi, anh, tao_nguoi):
    from loi.kho import mo
    nhi = tao_nguoi("thanh_vien", nguoi=2)
    mo.mo_rieng(noi, nhi, nhi.nguoi, tao=True).dong()
    mo.mo_rieng(noi, nhi, nhi.nguoi).dong()
    for ai in (anh, tao_nguoi("quan_ly", nguoi=3), tao_nguoi("khach", nguoi=2)):
        with pytest.raises(TuChoi):
            mo.mo_rieng(noi, ai, nhi.nguoi)
    khach = tao_nguoi("khach", nguoi=4)
    with pytest.raises(TuChoi):  # khách không có ngăn riêng
        mo.mo_rieng(noi, khach, khach.nguoi, tao=True)
    with pytest.raises(TuChoi):
        mo.mo_rieng(noi, nhi, "../" + nhi.nguoi, tao=True)


@bai("T1.16", **NHAN)
def test_tep_so_chep_sang_bo_nao_khac_thi_khong_mo(noi, anh, tao_ma):
    from loi.kho import mo
    from loi.kho.loi import KhoLa
    a, b = tao_ma("bo_nao", 1), tao_ma("bo_nao", 2)
    mo.mo_so_bo_nao(noi, anh, a, tao=True).dong()
    noi.so_bo_nao(b).parent.mkdir(mode=0o700)
    shutil.copy(noi.so_bo_nao(a), noi.so_bo_nao(b))
    with pytest.raises(KhoLa):
        mo.mo_so_bo_nao(noi, anh, b)


@bai("T1.16", lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P3"])
def test_ghi_dut_giua_chung_thi_khong_mat_ban_da_ghi_khong_con_ban_do(noi, anh):
    from loi.kho import mo
    k = mo.mo_he_thong(noi, anh, tao=True)
    k.nd.execute("CREATE TABLE thu (x INTEGER)")
    k.nd.execute("BEGIN IMMEDIATE")
    k.nd.execute("INSERT INTO thu VALUES (1)")
    k.nd.execute("COMMIT")
    k.nd.execute("BEGIN IMMEDIATE")
    k.nd.execute("INSERT INTO thu VALUES (2)")
    k.nd.close()  # đứt giữa chừng: chưa COMMIT
    k = mo.mo_he_thong(noi, anh)
    assert k.nd.execute("SELECT x FROM thu").fetchall() == [(1,)]
    k.dong()


# ---------- đổi khuôn kho (04.32) ----------


def _buoc(thu_muc: Path, so: int, sql: str):
    (thu_muc / "he_thong").mkdir(parents=True, exist_ok=True)
    (thu_muc / "he_thong" / f"{so:04d}_thu.sql").write_text(sql, encoding="utf-8")


# Bản sửa 5: `mo.py` ghi dấu `che_do` và `goc_luc_tao` vào dòng nhận mặt lúc tạo, nên khuôn riêng của bài có hai cột đó.
DAU = ("CREATE TABLE ve_kho (loai TEXT NOT NULL, cua TEXT NOT NULL, che_do TEXT NOT NULL DEFAULT 'that',"
       " goc_luc_tao TEXT) STRICT;")


@bai("T1.16", **NHAN_DOI)
def test_doi_khuon_chay_luc_mo_va_sao_mot_ban_truoc_khi_doi(noi, anh, tmp_path):
    from loi.kho import mo
    doi = tmp_path / "doi"
    _buoc(doi, 1, DAU + "CREATE TABLE a (x TEXT);")
    k = mo.mo_he_thong(noi, anh, tao=True, thu_muc_doi=doi)
    k.nd.execute("INSERT INTO a VALUES ('cu')")
    assert k.nd.execute("PRAGMA user_version").fetchone()[0] == 1
    k.dong()
    assert not list(noi.goc.glob("*.truoc-*")), "kho mới tinh không sao"
    mo.mo_he_thong(noi, anh, thu_muc_doi=doi).dong()
    assert not list(noi.goc.glob("*.truoc-*")), "không có gì để đổi thì không sao"

    _buoc(doi, 2, "ALTER TABLE a ADD COLUMN y TEXT;")
    k = mo.mo_he_thong(noi, anh, thu_muc_doi=doi)
    assert k.nd.execute("PRAGMA user_version").fetchone()[0] == 2
    assert k.nd.execute("SELECT x, y FROM a").fetchall() == [("cu", None)]
    k.nd.execute("UPDATE a SET y = 'moi'")
    k.dong()
    ban = noi.goc / "he_thong.sqlite.truoc-0002"
    assert ban.is_file()
    cu = sqlite3.connect(ban)
    assert [c[1] for c in cu.execute("PRAGMA table_info(a)")] == ["x"]
    assert cu.execute("SELECT x FROM a").fetchall() == [("cu",)]
    cu.close()


@bai("T1.16", **NHAN_DOI)
def test_ban_sao_da_co_thi_khong_ghi_de(noi, anh, tmp_path):
    from loi.kho import mo
    doi = tmp_path / "doi"
    _buoc(doi, 1, DAU)
    mo.mo_he_thong(noi, anh, tao=True, thu_muc_doi=doi).dong()
    ban = noi.goc / "he_thong.sqlite.truoc-0002"
    ban.write_bytes(b"ban cu phai con nguyen")
    _buoc(doi, 2, "CREATE TABLE b (x TEXT);")
    mo.mo_he_thong(noi, anh, thu_muc_doi=doi).dong()
    assert ban.read_bytes() == b"ban cu phai con nguyen"


@bai("T1.16", **NHAN_DOI)
def test_buoc_doi_hong_thi_lui_het_khong_doi_nua_chung(noi, anh, tmp_path):
    from loi.kho import mo
    from loi.kho.loi import DoiHong
    doi = tmp_path / "doi"
    _buoc(doi, 1, DAU + "CREATE TABLE a (x TEXT);")
    mo.mo_he_thong(noi, anh, tao=True, thu_muc_doi=doi).dong()
    _buoc(doi, 2, "CREATE TABLE b (x TEXT); CREATE TABLE a (trung TEXT);")
    with pytest.raises(DoiHong):
        mo.mo_he_thong(noi, anh, thu_muc_doi=doi)
    nd = sqlite3.connect(noi.he_thong)
    assert nd.execute("PRAGMA user_version").fetchone()[0] == 1
    assert nd.execute("SELECT count(*) FROM sqlite_master WHERE name = 'b'").fetchone()[0] == 0
    nd.close()
    assert (noi.goc / "he_thong.sqlite.truoc-0002").is_file()


@pytest.mark.parametrize("ten", ["0003_nhay_so.sql", "0002_a.sql+0002_b.sql", "2_thieu_so.sql", "0002_tu_ket.sql"])
@bai("T1.16", **NHAN_DOI)
def test_tep_doi_danh_so_sai_thi_khong_mo(noi, anh, tmp_path, ten):
    from loi.kho import mo
    from loi.kho.loi import DoiHong
    doi = tmp_path / "doi"
    _buoc(doi, 1, DAU)
    for t in ten.split("+"):
        (doi / "he_thong" / t).write_text("BEGIN; CREATE TABLE c (x TEXT); COMMIT;" if "tu_ket" in t
                                          else "CREATE TABLE c (x TEXT);", encoding="utf-8")
    with pytest.raises(DoiHong):
        mo.mo_he_thong(noi, anh, tao=True, thu_muc_doi=doi)


@bai("T1.16", **NHAN_DOI)
def test_kho_moi_hon_code_thi_khong_mo(noi, anh, tmp_path):
    from loi.kho import mo
    from loi.kho.loi import DoiHong
    doi = tmp_path / "doi"
    _buoc(doi, 1, DAU)
    _buoc(doi, 2, "CREATE TABLE b (x TEXT);")
    mo.mo_he_thong(noi, anh, tao=True, thu_muc_doi=doi).dong()
    (doi / "he_thong" / "0002_thu.sql").unlink()
    with pytest.raises(DoiHong):
        mo.mo_he_thong(noi, anh, thu_muc_doi=doi)


@bai("T1.16", **NHAN_DOI)
def test_khoi_phuc_ban_truoc_doi_khi_khong_ai_dang_mo(noi, anh, tao_nguoi, tmp_path):
    from loi.kho import doi_khuon, mo
    from loi.kho.loi import KhongMo
    doi = tmp_path / "doi"
    _buoc(doi, 1, DAU + "CREATE TABLE a (x TEXT);")
    k = mo.mo_he_thong(noi, anh, tao=True, thu_muc_doi=doi)
    k.nd.execute("INSERT INTO a VALUES ('cu')")
    k.dong()
    _buoc(doi, 2, "DELETE FROM a; ALTER TABLE a ADD COLUMN y TEXT;")
    k = mo.mo_he_thong(noi, anh, thu_muc_doi=doi)
    with pytest.raises(KhongMo):  # còn người đang mở thì không khôi phục
        doi_khuon.khoi_phuc_truoc_doi(noi, anh, noi.he_thong, 2)
    k.dong()
    with pytest.raises(TuChoi):
        doi_khuon.khoi_phuc_truoc_doi(noi, tao_nguoi("quan_ly", nguoi=2), noi.he_thong, 2)
    with pytest.raises(TuChoi):
        doi_khuon.khoi_phuc_truoc_doi(noi, None, noi.he_thong, 2)
    doi_khuon.khoi_phuc_truoc_doi(noi, anh, noi.he_thong, 2)
    nd = sqlite3.connect(noi.he_thong)
    assert nd.execute("PRAGMA user_version").fetchone()[0] == 1
    assert nd.execute("SELECT x FROM a").fetchall() == [("cu",)]
    nd.close()
    assert list(noi.goc.glob("he_thong.sqlite.truoc-khoi-phuc*")), "bản đang có được giữ lại, không xoá"


@bai("T1.16", **NHAN_DOI)
def test_tep_doi_that_cua_bon_kho_danh_so_lien_tuc_tu_1():
    from loi.kho import doi_khuon
    for loai in ("he_thong", "bo_nao", "rieng", "khoa"):
        buoc = doi_khuon.cac_buoc(KHO_CODE / "doi" / loai)
        assert [so for so, _ in buoc] == list(range(1, len(buoc) + 1)) and buoc, loai


# ---------- luật viết code của lát ----------


@bai("T1.16", lat="1.6", ma=["35.69"], cau=[40], nguyen_ly=["P3"])
def test_code_cua_kho_khong_viet_cung_o_dia_khong_tu_doc_gio_may():
    """Bản sửa 5 (câu 237): luật kho thử buộc `loi\\kho\\` so tên thư mục `ZeroDuLieu-thu`, nên chữ đó được có ở đúng
    một dòng: hằng tên thư mục ở `noi.py`. Mọi chỗ khác, ổ đĩa và đường dẫn đủ vẫn bị cấm."""
    tep = sorted(KHO_CODE.rglob("*.py")) + sorted(KHO_CODE.rglob("*.sql"))
    assert len(tep) >= 8
    cam = re.compile(r"[A-Za-z]:[\\/]|ZeroDuLieu|time\.time|datetime\.now|datetime\.utcnow|time\.monotonic|os\.path\.")
    hang = 'TEN_GOC_THU = "ZeroDuLieu-thu"'
    co_hang = []
    for t in tep:
        chu = t.read_text(encoding="utf-8")
        dong = chu.splitlines()
        assert len(dong) <= 600, t.name
        for so, d in enumerate(dong, 1):
            assert len(d) <= 120, f"{t.name}:{so}"
            if d.split("  #")[0].strip() == hang and not cam.search(d.replace(hang, "", 1)):
                co_hang.append(t.relative_to(KHO_CODE).as_posix())
                continue
            assert not cam.search(d), f"{t.name}:{so}: {d.strip()}"
            assert chr(0x2014) not in d and chr(0x2013) not in d, f"{t.name}:{so}"
    assert co_hang == ["noi.py"], "tên thư mục kho thử là đúng một hằng, ở đúng `noi.py`"
