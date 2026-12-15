"""Hợp đồng M8, Sổ vết và báo tin: khối Kiểu của M8 ở mục 6 trang Nền kỹ thuật (bản sửa thiết kế số 3).

`vet` và `tin_bao` ở `so.sqlite` của bộ não; dòng không thuộc bộ não nào (đăng nhập, đổi cấp, máy tắt) ở
`he_thong.sqlite`, cùng kiểu, chuỗi vân tay riêng từng tệp, nên hai bảng này không gắn cứng một kho.
`tat_tieng` ở `rieng\\<nguoi>\\so.sqlite`.

Bảng số đọc thẳng từ `vet`, không có bảng đếm riêng. `ban_hien_chuong`, `ban_cong_cu` luôn bắt buộc; trước khi có
hiến chương (lát 4.1) thì ghi 0. Xoá chữ theo yêu cầu: `noi_dung_da_che` thành trống kèm dấu `da_xoa`; vân tay của
dòng tính trên `van_tay_noi_dung`, nên chuỗi vẫn kiểm được sau khi xoá.

Kho kiểm lúc ghi, hợp đồng chỉ khai: `van_tay_truoc` trống chỉ ở dòng đầu của chuỗi; `y_dinh` ở vết phải bằng đúng
`YDinh` Cửa quyền đã nhận. Mức an_toan (dấu hiệu tiêm lệnh): người nhận là người đang dùng (người giao, nếu là
việc nền), với bot khách là Quản lý của bộ não; không bao giờ gửi cho khách. `tat_tieng` chỉ có dòng khi người bấm.
"""

from dataclasses import dataclass
from typing import Protocol

from loi.hop_dong.chung import (BanGhi, Chu, Chu0, DungSai, GiaTri, Gio, So, Tien, VanTay, chon, kieu_ai, ma,
                                van_tay_cua, xuat)
from loi.hop_dong.cua import CUA
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m2_quyen import QuyetDinh, YDinh

BAN = 1

LOAI_VET = ("goi_model", "goi_cong_cu", "the", "kiem", "bao_tin", "loc_goi_y", "nguoi_go_tay", "xem", "xoa",
            "dang_nhap", "tu_choi_vao", "doi_quyen", "doi_cai_dat", "may_tat", "dung_khan", "cho_muon_goi",
            "go_co_nguon_la")
MUC_TIN = ("can_quyet", "hong", "lich_hen", "khach_can_nguoi", "nguoi_la", "an_toan", "thuong")
KENH_TIN = ("chuong_web", "telegram", "zalo_bot", "day_ve_may")
MUC_DI_KENH_NGOAI = ("can_quyet", "hong", "lich_hen", "khach_can_nguoi", "nguoi_la")  # được đi telegram, zalo_bot
LOAI_TAT_TIENG = ("lich_hen", "nguoi_la", "an_toan", "thuong")  # không có can_quyet, hong, khach_can_nguoi
TRUONG_NGOAI_VAN_TAY_VET = ("noi_dung_da_che", "da_xoa", "van_tay")


@dataclass(frozen=True, kw_only=True)
class _ThanVet(GiaTri):
    """Phần chung của `vet` và `DongVetMoi`."""

    viec: ma("viec") | None = None
    buoc: So | None = None  # cùng bộ đếm với buoc.thu_tu
    nguoi: kieu_ai("nguoi", "khach", "zero")  # zero: việc hệ thống tự chạy
    cua: chon(CUA)
    loai: chon(LOAI_VET)
    ban_model: Chu | None = None  # bắt buộc khi loai là goi_model, trống ở dòng khác
    ban_hien_chuong: So  # trước lát 4.1 ghi 0
    ban_cong_cu: So
    ngu_canh: ma("ngu_canh") | None = None  # bắt buộc khi loai là goi_model
    quyet_dinh: QuyetDinh | None = None  # bắt buộc khi loai là goi_cong_cu
    y_dinh: YDinh | None = None  # bắt buộc khi loai là goi_cong_cu: đúng như Cửa quyền đã dùng (212)
    the: ma("the") | None = None
    phieu_kiem: ma("phieu_kiem") | None = None
    tien: Tien | None = None
    noi_dung_da_che: Chu0  # rỗng chỉ khi da_xoa đúng

    def _luat_than(self) -> list[str]:
        loi = []
        if self.loai == "goi_model":
            loi += [f"{o}: bắt buộc ở dòng goi_model" for o in ("ban_model", "ngu_canh") if getattr(self, o) is None]
        elif self.ban_model is not None:
            loi.append("ban_model: phải trống ở dòng khác goi_model")
        if self.loai == "goi_cong_cu":
            loi += [f"{o}: dòng goi_cong_cu thiếu {o} bị từ chối" for o in ("y_dinh", "quyet_dinh")
                    if getattr(self, o) is None]
        return loi


def van_tay_vet(vet) -> str:
    """Vân tay của dòng vết: van_tay_truoc, van_tay_noi_dung và mọi trường còn lại, trừ noi_dung_da_che, da_xoa,
    van_tay. Xoá chữ không làm đổi vân tay này."""
    tho = xuat(vet)
    return van_tay_cua({k: v for k, v in tho.items() if k not in TRUONG_NGOAI_VAN_TAY_VET})


@dataclass(frozen=True, kw_only=True)
class Vet(_ThanVet, BanGhi):
    TEN = "vet"
    CO_CHE = "M8"
    BAN = BAN

    da_xoa: DungSai  # dấu đã xoá chữ theo yêu cầu
    van_tay_noi_dung: VanTay  # vân tay của noi_dung_da_che lúc ghi; giữ nguyên sau khi xoá chữ
    van_tay_truoc: VanTay | None = None  # trống chỉ ở dòng đầu của chuỗi
    van_tay: VanTay

    def luat(self):
        loi = self._luat_than()
        if self.da_xoa and self.noi_dung_da_che:
            loi.append("da_xoa: đã xoá chữ thì noi_dung_da_che phải trống")
        if not self.da_xoa and not self.noi_dung_da_che.strip():
            loi.append("noi_dung_da_che: rỗng chỉ khi da_xoa đúng")
        if not self.da_xoa and self.van_tay_noi_dung != van_tay_cua(self.noi_dung_da_che):
            loi.append("van_tay_noi_dung: không khớp vân tay của noi_dung_da_che")
        if self.van_tay != van_tay_vet(self):
            loi.append("van_tay: không khớp vân tay của dòng, chuỗi gãy ở đây")
        return loi


@dataclass(frozen=True, kw_only=True)
class DongVetMoi(_ThanVet):
    """Đầu vào của `ghi`: mọi trường của `vet` trừ ma, luc_tao, ban, da_xoa, van_tay_noi_dung, van_tay_truoc,
    van_tay; Sổ vết tự đặt các trường đó."""

    TEN = "DongVetMoi"

    def luat(self):
        loi = self._luat_than()
        if not self.noi_dung_da_che.strip():
            loi.append("noi_dung_da_che: dòng mới không được rỗng")
        return loi


@dataclass(frozen=True, kw_only=True)
class TatTieng(BanGhi):
    TEN = "tat_tieng"
    CO_CHE = "M8"
    BAN = BAN
    KHO = "rieng"

    nguoi: ma("nguoi")
    loai_tin: chon(LOAI_TAT_TIENG)
    luc: Gio
    nguoi_bam: ma("nguoi")  # phải bằng nguoi

    def luat(self):
        return [] if self.nguoi_bam == self.nguoi else ["nguoi_bam: phải bằng nguoi, chỉ chính người đó tắt tiếng"]


@dataclass(frozen=True, kw_only=True)
class TinBao(BanGhi):
    TEN = "tin_bao"
    CO_CHE = "M8"
    BAN = BAN

    muc: chon(MUC_TIN)
    nguoi: ma("nguoi")
    noi_dung: Chu
    goc_loi: VanTay | None = None  # khoá gom: nhiều lỗi cùng gốc là một tin
    kenh: chon(KENH_TIN)  # kênh đẩy; tin nào cũng nằm ở chuông web. day_ve_may: thông báo đẩy của trình duyệt
    trang_thai: chon("cho", "da_toi", "hong")
    luc_doc: Gio | None = None

    def luat(self):
        if self.kenh in ("telegram", "zalo_bot") and self.muc not in MUC_DI_KENH_NGOAI:
            return [f"kenh: mức {self.muc} không đi {self.kenh}"]
        if self.muc == "an_toan" and self.kenh != "chuong_web":
            return ["kenh: mức an_toan luôn là chuong_web"]
        return []


class SoVet(Protocol):
    """Giao diện của M8."""

    def ghi(self, dong: DongVetMoi, luc: int) -> Vet:
        ...

    def vi_sao(self, nguoi: NguCanhNguoi, viec: str) -> tuple[Vet, ...]:
        ...

    def bao(self, muc: str, nguoi: str, noi_dung: str, luc: int, goc_loi: str | None = None) -> TinBao:
        ...

    def kiem_chuoi(self) -> Vet | None:
        """Dòng hỏng đầu tiên, hoặc trống khi chuỗi lành."""
        ...


KIEU = (Vet, DongVetMoi, TatTieng, TinBao)
