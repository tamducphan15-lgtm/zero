"""Lối mở tại máy (phiếu 1.10, bước 3 và bước 8; trang Nền kỹ thuật, bảng cổng).

Được coi là tại máy khi có đủ hai: vào cổng tại máy, VÀ phiên mang dấu đổi từ mã dùng một lần.
- Chìa tại máy là tệp `khoa_tai_may` trong gốc dữ liệu, tạo lúc cài đặt, quyền tệp chỉ cho tài khoản chạy lõi, SYSTEM
  và nhóm quản trị. Quyền tệp cho thêm ai thì lõi không khởi động.
- Lệnh mở (`dung\\chay.py mo`) đọc chìa, gửi một lời chứng (HMAC của giờ, không gửi chìa) để xin mã dùng một lần sống
  60 giây, rồi mở trình duyệt. Mã nằm sau dấu thăng của địa chỉ nên trình duyệt không gửi nó trong dòng yêu cầu;
  trang đổi mã bằng thân của một yêu cầu ghi. Mã và dấu vì vậy không bao giờ nằm trong log truy cập.
- Máy chủ đổi mã lấy dấu, đặt vào phiên trình duyệt. Dấu chỉ có nghĩa ở cổng tại máy; sống tới khi máy chủ tắt.
- Bước 8, bản gọn: `xet_tien_trinh(cổng nguồn)` là chỗ cắm hàm tra tiến trình sở hữu kết nối. Có hàm thì chỉ câu trả
  lời `True` mới được; nói không, trả trống hay hỏng đều là từ ngoài. Chưa có hàm thì không xét (dòng hoãn)."""

import hashlib
import hmac
import json
import os
import secrets
import threading
import urllib.request
import webbrowser

from loi.kho import quyen_tep
from loi.may_chu.khoi_dong import DungKhoiDong, dung_noi, gio_may, xet_duong

CONG_TAI_MAY, CONG_NGOAI = 7801, 7802
DAI_CHIA = 32
SONG_MA = 60_000  # mili giây
LECH_GIO = 60_000
TRAN_MA, TRAN_DAU = 16, 64
TEN_DAU = "zero_tai_may"
DUONG_XIN_MA, DUONG_DOI_MA, DUONG_VAO = "/tai-may/xin-ma", "/tai-may/doi-ma", "/tai-may/vao"
LENH_MO = "uv run dung\\chay.py mo"


def _xet_quyen(tep) -> None:
    try:
        chu, cac_quyen = quyen_tep.doc_chu_va_quyen(tep)
        toi = quyen_tep.tai_khoan_chay_loi()
    except OSError as e:
        raise DungKhoiDong(f"CHÌA TẠI MÁY: không đọc được quyền của tệp {tep} ({type(e).__name__})") from None
    la = quyen_tep.nguoi_la(cac_quyen, toi)
    if quyen_tep.chu_la(chu, toi) or la:
        ai = ", ".join(q.ai for q in la) or f"chủ của tệp là {chu}"
        raise DungKhoiDong(f"CHÌA TẠI MÁY: tệp {tep} đang cho thêm người khác ngoài tài khoản chạy Zero, SYSTEM và "
                           f"nhóm quản trị ({ai}). Lõi không khởi động và không tự sửa quyền: anh xem lại quyền của "
                           "tệp rồi chạy lại")


def chia_tai_may(noi, bao=print) -> bytes:
    """Chìa tại máy của gốc này. Chưa có thì tạo (không bao giờ ghi đè); có rồi thì đọc. Quyền tệp cho thêm ai ngoài
    tài khoản chạy lõi, SYSTEM, nhóm quản trị thì dừng."""
    tep = noi.khoa_tai_may
    if not tep.exists():
        try:
            the = os.open(tep, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        except OSError as e:
            raise DungKhoiDong(f"CHÌA TẠI MÁY: không tạo được tệp {tep} ({type(e).__name__})") from None
        try:
            os.write(the, secrets.token_bytes(DAI_CHIA))
            os.fsync(the)
        finally:
            os.close(the)
        bao("Đã tạo chìa tại máy (khoa_tai_may).")
    _xet_quyen(tep)
    try:
        chia = tep.read_bytes()
    except OSError as e:
        raise DungKhoiDong(f"CHÌA TẠI MÁY: không đọc được tệp {tep} ({type(e).__name__})") from None
    if len(chia) != DAI_CHIA:
        raise DungKhoiDong(f"CHÌA TẠI MÁY: tệp {tep} không đúng khuôn; lõi không tự tạo lại chìa")
    return chia


def chung(chia: bytes, luc: int) -> str:
    """Lời chứng của bên cầm chìa cho một lần xin mã ở giờ `luc` (mili giây)."""
    return hmac.new(chia, f"xin-ma:{luc}".encode("ascii"), hashlib.sha256).hexdigest()


def _bam(chu: str) -> str:
    return hashlib.sha256(chu.encode("utf-8")).hexdigest()


class LoiMoTaiMay:
    """Sổ mã dùng một lần và dấu tại máy của một lần chạy máy chủ. Chỉ giữ bản băm của mã và của dấu, trong bộ nhớ."""

    def __init__(self, chia: bytes, gio=gio_may, xet_tien_trinh=None):
        self._chia, self._gio, self._xet = bytes(chia), gio, xet_tien_trinh
        self._ma, self._dau, self._chung = {}, {}, {}  # bản băm -> hạn (mã, lời chứng) hay giờ cấp (dấu)
        self._chot = threading.Lock()

    def _ket_noi_duoc(self, cong, cong_nguon) -> bool:
        if cong != "tai_may":
            return False
        if self._xet is None:
            return True
        try:
            return self._xet(cong_nguon) is True
        except Exception:
            return False  # không tra được tiến trình sở hữu kết nối thì coi là từ ngoài

    def _don(self, nay) -> None:
        for so, tran in ((self._ma, TRAN_MA), (self._chung, TRAN_MA * 4)):
            for k in [k for k, han in so.items() if han < nay]:
                del so[k]
            while len(so) >= tran:
                del so[next(iter(so))]
        while len(self._dau) >= TRAN_DAU:
            del self._dau[next(iter(self._dau))]

    def xin_ma(self, luc, chung_gui, cong, cong_nguon=None) -> str | None:
        """Mã dùng một lần cho bên chứng minh được mình cầm chìa, ở cổng tại máy. Không được thì trả trống."""
        if not self._ket_noi_duoc(cong, cong_nguon):
            return None
        if not isinstance(luc, int) or isinstance(luc, bool) or not isinstance(chung_gui, str):
            return None
        nay = self._gio()
        dung = chung(self._chia, luc).encode("ascii")
        if abs(nay - luc) > LECH_GIO or not hmac.compare_digest(dung, chung_gui.encode("utf-8")):
            return None
        with self._chot:
            self._don(nay)
            if chung_gui in self._chung:
                return None  # một lời chứng chỉ xin được một mã
            self._chung[chung_gui] = nay + 2 * LECH_GIO
            ma = secrets.token_urlsafe(32)
            self._ma[_bam(ma)] = nay + SONG_MA
        return ma

    def doi_ma(self, ma, cong, cong_nguon=None) -> str | None:
        """Đổi mã dùng một lần lấy dấu tại máy. Mã lạ, đã dùng, quá 60 giây, hay không ở cổng tại máy: trả trống."""
        if not self._ket_noi_duoc(cong, cong_nguon) or not isinstance(ma, str) or not ma:
            return None
        nay = self._gio()
        with self._chot:
            han = self._ma.pop(_bam(ma), None)
            if han is None or nay > han:
                return None
            self._don(nay)
            dau = secrets.token_urlsafe(32)
            self._dau[_bam(dau)] = nay
        return dau

    def co_dau(self, dau, cong, cong_nguon=None) -> bool:
        """Đúng khi kết nối ở cổng tại máy mang một dấu lối này đã cấp."""
        if not isinstance(dau, str) or not dau or not self._ket_noi_duoc(cong, cong_nguon):
            return False
        with self._chot:
            return _bam(dau) in self._dau


def mo(goc, thu_muc_chia, in_ra=print, *, cong=CONG_TAI_MAY, mo_trinh_duyet=None, gio=gio_may) -> int:
    """Cho `dung\\chay.py mo`: đọc chìa tại máy, xin mã dùng một lần ở cổng tại máy của Zero đang chạy, mở trình duyệt.
    Trả 0 khi mở được, 2 khi không."""
    try:
        noi = dung_noi(goc, thu_muc_chia)
        xet_duong(noi)
        chia = noi.khoa_tai_may.read_bytes()
    except DungKhoiDong as e:
        in_ra(f"KHÔNG MỞ ĐƯỢC ZERO: {e}")
        return 2
    except OSError:
        in_ra("KHÔNG MỞ ĐƯỢC ZERO: không đọc được chìa tại máy (khoa_tai_may) trong gốc dữ liệu. Chỉ tài khoản chạy "
              "Zero trên chính máy này đọc được nó.")
        return 2
    luc = gio()
    than = json.dumps({"luc": luc, "chung": chung(chia, luc)}).encode("ascii")
    hoi = urllib.request.Request(f"http://127.0.0.1:{cong}{DUONG_XIN_MA}", data=than, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(hoi, timeout=10) as tl:
            ma = json.loads(tl.read())["ma"]
        if not isinstance(ma, str) or not ma:
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError):
        in_ra(f"KHÔNG MỞ ĐƯỢC ZERO: không xin được mã ở cổng tại máy {cong}. Zero đã chạy chưa (uv run dung\\chay.py), "
              "và có chạy trên đúng gốc dữ liệu này không?")
        return 2
    (mo_trinh_duyet or webbrowser.open)(f"http://127.0.0.1:{cong}{DUONG_VAO}#ma={ma}")
    in_ra("Đã mở Zero trong trình duyệt, với dấu tại máy. Mã mở chỉ dùng được một lần trong 60 giây.")
    return 0
