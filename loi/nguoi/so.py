"""Sổ người thật của M1 (lát 1.9): cài giao diện `SoNguoi` trên kho hệ thống do lối riêng của `loi.kho.mo` mở.

Sổ người phải mở kho hệ thống trước khi biết ai đang dùng, nên `mo_so_nguoi` đi lối riêng của tầng kho: kho trả về
không mang ngữ cảnh người nào, và tệp này không dựng sẵn ngữ cảnh nào (bản sửa 5, điểm L1 của báo cáo kiểm an toàn).
Bảng do bước đổi khuôn của kho tạo; kho thật hay kho thử do hàm `la_kho_thu` của tầng kho nói (câu 237).

- `nhan_dien(cua, dau_hieu, luc)`: tra định danh đã băm với khoá ở `cua_vao` (cửa web tra `phien`). Không rõ là ai thì
  `KhongBietLaAi`; không có giá trị mặc định nào là chủ. `tai_may` chỉ có thể đúng ở cửa web, và chỉ khi dấu hiệu nói
  vào cổng tại máy VÀ phiên mang chìa tại máy; cửa telegram, zalo_bot, khoa_ai, claude_code và mọi cửa khách luôn sai
  dù dấu hiệu nói gì, ở kho thật lẫn kho thử (phiên nối 1.9d). Dấu hiệu không mang địa chỉ nên không có gì để suy từ
  địa chỉ.
- Cổng một ngăn: trên kho thật, người không có `la_chu` chỉ vào được khi `ngan_da_xong()` đúng (lát này luôn sai), nên
  họ nhận `ChuaMo`, có vết. Trên kho thử, người thử chỉ vào được qua cổng tại máy, tức chỉ ở cửa web; riêng người có
  `la_chu` vào được từ mọi cửa của người, kể cả cổng ngoài, bằng cửa vào đã gắn cho chính mình (câu 246, 249), chỉ
  không được coi là tại máy; cửa khách của kho thử đóng như ở kho thật. Mời, đặt cấp, thêm cửa, cho phép nhóm, mở
  phiên cho người khác chủ đi qua cổng một ngăn (`ChuaMoNgan`), trang nào gọi cũng bị từ chối ở đây; trên kho thử các
  việc đó vẫn chỉ làm được ở cổng tại máy. Tạo bộ não mới chỉ làm được khi chủ ngồi ở cổng tại máy, ở kho thật
  (câu 253) lẫn kho thử (câu 252). Khoá người, thu hồi cửa vào: trên kho thật chủ làm được từ mọi cửa đã vào được;
  trên kho thử chủ làm được ở cổng tại máy và từ cửa telegram, zalo_bot (câu 252). `chon_nguon` cũng qua cổng: trên kho thật, ngăn chưa xong thì không trả
  tài khoản cho ai ngoài chủ; `chon_model` không trả model loại gia ngoài kho thử.
- Gắn thêm lối vào cho chính chủ (câu 238): ở cổng tại máy thì gắn luôn; từ ngoài thì từ chối, vì thẻ gõ mã là việc
  của lát 2.6.
- Ai chưa có `luc_thay_bao_xem` thì nhận `ChuaThayBaoXem` mang dòng cố định `DONG_BAO_XEM`; cửa vào hiện dòng đó rồi
  gọi `da_thay_bao_xem`. Câu chữ là hằng của hợp đồng M1, không có gì tắt được.
- Bộ não: lời xin `bo_nao_chon` được kiểm với `vai`, không tin. Zalo Bot chung: nhóm phải có trong `nhom_zalo_bot`
  và thuộc đúng một bộ não; nhắn riêng mà người ở nhiều bộ não, chưa chọn bằng lệnh ngắn, thì `CanChonBoNao`.
  Cửa khác: nhiều bộ não mà chưa đặt bộ não mặc định cũng `CanChonBoNao`, không đoán.
- Lần từ chối nào, lần đổi quyền nào cũng ghi một dòng vào Sổ vết của kho hệ thống trước khi trả lời hay ghi sổ.
  Dòng vết ghi trước việc chỉ được ghi sau khi mã trong lời gọi đã đúng khuôn và thứ được nhắc tới có thật (cửa vào
  còn hiệu lực, định danh chưa thuộc ai, nhóm chưa thuộc bộ não nào), để vết không nói điều không xảy ra.
- Các hàm `_them_*`, `_dat_*`, `_da_thay` ghi thẳng vào sổ, không qua cổng: chỉ tệp này gọi (một bài quét giữ). Lát
  sau cần mở phiên thì gọi `mo_phien` của lối đăng nhập (`LoiDangNhap`).
- Mở phiên không còn là hàm của Sổ người chung (phiên nối 1.9f, điểm M1 của lượt kiểm an toàn thứ hai): `mo_so_nguoi`
  trả hai thứ, Sổ người cho mọi tầng và MỘT lối đăng nhập cho bên mở sổ, tức lối khởi động của máy chủ (lát 1.10);
  lối khởi động trao lối đăng nhập cho tầng đăng nhập (lát 1.11) và không cho ai khác. Mỗi gốc dữ liệu một Sổ người
  trong một tiến trình, mỗi kho hệ thống đang mở một Sổ người; Sổ người chỉ dựng trên đúng đối tượng `Kho` do tầng
  kho trả, và mọi dấu niêm nó đóng gắn với đường thật của gốc đó.
- Hàm hẹp của lối đăng nhập (phiên nối 1.9i, bản sửa 6): tầng đăng nhập không có đường nào tới kho hệ thống, nên băm
  mật khẩu, bí mật hai lớp, mã dự phòng, sổ khoá tạm, đường dẫn cấp lại, hạn, chạm, thu hồi phiên và dòng vết loại
  dang_nhap đều đi qua `LoiDangNhap`. Băm mật khẩu và bí mật hai lớp được mã hoá trước khi cất, bằng khoá 32 byte
  mà lối khởi động đưa vào `mo_so_nguoi` (khoá con riêng của khoá của lõi; tệp này không tự lấy khoá ở đâu cả), và
  không ra khỏi tệp này ở dạng đọc được: phép so nhận một hàm so của tầng đăng nhập và chỉ trả đúng hay sai. Phiên
  web có hạn, tính từ ô `luc_cuoi`; `nhan_dien` không nhận phiên quá hạn; khoá một người thì mọi phiên của người đó
  bị thu hồi trong cùng giao dịch.

Giờ (`luc`) và mã do bên gọi đưa. Khoá băm định danh do bên gọi đưa (nguồn khoá là việc của kho khoá). Hai khe để lát
sau cắm: `tra_khach` (hồ sơ khách, Phần 12) và `thanh_vien_nhom` (kênh cho biết ai đang ở trong nhóm).
"""

import dataclasses
import hashlib
import hmac
import json
import secrets
import sqlite3
import unicodedata
import weakref
from contextlib import contextmanager
from types import MappingProxyType

from loi.hop_dong.chung import CAP, CAP_NGU_CANH, HANG, LOAI_VIEC, NGAY, Ai, Model, TuChoi, kiem, ma_dung, xuat
from loi.hop_dong.cua import CUA, CUA_BO_CHAY, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m1_nguoi import (DONG_BAO_XEM, BoNao, CanChonBoNao, ChuaMo, ChuaThayBaoXem, CuaVao, DauHieu, Goi,
                                   KhongBietLaAi, KhongCoNguon, ModelBoNao, ModelDaChon, NguCanhNguoi, Nguoi, Nhom,
                                   NhomZaloBot, Phien, TaiKhoan, Vai)
from loi.hop_dong.m1_nguoi import kiem_dau
from loi.hop_dong.m1_nguoi import dong_dau  # chỉ tệp này của sản phẩm được gọi hàm đóng dấu (bài quét giữ)
from loi.hop_dong.m8_vet import DongVetMoi
from loi.hop_dong.ngan import ngan_chay_duoc
from loi.kho import mo
from loi.kho.noi import NoiDuLieu
from loi.nguoi import bang
from loi.nguoi.cong_ngan import CongNgan
from loi.vet.so import SoVetThat

KHOA_BAM_NGAN_NHAT = 32  # byte
CUA_CO_NHOM = ("telegram", "zalo_bot")
CUA_SIET_TU_XA = ("telegram", "zalo_bot")  # câu 252: trên kho thử, chủ lấy bớt quyền được từ Telegram, Zalo
HAN_PHIEN = 30 * 24 * 3600 * 1000  # mili giây: phiên web không được chạm quá ngần này thì `nhan_dien` không nhận
HAN_CAP_LAI = 24 * 3600 * 1000  # mili giây: đường dẫn cấp lại sống 24 giờ
KHOA_DANG_NHAP_DAI = 32  # byte: khoá mã hoá băm mật khẩu và bí mật hai lớp, do lối khởi động đưa
DAI_NHAT_CAT = 2048  # ký tự: chuỗi băm, bí mật, mã, địa chỉ mà tầng đăng nhập đưa để cất hay tra
NHIEU_NHAT_MA_DU_PHONG = 20
THEO_KHOA_TAM = ("nguoi", "dia_chi")  # sổ khoá tạm đếm lần sai theo người và theo địa chỉ
# Lý do một lần đăng nhập không đạt, danh sách ĐÓNG: chữ tự do không có đường vào dòng vết loại dang_nhap.
LY_DO_HONG = ("sai_mat_khau", "sai_hai_lop", "khoa_tam", "khong_ro_ai", "chua_mo")
# Câu báo khi mời một người mà tên trùng tên đăng nhập của người đã có (lát 1.11: tên đăng nhập là tên của người).
CAU_TRUNG_TEN = ("Đã có người mang tên này. Tên cũng là tên đăng nhập, không phân biệt chữ hoa, chữ thường và "
                 "khoảng trắng thừa, nên mỗi người phải có một tên riêng. Hãy đặt một tên khác.")
# Gói mà `tat_hai_lop` đặt thay bí mật hai lớp: không phải một bí mật (bí mật là chữ hoa và số), nên tầng đăng nhập
# nhận ra người này không còn bật hai lớp. Không dòng nào của bảng `hai_lop` bị xoá.
HAI_LOP_DA_TAT = "da_tat"
# Lát 1.14. Công tắc tại máy của câu 266: Chủ bật thì Zero mở cho người khác Chủ dù chưa có ngăn riêng; tắt thì cổng
# một ngăn như cũ. Nằm ở bảng `cong_tac_tai_may` của kho hệ thống (bước đổi khuôn 0005), dòng mang tên dưới đây.
CONG_TAC_MOI_NGUOI = "moi_nguoi"
HAN_XOA_RIENG = 90 * NGAY  # câu 195: người nghỉ thì 90 ngày sau mới xoá phần riêng
# `DONG_BAO_XEM`, `ChuaThayBaoXem`, `KhongBietLaAi` là của hợp đồng M1; tệp này nhập lại, không khai lần hai.
__all__ = ("DONG_BAO_XEM", "DUONG", "HAN_CAP_LAI", "HAN_PHIEN", "LY_DO_HONG", "THEO_KHOA_TAM", "ChuaMoNgan",
           "ChuaThayBaoXem", "KhongBietLaAi", "LoiDangNhap", "NhomChuaChoPhep", "SoNguoiThat", "dung_chu_dau_tien",
           "mo_so_nguoi", "nhom_co_nguoi_chua_khai")
_KHO_DA_CO_SO = weakref.WeakValueDictionary()  # số danh tính của `Kho` ra chính `Kho` đã có một Sổ người dựng trên nó
_CHI_LUC_MO_SO = object()  # vật chỉ `mo_so_nguoi` đưa ra: không có nó thì không dựng được lối đăng nhập
# Sổ kín: ĐÚNG đối tượng lối đăng nhập đã phát ra Sổ người của nó. Lối đăng nhập không giữ Sổ người ở ô nào của nó.
_SO_CUA_LOI = weakref.WeakKeyDictionary()
# Sổ kín thứ hai, cũng theo danh tính: khoá mã hoá đăng nhập của đúng lối đã phát. Không nằm ở ô nào của lối hay của
# Sổ người, không hàm nào trả ra.
_KHOA_CUA_LOI = weakref.WeakKeyDictionary()
# Mọi hàm công khai của `SoNguoiThat` phải có tên ở đây; bài T1.37 quét theo bảng này, hàm mới chưa xếp loại là đỏ.
# cua_vao: nhận người ở một cửa. doi_nguoi_khac: mời, đặt cấp, mở cửa cho người khác chủ, đi qua cổng một ngăn.
# siet: chỉ lấy bớt quyền. cua_minh: việc của chính người gọi. doc: chỉ đọc.
# chi_tai_may: việc của chính Chủ mà chỉ làm được khi Chủ ngồi ở cổng tại máy, ở kho thật lẫn kho thử (câu 253, 252).
DUONG = MappingProxyType({
    "nhan_dien": "cua_vao", "da_thay_bao_xem": "cua_vao", "chon_bo_nao": "cua_vao",
    "moi": "doi_nguoi_khac", "dat_cap": "doi_nguoi_khac", "them_cua_vao": "doi_nguoi_khac",
    "cho_nhom_zalo": "doi_nguoi_khac",
    "khoa_nguoi": "siet", "thu_hoi_cua_vao": "siet",
    "tao_bo_nao": "chi_tai_may", "dat_bo_nao_mac_dinh": "cua_minh",
    "bo_nao_mac_dinh": "doc", "vai_cua": "doc", "theo_bo_nao": "doc", "chon_nguon": "doc", "chon_model": "doc",
    "ngan_da_xong": "doc", "kiem_so_vet": "doc", "loai_cua_vao": "doc",
    # lát 1.14: công tắc tại máy của câu 266 (việc của chính Chủ; bên trong còn đòi cổng tại máy như `tao_bo_nao`),
    # trang Người và cấp, người nghỉ (câu 195)
    "cong_tac_moi_nguoi": "doc", "dat_cong_tac_moi_nguoi": "cua_minh", "nguoi_va_cap": "doc",
    "cho_nghi": "siet", "mo_lai": "doi_nguoi_khac", "nguoi_nghi_toi_han": "doc", "sap_don_rieng": "doc",
    "ghi_da_don_rieng": "siet"})


class ChuaMoNgan(TuChoi):
    """Việc bị cổng một ngăn từ chối: Zero chưa mở cho ai ngoài chủ (câu 219, 220)."""


class NhomChuaChoPhep(TuChoi):
    """Nhóm Zalo Bot chưa có trong danh sách chủ cho phép: bot im."""


@dataclasses.dataclass(frozen=True)
class _DaVao:
    nguoi: Nguoi
    phien: str  # mã phien với cửa web, mã cua_vao với cửa khác
    dang_chon: str | None
    tai_may: bool


@dataclasses.dataclass(frozen=True)
class _KhachVao:
    khach: str
    bo_nao: str
    hoi_thoai: str
    tai_may: bool


def nhom_co_nguoi_chua_khai(nhom: Nhom) -> bool:
    """Nhóm có người chưa khai trong sổ thì cấp thấp nhất của nhóm là khach."""
    return nhom.cap_thap_nhat == "khach"


def _tai_may(cua: str, dau_hieu: DauHieu) -> bool:
    """`tai_may` chỉ có thể đúng ở cửa web, khi vào cổng tại máy VÀ phiên mang chìa tại máy. Cổng tại máy là lối mở
    trang Zero trên máy: Telegram, Zalo, khoá AI, Claude Code và cửa khách không bao giờ là tại máy."""
    return cua == "web" and dau_hieu.cong == "tai_may" and dau_hieu.co_chia_tai_may is True


def _json(gt) -> str:
    return json.dumps(xuat(gt), sort_keys=True, ensure_ascii=False, separators=(",", ":"))


class SoNguoiThat:
    def __init__(self, kho, sinh_ma, so_vet, khoa_bam, tra_khach=None, thanh_vien_nhom=None):
        if (not mo.la_kho_da_mo(kho) or kho.loai != "he_thong" or kho.so_nguoi_mo is not True
                or kho.ma_nguoi is not None or not callable(sinh_ma)
                or not callable(getattr(so_vet, "ghi", None)) or type(khoa_bam) is not bytes
                or len(khoa_bam) < KHOA_BAM_NGAN_NHAT
                or not all(k is None or callable(k) for k in (tra_khach, thanh_vien_nhom))):
            raise TuChoi("Sổ người: cần kho hệ thống do lối riêng của Sổ người mở (không mang ngữ cảnh người nào), "
                         "hàm sinh mã, Sổ vết, và khoá băm ít nhất 32 byte")
        if _KHO_DA_CO_SO.get(id(kho)) is kho:
            raise TuChoi("Sổ người: kho hệ thống này đã có một Sổ người, không dựng Sổ người thứ hai trên cùng một kho")
        _KHO_DA_CO_SO[id(kho)] = kho
        self._kho, self._so_vet, self._ma, self._khoa = kho, so_vet, sinh_ma, khoa_bam
        self._tra_khach, self._tv_nhom, self._cong = tra_khach, thanh_vien_nhom, CongNgan(kho)

    # ---------- đồ dùng bên trong ----------

    @property
    def kho_thu(self) -> bool:
        """Kho thật hay kho thử: chỉ hỏi hàm của tầng kho (câu 237), không nhìn tên thư mục."""
        return mo.la_kho_thu(self._kho)

    def ngan_da_xong(self) -> bool:
        return self._cong.ngan_da_xong()

    @contextmanager
    def _giao_dich(self):
        nd = self._kho.nd
        nd.execute("BEGIN IMMEDIATE")
        try:
            yield nd
            nd.execute("COMMIT")
        except BaseException:
            try:
                nd.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

    def _bam(self, loai: str, tho: str) -> str:
        return hmac.new(self._khoa, f"{loai}\0{tho}".encode("utf-8"), hashlib.sha256).hexdigest()

    def _vet(self, loai: str, ai: Ai, cua: str, chu: str, luc: int) -> None:
        self._so_vet.ghi(DongVetMoi(nguoi=ai, cua=cua, loai=loai, ban_hien_chuong=0, ban_cong_cu=0,
                                   noi_dung_da_che=chu), luc)

    def _chua_mo(self, ai: Ai, cua: str, chu: str, luc: int) -> ChuaMo:
        self._vet("tu_choi_vao", ai, cua, chu, luc)
        return ChuaMo()

    def _la(self, cua: str, luc: int, chu: str = "không rõ là ai") -> KhongBietLaAi:
        self._vet("tu_choi_vao", Ai(loai="zero"), cua, f"Từ chối ở cửa {cua}: {chu}", luc)
        return KhongBietLaAi(f"nhan_dien: {chu}")

    def _cho_vao(self, la_chu: bool, tai_may: bool) -> bool:
        """Cổng một ngăn. Kho thử: chỉ qua cổng tại máy (riêng việc NHẬN chủ ở cửa của người thì `_vao` nới thêm,
        câu 246, 249). Kho thật: chủ, hoặc khi ngăn đã xong."""
        if self.kho_thu:
            return tai_may is True
        return la_chu is True or self._cong.ngan_da_xong() is True or self._cong_tac_bat()

    def _cong_tac_bat(self) -> bool:
        """Công tắc tại máy của câu 266 đang bật hay không. Đọc không được (mất bảng, dòng hỏng) thì coi là tắt."""
        try:
            hang = self._kho.nd.execute("SELECT bat FROM cong_tac_tai_may WHERE ten = ?",
                                        (CONG_TAC_MOI_NGUOI,)).fetchone()
        except sqlite3.Error:
            return False
        return hang is not None and hang[0] == 1

    def _nguoi(self, ma_nguoi) -> Nguoi | None:
        return bang.mot(self._kho.nd, Nguoi, "ma = ?", (ma_nguoi,)) if ma_dung(ma_nguoi, "nguoi") else None

    def _chu(self) -> Nguoi | None:
        return bang.mot(self._kho.nd, Nguoi, "la_chu = 1")

    def _co_bo_nao(self, bo_nao) -> bool:
        return ma_dung(bo_nao, "bo_nao") and bool(bang.doc(self._kho.nd, BoNao, "ma = ?", (bo_nao,)))

    def _cap_theo_bo_nao(self, ng: Nguoi) -> dict:
        """Bộ não ra cấp của một người. Chủ có cấp chu ở mọi bộ não; người khác lấy từ `vai`."""
        if ng.la_chu:
            return {b.ma: "chu" for b in bang.doc(self._kho.nd, BoNao)}
        return {v.bo_nao: v.cap for v in bang.doc(self._kho.nd, Vai, "nguoi = ?", (ng.ma,))}

    def _vao(self, cua, dau_hieu, luc):
        """Tra người ở một cửa rồi qua cổng một ngăn. Trả `_DaVao`, `_KhachVao`, hoặc `ChuaMo` (đã ghi vết)."""
        if type(cua) is not str or cua not in CUA or type(dau_hieu) is not DauHieu or type(luc) is not int:
            raise TuChoi("nhan_dien: cửa lạ, dấu hiệu sai kiểu hoặc giờ sai")
        kiem(dau_hieu)
        tai_may = _tai_may(cua, dau_hieu)
        if cua == CUA_BO_CHAY:
            raise self._la(cua, luc, "bộ chạy bài chưa có đường nhận ở lát này")
        if cua in CUA_KHACH:
            if not self._cho_vao(False, tai_may):
                return self._chua_mo(Ai(loai="zero"), cua, f"Cửa khách {cua}: Zero chưa mở cho ai ngoài chủ", luc)
            kq = self._tra_khach(cua, dau_hieu.dinh_danh) if self._tra_khach is not None else None
            if type(kq) is not tuple or len(kq) != 3:
                raise self._la(cua, luc)
            return _KhachVao(*kq, tai_may)
        nd, vt = self._kho.nd, self._bam(cua, dau_hieu.dinh_danh)
        if cua == "web":
            hang = nd.execute("SELECT ma, nguoi, NULL, luc_cuoi, luc_thu_hoi FROM phien WHERE van_tay_phien = ?",
                              (vt,)).fetchone()
            # phiên nối 1.9i: phiên đã thu hồi hay quá hạn (tính từ lần chạm cuối) không nhận ra ai, kể cả khi người
            # của phiên đã bị khoá: lời từ chối không nói gì về người đó
            if hang is not None and hang[4] is not None:
                raise self._la(cua, luc, "phiên đã thu hồi")
            if hang is not None and luc - hang[3] > HAN_PHIEN:
                raise self._la(cua, luc, "phiên đã quá hạn")
        else:
            hang = nd.execute("SELECT ma, nguoi, bo_nao_dang_chon FROM cua_vao WHERE loai = ? AND dinh_danh = ? "
                              "AND luc_thu_hoi IS NULL", (cua, vt)).fetchone()
        ng = self._nguoi(hang[1]) if hang else None
        if ng is None:
            raise self._la(cua, luc)
        ai = Ai(loai="nguoi", ma=ng.ma)
        if ng.trang_thai != "dang_dung":
            self._vet("tu_choi_vao", ai, cua, f"Người {ng.ma} đang ở trạng thái {ng.trang_thai}: không vào được", luc)
            raise TuChoi("nhan_dien: người này đã bị khoá hoặc đã nghỉ")
        # Câu 246, 249: nhánh duy nhất thêm cho kho thử là người có la_chu vào được từ mọi cửa của người.
        if not (self._cho_vao(ng.la_chu, tai_may) or (self.kho_thu and ng.la_chu is True)):
            ly_do = "kho thử chỉ nhận người thử qua cổng tại máy" if self.kho_thu else "Zero chưa mở cho ai ngoài chủ"
            return self._chua_mo(ai, cua, f"Người {ng.ma} ở cửa {cua}: {ly_do}", luc)
        return _DaVao(ng, hang[0], hang[2], tai_may)

    def _nguoi_vao(self, cua, dau_hieu, luc, viec: str) -> _DaVao:
        vao = self._vao(cua, dau_hieu, luc)
        if type(vao) is ChuaMo:
            raise ChuaMoNgan(f"{viec}: Zero chưa mở cho người này")
        if type(vao) is not _DaVao:
            raise TuChoi(f"{viec}: cửa khách không có việc này")
        return vao

    def _bo_nao_cua(self, vao: _DaVao, cua: str, dau_hieu: DauHieu, luc: int):
        """Bộ não của lượt này, hoặc `CanChonBoNao`. Lời xin và nhóm đều được kiểm với `vai`."""
        ng, chon = vao.nguoi, dau_hieu.bo_nao_chon
        cap, ai = self._cap_theo_bo_nao(ng), Ai(loai="nguoi", ma=vao.nguoi.ma)
        if cua == "zalo_bot" and dau_hieu.nhom is not None:
            hang = self._kho.nd.execute("SELECT bo_nao FROM nhom_zalo_bot WHERE ma_nhom = ? AND luc_bo IS NULL",
                                       (self._bam("nhom_zalo_bot", dau_hieu.nhom),)).fetchone()
            if hang is None:
                self._vet("tu_choi_vao", ai, cua, "Nhóm Zalo Bot chưa có trong danh sách cho phép: bot im", luc)
                raise NhomChuaChoPhep("nhan_dien: nhóm chưa có trong danh sách cho phép")
            if chon is not None and chon != hang[0]:
                raise TuChoi("nhan_dien: nhóm này thuộc bộ não khác với bộ não xin vào")
            chon = hang[0]
        if chon is not None:
            if chon not in cap:
                self._vet("tu_choi_vao", ai, cua, f"Người {ng.ma} xin vào bộ não {chon} mà không có vai ở đó", luc)
                raise TuChoi("nhan_dien: người này không có vai ở bộ não xin vào")
            return chon
        if not cap:
            raise TuChoi("nhan_dien: người này chưa thuộc bộ não nào")
        if len(cap) == 1:
            return next(iter(cap))
        nho = vao.dang_chon if cua == "zalo_bot" else self.bo_nao_mac_dinh(ng.ma)
        return nho if nho in cap else kiem(CanChonBoNao(nguoi=ng.ma, bo_nao=tuple(cap)))

    def _nhom(self, cua: str, dau_hieu: DauHieu, ma_nguoi: str, cap: str, bo_nao: str) -> Nhom | None:
        """Người đã khai trong nhóm và cấp thấp nhất. Không biết ai trong nhóm thì coi như có người chưa khai."""
        if dau_hieu.nhom is None or cua not in CUA_CO_NHOM:
            return None
        da_khai, co_la = {ma_nguoi: cap}, True
        trong_nhom = self._tv_nhom(cua, dau_hieu.nhom) if self._tv_nhom is not None else None
        if trong_nhom is not None:
            co_la = False
            for tho in trong_nhom:
                hang = self._kho.nd.execute("SELECT nguoi FROM cua_vao WHERE loai = ? AND dinh_danh = ? "
                                           "AND luc_thu_hoi IS NULL", (cua, self._bam(cua, str(tho)))).fetchone()
                ng = self._nguoi(hang[0]) if hang else None
                cap_ho = self._cap_theo_bo_nao(ng).get(bo_nao) if ng and ng.trang_thai == "dang_dung" else None
                if cap_ho is None:
                    co_la = True
                else:
                    da_khai[ng.ma] = cap_ho
        thap = "khach" if co_la else max(da_khai.values(), key=CAP_NGU_CANH.index)
        return Nhom(nguoi=tuple(da_khai), cap_thap_nhat=thap)

    def _duoc_doi(self, nguoi_bam: NguCanhNguoi, nguoi_dich, viec: str, luc: int,
                  loai: str = "doi_nguoi_khac") -> Nguoi:
        """Chỉ chủ đổi được sổ. Đổi cho người khác chủ thì phải qua cổng một ngăn; `nguoi_dich` trống là người mới.
        Mời, đặt cấp, mở cửa, cho phép nhóm cho người khác chủ chỉ làm được khi chủ ngồi ở cổng tại máy, ở kho thật
        lẫn kho thử, cả khi ngăn đã xong (bản sửa 5; NÊN SỬA 1 của lượt kiểm an toàn thứ hai).
        `loai` là loại của hàm gọi trong bảng `DUONG` (bản sửa 6). `chi_tai_may` (tạo bộ não): chủ cũng phải ngồi ở
        cổng tại máy, kho nào cũng vậy (câu 253). `siet` (khoá người, thu hồi cửa vào): nhánh duy nhất thêm cho kho
        thử là chủ làm được từ cửa telegram, zalo_bot (câu 252); ô `cua` đọc từ ngữ cảnh đã qua phép kiểm dấu."""
        if type(nguoi_bam) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi(f"{viec}: phải đưa ra NguCanhNguoi của người bấm và giờ")
        kiem(kiem_dau(nguoi_bam, self._kho.goc))  # dấu niêm, của đúng gốc này, trước khi tin ô nào của ngữ cảnh
        chu = self._chu()
        if chu is None or nguoi_bam.cap != "chu" or nguoi_bam.nguoi != chu.ma or chu.trang_thai != "dang_dung":
            raise TuChoi(f"{viec}: chỉ chủ hệ thống làm được")
        siet_tu_xa = loai == "siet" and self.kho_thu and nguoi_bam.cua in CUA_SIET_TU_XA
        if not (siet_tu_xa or self._cho_vao(nguoi_dich == chu.ma, nguoi_bam.tai_may)):
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=chu.ma), nguoi_bam.cua,
                      f"{viec} cho người khác chủ: Zero chưa mở cho ai ngoài chủ", luc)
            raise ChuaMoNgan(f"{viec}: Zero chưa mở cho ai ngoài chủ")
        if loai == "chi_tai_may" and nguoi_bam.tai_may is not True:
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=chu.ma), nguoi_bam.cua,
                      f"{viec} từ ngoài cổng tại máy: không làm", luc)
            raise TuChoi(f"{viec}: chỉ làm được khi chủ ngồi ở cổng tại máy")
        if nguoi_dich != chu.ma and nguoi_bam.tai_may is not True:
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=chu.ma), nguoi_bam.cua,
                      f"{viec} cho người khác chủ từ ngoài cổng tại máy: không làm", luc)
            raise TuChoi(f"{viec}: việc cấp quyền cho người khác chủ chỉ làm được khi chủ ngồi ở cổng tại máy")
        return chu

    def _con_mo(self, ng: Nguoi, nguoi: NguCanhNguoi, viec: str, luc: int) -> None:
        """Một ngữ cảnh có sẵn không vượt được cổng một ngăn: trên kho thật, người khác chủ vẫn bị từ chối, có vết."""
        if not self.kho_thu and not self._cho_vao(ng.la_chu, False):
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=ng.ma), nguoi.cua,
                      f"{viec}: Zero chưa mở cho người {ng.ma}", luc)
            raise ChuaMoNgan(f"{viec}: Zero chưa mở cho người này")

    def _tra_lai(self, nguoi, viec: str, luc) -> Nguoi:
        """Tra lại sổ cho một ngữ cảnh do bên gọi đưa, không tin ô `cap` của nó (quyền xem dùng; điểm L2 của báo
        cáo kiểm an toàn). Người phải còn trong sổ và đang dùng; qua cùng cổng một ngăn như `theo_bo_nao`; và cấp
        ghi trong ngữ cảnh phải đúng là cấp sổ ĐANG ghi cho người đó ở bộ não đó (`la_chu` thật, hoặc dòng `vai`
        của đúng bộ não). Ngữ cảnh tự khai, hay lấy từ trước khi bị hạ cấp, bỏ vai, khoá, đều bị từ chối: phải
        nhận diện lại. Trả dòng người của sổ."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi(f"{viec}: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        ng = self._nguoi(kiem(kiem_dau(nguoi, self._kho.goc)).nguoi)  # dấu niêm trước khi tra sổ
        if ng is None or ng.trang_thai != "dang_dung":
            raise TuChoi(f"{viec}: không có người này trong sổ, hoặc đã bị khoá")
        self._con_mo(ng, nguoi, viec, luc)
        if self._cap_theo_bo_nao(ng).get(nguoi.bo_nao) != nguoi.cap:
            raise TuChoi(f"{viec}: cấp hay bộ não trong ngữ cảnh không khớp sổ, phải nhận diện lại")
        return ng

    def _doi_quyen(self, nguoi_bam: NguCanhNguoi, chu: str, luc: int, loai: str = "doi_quyen") -> None:
        self._vet(loai, Ai(loai="nguoi", ma=nguoi_bam.nguoi), nguoi_bam.cua, chu, luc)

    # ---------- ghi thẳng vào sổ: dùng bên trong, không qua cổng ----------

    def _them_nguoi(self, ten: str, luc: int) -> Nguoi:
        return bang.them(self._kho.nd, Nguoi(ma=self._ma("nguoi"), luc_tao=luc, ban=Nguoi.BAN, ten=ten,
                                            trang_thai="dang_dung", la_chu=False, hai_lop=False))

    def _dat_vai(self, nguoi: str, bo_nao: str, cap: str, luc: int, bat_tat=(), truc_kenh=()) -> Vai:
        nd = self._kho.nd
        cu = bang.mot(nd, Vai, "nguoi = ? AND bo_nao = ?", (nguoi, bo_nao))
        moi = kiem(Vai(ma=cu.ma if cu else self._ma("vai"), luc_tao=cu.luc_tao if cu else luc, ban=Vai.BAN,
                       nguoi=nguoi, bo_nao=bo_nao, cap=cap, bat_tat=tuple(bat_tat), truc_kenh=tuple(truc_kenh)))
        if cu is None:
            return bang.them(nd, moi)
        nd.execute("UPDATE vai SET cap = ?, bat_tat = ?, truc_kenh = ? WHERE ma = ?",
                   (cap, _json(moi.bat_tat), _json(moi.truc_kenh), cu.ma))
        return moi

    def _them_cua(self, nguoi: str, loai: str, tho: str, luc: int) -> str:
        dong = CuaVao(ma=self._ma("cua_vao"), luc_tao=luc, ban=CuaVao.BAN, nguoi=nguoi, loai=loai,
                      dinh_danh=self._bam(loai, tho))
        try:
            return bang.them(self._kho.nd, dong).ma
        except sqlite3.IntegrityError as e:
            raise TuChoi("cửa vào: định danh này ở cửa này đã thuộc một người") from e

    def _them_phien(self, nguoi: str, tho: str, thiet_bi: str, luc: int) -> str:
        return bang.them(self._kho.nd, Phien(ma=self._ma("phien"), luc_tao=luc, ban=Phien.BAN, nguoi=nguoi,
                                            van_tay_phien=self._bam("web", tho), thiet_bi=thiet_bi, luc_cuoi=luc)).ma

    def _da_thay(self, nguoi: str, luc: int) -> None:
        self._kho.nd.execute("UPDATE nguoi SET luc_thay_bao_xem = ? WHERE ma = ? AND luc_thay_bao_xem IS NULL",
                            (luc, nguoi))

    def _dat_model(self, bo_nao, nguoi, model: Model, luc: int) -> None:
        bang.them(self._kho.nd, ModelBoNao(ma=self._ma("model_bo_nao"), luc_tao=luc, ban=ModelBoNao.BAN,
                                          bo_nao=bo_nao, nguoi=nguoi, model_chinh=model))

    # ---------- cửa vào ----------

    def nhan_dien(self, cua, dau_hieu, luc):
        vao = self._vao(cua, dau_hieu, luc)
        if type(vao) is ChuaMo:
            return vao
        if type(vao) is _KhachVao:
            return dong_dau(kiem(NguCanhNguoi(nguoi=vao.khach, cap="khach", bo_nao=vao.bo_nao, cua=cua,
                                              tai_may=vao.tai_may, phien=vao.hoi_thoai)), self._kho.goc)
        ng = vao.nguoi
        if ng.luc_thay_bao_xem is None:
            raise ChuaThayBaoXem(ng.ma)
        bo_nao = self._bo_nao_cua(vao, cua, dau_hieu, luc)
        if type(bo_nao) is CanChonBoNao:
            return bo_nao
        cap = self._cap_theo_bo_nao(ng)[bo_nao]
        return dong_dau(kiem(NguCanhNguoi(nguoi=ng.ma, cap=cap, bo_nao=bo_nao, cua=cua, tai_may=vao.tai_may,
                                          phien=vao.phien, nhom=self._nhom(cua, dau_hieu, ng.ma, cap, bo_nao))),
                        self._kho.goc)

    def da_thay_bao_xem(self, cua, dau_hieu, luc) -> int:
        """Cửa vào gọi sau khi đã hiện `DONG_BAO_XEM` cho đúng người này. Trả giờ đã thấy; lần đầu mới ghi."""
        ng = self._nguoi_vao(cua, dau_hieu, luc, "ghi đã thấy dòng báo").nguoi
        if ng.luc_thay_bao_xem is not None:
            return ng.luc_thay_bao_xem
        self._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), cua,
                  f"Người {ng.ma} đã thấy dòng báo quyền xem ở cửa {cua}", luc)
        self._da_thay(ng.ma, luc)
        return luc

    def chon_bo_nao(self, cua, dau_hieu, bo_nao, luc):
        """Lệnh ngắn ở Zalo Bot chung: người ở nhiều bộ não chọn bộ não cho cửa của mình."""
        vao = self._nguoi_vao(cua, dau_hieu, luc, "chọn bộ não")
        if cua != "zalo_bot":
            raise TuChoi("chọn bộ não bằng lệnh ngắn: chỉ có ở cửa zalo_bot")
        if vao.nguoi.luc_thay_bao_xem is None:
            raise ChuaThayBaoXem(vao.nguoi.ma)
        if bo_nao not in self._cap_theo_bo_nao(vao.nguoi):
            raise TuChoi("chọn bộ não: người này không có vai ở bộ não đó")
        self._kho.nd.execute("UPDATE cua_vao SET bo_nao_dang_chon = ? WHERE ma = ?", (bo_nao, vao.phien))
        return self.nhan_dien(cua, dataclasses.replace(dau_hieu, nhom=None, bo_nao_chon=None), luc)

    # ---------- mời, đặt cấp, mở cửa cho người khác chủ: qua cổng một ngăn ----------

    def moi(self, nguoi_bam: NguCanhNguoi, ten, bo_nao, cap, luc) -> str:
        """Thêm một người mới với một vai ở một bộ não. Trả mã người."""
        self._duoc_doi(nguoi_bam, None, "mời người", luc)
        if type(ten) is not str or not ten.strip() or cap not in CAP or not self._co_bo_nao(bo_nao):
            raise TuChoi("mời người: tên, cấp hay bộ não không đúng")
        chuan = _chuan_ten(ten)  # lát 1.11: tên là tên đăng nhập, hai người trùng tên thì cả hai không đăng nhập được
        if any(_chuan_ten(n.ten) == chuan for n in bang.doc(self._kho.nd, Nguoi)):
            raise TuChoi(CAU_TRUNG_TEN)
        self._doi_quyen(nguoi_bam, f"Mời một người mới vào bộ não {bo_nao} với cấp {cap}", luc)
        with self._giao_dich():
            ng = self._them_nguoi(ten, luc)
            self._dat_vai(ng.ma, bo_nao, cap, luc)
        return ng.ma

    def dat_cap(self, nguoi_bam: NguCanhNguoi, nguoi, bo_nao, cap, luc, bat_tat=(), truc_kenh=()) -> Vai:
        """Đặt cấp và quyền bật tắt riêng của một người ở một bộ não. Có hiệu lực ở lần nhận kế tiếp."""
        self._duoc_doi(nguoi_bam, nguoi, "đặt cấp", luc)
        ng = self._nguoi(nguoi)
        if ng is None or ng.la_chu or cap not in CAP or not self._co_bo_nao(bo_nao):
            raise TuChoi("đặt cấp: người, cấp hay bộ não không đúng; chủ không có dòng vai")
        kiem(Vai(ma="vai_" + "0" * 26, luc_tao=luc, ban=Vai.BAN, nguoi=nguoi, bo_nao=bo_nao, cap=cap,
                 bat_tat=tuple(bat_tat), truc_kenh=tuple(truc_kenh)))
        self._doi_quyen(nguoi_bam, f"Đặt cấp {cap} cho người {nguoi} ở bộ não {bo_nao}", luc)
        with self._giao_dich():
            return self._dat_vai(nguoi, bo_nao, cap, luc, bat_tat, truc_kenh)

    def them_cua_vao(self, nguoi_bam: NguCanhNguoi, nguoi, loai, dinh_danh, luc) -> str:
        """Gắn một định danh ở một cửa (Telegram, Zalo Bot, khoá AI, Claude Code) cho một người. Trả mã cửa vào.
        Gắn cho chính chủ (câu 238): chỉ ở cổng tại máy; từ ngoài thì từ chối, có vết, tới khi lát 2.6 có thẻ gõ mã."""
        chu = self._duoc_doi(nguoi_bam, nguoi, "thêm cửa vào", luc)
        if nguoi == chu.ma and nguoi_bam.tai_may is not True:
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=chu.ma), nguoi_bam.cua,
                      "Thêm cửa vào cho chính chủ từ ngoài cổng tại máy: chưa có thẻ gõ mã, không gắn", luc)
            raise TuChoi("thêm cửa vào cho chính chủ: chỉ gắn được ở cổng tại máy; từ ngoài phải gõ mã trên thẻ, "
                         "chưa có ở bản này")
        if (self._nguoi(nguoi) is None or loai not in CUA_NGUOI or loai == "web" or type(dinh_danh) is not str
                or not dinh_danh.strip()):
            raise TuChoi("thêm cửa vào: người, cửa hay định danh không đúng; cửa web đi qua phiên đăng nhập")
        if self._kho.nd.execute("SELECT 1 FROM cua_vao WHERE loai = ? AND dinh_danh = ? AND luc_thu_hoi IS NULL",
                               (loai, self._bam(loai, dinh_danh))).fetchone() is not None:
            raise TuChoi("cửa vào: định danh này ở cửa này đã thuộc một người")  # chưa ghi vết: việc không xảy ra
        self._doi_quyen(nguoi_bam, f"Thêm cửa {loai} cho người {nguoi}", luc)
        return self._them_cua(nguoi, loai, dinh_danh, luc)

    def cho_nhom_zalo(self, nguoi_bam: NguCanhNguoi, nhom, bo_nao, luc) -> str:
        """Cho phép một nhóm Zalo Bot, gắn nhóm với đúng một bộ não."""
        chu = self._duoc_doi(nguoi_bam, None, "cho phép nhóm Zalo Bot", luc)
        if type(nhom) is not str or not nhom.strip() or not self._co_bo_nao(bo_nao):
            raise TuChoi("cho phép nhóm Zalo Bot: mã nhóm hay bộ não không đúng")
        if self._kho.nd.execute("SELECT 1 FROM nhom_zalo_bot WHERE ma_nhom = ? AND luc_bo IS NULL",
                               (self._bam("nhom_zalo_bot", nhom),)).fetchone() is not None:
            raise TuChoi("cho phép nhóm Zalo Bot: nhóm này đã thuộc một bộ não")  # chưa ghi vết: việc không xảy ra
        self._doi_quyen(nguoi_bam, f"Cho phép một nhóm Zalo Bot vào bộ não {bo_nao}", luc)
        dong = NhomZaloBot(ma=self._ma("nhom_zalo_bot"), luc_tao=luc, ban=NhomZaloBot.BAN, bo_nao=bo_nao,
                           ma_nhom=self._bam("nhom_zalo_bot", nhom), nguoi_cho_phep=chu.ma, luc=luc)
        try:
            return bang.them(self._kho.nd, dong).ma
        except sqlite3.IntegrityError as e:
            raise TuChoi("cho phép nhóm Zalo Bot: nhóm này đã thuộc một bộ não") from e

    # ---------- lấy bớt quyền, việc của chính mình ----------

    def khoa_nguoi(self, nguoi_bam: NguCanhNguoi, nguoi, luc) -> None:
        """Khoá một người: mất quyền ngay ở lần nhận kế tiếp, mọi phiên web của người đó bị thu hồi cùng lúc. Chủ
        không khoá được chính mình. Kho thật: từ mọi cửa chủ đã vào được. Kho thử: ở cổng tại máy, và từ cửa
        telegram, zalo_bot (câu 252)."""
        chu = self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "khoá người", luc, "siet")
        if self._nguoi(nguoi) is None or nguoi == chu.ma:
            raise TuChoi("khoá người: không có người này, hoặc đó là chủ")
        self._doi_quyen(nguoi_bam, f"Khoá người {nguoi}", luc)
        with self._giao_dich() as nd:  # khoá người và thu hồi mọi phiên của người đó: cùng một giao dịch (1.9i)
            nd.execute("UPDATE nguoi SET trang_thai = 'khoa' WHERE ma = ?", (nguoi,))
            nd.execute("UPDATE phien SET luc_thu_hoi = ? WHERE nguoi = ? AND luc_thu_hoi IS NULL", (luc, nguoi))

    def thu_hoi_cua_vao(self, nguoi_bam: NguCanhNguoi, cua_vao, luc) -> None:
        """Thu hồi một cửa vào còn hiệu lực. Chủ làm được từ đâu thì như `khoa_nguoi` (câu 252)."""
        self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "thu hồi cửa vào", luc, "siet")
        # mã phải đúng khuôn và cửa phải còn hiệu lực TRƯỚC khi vào vết: chữ bên gọi đưa không được thành lời của vết
        if not ma_dung(cua_vao, "cua_vao") or self._kho.nd.execute(
                "SELECT 1 FROM cua_vao WHERE ma = ? AND luc_thu_hoi IS NULL", (cua_vao,)).fetchone() is None:
            raise TuChoi("thu hồi cửa vào: không có cửa vào này còn hiệu lực")
        self._doi_quyen(nguoi_bam, f"Thu hồi cửa vào {cua_vao}", luc)
        da_doi = self._kho.nd.execute("UPDATE cua_vao SET luc_thu_hoi = ? WHERE ma = ? AND luc_thu_hoi IS NULL",
                                     (luc, cua_vao)).rowcount
        if da_doi != 1:
            raise TuChoi("thu hồi cửa vào: không có cửa vào này còn hiệu lực")

    def tao_bo_nao(self, nguoi_bam: NguCanhNguoi, ten, luc) -> str:
        """Chủ tạo một bộ não mới. Trả mã bộ não; sổ của bộ não do bên gọi mở sau bằng `loi.kho.mo`.
        Chỉ khi chủ ngồi ở cổng tại máy (câu 253, 252); từ cửa khác thì từ chối, có vết."""
        chu = self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "tạo bộ não", luc, "chi_tai_may")
        if type(ten) is not str or not ten.strip():
            raise TuChoi("tạo bộ não: thiếu tên")
        ma_moi = self._ma("bo_nao")
        self._doi_quyen(nguoi_bam, f"Tạo bộ não {ma_moi}", luc, "doi_cai_dat")
        return bang.them(self._kho.nd, BoNao(ma=ma_moi, luc_tao=luc, ban=BoNao.BAN, ten=ten, chu=chu.ma,
                                            thu_muc=f"bo_nao/{ma_moi}")).ma

    def dat_bo_nao_mac_dinh(self, nguoi: NguCanhNguoi, bo_nao, luc) -> None:
        """Mỗi người tự đặt bộ não mặc định của mình (ngôi sao). Bộ não mặc định cũ thành bộ não thường."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi("đặt bộ não mặc định: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        ng = self._nguoi(kiem(kiem_dau(nguoi, self._kho.goc)).nguoi)
        if ng is None or ng.trang_thai != "dang_dung" or bo_nao not in self._cap_theo_bo_nao(ng):
            raise TuChoi("đặt bộ não mặc định: người này không có vai ở bộ não đó")
        self._con_mo(ng, nguoi, "đặt bộ não mặc định", luc)
        self._doi_quyen(nguoi, f"Người {ng.ma} đặt bộ não mặc định là {bo_nao}", luc, "doi_cai_dat")
        self._kho.nd.execute("INSERT INTO bo_nao_mac_dinh (nguoi, bo_nao, luc) VALUES (?, ?, ?) ON CONFLICT (nguoi) "
                            "DO UPDATE SET bo_nao = excluded.bo_nao, luc = excluded.luc", (ng.ma, bo_nao, luc))

    # ---------- lát 1.14: công tắc tại máy (câu 266), người nghỉ (câu 195) ----------

    def dat_cong_tac_moi_nguoi(self, nguoi_bam: NguCanhNguoi, bat, luc) -> bool:
        """Chủ bật hay tắt công tắc "mở Zero cho người khác Chủ lúc chưa có ngăn riêng" (câu 266). Chỉ Chủ, chỉ khi
        ngồi ở cổng tại máy có dấu tại máy; từ cửa khác thì từ chối, có vết. Một dòng vết ghi TRƯỚC khi đổi. Tắt thì
        cổng một ngăn trở lại như cũ ngay ở lần nhận kế tiếp: người khác Chủ không vào được nữa. Trả trạng thái mới."""
        chu = self._chu()
        self._duoc_doi(nguoi_bam, chu.ma if chu else None, "đổi công tắc mời người", luc, "chi_tai_may")
        if type(bat) is not bool:
            raise TuChoi("đổi công tắc mời người: phải nói rõ bật hay tắt")
        self._doi_quyen(nguoi_bam, f"{'Bật' if bat else 'Tắt'} công tắc tại máy: mở Zero cho người khác chủ lúc chưa "
                        "có ngăn riêng", luc, "doi_cai_dat")
        self._kho.nd.execute("INSERT INTO cong_tac_tai_may (ten, bat, luc) VALUES (?, ?, ?) ON CONFLICT (ten) DO "
                             "UPDATE SET bat = excluded.bat, luc = excluded.luc", (CONG_TAC_MOI_NGUOI, int(bat), luc))
        return bat

    def cho_nghi(self, nguoi_bam: NguCanhNguoi, nguoi, luc) -> int:
        """Người này nghỉ (câu 195): khoá ngay ở mọi cửa, mọi phiên web bị thu hồi cùng lúc, hẹn xoá phần riêng sau
        90 ngày. Trả hạn xoá. Chủ không cho chính mình nghỉ; người đang nghỉ thì không nghỉ lần hai (hạn không dời).
        Chủ làm được từ đâu thì như `khoa_nguoi`. Dòng vết ghi mã người, không ghi tên, không ghi nội dung."""
        chu = self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "cho người nghỉ", luc, "siet")
        ng = self._nguoi(nguoi)
        if ng is None or nguoi == chu.ma or ng.trang_thai == "nghi":
            raise TuChoi("cho người nghỉ: không có người này, đó là chủ, hoặc người này đang nghỉ rồi")
        han = luc + HAN_XOA_RIENG
        self._doi_quyen(nguoi_bam, f"Người {nguoi} nghỉ: khoá ngay, hẹn xoá phần riêng sau 90 ngày", luc)
        with self._giao_dich() as nd:
            nd.execute("UPDATE nguoi SET trang_thai = 'nghi', luc_nghi = ?, han_xoa_rieng = ? WHERE ma = ?",
                       (luc, han, nguoi))
            nd.execute("UPDATE phien SET luc_thu_hoi = ? WHERE nguoi = ? AND luc_thu_hoi IS NULL", (luc, nguoi))
        return han

    def mo_lai(self, nguoi_bam: NguCanhNguoi, nguoi, luc) -> None:
        """Mở lại một người đang nghỉ, trước hạn xoá phần riêng: người đó dùng lại được như trước, hạn xoá được gỡ.
        Phiên cũ đã thu hồi không sống lại: phải đăng nhập lại. Tới hạn rồi, hay phần riêng đã dọn, thì không mở lại.
        Là việc cho một người khác Chủ vào, nên đi qua cổng một ngăn và chỉ ở cổng tại máy như `moi`."""
        self._duoc_doi(nguoi_bam, nguoi, "mở lại người đã nghỉ", luc)
        ng = self._nguoi(nguoi)
        if (ng is None or ng.trang_thai != "nghi" or ng.han_xoa_rieng is None or luc >= ng.han_xoa_rieng
                or self._da_don(nguoi)):
            raise TuChoi("mở lại người đã nghỉ: người này không đang nghỉ, hoặc đã tới hạn xoá phần riêng")
        self._doi_quyen(nguoi_bam, f"Mở lại người {nguoi} đã nghỉ", luc)
        self._kho.nd.execute("UPDATE nguoi SET trang_thai = 'dang_dung', luc_nghi = NULL, han_xoa_rieng = NULL "
                             "WHERE ma = ? AND trang_thai = 'nghi'", (nguoi,))

    def _da_don(self, nguoi) -> bool:
        return self._kho.nd.execute("SELECT 1 FROM nghi_da_don WHERE nguoi = ?", (nguoi,)).fetchone() is not None

    def _toi_han(self, nguoi, luc) -> bool:
        ng = self._nguoi(nguoi)
        return (ng is not None and ng.trang_thai == "nghi" and ng.han_xoa_rieng is not None
                and luc >= ng.han_xoa_rieng and not self._da_don(nguoi))

    def sap_don_rieng(self, nguoi_bam: NguCanhNguoi, nguoi, luc) -> bool:
        """Bước một của việc dọn phần riêng một người đã nghỉ tới hạn: ghi dòng vết loại xoa (ai, không tên, không
        nội dung) TRƯỚC khi bên gọi xoá. Chưa tới hạn, đã dọn, không đang nghỉ: trả sai, không ghi gì. Không ghi
        được vết thì ném lỗi, bên gọi không được xoá. Chỉ Chủ."""
        self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "dọn phần riêng", luc, "siet")
        if not self._toi_han(nguoi, luc):
            return False
        self._doi_quyen(nguoi_bam, f"Xoá phần riêng của người {nguoi} đã nghỉ đủ 90 ngày", luc, "xoa")
        return True

    def ghi_da_don_rieng(self, nguoi_bam: NguCanhNguoi, nguoi, luc) -> bool:
        """Bước cuối: đánh dấu phần riêng của người đã nghỉ tới hạn là đã dọn, để lần dọn sau không làm lại và người
        đó không mở lại được nữa. Chưa tới hạn hay đã đánh dấu: trả sai, không ghi gì. Chỉ Chủ."""
        self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "dọn phần riêng", luc, "siet")
        if not self._toi_han(nguoi, luc):
            return False
        self._kho.nd.execute("INSERT INTO nghi_da_don (nguoi, luc) VALUES (?, ?)", (nguoi, luc))
        return True

    # ---------- chỉ đọc ----------

    def cong_tac_moi_nguoi(self) -> bool:
        """Công tắc tại máy của câu 266 đang bật hay tắt."""
        return self._cong_tac_bat()

    def nguoi_nghi_toi_han(self, luc) -> tuple:
        """Mã những người đã nghỉ mà hạn xoá phần riêng đã tới ở giờ `luc` và phần riêng chưa dọn, hạn cũ trước."""
        if type(luc) is not int:
            raise TuChoi("người nghỉ tới hạn: giờ phải là số")
        return tuple(h[0] for h in self._kho.nd.execute(
            "SELECT ma FROM nguoi WHERE trang_thai = 'nghi' AND han_xoa_rieng IS NOT NULL AND han_xoa_rieng <= ? "
            "AND ma NOT IN (SELECT nguoi FROM nghi_da_don) ORDER BY han_xoa_rieng, ma", (luc,)))

    def nguoi_va_cap(self, nguoi: NguCanhNguoi, luc) -> dict:
        """Dữ liệu của trang Người và cấp: người, cấp ở từng bộ não, quyền bật tắt thêm, cửa vào đã nối. Chủ thấy
        mọi người ở mọi bộ não; Quản lý chỉ thấy người có vai trong bộ não mình đang ở và chỉ vai ở bộ não đó; cấp
        khác thì từ chối. Ngữ cảnh được tra lại với sổ như quyền xem. Chỉ trả chữ và số; cửa vào chỉ nói loại."""
        ng = self._tra_lai(nguoi, "xem người và cấp", luc)
        if nguoi.cap not in ("chu", "quan_ly"):
            raise TuChoi("xem người và cấp: chỉ Chủ và Quản lý của bộ não")
        nd, la_chu = self._kho.nd, ng.la_chu is True
        bo_nao = [b for b in bang.doc(nd, BoNao) if la_chu or b.ma == nguoi.bo_nao]
        trong = {b.ma for b in bo_nao}
        ra = []
        for n in bang.doc(nd, Nguoi):
            vai = [v for v in bang.doc(nd, Vai, "nguoi = ?", (n.ma,)) if v.bo_nao in trong]
            if not (la_chu or vai):
                continue
            cua = [h[0] for h in nd.execute("SELECT DISTINCT loai FROM cua_vao WHERE nguoi = ? AND luc_thu_hoi IS "
                                            "NULL ORDER BY loai", (n.ma,))]
            if nd.execute("SELECT 1 FROM mat_khau WHERE nguoi = ?", (n.ma,)).fetchone() is not None:
                cua.insert(0, "web")
            ra.append({"ma": n.ma, "ten": n.ten, "la_chu": n.la_chu is True, "trang_thai": n.trang_thai,
                       "luc_nghi": n.luc_nghi, "han_xoa_rieng": n.han_xoa_rieng, "da_don_rieng": self._da_don(n.ma),
                       "cua": cua, "vai": [{"bo_nao": v.bo_nao, "cap": v.cap,
                                            "bat_tat": [{"dong": b.dong, "bat": b.bat is True} for b in v.bat_tat]}
                                           for v in vai]})
        ra.sort(key=lambda n: (not n["la_chu"], _chuan_ten(n["ten"]), n["ma"]))
        return {"nguoi": tuple(ra), "bo_nao": tuple({"ma": b.ma, "ten": b.ten} for b in bo_nao)}

    def bo_nao_mac_dinh(self, nguoi) -> str | None:
        hang = self._kho.nd.execute("SELECT bo_nao FROM bo_nao_mac_dinh WHERE nguoi = ?", (nguoi,)).fetchone()
        return hang[0] if hang else None

    def vai_cua(self, nguoi) -> dict:
        """Bộ não ra dòng `vai` của một người."""
        return {v.bo_nao: v for v in bang.doc(self._kho.nd, Vai, "nguoi = ?", (nguoi,))}

    def kiem_so_vet(self):
        """Kết quả kiểm Sổ vết của kho hệ thống (lành hay không, kèm lý do), đúng thứ `kiem_so` của Sổ vết trả. Chỉ
        đọc. Lối khởi động gọi lúc mở sổ, để không tầng nào phải đọc ô trong của Sổ người (lát 1.11)."""
        return self._so_vet.kiem_so()

    def loai_cua_vao(self, cua_vao) -> str | None:
        """Loại cửa (telegram, zalo_bot, khoa_ai, claude_code...) của một cửa vào còn hiệu lực; trống khi mã sai
        khuôn, không có, hay cửa đã thu hồi. Chỉ đọc, không nói cửa đó của ai (lát 1.11)."""
        if not ma_dung(cua_vao, "cua_vao"):
            return None
        hang = self._kho.nd.execute("SELECT loai FROM cua_vao WHERE ma = ? AND luc_thu_hoi IS NULL",
                                    (cua_vao,)).fetchone()
        return hang[0] if hang else None

    def theo_bo_nao(self, nguoi: NguCanhNguoi, bo_nao, luc) -> NguCanhNguoi:
        """Ngữ cảnh của cùng người đó ở bộ não của hội thoại (12.27): lượt chạy theo bộ não của hội thoại, không
        theo bộ não màn hình đang chọn. Không có vai ở đó thì từ chối, không rơi về bộ não nào khác."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi("theo bộ não của hội thoại: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        ng = self._nguoi(kiem(kiem_dau(nguoi, self._kho.goc)).nguoi)  # kiểm dấu vào rồi mới đóng dấu ra,
        # không thì hàm này thành chỗ đổi một ngữ cảnh dựng tay lấy ngữ cảnh có dấu thật (điểm C1)
        if ng is None or ng.trang_thai != "dang_dung":
            raise TuChoi("theo bộ não của hội thoại: không có người này, hoặc đã bị khoá")
        self._con_mo(ng, nguoi, "theo bộ não của hội thoại", luc)
        cap = self._cap_theo_bo_nao(ng)
        if bo_nao not in cap:
            raise TuChoi("theo bộ não của hội thoại: người này không có vai ở bộ não đó")
        return dong_dau(kiem(dataclasses.replace(nguoi, bo_nao=bo_nao, cap=cap[bo_nao])), self._kho.goc)

    def chon_nguon(self, nguoi, bo_nao, luc):
        """Tài khoản chạy lượt của một người: gói đang dùng của chính người đó. Không có thì nói rõ, không thử chỗ
        khác. Gói gán cho bộ não, dùng chung, cho mượn, khoá API là việc của lát model.
        Qua cổng một ngăn: trên kho thật, ngăn chưa xong thì lượt của người khác chủ bị từ chối, không có tài khoản
        nào để chạy tạm (hợp đồng ngăn)."""
        ng = self._nguoi(nguoi)
        if ng is None or type(luc) is not int or bo_nao not in self._cap_theo_bo_nao(ng):
            raise TuChoi("chon_nguon: không có người này ở bộ não đó")
        if not self.kho_thu and not self._cho_vao(ng.la_chu, False):  # lát 1.14: khoá này đọc cả công tắc câu 266
            raise ChuaMoNgan("chon_nguon: Zero chưa mở cho ai ngoài chủ, không trả tài khoản để chạy tạm")
        cac_goi = sorted(bang.doc(self._kho.nd, Goi, "nguoi = ? AND dang_dung = 1", (nguoi,)),
                         key=lambda g: HANG.index(g.hang))
        cac_goi = [g for g in cac_goi if ngan_chay_duoc(g.ngan, self._cong.ngan_da_xong())]
        for g in cac_goi:
            if g.trang_thai == "da_dang_nhap":
                return kiem(TaiKhoan(goi=g.ma, loai_model=f"{g.hang}_goi", ngan=g.ngan))
        if cac_goi:
            return kiem(KhongCoNguon(ly_do="het_han" if cac_goi[0].trang_thai == "het_han" else "chua_dang_nhap"))
        return kiem(KhongCoNguon(ly_do="khong_co_tai_khoan"))

    def chon_model(self, chat, loai_viec, bo_nao, nguoi, viec):
        """Model theo ba tầng Sổ người giữ: bộ não, người, chung. Ba tầng ghim chat, bảng loại việc, bậc model của
        việc nền nằm ở cơ chế khác, lát model nối vào. Model loại gia chỉ kho thử nhận: ngoài kho thử mà dòng được
        chọn mang model loại gia thì từ chối, không trả, và không lặng lẽ nhảy sang tầng khác."""
        if loai_viec not in LOAI_VIEC or not ma_dung(bo_nao, "bo_nao") or not ma_dung(nguoi, "nguoi"):
            raise TuChoi(f"chon_model: loại việc {loai_viec!r}, bộ não hay người không đúng hợp đồng")
        for tang, dieu_kien, tham_so in (("bo_nao", "bo_nao = ?", (bo_nao,)), ("nguoi", "nguoi = ?", (nguoi,)),
                                         ("chung", "bo_nao IS NULL AND nguoi IS NULL", ())):
            for dong in bang.doc(self._kho.nd, ModelBoNao, dieu_kien, tham_so):
                if dong.model_chinh is not None:
                    if dong.model_chinh.loai_model == "gia" and not self.kho_thu:
                        raise TuChoi("chon_model: model loại gia chỉ dùng được trên kho thử")
                    return kiem(ModelDaChon(model=dong.model_chinh, muc_nghi=dong.muc_nghi, tang=tang))
        raise TuChoi("chon_model: chưa có dòng model nào, kể cả dòng chung")


def _so_cua_loi(loi, viec: str):
    """Sổ người của ĐÚNG lối đăng nhập đã phát, hoặc từ chối: vật giả, bản chép, đối tượng dựng không qua hàm dựng,
    lớp khác đều không có tên trong sổ kín."""
    so = _SO_CUA_LOI.get(loi) if type(loi) is LoiDangNhap else None
    if type(so) is not SoNguoiThat:
        raise TuChoi(f"{viec}: chỉ chạy trên đúng lối đăng nhập mà `mo_so_nguoi` đã phát lúc mở sổ; vật giả, bản "
                     "chép, đối tượng dựng không qua hàm dựng đều bị từ chối")
    return so


def _may_ma_dang_nhap(loi):
    """Máy mã hoá của đúng lối này. Sổ mở không kèm khoá mã hoá đăng nhập thì từ chối, trước khi tra ai."""
    khoa = _KHOA_CUA_LOI.get(loi)
    if type(khoa) is not bytes or len(khoa) != KHOA_DANG_NHAP_DAI:
        raise TuChoi("lối đăng nhập: Sổ người mở không kèm khoá mã hoá đăng nhập, không cất và không đọc được băm "
                     "mật khẩu hay bí mật hai lớp")
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    return AESGCM(khoa)


def _ma_hoa_dang_nhap(loi, bang_cat: str, nguoi: str, chu: str) -> bytes:
    """Gói đã mã hoá (AES-256-GCM, số dùng một lần 12 byte đứng đầu), gắn với đúng bảng và đúng người."""
    so_mot_lan = secrets.token_bytes(12)
    return so_mot_lan + _may_ma_dang_nhap(loi).encrypt(so_mot_lan, chu.encode("utf-8"), f"{bang_cat}\0{nguoi}".encode("utf-8"))


def _giai_ma_dang_nhap(loi, bang_cat: str, nguoi: str, goi) -> str:
    may = _may_ma_dang_nhap(loi)
    try:
        if type(goi) is not bytes or len(goi) < 29:
            raise ValueError
        return may.decrypt(goi[:12], goi[12:], f"{bang_cat}\0{nguoi}".encode("utf-8")).decode("utf-8")
    except Exception:  # noqa: BLE001 - khoá khác, gói bị sửa, gói của người khác: một câu, không mang gì của gói
        raise TuChoi("lối đăng nhập: dòng đã cất không giải được bằng khoá mã hoá đăng nhập đang dùng") from None


def _cat_duoc(chu) -> bool:
    return type(chu) is str and bool(chu.strip()) and len(chu) <= DAI_NHAT_CAT


def _nguoi_dang_nhap(so, nguoi):
    """Dòng người mà tầng đăng nhập được làm việc cùng, hoặc trống. Trống với mã lạ, mã sai khuôn, người đã bị khoá
    hay đã nghỉ, và, trên kho thật khi ngăn chưa xong, với mọi người khác chủ (cổng một ngăn, câu 219, 220): bên
    gọi nhận cùng một câu trả lời, không biết là vì lẽ nào. Trên kho thử người thử đã khai được nhận ở đây; mở phiên
    cho họ vẫn chỉ ở cổng tại máy, do `mo_phien` giữ."""
    ng = so._nguoi(nguoi)
    if ng is None or ng.trang_thai != "dang_dung":
        return None
    if not so.kho_thu and not so._cho_vao(ng.la_chu, False):
        return None
    return ng


def _doi_vao(so, viec: str, nguoi, luc=0, *chu_cat) -> None:
    """Sai KIỂU là lỗi của bên gọi, từ chối rõ; lời lỗi không chép lại thứ bên gọi đưa."""
    if type(nguoi) is not str or type(luc) is not int or not all(_cat_duoc(c) for c in chu_cat):
        raise TuChoi(f"{viec}: mã người phải là chuỗi, giờ là số, và chuỗi đưa để cất hay tra không trống, không "
                     f"dài quá {DAI_NHAT_CAT} ký tự")


def _chuan_ten(ten: str) -> str:
    """Tên đăng nhập đã chuẩn hoá: một dạng Unicode, bỏ khoảng trắng đầu cuối, gộp khoảng trắng giữa, không phân hoa
    thường. Tầng đăng nhập chuẩn hoá cùng một cách trước khi đếm lần sai."""
    return unicodedata.normalize("NFC", " ".join(unicodedata.normalize("NFC", ten).split())).casefold()


def _khoa_tam(so, viec: str, theo, gia_tri) -> str:
    if theo not in THEO_KHOA_TAM or type(theo) is not str or not _cat_duoc(gia_tri):
        raise TuChoi(f"{viec}: đếm theo nguoi hoặc dia_chi, giá trị là chuỗi không trống")
    return so._bam(f"khoa_tam:{theo}", gia_tri)


class LoiDangNhap:
    """Lối đăng nhập của một Sổ người: thứ DUY NHẤT mở được phiên web. `mo_so_nguoi` dựng đúng một cái lúc mở sổ và
    trả cho bên gọi nó, tức lối khởi động của máy chủ (lát 1.10); lối khởi động trao nó cho tầng đăng nhập (lát
    1.11) và không trao cho ai khác. Sổ người mà mọi tầng khác cầm không có hàm mở phiên, nên code không phải tầng
    đăng nhập không mở được phiên cho ai (điểm M1 của lượt kiểm an toàn thứ hai). Không dựng tay được: thiếu vật
    mà chỉ `mo_so_nguoi` đưa thì từ chối.

    `mo_phien` chỉ chạy trên ĐÚNG đối tượng đã phát (điểm V1 của lượt kiểm an toàn thứ ba): Sổ người của lối nằm
    trong một sổ kín theo danh tính đối tượng, không ở ô nào của lối. Gọi hàm của lớp với một vật giả, một đối tượng
    dựng không qua hàm dựng, một bản chép, hay một lớp con (lớp này không có lớp con) đều bị từ chối."""

    def __init_subclass__(cls, **kw):
        raise TypeError("lối đăng nhập: không có lớp con")

    def __init__(self, so, phat):
        if phat is not _CHI_LUC_MO_SO or type(so) is not SoNguoiThat or type(self) is not LoiDangNhap:
            raise TuChoi("lối đăng nhập: chỉ `mo_so_nguoi` phát, một lần lúc mở sổ; không dựng tay được")
        _SO_CUA_LOI[self] = so

    def mo_phien(self, nguoi, dau_hieu, thiet_bi, luc) -> str:
        """Mở một phiên web cho một người đã có trong sổ. `dau_hieu.dinh_danh` là định danh thô của phiên mới (sổ chỉ
        cất bản đã băm với khoá); cổng và chìa trong dấu hiệu nói phiên mở từ đâu. Trả mã phiên.

        Đi qua cổng một ngăn như `nhan_dien`: trên kho thật, ngăn chưa xong thì chỉ mở cho chủ; trên kho thử người
        thử chỉ ở cổng tại máy, riêng chủ từ cổng nào cũng được (câu 246, 249). Biết chắc người đang đăng nhập là ai
        (mật khẩu, hai lớp, mã dùng một lần của lối mở tại máy) là việc của tầng đăng nhập, TRƯỚC khi gọi hàm này:
        hàm này không xác thực gì, nên chỉ tầng đó được cầm đối tượng này."""
        so = _SO_CUA_LOI.get(self) if type(self) is LoiDangNhap else None
        if type(so) is not SoNguoiThat:
            raise TuChoi("mở phiên: chỉ chạy trên đúng lối đăng nhập mà `mo_so_nguoi` đã phát lúc mở sổ; vật giả, bản "
                         "chép, đối tượng dựng không qua hàm dựng đều không mở được phiên")
        if (type(dau_hieu) is not DauHieu or type(luc) is not int or type(thiet_bi) is not str or not thiet_bi.strip()
                or not kiem(dau_hieu).dinh_danh.strip()):
            raise TuChoi("mở phiên: dấu hiệu, thiết bị hay giờ không đúng")
        ng = so._nguoi(nguoi)
        if ng is None or ng.trang_thai != "dang_dung":
            raise TuChoi("mở phiên: không có người này trong sổ, hoặc đã bị khoá")
        if so._kho.nd.execute("SELECT 1 FROM phien WHERE van_tay_phien = ?",
                             (so._bam("web", dau_hieu.dinh_danh),)).fetchone() is not None:
            raise TuChoi("mở phiên: định danh phiên này đã có trong sổ")
        ai = Ai(loai="nguoi", ma=ng.ma)
        if not (so._cho_vao(ng.la_chu, _tai_may("web", dau_hieu)) or (so.kho_thu and ng.la_chu is True)):
            so._vet("tu_choi_vao", ai, "web", f"Mở phiên web cho người {ng.ma}: Zero chưa mở cho người này", luc)
            raise ChuaMoNgan("mở phiên: Zero chưa mở cho người này")
        so._vet("doi_quyen", ai, "web", f"Mở một phiên web cho người {ng.ma}", luc)
        return so._them_phien(ng.ma, dau_hieu.dinh_danh, thiet_bi, luc)

    # ---------- hàm hẹp cho tầng đăng nhập (phiên nối 1.9i) ----------
    # Hàm nào cũng chỉ chạy trên đúng đối tượng đã phát, không trả kết nối, Sổ người, ngữ cảnh hay khoá, không xác
    # thực ai: biết chắc người đang đăng nhập là ai vẫn là việc của tầng đăng nhập. Mã người lạ, người đã bị khoá,
    # và người khác chủ trên kho thật khi ngăn chưa xong: trả như không có gì.

    def dat_mat_khau(self, nguoi, bam, luc) -> None:
        """Cất chuỗi băm mật khẩu của một người, thay chuỗi cũ. `bam` là chuỗi tầng đăng nhập đã băm sẵn (thuật
        toán băm là việc của lát 1.11); sổ mã hoá nó rồi mới cất. Không trả gì, kể cả khi không có người này."""
        so, _ = _so_cua_loi(self, "đặt mật khẩu"), _may_ma_dang_nhap(self)
        _doi_vao(so, "đặt mật khẩu", nguoi, luc, bam)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return None
        so._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), "web", f"Đặt mật khẩu mới cho người {ng.ma}", luc)
        so._kho.nd.execute("INSERT INTO mat_khau (nguoi, bam_ma_hoa, luc) VALUES (?, ?, ?) ON CONFLICT (nguoi) DO "
                           "UPDATE SET bam_ma_hoa = excluded.bam_ma_hoa, luc = excluded.luc",
                           (ng.ma, _ma_hoa_dang_nhap(self, "mat_khau", ng.ma, bam), luc))
        return None

    def so_mat_khau(self, nguoi, ham_so) -> bool:
        """So mật khẩu mà băm không ra khỏi Sổ người: `ham_so(chuỗi băm đã cất)` là hàm của tầng đăng nhập, trả
        đúng `True` khi mật khẩu người gõ khớp. Hàm này chỉ trả đúng hay sai. Không có người, chưa đặt mật khẩu:
        sai, và `ham_so` không được gọi (tầng đăng nhập tự lo cho hai nhánh tốn thời gian như nhau)."""
        so, _ = _so_cua_loi(self, "so mật khẩu"), _may_ma_dang_nhap(self)
        _doi_vao(so, "so mật khẩu", nguoi)
        if not callable(ham_so):
            raise TuChoi("so mật khẩu: thiếu hàm so của tầng đăng nhập")
        ng = _nguoi_dang_nhap(so, nguoi)
        hang = ng and so._kho.nd.execute("SELECT bam_ma_hoa FROM mat_khau WHERE nguoi = ?", (ng.ma,)).fetchone()
        if not hang:
            return False
        return ham_so(_giai_ma_dang_nhap(self, "mat_khau", ng.ma, hang[0])) is True

    def dat_bi_mat_hai_lop(self, nguoi, bi_mat, luc) -> None:
        """Cất bí mật của mã hai lớp của một người (đã mã hoá), thay bí mật cũ, và bật ô `hai_lop` của người đó,
        cùng một giao dịch. Không trả gì."""
        so, _ = _so_cua_loi(self, "đặt bí mật hai lớp"), _may_ma_dang_nhap(self)
        _doi_vao(so, "đặt bí mật hai lớp", nguoi, luc, bi_mat)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return None
        so._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), "web", f"Đặt bí mật mã hai lớp cho người {ng.ma}", luc)
        goi = _ma_hoa_dang_nhap(self, "hai_lop", ng.ma, bi_mat)
        with so._giao_dich() as nd:
            nd.execute("INSERT INTO hai_lop (nguoi, bi_mat_ma_hoa, luc) VALUES (?, ?, ?) ON CONFLICT (nguoi) DO "
                       "UPDATE SET bi_mat_ma_hoa = excluded.bi_mat_ma_hoa, luc = excluded.luc", (ng.ma, goi, luc))
            nd.execute("UPDATE nguoi SET hai_lop = 1 WHERE ma = ?", (ng.ma,))
        return None

    def so_hai_lop(self, nguoi, ham_so) -> bool | None:
        """So mã hai lớp mà bí mật không ra khỏi Sổ người: `ham_so(bí mật đã cất)` trả đúng `True` khi mã người gõ
        khớp. Trả đúng hay sai; trống khi người này chưa có bí mật hai lớp (hay không có người), `ham_so` không
        được gọi."""
        so, _ = _so_cua_loi(self, "so mã hai lớp"), _may_ma_dang_nhap(self)
        _doi_vao(so, "so mã hai lớp", nguoi)
        if not callable(ham_so):
            raise TuChoi("so mã hai lớp: thiếu hàm so của tầng đăng nhập")
        ng = _nguoi_dang_nhap(so, nguoi)
        hang = ng and so._kho.nd.execute("SELECT bi_mat_ma_hoa FROM hai_lop WHERE nguoi = ?", (ng.ma,)).fetchone()
        if not hang:
            return None
        return ham_so(_giai_ma_dang_nhap(self, "hai_lop", ng.ma, hang[0])) is True

    def dat_ma_du_phong(self, nguoi, cac_ma, luc) -> None:
        """Đặt bộ mã dự phòng mới của một người; sổ chỉ cất bản băm có khoá. Mã cũ chưa dùng hết hiệu lực."""
        so = _so_cua_loi(self, "đặt mã dự phòng")
        _doi_vao(so, "đặt mã dự phòng", nguoi, luc)
        if (type(cac_ma) not in (tuple, list) or not 0 < len(cac_ma) <= NHIEU_NHAT_MA_DU_PHONG
                or not all(_cat_duoc(m) for m in cac_ma) or len(set(cac_ma)) != len(cac_ma)):
            raise TuChoi(f"đặt mã dự phòng: cần từ 1 tới {NHIEU_NHAT_MA_DU_PHONG} mã khác nhau, mỗi mã một chuỗi")
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return None
        so._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), "web", f"Đặt bộ mã dự phòng mới cho người {ng.ma}", luc)
        try:
            with so._giao_dich() as nd:
                nd.execute("UPDATE ma_du_phong SET luc_het = ? WHERE nguoi = ? AND luc_het IS NULL", (luc, ng.ma))
                nd.executemany("INSERT INTO ma_du_phong (nguoi, ma_bam, luc_tao) VALUES (?, ?, ?)",
                               [(ng.ma, so._bam("ma_du_phong", f"{ng.ma}\0{m}"), luc) for m in cac_ma])
        except sqlite3.IntegrityError:
            raise TuChoi("đặt mã dự phòng: có mã đã từng cấp cho người này, phải sinh mã mới") from None
        return None

    def dung_ma_du_phong(self, nguoi, ma, luc) -> bool:
        """Dùng một mã dự phòng: đúng và chưa dùng thì trả đúng, và mã hết hiệu lực ngay (dùng một lần)."""
        so = _so_cua_loi(self, "dùng mã dự phòng")
        _doi_vao(so, "dùng mã dự phòng", nguoi, luc, ma)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return False
        return so._kho.nd.execute("UPDATE ma_du_phong SET luc_het = ? WHERE nguoi = ? AND ma_bam = ? AND luc_het "
                                  "IS NULL", (luc, ng.ma, so._bam("ma_du_phong", f"{ng.ma}\0{ma}"))).rowcount == 1

    def ghi_lan_sai(self, theo, gia_tri, luc) -> int:
        """Sổ khoá tạm: thêm một lần sai theo người (`theo` là nguoi) hay theo địa chỉ (dia_chi). Trả số lần sai
        đang đếm. Sổ chỉ cất bản băm có khoá của giá trị và không tra ai có trong sổ; ngưỡng, khoá bao lâu là việc
        của tầng đăng nhập."""
        so = _so_cua_loi(self, "ghi lần sai")
        khoa = _khoa_tam(so, "ghi lần sai", theo, gia_tri)
        if type(luc) is not int:
            raise TuChoi("ghi lần sai: giờ không đúng")
        nd = so._kho.nd
        nd.execute("INSERT INTO khoa_tam (khoa, so_lan_sai, luc_dau, luc_cuoi) VALUES (?, 1, ?, ?) ON CONFLICT (khoa) "
                   "DO UPDATE SET luc_dau = CASE WHEN so_lan_sai = 0 THEN excluded.luc_dau ELSE luc_dau END, "
                   "so_lan_sai = so_lan_sai + 1, luc_cuoi = excluded.luc_cuoi", (khoa, luc, luc))
        return nd.execute("SELECT so_lan_sai FROM khoa_tam WHERE khoa = ?", (khoa,)).fetchone()[0]

    def lan_sai(self, theo, gia_tri) -> tuple:
        """Sổ khoá tạm: (số lần sai đang đếm, giờ của lần sai cuối). Chưa đếm gì thì (0, trống)."""
        so = _so_cua_loi(self, "đọc lần sai")
        hang = so._kho.nd.execute("SELECT so_lan_sai, luc_cuoi FROM khoa_tam WHERE khoa = ? AND so_lan_sai > 0",
                                  (_khoa_tam(so, "đọc lần sai", theo, gia_tri),)).fetchone()
        return (hang[0], hang[1]) if hang else (0, None)

    def bo_lan_sai(self, theo, gia_tri) -> None:
        """Sổ khoá tạm: đưa bộ đếm của một người hay một địa chỉ về 0 (sau lần đăng nhập đạt, hay hết giờ khoá)."""
        so = _so_cua_loi(self, "bỏ lần sai")
        so._kho.nd.execute("UPDATE khoa_tam SET so_lan_sai = 0 WHERE khoa = ?",
                           (_khoa_tam(so, "bỏ lần sai", theo, gia_tri),))
        return None

    def cat_cap_lai(self, nguoi, ma, luc) -> None:
        """Cất một đường dẫn cấp lại mật khẩu cho một người: sổ chỉ cất bản băm có khoá của mã, hạn 24 giờ, dùng một
        lần. Đường dẫn cũ chưa dùng của người đó hết hiệu lực. Không trả gì, kể cả khi không có người này."""
        so = _so_cua_loi(self, "cất đường dẫn cấp lại")
        _doi_vao(so, "cất đường dẫn cấp lại", nguoi, luc, ma)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return None
        so._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), "web",
                f"Tạo đường dẫn cấp lại mật khẩu cho người {ng.ma}", luc)
        try:
            with so._giao_dich() as nd:
                nd.execute("UPDATE cap_lai SET luc_het = ? WHERE nguoi = ? AND luc_het IS NULL", (luc, ng.ma))
                nd.execute("INSERT INTO cap_lai (ma_bam, nguoi, luc_tao) VALUES (?, ?, ?)",
                           (so._bam("cap_lai", ma), ng.ma, luc))
        except sqlite3.IntegrityError:
            raise TuChoi("cất đường dẫn cấp lại: mã này đã từng dùng, phải sinh mã mới") from None
        return None

    def dung_cap_lai(self, ma, luc) -> str | None:
        """Dùng một đường dẫn cấp lại: còn hạn, chưa dùng, người còn dùng được thì trả mã người, và đường dẫn hết
        hiệu lực ngay. Mọi trường hợp khác trả trống; đường dẫn đã đem thử lúc quá hạn cũng hết hẳn. Chỉ cho biết
        đặt mật khẩu mới cho ai: sau đó vẫn đăng nhập như thường (câu 61)."""
        so = _so_cua_loi(self, "dùng đường dẫn cấp lại")
        _doi_vao(so, "dùng đường dẫn cấp lại", "", luc, ma)
        nd, ma_bam = so._kho.nd, so._bam("cap_lai", ma)
        hang = nd.execute("SELECT nguoi, luc_tao FROM cap_lai WHERE ma_bam = ? AND luc_het IS NULL",
                          (ma_bam,)).fetchone()
        if hang is None:
            return None
        da_lay = nd.execute("UPDATE cap_lai SET luc_het = ? WHERE ma_bam = ? AND luc_het IS NULL",
                            (luc, ma_bam)).rowcount == 1
        ng = _nguoi_dang_nhap(so, hang[0])
        if not da_lay or ng is None or not 0 <= luc - hang[1] <= HAN_CAP_LAI:
            return None
        so._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), "web",
                f"Dùng đường dẫn cấp lại mật khẩu của người {ng.ma}", luc)
        return ng.ma

    def cham_phien(self, phien, luc) -> bool:
        """Chạm một phiên web còn sống (mã phiên lấy từ ô `phien` của ngữ cảnh `nhan_dien` vừa trả): hạn tính lại
        từ `luc`. Phiên đã thu hồi, đã quá hạn, hay của người không còn dùng được: sai, không đổi gì."""
        so = _so_cua_loi(self, "chạm phiên")
        if type(phien) is not str or type(luc) is not int:
            raise TuChoi("chạm phiên: mã phiên phải là chuỗi, giờ là số")
        nd = so._kho.nd
        hang = nd.execute("SELECT nguoi, luc_cuoi FROM phien WHERE ma = ? AND luc_thu_hoi IS NULL",
                          (phien,)).fetchone()
        if hang is None or luc - hang[1] > HAN_PHIEN or _nguoi_dang_nhap(so, hang[0]) is None:
            return False
        nd.execute("UPDATE phien SET luc_cuoi = ? WHERE ma = ? AND luc_thu_hoi IS NULL AND luc_cuoi < ?",
                   (luc, phien, luc))
        return True

    def thu_hoi_phien(self, nguoi, luc, phien=None) -> int:
        """Thu hồi phiên web của một người: một phiên (đăng xuất) khi đưa mã phiên, mọi phiên còn sống khi để trống
        (đổi mật khẩu, đăng xuất mọi nơi). Có hiệu lực ngay ở lần `nhan_dien` kế tiếp. Trả số phiên vừa thu hồi;
        chỉ lấy bớt, nên không qua cổng một ngăn."""
        so = _so_cua_loi(self, "thu hồi phiên")
        _doi_vao(so, "thu hồi phiên", nguoi, luc)
        if not (phien is None or type(phien) is str):
            raise TuChoi("thu hồi phiên: mã phiên phải là chuỗi hoặc để trống")
        nd = so._kho.nd
        dieu_kien, tham_so = "nguoi = ? AND luc_thu_hoi IS NULL", (nguoi,)
        if phien is not None:
            dieu_kien, tham_so = dieu_kien + " AND ma = ?", (nguoi, phien)
        con = nd.execute(f"SELECT COUNT(*) FROM phien WHERE {dieu_kien}", tham_so).fetchone()[0]
        if con == 0 or so._nguoi(nguoi) is None:
            return 0
        so._vet("doi_quyen", Ai(loai="nguoi", ma=nguoi), "web", f"Thu hồi {con} phiên web của người {nguoi}", luc)
        return nd.execute(f"UPDATE phien SET luc_thu_hoi = ? WHERE {dieu_kien}", (luc, *tham_so)).rowcount

    # ---------- ba hàm hẹp thêm ở lát 1.11 (phiên 1.11a) ----------

    def tim_theo_ten(self, ten) -> str | None:
        """Mã của người có tên đăng nhập này. Tên đăng nhập là ô `ten` của người, so không phân hoa thường, bỏ khoảng
        trắng đầu cuối. Trống khi không ai mang tên đó, khi HAI người trở lên cùng mang (không đoán), và khi người đó
        đã bị khoá hay chưa được mở (như mọi hàm hẹp khác): bên gọi không biết là vì lẽ nào."""
        so = _so_cua_loi(self, "tìm theo tên đăng nhập")
        if not _cat_duoc(ten):
            raise TuChoi("tìm theo tên đăng nhập: tên phải là chuỗi không trống, không quá dài")
        chuan = _chuan_ten(ten)
        khop = [n.ma for n in bang.doc(so._kho.nd, Nguoi) if _chuan_ten(n.ten) == chuan]
        if len(khop) != 1 or _nguoi_dang_nhap(so, khop[0]) is None:
            return None
        return khop[0]

    def doc_phien(self, phien) -> tuple | None:
        """(mã người, giờ mở, giờ chạm cuối, thiết bị) của một phiên web chưa thu hồi, để tầng đăng nhập xét hạn theo
        ô "giữ tôi đăng nhập" (câu 259). Trống khi không có phiên đó, đã thu hồi, hay người không còn dùng được."""
        so = _so_cua_loi(self, "đọc phiên")
        if type(phien) is not str:
            raise TuChoi("đọc phiên: mã phiên phải là chuỗi")
        hang = so._kho.nd.execute("SELECT nguoi, luc_tao, luc_cuoi, thiet_bi FROM phien WHERE ma = ? AND luc_thu_hoi "
                                  "IS NULL", (phien,)).fetchone()
        if hang is None or _nguoi_dang_nhap(so, hang[0]) is None:
            return None
        return (hang[0], hang[1], hang[2], hang[3])

    def huy_cap_lai(self, nguoi, luc) -> None:
        """Mọi đường dẫn cấp lại chưa dùng của một người hết hiệu lực ngay (mật khẩu vừa đổi thì đường dẫn cũ chết).
        Chỉ lấy bớt, nên không qua cổng một ngăn. Không trả gì."""
        so = _so_cua_loi(self, "huỷ đường dẫn cấp lại")
        _doi_vao(so, "huỷ đường dẫn cấp lại", nguoi, luc)
        so._kho.nd.execute("UPDATE cap_lai SET luc_het = ? WHERE nguoi = ? AND luc_het IS NULL", (luc, nguoi))
        return None

    # ---------- bốn hàm hẹp thêm ở lát 1.11 (phiên 1.11b: hai lớp tuỳ chọn, đổi mật khẩu giữ phiên đang dùng) ----------

    def tat_hai_lop(self, nguoi, luc) -> None:
        """Tắt hai lớp của một người (câu 272: hai lớp là tuỳ chọn): bí mật đã cất bị thay bằng gói `HAI_LOP_DA_TAT`
        (không dòng nào bị xoá), ô `hai_lop` của người đó về tắt, mã dự phòng chưa dùng hết hiệu lực, cùng một giao
        dịch. Sau đó `so_hai_lop` đưa cho hàm so đúng chuỗi `HAI_LOP_DA_TAT`. Biết chắc người bấm là ai (mật khẩu)
        là việc của tầng đăng nhập. Người chưa từng bật: không làm gì. Không trả gì."""
        so, _ = _so_cua_loi(self, "tắt hai lớp"), _may_ma_dang_nhap(self)
        _doi_vao(so, "tắt hai lớp", nguoi, luc)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None or so._kho.nd.execute("SELECT 1 FROM hai_lop WHERE nguoi = ?", (ng.ma,)).fetchone() is None:
            return None
        so._vet("doi_cai_dat", Ai(loai="nguoi", ma=ng.ma), "web", f"Tắt mã hai lớp của người {ng.ma}", luc)
        goi = _ma_hoa_dang_nhap(self, "hai_lop", ng.ma, HAI_LOP_DA_TAT)
        with so._giao_dich() as nd:
            nd.execute("UPDATE hai_lop SET bi_mat_ma_hoa = ?, luc = ? WHERE nguoi = ?", (goi, luc, ng.ma))
            nd.execute("UPDATE nguoi SET hai_lop = 0 WHERE ma = ?", (ng.ma,))
            nd.execute("UPDATE ma_du_phong SET luc_het = ? WHERE nguoi = ? AND luc_het IS NULL", (luc, ng.ma))
        return None

    def dung_buoc_hai_lop(self, nguoi, buoc, luc) -> bool:
        """Ghi nhận bước thời gian của mã hai lớp vừa khớp, để một mã không dùng lại được: trả đúng khi `buoc` MỚI
        hơn mọi bước người đó đã dùng (và cất nó), sai khi bằng hay cũ hơn. Cất ở sổ khoá tạm, một dòng một người,
        khoá băm riêng và số lần sai để 0, nên không lẫn với bộ đếm lần sai. Không có người này: sai."""
        so = _so_cua_loi(self, "dùng bước hai lớp")
        _doi_vao(so, "dùng bước hai lớp", nguoi, luc)
        if type(buoc) is not int or buoc < 0:
            raise TuChoi("dùng bước hai lớp: bước thời gian phải là số không âm")
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return False
        return so._kho.nd.execute(
            "INSERT INTO khoa_tam (khoa, so_lan_sai, luc_dau, luc_cuoi) VALUES (?, 0, ?, ?) ON CONFLICT (khoa) DO "
            "UPDATE SET luc_dau = excluded.luc_dau, luc_cuoi = excluded.luc_cuoi WHERE excluded.luc_dau > "
            "khoa_tam.luc_dau", (so._bam("hai_lop:buoc", ng.ma), buoc, luc)).rowcount == 1

    def so_ma_du_phong(self, nguoi) -> int:
        """Số mã dự phòng còn dùng được của một người (để trang nhắc khi sắp hết). Không có người này: 0."""
        so = _so_cua_loi(self, "đếm mã dự phòng")
        _doi_vao(so, "đếm mã dự phòng", nguoi)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return 0
        return so._kho.nd.execute("SELECT COUNT(*) FROM ma_du_phong WHERE nguoi = ? AND luc_het IS NULL",
                                  (ng.ma,)).fetchone()[0]

    def thu_hoi_phien_khac(self, nguoi, luc, giu) -> int:
        """Thu hồi mọi phiên web còn sống của một người TRỪ phiên `giu` (đổi mật khẩu thì thiết bị đang dùng ở lại,
        các nơi khác bị đăng xuất). Trả số phiên vừa thu hồi; chỉ lấy bớt, nên không qua cổng một ngăn."""
        so = _so_cua_loi(self, "thu hồi phiên khác")
        _doi_vao(so, "thu hồi phiên khác", nguoi, luc)
        if type(giu) is not str:
            raise TuChoi("thu hồi phiên khác: mã phiên được giữ phải là chuỗi")
        nd = so._kho.nd
        dieu_kien, tham_so = "nguoi = ? AND luc_thu_hoi IS NULL AND ma <> ?", (nguoi, giu)
        con = nd.execute(f"SELECT COUNT(*) FROM phien WHERE {dieu_kien}", tham_so).fetchone()[0]
        if con == 0 or so._nguoi(nguoi) is None:
            return 0
        so._vet("doi_quyen", Ai(loai="nguoi", ma=nguoi), "web",
                f"Thu hồi {con} phiên web của người {nguoi}, giữ phiên đang dùng", luc)
        return nd.execute(f"UPDATE phien SET luc_thu_hoi = ? WHERE {dieu_kien}", (luc, *tham_so)).rowcount

    def ghi_dang_nhap(self, nguoi, duoc, luc, ly_do=None) -> None:
        """Ghi một dòng vết loại dang_nhap cho MỘT lần đăng nhập, đạt hay không đạt (câu 242). `nguoi` là mã người,
        hoặc trống khi không rõ là ai; mã không có trong sổ thì dòng ghi là không rõ là ai, không chép lại thứ bên
        gọi đưa. Lần không đạt mang một lý do trong danh sách đóng `LY_DO_HONG`. Dòng không có chỗ cho mật khẩu, mã
        hay định danh thô."""
        so = _so_cua_loi(self, "ghi dòng đăng nhập")
        if (not (nguoi is None or type(nguoi) is str) or type(duoc) is not bool or type(luc) is not int
                or (ly_do is not None if duoc else type(ly_do) is not str or ly_do not in LY_DO_HONG)):
            raise TuChoi("ghi dòng đăng nhập: mã người, đạt hay không, giờ hay lý do không đúng; lần không đạt mang "
                         "một lý do trong danh sách đóng, lần đạt không mang lý do")
        ng = so._nguoi(nguoi) if nguoi is not None else None
        if duoc and ng is None:
            raise TuChoi("ghi dòng đăng nhập: lần đăng nhập đạt phải là của một người có trong sổ")
        ai = Ai(loai="nguoi", ma=ng.ma) if ng is not None else Ai(loai="zero")
        cua_ai = f"người {ng.ma}" if ng is not None else "không rõ là ai"
        so._vet("dang_nhap", ai, "web",
                f"Đăng nhập web đạt: {cua_ai}" if duoc else f"Đăng nhập web không đạt ({ly_do}): {cua_ai}", luc)
        return None

    # ---------- năm hàm hẹp thêm ở lát 1.13 (trang tài khoản, thiết bị, lịch sử đăng nhập, mạng lần đầu thấy) ----------
    # Bốn hàm đầu chỉ đọc và chỉ trả chữ, số: không trả kết nối, Sổ người, ngữ cảnh hay khoá. Ai được xem của ai (mỗi
    # người của mình, Chủ của mọi người) là việc của tầng đăng nhập, TRƯỚC khi gọi.

    def ten_nguoi(self, nguoi) -> str | None:
        """Tên của một người theo mã người (cũng là tên đăng nhập). Trống khi không có người đó, người đã bị khoá,
        hay chưa được mở (như mọi hàm hẹp khác): bên gọi không biết là vì lẽ nào."""
        so = _so_cua_loi(self, "đọc tên người")
        _doi_vao(so, "đọc tên người", nguoi)
        ng = _nguoi_dang_nhap(so, nguoi)
        return None if ng is None else ng.ten

    def liet_ke_nguoi(self) -> tuple:
        """(mã người, tên, có phải Chủ) của mọi người đang dùng được, xếp theo tên."""
        so = _so_cua_loi(self, "liệt kê người")
        return tuple(sorted(((n.ma, n.ten, n.la_chu is True) for n in bang.doc(so._kho.nd, Nguoi)
                             if n.trang_thai == "dang_dung"), key=lambda n: (_chuan_ten(n[1]), n[0])))

    def liet_ke_phien(self, nguoi) -> tuple:
        """(mã phiên, mã người, giờ mở, giờ chạm cuối, thiết bị) của các phiên web chưa thu hồi, mới chạm trước: của
        một người khi đưa mã người, của mọi người khi để trống. Mã phiên là mã của dòng, không phải định danh thô
        trong bánh: cầm nó không đăng nhập được."""
        so = _so_cua_loi(self, "liệt kê phiên")
        if not (nguoi is None or type(nguoi) is str):
            raise TuChoi("liệt kê phiên: mã người phải là chuỗi hoặc để trống")
        dieu_kien, tham_so = "luc_thu_hoi IS NULL", ()
        if nguoi is not None:
            if _nguoi_dang_nhap(so, nguoi) is None:  # mã lạ, người đã khoá hay chưa được mở: như không có gì
                return ()
            dieu_kien, tham_so = dieu_kien + " AND nguoi = ?", (nguoi,)
        return tuple((h[0], h[1], h[2], h[3], h[4]) for h in so._kho.nd.execute(
            f"SELECT ma, nguoi, luc_tao, luc_cuoi, thiet_bi FROM phien WHERE {dieu_kien} ORDER BY luc_cuoi DESC, "
            "luc_tao DESC, ma", tham_so))

    def lich_su_dang_nhap(self, nguoi, nhieu_nhat=50) -> tuple:
        """(giờ, mã người hoặc trống, chữ của dòng) của các dòng vết loại dang_nhap, mới trước, nhiều nhất `nhieu_nhat`
        dòng: của một người khi đưa mã người, của mọi người (kể cả lần không rõ là ai) khi để trống. Dòng đã bị bỏ
        chữ (quá hạn giữ) trả chữ trống. Dòng loại này không bao giờ mang mật khẩu, mã hay địa chỉ."""
        so = _so_cua_loi(self, "đọc lịch sử đăng nhập")
        if (not (nguoi is None or type(nguoi) is str) or type(nhieu_nhat) is not int
                or not 0 < nhieu_nhat <= 500):
            raise TuChoi("đọc lịch sử đăng nhập: mã người là chuỗi hoặc để trống, số dòng từ 1 tới 500")
        if nguoi is not None and _nguoi_dang_nhap(so, nguoi) is None:
            return ()  # mã lạ, người đã khoá hay chưa được mở: như không có gì
        ra = []
        for luc, ai, chu, da_xoa in so._kho.nd.execute(
                "SELECT luc_tao, nguoi, noi_dung_da_che, da_xoa FROM vet WHERE loai = 'dang_nhap' ORDER BY thu_tu "
                "DESC LIMIT 5000"):
            dau = ai.find('"ma":"')
            ma = ai[dau + 6:ai.find('"', dau + 6)] if dau >= 0 else None
            if nguoi is None or ma == nguoi:
                ra.append((luc, ma, "" if da_xoa else chu))
                if len(ra) >= nhieu_nhat:
                    break
        return tuple(ra)

    def ghi_mang(self, nguoi, gia_tri, luc) -> bool:
        """Ghi rằng một người vừa đăng nhập đạt từ dải mạng `gia_tri` (chuỗi tầng đăng nhập đã rút gọn; sổ chỉ cất bản băm
        với khoá, ở sổ khoá tạm, số lần sai để 0 và khoá băm riêng nên không lẫn với bộ đếm lần sai). Trả đúng khi
        người đó ĐÃ từng có dải mạng khác mà dải này là lần đầu thấy, và khi đó ghi một dòng vết loại dang_nhap cho
        đúng người đó (dòng không mang địa chỉ). Dải mạng đầu tiên của một người không phải mạng lạ. Không có người
        này: sai, không ghi gì."""
        so = _so_cua_loi(self, "ghi dải mạng")
        _doi_vao(so, "ghi dải mạng", nguoi, luc, gia_tri)
        ng = _nguoi_dang_nhap(so, nguoi)
        if ng is None:
            return False

        def them(khoa: str) -> bool:
            return so._kho.nd.execute("INSERT INTO khoa_tam (khoa, so_lan_sai, luc_dau, luc_cuoi) VALUES (?, 0, ?, ?) "
                                      "ON CONFLICT (khoa) DO NOTHING", (khoa, luc, luc)).rowcount == 1

        dau_tien = them(so._bam("mang:da_co", ng.ma))
        moi = them(so._bam("mang:dai", f"{ng.ma}\0{gia_tri}"))
        if dau_tien or not moi:
            return False
        so._vet("dang_nhap", Ai(loai="nguoi", ma=ng.ma), "web",
                f"Đăng nhập web từ một mạng lần đầu thấy: người {ng.ma}", luc)
        return True


def dung_chu_dau_tien(noi, ten, ten_bo_nao, dau_hieu, sinh_ma, luc, ky=None) -> tuple[str, str]:
    """Đường dựng người đầu tiên: tạo kho hệ thống, chủ và bộ não đầu của chủ. Trả (mã chủ, mã bộ não).
    `ky` (được trống) là hàm ký mốc, đưa nguyên cho Sổ vết của kho hệ thống.

    Chỉ chạy được khi dấu hiệu nói đang ở cổng tại máy và có chìa tại máy, và chỉ khi sổ chưa có người nào: sổ đã có
    một người thì từ chối, không có cách dựng chủ lần hai. Ngữ cảnh mở kho lần này là ngữ cảnh của chính người sắp
    được ghi vào sổ, đóng dấu cho đúng gốc dữ liệu này."""
    if (type(noi) is not NoiDuLieu or type(dau_hieu) is not DauHieu or not callable(sinh_ma) or type(luc) is not int
            or not all(type(c) is str and c.strip() for c in (ten, ten_bo_nao))):
        raise TuChoi("dựng chủ đầu tiên: nơi dữ liệu, tên, dấu hiệu, hàm sinh mã hay giờ không đúng")
    if not _tai_may("web", kiem(dau_hieu)):
        raise TuChoi("dựng chủ đầu tiên: chỉ làm được ở cổng tại máy, có chìa tại máy")
    ma_chu, ma_bo_nao = sinh_ma("nguoi"), sinh_ma("bo_nao")
    tam = dong_dau(NguCanhNguoi(nguoi=ma_chu, cap="chu", bo_nao=ma_bo_nao, cua="web", tai_may=True,
                                phien=sinh_ma("phien")), noi.goc_that())
    kho = mo.mo_he_thong(noi, tam, tao=not noi.he_thong.exists())
    try:
        nd = kho.nd
        nd.execute("BEGIN IMMEDIATE")
        try:
            if nd.execute("SELECT 1 FROM nguoi LIMIT 1").fetchone() is not None:
                raise TuChoi("dựng chủ đầu tiên: sổ đã có người, không dựng chủ lần hai")
            bang.them(nd, Nguoi(ma=ma_chu, luc_tao=luc, ban=Nguoi.BAN, ten=ten, trang_thai="dang_dung", la_chu=True,
                                hai_lop=False))
            bang.them(nd, BoNao(ma=ma_bo_nao, luc_tao=luc, ban=BoNao.BAN, ten=ten_bo_nao, chu=ma_chu,
                                thu_muc=f"bo_nao/{ma_bo_nao}"))
            nd.execute("INSERT INTO bo_nao_mac_dinh (nguoi, bo_nao, luc) VALUES (?, ?, ?)", (ma_chu, ma_bo_nao, luc))
            nd.execute("COMMIT")
        except BaseException:
            nd.execute("ROLLBACK")
            raise
        SoVetThat(kho, sinh_ma, ky).ghi(DongVetMoi(
            nguoi=Ai(loai="nguoi", ma=ma_chu), cua="web", loai="doi_quyen", ban_hien_chuong=0, ban_cong_cu=0,
            noi_dung_da_che=f"Dựng chủ hệ thống đầu tiên {ma_chu} và bộ não {ma_bo_nao}"), luc)
    finally:
        kho.dong()
    return ma_chu, ma_bo_nao


def mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach=None, thanh_vien_nhom=None, ky=None,
                khoa_dang_nhap=None) -> tuple[SoNguoiThat, LoiDangNhap]:
    """Mở Sổ người trên kho hệ thống đã có, cùng Sổ vết của kho đó. Chưa dựng chủ thì chưa có kho để mở.
    Kho mở bằng lối riêng của tầng kho: không ngữ cảnh người nào được dựng ra hay nằm lại trong kho. `ky` (được
    trống) là hàm ký mốc, đưa nguyên cho Sổ vết của kho hệ thống.

    Trả (Sổ người, lối đăng nhập). Chỉ lối khởi động của máy chủ gọi hàm này, đúng một lần cho một gốc dữ liệu trong
    một tiến trình (tầng kho từ chối lần mở hai): Sổ người đưa cho mọi tầng, lối đăng nhập chỉ đưa cho tầng đăng nhập.

    `khoa_dang_nhap` (được trống; phiên nối 1.9i) là khoá 32 byte để mã hoá băm mật khẩu và bí mật hai lớp trước khi
    cất: khoá con riêng của khoá của lõi, do lối khởi động lấy rồi đưa vào đây, như khoá băm. Hàm này không tự lấy
    khoá ở đâu. Trống thì các hàm cất, đọc băm và bí mật của lối đăng nhập từ chối. Khoá chỉ nằm trong một sổ kín
    theo đúng đối tượng lối đăng nhập, không ở ô nào, không hàm nào trả ra."""
    if khoa_dang_nhap is not None and (type(khoa_dang_nhap) is not bytes or len(khoa_dang_nhap) != KHOA_DANG_NHAP_DAI
                                       or (type(khoa_bam) is bytes and khoa_dang_nhap in (khoa_bam, khoa_bam[:32]))):
        raise TuChoi("mở Sổ người: khoá mã hoá đăng nhập phải là đúng 32 byte, và không dùng chung với khoá băm")
    kho = mo.mo_he_thong_cho_so_nguoi(noi)
    try:
        so = SoNguoiThat(kho, sinh_ma, SoVetThat(kho, sinh_ma, ky), khoa_bam, tra_khach, thanh_vien_nhom)
        loi = LoiDangNhap(so, _CHI_LUC_MO_SO)
        if khoa_dang_nhap is not None:
            _KHOA_CUA_LOI[loi] = khoa_dang_nhap
        return so, loi
    except BaseException:
        kho.dong()
        raise
