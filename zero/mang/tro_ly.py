"""Các trợ lý trên máy này: tạo, xếp, ai dùng được, thùng rác. Mỗi trợ lý là một bản ghi `bo_nao` ở sổ chung và một thư mục riêng (`thu_muc`).

Trợ lý trong thùng rác hay đã cất thì không ai mở được, không việc nào chạy; dữ liệu còn nguyên, thư mục người dùng thấy dời vào `cho_de.RAC`. Xuất ra tệp và nhập lại ở `goi_tro_ly`."""

import asyncio
import os
import re
import time
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import bao, kho, luot, may, nguoi, nhat_ky, tg_bot
from ..duong import ai, can, chi_chu, tuy
from ..loi import Loi
from ..xung_ho import Anh
from . import thu_muc as nha_tro_ly

GIU_XOA = 30  # ngày
LOAI = ("nha", "khach")  # làm việc với người trong nhà, hay trả lời người ngoài
HINH = (
    "meo",
    "cho",
    "tho",
    "gau",
    "cao",
    "cu",
    "ga",
    "chuot",
    "trau",
    "ho",
    "rong",
    "ran",
    "ngua",
    "de",
    "khi",
    "heo",
    "may",
)  # `LOAI` ở web/js/linh-vat/nhan-vat.js
MAU = ("bien", "la", "hong", "tim", "kem", "cam", "nang", "ngoc")


# ---------- sổ ----------
def lay(ma: str, rac: bool = False) -> dict:
    b = kho.mot("", "SELECT * FROM bo_nao WHERE ma=?", ma)
    if not b or bool(b["xoa_luc"]) != rac:
        raise Loi("Không có trợ lý này.", ma=404)
    return b


def vai_cua(ma: str, n: dict) -> str:
    """ "quan_ly", "dung", hay trống là không ở trong. Chủ của máy ở trong trợ lý nào thì quản trợ lý đó."""
    v = kho.mot("", "SELECT vai FROM vai WHERE bo_nao=? AND nguoi=?", ma, n["ma"])
    return "" if not v else "quan_ly" if n["la_chu"] else v["vai"]


def trong(ma: str, n: dict = Depends(ai)) -> dict:
    """Người ở trong trợ lý này. Chủ của máy mà không ở trong thì cũng không mở được."""
    if not vai_cua(ma, n):
        raise Loi(f"{Anh(n)} không ở trong trợ lý này.", ma=403)
    return lay(ma)


def quan(ma: str, n: dict = Depends(ai)) -> dict:
    b = trong(ma, n)
    if vai_cua(ma, n) != "quan_ly":
        raise Loi("Chỉ người quản lý trợ lý này làm được việc này.", ma=403)
    return b


def quan_nguoi(ma: str, n: dict = Depends(ai)) -> dict:
    """Thêm bớt người: người quản lý. Trợ lý không còn ai thì Chủ nhận về được."""
    if n["la_chu"] and not kho.mot("", "SELECT 1 FROM vai WHERE bo_nao=?", ma):
        return lay(ma)
    return quan(ma, n)


def _xoa_duoc(ma: str, n: dict) -> None:
    if not n["la_chu"] and vai_cua(ma, n) != "quan_ly":
        raise Loi("Chỉ người quản lý trợ lý này hay Chủ xoá được.", ma=403)


def _xuat_duoc(ma: str, n: dict) -> bool:
    """Tệp xuất mang theo trò chuyện của mọi người trong đó: Chủ, hoặc người quản lý khi chỉ có mình họ."""
    return vai_cua(ma, n) == "quan_ly" and (bool(n["la_chu"]) or len(kho.doc("", "SELECT 1 FROM vai WHERE bo_nao=?", ma)) == 1)


def xuat(ma: str, n: dict = Depends(ai)) -> dict:
    b = quan(ma, n)
    if not _xuat_duoc(ma, n):
        raise Loi("Trong này có trò chuyện của người khác nên chỉ Chủ xuất ra được.", ma=403)
    return b


def _cac_nguoi(ma: str) -> list[dict]:
    return kho.doc("", "SELECT n.ma, n.ten, v.vai FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=? ORDER BY n.luc, n.rowid", ma)


def danh_sach(n: dict) -> dict:
    """Trợ lý của người này. Chủ thấy thêm các trợ lý khác, chỉ tên và ai dùng."""
    cua = [b["ma"] for b in nguoi.bo_nao_cua(n["ma"])]
    moi = {b["ma"]: b for b in kho.doc("", "SELECT ma, ten, loai, hinh, mau, xoa_luc, cat FROM bo_nao ORDER BY luc, rowid")}

    def ra(b: dict) -> dict:
        return {**{c: b[c] for c in ("ma", "ten", "loai", "hinh", "mau")}, "nguoi": _cac_nguoi(b["ma"]), "cua_toi": b["ma"] in cua}

    return {
        "ds": [ra(moi[m]) for m in cua] + ([ra(b) for m, b in moi.items() if m not in cua and not b["xoa_luc"]] if n["la_chu"] else []),
        "rac": [
            {**ra(b), "cat": bool(b["cat"]), "bo_han": _han(b["xoa_luc"]), "dang_bat": dang_bat(b["ma"])}
            for b in moi.values()
            if b["xoa_luc"] and (n["la_chu"] or vai_cua(b["ma"], n) == "quan_ly")
        ],
        "nguoi": kho.doc("", "SELECT ma, ten FROM nguoi ORDER BY luc, rowid"),
    }


def chi_tiet(b: dict, n: dict) -> dict:
    """Trang của trợ lý. `ung_dung`: người mới vào dùng được ngay, nên ứng dụng chỉ mở cho vài người thì không kể."""
    ma = b["ma"]
    return {
        **{c: b[c] for c in ("ma", "ten", "loai", "hinh", "mau")},
        "nguoi": _cac_nguoi(ma),
        **co(b),
        "quan": vai_cua(ma, n) == "quan_ly",
        "xuat": _xuat_duoc(ma, n),
        "cuoc": kho.mot(ma, "SELECT count(*) n FROM hoi_thoai WHERE loai=''")["n"],
        "dang_bat": dang_bat(ma),
        "ket": _ket(ma),
        "ung_dung": [x["ten"] for x in kho.doc(ma, "SELECT ten FROM ket_noi WHERE bat=1 AND chi_dinh=0 ORDER BY rowid")],
    }


# Những thứ tự chạy của một trợ lý: {tên: (đếm cái đang bật, tắt hết)}. Liên kết chia sẻ nằm ở sổ chung, còn lại ở sổ của trợ lý
_TU_CHAY = {
    "viec": ("SELECT count(*) n FROM viec WHERE bat=1 AND xoa=0", "UPDATE viec SET bat=0"),
    "su_kien": ("SELECT count(*) n FROM sk_nguon WHERE bat=1 AND xoa=0", "UPDATE sk_nguon SET bat=0"),
    "kenh": ("SELECT count(*) n FROM kh_kenh WHERE bat=1 AND xoa=0", "UPDATE kh_kenh SET bat=0"),
    "telegram": (
        "SELECT count(*) n FROM tg_bot WHERE trang_thai<>'loi'",
        "UPDATE tg_bot SET trang_thai='loi', loi='Đang tắt từ lúc trợ lý được cất hay xoá.', cach_sua='Bấm Thử lại để bật.'",
    ),
    "lien_ket": (
        "SELECT count(*) n FROM chia_se WHERE thu_hoi=0 AND het_han>? AND bo_nao=?",
        "UPDATE chia_se SET thu_hoi=? WHERE thu_hoi=0 AND bo_nao=?",
    ),
}


def dang_bat(ma: str) -> dict[str, int]:
    return {ten: n for ten, (dem, _) in _TU_CHAY.items() if (n := kho.mot(*_o_so(ten, ma, dem))["n"])}


def _tat_het(ma: str) -> None:
    for ten, (_, tat) in _TU_CHAY.items():
        kho.ghi(*_o_so(ten, ma, tat))


def _o_so(ten: str, ma: str, lenh: str) -> tuple:
    return ("", lenh, time.time(), ma) if ten == "lien_ket" else (ma, lenh)


def _ket(ma: str) -> list[str]:
    """Những người chỉ có trợ lý này: bỏ nó đi thì họ không còn chỗ vào."""
    with kho.mo() as con:
        return [n["ten"] for n in _cac_nguoi(ma) if not _con_cho_khac(con, n["ma"], ma)]


def _han(luc: str) -> str:
    return (datetime.fromisoformat(luc) + timedelta(days=GIU_XOA)).isoformat()


def ten_gon(ten: str | None) -> str:
    if not (ten := (ten or "").strip()[:60]):
        raise Loi("Trợ lý cần có tên.")
    return ten


def vao_so(ma: str, ten: str, thu_muc: str, vai: list[tuple[str, str]], loai: str = "nha", hinh: str = "", mau: str = "") -> None:
    with kho.mo() as con:
        so = con.execute("SELECT count(*) FROM bo_nao").fetchone()[0]
        con.execute(
            "INSERT INTO bo_nao(ma, ten, luc, thu_muc, loai, hinh, mau) VALUES(?,?,?,?,?,?,?)",
            (ma, ten, kho.bay_gio(), thu_muc, loai, hinh or HINH[so % len(HINH)], mau or MAU[so % len(MAU)]),
        )
        for n, v in vai:
            _cho_vao(con, ma, n, v)


def _cho_vao(con, ma: str, nguoi_: str, vai: str) -> None:
    con.execute(
        "INSERT OR IGNORE INTO vai(nguoi, bo_nao, vai, thu) SELECT ?, ?, ?, ifnull(max(thu), 0)+1 FROM vai WHERE nguoi=?",
        (nguoi_, ma, vai, nguoi_),
    )


def _xet_hinh(hinh: str | None, mau: str | None) -> None:
    if hinh and hinh not in HINH or mau and mau not in MAU:
        raise Loi("Hình hay màu của trợ lý không đúng.")


def tao(
    n: dict,
    ten: str | None,
    thu_muc: str | None = None,
    *,
    loai: str = "nha",
    hinh: str = "",
    mau: str = "",
    viec: str = "",
    cac_nguoi: list[str] = (),
) -> dict:
    """`viec`: câu người dùng tả trợ lý này làm gì, thành dòng quy định đầu tiên. `cac_nguoi`: ai dùng chung ngay từ đầu."""
    ngoai = str(_thu_muc_ngoai(thu_muc)) if thu_muc else ""
    if loai not in LOAI:
        raise Loi("Loại trợ lý không đúng.")
    _xet_hinh(hinh, mau)
    if not all(map(nguoi.theo_ma, cac_nguoi)):
        raise Loi("Có người vừa bị gỡ khỏi máy này.", "Mở lại hộp Tạo trợ lý rồi chọn lại.", 404)
    ma = kho.ma_moi()
    vao_so(
        ma,
        ten_gon(ten or Path(ngoai).name),
        ngoai,
        [(n["ma"], "quan_ly"), *((m, "dung") for m in cac_nguoi if m != n["ma"])],
        loai,
        hinh,
        mau,
    )
    try:
        nha_tro_ly.chuyen(ma, "Đã chép thư mục vào trợ lý mới", moi=True)
    except Exception:  # không để lại một trợ lý dở dang, kẻo bấm Tạo lần nữa là thành hai
        kho.sua("", "bo_nao", ma, xoa_luc="2000-01-01")
        (kho.goc / "bo_nao" / ma).mkdir(parents=True, exist_ok=True)  # chưa ai mở sổ của nó thì chưa có, mà bỏ hẳn là dời chỗ này đi
        bo_han()
        raise
    if viec.strip():
        from . import quy_dinh

        quy_dinh.them_dong(nha_tro_ly.nha(ma), ma, "QUY-DINH.md", "Việc của trợ lý này: " + re.sub(r"[\[\]]", "", viec)[:500])
    nhat_ky.ghi(ma, "Tạo trợ lý", ngoai)
    return {"ma": ma}


def _thu_muc_ngoai(duong: str) -> Path:
    p = Path(duong.strip().strip('"'))
    if not p.is_absolute() or not p.is_dir():
        raise Loi(f"Không thấy thư mục {duong}.", "Chọn lại, hoặc dán đủ đường dẫn như D:\\Tài liệu\\Cửa hàng.")
    p = p.resolve()
    cam = [Path(d).resolve() for k in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData") if (d := os.environ.get(k))]
    if (
        len(p.parts) == 1
        or Path.home().is_relative_to(p)
        or any(p.is_relative_to(c) for c in cam)
        or any(_long(p, z) for z in (kho.goc, *kho.viec_that()))
    ):
        raise Loi("Thư mục này của máy hoặc của chính Zero, không làm chỗ làm việc được.", "Chọn một thư mục tài liệu bên trong.")
    for b in kho.doc("", "SELECT ten, thu_muc FROM bo_nao WHERE thu_muc<>''"):
        if _long(p, Path(b["thu_muc"])):
            raise Loi(f'Trợ lý "{b["ten"]}" đang dùng thư mục này.', "Mỗi trợ lý một thư mục riêng, không lồng nhau.", 409)
    return p


def _long(a: Path, b: Path) -> bool:
    return a.is_relative_to(b) or b.is_relative_to(a)


def xep(n: dict, ds: list[str]) -> None:
    with kho.mo() as con:
        con.executemany("UPDATE vai SET thu=? WHERE nguoi=? AND bo_nao=?", [(i, n["ma"], m) for i, m in enumerate(ds)])


def _con_cho_khac(con, nguoi_: str, ma: str) -> bool:
    return bool(
        con.execute(
            "SELECT 1 FROM vai v JOIN bo_nao b ON b.ma=v.bo_nao WHERE v.nguoi=? AND v.bo_nao<>? AND b.xoa_luc='' LIMIT 1", (nguoi_, ma)
        ).fetchone()
    )


async def xoa(ma: str, boi: dict, cat: bool = False) -> None:
    """Vào thùng rác, hay cất đi khi `cat`. Mọi thứ tự chạy ngừng ngay vì nơi nào cũng chỉ đi qua trợ lý có `xoa_luc` trống."""
    with kho.mo() as con:
        con.execute("BEGIN IMMEDIATE")
        ket = [
            v["ten"]
            for v in con.execute("SELECT n.ma, n.ten FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=?", (ma,)).fetchall()
            if not _con_cho_khac(con, v["ma"], ma)
        ]
        if ket:
            raise Loi(f"{', '.join(ket)} chỉ có trợ lý này, bỏ đi thì không còn chỗ vào.", "Tạo hoặc cho vào một trợ lý khác trước.", 409)
        con.execute("UPDATE bo_nao SET xoa_luc=?, cat=? WHERE ma=?", (kho.bay_gio(), cat, ma))
    await tg_bot.tat(ma)
    await _dung_luot(ma)
    try:
        await asyncio.to_thread(nha_tro_ly.vao_rac, ma)
    except Loi:
        kho.sua("", "bo_nao", ma, xoa_luc="", cat=0)
        tg_bot.mo(ma)
        raise
    ten = lay(ma, rac=True)["ten"]
    for n in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=? AND nguoi<>?", ma, boi["ma"]):
        bao.gui(
            nguoi.bo_nao_cua(n["nguoi"])[0]["ma"],
            n["nguoi"],
            "moi",
            f"{ten} không còn dùng được",
            f"{boi['ten']} vừa {'cất' if cat else 'xoá'} trợ lý {ten}. Cần gì ở đó thì nhắn {boi['ten']} lấy lại.",
        )


async def lay_lai(ma: str, bat_lai: bool) -> None:
    """Ra khỏi thùng rác hay chỗ cất. `bat_lai`: việc đặt giờ, kênh khách, liên kết nào đang bật lúc bỏ vào thì chạy tiếp; không thì tắt hết, để người dùng tự bật từng cái."""
    if not bat_lai:
        _tat_het(ma)
    kho.sua("", "bo_nao", ma, xoa_luc="", cat=0)
    await asyncio.to_thread(nha_tro_ly.ra_rac, ma)
    tg_bot.mo(ma)


async def _dung_luot(ma: str, nguoi_: str = "") -> None:
    await asyncio.gather(*(luot.dung(l.ma) for l in list(luot.dang_chay.values()) if l.bo_nao == ma and nguoi_ in ("", l.nguoi["ma"])))


def bo_han() -> None:
    """Quá 30 ngày trong thùng rác."""
    moc = (datetime.now().astimezone() - timedelta(days=GIU_XOA)).isoformat(timespec="seconds")
    for b in kho.doc("", "SELECT ma, ten FROM bo_nao WHERE xoa_luc<>'' AND cat=0 AND xoa_luc<?", moc):
        try:
            bo_han_mot(b)
        except Loi as e:
            nhat_ky.ghi("", "Chưa xoá hẳn được trợ lý", f"{b['ten']}: {e.loi}", loi=True)


def bo_han_mot(b: dict) -> None:
    """Xoá hẳn khỏi máy. Thư mục có sẵn mà nó từng chép từ đó thì để yên."""
    nha_tro_ly.bo_han(b["ma"])
    with kho.mo() as con:
        con.execute("DELETE FROM vai WHERE bo_nao=?", (b["ma"],))
        con.execute("DELETE FROM bo_nao WHERE ma=?", (b["ma"],))
    nhat_ky.ghi("", "Bỏ hẳn trợ lý", b["ten"])


async def chay_nen() -> None:
    while True:
        try:
            await asyncio.to_thread(bo_han)
        except Exception:
            nhat_ky.log.exception("Không dọn được thùng rác trợ lý")
        await asyncio.sleep(3600)


async def dat_nguoi(ma: str, nguoi_: str, vao: bool) -> None:
    ten = (nguoi.theo_ma(nguoi_) or {}).get("ten")
    if not ten:
        raise Loi("Không có người này.", ma=404)
    with kho.mo() as con:
        con.execute("BEGIN IMMEDIATE")
        if vao:
            co_ai = con.execute("SELECT 1 FROM vai WHERE bo_nao=?", (ma,)).fetchone()
            return _cho_vao(con, ma, nguoi_, "dung" if co_ai else "quan_ly")
        if not con.execute("SELECT 1 FROM vai WHERE bo_nao=? AND nguoi<>? AND vai='quan_ly'", (ma, nguoi_)).fetchone():
            raise Loi(f"{ten} là người quản lý duy nhất ở đây.", "Không dùng nữa thì xoá trợ lý.", 409)
        if not _con_cho_khac(con, nguoi_, ma):
            raise Loi(f"{ten} chỉ có trợ lý này.", f"Cho {ten} vào một trợ lý khác trước.", 409)
        con.execute("DELETE FROM vai WHERE nguoi=? AND bo_nao=?", (nguoi_, ma))
    with kho.mo(ma) as con:  # rút ra là hết đường vào: Telegram gỡ, việc theo lịch tắt, câu đang chạy dừng
        con.execute("DELETE FROM tg_di WHERE chat IN (SELECT ma FROM tg_nguoi WHERE nguoi=?)", (nguoi_,))
        con.execute("DELETE FROM tg_nguoi WHERE nguoi=?", (nguoi_,))
        con.execute("UPDATE viec SET bat=0 WHERE nguoi=?", (nguoi_,))
        con.execute("DELETE FROM ket_noi_ai WHERE loai='nguoi' AND ma=?", (nguoi_,))  # cho vào lại thì phải chọn lại
        con.execute("DELETE FROM ud_nho WHERE nguoi=?", (nguoi_,))
    await _dung_luot(ma, nguoi_)


def cho_vao_truoc(ma: str, nguoi_: str) -> None:
    """Cho một người vào trợ lý này và xếp nó đứng đầu, nên lần đầu mở Zero là họ ở đây."""
    with kho.mo() as con:
        _cho_vao(con, ma, nguoi_, "dung")
        con.execute("UPDATE vai SET thu=(SELECT min(thu)-1 FROM vai WHERE nguoi=?) WHERE nguoi=? AND bo_nao=?", (nguoi_, nguoi_, ma))


def tai_lieu(ma: str) -> list[os.DirEntry]:
    """Tệp của người dùng, bỏ phần do bộ cài đặt vào."""
    goc = kho.thu_muc_tep(ma)
    return [t for t in kho.cac_tep(goc) if not nha_tro_ly.phan_may(Path(t.path).relative_to(goc))]


def co(b: dict) -> dict:
    """Chỗ đã chiếm trên đĩa."""
    so = sum(p.stat().st_size for p in (kho.goc / "bo_nao" / b["ma"]).glob("so.db*"))
    tep = [t.stat().st_size for t in tai_lieu(b["ma"]) if not kho.cua_nha(Path(t.path))]
    return {"so": so, "tep": sum(tep), "so_tep": len(tep)}


# ---------- đường web ----------
router = APIRouter()


@router.get("/api/tro-ly")
def _ds(n: dict = Depends(ai)):
    return danh_sach(n)


@router.post("/api/tro-ly")
def _tao(
    ten: str | None = tuy(),
    thu_muc: str | None = tuy(),
    loai: str | None = tuy(),
    hinh: str | None = tuy(),
    mau: str | None = tuy(),
    viec: str | None = tuy(),
    cac_nguoi: list[str] | None = tuy(),
    n: dict = Depends(ai),
):
    if thu_muc:
        chi_chu(n)  # đọc được cả ổ đĩa của máy
    return tao(n, ten, thu_muc, loai=loai or "nha", hinh=hinh or "", mau=mau or "", viec=viec or "", cac_nguoi=cac_nguoi or [])


@router.post("/api/tro-ly/thu-tu")
def _xep(ds: list[str] = can(), n: dict = Depends(ai)):
    xep(n, ds)
    return {}


@router.get("/api/tro-ly/{ma}")
def _mot(b: dict = Depends(trong), n: dict = Depends(ai)):
    return chi_tiet(b, n)


@router.patch("/api/tro-ly/{ma}")
def _sua(ma: str, ten: str | None = tuy(), hinh: str | None = tuy(), mau: str | None = tuy(), b: dict = Depends(quan)):
    _xet_hinh(hinh, mau)
    if moi := {c: v for c, v in (("ten", ten is not None and ten_gon(ten)), ("hinh", hinh), ("mau", mau)) if v}:
        kho.sua("", "bo_nao", ma, **moi)
        if "ten" in moi:
            kho.ghi("", "UPDATE tl_nha SET doi_ten=1 WHERE bo_nao=?", ma)
            nha_tro_ly.theo_ten(ma)
    return {}


@router.delete("/api/tro-ly/{ma}")
async def _xoa(ma: str, cat: bool = False, n: dict = Depends(ai)):
    _xoa_duoc(ma, n)
    b = lay(ma)
    await xoa(ma, n, cat)
    nhat_ky.ghi("", "Cất trợ lý" if cat else "Bỏ trợ lý vào thùng rác", b["ten"])
    return {}


@router.delete("/api/tro-ly/{ma}/han")
async def _xoa_han(ma: str, n: dict = Depends(ai)):
    _xoa_duoc(ma, n)
    await asyncio.to_thread(bo_han_mot, lay(ma, rac=True))
    return {}


@router.post("/api/tro-ly/{ma}/lay-lai")
async def _lay_lai(ma: str, bat_lai: bool | None = tuy(), n: dict = Depends(ai)):
    _xoa_duoc(ma, n)
    lay(ma, rac=True)
    await lay_lai(ma, bool(bat_lai))
    return {}


@router.post("/api/tro-ly/{ma}/nguoi")
async def _dat_nguoi(ma: str, nguoi: str = can(), vao: bool = can(), b: dict = Depends(quan_nguoi)):
    await dat_nguoi(ma, nguoi, vao)
    return {}


@router.get("/api/tro-ly/{ma}/co")
def _co(b: dict = Depends(trong)):
    return co(b)


@router.get("/api/thu-muc")
def xem_thu_muc(duong: str = "", n: dict = Depends(chi_chu)):
    """Để bấm chọn một thư mục trên máy thay vì gõ đường dẫn."""
    if not duong:
        nha = Path.home()
        ds = [nha / t for t in ("Desktop", "Documents", "Downloads")] + [
            Path(o) for o in dict.fromkeys(os.environ.get(k) for k in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")) if o
        ]
        return {
            "duong": "",
            "cha": None,
            "con": [{"ten": p.name, "duong": str(p)} for p in ds if p.is_dir()]
            + [{"ten": f"Ổ {o[:2]}", "duong": o} for o in (os.listdrives() if may.WIN else []) if os.path.isdir(o)],
        }
    p = Path(duong.strip().strip('"'))
    try:
        with os.scandir(p) as muc:
            con = sorted(
                (
                    m.name
                    for m in muc
                    if m.is_dir()
                    and not m.name.startswith((".", "$"))
                    and not getattr(m.stat(follow_symlinks=False), "st_file_attributes", 0) & 0x6
                ),
                key=kho.bo_dau,
            )
    except OSError:
        raise Loi(f"Không mở được thư mục {duong}.", "Xem lại đường dẫn.", 404) from None
    return {"duong": str(p), "cha": str(p.parent) if p.parent != p else "", "con": [{"ten": t, "duong": str(p / t)} for t in con]}
