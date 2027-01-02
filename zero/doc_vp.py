"""Đọc xlsx, csv, docx, pptx, pdf ra chữ cho model: từng phần, nói rõ còn bao nhiêu dòng, và nói ra những chỗ dễ làm tính sai."""

import csv
import io
import re
import threading
from collections import defaultdict
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from pathlib import Path

import openpyxl
from openpyxl.formula.translate import Translator
from openpyxl.styles.numbers import is_date_format
from openpyxl.utils import get_column_letter as cot_chu
from openpyxl.utils.datetime import from_excel

from .cong_thuc import KhongTinh, LoiO, So, la_so, so_viet
from .loi import Loi

TRAN_CHU, TRAN_DONG, TRAN_O = 16_000, 400, 400  # một lần đọc; TRAN_O là chữ dài nhất của một ô
BANG, VAN_BAN = {".xlsx", ".xlsm", ".csv", ".tsv"}, {".docx", ".pptx"}


class Tep:
    """Một bảng tính đã mở để đọc: ô, công thức, số tính sẵn, và điều cần biết về từng trang."""

    def __init__(self, duong: Path):
        self.duong, self.wb = duong, None
        if duong.suffix.lower() in (".csv", ".tsv"):
            self.kieu = _doc_csv(duong)
            self.so = So(
                {"csv": {(r, c): _o_csv(v) for r, d in enumerate(self.kieu.pop("dong"), 1) for c, v in enumerate(d, 1) if v != ""}}
            )
            return
        try:
            self.wb, luu = openpyxl.load_workbook(duong), openpyxl.load_workbook(duong, data_only=True)
        except Exception as e:
            raise Loi(
                f"Không mở được {duong.name}: tệp hỏng, có mật khẩu, hoặc không phải tệp Excel ({type(e).__name__}).",
                "Mở bằng Excel rồi lưu lại thành .xlsx.",
            ) from None
        trang = self.wb.worksheets
        self.so = So(
            {t.title: {k: cong_thuc_o(o.value) for k, o in t._cells.items() if o.value is not None} for t in trang},
            {t.title: {k: o.value for k, o in luu[t.title]._cells.items() if o.value is not None} for t in trang},
        )

    def chu(self, trang: str, r: int, c: int) -> str:
        """Chữ của một ô như người mở Excel nhìn thấy, trừ số thì để nguyên chữ số."""
        try:
            v = self.so.gia(trang, r, c)
        except LoiO as e:
            return str(e)
        except KhongTinh:
            return "(chưa có số)"
        dang = self.wb[trang]._cells[r, c].number_format if self.wb and (r, c) in self.wb[trang]._cells else ""
        return chu_gia(v, dang)


def cong_thuc_o(v):
    return ("=" + v.text.lstrip("=")) if hasattr(v, "text") and hasattr(v, "ref") else v


def chu_gia(v, dang: str = "") -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if la_so(v) and dang and is_date_format(dang) and 0 < v < 200_000:
        v = from_excel(v)
    if isinstance(v, datetime):
        return f"{v:%d/%m/%Y}" + (f" {v:%H:%M}" if v.time() != time() else "")
    if isinstance(v, date):
        return f"{v:%d/%m/%Y}"
    if isinstance(v, time):
        return f"{v:%H:%M}"
    if isinstance(v, timedelta):
        return f"{v.total_seconds() / 3600:g} giờ"
    if la_so(v):
        phan = "%" in dang
        v = round(v * 100 if phan else v, 6)
        return (str(int(v)) if v == int(v) else repr(v)) + ("%" if phan else "")
    v = re.sub(r"\s*[\r\n]+\s*", " / ", str(v)).replace("\t", " ").strip()
    return v if len(v) <= TRAN_O else f"{v[:TRAN_O]}… (ô này còn {len(v) - TRAN_O} chữ)"


def _doc_csv(duong: Path) -> dict:
    tho = duong.read_bytes()
    ma = (
        "utf-16"
        if tho[:2] in (b"\xff\xfe", b"\xfe\xff")
        else next((m for m in ("utf-8-sig", "cp1258") if _giai_ma(tho, m) is not None), "latin-1")
    )
    chu = _giai_ma(tho, ma) or ""
    dau = (
        "\t"
        if duong.suffix.lower() == ".tsv"
        else max(",;\t|", key=lambda k: min((d.count(k) for d in chu.splitlines()[:20] if d.strip()), default=0))
    )
    return {"ma": ma, "dau": dau, "dong": list(csv.reader(io.StringIO(chu), delimiter=dau))}


def _giai_ma(tho: bytes, ma: str) -> str | None:
    try:
        return tho.decode(ma)
    except UnicodeDecodeError:
        return None


def _o_csv(v: str):
    """Trong csv mọi thứ đều là chữ: số viết trần thì đọc thành số, mã có số 0 ở đầu, số viết kiểu khác thì để nguyên chữ."""
    return (
        (float(v) if "." in v else int(v))
        if re.fullmatch(r"-?(?:0|[1-9]\d{0,14})(?:\.\d+)?", v.strip()) and not re.fullmatch(r"-?\d{1,3}\.\d{3}", v.strip())
        else v
    )


# ---------- đọc ----------
def doc(goc: Path, duong: Path, trang: str = "", tu_dong: int = 1, tinh: list[str] | None = None) -> str:
    duoi, ten = duong.suffix.lower(), duong.relative_to(goc).as_posix()
    if not duong.is_file():
        gan = [t.relative_to(goc).as_posix() for t in goc.rglob("*") if t.suffix.lower() in BANG | VAN_BAN][:20]
        raise Loi(f"Không có tệp {ten} trong thư mục làm việc.", f"Các tệp văn phòng đang có: {', '.join(gan) or 'chưa có tệp nào'}.")
    if duoi in VAN_BAN:
        return _trang_chu(ten, doc_docx(duong) if duoi == ".docx" else _doc_pptx(duong), tu_dong)
    if duoi == ".pdf":
        tr = doc_pdf(duong)
        if not any(tr):
            raise Loi(
                f"{ten} không có chữ, chỉ có ảnh chụp ({len(tr)} trang).",
                'Gọi lại với trang="1" để nhìn trang đó, hay "1-4" để nhìn bốn trang một lần.',
            )
        return _trang_chu(
            ten,
            [
                d
                for i, t in enumerate(tr, 1)
                for d in (
                    f"[Trang {i}]" + (' chỉ có ảnh, gọi lại với trang="' + str(i) + '" để nhìn' if t is None else ""),
                    *(t or "").split("\n"),
                )
                if d
            ],
            tu_dong,
        )
    if duoi not in BANG:
        raise Loi(
            f"doc_tep không đọc được đuôi {duoi or '(không có)'}.",
            "Tệp .xls, .doc, .ppt đời cũ thì lưu lại bằng Office thành .xlsx, .docx, .pptx. Ảnh, chữ thường thì dùng Read.",
        )
    t = Tep(duong)
    if trang and not (co := next((k for k in t.so.o if k.lower() == trang.lower()), None)):
        raise Loi(f"Không có trang tính {trang}.", f"Các trang: {', '.join(t.so.o)}.")
    if tinh:
        return f"# {ten}\n" + "\n".join(_tinh(t, ct, co if trang else next(iter(t.so.o))) for ct in tinh)
    dau = [f"# {ten}", *so_luoc(t)]
    doc_ = [co] if trang else [k for k, o in t.so.o.items() if o and not _an(t, k)] or list(t.so.o)[:1]
    con = TRAN_CHU
    for k in doc_:
        if con < 1500 and k != doc_[0]:
            dau.append(f'\n(Chưa đọc trang "{k}". Gọi lại với trang="{k}".)')
            continue
        phan = _mot_trang(t, k, tu_dong if trang else 1, con)
        con -= len(phan)
        dau.append(phan)
    return "\n".join(dau)


def _an(t: Tep, trang: str) -> bool:
    return bool(t.wb) and t.wb[trang].sheet_state != "visible"


def so_luoc(t: Tep) -> list[str]:
    if not t.wb:
        return [f'Tệp csv, {t.so.cuoi["csv"]} dòng, ngăn bằng "{t.kieu["dau"] if t.kieu["dau"] != chr(9) else "tab"}".']
    ra = []
    for ws in t.wb.worksheets:
        o = t.so.o[ws.title]
        them = [f"{t.so.cuoi[ws.title]} dòng, {max((c for _, c in o), default=0)} cột" if o else "trống"]
        if ws.sheet_state != "visible":
            them.append("ĐANG ẨN, muốn xem thì đọc riêng trang này")
        if n := sum(isinstance(v, str) and v.startswith("=") for v in o.values()):
            them.append(f"{n} công thức")
        if ws.merged_cells.ranges:
            them.append("ô gộp " + ", ".join(sorted(map(str, ws.merged_cells.ranges))[:8]))
        if d := [r for r, k in ws.row_dimensions.items() if k.hidden and r <= t.so.cuoi[ws.title]]:
            them.append(f"{len(d)} dòng đang ẩn: {', '.join(map(str, sorted(d)[:12]))}")
        if d := [k for k, v in ws.column_dimensions.items() if v.hidden]:
            them.append(f"cột đang ẩn: {', '.join(sorted(d)[:12])}")
        ra.append(f'- Trang "{ws.title}": {"; ".join(them)}')
    return [f"{len(t.wb.worksheets)} trang tính:", *ra]


def _mot_trang(t: Tep, trang: str, tu: int, con: int) -> str:
    cuoi = t.so.cuoi[trang]
    if not cuoi:
        return f'\n## Trang "{trang}" (trống)'
    if tu > cuoi:
        raise Loi(f'Trang "{trang}" chỉ có {cuoi} dòng.')
    dong, r = hang(t, trang, max(tu, 1), cuoi, con)
    ra = [f'\n## Trang "{trang}", dòng {tu} tới {r - 1} trên {cuoi}. Cột đầu là số dòng.', *dong]
    if r <= cuoi:
        ra.append(f'… còn {cuoi - r + 1} dòng. Đọc tiếp: trang="{trang}", tu_dong={r}. Cần tổng, đếm thì dùng `tinh`, khỏi đọc hết.')
    return "\n".join(ra + dang_chu_y(t, trang))


def hang(t: Tep, trang: str, tu: int, den: int, con: int) -> tuple[list[str], int]:
    """Dòng tên cột rồi các dòng có chữ, và số của dòng chưa đọc tới."""
    cot = [c for _, c in t.so.o[trang]]
    c1, c2 = min(cot), max(cot)
    ra, dai, r = ["\t" + "\t".join(cot_chu(c) for c in range(c1, c2 + 1))], 0, tu
    while r <= den and len(ra) <= TRAN_DONG and dai < con - 1000:
        chu = [t.chu(trang, r, c) for c in range(c1, c2 + 1)]
        if any(chu):
            ra.append(f"{r}\t" + "\t".join(chu))
            dai += len(ra[-1]) + 1
        r += 1
    return ra, r


def dang_chu_y(t: Tep, trang: str) -> list[str]:
    """Công thức, và những thứ làm tổng bị sai mà nhìn bảng không thấy. Tính trên cả trang, không chỉ phần vừa đọc."""
    o, ra = t.so.o[trang], []
    if ct := _gop_cong_thuc(t, trang):
        tu_tinh = any(isinstance(v, str) and v.startswith("=") and k not in t.so.luu.get(trang, {}) for k, v in o.items())
        ra.append(
            ("Công thức (tệp chưa lưu sẵn kết quả, số ở trên do Zero tính): " if tu_tinh else "Công thức: ")
            + "; ".join(ct[:25])
            + (f"; và {len(ct) - 25} nhóm nữa" if len(ct) > 25 else "")
        )
    cot = defaultdict(list)
    for (r, c), v in o.items():
        cot[c].append((r, v))
    chu = [
        f"{cot_chu(c)}{r}"
        for c, ds in cot.items()
        if sum(la_so(v) for _, v in ds) >= max(2, len(ds) // 3)
        for r, v in sorted(ds)
        if isinstance(v, str) and not v.startswith("=") and so_viet(v) is not None
    ]
    if chu:
        ra.append(f"CHÚ Ý, {len(chu)} ô là số ghi bằng chữ: {', '.join(chu[:20])}. Hàm SUM bỏ qua các ô này, muốn cộng thì dùng VALUE(ô).")
    dong = defaultdict(list)
    for (r, c), v in o.items():
        dong[r].append((c, v))
    thay, trung = {}, []
    for r in sorted(dong):
        k = tuple(
            (c, re.sub(rf"(?<=[A-Z]){r}\b", "#", v) if isinstance(v, str) and v.startswith("=") else v)
            for c, v in sorted(dong[r], key=lambda x: x[0])
        )
        if len(k) > 1:
            trung += [f"{r} giống {thay[k]}"] if k in thay else []
            thay.setdefault(k, r)
    if trung:
        ra.append(f"CHÚ Ý, {len(trung)} dòng trùng hoàn toàn: {', '.join(trung[:20])}.")
    return ra


def _gop_cong_thuc(t: Tep, trang: str) -> list[str]:
    """Các công thức liền nhau cùng kiểu trong một cột gộp thành một dòng: F2:F90 như F2 =D2*E2."""
    ct = sorted(((c, r, v) for (r, c), v in t.so.o[trang].items() if isinstance(v, str) and v.startswith("=")))
    ra, i = [], 0
    while i < len(ct):
        c, r, v = ct[i]
        j, chu = i + 1, cot_chu(c)
        while (
            j < len(ct)
            and ct[j][0] == c
            and ct[j][1] == r + j - i
            and Translator(v, f"{chu}{r}").translate_formula(f"{chu}{ct[j][1]}") == ct[j][2]
        ):
            j += 1
        if j - i > 1:
            ra.append(f"{chu}{r}:{chu}{ct[j - 1][1]} như {chu}{r} {v}")
        else:
            kq = t.chu(trang, r, c)
            ra.append(
                f"{chu}{r} {v}"
                + (
                    f" ra {kq}"
                    if kq != "(chưa có số)"
                    else " KHÔNG có số: Zero chưa tính được hàm này, mở bằng Excel rồi lưu lại thì mới có"
                )
            )
        i = j
    return ra


def _tinh(t: Tep, ct: str, trang: str) -> str:
    ct = ct if ct.startswith("=") else "=" + ct
    try:
        v = t.so.tinh(ct, trang)
    except LoiO as e:
        v = str(e)
    except KhongTinh as e:
        return f"{ct}: không tính được, {e}. Dùng hàm khác: SUM, SUMIFS, COUNTIFS, AVERAGE, SUMPRODUCT, VLOOKUP, IF, ROUND, VALUE..."
    return f"{ct} ra {chu_gia(v)}"


# ---------- Word, PowerPoint ----------
def doc_docx(duong: Path) -> list[str]:
    import docx
    from docx.table import Table

    try:
        tl = docx.Document(str(duong))
    except Exception as e:
        raise Loi(f"Không mở được {duong.name} ({type(e).__name__}).", "Mở bằng Word rồi lưu lại thành .docx.") from None

    def khoi(vat):
        for k in vat.iter_inner_content():
            if isinstance(k, Table):
                yield from _bang_chu([[_mot_dong(o.text) for o in d.cells] for d in k.rows])
            elif k.text.strip():
                kieu = (k.style.name if k.style else "") or ""
                bac = re.search(r"(?:Heading|Tiêu đề) (\d)", kieu)
                la_muc = "List" in kieu or k._p.pPr is not None and k._p.pPr.numPr is not None
                yield ("#" * int(bac[1]) + " " if bac else "# " if kieu == "Title" else "- " if la_muc else "") + k.text.strip()

    ra = list(khoi(tl))
    for ten, phan in (("Đầu trang", "header"), ("Chân trang", "footer")):
        chu = dict.fromkeys(d for s in tl.sections if not getattr(s, phan).is_linked_to_previous for d in khoi(getattr(s, phan)))
        if chu:
            ra.append(f"[{ten}] " + " / ".join(chu))
    if any("comments" in p.partname for p in tl.part.package.iter_parts()):
        ra.append("[Tệp có ghi chú bên lề, Zero chưa đọc phần đó]")
    if tl.element.body.xpath(".//w:ins|.//w:del"):
        ra.append("[Tệp đang có chỗ sửa theo dõi (track changes) chưa chốt, chữ ở trên có thể thiếu phần vừa thêm]")
    return ra


def _doc_pptx(duong: Path) -> list[str]:
    from pptx import Presentation

    try:
        tl = Presentation(str(duong))
    except Exception as e:
        raise Loi(f"Không mở được {duong.name} ({type(e).__name__}).", "Mở bằng PowerPoint rồi lưu lại thành .pptx.") from None

    def hinh(ds):
        for h in ds:
            if h.shape_type == 6:
                yield from hinh(h.shapes)
            elif getattr(h, "has_table", False) and h.has_table:
                yield from _bang_chu([[_mot_dong(o.text) for o in d.cells] for d in h.table.rows])
            elif h.has_text_frame:
                yield from (p.text.strip() for p in h.text_frame.paragraphs if p.text.strip())
            elif h.shape_type == 13:
                yield "[ảnh]"

    ra = []
    for i, s in enumerate(tl.slides, 1):
        ra += [f"## Trang chiếu {i}" + (" (đang ẩn)" if s._element.get("show") == "0" else ""), *hinh(s.shapes)]
        if s.has_notes_slide and (g := s.notes_slide.notes_text_frame) and g.text.strip():
            ra.append("[Ghi chú] " + _mot_dong(g.text))
    return ra


def _mot_dong(chu: str) -> str:
    return " / ".join(d.strip() for d in chu.splitlines() if d.strip())


def _bang_chu(dong: list[list[str]]) -> list[str]:
    ra = ["| " + " | ".join(d) + " |" for d in dong]
    return [*ra[:1], "|" + "---|" * len(dong[0]), *ra[1:]] if dong else []


_khoa_pdf = threading.Lock()  # PDFium chỉ chạy được một luồng


@contextmanager
def _mo_pdf(duong: Path):
    import pypdfium2 as pdfium

    with _khoa_pdf:
        try:
            tep = pdfium.PdfDocument(duong)
        except pdfium.PdfiumError as e:
            raise Loi("Không mở được tệp PDF này: tệp hỏng hoặc có mật khẩu.") from e
        try:
            yield tep
        finally:
            tep.close()


def doc_pdf(duong: Path) -> list[str | None]:
    """Chữ từng trang. None là trang chỉ có ảnh, máy không đọc được chữ. Tệp hỏng hay có mật khẩu thì báo lỗi."""
    import pypdfium2 as pdfium

    ra = []
    with _mo_pdf(duong) as tep:
        for trang in tep:
            o = trang.get_textpage()
            chu = re.sub("(?:\ufffe|\x02)\\s*", "", o.get_text_range()).replace("\r\n", "\n").strip()  # dấu nối của chữ bị ngắt ở cuối dòng
            ra.append(chu or (None if next(trang.get_objects([pdfium.raw.FPDF_PAGEOBJ_IMAGE]), None) else ""))
            o.close()
            trang.close()
    return ra


def nhin_pdf(duong: Path, trang: str) -> list[tuple[str, bytes]]:
    """Ảnh JPEG của vài trang, để nhìn PDF chụp, hình vẽ, bố cục bảng. `trang` là "3" hay "3-6", nhiều nhất bốn trang một lần."""
    if not (m := re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+)\s*)?", trang)):
        raise Loi('Với PDF, trang là số trang, như "3" hay "3-6".')
    ra = []
    with _mo_pdf(duong) as tep:
        tu, den = int(m[1]), int(m[2] or m[1])
        if not 1 <= tu <= den <= len(tep):
            raise Loi(f"Tệp có {len(tep)} trang, không có trang {trang}.")
        for i in range(tu, min(den, tu + 3) + 1):
            t, o = tep[i - 1], io.BytesIO()
            t.render(scale=1500 / max(t.get_size())).to_pil().convert("RGB").save(o, "JPEG", quality=82)
            ra.append((f"Trang {i} trên {len(tep)}." + (f" Còn tới trang {den}, gọi tiếp." if i == tu + 3 < den else ""), o.getvalue()))
            t.close()
    return ra


def _trang_chu(ten: str, dong: list[str], tu: int) -> str:
    if not dong:
        return f"# {ten}\nKhông có chữ nào trong tệp. Có thể toàn ảnh."
    ra, dai, i = [], 0, max(tu, 1)
    while i <= len(dong) and (not ra or dai + len(dong[i - 1]) < TRAN_CHU):
        ra.append(dong[i - 1][:TRAN_CHU])
        dai += len(ra[-1])
        i += 1
    return "\n".join(
        [
            f"# {ten} (đoạn {tu} tới {i - 1} trên {len(dong)})",
            *ra,
            *([f"… còn {len(dong) - i + 1} đoạn. Đọc tiếp với tu_dong={i}."] if i <= len(dong) else []),
        ]
    )
