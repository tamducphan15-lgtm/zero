"""Thư mục tài liệu người dùng mở bằng Explorer: `<chỗ>/Zero/<tên trợ lý>/`, chính là `cong-viec` của agent-harness. Phần canh ở lại `tro-ly/<nhà>/canh-giu` trong thư mục dữ liệu, nối với nhau bằng `tro-ly/<nhà>/cong-viec`, một junction trỏ sang.

Nguồn duy nhất nói tài liệu nằm ở đâu là `du-phong/<nhà>/noi.json`; junction dựng lại từ đó bất cứ lúc nào. Không có tệp ấy là trợ lý còn ở bố trí cũ: `cong-viec` là thư mục thật. Tệp không vào bản sao lưu, vì sang máy khác hay lùi về hôm trước thì chỗ để là của máy đang chạy.
Trong thư mục người dùng thấy có dấu `.zero` mang tên nhà. Đúng dấu mới là thư mục của trợ lý đó: ổ đĩa khác cắm vào trúng tên ổ cũ, hay thư mục trống tạo lại, thì không."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
import unicodedata
from collections import defaultdict
from collections.abc import Callable, Iterator
from contextlib import suppress
from pathlib import Path

from . import cach_ly, kho, may, nhat_ky
from .loi import Loi

DAU, DOC_TRUOC = ".zero", "Đọc tôi trước.txt"
RAC = "_thung-rac"  # trong thư mục Zero: tài liệu của trợ lý đã xoá hay đã cất nằm ở đây, để thư mục Zero chỉ còn trợ lý đang dùng
AN = (
    DAU,
    ".claude",
    "_skill",
)  # thư mục, tệp của máy mà Explorer không bày ra. CLAUDE.md thì để hiện: Windows không cho ghi đè một tệp ẩn, mà bộ cài và lớp canh đều ghi nó
CHUA_LAI = 500 * 2**20  # ổ nhận phải còn trống chừng này sau khi dời
TIM_LAI = 5  # giây: thư mục đang mất thì chừng này mới đi tìm một lần
KHUC = 2**20
LOI_DOC = """Đây là thư mục tài liệu của một trợ lý trong Zero.

Muốn trợ lý dùng tệp nào thì chép tệp đó vào đây, chỗ nào cũng được. Chưa biết để đâu thì thả vào _tha-vao-day, rồi nhắn trợ lý xếp giúp.

Của bạn, cứ mở, sửa, thêm, bớt:
  _tha-vao-day   chỗ thả tệp mới
  _du-lieu       bảng giá, danh sách, hồ sơ để tra số
  _du-an         việc đã làm, mỗi việc một thư mục
  _tep-trong-chat   tệp gửi trong chat, giữ để mở lại cuộc cũ
  QUY-DINH.md    điều bạn dặn trợ lý. Sửa ở trang Quy định thì dễ hơn

Của máy, đừng sửa: CLAUDE.md, và các thư mục ẩn _skill, .claude, .zero. Lỡ tay sửa hay xoá thì Zero tự đặt lại.

Đổi tên hay dời cả thư mục này đi chỗ khác trên máy thì Zero tìm theo. Không thấy thì Zero hỏi, không tự tạo thư mục trống.
"""
_khoa: defaultdict[str, threading.RLock] = defaultdict(threading.RLock)  # mỗi nhà một khoá: dời nhà này mất vài phút thì nhà kia vẫn dùng
_dang_doi: set[str] = set()  # nhà đang được dời hay đổi tên: chưa lượt nào được vào
_vua_tim: dict[str, tuple[float, Loi]] = {}


class MatCho(Loi):
    """Tài liệu của trợ lý không ở chỗ đã ghi và cũng không tìm ra."""


# ---------- sổ của từng nhà ----------
def _so(nha: Path) -> Path:
    return kho.goc / "du-phong" / nha.name / "noi.json"


def _doc(nha: Path) -> dict:
    with suppress(OSError, ValueError):
        return json.loads(_so(nha).read_text("utf-8"))
    p = nha / "cong-viec"  # mất sổ thì junction còn nhớ
    return {"cho": str(may.dau_kia(p))} if may.la_loi_noi(p) else {}


def _ghi(nha: Path, d: dict) -> None:
    so = _so(nha)
    if not so.parent.is_dir():
        so.parent.mkdir(parents=True)
        may.giau(so.parent.parent)
    if d:
        tam = so.with_suffix(".moi")
        tam.write_text(json.dumps(d, ensure_ascii=False), "utf-8")
        kho.doi_cho(tam, so, cho=5)
    else:
        so.unlink(missing_ok=True)
    _vua_tim.pop(nha.name, None)
    kho.quen_viec_that()


def thu_muc_that(nha: Path) -> Path | None:
    """Thư mục người dùng thấy. Trống là trợ lý còn ở bố trí cũ."""
    return Path(c) if (c := _doc(nha).get("cho")) else None


def ma_o(p: Path) -> str:
    """Dấu trong thư mục này mang tên nhà nào."""
    with suppress(OSError, ValueError, AttributeError):
        return str(json.loads((p / DAU).read_text("utf-8")).get("nha") or "")
    return ""


def _danh_dau(p: Path, nha: str) -> None:
    may.giau(p / DAU, False)
    (p / DAU).write_text(json.dumps({"nha": nha, "ta": "Zero nhận ra thư mục này nhờ tệp này. Đừng xoá."}, ensure_ascii=False), "utf-8")
    may.giau(p / DAU)


def don_mat(p: Path) -> None:
    """Giấu phần của máy, để mở thư mục ra chỉ thấy tài liệu."""
    for x in AN:
        may.giau(p / x)


def _so_hieu(p: Path) -> str:
    """Số hiệu của thư mục trên ổ đĩa: đổi tên, dời trong cùng ổ vẫn giữ, chép ra thì khác."""
    m = p.stat()
    return f"{m.st_dev:x}-{m.st_ino:x}" if m.st_ino else ""


def _dat_noi(nha: Path, cho: Path) -> None:
    p = nha / "cong-viec"
    if may.la_loi_noi(p):
        if may.dau_kia(p) == cho:
            return
        may.go_loi_noi(p)
    elif p.is_dir():
        p.rmdir()  # chỉ bỏ được thư mục rỗng
    nha.mkdir(parents=True, exist_ok=True)
    may.noi_thu_muc(p, cho)


def con_do(nha: Path) -> bool:
    """Tài liệu đang ở đúng chỗ và đúng là của nhà này. Hỏi trước mỗi lượt nên chỉ đọc hai tệp nhỏ."""
    d = _doc(nha)
    if d.get("sang") or nha.name in _dang_doi:
        return False
    if not d.get("cho"):
        return True
    p = nha / "cong-viec"
    return may.la_loi_noi(p) and may.dau_kia(p) == Path(d["cho"]) and ma_o(Path(d["cho"])) == nha.name


# ---------- tìm theo ----------
def theo(nha: Path, goc: Path) -> list[str]:
    """Đưa junction về đúng thư mục tài liệu, kể cả khi người dùng vừa đổi tên hay dời nó bằng Explorer. Trả về lời kể. Không thấy thì ném `MatCho`: không bao giờ tự dựng thư mục trống. `goc`: chỗ Zero đang để thư mục trợ lý mới."""
    han = time.monotonic() + 3
    while nha.name in _dang_doi and time.monotonic() < han:  # đổi tên thì chưa tới một giây
        time.sleep(0.05)
    if nha.name in _dang_doi:
        raise Loi(
            "Zero đang chuyển thư mục tài liệu của trợ lý này.", "Đợi xong rồi làm tiếp. Xem tới đâu ở Cài đặt, mục Tài liệu của Zero.", 409
        )
    d, noi = _doc(nha), nha / "cong-viec"
    if con_do(nha) and (_so(nha).is_file() if d else os.path.lexists(noi)):
        return []
    with _khoa[nha.name]:
        if _doc(nha).get("sang"):
            _bo_do(nha)
        d = _doc(nha)
        if not d.get("cho"):
            if os.path.lexists(noi) or len(thay := _co_dau(nha.name, [goc])) != 1:
                return []
            _nhan(nha, thay[0])  # mất cả phần canh lẫn bản dự phòng, tài liệu thì còn
            return [f"Tìm lại được tài liệu ở {thay[0]}"]
        cho = Path(d["cho"])
        if ma_o(cho) == nha.name or cho.is_dir() and not ma_o(cho) and _con_la(cho, nha, d):
            _nhan(nha, cho, d)
            return []
        luc, loi = _vua_tim.get(nha.name, (0, None))
        if loi and time.monotonic() - luc < TIM_LAI:
            raise loi
        cac = _co_dau(nha.name, _noi_tim(cho, goc))
        moi = next((p for p in cac if d.get("dau") and _so_hieu(p) == d["dau"]), None)
        if (
            not moi and len(gan := [p for p in cac if _con_la(p, nha, d)]) == 1
        ):  # chép sang ổ khác rồi xoá bản cũ. Bản để dành từ hôm trước thì không nhận
            moi = gan[0]
        if moi:
            _nhan(nha, moi, d)
            may_giu = may.dam_may(moi)
            return [
                f"Thư mục {cho.name} nay ở {moi}, Zero đã theo sang đó"
                + (f". Chỗ này đang tự tải lên {may_giu}" if may_giu and not may.dam_may(cho) else "")
            ]
        _vua_tim[nha.name] = time.monotonic(), (loi := _loi_mat(cho))
        raise loi


def _loi_mat(cho: Path) -> MatCho:
    if not cho.parent.is_dir():
        return MatCho(
            f"Chưa tới được {cho}, nơi để tài liệu của trợ lý này. Zero chưa làm gì để khỏi làm trên thư mục trống.",
            f"Cắm lại {'ổ ' + cho.drive if cho.drive and not Path(cho.anchor).exists() else 'ổ đĩa'} rồi thử lại. Đã dời đi thì vào Cài đặt, mục Tài liệu của Zero, bấm Chỉ lại.",
            409,
        )
    return MatCho(
        f"Không thấy thư mục {cho.name} ở {cho.parent}. Zero chưa làm gì để khỏi làm trên thư mục trống.",
        "Vào Cài đặt, mục Tài liệu của Zero: đã dời đi thì bấm Chỉ lại, đã xoá thì bấm Lấy lại.",
        409,
    )


def _nhan(nha: Path, cho: Path, d: dict | None = None) -> None:
    cho = kho.that(cho)
    if ma_o(cho) != nha.name:
        _danh_dau(cho, nha.name)
    _ghi(nha, {**(d or {}), "cho": str(cho), "dau": _so_hieu(cho)})
    _dat_noi(nha, cho)
    _quen_cho_cu(nha)


def _quen_cho_cu(nha: Path) -> None:
    """`git init` ghi đường dẫn thật của thư mục vào kho bản cũ. Thư mục dời đi mà dòng đó còn thì git không chịu mở kho nữa."""
    for so in (nha / "canh-giu" / "kho.git" / "config", _so(nha).with_name("kho.git") / "config"):
        if so.is_file() and (moi := re.sub(r"(?m)^\s*worktree\s*=.*\n", "", cu := so.read_text("utf-8"))) != cu:
            so.write_text(moi, "utf-8", newline="\n")


def _con_la(p: Path, nha: Path, d: dict) -> bool:
    """Thư mục này đúng là tài liệu của nhà đó, dù dấu `.zero` đã mất: cùng số hiệu trên ổ, hay đủ mọi tệp của lần chụp cuối."""
    from . import giu_nha

    if not (p / "CLAUDE.md").is_file():
        return False
    if d.get("dau") and _so_hieu(p) == d["dau"]:
        return True
    with suppress(OSError, subprocess.SubprocessError):
        return giu_nha._la_ban_moi_nhat(
            p, next((g for g in (nha / "canh-giu" / "kho.git", giu_nha.cho_giu(nha) / "kho.git") if g.is_dir()), nha)
        )
    return False


def _con(p: Path) -> list[Path]:
    with suppress(OSError), os.scandir(p) as ds:
        return [Path(e.path) for e in ds if e.name[0] not in ".$" and e.is_dir(follow_symlinks=False) and not e.is_junction()]
    return []


def _co_dau(nha: str, cac: list[Path]) -> list[Path]:
    return [p for p in dict.fromkeys(q for c in cac for q in (c, *_con(c))) if ma_o(p) == nha]


def _noi_tim(cho: Path, goc: Path) -> list[Path]:
    """Những nơi người ta hay dời một thư mục tới. Zero mở để thử thì chỉ tìm quanh chỗ cũ, không đi vào tài liệu thật trên máy."""
    ra = [cho.parent, goc, *_con(cho.parent.parent)]
    if chinh():
        o = [Path(x) for x in os.listdrives()] if may.WIN else []
        ra += [
            may.tai_lieu(),
            *_con(may.tai_lieu()),
            *(Path.home() / x for x in ("", "Desktop", "Downloads", "OneDrive")),
            *o,
            *(q for x in o for q in _con(x)),
        ]
    return ra


# ---------- chỗ mặc định, tên ----------
def chinh() -> bool:
    """Đây là Zero cài trên máy này, không phải Zero mở để thử hay chạy bài kiểm với thư mục dữ liệu riêng."""
    return bool(os.environ.get("ZERO_TAI_LIEU")) or kho.goc == Path(may.cho_du_lieu_quen()).resolve()


def mac_dinh() -> Path:
    """Documents. Documents đang tự tải lên mạng thì để ngay trong thư mục người dùng: tài liệu của khách không được lên mạng khi chưa ai đồng ý, và tệp chỉ còn trên mạng thì trợ lý đọc hụt."""
    if not chinh():
        return kho.goc.with_name(kho.goc.name + "-tai-lieu")
    if g := may.goc_zero():
        return g
    t = may.tai_lieu()
    return (Path.home() if may.dam_may(t) else t) / "Zero"


def ten_sach(ten: str) -> str:
    """Tên trợ lý thành tên thư mục đặt được trên cả ba hệ máy. Dấu ngoặc, dấu sao bỏ luôn vì luật quyền của Claude Code hiểu chúng là mẫu."""
    ten = " ".join(re.sub(r'[<>:"/\\|?*\x00-\x1f\[\]{}()!#]', " ", unicodedata.normalize("NFC", ten)).split())[:60].strip(" .~")
    return f"Trợ lý {ten}".strip() if not ten or re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", ten) else ten


def ten_trong(goc: Path, ten: str, nguoi: str, cu: Path | None = None) -> Path:
    """Chỗ chưa ai dùng ở `goc`: đúng tên, rồi kèm tên người, rồi đánh số. `cu`: chỗ trợ lý này đang nằm thì tính là trống."""
    ten, nguoi = ten_sach(ten), ten_sach(nguoi)
    cac = [ten, f"{ten} - {nguoi}", *(f"{ten} {i}" for i in range(2, 1000))]
    return next(p for t in cac if not os.path.lexists(p := goc / t) or cu and p == cu)


# ---------- trợ lý mới ----------
def dung_moi(nha: Path, goc: Path, ten: str, nguoi: str) -> None:
    """Thư mục cho trợ lý vừa tạo, trước khi bộ cài chạy. Không ghi được vào chỗ đó thì ném OSError, chưa có gì đổi."""
    with _khoa[nha.name]:
        goc.mkdir(parents=True, exist_ok=True)
        cho, noi = ten_trong(goc, ten, nguoi), nha / "cong-viec"
        cho.mkdir()
        try:
            _danh_dau(cho, nha.name)
            (cho / DOC_TRUOC).write_text(LOI_DOC, "utf-8-sig", newline="\r\n")
            (nha / "canh-giu").mkdir(parents=True, exist_ok=True)  # bộ cài coi thư mục có đồ mà không có phần này là của người khác
            _nhan(nha, cho)
        except OSError:
            if may.la_loi_noi(noi):
                may.go_loi_noi(noi)
            _ghi(nha, {})
            shutil.rmtree(cho, ignore_errors=True)
            raise


# ---------- đổi tên ----------
def doi_ten(nha: Path, ten: str, nguoi: str, rac: bool = False) -> bool:
    """Thư mục theo tên trợ lý, và vào hay ra khỏi `RAC` theo `rac`. Sai là có tệp đang mở nên chưa đổi được, để lần sau."""
    if not (cu := thu_muc_that(nha)) or not con_do(nha):
        return True
    goc = cu.parent.parent if cu.parent.name == RAC else cu.parent
    if rac:
        (goc / RAC).mkdir(exist_ok=True)
    dich = ten_trong(goc / RAC if rac else goc, ten, nguoi, cu)
    if str(dich) == str(cu):
        return True
    with _khoa[nha.name]:
        _dang_doi.add(nha.name)
        try:
            kho.doi_cho(cu, dich, cho=1)
            _nhan(nha, dich, _doc(nha))  # tắt máy ngay trước dòng này thì lần sau `theo` nhận ra nhờ số hiệu
            cach_ly.bo(cu)
        except OSError:
            don_rac(dich)
            return False
        finally:
            _dang_doi.discard(nha.name)
    don_rac(cu)
    return True


def don_rac(cu: Path) -> None:
    """Thư mục cuối cùng vừa rời `RAC` thì bỏ luôn `RAC`."""
    if cu.parent.name == RAC:
        with suppress(OSError):
            cu.parent.rmdir()


def tep_dang_mo(goc: Path) -> str:
    """Tên tệp mà chương trình khác đang giữ, trống là không thấy tệp nào."""
    with suppress(OSError):
        return next((Path(t).name for t, e, loai in _di(goc) if loai == "tep" and may.dang_bi_giu(Path(e.path))), "")
    return ""


# ---------- dời ----------
def _di(goc: Path) -> Iterator[tuple[str, os.DirEntry, str]]:
    """(đường dẫn từ gốc, mục, "tep" | "thu_muc" | "noi") của mọi thứ trong thư mục. Không đi vào lối tắt. Không đọc được chỗ nào thì ném lỗi: chép thiếu mà không biết là mất."""
    cho = [("", str(goc))]
    while cho:
        truoc, p = cho.pop()
        with os.scandir(p) as ds:
            for e in ds:
                if e.is_symlink() or e.is_junction():
                    yield truoc + e.name, e, "noi"
                elif e.is_dir(follow_symlinks=False):
                    yield truoc + e.name, e, "thu_muc"
                    cho.append((f"{truoc}{e.name}/", e.path))
                else:
                    yield truoc + e.name, e, "tep"


def _ke_tep(goc: Path) -> dict[str, tuple[int, int]]:
    """{đường dẫn: (cỡ, giờ sửa)}"""
    return {t: ((s := os.stat(e.path)).st_size, s.st_mtime_ns) for t, e, loai in _di(goc) if loai == "tep" and t != DAU}


def co(goc: Path) -> tuple[int, int]:
    """(số tệp, số byte)"""
    ke = _ke_tep(goc)
    return len(ke), sum(c for c, _ in ke.values())


def _bam(p: Path, tien: Callable[[int], None], den: Path | None = None) -> str:
    dau = hashlib.sha256()
    with open(p, "rb") as f, open(den, "wb") if den else open(os.devnull, "wb") as g:
        while k := f.read(KHUC):
            dau.update(k)
            g.write(k)
            tien(len(k))
    return dau.hexdigest()


def _chep(tu: Path, den: Path, tien: Callable[[int], None]) -> tuple[dict[str, tuple[int, int]], int]:
    """Chép trọn thư mục rồi đọc lại bản chép, so từng dấu nội dung và số tệp. Trả về kê khai của nguồn và số lối tắt không mang theo."""
    dau, noi = {}, 0
    for t, e, loai in _di(tu):
        if loai == "noi":
            noi += 1
        elif loai == "thu_muc":
            (den / t).mkdir(parents=True, exist_ok=True)
        elif t != DAU:
            try:
                dau[t] = _bam(Path(e.path), tien, den / t)
                shutil.copystat(e.path, den / t)
            except PermissionError:
                raise Loi(
                    f"{Path(t).name} đang mở ở chương trình khác nên chưa dời được.",
                    "Đóng tệp đó rồi bấm lại. Tài liệu vẫn ở nguyên chỗ cũ.",
                    409,
                ) from None
    ke = _ke_tep(tu)
    if sai := [
        t
        for t in {*dau, *_ke_tep(den), *ke}
        if t not in dau or t not in ke or not (den / t).is_file() or os.stat(den / t).st_size != ke[t][0]
    ] or [t for t, d in dau.items() if _bam(den / t, tien) != d]:
        raise Loi(f"Chép xong mà {Path(sai[0]).name} không khớp bản gốc.", "Bấm lại lần nữa. Tài liệu vẫn ở nguyên chỗ cũ.", 409)
    return ke, noi


def gb(n: int) -> str:
    return f"{n / 2**30:.1f} GB".replace(".", ",")


def cho_trong(goc: Path) -> int:
    return shutil.disk_usage(next(p for p in (goc, *goc.parents) if p.exists())).free


def doi(nha: Path, goc: Path, ten: str, nguoi: str, bao: Callable[[int, int], None] = lambda xong, tong: None) -> dict:
    """Dời tài liệu của một nhà sang `goc`. Chép ra chỗ tạm, so đủ, rồi mới đổi chỗ trong một nhát; bản cũ cất lại tới lần mở Zero sau (`don_cu`). Hỏng hay tắt máy ở bước nào thì `_bo_do` đưa về như trước."""
    with _khoa[nha.name]:
        cu, d = thu_muc_that(nha), _doc(nha)
        nguon = cu or nha / "cong-viec"
        if cu and cu.parent == goc:
            return {"cho": str(cu), "so_tep": 0, "noi": 0}
        so_tep, tong = co(nguon)
        if cho_trong(goc) < tong + CHUA_LAI:
            raise Loi(
                f"Ổ {goc.drive or goc} không đủ chỗ: cần {gb(tong + CHUA_LAI)}, còn {gb(cho_trong(goc))}.",
                "Dọn bớt ổ đó hoặc chọn ổ khác. Tài liệu vẫn ở nguyên chỗ cũ.",
                507,
            )
        if d.get("cu"):
            don_cu(nha)
        dich, tam = ten_trong(goc, ten, nguoi), goc / f".dang-doi-{nha.name}"
        cat = cu.with_name(f"{cu.name} (bản cũ)") if cu else _so(nha).with_name("cong-viec-cu")
        if (
            may.WIN
            and (sau := max(_ke_tep(nguon), key=len, default=""))
            and max(len(str(dich)), len(str(tam))) + 1 + len(sau) > may.TRAN_DUONG
        ):
            raise Loi(
                f"Để ở đây thì có tệp dài quá {may.TRAN_DUONG} chữ, Windows không mở được: {Path(sau).name}.",
                "Chọn chỗ ngắn hơn, như D:\\. Tài liệu vẫn ở nguyên chỗ cũ.",
                409,
            )
        goc.mkdir(parents=True, exist_ok=True)
        if os.path.lexists(cat):
            raise Loi(f"Còn thư mục {cat} của lần dời trước.", "Xem trong đó còn gì cần thì chép ra, xoá đi, rồi bấm lại.", 409)
        xong = 0

        def tien(n: int) -> None:
            nonlocal xong
            xong += n
            bao(xong, tong * 2)

        _dang_doi.add(nha.name)
        try:
            _ghi(nha, {**d, "sang": {"dich": str(dich), "tam": str(tam), "cat": str(cat), "nguon": str(nguon)}})
            shutil.rmtree(tam, ignore_errors=True)
            tam.mkdir()
            may.giau(tam)
            ke, noi = _chep(nguon, tam, tien)
            _danh_dau(tam, nha.name)
            if not (tam / DOC_TRUOC).exists():
                (tam / DOC_TRUOC).write_text(LOI_DOC, "utf-8-sig", newline="\r\n")
            don_mat(tam)
            kho.doi_cho(nguon, cat, cho=5)  # có tệp đang mở thì hỏng ngay ở đây
            if _ke_tep(cat) != ke:
                raise Loi("Có tệp vừa đổi trong lúc đang dời.", "Bấm lại lần nữa. Tài liệu vẫn ở nguyên chỗ cũ.", 409)
            may.giau(tam, False)
            kho.doi_cho(tam, dich, cho=5)
            _dat_noi(nha, kho.that(dich))
            _xong_doi(nha)
        except BaseException as e:
            _bo_do(nha)
            if isinstance(e, PermissionError):
                raise Loi(
                    "Có tệp trong thư mục trợ lý đang mở nên chưa dời được.",
                    "Đóng Word, Excel và cửa sổ đang mở thư mục đó rồi bấm lại. Tài liệu vẫn ở nguyên chỗ cũ.",
                    409,
                ) from None
            if isinstance(e, OSError):
                nhat_ky.log.exception("Chưa dời được tài liệu")
                raise Loi(f"Chưa dời được: {e.strerror or e}.", "Tài liệu vẫn ở nguyên chỗ cũ. Thử lại, hoặc chọn chỗ khác.", 409) from e
            raise
        finally:
            _dang_doi.discard(nha.name)
        cach_ly.bo(nguon)
        return {"cho": str(thu_muc_that(nha)), "so_tep": so_tep, "noi": noi}


def _xong_doi(nha: Path) -> None:
    d = _doc(nha)
    s = d.pop("sang")
    cat = Path(s["cat"])
    (cat / DAU).unlink(missing_ok=True)  # kẻo lần sau đi tìm lại nhận nhầm bản cũ
    dich = kho.that(Path(s["dich"]))
    _ghi(nha, {**d, "cho": str(dich), "dau": _so_hieu(dich), "cu": str(cat), "luc": time.time()})
    _quen_cho_cu(nha)


def _bo_do(nha: Path) -> None:
    """Lần dời đứt giữa chừng: junction đã sang chỗ mới thì coi như xong, chưa thì đưa bản gốc về đúng chỗ và bỏ phần đang chép."""
    d = _doc(nha)
    if not (s := d.get("sang")):
        return
    dich, tam, cat, nguon, p = *(Path(s[k]) for k in ("dich", "tam", "cat", "nguon")), nha / "cong-viec"
    if may.la_loi_noi(p) and may.dau_kia(p) == dich and ma_o(dich) == nha.name:
        return _xong_doi(nha)
    if cat.is_dir() and not (nguon.is_dir() and not may.la_loi_noi(nguon)):
        if may.la_loi_noi(p) and nguon == p:
            may.go_loi_noi(p)
        kho.doi_cho(cat, nguon, cho=5)
    if not nguon.is_dir():  # ổ đang giữ bản gốc vừa rút ra: nhớ nguyên việc đang dở, cắm lại rồi gỡ tiếp
        raise _loi_mat(nguon)
    if d.get("cho"):
        _dat_noi(nha, nguon)
        _danh_dau(nguon, nha.name)
    for x in (tam, dich):  # tên `dich` được chọn lúc còn trống, và chỉ xoá khi mang đúng dấu của mình
        if x == tam or ma_o(x) == nha.name:
            xoa_cay(x)
    _ghi(nha, {k: v for k, v in d.items() if k != "sang"})


def xoa_cay(p: Path) -> None:
    def go(ham, duong, _) -> None:  # tệp chỉ đọc
        with suppress(OSError):
            os.chmod(duong, 0o600)
            ham(duong)

    shutil.rmtree(p, onexc=go)


def don_cu(nha: Path) -> str:
    """Zero vừa mở lại và chỗ mới dùng tốt: bỏ bản cũ của lần dời trước. Bản cũ có tệp mới hơn lúc dời thì để nguyên và trả về lời nhắc."""
    d = _doc(nha)
    if not d.get("cu") or not con_do(nha):
        return ""
    cat = Path(d["cu"])
    if cat.is_dir():
        if any(
            max(m.st_mtime, getattr(m, "st_birthtime", 0)) > d["luc"] for t, e, loai in _di(cat) if loai == "tep" and (m := os.stat(e.path))
        ):
            return f"Trong {cat} có tệp được thêm hay sửa sau khi Zero đã dời đi. Chép tệp đó sang {d['cho']}, rồi xoá thư mục cũ."
        xoa_cay(cat)
    if not cat.exists():
        _ghi(nha, {k: v for k, v in d.items() if k not in ("cu", "luc")})
    return ""


# ---------- chỉ lại, lấy lại, bỏ hẳn ----------
def chi_lai(nha: Path, p: Path) -> None:
    """Người dùng chỉ thư mục đã dời đi đâu. Thư mục của trợ lý khác, hay chẳng phải của Zero, thì không nhận."""
    d = _doc(nha)
    if (ma := ma_o(p)) != nha.name and (ma or not _con_la(p, nha, d)):
        raise Loi(
            f"{p} {'là thư mục của một trợ lý khác' if ma else 'không phải thư mục của trợ lý này'}.",
            "Chọn đúng thư mục có tệp Đọc tôi trước và các tài liệu cũ bên trong.",
            409,
        )
    with _khoa[nha.name]:
        _nhan(nha, p, d)


def dung_lai(nha: Path, goc: Path, ten: str, nguoi: str) -> None:
    """Người dùng bảo đã xoá mất: thư mục mới ở chỗ cũ, hay ở chỗ mặc định khi chỗ cũ không tới được. Tài liệu thì `giu_nha` lấy về từ kho bản cũ."""
    cu = thu_muc_that(nha)
    with _khoa[nha.name]:
        cha = cu.parent if cu and cu.parent.is_dir() else goc
        cha.mkdir(parents=True, exist_ok=True)
        cho = cu if cu and cu.parent == cha and not os.path.lexists(cu) else ten_trong(cha, ten, nguoi)
        cho.mkdir()
        _danh_dau(cho, nha.name)
        _nhan(nha, cho, {})
