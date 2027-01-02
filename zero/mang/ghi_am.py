"""Tệp ghi âm cuộc họp: nghe trên máy này ở nền, chép ra một tệp chữ có mốc giờ, rồi lượt trả lời đọc tệp đó. Mỗi đoạn nghe xong là vào sổ ngay, nên tắt Zero giữa chừng thì mở lại nghe tiếp từ chỗ dở.

Phần nghe ở `zero/nghe_tep.py`. Người gửi câu kèm tệp ghi âm thì câu đó đợi ở `cho_san`, chưa gọi model."""

import asyncio
import json
import threading
import time
from collections import deque
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from .. import kho, luot, may_tieng, nghe_tep, nguoi, nhat_ky
from ..duong import bo
from ..loi import Loi
from . import tep, thu_muc

router = APIRouter()
BANG = [
    """CREATE TABLE ghi_am(ma TEXT PRIMARY KEY, duong TEXT NOT NULL, moc TEXT NOT NULL, giay REAL NOT NULL, toi REAL NOT NULL DEFAULT 0, trang_thai TEXT NOT NULL DEFAULT 'cho',
    loi TEXT NOT NULL DEFAULT '', chep TEXT NOT NULL DEFAULT '', tin TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE TABLE ghi_am_doan(ghi_am TEXT NOT NULL REFERENCES ghi_am(ma) ON DELETE CASCADE, tu REAL NOT NULL, den REAL NOT NULL, chu TEXT NOT NULL, ro INTEGER NOT NULL)"""
]
# trang_thai: cho | dang | xong | loi | dung. toi: đã nghe xong tới giây nào. chep: tệp lời chép. tin: câu trả lời đang đợi nghe xong
CHUA_TAI = "Muốn nghe tệp ghi âm, Zero cần tải bộ nghe tiếng Việt một lần, {mb} MB. Tiếng được nghe ngay trên máy này, không gửi đi đâu."
DOI = 540  # giây một lần read_file đợi nghe xong, quá thì hẹn gọi lại

_hang: deque[tuple[str, str]] = deque()
_tat = threading.Event()


def la_ghi_am(duong: str) -> bool:
    return Path(duong).suffix.lower() in nghe_tep.DUOI


def gio(giay: float) -> str:
    g = int(giay)
    return f"{g // 3600}:{g // 60 % 60:02}:{g % 60:02}" if g >= 3600 else f"{g // 60:02}:{g % 60:02}"


# ---------- nghe ở nền, lần lượt từng tệp ----------
def xep(b: str, duong: str, tin: str = "") -> str:
    """Xếp hàng nghe một tệp, trả về mã ghi âm. Tệp đã nghe rồi thì không nghe lại, dở thì nghe tiếp."""
    p = tep._co(b, duong)
    ten, moc = tep._ten(b, p), tep.moc(p)
    r = kho.mot(b, "SELECT * FROM ghi_am WHERE duong=? AND moc=?", ten, moc)
    if not r:
        r = {"ma": kho.ma_moi(), "duong": ten, "moc": moc, "giay": nghe_tep.dai(p), "luc": kho.bay_gio()}
        kho.them(b, "ghi_am", **r)
    elif r["trang_thai"] in ("loi", "dung"):
        kho.sua(b, "ghi_am", r["ma"], trang_thai="cho", loi="")
    if tin:
        kho.sua(b, "ghi_am", r["ma"], tin=tin)
    if r.get("trang_thai") not in ("xong", "dang") and (b, r["ma"]) not in _hang:
        _hang.append((b, r["ma"]))
    return r["ma"]


def _nghe(b: str, ma: str) -> None:
    r = kho.mot(b, "SELECT * FROM ghi_am WHERE ma=? AND trang_thai IN ('cho', 'dang')", ma)
    if not r:
        return
    kho.sua(b, "ghi_am", ma, trang_thai="dang")
    dau, tu, moc = time.monotonic(), r["toi"], r["toi"]

    def thoi() -> bool:
        return _tat.is_set() or not kho.mot(b, "SELECT 1 FROM ghi_am WHERE ma=? AND trang_thai='dang'", ma)

    try:
        for x in nghe_tep.nghe(tep._co(b, r["duong"]), tu, thoi):
            if isinstance(x, nghe_tep.Doan):
                with kho.mo(b) as con:  # chữ và chỗ đã nghe tới vào sổ cùng lúc: tắt ngang thì không sót đoạn, không lặp đoạn
                    con.execute("INSERT INTO ghi_am_doan VALUES(?,?,?,?,?)", (ma, x.tu, x.den, x.chu, x.ro))
                    con.execute("UPDATE ghi_am SET toi=? WHERE ma=?", (x.den, ma))
                moc = x.den
            elif x - moc > 5:
                moc = x
                kho.sua(b, "ghi_am", ma, toi=x)
        if thoi():
            return
        _viet(b, ma)
        kho.sua(b, "ghi_am", ma, trang_thai="xong", toi=r["giay"])
        nhat_ky.ghi(b, "Nghe tệp ghi âm", f"{r['duong']}: {gio(r['giay'] - tu)} tiếng trong {time.monotonic() - dau:.0f} giây")
    except Loi as e:
        kho.sua(b, "ghi_am", ma, trang_thai="loi", loi=f"{e.loi} {e.cach_sua or ''}".strip())
    except Exception as e:
        nhat_ky.log.exception("Không nghe được %s", r["duong"])
        kho.sua(b, "ghi_am", ma, trang_thai="loi", loi=f"Zero gặp lỗi lúc nghe tệp này ({type(e).__name__}).")


def _viet(b: str, ma: str) -> str:
    """Ghi tệp lời chép cạnh tệp ghi âm, trả về đường dẫn."""
    r, doan = kho.mot(b, "SELECT * FROM ghi_am WHERE ma=?", ma), kho.doc(b, "SELECT * FROM ghi_am_doan WHERE ghi_am=? ORDER BY tu", ma)
    p = tep._co(b, r["duong"])
    dong = [
        f"Lời chép tệp ghi âm: {p.name}",
        f"Dài {gio(r['giay'])}. Zero nghe trên máy này ngày {datetime.now():%d/%m/%Y}. Máy tự nghe nên có chữ sai, nhất là tên riêng và con số. Máy không tách được ai nói câu nào.",
        "Dấu (?) là đoạn máy nghe không chắc.",
        "",
        *(f"[{gio(d['tu'])}] " + ("" if d["ro"] else "(?) ") + (d["chu"] or "có tiếng nhưng không nghe ra chữ") for d in doan),
    ]
    if not doan:
        dong.append("(Không nghe thấy câu nào trong tệp này.)")
    with tep._sua(b):
        c = tep._khong_trung(p.with_name(f"{p.stem} (lời chép).txt"))
        c.write_text("\n".join(dong) + "\n", "utf-8", newline="\n")
    kho.sua(b, "ghi_am", ma, chep=(ten := tep._ten(b, c)))
    return ten


def _loi_chep(b: str, r: dict) -> str:
    """Đường dẫn lời chép. Ai xoá mất thì viết lại từ sổ."""
    return r["chep"] if (kho.thu_muc_tep(b) / r["chep"]).is_file() else _viet(b, r["ma"])


async def _lam_tiep() -> None:
    """Mở lại Zero: nghe nốt tệp dở, câu nào đang đợi thì trả lời tiếp."""
    for b in kho.moi_bo_nao():
        for r in kho.doc(
            b,
            "SELECT g.ma, g.duong, t.ma tin, h.nguoi FROM ghi_am g LEFT JOIN tin t ON t.ma=g.tin AND t.trang_thai='loi' LEFT JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE g.trang_thai IN ('cho', 'dang') ORDER BY g.luc",
        ):
            _hang.append((b, r["ma"]))
            if r["tin"]:
                try:
                    await luot.thu_lai(b, nguoi.theo_ma(r["nguoi"]), r["tin"])
                except Loi as e:
                    nhat_ky.ghi(b, "Không tự trả lời tiếp được", f"{r['duong']}: {e.loi}", loi=True)


async def chay_nen() -> None:
    _hang.clear()
    _tat.clear()
    try:
        await _lam_tiep()
        while True:
            if _hang and may_tieng.GOI["nghe"].co():
                await asyncio.to_thread(_nghe, *_hang.popleft())
            else:
                await asyncio.sleep(0.3)
    finally:
        _tat.set()


def doi_tep(b: str, cu: str, moi: str) -> None:
    for cot in ("duong", "chep"):
        kho.ghi(
            b, f"UPDATE ghi_am SET {cot}=?1 || substr({cot}, ?2) WHERE {cot}=?3 OR substr({cot}, 1, ?2)=?3 || '/'", moi, len(cu) + 1, cu
        )


# ---------- lượt trả lời ----------
KEM = """[{ke}
Lời chép do máy nghe: hay sai chữ, sai tên riêng và con số, không tách được ai nói câu nào. Dấu (?) là đoạn nghe không chắc.
- Đọc trọn lời chép bằng `read_file` trước khi viết. Đó là nguồn, chỉ lấy ý từ đó.
- Dời tệp ghi âm và lời chép vào `_du-an/<việc>/_du-lieu/`. Thứ làm ra để ở `_du-an/<việc>/`.
- Họ không dặn gì khác thì họ cần biên bản cuộc họp bằng Word: dòng "Ghi âm:" kèm tên tệp ghi âm, các điều đã chốt, bảng việc (việc, ai làm, hạn, mốc), điều còn bỏ ngỏ, chỗ nghe chưa rõ. Mục nào không có thì bỏ.
- Điều chốt nào, việc nào cũng kèm mốc trong ngoặc vuông như lời chép, ví dụ [03:12], cả trong Word lẫn trong câu trả lời: trên trang Zero bấm vào là nghe đúng đoạn đó.
- Ai làm, hạn nào mà lời chép không nói rõ thì ghi "chưa rõ" kèm mốc. Đừng đoán ai đang nói, đừng lập danh sách người dự. "Trước thứ tư" thì giữ nguyên lời, đừng tự đổi ra ngày. Con số, cái tên nằm trong đoạn (?) thì đưa vào mục nghe chưa rõ.
- Nói một câu cho họ biết đây là máy nghe, và mốc nào nên nghe lại trước khi gửi biên bản đi.]

"""


def _ke(b: str, r: dict) -> str:
    return f"Tệp ghi âm {r['duong']}, dài {gio(r['giay'])}, đã nghe xong ngay trên máy này. Lời chép có mốc giờ: {_loi_chep(b, r)}"


def _xin_tai(l: "luot.Luot") -> Loi:
    mb = may_tieng.GOI["nghe"].mb
    l.ke("tai_nghe", {"mb": mb})
    return Loi(CHUA_TAI.format(mb=mb), "Tải ở Cài đặt, mục Giọng nói, rồi bấm Thử lại.")


async def _co_bo_nghe(l: "luot.Luot") -> None:
    g = may_tieng.GOI["nghe"]
    while g.viec and not g.viec.done():
        l.dang_cho("nghe", chu=f"Đang tải bộ nghe, {g.ra()['phan']}%")
        await asyncio.sleep(0.5)
    if not g.co():
        raise _xin_tai(l)


async def cho_san(l: "luot.Luot") -> str:
    """Câu có tệp ghi âm thì đợi nghe xong mới gọi model. Câu sau trong cùng cuộc vẫn nhớ đang nói tới bản ghi nào, để mốc giờ còn bấm được."""
    ds = [] if l.cha else [t for t in json.loads(l.hoi["tep"]) if la_ghi_am(t)]
    if not ds:
        if cu := kho.mot(
            l.bo_nao, "SELECT vet ->> '$.mang.ghi_am' g FROM tin WHERE hoi_thoai=? AND g IS NOT NULL ORDER BY so DESC LIMIT 1", l.hoi_thoai
        ):
            l.ke("ghi_am", json.loads(cu["g"]))
        return ""
    await _co_bo_nghe(l)
    cac, xong, cam = [], [], ""
    for t in ds:
        try:
            cac.append(await asyncio.to_thread(xep, l.bo_nao, t, l.ma))
        except nghe_tep.KhongTieng as e:  # đoạn phim không có tiếng: họ có thể nhờ việc khác với nó
            cam += f"[{e.loi}]\n"
    try:
        for ma in cac:
            while (r := kho.mot(l.bo_nao, "SELECT * FROM ghi_am WHERE ma=?", ma))["trang_thai"] != "xong":
                if r["trang_thai"] in ("loi", "dung"):
                    raise Loi(r["loi"] or "Đã dừng nghe tệp này.")
                l.dang_cho(
                    "nghe",
                    chu=f"Đang nghe {Path(r['duong']).name}, tới {gio(r['toi'])} trên {gio(r['giay'])}"
                    if r["trang_thai"] == "dang"
                    else f"Đang đợi nghe {Path(r['duong']).name}",
                )
                await asyncio.sleep(0.5)
            xong.append(r)
    except asyncio.CancelledError:
        if l.ly_do_dung[0] == "dung":  # người bấm Dừng. Zero đang tắt thì để nguyên, mở lại nghe tiếp
            kho.ghi(l.bo_nao, "UPDATE ghi_am SET trang_thai='dung' WHERE tin=? AND trang_thai IN ('cho', 'dang')", l.ma)
        raise
    if xong:
        l.ke("ghi_am", [{"ma": r["ma"], "ten": Path(r["duong"]).name} for r in xong])
    return cam + (KEM.format(ke="\n".join([await asyncio.to_thread(_ke, l.bo_nao, r) for r in xong])) if xong else "")


def doc(l: "luot.Luot", p: Path) -> str:
    """`read_file` trên một tệp ghi âm. Chạy ở luồng riêng."""
    if not may_tieng.GOI["nghe"].co():
        raise _xin_tai(l)
    b = l.bo_nao
    ma, het = xep(b, tep._ten(b, p)), time.monotonic() + DOI
    while (
        (r := kho.mot(b, "SELECT * FROM ghi_am WHERE ma=?", ma))["trang_thai"] in ("cho", "dang")
        and time.monotonic() < het
        and not l.viec.done()
    ):
        time.sleep(0.5)
    if r["trang_thai"] in ("cho", "dang"):
        return f"Đang nghe {p.name}, tới {gio(r['toi'])} trên {gio(r['giay'])}. Gọi lại read_file với đúng tệp này để đợi tiếp."
    if r["trang_thai"] != "xong":
        raise Loi(r["loi"] or "Đã dừng nghe tệp này.")
    l.ke("ghi_am", [{"ma": ma, "ten": p.name}])
    return KEM.format(ke=_ke(b, r))


# ---------- nghe lại đúng đoạn ----------
@router.get("/api/ghi-am")
def cua_tep(duong: str, b: str = Depends(bo)):
    """Các bản ghi âm mà mốc giờ trong tệp này nói tới: chính tệp lời chép, hay các bản ghi cùng mảng việc."""
    ds = [
        r
        for r in kho.doc(b, "SELECT ma, duong, chep FROM ghi_am WHERE trang_thai='xong' ORDER BY luc DESC")
        if (kho.thu_muc_tep(b) / r["duong"]).is_file()
    ]
    viec = thu_muc.goc_viec(duong)
    ds = [r for r in ds if r["chep"] == duong] or [r for r in ds if viec and thu_muc.goc_viec(r["duong"]) == viec]
    return [{"ma": r["ma"], "ten": Path(r["duong"]).name} for r in ds]


@router.get("/api/ghi-am/{ma}/tieng")
def tieng(ma: str, b: str = Depends(bo)):
    if not (r := kho.mot(b, "SELECT duong FROM ghi_am WHERE ma=?", ma)):
        raise Loi("Không có bản ghi âm này.", ma=404)
    return FileResponse(tep._co(b, r["duong"]), headers={"Cache-Control": "no-cache"})
