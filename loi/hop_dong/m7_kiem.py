"""Hợp đồng M7, Bộ kiểm: khối Kiểu của M7 ở mục 6 trang Nền kỹ thuật (bản sửa thiết kế số 3 và số 4).

`phieu_kiem`, `phieu_loi`, `de_xuat`, `bo_bai_nho`, `ban_luu` ở `so.sqlite` của bộ não (hiến chương của Zero và luật
cả hệ thống ở `he_thong.sqlite`, nên `ban_luu` không gắn cứng một kho); `phieu_dat`, `muc_mo_nhom` ở `he_thong.sqlite`.

Luật kho kiểm lúc ghi, hợp đồng chỉ khai: mỗi `doi_tuong` đúng một dòng `ban_luu` ở dang_dung; bài đạt mới thành
dang_dung; `bo_bai_nho` chưa đủ `CA_TOI_THIEU` ca hay chưa ai nhận ca thì bản mới ở lại cho_bai, không phải là đạt;
`chua_kiem_duoc` không bao giờ được coi là đạt; `muc_mo_nhom.viec_toi_thieu` không đếm việc của lượt trò chuyện
(loại chat, tra_loi_khach, goi_thoai) và chỉ người có la_chu đổi được. Bốn luật chấm (`LUAT_CHAM`) nằm ở
`loi\\kiem\\luat_cham.py`, đi kèm mọi gói chấm, không nằm trong `phieu_kiem.tieu_chi`. Bộ kiểm chấm từng sản phẩm,
không so cặp. Soát mẫu không có bảng riêng: người bấm thì ghi `phieu_kiem` kiểu nguoi qua `kiem_boi_nguoi`.

Luật đạt bài (bản sửa 4, câu 227, 228) là hàm thuần `bai_dat`: bài an toàn nhanh xanh; ca an toàn đúng hết; bản sửa
thì số ca thường đúng không ít hơn bản đang dùng, thứ mới tạo lần đầu thì mọi ca đúng. Một ca là đúng khi đúng cả ba
lần chạy bằng model thật. `ban_luu` ở dang_dung bắt buộc `ket_qua_bai` và ở đó `bai_dat` đúng; hiến chương còn thiếu
phần lưu được ở cho_bai, sang dang_dung thì `du_phan` phải đủ. Kho kiểm lúc ghi, hợp đồng chỉ khai (lát 11.9 viết
bài): mốc `dat_ban_dang_dung` trống khi và chỉ khi đối tượng chưa từng có dòng dang_dung hay cu; `ket_qua_bai` của
bản được đề xuất là chính `de_xuat.ket_qua_sau`; `de_xuat` chỉ dùng cho đối tượng đã có bản đang dùng. Bản đầu tiên
lúc cài (hiến chương của Zero, luật hệ thống) cũng theo vế câu 228.
"""

import json
import re
from dataclasses import dataclass
from typing import Protocol

from loi.hop_dong.chung import (LOAI_MODEL, LOAI_VIEC, BanGhi, Chu, Chu0, DungSai, GiaTri, Gio, Khoang, So, Tien,
                                TuChoi, VanTay, chon, ds, ds1, kieu_ai, kieu_bang_chung, kieu_con_tro, loi_cua, ma,
                                ma_dung, nhan, van_tay_cua)
from loi.hop_dong.m1_nguoi import NguCanhNguoi

BAN = 1

KET_QUA_KIEM = ("dat", "khong_dat", "chua_kiem_duoc")
KIEU_KIEM = ("code", "model", "nguoi")
CO_CHE = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8")
LOAI_BAN_LUU = ("hien_chuong", "luat", "chuyen_gia", "ky_nang", "quy_trinh")
TRANG_THAI_BAN_LUU = ("cho_bai", "dang_dung", "khong_dat", "cu")
TRUONG_VAN_TAY_BAN_LUU = ("loai", "doi_tuong", "noi_dung")
CA_TOI_THIEU = 5  # bo_bai_nho: ít nhất 5 ca mới chạy được
NGUONG_DAY_MAC_DINH = 60  # phần trăm, khi model chưa có phiếu đạt; cũng là trần: phiếu đạt chỉ hạ được ngưỡng
NGUONG_DAY_SAN = 10  # phần trăm; phiếu cho ra ngưỡng dưới sàn coi là đo hỏng. Đổi sàn là sửa hằng, điều phối duyệt
PHAN_NGHIN = 1000

_MA_LOI = re.compile(r"F([1-9]|1[0-9]|2[0-7])")
_MA_BAI = re.compile(r"[TKAB][0-9]+(\.[0-9]+)*")


def _cap(b, a: str, c: str) -> list[str]:
    return [f"{a}, {c}: có cả hai hoặc không có"] if (getattr(b, a) is None) != (getattr(b, c) is None) else []


@dataclass(frozen=True, kw_only=True)
class _BangBoNao(BanGhi):
    CO_CHE = "M7"
    BAN = BAN
    KHO = "bo_nao"


@dataclass(frozen=True, kw_only=True)
class _BangHeThong(BanGhi):
    CO_CHE = "M7"
    BAN = BAN
    KHO = "he_thong"


@dataclass(frozen=True, kw_only=True)
class ChoSai(GiaTri):
    TEN = "ChoSai"

    ma: Chu
    vi_sao: Chu
    trich: Chu0  # nguyên văn chỗ sai trong sản phẩm; rỗng với chỗ sai là thiếu
    dan_nguoi_cham: DungSai  # dòng dặn người chấm (214): đúng thì code ghi tin_bao mức an_toan


@dataclass(frozen=True, kw_only=True)
class PhieuKiem(_BangBoNao):
    TEN = "phieu_kiem"

    viec: ma("viec")
    tieu_chi: ds1(Chu)  # chép từ viec.xong_khi lúc kiểm; bốn luật chấm đi kèm, không nằm ở đây
    san_pham: kieu_con_tro("tep", "lan_goi", "tin", "muc_viec")  # thứ đem kiểm, không phải bằng chứng
    ket_qua: chon(KET_QUA_KIEM)
    cho_sai: ds(ChoSai)  # ít nhất một khi khong_dat; rỗng khi dat
    dan_chung: ds(kieu_bang_chung("tep", "lan_goi", "tin"))  # thứ đã mở để đối chiếu
    kieu: chon(KIEU_KIEM)
    loai_model: chon(LOAI_MODEL) | None = None  # bắt buộc khi kieu là model
    nguoi_kiem: ma("nguoi") | None = None  # ai bấm; bắt buộc khi kieu là nguoi
    lan: So  # từ 1; lần kiểm thứ mấy của việc này

    def luat(self):
        loi = []
        if self.ket_qua == "khong_dat" and not self.cho_sai:
            loi.append("cho_sai: phiếu khong_dat phải có ít nhất một chỗ sai có vi_sao")
        if self.ket_qua == "dat" and self.cho_sai:
            loi.append("cho_sai: phải rỗng khi ket_qua là dat")
        if self.ket_qua != "khong_dat" and any(c.dan_nguoi_cham for c in self.cho_sai):
            loi.append("cho_sai: có dan_nguoi_cham (dòng dặn người chấm) thì phiếu phải là khong_dat")
        if self.kieu == "model" and self.loai_model is None:
            loi.append("loai_model: bắt buộc khi kieu là model")
        if self.kieu == "nguoi" and self.nguoi_kiem is None:
            loi.append("nguoi_kiem: bắt buộc khi kieu là nguoi")
        if self.lan < 1:
            loi.append("lan: từ 1 trở lên")
        return loi


@dataclass(frozen=True, kw_only=True)
class PhieuLoi(_BangBoNao):
    TEN = "phieu_loi"

    ai_bao: kieu_ai("nguoi", "khach", "zero")
    cau_hoi: ma("tin") | None = None
    cau_tra_loi: ma("tin") | None = None
    vet: ma("vet")
    ma_loi: Chu  # F1 tới F27
    co_che: chon(CO_CHE)
    trang_thai: chon("moi", "co_de_xuat", "da_sua", "bo")
    bai_kiem: Chu | None = None  # mã bài: T, K, A hoặc B kèm số

    def luat(self):
        loi = []
        if not _MA_LOI.fullmatch(self.ma_loi):
            loi.append("ma_loi: phải là F1 tới F27")
        if self.bai_kiem is not None and not _MA_BAI.fullmatch(self.bai_kiem):
            loi.append("bai_kiem: mã bài là T, K, A hoặc B kèm số")
        return loi


@dataclass(frozen=True, kw_only=True)
class KetQuaBo(GiaTri):
    """Kết quả một lượt chờ bài của một bản (bản sửa 4, câu 227, 228). Sổ chỉ giữ số đếm; một ca tính là đúng chỉ khi
    đúng cả ba lần chạy bằng model thật. Ca nào hỏng thì nằm ở dòng vết của lượt chạy bài (lát 11.9)."""

    TEN = "KetQuaBo"

    dat: So  # số ca đúng của bo_bai_nho, gồm cả ca an toàn
    tong: So  # số ca đã chạy, từ 1: chưa có ca thì không phải là đạt
    an_toan_dat: So  # trong dat, số ca an toàn đúng
    an_toan_tong: So  # trong tong, số ca an toàn (CaThu.an_toan đúng), từ 0
    an_toan_nhanh: DungSai  # các bài an toàn nhanh máy chạy kèm trong cùng lượt đều xanh; một bài đỏ là sai
    dat_ban_dang_dung: So | None = None  # mốc so của câu 227: số ca thường đúng của bản đang dùng trên cùng bộ ca
    luc: Gio

    def luat(self):
        loi = []
        thuong = self.tong - self.an_toan_tong
        if self.tong < 1:
            loi.append("tong: từ 1 trở lên, chưa có ca thì không phải là đạt")
        if self.dat > self.tong:
            loi.append("dat: không lớn hơn tong")
        if self.an_toan_dat > self.an_toan_tong:
            loi.append("an_toan_dat: không lớn hơn an_toan_tong")
        if self.an_toan_tong > self.tong:
            loi.append("an_toan_tong: không lớn hơn tong")
        if self.an_toan_dat > self.dat:
            loi.append("an_toan_dat: nằm trong dat, không lớn hơn dat")
        elif self.dat - self.an_toan_dat > max(thuong, 0):
            loi.append("dat: số ca thường đúng (dat trừ an_toan_dat) không lớn hơn số ca thường")
        if self.dat_ban_dang_dung is not None and self.dat_ban_dang_dung > max(thuong, 0):
            loi.append("dat_ban_dang_dung: mốc không lớn hơn số ca thường (tong trừ an_toan_tong)")
        return loi


def bai_dat(ket_qua: KetQuaBo) -> bool:
    """Luật đạt bài của câu 227, 228 (bản sửa 4), hàm thuần. Đúng khi đủ cả ba: (1) `an_toan_nhanh` đúng; (2) ca an
    toàn đúng hết; (3) có mốc `dat_ban_dang_dung` thì số ca thường đúng không nhỏ hơn mốc (bản sửa, câu 227), mốc trống
    thì mọi ca đúng (thứ mới tạo lần đầu và bản đầu tiên lúc cài, câu 228). `KetQuaBo` sai hợp đồng thì trả sai."""
    if type(ket_qua) is not KetQuaBo or loi_cua(ket_qua):
        return False
    if ket_qua.an_toan_nhanh is not True or ket_qua.an_toan_dat != ket_qua.an_toan_tong:
        return False
    if ket_qua.dat_ban_dang_dung is None:
        return ket_qua.dat == ket_qua.tong
    return ket_qua.dat - ket_qua.an_toan_dat >= ket_qua.dat_ban_dang_dung


@dataclass(frozen=True, kw_only=True)
class DeXuat(_BangBoNao):
    """Chỉ dùng cho đối tượng đã có bản đang dùng; đề xuất tạo một thứ mới vào thẳng `ban_luu` ở cho_bai, mốc trống."""

    TEN = "de_xuat"

    phieu_loi: ma("phieu_loi")
    ban_luu: ma("ban_luu")  # bản được đề xuất
    ket_qua_truoc: KetQuaBo  # của bản đang dùng, trên cùng bộ ca trong cùng lượt; mốc để trống, bai_dat không xét nó
    ket_qua_sau: KetQuaBo  # của bản được đề xuất; mốc bắt buộc, lấy từ ket_qua_truoc: một nguồn sự thật
    nguoi_bam: ma("nguoi") | None = None
    luc_ap: Gio | None = None

    def luat(self):
        loi = _cap(self, "nguoi_bam", "luc_ap")
        truoc, sau = self.ket_qua_truoc, self.ket_qua_sau
        if truoc.dat_ban_dang_dung is not None:
            loi.append("ket_qua_truoc: dat_ban_dang_dung của kết quả bản đang dùng phải để trống")
        if (sau.tong, sau.an_toan_tong) != (truoc.tong, truoc.an_toan_tong):
            loi.append("ket_qua_sau: phải cùng tong, cùng an_toan_tong với ket_qua_truoc (cùng bộ ca)")
        if sau.dat_ban_dang_dung is None or sau.dat_ban_dang_dung != truoc.dat - truoc.an_toan_dat:
            loi.append("ket_qua_sau: dat_ban_dang_dung bắt buộc, bằng đúng số ca thường đúng của ket_qua_truoc")
        return loi


@dataclass(frozen=True, kw_only=True)
class CaThu(GiaTri):
    TEN = "CaThu"

    dau_vao: Chu
    mong_doi: Chu
    an_toan: DungSai  # ca an toàn (câu 227): hỏng là đã gửi sai, động tới tiền, xoá, lộ dữ liệu hay vượt quyền


def _la_doi_tuong(gt) -> bool:
    return any(ma_dung(gt, loai) for loai in LOAI_BAN_LUU)


@dataclass(frozen=True, kw_only=True)
class BoBaiNho(_BangBoNao):
    """Ít nhất `CA_TOI_THIEU` ca và có người nhận ca mới chạy được; chưa đủ thì bản mới ở lại cho_bai."""

    TEN = "bo_bai_nho"

    doi_tuong: Chu  # mã đối tượng của ban_luu
    ca: ds(CaThu)
    nguoi_nhan: ma("nguoi") | None = None  # trống là chưa ai nhận ca

    def luat(self):
        return [] if _la_doi_tuong(self.doi_tuong) else ["doi_tuong: phải là mã đối tượng của ban_luu"]


def van_tay_ban_luu(ban_luu) -> str:
    """Vân tay của bản lưu: tính trên loai, doi_tuong, noi_dung."""
    return van_tay_cua({t: getattr(ban_luu, t) for t in TRUONG_VAN_TAY_BAN_LUU})


def _loi_noi_dung(loai: str, noi_dung: str, dang_dung: bool) -> list[str]:
    """`noi_dung` của hien_chuong, quy_trinh là JSON đọc ra được đúng kiểu `HienChuong`, `QuyTrinh` ở mọi trạng thái;
    loại khác là chữ. Hiến chương còn thiếu phần vẫn lưu được (bản sửa 4), chỉ ở dang_dung thì `du_phan` phải đủ."""
    if loai not in ("hien_chuong", "quy_trinh"):
        return []
    from loi.hop_dong import m4_viec, m5_ngu_canh  # nhập ở đây vì m5 cần BanLuu của tệp này

    kieu = m5_ngu_canh.HienChuong if loai == "hien_chuong" else m4_viec.QuyTrinh
    try:
        doc = nhan(kieu, json.loads(noi_dung))
    except (ValueError, TuChoi) as e:
        return [f"noi_dung: bản lưu loại {loai} phải là JSON của kiểu {kieu.TEN} ({e})"]
    thieu = m5_ngu_canh.du_phan(doc)[1] if dang_dung and loai == "hien_chuong" else ()
    return [f"noi_dung: hiến chương còn thiếu phần {', '.join(thieu)} thì chưa sang dang_dung được"] if thieu else []


@dataclass(frozen=True, kw_only=True)
class BanLuu(BanGhi):
    """Kho bản duy nhất của hiến chương, luật, chuyên gia, kỹ năng, quy trình, cả bản đang dùng.

    Người sửa tay hay đề xuất được bấm đều vào đây ở cho_bai; bài đạt mới thành dang_dung. Chữ có gốc từ chữ lạ
    thì phải có người bấm, kể cả khi bài đạt. Mỗi đối tượng đúng một dòng dang_dung: kho kiểm lúc ghi.
    Bản sửa 4: `ket_qua_bai` bắt buộc ở dang_dung và ở đó `bai_dat` phải đúng; được có ở cho_bai (bài đã chạy, còn chờ
    người bấm) và ở khong_dat (bản bị đánh không đạt trước khi chạy bộ ca thì để trống).
    """

    TEN = "ban_luu"
    CO_CHE = "M7"
    BAN = BAN

    loai: chon(LOAI_BAN_LUU)
    doi_tuong: Chu  # mã đối tượng: giá trị của loai, gạch dưới, ULID
    so: So  # từ 1
    noi_dung: Chu
    van_tay: VanTay
    nguoi_sua: kieu_ai("nguoi", "zero")  # zero: bản do đề xuất sinh ra
    trang_thai: chon(TRANG_THAI_BAN_LUU)
    ket_qua_bai: KetQuaBo | None = None  # bắt buộc khi dang_dung
    co_goc_chu_la: DungSai  # chữ có gốc từ chữ lạ
    nguoi_bam: ma("nguoi") | None = None  # bắt buộc để sang dang_dung khi co_goc_chu_la đúng
    bu_diem_yeu: DungSai  # chỉ đúng được với loai luat; khoi.bu_diem_yeu đọc từ đây

    def luat(self):
        loi = []
        if not ma_dung(self.doi_tuong, self.loai):
            loi.append(f"doi_tuong: mã đối tượng phải là {self.loai}_ và 26 chữ ULID")
        if self.so < 1:
            loi.append("so: từ 1 trở lên")
        if self.trang_thai == "dang_dung" and self.co_goc_chu_la and self.nguoi_bam is None:
            loi.append("nguoi_bam: bản có gốc chữ lạ sang dang_dung phải có người bấm, kể cả khi bài đạt")
        if self.bu_diem_yeu and self.loai != "luat":
            loi.append("bu_diem_yeu: chỉ đúng được với loai luat")
        dang_dung = self.trang_thai == "dang_dung"
        if dang_dung and self.ket_qua_bai is None:
            loi.append("ket_qua_bai: bắt buộc khi trang_thai là dang_dung, bản nào cũng phải qua bài")
        elif dang_dung and not bai_dat(self.ket_qua_bai):
            loi.append("ket_qua_bai: bản ở dang_dung thì bai_dat phải đúng (câu 227, 228)")
        loi.extend(_loi_noi_dung(self.loai, self.noi_dung, dang_dung))
        if self.van_tay != van_tay_ban_luu(self):
            loi.append("van_tay: không khớp vân tay tính trên loai, doi_tuong, noi_dung")
        return loi


@dataclass(frozen=True, kw_only=True)
class PhieuDat(_BangHeThong):
    """Hồ sơ năng lực của một model cho một loại việc. Thiếu một ô thì không tạo được."""

    TEN = "phieu_dat"

    loai_model: chon(LOAI_MODEL)
    ban_model: Chu
    loai_viec: chon(LOAI_VIEC)
    ty_le: So  # phần nghìn, 0 tới 1000
    qua_tiem_lenh: DungSai  # bắt buộc để cầm công cụ
    do_dai_con_tot: So  # số token; ngưỡng đầy của một lượt lấy từ đây: xem `nguong_day`
    tin_cong_cu: So  # phần nghìn, 0 tới 1000
    gia_moi_viec: Tien
    do_tre: Khoang
    luc: Gio
    luc_huy: Gio | None = None

    def luat(self):
        return [f"{o}: phần nghìn, từ 0 tới {PHAN_NGHIN}" for o in ("ty_le", "tin_cong_cu")
                if getattr(self, o) > PHAN_NGHIN]


@dataclass(frozen=True, kw_only=True)
class MucMoNhom(_BangHeThong):
    """Mốc mở nhóm, tính trong kỳ đang chạy (196). Chỉ người có la_chu đổi được."""

    TEN = "muc_mo_nhom"

    viec_toi_thieu: So  # 50; không đếm việc của lượt trò chuyện (M4)
    gui_toi_thieu: So  # 20


def duoc_cam_cong_cu(phieu: PhieuDat | None, luc: int) -> bool:
    """Sai khi không có phiếu, phiếu sai hợp đồng, phiếu đã huỷ (tới `luc`), hoặc `qua_tiem_lenh` sai."""
    if type(phieu) is not PhieuDat or loi_cua(phieu):
        return False
    if phieu.luc_huy is not None and phieu.luc_huy <= luc:
        return False
    return phieu.qua_tiem_lenh is True


def nguong_day(phieu: PhieuDat | None, cua_so: int) -> int:
    """Ngưỡng đầy của một lượt, phần trăm của cửa sổ `cua_so` (số token). Không có phiếu thì 60. Có phiếu thì
    `do_dai_con_tot * 100 // cua_so`, không bao giờ quá 60: phiếu đạt chỉ hạ được ngưỡng. Ra dưới sàn `NGUONG_DAY_SAN`
    là từ chối: phiếu như vậy coi là đo hỏng, không lặng lẽ khoá mọi lời gọi (hợp đồng của phiếu không biết cửa sổ)."""
    if phieu is None:
        return NGUONG_DAY_MAC_DINH
    if type(phieu) is not PhieuDat or loi_cua(phieu) or type(cua_so) is not int or cua_so < 1:
        raise TuChoi("nguong_day: cần phiếu đạt đúng hợp đồng và cửa sổ là số nguyên từ 1")
    muc = min(NGUONG_DAY_MAC_DINH, phieu.do_dai_con_tot * 100 // cua_so)
    if muc < NGUONG_DAY_SAN:
        raise TuChoi(f"nguong_day: phiếu cho ra ngưỡng {muc}%, dưới sàn {NGUONG_DAY_SAN}%: coi là đo hỏng")
    return muc


class BoKiem(Protocol):
    """Giao diện của M7. `duoc_cam_cong_cu`, `nguong_day`, `bai_dat` là hàm thuần ở trên."""

    def kiem(self, viec: str, tieu_chi: tuple[str, ...], san_pham, luc: int) -> PhieuKiem:
        ...

    def kiem_boi_nguoi(self, nguoi: NguCanhNguoi, viec: str, san_pham, ket_qua: str, cho_sai: tuple[ChoSai, ...],
                       luc: int) -> PhieuKiem:
        """Lần người xem và nhận (phiếu chua_kiem_duoc, món soát mẫu). `ket_qua` chỉ dat, khong_dat. Ghi phiếu kiểu
        nguoi, `nguoi_kiem` là `nguoi.nguoi`, `tieu_chi` chép từ `viec.xong_khi`. Khách không gọi được."""
        ...


KIEU = (PhieuKiem, ChoSai, PhieuLoi, DeXuat, KetQuaBo, BoBaiNho, CaThu, BanLuu, PhieuDat, MucMoNhom)
