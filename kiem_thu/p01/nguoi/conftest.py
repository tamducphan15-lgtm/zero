"""Đồ dùng chung cho bài của lát 1.9: kho thật và kho thử trong `tmp_path`, Sổ người thật trên đó, người bịa theo vai,
và thế giới giả có Sổ người THẬT cắm vào. Tên người là vai (chu, quan_ly, thanh_vien...), định danh và khoá đều bịa.

Kho thử là thư mục dữ liệu mang đúng tên `ZeroDuLieu-thu` (trang Nền kỹ thuật chỉ định kho thử bằng tên thư mục);
thư mục tên khác là kho thật. Cả hai đều nằm trong `tmp_path`, không bài nào đụng ổ dữ liệu của máy."""

import dataclasses
import itertools
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from loi.hop_dong.chung import Model
from loi.hop_dong.cua import CUA_KHACH
from loi.hop_dong.m1_nguoi import BoNao, CuaVao, DauHieu, Goi, NguCanhNguoi, Nguoi, Phien

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gia"))  # để nhập được `bo_bai_hop_dong`

T0 = 1_800_000_000_000  # mili giây, giờ bịa của bài
KHOA_BAM = b"khoa-bam-bia-cua-bai-kiem-lat-1-9!!"  # khoá băm bịa, không có thật
TEN_KHO_THU = "ZeroDuLieu-thu"


def ma(bang: str, so: int) -> str:
    return f"{bang}_{so:026d}"


class SinhMa:
    def __init__(self, dau: int = 1):
        self._dem = itertools.count(dau)

    def __call__(self, bang: str) -> str:
        return ma(bang, next(self._dem))


def dau(dinh_danh: str, cong: str = "ngoai", chia: bool = False, **kw) -> DauHieu:
    return DauHieu(dinh_danh=dinh_danh, cong=cong, co_chia_tai_may=chia, **kw)


def tai_may(dinh_danh: str, **kw) -> DauHieu:
    return dau(dinh_danh, "tai_may", True, **kw)


def doc_vet(so_vet) -> tuple:
    """Mọi dòng vết đang nằm trong kho của sổ, theo thứ tự ghi: bài đọc thẳng bảng qua kết nối của kho, vì Sổ vết
    thật không còn thuộc tính `dong` (phiên nối 1.8d)."""
    from kiem_thu.p01.vet.conftest import doc_vet as doc

    return doc(so_vet)


def doc_tin_bao(so_vet) -> dict:
    """Mọi tin báo đang nằm trong kho của sổ: đọc thẳng bảng, vì Sổ vết thật không còn thuộc tính `tin_bao`."""
    from kiem_thu.p01.vet.conftest import doc_tin_bao as doc

    return doc(so_vet)


def so_dong_vet(so, loai: str | None = None) -> int:
    """Đếm dòng vết của kho hệ thống bằng một câu hỏi, để bài quét nhiều cửa không phải đọc lại cả sổ."""
    nd = so.kho.nd
    if loai is None:
        return nd.execute("SELECT COUNT(*) FROM vet").fetchone()[0]
    return nd.execute("SELECT COUNT(*) FROM vet WHERE loai = ?", (loai,)).fetchone()[0]


def gieo(s, ten: str, cap: str | None = "thanh_vien", cua: str = "telegram", bo_nao: str | None = None,
         da_thay: bool = True) -> str:
    """Đặt thẳng một người vào sổ, không qua hàm mời: để bài có người sẵn trong sổ cả trên kho thật.
    Định danh thô ở cửa là `<ten>-<cua>`. Trả mã người."""
    so = s.so
    ng = so._them_nguoi(f"Người thử {ten}", T0)
    if cap is not None:
        so._dat_vai(ng.ma, bo_nao or s.bo_nao, cap, T0)
    them_cua(s, ng.ma, ten, cua)
    if da_thay:
        so._da_thay(ng.ma, T0)
    return ng.ma


def them_cua(s, nguoi: str, ten: str, cua: str) -> str:
    if cua == "web":
        return s.so._them_phien(nguoi, f"{ten}-web", "máy thử", T0)
    return s.so._them_cua(nguoi, cua, f"{ten}-{cua}", T0)


@pytest.fixture
def tao_so(tmp_path):
    """`tao_so(thu=False)`: một thư mục dữ liệu mới có chủ, một bộ não, Sổ người thật. Chủ vào web bằng `chu-web`."""
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    dem, da_mo = itertools.count(1), []

    def tao(thu: bool = False, **kw):
        goc = tmp_path / f"may_{next(dem)}" / (TEN_KHO_THU if thu else "ZeroDuLieu")
        goc.parent.mkdir(mode=0o700)
        goc.mkdir(mode=0o700)
        noi, sinh = NoiDuLieu(goc), SinhMa()
        chu, bo_nao = dung_chu_dau_tien(noi, "Chủ thử", "Bộ não một", tai_may("lan-dau"), sinh, T0)
        so = mo_so_nguoi(noi, sinh, KHOA_BAM, **kw)
        da_mo.append(so.kho)
        s = SimpleNamespace(so=so, noi=noi, goc=goc, sinh=sinh, chu=chu, bo_nao=bo_nao)
        so._them_phien(chu, "chu-web", "máy nhà", T0)
        so._da_thay(chu, T0)
        s.anh = so.nhan_dien("web", tai_may("chu-web"), T0)
        return s

    yield tao
    for kho in da_mo:
        kho.dong()


@pytest.fixture
def that(tao_so):
    return tao_so()


@pytest.fixture
def thu(tao_so):
    return tao_so(thu=True)


class SoNguoiChoTheGioi:
    """Vỏ mỏng của bài, để thế giới giả gieo được người vào Sổ người THẬT mà không sửa thế giới giả.

    - `khai`, `nguon`: hai chỗ thế giới giả sờ ruột bản giả; ở đây chúng ghi dòng thật vào sổ thật, đúng mã thế giới
      giả đưa. Khách chưa có bảng hồ sơ (Phần 12) nên khách đi qua khe `tra_khach` của bản thật.
    - `nhan_dien`: sổ nằm trên kho thử, nơi người thử chỉ vào được qua cổng tại máy; thế giới giả lại để người vào từ
      cổng ngoài. Vỏ đưa dấu hiệu qua cổng tại máy rồi trả lại ô `tai_may` đúng như dấu hiệu gốc. Mọi luật khác là
      của bản thật."""

    def __init__(self, so, chu: str):
        self.so, self._chu, self._khach, self._sinh = so, chu, {}, SinhMa(900_000)
        self.nguon = _NguonThat(self)
        so._tra_khach = lambda cua, dinh_danh: self._khach.get((cua, dinh_danh))
        so._dat_model(None, None, Model(loai_model="gia", ten="gia-1"), T0)

    def khai(self, cua, dinh_danh, nguoi, vai: dict, phien, la_chu=False):
        from loi.nguoi import bang

        nd, so = self.so.kho.nd, self.so
        if cua in CUA_KHACH:
            self._khach[(cua, dinh_danh)] = (nguoi, next(iter(vai)), phien)
            return
        if not la_chu:
            bang.them(nd, Nguoi(ma=nguoi, luc_tao=T0, ban=Nguoi.BAN, ten=f"Người thử {dinh_danh}",
                                trang_thai="dang_dung", la_chu=False, hai_lop=False, luc_thay_bao_xem=T0))
        for bo_nao, cap in vai.items():
            if not bang.doc(nd, BoNao, "ma = ?", (bo_nao,)):
                bang.them(nd, BoNao(ma=bo_nao, luc_tao=T0, ban=BoNao.BAN, ten="Bộ não thử", chu=self._chu,
                                    thu_muc=f"bo_nao/{bo_nao}"))
            if not la_chu:
                so._dat_vai(nguoi, bo_nao, cap, T0)
        if cua == "web":
            bang.them(nd, Phien(ma=phien, luc_tao=T0, ban=Phien.BAN, nguoi=nguoi, thiet_bi="máy thử", luc_cuoi=T0,
                                van_tay_phien=so._bam("web", dinh_danh)))
        else:
            bang.them(nd, CuaVao(ma=phien, luc_tao=T0, ban=CuaVao.BAN, nguoi=nguoi, loai=cua,
                                 dinh_danh=so._bam(cua, dinh_danh)))

    def nhan_dien(self, cua, dau_hieu, luc):
        qua_tai_may = dau_hieu
        if type(dau_hieu) is DauHieu:
            qua_tai_may = dataclasses.replace(dau_hieu, cong="tai_may", co_chia_tai_may=True)
        kq = self.so.nhan_dien(cua, qua_tai_may, luc)
        if type(kq) is NguCanhNguoi:
            kq = dataclasses.replace(kq, tai_may=dau_hieu.cong == "tai_may" and dau_hieu.co_chia_tai_may)
        return kq

    def chon_nguon(self, nguoi, bo_nao, luc):
        return self.so.chon_nguon(nguoi, bo_nao, luc)

    def chon_model(self, chat, loai_viec, bo_nao, nguoi, viec):
        return self.so.chon_model(chat, loai_viec, bo_nao, nguoi, viec)


class _NguonThat(dict):
    """`so_nguoi.nguon[(người, bộ não)] = ...` của thế giới giả thành một dòng `goi` thật đã đăng nhập của người đó."""

    def __init__(self, vo):
        super().__init__()
        self._vo = vo

    def __setitem__(self, khoa, gia_tri):
        from loi.nguoi import bang

        super().__setitem__(khoa, gia_tri)
        bang.them(self._vo.so.kho.nd, Goi(
            ma=self._vo._sinh("goi"), luc_tao=T0, ban=Goi.BAN, nguoi=khoa[0], hang="claude", ten="Gói thử",
            dang_dung=True, ngan="chung", thu_muc="goi/thu", trang_thai="da_dang_nhap"))


@pytest.fixture
def tao_the_gioi_that(tmp_path):
    """Hàm tạo thế giới giả có Sổ người THẬT trên một kho thử mới (mỗi lần gọi một thư mục dữ liệu)."""
    from loi.hop_dong.gia.the_gioi import tao_the_gioi
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    dem, da_mo = itertools.count(1), []

    def tao(**kw):
        goc = tmp_path / f"the_gioi_{next(dem)}" / TEN_KHO_THU
        goc.parent.mkdir(mode=0o700)
        goc.mkdir(mode=0o700)

        def so_nguoi(tg):
            rieng = SinhMa(800_000)  # mã của riêng sổ thật, để bộ đếm mã của thế giới giả không bị lệch
            dat_san = {"nguoi": tg.nguoi_ma["anh"], "bo_nao": tg.bo_nao}
            noi = NoiDuLieu(goc)
            chu, _ = dung_chu_dau_tien(noi, "Chủ thử", "Bộ não một", tai_may("lan-dau"),
                                       lambda b: dat_san.pop(b, None) or rieng(b), T0)
            so = mo_so_nguoi(noi, rieng, KHOA_BAM)
            da_mo.append(so.kho)
            so._da_thay(chu, T0)
            return SoNguoiChoTheGioi(so, chu)

        tg = tao_the_gioi(so_nguoi=so_nguoi, **kw)
        tg.goc_du_lieu = goc
        return tg

    yield tao
    for kho in da_mo:
        kho.dong()
