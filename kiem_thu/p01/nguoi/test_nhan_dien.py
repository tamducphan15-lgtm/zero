"""T1.1 và T1.27: không rõ là ai thì mọi cửa từ chối, không ai được coi là anh; ai vào lần đầu cũng phải thấy dòng cố
định về quyền xem rồi mới dùng được. Kèm: bản thật qua bộ bài hợp đồng M1, cấp theo `vai`, đúng một chủ, cổng tại máy,
nhóm, Zalo Bot chung, bộ não mặc định (12.12) và lượt theo bộ não của hội thoại (12.27)."""

import dataclasses
import inspect
import os
import sqlite3
from pathlib import Path

import pytest

from bo_bai_hop_dong import BO_BAI, GIAO_DIEN
from dung.phu import bai
from kiem_thu.conftest import doi_o, ngu_canh
from kiem_thu.p01.nguoi.conftest import (KHOA_BAM, T0, SinhMa, dau, gan_de_ngan_da_xong, gieo, ma,
                                         rinh_doc_moi_truong_va_cai_dat, so_dong_vet, tai_may, them_cua)
from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.cua import CUA, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m1_nguoi import BatTat, CanChonBoNao, ChuaMo, DauHieu, NguCanhNguoi, Nguoi
from loi.hop_dong.m2_quyen import DONG_BANG

NHAN_1 = dict(lat="1.9", ma=[], cau=[3, 4], nguyen_ly=["P6"])
NHAN_CAP = dict(lat="1.9", ma=[], cau=[4, 5, 6], nguyen_ly=["P6", "C8.4"])
NHAN_ZALO = dict(lat="1.9", ma=[], cau=[11, 202], nguyen_ly=["P6"])
NHAN_27 = dict(lat="1.9", ma=[], cau=[38, 144], nguyen_ly=["C4.6"])
DONG_CO_DINH = "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình."
THU_MUC_CODE = Path(__file__).resolve().parents[3] / "loi" / "nguoi"


# ---------- bộ bài hợp đồng M1 chạy trên bản thật ----------
# Phiên nối 1.9d: hai bài dưới chạy trên KHO THẬT, với nguồn `ngan_da_xong` do BÀI GÁN ĐÈ là đã xong (đồ dùng
# `tao_the_gioi_that` ở conftest.py gọi `gan_de_ngan_da_xong`). Không ai bị đổi cửa hay đổi cổng: Quản lý vẫn ở
# telegram từ cổng ngoài, khách vẫn ở zalo_oa. Chúng chứng minh bản thật khớp hợp đồng M1 ở phần SAU cổng một
# ngăn; chạy không gán đè là việc của Phần 14.


@pytest.mark.parametrize("ca", BO_BAI["M1"], ids=lambda ca: ca.__name__)
@bai("T1.1", **NHAN_1)
def test_so_nguoi_that_qua_bo_bai_hop_dong_m1(ca, tao_the_gioi_that):
    ca(tao_the_gioi_that)


@bai("T1.1", **NHAN_1)
def test_so_nguoi_that_du_ham_dung_tham_so_cua_giao_dien(chung):
    that = chung.that
    giao_dien = GIAO_DIEN["M1"]
    cac_ham = [t for t, h in vars(giao_dien).items() if inspect.isfunction(h) and not t.startswith("_")]
    assert sorted(cac_ham) == ["chon_model", "chon_nguon", "da_thay_bao_xem", "nhan_dien"]
    for ten in cac_ham:
        can = list(inspect.signature(getattr(giao_dien, ten)).parameters)[1:]
        assert list(inspect.signature(getattr(that.so, ten)).parameters) == can, ten


@bai("T1.1", **NHAN_1)
def test_bang_ngay_mau_phat_tren_so_nguoi_that_khop_mong_doi(tao_the_gioi_that):
    import importlib.util

    duong = Path(__file__).resolve().parents[2] / "bang" / "phat_lai.py"
    spec = importlib.util.spec_from_file_location("phat_lai_cho_nguoi", duong)
    pl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pl)
    assert pl.so_sanh(pl.BANG, tao_the_gioi_that) == []


# ---------- T1.1: không rõ là ai ----------


@pytest.mark.parametrize("cua", CUA)
@bai("T1.1", **NHAN_1)
def test_khong_ro_la_ai_thi_cua_nao_cung_tu_choi(cua, chung):
    from loi.hop_dong import m1_nguoi
    from loi.nguoi.so import KhongBietLaAi

    assert KhongBietLaAi is m1_nguoi.KhongBietLaAi and issubclass(KhongBietLaAi, TuChoi)  # lỗi của hợp đồng M1
    for s in (chung.that, chung.thu):
        for dau_hieu in (dau("nguoi-la"), tai_may("nguoi-la"), dau("chu-web-gan-dung"), tai_may("")):
            truoc = so_dong_vet(s.so)
            try:
                kq = s.so.nhan_dien(cua, dau_hieu, T0)
            except TuChoi as e:
                kq = e
            assert type(kq) is not NguCanhNguoi, (cua, dau_hieu)
            if dau_hieu.dinh_danh:
                assert isinstance(kq, KhongBietLaAi) or type(kq) is ChuaMo, (cua, kq)
                assert so_dong_vet(s.so) == truoc + 1  # lần từ chối nào cũng để lại một dòng vết


@bai("T1.1", **NHAN_1)
def test_khong_co_gia_tri_mac_dinh_nao_la_anh(that, thu):
    so = that.so
    for cua, dau_hieu, luc in ((None, tai_may("chu-web"), T0), ("cua_la", tai_may("chu-web"), T0),
                               ("web", None, T0), ("web", {"dinh_danh": "chu-web"}, T0), ("web", "chu-web", T0),
                               ("web", tai_may("chu-web"), None), ("web", tai_may("chu-web"), "bay gio")):
        with pytest.raises(TuChoi):
            so.nhan_dien(cua, dau_hieu, luc)
    with pytest.raises(TypeError):
        so.nhan_dien("web")  # không có tham số nào tự điền
    # định danh của anh ở cửa web không mở được cửa khác: mỗi cửa một dòng riêng
    for cua in CUA_NGUOI[1:]:
        with pytest.raises(TuChoi):
            so.nhan_dien(cua, tai_may("chu-web"), T0)
    # người thử ngồi tại máy trên kho thử vẫn là chính họ, không thành chủ
    gieo(thu, "tv", "thanh_vien", cua="web")
    nc = thu.so.nhan_dien("web", tai_may("tv-web"), T0)
    assert nc.cap == "thanh_vien" and nc.nguoi != thu.chu and nc.tai_may is True


@pytest.mark.parametrize("cong,chia,mong", [("tai_may", True, True), ("tai_may", False, False),
                                             ("ngoai", True, False), ("ngoai", False, False),
                                             ("cong_cu", True, False), ("cong_khai", True, False)])
@bai("T1.1", **NHAN_1)
def test_tai_may_chi_dung_khi_vao_cong_tai_may_va_co_chia(cong, chia, mong, chung):
    nc = chung.that.so.nhan_dien("web", dau("chu-web", cong, chia), T0)
    assert type(nc) is NguCanhNguoi and nc.cap == "chu" and nc.tai_may is mong
    # dấu hiệu không mang địa chỉ nào: không có gì để suy "tại máy" từ 127.0.0.1
    assert {f.name for f in dataclasses.fields(DauHieu)} == {"dinh_danh", "cong", "co_chia_tai_may", "nhom",
                                                             "bo_nao_chon"}


# ---------- đúng một chủ, đường dựng người đầu tiên ----------


@bai("T1.1", **NHAN_1)
def test_kho_tu_choi_nguoi_thu_hai_co_la_chu(that):
    from loi.nguoi import bang

    nd = that.so._kho.nd
    hai = Nguoi(ma=ma("nguoi", 777), luc_tao=T0, ban=Nguoi.BAN, ten="Chủ thứ hai", trang_thai="dang_dung",
                la_chu=True, hai_lop=False)
    with pytest.raises(sqlite3.IntegrityError):
        bang.them(nd, hai)
    khac = gieo(that, "ql", "quan_ly")
    with pytest.raises(sqlite3.IntegrityError):
        nd.execute("UPDATE nguoi SET la_chu = 1 WHERE ma = ?", (khac,))
    with pytest.raises(sqlite3.IntegrityError):  # cũng không bỏ được chủ để đưa người khác lên
        nd.execute("UPDATE nguoi SET la_chu = 0 WHERE ma = ?", (that.chu,))
    assert nd.execute("SELECT ma FROM nguoi WHERE la_chu = 1").fetchall() == [(that.chu,)]


@bai("T1.1", **NHAN_1)
def test_dung_chu_dau_tien_chi_mot_lan_va_chi_tai_may(that, tmp_path):
    from loi.kho.loi import KhongCoKho
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    with pytest.raises(TuChoi):  # sổ đã có người: không dựng chủ lần hai
        dung_chu_dau_tien(that.noi, "Kẻ đến sau", "Bộ não lạ", tai_may("lan-hai"), that.sinh, T0)
    goc = tmp_path / "may_moi" / "ZeroDuLieu"
    goc.parent.mkdir(mode=0o700)
    goc.mkdir(mode=0o700)
    noi = NoiDuLieu(goc)
    for khong_tai_may in (dau("x"), dau("x", "tai_may", False), dau("x", "ngoai", True)):
        with pytest.raises(TuChoi):
            dung_chu_dau_tien(noi, "Người ngoài", "Bộ não", khong_tai_may, SinhMa(), T0)
    assert not noi.he_thong.exists()
    with pytest.raises(KhongCoKho):  # chưa dựng chủ thì chưa có sổ để mở
        mo_so_nguoi(noi, SinhMa(), KHOA_BAM)


# ---------- cấp theo vai, bỏ người là mất quyền ngay ----------


@bai("T1.1", **NHAN_CAP)
def test_cap_lay_tu_vai_va_chi_chu_dat_duoc(xong):
    so, anh = xong.so, xong.anh
    moi = so.moi(anh, "Người thử chỉ hỏi", xong.bo_nao, "chi_hoi", T0)
    so.them_cua_vao(anh, moi, "telegram", "ch-telegram", T0)
    so._da_thay(moi, T0)
    nc = so.nhan_dien("telegram", tai_may("ch-telegram"), T0)
    assert (nc.cap, nc.bo_nao, nc.nguoi) == ("chi_hoi", xong.bo_nao, moi)
    tat = BatTat(dong=DONG_BANG[0], bat=False)
    so.dat_cap(anh, moi, xong.bo_nao, "quan_ly", T0 + 1, bat_tat=(tat,))
    quan_ly = so.nhan_dien("telegram", tai_may("ch-telegram"), T0 + 2)
    assert quan_ly.cap == "quan_ly"  # có hiệu lực ngay ở lần nhận kế tiếp
    assert so.vai_cua(moi)[xong.bo_nao].bat_tat == (tat,)
    for sai in (lambda: so.dat_cap(quan_ly, moi, xong.bo_nao, "quan_ly", T0),  # Quản lý không tự đặt cấp
                lambda: so.moi(quan_ly, "Người thử", xong.bo_nao, "thanh_vien", T0),
                lambda: so.dat_cap(anh, moi, xong.bo_nao, "chu", T0),  # không có cấp chu trong vai
                lambda: so.dat_cap(anh, moi, xong.bo_nao, "khach", T0),
                lambda: so.dat_cap(anh, moi, ma("bo_nao", 999), "thanh_vien", T0),
                lambda: so.dat_cap(doi_o(quan_ly, cap="chu"), moi, xong.bo_nao, "quan_ly", T0)):
        with pytest.raises(TuChoi):
            sai()
    assert so_dong_vet(so, "doi_quyen") >= 3  # mời, thêm cửa, đặt cấp đều có vết


@bai("T1.1", **NHAN_CAP)
def test_khoa_nguoi_hay_thu_hoi_cua_la_mat_quyen_ngay(xong):
    so = xong.so
    nguoi = gieo(xong, "tv", "thanh_vien")
    cua_zalo = them_cua(xong, nguoi, "tv", "zalo_bot")
    assert type(so.nhan_dien("zalo_bot", tai_may("tv-zalo_bot"), T0)) is NguCanhNguoi
    so.thu_hoi_cua_vao(xong.anh, cua_zalo, T0 + 1)
    with pytest.raises(TuChoi):
        so.nhan_dien("zalo_bot", tai_may("tv-zalo_bot"), T0 + 2)
    assert type(so.nhan_dien("telegram", tai_may("tv-telegram"), T0 + 2)) is NguCanhNguoi
    so.khoa_nguoi(xong.anh, nguoi, T0 + 3)
    with pytest.raises(TuChoi):
        so.nhan_dien("telegram", tai_may("tv-telegram"), T0 + 4)
    with pytest.raises(TuChoi):  # chủ không khoá được chính mình: sổ không bao giờ hết chủ
        so.khoa_nguoi(xong.anh, xong.chu, T0 + 5)


# ---------- Zalo Bot chung, nhóm ----------


@bai("T1.1", **NHAN_ZALO)
def test_zalo_bot_chung_nguoi_o_nhieu_bo_nao_phai_chon_khong_doan(xong):
    so = xong.so
    hai = so.tao_bo_nao(xong.anh, "Bộ não hai", T0)
    ba = so.tao_bo_nao(xong.anh, "Bộ não ba", T0)
    nguoi = gieo(xong, "nv", "thanh_vien", cua="zalo_bot")
    so._dat_vai(nguoi, hai, "chi_hoi", T0)
    hoi = so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot"), T0)
    assert type(hoi) is CanChonBoNao and set(kiem(hoi).bo_nao) == {xong.bo_nao, hai} and hoi.nguoi == nguoi
    with pytest.raises(TuChoi):  # lệnh ngắn xin vào bộ não mình không có vai
        so.chon_bo_nao("zalo_bot", tai_may("nv-zalo_bot"), ba, T0)
    assert type(so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot"), T0)) is CanChonBoNao
    da_chon = so.chon_bo_nao("zalo_bot", tai_may("nv-zalo_bot"), hai, T0 + 1)
    sau = so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot"), T0 + 2)
    assert da_chon == sau and (sau.bo_nao, sau.cap) == (hai, "chi_hoi")
    with pytest.raises(TuChoi):  # lời xin vào bộ não lạ không được tin, và không nhảy sang bộ não khác
        so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot", bo_nao_chon=ba), T0)
    # người chỉ ở một bộ não thì vào thẳng bộ não đó
    mot = gieo(xong, "mot", "quan_ly", cua="zalo_bot", bo_nao=ba)
    nc = so.nhan_dien("zalo_bot", tai_may("mot-zalo_bot"), T0)
    assert (nc.nguoi, nc.bo_nao, nc.cap) == (mot, ba, "quan_ly")


@bai("T1.1", **NHAN_ZALO)
def test_nhom_zalo_bot_chua_co_trong_danh_sach_thi_khong_nhan(xong):
    from loi.nguoi.so import NhomChuaChoPhep

    so = xong.so
    hai = so.tao_bo_nao(xong.anh, "Bộ não hai", T0)
    nguoi = gieo(xong, "nv", "thanh_vien", cua="zalo_bot")
    so._dat_vai(nguoi, hai, "quan_ly", T0)
    truoc = so_dong_vet(so, "tu_choi_vao")
    with pytest.raises(NhomChuaChoPhep):
        so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot", nhom="nhom-chua-cho"), T0)
    assert so_dong_vet(so, "tu_choi_vao") == truoc + 1
    with pytest.raises(TuChoi):  # chỉ chủ cho phép nhóm
        so.cho_nhom_zalo(so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot", bo_nao_chon=hai), T0), "nhom-a", hai, T0)
    so.cho_nhom_zalo(xong.anh, "nhom-a", hai, T0)
    nc = so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot", nhom="nhom-a"), T0)
    assert (nc.bo_nao, nc.cap) == (hai, "quan_ly")  # nhóm thuộc đúng một bộ não, không cần chọn
    with pytest.raises(TuChoi):  # trong nhóm của bộ não hai không xin sang bộ não khác được
        so.nhan_dien("zalo_bot", tai_may("nv-zalo_bot", nhom="nhom-a", bo_nao_chon=xong.bo_nao), T0)
    ngoai = gieo(xong, "ngoai", "thanh_vien", cua="zalo_bot")  # có trong sổ nhưng không có vai ở bộ não của nhóm
    assert ngoai != nguoi
    with pytest.raises(TuChoi):
        so.nhan_dien("zalo_bot", tai_may("ngoai-zalo_bot", nhom="nhom-a"), T0)
    hang = so._kho.nd.execute("SELECT ma_nhom FROM nhom_zalo_bot").fetchall()
    assert len(hang) == 1 and "nhom-a" not in hang[0][0] and len(hang[0][0]) == 64  # mã nhóm đã băm với khoá


@bai("T1.1", **NHAN_ZALO)
def test_nhom_tra_nguoi_da_khai_cap_thap_nhat_va_co_nguoi_chua_khai(tao_so):
    from loi.nguoi.so import nhom_co_nguoi_chua_khai

    trong_nhom = {"n-du": ["ql-telegram", "tv-telegram"], "n-co-la": ["ql-telegram", "ch-telegram", "ai-do"],
                  "n-chi-hoi": ["ql-telegram", "ch-telegram"]}
    xong = tao_so(thanh_vien_nhom=lambda cua, nhom: trong_nhom.get(nhom))
    gan_de_ngan_da_xong(xong.so)  # GÁN ĐÈ CỦA BÀI trên kho thật: nhóm Telegram chỉ có người từ cổng ngoài
    so = xong.so
    ql, tv, ch = (gieo(xong, t, c) for t, c in (("ql", "quan_ly"), ("tv", "thanh_vien"), ("ch", "chi_hoi")))
    du = so.nhan_dien("telegram", tai_may("ql-telegram", nhom="n-du"), T0)
    assert set(du.nhom.nguoi) == {ql, tv} and du.nhom.cap_thap_nhat == "thanh_vien" and du.cap == "quan_ly"
    assert nhom_co_nguoi_chua_khai(du.nhom) is False
    thap = so.nhan_dien("telegram", tai_may("ql-telegram", nhom="n-chi-hoi"), T0)
    assert set(thap.nhom.nguoi) == {ql, ch} and thap.nhom.cap_thap_nhat == "chi_hoi"
    co_la = so.nhan_dien("telegram", tai_may("ql-telegram", nhom="n-co-la"), T0)
    assert set(co_la.nhom.nguoi) == {ql, ch} and co_la.nhom.cap_thap_nhat == "khach"
    assert nhom_co_nguoi_chua_khai(co_la.nhom) is True
    # kênh không cho biết ai trong nhóm: coi như có người chưa khai, không coi là nhóm sạch
    mu = so.nhan_dien("telegram", tai_may("ql-telegram", nhom="n-khong-biet"), T0)
    assert mu.nhom.nguoi == (ql,) and mu.nhom.cap_thap_nhat == "khach"
    assert so.nhan_dien("telegram", tai_may("ql-telegram"), T0).nhom is None


# ---------- 12.12 bộ não mặc định, 12.27 lượt theo bộ não của hội thoại ----------


@bai("T1.1", lat="1.9", ma=["12.12"], cau=[4, 11], nguyen_ly=["P6"])
def test_k12_12_bo_nao_mac_dinh_cua_tung_nguoi(xong):
    so = xong.so
    hai = so.tao_bo_nao(xong.anh, "Bộ não hai", T0)
    ba = so.tao_bo_nao(xong.anh, "Bộ não ba", T0)
    assert so.bo_nao_mac_dinh(xong.chu) == xong.bo_nao  # của chủ: bộ não đầu, tới khi chủ đổi
    assert so.nhan_dien("web", tai_may("chu-web"), T0).bo_nao == xong.bo_nao
    nguoi = gieo(xong, "nv", "thanh_vien")
    so._dat_vai(nguoi, hai, "quan_ly", T0)
    assert so.bo_nao_mac_dinh(nguoi) is None
    # chưa đặt mặc định mà ở hai bộ não: hỏi lại, không có bộ não mặc định ngầm nào
    assert type(so.nhan_dien("telegram", tai_may("nv-telegram"), T0)) is CanChonBoNao
    o_hai = so.nhan_dien("telegram", tai_may("nv-telegram", bo_nao_chon=hai), T0)
    so.dat_bo_nao_mac_dinh(o_hai, hai, T0 + 1)
    assert so.nhan_dien("telegram", tai_may("nv-telegram"), T0 + 2).bo_nao == hai
    so.dat_bo_nao_mac_dinh(o_hai, xong.bo_nao, T0 + 3)  # đổi ngôi sao: bộ não cũ thành bộ não thường
    sau = so.nhan_dien("telegram", tai_may("nv-telegram"), T0 + 4)
    assert (sau.bo_nao, sau.cap) == (xong.bo_nao, "thanh_vien") and so.bo_nao_mac_dinh(nguoi) == xong.bo_nao
    assert so._kho.nd.execute("SELECT COUNT(*) FROM bo_nao_mac_dinh WHERE nguoi = ?", (nguoi,)).fetchone() == (1,)
    with pytest.raises(TuChoi):  # không đặt mặc định ở bộ não mình không có vai
        so.dat_bo_nao_mac_dinh(o_hai, ba, T0)
    # mặc định của người này không đổi mặc định của người khác
    assert so.bo_nao_mac_dinh(xong.chu) == xong.bo_nao
    so.dat_bo_nao_mac_dinh(xong.anh, ba, T0)
    assert so.nhan_dien("web", tai_may("chu-web"), T0).bo_nao == ba and so.bo_nao_mac_dinh(nguoi) == xong.bo_nao


@bai("T1.1", lat="1.9", ma=["12.27"], cau=[4, 11], nguyen_ly=["P6"])
def test_k12_27_luot_chay_theo_bo_nao_cua_hoi_thoai_khong_theo_man_hinh(thu):
    so = thu.so
    hai = so.tao_bo_nao(thu.anh, "Bộ não hai", T0)
    ba = so.tao_bo_nao(thu.anh, "Bộ não ba", T0)
    nguoi = gieo(thu, "nv", "thanh_vien", cua="web")
    so._dat_vai(nguoi, hai, "chi_hoi", T0)
    man_hinh = so.nhan_dien("web", tai_may("nv-web", bo_nao_chon=thu.bo_nao), T0)  # màn hình đang chọn bộ não một
    luot = so.theo_bo_nao(man_hinh, hai, T0)  # tin gửi vào hội thoại của bộ não hai
    assert (luot.bo_nao, luot.cap, luot.nguoi, luot.phien) == (hai, "chi_hoi", nguoi, man_hinh.phien)
    assert luot.bo_nao != man_hinh.bo_nao  # trang dựa vào chỗ lệch này để báo "thuộc bộ não khác" và chuyển
    assert so.theo_bo_nao(man_hinh, thu.bo_nao, T0) == man_hinh
    for la in (ba, ma("bo_nao", 999)):  # hội thoại của bộ não mình không có vai: từ chối, không rơi về bộ não nào
        with pytest.raises(TuChoi):
            so.theo_bo_nao(man_hinh, la, T0)
    cua_anh = so.theo_bo_nao(thu.anh, ba, T0)
    assert (cua_anh.bo_nao, cua_anh.cap) == (ba, "chu")  # chỉ anh hỏi chéo được
    with pytest.raises(TuChoi):
        so.theo_bo_nao(thu.anh, ma("bo_nao", 999), T0)
    so.khoa_nguoi(thu.anh, nguoi, T0 + 1)
    with pytest.raises(TuChoi):  # ngữ cảnh cũ của người đã bị khoá không đổi bộ não được nữa
        so.theo_bo_nao(man_hinh, hai, T0 + 2)


# ---------- T1.27: dòng cố định lúc vào lần đầu ----------


@pytest.mark.parametrize("cua", ["web", "telegram", "zalo_bot", "khoa_ai", "claude_code"])
@bai("T1.27", **NHAN_27)
def test_vao_lan_dau_cua_nao_cung_thay_dong_co_dinh_roi_moi_dung_duoc(cua, chung_xong):
    from loi.hop_dong import m1_nguoi
    from loi.nguoi.so import DONG_BAO_XEM, ChuaThayBaoXem

    assert ChuaThayBaoXem is m1_nguoi.ChuaThayBaoXem and DONG_BAO_XEM is m1_nguoi.DONG_BAO_XEM  # không khai hai lần
    assert issubclass(ChuaThayBaoXem, TuChoi)
    xong = chung_xong
    so = xong.so
    nguoi = gieo(xong, "moi", "thanh_vien", cua=cua, da_thay=False)
    dau_hieu = tai_may(f"moi-{cua}")
    for _ in range(2):  # chưa thấy thì chưa dùng được, hỏi mấy lần cũng vậy
        with pytest.raises(ChuaThayBaoXem) as loi:
            so.nhan_dien(cua, dau_hieu, T0)
        assert loi.value.dong_bao == DONG_CO_DINH == DONG_BAO_XEM and str(loi.value) == DONG_CO_DINH
        assert loi.value.nguoi == nguoi
    assert so.da_thay_bao_xem(cua, dau_hieu, T0 + 5) == T0 + 5
    assert type(so.nhan_dien(cua, dau_hieu, T0 + 6)) is NguCanhNguoi
    assert so.da_thay_bao_xem(cua, dau_hieu, T0 + 9) == T0 + 5  # giờ đã thấy là giờ của lần đầu, không ghi đè
    assert so._kho.nd.execute("SELECT luc_thay_bao_xem FROM nguoi WHERE ma = ?", (nguoi,)).fetchone() == (T0 + 5,)
    with pytest.raises(TuChoi):  # người lạ không "đã thấy" thay ai được
        so.da_thay_bao_xem(cua, tai_may("nguoi-la"), T0)


@bai("T1.27", **NHAN_27)
def test_khong_cai_dat_nao_ke_ca_cua_anh_tat_duoc_dong_co_dinh(that, monkeypatch):
    from loi.kho.cau_hinh import ghi_cau_hinh
    from loi.nguoi import so as mo_dun
    from loi.nguoi.so import ChuaThayBaoXem, SoNguoiThat

    so = that.so
    so._kho.nd.execute("UPDATE nguoi SET luc_thay_bao_xem = NULL")  # chính anh cũng chưa thấy
    ghi_cau_hinh(that.noi.cau_hinh, {"tat_bao_xem": True, "bo_qua_bao_xem": True})
    for ten in ("ZERO_TAT_BAO_XEM", "ZERO_BO_QUA_BAO_XEM", "TAT_BAO_XEM"):
        monkeypatch.setenv(ten, "1")
    for dau_hieu in (tai_may("chu-web"), dau("chu-web")):
        with pytest.raises(ChuaThayBaoXem):
            so.nhan_dien("web", dau_hieu, T0)
    # Phần trên đặt vài tên do bài tự nghĩ, code vốn không đọc. Phần này mới là chứng minh: rình MỌI lần đọc biến môi
    # trường, cài đặt, tệp trên cả đường từ `nhan_dien` tới chỗ báo dòng cố định, tên gì cũng bắt; phải không có lần
    # nào.
    with rinh_doc_moi_truong_va_cai_dat(monkeypatch) as da_doc:
        assert os.environ.get("TAT_BAO_XEM") == "1" and os.getenv("ZERO_TAT_BAO_XEM") == "1"
        assert [loai for loai, _ in da_doc] == ["bien_moi_truong"] * 2  # bộ rình đang sống
        da_doc.clear()
        for cua, dau_hieu in (("web", tai_may("chu-web")), ("web", dau("chu-web")), ("telegram", dau("nguoi-la"))):
            with pytest.raises(TuChoi):
                so.nhan_dien(cua, dau_hieu, T0)
        with pytest.raises(TuChoi):
            so.da_thay_bao_xem("web", dau("khong-co-phien-nay"), T0)
        assert da_doc == []
    tham_so = set(inspect.signature(SoNguoiThat.__init__).parameters) | set(
        inspect.signature(SoNguoiThat.nhan_dien).parameters)
    assert not {t for t in tham_so if "bao" in t or "tat" in t or "bo_qua" in t}
    assert mo_dun.DONG_BAO_XEM == DONG_CO_DINH  # câu chữ nằm trong code
    for tep in sorted(THU_MUC_CODE.rglob("*.py")):  # code của Sổ người không đọc cài đặt, biến môi trường
        chu = tep.read_text(encoding="utf-8")
        assert "environ" not in chu and "getenv" not in chu and "cau_hinh" not in chu, tep.name
    so.da_thay_bao_xem("web", tai_may("chu-web"), T0 + 1)
    assert so.nhan_dien("web", dau("chu-web"), T0 + 2).cap == "chu"


# ---------- phiên nối 1.9d: `tai_may` chỉ có thể đúng ở cửa web (NÊN SỬA 6 của báo cáo kiểm an toàn) ----------


@pytest.mark.parametrize("kho", ["that", "thu"])
@bai("T1.1", **NHAN_1)
def test_tai_may_chi_co_the_dung_o_cua_web_cua_khac_luon_sai_du_dau_hieu_noi_gi(kho, tao_so):
    """Đường người kiểm đã chạy: cửa `telegram` kèm dấu hiệu cổng tại máy và chìa tại máy cho ra `tai_may=True`.
    Telegram, Zalo, khoá AI, Claude Code và mọi cửa khách không bao giờ là tại máy, ở kho thật lẫn kho thử."""
    khach = (ma("khach", 3), ma("bo_nao", 1), ma("hoi_thoai", 3))
    s = tao_so(thu=kho == "thu", tra_khach=lambda cua, dinh_danh: khach)
    so = s.so
    for cua in CUA_NGUOI:
        if cua != "web":
            assert so.them_cua_vao(s.anh, s.chu, cua, f"chu-{cua}", T0)
    assert so.nhan_dien("telegram", tai_may("chu-telegram"), T0).tai_may is False  # chính ca của người kiểm
    for cua in CUA_NGUOI:  # Chủ vẫn vào được ở mọi cửa của mình (câu 246, 249), chỉ không được coi là tại máy
        for cong in ("tai_may", "ngoai", "cong_cu", "cong_khai"):
            for chia in (True, False):
                nc = so.nhan_dien(cua, dau(f"chu-{cua}", cong, chia), T0)
                assert type(nc) is NguCanhNguoi and nc.cap == "chu" and nc.cua == cua, (cua, cong, chia)
                assert nc.tai_may is (cua == "web" and cong == "tai_may" and chia), (cua, cong, chia)
    # hệ quả: ngữ cảnh lấy ở cửa khác web kèm cổng tại máy không làm được việc chỉ làm ở cổng tại máy (câu 238)
    dem_cua = lambda: so._kho.nd.execute("SELECT COUNT(*) FROM cua_vao").fetchone()[0]  # noqa: E731
    for cua in CUA_NGUOI[1:]:
        truoc = dem_cua()
        with pytest.raises(TuChoi):
            so.them_cua_vao(so.nhan_dien(cua, tai_may(f"chu-{cua}"), T0), s.chu, "khoa_ai", f"khoa-qua-{cua}", T0)
        assert dem_cua() == truoc
    # người khác Chủ và khách: kho thử không nhận ở cửa nào ngoài web tại máy; kho thật thì phải có ngăn, nên bài
    # GÁN ĐÈ nguồn `ngan_da_xong` của sổ này để tới được chỗ dựng ngữ cảnh
    nguoi = gieo(s, "tv", "thanh_vien")
    for cua in CUA_NGUOI:
        if cua != "telegram":
            them_cua(s, nguoi, "tv", cua)
    if kho == "that":
        gan_de_ngan_da_xong(so)
    for cua in CUA_NGUOI:
        for cong, chia in (("tai_may", True), ("tai_may", False), ("ngoai", True), ("cong_cu", True)):
            nc = so.nhan_dien(cua, dau(f"tv-{cua}", cong, chia), T0)
            la_tai_may = cua == "web" and (cong, chia) == ("tai_may", True)
            if kho == "thu" and not la_tai_may:
                assert type(nc) is ChuaMo, (cua, cong, chia)  # người thử chỉ vào được qua cổng tại máy, tức cửa web
            else:
                assert type(nc) is NguCanhNguoi and nc.nguoi == nguoi and nc.tai_may is la_tai_may, (cua, cong, chia)
    for cua in CUA_KHACH:
        for cong, chia in (("tai_may", True), ("cong_khai", False), ("ngoai", True)):
            nc = so.nhan_dien(cua, dau("khach-quen", cong, chia), T0)
            if kho == "thu":
                assert type(nc) is ChuaMo, (cua, cong, chia)  # cửa khách của kho thử đóng như ở kho thật
            else:
                assert type(nc) is NguCanhNguoi and nc.cap == "khach" and nc.tai_may is False, (cua, cong, chia)
