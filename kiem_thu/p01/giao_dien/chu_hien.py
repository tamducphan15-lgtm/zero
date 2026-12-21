"""Chỗ khai DUY NHẤT của mọi chữ Zero hiện cho người dùng, và bộ quét mã nội bộ (câu 160, bài T1.33).

Chữ hiện cho người dùng nằm ở đâu thì khai ở `NGUON`:
- trang và mảnh giao diện: tệp `.html`, `.js` dưới `web\\`, và trang `.html` đặt cạnh đường của một phần dưới `may_chu\\`;
- câu trả cho người dùng viết trong code Python: hằng tên `CAU_...` ở đầu tệp, dưới `may_chu\\` và `loi\\`;
- trang dựng ngay trong code Python của `may_chu\\`: chuỗi nào có thẻ HTML.
Phần sau thêm tin báo, thẻ, lời báo lỗi thì viết thành hằng `CAU_...` hoặc đặt trong tệp giao diện: bộ quét tự thấy.
Trang chi tiết cho người làm phần mềm ghi chữ `cho_ky_thuat` trong năm dòng đầu của tệp thì được miễn.

Giới hạn phải biết: bộ quét đọc chữ viết sẵn trong tệp. Chữ ghép lúc chạy từ dữ liệu (ví dụ trang hiện thẳng một ô
của câu trả lời JSON) thì nó không thấy.
"""

from __future__ import annotations

import ast
import re
from html.parser import HTMLParser
from pathlib import Path

# (thư mục gốc, mẫu tệp, cách đọc)
NGUON = (
    ("web", "**/*.html", "html"),
    ("web", "**/*.js", "js"),
    ("may_chu", "**/*.html", "html"),
    ("may_chu", "**/*.py", "py"),
    ("loi", "**/*.py", "py_cau"),
)
DAU_MIEN = "cho_ky_thuat"
O_HIEN = ("placeholder", "title", "alt", "aria-label", "value")

_MA_BAI = re.compile(r"\b[TK]\d{1,2}\.\d{1,3}\b")
_MA_NGUYEN_LY = re.compile(r"\b[PCF]\d{1,2}(?:\.\d{1,2})?\b")
_SO_CHAM_SO = re.compile(r"(?<![\w.,])(\d{1,2})\.(\d{1,3})(?![\w]|[.,]\d)")
_TEN_GACH_DUOI = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b")
_LOI_GOI = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\(\)")
_HARNESS = re.compile(r"harness", re.IGNORECASE)
_CHUOI_JS = re.compile(r"""'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`""")
_CHEN_JS = re.compile(r"\$\{[^}]*\}")
_CHU_VIET = re.compile(r"[À-ỹ]")
_O_KHUON = re.compile(r"\{[a-z_]+\}")  # ô chờ điền của `str.format` trong khuôn trang viết bằng Python


def doc_ma_tinh_nang(goc: Path) -> set[str]:
    """Mọi mã tính năng (LỚN và nhỏ) của bảng gốc, dạng `30.14`."""
    ma = set()
    for ten in ("phu-tinh-nang.tsv", "phu-tinh-nang-nho.tsv"):
        for dong in (goc / ten).read_text(encoding="utf-8").splitlines()[1:]:
            o = dong.split("\t", 1)[0].strip()
            if re.fullmatch(r"\d{1,2}\.\d{1,3}", o):
                ma.add(o)
    return ma


def ma_noi_bo(chu: str, ma_tinh_nang: set[str]) -> list[str]:
    """Các mã nội bộ lọt trong một đoạn chữ: mã bài kiểm, mã Nguyên lý, mã tính năng, tên hàm, tên bảng, mã trạng
    thái (tên có gạch dưới), và chữ Harness."""
    thay = [m.group(0) for m in _MA_BAI.finditer(chu)]
    thay += [m.group(0) for m in _MA_NGUYEN_LY.finditer(chu)]
    for m in _SO_CHAM_SO.finditer(chu):
        if m.group(0) in ma_tinh_nang or f"{int(m.group(1)):02d}.{m.group(2)}" in ma_tinh_nang:
            thay.append(m.group(0))
    thay += [m.group(0) for m in _TEN_GACH_DUOI.finditer(chu)]
    thay += [m.group(0) for m in _LOI_GOI.finditer(chu)]
    thay += [m.group(0) for m in _HARNESS.finditer(chu)]
    return sorted(set(thay))


def chu_trong_js(ma: str) -> list[str]:
    """Chuỗi trong code JS mà là câu chữ (có dấu tiếng Việt và có khoảng trắng); phần chèn `${...}` được bỏ."""
    ra = []
    for m in _CHUOI_JS.finditer(ma):
        s = _CHEN_JS.sub(" ", next(g for g in m.groups() if g is not None))
        # Có dấu của code (ngoặc nhọn, chấm phẩy, mũi tên) thì đó là code bị bắt nhầm cặp nháy, không phải câu chữ.
        if _CHU_VIET.search(s) and " " in s.strip() and not re.search(r"[{};]|=>", s):
            ra.append(s.strip())
    return ra


class _DocHtml(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.chu: list[str] = []
        self._trong: str | None = None

    def handle_starttag(self, the, o):
        if the in ("script", "style"):
            self._trong = the
        self.chu += [v for k, v in o if k in O_HIEN and v and v.strip()]

    def handle_endtag(self, the):
        if the == self._trong:
            self._trong = None

    def handle_data(self, d):
        if self._trong == "script":
            self.chu += chu_trong_js(d)
        elif self._trong is None and d.strip():
            self.chu.append(" ".join(d.split()))


def chu_trong_html(ma: str) -> list[str]:
    doc = _DocHtml()
    doc.feed(ma)
    doc.close()
    return doc.chu


def _gia_tri_chuoi(nut: ast.expr) -> str | None:
    """Chuỗi viết sẵn: hằng, hai hằng cộng nhau, chuỗi f (phần chèn thay bằng khoảng trắng)."""
    if isinstance(nut, ast.Constant) and isinstance(nut.value, str):
        return nut.value
    if isinstance(nut, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) and isinstance(v.value, str) else " " for v in nut.values)
    if isinstance(nut, ast.BinOp) and isinstance(nut.op, ast.Add):
        a, b = _gia_tri_chuoi(nut.left), _gia_tri_chuoi(nut.right)
        return a + b if a is not None and b is not None else None
    return None


def chu_trong_py(ma: str, ca_trang: bool) -> list[str]:
    cay = ast.parse(ma)
    ra = []
    for nut in cay.body:
        dich = nut.targets if isinstance(nut, ast.Assign) else [nut.target] if isinstance(nut, ast.AnnAssign) else []
        if any(isinstance(d, ast.Name) and d.id.startswith("CAU_") for d in dich) and nut.value is not None:
            s = _gia_tri_chuoi(nut.value)
            if s:
                ra.append(s)
    if ca_trang:
        chu_giai = set()  # lời chú đầu mô-đun, lớp, hàm là chữ cho người viết code, không hiện cho người dùng
        for nut in ast.walk(cay):
            if isinstance(nut, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and nut.body:
                dau = nut.body[0]
                if isinstance(dau, ast.Expr) and isinstance(dau.value, ast.Constant):
                    chu_giai.add(id(dau.value))
        for nut in ast.walk(cay):
            if id(nut) in chu_giai or not isinstance(nut, (ast.Constant, ast.JoinedStr)):
                continue
            s = _gia_tri_chuoi(nut)
            if s and re.search(r"</[a-zA-Z][a-zA-Z0-9]*>", s):  # có thẻ đóng: một mảnh trang
                # Mảnh trang cắt giữa chừng một đoạn script thì phần code lọt ra thành chữ: bỏ đoạn mang dấu của code.
                ra += [c for c in chu_trong_html(_O_KHUON.sub(" ", s)) if not re.search(r"[{};]|=>", c)]
    return ra


def gom_chu(kho: Path) -> list[tuple[str, str]]:
    """Mọi chữ hiện cho người dùng: (tệp, đoạn chữ). Tệp mang dấu miễn thì bỏ qua."""
    ra: list[tuple[str, str]] = []
    for goc, mau, cach in NGUON:
        for tep in sorted((kho / goc).glob(mau)) if (kho / goc).is_dir() else []:
            ma = tep.read_text(encoding="utf-8")
            if DAU_MIEN in "\n".join(ma.splitlines()[:5]):
                continue
            ten = tep.relative_to(kho).as_posix()
            if cach == "html":
                chu = chu_trong_html(ma)
            elif cach == "js":
                chu = chu_trong_js(ma)
            else:
                chu = chu_trong_py(ma, ca_trang=cach == "py")
            ra += [(ten, c) for c in chu]
    return ra


def quet_chu(kho: Path, ma_tinh_nang: set[str]) -> list[str]:
    """Dòng lỗi cho từng đoạn chữ có mã nội bộ."""
    loi = []
    for ten, chu in gom_chu(kho):
        ma = ma_noi_bo(chu, ma_tinh_nang)
        if ma:
            loi.append(f"{ten}: {', '.join(ma)} trong \"{chu[:80]}\"")
    return loi
