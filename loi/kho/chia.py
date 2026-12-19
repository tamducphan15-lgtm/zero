"""Chìa của kho khoá: 32 byte ngẫu nhiên, cất ở tệp chìa dưới dạng đã gói.

Linux: tệp chỉ chủ đọc được (quyền 600), đọc lại thì xét đúng quyền đó.
Windows: CHƯA CÓ cách gói. Phiếu 1.6 mục 3 điểm 6 chỉ định cách giữ chìa theo tài khoản của Windows; phiên viết lát
1.6 bị móc an toàn của máy chặn khi viết phần đó, nên `goi` và `boc` trên Windows từ chối (xem bàn giao 1.6, chờ điều
phối). Hệ quả: trên Windows chưa tạo được chìa, kho khoá từ chối lưu. Không có đường cất chìa dạng đọc được.

Tệp chìa chỉ tạo mới, không bao giờ ghi đè.
"""

import base64
import binascii
import os
import secrets
import sys
from pathlib import Path

from loi.kho.loi import ThieuChia

DAI_CHIA = 32
DAU_600 = b"ZERO-CHIA-600-1\n"
CHUA_CO_TREN_WINDOWS = "chưa có cách giữ chìa trên Windows (phiếu 1.6 mục 3 điểm 6 chưa làm): không tạo, không bóc chìa"


def goi(tho: bytes) -> bytes:
    """Gói chìa thô thành nội dung tệp chìa."""
    if sys.platform == "win32":
        raise ThieuChia(CHUA_CO_TREN_WINDOWS)
    return DAU_600 + base64.b64encode(tho)


def boc(da_goi: bytes) -> bytes:
    """Bóc nội dung tệp chìa ra chìa thô."""
    if sys.platform == "win32":
        raise ThieuChia(CHUA_CO_TREN_WINDOWS)
    if not da_goi.startswith(DAU_600):
        raise ThieuChia("tệp chìa không đúng khuôn")
    try:
        return base64.b64decode(da_goi[len(DAU_600):], validate=True)
    except (binascii.Error, ValueError):
        raise ThieuChia("tệp chìa không đúng khuôn") from None


def tao_chia_tep(duong: Path) -> None:
    """Sinh chìa mới và ghi tệp chìa. Tệp đã có thì lỗi `FileExistsError`: không bao giờ ghi đè chìa."""
    noi_dung = goi(secrets.token_bytes(DAI_CHIA))
    the = os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        os.write(the, noi_dung)
        os.fsync(the)
    finally:
        os.close(the)


def doc_chia(duong: Path) -> bytes:
    """Chìa thô của kho khoá. Không có tệp, tệp mở rộng quyền, hay bóc không ra đều là `ThieuChia`."""
    try:
        da_goi = duong.read_bytes()
        if sys.platform != "win32" and (duong.stat().st_mode & 0o077 or duong.stat().st_uid != os.geteuid()):
            raise ThieuChia("tệp chìa phải là của tài khoản chạy lõi, quyền 600")
    except OSError as e:
        raise ThieuChia(f"không đọc được tệp chìa ({type(e).__name__})") from None
    tho = boc(da_goi)
    if type(tho) is not bytes or len(tho) != DAI_CHIA:
        raise ThieuChia("tệp chìa không đúng khuôn")
    return tho
