"""Hợp đồng M5, Ngữ cảnh và trí nhớ: khối Kiểu của M5 ở mục 6 trang Nền kỹ thuật (bản sửa thiết kế số 3 và số 4).

Kho `so.sqlite` của bộ não; `tri_nho` có `cua_ai` loại nguoi nằm ở `rieng\\<nguoi>\\so.sqlite` (`kho_tri_nho`);
`chu_them` ở `he_thong.sqlite`. `hoi_thoai` và `tin` là nhà duy nhất của sổ chat: `tin_goc`, dấu gõ tay và quyền
xem chat đều đọc từ đây. Bảng `tri_nho` là gốc; tệp `.md` của trí nhớ chung do máy sinh ra.

Nhãn khối: `luat` chỉ `khoi_luat` gắn được, và chỉ cho dòng dang_dung của `ban_luu`; không hàm công khai nào nhận
nhãn `luat` từ bên gọi. `loi_nguoi` chỉ cho phần người đó tự gõ hay nói; đoạn trích, tin chuyển tiếp, tệp kèm là
chu_la. `loi_zero` gồm câu trả lời cũ, bản tóm sau khi nén, góp ý của chuyên gia. Kết quả công cụ: ô số, mã, ngày,
và tên qua được `ten_sach` là tai_lieu; ô chữ tự do do người khác gõ là chu_la.

Kho kiểm lúc ghi, hợp đồng chỉ khai: tin mà khối loi_nguoi trỏ tới phải có `nhan_nguon` là loi_nguoi; `tin_goc` của
trí nhớ là tin loi_nguoi của người thật, và điều nhớ phải nằm trong phần người đó tự nói; tệp còn cờ nguồn lạ thì
không làm nguồn chuẩn được; đoạn chữ ngoài danh sách `chu_them` là lỗi; tệp đính kèm sau khi giải hết liên kết vẫn
nằm trong bộ não đó. Code chèn dòng báo là AI ở tin đầu, khi tin cuối của cuộc chat đã cách hơn 24 giờ, và khi
`nguoi_giu` từ có người về trống (câu 201). `trich_dan` chỉ code điền, từ `lan_goi` của công cụ đọc tài liệu, tìm
trí nhớ và từ khối tai_lieu, tri_nho đã nạp vào ngữ cảnh của lượt đó; nguồn model nêu mà lượt chưa đọc thì không
thành trích dẫn và tin mang cờ `co_nguon_chua_doc`. `van_tay_da_gui` tính từ yêu cầu thật, sau khi bỏ `chu_them`;
khác `van_tay` là lỗi của lượt (dòng vẫn ghi được, để còn thấy lỗi; lát bộ nối báo).

Bản sửa 4: khối cuối cùng của `ngu_canh.khoi` là khối mục tiêu, khối việc đang dở nếu có thì đứng ngay trước nó; hợp
đồng nhận ra hai khối bằng vị trí và loại nguồn. Tiền tố `chuyen_gia_` của `Ai` do `chung.Ai` kiểm, không kiểm lặp ở
đây. Sự kiện webhook, thư, trang web, tệp không thành `tin`: chúng vào bằng `canh`, `lan_goi`, tệp, nên
`tin.nguoi_gui` không có loại cho nguồn ngoài. `hoi_thoai.chu` của nhom, phong_team để ngỏ tới lát 8.3, 11.6.

Hồ sơ khách và Dự án chưa có bảng: ở đây chỉ có kiểu mã `ma[khach]`, `ma[du_an]` theo luật tiền tố.
"""

import re
from dataclasses import dataclass
from types import MappingProxyType
from typing import Protocol

from loi.hop_dong.chung import (LOAI_MODEL, Ai, BanGhi, Chu, Chu0, ConTro, DinhKem0, DungSai, GiaTri, Gio, Khoang,
                                Model, So, Ten, TuChoi, VanTay, chon, ds, ds1, kiem, kieu_ai, loi_cua, ma, ma_dung,
                                van_tay_cua)
from loi.hop_dong.cua import CUA
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m7_kiem import BanLuu

BAN = 1

NHAN_KHOI = ("luat", "loi_nguoi", "tri_nho", "tai_lieu", "loi_zero", "chu_la")
NHAN_NGUON = ("loi_nguoi", "loi_zero", "tai_lieu", "chu_la")
# Loại con trỏ mà `Khoi.nguon` nhận, theo nhãn.
NGUON_CUA_NHAN = MappingProxyType({
    "luat": ("ban_luu",), "loi_nguoi": ("tin",), "loi_zero": ("tin", "tep", "lan_goi", "muc_viec", "viec"),
    "chu_la": ("tin", "tep", "lan_goi"), "tri_nho": ("tri_nho",), "tai_lieu": ("tep", "lan_goi")})
TRUONG_VAN_TAY_NGU_CANH = ("khoi", "ngay_gio", "ban_hien_chuong", "ban_cong_cu", "ban_model")
PHAN_HIEN_CHUONG = ("vai_tro", "muc_tieu_that", "pham_vi", "chuyen_cho_ai", "thu_tu_uu_tien", "khi_mo_ho",
                    "nguon_su_that", "xong_khi", "bao_cao")
CHUA_DO = "chua_do"  # van_tay_da_gui khi không lấy được yêu cầu thật
CUA_ZALO = ("zalo_bot", "zalo_oa", "zalo_ca_nhan")  # ba cửa Zalo: hội thoại ở đó được mang nick
LOAI_CAN_CHU = ("chat", "phong_chuyen_gia", "goi_thoai")  # bắt buộc chu; nhom, phong_team để ngỏ; khach thì trống
NGUON_KHOI_CUOI = ("tin", "viec")  # nguồn của khối mục tiêu: tin của lượt, hoặc viec khi lượt không có tin
_KHONG_CAT = ("muc_viec", "viec")  # khối việc đang dở và khối mục tiêu của lượt không có tin

_VAN_TAY = re.compile(r"[0-9a-f]{64}")
_MUC_TAI_LIEU = re.compile(r".+#[0-9]+")
_KHONG_PHAI_NGUOI = ("zero", "chuyen_gia")


def _cap(b, a: str, c: str) -> list[str]:
    return [f"{a}, {c}: có cả hai hoặc không có"] if (getattr(b, a) is None) != (getattr(b, c) is None) else []


@dataclass(frozen=True, kw_only=True)
class _BangBoNao(BanGhi):
    CO_CHE = "M5"
    BAN = BAN
    KHO = "bo_nao"


@dataclass(frozen=True, kw_only=True)
class HoiThoai(_BangBoNao):
    TEN = "hoi_thoai"

    loai: chon("chat", "nhom", "phong_chuyen_gia", "phong_team", "khach", "goi_thoai")
    chu: ma("nguoi") | None = None  # trống với khach; bắt buộc theo `LOAI_CAN_CHU`; nhom, phong_team để ngỏ
    nguoi_tham_gia: ds(kieu_ai("nguoi", "khach", "chuyen_gia"))
    kenh: chon(CUA)  # cửa mà hội thoại mở ra
    nick: Ten | None = None  # tên kết nối kênh nhận tin (nick Zalo, OA, trang); chỉ khi loại khach hoặc cửa Zalo
    khach: ma("khach") | None = None  # bắt buộc với loại khach, phải trống với loại khác
    chuyen_gia: Chu | None = None  # mã đối tượng chuyên gia của ban_luu
    du_an: ma("du_an") | None = None
    ghim_model: Model | None = None
    luc_cuoi: Gio
    nguoi_giu: ma("nguoi") | None = None  # chỉ với loại khach: nhân viên đang nhận cuộc chat; trống là bot trả lời
    luc_bao_ai: Gio | None = None  # lần cuối code chèn dòng báo là AI

    def luat(self):
        loi, la_khach = [], self.loai == "khach"
        if la_khach and self.khach is None:
            loi.append("khach: bắt buộc với hội thoại loại khach")
        if not la_khach and self.khach is not None:
            loi.append("khach: phải trống với hội thoại không phải loại khach")
        if la_khach and self.chu is not None:
            loi.append("chu: phải trống với hội thoại khách")
        if self.loai in LOAI_CAN_CHU and self.chu is None:
            loi.append(f"chu: bắt buộc với hội thoại loại {', '.join(LOAI_CAN_CHU)}")
        if not la_khach and self.nguoi_giu is not None:
            loi.append("nguoi_giu: chỉ với hội thoại loại khach")
        if self.nick is not None and not la_khach and self.kenh not in CUA_ZALO:
            loi.append(f"nick: chỉ được có khi loai là khach hoặc kenh là {', '.join(CUA_ZALO)}")
        if self.chuyen_gia is not None and not ma_dung(self.chuyen_gia, "chuyen_gia"):
            loi.append("chuyen_gia: phải là mã chuyen_gia_ và 26 chữ ULID")
        return loi


@dataclass(frozen=True, kw_only=True)
class TrichDan(GiaTri):
    """Trích dẫn: chỉ code điền, trỏ tới lời gọi hay khối mà lượt đó đã đọc. Model không ghi được."""

    TEN = "TrichDan"

    loai: chon("tai_lieu", "tri_nho")
    ma: Chu  # tai_lieu: <đường dẫn>#<số mục>. tri_nho: ma[tri_nho]
    lan_goi: ma("lan_goi") | None = None  # lan_goi, khoi: đúng một trong hai
    khoi: VanTay | None = None  # vân tay của khối đã nạp vào ngữ cảnh lượt đó

    def luat(self):
        loi = []
        if (self.lan_goi is None) == (self.khoi is None):
            loi.append("lan_goi, khoi: phải có đúng một trong hai, trích dẫn chỉ code điền từ thứ lượt đã đọc")
        if self.loai == "tai_lieu" and not _MUC_TAI_LIEU.fullmatch(self.ma):
            loi.append("ma: trích dẫn tai_lieu phải là <đường dẫn>#<số mục>")
        if self.loai == "tri_nho" and not ma_dung(self.ma, "tri_nho"):
            loi.append("ma: trích dẫn tri_nho phải là mã tri_nho_ và 26 chữ ULID")
        return loi


@dataclass(frozen=True, kw_only=True)
class Tin(_BangBoNao):
    TEN = "tin"

    hoi_thoai: ma("hoi_thoai")
    nguoi_gui: kieu_ai("nguoi", "khach", "zero", "chuyen_gia")
    cua: chon(CUA)
    nguoi_go_tay: DungSai  # cửa vào đóng dấu
    nhan_nguon: chon(NHAN_NGUON)  # loi_nguoi chỉ khi nguoi_go_tay đúng; tin của zero, chuyen_gia là loi_zero
    noi_dung: Chu0  # rỗng chỉ khi có dinh_kem
    dinh_kem: DinhKem0  # bắt buộc, được rỗng; phần tử qua phép kiểm "Tệp đính kèm" của chung.py, không luật riêng ở đây
    viec: ma("viec") | None = None
    loai_model: chon(LOAI_MODEL) | None = None  # bắt buộc khi nguoi_gui là zero, chuyen_gia
    trich_dan: ds1(TrichDan) | None = None  # chỉ code điền
    co_nguon_chua_doc: DungSai  # cờ của tin: model nêu nguồn mà lượt chưa đọc

    def luat(self):
        loi = []
        if self.nhan_nguon == "loi_nguoi" and not self.nguoi_go_tay:
            loi.append("nhan_nguon: loi_nguoi chỉ khi nguoi_go_tay đúng")
        if self.nguoi_gui.loai in _KHONG_PHAI_NGUOI:
            if self.nhan_nguon != "loi_zero":
                loi.append("nhan_nguon: tin có nguoi_gui là zero, chuyen_gia phải là loi_zero")
            if self.loai_model is None:
                loi.append("loai_model: bắt buộc khi nguoi_gui là zero, chuyen_gia")
        if not self.noi_dung.strip() and not self.dinh_kem:
            loi.append("noi_dung: rỗng chỉ khi có dinh_kem")
        if self.nguoi_gui.loai not in _KHONG_PHAI_NGUOI and any(t.ung_dung is not None for t in self.dinh_kem):
            loi.append("dinh_kem: tin của nguoi, khach chỉ mang tệp trong bộ não (dạng một); cửa vào đã lưu tệp vào "
                       "bộ não trước khi ghi tin")
        return loi


@dataclass(frozen=True, kw_only=True)
class NguonLay(GiaTri):
    """(ket_noi và cong_cu) hoặc tep: đúng một nhóm."""

    TEN = "NguonLay"

    ket_noi: Ten | None = None
    cong_cu: Ten | None = None
    tep: Chu | None = None

    def luat(self):
        co = (self.ket_noi is not None, self.cong_cu is not None, self.tep is not None)
        return [] if co in ((True, True, False), (False, False, True)) else [
            "ket_noi, cong_cu, tep: phải có đúng một nhóm, (ket_noi và cong_cu) hoặc tep"]


@dataclass(frozen=True, kw_only=True)
class NguonChuan(_BangBoNao):
    """Hai nguồn lệch nhau thì theo bảng này và nói ra chỗ lệch."""

    TEN = "nguon_chuan"

    loai_thong_tin: chon("gia", "ton", "doanh_thu", "lich_hen", "dich_vu", "chinh_sach", "khach_hang", "don_hang",
                         "chi_phi_quang_cao")  # thêm loại là sửa hằng, không phải đổi tính năng
    lay_tu: NguonLay
    nguoi_chiu: ma("nguoi")
    cap_nhat_bao_lau: Khoang
    bo_nao: ma("bo_nao")
    nguoi_bam: ma("nguoi")


@dataclass(frozen=True, kw_only=True)
class NguonLa(GiaTri):
    TEN = "NguonLa"

    loai: chon("web", "email", "tep", "khach", "webhook", "ai_ngoai", "ung_dung", "tin_chuyen_tiep")
    dinh_danh: Chu  # địa chỉ, mã thư, đường dẫn


@dataclass(frozen=True, kw_only=True)
class TepNguonLa(_BangBoNao):
    """Có dòng chưa gỡ thì đọc tệp đó là đọc chữ lạ."""

    TEN = "tep_nguon_la"

    duong_dan: Chu
    van_tay: VanTay  # vân tay nội dung tệp
    tu_viec: ma("viec")
    nguon: NguonLa
    nguoi_go: ma("nguoi") | None = None
    luc_go: Gio | None = None

    def luat(self):
        return _cap(self, "nguoi_go", "luc_go")


@dataclass(frozen=True, kw_only=True)
class ChuThem(BanGhi):
    """Chữ chương trình của hãng tự thêm, đã đo và ghim; ngoài danh sách là lỗi."""

    TEN = "chu_them"
    CO_CHE = "M5"
    BAN = BAN
    KHO = "he_thong"

    loai_model: chon(LOAI_MODEL)
    ban_chuong_trinh: Chu  # bản chương trình của hãng; khác cột ban chung (số bản hợp đồng)
    doan: Chu
    van_tay: VanTay


@dataclass(frozen=True, kw_only=True)
class Khoi(GiaTri):
    """Một khối của ngữ cảnh. Nhãn luat chỉ dựng bằng `khoi_luat`, từ một dòng `ban_luu` đang ở dang_dung."""

    TEN = "Khoi"

    nhan: chon(NHAN_KHOI)
    bu_diem_yeu: DungSai  # chỉ đúng được khi nhan là luat
    nguon: ConTro  # loại theo nhãn, xem NGUON_CUA_NHAN
    ngay_nguon: Gio | None = None
    noi_dung: Chu
    so_chu: So
    cat_duoc: DungSai

    def luat(self):
        loi = []
        duoc = NGUON_CUA_NHAN[self.nhan]
        if self.nguon.loai not in duoc:
            loi.append(f"nguon: khối nhãn {self.nhan} chỉ nhận con trỏ loại {', '.join(duoc)}")
        if self.bu_diem_yeu and self.nhan != "luat":
            loi.append("bu_diem_yeu: chỉ đúng được khi nhan là luat")
        if self.so_chu != len(self.noi_dung):
            loi.append("so_chu: phải bằng đúng số ký tự của noi_dung, đếm theo điểm mã Unicode, không phải số token")
        if self.cat_duoc and self.nhan == "luat":
            loi.append("cat_duoc: luôn sai với khối luat")
        if self.cat_duoc and self.nguon.loai in _KHONG_CAT:
            loi.append("cat_duoc: khối có nguồn muc_viec (việc đang dở), viec (mục tiêu) không cắt được")
        return loi


def khoi_luat(ban_luu: BanLuu) -> Khoi:
    """Chỗ duy nhất gắn được nhãn luat: đọc một dòng `ban_luu` đúng hợp đồng, đang ở dang_dung."""
    if type(ban_luu) is not BanLuu:
        raise TuChoi("khoi_luat: nhãn luat chỉ gắn được từ một dòng ban_luu")
    kiem(ban_luu)
    if ban_luu.trang_thai != "dang_dung":
        raise TuChoi(f"khoi_luat: bản lưu đang ở {ban_luu.trang_thai}, nhãn luat chỉ cho dòng dang_dung")
    return kiem(Khoi(nhan="luat", bu_diem_yeu=ban_luu.bu_diem_yeu,
                     nguon=ConTro(loai="ban_luu", ma=ban_luu.ma, van_tay=ban_luu.van_tay),
                     ngay_nguon=ban_luu.luc_tao, noi_dung=ban_luu.noi_dung, so_chu=len(ban_luu.noi_dung),
                     cat_duoc=False))


def dung_khoi(nhan: str, nguon: ConTro, noi_dung: str, *, cat_duoc: bool, ngay_nguon: int | None = None) -> Khoi:
    """Dựng khối của mọi nhãn khác luat. Bên gọi đưa nhãn luat thì từ chối."""
    if nhan == "luat":
        raise TuChoi("dung_khoi: bên gọi không gắn được nhãn luat, chỉ khoi_luat đọc ban_luu gắn được")
    so_chu = len(noi_dung) if type(noi_dung) is str else 0
    return kiem(Khoi(nhan=nhan, bu_diem_yeu=False, nguon=nguon, ngay_nguon=ngay_nguon, noi_dung=noi_dung,
                     so_chu=so_chu, cat_duoc=cat_duoc))


def van_tay_ngu_canh(ngu_canh) -> str:
    """Cùng đầu vào thì cùng vân tay: tính trên khoi, ngay_gio, ban_hien_chuong, ban_cong_cu, ban_model."""
    return van_tay_cua({t: getattr(ngu_canh, t) for t in TRUONG_VAN_TAY_NGU_CANH})


@dataclass(frozen=True, kw_only=True)
class NguCanh(_BangBoNao):
    TEN = "ngu_canh"

    viec: ma("viec")
    buoc: So  # cùng bộ đếm với buoc.thu_tu
    khoi: ds1(Khoi)  # khối cuối là khối mục tiêu; khối việc đang dở (nguồn muc_viec), nếu có, đứng ngay trước nó
    ngay_gio: Gio
    ban_hien_chuong: So
    ban_cong_cu: So
    ban_model: Chu
    van_tay: VanTay
    van_tay_da_gui: Chu  # một van_tay, hoặc đúng chữ chua_do

    def luat(self):
        loi, cuoi = [], self.khoi[-1]
        if cuoi.nhan == "luat" or cuoi.cat_duoc or cuoi.nguon.loai not in NGUON_KHOI_CUOI:
            loi.append("khoi: khối cuối phải là khối mục tiêu: khác nhãn luat, cat_duoc sai, nguon là tin hoặc viec")
        elif cuoi.nguon.loai == "viec" and cuoi.nguon.ma != self.viec:
            loi.append("khoi: khối mục tiêu có nguon loại viec phải trỏ tới chính viec của ngữ cảnh")
        for i, k in enumerate(self.khoi[:-1]):
            if k.nguon.loai == "viec":
                loi.append(f"khoi[{i}]: con trỏ loại viec chỉ được ở khối cuối")
            if k.nguon.loai == "muc_viec" and i != len(self.khoi) - 2:
                loi.append(f"khoi[{i}]: khối có nguồn muc_viec chỉ được đứng ngay trước khối cuối")
        if self.van_tay != van_tay_ngu_canh(self):
            loi.append("van_tay: không khớp vân tay tính trên khoi, ngay_gio và ba số bản")
        if self.van_tay_da_gui != CHUA_DO and not _VAN_TAY.fullmatch(self.van_tay_da_gui):
            loi.append("van_tay_da_gui: phải là một vân tay, hoặc đúng chữ chua_do")
        return loi


@dataclass(frozen=True, kw_only=True)
class CongTacHoc(_BangBoNao):
    TEN = "cong_tac_hoc"

    bo_nao: ma("bo_nao")
    loai: chon("tri_nho", "wiki", "ky_nang", "vai_chuyen_gia", "quy_trinh", "goi_y_viec")
    bat: DungSai


@dataclass(frozen=True, kw_only=True)
class HienChuong(GiaTri):
    """Không phải bảng: kiểu đọc `noi_dung` của `ban_luu` loại hien_chuong. Dùng chung cho Zero, chuyên gia, bot khách.

    Tám phần của thiết kế (M5, C1) ghi thành chín trường dưới `cua_ai`, vì phần "phạm vi và chuyển cho ai" là hai trường
    `pham_vi`, `chuyen_cho_ai`. Bản sửa 4: chín trường được rỗng để bản còn dở lưu được ở cho_bai; đủ hay chưa do
    `du_phan` xét, không do kiểu; `ban_luu` ở dang_dung thì `du_phan` phải đủ (luật ở `m7_kiem.BanLuu`)."""

    TEN = "HienChuong"

    cua_ai: chon("zero", "chuyen_gia", "bot_khach")
    vai_tro: Chu0
    muc_tieu_that: Chu0
    pham_vi: Chu0
    chuyen_cho_ai: Chu0
    thu_tu_uu_tien: ds(Chu)
    khi_mo_ho: Chu0
    nguon_su_that: ds(Chu)
    xong_khi: ds(Chu)
    bao_cao: Chu0


def _phan_trong(gt) -> bool:
    if isinstance(gt, (tuple, list)):
        return not gt or any(_phan_trong(x) for x in gt)
    return type(gt) is not str or not gt.strip()


def du_phan(hien_chuong: HienChuong) -> tuple[bool, tuple[str, ...]]:
    """Đủ hay chưa, và tên trường còn thiếu (rỗng) trong chín trường của tám phần. Một hàm cho cả Zero, chuyên gia, bot
    khách; thiếu một phần thì không bật được: bản còn thiếu vẫn lưu được ở cho_bai, chỉ không sang dang_dung được."""
    if type(hien_chuong) is not HienChuong:
        raise TuChoi("du_phan: cần một HienChuong")
    thieu = tuple(p for p in PHAN_HIEN_CHUONG if _phan_trong(getattr(hien_chuong, p)))
    return (not thieu, thieu)


@dataclass(frozen=True, kw_only=True)
class TriNho(BanGhi):
    """Kiểu dữ liệu không cho tạo bản ghi thiếu `tin_goc`. Kho theo `cua_ai`: xem `kho_tri_nho`."""

    TEN = "tri_nho"
    CO_CHE = "M5"
    BAN = BAN

    chu_de: Chu
    noi_dung: Chu
    cua_ai: kieu_ai("nguoi", "ca_bo_nao", "chuyen_gia", "team", "du_an")
    tin_goc: ma("tin")  # tin loi_nguoi của người thật; với điều mang từ Javis cũ là chính lần anh tích
    cau_goc: Chu | None = None  # chép khi tin gốc sắp bị xoá
    nguoi_noi: ma("nguoi")
    luc_hoan_tac: Gio | None = None
    thay_cho: ma("tri_nho") | None = None

    def luat(self):
        loi = []
        if self.thay_cho is not None and self.thay_cho == self.ma:
            loi.append("thay_cho: không thay cho chính nó")
        return loi


def kho_tri_nho(tri_nho: TriNho) -> str:
    """Trí nhớ của một người nằm ở kho riêng của người đó; còn lại ở kho của bộ não."""
    return "rieng" if tri_nho.cua_ai.loai == "nguoi" else "bo_nao"


@dataclass(frozen=True, kw_only=True)
class KhongTimThay(GiaTri):
    """`tim` không thấy gì: nói rõ là không thấy, không trả danh sách rỗng."""

    TEN = "KhongTimThay"


def kiem_phan_he_thong(cac_khoi: tuple[Khoi, ...]) -> tuple[Khoi, ...]:
    """Phần hệ thống chỉ nhận khối nhãn luat; khối khác rơi vào là từ chối."""
    la = [k.nhan if isinstance(k, Khoi) else type(k).__name__ for k in cac_khoi
          if not isinstance(k, Khoi) or k.nhan != "luat" or loi_cua(k)]
    if la:
        raise TuChoi(f"chia_cho: phần hệ thống chỉ nhận khối luat, không nhận {', '.join(la)}")
    return tuple(cac_khoi)


def chia_khoi(ngu_canh: NguCanh) -> tuple[tuple[Khoi, ...], tuple[Khoi, ...]]:
    """Phép chia mà mọi `chia_cho` dùng: (khối luat cho phần hệ thống, khối còn lại cho phần tin, giữ thứ tự nên
    mục tiêu vẫn ở cuối)."""
    if type(ngu_canh) is not NguCanh:
        raise TuChoi("chia_cho: cần một ngu_canh")
    kiem(ngu_canh)
    he_thong = tuple(k for k in ngu_canh.khoi if k.nhan == "luat")
    return kiem_phan_he_thong(he_thong), tuple(k for k in ngu_canh.khoi if k.nhan != "luat")


class BanNguCanh(Protocol):
    """Giao diện của M5. `du_phan` là hàm thuần ở trên."""

    def dung_ngu_canh(self, nguoi: NguCanhNguoi, viec: str, buoc: int, cau_hoi: str | None, luc: int) -> NguCanh:
        """`buoc`: số bước Sổ việc đang ở, bên gọi truyền vào; M5 không tự đếm."""
        ...

    def chia_cho(self, ngu_canh: NguCanh) -> tuple[str, str]:
        """(he_thong, tin). Phần hệ thống chỉ nhận khối luat (`chia_khoi`), khối khác rơi vào là TuChoi; mục tiêu
        luôn ở cuối phần tin."""
        ...

    def nho(self, nguoi: NguCanhNguoi, chu_de: str, noi_dung: str, cua_ai: Ai, tin_goc: str, luc: int) -> TriNho:
        ...

    def hoan_tac(self, nguoi: NguCanhNguoi, tri_nho: str, luc: int) -> TriNho:
        ...

    def tim(self, nguoi: NguCanhNguoi, cau: str) -> tuple[TriNho, ...] | KhongTimThay:
        ...


KIEU = (HoiThoai, Tin, TrichDan, NguonChuan, NguonLay, TepNguonLa, NguonLa, ChuThem, Khoi, NguCanh, CongTacHoc,
        HienChuong, TriNho, KhongTimThay)
