"""Lát 1.11, phiên 1.11a: các hàm công khai THÊM vào `loi\\nguoi\\so.py` (điều phối mở 21/12, mục 7 phiếu 1.11).

Sổ người: `kiem_so_vet` (để lối khởi động thôi đọc ô trong), `loai_cua_vao` (để đường thu hồi khoá AI chỉ nhận cửa loại
khoá AI). Lối đăng nhập: `tim_theo_ten`, `doc_phien`, `huy_cap_lai`. Mọi dữ liệu ở `tmp_path`, tên và mã đều bịa."""

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi

from .conftest import T0, gan_de_ngan_da_xong, gieo, ma, so_dong_vet, tai_may

# NHÃN TẠM của phiên 1.11a: xem lời chú ở `kiem_thu\p01\dang_nhap\test_dang_nhap.py`. Phiên 1.11c đổi dòng dưới.
NHAN = dict(lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])


@bai("T1.25", **NHAN)
def test_kiem_so_vet_va_loai_cua_vao_chi_doc(that):
    s, so = that, that.so
    an = gieo(s, "an", "thanh_vien", cua="telegram")
    cua = {loai: m for m, loai in so._kho.nd.execute("SELECT ma, loai FROM cua_vao WHERE nguoi = ?", (an,))}
    khoa_ai = so._them_cua(an, "khoa_ai", "khoa-bia-cua-bai", T0)
    truoc = so_dong_vet(so)
    kq = so.kiem_so_vet()
    assert kq.lanh is True and kq == so._so_vet.kiem_so()
    assert so.loai_cua_vao(cua["telegram"]) == "telegram" and so.loai_cua_vao(khoa_ai) == "khoa_ai"
    for la in (ma("cua_vao", 999_999), "khong-dung-khuon", "", None, 7, s.anh, ma("nguoi", 1)):
        assert so.loai_cua_vao(la) is None
    assert so_dong_vet(so) == truoc, "hai hàm chỉ đọc"
    so.thu_hoi_cua_vao(s.anh, khoa_ai, T0 + 1)
    assert so.loai_cua_vao(khoa_ai) is None, "cửa đã thu hồi thì như không có"
    # sổ vết bị sửa một dòng thì hàm công khai nói không lành
    so._kho.nd.execute("UPDATE vet SET noi_dung_da_che = 'đã bị sửa sau khi ghi' WHERE rowid = 1")
    assert so.kiem_so_vet().lanh is False


@bai("T1.25", **NHAN)
def test_tim_theo_ten_khong_phan_hoa_thuong_bo_khoang_trang_trung_ten_thi_khong_doan(that, xong):
    dn = that.dang_nhap
    for ten in ("Chủ thử", "  chủ THỬ  ", "CHỦ\tthử", "chủ   thử"):
        assert dn.tim_theo_ten(ten) == that.chu, ten
    assert dn.tim_theo_ten("Chủ thử khác") is None and dn.tim_theo_ten("Chủ") is None
    an = gieo(that, "an", "thanh_vien")
    assert dn.tim_theo_ten("Người thử an") is None, "kho thật, ngăn chưa xong: người khác Chủ như không có"
    for sai in (None, 7, "", "   ", "x" * 3000, that.anh):
        with pytest.raises(TuChoi):
            dn.tim_theo_ten(sai)
    s, dn = xong, xong.dang_nhap
    an, binh = gieo(s, "an", "thanh_vien"), gieo(s, "binh", "thanh_vien")
    assert dn.tim_theo_ten("người THỬ an") == an and dn.tim_theo_ten("Người thử binh") == binh
    s.so.khoa_nguoi(s.anh, binh, T0 + 1)
    assert dn.tim_theo_ten("Người thử binh") is None, "người đã bị khoá như không có"
    s.so._them_nguoi("NGƯỜI thử  AN", T0)  # hai người cùng một tên đăng nhập sau khi chuẩn hoá
    assert dn.tim_theo_ten("Người thử an") is None, "trùng tên thì không đoán là ai"


@bai("T1.25", **NHAN)
def test_doc_phien_va_huy_cap_lai(that, tao_so):
    s, dn = tao_so(), None
    gan_de_ngan_da_xong(s.so)
    dn = s.dang_nhap
    an = gieo(s, "an", "thanh_vien")
    ph = dn.mo_phien(an, tai_may("phien-bia-cua-an"), "máy của an", T0 + 5)
    assert dn.doc_phien(ph) == (an, T0 + 5, T0 + 5, "máy của an")
    assert dn.cham_phien(ph, T0 + 9) is True and dn.doc_phien(ph) == (an, T0 + 5, T0 + 9, "máy của an")
    assert dn.doc_phien(ma("phien", 999_999)) is None and dn.doc_phien("") is None
    with pytest.raises(TuChoi):
        dn.doc_phien(None)
    assert that.dang_nhap.doc_phien(ph) is None, "lối của gốc khác không thấy phiên này"
    # huỷ đường dẫn cấp lại: mã đang chờ chết ngay, mã của người khác không đổi
    binh = gieo(s, "binh", "thanh_vien")
    dn.cat_cap_lai(an, "ma-cap-lai-bia-cua-an-0001", T0 + 10)
    dn.cat_cap_lai(binh, "ma-cap-lai-bia-cua-binh-001", T0 + 10)
    assert dn.huy_cap_lai(an, T0 + 11) is None
    assert dn.dung_cap_lai("ma-cap-lai-bia-cua-an-0001", T0 + 12) is None
    assert dn.dung_cap_lai("ma-cap-lai-bia-cua-binh-001", T0 + 12) == binh
    for sai in (None, 7, s.anh):
        with pytest.raises(TuChoi):
            dn.huy_cap_lai(sai, T0 + 13)
    dn.thu_hoi_phien(an, T0 + 14, ph)
    assert dn.doc_phien(ph) is None, "phiên đã thu hồi thì như không có"
