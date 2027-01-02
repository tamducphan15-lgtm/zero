"""Ghi xlsx, docx. Sửa xlsx đang có thì vá thẳng vào XML của trang tính bên trong tệp: mọi thứ không đụng tới (định dạng, biểu đồ, macro, trang khác) giữ nguyên từng byte."""

import io
import os
import re
import tempfile
import zipfile
from copy import deepcopy
from datetime import datetime
from pathlib import Path

import openpyxl
from lxml import etree
from openpyxl.formula.translate import Translator
from openpyxl.formula.tokenizer import Token, Tokenizer
from openpyxl.styles.numbers import BUILTIN_FORMATS_REVERSE, is_date_format
from openpyxl.utils import get_column_letter as cot_chu
from openpyxl.utils import range_boundaries
from openpyxl.utils.cell import coordinate_from_string, column_index_from_string
from openpyxl.utils.datetime import to_excel

from . import doc_vp, kho
from .cong_thuc import KhongTinh, LoiO, So
from .loi import Loi

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
G = "http://schemas.openxmlformats.org/package/2006/relationships"
LOAI_TRANG = "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"
CAN = {"trai": "left", "giua": "center", "phai": "right"}


def q(ten: str) -> str:
    return f"{{{M}}}{ten}"


vua_ghi: dict[
    str, tuple[int, list[str]]
] = {}  # tệp → (giờ sửa, các trang tính vừa ghi): mở xem thì vào đúng trang đó. Ai sửa tệp sau đó thì giờ lệch, coi như không có


def ghi_bang(goc: Path, duong: Path, viec: list[dict]) -> str:
    """Mỗi việc: {trang, o, dong, dinh_dang}. Trả về đúng những dòng vừa ghi, đọc lại từ đĩa."""
    ten = duong.relative_to(goc).as_posix()
    if duong.suffix.lower() not in (".xlsx", ".xlsm"):
        raise Loi("ghi_bang chỉ ghi tệp .xlsx, .xlsm.", "Đổi tên tệp thành .xlsx. Cần csv thì dùng Write.")
    if not viec:
        raise Loi("Chưa có gì để ghi.")
    moi = not duong.exists()
    b = _Ban(None if moi else duong)
    vung = [b.lam(v) for v in viec]
    thay_tep(duong, b.dong_goi())
    vua_ghi[str(duong)] = duong.stat().st_mtime_ns, list(dict.fromkeys(v[0] for v in vung))
    t = doc_vp.Tep(duong)
    ra = [f"Đã {'tạo' if moi else 'sửa'} {ten}. Đọc lại từ đĩa:", *doc_vp.so_luoc(t)[1:]]
    con = 8000
    for trang in dict.fromkeys(v[0] for v in vung):
        ra.append(f'\n## Trang "{trang}", các dòng vừa ghi')
        for _, r1, r2 in (v for v in vung if v[0] == trang):
            dong, toi = doc_vp.hang(t, trang, r1, r2, max(con, 1500))
            con -= sum(map(len, dong))
            ra += dong + ([f"… đã ghi tới dòng {r2}, không in lại hết"] if toi <= r2 else [])
        ra += doc_vp.dang_chu_y(t, trang)
    lai = _Ban(duong)
    for v, (trang, r1, _) in zip(viec, vung):
        if (v.get("dinh_dang") or {}).get("so"):
            o = str(v.get("o") or f"A{r1}").upper().replace("$", "").split(":")[0]
            ra += [
                f"Dạng số ở {trang}!{o} đọc lại từ đĩa: {lai._dang_so(c.get('s'))}"
                for c in lai.mo(lai.trang[trang]).iter(q("c"))
                if c.get("r") == o
            ]
    return "\n".join(ra)


def thay_tep(duong: Path, tho: bytes) -> None:
    """Ghi ra tệp tạm rồi đổi tên, nên hỏng giữa chừng thì tệp cũ còn nguyên."""
    duong.parent.mkdir(parents=True, exist_ok=True)
    so, tam = tempfile.mkstemp(dir=duong.parent, suffix=".tam")
    try:
        with os.fdopen(so, "wb") as f:
            f.write(tho)
        kho.doi_cho(tam, duong)
    except PermissionError:
        raise Loi(
            f"Không ghi được {duong.name} vì đang mở ở chương trình khác.",
            "Đóng tệp đó trong Excel hay Word rồi làm lại, hoặc ghi ra tên khác.",
        ) from None
    finally:
        Path(tam).unlink(missing_ok=True)


class _Ban:
    """Một tệp xlsx đang sửa trong bộ nhớ: các phần XML đã mở, phần không mở thì chép nguyên."""

    def __init__(self, duong: Path | None):
        if duong:
            tho = duong.read_bytes()
        else:
            trong = io.BytesIO()
            wb = openpyxl.Workbook()
            wb.active.title = "zero tam"
            wb.save(trong)
            tho = trong.getvalue()
        try:
            with zipfile.ZipFile(io.BytesIO(tho)) as z:
                self.phan = {i: z.read(i) for i in z.infolist()}
        except zipfile.BadZipFile:
            raise Loi(
                f"Không mở được {duong.name}: tệp hỏng hoặc có mật khẩu.", "Mở bằng Excel, bỏ mật khẩu, lưu lại thành .xlsx."
            ) from None
        self.ten = {i.filename: i for i in self.phan}
        self.xml: dict[str, etree._Element] = {}
        self.luc_mo: dict[str, bytes] = {}
        self.doi: set[tuple[str, int, int]] = set()  # ô đã đổi giá trị
        self.kieu: dict[tuple, int] = {}
        self.moi = duong is None
        self.sach = self.mo("xl/workbook.xml")
        noi = {n.get("Id"): n.get("Target") for n in self.mo("xl/_rels/workbook.xml.rels")}
        self.trang = {
            t.get("name"): "xl/" + noi[t.get(f"{{{R}}}id")].removeprefix("/xl/")
            for t in self.sach.find(q("sheets"))
            if "worksheets" in noi[t.get(f"{{{R}}}id")]
        }

    def mo(self, ten: str) -> etree._Element:
        if ten not in self.xml:
            self.xml[ten] = etree.fromstring(self.phan[self.ten[ten]])
            self.luc_mo[ten] = etree.tostring(self.xml[ten])
        return self.xml[ten]

    # ---------- một việc ----------
    def lam(self, v: dict) -> tuple[str, int, int]:
        dong, dd = v.get("dong") or [], v.get("dinh_dang") or {}
        if not all(isinstance(d, list) for d in dong):
            raise Loi('`dong` là danh sách các dòng, mỗi dòng là một danh sách ô. Ví dụ: [["Tổng", null, "=SUM(C2:C9)"]].')
        ten = (v.get("trang") or "").strip() or next((t for t in self.trang if t != "zero tam"), "Trang 1")
        ten = next((t for t in self.trang if t.lower() == ten.lower()), ten)
        la_moi = ten not in self.trang
        if la_moi:
            self._them_trang(ten, dong)
        tam = self.mo(self.trang[ten])
        dl = tam.find(q("sheetData"))
        if v.get("o"):
            try:
                c1, r1, c2, r2 = range_boundaries(str(v["o"]).upper().replace("$", ""))
                if None in (c1, r1, c2, r2):
                    raise ValueError
            except (ValueError, TypeError):
                raise Loi(f'Không hiểu ô "{v["o"]}".', "Viết như B12, hoặc A1:F1 khi chỉ đổi định dạng.") from None
        else:
            co = [d for d in dl if any(o.find(q("v")) is not None or o.find(q("f")) is not None or o.find(q("is")) is not None for o in d)]
            c1, r1 = 1, int(co[-1].get("r")) + 1 if co else 1
            r2, c2 = r1, c1
        if dong:
            r2, c2 = r1 + len(dong) - 1, c1 + max(map(len, dong)) - 1
        elif not dd:
            raise Loi("Việc này không có `dong` cũng không có `dinh_dang`.")
        self._chan_o_gop(tam, ten, r1, c1, dong)
        self._tach_cong_thuc_chung(tam)
        hang = {int(d.get("r")): d for d in dl}
        for i, r in enumerate(range(r1, r2 + 1)):
            d = hang.get(r)
            if d is None:
                d = etree.Element(q("row"), r=str(r))
                sau = next((x for x in dl if int(x.get("r")) > r), None)
                dl.append(d) if sau is None else sau.addprevious(d)
                hang[r] = d
            d.attrib.pop("spans", None)
            for c in range(c1, c2 + 1):
                gia = dong[i][c - c1] if dong and c - c1 < len(dong[i]) else None
                if gia is not None or dd:
                    dau = la_moi and i == 0 and len(dong) > 1
                    self._ghi_o(ten, hang, d, r, c, gia, {"dam": True, "nen": "EFEFEF", **dd} if dau else dd)
        if (kich := tam.find(q("dimension"))) is not None:
            tam.remove(kich)
        return ten, r1, r2

    def _ghi_o(self, trang: str, hang: dict, d, r: int, c: int, gia, dd: dict) -> None:
        ten_o = f"{cot_chu(c)}{r}"
        o = next((x for x in d if x.get("r") == ten_o), None)
        if o is None:
            o = etree.Element(q("c"), r=ten_o)
            sau = next((x for x in d if column_index_from_string(coordinate_from_string(x.get("r"))[0]) > c), None)
            d.append(o) if sau is None else sau.addprevious(o)
            tren = hang.get(r - 1)
            tren = next((x for x in tren if x.get("r") == f"{cot_chu(c)}{r - 1}"), None) if tren is not None and gia is not None else None
            if tren is not None and tren.get("s") and r > 2:  # dòng thêm vào dưới bảng thì mang định dạng của dòng ngay trên
                o.set("s", tren.get("s"))
        if gia is not None:
            for con in list(o):
                o.remove(con)
            o.attrib.pop("t", None)
            self.doi.add((trang, r, c))
            if isinstance(gia, str) and (m := re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d):(\d\d)(?::\d\d)?)?", gia)):
                try:
                    luc = datetime(*(int(x) for x in m.groups(default=0)))
                except ValueError:
                    luc = None
                if luc:
                    if not is_date_format(dd.get("so") or self._dang_so(o.get("s"))):  # dạng số chung của cả khối không dành cho cột ngày
                        dd = {**dd, "so": "dd/mm/yyyy" + (" hh:mm" if m[4] else "")}
                    gia = to_excel(luc)
            if isinstance(gia, str) and gia.startswith("=") and len(gia) > 1:
                etree.SubElement(o, q("f")).text = _kieu_excel(gia[1:])
            elif isinstance(gia, bool):
                o.set("t", "b")
                etree.SubElement(o, q("v")).text = str(int(gia))
            elif isinstance(gia, int | float):
                etree.SubElement(o, q("v")).text = repr(gia)
            elif gia != "":
                o.set("t", "inlineStr")
                chu = etree.SubElement(etree.SubElement(o, q("is")), q("t"))
                chu.text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(gia))[:32767]
                chu.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        if dd:
            o.set("s", str(self._kieu_moi(int(o.get("s") or 0), dd)))

    def _chan_o_gop(self, tam, ten: str, r1: int, c1: int, dong: list) -> None:
        for g in tam.iterfind(f"{q('mergeCells')}/{q('mergeCell')}"):
            a, b, c, d = range_boundaries(g.get("ref"))
            for i, ds in enumerate(dong):
                for j, gia in enumerate(ds):
                    r, k = r1 + i, c1 + j
                    if gia not in (None, "") and b <= r <= d and a <= k <= c and (r, k) != (b, a):
                        raise Loi(
                            f'Ô {cot_chu(k)}{r} ở trang "{ten}" nằm trong ô gộp {g.get("ref")}.',
                            f"Ghi vào {cot_chu(a)}{b}, hoặc chọn dòng khác.",
                        )

    def _tach_cong_thuc_chung(self, tam) -> None:
        """Excel cho nhiều ô dùng chung một công thức viết ở ô đầu. Sửa ô đầu là hỏng cả nhóm, nên viết riêng ra từng ô trước."""
        goc = {}
        for f in tam.iter(q("f")):
            if f.get("t") == "shared" and f.text:
                goc[f.get("si")] = ("=" + f.text, f.getparent().get("r"))
        for f in list(tam.iter(q("f"))):
            if f.get("t") == "shared" and f.get("si") in goc:
                ct, o = goc[f.get("si")]
                f.text = Translator(ct, o).translate_formula(f.getparent().get("r"))[1:]
                f.attrib.clear()

    # ---------- định dạng ----------
    def _dang_so(self, s: str | None) -> str:
        k = self.mo("xl/styles.xml")
        ma = k.find(q("cellXfs"))[int(s or 0)].get("numFmtId") or "0"
        rieng = k.find(f"{q('numFmts')}/{q('numFmt')}[@numFmtId='{ma}']")
        return rieng.get("formatCode") if rieng is not None else openpyxl.styles.numbers.BUILTIN_FORMATS.get(int(ma), "General")

    def _kieu_moi(self, goc: int, dd: dict) -> int:
        khoa = (goc, *sorted((k, str(v)) for k, v in dd.items()))
        if khoa in self.kieu:
            return self.kieu[khoa]
        k = self.mo("xl/styles.xml")
        cac = k.find(q("cellXfs"))
        x = deepcopy(cac[goc])

        def them(nhom: str, vat) -> str:
            ds = k.find(q(nhom))
            ds.append(vat)
            ds.set("count", str(len(ds)))
            return str(len(ds) - 1)

        if {"dam", "nghieng", "mau_chu"} & dd.keys():
            f = deepcopy(k.find(q("fonts"))[int(x.get("fontId") or 0)])
            for ten, co in (("i", dd.get("nghieng")), ("b", dd.get("dam"))):
                if co is not None:
                    for cu in f.findall(q(ten)):
                        f.remove(cu)
                    if co:
                        f.insert(0, etree.Element(q(ten)))
            if m := _mau(dd.get("mau_chu")):
                for cu in f.findall(q("color")):
                    f.remove(cu)
                cho = next((i for i, n in enumerate(f) if etree.QName(n).localname in ("name", "family", "charset", "scheme")), len(f))
                f.insert(cho, etree.Element(q("color"), rgb="FF" + m))
            x.set("fontId", them("fonts", f))
            x.set("applyFont", "1")
        if m := _mau(dd.get("nen")):
            f = etree.Element(q("fill"))
            p = etree.SubElement(f, q("patternFill"), patternType="solid")
            etree.SubElement(p, q("fgColor"), rgb="FF" + m)
            x.set("fillId", them("fills", f))
            x.set("applyFill", "1")
        if so := dd.get("so"):
            x.set("numFmtId", str(self._ma_so(so)))
            x.set("applyNumberFormat", "1")
        if dd.get("can") in CAN or dd.get("xuong_dong"):
            c = x.find(q("alignment"))
            if c is None:
                c = etree.Element(q("alignment"))
                x.insert(0, c)
            if dd.get("can") in CAN:
                c.set("horizontal", CAN[dd["can"]])
            if dd.get("xuong_dong"):
                c.set("wrapText", "1")
            x.set("applyAlignment", "1")
        self.kieu[khoa] = int(them("cellXfs", x))
        return self.kieu[khoa]

    def _ma_so(self, dang: str) -> int:
        if dang in BUILTIN_FORMATS_REVERSE:
            return BUILTIN_FORMATS_REVERSE[dang]
        k = self.mo("xl/styles.xml")
        ds = k.find(q("numFmts"))
        if ds is None:
            ds = etree.Element(q("numFmts"))
            k.insert(0, ds)
        if (co := ds.find(f"{q('numFmt')}[@formatCode={_nhay(dang)}]")) is not None:
            return int(co.get("numFmtId"))
        ma = max([163, *(int(n.get("numFmtId")) for n in ds)]) + 1
        etree.SubElement(ds, q("numFmt"), numFmtId=str(ma), formatCode=dang)
        ds.set("count", str(len(ds)))
        return ma

    # ---------- trang mới ----------
    def _them_trang(self, ten: str, dong: list) -> None:
        if len(ten) > 31 or re.search(r"[\[\]:*?/\\]", ten):
            raise Loi(f'Tên trang "{ten}" Excel không nhận.', "Tối đa 31 chữ, không có [ ] : * ? / \\")
        rong = [
            min(
                60,
                max(
                    8, *(len(str(d[c])) + 2 if c < len(d) and d[c] is not None and not str(d[c]).startswith("=") else 0 for d in dong[:200])
                ),
            )
            for c in range(max(map(len, dong), default=0))
        ]
        wb = openpyxl.Workbook()
        for i, k in enumerate(rong, 1):
            wb.active.column_dimensions[cot_chu(i)].width = max(k, 12)
        if len(dong) > 1:
            wb.active.freeze_panes = "A2"
        tam = io.BytesIO()
        wb.save(tam)
        xml = zipfile.ZipFile(tam).read("xl/worksheets/sheet1.xml")
        ds = self.sach.find(q("sheets"))
        if self.moi and "zero tam" in self.trang:  # tệp mới: dùng luôn trang trống có sẵn
            ds[0].set("name", ten)
            self.trang[ten] = self.trang.pop("zero tam")
            self.xml[self.trang[ten]] = etree.fromstring(xml)
            return
        so = max(int(m[1]) for n in self.ten if (m := re.search(r"worksheets/sheet(\d+)\.xml$", n))) + 1
        phan, noi = f"xl/worksheets/sheet{so}.xml", self.mo("xl/_rels/workbook.xml.rels")
        ma = f"rIdZero{so}"
        etree.SubElement(noi, f"{{{G}}}Relationship", Id=ma, Type=f"{R}/worksheet", Target=f"worksheets/sheet{so}.xml")
        etree.SubElement(
            self.mo("[Content_Types].xml"),
            "{http://schemas.openxmlformats.org/package/2006/content-types}Override",
            PartName="/" + phan,
            ContentType=LOAI_TRANG,
        )
        etree.SubElement(ds, q("sheet"), {"name": ten, "sheetId": str(max(int(t.get("sheetId")) for t in ds) + 1), f"{{{R}}}id": ma})
        self.ten[phan] = zipfile.ZipInfo(phan)
        self.trang[ten], self.xml[phan] = phan, etree.fromstring(xml)

    # ---------- đóng gói ----------
    def _goi(self) -> bytes:
        doi = {t: v for t, v in self.xml.items() if t not in self.luc_mo or etree.tostring(v) != self.luc_mo[t]}
        ra = io.BytesIO()
        with zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as z:
            for ten, tin in self.ten.items():
                z.writestr(
                    tin.filename,
                    etree.tostring(doi[ten], xml_declaration=True, encoding="UTF-8", standalone=True) if ten in doi else self.phan[tin],
                )
        return ra.getvalue()

    def dong_goi(self) -> bytes:
        self._bo_chuoi_tinh()
        self._tinh_lai()
        return self._goi()

    def _bo_chuoi_tinh(self) -> None:
        """calcChain liệt kê ô có công thức. Danh sách cũ mà lệch là Excel báo tệp hỏng; không có thì Excel tự lập lại."""
        if self.ten.pop("xl/calcChain.xml", None):
            for tep, thuoc in (("xl/_rels/workbook.xml.rels", "Target"), ("[Content_Types].xml", "PartName")):
                for n in list(self.mo(tep)):
                    if (n.get(thuoc) or "").endswith("calcChain.xml"):
                        self.mo(tep).remove(n)
        tinh = self.sach.find(q("calcPr"))
        if tinh is None:
            tinh = etree.Element(q("calcPr"))
            [n for n in self.sach if etree.QName(n).localname in ("sheets", "functionGroups", "externalReferences", "definedNames")][
                -1
            ].addnext(tinh)
        tinh.set("fullCalcOnLoad", "1")

    def _tinh_lai(self) -> None:
        """Ghi sẵn kết quả vào ô công thức bị ảnh hưởng, để xem trên điện thoại hay đọc lại vẫn có số. Không tính được thì xoá số cũ, không để số sai nằm đó."""
        wb, luu = (openpyxl.load_workbook(io.BytesIO(self._goi()), data_only=k) for k in (False, True))
        o = {t.title: {k: doc_vp.cong_thuc_o(c.value) for k, c in t._cells.items() if c.value is not None} for t in wb.worksheets}
        so = So(o, {t.title: {k: c.value for k, c in t._cells.items() if c.value is not None} for t in luu.worksheets})
        nho: dict[tuple, bool] = {}
        doi = {t: {(r, c) for x, r, c in self.doi if x == t} for t in o}

        def dung_toi(trang: str, ref: str) -> bool:
            try:
                t, (r1, c1, r2, c2) = so.vung(ref, trang)
            except KhongTinh:
                return True  # tên vùng, bảng: không rõ thì coi như có
            if (r2 - r1 + 1) * (c2 - c1 + 1) <= 60:
                o_nho = [(r, c) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
                return any(k in doi[t] for k in o_nho) or any(k in ct[t] and bi_lay(t, *k) for k in o_nho)
            return any(r1 <= r <= r2 and c1 <= c <= c2 for r, c in doi[t]) or any(
                r1 <= r <= r2 and c1 <= c <= c2 and bi_lay(t, r, c) for r, c in ct[t]
            )

        def bi_lay(trang: str, r: int, c: int) -> bool:
            """Ô công thức này có dùng tới ô vừa đổi không."""
            k = (trang, r, c)
            if k not in nho:
                nho[k] = (r, c) in doi[trang]
                nho[k] = nho[k] or any(
                    t.type == Token.OPERAND and t.subtype == Token.RANGE and dung_toi(trang, t.value)
                    for t in Tokenizer(o[trang][r, c]).items
                )
            return nho[k]

        ct = {
            t: dict.fromkeys(sorted(k for k, v in ds.items() if isinstance(v, str) and v.startswith("=") and len(v) > 1))
            for t, ds in o.items()
        }
        lay = {(t, *k) for t, ds in ct.items() for k in ds if bi_lay(t, *k)}
        for t, r, c in lay:
            so.luu[t].pop((r, c), None)
        for trang in {t for t, _, _ in lay} | {t for t, ds in ct.items() if any(k not in so.luu[t] for k in ds)}:
            for x in self.mo(self.trang[trang]).iter(q("c")):
                if (f := x.find(q("f"))) is None:
                    continue
                cot, r = coordinate_from_string(x.get("r"))
                k = (r, column_index_from_string(cot))
                if (trang, *k) not in lay and k in so.luu[trang]:
                    continue
                for v in x.findall(q("v")):
                    x.remove(v)
                x.attrib.pop("t", None)
                try:
                    v = so.gia(trang, *k)
                except LoiO as e:
                    x.set("t", "e")
                    v = str(e)
                except KhongTinh:
                    continue
                if isinstance(v, bool):
                    x.set("t", "b")
                    v = int(v)
                elif isinstance(v, datetime):
                    v = to_excel(v)
                elif isinstance(v, str) and x.get("t") != "e":
                    x.set("t", "str")
                f.addnext(moi := etree.Element(q("v")))
                moi.text = str(v) if isinstance(v, str) else repr(int(v) if v == int(v) else v)


def _kieu_excel(ct: str) -> str:
    """Người Việt hay ngăn đối số bằng dấu chấm phẩy; trong tệp thì luôn là dấu phẩy."""
    if ";" in ct and "{" not in ct:
        ct = "".join(p if i % 2 else p.replace(";", ",") for i, p in enumerate(re.split(r'("[^"]*")', ct)))
    return ct


def _mau(m: str | None) -> str | None:
    return m.lstrip("#").upper() if m and re.fullmatch(r"#?[0-9a-fA-F]{6}", m) else None


def _nhay(chu: str) -> str:
    return f"'{chu}'" if "'" not in chu else f'"{chu}"'


# ---------- Word ----------
_DONG = re.compile(r"(\*\*.+?\*\*|__.+?__|(?<![\w*])\*[^*\s](?:[^*]*[^*\s])?\*(?!\w)|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def ghi_van_ban(goc: Path, duong: Path, noi_dung: str, che_do: str = "moi") -> str:
    import docx
    from docx.shared import Pt

    ten = duong.relative_to(goc).as_posix()
    if duong.suffix.lower() != ".docx":
        raise Loi("ghi_van_ban chỉ ghi tệp .docx.", "Đổi tên tệp thành .docx. Cần .txt, .md thì dùng Write.")
    if not noi_dung.strip():
        raise Loi("Chưa có nội dung để ghi.")
    co = duong.exists()
    if co and che_do not in ("noi_tiep", "thay"):
        raise Loi(
            f"Đã có tệp {ten}.",
            "Chọn tên khác. Người dùng muốn viết thêm vào cuối tệp thì che_do=noi_tiep, muốn thay hẳn nội dung cũ thì che_do=thay.",
        )
    try:
        tl = docx.Document(str(duong) if co and che_do == "noi_tiep" else None)
    except Exception as e:
        raise Loi(f"Không mở được {ten} ({type(e).__name__}).", "Mở bằng Word rồi lưu lại thành .docx.") from None
    if not co or che_do == "thay":
        tl.styles["Normal"].font.name, tl.styles["Normal"].font.size = "Calibri", Pt(11.5)
    _markdown(tl, noi_dung)
    tam = io.BytesIO()
    tl.save(tam)
    thay_tep(duong, tam.getvalue())
    dong = doc_vp.doc_docx(duong)
    bang = sum(d.startswith("|---") for d in dong)
    dau = dong if len(dong) <= 40 else [*dong[:20], f"… ({len(dong) - 35} đoạn ở giữa) …", *dong[-15:]]
    return (
        f"Đã {'viết thêm vào cuối' if co and che_do == 'noi_tiep' else 'thay nội dung' if co else 'tạo'} {ten}: {len(dong)} đoạn, {bang} bảng. Đọc lại từ đĩa:\n"
        + "\n".join(d[:300] for d in dau)
    )


def _markdown(tl, md: str) -> None:
    from docx.shared import Cm

    dong, i = md.replace("\r\n", "\n").split("\n"), 0
    kieu = {s.name for s in tl.styles}

    def doan(chu: str, ten: str | None = None):
        p = tl.add_paragraph(style=ten if ten in kieu else None)
        _chu_dam(p, chu)
        return p

    while i < len(dong):
        d = dong[i].rstrip()
        i += 1
        if not d.strip():
            continue
        if m := re.match(r"(#{1,6})\s+(.*)", d):
            if f"Heading {len(m[1])}" in kieu:
                doan(m[2], f"Heading {len(m[1])}")
            else:  # tệp mẫu của người dùng không có kiểu tiêu đề
                doan(f"**{m[2]}**")
        elif d.lstrip().startswith("|") and i < len(dong) and re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", dong[i]):
            hang = [d]
            can = [o.strip() for o in dong[i].strip().strip("|").split("|")]
            i += 1
            while i < len(dong) and dong[i].lstrip().startswith("|"):
                hang.append(dong[i])
                i += 1
            _bang(
                tl,
                [[o.strip() for o in re.split(r"(?<!\\)\|", h.strip().strip("|"))] for h in hang],
                can,
                "Table Grid" if "Table Grid" in kieu else None,
            )
        elif re.fullmatch(r"\s*([-*_])(\s*\1){2,}\s*", d):
            doan("")
        elif m := re.match(r"(\s*)(?:([-*+•])|(\d+)[.)])\s+(.*)", d):
            sau = min(len(m[1].expandtabs(4)) // 2, 2) + 1
            ten = ("List Bullet" if m[2] else "List Number") + (f" {sau}" if sau > 1 else "")
            # Kiểu đánh số của Word đếm tiếp qua các danh sách khác nhau, nên số thứ tự viết thẳng ra chữ
            if m[2] and ten in kieu:
                doan(m[4], ten)
            else:
                p = doan(f"{m[3] + '.' if m[3] else '-'} {m[4]}")
                p.paragraph_format.left_indent = Cm(0.6 * sau)
        elif d.startswith(">"):
            doan(d.lstrip("> "), "Quote")
        else:
            doan(d.strip())


def _chu_dam(p, chu: str) -> None:
    for k in _DONG.split(chu):
        if not k:
            continue
        if k.startswith(("**", "__")) and len(k) > 4:
            p.add_run(k[2:-2]).bold = True
        elif k[0] == "*" and k[-1] == "*" and len(k) > 2:
            p.add_run(k[1:-1]).italic = True
        elif k[0] == "`" and k[-1] == "`" and len(k) > 2:
            p.add_run(k[1:-1]).font.name = "Consolas"
        elif m := re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", k):
            p.add_run(m[1] if m[1] == m[2] else f"{m[1]} ({m[2]})")
        else:
            p.add_run(k.replace("\\|", "|"))


def _bang(tl, hang: list[list[str]], can: list[str], kieu: str | None) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A

    cot = max(map(len, hang))
    b = tl.add_table(rows=len(hang), cols=cot, style=kieu)
    for r, h in enumerate(hang):
        for c in range(cot):
            p = b.cell(r, c).paragraphs[0]
            _chu_dam(p, h[c] if c < len(h) else "")
            if r == 0:
                for k in p.runs:
                    k.bold = True
            if c < len(can) and can[c].endswith(":"):
                p.alignment = A.CENTER if can[c].startswith(":") else A.RIGHT
    tl.add_paragraph()
