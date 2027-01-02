"""Mỗi người một bộ lựa chọn giao diện: tông, màu nhấn, cỡ chữ, tên và logo riêng, âm thanh, múi giờ, tiền tệ, hình dáng linh vật. Theo người chứ không theo trợ lý, nằm ở sổ chung.
Trang giữ một bản ở trình duyệt để vẽ đúng ngay từ đầu, xem web/js/tong.js."""

import hashlib
import json

import mcp.types as mt
from fastapi import APIRouter, Body, Depends, UploadFile
from fastapi.responses import Response

from .. import kho
from ..duong import ai
from ..loi import Loi

BANG_CHUNG = [
    """
    CREATE TABLE gd_dat(nguoi TEXT NOT NULL REFERENCES nguoi(ma) ON DELETE CASCADE, ten TEXT NOT NULL, gia TEXT NOT NULL, PRIMARY KEY(nguoi, ten));
    CREATE TABLE gd_anh(nguoi TEXT NOT NULL REFERENCES nguoi(ma) ON DELETE CASCADE, loai TEXT NOT NULL, kieu TEXT NOT NULL, dau TEXT NOT NULL, du BLOB NOT NULL, PRIMARY KEY(nguoi, loai));
    """
]
MAU = {"cam": "cam", "hong": "hồng", "la": "xanh lá", "bien": "xanh biển", "nang": "vàng nắng", "muc": "mực"}
MUI_GIO = {
    "Asia/Ho_Chi_Minh": "Việt Nam",
    "Asia/Bangkok": "Thái Lan",
    "Asia/Singapore": "Singapore",
    "Asia/Shanghai": "Trung Quốc",
    "Asia/Taipei": "Đài Loan",
    "Asia/Seoul": "Hàn Quốc",
    "Asia/Tokyo": "Nhật Bản",
    "Asia/Dubai": "Dubai",
    "Australia/Sydney": "Sydney",
    "Europe/London": "London",
    "Europe/Paris": "Paris, Berlin",
    "America/New_York": "New York",
    "America/Chicago": "Chicago",
    "America/Los_Angeles": "Los Angeles",
}
TIEN = {
    "VND": "đồng, viết như 1.250.000 đ",
    "USD": "đô la Mỹ, viết như 1.250,50 USD",
    "EUR": "euro, viết như 1.250,50 EUR",
    "GBP": "bảng Anh, viết như 1.250,50 GBP",
    "JPY": "yên Nhật, viết như 12.500 JPY",
    "KRW": "won Hàn, viết như 12.500 KRW",
    "CNY": "nhân dân tệ, viết như 1.250,50 CNY",
    "TWD": "đô la Đài Loan, viết như 12.500 TWD",
    "THB": "baht Thái, viết như 1.250,50 THB",
    "SGD": "đô la Singapore, viết như 1.250,50 SGD",
    "AUD": "đô la Úc, viết như 1.250,50 AUD",
}
MAU_LV = {
    "cam": "cam",
    "kem": "kem trắng",
    "bien": "xanh biển",
    "la": "xanh lá",
    "hong": "hồng",
    "tim": "tím",
    "nang": "vàng nắng",
    "ngoc": "xanh ngọc",
}  # như bảng MAU ở web/js/linh-vat/nhan-vat.js
# tên: (câu người đọc, các giá trị được chọn kèm chữ người đọc). Trống là chọn tự do.
MUC = {
    "tong": ("Tông màu", {"toi": "tối", "sang": "sáng", "may": "tự động"}),
    "mau": ("Màu nhấn", MAU),
    "co": ("Cỡ chữ", {"nho": "nhỏ", "vua": "vừa", "lon": "lớn", "rat_lon": "rất lớn"}),
    "ten": ("Tên", None),
    "tieng": ("Âm thanh", {"bat": "bật", "tat": "tắt"}),
    "mui_gio": ("Múi giờ", {"": "theo máy", **MUI_GIO}),
    "tien": ("Tiền tệ", {"": "không đặt", **{t: t for t in TIEN}}),
    "nghe": (
        "Công việc",
        {
            "so_sach": "kế toán, tài chính",
            "van_phong": "văn phòng, hành chính",
            "ban_hang": "bán hàng, chăm khách",
            "y_te": "y tế, sức khoẻ",
            "day_hoc": "dạy học, nghiên cứu",
            "bep": "bếp, quán ăn",
            "ky_thuat": "kỹ thuật, công trình",
            "phan_mem": "phần mềm, công nghệ",
            "sang_tao": "thiết kế, chụp ảnh",
            "vuon": "trồng trọt, làm vườn",
            "nhac": "âm nhạc, biểu diễn",
            "the_thao": "thể thao",
        },
    ),
    "nut_model": ("Nút chọn model cạnh nút Gửi", {"": "chỉ hiện với nghề phần mềm", "hien": "luôn hiện", "an": "ẩn"}),
    "lv": ("Linh vật", {"bat": "hiện", "tat": "ẩn"}),
    "lv_loai": (
        "Zero là con gì",
        {
            "ga": "gà con",
            "meo": "mèo",
            "gau": "gấu",
            "cao": "cáo",
            "tho": "thỏ",
            "cu": "cú",
            "rong": "rồng con",
            "may": "người máy",
            "chuot": "chuột",
            "trau": "trâu",
            "ho": "hổ",
            "ran": "rắn",
            "ngua": "ngựa",
            "de": "dê",
            "khi": "khỉ",
            "cho": "chó",
            "heo": "heo",
        },
    ),
    "lv_mau": ("Màu của con vật", MAU_LV),
    "lv_deo": (
        "Zero đeo gì",
        {
            "khong": "không đeo gì",
            "kinh": "kính",
            "tai_nghe": "tai nghe",
            "no": "nơ",
            "mu": "mũ len",
            "hoa": "bông hoa",
            "non_la": "nón lá",
            "dau_bep": "mũ đầu bếp",
            "bao_ho": "mũ bảo hộ",
            "kinh_ram": "kính râm",
            "vuong_mien": "vương miện",
            "tot_nghiep": "mũ tốt nghiệp",
        },
    ),
    "lv_mon": (
        "Món ở cạnh Zero",
        {
            "khong": "không có gì",
            "lap_top": "máy tính xách tay",
            "may_tinh": "máy tính bỏ túi",
            "ca_phe": "ly cà phê",
            "sach": "chồng sách",
            "ong_nghe": "ống nghe bác sĩ",
            "co_le": "cờ lê",
            "may_anh": "máy ảnh",
            "dan": "đàn guitar",
            "bong": "bóng đá",
            "cay": "chậu cây",
            "dao": "cành đào",
            "to_pho": "tô phở",
            "chao": "chảo trứng",
            "mic": "micro",
        },
    ),
    "lv_vo": (
        "Hoa văn vỏ trứng",
        {"tron": "trơn", "sao": "ngôi sao", "soc": "sọc", "hoa": "hoa", "tim": "trái tim", "song": "sóng nước", "trong_dong": "trống đồng"},
    ),
    "lv_tinh": ("Tính nết của Zero", {"diu": "dịu dàng", "vui": "vui nhộn", "nghich": "tinh nghịch", "diem": "điềm đạm"}),
}
MU = ("mu", "non_la", "dau_bep", "bao_ho", "vuong_mien", "tot_nghiep")  # đội một chiếc thôi, chiếc sau thay chiếc trước
NHIEU = {"lv_deo": 6, "lv_mon": 2}  # mục chọn được nhiều thứ một lúc, cách nhau dấu phẩy, và nhiều nhất mấy thứ
TINH = {
    "diu": "Nói nhẹ nhàng, để ý xem người ta có mệt không.",
    "vui": "Nói tươi, xong việc thì mừng cùng một câu ngắn.",
    "nghich": "Được đùa một câu ngắn khi xong việc.",
    "diem": "Nói ít, vào thẳng việc.",
}
ANH = {"logo": "Logo", "linh_vat": "Ảnh linh vật"}
_DAU_ANH = {b"\x89PNG": "image/png", b"\xff\xd8\xff": "image/jpeg", b"RIFF": "image/webp"}
TRAN_ANH = 2 * 1024 * 1024
router = APIRouter(prefix="/api/giao-dien")


def cua(nguoi: str) -> dict[str, str]:
    """Chỉ những mục người đó đã chọn."""
    return {d["ten"]: d["gia"] for d in kho.doc("", "SELECT ten, gia FROM gd_dat WHERE nguoi=?", nguoi)}


def _nhieu(ten: str, gia: str) -> str:
    """ "kính, mũ len, nón lá" thành danh sách gọn: không trùng, một chiếc mũ, không quá số chỗ."""
    ds = list(dict.fromkeys(x.strip() for x in gia.split(",") if x.strip()))
    mu = [x for x in ds if x in MU]
    ds = [x for x in ds if x != "khong" and (x not in MU or x == mu[-1])][-NHIEU[ten] :]
    return ",".join(ds) or ("khong" if gia.strip() else "")


def dat(nguoi: str, moi: dict) -> dict[str, str]:
    """Ghi những mục được đưa vào, trả về giá trị cũ của chúng (trống là chưa từng chọn)."""
    moi = {t: _nhieu(t, str(g or "")) if t in NHIEU else " ".join(str(g or "").split())[:24] for t, g in moi.items()}
    for ten, gia in moi.items():
        if ten not in MUC:
            raise Loi(f"Giao diện không có mục {ten}. Đang có: {', '.join(MUC)}.")
        if MUC[ten][1] is not None and gia != "" and any(g not in MUC[ten][1] for g in (gia.split(",") if ten in NHIEU else [gia])):
            raise Loi(f"{MUC[ten][0]} không có lựa chọn {gia}. Chọn một trong: {', '.join(k for k in MUC[ten][1] if k)}.")
    cu = cua(nguoi)
    with kho.mo() as con:
        con.executemany(
            "INSERT INTO gd_dat VALUES(?,?,?) ON CONFLICT(nguoi, ten) DO UPDATE SET gia=excluded.gia",
            [(nguoi, t, g) for t, g in moi.items() if g],
        )
        con.executemany("DELETE FROM gd_dat WHERE nguoi=? AND ten=?", [(nguoi, t) for t, g in moi.items() if not g])
    return {t: cu.get(t, "") for t in moi}


def ra(nguoi: str) -> dict:
    """Thêm `anh`: dấu của từng ảnh riêng, nằm trong địa chỉ ảnh nên đổi ảnh là trình duyệt tải bản mới."""
    return cua(nguoi) | {"anh": {a["loai"]: a["dau"] for a in kho.doc("", "SELECT loai, dau FROM gd_anh WHERE nguoi=?", nguoi)}}


@router.get("")
def _xem(n: dict = Depends(ai)):
    return ra(n["ma"])


@router.patch("")
def _dat(than: dict = Body(), n: dict = Depends(ai)):
    dat(n["ma"], than)
    return ra(n["ma"])


@router.get("/anh/{loai}")
def _anh(loai: str, n: dict = Depends(ai)):
    a = kho.mot("", "SELECT kieu, du FROM gd_anh WHERE nguoi=? AND loai=?", n["ma"], loai)
    if not a:
        raise Loi("Chưa có ảnh này.", ma=404)
    return Response(
        a["du"], media_type=a["kieu"], headers={"Cache-Control": "private, max-age=31536000, immutable"}
    )  # địa chỉ có kèm dấu của ảnh


@router.post("/anh/{loai}")
def _dat_anh(loai: str, tep: UploadFile, n: dict = Depends(ai)):
    du = tep.file.read(TRAN_ANH + 1)
    kieu = next((k for dau, k in _DAU_ANH.items() if du.startswith(dau)), None)
    if loai not in ANH or not kieu:
        raise Loi("Tệp này không phải ảnh PNG, JPG hay WebP.", "Chọn một tệp ảnh khác.")
    if len(du) > TRAN_ANH:
        raise Loi("Ảnh lớn hơn 2 MB.", "Chọn ảnh nhỏ hơn.", 413)
    with kho.mo() as con:
        con.execute("INSERT OR REPLACE INTO gd_anh VALUES(?,?,?,?,?)", (n["ma"], loai, kieu, hashlib.md5(du).hexdigest()[:10], du))
    return ra(n["ma"])


@router.delete("/anh/{loai}")
def _bo_anh(loai: str, n: dict = Depends(ai)):
    kho.ghi("", "DELETE FROM gd_anh WHERE nguoi=? AND loai=?", n["ma"], loai)
    return ra(n["ma"])


# ---------- đổi bằng lời ----------
CONG_CU = [
    mt.Tool(
        name="doi_giao_dien",
        description="Đổi giao diện trang Zero của người đang nói, đổi ngay lúc này: tông sáng tối, màu nhấn, cỡ chữ, tên gọi của trợ lý, âm thanh, múi giờ, tiền tệ, linh vật ở mép màn. "
        "Chỉ đưa các mục cần đổi. Màu họ nói không có sẵn thì chọn màu gần nhất rồi nói rõ. Muốn đặt lại như ban đầu thì đưa chữ trống. Logo và ảnh riêng thì họ tự chọn ở trang Cài đặt. Họ nói tuổi hay năm sinh thì chọn con giáp của năm đó, nói nghề hay sở thích thì chọn đồ đeo và món hợp với nó.",
        inputSchema={
            "type": "object",
            "additionalProperties": False,
            "minProperties": 1,
            "properties": {
                t: {
                    "type": "string",
                    "description": nhan
                    + (
                        ": "
                        + ", ".join(f"{k or 'trống'} là {v}" for k, v in chon.items())
                        + (
                            f". Được tối đa {NHIEU[t]} thứ một lúc, cách nhau dấu phẩy, đưa đủ cả thứ đang có muốn giữ"
                            if t in NHIEU
                            else ""
                        )
                        if chon
                        else " hiện trên trang và cũng là tên họ gọi bạn, tối đa 24 chữ cái"
                    )
                    + ".",
                }
                for t, (nhan, chon) in MUC.items()
            },
        },
    )
]
NHAN = {"doi_giao_dien": ("Đổi giao diện", "")}
GHI = {"doi_giao_dien"}


def _chu(ten: str, gia: str) -> str:
    return ", ".join((MUC[ten][1] or {}).get(g, g) for g in (gia.split(",") if ten in NHIEU else [gia])) or "như ban đầu"


def goi(l, ten_cong_cu: str, a: dict) -> str:
    cu, truoc = dat(l.nguoi["ma"], a), l.vet.get("mang", {}).get("giao_dien", {"cu": {}})["cu"]
    l.ke("giao_dien", {"cu": {**cu, **truoc}, "moi": ra(l.nguoi["ma"])})  # đổi hai lần trong một lượt thì Hoàn tác về trước lần đầu
    return "Đã đổi trên trang: " + "; ".join(f"{MUC[t][0].lower()} {_chu(t, g)} (trước là {_chu(t, cu[t])})" for t, g in a.items()) + "."


def loi_dan(bo_nao: str, nguoi: dict) -> str:
    d = cua(nguoi["ma"])
    dong = [
        f"- {nguoi['ten']} làm nghề {MUC['nghe'][1][d['nghe']]}. Lấy ví dụ, chữ dùng và cách trình bày quen với nghề đó. Đừng giảng lại điều người trong nghề đã biết."
        if d.get("nghe")
        else "",
        f"- Tính nết {nguoi['ten']} chọn cho bạn: {MUC['lv_tinh'][1][d['lv_tinh']]}. {TINH[d['lv_tinh']]} Chỉ ở lời trò chuyện, không ở tệp hay thư soạn hộ. Lúc báo lỗi, tin xấu hay việc gấp thì không đùa."
        if d.get("lv_tinh") in TINH
        else "",
        f"- {nguoi['ten']} đặt tên cho bạn là {d['ten']}. Nói về mình thì dùng tên này." if d.get("ten") else "",
        f"- Tiền không nói rõ loại nào thì hiểu là {TIEN[d['tien']]}." if d.get("tien") else "",
        f"- {nguoi['ten']} sống theo giờ {MUI_GIO[d['mui_gio']]} ({d['mui_gio']}). Giờ họ nói là giờ ở đó. Lịch của Zero chạy theo giờ của máy: đổi giờ rồi mới đặt, và nói lại cả hai."
        if d.get("mui_gio")
        else "",
    ]
    return "\n## Cách hiển thị\n" + "\n".join(x for x in dong if x) + "\n" if any(dong) else ""


def kem_cau(l) -> str:
    """Trang biết giờ ở múi giờ đã chọn, kể cả giờ mùa hè, nên trang gửi kèm."""
    gio = (json.loads(l.hoi["vet"]).get("trang") or {}).get("gio_noi_o") if l.hoi and l.hoi.get("vet") else None
    return f"[Ở chỗ {l.nguoi['ten']} đang là {str(gio)[:80]}]\n" if gio else ""
