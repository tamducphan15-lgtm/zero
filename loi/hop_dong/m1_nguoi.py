"""Hợp đồng M1 Sổ người (`he_thong.sqlite`): khối Kiểu của M1 ở mục 6 trang Nền kỹ thuật, bản sửa thiết kế số 3.

Ai là ai, vào bằng cửa nào, thuộc bộ não nào, dùng tài khoản và model nào. Ngăn ở `ngan.py`, cửa vào ở `cua.py`.
Không bảng nào có cột cho mã đăng nhập. Khách không có dòng `vai`, khách và `bo_chay` không có dòng `cua_vao`.
"""

import dataclasses
import hashlib
import hmac
import json
import secrets
import threading
import weakref
from dataclasses import dataclass
from typing import Protocol

from loi.hop_dong.chung import (CAP, CAP_NGU_CANH, HANG, LOAI_MODEL, MUC_NGHI, NGAY, BanGhi, Chu, DungSai, GiaTri, Gio,
                                Model, Ten, Tien, TuChoi, VanTay, chon, ds, ds1, ma, ma_dung, xuat)
from loi.hop_dong.cua import CUA, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m2_quyen import DONG_BANG, KHONG_BAT_DUOC
from loi.hop_dong.ngan import MAU_NGAN, ngan_cua, ngan_hop_le

BAN = 1
# Model lấy từ tầng nào. bac_model: việc nền đã xuống bậc theo dòng `bac_model` của nó.
TANG_MODEL = ("ghim_chat", "bang_loai_viec", "bac_model", "bo_nao", "nguoi", "chung")
_MOT_TRONG_HAI = "goi, khoa_api: phải có đúng một trong hai"
# Dòng cố định về quyền xem (bản sửa 5): mọi cửa hiện đúng hằng này cho người chưa có `luc_thay_bao_xem`.
# Không cài đặt nào đổi hay tắt được.
DONG_BAO_XEM = "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình."


class KhongBietLaAi(TuChoi):
    """Không rõ là ai. Không cửa nào coi người không rõ là chủ hay là bất kỳ ai."""


class ChuaThayBaoXem(TuChoi):
    """Người này chưa thấy dòng cố định về quyền xem: cửa vào hiện `dong_bao` rồi gọi `da_thay_bao_xem`.
    Là lỗi chứ không phải kết quả trả về: cửa nào quên xử thì đóng."""

    def __init__(self, nguoi: str):
        super().__init__(DONG_BAO_XEM)
        self.nguoi, self.dong_bao = nguoi, DONG_BAO_XEM


@dataclass(frozen=True, kw_only=True)
class _BangM1(BanGhi):
    CO_CHE = "M1"
    BAN = BAN
    KHO = "he_thong"


@dataclass(frozen=True, kw_only=True)
class Nguoi(_BangM1):
    TEN = "nguoi"

    ten: Chu
    trang_thai: chon("dang_dung", "khoa", "nghi")
    luc_nghi: Gio | None = None
    han_xoa_rieng: Gio | None = None  # bằng luc_nghi cộng 90 ngày; có khi và chỉ khi có luc_nghi
    la_chu: DungSai  # đúng một người
    hai_lop: DungSai
    luc_thay_bao_xem: Gio | None = None  # trống thì chưa dùng được cửa nào

    def luat(self):
        if self.luc_nghi is None and self.han_xoa_rieng is None:
            return []
        if self.luc_nghi is None or self.han_xoa_rieng != self.luc_nghi + 90 * NGAY:
            return ["han_xoa_rieng: có khi và chỉ khi có luc_nghi, và bằng luc_nghi cộng 90 ngày"]
        return []


@dataclass(frozen=True, kw_only=True)
class TepTam(_BangM1):
    """Zero chỉ tự bỏ vào thùng rác những tệp có dòng ở đây và vân tay còn khớp."""

    TEN = "tep_tam"

    duong_dan: Chu
    lan_chay: ma("lan_chay")
    van_tay: VanTay


@dataclass(frozen=True, kw_only=True)
class CuaVao(_BangM1):
    TEN = "cua_vao"

    nguoi: ma("nguoi")
    loai: chon(CUA_NGUOI)  # năm cửa của người; khách và bo_chay không có dòng
    dinh_danh: VanTay  # băm với khoá
    luc_thu_hoi: Gio | None = None
    bo_nao_dang_chon: ma("bo_nao") | None = None  # chỉ với zalo_bot; trống mà người ở nhiều bộ não thì hỏi lại

    def luat(self):
        if self.bo_nao_dang_chon is not None and self.loai != "zalo_bot":
            return ["bo_nao_dang_chon: chỉ có với cửa zalo_bot"]
        return []


@dataclass(frozen=True, kw_only=True)
class NhomZaloBot(_BangM1):
    """Một nhóm đúng một bộ não. Nhóm không có dòng thì bot im."""

    TEN = "nhom_zalo_bot"

    ma_nhom: VanTay  # băm với khoá
    bo_nao: ma("bo_nao")
    nguoi_cho_phep: ma("nguoi")  # người có la_chu
    luc: Gio
    luc_bo: Gio | None = None


@dataclass(frozen=True, kw_only=True)
class BoNao(_BangM1):
    TEN = "bo_nao"

    ten: Chu
    chu: ma("nguoi")
    thu_muc: Chu


@dataclass(frozen=True, kw_only=True)
class BatTat(GiaTri):
    """Một quyền bật hoặc tắt thêm cho một người; chỉ dịch được ô trong phạm vi cấp."""

    TEN = "BatTat"

    dong: chon(DONG_BANG)  # dòng của bảng quyền
    bat: DungSai  # bật riêng bị từ chối với mọi dòng trong KHONG_BAT_DUOC; tắt thêm thì dòng nào cũng nhận

    def luat(self):
        if self.bat and self.dong in KHONG_BAT_DUOC:
            return [f"bat: dòng {self.dong} không bật riêng được cho ai"]
        return []


@dataclass(frozen=True, kw_only=True)
class Vai(_BangM1):
    TEN = "vai"

    nguoi: ma("nguoi")
    bo_nao: ma("bo_nao")
    cap: chon(CAP)
    bat_tat: ds(BatTat)
    truc_kenh: ds(Ten)  # tên kết nối kênh khách người này được giao trực


@dataclass(frozen=True, kw_only=True)
class Goi(_BangM1):
    """Một gói của một người ở một hãng. Không có cột nào cho mã đăng nhập."""

    TEN = "goi"

    nguoi: ma("nguoi")
    hang: chon(HANG)
    ten: Chu
    dang_dung: DungSai  # đúng một dòng cho mỗi người mỗi hãng, chỉ đổi khi có người bấm
    ngan: Chu  # tên ngăn hợp lệ theo ngan_hop_le; trước Phần 14 chỉ chung
    thu_muc: Chu
    trang_thai: chon("da_dang_nhap", "het_han", "chua")
    het_han_khoang: Gio | None = None

    def luat(self):
        if not ngan_hop_le(self.ngan):
            return ["ngan: tên ngăn phải nằm trong hằng NGAN hoặc đúng dạng ngan_cua sinh ra"]
        if self.ngan.startswith(MAU_NGAN["nguoi"]) and self.ngan != ngan_cua("nguoi", self.nguoi):
            return ["ngan: ngăn theo mẫu của người phải là ngăn của chính người có gói"]
        return []


@dataclass(frozen=True, kw_only=True)
class ModelBoNao(_BangM1):
    """Model của một bộ não, của một người, hoặc dòng chung của cả hệ thống (cả hai trống)."""

    TEN = "model_bo_nao"

    bo_nao: ma("bo_nao") | None = None
    nguoi: ma("nguoi") | None = None
    model_chinh: Model | None = None
    muc_nghi: chon(MUC_NGHI) | None = None
    day_du_phong: ds1(Model) | None = None
    tran_api_thang: Tien | None = None  # ở dòng chung là trần API chung; dòng khác không lớn hơn dòng chung (kho kiểm)

    def luat(self):
        if self.bo_nao is not None and self.nguoi is not None:
            return ["bo_nao, nguoi: nhiều nhất một trong hai có giá trị"]
        return []


@dataclass(frozen=True, kw_only=True)
class GanTaiKhoan(_BangM1):
    """Có ít nhất một dòng thì bộ não chỉ chạy trong các dòng của nó."""

    TEN = "gan_tai_khoan"

    bo_nao: ma("bo_nao")
    goi: ma("goi") | None = None
    khoa_api: ma("khoa") | None = None
    ai_dung: chon("chi_chu_goi", "ca_bo_nao")
    luc_bao_rui_ro: Gio
    nguoi_gan: ma("nguoi")

    def luat(self):
        return [_MOT_TRONG_HAI] if (self.goi is None) == (self.khoa_api is None) else []


@dataclass(frozen=True, kw_only=True)
class DongYDungChung(_BangM1):
    TEN = "dong_y_dung_chung"

    goi: ma("goi")
    bo_nao: ma("bo_nao")
    chu_goi: ma("nguoi")
    phien: ma("phien")  # phải là phiên của chu_goi (kho kiểm)
    luc: Gio
    luc_rut: Gio | None = None


@dataclass(frozen=True, kw_only=True)
class ChoMuon(_BangM1):
    TEN = "cho_muon"

    goi: ma("goi")
    cho_bo_nao: ma("bo_nao")
    nguoi_bam: ma("nguoi")  # người có la_chu
    luc: Gio
    het_khi: chon("co_luot_lai")  # câu 151 chỉ cho một cách hết
    luc_het: Gio | None = None


@dataclass(frozen=True, kw_only=True)
class Phien(_BangM1):
    TEN = "phien"

    nguoi: ma("nguoi")
    van_tay_phien: VanTay
    thiet_bi: Chu
    luc_cuoi: Gio
    luc_thu_hoi: Gio | None = None


@dataclass(frozen=True, kw_only=True)
class Nhom(GiaTri):
    TEN = "Nhom"

    nguoi: ds1(Chu)  # mã người trong nhóm đã khai trong sổ
    cap_thap_nhat: chon(CAP_NGU_CANH)  # nhóm có người chưa khai thì là khach

    def luat(self):
        return [] if all(ma_dung(x, "nguoi") for x in self.nguoi) else ["nguoi: mỗi phần tử là mã của một người"]


@dataclass(frozen=True, kw_only=True)
class NguCanhNguoi(GiaTri):
    """Thứ `nhan_dien` trả ra. Lượt không có người ngồi trước màn hình mang ngữ cảnh của người giao việc,
    `tai_may` luôn sai; việc hệ thống tự tạo mang ngữ cảnh của người có la_chu, `cua` là web."""

    TEN = "NguCanhNguoi"

    nguoi: Chu  # ma[nguoi]; với khách là ma[khach]
    cap: chon(CAP_NGU_CANH)  # chu cho người có la_chu, khach cho mọi cửa khách, còn lại lấy từ vai
    bo_nao: ma("bo_nao")
    cua: chon(CUA)
    tai_may: DungSai  # đúng khi vào cổng tại máy và có chìa tại máy
    phien: Chu  # web: ma[phien]. Cửa khác của người: ma[cua_vao]. Cửa khách: ma[hoi_thoai]. bo_chay: mã ca
    nhom: Nhom | None = None
    # dấu niêm: HMAC-SHA-256 trên mọi ô còn lại và gốc dữ liệu; trống là ngữ cảnh chưa ai đóng dấu. Không hiện
    # trong chữ in ra (`repr`), để dấu không theo ngữ cảnh vào nhật ký hay lời lỗi
    dau: Chu | None = dataclasses.field(default=None, repr=False)

    def luat(self):
        loi, la_khach = [], self.cap == "khach"
        if self.cua in CUA_KHACH and not la_khach:
            loi.append("cap: mọi cửa khách có cấp là khach")
        if self.cua in CUA_NGUOI and la_khach:
            loi.append("cap: cửa của người trong Zero không ra cấp khach")
        bang_nguoi = "khach" if la_khach else "nguoi"
        if not ma_dung(self.nguoi, bang_nguoi):
            loi.append(f"nguoi: với cấp {self.cap} phải là mã {bang_nguoi}_ và 26 chữ ULID")
        bang = ("phien" if self.cua == "web" else "cua_vao" if self.cua in CUA_NGUOI
                else "hoi_thoai" if self.cua in CUA_KHACH else None)
        if bang and not ma_dung(self.phien, bang):
            loi.append(f"phien: với cửa {self.cua} phải là mã {bang}_ và 26 chữ ULID")
        return loi


def _may_dau():
    """Máy đóng và kiểm dấu niêm. Khoá sinh ngẫu nhiên ở lần dùng đầu và chỉ nằm trong biến kín của hàm này: không
    ghi ra đâu, không có hàm đặt, không có hàm đọc. Tiến trình khởi động lại là khoá mới, mọi dấu cũ hết dùng được.

    Máy nhớ ĐÚNG ĐỐI TƯỢNG nó đã đóng dấu (theo danh tính đối tượng, quên khi đối tượng không còn ai giữ) cùng gốc
    dữ liệu của Sổ người đã xin đóng. Nên một bản chép, hay một bản dựng lại từ chữ in ra hoặc từ dữ liệu thô của
    `xuat`, dù đủ ô và đúng dấu, vẫn không qua phép kiểm (điểm M4 của lượt kiểm an toàn thứ hai); và ngữ cảnh đóng ở
    gốc này không dùng được ở gốc khác (điểm M2)."""
    khoa, cho, da_dong = [], threading.Lock(), {}

    def tinh(ngu_canh, goc) -> str:
        with cho:
            if not khoa:
                khoa.append(secrets.token_bytes(32))
        o = {f.name: xuat(getattr(ngu_canh, f.name)) for f in dataclasses.fields(ngu_canh) if f.name != "dau"}
        try:
            tho = json.dumps({"goc": goc, "o": o}, sort_keys=True, separators=(",", ":"), default=repr)
        except (TypeError, ValueError) as e:
            raise TuChoi(f"dấu niêm: ô của ngữ cảnh không viết ra được ({type(e).__name__})") from e
        return hmac.new(khoa[0], tho.encode("utf-8"), hashlib.sha256).hexdigest()

    def dong(ngu_canh, goc):
        moi = dataclasses.replace(ngu_canh, dau=tinh(ngu_canh, goc))
        so = id(moi)

        def quen(tham_chieu):
            if da_dong.get(so, (None,))[0] is tham_chieu:
                del da_dong[so]

        da_dong[so] = (weakref.ref(moi, quen), goc)
        return moi

    def khop(ngu_canh) -> tuple:
        """(đúng đối tượng máy đã đóng dấu và dấu còn khớp mọi ô, gốc dữ liệu nó được gắn)."""
        ghi = da_dong.get(id(ngu_canh))
        if ghi is None or ghi[0]() is not ngu_canh:
            return False, None
        dau = ngu_canh.dau.encode("utf-8", "surrogatepass")
        return hmac.compare_digest(dau, tinh(ngu_canh, ghi[1]).encode("ascii")), ghi[1]

    return dong, khop


_dong_dau, _khop_dau = _may_dau()


def dong_dau(ngu_canh: NguCanhNguoi, goc: str | None = None) -> NguCanhNguoi:
    """Đóng dấu niêm: trả ngữ cảnh cùng các ô, ô `dau` là HMAC-SHA-256 trên mọi ô còn lại và `goc`. Trong code sản phẩm
    chỉ Sổ người (`loi\\nguoi\\so.py`) được gọi, ở các chỗ dựng ngữ cảnh từ sổ, và LUÔN đưa `goc` là đường thật của
    gốc dữ liệu chứa sổ đó; có bài quét giữ cả hai điều. Để trống `goc` là dấu không gắn gốc nào: chỉ hàm giúp của
    bài dùng, để dựng ngữ cảnh thử. Hàm không xét ngữ cảnh đúng hợp đồng hay chưa: đó là việc của `kiem`."""
    if type(ngu_canh) is not NguCanhNguoi or not (goc is None or (type(goc) is str and goc)):
        raise TuChoi("dấu niêm: chỉ đóng lên NguCanhNguoi, gốc dữ liệu là đường thật viết thành chữ")
    return _dong_dau(ngu_canh, goc)


def kiem_dau(ngu_canh, goc: str | None = None) -> NguCanhNguoi:
    """Phép kiểm dấu niêm. Mọi hàm nhận `NguCanhNguoi` gọi hàm này trước khi làm gì, và đưa `goc` là đường thật của
    gốc dữ liệu nó sắp thao tác. Thứ không phải `NguCanhNguoi`, dấu trống, dấu sai, một ô đã đổi sau khi đóng dấu,
    một bản chép hay bản dựng lại của ngữ cảnh có dấu, hay ngữ cảnh do Sổ người của gốc khác đóng dấu: từ chối. Đúng
    thì trả lại chính ngữ cảnh. Không đưa `goc` thì không so gốc (tầng chưa biết gốc; bài quét kê tên từng chỗ)."""
    if type(ngu_canh) is not NguCanhNguoi:
        raise TuChoi("dấu niêm: phải đưa ra NguCanhNguoi của người đang dùng")
    dau = ngu_canh.dau
    if type(dau) is not str or not dau:
        raise TuChoi("dấu niêm: ngữ cảnh không có dấu; chỉ ngữ cảnh Sổ người dựng từ sổ mới dùng được")
    if not (goc is None or type(goc) is str):
        raise TuChoi("dấu niêm: gốc dữ liệu đang thao tác phải là đường thật viết thành chữ")
    dung, goc_dong = _khop_dau(ngu_canh)
    if not dung:
        raise TuChoi("dấu niêm: dấu không khớp các ô của ngữ cảnh, phải nhận diện lại; bản chép hay bản dựng lại "
                     "từ chữ in ra của một ngữ cảnh có dấu cũng không dùng được")
    if goc is not None and goc_dong is not None and goc_dong != goc:
        raise TuChoi("dấu niêm: ngữ cảnh do Sổ người của gốc dữ liệu khác đóng dấu, không dùng được ở gốc này")
    return ngu_canh


@dataclass(frozen=True, kw_only=True)
class DauHieu(GiaTri):
    """Thứ cửa vào đưa cho `nhan_dien`; không phải con trỏ `BangChung`."""

    TEN = "DauHieu"

    dinh_danh: Chu  # định danh thô ở cửa đó, Sổ người băm rồi tra cua_vao hoặc phien
    cong: chon("tai_may", "ngoai", "cong_cu", "cong_khai")  # cổng 7801, 7802, 7803, 7804
    co_chia_tai_may: DungSai
    nhom: Chu | None = None  # mã nhóm thô của kênh
    bo_nao_chon: ma("bo_nao") | None = None  # chỉ là lời xin; Sổ người kiểm với vai, không tin


@dataclass(frozen=True, kw_only=True)
class ChuaMo(GiaTri):
    """Khi `ngan_da_xong()` sai, trên kho thật người không có la_chu nhận kết quả này, có vết."""

    TEN = "ChuaMo"


@dataclass(frozen=True, kw_only=True)
class CanChonBoNao(GiaTri):
    """Biết là ai nhưng chưa biết bộ não (Zalo Bot chung, câu 202): cửa vào hỏi lại bằng code, không đoán."""

    TEN = "CanChonBoNao"

    nguoi: ma("nguoi")
    bo_nao: ds1(ma("bo_nao"))  # các bộ não người đó có vai, ít nhất hai

    def luat(self):
        khac_nhau = len(set(self.bo_nao))
        return [] if khac_nhau >= 2 and khac_nhau == len(self.bo_nao) else ["bo_nao: ít nhất hai bộ não khác nhau"]


@dataclass(frozen=True, kw_only=True)
class KhongCoNguon(GiaTri):
    """Chờ và báo, không phải là thử chỗ khác."""

    TEN = "KhongCoNguon"

    ly_do: chon("chua_dang_nhap", "het_han", "het_luot", "khong_co_tai_khoan", "cham_tran")
    cho_toi: Gio | None = None  # biết thì ghi, để nói rõ chờ tới lúc nào


@dataclass(frozen=True, kw_only=True)
class TaiKhoan(GiaTri):
    TEN = "TaiKhoan"

    goi: ma("goi") | None = None
    khoa_api: ma("khoa") | None = None
    loai_model: chon(LOAI_MODEL)
    ngan: Chu

    def luat(self):
        loi = [_MOT_TRONG_HAI] if (self.goi is None) == (self.khoa_api is None) else []
        if not ngan_hop_le(self.ngan):
            loi.append("ngan: tên ngăn phải nằm trong hằng NGAN hoặc đúng dạng ngan_cua sinh ra")
        return loi


@dataclass(frozen=True, kw_only=True)
class ModelDaChon(GiaTri):
    TEN = "ModelDaChon"

    model: Model
    muc_nghi: chon(MUC_NGHI) | None = None
    tang: chon(TANG_MODEL)


class SoNguoi(Protocol):
    """Giao diện của M1. Bản giả (lát 1.5) và bản thật cùng theo."""

    def nhan_dien(self, cua: str, dau_hieu: DauHieu, luc: int) -> NguCanhNguoi | ChuaMo | CanChonBoNao:
        """Không rõ là ai: KhongBietLaAi. Người chưa thấy dòng báo quyền xem: ChuaThayBaoXem. Người ở nhiều bộ não
        mà chưa chọn: CanChonBoNao."""
        ...

    def da_thay_bao_xem(self, cua: str, dau_hieu: DauHieu, luc: int) -> int:
        """Cửa vào gọi sau khi đã hiện `DONG_BAO_XEM` cho đúng người này. Trả giờ đã thấy; chỉ lần đầu mới ghi."""
        ...

    def chon_nguon(self, nguoi: str, bo_nao: str, luc: int) -> TaiKhoan | KhongCoNguon:
        ...

    def chon_model(self, chat: str | None, loai_viec: str, bo_nao: str, nguoi: str,
                   viec: str | None) -> ModelDaChon:
        """`viec`: để tra dòng `bac_model` của đúng việc nền đó; trống với lượt không có dòng `bac_model`."""
        ...


KIEU = (Nguoi, TepTam, CuaVao, NhomZaloBot, BoNao, Vai, BatTat, Goi, ModelBoNao, GanTaiKhoan, DongYDungChung, ChoMuon,
        Phien, NguCanhNguoi, Nhom, DauHieu, ChuaMo, CanChonBoNao, KhongCoNguon, TaiKhoan, ModelDaChon)
