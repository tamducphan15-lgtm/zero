"""T1.8: tệp cấu hình hỏng thì dùng bản gần nhất còn đọc được và báo, không về trống, không mở quyền. Ghi không mất
khi đứt giữa chừng, giữ ba bản gần nhất (32.36)."""

import json
import os

import pytest

from dung.phu import bai

NHAN = dict(lat="1.6", ma=["32.36"], cau=[], nguyen_ly=["P3"])


def _ghi_bon_ban(duong):
    from loi.kho import cau_hinh
    for so in (1, 2, 3, 4):
        cau_hinh.ghi_cau_hinh(duong, {"ban": so, "muc": "chi_doc"})


def _lam_hong(tep):
    tep.write_bytes(b'{"ban": 4, "muc": "toan_qu')


@bai("T1.8", **NHAN)
def test_ghi_roi_doc_lai_dung_va_giu_ba_ban_gan_nhat(tmp_path):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu == {"ban": 4, "muc": "chi_doc"} and kq.tu_ban == 0 and kq.bao == ()
    ten = sorted(p.name for p in tmp_path.iterdir())
    assert ten == ["cau_hinh.json", "cau_hinh.json.truoc1", "cau_hinh.json.truoc2"], "đúng ba bản, không sót tệp tạm"
    assert json.loads((tmp_path / "cau_hinh.json.truoc1").read_text(encoding="utf-8"))["ban"] == 3
    assert json.loads((tmp_path / "cau_hinh.json.truoc2").read_text(encoding="utf-8"))["ban"] == 2


@bai("T1.8", **NHAN)
def test_ban_dang_dung_hong_thi_lui_ve_ban_gan_nhat_va_bao(tmp_path):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    _lam_hong(duong)
    da_bao = []
    kq = cau_hinh.doc_cau_hinh(duong, bao=da_bao.append)
    assert kq.du_lieu == {"ban": 3, "muc": "chi_doc"} and kq.tu_ban == 1
    assert kq.bao and list(kq.bao) == da_bao and "cau_hinh.json" in kq.bao[0]
    hong = list(tmp_path.glob("cau_hinh.json.hong-*"))
    assert len(hong) == 1 and hong[0].read_bytes() == b'{"ban": 4, "muc": "toan_qu', "bản hỏng giữ lại để cứu tay"
    cau_hinh.doc_cau_hinh(duong)
    assert len(list(tmp_path.glob("cau_hinh.json.hong-*"))) == 1, "cùng một bản hỏng chỉ giữ một lần"


@bai("T1.8", **NHAN)
def test_hai_ban_hong_thi_lui_ve_ban_thu_ba(tmp_path):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    _lam_hong(duong)
    (tmp_path / "cau_hinh.json.truoc1").write_bytes(b"\xff\xfe rac")
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu == {"ban": 2, "muc": "chi_doc"} and kq.tu_ban == 2 and len(kq.bao) >= 2


@pytest.mark.parametrize("rac", [b"", b"{}", b"[]", b"null", b'"chu"', b"{\"a\": ", b"\xff\xfe", b"   \n"])
@bai("T1.8", **NHAN)
def test_ca_ba_ban_hong_thi_dung_khong_bao_gio_tra_cau_hinh_trong(tmp_path, rac):
    from loi.kho import cau_hinh
    from loi.kho.loi import CauHinhHong
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    for t in tmp_path.iterdir():
        t.write_bytes(rac)
    with pytest.raises(CauHinhHong) as e:
        cau_hinh.doc_cau_hinh(duong)
    assert len(e.value.loi) >= 3


@bai("T1.8", **NHAN)
def test_cau_hinh_hong_khong_mo_quyen(tmp_path):
    """Bản hỏng mang mức rộng hơn không bao giờ được dùng; thứ trả ra là đúng bản tốt gần nhất, không trộn mặc định."""
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc", "tu_chay": False})
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc", "tu_chay": False, "ten": "b"})
    duong.write_text('{"muc": "toan_quyen", "tu_chay": true', encoding="utf-8")
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu == {"muc": "chi_doc", "tu_chay": False} and kq.tu_ban == 1
    duong.write_text("{}", encoding="utf-8")  # tệp trống hợp lệ JSON cũng là hỏng: không có "cấu hình trống"
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"muc": "chi_doc", "tu_chay": False}


@bai("T1.8", **NHAN)
def test_mat_ban_dang_dung_ma_con_ban_truoc_thi_khong_coi_la_may_moi(tmp_path):
    from loi.kho import cau_hinh
    from loi.kho.loi import ChuaCoCauHinh
    duong = tmp_path / "cau_hinh.json"
    with pytest.raises(ChuaCoCauHinh):  # chưa từng có: nói rõ là chưa có, không trả trống
        cau_hinh.doc_cau_hinh(duong)
    _ghi_bon_ban(duong)
    duong.unlink()
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu["ban"] == 3 and kq.tu_ban == 1 and kq.bao


@pytest.mark.parametrize("xau", [{}, None, [], "chu", 3])
@bai("T1.8", **NHAN)
def test_ghi_cau_hinh_trong_hay_sai_kieu_bi_tu_choi(tmp_path, xau):
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(duong, xau)
    assert not duong.exists()
    cau_hinh.ghi_cau_hinh(duong, {"ban": 1})
    truoc = duong.read_bytes()
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(duong, xau)
    assert duong.read_bytes() == truoc and sorted(p.name for p in tmp_path.iterdir()) == ["cau_hinh.json"]


@bai("T1.8", **NHAN)
def test_dut_giua_luc_ghi_thi_ban_cu_con_nguyen(tmp_path, monkeypatch):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    that = os.replace

    def dut(nguon, dich):
        if str(dich) == str(duong):
            raise OSError("mất điện")
        return that(nguon, dich)

    monkeypatch.setattr(cau_hinh.os, "replace", dut)
    with pytest.raises(OSError):
        cau_hinh.ghi_cau_hinh(duong, {"ban": 5})
    monkeypatch.undo()
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu["ban"] == 4 and kq.tu_ban == 0
    assert not [p for p in tmp_path.iterdir() if p.name.endswith(".tam")], "không sót tệp tạm"


@bai("T1.8", **NHAN)
def test_ban_hong_khong_bao_gio_duoc_xoay_thanh_ban_du_phong(tmp_path):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    _lam_hong(duong)
    cau_hinh.ghi_cau_hinh(duong, {"ban": 5})
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"ban": 5}
    assert json.loads((tmp_path / "cau_hinh.json.truoc1").read_text(encoding="utf-8"))["ban"] == 3
    assert json.loads((tmp_path / "cau_hinh.json.truoc2").read_text(encoding="utf-8"))["ban"] == 2
    assert len(list(tmp_path.glob("cau_hinh.json.hong-*"))) == 1


@bai("T1.8", **NHAN)
def test_tep_bi_khoa_thoang_qua_thi_doc_lai_toi_da_sau_lan(tmp_path, monkeypatch):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong)
    that, dem, ngu = cau_hinh._doc_tep, {"lan": 0}, []

    def khoa_hai_lan(tep):
        if tep == duong:
            dem["lan"] += 1
            if dem["lan"] <= 2:
                raise PermissionError("đang bị khoá")
        return that(tep)

    monkeypatch.setattr(cau_hinh, "_doc_tep", khoa_hai_lan)
    kq = cau_hinh.doc_cau_hinh(duong, ngu=ngu.append)
    assert kq.du_lieu["ban"] == 4 and kq.tu_ban == 0 and len(ngu) == 2
    assert not list(tmp_path.glob("*.hong-*")), "tệp bị khoá chứ không hỏng: không có bản hỏng nào để giữ"

    dem["lan"] = -100  # khoá mãi: đọc đúng sáu lần rồi mới lùi về bản trước
    lan = []
    monkeypatch.setattr(cau_hinh, "_doc_tep", lambda tep: (lan.append(tep), (_ for _ in ()).throw(PermissionError()))[1]
                        if tep == duong else that(tep))
    kq = cau_hinh.doc_cau_hinh(duong, ngu=lambda giay: None)
    assert len(lan) == 6 and kq.tu_ban == 1 and kq.du_lieu["ban"] == 3
