"""Hợp đồng M2 Cửa quyền: khối Kiểu của M2 ở mục 6 trang Nền kỹ thuật, bản sửa thiết kế số 3 và số 4.

Bảng gắn với một việc của một bộ não nằm ở `so.sqlite` của bộ não đó: `khuon`, `duong_ra_mang`, `da_doc_ban_do`,
`cho_phep_toi_het_viec`, và dòng `dem_dung` của khuon, bac_model. Ở `he_thong.sqlite`: `muc_ung_dung`, `luat_rieng`,
`cong_tac`, `muc_tien`, `dung_khan`, và dòng `dem_dung` của don, lich, shop_moi. Cấm tuyệt đối không nằm trong kho.

Giờ hiện tại chỉ vào qua `tinh_trang.luc`, do `dat_tinh_trang` đặt từ đồng hồ của Sổ việc; `co_ngan` cũng vậy,
từ `ngan_da_xong()`. Không ai truyền hai giá trị đó vào.
"""

import calendar
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from typing import Protocol

from loi.hop_dong.chung import (AI_BAM, CAP, LOAI_MODEL, MUC, Y_DINH, BanGhi, Chu, DongHo, DungSai, GiaTri, Gio, Lich, So,
                                Ten, Tien, TuChoi, VanTay, chon, ds, ds1, kiem, ma, ma_dung, van_tay_cua)

BAN = 1

# 44 dòng của bảng quyền ở mục 4 thiết kế, đúng thứ tự trong bảng: bảng 4.1 (33 dòng) rồi bảng 4.2 (11 dòng).
# Thêm hay bớt dòng của bảng quyền là sửa hằng này cùng lúc.
DONG_BANG = (
    "doc_bo_nao", "ghi_trong_bo_nao", "viec_theo_lich", "sua_luat", "nho_rieng", "nho_chung", "rac_cua_minh",
    "rac_nguoi_khac", "xoa_han", "duyet_khuon", "chia_se_xuat", "luu_dang_nhap_web", "sua_chuyen_gia", "noi_ung_dung",
    "bat_dau_viec_may", "lenh_may_khi_vang", "lenh_may_chu_la", "mcp_tu_viet_chua_ngan", "moi_nguoi_chua_ngan",
    "dung_kho_khoa", "lenh_may", "day_nhanh_rieng", "ra_ngoai_thu_muc", "quan_tri", "hoi_cheo", "doi_cong_tac",
    "goi_y_thanh_viec", "chay_khi_quan_sat", "rac_tep_tam", "noi_giu_mat_khau", "bam_go_khi_vang",
    "trinh_duyet_khi_vang", "trai_luat",
    "doc_ung_dung_da_tich", "doc_ung_dung_chua_tich", "doc_ca_nhan_chua_bat", "tra_loi_khach", "don_lich_chua_du",
    "don_lich_du", "ghi_gui_dang", "tien", "xoa_han_ung_dung", "doc_ca_nhan_da_bat", "gui_hen_gio")
# Bước nào của thứ tự cố định đã quyết. Chữ hiện cho người dùng do code dựng từ ly_do và dong_bang.
LY_DO_QUYEN = ("cam_tuyet_doi", "dung_khan", "luat_rieng", "trai_luat", "cap_nguoi", "cong_cu_la", "chua_noi",
               "muc_ung_dung", "muc_viec", "bang_quyen", "loi")
# 20 dòng không bật riêng được cho ai: `BatTat` có `bat` đúng ở một trong các dòng này bị từ chối.
KHONG_BAT_DUOC = (
    "bat_dau_viec_may", "lenh_may", "day_nhanh_rieng", "ra_ngoai_thu_muc", "bam_go_khi_vang", "trinh_duyet_khi_vang",
    "tien", "xoa_han", "xoa_han_ung_dung", "quan_tri", "hoi_cheo", "lenh_may_khi_vang", "lenh_may_chu_la",
    "mcp_tu_viet_chua_ngan", "moi_nguoi_chua_ngan", "noi_giu_mat_khau", "dung_kho_khoa", "trai_luat",
    "doc_ca_nhan_chua_bat", "doc_ca_nhan_da_bat")
# Số lần đúng liên tiếp phải có. Khuôn: 5, khuôn có trần tiền 3, khuôn của việc ở mức chi_doc 0 (kho kiểm số nào
# với dòng khuon, viec lúc ghi). Bậc model là 10 (câu 224).
CAN = MappingProxyType({"khuon": (5, 3, 0), "don": (50,), "lich": (50,), "shop_moi": (5,), "bac_model": (10,)})
KHO_DEM_DUNG = MappingProxyType({"khuon": "bo_nao", "bac_model": "bo_nao", "don": "he_thong", "lich": "he_thong",
                                 "shop_moi": "he_thong"})
UNG_DUNG_CO_HOP = ("gmail", "lich")
CO_TIEN = ("khong_co", "doc_duoc", "khong_doc_duoc")
TRUONG_VAN_TAY_KHUON = ("viec", "lam_gi", "gui_cho", "kieu_noi_dung", "noi_dung_mau", "o_trong", "gio", "khoang_so",
                        "pham_vi", "toi_da_lan", "toi_da_thang")
_BA_TRAN = ("toi_da_lan", "toi_da_thang", "da_dung_thang")
_TEN = re.compile(r"[a-z][a-z0-9_]{0,47}")
_VN = timezone(timedelta(hours=7))
_MOC = datetime(1970, 1, 1, tzinfo=timezone.utc)

# Nhập sau các hằng trên: `m1_nguoi` cần DONG_BANG, KHONG_BAT_DUOC của tệp này, tệp này cần Nhom, NguCanhNguoi của nó.
from loi.hop_dong import m1_nguoi as m1  # noqa: E402


def cong_thang_vn(luc: int, so_thang: int) -> int:
    """`luc` cộng số tháng dương lịch theo giờ Việt Nam; tháng đích không có ngày đó thì lùi về ngày cuối tháng."""
    d = (_MOC + timedelta(milliseconds=luc)).astimezone(_VN)
    thang = d.month - 1 + so_thang
    nam, thang = d.year + thang // 12, thang % 12 + 1
    ngay = min(d.day, calendar.monthrange(nam, thang)[1])
    return (d.replace(year=nam, month=thang, day=ngay) - _MOC) // timedelta(milliseconds=1)


@dataclass(frozen=True, kw_only=True)
class _BangHeThong(BanGhi):
    CO_CHE = "M2"
    BAN = BAN
    KHO = "he_thong"


@dataclass(frozen=True, kw_only=True)
class _BangBoNao(BanGhi):
    CO_CHE = "M2"
    BAN = BAN
    KHO = "bo_nao"


@dataclass(frozen=True, kw_only=True)
class MucUngDung(_BangHeThong):
    """Mỗi bộ não, mỗi ket_noi, mỗi chu_tai_khoan đúng một dòng. Không có dòng là ứng dụng chưa nối."""

    TEN = "muc_ung_dung"

    bo_nao: ma("bo_nao")
    ket_noi: Ten  # tên ứng dụng đã nối, cùng tên với cong_cu.ket_noi
    muc: chon(MUC)
    cap_duoc_xem: ds(chon(CAP))  # rỗng là chỉ quan_ly; quan_ly luôn xem được
    chu_tai_khoan: ma("nguoi")
    loai_hop: chon("cong_ty", "ca_nhan") | None = None  # bắt buộc khi ket_noi thuộc UNG_DUNG_CO_HOP
    cho_chu_xem: DungSai  # chỉ đúng được khi loai_hop là ca_nhan
    tran_goi_nguoi: Tien | None = None  # mức đơn phải gọi người của bot; trống là đơn nào cũng gọi người

    def luat(self):
        loi = []
        if (self.ket_noi in UNG_DUNG_CO_HOP) != (self.loai_hop is not None):
            loi.append("loai_hop: bắt buộc khi ket_noi là gmail, lich và trống với ứng dụng khác")
        if self.cho_chu_xem and self.loai_hop != "ca_nhan":
            loi.append("cho_chu_xem: chỉ đúng được khi loai_hop là ca_nhan")
        return loi


@dataclass(frozen=True, kw_only=True)
class OTrong(GiaTri):
    TEN = "OTrong"

    ten: Ten
    kieu: chon("so", "tien", "ngay", "gio", "ten_nguoi", "ma", "chu_tu_do")  # chu_tu_do luôn ra thẻ
    lay_tu: Ten  # tên công cụ đọc trong hồ sơ


@dataclass(frozen=True, kw_only=True)
class KhoangSo(GiaTri):
    TEN = "KhoangSo"

    o: Ten  # tên một ô trống kiểu so hoặc tien
    tu: So
    den: So

    def luat(self):
        return ["tu: không lớn hơn den"] if self.tu > self.den else []


@dataclass(frozen=True, kw_only=True)
class PhamViKhuon(GiaTri):
    TEN = "PhamViKhuon"

    thu_muc: ds(Chu)
    loai_lenh: ds(Ten)  # tên chương trình được chạy
    ung_dung: ds(Ten)
    trang_web: ds(Chu)  # tên miền


def van_tay_khuon(khuon) -> str:
    """Vân tay của khuôn, tính trên đúng các trường nội dung ở bảng vân tay của mục 6.0."""
    return van_tay_cua({t: getattr(khuon, t) for t in TRUONG_VAN_TAY_KHUON})


@dataclass(frozen=True, kw_only=True)
class Khuon(_BangBoNao):
    """Khuôn đã duyệt của một việc. Kho kiểm thêm: `gio` trống chỉ khi việc khởi động bằng su_kien; `pham_vi`
    bắt buộc với việc trên máy. Cửa quyền chỉ đóng dấu khuon khi dòng `dem_dung` đủ, chưa hết hạn,
    kieu_noi_dung là co_dinh_co_o_trong, và ô trống không mang chữ lạ; thiếu một điều thì dấu là tu_nghi.

    Bản sửa 4: khuôn có `luc_bo` là khuôn đã bỏ hẳn, không bao giờ được đóng dấu khuon nữa; muốn chạy lại phải duyệt
    một khuôn mới. `luc_bo` chỉ có khi người bỏ hẳn khuôn: bấm Sai lúc soát mẫu không đặt `luc_bo`, chỉ đưa `dem_dung`
    của khuôn về 0 để đếm lại."""

    TEN = "khuon"

    viec: ma("viec")
    lam_gi: Ten  # tên công cụ thật khuôn được gọi
    gui_cho: ds(Chu)  # mã liên hệ, nhóm; rỗng với việc không gửi
    kieu_noi_dung: chon("co_dinh_co_o_trong", "model_viet")
    noi_dung_mau: Chu
    o_trong: ds1(OTrong) | None = None
    het_han: Gio | None = None  # sau luc_duyet, không muộn hơn luc_duyet cộng 3 tháng; bắt buộc với việc có tiền
    gio: Lich | None = None  # lịch chạy đã duyệt
    khoang_so: ds1(KhoangSo) | None = None
    pham_vi: PhamViKhuon | None = None
    toi_da_lan: Tien | None = None  # ba ô trần: có cả ba (việc có tiền) hoặc không có
    toi_da_thang: Tien | None = None
    da_dung_thang: Tien | None = None  # của tháng dương lịch đang chạy theo giờ Việt Nam
    nguoi_duyet: ma("nguoi")
    van_tay: VanTay
    luc_duyet: Gio
    luc_bo: Gio | None = None  # có thì không trước luc_duyet; có là hết hiệu lực (bản sửa 4)

    def luat(self):
        loi = []
        if self.luc_bo is not None and self.luc_bo < self.luc_duyet:
            loi.append("luc_bo: có thì không trước luc_duyet")
        co_tran = [getattr(self, t) is not None for t in _BA_TRAN]
        if any(co_tran) and not all(co_tran):
            loi.append("toi_da_lan, toi_da_thang, da_dung_thang: có cả ba hoặc không có ô nào")
        if any(co_tran) and self.het_han is None:
            loi.append("het_han: bắt buộc khi khuôn có trần tiền")
        if self.het_han is not None and not self.luc_duyet < self.het_han <= cong_thang_vn(self.luc_duyet, 3):
            loi.append("het_han: phải sau luc_duyet và không muộn hơn luc_duyet cộng 3 tháng dương lịch")
        o_so = {o.ten for o in self.o_trong or () if o.kieu in ("so", "tien")}
        for k in self.khoang_so or ():
            if k.o not in o_so:
                loi.append(f"khoang_so: {k.o} không phải tên một ô trống kiểu so hoặc tien của khuôn này")
        if self.van_tay != van_tay_khuon(self):
            loi.append("van_tay: không khớp vân tay tính trên các trường nội dung của khuôn")
        return loi


@dataclass(frozen=True, kw_only=True)
class DemDung(BanGhi):
    """Bộ đếm duy nhất của Zero. Một lần sai, một lần người sửa, hay người soát mẫu bấm Sai thì da_dung về 0
    và mất nguoi_bam. Kho của dòng theo `KHO_DEM_DUNG[cua_gi]`."""

    TEN = "dem_dung"
    CO_CHE = "M2"
    BAN = BAN

    cua_gi: chon("khuon", "don", "lich", "shop_moi", "bac_model")
    doi_tuong: Chu | None = None  # ma[khuon]; tên kết nối của shop mới; ma[bac_model]; trống với don, lich
    da_dung: So  # số lần đúng liên tiếp
    can: So  # đúng số của hằng CAN cho cua_gi đó
    nguoi_bam: ma("nguoi") | None = None  # nguoi_bam, luc_bam: có cả hai hoặc không có
    luc_bam: Gio | None = None

    def luat(self):
        loi = []
        if self.can not in CAN[self.cua_gi]:
            loi.append(f"can: với {self.cua_gi} phải bằng đúng số của hằng CAN {CAN[self.cua_gi]}")
        if self.cua_gi in ("don", "lich"):
            if self.doi_tuong is not None:
                loi.append("doi_tuong: phải trống với don, lich vì đếm chung mọi shop")
        elif self.doi_tuong is None:
            loi.append(f"doi_tuong: bắt buộc với {self.cua_gi}")
        elif self.cua_gi == "shop_moi":
            if not _TEN.fullmatch(self.doi_tuong):
                loi.append("doi_tuong: với shop_moi là tên kết nối")
        elif not ma_dung(self.doi_tuong, self.cua_gi):
            loi.append(f"doi_tuong: với {self.cua_gi} là mã {self.cua_gi}_ và 26 chữ ULID")
        if (self.nguoi_bam is None) != (self.luc_bam is None):
            loi.append("nguoi_bam, luc_bam: có cả hai hoặc không có")
        return loi


@dataclass(frozen=True, kw_only=True)
class DuongRaMang(_BangBoNao):
    TEN = "duong_ra_mang"

    viec: ma("viec") | None = None  # viec, mcp: đúng một trong hai
    mcp: Ten | None = None
    ten_mien: ds1(Chu)  # tên miền, không nhận địa chỉ số
    nguoi_bam: ma("nguoi")

    def luat(self):
        loi = ["viec, mcp: phải có đúng một trong hai"] if (self.viec is None) == (self.mcp is None) else []
        if any(re.fullmatch(r"[0-9.]+", x) or ":" in x or "[" in x for x in self.ten_mien):
            loi.append("ten_mien: chỉ nhận tên miền, không nhận địa chỉ số")
        return loi


@dataclass(frozen=True, kw_only=True)
class DoiTuongLuat(GiaTri):
    TEN = "DoiTuongLuat"

    loai: chon("kho_drive", "thu_muc", "trang_web", "ung_dung")
    dinh_danh: Chu  # mã kho, đường dẫn, tên miền hoặc tên kết nối


@dataclass(frozen=True, kw_only=True)
class BanDo(GiaTri):
    TEN = "BanDo"

    duong_dan: Chu
    van_tay: VanTay


@dataclass(frozen=True, kw_only=True)
class PhamViLuat(GiaTri):
    TEN = "PhamViLuat"

    tham_so: Ten  # tên tham số bị ràng, ví dụ ma_so_thue
    gia_tri: ds1(Chu)  # các giá trị được phép
    cong_cu: ds1(Ten)  # chỉ những công cụ này được gọi tới đối tượng


@dataclass(frozen=True, kw_only=True)
class LuatRieng(_BangHeThong):
    """Đọc không ra thì chặn."""

    TEN = "luat_rieng"

    bo_nao: ma("bo_nao") | None = None  # bo_nao có giá trị, hoặc ca_he_thong đúng: đúng một trong hai
    ca_he_thong: DungSai
    kieu: chon("doc_ban_do_truoc", "chi_trong_pham_vi")
    doi_tuong: DoiTuongLuat
    ban_do: BanDo | None = None  # bắt buộc với doc_ban_do_truoc
    pham_vi: PhamViLuat | None = None  # bắt buộc với chi_trong_pham_vi
    nguoi_dat: ma("nguoi")

    def luat(self):
        loi = []
        if (self.bo_nao is not None) == self.ca_he_thong:
            loi.append("bo_nao, ca_he_thong: bo_nao có giá trị hoặc ca_he_thong đúng, đúng một trong hai")
        if self.kieu == "doc_ban_do_truoc" and self.ban_do is None:
            loi.append("ban_do: bắt buộc với doc_ban_do_truoc")
        if self.kieu == "chi_trong_pham_vi" and self.pham_vi is None:
            loi.append("pham_vi: bắt buộc với chi_trong_pham_vi")
        return loi


@dataclass(frozen=True, kw_only=True)
class DaDocBanDo(_BangBoNao):
    """Bản đồ đổi vân tay thì phải đọc lại."""

    TEN = "da_doc_ban_do"

    viec: ma("viec")
    luat_rieng: ma("luat_rieng")
    van_tay_ban_do: VanTay


@dataclass(frozen=True, kw_only=True)
class ChoPhepToiHetViec(_BangBoNao):
    """Cả ba (loại hành động, ứng dụng, người nhận) khớp mới dùng được; không dùng khi y_dinh là doc_thay.
    Tiền, xoá hẳn, trái luật không bao giờ có dòng ở đây."""

    TEN = "cho_phep_toi_het_viec"

    viec: ma("viec")
    loai_hanh_dong: chon("ghi_gui_dang", "tra_loi_khach")  # hai dòng gửi của DONG_BANG
    ung_dung: Ten
    nguoi_nhan: ds1(Chu)
    mau: VanTay
    han: Gio
    nguoi_bam: ma("nguoi")
    luc: Gio
    luc_thu_hoi: Gio | None = None

    def luat(self):
        return [] if self.han > self.luc else ["han: phải sau luc"]


@dataclass(frozen=True, kw_only=True)
class CongTac(_BangHeThong):
    TEN = "cong_tac"

    bo_nao: ma("bo_nao")
    nac: chon("tu_chay", "quan_sat", "tat")
    nguoi: ma("nguoi")
    luc: Gio


@dataclass(frozen=True, kw_only=True)
class MucTien(_BangHeThong):
    TEN = "muc_tien"

    bo_nao: ma("bo_nao") | None = None
    go_ma_tu: Tien  # mặc định 5.000.000 VND
    tu_chay_duoi: Tien  # mặc định 500.000 VND


@dataclass(frozen=True, kw_only=True)
class DungKhan(_BangHeThong):
    TEN = "dung_khan"

    bo_nao: ma("bo_nao") | None = None  # bo_nao có giá trị, hoặc tat_ca đúng: đúng một trong hai
    tat_ca: DungSai
    nguoi: ma("nguoi")
    luc_bat: Gio
    luc_tat: Gio | None = None

    def luat(self):
        if (self.bo_nao is not None) == self.tat_ca:
            return ["bo_nao, tat_ca: bo_nao có giá trị hoặc tat_ca đúng, đúng một trong hai"]
        return []


@dataclass(frozen=True, kw_only=True)
class YDinh(GiaTri):
    """Ai khởi ý hành động. Tin của lenh_ro phải là loi_nguoi (kho kiểm)."""

    TEN = "YDinh"

    loai: chon(Y_DINH)
    tin_goc: ma("tin") | None = None  # bắt buộc với lenh_ro
    khuon: ma("khuon") | None = None  # bắt buộc với khuon

    def luat(self):
        loi = []
        if self.loai == "lenh_ro" and self.tin_goc is None:
            loi.append("tin_goc: bắt buộc với lenh_ro")
        if self.loai == "khuon" and self.khuon is None:
            loi.append("khuon: bắt buộc với ý định khuon")
        return loi


@dataclass(frozen=True, kw_only=True)
class TinhTrang(GiaTri):
    """Tình trạng lúc xét quyền. Chỗ duy nhất dựng nó là `dat_tinh_trang`."""

    TEN = "TinhTrang"

    luc: Gio  # code đặt từ đồng hồ của Sổ việc, không ai truyền vào
    muc_cua_viec: chon(MUC) | None = None  # trống khi là trò chuyện thường
    nguoi_go_tay: DungSai  # cửa vào đóng dấu, AI không đặt được
    co_chu_la: DungSai
    nguoi_tai_may: DungSai
    co_ngan: DungSai  # code đặt từ ngan_da_xong()
    dem_dung: ds1(DemDung) | None = None
    co_tien: chon(CO_TIEN)
    so_tien: Tien | None = None  # có khi và chỉ khi co_tien là doc_duoc
    tran_goi_nguoi: Tien | None = None
    loai_model: chon(LOAI_MODEL)
    la_du_phong: DungSai
    nhom: "m1.Nhom | None" = None

    def luat(self):
        if (self.so_tien is not None) != (self.co_tien == "doc_duoc"):
            return ["so_tien: có khi và chỉ khi co_tien là doc_duoc"]
        return []


@dataclass(frozen=True, kw_only=True)
class QuyetDinh(GiaTri):
    TEN = "QuyetDinh"

    ket_qua: chon("lam", "the", "tu_choi")
    ai_bam: chon(AI_BAM) | None = None  # bắt buộc khi ket_qua là the
    phai_go_ma: DungSai  # chỉ đúng được khi ket_qua là the; không bao giờ đổi một ô từ chối thành thẻ
    ly_do: chon(LY_DO_QUYEN)
    dong_bang: chon(DONG_BANG) | None = None  # bắt buộc khi ly_do là bang_quyen, muc_ung_dung, muc_viec, trai_luat

    def luat(self):
        loi = []
        if self.ket_qua == "the" and self.ai_bam is None:
            loi.append("ai_bam: bắt buộc khi ket_qua là the")
        if self.phai_go_ma and self.ket_qua != "the":
            loi.append("phai_go_ma: đúng mà ket_qua khác the thì lỗi")
        if self.ly_do in ("bang_quyen", "muc_ung_dung", "muc_viec", "trai_luat") and self.dong_bang is None:
            loi.append(f"dong_bang: bắt buộc khi ly_do là {self.ly_do}")
        return loi


@dataclass(frozen=True, kw_only=True)
class ChuaNoi(GiaTri):
    """Bộ não không có dòng `muc_ung_dung` cho ứng dụng đó: mọi lời gọi tới nó bị chặn, không có mức mặc định."""

    TEN = "ChuaNoi"


def dat_tinh_trang(ngan_da_xong, dong_ho: DongHo, *, nguoi_go_tay, co_chu_la, nguoi_tai_may, co_tien, loai_model,
                   la_du_phong, muc_cua_viec=None, dem_dung=None, so_tien=None, tran_goi_nguoi=None, nhom=None,
                   **khong_nhan) -> TinhTrang:
    """Chỗ duy nhất dựng `TinhTrang`. Không có tham số `co_ngan` hay `luc`: truyền vào là TuChoi.

    `co_ngan` là đúng chỉ khi `ngan_da_xong()` trả đúng thật; lỗi hay trả thứ khác thì là sai.
    `luc` lấy từ `dong_ho.luc_nay()`, đúng một lần.
    """
    if khong_nhan:
        raise TuChoi([f"dat_tinh_trang: không nhận {t} từ bên gọi; luc và co_ngan do code đặt" for t in sorted(khong_nhan)])
    try:
        co_ngan = ngan_da_xong() is True
    except Exception:  # đọc không được là sai
        co_ngan = False
    return kiem(TinhTrang(
        luc=dong_ho.luc_nay(), muc_cua_viec=muc_cua_viec, nguoi_go_tay=nguoi_go_tay, co_chu_la=co_chu_la,
        nguoi_tai_may=nguoi_tai_may, co_ngan=co_ngan, dem_dung=dem_dung, co_tien=co_tien, so_tien=so_tien,
        tran_goi_nguoi=tran_goi_nguoi, loai_model=loai_model, la_du_phong=la_du_phong, nhom=nhom))


def ten_sach(chu) -> str | None:
    """Tên đã bỏ khoảng trắng thừa khi chỉ gồm chữ cái và dấu cách, dài nhiều nhất 40 chữ; còn lại trả trống."""
    if type(chu) is not str or any(not (c.isalpha() or c == " ") for c in chu):
        return None
    ten = " ".join(chu.split())
    return ten if 0 < len(ten) <= 40 else None


def _dung_kieu(gt, kieu, ten: str):
    if type(gt) is not kieu:
        raise TuChoi(f"{ten}: sai kiểu, cần {kieu.TEN}")
    return kiem(gt)


def khuon_con_hieu_luc(khuon: Khuon, tinh_trang: TinhTrang) -> tuple[bool, tuple[str, ...]]:
    """Khuôn còn hiệu lực không, kèm điều còn thiếu. Giờ hiện tại lấy ở `tinh_trang.luc`.
    Khuôn có `luc_bo` là hết hiệu lực, không xét gì thêm (bản sửa 4): khuôn đã bỏ không còn là khuôn đã duyệt."""
    _dung_kieu(khuon, Khuon, "khuon")
    _dung_kieu(tinh_trang, TinhTrang, "tinh_trang")
    if khuon.luc_bo is not None:
        return (False, ("luc_bo: khuôn đã bỏ, muốn chạy lại phải duyệt một khuôn mới",))
    thieu = []
    if khuon.het_han is not None and tinh_trang.luc >= khuon.het_han:
        thieu.append("het_han: khuôn đã tới hoặc quá hạn")
    for o in khuon.o_trong or ():
        if o.kieu == "chu_tu_do":
            thieu.append(f"o_trong: ô {o.ten} kiểu chu_tu_do luôn ra thẻ")
    if tinh_trang.co_tien != "khong_co":
        thieu.extend(f"{t}: việc có tiền mà khuôn thiếu ô này" for t in _BA_TRAN + ("het_han",)
                     if getattr(khuon, t) is None)
    return (not thieu, tuple(thieu))


def dem_dung_du(dong: DemDung) -> bool:
    """Dòng đếm đã đủ chưa. Khuôn có can 0, bac_model, shop_moi: đủ số là đủ. Khuôn còn lại, don, lich: đủ số
    và có người bấm."""
    _dung_kieu(dong, DemDung, "dong")
    if dong.da_dung < dong.can:
        return False
    if dong.cua_gi in ("bac_model", "shop_moi") or (dong.cua_gi == "khuon" and dong.can == 0):
        return True
    return dong.nguoi_bam is not None


def muc_cua_ung_dung(cac_dong, bo_nao: str, ket_noi: str, chu_tai_khoan: str | None):
    """Dòng `muc_ung_dung` của một ứng dụng ở một bộ não, hoặc `ChuaNoi`. `chu_tai_khoan` trống: lấy dòng duy nhất
    của kết nối đó; có hơn một dòng thì bên gọi phải nêu chủ, không thì TuChoi."""
    hop = [_dung_kieu(d, MucUngDung, "cac_dong") for d in cac_dong]
    hop = [d for d in hop if d.bo_nao == bo_nao and d.ket_noi == ket_noi
           and (chu_tai_khoan is None or d.chu_tai_khoan == chu_tai_khoan)]
    if not hop:
        return ChuaNoi()
    if len(hop) > 1:
        raise TuChoi(f"muc_cua_ung_dung: {ket_noi} có hơn một dòng, phải nêu đúng một chủ tài khoản")
    return hop[0]


class CuaQuyen(Protocol):
    """Giao diện của M2. Bản giả (lát 1.5) và bản thật cùng theo."""

    def kiem_quyen(self, nguoi: "m1.NguCanhNguoi", cong_cu: str, tham_so: object, y_dinh: YDinh, viec: str | None,
                   tinh_trang: TinhTrang) -> QuyetDinh:
        """`viec` trống chỉ khi người tự bấm trên màn hình, không qua lượt model nào. Công cụ có dòng tien mà
        `co_tien` là khong_co: từ chối. `co_tien` là khong_doc_duoc thì mọi ô ra thẻ đều phải gõ mã."""
        ...


KIEU = (MucUngDung, OTrong, KhoangSo, PhamViKhuon, Khuon, DemDung, DuongRaMang, DoiTuongLuat, BanDo, PhamViLuat,
        LuatRieng, DaDocBanDo, ChoPhepToiHetViec, CongTac, MucTien, DungKhan, YDinh, TinhTrang, QuyetDinh, ChuaNoi)
