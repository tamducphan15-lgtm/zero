"""Chìa của kho khoá: 32 byte ngẫu nhiên, cất ở tệp chìa dưới dạng đã gói.

Linux: tệp chỉ chủ đọc được (quyền 600), đọc lại thì xét đúng quyền đó.
Windows: CHÌA TẠM (phiên 1.6t, đường chạy nhanh, câu 262). Chìa là tệp ngẫu nhiên trong thư mục chìa, ngoài gốc dữ
liệu, mang dấu tạm `DAU_TAM` ở đầu tệp và chỉ được bảo vệ bằng QUYỀN TỆP hẹp: chủ và mọi dòng quyền của tệp phải là
tài khoản chạy lõi, SYSTEM hay nhóm quản trị (phép xét của `quyen_tep.py`), xét lúc tạo và xét lại ở mỗi lần bóc.
Tệp này không đặt quyền cho thứ gì: tệp chìa thừa hưởng quyền của thư mục chìa, nên thư mục chìa đang cho người khác
thì không tạo tệp chìa; bước cài đặt (lát 1.10) phải đưa một thư mục chìa đã hẹp quyền. Yếu hơn thiết kế: ai chạy
được dưới tài khoản Windows của lõi thì đọc được tệp chìa. Cách giữ chìa bằng cơ chế của Windows (phiếu 1.6 mục 3
điểm 6, phiên 1.6e) gác lại: `boc` có sẵn chỗ rẽ nhánh theo dấu ở đầu tệp, `_doi_cach_giu_chia` khai sẵn chữ ký.
Không có đường cất khoá API, token hay khoá của lõi ở dạng đọc được: chúng chỉ nằm trong kho khoá, mã hoá bằng chìa.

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

from loi.kho import quyen_tep
from loi.kho.loi import ThieuChia

DAI_CHIA = 32
DAU_600 = b"ZERO-CHIA-600-1\n"
DAU_TAM = b"ZERO-CHIA-TAM-1\n"  # Windows, chìa tạm: chỉ quyền tệp bảo vệ. Phiên 1.6e nhận ra tệp cần chuyển nhờ dấu này
KHONG_DUNG_KHUON = "tệp chìa không đúng khuôn"


def _boc_co_so_64(da_goi: bytes, dau: bytes) -> bytes:
    try:
        return base64.b64decode(da_goi[len(dau):], validate=True)
    except (binascii.Error, ValueError):
        raise ThieuChia(KHONG_DUNG_KHUON) from None


def goi(tho: bytes) -> bytes:
    """Gói một khối byte (dấu của tệp chìa và chìa thô, dài tuỳ ý) thành nội dung tệp chìa."""
    if sys.platform == "win32":
        return DAU_TAM + base64.b64encode(tho)  # phiên 1.6e: tệp chìa mới sẽ gói bằng cơ chế của Windows ở đây
    return DAU_600 + base64.b64encode(tho)


def boc(da_goi: bytes) -> bytes:
    """Bóc nội dung tệp chìa ra đúng khối byte đã đưa cho `goi`. Rẽ nhánh theo dấu ở đầu tệp."""
    if type(da_goi) is not bytes:
        raise ThieuChia(KHONG_DUNG_KHUON)
    if sys.platform == "win32":
        if da_goi.startswith(DAU_TAM):
            return _boc_co_so_64(da_goi, DAU_TAM)
        # CHỖ RẼ NHÁNH CỦA PHIÊN 1.6e: tệp mang dấu của cách giữ bằng cơ chế của Windows thì bóc bằng cơ chế đó, ở
        # đây. Hôm nay chưa có khuôn nào khác; tệp quyền 600 của Linux cũng không bóc trên Windows.
        raise ThieuChia("tệp chìa không mang dấu chìa tạm; trên Windows hiện chỉ có cách giữ chìa tạm: không bóc")
    if not da_goi.startswith(DAU_600):
        raise ThieuChia(KHONG_DUNG_KHUON)
    return _boc_co_so_64(da_goi, DAU_600)


def _can_quyen_hep(duong: Path) -> None:
    """Windows: chủ và mọi dòng quyền của `duong` (tệp chìa, hay thư mục chìa lúc sắp tạo tệp) phải là tài khoản chạy
    lõi, SYSTEM hay nhóm quản trị. Chỉ đọc quyền, không đổi quyền. Không đọc được quyền cũng là từ chối."""
    try:
        chu, cac_quyen = quyen_tep.doc_chu_va_quyen(duong)
        toi = quyen_tep.tai_khoan_chay_loi()
    except OSError as e:
        raise ThieuChia(f"không đọc được quyền của tệp chìa hay thư mục chìa ({type(e).__name__})") from None
    if quyen_tep.chu_la(chu, toi) or quyen_tep.nguoi_la(cac_quyen, toi):
        raise ThieuChia("tệp chìa và thư mục chìa phải có quyền tệp chỉ cho tài khoản chạy lõi, SYSTEM, nhóm quản "
                        "trị, và do một trong ba làm chủ: không tạo, không bóc chìa")


def dang_dung_chia_tam(noi) -> bool:
    """Cho lối khởi động (lát 1.10) và trang Cài đặt sau này: kho khoá của nơi dữ liệu này có đang dùng CHÌA TẠM
    không. Chỉ trả đúng hay sai, không trả gì khác, không ném lỗi: chỉ nhìn dấu ở đầu tệp chìa, không bóc chìa.
    Không có tệp chìa, không đọc được, hay tệp không mang dấu tạm thì sai."""
    try:
        tep = noi.chia
        with open(tep, "rb") as f:
            return f.read(len(DAU_TAM)) == DAU_TAM
    except (AttributeError, TypeError, ValueError, OSError):
        return False


def _doi_cach_giu_chia(duong: Path, che_do, goc_that, ma_kho) -> None:
    """CHƯA LÀM, chỉ khai chữ ký cho phiên 1.6e: chuyển tệp chìa tạm ở `duong` sang cách giữ bằng cơ chế của Windows
    mà không mất khoá nào. Việc phải làm ở đó: bóc khối của tệp tạm (qua `_doc_chia`, đủ phép xét dấu, mã riêng,
    quyền tệp), gói lại đúng khối đó (cùng dấu, cùng chìa thô) bằng cách giữ mới, ghi sang tệp bên cạnh rồi thay tệp
    cũ bằng một lần đổi tên, giữ bản tạm tới khi bóc lại bản mới ra đúng khối cũ; chìa thô không đổi nên mọi dòng
    của kho khoá vẫn giải được. Chỉ lối khởi động hay bước cài đặt tại máy gọi. Hôm nay gọi thì từ chối."""
    raise ThieuChia("đổi cách giữ chìa: chưa làm (phiên 1.6e); tệp chìa giữ nguyên")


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
    if sys.platform == "win32":
        _can_quyen_hep(duong.parent)  # tệp chìa tạm thừa hưởng quyền của thư mục chìa: thư mục rộng thì không tạo
    the = os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        os.write(the, noi_dung)
        os.fsync(the)
    finally:
        os.close(the)
    if sys.platform == "win32":
        try:
            _can_quyen_hep(duong)
        except ThieuChia:
            duong.unlink(missing_ok=True)  # chỉ tệp lần gọi này vừa tạo, chưa dòng nào mã hoá bằng nó
            raise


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
    if sys.platform == "win32":
        _can_quyen_hep(duong)  # chìa tạm chỉ có quyền tệp bảo vệ: xét lại ở mỗi lần bóc
    tho = _tach_dau(boc(da_goi), che_do, goc_that, ma_kho)
    cua = (goc_that, ma_kho)
    with _CHOT_BOC:
        if _DA_BOC.setdefault(str(duong.resolve()), cua) != cua or type(goc_that) is not str:
            raise ThieuChia("tệp chìa đã bóc cho một gốc dữ liệu khác trong tiến trình này: một tệp chìa chỉ phục vụ "
                            "một gốc, không bóc")
    return tho
