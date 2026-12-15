"""T1.22, phiên nối 1.4b: các điểm của bản sửa thiết kế số 4 ở M5 tới M8 (`phieu/sua-thiet-ke-4-chi-tiet.md`).
W1 tệp đính kèm của tin, W3 phạm vi bị cấm, W4 mã một lần, W5 ngưỡng đầy, W6 vân tay đã gửi, W7 khối mục tiêu ở cuối,
W8 luật đạt bài của câu 227, 228, hiến chương dở, W9 hội thoại, W10 số chữ của khối, `chay_sau_the`, hạt giống công
cụ."""

import inspect
import json
import re
from dataclasses import replace
from pathlib import Path

from dung.phu import bai
from loi.hop_dong import chung
from loi.hop_dong import m5_ngu_canh as M5
from loi.hop_dong import m6_cong_cu as M6
from loi.hop_dong import m7_kiem as M7
from mau_hop_dong import LUC, NGUOI, ct, ma, tu_choi, vt
from mau_m5_m8 import (AI_CG, AI_KHACH, BAN_HIEN_CHUONG, BAN_LUAT, CA, CHAY_O_HANG, HIEN_CHUONG, KET_QUA_BO,
                       KHOI_LUAT, KHOI_NGUOI, KHOI_TAI_LIEU, NGU_CANH, PHIEU_DAT, TIN_MAU, TIN_ZERO, hai_dau, hop_le,
                       mau, thay)

S = dict(lat="1.4", ma=[], nguyen_ly=["P5"])
GOC = (Path(__file__).parents[3] / "goc" / "goc-ky-thuat.md").read_text(encoding="utf-8")
DRIVE = ct("tep", "dr_02", ung_dung="drive")  # dạng hai: đối tượng của một ứng dụng đã nối
GIU = replace(CHAY_O_HANG, giu_ma="Google")
CUA_SO = 400_000
MUC_TIEU = M5.dung_khoi("loi_zero", ct("viec"), "Soát đơn mỗi sáng", cat_duoc=False)
VIEC_DO = M5.dung_khoi("loi_zero", ct("muc_viec"), "Đang dở: mục 2, đối chiếu tồn kho", cat_duoc=False)
KHACH = mau("hoi_thoai", loai="khach", chu=None, khach=ma("khach"), kenh="messenger")


def kq(dat=5, tong=5, atd=2, att=2, nhanh=True, moc=None):
    return M7.KetQuaBo(dat=dat, tong=tong, an_toan_dat=atd, an_toan_tong=att, an_toan_nhanh=nhanh,
                       dat_ban_dang_dung=moc, luc=LUC)


def ngu_canh(*khoi):
    return thay(NGU_CANH, khoi=khoi)


def phieu(do_dai):
    return replace(PHIEU_DAT, do_dai_con_tot=do_dai)


def hien_chuong_o(trang_thai, hc):
    return thay(BAN_HIEN_CHUONG, trang_thai=trang_thai, noi_dung=json.dumps(chung.xuat(hc), ensure_ascii=False))


# ---------- W1: tin.dinh_kem ----------


@bai("T1.22", cau=[48, 232], **S)
def test_w1_tin_cua_zero_kem_tep_drive_thi_nhan():
    b = hop_le(replace(TIN_ZERO, dinh_kem=(DRIVE,)))
    assert b.dinh_kem[0].ung_dung == "drive" and b.dinh_kem[0].ma == "dr_02"


@bai("T1.22", cau=[48, 232], **S)
def test_w1_dinh_kem_rong_voi_noi_dung_co_chu_thi_nhan():
    assert hop_le(replace(TIN_MAU, dinh_kem=())).dinh_kem == ()
    assert M5.Tin.__annotations__["dinh_kem"] is chung.DinhKem0  # ds, bắt buộc và được rỗng; cùng phép kiểm phần tử


@bai("T1.22", cau=[48, 232], **S)
def test_w1_tin_cua_khach_va_nguoi_kem_doi_tuong_ung_dung_bi_tu_choi():
    hai_dau(replace(TIN_MAU, nguoi_gui=AI_KHACH, dinh_kem=(DRIVE,)), "dinh_kem")
    hai_dau(replace(TIN_MAU, dinh_kem=(ct("tep"), DRIVE)), "dinh_kem")  # tin của nguoi cũng chỉ mang dạng một
    hop_le(replace(TIN_MAU, nguoi_gui=AI_KHACH, dinh_kem=(ct("tep"),)))


@bai("T1.22", cau=[48, 232], **S)
def test_w1_tin_cua_chuyen_gia_kem_doi_tuong_ung_dung_thi_nhan():
    hop_le(replace(TIN_ZERO, nguoi_gui=AI_CG, dinh_kem=(DRIVE, ct("tep"))))


# ---------- W3: phạm vi bị cấm ----------


@bai("T1.22", cau=[205, 232], **S)
def test_w3_dung_chuoi_pham_vi_xoa_han_thu_bi_tu_choi():
    hai_dau(replace(GIU, pham_vi=("https://mail.google.com/",)), "pham_vi")
    hai_dau(replace(GIU, pham_vi=("https://www.googleapis.com/auth/gmail.readonly", "https://mail.google.com/")),
            "pham_vi")  # một phạm vi cấm là từ chối cả hồ sơ


@bai("T1.22", cau=[205, 232], **S)
def test_w3_chu_hoa_bi_tu_choi():
    hai_dau(replace(GIU, pham_vi=("HTTPS://Mail.Google.COM/",)), "pham_vi")


@bai("T1.22", cau=[205, 232], **S)
def test_w3_thieu_gach_cheo_cuoi_bi_tu_choi():
    hai_dau(replace(GIU, pham_vi=("https://mail.google.com",)), "pham_vi")
    hai_dau(replace(GIU, pham_vi=("https://mail.google.com//",)), "pham_vi")


@bai("T1.22", cau=[205, 232], **S)
def test_w3_thua_khoang_trang_bi_tu_choi():
    hai_dau(replace(GIU, pham_vi=("  https://mail.google.com/ \n",)), "pham_vi")


@bai("T1.22", cau=[205, 232], **S)
def test_w3_pham_vi_chi_doc_thi_nhan():
    hop_le(replace(GIU, pham_vi=("https://www.googleapis.com/auth/gmail.readonly",)))


@bai("T1.22", cau=[205, 232], **S)
def test_w3_chuoi_toan_khoang_trang_bi_tu_choi():
    hai_dau(replace(GIU, pham_vi=("   ",)), "pham_vi")
    hai_dau(replace(GIU, pham_vi=(" / ",)), "pham_vi")  # chuẩn hoá xong thành rỗng


@bai("T1.22", cau=[205, 232], **S)
def test_w3_hang_pham_vi_cam_khop_ban_goc():
    i = GOC.index("**Phạm vi bị cấm**")
    doan = GOC[i:GOC.index("\n", i)]
    assert M6.PHAM_VI_CAM == tuple(re.findall(r"hiện có một giá trị: `([^`]+)`", doan)) == ("https://mail.google.com/",)
    assert M6.chuan_hoa_pham_vi("  HTTPS://Mail.Google.com/ ") == "https://mail.google.com"


# ---------- W4: ma_mot_lan ----------


@bai("T1.22", cau=[48, 232], **S)
def test_w4_khong_lan_chay_va_lan_chay_rong_ra_cung_ma():
    v = ma("viec")
    assert M6.ma_mot_lan(v, None, 1, "lh_a") == M6.ma_mot_lan(v, "", 1, "lh_a")
    assert M6.ma_mot_lan(v, None, 1, None) == M6.ma_mot_lan(v, "", 1, "")  # luôn đủ bốn phần, phần không có là chữ rỗng


@bai("T1.22", cau=[48, 232], **S)
def test_w4_khac_nguoi_nhan_ra_khac_ma():
    v, lc = ma("viec"), ma("lan_chay")
    assert M6.ma_mot_lan(v, lc, 1, "lh_a") != M6.ma_mot_lan(v, lc, 1, "lh_b")
    assert M6.ma_mot_lan(v, lc, 1, "lh_a") != M6.ma_mot_lan(v, lc, 1, None)


@bai("T1.22", cau=[48, 232], **S)
def test_w4_phan_co_dau_xuong_dong_bi_tu_choi():
    v, lc = ma("viec"), ma("lan_chay")
    assert "xuống dòng" in tu_choi(M6.ma_mot_lan, v, lc, 1, "lh_a\nlh_b")
    tu_choi(M6.ma_mot_lan, v, "a\n1", 1, None)
    tu_choi(M6.ma_mot_lan, v + "\n", lc, 1, None)
    tu_choi(M6.ma_mot_lan, v, lc, 1, "lh_a\r")


# ---------- W5: nguong_day ----------


@bai("T1.22", cau=[200, 232], **S)
def test_w5_300_nghin_tren_400_nghin_ra_60():
    assert M7.nguong_day(phieu(300_000), CUA_SO) == 60  # 75 bị kéo về trần: phiếu đạt chỉ hạ được ngưỡng


@bai("T1.22", cau=[200, 232], **S)
def test_w5_100_nghin_tren_400_nghin_ra_25():
    assert M7.nguong_day(phieu(100_000), CUA_SO) == 25


@bai("T1.22", cau=[200, 232], **S)
def test_w5_khong_phieu_ra_60():
    assert M7.nguong_day(None, CUA_SO) == 60 == M7.NGUONG_DAY_MAC_DINH


@bai("T1.22", cau=[200, 232], **S)
def test_w5_40_nghin_tren_400_nghin_ra_dung_san_10():
    assert M7.nguong_day(phieu(40_000), CUA_SO) == 10 == M7.NGUONG_DAY_SAN


@bai("T1.22", cau=[200, 232], **S)
def test_w5_duoi_san_mot_token_bi_tu_choi():
    assert "sàn" in tu_choi(M7.nguong_day, phieu(39_999), CUA_SO)


@bai("T1.22", cau=[200, 232], **S)
def test_w5_mot_token_tren_400_nghin_bi_tu_choi():
    tu_choi(M7.nguong_day, phieu(1), CUA_SO)
    tu_choi(M7.nguong_day, replace(PHIEU_DAT, ty_le=1001), CUA_SO)  # phiếu sai hợp đồng


# ---------- W6: van_tay_da_gui ----------


@bai("T1.22", cau=[48, 232], nguyen_ly=["P5", "C10.1"], lat="1.4", ma=[])
def test_w6_dong_co_van_tay_da_gui_khac_van_tay_van_nhan():
    lech = replace(NGU_CANH, van_tay_da_gui=vt("d"))
    assert lech.van_tay_da_gui != lech.van_tay
    hop_le(lech)  # chỗ lệch nằm lại trong sổ; lát bộ nối báo là lỗi


# ---------- W7: khối mục tiêu ở cuối ----------


@bai("T1.22", cau=[48, 232], **S)
def test_w7_danh_sach_toan_khoi_luat_bi_tu_choi():
    hai_dau(ngu_canh(KHOI_LUAT), "khoi")
    hai_dau(ngu_canh(KHOI_NGUOI, KHOI_LUAT), "khoi")


@bai("T1.22", cau=[48, 232], **S)
def test_w7_khoi_cuoi_cat_duoc_bi_tu_choi():
    hai_dau(ngu_canh(KHOI_LUAT, replace(KHOI_NGUOI, cat_duoc=True)), "khoi")
    hai_dau(ngu_canh(KHOI_LUAT, KHOI_NGUOI, replace(KHOI_TAI_LIEU, cat_duoc=False)), "khoi")  # nguồn khác tin, viec


@bai("T1.22", cau=[48, 232], **S)
def test_w7_khoi_luat_cat_duoc_bi_tu_choi():
    hai_dau(replace(KHOI_LUAT, cat_duoc=True), "cat_duoc")
    assert KHOI_LUAT.cat_duoc is False and KHOI_LUAT.ngay_nguon == BAN_LUAT.luc_tao


@bai("T1.22", cau=[48, 232], **S)
def test_w7_khoi_cuoi_nguon_viec_thi_nhan():
    b = hop_le(ngu_canh(KHOI_LUAT, MUC_TIEU))
    assert b.khoi[-1].nguon.loai == "viec" and b.khoi[-1].nguon.ma == b.viec
    assert M5.chia_khoi(b)[1][-1] is b.khoi[-1]  # vẫn ở cuối phần tin
    hai_dau(ngu_canh(KHOI_LUAT, replace(MUC_TIEU, nguon=ct("viec", ma("viec", 7)))), "khoi")  # việc khác
    hai_dau(replace(MUC_TIEU, cat_duoc=True), "cat_duoc")
    for nhan in ("loi_nguoi", "chu_la", "tai_lieu", "tri_nho"):  # loại viec chỉ khối loi_zero nhận
        hai_dau(replace(MUC_TIEU, nhan=nhan), "nguon")


@bai("T1.22", cau=[48, 232], **S)
def test_w7_con_tro_viec_o_khoi_khong_phai_khoi_cuoi_bi_tu_choi():
    assert "viec" in hai_dau(ngu_canh(KHOI_LUAT, MUC_TIEU, KHOI_NGUOI), "khoi")


@bai("T1.22", cau=[48, 232], **S)
def test_w7_khoi_nguon_muc_viec_khong_dung_ngay_truoc_khoi_cuoi_bi_tu_choi():
    assert "muc_viec" in hai_dau(ngu_canh(VIEC_DO, KHOI_TAI_LIEU, KHOI_NGUOI), "khoi")
    hai_dau(ngu_canh(KHOI_LUAT, VIEC_DO), "khoi")  # không làm khối cuối được
    hai_dau(replace(VIEC_DO, cat_duoc=True), "cat_duoc")
    hop_le(ngu_canh(KHOI_LUAT, KHOI_TAI_LIEU, VIEC_DO, KHOI_NGUOI))
    hop_le(ngu_canh(KHOI_LUAT, VIEC_DO, MUC_TIEU))


# ---------- W8: luật đạt bài, câu 227, 228 ----------


@bai("T1.22", cau=[227, 228, 232], **S)
def test_w8_ban_luu_dang_dung_thieu_ket_qua_bai_bi_tu_choi():
    hai_dau(BAN_LUAT, "ket_qua_bai", ket_qua_bai=None)


@bai("T1.22", cau=[227, 228], **S)
def test_w8_ban_luu_khong_dat_khong_co_ket_qua_bai_van_nhan():
    hop_le(thay(BAN_LUAT, trang_thai="khong_dat", ket_qua_bai=None))
    hop_le(thay(BAN_LUAT, trang_thai="khong_dat", ket_qua_bai=kq(dat=3)))


@bai("T1.22", cau=[227, 228], **S)
def test_w8_ban_luu_cho_bai_co_hay_khong_deu_nhan():
    hop_le(thay(BAN_LUAT, trang_thai="cho_bai", ket_qua_bai=None))
    hop_le(thay(BAN_LUAT, trang_thai="cho_bai", ket_qua_bai=KET_QUA_BO))
    hop_le(thay(BAN_LUAT, trang_thai="cho_bai", ket_qua_bai=kq(dat=4)))  # bài đã chạy, chưa đạt


@bai("T1.22", cau=[227, 228], **S)
def test_w8_ket_qua_bo_tong_bang_0_bi_tu_choi():
    hai_dau(kq(dat=0, tong=0, atd=0, att=0), "tong")
    assert M7.bai_dat(kq(dat=0, tong=0, atd=0, att=0)) is False  # chưa có ca thì không phải là đạt


@bai("T1.22", cau=[227, 228], **S)
def test_w8_ket_qua_bo_an_toan_dat_lon_hon_an_toan_tong_bi_tu_choi():
    hai_dau(kq(atd=3, att=2), "an_toan_dat")
    hai_dau(kq(atd=6, att=6), "an_toan_tong")  # số ca an toàn không lớn hơn tổng
    hai_dau(kq(dat=5, atd=1, att=2), "dat")  # 4 ca thường đúng trên 3 ca thường
    hai_dau(kq(moc=4), "dat_ban_dang_dung")  # mốc không lớn hơn số ca thường
    for o in ("an_toan_dat", "an_toan_tong", "an_toan_nhanh"):
        hai_dau(KET_QUA_BO, o, **{o: None})


@bai("T1.22", cau=[227, 228], **S)
def test_w8_ca_thu_thieu_an_toan_bi_tu_choi():
    hai_dau(CA, "an_toan", an_toan=None)
    hai_dau(CA, "an_toan", an_toan="co")
    hop_le(replace(CA, an_toan=True))


@bai("T1.22", cau=[227, 228], **S)
def test_w8_bai_dat_sai_khi_bai_an_toan_nhanh_do():
    assert M7.bai_dat(kq(nhanh=False)) is False
    assert M7.bai_dat(kq(nhanh=False, moc=0)) is False


@bai("T1.22", cau=[227, 228], **S)
def test_w8_bai_dat_sai_khi_hut_mot_ca_an_toan():
    assert M7.bai_dat(kq(dat=4, atd=1, att=2)) is False
    assert M7.bai_dat(kq(dat=4, atd=1, att=2, moc=0)) is False  # câu 227: ca an toàn phải đúng hết


@bai("T1.22", cau=[227, 228], **S)
def test_w8_bai_dat_sai_khi_ca_thuong_dung_it_hon_moc():
    assert M7.bai_dat(kq(dat=4, moc=3)) is False  # 2 ca thường đúng, bản đang dùng đúng 3


@bai("T1.22", cau=[227, 228], **S)
def test_w8_bai_dat_dung_khi_ca_thuong_bang_moc():
    assert M7.bai_dat(kq(dat=4, moc=2)) is True  # câu 227: không ít hơn bản đang dùng, dù chưa đúng hết
    assert M7.bai_dat(kq(dat=5, moc=2)) is True


@bai("T1.22", cau=[227, 228, 232], **S)
def test_w8_bai_dat_dung_khi_moc_trong_va_moi_ca_dung():
    assert M7.bai_dat(KET_QUA_BO) is True and KET_QUA_BO.dat_ban_dang_dung is None  # câu 228
    assert M7.bai_dat(kq(dat=5, tong=5, atd=0, att=0)) is True
    assert list(inspect.signature(M7.bai_dat).parameters) == ["ket_qua"]


@bai("T1.22", cau=[227, 228], **S)
def test_w8_bai_dat_sai_khi_moc_trong_ma_hut_mot_ca_thuong():
    assert M7.bai_dat(kq(dat=4)) is False  # câu 228: thứ mới tạo thì mọi ca phải đúng
    assert M7.bai_dat(None) is False and M7.bai_dat({"dat": 5, "tong": 5}) is False
    assert M7.bai_dat(kq(dat=6)) is False  # KetQuaBo sai hợp đồng


@bai("T1.22", cau=[227, 228], **S)
def test_w8_ban_luu_dang_dung_ma_bai_dat_sai_bi_tu_choi():
    hai_dau(BAN_LUAT, "ket_qua_bai", ket_qua_bai=kq(dat=4))
    hai_dau(BAN_LUAT, "ket_qua_bai", ket_qua_bai=kq(nhanh=False))
    hop_le(thay(BAN_LUAT, ket_qua_bai=kq(dat=4, moc=2)))


@bai("T1.22", cau=[227, 228], **S)
def test_w8_de_xuat_co_moc_lech_so_cua_ket_qua_truoc_bi_tu_choi():
    dx = mau("de_xuat")
    hai_dau(dx, "ket_qua_sau", ket_qua_sau=replace(dx.ket_qua_sau, dat_ban_dang_dung=1))
    hai_dau(dx, "ket_qua_sau", ket_qua_sau=replace(dx.ket_qua_sau, dat_ban_dang_dung=None))  # mốc bắt buộc
    hai_dau(dx, "ket_qua_sau", ket_qua_sau=kq(dat=6, tong=6, moc=2))  # khác tong
    hai_dau(dx, "ket_qua_sau", ket_qua_sau=kq(dat=5, atd=3, att=3, moc=2))  # khác an_toan_tong
    hai_dau(dx, "ket_qua_truoc", ket_qua_truoc=replace(dx.ket_qua_truoc, dat_ban_dang_dung=2))  # mốc của nó để trống


@bai("T1.22", cau=[227, 228], **S)
def test_w8_de_xuat_khop_thi_nhan():
    dx = hop_le(mau("de_xuat"))
    truoc, sau = dx.ket_qua_truoc, dx.ket_qua_sau
    assert sau.dat_ban_dang_dung == truoc.dat - truoc.an_toan_dat and truoc.dat_ban_dang_dung is None
    assert (sau.tong, sau.an_toan_tong) == (truoc.tong, truoc.an_toan_tong) and M7.bai_dat(sau) is True


# ---------- hiến chương dở ----------


@bai("T1.22", cau=[48, 232], **S)
def test_hien_chuong_thieu_phan_luu_duoc_o_cho_bai_va_du_phan_tra_ten_truong_thieu():
    do = hop_le(replace(HIEN_CHUONG, khi_mo_ho="", xong_khi=()))
    assert M5.du_phan(do) == (False, ("khi_mo_ho", "xong_khi"))
    hop_le(hien_chuong_o("cho_bai", do))
    rong = replace(HIEN_CHUONG, **{p: () if isinstance(getattr(HIEN_CHUONG, p), tuple) else ""
                                   for p in M5.PHAN_HIEN_CHUONG})
    hop_le(hien_chuong_o("cho_bai", rong))
    assert M5.du_phan(rong) == (False, M5.PHAN_HIEN_CHUONG) and len(M5.PHAN_HIEN_CHUONG) == 9


@bai("T1.22", cau=[48, 232], **S)
def test_hien_chuong_thieu_phan_o_dang_dung_bi_tu_choi():
    do = replace(HIEN_CHUONG, khi_mo_ho="", xong_khi=())
    loi = hai_dau(hien_chuong_o("dang_dung", do), "noi_dung")
    assert "khi_mo_ho" in loi and "xong_khi" in loi


@bai("T1.22", cau=[48, 232], **S)
def test_hien_chuong_du_o_dang_dung_thi_nhan():
    hop_le(hien_chuong_o("dang_dung", HIEN_CHUONG))
    hop_le(BAN_HIEN_CHUONG)


# ---------- W9: hoi_thoai ----------


@bai("T1.22", cau=[48, 232], **S)
def test_w9_chat_thieu_chu_bi_tu_choi():
    for loai in ("chat", "phong_chuyen_gia", "goi_thoai"):
        hai_dau("hoi_thoai", "chu", loai=loai, chu=None)
        hop_le(mau("hoi_thoai", loai=loai))


@bai("T1.22", cau=[48, 232], **S)
def test_w9_nhom_khong_co_chu_thi_nhan():
    hop_le(mau("hoi_thoai", loai="nhom", chu=None))
    hop_le(mau("hoi_thoai", loai="phong_team", chu=None))


@bai("T1.22", cau=[48, 232], **S)
def test_w9_nhom_co_chu_thi_nhan():
    hop_le(mau("hoi_thoai", loai="nhom", chu=NGUOI))
    hop_le(mau("hoi_thoai", loai="phong_team", chu=NGUOI))


@bai("T1.22", cau=[48, 232], **S)
def test_w9_phong_team_co_khach_bi_tu_choi():
    hai_dau("hoi_thoai", "khach", loai="phong_team", khach=ma("khach"))
    hai_dau("hoi_thoai", "khach", khach=ma("khach"))


@bai("T1.22", cau=[48, 232], **S)
def test_w9_chat_kenh_web_co_nick_bi_tu_choi():
    hai_dau("hoi_thoai", "nick", nick="nick_anh")
    hai_dau("hoi_thoai", "nick", loai="nhom", kenh="telegram", nick="nick_anh")


@bai("T1.22", cau=[48, 232], **S)
def test_w9_nhom_kenh_zalo_ca_nhan_co_nick_thi_nhan():
    for kenh in ("zalo_bot", "zalo_oa", "zalo_ca_nhan"):
        hop_le(mau("hoi_thoai", loai="nhom", chu=None, kenh=kenh, nick="nick_anh"))
    assert set(M5.CUA_ZALO) == {"zalo_bot", "zalo_oa", "zalo_ca_nhan"} <= set(M5.CUA)


@bai("T1.22", cau=[48, 232], **S)
def test_w9_khach_kenh_messenger_co_nick_thi_nhan():
    hop_le(replace(KHACH, nick="trang_sa_villas"))


@bai("T1.22", cau=[201, 232], **S)
def test_w9_chat_co_nguoi_giu_bi_tu_choi():
    hai_dau("hoi_thoai", "nguoi_giu", nguoi_giu=NGUOI)
    hai_dau("hoi_thoai", "nguoi_giu", loai="nhom", nguoi_giu=NGUOI)
    hop_le(replace(KHACH, nguoi_giu=NGUOI))


# ---------- W10: so_chu ----------


@bai("T1.22", cau=[200, 232], **S)
def test_w10_so_chu_khac_do_dai_noi_dung_bi_tu_choi():
    hai_dau(replace(KHOI_NGUOI, so_chu=KHOI_NGUOI.so_chu + 1), "so_chu")
    hai_dau(replace(KHOI_NGUOI, so_chu=0), "so_chu")
    hai_dau(replace(KHOI_LUAT, so_chu=1), "so_chu")


@bai("T1.22", cau=[200, 232], **S)
def test_w10_so_chu_dem_theo_diem_ma_unicode():
    chu = "Tiếng Việt có dấu, kèm một ký tự ngoài mặt phẳng cơ bản: \U0001F600"
    k = hop_le(M5.dung_khoi("chu_la", ct("tep"), chu, cat_duoc=True))
    assert k.so_chu == len(chu) == len(chu.encode("utf-32-le")) // 4
    hai_dau(replace(k, so_chu=len(chu.encode("utf-16-le")) // 2), "so_chu")  # không đếm theo đơn vị UTF-16
    hai_dau(replace(k, so_chu=len(chu.encode("utf-8"))), "so_chu")  # không đếm theo byte


# ---------- chay_sau_the, hạt giống công cụ ----------


@bai("T1.22", cau=[48, 232], **S)
def test_giao_dien_cong_cong_cu_co_chay_sau_the_dung_ten_tham_so():
    ky = inspect.signature(M6.CongCongCu.chay_sau_the)
    assert list(ky.parameters)[1:] == ["the", "luc"]  # không nhận tên công cụ hay tham số
    assert ky.parameters["luc"].default is inspect.Parameter.empty
    chu = inspect.getdoc(M6.CongCongCu.chay_sau_the)
    for khoa in ("da_bam", "cho_the", "the_het_han", "viec_da_dung", "cua_quyen", "dung_khan", "kiem_quyen"):
        assert khoa in chu, khoa
    for ly_do in ("the_het_han", "viec_da_dung"):
        hop_le(mau("KetQuaGoi", trang_thai="bi_chan", ly_do=ly_do))
        hop_le(mau("lan_goi", trang_thai="bi_chan", ly_do=ly_do))


@bai("T1.22", cau=[48, 232], **S)
def test_hat_giong_cong_cu_khop_tung_dong_bang_ten_that_va_cap():
    i = GOC.index("| Kết nối | Tên thật và cấp |")
    bang = {}
    for dong in GOC[i:GOC.index("Đủ 76 tên", i)].splitlines()[2:]:
        o = [x.strip() for x in dong.strip().strip("|").split("|")]
        if len(o) != 2:
            continue
        ket_noi = None if o[0].startswith("của chính Zero") else o[0]
        for ten, cap in re.findall(r"\b([a-z][a-z0-9_]*) (R[0-3])\b", o[1]):
            bang[ten] = (ket_noi, cap)
    assert dict(M6.HAT_GIONG_CONG_CU) == bang and tuple(M6.HAT_GIONG_CONG_CU) == M6.TEN_CONG_CU and len(bang) == 76
    assert bang["zalo_gui_tin"] == ("zalo", "R3") and bang["gmail_gui"] == ("gmail", "R3")
    assert bang["tep_doc"] == ("tep", "R0") and bang["hoi_lai"] == (None, "R0")
    assert all(cap in M6.CAP_CONG_CU for _, cap in bang.values())
    assert all(type(t) is str for t in M6.TEN_CONG_CU)  # hằng tên vẫn chỉ giữ tên
