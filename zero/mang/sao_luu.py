"""Sao lưu (câu 62): mỗi đêm chụp một bản trong máy và chép một bản mã hoá ra thư mục người chọn, mỗi tuần mở lại thử, khôi phục một trợ lý hay cả máy bằng nút. Phần chụp, giữ, khôi phục ở `zero/luu.py`."""

import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import bao, khoa, kho, luot, luu, nguoi, nhat_ky, tg_bot
from ..duong import can, chi_chu, tuy
from ..loi import Loi
from . import bang_viec, tep_chat, thu_muc

BANG_CHUNG = ["CREATE TABLE sl_dat(ten TEXT PRIMARY KEY, gia BLOB NOT NULL)"]
# sl_dat: ngoai là {thu_muc}, chia là chìa của kho mã hoá (đã mã hoá bằng khoa.bin, không giữ mật khẩu), lan là kết quả gần nhất của từng việc {trong, ngoai, thu_trong, thu_ngoai: {luc, loi, ...}}
GIO_DEM, THU_LAI = 2, timedelta(days=7)
CHO, NHIP = 60, 600
router = APIRouter(prefix="/api/sao-luu")
_dang: dict[str, str] = {}  # việc đang chạy, để trang hiện


# ---------- sổ ----------
def _dat(ten: str, mac=None):
    h = kho.mot("", "SELECT gia FROM sl_dat WHERE ten=?", ten)
    return json.loads(h["gia"]) if h else mac


def _ghi(ten: str, gia) -> None:
    kho.ghi("", "INSERT OR REPLACE INTO sl_dat(ten, gia) VALUES(?,?)", ten, json.dumps(gia, ensure_ascii=False))


def _ghi_lan(viec: str, **kq) -> None:
    _ghi("lan", {**_dat("lan", {}), viec: {"luc": kho.bay_gio(), "loi": "", **kq}})


def ngoai() -> luu.KhoLuu | None:
    d, chia = _dat("ngoai"), kho.mot("", "SELECT gia FROM sl_dat WHERE ten='chia'")
    return luu.KhoLuu(Path(d["thu_muc"]), bytes.fromhex(khoa.giai(chia["gia"])["chia"])) if d and chia else None


# ---------- việc ----------
def _lam(viec: str, ten: str, ham) -> bool:
    """Chạy một việc, ghi kết quả vào sổ, hỏng thì báo Chủ mỗi ngày một lần."""
    _dang[viec] = ten
    try:
        _ghi_lan(viec, **(ham() or {}))
        return True
    except Exception as e:
        loi = f"{e.loi} {e.cach_sua or ''}".strip() if isinstance(e, Loi) else f"{type(e).__name__}: {e}"
        nhat_ky.log.exception("%s hỏng", ten)
        _ghi_lan(viec, loi=loi)
        chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
        if chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
            bao.gui(nao[0]["ma"], chu_["ma"], "hong", f"{ten} chưa được", loi, viec="sao-luu/", ma=f"sl-{viec}-{datetime.now():%Y%m%d}")
        return False
    finally:
        _dang.pop(viec, None)


def sao_luu(vi: str = "dem") -> None:
    """Chụp trong máy, dọn bản cũ, rồi chép ra ngoài nếu có đặt."""
    ten = ""

    def trong() -> dict:
        nonlocal ten
        b = luu.chup(vi)
        ten = b["ten"]
        luu.don(luu.trong_may())
        return {"ban": ten, "bo_lai": b["bo_lai"], "moi": b["moi"]}

    if _lam("trong", "Sao lưu trong máy", trong) and (n := ngoai()):

        def ra_ngoai() -> dict:
            if not n.goc.is_dir():
                raise Loi(f"Không thấy thư mục {n.goc}.", "Mở Google Drive trên máy, hoặc chọn lại thư mục ở trang Sao lưu.")
            so = luu.chep_ra(ten, n)
            luu.don(n)
            return {"ban": ten, "khoi": so}

        _lam("ngoai", "Sao lưu ra ngoài", ra_ngoai)


def thu_mo() -> None:
    for viec, ten, k in (("thu_trong", "Mở thử bản trong máy", luu.trong_may()), ("thu_ngoai", "Mở thử bản ở ngoài", ngoai())):
        if k and (ds := [b for b in k.cac_ban() if not b["chi_so"]] if k.goc.is_dir() else []):
            _lam(viec, ten, lambda k=k, b=ds[0]: {"ban": b["ten"], **luu.thu_mo(k, b["ten"])})


def toi_han(nay: datetime) -> bool:
    """Từ hai giờ sáng trở đi mà hôm nay chưa có bản đầy đủ. Máy tắt ban đêm thì lúc mở là làm."""
    dem = (nay - timedelta(hours=GIO_DEM)).date()
    return not any(
        not b["chi_so"] and (datetime.fromisoformat(b["luc"]) - timedelta(hours=GIO_DEM)).date() == dem for b in luu.trong_may().cac_ban()
    )


def _nhip() -> None:
    luu.nhan_ban_cu()
    if nguoi.chua_co_ai() or not toi_han(datetime.now().astimezone()):
        return
    sao_luu()
    truoc = (_dat("lan", {}).get("thu_trong") or {}).get("luc")
    if not truoc or datetime.now().astimezone() - datetime.fromisoformat(truoc) > THU_LAI:
        thu_mo()


async def chay_nen() -> None:
    await asyncio.sleep(CHO)  # nhường lúc vừa mở máy
    while True:
        try:
            await asyncio.to_thread(_nhip)
        except Exception:
            nhat_ky.log.exception("Nhịp sao lưu hỏng")
        await asyncio.sleep(NHIP)


def _canh_lai(bo_nao: str) -> None:
    """Bản sao lưu có khi từ máy khác hay từ bản Zero cũ: lớp canh trong đó phải trỏ về đúng chỗ ở máy này."""
    try:
        if thu_muc.cua_bo_nao(bo_nao):
            thu_muc.dung(bo_nao)
            thu_muc.kiem_canh(bo_nao)
    except Loi:
        nhat_ky.log.exception("Chưa kiểm được lớp canh sau khi khôi phục")


# ---------- đường web ----------
def _nguon(thu_muc: str | None, mat_khau: str | None) -> luu.KhoLuu:
    """Trống là kho trong máy, "ngoai" là kho mã hoá đang đặt, còn lại là một thư mục khác kèm mật khẩu (máy mới)."""
    if not thu_muc:
        return luu.trong_may()
    if thu_muc == "ngoai":
        if not (n := ngoai()):
            raise Loi("Chưa đặt sao lưu ra ngoài.", ma=409)
        return n
    p = _trong(Path(thu_muc.strip().strip('"')))
    return luu.KhoLuu(p, luu.khoa_tu_mat_khau(p, mat_khau or ""))


def _trong(p: Path) -> Path:
    """Người chọn thư mục Drive hay chọn thẳng thư mục con của Zero trong đó đều được."""
    return p if (p / "muoi.bin").is_file() else p / "Zero sao luu"


@router.get("")
def xem(n: dict = Depends(chi_chu)):
    d, ra = _dat("ngoai"), ngoai()
    return {
        "dang": list(_dang.values()),
        "lan": _dat("lan", {}),
        "ngoai": {**d, "co": ra.goc.is_dir()} if ra else None,
        "ban": luu.trong_may().cac_ban(),
    }


@router.post("")
async def chup_ngay(n: dict = Depends(chi_chu)):
    await asyncio.to_thread(sao_luu, "tay")
    return _dat("lan", {})


@router.post("/thu")
async def thu_ngay(n: dict = Depends(chi_chu)):
    await asyncio.to_thread(thu_mo)
    return _dat("lan", {})


@router.put("/ngoai")
def dat_ngoai(thu_muc: str = can(), mat_khau: str = can(), n: dict = Depends(chi_chu)):
    p = Path(thu_muc.strip().strip('"'))
    if not p.is_absolute() or not p.is_dir():
        raise Loi(f"Không thấy thư mục {thu_muc}.", "Chọn lại thư mục.", 404)
    if kho.cua_zero(kho.that(p)):
        raise Loi("Thư mục này nằm trong dữ liệu của Zero, máy hỏng thì mất cả hai.", "Chọn thư mục Google Drive hoặc ổ đĩa khác.")
    if len(mat_khau) < 8:
        raise Loi("Mật khẩu cần ít nhất 8 ký tự.")
    p = _trong(p)
    chia = luu.khoa_tu_mat_khau(p, mat_khau, tao=True)
    _ghi("ngoai", {"thu_muc": str(p)})
    kho.ghi("", "INSERT OR REPLACE INTO sl_dat(ten, gia) VALUES('chia', ?)", khoa.ma_hoa({"chia": chia.hex()}))
    return {"thu_muc": str(p)}


@router.delete("/ngoai")
def bo_ngoai(n: dict = Depends(chi_chu)):
    """Thôi chép ra ngoài. Các bản đã chép vẫn nằm đó."""
    kho.ghi("", "DELETE FROM sl_dat WHERE ten IN ('ngoai', 'chia')")
    return {}


@router.post("/xem")
def xem_kho(thu_muc: str = can(), mat_khau: str | None = tuy(), n: dict = Depends(chi_chu)):
    return _nguon(thu_muc, mat_khau).cac_ban()


@router.post("/khoi-phuc")
async def khoi_phuc(
    ban: str = can(), bo_nao: str | None = tuy(), thu_muc: str | None = tuy(), mat_khau: str | None = tuy(), n: dict = Depends(chi_chu)
):
    k = await asyncio.to_thread(_nguon, thu_muc, mat_khau)
    if luot.dang_chay:
        raise Loi("Đang có câu trả lời chạy dở.", "Đợi xong hoặc bấm Dừng rồi khôi phục.", 409)
    _dang["khoi_phuc"] = "Khôi phục"
    await tg_bot.tat_het()
    try:
        kq = await asyncio.to_thread(luu.khoi_phuc, k, ban, bo_nao or "")
        await asyncio.to_thread(luot.don_sau_khi_tat)
        for b in kho.moi_bo_nao():  # bản chụp cũ còn `gui-len`
            await asyncio.to_thread(tep_chat.gop, b)
        for b in [bo_nao] if bo_nao else kho.moi_bo_nao():
            await asyncio.to_thread(_canh_lai, b)
    finally:
        _dang.pop("khoi_phuc", None)
        await tg_bot.mo_het()
    nhat_ky.ghi("", "Khôi phục", f"{ban} {bo_nao or 'cả máy'}: {kq}")
    return {**kq, "tat": [t for b in ([bo_nao] if bo_nao else kho.moi_bo_nao()) if (t := bang_viec.tat_vi_khoi_phuc(b))]}


@router.post("/bat-lai")
def bat_lai(bo_nao: list[str] = can(), n: dict = Depends(chi_chu)):
    """Bật lại việc nền mà lần khôi phục vừa tắt."""
    for b in set(bo_nao) & set(kho.moi_bo_nao()):
        bang_viec.bat_lai(b)
    return {}
