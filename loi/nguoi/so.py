"""Sổ người thật của M1 (lát 1.9): cài giao diện `SoNguoi` trên kho hệ thống đã mở bằng `loi.kho.mo`.

- `nhan_dien(cua, dau_hieu, luc)`: tra định danh đã băm với khoá ở `cua_vao` (cửa web tra `phien`). Không rõ là ai thì
  `KhongBietLaAi`; không có giá trị mặc định nào là chủ. `tai_may` chỉ đúng khi dấu hiệu nói vào cổng tại máy VÀ phiên
  mang chìa tại máy; dấu hiệu không mang địa chỉ nên không có gì để suy từ địa chỉ.
- Cổng một ngăn: trên kho thật, người không có `la_chu` chỉ vào được khi `ngan_da_xong()` đúng (lát này luôn sai), nên
  họ nhận `ChuaMo`, có vết. Trên kho thử, ai cũng chỉ vào được qua cổng tại máy. Mời, đặt cấp, thêm cửa, cho phép
  nhóm cho người khác chủ đi qua cùng cổng đó (`ChuaMoNgan`), trang nào gọi cũng bị từ chối ở đây.
- Ai chưa có `luc_thay_bao_xem` thì nhận `ChuaThayBaoXem` mang dòng cố định `DONG_BAO_XEM`; cửa vào hiện dòng đó rồi
  gọi `da_thay_bao_xem`. Câu chữ nằm trong tệp này, không có gì tắt được.
- Bộ não: lời xin `bo_nao_chon` được kiểm với `vai`, không tin. Zalo Bot chung: nhóm phải có trong `nhom_zalo_bot`
  và thuộc đúng một bộ não; nhắn riêng mà người ở nhiều bộ não, chưa chọn bằng lệnh ngắn, thì `CanChonBoNao`.
  Cửa khác: nhiều bộ não mà chưa đặt bộ não mặc định cũng `CanChonBoNao`, không đoán.
- Lần từ chối nào, lần đổi quyền nào cũng ghi một dòng vào Sổ vết của kho hệ thống trước khi trả lời hay ghi sổ.

Giờ (`luc`) và mã do bên gọi đưa. Khoá băm định danh do bên gọi đưa (nguồn khoá là việc của kho khoá). Hai khe để lát
sau cắm: `tra_khach` (hồ sơ khách, Phần 12) và `thanh_vien_nhom` (kênh cho biết ai đang ở trong nhóm).
"""

import dataclasses
import hashlib
import hmac
import json
import sqlite3
from contextlib import contextmanager
from types import MappingProxyType

from loi.hop_dong.chung import CAP, CAP_NGU_CANH, HANG, LOAI_VIEC, Ai, Model, TuChoi, kiem, ma_dung, xuat
from loi.hop_dong.cua import CUA, CUA_BO_CHAY, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m1_nguoi import (BoNao, CanChonBoNao, ChuaMo, CuaVao, DauHieu, Goi, KhongCoNguon, ModelBoNao,
                                   ModelDaChon, NguCanhNguoi, Nguoi, Nhom, NhomZaloBot, Phien, TaiKhoan, Vai)
from loi.hop_dong.m8_vet import DongVetMoi
from loi.hop_dong.ngan import ngan_chay_duoc
from loi.kho import mo
from loi.kho.noi import NoiDuLieu
from loi.nguoi import bang
from loi.nguoi.cong_ngan import CongNgan
from loi.vet.so import SoVetThat

DONG_BAO_XEM = "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình."
KHOA_BAM_NGAN_NHAT = 32  # byte
CUA_CO_NHOM = ("telegram", "zalo_bot")
# Ngữ cảnh để chính Sổ người mở kho hệ thống trước khi biết ai đang dùng: `loi.kho.mo` đòi một `NguCanhNguoi`,
# mà bảng `nguoi` nằm trong chính kho đó. Không ai nhận được ngữ cảnh này từ `nhan_dien`.
NGU_CANH_MO_SO = NguCanhNguoi(nguoi="nguoi_" + "0" * 26, cap="chu", bo_nao="bo_nao_" + "0" * 26, cua="web",
                              tai_may=False, phien="phien_" + "0" * 26)
# Mọi hàm công khai của `SoNguoiThat` phải có tên ở đây; bài T1.37 quét theo bảng này, hàm mới chưa xếp loại là đỏ.
# cua_vao: nhận người ở một cửa. doi_nguoi_khac: mời, đặt cấp, mở cửa cho người khác chủ, đi qua cổng một ngăn.
# siet: chỉ lấy bớt quyền. cua_minh: việc của chính người gọi. doc: chỉ đọc.
DUONG = MappingProxyType({
    "nhan_dien": "cua_vao", "da_thay_bao_xem": "cua_vao", "chon_bo_nao": "cua_vao",
    "moi": "doi_nguoi_khac", "dat_cap": "doi_nguoi_khac", "them_cua_vao": "doi_nguoi_khac",
    "cho_nhom_zalo": "doi_nguoi_khac",
    "khoa_nguoi": "siet", "thu_hoi_cua_vao": "siet",
    "tao_bo_nao": "cua_minh", "dat_bo_nao_mac_dinh": "cua_minh",
    "bo_nao_mac_dinh": "doc", "vai_cua": "doc", "theo_bo_nao": "doc", "chon_nguon": "doc", "chon_model": "doc",
    "ngan_da_xong": "doc"})


class KhongBietLaAi(TuChoi):
    """Không rõ là ai. Không cửa nào coi người không rõ là chủ hay là bất kỳ ai."""


class ChuaMoNgan(TuChoi):
    """Việc bị cổng một ngăn từ chối: Zero chưa mở cho ai ngoài chủ (câu 219, 220)."""


class NhomChuaChoPhep(TuChoi):
    """Nhóm Zalo Bot chưa có trong danh sách chủ cho phép: bot im."""


class ChuaThayBaoXem(TuChoi):
    """Người này chưa thấy dòng cố định về quyền xem: cửa vào hiện `dong_bao` rồi gọi `da_thay_bao_xem`."""

    def __init__(self, nguoi: str):
        super().__init__(DONG_BAO_XEM)
        self.nguoi, self.dong_bao = nguoi, DONG_BAO_XEM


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


def _json(gt) -> str:
    return json.dumps(xuat(gt), sort_keys=True, ensure_ascii=False, separators=(",", ":"))


class SoNguoiThat:
    def __init__(self, kho, sinh_ma, so_vet, khoa_bam, tra_khach=None, thanh_vien_nhom=None):
        if (type(kho) is not mo.Kho or kho.loai != "he_thong" or not callable(sinh_ma)
                or not callable(getattr(so_vet, "ghi", None)) or type(khoa_bam) is not bytes
                or len(khoa_bam) < KHOA_BAM_NGAN_NHAT
                or not all(k is None or callable(k) for k in (tra_khach, thanh_vien_nhom))):
            raise TuChoi("Sổ người: cần kho hệ thống đã mở, hàm sinh mã, Sổ vết, và khoá băm ít nhất 32 byte")
        self.kho, self.so_vet, self._ma, self._khoa = kho, so_vet, sinh_ma, khoa_bam
        self._tra_khach, self._tv_nhom, self._cong = tra_khach, thanh_vien_nhom, CongNgan(kho)
        bang.bao_dam(kho.nd)

    # ---------- đồ dùng bên trong ----------

    @property
    def kho_thu(self) -> bool:
        return bang.la_kho_thu(self.kho)

    def ngan_da_xong(self) -> bool:
        return self._cong.ngan_da_xong()

    @contextmanager
    def _giao_dich(self):
        nd = self.kho.nd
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
        self.so_vet.ghi(DongVetMoi(nguoi=ai, cua=cua, loai=loai, ban_hien_chuong=0, ban_cong_cu=0,
                                   noi_dung_da_che=chu), luc)

    def _chua_mo(self, ai: Ai, cua: str, chu: str, luc: int) -> ChuaMo:
        self._vet("tu_choi_vao", ai, cua, chu, luc)
        return ChuaMo()

    def _la(self, cua: str, luc: int, chu: str = "không rõ là ai") -> KhongBietLaAi:
        self._vet("tu_choi_vao", Ai(loai="zero"), cua, f"Từ chối ở cửa {cua}: {chu}", luc)
        return KhongBietLaAi(f"nhan_dien: {chu}")

    def _cho_vao(self, la_chu: bool, tai_may: bool) -> bool:
        """Cổng một ngăn. Kho thử: chỉ qua cổng tại máy. Kho thật: chủ, hoặc khi ngăn đã xong."""
        if self.kho_thu:
            return tai_may is True
        return la_chu is True or self._cong.ngan_da_xong() is True

    def _nguoi(self, ma_nguoi) -> Nguoi | None:
        return bang.mot(self.kho.nd, Nguoi, "ma = ?", (ma_nguoi,)) if ma_dung(ma_nguoi, "nguoi") else None

    def _chu(self) -> Nguoi | None:
        return bang.mot(self.kho.nd, Nguoi, "la_chu = 1")

    def _co_bo_nao(self, bo_nao) -> bool:
        return ma_dung(bo_nao, "bo_nao") and bool(bang.doc(self.kho.nd, BoNao, "ma = ?", (bo_nao,)))

    def _cap_theo_bo_nao(self, ng: Nguoi) -> dict:
        """Bộ não ra cấp của một người. Chủ có cấp chu ở mọi bộ não; người khác lấy từ `vai`."""
        if ng.la_chu:
            return {b.ma: "chu" for b in bang.doc(self.kho.nd, BoNao)}
        return {v.bo_nao: v.cap for v in bang.doc(self.kho.nd, Vai, "nguoi = ?", (ng.ma,))}

    def _vao(self, cua, dau_hieu, luc):
        """Tra người ở một cửa rồi qua cổng một ngăn. Trả `_DaVao`, `_KhachVao`, hoặc `ChuaMo` (đã ghi vết)."""
        if type(cua) is not str or cua not in CUA or type(dau_hieu) is not DauHieu or type(luc) is not int:
            raise TuChoi("nhan_dien: cửa lạ, dấu hiệu sai kiểu hoặc giờ sai")
        kiem(dau_hieu)
        tai_may = dau_hieu.cong == "tai_may" and dau_hieu.co_chia_tai_may is True
        if cua == CUA_BO_CHAY:
            raise self._la(cua, luc, "bộ chạy bài chưa có đường nhận ở lát này")
        if cua in CUA_KHACH:
            if not self._cho_vao(False, tai_may):
                return self._chua_mo(Ai(loai="zero"), cua, f"Cửa khách {cua}: Zero chưa mở cho ai ngoài chủ", luc)
            kq = self._tra_khach(cua, dau_hieu.dinh_danh) if self._tra_khach is not None else None
            if type(kq) is not tuple or len(kq) != 3:
                raise self._la(cua, luc)
            return _KhachVao(*kq, tai_may)
        nd, vt = self.kho.nd, self._bam(cua, dau_hieu.dinh_danh)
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
        if not self._cho_vao(ng.la_chu, tai_may):
            ly_do = "kho thử chỉ nhận qua cổng tại máy" if self.kho_thu else "Zero chưa mở cho ai ngoài chủ"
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
            hang = self.kho.nd.execute("SELECT bo_nao FROM nhom_zalo_bot WHERE ma_nhom = ? AND luc_bo IS NULL",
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
                hang = self.kho.nd.execute("SELECT nguoi FROM cua_vao WHERE loai = ? AND dinh_danh = ? "
                                           "AND luc_thu_hoi IS NULL", (cua, self._bam(cua, str(tho)))).fetchone()
                ng = self._nguoi(hang[0]) if hang else None
                cap_ho = self._cap_theo_bo_nao(ng).get(bo_nao) if ng and ng.trang_thai == "dang_dung" else None
                if cap_ho is None:
                    co_la = True
                else:
                    da_khai[ng.ma] = cap_ho
        thap = "khach" if co_la else max(da_khai.values(), key=CAP_NGU_CANH.index)
        return Nhom(nguoi=tuple(da_khai), cap_thap_nhat=thap)

    def _duoc_doi(self, nguoi_bam, nguoi_dich, viec: str, luc: int) -> Nguoi:
        """Chỉ chủ đổi được sổ. Đổi cho người khác chủ thì phải qua cổng một ngăn; `nguoi_dich` trống là người mới."""
        if type(nguoi_bam) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi(f"{viec}: phải đưa ra NguCanhNguoi của người bấm và giờ")
        kiem(nguoi_bam)
        chu = self._chu()
        if chu is None or nguoi_bam.cap != "chu" or nguoi_bam.nguoi != chu.ma or chu.trang_thai != "dang_dung":
            raise TuChoi(f"{viec}: chỉ chủ hệ thống làm được")
        if not self._cho_vao(nguoi_dich == chu.ma, nguoi_bam.tai_may):
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=chu.ma), nguoi_bam.cua,
                      f"{viec} cho người khác chủ: Zero chưa mở cho ai ngoài chủ", luc)
            raise ChuaMoNgan(f"{viec}: Zero chưa mở cho ai ngoài chủ")
        return chu

    def _con_mo(self, ng: Nguoi, nguoi: NguCanhNguoi, viec: str, luc: int) -> None:
        """Một ngữ cảnh có sẵn không vượt được cổng một ngăn: trên kho thật, người khác chủ vẫn bị từ chối, có vết."""
        if not self.kho_thu and not self._cho_vao(ng.la_chu, False):
            self._vet("tu_choi_vao", Ai(loai="nguoi", ma=ng.ma), nguoi.cua,
                      f"{viec}: Zero chưa mở cho người {ng.ma}", luc)
            raise ChuaMoNgan(f"{viec}: Zero chưa mở cho người này")

    def _doi_quyen(self, nguoi_bam: NguCanhNguoi, chu: str, luc: int, loai: str = "doi_quyen") -> None:
        self._vet(loai, Ai(loai="nguoi", ma=nguoi_bam.nguoi), nguoi_bam.cua, chu, luc)

    # ---------- ghi thẳng vào sổ: dùng bên trong, không qua cổng ----------

    def _them_nguoi(self, ten: str, luc: int) -> Nguoi:
        return bang.them(self.kho.nd, Nguoi(ma=self._ma("nguoi"), luc_tao=luc, ban=Nguoi.BAN, ten=ten,
                                            trang_thai="dang_dung", la_chu=False, hai_lop=False))

    def _dat_vai(self, nguoi: str, bo_nao: str, cap: str, luc: int, bat_tat=(), truc_kenh=()) -> Vai:
        nd = self.kho.nd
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
            return bang.them(self.kho.nd, dong).ma
        except sqlite3.IntegrityError as e:
            raise TuChoi("cửa vào: định danh này ở cửa này đã thuộc một người") from e

    def _them_phien(self, nguoi: str, tho: str, thiet_bi: str, luc: int) -> str:
        return bang.them(self.kho.nd, Phien(ma=self._ma("phien"), luc_tao=luc, ban=Phien.BAN, nguoi=nguoi,
                                            van_tay_phien=self._bam("web", tho), thiet_bi=thiet_bi, luc_cuoi=luc)).ma

    def _da_thay(self, nguoi: str, luc: int) -> None:
        self.kho.nd.execute("UPDATE nguoi SET luc_thay_bao_xem = ? WHERE ma = ? AND luc_thay_bao_xem IS NULL",
                            (luc, nguoi))

    def _dat_model(self, bo_nao, nguoi, model: Model, luc: int) -> None:
        bang.them(self.kho.nd, ModelBoNao(ma=self._ma("model_bo_nao"), luc_tao=luc, ban=ModelBoNao.BAN,
                                          bo_nao=bo_nao, nguoi=nguoi, model_chinh=model))

    # ---------- cửa vào ----------

    def nhan_dien(self, cua, dau_hieu, luc):
        vao = self._vao(cua, dau_hieu, luc)
        if type(vao) is ChuaMo:
            return vao
        if type(vao) is _KhachVao:
            return kiem(NguCanhNguoi(nguoi=vao.khach, cap="khach", bo_nao=vao.bo_nao, cua=cua, tai_may=vao.tai_may,
                                     phien=vao.hoi_thoai))
        ng = vao.nguoi
        if ng.luc_thay_bao_xem is None:
            raise ChuaThayBaoXem(ng.ma)
        bo_nao = self._bo_nao_cua(vao, cua, dau_hieu, luc)
        if type(bo_nao) is CanChonBoNao:
            return bo_nao
        cap = self._cap_theo_bo_nao(ng)[bo_nao]
        return kiem(NguCanhNguoi(nguoi=ng.ma, cap=cap, bo_nao=bo_nao, cua=cua, tai_may=vao.tai_may, phien=vao.phien,
                                 nhom=self._nhom(cua, dau_hieu, ng.ma, cap, bo_nao)))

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
        self.kho.nd.execute("UPDATE cua_vao SET bo_nao_dang_chon = ? WHERE ma = ?", (bo_nao, vao.phien))
        return self.nhan_dien(cua, dataclasses.replace(dau_hieu, nhom=None, bo_nao_chon=None), luc)

    # ---------- mời, đặt cấp, mở cửa cho người khác chủ: qua cổng một ngăn ----------

    def moi(self, nguoi_bam, ten, bo_nao, cap, luc) -> str:
        """Thêm một người mới với một vai ở một bộ não. Trả mã người."""
        self._duoc_doi(nguoi_bam, None, "mời người", luc)
        if type(ten) is not str or not ten.strip() or cap not in CAP or not self._co_bo_nao(bo_nao):
            raise TuChoi("mời người: tên, cấp hay bộ não không đúng")
        self._doi_quyen(nguoi_bam, f"Mời một người mới vào bộ não {bo_nao} với cấp {cap}", luc)
        with self._giao_dich():
            ng = self._them_nguoi(ten, luc)
            self._dat_vai(ng.ma, bo_nao, cap, luc)
        return ng.ma

    def dat_cap(self, nguoi_bam, nguoi, bo_nao, cap, luc, bat_tat=(), truc_kenh=()) -> Vai:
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

    def them_cua_vao(self, nguoi_bam, nguoi, loai, dinh_danh, luc) -> str:
        """Gắn một định danh ở một cửa (Telegram, Zalo Bot, khoá AI, Claude Code) cho một người. Trả mã cửa vào."""
        self._duoc_doi(nguoi_bam, nguoi, "thêm cửa vào", luc)
        if (self._nguoi(nguoi) is None or loai not in CUA_NGUOI or loai == "web" or type(dinh_danh) is not str
                or not dinh_danh.strip()):
            raise TuChoi("thêm cửa vào: người, cửa hay định danh không đúng; cửa web đi qua phiên đăng nhập")
        self._doi_quyen(nguoi_bam, f"Thêm cửa {loai} cho người {nguoi}", luc)
        return self._them_cua(nguoi, loai, dinh_danh, luc)

    def cho_nhom_zalo(self, nguoi_bam, nhom, bo_nao, luc) -> str:
        """Cho phép một nhóm Zalo Bot, gắn nhóm với đúng một bộ não."""
        chu = self._duoc_doi(nguoi_bam, None, "cho phép nhóm Zalo Bot", luc)
        if type(nhom) is not str or not nhom.strip() or not self._co_bo_nao(bo_nao):
            raise TuChoi("cho phép nhóm Zalo Bot: mã nhóm hay bộ não không đúng")
        self._doi_quyen(nguoi_bam, f"Cho phép một nhóm Zalo Bot vào bộ não {bo_nao}", luc)
        dong = NhomZaloBot(ma=self._ma("nhom_zalo_bot"), luc_tao=luc, ban=NhomZaloBot.BAN, bo_nao=bo_nao,
                           ma_nhom=self._bam("nhom_zalo_bot", nhom), nguoi_cho_phep=chu.ma, luc=luc)
        try:
            return bang.them(self.kho.nd, dong).ma
        except sqlite3.IntegrityError as e:
            raise TuChoi("cho phép nhóm Zalo Bot: nhóm này đã thuộc một bộ não") from e

    # ---------- lấy bớt quyền, việc của chính mình ----------

    def khoa_nguoi(self, nguoi_bam, nguoi, luc) -> None:
        """Khoá một người: mất quyền ngay ở lần nhận kế tiếp. Chủ không khoá được chính mình."""
        chu = self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "khoá người", luc)
        if self._nguoi(nguoi) is None or nguoi == chu.ma:
            raise TuChoi("khoá người: không có người này, hoặc đó là chủ")
        self._doi_quyen(nguoi_bam, f"Khoá người {nguoi}", luc)
        self.kho.nd.execute("UPDATE nguoi SET trang_thai = 'khoa' WHERE ma = ?", (nguoi,))

    def thu_hoi_cua_vao(self, nguoi_bam, cua_vao, luc) -> None:
        self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "thu hồi cửa vào", luc)
        self._doi_quyen(nguoi_bam, f"Thu hồi cửa vào {cua_vao}", luc)
        da_doi = self.kho.nd.execute("UPDATE cua_vao SET luc_thu_hoi = ? WHERE ma = ? AND luc_thu_hoi IS NULL",
                                     (luc, cua_vao)).rowcount
        if da_doi != 1:
            raise TuChoi("thu hồi cửa vào: không có cửa vào này còn hiệu lực")

    def tao_bo_nao(self, nguoi_bam, ten, luc) -> str:
        """Chủ tạo một bộ não mới. Trả mã bộ não; sổ của bộ não do bên gọi mở sau bằng `loi.kho.mo`."""
        chu = self._duoc_doi(nguoi_bam, self._chu().ma if self._chu() else None, "tạo bộ não", luc)
        if type(ten) is not str or not ten.strip():
            raise TuChoi("tạo bộ não: thiếu tên")
        ma_moi = self._ma("bo_nao")
        self._doi_quyen(nguoi_bam, f"Tạo bộ não {ma_moi}", luc, "doi_cai_dat")
        return bang.them(self.kho.nd, BoNao(ma=ma_moi, luc_tao=luc, ban=BoNao.BAN, ten=ten, chu=chu.ma,
                                            thu_muc=f"bo_nao/{ma_moi}")).ma

    def dat_bo_nao_mac_dinh(self, nguoi, bo_nao, luc) -> None:
        """Mỗi người tự đặt bộ não mặc định của mình (ngôi sao). Bộ não mặc định cũ thành bộ não thường."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi("đặt bộ não mặc định: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        ng = self._nguoi(kiem(nguoi).nguoi)
        if ng is None or ng.trang_thai != "dang_dung" or bo_nao not in self._cap_theo_bo_nao(ng):
            raise TuChoi("đặt bộ não mặc định: người này không có vai ở bộ não đó")
        self._con_mo(ng, nguoi, "đặt bộ não mặc định", luc)
        self._doi_quyen(nguoi, f"Người {ng.ma} đặt bộ não mặc định là {bo_nao}", luc, "doi_cai_dat")
        self.kho.nd.execute("INSERT INTO bo_nao_mac_dinh (nguoi, bo_nao, luc) VALUES (?, ?, ?) ON CONFLICT (nguoi) "
                            "DO UPDATE SET bo_nao = excluded.bo_nao, luc = excluded.luc", (ng.ma, bo_nao, luc))

    # ---------- chỉ đọc ----------

    def bo_nao_mac_dinh(self, nguoi) -> str | None:
        hang = self.kho.nd.execute("SELECT bo_nao FROM bo_nao_mac_dinh WHERE nguoi = ?", (nguoi,)).fetchone()
        return hang[0] if hang else None

    def vai_cua(self, nguoi) -> dict:
        """Bộ não ra dòng `vai` của một người."""
        return {v.bo_nao: v for v in bang.doc(self.kho.nd, Vai, "nguoi = ?", (nguoi,))}

    def theo_bo_nao(self, nguoi, bo_nao, luc) -> NguCanhNguoi:
        """Ngữ cảnh của cùng người đó ở bộ não của hội thoại (12.27): lượt chạy theo bộ não của hội thoại, không
        theo bộ não màn hình đang chọn. Không có vai ở đó thì từ chối, không rơi về bộ não nào khác."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi("theo bộ não của hội thoại: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        ng = self._nguoi(kiem(nguoi).nguoi)
        if ng is None or ng.trang_thai != "dang_dung":
            raise TuChoi("theo bộ não của hội thoại: không có người này, hoặc đã bị khoá")
        self._con_mo(ng, nguoi, "theo bộ não của hội thoại", luc)
        cap = self._cap_theo_bo_nao(ng)
        if bo_nao not in cap:
            raise TuChoi("theo bộ não của hội thoại: người này không có vai ở bộ não đó")
        return kiem(dataclasses.replace(nguoi, bo_nao=bo_nao, cap=cap[bo_nao]))

    def chon_nguon(self, nguoi, bo_nao, luc):
        """Tài khoản chạy lượt của một người: gói đang dùng của chính người đó. Không có thì nói rõ, không thử chỗ
        khác. Gói gán cho bộ não, dùng chung, cho mượn, khoá API là việc của lát model."""
        ng = self._nguoi(nguoi)
        if ng is None or type(luc) is not int or bo_nao not in self._cap_theo_bo_nao(ng):
            raise TuChoi("chon_nguon: không có người này ở bộ não đó")
        cac_goi = sorted(bang.doc(self.kho.nd, Goi, "nguoi = ? AND dang_dung = 1", (nguoi,)),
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
        việc nền nằm ở cơ chế khác, lát model nối vào."""
        if loai_viec not in LOAI_VIEC or not ma_dung(bo_nao, "bo_nao") or not ma_dung(nguoi, "nguoi"):
            raise TuChoi(f"chon_model: loại việc {loai_viec!r}, bộ não hay người không đúng hợp đồng")
        for tang, dieu_kien, tham_so in (("bo_nao", "bo_nao = ?", (bo_nao,)), ("nguoi", "nguoi = ?", (nguoi,)),
                                         ("chung", "bo_nao IS NULL AND nguoi IS NULL", ())):
            for dong in bang.doc(self.kho.nd, ModelBoNao, dieu_kien, tham_so):
                if dong.model_chinh is not None:
                    return kiem(ModelDaChon(model=dong.model_chinh, muc_nghi=dong.muc_nghi, tang=tang))
        raise TuChoi("chon_model: chưa có dòng model nào, kể cả dòng chung")


def dung_chu_dau_tien(noi, ten, ten_bo_nao, dau_hieu, sinh_ma, luc) -> tuple[str, str]:
    """Đường dựng người đầu tiên: tạo kho hệ thống, chủ và bộ não đầu của chủ. Trả (mã chủ, mã bộ não).

    Chỉ chạy được khi dấu hiệu nói đang ở cổng tại máy và có chìa tại máy, và chỉ khi sổ chưa có người nào: sổ đã có
    một người thì từ chối, không có cách dựng chủ lần hai. Ngữ cảnh mở kho lần này là ngữ cảnh của chính người sắp
    được ghi vào sổ."""
    if (type(noi) is not NoiDuLieu or type(dau_hieu) is not DauHieu or not callable(sinh_ma) or type(luc) is not int
            or not all(type(c) is str and c.strip() for c in (ten, ten_bo_nao))):
        raise TuChoi("dựng chủ đầu tiên: nơi dữ liệu, tên, dấu hiệu, hàm sinh mã hay giờ không đúng")
    if not (kiem(dau_hieu).cong == "tai_may" and dau_hieu.co_chia_tai_may is True):
        raise TuChoi("dựng chủ đầu tiên: chỉ làm được ở cổng tại máy, có chìa tại máy")
    ma_chu, ma_bo_nao = sinh_ma("nguoi"), sinh_ma("bo_nao")
    tam = NguCanhNguoi(nguoi=ma_chu, cap="chu", bo_nao=ma_bo_nao, cua="web", tai_may=True, phien=sinh_ma("phien"))
    kho = mo.mo_he_thong(noi, tam, tao=not noi.he_thong.exists())
    try:
        nd = kho.nd
        bang.bao_dam(nd)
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
        SoVetThat(kho, sinh_ma).ghi(DongVetMoi(
            nguoi=Ai(loai="nguoi", ma=ma_chu), cua="web", loai="doi_quyen", ban_hien_chuong=0, ban_cong_cu=0,
            noi_dung_da_che=f"Dựng chủ hệ thống đầu tiên {ma_chu} và bộ não {ma_bo_nao}"), luc)
    finally:
        kho.dong()
    return ma_chu, ma_bo_nao


def mo_so_nguoi(noi, sinh_ma, khoa_bam, tra_khach=None, thanh_vien_nhom=None) -> SoNguoiThat:
    """Mở Sổ người trên kho hệ thống đã có, cùng Sổ vết của kho đó. Chưa dựng chủ thì chưa có kho để mở."""
    kho = mo.mo_he_thong(noi, NGU_CANH_MO_SO)
    try:
        return SoNguoiThat(kho, sinh_ma, SoVetThat(kho, sinh_ma), khoa_bam, tra_khach, thanh_vien_nhom)
    except BaseException:
        kho.dong()
        raise
