"""Mỗi người một thư mục trợ lý do bộ cài trong `nen/` dựng ra: `<dữ liệu>/tro-ly/<mã người>/`, trong đó `cong-viec/` AI thấy, `canh-giu/` AI không đụng được.

Tới khi bỏ hẳn cách cũ, chỉ ai có dòng trong `tl_moi` mới chạy kiểu này. `ban` là dấu của phần mặc định đã cài: khác với `nen/` đang có, dù là lên bản mới hay về bản cũ, thì cài lại. Đồ của người dùng thì bộ cài không đụng."""
import asyncio
import hashlib
import os
import shutil
import subprocess
import sys
import threading
from functools import cache
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import cach_ly, kho, kho_git, may, nhat_ky
from .. import nguoi as cac_nguoi
from ..duong import can, chi_chu
from ..loi import Loi

NEN = Path(__file__).resolve().parents[2] / "nen" / "mac-dinh"
BANG_CHUNG = ["CREATE TABLE tl_moi(nguoi TEXT PRIMARY KEY REFERENCES nguoi(ma) ON DELETE CASCADE, ban TEXT NOT NULL DEFAULT '')"]
router = APIRouter(prefix="/api/tro-ly")
_khoa = threading.Lock()  # bộ cài thay cả phần mặc định: hai lần cài chồng nhau thì phá nhau
_khoa_tai = threading.Lock()


def cua(ma: str) -> Path:
    return kho.goc / "tro-ly" / ma


def dang_dung(ma: str) -> bool:
    return bool(kho.mot("", "SELECT 1 FROM tl_moi WHERE nguoi=?", ma))


def nha(ma: str) -> Path | None:
    """Thư mục trợ lý mà lượt của người này chạy trong đó. None là còn theo cách cũ."""
    return cua(ma) if dang_dung(ma) else None


@cache
def ban_nen() -> str:
    """Dấu của phần mặc định đi kèm bản Zero này. Mã không đổi khi Zero đang chạy nên tính một lần."""
    dau = hashlib.sha256()
    for p in sorted(p for p in NEN.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        dau.update(p.relative_to(NEN).as_posix().encode() + b"\0" + p.read_bytes())
    return dau.hexdigest()


def _cai(cho: int, **bien: str) -> None:
    """`TRONG_WINDOWS`: đừng để lối tắt lên màn hình, Zero có trang riêng."""
    bien = kho_git.bien_sach() | {"THU_VIEN": str(kho.goc / "thu-vien"), "TRONG_WINDOWS": "1", **bien}
    try:
        r = subprocess.run([sys.executable, "-B", str(NEN / "cai-dat.py")], env=bien, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=cho, creationflags=may.AN)
        hong = (r.stdout + r.stderr)[-3000:] if r.returncode else ""
    except subprocess.TimeoutExpired:
        hong = f"quá {cho} giây"
    if hong:
        nhat_ky.ghi("", "Không dựng được thư mục trợ lý", hong, loi=True)
        raise Loi("Chưa dựng được thư mục trợ lý.", "Thử lại sau vài phút. Vẫn hỏng thì gửi tệp zero.log cho người hỗ trợ.", 500)


def dung(ma: str) -> Path:
    """Có đủ thư mục trợ lý, phần mặc định đúng bản đang chạy. Gọi bao nhiêu lần cũng được."""
    ten = cac_nguoi.theo_ma(ma)["ten"]
    ban = hashlib.sha256(f"{ban_nen()} {ten}".encode()).hexdigest()  # tên nằm trong phần mặc định, đổi tên thì cũng cài lại
    with _khoa:
        cu = kho.mot("", "SELECT ban FROM tl_moi WHERE nguoi=?", ma)
        if not cu or cu["ban"] != ban or not (cua(ma) / "canh-giu" / "canh.py").is_file():
            _cai(120, TRO_LY=str(cua(ma)), TEN=ten, KHONG_TAI="1")
            kho.ghi("", "INSERT INTO tl_moi(nguoi, ban) VALUES(?,?) ON CONFLICT(nguoi) DO UPDATE SET ban=excluded.ban", ma, ban)
    return cua(ma)


def _don_do() -> None:
    """Chỗ nháp còn lại khi Zero bị tắt ngang."""
    for p in [*(kho.goc / "tam").glob("cach-ly-*"), *(kho.goc / "tam").glob("xoa-*")]:
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        else:
            p.unlink(missing_ok=True)


async def chay_nen() -> None:
    """Zero vừa mở: bản mới trả lời được rồi mới cài lại cho mọi người, để hỏng thì về bản cũ không phải gỡ gì."""
    from . import cap_nhat  # nó nạp cả lượt chat, còn lượt chat thì cần tệp này
    while cap_nhat.dang_thu_ban_moi():
        await asyncio.sleep(1)
    await asyncio.to_thread(_don_do)
    ds = [h["nguoi"] for h in kho.doc("", "SELECT nguoi FROM tl_moi")]
    for ma in ds:
        try:
            await asyncio.to_thread(dung, ma)
        except Exception:
            nhat_ky.log.exception("Không dựng được thư mục trợ lý")
    if ds:
        await asyncio.to_thread(tai_thu_vien)


def tai_thu_vien() -> None:
    """Word, Excel, PDF cho lệnh máy. Một bộ dùng chung, lần đầu tải chừng một phút nên không bắt ai đợi."""
    if os.environ.get("ZERO_KHONG_TAI"):
        return
    try:
        with _khoa_tai:
            _cai(1800, CHI_THU_VIEN="1")
            cach_ly.dung_python()
    except (Loi, OSError, subprocess.SubprocessError):
        nhat_ky.log.exception("Chưa dựng xong thư viện")  # đã vào nhật ký, lần mở Zero sau tải lại


@router.get("")
def xem(n: dict = Depends(chi_chu)):
    return [{"nguoi": h["nguoi"], "thu_muc": str(cua(h["nguoi"]) / "cong-viec")} for h in kho.doc("", "SELECT nguoi FROM tl_moi")]


@router.post("")
def dat(nguoi: str = can(), bat: bool = can(), n: dict = Depends(chi_chu)):
    """Tắt chỉ là quay về cách cũ, thư mục để nguyên."""
    if not cac_nguoi.theo_ma(nguoi):
        raise Loi("Không có người này.", ma=404)
    if bat:
        dung(nguoi)
        threading.Thread(target=tai_thu_vien, daemon=True).start()
    else:
        kho.ghi("", "DELETE FROM tl_moi WHERE nguoi=?", nguoi)
    return {}
