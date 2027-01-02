"""Excel, csv, Word, PowerPoint thành dữ liệu để trang vẽ lại: chữ, bảng, ảnh, bố cục gần như bản gốc. Chỉ xem. Phần đọc cho model ở `doc_vp`."""

import re
import threading
from collections import Counter
from functools import lru_cache
from pathlib import Path

from openpyxl.styles.numbers import is_date_format

from . import doc_vp, ghi_vp
from .cong_thuc import KhongTinh, LoiO, la_so
from .loi import Loi

DONG, COT = 200, 100  # một lần gửi cho trang
TRAN = 15 * 1024 * 1024  # đọc tệp lớn hơn thì cả máy chủ phải đợi
_khoa_bang = threading.Lock()


def _vua(p: Path) -> str:
    if p.stat().st_size > TRAN:
        raise Loi("Tệp này lớn quá nên chưa xem được trên trang.", "Tải về rồi mở bằng Office.", 413)
    return str(p)


# ---------- bảng tính ----------
@lru_cache(maxsize=2)
def _mo_bang(duong: str, moc: str) -> doc_vp.Tep:
    return doc_vp.Tep(Path(duong))


def bang(p: Path, moc: str, trang: str = "", tu: int = 1) -> dict:
    with _khoa_bang:
        t = _mo_bang(_vua(p), moc)
        ds = [{"ten": k, "an": doc_vp._an(t, k), "dong": t.so.cuoi[k]} for k in t.so.o]
        ten = trang if trang in t.so.o else _trang_dau(p, t, [d["ten"] for d in ds if not d["an"] and d["dong"]] or [ds[0]["ten"]])
        ws, cuoi, tong = t.wb and t.wb[ten], t.so.cuoi[ten], max((c for _, c in t.so.o[ten]), default=0)
        cot, den, gop, che = min(tong, COT), min(tu + DONG - 1, cuoi), {}, set()
        for v in ws.merged_cells.ranges if ws else ():
            r1 = max(v.min_row, tu)  # ô gộp vắt qua chỗ chia trang: phần sau vẽ tiếp từ dòng đầu
            if r1 <= min(v.max_row, den) and v.min_col <= cot:
                gop[r1, v.min_col] = (min(v.max_col, cot) - v.min_col + 1, min(v.max_row, den) - r1 + 1)
                che |= {(r, c) for r in range(r1, min(v.max_row, den) + 1) for c in range(v.min_col, min(v.max_col, cot) + 1)} - {
                    (r1, v.min_col)
                }
        hang = [
            [r, [0 if (r, c) in che else _o(t, ws, ten, r, c, gop.get((r, c))) for c in range(1, cot + 1)]]
            for r in range(tu, den + 1)
            if not (ws and ws.row_dimensions[r].hidden)
        ]
        rong = [
            round(ws.column_dimensions[doc_vp.cot_chu(c)].width) if ws and doc_vp.cot_chu(c) in ws.column_dimensions else 0
            for c in range(1, cot + 1)
        ]
        return {
            "trang": ds,
            "ten": ten,
            "hang": hang,
            "rong": rong,
            "tiep": den + 1 if den < cuoi else 0,
            "cot_thieu": tong - cot,
            **_hinh_bang(t, ws, ten),
        }


def _trang_dau(p: Path, t: doc_vp.Tep, thay: list[str]) -> str:
    """Mở tệp mà chưa chọn trang: vào trang Zero vừa ghi, trong đó hay cả tệp thì trang có biểu đồ đứng trước. Không có gì để chọn thì trang đầu."""
    luc, ghi = ghi_vp.vua_ghi.get(str(p), (0, []))
    vua = [x for x in thay if x in ghi] if luc == p.stat().st_mtime_ns else []
    return next((x for x in vua or thay if t.wb and t.wb[x]._charts), vua[-1] if vua else thay[0])


def _hinh_bang(t: doc_vp.Tep, ws, trang: str) -> dict:
    """Biểu đồ trong trang tính, lấy số của chính nó để trang vẽ lại. `hinh`: số hình chưa vẽ được, chỉ xem trong Excel."""
    if not ws:
        return {"bieu_do": [], "hinh": 0}
    ve = [b for c in ws._charts if (b := _bieu_do(t, c, trang))]
    return {"bieu_do": ve, "hinh": len(ws._charts) - len(ve) + len(ws._images)}


def _bieu_do(t: doc_vp.Tep, c, trang: str) -> dict | None:
    def o(ref: str) -> list:
        tr, (r1, c1, r2, c2) = t.so.vung(ref, trang)
        return [t.so.gia(tr, r, k) for r in range(r1, min(r2, r1 + 200) + 1) for k in range(c1, min(c2, c1 + 200) + 1)]

    def nguon(x) -> str:
        return next((n.f for n in (getattr(x, "strRef", None), getattr(x, "numRef", None)) if n), "") if x else ""

    try:
        chuoi, nhan = [], []
        for s in c.ser:
            so = o(s.val.numRef.f)
            chuoi.append(
                {
                    "ten": str(o(nguon(s.tx))[0] or "") if nguon(s.tx) else str(s.tx.v or "") if s.tx else "",
                    "so": [v if la_so(v) and not isinstance(v, bool) else None for v in so],
                }
            )
            if not nhan and nguon(s.cat):
                nhan = [doc_vp.chu_gia(v, "") for v in o(nguon(s.cat))]
        tieu_de = "".join(r.t for d in c.title.tx.rich.p for r in d.r or []) if c.title and c.title.tx and c.title.tx.rich else ""
    except (KhongTinh, LoiO, AttributeError, IndexError, TypeError, ValueError):
        return None  # biểu đồ kiểu lạ, hay lấy số ở tệp khác
    dai = max((len(x["so"]) for x in chuoi), default=0)
    return (
        {
            "loai": "duong" if "Line" in type(c).__name__ or "Area" in type(c).__name__ else "cot",
            "tieu_de": tieu_de,
            "nhan": nhan or [str(i + 1) for i in range(dai)],
            "chuoi": chuoi,
        }
        if dai > 1
        else None
    )


def _o(t: doc_vp.Tep, ws, trang: str, r: int, c: int, gop: tuple | None):
    """Trống là None, còn lại [chữ, "p" số căn phải "t" số mà tệp không đặt dạng "d" đậm, số cột gộp, số dòng gộp]."""
    o = ws._cells.get((r, c)) if ws else None
    try:
        v = t.so.gia(trang, r, c)
    except LoiO as e:
        v = str(e)
    except KhongTinh:
        v = "(chưa có số)"
    if v is None and not gop:
        return None
    dang = o.number_format if o else ""
    chu = (
        v[:4000]
        if isinstance(v, str)
        else so_dep(v, dang)
        if la_so(v) and not isinstance(v, bool) and not (dang and is_date_format(dang))
        else doc_vp.chu_gia(v, dang)
    )
    kieu = ("" if isinstance(v, bool) or not la_so(v) else "pt" if dang in ("", "General") else "p") + (
        "d" if o is not None and o.has_style and o.font.b else ""
    )
    return [chu, kieu, *(gop or ())]


def so_dep(v, dang: str = "") -> str:
    """Số viết như dạng của ô, dấu chấm phần nghìn và dấu phẩy phần lẻ. Ô không đặt dạng thì không chen dấu phần nghìn: có thể là mã, là năm."""
    dang = dang.split(";")[0]
    so = re.search(r"[#0?][#0?,.]*", re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', lambda m: "x" * len(m[0]), dang))
    if not so or "General" in dang or "E+" in dang:
        v = round(v, 10)
        return (str(int(v)) if v == int(v) else repr(v)).replace(".", ",")
    truoc, mau, sau = dang[: so.start()], so[0], dang[so.end() :]
    le = len(mau.partition(".")[2])
    chu = f"{v * 100 if '%' in dang else v:{',' if ',' in mau.partition('.')[0] else ''}.{le}f}".translate(str.maketrans(",.", ".,"))
    sach = [
        re.sub(r'\[\$([^\]-]*)[^\]]*\]|\[[^\]]*\]|"([^"]*)"|\\(.)|[_*].', lambda m: m[1] or m[2] or m[3] or "", x) for x in (truoc, sau)
    ]
    return f"{sach[0]}{chu}{sach[1]}".strip()


# ---------- Word ----------
def word(p: Path) -> dict:
    import docx

    try:
        tl = docx.Document(_vua(p))
    except Loi:
        raise
    except Exception as e:
        raise Loi(f"Không mở được {p.name} ({type(e).__name__}).", "Mở bằng Word rồi lưu lại thành .docx.") from None
    dem, than = Counter(), tl.element.body
    chu_y = ["Tệp đang có chỗ sửa theo dõi chưa chốt, phần vừa thêm có thể chưa hiện ở đây."] if than.xpath(".//w:ins|.//w:del") else []
    return {"khoi": [k for v in tl.iter_inner_content() for k in _khoi(v, tl, dem)], "chu_y": chu_y}


def _khoi(vat, tl, dem) -> list[dict]:
    from docx.table import Table

    if isinstance(vat, Table):
        return [_bang_word(vat, tl, dem)]
    chu = []
    for r in vat.iter_inner_content():
        for con in getattr(r, "runs", [r]):
            f = con.font
            chu += [[ten, "a"] for ma in con._r.xpath(".//a:blip/@r:embed") if (ten := _anh(tl.part, ma))]
            if con.text:
                chu.append(
                    [
                        con.text,
                        ("d" if f.bold else "") + ("n" if f.italic else "") + ("g" if f.underline else "") + ("x" if f.strike else ""),
                    ]
                )
    kieu = (vat.style.name if vat.style else "") or ""
    bac = re.search(r"(?:Heading|Tiêu đề) (\d)", kieu)
    k = {"bac": min(int(bac[1]), 6) if bac else 1 if kieu == "Title" else 0, "chu": chu}
    if vat.alignment is not None and int(vat.alignment) in (1, 2):
        k["canh"] = ("giua", "phai")[int(vat.alignment) - 1]
    if muc := _muc(vat, kieu, tl, dem):
        k["muc"], k["lui"] = muc
    return [k] if chu else []


def _muc(vat, kieu: str, tl, dem) -> tuple[str, int] | None:
    """Dấu đầu dòng của một mục trong danh sách, và mức thụt vào. Số thứ tự Word không ghi sẵn nên phải đếm."""
    so = vat._p.pPr.numPr if vat._p.pPr is not None else None
    if so is None and vat.style is not None and vat.style.element.pPr is not None:
        so = vat.style.element.pPr.numPr
    if so is None or so.numId is None or not so.numId.val:
        return ("•", 0) if kieu.startswith("List") else None
    ma, lui = so.numId.val, so.ilvl.val if so.ilvl is not None else 0
    try:
        goc = tl.part.numbering_part.element
        khuon = goc.xpath(f'./w:num[@w:numId="{ma}"]/w:abstractNumId/@w:val')[0]
        cap = f'./w:abstractNum[@w:abstractNumId="{khuon}"]/w:lvl[@w:ilvl="{lui}"]'
        dang, mau = goc.xpath(cap + "/w:numFmt/@w:val")[0], goc.xpath(cap + "/w:lvlText/@w:val")[0]
    except (IndexError, KeyError, NotImplementedError):
        dang, mau = "bullet", ""
    dem[ma, lui] += 1
    for k in [k for k in dem if k[0] == ma and k[1] > lui]:
        del dem[k]
    return (
        "•"
        if dang == "bullet"
        else re.sub(r"%(\d)", lambda m: _dem_kieu(dem[ma, int(m[1]) - 1] or 1, dang if int(m[1]) - 1 == lui else "decimal"), mau)
    ), lui


def _dem_kieu(n: int, dang: str) -> str:
    if dang.endswith("Letter"):
        chu = chr(96 + (n - 1) % 26 + 1) * ((n - 1) // 26 + 1)
        return chu.upper() if dang.startswith("upper") else chu
    if dang.endswith("Roman"):
        ra = ""
        for so, ky in ((100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
            ra, n = ra + ky * (n // so), n % so
        return ra.upper() if dang.startswith("upper") else ra
    return str(n)


def _bang_word(b, tl, dem) -> dict:
    luoi, da, dong = [[o._tc for o in d.cells] for d in b.rows], set(), []
    for i, d in enumerate(b.rows):
        hang = []
        for j, o in enumerate(d.cells):
            if o._tc in da:  # ô gộp: python-docx trả cùng một ô ở mọi chỗ nó phủ
                continue
            da.add(o._tc)
            hang.append(
                {
                    "khoi": [k for v in o.iter_inner_content() for k in _khoi(v, tl, dem)],
                    "gop": [luoi[i].count(o._tc), sum(1 for x in luoi[i:] if j < len(x) and x[j] is o._tc)],
                }
            )
        dong.append(hang)
    return {"bang": dong}


def _anh(phan, ma: str) -> str:
    """Tên ảnh nằm trong tệp, để trang xin riêng. Ảnh nối ra ngoài thì bỏ."""
    try:
        return str(phan.rels[ma].target_part.partname).lstrip("/")
    except (KeyError, ValueError):
        return ""


# ---------- PowerPoint ----------
def slide(p: Path) -> dict:
    from pptx import Presentation

    try:
        tl = Presentation(_vua(p))
    except Loi:
        raise
    except Exception as e:
        raise Loi(f"Không mở được {p.name} ({type(e).__name__}).", "Mở bằng PowerPoint rồi lưu lại thành .pptx.") from None
    w, cao = tl.slide_width, tl.slide_height
    ra = []
    for s in tl.slides:
        ghi = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide and s.notes_slide.notes_text_frame else ""
        hinh = [h for v in s.shapes for h in _hinh(v, s.part, (0, 0, 1, 1))]
        for h in hinh:
            h["o"] = [
                round(h["o"][0] / w * 100, 2),
                round(h["o"][1] / cao * 100, 2),
                round(h["o"][2] / w * 100, 2),
                round(h["o"][3] / cao * 100, 2),
            ]
        ra.append({"hinh": hinh, "ghi": ghi, "an": s._element.get("show") == "0"})
    return {"trang": ra, "rong": w / 12700, "ty_le": round(w / cao, 4)}


def _hinh(h, phan, khung: tuple) -> list[dict]:
    """Một hình thành các ô có chỗ đứng. `khung`: (dời x, dời y, co x, co y) của nhóm chứa nó."""
    dx, dy, sx, sy = khung
    x, y, w, cao = (v or 0 for v in (h.left, h.top, h.width, h.height))
    cho = [dx + x * sx, dy + y * sy, w * sx, cao * sy]
    if h.shape_type == 6:
        g = h._element.grpSpPr.find(".//{*}xfrm")
        con, co = (g.find("{*}chOff"), g.find("{*}chExt")) if g is not None else (None, None)
        if con is None or co is None:
            return [k for v in h.shapes for k in _hinh(v, phan, khung)]
        tx, ty = cho[2] / (int(co.get("cx")) or 1), cho[3] / (int(co.get("cy")) or 1)
        return [k for v in h.shapes for k in _hinh(v, phan, (cho[0] - int(con.get("x")) * tx, cho[1] - int(con.get("y")) * ty, tx, ty))]
    if getattr(h, "has_table", False) and h.has_table:
        return [{"o": cho, "bang": [[o.text for o in d.cells] for d in h.table.rows]}]
    if getattr(h, "has_chart", False) and h.has_chart:
        ten = h.chart.chart_title.text_frame.text if h.chart.has_title and h.chart.chart_title.has_text_frame else ""
        return [{"o": cho, "doan": [{"chu": [[f"[Biểu đồ] {ten}".strip(), "n"]], "co": 14}]}]
    ra = [{"o": cho, "anh": ten} for ma in h._element.xpath(".//a:blip/@r:embed")[:1] if (ten := _anh(phan, ma))]
    if h.has_text_frame and h.text_frame.text.strip():
        ra.append(
            {
                "o": cho,
                "doan": _doan(h),
                **({"neo": neo} if (neo := {"ctr": "giua", "b": "duoi"}.get(next(iter(_doi(h, "a:bodyPr/@anchor")), ""))) else {}),
            }
        )
    return ra


def _doan(h) -> list[dict]:
    loai = h.placeholder_format.type if h.is_placeholder else None
    co_gian = h._element.xpath(".//a:normAutofit/@fontScale")
    ty, nen = int(co_gian[0]) / 100_000 if co_gian else 1, _khuon(h, loai)
    ra = []
    for d in h.text_frame.paragraphs:
        chu = [[r.text, ("d" if r.font.bold else "") + ("n" if r.font.italic else "")] for r in d.runs if r.text]
        goc = [
            x for x in (d._p.pPr, *(n.find(f"{{*}}lvl{d.level + 1}pPr") for n in nen)) if x is not None
        ]  # của chính đoạn, rồi tới các khuôn nó theo
        co = next((r.font.size.pt for r in d.runs if r.font.size), None) or next(
            (int(v.get("sz")) / 100 for x in goc for v in x.iterfind("{*}defRPr") if v.get("sz")), 18
        )
        k = {"chu": chu or [["", ""]], "co": round(co * ty, 1)}
        if d.level:
            k["lui"] = d.level
        if chu and next(
            (b.tag.endswith(("}buChar", "}buAutoNum")) for x in goc for b in x if b.tag.endswith(("}buNone", "}buChar", "}buAutoNum"))),
            False,
        ):
            k["cham"] = True
        if canh := {"ctr": "giua", "r": "phai"}.get(next((x.get("algn") for x in goc if x.get("algn")), "")):
            k["canh"] = canh
        ra.append(k)
    return ra


def _khuon(h, loai) -> list:
    """Các danh sách kiểu chữ một ô trong slide thừa hưởng, gần trước xa sau: chính nó, ô cùng loại ở bố cục, ở bản gốc, rồi kiểu chung của bản gốc."""
    ra = _doi(h, "a:lstStyle")
    if loai is not None:
        cuoi = h
        while (o := getattr(cuoi, "_base_placeholder", None)) is not None:
            cuoi = o
        goc = getattr(cuoi.part, "slide_layout", None)
        goc = goc.slide_master if goc else getattr(cuoi.part, "slide_master", None)
        ra += goc._element.xpath("./p:txStyles/p:" + ("titleStyle" if loai in (1, 3) else "bodyStyle")) if goc is not None else []
    return ra


def _doi(h, tim: str) -> list:
    """Một thứ trong phần chữ của ô, rồi của các ô khuôn nó thừa hưởng."""
    ra = []
    while h is not None:
        ra += h._element.xpath("./p:txBody/" + tim)
        h = getattr(h, "_base_placeholder", None) if h.is_placeholder else None
    return ra
