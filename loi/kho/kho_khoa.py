"""Kho khoá `khoa.sqlite`: khoá API, token của kênh và ứng dụng, chỉ ở dạng đã mã hoá (30.20, C8.3).

Thiếu thư viện mã hoá hay thiếu chìa thì TỪ CHỐI LƯU. Javis cũ cất dạng chữ thường khi thiếu chìa; ở đây không có
đường đó. Mã hoá bằng AES-GCM của `cryptography`, chìa 32 byte lấy từ tệp chìa (`chia.py`).
Tệp chìa nằm ở thư mục chìa của nơi dữ liệu, ngoài gốc dữ liệu: chép cả gốc dữ liệu không mang theo chìa.
Tệp chìa gắn với mã riêng của đúng tệp kho khoá này (`Kho.ma_rieng`): kho khoá khác không bóc được chìa.
Bản mã hoá gắn với đúng dòng của nó (mã, kết nối, bộ não, chủ tài khoản): dời dòng sang bộ não khác thì không giải
được.
Ai mở, ai cất (bản sửa 5; điểm L4 của báo cáo kiểm an toàn; mục 2 trang Nền kỹ thuật, "Ai mở được kho nào"):
- Cấp khach không mở kho khoá, không mở và không cất khoá nào.
- Khoá của một bộ não: chỉ ngữ cảnh đang ở đúng bộ não đó mở và cất, cấp chu đang ở bộ não khác cũng không. Cất thì
  đòi Quản lý của bộ não đó, cấp chu đang ở bộ não đó, hoặc chính chủ tài khoản của dòng.
- Dòng có `chu_tai_khoan` (đăng nhập riêng của một người, như email, lịch cá nhân; câu 94): chỉ ngữ cảnh của đúng
  người đó mở được, và chỉ chính người đó cất, kể cả cất lần đầu. Cất không bao giờ ghi đè dòng có sẵn của người khác.
- Khoá chung của cả hệ thống (không có bộ não): chỉ cấp chu cất, chỉ cấp chu mở.
- Dòng `ket_noi` là loi (khoá của lõi): hàm mở và hàm cất ở đây từ chối với mọi người; chỉ `khoa_loi.py` đọc và ghi.
Lời từ chối của `mo` giống nhau cho "không có khoá này" và "không được mở", để không lộ khoá nào đang có.
Không giải được thì ném `KhongGiaiDuoc` hay `ThieuChia`, không bao giờ trả rỗng; `soat` kê những khoá phải nhập lại.
Giờ và mã của dòng do bên gọi đưa (`luc` từ đồng hồ của Sổ việc); tệp này không đọc giờ máy, không sinh mã.
"""

import base64
import binascii
import json
import secrets

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m6_cong_cu import Khoa
from loi.kho import chia
from loi.kho.loi import KhongCoKho, KhongGiaiDuoc, KhongMaHoaDuoc, LoiKho, ThieuChia
from loi.kho.mo import Kho, _mo_khoa, _nguoi_mo_kho, can_nguoi, la_kho_da_mo
from loi.kho.noi import NoiDuLieu
from loi.kho.quyen_tep import can_sach

DAI_SO_NGAU_NHIEN = 12
KET_NOI_LOI = "loi"  # dòng khoá của lõi: không ngữ cảnh người nào mở hay cất được bằng hàm công khai
CAP_CAT_KHOA_BO_NAO = ("chu", "quan_ly")
_COT = "ma, luc_tao, ban, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa"


def _may_ma(chia_tho: bytes):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        raise KhongMaHoaDuoc("thiếu thư viện mã hoá cryptography: không lưu, không giải khoá nào") from None
    return AESGCM(chia_tho)


def _gan_voi(ma, ket_noi, bo_nao, chu_tai_khoan) -> bytes:
    return json.dumps([ma, ket_noi, bo_nao, chu_tai_khoan], ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _giai_dong(may, dong) -> str:
    """Giải một dòng của bảng `khoa` bằng máy mã đã có chìa. Không giải được thì `KhongGiaiDuoc`, không trả rỗng."""
    ma, _luc, _ban, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa = dong
    try:
        ban_ma = base64.b64decode(ban_ma_hoa, validate=True)
        tho = may.decrypt(ban_ma[:DAI_SO_NGAU_NHIEN], ban_ma[DAI_SO_NGAU_NHIEN:],
                          _gan_voi(ma, ket_noi, bo_nao, chu_tai_khoan))
        return tho.decode("utf-8")
    except (binascii.Error, ValueError, TypeError):
        raise KhongGiaiDuoc(f"khoá {ma} của kết nối {ket_noi}: không giải được, phải nhập lại") from None
    except Exception as e:  # thẻ xác thực của AES-GCM không khớp: lệch chìa hoặc dòng đã bị sửa
        if type(e).__name__ != "InvalidTag":
            raise
        raise KhongGiaiDuoc(f"khoá {ma} của kết nối {ket_noi}: không giải được, phải nhập lại") from None


def _nguoi_cua_kho(kho):
    """Người đang dùng của một kho khoá, sau ba phép xét theo thứ tự: đúng loại kho; `kho` phải là đúng đối tượng mà
    một lối mở của `mo.py` đã trả (ô của một bản chép hay bản `dataclasses.replace` không được tin); rồi dấu niêm
    của ngữ cảnh người mở, lấy từ sổ kín của `mo.py` (điểm V3 của lượt kiểm ba), đóng ở đúng gốc ghi trên kho."""
    if type(kho) is not Kho or kho.loai != "khoa":
        raise TuChoi("kho khoá: chỉ dựng trên kho khoá do `mo.py` mở")
    if not la_kho_da_mo(kho):
        raise TuChoi("kho khoá: chỉ dựng trên kho khoá do `mo.py` mở, đúng đối tượng lối mở đã trả; dấu niêm của "
                     "người mở kho không đi theo bản chép hay bản dựng tay")
    return can_nguoi(_nguoi_mo_kho(kho), kho.goc)  # kho của lối riêng của Sổ người (không người) cũng bị từ chối


class KhoKhoa:
    """Kho khoá đang mở, của đúng một người đang dùng."""

    def __init__(self, kho: Kho, noi):
        if _nguoi_cua_kho(kho).cap == "khach":
            raise TuChoi("kho khoá: cấp khach không mở kho khoá, không mở và không cất khoá nào")
        self._kho, self._noi = kho, noi

    def _nguoi(self):
        """Người đang dùng, xét lại ở mỗi lần gọi: không phải khách, dấu niêm đóng ở đúng gốc chứa kho này."""
        nguoi = _nguoi_cua_kho(self._kho)
        if nguoi.cap == "khach":
            raise TuChoi("kho khoá: cấp khach không mở và không cất khoá nào")
        return nguoi

    def _duoc_mo(self, nguoi, ket_noi, bo_nao, chu_tai_khoan) -> bool:
        """Người này có được mở dòng mang ba ô này không."""
        if ket_noi == KET_NOI_LOI:
            return False
        if bo_nao is None:
            if nguoi.cap != "chu":
                return False
        elif bo_nao != nguoi.bo_nao:
            return False
        return chu_tai_khoan is None or chu_tai_khoan == nguoi.nguoi

    def _chia(self) -> bytes:
        tep = self._noi.chia
        if tep is None:
            raise ThieuChia("nơi dữ liệu không có thư mục chìa: không lưu, không giải khoá nào")
        kho = self._kho  # dấu của tệp chìa so với gốc đang mở, mã riêng so với chính tệp kho khoá đang mở
        return chia._doc_chia(tep, kho.che_do, kho.goc, kho.ma_rieng)

    @property
    def _nd(self):
        """Kết nối của kho, chỉ cho chính lớp này: ngoài lớp không ai cầm kết nối của kho khoá qua đây."""
        return self._kho.nd

    @property
    def duong(self):
        return self._kho.duong

    def dong(self) -> None:
        self._kho.dong()

    def cat(self, *, ma, luc, ket_noi, gia_tri, bo_nao=None, chu_tai_khoan=None) -> Khoa:
        """Mã hoá rồi lưu một khoá. Cất lại đúng mã đó là nhập lại giá trị mới cho cùng kết nối, cùng bộ não, cùng
        chủ tài khoản; không bao giờ ghi đè dòng có sẵn của người khác."""
        nguoi = self._nguoi()
        if type(gia_tri) is not str or not gia_tri.strip():
            raise TuChoi("khoá: giá trị phải là chữ không rỗng; không ghi rỗng đè lên khoá đang có")
        if ket_noi == KET_NOI_LOI:
            raise TuChoi("khoá của lõi: không cất bằng hàm này, với bất kỳ ai")
        if bo_nao is None and nguoi.cap != "chu":
            raise TuChoi("khoá chung của cả hệ thống: chỉ người có cấp chu cất")
        if bo_nao is not None and bo_nao != nguoi.bo_nao:
            raise TuChoi("khoá của một bộ não: chỉ cất từ lượt của chính bộ não đó")
        if chu_tai_khoan is not None and chu_tai_khoan != nguoi.nguoi:
            raise TuChoi("khoá của một tài khoản: chỉ chính chủ tài khoản đó cất")
        if bo_nao is not None and chu_tai_khoan is None and nguoi.cap not in CAP_CAT_KHOA_BO_NAO:
            raise TuChoi("khoá của một bộ não: chỉ Quản lý của bộ não đó, anh đang ở bộ não đó, hoặc chính chủ tài "
                         "khoản của dòng cất")
        may = _may_ma(self._chia())
        so = secrets.token_bytes(DAI_SO_NGAU_NHIEN)
        ban_ma = so + may.encrypt(so, gia_tri.encode("utf-8"), _gan_voi(ma, ket_noi, bo_nao, chu_tai_khoan))
        ban_ghi = kiem(Khoa(ma=ma, luc_tao=luc, ban=Khoa.BAN, ket_noi=ket_noi, bo_nao=bo_nao,
                            chu_tai_khoan=chu_tai_khoan, ban_ma_hoa=base64.b64encode(ban_ma).decode("ascii")))
        dong = (ban_ghi.ma, ban_ghi.luc_tao, ban_ghi.ban, ket_noi, bo_nao, chu_tai_khoan, ban_ghi.ban_ma_hoa)
        self._nd.execute("BEGIN IMMEDIATE")
        try:
            cu = self._nd.execute("SELECT ket_noi, bo_nao, chu_tai_khoan FROM khoa WHERE ma = ?", (ma,)).fetchone()
            if cu is not None and cu != (ket_noi, bo_nao, chu_tai_khoan):
                raise TuChoi("khoá: mã này đã thuộc kết nối, bộ não hay tài khoản khác")
            self._nd.execute(f"INSERT OR REPLACE INTO khoa ({_COT}) VALUES (?, ?, ?, ?, ?, ?, ?)", dong)
            self._nd.execute("COMMIT")
        except BaseException:
            self._nd.execute("ROLLBACK")
            raise
        return ban_ghi

    def _giai(self, may, dong) -> str:
        return _giai_dong(may, dong)

    def mo(self, ma) -> str:
        """Giá trị thật của một khoá, cho đúng lượt của bộ não giữ khoá đó. Bên gọi dùng xong thì quên, không ghi
        ra vết, ra ngữ cảnh của model hay ra tệp."""
        nguoi = self._nguoi()
        dong = self._nd.execute(f"SELECT {_COT} FROM khoa WHERE ma = ?", (ma,)).fetchone()
        if dong is None or not self._duoc_mo(nguoi, *dong[3:6]):
            raise TuChoi("khoá: không có khoá này cho người đang dùng")
        return self._giai(_may_ma(self._chia()), dong)

    def soat(self) -> tuple[str, ...]:
        """Mã của các khoá đang không giải được, trong những khoá người đang dùng được mở, để báo là phải nhập lại.
        Không trả giá trị nào. Việc soát cả kho lúc khởi động là của lối riêng của lõi, không đi qua đây."""
        nguoi = self._nguoi()
        cac_dong = [d for d in self._nd.execute(f"SELECT {_COT} FROM khoa ORDER BY ma").fetchall()
                    if self._duoc_mo(nguoi, *d[3:6])]
        try:
            may = _may_ma(self._chia())
        except LoiKho:
            return tuple(d[0] for d in cac_dong)
        hong = []
        for dong in cac_dong:
            try:
                self._giai(may, dong)
            except KhongGiaiDuoc:
                hong.append(dong[0])
        return tuple(hong)


def _goc_cua(noi) -> str | None:
    """Đường thật của gốc dữ liệu, để phép kiểm dấu niêm so (điểm M2 của lượt kiểm an toàn thứ hai). Thứ không phải
    `NoiDuLieu` thì trả trống: bên gọi từ chối nó ngay sau phép kiểm người, chưa đụng tệp nào."""
    return noi.goc_that() if type(noi) is NoiDuLieu else None


def mo_kho_khoa(noi, nguoi, *, tao: bool = False) -> KhoKhoa:
    """Mở kho khoá. Như mọi kho: bắt buộc người đang dùng, xét quyền tệp mỗi lần mở, chưa có thì không tự tạo.
    Cấp khach không mở kho khoá: từ chối trước khi đụng tới tệp nào.
    Nơi dữ liệu không có thư mục chìa, hay thư mục chìa nằm trong gốc dữ liệu, thì kho khoá không mở (`mo.py` xét)."""
    if can_nguoi(nguoi, _goc_cua(noi)).cap == "khach":
        raise TuChoi("kho khoá: cấp khach không mở kho khoá, không mở và không cất khoá nào")
    kho = _mo_khoa(noi, nguoi, tao=tao)
    try:
        return KhoKhoa(kho, noi)
    except BaseException:
        kho.dong()
        raise


def tao_chia(noi, nguoi) -> None:
    """Tạo chìa lần đầu. Chỉ người có cấp chu; chìa đã có thì không ghi đè; kho đã có khoá mà mất chìa thì cũng
    không lặng lẽ làm chìa mới (các khoá cũ sẽ không bao giờ giải được nữa: việc đó phải do anh quyết)."""
    if can_nguoi(nguoi, _goc_cua(noi)).cap != "chu":  # so gốc TRƯỚC khi nhìn tệp nào (điểm M2)
        raise TuChoi("tạo chìa: chỉ người có cấp chu")
    if type(noi) is not NoiDuLieu:
        raise TuChoi("tạo chìa: nơi dữ liệu không đúng")
    noi.thu_muc_chia_that()
    if not noi.khoa.is_file():
        raise KhongCoKho("tạo chìa: chưa có kho khoá")
    can_sach(noi)
    if noi.chia.exists():
        raise TuChoi("tạo chìa: đã có tệp chìa, không ghi đè")
    kho = _mo_khoa(noi, nguoi)
    try:
        if kho.nd.execute("SELECT count(*) FROM khoa").fetchone()[0]:
            raise TuChoi("tạo chìa: kho đã có khoá mà không có chìa; không tự làm chìa mới")
        che_do, goc, ma_kho = kho.che_do, kho.goc, kho.ma_rieng
    finally:
        kho.dong()
    chia._tao_chia_tep(noi.chia, che_do, goc, ma_kho)  # tệp chìa mang dấu của gốc và mã riêng của kho khoá nó phục vụ
