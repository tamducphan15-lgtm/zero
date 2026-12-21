"""Bước cài đặt tại máy (phiếu 1.10, gạch 9g). Chỉ chạy khi anh gọi `uv run dung\\chay.py cai-dat`, trong MỘT tiến trình.

Thứ tự:
1. Xét chỗ đặt: thư mục chìa không trùng, không nằm trong, không bao gốc dữ liệu; cả hai ngoài kho code, ngoài
   OneDrive; không đường nào bắt đầu bằng hai gạch chéo. Sai thì dừng trước khi tạo gì.
2. Tạo gốc dữ liệu và thư mục chìa NẾU CHƯA CÓ, và đặt quyền hẹp cho đúng thư mục vừa tạo (chỉ tài khoản chạy lõi,
   SYSTEM, nhóm quản trị; bỏ thừa hưởng). Thư mục đã có thì không đổi quyền: quyền rộng thì tầng kho từ chối, anh tự
   thu lại.
3. Gọi đường tạo lần đầu của khoá của lõi: tạo kho khoá, tệp chìa, dòng khoá của lõi, không cần người. Đường đó từ
   chối khi đã cài (đã có tệp chìa, kho khoá đã có dòng, đã có Chủ): coi là đã cài từ trước, không đổi gì. Bước này
   không lấy khoá con nào để dò (mỗi khoá con chỉ lấy được một lần, là phần của lối khởi động).
4. Ghi cấu hình lần đầu, chỉ khi chưa có tệp cấu hình nào. Đây là chỗ duy nhất ghi cấu hình không đưa người.
Kho hệ thống KHÔNG do bước này tạo: đường dựng Chủ của lối khởi động tạo, luôn có hàm ký."""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi
from loi.kho import khoa_loi, quyen_tep
from loi.kho.cau_hinh import da_co_cau_hinh, ghi_cau_hinh
from loi.may_chu.khoi_dong import DungKhoiDong, dung_noi, gio_may, sinh_ma, xet_duong

KHO_CODE = Path(__file__).resolve().parents[2]
BAN_CAU_HINH = 1


@dataclass(frozen=True)
class KetQuaCaiDat:
    da_tao: tuple[str, ...]  # thư mục lần chạy này vừa tạo
    da_cai_tu_truoc: bool  # khoá của lõi đã có từ lần cài trước: lần chạy này không tạo, không ghi đè


def _xet_cho(ten: str, duong) -> None:
    if not isinstance(duong, Path):
        raise DungKhoiDong(f"cài đặt: {ten} phải là một đường dẫn đủ")
    if duong == KHO_CODE or duong.is_relative_to(KHO_CODE):
        raise DungKhoiDong(f"cài đặt: {ten} không được nằm trong kho code ({KHO_CODE})")
    if any(p.casefold() == "onedrive" or p.casefold().startswith("onedrive ") for p in duong.parts):
        raise DungKhoiDong(f"cài đặt: {ten} không được nằm trong OneDrive (thư mục được đồng bộ ra ngoài máy)")


def _dat_quyen_hep(thu_muc: Path) -> None:
    """Chỉ gọi cho thư mục lần chạy này VỪA TẠO. Windows: bỏ thừa hưởng, chỉ cho tài khoản chạy lõi, SYSTEM và nhóm
    quản trị. Linux: thư mục đã tạo ở khuôn 700."""
    if sys.platform != "win32":
        return
    lenh = Path(os.environ.get("SystemRoot", "")) / "System32" / "icacls.exe"
    cho = [f"*{ai}:(OI)(CI)F" for ai in (quyen_tep.tai_khoan_chay_loi(), quyen_tep.SYSTEM, quyen_tep.NHOM_QUAN_TRI)]
    try:
        subprocess.run([str(lenh) if lenh.is_file() else "icacls", str(thu_muc), "/inheritance:r", "/grant:r", *cho],
                       check=True, capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        raise DungKhoiDong(f"cài đặt: không đặt được quyền hẹp cho {thu_muc} ({type(e).__name__}); thư mục vừa tạo "
                           "còn đó, anh xem quyền rồi chạy lại") from None


def cai_dat_lan_dau(goc, thu_muc_chia, *, luc=None, bao=print, sinh_ma=sinh_ma) -> KetQuaCaiDat:
    """Cài đặt lần đầu trên hai đường do bên gọi đưa. Chạy lại trên gốc đã cài thì không đổi gì, không ghi đè."""
    _xet_cho("gốc dữ liệu", goc)
    _xet_cho("thư mục chìa", thu_muc_chia)
    noi = dung_noi(goc, thu_muc_chia)
    luc = gio_may() if luc is None else luc
    da_tao = []
    for thu_muc in (noi.goc, noi.thu_muc_chia):
        if thu_muc.exists():
            continue
        try:
            thu_muc.mkdir(mode=0o700)
        except OSError as e:
            raise DungKhoiDong(f"cài đặt: không tạo được {thu_muc} ({type(e).__name__}); thư mục cha phải có "
                               "sẵn") from None
        _dat_quyen_hep(thu_muc)
        da_tao.append(str(thu_muc))
        bao(f"Đã tạo {thu_muc}, quyền chỉ cho tài khoản chạy Zero, SYSTEM và nhóm quản trị.")
    xet_duong(noi)
    try:
        khoa_loi.cai_dat_khoa_loi_lan_dau(noi, ma=sinh_ma("khoa"), luc=luc)
        da_cai = False
        bao("Đã tạo kho khoá, tệp chìa và khoá của lõi.")
    except TuChoi as e:
        if not (noi.khoa.is_file() and noi.chia.is_file()):
            raise DungKhoiDong(f"cài đặt: đường tạo khoá của lõi từ chối ({e}), mà gốc này không có đủ kho khoá và "
                               "tệp chìa. Không làm chìa mới cho kho đã có khoá; cần lệnh cứu (chưa có)") from None
        da_cai = True
        bao("Gốc này đã cài đặt từ trước: không tạo lại, không ghi đè khoá nào.")
    except Exception as e:  # quyền thư mục chìa rộng, kho lạ, thiếu thư viện mã hoá...
        raise DungKhoiDong(f"cài đặt: không tạo được khoá của lõi ({type(e).__name__}: {e})") from None
    if not da_co_cau_hinh(noi.cau_hinh):
        ghi_cau_hinh(noi.cau_hinh, {"ban": BAN_CAU_HINH, "luc_cai_dat": luc})
        bao("Đã ghi cấu hình lần đầu.")
    from loi.may_chu.mo_tai_may import chia_tai_may

    chia_tai_may(noi, bao=bao)  # chìa tại máy: chưa có thì tạo, có rồi thì chỉ xét quyền
    return KetQuaCaiDat(da_tao=tuple(da_tao), da_cai_tu_truoc=da_cai)


def chay(goc: Path, thu_muc_chia: Path, in_ra=print) -> int:
    """Cho `dung\\chay.py cai-dat`. Trả 0 khi xong (kể cả đã cài từ trước), 2 khi dừng."""
    try:
        cai_dat_lan_dau(goc, thu_muc_chia, bao=in_ra)
    except DungKhoiDong as e:
        in_ra(f"CÀI ĐẶT DỪNG: {e}")
        return 2
    in_ra(f"Cài đặt xong. Gốc dữ liệu: {goc}. Thư mục chìa: {thu_muc_chia}. Kế tiếp: uv run dung\\chay.py")
    return 0
