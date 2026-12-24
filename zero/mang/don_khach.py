"""Đơn và lịch khách đặt qua chat (câu 54, 89, 191). Bot chỉ lên bản nháp, giá do code tra trong tài liệu; nhân viên sửa, xác nhận hay bỏ.
Đơn và lịch đếm riêng: đủ 50 bản nháp liền được xác nhận mà không phải sửa thì trang hỏi có cho tự chốt không. Bị sửa hay bỏ một bản là đếm lại và về bấm tay."""
import json

from fastapi import APIRouter, Body, Depends

from .. import kho, nhat_ky
from ..duong import ai, bo, can
from ..loi import Loi
from . import khach
from .cong_su import la_quan_ly, quan

# dk_don.trang_thai: nhap | chot | bo. dung: 1 là người xác nhận đúng bản bot lên, 0 là đã phải sửa hay bỏ, trống là không tính (người tự lập, máy tự chốt). nd: {mon: [{ten, sl, gia, ghi}], luc, ten, dien_thoai, dia_chi, ghi, phi}; phi là tiền giao, 0 là miễn phí, trống là chưa biết; gia 0 là tặng, trống là chưa biết. giao_luc: đã giao hay khách đã tới lúc nào. bao_nd: nd lần cuối khách nhận được, trống là chưa báo
BANG = ["""
    CREATE TABLE dk_don(ma TEXT PRIMARY KEY, so INTEGER NOT NULL, kieu TEXT NOT NULL, cuoc TEXT NOT NULL, khach TEXT NOT NULL, kenh TEXT NOT NULL DEFAULT '', nd TEXT NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'nhap',
        dung INTEGER, sua INTEGER NOT NULL DEFAULT 0, tu_chot INTEGER NOT NULL DEFAULT 0, nguoi TEXT NOT NULL DEFAULT '', chot_luc TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE INDEX dk_don_theo_cuoc ON dk_don(cuoc)""", "ALTER TABLE dk_don ADD COLUMN giao_luc TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE dk_don ADD COLUMN bao_nd TEXT NOT NULL DEFAULT ''; UPDATE dk_don SET bao_nd=nd WHERE trang_thai='chot' AND cuoc<>''"]  # đơn cũ: coi như khách đã được báo
DU_DON, DAU_TAY = 50, 5  # số bản đúng liền nhau, và số đơn đầu của một kênh mới nối luôn có người bấm
TEN = {"don": "đơn", "lich": "lịch"}


def lay(b: str, ma: str) -> dict:
    d = kho.mot(b, "SELECT * FROM dk_don WHERE ma=?", ma)
    if not d:
        raise Loi("Không có đơn này.", ma=404)
    return d


def ra(b: str, d: dict) -> dict:
    nd = json.loads(d["nd"])
    return {**nd, "hen": nd["luc"], **{k: d[k] for k in ("ma", "so", "kieu", "cuoc", "khach", "trang_thai", "luc", "chot_luc", "giao_luc")}, "phi": nd.get("phi"), "tu_chot": bool(d["tu_chot"]), "nguoi": khach._ten_nguoi(d["nguoi"]), "tong": _tong(nd), "phai_tra": _tong(nd) + (nd.get("phi") or 0), "thieu": _thieu(d["kieu"], nd), "chan": _chan(d["kieu"], nd),
            "bao": "" if d["trang_thai"] != "chot" or not d["cuoc"] or _khach_co(d) else "moi" if d["bao_nd"] else "chua"}


def _tong(nd: dict) -> float:
    return sum((m["gia"] or 0) * m["sl"] for m in nd["mon"])


def _khach_co(d: dict) -> bool:
    """Khách đã nhận đúng bản đang có trong sổ."""
    return bool(d["bao_nd"]) and _nhu_nhau(json.loads(d["bao_nd"]), json.loads(d["nd"]))


def _nhu_nhau(a: dict, b: dict) -> bool:
    return {"phi": None, **a} == {"phi": None, **b}


def _chan(kieu: str, nd: dict) -> str:
    """Đơn còn thiếu gì nên chưa tính được tổng, trống là đủ. Thiếu thì không xác nhận, không báo khách: khách sẽ nhận một con số sai."""
    if kieu != "don":
        return ""
    if not nd["mon"]:
        return "món"
    gia = ", ".join(m["ten"] for m in nd["mon"] if m["gia"] is None)
    return " và ".join(filter(None, (gia and f"giá cho {gia}", "phí giao" if nd["dia_chi"] and nd.get("phi") is None else "")))


def _doi_du(d: dict) -> None:
    if chan := _chan(d["kieu"], json.loads(d["nd"])):
        raise Loi(f"Đơn này chưa tính được tổng tiền vì thiếu {chan}.", "Bấm Sửa để điền rồi làm lại.")


def _thieu(kieu: str, nd: dict) -> list[str]:
    return [t for t, co in (("món", nd["mon"] or kieu == "lich"), ("giá", all(m["gia"] is not None for m in nd["mon"])), ("phí giao", kieu == "lich" or not nd["dia_chi"] or nd.get("phi") is not None), ("số điện thoại", nd["dien_thoai"]), ("địa chỉ", nd["dia_chi"] or kieu == "lich"), ("giờ hẹn", nd["luc"] or kieu == "don")) if not co]


def chuoi(b: str, kieu: str) -> int:
    """Bao nhiêu bản nháp gần nhất liền nhau được xác nhận đúng như bot lên."""
    n = 0
    for h in kho.doc(b, "SELECT dung FROM dk_don WHERE kieu=? AND dung IS NOT NULL ORDER BY chot_luc DESC, rowid DESC LIMIT ?", kieu, DU_DON):
        if not h["dung"]:
            break
        n += 1
    return n


def tu_chot(b: str, kieu: str) -> bool:
    return bool(khach.dat(b, f"tu_chot_{kieu}"))


def tu_bot(b: str, bot: dict, cuoc: str, d: dict) -> str:
    """Bot nghe ra khách muốn mua hay đặt lịch: lập bản nháp, hay sửa bản đang nháp của chính cuộc này theo lời mới. Trả mã."""
    c = kho.mot(b, "SELECT * FROM kh_cuoc WHERE ma=?", cuoc)
    hs = kho.mot(b, "SELECT * FROM kh_khach WHERE ma=?", c["khach"])
    cu = kho.mot(b, "SELECT * FROM dk_don WHERE cuoc=? AND kieu=? AND trang_thai='nhap' ORDER BY rowid DESC LIMIT 1", cuoc, d["kieu"])
    truoc = json.loads(cu["nd"]) if cu else {"mon": [], "luc": "", "ghi": ""}
    if cu and cu["sua"]:  # người đã sửa tay thì không để lời mới của khách đè lên
        return cu["ma"]
    nd = {"mon": d["mon"] or truoc["mon"], "luc": d["luc"] or truoc["luc"], "ghi": truoc["ghi"], **{k: d.get(k) or truoc.get(k) or hs[k] for k in ("ten", "dien_thoai", "dia_chi")}, "phi": truoc.get("phi") if d.get("phi") is None else d["phi"]}  # khách cho người nhận khác thì theo lời vừa nói, không theo hồ sơ
    if cu:
        ma = cu["ma"]
        kho.sua(b, "dk_don", ma, nd=json.dumps(nd, ensure_ascii=False))
    else:
        ma = _them(b, d["kieu"], c, nd)
        khach.bao_nguoi(b, cuoc, f"{hs['ten'] or 'Một khách'} muốn {'đặt hàng' if d['kieu'] == 'don' else 'đặt lịch'}", mot_dong(nd), f"don{ma}")
    tay = kho.mot(b, "SELECT count(*) n FROM dk_don WHERE kenh=? AND kieu=? AND trang_thai='chot'", c["kenh"], d["kieu"])["n"] < DAU_TAY
    if d["chot"] and tu_chot(b, d["kieu"]) and not tay and not _thieu(d["kieu"], nd) and _tong(nd) < (bot["dat"]["muc_tien"] or float("inf")) and khach._bot("che_do_cua")(b)(khach._bot("_cuoc")(b, cuoc)) == "tu":
        kho.sua(b, "dk_don", ma, trang_thai="chot", tu_chot=1, chot_luc=kho.bay_gio())
        khach.chay(_bao_khach(b, ma, "bot", ""))
    return ma


def _them(b: str, kieu: str, c: dict, nd: dict) -> str:
    ma = kho.ma_moi()
    with kho.mo(b) as con:
        con.execute("BEGIN IMMEDIATE")
        so = con.execute("SELECT ifnull(max(so), 0) + 1 FROM dk_don WHERE kieu=?", (kieu,)).fetchone()[0]
        con.execute("INSERT INTO dk_don(ma, so, kieu, cuoc, khach, kenh, nd, luc) VALUES(?,?,?,?,?,?,?,?)", (ma, so, kieu, c["ma"], c["khach"], c["kenh"], json.dumps(nd, ensure_ascii=False), kho.bay_gio()))
    return ma


def mot_dong(nd: dict) -> str:
    from .bot_khach import tien_viet
    mon = ", ".join(f"{m['sl']} {m['ten']}" + (" (chưa rõ giá)" if m["gia"] is None else f" x {tien_viet(m['gia'])}") for m in nd["mon"])
    return ". ".join(filter(None, (mon, f"Tổng {tien_viet(t)}" if (t := _tong(nd)) else "", f"Hẹn {nd['luc']}" if nd["luc"] else "", nd["dien_thoai"], nd["dia_chi"])))


async def _bao_khach(b: str, ma: str, vai: str, nguoi: str) -> dict:
    """Câu xác nhận soạn sẵn, chỉ điền từ đơn: không qua model nên không có chữ nào ngoài đơn. Khách đã có một bản trước thì nói là bản cập nhật."""
    from .bot_khach import tien_viet
    d = lay(b, ma)
    nd = json.loads(d["nd"])
    mon = "\n".join(f"- {m['sl']} {m['ten']}" + ("" if m["gia"] is None else f": {tien_viet(m['gia'] * m['sl'])}" if m["gia"] else ": tặng") for m in nd["mon"])
    tong, phi = _tong(nd), nd.get("phi")
    tien = ([f"Tiền hàng: {tien_viet(tong)}"] if tong else []) + ([] if phi is None else [f"Phí giao: {tien_viet(phi)}" if phi else "Phí giao: miễn phí"]) + ([f"Tổng: {tien_viet(tong + phi)}"] if tong and phi else [])
    viec = "cập nhật" if d["bao_nd"] else "xác nhận"
    chu = ("\n".join([f"Dạ bên em {viec} đơn của anh/chị ạ:", mon, *tien, *([f"Giao lúc: {nd['luc']}"] if nd["luc"] else []), *([f"Giao tới: {nd['dia_chi']}"] if nd["dia_chi"] else [])]) if d["kieu"] == "don"
           else f"Dạ bên em {viec} lịch của anh/chị ạ: {nd['luc']}" + (f"\n{mon}" if mon else ""))
    tin = await khach.gui(b, d["cuoc"], chu + "\nCần đổi gì anh/chị nhắn em nhé.", vai=vai, nguoi=nguoi)
    if tin["trang_thai"] == "xong":
        kho.sua(b, "dk_don", ma, bao_nd=d["nd"])
    return tin


def khach_kem(b: str, c: dict) -> dict:
    return {"don": [ra(b, d) for d in kho.doc(b, "SELECT * FROM dk_don WHERE khach=? ORDER BY rowid DESC LIMIT 20", c["khach"])]}


def khach_xoa(b: str, ma: str, cuoc: list[str]) -> None:
    """Giữ hoá đơn đã bán, bỏ tên, số, địa chỉ và ghi chú. Bản nháp thì xoá hẳn."""
    kho.ghi(b, "DELETE FROM dk_don WHERE khach=? AND trang_thai<>'chot'", ma)
    for d in kho.doc(b, "SELECT ma, nd FROM dk_don WHERE khach=?", ma):
        nd = json.loads(d["nd"])
        kho.sua(b, "dk_don", d["ma"], khach="", cuoc="", bao_nd="", nd=json.dumps({**nd, "ten": "", "dien_thoai": "", "dia_chi": "", "ghi": "", "mon": [{**m, "ghi": ""} for m in nd["mon"]]}, ensure_ascii=False))


def khach_thong_ke(b: str, tu: str) -> dict:
    ds = kho.doc(b, "SELECT kieu, trang_thai, nd FROM dk_don WHERE luc>=?", tu)
    return {"don": {"nhap": sum(d["trang_thai"] == "nhap" for d in ds), "chot": sum(d["trang_thai"] == "chot" for d in ds), "tien": sum(_tong(json.loads(d["nd"])) for d in ds if d["trang_thai"] == "chot" and d["kieu"] == "don")}}


# ---------- đường web ----------
router = APIRouter(prefix="/api/don-khach")


@router.get("")
def _ds(loc: str = "nhap", n: dict = Depends(ai), b: str = Depends(bo)):
    ds = kho.doc(b, "SELECT d.*, k.ten ten_khach FROM dk_don d LEFT JOIN kh_khach k ON k.ma=d.khach WHERE ?='' OR CASE WHEN d.giao_luc<>'' THEN 'giao' ELSE d.trang_thai END=? ORDER BY d.rowid DESC LIMIT 200", loc, loc)
    return {"ds": [{**ra(b, d), "ten_khach": d["ten_khach"] or ""} for d in ds], "cho": kho.mot(b, "SELECT count(*) n FROM dk_don WHERE trang_thai='nhap'")["n"], "du": DU_DON, "quan_ly": la_quan_ly(b, n),
            "tu_chot": {k: {"bat": tu_chot(b, k), "chuoi": chuoi(b, k)} for k in TEN}}


@router.patch("/{ma}")
def _sua(ma: str, t: dict = Body(), b: str = Depends(bo)):
    d = lay(b, ma)
    nd = json.loads(d["nd"])
    if d["trang_thai"] == "bo":
        raise Loi("Đơn này đã bỏ.", ma=409)
    if t.get("mon") is not None:
        nd["mon"] = [_mon(m, i) for i, m in enumerate(t["mon"], 1)]
        if not nd["mon"] and d["kieu"] == "don":
            raise Loi("Đơn cần ít nhất một món.", "Không bán nữa thì bấm Bỏ, đừng xoá hết món.")
        if d["kieu"] == "don" and (thieu := [m["ten"] for m in nd["mon"] if m["gia"] is None]):
            raise Loi(f"{thieu[0]} chưa có giá.", "Gõ giá, ví dụ 25000. Tặng kèm thì gõ 0.")
    if "phi" in t:
        nd["phi"] = _so(t["phi"], "Phí giao")
    moi = nd | {k: str(t[k]).strip()[:300] for k in ("luc", "ten", "dien_thoai", "dia_chi", "ghi") if t.get(k) is not None}
    cu = json.loads(d["nd"])
    khac = not _nhu_nhau(cu, moi if cu.get("phi") is not None else {**moi, "phi": None})  # bot chưa biết phí giao mà người điền thêm thì không tính là bot lên sai
    kho.sua(b, "dk_don", ma, nd=json.dumps(moi, ensure_ascii=False), **({"sua": 1} if khac else {}))
    if khac and d["tu_chot"]:
        _dem_lai(b, d)
    return ra(b, lay(b, ma))


def _so(v, ten: str) -> float | None:
    """Số tiền người điền. Trống là chưa biết."""
    if v is None or v == "":
        return None
    try:
        so = float(v)
    except (TypeError, ValueError):
        so = -1
    if not 0 <= so < 1e12:
        raise Loi(f"{ten} phải là con số, ví dụ 30000.")
    return so


def _mon(m: dict, i: int) -> dict:
    """Một món người vừa sửa. Sai dạng thì báo đúng dòng đó, đơn trong sổ giữ nguyên."""
    ten = str(m.get("ten") or "").strip()[:120]
    if not ten:
        raise Loi(f"Món {i} chưa có tên.")
    try:
        sl = int(m.get("sl"))
    except (TypeError, ValueError):
        sl = 0
    if not 0 < sl < 1_000_000:
        raise Loi(f"Số lượng của {ten} phải là số, từ 1 trở lên.")
    return {"ten": ten, "sl": sl, "gia": _so(m.get("gia"), f"Giá của {ten}"), "ghi": str(m.get("ghi") or "")[:200]}


def _dem_lai(b: str, d: dict) -> None:
    """Đơn máy tự chốt mà người phải sửa hay bỏ: thôi tự chốt, đếm lại từ đầu."""
    kho.sua(b, "dk_don", d["ma"], dung=0, tu_chot=0)
    if tu_chot(b, d["kieu"]):
        khach.ghi_dat(b, f"tu_chot_{d['kieu']}", False)
        for n in khach.quan_ly(b):
            khach.bao.gui(b, n, "can_quyet", f"Đã thôi tự chốt {TEN[d['kieu']]}", f"Vừa có {TEN[d['kieu']]} tự chốt phải sửa hoặc bỏ, nên từ giờ {TEN[d['kieu']]} nào cũng đợi người xác nhận.", viec="khach/don")


@router.post("/{ma}/chot")
async def _chot(ma: str, bao: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    d = lay(b, ma)
    if d["trang_thai"] == "nhap":
        _doi_du(d)
    if not kho.ghi(b, "UPDATE dk_don SET trang_thai='chot', dung=?, nguoi=?, chot_luc=? WHERE ma=? AND trang_thai='nhap'", int(not d["sua"]), n["ma"], kho.bay_gio(), ma):
        raise Loi("Đơn này đã xử lý rồi.", ma=409)
    nhat_ky.ghi(b, "Xác nhận đơn khách", f"{d['kieu']} {d['so']}")
    tin = await _bao_khach(b, ma, "nguoi", n["ma"]) if bao and d["cuoc"] else None
    return {**ra(b, lay(b, ma)), "tin": tin}


@router.post("/{ma}/bao")
async def _bao(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Gửi khách bản mới nhất của một đơn đã xác nhận."""
    d = lay(b, ma)
    if d["trang_thai"] != "chot" or not d["cuoc"]:
        raise Loi("Đơn này chưa xác nhận." if d["cuoc"] else "Đơn này không còn gắn với cuộc chat nào.", ma=409)
    if _khach_co(d):
        raise Loi("Khách đã có đúng bản này rồi.", ma=409)
    _doi_du(d)
    tin = await _bao_khach(b, ma, "nguoi", n["ma"])
    return {**ra(b, lay(b, ma)), "tin": tin}


@router.post("/{ma}/giao")
def _giao(ma: str, roi: bool = can(), b: str = Depends(bo)):
    """Đơn đã giao, khách đặt lịch đã tới. `roi` sai là rút lại."""
    if lay(b, ma)["trang_thai"] != "chot":
        raise Loi("Đơn này chưa xác nhận.", ma=409)
    kho.sua(b, "dk_don", ma, giao_luc=kho.bay_gio() if roi else "")
    return ra(b, lay(b, ma))


@router.post("/{ma}/bo")
def _bo(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    d = lay(b, ma)
    if d["tu_chot"]:
        _dem_lai(b, d)
    kho.sua(b, "dk_don", ma, trang_thai="bo", dung=0, nguoi=n["ma"], chot_luc=kho.bay_gio())
    return ra(b, lay(b, ma))


@router.put("/tu-chot/{kieu}", dependencies=[Depends(quan)])
def _dat_tu_chot(kieu: str, bat: bool = can(), b: str = Depends(bo)):
    if kieu not in TEN:
        raise Loi("Chỉ có đơn và lịch.")
    if bat and (co := chuoi(b, kieu)) < DU_DON:
        raise Loi(f"Mới đúng liền {co} trên {DU_DON} {TEN[kieu]}.", "Bot lên nháp đúng, không phải sửa đủ số đó thì mới bật được.", 409)
    khach.ghi_dat(b, f"tu_chot_{kieu}", bat)
    return {}
