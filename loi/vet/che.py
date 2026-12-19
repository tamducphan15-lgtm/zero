"""Hàm che dùng chung (lát 1.8, C8.3, C8.5, C10.4): che khoá, mật khẩu và số nhạy cảm trước khi chữ được ghi, được
trả ra, hay được gửi tới model. Vết, nhật ký, thẻ, tin báo và chữ sắp gửi model đều gọi đúng hàm `che` này.

- `che(chu)`: chữ ra chữ. Khoá API, token bot, JWT, thanh Bearer, mật khẩu trong chuỗi kết nối và trong địa chỉ, ô
  viết kiểu `ten=gia_tri` mang tên khoá, mật khẩu người dùng dán kèm chữ "mật khẩu", "password", "pass", "mk"; và số
  nhạy cảm: số thẻ, số căn cước, số điện thoại. `so_nhay_cam=False` chỉ bỏ phần số, khoá thì lúc nào cũng che.
- `che_cay(gt)`: dữ liệu lồng nhau (kết quả của ứng dụng, lỗi lồng trong lỗi). Trả bản mới, không sửa dữ liệu gốc;
  ô mang tên khoá (`access_token`, `app_secret`, `mat_khau`...) thì che cả giá trị.
- `che_loi(loi)`: một lỗi và chuỗi lỗi gốc của nó, thành chữ đã che.
- `LocNhatKy`: bộ lọc cho `logging`, che lời, tham số và vết lỗi của từng dòng nhật ký.

Hàm che lỗi thì che hết cả đoạn (`CHE_HET`): không bao giờ trả chữ chưa che. Che hai lần ra như che một lần. Mã bản
ghi (`viec_` kèm 26 chữ), vân tay 64 chữ số và giờ mili giây không bị đụng. Mật khẩu dán trơ trọi, không có chữ nào
báo trước, thì không mẫu nào nhận ra được: đó là giới hạn của cách che theo mẫu, lọc là lớp hỗ trợ (C8.5).
"""

import logging
import re

DA_CHE = "[đã che]"
CHE_HET = "[đã che cả đoạn]"
TRAN_TANG = 12  # cây sâu hơn số tầng này, hay tự trỏ vào mình, thì che hết nhánh đó

_KHOA = re.compile(
    r"(?<![A-Za-z0-9_-])(?:"
    r"sk-[A-Za-z0-9_-]{10,}|xai-[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{10,}|gh[pousr]_[A-Za-z0-9]{10,}"
    r"|github_pat_[A-Za-z0-9_]{10,}|AIza[A-Za-z0-9_-]{30,}|hf_[A-Za-z0-9]{10,}|tvly-[A-Za-z0-9]{10,}"
    r"|xox[abposr]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|EAA[A-Za-z0-9]{20,}"
    r")(?![A-Za-z0-9_-])")
_JWT = re.compile(r"eyJ[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_=-]{4,}){0,2}")
_BOT = re.compile(r"(?<![0-9A-Za-z_])(?:bot)?\d{8,10}:[A-Za-z0-9_-]{30,}")
_DA = r"(?!\s*\[đã che)"  # chỗ đã che rồi thì không che chồng lên
_THANH = re.compile(r"(?i)\b(authorization[\"']?\s*[:=]\s*[\"']?)" + _DA + r"(?:[A-Za-z][\w.+-]*[ \t]+)?[^\s\"',;]+")
_BEARER = re.compile(r"(?i)\b(bearer[ \t]+)" + _DA + r"[A-Za-z0-9._~+/=-]{8,}")
_NOI = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://[^:/\s@]+:)" + _DA + r"[^@\s/]+(@)")
_TEN_O = (r"[A-Za-z0-9_-]*(?:token|secret|passwor[dt]|passwd|pwd|api[_-]?key|apikey|cookie|mat_?khau|khoa_api"
          r"|khoa_bi_mat|private[_-]?key|session[_-]?id)")
_GIA_TRI = _DA + r"(?:\"[^\"]*\"|'[^']*'|[^\s,;&}\"']+)"
_O = re.compile(r"(?i)(?<![A-Za-z0-9])(" + _TEN_O + r"[\"']?\s*[:=]\s*)" + _GIA_TRI)
_MAT_KHAU = re.compile(
    r"(?i)(?<![A-Za-z0-9_])((?:mật khẩu|mat khau|password|passcode|pass|pwd|mk)"
    r"(?:[ \t]+(?!là\b|la\b|is\b)[^\s:=]{1,20}){0,3}"  # vài chữ chen giữa: "của em", "wifi"
    r"(?:[ \t]*[:=][ \t]*|[ \t]+(?:là|la|is)[ \t]*:?[ \t]*))" + _DA + r"[^\n]+")  # che tới hết dòng
_COOKIE = re.compile(r"(?i)\b((?:set-)?cookie[\"']?[ \t]*[:=][ \t]*)" + _DA + r"[^\n]+")  # cả dòng cookie
_SO_THE = re.compile(r"(?<![0-9A-Za-z_])\d(?:[ -]?\d){14,18}(?![0-9A-Za-z_])")
_CAN_CUOC = re.compile(r"(?<![0-9A-Za-z_])\d{12}(?![0-9A-Za-z_])")
_DIEN_THOAI = re.compile(r"(?<![0-9A-Za-z_+])(?:\+?84|0)(\d{2})\d{5}(\d{2})(?![0-9A-Za-z_])")
_O_LA_KHOA = re.compile(r"(?i)^(?:" + _TEN_O + r"|authorization|mat[ _]?khau|mật khẩu|password|pass|mk)$")


def _dung_luhn(so: str) -> bool:
    tong = 0
    for i, c in enumerate(reversed(so)):
        n = int(c) * (2 if i % 2 else 1)
        tong += n - 9 if n > 9 else n
    return tong % 10 == 0


def _the(m: re.Match) -> str:
    return "[đã che: số thẻ]" if _dung_luhn(re.sub(r"\D", "", m.group(0))) else m.group(0)


def _che_chu(chu: str, so_nhay_cam: bool) -> str:
    chu = _NOI.sub(lambda m: m.group(1) + DA_CHE + m.group(2), chu)
    chu = _THANH.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _BEARER.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _JWT.sub(DA_CHE, chu)
    chu = _KHOA.sub(DA_CHE, chu)
    chu = _BOT.sub(DA_CHE, chu)
    chu = _COOKIE.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _O.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _MAT_KHAU.sub(lambda m: m.group(1) + DA_CHE, chu)
    if so_nhay_cam:
        chu = _SO_THE.sub(_the, chu)
        chu = _CAN_CUOC.sub("[đã che: số định danh]", chu)
        chu = _DIEN_THOAI.sub(lambda m: "0" + m.group(1) + "*****" + m.group(2), chu)
    return chu


def che(chu, *, so_nhay_cam: bool = True) -> str:
    """Chữ đã che. Đầu vào không phải chữ, hay bộ che hỏng giữa chừng, thì trả `CHE_HET`."""
    try:
        if type(chu) is not str or type(so_nhay_cam) is not bool:
            return CHE_HET
        return _che_chu(chu, so_nhay_cam)
    except Exception:  # bộ che hỏng vì bất cứ lý do gì: che trắng, không để lọt chữ chưa che
        return CHE_HET


def _cay(gt, so_nhay_cam: bool, tang: int, dang_di: tuple):
    if gt is None or type(gt) in (bool, int, float):
        return gt
    if isinstance(gt, str):
        return che(gt, so_nhay_cam=so_nhay_cam)
    if tang >= TRAN_TANG or id(gt) in dang_di:
        return CHE_HET
    di = dang_di + (id(gt),)
    if isinstance(gt, dict):
        return {k if type(k) in (bool, int, float) else che(str(k), so_nhay_cam=so_nhay_cam):
                DA_CHE if isinstance(k, str) and _O_LA_KHOA.match(k.strip()) and v is not None
                else _cay(v, so_nhay_cam, tang + 1, di) for k, v in gt.items()}
    if isinstance(gt, (list, tuple)):
        return type(gt)(_cay(x, so_nhay_cam, tang + 1, di) for x in gt) if type(gt) in (list, tuple) else [
            _cay(x, so_nhay_cam, tang + 1, di) for x in gt]
    if isinstance(gt, BaseException):
        return che_loi(gt, so_nhay_cam=so_nhay_cam)
    return che(str(gt), so_nhay_cam=so_nhay_cam)


def che_cay(gt, *, so_nhay_cam: bool = True):
    """Bản đã che của một cây dữ liệu (từ điển, danh sách, chữ, số, lỗi). Không sửa dữ liệu gốc."""
    try:
        return _cay(gt, so_nhay_cam, 0, ())
    except Exception:
        return CHE_HET


def che_loi(loi: BaseException, *, so_nhay_cam: bool = True) -> str:
    """Một lỗi thành chữ đã che, kèm các lỗi gốc lồng bên trong (`raise ... from ...`), nhiều nhất 8 tầng."""
    try:
        doan, dang_xet, da_qua = [], loi, set()
        while isinstance(dang_xet, BaseException) and id(dang_xet) not in da_qua and len(doan) < 8:
            da_qua.add(id(dang_xet))
            doan.append(f"{type(dang_xet).__name__}: {dang_xet}")
            dang_xet = dang_xet.__cause__ or dang_xet.__context__
        return che(" <- ".join(doan), so_nhay_cam=so_nhay_cam)
    except Exception:
        return CHE_HET


class LocNhatKy(logging.Filter):
    """Gắn vào bộ ghi nhật ký (`handler.addFilter(LocNhatKy())`): dòng nào cũng qua `che` trước khi rời tiến trình.
    Lời và tham số được ghép rồi che thành một chữ; vết lỗi và vết ngăn xếp cũng che."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            loi = record.getMessage()
        except Exception:
            loi = None  # lời và tham số không ghép được: `che` trả che hết
        record.msg, record.args = che(loi), None
        if record.exc_info:
            record.exc_text = che(logging.Formatter().formatException(record.exc_info))
        elif record.exc_text:
            record.exc_text = che(record.exc_text)
        if record.stack_info:
            record.stack_info = che(record.stack_info)
        return True
