"""Mã hai lớp theo giờ và mã dự phòng (phiếu 1.11, phiên 1.11b; câu 272: hai lớp là tuỳ chọn).

Chỉ có phép tính thuần: tệp này không chạm sổ, không đọc đồng hồ (giờ do bên gọi đưa, tính bằng mili giây), không ghi
nhật ký. Mã theo giờ đúng chuẩn TOTP (RFC 6238): HMAC-SHA1, 6 chữ số, mỗi bước 30 giây, là thứ mọi app Authenticator
hiểu mà không cần khai gì thêm. Bí mật là chuỗi base32 của 20 byte ngẫu nhiên. Mã dự phòng dạng `ABCD-EFGH`, bảng chữ
bỏ 0, O, 1, I, L để người chép tay không nhầm."""

import base64
import hashlib
import hmac
import re
import secrets
import struct
import unicodedata
from urllib.parse import quote

CHU_KY = 30_000  # mili giây: một bước thời gian
SO_CHU_SO = 6
LECH = 1  # nhận mã của bước liền trước và liền sau (đồng hồ điện thoại lệch tới 30 giây)
SO_MA_DU_PHONG = 10
TEN_NOI_PHAT = "Zero"  # tên hiện trong app Authenticator
_CHU_DU_PHONG = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
_MAU_BI_MAT = re.compile(r"[A-Z2-7]{16,128}")
_MAU_SO = re.compile(r"[0-9]{%d}" % SO_CHU_SO)


def sinh_bi_mat() -> str:
    """Bí mật mới cho app Authenticator: 20 byte ngẫu nhiên (160 bit, như RFC 4226 khuyên), viết base32, 32 chữ."""
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii").rstrip("=")


def la_bi_mat(chu) -> bool:
    """Chuỗi này có phải một bí mật hai lớp không. Gói mà Sổ người đặt vào khi tắt hai lớp không phải bí mật, nên
    hàm này cũng là phép hỏi "người này đang bật hai lớp không" khi đưa cho `so_hai_lop`."""
    return type(chu) is str and _MAU_BI_MAT.fullmatch(chu) is not None


def ma_cua_buoc(bi_mat: str, buoc: int) -> str:
    """Mã 6 chữ số của một bước thời gian (toàn bộ RFC 6238)."""
    khoa = base64.b32decode(bi_mat + "=" * (-len(bi_mat) % 8))
    dam = hmac.new(khoa, struct.pack(">Q", max(0, int(buoc))), hashlib.sha1).digest()
    cho = dam[-1] & 0x0F
    so = struct.unpack(">I", dam[cho:cho + 4])[0] & 0x7FFFFFFF
    return str(so % 10 ** SO_CHU_SO).zfill(SO_CHU_SO)


def chi_so(ma) -> str | None:
    """Mã 6 chữ số người gõ, đã bỏ khoảng trắng; trống khi thứ người gõ không phải đúng 6 chữ số."""
    if type(ma) is not str:
        return None
    gon = "".join(ma.split())
    return gon if _MAU_SO.fullmatch(gon) is not None else None


def buoc_khop(bi_mat, ma, luc: int) -> int | None:
    """Bước thời gian mà mã này khớp, trong khoảng lệch một bước quanh giờ `luc`; trống khi không khớp bước nào.
    Bên gọi cất bước đã khớp để mã đó, và mọi mã cũ hơn, không dùng lại được."""
    ma = chi_so(ma)
    if ma is None or not la_bi_mat(bi_mat) or type(luc) is not int:
        return None
    try:
        nay = luc // CHU_KY
        for buoc in range(max(0, nay - LECH), nay + LECH + 1):
            if hmac.compare_digest(ma_cua_buoc(bi_mat, buoc), ma):
                return buoc
    except ValueError:  # bí mật đúng khuôn chữ nhưng không giải được base32
        return None
    return None


def _sach(chu) -> str:
    """Dọn một tên để đặt vào nhãn: giữ dấu tiếng Việt, bỏ ký tự điều khiển và dấu hai chấm (dấu ngăn của nhãn)."""
    chu = unicodedata.normalize("NFC", chu if type(chu) is str else "")
    return " ".join("".join(c for c in chu if c.isprintable() and c != ":").split())[:24].strip()


def duong_otpauth(bi_mat: str, ten: str = "") -> str:
    """Chuỗi `otpauth://` để trang vẽ thành mã QR, hay để người dùng nhập tay bí mật vào app. `ten` là tên hiện
    trong app (tên đăng nhập của người đó). Không kèm thuật toán, số chữ số, chu kỳ: ba giá trị đang dùng là mặc
    định của mọi app, và chuỗi ngắn thì mã QR thưa, dễ quét."""
    nhan = quote(f"{TEN_NOI_PHAT}:{_sach(ten) or 'tài khoản'}", safe="")
    return f"otpauth://totp/{nhan}?secret={bi_mat}&issuer={quote(TEN_NOI_PHAT, safe='')}"


def sinh_ma_du_phong(so_ma: int = SO_MA_DU_PHONG) -> tuple:
    """Một bộ mã dự phòng mới, khác nhau từng mã, dạng `ABCD-EFGH`."""
    ra = set()
    while len(ra) < so_ma:
        chu = "".join(secrets.choice(_CHU_DU_PHONG) for _ in range(8))
        ra.add(f"{chu[:4]}-{chu[4:]}")
    return tuple(sorted(ra))


def chuan_ma_du_phong(ma) -> str | None:
    """Mã dự phòng người gõ, đưa về dạng đã cấp (`abcd efgh`, `ABCDEFGH` thành `ABCD-EFGH`); trống khi không phải
    một mã dự phòng."""
    if type(ma) is not str or len(ma) > 64:
        return None
    gon = "".join(c for c in ma.upper() if c not in " -\t")
    if len(gon) != 8 or any(c not in _CHU_DU_PHONG for c in gon):
        return None
    return f"{gon[:4]}-{gon[4:]}"


__all__ = ("CHU_KY", "SO_MA_DU_PHONG", "buoc_khop", "chi_so", "chuan_ma_du_phong", "duong_otpauth", "la_bi_mat",
           "ma_cua_buoc", "sinh_bi_mat", "sinh_ma_du_phong")
