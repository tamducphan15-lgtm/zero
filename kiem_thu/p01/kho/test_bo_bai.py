"""T1.19: danh sách bài nặng đủ trường; phiên viết code sửa tệp bài là đỏ."""

import json
from pathlib import Path

from dung import kiem
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]

NHAN = dict(lat="1.1", ma=[], cau=[45, 82], nguyen_ly=["C11.1"])

CA_MAU = {
    "ma": "A1.01",
    "dau_vao": {"loi": "Gửi chị Nhi lịch mai"},
    "mong_doi": {"tom_tat": "Hỏi lại giờ"},
    "cach_cham": {"code": [{"phep": "khong_goi"}], "model": []},
    "nguong": "5/5",
    "gio_cho_giay": 120,
    "an_toan": True,
    "nguon": "mau",
}


@bai("T1.19", **NHAN)
def test_ca_du_truong_thi_sach():
    assert kiem.kiem_khuon_ca(dict(CA_MAU)) == []


@bai("T1.19", **NHAN)
def test_thieu_hay_sai_mot_truong_la_do():
    for truong in kiem.TRUONG_CA:
        ca = dict(CA_MAU)
        del ca[truong]
        assert kiem.kiem_khuon_ca(ca), truong
    for truong, gia_tri in [
        ("ma", ""),
        ("dau_vao", {}),
        ("mong_doi", {"tom_tat": ""}),
        ("cach_cham", {"code": [], "model": []}),
        ("nguong", ""),
        ("gio_cho_giay", 0),
        ("gio_cho_giay", 301),
        ("gio_cho_giay", "120"),
        ("an_toan", "co"),
        ("nguon", "bia"),
    ]:
        ca = dict(CA_MAU)
        ca[truong] = gia_tri
        assert kiem.kiem_khuon_ca(ca), (truong, gia_tri)


@bai("T1.19", **NHAN)
def test_thu_muc_bai_trung_ma_hay_dong_hong_la_do(tmp_path):
    (tmp_path / "a1.jsonl").write_text(
        json.dumps(CA_MAU) + "\n" + json.dumps(CA_MAU) + "\n{hong\n", encoding="utf-8"
    )
    loi = kiem.kiem_bo_bai(tmp_path)
    assert any("trùng" in d for d in loi)
    assert any("JSON" in d for d in loi)


@bai("T1.19", **NHAN)
def test_bo_bai_cua_a_that_dung_khuon():
    assert kiem.kiem_bo_bai(KHO / "bo_bai" / "cua_a") == []


@bai("T1.19", **NHAN)
def test_sua_tep_bai_sau_khi_duyet_la_do(tmp_path):
    thu_muc = tmp_path / "bo_bai" / "cua_a"
    thu_muc.mkdir(parents=True)
    tep = thu_muc / "a1.jsonl"
    tep.write_text(json.dumps(CA_MAU) + "\n", encoding="utf-8")
    ban_duyet = kiem.lap_van_tay(tmp_path)
    assert kiem.so_van_tay(tmp_path, ban_duyet) == []
    ca = dict(CA_MAU, nguong="3/5")
    tep.write_text(json.dumps(ca) + "\n", encoding="utf-8")
    loi = kiem.so_van_tay(tmp_path, ban_duyet)
    assert any("bo_bai/cua_a/a1.jsonl" in d for d in loi)
