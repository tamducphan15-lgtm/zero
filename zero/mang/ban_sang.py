"""Bàn sáng nay: số liệu cho màn chào. Việc đang đợi người này bấm, khách đang đợi, hôm nay còn gì, và Zero đã làm gì lúc họ vắng. Ghép từ sổ, không gọi model.

Con số ở đây lấy đúng từ chỗ các trang Việc, Khách, Của tôi đang lấy, nên không bao giờ nói khác nhau."""
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends

from .. import kho, theo_lich
from ..duong import ai, bo
from . import bang_viec, doc_thu, khach, team, viec_toi

# cuoi: lần cuối người này làm gì trên trang. vang: họ rời đi lúc nào trước lần quay lại gần nhất
BANG_CHUNG = ["CREATE TABLE bs_mat(nguoi TEXT PRIMARY KEY, cuoi TEXT NOT NULL, vang TEXT NOT NULL)"]
VANG = timedelta(minutes=30)  # im lâu hơn chừng này là đã rời đi
LAN_DAU = timedelta(hours=24)  # chưa biết họ rời đi lúc nào thì kể từ bấy nhiêu giờ trước
DONG = 3  # mỗi thẻ nhiều nhất bấy nhiêu dòng
router = APIRouter()
_vua_ghi: dict[str, datetime] = {}


# ---------- người này rời đi lúc nào ----------
def _nay() -> datetime:
    return datetime.now().astimezone()


def _doc_mat(nguoi: str, nay: datetime) -> tuple[datetime | None, str]:
    """(lần cuối, lúc rời đi), tính như thể họ vừa quay lại đúng lúc này."""
    r = kho.mot("", "SELECT cuoi, vang FROM bs_mat WHERE nguoi=?", nguoi)
    if not r:
        return None, ""
    cuoi = datetime.fromisoformat(r["cuoi"])
    return cuoi, r["cuoi"] if nay - cuoi > VANG else r["vang"]


def co_loi_goi(yc, n: dict) -> None:
    """Mở trang hay bấm gì đó là đang có mặt. Trang để mở qua đêm vẫn tự hỏi máy chủ, những lời hỏi đó không tính."""
    if yc.url.path == "/api/bao/doc" or yc.method == "GET" and yc.url.path != "/api/toi":
        return
    nay = _nay()
    if nay - _vua_ghi.get(n["ma"], nay - VANG) < timedelta(minutes=1):
        return
    _vua_ghi[n["ma"]] = nay
    kho.ghi("", "INSERT OR REPLACE INTO bs_mat(nguoi, cuoi, vang) VALUES(?,?,?)", n["ma"], nay.isoformat(timespec="seconds"), _doc_mat(n["ma"], nay)[1])


# ---------- bốn phần của bàn ----------
def _phu(c: dict) -> str:
    """Một dòng nói vì sao việc này đợi người."""
    match c["kieu"]:
        case "the":
            return "Một lệnh trên máy, bấm vào để xem" if c["the"]["cong_cu"] == "Bash" else " ".join(str(v) for v in c["the"]["tham_so"].values() if isinstance(v, str | int | float))
        case "buoc":
            return next(b["ten"] for b in c["cac_buoc"] if b["trang_thai"] in ("hoi", "hong"))
        case "hong":
            return "Chưa làm được. " + c["loi"]
        case "nghi":
            return "Cần xem lại. " + " ".join(c["dieu"][:1])
        case "team":
            return c["ten_team"] + {"nghiem_thu": " đã làm xong, đợi nhận", "hoi": " có phần chưa đạt", "loi": " gặp lỗi"}[c["trang_thai"]]
        case "tu_gui":
            return "Đã Đồng ý năm lần liền. Cho tự gửi luôn không?"
        case _:
            return "Còn cần việc này không?"


def _ten_the(the: dict) -> str:
    """Thẻ gửi thì gọi tên bằng chính lá thư, để mấy thẻ cùng một ứng dụng không giống hệt nhau."""
    o = the["gui"]["o"] if the.get("gui") else []
    chu = the["tham_so"].get(o[0][0]) if len(o) > 1 and len(o[0]) == 1 else ""  # có từ hai ô chữ trở lên thì ô đầu là tiêu đề
    return bang_viec.tom_tat(chu, 90) if isinstance(chu, str) and chu.strip() else the["nhan"]


def can_bam(b: str, nguoi: str, can: list[dict]) -> dict:
    return {"so": len(can), "ds": [{"ma": (c.get("the") or {}).get("ma") or c.get("lan") or c["viec"], "ten": _ten_the(c["the"]) if c["kieu"] == "the" else c["ten"], "phu": bang_viec.tom_tat(_phu(c), 160),
                                   "den": f"tro-chuyen/{c['hoi_thoai']}/{c['the']['tin']}" if c["kieu"] == "the" else f"viec/{c['viec']}", "the": c.get("the")} for c in can[:DONG]]}


def khach_doi(b: str) -> dict:
    """Ai đợi lâu nhất đứng trước. Cuộc chỉ còn đơn chờ xác nhận thì đứng sau người đang đợi câu trả lời."""
    d = khach.danh_sach(b, loc="cho", so=500)
    ds = sorted(d["ds"], key=lambda c: (not c["cho_luc"], c["cho_luc"] or c["luc"]))[:DONG]
    return {"so": d["dem"]["cho"], "ds": [{"ma": c["ma"], "ten": c["ten"] or "Khách chưa có tên", "phu": c["cuoi"]["chu"] if c["cuoi"] else "", "tu": c["cho_luc"], "lau": c["qua_gio"], "don": c["don_cho"]} for c in ds]}


def _muc_hom_nay(b: str, nguoi: str, nay: datetime) -> tuple[list[dict], list[str]]:
    """(mục còn phải lo hôm nay kể cả quá hạn, tên các mục hôm nay đã xong)"""
    hom, d = f"{nay:%Y-%m-%d}", viec_toi.tat_ca(b, nguoi)
    viec = [m for m in d["viec"] if m["han"] and m["han"][:10] <= hom and not m.get("zero")]  # đã giao Zero thì là việc của Zero
    hen = [m for m in d["hen"] if m["han"][:10] == hom and not m["qua"]]
    quen = [m for m in d["thoi_quen"] if m["tuan"][-1]["can"]]
    ds = sorted(viec + hen, key=lambda m: (not m["qua"], m["han"][:10], m["han"][11:] or "99")) + [m for m in quen if not m["tuan"][-1]["xong"]]
    return ds, [m["ten"] for m in [*(m for m in quen if m["tuan"][-1]["xong"]), *d["lap_xong"], *(m for m in d["xong"] if m["xong_luc"][:10] == hom)]]


def _tre(m: dict, nay: datetime) -> int:
    return (nay.date() - date.fromisoformat(m["han"][:10])).days if m["han"] else 0


def ke_hom_nay(b: str, nguoi: str) -> str:
    """Phần Hôm nay của màn chào bằng lời, để câu trả lời khớp đúng với màn chào."""
    nay = theo_lich.dong_ho()
    ds, xong = _muc_hom_nay(b, nguoi, nay)
    dau = lambda m: f"quá hạn {t} ngày" if (t := _tre(m, nay)) > 0 else "thói quen, hôm nay chưa làm" if m["loai"] == "thoi_quen" else ("hẹn" if m["loai"] == "hen" else "việc") + " hôm nay" + (f" {m['han'][11:16]}" if len(m["han"]) > 10 else "")
    return f"Màn chào đã xếp sẵn lúc {nay:%H:%M}. Hôm nay còn {len(ds)}: " + ("; ".join(f"{m['ten']} ({dau(m)})" for m in ds) or "không có gì") + f". Hôm nay đã xong: {'; '.join(xong) or 'chưa có'}."


def hom_nay(b: str, nguoi: str) -> dict:
    nay = theo_lich.dong_ho()
    hom, (ds, xong) = f"{nay:%Y-%m-%d}", _muc_hom_nay(b, nguoi, nay)
    ke = kho.mot(b, "SELECT ma, ten, kieu, lan_toi luc FROM viec WHERE nguoi=? AND xoa=0 AND bat=1 AND lan_toi>? AND lan_toi<? ORDER BY lan_toi LIMIT 1", nguoi, nay.isoformat(timespec="seconds"), (nay + timedelta(days=1)).isoformat(timespec="seconds"))
    ke = ke and {"ma": ke["ma"], "ten": ke["ten"], "kieu": ke["kieu"], "gio": ke["luc"][11:16], "mai": ke["luc"][:10] > hom}
    return {"so": len(ds), "xong": len(xong), "ke": ke, "ds": [{"ma": m["ma"], "loai": m["loai"], "ten": m["ten"], "gio": (m["han"] or "")[11:16], "tre": _tre(m, nay), "qua": m["qua"], "co_ghi": m["loai"] == "hen" and bool(m.get("ghi_chu")), "chuoi": m.get("chuoi", 0)}
                                                         for m in ds[:DONG - bool(ke)]]}


def vua_lam(b: str, nguoi: str, tu: str, dang_can: set[str]) -> dict:
    """Việc Zero làm xong từ lúc đó: việc nền, việc của team, khách bot đã trả lời. Việc còn đợi người, hay chạy mà không có gì mới, thì không kể. Việc chạy nhiều lần thì kể lần cuối."""
    viec: dict[str, dict] = {}
    for c in kho.doc(b, """SELECT c.ma, c.viec, c.luc, c.tin, v.ten, t.chu, t.hoi_thoai FROM lan_chay c JOIN viec v ON v.ma=c.viec LEFT JOIN tin t ON t.ma=c.tin
            WHERE v.nguoi=? AND v.xoa=0 AND v.kieu='lam' AND c.trang_thai='xong' AND c.luc>? ORDER BY c.rowid DESC""", nguoi, tu):
        chu = bang_viec.tom_tat(c["chu"] or "")
        if c["viec"] not in viec and c["ma"] not in dang_can and not chu.startswith("Không có gì mới") and not theo_lich.chua_dong_y(b, c["ma"]):
            viec[c["viec"]] = {"ten": c["ten"], "chu": chu, "luc": c["luc"], "den": f"tro-chuyen/{c['hoi_thoai']}/{c['tin']}" if c["hoi_thoai"] else f"viec/{c['viec']}"}
    ds = [*viec.values(), *({"ten": v["ten"], "chu": bang_viec.tom_tat(v["ket"]), "luc": v["xong_luc"], "den": f"team/{v['phong']}"} for v in team.viec_cua(b, nguoi, "xong") if v["xong_luc"] > tu)]
    tra = kho.mot(b, "SELECT count(DISTINCT cuoc) n FROM kh_tin WHERE vai='bot' AND trang_thai='xong' AND luc>? AND vet ->> '$.goi' IS NULL", tu)["n"]
    return {"tu": tu, "so": len(ds), "khach": tra, "ds": sorted(ds, key=lambda x: x["luc"], reverse=True)[:5]}


@router.get("/api/ban-sang")
def ban(n: dict = Depends(ai), b: str = Depends(bo)):
    nay = _nay()
    vang = _doc_mat(n["ma"], nay)[1]
    can = bang_viec._can(b, n["ma"], kho.doc(b, bang_viec._GAN, n["ma"]))
    vua = vua_lam(b, n["ma"], vang or (nay - LAN_DAU).isoformat(timespec="seconds"), {c["lan"] for c in can if c.get("lan")})
    return {"can": can_bam(b, n["ma"], can), "khach": khach_doi(b), "hom": hom_nay(b, n["ma"]), "vua": vua, "sau": doc_thu.de_sau(b, n["ma"])}
