"""T1.8: tệp cấu hình hỏng thì dùng bản gần nhất còn đọc được và báo, không về trống, không mở quyền. Ghi không mất
khi đứt giữa chừng, giữ ba bản gần nhất (32.36)."""

import json
import os

import pytest

from dung.phu import bai

NHAN = dict(lat="1.6", ma=["32.36"], cau=[], nguyen_ly=["P3"])


def _ghi_bon_ban(duong, anh):
    from loi.kho import cau_hinh
    for so in (1, 2, 3, 4):
        cau_hinh.ghi_cau_hinh(duong, {"ban": so, "muc": "chi_doc"}, nguoi=anh)


def _lam_hong(tep):
    tep.write_bytes(b'{"ban": 4, "muc": "toan_qu')


@bai("T1.8", **NHAN)
def test_ghi_roi_doc_lai_dung_va_giu_ba_ban_gan_nhat(tmp_path, anh):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu == {"ban": 4, "muc": "chi_doc"} and kq.tu_ban == 0 and kq.bao == ()
    ten = sorted(p.name for p in tmp_path.iterdir())
    assert ten == ["cau_hinh.json", "cau_hinh.json.truoc1", "cau_hinh.json.truoc2"], "đúng ba bản, không sót tệp tạm"
    assert json.loads((tmp_path / "cau_hinh.json.truoc1").read_text(encoding="utf-8"))["ban"] == 3
    assert json.loads((tmp_path / "cau_hinh.json.truoc2").read_text(encoding="utf-8"))["ban"] == 2


@bai("T1.8", **NHAN)
def test_ban_dang_dung_hong_thi_lui_ve_ban_gan_nhat_va_bao(tmp_path, anh):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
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
def test_hai_ban_hong_thi_lui_ve_ban_thu_ba(tmp_path, anh):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
    _lam_hong(duong)
    (tmp_path / "cau_hinh.json.truoc1").write_bytes(b"\xff\xfe rac")
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu == {"ban": 2, "muc": "chi_doc"} and kq.tu_ban == 2 and len(kq.bao) >= 2


@pytest.mark.parametrize("rac", [b"", b"{}", b"[]", b"null", b'"chu"', b"{\"a\": ", b"\xff\xfe", b"   \n"])
@bai("T1.8", **NHAN)
def test_ca_ba_ban_hong_thi_dung_khong_bao_gio_tra_cau_hinh_trong(tmp_path, anh, rac):
    from loi.kho import cau_hinh
    from loi.kho.loi import CauHinhHong
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
    for t in tmp_path.iterdir():
        t.write_bytes(rac)
    with pytest.raises(CauHinhHong) as e:
        cau_hinh.doc_cau_hinh(duong)
    assert len(e.value.loi) >= 3


@bai("T1.8", **NHAN)
def test_cau_hinh_hong_khong_mo_quyen(tmp_path, anh):
    """Bản hỏng mang mức rộng hơn không bao giờ được dùng; thứ trả ra là đúng bản tốt gần nhất, không trộn mặc định."""
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc", "tu_chay": False}, nguoi=anh)
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc", "tu_chay": False, "ten": "b"}, nguoi=anh)
    duong.write_text('{"muc": "toan_quyen", "tu_chay": true', encoding="utf-8")
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu == {"muc": "chi_doc", "tu_chay": False} and kq.tu_ban == 1
    duong.write_text("{}", encoding="utf-8")  # tệp trống hợp lệ JSON cũng là hỏng: không có "cấu hình trống"
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"muc": "chi_doc", "tu_chay": False}


@bai("T1.8", **NHAN)
def test_mat_ban_dang_dung_ma_con_ban_truoc_thi_khong_coi_la_may_moi(tmp_path, anh):
    from loi.kho import cau_hinh
    from loi.kho.loi import ChuaCoCauHinh
    duong = tmp_path / "cau_hinh.json"
    with pytest.raises(ChuaCoCauHinh):  # chưa từng có: nói rõ là chưa có, không trả trống
        cau_hinh.doc_cau_hinh(duong)
    _ghi_bon_ban(duong, anh)
    duong.unlink()
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu["ban"] == 3 and kq.tu_ban == 1 and kq.bao


@pytest.mark.parametrize("xau", [{}, None, [], "chu", 3])
@bai("T1.8", **NHAN)
def test_ghi_cau_hinh_trong_hay_sai_kieu_bi_tu_choi(tmp_path, anh, xau):
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(duong, xau, nguoi=anh)
    assert not duong.exists()
    cau_hinh.ghi_cau_hinh(duong, {"ban": 1}, nguoi=anh)
    truoc = duong.read_bytes()
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(duong, xau, nguoi=anh)
    assert duong.read_bytes() == truoc and sorted(p.name for p in tmp_path.iterdir()) == ["cau_hinh.json"]


@bai("T1.8", **NHAN)
def test_dut_giua_luc_ghi_thi_ban_cu_con_nguyen(tmp_path, anh, monkeypatch):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
    that = os.replace

    def dut(nguon, dich):
        if str(dich) == str(duong):
            raise OSError("mất điện")
        return that(nguon, dich)

    monkeypatch.setattr(cau_hinh.os, "replace", dut)
    with pytest.raises(OSError):
        cau_hinh.ghi_cau_hinh(duong, {"ban": 5}, nguoi=anh)
    monkeypatch.undo()
    kq = cau_hinh.doc_cau_hinh(duong)
    assert kq.du_lieu["ban"] == 4 and kq.tu_ban == 0
    assert not [p for p in tmp_path.iterdir() if p.name.endswith(".tam")], "không sót tệp tạm"


@bai("T1.8", **NHAN)
def test_ban_hong_khong_bao_gio_duoc_xoay_thanh_ban_du_phong(tmp_path, anh):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
    _lam_hong(duong)
    cau_hinh.ghi_cau_hinh(duong, {"ban": 5}, nguoi=anh)
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"ban": 5}
    assert json.loads((tmp_path / "cau_hinh.json.truoc1").read_text(encoding="utf-8"))["ban"] == 3
    assert json.loads((tmp_path / "cau_hinh.json.truoc2").read_text(encoding="utf-8"))["ban"] == 2
    assert len(list(tmp_path.glob("cau_hinh.json.hong-*"))) == 1


@bai("T1.8", **NHAN)
def test_tep_bi_khoa_thoang_qua_thi_doc_lai_toi_da_sau_lan(tmp_path, anh, monkeypatch):
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    _ghi_bon_ban(duong, anh)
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

    # Bản sửa 5 (mục NÊN SỬA 12): khoá mãi thì đọc đúng sáu lần rồi DỪNG và báo, không lùi về bản trước.
    from loi.kho.loi import CauHinhBiKhoa
    lan, da_bao = [], []
    monkeypatch.setattr(cau_hinh, "_doc_tep", lambda tep: (lan.append(tep), (_ for _ in ()).throw(PermissionError()))[1]
                        if tep == duong else that(tep))
    with pytest.raises(CauHinhBiKhoa) as e:
        cau_hinh.doc_cau_hinh(duong, ngu=lambda giay: None, bao=da_bao.append)
    assert lan == [duong] * 6, "đúng sáu lần đọc bản đang dùng, không đọc bản trước nào"
    assert da_bao and list(e.value.loi)[:len(da_bao)] == da_bao and "cau_hinh.json" in da_bao[0]
    assert not list(tmp_path.glob("*.hong-*"))


# ---------- bản sửa 5: ai ghi được cấu hình, và bản đang dùng bị khoá (mục NÊN SỬA 12) ----------


def _ten(tmp_path):
    return sorted(p.name for p in tmp_path.iterdir())


@bai("T1.8", **NHAN)
def test_ban_dang_dung_bi_khoa_thi_dung_khong_lui_ve_ban_truoc_mang_muc_rong_hon(tmp_path, anh, monkeypatch):
    """Đúng ca của người kiểm an toàn: bản trước mang mức rộng hơn bản đang dùng; bản đang dùng bị khoá thoáng qua
    đủ sáu lần đọc thì trước đây lõi chạy bằng bản trước."""
    from loi.kho import cau_hinh
    from loi.kho.loi import CauHinhBiKhoa, LoiKho
    assert issubclass(CauHinhBiKhoa, LoiKho)
    duong = tmp_path / "cau_hinh.json"
    cau_hinh.ghi_cau_hinh(duong, {"muc": "toan_quyen"})
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc"}, nguoi=anh)
    that = cau_hinh._doc_tep

    def khoa(ten_bi_khoa):
        def doc(tep):
            if tep.name == ten_bi_khoa:
                raise PermissionError("đang bị khoá")
            return that(tep)
        return doc

    monkeypatch.setattr(cau_hinh, "_doc_tep", khoa("cau_hinh.json"))
    with pytest.raises(CauHinhBiKhoa):
        cau_hinh.doc_cau_hinh(duong, ngu=lambda giay: None)
    monkeypatch.setattr(cau_hinh, "_doc_tep", that)
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"muc": "chi_doc"}, "hết bị khoá thì vẫn là bản đang dùng"
    # nội dung hỏng thì vẫn lùi; nhưng bản dự phòng gần nhất bị khoá thì cũng dừng, không nhảy qua nó về bản cũ hơn
    cau_hinh.ghi_cau_hinh(duong, {"muc": "de_xuat"}, nguoi=anh)
    duong.write_bytes(b'{"muc": "de_x')
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"muc": "chi_doc"}
    monkeypatch.setattr(cau_hinh, "_doc_tep", khoa("cau_hinh.json.truoc1"))
    with pytest.raises(CauHinhBiKhoa):
        cau_hinh.doc_cau_hinh(duong, ngu=lambda giay: None)


@bai("T1.8", **NHAN)
def test_lan_ghi_dau_khong_doi_nguoi_tu_lan_hai_doi_ngu_canh_cap_chu(tmp_path, anh, tao_nguoi):
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    cau_hinh.ghi_cau_hinh(duong, {"cong": 1})  # lần ghi đầu của bước cài đặt tại máy: chưa có người nào
    truoc = duong.read_bytes()
    khong_duoc = [None, "chu", object(), tao_nguoi("quan_ly", nguoi=2), tao_nguoi("thanh_vien", nguoi=3),
                  tao_nguoi("chi_hoi", nguoi=4), tao_nguoi("khach", nguoi=5)]
    for ai in khong_duoc:
        with pytest.raises(TuChoi):
            cau_hinh.ghi_cau_hinh(duong, {"cong": 2, "muc": "toan_quyen"}, nguoi=ai)
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(duong, {"cong": 2, "muc": "toan_quyen"})
    assert duong.read_bytes() == truoc and _ten(tmp_path) == ["cau_hinh.json"]
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"cong": 1}  # đọc vẫn không đòi người
    cau_hinh.ghi_cau_hinh(duong, {"cong": 2}, nguoi=anh)
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"cong": 2}


@pytest.mark.parametrize("con_lai", ["cau_hinh.json.truoc1", "cau_hinh.json.truoc2", "cau_hinh.json.hong-0a1b2c3d",
                                     "cau_hinh.json.truoc1.hong-0a1b2c3d"])
@bai("T1.8", **NHAN)
def test_con_ban_truoc_hay_ban_hong_thi_khong_phai_lan_ghi_dau(tmp_path, anh, con_lai):
    """Xoá bản đang dùng không biến lần ghi kế thành "lần đầu": còn một bản `.truoc`, một bản `.hong` là máy đã cài."""
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    (tmp_path / con_lai).write_bytes(b'{"muc": "chi_doc"}' if "hong" not in con_lai else b'{"muc": "chi_d')
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(duong, {"muc": "toan_quyen"})
    assert _ten(tmp_path) == [con_lai]
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc", "cong": 2}, nguoi=anh)
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"muc": "chi_doc", "cong": 2}


@bai("T1.8", **NHAN)
def test_lan_ghi_dau_ma_dua_nguoi_khong_phai_cap_chu_thi_van_tu_choi(tmp_path, tao_nguoi):
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    for ai in (tao_nguoi("quan_ly", nguoi=2), tao_nguoi("khach", nguoi=5), "chu"):
        with pytest.raises(TuChoi):
            cau_hinh.ghi_cau_hinh(duong, {"cong": 1}, nguoi=ai)
    assert _ten(tmp_path) == []
    with pytest.raises(TypeError):  # người chỉ đưa bằng tên tham số, không lẫn với ô khác
        cau_hinh.ghi_cau_hinh(duong, {"cong": 1}, tao_nguoi("chu"))
    assert _ten(tmp_path) == []


# ---------- kiểm an toàn lượt hai, M3: tên tệp viết khác đi vẫn là đúng tệp cấu hình đó (phiên nối 1.9f) ----------


def _ten_ngan(tep):
    """Tên ngắn 8.3 mà Windows đặt cho một tệp đang có; ổ không bật tên ngắn, hay máy khác Windows, thì trả trống."""
    import ctypes
    import sys

    if sys.platform != "win32":
        return None
    dem = ctypes.create_unicode_buffer(600)
    if not ctypes.windll.kernel32.GetShortPathNameW(str(tep), dem, 600):
        return None
    ngan = dem.value.rsplit("\\", 1)[-1]
    return None if ngan.casefold() == tep.name.casefold() else ngan


@bai("T1.8", **NHAN)
@pytest.mark.parametrize("ten", ["CAU_HINH.JSON", "Cau_Hinh.Json", "cau_hinh.json.", "cau_hinh.json ", "cau_hinh.json. .",
                                 "CAU_HINH.JSON.", "ngan_8_3"])
@pytest.mark.parametrize("con_lai", ["ban_dang_dung", "chi_con_ban_truoc"])
def test_M3_ten_tep_viet_khac_di_van_la_da_co_tep_cau_hinh_khong_nguoi_thi_khong_ghi(tmp_path, anh, ten, con_lai):
    """Đường M3 của lượt kiểm hai: đã có `cau_hinh.json`, gọi `ghi_cau_hinh` KHÔNG đưa người với tên viết khác hoa
    thường, có chấm hay dấu trắng cuối, hay tên ngắn 8.3. Windows coi đó là cùng một tệp, nên phải bị từ chối."""
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc"})  # lần ghi đầu của bước cài đặt, không đòi người
    cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc", "ban": 2}, nguoi=anh)
    if ten == "ngan_8_3":
        ten = _ten_ngan(duong)
        if ten is None:
            pytest.skip("ổ này không đặt tên ngắn 8.3 cho tệp")
    if con_lai == "chi_con_ban_truoc":
        os.replace(duong, tmp_path / "cau_hinh.json.truoc2")
    truoc = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    with pytest.raises(TuChoi):
        cau_hinh.ghi_cau_hinh(tmp_path / ten, {"muc": "toan_quyen"})
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == truoc, "lời gọi bị từ chối không đổi tệp nào"


@bai("T1.8", **NHAN)
def test_M3_chu_ghi_bang_ten_viet_khac_hoa_thuong_thi_van_la_mot_tep_ten_khong_doi(tmp_path, anh):
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    duong = tmp_path / "cau_hinh.json"
    cau_hinh.ghi_cau_hinh(duong, {"ban": 1})
    cau_hinh.ghi_cau_hinh(tmp_path / "CAU_HINH.JSON", {"ban": 2}, nguoi=anh)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["cau_hinh.json", "cau_hinh.json.truoc1"]
    assert cau_hinh.doc_cau_hinh(duong).du_lieu == {"ban": 2}
    for ten in ("cau_hinh.json.", "cau_hinh.json "):  # tên có chấm hay dấu trắng cuối: không nhận, kể cả với Chủ
        with pytest.raises(TuChoi):
            cau_hinh.ghi_cau_hinh(tmp_path / ten, {"ban": 3}, nguoi=anh)
    assert cau_hinh.da_co_cau_hinh(tmp_path / "CAU_HINH.JSON") and not cau_hinh.da_co_cau_hinh(tmp_path / "khac.json")


# ---------- kiểm an toàn lượt ba, V4: tên bản dự phòng, bản hỏng không là đích ghi (phiên nối 1.9g) ----------


@bai("T1.8", **NHAN)
@pytest.mark.parametrize("ten", ["cau_hinh.json.truoc1", "cau_hinh.json.truoc2", "cau_hinh.json.TRUOC1",
                                 "cau_hinh.json.hong-0a1b2c3d", "cau_hinh.json.truoc1.truoc1", ".cau_hinh.json.1.2.tam"])
@pytest.mark.parametrize("da_co", [True, False], ids=["da_co_ban_dang_dung", "thu_muc_trong"])
def test_V4_ten_ban_du_phong_ban_hong_tep_tam_khong_bao_gio_la_dich_ghi_cua_ham_cong_khai(tmp_path, anh, ten, da_co):
    """Đường V4 của lượt kiểm ba: mới có một bản `cau_hinh.json`, gọi `ghi_cau_hinh(goc / "cau_hinh.json.truoc1", ...)`
    KHÔNG đưa người từng ghi được; bản đang dùng hỏng thì `doc_cau_hinh` lùi về bản kẻ gian đặt sẵn đó."""
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    from loi.kho.loi import CauHinhHong
    duong = tmp_path / "cau_hinh.json"
    if da_co:
        cau_hinh.ghi_cau_hinh(duong, {"muc": "chi_doc"})
    truoc = _ten(tmp_path)
    for nguoi in ({}, {"nguoi": anh}):  # có người cấp chu cũng không: các tên đó chỉ do phép xoay ba bản đặt
        with pytest.raises(TuChoi):
            cau_hinh.ghi_cau_hinh(tmp_path / ten, {"muc": "RONG"}, **nguoi)
    assert _ten(tmp_path) == truoc
    if da_co:
        duong.write_bytes(b'{"muc": "chi_d')  # bản đang dùng hỏng: không có bản đặt sẵn nào để lùi về
        with pytest.raises(CauHinhHong):
            cau_hinh.doc_cau_hinh(duong)


@bai("T1.8", **NHAN)
def test_V4_lan_ghi_dau_khong_nguoi_chi_cho_dung_tep_cau_hinh_chinh(tmp_path, anh):
    """Lần ghi đầu không đòi người chỉ áp cho ĐÚNG tệp cấu hình chính của nơi dữ liệu (`cau_hinh.json`), khi chưa có
    tệp hay bản nào. Tên khác thì luôn đòi người cấp chu."""
    from loi.hop_dong.chung import TuChoi
    from loi.kho import cau_hinh
    from loi.kho.noi import NoiDuLieu
    for ten in ("khac.json", "cau_hinh.json.moi", "cau_hinh"):
        with pytest.raises(TuChoi):
            cau_hinh.ghi_cau_hinh(tmp_path / ten, {"muc": "RONG"})
    assert _ten(tmp_path) == []
    chinh = NoiDuLieu(tmp_path).cau_hinh
    assert chinh.name == cau_hinh.TEN_TEP_CHINH
    cau_hinh.ghi_cau_hinh(chinh, {"muc": "chi_doc"})
    cau_hinh.ghi_cau_hinh(tmp_path / "khac.json", {"cong": 1}, nguoi=anh)
    assert _ten(tmp_path) == ["cau_hinh.json", "khac.json"]
