"""Mỗi trợ lý (một bản ghi `bo_nao`) đúng một thư mục agent-harness do bộ cài trong `nen/` dựng ra: `<dữ liệu>/tro-ly/<tên thư mục>/`, trong đó `cong-viec/` AI thấy, `canh-giu/` AI không đụng được. `cong-viec` là lối nối sang thư mục người dùng thấy (`cho_de`), trừ trợ lý có từ trước mà chưa ai bấm dời.

Ai ở chung một trợ lý thì chung thư mục, vì chung dữ liệu. Cần tách quyền xem thì lập trợ lý khác: lượt của trợ lý này không đọc được gì của trợ lý kia. Lập trợ lý là có thư mục luôn, trợ lý có từ trước thì lúc mở Zero được chuyển sang (`chuyen`), đồ cũ chép qua, chỗ cũ để nguyên.
Trong `tl_nha`, `cho` là tên thư mục (thư mục dựng trước 30/12/2026 mang mã người, để nguyên chỗ), `bat` là đã chuyển xong (1: chuyển hồi còn công tắc, chưa mang ghi chú Wiki và cách làm sang; 2: chưa mang quy định cũ trong sổ sang; 3: đủ), `ban` là dấu của phần mặc định đã cài: khác với `nen/` đang có, dù là lên bản mới hay về bản cũ, thì cài lại. Đồ của người dùng thì bộ cài không đụng."""

import asyncio
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import zipfile
from contextlib import suppress
from functools import cache
from pathlib import Path

from .. import cach_ly, cho_de, giu_nha, kho, kho_git, may, nhat_ky
from ..loi import Loi

NEN = Path(__file__).resolve().parents[2] / "nen" / "mac-dinh"
BANG_CHUNG = [
    "CREATE TABLE tl_moi(nguoi TEXT PRIMARY KEY REFERENCES nguoi(ma) ON DELETE CASCADE, ban TEXT NOT NULL DEFAULT '', bo_nao TEXT NOT NULL DEFAULT '', bat INTEGER NOT NULL DEFAULT 0)",
    """
    CREATE TABLE tl_nha(bo_nao TEXT PRIMARY KEY, cho TEXT NOT NULL, ban TEXT NOT NULL DEFAULT '', bat INTEGER NOT NULL DEFAULT 0);
    INSERT OR IGNORE INTO tl_nha(bo_nao, cho, ban, bat) SELECT bo_nao, nguoi, ban, bat FROM tl_moi WHERE bo_nao<>'' ORDER BY bat DESC""",
    # cho: thư mục chứa mọi thư mục trợ lý, một dòng. doi_ten: tên trợ lý vừa đổi mà thư mục chưa đổi theo được
    "CREATE TABLE tl_cho(cho TEXT NOT NULL); ALTER TABLE tl_nha ADD COLUMN doi_ten INTEGER NOT NULL DEFAULT 0",
]
TRAN_CHEP = 2_000_000_000  # byte: tài liệu cũ nhiều hơn chừng này thì không tự chép, kẻo người dùng đợi cả chục phút ở câu đầu tiên
_khoa = threading.Lock()  # bộ cài thay cả phần mặc định: hai lần cài chồng nhau thì phá nhau
_khoa_tai = threading.Lock()
_khoa_chuyen = threading.Lock()
NHIP_TEN = 30  # giây giữa hai lần thử đổi tên thư mục đang có tệp mở
DU = 3  # `bat` khi mọi thứ trong sổ cũ đã sang thư mục


def _dong(bo_nao: str) -> dict | None:
    return kho.mot("", "SELECT * FROM tl_nha WHERE bo_nao=?", bo_nao)


def _duong(bo_nao: str) -> Path:
    d = _dong(bo_nao)
    return kho.goc / "tro-ly" / (d["cho"] if d else bo_nao)


def cua_bo_nao(bo_nao: str) -> Path | None:
    """Thư mục của trợ lý này, trống là chưa chuyển sang."""
    d = _dong(bo_nao)
    return kho.goc / "tro-ly" / d["cho"] if d and d["bat"] else None


def goc_tai_lieu() -> Path:
    """Chỗ để thư mục của mọi trợ lý: chỗ Chủ đã chọn, hay chỗ mặc định lúc trợ lý đầu tiên vào đó. Đã chọn thì ghi lại, kẻo Documents bị OneDrive dời đi là trợ lý sau nằm một nơi khác."""
    d = kho.mot("", "SELECT cho FROM tl_cho")
    return Path(d["cho"]) if d else cho_de.mac_dinh()


def dat_goc_tai_lieu(p: Path) -> None:
    with kho.mo() as con:
        con.execute("DELETE FROM tl_cho")
        con.execute("INSERT INTO tl_cho(cho) VALUES(?)", (str(p),))


def nha(bo_nao: str) -> Path:
    """Thư mục mà mọi lượt của trợ lý này chạy trong đó. Chưa chuyển sang thì chuyển ngay, không được, hay không thấy tài liệu đâu, thì ném lỗi: không có cách chạy nào khác."""
    d = _dong(bo_nao)
    if d and d["bat"] and not cho_de.con_do(kho.goc / "tro-ly" / d["cho"]):
        giu(bo_nao)
    if not d or not d["bat"]:
        chuyen(bo_nao)
    elif d["bat"] < DU:  # quy định cũ phải sang trước lượt đầu tiên, kẻo lượt đó thiếu khoá
        _chep_not(bo_nao)
    return cua_bo_nao(bo_nao)


def chuyen(bo_nao: str, tieu_de: str = "Zero có cách làm việc mới", moi: bool = False) -> None:
    """Dựng thư mục cho trợ lý này rồi đưa đồ cũ sang, có đồ cũ thì báo chuông với `tieu_de`. `moi`: trợ lý vừa tạo nên tài liệu vào thẳng chỗ người dùng thấy. Trợ lý có từ trước thì ở lại chỗ cũ tới khi có người bấm dời. Hỏng giữa chừng thì chưa có gì đổi và lần sau làm lại được."""
    with _khoa_chuyen:
        if cua_bo_nao(bo_nao):
            return
        if not kho.mot("", "SELECT 1 FROM bo_nao WHERE ma=?", bo_nao):
            raise Loi("Không có trợ lý này.", ma=404)
        dang_do = _dong(bo_nao)  # đã dựng từ trước mà chưa chuyển xong: tệp trong đó có thể mới hơn
        if moi and not dang_do:
            _dat_cho_moi(bo_nao)
        viec = dung(bo_nao) / "cong-viec"
        ke = _chep_do_cu(bo_nao, viec, not dang_do)
        _chep_cach_lam(bo_nao, viec / "_skill" / "rieng")
        _chep_tri_nho(bo_nao, viec)
        _chep_quy_dinh(bo_nao, viec)
        kho.sua("", "bo_nao", bo_nao, thu_muc=str(viec))
        kho.ghi("", "UPDATE tl_nha SET bat=? WHERE bo_nao=?", DU, bo_nao)
    kiem_canh(bo_nao)
    threading.Thread(target=tai_thu_vien, daemon=True).start()
    if ke:
        nhat_ky.ghi(bo_nao, "Chuyển sang thư mục trợ lý", ke)
        if tieu_de:
            _bao(bo_nao, "moi", tieu_de, ke, viec="tep/")


def _dat_cho_moi(bo_nao: str) -> None:
    goc, p = goc_tai_lieu(), _duong(bo_nao)
    try:
        cho_de.dung_moi(p, goc, kho.mot("", "SELECT ten FROM bo_nao WHERE ma=?", bo_nao)["ten"], ten_nguoi(bo_nao))
        dat_goc_tai_lieu(goc)
    except OSError as e:  # ổ rút ra, hay Windows chặn chương trình lạ ghi vào Documents: tạm để trong thư mục dữ liệu, Cài đặt mời dời
        nhat_ky.ghi(bo_nao, "Chưa đặt được tài liệu ở chỗ người dùng thấy", f"{goc}: {e}", loi=True)


def _bao(bo_nao: str, loai: str, tieu_de: str, chu: str, ma: str = "", **kem) -> None:
    """Chuông cho những người quản trợ lý này. `ma`: gọi lại bao nhiêu lần cũng chỉ một dòng."""
    from .. import bao

    for n in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=? AND vai='quan_ly'", bo_nao):
        bao.gui(bo_nao, n["nguoi"], loai, tieu_de, chu, **kem, ma=ma and f"{ma}-{n['nguoi']}")


def phan_may(p: Path) -> bool:
    """Phần do bộ cài đặt vào, có khi nằm trong gói xuất từ một trợ lý khác."""
    return (
        p.parts[:2] == ("_skill", "mac-dinh")
        or ".claude" in p.parts
        or p.name.lower() in ("claude.md", ".gitignore", ".gitattributes", "_muc-luc.md", cho_de.DAU, cho_de.DOC_TRUOC.lower())
    )


def _chep_do_cu(bo_nao: str, viec: Path, de: bool) -> str:
    """Chép tài liệu cũ sang, đúng đường dẫn cũ, để tệp đính kèm trong các cuộc cũ và liên kết đã gửi đi vẫn mở được. `de`: thư mục vừa dựng, nên quy định người dùng mang theo thay tờ trống của bộ cài. Trả về câu kể cho người dùng, trống là không có gì để kể."""
    ngoai = kho.mot("", "SELECT thu_muc FROM bo_nao WHERE ma=?", bo_nao)["thu_muc"]
    ngoai = "" if ngoai == str(viec) else ngoai
    cu = kho.that(Path(ngoai) if ngoai else kho.goc / "bo_nao" / bo_nao / "tep")
    if ngoai and not cu.is_dir():
        raise Loi(f"Không thấy thư mục {ngoai} của trợ lý này.", "Cắm lại ổ đĩa, hoặc trả thư mục về chỗ cũ rồi thử lại.", 409)
    ca = list(kho.cac_tep(cu))
    ds = [m for m in ca if not kho.chua_tai_ve(m.stat())]
    tren_mang = f" Còn {n} tệp mới chỉ nằm trên OneDrive hay Google Drive nên chưa chép được." if (n := len(ca) - len(ds)) else ""
    if nhieu := sum(m.stat().st_size for m in ds) > TRAN_CHEP:
        dang = [h["duong"] for h in kho.doc(bo_nao, "SELECT duong FROM rieng_tep")] + [
            h["goc"] for h in kho.doc("", "SELECT goc FROM chia_se WHERE bo_nao=? AND song=1", bo_nao)
        ]  # bot khách và người ngoài đang trông vào
        ds = [m for m in ds if any(Path(m.path).relative_to(cu).as_posix().startswith(d) for d in dang)]
    for m in ds:
        den = viec / (duong := Path(m.path).relative_to(cu))
        if not phan_may(duong) and (de or not den.exists()):
            den.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(m.path, den)
    if nhieu:
        return f"Tài liệu cũ nhiều quá nên chưa tự chép, vẫn nằm nguyên ở {cu}. Cần Zero đọc tệp nào thì thả tệp đó vào trang Tài liệu."
    if ngoai:
        return f"Tài liệu ở {ngoai} đã chép vào trang Tài liệu. Từ nay Zero làm trên bản chép đó, thư mục gốc để nguyên.{tren_mang}"
    return (
        "Tài liệu nay chia theo từng mảng việc ở trang Tài liệu, đồ cũ đã chép sang đủ. Quy định đã dặn nằm ở trang Quy định, vẫn còn hiệu lực."
        if ds or kho.mot(bo_nao, "SELECT 1 FROM tin LIMIT 1")
        else ""
    )


def _chep_not(bo_nao: str) -> None:
    """Trợ lý chuyển sang ở bản trước còn thứ gì để lại trong sổ cũ thì mang nốt."""
    with _khoa_chuyen:
        bat, viec, cu = _dong(bo_nao)["bat"], cua_bo_nao(bo_nao) / "cong-viec", kho.goc / "bo_nao" / bo_nao / "tep"
        if bat >= DU:
            return
        if bat < 2:
            for ten in ("Wiki", "Ghi chú ngày"):
                if (cu / ten).is_dir() and not (viec / ten).exists():
                    shutil.copytree(cu / ten, viec / ten)
            _chep_cach_lam(bo_nao, viec / "_skill" / "rieng")
            _chep_tri_nho(bo_nao, viec)
        _chep_quy_dinh(bo_nao, viec)
        kho.ghi("", "UPDATE tl_nha SET bat=? WHERE bo_nao=?", DU, bo_nao)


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
    bien = kho_git.bien_sach() | {
        "THU_VIEN": str(kho.goc / "thu-vien"),
        "TRONG_WINDOWS": "1",
        "PIP_NO_CACHE_DIR": "1",
        "MPLCONFIGDIR": str(kho.goc / "tam" / "mpl"),
        **bien,
    }
    try:
        r = subprocess.run(
            [sys.executable, "-B", str(NEN / "cai-dat.py")],
            env=bien,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=cho,
            creationflags=may.AN,
        )
        hong = (r.stdout + r.stderr)[-3000:] if r.returncode else ""
    except subprocess.TimeoutExpired:
        hong = f"quá {cho} giây"
    if hong:
        nhat_ky.ghi("", "Không dựng được thư mục trợ lý", hong, loi=True)
        raise Loi("Chưa dựng được thư mục trợ lý.", "Thử lại sau vài phút. Vẫn hỏng thì gửi tệp zero.log cho người hỗ trợ.", 500)


def _dau_ban(ten: str) -> str:
    return hashlib.sha256(f"{ban_nen()} {ten}".encode()).hexdigest()  # tên nằm trong phần mặc định, đổi tên thì cũng cài lại


def ten_nguoi(bo_nao: str) -> str:
    """Tên người mà trợ lý này phục vụ, nằm trong phần mặc định: người quản lập nó."""
    n = kho.mot(
        "", "SELECT n.ten FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=? ORDER BY v.vai<>'quan_ly', v.rowid LIMIT 1", bo_nao
    )
    return n["ten"] if n else "bạn"


def dung(bo_nao: str) -> Path:
    """Có đủ thư mục, phần mặc định đúng bản đang chạy. Gọi bao nhiêu lần cũng được."""
    ten, p = ten_nguoi(bo_nao), _duong(bo_nao)
    ban, moi = _dau_ban(ten), False
    if not cu_nguyen(p) or not cho_de.con_do(p):
        giu(bo_nao)
    with _khoa:
        cu = _dong(bo_nao)
        if not cu or cu["ban"] != ban or not (p / "canh-giu" / "canh.py").is_file():
            _cai_nha(p, ten)
            moi = True
            kho.ghi(
                "",
                "INSERT INTO tl_nha(bo_nao, cho, ban) VALUES(?,?,?) ON CONFLICT(bo_nao) DO UPDATE SET ban=excluded.ban",
                bo_nao,
                p.name,
                ban,
            )
    if moi:  # ngoài `_khoa`: `giu` khoá theo thư mục trước rồi mới tới `_khoa`, làm ngược lại là hai bên đợi nhau mãi
        giu_nha.chep(p)
        if cua_bo_nao(bo_nao):
            kiem_canh(bo_nao)
    return p


def _cai_nha(p: Path, ten: str) -> None:
    """Bộ cài chạy thử lớp canh ở bước cuối. Trượt thì cài lại một lần: có khi chỉ là phần quét virus đang giữ tệp."""
    bien = {"TRO_LY": str(p), "TEN": ten, "KHONG_TAI": "1"}
    try:
        _cai(120, **bien)
    except Loi:
        _cai(120, **bien)
    _giau(p)


def kiem_canh(bo_nao: str) -> str:
    """Chạy thử lớp canh của trợ lý này: lúc vừa tạo, vừa cài lại, vừa khôi phục, và lúc mở trang của nó. Hỏng thì cài lại rồi thử lần nữa. Vẫn hỏng thì báo người và `suc_canh` thử tiếp ở phía sau, trong lúc đó không gì được gửi ra ngoài. Trả về lý do, trống là đang chạy."""
    from .. import chu_nha, suc_canh  # nó cần tệp này

    p = nha(bo_nao)

    def thu() -> str:
        return chu_nha.cua(p).tu_kiem() if giu_nha.canh_con_nguyen(p / "canh-giu") else "tệp của lớp canh thiếu hay trỏ sai chỗ"

    if ly := thu():
        nhat_ky.log.error("Lớp canh của %s chưa chạy, đang cài lại: %s", bo_nao, ly)
        with suppress(Loi), _khoa:
            _cai_nha(p, ten_nguoi(bo_nao))
        ly = thu()
    if ly:
        suc_canh.ghi_hong(p, "tự kiểm", ly, ly, "")
    else:
        suc_canh.ghi_tot(p)
    return ly


def _giau(p: Path) -> None:
    """Phần canh là thư mục ẩn trong Explorer, để không ai xoá nhầm. Phần của máy trong thư mục người dùng thấy cũng vậy, để mở ra chỉ thấy tài liệu."""
    may.giau(p / "canh-giu")
    if that := cho_de.thu_muc_that(p):
        cho_de.don_mat(that)


def cu_nguyen(p: Path) -> bool:
    """Chưa từng dựng, hay hai phần đều còn đó."""
    return not (kho.goc / "du-phong" / p.name / "so.jsonl").is_file() or (p / "canh-giu").is_dir() and (p / "cong-viec").is_dir()


def giu(bo_nao: str) -> None:
    """Thư mục trợ lý có bị xoá, đổi tên, sửa hỏng thì tự dựng lại, rồi kể cho người dùng. Gọi trước mỗi lượt và mỗi lần mở trang: còn đủ thì mất vài mili giây."""
    p = _duong(bo_nao)
    if theo := cho_de.theo(p, goc_tai_lieu()):
        nhat_ky.ghi(bo_nao, "Theo thư mục tài liệu", ". ".join(theo))
        _bao(bo_nao, "moi", "Zero đã theo thư mục tài liệu sang chỗ mới", ". ".join(theo) + ".")

    def cai() -> bool:
        ten, cu = ten_nguoi(bo_nao), _dong(bo_nao)
        with _khoa:
            _cai_nha(p, ten)
        return not cu or cu["ban"] != _dau_ban(ten)

    if (
        not (kho.goc / "du-phong" / p.name / "so.jsonl").is_file() and not (p / "canh-giu").is_dir() and cua_bo_nao(bo_nao)
    ):  # mất cả bản thứ hai: dựng phần canh trống để Zero còn chạy, và nói thẳng là phải lấy từ bản sao lưu
        con_tep = (p / "cong-viec").is_dir()
        (p / "canh-giu").mkdir(parents=True)
        dung(bo_nao)
        ke = [
            (
                "Sổ đã gửi và bản dự phòng đều không còn, tài liệu thì vẫn đủ. Vào Cài đặt, Sao lưu để lấy lại sổ đã gửi"
                if con_tep
                else "Thư mục trợ lý và bản dự phòng đều không còn. Zero đã dựng thư mục trống. Vào Cài đặt, Sao lưu để lấy lại tài liệu và sổ đã gửi"
            )
            + ". Trước khi lấy lại, Zero không nhớ đã gửi gì"
        ]
    elif not (ke := giu_nha.soat(p.name, cai)):
        return
    nhat_ky.ghi(bo_nao, "Tự dựng lại thư mục trợ lý", ". ".join(ke), loi=True)
    _bao(bo_nao, "nhac", "Zero vừa tự sửa thư mục trợ lý", ". ".join(ke) + ".")
    _noi_lai(bo_nao)


def bo_han(bo_nao: str) -> None:
    """Xoá hẳn mọi thứ của trợ lý này trên máy. Dời hết ra một bên rồi mới xoá: có tệp đang mở thì đưa về như cũ và nói tệp nào, không để trợ lý mất một nửa.
    Thư mục người dùng thấy chỉ bị xoá khi còn mang đúng dấu của trợ lý này."""
    (tam := kho.goc / "tam").mkdir(exist_ok=True)
    cac, that = [], None
    if _dong(bo_nao) or _duong(bo_nao).is_dir():  # tạo hỏng giữa chừng thì có thư mục mà chưa có dòng trong sổ
        p = _duong(bo_nao)
        that = cho_de.thu_muc_that(p)
        cach_ly.bo(that or p / "cong-viec")
        if that and cho_de.ma_o(that) == p.name:
            cac.append((that, that.with_name(f".dang-xoa-{p.name}")))  # cùng ổ thì đổi tên là xong
        cac += [(x, tam / f"xoa-{kho.ma_moi()}") for x in (p, kho.goc / "du-phong" / p.name)]
    da = []
    try:
        for x, den in cac:
            if x.is_dir():
                kho.doi_cho(x, den, cho=3)
                da.append((x, den))
        kho.bo_han(bo_nao, so := tam / f"bo-{bo_nao}")
    except OSError:
        for x, den in reversed(da):
            kho.doi_cho(den, x, cho=5)
        ten = next((t for x, _ in cac if x.is_dir() and (t := cho_de.tep_dang_mo(x))), "")
        raise Loi(
            f"{ten or 'Có tệp của trợ lý này'} đang mở ở chương trình khác nên chưa xoá được.",
            "Đóng Word, Excel và cửa sổ đang mở thư mục đó rồi bấm lại. Chưa có gì bị xoá.",
            409,
        ) from None
    finally:
        kho.quen_viec_that()
    for den in (*(d for _, d in da), so):
        cho_de.xoa_cay(den)
    if that:
        cho_de.don_rac(that)
    kho.ghi("", "DELETE FROM tl_nha WHERE bo_nao=?", bo_nao)


def theo_ten(bo_nao: str) -> None:
    """Trợ lý vừa đổi tên hay vừa ra khỏi thùng rác thì thư mục đổi theo. Đang có lượt chạy hay tệp đang mở thì để đó, `chay_nen` thử lại."""
    from .. import luot  # nó cần tệp này

    if any(l.bo_nao == bo_nao for l in list(luot.dang_chay.values())) or not (
        b := kho.mot("", "SELECT ten FROM bo_nao WHERE ma=? AND xoa_luc=''", bo_nao)
    ):
        return
    if cho_de.doi_ten(_duong(bo_nao), b["ten"], ten_nguoi(bo_nao)):
        kho.ghi("", "UPDATE tl_nha SET doi_ten=0 WHERE bo_nao=?", bo_nao)


def vao_rac(bo_nao: str) -> None:
    """Thư mục người dùng thấy theo trợ lý vào `cho_de.RAC`. Có tệp đang mở thì ném lỗi, thư mục còn ở chỗ cũ."""
    if not _dong(bo_nao) or cho_de.doi_ten(
        p := _duong(bo_nao), kho.mot("", "SELECT ten FROM bo_nao WHERE ma=?", bo_nao)["ten"], ten_nguoi(bo_nao), rac=True
    ):
        return
    raise Loi(
        f"{cho_de.tep_dang_mo(cho_de.thu_muc_that(p)) or 'Có tệp của trợ lý này'} đang mở ở chương trình khác nên chưa làm được.",
        "Đóng Word, Excel và cửa sổ đang mở thư mục đó rồi bấm lại. Trợ lý vẫn như cũ.",
        409,
    )


def ra_rac(bo_nao: str) -> None:
    kho.ghi("", "UPDATE tl_nha SET doi_ten=1 WHERE bo_nao=?", bo_nao)
    theo_ten(bo_nao)


def _noi_lai(bo_nao: str) -> None:
    """Ứng dụng đang chạy đứng trong thư mục vừa mất thì tắt theo: thử nối lại, không đợi người mở lại Zero."""
    from .. import ket_noi

    if (vong := ket_noi.vong) and vong.is_running():
        for h in kho.doc(bo_nao, "SELECT ma FROM ket_noi WHERE bat=1 AND trang_thai<>'tot'"):
            vong.call_soon_threadsafe(ket_noi._thu_nen, bo_nao, h["ma"])


def bao_mat(bo_nao: str) -> None:
    """Cả mảng việc hay một tệp quy định mất ngoài Zero: báo chuông, vì khoá trong đó thôi chặn mà người chỉ trò chuyện thì không thấy. Mỗi lần mất báo một lần."""
    from . import tep

    for x in tep._cac_mat(bo_nao):
        if Path(x["duong"]).name.upper() == "QUY-DINH.MD":
            _bao(
                bo_nao,
                "hong",
                f"Không thấy {'cả mảng việc' if x['mang'] else 'quy định của'} {ten_goi(x['duong'])} nữa",
                "Có thể vừa bị xoá trong Explorer. Từ giờ Zero không theo các quy định đó. Mở trang Tài liệu, bấm Lấy lại.",
                ma=f"mat-{x['lan']}-{hashlib.sha256(x['duong'].encode()).hexdigest()[:8]}",
            )


def ten_goi(duong: str) -> str:
    return duong.split("/")[-2].replace("-", " ").capitalize() if "/" in duong else "chung"


def _don_do() -> None:
    """Chỗ nháp còn lại khi Zero bị tắt ngang."""
    for p in [*(kho.goc / "tam").glob("cach-ly-*"), *(kho.goc / "tam").glob("xoa-*")]:
        if p.is_dir():
            cho_de.xoa_cay(p)
        else:
            p.unlink(missing_ok=True)


def _chep_cach_lam(bo_nao: str, rieng: Path) -> None:
    """Kỹ năng và cách làm đang dùng trong sổ cũ thành cách làm riêng của thư mục, mỗi cái một tờ hay một gói."""
    ds = (
        kho.doc(bo_nao, "SELECT ten, khi_nao, cac_buoc chu, NULL goi FROM cach_lam WHERE trang_thai='dung' AND xoa=0")
        if _mot_minh(bo_nao)
        else []
    ) + kho.doc(
        bo_nao,
        "SELECT b.ten, b.khi_nao, b.chu, b.goi FROM ky_nang k JOIN ky_nang_ban b ON b.ky_nang=k.ma AND b.so=k.ban WHERE k.trang_thai='dung' AND k.xoa_luc=''",
    )
    for c in ds:
        ten = re.sub(r"[^a-z0-9]+", "-", kho.bo_dau(c["ten"])).strip("-")[:60] or "cach-lam"
        den = rieng / ten / "SKILL.md" if c["goi"] else rieng / f"{ten}.md"
        if den.exists():
            continue
        den.parent.mkdir(parents=True, exist_ok=True)
        if c["goi"]:
            with zipfile.ZipFile(io.BytesIO(c["goi"])) as z:
                z.extractall(den.parent)
        den.write_text(f"# {c['ten']}\n\nKhi nào: {c['khi_nao']}\n\n{c['chu'].strip()}\n", "utf-8", newline="\n")


def _mot_minh(bo_nao: str) -> bool:
    """Trong trợ lý này chỉ có một người. Trí nhớ và cách làm trong sổ cũ là của riêng từng người, đưa ra thư mục chung thì người khác đọc được."""
    return kho.mot("", "SELECT count(*) n FROM vai WHERE bo_nao=?", bo_nao)["n"] == 1


def _chep_tri_nho(bo_nao: str, viec: Path) -> None:
    """Điều Zero đã nhớ thành một tờ ở nguồn dùng chung, để vẫn tra được và người dùng mở ra sửa được."""
    ds = (
        kho.doc(
            bo_nao,
            "SELECT ten, chu, substr(luc, 1, 10) ngay FROM dieu WHERE xoa_luc='' AND hoi='' AND nguoi=? ORDER BY loai, luc",
            kho.mot("", "SELECT nguoi FROM vai WHERE bo_nao=?", bo_nao)["nguoi"],
        )
        if _mot_minh(bo_nao)
        else []
    )
    den = viec / "_du-lieu" / "Điều đã nhớ.md"
    if ds and not den.exists():
        den.parent.mkdir(parents=True, exist_ok=True)
        den.write_text(
            "# Điều đã nhớ\n\nZero nhớ từ các cuộc trò chuyện trước, kèm ngày ghi. Điều nào đổi rồi thì sửa ở đây.\n\n"
            + "".join(f"- {d['ten'] + ': ' if d['ten'] else ''}{d['chu']} ({d['ngay']})\n" for d in ds),
            "utf-8",
            newline="\n",
        )


def chen_quy_dinh(dong: list[str], moi: list[str]) -> None:
    """Thêm các dòng quy định vào một tệp, tại chỗ: nằm trên mục Nguồn, không nối vào cuối tệp."""
    duoi = "\r\n" if any(d.endswith("\r\n") for d in dong) else "\n"
    if dong and not dong[-1].endswith("\n"):
        dong[-1] += duoi
    them, cho = [m + duoi for m in moi], tach_nguon(dong)[2]
    if cho is None:
        dong += them
        return
    dau = cho
    while cho and not dong[cho - 1].strip():
        cho -= 1
    dong[cho:cho] = [*([] if cho and dong[cho - 1].startswith("- ") else [duoi]), *them, *([duoi] if cho == dau else [])]


def _chep_quy_dinh(bo_nao: str, viec: Path) -> None:
    """Quy định đang bật trong sổ cũ thành dòng trong QUY-DINH.md, kèm khoá để lớp canh vẫn chặn. Lời dặn của riêng một người thì ghi tên người đó. Chạy lại thì không thêm lần nữa."""
    from . import tep

    kep, ten = (
        lambda ds: ", ".join(f'"{x}"' for x in ds),
        {n["ma"]: f"Riêng {n['ten']}: " for n in kho.doc("", "SELECT ma, ten FROM nguoi")} | {"": ""},
    )
    ds = []
    for h in kho.doc(bo_nao, "SELECT nguoi, khi_nao, dung_la, khoa FROM bai_hoc WHERE bat=1 AND xoa=0 ORDER BY rowid"):
        if h["nguoi"] in ten:  # còn lại là của chuyên gia: bot nào dùng thì `doi_bot` mang theo bot đó
            k, khi = json.loads(h["khoa"] or "{}"), h["khi_nao"].rstrip(".: ")
            ds.append(
                " ".join(
                    filter(
                        None,
                        [
                            " ".join(f"- {ten[h['nguoi']]}{khi and khi + ': '}{h['dung_la']}".split()),
                            k.get("cam") and f"[khoá: cấm {kep(k['cam'])}]",
                            k.get("khi_co") and f'[khoá: có "{k["khi_co"]}" thì phải có {kep(k["phai_co"])}]',
                        ],
                    )
                )
            )
    p = viec / "QUY-DINH.md"
    chu, ma = tep.doc_chu(p) if p.is_file() else ("", "utf-8")
    dong = chu.splitlines(keepends=True)
    if moi := [d for d in dict.fromkeys(ds) if d not in {x.strip() for x in dong}]:
        chen_quy_dinh(dong, moi)
        p.write_bytes(tep.chu_ra_byte("".join(dong), ma))


async def chay_nen() -> None:
    """Zero vừa mở: bản mới trả lời được rồi mới cài lại cho mọi người, để hỏng thì về bản cũ không phải gỡ gì."""
    from . import cap_nhat, tep_chat  # nó nạp cả lượt chat, còn lượt chat thì cần tệp này

    while cap_nhat.dang_thu_ban_moi():
        await asyncio.sleep(1)
    await asyncio.to_thread(_don_do)
    for b in kho.doc("", "SELECT ma FROM bo_nao WHERE xoa_luc=''"):
        try:
            await asyncio.to_thread(dung if cua_bo_nao(b["ma"]) else chuyen, b["ma"])
            await asyncio.to_thread(nha, b["ma"])
            await asyncio.to_thread(tep_chat.gop, b["ma"])
            if nhac := await asyncio.to_thread(cho_de.don_cu, _duong(b["ma"])):
                _bao(b["ma"], "nhac", "Bản cũ của lần dời thư mục còn tệp mới", nhac, ma="ban-cu-con-moi")
        except Exception as e:
            nhat_ky.log.exception("Không dựng được thư mục trợ lý")
            if isinstance(e, cho_de.MatCho):
                _bao(b["ma"], "hong", "Không thấy thư mục tài liệu", f"{e.loi} {e.cach_sua}", gop="mat-cho")
            elif not cua_bo_nao(b["ma"]):
                _bao(
                    b["ma"],
                    "hong",
                    "Chưa chuyển được tài liệu sang chỗ mới",
                    f"{e.loi if isinstance(e, Loi) else 'Ổ đĩa hay thư mục dữ liệu đang có vấn đề.'} Tài liệu cũ còn nguyên. Mở lại Zero để thử lại.",
                    gop="chuyen-hong",
                )
    await asyncio.to_thread(tai_thu_vien)
    while True:
        for d in kho.doc("", "SELECT bo_nao FROM tl_nha WHERE doi_ten=1"):
            await asyncio.to_thread(theo_ten, d["bo_nao"])
        await asyncio.sleep(NHIP_TEN)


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
