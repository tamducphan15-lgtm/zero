"""Bộ gác chống lệch của Zero. Không gọi model, chỉ đọc tệp và hỏi git.

Tầng ghi (`gac_ghi`), chạy ở mỗi lần ghi vào git qua bài T1.10 của `kiem.py ghi`:
- vân tay: SHA-256 từng tệp trong `goc\\` so với `goc\\van-tay.txt`; sai, thừa, thiếu một tệp là đỏ;
- phiếu của phần code (từ Phần 1), tới lát hiện tại: đủ 11 mục đúng tên, đoạn trích nằm nguyên trong bản gốc, trích câu
  đã sửa thì phải trích cả câu sửa nó, mục 6 chép nguyên văn dòng của mọi mã LỚN và NHỎ từ `goc\\tinh-nang`,
  "mục N" trỏ tới mục có thật;
- tệp hoãn `dung\\hoan.tsv` (`kiem_hoan`): đúng khuôn, câu cho phép có thật, mã có thật và thuộc lát, không trùng,
  không thừa (thứ đã có bài mang nhãn thì phải gỡ dòng);
- phạm vi: tệp bị đụng so với mục 7 của phiếu ghi trong `phieu\\dang-lam.md` (đọc bản đã ghi vào git).
  Lần ghi chỉ gồm tệp của điều phối (`TEP_DIEU_PHOI`, tức cả `phieu\\` trừ bàn giao của lát) và/hoặc tệp dưới
  `bo_bai\\`, `thu\\` (phiên viết bài kiểm, phiên thử) thì cho qua. Lần ghi trộn tệp của điều phối với tệp của lát là đỏ.

Tầng lat (`gac_lat`): thêm bảng phủ của `dung\\phu.py` và nhãn của chính lát đó: mọi câu, mã Nguyên lý
của lát đã có bài gắn nhãn, mỗi mã LỚN có phép thử riêng. Lần ghi của lát (lời bắt đầu bằng mã lát) mà đụng
tệp của điều phối hoặc `bo_bai\\` là đỏ.

Tệp hoãn: thứ điều phối ghi trong `dung\\hoan.tsv` (lát, câu, mã Nguyên lý, mã tính năng, bài) thì chưa đòi bài,
chưa đòi nhãn ở cả hai tầng; bảng phủ đếm thành "mục hoãn". Chỉ điều phối ghi tệp này, mỗi dòng phải nêu câu
trả lời của chủ dự án cho phép hoãn và bao giờ làm lại. Không có tệp: không hoãn gì.

Xem riêng: `uv run dung\\gac.py ghi`, `uv run dung\\gac.py lat 1.2`.
"""

from __future__ import annotations

import fnmatch
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

KHO = Path(__file__).resolve().parents[1]
if str(KHO) not in sys.path:
    sys.path.insert(0, str(KHO))

from dung import phu  # noqa: E402

TEN_MUC = {
    1: "Mục tiêu", 2: "Kết quả phải có", 3: "Làm cụ thể", 4: "Câu trả lời của anh áp dụng",
    5: "Đoạn Nguyên lý áp dụng", 6: "Mã tính năng", 7: "Tệp được đụng, tệp được đọc",
    8: "Bài kiểm phải xanh", 9: "Không làm trong lát này", 10: "Bàn giao của lát trước",
    11: "Bàn giao của lát này",
}
GACH = str.maketrans({"—": "-", "–": "-"})  # gạch dài và gạch nối thành gạch ngắn
TEP_TRICH = {4: "phong-van.md", 5: "nguyen-ly-ban-goc.md"}
_DAU_MUC = re.compile(r"^## (\d+)\. (.*)$", re.M)
_TEN_PHIEU = re.compile(r"phieu-(\d+)-(\d+)-[\w-]*\.md")
_DA_SUA = re.compile(r"\[Đã sửa hoặc làm rõ ở câu ([^\]]*)\]")
_DONG_MA = re.compile(r"^\|[ \t]*(\d\d\.\d+)[ \t]*\|[ \t]*(LỚN|NHỎ)[ \t]*\|.*$", re.M)
# Tệp chỉ phiên điều phối (và người kiểm) ghi (quyết định 15/12/2026): mọi tệp dưới phieu/, trừ bàn giao của lát.
# Lần ghi của lát mà đụng một tệp trong đây, hoặc đụng bo_bai/: tầng lat đỏ.
TEP_DIEU_PHOI = ("phieu/", "goc/", "dung/van_tay_duyet.txt", phu.TEP_HOAN, ".gitattributes")
BAN_GIAO_CUA_LAT = "phieu/ban-giao-*.md"  # nằm dưới phieu/ nhưng thuộc lát
# Phiên viết bài kiểm và phiên thử, không phải lát code. Lần ghi chỉ gồm tệp ở đây và tệp của điều phối: tầng ghi cho qua.
THU_MUC_NGOAI_LAT = ("bo_bai/", "thu/")


def doc(tep: Path) -> str:
    return tep.read_bytes().decode("utf-8").replace("\r\n", "\n")


# ---------- vân tay bản gốc ----------


def kiem_van_tay_goc(goc: Path) -> list[str]:
    ban = goc / "van-tay.txt"
    if not ban.is_file():
        return ["goc/van-tay.txt: chưa có bản vân tay"]
    ghi: dict[str, str] = {}
    for dong in doc(ban).splitlines():
        if dong.strip():
            h, _, t = dong.partition(" *./")
            ghi[t.strip()] = h.strip()
    hien = {p.relative_to(goc).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(goc.rglob("*")) if p.is_file() and p != ban}
    loi = []
    for t in sorted(set(ghi) | set(hien)):
        if t not in hien:
            loi.append(f"goc/{t}: có trong bản vân tay mà không còn")
        elif t not in ghi:
            loi.append(f"goc/{t}: tệp lạ, không có trong bản vân tay")
        elif hien[t] != ghi[t]:
            loi.append(f"goc/{t}: khác bản đã ghi vân tay")
    return loi


# ---------- phiếu việc ----------


def tach_muc(van: str) -> dict[int, tuple[str, str]]:
    """Số mục sang (tên mục, thân mục). Dòng trích bắt đầu bằng `>` nên không bị coi là đầu mục."""
    dau = list(_DAU_MUC.finditer(van))
    muc: dict[int, tuple[str, str]] = {}
    for i, m in enumerate(dau):
        het = dau[i + 1].start() if i + 1 < len(dau) else len(van)
        muc.setdefault(int(m.group(1)), (m.group(2).strip(), van[m.end():het]))
    return muc


def kiem_khuon(van: str) -> list[str]:
    muc = tach_muc(van)
    loi = []
    for so, ten in TEN_MUC.items():
        if so not in muc:
            loi.append(f"thiếu mục {so} ({ten})")
        elif muc[so][0] != ten:
            loi.append(f"mục {so} phải tên là {ten!r}, đang là {muc[so][0]!r}")
        elif not muc[so][1].strip():
            loi.append(f"mục {so} ({ten}) trống")
    thu_tu = [int(m.group(1)) for m in _DAU_MUC.finditer(van)]
    if not loi and thu_tu != list(TEN_MUC):
        loi.append("các mục phải theo thứ tự 1 tới 11, không lặp, không thừa")
    return loi


def doan_trich(than: str) -> list[str]:
    """Các đoạn trích của một mục, đã bỏ dấu `> ` đầu dòng."""
    kq, dang = [], []
    for dong in than.split("\n") + [""]:
        if dong.startswith(">"):
            dang.append(dong[2:] if dong.startswith("> ") else dong[1:])
        elif dang:
            kq.append("\n".join(dang))
            dang = []
    return kq


def _so_cau(doan: str) -> int | None:
    m = re.match(r"(\d+)\. ", doan)
    return int(m.group(1)) if m else None


def kiem_trich(van: str, goc: Path) -> list[str]:
    """Đoạn trích phải là những dòng liền nhau, đủ dòng, của tệp gốc; chỉ gạch dài được đổi."""
    da_doc: dict[Path, str] = {}

    def goc_cua(tep: Path) -> str:
        if tep not in da_doc:
            da_doc[tep] = "\n" + doc(tep).translate(GACH) + "\n" if tep.is_file() else ""
        return da_doc[tep]

    loi = []
    for so, (_, than) in tach_muc(van).items():
        tep_ds = [goc / TEP_TRICH[so]] if so in TEP_TRICH else sorted(goc.rglob("*.md"))
        for doan in doan_trich(than):
            if any("\n" + doan.translate(GACH) + "\n" in goc_cua(t) for t in tep_ds):
                continue
            ten = f"câu {_so_cau(doan)}" if so == 4 and _so_cau(doan) else repr(doan[:50])
            loi.append(f"mục {so}: đoạn trích {ten} không nằm nguyên trong bản gốc")
    return loi


def kiem_cau_da_sua(van: str) -> list[str]:
    dau = {}
    for doan in doan_trich(tach_muc(van).get(4, ("", ""))[1]):
        if _so_cau(doan):
            dau[_so_cau(doan)] = doan.split("\n")[0]
    loi = []
    for so, dong in dau.items():
        m = _DA_SUA.search(dong)
        for n in re.findall(r"\d+", m.group(1)) if m else []:
            if int(n) not in dau:
                loi.append(f"mục 4: trích câu {so} đã được sửa mà thiếu câu {n}")
    return loi


def ma_cua_lat(goc: Path, lat: str) -> list[tuple[str, str, str]]:
    """Mã LỚN và NHỎ mà hai bảng phủ gắn vào lát: (mã, cỡ, tên)."""
    kq = []
    for tep, co, cot in (("phu-tinh-nang.tsv", "LỚN", "Tính năng cũ"), ("phu-tinh-nang-nho.tsv", "NHỎ", "Tính năng nhỏ")):
        for d in phu.doc_bang(goc / tep):
            phan = next((v or "" for k, v in d.items() if k and k.startswith("Phần")), "").strip()
            if phan != "BỎ" and lat in phu.tach(d.get("Lát việc")):
                kq.append((d["Mã"].strip(), co, (d.get(cot) or "").strip()))
    return kq


def dong_danh_muc(goc: Path) -> dict[str, str]:
    """Mã sang nguyên văn dòng của mã đó trong `goc\\tinh-nang\\*.md`, gạch dài đã đổi thành gạch ngắn."""
    kq: dict[str, str] = {}
    for tep in sorted((goc / "tinh-nang").glob("*.md")):
        for m in _DONG_MA.finditer(doc(tep).translate(GACH)):
            kq.setdefault(m.group(1), m.group(0).rstrip())
    return kq


def kiem_dong_danh_muc(van: str, lat: str, goc: Path) -> list[str]:
    """Mục 6 phải chép nguyên văn dòng của mọi mã LỚN và NHỎ của lát từ `goc\\tinh-nang`; khác một chữ là đỏ."""
    than = tach_muc(van).get(6, ("", ""))[1]
    thay = {m.group(1): m.group(0).rstrip().translate(GACH) for m in _DONG_MA.finditer(than)}
    can = ma_cua_lat(goc, lat)
    goc_dong = dong_danh_muc(goc) if can else {}
    loi = []
    for ma, co, _ in can:
        dung = goc_dong.get(ma)
        if dung is None:
            loi.append(f"mục 6: mã {co} {ma} không có dòng nào trong goc/tinh-nang")
        elif _DONG_MA.match(dung).group(2) != co:
            loi.append(f"mục 6: mã {ma} là {_DONG_MA.match(dung).group(2)} trong goc/tinh-nang mà bảng phủ ghi {co}")
        elif ma not in thay:
            loi.append(f"mục 6: thiếu dòng danh mục của mã {co} {ma}")
        elif thay[ma] != dung:
            i = next((i for i, (a, b) in enumerate(zip(thay[ma], dung)) if a != b), min(len(thay[ma]), len(dung)))
            loi.append(f"mục 6: dòng của mã {ma} khác nguyên văn goc/tinh-nang, từ chỗ {dung[max(0, i - 15):i + 15]!r}")
    loi += [f"mục 6: mã {ma} không được bảng phủ gắn vào lát {lat}" for ma in thay if ma not in {c[0] for c in can}]
    return loi


def tep_phieu(thu_muc: Path, lat: str) -> Path | None:
    a, _, b = lat.partition(".")
    ds = sorted(thu_muc.glob(f"phieu-{a}-{b}-*.md"))
    return ds[0] if ds else None


def _co_muc(van: str, so: int) -> bool:
    return re.search(rf"^#+ {so}[. ]", van, re.M) is not None


def kiem_so_muc(van: str, lat: str, thu_muc: Path, goc: Path) -> list[str]:
    """Mọi chỗ ghi "mục N" phải trỏ tới mục có thật: của phiếu này, phiếu khác, hay tệp gốc được nêu."""
    loi = []
    for dong in van.split("\n"):
        if dong.startswith(">"):
            continue  # chữ của bản gốc, "mục" ở đó là mục của tài liệu khác
        for m in re.finditer(r"mục (\d+)((?:(?:,| và| tới) (?:mục )?\d+)*)", dong):
            ds = [int(m.group(1))] + [int(x) for x in re.findall(r"\d+", m.group(2))]
            truoc, sau = dong[:m.start()], dong[m.end():]
            khac = re.match(r"\s*(?:của |ở |trong )?phiếu (\d+\.\d+)", sau)
            tep_goc = re.search(r"`goc[\\/]([^`]+\.md)`\s*$", truoc)
            if re.match(r"\s*(?:của )?(?:trang )?Nền kỹ thuật", sau):
                dich, ten = goc / "goc-ky-thuat.md", "goc/goc-ky-thuat.md"
            elif tep_goc:
                ten = "goc/" + tep_goc.group(1).replace("\\", "/")
                dich = goc / tep_goc.group(1).replace("\\", "/")
            elif khac and khac.group(1) != lat:
                dich, ten = tep_phieu(thu_muc, khac.group(1)), f"phiếu {khac.group(1)}"
            else:
                dich, ten = None, "phiếu này"
            if ten != "phiếu này" and (dich is None or not dich.is_file()):
                loi.append(f"\"{m.group(0)}\" trỏ tới {ten}, không có tệp đó")
                continue
            dich_van = van if dich is None else doc(dich)
            for so in ds:
                co = so in tach_muc(dich_van) if ten.startswith("phiếu") else _co_muc(dich_van, so)
                if not co:
                    loi.append(f"\"mục {so}\" trỏ tới {ten}, không có mục đó")
    return loi


def kiem_van_phieu(van: str, lat: str, thu_muc: Path, goc: Path) -> list[str]:
    return (kiem_khuon(van) + kiem_trich(van, goc) + kiem_cau_da_sua(van)
            + kiem_dong_danh_muc(van, lat, goc) + kiem_so_muc(van, lat, thu_muc, goc))


def kiem_phieu(tep: Path, goc: Path) -> list[str]:
    m = _TEN_PHIEU.fullmatch(tep.name)
    if not m:
        return [f"{tep.name}: tên phiếu phải có dạng phieu-<phần>-<lát>-<tên>.md"]
    return [f"{tep.name}: {d}" for d in kiem_van_phieu(doc(tep), f"{m.group(1)}.{m.group(2)}", tep.parent, goc)]


# ---------- phạm vi tệp ----------


def pham_vi(van_phieu: str) -> list[str]:
    """Các đường dẫn ở phần "Được đụng" của mục 7, gạch chéo xuôi."""
    m = re.search(r"\*\*Được đụng\*\*(.*?)(?=\n\*\*|\Z)", tach_muc(van_phieu).get(7, ("", ""))[1], re.S)
    return [x.replace("\\", "/") for x in re.findall(r"`([^`]+)`", m.group(1))] if m else []


def _trong(tep: str, mau: str) -> bool:
    return tep.startswith(mau.rstrip("/") + "/") or (not mau.endswith("/") and fnmatch.fnmatchcase(tep, mau))


def _git(kho: Path, *lenh: str) -> str:
    kq = subprocess.run(["git", "-C", str(kho), "-c", "core.quotepath=false", *lenh], capture_output=True, check=True)
    return kq.stdout.decode("utf-8", errors="replace")


def cua_dieu_phoi(tep: str) -> bool:
    return not _trong(tep, BAN_GIAO_CUA_LAT) and any(_trong(tep, mau) for mau in TEP_DIEU_PHOI)


def ngoai_lat(tep: str) -> bool:
    """Tệp của điều phối, của phiên viết bài kiểm hay phiên thử: không phải code của lát."""
    return cua_dieu_phoi(tep) or any(_trong(tep, mau) for mau in THU_MUC_NGOAI_LAT)


def _ds(kho: Path, *lenh: str) -> set[str]:
    return {d.strip() for d in _git(kho, *lenh).splitlines() if d.strip()}


def tep_dang_doi(kho: Path) -> tuple[set[str], set[str]]:
    """(tệp đã add, mọi tệp đã đổi mà chưa ghi: đã add, sửa chưa add, tệp mới chưa add)."""
    add = _ds(kho, "diff", "--name-only", "--cached")
    return add, add | _ds(kho, "diff", "--name-only") | _ds(kho, "ls-files", "--others", "--exclude-standard")


def tep_lan_ghi_cua_lat(kho: Path, lat: str) -> set[str]:
    """Tệp của mọi lần ghi có lời bắt đầu bằng `<lát>:`."""
    ds: set[str] = set()
    for khuc in _git(kho, "log", "--name-only", "--format=%x01%s").split("\x01"):
        dong = [d.strip() for d in khuc.splitlines() if d.strip()]
        if dong and dong[0].startswith(lat + ":"):
            ds |= set(dong[1:])
    return ds


def _da_ghi(kho: Path, tep: Path) -> str:
    """Chữ của tệp ở lần ghi gần nhất: phiên con sửa phiếu trong thư mục làm việc thì không nới được mục 7."""
    try:
        return _git(kho, "show", f"HEAD:{tep.relative_to(kho).as_posix()}").replace("\r\n", "\n")
    except (OSError, ValueError, subprocess.CalledProcessError):
        return doc(tep)


def kiem_pham_vi(kho: Path, lat: str | None = None) -> list[str]:
    """Phiếu đang làm: lát được nêu, không thì phiếu ghi trong phieu\\dang-lam.md. Không có thì không xét.

    Tầng ghi (không nêu lát): lần ghi chỉ gồm tệp của điều phối, `bo_bai\\`, `thu\\` thì cho qua, không xét mục 7.
    Lần ghi là phần đã add; chưa add gì thì là mọi tệp đang đổi. Còn lại thì xét mục 7, và tệp của điều phối
    đi chung với tệp của lát là đỏ dù mục 7 có nêu.
    Tầng lat: lần ghi của lát mà đụng tệp của điều phối hoặc `bo_bai\\` là đỏ, dù mục 7 có nêu.
    Bàn giao `ban-giao-N-M.md`, bàn giao và thư mục thử của phiên nối (`ban-giao-N-Mb.md`, `thu\\N-Mb\\`) luôn thuộc lát.
    """
    dang = kho / "phieu" / "dang-lam.md"
    if lat:
        tep = tep_phieu(kho / "phieu", lat)
    elif dang.is_file():
        m = _TEN_PHIEU.search(doc(dang))
        tep = kho / "phieu" / m.group(0) if m else None
        if tep is None or not tep.is_file():
            return ["phạm vi: phieu/dang-lam.md không nêu tên một phiếu có thật"]
    else:
        return []
    if tep is None:
        return [f"phạm vi: lát {lat} chưa có phiếu"]
    a, b = _TEN_PHIEU.fullmatch(tep.name).groups()
    try:
        add, doi = tep_dang_doi(kho)
        cua_lat = tep_lan_ghi_cua_lat(kho, lat) if lat else set()
    except (OSError, subprocess.CalledProcessError) as e:
        return [f"phạm vi: không hỏi được git ({e})"]
    if not lat and doi and all(ngoai_lat(t) for t in (add or doi)):
        return []
    cho = pham_vi(_da_ghi(kho, tep)) + [f"phieu/ban-giao-{a}-{b}.md", f"phieu/ban-giao-{a}-{b}[a-z].md",
                                        f"thu/{a}-{b}[a-z]/*"]
    if lat:
        pham = sorted(t for t in cua_lat if cua_dieu_phoi(t) or _trong(t, "bo_bai/"))
        loi = [f"phạm vi: lần ghi của lát {lat} đụng tệp của điều phối: {t}" for t in pham]
    else:
        pham = sorted(t for t in doi if cua_dieu_phoi(t))
        loi = [f"phạm vi: {t} là tệp của điều phối, không ghi chung với tệp của lát {a}.{b}" for t in pham]
    return loi + [f"phạm vi: {t} nằm ngoài mục 7 của phiếu {a}.{b}" for t in sorted(doi | cua_lat)
                  if t not in pham and not any(_trong(t, mau) for mau in cho)]


# ---------- nhãn của lát ----------


def dong_lat(goc: Path, lat: str) -> list[str] | None:
    """Tám ô của dòng lát trong danh-sach-lat.md."""
    for dong in doc(goc / "danh-sach-lat.md").splitlines():
        if re.match(rf"^\|\s*{re.escape(lat)}\s*\|", dong):
            o = [x.strip() for x in dong.strip().strip("|").split("|")]
            return o if len(o) == 8 else None
    return None


def cau_cua_dong(o: list[str]) -> list[int]:
    return [int(x) for x in phu.tach(o[2]) if x.isdigit()]


def nguyen_ly_cua_dong(o: list[str]) -> list[str]:
    return re.findall(r"[PCF]\d+(?:\.\d+)?", o[3])


def _nhan_thieu(o: list[str], nhan: list, lat: str) -> list[tuple[str, tuple[str, str, str]]]:
    """Chỗ thiếu nhãn của một dòng lát: (lời báo, chỗ hở để tệp hoãn so). `nhan`: nhãn của các bài thuộc lát."""
    lon = re.findall(r"\d\d\.\d+", o[4])
    kq = [(f"lát {lat}: câu {c} chưa có bài gắn nhãn", ("cau", str(c), lat))
          for c in cau_cua_dong(o) if not any(c in n.cau for n in nhan)]
    if "chung của phần" not in o[3]:
        kq += [(f"lát {lat}: {m} chưa có bài gắn nhãn", ("nguyen_ly", m, lat)) for m in nguyen_ly_cua_dong(o)
               if not any(m in n.nguyen_ly for n in nhan)]
    kq += [(f"lát {lat}: mã LỚN {m} chưa có phép thử riêng (một bài chỉ mang mã LỚN này)", ("tinh_nang", m, lat))
           for m in lon if not any(set(n.ma) & set(lon) == {m} for n in nhan)]
    return kq


def nhan_cua_lat(goc: Path, kiem_thu: Path, lat: str) -> list[str]:
    """Mỗi câu, mỗi mã Nguyên lý của lát phải có bài của lát mang nhãn; mỗi mã LỚN có phép thử riêng.

    Thứ có dòng trong tệp hoãn (`dung\\hoan.tsv` nằm cạnh `goc`) thì chưa đòi.
    """
    o = dong_lat(goc, lat)
    if o is None:
        return [f"lát {lat}: không có dòng đủ 8 cột trong danh-sach-lat.md"]
    hoan = phu.doc_hoan(goc.parent / phu.TEP_HOAN)[0]
    nhan = [n for n in phu.doc_nhan(kiem_thu)[0] if n.lat == lat]
    return [chu for chu, cho_ho in _nhan_thieu(o, nhan, lat) if not phu.dong_tha(hoan, cho_ho)]


# ---------- tệp hoãn ----------


def _moi_dong_lat(goc: Path) -> dict[str, list[str]]:
    """Mã lát sang tám ô của dòng lát, cho mọi lát của phần code."""
    kq: dict[str, list[str]] = {}
    for dong in doc(goc / "danh-sach-lat.md").splitlines():
        m = re.match(r"^\|\s*([1-9]\d*\.\d+)\s*\|", dong)
        o = [x.strip() for x in dong.strip().strip("|").split("|")]
        if m and len(o) == 8:
            kq.setdefault(m.group(1), o)
    return kq


def _lat_cua_ma(goc: Path, dong: dict[str, list[str]]) -> dict[str, dict[str, set[str]]]:
    """Loại sang mã sang các lát mà mã đó thuộc về, theo bảng phủ và danh-sach-lat.md."""
    kq: dict[str, dict[str, set[str]]] = {loai: {} for loai in phu.LOAI_HOAN}

    def them(loai: str, ma: str, ds_lat: list[str]) -> None:
        kq[loai].setdefault(ma.strip(), set()).update(ds_lat)

    for lat, o in dong.items():
        them("lat", lat, [lat])
        for c in cau_cua_dong(o):
            them("cau", str(c), [lat])
        for m in nguyen_ly_cua_dong(o):
            them("nguyen_ly", m, [lat])
        for b in phu.tach(o[6]):
            them("bai", b, [lat])
    for d in phu.doc_bang(goc / "phu-cau-tra-loi.tsv"):
        them("cau", d["Câu"], phu.tach(d["Lát việc"]))
    for d in phu.doc_bang(goc / "phu-nguyen-ly.tsv"):
        them("nguyen_ly", d["Mã"], phu.tach(d["Lát việc"]))
    for tep in ("phu-tinh-nang.tsv", "phu-tinh-nang-nho.tsv"):
        for d in phu.doc_bang(goc / tep):
            them("tinh_nang", d["Mã"], phu.tach(d.get("Lát việc")))
    for d in phu.doc_bang(goc / "bai-theo-ma.tsv"):
        them("bai", d["Mã bài"], phu.tach(d["Lát việc"]))
    return kq


def kiem_hoan(kho: Path) -> list[str]:
    """Luật giữ cho tệp hoãn không thành lỗ. Không có tệp, hay tệp chỉ có dòng tiêu đề: không có gì để xét.

    Đỏ khi: sai khuôn, thiếu câu cho phép hay thiếu lời hẹn làm lại (`phu.doc_hoan`); câu cho phép không có trong
    `goc\\phong-van.md`; mã không có trong bảng phủ, danh sách lát, hoặc không thuộc lát ghi ở cột lat; dòng bị dòng
    khác trùm; và hoãn thừa: dòng không còn tha chỗ hở nào, kể cả khi xét tới lát cuối, vì thứ nó hoãn đã có bài mang nhãn.
    """
    goc, kiem_thu = kho / "goc", kho / "kiem_thu"
    hoan, loi = phu.doc_hoan(kho / phu.TEP_HOAN)
    if hoan:
        cau_that = set(re.findall(r"^(\d+)\. ", doc(goc / "phong-van.md"), re.M))
        dong = _moi_dong_lat(goc)
        lat_cua = _lat_cua_ma(goc, dong)
        hong: set[int] = set()

        def sai(h: phu.Hoan, chu: str) -> None:
            hong.add(h.dong)
            loi.append(f"dòng {h.dong} ({h.loai} {h.ma}): {chu}")

        for h in hoan:
            for c in phu.tach(h.cau_cho_phep) or [""]:
                if not c.isdigit():
                    sai(h, f"cột cau_cho_phep phải là số câu trả lời, đang là {h.cau_cho_phep!r}")
                elif c not in cau_that:
                    sai(h, f"câu {c} không có trong goc/phong-van.md")
            if h.ma not in lat_cua[h.loai]:
                sai(h, f"mã {h.ma} không có trong bảng phủ hay danh-sach-lat.md")
            elif h.lat and h.lat not in dong:
                sai(h, f"lát {h.lat} không có trong danh-sach-lat.md")
            elif h.lat and h.lat not in lat_cua[h.loai][h.ma]:
                sai(h, f"mã {h.ma} không thuộc lát {h.lat}")
            trum = [k for k in hoan if k is not h and h.lat and (
                (k.loai == "lat" and h.loai != "lat" and k.ma == h.lat) or (k.loai, k.ma, k.lat) == (h.loai, h.ma, ""))]
            if trum:
                sai(h, f"trùng với dòng {trum[0].dong}, dòng đó đã trùm dòng này")
        # Hoãn thừa: xét bảng phủ tới lát cuối và nhãn của từng lát; dòng không tha chỗ hở nào thì phải gỡ.
        ds_lat = phu.doc_danh_sach_lat(goc / "danh-sach-lat.md")[0]
        cuoi = max((x for x in ds_lat.values() if x.vi_tri is not None), key=lambda x: x.vi_tri).ma
        dung = set(phu.bao_cao(goc, kiem_thu, cuoi, hoan).hoan_da_dung)
        nhan = phu.doc_nhan(kiem_thu)[0]
        for lat, o in dong.items():
            for _, cho_ho in _nhan_thieu(o, [n for n in nhan if n.lat == lat], lat):
                dung.update(h.dong for h in phu.dong_tha(hoan, cho_ho))
        for h in hoan:
            if h.dong not in dung and h.dong not in hong:
                loi.append(f"dòng {h.dong} ({h.loai} {h.ma}): hoãn thừa, gỡ dòng (thứ này đã có bài mang nhãn, không còn gì để hoãn)")
    return [f"tệp hoãn {phu.TEP_HOAN}: {d}" for d in loi]


# ---------- hai tầng ----------


def _phieu_theo_lat(kho: Path, lat: str | None) -> tuple[list[Path], list[Path]]:
    """Chia phiếu của phần code thành (đã tới, chưa tới) theo thứ tự lát, như bảng phủ của lát 1.1.

    Lát hiện tại: lát được nêu, không thì lát lớn nhất mà một bài đang mang nhãn (hoặc ZERO_LAT).
    Phiếu Bước 0 theo mẫu khác, không xét. Phiếu của lát không có trong danh sách thì xét luôn.
    """
    ds_lat, _ = phu.doc_danh_sach_lat(kho / "goc" / "danh-sach-lat.md")
    hien = lat or phu.lat_hien_tai(kho / "goc", kho / "kiem_thu", os.environ.get("ZERO_LAT"))
    moc = ds_lat[hien].vi_tri if hien in ds_lat and ds_lat[hien].vi_tri is not None else None
    toi, chua = [], []
    for tep in sorted((kho / "phieu").glob("phieu-*.md")):
        m = _TEN_PHIEU.fullmatch(tep.name)
        if m and int(m.group(1)) == 0:
            continue
        x = ds_lat.get(f"{m.group(1)}.{m.group(2)}") if m else None
        sau = x is not None and x.vi_tri is not None and moc is not None and x.vi_tri > moc
        (chua if sau else toi).append(tep)
    return toi, chua


def phieu_chua_toi(kho: Path, lat: str | None = None) -> list[str]:
    """Chỗ sai trong phiếu của lát chưa tới: chưa đỏ, nhưng sẽ đỏ khi lát đó mở. Điều phối sinh lại phiếu."""
    return [d for tep in _phieu_theo_lat(kho, lat)[1] for d in kiem_phieu(tep, kho / "goc")]


def gac_ghi(kho: Path, lat: str | None = None) -> list[str]:
    goc = kho / "goc"
    loi = [f"vân tay: {d}" for d in kiem_van_tay_goc(goc)]
    for tep in _phieu_theo_lat(kho, lat)[0]:
        loi += [f"phiếu: {d}" for d in kiem_phieu(tep, goc)]
    return loi + kiem_hoan(kho) + kiem_pham_vi(kho, lat)


def gac_lat(kho: Path, lat: str) -> list[str]:
    loi = gac_ghi(kho, lat)
    loi += [f"bảng phủ: {d}" for d in phu.bao_cao(kho / "goc", kho / "kiem_thu", lat).do]
    return loi + nhan_cua_lat(kho / "goc", kho / "kiem_thu", lat)


def main(argv: list[str] | None = None) -> int:
    import argparse

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Bộ gác chống lệch của Zero")
    p.add_argument("tang", choices=("ghi", "lat"))
    p.add_argument("ma_lat", nargs="?")
    a = p.parse_args(argv)
    if a.tang == "lat" and not a.ma_lat:
        p.error("tầng lat cần mã lát, ví dụ: lat 1.2")
    loi = gac_lat(KHO, a.ma_lat) if a.tang == "lat" else gac_ghi(KHO)
    for d in phieu_chua_toi(KHO, a.ma_lat):
        print(f"CHƯA TỚI, sẽ đỏ khi mở lát: {d}")
    for d in loi:
        print(f"ĐỎ {d}")
    print(f"Bộ gác tầng {a.tang}: {'xanh' if not loi else f'đỏ, {len(loi)} chỗ'}.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
