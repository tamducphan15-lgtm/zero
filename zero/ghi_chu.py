"""Tệp .md trong thư mục làm việc: đọc chữ, và chỉ mục tệp nào nối tới tệp nào, để đổi tên thì liên kết không gãy. Bảng khai ở `so_cu`."""

import os
import re
import threading
import time
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

from . import kho

TRAN_DOC = 1_000_000
KHONG_PHAI = (f"{kho.TRONG_CHAT}/", f"{kho.TRONG_CHAT_CU}/")  # tài liệu gốc người dùng gửi lên trong chat: không phải ghi chú
NHIP = 2.0  # giây: hai lần đối chiếu thư mục liền nhau thì thôi
khoa_ghi: dict[str, threading.RLock] = defaultdict(threading.RLock)
_soat_luc: dict[str, float] = {}
tep_khac: dict[str, dict[str, str]] = {}  # tên ảnh, tệp đính trong ghi chú, để `![[ảnh.png]]` tìm ra chỗ


# ---------- chữ ----------
_DAU = re.compile(r"\A---[ \t]*\n(.*?)\n(?:---|\.\.\.)[ \t]*(?:\n|\Z)", re.S)
_MA = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?(?:^[ \t]*\1[ \t]*$|\Z)|`[^`\n]+`", re.S | re.M)
NOI = re.compile(r"(!?)\[\[([^\[\]\n|#^]*)(?:[#^][^\[\]\n|]*)?(?:\\?\|([^\[\]\n]*))?\]\]")
_NOI_MD = re.compile(r"(?<!!)(\[[^\]\n]*\])\(\s*<?([^)>\n]+?\.md)(#[^)>\n]*)?>?\s*\)", re.I)
CHAN = re.compile(r"^\[\^(\d+)\]:[ \t]*(.*)$", re.M)


def nfc(chu: str) -> str:
    return unicodedata.normalize("NFC", chu)


def khoa_ten(ten: str) -> str:
    return re.sub(r"\.md$", "", nfc(ten).strip().strip("/").lower())


def tach_dau(chu: str) -> tuple[dict, str]:
    """Phần đầu trang kiểu Obsidian: `khoá: giá trị`, danh sách `[a, b]` hay các dòng `- a`."""
    m = _DAU.match(chu)
    if not m:
        return {}, chu
    ra, khoa = {}, ""
    for d in m[1].split("\n"):
        if k := re.match(r"([\w-]+)[ \t]*:[ \t]*(.*)$", d):
            khoa, gia = k[1], k[2].strip()
            ra[khoa] = (
                [x.strip().strip("'\"") for x in gia[1:-1].split(",") if x.strip()]
                if gia[:1] == "[" and gia[-1:] == "]"
                else gia.strip("'\"")
            )
        elif khoa and (k := re.match(r"\s*-\s+(.+)$", d)):
            ra[khoa] = [*(ra[khoa] if isinstance(ra[khoa], list) else []), k[1].strip().strip("'\"")]
    return ra, chu[m.end() :]


def bi_danh(dau: dict) -> list[str]:
    v = dau.get("aliases") or dau.get("alias") or []
    return [t for t in (v if isinstance(v, list) else [v]) if t]


def tach_doan(than: str) -> list[str]:
    """Các đoạn chừng 600 chữ, không đoạn nào vắt qua hai mục; đoạn mang theo tên mục của nó."""
    ra, muc, gom = [], "", ""
    for d in CHAN.sub("", than).split("\n"):
        dau_muc = re.match(r"#{1,6}\s+(.+)", d)
        if gom and (dau_muc or len(gom) + len(d) > 600):
            ra.append(gom)
            gom = ""
        if dau_muc:
            muc = dau_muc[1].strip()
        elif d.strip():
            gom = f"{gom}\n{d.rstrip()}" if gom else f"{muc}: {d.strip()}" if muc else d.rstrip()
    return [d[i : i + 1500] for d in [*ra, gom] if d for i in range(0, len(d), 1500)]


def nguon_cua(chu: str) -> list[dict]:
    """Nguồn ghi ở cuối trang: {so, ten, tep, trich, ghi}. tep trống là lời người dùng hay một ghi chú khác viết bằng chữ."""
    ra = []
    for m in CHAN.finditer(chu):
        l = re.match(r"\[([^\]]+)\]\(<?([^)>]+)>?\)", m[2])
        trich = re.search(r'"(.+)"', m[2])
        ra.append(
            {
                "so": int(m[1]),
                "ten": l[1] if l else re.split(r"[,:] ", m[2])[0],
                "tep": l[2] if l else "",
                "trich": trich[1] if trich else "",
                "ghi": re.sub(r'\s*:?\s*".+"', "", m[2][l.end() :] if l else m[2]).strip(" ,."),
            }
        )
    return ra


# ---------- tệp và chỉ mục ----------
def goc_tep(bo_nao: str) -> Path:
    return kho.thu_muc_tep(bo_nao).resolve()


_NGOAI = (".", "~", *KHONG_PHAI)


def _an(duong: str) -> bool:
    return duong.startswith(_NGOAI) or "/." in duong or "/~" in duong


def _di(goc: Path):
    """Mọi tệp trong thư mục làm việc, trừ chỗ ẩn: (đường tương đối, mục)."""
    return _di_trong(goc, goc)


def _di_trong(goc: Path, cho: Path):
    dau = len(str(goc).rstrip("\\")) + 1
    for m in kho.cac_tep(cho):
        if not _an(duong := m.path[dau:].replace("\\", "/")) and not kho.cua_nha(Path(m.path)):
            yield duong, m


def _moc(st: os.stat_result) -> tuple[str, float, float]:
    """(dấu của bản đang nằm trên đĩa, lúc sửa, lúc tạo)."""
    return f"{st.st_mtime_ns}:{st.st_size}", st.st_mtime, min(getattr(st, "st_birthtime", st.st_mtime), st.st_mtime)


def doc_tep(p: Path) -> str:
    return p.read_bytes()[:TRAN_DOC].decode("utf-8-sig", "replace").replace("\r\n", "\n")


def _thu_doc(p: Path) -> str | None:
    try:
        return None if kho.chua_tai_ve(p.stat()) else doc_tep(p)  # đọc tệp OneDrive chưa tải là kéo cả kho về máy
    except OSError:  # chương trình khác đang giữ tệp, hay tệp vừa bị xoá: để lần sau
        return None


def phan_tich(duong: str, chu: str, tao: float) -> dict:
    dau, than = tach_dau(chu)
    sach = _MA.sub(" ", CHAN.sub("", than))
    noi = {
        (khoa_ten(m[2]), nfc(m[2]).strip())
        for m in NOI.finditer(sach)
        if m[2].strip() and (not re.search(r"\.\w{2,5}$", m[2].strip()) or m[2].strip().lower().endswith(".md"))
    }
    noi |= {
        (khoa_ten(t.rsplit("/", 1)[-1]), t.rsplit("/", 1)[-1][:-3])
        for t in (unquote(m[2]).strip() for m in _NOI_MD.finditer(sach))
        if "://" not in t
    }
    ten, nguon = Path(duong).stem, nguon_cua(chu)
    for khoa in ("ngay", "created", "date"):
        try:
            tao = min(tao, datetime.fromisoformat(str(dau.get(khoa))).timestamp())
        except (ValueError, OSError):
            pass
    return {
        "ten": ten,
        "tao": tao,
        "dai": len(than),
        "khoa": {khoa_ten(ten), khoa_ten(duong), *map(khoa_ten, bi_danh(dau))},
        "noi": noi | {(f"tep:{n['tep']}", n["ten"]) for n in nguon if n["tep"]},
    }


def dong_bo(bo_nao: str, ngay: bool = False) -> None:
    """Chỉ mục theo kịp thư mục: tệp mới, đã sửa, đã xoá, dù ai sửa. Chỉ đọc lại tệp có giờ sửa hay cỡ đã khác."""
    vua_xong = lambda: not ngay and time.monotonic() - _soat_luc.get(bo_nao, -1e9) < NHIP
    if vua_xong():
        return
    with khoa_ghi[bo_nao]:
        if vua_xong():  # nơi khác vừa làm xong trong lúc đợi
            return
        goc, thay, khac = goc_tep(bo_nao), {}, {}
        for duong, m in _di(goc):
            if duong.lower().endswith(".md"):
                thay[duong] = _moc(m.stat())
            else:
                khac.setdefault(nfc(m.name).lower(), duong)
        tep_khac[bo_nao] = khac
        cu = {h["duong"]: h for h in kho.doc(bo_nao, "SELECT duong, so, moc FROM ghi_chu")}
        _vao_chi_muc(bo_nao, goc, cu, thay)
        _soat_luc[bo_nao] = time.monotonic()


def _vao_chi_muc(bo_nao: str, goc: Path, cu: dict[str, dict], thay: dict[str, tuple]) -> None:
    """Đưa chỉ mục từ `cu` (hàng đang có) tới `thay` (tệp đang có, kèm `_moc`)."""
    bo_ = [h["so"] for d, h in cu.items() if d not in thay]
    moi = [d for d, t in thay.items() if d not in cu or cu[d]["moc"] != t[0]]
    for i in range(0, max(len(moi), bool(bo_)), 200):  # từng mẻ, để nơi khác còn ghi được vào sổ
        with ThreadPoolExecutor(8) as nhom:  # lần đầu mở mỗi tệp, Windows quét virus mất chừng 20 mili giây
            me = [
                (d, phan_tich(d, chu, thay[d][2]))
                for d, chu in zip(moi[i : i + 200], nhom.map(lambda d: _thu_doc(goc / d), moi[i : i + 200]))
                if chu is not None
            ]
        with kho.mo(bo_nao) as con:
            for so in [*(bo_ if i == 0 else []), *(cu[d]["so"] for d, _ in me if d in cu)]:
                con.execute("DELETE FROM ghi_chu WHERE so=?", (so,))
                con.execute("DELETE FROM ghi_chu_ten WHERE ghi_chu=?", (so,))
                con.execute("DELETE FROM ghi_chu_noi WHERE tu=?", (so,))
            for d, t in me:
                so = con.execute(
                    "INSERT INTO ghi_chu(duong, ten, moc, tao, sua, dai, xem_lai, nguon, mau_thuan) VALUES(?,?,?,?,?,?,'',0,0)",
                    (d, t["ten"], thay[d][0], t["tao"], thay[d][1], t["dai"]),
                ).lastrowid
                con.executemany("INSERT INTO ghi_chu_ten VALUES(?,?)", [(k, so) for k in t["khoa"]])
                con.executemany("INSERT INTO ghi_chu_noi VALUES(?,?,?)", [(so, *n) for n in t["noi"]])


def can_soat(bo_nao: str) -> None:
    """Zero vừa tự đổi tệp: lần xem tới phải đối chiếu lại ngay, không đợi hết nhịp."""
    _soat_luc.pop(bo_nao, None)


def tim_trang(bo_nao: str, ten: str) -> dict | None:
    """Trang mang tên, tên gọi khác hay đường dẫn này; không khớp dấu thì nhận trang duy nhất khớp khi bỏ dấu."""
    khoa = khoa_ten(re.split(r"[#|]", ten.strip().strip("[]"))[0])
    ds = kho.doc(
        bo_nao, "SELECT DISTINCT g.* FROM ghi_chu_ten t JOIN ghi_chu g ON g.so=t.ghi_chu WHERE t.khoa=? ORDER BY length(g.duong)", khoa
    )
    if not ds:
        ds = kho.doc(
            bo_nao, "SELECT DISTINCT g.* FROM ghi_chu_ten t JOIN ghi_chu g ON g.so=t.ghi_chu WHERE bo_dau(t.khoa)=?", kho.bo_dau(khoa)
        )
        ds = ds if len(ds) == 1 else []
    return ds[0] if ds else None


def noi_toi(bo_nao: str, duong: str) -> tuple[set[str], list[str]]:
    """Ai đang nối tới ghi chú này bằng tên tệp hay đường dẫn: (các cách viết tên thật sự dẫn tới nó, đường của các ghi chú nối tới). Nối bằng tên gọi khác thì đổi tên tệp vẫn tới nên không kể."""
    ten = [kho.bo_dau(khoa_ten(t)) for t in (Path(duong).stem, duong)]
    ds = kho.doc(
        bo_nao,
        "SELECT DISTINCT n.den, g.duong FROM ghi_chu_noi n JOIN ghi_chu g ON g.so=n.tu WHERE bo_dau(n.den) IN (?,?) OR n.den=?",
        *ten,
        f"tep:{duong}",
    )
    return {d for d in {h["den"] for h in ds} if (tim_trang(bo_nao, d) or {}).get("duong") == duong}, sorted({h["duong"] for h in ds})


def doi_noi(chu: str, ten, md=lambda duong: "") -> tuple[str, int]:
    """Đổi đích của liên kết trong một ghi chú: `ten(tên)` cho `[[tên]]`, `md(đường)` cho `[chữ](đường.md)`, trả về đích mới, trống là giữ nguyên. Chữ trong khối mã và đoạn trích ở phần nguồn không phải liên kết."""
    dem = 0

    def thay(mau: re.Pattern, viet, tranh: list[tuple[int, int]], chu: str) -> str:
        def mot(m: re.Match) -> str:
            nonlocal dem
            moi = "" if any(a <= m.start() < b for a, b in tranh) else viet(m)
            dem += bool(moi)
            return moi or m[0]

        return mau.sub(mot, chu)

    def noi(m: re.Match) -> str:
        den = m[2].strip() and ten(m[2].strip())
        return den and f"{m[1]}[[{den}{m[0][m.end(2) - m.start() :]}"

    khoi = [m.span() for m in _MA.finditer(chu)]
    chu = thay(NOI, noi, khoi + [m.span() for m in CHAN.finditer(chu)], chu)
    return thay(
        _NOI_MD, lambda m: (den := md(m[2].strip())) and f"{m[1]}(<{den}{m[3] or ''}>)", [m.span() for m in _MA.finditer(chu)], chu
    ), dem


def tep_nhung(bo_nao: str, ten: str) -> str | None:
    """Đường dẫn thật của `![[ảnh.png]]`. Ghi kèm thư mục thì theo đúng chỗ đó, vì hai thư mục có thể có hai ảnh trùng tên."""
    ten, goc = nfc(ten).strip().lstrip("/"), goc_tep(bo_nao).resolve()
    if "/" in ten and (p := (goc / ten).resolve()).is_relative_to(goc) and p.is_file():
        return nfc(p.relative_to(goc).as_posix())
    return tep_khac.get(bo_nao, {}).get(ten.rsplit("/", 1)[-1].lower())
