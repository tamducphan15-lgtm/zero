"""Bước đổi khuôn 0002 của bốn loại kho (bản sửa thiết kế số 5): bảng của thùng rác, Sổ vết, Sổ người vào tệp đổi
khuôn đánh số; dòng nhận mặt `ve_kho` thêm `che_do`, `goc_luc_tao` và ba trigger giữ dòng đó.

Khuôn bảng phải đúng khuôn ba tệp code đang tự tạo (`loi\\kho\\rac.py`, `loi\\vet\\so.py`, `loi\\nguoi\\bang.py`): bài dựng
khuôn của ba tệp đó trong một kho trắng trong bộ nhớ rồi so từng bảng, chỉ mục, trigger. Bài không gắn cứng số khuôn
mới nhất: đọc nó từ số tệp đổi khuôn, vì lát sau còn thêm bước."""

import re
import shutil
import sqlite3
from pathlib import Path

import pytest

from dung.phu import bai

from .conftest import TEN_THU

NHAN = dict(lat="1.6", ma=["04.32"], cau=[], nguyen_ly=["P3"])
NHAN_DAU = dict(lat="1.6", ma=["35.69"], cau=[237], nguyen_ly=["P6"])
KHO_CODE = Path(__file__).resolve().parents[3] / "loi" / "kho"
LOAI = ["he_thong", "bo_nao", "rieng", "khoa"]
BANG_RAC = {"rac"}
BANG_VET = {"vet", "vet_moc", "tin_bao"}
BANG_NGUOI = {"nguoi", "cua_vao", "nhom_zalo_bot", "bo_nao", "vai", "goi", "phien", "model_bo_nao", "kiem_ngan",
              "bo_nao_mac_dinh", "cho_chu_xem"}
BANG = {"he_thong": {"ve_kho"} | BANG_RAC | BANG_VET | BANG_NGUOI, "bo_nao": {"ve_kho"} | BANG_RAC | BANG_VET,
        "rieng": {"ve_kho"}, "khoa": {"ve_kho", "khoa"}}
TRIGGER_VE_KHO = 3


def _mo(loai, noi, ng, **k):
    from loi.kho import mo
    if loai == "he_thong":
        return mo.mo_he_thong(noi, ng, **k)
    if loai == "bo_nao":
        return mo.mo_so_bo_nao(noi, ng, ng.bo_nao, **k)
    if loai == "rieng":
        return mo.mo_rieng(noi, ng, ng.nguoi, **k)
    return mo.mo_kho(noi, ng, "khoa", "khoa", **k)  # đúng lời gọi của `mo_kho_khoa`, lấy thẳng `Kho`


def _khuon_code(loai: str) -> tuple:
    """Các lệnh tạo bảng mà ba tệp code đang tự chạy cho loại kho này."""
    from loi.kho import rac
    from loi.nguoi import bang
    from loi.vet import so
    lenh = (rac._KHUON, *so._KHUON)
    return lenh + tuple(bang._KHUON) if loai == "he_thong" else lenh


def _gon(sql: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"(?i)\bIF NOT EXISTS\b", "", sql)).replace("( ", "(").replace(" )", ")").strip()


def _vat(nd, bo=("ve_kho", "khoa")) -> dict:
    """Mọi bảng, chỉ mục, trigger do người viết tạo, trừ những thứ gắn với các bảng trong `bo`."""
    dong = nd.execute("SELECT type, name, tbl_name, sql FROM sqlite_master WHERE sql IS NOT NULL").fetchall()
    return {(loai, ten): _gon(sql) for loai, ten, bang, sql in dong if bang not in bo and not ten.startswith("sqlite_")}


def _cot(nd, bang: str) -> list:
    return [tuple(c[1:6]) for c in nd.execute(f"PRAGMA table_xinfo({bang})")]


@pytest.mark.parametrize("loai", LOAI)
@bai("T1.16", **NHAN)
def test_kho_moi_o_khuon_moi_nhat_co_du_bang_cua_loai_kho_do(noi, anh, loai):
    from loi.kho import doi_khuon
    buoc = doi_khuon.cac_buoc(KHO_CODE / "doi" / loai)
    assert len(buoc) >= 2 and buoc[1][1].name == ("0002_bang_loi.sql" if loai in ("he_thong", "bo_nao")
                                                  else "0002_che_do.sql")
    k = _mo(loai, noi, anh, tao=True)
    assert k.nd.execute("PRAGMA user_version").fetchone()[0] == len(buoc), "số khuôn đọc từ số tệp đổi khuôn"
    bang = {t for t, in k.nd.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")}
    assert bang >= BANG[loai], sorted(BANG[loai] - bang)
    assert [c[:4] for c in _cot(k.nd, "ve_kho")] == [("loai", "TEXT", 1, None), ("cua", "TEXT", 1, None),
                                                     ("che_do", "TEXT", 1, "'that'"), ("goc_luc_tao", "TEXT", 0, None)]
    if "vet_moc" in BANG[loai]:
        assert k.nd.execute("SELECT count(*) FROM vet_moc").fetchone()[0] == 0, "dòng mốc đầu là việc của bước 0003"
        assert ("so_da_xoa", "INTEGER", 1, "0", 0) in _cot(k.nd, "vet_moc")
    k.dong()


@pytest.mark.parametrize("loai", ["he_thong", "bo_nao"])
@bai("T1.16", **NHAN)
def test_bang_cua_buoc_0002_dung_khuon_ba_tep_code_dang_tu_tao(noi, anh, tmp_path, monkeypatch, loai):
    from loi.kho import mo
    mau = sqlite3.connect(":memory:")
    for lenh in _khuon_code(loai):
        mau.execute(lenh)
    mong = _vat(mau)
    # tới bước 0002 là hết các bảng này; bước sau của lát khác được thêm bảng, nên chỉ so trên một bản dừng ở 0002
    doi = tmp_path / "doi"
    for l in LOAI:
        (doi / l).mkdir(parents=True)
        for tep in sorted((KHO_CODE / "doi" / l).glob("000[12]_*.sql")):
            shutil.copy(tep, doi / l / tep.name)
    monkeypatch.setattr(mo, "THU_MUC_DOI", doi)
    k = _mo(loai, noi, anh, tao=True)
    co = _vat(k.nd)
    assert set(co) == set(mong), sorted(set(co) ^ set(mong))
    for khoa_vat, sql in sorted(mong.items()):
        if khoa_vat == ("table", "vet_moc"):  # bước 0002 thêm đúng một cột so với code lát 1.8
            assert _cot(k.nd, "vet_moc") == _cot(mau, "vet_moc") + [("so_da_xoa", "INTEGER", 1, "0", 0)]
            continue
        assert co[khoa_vat] == sql, khoa_vat
    for lenh in _khuon_code(loai):  # ba tệp code còn tự tạo bảng: lệnh của chúng chạy lại không hỏng, không đổi gì
        k.nd.execute(lenh)
    assert _vat(k.nd) == co
    k.dong()
    mau.close()


@pytest.mark.parametrize("loai", LOAI)
@bai("T1.16", **NHAN_DAU)
def test_ba_trigger_giu_dong_nhan_mat_khong_sua_khong_xoa_khong_ghi_dong_thu_hai(noi, noi_thu, anh, loai):
    for n in (noi, noi_thu):
        k = _mo(loai, n, anh, tao=True)
        truoc = k.nd.execute("SELECT loai, cua, che_do, goc_luc_tao FROM ve_kho").fetchall()
        assert len(truoc) == 1 and truoc[0][3] == str(n.goc)
        ten = [t for t, in k.nd.execute("SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 've_kho'")]
        assert len(ten) == TRIGGER_VE_KHO, ten
        lat = "that" if truoc[0][2] == "thu" else "thu"
        for lenh, ts in (("UPDATE ve_kho SET che_do = ?", (lat,)), ("UPDATE ve_kho SET goc_luc_tao = ?", ("x",)),
                         ("UPDATE ve_kho SET goc_luc_tao = NULL", ()),
                         ("UPDATE ve_kho SET che_do = ?, goc_luc_tao = ?", (lat, "x")),
                         ("DELETE FROM ve_kho", ()),
                         ("INSERT INTO ve_kho (loai, cua, che_do, goc_luc_tao) VALUES (?, ?, ?, ?)", truoc[0][:2] + (lat, "x")),
                         ("INSERT OR REPLACE INTO ve_kho (loai, cua, che_do) VALUES (?, ?, ?)", truoc[0][:2] + (lat,))):
            with pytest.raises(sqlite3.DatabaseError):
                k.nd.execute(lenh, ts)
        assert k.nd.execute("SELECT loai, cua, che_do, goc_luc_tao FROM ve_kho").fetchall() == truoc
        k.dong()


@pytest.mark.parametrize("loai", LOAI)
@bai("T1.16", **NHAN_DAU)
def test_tep_kho_co_truoc_buoc_0002_la_kho_that_goc_luc_tao_trong(noi, noi_thu, anh, tmp_path, monkeypatch, loai):
    """Tệp kho tạo bằng code lát 1.6 cũ (chỉ có bước 0001): lên khuôn mới nhận mặc định `that`, không lệnh nào sửa."""
    from loi.kho import mo
    from loi.kho.loi import KhoLa
    cu = tmp_path / "ban_cu.sqlite"
    nd = sqlite3.connect(cu)
    nd.executescript((KHO_CODE / "doi" / loai / "0001_khoi_dau.sql").read_text(encoding="utf-8"))
    cua = {"he_thong": "he_thong", "khoa": "khoa", "bo_nao": anh.bo_nao, "rieng": anh.nguoi}[loai]
    nd.execute("INSERT INTO ve_kho (loai, cua) VALUES (?, ?)", (loai, cua))
    nd.execute("PRAGMA user_version = 1")
    nd.commit()
    nd.close()
    for n in (noi, noi_thu):
        tep = {"he_thong": n.he_thong, "khoa": n.khoa, "bo_nao": n.so_bo_nao(anh.bo_nao),
               "rieng": n.so_rieng(anh.nguoi)}[loai]
        tep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(cu, tep)
    k = _mo(loai, noi, anh)
    assert mo.la_kho_thu(k) is False
    assert k.nd.execute("SELECT loai, cua, che_do, goc_luc_tao FROM ve_kho").fetchall() == [(loai, cua, "that", None)]
    assert k.nd.execute("PRAGMA user_version").fetchone()[0] >= 2
    k.dong()
    assert k.duong.with_name(k.duong.name + ".truoc-0002").is_file(), "kho đã có dữ liệu thì sao một bản trước khi đổi"
    with pytest.raises(KhoLa):  # cùng tệp đó ở gốc mang tên kho thử: dấu thật ở gốc tên thử, không mở
        _mo(loai, noi_thu, anh)
    assert noi_thu.goc.name == TEN_THU
