"""Liên kết chia sẻ: đưa một tệp hay một cuộc chat cho người không có tài khoản xem, qua `/s/<địa chỉ>`.
Người xem chỉ mở được đúng những tệp trong `_cac_tep` của liên kết đó: tệp được chia sẻ và thứ đi cùng nó. Bản chụp nằm ở `chia_se/<mã>` của trợ lý, ngoài thư mục làm việc của model."""

import asyncio
import hashlib
import html
import json
import mimetypes
import re
import secrets
import shutil
import sqlite3
import time
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import unquote

import mcp.types as mt
from fastapi import APIRouter, Body, Depends, Request, Response
from fastapi.responses import FileResponse, HTMLResponse

from .. import ghi_chu, hoi_thoai, kho, luot, mcp_zero, nguoi, nhat_ky, xem_vp
from ..duong import BANH, ai, bo, can, dia_chi_gui, tuy
from ..loi import Loi
from . import cong_cu, tep

router = APIRouter()
BANG_CHUNG = [
    """
    CREATE TABLE chia_se(ma TEXT PRIMARY KEY, dia_chi TEXT NOT NULL UNIQUE, bo_nao TEXT NOT NULL, nguoi TEXT NOT NULL, loai TEXT NOT NULL, goc TEXT NOT NULL, ten TEXT NOT NULL,
        song INTEGER NOT NULL, kem TEXT NOT NULL DEFAULT '[]', mat_khau TEXT NOT NULL DEFAULT '', het_han REAL NOT NULL, thu_hoi REAL NOT NULL DEFAULT 0,
        luot_xem INTEGER NOT NULL DEFAULT 0, xem_cuoi TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
"""
]
HAN, GIU, TRAN_CHUP = (
    30,
    30 * 86400,
    300 * 1024 * 1024,
)  # hạn sẵn (ngày); liên kết đã tắt còn mở lại được chừng này giây; cỡ lớn nhất của một bản chụp
WEB = Path(__file__).resolve().parents[2] / "web"
_DAU = {
    "Cache-Control": "no-store",
    "X-Robots-Tag": "noindex",
    "Referrer-Policy": "no-referrer",
    "Access-Control-Allow-Origin": "*",
}  # trang HTML chạy trong hộp riêng nên đọc tệp cạnh nó như đọc từ trang khác
_NOI = re.compile(
    r'(!?)\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(?:<([^<>\n]+)>|((?:[^()\n]|\([^()\n]*\))+?))(?:\s+"[^"\n]*")?\s*\)'
)  # liên kết và ảnh, đọc như web/js/markdown.js
_TRONG_TRANG = re.compile(r"""["'`]([^"'`\n<>]{1,200}\.\w{1,8})(?:[?#][^"'`\n<>]*)?["'`]|url\(\s*([^"')\s]+)\s*\)""")
_DUONG_MAY = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/](?!/)(?:[^\\/\n\"'<>|`*?:()\[\]]+[\\/])*")


# ---------- tệp nào được đi cùng ----------
def _la_tep(goc: Path, duong: str) -> str:
    """Đường dẫn chuẩn của một tệp có thật nằm trong `goc`, trống khi không phải."""
    try:
        p = kho.that(goc / duong)
        return p.relative_to(goc).as_posix() if p.is_file() and p.is_relative_to(goc) else ""
    except (OSError, ValueError):
        return ""


def _noi_toi(goc: Path, bo_nao: str, chu: str, nen: str = "", chi_anh: bool = False) -> list[str]:
    """Tệp mà một đoạn markdown trỏ tới. Đường dẫn tính từ thư mục `nen`, không có thì từ gốc trợ lý, y như trang vẽ."""
    ra = []
    for anh, a, b in _NOI.findall(chu):
        d = unquote((a or b).strip())
        if (
            (anh or not chi_anh)
            and not re.match(r"#|[a-z][a-z0-9+.-]+:", d, re.I)
            and (t := nen and _la_tep(goc, f"{nen}/{d}") or _la_tep(goc, d))
        ):
            ra.append(t)
    ten = [t.strip() for anh, t, _ in ghi_chu.NOI.findall(chu) if anh or not chi_anh]
    if ten:
        ghi_chu.dong_bo(bo_nao)
        ra += [_la_tep(goc, d) for t in ten if (d := ghi_chu.tep_nhung(bo_nao, t))]
    return [t for t in ra if t and (not chi_anh or tep.KIEU.get(Path(t).suffix.lower()) == "anh")]


def _di_kem(goc: Path, bo_nao: str, duong: str) -> list[str]:
    """Thứ phải đi cùng một tệp thì người xem mới thấy đủ: ảnh trong ghi chú, tệp nằm cùng thư mục của trang HTML."""
    kieu, cha = tep.KIEU.get(Path(duong).suffix.lower()), duong.rpartition("/")[0]
    if kieu == "md":
        return _noi_toi(goc, bo_nao, tep.mo_tep(goc / duong, duong).get("chu", ""), cha, chi_anh=True)
    if kieu != "html":
        return []
    if cha and not kho.trong_chat(duong) and cha.rpartition("/")[2][0] != "_":
        return [f"{cha}/{t}" for t, _ in tep._moi_tep(goc / cha) if not re.search(r"(?:^|/)\.", t)]
    ra = [
        duong
    ]  # thư mục gốc, chỗ tệp trong chat, và các chỗ chứa chung như `_du-lieu`, `_tha-vao-day` có đủ thứ không liên quan: chỉ lấy tệp mà trang gọi tên
    for d in ra:
        if d.lower().endswith((".html", ".htm", ".js", ".mjs", ".css")) and len(ra) < 500:
            chu, nen = tep.mo_tep(goc / d, d).get("chu", ""), d.rpartition("/")[0]
            for a, b in _TRONG_TRANG.findall(chu):
                if (t := _la_tep(goc, f"{nen}/{unquote(a or b)}".lstrip("/"))) and t not in ra and t.startswith(cha):
                    ra.append(t)
    return ra


def _gom(goc: Path, bo_nao: str, ds: Iterable[str]) -> list[str]:
    ds = list(dict.fromkeys(ds))
    return list(dict.fromkeys([*ds, *(k for d in ds for k in _di_kem(goc, bo_nao, d))]))


# ---------- cuộc chat ----------
def _tep_nay(goc: Path, bo_nao: str, duong: str) -> str:
    """Như `_la_tep`, nhưng tệp đã dời đi từ lúc nói câu đó thì theo tới chỗ mới."""
    if t := _la_tep(goc, duong):
        return t
    try:
        return _la_tep(goc, luot.ten_nay(bo_nao, duong))
    except (OSError, ValueError):  # không phải đường dẫn
        return ""


def _noi_nay(goc: Path, bo_nao: str, chu: str) -> str:
    """Liên kết trong lời cũ trỏ tới tệp đã dời thì viết lại theo chỗ mới."""
    for _, a, b in _NOI.findall(chu):
        d = (a or b).strip()
        if not re.match(r"#|[a-z][a-z0-9+.-]+:", d, re.I) and not _la_tep(goc, unquote(d)) and (t := _tep_nay(goc, bo_nao, unquote(d))):
            chu = chu.replace(f"({b})" if b else f"<{a}>", f"(<{t}>)" if b else f"<{t}>")
    return chu


def _cat_chat(bo_nao: str, nguoi_: str, ma: str, toi: str) -> tuple[list[dict], list[str]]:
    """Câu hỏi, câu trả lời và các tệp được nhắc tới. Bước làm, đường dẫn máy, tên công cụ không đi theo."""
    hoi_thoai.lay(bo_nao, nguoi_, ma)
    goc, tin, het = kho.thu_muc_tep(bo_nao).resolve(), [], []
    ten_cc = re.compile(
        r"\bmcp__\w+|\b(?:" + "|".join(sorted(t for t in [c.name for c in mcp_zero.CONG_CU] + [*cong_cu()] if "_" in t)) + r")\b"
    )
    for t in kho.doc(
        bo_nao,
        "SELECT ma, vai, chu, tep, vet, luc FROM tin WHERE hoi_thoai=? AND trang_thai<>'dang' AND so<=ifnull((SELECT so FROM tin WHERE ma=?), 1e18) ORDER BY so",
        ma,
        toi,
    ):
        chu = hoi_thoai._THAY.sub("", t["chu"])
        for dang in {str(goc), str(goc).replace("\\", "/")}:
            chu = re.sub(re.escape(dang) + r"[\\/]?", "", chu, flags=re.I)
        chu = _noi_nay(goc, bo_nao, ten_cc.sub("công cụ của Zero", _DUONG_MAY.sub("", chu)))
        kem = [x for d in json.loads(t["tep"]) if (x := _tep_nay(goc, bo_nao, d))]
        lam = [
            d
            for x in json.loads(t["vet"]).get("mang", {}).get("tep", [])
            if Path(x["duong"]).name in chu and (d := _tep_nay(goc, bo_nao, x["duong"]))
        ]
        het += [*kem, *lam, *_noi_toi(goc, bo_nao, chu)]
        if chu.strip() or kem:
            tin.append({"vai": t["vai"], "chu": chu, "tep": kem, "luc": t["luc"]})
    while tin and tin[-1]["vai"] == "nguoi":  # câu hỏi chưa có trả lời, như chính câu nhờ chia sẻ
        tin.pop()
    if not tin:
        raise Loi("Cuộc này chưa có câu nào để chia sẻ.")
    return tin, het


# ---------- tạo, sửa, thu hồi ----------
def _cho(c: dict) -> Path:
    return kho.goc / "bo_nao" / c["bo_nao"] / "chia_se" / c["ma"]


def _han(so_ngay) -> float:
    if not 1 <= (so := int(so_ngay)) <= 3650:
        raise Loi("Hạn là số ngày, từ 1 tới 3650.")
    return time.time() + so * 86400


def _bo_han(ds: list[dict]) -> None:
    for c in ds:
        shutil.rmtree(_cho(c), ignore_errors=True)
        kho.ghi("", "DELETE FROM chia_se WHERE ma=?", c["ma"])


def _dia_chi(bo_nao: str, chu: str) -> str:
    if not chu.strip():
        return "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(10))
    d = re.sub(r"[^a-z0-9]+", "-", kho.bo_dau(chu)).strip("-")
    if not 3 <= len(d) <= 60:
        raise Loi("Địa chỉ cần từ 3 tới 60 chữ hoặc số.")
    _bo_han(
        kho.doc("", "SELECT * FROM chia_se WHERE dia_chi=? AND bo_nao=? AND (thu_hoi>0 OR het_han<?)", d, bo_nao, time.time())
    )  # địa chỉ của liên kết đã tắt thì dùng lại được
    return d


def _xem_truoc(bo_nao: str, nguoi_: str, duong: str = "", tin: str = "", cuoc: str = "", het_cuoc: bool = True) -> dict:
    """Sắp chia sẻ cái gì, kèm những tệp nào. Trang tạo và thẻ bấm hiện đúng thứ này."""
    if duong:
        goc = kho.thu_muc_tep(bo_nao).resolve()
        p = tep._co(bo_nao, duong)
        if not p.is_file():
            raise Loi("Chỉ chia sẻ được từng tệp, chưa chia sẻ được cả thư mục.")
        d = p.relative_to(goc).as_posix()
        return {"loai": "tep", "goc": d, "ten": p.name, "kem": _gom(goc, bo_nao, [d])[1:], "tin": []}
    cuoc = cuoc or hoi_thoai.lay_tin(bo_nao, nguoi_, tin)["hoi_thoai"]
    ds, het = _cat_chat(bo_nao, nguoi_, cuoc, "" if het_cuoc else tin)
    return {
        "loai": "chat",
        "goc": cuoc,
        "ten": hoi_thoai.lay(bo_nao, nguoi_, cuoc)["ten"] or hoi_thoai.TEN_TRONG,
        "kem": _gom(kho.thu_muc_tep(bo_nao).resolve(), bo_nao, het),
        "tin": ds,
    }


def tao(
    bo_nao: str,
    nguoi_: str,
    *,
    ten: str = "",
    so_ngay: int = HAN,
    mat_khau: str = "",
    dia_chi: str = "",
    song: bool = True,
    kem_tep: bool = True,
    **cai_gi,
) -> dict:
    x = _xem_truoc(bo_nao, nguoi_, **cai_gi)
    song = song and x["loai"] == "tep"  # chat luôn là bản chụp
    if x["loai"] == "chat" and not kem_tep:
        x["kem"] = []
    c = {
        "ma": kho.ma_moi(),
        "dia_chi": _dia_chi(bo_nao, dia_chi),
        "bo_nao": bo_nao,
        "nguoi": nguoi_,
        "loai": x["loai"],
        "goc": x["goc"],
        "ten": " ".join(ten.split())[:120] or x["ten"],
        "song": int(song),
        "kem": json.dumps(x["kem"], ensure_ascii=False),
        "mat_khau": nguoi.bam_mat_khau(mat_khau) if mat_khau else "",
        "het_han": _han(so_ngay),
        "luc": kho.bay_gio(),
    }
    try:
        if not song:
            _chup(c, x)
        kho.them("", "chia_se", **c)
    except BaseException as e:
        shutil.rmtree(_cho(c), ignore_errors=True)
        if isinstance(e, sqlite3.IntegrityError):
            raise Loi(
                f"Địa chỉ {c['dia_chi']} đang dùng cho một liên kết khác.", "Đặt địa chỉ khác, hoặc bỏ trống để Zero tự đặt.", 409
            ) from None
        raise
    nhat_ky.ghi(bo_nao, "Tạo liên kết chia sẻ", f"{c['ten']} · {c['dia_chi']}")
    return _ra(_cua(bo_nao, nguoi_, c["ma"]))


def _chup(c: dict, x: dict) -> None:
    goc, cho = kho.thu_muc_tep(c["bo_nao"]).resolve(), _cho(c)
    ds = [*([x["goc"]] if x["loai"] == "tep" else []), *x["kem"]]
    if sum((goc / d).stat().st_size for d in ds) > TRAN_CHUP:
        raise Loi("Các tệp đi cùng cộng lại quá 300 MB nên không chụp lại được.", "Bỏ phần kèm tệp, hoặc chọn bản đang sống.")
    for d in ds:
        (cho / "tep" / d).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(goc / d, cho / "tep" / d)
    if x["loai"] == "chat":
        cho.mkdir(parents=True, exist_ok=True)
        (cho / "chat.json").write_text(json.dumps(x["tin"], ensure_ascii=False), "utf-8")


_CUA = "bo_nao=? AND (loai='tep' OR nguoi=?)"  # tệp là của chung trợ lý, chat là của riêng từng người


def _cua(bo_nao: str, nguoi_: str, ma: str) -> dict:
    c = kho.mot("", f"SELECT * FROM chia_se WHERE {_CUA} AND (ma=? OR dia_chi=?)", bo_nao, nguoi_, ma, ma)
    if not c:
        raise Loi("Không có liên kết này.", ma=404)
    return c


def danh_sach(bo_nao: str, nguoi_: str) -> list[dict]:
    return [_ra(c) for c in kho.doc("", f"SELECT * FROM chia_se WHERE {_CUA} ORDER BY rowid DESC", bo_nao, nguoi_)]


def _ra(c: dict) -> dict:
    mat = bool(c["song"]) and not _la_tep(kho.thu_muc_tep(c["bo_nao"]).resolve(), c["goc"])
    return {
        **{k: c[k] for k in ("ma", "dia_chi", "loai", "goc", "ten", "het_han", "luot_xem", "xem_cuoi", "luc")},
        "url": f"{dia_chi_gui()[1]}/s/{c['dia_chi']}",
        "song": bool(c["song"]),
        "co_mat_khau": bool(c["mat_khau"]),
        "nguoi": (nguoi.theo_ma(c["nguoi"]) or {}).get("ten", ""),
        "so_kem": len(json.loads(c["kem"])),
        "mat_tep": mat,
        "trang_thai": "tat" if c["thu_hoi"] else "het_han" if c["het_han"] < time.time() else "dang",
    }


def doi(
    bo_nao: str,
    nguoi_: str,
    ma: str,
    *,
    ten: str | None = None,
    so_ngay: int | None = None,
    mat_khau: str | None = None,
    dia_chi: str | None = None,
    bat: bool | None = None,
) -> dict:
    """Chỉ đổi thứ được đưa vào. `bat` false là thu hồi, có hiệu lực từ lần gọi sau. `mat_khau` trống là bỏ mật khẩu."""
    c, moi = _cua(bo_nao, nguoi_, ma), {}
    if ten and ten.strip():
        moi["ten"] = " ".join(ten.split())[:120]
    if so_ngay is not None:
        moi["het_han"] = _han(so_ngay)
    if mat_khau is not None:
        moi["mat_khau"] = nguoi.bam_mat_khau(mat_khau) if mat_khau else ""
    if dia_chi and dia_chi.strip() and (d := _dia_chi(bo_nao, dia_chi)) != c["dia_chi"]:
        moi["dia_chi"] = d
    if bat is not None:
        moi["thu_hoi"] = 0 if bat else time.time()
        nhat_ky.ghi(bo_nao, "Mở lại liên kết" if bat else "Thu hồi liên kết", f"{c['ten']} · {c['dia_chi']}")
    try:
        if moi:
            kho.sua("", "chia_se", c["ma"], **moi)
    except sqlite3.IntegrityError:
        raise Loi(f"Địa chỉ {moi['dia_chi']} đang dùng cho một liên kết khác.", "Đặt địa chỉ khác.", 409) from None
    return _ra(_cua(bo_nao, nguoi_, c["ma"]))


def doi_tep(bo_nao: str, cu: str, moi: str) -> None:
    """Tệp đổi tên hay chuyển chỗ trong Zero thì liên kết đi theo."""
    kho.ghi(
        "",
        "UPDATE chia_se SET goc=?||substr(goc, ?) WHERE bo_nao=? AND song=1 AND (goc=? OR substr(goc, 1, ?)=?)",
        moi,
        len(cu) + 1,
        bo_nao,
        cu,
        len(cu) + 1,
        cu + "/",
    )


async def chay_nen() -> None:
    while True:
        moc = time.time() - GIU
        await asyncio.to_thread(
            lambda: _bo_han(
                kho.doc(
                    "",
                    "SELECT * FROM chia_se WHERE (thu_hoi>0 AND thu_hoi<?) OR het_han<? OR bo_nao NOT IN (SELECT ma FROM bo_nao)",
                    moc,
                    moc,
                )
            )
        )
        await asyncio.sleep(6 * 3600)


@router.get("/api/chia-se")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    return {"cach": dia_chi_gui()[0], "ds": danh_sach(b, n["ma"])}


@router.post("/api/chia-se/xem-truoc")
def _truoc(cai_gi: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    x = _xem_truoc(b, n["ma"], **{k: cai_gi[k] for k in ("duong", "tin", "cuoc", "het_cuoc") if k in cai_gi})
    return {
        **x,
        "cach": dia_chi_gui()[0],
        "tin": len(x["tin"]),
        "kem": [Path(k).name for k in x["kem"]],
        "dau": f"{dia_chi_gui()[1]}/s/",
        "dang_mo": [c for c in danh_sach(b, n["ma"]) if c["trang_thai"] == "dang" and c["goc"] == cai_gi["cuoc"]]
        if cai_gi.get("cuoc")
        else [],
    }


@router.post("/api/chia-se")
def _tao(than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return tao(
        b,
        n["ma"],
        **{
            k: than[k]
            for k in ("duong", "tin", "cuoc", "het_cuoc", "ten", "so_ngay", "mat_khau", "dia_chi", "song", "kem_tep")
            if than.get(k) is not None
        },
    )


@router.patch("/api/chia-se/{ma}")
def _doi(
    ma: str,
    ten: str | None = tuy(),
    so_ngay: int | None = tuy(),
    mat_khau: str | None = tuy(),
    dia_chi: str | None = tuy(),
    bat: bool | None = tuy(),
    n: dict = Depends(ai),
    b: str = Depends(bo),
):
    return doi(b, n["ma"], ma, ten=ten, so_ngay=so_ngay, mat_khau=mat_khau, dia_chi=dia_chi, bat=bat)


# ---------- trang công khai ----------
def _mo(dia_chi: str, khoa: str | None = None) -> dict:
    """Liên kết còn hiệu lực. `khoa` là "mo", hoặc chuỗi máy chủ đã đưa cho người gõ đúng mật khẩu."""
    c = kho.mot("", "SELECT c.* FROM chia_se c JOIN bo_nao b ON b.ma=c.bo_nao WHERE c.dia_chi=? AND b.xoa_luc=''", dia_chi.lower())
    if not c:
        raise Loi("Không có liên kết này.", "Xem lại địa chỉ, hoặc hỏi người đã gửi cho anh chị.", 404)
    if c["thu_hoi"] or c["het_han"] < time.time():
        raise Loi("Liên kết này đã tắt." if c["thu_hoi"] else "Liên kết này đã hết hạn.", "Hỏi người đã gửi nếu vẫn cần xem.", 410)
    if khoa is not None and not secrets.compare_digest(khoa.encode(), _khoa(c).encode()):
        raise Loi("Trang này cần mật khẩu.", ma=403)
    return c


def _khoa(c: dict) -> str:
    return hashlib.sha256(c["mat_khau"].encode()).hexdigest()[:32] if c["mat_khau"] else "mo"  # đổi mật khẩu là khoá cũ hết dùng được


def _cac_tep(c: dict) -> dict[str, Path]:
    """Mọi tệp người có liên kết này mở được. Không có trong đây thì không mở, dù đường dẫn viết kiểu gì."""
    if c["song"]:
        goc = kho.thu_muc_tep(c["bo_nao"]).resolve()
        ds = _gom(goc, c["bo_nao"], [c["goc"]]) if _la_tep(goc, c["goc"]) else []
    else:
        goc, ds = _cho(c) / "tep", [*([c["goc"]] if c["loai"] == "tep" else []), *json.loads(c["kem"])]
    return {ghi_chu.nfc(d).lower(): goc / d for d in ds}


def _lay(c: dict, duong: str) -> Path:
    p = _cac_tep(c).get(ghi_chu.nfc(duong).lower())
    if not p or not p.is_file():
        raise Loi("Tệp này không còn ở đây." if duong == c["goc"] else "Liên kết này không gồm tệp đó.", ma=404)
    return p


def _dat_dau(tra: Response) -> None:
    tra.headers.update(_DAU)


@router.get("/s/{dia_chi}")
def _trang(dia_chi: str):
    try:
        c = _mo(dia_chi)
        tin, ma = {"dia_chi": c["dia_chi"], "khoa": None if c["mat_khau"] else "mo"}, 200
        ten = "Trang có mật khẩu" if c["mat_khau"] else c["ten"]
    except Loi as e:
        tin, ma, ten = {"loi": e.loi, "cach_sua": e.cach_sua}, e.ma, "Không mở được"
    chu = (
        (WEB / "xem-chung.html")
        .read_text("utf-8")
        .replace("{TEN}", html.escape(ten))
        .replace("{TIN}", json.dumps(tin, ensure_ascii=False).replace("<", "\\u003c"))
    )
    return HTMLResponse(chu, ma, _DAU)


@router.post("/s/{dia_chi}/mo", dependencies=[Depends(_dat_dau)])
def _mo_khoa(dia_chi: str, mat_khau: str = can()):
    c = _mo(dia_chi)
    if c["mat_khau"] and not nguoi.dung_mat_khau(mat_khau, c["mat_khau"]):
        time.sleep(nguoi.CHO_KHI_SAI)
        raise Loi("Mật khẩu không đúng.", ma=403)
    return {"khoa": _khoa(c)}


def _da_mo(dia_chi: str, khoa: str) -> dict:
    return _mo(dia_chi, khoa)


@router.get("/s/{dia_chi}/{khoa}/noi-dung", dependencies=[Depends(_dat_dau)])
def _noi_dung(yc: Request, lai: bool = False, c: dict = Depends(_da_mo)):
    """`lai`: trang đang mở hỏi xem có bản mới không, không tính là một lượt xem. Người tạo tự mở xem thử cũng không tính."""
    cac = _cac_tep(c)
    ra = {
        "loai": c["loai"],
        "ten": c["ten"],
        "het_han": c["het_han"],
        "kem": [d for d in [c["goc"], *json.loads(c["kem"])] if ghi_chu.nfc(d).lower() in cac]
        if not c["song"]
        else [p.relative_to(kho.thu_muc_tep(c["bo_nao"]).resolve()).as_posix() for p in cac.values()],
    }
    if c["loai"] == "tep":
        ra["tep"] = tep.mo_tep(_lay(c, c["goc"]), c["goc"])
    else:
        ra["tin"] = json.loads((_cho(c) / "chat.json").read_text("utf-8"))
    n = nguoi.theo_phien(yc.cookies.get(BANH, ""))
    if not lai and (not n or n["ma"] != c["nguoi"]):
        kho.ghi("", "UPDATE chia_se SET luot_xem=luot_xem+1, xem_cuoi=? WHERE ma=?", kho.bay_gio(), c["ma"])
    return ra


@router.get("/s/{dia_chi}/{khoa}/api/tep/{viec}", dependencies=[Depends(_dat_dau)])
def _xem_tep(viec: str, duong: str, trang: str = "", tu: int = 1, ten: str = "", c: dict = Depends(_da_mo)):
    """Cùng câu trả lời với các đường `/api/tep/...` của trang Tệp, để dùng lại đúng phần vẽ đó."""
    p = _lay(c, duong)
    if viec == "trong":
        tra = tep.doc_anh_trong(p, ten)
        tra.headers.update(_DAU)
        return tra
    if viec == "mo":
        return tep.mo_tep(p, duong)
    if viec == "bang":
        return xem_vp.bang(p, tep.moc(p), trang, max(tu, 1))
    if viec in ("word", "slide"):
        return getattr(xem_vp, viec)(p)
    raise Loi("Không có đường này.", ma=404)


@router.get("/s/{dia_chi}/{khoa}/api/theo-ten", dependencies=[Depends(_dat_dau)])
def _theo_ten(ten: str, c: dict = Depends(_da_mo)):
    ten = ghi_chu.nfc(ten).rsplit("/", 1)[-1].lower()
    for d in _cac_tep(c):
        if d.rsplit("/", 1)[-1] == ten:
            return {"duong": d}
    raise Loi("Không thấy tệp này.", ma=404)


@router.get("/s/{dia_chi}/{khoa}/tep/{duong:path}")
def _tep_tho(duong: str, tai: bool = False, c: dict = Depends(_da_mo)):
    p = _lay(c, duong)
    hop = {} if p.suffix.lower() == ".pdf" else {"Content-Security-Policy": "sandbox allow-scripts"}
    return FileResponse(
        p,
        media_type=mimetypes.guess_type(p.name)[0] or "application/octet-stream",
        filename=p.name,
        content_disposition_type="attachment" if tai else "inline",
        headers={**hop, **_DAU},
    )


# ---------- bằng lời trong chat ----------
CONG_CU = [
    mt.Tool(
        name="tao_lien_ket",
        description=(
            "Tạo liên kết để người không có tài khoản Zero xem một tệp của thư mục làm việc, hoặc cuộc chat này. Dùng khi người dùng bảo chia sẻ, lấy link, gửi link. Trang hiện thẻ cho họ bấm Đồng ý, không cần hỏi trước bằng lời."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "tep": {
                    "type": "string",
                    "description": "Đường dẫn tệp trong thư mục làm việc. Trống là chia sẻ cuộc chat này, tới câu trả lời gần nhất.",
                },
                "ten": {"type": "string", "description": "Tên người xem thấy, khi người dùng muốn khác tên tệp."},
                "so_ngay": {"type": "integer", "description": f"Hạn, tính bằng ngày. Không nói gì thì bỏ trống, là {HAN}."},
                "mat_khau": {"type": "string", "description": "Chỉ khi người dùng đưa mật khẩu."},
                "dia_chi": {"type": "string", "description": "Phần cuối của địa chỉ, khi người dùng muốn tự đặt."},
                "ban_chup": {
                    "type": "boolean",
                    "description": "true: giữ nguyên bản lúc này, sau này sửa tệp thì người xem vẫn thấy bản cũ. Bỏ trống là người xem luôn thấy bản mới nhất.",
                },
            },
        },
    ),
    mt.Tool(
        name="xem_lien_ket",
        description="Mọi liên kết đang chia sẻ: địa chỉ, hạn, lượt xem, lần xem cuối.",
        inputSchema={"type": "object", "properties": {}},
    ),
    mt.Tool(
        name="thu_hoi_lien_ket",
        description="Tắt ngay một liên kết đang chia sẻ, khi người dùng bảo thôi chia sẻ. Chưa biết là liên kết nào thì gọi xem_lien_ket.",
        inputSchema={
            "type": "object",
            "required": ["dia_chi"],
            "properties": {"dia_chi": {"type": "string", "description": "Phần sau /s/ của địa chỉ."}},
        },
    ),
]
NHAN = {
    "tao_lien_ket": ("Tạo liên kết chia sẻ", "tep"),
    "xem_lien_ket": ("Xem các liên kết đang chia sẻ", ""),
    "thu_hoi_lien_ket": ("Thu hồi liên kết", "dia_chi"),
}
GHI = {"tao_lien_ket", "thu_hoi_lien_ket"}
CHO_NAO = {
    "may": "Zero chưa mở ra ngoài, nên liên kết này hiện chỉ mở được trên chính máy đang chạy Zero. Muốn người khác mở được thì {ai} vào trang Dùng từ xa để bật. Nói rõ điều này.",
    "nha": "Liên kết này chỉ mở được trong cùng mạng nhà. Muốn người ở xa mở được thì {ai} bật tên miền ở trang Dùng từ xa. Nói rõ điều này.",
    "mien": "",
}


async def goi(l: "luot.Luot", ten: str, a: dict) -> str:
    b, n = l.bo_nao, l.nguoi["ma"]
    if ten == "xem_lien_ket":
        return (
            "\n".join(
                f"- {c['ten']}: {c['url']}, {'hết hạn' if c['trang_thai'] == 'het_han' else 'còn ' + str(round((c['het_han'] - time.time()) / 86400)) + ' ngày'}, {c['luot_xem']} lượt xem"
                + (f", lần cuối {c['xem_cuoi'][:16].replace('T', ' ')}" if c["xem_cuoi"] else "")
                for c in await asyncio.to_thread(danh_sach, b, n)
                if c["trang_thai"] != "tat"
            )
            or "Chưa có liên kết nào đang chia sẻ."
        )
    if ten == "thu_hoi_lien_ket":
        c = doi(b, n, str(a["dia_chi"]).rstrip("/").rsplit("/", 1)[-1], bat=False)
        return f"Đã thu hồi liên kết {c['ten']}. Từ giờ không ai mở được nữa. Người dùng mở lại được ở trang Chia sẻ."
    if (duyet := luot.dung_the(l, "mcp__zero__tao_lien_ket", None)) is not None:
        a = duyet
    cai_gi = {"duong": str(a["tep"])} if a.get("tep") else {"cuoc": l.goc.hoi_thoai}
    x = await asyncio.to_thread(lambda: _xem_truoc(b, n, **cai_gi))
    ngay = int(a.get("so_ngay") or HAN)
    _han(ngay)
    if duyet is None:
        gi = f"tệp {x['ten']}" if x["loai"] == "tep" else f"cuộc chat này, {len(x['tin'])} câu"
        nhan = (
            f"Cho người có liên kết xem {gi}"
            + (
                f", kèm {len(x['kem'])} tệp: {', '.join(Path(k).name for k in x['kem'][:5])}{'...' if len(x['kem']) > 5 else ''}"
                if x["kem"]
                else ""
            )
            + f". Hạn {ngay} ngày, {'có' if a.get('mat_khau') else 'không'} mật khẩu"
        )
        cho, ly_do = await luot.hien_the(l, nhan, "mcp__zero__tao_lien_ket", a)
        if not cho:
            return ly_do
    c = await asyncio.to_thread(
        lambda: tao(
            b,
            n,
            ten=a.get("ten") or "",
            so_ngay=ngay,
            mat_khau=a.get("mat_khau") or "",
            dia_chi=a.get("dia_chi") or "",
            song=not a.get("ban_chup"),
            **cai_gi,
        )
    )
    return f"Đã tạo: {c['url']}\nHạn {ngay} ngày. {CHO_NAO[dia_chi_gui()[0]].format(ai='người dùng' if l.nguoi['la_chu'] else 'nhờ Chủ')}\nĐưa nguyên địa chỉ này cho người dùng. Xem lượt xem, gia hạn, thu hồi ở trang Chia sẻ."
