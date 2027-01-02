"""Tệp sắp cho trợ lý khách đọc có gì là chuyện trong nhà: cột giá vốn, danh sách người. Hàm thuần trên tệp, không biết trợ lý nào."""

import csv
import re
from io import StringIO
from pathlib import Path

import openpyxl

from . import doc_vp, kiem_khach
from .loi import Loi

_KHACH, _TEN = re.compile(r"\b(?:khach|kh|ho ten|ho va ten|nguoi (?:mua|nhan|dat))\b"), re.compile(r"ten|name|full name")
_LIEN_LAC = re.compile(r"\b(?:dien thoai|sdt|dt|lien he|lien lac|di dong|so may|mobile|phone|tel|zalo|e ?mail|mail)\b")
_DIA_CHI = re.compile(r"\bdia chi\b|\bnoi giao\b")
_CUA_TIEM = re.compile(r"\b(?:chi nhanh|co so|cua hang|showroom|hotline|diem ban|tong dai)\b")
_GIA_VON = re.compile(r"\b(?:gia )?von\b|\bgia (?:nhap|mua|goc|si nhap|vao|ncc|nha cung cap)\b|\bcost\b|\bloi nhuan\b")
_EMAIL, _DI_DONG = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), re.compile(r"(?<!\d)(?:\+?84|0)[ .\-]?[35789](?:[ .\-]?\d){8}(?!\d)")
Bang = dict[int, dict[int, str]]  # số dòng → số cột → chữ


def la_von(chu: str) -> bool:
    return bool(_GIA_VON.search(kiem_khach.gon(chu)) or re.search(r"\blãi\b", chu.lower()))  # "lãi" xét cả dấu, kẻo trúng cột "Còn lại"


def _cua_nguoi(o: str) -> str:
    """Số di động hay email trong một ô, trống là không có. Excel hay nuốt số 0 đứng đầu: 903111222 vẫn là một số máy, 350000000 thì là tiền."""
    if m := _EMAIL.search(o) or _DI_DONG.search(o):
        return re.sub(r"\D", "", m[0])[-9:] or m[0].lower()
    return o if re.fullmatch(r"[35789]\d{8}", o) and not o.endswith("000") else ""


def la_lien_lac(chu: str) -> bool:
    """Cả ô chỉ là một email hay số di động."""
    return bool(_EMAIL.fullmatch(chu.strip()) or _DI_DONG.fullmatch(chu.strip()))


def bang(p: Path) -> dict[str, Bang]:
    """Mọi trang của một bảng tính, kể cả trang ẩn: model gọi đúng tên thì vẫn mở được."""
    t, ra = doc_vp.Tep(p), {}
    for trang, o in t.so.o.items():
        ra[trang] = {}
        for r, c in sorted(o):
            if chu := t.chu(trang, r, c).strip():
                ra[trang].setdefault(r, {})[c] = chu
    return ra


def _tieu(b: Bang) -> tuple[dict[int, list[str]], dict[int, str]]:
    """Các chữ đứng trên mỗi cột, tới dòng đầu tiên có một ô chỉ là số, và dòng tên cột trong đó. Ô đầu có khi là số thứ tự nên không tính."""
    ra: dict[int, list[str]] = {}
    ten: dict[int, str] = {}
    for i, o in enumerate(b.values()):
        if i and any(re.fullmatch(r"[+\d][\d.,\s]+(?:đ|k|vnđ|vnd|đồng)?", x, re.I) for x in list(o.values())[1:]):
            break
        ten = max(
            ten, o, key=len
        )  # dòng nhiều ô nhất, dòng trên thắng: tiêu đề bảng chỉ có một ô, còn bảng toàn chữ thì mọi dòng dài bằng nhau
        for c, x in o.items():
            if len(x) < 40:
                ra.setdefault(c, []).append(x)
    return ra, ten


def _ten_cot(b: Bang) -> dict[int, str]:
    """Tên mỗi cột. Thêm bớt dòng thì tên vẫn vậy, để lần sau nhận ra đúng cột đó."""
    tieu, ten = _tieu(b)
    return {
        c: next((x for x in tieu.get(c, ()) if la_von(x)), "")
        or ten.get(c)
        or tieu.get(c, [""])[0]
        or f"Cột {openpyxl.utils.get_column_letter(c)}"
        for c in sorted({c for o in b.values() for c in o})
    }


def _cot_kin(b: Bang) -> dict[int, tuple[str, str]]:
    """{số cột: (tên cột, "gia_von" | "nguoi")}."""
    (tieu, _), ten, may = _tieu(b), _ten_cot(b), {}
    for o in b.values():
        for c, x in o.items():
            if so := _cua_nguoi(x):
                may.setdefault(c, set()).add(so)
    gon = {c: [kiem_khach.gon(x) for x in ds] for c, ds in tieu.items()}
    co = lambda mau: any(mau.search(x) for ds in gon.values() for x in ds)  # noqa: E731
    la_nguoi = (
        co(_KHACH)
        and (co(_LIEN_LAC) or co(_DIA_CHI))
        or not co(_CUA_TIEM)
        and (any(_TEN.fullmatch(x) for ds in gon.values() for x in ds) and co(_LIEN_LAC) or any(len(s) > 2 for s in may.values()))
    )
    ra = {c: (ten[c], "gia_von") for c, ds in tieu.items() if any(map(la_von, ds))}
    if la_nguoi:
        ra |= {
            c: (ten[c], "nguoi")
            for c in sorted({*gon, *may})
            if len(may.get(c, ())) > 2
            or any(m.search(x) for m in (_KHACH, _LIEN_LAC, _DIA_CHI) for x in gon.get(c, ()))
            or any(_TEN.fullmatch(x) for x in gon.get(c, ()))
        }
    return ra


def soi(p: Path, chu: str = "") -> list[dict]:
    """Những chỗ giống giá vốn hay danh sách người: [{trang, cot, vi}]. `chu`: chữ của tệp không phải bảng tính, trong đó `cot` là đoạn đầu của dòng đáng ngờ."""
    if p.suffix.lower() in doc_vp.BANG:
        return [{"trang": trang, "cot": ten, "vi": vi} for trang, b in bang(p).items() for ten, vi in _cot_kin(b).values()]
    dong = [d for d in chu.split("\n") if d.strip()]
    ra = [{"trang": "", "cot": d.strip(" -*|#")[:60], "vi": "gia_von"} for d in dong if re.search(r"\d", d) and la_von(d)]
    nguoi = {so: d for d in dong if not _CUA_TIEM.search(kiem_khach.gon(d)) and (so := _cua_nguoi(d))}
    return ra + ([{"trang": "", "cot": d.strip(" -*|#")[:60], "vi": "nguoi"} for d in nguoi.values()] if len(nguoi) > 2 else [])


def cac_cot(p: Path) -> list[dict]:
    """Mọi cột của một bảng tính: [{trang, cot, vi}], `vi` trống là cột thường."""
    ra = []
    for trang, b in bang(p).items():
        kin = _cot_kin(b)
        ra += [{"trang": trang, "cot": ten, "vi": kin.get(c, ("", ""))[1]} for c, ten in _ten_cot(b).items()]
    return ra


def bo_cot(p: Path, bo: list[dict]) -> None:
    """Xoá hẳn các cột này khỏi bảng tính. Công thức thành con số đang hiện, vì công thức còn trỏ vào cột vừa xoá thì ra số sai."""
    cot = {
        trang: {c for c, ten in _ten_cot(b).items() if any(x["cot"] == ten and x["trang"] == trang for x in bo)}
        for trang, b in bang(p).items()
    }
    if p.suffix.lower() in (".csv", ".tsv"):
        kieu = doc_vp._doc_csv(p)
        ra = StringIO()
        csv.writer(ra, delimiter=kieu["dau"], lineterminator="\n").writerows(
            [x for i, x in enumerate(d, 1) if i not in cot["csv"]] for d in kieu["dong"]
        )
        p.write_text(ra.getvalue(), "utf-8-sig", newline="")
        return
    if p.suffix.lower() != ".xlsx":
        raise Loi("Chỉ bỏ cột được ở tệp Excel .xlsx và csv.", "Lưu lại tệp thành .xlsx rồi đưa vào lần nữa.")
    so, hien = openpyxl.load_workbook(p), openpyxl.load_workbook(p, data_only=True)
    if any(cot.values()):
        for t in so.worksheets:
            for o in t._cells.values():
                if o.data_type == "f":
                    if (v := hien[t.title].cell(o.row, o.column).value) is None:
                        raise Loi(
                            f"Ô {o.coordinate} ở trang {t.title} là công thức chưa có kết quả nên chưa bỏ cột được.",
                            "Mở tệp bằng Excel, lưu lại, rồi bấm lần nữa.",
                        )
                    o.value = v
            for c in sorted(cot.get(t.title, ()), reverse=True):
                t.delete_cols(c)
    so.save(p)
