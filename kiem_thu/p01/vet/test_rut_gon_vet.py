"""T1.32: rút gọn vết và xoá chữ. Dòng thường quá 12 tháng chỉ còn ai, làm gì, lúc nào và các ô máy đọc (câu 241);
dòng của tiền, quyền, thẻ, đăng nhập, đổi cài đặt giữ đủ tới 5 năm (câu 242); chỉ cấp chu rút gọn và xoá chữ, hạn
có sàn, lần nào cũng để lại dòng vết loại xoa mang đúng người gọi (câu 243); khách xin xoá là ngoại lệ, chỉ với
dòng của đúng khách đó (câu 245); dòng vết loại xoa (của lần xoá chữ, lần rút gọn, lần dọn thùng rác) cũng giữ đủ 5
năm (câu 255, thêm vào câu 242); chuỗi vân tay vẫn kiểm được."""

import dataclasses

import pytest

from dung.phu import bai
from kiem_thu.p01.vet.conftest import T0, byte_cua_kho, doc_moc, dong_moi, ma, nguoi_bia
from loi.hop_dong.chung import NGAY, Ai, Tien, TuChoi, kiem
from loi.hop_dong.m2_quyen import QuyetDinh, YDinh
from loi.hop_dong.m8_vet import Vet


NHAN = dict(lat="1.8", ma=["33.57"], cau=[146], nguyen_ly=["C10.4"])
NHAN_241 = dict(lat="1.8", ma=["33.57"], cau=[146, 241], nguyen_ly=["C10.4"])  # sau rút gọn dòng còn những ô nào
NHAN_242 = dict(lat="1.8", ma=["33.57"], cau=[146, 242], nguyen_ly=["C10.4"])  # dòng nào giữ đủ 5 năm
NHAN_243 = dict(lat="1.8", ma=["33.57"], cau=[146, 243], nguyen_ly=["C10.4"])  # chỉ Chủ xoá chữ, sàn của hai hạn
NHAN_245 = dict(lat="1.8", ma=["33.57"], cau=[146, 245], nguyen_ly=["C10.4"])  # khách xin xoá là ngoại lệ
# dòng vết loại xoa cũng giữ 5 năm (bản sửa thiết kế số 6, phiên nối 1.8g)
NHAN_255 = dict(lat="1.8", ma=["33.57"], cau=[146, 242, 255], nguyen_ly=["C10.4"])
NAM = 366 * NGAY  # 12 tháng không bao giờ dài hơn 366 ngày
NAM_5 = 1827 * NGAY  # 5 năm không bao giờ dài hơn 1827 ngày
VIEC = ma("viec", 3)
KHACH = ma("khach", 5)
KHONG_PHAI_CHU = ("quan_ly", "thanh_vien", "chi_hoi", "khach")


def _so():
    from loi.vet import so
    return so


def _giu_lau():
    """Các dòng của tiền, quyền, thẻ, theo câu 242 thêm đăng nhập, đổi cài đặt, và theo câu 255 thêm loại xoa."""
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
        "đăng nhập": dong_moi("dang_nhap"),
        "đổi cài đặt": dong_moi("doi_cai_dat"),
        "dòng xoa": dong_moi("xoa"),
        "Cửa quyền từ chối": dong_moi("goi_cong_cu", y_dinh=yd,
                                      quyet_dinh=QuyetDinh(ket_qua="tu_choi", phai_go_ma=False, ly_do="dung_khan")),
        "Cửa quyền ra thẻ": dong_moi("goi_cong_cu", y_dinh=yd, quyet_dinh=QuyetDinh(
            ket_qua="the", ai_bam="anh", phai_go_ma=True, ly_do="dung_khan")),
    }


def _chi_mat_chu(truoc: Vet, sau: Vet) -> bool:
    """Dòng sau khi bỏ chữ: chỉ ô chữ và dấu đã xoá đổi, mọi ô khác (ai, làm gì, lúc nào, ô máy đọc, vân tay) y cũ."""
    return (sau.noi_dung_da_che, sau.da_xoa) == ("", True) and type(kiem(sau)) is Vet and (
        dataclasses.replace(sau, noi_dung_da_che=truoc.noi_dung_da_che, da_xoa=False) == truoc)


def _dong_xoa(so_vet):
    return [v for v in so_vet.dong if v.loai == "xoa"]


@bai("T1.32", **NHAN_241)
def test_dong_thuong_qua_12_thang_chi_con_ai_lam_gi_luc_nao_chuoi_van_lanh(so_vet, anh, noi):
    cu = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Anh mở trang Việc, đọc báo giá bàn trà", viec=VIEC, buoc=2), T0)
    lam = so_vet.ghi(dong_moi("goi_cong_cu", noi_dung_da_che="Đọc đơn DH-1042 của chị Lan", viec=VIEC,
                              y_dinh=YDinh(loai="tu_nghi"), phieu_kiem=ma("phieu_kiem", 4),
                              quyet_dinh=QuyetDinh(ket_qua="lam", phai_go_ma=False, ly_do="cap_nguoi")), T0 + 1)
    moi = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Anh mở trang Thẻ", viec=VIEC), T0 + 30 * NGAY)
    kq = so_vet.rut_gon(anh, T0 + NAM + 1)
    assert (kq.da_rut, kq.con_lai, kq.chay_thu) == (2, 0, False)
    mot, hai, ba = so_vet.vi_sao(anh, VIEC)
    for truoc, sau in ((cu, mot), (lam, hai)):
        assert _chi_mat_chu(truoc, sau), "câu 241: bỏ hết chữ, giữ ai, làm gì, lúc nào và các ô máy đọc"
        assert (sau.nguoi, sau.cua, sau.loai, sau.luc_tao, sau.viec, sau.buoc) == (
            truoc.nguoi, truoc.cua, truoc.loai, truoc.luc_tao, truoc.viec, truoc.buoc), "còn ai, làm gì, lúc nào"
        assert (sau.quyet_dinh, sau.y_dinh, sau.phieu_kiem, sau.ban_model) == (
            truoc.quyet_dinh, truoc.y_dinh, truoc.phieu_kiem, truoc.ban_model)
        assert (sau.ma, sau.van_tay, sau.van_tay_truoc, sau.van_tay_noi_dung) == (
            truoc.ma, truoc.van_tay, truoc.van_tay_truoc, truoc.van_tay_noi_dung), "không đổi cách tính vân tay"
    assert ba == moi, "dòng chưa quá 12 tháng còn nguyên"
    (xoa,) = _dong_xoa(so_vet)  # dòng vết của chính lần rút gọn
    xem = so_vet.dong[-1]  # dòng vết xem của lần gọi `vi_sao` ở trên
    assert so_vet.kiem_chuoi() is None and so_vet.kiem_so().so_dong == 5 and xem.loai == "xem"
    tiep = so_vet.ghi(dong_moi(noi_dung_da_che="Dòng sau lần rút gọn"), T0 + NAM + 1)
    assert (xoa.van_tay_truoc, xem.van_tay_truoc, tiep.van_tay_truoc) == (moi.van_tay, xoa.van_tay, xem.van_tay)
    assert so_vet.kiem_chuoi() is None
    so_vet._kho.dong()
    tho = byte_cua_kho(noi.goc)
    assert "Anh mở trang Thẻ".encode() in tho
    assert "báo giá bàn trà".encode() not in tho and "chị Lan".encode() not in tho, "chữ đã rút không còn trong tệp"


@pytest.mark.parametrize("ten", sorted(_giu_lau()))
@bai("T1.32", **NHAN_242)
def test_dong_cua_tien_quyen_the_giu_du_toi_5_nam(so_vet, anh, ten):
    giu = so_vet.ghi(_giu_lau()[ten], T0)
    thuong = so_vet.ghi(dong_moi("xem"), T0)
    assert so_vet.rut_gon(anh, T0 + NAM).da_rut == 1
    assert so_vet.dong[0] == giu and so_vet.dong[1].da_xoa is True
    # câu 255: dòng vết loại xoa của lần rút đầu cũng là dòng giữ 5 năm, nên lần này không còn gì để rút
    assert so_vet.rut_gon(anh, T0 + 5 * 365 * NGAY).da_rut == 0
    assert so_vet.dong[0] == giu, "chưa đủ 5 năm lịch thì chưa rút"
    assert so_vet.rut_gon(anh, T0 + NAM_5).da_rut == 1
    sau = so_vet.dong[0]
    assert _chi_mat_chu(giu, sau)
    assert (sau.noi_dung_da_che, sau.da_xoa, sau.van_tay, sau.tien, sau.the, sau.quyet_dinh) == (
        "", True, giu.van_tay, giu.tien, giu.the, giu.quyet_dinh)
    assert so_vet.kiem_chuoi() is None and thuong.van_tay == so_vet.dong[1].van_tay


@bai("T1.32", **NHAN)
def test_chua_toi_han_thi_khong_dong_nao_doi(so_vet, anh):
    cac = [so_vet.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(3)]
    assert so_vet.rut_gon(anh, T0 + 365 * NGAY - 1).da_rut == 0
    assert so_vet.dong == tuple(cac), "không rút được dòng nào thì cũng không ghi dòng vết nào"


@bai("T1.32", **NHAN_243)
def test_rut_gon_chay_thu_co_gioi_han_goi_lai_khong_lam_gi_them(so_vet, anh):
    cac = [so_vet.ghi(dong_moi(noi_dung_da_che=f"Dòng {i}"), T0 + i) for i in range(7)]
    thu = so_vet.rut_gon(anh, T0 + NAM + 10, chay_thu=True)
    assert (thu.da_rut, thu.con_lai, thu.chay_thu) == (7, 0, True)
    assert so_vet.dong == tuple(cac), "chạy thử chỉ đếm: không bỏ chữ, không ghi dòng vết"
    mot = so_vet.rut_gon(anh, T0 + NAM + 10, toi_da=5)
    assert (mot.da_rut, mot.con_lai) == (5, 2)
    assert [v.da_xoa for v in so_vet.dong] == [True] * 5 + [False] * 3, "năm dòng cũ, rồi hai dòng chờ và dòng xoa"
    hai = so_vet.rut_gon(anh, T0 + NAM + 10, toi_da=5)
    assert (hai.da_rut, hai.con_lai) == (2, 0)
    assert so_vet.rut_gon(anh, T0 + NAM + 10).da_rut == 0 and so_vet.kiem_chuoi() is None
    luc = so_vet._kho.nd.execute("SELECT DISTINCT luc_rut_gon FROM vet WHERE luc_rut_gon IS NOT NULL").fetchall()
    assert luc == [(T0 + NAM + 10,)], "dòng nào rút lúc nào có ghi lại, để phân biệt với xoá chữ theo yêu cầu"
    xoa = _dong_xoa(so_vet)
    assert len(xoa) == 2 and len(so_vet.dong) == 9, "mỗi lần rút được ít nhất một dòng là đúng một dòng vết"
    assert all(v.nguoi == Ai(loai="nguoi", ma=anh.nguoi) and v.luc_tao == T0 + NAM + 10 for v in xoa)
    assert "5 dòng" in xoa[0].noi_dung_da_che and "2 dòng" in xoa[1].noi_dung_da_che


@bai("T1.32", **NHAN_243)
def test_han_giu_doi_duoc_nhung_khong_thap_hon_12_thang_va_5_nam(so_vet, anh):
    so = _so()
    assert (so.HAN_THUONG, so.HAN_GIU_LAU) == (NAM, NAM_5)
    cac = (so_vet.ghi(dong_moi("xem"), T0), so_vet.ghi(dong_moi("doi_quyen"), T0))
    dai = dict(han_thuong=NAM + 30 * NGAY, han_giu_lau=NAM_5 + 30 * NGAY)  # anh đặt hạn dài hơn thì được
    assert so_vet.rut_gon(anh, T0 + NAM + 29 * NGAY, **dai).da_rut == 0
    for sai in (dict(luc=None), dict(luc=-1), dict(luc=True), dict(luc=T0, toi_da=0), dict(luc=T0, toi_da=10_001),
                dict(luc=T0, han_thuong=0), dict(luc=T0, han_thuong=NAM_5 + 1, han_giu_lau=NAM_5),
                dict(luc=T0, chay_thu="co"),
                dict(luc=T0 + 6 * NAM, han_thuong=NAM - 1), dict(luc=T0 + 6 * NAM, han_giu_lau=NAM_5 - 1),
                dict(luc=T0 + 6 * NAM, han_thuong=90 * NGAY, han_giu_lau=180 * NGAY),
                dict(luc=T0 + 6 * NAM, han_thuong=NAM - 1, chay_thu=True)):
        with pytest.raises(TuChoi):
            so_vet.rut_gon(anh, **sai)
    assert so_vet.dong == cac, "lời gọi bị từ chối không đổi dòng nào, không ghi dòng nào"
    assert so_vet.rut_gon(anh, T0 + NAM + 30 * NGAY, **dai).da_rut == 1
    # câu 255: dòng xoa của lần rút trên cũng giữ 5 năm, nên trước hạn anh đặt không còn dòng nào để rút
    assert so_vet.dong[1] == cac[1] and so_vet.rut_gon(anh, T0 + NAM_5 + 29 * NGAY, **dai).da_rut == 0
    assert so_vet.dong[1] == cac[1] and len(so_vet.dong) == 3, "dòng đổi quyền còn nguyên tới đúng hạn anh đặt"
    assert so_vet.rut_gon(anh, T0 + NAM_5 + 30 * NGAY, **dai).da_rut == 1 and _chi_mat_chu(cac[1], so_vet.dong[1])


# ---------- đường vượt rào của báo cáo an toàn, điểm L6 ----------


@bai("T1.32", **NHAN_243)
def test_l6_rut_gon_han_mot_mili_giay_khong_nguoi_khong_bo_duoc_chu_nao(so_vet, anh):
    """Ca người kiểm đã chạy: `rut_gon(luc, han_thuong=1, han_giu_lau=1)` bỏ chữ của mọi dòng ngay, kể cả dòng tiền
    và quyền, không cần người, không để lại dòng vết nào."""
    cac = tuple(so_vet.ghi(d, T0) for d in (dong_moi("xem", noi_dung_da_che="Chị Lan hỏi giá bàn trà"),
                                            dong_moi("doi_quyen", noi_dung_da_che="Anh đổi vai của Cường"),
                                            dong_moi("kiem", tien=Tien(so=5, loai_tien="USD"))))
    with pytest.raises(TuChoi):
        so_vet.rut_gon(T0 + 1, han_thuong=1, han_giu_lau=1)  # đúng lời gọi cũ: không đưa người
    with pytest.raises(TuChoi):
        so_vet.rut_gon(anh, T0 + 1, han_thuong=1, han_giu_lau=1)  # có người cấp chu, hạn vẫn không xuống dưới sàn
    for cap in KHONG_PHAI_CHU:
        for nguoi in (nguoi_bia(cap, nguoi=2), None, "anh"):
            with pytest.raises(TuChoi):
                so_vet.rut_gon(nguoi, T0 + 10 * NAM)  # hạn đúng mà người không có cấp chu
            with pytest.raises(TuChoi):
                so_vet.rut_gon(nguoi, T0 + 10 * NAM, chay_thu=True)
    assert so_vet.dong == cac and so_vet.kiem_chuoi() is None
    kq = so_vet.rut_gon(anh, T0 + NAM)  # lời gọi đúng: chỉ dòng thường, và để lại vết mang người gọi
    assert kq.da_rut == 1 and so_vet.dong[1:3] == cac[1:]
    (xoa,) = _dong_xoa(so_vet)
    assert xoa.nguoi == Ai(loai="nguoi", ma=anh.nguoi) and xoa.cua == anh.cua and "1 dòng" in xoa.noi_dung_da_che


@bai("T1.32", **NHAN_243)
def test_l6_chi_hoi_khong_xoa_duoc_chu_va_dong_xoa_khong_do_ben_goi_dua(so_vet, anh):
    """Ca người kiểm đã chạy: ngữ cảnh Chỉ hỏi xoá chữ của dòng `doi_quyen`, dòng xoa tự đưa ghi người là `zero`."""
    quyen = so_vet.ghi(dong_moi("doi_quyen", noi_dung_da_che="Anh đổi vai của Cường thành Quản lý"), T0)
    thuong = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Nhi mở trang Việc", viec=VIEC), T0)
    gia = dong_moi("xoa", nguoi=Ai(loai="zero"), noi_dung_da_che="Dọn dẹp định kỳ")
    for cap in KHONG_PHAI_CHU:
        nguoi = nguoi_bia(cap, nguoi=2)
        with pytest.raises(TuChoi):
            so_vet.xoa_chu(nguoi, quyen.ma, gia, T0 + 10)  # đúng lời gọi cũ
        for dich in (quyen, thuong):
            with pytest.raises(TuChoi):
                so_vet.xoa_chu(nguoi, dich.ma, T0 + 10, "chu_xoa")
    with pytest.raises(TuChoi):
        so_vet.xoa_chu(anh, thuong.ma, gia, T0 + 10)  # cấp chu cũng không đưa được dòng xoa của mình vào
    assert so_vet.dong == (quyen, thuong)
    with pytest.raises(TuChoi):
        so_vet.xoa_chu(anh, quyen.ma, T0 + NAM_5 - 1, "chu_xoa")  # dòng giữ 5 năm chưa hết hạn: Chủ cũng không
    assert so_vet.dong == (quyen, thuong)
    sau = so_vet.xoa_chu(anh, thuong.ma, T0 + 10, "chu_xoa")
    assert _chi_mat_chu(thuong, sau) and so_vet.dong[0] == quyen
    (xoa,) = _dong_xoa(so_vet)
    assert xoa.nguoi == Ai(loai="nguoi", ma=anh.nguoi) and xoa.cua == anh.cua, "dòng xoa mang đúng người đang gọi"
    assert "chu_xoa" in xoa.noi_dung_da_che and thuong.ma in xoa.noi_dung_da_che and "Nhi" not in xoa.noi_dung_da_che
    het_han = so_vet.xoa_chu(anh, quyen.ma, T0 + NAM_5, "chu_xoa")  # hết 5 năm thì Chủ xoá được
    assert _chi_mat_chu(quyen, het_han) and so_vet.kiem_chuoi() is None


@pytest.mark.parametrize("ten", sorted(_giu_lau()))
@bai("T1.32", **NHAN_243)
def test_dong_giu_5_nam_chua_het_han_thi_xoa_chu_tu_choi(so_vet, anh, ten):
    giu = so_vet.ghi(_giu_lau()[ten], T0)
    for luc in (T0 + 1, T0 + NAM, T0 + NAM_5 - 1):
        with pytest.raises(TuChoi):
            so_vet.xoa_chu(anh, giu.ma, luc, "chu_xoa")
    assert so_vet.dong == (giu,)


@bai("T1.32", **NHAN_243)
def test_xoa_chu_dau_vao_sai_va_ly_do_ngoai_danh_sach_thi_tu_choi(so_vet, anh):
    so = _so()
    assert so.LY_DO_XOA == ("chu_xoa", "khach_xin_xoa")
    dong = so_vet.ghi(dong_moi("xem", viec=VIEC), T0)
    for sai in (dict(ly_do="don_dep"), dict(ly_do=None), dict(ly_do=""), dict(luc=None), dict(luc=-1),
                dict(luc=True), dict(ma_vet="vet-khong-dung-ma"), dict(ma_vet=ma("vet", 99)), dict(ma_vet=()),
                dict(ma_vet=(dong.ma, dong.ma)), dict(ma_vet=[dong.ma]),
                dict(khach=KHACH),  # mã khách chỉ đi với lý do khach_xin_xoa
                dict(ly_do="khach_xin_xoa"), dict(ly_do="khach_xin_xoa", khach=ma("nguoi", 1))):
        with pytest.raises(TuChoi):
            so_vet.xoa_chu(anh, **{**dict(ma_vet=dong.ma, luc=T0 + 1, ly_do="chu_xoa"), **sai})
    with pytest.raises(TypeError):
        so_vet.xoa_chu(anh, dong.ma, T0 + 1)  # không có lý do mặc định
    for kw in (dict(viec=(VIEC,)), dict(khach=KHACH, viec=(VIEC,)), dict(khach=KHACH, viec=VIEC)):
        with pytest.raises(TypeError):  # lối danh sách mã việc đã bỏ hẳn (M5): không còn tham số `viec`
            so_vet.xoa_chu(anh, dong.ma, T0 + 1, "khach_xin_xoa", **kw)
    assert so_vet.dong == (dong,)
    mot = so_vet.xoa_chu(anh, dong.ma, T0 + 1, "chu_xoa")
    hai = so_vet.xoa_chu(anh, dong.ma, T0 + 2, "chu_xoa")  # gọi lại: không làm gì thêm ngoài dòng vết mới
    assert mot == hai and [("1 dòng" in v.noi_dung_da_che, "0 dòng" in v.noi_dung_da_che)
                           for v in _dong_xoa(so_vet)] == [(True, False), (False, True)]


# ---------- câu 245: khách xin xoá là ngoại lệ của dòng giữ 5 năm ----------


def _so_co_khach(so_vet):
    """Sổ có dòng của khách 5 (kể cả dòng có tiền, dòng gắn thẻ), dòng của việc phục vụ khách đó, và dòng không dính
    gì tới khách đó."""
    khach, khach_khac = Ai(loai="khach", ma=KHACH), Ai(loai="khach", ma=ma("khach", 6))
    viec_khach, viec_khac = ma("viec", 51), ma("viec", 52)
    return viec_khach, viec_khac, {
        "khach_noi": so_vet.ghi(dong_moi("xem", nguoi=khach, cua="zalo_oa", viec=viec_khach,
                                         noi_dung_da_che="Chị Lan nhắn: giao bàn trà về Thủ Đức"), T0),
        "khach_tra_tien": so_vet.ghi(dong_moi("kiem", nguoi=khach, cua="zalo_oa", tien=Tien(so=450000, loai_tien="VND"),
                                              noi_dung_da_che="Chị Lan chuyển khoản đơn DH-1042"), T0 + 1),
        "the_cua_viec": so_vet.ghi(dong_moi("the", viec=viec_khach, the=ma("the", 9),
                                            noi_dung_da_che="Thẻ duyệt: hoàn tiền cho chị Lan"), T0 + 2),
        "khach_khac": so_vet.ghi(dong_moi("kiem", nguoi=khach_khac, cua="zalo_oa", tien=Tien(so=9, loai_tien="USD"),
                                          noi_dung_da_che="Anh Hùng chuyển khoản"), T0 + 3),
        "quyen": so_vet.ghi(dong_moi("doi_quyen", viec=viec_khac, noi_dung_da_che="Anh đổi vai của Cường"), T0 + 4),
    }


@bai("T1.32", **NHAN_245)
def test_khach_xin_xoa_bo_chu_ngay_ca_dong_5_nam_dong_con_ai_lam_gi_luc_nao_so_tien(so_vet, anh, noi):
    _, _, d = _so_co_khach(so_vet)
    cua_khach = (d["khach_noi"], d["khach_tra_tien"])  # dòng mà ô nguoi là đúng khách đó; thẻ của việc thì không (M5)
    with pytest.raises(TuChoi):
        so_vet.xoa_chu(anh, d["khach_tra_tien"].ma, T0 + 9, "chu_xoa")  # không qua lối ngoại lệ thì vẫn bị từ chối
    sau = so_vet.xoa_chu(anh, tuple(v.ma for v in cua_khach), T0 + 10, "khach_xin_xoa", khach=KHACH)
    assert len(sau) == 2 and all(_chi_mat_chu(t, s) for t, s in zip(cua_khach, sau))
    assert sau[1].tien == Tien(so=450000, loai_tien="VND") and sau[1].nguoi == Ai(loai="khach", ma=KHACH)
    assert so_vet.dong[2:5] == (d["the_cua_viec"], d["khach_khac"], d["quyen"]), "dòng không phải của khách đó còn nguyên"
    assert so_vet.kiem_chuoi() is None and so_vet.kiem_so().so_dong == 6
    (xoa,) = _dong_xoa(so_vet)
    assert xoa.nguoi == Ai(loai="nguoi", ma=anh.nguoi) and xoa.luc_tao == T0 + 10
    assert all(m in xoa.noi_dung_da_che for m in ("khach_xin_xoa", KHACH, "2 dòng"))
    assert "Lan" not in xoa.noi_dung_da_che
    so_vet._kho.dong()
    tho = byte_cua_kho(noi.goc)
    assert "Anh Hùng".encode() in tho and "Chị Lan".encode() not in tho and "Thủ Đức".encode() not in tho
    assert "DH-1042".encode() not in tho and "hoàn tiền cho chị Lan".encode() in tho  # thẻ của việc còn nguyên


@bai("T1.32", **NHAN_245)
def test_khach_xin_xoa_ma_dong_khong_phai_cua_khach_do_thi_tu_choi_ke_ca_khi_kem_ma_viec(so_vet, anh):
    _, viec_khac, d = _so_co_khach(so_vet)
    truoc = so_vet.dong
    ca = [
        (d["quyen"].ma, dict(khach=KHACH)),  # dòng 5 năm của người khác, mượn lý do khách xin xoá
        (d["khach_khac"].ma, dict(khach=KHACH)),  # dòng của một khách khác
        (d["the_cua_viec"].ma, dict(khach=KHACH)),  # dòng của việc phục vụ khách, ô nguoi không phải khách đó
        ((d["khach_noi"].ma, d["quyen"].ma), dict(khach=KHACH)),  # một dòng lạ: từ chối cả lời gọi
        (d["khach_noi"].ma, dict(khach=ma("khach", 6))),  # mã khách không phải của dòng
    ]
    for ma_vet, kw in ca:
        with pytest.raises(TuChoi):
            so_vet.xoa_chu(anh, ma_vet, T0 + 10, "khach_xin_xoa", **kw)
    for cap in KHONG_PHAI_CHU:  # lối ngoại lệ vẫn chỉ cấp chu gọi được, khách tự gọi cũng không
        with pytest.raises(TuChoi):
            so_vet.xoa_chu(nguoi_bia(cap, nguoi=5), d["khach_noi"].ma, T0 + 10, "khach_xin_xoa", khach=KHACH)
    assert so_vet.dong == truoc, "lời gọi bị từ chối không bỏ chữ nào và không ghi dòng nào"
    with pytest.raises(TypeError):  # lối danh sách mã việc đã bỏ (M5): không còn tham số `viec`
        so_vet.xoa_chu(anh, d["quyen"].ma, T0 + 11, "khach_xin_xoa", khach=KHACH, viec=(viec_khac,))
    assert so_vet.dong == truoc and so_vet.kiem_chuoi() is None


# ---------- phiên nối 1.8d: mốc giữ số dòng đã bỏ chữ; chữ đã bỏ không nằm lại trong tệp nào ----------

NHAN_MOC = dict(lat="1.8", ma=["33.57", "33.58"], cau=[146, 243], nguyen_ly=["C10.4"])


def _ky(chu: str) -> str:  # khoá ký bịa của bài
    import hashlib
    import hmac
    return hmac.new(b"khoa-ky-bia-cua-bai", chu.encode(), hashlib.sha256).hexdigest()


def _so_da_xoa(so_vet) -> tuple:
    """(số trong mốc, số dòng đang mang dấu đã xoá)."""
    return doc_moc(so_vet)[4], so_vet._kho.nd.execute("SELECT count(*) FROM vet WHERE da_xoa = 1").fetchone()[0]


@pytest.mark.parametrize("co_ky", [False, True], ids=["khong_ky", "co_ky"])
@bai("T1.32", **NHAN_MOC)
def test_l6_moc_giu_so_dong_da_bo_chu_bo_chu_len_khong_qua_so_vet_thi_so_hong(mo_so, anh, co_ky):
    """Điểm L6 ca 4: `UPDATE vet SET noi_dung_da_che='', da_xoa=1` lên dòng `doi_quyen`, không có dòng xoa nào, mà
    sổ vẫn báo lành. Mốc cuối giữ `so_da_xoa`; `xoa_chu`, `rut_gon` tăng nó trong cùng giao dịch; lệch số đếm thật
    là sổ hỏng; có hàm ký thì chữ ký phủ cả số này."""
    so = mo_so(ky=_ky) if co_ky else mo_so()
    S = _so()
    thuong = [so.ghi(dong_moi(noi_dung_da_che=f"Dòng thường {i}"), T0 + i) for i in range(4)]
    quyen = so.ghi(dong_moi("doi_quyen", noi_dung_da_che="Đổi cấp của Nhi"), T0 + 5)
    assert _so_da_xoa(so) == (0, 0)
    so.xoa_chu(anh, thuong[0].ma, T0 + 6, "chu_xoa")
    assert _so_da_xoa(so) == (1, 1) and so.kiem_chuoi() is None
    so.xoa_chu(anh, (thuong[0].ma, thuong[1].ma), T0 + 7, "chu_xoa")  # dòng đã bỏ chữ không đếm hai lần
    assert _so_da_xoa(so) == (2, 2) and so.kiem_chuoi() is None
    assert so.rut_gon(anh, T0 + NAM + 4, chay_thu=True).da_rut == 2 and _so_da_xoa(so) == (2, 2), "chạy thử không tăng"
    assert so.rut_gon(anh, T0 + NAM + 4, toi_da=1).da_rut == 1 and _so_da_xoa(so) == (3, 3)
    assert so.rut_gon(anh, T0 + NAM + 4).da_rut == 1 and _so_da_xoa(so) == (4, 4) and so.kiem_chuoi() is None
    moc = doc_moc(so)
    if co_ky:
        assert moc[3] == _ky(f"vet_moc:{moc[0]}:{moc[1]}:{moc[2]}:4"), "chữ ký phủ cả số dòng đã bỏ chữ"
    assert mo_so(ky=_ky if co_ky else None).kiem_chuoi() is None, "mở lại vẫn lành"
    # đúng ca người kiểm đã chạy: bỏ chữ lén dòng đổi quyền, không qua Sổ vết, không có dòng xoa
    nd = so._kho.nd
    nd.execute("UPDATE vet SET noi_dung_da_che = '', da_xoa = 1 WHERE ma = ?", (quyen.ma,))
    kq = so.kiem_so()
    assert kq.lanh is False and "bỏ chữ" in kq.ly_do and _so_da_xoa(so) == (4, 5)
    with pytest.raises(S.SoVetHong):
        so.kiem_chuoi()
    # sửa luôn số trong mốc cho khớp: có chữ ký thì lộ; chưa có khoá của lõi thì không chặn được (bản gốc M8 nói thẳng)
    nd.execute("UPDATE vet_moc SET so_da_xoa = 5")
    kq = so.kiem_so()
    if co_ky:
        assert kq.lanh is False and "chữ ký" in kq.ly_do
        with pytest.raises(S.SoVetHong):
            so.ghi(dong_moi(), T0 + NAM + 9)
    else:
        assert kq.lanh is True, "mốc chưa ký: xoá chữ lén kèm sửa mốc không lộ, chờ khoá của lõi (lát 1.10)"


@bai("T1.32", **NHAN_243)
def test_bo_chu_xong_thi_don_wal_chu_cu_khong_con_trong_tep_nao_ke_ca_dong_dai_tran_trang(so_vet, anh, noi, mo_so):
    """Sau khi bỏ chữ, Sổ vết gọi `don_wal` của `loi\\kho\\mo.py`: tệp WAL về rỗng, chữ cũ không nằm lại ở tệp nào
    của kho, kể cả dòng dài tràn nhiều trang (bàn giao 1.6c, điểm chờ 4). Thử trên đúng hai lệnh bỏ chữ của Sổ vết."""
    import inspect

    S = _so()
    nguon = inspect.getsource(S)
    assert "don_wal(" in nguon and "wal_checkpoint" not in nguon, "dùng hàm dồn của kho, không tự viết lệnh dồn"
    wal = noi.so_bo_nao(anh.bo_nao)
    wal = wal.with_name(wal.name + "-wal")
    dai = {ten: " ".join(f"{ten}manh{i:05d}" for i in range(1200)) for ten in ("xoatay", "rutgon", "khachxin")}
    ngan = so_vet.ghi(dong_moi(noi_dung_da_che="Chữ ngắn sẽ bỏ: quabuoi"), T0)
    cac = {ten: so_vet.ghi(dong_moi(noi_dung_da_che=chu, nguoi=Ai(loai="khach", ma=KHACH), cua="zalo_oa"), T0 + 1)
           for ten, chu in dai.items()}
    assert all(cac[ten].noi_dung_da_che == dai[ten] and len(dai[ten].encode()) > 4 * 4096 for ten in dai)  # tràn nhiều trang
    tho = byte_cua_kho(noi.goc)
    assert all(f"{ten}manh01199".encode() in tho for ten in dai) and b"quabuoi" in tho, "bài đang đọc đúng tệp sổ"

    def sach(*ten):
        assert so_vet.cho_don_wal is False and (not wal.exists() or wal.stat().st_size == 0), "tệp WAL đã về rỗng"
        tho = byte_cua_kho(noi.goc)
        return all(f"{t}manh".encode() not in tho for t in ten)

    so_vet.xoa_chu(anh, (ngan.ma, cac["xoatay"].ma), T0 + 2, "chu_xoa")
    assert sach("xoatay") and b"quabuoi" not in byte_cua_kho(noi.goc)
    so_vet.xoa_chu(anh, cac["khachxin"].ma, T0 + 3, "khach_xin_xoa", khach=KHACH)
    assert sach("xoatay", "khachxin")
    assert so_vet.rut_gon(anh, T0 + NAM + 5).da_rut >= 1
    assert sach("xoatay", "khachxin", "rutgon") and so_vet.kiem_chuoi() is None
    # còn kết nối khác đang đọc dở thì chưa dồn được: Sổ vết nhớ là còn nợ, lần ghi sau dồn lại
    them = so_vet.ghi(dong_moi(noi_dung_da_che="Chữ ngắn thứ hai: toimai"), T0 + NAM + 6)
    kia = mo_so()
    so_vet._kho.nd.execute("PRAGMA busy_timeout=50")  # lệnh dồn chờ hết giờ chờ của kho rồi mới chịu; bài không chờ lâu
    kia._kho.nd.execute("BEGIN")
    kia._kho.nd.execute("SELECT count(*) FROM vet").fetchone()
    try:
        assert so_vet.xoa_chu(anh, them.ma, T0 + NAM + 7, "chu_xoa").da_xoa is True
        assert so_vet.cho_don_wal is True, "chưa dồn được thì nói ra, không lặng lẽ coi như xong"
    finally:
        kia._kho.nd.execute("ROLLBACK")
    so_vet.ghi(dong_moi(), T0 + NAM + 8)
    assert sach() and b"toimai" not in byte_cua_kho(noi.goc)


# ---------- kiểm an toàn lượt hai, M5: mã khách bịa kèm mã việc (phiên nối 1.9f) ----------


@bai("T1.32", **NHAN_245)
def test_M5_ma_khach_bia_kem_ma_viec_khong_bo_duoc_chu_dong_doi_quyen_va_dong_the_tien(so_vet, anh):
    """Đường M5 của lượt kiểm hai: `xoa_chu(anh, <dòng doi_quyen>, luc, "khach_xin_xoa", khach=<mã khách không có
    thật>, viec=(<mã việc của chính dòng đó>,))` từng bỏ được chữ dòng giữ 5 năm. Câu 245: chỉ dòng của đúng khách đó."""
    import inspect

    _, _, d = _so_co_khach(so_vet)
    truoc, bia = so_vet.dong, ma("khach", 999)
    for dong in (d["quyen"], d["the_cua_viec"]):
        with pytest.raises((TuChoi, TypeError)):
            so_vet.xoa_chu(anh, dong.ma, T0 + 10, "khach_xin_xoa", khach=bia, viec=(dong.viec,))
        for khach in (bia, KHACH):  # không kèm danh sách việc: dòng không mang ô `nguoi` là khách đó thì từ chối
            with pytest.raises(TuChoi):
                so_vet.xoa_chu(anh, dong.ma, T0 + 10, "khach_xin_xoa", khach=khach)
    assert so_vet.dong == truoc, "không dòng nào mất chữ, không dòng vết nào thêm"
    assert "viec" not in inspect.signature(type(so_vet).xoa_chu).parameters, "lối danh sách mã việc đã bỏ hẳn"


# ---------- câu 255 (bản sửa thiết kế số 6, phiên nối 1.8g): dòng vết loại xoa giữ 5 năm ----------

DUONG_SINH_DONG_XOA = ("xoa_chu", "rut_gon", "don_thung_rac")


def _sinh_dong_xoa(so_vet, anh, duong: str, luc: int) -> Vet:
    """Để lại trong sổ đúng một dòng vết loại xoa ghi lúc `luc`, theo một trong ba đường sinh ra nó. Dòng của lần dọn
    thùng rác do `loi\\kho\\rac.py` ghi qua `ghi` (người là zero, loại xoa): bài ghi một dòng đúng khuôn đó."""
    if duong == "xoa_chu":
        cu = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Nhi mở trang Việc"), luc - 1)
        so_vet.xoa_chu(anh, cu.ma, luc, "chu_xoa")
    elif duong == "rut_gon":
        so_vet.ghi(dong_moi("xem", noi_dung_da_che="Nhi mở trang Thẻ"), luc - NAM)
        assert so_vet.rut_gon(anh, luc).da_rut == 1
    else:
        so_vet.ghi(dong_moi("xoa", nguoi=Ai(loai="zero"), noi_dung_da_che=(
            "dọn thùng rác: xoá hẳn tep nhap/cu.md của bộ não một, món rác ba; 1 tệp, 12 byte")), luc)
    (xoa,) = _dong_xoa(so_vet)
    assert xoa.luc_tao == luc and xoa.da_xoa is False and xoa.noi_dung_da_che
    return xoa


def _theo_ma(so_vet, ma_vet: str) -> Vet:
    (vet,) = [v for v in so_vet.dong if v.ma == ma_vet]
    return vet


@pytest.mark.parametrize("duong", DUONG_SINH_DONG_XOA)
@bai("T1.32", **NHAN_255)
def test_c255_dong_xoa_qua_12_thang_khong_bi_rut_gon_du_5_nam_moi_bo_chu(so_vet, anh, duong):
    """Câu 255: dòng ghi việc xoá chữ hay rút gọn sổ vết (ai xoá, lúc nào, bao nhiêu dòng) giữ 5 năm; dòng của lần dọn
    thùng rác cùng loại nên cũng vậy."""
    luc = T0 + 3 * NGAY
    xoa = _sinh_dong_xoa(so_vet, anh, duong, luc)
    truoc = so_vet.dong
    for sau in (NAM, NAM + 1, 2 * NAM, 5 * 365 * NGAY, NAM_5 - 1):
        for thu in (True, False):
            kq = so_vet.rut_gon(anh, luc + sau, chay_thu=thu)
            assert (kq.da_rut, kq.con_lai) == (0, 0), "quá 12 tháng mà chưa đủ 5 năm thì dòng xoa không bị rút gọn"
    assert so_vet.dong == truoc, "không dòng nào mất chữ, không dòng xoa mới nào sinh ra"
    assert so_vet.rut_gon(anh, luc + NAM_5, chay_thu=True).da_rut == 1 and so_vet.dong == truoc
    assert so_vet.rut_gon(anh, luc + NAM_5).da_rut == 1, "đủ 5 năm thì bỏ chữ như mọi dòng giữ 5 năm"
    sau = _theo_ma(so_vet, xoa.ma)
    assert _chi_mat_chu(xoa, sau) and (sau.nguoi, sau.loai, sau.luc_tao) == (xoa.nguoi, "xoa", luc)
    moi = so_vet.dong[-1]  # dòng vết của chính lần rút này: một dòng xoa mới, lại giữ 5 năm từ lúc nó ghi
    assert len(so_vet.dong) == len(truoc) + 1 and (moi.loai, moi.luc_tao, moi.da_xoa) == ("xoa", luc + NAM_5, False)
    assert moi.nguoi == Ai(loai="nguoi", ma=anh.nguoi) and "1 dòng" in moi.noi_dung_da_che
    assert so_vet.rut_gon(anh, luc + NAM_5 + NAM).da_rut == 0 and so_vet.kiem_chuoi() is None


@pytest.mark.parametrize("duong", DUONG_SINH_DONG_XOA)
@bai("T1.32", **NHAN_255)
def test_c255_ly_do_chu_xoa_khong_xoa_duoc_chu_cua_dong_xoa_truoc_han_5_nam(so_vet, anh, duong):
    luc = T0 + 3 * NGAY
    xoa = _sinh_dong_xoa(so_vet, anh, duong, luc)
    thuong = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Cường mở trang Việc"), luc)
    truoc = so_vet.dong
    for sau in (1, NAM, NAM + 1, NAM_5 - 1):
        with pytest.raises(TuChoi):
            so_vet.xoa_chu(anh, xoa.ma, luc + sau, "chu_xoa")
        with pytest.raises(TuChoi):  # kèm một dòng thường: cả lời gọi bị từ chối, dòng thường cũng không đổi
            so_vet.xoa_chu(anh, (thuong.ma, xoa.ma), luc + sau, "chu_xoa")
        with pytest.raises(TuChoi):  # lối khách xin xoá không thành đường vòng: dòng xoa không phải của khách nào
            so_vet.xoa_chu(anh, xoa.ma, luc + sau, "khach_xin_xoa", khach=KHACH)
    assert so_vet.dong == truoc and len(_dong_xoa(so_vet)) == 1, "lời gọi bị từ chối không đổi, không ghi dòng nào"
    sau = so_vet.xoa_chu(anh, xoa.ma, luc + NAM_5, "chu_xoa")  # hết 5 năm thì Chủ xoá được
    assert _chi_mat_chu(xoa, sau) and len(_dong_xoa(so_vet)) == 2 and so_vet.kiem_chuoi() is None


@bai("T1.32", **NHAN_255)
def test_c255_dong_xoa_cua_lan_rut_gon_khong_bi_rut_o_lan_ke_roi_sinh_dong_xoa_moi(so_vet, anh):
    """Hệ quả cũ: dòng xoa của một lần rút gọn là dòng thường, 12 tháng sau lại bị rút và sinh ra một dòng xoa mới,
    cứ thế mỗi năm một dòng. Nay nó giữ 5 năm, các lần rút kế không rút nó và không sinh dòng nào."""
    thuong = so_vet.ghi(dong_moi("xem", noi_dung_da_che="Anh mở trang Việc"), T0)
    assert so_vet.rut_gon(anh, T0 + NAM).da_rut == 1
    _, xoa = truoc = so_vet.dong
    assert (xoa.loai, xoa.luc_tao) == ("xoa", T0 + NAM) and _chi_mat_chu(thuong, truoc[0])
    for nam in range(2, 6):  # các lần rút hằng năm kế tiếp
        assert so_vet.rut_gon(anh, T0 + nam * NAM).da_rut == 0
        assert so_vet.dong == truoc, "dòng xoa cũ còn nguyên chữ, không có dòng xoa mới"
    assert so_vet.rut_gon(anh, T0 + NAM + NAM_5 - 1).da_rut == 0 and so_vet.dong == truoc
    assert so_vet.rut_gon(anh, T0 + NAM + NAM_5).da_rut == 1
    assert len(so_vet.dong) == 3 and _chi_mat_chu(xoa, so_vet.dong[1]) and so_vet.dong[2].loai == "xoa"
    assert so_vet.rut_gon(anh, T0 + NAM + NAM_5).da_rut == 0 and so_vet.kiem_chuoi() is None
