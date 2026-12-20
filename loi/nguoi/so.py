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

Giờ (`luc`) và mã do bên gọi đưa. Khoá băm định danh do bên gọi đưa (nguồn khoá là việc của kho khoá). Hai khe để lát
sau cắm: `tra_khach` (hồ sơ khách, Phần 12) và `thanh_vien_nhom` (kênh cho biết ai đang ở trong nhóm).
"""

import dataclasses
import hashlib
import hmac
import json
import sqlite3
import weakref
from contextlib import contextmanager
from types import MappingProxyType

from loi.hop_dong.chung import CAP, CAP_NGU_CANH, HANG, LOAI_VIEC, Ai, Model, TuChoi, kiem, ma_dung, xuat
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
# `DONG_BAO_XEM`, `ChuaThayBaoXem`, `KhongBietLaAi` là của hợp đồng M1; tệp này nhập lại, không khai lần hai.
__all__ = ("DONG_BAO_XEM", "DUONG", "ChuaMoNgan", "ChuaThayBaoXem", "KhongBietLaAi", "LoiDangNhap", "NhomChuaChoPhep",
           "SoNguoiThat", "dung_chu_dau_tien", "mo_so_nguoi", "nhom_co_nguoi_chua_khai")
_KHO_DA_CO_SO = weakref.WeakValueDictionary()  # số danh tính của `Kho` ra chính `Kho` đã có một Sổ người dựng trên nó
_CHI_LUC_MO_SO = object()  # vật chỉ `mo_so_nguoi` đưa ra: không có nó thì không dựng được lối đăng nhập
# Sổ kín: ĐÚNG đối tượng lối đăng nhập đã phát ra Sổ người của nó. Lối đăng nhập không giữ Sổ người ở ô nào của nó.
_SO_CUA_LOI = weakref.WeakKeyDictionary()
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
    "ngan_da_xong": "doc"})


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
        return la_chu is True or self._cong.ngan_da_xong() is True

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
            hang = nd.execute("SELECT ma, nguoi, NULL FROM phien WHERE van_tay_phien = ? AND luc_thu_hoi IS NULL",
                              (vt,)).fetchone()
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
        """Khoá một người: mất quyền ngay ở lần nhận kế tiếp. Chủ không khoá được chính mình. Kho thật: từ mọi cửa
        chủ đã vào được. Kho thử: ở cổng tại máy, và từ cửa telegram, zalo_bot (câu 252)."""
        chu = self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "khoá người", luc, "siet")
        if self._nguoi(nguoi) is None or nguoi == chu.ma:
            raise TuChoi("khoá người: không có người này, hoặc đó là chủ")
        self._doi_quyen(nguoi_bam, f"Khoá người {nguoi}", luc)
        self._kho.nd.execute("UPDATE nguoi SET trang_thai = 'khoa' WHERE ma = ?", (nguoi,))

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

    # ---------- chỉ đọc ----------

    def bo_nao_mac_dinh(self, nguoi) -> str | None:
        hang = self._kho.nd.execute("SELECT bo_nao FROM bo_nao_mac_dinh WHERE nguoi = ?", (nguoi,)).fetchone()
        return hang[0] if hang else None

    def vai_cua(self, nguoi) -> dict:
        """Bộ não ra dòng `vai` của một người."""
        return {v.bo_nao: v for v in bang.doc(self._kho.nd, Vai, "nguoi = ?", (nguoi,))}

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
        if not self.kho_thu and ng.la_chu is not True and self._cong.ngan_da_xong() is not True:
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


def mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach=None, thanh_vien_nhom=None,
                ky=None) -> tuple[SoNguoiThat, LoiDangNhap]:
    """Mở Sổ người trên kho hệ thống đã có, cùng Sổ vết của kho đó. Chưa dựng chủ thì chưa có kho để mở.
    Kho mở bằng lối riêng của tầng kho: không ngữ cảnh người nào được dựng ra hay nằm lại trong kho. `ky` (được
    trống) là hàm ký mốc, đưa nguyên cho Sổ vết của kho hệ thống.

    Trả (Sổ người, lối đăng nhập). Chỉ lối khởi động của máy chủ gọi hàm này, đúng một lần cho một gốc dữ liệu trong
    một tiến trình (tầng kho từ chối lần mở hai): Sổ người đưa cho mọi tầng, lối đăng nhập chỉ đưa cho tầng đăng nhập."""
    kho = mo.mo_he_thong_cho_so_nguoi(noi)
    try:
        so = SoNguoiThat(kho, sinh_ma, SoVetThat(kho, sinh_ma, ky), khoa_bam, tra_khach, thanh_vien_nhom)
        return so, LoiDangNhap(so, _CHI_LUC_MO_SO)
    except BaseException:
        kho.dong()
        raise
