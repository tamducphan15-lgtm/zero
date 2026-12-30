"""Ghi chú .md trong thư mục làm việc của bộ não: chỉ mục theo kịp tệp dù ai sửa, tìm không gọi model, đọc và thay một tệp. Bảng khai ở mảng `wiki`."""
import hashlib
import math
import os
import re
import threading
import time
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

from . import kho
from .loi import Loi

MOI_TRANG, TRAN_DOC, GIU_BAN = 1000, 1_000_000, 30
WIKI, NGAY = "Wiki", "Ghi chú ngày"
KHONG_PHAI = ("gui-len/",)  # tài liệu gốc người dùng gửi lên trong chat: không phải ghi chú
NHIP = 2.0  # giây: hai lần đối chiếu thư mục liền nhau thì thôi
khoa_ghi: dict[str, threading.RLock] = defaultdict(threading.RLock)
_soat_luc: dict[str, float] = {}
bo_dau = lru_cache(50_000)(kho.bo_dau)  # cho tên và khoá liên kết: mỗi lần mở Wiki lại bỏ dấu đúng ngần ấy chữ
tep_khac: dict[str, dict[str, str]] = {}  # tên ảnh, tệp đính trong ghi chú, để `![[ảnh.png]]` tìm ra chỗ


# ---------- chữ ----------
_BO_DAU = set("là và thì mà của cho với nhé nha ạ à ơi đi có được rồi cũng một các những này đó kia khi trong lại theo sẽ đang đã câu trả lời anh chị em tôi mình bạn zero gì nào sao thế bao nhiêu ai đâu mấy không biết "
              "giúp hỏi xem nói làm ở từ đến tới bị như về vậy thế hay hoặc nếu tại vì nên phải cần muốn hiện nay bên ra vào lên trên dưới ta họ nó lúc chưa vừa mới chỉ còn nữa".split())
BO_TU = {kho.bo_dau(t) for t in _BO_DAU}
_DAU = re.compile(r"\A---[ \t]*\n(.*?)\n(?:---|\.\.\.)[ \t]*(?:\n|\Z)", re.S)
_MA = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?(?:^[ \t]*\1[ \t]*$|\Z)|`[^`\n]+`", re.S | re.M)
NOI = re.compile(r"(!?)\[\[([^\[\]\n|#^]*)(?:[#^][^\[\]\n|]*)?(?:\\?\|([^\[\]\n]*))?\]\]")
_NOI_MD = re.compile(r"(?<!!)(\[[^\]\n]*\])\(\s*<?([^)>\n]+?\.md)(#[^)>\n]*)?>?\s*\)", re.I)
CHAN = re.compile(r"^\[\^(\d+)\]:[ \t]*(.*)$", re.M)
Y = re.compile(r"^\s*[-*]\s+(.*?)((?:\s*\[\^\d+\])*)\s*$")
MAU_THUAN = re.compile(r'^- "(.*)"((?: \[\^\d+\])*) và "(.*)"((?: \[\^\d+\])*) không khớp nhau\.')
PHU = ("## Mâu thuẫn", "## Liên quan")


def nfc(chu: str) -> str:
    return unicodedata.normalize("NFC", chu)


def chi_chu(chu: str) -> str:
    """Chỉ còn chữ và số, để so hai đoạn mà không vướng dấu câu, bảng, định dạng."""
    return " ".join(re.findall(r"\w+", nfc(chu).lower()))


def khoa_ten(ten: str) -> str:
    return re.sub(r"\.md$", "", nfc(ten).strip().strip("/").lower())


def tu_chinh(chu: str) -> list[str]:
    """Từ đáng tìm trong câu, còn nguyên dấu. Gõ không dấu thì bỏ từ đệm theo mặt chữ không dấu."""
    ds = re.findall(r"\w+", nfc(chu).lower())
    bo_ = _BO_DAU if kho.bo_dau(chu) != nfc(chu).lower() else BO_TU
    return list(dict.fromkeys(t for t in ds if t not in bo_ and (len(t) > 1 or t.isdigit())))


def cac_so(chu: str) -> set[str]:
    return {re.sub(r"\D", "", s) for s in re.findall(r"\d+(?:[.,]\d+)*", chu)}


def ngay_viet(iso: str) -> str:
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def tach_dau(chu: str) -> tuple[dict, str]:
    """Phần đầu trang kiểu Obsidian: `khoá: giá trị`, danh sách `[a, b]` hay các dòng `- a`."""
    m = _DAU.match(chu)
    if not m:
        return {}, chu
    ra, khoa = {}, ""
    for d in m[1].split("\n"):
        if k := re.match(r"([\w-]+)[ \t]*:[ \t]*(.*)$", d):
            khoa, gia = k[1], k[2].strip()
            ra[khoa] = [x.strip().strip("'\"") for x in gia[1:-1].split(",") if x.strip()] if gia[:1] == "[" and gia[-1:] == "]" else gia.strip("'\"")
        elif khoa and (k := re.match(r"\s*-\s+(.+)$", d)):
            ra[khoa] = [*(ra[khoa] if isinstance(ra[khoa], list) else []), k[1].strip().strip("'\"")]
    return ra, chu[m.end():]


def dat_dau(chu: str, **khoa: str) -> str:
    """Đổi vài khoá ở đầu trang, giữ nguyên các dòng người dùng tự thêm."""
    m = _DAU.match(chu)
    dong, than = (m[1].split("\n"), chu[m.end():]) if m else ([], "\n" + chu.lstrip("\n"))
    for k, v in khoa.items():
        i = next((i for i, d in enumerate(dong) if re.match(rf"{k}\s*:", d)), None)
        if i is None:
            dong.append(f"{k}: {v}")
        else:
            j = i + 1
            while j < len(dong) and re.match(r"\s*-\s", dong[j]):
                j += 1
            dong[i:j] = [f"{k}: {v}"]
    return "---\n" + "\n".join(dong) + "\n---\n" + than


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
    return [d[i:i + 1500] for d in [*ra, gom] if d for i in range(0, len(d), 1500)][:MOI_TRANG]


def nguon_cua(chu: str) -> list[dict]:
    """Nguồn ghi ở cuối trang: {so, ten, tep, trich, ghi}. tep trống là lời người dùng hay một ghi chú khác viết bằng chữ."""
    ra = []
    for m in CHAN.finditer(chu):
        l = re.match(r"\[([^\]]+)\]\(<?([^)>]+)>?\)", m[2])
        trich = re.search(r'"(.+)"', m[2])
        ra.append({"so": int(m[1]), "ten": l[1] if l else re.split(r"[,:] ", m[2])[0], "tep": l[2] if l else "", "trich": trich[1] if trich else "", "ghi": re.sub(r'\s*:?\s*".+"', "", m[2][l.end():] if l else m[2]).strip(" ,.")})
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
    noi = {(khoa_ten(m[2]), nfc(m[2]).strip()) for m in NOI.finditer(sach) if m[2].strip() and (not re.search(r"\.\w{2,5}$", m[2].strip()) or m[2].strip().lower().endswith(".md"))}
    noi |= {(khoa_ten(t.rsplit("/", 1)[-1]), t.rsplit("/", 1)[-1][:-3]) for t in (unquote(m[2]).strip() for m in _NOI_MD.finditer(sach)) if "://" not in t}
    ten, nguon = Path(duong).stem, nguon_cua(chu)
    for khoa in ("ngay", "created", "date"):
        try:
            tao = min(tao, datetime.fromisoformat(str(dau.get(khoa))).timestamp())
        except (ValueError, OSError):
            pass
    return {"ten": ten, "tao": tao, "dai": len(than), "xem_lai": str(dau.get("xem_lai") or "")[:10], "nguon": len(nguon), "mau_thuan": sum(bool(MAU_THUAN.match(d)) for d in than.split("\n")),
            "khoa": {khoa_ten(ten), khoa_ten(duong), *map(khoa_ten, bi_danh(dau))}, "noi": noi | {(f"tep:{n['tep']}", n["ten"]) for n in nguon if n["tep"]}, "doan": tach_doan(than) or [""]}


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


def _dong_bo_wiki(bo_nao: str) -> None:
    """Như `dong_bo` nhưng chỉ đi trong `Wiki/`, nên không tốn thêm khi các thư mục khác có hàng nghìn tệp."""
    with khoa_ghi[bo_nao]:
        goc = goc_tep(bo_nao)
        cho = kho.that(goc / WIKI)
        thay = {d: _moc(m.stat()) for d, m in _di_trong(goc, cho) if d.lower().endswith(".md")} if cho.is_relative_to(goc) else {}
        _vao_chi_muc(bo_nao, goc, {h["duong"]: h for h in kho.doc(bo_nao, "SELECT duong, so, moc FROM ghi_chu WHERE duong LIKE ?", WIKI + "/%")}, thay)


def theo_kip(bo_nao: str, duong: str) -> dict | None:
    """Như `dong_bo` nhưng chỉ xem đúng một tệp, nên không tốn thêm khi thư mục có hàng nghìn tệp. Trả về hàng chỉ mục của nó, None là tệp không còn."""
    with khoa_ghi[bo_nao]:
        goc = goc_tep(bo_nao)
        try:
            p = kho.that(goc / duong)  # tên đúng chữ hoa, chữ thường như đang nằm trên đĩa
            that, thay = p.relative_to(goc).as_posix(), _moc(p.stat())
        except (OSError, ValueError):
            that, thay = duong, None
        cu = {h["duong"]: h for h in kho.doc(bo_nao, "SELECT duong, so, moc FROM ghi_chu WHERE duong IN (?,?)", duong, that)}
        _vao_chi_muc(bo_nao, goc, cu, {that: thay} if thay and that.lower().endswith(".md") and not _an(that) else {})
        return kho.mot(bo_nao, "SELECT * FROM ghi_chu WHERE duong=?", that)


def _vao_chi_muc(bo_nao: str, goc: Path, cu: dict[str, dict], thay: dict[str, tuple]) -> None:
    """Đưa chỉ mục từ `cu` (hàng đang có) tới `thay` (tệp đang có, kèm `_moc`)."""
    bo_ = [h["so"] for d, h in cu.items() if d not in thay]
    moi = [d for d, t in thay.items() if d not in cu or cu[d]["moc"] != t[0]]
    for i in range(0, max(len(moi), bool(bo_)), 200):  # từng mẻ, để nơi khác còn ghi được vào sổ
        with ThreadPoolExecutor(8) as nhom:  # lần đầu mở mỗi tệp, Windows quét virus mất chừng 20 mili giây
            me = [(d, phan_tich(d, chu, thay[d][2])) for d, chu in zip(moi[i:i + 200], nhom.map(lambda d: _thu_doc(goc / d), moi[i:i + 200])) if chu is not None]
        with kho.mo(bo_nao) as con:
            for so in [*(bo_ if i == 0 else []), *(cu[d]["so"] for d, _ in me if d in cu)]:
                con.execute("DELETE FROM ghi_chu WHERE so=?", (so,))
                con.execute("DELETE FROM ghi_chu_ten WHERE ghi_chu=?", (so,))
                con.execute("DELETE FROM ghi_chu_noi WHERE tu=?", (so,))
                con.execute("DELETE FROM ghi_chu_doan WHERE rowid>=? AND rowid<?", (so * MOI_TRANG, (so + 1) * MOI_TRANG))
            for d, t in me:
                so = con.execute("INSERT INTO ghi_chu(duong, ten, moc, tao, sua, dai, xem_lai, nguon, mau_thuan) VALUES(?,?,?,?,?,?,?,?,?)",
                                 (d, t["ten"], thay[d][0], t["tao"], thay[d][1], t["dai"], t["xem_lai"], t["nguon"], t["mau_thuan"])).lastrowid
                con.executemany("INSERT INTO ghi_chu_ten VALUES(?,?)", [(k, so) for k in t["khoa"]])
                con.executemany("INSERT INTO ghi_chu_noi VALUES(?,?,?)", [(so, *n) for n in t["noi"]])
                ten = kho.bo_dau(" ".join(sorted({k.rsplit("/", 1)[-1] for k in t["khoa"]})))
                con.executemany("INSERT INTO ghi_chu_doan(rowid, ten, chu, goc) VALUES(?,?,?,?)", [(so * MOI_TRANG + j, ten, kho.bo_dau(c), c) for j, c in enumerate(t["doan"])])


def can_soat(bo_nao: str) -> None:
    """Zero vừa tự đổi tệp: lần xem Wiki tới phải đối chiếu lại ngay, không đợi hết nhịp."""
    _soat_luc.pop(bo_nao, None)


def nen_dong_bo(bo_nao: str) -> None:
    """Câu hỏi không đợi: tìm trên chỉ mục đang có, đối chiếu thư mục ở luồng khác."""
    if time.monotonic() - _soat_luc.get(bo_nao, -1e9) > NHIP:
        threading.Thread(target=dong_bo, args=(bo_nao,), daemon=True).start()


def tim_trang(bo_nao: str, ten: str) -> dict | None:
    """Trang mang tên, tên gọi khác hay đường dẫn này; không khớp dấu thì nhận trang duy nhất khớp khi bỏ dấu."""
    khoa = khoa_ten(re.split(r"[#|]", ten.strip().strip("[]"))[0])
    ds = kho.doc(bo_nao, "SELECT DISTINCT g.* FROM ghi_chu_ten t JOIN ghi_chu g ON g.so=t.ghi_chu WHERE t.khoa=? ORDER BY g.duong NOT LIKE 'Wiki/%', length(g.duong)", khoa)
    if not ds:
        ds = kho.doc(bo_nao, "SELECT DISTINCT g.* FROM ghi_chu_ten t JOIN ghi_chu g ON g.so=t.ghi_chu WHERE bo_dau(t.khoa)=?", kho.bo_dau(khoa))
        ds = ds if len(ds) == 1 else []
    return ds[0] if ds else None


def trang_de_ghi(bo_nao: str, ten: str) -> dict | None:
    """Như `tim_trang`, dùng trước khi ghi: xem lại trên đĩa mọi trang Wiki có thể là đích, kẻo ghi đè hay viết trùng tệp vừa được chuyển, chép vào. Trang chỉ mục trỏ tới đã mất thì có thể nằm ở bất cứ đâu: quét cả thư mục."""
    cu = tim_trang(bo_nao, ten)
    if cu and not theo_kip(bo_nao, cu["duong"]):
        dong_bo(bo_nao, True)
    else:
        _dong_bo_wiki(bo_nao)
    return tim_trang(bo_nao, ten)


def noi_toi(bo_nao: str, duong: str) -> tuple[set[str], list[str]]:
    """Ai đang nối tới ghi chú này bằng tên tệp hay đường dẫn: (các cách viết tên thật sự dẫn tới nó, đường của các ghi chú nối tới). Nối bằng tên gọi khác thì đổi tên tệp vẫn tới nên không kể."""
    ten = [kho.bo_dau(khoa_ten(t)) for t in (Path(duong).stem, duong)]
    ds = kho.doc(bo_nao, "SELECT DISTINCT n.den, g.duong FROM ghi_chu_noi n JOIN ghi_chu g ON g.so=n.tu WHERE bo_dau(n.den) IN (?,?) OR n.den=?", *ten, f"tep:{duong}")
    return {d for d in {h["den"] for h in ds} if (tim_trang(bo_nao, d) or {}).get("duong") == duong}, sorted({h["duong"] for h in ds})


def doi_noi(chu: str, wiki, md=lambda duong: "") -> tuple[str, int]:
    """Đổi đích của liên kết trong một ghi chú: `wiki(tên)` cho `[[tên]]`, `md(đường)` cho `[chữ](đường.md)`, trả về đích mới, trống là giữ nguyên. Chữ trong khối mã và đoạn trích ở phần nguồn không phải liên kết."""
    dem = 0

    def thay(mau: re.Pattern, viet, tranh: list[tuple[int, int]], chu: str) -> str:
        def mot(m: re.Match) -> str:
            nonlocal dem
            moi = "" if any(a <= m.start() < b for a, b in tranh) else viet(m)
            dem += bool(moi)
            return moi or m[0]
        return mau.sub(mot, chu)

    def noi(m: re.Match) -> str:
        den = m[2].strip() and wiki(m[2].strip())
        return den and f"{m[1]}[[{den}{m[0][m.end(2) - m.start():]}"
    khoi = [m.span() for m in _MA.finditer(chu)]
    chu = thay(NOI, noi, khoi + [m.span() for m in CHAN.finditer(chu)], chu)
    return thay(_NOI_MD, lambda m: (den := md(m[2].strip())) and f"{m[1]}(<{den}{m[3] or ''}>)", [m.span() for m in _MA.finditer(chu)], chu), dem


def doc_theo_ten(goc: Path, ten: str) -> str | None:
    """Chữ của ghi chú mang tên này, tìm thẳng trên tệp nên không cần chỉ mục. Nhiều tệp cùng tên thì gộp."""
    khoa, ds = kho.bo_dau(khoa_ten(ten)), [(kho.bo_dau(khoa_ten(d)), Path(m.path)) for d, m in _di(goc) if d.lower().endswith(".md")]
    ra = [_thu_doc(p) or "" for k, p in ds if khoa in (k, k.rsplit("/", 1)[-1])] or [c for _, p in ds if (c := _thu_doc(p)) and khoa in map(kho.bo_dau, map(khoa_ten, bi_danh(tach_dau(c)[0])))]
    return "\n".join(ra) if ra else None


def tep_trang(bo_nao: str, duong: str) -> Path:
    goc = goc_tep(bo_nao)
    p = kho.that(goc / duong)
    if not p.is_relative_to(goc) or p.suffix.lower() != ".md":
        raise Loi("Ghi chú này nằm ngoài bộ não đang mở.", ma=403)
    if not p.is_file():
        raise Loi("Ghi chú này không còn.", "Có thể đã đổi tên hay xoá ở chỗ khác.", 404)
    return p


def bam_chu(chu: str) -> str:
    return hashlib.sha1(chu.encode()).hexdigest()


def tep_nhung(bo_nao: str, ten: str) -> str | None:
    """Đường dẫn thật của `![[ảnh.png]]`. Ghi kèm thư mục thì theo đúng chỗ đó, vì hai thư mục có thể có hai ảnh trùng tên."""
    ten, goc = nfc(ten).strip().lstrip("/"), goc_tep(bo_nao).resolve()
    if "/" in ten and (p := (goc / ten).resolve()).is_relative_to(goc) and p.is_file():
        return nfc(p.relative_to(goc).as_posix())
    return tep_khac.get(bo_nao, {}).get(ten.rsplit("/", 1)[-1].lower())


def _nhu_cu(p: Path, chu: str) -> bytes:
    """Chữ mới viết đúng kiểu tệp đang có: dấu đầu tệp và dấu xuống dòng của Notepad, Excel thì giữ nguyên."""
    tho = p.read_bytes() if p.is_file() else b""
    return (b"\xef\xbb\xbf" if tho.startswith(b"\xef\xbb\xbf") else b"") + (chu.replace("\n", "\r\n") if b"\r\n" in tho else chu).encode("utf-8")


def ghi_tep(bo_nao: str, duong: str, chu: str | None, ma: str) -> None:
    """Đổi một trang (None là bỏ), giữ chữ cũ để hoàn tác. Ghi ra tệp tạm rồi thay, để OneDrive và Obsidian không thấy tệp dở."""
    p = goc_tep(bo_nao) / duong
    truoc = doc_tep(p) if p.is_file() else None
    if chu is None:
        p.unlink()
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        tam = p.with_name(f".{p.name}.{kho.ma_moi()}")
        tam.write_bytes(_nhu_cu(p, chu))
        kho.doi_cho(tam, p)
    kho.ghi(bo_nao, "DELETE FROM wiki_ban WHERE luc<?", (datetime.now().astimezone() - timedelta(days=GIU_BAN)).isoformat())
    kho.them(bo_nao, "wiki_ban", ma=ma, duong=duong, truoc=truoc, sau=bam_chu(chu or ""), luc=kho.bay_gio())
    theo_kip(bo_nao, duong)


def hoan_tac(bo_nao: str, ma: str) -> None:
    """Đưa các trang về trước lần đổi `ma`. Trang nào đã bị sửa tiếp thì không đụng vào trang nào cả."""
    with khoa_ghi[bo_nao]:
        ds = kho.doc(bo_nao, "SELECT * FROM wiki_ban WHERE ma=? ORDER BY so DESC", ma)
        cuoi = {b["duong"]: b for b in reversed(ds)}
        for d, b in cuoi.items():
            p = goc_tep(bo_nao) / d
            if bam_chu(doc_tep(p) if p.is_file() else "") != b["sau"]:
                raise Loi(f"Ghi chú {Path(d).stem} đã được sửa sau lần đó nên không hoàn tác được.", "Mở ghi chú để sửa tay.", 409)
        for b in ds:
            p = goc_tep(bo_nao) / b["duong"]
            if b["truoc"] is None:
                p.unlink(missing_ok=True)
            else:
                p.write_bytes(_nhu_cu(p, b["truoc"]))
        kho.ghi(bo_nao, "DELETE FROM wiki_ban WHERE ma=?", ma)
        for d in cuoi:
            theo_kip(bo_nao, d)


def ten_tep(ten: str) -> str:
    ten = re.sub(r'[<>:"/\\|?*#^\[\]\x00-\x1f]+', " ", nfc(ten))
    ten = " ".join(ten.split()).strip(". ")[:90]
    if not ten:
        raise Loi("Chưa có tên ghi chú.")
    return ten


# ---------- tìm, không gọi model ----------
def tim(bo_nao: str, cau: str, so: int = 6) -> list[dict]:
    """Đoạn hợp câu hỏi nhất, tốt trước: {so, duong, ten, xem_lai, sua, goc, diem}. Đoạn "Liên quan" chỉ là tên các trang khác nên không bao giờ được chọn. diem từ 0 tới 1 là phần của câu hỏi mà đoạn này có, từ càng hiếm càng nặng."""
    tu = tu_chinh(cau[:3000])
    if not tu:
        return []
    khong = {t: kho.bo_dau(t) for t in tu}
    co_dau = any(k != t for t, k in khong.items())
    with kho.mo(bo_nao) as con:
        tong = con.execute("SELECT count(*) FROM ghi_chu").fetchone()[0]
        hoi = ",".join("?" * len(khong))
        dem = dict(con.execute(f"SELECT term, doc FROM ghi_chu_tu WHERE term IN ({hoi})", tuple(khong.values())).fetchall())
        if not dem:
            return []
        hiem, dai = [], 0
        for t in sorted(dem, key=dem.get):  # từ hiếm trước; từ có ở khắp nơi chẳng giúp chọn mà làm chậm
            dai += dem[t]
            if hiem and dai > 1000:
                break
            hiem.append(t)
        lenh = " OR ".join(f'"{t}"' for t in hiem)
        hang = con.execute("SELECT rowid, goc FROM ghi_chu_doan WHERE ghi_chu_doan MATCH ? AND goc NOT LIKE 'Liên quan: %' ORDER BY bm25(ghi_chu_doan, 3, 1) LIMIT 24", (lenh,)).fetchall()
        cac = ",".join({str(h["rowid"] // MOI_TRANG) for h in hang})
        trang = {h["so"]: dict(h) for h in con.execute(f"SELECT so, duong, ten, xem_lai, sua, dai, mau_thuan FROM ghi_chu WHERE so IN ({cac})")}
        goi_khac = defaultdict(list)
        for k, g in con.execute(f"SELECT khoa, ghi_chu FROM ghi_chu_ten WHERE ghi_chu IN ({cac})"):
            goi_khac[g].append(k.rsplit("/", 1)[-1])
    nang = {t: math.log(2 + 3 * tong / (1 + dem.get(k, 0))) for t, k in khong.items()}
    het, ra = sum(nang.values()), []
    for h in hang:
        g = trang.get(h["rowid"] // MOI_TRANG)
        if not g:
            continue
        van = " " + " . ".join(chi_chu(c) for c in [*goi_khac[g["so"]], h["goc"]]) + " "
        tron = set(van.split()) if co_dau else set(kho.bo_dau(van).split())
        co = [t for t in tu if (t if co_dau else khong[t]) in tron]
        if co:
            cap, ds = (van, tu) if co_dau else (kho.bo_dau(van), list(khong.values()))
            lien = sum(f" {a} {b} " in cap for a, b in zip(ds, ds[1:]))
            ra.append({**g, "goc": h["goc"], "so_tu": len(co), "lien": lien, "diem": sum(nang[t] for t in co) / het})
    ra.sort(key=lambda d: (-round(d["diem"] + min(d["lien"], 4) * 0.05, 3), not d["duong"].startswith(WIKI)))
    return ra[:so]


def cat_ngan(chu: str, tran: int) -> str:
    return chu if len(chu) <= tran else chu[:tran].rsplit(" ", 1)[0] + "…"


def qua_han(t: dict) -> bool:
    return bool(t["xem_lai"]) and t["xem_lai"] < date.today().isoformat()


def nhan_trang(t: dict) -> str:
    han = f", quá hạn xem lại từ {ngay_viet(t['xem_lai'])} nên có thể đã đổi" if qua_han(t) else ""
    return f"[[{t['ten']}]] (sửa {datetime.fromtimestamp(t['sua']):%d/%m/%Y}{han})"


def phan_mau_thuan(bo_nao: str, t: dict) -> str:
    """Trang có chỗ hai nguồn trái nhau thì đoạn nào đi ra cũng phải kèm chỗ đó, kẻo chỉ thấy một bên."""
    if not t["mau_thuan"]:
        return ""
    return "".join(f"\n{h['goc']}" for h in kho.doc(bo_nao, "SELECT goc FROM ghi_chu_doan WHERE rowid>=? AND rowid<? AND goc LIKE 'Mâu thuẫn: %'", t["so"] * MOI_TRANG, (t["so"] + 1) * MOI_TRANG))
