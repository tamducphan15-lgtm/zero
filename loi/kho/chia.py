"""Chìa của kho khoá: 32 byte ngẫu nhiên, cất ở tệp chìa dưới dạng đã gói.

Linux: tệp chỉ chủ đọc được (quyền 600), đọc lại thì xét đúng quyền đó.
Windows: CHƯA CÓ cách gói. Phiếu 1.6 mục 3 điểm 6 chỉ định cách giữ chìa theo tài khoản của Windows; phiên viết lát
1.6 bị móc an toàn của máy chặn khi viết phần đó, nên `goi` và `boc` trên Windows từ chối (xem bàn giao 1.6, chờ điều
phối). Hệ quả: trên Windows chưa tạo được chìa, kho khoá từ chối lưu. Không có đường cất chìa dạng đọc được.

Tệp chìa chỉ tạo mới, không bao giờ ghi đè. Nó mang dấu thu hay that của gốc nó phục vụ (xem cuối tệp).
"""

import base64
import binascii
import json
import os
import secrets
import sys
from pathlib import Path

from loi.kho.loi import ThieuChia

DAI_CHIA = 32
DAU_600 = b"ZERO-CHIA-600-1\n"
CHUA_CO_TREN_WINDOWS = "chưa có cách giữ chìa trên Windows (phiếu 1.6 mục 3 điểm 6 chưa làm): không tạo, không bóc chìa"


def goi(tho: bytes) -> bytes:
    """Gói một khối byte (dấu của tệp chìa và chìa thô, dài tuỳ ý) thành nội dung tệp chìa."""
    if sys.platform == "win32":
        raise ThieuChia(CHUA_CO_TREN_WINDOWS)
    return DAU_600 + base64.b64encode(tho)


def boc(da_goi: bytes) -> bytes:
    """Bóc nội dung tệp chìa ra đúng khối byte đã đưa cho `goi`."""
    if sys.platform == "win32":
        raise ThieuChia(CHUA_CO_TREN_WINDOWS)
    if not da_goi.startswith(DAU_600):
        raise ThieuChia("tệp chìa không đúng khuôn")
    try:
        return base64.b64decode(da_goi[len(DAU_600):], validate=True)
    except (binascii.Error, ValueError):
        raise ThieuChia("tệp chìa không đúng khuôn") from None


# ---------- dấu của tệp chìa (bản sửa thiết kế số 6, phiên nối 1.6f) ----------
# Tệp chìa mang dấu thu hay that của gốc nó phục vụ, để kho thử không dùng chung thư mục chìa của kho thật. Dấu thu
# mang thêm đường thật của gốc: lệch dấu hay lệch đường thì không bóc (câu 237). Dấu that chỉ so dấu: gốc dời sang
# đường nào cũng bóc (câu 248). Dấu được đặt ở phần đọc và ghi tệp chìa dưới đây, không ở `goi` và `boc`: dấu và chìa
# thô được ghép thành một khối rồi mới đưa cho `goi`, nên dấu nằm trong phần đã gói. Vì vậy `goi` và `boc` phải nhận
# và trả đúng một khối byte dài tuỳ ý (không chỉ 32 byte), không đổi một byte nào.

KHUON_DAU = b"ZERO-CHIA-DAU-1\n"
CHE_DO = ("that", "thu")


def _ghep_dau(che_do, goc_that, tho: bytes) -> bytes:
    """Khối đưa cho `goi`: dòng khuôn, dòng dấu (chế độ và, với dấu thu, đường thật của gốc), rồi chìa thô."""
    if che_do not in CHE_DO or type(che_do) is not str:
        raise ThieuChia("tệp chìa: dấu phải là that hay thu")
    if che_do == "thu" and (type(goc_that) is not str or not goc_that):
        raise ThieuChia("tệp chìa: dấu thu phải mang đường thật của gốc kho thử")
    dau = json.dumps([che_do, goc_that if che_do == "thu" else ""], ensure_ascii=True, separators=(",", ":"))
    return KHUON_DAU + dau.encode("ascii") + b"\n" + tho


def _tach_dau(khoi, che_do, goc_that) -> bytes:
    """Chìa thô từ khối đã bóc, sau khi so dấu với gốc đang mở. So đường bằng chuỗi, đúng từng chữ."""
    sai = ThieuChia("tệp chìa không đúng khuôn")
    if type(khoi) is not bytes or not khoi.startswith(KHUON_DAU):
        raise sai
    dong, co, tho = khoi[len(KHUON_DAU):].partition(b"\n")
    try:
        dau = json.loads(dong.decode("ascii"))
    except ValueError:
        raise sai from None
    if not co or type(dau) is not list or len(dau) != 2 or not all(type(o) is str for o in dau) or dau[0] not in CHE_DO:
        raise sai
    if type(che_do) is not str or dau[0] != che_do:
        raise ThieuChia("tệp chìa mang dấu khác với gốc dữ liệu đang mở (kho thật và kho thử không dùng chung chìa): "
                        "không bóc")
    if che_do == "thu" and (type(goc_that) is not str or not goc_that or dau[1] != goc_that):
        raise ThieuChia("tệp chìa của kho thử phục vụ một gốc ở đường khác: không bóc")
    if len(tho) != DAI_CHIA:
        raise sai
    return tho


def tao_chia_tep(duong: Path, che_do, goc_that) -> None:
    """Sinh chìa mới và ghi tệp chìa, mang dấu của gốc nó phục vụ (`che_do` và đường thật của gốc, lấy từ `Kho` mà
    `mo.py` đã mở). Tệp đã có thì lỗi `FileExistsError`: không bao giờ ghi đè chìa."""
    noi_dung = goi(_ghep_dau(che_do, goc_that, secrets.token_bytes(DAI_CHIA)))
    the = os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        os.write(the, noi_dung)
        os.fsync(the)
    finally:
        os.close(the)


def doc_chia(duong: Path, che_do, goc_that) -> bytes:
    """Chìa thô của kho khoá, cho gốc mang dấu `che_do` ở đường thật `goc_that`. Không có tệp, tệp mở rộng quyền,
    bóc không ra, hay dấu của tệp chìa lệch với gốc đang mở đều là `ThieuChia`."""
    try:
        da_goi = duong.read_bytes()
        if sys.platform != "win32" and (duong.stat().st_mode & 0o077 or duong.stat().st_uid != os.geteuid()):
            raise ThieuChia("tệp chìa phải là của tài khoản chạy lõi, quyền 600")
    except OSError as e:
        raise ThieuChia(f"không đọc được tệp chìa ({type(e).__name__})") from None
    return _tach_dau(boc(da_goi), che_do, goc_that)
