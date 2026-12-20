"""T1.6 và T1.24: Sổ vết thật chỉ ghi thêm, dòng sau mang vân tay dòng trước, sửa lén thì chỉ ra đúng dòng; dòng nào
cũng có giờ, người, số bản hiến chương, số bản công cụ, dòng gọi model thêm số bản model; thiếu ô bắt buộc là không
ghi và không cho chạy. Kèm: bản thật qua đúng bộ bài hợp đồng M8 của bản giả."""

import dataclasses
import hashlib
import hmac
import inspect

import pytest

from bo_bai_hop_dong import BO_BAI, GIAO_DIEN
from dung.phu import bai
from kiem_thu.p01.vet.conftest import (GIO_XEM, T0, doc_moc, dong_moi, lam_rong, lop_so_bai, ma, nguoi_bia,
                                       sua_len)
from loi.hop_dong.chung import Ai, Tien, TuChoi, kiem
from loi.hop_dong.m2_quyen import QuyetDinh, YDinh
from loi.hop_dong.m8_vet import Vet, van_tay_vet

NHAN_6 = dict(lat="1.8", ma=["33.57", "30.18"], cau=[18, 48], nguyen_ly=["C10.1"])
# 33.58 (sổ có chữ ký, sổ bị thay bằng sổ rỗng): phần giữ lại ở Zero là mốc cuối có chữ ký và sổ rỗng không lành
NHAN_6_KY = dict(lat="1.8", ma=["33.58"], cau=[18, 48], nguyen_ly=["C10.1"])
NHAN_6_XEM = dict(lat="1.8", ma=["33.57"], cau=[48, 239], nguyen_ly=["C10.4"])  # ai đọc được vì sao, có vết xem
NHAN_24 = dict(lat="1.8", ma=["33.57"], cau=[18, 48], nguyen_ly=["C10.1"])
VIEC = ma("viec", 7)


def _ba_dong(so_vet):
    return [so_vet.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}", viec=VIEC), T0 + i) for i in range(3)]


# ---------- bộ bài hợp đồng M8 chạy trên bản thật ----------


@pytest.mark.parametrize("ca", BO_BAI["M8"], ids=lambda ca: ca.__name__)
@bai("T1.6", **NHAN_6)
def test_so_vet_that_qua_bo_bai_hop_dong_m8(ca, tao_the_gioi_that):
    ca(tao_the_gioi_that)


@bai("T1.6", **NHAN_6)
def test_so_vet_that_du_ham_dung_tham_so_cua_giao_dien(so_vet):
    giao_dien = GIAO_DIEN["M8"]
    cac_ham = [t for t, h in vars(giao_dien).items() if inspect.isfunction(h) and not t.startswith("_")]
    assert sorted(cac_ham) == ["bao", "ghi", "kiem_chuoi", "vi_sao"]
    for ten in cac_ham:
        can = list(inspect.signature(getattr(giao_dien, ten)).parameters)[1:]
        assert list(inspect.signature(getattr(so_vet, ten)).parameters) == can, ten


@bai("T1.6", **NHAN_6)
def test_the_gioi_gia_cam_so_vet_that_chay_mot_luot_va_ra_cung_van_tay_so(tao_the_gioi_that):
    def chay():
        tg = tao_the_gioi_that()
        ket = tg.chay_luot(tg.anh, tg.hoi_thoai, "chat", [{"noi": "Dạ, em đã ghi lại."}], tin="Ghi giúp anh")
        assert ket["viec"] == "xong" and tg.so_vet.kiem_chuoi() is None
        assert [v.loai for v in tg.so_vet.vi_sao(tg.anh, tg.viec_cuoi)] == ["goi_model", "kiem"]
        return tg.van_tay_so()

    assert chay() == chay()


# ---------- T1.6: chuỗi vân tay và sửa lén ----------


@bai("T1.6", **NHAN_6)
def test_dong_sau_mang_van_tay_dong_truoc_va_so_con_sau_khi_mo_lai(so_vet, mo_so):
    mot, hai, ba = _ba_dong(so_vet)
    assert mot.van_tay_truoc is None and hai.van_tay_truoc == mot.van_tay and ba.van_tay_truoc == hai.van_tay
    assert all(type(kiem(v)) is Vet and v.van_tay == van_tay_vet(v) for v in (mot, hai, ba))
    lai = mo_so()  # một kết nối khác trên cùng tệp: đọc lại đúng từng dòng, ghi tiếp nối đúng chuỗi
    assert lai.dong == (mot, hai, ba) and lai.kiem_chuoi() is None
    bon = lai.ghi(dong_moi(noi_dung_da_che="Dòng 3"), T0 + 3)
    assert bon.van_tay_truoc == ba.van_tay and so_vet.kiem_chuoi() is None and len(so_vet.dong) == 4


@bai("T1.6", **NHAN_6)
def test_hai_ket_noi_ghi_xen_ke_van_la_mot_chuoi_lanh(so_vet, mo_so):
    kia = mo_so()
    cac = [(so_vet if i % 2 else kia).ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(8)]
    assert [v.van_tay_truoc for v in cac[1:]] == [v.van_tay for v in cac[:-1]]
    assert so_vet.kiem_chuoi() is None and kia.dong == tuple(cac)


@pytest.mark.parametrize("cot, gia_tri", [
    ("noi_dung_da_che", "đã bị sửa sau khi ghi"), ("luc_tao", T0 + 999), ("loai", "dang_nhap"),
    ("nguoi", '{"loai":"zero","ma":null}'), ("ban_cong_cu", 9), ("viec", None), ("van_tay", "a" * 64),
    ("van_tay_noi_dung", "b" * 64), ("van_tay_truoc", "c" * 64), ("tien", '{"so":1,"loai_tien":"VND"}'),
    ("nguoi", "không còn là JSON"), ("da_xoa", 7)])
@bai("T1.6", **NHAN_6)
def test_sua_len_o_nao_cua_dong_nao_cung_chi_ra_dung_dong_do(so_vet, cot, gia_tri):
    cac = [so_vet.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}", viec=VIEC), T0 + i) for i in range(5)]
    sua_len(so_vet, 2, cot, gia_tri)
    hong = so_vet.kiem_chuoi()
    assert hong is not None and hong.ma == cac[2].ma
    kq = so_vet.kiem_so()
    assert (kq.lanh, kq.thu_tu) == (False, 3) and kq.ly_do


@bai("T1.6", **NHAN_6)
def test_bo_dong_giua_bo_dong_dau_chen_dong_tay_deu_bi_chi_ra(mo_so, noi, anh):
    from loi.vet.so import SoVetHong

    def moi():
        so = mo_so()
        return so, [so.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(4)]

    so, cac = moi()
    nd = so._kho.nd
    nd.execute("UPDATE vet SET thu_tu = thu_tu + 100 WHERE ma = ?", (cac[1].ma,))  # đưa dòng 2 xuống cuối
    assert so.kiem_chuoi().ma == cac[2].ma, "dòng đứng sau chỗ bị rút mất dòng trước của nó"
    nd.execute("UPDATE vet SET thu_tu = thu_tu - 100 WHERE ma = ?", (cac[1].ma,))
    assert so.kiem_chuoi() is None
    # chép thêm một dòng bằng tay (cùng nội dung dòng cuối, mã khác): số dòng lệch mốc cuối
    cot = [c[1] for c in nd.execute("PRAGMA table_info(vet)") if c[1] not in ("thu_tu", "ma")]
    nd.execute(f"INSERT INTO vet (ma, {', '.join(cot)}) SELECT ?, {', '.join(cot)} FROM vet WHERE ma = ?",
               (ma("vet", 99), cac[3].ma))
    assert so.kiem_chuoi().ma == ma("vet", 99)
    with pytest.raises(SoVetHong):  # sổ đã hỏng thì không ghi tiếp: lệnh ra ngoài đang chờ dòng vết cũng không chạy
        so.ghi(dong_moi(), T0 + 9)


@bai("T1.6", **NHAN_6_KY)
def test_cat_duoi_xoa_trang_va_mat_moc_cuoi_khong_bao_gio_bao_lanh(so_vet):
    from loi.vet.so import SoVetHong

    cac = _ba_dong(so_vet)
    nd = so_vet._kho.nd
    nd.execute("ALTER TABLE vet RENAME TO vet_that")  # bài không xoá dòng: dựng bảng `vet` thiếu dòng cuối
    nd.execute("CREATE TABLE vet AS SELECT * FROM vet_that WHERE ma != ?", (cac[2].ma,))
    kq = so_vet.kiem_so()
    assert kq.lanh is False and "mốc" in kq.ly_do
    with pytest.raises(SoVetHong):
        so_vet.kiem_chuoi()  # không có dòng hỏng nào để chỉ: báo lỗi, không trả trống như sổ lành
    nd.execute("ALTER TABLE vet RENAME TO vet_cut")
    nd.execute("CREATE TABLE vet AS SELECT * FROM vet_that WHERE 0")  # sổ bị thay bằng sổ rỗng
    assert so_vet.kiem_so().lanh is False
    with pytest.raises(SoVetHong):
        so_vet.kiem_chuoi()
    nd.execute("ALTER TABLE vet RENAME TO vet_rong")
    nd.execute("ALTER TABLE vet_that RENAME TO vet")
    assert so_vet.kiem_chuoi() is None
    nd.execute("UPDATE vet_moc SET van_tay_cuoi = ?", (cac[1].van_tay,))
    assert so_vet.kiem_so().lanh is False
    nd.execute("ALTER TABLE vet_moc RENAME TO vet_moc_cu")  # mất mốc cuối mà sổ đã có dòng
    assert so_vet.kiem_so().lanh is False


@bai("T1.6", **NHAN_6_KY)
def test_moc_cuoi_co_chu_ky_thi_sua_ca_dong_cuoi_lan_moc_van_bi_bat(mo_so):
    def ky(chu: str) -> str:  # khoá ký bịa của bài
        return hmac.new(b"khoa-ky-bia-cua-bai", chu.encode(), hashlib.sha256).hexdigest()

    so = mo_so(ky=ky)
    cac = _ba_dong(so)
    assert so.kiem_chuoi() is None
    nd = so._kho.nd
    nd.execute("UPDATE vet_moc SET so_dong = 2, thu_tu_cuoi = 2, van_tay_cuoi = ?", (cac[1].van_tay,))
    assert so.kiem_so().lanh is False and "chữ ký" in so.kiem_so().ly_do
    assert mo_so(ky=lambda chu: "0" * 64).kiem_so().lanh is False, "khoá ký khác thì mốc không còn khớp"


@bai("T1.6", **NHAN_6)
def test_xoa_chu_theo_yeu_cau_thi_chuoi_van_kiem_duoc_va_co_dong_vet_cua_lan_xoa(so_vet, anh):
    cac = _ba_dong(so_vet)
    da_xoa = so_vet.xoa_chu(anh, cac[1].ma, T0 + 10, "chu_xoa")
    assert (da_xoa.noi_dung_da_che, da_xoa.da_xoa) == ("", True)
    assert (da_xoa.van_tay, da_xoa.van_tay_noi_dung) == (cac[1].van_tay, cac[1].van_tay_noi_dung)
    assert so_vet.kiem_chuoi() is None and type(kiem(da_xoa)) is Vet
    assert b"D\xc3\xb2ng 1" not in so_vet._kho.nd.execute("SELECT group_concat(noi_dung_da_che) FROM vet").fetchone()[
        0].encode()
    assert [v.loai for v in so_vet.vi_sao(anh, VIEC)] == ["xem", "xem", "xem", "xoa"]
    xoa = so_vet.vi_sao(anh, VIEC)[3]  # dòng vết của lần xoá do Sổ vết tự dựng, nằm cùng việc với dòng bị xoá chữ
    assert xoa.nguoi == Ai(loai="nguoi", ma=anh.nguoi) and cac[1].ma in xoa.noi_dung_da_che
    with pytest.raises(TuChoi):
        so_vet.xoa_chu(nguoi_bia("khach"), cac[0].ma, T0 + 11, "chu_xoa")
    with pytest.raises(TuChoi):
        so_vet.xoa_chu(anh, cac[0].ma, dong_moi("xoa"), T0 + 11)  # dòng vết của lần xoá không do bên gọi đưa
    assert so_vet.dong[0] == cac[0]


@bai("T1.6", **NHAN_6)
def test_vi_sao_tra_cac_buoc_theo_thu_tu_ghi_va_chi_cho_nguoi_cap_chu(so_vet, anh):
    khac = ma("viec", 8)
    v = [so_vet.ghi(dong_moi("kiem", viec=VIEC if i != 2 else khac, buoc=i + 1), T0 + 5 - i) for i in range(5)]
    assert so_vet.vi_sao(anh, VIEC) == (v[0], v[1], v[3], v[4]), "theo thứ tự ghi, không theo giờ bên gọi đưa"
    assert so_vet.vi_sao(anh, khac) == (v[2],)
    with pytest.raises(TuChoi):
        so_vet.vi_sao(nguoi_bia("thanh_vien", nguoi=2), khac)  # câu 239: chưa có Sổ việc thì chỉ cấp chu đọc
    assert so_vet.vi_sao(anh, ma("viec", 9)) == ()
    for la in (nguoi_bia("khach"), nguoi_bia("quan_ly", bo_nao=ma("bo_nao", 2), nguoi=3), None, "anh"):
        with pytest.raises(TuChoi):
            so_vet.vi_sao(la, VIEC)
    with pytest.raises(TuChoi):
        so_vet.vi_sao(anh, "viec-khong-dung-ma")
    assert so_vet.vi_sao(nguoi_bia("chu", bo_nao=ma("bo_nao", 2)), VIEC), "anh hỏi chéo bộ não được"
    sua_len(so_vet, 1)
    from loi.vet.so import SoVetHong
    with pytest.raises(SoVetHong):
        so_vet.vi_sao(anh, VIEC)  # dòng bị sửa lén không được trả ra như lời thật


@bai("T1.6", **NHAN_6_XEM)
def test_vi_sao_chi_cap_chu_doc_duoc_va_moi_lan_tra_vet_deu_ghi_dong_vet_xem(so_vet, anh, mo_so, noi):
    """Đường vượt rào NÊN SỬA 8 của báo cáo an toàn: `vi_sao` là đường xem không vết, người Chỉ hỏi của bộ não đọc
    được vết việc của người khác."""
    from loi.kho import mo

    cua_nhi = [so_vet.ghi(dong_moi("goi_model", nguoi=Ai(loai="nguoi", ma=ma("nguoi", 4)), viec=VIEC, buoc=i + 1,
                                   ban_model="gia-1", ngu_canh=ma("ngu_canh", i + 1),
                                   noi_dung_da_che=f"Nhi hỏi lương tháng {i + 1}"), T0 + i) for i in range(2)]
    la = [nguoi_bia(cap, nguoi=2) for cap in ("chi_hoi", "thanh_vien", "quan_ly", "khach")]
    la += [nguoi_bia(cap, bo_nao=ma("bo_nao", 2), nguoi=3) for cap in ("quan_ly", "thanh_vien", "chi_hoi", "khach")]
    for nguoi in la + [nguoi_bia("thanh_vien", nguoi=4), None, "anh"]:  # kể cả chính người làm: chờ Sổ việc, lát 3.1
        with pytest.raises(TuChoi):
            so_vet.vi_sao(nguoi, VIEC)
    assert so_vet.dong == tuple(cua_nhi), "lần bị từ chối không trả gì nên không có dòng xem"
    assert so_vet.vi_sao(anh, VIEC) == tuple(cua_nhi), "dòng xem không lẫn vào vết của việc"
    (xem,) = so_vet.dong[2:]
    assert (xem.loai, xem.nguoi, xem.cua, xem.luc_tao, xem.viec) == (
        "xem", Ai(loai="nguoi", ma=anh.nguoi), anh.cua, GIO_XEM, None), "ai xem, lúc nào; ô việc để trống"
    assert VIEC in xem.noi_dung_da_che and "lương" not in xem.noi_dung_da_che, "mã việc nằm trong câu tả"
    assert xem.van_tay_truoc == cua_nhi[1].van_tay and so_vet.kiem_chuoi() is None
    assert so_vet.vi_sao(anh, ma("viec", 9)) == () and len(so_vet.dong) == 4, "việc không có dòng nào cũng là lần xem"
    cheo = nguoi_bia("chu", bo_nao=ma("bo_nao", 2), nguoi=1)
    assert so_vet.vi_sao(cheo, VIEC) == tuple(cua_nhi) and len(so_vet.dong) == 5
    # sổ không có đồng hồ thì không ghi được dòng xem, nên không trả vết
    khong_gio = mo_so(gio=None)
    with pytest.raises(TuChoi):
        khong_gio.vi_sao(anh, VIEC)
    for gio_sai in (lambda: None, lambda: -1, lambda: "2026-12-20", lambda: True):
        with pytest.raises(TuChoi):
            mo_so(gio=gio_sai).vi_sao(anh, VIEC)
    with pytest.raises(TuChoi):
        mo_so(gio="bây giờ")
    assert len(so_vet.dong) == 5
    # kho đang bận, dòng xem không ghi được thì không trả vết
    from loi.vet.so import KhongGhiDuocVet
    kia = mo_so()
    kia._kho.nd.execute("PRAGMA busy_timeout=50")
    so_vet._kho.nd.execute("BEGIN IMMEDIATE")
    try:
        with pytest.raises(KhongGhiDuocVet):
            kia.vi_sao(anh, VIEC)
    finally:
        so_vet._kho.nd.execute("ROLLBACK")
    assert len(so_vet.dong) == 5
    # kho hệ thống: cũng chỉ cấp chu, cũng có dòng xem
    kho = mo.mo_he_thong(noi, anh, tao=True)
    try:
        he_thong = lop_so_bai()(kho, lambda bang: ma(bang, 900 + len(he_thong.dong)), gio=lambda: GIO_XEM)
        he_thong.ghi(dong_moi("dang_nhap", viec=VIEC), T0)
        for nguoi in la:
            with pytest.raises(TuChoi):
                he_thong.vi_sao(nguoi, VIEC)
        assert len(he_thong.vi_sao(anh, VIEC)) == 1 and [v.loai for v in he_thong.dong] == ["dang_nhap", "xem"]
    finally:
        kho.dong()


# ---------- T1.24: ô bắt buộc ----------


@bai("T1.24", **NHAN_24)
def test_dong_nao_cung_co_gio_nguoi_so_ban_hien_chuong_so_ban_cong_cu(so_vet):
    yd = YDinh(loai="tu_nghi")
    qd = QuyetDinh(ket_qua="lam", phai_go_ma=False, ly_do="cap_nguoi")
    cac = [so_vet.ghi(dong_moi("xem"), T0),
           so_vet.ghi(dong_moi("goi_model", ban_model="gia-1", ngu_canh=ma("ngu_canh", 1), viec=VIEC, buoc=1,
                               tien=Tien(so=12, loai_tien="USD")), T0 + 1),
           so_vet.ghi(dong_moi("goi_cong_cu", y_dinh=yd, quyet_dinh=qd, ban_hien_chuong=3, ban_cong_cu=5), T0 + 2)]
    for v in so_vet.dong:
        assert type(v.luc_tao) is int and v.luc_tao >= T0
        assert type(v.nguoi) is Ai and type(v.ban_hien_chuong) is int and type(v.ban_cong_cu) is int
        assert (v.ban_model is not None) == (v.loai == "goi_model")
    assert so_vet.dong == tuple(cac)
    assert (cac[0].ban_hien_chuong, cac[2].ban_hien_chuong, cac[2].ban_cong_cu) == (0, 3, 5)
    assert (cac[2].y_dinh, cac[2].quyet_dinh, cac[1].tien) == (yd, qd, Tien(so=12, loai_tien="USD"))


def _thieu():
    du = dong_moi("xem")
    goi_model = dict(ban_model="gia-1", ngu_canh=ma("ngu_canh", 1))
    yd, qd = YDinh(loai="tu_nghi"), QuyetDinh(ket_qua="lam", phai_go_ma=False, ly_do="cap_nguoi")
    return {
        "thiếu người": (dataclasses.replace(du, nguoi=None), T0),
        "người không phải kiểu Ai": (dataclasses.replace(du, nguoi="anh"), T0),
        "thiếu số bản hiến chương": (dataclasses.replace(du, ban_hien_chuong=None), T0),
        "thiếu số bản công cụ": (dataclasses.replace(du, ban_cong_cu=None), T0),
        "số bản là chữ": (dataclasses.replace(du, ban_cong_cu="1"), T0),
        "số bản âm": (dataclasses.replace(du, ban_hien_chuong=-1), T0),
        "thiếu giờ": (du, None),
        "giờ là chữ": (du, "2026-12-19"),
        "giờ là đúng sai": (du, True),
        "giờ âm": (du, -1),
        "dòng gọi model thiếu số bản model": (dong_moi("goi_model", ngu_canh=goi_model["ngu_canh"]), T0),
        "dòng gọi model thiếu ngữ cảnh": (dong_moi("goi_model", ban_model="gia-1"), T0),
        "dòng khác mang số bản model": (dong_moi("xem", ban_model="gia-1"), T0),
        "dòng gọi công cụ thiếu ý định": (dong_moi("goi_cong_cu", quyet_dinh=qd), T0),
        "dòng gọi công cụ thiếu quyết định": (dong_moi("goi_cong_cu", y_dinh=yd), T0),
        "chữ rỗng": (dataclasses.replace(du, noi_dung_da_che="  "), T0),
        "loại lạ": (dataclasses.replace(du, loai="loai_khong_co"), T0),
        "cửa lạ": (dataclasses.replace(du, cua="cua_khong_co"), T0),
        "không phải DongVetMoi": ({"loai": "xem"}, T0),
    }


@pytest.mark.parametrize("ten", sorted(_thieu()))
@bai("T1.24", **NHAN_24)
def test_thieu_o_bat_buoc_la_khong_ghi_va_khong_cho_chay(so_vet, ten):
    from loi.vet.so import ghi_roi_chay

    dong, luc = _thieu()[ten]
    da_chay = []
    with pytest.raises(TuChoi):
        ghi_roi_chay(so_vet, dong, luc, lambda vet: da_chay.append(vet))
    assert da_chay == [] and so_vet.dong == () and so_vet.kiem_chuoi() is None


@bai("T1.24", **NHAN_24)
def test_thieu_o_ngay_luc_dung_dong_moi_cung_khong_co_gi_de_ghi():
    from loi.hop_dong.m8_vet import DongVetMoi
    for bo in ("nguoi", "ban_hien_chuong", "ban_cong_cu", "cua", "loai", "noi_dung_da_che"):
        du = dict(nguoi=Ai(loai="zero"), cua="web", loai="xem", ban_hien_chuong=0, ban_cong_cu=0,
                  noi_dung_da_che="x")
        du.pop(bo)
        with pytest.raises(TypeError):
            DongVetMoi(**du)


@bai("T1.24", **NHAN_24)
def test_lenh_ra_ngoai_ghi_vet_xong_moi_chay_ghi_khong_duoc_thi_khong_chay(so_vet, mo_so):
    from loi.vet.so import KhongGhiDuocVet, ghi_roi_chay

    thu_tu = []
    vet, ket = ghi_roi_chay(so_vet, dong_moi("goi_cong_cu", y_dinh=YDinh(loai="tu_nghi"),
                                             quyet_dinh=QuyetDinh(ket_qua="lam", phai_go_ma=False, ly_do="cap_nguoi")),
                            T0, lambda v: thu_tu.append(("chay", v.ma, len(so_vet.dong))) or "kết quả")
    assert ket == "kết quả" and thu_tu == [("chay", vet.ma, 1)], "lúc lệnh chạy thì dòng vết đã nằm trong sổ"
    kia = mo_so()
    kia._kho.nd.execute("PRAGMA busy_timeout=50")
    so_vet._kho.nd.execute("BEGIN IMMEDIATE")  # kết nối khác đang giữ khoá ghi: dòng vết không ghi được
    try:
        with pytest.raises(KhongGhiDuocVet):
            ghi_roi_chay(kia, dong_moi(), T0 + 1, lambda v: thu_tu.append("khong_duoc_chay"))
    finally:
        so_vet._kho.nd.execute("ROLLBACK")
    assert len(thu_tu) == 1 and len(so_vet.dong) == 1
    so_vet._kho.nd.execute("ALTER TABLE vet RENAME TO vet_mat")  # sổ mất bảng: cũng không chạy
    with pytest.raises(Exception) as loi:
        ghi_roi_chay(kia, dong_moi(), T0 + 2, lambda v: thu_tu.append("khong_duoc_chay"))
    assert len(thu_tu) == 1 and not isinstance(loi.value, AssertionError)


@bai("T1.6", **NHAN_6)
def test_bang_ngay_mau_phat_tren_so_vet_that_khop_mong_doi_va_hai_lan_ra_cung_so(tao_the_gioi_that):
    import importlib.util
    from pathlib import Path

    duong = Path(__file__).resolve().parents[2] / "bang" / "phat_lai.py"
    spec = importlib.util.spec_from_file_location("phat_lai_cho_vet", duong)
    pl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pl)
    assert pl.so_sanh(pl.BANG, tao_the_gioi_that) == []
    mot, hai = pl.phat_lai(pl.BANG, tao_the_gioi_that), pl.phat_lai(pl.BANG, tao_the_gioi_that)
    assert mot["chuoi_vet_lanh"] is True and mot["van_tay_so"] == hai["van_tay_so"]


@bai("T1.6", **NHAN_6)
def test_mat_dong_dau_thi_chi_ra_dong_dang_dung_dau(so_vet):
    cac = _ba_dong(so_vet)
    nd = so_vet._kho.nd
    nd.execute("ALTER TABLE vet RENAME TO vet_that")  # bài không xoá dòng: dựng bảng `vet` thiếu dòng đầu
    nd.execute("CREATE TABLE vet AS SELECT * FROM vet_that WHERE ma != ?", (cac[0].ma,))
    hong = so_vet.kiem_chuoi()
    assert hong is not None and hong.ma == cac[1].ma, "dòng đầu sổ mà lại mang vân tay của một dòng trước"


# ---------- phiên nối 1.8d: bảng do bước đổi khuôn tạo, luật mốc, sổ đã ký, đường xem không vết ----------

NHAN_6_MOC = dict(lat="1.8", ma=["33.57", "33.58"], cau=[18, 48], nguyen_ly=["C10.1"])  # điểm L6 của báo cáo an toàn
MOC_SO_0 = (0, 0, "", None, 0)  # dòng mốc của sổ chưa có dòng nào, do bước đổi khuôn 0003 ghi


def _ky(chu: str) -> str:  # khoá ký bịa của bài
    return hmac.new(b"khoa-ky-bia-cua-bai", chu.encode(), hashlib.sha256).hexdigest()


@bai("T1.6", **NHAN_6)
def test_loi_vet_khong_con_lenh_tao_bang_bang_do_buoc_doi_khuon_tao(noi, anh):
    import re
    from pathlib import Path

    from loi.kho import mo
    from loi.vet import so
    from loi.vet.so import LoiVet, SoVetThat

    cac_tep = sorted(Path(so.__file__).parent.glob("*.py"))
    assert len(cac_tep) >= 3
    for tep in cac_tep:
        nguon = tep.read_text(encoding="utf-8")
        assert not re.search(r"(?i)\bCREATE\s+(TABLE|INDEX|TRIGGER|VIEW)\b", nguon), tep.name
        assert "_KHUON" not in nguon, tep.name
    assert not hasattr(so, "_KHUON")
    # kho không có bảng của Sổ vết (ngăn riêng): Sổ vết không dựng được, và không tự tạo bảng nào ở đó
    kho = mo.mo_rieng(noi, anh, anh.nguoi, tao=True)
    try:
        truoc = kho.nd.execute("SELECT name FROM sqlite_master ORDER BY name").fetchall()
        with pytest.raises(LoiVet):
            SoVetThat(kho, lambda bang: ma(bang, 1))
        assert kho.nd.execute("SELECT name FROM sqlite_master ORDER BY name").fetchall() == truoc
    finally:
        kho.dong()


@bai("T1.6", **NHAN_6_XEM)
def test_so_vet_that_khong_con_duong_doc_ca_so_khong_xet_nguoi(so_vet, anh):
    """Đường vượt rào NÊN SỬA 8 (phần còn lại sau 1.8c): `dong`, `tin_bao` trả cả sổ cho bất kỳ ai cầm Sổ vết, không
    xét người, không để lại dòng vết xem."""
    from loi.vet.so import SoVetThat

    so_vet.ghi(dong_moi("goi_model", viec=VIEC, buoc=1, ban_model="gia-1", ngu_canh=ma("ngu_canh", 1),
                        noi_dung_da_che="Nhi hỏi lương tháng 1"), T0)
    so_vet.bao("thuong", ma("nguoi", 1), "Tin báo riêng của anh", T0)
    that = SoVetThat(so_vet._kho, lambda bang: ma(bang, 500), gio=lambda: GIO_XEM)  # bản thật, không qua lớp bọc
    for ten in ("dong", "tin_bao"):  # đúng lời gọi người kiểm đã chạy
        assert not hasattr(SoVetThat, ten), ten
        with pytest.raises(AttributeError):
            getattr(that, ten)
    cong_khai = sorted(t for t in vars(SoVetThat) if not t.startswith("_"))
    assert cong_khai == ["bao", "cho_don_wal", "ghi", "kiem_chuoi", "kiem_so", "rut_gon", "ve_kho", "vi_sao", "xoa_chu"]
    # đường đọc vết còn lại là `vi_sao`: đòi người cấp chu và để lại dòng xem
    with pytest.raises(TuChoi):
        that.vi_sao(nguoi_bia("chi_hoi", nguoi=2), VIEC)
    assert len(that.vi_sao(anh, VIEC)) == 1 and [v.loai for v in so_vet.dong] == ["goi_model", "xem"]


@bai("T1.6", **NHAN_6_MOC)
def test_l6_xoa_het_dong_va_ca_dong_moc_thi_so_khong_lanh_va_ghi_tu_choi(mo_so):
    """Điểm L6 ca 1: xoá hết dòng `vet` VÀ dòng `vet_moc` thì sổ báo lành và nhận dòng mới. Luật: dòng mốc có từ lúc
    tạo kho (bước đổi khuôn 0003), mất dòng mốc là sổ hỏng."""
    from loi.vet.so import SoVetHong

    so = mo_so()
    assert doc_moc(so) == MOC_SO_0 and so.kiem_so().lanh and so.kiem_chuoi() is None, "sổ mới: mốc số 0, lành"
    cac = _ba_dong(so)
    moc = doc_moc(so)
    assert moc[:3] == (3, 3, cac[2].van_tay) and so.kiem_chuoi() is None
    nd = so._kho.nd
    vet_that = lam_rong(nd, "vet")
    lam_rong(nd, "vet_moc")
    dem = "SELECT (SELECT count(*) FROM vet), (SELECT count(*) FROM vet_moc)"
    assert nd.execute(dem).fetchone() == (0, 0)
    for s in (so, mo_so()):  # kết nối đang mở lẫn kết nối mở lại sau đó
        kq = s.kiem_so()
        assert kq.lanh is False and "mốc" in kq.ly_do
        with pytest.raises(SoVetHong):
            s.kiem_chuoi()
        with pytest.raises(SoVetHong):
            s.ghi(dong_moi(), T0 + 9)
    assert nd.execute(dem).fetchone() == (0, 0)
    # chỉ mất dòng mốc, dòng vết còn đủ: cũng hỏng
    nd.execute(f"INSERT INTO vet SELECT * FROM {vet_that}")
    assert so.kiem_so().lanh is False
    with pytest.raises(SoVetHong):
        so.ghi(dong_moi(), T0 + 10)
    # sổ có dòng mà mốc là mốc số 0: hỏng; đặt đúng mốc thì lành lại; sổ rỗng mà mốc còn nói có dòng: hỏng
    nd.execute("INSERT INTO vet_moc (so, so_dong, thu_tu_cuoi, van_tay_cuoi, so_da_xoa) VALUES (1, 0, 0, '', 0)")
    assert so.kiem_so().lanh is False
    nd.execute("UPDATE vet_moc SET so_dong = ?, thu_tu_cuoi = ?, van_tay_cuoi = ?", moc[:3])
    assert so.kiem_chuoi() is None
    lam_rong(nd, "vet")
    assert so.kiem_so().lanh is False
    with pytest.raises(SoVetHong):
        so.ghi(dong_moi(), T0 + 11)


@bai("T1.6", **NHAN_6_MOC)
def test_kho_cu_o_khuon_2_duoc_nang_len_khuon_3_luc_mo_buoc_0003_chi_ghi_moc_so_0_cho_so_chua_co_gi(tmp_path, anh):
    """Kho có từ trước bước 0003 (khuôn 2, chưa có mốc lúc tạo) được nâng lên khuôn 3 lúc mở. Bước 0003 chỉ ghi mốc
    số 0 khi bảng `vet` trống VÀ chưa có dòng mốc (trang chi tiết bản sửa 5, mục 4): sổ đã có dòng thì giữ mốc của
    nó; sổ có dòng mà mất mốc thì không được cấp mốc mới, là sổ hỏng. Từ đó luật mốc áp cho mọi kho."""
    import itertools
    import shutil

    from loi.kho import mo
    from loi.kho.noi import NoiDuLieu
    from loi.vet.so import KHUON_CO_MOC_DAU, SoVetHong

    doi_2 = tmp_path / "doi_khuon_2"  # bộ tệp đổi khuôn như trước bước 0003
    shutil.copytree(mo.THU_MUC_DOI, doi_2, ignore=shutil.ignore_patterns("0003_*"))
    dem, da_mo = itertools.count(1), []

    def sinh(bang):
        return ma(bang, next(dem))

    def nang(ten, lam_o_khuon_2):
        goc = tmp_path / ten
        goc.mkdir(mode=0o700)
        noi = NoiDuLieu(goc)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(mo, "THU_MUC_DOI", doi_2)
            kho = mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True)
            try:
                so = lop_so_bai()(kho, sinh)
                assert kho.nd.execute("PRAGMA user_version").fetchone()[0] == 2 and doc_moc(so) is None
                ra = lam_o_khuon_2(so)
            finally:
                kho.dong()
        kho = mo.mo_so_bo_nao(noi, anh, anh.bo_nao)  # mở lại bằng bộ tệp thật: bước 0003 chạy
        da_mo.append(kho)
        assert kho.nd.execute("PRAGMA user_version").fetchone()[0] == KHUON_CO_MOC_DAU == 3
        return lop_so_bai()(kho, sinh), ra

    def mat_moc(so):
        _ba_dong(so)
        lam_rong(so._kho.nd, "vet_moc")

    def xoa_trang(so):
        _ba_dong(so)
        lam_rong(so._kho.nd, "vet")
        lam_rong(so._kho.nd, "vet_moc")

    def bo_chu_kieu_cu(so):  # code trước phiên 1.8d bỏ chữ mà không tăng `so_da_xoa` của mốc
        cac = _ba_dong(so)
        so.xoa_chu(anh, cac[0].ma, T0 + 5, "chu_xoa")
        so._kho.nd.execute("UPDATE vet_moc SET so_da_xoa = 0")

    try:
        # sổ chưa có dòng nào: được ghi mốc số 0, lành, ghi tiếp được
        so, _ = nang("rong", lambda so: None)
        assert doc_moc(so) == MOC_SO_0 and so.kiem_chuoi() is None
        assert so.ghi(dong_moi(), T0).van_tay_truoc is None and so.kiem_chuoi() is None
        # sổ đã có dòng và có mốc: bước 0003 không đụng, chuỗi nối tiếp; rồi L6 ca 1 trên chính kho cũ này bị chặn
        so, cac = nang("co_dong", _ba_dong)
        assert doc_moc(so) == (3, 3, cac[2].van_tay, None, 0) and so.kiem_chuoi() is None
        assert so.ghi(dong_moi(), T0 + 3).van_tay_truoc == cac[2].van_tay and so.kiem_chuoi() is None
        lam_rong(so._kho.nd, "vet")
        lam_rong(so._kho.nd, "vet_moc")
        assert so.kiem_so().lanh is False
        with pytest.raises(SoVetHong):
            so.ghi(dong_moi(), T0 + 4)
        # sổ có dòng mà mốc đã mất từ khi còn khuôn 2: không được cấp mốc mới, là sổ hỏng
        so, _ = nang("mat_moc", mat_moc)
        assert doc_moc(so) is None and so.kiem_so().lanh is False
        with pytest.raises(SoVetHong):
            so.ghi(dong_moi(), T0 + 4)
        # CHỜ ĐIỀU PHỐI (chọn cách chặt): kho khuôn 2 đã có dòng bị bỏ chữ bằng code cũ, mốc chưa đếm, thì sau khi
        # nâng sổ báo hỏng; bước 0003 đúng chữ trang chi tiết không chỉnh số đó
        so, _ = nang("bo_chu_cu", bo_chu_kieu_cu)
        assert so.kiem_so().lanh is False and "bỏ chữ" in so.kiem_so().ly_do
        # HỞ ĐÃ NHẬN, CHỜ 1.8f: sổ bị xoá trắng cả dòng lẫn mốc TỪ KHI CÒN khuôn 2 thì lúc nâng trông như sổ chưa có gì,
        # được ghi mốc số 0 và báo lành; cùng loại với "xoá trắng rồi đặt mốc về số 0", chỉ mốc neo ngoài mới chặn
        so, _ = nang("xoa_trang", xoa_trang)
        assert doc_moc(so) == MOC_SO_0 and so.kiem_so().lanh is True, "hở đã nhận, chờ 1.8f"
    finally:
        for kho in da_mo:
            kho.dong()


@bai("T1.6", **NHAN_6_MOC)
def test_l6_so_da_ky_thi_khong_mo_duoc_khong_ky_va_cat_duoi_roi_sua_moc_khong_ky_bi_bat(mo_so):
    """Điểm L6 ca 2 và K23: cắt đuôi rồi sửa mốc cho khớp, mốc không ký, thì sổ báo lành; và code gọi thẳng mở sổ
    không đưa hàm ký thì ghi đè được mốc không ký lên sổ đã ký."""
    from loi.vet.so import SoVetHong

    mo_truoc = mo_so()  # mở không ký từ khi mốc còn là mốc số 0 (mốc số 0 của bước 0003 không ký)
    so = mo_so(ky=_ky)
    assert doc_moc(so) == MOC_SO_0 and so.kiem_so().lanh, "mốc số 0 không ký vẫn là sổ lành với sổ có hàm ký"
    cac = _ba_dong(so)
    moc = doc_moc(so)
    assert moc[3] == _ky(f"vet_moc:3:3:{cac[2].van_tay}:0"), "từ lần ghi đầu có hàm ký thì mốc luôn ký, phủ so_da_xoa"
    # sổ đã từng ký: không mở được khi không đưa hàm ký
    for kw in ({}, {"ky": None}):
        with pytest.raises(TuChoi):
            mo_so(**kw)
    # kết nối đã mở không ký từ trước: không ghi đè được mốc không ký lên sổ đã ký, cũng không báo lành
    with pytest.raises(SoVetHong):
        mo_truoc.ghi(dong_moi(), T0 + 5)
    assert mo_truoc.kiem_so().lanh is False and doc_moc(so) == moc and so.kiem_chuoi() is None
    # cắt đuôi rồi sửa mốc cho khớp, mốc không ký
    nd = so._kho.nd
    lam_rong(nd, "vet", "ma != ?", (cac[2].ma,))
    nd.execute("UPDATE vet_moc SET so_dong = 2, thu_tu_cuoi = 2, van_tay_cuoi = ?, chu_ky = NULL", (cac[1].van_tay,))
    kq = so.kiem_so()
    assert kq.lanh is False and "chữ ký" in kq.ly_do
    with pytest.raises(SoVetHong):
        so.ghi(dong_moi(), T0 + 6)
    with pytest.raises(SoVetHong):
        so.kiem_chuoi()
    # mốc có số dòng mà lại không ký, sổ rỗng: sổ có hàm ký cũng không nhận (chỉ mốc số 0 mới được không ký)
    lam_rong(nd, "vet")
    assert so.kiem_so().lanh is False


@bai("T1.6", **NHAN_6_MOC)
def test_ho_da_nhan_cho_1_8f_dat_lai_moc_cu_da_ky_va_xoa_trang_roi_dat_moc_ve_so_0_van_lot(mo_so):
    """HỞ ĐÃ NHẬN, CHỜ 1.8f (bản sửa thiết kế số 5, mục 8; điểm L6 ca 3). Bài này KHÔNG giữ một rào: nó ghi lại đúng
    hành vi hôm nay để lát sau thấy. Hai ca còn lọt cho tới khi có mốc neo ngoài tệp sổ: (1) cắt đuôi rồi đặt lại
    một dòng mốc cũ đã ký; (2) xoá trắng sổ rồi đặt dòng mốc về số 0. Phiên 1.8f đóng thì đổi hai dòng `is True`."""
    so = mo_so(ky=_ky)
    cac = [so.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(2)]
    moc_cu = doc_moc(so)
    so.ghi(dong_moi(noi_dung_da_che="Dòng bị cắt"), T0 + 2)
    nd = so._kho.nd
    # (1) cắt đuôi rồi đặt lại dòng mốc cũ đã ký, chép từ trước
    lam_rong(nd, "vet", "ma IN (?, ?)", (cac[0].ma, cac[1].ma))
    nd.execute("UPDATE vet_moc SET so_dong = ?, thu_tu_cuoi = ?, van_tay_cuoi = ?, chu_ky = ?, so_da_xoa = ?", moc_cu)
    assert so.kiem_so().lanh is True, "hở đã nhận, chờ 1.8f: phát lại mốc cũ đã ký"
    # (2) xoá trắng rồi đặt mốc về số 0 (mốc số 0 không ký)
    lam_rong(nd, "vet")
    nd.execute("UPDATE vet_moc SET so_dong = 0, thu_tu_cuoi = 0, van_tay_cuoi = '', chu_ky = NULL, so_da_xoa = 0")
    assert so.kiem_so().lanh is True, "hở đã nhận, chờ 1.8f: xoá trắng rồi đặt mốc về số 0"
    assert so.ghi(dong_moi(), T0 + 3).van_tay_truoc is None, "sổ nhận dòng mới như sổ vừa tạo"
