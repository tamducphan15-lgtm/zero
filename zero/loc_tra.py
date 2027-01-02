"""Kết quả một việc tra ở ứng dụng ngoài, lọc trước khi tới lượt trả lời khách. Hàm thuần: tách kết quả thành từng dòng phẳng, nhận ra trường kín, chỉ giữ trường được chọn, và với đơn thì chỉ giữ đơn của chính khách đang nhắn."""

import json
import re
from dataclasses import dataclass

import mcp.types as mt

from . import cot_kin, kiem_khach, quyen

Dong = dict[str, object]  # {"data.customer.phone": giá trị}
TRAN_DONG, TRAN_RA, TRAN_O = 500, 20, 160  # dòng đọc từ ứng dụng, dòng đưa cho model, chữ mỗi ô
_VO = {
    "data",
    "result",
    "results",
    "items",
    "rows",
    "records",
    "list",
    "content",
    "products",
    "orders",
    "invoices",
}  # tên phần bọc ngoài, không nói gì cho người đọc
_VIET = {
    "name": "tên",
    "full name": "họ tên",
    "title": "tên",
    "product name": "tên hàng",
    "price": "giá",
    "base price": "giá",
    "sale price": "giá bán",
    "unit price": "đơn giá",
    "cost": "giá vốn",
    "stock": "tồn",
    "on hand": "tồn",
    "quantity": "số lượng",
    "qty": "số lượng",
    "inventory": "tồn",
    "inventories": "tồn kho",
    "available": "còn bán",
    "warehouse": "kho",
    "branch": "chi nhánh",
    "branch name": "chi nhánh",
    "size": "cỡ",
    "color": "màu",
    "unit": "đơn vị",
    "category": "nhóm",
    "category name": "nhóm hàng",
    "code": "mã",
    "order code": "mã đơn",
    "sku": "mã hàng",
    "barcode": "mã vạch",
    "status": "tình trạng",
    "total": "tổng",
    "note": "ghi chú",
    "notes": "ghi chú",
    "customer": "khách",
    "customer name": "tên khách",
    "customer code": "mã khách",
    "phone": "điện thoại",
    "address": "địa chỉ",
    "email": "email",
    "description": "mô tả",
    "limit": "số dòng",
    "page": "trang",
    "created at": "ngày tạo",
    "supplier phone": "điện thoại nhà cung cấp",
    "items": "món",
    "variants": "loại",
    "product": "hàng",
    "keyword": "từ khoá",
    "query": "từ khoá",
}
_MAT_MA = re.compile(r"\b(?:password|passwd|mat khau|token|secret|api key|otp|cvv|card number|so the|cccd|cmnd)\b")
_GIA_VON = re.compile(
    r"\b(?:cost|import price|purchase price|wholesale|profit|margin|supplier|ncc|nha cung cap|cong no|debt|commission|hoa hong|staff|nhan vien|sold by|created by|cashier)\b"
)
_CUA_TIEM = re.compile(r"\b(?:chi nhanh|co so|cua hang|store|shop|branch|warehouse|kho|hotline)\b")
_SO_MAY = re.compile(r"\b(?:phone|mobile|tel|sdt|dien thoai|so dt|di dong|contact number)\b")
_NGUOI = re.compile(
    rf"{_SO_MAY.pattern}|\b(?:e ?mail|address|dia chi|customer|buyer|recipient|receiver|khach|nguoi (?:nhan|mua|dat)|ho ten|full ?name|first name|last name|birth\w*)\b"
)
_GHI_CHU = re.compile(r"\b(?:notes?|ghi chu|comment|remark)\b")
_KY_THUAT = re.compile(
    r"\b(?:id|uuid|url|image|images|link|slug|created at|updated at|created date|modified date|page|page size|total pages)\b|^total$"
)  # "total" ở ngoài cùng thường là số dòng
_TON, _TIEN = (
    re.compile(r"\b(?:ton|con lai|so luong|stock|qty|quantity|available|inventory|on hand)\b"),
    re.compile(r"\b(?:gia|tien|tong|phi|price|total|amount|fee|paid)\b"),
)
_VE_NGUOI = re.compile(
    r"\b(?:don(?! (?:gia|vi)\b)|van don|hoa don|khach|lich|thu|order|orders|invoices?|bills?|receipts?|customers?|bookings?|appointments?|shipments?|tracking|contacts?|e?mails?|messages?|conversations?|payments?|transactions?|members?|people|users?)\b"
)
_MA = re.compile(r"(?<![\w@.-])(?:[A-Z]{1,5} (?=\d{3}))?(?=[\w.-]*\d)\w[\w.-]*(?!@)")  # "DH1024", "SPX-VN-0123", "DH 1024"


class KhongDoc(Exception):
    """Ứng dụng trả về thứ không tách được từng trường, nên không biết đâu là giá vốn."""


# ---------- tách ----------
def _trai(v: dict, truoc: str = "") -> list[Dong]:
    """Một vật lồng nhau thành các dòng phẳng. Có danh sách bên trong thì mỗi phần tử một dòng, mang theo các trường của vật chứa nó."""
    chung, nhom = {}, []
    for k, x in v.items():
        con = (
            _trai(x, f"{truoc}{k}.")
            if isinstance(x, dict)
            else [d for y in x if isinstance(y, dict) for d in _trai(y, f"{truoc}{k}.")]
            if isinstance(x, list)
            else None
        )
        if con is None:
            chung[truoc + k] = x
        elif isinstance(x, dict) and len(con) == 1:
            chung |= con[0]
        elif con:
            nhom.append(con[:TRAN_DONG])
        elif x and isinstance(x, list):
            chung[truoc + k] = ", ".join(map(str, x))
    return [chung | d for con in nhom for d in con] or [chung]


def _tu_chu(chu: str) -> list[Dong]:
    """Chữ viết theo lối "Tên: giá trị", mỗi khối cách nhau một dòng trống."""
    ra = []
    for khoi in re.split(r"\n\s*\n", chu.strip()):
        cap = [re.fullmatch(r"\s*[-*]?\s*([^:\n]{1,40}?)\s*:\s+(.+)", d) for d in khoi.splitlines()]
        if not all(cap):
            raise KhongDoc
        ra.append({m[1]: m[2].strip() for m in cap})
    return ra


def cac_dong(kq: mt.CallToolResult) -> list[Dong]:
    du, chu = kq.structuredContent, "\n".join(k.text for k in kq.content if isinstance(k, mt.TextContent))
    if isinstance(du, dict) and len(du) == 1 and isinstance(du.get("result"), str):
        du, chu = None, du["result"]
    if du is None:
        try:
            du = json.loads(chu)
        except ValueError:
            return _tu_chu(chu)
    if not isinstance(du, dict | list):
        raise KhongDoc
    return [d for x in (du if isinstance(du, list) else [du]) if isinstance(x, dict) for d in _trai(x) if d][:TRAN_DONG]


# ---------- trường nào là kín ----------
def ten_truong(o: str) -> str:
    """Tên hiện cho người và cho model: bỏ phần bọc ngoài, chữ hay gặp thì ra tiếng Việt. "data.customer.phone" thành "điện thoại khách"."""
    phan = o.split(".")
    while len(phan) > 1 and phan[0] in _VO:
        phan = phan[1:]
    viet = [_VIET.get(quyen.tach_tu(p)) for p in phan]
    return " ".join(reversed(viet) if all(viet) else [v or " ".join(re.sub(r"[_|]", " ", p).split()) for v, p in zip(viet, phan)])[:60]


def _kin(o: str, v: object) -> str:
    """Vì sao trường này không để sẵn cho bot: mat_ma (không bao giờ cho), nguoi, gia_von, ghi_chu. Trống là trường thường."""
    g = quyen.tach_tu(o)
    if _MAT_MA.search(g):
        return "mat_ma"
    if _GIA_VON.search(g) or cot_kin.la_von(o):
        return "gia_von"
    if not _CUA_TIEM.search(g) and (_NGUOI.search(g) or isinstance(v, str) and cot_kin.la_lien_lac(v)):
        return "nguoi"
    return "ghi_chu" if _GHI_CHU.search(g) else ""


def truong(dong: list[Dong]) -> list[dict]:
    """Các trường có giá trị trong kết quả: [{o, ten, mau, kin}], trường hay dùng đứng trước."""
    ra: dict[str, dict] = {}
    for d in dong:
        for o, v in d.items():
            if v not in (None, "") and (o not in ra or _kin(o, v) and not ra[o]["kin"]):
                ra[o] = {"o": o, "ten": ten_truong(o), "mau": _mot_dong(v)[:60], "kin": _kin(o, v)}
    return sorted(ra.values(), key=lambda t: (bool(t["kin"]), not dung_san(t)))[:80]


def dung_san(t: dict) -> bool:
    return not t["kin"] and not _KY_THUAT.search(quyen.tach_tu(t["o"]))


def la_cua_khach(ten_viec: str, dong: list[Dong]) -> bool:
    """Việc này trả về chuyện của từng người (đơn, lịch, hồ sơ), nên chỉ được đưa phần của chính khách đang nhắn."""
    return bool(_VE_NGUOI.search(quyen.tach_tu(ten_viec))) or any(t["kin"] == "nguoi" for t in truong(dong))


def doan_khop(ds: list[dict]) -> dict[str, str]:
    """Trường nào chắc là số điện thoại và mã trên đơn: {so, ma}, trống là không thấy."""
    so = [t["o"] for t in ds if _la_so_may(t)]
    ma = [t["o"] for t in ds if not t["kin"] and re.search(r"\b(?:code|ma|number|no)\b", quyen.tach_tu(t["o"]))] or [
        t["o"] for t in ds if quyen.tach_tu(t["o"]).split()[-1:] == ["id"]
    ]
    return {"so": so[0] if so else "", "ma": ma[0] if ma else ""}


def _la_so_may(t: dict) -> bool:
    return t["kin"] == "nguoi" and bool(_SO_MAY.search(quyen.tach_tu(t["o"])) or so_may(t["mau"]))


def chon_khop(ds: list[dict]) -> dict[str, list[str]]:
    """Các trường người quản lý được chọn làm số điện thoại, làm mã."""
    return {"so": [t["o"] for t in ds if _la_so_may(t)], "ma": [t["o"] for t in ds if t["kin"] not in ("nguoi", "mat_ma")]}


# ---------- khách này là ai ----------
def so_may(v: object) -> str:
    """Chín số cuối của một số điện thoại, để 0912 000 111 và +84912000111 là một. Số bị che hay thiếu thì trống."""
    so = re.sub(r"\D", "", str(v or ""))
    return so[-9:] if 9 <= len(so) <= 12 else ""


def _chuan_ma(v: object) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(v or "").upper())


def _cuoi(ds: list[str], n: int) -> list[str]:
    """Các mục khác nhau được nhắc sau cùng."""
    return list(dict.fromkeys(reversed(ds)))[:n][::-1]


@dataclass
class Khach:
    """Điều biết về người đang nhắn. chac: số do chính kênh xác nhận. so: hai số cuối họ tự khai. ma: ba mã cuối họ vừa nhắn. Chỉ lấy chừng đó, để kể một loạt số hay mã trong một tin cũng không dò được."""

    chac: str
    so: list[str]
    ma: list[str]

    @classmethod
    def tu_loi(cls, loi: str, chac: str = "") -> "Khach":
        sach = kiem_khach._DIEN_THOAI.sub(" ", loi)
        for _, _, dau, cuoi, co_dv in reversed(kiem_khach.tien(sach)):
            if co_dv:
                sach = f"{sach[:dau]} {sach[cuoi:]}"
        ma = [m for x in _MA.finditer(sach) if len(m := _chuan_ma(x[0])) > 3]
        return cls(so_may(chac), _cuoi([s for m in kiem_khach._DIEN_THOAI.finditer(loi) if (s := so_may(m[0]))], 2), _cuoi(ma, 3))

    def du(self) -> bool:
        return bool(self.chac or self.so and self.ma)


def cua_khach(dong: list[Dong], khop: dict[str, str], k: Khach) -> list[Dong]:
    """Các dòng của chính khách: số trên đơn là số kênh đã xác nhận, hay khách nhắn đúng cả số lẫn mã của đơn đó."""
    return [d for d in dong if (so := so_may(d.get(khop["so"]))) and (so == k.chac or so in k.so and _chuan_ma(d.get(khop["ma"])) in k.ma)]


# ---------- viết cho model ----------
def _mot_dong(v: object) -> str:
    return " ".join(re.sub(r"[|`<>]", " ", str(v)).split())


def _gia_tri(o: str, v: object, la_don: bool) -> str:
    g = quyen.tach_tu(o)
    if v is None or isinstance(v, bool):
        return "" if v is None else "có" if v else "không"
    so = float(v) if isinstance(v, int | float) or re.fullmatch(r"-?\d{1,15}(?:\.\d+)?", str(v)) else None
    if so is not None and _TON.search(g) and not la_don:
        return f"còn {so:g}" if so > 0 else "hết hàng"
    if so is not None and _TIEN.search(g) and so >= 1000:
        return f"{so:,.0f}đ".replace(",", ".")
    return _mot_dong(v)[:TRAN_O]


def bang(dong: list[Dong], ra: list[str], la_don: bool) -> str:
    """Các trường được chọn thành một bảng, mỗi dòng dữ liệu đúng một dòng chữ. Trống là không có gì để đưa."""
    hang = list(dict.fromkeys("| " + " | ".join(o) + " |" for d in dong if any(o := [_gia_tri(c, d.get(c), la_don) for c in ra])))
    if not hang:
        return ""
    con = [f"(còn {len(hang) - TRAN_RA} dòng nữa, hỏi khách rõ hơn rồi tra lại)"] if len(hang) > TRAN_RA else []
    return "\n".join(["| " + " | ".join(map(ten_truong, ra)) + " |", "|" + "---|" * len(ra), *hang[:TRAN_RA], *con])
