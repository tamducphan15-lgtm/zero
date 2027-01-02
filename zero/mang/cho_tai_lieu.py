"""Cài đặt, mục Tài liệu của Zero: tài liệu của các trợ lý nằm ở đâu, mở, dời cả bộ sang chỗ khác, chỉ lại thư mục Zero không tìm ra. Việc với từng thư mục ở `cho_de`. Tờ DOC-TRUOC.txt trong thư mục dữ liệu cũng viết ở đây."""

import asyncio
import os
import threading
import time
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import chu_nha, cho_de, giu_nha, kho, luot, may, nhat_ky
from ..duong import ai, bo, can, chi_chu, tuy
from ..loi import Loi
from . import thu_muc

router = APIRouter(prefix="/api/cho-tai-lieu")
_viec: dict = {"dang": False, "ten": "", "xong": 0, "tong": 0, "loi": "", "cach_sua": "", "da": 0, "bat_dau": 0.0}
_khoa = threading.Lock()
DOC_TRUOC = "DOC-TRUOC.txt"
NHIP = 30  # giây giữa hai lần xem tờ đó còn đúng không
LOI_DOC = """Đây là chỗ Zero cất dữ liệu trên máy này. Đừng sửa, đổi tên hay xoá gì ở đây.

TÀI LIỆU CỦA BẠN nằm ở:
{tai_lieu}
Muốn thêm, sửa, xoá tài liệu thì làm ở đó.

CỦA MÁY, nằm trong thư mục này:
  he_thong.db   tài khoản và cài đặt
  khoa.bin      chìa mở các ứng dụng đã nối. Mất là phải nối lại hết
  bo_nao        các cuộc trò chuyện
  tro-ly        sổ những gì đã gửi đi và bản cũ của tài liệu
  du-phong      bản thứ hai của tro-ly
  sao_luu       các bản sao lưu
Những thứ còn lại là đồ Zero cần để chạy.

PHẦN MỀM ZERO nằm ở {ma}. Trong đó không có tài liệu của bạn.

Muốn sao lưu hay lấy lại bản cũ: mở Zero, vào trang Sao lưu.
Ổ đĩa sắp đầy: mở Zero, vào trang Máy này để dọn. Đừng xoá tay ở đây.

Tờ này Zero tự viết lại khi chỗ để tài liệu đổi.
"""


def _dang_dung() -> list[dict]:
    return kho.doc(
        "", "SELECT b.ma, b.ten, n.cho FROM bo_nao b JOIN tl_nha n ON n.bo_nao=b.ma WHERE b.xoa_luc='' AND n.bat>0 ORDER BY b.luc, b.rowid"
    )


def ghi_doc_truoc() -> None:
    if may.goc_zero():  # đã gom vào một thư mục thì tờ ở ngoài cùng (`goc_zero.giu_gon`) nói đủ rồi
        (kho.goc / DOC_TRUOC).unlink(missing_ok=True)
        return
    dong = []
    for b in _dang_dung():
        nha = kho.goc / "tro-ly" / b["cho"]
        that = cho_de.thu_muc_that(nha)
        dong.append(
            f"  {b['ten']}: {that}"
            if that
            else f"  {b['ten']}: {nha / 'cong-viec'}, còn nằm trong thư mục này. Muốn đưa ra chỗ dễ thấy thì mở Zero, vào Cài đặt, mục Tài liệu của Zero."
        )
    chu, p = LOI_DOC.format(tai_lieu="\n".join(dong) or "  chưa có trợ lý nào.", ma=may.MA), kho.goc / DOC_TRUOC
    if not p.is_file() or p.read_text("utf-8-sig", errors="replace") != chu:
        p.write_text(chu, "utf-8-sig", newline="\r\n")


async def chay_nen() -> None:
    """Chỗ để tài liệu đổi từ nhiều đường: dời, đổi tên, thêm bớt trợ lý, hay người dùng kéo bằng Explorer. Soát lại đều đều thì không sót đường nào."""
    while True:
        try:
            await asyncio.to_thread(ghi_doc_truoc)
        except OSError as e:
            nhat_ky.log.warning("Chưa viết được %s: %s", DOC_TRUOC, e)
        await asyncio.sleep(NHIP)


def _cac() -> list[dict]:
    """Mọi trợ lý đang dùng: {ma, ten, nha, duong, o}. `o`: tot | cu (còn nằm trong thư mục dữ liệu, chưa ai bấm dời) | mat."""
    ra = []
    for b in _dang_dung():
        nha = kho.goc / "tro-ly" / b["cho"]
        that = cho_de.thu_muc_that(nha)
        ra.append(
            {
                "ma": b["ma"],
                "ten": b["ten"],
                "nha": nha,
                "duong": that,
                "o": "cu" if not that else "tot" if cho_de.con_do(nha) or _viec["dang"] else "mat",
            }
        )
    return ra


def _cho_moi(chu: str) -> Path:
    """Thư mục người dùng chọn thành chỗ chứa các trợ lý: luôn là một thư mục Zero riêng, không rải thẳng vào giữa đồ của họ."""
    p = Path(chu.strip().strip('"'))
    if not p.is_absolute() or not p.is_dir():
        raise Loi(f"Không thấy thư mục {chu}.", "Chọn lại, hoặc dán đủ đường dẫn như D:\\Tài liệu.", 404)
    if may.o_mang(p):
        raise Loi("Đây là ổ của một máy khác trong mạng, Zero chưa để tài liệu ở đó được.", "Chọn một ổ trong máy hay ổ cắm ngoài.")
    p = kho.that(p)
    he_may = [Path(d).resolve() for k in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData") if (d := os.environ.get(k))]
    if kho.cua_zero(p) or any(p.is_relative_to(x) for x in (*he_may, may.MA)):
        raise Loi("Thư mục này của máy hoặc của chính Zero.", "Chọn một thư mục khác, như Documents hay ổ D.")
    p = p if p.name.lower() == "zero" or p == may.goc_zero() else p / "Zero"
    try:
        p.mkdir(exist_ok=True)
        (thu := p / f".thu-{kho.ma_moi()}").write_text("")
        thu.unlink()
    except OSError:
        raise Loi(
            f"Windows không cho Zero ghi vào {p}.", "Chọn chỗ khác. Hay gặp khi Windows đang bật chặn chương trình lạ sửa Documents.", 409
        ) from None
    return p


def _bat_dau(cac: list[dict], goc: Path) -> None:
    """Dời lần lượt ở luồng riêng. Mỗi trợ lý xong là xong hẳn, hỏng ở trợ lý nào thì dừng ở đó và trợ lý đó còn nguyên chỗ cũ."""
    with _khoa:
        if _viec["dang"]:
            raise Loi("Zero đang dời tài liệu rồi.", ma=409)
        if any(l.bo_nao in {b["ma"] for b in cac} for l in list(luot.dang_chay.values())):
            raise Loi("Đang có câu trả lời chạy dở.", "Đợi xong hoặc bấm Dừng rồi dời.", 409)
        tong = sum(cho_de.co(b["duong"] or b["nha"] / "cong-viec")[1] for b in cac)
        if (con := cho_de.cho_trong(goc)) < tong + cho_de.CHUA_LAI:
            raise Loi(
                f"Ổ {goc.drive or goc} không đủ chỗ: cần {cho_de.gb(tong + cho_de.CHUA_LAI)}, còn {cho_de.gb(con)}.",
                "Dọn bớt ổ đó hoặc chọn ổ khác.",
                507,
            )
        _viec.update(dang=True, ten="", xong=0, tong=tong * 2, loi="", cach_sua="", da=0, bat_dau=time.monotonic())
    threading.Thread(target=_doi_het, args=(cac, goc), daemon=True).start()


def _doi_het(cac: list[dict], goc: Path) -> None:
    truoc = 0
    try:
        for b in cac:
            _viec["ten"] = b["ten"]
            chu_nha.cua(b["nha"]).chup("trước khi dời thư mục tài liệu")
            giu_nha.chep(b["nha"])

            def tien(xong: int, tong: int, truoc: int = truoc) -> None:
                _viec["xong"] = truoc + xong

            kq = cho_de.doi(b["nha"], goc, b["ten"], thu_muc.ten_nguoi(b["ma"]), tien)
            truoc, _viec["da"] = _viec["xong"], _viec["da"] + 1
            nhat_ky.ghi(
                b["ma"],
                "Dời thư mục tài liệu",
                f"sang {kq['cho']}, {kq['so_tep']} tệp" + (f", {kq['noi']} lối tắt không mang theo" if kq["noi"] else ""),
            )
    except Loi as e:
        _viec.update(loi=f"{_viec['ten']}: {e.loi}", cach_sua=e.cach_sua or "")
        nhat_ky.ghi("", "Chưa dời được thư mục tài liệu", f"{_viec['ten']}: {e.loi}", loi=True)
    except Exception as e:
        nhat_ky.log.exception("Chưa dời được thư mục tài liệu")
        _viec.update(loi=f"{_viec['ten']}: {type(e).__name__}: {e}", cach_sua="Tài liệu vẫn ở nguyên chỗ cũ.")
    _viec.update(dang=False)


# ---------- đường web ----------
@router.get("")
def xem(n: dict = Depends(chi_chu)):
    goc, cac = thu_muc.goc_tai_lieu(), _cac()
    return {
        "cho": str(goc),
        "dam_may": may.dam_may(goc),
        "tai_cho": not n["tu_xa"],
        "viec": {k: v for k, v in _viec.items() if k != "bat_dau"}
        | {"giay": round(time.monotonic() - _viec["bat_dau"]) if _viec["dang"] else 0},
        "tro_ly": [
            {
                "ma": b["ma"],
                "ten": b["ten"],
                "duong": str(b["duong"] or ""),
                "o": b["o"],
                "khac_cho": bool(b["duong"]) and b["duong"].parent != goc,
            }
            for b in cac
        ],
    }


@router.get("/moi")
def moi(n: dict = Depends(chi_chu)):
    """Lời mời ở trang chủ: {cu: số trợ lý còn nằm trong thư mục dữ liệu}."""
    return {"cu": 0 if _viec["dang"] else sum(b["o"] == "cu" for b in _cac())}


@router.post("/mo")
def mo(n: dict = Depends(ai), b: str = Depends(bo)):
    """Mở thư mục của trợ lý này bằng Explorer trên máy chạy Zero. `mo` sai là người bấm đang ở máy khác."""
    p = kho.thu_muc_tep(b)
    if not n["tu_xa"]:
        may.mo_tep(p)
    return {"mo": not n["tu_xa"], "duong": str(p)}


@router.post("/mo-goc")
def mo_goc(n: dict = Depends(chi_chu)):
    goc = thu_muc.goc_tai_lieu()
    if not goc.is_dir():
        raise Loi(f"Chưa có thư mục {goc}.", "Bấm Dời ra đây để Zero tạo và đưa tài liệu sang.", 404)
    if not n["tu_xa"]:
        may.mo_tep(goc)
    return {"mo": not n["tu_xa"], "duong": str(goc)}


@router.post("/xem-cho")
def xem_cho(cho: str = can(), n: dict = Depends(chi_chu)):
    """Chỗ vừa chọn có dùng được không, có đang tự tải lên mạng không. Chưa dời gì."""
    p = _cho_moi(cho)
    return {"cho": str(p), "dam_may": may.dam_may(p)}


@router.post("/doi")
def doi(cho: str | None = tuy(), dong_y_len_mang: bool | None = tuy(), n: dict = Depends(chi_chu)):
    """Dời mọi trợ lý sang `cho`, trống là chỗ đang đặt. Chỗ đó tự tải lên mạng thì phải có `dong_y_len_mang`."""
    goc = _cho_moi(cho) if cho else thu_muc.goc_tai_lieu()
    if (dv := may.dam_may(goc)) and not dong_y_len_mang:
        raise Loi(f"Tài liệu để ở {goc} sẽ tự tải lên {dv}.", "Đồng ý thì xác nhận rồi bấm lại, không thì chọn chỗ khác.", 409)
    cac = _cac()
    if mat := [b for b in cac if b["o"] == "mat"]:
        raise Loi(f"Chưa thấy thư mục của {mat[0]['ten']}.", "Chỉ lại thư mục đó hoặc lấy lại tài liệu trước, rồi dời.", 409)
    if can_doi := [b for b in cac if not b["duong"] or b["duong"].parent != goc]:
        _bat_dau(can_doi, goc)
    thu_muc.dat_goc_tai_lieu(goc)
    return {"so": len(can_doi)}


def _mot(ma: str) -> dict:
    if not (b := next((b for b in _cac() if b["ma"] == ma), None)):
        raise Loi("Không có trợ lý này.", ma=404)
    return b


@router.post("/chi-lai")
def chi_lai(tro_ly: str = can(), cho: str = can(), n: dict = Depends(chi_chu)):
    p = Path(cho.strip().strip('"'))
    if not p.is_absolute() or not p.is_dir():
        raise Loi(f"Không thấy thư mục {cho}.", "Chọn lại thư mục.", 404)
    cho_de.chi_lai(_mot(tro_ly)["nha"], p)
    thu_muc.giu(tro_ly)
    nhat_ky.ghi(tro_ly, "Chỉ lại thư mục tài liệu", str(p))
    return {}


@router.post("/lay-lai")
def lay_lai(tro_ly: str = can(), n: dict = Depends(chi_chu)):
    """Thư mục đã bị xoá thật: dựng lại, tài liệu về theo lần chụp cuối."""
    b = _mot(tro_ly)
    if b["o"] != "mat":
        raise Loi("Thư mục này đang có đủ.", "Tải lại trang.", 409)
    cho_de.dung_lai(b["nha"], thu_muc.goc_tai_lieu(), b["ten"], thu_muc.ten_nguoi(tro_ly))
    so = giu_nha.tra_tai_lieu(b["nha"])
    thu_muc.giu(tro_ly)
    nhat_ky.ghi(tro_ly, "Lấy lại tài liệu đã xoá", f"{so} tệp")
    return {"so": so}
