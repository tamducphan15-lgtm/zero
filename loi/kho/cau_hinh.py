"""Tệp cấu hình: ghi không mất khi đứt giữa chừng, giữ ba bản gần nhất, hỏng thì lùi về bản gần nhất còn đọc được
và báo, cả ba hỏng thì dừng. Không bao giờ trả cấu hình trống, không bao giờ trộn giá trị mặc định (T1.8, 32.36).

Ba bản: `<tệp>` (đang dùng), `<tệp>.truoc1`, `<tệp>.truoc2`. Ghi: tệp tạm cạnh nó, `fsync`, rồi `os.replace`.
Bản hỏng không bao giờ được xoay thành bản dự phòng; nó được giữ lại ở `<tệp>.hong-<8 chữ vân tay>` để cứu tay.
"""

import hashlib
import json
import os
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi
from loi.kho.loi import CauHinhHong, ChuaCoCauHinh

# Tệp bị khoá thoáng qua (phần mềm diệt virus, trình đồng bộ trên Windows) thì đọc lại, nhiều nhất chừng này lần.
SO_LAN_DOC = 6
SO_LAN_THAY = 5


@dataclass(frozen=True)
class KetQuaDoc:
    du_lieu: dict
    tu_ban: int  # 0: bản đang dùng; 1, 2: đã phải lùi về bản trước
    bao: tuple[str, ...]  # lời báo cho anh; rỗng khi đọc được ngay bản đang dùng


def cac_ban(duong: Path) -> tuple[Path, Path, Path]:
    return duong, duong.with_name(duong.name + ".truoc1"), duong.with_name(duong.name + ".truoc2")


def _doc_tep(tep: Path) -> bytes:
    return tep.read_bytes()


def _giai(noi_dung: bytes) -> dict:
    """Nội dung đọc được là một đối tượng JSON có ít nhất một khoá. Còn lại, kể cả `{}`, là hỏng."""
    du_lieu = json.loads(noi_dung.decode("utf-8"))
    if type(du_lieu) is not dict or not du_lieu:
        raise ValueError("không phải một đối tượng JSON có nội dung")
    return du_lieu


def _giu_hong(tep: Path, noi_dung: bytes) -> None:
    giu = tep.with_name(f"{tep.name}.hong-{hashlib.sha256(noi_dung).hexdigest()[:8]}")
    if not giu.exists():  # cùng một bản hỏng chỉ giữ một lần
        try:
            giu.write_bytes(noi_dung)
        except OSError:
            pass


def _thu(tep: Path, ngu) -> tuple[dict | None, str, bytes | None]:
    """Đọc một bản. Trả (dữ liệu, lời lỗi, nội dung hỏng). Chỉ lỗi mở tệp mới đọc lại; nội dung hỏng thì không."""
    loi = ""
    for lan in range(SO_LAN_DOC):
        try:
            noi_dung = _doc_tep(tep)
        except FileNotFoundError:
            return None, "không có tệp", None
        except OSError as e:
            loi = f"không mở được sau {SO_LAN_DOC} lần đọc ({type(e).__name__})"
            if lan < SO_LAN_DOC - 1:
                ngu(0.03 * (lan + 1))
            continue
        try:
            return _giai(noi_dung), "", None
        except ValueError as e:
            return None, f"đọc hỏng ({type(e).__name__})", noi_dung
    return None, loi, None


def doc_cau_hinh(duong: Path, *, bao: Callable[[str], None] | None = None, ngu=time.sleep) -> KetQuaDoc:
    """Đọc cấu hình. Bản đang dùng hỏng thì lùi về bản gần nhất còn đọc được và báo; cả ba hỏng là `CauHinhHong`;
    chưa từng có bản nào là `ChuaCoCauHinh`. `bao` được gọi với từng lời báo."""
    ban = cac_ban(duong)
    if not any(tep.exists() for tep in ban):
        raise ChuaCoCauHinh(f"chưa có tệp cấu hình {duong.name}")
    loi: list[str] = []

    def phat():
        for dong in loi:
            if bao is not None:
                bao(dong)

    for so, tep in enumerate(ban):
        du_lieu, vi_sao, hong = _thu(tep, ngu)
        if du_lieu is not None:
            if loi:
                loi.append(f"đang dùng bản dự phòng {tep.name}")
            phat()
            return KetQuaDoc(du_lieu, so, tuple(loi))
        if hong is not None:
            _giu_hong(tep, hong)
        loi.append(f"{tep.name}: {vi_sao}")
    phat()
    raise CauHinhHong(loi + ["cả ba bản cấu hình đều không dùng được: lõi dừng, không chạy bằng cấu hình trống"])


def _ghi_chac(tep: Path, noi_dung: bytes) -> None:
    with open(tep, "wb") as f:
        f.write(noi_dung)
        f.flush()
        os.fsync(f.fileno())


def _thay(nguon: Path, dich: Path) -> None:
    for lan in range(SO_LAN_THAY):
        try:
            os.replace(nguon, dich)
            return
        except PermissionError:  # đích đang bị tiến trình khác mở đọc trong tích tắc
            if lan == SO_LAN_THAY - 1:
                raise
            time.sleep(0.05 * (lan + 1))


def _doc_neu_tot(tep: Path) -> bytes | None:
    """Nội dung của một bản nếu nó đọc được; bản hỏng thì giữ lại để cứu tay và trả trống."""
    try:
        noi_dung = _doc_tep(tep)
    except FileNotFoundError:
        return None
    try:
        _giai(noi_dung)
    except ValueError:
        _giu_hong(tep, noi_dung)
        return None
    return noi_dung


def ghi_cau_hinh(duong: Path, du_lieu) -> None:
    """Ghi cấu hình mới và xoay ba bản. Cấu hình trống hay không phải đối tượng JSON bị từ chối, tệp cũ còn nguyên."""
    if type(du_lieu) is not dict or not du_lieu:
        raise TuChoi("cấu hình: không ghi cấu hình trống, không ghi thứ không phải đối tượng")
    try:
        noi_dung = json.dumps(du_lieu, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
        _giai(noi_dung)
    except (TypeError, ValueError) as e:
        raise TuChoi(f"cấu hình: không đổi ra JSON được ({type(e).__name__})") from e
    hien, truoc1, truoc2 = cac_ban(duong)
    duoi = f"{os.getpid()}.{threading.get_ident()}.tam"
    tam, tam_cu = duong.with_name(f".{duong.name}.{duoi}"), duong.with_name(f".{truoc1.name}.{duoi}")
    try:
        _ghi_chac(tam, noi_dung)
        cu = _doc_neu_tot(hien)
        if cu is not None:  # chỉ bản tốt mới thành bản dự phòng
            if _doc_neu_tot(truoc1) is not None:
                _thay(truoc1, truoc2)
            _ghi_chac(tam_cu, cu)
            _thay(tam_cu, truoc1)
        _thay(tam, hien)
    finally:
        for t in (tam, tam_cu):
            t.unlink(missing_ok=True)
