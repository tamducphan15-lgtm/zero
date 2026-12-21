"""Bảng phủ của Zero: đọc bảng gốc và nhãn @bai, chỉ ra chỗ hở.

Đọc `goc/phu-tinh-nang.tsv`, `goc/phu-cau-tra-loi.tsv`, `goc/phu-nguyen-ly.tsv`,
`goc/bai-theo-ma.tsv`, `goc/danh-sach-lat.md` và nhãn của mọi bài trong `kiem_thu/`.

Luật:
- Câu, mã C, F, P không có lát, lát không có trong danh sách, hay không có bài: đỏ.
- Mã tính năng (trừ BỎ) không có đúng một lát có thật: đỏ.
- Một mục đã tới (lát sớm nhất của nó không sau lát hiện tại): mọi bài nhanh của nó thuộc lát
  đã tới phải có thật và mang nhãn của mục đó. Mã tính năng đã tới phải có bài mang nhãn `ma`.
- Mục chưa tới (mọi lát của nó ở sau, kể cả Phần 14) ghi là chưa tới, không đỏ.
- Bài nhanh của lát đã tới phải có thật, nhãn lát phải khớp; bài không có nhãn là đỏ.
- Tệp hoãn `dung/hoan.tsv` (điều phối giữ, vắng mặt là không hoãn gì): chỗ thiếu bài, thiếu nhãn mà một dòng
  hoãn nêu thì không đỏ, được đếm thành "mục hoãn". Hoãn cả lát: mọi câu, mã, bài của lát đó chưa đòi.
  Chỗ sai của bảng gốc (không có lát, không có bài, nhãn hỏng) thì không hoãn được.

Lát hiện tại: lát lớn nhất mà một bài đang mang, hoặc `ZERO_LAT` nếu lớn hơn (không hạ được).

Chạy: `uv run dung\\phu.py [--lat 1.1]`.
"""

from __future__ import annotations

import ast
import csv
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

KHO = Path(__file__).resolve().parents[1]


def bai(ma_bai: str, *, lat: str, ma: list, cau: list, nguyen_ly: list):
    """Nhãn của một bài kiểm. Mọi tham số bắt buộc, danh sách được rỗng."""
    import pytest

    if not isinstance(ma_bai, str) or not ma_bai:
        raise TypeError("ma_bai phải là chữ")
    if not isinstance(lat, str) or not re.fullmatch(r"\d+\.\d+", lat):
        raise TypeError("lat phải có dạng 1.1")
    for ten, ds, kieu in (("ma", ma, str), ("cau", cau, int), ("nguyen_ly", nguyen_ly, str)):
        if not isinstance(ds, list) or not all(isinstance(x, kieu) for x in ds):
            raise TypeError(f"{ten} phải là danh sách {kieu.__name__}")
    return pytest.mark.bai(ma_bai, lat=lat, ma=list(ma), cau=list(cau), nguyen_ly=list(nguyen_ly))


# ---------- đọc bảng gốc ----------


def doc_bang(duong: Path) -> list[dict]:
    with open(duong, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tach(o: str | None) -> list[str]:
    return [x.strip() for x in (o or "").split(",") if x.strip()]


@dataclass
class Lat:
    ma: str
    phan: int
    bai_nhanh: list[str]
    vi_tri: int | None  # None: Bước 0, không thuộc dây chuyền code


def doc_danh_sach_lat(duong: Path) -> tuple[dict[str, Lat], list[str]]:
    """Trả về các lát theo thứ tự trong tệp và danh sách lỗi khuôn."""
    lat: dict[str, Lat] = {}
    loi: list[str] = []
    vi_tri = 0
    for so, dong in enumerate(duong.read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"^\|\s*(\d+)\.(\d+)\s*\|", dong)
        if not m:
            continue
        o = [x.strip() for x in dong.strip().strip("|").split("|")]
        ma = f"{m.group(1)}.{m.group(2)}"
        phan = int(m.group(1))
        if ma in lat:
            loi.append(f"danh-sach-lat.md dòng {so}: lát {ma} lặp")
            continue
        if phan == 0:
            lat[ma] = Lat(ma, 0, [], None)
            continue
        if len(o) != 8:
            loi.append(f"danh-sach-lat.md dòng {so}: lát {ma} không đủ 8 cột")
            continue
        bai_nhanh = [x for x in tach(o[6]) if re.fullmatch(r"T\d+\.\d+", x)]
        lat[ma] = Lat(ma, phan, bai_nhanh, vi_tri)
        vi_tri += 1
    return lat, loi


# ---------- đọc nhãn bài ----------


@dataclass
class NhanBai:
    ma_bai: str
    lat: str
    ma: list
    cau: list
    nguyen_ly: list
    noi: str  # tệp::hàm


def _la_nhan_bai(dec: ast.expr) -> bool:
    """Đúng khi decorator là lời gọi @bai(...) hoặc @<mô-đun>.bai(...)."""
    if not isinstance(dec, ast.Call):
        return False
    f = dec.func
    return (isinstance(f, ast.Name) and f.id == "bai") or (isinstance(f, ast.Attribute) and f.attr == "bai")


def _hang_trong_tep(cay: ast.Module) -> dict[str, object]:
    hang = {}
    for nut in cay.body:
        if isinstance(nut, ast.Assign) and len(nut.targets) == 1 and isinstance(nut.targets[0], ast.Name):
            v = nut.value
            try:
                if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "dict" and not v.args:
                    hang[nut.targets[0].id] = {k.arg: ast.literal_eval(k.value) for k in v.keywords if k.arg}
                else:
                    hang[nut.targets[0].id] = ast.literal_eval(v)
            except ValueError:
                pass
    return hang


def _doc_kieu_kw(dec: ast.Call, hang: dict) -> dict | str:
    try:
        args = [ast.literal_eval(a) for a in dec.args]
        kw: dict = {}
        for k in dec.keywords:
            if k.arg is None:
                if not isinstance(k.value, ast.Name) or not isinstance(hang.get(k.value.id), dict):
                    return "hong"
                kw.update(hang[k.value.id])
            else:
                kw[k.arg] = ast.literal_eval(k.value)
    except ValueError:
        return "hong"
    if len(args) != 1:
        return "hong"
    return {"ma_bai": args[0], **kw}


def _hop_le(n: dict) -> bool:
    return (
        isinstance(n.get("ma_bai"), str)
        and isinstance(n.get("lat"), str)
        and all(isinstance(n.get(t), list) for t in ("ma", "cau", "nguyen_ly"))
        and set(n) == {"ma_bai", "lat", "ma", "cau", "nguyen_ly"}
    )


def doc_nhan(thu_muc: Path) -> tuple[list[NhanBai], list[str]]:
    """Đọc nhãn @bai bằng cây cú pháp, không chạy code bài. Trả nhãn và lỗi."""
    nhan: list[NhanBai] = []
    loi: list[str] = []
    for tep in sorted(thu_muc.rglob("test_*.py")):
        ten_tep = tep.relative_to(thu_muc.parent).as_posix()
        try:
            cay = ast.parse(tep.read_text(encoding="utf-8"), filename=str(tep))
        except SyntaxError as e:
            loi.append(f"{ten_tep}: không đọc được ({e.msg})")
            continue
        hang = _hang_trong_tep(cay)

        def xet(ham: ast.AST, decs: list[ast.expr], tien_to: str) -> None:
            noi = f"{ten_tep}::{tien_to}{ham.name}"
            tim = [d for d in decs if _la_nhan_bai(d)]
            if not tim:
                loi.append(f"bài chưa có nhãn: {noi}")
                return
            for d in tim:
                n = _doc_kieu_kw(d, hang)
                if n == "hong" or not _hop_le(n):
                    loi.append(f"nhãn không đọc được: {noi}")
                    continue
                nhan.append(NhanBai(n["ma_bai"], n["lat"], n["ma"], n["cau"], n["nguyen_ly"], noi))

        for nut in cay.body:
            if isinstance(nut, (ast.FunctionDef, ast.AsyncFunctionDef)) and nut.name.startswith("test"):
                xet(nut, nut.decorator_list, "")
            elif isinstance(nut, ast.ClassDef) and nut.name.startswith("Test"):
                for con in nut.body:
                    if isinstance(con, (ast.FunctionDef, ast.AsyncFunctionDef)) and con.name.startswith("test"):
                        xet(con, nut.decorator_list + con.decorator_list, f"{nut.name}::")
    return nhan, loi


# ---------- tệp hoãn ----------

TEP_HOAN = "dung/hoan.tsv"
COT_HOAN = ("loai", "ma", "lat", "ly_do", "cau_cho_phep", "nang_cap")
LOAI_HOAN = ("lat", "cau", "nguyen_ly", "tinh_nang", "bai")


@dataclass(frozen=True)
class Hoan:
    """Một dòng của tệp hoãn. `lat` rỗng: áp cho mọi lát. `dong`: số dòng trong tệp, dòng tiêu đề là 1."""

    dong: int
    loai: str
    ma: str
    lat: str
    ly_do: str
    cau_cho_phep: str
    nang_cap: str

    def lat_ap(self) -> str:
        return self.ma if self.loai == "lat" else self.lat

    def tha(self, loai: str, ma: str, lat: str) -> bool:
        """Dòng này có tha chỗ hở (loại, mã) ở lát `lat` không."""
        if self.loai == "lat":
            return self.ma == lat
        return self.loai == loai and self.ma == ma and self.lat in ("", lat)


def doc_hoan(tep: Path) -> tuple[list[Hoan], list[str]]:
    """Đọc tệp hoãn: (dòng đúng khuôn, lỗi khuôn). Dòng sai khuôn bị bỏ, không tha được gì. Không có tệp: không hoãn gì."""
    if not tep.is_file():
        return [], []
    try:
        dong = tep.read_bytes().decode("utf-8-sig").replace("\r\n", "\n").split("\n")
    except UnicodeDecodeError:
        return [], ["tệp không phải UTF-8"]
    if tuple(dong[0].split("\t")) != COT_HOAN:
        return [], [f"dòng tiêu đề phải là {len(COT_HOAN)} cột cách nhau bằng tab: {', '.join(COT_HOAN)}"]
    hang: list[Hoan] = []
    loi: list[str] = []
    da_co: dict[tuple[str, str, str], int] = {}
    for so, chu in enumerate(dong[1:], 2):
        if not chu.strip():
            continue
        o = [x.strip() for x in chu.split("\t")]
        if len(o) != len(COT_HOAN):
            loi.append(f"dòng {so}: phải đủ {len(COT_HOAN)} cột cách nhau bằng tab, đang có {len(o)}")
            continue
        h = Hoan(so, *o)
        sai = [f"cột {ten} trống" for ten in ("ma", "ly_do", "cau_cho_phep", "nang_cap") if not getattr(h, ten)]
        if h.loai not in LOAI_HOAN:
            sai.append(f"cột loai phải là một trong: {', '.join(LOAI_HOAN)}; đang là {h.loai!r}")
        elif h.loai == "lat" and h.lat != h.ma:
            sai.append("loai=lat thì cột lat phải trùng cột ma")
        if not sai and (h.loai, h.ma, h.lat) in da_co:
            sai.append(f"trùng với dòng {da_co[(h.loai, h.ma, h.lat)]}")
        if sai:
            loi += [f"dòng {so}: {d}" for d in sai]
            continue
        da_co[(h.loai, h.ma, h.lat)] = so
        hang.append(h)
    return hang, loi


def dong_tha(hoan: list[Hoan], *cho_ho: tuple[str, str, str]) -> list[Hoan]:
    """Các dòng hoãn tha một chỗ hở. Mỗi `cho_ho` là (loại, mã, lát); khớp một cái là tha."""
    return [h for h in hoan if any(h.tha(*c) for c in cho_ho)]


# ---------- bảng phủ ----------


@dataclass
class BaoCao:
    lat: str
    do: list[str] = field(default_factory=list)
    chua_toi: list[str] = field(default_factory=list)
    da_toi: int = 0
    hoan: list[Hoan] = field(default_factory=list)  # dòng hoãn có hiệu lực: lát của dòng đã tới, hoặc áp mọi lát
    hoan_da_dung: set[int] = field(default_factory=set)  # số dòng của dòng hoãn đã tha ít nhất một chỗ hở


def _vi_tri(lat: dict[str, Lat], ma: str) -> int | None:
    x = lat.get(ma)
    return None if x is None else x.vi_tri


def lat_hien_tai(goc: Path, kiem_thu: Path, bien: str | None = None) -> str:
    lat, _ = doc_danh_sach_lat(goc / "danh-sach-lat.md")
    nhan, _ = doc_nhan(kiem_thu)
    ung_vien = [n.lat for n in nhan if _vi_tri(lat, n.lat) is not None]
    if bien and _vi_tri(lat, bien) is not None:
        ung_vien.append(bien)
    if not ung_vien:
        return next(m for m, x in lat.items() if x.vi_tri == 0)
    return max(ung_vien, key=lambda m: lat[m].vi_tri)


def bao_cao(goc: Path, kiem_thu: Path, lat: str, hoan: list[Hoan] | None = None) -> BaoCao:
    """`hoan`: các dòng hoãn; không nêu thì đọc `dung/hoan.tsv` nằm cạnh `goc`."""
    ds_lat, loi_lat = doc_danh_sach_lat(goc / "danh-sach-lat.md")
    bc = BaoCao(lat=lat, do=list(loi_lat))
    if _vi_tri(ds_lat, lat) is None:
        bc.do.append(f"lát {lat} không có trong danh-sach-lat.md hoặc thuộc Bước 0")
        return bc
    moc = ds_lat[lat].vi_tri
    if hoan is None:
        hoan = doc_hoan(goc.parent / TEP_HOAN)[0]

    def da_toi(ma_lat: str) -> bool:
        v = _vi_tri(ds_lat, ma_lat)
        return v is not None and v <= moc

    bc.hoan = [h for h in hoan if not h.lat_ap() or da_toi(h.lat_ap())]

    def ho(chu: str, *cho_ho: tuple[str, str, str]) -> None:
        """Một chỗ thiếu bài hay thiếu nhãn: đỏ, trừ khi có dòng hoãn tha."""
        tha = dong_tha(hoan, *cho_ho)
        if tha:
            bc.hoan_da_dung.update(h.dong for h in tha)
        else:
            bc.do.append(chu)

    bai_cua_lat = {b: x.ma for x in ds_lat.values() for b in x.bai_nhanh}
    for k in doc_bang(goc / "bai-theo-ma.tsv"):
        bai_cua_lat[k["Mã bài"].strip()] = k["Lát việc"].strip()

    nhan, loi_nhan = doc_nhan(kiem_thu)
    bc.do += loi_nhan
    theo_ma_bai: dict[str, list[NhanBai]] = {}
    for n in nhan:
        theo_ma_bai.setdefault(n.ma_bai, []).append(n)
        if n.lat not in ds_lat:
            bc.do.append(f"{n.noi}: nhãn lát {n.lat} không có trong danh sách")
        elif n.ma_bai in bai_cua_lat and bai_cua_lat[n.ma_bai] != n.lat:
            bc.do.append(f"{n.noi}: {n.ma_bai} thuộc lát {bai_cua_lat[n.ma_bai]}, nhãn ghi {n.lat}")

    # bài nhanh của lát đã tới phải có thật
    for x in ds_lat.values():
        if x.vi_tri is not None and x.vi_tri <= moc:
            for b in x.bai_nhanh:
                if b not in theo_ma_bai:
                    ho(f"lát {x.ma}: bài {b} chưa có", ("bai", b, x.ma))

    def xet_muc(ten: str, ds_lat_muc: list[str], ds_bai: list[str], nhan_can: str, gia_tri) -> None:
        muc = ("cau" if nhan_can == "cau" else "nguyen_ly", str(gia_tri))
        if not ds_lat_muc:
            bc.do.append(f"{ten}: chưa có lát")
            return
        la = [m for m in ds_lat_muc if m not in ds_lat]
        if la:
            bc.do.append(f"{ten}: lát {', '.join(la)} không có trong danh sách")
            return
        if not ds_bai:
            bc.do.append(f"{ten}: chưa có bài")
            return
        if not any(da_toi(m) for m in ds_lat_muc):
            bc.chua_toi.append(ten)
            return
        bc.da_toi += 1
        for b in ds_bai:
            if b not in bai_cua_lat or not da_toi(bai_cua_lat[b]):
                continue  # bài nặng A, B hoặc bài của lát sau
            if b not in theo_ma_bai:
                ho(f"{ten}: bài {b} chưa có", ("bai", b, bai_cua_lat[b]), (*muc, bai_cua_lat[b]))
            elif not any(gia_tri in getattr(n, nhan_can) for n in theo_ma_bai[b]):
                ho(f"{ten}: bài {b} không mang nhãn {nhan_can}={gia_tri!r}", (*muc, bai_cua_lat[b]))

    for d in doc_bang(goc / "phu-cau-tra-loi.tsv"):
        so = d["Câu"].strip()
        xet_muc(f"câu {so}", tach(d["Lát việc"]), tach(d["Bài kiểm"]), "cau", int(so))
    for d in doc_bang(goc / "phu-nguyen-ly.tsv"):
        ma = d["Mã"].strip()
        xet_muc(ma, tach(d["Lát việc"]), tach(d["Bài mang nhãn"]), "nguyen_ly", ma)

    co_ma = {m for n in nhan for m in n.ma}
    for d in doc_bang(goc / "phu-tinh-nang.tsv"):
        ma = d["Mã"].strip()
        phan = next((v or "" for k, v in d.items() if k and k.startswith("Phần")), "").strip()
        if phan == "BỎ":
            continue
        ds = tach(d["Lát việc"])
        if len(ds) != 1 or ds[0] not in ds_lat:
            bc.do.append(f"mã {ma}: không có đúng một lát có thật ({d['Lát việc']!r})")
        elif not da_toi(ds[0]):
            bc.chua_toi.append(f"mã {ma}")
        else:
            bc.da_toi += 1
            if ma not in co_ma:
                ho(f"mã {ma}: lát {ds[0]} đã tới mà chưa có bài mang nhãn ma", ("tinh_nang", ma, ds[0]))

    for k in doc_bang(goc / "bai-theo-ma.tsv"):
        mb, ma, ml = k["Mã bài"].strip(), k["Mã LỚN"].strip(), k["Lát việc"].strip()
        if ml not in ds_lat:
            bc.do.append(f"{mb}: lát {ml} không có trong danh sách")
        elif not da_toi(ml):
            bc.chua_toi.append(mb)
        elif mb not in theo_ma_bai:
            ho(f"{mb}: lát {ml} đã tới mà bài chưa có", ("bai", mb, ml), ("tinh_nang", ma, ml))
        elif not any(ma in n.ma for n in theo_ma_bai[mb]):
            ho(f"{mb}: không mang nhãn ma={ma!r}", ("tinh_nang", ma, ml))
    return bc


def in_bao_cao(bc: BaoCao) -> str:
    dong = [f"Bảng phủ tới lát {bc.lat}: {bc.da_toi} mục đã tới, {len(bc.chua_toi)} mục chưa tới, "
            f"{len(bc.hoan)} mục hoãn, {len(bc.do)} chỗ đỏ."]
    dong += [f"  ĐỎ {d}" for d in bc.do]
    return "\n".join(dong)


def in_hoan_cua_lat(bc: BaoCao) -> list[str]:
    """Mỗi mục hoãn của lát `bc.lat` một dòng: loại, mã, lý do, câu cho phép, bao giờ làm lại."""
    return [f"  HOÃN {h.loai} {h.ma}{'' if h.lat_ap() else ' (mọi lát)'}: {h.ly_do} (câu {h.cau_cho_phep}; làm lại: {h.nang_cap})"
            for h in bc.hoan if h.lat_ap() in ("", bc.lat)]


def main(argv: list[str] | None = None) -> int:
    import argparse

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Bảng phủ của Zero")
    p.add_argument("--lat", help="lát hiện tại; mặc định suy từ nhãn bài")
    a = p.parse_args(argv)
    goc, kt = KHO / "goc", KHO / "kiem_thu"
    lat = a.lat or lat_hien_tai(goc, kt, os.environ.get("ZERO_LAT"))
    bc = bao_cao(goc, kt, lat)
    print(in_bao_cao(bc))
    return 1 if bc.do else 0


if __name__ == "__main__":
    sys.exit(main())
