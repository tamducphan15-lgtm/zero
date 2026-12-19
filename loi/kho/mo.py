"""Hàm mở kho. Chỗ duy nhất của `loi\\kho\\` nối tới SQLite, và hàm nào cũng bắt buộc `NguCanhNguoi` (T1.16).

Bốn kho theo `BanGhi.KHO`: he_thong (`he_thong.sqlite`), bo_nao (`bo_nao\\<mã>\\so.sqlite`), rieng
(`rieng\\<người>\\so.sqlite`), khoa (`khoa.sqlite`). Mỗi bộ não một tệp. Mỗi lần mở: xét người, xét quyền tệp
(`quyen_tep.can_sach`), bật WAL, `foreign_keys=ON`, `busy_timeout`, chạy đổi khuôn, so dòng nhận mặt của tệp.
Kho chưa có thì không tự tạo: phải gọi với `tao=True`, và chỉ người có cấp chu tạo được kho (ngăn riêng thì
chính người đó tạo).
"""

import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.kho import doi_khuon
from loi.kho.loi import KhoLa, KhongCoKho, KhongMo, LoiKho
from loi.kho.noi import NoiDuLieu
from loi.kho.quyen_tep import can_sach

LOAI_KHO = ("he_thong", "bo_nao", "rieng", "khoa")
CHO_BAN_MS = 5000
THU_MUC_DOI = Path(__file__).resolve().parent / "doi"


@dataclass(frozen=True)
class Kho:
    """Một kho đang mở. `nd` là kết nối SQLite ở chế độ tự ghi: giao dịch thì gọi `BEGIN IMMEDIATE` rồi `COMMIT`."""

    loai: str
    cua: str  # he_thong, khoa, mã bộ não, hoặc mã người
    duong: Path
    nguoi: NguCanhNguoi
    nd: sqlite3.Connection

    def dong(self) -> None:
        self.nd.close()


def can_nguoi(nguoi) -> NguCanhNguoi:
    """Không đưa ra người đang dùng, hay đưa thứ không đúng hợp đồng, thì từ chối."""
    if type(nguoi) is not NguCanhNguoi:
        raise TuChoi("mở kho: phải đưa ra NguCanhNguoi của người đang dùng")
    return kiem(nguoi)


def noi_tho(duong: Path, cho_ms: int = CHO_BAN_MS) -> sqlite3.Connection:
    """Kết nối SQLite trần tới một tệp đã có. Chỉ `mo_kho` và công cụ khôi phục của `doi_khuon` gọi."""
    return sqlite3.connect(duong, timeout=cho_ms / 1000, isolation_level=None)


def _duong(noi: NoiDuLieu, loai: str, cua) -> Path:
    if loai == "he_thong" and cua == "he_thong":
        return noi.he_thong
    if loai == "khoa" and cua == "khoa":
        return noi.khoa
    if loai == "bo_nao":
        return noi.so_bo_nao(cua)
    if loai == "rieng":
        return noi.so_rieng(cua)
    raise TuChoi(f"mở kho: không có kho {loai!r} của {cua!r}")


def _duoc_mo(nguoi: NguCanhNguoi, loai: str, cua: str, tao: bool) -> None:
    la_chu = nguoi.cap == "chu"
    if loai == "bo_nao" and nguoi.bo_nao != cua and not la_chu:
        raise TuChoi("sổ của bộ não: chỉ người đang ở bộ não đó mở được; hỏi chéo chỉ anh")
    if loai == "rieng" and (nguoi.nguoi != cua or nguoi.cap == "khach"):
        raise TuChoi("ngăn riêng: chỉ chính người đó mở được")
    if tao and loai != "rieng" and not la_chu:
        raise TuChoi("tạo kho mới: chỉ người có cấp chu")


def _tao_tep(noi: NoiDuLieu, duong: Path) -> None:
    thieu = [p for p in reversed(duong.relative_to(noi.goc).parents) if p.parts]
    for p in thieu:
        (noi.goc / p).mkdir(mode=0o700, exist_ok=True)
    os.close(os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))


def _bo_tep_moi(duong: Path) -> None:
    for tep in (duong, duong.with_name(duong.name + "-wal"), duong.with_name(duong.name + "-shm")):
        try:
            tep.unlink()
        except OSError:
            pass


def _so_nhan_mat(nd: sqlite3.Connection, loai: str, cua: str, moi: bool) -> None:
    dong = nd.execute("SELECT loai, cua FROM ve_kho").fetchall()
    if not dong and moi:
        nd.execute("INSERT INTO ve_kho (loai, cua) VALUES (?, ?)", (loai, cua))
    elif dong != [(loai, cua)]:
        raise KhoLa(f"tệp kho không phải của {loai} {cua}: không mở, không gộp vào kho khác")


def mo_kho(noi, nguoi, loai, cua, *, tao: bool = False, thu_muc_doi: Path | None = None) -> Kho:
    """Mở một kho. `thu_muc_doi` chỉ để bài kiểm đưa bộ tệp đổi khuôn riêng; bỏ trống là `loi\\kho\\doi\\`."""
    nguoi = can_nguoi(nguoi)
    if type(noi) is not NoiDuLieu or loai not in LOAI_KHO or type(tao) is not bool:
        raise TuChoi("mở kho: nơi dữ liệu, loại kho hay cờ tạo không đúng")
    duong = _duong(noi, loai, cua)
    _duoc_mo(nguoi, loai, cua, tao)
    if not noi.goc.is_dir():
        raise KhongCoKho(f"chưa có thư mục dữ liệu {noi.goc}")
    can_sach(noi, [p for p in (duong, *duong.parents) if p != noi.goc and p.is_relative_to(noi.goc)])
    moi = not duong.exists()
    if moi and not tao:
        raise KhongCoKho(f"chưa có kho {loai} của {cua}")
    if moi:
        _tao_tep(noi, duong)
    nd = None
    try:
        nd = noi_tho(duong)
        if nd.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
            raise KhongMo(f"{duong.name}: không bật được chế độ WAL")
        nd.execute("PRAGMA foreign_keys=ON")
        nd.execute(f"PRAGMA busy_timeout={CHO_BAN_MS}")
        doi_khuon.doi_khuon(nd, duong, (thu_muc_doi or THU_MUC_DOI) / loai)
        _so_nhan_mat(nd, loai, cua, moi)
    except (sqlite3.Error, LoiKho) as e:
        if nd is not None:
            nd.close()
        if moi:
            _bo_tep_moi(duong)
        if isinstance(e, LoiKho):
            raise
        raise KhongMo(f"{duong.name}: không mở được ({e})") from e
    return Kho(loai=loai, cua=cua, duong=duong, nguoi=nguoi, nd=nd)


def mo_he_thong(noi, nguoi, *, tao: bool = False, thu_muc_doi: Path | None = None) -> Kho:
    """Kho hệ thống: người, cấp, ứng dụng, cài đặt, chi phí."""
    return mo_kho(noi, nguoi, "he_thong", "he_thong", tao=tao, thu_muc_doi=thu_muc_doi)


def mo_so_bo_nao(noi, nguoi, bo_nao, *, tao: bool = False, thu_muc_doi: Path | None = None) -> Kho:
    """Sổ của một bộ não. Gọi bằng mã bộ não; mã lạ hay bộ não chưa có thì không mở, không rơi vào bộ não khác."""
    return mo_kho(noi, nguoi, "bo_nao", bo_nao, tao=tao, thu_muc_doi=thu_muc_doi)


def mo_rieng(noi, nguoi, cua_ai, *, tao: bool = False, thu_muc_doi: Path | None = None) -> Kho:
    """Ngăn riêng của một người: trí nhớ riêng, việc của tôi."""
    return mo_kho(noi, nguoi, "rieng", cua_ai, tao=tao, thu_muc_doi=thu_muc_doi)
