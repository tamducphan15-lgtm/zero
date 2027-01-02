"""Khung chat đặt lên website của tiệm. Website dán một dòng script; khung chat là một trang của Zero nằm trong khung riêng, nên không đọc được gì của website và ngược lại."""

import hashlib
import html
import json
import re
import secrets
import time
from pathlib import Path

from fastapi import APIRouter, Header
from fastapi.responses import HTMLResponse, Response

from .. import kho
from ..duong import can
from ..kenh import Den, Kenh, Noi
from ..loi import Loi
from . import khach

WEB = Path(__file__).resolve().parent.parent.parent / "web"
TRAN_PHUT, TRAN_CHU = 20, 2000  # tin một phút của một khách, chữ một tin
_nhip: dict[str, list[float]] = {}


def _ten_mien(chu: str) -> str:
    m = re.fullmatch(r"(?:https?://)?([\w.-]+(?::\d+)?)(?:/.*)?", chu.strip().lower())
    if not m or "." not in m[1] and not m[1].startswith("localhost"):
        raise Loi("Chưa đọc được địa chỉ website.", "Viết như tiemcuatoi.vn.")
    return m[1].removeprefix("www.")


class Web(Kenh):
    ma, ten, nhan, tran = "web", "Khung chat website", "nhung", 4000
    phut, can = 5, ["tên miền", "website của tiệm"]
    o = [
        ("ten_mien", "Địa chỉ website của tiệm", "Ví dụ tiemcuatoi.vn. Khung chat chỉ mở được trên website này."),
        ("loi_chao", "Câu chào hiện sẵn", "Ví dụ: Dạ em chào anh chị, em giúp được gì ạ?"),
    ]
    hien = {"ten_mien", "loi_chao"}
    cac_buoc = ["Điền hai ô dưới đây rồi bấm Nối. Thử khung chat được ngay trên máy này."]
    buoc_sau = [
        "Bật tên miền riêng ở trang Dùng từ xa. Chưa có tên miền thì khách chưa thấy khung chat.",
        "Chép đoạn mã hiện ra trên thẻ của kênh.",
        "Gửi đoạn mã cho người làm web, hoặc tự dán vào trước chữ </body> của website.",
    ]

    async def kiem(self, bi_mat: dict) -> dict:
        t = _ten_mien(bi_mat["ten_mien"])
        return {"ngoai": "w" + hashlib.sha256(t.encode()).hexdigest()[:20], "ten": t, "bi_mat": {"ten_mien": t}}

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        return ""  # khung chat tự hỏi sổ, không phải đẩy đi đâu

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        return ""


KENH = Web()
router = APIRouter(prefix="/s/khung")


def _kenh(ma: str) -> tuple[str, dict]:
    for b in kho.moi_bo_nao():
        if h := kho.mot(b, "SELECT * FROM kh_kenh WHERE loai='web' AND ngoai=? AND xoa=0 AND bat=1", ma):
            return b, h
    raise Loi("Khung chat này không còn.", ma=404)


@router.get("/{ma}/nhung.js")
def _nhung(ma: str):
    """Đoạn chạy trên website của tiệm: một nút tròn, bấm thì mở khung. Địa chỉ của Zero lấy từ chính thẻ script."""
    _kenh(ma)
    return Response(
        (WEB / "js" / "nhung-khach.js").read_text("utf-8").replace("{MA}", ma),
        media_type="text/javascript",
        headers={"Cache-Control": "public, max-age=300"},
    )


@router.get("/{ma}")
def _trang(ma: str):
    try:
        b, h = _kenh(ma)
    except Loi as e:  # khách mở lại địa chỉ cũ: một trang nói rõ, không phải dòng mã của máy
        tin = json.dumps(
            {"loi": e.loi, "cach_sua": "Tiệm đã gỡ hoặc đang tắt khung này. Số điện thoại và địa chỉ của tiệm có trên website ạ."},
            ensure_ascii=False,
        )
        return HTMLResponse(
            (WEB / "xem-chung.html").read_text("utf-8").replace("{TEN}", "Khung chat không còn").replace("{TIN}", tin),
            e.ma,
            {"Cache-Control": "no-store", "X-Robots-Tag": "noindex"},
        )
    k = Noi(b, h).bi_mat
    tin = {
        "ma": ma,
        "chao": k["loi_chao"],
        "ten": khach._bot("ten_tiem")(b, h["bot"]) if khach._bot("ten_tiem") and h["bot"] else k["ten_mien"],
    }
    trang = (
        (WEB / "khung-khach.html")
        .read_text("utf-8")
        .replace("{TEN}", html.escape(tin["ten"]))
        .replace("{TIN}", json.dumps(tin, ensure_ascii=False).replace("<", "\\u003c"))
    )
    noi = " ".join(
        f"{g}://{m}"
        for g in ("http", "https")
        for m in (k["ten_mien"], "*." + k["ten_mien"])
        if not (m.startswith("*") and re.search(r"localhost|\d+\.\d+\.\d+\.\d+", m))
    )
    return HTMLResponse(trang, headers={"Content-Security-Policy": f"frame-ancestors 'self' {noi}", "Cache-Control": "no-cache"})


def _cuoc(phien: str) -> str:
    if not re.fullmatch(r"[\w-]{30,60}", phien or ""):
        raise Loi("Phiên chat không đúng.", ma=401)
    return hashlib.sha256(phien.encode()).hexdigest()[:32]


@router.post("/{ma}/vao")
def _vao(ma: str):
    _kenh(ma)
    return {"phien": secrets.token_urlsafe(32)}


@router.post("/{ma}/tin")
async def _gui(ma: str, chu: str = can(), ma_tin: str = can(), x_phien: str = Header("")):
    b, h = _kenh(ma)
    cuoc, nay = _cuoc(x_phien), time.monotonic()
    if not chu.strip():
        raise Loi("Chưa viết gì.")
    if len(chu) > TRAN_CHU:
        raise Loi(f"Tin dài quá {TRAN_CHU} chữ.")
    gan = _nhip[cuoc] = [t for t in _nhip.get(cuoc, []) if nay - t < 60]
    if len(gan) >= TRAN_PHUT:
        raise Loi("Anh chị nhắn hơi nhanh, đợi một chút rồi nhắn tiếp giúp em.", ma=429)
    gan.append(nay)
    if len(_nhip) > 5000:
        _nhip.clear()
    await khach.co_tin(b, h, Den(cuoc, ma_tin[:40], chu))
    return {}


@router.get("/{ma}/tin")
def _doc(ma: str, tu: int = 0, x_phien: str = Header("")):
    b, h = _kenh(ma)
    c = kho.mot(b, "SELECT ma FROM kh_cuoc WHERE kenh=? AND ngoai=?", h["ma"], _cuoc(x_phien))
    if not c:
        return {"tin": []}
    ds = kho.doc(
        b,
        "SELECT so, ma, vai, chu, tep, ngoai, luc FROM kh_tin WHERE cuoc=? AND so>? AND trang_thai='xong' ORDER BY so LIMIT 200",
        c["ma"],
        tu,
    )
    return {
        "tin": [
            {
                "so": t["so"],
                "ma": t["ma"],
                "vai": t["vai"],
                "chu": t["chu"],
                "anh": len(json.loads(t["tep"])),
                "ma_tin": t["ngoai"] if t["vai"] == "khach" else "",
                "luc": t["luc"],
            }
            for t in ds
        ]
    }


@router.get("/{ma}/anh/{tin}/{i}")
def _anh(ma: str, tin: str, i: int):
    """Mã tin là chuỗi ngẫu nhiên chỉ người trong cuộc chat biết, và chỉ ảnh của khung chat này mới lấy được."""
    b, h = _kenh(ma)
    if not kho.mot(b, "SELECT 1 FROM kh_tin t JOIN kh_cuoc c ON c.ma=t.cuoc WHERE t.ma=? AND c.kenh=?", tin, h["ma"]):
        raise Loi("Không có ảnh này.", ma=404)
    return khach._tep(tin, i, b)
