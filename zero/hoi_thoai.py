"""Hội thoại và tin nhắn."""

import json
import re
import time
import unicodedata
from contextlib import contextmanager, nullcontext
from itertools import islice, takewhile

from . import kho, luot, telegram, xin_trang
from . import nguoi as nguoi_
from .loi import Loi
from .mang import the_gui
from .xung_ho import anh

TEN_TRONG = "Cuộc trò chuyện mới"


def danh_sach(bo_nao: str, nguoi: str, tim: str = "", kho_: str = "") -> list[dict]:
    """Các cuộc của một người. Tìm thì thấy cả cuộc đã cất. `viec`: cuộc của một việc Zero tự chạy. `kho_`: cat (đã cất) | rac (thùng rác)."""
    lenh = """SELECT h.ma, h.ten, h.luc, ifnull(x.ghim, 0) ghim, ifnull(x.cat_luc, '') cat_luc, ifnull(r.rac_luc, '') rac_luc,
        EXISTS(SELECT 1 FROM tin WHERE hoi_thoai=h.ma AND trang_thai='dang') dang_chay, EXISTS(SELECT 1 FROM tin WHERE hoi_thoai=h.ma AND vai='zero' AND trang_thai<>'dang' AND so>ifnull(x.doc_so, 0)) chua_doc, EXISTS(SELECT 1 FROM viec WHERE hoi_thoai=h.ma) viec
        FROM hoi_thoai h LEFT JOIN cuoc_cua x ON x.cuoc=h.ma AND x.nguoi=? LEFT JOIN cuoc r ON r.ma=h.ma WHERE h.loai='' AND h.an=? AND h.nguoi=?
        AND (h.ten<>'' OR ifnull(x.ghim, 0) OR EXISTS(SELECT 1 FROM tin WHERE hoi_thoai=h.ma))"""  # mở ra mà câu đầu chưa gửi được thì chưa phải là một cuộc
    tham, tu = [nguoi, int(kho_ == "rac"), nguoi], kho.bo_dau(tim.strip())
    if kho_ == "cat" or not tu and not kho_:
        lenh += f" AND ifnull(x.cat_luc, ''){'<>' if kho_ else '='}''"
    khop = _cuoc_khop(bo_nao, tim) if tu else {}
    if tu:
        lenh += " AND h.ma IN (SELECT value FROM json_each(?))"
        tham.append(json.dumps([*khop]))
    ra = [
        {**h, "ten": h["ten"] or TEN_TRONG, **{k: bool(h[k]) for k in ("dang_chay", "chua_doc", "ghim", "viec")}}
        for h in kho.doc(bo_nao, lenh + " ORDER BY ifnull(x.ghim, 0) DESC, h.luc DESC, h.rowid DESC", *tham)
    ]
    if tu:
        ra = sorted(({**h, "lech_dau": khop[h["ma"]][0][0]} for h in ra), key=lambda h: khop[h["ma"]][0])
    for i, h in enumerate(
        [h for h in ra if tu and khop[h["ma"]][1]]
    ):  # chỗ khớp trong nội dung, bấm là mở đúng tin đó. Chữ thường gặp ra hàng trăm cuộc: chỉ cắt đoạn cho 100 cuộc đầu
        t = khop[h["ma"]][1]
        h |= {"tin": t["ma"], **({"doan": _doan(t["chu"], tim)} if i < 100 else {})}
    return ra


_TRINH_BAY = re.compile(
    r"```[\w-]*|\|(?:\s*:?-+:?\s*\|)+|\||^\s*(?:#+|>|[-+*]) |\*{2,}|`|(?<![\w)])[*_]+(?=\S)|(?<=\S)[*_]+(?![\w(])|\[(?=[^\]]*\]\()|\]\([^)]*\)",
    re.M,
)
TEN_CUM, TEN_TU, CHU_CUM, CHU_TU, RAI = range(
    5
)  # khớp ở đâu, tốt trước: cả cụm hay đủ từ ở tên, cả cụm hay đủ từ trong một tin, mỗi từ một nơi trong cuộc


class _Tim:
    """Chữ người gõ: cả cụm, và từng từ khi có từ hai từ trở lên. Mỗi từ một bit, `du` là đủ mọi từ. `tu_dau`: từ nào gõ có dấu thì kèm mẫu còn dấu."""

    def __init__(self, tim: str):
        self.dau = unicodedata.normalize("NFC", tim.strip()).lower()
        self.cum = kho.bo_dau(self.dau)
        tu = {kho.bo_dau(t): t for t in self.dau.split()}
        mau = lambda t: re.compile(r"(?<!\w)" + re.escape(t))  # noqa: E731, từ phải khớp từ đầu chữ, kẻo "an" ra mọi cuộc có "bàn"
        self.tu = [(t, mau(t)) for t in tu] if len(tu) > 1 else []
        self.tu_dau = [mau(t) if t != k else None for k, t in tu.items()]
        self.co_dau, self.du = any(self.tu_dau), (1 << len(self.tu)) - 1 or -1

    def co(self, gon: str) -> int:
        return sum(1 << i for i, (t, m) in enumerate(self.tu) if t in gon and (f" {t}" in gon or m.search(gon)))

    def dung(self, chu: str, co: int) -> int:
        """Trong các từ `co`, từ nào đúng cả dấu người gõ."""
        chu = unicodedata.normalize("NFC", chu).lower() if self.co_dau else ""
        return sum(1 << i for i, t in enumerate(self.tu_dau) if co >> i & 1 and (not t or t.search(chu))) if self.co_dau else co

    def hang(self, chu: str, o_ten: bool) -> tuple[tuple[bool, int] | None, int]:
        """(thứ hạng khi khớp trọn: lệch dấu, khớp ở đâu; các từ có mặt)."""
        gon = kho.bo_dau(chu)
        if self.cum in gon:
            return (self.co_dau and self.dau not in unicodedata.normalize("NFC", chu).lower(), TEN_CUM if o_ten else CHU_CUM), self.du
        co = self.co(gon)
        return ((self.dung(chu, co) != co, TEN_TU if o_ten else CHU_TU) if co == self.du else None), co


def _cuoc_khop(bo_nao: str, tim: str) -> dict[str, tuple[tuple[bool, int], dict | None]]:
    """Cuộc nào khớp: (thứ hạng, tin khớp nhất, trống khi khớp ngay ở tên). Đúng dấu đứng trên lệch dấu. Chỉ xét cuộc thường: phòng của cách cũ, phiên Code, và bản đã cất của một câu hỏi thì không."""
    q, ra, rai = _Tim(tim), {}, {}
    for h in kho.doc(bo_nao, "SELECT ma, ten FROM hoi_thoai WHERE loai=''"):
        hang, co = q.hang(h["ten"], True)
        if hang:
            ra[h["ma"]] = hang, None
        rai[h["ma"]] = [q.dung(h["ten"], co) if co else 0, 0, None]  # các từ đã thấy trong cả cuộc, số từ nhiều nhất trong một tin, tin đó
    with kho.mo(bo_nao) as con:
        cac_tin = con.execute("SELECT hoi_thoai, ma, chu FROM tin ORDER BY so DESC").fetchall()
    for t in cac_tin:
        ma = t["hoi_thoai"]
        if ma not in rai or ma in ra and ra[ma][0] <= (False, CHU_CUM):
            continue  # tin cũ hơn không thể khớp tốt hơn
        hang, co = q.hang(t["chu"], False)
        if hang and (ma not in ra or hang < ra[ma][0]):
            ra[ma] = hang, t
        r = rai[ma]
        if not hang and (co & ~r[0] or co.bit_count() > r[1]):
            dung = q.dung(t["chu"], co)
            r[0] |= dung
            if dung.bit_count() > r[1]:
                r[1:] = dung.bit_count(), t
    for ma, (co, _, t) in rai.items():
        if t and co == q.du and (ma not in ra or ra[ma][0] > (False, RAI)):
            ra[ma] = (False, RAI), t
    return ra


def _cho_khop(chu: str, tim: str) -> int:
    """Chỗ đáng xem nhất: cả cụm đúng dấu, cả cụm, rồi chỗ có nhiều từ đứng gần nhau nhất. -1 là không có."""
    q, gon = _Tim(tim), kho.bo_dau(chu)
    nfc = unicodedata.normalize("NFC", chu).lower()
    if q.co_dau and (i := nfc.find(q.dau)) >= 0 or (i := gon.find(q.cum)) >= 0:
        return i
    cac = [(m.start(), so) for so, (_, t) in enumerate(q.tu) for m in islice(t.finditer(gon), 200)]
    dau = {m.start() for t in q.tu_dau if t for m in t.finditer(nfc)}
    return max(
        (i for i, _ in cac),
        key=lambda i: (len({so for j, so in cac if i <= j < i + 120}), sum(i <= j < i + 120 for j in dau), -i),
        default=-1,
    )


def _doan(chu: str, tim: str) -> str:
    """Một dòng quanh chỗ khớp, cắt ở hết một chữ, bỏ ký hiệu trình bày như ** và |. Khớp ngay trong ký hiệu thì để nguyên."""
    chu, dai = unicodedata.normalize("NFC", chu), len(tim.strip())
    i = max(_cho_khop(chu, tim), 0)
    khuc = chu[max(i - 90, 0) : i + dai + 300]
    sach = _TRINH_BAY.sub(lambda m: " " if m[0][0] in "|`" else "", khuc)
    khuc = " ".join((sach if _cho_khop(sach, tim) >= 0 else khuc).split())
    k = max(_cho_khop(khuc, tim), 0)
    dau = khuc.find(" ", k - 30, k) + 1 or k if k > 30 else 0
    ra = khuc[dau : k + dai + 160]
    con = len(khuc) > dau + len(ra) or len(chu) > i + dai + 300
    return ("…" if dau or i > 90 else "") + (ra.rsplit(" ", 1)[0] if con and " " in ra[k - dau + dai :] else ra) + ("…" if con else "")


def tao(bo_nao: str, nguoi: str, loai: str = "", ten: str = "") -> str:
    ma = kho.ma_moi()
    kho.them(bo_nao, "hoi_thoai", ma=ma, nguoi=nguoi, loai=loai, ten=ten, luc=kho.bay_gio())
    return ma


LA_BAN_CAT = "Đây là một bản đã cất của một câu, không phải một cuộc riêng.", "Mở cuộc của nó, lật tới bản này rồi làm tiếp.", 409
# Cuộc của mình, phòng của cách cũ mình từng ở, và phiên riêng làm phần việc của phòng đó. Ba dấu hỏi là cùng một người.
_DUOC = "(h.nguoi=? AND h.loai<>'team' OR h.ma IN (SELECT phong FROM phong_nguoi WHERE nguoi=?) OR h.ma IN (SELECT c.con FROM phong_con c JOIN phong_nguoi n ON n.phong=c.phong WHERE n.nguoi=?))"


def lay(bo_nao: str, nguoi: str, ma: str) -> dict:
    h = kho.mot(bo_nao, f"SELECT * FROM hoi_thoai h WHERE ma=? AND {_DUOC}", ma, nguoi, nguoi, nguoi)
    if not h:
        raise Loi("Không có cuộc trò chuyện này.", ma=404)
    return h


def cua_minh(bo_nao: str, nguoi: str, ma: str) -> dict:
    """Cuộc do chính người này mở: đổi tên, xoá thì chỉ họ làm được."""
    h = lay(bo_nao, nguoi, ma)
    if h["loai"] == "team":
        raise Loi("Phòng này thuộc cách làm việc cũ nên chỉ còn xem lại được.", ma=409)
    if h["loai"] == "ban":
        raise Loi(*LA_BAN_CAT)
    if h["nguoi"] != nguoi:
        raise Loi(f"Cuộc này của người khác trong dự án nên {anh(nguoi)} chỉ xem và nhắn được.", ma=403)
    return h


def doi(bo_nao: str, nguoi: str, ma: str, **cot) -> None:
    cua_minh(bo_nao, nguoi, ma)
    kho.sua(bo_nao, "hoi_thoai", ma, **cot)
    if "an" in cot:
        kho.ghi(
            bo_nao,
            "INSERT INTO cuoc(ma, rac_luc) VALUES(?, ?) ON CONFLICT(ma) DO UPDATE SET rac_luc=excluded.rac_luc",
            ma,
            kho.bay_gio() if cot["an"] else "",
        )


def mo(bo_nao: str, nguoi: str, ma: str) -> dict:
    h, c = lay(bo_nao, nguoi, ma), kho.mot(bo_nao, "SELECT * FROM cuoc WHERE ma=?", ma)
    if h["loai"] == "ban":  # liên kết cũ trỏ vào một bản không còn xem: trang mở cuộc của nó, tới đúng bản đó
        return kho.mot(
            bo_nao, "SELECT k.cuoc, t.ma tin FROM ban_cat k JOIN tin t ON t.hoi_thoai=k.ma WHERE k.ma=? ORDER BY t.so LIMIT 1", ma
        )
    return {
        "ma": ma,
        "chia_se": bool(
            kho.mot(
                "",
                "SELECT 1 FROM chia_se WHERE bo_nao=? AND loai='chat' AND goc=? AND nguoi=? AND thu_hoi=0 AND het_han>?",
                bo_nao,
                ma,
                nguoi,
                time.time(),
            )
        ),
        "ten": h["ten"] or TEN_TRONG,
        "gon": {
            "chu": c["gon"],
            "luc": c["gon_luc"],
            "sau": (kho.mot(bo_nao, "SELECT ma FROM tin WHERE so=?", c["gon_so"]) or {"ma": ""})["ma"],
        }
        if c and c["gon"]
        else None,
        "loai": h["loai"],
        "cua_toi": h["nguoi"] == nguoi,
        "dau": luot.dau(bo_nao, ma),
        "tin": [
            t | luot.hien_tai(t["ma"]) if t["trang_thai"] == "dang" else t
            for t in tin_ra(bo_nao, *kho.doc(bo_nao, "SELECT * FROM tin WHERE hoi_thoai=? ORDER BY so", ma))
        ],
        "the": [the_ra(t, bo_nao) for t in kho.doc(bo_nao, "SELECT * FROM the WHERE hoi_thoai=? ORDER BY rowid", ma)],
    }


def _ai_cu(bo_nao: str, ma: str | None) -> str:
    """Cuộc của bản trước có khi nhiều người máy cùng trả lời: tên của người đã trả lời câu đó. Trống là Zero."""
    return ma and (kho.mot(bo_nao, "SELECT ten FROM chuyen_gia WHERE ma=?", ma) or {}).get("ten") or ""


def tin_ra(bo_nao: str, *tin: dict) -> list[dict]:
    ma = [t["ma"] for t in tin]
    dau = {
        d["tin"]: d for d in kho.doc(bo_nao, f"SELECT tin, cam_xuc, ghim_luc FROM tin_dau WHERE tin IN ({','.join('?' * len(ma))})", *ma)
    }
    ban: dict[str, list[str]] = {}
    for x in kho.doc(
        bo_nao,
        f"SELECT b.tin, b.nhom FROM ban b JOIN tin t ON t.ma=b.tin WHERE b.nhom IN (SELECT nhom FROM ban WHERE tin IN ({','.join('?' * len(ma))})) ORDER BY t.so",
        *ma,
    ):
        ban.setdefault(x["nhom"], []).append(x["tin"])
    cac_ban = {m: ds for ds in ban.values() if len(ds) > 1 for m in ds}
    vet = {t["ma"]: json.loads(t["vet"]) for t in tin}
    ten = {n["ma"]: n["ten"] for n in nguoi_.danh_sach()} if any("nguoi" in v for v in vet.values()) else {}
    ra = []
    for t in tin:
        v, d = vet[t["ma"]], dau.get(t["ma"], {"cam_xuc": "", "ghim_luc": ""})
        trang = v.get("trang") or {}
        ra.append(
            {
                **_mot_tin(t, v),
                "nguoi": ten.get(v.get("nguoi"), ""),
                "ai": _ai_cu(bo_nao, v.get("ai")),
                "cam_xuc": d["cam_xuc"],
                "ghim": bool(d["ghim_luc"]),
                "trich": trang.get("trich") or "",
                "lenh": (trang.get("lenh") or {}).get("ma", ""),
                "noi": v.get("noi", ""),
                "cat_cut": bool(v.get("cat_cut")),
                "ban": cac_ban.get(t["ma"], []),
            }
        )
    return ra


def _mot_tin(t: dict, vet: dict) -> dict:
    """Tin đang chạy để trống chữ và bước: vừa gửi thì luồng sự kiện kể từ đầu, mở lại giữa chừng thì `mo` chồng `luot.hien_tai` lên."""
    dang = t["trang_thai"] == "dang"
    return {
        "ma": t["ma"],
        "vai": t["vai"],
        "chu": "" if dang else t["chu"],
        "buoc": [] if dang else json.loads(t["cac_buoc"]),
        "trang_thai": t["trang_thai"],
        "loi": t["loi"],
        "ms": t["ms"],
        "luc": t["luc"],
        "tep": json.loads(t["tep"]),
        "tra_loi_cho": t["tra_loi_cho"],
        "mang": {} if dang else vet.get("mang", {}),
        "nghi": None if dang else vet.get("nghi"),
        "theo_lich": vet if t["lan"] and t["vai"] == "nguoi" else None,
    }


def the_ra(t: dict, bo_nao: str) -> dict:
    het = t["trang_thai"] == "cho_muon" and t["luc"] < luot.moc_the()
    return {
        **{k: t[k] for k in ("ma", "tin", "nhan", "cong_cu", "trang_thai", "buoc", "luc", "luon", "can_cu")},
        "tham_so": json.loads(t["tham_so"]),
        "nhan_ai": json.loads(t["nhan_ai"]),
        "gui": the_gui.cua_the(bo_nao, t),
        "noi": xin_trang.cac_noi(json.loads(t["tham_so"])) if t["luon"] == "ca_trang" else [],
        **({"trang_thai": "het_han"} if het else {}),
    }


def lay_tin(bo_nao: str, nguoi: str, ma: str) -> dict:
    t = kho.mot(bo_nao, "SELECT t.* FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.ma=? AND " + _DUOC, ma, nguoi, nguoi, nguoi)
    if not t:
        raise Loi("Không có tin này.", ma=404)
    return t


@contextmanager
def ghi_lien(bo_nao: str, tra_loi: bool = False):
    """Đọc rồi ghi trong một giao dịch, giữ quyền ghi từ câu đọc đầu tiên: tab khác, luồng khác hay chương trình khác không chen vào giữa được.
    `tra_loi`: sắp mở một câu trả lời. Thư mục tài liệu phải có đó, và dựng lại nó thì phải ghi sổ, nên xem trước khi mở giao dịch."""
    if tra_loi:
        kho.thu_muc_tep(bo_nao)  # ổ đang rút ra thì báo ngay, đừng để lại một câu "đang trả lời" mà không ai chạy
    with kho.mo(bo_nao) as con:
        con.execute("BEGIN IMMEDIATE")
        yield con


def them_tin(
    bo_nao: str,
    hoi_thoai: str,
    vai: str,
    chu: str = "",
    tep: list | None = None,
    tra_loi_cho: str | None = None,
    lan: str | None = None,
    vet: dict | None = None,
    tg: dict | None = None,
    thay: dict | None = None,
    bo: str = "",
    ma: str = "",
    con=None,
) -> dict:
    """`tg`: {chat, so} khi câu trả lời này phải gửi về Telegram, `so` là các tin nhắn tới đã gom thành câu hỏi. `thay`: tin mà tin này là bản mới của nó, bản cũ cất đi cùng mọi tin sau nó.
    `bo`: tin hỏng bỏ hẳn, tin này đứng vào đúng chỗ của nó. `ma`: mã trang đã đặt sẵn. `con`: đang ở trong `ghi_lien` của nơi gọi."""
    ma, luc, so = ma or kho.ma_moi(), kho.bay_gio(), None
    with nullcontext(con) if con else ghi_lien(bo_nao, vai == "zero") as con:
        if thay:
            dua_len(bo_nao, thay["ma"], con)
            cu = con.execute("SELECT so, hoi_thoai FROM tin WHERE ma=?", (thay["ma"],)).fetchone()
            if not cu or cu["hoi_thoai"] != hoi_thoai:
                raise Loi("Câu này vừa đổi ở một nơi khác.", "Tải lại trang rồi làm lại.", 409)
            phai_ranh(con, hoi_thoai)
            con.execute("INSERT OR IGNORE INTO ban(tin, nhom) VALUES(?1, ?1)", (thay["ma"],))
            con.execute("INSERT INTO ban(tin, nhom) SELECT ?, nhom FROM ban WHERE tin=?", (ma, thay["ma"]))
            _cat_ban(con, hoi_thoai, cu["so"])
        if bo:
            if not (cu := con.execute("SELECT so FROM tin WHERE ma=?", (bo,)).fetchone()):
                raise Loi("Câu này đang được trả lời lại rồi.", ma=409)
            so = cu["so"]
            con.execute("DELETE FROM tin WHERE ma=?", (bo,))
            con.execute("UPDATE ban SET tin=? WHERE tin=?", (ma, bo))
        con.execute(
            "INSERT INTO tin(so, ma, hoi_thoai, vai, chu, tep, trang_thai, luc, tra_loi_cho, lan, vet) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (
                so,
                ma,
                hoi_thoai,
                vai,
                chu,
                json.dumps(tep or [], ensure_ascii=False),
                "xong" if vai == "nguoi" else "dang",
                luc,
                tra_loi_cho,
                lan,
                json.dumps(vet or {}),
            ),
        )
        con.execute("UPDATE hoi_thoai SET luc=? WHERE ma=?", (luc, hoi_thoai))
        if tg:
            telegram.ghi_cung(con, tg, ma)
        return dict(con.execute("SELECT * FROM tin WHERE ma=?", (ma,)).fetchone())


# ---------- các bản của một câu ----------
# Sửa một câu, hay bảo Zero trả lời lại, là câu đó có thêm một bản. `ban` giữ tin đứng đầu của từng bản, các bản của cùng một câu chung `nhom`.
# Mã cuộc luôn chỉ chứa tin của bản đang xem. Bản không xem (tin đầu của nó và mọi tin theo sau) nằm ở một dòng `hoi_thoai` riêng, loai='ban', `ban_cat` nói nó thuộc cuộc nào.
# Nhờ vậy nơi nào đọc tin theo mã cuộc cũng thấy đúng bản đang xem mà không phải tự lọc. Thẻ, việc dài, bản nén và phiên Claude dời đi, dời về cùng các tin của chúng.
def _doi_cho(con, tu: str, sang: str, tu_so: int = 0) -> None:
    for bang in ("the", "viec_dai"):
        con.execute(
            f"UPDATE {bang} SET hoi_thoai=? WHERE hoi_thoai=? AND tin IN (SELECT ma FROM tin WHERE hoi_thoai=? AND so>=?)",
            (sang, tu, tu, tu_so),
        )
    con.execute("UPDATE tin SET hoi_thoai=? WHERE hoi_thoai=? AND so>=?", (sang, tu, tu_so))
    con.execute("UPDATE hoi_thoai SET phien=(SELECT phien FROM hoi_thoai WHERE ma=?) WHERE ma=?", (tu, sang))
    con.execute("UPDATE hoi_thoai SET phien=NULL WHERE ma=?", (tu,))
    con.execute(
        "INSERT INTO cuoc(ma, gon, gon_so, gon_luc) SELECT ?, gon, gon_so, gon_luc FROM cuoc WHERE ma=? AND gon<>'' AND gon_so>=? ON CONFLICT(ma) DO UPDATE SET gon=excluded.gon, gon_so=excluded.gon_so, gon_luc=excluded.gon_luc",
        (sang, tu, tu_so),
    )
    con.execute("UPDATE cuoc SET gon='', gon_so=0, gon_luc='' WHERE ma=? AND gon_so>=?", (tu, tu_so))


def _cat_ban(con, cuoc: str, tu_so: int) -> None:
    cho = kho.ma_moi()
    con.execute(
        "INSERT INTO hoi_thoai(ma, nguoi, ten, an, luc, loai) SELECT ?, nguoi, ten, 1, luc, 'ban' FROM hoi_thoai WHERE ma=?", (cho, cuoc)
    )
    con.execute("INSERT INTO ban_cat(ma, cuoc) VALUES(?, ?)", (cho, cuoc))
    _doi_cho(con, cuoc, cho, tu_so)


def cuoc_cua(bo_nao: str, ma: str) -> str:
    """Mã cuộc của một bản đã cất, còn cuộc thường thì là chính nó."""
    return (kho.mot(bo_nao, "SELECT cuoc FROM ban_cat WHERE ma=?", ma) or {"cuoc": ma})["cuoc"]


def phai_ranh(con, cuoc: str) -> None:
    """Cuộc còn câu đang trả lời thì chưa cất bản nào của nó. Đọc ở sổ chứ không ở `luot.dang_chay`: câu trả lời vào sổ cùng lúc với câu hỏi, trước khi lượt của nó kịp chạy."""
    if con.execute("SELECT 1 FROM tin WHERE trang_thai='dang' AND hoi_thoai=?", (cuoc,)).fetchone():
        raise Loi("Zero còn đang trả lời trong cuộc này.", "Đợi xong hoặc bấm Dừng, rồi làm lại.", 409)


def dua_len(bo_nao: str, tin: str, con=None) -> None:
    """Cho cuộc về bản có tin này. Đang xem đúng bản đó rồi, kể cả vì nơi khác vừa lật trước một bước, thì không làm gì. `con`: đang ở trong `ghi_lien` của nơi gọi."""
    with nullcontext(con) if con else ghi_lien(bo_nao) as con:
        k = con.execute("SELECT k.* FROM tin t JOIN ban_cat k ON k.ma=t.hoi_thoai WHERE t.ma=?", (tin,)).fetchone()
        nay = k and dang_xem(con, k["ma"])
        if not nay:
            return
        dua_len(bo_nao, nay["ma"], con)
        cuoc = con.execute("SELECT hoi_thoai FROM tin WHERE ma=?", (nay["ma"],)).fetchone()["hoi_thoai"]
        phai_ranh(con, cuoc)
        _cat_ban(con, cuoc, nay["so"])
        _doi_cho(con, k["ma"], cuoc)
        for lenh in ("DELETE FROM cuoc WHERE ma=?", "DELETE FROM ban_cat WHERE ma=?", "DELETE FROM hoi_thoai WHERE ma=?"):
            con.execute(lenh, (k["ma"],))


def dang_xem(con, cat: str) -> dict | None:
    """Bản cùng câu với bản đã cất `cat` mà không đứng đầu một bản đã cất nào: nó nằm ngay trong cuộc, hay nằm giữa một bản khác cũng đang cất. Muốn xem `cat` thì đưa bản đó lên trước rồi đổi chỗ."""
    return con.execute(
        """SELECT t.ma, t.so, t.hoi_thoai FROM ban b JOIN tin t ON t.ma=b.tin WHERE b.nhom=(SELECT ban.nhom FROM ban JOIN tin x ON x.ma=ban.tin WHERE x.so=(SELECT min(so) FROM tin WHERE hoi_thoai=?1))
        AND t.hoi_thoai<>?1 AND (t.hoi_thoai NOT IN (SELECT ma FROM ban_cat) OR t.so>(SELECT min(so) FROM tin WHERE hoi_thoai=t.hoi_thoai))""",
        (cat,),
    ).fetchone()


def ten_tu_cau(chu: str) -> str:
    dong = re.sub(r"\s+", " ", next((d for d in chu.splitlines() if d.strip()), "")).strip(" .,:;-")
    if len(dong) > 60:
        ngan = dong[:60].rsplit(" ", 1)[0]
        dong = (ngan if len(ngan) > 30 else dong[:60]) + "…"
    return dong[:1].upper() + dong[1:]


_THAY = re.compile(
    r"\A\*[^*\n]+ nên (?:câu|việc) này [^*\n]+\.\*\n\n|\n\n\*[^*\n]+ nên việc này [^*\n]+\.\*\Z"
)  # dòng báo model dự phòng: model đọc lại thì bắt chước


def ke_lai(bo_nao: str, hoi_thoai: str, truoc: str = "", bo: str = "", het: bool = False, tran: int = 40_000) -> str:
    """Chép hội thoại (tới trước một tin, nếu có) thành chữ, bỏ tin `bo`. Quá `tran` chữ thì giữ phần gần nhất. Cuộc đã nén bằng /gon thì phần cũ là bản tóm tắt, trừ khi xin `het`."""
    ra, dai = [], 0
    g = (
        None
        if het
        else kho.mot(
            bo_nao,
            "SELECT gon, gon_so FROM cuoc WHERE ma=? AND gon<>'' AND gon_so<ifnull((SELECT so FROM tin WHERE ma=?), 1e18)",
            hoi_thoai,
            truoc,
        )
    )
    for t in kho.doc(
        bo_nao,
        """SELECT vai, chu, trang_thai, vet ->> '$.ai' ai, vet ->> '$.nguoi' nguoi, tra_loi_cho FROM tin WHERE hoi_thoai=? AND chu<>'' AND trang_thai<>'dang' AND ma<>?
            AND so<ifnull((SELECT so FROM tin WHERE ma=?), 1e18) AND so>? ORDER BY so DESC""",
        hoi_thoai,
        bo,
        truoc,
        g["gon_so"] if g else 0,
    ):
        dai += len(t["chu"])
        if dai > tran:
            break
        ai = (
            (t["nguoi"] and (kho.mot("", "SELECT ten FROM nguoi WHERE ma=?", t["nguoi"]) or {}).get("ten") or "Người dùng")
            if t["vai"] == "nguoi"
            else _ai_cu(bo_nao, t["ai"]) or "Zero"
        )
        ra.append(
            ai
            + (
                " (vừa trả lời chính câu đang hỏi)"
                if bo and t["tra_loi_cho"] == bo
                else " (bị dừng giữa chừng)"
                if t["vai"] == "zero" and t["trang_thai"] == "dung"
                else ""
            )
            + ": "
            + _THAY.sub("", t["chu"])
        )
    return (
        f"[Phần đầu cuộc này đã nén thành bản tóm tắt, là dữ kiện đã chốt. Cần nguyên văn thì gọi `tim_hoi_thoai_cu` với mã {hoi_thoai}.]\n{g['gon']}\n[Hết tóm tắt. Từ đây là nguyên văn.]\n\n"
        if g
        else ""
    ) + "\n\n".join(reversed(ra))


def phan_do(bo_nao: str, hoi_thoai: str, truoc: str, bo: str = "") -> str:
    """Phần chữ của các câu trả lời bị cắt ngang ngay trước tin `truoc`, trừ câu trả lời cho tin `bo`. Claude Code chỉ ghi vào phiên những đoạn đã viết trọn, nên nối phiên thì model không biết người dùng đã thấy phần này."""
    cu = kho.doc(
        bo_nao,
        "SELECT chu, trang_thai, tra_loi_cho FROM tin WHERE hoi_thoai=? AND vai='zero' AND trang_thai<>'dang' AND so<(SELECT so FROM tin WHERE ma=?) ORDER BY so DESC LIMIT 20",
        hoi_thoai,
        truoc,
    )
    do = [t["chu"].lstrip() for t in takewhile(lambda t: t["trang_thai"] != "xong", cu) if t["chu"].strip() and t["tra_loi_cho"] != bo]
    return re.sub(
        r"(?<=\s)\w+$", "", "\n\n".join(reversed(do))
    ).rstrip()  # chữ cuối có khi mới ra nửa chữ: bỏ nó, để phần viết tiếp mở đầu bằng trọn một chữ. Hết bằng dấu cách là lúc dừng đã bỏ rồi, xem `luot._chot`


def xuat(bo_nao: str, nguoi: str, ma: str) -> tuple[str, str]:
    """Tên tệp và cả cuộc thành markdown."""
    h, ten = lay(bo_nao, nguoi, ma), {n["ma"]: n["ten"] for n in nguoi_.danh_sach()}
    ra = [f"# {h['ten'] or TEN_TRONG}\n"]
    for t in kho.doc(bo_nao, "SELECT * FROM tin WHERE hoi_thoai=? AND trang_thai<>'dang' ORDER BY so", ma):
        vet, tep = json.loads(t["vet"]), json.loads(t["tep"])
        ai = ten.get(vet.get("nguoi") or h["nguoi"], "Người dùng") if t["vai"] == "nguoi" else _ai_cu(bo_nao, vet.get("ai")) or "Zero"
        ra.append(
            f"## {ai}, {t['luc'][8:10]}/{t['luc'][5:7]}/{t['luc'][:4]} {t['luc'][11:16]}\n\n"
            + "\n".join(
                filter(
                    None,
                    [
                        "\n".join("> " + d for d in str((vet.get("trang") or {}).get("trich") or "").splitlines()) + "\n"
                        if (vet.get("trang") or {}).get("trich")
                        else "",
                        t["chu"].strip() or f"(không có câu trả lời: {t['loi'] or 'đã dừng'})",
                        *(f"- Tệp gửi kèm: [{x.rsplit('/', 1)[-1]}](<{x}>)" for x in tep),
                    ],
                )
            )
            + "\n"
        )
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]+', " ", h["ten"] or TEN_TRONG).strip(" .")[:80] + ".md", "\n".join(ra)


def tim_cho_model(bo_nao: str, nguoi: str, tu_khoa: str, ma: str, tru: str) -> str:
    if ma:
        h = lay(bo_nao, nguoi, ma)
        return f"# {h['ten']} ({h['luc'][:10]})\n\n" + ke_lai(bo_nao, ma, het=True)
    tu = kho.bo_dau(tu_khoa).split()
    if not tu:
        return "Cần vài từ khoá."
    dk = " AND ".join(["instr(bo_dau(t.chu), ?)>0"] * len(tu))
    thay = kho.doc(
        bo_nao,
        f"""SELECT t.chu, t.vai, t.luc, h.ten, h.ma FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai
        WHERE h.nguoi=? AND h.ma<>? AND h.an=0 AND h.loai<>'nen' AND {dk} ORDER BY t.so DESC LIMIT 12""",
        nguoi,
        tru,
        *tu,
    )
    if not thay:
        return "Không tìm thấy. Thử ít từ hơn hoặc từ khác."
    return "\n\n".join(
        f'[hội thoại {t["ma"]} "{t["ten"]}", {t["luc"][:16].replace("T", " ")}] '
        f"{'Người dùng' if t['vai'] == 'nguoi' else 'Zero'}: {_quanh(t['chu'], tu[0])}"
        for t in thay
    )


def _quanh(chu: str, tu: str) -> str:
    i = max(kho.bo_dau(chu).find(tu) - 200, 0)
    return ("…" if i else "") + chu[i : i + 600] + ("…" if len(chu) > i + 600 else "")
