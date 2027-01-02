"""Các mảng việc trong thư mục trợ lý: mỗi thư mục trong `_du-an/` là một mảng, trong đó có quy định, chỗ lấy số (mục `## Nguồn`), nguồn riêng (`_du-lieu`), cách làm riêng (`_skill`), còn lại là thứ đã làm ra. Mảng nằm thẳng ở gốc là cách sắp trước 30/12/2026, vẫn nhận. Trang Tài liệu, trang Kỹ năng và mục Đã gửi đọc từ đây.

Đọc thẳng thư mục và sổ của harness mỗi lần mở, không có bản nào trong sổ dữ liệu: người dùng sửa bằng Explorer thì lần mở sau trang đổi theo."""

import asyncio
import os
import re
import shutil
import unicodedata
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, Body, Depends, Form, UploadFile

from .. import cho_de, chu_nha, co_san, ghi_chu, goi_ky_nang, hop_nha, kho, quyen
from ..duong import bo, can
from ..loi import Loi
from . import ten_mang, tep, thu_muc

router = APIRouter()
PHAN = {"_du-lieu": "nguon", "_du-an": "da_lam", "_skill": "cach_lam"}
CHUA_XEP = "_tha-vao-day"  # chỗ thả tài liệu mới
CUA_MAY = {"quy-dinh.md", "claude.md", ".claude", ".git", ".gitignore", ".gitattributes"}  # tên mà gói cách làm không được mang vào
TAT = "luu-tru/cach-lam-tat"  # cách làm đang tắt nằm ở đây thay cho `_skill`: lớp canh không kể tới nên AI không dùng, bật lại thì về đúng chỗ cũ
TRAN = 200  # tệp mỗi phần trên một trang, mới trước
_KHI_NAO = re.compile(r"(?im)^\W*(?:khi nào|description)[ \t]*:[ \t]*(\S.*)$")
_THAY_CHO = re.compile(r"(?im)^thay cho[ \t]*:\W*(?:[\w-]+/)*([\w-]+)")


def _nha(b: str = Depends(bo)) -> Path:
    nha = thu_muc.nha(b)
    thu_muc.giu(b)
    return nha


def _khi_cua(p: Path, ten: str) -> str:
    """Dòng Khi nào của một mảng. Chỉ lặp lại tên thì coi như chưa nói gì."""
    return "" if (k := _khi_nao(p / "QUY-DINH.md")).lower() == ten.lower() else k


def _khi_nao(p: Path) -> str:
    return m[1].strip()[:200] if (m := _KHI_NAO.search(thu_muc.doc(p)[:4000])) else ""


def _quy_dinh(p: Path) -> int:
    return len(thu_muc.tach_nguon(thu_muc.doc(p / "QUY-DINH.md").splitlines())[0])


def _lay_so(goc: Path, duong: str) -> list[dict]:
    """Mục Nguồn của một mảng: Zero lấy số nào ở đâu. [{nhan, ten, duong, con, mat, khong}], `mat` là tệp ghi ở đó nay không thấy, `khong` là dòng dặn đừng dùng."""
    dong, ra = thu_muc.doc(goc / duong / "QUY-DINH.md").splitlines(), []
    for i in thu_muc.tach_nguon(dong)[1]:
        tho = dong[i].strip().lstrip("-* ").replace("**", "")
        ds = re.findall(r"`([^`]*_du-lieu/[^`]*)`", tho)
        cho = [
            next(
                (
                    x.relative_to(goc).as_posix()
                    for c in [goc / duong, *(goc / duong).parents]
                    if c.is_relative_to(goc) and (x := c / d).is_file()
                ),
                "",
            )
            for d in ds
        ]
        for d in ds[1:]:
            tho = tho.replace(f"`{d}`", d.rsplit("/", 1)[-1])
        nhan, _, con = (tho.replace(f"`{ds[0]}`", "", 1) if ds else tho).replace("`", "").partition(":")
        nhan, con = nhan.strip(" ,"), " ".join(con.split()).strip(" ,")
        ra.append(
            {
                "nhan": nhan or con,
                "ten": ds[0].rsplit("/", 1)[-1] if ds else "",
                "duong": cho[0] if ds else "",
                "cac": [d for d in cho if d],
                "mat": "" in cho,
                "con": con if nhan else "",
                "khong": kho.bo_dau(nhan).startswith("khong dung"),
            }
        )
    return ra


def _xep(goc: Path, cho: Path) -> tuple[dict[str, dict[str, list]], list, list, list]:
    """Mọi tệp dưới `cho`, chia theo mảng con trực tiếp ('' là của chính `cho`) rồi theo phần. Kèm các tệp chưa xếp, tệp gửi trong chat, và các chỗ cất bản cũ."""
    cac: dict[str, dict[str, list]] = {"": {}}
    cat: Counter = Counter()
    chua, trong_chat, dau, goc_ = [], [], len(str(cho)) + 1, len(str(goc)) + 1
    for m in kho.cac_tep(cho):
        phan = m.path[dau:].split(os.sep)
        if TAT in "/".join(phan):
            continue
        if "luu-tru" in phan[:-1]:
            cat[m.path[goc_:].replace(os.sep, "/").split("/luu-tru/")[0] + "/luu-tru"] += 1
            continue
        if (
            tep._AN.match(m.name)
            or (phan[0] in ("_skill", ".claude") or m.name[0] == "." or m.name == cho_de.DOC_TRUOC or m.name.lower().endswith(".md"))
            and kho.cua_nha(Path(m.path)) == "khoa"
        ):
            continue
        s = m.stat()
        x = {"duong": m.path[goc_:].replace(os.sep, "/"), "co": s.st_size, "luc": s.st_mtime}
        mang = thu_muc.goc_viec("/".join(phan)) if cho == goc else phan[0] if len(phan) > 1 else ""
        mang = mang if mang and ten_mang.la_mang(mang.rsplit("/", 1)[-1]) else ""
        loai = next(
            (PHAN[t] for t in phan[mang.count("/") + 1 if mang else 0 : -1] if t in PHAN),
            "da_lam" if x["duong"].startswith("_du-an/") else "khac",
        )
        if kho.trong_chat(x["duong"]):
            trong_chat.append(x)
        elif cho == goc and (phan[0] == CHUA_XEP or loai == "khac" and not mang):
            chua.append(x)
        elif loai != "cach_lam" or m.name.lower().endswith(".md"):
            cac.setdefault(mang, {}).setdefault(loai, []).append(x)
    for d in cac.values():
        for ds in d.values():
            ds.sort(key=lambda x: -x["luc"])
    moi_truoc = lambda ds: sorted(ds, key=lambda x: -x["luc"])  # noqa: E731
    return cac, moi_truoc(chua), moi_truoc(trong_chat), [{"duong": d, "so": n} for d, n in sorted(cat.items())]


def _gom_thu_muc(chua: list[dict]) -> list[dict]:
    """Thư mục thả vào còn nguyên thì kể một dòng kèm số tệp, không đổ phẳng ra từng tệp."""
    ra: dict[str, dict] = {}
    for x in chua:
        phan = x["duong"].split("/")
        if phan[0] != CHUA_XEP or len(phan) < 3:
            ra[x["duong"]] = x
        elif d := ra.get(ten := "/".join(phan[:2])):
            d["co"] += 1
        else:
            ra[ten] = {"duong": ten, "thu_muc": True, "co": 1, "luc": x["luc"]}
    return list(ra.values())


def _gon(goc: Path, duong: str, ten: str, d: dict[str, list]) -> dict:
    p = goc / duong
    return {
        "duong": duong,
        "ten": ten,
        "khi_nao": _khi_cua(p, ten),
        "quy_dinh": _quy_dinh(p),
        "lay_so": sum(not x["khong"] for x in _lay_so(goc, duong)),
        "nguon": len(d.get("nguon", [])),
        "da_lam": len(d.get("da_lam", [])),
        "cach_lam": len(_moi_goi_mot(d.get("cach_lam", []))),
        "khac": len(d.get("khac", [])),
        "luc": max((ds[0]["luc"] for ds in d.values() if ds), default=0),
    }


def _la_goi(duong: str) -> bool:
    """Tệp SKILL.md nằm trong thư mục riêng của một gói. Nằm thẳng trong `_skill/` thì chỉ là một tờ như mọi tờ khác."""
    phan = duong.split("/")
    return phan[-1] == "SKILL.md" and phan[-2] not in ("_skill", "rieng", "cach-lam-tat")


def _moi_goi_mot(ds: list[dict]) -> list[dict]:
    """Một gói nhiều tệp thì chỉ kể tệp SKILL.md của nó."""
    goi = {x["duong"].rsplit("/", 1)[0] for x in ds if _la_goi(x["duong"])}
    return [
        x
        for x in ds
        if _la_goi(x["duong"])
        or not any(x["duong"].startswith(g + "/") for g in goi)
        and not x["duong"].rsplit("/", 1)[1].startswith(("ban-sua-", "gop-y"))
    ]


def _cach_lam(goc: Path, ds: list[dict]) -> list[dict]:
    ra = []
    for x in _moi_goi_mot(ds):
        (cha, ten), goi = x["duong"].rsplit("/", 1), _la_goi(x["duong"])
        dau = next((d.strip("# ") for d in thu_muc.doc(goc / x["duong"]).splitlines() if d.startswith("# ")), "")
        ra.append(
            {
                **x,
                "ten": dau or (cha.rsplit("/", 1)[-1] if goi else ten[:-3]).replace("-", " ").capitalize(),
                "khi_nao": _khi_nao(goc / x["duong"]),
                "xoa": cha if goi else x["duong"],
                "kiem": "/_skill/kiem/" in "/" + x["duong"],
                "tat": TAT in x["duong"],
            }
        )
    return ra


@router.get("/api/mang-viec")
def xem(duong: str = "", nha: Path = Depends(_nha)):
    """None là `duong` không phải một mảng việc: trang vẽ như thư mục thường."""
    goc = kho.that(nha / "cong-viec")
    ten = ten_mang.ten_cho(goc)
    if not duong:
        cac, chua, trong_chat, _ = _xep(goc, goc)
        chung = cac.pop("")
        return {
            "ten": ten,
            "mang": sorted(
                (_gon(goc, d, t, cac.get(d, {})) for d, t in ten.items() if thu_muc.goc_viec(d + "/x") == d),
                key=lambda x: (-x["luc"], x["ten"]),
            ),
            "so_chung": len(chung.get("nguon", [])) + len(chung.get("da_lam", [])),
            "chua_xep": _gom_thu_muc(chua)[:TRAN],
            "so_chua_xep": len(chua),
            "trong_chat": trong_chat[:TRAN],
            "so_trong_chat": len(trong_chat),
        }
    if duong not in ten:
        return None
    cac, _, _, cat = _xep(goc, goc / duong)
    so = _lay_so(goc, duong)
    if any(x["mat"] and not x["khong"] for x in so):  # vừa đổi tên bằng Explorer: tìm ra ngay, kẻo người xem tưởng mất
        chu_nha.cua(nha).sua_nguon()
        so = _lay_so(goc, duong)
    cua = cac.pop("")
    con = [_gon(goc, d, t, cac.get(d.rsplit("/", 1)[1], {})) for d, t in ten.items() if d.rpartition("/")[0] == duong]
    da_ke = {x["duong"].rsplit("/", 1)[1] for x in con}
    for k, d in cac.items():  # thư mục thường trong một mảng, chưa có quy định riêng
        if k not in da_ke:
            loai = "da_lam" if duong.startswith("_du-an/") else "khac"
            cua[loai] = sorted([*cua.get(loai, []), *(x for ds in d.values() for x in ds)], key=lambda x: -x["luc"])
    return {
        "ten": ten,
        "duong": duong,
        "ten_mang": ten[duong],
        "khi_nao": _khi_cua(goc / duong, ten[duong]),
        "con": con,
        "cat": cat,
        "lay_so": so,
        "cach_lam": _cach_lam(goc, cua.get("cach_lam", [])),
        **{k: cua.get(k, [])[:TRAN] for k in ("nguon", "da_lam", "khac")},
        "so": {k: len(cua.get(k, [])) for k in ("nguon", "da_lam", "khac")},
    }


# ---------- tạo, đổi tên ----------
def _ten_sach(ten: str) -> str:
    ten = " ".join(unicodedata.normalize("NFC", ten).replace("#", "").split())[:60]
    if not ten:
        raise Loi("Chưa có tên.")
    return ten


@router.post("/api/mang-viec")
def tao(ten: str = can(), khi_nao: str = Body("", embed=True), nha: Path = Depends(_nha), b: str = Depends(bo)):
    ten, goc = _ten_sach(ten), nha / "cong-viec"
    ma = re.sub(r"[^a-z0-9]+", "-", kho.bo_dau(ten)).strip("-") or "viec"
    if not ten_mang.la_mang(ma) or ma in hop_nha.CAM_GHI or tep._CAM.search(ma):  # tên thư mục mà harness hay Windows đã dùng vào việc khác
        ma += "-viec"
    with ghi_chu.khoa_ghi[b]:
        if ten.lower() in {t.lower() for t in ten_mang.ten_cho(goc).values()} or (goc / ma).exists() or (goc / "_du-an" / ma).exists():
            raise Loi(f"Đã có mảng việc {ten}.", "Đặt tên khác.", 409)
        chu_nha.cua(nha).chup("tạo mảng việc trên trang")
        p = hop_nha.that(nha, f"_du-an/{ma}", ghi=True)
        p.mkdir(parents=True)
        (p / "QUY-DINH.md").write_text(
            f"# {ten}\nKhi nào: {' '.join(khi_nao.split())[:200] or ten.lower()}\n\n## Nguồn\n", "utf-8", newline="\n"
        )
    return {"duong": f"_du-an/{ma}"}


@router.patch("/api/mang-viec")
def sua(duong: str = can(), ten: str = can(), khi_nao: str = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    """Chỉ đổi dòng tên và dòng Khi nào. Thư mục trên đĩa giữ tên cũ, để mọi chỗ đang trỏ tới nó còn đúng."""
    ten, khi, goc = _ten_sach(ten), " ".join(khi_nao.split())[:200], kho.that(nha / "cong-viec")
    cac = ten_mang.ten_cho(goc)
    if duong not in cac:
        raise Loi("Mảng việc này không còn nữa.", "Tải lại trang.", 404)
    if ten.lower() in {t.lower() for d, t in cac.items() if d != duong and d.rpartition("/")[0] == duong.rpartition("/")[0]}:
        raise Loi(f"Đã có mảng việc {ten}.", "Đặt tên khác.", 409)
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(nha).chup("đổi tên mảng việc trên trang")
        p = goc / duong / "QUY-DINH.md"
        chu, ma = tep.doc_chu(p) if p.is_file() else ("", "utf-8")
        duoi = "\r\n" if "\r\n" in chu else "\n"
        chu = re.sub(r"(?m)^# .*?(?=\r?$)", lambda _: "# " + ten, chu, count=1) if re.search(r"(?m)^# ", chu) else f"# {ten}{duoi}{chu}"
        if re.search(r"(?im)^khi nào\s*:", chu):
            chu = re.sub(r"(?im)^khi nào\s*:.*?(?=\r?$)", lambda _: "Khi nào: " + khi, chu, count=1)
        elif khi:
            chu = re.sub(r"(?m)^(# .*?)(\r?\n|\Z)", lambda m: f"{m[1]}{duoi}Khi nào: {khi}{duoi}", chu, count=1)
        p.write_bytes(tep.chu_ra_byte(chu, ma))
    return {}


# ---------- cách làm riêng ----------
@router.get("/api/cach-lam-rieng")
def cach_lam(nha: Path = Depends(_nha)):
    """Mọi cách làm riêng, theo mảng, và mọi tờ có sẵn của harness: quy trình, kỹ năng, nguyên lý, luật chung."""
    goc = kho.that(nha / "cong-viec")
    ten = ten_mang.ten_cho(goc)
    ds = [
        {"duong": Path(m.path).relative_to(goc).as_posix(), "co": m.stat().st_size, "luc": m.stat().st_mtime}
        for m in kho.cac_tep(goc)
        if m.name.lower().endswith(".md")
        and not tep._AN.match(m.name)
        and (f"{os.sep}_skill{os.sep}" in m.path and "luu-tru" not in m.path or f"{os.sep}{TAT}{os.sep}".replace("/", os.sep) in m.path)
        and kho.cua_nha(Path(m.path)) != "khoa"
    ]
    ra = [
        {**x, "mang": next((ten[m] for m in sorted(ten, key=len, reverse=True) if x["duong"].startswith(m + "/")), "")}
        for x in _cach_lam(goc, ds)
    ]
    return {"ds": sorted(ra, key=lambda x: (x["mang"], x["ten"])), "san": _co_san(goc, ra)}


def _co_san(goc: Path, rieng: list[dict]) -> list[dict]:
    """`rieng`: các cách làm của người dùng. Bản thay cho một tờ có sẵn là tệp cùng tên, hay tệp có dòng `Thay cho:`, nằm ở phần dùng cho mọi việc."""
    thay = {}
    for x in sorted(
        (x for x in rieng if x["duong"].startswith(("_skill/rieng/", TAT + "/rieng/"))), key=lambda x: not x["tat"]
    ):  # bản đang bật đè bản đang tắt
        ban = {"duong": x["duong"], "tat": x["tat"]}
        thay |= {Path(x["duong"]).stem: ban} | ({m[1]: ban} if (m := _THAY_CHO.search(thu_muc.doc(goc / x["duong"])[:4000])) else {})
    tren_dia = co_san.tren_dia(goc)
    ra = [
        {"ma": ma, "ten": ten, "khi_nao": khi, "mau": mau, "trang": n.trang, "nhom": n.ten, "goi": n.goi}
        for n in co_san.CAC_NHOM
        for ma, (ten, khi, mau) in n.to.items()
        if ma in tren_dia
    ]
    da_ke = {x["ma"] for x in ra}
    for ma in tren_dia:
        if ma not in da_ke:
            dong = [d for d in thu_muc.doc(goc / co_san.duong(ma)).splitlines() if d.strip()] or [ma]
            ra.append(
                {
                    "ma": ma,
                    "ten": dong[0].strip("# "),
                    "khi_nao": dong[1].strip("*") if len(dong) > 1 else "",
                    "mau": "",
                    "trang": "bai-hoc" if ma.startswith("nguyen-ly/") else "ky-nang",
                    "nhom": "Mới thêm",
                    "goi": False,
                }
            )
    return [{**x, "duong": co_san.duong(x["ma"]), "rieng": thay.get(x["ma"].rsplit("/", 1)[-1])} for x in ra]


def _to_co_san(nha: Path, ma: str) -> dict:
    if not (x := next((x for x in cach_lam(nha)["san"] if x["ma"] == ma), None)):
        raise Loi("Không có tờ này.", "Tải lại trang.", 404)
    return x


@router.get("/api/cach-lam-rieng/goc")
def xem_goc(ma: str, nha: Path = Depends(_nha)):
    """Nguyên văn một tờ có sẵn, chỉ để đọc."""
    return {"chu": thu_muc.doc(nha / "cong-viec" / _to_co_san(nha, ma)["duong"])}


@router.post("/api/cach-lam-rieng/ban-rieng")
def lam_ban_rieng(ma: str = can(), chu: str = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    """Người dùng muốn một tờ có sẵn làm khác đi. Tờ riêng chỉ ghi chỗ khác và trỏ về bản gốc, nên bản gốc cập nhật thì vẫn được hưởng."""
    dong = [d for x in chu.splitlines() if (d := x.strip().removeprefix("- ").strip())]
    if not dong:
        raise Loi("Chưa ghi muốn khác ở chỗ nào.")
    with ghi_chu.khoa_ghi[b]:
        x = _to_co_san(nha, ma)
        if "/" not in ma:
            raise Loi("Luật chung thì đổi bằng quy định.", "Vào trang Quy định, bấm Thêm.")
        if x["rieng"]:
            raise Loi(f"Đã có bản riêng của {x['ten']}.", "Mở bản đó ở phần Của tôi để sửa.", 409)
        chu_nha.cua(nha).chup("làm bản riêng của một cách làm có sẵn")
        ten = ma.rsplit("/", 1)[-1]
        p = hop_nha.that(nha, f"_skill/rieng/{ten}.md", ghi=True)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            f"# {x['ten']}\nKhi nào: {x['khi_nao']}\nThay cho: {ten}\n\nĐọc hết `{x['duong']}` rồi làm theo, chỉ khác ở những điều sau:\n\n"
            + "".join(f"- {d}\n" for d in dong),
            "utf-8",
            newline="\n",
        )
    return {"duong": f"_skill/rieng/{ten}.md"}


@router.post("/api/cach-lam-rieng/tat")
def tat_cach_lam(duong: str = can(), tat: bool = can(), nha: Path = Depends(_nha), b: str = Depends(bo)):
    """Tắt hay bật lại một cách làm riêng, một tờ hay cả gói. `duong` là `xoa` của nó."""
    tu, sang = ("_skill", TAT) if tat else (TAT, "_skill")
    dau, giua, cuoi = f"/{duong}".partition(f"/{tu}/")
    if not giua or not cuoi:
        raise Loi("Đây không phải một cách làm riêng.")
    with ghi_chu.khoa_ghi[b]:
        cu = hop_nha.that(nha, duong, ghi=True)
        if not cu.exists():
            raise Loi("Cách làm này không còn nữa.", "Tải lại trang.", 404)
        chu_nha.cua(nha).chup("tắt, bật cách làm trên trang")
        moi = tep._khong_trung(hop_nha.that(nha, f"{dau}/{sang}/{cuoi}".strip("/"), ghi=True))
        moi.parent.mkdir(parents=True, exist_ok=True)
        kho.doi_cho(cu, moi)
    return {}


@router.post("/api/cach-lam-rieng/goi")
async def nhan_goi(goi: UploadFile, ghi: bool = Form(False), nha: Path = Depends(_nha), b: str = Depends(bo)):
    """Nhận một gói cách làm dạng zip. `ghi` tắt thì chỉ kể trong gói có gì để người xem trước."""
    ds = goi_ky_nang.doc_goi(goi_ky_nang.giai_nen(await goi.read()))
    if not ds:
        raise Loi("Trong tệp này không có cách làm nào.", "Gói đúng kiểu có tệp SKILL.md bên trong.")
    if hong := next((k for k in ds if k["loi"]), None):
        raise Loi(f"{hong['ten']}: {hong['loi']}")
    if ghi:
        await asyncio.to_thread(_ghi_goi, nha, b, ds)
    return {"ds": [{k: x[k] for k in ("ten", "khi_nao", "kich_ban", "ra_ngoai")} for x in ds]}


def _ghi_goi(nha: Path, b: str, ds: list[dict]) -> None:
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(nha).chup("nhận gói cách làm trên trang")
        for k in ds:
            cho = tep._khong_trung(hop_nha.that(nha, f"_skill/rieng/{k['ma']}", ghi=True))
            ten = k["ten"] if " " in k["ten"] else k["ten"].replace("-", " ").capitalize()
            dau = f"# {ten}\n\nKhi nào: {k['khi_nao']}\n\n"
            cac = {
                d: tho for d, tho in {"SKILL.md": (dau + k["chu"]).encode(), **k["tep"]}.items() if not CUA_MAY & set(d.lower().split("/"))
            }
            if dai := next((d for d in cac if len(str(cho / d)) > 240), None):
                raise Loi(f"{ten}: tên tệp trong gói dài quá ({Path(dai).name[:60]}...).", "Rút ngắn tên rồi nén lại.")
            tam = kho.goc / "tam" / f"goi-{kho.ma_moi()}"  # đủ hết rồi mới dời vào: hỏng giữa chừng thì không để lại cách làm dở
            try:
                for d, tho in cac.items():
                    hop_nha.that(nha, f"_skill/rieng/{cho.name}/{d}", ghi=True)
                    (tam / d).parent.mkdir(parents=True, exist_ok=True)
                    (tam / d).write_bytes(tho)
                cho.parent.mkdir(parents=True, exist_ok=True)
                kho.doi_cho(tam, cho)
            finally:
                shutil.rmtree(tam, ignore_errors=True)


# ---------- đã gửi ----------
@router.get("/api/da-gui")
def da_gui(nha: Path = Depends(_nha), b: str = Depends(bo)):
    """Sổ của harness: mọi việc đã ra khỏi máy, mới trước."""
    if not nha:
        return None
    from . import khach  # nó nạp cả lượt chat, còn bot khách trong lượt chat thì cần tệp này

    cac = chu_nha.cua(nha).viec_ra_ngoai()
    for v in cac:
        if v["cong_cu"] == chu_nha.KHACH:
            v["nhan"] = [khach.ten_trong_so(b, v["vao"].get("to", ""))]
    the = {t["canh"]: t["trang_thai"] for t in kho.doc(b, "SELECT canh, trang_thai FROM the WHERE canh<>''")}
    for v in cac:  # sổ chỉ thấy lệnh chưa có hồi âm, còn bảng thẻ biết chắc là chưa ai bấm
        if v["tinh_trang"] == "khong_ro":
            v["tinh_trang"] = {"cho": "cho", "cho_muon": "cho", "khong": "khong", "het_han": "khong"}.get(the.get(v.get("ma")), "khong_ro")
    return {
        "ds": [
            {
                **{k: v[k] for k in ("luc", "tinh_trang", "tra", "nho", "ai", "nhan")},
                "ten": quyen.ten_viec(v["cong_cu"].split("__")[-1]),
                "gui": bool(re.search(r"send|reply|forward|gui", v["cong_cu"].split("__")[-1], re.I)),
                "khach": v["cong_cu"] == chu_nha.KHACH,
                "ung_dung": v["cong_cu"].split("__")[1] if "__" in v["cong_cu"] else "",
                "vao": {k: x for k, x in v["vao"].items() if x not in ("", None, [], {})},
            }
            for v in cac
        ]
    }
