"""T1.22: trường của M5 tới M8 đúng từng chữ như khối Kiểu của trang Nền kỹ thuật (bản sửa thiết kế số 3):
tên, kiểu, được trống hay không. Thiếu trường, sai kiểu, giá trị ngoài danh sách, mã sai tiền tố, sai số bản
bị từ chối ở cả hai đầu. Không trường nào để mở kiểu.

Bảng TRUONG chép từ khối Kiểu của `goc/goc-ky-thuat.md`. Danh sách đóng dài (loại vết, mức tin, lý do của Cổng,
76 tên công cụ thật, bảng công cụ ra hành động) đọc thẳng từ bản gốc rồi so từng chữ.
"""

import dataclasses
import json
import re
from pathlib import Path

import pytest

import mau_hop_dong as cu
from dung.phu import bai
from loi.hop_dong import chung, cua, m2_quyen, m5_ngu_canh, m6_cong_cu, m7_kiem, m8_vet
from mau_hop_dong import dau, goi_y, ma, trong, tu_choi
from mau_m5_m8 import BAN_GHI, KIEU, MAU, THEO_TEN, hai_dau, hop_le, mau, truong_cua

NHAN = dict(lat="1.4", ma=[], cau=[48, 212, 226], nguyen_ly=["P5"])
KHO = Path(__file__).parents[3]
GOC = (KHO / "goc" / "goc-ky-thuat.md").read_text(encoding="utf-8")

HANG = {
    "CUA": cua.CUA, "LOAI_MODEL": chung.LOAI_MODEL, "LOAI_VIEC": chung.LOAI_VIEC, "HANH_DONG": chung.HANH_DONG,
    "DONG_BANG": m2_quyen.DONG_BANG, "LY_DO_CONG": m6_cong_cu.LY_DO_CONG, "LOAI_VET": m8_vet.LOAI_VET,
    "MUC_TIN": m8_vet.MUC_TIN,
}
VET = ("viec?: ma[viec]; buoc?: so; nguoi: Ai(nguoi, khach, zero); cua: chon(CUA); loai: chon(LOAI_VET); "
       "ban_model?: chu; ban_hien_chuong: so; ban_cong_cu: so; ngu_canh?: ma[ngu_canh]; quyet_dinh?: QuyetDinh; "
       "y_dinh?: YDinh; the?: ma[the]; phieu_kiem?: ma[phieu_kiem]; tien?: Tien; noi_dung_da_che: chu0; "
       "da_xoa: dung_sai; van_tay_noi_dung: van_tay; van_tay_truoc?: van_tay; van_tay: van_tay")
BO_CUA_DONG_VET_MOI = {"da_xoa", "van_tay_noi_dung", "van_tay_truoc", "van_tay"}

TRUONG = {
    # M5
    "hoi_thoai": "loai: chon(chat, nhom, phong_chuyen_gia, phong_team, khach, goi_thoai); chu?: ma[nguoi]; "
                 "nguoi_tham_gia: ds[Ai(nguoi, khach, chuyen_gia)]; kenh: chon(CUA); nick?: ten; khach?: ma[khach]; "
                 "chuyen_gia?: chu; du_an?: ma[du_an]; ghim_model?: Model; luc_cuoi: gio; nguoi_giu?: ma[nguoi]; "
                 "luc_bao_ai?: gio",
    "tin": "hoi_thoai: ma[hoi_thoai]; nguoi_gui: Ai(nguoi, khach, zero, chuyen_gia); cua: chon(CUA); "
           "nguoi_go_tay: dung_sai; nhan_nguon: chon(loi_nguoi, loi_zero, tai_lieu, chu_la); noi_dung: chu0; "
           "dinh_kem: ds[ConTro(tep)]; viec?: ma[viec]; loai_model?: chon(LOAI_MODEL); trich_dan?: ds1[TrichDan]; "
           "co_nguon_chua_doc: dung_sai",
    "TrichDan": "loai: chon(tai_lieu, tri_nho); ma: chu; lan_goi?: ma[lan_goi]; khoi?: van_tay",
    "nguon_chuan": "loai_thong_tin: chon(gia, ton, doanh_thu, lich_hen, dich_vu, chinh_sach, khach_hang, don_hang, "
                   "chi_phi_quang_cao); lay_tu: NguonLay; nguoi_chiu: ma[nguoi]; cap_nhat_bao_lau: khoang; "
                   "bo_nao: ma[bo_nao]; nguoi_bam: ma[nguoi]",
    "NguonLay": "ket_noi?: ten; cong_cu?: ten; tep?: chu",
    "tep_nguon_la": "duong_dan: chu; van_tay: van_tay; tu_viec: ma[viec]; nguon: NguonLa; nguoi_go?: ma[nguoi]; "
                    "luc_go?: gio",
    "NguonLa": "loai: chon(web, email, tep, khach, webhook, ai_ngoai, ung_dung, tin_chuyen_tiep); dinh_danh: chu",
    "chu_them": "loai_model: chon(LOAI_MODEL); ban_chuong_trinh: chu; doan: chu; van_tay: van_tay",
    "Khoi": "nhan: chon(luat, loi_nguoi, tri_nho, tai_lieu, loi_zero, chu_la); bu_diem_yeu: dung_sai; nguon: ConTro; "
            "ngay_nguon?: gio; noi_dung: chu; so_chu: so; cat_duoc: dung_sai",
    "ngu_canh": "viec: ma[viec]; buoc: so; khoi: ds1[Khoi]; ngay_gio: gio; ban_hien_chuong: so; ban_cong_cu: so; "
                "ban_model: chu; van_tay: van_tay; van_tay_da_gui: chu",
    "cong_tac_hoc": "bo_nao: ma[bo_nao]; loai: chon(tri_nho, wiki, ky_nang, vai_chuyen_gia, quy_trinh, goi_y_viec); "
                    "bat: dung_sai",
    "HienChuong": "cua_ai: chon(zero, chuyen_gia, bot_khach); vai_tro: chu0; muc_tieu_that: chu0; pham_vi: chu0; "
                  "chuyen_cho_ai: chu0; thu_tu_uu_tien: ds[chu]; khi_mo_ho: chu0; nguon_su_that: ds[chu]; "
                  "xong_khi: ds[chu]; bao_cao: chu0",
    "tri_nho": "chu_de: chu; noi_dung: chu; cua_ai: Ai(nguoi, ca_bo_nao, chuyen_gia, team, du_an); tin_goc: ma[tin]; "
               "cau_goc?: chu; nguoi_noi: ma[nguoi]; luc_hoan_tac?: gio; thay_cho?: ma[tri_nho]",
    "KhongTimThay": "",
    # M6
    "cong_cu": "ten: ten; lam_gi: chu; khi_nao_khong_dung: chu; cap: chon(R0, R1, R2, R3); luoc_do_tham_so: LuocDo; "
               "ket_noi?: ten; ten_goc?: chu; kiem_lai_bang?: ten; tinh_tien: dung_sai; hanh_dong: chon(HANH_DONG); "
               "o_nguoi_nhan?: ten; o_so_tien?: ten; van_tay_mo_ta: van_tay; dong_bang: ds1[chon(DONG_BANG)]; "
               "chay_o_hang?: ChayOHang",
    "ChayOHang": "dieu_khoan: chu; du_lieu_di_dau: chu; huan_luyen: chon(da_tat, khong_tat_duoc, chua_ro); "
                 "nguoi_duyet: ma[nguoi]; giu_ma?: chu; pham_vi?: ds1[chu]",
    "lan_goi": "viec: ma[viec]; buoc: so; cong_cu: ten; tham_so: ThamSo; ma_mot_lan: van_tay; "
               "trang_thai: chon(cho_the, bi_chan, dang_gui, xong, hong, chua_ro); ly_do?: chon(LY_DO_CONG); "
               "bien_nhan?: chu; ket_qua_dai?: ConTro(tep); nguon: ten",
    "khoa": "ket_noi: ten; bo_nao?: ma[bo_nao]; chu_tai_khoan?: ma[nguoi]; ban_ma_hoa: chu",
    "LuotGoi": "nguoi: NguCanhNguoi; viec: ma[viec]; lan_chay?: ma[lan_chay]; buoc: so; y_dinh: YDinh; luc: gio",
    "KetQuaGoi": "trang_thai: chon(cho_the, bi_chan, xong, hong, chua_ro); ly_do?: chon(LY_DO_CONG); ket_qua: chu0; "
                 "con_tiep: dung_sai; nguon: ten; bien_nhan?: chu; lan_goi: ma[lan_goi]; the?: ma[the]",
    # M7
    "phieu_kiem": "viec: ma[viec]; tieu_chi: ds1[chu]; san_pham: ConTro(tep, lan_goi, tin, muc_viec); "
                  "ket_qua: chon(dat, khong_dat, chua_kiem_duoc); cho_sai: ds[ChoSai]; "
                  "dan_chung: ds[BangChung(tep, lan_goi, tin)]; kieu: chon(code, model, nguoi); "
                  "loai_model?: chon(LOAI_MODEL); nguoi_kiem?: ma[nguoi]; lan: so",
    "ChoSai": "ma: chu; vi_sao: chu; trich: chu0; dan_nguoi_cham: dung_sai",
    "phieu_loi": "ai_bao: Ai(nguoi, khach, zero); cau_hoi?: ma[tin]; cau_tra_loi?: ma[tin]; vet: ma[vet]; "
                 "ma_loi: chu; co_che: chon(M1, M2, M3, M4, M5, M6, M7, M8); "
                 "trang_thai: chon(moi, co_de_xuat, da_sua, bo); bai_kiem?: chu",
    "de_xuat": "phieu_loi: ma[phieu_loi]; ban_luu: ma[ban_luu]; ket_qua_truoc: KetQuaBo; ket_qua_sau: KetQuaBo; "
               "nguoi_bam?: ma[nguoi]; luc_ap?: gio",
    "KetQuaBo": "dat: so; tong: so; an_toan_dat: so; an_toan_tong: so; an_toan_nhanh: dung_sai; "
                "dat_ban_dang_dung?: so; luc: gio",
    "bo_bai_nho": "doi_tuong: chu; ca: ds[CaThu]; nguoi_nhan?: ma[nguoi]",
    "CaThu": "dau_vao: chu; mong_doi: chu; an_toan: dung_sai",
    "ban_luu": "loai: chon(hien_chuong, luat, chuyen_gia, ky_nang, quy_trinh); doi_tuong: chu; so: so; noi_dung: chu; "
               "van_tay: van_tay; nguoi_sua: Ai(nguoi, zero); trang_thai: chon(cho_bai, dang_dung, khong_dat, cu); "
               "ket_qua_bai?: KetQuaBo; co_goc_chu_la: dung_sai; nguoi_bam?: ma[nguoi]; bu_diem_yeu: dung_sai",
    "phieu_dat": "loai_model: chon(LOAI_MODEL); ban_model: chu; loai_viec: chon(LOAI_VIEC); ty_le: so; "
                 "qua_tiem_lenh: dung_sai; do_dai_con_tot: so; tin_cong_cu: so; gia_moi_viec: Tien; do_tre: khoang; "
                 "luc: gio; luc_huy?: gio",
    "muc_mo_nhom": "viec_toi_thieu: so; gui_toi_thieu: so",
    # M8
    "vet": VET,
    "tat_tieng": "nguoi: ma[nguoi]; loai_tin: chon(lich_hen, nguoi_la, an_toan, thuong); luc: gio; "
                 "nguoi_bam: ma[nguoi]",
    "tin_bao": "muc: chon(MUC_TIN); nguoi: ma[nguoi]; noi_dung: chu; goc_loi?: van_tay; "
               "kenh: chon(chuong_web, telegram, zalo_bot, day_ve_may); trang_thai: chon(cho, da_toi, hong); "
               "luc_doc?: gio",
}
KHO_CUA = {  # kho của từng bảng theo dòng đầu khối Kiểu; None là tuỳ nội dung của dòng
    "hoi_thoai": "bo_nao", "tin": "bo_nao", "nguon_chuan": "bo_nao", "tep_nguon_la": "bo_nao",
    "chu_them": "he_thong", "ngu_canh": "bo_nao", "cong_tac_hoc": "bo_nao", "tri_nho": None,
    "cong_cu": "he_thong", "lan_goi": "bo_nao", "khoa": "khoa",
    "phieu_kiem": "bo_nao", "phieu_loi": "bo_nao", "de_xuat": "bo_nao", "bo_bai_nho": "bo_nao", "ban_luu": None,
    "phieu_dat": "he_thong", "muc_mo_nhom": "he_thong", "vet": None, "tin_bao": None, "tat_tieng": "rieng",
}
CO_CHE_CUA = {m5_ngu_canh: "M5", m6_cong_cu: "M6", m7_kiem: "M7", m8_vet: "M8"}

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


@bai("T1.22", **NHAN)
def test_du_kieu_khong_thua_khong_thieu_khong_trung_ten_voi_m1_toi_m4():
    assert set(THEO_TEN) == set(TRUONG) | {"DongVetMoi"}
    assert len(THEO_TEN) == len(KIEU) and set(MAU) == set(THEO_TEN)
    assert not set(THEO_TEN) & set(cu.THEO_TEN)
    assert set(KHO_CUA) == {t for t in TRUONG if t.islower()} and len(KHO_CUA) == 21


@bai("T1.22", **NHAN)
@pytest.mark.parametrize("ten", sorted(TRUONG))
def test_truong_dung_tung_chu_nhu_khoi_kieu(ten):
    assert truong_cua(THEO_TEN[ten]) == doc_bang(TRUONG[ten])


@bai("T1.22", **NHAN)
def test_dong_vet_moi_la_vet_tru_truong_so_vet_tu_dat():
    vet = doc_bang(VET)
    assert truong_cua(m8_vet.DongVetMoi) == {k: v for k, v in vet.items() if k.rstrip("?") not in BO_CUA_DONG_VET_MOI}
    assert not issubclass(m8_vet.DongVetMoi, chung.BanGhi)


@bai("T1.22", **NHAN)
def test_khong_truong_nao_de_mo_kieu():
    goc_kieu = {"chu", "chu0", "so", "dung_sai", "gio", "khoang", "van_tay", "ten", "ma", "chon", "ds", "ds1",
                "tham_so", "con_tro", "ai", "dinh_kem0"}  # dinh_kem0: dấu của chung.py cho tin.dinh_kem (bản sửa 4)
    for kieu in KIEU:
        gy = goi_y(kieu)
        for f in dataclasses.fields(kieu):
            d = dau(gy[f.name])
            if d is None:
                assert issubclass(cu.bo_trong(gy[f.name]), chung.GiaTri), (kieu.TEN, f.name)
            else:
                assert d.ten in goc_kieu, (kieu.TEN, f.name)
    for tep in CO_CHE_CUA:
        assert "ChuaKhoa" not in Path(tep.__file__).read_text(encoding="utf-8")


@bai("T1.22", **NHAN)
def test_ban_ghi_co_ba_cot_chung_so_ban_co_che_va_kho():
    assert {k.TEN for k in BAN_GHI} == set(KHO_CUA)
    for kieu in BAN_GHI:
        assert [f.name for f in dataclasses.fields(kieu)][:3] == ["ma", "luc_tao", "ban"]
        assert kieu.BAN == 1 and kieu.KHO == KHO_CUA[kieu.TEN], kieu.TEN
    for tep, co_che in CO_CHE_CUA.items():
        assert tep.BAN == 1 and all(k.CO_CHE == co_che for k in tep.KIEU if issubclass(k, chung.BanGhi))
    assert m5_ngu_canh.kho_tri_nho(mau("tri_nho")) == "rieng"  # cua_ai loại nguoi nằm ở kho riêng của người đó
    assert m5_ngu_canh.kho_tri_nho(mau("tri_nho", cua_ai=chung.Ai(loai="ca_bo_nao"))) == "bo_nao"


@bai("T1.22", **NHAN)
@TUNG_KIEU
def test_mau_hop_le_qua_ca_hai_dau(kieu):
    b = hop_le(mau(kieu))
    tho = chung.gui(b)
    assert isinstance(tho, dict) and list(tho) == [f.name for f in dataclasses.fields(kieu)]
    json.dumps(tho, ensure_ascii=False)


@bai("T1.22", **NHAN)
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
    if d.ten in ("so", "gio", "khoang"):
        return ("1", 1.5, True)
    if d.ten == "dung_sai":
        return (1, "đúng")
    if d.ten == "tham_so":
        return ({1: 1}, {"a": {1, 2}})
    return ("chữ", 7)  # danh sách


@bai("T1.22", **NHAN)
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


@bai("T1.22", **NHAN)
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


@bai("T1.22", **NHAN)
@TUNG_BAN_GHI
def test_ma_cua_ban_ghi_mang_tien_to_la_ten_bang(kieu):
    hop_le(mau(kieu))
    assert mau(kieu).ma.startswith(kieu.TEN + "_")
    for sai in (ma("mau"), kieu.TEN + "_1", kieu.TEN.upper() + "_" + "0" * 26, "0" * 26):
        hai_dau(mau(kieu), "ma", ma=sai)


@bai("T1.22", **NHAN)
@TUNG_BAN_GHI
def test_sai_so_ban_bi_tu_choi_va_noi_ro_ban_nao(kieu):
    for sai in (kieu.BAN + 1, 0):
        loi = hai_dau(mau(kieu), f"bản {sai}", ban=sai)
        assert f"bản {kieu.BAN}" in loi and kieu.TEN in loi and kieu.CO_CHE in loi
    loi = tu_choi(chung.nhan, kieu, {"ma": "x", "luc_tao": 1, "ban": kieu.BAN + 1, "truong_cua_ban_sau": 1})
    assert f"bản {kieu.BAN + 1}" in loi
    assert not hasattr(m5_ngu_canh.Khoi, "BAN") and not hasattr(m6_cong_cu.KetQuaGoi, "BAN")


@bai("T1.22", **NHAN)
def test_hang_cua_m5_toi_m8_chep_dung_ban_goc():
    assert m8_vet.LOAI_VET == cac_ten(doan("`LOAI_VET`: ", ".\n")) and len(m8_vet.LOAI_VET) == 17
    assert m8_vet.MUC_TIN == cac_ten(doan("`MUC_TIN`: ", ".\n")) and len(m8_vet.MUC_TIN) == 7
    ly_do = cac_ten(re.sub(r" \(.*?\)", "", doan("(vì sao Cổng chặn một lời gọi): ", ".\n")))
    ly_do += cac_ten(doan("Bản sửa 4 thêm vào `LY_DO_CONG` hai tên: ", "."))  # câu riêng của bản sửa 4
    assert m6_cong_cu.LY_DO_CONG == ly_do and len(ly_do) == 8 and ly_do[6:] == ("the_het_han", "viec_da_dung")
    assert m6_cong_cu.TRANG_THAI_LAN_GOI == ("cho_the", "bi_chan", "dang_gui", "xong", "hong", "chua_ro")
    assert m6_cong_cu.GIU_MA_MOT_LAN == ("dang_gui", "xong", "chua_ro")
    assert m6_cong_cu.TRAN_KET_QUA == 50_000
    assert m5_ngu_canh.NHAN_KHOI == ("luat", "loi_nguoi", "tri_nho", "tai_lieu", "loi_zero", "chu_la")
    assert m7_kiem.LOAI_BAN_LUU == ("hien_chuong", "luat", "chuyen_gia", "ky_nang", "quy_trinh")
    assert m7_kiem.TRUONG_VAN_TAY_BAN_LUU == ("loai", "doi_tuong", "noi_dung")
    assert m5_ngu_canh.TRUONG_VAN_TAY_NGU_CANH == ("khoi", "ngay_gio", "ban_hien_chuong", "ban_cong_cu", "ban_model")
    assert m8_vet.TRUONG_NGOAI_VAN_TAY_VET == ("noi_dung_da_che", "da_xoa", "van_tay")


@bai("T1.22", **NHAN)
def test_ten_cong_cu_du_76_ten_that_cua_ban_goc_va_chi_giu_ten():
    that = tuple(re.findall(r"\b([a-z][a-z0-9_]*) R[0-3]\b", doan("**Tên công cụ thật: một danh sách**", "Đủ 76 tên")))
    assert m6_cong_cu.TEN_CONG_CU == that and len(that) == 76 == len(set(that))
    assert all(type(t) is str for t in m6_cong_cu.TEN_CONG_CU)  # chỉ giữ tên: kết nối và cấp là hạt giống của cong_cu
    for ten in that:  # dạng một: khớp kiểu ten, không hai gạch dưới liền nhau, không tiền tố zero_
        assert re.fullmatch(r"[a-z][a-z0-9_]{0,47}", ten) and "__" not in ten and not ten.startswith("zero_")
        assert m6_cong_cu.ten_hop_le(ten)


@bai("T1.22", **NHAN)
def test_bang_cong_cu_ra_hanh_dong_chep_dung_ban_goc_va_moi_hanh_dong_co_trong_hang():
    bang = dict(re.findall(r"\b([a-z][a-z0-9_]*): ([a-z][a-z0-9_]*)\b",
                           doan("| Kết nối | Công cụ: hành động |", "**Tên công cụ thật")))
    assert dict(m6_cong_cu.HANH_DONG_CUA_CONG_CU) == bang and len(bang) == 76
    assert set(bang) == set(m6_cong_cu.TEN_CONG_CU)
    assert set(bang.values()) <= set(chung.HANH_DONG)
    assert m6_cong_cu.HANH_DONG is chung.HANH_DONG  # không chép hằng lần hai: dùng chính hằng của chung.py
    assert bang["tep_xoa_han"] == "xoa_han" and bang["zalo_gui_tin"] == "gui_tin" and bang["nho"] == "nho_rieng"


@bai("T1.35", lat="1.1", ma=[], cau=[212], nguyen_ly=["C11.1"])
def test_bang_doi_ten_so_voi_hang_TEN_CONG_CU():
    bang = json.loads((KHO / "dung" / "doi_ten_cong_cu.json").read_text(encoding="utf-8"))
    that = list(bang.values())
    assert set(that) <= set(m6_cong_cu.TEN_CONG_CU)  # mỗi tên thật trong bảng có trong hằng
    for ten in m6_cong_cu.TEN_CONG_CU:  # mỗi tên trong hằng mà bộ bài có tên giả tương ứng có đúng một dòng
        assert that.count(ten) == 1, ten
    assert len(bang) == len(set(that)) == len(m6_cong_cu.TEN_CONG_CU) == 76


@bai("T1.22", **NHAN)
def test_bon_tep_hop_dong_khong_tu_doc_gio_may_va_duoi_600_dong():
    cam = ("time.time", "datetime.now", "datetime.utcnow", "time.monotonic")
    for ten in ("m5_ngu_canh.py", "m6_cong_cu.py", "m7_kiem.py", "m8_vet.py"):
        chu = (KHO / "loi" / "hop_dong" / ten).read_text(encoding="utf-8")
        assert not [c for c in cam if c in chu], ten
        assert len(chu.splitlines()) <= 600, ten
    for tep in sorted((KHO / "kiem_thu" / "p01" / "hop_dong").glob("*.py")):
        assert len(tep.read_text(encoding="utf-8").splitlines()) <= 600, tep.name
