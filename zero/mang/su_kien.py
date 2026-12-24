"""Chuyện xảy ra ở ngoài thành việc của Zero: dịch vụ khác gọi vào (webhook), trang web đổi, ứng dụng có dòng mới.

Mỗi nguồn là một dòng `sk_nguon`, mỗi chuyện là một dòng `su_kien`. Chuyện tới thì ghi sổ trước rồi mới đáp, một vòng nền làm dần: giao một việc cho Zero, gọi thẳng một việc của ứng dụng, hoặc chỉ báo.
Nguồn và sự kiện là của riêng người tạo. Chữ trong sự kiện là dữ liệu, `theo_lich` rào nó lại trước khi đưa cho model."""
import asyncio
import base64
import hashlib
import hmac
import json
import re
import secrets
import time
from datetime import datetime, timedelta
from urllib.parse import parse_qsl

from fastapi import APIRouter, Body, Depends, Request

from .. import bao, cong_ung_dung, ket_noi, kho, khoa, luot, nguoi, nhat_ky, quyen, so_lieu, theo_lich
from ..duong import ai, bo, can, tuy
from ..loi import Loi

BANG = ["""
    CREATE TABLE sk_nguon(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, loai TEXT NOT NULL, ten TEXT NOT NULL, bat INTEGER NOT NULL DEFAULT 1, dung_vi TEXT NOT NULL DEFAULT '',
        khoa_bam TEXT NOT NULL DEFAULT '', ky BLOB, tu_choi TEXT NOT NULL DEFAULT '', loc TEXT NOT NULL DEFAULT '[]', chon TEXT NOT NULL DEFAULT '[]',
        lam TEXT NOT NULL, dich TEXT NOT NULL DEFAULT '{}', gom INTEGER NOT NULL DEFAULT 0, telegram INTEGER NOT NULL DEFAULT 0, hong_lien INTEGER NOT NULL DEFAULT 0,
        canh TEXT NOT NULL DEFAULT '{}', moc TEXT NOT NULL DEFAULT '{}', toi REAL NOT NULL DEFAULT 0, xem_luc TEXT NOT NULL DEFAULT '', loi TEXT NOT NULL DEFAULT '',
        xoa INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE TABLE su_kien(so INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL UNIQUE, nguon TEXT NOT NULL REFERENCES sk_nguon(ma) ON DELETE CASCADE, khoa TEXT NOT NULL DEFAULT '', du TEXT NOT NULL,
        trang_thai TEXT NOT NULL DEFAULT 'cho', loi TEXT NOT NULL DEFAULT '', lan_thu INTEGER NOT NULL DEFAULT 0, sau REAL NOT NULL DEFAULT 0, dau TEXT NOT NULL DEFAULT '',
        lan TEXT NOT NULL DEFAULT '', ra TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE INDEX su_kien_theo_khoa ON su_kien(nguon, khoa);
    CREATE INDEX su_kien_theo_trang_thai ON su_kien(trang_thai);
"""]
# khoa_bam: băm của mã trong địa chỉ, mã thật chỉ hiện một lần. ky: khoá kiểm chữ ký. dich: {giao, viec} | {ung_dung, cong_cu, tham_so} | {}. canh: canh gì, moc: lần xem trước thấy gì.
# dau: dấu của lần làm này, nằm cả trong lần chạy của việc, nên tắt máy giữa chừng vẫn biết đã giao hay chưa. lan: lần chạy của việc.
NHIP = 1
TRAN_THAN = 1024 * 1024
GIU_NGAY = 30
GOM_CHO, GOM_TOI_DA = 10, 20  # giây đợi thêm cho đủ chuyện giống nhau, và số chuyện nhiều nhất trong một lượt
GIAN = (30, 120, 600, 3600)  # giây giữa các lần thử lại
HONG_LIEN = 5
TRUNG_CHU = timedelta(minutes=10)  # không có mã sự kiện thì hai lời gọi y hệt nhau trong chừng này là một: bên gửi gọi lại vì tưởng chưa tới
LAM = ("viec", "cong_cu", "bao")
PHEP = {"bang": "bằng", "chua": "có chữ", "lon_hon": "lớn hơn", "nho_hon": "nhỏ hơn"}
MOI, NOI = "mỗi mục", " › "
_dang: set[tuple[str, str]] = set()  # nguồn đang có một vòng làm
_viec_nen: set[asyncio.Task] = set()


# ---------- đọc sự kiện ----------
def lay(du, duong: list) -> list:
    """Các giá trị ở một chỗ của sự kiện. `*` là mọi mục của danh sách."""
    ds = [du]
    for k in duong:
        ds = [x for v in ds for x in ((v if isinstance(v, list) else []) if k == "*" else [v[k]] if isinstance(v, dict) and k in v else [])]
    return [v for v in ds if v is not None]


def ten_o(duong: list) -> str:
    return NOI.join(MOI if k == "*" else str(k) for k in duong) or "nội dung"


def truong(du, duong: tuple = (), toi_da: int = 80) -> list[dict]:
    """Các ô của sự kiện để người bấm chọn: {o, ten, gia}."""
    if isinstance(du, dict):
        return [t for k, v in du.items() for t in truong(v, (*duong, k), toi_da)][:toi_da]
    if isinstance(du, list):
        return truong(du[0], (*duong, "*"), toi_da) if du else []
    return [{"o": list(duong), "ten": ten_o(duong), "gia": str(du)[:200]}] if du not in (None, "") else []


def so(v) -> float | None:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    ds = so_lieu.doc_so(str(v))
    return ds[0].gia[0][0] if ds else None


def _dung(v, phep: str, gia: str) -> bool:
    if phep in ("lon_hon", "nho_hon"):
        a, b = so(v), so(gia)
        return a is not None and b is not None and (a > b if phep == "lon_hon" else a < b)
    a, b = str(v).strip().casefold(), str(gia).strip().casefold()
    return b in a if phep == "chua" else a == b or so(v) is not None and re.sub(r"[\d.,\s]", "", a) == re.sub(r"[\d.,\s]", "", b) and so(v) == so(gia)


def khong_khop(loc: list[dict], du) -> str:
    """Trống là sự kiện này đúng mọi điều kiện."""
    return next((f"Không khớp điều kiện: {ten_o(d['o'])} {PHEP[d['phep']]} {d['gia']}" for d in loc if not any(_dung(v, d["phep"], d["gia"]) for v in lay(du, d["o"]))), "")


def _o_chon(n: dict, du) -> list[dict]:
    chon = json.loads(n["chon"])
    if not chon:
        return truong(du)
    return [{"o": o, "ten": ten_o(o), "gia": ", ".join(str(v) for v in co)[:2000]} for o in chon if (co := lay(du, o))]


def _ke(n: dict, ds: list[dict], dau: str) -> str:
    """Chuyện vừa xảy ra, cho lượt của Zero. `dau` đứng đầu để lúc mở lại tìm ra lần chạy này."""
    moi = 18_000 // len(ds)
    phan = [f"Lúc {s['luc'][11:19]} ngày {s['luc'][8:10]}/{s['luc'][5:7]}:\n" + "\n".join(f"- {t['ten']}: {t['gia']}" for t in _o_chon(n, json.loads(s["du"])))[:moi] for s in ds]
    return f"(mã {dau}) Từ \"{n['ten']}\"" + (f", {len(ds)} sự kiện" if len(ds) > 1 else "") + ".\n" + "\n".join(phan)


def _gon(n: dict, du) -> str:
    """Một hai dòng cho chuông và Telegram."""
    return "\n".join(f"{t['ten']}: {t['gia'][:200]}" for t in _o_chon(n, du)[:6])


def dien(mau: str, du):
    """`{khách › tên}` thành giá trị thật. Ô chỉ có đúng một chỗ điền thì giữ nguyên kiểu, số vẫn là số."""
    def tim(ten: str) -> list:
        return lay(du, ["*" if k == MOI else k for k in ten.split(NOI)])
    if m := re.fullmatch(r"\{([^{}]+)\}", mau.strip()):
        co = tim(m[1])
        return co[0] if len(co) == 1 else co or None
    return re.sub(r"\{([^{}]+)\}", lambda m: ", ".join(str(v) for v in tim(m[1])), mau)


def _tham_so(khuon: dict, dat: dict, du) -> dict:
    ra = {}
    for ten, mau in dat.items():
        v, kieu = dien(str(mau), du), (khuon.get("properties") or {}).get(ten, {}).get("type")
        if v is None or v == "":
            continue
        if kieu in ("integer", "number") and not isinstance(v, (int, float)):
            v = so(v)
        elif kieu == "boolean" and isinstance(v, str):
            v = kho.bo_dau(v).strip() in ("true", "co", "1", "dung")
        elif kieu in ("array", "object") and isinstance(v, str):
            try:
                v = json.loads(v)
            except ValueError:
                v = [v] if kieu == "array" else v
        elif kieu == "string" and not isinstance(v, str):
            v = ", ".join(map(str, v)) if isinstance(v, list) else str(v)
        ra[ten] = int(v) if kieu == "integer" and isinstance(v, float) else [v] if kieu == "array" and not isinstance(v, list) else v
    return ra


# ---------- nguồn ----------
def _lay(bo_nao: str, nguoi_: str, ma: str) -> dict:
    n = kho.mot(bo_nao, "SELECT * FROM sk_nguon WHERE ma=? AND nguoi=?", ma, nguoi_)
    if not n:
        raise Loi("Không có nguồn sự kiện này.", ma=404)
    return n


def ra(bo_nao: str, n: dict) -> dict:
    dich = json.loads(n["dich"])
    cuoi = kho.mot(bo_nao, "SELECT ma, trang_thai, loi, luc FROM su_kien WHERE nguon=? ORDER BY so DESC LIMIT 1", n["ma"])
    dem = {h["trang_thai"]: h["n"] for h in kho.doc(bo_nao, "SELECT trang_thai, count(*) n FROM su_kien WHERE nguon=? GROUP BY trang_thai", n["ma"])}
    return {**{k: n[k] for k in ("ma", "loai", "ten", "dung_vi", "tu_choi", "lam", "xem_luc", "loi", "luc")}, "bat": bool(n["bat"]), "gom": bool(n["gom"]), "telegram": bool(n["telegram"]),
            "co_ky": bool(n["ky"]), "loc": [{**d, "ten": ten_o(d["o"])} for d in json.loads(n["loc"])], "chon": [{"o": o, "ten": ten_o(o)} for o in json.loads(n["chon"])],
            "dich": dich, "canh": json.loads(n["canh"]), "cuoi": cuoi, "dem": dem}


def _cot(bo_nao: str, nguoi_: str, n: dict, t: dict) -> dict:
    """Trường người gửi vào thành cột. Việc của Zero thì đặt hay sửa luôn ở sổ việc."""
    c = {}
    if (ten := t.get("ten")) is not None:
        if not ten.strip():
            raise Loi("Chưa đặt tên.")
        c["ten"] = ten.strip()[:80]
    if (loc := t.get("loc")) is not None:
        if any(d.get("phep") not in PHEP or not isinstance(d.get("o"), list) or not str(d.get("gia", "")).strip() for d in loc):
            raise Loi("Điều kiện chưa đủ.", "Mỗi điều kiện cần một ô của sự kiện, cách so và giá trị.")
        c["loc"] = json.dumps([{"o": d["o"], "phep": d["phep"], "gia": str(d["gia"]).strip()} for d in loc], ensure_ascii=False)
    if (chon := t.get("chon")) is not None:
        c["chon"] = json.dumps(chon, ensure_ascii=False)
    for k in ("gom", "telegram"):
        if t.get(k) is not None:
            c[k] = int(bool(t[k]))
    if (ky := t.get("ky")) is not None:
        c["ky"] = khoa.ma_hoa({"ky": ky.strip()}) if ky.strip() else None
    if t.get("lam") is not None or t.get("dich") is not None:
        lam, d, cu = t.get("lam") or n.get("lam"), t.get("dich") or {}, json.loads(n.get("dich") or "{}")
        if lam not in LAM:
            raise Loi("Chọn việc cần làm khi có sự kiện.")
        c["lam"] = lam
        if lam == "viec":
            c["dich"] = json.dumps(_dat_viec(bo_nao, nguoi_, c.get("ten") or n["ten"], str(d.get("giao") or ""), cu.get("viec")), ensure_ascii=False)
        else:
            _bo_viec(bo_nao, nguoi_, cu)
            c["dich"] = json.dumps(_chon_cong_cu(bo_nao, d) if lam == "cong_cu" else {}, ensure_ascii=False)
    return c


def _dat_viec(bo_nao: str, nguoi_: str, ten: str, giao: str, viec: str | None) -> dict:
    cot = {"ten": ten, "loi_giao": giao, "lich": {"kieu": "su_kien", "khi": f"có tin từ {ten}"}}
    if viec and kho.mot(bo_nao, "SELECT 1 FROM viec WHERE ma=? AND nguoi=? AND xoa=0", viec, nguoi_):
        theo_lich.sua(bo_nao, nguoi_, viec, **cot)
    else:
        viec = theo_lich.dat(bo_nao, nguoi_, kieu="lam", **cot)["ma"]
    return {"giao": giao.strip(), "viec": viec}


def _bo_viec(bo_nao: str, nguoi_: str, dich: dict, xoa: bool = True) -> None:
    if dich.get("viec") and kho.mot(bo_nao, "SELECT 1 FROM viec WHERE ma=? AND nguoi=?", dich["viec"], nguoi_):
        theo_lich.dat_xoa(bo_nao, nguoi_, dich["viec"], xoa)


def _chon_cong_cu(bo_nao: str, d: dict) -> dict:
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", str(d.get("ung_dung") or ""))
    c = h and kho.mot(bo_nao, "SELECT * FROM cong_cu WHERE ket_noi=? AND ten=?", h["ma"], str(d.get("cong_cu") or ""))
    if not c:
        raise Loi("Chưa chọn ứng dụng và việc cần gọi.")
    if c["hoi_truoc"]:
        raise Loi("Việc này tiêu tiền hoặc xoá hẳn, lần nào cũng phải có người bấm Đồng ý.", "Chọn Giao cho Zero làm: Zero chuẩn bị xong thì hiện thẻ để bấm.")
    return {"ung_dung": h["ma"], "cong_cu": c["ten"], "tham_so": {k: str(v) for k, v in (d.get("tham_so") or {}).items() if str(v).strip()}}


def _dia_chi(ma: str) -> str:
    return f"http://127.0.0.1:{luot.cong}/su-kien/{ma}"


def _bam(ma: str) -> str:
    return hashlib.sha256(ma.encode()).hexdigest()


def tao_webhook(bo_nao: str, nguoi_: str, t: dict) -> dict:
    ma_kin, ma = secrets.token_urlsafe(32), kho.ma_moi()
    c = _cot(bo_nao, nguoi_, {"ten": ""}, {"lam": "bao", "ten": "", **t})
    kho.them(bo_nao, "sk_nguon", ma=ma, nguoi=nguoi_, loai="webhook", khoa_bam=_bam(ma_kin), luc=kho.bay_gio(), **c)
    nhat_ky.ghi(bo_nao, "Tạo địa chỉ nhận sự kiện", c["ten"])
    return {**ra(bo_nao, _lay(bo_nao, nguoi_, ma)), "dia_chi": _dia_chi(ma_kin)}


def doi_ma(bo_nao: str, nguoi_: str, ma: str) -> dict:
    n, ma_kin = _lay(bo_nao, nguoi_, ma), secrets.token_urlsafe(32)
    if n["loai"] != "webhook":
        raise Loi("Nguồn này không có địa chỉ để đổi.")
    kho.sua(bo_nao, "sk_nguon", ma, khoa_bam=_bam(ma_kin))
    nhat_ky.ghi(bo_nao, "Đổi mã nhận sự kiện", n["ten"])
    return {"dia_chi": _dia_chi(ma_kin)}


def sua(bo_nao: str, nguoi_: str, ma: str, t: dict) -> dict:
    n = _lay(bo_nao, nguoi_, ma)
    c = _cot(bo_nao, nguoi_, n, t)
    if "ten" in c and "dich" not in c and (d := json.loads(n["dich"])).get("viec"):
        c["dich"] = json.dumps(_dat_viec(bo_nao, nguoi_, c["ten"], d["giao"], d["viec"]), ensure_ascii=False)
    if t.get("bat") is not None:
        c |= {"bat": int(bool(t["bat"])), "dung_vi": "", "hong_lien": 0, "toi": 0}
        if t["bat"]:  # chuyện đợi từ lúc nguồn bị tạm dừng thì làm tiếp ngay
            kho.ghi(bo_nao, "UPDATE su_kien SET sau=0, lan_thu=0 WHERE nguon=? AND trang_thai='cho'", ma)
    if c:
        kho.sua(bo_nao, "sk_nguon", ma, **c)
    return ra(bo_nao, _lay(bo_nao, nguoi_, ma))


def dat_xoa(bo_nao: str, nguoi_: str, ma: str, xoa: bool) -> None:
    n = _lay(bo_nao, nguoi_, ma)
    _bo_viec(bo_nao, nguoi_, json.loads(n["dich"]), xoa)
    kho.sua(bo_nao, "sk_nguon", ma, xoa=int(xoa))


# ---------- nhận ----------
def _ghi_vao(con, n: dict, khoa_: str, du, chu_khoa: bool = False) -> bool:
    """Ghi một sự kiện trong giao dịch đang mở. Sai là đã có rồi. `chu_khoa`: khoá chỉ là băm của nội dung, nên quá một lúc thì chuyện y hệt là chuyện mới."""
    tu = (datetime.now().astimezone() - TRUNG_CHU).isoformat(timespec="seconds") if chu_khoa else ""
    if khoa_ and con.execute("SELECT 1 FROM su_kien WHERE nguon=? AND khoa=? AND luc>?", (n["ma"], khoa_, tu)).fetchone():
        return False
    vi_sao = khong_khop(json.loads(n["loc"]), du) or ("" if n["bat"] or n["dung_vi"] else "Nguồn này đang tắt lúc sự kiện tới")
    con.execute("INSERT INTO su_kien(ma, nguon, khoa, du, trang_thai, loi, luc) VALUES(?,?,?,?,?,?,?)",
                (kho.ma_moi(), n["ma"], khoa_, json.dumps(du, ensure_ascii=False), "bo_qua" if vi_sao else "cho", vi_sao, kho.bay_gio()))
    return True


def _than(tho: bytes, kieu: str):
    chu = tho.decode("utf-8", "replace")
    if "form-urlencoded" in kieu:
        d = dict(parse_qsl(chu))
        chu = d["payload"] if len(d) == 1 and "payload" in d else json.dumps(d)
    try:
        du = json.loads(chu)
    except ValueError:
        du = chu
    return du if isinstance(du, (dict, list)) else {"nội dung": du}


def _ma_su_kien(dau, du) -> str:
    """Mã mà bên gửi đặt cho lần gọi này. `id` trần trong thân thường là mã đơn, đơn đổi hai lần vẫn một mã, nên không dùng."""
    for k, v in dau.items():
        if v and re.search(r"(?:event|delivery|webhook|message|request)[-_]?id$|idempotency-key$|github-delivery$", k):
            return "m:" + v[:200]
    if isinstance(du, dict):
        for k in ("event_id", "eventId", "delivery_id", "message_id", "webhook_id"):
            if isinstance(du.get(k), (str, int)) and du[k] != "":
                return f"m:{du[k]}"[:200]
        if str(du.get("id", "")).startswith("evt"):
            return f"m:{du['id']}"[:200]
    return ""


def _dung_ky(ky: str, tho: bytes, dau) -> bool:
    """Chữ ký HMAC-SHA256 của thân lời gọi, viết hex hay base64, ở bất cứ đầu mục nào có chữ signature hay hmac (GitHub, Shopify, và số đông)."""
    b = hmac.new(ky.encode(), tho, hashlib.sha256)
    dung = {b.hexdigest(), base64.b64encode(b.digest()).decode()}
    return any(hmac.compare_digest(g.encode(), v.strip().removeprefix("sha256=").encode()) for k, v in dau.items() if "signature" in k or "hmac" in k for g in dung)


def nhan(ma_kin: str, dau, tho: bytes) -> dict:
    bam = _bam(ma_kin)
    for b in kho.moi_bo_nao():
        if n := kho.mot(b, "SELECT * FROM sk_nguon WHERE khoa_bam=? AND xoa=0", bam):
            break
    else:
        raise Loi("Không có địa chỉ này.", ma=404)
    if n["ky"] and not _dung_ky(khoa.giai(n["ky"])["ky"], tho, dau):
        kho.sua(b, "sk_nguon", n["ma"], tu_choi=kho.bay_gio())
        raise Loi("Chữ ký không đúng.", ma=401)
    du = _than(tho, dau.get("content-type", ""))
    ma = _ma_su_kien(dau, du)
    with kho.mo(b) as con:
        con.execute("BEGIN IMMEDIATE")
        moi = _ghi_vao(con, n, ma or "c:" + hashlib.sha256(tho).hexdigest(), du, not ma)
    return {"nhan": True, "trung": not moi}


# ---------- làm ----------
async def chay_nen() -> None:
    don = 0.0
    try:
        await asyncio.to_thread(_sau_khi_tat)
    except Exception:
        nhat_ky.log.exception("Dọn sự kiện dở dang hỏng")
    while True:
        try:
            ngo()
            if time.time() - don > 3600:
                don = time.time()
                cu = (datetime.now().astimezone() - timedelta(days=GIU_NGAY)).isoformat(timespec="seconds")
                for b in kho.moi_bo_nao():
                    kho.ghi(b, "DELETE FROM su_kien WHERE luc<? AND trang_thai NOT IN ('cho', 'dang')", cu)
        except Exception:
            nhat_ky.log.exception("Ngó sự kiện hỏng")
        await asyncio.sleep(NHIP)


def _sau_khi_tat() -> None:
    """Lúc mở lại: chuyện đang làm dở thì xem đã giao đi chưa. Chưa thì làm lại, rồi thì đợi kết quả, không biết chắc thì nói ra chứ không làm hai lần."""
    for b in kho.moi_bo_nao():
        for s in kho.doc(b, "SELECT s.*, n.lam, n.dich FROM su_kien s JOIN sk_nguon n ON n.ma=s.nguon WHERE s.trang_thai='dang' AND s.lan=''"):
            lan = s["lam"] == "viec" and kho.mot(b, "SELECT ma FROM lan_chay WHERE su_kien LIKE ?", f"(mã {s['dau']})%")
            if lan:
                kho.sua(b, "su_kien", s["ma"], lan=lan["ma"])
            elif s["lam"] == "cong_cu" and not _chi_doc(json.loads(s["dich"]).get("cong_cu", "")):
                kho.sua(b, "su_kien", s["ma"], trang_thai="hong", loi="Zero bị tắt đúng lúc đang gọi, chưa chắc đã xong hay chưa. Xem trong ứng dụng rồi bấm Chạy lại nếu cần.")
            else:
                kho.sua(b, "su_kien", s["ma"], trang_thai="cho", dau="")


def _chi_doc(ten: str) -> bool:
    return bool(quyen.CHI_DOC.match(quyen.tach_tu(ten))) and not quyen.lam_that(ten)


def ngo() -> None:
    nay = time.time()
    for b in kho.moi_bo_nao():
        _xem_lan(b)
        for n in kho.doc(b, "SELECT * FROM sk_nguon WHERE bat=1 AND xoa=0 AND ma IN (SELECT nguon FROM su_kien WHERE trang_thai='cho' AND sau<=?)", nay):
            _mo_nen(b, n["ma"], _lam(b, n))


def _mo_nen(bo_nao: str, khoa_: str, viec) -> None:
    """Mỗi nguồn một việc nền một lúc, nên các chuyện của nó đi đúng thứ tự."""
    if (bo_nao, khoa_) in _dang:
        return viec.close()
    _dang.add((bo_nao, khoa_))
    t = asyncio.create_task(viec)
    _viec_nen.add(t)

    def xong(t: asyncio.Task) -> None:
        _viec_nen.discard(t)
        _dang.discard((bo_nao, khoa_))
        if not t.cancelled() and t.exception():
            nhat_ky.log.error("Nguồn sự kiện %s hỏng", khoa_, exc_info=t.exception())
    t.add_done_callback(xong)


async def _lam(bo_nao: str, n: dict) -> None:
    if bo_nao not in [b["ma"] for b in nguoi.bo_nao_cua(n["nguoi"])]:
        return kho.sua(bo_nao, "sk_nguon", n["ma"], bat=0, dung_vi="Người tạo nguồn này không còn ở bộ não này.")
    while n := kho.mot(bo_nao, "SELECT * FROM sk_nguon WHERE ma=? AND bat=1 AND xoa=0", n["ma"]):
        gom = n["gom"] and n["lam"] != "cong_cu"
        ds = kho.doc(bo_nao, "SELECT * FROM su_kien WHERE nguon=? AND trang_thai='cho' AND sau<=? ORDER BY so LIMIT ?", n["ma"], time.time(), GOM_TOI_DA if gom else 1)
        if not ds or gom and len(ds) < GOM_TOI_DA and datetime.now().astimezone() - datetime.fromisoformat(ds[-1]["luc"]) < timedelta(seconds=GOM_CHO):
            return
        if n["lam"] == "viec":
            return await _giao(bo_nao, n, ds)  # việc chạy lâu, tin sau đợi lần ngó sau
        await (_goi_thang if n["lam"] == "cong_cu" else _bao)(bo_nao, n, ds)


def _doi(bo_nao: str, ds: list[dict], **cot) -> None:
    dau, gia = ",".join(f"{c}=?" for c in cot), ",".join("?" * len(ds))
    kho.ghi(bo_nao, f"UPDATE su_kien SET {dau} WHERE ma IN ({gia})", *cot.values(), *(s["ma"] for s in ds))


async def _giao(bo_nao: str, n: dict, ds: list[dict]) -> None:
    viec = json.loads(n["dich"])["viec"]
    v = kho.mot(bo_nao, "SELECT bat, xoa FROM viec WHERE ma=?", viec)
    if not v or v["xoa"]:
        return _tam_dung(bo_nao, n, "Việc giao cho Zero đã bị xoá ở trang Việc. Bấm Sửa để giao lại.")
    if not v["bat"]:
        return _doi(bo_nao, ds, trang_thai="bo_qua", loi="Việc này đang tắt ở trang Việc lúc sự kiện tới")
    if kho.mot(bo_nao, "SELECT 1 FROM lan_chay WHERE viec=? AND trang_thai='dang'", viec):
        return  # việc đang bận: chuyện nằm lại hàng, lát sau ngó lại
    dau = kho.ma_moi()
    _doi(bo_nao, ds, trang_thai="dang", dau=dau, lan="", loi="")
    lan = await theo_lich.chay_vi_su_kien(bo_nao, viec, _ke(n, ds, dau))
    _doi(bo_nao, ds, **({"lan": lan} if lan else {"trang_thai": "cho", "dau": ""}))


def _xem_lan(bo_nao: str) -> None:
    """Việc đã giao thì theo tới lúc xong. Việc hỏng vì mạng hay model đã được `theo_lich` tự thử lại một lần."""
    for h in kho.doc(bo_nao, """SELECT DISTINCT s.nguon, s.lan, c.trang_thai, c.loi FROM su_kien s JOIN lan_chay c ON c.ma=s.lan
            WHERE s.trang_thai='dang' AND c.trang_thai IN ('xong', 'hong', 'dung')"""):
        n = kho.mot(bo_nao, "SELECT * FROM sk_nguon WHERE ma=?", h["nguon"])
        kho.ghi(bo_nao, "UPDATE su_kien SET trang_thai=?, loi=? WHERE nguon=? AND lan=? AND trang_thai='dang'", "xong" if h["trang_thai"] == "xong" else "hong",
                {"xong": "", "dung": "Đã bấm Dừng lúc đang làm."}.get(h["trang_thai"], h["loi"] or ""), h["nguon"], h["lan"])
        if h["trang_thai"] != "dung":
            _dem(bo_nao, n, h["trang_thai"] == "hong" and (h["loi"] or "Việc giao cho Zero không làm được."))


def _dem(bo_nao: str, n: dict, loi) -> bool:
    """Đếm lần hỏng liền nhau, đủ thì tạm dừng. Trả về có vừa dừng không."""
    lien = n["hong_lien"] + 1 if loi else 0
    kho.sua(bo_nao, "sk_nguon", n["ma"], hong_lien=lien)
    if lien >= HONG_LIEN:
        _tam_dung(bo_nao, n, f"Hỏng {lien} lần liền. Lần cuối: {loi}")
    return lien >= HONG_LIEN


def _tam_dung(bo_nao: str, n: dict, vi: str) -> None:
    kho.sua(bo_nao, "sk_nguon", n["ma"], bat=0, dung_vi=vi[:500])
    bao.gui(bo_nao, n["nguoi"], "hong", f"Đã tạm dừng: {n['ten']}", f"{vi} Sự kiện tới thêm vẫn được giữ, bật lại là làm tiếp.", viec=f"su-kien/{n['ma']}")


async def _goi_thang(bo_nao: str, n: dict, ds: list[dict]) -> None:
    s, d = ds[0], json.loads(n["dich"])
    h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", d["ung_dung"])
    if not h or not h["bat"]:
        return _tam_dung(bo_nao, n, "Ứng dụng cần gọi đã bị gỡ hoặc đang tắt.")
    c = kho.mot(bo_nao, "SELECT khuon, hoi_truoc FROM cong_cu WHERE ket_noi=? AND ten=?", h["ma"], d["cong_cu"])
    if c and c["hoi_truoc"]:
        return _tam_dung(bo_nao, n, "Việc cần gọi giờ phải có người bấm Đồng ý, nên Zero không tự gọi nữa.")
    _doi(bo_nao, ds, trang_thai="dang", lan_thu=s["lan_thu"] + 1, loi="")
    app, loi, chac = cong_ung_dung.UngDung(bo_nao, ket_noi.slug_cua(h["ten"]), kho.thu_muc_tep(bo_nao)), "", True
    try:
        kq = await app.goi(ket_noi.lam_sach(d["cong_cu"]), _tham_so(json.loads((c or {}).get("khuon") or "{}").get("inputSchema") or {}, d["tham_so"], json.loads(s["du"])))
        chu = " ".join(getattr(k, "text", "") for k in kq.content)[:500]
        loi = kq.isError and (chu or "Ứng dụng báo lỗi.")
    except Loi as e:
        loi, chac = e.loi, "chưa chắc" not in e.loi  # đứt giữa chừng: có thể đã làm rồi, gọi lại là làm hai lần
    finally:
        await app.dong()
    if not loi:
        _doi(bo_nao, ds, trang_thai="xong", ra=chu)
        _dem(bo_nao, n, "")
        return
    het = not chac or s["lan_thu"] >= len(GIAN)
    _doi(bo_nao, ds, loi=loi[:500], **({"trang_thai": "hong"} if het else {"trang_thai": "cho", "sau": time.time() + GIAN[s["lan_thu"]]}))
    if not _dem(bo_nao, n, loi) and het:
        bao.gui(bo_nao, n["nguoi"], "hong", f"Không gọi được: {n['ten']}", loi, viec=f"su-kien/{n['ma']}")


async def _bao(bo_nao: str, n: dict, ds: list[dict]) -> None:
    """Mã của dòng chuông là mã sự kiện, nên tắt máy giữa chừng rồi làm lại cũng chỉ có một dòng."""
    chu = _gon(n, json.loads(ds[-1]["du"]))
    bao.gui(bo_nao, n["nguoi"], "nhac" if n["telegram"] else "ket_qua", n["ten"] if len(ds) == 1 else f"{n['ten']}: {len(ds)} tin mới", chu if len(ds) == 1 else "Tin cuối:\n" + chu,
            viec=f"su-kien/{n['ma']}", ma=ds[0]["ma"] + ds[0]["dau"])
    _doi(bo_nao, ds, trang_thai="xong")


# ---------- đường web ----------
router = APIRouter()


@router.post("/su-kien/{ma_kin}")
async def _nhan(ma_kin: str, yc: Request):
    """Nơi duy nhất của Zero nhận lời gọi từ chương trình khác, nên chỉ mã dài trong địa chỉ mở được."""
    tho = b""
    async for khuc in yc.stream():
        tho += khuc
        if len(tho) > TRAN_THAN:
            raise Loi("Sự kiện lớn hơn 1 MB.", ma=413)
    return await asyncio.to_thread(nhan, ma_kin, dict(yc.headers), tho)


@router.get("/api/su-kien")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    return [ra(b, x) for x in kho.doc(b, "SELECT * FROM sk_nguon WHERE nguoi=? AND xoa=0 ORDER BY rowid DESC", n["ma"])]


@router.get("/api/su-kien/ung-dung")
def _ung_dung(n: dict = Depends(ai), b: str = Depends(bo)):
    """Ứng dụng và việc gọi được, để chọn trong biểu mẫu."""
    return [{"ma": h["ma"], "ten": h["ten"], "cong_cu": [{"ten": c["ten"], "mo_ta": c["mo_ta"], "hoi_truoc": bool(c["hoi_truoc"]), "chi_doc": _doc_duoc(c), "khuon": json.loads(c["khuon"] or "{}").get("inputSchema") or {}}
             for c in kho.doc(b, "SELECT * FROM cong_cu WHERE ket_noi=? ORDER BY rowid", h["ma"])]} for h in kho.doc(b, "SELECT ma, ten FROM ket_noi WHERE bat=1 AND trang_thai='tot' ORDER BY rowid")]


def _doc_duoc(c: dict) -> bool:
    ghi_chu = (json.loads(c["khuon"] or "{}").get("annotations") or {}).get("readOnlyHint")
    return not c["hoi_truoc"] and (bool(ghi_chu) or _chi_doc(c["ten"]))


@router.post("/api/su-kien")
async def _tao(t: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return await asyncio.to_thread(tao_webhook, b, n["ma"], t)


@router.patch("/api/su-kien/{ma}")
def _sua(ma: str, t: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return sua(b, n["ma"], ma, t)


@router.delete("/api/su-kien/{ma}")
def _xoa(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    dat_xoa(b, n["ma"], ma, True)
    return {}


@router.post("/api/su-kien/{ma}/lay-lai")
def _lay_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    dat_xoa(b, n["ma"], ma, False)
    return {}


@router.post("/api/su-kien/{ma}/doi-ma")
def _doi_ma(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return doi_ma(b, n["ma"], ma)


@router.post("/api/su-kien/{ma}/thu")
def _thu(ma: str, mau: str | None = tuy(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Gửi thử: đi đúng đường của sự kiện thật. Không đưa mẫu thì dùng lại sự kiện gần nhất."""
    x = _lay(b, n["ma"], ma)
    cu = kho.mot(b, "SELECT du FROM su_kien WHERE nguon=? ORDER BY so DESC LIMIT 1", ma)
    if not (mau or "").strip() and not cu:
        raise Loi("Chưa có sự kiện nào để gửi thử.", "Dán một mẫu dữ liệu vào ô, hoặc bấm gửi thử ở dịch vụ kia.")
    with kho.mo(b) as con:
        _ghi_vao(con, x, "", _than(mau.encode(), "") if (mau or "").strip() else json.loads(cu["du"]))
    return {}


@router.get("/api/su-kien/{ma}/tin")
def _ds_tin(ma: str, truoc: int = 0, n: dict = Depends(ai), b: str = Depends(bo)):
    x = _lay(b, n["ma"], ma)
    ds = kho.doc(b, """SELECT s.*, ifnull(c.tin, '') tin, ifnull(t.hoi_thoai, '') hoi_thoai FROM su_kien s LEFT JOIN lan_chay c ON c.ma=s.lan AND s.lan<>'' LEFT JOIN tin t ON t.ma=c.tin
        WHERE s.nguon=? AND (?=0 OR s.so<?) ORDER BY s.so DESC LIMIT 30""", ma, truoc, truoc)
    return [{**{k: s[k] for k in ("so", "ma", "trang_thai", "loi", "lan_thu", "ra", "luc", "tin", "hoi_thoai")}, "lai_luc": s["sau"] if s["trang_thai"] == "cho" and s["sau"] > time.time() else 0,
             "gon": _gon(x, json.loads(s["du"])), "o": truong(json.loads(s["du"])), "du": s["du"][:20_000]} for s in ds]


@router.post("/api/su-kien/tin/{ma}/chay-lai")
def _chay_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    s = kho.mot(b, "SELECT s.trang_thai FROM su_kien s JOIN sk_nguon n ON n.ma=s.nguon WHERE s.ma=? AND n.nguoi=?", ma, n["ma"])
    if not s:
        raise Loi("Không có sự kiện này.", ma=404)
    if s["trang_thai"] == "dang":
        raise Loi("Sự kiện này đang làm rồi.", ma=409)
    kho.sua(b, "su_kien", ma, trang_thai="cho", loi="", lan_thu=0, sau=0, dau=kho.ma_moi(), lan="", ra="")
    return {}
