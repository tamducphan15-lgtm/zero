"""Đồ dùng chung cho bài của lát 1.9: kho thật và kho thử trong `tmp_path`, Sổ người thật trên đó, người bịa theo vai,
và thế giới giả có Sổ người THẬT cắm vào. Tên người là vai (chu, quan_ly, thanh_vien...), định danh và khoá đều bịa.

Kho thử của bài là một gốc MỚI TẠO mang đúng tên `ZeroDuLieu-thu`: tầng kho ghi dấu thu vào tệp lúc tạo và chỉ hàm
`la_kho_thu` của `loi\\kho\\mo.py` nói một kho là kho thử (câu 237); gốc tên khác là kho thật. Cả hai đều nằm trong
`tmp_path`, không bài nào đụng ổ dữ liệu của máy.

Bài chỉ đọc (không đổi người, vai, cửa đã có trong sổ) dùng chung hai kho dựng một lần cho mỗi tệp bài qua đồ dùng
`chung`; bài nào đổi sổ thì lấy kho riêng bằng `that`, `thu`, `tao_so`.

Từ phiên nối 1.9d `tai_may` chỉ có thể đúng ở cửa web, nên trên kho thử người thử khác Chủ chỉ vào được bằng cửa web
qua cổng tại máy. Bài nào cần người khác Chủ đi cửa Telegram, Zalo, khoá AI (nhóm, Zalo Bot chung, bộ bài hợp đồng M1,
băng một ngày mẫu) thì chạy trên KHO THẬT với `gan_de_ngan_da_xong`: đó là GÁN ĐÈ CỦA BÀI lên nguồn `ngan_da_xong`
của đúng một đối tượng Sổ người trong `tmp_path`, không phải đường nào của sản phẩm. Chạy không gán đè là việc của
Phần 14."""

import builtins
import inspect
import io
import itertools
import os
import sys
from collections.abc import MutableMapping
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from loi.hop_dong.chung import Model
from loi.hop_dong.cua import CUA_KHACH
from loi.hop_dong.m1_nguoi import BoNao, CuaVao, DauHieu, Goi, Nguoi, Phien

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gia"))  # để nhập được `bo_bai_hop_dong`

T0 = 1_800_000_000_000  # mili giây, giờ bịa của bài
KHOA_BAM = b"khoa-bam-bia-cua-bai-kiem-lat-1-9!!"  # khoá băm bịa, không có thật
KHOA_DANG_NHAP = b"khoa-ma-hoa-dang-nhap-bia-cua-bai"[:32]  # 32 byte bịa, đứng thay khoá con thứ tư của khoá của lõi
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
    nd = so._kho.nd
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


def quan_ly_du_cua(s, ten="ql"):
    """Một Quản lý đã có trong sổ, có dòng ở cả năm cửa của người."""
    from loi.hop_dong.cua import CUA_NGUOI

    nguoi = gieo(s, ten, "quan_ly")
    for cua in CUA_NGUOI:
        if cua != "telegram":
            them_cua(s, nguoi, ten, cua)
    return nguoi


def noi_thu_muc(tu: Path, toi: Path) -> None:
    """Tạo lối nối thư mục `tu` trỏ vào thư mục `toi`. Chỉ dùng trong `tmp_path` (máy không cho tạo symlink)."""
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(toi), str(tu))
    else:
        tu.symlink_to(toi, target_is_directory=True)


def khong_cho_dia(so) -> None:
    """Chỉ để bài chạy nhanh: kết nối của kho trong `tmp_path` không chờ đĩa xác nhận từng lần ghi. Không bài nào
    của lát này kiểm việc dữ liệu còn sau khi mất điện; mọi luật của sổ và của kho giữ nguyên."""
    so._kho.nd.execute("PRAGMA synchronous=OFF")


class _NganDaXongDoBaiGanDe:
    """GÁN ĐÈ CỦA BÀI: đứng thay nguồn `ngan_da_xong` của MỘT đối tượng Sổ người trong `tmp_path` và luôn nói đã
    xong. Sản phẩm không có lớp này, không có đường nào đặt được nó; nguồn thật vẫn luôn sai tới Phần 14."""

    def ngan_da_xong(self) -> bool:
        return True


def khoi_dong_lai(noi) -> None:
    """GÁN ĐÈ CỦA BÀI: coi như tiến trình đã khởi động lại đối với gốc dữ liệu này, để bài mở lại được Sổ người trên
    một gốc đã mở trong cùng lần chạy bài. Sản phẩm không có hàm nào như thế: trong một tiến trình, một gốc chỉ mở
    Sổ người một lần (phiên nối 1.9f, điểm M1)."""
    from loi.kho import mo

    mo._SO_NGUOI_DA_MO.discard(str(noi.goc))
    for danh_tinh in [d for d, goc in mo._DANH_TINH_SO_NGUOI.items() if goc == str(noi.goc)]:
        del mo._DANH_TINH_SO_NGUOI[danh_tinh]  # chốt theo danh tính thư mục (phiên nối 1.9g, điểm V2)


def gan_de_ngan_da_xong(so) -> None:
    """GÁN ĐÈ CỦA BÀI lên cổng một ngăn của một Sổ người thật trên kho thật, để bài thử được phần SAU cổng (người
    khác Chủ ở cửa Telegram, Zalo, khoá AI, khách). Không chứng minh gì về chính cái cổng: bài về cổng không gọi hàm
    này."""
    so._cong = _NganDaXongDoBaiGanDe()


@contextmanager
def rinh_doc_moi_truong_va_cai_dat(monkeypatch):
    """Trong khối `with`: ghi lại MỌI lần đọc biến môi trường (tên nào cũng ghi), mọi lời gọi hàm của
    `loi.kho.cau_hinh`, và mọi tệp không phải `.py` được mở để đọc. Trả danh sách các lần đọc; bài đòi danh sách
    trống, nên bài không phải đoán tên biến hay tên ô cài đặt."""
    import loi.kho.cau_hinh as cau_hinh

    da_doc, that, mo_goc = [], os.environ, builtins.open

    class MoiTruongBiRinh(MutableMapping):
        def __getitem__(self, ten):
            da_doc.append(("bien_moi_truong", ten))
            return that[ten]

        def __contains__(self, ten):
            da_doc.append(("bien_moi_truong", ten))
            return ten in that

        def get(self, ten, mac_dinh=None):
            da_doc.append(("bien_moi_truong", ten))
            return that.get(ten, mac_dinh)

        def __iter__(self):
            da_doc.append(("bien_moi_truong", "*"))
            return iter(that)

        def __len__(self):
            return len(that)

        def __setitem__(self, ten, gia_tri):
            that[ten] = gia_tri

        def __delitem__(self, ten):
            del that[ten]

    def mo(ten_tep, *a, **kw):
        if not str(ten_tep).endswith(".py"):
            da_doc.append(("tep", str(ten_tep)))
        return mo_goc(ten_tep, *a, **kw)

    def boc(ten, ham):
        def goi(*a, **kw):
            da_doc.append(("cau_hinh", ten))
            return ham(*a, **kw)

        return goi

    rinh = MoiTruongBiRinh()
    with monkeypatch.context() as m:
        m.setattr(os, "environ", rinh)
        m.setattr(os, "getenv", rinh.get)
        m.setattr(builtins, "open", mo)
        m.setattr(io, "open", mo)
        for ten, ham in list(vars(cau_hinh).items()):
            if inspect.isfunction(ham) and ham.__module__ == cau_hinh.__name__:
                m.setattr(cau_hinh, ten, boc(ten, ham))
        yield da_doc


def dung_so(cha: Path, thu: bool, da_mo: list, ky=None, **kw):
    """Một thư mục dữ liệu mới dưới `cha` có chủ, một bộ não, Sổ người thật. Chủ vào web bằng `chu-web`."""
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    goc = cha / (TEN_KHO_THU if thu else "ZeroDuLieu")
    cha.mkdir(mode=0o700)
    goc.mkdir(mode=0o700)
    noi, sinh = NoiDuLieu(goc), SinhMa()
    co_ky = {} if ky is None else {"ky": ky}
    kw.setdefault("khoa_dang_nhap", KHOA_DANG_NHAP)  # phiên nối 1.9i: bài nào thử sổ mở không khoá thì đưa None
    chu, bo_nao = dung_chu_dau_tien(noi, "Chủ thử", "Bộ não một", tai_may("lan-dau"), sinh, T0, **co_ky)
    so, dang_nhap = mo_so_nguoi(noi, sinh, KHOA_BAM, **kw, **co_ky)
    da_mo.append(so._kho)
    khong_cho_dia(so)
    s = SimpleNamespace(so=so, noi=noi, goc=goc, sinh=sinh, chu=chu, bo_nao=bo_nao, da_mo=da_mo, dang_nhap=dang_nhap)
    so._them_phien(chu, "chu-web", "máy nhà", T0)
    so._da_thay(chu, T0)
    s.anh = so.nhan_dien("web", tai_may("chu-web"), T0)
    return s


def vet_theo_bo_nao(s):
    """Hàm trả Sổ vết THẬT của từng bộ não của `s`, thứ `QuyenXem` nhận để ghi dòng xem (phiên nối 1.9c). Sổ của bộ
    não mở bằng ngữ cảnh của Chủ, mỗi bộ não một lần; `ham.da_co` là các sổ đã mở, theo mã bộ não."""
    from loi.kho import mo
    from loi.vet.so import SoVetThat

    da_co = {}

    def ham(bo_nao):
        if bo_nao not in da_co:
            kho = mo.mo_so_bo_nao(s.noi, s.anh, bo_nao, tao=not s.noi.so_bo_nao(bo_nao).exists())
            s.da_mo.append(kho)
            kho.nd.execute("PRAGMA synchronous=OFF")  # như `khong_cho_dia`: chỉ để bài chạy nhanh
            da_co[bo_nao] = SoVetThat(kho, s.sinh)
        return da_co[bo_nao]

    ham.da_co = da_co
    return ham


@pytest.fixture
def tao_so(tmp_path):
    """`tao_so(thu=False)`: một thư mục dữ liệu mới có chủ, một bộ não, Sổ người thật. Chủ vào web bằng `chu-web`."""
    dem, da_mo = itertools.count(1), []

    def tao(thu: bool = False, **kw):
        return dung_so(tmp_path / f"may_{next(dem)}", thu, da_mo, **kw)

    yield tao
    for kho in da_mo:
        kho.dong()


@pytest.fixture(scope="module")
def chung(tmp_path_factory):
    """Hai kho dựng MỘT lần cho cả tệp bài: `chung.that` và `chung.thu`, mỗi kho có sẵn chủ và một Quản lý đủ năm cửa
    (`.ql`). Chỉ cho bài không đổi người, vai, cửa đã có: bài được thêm người của riêng nó và ghi vết, và phải đếm
    vết theo số tăng thêm chứ không theo số tuyệt đối."""
    cha, da_mo = tmp_path_factory.mktemp("chung"), []
    hai = SimpleNamespace(that=dung_so(cha / "may_that", False, da_mo), thu=dung_so(cha / "may_thu", True, da_mo))
    for s in (hai.that, hai.thu):
        s.ql = quan_ly_du_cua(s)
    yield hai
    for kho in da_mo:
        kho.dong()


@pytest.fixture(scope="module")
def chung_xong(tmp_path_factory):
    """Một kho THẬT dựng một lần cho cả tệp bài, cổng một ngăn do BÀI GÁN ĐÈ là đã xong (xem `gan_de_ngan_da_xong`).
    Cho bài chỉ thêm người của riêng nó."""
    da_mo = []
    s = dung_so(tmp_path_factory.mktemp("chung_xong") / "may_xong", False, da_mo)
    gan_de_ngan_da_xong(s.so)
    yield s
    for kho in da_mo:
        kho.dong()


@pytest.fixture
def that(tao_so):
    return tao_so()


@pytest.fixture
def xong(tao_so):
    """Kho THẬT của riêng một bài, cổng một ngăn do BÀI GÁN ĐÈ là đã xong (xem `gan_de_ngan_da_xong`)."""
    s = tao_so()
    gan_de_ngan_da_xong(s.so)
    return s


@pytest.fixture
def thu(tao_so):
    return tao_so(thu=True)


class SoNguoiChoTheGioi:
    """Vỏ mỏng của bài, để thế giới giả gieo được người vào Sổ người THẬT mà không sửa thế giới giả.

    - `khai`, `nguon`: hai chỗ thế giới giả sờ ruột bản giả; ở đây chúng ghi dòng thật vào sổ thật, đúng mã thế giới
      giả đưa. Khách chưa có bảng hồ sơ (Phần 12) nên khách đi qua khe `tra_khach` của bản thật.
    - `nhan_dien`, `da_thay_bao_xem`, `chon_nguon`, `chon_model`: đưa NGUYÊN lời gọi cho bản thật, không đổi cửa,
      không đổi cổng, không sửa ô nào của kết quả (phiên nối 1.9d bỏ phần đổi cổng của vỏ cũ). Sổ nằm trên KHO THẬT
      và nguồn `ngan_da_xong` của nó do BÀI GÁN ĐÈ là đã xong, ở `tao_the_gioi_that`.
    - Dòng model chung của vỏ là một model bịa KHÔNG phải loại gia: bản thật không trả model loại gia ngoài kho thử."""

    def __init__(self, so, chu: str):
        self.so, self._chu, self._khach, self._sinh = so, chu, {}, SinhMa(900_000)
        self.nguon = _NguonThat(self)
        so._tra_khach = lambda cua, dinh_danh: self._khach.get((cua, dinh_danh))
        so._dat_model(None, None, Model(loai_model="claude_goi", ten="model-bia-cua-bai"), T0)

    def khai(self, cua, dinh_danh, nguoi, vai: dict, phien, la_chu=False, da_thay=True):
        from loi.nguoi import bang

        nd, so = self.so._kho.nd, self.so
        if cua in CUA_KHACH:
            self._khach[(cua, dinh_danh)] = (nguoi, next(iter(vai)), phien)
            return
        if not la_chu:
            bang.them(nd, Nguoi(ma=nguoi, luc_tao=T0, ban=Nguoi.BAN, ten=f"Người thử {dinh_danh}",
                                trang_thai="dang_dung", la_chu=False, hai_lop=False,
                                luc_thay_bao_xem=T0 if da_thay else None))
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

    def da_thay_bao_xem(self, cua, dau_hieu, luc):
        return self.so.da_thay_bao_xem(cua, dau_hieu, luc)

    def nhan_dien(self, cua, dau_hieu, luc):
        return self.so.nhan_dien(cua, dau_hieu, luc)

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
        bang.them(self._vo.so._kho.nd, Goi(
            ma=self._vo._sinh("goi"), luc_tao=T0, ban=Goi.BAN, nguoi=khoa[0], hang="claude", ten="Gói thử",
            dang_dung=True, ngan="chung", thu_muc="goi/thu", trang_thai="da_dang_nhap"))


@pytest.fixture
def tao_the_gioi_that(tmp_path):
    """Hàm tạo thế giới giả có Sổ người THẬT trên một KHO THẬT mới (mỗi lần gọi một thư mục dữ liệu).

    GÁN ĐÈ CỦA BÀI: nguồn `ngan_da_xong` của Sổ người này do bài đặt là đã xong (`gan_de_ngan_da_xong`), vì thế giới
    giả có Quản lý ở cửa telegram, người hai bộ não ở zalo_bot, khách ở zalo_oa, là những người kho thật chưa nhận
    khi ngăn chưa xong, và kho thử không nhận từ cổng ngoài. Không đổi cửa, không đổi cổng của ai. Bộ bài hợp đồng
    M1 và băng một ngày mẫu chạy không gán đè là việc của Phần 14."""
    from kiem_thu.conftest import niem
    from loi.hop_dong.gia.the_gioi import tao_the_gioi
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    dem, da_mo = itertools.count(1), []

    def tao(**kw):
        goc = tmp_path / f"the_gioi_{next(dem)}" / "ZeroDuLieu"
        goc.parent.mkdir(mode=0o700)
        goc.mkdir(mode=0o700)

        def so_nguoi(tg):
            rieng = SinhMa(800_000)  # mã của riêng sổ thật, để bộ đếm mã của thế giới giả không bị lệch
            dat_san = {"nguoi": tg.nguoi_ma["anh"], "bo_nao": tg.bo_nao}
            noi = NoiDuLieu(goc)
            chu, _ = dung_chu_dau_tien(noi, "Chủ thử", "Bộ não một", tai_may("lan-dau"),
                                       lambda b: dat_san.pop(b, None) or rieng(b), T0)
            so, _ = mo_so_nguoi(noi, rieng, KHOA_BAM)
            da_mo.append(so._kho)
            khong_cho_dia(so)
            so._da_thay(chu, T0)
            assert so.kho_thu is False
            gan_de_ngan_da_xong(so)  # GÁN ĐÈ CỦA BÀI, xem lời ghi của đồ dùng này
            return SoNguoiChoTheGioi(so, chu)

        tg = tao_the_gioi(niem=niem, so_nguoi=so_nguoi, **kw)
        tg.goc_du_lieu = goc
        return tg

    yield tao
    for kho in da_mo:
        kho.dong()

# ---------- lát 1.13 (đường chạy nhanh): bài của thư mục này chỉ chạy ở tầng `lat` ----------
# Phiếu 1.13 kê thư mục này ở mục 7, nên tầng ghi của lát 1.13 gom cả bài của lát 1.9 vào: cộng với bài của bộ
# gác thì vượt trần 60 giây (đo ngày 21/12/2026: riêng năm thư mục của phiếu đã 60 giây). Luật của dự án là gắn nhãn
# `cham`, không nâng trần. Bài ở đây vẫn chạy đủ ở tầng `lat`; các tệp trong `_GIU_O_TANG_GHI` là bài soi đúng chỗ
# lát 1.13 đụng nên vẫn chạy ở tầng ghi. Điều phối không muốn thì xoá khối này.
_GIU_O_TANG_GHI = ("test_loi_dang_nhap.py", "test_cong_mot_ngan.py")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    day = Path(__file__).resolve().parent
    for mot in items:
        if mot.path.parent == day and mot.path.name not in _GIU_O_TANG_GHI:
            mot.add_marker(pytest.mark.cham)
