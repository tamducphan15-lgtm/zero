"""Chìa của kho khoá: 32 byte ngẫu nhiên, cất ở tệp chìa dưới dạng đã gói.

Linux: tệp chỉ chủ đọc được (quyền 600), đọc lại thì xét đúng quyền đó.
Windows: CHƯA CÓ cách gói. Phiếu 1.6 mục 3 điểm 6 chỉ định cách giữ chìa theo tài khoản của Windows; phiên viết lát
1.6 bị móc an toàn của máy chặn khi viết phần đó, nên `goi` và `boc` trên Windows từ chối (xem bàn giao 1.6, chờ điều
phối). Hệ quả: trên Windows chưa tạo được chìa, kho khoá từ chối lưu. Không có đường cất chìa dạng đọc được.

Tệp chìa chỉ tạo mới, không bao giờ ghi đè. Nó mang dấu thu hay that của gốc nó phục vụ và MÃ RIÊNG của tệp kho
khoá nó phục vụ (xem cuối tệp): chìa chỉ bóc ra cho đúng kho khoá đó.
"""

import base64
import binascii
import json
import os
import secrets
import sys
import threading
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
#
# Mã riêng của kho khoá (phiên nối 1.6g, điểm L2 của lượt kiểm an toàn thứ năm). Dấu that không gắn với gốc nào, nên
# một gốc thứ hai trỏ vào thư mục chìa thật từng bóc được chìa và giải được mọi khoá chép từ gốc thật. Nay dòng dấu
# mang thêm mã riêng của tệp kho khoá (32 chữ số mười sáu, `mo.py` đọc từ tệp kho, trigger cấm sửa) và chìa chỉ bóc
# khi mã trong tệp chìa bằng mã của kho đang mở. Mã đi theo tệp kho, nên kho thật dời thư mục vẫn mở (câu 248); kho
# khoá khác, dù cùng thư mục chìa, cùng mã Chủ, cùng mã bộ não, thì không. Khuôn dấu số 1 (không mã) không còn bóc.

KHUON_DAU = b"ZERO-CHIA-DAU-2\n"
CHE_DO = ("that", "thu")
DAI_MA_KHO = 32


# Chốt "một tệp chìa một gốc trong một tiến trình" (phiên ngắn 1.6h; lượt kiểm an toàn thứ sáu, V2). Bản chép cả tệp
# `khoa.sqlite` thật mang đúng mã riêng thật, nên ở một gốc giả trỏ vào thư mục chìa thật nó vẫn bóc được chìa. Nay
# tệp chìa đã bóc cho một gốc (đường thật của gốc cùng mã riêng của kho khoá) thì trong cùng tiến trình không bóc cho
# gốc khác hay mã khác. Chốt theo thứ tự: bên bóc TRƯỚC giữ tệp chìa; lối khởi động bóc trước mọi việc khác. Dời hay
# khôi phục kho thật sang thư mục khác (câu 248) là việc giữa hai lần khởi động. Tệp này không có hàm đặt lại chốt.
_DA_BOC = {}  # đường thật của tệp chìa ra (đường thật của gốc, mã riêng của kho khoá) nó đã bóc cho
_CHOT_BOC = threading.Lock()


def _ma_kho_dung(ma_kho) -> bool:
    return type(ma_kho) is str and len(ma_kho) == DAI_MA_KHO and not set(ma_kho) - set("0123456789abcdef")


def _ghep_dau(che_do, goc_that, ma_kho, tho: bytes) -> bytes:
    """Khối đưa cho `goi`: dòng khuôn, dòng dấu (chế độ; với dấu thu, đường thật của gốc; mã riêng của kho khoá),
    rồi chìa thô."""
    if che_do not in CHE_DO or type(che_do) is not str:
        raise ThieuChia("tệp chìa: dấu phải là that hay thu")
    if che_do == "thu" and (type(goc_that) is not str or not goc_that):
        raise ThieuChia("tệp chìa: dấu thu phải mang đường thật của gốc kho thử")
    if not _ma_kho_dung(ma_kho):
        raise ThieuChia("tệp chìa: phải mang mã riêng đúng khuôn của kho khoá nó phục vụ")
    dau = json.dumps([che_do, goc_that if che_do == "thu" else "", ma_kho], ensure_ascii=True, separators=(",", ":"))
    return KHUON_DAU + dau.encode("ascii") + b"\n" + tho


def _tach_dau(khoi, che_do, goc_that, ma_kho) -> bytes:
    """Chìa thô từ khối đã bóc, sau khi so dấu với gốc đang mở và so mã riêng với kho khoá đang mở. So đường và so
    mã bằng chuỗi, đúng từng chữ."""
    sai = ThieuChia("tệp chìa không đúng khuôn")
    if type(khoi) is not bytes or not khoi.startswith(KHUON_DAU):
        raise sai
    dong, co, tho = khoi[len(KHUON_DAU):].partition(b"\n")
    try:
        dau = json.loads(dong.decode("ascii"))
    except ValueError:
        raise sai from None
    if not co or type(dau) is not list or len(dau) != 3 or not all(type(o) is str for o in dau) or dau[0] not in CHE_DO:
        raise sai
    if type(che_do) is not str or dau[0] != che_do:
        raise ThieuChia("tệp chìa mang dấu khác với gốc dữ liệu đang mở (kho thật và kho thử không dùng chung chìa): "
                        "không bóc")
    if che_do == "thu" and (type(goc_that) is not str or not goc_that or dau[1] != goc_that):
        raise ThieuChia("tệp chìa của kho thử phục vụ một gốc ở đường khác: không bóc")
    if not _ma_kho_dung(ma_kho) or dau[2] != ma_kho:
        raise ThieuChia("tệp chìa phục vụ một kho khoá khác (mã riêng của kho khoá đang mở không khớp mã trong tệp "
                        "chìa): không bóc")
    if len(tho) != DAI_CHIA:
        raise sai
    return tho


def _tao_chia_tep(duong: Path, che_do, goc_that, ma_kho) -> None:
    """Sinh chìa mới và ghi tệp chìa, mang dấu của gốc và mã riêng của kho khoá nó phục vụ (`che_do`, đường thật của
    gốc, `ma_rieng`, đều lấy từ `Kho` mà `mo.py` đã mở). Tệp đã có thì lỗi `FileExistsError`: không bao giờ ghi đè."""
    noi_dung = goi(_ghep_dau(che_do, goc_that, ma_kho, secrets.token_bytes(DAI_CHIA)))
    the = os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        os.write(the, noi_dung)
        os.fsync(the)
    finally:
        os.close(the)


def _doc_chia(duong: Path, che_do, goc_that, ma_kho) -> bytes:
    """Chìa thô của kho khoá mang mã riêng `ma_kho`, ở gốc mang dấu `che_do`, đường thật `goc_that`. Không có tệp,
    tệp mở rộng quyền, bóc không ra, dấu của tệp chìa lệch với gốc đang mở, tệp chìa phục vụ một kho khoá khác, hay
    tệp chìa đã bóc cho một gốc khác trong tiến trình này đều là `ThieuChia`. Tên gạch dưới: CHỈ `kho_khoa.py` và
    `khoa_loi.py` gọi."""
    try:
        da_goi = duong.read_bytes()
        if sys.platform != "win32" and (duong.stat().st_mode & 0o077 or duong.stat().st_uid != os.geteuid()):
            raise ThieuChia("tệp chìa phải là của tài khoản chạy lõi, quyền 600")
    except OSError as e:
        raise ThieuChia(f"không đọc được tệp chìa ({type(e).__name__})") from None
    tho = _tach_dau(boc(da_goi), che_do, goc_that, ma_kho)
    cua = (goc_that, ma_kho)
    with _CHOT_BOC:
        if _DA_BOC.setdefault(str(duong.resolve()), cua) != cua or type(goc_that) is not str:
            raise ThieuChia("tệp chìa đã bóc cho một gốc dữ liệu khác trong tiến trình này: một tệp chìa chỉ phục vụ "
                            "một gốc, không bóc")
    return tho
