"""Tệp cấu hình: ghi không mất khi đứt giữa chừng, giữ ba bản gần nhất, hỏng thì lùi về bản gần nhất còn đọc được
và báo, cả ba hỏng thì dừng. Không bao giờ trả cấu hình trống, không bao giờ trộn giá trị mặc định (T1.8, 32.36).

Bản sửa 5 (mục NÊN SỬA 12 của báo cáo kiểm an toàn). Đọc không đòi người, vì cấu hình được đọc lúc khởi động; đổi lại
tệp này không chứa bí mật, không chứa dữ liệu của người hay của bộ não. Ghi thì đòi `NguCanhNguoi` cấp chu, trừ đúng
lần ghi đầu tiên của bước cài đặt tại máy: khi chưa có tệp cấu hình nào, kể cả bản `.truoc`, bản `.hong`. Chỉ nội dung
hỏng mới lùi về bản trước; một bản không mở được sau đủ sáu lần đọc (bị khoá) thì dừng và báo bằng `CauHinhBiKhoa`,
không lùi, vì bản trước có thể mang mức rộng hơn bản đang dùng. Dòng vết doi_cai_dat do bên gọi ghi trước khi ghi tệp.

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
from loi.kho.loi import CauHinhBiKhoa, CauHinhHong, ChuaCoCauHinh

# Tệp bị khoá thoáng qua (phần mềm diệt virus, trình đồng bộ trên Windows) thì đọc lại, nhiều nhất chừng này lần.
SO_LAN_DOC = 6
SO_LAN_THAY = 5
# Tên tệp cấu hình chính của một nơi dữ liệu (`NoiDuLieu.cau_hinh`): chỉ tệp mang đúng tên này mới có "lần ghi đầu
# không đòi người" (điểm V4 của lượt kiểm an toàn thứ ba).
TEN_TEP_CHINH = "cau_hinh.json"
_KHONG_CO_TEP = "không có tệp"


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
    """Đọc một bản. Trả (dữ liệu, lời lỗi, nội dung hỏng). Chỉ lỗi mở tệp mới đọc lại; nội dung hỏng thì không.
    Không có dữ liệu, có lời lỗi mà cũng không phải "không có tệp" hay nội dung hỏng: bản đó đang bị khoá."""
    loi = ""
    for lan in range(SO_LAN_DOC):
        try:
            noi_dung = _doc_tep(tep)
        except FileNotFoundError:
            return None, _KHONG_CO_TEP, None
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
    chưa từng có bản nào là `ChuaCoCauHinh`; gặp một bản bị khoá (không mở được sau đủ sáu lần đọc) thì dừng bằng
    `CauHinhBiKhoa`, không lùi qua nó. `bao` được gọi với từng lời báo. Không đòi người."""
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
        loi.append(f"{tep.name}: {vi_sao}")
        if hong is not None:
            _giu_hong(tep, hong)
        elif vi_sao != _KHONG_CO_TEP:
            phat()
            raise CauHinhBiKhoa(loi + [f"{tep.name} đang bị khoá: lõi dừng, không lùi về bản cấu hình cũ hơn"])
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


def _la_ten_ban_phu(ten: str) -> bool:
    """Tên của một bản dự phòng, một bản hỏng giữ lại hay một tệp tạm: các tên chỉ phép xoay ba bản của tệp này đặt.
    Không bao giờ là đích ghi của hàm công khai, có người hay không (điểm V4 của lượt kiểm an toàn thứ ba)."""
    t = ten.casefold()
    return t.endswith((".truoc1", ".truoc2")) or ".hong-" in t or (t.startswith(".") and t.endswith(".tam"))


def _duong_that(duong: Path) -> Path:
    """Đường của đúng tệp mà hệ tệp sẽ mở khi được đưa `duong` (điểm M3 của lượt kiểm an toàn thứ hai). Windows bỏ
    chấm và dấu trắng ở cuối tên, không phân biệt hoa thường, nhận cả tên ngắn 8.3 và tên kèm luồng dữ liệu: mọi cách
    viết đó trỏ cùng một tệp. Nên tên kết thúc bằng chấm hay dấu trắng, tên mang dấu ngã hay dấu hai chấm bị từ chối;
    tên trùng một tệp đang có (so không phân biệt hoa thường, hoặc hệ tệp nói là cùng một tệp) được đổi về đúng tên
    đang nằm trên đĩa."""
    if str(duong).startswith(("\\\\", "//")):  # xét chuỗi trước khi đụng hệ tệp: đường mạng làm Windows treo
        raise TuChoi("cấu hình: đường không được bắt đầu bằng hai gạch chéo (tiền tố thiết bị hay đường mạng)")
    ten = duong.name
    if not ten or ten != ten.rstrip(". ") or ":" in ten or "~" in ten:
        raise TuChoi("cấu hình: tên tệp không kết thúc bằng dấu chấm hay dấu trắng, không mang dấu ngã, "
                     "không mang dấu hai chấm")
    try:
        cac = sorted(p.name for p in duong.parent.iterdir())
    except OSError:
        return duong
    if ten in cac:
        return duong
    for t in cac:
        if t.casefold() == ten.casefold():
            return duong.with_name(t)
    if duong.exists():
        for t in cac:
            try:
                if (duong.parent / t).samefile(duong):
                    return duong.with_name(t)
            except OSError:
                continue
    return duong


def da_co_cau_hinh(duong: Path) -> bool:
    """Đã từng có tệp cấu hình ở đây: bản đang dùng, một bản `.truoc`, hay một bản `.hong` giữ lại để cứu tay. So
    theo đường thật của hệ tệp và không phân biệt hoa thường: mọi cách viết trỏ cùng một tệp đều là đã có."""
    duong = _duong_that(duong)
    ten = duong.name.casefold()
    return any(p.name.casefold() == ten or p.name.casefold().startswith(ten + ".") for p in duong.parent.iterdir())


def ghi_cau_hinh(duong: Path, du_lieu, *, nguoi=None) -> None:
    """Ghi cấu hình mới và xoay ba bản. Cấu hình trống hay không phải đối tượng JSON bị từ chối, tệp cũ còn nguyên.
    Đòi `nguoi` là `NguCanhNguoi` cấp chu. Chỉ đúng lần ghi đầu tiên của ĐÚNG tệp cấu hình chính (`TEN_TEP_CHINH`),
    khi chưa có tệp cấu hình nào (xem `da_co_cau_hinh`), mới được để trống người: đó là lần của bước cài đặt tại
    máy, trước khi có người nào. Tên tệp được đổi về đúng tên đang nằm trên đĩa trước khi xét (`_duong_that`)."""
    duong = _duong_that(duong)
    if _la_ten_ban_phu(duong.name):
        raise TuChoi("cấu hình: tên của bản dự phòng, bản hỏng hay tệp tạm không phải là đích ghi; các bản đó chỉ do "
                     "phép xoay ba bản đặt")
    if nguoi is not None or duong.name != TEN_TEP_CHINH or da_co_cau_hinh(duong):
        from loi.kho.mo import can_nguoi

        if can_nguoi(nguoi, str(duong.parent.resolve())).cap != "chu":  # gốc của cấu hình: thư mục chứa nó
            raise TuChoi("cấu hình: chỉ người có cấp chu ghi; chỉ lần ghi đầu của bước cài đặt mới không đòi người")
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
