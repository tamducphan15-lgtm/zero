"""Lõi đăng nhập (phiếu 1.11, phiên 1.11a; bước 1, 3, 4, 6, 7, 8 và câu 259, 272).

`TangDangNhap` cầm đúng một thứ: lối đăng nhập mà lối khởi động trao (`nhan_loi` là hàm đưa cho `trao_dang_nhap`).
Nó không mở kho, không cầm kết nối, không cầm khoá, không giữ ngữ cảnh người nào qua lượt: mọi thứ cất hay đọc đi qua
các hàm hẹp của lối đăng nhập. Lối nằm trong một sổ kín theo danh tính của tầng, không ở ô nào và không hàm nào trả ra.

- Đăng nhập: tên đăng nhập là tên của người, so không phân hoa thường, bỏ khoảng trắng đầu cuối. Thứ tự: khoá tạm,
  tìm người (người bị khoá hay chưa được mở thì như không có), so mật khẩu, hai lớp nếu người đó đã bật (câu 272: tuỳ
  chọn), rồi mới `mo_phien`. Mọi lần hỏng trả CÙNG một kết quả, dù người có tồn tại hay không.
- Khoá tạm (bước 3): sai 5 lần, mỗi lần cách lần trước dưới 15 phút, thì khoá 15 phút kể từ lần sai cuối; đếm theo
  tên đăng nhập đã chuẩn hoá và theo địa chỉ. Trong lúc khoá, mật khẩu đúng cũng không vào được và không đếm thêm.
- Phiên (câu 259): không tick thì nghỉ quá 4 giờ hay quá 24 giờ từ lúc mở là hết; tick thì nghỉ quá 30 ngày hay quá
  90 ngày từ lúc mở là hết. Lựa chọn nằm ở đầu ô `thiet_bi` của phiên (`giu|` hoặc `ngan|`), vì bảng phiên chưa có
  cột riêng. `xet_phien` là chỗ xét, cửa vào gọi mỗi lượt (phiên 1.11c nối).
- Mật khẩu đổi bằng đường nào thì mọi đường dẫn cấp lại chưa dùng của người đó chết ngay.

- Hai lớp (phiên 1.11b, câu 272): TUỲ CHỌN với mọi người, kể cả Chủ và Quản lý. Bật: `bat_dau_hai_lop` sinh bí mật,
  người gõ một mã đúng ở `xac_nhan_hai_lop` mới coi là đã bật, lúc đó nhận mười mã dự phòng (chỉ hiện lần đó). Lần
  bật dở nằm trong bộ nhớ của tầng 15 phút, theo mã người (không giữ ngữ cảnh nào). Sinh lại mã dự phòng cần mật
  khẩu; TẮT cần mật khẩu VÀ một mã hai lớp hay mã dự phòng (như Javis, mã 30.10; phiên 1.11c). Hàm kiểm mã mặc định nhận mã 6 số theo giờ (lệch một bước, một mã không dùng lại được) hoặc mã dự phòng.
- Đổi mật khẩu của chính mình thì phiên đang dùng ở lại, các nơi khác bị đăng xuất; đặt lại bằng đường cấp lại hay
  lệnh cứu thì mọi phiên chết.

Mật khẩu, mã hai lớp, bí mật hai lớp, mã dự phòng, mã cấp lại, mã phiên thô không vào nhật ký, vết hay lời lỗi: tệp
này không gọi nhật ký."""

import ipaddress
import re
import secrets
import unicodedata
import weakref
from dataclasses import dataclass, field

from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import DauHieu, NguCanhNguoi, kiem_dau
from loi.nguoi.dang_nhap import hai_lop as hl_
from loi.nguoi.dang_nhap import mat_khau as mk_
from loi.nguoi.so import LoiDangNhap

PHUT, GIO, NGAY = 60_000, 3_600_000, 86_400_000  # mili giây
SAI_TOI_DA, CUA_SO_SAI, KHOA_BAO_LAU = 5, 15 * PHUT, 15 * PHUT  # bước 3
NGHI_NGAN, TRAN_NGAN = 4 * GIO, 24 * GIO  # không tick ô giữ tôi đăng nhập (câu 259)
NGHI_GIU, TRAN_GIU = 30 * NGAY, 90 * NGAY  # có tick
KHUON_MA_PHIEN = re.compile(r"[A-Za-z0-9_-]{43}")  # `secrets.token_urlsafe(32)`, khuôn cửa vào của lát 1.10 nhận
DAI_NHAT_TEN, DAI_NHAT_DIA_CHI, DAI_NHAT_THIET_BI = 200, 200, 200
CAU_HONG = ("Tên đăng nhập hoặc mật khẩu không đúng. Sai 5 lần trong 15 phút thì bị khoá 15 phút, kể cả khi sau đó "
            "gõ đúng.")
CAU_CAN_HAI_LOP = "Nhập mã xác thực hai lớp để vào."
CAU_DA_BAT_HAI_LOP = ("Xác thực hai lớp đang bật. Muốn đổi sang máy khác thì tắt đi (cần mật khẩu và một mã hai lớp) rồi "
                      "bật lại.")
CHO_BAT_HAI_LOP = 15 * PHUT  # lần bật dở (đã có bí mật, chưa gõ mã đúng) sống ngần này trong bộ nhớ

_LOI_CUA_TANG = weakref.WeakKeyDictionary()  # sổ kín: tầng đăng nhập ra lối đăng nhập nó được trao


def chuan_ten(ten) -> str | None:
    """Tên đăng nhập đã chuẩn hoá (một dạng Unicode, bỏ khoảng trắng đầu cuối, gộp khoảng trắng giữa, không phân hoa
    thường), cùng cách Sổ người so tên. Trống khi không phải chuỗi, rỗng hay quá dài."""
    if type(ten) is not str or len(ten) > 4 * DAI_NHAT_TEN:
        return None
    chuan = unicodedata.normalize("NFC", " ".join(unicodedata.normalize("NFC", ten).split())).casefold()
    return chuan if 0 < len(chuan) <= DAI_NHAT_TEN else None


@dataclass(frozen=True)
class KetQuaDangNhap:
    """Kết quả một lần đăng nhập. `trang_thai`: `duoc` (đã mở phiên), `can_hai_lop` (mật khẩu đúng, người này đã bật
    hai lớp, chưa đưa mã: gửi lại cùng tên, mật khẩu, kèm mã), `hong` (mọi trường hợp khác, cùng một câu).
    `ma_phien` là mã phiên THÔ, chỉ để đặt bánh phiên; không hiện khi in đối tượng này."""

    trang_thai: str
    cau: str | None = None
    ma_phien: str | None = field(default=None, repr=False)
    nguoi: str | None = None
    giu: bool = False
    song_giay: int | None = None  # tuổi dài nhất của bánh phiên; trống thì bánh chỉ sống tới khi đóng trình duyệt


@dataclass(frozen=True)
class ChoBatHaiLop:
    """Thứ trang cần để người dùng thêm Zero vào app Authenticator: `duong_otpauth` để vẽ mã QR, `bi_mat` để nhập
    tay. Chưa bật gì: phải gõ một mã đúng ở `xac_nhan_hai_lop` trước giờ `het_luc`. Hai ô đầu không hiện khi in."""

    bi_mat: str = field(repr=False)
    duong_otpauth: str = field(repr=False)
    het_luc: int = 0


@dataclass(frozen=True)
class TinhTrangHaiLop:
    """Hai lớp của một người: đang bật không, còn bao nhiêu mã dự phòng chưa dùng (0 khi chưa bật)."""

    bat: bool
    ma_du_phong_con: int


@dataclass(frozen=True)
class ThietBi:
    """Một thiết bị (phiên web) đang đăng nhập. `ma` là mã của dòng phiên, không phải bánh phiên."""

    ma: str
    nguoi: str
    ten: str
    thiet_bi: str
    giu: bool
    luc_tao: int
    luc_cuoi: int
    phien_nay: bool


@dataclass(frozen=True)
class DongLichSu:
    """Một dòng lịch sử đăng nhập. `nguoi` trống khi lần đó không rõ là ai."""

    luc: int
    nguoi: str | None
    ten: str
    loai: str
    ly_do: str | None


def dai_mang(dia_chi) -> str | None:
    """Dải mạng của một địa chỉ: 24 bit đầu với IPv4, 64 bit đầu với IPv6. Không phải địa chỉ thì trống."""
    try:
        d = ipaddress.ip_address(dia_chi.strip())
    except (ValueError, AttributeError):
        return None
    return str(ipaddress.ip_network(f"{d}/{24 if d.version == 4 else 64}", strict=False))


def kiem_ma_hai_lop(loi, nguoi, ma, luc) -> bool:
    """Hàm kiểm mã mặc định của tầng (cắm sẵn vào chỗ nối `dat_kiem_hai_lop`). Thứ người gõ là 6 chữ số thì là mã
    theo giờ: khớp bí mật của người đó trong khoảng lệch một bước, và bước đó phải mới hơn mọi bước đã dùng (một mã
    không dùng lại được). Không phải 6 chữ số thì thử như một mã dự phòng (dùng một lần)."""
    so_ma = hl_.chi_so(ma)
    if so_ma is None:
        du_phong = hl_.chuan_ma_du_phong(ma)
        return du_phong is not None and loi.dung_ma_du_phong(nguoi, du_phong, luc) is True
    khop = []

    def so(bi_mat) -> bool:
        khop.append(hl_.buoc_khop(bi_mat, so_ma, luc))
        return khop[-1] is not None

    return loi.so_hai_lop(nguoi, so) is True and loi.dung_buoc_hai_lop(nguoi, khop[-1], luc) is True


_HONG = KetQuaDangNhap("hong", CAU_HONG)
_CAN_HAI_LOP = KetQuaDangNhap("can_hai_lop", CAU_CAN_HAI_LOP)


class TangDangNhap:
    """Một tầng đăng nhập cho một gốc dữ liệu. `goc` là đường thật của gốc (chuỗi `noi.goc_that()`), để kiểm dấu niêm
    của ngữ cảnh người. `tham_so_bam` là chỗ cấu hình độ nặng của scrypt: bản thật để mặc định."""

    def __init__(self, goc: str, *, tham_so_bam: mk_.ThamSoBam = mk_.THAM_SO_THAT):
        if type(goc) is not str or not goc or type(tham_so_bam) is not mk_.ThamSoBam:
            raise TuChoi("tầng đăng nhập: cần đường thật của gốc dữ liệu và tham số băm")
        self._goc, self._tham_so, self._kiem_hai_lop = goc, tham_so_bam, kiem_ma_hai_lop
        self._cho_bat = {}  # mã người ra (bí mật chưa xác nhận, giờ hết hạn): lần bật hai lớp đang dở
        # chuỗi băm bịa để nhánh "không có người này" cũng tốn một lần băm như nhánh có người
        self._bam_gia = mk_.bam(secrets.token_urlsafe(16), tham_so_bam)

    # ---------- nối với lối khởi động và với hai lớp ----------

    def nhan_loi(self, loi_dang_nhap) -> None:
        """Hàm đưa cho `trao_dang_nhap` của lối khởi động. Nhận đúng một lần, đúng đối tượng `LoiDangNhap`."""
        if type(loi_dang_nhap) is not LoiDangNhap:
            raise TuChoi("tầng đăng nhập: chỉ nhận lối đăng nhập do lối khởi động trao")
        if self in _LOI_CUA_TANG:
            raise TuChoi("tầng đăng nhập: đã được trao lối đăng nhập, không nhận lần hai")
        _LOI_CUA_TANG[self] = loi_dang_nhap

    def da_co_loi(self) -> bool:
        """Đã được trao lối đăng nhập chưa (chưa có Chủ thì chưa)."""
        return self in _LOI_CUA_TANG

    def dat_kiem_hai_lop(self, ham) -> None:
        """Chỗ nối của hai lớp: `ham(loi_dang_nhap, ma_nguoi, ma, luc)` trả đúng `True` khi mã hai lớp (hay mã dự
        phòng) người gõ là đúng và chưa dùng. Chỉ được gọi SAU khi mật khẩu đã đúng và người đó đã bật hai lớp.
        Phiên 1.11b cắm sẵn `kiem_ma_hai_lop`; hàm này để thay bằng hàm khác (bài dùng). Hàm kiểm ném lỗi hay trả
        thứ khác `True` thì người đó không vào được (đóng, không bỏ qua)."""
        if not callable(ham):
            raise TuChoi("tầng đăng nhập: hàm kiểm mã hai lớp phải gọi được")
        self._kiem_hai_lop = ham

    def _loi(self) -> LoiDangNhap:
        loi = _LOI_CUA_TANG.get(self)
        if loi is None:
            raise TuChoi("tầng đăng nhập: chưa được trao lối đăng nhập (máy chủ chưa có Chủ)")
        return loi

    # ---------- khoá tạm ----------

    def _dang_khoa(self, loi, theo: str, gia_tri: str, luc: int) -> bool:
        so_lan, cuoi = loi.lan_sai(theo, gia_tri)
        return so_lan >= SAI_TOI_DA and cuoi is not None and luc - cuoi < KHOA_BAO_LAU

    def _ghi_sai(self, loi, theo: str, gia_tri: str, luc: int) -> None:
        so_lan, cuoi = loi.lan_sai(theo, gia_tri)
        if so_lan and cuoi is not None and luc - cuoi >= CUA_SO_SAI:
            loi.bo_lan_sai(theo, gia_tri)  # lần sai trước đã quá 15 phút: đếm lại từ đầu
        loi.ghi_lan_sai(theo, gia_tri, luc)

    def _sai(self, loi, khoa: dict, luc: int, nguoi, ly_do: str) -> KetQuaDangNhap:
        for theo, gia_tri in khoa.items():
            self._ghi_sai(loi, theo, gia_tri, luc)
        loi.ghi_dang_nhap(nguoi, False, luc, ly_do)
        return _HONG

    # ---------- đăng nhập ----------

    def dang_nhap(self, ten, mat_khau, *, dia_chi, cong, co_chia_tai_may, luc, thiet_bi="trình duyệt", giu=False,
                  ma_hai_lop=None) -> KetQuaDangNhap:
        """Một lần đăng nhập bằng tên và mật khẩu. `dia_chi` là địa chỉ của bên gọi (để đếm lần sai), `cong` và
        `co_chia_tai_may` là dấu của khung cho yêu cầu này, `giu` là ô "giữ tôi đăng nhập". Mọi lần gọi để lại một
        dòng vết loại dang_nhap, trừ lần dừng ở `can_hai_lop` (chưa xong một lần đăng nhập)."""
        loi = self._loi()
        if (type(luc) is not int or type(giu) is not bool or type(co_chia_tai_may) is not bool
                or type(cong) is not str or type(dia_chi) is not str or not dia_chi.strip()
                or len(dia_chi) > DAI_NHAT_DIA_CHI or not (ma_hai_lop is None or type(ma_hai_lop) is str)):
            raise TuChoi("đăng nhập: địa chỉ, cổng, giờ, ô giữ đăng nhập hay mã hai lớp không đúng kiểu")
        ten_chuan = chuan_ten(ten)
        khoa = {"dia_chi": dia_chi.strip()}
        if ten_chuan is not None:
            khoa["nguoi"] = ten_chuan
        if any(self._dang_khoa(loi, theo, gia_tri, luc) for theo, gia_tri in khoa.items()):
            loi.ghi_dang_nhap(None, False, luc, "khoa_tam")
            return _HONG
        nguoi = loi.tim_theo_ten(ten_chuan) if ten_chuan is not None else None
        da_so = []

        def so(chuoi_bam) -> bool:
            da_so.append(True)
            return mk_.khop(mat_khau, chuoi_bam)

        dung = nguoi is not None and loi.so_mat_khau(nguoi, so)
        if not da_so:
            mk_.khop(mat_khau, self._bam_gia)  # không có người, hay người chưa có mật khẩu: vẫn tốn một lần băm
        if not dung:
            return self._sai(loi, khoa, luc, nguoi, "sai_mat_khau" if nguoi is not None else "khong_ro_ai")
        if loi.so_hai_lop(nguoi, hl_.la_bi_mat) is True:  # người này đang bật hai lớp (câu 272: tuỳ chọn)
            if ma_hai_lop is None or not ma_hai_lop.strip():
                return _CAN_HAI_LOP
            try:
                qua = self._kiem_hai_lop is not None and self._kiem_hai_lop(loi, nguoi, ma_hai_lop.strip(), luc) is True
            except Exception:  # noqa: BLE001 - hàm kiểm hỏng giữa chừng là "không qua"; lời lỗi của nó không đi đâu cả
                qua = False
            if not qua:
                return self._sai(loi, khoa, luc, nguoi, "sai_hai_lop")
        ma_phien = secrets.token_urlsafe(32)
        ten_may = " ".join(thiet_bi.split())[:DAI_NHAT_THIET_BI] if type(thiet_bi) is str else ""
        try:
            dau = DauHieu(dinh_danh=ma_phien, cong=cong, co_chia_tai_may=co_chia_tai_may)
            loi.mo_phien(nguoi, dau, ("giu|" if giu else "ngan|") + (ten_may or "trình duyệt"), luc)
        except TuChoi:  # kể cả `ChuaMoNgan`: Zero chưa mở cho người này. Cùng một câu như sai mật khẩu
            loi.ghi_dang_nhap(nguoi, False, luc, "chua_mo")
            return _HONG
        loi.bo_lan_sai("nguoi", ten_chuan)
        loi.ghi_dang_nhap(nguoi, True, luc)
        dai = dai_mang(dia_chi)
        if dai is not None:  # mạng lần đầu thấy của người này thì lối đăng nhập ghi một dòng cho đúng người đó (lát 1.13)
            try:
                loi.ghi_mang(nguoi, dai, luc)
            except TuChoi:  # việc ghi dải mạng hỏng không được chặn một lần đăng nhập đã đạt
                pass
        return KetQuaDangNhap("duoc", None, ma_phien, nguoi, giu, NGHI_GIU // 1000 if giu else None)

    # ---------- phiên ----------

    def xet_phien(self, phien, luc) -> bool:
        """Phiên web này còn hạn theo câu 259 không; còn thì chạm (hạn nghỉ tính lại từ `luc`), hết thì thu hồi ngay.
        `phien` là mã phiên trong ô `phien` của ngữ cảnh mà `nhan_dien` vừa trả. Cửa vào gọi mỗi lượt của cửa web."""
        loi = self._loi()
        if type(phien) is not str or type(luc) is not int:
            raise TuChoi("xét phiên: mã phiên phải là chuỗi, giờ là số")
        hang = loi.doc_phien(phien)
        if hang is None:
            return False
        nguoi, luc_mo, luc_cuoi, thiet_bi = hang
        nghi, tran = (NGHI_GIU, TRAN_GIU) if thiet_bi.startswith("giu|") else (NGHI_NGAN, TRAN_NGAN)
        if luc - luc_cuoi > nghi or luc - luc_mo > tran:
            loi.thu_hoi_phien(nguoi, luc, phien)
            return False
        return loi.cham_phien(phien, luc)

    def dang_xuat(self, nguoi: NguCanhNguoi, luc) -> int:
        """Đăng xuất phiên web của chính lượt này. Trả số phiên vừa thu hồi (0 khi lượt không vào bằng cửa web)."""
        kiem_dau(nguoi, self._goc)
        return self._loi().thu_hoi_phien(nguoi.nguoi, luc, nguoi.phien)

    def dang_xuat_noi_khac(self, nguoi: NguCanhNguoi, luc) -> int:
        """Đăng xuất mọi phiên web KHÁC của chính người này; phiên của lượt này ở lại. Trả số phiên vừa thu hồi."""
        kiem_dau(nguoi, self._goc)
        return self._loi().thu_hoi_phien_khac(nguoi.nguoi, luc, nguoi.phien)

    def dang_xuat_moi_noi(self, nguoi: NguCanhNguoi, luc) -> int:
        """Đăng xuất mọi phiên web của chính người này, trên mọi thiết bị. Trả số phiên vừa thu hồi."""
        kiem_dau(nguoi, self._goc)
        return self._loi().thu_hoi_phien(nguoi.nguoi, luc)

    # ---------- mật khẩu ----------

    def _dat(self, loi, nguoi: str, mk: str, luc: int, giu_phien=None) -> None:
        """Đặt mật khẩu mới (đã qua luật): đường dẫn cấp lại cũ chết, và mọi phiên của người đó chết cùng lúc, trừ
        phiên `giu_phien` khi có (người tự đổi mật khẩu thì thiết bị đang dùng ở lại)."""
        loi.huy_cap_lai(nguoi, luc)
        loi.dat_mat_khau(nguoi, mk_.bam(mk, self._tham_so), luc)
        if type(giu_phien) is str:
            loi.thu_hoi_phien_khac(nguoi, luc, giu_phien)
        else:
            loi.thu_hoi_phien(nguoi, luc)

    def _mat_khau_dung(self, loi, nguoi: NguCanhNguoi, mat_khau, luc, bo_dem: bool = True) -> bool:
        """So mật khẩu của chính người đang đăng nhập trước một việc hệ trọng (đổi mật khẩu, tắt hai lớp, sinh lại mã
        dự phòng). Sai thì đếm vào khoá tạm riêng của các việc này: 5 lần thì 15 phút không làm được, kể cả gõ đúng."""
        if type(luc) is not int:
            raise TuChoi("tầng đăng nhập: giờ không đúng")
        dem = "doi:" + nguoi.nguoi
        if self._dang_khoa(loi, "nguoi", dem, luc):
            return False
        if not loi.so_mat_khau(nguoi.nguoi, lambda chuoi_bam: mk_.khop(mat_khau, chuoi_bam)):
            self._ghi_sai(loi, "nguoi", dem, luc)
            return False
        if bo_dem:  # việc còn một bước xét nữa (mã hai lớp) thì chưa đưa bộ đếm về 0 ở đây
            loi.bo_lan_sai("nguoi", dem)
        return True

    def tao_chu(self, loi_khoi_dong, ten, mat_khau, ten_bo_nao, dau_hieu: DauHieu, luc) -> tuple[str, str]:
        """Tạo tài khoản Chủ lần đầu: tên đăng nhập, mật khẩu, tên bộ não đầu. Gọi hàm dựng Chủ của lối khởi động
        (`loi.dung_chu`), thứ chỉ chạy khi chưa có Chủ và chỉ nhận dấu hiệu của cổng tại máy có chìa; tầng này không
        tự dựng Chủ. Mật khẩu yếu thì ném `MatKhauYeu` TRƯỚC khi dựng gì. Trả (mã Chủ, mã bộ não)."""
        mk = mk_.dat_luat(mat_khau)
        if chuan_ten(ten) is None:
            raise TuChoi("tạo tài khoản Chủ: tên đăng nhập trống hoặc quá dài")
        bam_san = mk_.bam(mk, self._tham_so)
        ma_chu, ma_bo_nao = loi_khoi_dong.dung_chu(" ".join(ten.split()), ten_bo_nao, dau_hieu, luc)
        self._loi().dat_mat_khau(ma_chu, bam_san, luc)  # lối đăng nhập vừa được trao trong lúc dựng Chủ
        return ma_chu, ma_bo_nao

    def doi_mat_khau(self, nguoi: NguCanhNguoi, mat_khau_cu, mat_khau_moi, luc) -> bool:
        """Người đang đăng nhập đổi mật khẩu của chính mình. Sai mật khẩu cũ: trả sai, và đếm vào khoá tạm của người
        đó (5 lần thì 15 phút không đổi được). Đổi được thì phiên của lượt này Ở LẠI, mọi phiên khác của người đó bị
        thu hồi (đăng xuất các nơi khác), và đường dẫn cấp lại chưa dùng chết. Mật khẩu mới yếu thì ném `MatKhauYeu`."""
        kiem_dau(nguoi, self._goc)
        loi, moi = self._loi(), mk_.dat_luat(mat_khau_moi)
        if not self._mat_khau_dung(loi, nguoi, mat_khau_cu, luc):
            return False
        self._dat(loi, nguoi.nguoi, moi, luc, nguoi.phien)
        return True

    def tao_cap_lai(self, nguoi_bam: NguCanhNguoi, nguoi, luc) -> str:
        """Chủ bấm cấp lại mật khẩu cho MỘT NGƯỜI KHÁC: trả mã cấp lại thô (để ghép thành đường dẫn), dùng một lần,
        sống 24 giờ; mã cũ chưa dùng của người đó chết. Chủ quên mật khẩu của chính mình thì dùng `cuu_mat_khau` tại
        máy. Mã không tồn tại trong sổ ở dạng đọc được."""
        kiem_dau(nguoi_bam, self._goc)
        if nguoi_bam.cap != "chu" or type(nguoi) is not str or nguoi == nguoi_bam.nguoi:
            raise TuChoi("cấp lại mật khẩu: chỉ Chủ bấm được, và cho một người khác")
        ma = secrets.token_urlsafe(32)
        self._loi().cat_cap_lai(nguoi, ma, luc)
        return ma

    def dat_bang_cap_lai(self, ma, mat_khau_moi, luc) -> bool:
        """Đặt mật khẩu mới bằng một mã cấp lại. Chỉ đặt mật khẩu: không mở phiên, sau đó đăng nhập như thường (hai
        lớp, nếu đã bật, vẫn bị hỏi). Mã sai, đã dùng, quá 24 giờ, đã chết vì mật khẩu đổi: trả sai. Mật khẩu mới
        yếu thì ném `MatKhauYeu` và mã CHƯA bị dùng."""
        loi, moi = self._loi(), mk_.dat_luat(mat_khau_moi)
        if type(ma) is not str or KHUON_MA_PHIEN.fullmatch(ma) is None or type(luc) is not int:
            return False
        nguoi = loi.dung_cap_lai(ma, luc)
        if nguoi is None:
            return False
        self._dat(loi, nguoi, moi, luc)
        return True

    def cuu_mat_khau(self, ten, mat_khau_moi, dau_hieu: DauHieu, luc) -> bool:
        """Lệnh cứu chạy tại máy (bước 4): đặt mật khẩu mới cho người mang tên đăng nhập này, bỏ khoá tạm của tên
        đó. Chỉ nhận dấu hiệu của cổng tại máy có chìa. Không tìm ra người: trả sai."""
        if type(dau_hieu) is not DauHieu or dau_hieu.cong != "tai_may" or dau_hieu.co_chia_tai_may is not True:
            raise TuChoi("cứu mật khẩu: chỉ làm được ở cổng tại máy, có chìa tại máy")
        loi, moi, ten_chuan = self._loi(), mk_.dat_luat(mat_khau_moi), chuan_ten(ten)
        nguoi = loi.tim_theo_ten(ten_chuan) if ten_chuan is not None else None
        if nguoi is None or type(luc) is not int:
            return False
        self._dat(loi, nguoi, moi, luc)
        loi.bo_lan_sai("nguoi", ten_chuan)
        return True

    # ---------- hai lớp tuỳ chọn (phiên 1.11b, câu 272) ----------

    def _dang_bat(self, loi, ma_nguoi: str) -> bool:
        return loi.so_hai_lop(ma_nguoi, hl_.la_bi_mat) is True

    def tinh_trang_hai_lop(self, nguoi: NguCanhNguoi) -> TinhTrangHaiLop:
        """Hai lớp của chính người đang đăng nhập: đang bật không, còn mấy mã dự phòng."""
        kiem_dau(nguoi, self._goc)
        loi = self._loi()
        bat = self._dang_bat(loi, nguoi.nguoi)
        return TinhTrangHaiLop(bat, loi.so_ma_du_phong(nguoi.nguoi) if bat else 0)

    def bat_dau_hai_lop(self, nguoi: NguCanhNguoi, luc, ten="") -> ChoBatHaiLop:
        """Bước một của bật hai lớp: sinh một bí mật mới và trả chuỗi `otpauth://` để trang vẽ mã QR. CHƯA bật gì
        và chưa cất gì vào sổ: bí mật nằm trong bộ nhớ 15 phút, chờ `xac_nhan_hai_lop`. Bấm lại thì bí mật trước bỏ.
        `ten` là tên hiện trong app Authenticator (tên đăng nhập của người đó). Đang bật rồi thì từ chối."""
        kiem_dau(nguoi, self._goc)
        loi = self._loi()
        if type(luc) is not int:
            raise TuChoi("bật hai lớp: giờ không đúng")
        if self._dang_bat(loi, nguoi.nguoi):
            raise TuChoi(CAU_DA_BAT_HAI_LOP)
        for ma_nguoi in [m for m, (_, het) in self._cho_bat.items() if luc >= het]:
            del self._cho_bat[ma_nguoi]  # lần bật dở của ai đã quá hạn thì bỏ khỏi bộ nhớ
        bi_mat, het = hl_.sinh_bi_mat(), luc + CHO_BAT_HAI_LOP
        self._cho_bat[nguoi.nguoi] = (bi_mat, het)
        return ChoBatHaiLop(bi_mat, hl_.duong_otpauth(bi_mat, ten), het)

    def xac_nhan_hai_lop(self, nguoi: NguCanhNguoi, ma, luc) -> tuple | None:
        """Bước hai của bật hai lớp: người gõ một mã 6 số ĐÚNG của bí mật vừa nhận thì hai lớp mới được bật (bí mật
        được cất, đã mã hoá). Trả bộ mã dự phòng, CHỈ lần này: sổ chỉ cất vân tay của chúng. Mã sai, chưa bấm bật,
        hay lần bật dở đã quá 15 phút: trả trống, không bật gì (mã sai thì gõ lại được trong hạn)."""
        kiem_dau(nguoi, self._goc)
        loi, cho = self._loi(), self._cho_bat.get(nguoi.nguoi)
        if type(luc) is not int:
            raise TuChoi("bật hai lớp: giờ không đúng")
        if cho is None:
            return None
        if luc >= cho[1]:
            del self._cho_bat[nguoi.nguoi]
            return None
        buoc = hl_.buoc_khop(cho[0], ma, luc)
        if buoc is None:
            return None
        del self._cho_bat[nguoi.nguoi]
        loi.dat_bi_mat_hai_lop(nguoi.nguoi, cho[0], luc)
        if not self._dang_bat(loi, nguoi.nguoi):
            return None  # sổ không nhận (người vừa bị khoá): không có gì được bật
        loi.dung_buoc_hai_lop(nguoi.nguoi, buoc, luc)  # mã vừa dùng để bật không dùng được để đăng nhập
        cac_ma = hl_.sinh_ma_du_phong()
        loi.dat_ma_du_phong(nguoi.nguoi, cac_ma, luc)
        return cac_ma

    def tat_hai_lop_bang_mat_khau(self, nguoi: NguCanhNguoi, mat_khau, ma, luc) -> bool:
        """Tắt hai lớp của chính mình: cần gõ lại mật khẩu VÀ một mã hai lớp hay mã dự phòng đúng (câu 272; như
        Javis, mã 30.10: đây là việc hạ bảo mật). Bí mật và mọi mã dự phòng hết dùng; lần đăng nhập sau không hỏi mã.
        Sai mật khẩu, thiếu hay sai mã: trả sai, không tắt gì, có đếm vào khoá tạm của việc này (5 lần thì 15 phút);
        mật khẩu sai thì mã đưa kèm không bị xét, không bị tiêu. Chưa bật mà mật khẩu đúng: trả đúng, không có gì để
        tắt (không cần mã)."""
        kiem_dau(nguoi, self._goc)
        loi = self._loi()
        if not self._mat_khau_dung(loi, nguoi, mat_khau, luc, bo_dem=False):
            return False
        if self._dang_bat(loi, nguoi.nguoi):
            try:
                qua = (type(ma) is str and bool(ma.strip()) and self._kiem_hai_lop is not None
                       and self._kiem_hai_lop(loi, nguoi.nguoi, ma.strip(), luc) is True)
            except Exception:  # noqa: BLE001 - hàm kiểm hỏng giữa chừng là "không qua"
                qua = False
            if not qua:
                self._ghi_sai(loi, "nguoi", "doi:" + nguoi.nguoi, luc)
                return False
        loi.bo_lan_sai("nguoi", "doi:" + nguoi.nguoi)
        self._cho_bat.pop(nguoi.nguoi, None)
        loi.tat_hai_lop(nguoi.nguoi, luc)
        return True

    def sinh_lai_ma_du_phong(self, nguoi: NguCanhNguoi, mat_khau, luc) -> tuple | None:
        """Sinh một bộ mã dự phòng mới cho chính mình: cần mật khẩu, bộ cũ hết hiệu lực ngay. Trả bộ mới, chỉ lần
        này. Sai mật khẩu, hay chưa bật hai lớp: trả trống, bộ cũ giữ nguyên."""
        kiem_dau(nguoi, self._goc)
        loi = self._loi()
        if not self._mat_khau_dung(loi, nguoi, mat_khau, luc) or not self._dang_bat(loi, nguoi.nguoi):
            return None
        cac_ma = hl_.sinh_ma_du_phong()
        loi.dat_ma_du_phong(nguoi.nguoi, cac_ma, luc)
        return cac_ma

    # ---------- trang tài khoản, thiết bị, lịch sử đăng nhập (lát 1.13) ----------
    # Luật xem: mỗi người thấy của mình, Chủ thấy của mọi người (phiếu 1.13, bước 5).

    def ten_cua(self, nguoi: NguCanhNguoi) -> str | None:
        """Tên theo sổ của chính người đang đăng nhập."""
        kiem_dau(nguoi, self._goc)
        return self._loi().ten_nguoi(nguoi.nguoi)

    def moi_nguoi(self, nguoi: NguCanhNguoi) -> tuple:
        """(mã người, tên, có phải Chủ) của mọi người đang dùng được. Chỉ Chủ gọi được."""
        kiem_dau(nguoi, self._goc)
        if nguoi.cap != "chu":
            raise TuChoi("danh sách mọi người: chỉ Chủ xem được")
        return self._loi().liet_ke_nguoi()

    def thiet_bi(self, nguoi: NguCanhNguoi, luc) -> tuple:
        """Các thiết bị (phiên web) đang đăng nhập và còn hạn: của chính mình, hoặc của mọi người khi người gọi là
        Chủ. Mỗi dòng là một `ThietBi`; `phien_nay` đúng ở thiết bị của chính lượt này."""
        kiem_dau(nguoi, self._goc)
        if type(luc) is not int:
            raise TuChoi("thiết bị: giờ không đúng")
        loi = self._loi()
        ten, ra = {}, []
        for ma, cua_ai, luc_mo, luc_cuoi, thiet_bi in loi.liet_ke_phien(None if nguoi.cap == "chu" else nguoi.nguoi):
            giu, _, ten_may = thiet_bi.partition("|")
            nghi, tran = (NGHI_GIU, TRAN_GIU) if giu == "giu" else (NGHI_NGAN, TRAN_NGAN)
            if luc - luc_cuoi > nghi or luc - luc_mo > tran:
                continue  # đã quá hạn theo câu 259: lượt kế của nó sẽ bị thu hồi, không coi là đang đăng nhập
            if cua_ai not in ten:
                ten[cua_ai] = loi.ten_nguoi(cua_ai) or ""
            ra.append(ThietBi(ma, cua_ai, ten[cua_ai], ten_may or thiet_bi, giu == "giu", luc_mo, luc_cuoi,
                              ma == nguoi.phien))
        return tuple(ra)

    def cho_ra(self, nguoi: NguCanhNguoi, phien, luc) -> bool:
        """Cho MỘT thiết bị khác ra: phiên đó bị thu hồi, yêu cầu kế tiếp của nó bị từ chối. Của chính mình thì ai
        cũng làm được; của người khác thì chỉ Chủ. Trả sai, không đổi gì, khi không có phiên đó, phiên đã ra, phiên
        của người khác mà người gọi không phải Chủ, hay chính là phiên của lượt này (thiết bị đang dùng thì đăng
        xuất): bên gọi không biết là vì lẽ nào."""
        kiem_dau(nguoi, self._goc)
        if type(luc) is not int:
            raise TuChoi("cho thiết bị ra: giờ không đúng")
        if type(phien) is not str or not phien or len(phien) > DAI_NHAT_THIET_BI or phien == nguoi.phien:
            return False
        loi = self._loi()
        hang = loi.doc_phien(phien)
        if hang is None or (hang[0] != nguoi.nguoi and nguoi.cap != "chu"):
            return False
        return loi.thu_hoi_phien(hang[0], luc, phien) == 1

    def lich_su(self, nguoi: NguCanhNguoi, nhieu_nhat: int = 50) -> tuple:
        """Lịch sử đăng nhập, mới trước: của chính mình, hoặc của mọi người khi người gọi là Chủ. Mỗi dòng là một
        `DongLichSu`: `loai` là `dat`, `hong` (kèm `ly_do` trong danh sách đóng của Sổ người), `mang_la` (đăng nhập từ
        một mạng lần đầu thấy) hay `khac` (dòng đã bị bỏ chữ). Không dòng nào mang mật khẩu, mã hay địa chỉ."""
        kiem_dau(nguoi, self._goc)
        loi = self._loi()
        ten, ra = {}, []
        for luc, cua_ai, chu in loi.lich_su_dang_nhap(None if nguoi.cap == "chu" else nguoi.nguoi, nhieu_nhat):
            if cua_ai is not None and cua_ai not in ten:
                ten[cua_ai] = loi.ten_nguoi(cua_ai) or ""
            loai, ly_do = "khac", None
            if chu.startswith("Đăng nhập web đạt"):
                loai = "dat"
            elif chu.startswith("Đăng nhập web không đạt ("):
                loai, ly_do = "hong", chu[len("Đăng nhập web không đạt ("):].partition(")")[0]
            elif chu.startswith("Đăng nhập web từ một mạng lần đầu thấy"):
                loai = "mang_la"
            ra.append(DongLichSu(luc, cua_ai, ten.get(cua_ai, ""), loai, ly_do))
        return tuple(ra)

    def cuu_hai_lop(self, ten, dau_hieu: DauHieu, luc) -> bool:
        """Lệnh cứu chạy tại máy, cho người mất điện thoại và hết mã dự phòng: tắt hai lớp của người mang tên đăng
        nhập này. Chỉ nhận dấu hiệu của cổng tại máy có chìa. Mật khẩu không đổi. Không tìm ra người: trả sai."""
        if type(dau_hieu) is not DauHieu or dau_hieu.cong != "tai_may" or dau_hieu.co_chia_tai_may is not True:
            raise TuChoi("cứu hai lớp: chỉ làm được ở cổng tại máy, có chìa tại máy")
        loi, ten_chuan = self._loi(), chuan_ten(ten)
        nguoi = loi.tim_theo_ten(ten_chuan) if ten_chuan is not None else None
        if nguoi is None or type(luc) is not int:
            return False
        self._cho_bat.pop(nguoi, None)
        loi.tat_hai_lop(nguoi, luc)
        return True


__all__ = ("CAU_CAN_HAI_LOP", "CAU_DA_BAT_HAI_LOP", "CAU_HONG", "KHUON_MA_PHIEN", "ChoBatHaiLop", "DongLichSu",
           "KetQuaDangNhap", "TangDangNhap", "ThietBi", "TinhTrangHaiLop", "chuan_ten", "dai_mang", "kiem_ma_hai_lop")
