"""Hợp đồng M4 Sổ việc (`so.sqlite` của bộ não): khối Kiểu của M4 ở mục 6 trang Nền kỹ thuật, bản sửa thiết kế số 3 và số 4.

Bốn bảng ngăn riêng (`viec_cua_toi`, `lich_hen`, `thoi_quen`, `ngay_cua_toi`) ở `rieng\\<nguoi>\\so.sqlite`, giờ nhắc
dùng đồng hồ của Sổ việc. Không có bảng mục tiêu riêng: mục tiêu là một `viec`. `canh` là một cơ chế cho mọi kiểu
canh. Hẹn báo lại khách dùng `viec.hoi_thoai`. Hai cột `loc`, `vi_sao_loc` chỉ có ở `goi_y`.

Việc của lượt trò chuyện: mỗi lượt trò chuyện cũng là một dòng `viec` có `loai_viec` là chat, tra_loi_khach hay
goi_thoai, chỉ để `lan_chay`, `buoc`, `ngu_canh`, `lan_goi`, `the` của lượt có chỗ ghi. Hợp đồng ép: bắt buộc
`hoi_thoai`, `khoi_dong` là ngay. Phần còn lại là hành vi của Sổ việc ở Phần 3: mỗi lượt một dòng, dòng có đúng một
`muc_viec`; `nguoi_giao` của tra_loi_khach là zero; `muc`, `muc_de_nghi` là toan_quyen; `ranh_gioi`, `ngan_sach` do
code điền, không nới không siết so với Cửa quyền; nhãn có chữ lạ không tính lại từ đầu ở mỗi lượt; ba loại này không
tính là việc ở `tinh_hinh_viec`, công tắc, mốc 50 việc, `bac_model`.

Ràng buộc trong kho (không kiểm được ở hợp đồng): việc sang xong chỉ khi mọi mục có `bang_chung` trỏ tới thứ có thật
của đúng việc này, vân tay khớp, và `phieu_kiem` của việc đạt; `bac_model` mỗi việc nền nhiều nhất một dòng.
"""

import dataclasses
import re
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Protocol

from loi.hop_dong.chung import (LOAI_MODEL, LOAI_VIEC, MUC, Ai, BanGhi, BangChung, Chu, ConTro, DongHo, DungSai, GiaTri,
                                Gio, Khoang, Lich, So, Ten, ThamSo, Tien, VanTay, chon, ds, ds1, kieu_ai,
                                kieu_bang_chung, kieu_con_tro, ma, van_tay_cua)
from loi.hop_dong.m1_nguoi import NguCanhNguoi

if TYPE_CHECKING:  # chỉ cho bộ soát kiểu: lúc chạy tệp này không nhập m5, m6 (m7 đang nhập m4, m5 bên trong hàm)
    from loi.hop_dong.m5_ngu_canh import NguCanh
    from loi.hop_dong.m6_cong_cu import LuotGoi

BAN = 1

# Lý do kết thúc thật của một lượt; mỗi bộ nối đổi lý do của chương trình hãng sang đúng một giá trị, chữ lạ là chua_ro.
LY_DO_KET_THUC = ("xong", "day", "het_ngan_sach", "lap", "nguoi_dung", "qua_dai", "het_luot", "loi", "chua_ro")
HUY_HIEU = ("bay_ngay_sach", "het_qua_han", "nam_muoi_viec", "ba_muoi_ngay_sach")
LOAI_VIEC_TRO_CHUYEN = ("chat", "tra_loi_khach", "goi_thoai")
TRANG_THAI_VIEC = ("cho", "dang_chay", "cho_nguoi", "xong", "hong", "da_dung")
TRANG_THAI_MUC = ("cho", "dang_lam", "xong", "hong", "cho_nguoi")
KET_QUA_LAN_CHAY = ("co", "khong_co_gi", "hong", "dung")
LOAI_BUOC = ("model", "cong_cu", "kiem", "the")
TRUONG_VAN_TAY_GOI_Y = ("nguon", "cua_ai", "noi_dung")
# Lý do kết thúc ra kết quả được nhận: dừng vì quá dài, hết lượt, lỗi, lặp là hong dù dòng cuối ghi thành công.
_KET_QUA_THEO_LY_DO = {
    "xong": ("co", "khong_co_gi"), "day": ("dung",), "het_ngan_sach": ("dung",), "nguoi_dung": ("dung",),
    "lap": ("hong",), "qua_dai": ("hong",), "het_luot": ("hong",), "loi": ("hong",), "chua_ro": ("hong",)}
_VAO = {"model": ("ngu_canh",), "cong_cu": ("lan_goi",), "kiem": ("muc_viec", "tep", "lan_goi"),
        "the": ("lan_goi", "muc_viec")}
_RA = {"model": ("tin", "lan_goi"), "cong_cu": ("lan_goi", "tep"), "kiem": ("phieu_kiem",), "the": ("the",)}
_BANG_CHUNG_GOI_Y = {"muc_tieu_team": "lan_goi", "phieu_loi": "phieu_loi", "doc_lai_chat": "tin"}
_LICH_LAP = ("ngay", "tuan", "thang", "nam")
_VIEC_DANG_LAM = ("cho", "dang_chay", "cho_nguoi")
_NGAY = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_SO_VIEC_TU_DAT = ("ma", "luc_tao", "ban", "trang_thai", "buoc_ke", "phieu_kiem")


@dataclass(frozen=True, kw_only=True)
class _BangBoNao(BanGhi):
    CO_CHE = "M4"
    BAN = BAN
    KHO = "bo_nao"


@dataclass(frozen=True, kw_only=True)
class _BangRieng(BanGhi):
    CO_CHE = "M4"
    BAN = BAN
    KHO = "rieng"


@dataclass(frozen=True, kw_only=True)
class TieuChi(GiaTri):
    TEN = "TieuChi"

    noi_dung: Chu
    ai_viet: chon("nguoi", "zero")  # không bao giờ lấy từ chữ lạ


@dataclass(frozen=True, kw_only=True)
class RanhGioi(GiaTri):
    """Ba danh sách, bắt buộc với mọi việc. Zero điền lúc tạo, người sửa được."""

    TEN = "RanhGioi"

    cong_cu: ds(Ten)
    ung_dung: ds(Ten)
    thu_muc: ds(Chu)
    giai_thich: Chu  # chỉ để kèm, code không so


@dataclass(frozen=True, kw_only=True)
class NganSach(GiaTri):
    TEN = "NganSach"

    buoc: So
    giay: So
    tien: Tien
    muc_day: So  # phần trăm, 1 tới 100

    def luat(self):
        return [] if 1 <= self.muc_day <= 100 else ["muc_day: phần trăm, 1 tới 100"]


def _luat_yeu_cau_viec(v) -> list[str]:
    """Luật chung cho `viec` và `YeuCauViec`."""
    loi, theo_gio = [], v.khoi_dong in ("gio", "lap")
    if theo_gio and v.lich is None:
        loi.append("lich: bắt buộc với khoi_dong là gio, lap")
    if theo_gio and v.khi_lo_gio is None:
        loi.append("khi_lo_gio: bắt buộc với khoi_dong là gio, lap")
    if not theo_gio and v.lich is not None:
        loi.append("lich: phải trống với khoi_dong là ngay, su_kien")
    if not theo_gio and v.khi_lo_gio is not None:
        loi.append("khi_lo_gio: phải trống với khoi_dong là ngay, su_kien")
    if theo_gio and v.lich is not None and (v.lich.kieu == "mot_lan") != (v.khoi_dong == "gio"):
        loi.append("lich: với gio thì lịch kiểu mot_lan, với lap thì kiểu khác mot_lan")
    if v.viec_me is not None and v.do_dai_tra_ve is None:
        loi.append("do_dai_tra_ve: bắt buộc khi có viec_me")
    if v.vong_them > 2:
        loi.append("vong_them: từ 0 tới 2")
    if v.loai_viec in LOAI_VIEC_TRO_CHUYEN:
        if v.hoi_thoai is None:
            loi.append("hoi_thoai: bắt buộc với việc của lượt trò chuyện")
        if v.khoi_dong != "ngay":
            loi.append("khoi_dong: việc của lượt trò chuyện có khoi_dong là ngay")
    return loi


@dataclass(frozen=True, kw_only=True)
class Viec(_BangBoNao):
    """Một việc. /goal, mục tiêu dài của chuyên gia, mục tiêu phòng ban đều là một `viec`."""

    TEN = "viec"

    muc_tieu: Chu
    xong_khi: ds1(TieuChi)  # bắt buộc với mọi việc; việc phụ thì việc mẹ viết
    nguoi_giao: kieu_ai("nguoi", "zero")
    nguoi_lam: kieu_ai("zero", "chuyen_gia", "nguoi")
    khoi_dong: chon("ngay", "gio", "lap", "su_kien")
    lich: Lich | None = None  # bắt buộc với gio (kiểu mot_lan) và lap (kiểu khác); trống với ngay, su_kien
    khi_lo_gio: chon("bu", "bo", "hoi") | None = None  # bắt buộc với gio, lap
    khuon: ma("khuon") | None = None
    viec_me: ma("viec") | None = None
    hoi_thoai: ma("hoi_thoai") | None = None  # việc sinh ra từ cuộc chat nào; hẹn báo lại khách dùng cột này
    ranh_gioi: RanhGioi
    do_dai_tra_ve: So | None = None  # số chữ; bắt buộc khi có viec_me
    trang_thai: chon(TRANG_THAI_VIEC)
    ngan_sach: NganSach
    muc: chon(MUC)
    muc_de_nghi: chon(MUC)
    muc_vi_sao: Chu
    co_chu_la: DungSai
    buoc_ke: ma("muc_viec") | None = None  # mục phải làm kế tiếp; trống khi việc đã xong, hỏng hay đã dừng
    loai_viec: chon(LOAI_VIEC)
    phieu_kiem: ma("phieu_kiem") | None = None
    vong_them: So  # 0 tới 2: số vòng được thêm bước sau khi kiểm chưa đạt

    def luat(self):
        loi = _luat_yeu_cau_viec(self)
        if (self.trang_thai in _VIEC_DANG_LAM) != (self.buoc_ke is not None):
            loi.append("buoc_ke: bắt buộc khi trang_thai là cho, dang_chay, cho_nguoi; trống khi đã xong, hỏng, đã dừng")
        return loi


@dataclass(frozen=True, kw_only=True)
class MucViec(_BangBoNao):
    TEN = "muc_viec"

    viec: ma("viec")
    thu_tu: So
    noi_dung: Chu
    trang_thai: chon(TRANG_THAI_MUC)
    bang_chung: kieu_bang_chung("lan_goi", "tep", "phieu_kiem") | None = None  # bắt buộc khi xong; của đúng việc này
    doi_tuong: kieu_con_tro("tin", "lan_goi", "phieu_kiem") | None = None  # món soát mẫu được bốc; trống với mục thường

    def luat(self):
        if self.trang_thai == "xong" and self.bang_chung is None:
            return ["bang_chung: mục sang xong phải có bằng chứng"]
        return []


@dataclass(frozen=True, kw_only=True)
class LanChay(_BangBoNao):
    TEN = "lan_chay"

    viec: ma("viec")
    luc_bat: Gio
    luc_het: Gio | None = None
    ket_qua: chon(KET_QUA_LAN_CHAY) | None = None  # ket_qua, ly_do_ket_thuc: có khi và chỉ khi có luc_het
    loai_model: chon(LOAI_MODEL)
    tien: Tien  # đã tiêu tới lúc ghi
    loi: Chu | None = None
    muc_day_cuoi: So  # phần trăm, 0 tới 100
    dong_vi_day: DungSai  # đúng khi và chỉ khi lý do là day
    ly_do_ket_thuc: chon(LY_DO_KET_THUC) | None = None

    def luat(self):
        loi, da_het = [], self.luc_het is not None
        if (self.ket_qua is not None) != da_het or (self.ly_do_ket_thuc is not None) != da_het:
            loi.append("ket_qua, ly_do_ket_thuc: có khi và chỉ khi có luc_het")
        elif da_het and self.ket_qua not in _KET_QUA_THEO_LY_DO[self.ly_do_ket_thuc]:
            loi.append(f"ket_qua: với lý do {self.ly_do_ket_thuc} phải là {_KET_QUA_THEO_LY_DO[self.ly_do_ket_thuc]}")
        if self.dong_vi_day != (self.ly_do_ket_thuc == "day"):
            loi.append("dong_vi_day: đúng khi và chỉ khi ly_do_ket_thuc là day")
        if self.muc_day_cuoi > 100:
            loi.append("muc_day_cuoi: phần trăm, 0 tới 100")
        return loi


@dataclass(frozen=True, kw_only=True)
class Canh(_BangBoNao):
    """Một cơ chế cho mọi kiểu canh và cho phần lấy số trước: code đọc qua Cổng công cụ, có mới thì mới gọi model."""

    TEN = "canh"

    viec: ma("viec")
    nguon: chon("su_kien", "trang_web", "nguon_team", "lay_so")
    ham_doc: Ten  # tên một công cụ cấp R0 trong hồ sơ
    tham_so: ThamSo  # khớp luoc_do_tham_so của công cụ đó
    lan_truoc: Chu | None = None  # vân tay hoặc mốc đã đọc tới; trống ở lần quét đầu
    co_moi: DungSai
    luc_quet: Gio
    loi: Chu | None = None


@dataclass(frozen=True, kw_only=True)
class Buoc(_BangBoNao):
    """Ghi xong bước này mới sang bước kế."""

    TEN = "buoc"

    lan_chay: ma("lan_chay")
    thu_tu: So  # tính trong cả việc, tăng dần qua các lần chạy; cùng bộ đếm với ngan_sach.buoc
    loai: chon(LOAI_BUOC)
    vao: ConTro  # model: ngu_canh. cong_cu: lan_goi. kiem: muc_viec, tep hoặc lan_goi. the: lan_goi hoặc muc_viec
    ra: ds1(ConTro)  # model: tin và các lan_goi. cong_cu: chính lan_goi đó, thêm tep. kiem: phieu_kiem. the: the
    vet: ma("vet")

    def luat(self):
        loi = []
        if self.vao.loai not in _VAO[self.loai]:
            loi.append(f"vao: bước {self.loai} chỉ nhận con trỏ loại {_VAO[self.loai]}")
        if any(r.loai not in _RA[self.loai] for r in self.ra):
            loi.append(f"ra: bước {self.loai} chỉ sinh con trỏ loại {_RA[self.loai]}")
        elif self.loai == "cong_cu" and all((r.loai, r.ma) != ("lan_goi", self.vao.ma) for r in self.ra):
            loi.append("ra: bước cong_cu phải có chính lan_goi ở vao")
        return loi


@dataclass(frozen=True, kw_only=True)
class DongQuyetDinh(_BangBoNao):
    """Bảng `quyet_dinh`. Tên lớp khác để khỏi trùng `QuyetDinh` của M2. Của Zero thì vào ngữ cảnh với nhãn loi_zero."""

    TEN = "quyet_dinh"

    viec: ma("viec")
    noi_dung: Chu
    vi_sao: Chu
    cua_ai: kieu_ai("nguoi", "zero")
    tin_goc: ma("tin") | None = None  # bắt buộc khi cua_ai là nguoi, tin đó là loi_nguoi; trống khi là zero

    def luat(self):
        if (self.cua_ai.loai == "nguoi") != (self.tin_goc is not None):
            return ["tin_goc: bắt buộc khi cua_ai là nguoi, trống khi là zero"]
        return []


def van_tay_goi_y(goi_y) -> str:
    """Vân tay của gợi ý, để không hiện lại: tính trên nguon, cua_ai, noi_dung."""
    return van_tay_cua({t: getattr(goi_y, t) for t in TRUONG_VAN_TAY_GOI_Y})


@dataclass(frozen=True, kw_only=True)
class GoiY(_BangBoNao):
    """Không có đường nào từ `goi_y` sang chạy ngoài một lần bấm của anh hoặc Quản lý."""

    TEN = "goi_y"

    bo_nao: ma("bo_nao")
    cua_ai: ma("nguoi") | None = None  # bắt buộc khi nguon là doc_lai_chat
    nguon: chon("muc_tieu_team", "phieu_loi", "doc_lai_chat")
    noi_dung: Chu
    bang_chung: BangChung  # muc_tieu_team: lan_goi. phieu_loi: phieu_loi. doc_lai_chat: tin loi_nguoi của người đó
    trang_thai: chon("cho", "thanh_viec", "bo")
    loc: chon("dua", "giu")
    vi_sao_loc: Chu
    viec: ma("viec") | None = None  # bắt buộc khi thanh_viec
    van_tay: VanTay

    def luat(self):
        loi = []
        if self.nguon == "doc_lai_chat" and self.cua_ai is None:
            loi.append("cua_ai: bắt buộc khi nguon là doc_lai_chat")
        if self.bang_chung.loai != _BANG_CHUNG_GOI_Y[self.nguon]:
            loi.append(f"bang_chung: gợi ý từ {self.nguon} trỏ tới {_BANG_CHUNG_GOI_Y[self.nguon]}")
        if self.trang_thai == "thanh_viec" and self.viec is None:
            loi.append("viec: bắt buộc khi trang_thai là thanh_viec")
        if self.van_tay != van_tay_goi_y(self):
            loi.append("van_tay: không khớp vân tay tính trên nguon, cua_ai, noi_dung")
        return loi


@dataclass(frozen=True, kw_only=True)
class MucQuyTrinh(GiaTri):
    TEN = "MucQuyTrinh"

    noi_dung: Chu
    tieu_chi: Chu
    nguoi_lam: kieu_ai("zero", "chuyen_gia", "nguoi")


@dataclass(frozen=True, kw_only=True)
class QuyTrinh(GiaTri):
    """Không phải bảng: kiểu đọc noi_dung của `ban_luu` loại quy_trinh. Việc tạo từ đây chép cả bản vào `muc_viec`."""

    TEN = "QuyTrinh"

    ten: Chu
    muc: ds1(MucQuyTrinh)


@dataclass(frozen=True, kw_only=True)
class NhoBac(GiaTri):
    TEN = "NhoBac"

    bac: So  # không thử lại bậc này hay bậc sâu hơn
    ban_model: Chu  # bản của model rẻ ở bậc đã hỏng, ghi lúc hỏng (không phải bản của model chính)


@dataclass(frozen=True, kw_only=True)
class BacModel(_BangBoNao):
    """Xuống bậc model, theo từng việc nền (câu 224). Số lần đạt nằm ở `dem_dung`, `doi_tuong` là mã dòng này, can 10."""

    TEN = "bac_model"

    loai_viec: chon("viec_nen")  # chỉ cho việc nền; loại khác bị từ chối
    viec: ma("viec")  # bắt buộc: mỗi việc nền nhiều nhất một dòng
    bac: So  # 0 là model của bảng loại việc; n là đã xuống n bậc
    san: So  # bậc sâu nhất được xuống; bac không lớn hơn san
    nho_toi: NhoBac | None = None  # bậc đã thử và hỏng

    def luat(self):
        loi = ["bac: không lớn hơn san"] if self.bac > self.san else []
        if self.nho_toi is not None and self.nho_toi.bac == 0:
            loi.append("nho_toi: bac của bậc đã hỏng phải lớn hơn 0")
        return loi


@dataclass(frozen=True, kw_only=True)
class ViecCuaToi(_BangRieng):
    TEN = "viec_cua_toi"

    noi_dung: Chu
    han: Gio | None = None
    lap: Lich | None = None  # kiểu ngay, tuan, thang, nam
    xong_luc: Gio | None = None

    def luat(self):
        return [] if self.lap is None or self.lap.kieu in _LICH_LAP else ["lap: lịch kiểu ngay, tuan, thang, nam"]


@dataclass(frozen=True, kw_only=True)
class LichHen(_BangRieng):
    TEN = "lich_hen"

    noi_dung: Chu
    gio: Gio
    nhac_truoc: Khoang


@dataclass(frozen=True, kw_only=True)
class ThoiQuen(_BangRieng):
    TEN = "thoi_quen"

    ten: Chu
    ngay_nao: Lich  # kiểu ngay, tuan, thang, nam
    chuoi: So

    def luat(self):
        return [] if self.ngay_nao.kieu in _LICH_LAP else ["ngay_nao: lịch kiểu ngay, tuan, thang, nam"]


@dataclass(frozen=True, kw_only=True)
class NgayCuaToi(_BangRieng):
    TEN = "ngay_cua_toi"

    ngay: Chu  # YYYY-MM-DD theo giờ Việt Nam
    sach: DungSai
    so_viec_xong: So
    chuoi: So
    huy_hieu: ds(chon(HUY_HIEU))

    def luat(self):
        khop = _NGAY.fullmatch(self.ngay)
        try:
            date(*(int(x) for x in khop.groups()))
        except (AttributeError, ValueError):
            return ["ngay: phải là một ngày có thật, dạng YYYY-MM-DD"]
        return []


@dataclass(frozen=True, kw_only=True)
class DongTinhHinh(GiaTri):
    """Một dòng của `tinh_hinh_viec`."""

    TEN = "DongTinhHinh"

    viec: ma("viec")
    muc_tieu: Chu
    nguoi_lam: Ai
    trang_thai: chon(TRANG_THAI_VIEC)
    muc_dang_o: ma("muc_viec") | None = None
    cho_ai: kieu_ai("nguoi", "khach") | None = None
    the: ma("the") | None = None
    lan_toi: Gio | None = None


# Đầu vào của `tao_viec`: mọi trường của `viec` trừ những trường Sổ việc tự đặt, thêm một trường `cac_muc` (bản sửa 4
# đổi tên từ `muc`, vì `viec` đã có `muc` là mức của việc): nội dung từng mục theo thứ tự, ít nhất một mục.
YeuCauViec = dataclasses.make_dataclass(
    "YeuCauViec",
    [(f.name, Viec.__annotations__[f.name]) if f.default is dataclasses.MISSING
     else (f.name, Viec.__annotations__[f.name], dataclasses.field(default=f.default))
     for f in dataclasses.fields(Viec) if f.name not in _SO_VIEC_TU_DAT] + [("cac_muc", ds1(Chu))],
    bases=(GiaTri,), frozen=True, kw_only=True, module=__name__,
    namespace={"TEN": "YeuCauViec", "luat": lambda self: _luat_yeu_cau_viec(self),
               "__doc__": "Đầu vào của `tao_viec`: mọi trường của `viec` trừ ma, luc_tao, ban, trang_thai, buoc_ke, "
                          "phieu_kiem; Sổ việc tự đặt các trường đó. Thêm `cac_muc`: nội dung từng mục theo thứ "
                          "tự; `muc` vẫn là mức của việc."})


@dataclass(frozen=True, kw_only=True)
class KetQuaLuot(GiaTri):
    TEN = "KetQuaLuot"

    tin: ma("tin") | None = None  # câu trả lời cuối lượt, nếu có
    ly_do_ket_thuc: chon(LY_DO_KET_THUC)
    tien: Tien
    muc_day_cuoi: So

    def luat(self):
        return ["muc_day_cuoi: phần trăm, 0 tới 100"] if self.muc_day_cuoi > 100 else []


class SoViec(Protocol):
    """Giao diện của M4. Giờ hiện tại đi vào qua `luc`, lấy từ `DongHo` ở rìa; không hàm nào tự đọc giờ máy."""

    def tinh_hinh_viec(self, nguoi: NguCanhNguoi, bo_nao: str, luc: int) -> tuple[DongTinhHinh, ...]:
        """Chỗ đọc duy nhất cho trang Việc, Bảng Nhịp, văn phòng 3D, dòng đang làm, thẻ đang hướng tới.
        Không trả việc của lượt trò chuyện (loại chat, tra_loi_khach, goi_thoai)."""
        ...

    def tao_viec(self, nguoi: NguCanhNguoi, yeu_cau: YeuCauViec, luc: int) -> Viec:
        """Tạo đủ các dòng `muc_viec` ở trạng thái cho theo `yeu_cau.cac_muc`, đúng thứ tự, và đặt `buoc_ke` là mục
        đầu, nên việc mới luôn hợp lệ; không có mục thì TuChoi, Sổ việc không tự bịa mục."""
        ...

    def them_muc(self, viec: str, noi_dung: str, luc: int, doi_tuong: ConTro | None = None) -> MucViec:
        """Thêm một mục vào cuối việc chưa xong; `thu_tu` là số kế tiếp. `doi_tuong`: loại tin, lan_goi, phieu_kiem."""
        ...

    def doc_viec(self, nguoi: NguCanhNguoi, viec: str) -> Viec:
        ...

    def mo_lan_chay(self, viec: str, loai_model: str, luc: int) -> LanChay:
        ...

    def ghi_buoc(self, lan_chay: str, loai: str, vao: ConTro, ra: tuple[ConTro, ...], vet: str, luc: int) -> Buoc:
        ...

    def dong_lan_chay(self, lan_chay: str, ket_qua: str, ly_do_ket_thuc: str, tien: Tien, muc_day_cuoi: int,
                      luc: int, loi: str | None = None) -> LanChay:
        ...

    def doi_muc(self, muc_viec: str, trang_thai: str, bang_chung: BangChung | None, luc: int) -> MucViec:
        ...

    def doi_trang_thai(self, viec: str, trang_thai: str, luc: int) -> Viec:
        """Sang xong chỉ khi đủ ràng buộc trong kho; không đủ là TuChoi."""
        ...


class BoNoi(Protocol):
    """Khuôn chung của mọi bộ nối ở `model\\`; mỗi loại model một bộ nối."""

    def chay_mot_luot(self, ngu_canh: "NguCanh", cong_cu: tuple[str, ...], ngan_sach: NganSach,
                      luot: "LuotGoi") -> KetQuaLuot:
        """`ngu_canh` là bản ghi `ngu_canh` của M5, `luot` là `LuotGoi` của M6 (bản sửa 4: khai đúng kiểu, không để
        object). Hai tên kiểu viết trong nháy để tệp này không nhập m5, m6 lúc chạy."""
        ...


KIEU = (TieuChi, RanhGioi, NganSach, Viec, MucViec, LanChay, Canh, Buoc, DongQuyetDinh, GoiY, MucQuyTrinh, QuyTrinh,
        NhoBac, BacModel, ViecCuaToi, LichHen, ThoiQuen, NgayCuaToi, DongTinhHinh, YeuCauViec, KetQuaLuot)
__all__ = [k.__name__ for k in KIEU] + ["SoViec", "BoNoi", "DongHo", "LY_DO_KET_THUC", "HUY_HIEU",
                                        "LOAI_VIEC_TRO_CHUYEN", "van_tay_goi_y", "TRUONG_VAN_TAY_GOI_Y"]
