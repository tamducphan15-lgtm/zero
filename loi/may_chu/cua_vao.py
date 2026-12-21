"""Cửa vào của lõi (phiếu 1.10, gạch 9e, 9f, 9j, 9k; bài 10a, 10d, 10g; trang Nền kỹ thuật, bản sửa 6).

Đây là chỗ DUY NHẤT của máy chủ biến một dấu hiệu ở một cửa thành người đã niêm dấu, hoặc thành câu "chưa mở". Mọi
đường của khung, và mọi kênh sau này, chỉ nhận ngữ cảnh người từ đây; ngoài tệp này không code nào của máy chủ gọi
ba hàm nhận dấu hiệu của Sổ người (có bài quét).

- Mỗi lời gọi `CuaVao.luot` là MỘT lượt: hỏi lại Sổ người, không nhớ gì của lượt trước. Cửa vào không cất ngữ cảnh ở
  ô nào; thứ trả ra là một `Luot`, sống đúng một lượt, bên gọi đóng khi lượt xong.
- Xử đủ bốn câu trả lời của Sổ người. Người lạ, người chưa được mở, người bị khoá, bộ não không có vai: cùng một câu
  `CAU_CHUA_MO`, không lộ ai có trong sổ. Người chưa thấy dòng báo quyền xem: trả đúng hằng `DONG_BAO_XEM`; cửa hiện
  xong thì gọi `da_hien_bao_xem`. Người ở nhiều bộ não chưa chọn: trả danh sách bộ não của chính người đó.
- Giới hạn nhịp đặt TRƯỚC lời gọi nhận diện, vì Sổ người ghi một dòng vết cho mỗi lần từ chối và dòng đó giữ lâu:
  trần theo định danh ở mỗi cửa, trần tổng của mỗi cửa mỗi giờ, ở cổng ngoài thêm trần theo địa chỉ nguồn. Chỉ đếm
  lần Sổ người trả "không rõ là ai" hay "chưa mở"; người đã được nhận thì chỉ còn trần theo định danh. Quá trần thì trả cùng câu chưa mở và chỉ đếm. Ở cửa web, định danh không đúng khuôn mã phiên thì
  không hỏi Sổ người, không ghi dòng nào.
- `Luot` mở sổ của bộ não bằng CHÍNH ngữ cảnh của người của lượt (tầng kho xét: người đang ở đúng bộ não, hoặc Chủ),
  dựng Sổ vết có hàm ký và hàm giờ qua lối khởi động, đóng kho khi lượt xong. Không sổ nào dùng chung qua lượt.
- Lát này không tự mở phiên: mở phiên là việc của tầng đăng nhập (lát 1.11)."""

import hashlib
import re
import threading
from dataclasses import dataclass

from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import (DONG_BAO_XEM, CanChonBoNao, ChuaMo, ChuaThayBaoXem, DauHieu, KhongBietLaAi,
                                   NguCanhNguoi)
from loi.kho import mo
from loi.kho.loi import KhongCoKho
from loi.may_chu.khoi_dong import gio_may
from loi.nguoi.xem import QuyenXem

CAU_CHUA_MO = "Zero chưa mở cho anh chị ở cửa này."
CAU_CHON_BO_NAO = "Anh chị đang ở nhiều bộ não. Hãy chọn một bộ não."
DA_VAO, CHUA_MO, BAO_XEM, CHON_BO_NAO = "da_vao", "chua_mo", "bao_xem", "chon_bo_nao"
KHUON_MA_PHIEN = re.compile(r"[A-Za-z0-9_-]{43}")  # mã phiên web: 32 byte ngẫu nhiên viết thành 43 chữ
GIO = 3600 * 1000  # mili giây
NHO_NHIEU_NHAT = 4096  # số định danh đã được nhận mà cửa vào nhớ (chỉ bản băm), để trần tổng không chặn người thật


@dataclass(frozen=True)
class Tran:
    """Trần số lần bị từ chối trong một giờ. Con số do lát 1.10 đề nghị, điều phối duyệt."""

    dinh_danh: int = 10  # cùng một định danh ở một cửa
    tong: int = 600  # mọi định danh ở một cửa của một cổng
    nguon: int = 120  # một địa chỉ nguồn, chỉ ở cổng ngoài


class Luot:
    """Một lượt của một người đã niêm dấu. Sống đúng một lượt: dùng với `with`, hoặc gọi `dong()` khi lượt xong."""

    def __init__(self, loi, nguoi, luc: int):
        self._nguoi = mo.can_nguoi(nguoi, loi.noi.goc_that())
        self._loi, self.luc, self._kho, self._vet = loi, luc, {}, {}

    def nguoi(self):
        """Ngữ cảnh có dấu của người của lượt này. Bên gọi dùng trong lượt, không cất qua lượt."""
        if self._nguoi is None:
            raise TuChoi("lượt đã đóng: phải qua cửa vào lại")
        return self._nguoi

    def so_vet(self, bo_nao=None):
        """Sổ vết thật của một bộ não (mặc định: bộ não của lượt), mở bằng chính ngữ cảnh của người của lượt. Sổ của
        bộ não chưa có trên đĩa thì chỉ lượt của Chủ tạo được."""
        nguoi = self.nguoi()
        bo_nao = nguoi.bo_nao if bo_nao is None else bo_nao
        if bo_nao not in self._vet:
            noi = self._loi.noi
            try:
                kho = mo.mo_so_bo_nao(noi, nguoi, bo_nao,
                                      tao=nguoi.cap == "chu" and not noi.so_bo_nao(bo_nao).exists())
            except KhongCoKho:
                raise TuChoi("sổ của bộ não này chưa có trên đĩa: lượt đầu của Chủ ở bộ não này sẽ tạo") from None
            self._kho[bo_nao] = kho
            self._vet[bo_nao] = self._loi.dung_so_vet(kho)
        return self._vet[bo_nao]

    def quyen_xem(self) -> QuyenXem:
        """Quyền xem của lượt này: dòng xem rơi vào Sổ vết của đúng bộ não, mở bằng ngữ cảnh của người của lượt."""
        self.nguoi()
        return QuyenXem(self._loi.so, self.so_vet)

    def dong(self) -> None:
        cac, self._kho, self._vet, self._nguoi = list(self._kho.values()), {}, {}, None
        for kho in cac:
            kho.dong()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.dong()


def mo_luot(loi, nguoi: NguCanhNguoi, luc: int) -> Luot:
    """Một lượt cho một ngữ cảnh đã có dấu của đúng gốc dữ liệu này (việc nền chạy thay người giao việc). Ngữ cảnh
    dựng tay, bản chép, hay ngữ cảnh của gốc khác: từ chối."""
    return Luot(loi, mo.can_nguoi(nguoi, loi.noi.goc_that()), luc)


@dataclass(frozen=True)
class KetQua:
    """Câu trả lời của cửa vào cho một lượt. `loai` là `da_vao` thì `luot` có lượt; còn lại `cau` là câu để hiện."""

    loai: str
    cau: str = ""
    bo_nao: tuple = ()
    luot: Luot | None = None


_KHONG = KetQua(CHUA_MO, CAU_CHUA_MO)


def _bam(chu: str) -> str:
    return hashlib.sha256(chu.encode("utf-8", "surrogatepass")).hexdigest()[:24]


class CuaVao:
    def __init__(self, loi, gio=gio_may, tran: Tran = Tran()):
        self._loi, self._gio, self._tran = loi, gio, tran
        self._cho = threading.Lock()
        self._moc, self._dem, self._qua_tran = None, {}, 0
        self._da_nhan = {}  # bản băm của định danh đã được nhận -> giờ nhận gần nhất; không giữ người, không giữ mã

    # ---------- giới hạn nhịp ----------

    def _khoa_dem(self, cua: str, dau_hieu: DauHieu, nguon) -> list:
        """(ô đếm, trần) của một lần hỏi. Ô `tong` là ô cuối."""
        cac = [(("dinh_danh", cua, _bam(dau_hieu.dinh_danh)), self._tran.dinh_danh)]
        if dau_hieu.cong == "ngoai":
            cac.append((("nguon", cua, str(nguon)), self._tran.nguon))
        return cac + [(("tong", cua, dau_hieu.cong), self._tran.tong)]

    def _qua_tran_chua(self, luc: int, khoa: list) -> bool:
        with self._cho:
            if luc // GIO != self._moc:
                self._moc, self._dem = luc // GIO, {}
            da_nhan = khoa[0][0][2] in self._da_nhan
            for o, tran in khoa:
                if o[0] != "dinh_danh" and da_nhan:
                    continue  # người đã được nhận không bị cơn dội của người lạ chặn ngoài cửa (trần tổng, trần nguồn)
                if self._dem.get(o, 0) >= tran:
                    self._qua_tran += 1
                    return True
            return False

    def _dem_tu_choi(self, khoa: list) -> None:
        with self._cho:
            for o, _ in khoa:
                self._dem[o] = self._dem.get(o, 0) + 1
            self._da_nhan.pop(khoa[0][0][2], None)

    def _nho_da_nhan(self, khoa: list, luc: int) -> None:
        with self._cho:
            if len(self._da_nhan) >= NHO_NHIEU_NHAT:
                del self._da_nhan[min(self._da_nhan, key=self._da_nhan.get)]
            self._da_nhan[khoa[0][0][2]] = luc

    def dem_qua_tran(self) -> int:
        """Số lần đã trả câu chưa mở vì quá trần, từ lúc khởi động."""
        return self._qua_tran

    # ---------- một lượt ----------

    def _hoi(self, cua, dau_hieu, nguon, ham) -> KetQua:
        so, luc = self._loi.so, self._gio()
        if so is None or type(cua) is not str or type(dau_hieu) is not DauHieu or type(dau_hieu.dinh_danh) is not str:
            return _KHONG  # chưa có Chủ: mọi cửa trả câu chưa mở
        if cua == "web" and not KHUON_MA_PHIEN.fullmatch(dau_hieu.dinh_danh):
            return _KHONG  # không mang mã phiên đúng khuôn: không hỏi Sổ người, không ghi dòng nào
        khoa = self._khoa_dem(cua, dau_hieu, nguon)
        if self._qua_tran_chua(luc, khoa):
            return _KHONG
        try:
            kq = ham(so, luc)
        except ChuaThayBaoXem:
            return KetQua(BAO_XEM, DONG_BAO_XEM)
        except KhongBietLaAi:  # người lạ: đếm vào trần
            self._dem_tu_choi(khoa)
            return _KHONG
        except TuChoi:  # người có trong sổ: đã bị khoá, không có vai ở bộ não xin vào, nhóm chưa cho phép. Cùng một câu
            return _KHONG
        if isinstance(kq, ChuaMo):
            self._dem_tu_choi(khoa)
            return _KHONG
        if isinstance(kq, CanChonBoNao):
            return KetQua(CHON_BO_NAO, CAU_CHON_BO_NAO, bo_nao=tuple(kq.bo_nao))
        try:
            luot = Luot(self._loi, kq, luc)
        except TuChoi:
            return _KHONG
        self._nho_da_nhan(khoa, luc)
        return KetQua(DA_VAO, luot=luot)

    def luot(self, cua: str, dau_hieu: DauHieu, nguon=None) -> KetQua:
        """Một lượt ở một cửa: nhận diện lại từ đầu. `nguon` là địa chỉ nguồn của kết nối, cho trần ở cổng ngoài."""
        return self._hoi(cua, dau_hieu, nguon, lambda so, luc: so.nhan_dien(cua, dau_hieu, luc))

    def da_hien_bao_xem(self, cua: str, dau_hieu: DauHieu, nguon=None) -> bool:
        """Cửa gọi SAU KHI đã hiện đúng `DONG_BAO_XEM` cho người này. Đúng khi sổ đã ghi (hay đã ghi từ trước)."""
        def ham(so, luc):
            so.da_thay_bao_xem(cua, dau_hieu, luc)
            return so.nhan_dien(cua, dau_hieu, luc)

        kq = self._hoi(cua, dau_hieu, nguon, ham)
        if kq.luot is not None:
            kq.luot.dong()
        return kq.loai in (DA_VAO, CHON_BO_NAO)

    def chon_bo_nao(self, cua: str, dau_hieu: DauHieu, bo_nao, nguon=None) -> KetQua:
        """Lệnh ngắn chọn bộ não ở Zalo Bot chung (câu 202). Kênh Zalo của lát sau gọi qua đây."""
        return self._hoi(cua, dau_hieu, nguon, lambda so, luc: so.chon_bo_nao(cua, dau_hieu, bo_nao, luc))
