"""Tệp của bộ não trên trang: duyệt, tìm, xem, sửa, tải lên, tải về, thùng rác 30 ngày, các bản trước.
Tệp thật ở `kho.thu_muc_tep`. Bản trước (`ban_cu`), thùng rác (`thung_rac`) và chỉ mục tìm (`tim.db`) nằm cạnh đó, ngoài thư mục làm việc của model. Phần đổi Office thành thứ trang vẽ được ở `zero/xem_vp.py`."""
import asyncio
import hashlib
import html
import json
import mimetypes
import os
import posixpath
import re
import shutil
import sqlite3
import threading
import time
import unicodedata
import zipfile
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager, suppress
from datetime import datetime, timedelta
from functools import lru_cache
from itertools import islice
from pathlib import Path
from urllib.parse import quote, unquote

import mcp.types as mt
import openpyxl
from fastapi import APIRouter, Body, Depends, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from starlette.requests import ClientDisconnect

from .. import chu_nha, doc_vp, ghi_chu, kho, kiem_khach, luot, nhat_ky, quyen, xem_vp
from ..duong import ai, bo, can
from ..loi import Loi
from . import _chu, thu_muc
from .bo_nao import _Ong

def _duoc_dung(yc: Request, n: dict = Depends(ai), b: str = Depends(bo)) -> None:
    thu_muc.can_xem(b, n["ma"], yc.query_params.getlist("duong") if yc.method == "GET" else [])


router = APIRouter(dependencies=[Depends(_duoc_dung)])
BANG = ["""
    CREATE TABLE tep_rac(ma TEXT PRIMARY KEY, duong TEXT NOT NULL, thu_muc INTEGER NOT NULL, co INTEGER NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE tep_ban(ma TEXT PRIMARY KEY, duong TEXT NOT NULL, moc TEXT NOT NULL, co INTEGER NOT NULL, vi TEXT NOT NULL, tin TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE INDEX tep_ban_theo_duong ON tep_ban(duong);
""", "CREATE TABLE tep_doi_rieng(duong TEXT PRIMARY KEY, dong TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL)", "CREATE TABLE tep_cho(cu TEXT PRIMARY KEY, moi TEXT NOT NULL, luc TEXT NOT NULL)", "CREATE TABLE tep_co_y(duong TEXT PRIMARY KEY, luc TEXT NOT NULL)"]  # tep_co_y: tệp mất ngoài Zero mà người dùng nói là cố ý xoá. tep_cho: tệp Zero đã dời đi đâu, để thẻ và lời cũ vẫn mở được. tep_doi_rieng: trang đã sang bộ não riêng: dấu của các dòng đã đi, không giữ chữ
GIU_RAC = timedelta(days=30)
TRAN_CHU = 2 * 1024 * 1024  # tệp chữ lớn hơn thì chỉ xem phần đầu, không sửa trên trang
TRAN_BAN, SO_BAN, TRAN_CAC_BAN = 30 * 1024 * 1024, 50, 500 * 1024 * 1024  # một bản, mỗi tệp, cả bộ não
GOP_LUU = 600  # giây: tự lưu liên tục của một người thì mỗi mười phút giữ một bản trước
KIEU = {d: k for k, ds in {
    "md": ".md .markdown", "html": ".html .htm", "bang": ".xlsx .xlsm .csv .tsv", "word": ".docx", "slide": ".pptx", "pdf": ".pdf",
    "anh": ".png .jpg .jpeg .gif .webp .bmp .svg .avif .ico", "video": ".mp4 .webm .mov .m4v .ogv", "am_thanh": ".mp3 .wav .m4a .ogg .oga .opus .aac .flac"}.items() for d in ds.split()}
LOAI = {d: k for k, ds in {  # các dòng Loại ở cột lọc của trang, tên và hình của chúng nằm ở web/js/mang/tep.js
    "ghi": ".md", "van": ".doc .docx .pdf .txt .ppt .pptx .rtf .odt .htm .html", "bang": ".xls .xlsx .xlsm .csv .tsv",
    "anh": ".png .jpg .jpeg .gif .webp .bmp .svg .avif .ico", "phim": ".mp4 .webm .mov .m4v .mp3 .wav .m4a .ogg"}.items() for d in ds.split()}
CO_CHU = {"md", "html", "", "bang"}  # các loại mà bản chất có thể là chữ, sửa thô được
_AN = re.compile(r"~\$|(?:desktop\.ini|thumbs\.db|_muc-luc\.md)$", re.I)
_CAM = re.compile(r'[<>:"/\\|?*\x00-\x1f]|[. ]$|^(?:con|prn|aux|nul|com\d|lpt\d)(?:\.|$)', re.I)
_vua_luu: dict[tuple[str, str], tuple[str, float]] = {}  # tệp người đang sửa trên trang: mốc sau lần lưu cuối, lúc giữ bản trước gần nhất


class Lech(Loi):
    """Tệp đã khác bản mà người sửa đọc."""


# ---------- đường dẫn, mốc ----------
def _goc(bo_nao: str) -> Path:
    return kho.thu_muc_tep(bo_nao).resolve()


def _ten(bo_nao: str, p: Path) -> str:
    ten = p.relative_to(_goc(bo_nao)).as_posix()
    return "" if ten == "." else ten


def _rieng(bo_nao: str, ten: str) -> Path:
    p = kho.goc / "bo_nao" / bo_nao / ten
    p.mkdir(parents=True, exist_ok=True)
    return p


def _co(bo_nao: str, duong: str, goc: bool = False) -> Path:
    """Tệp hay thư mục phải đang có. `goc`: cho phép chính thư mục gốc."""
    p = luot.duong_tep(bo_nao, duong)
    if not p.exists() and (da := kho.mot(bo_nao, "SELECT moi || substr(?1, length(cu) + 1) d FROM tep_cho WHERE cu=?1 OR substr(?1, 1, length(cu) + 1)=cu || '/' ORDER BY length(cu) DESC LIMIT 1", duong)):
        p = luot.duong_tep(bo_nao, da["d"])
    if not p.exists():
        raise Loi(f"Không thấy {Path(duong).name}. Có thể đã đổi tên, chuyển chỗ hoặc bị xoá.", "Tìm theo tên ở trang Tài liệu.", 404)
    if not goc and p == _goc(bo_nao):
        raise Loi("Không làm việc này được với thư mục gốc.")
    return p


def _ten_moi(ten: str) -> str:
    ten = unicodedata.normalize("NFC", ten.strip())
    if not ten or _CAM.search(ten):
        raise Loi(f'Máy không nhận tên "{ten}".' if ten else "Chưa có tên.", 'Tên không có các dấu < > : " / \\ | ? * và không kết thúc bằng dấu chấm.')
    return ten


def _duong_moi(bo_nao: str, duong: str) -> Path:
    return luot.duong_tep(bo_nao, "/".join(_ten_moi(x) for x in duong.replace("\\", "/").strip("/").split("/")))


def _khong_trung(p: Path) -> Path:
    dich, so = p, 2
    while dich.exists():
        dich, so = p.with_name(f"{p.stem}-{so}{p.suffix}"), so + 1
    return dich


def moc(p: Path) -> str:
    """Dấu của bản đang nằm trên đĩa, đổi mỗi khi tệp được ghi."""
    s = p.stat()
    return f"{s.st_mtime_ns:x}-{s.st_size:x}"


@contextmanager
def _sua(bo_nao: str = ""):
    """Mọi chỗ đổi tệp của một bộ não đi lần lượt, chung một khoá với chỗ ghi Wiki và chốt phiếu: hai khoá riêng thì người bấm Lưu đúng lúc người kia chốt là mất dòng vừa viết. Lỗi của máy thành lời người đọc được."""
    with ghi_chu.khoa_ghi[bo_nao]:
        try:
            yield
        except PermissionError:
            raise Loi("Tệp đang mở ở chương trình khác nên máy chưa cho đổi.", "Đóng tệp ở Excel, Word hay chương trình đang mở nó rồi thử lại.", 409) from None
        except OSError as e:
            raise Loi(f"Máy không làm được việc này với tệp: {e.strerror or e}.", "Thử tên ngắn hơn, hoặc xem ổ đĩa còn chỗ không.") from None


# ---------- bản trước ----------
def _giu(bo_nao: str, p: Path, vi: str, tin: str = "") -> str:
    """Cất nội dung đang có trước khi bị ghi đè. Trả về mã bản cất, trống khi tệp quá lớn. Trong một lượt, Zero sửa một tệp nhiều lần thì chỉ cất bản trước lần đầu, trừ khi người vừa sửa xen vào."""
    ten, dau, co = _ten(bo_nao, p), moc(p), p.stat().st_size
    if co > TRAN_BAN:
        return ""
    cuoi = kho.mot(bo_nao, "SELECT ma, moc, tin FROM tep_ban WHERE duong=? ORDER BY rowid DESC LIMIT 1", ten)
    if cuoi and (cuoi["moc"] == dau or tin and cuoi["tin"] == tin and _vua_luu.get((bo_nao, ten), ("",))[0] != dau):
        return cuoi["ma"]
    ma = kho.ma_moi()
    shutil.copyfile(p, _rieng(bo_nao, "ban_cu") / ma)
    kho.them(bo_nao, "tep_ban", ma=ma, duong=ten, moc=dau, co=co, vi=vi, tin=tin, luc=kho.bay_gio())
    for x in kho.doc(bo_nao, """SELECT ma FROM (SELECT ma, row_number() OVER (PARTITION BY duong ORDER BY rowid DESC) n, sum(co) OVER (ORDER BY rowid DESC) tong FROM tep_ban)
            WHERE n>? OR tong>?""", SO_BAN, TRAN_CAC_BAN):
        _bo_ban(bo_nao, x["ma"])
    return ma


def _bo_ban(bo_nao: str, ma: str) -> None:
    kho.ghi(bo_nao, "DELETE FROM tep_ban WHERE ma=?", ma)
    (_rieng(bo_nao, "ban_cu") / ma).unlink(missing_ok=True)


def _giai(tho: bytes) -> tuple[str, str]:
    """Chữ của tệp, và bảng mã để lúc lưu ghi lại đúng như cũ."""
    for dau, ma in ((b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16"), (b"\xef\xbb\xbf", "utf-8-sig")):
        if tho.startswith(dau):
            return tho.decode(ma, "replace"), ma
    for ma in ("utf-8", "cp1258"):
        try:
            return tho.decode(ma), ma
        except UnicodeDecodeError:
            pass
    return tho.decode("latin-1"), "latin-1"


def doc_chu(p: Path) -> tuple[str, str]:
    return _giai(p.read_bytes())


def chu_ra_byte(chu: str, ma: str) -> bytes:
    try:
        return chu.encode(ma)
    except UnicodeEncodeError:  # bảng mã cũ không có chữ vừa gõ
        return chu.encode("utf-8")


def _la_chu(tho: bytes) -> bool:
    return b"\0" not in tho[:8000] or tho[:2] in (b"\xff\xfe", b"\xfe\xff")


def _dua(tu: Path, den: Path) -> bool:
    """Dời một tệp hay thư mục, đè tệp đang có. Trả về đúng khi chỉ là đổi tên. Bộ não mở từ thư mục có sẵn có thể nằm ở ổ khác: chép sang cạnh chỗ đến rồi mới đổi chỗ một nhát."""
    try:
        kho.doi_cho(tu, den)
        return True
    except OSError as e:
        if e.winerror != 17:
            raise
    cat, ben = (x.with_name(f"~${kho.ma_moi()}") for x in (tu, den))
    os.rename(tu, cat)  # có chương trình đang giữ thì hỏng ở đây, chưa đụng gì
    try:
        (shutil.copytree if cat.is_dir() else shutil.copy2)(cat, ben)
        kho.doi_cho(ben, den)
    except BaseException:
        os.rename(cat, tu)
        shutil.rmtree(ben, ignore_errors=True) if ben.is_dir() else ben.unlink(missing_ok=True)
        raise
    shutil.rmtree(cat, ignore_errors=True) if cat.is_dir() else cat.unlink()
    return False


def _dat(bo_nao: str, p: Path, tho: bytes) -> str:
    """Ghi ra chỗ tạm rồi đổi chỗ một nhát: tắt máy giữa chừng vẫn còn nguyên bản cũ."""
    tam = _rieng(bo_nao, "tam") / kho.ma_moi()
    try:
        tam.write_bytes(tho)
        dau = moc(tam)
        p.parent.mkdir(parents=True, exist_ok=True)
        return dau if _dua(tam, p) else moc(p)  # ổ khác có thể ghi giờ thô hơn
    finally:
        tam.unlink(missing_ok=True)
        ghi_chu.can_soat(bo_nao)


def ghi_tep(bo_nao: str, duong: str, chu: str, moc_cu: str | None = None, vi: str = "zero") -> str:
    """Ghi trọn một tệp chữ, giữ bản trước, trả về mốc mới. `moc_cu`: mốc của bản đã đọc, tệp đã khác thì không ghi mà ném `Lech`. `vi`: "nguoi" là người đang gõ trên trang, "zero" là phần còn lại."""
    with _sua(bo_nao):
        p = _duong_moi(bo_nao, duong) if not (co := luot.duong_tep(bo_nao, duong)).exists() else co
        if p.is_dir():
            raise Loi("Đây là thư mục, không phải tệp.")
        ten, nho, tho = _ten(bo_nao, p), (bo_nao, _ten(bo_nao, p)), None
        if p.exists():
            dau, tho = moc(p), p.read_bytes()
            cu, ma = _giai(tho)
            if moc_cu is not None and moc_cu != dau and cu.replace("\r\n", "\n") != chu.replace("\r\n", "\n"):
                raise Lech("Tệp này vừa được sửa ở nơi khác.", ma=409)
            tho_moi = _ma_hoa(chu, ma, "\r\n" in cu)
            if tho_moi == tho:
                return dau
            truoc = _vua_luu.get(nho)
            if vi == "nguoi" and moc_cu is not None and truoc and truoc[0] == dau and time.monotonic() - truoc[1] < GOP_LUU:
                luc = truoc[1]
            elif vi == "nguoi" and not tho:  # tệp vừa tạo còn trống
                luc = time.monotonic()
            else:
                _giu(bo_nao, p, vi)
                luc = time.monotonic()
        elif moc_cu:
            raise Lech(f"{Path(ten).name} vừa bị xoá, đổi tên hoặc chuyển đi.", ma=409)
        else:
            tho_moi, luc = chu.encode("utf-8"), time.monotonic()
        dau = _dat(bo_nao, p, tho_moi)
        if vi == "nguoi":
            _vua_luu[nho] = (dau, luc)
        return dau


def _ma_hoa(chu: str, ma: str, crlf: bool) -> bytes:
    return chu_ra_byte(re.sub(r"\r?\n", "\r\n" if crlf else "\n", chu), ma)


def _ve_ban(bo_nao: str, ma: str) -> dict:
    """Đưa một bản trước lên làm bản đang dùng. Bản đang dùng cũng được giữ, nên quay đi quay lại được."""
    b = _ban(bo_nao, ma)
    with _sua(bo_nao):
        p, tho = luot.duong_tep(bo_nao, b["duong"]), (_rieng(bo_nao, "ban_cu") / ma).read_bytes()  # đọc trước: cất thêm một bản có thể đẩy chính bản này ra khỏi trần
        truoc = _giu(bo_nao, p, "lay_lai") if p.is_file() else ""
        return {"duong": b["duong"], "moc": _dat(bo_nao, p, tho), "truoc": truoc}


def _ban(bo_nao: str, ma: str) -> dict:
    b = kho.mot(bo_nao, "SELECT * FROM tep_ban WHERE ma=?", ma)
    if not b or not (_rieng(bo_nao, "ban_cu") / b["ma"]).is_file():
        raise Loi("Bản này không còn nữa.", "Zero giữ 50 bản gần nhất của mỗi tệp.", 404)
    return b


# ---------- thùng rác, đổi chỗ ----------
def vao_thung_rac(bo_nao: str, duong: str) -> str:
    """Đưa tệp hay thư mục vào thùng rác, giữ 30 ngày. Trả về mã để lấy lại."""
    with _sua(bo_nao):
        p = _co(bo_nao, duong)
        ma, ten, thu_muc = kho.ma_moi(), _ten(bo_nao, p), p.is_dir()
        co = sum(e.stat().st_size for _, e in _moi_tep(p, het=True)) if thu_muc else p.stat().st_size
        cho = _rieng(bo_nao, "thung_rac") / ma
        cho.mkdir()
        try:
            _dua(p, cho / p.name)
        except OSError:
            cho.rmdir()
            raise
        kho.them(bo_nao, "tep_rac", ma=ma, duong=ten, thu_muc=int(thu_muc), co=co, luc=kho.bay_gio())
        ghi_chu.can_soat(bo_nao)
        return ma


def lay_lai(bo_nao: str, ma: str) -> str:
    """Trả về đường dẫn sau khi lấy lại, khác chỗ cũ khi chỗ đó đã có thứ trùng tên."""
    with _sua(bo_nao):
        r, cho = kho.mot(bo_nao, "SELECT * FROM tep_rac WHERE ma=?", ma), _rieng(bo_nao, "thung_rac") / re.sub(r"\W", "", ma)
        if not r or not cho.is_dir() or not (con := next(cho.iterdir(), None)):
            raise Loi("Món này không còn trong thùng rác.", ma=404)
        dich = _khong_trung(luot.duong_tep(bo_nao, r["duong"]))
        dich.parent.mkdir(parents=True, exist_ok=True)
        _dua(con, dich)
        cho.rmdir()
        kho.ghi(bo_nao, "DELETE FROM tep_rac WHERE ma=?", ma)
        ghi_chu.can_soat(bo_nao)
        return _ten(bo_nao, dich)


def _doi(bo_nao: str, p: Path, dich: Path) -> str:
    """Đổi tên hay chuyển chỗ, các bản trước đi theo."""
    if dich.exists() and not dich.samefile(p):
        raise Loi(f"Ở đó đã có {dich.name}.", "Đổi tên một trong hai rồi làm lại.", 409)
    if kho.cua_nha(dich) == "khoa":
        raise Loi(f"Tên {dich.name} dành cho phần của Zero.", "Đặt tên khác.")
    if dich != p and dich.is_relative_to(p):
        raise Loi("Không chuyển được thư mục vào trong chính nó.")
    cu = _ten(bo_nao, p)
    os.rename(p, dich)
    moi = dich.relative_to(_goc(bo_nao)).as_posix()
    kho.ghi(bo_nao, "UPDATE tep_ban SET duong=?||substr(duong, ?) WHERE duong=? OR substr(duong, 1, ?)=?", moi, len(cu) + 1, cu, len(cu) + 1, cu + "/")
    kho.ghi(bo_nao, "UPDATE tep_cho SET moi=?1 || substr(moi, ?2) WHERE moi=?3 OR substr(moi, 1, ?2)=?3 || '/'", moi, len(cu) + 1, cu)
    kho.ghi(bo_nao, "INSERT OR REPLACE INTO tep_cho(cu, moi, luc) VALUES(?,?,?)", cu, moi, kho.bay_gio())
    kho.ghi(bo_nao, "DELETE FROM tep_cho WHERE cu=moi")
    ghi_chu.can_soat(bo_nao)
    _chu("doi_tep", bo_nao, cu, moi)
    return moi


def zero_doi_cho(l: "luot.Luot", p: Path, dich: Path) -> None:
    """Zero xếp lại tệp trong lượt: thẻ nói đã xếp vào đâu, Hoàn tác là dời về."""
    with _sua(l.bo_nao):
        cu = _ten(l.bo_nao, p)
        dich.parent.mkdir(parents=True, exist_ok=True)
        moi = _doi(l.bo_nao, p, dich)
    if dich.is_file():
        _ke(l, moi, tu=cu, vao=thu_muc.ten_mang(_goc(l.bo_nao) / m) if (m := thu_muc.goc_viec(moi)) else "chỗ dùng chung cho mọi việc" if moi.startswith("_du-lieu/") else "")


def zero_da_tao(l: "luot.Luot", p: Path) -> None:
    """Tệp mới do một đoạn mã làm ra: lời gọi không nói tên tệp nên phải kể riêng, để có thẻ mở và tải."""
    _ke(l, _ten(l.bo_nao, p), moi=True)


def zero_xoa(l: "luot.Luot", p: Path) -> None:
    """Zero xoá trong lượt: vào thùng rác như người bấm xoá."""
    duong = _ten(l.bo_nao, p)
    _ke(l, duong, rac=vao_thung_rac(l.bo_nao, duong))


async def chay_nen() -> None:
    while True:
        await asyncio.sleep(20)  # nhường lúc vừa mở máy
        await asyncio.to_thread(don_rac)
        await asyncio.sleep(3600)


def don_rac() -> None:
    """Bỏ hẳn món quá hạn trong thùng rác, và cập nhật chỉ mục tìm."""
    han = (datetime.now().astimezone() - GIU_RAC).isoformat(timespec="seconds")
    for bo_nao in kho.moi_bo_nao():
        try:
            for r in kho.doc(bo_nao, "SELECT ma FROM tep_rac WHERE luc<?", han):
                shutil.rmtree(_rieng(bo_nao, "thung_rac") / r["ma"], ignore_errors=True)
                kho.ghi(bo_nao, "DELETE FROM tep_rac WHERE ma=?", r["ma"])
            for t in _rieng(bo_nao, "tam").iterdir():  # phần tải lên dở lúc tắt máy
                if time.time() - t.stat().st_mtime > 86400:
                    t.unlink()
            _tim_chu(bo_nao, [])  # đọc sẵn tệp mới, để lần tìm đầu của người dùng không phải đợi
        except Exception:
            nhat_ky.log.exception("Không dọn được tệp của %s", bo_nao)


# ---------- duyệt, mở ----------
def _moi_tep(goc: Path, het: bool = False, thu_muc: bool | None = False) -> Iterator[tuple[str, os.DirEntry]]:
    """Mọi tệp nằm dưới `goc`, kèm đường dẫn tính từ đó. `thu_muc`: True thì mọi thư mục, None thì cả hai. `het`: kể cả thư mục của chương trình."""
    cho, trong_nha = [("", goc)], goc.is_relative_to(kho.goc / "tro-ly")
    while cho:
        truoc, p = cho.pop()
        with suppress(OSError), os.scandir(p) as ds:  # thư mục vừa bị xoá, hay không được phép vào
            for e in ds:
                if not het and trong_nha and kho.cua_nha(Path(e.path)):
                    continue
                if e.is_dir(follow_symlinks=False):
                    if (het or e.name not in kho.BO_QUA) and not e.is_junction():  # lối tắt có thể dẫn ra ngoài bộ não
                        cho.append((f"{truoc}{e.name}/", e.path))
                        if thu_muc is not False:
                            yield truoc + e.name, e
                elif not thu_muc and not e.is_symlink() and (het or not _AN.match(e.name)):
                    yield truoc + e.name, e


@router.get("/api/tep/mo")
def mo(duong: str = "", b: str = Depends(bo)):
    """Một thư mục thì trả danh sách bên trong, một tệp thì trả loại và chữ của nó."""
    p = _co(b, duong, goc=True)
    ra = {"duong": _ten(b, p), "ten": p.name if _ten(b, p) else ""}
    if p.is_dir():
        with os.scandir(p) as ds:
            muc = [[e.name, e.is_dir(follow_symlinks=False), (s := e.stat(follow_symlinks=False)).st_size, s.st_mtime] for e in ds if not _AN.match(e.name) and not kho.cua_nha(Path(e.path))]
        return JSONResponse(ra | {"kieu": "thu_muc", "muc": muc})  # trả thẳng: FastAPI soi lại từng dòng của 5.000 tệp mất 80 ms
    return mo_tep(p, ra["duong"]) | {"ban": kho.mot(b, "SELECT count(*) n FROM tep_ban WHERE duong=?", ra["duong"])["n"]}


def mo_tep(p: Path, duong: str) -> dict:
    """Loại, cỡ, mốc và chữ của một tệp. Trang chia sẻ cũng vẽ từ đây."""
    s, kieu = p.stat(), KIEU.get(p.suffix.lower(), "")
    ra = {"duong": duong, "ten": p.name, "co": s.st_size, "luc": s.st_mtime, "moc": moc(p), "kieu": kieu}
    if kieu in CO_CHU:
        with open(p, "rb") as f:
            tho = f.read(TRAN_CHU + 1)
        if _la_chu(tho) and not (kieu == "bang" and p.suffix.lower().startswith(".xls")):
            cat = len(tho) > TRAN_CHU
            ra |= {"kieu": kieu or "chu", "chu": _giai(tho[:TRAN_CHU].rsplit(b"\n", 1)[0] if cat else tho)[0].replace("\r\n", "\n"), "cat": cat}
    return ra | {"kieu": ra["kieu"] or "khac"}


@router.get("/api/tep/moc")
def xem_moc(duong: str, b: str = Depends(bo)):
    p = luot.duong_tep(b, duong)
    return {"moc": moc(p) if p.is_file() else None}


@router.get("/api/tep/bang")
def xem_bang(duong: str, trang: str = "", tu: int = 1, b: str = Depends(bo)):
    p = _co(b, duong)
    return xem_vp.bang(p, moc(p), trang, max(tu, 1))


@router.get("/api/tep/word")
def xem_word(duong: str, b: str = Depends(bo)):
    return xem_vp.word(_co(b, duong))


@router.get("/api/tep/slide")
def xem_slide(duong: str, b: str = Depends(bo)):
    return xem_vp.slide(_co(b, duong))


@router.get("/api/tep/trong")
def anh_trong(duong: str, ten: str, b: str = Depends(bo)):
    return doc_anh_trong(_co(b, duong), ten)


def doc_anh_trong(p: Path, ten: str) -> Response:
    """Một ảnh nằm trong tệp Word, PowerPoint."""
    if not re.fullmatch(r"(?:word|ppt)/media/[^/\\]+", ten):
        raise Loi("Không có ảnh này.", ma=404)
    try:
        with zipfile.ZipFile(p) as z:
            tho = z.read(ten)
    except (KeyError, zipfile.BadZipFile):
        raise Loi("Không có ảnh này.", ma=404) from None
    return Response(tho, media_type=mimetypes.guess_type(ten)[0] or "application/octet-stream", headers={"Content-Security-Policy": "sandbox", "Cache-Control": "private, max-age=600"})


# ---------- tạo, sửa, chuyển, xoá ----------
@router.post("/api/tep/tao")
def tao(duong: str = can(), thu_muc: bool = Body(False, embed=True), b: str = Depends(bo)):
    with _sua(b):
        p = _duong_moi(b, duong)
        if p.exists():
            raise Loi(f"Đã có {p.name} ở đây.", "Đặt tên khác.", 409)
        if thu_muc:
            p.mkdir(parents=True)
        else:
            _dat(b, p, b"")
        return {"duong": _ten(b, p)}


def _chan_ve_chung(b: str, duong: str, chu: str) -> None:
    """Trang vừa sang bộ não riêng: bản cũ còn mở ở máy người khác mà lưu lại thì chuyện riêng về đúng chỗ ai cũng đọc được."""
    x = kho.mot(b, "SELECT * FROM tep_doi_rieng WHERE duong=?", duong)
    if x and kiem_khach.chuyen_kin(chu) and (not (_goc(b) / duong).is_file() or set(json.loads(x["dong"])) & dau_dong(chu)):
        ai_ = (kho.mot("", "SELECT ten FROM nguoi WHERE ma=?", x["nguoi"]) or {"ten": "Chủ"})["ten"]
        raise Loi(f"{ai_} vừa để {Path(duong).stem} sang bộ não riêng vì có chuyện riêng, nên Zero không lưu bản này lại chỗ chung.", "Phần đang viết vẫn còn ở đây. Chép đoạn cần giữ sang một ghi chú khác, bỏ phần riêng ra.", 409)


def dau_dong(chu: str) -> set[str]:
    return {ghi_chu.bam_chu(c)[:12] for d in chu.split("\n") if len((c := ghi_chu.chi_chu(d)).split()) > 2}


@router.put("/api/tep/chu")
def luu_chu(duong: str = can(), chu: str = can(), moc_cu: str | None = Body(None, embed=True, alias="moc"), n: dict = Depends(ai), b: str = Depends(bo)):
    """`moc` trống là cứ ghi: người đã chọn giữ bản của mình."""
    try:
        p = luot.duong_tep(b, duong)
        if moc_cu is None:
            _chan_ve_chung(b, _ten(b, p), chu)
        if time.monotonic() - _vua_luu.get((b, _ten(b, p)), ("", -GOP_LUU))[1] >= GOP_LUU:  # tự lưu liên tục thì chỉ chụp ở lần đầu
            _chup(b, "sửa tệp trên trang")
        dau = ghi_tep(b, duong, chu, moc_cu, "nguoi")
        return {"moc": dau}
    except Lech as e:
        p = luot.duong_tep(b, duong)
        kia = {"moc": moc(p), "chu": _giai(p.read_bytes())[0].replace("\r\n", "\n")} if p.is_file() else {"moc": None, "chu": None}
        return JSONResponse({"loi": e.loi, "cach_sua": None, "kia": kia}, 409)


@router.post("/api/tep/doi-ten")
def doi_ten(duong: str = can(), ten: str = can(), b: str = Depends(bo)):
    """Gõ tên mà quên đuôi thì giữ đuôi cũ. Ghi chú thì lúc nào cũng giữ `.md`, và liên kết tới nó đổi theo."""
    _chup(b, "đổi tên trên trang")
    with _sua(b):
        p, ten = _co(b, duong), _ten_moi(ten)
        md = p.is_file() and p.suffix.lower() == ".md"
        if md and not ten.lower().endswith(".md") or p.is_file() and not md and not Path(ten).suffix:
            ten += p.suffix
        return _doi_ghi_chu(b, p, p.with_name(ten)) if md else {"duong": _doi(b, p, p.with_name(ten))}


def _doi_ghi_chu(bo_nao: str, p: Path, dich: Path) -> dict:
    """Đổi tên một ghi chú, sửa theo dòng tiêu đề trùng tên cũ và mọi liên kết tới nó. `o`: các ghi chú đã sửa liên kết, `sot`: những ghi chú máy chưa cho ghi."""
    cu = _ten(bo_nao, p)
    if str(dich) == str(p):
        return {"duong": cu, "lien_ket": 0, "o": [], "sot": []}
    ghi_chu.dong_bo(bo_nao, True)
    khoa, nguon = ghi_chu.noi_toi(bo_nao, cu)
    moi = _doi(bo_nao, p, dich)
    ghi_chu.dong_bo(bo_nao, True)
    ten = dich.stem if (ghi_chu.tim_trang(bo_nao, dich.stem) or {}).get("duong") == moi else moi[:-3]  # nơi khác đã có ghi chú trùng tên: nối bằng đường dẫn cho khỏi nhầm
    tong, o, sot = 0, [], []
    for d in dict.fromkeys([moi, *(moi if d == cu else d for d in nguon)]):
        cha = posixpath.dirname(d)

        def md(den: str) -> str:
            that = unquote(den)
            return moi if that == cu else posixpath.relpath(moi, cha or ".") if posixpath.normpath(posixpath.join(cha, that)) == cu else ""
        try:
            chu = _giai((_goc(bo_nao) / d).read_bytes())[0].replace("\r\n", "\n")
            chu_moi, so = ghi_chu.doi_noi(chu, lambda t: ten if ghi_chu.khoa_ten(t) in khoa else "", md)
            if d == moi:
                dau = len(chu_moi) - len(ghi_chu.tach_dau(chu_moi)[1])
                chu_moi = chu_moi[:dau] + re.sub(r"\A(\s*# )(.+)", lambda m: m[1] + dich.stem if ghi_chu.khoa_ten(m[2]) == ghi_chu.khoa_ten(p.stem) else m[0], chu_moi[dau:])
            if chu_moi != chu:
                ghi_tep(bo_nao, d, chu_moi, vi="doi_ten")
        except (Loi, OSError):
            sot.append(Path(d).stem)
            continue
        if so:
            tong += so
            o.append(Path(d).stem)
    return {"duong": moi, "lien_ket": tong, "o": o, "sot": sot}


@router.post("/api/tep/chuyen")
def chuyen(duong: list[str] = can(), toi: str = can(), b: str = Depends(bo)):
    _chup(b, "chuyển chỗ trên trang")
    with _sua(b):
        dich = luot.duong_tep(b, toi)
        if dich.name in ("_du-lieu", "_du-an") and dich.parent.is_dir() and thu_muc.cua_bo_nao(b):
            dich.mkdir(exist_ok=True)  # mảng việc chưa có tệp nào
        dich = _co(b, toi, goc=True)
        if not dich.is_dir():
            raise Loi("Chỗ chuyển tới không phải thư mục.")
        ds = [_co(b, d) for d in duong]
        for p in ds:  # xem trước cả loạt, để không chuyển được một nửa
            if (dich / p.name).exists() and p.parent != dich:
                raise Loi(f"Ở đó đã có {p.name}.", "Đổi tên một trong hai rồi làm lại.", 409)
        return {"duong": [_doi(b, p, dich / p.name) for p in ds]}


@router.post("/api/tep/ve-cho")
def ve_cho(duong: str = can(), ve: str = can(), b: str = Depends(bo)):
    with _sua(b):
        p, dich = _co(b, duong), luot.duong_tep(b, ve)
        dich.parent.mkdir(parents=True, exist_ok=True)
        return {"duong": _doi(b, p, dich)}


def _chup(b: str, vi: str) -> None:
    """Tài liệu nằm trong thư mục trợ lý thì harness chụp lại trước khi người đổi trên trang."""
    if nha := thu_muc.cua_bo_nao(b):
        chu_nha.cua(nha).chup(vi)


@router.post("/api/tep/xoa")
def xoa(duong: list[str] = can(), b: str = Depends(bo)):
    _chup(b, "xoá trên trang")
    return {"ma": [vao_thung_rac(b, d) for d in duong]}


@router.get("/api/tep/rac")
def ds_rac(b: str = Depends(bo)):
    ds = kho.doc(b, "SELECT ma, duong, thu_muc, co, luc FROM tep_rac ORDER BY rowid DESC")
    for r in ds:  # cả một mảng việc: gọi bằng tên người đặt, không phải tên thư mục
        p = _rieng(b, "thung_rac") / r["ma"] / Path(r["duong"]).name
        r["ten"] = thu_muc.ten_mang(p) if r["thu_muc"] and (p / "QUY-DINH.md").is_file() else ""
    return ds


def _cac_mat(b: str) -> list[dict]:
    """Tệp bị xoá ngoài Zero, như bằng Explorer. Xoá, dời trong Zero thì đã có thùng rác và `tep_cho`."""
    if not (nha := thu_muc.cua_bo_nao(b)):
        return []
    gio = datetime.fromisoformat
    trong_zero = [(h["duong"], gio(h["luc"])) for h in kho.doc(b, "SELECT duong, luc FROM tep_rac UNION ALL SELECT cu, luc FROM tep_cho")]
    co_y = [(h["duong"], gio(h["luc"])) for h in kho.doc(b, "SELECT duong, luc FROM tep_co_y")]
    trong = lambda d, cha: d == cha or d.startswith(cha + "/")  # noqa: E731

    def tinh(x: dict) -> bool:
        ten, con = Path(x["duong"]).name, gio(x["con_luc"] or x["luc"])
        return (ten.upper() == "QUY-DINH.MD" or kho.cua_nha(nha / "cong-viec" / x["duong"]) != "khoa") and not _AN.match(ten) and ten[0] != "~" and not ten.lower().endswith(".tmp") \
            and not any(trong(x["duong"], d) and con <= luc + timedelta(seconds=1) for d, luc in trong_zero) and not any(trong(x["duong"], d) and gio(x["luc"]) <= luc for d, luc in co_y)  # còn thấy nó sau lần xoá trong Zero: đã tạo lại rồi mới mất
    ra, lan_mat = [x for x in chu_nha.cua(nha).da_mat() if tinh(x)], {}  # mới trước
    for x in ra:  # `mang`: tệp này mất cùng lúc với cả mảng việc. Thứ đã bỏ từ trước thì vẫn là tệp lẻ
        dau = thu_muc.goc_viec(x["duong"])
        x["mang"] = dau if dau and not (nha / "cong-viec" / dau).exists() else ""
        lan_mat.setdefault(x["mang"], x["lan"])
    return [x | {"mang": x["mang"] if x["lan"] == lan_mat[x["mang"]] else ""} for x in ra]


@router.get("/api/tep/mat")
def ds_mat(b: str = Depends(bo)):
    """[{duong, ten, so, luc, mang}] thứ đã mất ngoài Zero mà còn lấy lại được. Mất cả một mảng việc thì kể một dòng, `mang` là đúng."""
    if not (nha := thu_muc.cua_bo_nao(b)):
        return []
    c, ra = chu_nha.cua(nha), {}
    c.chup("xem tệp bị mất")
    for x in _cac_mat(b):
        mang = x["mang"]
        o = ra.setdefault(mang or x["duong"], {"duong": mang or x["duong"], "ten": "", "so": 0, "luc": x["luc"], "mang": bool(mang)})
        o["so"] += 1
        if mang and x["duong"] == f"{mang}/QUY-DINH.md":
            o["ten"] = next((d.strip("# ") for d in _giai(c.doc_theo_dau([x["dau"]]).get(x["dau"], b""))[0].splitlines() if d.startswith("#")), "")
    return sorted(ra.values(), key=lambda o: (not o["mang"], o["duong"]))[:200]


@router.post("/api/tep/mat/lay-lai")
def lay_lai_mat(duong: str = can(), b: str = Depends(bo)):
    if not (nha := thu_muc.cua_bo_nao(b)):
        raise Loi("Không có gì để lấy lại.", ma=404)
    c, so = chu_nha.cua(nha), 0
    with _sua(b):
        ds = [x for x in _cac_mat(b) if duong in (x["duong"], x["mang"])]
        tho = c.doc_theo_dau([x["dau"] for x in ds])
        for x in ds:
            p = kho.that(nha / "cong-viec" / x["duong"])
            if x["dau"] in tho and not p.exists() and p.is_relative_to(kho.that(nha / "cong-viec")):
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(tho[x["dau"]])
                so += 1
        ghi_chu.can_soat(b)
    if not so:
        raise Loi("Món này không còn lấy lại được, hoặc đã có lại rồi.", "Tải lại trang.", 404)
    return {"so": so}


@router.post("/api/tep/mat/bo")
def bo_mat(duong: str = can(), b: str = Depends(bo)):
    """Người dùng cố ý xoá: thôi nhắc. Mất lần nữa sau này thì vẫn nhắc."""
    kho.ghi(b, "INSERT OR REPLACE INTO tep_co_y(duong, luc) VALUES(?,?)", duong, kho.bay_gio())
    return {}


@router.post("/api/tep/lay-lai")
def lay_lai_tep(ma: list[str] = can(), b: str = Depends(bo)):
    return {"duong": [lay_lai(b, m) for m in ma]}


@router.get("/api/tep/ban")
def ds_ban(duong: str, b: str = Depends(bo)):
    p = luot.duong_tep(b, duong)
    ds = kho.doc(b, "SELECT ma, co, vi, luc FROM tep_ban WHERE duong=? ORDER BY rowid DESC", _ten(b, p))
    if not (nha := thu_muc.cua_bo_nao(b)):
        return ds
    da = {_dau_git(x) for x in [p, *(_rieng(b, "ban_cu") / h["ma"] for h in ds)] if x.is_file()}  # bản đang dùng, và bản đã kể ở trên
    for h in chu_nha.cua(nha).cac_ban(_cho_cu(b, _ten(b, p))):
        if h["dau"] not in da:
            da.add(h["dau"])
            ds.append({"ma": h["ma"], "co": None, "vi": "harness", "luc": h["luc"]})
    return sorted(ds, key=lambda h: datetime.fromisoformat(h["luc"]), reverse=True)


def _dau_git(p: Path) -> str:
    try:
        tho = p.read_bytes()
    except OSError:  # chương trình khác đang giữ
        return ""
    return hashlib.sha1(b"blob %d\0" % len(tho) + tho).hexdigest()


def _cho_cu(b: str, duong: str) -> list[str]:
    """Chỗ đang nằm, rồi những chỗ tệp này từng nằm."""
    return [duong, *(h["d"] for h in kho.doc(b, "SELECT cu || substr(?1, length(moi) + 1) d FROM tep_cho WHERE moi=?1 OR substr(?1, 1, length(moi) + 1)=moi || '/'", duong))]


def _tho_ban(b: str, ma: str, duong: str) -> bytes:
    if ma.startswith("git-"):
        nha = thu_muc.cua_bo_nao(b)
        if (tho := nha and chu_nha.cua(nha).doc_ban(ma, _cho_cu(b, _ten(b, luot.duong_tep(b, duong))))) is None:
            raise Loi("Bản này không còn nữa.", ma=404)
        return tho
    _ban(b, ma)
    return (_rieng(b, "ban_cu") / ma).read_bytes()


@router.post("/api/tep/ban")
def cat_ban(duong: str = can(), chu: str = can(), b: str = Depends(bo)):
    """Người chọn lấy bản ở nơi khác: phần mình đang gõ vẫn được cất thành một bản."""
    p, ma = luot.duong_tep(b, duong), kho.ma_moi()
    _chan_ve_chung(b, _ten(b, p), chu)
    with _sua(b):
        tho = chu.encode("utf-8")
        (_rieng(b, "ban_cu") / ma).write_bytes(tho)
        kho.them(b, "tep_ban", ma=ma, duong=_ten(b, p), moc=ma, co=len(tho), vi="cua_toi", luc=kho.bay_gio())
    return {"ma": ma}


@router.get("/api/tep/ban/{ma}")
def xem_ban(ma: str, duong: str = "", b: str = Depends(bo)):
    """Chữ của một bản trước, `chu` trống là tệp không phải chữ. `duong`: bản trong kho của harness thì phải nói của tệp nào."""
    tho = _tho_ban(b, ma, duong)
    return {"chu": _giai(tho[:TRAN_CHU])[0].replace("\r\n", "\n") if _la_chu(tho) else None}


@router.post("/api/tep/ban/{ma}/lay-lai")
def ve_ban(ma: str, duong: str = Body("", embed=True), b: str = Depends(bo)):
    _chup(b, "lấy lại bản cũ trên trang")
    if not ma.startswith("git-"):
        return _ve_ban(b, ma)
    tho = _tho_ban(b, ma, duong)
    with _sua(b):
        p = luot.duong_tep(b, duong)
        truoc = _giu(b, p, "lay_lai") if p.is_file() else ""
        return {"duong": _ten(b, p), "moc": _dat(b, p, tho), "truoc": truoc}


# ---------- tải lên, tải về ----------
@router.post("/api/tep/co-chua")
def co_chua(duong: list[str] = can(), b: str = Depends(bo)):
    return [d for d in duong if _cho_len(b, d).is_file()]


def _cho_len(bo_nao: str, duong: str) -> Path:
    """Tên tệp từ máy khác có thể có dấu, hay là chữ mà Windows để riêng: đổi thành gạch dưới."""
    phan = [re.sub(r'[<>:"\\|?*\x00-\x1f]', "_", x).strip().rstrip(". ") or "_" for x in duong.strip("/").split("/")]
    return _duong_moi(bo_nao, "/".join("_" + x if _CAM.search(x) else x for x in phan))


@router.put("/api/tep/len")
async def tai_len(yc: Request, duong: str, thay: bool = False, luc: float = 0, b: str = Depends(bo)):
    """Thân là chính tệp, ghi dần ra đĩa nên tệp lớn không chiếm bộ nhớ. Trùng tên thì `thay` (bản cũ được giữ), không thì thêm số vào tên. `luc` là giờ sửa của tệp ở máy gửi, giữ nguyên để ghi chú cũ không thành mới."""
    dich, tam, gom = _cho_len(b, duong), _rieng(b, "tam") / kho.ma_moi(), bytearray()

    def xong() -> str:
        if thay:
            _chup(b, "tải bản mới lên trang")
        with _sua(b):
            p = dich
            if p.is_file() and thay:
                _giu(b, p, "tai_len")
            else:
                p = _khong_trung(p)
            p.parent.mkdir(parents=True, exist_ok=True)
            if 0 < luc < time.time():
                os.utime(tam, (luc, luc))
            _dua(tam, p)
            ghi_chu.can_soat(b)
            return _ten(b, p)
    try:
        with open(tam, "wb") as f:
            async for khuc in yc.stream():
                gom += khuc
                if len(gom) >= 1 << 20:
                    await asyncio.to_thread(f.write, bytes(gom))
                    gom.clear()
            f.write(gom)
        return {"duong": await asyncio.to_thread(xong)}
    except ClientDisconnect:  # người dùng bấm Dừng hoặc đóng trang
        raise Loi("Đã dừng tải lên.") from None
    finally:
        tam.unlink(missing_ok=True)


def _nen(ds: list[Path]) -> Iterator[bytes]:
    ong = _Ong()
    with zipfile.ZipFile(ong, "w") as z:
        for p in ds:
            for ten, tep in [(f"{p.name}/{t}", Path(e.path)) for t, e in _moi_tep(p, het=True)] if p.is_dir() else [(p.name, p)]:
                tin = zipfile.ZipInfo.from_file(tep, ten, strict_timestamps=False)
                tin.compress_type = zipfile.ZIP_STORED if KIEU.get(tep.suffix.lower()) in ("anh", "video", "am_thanh", "word", "slide") else zipfile.ZIP_DEFLATED
                with open(tep, "rb") as f, z.open(tin, "w") as ra:
                    while khuc := f.read(1 << 20):
                        ra.write(khuc)
                        yield ong.lay()
    yield ong.lay()


@router.get("/api/tep/tai")
def tai_ve(duong: list[str] = Query(), b: str = Depends(bo)):
    ds = [_co(b, d, goc=True) for d in duong]
    if len(ds) == 1 and ds[0].is_file():
        return FileResponse(ds[0], filename=ds[0].name)
    ten = (ds[0].name if len(ds) == 1 and _ten(b, ds[0]) else "Tệp Zero") + ".zip"
    return StreamingResponse(_nen(ds), media_type="application/zip", headers={"Content-Disposition": f"attachment; filename*=utf-8''{quote(ten)}"})


# ---------- tìm ----------
@router.get("/api/tep/thu-muc")
def ds_thu_muc(b: str = Depends(bo)):
    return sorted((t for t, _ in _moi_tep(_goc(b), thu_muc=True)), key=kho.bo_dau)


@router.get("/api/tep/gan-day")
def gan_day(b: str = Depends(bo)):
    """Năm tệp mới sửa nhất ở mọi thư mục, trừ ghi chú Wiki: người dùng nhớ vừa làm gì, không nhớ nó nằm đâu."""
    ds = sorted(((e.stat().st_mtime, ten, e.stat().st_size) for ten, e in _moi_tep(_goc(b), thu_muc=False) if not ten.lower().endswith(".md")), reverse=True)[:5]
    return [{"duong": ten, "thu_muc": False, "co": co, "luc": luc} for luc, ten, co in ds]


@router.get("/api/tep/tim")
def tim(q: str, trong: str = "ten", b: str = Depends(bo)):
    """`ten`: mọi từ đều có trong đường dẫn, từ nằm ngay ở tên thì lên trước. `chu`: mọi từ đều có trong nội dung, kể cả Excel, Word, PowerPoint, PDF."""
    tu = kho.bo_dau(q).split()
    if not tu:
        return {"thay": [], "con": 0}
    if trong == "chu":
        ds = _tim_chu(b, tu)
    else:
        ds = [(0 if all(x in kho.bo_dau(e.name) for x in tu) else 1, ten, e) for thu_muc in (True, False) for ten, e in _moi_tep(_goc(b), thu_muc=thu_muc) if all(x in kho.bo_dau(ten) for x in tu)]
        ds = [{"duong": ten, "thu_muc": e.is_dir(), "co": e.stat().st_size, "luc": e.stat().st_mtime} for _, ten, e in sorted(ds, key=lambda x: (x[0], len(x[1])))]
    return {"thay": ds[:200], "con": max(len(ds) - 200, 0)}


@router.get("/api/tep/loai")
def theo_loai(loai: str = "", b: str = Depends(bo)):
    """Số tệp mỗi loại trong mọi thư mục. Có `loai` thì kèm mọi thứ thuộc loại đó, mỗi dòng như `mo` trả về và thêm đường dẫn; `thu_muc` là các thư mục."""
    dem, muc = dict.fromkeys((*LOAI.values(), "khac", "thu_muc"), 0), []
    for ten, e in _moi_tep(_goc(b), thu_muc=None):
        thu_muc = e.is_dir(follow_symlinks=False)
        k = "thu_muc" if thu_muc else LOAI.get(Path(e.name).suffix.lower(), "khac")
        dem[k] += 1
        if k == loai:
            with suppress(OSError):  # tệp vừa bị xoá
                muc.append([e.name, thu_muc, (s := e.stat()).st_size, s.st_mtime, ten])
    return JSONResponse({"dem": dem, "tong": sum(dem.values()) - dem["thu_muc"], "rac": kho.mot(b, "SELECT count(*) n FROM tep_rac")["n"], "muc": muc})


_khoa_tim = threading.Lock()
_TRONG_OFFICE = {".docx": r"word/document\.xml", ".pptx": r"ppt/slides/slide\d+\.xml", **dict.fromkeys((".xlsx", ".xlsm"), r"xl/(?:sharedStrings|worksheets/sheet\d+)\.xml")}


@contextmanager
def _chi_muc(bo_nao: str) -> Iterator[sqlite3.Connection]:
    """Chỉ mục nằm ở tệp riêng, mất thì tự dựng lại. Mỗi lần tìm chỉ đọc lại tệp vừa đổi."""
    with _khoa_tim, closing(sqlite3.connect(kho.goc / "bo_nao" / bo_nao / "tim.db", timeout=15)) as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("CREATE TABLE IF NOT EXISTS chu(duong TEXT PRIMARY KEY, moc TEXT NOT NULL, luc REAL NOT NULL, chu TEXT NOT NULL, tim TEXT NOT NULL)")
        _cap_nhat(con, bo_nao)
        yield con


def co_chu(bo_nao: str, chu: str) -> list[dict]:
    """Các tệp có đúng chữ này, mới trước."""
    with _chi_muc(bo_nao) as con:
        return [{"duong": d} for (d,) in con.execute("SELECT duong FROM chu WHERE instr(tim, ?)>0 ORDER BY luc DESC LIMIT 1", (kho.bo_dau(chu),))]


def _tim_chu(bo_nao: str, tu: list[str]) -> list[dict]:
    with _chi_muc(bo_nao) as con:
        dong = con.execute(f"SELECT duong, luc, chu, instr(tim, ?) FROM chu WHERE {' AND '.join(['instr(tim, ?)>0'] * len(tu)) or '0'} ORDER BY luc DESC", (tu[0] if tu else "", *tu)).fetchall()
    goc, bang = _goc(bo_nao), [d for d, *_ in dong if d.lower().endswith((".xlsx", ".xlsm"))][:12]  # đọc tới dòng thì chậm hơn, nên chỉ làm cho các tệp hiện đầu
    with ThreadPoolExecutor(4) as nhom:
        theo_dong = dict(zip(bang, nhom.map(lambda d: _dong_bang(goc / d, tu), bang)))
    return [{"duong": d, "thu_muc": False, "luc": luc, "doan": theo_dong.get(d) or _trich(chu, o - 1, d.lower().endswith((".csv", ".tsv")))} for d, luc, chu, o in dong]


def _trich(chu: str, o: int, ca_dong: bool) -> str:
    """Đoạn quanh chỗ khớp, không cắt giữa chữ. Bảng dạng chữ thì đúng dòng có chỗ khớp."""
    if ca_dong:
        a, so = chu.rfind("\n", 0, o) + 1, chu.count("\n", 0, o) + 1
        return f"Dòng {so}: " + ", ".join(x.strip() for x in re.split(r"[,;\t]", chu[a:a + 300].split("\n")[0]) if x.strip())
    a, z = max(o - 40, 0), min(o + 120, len(chu))
    while a > 0 and not chu[a - 1].isspace() and o - a < 80:
        a -= 1
    while z < len(chu) and not chu[z].isspace() and z - o < 160:
        z += 1
    return ("… " if a else "") + " ".join(chu[a:z].split()) + (" …" if z < len(chu) else "")


def _dong_bang(p: Path, tu: list[str]) -> str:
    """Excel: trang tính và dòng đầu tiên có đủ các chữ đang tìm. Trống là không dòng nào có đủ, hoặc tệp lớn nên không mở: khi đó dùng đoạn trích thường."""
    try:
        st = p.stat()
        cac = _cac_dong(p, st.st_mtime_ns) if st.st_size <= 200_000 else ()
    except Exception:  # tệp hỏng kiểu nào openpyxl cũng ném một thứ khác nhau
        nhat_ky.log.debug("Không đọc được các dòng trong %s", p.name, exc_info=True)
        return ""
    return next((f"Trang {trang}, dòng {so}: {chu[:300]}" for trang, so, chu, gon in cac if all(t in gon for t in tu)), "")


@lru_cache(64)  # gõ thêm một chữ là tìm lại, không mở lại từng tệp
def _cac_dong(p: Path, _moc: int) -> list[tuple[str, int, str, str]]:
    ra = []
    with closing(openpyxl.load_workbook(p, read_only=True, data_only=True)) as wb:
        for ws in wb.worksheets:
            for so, hang in enumerate(ws.iter_rows(max_row=5000), 1):
                if chu := ", ".join(c for o in hang if o.value is not None and (c := doc_vp.chu_gia(o.value, o.number_format).strip())):
                    ra.append((ws.title, so, chu, kho.bo_dau(chu)))
    return ra


def tim_doan(bo_nao: str, tu: list[str], so: int = 12) -> tuple[list[dict], int]:
    """Tệp có từ một nửa số từ trở lên ở tên hay nội dung, khớp nhiều đứng trước, kèm đoạn dày từ nhất và số trang nếu là PDF. Trả thêm số tệp khớp còn lại."""
    ten = {t: e for t, e in _moi_tep(_goc(bo_nao))}
    khop = lambda chu: sum(t in chu for t in tu)
    can_ = (len(tu) + 1) // 2
    with _chi_muc(bo_nao) as con:
        dem = " + ".join(["(instr(tim, ?)>0)"] * len(tu))
        trong = dict(con.execute(f"SELECT duong, {dem} n FROM chu WHERE n>0", tu))
        ds = [(max(trong.get(t, 0), khop(kho.bo_dau(t))), trong.get(t, 0), e.stat().st_mtime, t) for t, e in ten.items()]
        ds = sorted((d for d in ds if d[0] >= can_), key=lambda d: (-d[0], -d[1], -d[2]))
        ra = []
        for diem, co, luc, t in ds[:so]:
            chu, gon = con.execute("SELECT chu, tim FROM chu WHERE duong=?", (t,)).fetchone() if co else ("", "")
            cho = max((m.start() for x in tu for m in islice(re.finditer(re.escape(x), gon), 300)), key=lambda i: khop(gon[i:i + 500]), default=0)
            o = max(cho - 80, 0)
            ra.append({"duong": t, "khop": diem, "luc": luc, "trang": chu.count("\f", 0, cho) + 1 if t.lower().endswith(".pdf") and co else 0, "doan": " ".join(chu[o:o + 600].split())})
    return ra, max(len(ds) - so, 0)


CONG_CU = [mt.Tool(name="tim_trong_tep", description=(
    "Tìm trong nội dung mọi tệp của thư mục làm việc cùng lúc, cả Word, Excel, PowerPoint, PDF. Dùng khi chưa biết điều cần tìm nằm ở tệp nào, thay cho mở từng tệp; Grep không đọc được tệp văn phòng và PDF. "
    "Trả về tên tệp, trang, đoạn khớp. Đoạn chỉ là trích ngắn: cần số liệu hay điều khoản chính xác thì mở tệp ra đọc. PDF chỉ có ảnh chụp thì không tìm được chữ bên trong."),
    inputSchema={"type": "object", "required": ["tu_khoa"], "properties": {"tu_khoa": {"type": "string", "description": "Hai tới sáu từ chính, không cần dấu. Không thấy thì thử cách nói khác."}}})]
NHAN = {"tim_trong_tep": ("Tìm trong các tệp", "tu_khoa")}


def goi(l: "luot.Luot", ten: str, a: dict) -> str:
    tu = list(dict.fromkeys(re.findall(r"\w+", kho.bo_dau(a["tu_khoa"]))))[:12]
    if not tu:
        return "Cần vài từ khoá."
    ds, con = tim_doan(l.bo_nao, tu)
    return ("\n\n".join(f"[{d['duong']}{', trang ' + str(d['trang']) if d['trang'] else ''}, sửa {datetime.fromtimestamp(d['luc']):%d/%m/%Y}]" + (f" {d['doan']}" if d["doan"] else " (khớp ở tên tệp)") for d in ds)
            + (f"\n\nCòn {con} tệp khớp ít hơn hoặc cũ hơn." if con else "")) or "Không tệp nào có các từ này. Thử từ khác, ít từ hơn."


def _cap_nhat(con: sqlite3.Connection, bo_nao: str) -> None:
    cu, moi = dict(con.execute("SELECT duong, moc FROM chu")), {}
    for ten, e in _moi_tep(_goc(bo_nao)):
        if KIEU.get(Path(ten).suffix.lower()) in (None, "md", "html", "bang", "word", "slide", "pdf") and (s := e.stat()).st_size <= (200_000_000 if ten.lower().endswith(".pdf") else 20_000_000) and not kho.chua_tai_ve(s):  # tệp OneDrive chưa tải về: đọc là kéo cả kho về máy
            moi[ten] = (f"{s.st_mtime_ns:x}-{s.st_size:x}", s.st_mtime, e.path)
    con.executemany("DELETE FROM chu WHERE duong=?", [(d,) for d in cu.keys() - moi.keys()])
    can = [t for t, x in moi.items() if cu.get(t) != x[0]]
    with ThreadPoolExecutor(8) as nhom:  # lần đầu đọc một tệp, phần quét virus của Windows giữ khoảng 18 ms: đọc nhiều tệp một lúc thì nhanh hơn sáu lần
        for ten, chu in zip(can, nhom.map(lambda t: _chu_de_tim(moi[t][2]), can)):
            con.execute("INSERT OR REPLACE INTO chu VALUES(?,?,?,?,?)", (ten, *moi[ten][:2], chu, kho.bo_dau(chu)))
    con.commit()


def _gon(chu: str) -> str:
    return unicodedata.normalize("NFC", chu)[:1_000_000]


def _chu_de_tim(duong: str) -> str:
    p = Path(duong)
    try:
        if p.suffix.lower() == ".pdf":
            return _gon("\f".join(t or "" for t in doc_vp.doc_pdf(p)))
        if mau := _TRONG_OFFICE.get(p.suffix.lower()):
            with zipfile.ZipFile(p) as z:
                xml = "\n".join(z.read(t).decode("utf-8", "replace") for t in z.namelist() if re.fullmatch(mau, t) and z.getinfo(t).file_size < 50_000_000)
            xml = re.sub(r"<sheetData.*?</sheetData>", lambda m: "".join(re.findall(r"<is>.*?</is>", m[0], re.S)), xml, flags=re.S)  # trong ô chỉ lấy chữ, số thì không
            return _gon(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</(?:w:p|a:p|si|is|w:tc)>|<w:tab/>|<w:br/>", " ", xml))))
        with open(p, "rb") as f:
            tho = f.read(1_000_000)
        return _gon(_giai(tho)[0]) if _la_chu(tho) else ""
    except (OSError, zipfile.BadZipFile, Loi):
        return ""  # đang bị chương trình khác giữ, hay tệp hỏng: lần tìm sau tệp đổi thì đọc lại


# ---------- Zero sửa tệp trong lượt: giữ bản trước ----------
_truoc_lenh: dict[str, set[str]] = {}  # lượt → các tệp đã có trước lệnh máy đầu tiên của nó
_lenh_dung: dict[str, dict[str, str]] = {}  # lượt → {tệp có tên trong lệnh máy: bản cất trước lúc lệnh chạy}


def truoc_buoc(l: "luot.Luot", ten: str, a: dict) -> None:
    """Cất tệp sắp bị ghi đè. Lệnh máy không nói rõ sẽ ghi tệp nào, nên cất mọi tệp được gọi tên trong lệnh, sau lượt mới biết tệp nào đổi thật."""
    if l.thu:
        return
    if ten == "Bash":
        if l.ma not in _truoc_lenh:
            _truoc_lenh[l.ma] = {t for t, _ in _moi_tep(_goc(l.bo_nao))}
        for p in _nhac_toi(l, str(a.get("command") or "")):
            with _sua(l.bo_nao):
                if ma := _giu(l.bo_nao, p, "zero", l.ma):
                    _lenh_dung.setdefault(l.ma, {}).setdefault(_ten(l.bo_nao, p), ma)
    elif ten in ("Write", "Edit", "NotebookEdit", "ghi_bang", "ghi_van_ban") and (duong := a.get("file_path") or a.get("notebook_path") or a.get("tep")):
        p = kho.that(l.cwd / str(duong))
        if p.is_file() and p.is_relative_to(_goc(l.bo_nao)):
            with _sua(l.bo_nao):
                if ma := _giu(l.bo_nao, p, "zero", l.ma):
                    _ke(l, _ten(l.bo_nao, p), ban=ma)


def _nhac_toi(l: "luot.Luot", lenh: str) -> list[Path]:
    xoa = bool(quyen._XOA.search(lenh))
    ds = [Path(e.path) for ten, e in _moi_tep(_goc(l.bo_nao)) if e.name in lenh or xoa and any(x in lenh for x in _cha(ten))]
    return ds[:200]


def _cha(ten: str) -> list[str]:
    phan = ten.split("/")[:-1]
    return ["/".join(phan[:i]) for i in range(1, len(phan) + 1)]


def _ke(l: "luot.Luot", duong: str, **kem) -> None:
    da = l.vet.get("mang", {}).get("tep", [])
    if all(x["duong"] != duong for x in da):
        l.ke("tep", [*da, {"duong": duong, **kem}])


def _xet_lenh(l: "luot.Luot") -> None:
    """Lệnh máy đã đổi tệp nào thì kể, đã xoá tệp nào thì đưa vào thùng rác, đã làm ra tệp mới nào mà chính lượt này gọi tên thì kể là mới."""
    if (cu := _truoc_lenh.pop(l.ma, None)) is not None:
        noi = json.dumps([b["tham_so"] for b in l.buoc.values()], ensure_ascii=False) + l.chu  # tên tệp có khi nằm trong kịch bản chứ không trong câu lệnh
        for duong in [t for t, e in _moi_tep(_goc(l.bo_nao)) if t not in cu and e.name in noi and not any(b.get("tep", {}).get("duong") == t for b in l.buoc.values())][:10]:
            _ke(l, duong, moi=True)
    for duong, ma in _lenh_dung.pop(l.ma, {}).items():
        p = luot.duong_tep(l.bo_nao, duong)
        if p.is_file():
            b = _ban(l.bo_nao, ma)
            if moc(p) != b["moc"]:
                _ke(l, duong, ban=ma)
            elif b["tin"] == l.ma:  # lệnh chỉ đọc: bản cất thừa thì bỏ
                _bo_ban(l.bo_nao, ma)
        elif not p.exists():
            rac, b = kho.ma_moi(), _ban(l.bo_nao, ma)
            (cho := _rieng(l.bo_nao, "thung_rac") / rac).mkdir()
            shutil.copyfile(_rieng(l.bo_nao, "ban_cu") / ma, cho / p.name)
            kho.them(l.bo_nao, "tep_rac", ma=rac, duong=duong, thu_muc=0, co=b["co"], luc=kho.bay_gio())
            _ke(l, duong, rac=rac)


async def truoc_giao(l: "luot.Luot") -> None:
    await asyncio.to_thread(_xet_lenh, l)


def sau_luot(l: "luot.Luot", trang_thai: str) -> None:
    _xet_lenh(l)  # lượt bị dừng hay hỏng thì không qua truoc_giao


# ---------- tệp đang mở cạnh khung chat ----------
def kem_cau(l: "luot.Luot") -> str:
    mo_ = l.hoi and json.loads(l.hoi["vet"]).get("trang", {}).get("tep_mo")
    if not mo_ or not (p := luot.duong_tep(l.bo_nao, str(mo_.get("duong")))).is_file():
        return ""
    ten, doan = _ten(l.bo_nao, p), str(mo_.get("doan") or "")[:8000]
    trang = f", trang tính \"{str(mo_['trang'])[:80]}\"" if mo_.get("trang") else ""
    return (f'[Người dùng đang mở sẵn tệp {ten}{trang} cạnh khung chat. Câu dưới nói "tệp này", "đoạn này", "chỗ này" là nói tệp đó. Bảo sửa thì đọc rồi sửa thẳng trong tệp.]\n'
            + (f"[Đoạn họ đang bôi đen trong tệp:\n{doan}\n]\n" if doan else ""))
