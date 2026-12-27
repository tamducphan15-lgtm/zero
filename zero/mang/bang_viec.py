"""Một trang cho mọi thứ chạy phía sau: cần người, đang chạy, sắp tới, gợi ý, đã xong. Kèm công tắc "Zero tự làm việc nền" của từng bộ não.

Sổ gốc vẫn là `viec`, `lan_chay`, `the`, `qt_buoc`; ở đây chỉ giữ thêm công tắc, gợi ý, và vì sao một lần chạy bắt đầu."""
import json
import re
from collections import defaultdict, deque
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends

from .. import bao, cau_lich, hoi_thoai, kho, luot, nhat_ky, telegram, theo_lich, viec_dai
from ..duong import ai, bo, can, tuy
from ..loi import Loi
from . import chu_dong, cong_su, quy_trinh, team, ung_dung_hong

BANG = ["""
    CREATE TABLE bv_dat(ten TEXT PRIMARY KEY, gia TEXT NOT NULL);
    CREATE TABLE bv_lan(lan TEXT PRIMARY KEY, vi_sao TEXT NOT NULL DEFAULT '', xem INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE goi_y(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, ten TEXT NOT NULL, loi_giao TEXT NOT NULL, vi_sao TEXT NOT NULL, nguon TEXT NOT NULL, chuyen_gia TEXT NOT NULL DEFAULT '',
        khoa TEXT NOT NULL, viec TEXT NOT NULL DEFAULT '', tu_viec TEXT NOT NULL DEFAULT '', lich TEXT NOT NULL DEFAULT '', trang_thai TEXT NOT NULL DEFAULT 'cho', luc TEXT NOT NULL, quyet_luc TEXT NOT NULL DEFAULT '');
    CREATE INDEX goi_y_theo_nguoi ON goi_y(nguoi, khoa);
    """]
# bv_lan.vi_sao: người bấm hay gợi ý được nhận, trống là theo lịch hoặc sự kiện. bv_lan.xem: người đã xem rồi, không đưa lên "Cần anh chị" nữa.
# goi_y.trang_thai: cho | nhan | khong. khoa: dấu của chuyện, đã bấm Không thì không nêu lại. viec: việc đang có mà gợi ý này chạy khi được nhận, trống là đặt việc mới theo `lich`. tu_viec: việc theo dõi đã nêu gợi ý này.
CHE_DO = {"tat": "Tắt", "quan_sat": "Chỉ xem", "chay": "Tự làm"}
GUI_NHIEU, GUI_TRONG = 10, 600  # một việc gửi hay đổi thứ ở ngoài quá chừng này lần trong chừng này giây thì dừng lại hỏi (câu 307)
NHIEU_DONG = 30
router = APIRouter()


# ---------- công tắc Zero tự làm việc nền ----------
def che_do(bo_nao: str) -> str:
    r = kho.mot(bo_nao, "SELECT gia FROM bv_dat WHERE ten='che_do'")
    return r["gia"] if r else "chay"


def dang_tat(bo_nao: str) -> bool:
    return che_do(bo_nao) == "tat"


def chi_goi_y(bo_nao: str, v: dict) -> bool:
    """Đang Chỉ xem thì việc tới giờ hay có sự kiện chỉ thành gợi ý. Việc chỉ đọc vẫn chạy, việc người vừa bảo làm ngay cũng vậy."""
    return che_do(bo_nao) == "quan_sat" and v["quyen"] != "doc" and json.loads(v["lich"])["kieu"] != "lam_ngay"


def loi_cong_tac(bo_nao: str, v: dict) -> str:
    """Câu Zero phải nói khi vừa nhận một việc mà công tắc không cho chạy. Trống là chạy bình thường."""
    if v["kieu"] != "lam":
        return ""
    if dang_tat(bo_nao):
        return " Việc này CHƯA chạy và sẽ nằm đợi, vì công tắc \"Zero tự làm việc nền\" của bộ não này đang Tắt. Nói rõ điều đó, và chỉ chỗ bật lại ở đầu [trang Việc](#/viec)."
    if chi_goi_y(bo_nao, v):
        return " Công tắc \"Zero tự làm việc nền\" đang ở Chỉ xem, nên tới giờ việc này chỉ thành một gợi ý để bấm chứ không tự làm. Nói rõ điều đó."
    return ""


def goi_y_thay_vi_chay(bo_nao: str, v: dict, lan: str) -> None:
    sk = kho.mot(bo_nao, "SELECT su_kien FROM lan_chay WHERE ma=?", lan)["su_kien"]
    if not kho.mot(bo_nao, "SELECT 1 FROM goi_y WHERE viec=? AND trang_thai='cho'", v["ma"]):
        goi_y(bo_nao, v["nguoi"], v["ten"], v["loi_giao"], f"Có chuyện mới: {sk[:300]}" if sk else "Việc này tới giờ nhưng công tắc đang ở Chỉ xem.", "Việc đã đặt", v["chuyen_gia"], lan, v["ma"])
    ghi_vi_sao(bo_nao, lan, "Đang Chỉ xem nên chỉ gợi ý, chưa làm")
    kho.sua(bo_nao, "lan_chay", lan, trang_thai="xong")


def ghi_vi_sao(bo_nao: str, lan: str, vi_sao: str) -> None:
    kho.ghi(bo_nao, "INSERT INTO bv_lan(lan, vi_sao) VALUES(?,?) ON CONFLICT(lan) DO UPDATE SET vi_sao=excluded.vi_sao", lan, vi_sao)


# ---------- gửi dồn dập ----------
_gui: dict[str, deque] = defaultdict(deque)


def don_dap(l: "luot.Luot") -> bool:
    """Ghi một lần sắp gửi, sắp đổi thứ ở ngoài mà không ai bấm. Trả về việc này có vừa quá mức không. Người đã bấm Đồng ý cho nhiều thì lượt này thôi đếm."""
    goc = l.goc
    if getattr(goc, "cho_gui_nhieu", False):
        return False
    dem = _gui[(goc.lan and theo_lich.cua_lan(l.bo_nao, goc.lan)["ma"]) or goc.ma]
    nay = theo_lich.dong_ho().timestamp()
    while dem and nay - dem[0] > GUI_TRONG:
        dem.popleft()
    if len(dem) >= GUI_NHIEU:
        return True
    dem.append(nay)
    return False


# ---------- gợi ý ----------
def goi_y(bo_nao: str, nguoi_: str, ten: str, loi_giao: str, vi_sao: str, nguon: str, chuyen_gia: str = "", khoa: str = "", viec: str = "", lich: dict | None = None, tu_viec: str = "") -> str:
    """Thêm một việc nên làm vào bảng gợi ý, người bấm mới chạy. `vi_sao` là bằng chứng đã thấy, `nguon` là thấy ở đâu, `khoa` là dấu của chuyện này (mã đơn, tên khách kèm ngày...).
    Trả về mã gợi ý, trống là chuyện này đã nêu rồi."""
    ten, loi_giao = ten.strip()[:120], loi_giao.strip()
    if not ten or not loi_giao or not vi_sao.strip():
        raise Loi("Gợi ý cần có tên việc, lời giao và lý do.")
    khoa = kho.bo_dau(khoa or ten).strip()[:200]
    if kho.mot(bo_nao, "SELECT 1 FROM goi_y WHERE nguoi=? AND khoa=?", nguoi_, khoa):
        return ""
    kho.them(bo_nao, "goi_y", ma=(ma := kho.ma_moi()), nguoi=nguoi_, ten=ten, loi_giao=loi_giao, vi_sao=vi_sao.strip()[:2000], nguon=nguon.strip()[:300], chuyen_gia=chuyen_gia, khoa=khoa, viec=viec, tu_viec=tu_viec,
             lich=json.dumps(lich) if lich else "", luc=kho.bay_gio())
    bao.gui(bo_nao, nguoi_, "ket_qua", f"Gợi ý: {ten}", vi_sao.strip()[:300], viec=viec or ma)
    return ma


async def quyet_goi_y(bo_nao: str, nguoi_: str, ma: str, nhan: bool, loi_giao: str = "") -> str:
    """Trả về mã việc vừa chạy, trống khi bấm Không hay khi một team nhận việc."""
    g = kho.mot(bo_nao, "SELECT * FROM goi_y WHERE ma=? AND nguoi=?", ma, nguoi_)
    if not g:
        raise Loi("Không có gợi ý này.", ma=404)
    if nhan and g["viec"] and dang_tat(bo_nao):
        raise Loi(*TAT)
    if not kho.ghi(bo_nao, "UPDATE goi_y SET trang_thai=?, quyet_luc=? WHERE ma=? AND trang_thai='cho'", "nhan" if nhan else "khong", kho.bay_gio(), ma):
        raise Loi("Gợi ý này đã quyết rồi.", ma=409)
    nhat_ky.ghi(bo_nao, "Nhận gợi ý" if nhan else "Bỏ gợi ý", g["ten"])
    if not nhan:
        return ""
    try:
        if phong := (g["tu_viec"] and kho.mot(bo_nao, "SELECT phong FROM muc_tieu WHERE viec=?", g["tu_viec"]) or {}).get("phong"):
            team.giao_viec(bo_nao, nguoi_, phong, f"{loi_giao.strip() or g['loi_giao']}\n\nVì sao có việc này: {g['vi_sao']}")
            return ""
        if g["viec"]:
            await theo_lich.chay_ngay(bo_nao, nguoi_, g["viec"], "Nhận gợi ý: " + g["vi_sao"][:200])
            return g["viec"]
        return theo_lich.dat(bo_nao, nguoi_, ten=g["ten"], loi_giao=loi_giao.strip() or g["loi_giao"], chuyen_gia=g["chuyen_gia"], lich=json.loads(g["lich"] or '{"kieu": "lam_ngay"}'))["ma"]
    except Loi:
        kho.sua(bo_nao, "goi_y", ma, trang_thai="cho")
        raise


TAT = ("Công tắc \"Zero tự làm việc nền\" đang Tắt nên việc chưa chạy.", "Bật lại ở trang Việc rồi bấm lần nữa.", 409)


# ---------- làm lại đúng chỗ chưa đạt ----------
LAM_LAI = """\
[Việc nền "{ten}": lần trước còn chỗ chưa đạt. Chỉ làm lại các chỗ ghi ở cuối, phần đã đúng giữ nguyên, thứ đã gửi hay đã ghi xong thì không làm lần nữa. Trả lời bằng trọn kết quả sau khi sửa.]

# Việc đã giao
{giao}

{phieu}

# Chỗ phải làm lại
{cho}"""


async def lam_lai(bo_nao: str, n: dict, lan: str, cho: list[str]) -> None:
    c = _lan(bo_nao, n["ma"], lan)
    v, t = theo_lich.cua_lan(bo_nao, lan), kho.mot(bo_nao, "SELECT * FROM tin WHERE ma=?", c["tin"])
    if not cho or not t or v["quy_trinh"]:
        raise Loi("Chưa chọn chỗ nào để làm lại.")
    if not kho.ghi(bo_nao, "UPDATE lan_chay SET trang_thai='dang' WHERE ma=? AND trang_thai IN ('xong', 'hong', 'dung')", lan):
        raise Loi("Việc này đang chạy rồi.", ma=409)
    theo_lich.ve_bam_tay(bo_nao, lan)
    sua = "\n".join(f"- {x.strip()}" for x in cho)
    await luot.chay_viec(bo_nao, n, t["hoi_thoai"], f"Làm lại các chỗ chưa đạt:\n{sua}", LAM_LAI.format(ten=v["ten"], giao=v["loi_giao"], phieu=luot.phieu(hoi_thoai.tin_ra(bo_nao, t)[0], "Kết quả lần trước"), cho=sua),
                         lan, {"hen": c["luc"], "tre": False})


# ---------- cho trang xem ----------
NGAN, DONG, DAI_DONG = 400, 6, 110  # kết quả ngắn hơn chừng này chữ cái thì hiện trọn, giữ xuống dòng. Dài hơn mà chỉ vài dòng, như bản tin sáng, thì dòng nào cũng còn mặt, mỗi dòng tối đa chừng này chữ cái


def _cat(chu: str, tran: int) -> str:
    """Cắt ở hết câu gần cuối, không có thì hết từ, kèm dấu ba chấm."""
    if len(chu) <= tran:
        return chu
    cau = [m.end() for m in re.finditer(r"[^\d\s][.!?](?=\s)", chu[:tran + 1])]
    return chu[:cau[-1]] if cau and cau[-1] >= tran * 0.4 else chu[:tran].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def tom_tat(chu: str, tran: int = 180) -> str:
    """Kết quả cho thẻ việc và chuông: bỏ bảng, khối mã, dấu định dạng. Ngắn thì đủ mọi dòng, khỏi phải bấm mới đọc hết. Dài thì vài câu đầu, cắt ở hết câu hay hết từ, có dấu ba chấm."""
    chu = re.sub(r"^\s*(```|~~~).*?(?:^\s*\1.*?$|\Z)", "", chu, flags=re.S | re.M)
    chu = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", chu)
    doan = [re.sub(r"[*`]+|^\s*(?:#+|>|[-+])\s+", "", d).strip() for d in chu.splitlines() if not re.match(r"\s*\|", d) and re.search(r"\w", d)]
    dong = [re.sub(r"\s+", " ", d) for d in doan]
    if len(ca := "\n".join(dong)) <= NGAN:
        return ca
    if 1 < len(dong) <= DONG:
        return "\n".join(_cat(d, DAI_DONG) for d in dong)
    return _cat(" ".join(dong), tran)


def _lan(bo_nao: str, nguoi_: str, lan: str) -> dict:
    c = kho.mot(bo_nao, "SELECT c.* FROM lan_chay c JOIN viec v ON v.ma=c.viec WHERE c.ma=? AND v.nguoi=?", lan, nguoi_)
    if not c:
        raise Loi("Không có lần chạy này.", ma=404)
    return c


_GAN = """SELECT c.*, v.ten, v.loi_giao, v.quy_trinh, v.kieu, v.chuyen_gia, ifnull(x.xem, 0) xem, t.chu, t.kiem, t.hoi_thoai ht FROM viec v JOIN lan_chay c ON c.rowid=(SELECT max(rowid) FROM lan_chay WHERE viec=v.ma)
    LEFT JOIN bv_lan x ON x.lan=c.ma LEFT JOIN tin t ON t.ma=c.tin WHERE v.nguoi=? AND v.xoa=0 AND v.kieu='lam' ORDER BY c.rowid DESC"""


def _can(bo_nao: str, nguoi_: str, gan: list[dict]) -> list[dict]:
    """Mọi thứ đang đợi người này, việc gấp nhất đứng trước: thẻ, bước chờ duyệt, việc hỏng, kết quả máy kiểm còn ngờ, hỏi cho tự gửi, ứng dụng hỏng mà việc sắp cần, việc của team."""
    ra = [{"kieu": "the", "viec": t["lan"] and theo_lich.cua_lan(bo_nao, t["lan"])["ma"] or "", "ten": (t["lan"] and theo_lich.cua_lan(bo_nao, t["lan"])["ten"]) or t["ten_ht"] or "Trò chuyện", "hoi_thoai": t["hoi_thoai"], "the": hoi_thoai.the_ra(t, bo_nao)}
          for t in kho.doc(bo_nao, """SELECT t.*, h.ten ten_ht FROM the t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE h.nguoi=? AND (t.trang_thai='cho' OR t.trang_thai='cho_muon' AND t.luc>=?)
              ORDER BY t.rowid""", nguoi_, luot.moc_the())]
    for c in gan:
        o = {"lan": c["ma"], "viec": c["viec"], "ten": c["ten"], "luc": c["luc"], "hoi_thoai": c["ht"] or "", "tin": c["tin"], "chu": tom_tat(c["chu"] or "")}
        if c["trang_thai"] == "cho_nguoi":
            buoc = quy_trinh.cac_buoc(bo_nao, c["ma"])
            if any(b["trang_thai"] in ("hoi", "hong") and not b["loi"].startswith(quy_trinh.DOI_THE) for b in buoc):
                ra.append({"kieu": "buoc", **o, "cac_buoc": buoc, "doc": quy_trinh.can_doc(bo_nao, c["ma"])})
        elif c["trang_thai"] == "hong" and not c["xem"]:
            ra.append({"kieu": "hong", **o, "loi": c["loi"] or "", "loi_giao": c["loi_giao"]})
        elif c["trang_thai"] == "xong" and not c["xem"] and not c["quy_trinh"] and c["kiem"] and (k := json.loads(c["kiem"]))["ket_qua"] == "con_nghi":
            ra.append({"kieu": "nghi", **o, "chu": c["chu"][:20_000], "dieu": [d if isinstance(d, str) else d.get("chi_tiet") or "" for d in k["dieu"]]})
    return ra + [{"kieu": "tu_gui", "viec": v["ma"], "ten": v["ten"]} for v in kho.doc(bo_nao, "SELECT * FROM viec WHERE nguoi=? AND xoa=0 AND kieu='lam'", nguoi_) if theo_lich.hoi_tu_chay(v)] + ung_dung_hong.can_ra(bo_nao, nguoi_) + chu_dong.can_ra(bo_nao, nguoi_) + [{"kieu": "team", "viec": v["ma"], **v} for v in team.viec_cua(bo_nao, nguoi_, *team.DUNG_LAI)]


def _sao(bo_nao: str, c: dict) -> str:
    """Trạng thái cho người đọc: lượt hết êm mà thẻ hỏi không được Đồng ý thì là chưa làm, không phải đã xong."""
    return "chua_lam" if c["trang_thai"] == "xong" and theo_lich.chua_dong_y(bo_nao, c["ma"]) else c["trang_thai"]


def _vi_sao(bo_nao: str, c: dict, v: dict) -> str:
    x = kho.mot(bo_nao, "SELECT vi_sao FROM bv_lan WHERE lan=?", c["ma"])
    if x and x["vi_sao"]:
        return x["vi_sao"]
    if c["su_kien"]:
        return "Vì có sự kiện: " + theo_lich.tron(re.sub(r"^\(mã \w+\) ", "", c["su_kien"]))[:200]
    return theo_lich.lich.bang_loi(json.loads(v["lich"])) + (", chạy trễ" if c["tre"] else "")


@router.get("/api/bang-viec")
def bang(n: dict = Depends(ai), b: str = Depends(bo)):
    gan = kho.doc(b, _GAN, n["ma"])
    can_ = _can(b, n["ma"], gan)
    o_can, viec = {x.get("lan") for x in can_}, theo_lich.danh_sach(b, n["ma"])
    gon, nguon = {c["viec"]: tom_tat(c["chu"] or "") for c in gan}, {h["viec"]: h for h in kho.doc(b, "SELECT ma, ten, dich ->> '$.viec' viec FROM sk_nguon WHERE nguoi=? AND xoa=0", n["ma"])}
    for v in viec:
        if v["gan_nhat"] and v["kieu"] == "lam":
            v["gan_nhat"]["chu"] = gon.get(v["ma"], "")
        v["nguon"] = nguon.get(v["ma"])  # nguồn sự kiện gọi việc này chạy
    doi_the = {x["viec"] for x in can_ if x["kieu"] == "the"}
    xong = [{"lan": c["ma"], "viec": c["viec"], "ten": c["ten"], "luc": c["luc"], "trang_thai": _sao(b, c), "chu": tom_tat(c["chu"] or "") or c["loi"] or ""}
            for c in gan if c["trang_thai"] in ("xong", "hong", "dung") and c["ma"] not in o_can and c["viec"] not in doi_the][:NHIEU_DONG]
    xong += [{"lan": v["ma"], "viec": v["ma"], "ten": v["ten"], "luc": v["xong_luc"], "trang_thai": "xong", "chu": tom_tat(v["ket"]), "phong": v["phong"], "ten_team": v["ten_team"]} for v in team.viec_cua(b, n["ma"], "xong")[:NHIEU_DONG]]
    return {"che_do": che_do(b), "doi_duoc": quy_trinh.quan_ly(b, n), "co_telegram": bool(telegram.chat_cua(b, n["ma"])), "can": can_, "viec": viec, "team": team.viec_cua(b, n["ma"], *team.DANG),
            "dai": [{**viec_dai._xem(b, d), "hoi_thoai": d["hoi_thoai"], "tin": d["tin"]} for d in kho.doc(b, "SELECT * FROM viec_dai WHERE nguoi=? AND trang_thai='dang' ORDER BY rowid DESC", n["ma"])],
            "goi_y": [{**{k: g[k] for k in ("ma", "ten", "loi_giao", "vi_sao", "nguon", "viec", "luc")}, "nguoi_lam": cong_su.ten(b, g["chuyen_gia"]) or "Zero",
                       "lich_chu": theo_lich.lich.bang_loi(json.loads(g["lich"])) if g["lich"] else ""} for g in kho.doc(b, "SELECT * FROM goi_y WHERE nguoi=? AND trang_thai='cho' ORDER BY rowid DESC LIMIT 20", n["ma"])],
            "xong": sorted(xong, key=lambda x: x["luc"], reverse=True)[:NHIEU_DONG]}


@router.get("/api/bang-viec/dem")
def dem(n: dict = Depends(ai), b: str = Depends(bo)):
    """Dòng trạng thái ở thanh trên: mấy việc đang chạy ngầm, mấy việc cần người, lịch gần nhất trong một ngày tới."""
    nay = theo_lich.dong_ho()
    toi = kho.mot(b, "SELECT ma, ten, lan_toi FROM viec WHERE nguoi=? AND xoa=0 AND bat=1 AND lan_toi>? AND lan_toi<? ORDER BY lan_toi LIMIT 1",
                  n["ma"], nay.isoformat(timespec="seconds"), (nay + timedelta(days=1)).isoformat(timespec="seconds"))
    chay = kho.mot(b, "SELECT count(*) n FROM lan_chay c JOIN viec v ON v.ma=c.viec WHERE v.nguoi=? AND v.xoa=0 AND c.trang_thai='dang' AND NOT EXISTS(SELECT 1 FROM the t WHERE t.lan=c.ma AND t.trang_thai='cho')", n["ma"])["n"]  # đang đợi bấm thẻ thì đếm ở "cần anh chị"
    if not dang_tat(b):  # vừa bấm làm ngay, chưa tới nhịp ngó đồng hồ, và việc team đang làm
        chay += kho.mot(b, "SELECT count(*) n FROM viec WHERE nguoi=? AND xoa=0 AND bat=1 AND lich ->> '$.kieu'='lam_ngay' AND lan_toi<=?", n["ma"], nay.isoformat(timespec="seconds"))["n"] + len(team.viec_cua(b, n["ma"], *team.DANG))
    return {"chay": chay + kho.mot(b, "SELECT count(*) n FROM viec_dai WHERE nguoi=? AND trang_thai='dang'", n["ma"])["n"], "can": len(_can(b, n["ma"], kho.doc(b, _GAN, n["ma"]))),
            "toi": toi and {"ten": toi["ten"], "con": round((datetime.fromisoformat(toi["lan_toi"]) - nay).total_seconds())}}


@router.get("/api/bang-viec/viec/{ma}")
def cac_lan(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Mười lần chạy gần nhất của một việc: vì sao chạy, các bước, kết quả."""
    v, ra = theo_lich._lay(b, n["ma"], ma), []
    for c in kho.doc(b, "SELECT * FROM lan_chay WHERE viec=? ORDER BY rowid DESC LIMIT 10", ma):
        t = kho.mot(b, "SELECT * FROM tin WHERE ma=?", c["tin"]) if c["tin"] else None
        ra.append({"lan": c["ma"], "luc": c["luc"], "trang_thai": _sao(b, c), "loi": c["loi"] or "", "vi_sao": _vi_sao(b, c, v), "cac_buoc": quy_trinh.cac_buoc(b, c["ma"]) if v["quy_trinh"] else [],
                   "buoc": [{"nhan": x["nhan"], "xong": x["trang_thai"] == "xong"} for x in json.loads(t["cac_buoc"])][-30:] if t and not v["quy_trinh"] else [],
                   "chu": t["chu"] if t else "", "tep": tep_ghi(b, t) if t else [], "ms": t and t["ms"], "hoi_thoai": t["hoi_thoai"] if t else "", "tin": c["tin"]})
    return ra


def tep_ghi(bo_nao: str, t: dict) -> list[str]:
    """Các tệp trong bộ não mà lần chạy này đã ghi và nay còn đó."""
    goc, ra = kho.thu_muc_tep(bo_nao).resolve(), {}
    for x in json.loads(t["cac_buoc"]):
        if x["trang_thai"] == "xong" and x["ten"] in ("Write", "Edit", "NotebookEdit", "mcp__zero__ghi_bang", "mcp__zero__ghi_van_ban"):
            tep = kho.that(goc / str(x["tham_so"].get("file_path") or x["tham_so"].get("notebook_path") or x["tham_so"].get("tep") or ""))
            if tep.is_file() and tep.is_relative_to(goc):
                ra[tep.relative_to(goc).as_posix()] = 1
        elif x["ten"] == "Bash" and x["trang_thai"] == "xong":  # lệnh máy không khai tệp nào: lấy tệp được gọi tên và đổi đúng lúc lượt này chạy
            tu = datetime.fromisoformat(t["luc"]).timestamp()
            for ten in re.findall(r"[^\s\"'<>;|&()]+\.\w{1,5}\b", str(x["tham_so"].get("command", "")))[:20]:
                tep = kho.that(goc / ten)
                if tep.is_relative_to(goc) and tep.is_file() and tu <= tep.stat().st_mtime <= tu + (t["ms"] or 0) / 1000 + 2:
                    ra[tep.relative_to(goc).as_posix()] = 1
    for x in json.loads(t["vet"] or "{}").get("mang", {}).get("tep") or []:
        if (goc / x["duong"]).is_file():
            ra[x["duong"]] = 1
    return list(ra)


async def truoc_giao(l) -> None:
    """Câu trả lời vừa đặt việc thì kèm thẻ nhỏ của việc đó, để sửa giờ hay tắt ngay tại chỗ."""
    if not l.nen and l.hoi and (ds := [v["ma"] for v in kho.doc(l.bo_nao, "SELECT ma FROM viec WHERE nguoi=? AND noi_dat=? AND noi_dat<>'' AND xoa=0 AND luc>=? ORDER BY rowid", l.nguoi["ma"], l.hoi_thoai, l.hoi["luc"])]):
        l.ke("viec", ds)


@router.post("/api/bang-viec/doc-cau")
def _doc_cau(cau: str = can()):
    """Câu đang gõ ở ô giao việc có hẹn giờ không: trang hỏi để đổi nút và điền sẵn biểu mẫu. Có nhắc tới giờ mà không chắc là hẹn thì chỉ trả `co_gio`, trang mách nút Đặt theo giờ."""
    return cau_lich.doc(cau[:4000], theo_lich.dong_ho()) or ({"co_gio": True} if cau_lich.co_gio(cau[:4000]) else None)


@router.put("/api/bang-viec/che-do")
async def doi_che_do(che: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    if che not in CHE_DO:
        raise Loi("Công tắc chỉ có Tắt, Chỉ xem hoặc Tự làm.")
    if not quy_trinh.quan_ly(b, n):
        raise Loi("Chỉ Quản lý của bộ não này đổi được công tắc.", ma=403)
    kho.ghi(b, "INSERT INTO bv_dat(ten, gia) VALUES('che_do', ?) ON CONFLICT(ten) DO UPDATE SET gia=excluded.gia", che)
    nhat_ky.ghi(b, "Đổi công tắc việc nền", CHE_DO[che])
    if che != "tat":
        team.chay_het(b)  # việc của team nằm đợi thì làm tiếp
    return {"che_do": che}


@router.post("/api/bang-viec/lan/{lan}/xem")
def xem_lan(lan: str, bo_dau: bool | None = tuy(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Dùng kết quả, hay bỏ qua lần hỏng: cất khỏi phần Cần anh chị. `bo_dau`: Hoàn tác, đưa lại lên đó."""
    _lan(b, n["ma"], lan)
    kho.ghi(b, "INSERT INTO bv_lan(lan, xem) VALUES(?,?) ON CONFLICT(lan) DO UPDATE SET xem=excluded.xem", lan, int(not bo_dau))
    return {}


@router.post("/api/bang-viec/lan/{lan}/lam-lai")
async def lam_lai_lan(lan: str, cho: list = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    await lam_lai(b, n, lan, [str(x) for x in cho if str(x).strip()])
    return {}


@router.post("/api/goi-y/{ma}")
async def bam_goi_y(ma: str, nhan: bool = can(), loi_giao: str = tuy(), n: dict = Depends(ai), b: str = Depends(bo)):
    return {"viec": await quyet_goi_y(b, n["ma"], ma, nhan, loi_giao or "")}


@router.post("/api/goi-y/{ma}/lay-lai")
def lay_lai_goi_y(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    if not kho.ghi(b, "UPDATE goi_y SET trang_thai='cho' WHERE ma=? AND nguoi=? AND trang_thai='khong'", ma, n["ma"]):
        raise Loi("Không có gợi ý này.", ma=404)
    return {}


def loi_dan(bo_nao: str, nguoi_: dict) -> str:
    """Chỉ nói khi công tắc không ở Tự làm, để Zero không hứa thứ sẽ không chạy."""
    return {"tat": "\n## Công tắc \"Zero tự làm việc nền\" đang Tắt\nViệc nền, việc theo lịch, việc theo sự kiện đều nằm đợi, trừ lời nhắc. Nhận việc loại đó thì nói rõ là chưa chạy và vì sao.\n",
            "quan_sat": "\n## Công tắc \"Zero tự làm việc nền\" đang ở Chỉ xem\nViệc tới giờ hay có sự kiện chỉ thành gợi ý để bấm, trừ lời nhắc và việc chỉ đọc. Nhận việc loại đó thì nói rõ.\n"}.get(che_do(bo_nao), "")
