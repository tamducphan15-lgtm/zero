"""T1.35: bảng đổi tên công cụ một đổi một; vân tay bảng đổi tên, hằng đã duyệt, tệp bài khác bản duyệt là đỏ."""

import json
from pathlib import Path

from dung import kiem
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]

NHAN = dict(lat="1.1", ma=[], cau=[212], nguyen_ly=["C11.1"])

TEN_GIA = {"zero_hoi_lai", "pos_doc_don", "gmail_gui"}


@bai("T1.35", **NHAN)
def test_ten_cong_cu_gia_doc_tu_ung_dung_gia():
    ten = kiem.ten_cong_cu_gia(KHO / "bo_bai" / "cua_a" / "ung_dung_gia.json")
    assert "zero_hoi_lai" in ten
    assert len(ten) >= 71


@bai("T1.35", **NHAN)
def test_bang_doi_ten_mot_doi_mot():
    dung = {"zero_hoi_lai": "hoi_lai", "pos_doc_don": "pos.doc_don", "gmail_gui": "gmail.gui"}
    assert kiem.kiem_doi_ten(dung, TEN_GIA) == []
    thieu = dict(dung)
    del thieu["gmail_gui"]
    assert any("gmail_gui" in d for d in kiem.kiem_doi_ten(thieu, TEN_GIA))
    la = dict(dung, ten_la="x")
    assert any("ten_la" in d for d in kiem.kiem_doi_ten(la, TEN_GIA))
    chung = dict(dung, gmail_gui="hoi_lai")
    assert any("hoi_lai" in d for d in kiem.kiem_doi_ten(chung, TEN_GIA))
    rong = dict(dung, gmail_gui="")
    assert kiem.kiem_doi_ten(rong, TEN_GIA)
    assert kiem.kiem_doi_ten(["khong", "phai", "bang"], TEN_GIA)


def _kho_gia(tmp: Path) -> Path:
    (tmp / "bo_bai" / "cua_a").mkdir(parents=True)
    (tmp / "dung").mkdir()
    (tmp / "bo_bai" / "cua_a" / "a1.jsonl").write_text('{"ma": "A1.01"}\n', encoding="utf-8")
    (tmp / "dung" / "doi_ten_cong_cu.json").write_text(json.dumps({"a": "b"}), encoding="utf-8")
    (tmp / "dung" / "hang_da_duyet.json").write_text(json.dumps({"CHU_DEM": "ab12"}), encoding="utf-8")
    return tmp


@bai("T1.35", **NHAN)
def test_van_tay_khac_ban_duyet_la_do(tmp_path):
    kho = _kho_gia(tmp_path)
    ban = kiem.lap_van_tay(kho)
    assert set(ban) == {"bo_bai/cua_a/a1.jsonl", "dung/doi_ten_cong_cu.json", "dung/hang_da_duyet.json"}
    assert kiem.so_van_tay(kho, ban) == []
    for ten in ban:
        p = kho / ten
        cu = p.read_bytes()
        p.write_bytes(cu + b" ")
        assert any(ten in d for d in kiem.so_van_tay(kho, ban)), ten
        p.write_bytes(cu)


@bai("T1.35", **NHAN)
def test_tep_moi_tep_mat_hay_chua_co_ban_duyet_la_do(tmp_path):
    kho = _kho_gia(tmp_path)
    ban = kiem.lap_van_tay(kho)
    (kho / "bo_bai" / "cua_a" / "a99.jsonl").write_text("{}\n", encoding="utf-8")
    assert any("a99.jsonl" in d for d in kiem.so_van_tay(kho, ban))
    (kho / "bo_bai" / "cua_a" / "a99.jsonl").unlink()
    (kho / "dung" / "hang_da_duyet.json").unlink()
    assert any("hang_da_duyet.json" in d for d in kiem.so_van_tay(kho, ban))
    assert kiem.so_van_tay(kho, None)


@bai("T1.35", **NHAN)
def test_doc_ban_duyet_dung_khuon_van_tay_goc(tmp_path):
    kho = _kho_gia(tmp_path)
    ban = kiem.lap_van_tay(kho)
    tep = tmp_path / "van_tay_duyet.txt"
    tep.write_text(kiem.in_van_tay(ban), encoding="utf-8")
    assert kiem.doc_ban_duyet(tep) == ban
    assert kiem.doc_ban_duyet(tmp_path / "khong_co.txt") is None
