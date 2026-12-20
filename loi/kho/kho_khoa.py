"""Kho khoá `khoa.sqlite`: khoá API, token của kênh và ứng dụng, chỉ ở dạng đã mã hoá (30.20, C8.3).

Thiếu thư viện mã hoá hay thiếu chìa thì TỪ CHỐI LƯU. Javis cũ cất dạng chữ thường khi thiếu chìa; ở đây không có
đường đó. Mã hoá bằng AES-GCM của `cryptography`, chìa 32 byte lấy từ tệp chìa (`chia.py`).
Tệp chìa nằm ở thư mục chìa của nơi dữ liệu, ngoài gốc dữ liệu: chép cả gốc dữ liệu không mang theo chìa.
Bản mã hoá gắn với đúng dòng của nó (mã, kết nối, bộ não, chủ tài khoản): dời dòng sang bộ não khác thì không giải
được.
Khoá của bộ não nào chỉ lượt của bộ não đó mở được; khoá chung của cả hệ thống (không có bộ não) chỉ anh cất.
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
from loi.kho.mo import Kho, can_nguoi, mo_kho
from loi.kho.noi import NoiDuLieu
from loi.kho.quyen_tep import can_sach

DAI_SO_NGAU_NHIEN = 12
_COT = "ma, luc_tao, ban, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa"


def _may_ma(chia_tho: bytes):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        raise KhongMaHoaDuoc("thiếu thư viện mã hoá cryptography: không lưu, không giải khoá nào") from None
    return AESGCM(chia_tho)


def _gan_voi(ma, ket_noi, bo_nao, chu_tai_khoan) -> bytes:
    return json.dumps([ma, ket_noi, bo_nao, chu_tai_khoan], ensure_ascii=False, separators=(",", ":")).encode("utf-8")


class KhoKhoa:
    """Kho khoá đang mở, của đúng một người đang dùng."""

    def __init__(self, kho: Kho, noi):
        if type(kho) is not Kho or kho.loai != "khoa":
            raise TuChoi("kho khoá: chỉ dựng trên kho khoá do `mo.py` mở")
        can_nguoi(kho.nguoi)  # kho để trống ô người (lối riêng của Sổ người) thì từ chối
        self._kho, self._noi = kho, noi

    def _chia(self) -> bytes:
        tep = self._noi.chia
        if tep is None:
            raise ThieuChia("nơi dữ liệu không có thư mục chìa: không lưu, không giải khoá nào")
        return chia.doc_chia(tep)

    @property
    def nd(self):
        return self._kho.nd

    @property
    def duong(self):
        return self._kho.duong

    def dong(self) -> None:
        self._kho.dong()

    def cat(self, *, ma, luc, ket_noi, gia_tri, bo_nao=None, chu_tai_khoan=None) -> Khoa:
        """Mã hoá rồi lưu một khoá. Cất lại đúng mã đó là nhập lại giá trị mới cho cùng kết nối."""
        nguoi = self._kho.nguoi
        if type(gia_tri) is not str or not gia_tri.strip():
            raise TuChoi("khoá: giá trị phải là chữ không rỗng; không ghi rỗng đè lên khoá đang có")
        if bo_nao is None and nguoi.cap != "chu":
            raise TuChoi("khoá chung của cả hệ thống: chỉ người có cấp chu cất")
        if bo_nao is not None and bo_nao != nguoi.bo_nao:
            raise TuChoi("khoá của một bộ não: chỉ cất từ lượt của chính bộ não đó")
        may = _may_ma(self._chia())
        so = secrets.token_bytes(DAI_SO_NGAU_NHIEN)
        ban_ma = so + may.encrypt(so, gia_tri.encode("utf-8"), _gan_voi(ma, ket_noi, bo_nao, chu_tai_khoan))
        ban_ghi = kiem(Khoa(ma=ma, luc_tao=luc, ban=Khoa.BAN, ket_noi=ket_noi, bo_nao=bo_nao,
                            chu_tai_khoan=chu_tai_khoan, ban_ma_hoa=base64.b64encode(ban_ma).decode("ascii")))
        dong = (ban_ghi.ma, ban_ghi.luc_tao, ban_ghi.ban, ket_noi, bo_nao, chu_tai_khoan, ban_ghi.ban_ma_hoa)
        self.nd.execute("BEGIN IMMEDIATE")
        try:
            cu = self.nd.execute("SELECT ket_noi, bo_nao, chu_tai_khoan FROM khoa WHERE ma = ?", (ma,)).fetchone()
            if cu is not None and cu != (ket_noi, bo_nao, chu_tai_khoan):
                raise TuChoi("khoá: mã này đã thuộc kết nối, bộ não hay tài khoản khác")
            self.nd.execute(f"INSERT OR REPLACE INTO khoa ({_COT}) VALUES (?, ?, ?, ?, ?, ?, ?)", dong)
            self.nd.execute("COMMIT")
        except BaseException:
            self.nd.execute("ROLLBACK")
            raise
        return ban_ghi

    def _giai(self, may, dong) -> str:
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

    def mo(self, ma) -> str:
        """Giá trị thật của một khoá, cho đúng lượt của bộ não giữ khoá đó. Bên gọi dùng xong thì quên, không ghi
        ra vết, ra ngữ cảnh của model hay ra tệp."""
        nguoi = self._kho.nguoi
        dong = self.nd.execute(f"SELECT {_COT} FROM khoa WHERE ma = ?", (ma,)).fetchone()
        if dong is None or (dong[4] is not None and dong[4] != nguoi.bo_nao):
            raise TuChoi("khoá: không có khoá này cho bộ não đang dùng")
        return self._giai(_may_ma(self._chia()), dong)

    def soat(self) -> tuple[str, ...]:
        """Mã của mọi khoá đang không giải được, để lúc khởi động báo to là phải nhập lại. Không trả giá trị nào."""
        cac_dong = self.nd.execute(f"SELECT {_COT} FROM khoa ORDER BY ma").fetchall()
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


def mo_kho_khoa(noi, nguoi, *, tao: bool = False) -> KhoKhoa:
    """Mở kho khoá. Như mọi kho: bắt buộc người đang dùng, xét quyền tệp mỗi lần mở, chưa có thì không tự tạo.
    Nơi dữ liệu không có thư mục chìa, hay thư mục chìa nằm trong gốc dữ liệu, thì kho khoá không mở (`mo_kho` xét)."""
    return KhoKhoa(mo_kho(noi, nguoi, "khoa", "khoa", tao=tao), noi)


def tao_chia(noi, nguoi) -> None:
    """Tạo chìa lần đầu. Chỉ người có cấp chu; chìa đã có thì không ghi đè; kho đã có khoá mà mất chìa thì cũng
    không lặng lẽ làm chìa mới (các khoá cũ sẽ không bao giờ giải được nữa: việc đó phải do anh quyết)."""
    if can_nguoi(nguoi).cap != "chu":
        raise TuChoi("tạo chìa: chỉ người có cấp chu")
    if type(noi) is not NoiDuLieu:
        raise TuChoi("tạo chìa: nơi dữ liệu không đúng")
    noi.thu_muc_chia_that()
    if not noi.khoa.is_file():
        raise KhongCoKho("tạo chìa: chưa có kho khoá")
    can_sach(noi)
    if noi.chia.exists():
        raise TuChoi("tạo chìa: đã có tệp chìa, không ghi đè")
    kho = mo_kho(noi, nguoi, "khoa", "khoa")
    try:
        if kho.nd.execute("SELECT count(*) FROM khoa").fetchone()[0]:
            raise TuChoi("tạo chìa: kho đã có khoá mà không có chìa; không tự làm chìa mới")
    finally:
        kho.dong()
    chia.tao_chia_tep(noi.chia)
