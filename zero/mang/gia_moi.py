"""Nói giá mới một lần, mọi nơi cùng đổi. Người vừa nói "Muối Mây lên 42 nghìn", hay một tài liệu mới vừa vào Wiki: tìm mọi chỗ của tiệm còn ghi số cũ (bảng giá, tài liệu của bot, thực đơn, Wiki, trí nhớ, câu bot đã học), để người bấm một lần là đổi hết, bấm một lần nữa là về hết như cũ.

Không hỏi model: đọc số bằng `so_gia.py`, so theo (món, cỡ), giờ mở và đóng cửa, phí giao. Tự tích sẵn chỉ những chỗ đang ghi đúng số cũ của đúng thứ đó. Khác một chút là để riêng cho người quyết.
Bài đăng, mẫu tin, tờ rơi cũng được tìm, dù tên tệp không nói gì tới giá: chỗ nào còn số cũ mà không đổi thì phải kể ra, không im lặng.
Đổi được hết hoặc không đổi gì: một tệp đang mở ở Excel mà các tệp khác đã đổi thì tiệm có hai giá."""
import asyncio
import hashlib
import io
import json
import re
import zipfile
from bisect import bisect_right
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from functools import lru_cache
from html import unescape
from pathlib import Path

from fastapi import APIRouter, Body, Depends
from lxml import etree

from .. import doc_vp, ghi_chu, ghi_vp, kho, kiem_khach, nhat_ky, so_gia, tai_lieu
from ..duong import ai, bo, can
from ..loi import Loi
from . import bot_khach, cong_su, don_khach, khach, tep, tri_nho, wiki

# gia_moi: điều vừa nói là đổi, mỗi câu trả lời một dòng. doi: [{loai, ten, co, moi, cu: [các số cũ], nguon, cau, tu, ngay}]. gia_da_doi: một lần bấm. nd: {cho, doi} để vẽ lại thẻ, `goc` là điều đã đổi; lui: đủ để đưa hết về như cũ. Chốt ở phiếu sau khi nạp cũng ghi vào đây, mã là mã của lần chốt.
BANG = ["""CREATE TABLE gia_moi(tin TEXT PRIMARY KEY, nguoi TEXT NOT NULL, doi TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE gia_da_doi(ma TEXT PRIMARY KEY, tin TEXT NOT NULL, nguoi TEXT NOT NULL, nd TEXT NOT NULL, lui TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX gia_da_doi_theo_tin ON gia_da_doi(tin)"""]
_LA_BANG_GIA = re.compile(r"bang gia|thuc don|menu|gia ban|price")
_BO_QUA = re.compile(r"\b(?:cu|old|nhap|sao luu|backup|copy|ban sao|tet|khuyen mai|si|grab\w*|shopee\w*|19\d\d|20\d\d)\b")  # "Bảng giá cũ 2024", "Bảng giá Tết" là thứ khác
_DA_CHOT = re.compile(r"\b(?:don|hoa don|phieu|bien ban|hop dong|bao gia|so quy|cong no|nhat ky|lich su|doanh thu|bao cao|ke toan)\b")  # giấy tờ ghi chuyện đã xảy ra: đổi giá không có nghĩa là sửa nó
_CHU = {".md", ".markdown", ".txt", ".html", ".htm", ".csv", ".tsv"}
_DOC = _CHU | {".xlsx", ".xlsm", ".docx", ".pdf"}
_CHU_CHAY = _CHU - {".csv", ".tsv"} | {".docx"}
TRAN_CO, TRAN_TEP = 5 * 1024 * 1024, 60
CON_HOI = timedelta(days=1)  # câu trả lời cũ hơn chừng này mà chưa từng có thẻ thì thôi: số trong tiệm hôm nay không còn là "số cũ" của câu đó
_CO_GI = re.compile(r"\d")


@dataclass
class Tim:
    """Một con số tìm thấy ở một nơi của tiệm."""
    noi: str  # tep | nho | hoc
    ma: str  # đường dẫn, mã điều, mã câu đã học
    so: so_gia.So
    dong: str  # cả dòng chứa nó, để người đọc
    a: int  # con số nằm ở đâu trong `dong`
    z: int
    cho: str  # "dòng 4", "ô C5"
    vi_tri: tuple = ()  # để ghi: (đầu, cuối) trong chữ của tệp, hay (trang, dòng, cột) của Excel, hay (đoạn, đầu, cuối) của Word
    khong_sua: str = ""  # vì sao Zero không tự sửa được chỗ này
    phu: str = ""  # tệp không phải bảng giá, chỉ có nhắc tới món: "chu" là bài đăng, mẫu tin; "chot" là giấy tờ đã chốt


# ---------- đọc từng loại tệp ----------
@lru_cache(200)
def _chu_tep(p: Path, _moc: str) -> tuple[str, str]:
    return tep._giai(p.read_bytes())


def _dong_bang(chu: str) -> Iterator[tuple[int, str]]:
    a = 0
    for d in chu.split("\n"):
        yield a, d.rstrip("\r")
        a += len(d) + 1


def _o_cua_dong(d: str, dau: str) -> list[tuple[int, str]]:
    """Các ô của một dòng bảng viết bằng chữ: (chỗ bắt đầu, chữ)."""
    ra, a = [], 0
    for x in d.split(dau):
        ra.append((a + len(x) - len(x.lstrip()), x.strip()))
        a += len(x) + 1
    return ra


def _trong_van(chu: str, mon: so_gia.SoMon, chu_de: str = "", la_wiki: bool = False) -> Iterator[tuple[so_gia.So, int, str, int]]:
    """Tệp chữ, ghi chú: (con số, đầu dòng, dòng, dòng thứ mấy). Phần nguồn, ý đã gạch, mục "Mâu thuẫn" và mục nói là hết áp dụng thì bỏ qua: đó là chuyện cũ được giữ lại để tra."""
    muc, bo_, bang, dau_trang = chu_de, False, [], chu.startswith("---\n")

    def xa_bang():
        hang = [_o_cua_dong(d, "\t" if "\t" in d else "|") for _, _, d in bang]
        for r, c, s in so_gia.gia_trong_bang([[x for _, x in h] for h in hang], mon):
            i, a, d = bang[r]
            o = hang[r][c][0]
            yield replace(s, a=s.a + o, z=s.z + o), a, d, i
        bang.clear()
    for i, (a, d) in enumerate(_dong_bang(chu), 1):
        if dau_trang:
            dau_trang = i == 1 or d.strip() != "---"
            continue
        if d.count("|") > 1 or "\t" in d.strip():
            if not bo_:
                bang.append((i, a, d))
            continue
        yield from xa_bang()
        if m := re.match(r"#{1,6}\s+(.+)", d):
            muc, bo_ = f"{chu_de}: {m[1]}" if chu_de and la_wiki else m[1], bool(d.strip() in ghi_chu.PHU or re.search(r"\b(?:hết (?:áp dụng|hiệu lực)|giá cũ|bản cũ|lịch sử|đã đổi)\b", d, re.I))
        if bo_ or ghi_chu.CHAN.match(d) or ghi_chu.MAU_THUAN.match(d) or "~~" in d or not _CO_GI.search(d):
            continue
        for s in _mot_dong(d, mon, muc):
            yield s, a, d, i
    yield from xa_bang()


def _mot_dong(d: str, mon: so_gia.SoMon, muc: str) -> list[so_gia.So]:
    """Dòng không nhắc tên món nào mà đứng dưới đúng tên một món thì giá đó là của món ấy."""
    if muc and not mon.tim(d) and len(mon.tim(muc)) == 1 and so_gia.cac_tien(d):
        dai = len(muc) + 2
        return [replace(s, a=s.a - dai, z=s.z - dai) for s in so_gia.cac_so(f"{muc}: {d}", mon) if s.a >= dai]
    return so_gia.cac_so(d, mon, muc)


def _csv_o(chu: str, dau: str) -> list[list[tuple[int, str]]]:
    """Các ô của một tệp csv, kèm chỗ bắt đầu của phần chữ trong tệp."""
    ra, hang, i, n = [], [], 0, len(chu)
    while i < n:
        if chu[i] == '"':
            j = i + 1
            while (j := chu.find('"', j)) >= 0 and chu[j + 1:j + 2] == '"':
                j += 2
            j = j if j >= 0 else n
            hang.append((i + 1, chu[i + 1:j]))
            i = j + 1
        else:
            j = min((k for k in (chu.find(dau, i), chu.find("\n", i)) if k >= 0), default=n)
            hang.append((i, chu[i:j].rstrip("\r")))
            i = j
        while i < n and chu[i] not in (dau, "\n"):
            i += 1
        if i >= n or chu[i] == "\n":
            ra.append(hang)
            hang = []
        elif i + 1 >= n:
            hang.append((n, ""))
        i += 1
    return ra + ([hang] if hang else [])


_KHOI = re.compile(r"</?(?:address|article|aside|blockquote|br|dd|div|dl|dt|footer|h[1-6]|header|hr|li|main|nav|ol|option|p|section|table|tbody|thead|title|tr|ul)\b", re.I)
_THE = re.compile(r"<!--.*?-->|<style\b.*?</style\s*>|<[^>]*>|&(?:#\d+|#x[0-9a-f]+|\w+);", re.S | re.I)


def _html_chu(chu: str) -> tuple[str, list[int]]:
    """Chữ người xem thấy, và chỗ của từng chữ trong tệp. Mã trong <script> để nguyên: thực đơn hay giữ giá ở đó."""
    ra, cho, tu = [], [], 0

    def them(x: str, o: int, chay: bool = True):
        ra.append(x)
        cho.extend(range(o, o + len(x)) if chay else [o] * len(x))
    for m in _THE.finditer(chu):
        them(chu[tu:m.start()].replace("\n", " "), tu)
        tu = m.end()
        if m[0][0] == "&":
            them(unescape(m[0]).replace("\n", " "), m.start(), False)
        elif not m[0].startswith("<!--") and not m[0].lower().startswith("<style"):
            them("\n" if _KHOI.match(m[0]) else " ", m.start(), False)
    them(chu[tu:].replace("\n", " "), tu)
    return "".join(ra), cho


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _docx(p: Path) -> tuple[etree._Element, list[tuple[str, list[etree._Element], int, int]]]:
    """Các đoạn của tệp Word: (chữ, các mẩu w:t, bảng thứ mấy, dòng thứ mấy của bảng). Không nằm trong bảng thì là 0."""
    with zipfile.ZipFile(p) as z:
        goc = etree.fromstring(z.read("word/document.xml"))
    ra, bang = [], {}
    for q in goc.iter(_W + "p"):
        t = list(q.iter(_W + "t"))
        hang = next(q.iterancestors(_W + "tr"), None)
        so = (bang.setdefault(hang.getparent(), len(bang) + 1), list(hang.getparent().iter(_W + "tr")).index(hang) + 1) if hang is not None else (0, 0)
        ra.append(("".join(x.text or "" for x in t), t, *so))
    return goc, ra


def _trong_tep(p: Path, duong: str, mon: so_gia.SoMon, gia_cu: Callable[[str], set[int]]) -> Iterator[Tim]:
    duoi, moc = p.suffix.lower(), tep.moc(p)
    if duoi in (".csv", ".tsv"):
        chu, _ = _chu_tep(p, moc)
        dau = "\t" if duoi == ".tsv" else doc_vp._doc_csv(p)["dau"]
        hang = _csv_o(chu.lstrip("\ufeff"), dau)
        ten_cot = [x for _, x in hang[0]] if hang else []
        for r, c, s in so_gia.gia_trong_bang([[x for _, x in h] for h in hang], mon):
            o, x = hang[r][c]
            cot = f", cột {ten_cot[c]}" if r and c < len(ten_cot) and ten_cot[c] else ""
            dong = ", ".join(y for _, y in hang[r])
            truoc = sum(len(y) + 2 for _, y in hang[r][:c])
            yield Tim("tep", duong, s, dong, truoc + s.a, truoc + s.z, f"dòng {r + 1}{cot}", (o + s.a, o + s.z))
        for r, h in enumerate(hang):  # "Phí giao,20000", "Giờ mở cửa,7:00 - 22:00"
            for i, (o, x) in enumerate(h[1:], 1):
                for s in (s for s in _mot_dong(x if so_gia.cac_gio(x) or len(x) > 12 else f"{x}", mon, h[0][1]) if s.loai != "gia") if x else ():
                    yield Tim("tep", duong, s, f"{h[0][1]}, {x}", len(h[0][1]) + 2 + s.a, len(h[0][1]) + 2 + s.z, f"dòng {r + 1}", (o + s.a, o + s.z))
                if x and so_gia._PHI.search(h[0][1]) and re.fullmatch(r"\d[\d.,]*\s*(?:đ|k|đồng)?", x) and (t := so_gia.cac_tien(x)):
                    s = so_gia.So("phi", "", "", t[0].gia * (1000 if t[0].tran else 1), t[0].a, t[0].z)
                    yield Tim("tep", duong, s, f"{h[0][1]}, {x}", len(h[0][1]) + 2 + s.a, len(h[0][1]) + 2 + s.z, f"dòng {r + 1}", (o + s.a, o + s.z))
    elif duoi in (".xlsx", ".xlsm"):
        t = doc_vp.Tep(p)
        for trang, o in t.so.o.items():
            if not o:
                continue
            cao, rong = min(max(r for r, _ in o), 3000), min(max(c for _, c in o), 60)

            def gia(r: int, c: int, trang=trang, o=o):  # noqa: B023
                if not (isinstance(v := o.get((r, c)), str) and v.startswith("=")):
                    return v
                try:
                    return t.so.gia(trang, r, c)
                except Exception:  # công thức Zero không tính được
                    return None
            hang = [[gia(r, c) for c in range(1, rong + 1)] for r in range(1, cao + 1)]
            for r, c, s in so_gia.gia_trong_bang(hang, mon):
                dong, truoc = "", 0
                for i, x in enumerate(hang[r]):
                    if x is not None:
                        dong += ", " if dong else ""
                        truoc = len(dong) if i == c else truoc
                        dong += str(x)
                v = hang[r][c]
                a, z = (s.a, s.z) if isinstance(v, str) else (0, len(str(v)))
                ct = isinstance(x := o.get((r + 1, c + 1)), str) and x.startswith("=")
                yield Tim("tep", duong, s, dong, truoc + a, truoc + z, f"trang {trang}, ô {ghi_vp.cot_chu(c + 1)}{r + 1}", (trang, r + 1, c + 1), "ô này là công thức, số lấy từ chỗ khác" if ct else "")
            for r, h in enumerate(hang):
                nhan = next((x for x in h if isinstance(x, str) and re.search(r"[^\W\d_]{2}", x)), "")
                for c, x in enumerate(h):
                    if isinstance(x, str) and x is not nhan or isinstance(x, str) and len(x) > 12:
                        for s in (s for s in _mot_dong(x, mon, "" if x is nhan else nhan) if s.loai != "gia"):
                            yield Tim("tep", duong, s, x, s.a, s.z, f"trang {trang}, ô {ghi_vp.cot_chu(c + 1)}{r + 1}", (trang, r + 1, c + 1))
                    elif isinstance(x, int | float) and x >= 1000 and so_gia._PHI.search(nhan):
                        yield Tim("tep", duong, so_gia.So("phi", "", "", round(x), 0, 0), f"{nhan}, {x}", len(nhan) + 2, len(nhan) + 2 + len(str(x)), f"trang {trang}, ô {ghi_vp.cot_chu(c + 1)}{r + 1}", (trang, r + 1, c + 1))
    elif duoi in (".html", ".htm"):
        chu, _ = _chu_tep(p, moc)
        van, cho = _html_chu(chu)
        for khoa in mon.nhan:
            for s in so_gia.gia_trong_dong(van, mon, gia_cu(khoa)) if gia_cu(khoa) else ():
                if s.ten == khoa:
                    yield _tim_html(duong, s, van, cho, chu)
        muc = ""
        for a, d in _dong_bang(van):
            for s in (s for s in so_gia.cac_so(d, mon, muc) if s.loai != "gia"):
                yield _tim_html(duong, replace(s, a=s.a + a, z=s.z + a), van, cho, chu)
            muc = d if d.strip() else muc
    elif duoi == ".docx":
        _, doan = _docx(p)
        muc, bang = "", {}
        for i, (chu, _, b_, r) in enumerate(doan):
            if b_:
                bang.setdefault(b_, {}).setdefault(r, []).append((i, chu))
                continue
            for s in _mot_dong(chu, mon, muc):
                yield Tim("tep", duong, s, chu, s.a, s.z, "", (i, s.a, s.z))
            muc = chu if len(chu) < 60 and not re.search(r"[.:]\s*$", chu) and chu.strip() else muc
        for hang in bang.values():
            for r, c, s in so_gia.gia_trong_bang([[x for _, x in h] for h in hang.values()], mon):
                h = list(hang.values())[r]
                truoc = sum(len(x) + 2 for _, x in h[:c])
                yield Tim("tep", duong, s, ", ".join(x for _, x in h), truoc + s.a, truoc + s.z, "trong bảng", (h[c][0], s.a, s.z))
    elif duoi == ".pdf":
        for i, trang in enumerate(doc_vp.doc_pdf(p), 1):
            for s, _, d, _ in _trong_van(trang or "", mon):
                yield Tim("tep", duong, s, d, s.a, s.z, f"trang {i}", (), "Zero không sửa được tệp PDF")
    else:
        chu, _ = _chu_tep(p, moc)
        la_wiki = duong.startswith(ghi_chu.WIKI + "/")
        sach = chu.replace("\r\n", " \n") if "\r\n" in chu else chu  # giữ nguyên chỗ của từng chữ
        for s, a, d, i in _trong_van(sach, mon, Path(duong).stem if la_wiki else "", la_wiki):
            yield Tim("tep", duong, s, d.strip(), s.a - (lui := len(d) - len(d.lstrip())), s.z - lui, "" if la_wiki else f"dòng {i}", (a + s.a, a + s.z))


def _tim_html(duong: str, s: so_gia.So, van: str, cho: list[int], chu: str) -> Tim:
    a = max(van.rfind("\n", 0, s.a) + 1, s.a - 60)
    dong = " ".join(van[a:s.z + 20].split("\n")[0].split())
    so = van[s.a:s.z]
    o = dong.find(so)
    x, z = cho[s.a], cho[s.z - 1] + 1
    return Tim("tep", duong, s, dong, o, o + len(so), "", (x, z), "" if chu[x:z] == so else "con số bị cắt giữa chừng trong mã trang")


# ---------- tệp nào ----------
def _tep_bot(b: str) -> set[str]:
    goc, ra = ghi_chu.goc_tep(b), set()
    for x in kho.doc(b, "SELECT DISTINCT chuyen_gia FROM bk_bot WHERE xoa=0"):
        for h in tai_lieu.cac(b, x["chuyen_gia"]):
            if h["kieu"] == "tep" and h["con"]:
                ra.add(h["duong"])
            elif h["kieu"] == "thu_muc" and h["con"]:
                ra |= {Path(t.path).relative_to(goc).as_posix() for t in kho.cac_tep(goc / h["duong"])}
    return {d for d in ra if Path(d).suffix.lower() in _DOC}


def _cac_tep(b: str) -> dict[str, bool]:
    """Tệp có thể đang ghi giá, giờ, phí của tiệm → bot có đang đọc nó không. Tài liệu gốc người gửi lên thì không đụng tới."""
    bot = _tep_bot(b)
    ra = dict.fromkeys(sorted(bot), True)
    for d, e in tep._moi_tep(tep._goc(b)):
        ten = " ".join(re.findall(r"[a-z0-9]+", kho.bo_dau(Path(d).stem).lower()))
        if d not in ra and Path(d).suffix.lower() in _DOC and not d.startswith((*ghi_chu.KHONG_PHAI, ghi_chu.WIKI + "/", ".")) and _LA_BANG_GIA.search(ten) and not _BO_QUA.search(" ".join(re.findall(r"[a-z0-9]+", kho.bo_dau(d).lower()))) and e.stat().st_size < TRAN_CO:
            ra[d] = False
    return dict(list(ra.items())[:TRAN_TEP])


def _so_mon(b: str, nguoi: str, cac: dict[str, bool]) -> so_gia.SoMon:
    """Tên các món đang có giá ở bảng giá, tài liệu của bot, trang Wiki về giá, và các món đã dặn."""
    ten: dict[str, str] = {}
    goc = ghi_chu.goc_tep(b)
    wiki_ = [h["duong"] for h in kho.doc(b, "SELECT duong, ten FROM ghi_chu WHERE duong LIKE ?", ghi_chu.WIKI + "/%") if "giá bán" in kiem_khach.khach_hay_hoi(h["ten"]) or _LA_BANG_GIA.search(kho.bo_dau(h["ten"]).lower())]
    for d in [*cac, *wiki_]:
        p = goc / d
        if p.suffix.lower() in tai_lieu.CHU | tai_lieu.VAN_PHONG and p.is_file():
            try:
                chu = _van_ban(p, goc, tep.moc(p))
            except Exception:  # tệp hỏng, có mật khẩu: các tệp khác vẫn tìm được
                nhat_ky.log.debug("Không đọc được %s", d, exc_info=True)
                continue
            for m in kiem_khach.doc_nguon(chu).mon:
                if m.hang and m.gia:
                    _them_ten(ten, m.ten)
    for x in tri_nho._song(b, *dict.fromkeys([nguoi, *khach.quan_ly(b)])):
        if x["loai"] == "san_pham":
            _them_ten(ten, x["ten"])
            for g in x["goi_khac"]:
                ten.setdefault(g, ten.get(x["ten"], x["ten"]))
    return so_gia.SoMon(ten)


@lru_cache(200)
def _van_ban(p: Path, goc: Path, _moc: str) -> str:
    return "\n\n".join(ghi_chu.tach_doan(tai_lieu._doc(p, goc)))


_DAU_TEN = re.compile(r"^(?:giá(?: bán)?|món|một ly|ly|mỗi ly)\s+(?:của\s+)?", re.I)


def _them_ten(ten: dict[str, str], goi: str) -> None:
    goi, cu = _DAU_TEN.sub("", re.sub(r"\s*\([^)]*\)", "", goi.split(":")[0]).strip(" -*.|")).strip(), None
    while goi != cu:  # "Muối Mây cỡ vừa bán" còn "Muối Mây"
        cu, goi = goi, re.sub(r"\s+(?:là|giá|bán|lên|chỉ|còn)$", "", kiem_khach._CO_CUOI.sub("", goi)).strip()
    if 1 < len(goi) < 50 and 0 < len(goi.split()) <= 7 and re.search(r"[^\W\d_]{2}", goi) and kiem_khach.gon(goi) not in ("gia", "mon", "ly", "co vua", "co lon", "phi giao"):
        ten.setdefault(goi, next((t for t in ten.values() if kiem_khach.gon(t) == kiem_khach.gon(goi)), goi))


# ---------- tìm khắp nơi ----------
def _tep_khac(b: str, cum: list[str], cac: dict[str, bool]) -> dict[str, str]:
    """Tệp chữ khác có nhắc tới một trong các cụm này → loại, xem `Tim.phu`. Bảng tính ngoài bảng giá là sổ bán hàng, có giá của ngày hôm đó, nên không kể."""
    if not cum:
        return {}
    with tep._chi_muc(b) as con:
        ds = [d for d, in con.execute(f"SELECT duong FROM chu WHERE {' OR '.join(['instr(tim, ?)>0'] * len(cum))} ORDER BY luc DESC", cum)]
    ra = {}
    for d in ds:
        ten = " ".join(re.findall(r"[a-z0-9]+", kho.bo_dau(d).lower()))
        if d not in cac and Path(d).suffix.lower() in _CHU_CHAY and not d.startswith((*ghi_chu.KHONG_PHAI, f"{ghi_chu.WIKI}/", f"{ghi_chu.NGAY}/", ".")) and not _BO_QUA.search(ten):
            ra[d] = "chot" if _DA_CHOT.search(ten) and not re.search(r"\bmau\b", ten) else "chu"
    return dict(list(ra.items())[:TRAN_TEP])


def _khap_noi(b: str, nguoi: str, mon: so_gia.SoMon, cac: dict[str, bool], can_ten: set[str], loai: set[str], gia_cu: Callable[[str], set[int]] = lambda _: set(), ca_tep_khac: bool = False) -> list[Tim]:
    """Mọi con số nói về các món này, hay về giờ và phí giao, ở mọi nơi của tiệm. `ca_tep_khac`: kể cả tệp không phải bảng giá. Lúc tìm số đang bán thì không, vì bài đăng cũ không nói được giá hôm nay."""
    goc, ra = ghi_chu.goc_tep(b), []
    can_ = {x for t in can_ten for x in [t] if t}
    hop = lambda s: s.loai in loai and (s.loai != "gia" or s.ten in can_)  # noqa: E731
    cum = [f'"{" ".join(k)}"' for k in {tuple(kho.bo_dau(w) for w in t) for ds in mon._theo.values() for t, k in ds.items() if k in can_}]
    cum += ['"mo cua"', '"dong cua"', '"gio mo"'] if "gio" in loai else []
    cum += ['"giao hang"', '"phi giao"', '"ship"', '"mien phi"'] if "phi" in loai else []
    trang = [h["duong"] for h in kho.doc(b, "SELECT DISTINCT g.duong FROM ghi_chu_doan d JOIN ghi_chu g ON g.so=d.rowid/? WHERE ghi_chu_doan MATCH ? AND g.duong LIKE ?", ghi_chu.MOI_TRANG, " OR ".join(cum), ghi_chu.WIKI + "/%")] if cum else []
    for d in dict.fromkeys([*cac, *(t for t in trang if not t.startswith(f"{ghi_chu.WIKI}/{ghi_chu.NGAY}/"))]):
        p = goc / d
        try:
            if p.is_file() and not kho.chua_tai_ve(p.stat()):
                ra += [t for t in _trong_tep(p, d, mon, gia_cu) if hop(t.so)]
        except Exception:  # tệp hỏng, đang khoá: nói ở nhật ký, các nơi khác vẫn tìm
            nhat_ky.log.warning("Không soát được giá trong %s", d, exc_info=True)
    for d, phu in (_tep_khac(b, [c.strip('"') for c in cum], cac) if ca_tep_khac else {}).items():
        p = goc / d
        try:
            if p.is_file() and not kho.chua_tai_ve(st := p.stat()) and st.st_size < TRAN_CO:
                ra += [replace(t, phu=phu) for t in _trong_tep(p, d, mon, gia_cu) if hop(t.so)]
        except Exception:
            nhat_ky.log.warning("Không soát được giá trong %s", d, exc_info=True)
    for x in _dieu(b, nguoi):
        dau = f"{x['ten']}: " if x["ten"] else ""
        ra += [Tim("nho", x["ma"], s, x["chu"], s.a, s.z, " ".join(filter(None, [x["cua"], x["ten"] and f"về {x['ten']}"])), (s.a, s.z)) for s in _mot_dong(x["chu"], mon, dau.rstrip(": ")) if hop(s)]
    for x in kho.doc(b, "SELECT h.ma, h.hoi, h.dap FROM bk_hoc h JOIN bk_bot k ON k.ma=h.bot WHERE h.bat=1 AND k.xoa=0"):
        ra += [Tim("hoc", x["ma"], s, x["dap"], s.a, s.z, x["hoi"][:60], (s.a, s.z)) for s in _mot_dong(x["dap"], mon, x["hoi"]) if hop(s)]
    return ra


def _dieu(b: str, nguoi: str) -> list[dict]:
    """Điều đã nhớ của người này, và điều các Quản lý đã dặn về tiệm mà bot cũng đang đọc."""
    ra = {x["ma"]: {**x, "nguoi": nguoi, "cua": ""} for x in tri_nho._song(b, nguoi)}
    for x in bot_khach._dieu_tiem(b, nguoi) if bot_khach.co_bot(b) else ():
        if x["loai"] in bot_khach.CHO_KHACH:
            ra.setdefault(x["ma"], {**x, "cua": f"của {khach._ten_nguoi(x['nguoi'])}" if x["nguoi"] != nguoi else ""})
    return list(ra.values())


# ---------- điều nào đổi, từ bao nhiêu ----------
def _nhan(d: dict) -> str:
    return {"gia": f"{d['nhan']}{' ' + so_gia.ten_co(d['co']) if d['co'] else ''}", "gio": ("Giờ mở cửa" if d["co"] == "mo" else "Giờ đóng cửa") + (f" ({d['ten']})" if d["ten"] else ""), "phi": "Phí giao"}[d["loai"]]


def _viet(d: dict, so: int) -> str:
    return so_gia.gio(so) if d["loai"] == "gio" else so_gia.tien(so)


def _dang_ghi(tim: list[Tim], cac: dict[str, bool], khoa: tuple) -> Counter:
    """Số đang ghi cho một điều. Bảng giá và tài liệu của bot nói trước, không có thì mới tới Wiki, trí nhớ."""
    ds = [t for t in tim if t.so.khoa == khoa and not t.so.ngo]
    return Counter(t.so.gia for t in [t for t in ds if t.ma in cac] or ds)


def _giai(m: so_gia.Moi, tim: list[Tim], cac: dict[str, bool], mon: so_gia.SoMon, nguon: str) -> list[dict]:
    """Từ câu nói ra điều phải đổi, kèm số cũ. Món có nhiều cỡ mà không nói cỡ thì `chon` là các cỡ có thể, người chọn."""
    goc = {"loai": m.loai, "ten": m.ten, "co": m.co, "nhan": mon.nhan.get(m.ten, ""), "nguon": nguon, "cau": m.cau, "tu": m.tu, "ngay": m.chua_ro_ngay}
    if m.loai != "gia":
        cu = [m.cu] if m.cu else [so for so, _ in _dang_ghi(tim, cac, (m.loai, m.ten, m.co)).most_common()]
        moi = cu[0] + m.huong * m.gia if m.cong and cu else m.gia
        return [{**goc, "moi": moi, "cu": [c for c in cu if c != moi]}] if cu and not (m.cong and not m.huong) else []
    dang = {co: dem.most_common() for co in ("", "S", "M", "L", "XL") if (dem := _dang_ghi(tim, cac, ("gia", m.ten, co)))}
    co_ro = [k for k in dang if k]
    if m.cong:
        return [{**goc, "co": k, "moi": ds[0][0] + m.huong * m.gia, "cu": [ds[0][0]]} for k, ds in dang.items() if (k in (m.co, "") if m.co else k or not co_ro)] if m.huong else []
    mot = lambda k, cu: {**goc, "co": k, "moi": m.gia, "cu": [c for c in cu if c != m.gia]}  # noqa: E731
    if m.co or len(co_ro) < 2:
        k = m.co or next(iter(co_ro), "")
        cu = [so for so, _ in [*dang.get(k, []), *(dang.get("", []) if not m.co or k not in dang else [])]]
        return [mot(k, dict.fromkeys([*([m.cu] if m.cu else []), *cu]))] if cu else []
    hop = [k for k in co_ro if (so := dang[k][0][0]) != m.gia and (not m.cu or so == m.cu) and (not m.huong or (m.gia - so) * m.huong > 0)]
    if len(hop) == 1 and (m.cu or all(dang[k][0][0] != m.gia for k in co_ro)):
        return [mot(hop[0], [so for so, _ in dang[hop[0]]])]
    if not hop:  # không cỡ nào hợp hướng vừa nói, như "lên 42" khi cỡ nhỏ nhất đã 45
        hop = [k for k in co_ro if dang[k][0][0] != m.gia]
    return [{**mot("", []), "chon": [{"co": k, "cu": dang[k][0][0]} for k in hop]}] if hop else []


def _doi_cua(b: str, n: dict, cau: str, tin: str, cac: dict[str, bool], mon: so_gia.SoMon) -> list[dict]:
    """Điều vừa đổi: từ câu người nói, điều vừa nhớ ở câu này, rồi tới các dòng Wiki vừa ghi từ tài liệu mới."""
    moi: dict[tuple, tuple[so_gia.Moi, str]] = {}
    for h in kho.doc(b, "SELECT DISTINCT duong FROM wiki_ban WHERE ma=?", tin):
        if h["duong"].startswith(ghi_chu.WIKI + "/"):
            for d in _dong_moi(b, tin, h["duong"]):
                tu, ngay = so_gia._ngay_tinh(d, date.today())
                for s in _mot_dong(d, mon, Path(h["duong"]).stem):
                    if not s.ngo:
                        moi[s.khoa] = so_gia.Moi(s.loai, s.ten, s.co, s.gia, d.lstrip("-* ")[:200], tu=tu, chua_ro_ngay=ngay), "wiki"
    for x in kho.doc(b, "SELECT ten, chu FROM dieu WHERE tin=? AND nguoi=? AND xoa_luc='' AND hoi=''", tin, n["ma"]):
        if not so_gia._ngay_tinh(x["chu"], date.today())[0]:
            for s in _mot_dong(x["chu"], mon, x["ten"]):
                if not s.ngo:
                    moi[s.khoa] = so_gia.Moi(s.loai, s.ten, s.co, s.gia, x["chu"][:200]), "nho"
    noi = so_gia.cau_doi(cau, mon)
    for m in noi:  # lời vừa nói thắng cả tài liệu
        for k in [k for k in moi if k[:2] == (m.loai, m.ten) and (k[2] == m.co or m.loai == "gia" and "" in (k[2], m.co))]:
            del moi[k]
        moi[(m.loai, m.ten, m.co)] = m, "cau"
    if not moi:
        return []
    tim = _khap_noi(b, n["ma"], mon, cac, {m.ten for m, _ in moi.values() if m.loai == "gia"}, {m.loai for m, _ in moi.values()})
    return [d for m, nguon in moi.values() for d in _giai(m, tim, cac, mon, nguon) if d.get("chon") or d["cu"]]


def _dong_moi(b: str, tin: str, duong: str) -> list[str]:
    """Các ý câu này vừa thêm vào một trang, trừ ý còn đang chờ chốt ở phiếu: bấm ở phiếu là mọi nơi đổi theo rồi."""
    ban = kho.mot(b, "SELECT truoc FROM wiki_ban WHERE ma=? AND duong=? ORDER BY so LIMIT 1", tin, duong)
    chu = ghi_chu._thu_doc(ghi_chu.goc_tep(b) / duong) or ""
    cho = {ghi_chu.chi_chu(v) for m in map(ghi_chu.MAU_THUAN.match, chu.split("\n")) if m for v in (m[1], m[3])}
    cu = {ghi_chu.chi_chu(y["chu"]) for y in wiki.cac_y((ban and ban["truoc"]) or "")}
    return [y["chu"] for y in wiki.cac_y(chu) if (g := ghi_chu.chi_chu(y["chu"])) not in cu and g not in cho]


# ---------- các chỗ còn số cũ ----------
def _xet_cho(tim: list[Tim], doi: list[dict], bot: dict[str, bool], phep: set[str]) -> list[dict]:
    """Mỗi nơi một dòng: {khoa, noi, ten, duong, san, ngo, tay, dong: [{cho, truoc, cu, moi, sau}]}. `san`: chắc nên tích sẵn. Cùng một tệp mà có chỗ chắc, chỗ chưa thì là hai dòng."""
    gom: dict[tuple, dict] = {}
    for t in tim:
        for d in doi:
            if d.get("chon") or t.so.loai != d["loai"] or t.so.ten != d["ten"] or t.so.gia == d["moi"]:
                continue
            s, khac_co = t.so, [x for x in d.get("co_khac", [])]
            if d["loai"] == "gio" and s.co != d["co"] or d["loai"] == "gia" and s.co and d["co"] and s.co != d["co"]:
                continue
            nhieu = next((s.gia // c for c in d["cu"] if c and s.gia % c == 0 and 2 <= s.gia // c <= 10), 0) if d["loai"] == "gia" and s.ngo == so_gia.NHIEU_LY else 0
            if nhieu:
                ngo = f"giá {nhieu} phần, có khi là giá ưu đãi"
            elif s.gia in d["cu"]:
                ngo = s.ngo or ("giống đơn hay giấy tờ đã chốt" if t.phu == "chot" else "")
            elif t.phu or s.ngo or not s.co and s.gia in khac_co:
                continue
            else:
                ngo = f"đang ghi {_viet(d, s.gia)}, khác số cũ"
            moi = so_gia.viet_gio(so_gia.cac_gio(t.dong[t.a:t.z])[0][3], d["moi"]) if d["loai"] == "gio" else so_gia.viet_tien(t.dong[t.a:t.z], t.dong[t.z:], d["moi"] * (nhieu or 1))
            g = gom.setdefault((t.noi, t.ma, ngo if nhieu else bool(ngo), t.khong_sua), {"noi": t.noi, "ma": t.ma, "ngo": ngo, "tay": t.khong_sua, "bot": bot.get(t.ma, t.ma in phep or t.noi == "hoc"), "cua": t.cho if t.noi != "tep" else "", "dong": [], "tim": []})
            a = max(0, t.a - 90)
            g["dong"].append({"cho": t.cho if t.noi == "tep" else ghi_chu.cat_ngan(t.dong, 40) if t.noi == "nho" else f"khách hỏi: {t.cho}", "truoc": ("…" if a else "") + t.dong[a:t.a], "cu": t.dong[t.a:t.z], "moi": moi, "sau": t.dong[t.z:t.z + 60]})
            g["tim"].append((t, moi))
            break
    ra = []
    for g in gom.values():
        g["khoa"] = ghi_chu.bam_chu(json.dumps([g["noi"], g["ma"], g["ngo"], g["dong"]], ensure_ascii=False))[:16]
        g["san"] = not g["ngo"] and not g["tay"]
        g["ten"] = {"nho": f"Điều đã nhớ {g['cua']}".strip(), "hoc": "Câu bot đã học"}.get(g["noi"]) or (f"Wiki: {Path(g['ma']).stem}" if g["ma"].startswith(ghi_chu.WIKI + "/") else Path(g["ma"]).name)
        g["duong"] = g["ma"] if g["noi"] == "tep" else ""
        ra.append(g)
    return sorted(ra, key=lambda g: (bool(g["tay"]), bool(g["ngo"]), not g["bot"]))


def cac_cho(b: str, nguoi: str, doi: list[dict]) -> list[dict]:
    """Mọi chỗ còn ghi số cũ của các điều này."""
    if not (doi := [d for d in doi if not d.get("chon")]):
        return []
    ghi_chu.dong_bo(b)
    cac = _cac_tep(b)
    mon = _so_mon(b, nguoi, cac)
    for d in doi:  # món đã bị bỏ khỏi bảng giá thì vẫn tìm được ở nơi khác
        if d["loai"] == "gia" and d["ten"] not in mon.nhan:
            mon = so_gia.SoMon({**{t: t for t in mon.nhan.values()}, d["nhan"]: d["nhan"]})
    cu = {d["ten"]: {c for x in doi if x["ten"] == d["ten"] for c in x["cu"]} for d in doi if d["loai"] == "gia"}
    tim = _khap_noi(b, nguoi, mon, cac, set(cu), {d["loai"] for d in doi}, lambda k: cu.get(k, set()), ca_tep_khac=True)
    for d in doi:
        if d["loai"] == "gia":
            d["co_khac"] = [t.so.gia for t in tim if t.so.ten == d["ten"] and t.so.co and t.so.co != d["co"] and t.so.gia not in d["cu"]]
    return _xet_cho(tim, doi, cac, {h["duong"] for h in kho.doc(b, "SELECT duong FROM bk_trang")})


def _don_giu(b: str, doi: list[dict], mon: so_gia.SoMon | None = None) -> int:
    """Mấy đơn đang mở đã báo khách giá cũ: giữ nguyên, tiệm đã nói sao thì bán vậy."""
    gia = [d for d in doi if d["loai"] == "gia" and not d.get("chon")]
    phi = [d for d in doi if d["loai"] == "phi"]
    mon = mon or so_gia.SoMon({d["nhan"]: d["nhan"] for d in gia})
    dem = 0
    for h in kho.doc(b, "SELECT nd FROM dk_don WHERE kieu='don' AND (trang_thai='nhap' OR trang_thai='chot' AND giao_luc='' AND chot_luc>?)", don_khach._truoc(don_khach.CON_MO)):
        nd = json.loads(h["nd"])
        co_gia = any(m["gia"] in d["cu"] and any(k == d["ten"] for _, _, k in mon.tim(m["ten"])) for m in nd["mon"] for d in gia)
        dem += co_gia or any(nd.get("phi") in d["cu"] for d in phi)
    return dem


# ---------- thẻ ----------
def _tin_cua(b: str, n: dict, tin: str) -> dict | None:
    """Câu hỏi của chính người này mà câu trả lời `tin` đang đáp."""
    return kho.mot(b, "SELECT h.chu, t.luc FROM tin t JOIN tin h ON h.ma=t.tra_loi_cho JOIN hoi_thoai c ON c.ma=t.hoi_thoai WHERE t.ma=? AND (json_extract(h.vet, '$.nguoi')=? OR json_extract(h.vet, '$.nguoi') IS NULL AND c.nguoi=?)", tin, n["ma"], n["ma"])


def _doi_ghi(b: str, n: dict, tin: str) -> list[dict]:
    """Điều đổi của câu này, đã trừ điều được nói lại ở một câu sau: giá hôm nay không bị kéo về giá của câu tháng trước."""
    h = kho.mot(b, "SELECT rowid so, doi FROM gia_moi WHERE tin=? AND nguoi=?", tin, n["ma"])
    if not h:
        return []
    sau = {(d["loai"], d["ten"], d["co"]) for x in kho.doc(b, "SELECT doi FROM gia_moi WHERE rowid>?", h["so"]) for d in json.loads(x["doi"]) if not d.get("chon") and not d["ngay"] and d["tu"] <= date.today().isoformat()}  # câu sau nói giá từ tháng tới thì giá hôm nay vẫn là của câu này
    return [d for d in json.loads(h["doi"]) if (d["loai"], d["ten"], d["co"]) not in sau and (d["loai"], d["ten"], "") not in sau]


def _nho_doi(b: str, n: dict, tin: str, doi: list[dict]) -> None:
    kho.ghi(b, "INSERT OR REPLACE INTO gia_moi(tin, nguoi, doi, luc) VALUES(?,?,?,?)", tin, n["ma"], json.dumps(doi, ensure_ascii=False), kho.bay_gio())


def xem(b: str, n: dict, tin: str) -> dict:
    """Thẻ dưới một câu trả lời. Trống là không có gì phải đổi, hay người này không quản bộ não."""
    trong = {"doi": [], "cho": [], "don": 0, "da": None}
    if not cong_su.la_quan_ly(b, n):
        return trong
    if not kho.mot(b, "SELECT 1 FROM gia_moi WHERE tin=?", tin):
        h = _tin_cua(b, n, tin)
        if not h or datetime.now().astimezone() - datetime.fromisoformat(h["luc"]) > CON_HOI or not (_CO_GI.search(h["chu"]) or kho.mot(b, "SELECT 1 FROM wiki_ban WHERE ma=?", tin)):
            return trong
        ghi_chu.dong_bo(b)
        cac = _cac_tep(b)
        if not (doi := _doi_cua(b, n, h["chu"], tin, cac, _so_mon(b, n["ma"], cac))):
            return trong
        _nho_doi(b, n, tin, doi)
    da = kho.mot(b, "SELECT * FROM gia_da_doi WHERE tin=? AND nguoi=? ORDER BY rowid DESC LIMIT 1", tin, n["ma"])
    doi = _doi_ghi(b, n, tin)
    cho = cac_cho(b, n["ma"], doi)
    hom_nay = date.today().isoformat()
    ra_doi = [{"nhan": _nhan(d), "cu": _viet(d, d["cu"][0]) if d["cu"] else "", "moi": _viet(d, d["moi"]), "nguon": d["nguon"], "tu": d["tu"] if d["tu"] > hom_nay else "", "ngay": d["ngay"],
               "loai": d["loai"], "ten": d["ten"], "co": d["co"], "chon": [{"co": c["co"], "ten": so_gia.ten_co(c["co"]), "cu": so_gia.tien(c["cu"])} for c in d.get("chon", [])],
               "so": sum(g["san"] and any(t.so.gia in d["cu"] and t.so.ten == d["ten"] and t.so.loai == d["loai"] for t, _ in g["tim"]) for g in cho)} for d in doi]
    return {"doi": ra_doi, "cho": [_cho_trang(g) for g in cho], "don": _don_giu(b, doi), "da": {"ma": da["ma"], "luc": da["luc"], **{k: v for k, v in json.loads(da["nd"]).items() if k != "goc"}} if da else None}


def _cho_trang(g: dict) -> dict:
    return {k: g[k] for k in ("khoa", "noi", "ten", "duong", "san", "ngo", "tay", "bot", "dong")}


# ---------- đổi ----------
def _ghi_chu_tho(p: Path, thay: list[tuple[int, int, str]]) -> bytes:
    """Đổi đúng vài con số trong một tệp chữ, mọi byte khác giữ nguyên: bảng mã, dấu xuống dòng, dấu ngăn cột."""
    tho = p.read_bytes()
    bom = next((x for x in (b"\xff\xfe", b"\xfe\xff", b"\xef\xbb\xbf") if tho.startswith(x)), b"")
    ma = {b"\xff\xfe": "utf-16-le", b"\xfe\xff": "utf-16-be", b"\xef\xbb\xbf": "utf-8"}.get(bom) or tep._giai(tho)[1]
    than = tho[len(bom):]
    chu = than.decode(ma)
    for a, z, moi in sorted(thay, reverse=True):
        chu = chu[:a] + moi + chu[z:]
    return bom + chu.encode(ma)


def _ghi_excel(p: Path, tim: list[tuple[Tim, str]]) -> bytes:
    b = ghi_vp._Ban(p)
    t = doc_vp.Tep(p)
    o: dict[tuple, object] = {}
    for x, moi in tim:
        trang, r, c = x.vi_tri
        cu = o.get(x.vi_tri, t.so.o[trang][r, c])
        if isinstance(cu, str):
            o[x.vi_tri] = cu[:x.so.a] + moi + cu[x.so.z:]
        else:
            so = float(re.sub(r"\.(?=\d{3})", "", moi).replace(",", ".")) if not re.fullmatch(r"\d+", moi) else int(moi)
            o[x.vi_tri] = int(so) if so == int(so) else so
    for (trang, r, c), gia in o.items():
        b.lam({"trang": trang, "o": f"{ghi_vp.cot_chu(c)}{r}", "dong": [[gia]]})
    return b.dong_goi()


def _ghi_word(p: Path, tim: list[tuple[Tim, str]]) -> bytes:
    goc, doan = _docx(p)
    for x, moi in sorted(tim, key=lambda t: t[0].vi_tri, reverse=True):
        i, a, z = x.vi_tri
        cho = 0
        for t in doan[i][1]:  # con số bị Word xé làm nhiều mẩu thì mẩu đầu nhận số mới, các mẩu sau bỏ phần của nó
            chu, d = t.text or "", len(t.text or "")
            tu, den = max(a - cho, 0), min(z - cho, d)
            if tu < den:
                t.text = chu[:tu] + (moi if a >= cho else "") + chu[den:]
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            cho += d
    ra = io.BytesIO()
    with zipfile.ZipFile(p) as cu, zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as moi_:
        for i in cu.infolist():
            moi_.writestr(i, etree.tostring(goc, xml_declaration=True, encoding="UTF-8", standalone=True) if i.filename == "word/document.xml" else cu.read(i))
    return ra.getvalue()


def _tep_moi(b: str, d: str, tim: list[tuple[Tim, str]], cau: str) -> bytes:
    p, duoi = ghi_chu.goc_tep(b) / d, Path(d).suffix.lower()
    if duoi in (".xlsx", ".xlsm"):
        return _ghi_excel(p, tim)
    if duoi == ".docx":
        return _ghi_word(p, tim)
    tho = _ghi_chu_tho(p, [(*t.vi_tri, moi) for t, moi in tim])
    return _them_nguon(tho, tim, cau) if d.startswith(ghi_chu.WIKI + "/") else tho


def _them_nguon(tho: bytes, tim: list[tuple[Tim, str]], cau: str) -> bytes:
    """Trang Wiki ghi nguồn cho từng ý: ý vừa đổi số mà vẫn dẫn về tài liệu cũ là dẫn sai, nên thêm nguồn mới vào ý đó."""
    chu = tho.decode("utf-8")
    xuong = "\r\n" if "\r\n" in chu else "\n"
    dong = chu.split(xuong)
    moc = [0]
    for d in dong:
        moc.append(moc[-1] + len(d) + len(xuong))
    so = max((int(m[1]) for m in ghi_chu.CHAN.finditer(chu)), default=0) + 1
    lech, da = 0, set()
    for t, moi in sorted(tim, key=lambda x: x[0].vi_tri):
        i = bisect_right(moc, t.vi_tri[0] + lech) - 1
        lech += len(moi) - (t.vi_tri[1] - t.vi_tri[0])
        da.add(i)
    da = {i for i in da if re.search(r"\[\^\d+\]\s*$", dong[i])}
    for i in da:
        dong[i] = f"{dong[i].rstrip()} [^{so}]"
    if da:
        while dong and not dong[-1].strip():
            dong.pop()
        dong += [f"[^{so}]: {cau}", ""]
    return xuong.join(dong).encode("utf-8")


def _dang_mo_o_office(p: Path) -> bool:
    return (p.with_name(f"~${p.name}")).exists() or (p.with_name(f"~${p.name[2:]}")).exists()


def _bam(tho: bytes) -> str:
    return hashlib.sha1(tho).hexdigest()


def _dat_nhieu(b: str, moi: dict[str, bytes]) -> list[dict]:
    """Ghi nhiều tệp, hỏng một tệp là đưa các tệp đã ghi về như cũ. Trả về [{duong, ban, bam}] để lấy lại."""
    xong, goc = [], ghi_chu.goc_tep(b)
    try:
        for d, tho in moi.items():
            p = goc / d
            if p.suffix.lower() in (".xlsx", ".xlsm", ".docx") and _dang_mo_o_office(p):
                raise PermissionError
            ban = tep._giu(b, p, "zero")
            if not ban:
                raise Loi(f"{p.name} lớn quá nên Zero không giữ được bản trước.", "Chưa đổi chỗ nào. Bỏ tích tệp đó rồi bấm lại.", 409)
            tep._dat(b, p, tho)
            xong.append({"duong": d, "ban": ban, "bam": _bam(tho)})
    except (OSError, Loi) as e:
        for x in xong:
            tep._dat(b, goc / x["duong"], (tep._rieng(b, "ban_cu") / x["ban"]).read_bytes())
        if isinstance(e, Loi):
            raise
        if isinstance(e, PermissionError):
            raise Loi(f"{Path(d).name} đang mở ở Excel, Word hay chương trình khác, nên Zero chưa đổi chỗ nào.", "Đóng tệp đó rồi bấm lại, hoặc bỏ tích chỗ đó.", 409) from None
        raise Loi(f"Máy không ghi được {Path(d).name} nên Zero chưa đổi chỗ nào: {e.strerror or e}.", "Xem ổ đĩa còn chỗ không rồi bấm lại.", 409) from None
    return xong


def _da_ghi(tim: list[tuple[Tim, str]]) -> list[list[str]]:
    """Từng con số đã đổi, theo thứ tự trong chỗ đó: [loại, tên, cỡ, chữ cũ, chữ mới]."""
    return [[t.so.loai, t.so.ten, t.so.co, t.dong[t.a:t.z], moi] for t, moi in sorted(tim, key=lambda x: x[0].vi_tri)]


def _ghi_trang_bot(b: str, tep_: dict[str, bytes]) -> list[dict]:
    """Ghi các tệp, và giữ phép của bot với các trang Wiki trong đó: bấm đổi giá là đã cho phép bot nói dòng ấy với số mới, các dòng khác vẫn y như đã cho."""
    phep = {h["duong"]: h["chu"] for h in kho.doc(b, "SELECT duong, chu FROM bk_trang") if h["duong"] in tep_}
    dong = lambda d: bot_khach._dong_trang(ghi_chu._thu_doc(ghi_chu.goc_tep(b) / d) or "")  # noqa: E731
    cu = {d: dong(d) for d in phep}
    ra = _dat_nhieu(b, tep_)
    for d, chu in phep.items():
        moi = dict(zip(cu[d], dong(d)))
        kho.ghi(b, "UPDATE bk_trang SET chu=? WHERE duong=?", "\n".join(moi.get(x, x) for x in chu.split("\n")), d)
    for d in tep_:
        if d.lower().endswith(".md"):
            ghi_chu.theo_kip(b, d)
    return ra


def _thay_chu(chu: str, tim: list[tuple[Tim, str]]) -> str:
    for t, moi in sorted(tim, key=lambda x: x[0].vi_tri, reverse=True):
        chu = chu[:t.vi_tri[0]] + moi + chu[t.vi_tri[1]:]
    return chu


def ap(b: str, n: dict, cho: list[dict], cau: str, ma: str) -> dict:
    """Đổi các chỗ này. Gọi khi đang giữ khoá ghi của bộ não. Trả về phần để lấy lại."""
    theo: dict[str, list] = {}
    for g in cho:
        if g["noi"] == "tep":
            theo.setdefault(g["ma"], []).extend(g["tim"])
    lui = {"tep": [x | {"so": _da_ghi(theo[x["duong"]])} for x in _ghi_trang_bot(b, {d: _tep_moi(b, d, ds, cau) for d, ds in theo.items()})], "nho": [], "hoc": []}
    dieu = {x["ma"]: x for x in _dieu(b, n["ma"])}
    for noi, m in dict.fromkeys((g["noi"], g["ma"]) for g in cho if g["noi"] != "tep"):
        tim = [t for g in cho if (g["noi"], g["ma"]) == (noi, m) for t in g["tim"]]
        cu = dieu[m]["chu"] if noi == "nho" else kho.mot(b, "SELECT dap FROM bk_hoc WHERE ma=?", m)["dap"]
        moi = _thay_chu(cu, tim)
        lui[noi].append({"ma": m, "nguoi": dieu[m]["nguoi"] if noi == "nho" else "", "cu": cu, "moi": moi, "so": _da_ghi(tim)})
        tri_nho.thay(b, dieu[m]["nguoi"], m, tin=ma, chu=moi) if noi == "nho" else kho.sua(b, "bk_hoc", m, dap=moi)
    return lui


# ---------- lấy lại ----------
def _nguoc(tim: list[Tim], so: list[list[str]]) -> list[tuple[Tim, str]] | None:
    """Chỗ này đã được sửa thêm sau lần đổi đó, như vừa đổi cả giờ mở cửa: đưa đúng các con số của lần đó về như cũ, giữ phần sửa thêm. None là chính con số đó đã khác, hay không còn chắc là số nào."""
    ra, con = [], sorted((t for t in tim if not t.khong_sua), key=lambda t: t.vi_tri)
    for loai, ten, co in dict.fromkeys(tuple(x[:3]) for x in so):
        cap = [x for x in so if x[:3] == [loai, ten, co]]
        hop = [t for t in con if t.so.khoa == (loai, ten, co) and t.dong[t.a:t.z] in {x[4] for x in cap}]
        if [t.dong[t.a:t.z] for t in hop] != [x[4] for x in cap]:
            return None
        ra += [(t, x[3]) for t, x in zip(hop, cap)]
    return ra


def _bo_nguon(tho: bytes, cu: bytes) -> bytes:
    """Bỏ nguồn mà lần đổi đó đã thêm vào trang Wiki."""
    chu, so = tho.decode("utf-8"), max((int(m[1]) for m in ghi_chu.CHAN.finditer(cu.decode("utf-8", "replace"))), default=0) + 1
    return re.sub(rf"^\[\^{so}\]: (?:Lời .+ trong trò chuyện|Tài liệu mới, ).*\r?\n?", "", chu, flags=re.M).replace(f" [^{so}]", "").encode("utf-8")


def tinh_lui(b: str, lui: dict, doi: list[dict]) -> dict:
    """Mỗi chỗ sẽ về thế nào: {tep: {đường: chữ}, nho: [(mã, người, chữ)], hoc: [(mã, chữ)], y_nguyen: các tệp về đúng từng byte}. Có chỗ không về được thì ném lỗi có tên chỗ đó, chưa đụng gì."""
    goc, ra = ghi_chu.goc_tep(b), {"tep": {}, "nho": [], "hoc": [], "y_nguyen": set()}
    mon = so_gia.SoMon({d["nhan"]: d["nhan"] for d in doi if d["loai"] == "gia"} | {t: t for t in _so_mon(b, "", _cac_tep(b)).nhan.values()})
    gia = {d["ten"]: {x["moi"] for x in doi if x["ten"] == d["ten"]} for d in doi if d["loai"] == "gia"}

    def khong(ten: str, cach: str):
        raise Loi(f"{ten} đã được sửa tiếp đúng con số đó nên Zero chưa lấy lại chỗ nào.", cach, 409)
    for x in lui["tep"]:
        p = goc / x["duong"]
        tep._ban(b, x["ban"])
        cu = (tep._rieng(b, "ban_cu") / x["ban"]).read_bytes()
        if not p.is_file():
            raise Loi(f"{p.name} không còn ở chỗ cũ nên Zero chưa lấy lại chỗ nào.", "Đưa tệp về chỗ cũ rồi bấm lại.", 409)
        if _bam(p.read_bytes()) == x["bam"]:
            ra["tep"][x["duong"]] = cu
            ra["y_nguyen"].add(x["duong"])
            continue
        if (tim := _nguoc(list(_trong_tep(p, x["duong"], mon, lambda k: gia.get(k, set()))), x["so"])) is None:
            khong(p.name, "Mở tệp để sửa tay, hoặc chọn bản trước ở trang Tệp.")
        tho = _ghi_excel(p, tim) if p.suffix.lower() in (".xlsx", ".xlsm") else _ghi_word(p, tim) if p.suffix.lower() == ".docx" else _ghi_chu_tho(p, [(*t.vi_tri, moi) for t, moi in tim])
        ra["tep"][x["duong"]] = _bo_nguon(tho, cu) if x["duong"].startswith(ghi_chu.WIKI + "/") else tho
    for noi, lenh in (("nho", "SELECT chu, ten FROM dieu WHERE ma=? AND xoa_luc=''"), ("hoc", "SELECT dap chu, hoi ten FROM bk_hoc WHERE ma=?")):
        for x in lui[noi]:
            if not (h := kho.mot(b, lenh, x["ma"])):  # điều này đã bị bỏ: không còn gì để đưa về
                continue
            if h["chu"] == x["moi"]:
                chu = x["cu"]
            else:
                tim = _nguoc([Tim(noi, x["ma"], s, h["chu"], s.a, s.z, "", (s.a, s.z)) for s in _mot_dong(h["chu"], mon, h["ten"])], x["so"])
                if tim is None:
                    khong("Điều đã nhớ" if noi == "nho" else "Câu bot đã học", "Mở trang Trí nhớ để sửa tay." if noi == "nho" else "Mở trang của bot để sửa tay.")
                chu = _thay_chu(h["chu"], tim)
            ra[noi].append((x["ma"], x["nguoi"], chu))
    return ra


def lui_lai(b: str, ma: str, ve: dict) -> None:
    """Đưa hết về như trước, theo `tinh_lui`. Gọi khi đang giữ khoá ghi."""
    _ghi_trang_bot(b, ve["tep"])
    for m, nguoi, chu in ve["nho"]:
        h = kho.mot(b, "SELECT tin FROM dieu WHERE ma=?", m)
        cu = kho.mot(b, "SELECT ban FROM dieu_cu WHERE dieu=? ORDER BY so DESC LIMIT 1", m)
        if h["tin"] == ma and cu and json.loads(cu["ban"])["chu"] == chu:
            tri_nho.hoan_tac(b, nguoi, m, ma)
        else:
            tri_nho.thay(b, nguoi, m, chu=chu)
    for m, _, chu in ve["hoc"]:
        kho.sua(b, "bk_hoc", m, dap=chu)


def _nguon_moi(b: str, n: dict, doi: list[dict]) -> str:
    cau = next((d["cau"] for d in doi if d["cau"]), "").replace('"', "'")
    return f"Lời {n['ten']} trong trò chuyện, ngày {date.today():%d/%m/%Y}: \"{cau}\"" if any(d["nguon"] != "wiki" for d in doi) else f"Tài liệu mới, {n['ten']} chốt ngày {date.today():%d/%m/%Y}: \"{cau}\""


def doi_het(b: str, n: dict, tin: str, khoa: list[str]) -> dict:
    with ghi_chu.khoa_ghi[b]:
        doi = _doi_ghi(b, n, tin)
        co = {g["khoa"]: g for g in cac_cho(b, n["ma"], doi)}
        if not khoa or any(k not in co or co[k]["tay"] for k in khoa):
            raise Loi("Một chỗ trong danh sách vừa được sửa ở nơi khác nên Zero chưa đổi gì." if khoa else "Chưa chọn chỗ nào để đổi.", "Xem lại danh sách rồi bấm lại.", 409)
        return _ghi_so(b, n, tin, doi, [co[k] for k in khoa], _nguon_moi(b, n, doi), kho.ma_moi())


def _ghi_so(b: str, n: dict, tin: str, doi: list[dict], cho: list[dict], cau: str, ma: str) -> dict:
    lui, doi = ap(b, n, cho, cau, ma), [d for d in doi if not d.get("chon")]
    nd = {"cho": [_cho_trang(g) for g in cho], "goc": doi, "doi": [{"nhan": _nhan(d), "cu": _viet(d, d["cu"][0]) if d["cu"] else "", "moi": _viet(d, d["moi"])} for d in doi]}
    kho.them(b, "gia_da_doi", ma=ma, tin=tin, nguoi=n["ma"], nd=json.dumps(nd, ensure_ascii=False), lui=json.dumps(lui, ensure_ascii=False), luc=kho.bay_gio())
    nhat_ky.ghi(b, "Đổi giá, giờ, phí ở mọi nơi", "; ".join(f"{d['nhan']}: {d['cu']} thành {d['moi']}" for d in nd["doi"]) + f". Đã đổi {len(cho)} chỗ: {', '.join(g['ten'] for g in cho)}")
    return nd


def lay_lai(b: str, n: dict, ma: str) -> dict:
    with ghi_chu.khoa_ghi[b]:
        h = kho.mot(b, "SELECT * FROM gia_da_doi WHERE ma=? AND nguoi=?", ma, n["ma"])
        if not h:
            raise Loi("Lần đổi này đã được lấy lại rồi.", ma=404)
        nd = json.loads(h["nd"])
        lui_lai(b, ma, tinh_lui(b, json.loads(h["lui"]), nd["goc"]))
        kho.ghi(b, "DELETE FROM gia_da_doi WHERE ma=?", ma)
    nhat_ky.ghi(b, "Lấy lại giá, giờ, phí như cũ", "; ".join(f"{d['nhan']}: {d['moi']} về {d['cu']}" for d in nd["doi"]))
    return nd


# ---------- phiếu chốt sau khi nạp dùng chung ----------
def doi_tu_cap(b: str, nguoi: str, cu: str, moi: str, muc: str) -> list[dict]:
    """Người vừa chốt ý `moi` thay ý `cu`: những số nào đổi, từ bao nhiêu. `muc`: tên trang, "Xa hơn thu 30.000 đ" ở trang Giao hàng là phí giao."""
    cac = _cac_tep(b)
    mon = _so_mon(b, nguoi, cac)
    _them_mon = {**{t: t for t in mon.nhan.values()}}
    for c in (cu, moi):
        for m in kiem_khach.doc_nguon(c).mon:
            if m.hang and m.gia:
                _them_ten(_them_mon, m.ten)
    mon = so_gia.SoMon(_them_mon) if len(_them_mon) > len(mon.nhan) else mon
    truoc: dict[tuple, list[int]] = {}
    for s in so_gia.cac_so(cu, mon, muc):
        truoc.setdefault(s.khoa, []).append(s.gia)
    return [{"loai": s.loai, "ten": s.ten, "co": s.co, "nhan": mon.nhan.get(s.ten, ""), "moi": s.gia, "cu": truoc[s.khoa], "nguon": "wiki", "cau": moi, "tu": "", "ngay": ""} for s in so_gia.cac_so(moi, mon, muc) if s.khoa in truoc and s.gia not in truoc[s.khoa]]


def the_lo(b: str, n: dict, tin: str) -> dict[str, set[str]]:
    """{mã điều đã nhớ: các số cũ trong đó mà thẻ dưới câu trả lời đã kể}: phiếu khỏi hỏi lại cùng một chuyện."""
    xem(b, n, tin)  # thẻ chưa tính thì tính trước
    return {g["ma"]: {re.sub(r"\D", "", d["cu"]) for d in g["dong"]} for g in cac_cho(b, n["ma"], _doi_ghi(b, n, tin)) if g["noi"] == "nho" and g["san"]}


def theo_phieu(b: str, n: dict, cu: str, moi: str, muc: str, ma: str = "", tin: str = "") -> list[dict]:
    """Chốt `moi` thay `cu` ở phiếu thì những nơi nào đổi theo. Có `ma` thì đổi luôn. Chỗ chưa chắc hay không sửa được thì nằm lại ở thẻ dưới câu trả lời `tin`, cho người xem."""
    if not (doi := doi_tu_cap(b, n["ma"], cu, moi, muc)):
        return []
    chac = [g for g in cac_cho(b, n["ma"], doi) if g["san"]]
    if ma:
        if chac:
            _ghi_so(b, n, f"phieu:{ma}", doi, chac, _nguon_moi(b, n, doi), ma)
        h = kho.mot(b, "SELECT doi FROM gia_moi WHERE tin=?", tin)
        _nho_doi(b, n, tin, [*(json.loads(h["doi"]) if h else []), *({**d, "phieu": ma} for d in doi)])
    return [_cho_trang(g) for g in chac]


def lui_phieu(b: str, ma: str, thu: bool) -> set[str]:
    """Phần của một lần chốt nằm ở các nơi khác Wiki. `thu`: chỉ xem lấy lại được không. Trả về các tệp về đúng từng byte."""
    if not thu:
        for x in kho.doc(b, "SELECT tin, doi FROM gia_moi WHERE instr(doi, ?)>0", ma):
            con = [d for d in json.loads(x["doi"]) if d.get("phieu") != ma]
            kho.ghi(b, "UPDATE gia_moi SET doi=? WHERE tin=?" if con else "DELETE FROM gia_moi WHERE ?<>'' AND tin=?", json.dumps(con, ensure_ascii=False), x["tin"])
    if not (h := kho.mot(b, "SELECT * FROM gia_da_doi WHERE ma=?", ma)):
        return set()
    ve = tinh_lui(b, json.loads(h["lui"]), json.loads(h["nd"])["goc"])
    if not thu:
        lui_lai(b, ma, ve)
        kho.ghi(b, "DELETE FROM gia_da_doi WHERE ma=?", ma)
    return ve["y_nguyen"]


async def chay_nen() -> None:
    """Đọc sẵn bảng giá, tài liệu của bot sau khi mở máy: lần đầu mất chừng một giây, đừng để câu đổi giá đầu tiên phải đợi."""
    await asyncio.sleep(25)
    for b in kho.moi_bo_nao():
        if bot_khach.co_bot(b):
            await asyncio.to_thread(lambda b=b: _so_mon(b, "", _cac_tep(b)))


# ---------- trong một lượt ----------
_O_DAU = {False: "Ngay dưới câu trả lời của bạn", True: "Người dùng đang nhắn qua Telegram, nơi không có thẻ này. Khi họ mở cuộc này ở trang Zero thì dưới câu trả lời"}


def kem_cau(l) -> str:
    """Người vừa nói giá, giờ hay phí mới: tính sẵn các chỗ còn số cũ trước khi Zero làm gì, và dặn Zero để thẻ lo, khỏi tự đi sửa từng tệp."""
    if l.thu or l.nen or not l.hoi or not (cau := l.hoi["chu"]) or not so_gia.cau_co_the(cau) or not cong_su.la_quan_ly(l.bo_nao, l.nguoi):
        return ""
    b, n = l.bo_nao, l.nguoi
    ghi_chu.dong_bo(b)
    cac = _cac_tep(b)
    mon = _so_mon(b, n["ma"], cac)
    if not so_gia.cau_doi(cau, mon) or not (doi := _doi_cua(b, n, cau, l.ma, cac, mon)):
        return ""
    _nho_doi(b, n, l.ma, doi)
    cho = cac_cho(b, n["ma"], doi)
    so = sum(g["san"] for g in cho)
    if not so and not any(d.get("chon") for d in doi):
        return ""
    chua = [f"{g['ten']} ghi \"{' '.join((d['truoc'][-40:] + d['cu'] + d['sau'][:12]).split())}\" ({g['tay'] or g['ngo']})" for g in cho if not g["san"] for d in g["dong"]]
    con = "; ".join(chua[:3]) + (f"; và {len(chua) - 3} chỗ nữa" if len(chua) > 3 else "")
    ke = "; ".join(f"{_nhan(d)} thành {_viet(d, d['moi'])}" for d in doi)
    return (f"[{_O_DAU[bool(l.tg)]} sẽ tự hiện một thẻ: {ke}, " + (f"kể {so} chỗ còn ghi số cũ, người dùng bấm một lần là {so} chỗ đó cùng đổi. " if so else "") + (f"Thẻ còn kể {len(chua)} chỗ chưa tích sẵn, người dùng xem rồi tự quyết: {con}. " if con else "") + ("Thẻ hỏi luôn đó là cỡ nào. " if any(d.get("chon") for d in doi) else "")
            + "Vì vậy đừng tự sửa các chỗ đó và đừng nói là chưa sửa được; chỉ nói một câu rằng bấm ở thẻ đó" + (", và một câu kể dòng nào chưa tích, vì sao. Đừng nói là đổi hết, đừng nói cả tệp đó chưa đổi. " if con else ". ") + "Câu này còn nhờ việc khác, hay nhờ sửa đúng một tệp nào, thì vẫn làm việc đó như thường.]\n")


def nhac_buoc(l) -> str:
    """Zero vừa đưa một tài liệu vào Wiki mà nó ghi giá, giờ, phí khác chỗ khác của tiệm: dặn là thẻ dưới câu trả lời lo việc đổi, khỏi liệt kê từng chỗ "em chưa sửa"."""
    if l.thu or l.nen or not l.hoi:
        return ""
    so = kho.mot(l.bo_nao, "SELECT count(*) n FROM wiki_ban WHERE ma=?", l.ma)["n"]
    if so == getattr(l, "gia_da_xem", 0) or not cong_su.la_quan_ly(l.bo_nao, l.nguoi):
        return ""
    l.gia_da_xem = so
    cac = _cac_tep(l.bo_nao)
    doi = _doi_cua(l.bo_nao, l.nguoi, "", l.ma, cac, _so_mon(l.bo_nao, l.nguoi["ma"], cac))
    if not (cho := [g for g in cac_cho(l.bo_nao, l.nguoi["ma"], doi) if g["san"]]):
        return ""
    return (f"[Tài liệu vừa ghi khác số đang có ở {len(cho)} chỗ của tiệm ({', '.join(g['ten'] for g in cho[:6])}). {_O_DAU[bool(l.tg)]} tự có một thẻ kể đủ từng chỗ, người dùng bấm một lần là các chỗ đó cùng đổi. "
            "Đừng tự sửa, đừng liệt kê lại các chỗ đó hay bảng giá cũ mới; chỉ nói một câu rằng bấm ở thẻ đó.]\n")


async def truoc_giao(l) -> None:
    if l.thu or l.nen or not l.hoi:
        return
    if kho.mot(l.bo_nao, "SELECT 1 FROM gia_moi WHERE tin=?", l.ma) or kho.mot(l.bo_nao, "SELECT 1 FROM wiki_ban WHERE ma=?", l.ma) or any(b_["ten"] == "mcp__zero__nho_dieu" and _CO_GI.search(json.dumps(b_["tham_so"])) for b_ in l.buoc.values()):
        r = await asyncio.to_thread(xem, l.bo_nao, l.nguoi, l.ma)
        if r["cho"] or any(d["chon"] for d in r["doi"]):
            l.ke("gia_moi", {"so": sum(g["san"] for g in r["cho"]), "doi": "; ".join(f"{d['nhan']} thành {d['moi']}" for d in r["doi"])})


# ---------- câu đã nói với khách khác ----------
def loi_gia_cu(b: str) -> Callable[[str, str], bool]:
    """Hàm cho biết một câu tiệm từng nói với khách, lúc đó, có nói số mà nay đã đổi không: câu đó không được làm mẫu cho khách sau, cũng không được gửi nữa."""
    ds = [(h["luc"], d, so_gia.SoMon({d["nhan"]: d["nhan"]}) if d["loai"] == "gia" else so_gia.SoMon({})) for h in kho.doc(b, "SELECT nd, luc FROM gia_da_doi") for d in json.loads(h["nd"])["goc"]]

    def cu(chu: str, luc: str) -> bool:
        return any(luc < khi and any(s.gia in d["cu"] and s.loai == d["loai"] and s.ten == d["ten"] for s in so_gia.cac_so(chu, mon)) or luc < khi and d["loai"] == "gia" and mon.tim(chu) and any(t.gia in d["cu"] for t in so_gia.cac_tien(chu)) for khi, d, mon in ds)
    return cu if ds else lambda chu, luc: False


# ---------- đường web ----------
router = APIRouter(prefix="/api/gia-moi")


@router.get("")
async def _xem(tin: str, n: dict = Depends(ai), b: str = Depends(bo)):
    if viec := wiki._dang.get(tin):  # đang chắt tài liệu ở nền
        await asyncio.wait([viec], timeout=100)
    return await asyncio.to_thread(xem, b, n, tin)


@router.post("")
async def _doi(tin: str = can(), cho: list[str] = Body(), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    await asyncio.to_thread(doi_het, b, n, tin, cho)
    await _soan_lai(b, n)
    return await asyncio.to_thread(xem, b, n, tin)


async def _soan_lai(b: str, n: dict) -> None:
    """Câu Zero để sẵn cho khách đang đợi mà còn nói số cũ thì viết lại."""
    la_cu = await asyncio.to_thread(loi_gia_cu, b)
    for x in kho.doc(b, "SELECT cuoc, chu, luc FROM bk_nhap WHERE bot<>'' ORDER BY luc DESC LIMIT 200"):
        if la_cu(x["chu"], x["luc"]):
            bot_khach._cho_viet_lai(b, x["cuoc"], n["ma"], True)


@router.post("/lay-lai")
def _lay_lai(ma: str = can(), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    return lay_lai(b, n, ma)


@router.post("/co")
def _chon_co(tin: str = can(), ten: str = can(), co: str = can(), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    """Người vừa nói rõ đó là cỡ nào."""
    h = kho.mot(b, "SELECT doi FROM gia_moi WHERE tin=? AND nguoi=?", tin, n["ma"])
    doi = json.loads(h["doi"]) if h else []
    for d in doi:
        if d["ten"] == ten and d.get("chon") and (c := next((c for c in d["chon"] if c["co"] == co), None)):
            d |= {"co": co, "cu": [c["cu"]]}
            del d["chon"]
            kho.ghi(b, "UPDATE gia_moi SET doi=? WHERE tin=?", json.dumps(doi, ensure_ascii=False), tin)
            return xem(b, n, tin)
    raise Loi("Chỗ này đã được chọn rồi.", ma=409)
