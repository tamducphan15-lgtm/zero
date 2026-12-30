"""Mỗi người một thư mục trợ lý do bộ cài trong `nen/` dựng ra: `<dữ liệu>/tro-ly/<mã người>/`, trong đó `cong-viec/` AI thấy, `canh-giu/` AI không đụng được.

Tới khi bỏ hẳn cách cũ, chỉ ai có `bat` trong `tl_moi` mới chạy kiểu này, và chỉ ở bộ não ghi trong dòng đó. `ban` là dấu của phần mặc định đã cài: khác với `nen/` đang có, dù là lên bản mới hay về bản cũ, thì cài lại. Đồ của người dùng thì bộ cài không đụng."""
import asyncio
import hashlib
import os
import re
import shutil
import subprocess
import sys
import threading
from functools import cache
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import cach_ly, giu_nha, kho, kho_git, may, nhat_ky
from .. import nguoi as cac_nguoi
from ..duong import can, chi_chu
from ..loi import Loi

NEN = Path(__file__).resolve().parents[2] / "nen" / "mac-dinh"
BANG_CHUNG = ["CREATE TABLE tl_moi(nguoi TEXT PRIMARY KEY REFERENCES nguoi(ma) ON DELETE CASCADE, ban TEXT NOT NULL DEFAULT '', bo_nao TEXT NOT NULL DEFAULT '', bat INTEGER NOT NULL DEFAULT 0)"]
router = APIRouter(prefix="/api/tro-ly")
_khoa = threading.Lock()  # bộ cài thay cả phần mặc định: hai lần cài chồng nhau thì phá nhau
_khoa_tai = threading.Lock()


def cua(ma: str) -> Path:
    return kho.goc / "tro-ly" / ma


def dang_dung(ma: str) -> bool:
    return bool(kho.mot("", "SELECT 1 FROM tl_moi WHERE nguoi=? AND bat=1", ma))


def nha(ma: str, bo_nao: str, hoi_thoai: str = "") -> Path | None:
    """Thư mục trợ lý mà lượt của người này chạy trong đó. None là còn theo cách cũ. Bộ não khác của họ, và người khác trong chính bộ não này, thì cũng còn theo cách cũ. Phiên code làm trong kho mã của nó, việc dài đang dở thì làm nốt theo cách đã chia mục: hai cuộc đó cũng thế."""
    if not kho.mot("", "SELECT 1 FROM tl_moi WHERE nguoi=? AND bo_nao=? AND bat=1", ma, bo_nao):
        return None
    cu = hoi_thoai and kho.mot(bo_nao, "SELECT 1 FROM ma_phien WHERE hoi_thoai=?1 UNION ALL SELECT 1 FROM viec_dai WHERE hoi_thoai=?1 AND trang_thai IN ('dang', 'dung')", hoi_thoai)
    return None if cu else cua(ma)


def cua_bo_nao(bo_nao: str) -> Path | None:
    """Thư mục trợ lý mà tài liệu của bộ não này đang nằm trong đó, dù ai trong bộ não đang mở trang."""
    h = kho.mot("", "SELECT nguoi FROM tl_moi WHERE bo_nao=? AND bat=1", bo_nao)
    return cua(h["nguoi"]) if h else None


def tai_lieu_cua(bo_nao: str, nguoi: str) -> str:
    """Tên người giữ tài liệu khi bộ não này chạy trên thư mục trợ lý của người khác. Trống là người này xem, sửa được."""
    h = kho.mot("", "SELECT nguoi FROM tl_moi WHERE bo_nao=? AND bat=1", bo_nao)
    return cac_nguoi.theo_ma(h["nguoi"])["ten"] if h and h["nguoi"] != nguoi else ""


def can_xem(bo_nao: str, nguoi: str, cac: list[str]) -> None:
    """Người không giữ thư mục chỉ mở được tệp họ gửi trong cuộc trò chuyện của chính họ, hay tệp Zero làm ra cho họ ở đó."""
    if not (chu := tai_lieu_cua(bo_nao, nguoi)):
        return
    if not cac or any(not kho.mot(bo_nao, """SELECT 1 FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE h.nguoi=?1 AND (EXISTS(SELECT 1 FROM json_each(t.tep) WHERE value=?2)
            OR EXISTS(SELECT 1 FROM json_each(t.vet, '$.mang.tep') WHERE value ->> '$.duong'=?2 AND value ->> '$.moi'))""", nguoi, d) for d in cac):
        raise Loi(f"Tài liệu này là của {chu}.", f"Cần xem tệp nào thì nhờ {chu} chia sẻ.", 403)


def doc(p: Path) -> str:
    """Chữ của một tệp, bảng mã nào cũng đọc. Không có, hay chương trình khác đang giữ, thì trống: một tệp hỏng không được làm hỏng cả trang."""
    from . import tep  # tep cần tệp này
    try:
        return tep.doc_chu(p)[0]
    except OSError:
        return ""


def goc_viec(duong: str) -> str:
    """Mảng việc ngoài cùng chứa đường dẫn này: `_du-an/<việc>`, hay một thư mục ở gốc như cách sắp trước 30/12/2026. Trống là không thuộc mảng nào."""
    phan = duong.split("/")
    n = 2 if phan[0] == "_du-an" else 1
    return "/".join(phan[:n]) if len(phan) > n and phan[n - 1][0] not in "._" else ""


_NGUON = re.compile(r"##+[ \t]*nguồn[ \t]*:?\s*$", re.I)  # cùng luật với `DAU_NGUON` của lớp canh


def tach_nguon(dong: list[str]) -> tuple[list[int], list[int], int | None]:
    """Một tệp quy định gồm gì: số thứ tự các dòng quy định, các dòng trong mục `## Nguồn`, và chỗ mục đó bắt đầu."""
    qd, nguon, dau, trong = [], [], None, False
    for i, d in enumerate(dong):
        if d.startswith("#"):
            trong = bool(_NGUON.match(d))
            dau = i if trong and dau is None else dau
        elif trong and re.match(r"\s*[-*]\s+\S", d):
            nguon.append(i)
        elif not trong and d.startswith("- "):
            qd.append(i)
    return qd, nguon, dau


def ten_mang(p: Path) -> str:
    """Tên một mảng việc cho người đọc: dòng tiêu đề trong quy định của nó, chưa có thì suy từ tên thư mục."""
    dong = doc(p / "QUY-DINH.md").splitlines()
    return next((d.strip("# ") for d in dong if d.startswith("#")), "") or p.name.replace("-", " ").capitalize()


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


def _dau_ban(ten: str) -> str:
    return hashlib.sha256(f"{ban_nen()} {ten}".encode()).hexdigest()  # tên nằm trong phần mặc định, đổi tên thì cũng cài lại


def dung(ma: str) -> Path:
    """Có đủ thư mục trợ lý, phần mặc định đúng bản đang chạy. Gọi bao nhiêu lần cũng được."""
    ten = cac_nguoi.theo_ma(ma)["ten"]
    ban = _dau_ban(ten)
    if not cu_nguyen(ma):
        giu(ma)
    moi = False
    with _khoa:
        cu = kho.mot("", "SELECT ban FROM tl_moi WHERE nguoi=?", ma)
        if not cu or cu["ban"] != ban or not (cua(ma) / "canh-giu" / "canh.py").is_file():
            _cai(120, TRO_LY=str(cua(ma)), TEN=ten, KHONG_TAI="1")
            giu_nha.giau(cua(ma) / "canh-giu")
            moi = True
            kho.ghi("", "INSERT INTO tl_moi(nguoi, ban) VALUES(?,?) ON CONFLICT(nguoi) DO UPDATE SET ban=excluded.ban", ma, ban)
    if moi:  # ngoài `_khoa`: `giu` khoá theo người trước rồi mới tới `_khoa`, làm ngược lại là hai bên đợi nhau mãi
        giu_nha.chep(cua(ma))
    return cua(ma)


def cu_nguyen(ma: str) -> bool:
    """Chưa từng dựng, hay hai phần đều còn đó."""
    return not (kho.goc / "du-phong" / ma / "so.jsonl").is_file() or (cua(ma) / "canh-giu").is_dir() and (cua(ma) / "cong-viec").is_dir()


def giu(ma: str) -> None:
    """Thư mục trợ lý có bị xoá, đổi tên, sửa hỏng thì tự dựng lại, rồi kể cho người dùng. Gọi trước mỗi lượt và mỗi lần mở trang: còn đủ thì mất vài mili giây."""
    def cai() -> bool:
        ten = cac_nguoi.theo_ma(ma)["ten"]
        cu = kho.mot("", "SELECT ban FROM tl_moi WHERE nguoi=?", ma)
        with _khoa:
            _cai(120, TRO_LY=str(cua(ma)), TEN=ten, KHONG_TAI="1")
        giu_nha.giau(cua(ma) / "canh-giu")
        return not cu or cu["ban"] != _dau_ban(ten)
    if not (kho.goc / "du-phong" / ma / "so.jsonl").is_file() and not cua(ma).is_dir() and dang_dung(ma):
        dung(ma)  # mất cả bản thứ hai: dựng cái trống để Zero còn chạy, và nói thẳng là phải lấy từ bản sao lưu
        ke = ["Thư mục trợ lý và bản dự phòng đều không còn. Zero đã dựng thư mục trống. Vào Cài đặt, Sao lưu để lấy lại tài liệu và sổ đã gửi. Trước khi lấy lại, Zero không nhớ đã gửi gì"]
    elif not (ke := giu_nha.soat(ma, cai)):
        return
    from .. import bao
    h = kho.mot("", "SELECT bo_nao FROM tl_moi WHERE nguoi=?", ma)
    nhat_ky.ghi(h["bo_nao"] if h else "", "Tự dựng lại thư mục trợ lý", ". ".join(ke), loi=True)
    if h and h["bo_nao"]:
        bao.gui(h["bo_nao"], ma, "nhac", "Zero vừa tự sửa thư mục trợ lý", ". ".join(ke) + ".")
        _noi_lai(h["bo_nao"])


def _noi_lai(bo_nao: str) -> None:
    """Ứng dụng đang chạy đứng trong thư mục vừa mất thì tắt theo: thử nối lại, không đợi người mở lại Zero."""
    from .. import ket_noi
    if (vong := ket_noi.vong) and vong.is_running():
        for h in kho.doc(bo_nao, "SELECT ma FROM ket_noi WHERE bat=1 AND trang_thai<>'tot'"):
            vong.call_soon_threadsafe(ket_noi._thu_nen, bo_nao, h["ma"])


def bao_mat(ma: str) -> None:
    """Cả mảng việc hay một tệp quy định mất ngoài Zero: báo chuông, vì khoá trong đó thôi chặn mà người chỉ trò chuyện thì không thấy. Mỗi lần mất báo một lần."""
    from .. import bao
    from . import tep
    if not (h := kho.mot("", "SELECT bo_nao FROM tl_moi WHERE nguoi=? AND bat=1", ma)):
        return
    for x in tep._cac_mat(h["bo_nao"]):
        if Path(x["duong"]).name.upper() == "QUY-DINH.MD":
            mang = ten_goi(x["duong"])
            bao.gui(h["bo_nao"], ma, "hong", f"Không thấy {'cả mảng việc' if x['mang'] else 'quy định của'} {mang} nữa", "Có thể vừa bị xoá trong Explorer. Từ giờ Zero không theo các quy định đó. Mở trang Tài liệu, bấm Lấy lại.", ma=f"mat-{x['lan']}-{hashlib.sha256(x['duong'].encode()).hexdigest()[:8]}")


def ten_goi(duong: str) -> str:
    return duong.split("/")[-2].replace("-", " ").capitalize() if "/" in duong else "chung"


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
    ds = [h["nguoi"] for h in kho.doc("", "SELECT nguoi FROM tl_moi WHERE bat=1")]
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


def _mang_tai_lieu_sang(bo_nao: str, viec: Path) -> None:
    """Tệp mà bot khách, chuyên gia hay một liên kết chia sẻ đang dùng: người ngoài đang trông vào nó nên phải có ngay ở chỗ mới, đúng đường dẫn cũ. Tệp đã có ở đó thì để nguyên."""
    cu = kho.goc / "bo_nao" / bo_nao / "tep"
    dang = [h["duong"] for h in kho.doc(bo_nao, "SELECT duong FROM rieng_tep")] + [h["goc"] for h in kho.doc("", "SELECT goc FROM chia_se WHERE bo_nao=? AND song=1", bo_nao)]
    for duong in dang:
        p = kho.that(cu / duong)
        if not p.is_relative_to(kho.that(cu)) or p == kho.that(cu):
            continue
        for t in (Path(t.path) for t in kho.cac_tep(p)) if p.is_dir() else [p] if p.is_file() else []:
            den = viec / t.relative_to(kho.that(cu))
            if not den.exists():
                den.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(t, den)


@router.get("")
def xem(n: dict = Depends(chi_chu)):
    return [h["nguoi"] for h in kho.doc("", "SELECT nguoi FROM tl_moi WHERE bat=1")]


@router.post("")
def dat(nguoi: str = can(), bat: bool = can(), n: dict = Depends(chi_chu)):
    """Tắt chỉ là quay về cách cũ, thư mục để nguyên."""
    if not cac_nguoi.theo_ma(nguoi):
        raise Loi("Không có người này.", ma=404)
    viec = str(cua(nguoi) / "cong-viec")
    if bat:
        cu = (kho.mot("", "SELECT bo_nao FROM tl_moi WHERE nguoi=?", nguoi) or {"bo_nao": ""})["bo_nao"]
        cac = cac_nguoi.bo_nao_cua(nguoi)
        cho = next((b["ma"] for b in cac if b["ma"] == cu), None) or next((b["ma"] for b in cac if b["rieng"]), None)
        if not cho or kho.mot("", "SELECT 1 FROM bo_nao WHERE ma=? AND thu_muc NOT IN ('', ?)", cho, viec):
            raise Loi("Người này chưa có bộ não nào của riêng mình, hoặc bộ não đó đang làm việc trên một thư mục có sẵn.", "Tạo cho họ một bộ não mới rồi bật lại.", 409)
        dung(nguoi)
        _mang_tai_lieu_sang(cho, Path(viec))
        kho.ghi("", "UPDATE tl_moi SET bo_nao=?, bat=1 WHERE nguoi=?", cho, nguoi)
        kho.sua("", "bo_nao", cho, thu_muc=viec)
        threading.Thread(target=tai_thu_vien, daemon=True).start()
    else:
        kho.ghi("", "UPDATE tl_moi SET bat=0 WHERE nguoi=?", nguoi)
        kho.ghi("", "UPDATE bo_nao SET thu_muc='' WHERE thu_muc=?", viec)
    return {}
