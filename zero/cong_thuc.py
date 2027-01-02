"""Tính công thức Excel hay gặp, để tệp chưa mở bằng Excel vẫn có số. Hàm nào không biết thì ném KhongTinh, không đoán."""

import math
import re
from datetime import date, datetime, time
from decimal import ROUND_CEILING, ROUND_DOWN, ROUND_HALF_UP, ROUND_UP, Decimal
from fnmatch import fnmatchcase

from openpyxl.formula import Tokenizer
from openpyxl.formula.tokenizer import Token
from openpyxl.utils import range_boundaries
from openpyxl.utils.datetime import to_excel


class KhongTinh(Exception):
    """Công thức dùng thứ Zero chưa tính được."""


class LoiO(Exception):
    """Lỗi như Excel hiện trong ô: #DIV/0!, #N/A..."""


class Vung(list):
    """Giá trị của một vùng: danh sách dòng, mỗi dòng là danh sách ô."""

    @property
    def phang(self) -> list:
        return [o for d in self for o in d]


def la_so(v) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool)


def so_viet(chu) -> float | None:
    """Số nằm trong ô chữ: '120000', '1.250.000 đ', '1,250,000', '3.5'. Mã có số 0 ở đầu và số điện thoại thì không phải."""
    m = (
        re.fullmatch(
            r"\s*(-?)([1-9]\d{0,2}(?:([., ])\d{3})(?:\3\d{3})*(?:[.,]\d+)?|(?:0|[1-9]\d*)(?:[.,]\d+)?)\s*(?:đ|₫|vnđ|vnd|đồng)?\s*",
            chu,
            re.I,
        )
        if isinstance(chu, str)
        else None
    )
    if not m:
        return None
    phan = re.split(r"[.,\s]", m[2])
    if len(phan) == 1 or m[3] and len(phan[-1]) == 3 and len(set(re.findall(r"[.,\s]", m[2]))) == 1:
        so = float("".join(phan))
    else:
        so = float("".join(phan[:-1]) + "." + phan[-1])
    return -so if m[1] else so


def _so(v) -> float:
    if isinstance(v, Vung):
        v = _don(v)
    if v is None or v == "":
        return 0
    if isinstance(v, bool | int | float):
        return v
    if isinstance(v, datetime | date | time):
        return to_excel(v)
    try:
        return float(v)
    except ValueError:
        raise LoiO("#VALUE!") from None


def _don(v):
    if isinstance(v, Vung):
        if len(v.phang) != 1:
            raise KhongTinh("vùng nhiều ô ở chỗ cần một ô")
        return v[0][0]
    return v


def _chu(v) -> str:
    v = _don(v)
    return (
        ""
        if v is None
        else str(int(v))
        if isinstance(v, float) and v == int(v)
        else {True: "TRUE", False: "FALSE"}[v]
        if isinstance(v, bool)
        else str(v)
    )


def _cac_so(ds) -> list[float]:
    """Số trong các đối số, như SUM của Excel: trong vùng thì ô chữ bị bỏ qua, kể cả chữ trông như số."""
    ra = []
    for v in ds:
        ra += [_so(o) for o in v.phang if la_so(o) or isinstance(o, datetime | date)] if isinstance(v, Vung) else [_so(v)]
    return ra


def _khop(tc):
    """Điều kiện của SUMIF, COUNTIF: 5, "Xong", ">=100", "<>Huỷ", "Phở*"."""
    tc = _don(tc)
    dau, con = re.fullmatch(r"(<>|>=|<=|=|<|>)?(.*)", tc, re.S).groups() if isinstance(tc, str) else ("=", tc)
    dau = dau or "="
    try:
        so = _so(con) if con not in (None, "") else None
    except LoiO:
        so = None

    def thu(o):
        if so is not None:
            x = _so(o) if la_so(o) or isinstance(o, datetime | date) else so_viet(o) if dau in ("=", "<>") else None
            return dau == "<>" if x is None else {"=": x == so, "<>": x != so, ">": x > so, "<": x < so, ">=": x >= so, "<=": x <= so}[dau]
        a, b = _chu(o).lower(), str(con or "").lower()
        khop = a == b if not re.search(r"[*?]", b) else fnmatchcase(a, b.replace("[", "[[]"))
        return khop if dau == "=" else not khop if dau == "<>" else bool(a) and {">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[dau]

    return thu


def _loc(cap) -> list[bool]:
    if len(cap) % 2 or not cap:
        raise KhongTinh("thiếu điều kiện")
    phep = [(v.phang, _khop(tc)) for v, tc in zip(cap[::2], cap[1::2])]
    return [all(thu(v[i]) if i < len(v) else False for v, thu in phep) for i in range(len(phep[0][0]))]


def _chon(vung, giu) -> list[float]:
    return [_so(o) for o, g in zip(vung.phang, giu) if g and la_so(o)]


def _tb(ds):
    if not ds:
        raise LoiO("#DIV/0!")
    return sum(ds) / len(ds)


def _tron(v, so_le=0, cach=ROUND_HALF_UP):
    return float(Decimal(repr(float(_so(v)))).quantize(Decimal(1).scaleb(-int(_so(so_le))), cach))


def _tim(gia, bang, cot, gan=True, ngang=False):
    gia, cot = _don(gia), int(_so(cot))
    dong = [list(d) for d in zip(*bang)] if ngang else bang
    if _so(gan) and any(la_so(d[0]) for d in dong):
        hop = [d for d in dong if la_so(d[0]) and d[0] <= _so(gia)]
        if hop:
            return hop[-1][cot - 1]
    else:
        thu = _khop("=" + gia if isinstance(gia, str) else gia)
        for d in dong:
            if thu(d[0]):
                return d[cot - 1]
    raise LoiO("#N/A")


def _tich_cot(*v):
    cot = [x.phang if isinstance(x, Vung) else [x] for x in v]
    if len({len(c) for c in cot}) != 1:
        raise LoiO("#VALUE!")
    return sum(math.prod(_so(o) if la_so(o) else 0 for o in d) for d in zip(*cot))


def _ngay(v):
    from openpyxl.utils.datetime import from_excel

    v = _don(v)
    return v if isinstance(v, datetime | date) else from_excel(_so(v))


def _value(v):
    so = so_viet(_chu(v)) if isinstance(_don(v), str) else _so(v)
    if so is None:
        raise LoiO("#VALUE!")
    return so


HAM = {
    "SUM": lambda *v: math.fsum(_cac_so(v)),
    "AVERAGE": lambda *v: _tb(_cac_so(v)),
    "MIN": lambda *v: min(_cac_so(v), default=0),
    "MAX": lambda *v: max(_cac_so(v), default=0),
    "COUNT": lambda *v: len(_cac_so(v)),
    "PRODUCT": lambda *v: math.prod(_cac_so(v)),
    "COUNTA": lambda *v: sum(o not in (None, "") for x in v for o in (x.phang if isinstance(x, Vung) else [x])),
    "COUNTBLANK": lambda v: sum(o in (None, "") for o in v.phang),
    "SUMIF": lambda v, tc, cong=None: math.fsum(_chon(cong or v, _loc([v, tc]))),
    "SUMIFS": lambda cong, *cap: math.fsum(_chon(cong, _loc(cap))),
    "COUNTIF": lambda v, tc: sum(_loc([v, tc])),
    "COUNTIFS": lambda *cap: sum(_loc(cap)),
    "AVERAGEIF": lambda v, tc, cong=None: _tb(_chon(cong or v, _loc([v, tc]))),
    "AVERAGEIFS": lambda cong, *cap: _tb(_chon(cong, _loc(cap))),
    "MINIFS": lambda cong, *cap: min(_chon(cong, _loc(cap)), default=0),
    "MAXIFS": lambda cong, *cap: max(_chon(cong, _loc(cap)), default=0),
    "SUMPRODUCT": _tich_cot,
    "ROUND": _tron,
    "ROUNDUP": lambda v, n=0: _tron(v, n, ROUND_UP),
    "ROUNDDOWN": lambda v, n=0: _tron(v, n, ROUND_DOWN),
    "CEILING": lambda v, b: float(Decimal(repr(float(_so(v) / _so(b)))).to_integral_value(ROUND_CEILING)) * _so(b),
    "INT": lambda v: math.floor(_so(v)),
    "ABS": lambda v: abs(_so(v)),
    "MOD": lambda a, b: _so(a) - _so(b) * math.floor(_chia(_so(a), _so(b))),
    "AND": lambda *v: all(_so(o) for o in v),
    "OR": lambda *v: any(_so(o) for o in v),
    "NOT": lambda v: not _so(v),
    "VLOOKUP": _tim,
    "HLOOKUP": lambda g, b, c, gan=True: _tim(g, b, c, gan, True),
    "VALUE": _value,
    "CONCATENATE": lambda *v: "".join(map(_chu, v)),
    "CONCAT": lambda *v: "".join(_chu(o) for x in v for o in (x.phang if isinstance(x, Vung) else [x])),
    "TRIM": lambda v: " ".join(_chu(v).split()),
    "UPPER": lambda v: _chu(v).upper(),
    "LOWER": lambda v: _chu(v).lower(),
    "LEN": lambda v: len(_chu(v)),
    "LEFT": lambda v, n=1: _chu(v)[: int(_so(n))],
    "RIGHT": lambda v, n=1: _chu(v)[-int(_so(n)) :] if _so(n) else "",
    "MID": lambda v, a, n: _chu(v)[int(_so(a)) - 1 : int(_so(a)) - 1 + int(_so(n))],
    "ISBLANK": lambda v: _don(v) is None,
    "ISNUMBER": lambda v: la_so(_don(v)),
    "ISTEXT": lambda v: isinstance(_don(v), str),
    "YEAR": lambda v: _ngay(v).year,
    "MONTH": lambda v: _ngay(v).month,
    "DAY": lambda v: _ngay(v).day,
    "DATE": lambda n, t, d: to_excel(datetime(int(_so(n)), int(_so(t)), int(_so(d)))),
}


def _chia(a, b):
    if not b:
        raise LoiO("#DIV/0!")
    return a / b


def _so_sanh(dau, a, b):
    a, b = (("" if isinstance(k, str) else 0) if v is None else v for v, k in ((a, b), (b, a)))
    if isinstance(a, str) and isinstance(b, str):
        a, b = a.lower(), b.lower()
    elif isinstance(a, str) != isinstance(b, str):  # Excel xếp chữ đứng sau số
        a, b = (1, 0) if isinstance(a, str) else (0, 1)
    else:
        a, b = _so(a), _so(b)
    return {"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[dau]


_BAC = {**dict.fromkeys(("=", "<>", "<", ">", "<=", ">="), 1), "&": 2, "+": 3, "-": 3, "*": 4, "/": 4, "^": 5}


class So:
    """Một tệp bảng tính đã đọc. `o` là {trang: {(dòng, cột): giá trị hay công thức}}, `luu` là số Excel đã tính sẵn trong tệp."""

    def __init__(self, o: dict[str, dict], luu: dict[str, dict] | None = None):
        self.o, self.luu, self.nho = o, luu or {}, {}
        self.cuoi = {t: max((r for r, _ in v), default=0) for t, v in o.items()}

    def gia(self, trang: str, r: int, c: int):
        v = self.o[trang].get((r, c))
        if not (isinstance(v, str) and v.startswith("=")):
            return v
        if (co := self.luu.get(trang, {}).get((r, c))) is not None:
            return co
        k = (trang, r, c)
        if k not in self.nho:
            self.nho[k] = KhongTinh("công thức tự gọi vòng lại chính nó")
            try:
                self.nho[k] = self.tinh(v, trang)
            except (KhongTinh, LoiO) as e:
                self.nho[k] = e
            except RecursionError:
                self.nho[k] = KhongTinh("chuỗi công thức quá dài")
        if isinstance(v := self.nho[k], Exception):
            raise v
        return v

    def tinh(self, ct: str, trang: str):
        """Giá trị của một công thức viết ở trang đó."""
        the = [t for t in Tokenizer(ct).items if t.type != Token.WSPACE]
        try:
            v, con = self._bieu(the, trang, 0)
        except (IndexError, TypeError, AttributeError, OverflowError) as e:
            raise KhongTinh(f"{type(e).__name__}") from None
        if con:
            raise KhongTinh("viết lạ")
        v = _don(v)
        return 0 if v is None else round(v, 10) if isinstance(v, float) else v

    def vung(self, ref: str, trang: str) -> tuple[str, tuple[int, int, int, int]]:
        """'Đơn hàng'!A1:B9 thành (trang, biên). Cột trọn A:A thì cắt ở dòng cuối có dữ liệu."""
        t, _, o = ref.rpartition("!")
        t = t[1:-1].replace("''", "'") if t.startswith("'") else t or trang
        t = next((k for k in self.o if k.lower() == t.lower()), None)
        if not t or not re.fullmatch(r"\$?[A-Z]{1,3}\$?\d+(:\$?[A-Z]{1,3}\$?\d+)?|\$?[A-Z]{1,3}:\$?[A-Z]{1,3}", o, re.I):
            raise KhongTinh(f"không rõ vùng {ref}")
        c1, r1, c2, r2 = range_boundaries(o.upper())
        return t, (r1 or 1, c1, r2 or max(self.cuoi[t], 1), c2)

    def _vung(self, ref: str, trang: str) -> Vung:
        t, (r1, c1, r2, c2) = self.vung(ref, trang)
        if (r2 - r1 + 1) * (c2 - c1 + 1) > 1_000_000:
            raise KhongTinh("vùng quá lớn")
        return Vung([self.gia(t, r, c) for c in range(c1, c2 + 1)] for r in range(r1, min(r2, max(self.cuoi[t], r1)) + 1))

    def _bieu(self, the: list, trang: str, bac: int):
        a, the = self._mot(the, trang)
        while the and the[0].type in (Token.OP_IN, Token.OP_POST):
            if the[0].type == Token.OP_POST:
                a, the = _so(a) / 100, the[1:]
                continue
            dau = the[0].value
            if dau not in _BAC:
                raise KhongTinh(f"phép {dau}")
            if _BAC[dau] <= bac:
                break
            b, the = self._bieu(the[1:], trang, _BAC[dau])
            if dau in "&":
                a = _chu(a) + _chu(b)
            elif _BAC[dau] == 1:
                a = _so_sanh(dau, _don(a), _don(b))
            else:
                x, y = _so(a), _so(b)
                a = x + y if dau == "+" else x - y if dau == "-" else x * y if dau == "*" else x**y if dau == "^" else _chia(x, y)
        return a, the

    def _mot(self, the: list, trang: str):
        t, con = the[0], the[1:]
        if t.type == Token.OP_PRE:
            v, con = self._bieu(con, trang, 5)
            return (-_so(v) if t.value == "-" else v), con
        if t.type == Token.PAREN and t.subtype == Token.OPEN:
            v, con = self._bieu(con, trang, 0)
            return v, con[1:]
        if t.type == Token.OPERAND:
            if t.subtype == Token.RANGE:
                return self._vung(t.value, trang), con
            if t.subtype == Token.ERROR:
                raise LoiO(t.value)
            return (
                t.value[1:-1].replace('""', '"')
                if t.subtype == Token.TEXT
                else t.value.upper() == "TRUE"
                if t.subtype == Token.LOGICAL
                else float(t.value)
            ), con
        if t.type == Token.FUNC and t.subtype == Token.OPEN:
            return self._ham(t.value[:-1].upper().removeprefix("_XLFN."), con, trang)
        raise KhongTinh(f"dấu {t.value}")

    def _ham(self, ten: str, the: list, trang: str):
        doi, sau, dau = [], 0, 0
        for i, t in enumerate(the):
            if t.subtype == Token.OPEN:
                sau += 1
            elif t.subtype == Token.CLOSE:
                sau -= 1
            if sau < 0 or sau == 0 and t.type == Token.SEP:
                doi.append(the[dau:i])
                dau = i + 1
            if sau < 0:
                break

        def tinh(i):
            return self._bieu(doi[i], trang, 0)[0] if doi[i] else None

        con = the[i + 1 :]
        if ten == "IF":
            n = 1 if _so(tinh(0)) else 2
            return (tinh(n) if n < len(doi) else False), con
        if ten in ("IFERROR", "IFNA"):
            try:
                return _don(tinh(0)), con
            except LoiO:
                return tinh(1), con
        if ten not in HAM:
            raise KhongTinh(f"hàm {ten}")
        return HAM[ten](*(tinh(i) for i in range(len(doi) if doi != [[]] else 0))), con
