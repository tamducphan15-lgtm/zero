"""Băm và so mật khẩu (phiếu 1.11, bước 1): `hashlib.scrypt`, muối riêng cho từng lần băm.

Chuỗi băm tự mang tham số và muối: `scrypt$<n>$<r>$<p>$<muối>$<khoá>` (hai ô cuối viết base64 không đệm). Chuỗi này
là thứ tầng đăng nhập đưa cho `dat_mat_khau` của lối đăng nhập; Sổ người mã hoá nó rồi mới cất. Đổi tham số về sau
không làm hỏng mật khẩu cũ, vì phép so đọc tham số ngay trong chuỗi.

Mật khẩu được cắt khoảng trắng hai đầu trước khi băm và trước khi so (bàn phím điện thoại hay thêm dấu cách). Tệp
này không ghi gì ra nhật ký và không lời lỗi nào mang mật khẩu hay chuỗi băm."""

import base64
import hashlib
import hmac
import secrets
from dataclasses import dataclass

NGAN_NHAT = 8  # ký tự, sau khi cắt khoảng trắng hai đầu (mã 30.1)
DAI_NHAT = 256  # ký tự: dài hơn thì từ chối, không băm chuỗi dài vô hạn
DAI_MUOI, DAI_KHOA = 16, 32  # byte
CAU_MAT_KHAU_NGAN = f"Mật khẩu phải có ít nhất {NGAN_NHAT} ký tự và không quá {DAI_NHAT} ký tự."


@dataclass(frozen=True)
class ThamSoBam:
    """Tham số của scrypt. Bản thật: n = 2^15, r = 8, p = 1 (khoảng 32 MiB bộ nhớ, dưới 0,2 giây một lần băm)."""

    n: int = 2 ** 15
    r: int = 8
    p: int = 1


THAM_SO_THAT = ThamSoBam()
_N_LON_NHAT, _R_LON_NHAT, _P_LON_NHAT = 2 ** 20, 32, 16  # chuỗi băm mang tham số lớn hơn thì coi như hỏng


class MatKhauYeu(Exception):
    """Mật khẩu mới không đạt luật. Lời của lỗi là câu hiện cho người dùng, không mang mật khẩu."""


def chuan_mat_khau(mat_khau) -> str | None:
    """Mật khẩu đã cắt khoảng trắng hai đầu, hoặc trống khi không phải chuỗi hay dài quá mức."""
    if type(mat_khau) is not str or len(mat_khau) > DAI_NHAT + 64:
        return None
    mk = mat_khau.strip()
    return mk if 0 < len(mk) <= DAI_NHAT else None


def dat_luat(mat_khau) -> str:
    """Mật khẩu MỚI đã chuẩn hoá, hoặc ném `MatKhauYeu`."""
    mk = chuan_mat_khau(mat_khau)
    if mk is None or len(mk) < NGAN_NHAT:
        raise MatKhauYeu(CAU_MAT_KHAU_NGAN)
    return mk


def _b64(du_lieu: bytes) -> str:
    return base64.urlsafe_b64encode(du_lieu).decode("ascii").rstrip("=")


def _tu_b64(chu: str) -> bytes:
    return base64.urlsafe_b64decode(chu + "=" * (-len(chu) % 4))


def _scrypt(mk: str, muoi: bytes, n: int, r: int, p: int) -> bytes:
    return hashlib.scrypt(mk.encode("utf-8"), salt=muoi, n=n, r=r, p=p, dklen=DAI_KHOA,
                          maxmem=128 * n * r * 2 + (1 << 20))


def bam(mat_khau: str, tham_so: ThamSoBam = THAM_SO_THAT) -> str:
    """Chuỗi băm của một mật khẩu đã chuẩn hoá, với muối mới sinh."""
    if type(mat_khau) is not str or not mat_khau or type(tham_so) is not ThamSoBam:
        raise TypeError("băm mật khẩu: cần mật khẩu là chuỗi không trống và tham số băm")
    muoi = secrets.token_bytes(DAI_MUOI)
    khoa = _scrypt(mat_khau, muoi, tham_so.n, tham_so.r, tham_so.p)
    return f"scrypt${tham_so.n}${tham_so.r}${tham_so.p}${_b64(muoi)}${_b64(khoa)}"


def khop(mat_khau, chuoi_bam) -> bool:
    """Mật khẩu người gõ có khớp chuỗi băm đã cất không. Chuỗi băm hỏng, lạ, hay mang tham số vô lý: sai, không ném."""
    mk = chuan_mat_khau(mat_khau)
    if mk is None or type(chuoi_bam) is not str:
        return False
    try:
        ten, n, r, p, muoi, khoa = chuoi_bam.split("$")
        n, r, p, muoi, khoa = int(n), int(r), int(p), _tu_b64(muoi), _tu_b64(khoa)
        if (ten != "scrypt" or not (2 <= n <= _N_LON_NHAT and 1 <= r <= _R_LON_NHAT and 1 <= p <= _P_LON_NHAT)
                or n & (n - 1) or len(muoi) != DAI_MUOI or len(khoa) != DAI_KHOA):
            return False
        return hmac.compare_digest(_scrypt(mk, muoi, n, r, p), khoa)
    except Exception:  # noqa: BLE001 - chuỗi băm méo kiểu gì cũng là "không khớp", lời lỗi không được mang chuỗi
        return False
