"""Tạo chatbot một mạch: chọn nơi trực, bot nói gì, thử, nối kênh, bật. Chỉ giữ chỗ đang làm dở và ghép ba thứ đã có: kênh (`khach.py`), tài liệu trong một việc của thư mục trợ lý (`viec_khach.py`), bot (`bot_khach.py`)."""

import re
from pathlib import Path

from fastapi import APIRouter, Body, Depends

from .. import ghi_chu, kho, kiem_khach, nhat_ky
from ..duong import ai, bo, can, quan
from ..loi import Loi
from ..nguoi import la_quan_ly
from . import bot_khach, khach, mang_viec, tep, viec_khach

router = APIRouter(prefix="/api/tao-chatbot")
# Đang làm dở tới đâu, một bản cho cả trợ lý, ở kh_dat: {loai, kenh, kenh_them, bot, lap, dien, tep, thu}. lap: bot do chính mạch này lập. kenh_them: các Trang nối cùng lúc, cùng về bot đó. dien: các ô về tiệm. tep: tệp Zero đã viết từ các ô đó.
O_TIEM = (("ban", "Bảng giá"), ("gio", "Giờ mở cửa"), ("dia_chi", "Địa chỉ"), ("giao", "Giao hàng"), ("khac", "Khách hay hỏi gì nữa"))


def _dang_tao(b: str) -> dict:
    """Bản dở, bỏ thứ không còn, kèm bước phải làm tiếp: 1 chọn nơi trực, 2 bot nói gì, 3 thử, 4 nối kênh, 5 bật. Thấy bot nói đúng giá tiệm mình rồi thì mới có sức qua chỗ nối khó."""
    t = khach.dat(b, "tao_bot") or {}
    k = t.get("kenh") and kho.mot(b, "SELECT ma, loai, ten, bot FROM kh_kenh WHERE ma=? AND xoa=0", t["kenh"])
    x = t.get("bot") and kho.mot(b, "SELECT ma, ten FROM bk_bot WHERE ma=? AND xoa=0", t["bot"])
    t = {**t, "kenh": k["ma"] if k else "", "bot": x["ma"] if x else ""}
    buoc = 1 if not (t.get("loai") or k) else 2 if not x else 3 if not t.get("thu") else 4 if not k else 5
    return {
        **t,
        "buoc": buoc,
        "ten_kenh": k["ten"] if k else "",
        "co_san": bool(x) and t.get("lap") != x["ma"],
        "dang_do": bool(t.get("loai") or k or x),
    }


@router.get("")
def _xem_tao(n: dict = Depends(ai), b: str = Depends(bo)):
    return _dang_tao(b) if la_quan_ly(b, n) else {"buoc": 1, "dang_do": False}  # nhân viên không thấy thư mục của Chủ


@router.put("", dependencies=[Depends(quan)])
def _dat_tao(t: dict = Body(), b: str = Depends(bo)):
    """Ghi lại một bước. Đổi nơi trực thì kênh của nơi cũ bỏ ra khỏi mạch, kênh đó vẫn còn nối."""
    cu = khach.dat(b, "tao_bot") or {}
    moi = {k: t[k] for k in ("loai", "kenh", "kenh_them", "bot", "thu") if k in t}
    if moi.get("kenh"):
        h = khach._lay_kenh(b, moi["kenh"])
        moi |= {"loai": h["loai"], "kenh_them": [str(x) for x in moi.get("kenh_them") or []]}
    elif "loai" in moi and moi["loai"] != cu.get("loai"):
        if moi["loai"] not in khach.cac_kenh():
            raise Loi("Không có loại kênh này.", ma=404)
        moi |= {"kenh": "", "kenh_them": []}
    khach.ghi_dat(b, "tao_bot", cu | moi)
    return _giao_kenh(b)


def _gach(chu: str) -> str:
    """Mỗi dòng một gạch đầu dòng: chỗ đọc bảng giá nhờ đó biết đâu là tên mục, đâu là món."""
    return "\n".join("- " + re.sub(r"^[-*•]\s+", "", d.strip()) for d in kiem_khach.SO_NGUON.sub("", chu).splitlines() if d.strip())


def _giao_kenh(b: str) -> dict:
    """Đủ cả bot lẫn kênh thì bot trực các kênh đó ngay. Bot mới còn tắt nên chưa soạn gì."""
    if (r := _dang_tao(b))["bot"] and r["kenh"]:
        for k in (r["kenh"], *r.get("kenh_them", [])):
            kho.ghi(b, "UPDATE kh_kenh SET bot=? WHERE ma=? AND xoa=0", r["bot"], k)
    return r


@router.delete("", dependencies=[Depends(quan)])
def _bo_tao(b: str = Depends(bo)):
    khach.ghi_dat(b, "tao_bot", {})
    return {}


def _ten_tep(goc: Path, cho: str, shop: str) -> str:
    ten = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", f"Thông tin {shop}").strip(". ")
    return next(d for i in range(1, 1000) if not (goc / (d := f"{cho}/{ten}{f' {i}' if i > 1 else ''}.md")).exists())


def _viet_tep(p: Path, shop: str, dien: dict[str, str]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        f"---\nghi chú: Bot đọc tệp này để trả lời khách. Đừng ghi chuyện trong nhà ở đây.\n---\n# {shop}\n"
        + "".join(f"\n## {ten}\n{_gach(dien[k])}\n" for k, ten in O_TIEM if dien[k]),
        "utf-8",
    )


@router.post("/tep", dependencies=[Depends(quan)])
def _them_tep(duong: str = can(), b: str = Depends(bo)):
    """Tệp vừa thả vào `_du-lieu/` của việc trong mạch này: ghi vào mục Nguồn, để Zero cũng biết lấy giá ở đó. Tệp đưa vào từ lúc tạo trợ lý mà chưa xếp thì xếp vào đây."""
    viec = bot_khach.lay(b, _dang_tao(b)["bot"])["dat"]["viec"]
    if duong in _chua_xep(b):
        duong = tep.chuyen([duong], f"{viec}/_du-lieu", b)["duong"][0]
    if duong not in viec_khach.cac_tep(b, viec):
        raise Loi("Bot chưa đọc được loại tệp này.", "Dùng Word, Excel, PDF, csv hoặc tệp chữ.")
    viec_khach.ghi_nguon(b, viec, Path(duong).stem, duong)
    return {}


@router.post("/bot", dependencies=[Depends(quan)])
def _tao_mot_mach(t: dict = Body(), b: str = Depends(bo)):
    """Bước 2: từ mấy ô về tiệm thành một tệp thông tin và một bot đọc tệp đó. Quay lại sửa thì ghi đè đúng tệp và bot đó. Tệp chỉ có chữ người vừa viết cho khách đọc."""
    khach.chi_tro_ly_khach(b)
    dang, shop = khach.dat(b, "tao_bot") or {}, str(t.get("shop") or "").strip()[:80]
    dien = {k: str(t.get(k) or "").strip()[: 6000 if k == "ban" else 1000] for k, _ in O_TIEM}
    if not shop:
        raise Loi("Chưa ghi tên tiệm.", "Bot viết câu trả lời theo giọng của tiệm này.")
    if not any(dien.values()) and t.get("viec") in (None, "", "moi") and not t.get("co_tep"):
        raise Loi("Bot chưa có gì để nói.", "Viết ít nhất vài món kèm giá, hoặc thêm tệp bảng giá.")
    x = (
        dang.get("lap") and dang["lap"] == dang.get("bot") and kho.mot(b, "SELECT * FROM bk_bot WHERE ma=? AND xoa=0", dang["bot"])
    )  # chỉ ghi đè bot do chính mạch này lập
    goc = kho.thu_muc_tep(b)
    viec = viec_khach.chon(b, str(t.get("viec") or "moi"))
    if any(dien.values()):
        tep = dang["tep"] if x and str(dang.get("tep")).startswith(viec + "/") else _ten_tep(goc, f"{viec}/_du-lieu", shop)
        _viet_tep(goc / tep, shop, dien)
        viec_khach.ghi_nguon(b, viec, "Thông tin tiệm", tep)
        dang |= {"tep": tep}
    than = {"ten": str(t.get("ten") or "").strip() or f"Bot {shop}"[:60], "dat": {"shop": shop, "viec": viec}}
    if x:
        kho.sua(b, "bk_bot", x["ma"], **bot_khach._chuan(b, than, bot_khach._mo(x)))
        ma = x["ma"]
    else:
        ma = kho.ma_moi()
        kho.them(b, "bk_bot", ma=ma, luc=kho.bay_gio(), **bot_khach._chuan(b, than, None))
        nhat_ky.ghi(b, "Thêm bot khách", than["ten"])
    khach.ghi_dat(
        b, "tao_bot", dang | {"bot": ma, "lap": ma, "dien": {**dien, "shop": shop, "ten": than["ten"], "viec": viec}, "thu": False}
    )
    return _giao_kenh(b)


@router.post("/xong", dependencies=[Depends(quan)])
async def _xong_tao(b: str = Depends(bo)):
    """Bước 5: bot bắt đầu soạn sẵn cho khách ở các kênh đã giao."""
    r = _dang_tao(b)
    if not r["bot"] or not r["kenh"]:
        raise Loi("Chưa có bot nào để bật." if not r["bot"] else "Chưa nối kênh nên bot chưa có chỗ trực.", ma=409)
    await bot_khach._sua(r["bot"], {"che_do": "soan"}, b)
    khach.ghi_dat(b, "tao_bot", {})
    return {"bot": r["bot"], "kenh": r["kenh"]}


def _ten_shop(b: str) -> str:
    return (
        kho.mot(b, "SELECT dat ->> '$.shop' shop FROM bk_bot WHERE xoa=0 ORDER BY rowid LIMIT 1")
        or kho.mot("", "SELECT ten shop FROM bo_nao WHERE ma=?", b)
    )["shop"]


def _chua_xep(b: str) -> list[str]:
    """Tệp bot đọc được mà trợ lý đang có, chưa nằm trong việc nào. Tên giống bảng giá đứng trước."""
    goc = ghi_chu.goc_tep(b)
    ds = [x["duong"] for x in mang_viec._xep(goc, goc)[1] if Path(x["duong"]).suffix.lower() in viec_khach.DOC_DUOC]
    return sorted(ds, key=lambda d: not re.search(r"\b(?:gia|menu|thuc don)\b", kiem_khach.gon(Path(d).stem)))


@router.get("/dien-ho", dependencies=[Depends(quan)])
def _dien_ho(b: str = Depends(bo)):
    """Tên tiệm để sẵn trong ô, và vài tệp đã đưa vào từ lúc tạo trợ lý để khỏi tải lại. Giá, giờ mở cửa thì bot đọc thẳng ở tài liệu của việc."""
    return {"shop": _ten_shop(b), "tep": _chua_xep(b)[:3]}
