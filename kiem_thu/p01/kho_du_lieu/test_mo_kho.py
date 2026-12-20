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
from kiem_thu.conftest import doi_o, ngu_canh
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import NguCanhNguoi

NHAN = dict(lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P6"])
NHAN_DOI = dict(lat="1.6", ma=["04.32"], cau=[], nguyen_ly=["P3"])
KHO_CODE = Path(__file__).resolve().parents[3] / "loi" / "kho"
LOI = KHO_CODE.parent
KHO_GOC = LOI.parent
# Thư mục ở gốc kho code không phải sản phẩm. Mọi thư mục khác, kể cả thư mục lát sau mới thêm, đều bị bài quét.
KHONG_SAN_PHAM = {"bo_bai", "dung", "goc", "kiem_thu", "phieu", "thu"}
CHU_DAI = "chu-cu-phai-mat-han-" + "z9" * 60


def _cac_ham_mo():
    from loi.kho import kho_khoa, mo
    return {"he_thong": lambda noi, ng, **k: mo.mo_he_thong(noi, ng, **k),
            "bo_nao": lambda noi, ng, **k: mo.mo_so_bo_nao(noi, ng, "bo_nao_" + "0" * 25 + "1", **k),
            "rieng": lambda noi, ng, **k: mo.mo_rieng(noi, ng, "nguoi_" + "0" * 25 + "1", **k),
            "khoa": lambda noi, ng, **k: kho_khoa.mo_kho_khoa(noi, ng, **k)}


def _nguoi_sai_khuon():
    """Một `NguCanhNguoi` dựng được nhưng trái hợp đồng: cấp không có trong danh sách."""
    return ngu_canh(nguoi="nguoi_" + "0" * 25 + "1", cap="trum", bo_nao="bo_nao_" + "0" * 25 + "1", cua="web",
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
    # Bản sửa 5: mọi hàm công khai tên `mo_` của hai tệp đều bắt buộc người, trừ đúng một lối riêng có tên của Sổ
    # người; không hàm nào còn tham số `thu_muc_doi`. Bản sửa 6 (phiên nối 1.6f): thêm đúng một ngoại lệ có tên nữa,
    # lối riêng của khoá của lõi, không nhận người, cờ tạo chỉ theo tên và mặc định là không.
    cong_khai = {f"{m.__name__.rsplit('.', 1)[-1]}.{ten}": ham for m in (mo, kho_khoa) for ten, ham in vars(m).items()
                 if ten.startswith("mo_") and inspect.isfunction(ham) and ham.__module__ == m.__name__}
    # Phiên nối 1.6g (lượt kiểm an toàn thứ năm, L1, L2): lối riêng của khoá của lõi thành tên gạch dưới, nên trong
    # các tên CÔNG KHAI chỉ còn đúng một lối không người; lối gạch dưới vẫn giữ đúng chữ ký cũ.
    assert "mo.mo_he_thong_cho_so_nguoi" in cong_khai and "mo.mo_khoa_cho_loi" not in cong_khai
    cong_khai["mo.mo_khoa_cho_loi"] = mo._mo_khoa_cho_loi
    khong_nguoi = [ten for ten, ham in cong_khai.items() if "nguoi" not in inspect.signature(ham).parameters]
    assert sorted(khong_nguoi) == ["mo.mo_he_thong_cho_so_nguoi", "mo.mo_khoa_cho_loi"], "đúng hai lối riêng có tên"
    for ten, ham in cong_khai.items():
        ts = inspect.signature(ham).parameters
        assert "thu_muc_doi" not in ts, ten
        if ten == "mo.mo_he_thong_cho_so_nguoi":
            assert list(ts) == ["noi"], "lối riêng của Sổ người: không nhận người, không nhận cờ tạo"
            continue
        if ten == "mo.mo_khoa_cho_loi":
            assert list(ts) == ["noi", "tao"], "lối riêng của khoá của lõi: không nhận người"
            assert ts["tao"].kind is inspect.Parameter.KEYWORD_ONLY and ts["tao"].default is False
            continue
        assert list(ts)[:2] == ["noi", "nguoi"] and ts["nguoi"].default is inspect.Parameter.empty, ten
    assert "thu_muc_doi" not in inspect.signature(kho_khoa.tao_chia).parameters
    # Không có lối mở kho nào khác: trong cả `loi\` (không chỉ `loi\kho\`) chỉ `mo.py` nối SQLite, và hàm nối trần
    # của nó chỉ `mo.py` và công cụ khôi phục của `doi_khuon.py` gọi.
    noi_sqlite = re.compile(r"\bconnect\s*\(|from\s+sqlite3\s+import|import\s+sqlite3\s+as|dbapi2|_sqlite3|apsw")
    chu = {t.relative_to(LOI).as_posix(): t.read_text(encoding="utf-8") for t in sorted(LOI.rglob("*.py"))}
    assert len(chu) >= 20
    assert [ten for ten, c in chu.items() if noi_sqlite.search(c)] == ["kho/mo.py"]
    assert [ten for ten, c in chu.items() if "noi_tho" in c] == ["kho/doi_khuon.py", "kho/mo.py"]


@pytest.mark.parametrize("kho", ["he_thong", "bo_nao", "rieng", "khoa"])
@bai("T1.16", **NHAN)
def test_co_nguoi_thi_mo_duoc_dung_cho_dung_che_do(noi, anh, kho):
    k = _cac_ham_mo()[kho](noi, anh, tao=True)
    nd = k._nd if kho == "khoa" else k.nd  # `KhoKhoa` không còn ô kết nối công khai (phiên nối 1.6f)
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


@pytest.mark.parametrize("cap", ["khach", "chi_hoi", "thanh_vien", "quan_ly"])
@bai("T1.16", **NHAN)
def test_l4_kho_he_thong_ham_mo_cong_khai_chi_nhan_cap_chu_khach_khong_mo_kho_khoa(noi, anh, tao_nguoi, cap):
    """Đường người kiểm đã chạy (L4): một ngữ cảnh cấp khach mở `he_thong.sqlite` và đọc bảng `nguoi`."""
    from loi.kho import mo
    ke = tao_nguoi(cap, bo_nao=1, nguoi=3)
    for goi in (lambda **k: mo.mo_he_thong(noi, ke, **k), lambda **k: mo.mo_kho(noi, ke, "he_thong", "he_thong", **k)):
        with pytest.raises(TuChoi):  # chưa có kho: không tạo được
            goi(tao=True)
    assert list(noi.goc.iterdir()) == []
    k = mo.mo_he_thong(noi, anh, tao=True)
    assert k.nd.execute("SELECT count(*) FROM nguoi").fetchone() == (0,)
    k.dong()
    for goi in (lambda **k: mo.mo_he_thong(noi, ke, **k), lambda **k: mo.mo_kho(noi, ke, "he_thong", "he_thong", **k)):
        for kw in ({}, dict(tao=True)):
            with pytest.raises(TuChoi):  # đã có kho: không cầm được kết nối nào để đọc bảng `nguoi`
                goi(**kw)
    mo.mo_he_thong(noi, tao_nguoi("chu", bo_nao=2)).dong()  # cấp chu, đang ở bộ não nào cũng mở được
    if cap == "khach":  # đề nghị của phiên 1.6d: cấp khach không cầm được cả kho khoá trần
        mo._mo_khoa(noi, anh, tao=True).dong()
        for kw in ({}, dict(tao=True)):
            with pytest.raises(TuChoi):
                mo.mo_kho(noi, ke, "khoa", "khoa", **kw)
            with pytest.raises(TuChoi):
                mo._mo_khoa(noi, ke, **kw)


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


@pytest.fixture
def doi(tmp_path, monkeypatch):
    """Bộ tệp đổi khuôn riêng của bài. Bản sửa 5: hàm mở không còn tham số `thu_muc_doi`, bài vá hằng `THU_MUC_DOI`."""
    from loi.kho import mo
    thu_muc = tmp_path / "doi"
    monkeypatch.setattr(mo, "THU_MUC_DOI", thu_muc)
    return thu_muc


# Bản sửa 5: `mo.py` ghi dấu `che_do` và `goc_luc_tao` vào dòng nhận mặt lúc tạo, nên khuôn riêng của bài có hai cột đó.
DAU = ("CREATE TABLE ve_kho (loai TEXT NOT NULL, cua TEXT NOT NULL, che_do TEXT NOT NULL DEFAULT 'that',"
       " goc_luc_tao TEXT) STRICT;")


@bai("T1.16", **NHAN_DOI)
def test_doi_khuon_chay_luc_mo_va_sao_mot_ban_truoc_khi_doi(noi, anh, doi):
    from loi.kho import mo
    _buoc(doi, 1, DAU + "CREATE TABLE a (x TEXT);")
    k = mo.mo_he_thong(noi, anh, tao=True)
    k.nd.execute("INSERT INTO a VALUES ('cu')")
    assert k.nd.execute("PRAGMA user_version").fetchone()[0] == 1
    k.dong()
    assert not list(noi.goc.glob("*.truoc-*")), "kho mới tinh không sao"
    mo.mo_he_thong(noi, anh).dong()
    assert not list(noi.goc.glob("*.truoc-*")), "không có gì để đổi thì không sao"

    _buoc(doi, 2, "ALTER TABLE a ADD COLUMN y TEXT;")
    k = mo.mo_he_thong(noi, anh)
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
def test_ban_sao_da_co_thi_khong_ghi_de(noi, anh, doi):
    from loi.kho import mo
    _buoc(doi, 1, DAU)
    mo.mo_he_thong(noi, anh, tao=True).dong()
    ban = noi.goc / "he_thong.sqlite.truoc-0002"
    ban.write_bytes(b"ban cu phai con nguyen")
    _buoc(doi, 2, "CREATE TABLE b (x TEXT);")
    mo.mo_he_thong(noi, anh).dong()
    assert ban.read_bytes() == b"ban cu phai con nguyen"


@bai("T1.16", **NHAN_DOI)
def test_buoc_doi_hong_thi_lui_het_khong_doi_nua_chung(noi, anh, doi):
    from loi.kho import mo
    from loi.kho.loi import DoiHong
    _buoc(doi, 1, DAU + "CREATE TABLE a (x TEXT);")
    mo.mo_he_thong(noi, anh, tao=True).dong()
    _buoc(doi, 2, "CREATE TABLE b (x TEXT); CREATE TABLE a (trung TEXT);")
    with pytest.raises(DoiHong):
        mo.mo_he_thong(noi, anh)
    nd = sqlite3.connect(noi.he_thong)
    assert nd.execute("PRAGMA user_version").fetchone()[0] == 1
    assert nd.execute("SELECT count(*) FROM sqlite_master WHERE name = 'b'").fetchone()[0] == 0
    nd.close()
    assert (noi.goc / "he_thong.sqlite.truoc-0002").is_file()


@pytest.mark.parametrize("ten", ["0003_nhay_so.sql", "0002_a.sql+0002_b.sql", "2_thieu_so.sql", "0002_tu_ket.sql"])
@bai("T1.16", **NHAN_DOI)
def test_tep_doi_danh_so_sai_thi_khong_mo(noi, anh, doi, ten):
    from loi.kho import mo
    from loi.kho.loi import DoiHong
    _buoc(doi, 1, DAU)
    for t in ten.split("+"):
        (doi / "he_thong" / t).write_text("BEGIN; CREATE TABLE c (x TEXT); COMMIT;" if "tu_ket" in t
                                          else "CREATE TABLE c (x TEXT);", encoding="utf-8")
    with pytest.raises(DoiHong):
        mo.mo_he_thong(noi, anh, tao=True)


@bai("T1.16", **NHAN_DOI)
def test_kho_moi_hon_code_thi_khong_mo(noi, anh, doi):
    from loi.kho import mo
    from loi.kho.loi import DoiHong
    _buoc(doi, 1, DAU)
    _buoc(doi, 2, "CREATE TABLE b (x TEXT);")
    mo.mo_he_thong(noi, anh, tao=True).dong()
    (doi / "he_thong" / "0002_thu.sql").unlink()
    with pytest.raises(DoiHong):
        mo.mo_he_thong(noi, anh)


@bai("T1.16", **NHAN_DOI)
def test_khoi_phuc_ban_truoc_doi_khi_khong_ai_dang_mo(noi, anh, tao_nguoi, doi):
    from loi.kho import doi_khuon, mo
    from loi.kho.loi import KhongMo
    _buoc(doi, 1, DAU + "CREATE TABLE a (x TEXT);")
    k = mo.mo_he_thong(noi, anh, tao=True)
    k.nd.execute("INSERT INTO a VALUES ('cu')")
    k.dong()
    _buoc(doi, 2, "DELETE FROM a; ALTER TABLE a ADD COLUMN y TEXT;")
    k = mo.mo_he_thong(noi, anh)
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
def test_khoi_phuc_go_doan_hai_cham_va_loi_noi_truoc_khi_so_duong_dan(noi, anh, tmp_path, loi_noi):
    """Mục NÊN SỬA 14 của báo cáo kiểm an toàn: công cụ khôi phục từng so đường bằng chữ, nên một đường bắt đầu bằng
    gốc dữ liệu rồi đi ra ngoài bằng đoạn hai chấm, hay qua một lối nối, vẫn được coi là "nằm trong thư mục dữ liệu"."""
    from loi.kho import doi_khuon
    from loi.kho.noi import NoiDuLieu
    ngoai = tmp_path / "ngoai"
    ngoai.mkdir(mode=0o700)
    for thu_muc in (ngoai, noi.goc):
        nd = sqlite3.connect(thu_muc / "he_thong.sqlite")
        nd.execute("CREATE TABLE a (x TEXT)")
        nd.execute("INSERT INTO a VALUES ('dang dung')")
        nd.commit()
        nd.close()
        shutil.copy(thu_muc / "he_thong.sqlite", thu_muc / "he_thong.sqlite.truoc-0002")
    truoc = (ngoai / "he_thong.sqlite").read_bytes()
    loi_noi(noi.goc / "noi_ra", ngoai)
    goc_noi = tmp_path / "goc_noi"
    loi_noi(goc_noi, noi.goc)
    cac_ca = ((noi, noi.goc / ".." / "ngoai" / "he_thong.sqlite"),  # ra ngoài gốc bằng đoạn hai chấm
              (noi, noi.goc / "noi_ra" / "he_thong.sqlite"),  # ra ngoài gốc qua lối nối
              (noi, noi.goc / "noi_ra" / ".." / noi.goc.name / "he_thong.sqlite"),
              (noi, noi.goc / "x" / ".." / "he_thong.sqlite"),  # đoạn hai chấm, dù gỡ ra vẫn ở trong gốc
              (noi, ngoai / "he_thong.sqlite"),
              (noi, noi.goc),
              (NoiDuLieu(goc_noi, noi.thu_muc_chia), goc_noi / "he_thong.sqlite"),  # gốc không phải đường thật
              (NoiDuLieu(noi.goc / ".." / noi.goc.name, noi.thu_muc_chia), noi.he_thong))
    for n, duong in cac_ca:
        with pytest.raises(TuChoi):
            doi_khuon.khoi_phuc_truoc_doi(n, anh, duong, 2)
    assert (ngoai / "he_thong.sqlite").read_bytes() == truoc
    assert sorted(p.name for p in ngoai.iterdir()) == ["he_thong.sqlite", "he_thong.sqlite.truoc-0002"]
    assert not list(noi.goc.glob("*khoi-phuc*")), "không ca nào ở trên đổi tệp nào"
    giu = doi_khuon.khoi_phuc_truoc_doi(noi, anh, noi.he_thong, 2)  # đường thật, nằm trong gốc thì vẫn khôi phục
    assert giu.is_file() and giu.parent == noi.goc


@bai("T1.16", **NHAN_DOI)
def test_tep_doi_that_cua_bon_kho_danh_so_lien_tuc_tu_1():
    from loi.kho import doi_khuon
    for loai in ("he_thong", "bo_nao", "rieng", "khoa"):
        buoc = doi_khuon.cac_buoc(KHO_CODE / "doi" / loai)
        assert [so for so, _ in buoc] == list(range(1, len(buoc) + 1)) and buoc, loai


# ---------- lối riêng của Sổ người (bản sửa 5, điểm L1 của báo cáo kiểm an toàn) ----------


@bai("T1.16", **NHAN)
def test_loi_rieng_cua_so_nguoi_chi_mo_kho_he_thong_da_co_khong_tao_kho(noi, noi_thu, anh):
    from loi.kho import mo
    from loi.kho.loi import KhongCoKho
    with pytest.raises(KhongCoKho):
        mo.mo_he_thong_cho_so_nguoi(noi)
    assert list(noi.goc.iterdir()) == [], "lối riêng không tạo kho, không tạo tệp nào"
    for sai in (None, noi.goc, str(noi.goc), SimpleNamespace(goc=noi.goc, he_thong=noi.he_thong)):
        with pytest.raises(TuChoi):
            mo.mo_he_thong_cho_so_nguoi(sai)
    for n in (noi, noi_thu):
        mo.mo_he_thong(n, anh, tao=True).dong()
        mo.mo_so_bo_nao(n, anh, anh.bo_nao, tao=True).dong()
        truoc = sorted(p.name for p in n.goc.rglob("*.sqlite"))
        k = mo.mo_he_thong_cho_so_nguoi(n)
        assert (k.loai, k.cua, k.duong) == ("he_thong", "he_thong", n.he_thong)
        assert k.nd.execute("SELECT loai, cua FROM ve_kho").fetchall() == [("he_thong", "he_thong")]
        assert k.nd.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert k.nd.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert mo.la_kho_thu(k) is (n is noi_thu), "lối riêng đặt ô chế độ như mọi lối mở"
        k.dong()
        assert sorted(p.name for p in n.goc.rglob("*.sqlite")) == truoc


@bai("T1.16", **NHAN)
def test_kho_mo_bang_loi_rieng_de_trong_o_nguoi_khong_ngu_canh_nao_lot_ra(noi, anh, tao_ma):
    """Đường L1 của báo cáo kiểm an toàn: lát 1.9 mở kho hệ thống bằng một ngữ cảnh cấp chu dựng sẵn, ai cầm đối tượng
    Sổ người thì lấy `kho.nguoi` ra, mở được sổ của bộ não khác, tạo kho mới. Kho mở bằng lối riêng không mang ngữ
    cảnh nào để lấy: thứ lấy ra từ ô người không mở được gì."""
    from loi.kho import kho_khoa, mo
    khac = tao_ma("bo_nao", 2)
    mo.mo_he_thong(noi, anh, tao=True).dong()
    mo.mo_so_bo_nao(noi, anh, khac, tao=True).dong()
    kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    thuong = mo.mo_he_thong(noi, anh)
    assert thuong.so_nguoi_mo is False and (thuong.ma_nguoi, thuong.cap) == (anh.nguoi, anh.cap)
    assert not hasattr(thuong, "nguoi"), "`Kho` không giữ đối tượng ngữ cảnh ở ô nào (phiên nối 1.9g, V3)"
    thuong.dong()
    k = mo.mo_he_thong_cho_so_nguoi(noi)
    assert k.so_nguoi_mo is True, "kho mang dấu do Sổ người mở"
    lot = mo._nguoi_mo_kho(k)  # `Kho` không còn ô `nguoi` (phiên nối 1.9g, V3): hỏi sổ kín của tầng kho
    assert not hasattr(k, "nguoi") and (k.ma_nguoi, k.cap) == (None, None)
    assert lot is None
    assert not [o for o in vars(k).values() if isinstance(o, NguCanhNguoi)], "không ô nào của kho giữ một ngữ cảnh người"
    for lan in (lambda: mo.mo_so_bo_nao(noi, lot, khac), lambda: mo.mo_so_bo_nao(noi, lot, tao_ma("bo_nao", 3), tao=True),
                lambda: mo.mo_he_thong(noi, lot), lambda: mo.mo_rieng(noi, lot, anh.nguoi, tao=True),
                lambda: kho_khoa.mo_kho_khoa(noi, lot), lambda: kho_khoa.tao_chia(noi, lot)):
        with pytest.raises(TuChoi):
            lan()
    assert not noi.so_bo_nao(tao_ma("bo_nao", 3)).exists()
    # hàm cần biết ai đang dùng gặp ô người trống thì từ chối: kho khoá không dựng được trên kho của lối riêng
    with pytest.raises(TuChoi):
        kho_khoa.KhoKhoa(k, noi)
    k.dong()
    # lối riêng không nhận và không sinh `NguCanhNguoi`: `mo.py` không có chỗ nào dựng ngữ cảnh người
    assert "NguCanhNguoi(" not in (KHO_CODE / "mo.py").read_text(encoding="utf-8")
    assert not [ten for ten, o in vars(mo).items() if isinstance(o, NguCanhNguoi)], "không hằng ngữ cảnh dựng sẵn"


@bai("T1.16", **NHAN)
def test_loi_rieng_cua_so_nguoi_qua_du_cac_buoc_xet_nhu_moi_loi_mo(noi, noi_thu, anh, tmp_path, loi_noi, mo_rong):
    from loi.kho import mo
    from loi.kho.loi import KhoLa, QuyenTepLa
    from loi.kho.noi import NoiDuLieu
    mo.mo_he_thong(noi, anh, tao=True).dong()
    mo.mo_he_thong(noi_thu, anh, tao=True).dong()
    # gốc qua lối nối, gốc có đoạn hai chấm: từ chối
    noi_tat = tmp_path / "loi_tat"
    loi_noi(noi_tat, noi.goc)
    for goc in (noi_tat, noi.goc / ".." / noi.goc.name):
        with pytest.raises(TuChoi):
            mo.mo_he_thong_cho_so_nguoi(NoiDuLieu(goc))
    # kho thử chép sang đường khác, kho thật đặt vào thư mục mang tên kho thử: `KhoLa`
    chep = tmp_path / "chep" / noi_thu.goc.name
    shutil.copytree(noi_thu.goc, chep)
    gia = tmp_path / "gia" / noi_thu.goc.name
    shutil.copytree(noi.goc, gia)
    for goc in (chep, gia):
        with pytest.raises(KhoLa):
            mo.mo_he_thong_cho_so_nguoi(NoiDuLieu(goc))
    # tệp kho không phải kho hệ thống: không mở
    la = tmp_path / "la"
    la.mkdir()
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    shutil.copy(noi.so_bo_nao(anh.bo_nao), la / "he_thong.sqlite")
    with pytest.raises(KhoLa):
        mo.mo_he_thong_cho_so_nguoi(NoiDuLieu(la))
    # quyền tệp cho thêm người ngoài: không mở
    mo_rong(noi.he_thong)
    with pytest.raises(QuyenTepLa):
        mo.mo_he_thong_cho_so_nguoi(noi)


@bai("T1.16", **NHAN)
def test_chi_so_nguoi_duoc_goi_loi_rieng_quet_moi_thu_muc_san_pham():
    """Ngoại lệ có tên của T1.16: ngoài chỗ định nghĩa ở `loi\\kho\\mo.py`, chỉ `loi\\nguoi\\so.py` được nhắc tới lối
    riêng. Quét mọi thư mục sản phẩm đang có ở gốc kho code, kể cả thư mục lát sau thêm."""
    san_pham = sorted(p for p in KHO_GOC.iterdir() if p.is_dir() and not p.name.startswith(".")
                      and p.name not in KHONG_SAN_PHAM and not p.name.startswith("__"))
    assert LOI in san_pham
    nhac = sorted(t.relative_to(KHO_GOC).as_posix() for goc in san_pham for t in goc.rglob("*.py")
                  if "cho_so_nguoi" in t.read_text(encoding="utf-8"))
    assert "loi/kho/mo.py" in nhac
    assert set(nhac) <= {"loi/kho/mo.py", "loi/nguoi/so.py"}, nhac
    # tên lối riêng không được dựng bằng cách ghép chuỗi hay lấy qua getattr trong thư mục sản phẩm
    for goc in san_pham:
        for t in goc.rglob("*.py"):
            assert not re.search(r"getattr\(\s*mo\s*,", t.read_text(encoding="utf-8")), t.name


# ---------- nơi dữ liệu có thùng rác; hàm dồn tệp WAL (bản sửa 5) ----------


@bai("T1.16", **NHAN)
def test_noi_du_lieu_co_thung_rac_duoi_goc(noi, tao_ma):
    assert noi.thung_rac == noi.goc / "thung_rac"
    assert not noi.thung_rac.exists(), "nơi dữ liệu chỉ tính đường, không tạo thư mục"


@bai("T1.16", lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P3"])
def test_don_wal_thi_chu_da_bo_khong_con_trong_tep_nao_cua_kho(noi, anh):
    from loi.kho import mo
    from loi.kho.loi import ChuaDonDuoc
    k = mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True)
    k.nd.execute("CREATE TABLE thu (ma INTEGER PRIMARY KEY, x TEXT)")
    mo.don_wal(k)
    k.nd.execute("INSERT INTO thu (x) VALUES (?)", (CHU_DAI,))
    k.nd.execute("UPDATE thu SET x = ''")
    wal = k.duong.with_name(k.duong.name + "-wal")
    assert CHU_DAI.encode() in wal.read_bytes(), "điều kiện của bài: trước khi dồn, tệp WAL còn chữ cũ"
    assert mo.don_wal(k) is None
    assert not wal.exists() or wal.stat().st_size == 0
    for tep in sorted(noi.goc.rglob("*")):
        if tep.is_file():
            assert CHU_DAI.encode() not in tep.read_bytes(), tep.name
    assert k.nd.execute("SELECT x FROM thu").fetchall() == [("",)]
    # chỉ dồn được kho do `mo.py` mở
    for sai in (None, k.nd, SimpleNamespace(nd=k.nd, duong=k.duong)):
        with pytest.raises(TuChoi):
            mo.don_wal(sai)
    # còn kết nối khác đang đọc dở thì không dồn hết được: báo lỗi, không lặng lẽ coi như xong
    k.nd.execute("PRAGMA busy_timeout=50")
    k.nd.execute("INSERT INTO thu (x) VALUES ('moi')")
    khac = sqlite3.connect(k.duong, isolation_level=None)
    khac.execute("BEGIN")
    khac.execute("SELECT count(*) FROM thu").fetchall()
    k.nd.execute("INSERT INTO thu (x) VALUES ('moi nua')")
    with pytest.raises(ChuaDonDuoc):
        mo.don_wal(k)
    khac.execute("ROLLBACK")
    khac.close()
    mo.don_wal(k)
    k.nd.execute("BEGIN IMMEDIATE")  # đang giữa một giao dịch của chính kết nối này: cũng báo lỗi
    k.nd.execute("INSERT INTO thu (x) VALUES ('do')")
    with pytest.raises(ChuaDonDuoc):
        mo.don_wal(k)
    k.nd.execute("ROLLBACK")
    k.dong()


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
