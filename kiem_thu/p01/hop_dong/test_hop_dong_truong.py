"""T1.21: trường của M1 tới M4 đúng từng chữ như mục 6.0 và khối Kiểu của trang Nền kỹ thuật (bản sửa 3):
tên, kiểu, được trống hay không. Thiếu trường, sai kiểu, giá trị ngoài danh sách, mã sai tiền tố, sai số bản
bị từ chối ở cả hai đầu. Không trường nào còn để mở kiểu.

Bảng TRUONG chép từ khối Kiểu của `goc/goc-ky-thuat.md`: `tên: kiểu`, dấu `?` là được trống. Con trỏ chỉ nhận
một phần danh sách loại thì ghi loại trong ngoặc, như lời chú của khối Kiểu. Danh sách đóng dài (hành động,
dòng bảng quyền, tên công cụ thật) đọc thẳng từ bản gốc để so từng chữ.
"""

import dataclasses
import json
import re
from pathlib import Path

import pytest

from dung.phu import bai
from loi.hop_dong import chung, cua, m1_nguoi, m2_quyen, m3_the, m4_viec, ngan
from mau_hop_dong import (BAN_GHI, KIEU, MAU, THEO_TEN, bo_trong, dau, goi_y, hai_dau, hop_le, ma, mau, trong,
                          truong_cua, tu_choi)

NHAN = dict(lat="1.3", ma=[], cau=[48, 212], nguyen_ly=["P5"])
KHO = Path(__file__).parents[3]
GOC = (KHO / "goc" / "goc-ky-thuat.md").read_text(encoding="utf-8")

HANG = {
    "MUC": chung.MUC, "CAP": chung.CAP, "CAP_NGU_CANH": chung.CAP_NGU_CANH, "Y_DINH": chung.Y_DINH,
    "AI_BAM": chung.AI_BAM, "HANG": chung.HANG, "LOAI_MODEL": chung.LOAI_MODEL, "LOAI_VIEC": chung.LOAI_VIEC,
    "MUC_NGHI": chung.MUC_NGHI, "LOAI_CON_TRO": chung.LOAI_CON_TRO, "HANH_DONG": chung.HANH_DONG, "CUA": cua.CUA,
    "DONG_BANG": m2_quyen.DONG_BANG, "LY_DO_QUYEN": m2_quyen.LY_DO_QUYEN,
    "LY_DO_GOI_NGUOI": m3_the.LY_DO_GOI_NGUOI, "LY_DO_KET_THUC": m4_viec.LY_DO_KET_THUC,
    "HUY_HIEU": m4_viec.HUY_HIEU,
}

TRANG_THAI_VIEC = "chon(cho, dang_chay, cho_nguoi, xong, hong, da_dung)"
CON_TRO = "loai: chon(LOAI_CON_TRO); ma: chu; van_tay: van_tay; ung_dung?: ten"
THE = ("loai: chon(duyet, hoi_lai, bat_dau, moi_nguoi, nho_chung, cai_tien, goi_nguoi, sua_luat, xin_ngoai_le); "
       "lo?: chu; khac_thuong?: KhacThuong; ban_giao?: BanGiao; viec?: ma[viec]; lan_goi?: ma[lan_goi]; "
       "lam_gi: chon(HANH_DONG); voi_ai: ds[chu]; noi_dung: chu; hau_qua: chu; rut_lai_duoc: dung_sai; "
       "so_tien?: Tien; dinh_kem?: ds1[ConTro(tep)]; bang_chung?: BangChung; "
       "doc_thay_o_dau?: ConTro(tin, tep, lan_goi); ai_khoi_y: chon(Y_DINH); ai_bam: chon(AI_BAM); han: gio; "
       "da_nhac: dung_sai; van_tay: van_tay; phuong_an?: ds1[PhuongAn]; nen_chon?: chu; vi_sao_nen?: chu; "
       "phai_go_ma: dung_sai; ma_bam?: van_tay; loi_kem?: ds1[LoiKem]; hoi_thoai?: ma[hoi_thoai]; "
       "trang_thai: chon(cho, da_bam, tu_choi, het_han, da_chay, chua_ro); nguoi_bam?: chu; cua_bam?: chon(CUA); "
       "luc_bam?: gio; da_chon?: chu; luat_cu?: chu; tin_goc?: ma[tin]; yeu_cau?: YeuCauManHinh")
VIEC = ("muc_tieu: chu; xong_khi: ds1[TieuChi]; nguoi_giao: Ai(nguoi, zero); nguoi_lam: Ai(zero, chuyen_gia, nguoi); "
        "khoi_dong: chon(ngay, gio, lap, su_kien); lich?: Lich; khi_lo_gio?: chon(bu, bo, hoi); khuon?: ma[khuon]; "
        "viec_me?: ma[viec]; hoi_thoai?: ma[hoi_thoai]; ranh_gioi: RanhGioi; do_dai_tra_ve?: so; "
        f"trang_thai: {TRANG_THAI_VIEC}; ngan_sach: NganSach; muc: chon(MUC); muc_de_nghi: chon(MUC); "
        "muc_vi_sao: chu; co_chu_la: dung_sai; buoc_ke?: ma[muc_viec]; loai_viec: chon(LOAI_VIEC); "
        "phieu_kiem?: ma[phieu_kiem]; vong_them: so")

TRUONG = {
    # 6.0
    "Tien": "so: so; loai_tien: chon(VND, USD)",
    "ConTro": CON_TRO,
    "BangChung": CON_TRO.replace("chon(LOAI_CON_TRO)", "chon(lan_goi, tep, phieu_kiem, tin, phieu_loi)"),
    "Ai": "loai: chon(nguoi, khach, zero, chuyen_gia, team, du_an, ca_bo_nao); ma?: chu",
    "Lich": "kieu: chon(mot_lan, phut, ngay, tuan, thang, nam); moi: so; luc_dau: gio; gio_trong_ngay?: ds1[so]; "
            "thu?: ds1[so]; ngay?: ds1[so]; thang?: ds1[so]; mui_gio: chu",
    "Model": "loai_model: chon(LOAI_MODEL); ten: chu",
    # M1
    "nguoi": "ten: chu; trang_thai: chon(dang_dung, khoa, nghi); luc_nghi?: gio; han_xoa_rieng?: gio; "
             "la_chu: dung_sai; hai_lop: dung_sai; luc_thay_bao_xem?: gio",
    "tep_tam": "duong_dan: chu; lan_chay: ma[lan_chay]; van_tay: van_tay",
    "cua_vao": "nguoi: ma[nguoi]; loai: chon(web, telegram, zalo_bot, khoa_ai, claude_code); dinh_danh: van_tay; "
               "luc_thu_hoi?: gio; bo_nao_dang_chon?: ma[bo_nao]",
    "nhom_zalo_bot": "ma_nhom: van_tay; bo_nao: ma[bo_nao]; nguoi_cho_phep: ma[nguoi]; luc: gio; luc_bo?: gio",
    "bo_nao": "ten: chu; chu: ma[nguoi]; thu_muc: chu",
    "vai": "nguoi: ma[nguoi]; bo_nao: ma[bo_nao]; cap: chon(CAP); bat_tat: ds[BatTat]; truc_kenh: ds[ten]",
    "BatTat": "dong: chon(DONG_BANG); bat: dung_sai",
    "goi": "nguoi: ma[nguoi]; hang: chon(HANG); ten: chu; dang_dung: dung_sai; ngan: chu; thu_muc: chu; "
           "trang_thai: chon(da_dang_nhap, het_han, chua); het_han_khoang?: gio",
    "model_bo_nao": "bo_nao?: ma[bo_nao]; nguoi?: ma[nguoi]; model_chinh?: Model; muc_nghi?: chon(MUC_NGHI); "
                    "day_du_phong?: ds1[Model]; tran_api_thang?: Tien",
    "gan_tai_khoan": "bo_nao: ma[bo_nao]; goi?: ma[goi]; khoa_api?: ma[khoa]; ai_dung: chon(chi_chu_goi, ca_bo_nao); "
                     "luc_bao_rui_ro: gio; nguoi_gan: ma[nguoi]",
    "dong_y_dung_chung": "goi: ma[goi]; bo_nao: ma[bo_nao]; chu_goi: ma[nguoi]; phien: ma[phien]; luc: gio; "
                         "luc_rut?: gio",
    "cho_muon": "goi: ma[goi]; cho_bo_nao: ma[bo_nao]; nguoi_bam: ma[nguoi]; luc: gio; het_khi: chon(co_luot_lai); "
                "luc_het?: gio",
    "phien": "nguoi: ma[nguoi]; van_tay_phien: van_tay; thiet_bi: chu; luc_cuoi: gio; luc_thu_hoi?: gio",
    "kiem_ngan": "luc: gio; van_tay_code: van_tay; ket_qua_bai: ds1[KetQuaBai]; phieu_0_2: dung_sai; "
                 "doc_doi_chieu: dung_sai; ky: van_tay",
    "KetQuaBai": "ma_bai: chu; ket_qua: chon(dat, khong_dat)",
    "NguCanhNguoi": "nguoi: chu; cap: chon(CAP_NGU_CANH); bo_nao: ma[bo_nao]; cua: chon(CUA); tai_may: dung_sai; "
                    "phien: chu; nhom?: Nhom; dau?: chu",  # dau: dấu niêm, bản sửa 5 (NKT mục 2), phiên nối 1.9e
    "Nhom": "nguoi: ds1[chu]; cap_thap_nhat: chon(CAP_NGU_CANH)",
    "DauHieu": "dinh_danh: chu; cong: chon(tai_may, ngoai, cong_cu, cong_khai); co_chia_tai_may: dung_sai; "
               "nhom?: chu; bo_nao_chon?: ma[bo_nao]",
    "ChuaMo": "",
    "CanChonBoNao": "nguoi: ma[nguoi]; bo_nao: ds1[ma[bo_nao]]",
    "KhongCoNguon": "ly_do: chon(chua_dang_nhap, het_han, het_luot, khong_co_tai_khoan, cham_tran); cho_toi?: gio",
    "TaiKhoan": "goi?: ma[goi]; khoa_api?: ma[khoa]; loai_model: chon(LOAI_MODEL); ngan: chu",
    "ModelDaChon": "model: Model; muc_nghi?: chon(MUC_NGHI); "
                   "tang: chon(ghim_chat, bang_loai_viec, bac_model, bo_nao, nguoi, chung)",
    "LenhMay": "dong_lenh: ds1[chu]; thu_muc: chu; gio_cho: khoang; ma_luot: ma[lan_goi]",
    "LuotCoDinh": "ma_luot: chu; thu_muc_luot: chu; gio_cho: khoang",
    "KetQuaChay": "ma_thoat: so_dau; ra: chu0; loi: chu0; het_gio: dung_sai",
    # M2
    "muc_ung_dung": "bo_nao: ma[bo_nao]; ket_noi: ten; muc: chon(MUC); cap_duoc_xem: ds[chon(CAP)]; "
                    "chu_tai_khoan: ma[nguoi]; loai_hop?: chon(cong_ty, ca_nhan); cho_chu_xem: dung_sai; "
                    "tran_goi_nguoi?: Tien",
    "khuon": "viec: ma[viec]; lam_gi: ten; gui_cho: ds[chu]; kieu_noi_dung: chon(co_dinh_co_o_trong, model_viet); "
             "noi_dung_mau: chu; o_trong?: ds1[OTrong]; het_han?: gio; gio?: Lich; khoang_so?: ds1[KhoangSo]; "
             "pham_vi?: PhamViKhuon; toi_da_lan?: Tien; toi_da_thang?: Tien; da_dung_thang?: Tien; "
             "nguoi_duyet: ma[nguoi]; van_tay: van_tay; luc_duyet: gio; luc_bo?: gio",
    "OTrong": "ten: ten; kieu: chon(so, tien, ngay, gio, ten_nguoi, ma, chu_tu_do); lay_tu: ten",
    "KhoangSo": "o: ten; tu: so; den: so",
    "PhamViKhuon": "thu_muc: ds[chu]; loai_lenh: ds[ten]; ung_dung: ds[ten]; trang_web: ds[chu]",
    "dem_dung": "cua_gi: chon(khuon, don, lich, shop_moi, bac_model); doi_tuong?: chu; da_dung: so; can: so; "
                "nguoi_bam?: ma[nguoi]; luc_bam?: gio",
    "duong_ra_mang": "viec?: ma[viec]; mcp?: ten; ten_mien: ds1[chu]; nguoi_bam: ma[nguoi]",
    "luat_rieng": "bo_nao?: ma[bo_nao]; ca_he_thong: dung_sai; kieu: chon(doc_ban_do_truoc, chi_trong_pham_vi); "
                  "doi_tuong: DoiTuongLuat; ban_do?: BanDo; pham_vi?: PhamViLuat; nguoi_dat: ma[nguoi]",
    "DoiTuongLuat": "loai: chon(kho_drive, thu_muc, trang_web, ung_dung); dinh_danh: chu",
    "BanDo": "duong_dan: chu; van_tay: van_tay",
    "PhamViLuat": "tham_so: ten; gia_tri: ds1[chu]; cong_cu: ds1[ten]",
    "da_doc_ban_do": "viec: ma[viec]; luat_rieng: ma[luat_rieng]; van_tay_ban_do: van_tay",
    "cho_phep_toi_het_viec": "viec: ma[viec]; loai_hanh_dong: chon(ghi_gui_dang, tra_loi_khach); ung_dung: ten; "
                             "nguoi_nhan: ds1[chu]; mau: van_tay; han: gio; nguoi_bam: ma[nguoi]; luc: gio; "
                             "luc_thu_hoi?: gio",
    "cong_tac": "bo_nao: ma[bo_nao]; nac: chon(tu_chay, quan_sat, tat); nguoi: ma[nguoi]; luc: gio",
    "muc_tien": "bo_nao?: ma[bo_nao]; go_ma_tu: Tien; tu_chay_duoi: Tien",
    "dung_khan": "bo_nao?: ma[bo_nao]; tat_ca: dung_sai; nguoi: ma[nguoi]; luc_bat: gio; luc_tat?: gio",
    "YDinh": "loai: chon(Y_DINH); tin_goc?: ma[tin]; khuon?: ma[khuon]",
    "TinhTrang": "luc: gio; muc_cua_viec?: chon(MUC); nguoi_go_tay: dung_sai; co_chu_la: dung_sai; "
                 "nguoi_tai_may: dung_sai; co_ngan: dung_sai; dem_dung?: ds1[dem_dung]; "
                 "co_tien: chon(khong_co, doc_duoc, khong_doc_duoc); so_tien?: Tien; tran_goi_nguoi?: Tien; "
                 "loai_model: chon(LOAI_MODEL); la_du_phong: dung_sai; nhom?: Nhom",
    "QuyetDinh": "ket_qua: chon(lam, the, tu_choi); ai_bam?: chon(AI_BAM); phai_go_ma: dung_sai; "
                 "ly_do: chon(LY_DO_QUYEN); dong_bang?: chon(DONG_BANG)",
    "ChuaNoi": "",
    # M3
    "the": THE,
    "YeuCauManHinh": "nguoi: ma[nguoi]; phien: ma[phien]; man_hinh: ten; tham_so: ThamSo; ra_ngoai?: RaNgoai",
    "RaNgoai": "cai_gi: chon(tep, thu_muc, bo_nao); bo_nao: ma[bo_nao]; tep?: ConTro(tep); "
               "cho_ai: chon(ai_co_link, ai_ngoai, nguoi_yeu_cau); ten_ben_nhan?: chu; "
               "thoi_han: chon(toi_han, toi_khi_thu_hoi, mot_lan); het_han?: gio",
    "PhuongAn": "nhan: chu; noi_dung: chu; hau_qua: chu; so_lieu?: ds1[SoLieu]",
    "SoLieu": "nhan: chu; gia_tri: chu; nguon: BangChung(lan_goi, tep, tin)",
    "KhacThuong": "loai: chon(khac_nguoi_nhan, khac_so); o_dau: chu",
    "BanGiao": "tom_tat: chu; khach_can: chu; da_noi: chu; con_hua: ds[chu]; vi_sao_chuyen: chon(LY_DO_GOI_NGUOI)",
    "LoiKem": "noi_dung: chu; cua_ai: chon(zero, nguoi, lan)",
    "KetQuaBam": "ket_qua: chon(da_bam, tu_choi_bam, sai_van_tay, sai_ma, het_han, da_huy, khong_du_quyen, "
                 "da_bam_roi); the: the",
    # M4
    "viec": VIEC,
    "TieuChi": "noi_dung: chu; ai_viet: chon(nguoi, zero)",
    "RanhGioi": "cong_cu: ds[ten]; ung_dung: ds[ten]; thu_muc: ds[chu]; giai_thich: chu",
    "NganSach": "buoc: so; giay: so; tien: Tien; muc_day: so",
    "muc_viec": "viec: ma[viec]; thu_tu: so; noi_dung: chu; trang_thai: chon(cho, dang_lam, xong, hong, cho_nguoi); "
                "bang_chung?: BangChung(lan_goi, tep, phieu_kiem); doi_tuong?: ConTro(tin, lan_goi, phieu_kiem)",
    "lan_chay": "viec: ma[viec]; luc_bat: gio; luc_het?: gio; ket_qua?: chon(co, khong_co_gi, hong, dung); "
                "loai_model: chon(LOAI_MODEL); tien: Tien; loi?: chu; muc_day_cuoi: so; dong_vi_day: dung_sai; "
                "ly_do_ket_thuc?: chon(LY_DO_KET_THUC)",
    "canh": "viec: ma[viec]; nguon: chon(su_kien, trang_web, nguon_team, lay_so); ham_doc: ten; tham_so: ThamSo; "
            "lan_truoc?: chu; co_moi: dung_sai; luc_quet: gio; loi?: chu",
    "buoc": "lan_chay: ma[lan_chay]; thu_tu: so; loai: chon(model, cong_cu, kiem, the); vao: ConTro; "
            "ra: ds1[ConTro]; vet: ma[vet]",
    "quyet_dinh": "viec: ma[viec]; noi_dung: chu; vi_sao: chu; cua_ai: Ai(nguoi, zero); tin_goc?: ma[tin]",
    "goi_y": "bo_nao: ma[bo_nao]; cua_ai?: ma[nguoi]; nguon: chon(muc_tieu_team, phieu_loi, doc_lai_chat); "
             "noi_dung: chu; bang_chung: BangChung; trang_thai: chon(cho, thanh_viec, bo); loc: chon(dua, giu); "
             "vi_sao_loc: chu; viec?: ma[viec]; van_tay: van_tay",
    "QuyTrinh": "ten: chu; muc: ds1[MucQuyTrinh]",
    "MucQuyTrinh": "noi_dung: chu; tieu_chi: chu; nguoi_lam: Ai(zero, chuyen_gia, nguoi)",
    "bac_model": "loai_viec: chon(viec_nen); viec: ma[viec]; bac: so; san: so; nho_toi?: NhoBac",
    "NhoBac": "bac: so; ban_model: chu",
    "viec_cua_toi": "noi_dung: chu; han?: gio; lap?: Lich; xong_luc?: gio",
    "lich_hen": "noi_dung: chu; gio: gio; nhac_truoc: khoang",
    "thoi_quen": "ten: chu; ngay_nao: Lich; chuoi: so",
    "ngay_cua_toi": "ngay: chu; sach: dung_sai; so_viec_xong: so; chuoi: so; huy_hieu: ds[chon(HUY_HIEU)]",
    "DongTinhHinh": f"viec: ma[viec]; muc_tieu: chu; nguoi_lam: Ai; trang_thai: {TRANG_THAI_VIEC}; "
                    "muc_dang_o?: ma[muc_viec]; cho_ai?: Ai(nguoi, khach); the?: ma[the]; lan_toi?: gio",
    "KetQuaLuot": "tin?: ma[tin]; ly_do_ket_thuc: chon(LY_DO_KET_THUC); tien: Tien; muc_day_cuoi: so",
}
# Hai kiểu đầu vào suy từ bản ghi của nó: mọi trường trừ những trường code tự đặt.
BO_CUA_YEU_CAU_THE = {"han", "da_nhac", "van_tay", "ma_bam", "trang_thai", "nguoi_bam", "cua_bam", "luc_bam", "da_chon"}
BO_CUA_YEU_CAU_VIEC = {"trang_thai", "buoc_ke", "phieu_kiem"}

TUNG_KIEU = pytest.mark.parametrize("kieu", KIEU, ids=lambda k: k.TEN)
TUNG_BAN_GHI = pytest.mark.parametrize("kieu", BAN_GHI, ids=lambda k: k.TEN)


def doc_bang(chu: str) -> dict[str, str]:
    def mo(m):
        return "chon(" + ", ".join(HANG[m.group(1)]) + ")"
    ra = {}
    for o in filter(None, (x.strip() for x in chu.split(";"))):
        ten, kieu = o.split(": ", 1)
        ra[ten] = re.sub(r"chon\(([A-Z_]+)\)", mo, kieu)
    return ra


def doan(dau_doan: str, cuoi: str) -> str:
    i = GOC.index(dau_doan) + len(dau_doan)
    return GOC[i:GOC.index(cuoi, i)]


def cac_ten(chu: str) -> tuple[str, ...]:
    return tuple(x.strip() for x in chu.split(","))


@bai("T1.21", **NHAN)
def test_du_kieu_khong_thua_khong_thieu():
    assert set(THEO_TEN) == set(TRUONG) | {"YeuCauThe", "YeuCauViec"}
    assert len(THEO_TEN) == len(KIEU) and set(MAU) == set(THEO_TEN)


@bai("T1.21", **NHAN)
@pytest.mark.parametrize("ten", sorted(TRUONG))
def test_truong_dung_tung_chu_nhu_khoi_kieu(ten):
    assert truong_cua(THEO_TEN[ten]) == doc_bang(TRUONG[ten])


@bai("T1.21", **NHAN)
def test_hai_kieu_dau_vao_la_ban_ghi_tru_truong_code_tu_dat():
    the, viec = doc_bang(TRUONG["the"]), doc_bang(TRUONG["viec"])
    assert truong_cua(m3_the.YeuCauThe) == {k: v for k, v in the.items() if k.rstrip("?") not in BO_CUA_YEU_CAU_THE}
    # bản sửa 4: YeuCauViec thêm đúng một trường cac_muc (nội dung từng mục), muc vẫn là mức của việc
    assert truong_cua(m4_viec.YeuCauViec) == {
        **{k: v for k, v in viec.items() if k.rstrip("?") not in BO_CUA_YEU_CAU_VIEC}, "cac_muc": "ds1[chu]"}
    assert truong_cua(m4_viec.YeuCauViec)["muc"] == viec["muc"] and "cac_muc" not in viec
    assert not issubclass(m3_the.YeuCauThe, chung.BanGhi) and not issubclass(m4_viec.YeuCauViec, chung.BanGhi)


@bai("T1.21", **NHAN)
def test_khong_truong_nao_con_de_mo_kieu():
    for ten in ("ChuaKhoa", "DanhSachChuaKhoa", "ChuaKhoaDau"):
        assert not hasattr(chung, ten)
    goc_kieu = {"chu", "chu0", "so", "so_dau", "dung_sai", "gio", "khoang", "van_tay", "ten", "ma", "chon", "ds",
                "ds1", "dinh_kem", "tham_so", "con_tro", "ai"}
    for kieu in KIEU:
        gy = goi_y(kieu)
        for f in dataclasses.fields(kieu):
            d = dau(gy[f.name])
            if d is None:
                assert issubclass(bo_trong(gy[f.name]), chung.GiaTri), (kieu.TEN, f.name)
            else:
                assert d.ten in goc_kieu, (kieu.TEN, f.name)


@bai("T1.21", **NHAN)
def test_ban_ghi_co_ba_cot_chung_so_ban_va_kho():
    assert {k.TEN for k in BAN_GHI} == {t for t in TRUONG if t.islower()}
    for kieu in BAN_GHI:
        assert [f.name for f in dataclasses.fields(kieu)][:3] == ["ma", "luc_tao", "ban"]
        assert kieu.BAN == 1 and kieu.CO_CHE in ("M1", "M2", "M3", "M4")
    kho = {k.TEN: k.KHO for k in BAN_GHI}
    assert {t for t, k in kho.items() if k == "rieng"} == {"viec_cua_toi", "lich_hen", "thoi_quen", "ngay_cua_toi"}
    for t in ("khuon", "duong_ra_mang", "da_doc_ban_do", "cho_phep_toi_het_viec", "the", "viec", "goi_y", "bac_model"):
        assert kho[t] == "bo_nao", t
    for t in ("muc_ung_dung", "luat_rieng", "cong_tac", "muc_tien", "dung_khan", "nguoi", "goi", "kiem_ngan"):
        assert kho[t] == "he_thong", t
    assert kho["dem_dung"] is None  # theo cua_gi
    assert dict(m2_quyen.KHO_DEM_DUNG) == {"khuon": "bo_nao", "bac_model": "bo_nao", "don": "he_thong",
                                           "lich": "he_thong", "shop_moi": "he_thong"}


@bai("T1.21", **NHAN)
@TUNG_KIEU
def test_mau_hop_le_qua_ca_hai_dau(kieu):
    b = hop_le(mau(kieu))
    tho = chung.gui(b)
    assert isinstance(tho, dict) and list(tho) == [f.name for f in dataclasses.fields(kieu)]
    json.dumps(tho, ensure_ascii=False)


@bai("T1.21", **NHAN)
@TUNG_KIEU
def test_thieu_truong_bat_buoc_bi_tu_choi_o_ca_hai_dau(kieu):
    gy = goi_y(kieu)
    for f in dataclasses.fields(kieu):
        if trong(gy[f.name]):
            continue
        hai_dau(mau(kieu), f.name, **{f.name: None})
        tho = chung.gui(mau(kieu))
        del tho[f.name]
        assert f.name in tu_choi(chung.nhan, kieu, tho)
        with pytest.raises(TypeError):  # bên gửi không dựng nổi bản ghi thiếu trường
            kieu(**{k.name: getattr(mau(kieu), k.name) for k in dataclasses.fields(kieu) if k.name != f.name})


def gia_tri_sai_kieu(h):
    d = dau(h)
    if d is None or d.ten in ("con_tro", "ai"):
        return ("chữ tự do", 7)
    if d.ten in ("chu", "chu0", "van_tay", "ten", "ma", "chon"):
        return (7, True)
    if d.ten in ("so", "so_dau", "gio", "khoang"):
        return ("1", 1.5, True)
    if d.ten == "dung_sai":
        return (1, "đúng")
    if d.ten == "tham_so":
        return ({1: 1}, {"a": {1, 2}})
    return ("chữ", 7)  # danh sách


@bai("T1.21", **NHAN)
@TUNG_KIEU
def test_sai_kieu_bi_tu_choi_o_ca_hai_dau(kieu):
    gy = goi_y(kieu)
    for f in dataclasses.fields(kieu):
        for sai in gia_tri_sai_kieu(gy[f.name]):
            hai_dau(mau(kieu), f.name, **{f.name: sai})
    tho = chung.gui(mau(kieu))
    assert "truong_la" in tu_choi(chung.nhan, kieu, dict(tho, truong_la=1))
    tu_choi(chung.nhan, kieu, [tho])
    tu_choi(chung.kiem, tho)
    tu_choi(chung.gui, "không phải bản ghi")


@bai("T1.21", **NHAN)
@TUNG_KIEU
def test_gia_tri_ngoai_danh_sach_va_kieu_goc_bi_tu_choi(kieu):
    gy = goi_y(kieu)
    for f in dataclasses.fields(kieu):
        d = dau(gy[f.name])
        if d is None:
            continue
        if d.ten == "chon":
            hai_dau(mau(kieu), "gia_tri_la", **{f.name: "gia_tri_la"})
        if d.ten == "ma":  # mã sai tiền tố của bảng, hay không phải ULID
            for sai in (ma("bang_khac"), d.tham[0] + "_123", d.tham[0] + "_" + "o" * 26, "x"):
                hai_dau(mau(kieu), f.name, **{f.name: sai})
        if d.ten == "van_tay":
            for sai in ("abc", "A" * 64, "g" * 64, "a" * 63):
                hai_dau(mau(kieu), f.name, **{f.name: sai})
        if d.ten == "ten":
            for sai in ("Zalo", "9pos", "co dau cach", "a" * 49, "gạch-ngang"):
                hai_dau(mau(kieu), f.name, **{f.name: sai})
        if d.ten == "chu":
            hai_dau(mau(kieu), f.name, **{f.name: "   "})
        if d.ten in ("so", "gio", "khoang"):
            hai_dau(mau(kieu), f.name, **{f.name: -1})
        if d.ten == "ds1":
            hai_dau(mau(kieu), f.name, **{f.name: ()})


@bai("T1.21", **NHAN)
@TUNG_BAN_GHI
def test_ma_cua_ban_ghi_mang_tien_to_la_ten_bang(kieu):
    hop_le(mau(kieu))
    assert mau(kieu).ma.startswith(kieu.TEN + "_")
    for sai in (ma("mau"), kieu.TEN + "_1", kieu.TEN.upper() + "_" + "0" * 26, "0" * 26):
        hai_dau(mau(kieu), "ma", ma=sai)


@bai("T1.21", **NHAN)
@TUNG_BAN_GHI
def test_sai_so_ban_bi_tu_choi_va_noi_ro_ban_nao(kieu):
    for sai in (kieu.BAN + 1, 0):
        loi = hai_dau(mau(kieu), f"bản {sai}", ban=sai)
        assert f"bản {kieu.BAN}" in loi and kieu.TEN in loi and kieu.CO_CHE in loi
    # sai số bản thì nói số bản trước, kể cả khi các trường khác của bản lạ không đọc được
    loi = tu_choi(chung.nhan, kieu, {"ma": "x", "luc_tao": 1, "ban": kieu.BAN + 1, "truong_cua_ban_sau": 1})
    assert f"bản {kieu.BAN + 1}" in loi
    # kiểu không phải bản ghi thì không có số bản
    assert not hasattr(chung.Tien, "BAN")


@bai("T1.21", **NHAN)
def test_hang_dung_chung_dung_tung_chu():
    assert chung.MUC == ("chi_doc", "de_xuat", "toan_quyen")
    assert chung.CAP == ("quan_ly", "thanh_vien", "chi_hoi")
    assert chung.CAP_NGU_CANH == ("chu", "quan_ly", "thanh_vien", "chi_hoi", "khach")
    assert chung.Y_DINH == ("lenh_ro", "khuon", "tu_nghi", "doc_thay")
    assert chung.AI_BAM == ("anh", "quan_ly", "nhan_vien_truc", "chinh_ho", "chinh_khach")
    assert chung.HANG == ("claude", "chatgpt", "grok", "gemini")
    assert chung.LOAI_MODEL == ("claude_goi", "claude_api", "chatgpt_goi", "grok_goi", "gemini_goi", "openrouter",
                                "tai_cho", "gia")
    assert chung.LOAI_VIEC == ("chat", "viec_nen", "buoc_quy_trinh", "tra_loi_khach", "nguoi_kiem", "goi_thoai")
    assert chung.MUC_NGHI == ("thap", "vua", "cao", "rat_cao", "toi_da")
    # bản sửa 4: bản gốc kê mười tên ở một câu, tên thứ mười một (viec) ở câu riêng; đọc cả hai, đòi đủ 11 tên
    muoi_ten = cac_ten(doan("`LOAI_CON_TRO` = ", ". Với `tep`"))
    ten_them = cac_ten(doan("Bản sửa 4 thêm vào `LOAI_CON_TRO` một tên: ", ". Tên này"))
    assert len(muoi_ten) == 10 and ten_them == ("viec",)
    assert chung.LOAI_CON_TRO == muoi_ten + ten_them and len(chung.LOAI_CON_TRO) == 11
    assert chung.LOAI_BANG_CHUNG == ("lan_goi", "tep", "phieu_kiem", "tin", "phieu_loi")
    assert m3_the.LY_DO_GOI_NGUOI == ("don_lon", "giam_gia", "hoan_huy_doi_tra", "khieu_nai", "doi_gap_nguoi",
                                      "doa_phap_ly", "suc_khoe", "khong_tien_trien", "cham_tran_api",
                                      "khong_co_nguon", "khong_doc_duoc", "ngoai_pham_vi")
    assert m4_viec.LY_DO_KET_THUC == ("xong", "day", "het_ngan_sach", "lap", "nguoi_dung", "qua_dai", "het_luot",
                                      "loi", "chua_ro")
    assert m4_viec.HUY_HIEU == ("bay_ngay_sach", "het_qua_han", "nam_muoi_viec", "ba_muoi_ngay_sach")
    assert m2_quyen.LY_DO_QUYEN == cac_ten(doan("(bước nào của thứ tự cố định đã quyết): ", ". Chữ hiện"))
    assert len(m2_quyen.LY_DO_QUYEN) == 11
    assert dict(m2_quyen.CAN) == {"khuon": (5, 3, 0), "don": (50,), "lich": (50,), "shop_moi": (5,),
                                  "bac_model": (10,)}
    assert m2_quyen.UNG_DUNG_CO_HOP == ("gmail", "lich")


@bai("T1.21", **NHAN)
def test_dong_bang_va_khong_bat_duoc_chep_dung_ban_goc():
    dong = cac_ten(doan("Bảng 4.1 (33): ", ". Bảng 4.2 (11): ")) + cac_ten(doan("Bảng 4.2 (11): ", ". Bốn dòng"))
    assert m2_quyen.DONG_BANG == dong and len(dong) == 44 == len(set(dong))
    khong = cac_ten(doan("câu 94, 144), 20 dòng: ", ". `BatTat` có"))
    assert m2_quyen.KHONG_BAT_DUOC == khong and len(khong) == 20 and set(khong) <= set(dong)
    assert {"doc_ca_nhan_chua_bat", "doc_ca_nhan_da_bat"} <= set(khong)


@bai("T1.21", **NHAN)
def test_hanh_dong_88_ten_va_19_ten_man_hinh_chep_dung_ban_goc():
    hd = cac_ten(doan("là chữ in ở `the.lam_gi`: ", ". Danh sách lấy từ"))
    assert chung.HANH_DONG == hd and len(hd) == 88 == len(set(hd))
    mh = cac_ten(doan("của hằng `HANH_DONG_MAN_HINH` ở `chung.py`: ", "; bốn tên"))
    assert chung.HANH_DONG_MAN_HINH == mh and len(mh) == 19 and set(mh) <= set(hd)
    for loai in ("hoi_lai", "bat_dau", "moi_nguoi", "nho_chung", "cai_tien", "goi_nguoi", "sua_luat", "xin_ngoai_le"):
        assert loai in hd  # thẻ loại khác duyet mang đúng tên loại của nó


@bai("T1.21", lat="1.3", ma=[], cau=[212], nguyen_ly=["P5", "P9"])
def test_bang_doi_ten_khop_dung_76_ten_that_cua_ban_goc():
    that = re.findall(r"\b([a-z][a-z0-9_]*) R[0-3]\b", doan("**Tên công cụ thật: một danh sách**", "Đủ 76 tên"))
    assert len(that) == 76 == len(set(that))
    bang = json.loads((KHO / "dung" / "doi_ten_cong_cu.json").read_text(encoding="utf-8"))
    assert len(bang) == 76 and all(type(k) is str and type(v) is str for k, v in bang.items())
    assert sorted(bang.values()) == sorted(that)  # một đổi một, đủ và không thừa
    bo_tien_to = {k: v for k, v in bang.items() if k != v}
    assert len(bo_tien_to) == 11 and all(k == "zero_" + v for k, v in bo_tien_to.items())
    assert bang["tinh"] == "tinh" and sum(k == v for k, v in bang.items()) == 65
    for ten in that:  # dạng một của tên thật: khớp kiểu ten, không hai gạch dưới liền, không tiền tố zero_
        assert re.fullmatch(r"[a-z][a-z0-9_]{0,47}", ten) and "__" not in ten and not ten.startswith("zero_")


@bai("T1.21", **NHAN)
def test_khong_cho_nao_trong_hop_dong_tu_doc_gio_may():
    cam = ("time.time", "datetime.now", "datetime.utcnow", "time.monotonic")
    tep = sorted((KHO / "loi" / "hop_dong").glob("*.py"))
    assert {t.name for t in tep} >= {"chung.py", "cua.py", "ngan.py", "m1_nguoi.py", "m2_quyen.py", "m3_the.py",
                                     "m4_viec.py"}
    for t in tep:
        chu = t.read_text(encoding="utf-8")
        assert not [c for c in cam if c in chu], t.name
        assert len(chu.splitlines()) <= 600, t.name
    assert chung.DongHo.luc_nay and ngan.BAN == m1_nguoi.BAN == 1
