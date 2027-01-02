"""Mảng việc nào đang có, tên gì, và cuộc trò chuyện thuộc mảng nào. Chỉ đọc đĩa và đọc sổ, không kéo theo lượt chat nên lịch hẹn giờ cũng dùng được."""

import os
from contextlib import suppress
from pathlib import Path

from .. import kho
from ..loi import Loi
from . import thu_muc


def la_mang(ten_: str) -> bool:
    return ten_[0] not in "._" and ten_ not in kho.BO_QUA | {kho.TRONG_CHAT_CU, "luu-tru"}


def ten_cho(goc: Path) -> dict[str, str]:
    """Đường dẫn của mỗi mảng, cả mảng con, và tên cho người đọc."""
    ngoai = (goc, goc / "_du-an")
    ra, cho = {}, [*ngoai]
    while cho:
        with suppress(OSError), os.scandir(cho.pop()) as ds:
            for e in ds:
                if e.is_dir(follow_symlinks=False) and not e.is_junction() and la_mang(e.name):
                    p = Path(e.path)
                    if p.parent in ngoai or (p / "QUY-DINH.md").is_file():
                        ra[p.relative_to(goc).as_posix()] = thu_muc.ten_mang(p)
                        cho.append(p)
    return ra


def cua(bo_nao: str, cuoc: str) -> str:
    """Mảng đã gán cho cuộc này, trống là chưa. Thư mục của nó có khi không còn, xem `ten`."""
    h = (
        kho.mot(bo_nao, "SELECT ifnull((SELECT mang FROM viec WHERE hoi_thoai=?1), (SELECT mang FROM cuoc WHERE ma=?1)) mang", cuoc)
        if cuoc
        else None
    )
    return h and h["mang"] or ""


def ten(bo_nao: str, mang: str) -> str:
    """Tên của mảng cho người đọc, trống là mảng không còn."""
    p = mang and kho.thu_muc_tep(bo_nao) / mang
    return thu_muc.ten_mang(p) if p and p.is_dir() else ""


def cac(bo_nao: str) -> dict[str, str]:
    return ten_cho(kho.that(kho.thu_muc_tep(bo_nao)))


def phai_co(bo_nao: str, mang: str) -> None:
    if mang and mang not in cac(bo_nao):
        raise Loi("Mảng việc này không còn nữa.", "Tải lại trang rồi chọn mảng khác.", 404)
