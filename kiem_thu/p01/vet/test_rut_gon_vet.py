"""T1.32: rút gọn vết. Dòng thường quá 12 tháng chỉ còn ai, làm gì, lúc nào; dòng của tiền, quyền, thẻ giữ đủ tới
5 năm; chuỗi vân tay vẫn kiểm được."""

import pytest

from dung.phu import bai
from kiem_thu.p01.vet.conftest import T0, byte_cua_kho, dong_moi, ma
from loi.hop_dong.chung import NGAY, Tien, TuChoi, kiem
from loi.hop_dong.m2_quyen import QuyetDinh, YDinh
from loi.hop_dong.m8_vet import Vet

NHAN = dict(lat="1.8", ma=["33.57"], cau=[146], nguyen_ly=["C10.4"])
NAM = 366 * NGAY  # 12 tháng không bao giờ dài hơn 366 ngày
NAM_5 = 1827 * NGAY  # 5 năm không bao giờ dài hơn 1827 ngày
VIEC = ma("viec", 3)


def _so():
    from loi.vet import so
    return so


def _giu_lau():
    """Các dòng của tiền, quyền, thẻ."""
    yd = YDinh(loai="tu_nghi")
    return {
        "có tiền": dong_moi("goi_model", ban_model="gia-1", ngu_canh=ma("ngu_canh", 1),
                            tien=Tien(so=40, loai_tien="USD")),
        "gắn với thẻ": dong_moi("kiem", the=ma("the", 1)),
        "dòng thẻ": dong_moi("the"),
        "đổi quyền": dong_moi("doi_quyen"),
        "dừng khẩn": dong_moi("dung_khan"),
        "cho mượn gói": dong_moi("cho_muon_goi"),
        "bị từ chối vào": dong_moi("tu_choi_vao"),
        "Cửa quyền từ chối": dong_moi("goi_cong_cu", y_dinh=yd,
                                      quyet_dinh=QuyetDinh(ket_qua="tu_choi", phai_go_ma=False, ly_do="dung_khan")),
        "Cửa quyền ra thẻ": dong_moi("goi_cong_cu", y_dinh=yd, quyet_dinh=QuyetDinh(
            ket_qua="the", ai_bam="anh", phai_go_ma=True, ly_do="dung_khan")),
    }


@bai("T1.32", **NHAN)
def test_dong_thuong_qua_12_thang_chi_con_ai_lam_gi_luc_nao_chuoi_van_lanh(so_vet, anh, noi):
    cu = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Anh mở trang Việc, đọc báo giá bàn trà", viec=VIEC, buoc=2), T0)
    lam = so_vet.ghi(dong_moi("goi_cong_cu", noi_dung_da_che="Đọc đơn DH-1042 của chị Lan", viec=VIEC,
                              y_dinh=YDinh(loai="tu_nghi"),
                              quyet_dinh=QuyetDinh(ket_qua="lam", phai_go_ma=False, ly_do="cap_nguoi")), T0 + 1)
    moi = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Anh mở trang Thẻ", viec=VIEC), T0 + 30 * NGAY)
    kq = so_vet.rut_gon(T0 + NAM + 1)
    assert (kq.da_rut, kq.con_lai, kq.chay_thu) == (2, 0, False)
    mot, hai, ba = so_vet.vi_sao(anh, VIEC)
    for truoc, sau in ((cu, mot), (lam, hai)):
        assert type(kiem(sau)) is Vet and (sau.noi_dung_da_che, sau.da_xoa) == ("", True)
        assert (sau.nguoi, sau.cua, sau.loai, sau.luc_tao, sau.viec) == (
            truoc.nguoi, truoc.cua, truoc.loai, truoc.luc_tao, truoc.viec), "còn ai, làm gì, lúc nào"
        assert (sau.ma, sau.van_tay, sau.van_tay_truoc, sau.van_tay_noi_dung) == (
            truoc.ma, truoc.van_tay, truoc.van_tay_truoc, truoc.van_tay_noi_dung)
    assert ba == moi, "dòng chưa quá 12 tháng còn nguyên"
    assert so_vet.kiem_chuoi() is None and so_vet.kiem_so().so_dong == 3
    tiep = so_vet.ghi(dong_moi(noi_dung_da_che="Dòng sau lần rút gọn"), T0 + NAM + 1)
    assert tiep.van_tay_truoc == moi.van_tay and so_vet.kiem_chuoi() is None
    so_vet.kho.dong()
    tho = byte_cua_kho(noi.goc)
    assert "Anh mở trang Thẻ".encode() in tho
    assert "báo giá bàn trà".encode() not in tho and "chị Lan".encode() not in tho, "chữ đã rút không còn trong tệp"


@pytest.mark.parametrize("ten", sorted(_giu_lau()))
@bai("T1.32", **NHAN)
def test_dong_cua_tien_quyen_the_giu_du_toi_5_nam(so_vet, ten):
    giu = so_vet.ghi(_giu_lau()[ten], T0)
    thuong = so_vet.ghi(dong_moi("xem"), T0)
    assert so_vet.rut_gon(T0 + NAM).da_rut == 1
    assert so_vet.dong[0] == giu and so_vet.dong[1].da_xoa is True
    assert so_vet.rut_gon(T0 + 5 * 365 * NGAY).da_rut == 0, "chưa đủ 5 năm lịch thì chưa rút"
    assert so_vet.dong[0] == giu
    assert so_vet.rut_gon(T0 + NAM_5).da_rut == 1
    sau = so_vet.dong[0]
    assert (sau.noi_dung_da_che, sau.da_xoa, sau.van_tay, sau.tien, sau.the, sau.quyet_dinh) == (
        "", True, giu.van_tay, giu.tien, giu.the, giu.quyet_dinh)
    assert so_vet.kiem_chuoi() is None and thuong.van_tay == so_vet.dong[1].van_tay


@bai("T1.32", **NHAN)
def test_chua_toi_han_thi_khong_dong_nao_doi(so_vet):
    cac = [so_vet.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(3)]
    assert so_vet.rut_gon(T0 + 365 * NGAY - 1).da_rut == 0 and so_vet.dong == tuple(cac)


@bai("T1.32", **NHAN)
def test_rut_gon_chay_thu_co_gioi_han_goi_lai_khong_lam_gi_them(so_vet):
    cac = [so_vet.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(7)]
    thu = so_vet.rut_gon(T0 + NAM + 10, chay_thu=True)
    assert (thu.da_rut, thu.con_lai, thu.chay_thu) == (7, 0, True) and so_vet.dong == tuple(cac)
    mot = so_vet.rut_gon(T0 + NAM + 10, toi_da=5)
    assert (mot.da_rut, mot.con_lai) == (5, 2) and [v.da_xoa for v in so_vet.dong] == [True] * 5 + [False] * 2
    hai = so_vet.rut_gon(T0 + NAM + 10, toi_da=5)
    assert (hai.da_rut, hai.con_lai) == (2, 0)
    assert so_vet.rut_gon(T0 + NAM + 10).da_rut == 0 and so_vet.kiem_chuoi() is None
    luc = so_vet.kho.nd.execute("SELECT DISTINCT luc_rut_gon FROM vet").fetchall()
    assert luc == [(T0 + NAM + 10,)], "dòng nào rút lúc nào có ghi lại, để phân biệt với xoá chữ theo yêu cầu"


@bai("T1.32", **NHAN)
def test_han_giu_doi_duoc_va_dau_vao_sai_thi_tu_choi(so_vet):
    so = _so()
    assert (so.HAN_THUONG, so.HAN_GIU_LAU) == (NAM, NAM_5)
    so_vet.ghi(dong_moi("xem"), T0)
    so_vet.ghi(dong_moi("doi_quyen"), T0)
    assert so_vet.rut_gon(T0 + 90 * NGAY, han_thuong=90 * NGAY, han_giu_lau=180 * NGAY).da_rut == 1
    assert so_vet.rut_gon(T0 + 180 * NGAY, han_thuong=90 * NGAY, han_giu_lau=180 * NGAY).da_rut == 1
    for sai in (dict(luc=None), dict(luc=-1), dict(luc=True), dict(luc=T0, toi_da=0), dict(luc=T0, toi_da=10_001),
                dict(luc=T0, han_thuong=0), dict(luc=T0, han_thuong=NAM, han_giu_lau=NAM - 1),
                dict(luc=T0, chay_thu="co")):
        with pytest.raises(TuChoi):
            so_vet.rut_gon(**sai)
