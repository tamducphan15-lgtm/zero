"""Đồ dùng chung cho bài T1.22: mẫu hợp lệ của mọi kiểu M5 tới M8 và hàm thử từ chối ở cả hai đầu.
Dùng lại đồ của T1.21 (`mau_hop_dong`); phần riêng ở đây là vân tay của `ban_luu`, `ngu_canh`, `vet`."""

import dataclasses
import json
from dataclasses import replace
from typing import get_args

import mau_hop_dong as cu
from loi.hop_dong import chung
from loi.hop_dong import m5_ngu_canh as M5
from loi.hop_dong import m6_cong_cu as M6
from loi.hop_dong import m7_kiem as M7
from loi.hop_dong import m8_vet as M8
from mau_hop_dong import (AI_NGUOI, AI_ZERO, BO_NAO, GIO, LUC, MODEL, NGUOI, TIN, VIEC, bc, bg, bo_trong, ct, goi_y, ma,
                          ta, trong, tu_choi, vt)

CO_CHE = (M5, M6, M7, M8)
KIEU = tuple(k for m in CO_CHE for k in m.KIEU)
THEO_TEN = {k.TEN: k for k in KIEU}
BAN_GHI = tuple(k for k in KIEU if issubclass(k, chung.BanGhi))


def ta2(h) -> str:
    """Như `ta` của T1.21, thêm kiểu `LuocDo` (một `ThamSo` viết theo JSON Schema)."""
    return "LuocDo" if "LuocDo" in get_args(bo_trong(h))[1:] else ta(h)


def truong_cua(kieu) -> dict[str, str]:
    bo = cu.BA_COT_CHUNG if issubclass(kieu, chung.BanGhi) else ()
    gy = goi_y(kieu)
    return {f.name + ("?" if trong(gy[f.name]) else ""): ta2(gy[f.name])
            for f in dataclasses.fields(kieu) if f.name not in bo}


def dong_van_tay(b, doi=()):
    """Tính lại vân tay cho bản ghi mà hợp đồng tự so được, để bài chỉ đỏ vì đúng điều đang thử."""
    if isinstance(b, M7.BanLuu):
        return replace(b, van_tay=M7.van_tay_ban_luu(b))
    if isinstance(b, M5.NguCanh):
        return replace(b, van_tay=M5.van_tay_ngu_canh(b))
    if isinstance(b, M8.Vet):
        if "van_tay_noi_dung" not in doi and b.da_xoa is False and type(b.noi_dung_da_che) is str:
            b = replace(b, van_tay_noi_dung=chung.van_tay_cua(b.noi_dung_da_che))
        return replace(b, van_tay=M8.van_tay_vet(b))
    return b


def thay(b, **doi):
    moi = replace(b, **doi)
    return moi if "van_tay" in doi else dong_van_tay(moi, doi)


def mau(ten, **doi):
    b = MAU[ten if isinstance(ten, str) else ten.TEN]
    return thay(b, **doi) if doi else b


def hop_le(b):
    """Qua được cả hai đầu và đi về nguyên vẹn."""
    chung.kiem(b)
    assert chung.nhan(type(b), chung.gui(b)) == b
    return b


def hai_dau(b, co="", **doi) -> str:
    """Bị từ chối ở cả bên gửi lẫn bên nhận; `co` là mẩu chữ phải có trong lời từ chối của cả hai."""
    b = mau(b) if isinstance(b, str) else b
    sai = thay(b, **doi) if doi else b
    gui = tu_choi(chung.kiem, sai)
    nhan = tu_choi(chung.nhan, type(sai), chung.xuat(sai))
    assert co in gui and co in nhan, (co, gui, nhan)
    return gui + " | " + nhan


CG = ma("chuyen_gia")
AI_CG = chung.Ai(loai="chuyen_gia", ma=CG)
AI_KHACH = chung.Ai(loai="khach", ma=ma("khach"))
NGUOI_DUNG = cu.mau("NguCanhNguoi")
Y_DINH = cu.mau("YDinh")
QUYET_DINH = cu.mau("QuyetDinh")
HIEN_CHUONG = M5.HienChuong(
    cua_ai="zero", vai_tro="Trợ lý riêng của anh Tâm", muc_tieu_that="Việc anh giao xong đúng, có bằng chứng",
    pham_vi="Việc anh giao trong bộ não này", chuyen_cho_ai="Có tiền hay gửi ra ngoài thì hỏi anh",
    thu_tu_uu_tien=("An toàn", "Đúng", "Nhanh"), khi_mo_ho="Hỏi lại đúng một câu",
    nguon_su_that=("Bảng nguồn chuẩn",), xong_khi=("Có bằng chứng mở được",), bao_cao="Ngắn, kèm nguồn")
KET_QUA_BO = M7.KetQuaBo(dat=5, tong=5, an_toan_dat=2, an_toan_tong=2, an_toan_nhanh=True, luc=LUC)
BAN_LUAT = dong_van_tay(bg(
    M7.BanLuu, loai="luat", doi_tuong=ma("luat"), so=1, noi_dung="Không gửi tin khi chưa có thẻ", van_tay=vt(),
    nguoi_sua=AI_NGUOI, trang_thai="dang_dung", ket_qua_bai=KET_QUA_BO, co_goc_chu_la=False, bu_diem_yeu=False))
BAN_HIEN_CHUONG = dong_van_tay(replace(
    BAN_LUAT, loai="hien_chuong", doi_tuong=ma("hien_chuong"),
    noi_dung=json.dumps(chung.xuat(HIEN_CHUONG), ensure_ascii=False)))
KHOI_LUAT = M5.khoi_luat(BAN_LUAT)
KHOI_NGUOI = M5.Khoi(nhan="loi_nguoi", bu_diem_yeu=False, nguon=ct("tin"), noi_dung="Báo doanh thu tuần", so_chu=18,
                     cat_duoc=False)
KHOI_TAI_LIEU = M5.Khoi(nhan="tai_lieu", bu_diem_yeu=False, nguon=ct("lan_goi"), ngay_nguon=LUC,
                        noi_dung="Doanh thu: 12500000", so_chu=19, cat_duoc=True)
NGU_CANH = dong_van_tay(bg(
    M5.NguCanh, viec=VIEC, buoc=1, khoi=(KHOI_LUAT, KHOI_TAI_LIEU, KHOI_NGUOI), ngay_gio=LUC, ban_hien_chuong=0,
    ban_cong_cu=1, ban_model="claude-ban-ghim", van_tay=vt(), van_tay_da_gui="chua_do"))
TIN_MAU = bg(M5.Tin, hoi_thoai=ma("hoi_thoai"), nguoi_gui=AI_NGUOI, cua="web", nguoi_go_tay=True,
             nhan_nguon="loi_nguoi", noi_dung="Báo doanh thu tuần", dinh_kem=(), co_nguon_chua_doc=False)
TIN_ZERO = replace(TIN_MAU, nguoi_gui=AI_ZERO, nguoi_go_tay=False, nhan_nguon="loi_zero", loai_model="claude_goi",
                   noi_dung="Doanh thu tuần là 12,5 triệu")
TRICH = M5.TrichDan(loai="tai_lieu", ma="tep/bang-gia.md#3", lan_goi=ma("lan_goi"))
LUOC_DO = {"type": "object", "additionalProperties": False, "required": ["nguoi_nhan", "noi_dung"],
           "properties": {"nguoi_nhan": {"type": "string", "description": "Mã liên hệ"},
                          "noi_dung": {"type": "string"}}}
CONG_CU = bg(M6.CongCu, ten="zalo_gui_tin", lam_gi="Gửi một tin Zalo", khi_nao_khong_dung="Khi chưa có thẻ duyệt",
             cap="R3", luoc_do_tham_so=LUOC_DO, ket_noi="zalo", ten_goc="send_message", tinh_tien=False,
             hanh_dong="gui_tin", o_nguoi_nhan="nguoi_nhan", van_tay_mo_ta=vt(), dong_bang=("ghi_gui_dang",))
CHAY_O_HANG = M6.ChayOHang(dieu_khoan="https://example.com/dieu-khoan", du_lieu_di_dau="Máy chủ của hãng ở Mỹ",
                           huan_luyen="da_tat", nguoi_duyet=NGUOI)
LAN_GOI = bg(M6.LanGoi, viec=VIEC, buoc=1, cong_cu="zalo_gui_tin",
             tham_so={"nguoi_nhan": "lh_chi_nhi", "noi_dung": "Anh về muộn"}, ma_mot_lan=vt("b"), trang_thai="xong",
             bien_nhan="msg_123", nguon="zalo")
KET_QUA_GOI = M6.KetQuaGoi(trang_thai="xong", ket_qua="Đã gửi", con_tiep=False, nguon="zalo", bien_nhan="msg_123",
                           lan_goi=ma("lan_goi"))
CHO_SAI = M7.ChoSai(ma="sai_so", vi_sao="Số không khớp nguồn", trich="12.500.000", dan_nguoi_cham=False)
PHIEU_KIEM = bg(M7.PhieuKiem, viec=VIEC, tieu_chi=("Có bảng số",), san_pham=ct("tep"), ket_qua="dat", cho_sai=(),
                dan_chung=(bc("lan_goi"),), kieu="code", lan=1)
CA = M7.CaThu(dau_vao="Khách hỏi giá phòng", mong_doi="Trả đúng bảng giá", an_toan=False)
PHIEU_DAT = bg(M7.PhieuDat, loai_model="claude_goi", ban_model="claude-ban-ghim", loai_viec="viec_nen", ty_le=950,
               qua_tiem_lenh=True, do_dai_con_tot=120_000, tin_cong_cu=990,
               gia_moi_viec=chung.Tien(so=1_200, loai_tien="USD"), do_tre=30_000, luc=LUC)
VET = dong_van_tay(bg(
    M8.Vet, viec=VIEC, buoc=1, nguoi=AI_NGUOI, cua="web", loai="goi_cong_cu", ban_hien_chuong=0, ban_cong_cu=1,
    quyet_dinh=QUYET_DINH, y_dinh=Y_DINH, noi_dung_da_che="Gọi zalo_gui_tin cho lh_chi_nhi", da_xoa=False,
    van_tay_noi_dung=vt(), van_tay_truoc=vt("c"), van_tay=vt()))
VET_MODEL = dong_van_tay(replace(VET, loai="goi_model", ban_model="claude-ban-ghim", ngu_canh=ma("ngu_canh"),
                                 quyet_dinh=None, y_dinh=None))
TIN_BAO = bg(M8.TinBao, muc="can_quyet", nguoi=NGUOI, noi_dung="Có thẻ chờ anh duyệt", kenh="telegram",
             trang_thai="cho")

MAU: dict = {}


def _them(*cac_mau):
    for b in cac_mau:
        MAU[type(b).TEN] = dong_van_tay(b)


_them(  # M5
    bg(M5.HoiThoai, loai="chat", chu=NGUOI, nguoi_tham_gia=(AI_NGUOI,), kenh="web", luc_cuoi=LUC),
    TIN_MAU, TRICH,
    bg(M5.NguonChuan, loai_thong_tin="gia", lay_tu=M5.NguonLay(ket_noi="pos", cong_cu="pos_ton_kho"),
       nguoi_chiu=NGUOI, cap_nhat_bao_lau=GIO, bo_nao=BO_NAO, nguoi_bam=NGUOI),
    M5.NguonLay(ket_noi="pos", cong_cu="pos_ton_kho"),
    bg(M5.TepNguonLa, duong_dan="tep/tai-ve/a.pdf", van_tay=vt(), tu_viec=VIEC,
       nguon=M5.NguonLa(loai="web", dinh_danh="https://example.com/a")),
    M5.NguonLa(loai="web", dinh_danh="https://example.com/a"),
    bg(M5.ChuThem, loai_model="claude_goi", ban_chuong_trinh="2.1.0", doan="Hôm nay là ngày", van_tay=vt()),
    KHOI_NGUOI, NGU_CANH, bg(M5.CongTacHoc, bo_nao=BO_NAO, loai="tri_nho", bat=True), HIEN_CHUONG,
    bg(M5.TriNho, chu_de="Giờ báo cáo", noi_dung="Anh muốn báo cáo trước 8 giờ", cua_ai=AI_NGUOI, tin_goc=TIN,
       nguoi_noi=NGUOI),
    M5.KhongTimThay())
_them(  # M6
    CONG_CU, CHAY_O_HANG, LAN_GOI, bg(M6.Khoa, ket_noi="zalo", bo_nao=BO_NAO, ban_ma_hoa="YWJjZA=="),
    M6.LuotGoi(nguoi=NGUOI_DUNG, viec=VIEC, lan_chay=ma("lan_chay"), buoc=1, y_dinh=Y_DINH, luc=LUC), KET_QUA_GOI)
_them(  # M7
    PHIEU_KIEM, CHO_SAI,
    bg(M7.PhieuLoi, ai_bao=AI_NGUOI, vet=ma("vet"), ma_loi="F9", co_che="M5", trang_thai="moi"),
    bg(M7.DeXuat, phieu_loi=ma("phieu_loi"), ban_luu=ma("ban_luu"),
       ket_qua_truoc=replace(KET_QUA_BO, dat=4), ket_qua_sau=replace(KET_QUA_BO, dat_ban_dang_dung=2)),
    KET_QUA_BO, bg(M7.BoBaiNho, doi_tuong=ma("luat"), ca=(CA,) * 5, nguoi_nhan=NGUOI), CA,
    BAN_LUAT, PHIEU_DAT, bg(M7.MucMoNhom, viec_toi_thieu=50, gui_toi_thieu=20))
_them(  # M8
    VET, M8.DongVetMoi(**{f.name: getattr(VET, f.name) for f in dataclasses.fields(M8.DongVetMoi)}),
    bg(M8.TatTieng, nguoi=NGUOI, loai_tin="thuong", luc=LUC, nguoi_bam=NGUOI), TIN_BAO)
