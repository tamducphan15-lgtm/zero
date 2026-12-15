"""Đồ dùng chung cho bài T1.21: mẫu hợp lệ của mọi kiểu M1 tới M4, cách tả một kiểu thành chữ như khối Kiểu
ở mục 6 trang Nền kỹ thuật, và hàm thử từ chối ở cả hai đầu (bên gửi `kiem`, bên nhận `nhan`)."""

import dataclasses
import types
from dataclasses import replace
from typing import Annotated, Union, get_args, get_origin, get_type_hints

import pytest

from loi.hop_dong import chung, m1_nguoi, m2_quyen, m3_the, m4_viec, ngan

CO_CHE = (chung, ngan, m1_nguoi, m2_quyen, m3_the, m4_viec)
KIEU = tuple(k for m in CO_CHE for k in m.KIEU)
THEO_TEN = {k.TEN: k for k in KIEU}
BAN_GHI = tuple(k for k in KIEU if issubclass(k, chung.BanGhi))
BA_COT_CHUNG = ("ma", "luc_tao", "ban")
PHUT, GIO, NGAY = chung.PHUT, chung.GIO, chung.NGAY
LUC = 1_765_000_000_000


def ma(bang, n=0):
    """Mã đúng luật: tên bảng, gạch dưới, 26 chữ ULID."""
    return f"{bang}_01HZX{n:021d}"


def vt(c="a"):
    return c * 64


def goi_y(kieu) -> dict:
    return get_type_hints(kieu, include_extras=True)


def trong(h) -> bool:
    return get_origin(h) in (Union, types.UnionType)


def bo_trong(h):
    return next(k for k in get_args(h) if k is not type(None)) if trong(h) else h


def dau(h):
    """Dấu kiểu gốc của một trường (đã bỏ dấu được trống); kiểu lồng trần thì không có dấu."""
    h = bo_trong(h)
    if get_origin(h) is Annotated:
        return next((d for d in get_args(h)[1:] if isinstance(d, chung.Dau)), None)
    return None


def ta(h) -> str:
    """Tả một kiểu thành chữ như khối Kiểu: `ma[viec]`, `ds1[Model]`, `chon(a, b)`, `BangChung(lan_goi, tep)`."""
    h = bo_trong(h)
    if get_origin(h) is Annotated:
        nen, d = get_args(h)[0], dau(h)
        if d.ten == "ma":
            return f"ma[{d.tham[0]}]"
        if d.ten == "chon":
            return "chon(" + ", ".join(d.tham) + ")"
        if d.ten in ("ds", "ds1"):
            return f"{d.ten}[{ta(get_args(nen)[0])}]"
        if d.ten == "dinh_kem":
            return "ds1[ConTro(tep)]"
        if d.ten == "dinh_kem0":
            return "ds[ConTro(tep)]"
        if d.ten == "tham_so":
            return "ThamSo"
        if d.ten in ("con_tro", "ai"):
            return f"{nen.TEN}(" + ", ".join(d.tham) + ")"
        return d.ten
    return h.TEN


def truong_cua(kieu) -> dict[str, str]:
    """Tên trường (kèm `?` khi được trống) ra kiểu; bỏ ba cột chung của bản ghi."""
    bo = BA_COT_CHUNG if issubclass(kieu, chung.BanGhi) else ()
    gy = goi_y(kieu)
    return {f.name + ("?" if trong(gy[f.name]) else ""): ta(gy[f.name])
            for f in dataclasses.fields(kieu) if f.name not in bo}


def tu_choi(ham, *a, **k) -> str:
    with pytest.raises(chung.TuChoi) as e:
        ham(*a, **k)
    return str(e.value)


def dong_van_tay(b):
    """Tính lại vân tay cho bản ghi mà hợp đồng tự so được, để bài chỉ đỏ vì đúng điều đang thử."""
    if isinstance(b, m2_quyen.Khuon):
        return replace(b, van_tay=m2_quyen.van_tay_khuon(b))
    if isinstance(b, m4_viec.GoiY):
        return replace(b, van_tay=m4_viec.van_tay_goi_y(b))
    if isinstance(b, m3_the.The) and b.lan_goi is None:
        return replace(b, van_tay=m3_the.van_tay_the(b))
    return b


def thay(b, **doi):
    moi = replace(b, **doi)
    return moi if "van_tay" in doi else dong_van_tay(moi)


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


def bg(k, /, **kw):
    return k(ma=ma(k.TEN), luc_tao=LUC, ban=k.BAN, **kw)


def ct(loai="lan_goi", ma_=None, **kw):
    return chung.ConTro(loai=loai, ma=ma_ or ("tep/bao-cao.xlsx" if loai == "tep" else ma(loai)), van_tay=vt(), **kw)


def bc(loai="lan_goi", ma_=None, **kw):
    return chung.BangChung(loai=loai, ma=ma_ or ("tep/bao-cao.xlsx" if loai == "tep" else ma(loai)), van_tay=vt(), **kw)


M1, M2, M3, M4 = m1_nguoi, m2_quyen, m3_the, m4_viec
NGUOI, BO_NAO, VIEC, TIN = ma("nguoi"), ma("bo_nao"), ma("viec"), ma("tin")
TIEN = chung.Tien(so=150_000, loai_tien="VND")
MODEL = chung.Model(loai_model="claude_goi", ten="claude-ban-ghim")
LICH_NGAY = chung.Lich(kieu="ngay", moi=1, luc_dau=LUC, gio_trong_ngay=(420,), mui_gio="Asia/Ho_Chi_Minh")
LICH_MOT_LAN = chung.Lich(kieu="mot_lan", moi=1, luc_dau=LUC + GIO, mui_gio="Asia/Ho_Chi_Minh")
AI_NGUOI = chung.Ai(loai="nguoi", ma=NGUOI)
AI_ZERO = chung.Ai(loai="zero")
PA = M3.PhuongAn(nhan="gui_ngay", noi_dung="Gửi ngay", hau_qua="Khách nhận tin trong hôm nay")
RANH = M4.RanhGioi(cong_cu=("pos_doanh_thu",), ung_dung=("pos",), thu_muc=("bao-cao",), giai_thich="Chỉ đọc số bán")
NGAN_SACH = M4.NganSach(buoc=40, giay=600, tien=chung.Tien(so=2_000_000, loai_tien="USD"), muc_day=60)
O_TIEN = M2.OTrong(ten="so_tien", kieu="tien", lay_tu="pos_xem_don")
YC = M3.YeuCauManHinh(nguoi=NGUOI, phien=ma("phien"), man_hinh="ung_dung", tham_so={"ket_noi": "pos", "muc": "toan_quyen"})
RA_LINK = M3.RaNgoai(cai_gi="tep", bo_nao=BO_NAO, tep=ct("tep"), cho_ai="ai_co_link", thoi_han="toi_han",
                     het_han=LUC + NGAY)
RA_KHOA = M3.RaNgoai(cai_gi="bo_nao", bo_nao=BO_NAO, cho_ai="ai_ngoai", ten_ben_nhan="ChatGPT của anh",
                     thoi_han="toi_khi_thu_hoi")
RA_XUAT = M3.RaNgoai(cai_gi="bo_nao", bo_nao=BO_NAO, cho_ai="nguoi_yeu_cau", thoi_han="mot_lan")

THE = bg(M3.The, loai="duyet", viec=VIEC, lan_goi=ma("lan_goi"), lam_gi="gui_tin", voi_ai=("lh_chi_nhi",),
         noi_dung="Anh về muộn", hau_qua="Gửi một tin Zalo cho chị Nhi", rut_lai_duoc=False, bang_chung=bc("tin"),
         ai_khoi_y="lenh_ro", ai_bam="anh", han=LUC + 24 * GIO, da_nhac=False, van_tay=vt("e"), phai_go_ma=False,
         trang_thai="cho")
VIEC_MAU = bg(M4.Viec, muc_tieu="Báo doanh thu tuần", xong_khi=(M4.TieuChi(noi_dung="Có bảng số", ai_viet="nguoi"),),
              nguoi_giao=AI_NGUOI, nguoi_lam=AI_ZERO, khoi_dong="ngay", ranh_gioi=RANH, trang_thai="cho",
              ngan_sach=NGAN_SACH, muc="de_xuat", muc_de_nghi="de_xuat", muc_vi_sao="Chỉ soạn nháp", co_chu_la=False,
              buoc_ke=ma("muc_viec"), loai_viec="viec_nen", vong_them=0)
TINH_TRANG = M2.TinhTrang(luc=LUC, nguoi_go_tay=True, co_chu_la=False, nguoi_tai_may=True, co_ngan=False,
                          co_tien="khong_co", loai_model="claude_goi", la_du_phong=False)

MAU: dict = {}


def _them(*cac_mau):
    for b in cac_mau:
        MAU[type(b).TEN] = dong_van_tay(b)


def _dung_mau():
    _them(TIEN, ct(), bc(), AI_NGUOI, LICH_NGAY, MODEL)  # 6.0
    _them(  # ngăn
        bg(ngan.KiemNgan, luc=LUC, van_tay_code=vt(), ket_qua_bai=(ngan.KetQuaBai(ma_bai="T14.1", ket_qua="dat"),),
           phieu_0_2=True, doc_doi_chieu=True, ky=vt("f")),
        ngan.KetQuaBai(ma_bai="T14.1", ket_qua="dat"),
        ngan.LenhMay(dong_lenh=("git", "status"), thu_muc="D:/viec/a", gio_cho=30_000, ma_luot=ma("lan_goi")),
        ngan.LuotCoDinh(ma_luot=ma("lan_chay"), thu_muc_luot="D:/luot/a", gio_cho=600_000),
        ngan.KetQuaChay(ma_thoat=-1, ra="", loi="hết giờ", het_gio=True))
    _them(  # M1
        bg(M1.Nguoi, ten="Tâm", trang_thai="dang_dung", la_chu=True, hai_lop=True),
        bg(M1.TepTam, duong_dan="tam/a.txt", lan_chay=ma("lan_chay"), van_tay=vt()),
        bg(M1.CuaVao, nguoi=NGUOI, loai="web", dinh_danh=vt("b")),
        bg(M1.NhomZaloBot, ma_nhom=vt("c"), bo_nao=BO_NAO, nguoi_cho_phep=NGUOI, luc=LUC),
        bg(M1.BoNao, ten="SA Villas", chu=NGUOI, thu_muc="bo_nao/sa"),
        bg(M1.Vai, nguoi=NGUOI, bo_nao=BO_NAO, cap="quan_ly", bat_tat=(M1.BatTat(dong="doc_bo_nao", bat=True),),
           truc_kenh=("zalo_oa",)),
        M1.BatTat(dong="doc_bo_nao", bat=True),
        bg(M1.Goi, nguoi=NGUOI, hang="claude", ten="Max", dang_dung=True, ngan="chung", thu_muc="goi/anh",
           trang_thai="da_dang_nhap"),
        bg(M1.ModelBoNao, bo_nao=BO_NAO, model_chinh=MODEL, muc_nghi="vua", day_du_phong=(MODEL,),
           tran_api_thang=chung.Tien(so=50_000_000, loai_tien="USD")),
        bg(M1.GanTaiKhoan, bo_nao=BO_NAO, goi=ma("goi"), ai_dung="chi_chu_goi", luc_bao_rui_ro=LUC, nguoi_gan=NGUOI),
        bg(M1.DongYDungChung, goi=ma("goi"), bo_nao=BO_NAO, chu_goi=NGUOI, phien=ma("phien"), luc=LUC),
        bg(M1.ChoMuon, goi=ma("goi"), cho_bo_nao=BO_NAO, nguoi_bam=NGUOI, luc=LUC, het_khi="co_luot_lai"),
        bg(M1.Phien, nguoi=NGUOI, van_tay_phien=vt("d"), thiet_bi="Chrome trên Windows", luc_cuoi=LUC),
        M1.NguCanhNguoi(nguoi=NGUOI, cap="chu", bo_nao=BO_NAO, cua="web", tai_may=True, phien=ma("phien")),
        M1.Nhom(nguoi=(NGUOI,), cap_thap_nhat="thanh_vien"),
        M1.DauHieu(dinh_danh="tg:123", cong="ngoai", co_chia_tai_may=False),
        M1.ChuaMo(),
        M1.CanChonBoNao(nguoi=NGUOI, bo_nao=(ma("bo_nao", 1), ma("bo_nao", 2))),
        M1.KhongCoNguon(ly_do="het_luot"),
        M1.TaiKhoan(goi=ma("goi"), loai_model="claude_goi", ngan="chung"),
        M1.ModelDaChon(model=MODEL, tang="chung"))
    _them(  # M2
        bg(M2.MucUngDung, bo_nao=BO_NAO, ket_noi="pos", muc="de_xuat", cap_duoc_xem=(), chu_tai_khoan=NGUOI,
           cho_chu_xem=False),
        O_TIEN, M2.KhoangSo(o="so_tien", tu=0, den=500_000),
        M2.PhamViKhuon(thu_muc=("D:/viec/a",), loai_lenh=("git",), ung_dung=(), trang_web=()),
        bg(M2.Khuon, viec=VIEC, lam_gi="zalo_gui_tin", gui_cho=("lh_chi_nhi",), kieu_noi_dung="co_dinh_co_o_trong",
           noi_dung_mau="Doanh thu hôm nay: {so_tien}", o_trong=(O_TIEN,), gio=LICH_NGAY, nguoi_duyet=NGUOI,
           van_tay=vt(), luc_duyet=LUC),
        bg(M2.DemDung, cua_gi="khuon", doi_tuong=ma("khuon"), da_dung=5, can=5, nguoi_bam=NGUOI, luc_bam=LUC),
        bg(M2.DuongRaMang, viec=VIEC, ten_mien=("api.example.com",), nguoi_bam=NGUOI),
        M2.DoiTuongLuat(loai="ung_dung", dinh_danh="thue"), M2.BanDo(duong_dan="ban-do/drive.md", van_tay=vt()),
        M2.PhamViLuat(tham_so="ma_so_thue", gia_tri=("0312345678",), cong_cu=("thue_tai_hoa_don_mua_vao",)),
        bg(M2.LuatRieng, bo_nao=BO_NAO, ca_he_thong=False, kieu="doc_ban_do_truoc",
           doi_tuong=M2.DoiTuongLuat(loai="kho_drive", dinh_danh="kho-chung"),
           ban_do=M2.BanDo(duong_dan="ban-do/drive.md", van_tay=vt()), nguoi_dat=NGUOI),
        bg(M2.DaDocBanDo, viec=VIEC, luat_rieng=ma("luat_rieng"), van_tay_ban_do=vt()),
        bg(M2.ChoPhepToiHetViec, viec=VIEC, loai_hanh_dong="ghi_gui_dang", ung_dung="zalo", nguoi_nhan=("lh_chi_nhi",),
           mau=vt(), han=LUC + GIO, nguoi_bam=NGUOI, luc=LUC),
        bg(M2.CongTac, bo_nao=BO_NAO, nac="tu_chay", nguoi=NGUOI, luc=LUC),
        bg(M2.MucTien, go_ma_tu=chung.Tien(so=5_000_000, loai_tien="VND"),
           tu_chay_duoi=chung.Tien(so=500_000, loai_tien="VND")),
        bg(M2.DungKhan, tat_ca=True, nguoi=NGUOI, luc_bat=LUC),
        M2.YDinh(loai="lenh_ro", tin_goc=TIN), TINH_TRANG,
        M2.QuyetDinh(ket_qua="the", ai_bam="anh", phai_go_ma=False, ly_do="bang_quyen", dong_bang="ghi_gui_dang"),
        M2.ChuaNoi())
    _them(  # M3
        PA, M3.SoLieu(nhan="Doanh thu", gia_tri="12.500.000 đ", nguon=bc("lan_goi")),
        M3.KhacThuong(loai="khac_so", o_dau="Số tiền khác 9 thẻ còn lại"),
        M3.BanGiao(tom_tat="Khách hỏi hoàn tiền", khach_can="Hoàn đơn 123", da_noi="Đã xin chờ", con_hua=("Gọi lại",),
                   vi_sao_chuyen="hoan_huy_doi_tra"),
        M3.LoiKem(noi_dung="Em đề nghị gửi ngay", cua_ai="zero"), RA_LINK, YC, THE,
        M3.YeuCauThe(**{f.name: getattr(THE, f.name) for f in dataclasses.fields(M3.YeuCauThe)}),
        M3.KetQuaBam(ket_qua="da_bam", the=THE))
    _them(  # M4
        M4.TieuChi(noi_dung="Có bảng số", ai_viet="nguoi"), RANH, NGAN_SACH, VIEC_MAU,
        bg(M4.MucViec, viec=VIEC, thu_tu=1, noi_dung="Đọc số bán", trang_thai="cho"),
        bg(M4.LanChay, viec=VIEC, luc_bat=LUC, loai_model="claude_goi", tien=chung.Tien(so=0, loai_tien="USD"),
           muc_day_cuoi=0, dong_vi_day=False),
        bg(M4.Canh, viec=VIEC, nguon="lay_so", ham_doc="pos_doanh_thu", tham_so={"ngay": "hom_nay"}, co_moi=False,
           luc_quet=LUC),
        bg(M4.Buoc, lan_chay=ma("lan_chay"), thu_tu=1, loai="cong_cu", vao=ct("lan_goi"), ra=(ct("lan_goi"),),
           vet=ma("vet")),
        bg(M4.DongQuyetDinh, viec=VIEC, noi_dung="Gửi bản tóm tắt", vi_sao="Anh dặn", cua_ai=AI_NGUOI, tin_goc=TIN),
        bg(M4.GoiY, bo_nao=BO_NAO, nguon="muc_tieu_team", noi_dung="Nhắc khách cũ", bang_chung=bc("lan_goi"),
           trang_thai="cho", loc="dua", vi_sao_loc="Sát mục tiêu tháng", van_tay=vt()),
        M4.MucQuyTrinh(noi_dung="Soát đơn", tieu_chi="Đủ 10 đơn", nguoi_lam=AI_ZERO),
        M4.QuyTrinh(ten="Chốt ca", muc=(M4.MucQuyTrinh(noi_dung="Soát đơn", tieu_chi="Đủ 10 đơn", nguoi_lam=AI_ZERO),)),
        M4.NhoBac(bac=1, ban_model="re-ban-1"),
        bg(M4.BacModel, loai_viec="viec_nen", viec=VIEC, bac=0, san=2),
        bg(M4.ViecCuaToi, noi_dung="Gọi kế toán"), bg(M4.LichHen, noi_dung="Họp", gio=LUC + GIO, nhac_truoc=15 * PHUT),
        bg(M4.ThoiQuen, ten="Chạy bộ", ngay_nao=LICH_NGAY, chuoi=3),
        bg(M4.NgayCuaToi, ngay="2026-12-15", sach=True, so_viec_xong=4, chuoi=2, huy_hieu=("bay_ngay_sach",)),
        M4.DongTinhHinh(viec=VIEC, muc_tieu="Báo doanh thu tuần", nguoi_lam=AI_ZERO, trang_thai="dang_chay"),
        M4.YeuCauViec(cac_muc=("Lấy số bán của tuần", "Soạn bảng doanh thu"),
                      **{f.name: getattr(VIEC_MAU, f.name) for f in dataclasses.fields(M4.Viec)
                         if f.name not in ("ma", "luc_tao", "ban", "trang_thai", "buoc_ke", "phieu_kiem")}),
        M4.KetQuaLuot(ly_do_ket_thuc="xong", tien=chung.Tien(so=1_200, loai_tien="USD"), muc_day_cuoi=12))


_dung_mau()
