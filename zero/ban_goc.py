"""Tài liệu gốc: mọi tệp người dùng để trong `_du-lieu/`, ở gốc hay ở một việc. Thêm tệp mới thì cứ thêm. Sửa, đè, đổi tên, dời, xoá thì người bấm trước, trừ khi trợ lý này đã tắt công tắc ở Cài đặt.

Mỗi thay đổi là một dòng {lam: thay | doi | xoa, tep, den, ban, truoc, sau}. Bản mới soạn sẵn ở `ban`, ngoài thư mục làm việc, nên thứ được chép vào đúng từng byte là thứ đã bày trên thẻ, kể cả khi thẻ được bấm vào hôm sau. `truoc`, `sau` là dấu lúc hiện thẻ: khác đi thì không làm."""

import difflib
import hashlib
import re
import shutil
import time
from pathlib import Path
from typing import TYPE_CHECKING

import openpyxl

from . import doc_vp, kho, quyen
from .loi import Loi
from .phep import khong_dau

if TYPE_CHECKING:
    from . import luot

CHO = "_du-lieu"
MUC_LUC = "_muc-luc.md"  # máy tự viết
GIU = 8 * 86400  # giây: bản soạn sẵn nằm đợi, dài hơn hạn của thẻ kể cả khi mở lại vài lần
TRAN_DONG, TRAN_CHU, TRAN_SO = (
    6,
    160,
    8_000_000,
)  # dòng thay đổi kể cho mỗi tệp; chữ mỗi dòng; tệp lớn hơn chừng này byte thì không so từng ô


def la_goc(viec: Path, p: Path) -> bool:
    phan = [x.lower() for x in p.relative_to(viec).parts]
    return CHO in phan[:-1] and phan[-1] != MUC_LUC


def cac_goc(viec: Path, p: Path) -> list[Path]:
    """Các tài liệu gốc đang có mà đụng vào `p` là đụng tới: chính nó, hay mọi tệp gốc nằm trong thư mục đó."""
    return [t for t in ([p] if p.is_file() else sorted(Path(e.path) for e in kho.cac_tep(p)) if p.is_dir() else []) if la_goc(viec, t)]


def dau(p: Path) -> str:
    """Dấu nội dung của một tệp, hay của cả một thư mục."""
    if p.is_file():
        return hashlib.sha256(p.read_bytes()).hexdigest()
    if not p.is_dir():
        return ""
    return hashlib.sha256(
        "\n".join(sorted(f"{e.path}|{(s := e.stat()).st_size}|{s.st_mtime_ns}" for e in kho.cac_tep(p))).encode()
    ).hexdigest()


def cho_soan(bo_nao: str) -> Path:
    """Một thư mục trống để đặt bản soạn sẵn. Bản quá hạn của các thẻ cũ thì dọn luôn."""
    goc = kho.goc / "bo_nao" / bo_nao / "cho-duyet"
    for cu in goc.glob("*"):
        if time.time() - cu.stat().st_mtime > GIU:
            shutil.rmtree(cu, ignore_errors=True)
    (ra := goc / kho.ma_moi()).mkdir(parents=True)
    return ra


# ---------- lời trên thẻ ----------
def _so(v) -> str:
    if isinstance(v, bool) or v is None:
        return "(trống)" if v is None else str(v)
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return f"{v:,}".replace(",", ".") if isinstance(v, int) and abs(v) >= 10_000 else str(v)


def _gon(chu: str) -> str:
    chu = " ".join(chu.split())
    return chu if len(chu) <= TRAN_CHU else chu[:TRAN_CHU] + "…"


def _o(p: Path) -> dict[str, dict[tuple[int, int], object]]:
    wb = openpyxl.load_workbook(p, read_only=True)
    try:
        return {t.title: {(o.row, o.column): o.value for d in t.iter_rows() for o in d if o.value is not None} for t in wb.worksheets}
    finally:
        wb.close()


def _so_bang(cu: Path, moi: Path) -> list[str]:
    """Ô nào đổi, gọi bằng tên dòng và tên cột như người đọc bảng."""
    a, b, ra = _o(cu), _o(moi), []
    for trang in dict.fromkeys([*a, *b]):
        if trang not in b or trang not in a:
            ra.append(f"{'Bỏ' if trang in a else 'Thêm'} trang {trang}")
            continue
        x, y = a[trang], b[trang]
        for r, c in sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k)):
            hang = next(
                (str(y.get((r, i), x.get((r, i)))) for i in range(1, c) if isinstance(y.get((r, i), x.get((r, i))), str)), f"dòng {r}"
            )
            cot = next(
                (str(x[(i, c)]) for i in range(1, r) if isinstance(x.get((i, c)), str) and not x[(i, c)].startswith("=")),
                f"cột {openpyxl.utils.get_column_letter(c)}",
            )
            ra.append(_gon(f"{hang}, {cot}: {_so(x.get((r, c)))} → {_so(y.get((r, c)))}"))
    return ra or ["Chỉ đổi cách trình bày, chữ và số giữ nguyên"]


def _so_dong(cu: list[str], moi: list[str]) -> list[str]:
    ra = []
    for viec, a1, a2, b1, b2 in difflib.SequenceMatcher(None, cu, moi, autojunk=False).get_opcodes():
        if viec == "equal":
            continue
        mat, them = [d for d in cu[a1:a2] if d.strip()], [d for d in moi[b1:b2] if d.strip()]
        ra += (
            [f"{_gon(x)} → {_gon(y)}" for x, y in zip(mat, them)]
            + [f"Bỏ: {_gon(x)}" for x in mat[len(them) :]]
            + [f"Thêm: {_gon(x)}" for x in them[len(mat) :]]
        )
    return ra or ["Chỉ đổi khoảng trắng hoặc cách trình bày"]


def _doi_gi(cu: Path, moi: Path) -> list[str]:
    duoi = cu.suffix.lower()
    try:
        if max(cu.stat().st_size, moi.stat().st_size) <= TRAN_SO:
            if duoi in (".xlsx", ".xlsm"):
                return _so_bang(cu, moi)
            if duoi == ".docx":
                return _so_dong(doc_vp.doc_docx(cu), doc_vp.doc_docx(moi))
            return _so_dong(cu.read_bytes().decode("utf-8-sig").splitlines(), moi.read_bytes().decode("utf-8-sig").splitlines())
    except Exception:  # tệp hỏng, có mật khẩu, hay không phải chữ: vẫn hỏi, chỉ là không kể được từng chỗ
        pass
    return [f"Thay cả tệp bằng bản mới. Cỡ tệp {_so(cu.stat().st_size // 1024)} KB thành {_so(moi.stat().st_size // 1024)} KB"]


_VIEC = {"thay": "Sửa", "doi": "Chuyển", "xoa": "Xoá"}


def _ke(viec: Path, d: dict) -> tuple[str, list[str]]:
    """(việc và tên tệp, các dòng nói đổi gì)."""
    p, ten = viec / d["tep"], d["tep"].rsplit("/", 1)[-1]
    trong = f"Trong đó có {len(g)} tài liệu gốc" if p.is_dir() and (g := cac_goc(viec, p)) else ""
    if d["lam"] == "xoa":
        return f"Xoá {ten}", [*filter(None, [trong]), "Vào thùng rác, lấy lại được trong 30 ngày"]
    if d["lam"] == "doi":
        cu, moi = d["tep"].rpartition("/"), d["den"].rpartition("/")
        return (
            (f"Đổi tên {ten}", [*filter(None, [trong]), f"Tên mới: {moi[2]}"])
            if cu[0] == moi[0]
            else (
                f"Chuyển {ten}",
                [*filter(None, [trong]), f"Sang {moi[0] or 'thư mục ngoài cùng'}" + (f", tên mới {moi[2]}" if cu[2] != moi[2] else "")],
            )
        )
    return f"Sửa {ten}", _doi_gi(p, Path(d["ban"]))


def _noi_ro(cau: str, d: dict) -> bool:
    """Người dùng vừa gọi đúng tên tệp này và bảo đổi nó."""
    c, ten = f" {' '.join(re.findall(r'[^\W_]+', khong_dau(cau)))} ", " ".join(re.findall(r"[^\W\d_]+", khong_dau(Path(d["tep"]).stem)))
    dong_tu = {"thay": r"sua|doi|cap nhat|thay|them|ghi|dien|bo|xoa", "doi": r"doi ten|chuyen|doi|dua|cat|xep", "xoa": r"xoa|bo"}[d["lam"]]
    return len(ten) >= 3 and f" {ten} " in c and bool(re.search(rf" (?:{dong_tu}) ", c))


def loi_the(viec: Path, ds: list[dict], cau: str) -> tuple[str, dict, str]:
    """(câu đầu thẻ, phần kể thay đổi, câu yên tâm). Người vừa nói rõ trong câu thì gọn thành một dòng."""
    ke = [_ke(viec, d) for d in ds]
    if len(ds) == 1 and len(ke[0][1]) <= 2 and _noi_ro(cau, ds[0]):
        return f"{ke[0][0]}. {'. '.join(ke[0][1])}", {}, ""
    dem = sum(max(1, len(cac_goc(viec, viec / d["tep"]))) for d in ds if cac_goc(viec, viec / d["tep"]))
    than = "\n\n".join(
        "\n".join([dau_, *dong[:TRAN_DONG], *([f"và {len(dong) - TRAN_DONG} chỗ nữa"] if len(dong) > TRAN_DONG else [])])
        for dau_, dong in ke
    )
    return (
        ke[0][0] if len(ds) == 1 else f"Đổi {dem} tài liệu gốc",
        {"thay_doi": than},
        "Đây là tài liệu gốc nên Zero hỏi trước. Bản cũ vẫn được giữ, lấy lại được.",
    )


# ---------- soát trước khi làm ----------
def soat(viec: Path, ds: list[dict]) -> None:
    """Mọi dòng còn làm được đúng như trên thẻ không. Có một dòng lệch thì không làm dòng nào."""
    con: dict[Path, bool] = {}  # chỗ nào sẽ có, sẽ trống sau các dòng trước
    for d in ds:
        p, den = viec / d["tep"], viec / d["den"] if d["den"] else None
        if dau(p) != d["truoc"] if p not in con else con[p] is False:
            raise Loi(f"{d['tep']} vừa đổi từ lúc hỏi nên CHƯA làm gì.", "Đọc lại tệp rồi làm lại từ đầu.", 409)
        if d["ban"] and dau(Path(d["ban"])) != d["sau"]:
            raise Loi("Bản soạn sẵn không còn nên CHƯA làm gì.", "Soạn lại rồi hỏi lại.", 409)
        if den and con.get(den, den.exists()) and den != p and not (den.exists() and den.samefile(p)):
            raise Loi(f"Đã có {d['den']}.", "Chọn tên khác, hay cho tệp đó vào cùng lần đổi này.")
        if d["lam"] != "thay":
            con[p] = False
        if den:
            con[den] = True


# ---------- phiên ở trang Code ----------
CAM_MA = "CHƯA làm: đây là tài liệu gốc trong thư mục trợ lý, phiên code không sửa được. Chép ra kho mã rồi sửa bản sao. Người dùng muốn sửa bản gốc thì nhờ ở khung trò chuyện thường, ở đó có thẻ để bấm."


def _trong_goc(p: Path) -> bool:
    p = kho.that(p)
    nha = kho.goc / "tro-ly"
    goc = [v for v in kho.viec_that() if p.is_relative_to(v)] or (
        [nha.joinpath(*p.relative_to(nha).parts[:2])] if p.is_relative_to(nha) and len(p.relative_to(nha).parts) > 2 else []
    )
    return bool(goc) and CHO in [x.lower() for x in p.relative_to(goc[0]).parts]


def cam_ma(l: "luot.Luot", cong_cu: str, ts: dict) -> str:
    """Vì sao phiên code không được ghi tệp này, hay chạy lệnh máy này. Trống là được."""
    if cong_cu in ("Write", "Edit", "NotebookEdit"):
        duong = ts.get("file_path") or ts.get("notebook_path")
        return CAM_MA if duong and _trong_goc(l.cwd / str(duong)) else ""
    lenh = str(ts.get("command", "")) if cong_cu == "Bash" else ""
    if CHO not in lenh.lower() or quyen.lenh_chi_doc(lenh):
        return ""
    nhac = [m for m in re.findall(r"'[^']*'|\"[^\"]*\"|[^\s'\"|;&<>]+", lenh) if CHO in m.lower()]
    if not any(_trong_goc(l.cwd / _duong_lenh(m)) for m in nhac):
        return ""
    chep = re.fullmatch(r"\s*cp\s+(?:-\w+\s+)*(?:'[^']*'|\"[^\"]*\"|[^\s'\"|;&<>`$]+)\s+('[^']*'|\"[^\"]*\"|[^\s'\"|;&<>`$]+)\s*", lenh)
    return "" if chep and CHO not in chep[1].lower() else CAM_MA


def _duong_lenh(chu: str) -> str:
    chu = chu.strip("'\"")
    return re.sub(r"^/([a-zA-Z])/", r"\1:/", chu)
