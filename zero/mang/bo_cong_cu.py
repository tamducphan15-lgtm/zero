"""Rà bộ công cụ: mỗi câu Zero phải đọc bao nhiêu chữ, công cụ nào trùng nhau, mô tả nào mơ hồ, cái nào ba tháng không ai dùng. Mỗi dòng có nút làm ngay, giấu thì hiện lại được."""
import json
from datetime import datetime, timedelta
from itertools import combinations

from fastapi import APIRouter, Body, Depends

from .. import dong_co, hoc, ket_noi, kho, mang, mcp_zero, quyen
from ..cong_ung_dung import GOP
from ..duong import bo, can, chi_chu
from ..loi import Loi
from ..loi_dan import dung as dung_loi_dan
from . import ky_nang as kn

BANG = ["ALTER TABLE cong_cu ADD COLUMN giau INTEGER NOT NULL DEFAULT 0; ALTER TABLE cong_cu ADD COLUMN mo_ta_rieng TEXT NOT NULL DEFAULT ''"]
router = APIRouter(dependencies=[Depends(chi_chu)])
LAU, NGAN_QUA, TOI_DA = timedelta(days=90), 25, 12
KHUON_MO_TA = {"type": "object", "required": ["mo_ta"], "properties": {"mo_ta": {"type": "string"}}}
LOI_MO_TA = """\
Viết lại mô tả một công cụ để trợ lý gọi đúng lúc. Hai câu, dưới 300 chữ cái: công cụ làm gì và trả về gì; rồi "Dùng khi ... Không dùng khi ...".
Chỉ nói điều chắc chắn suy ra được từ tên, mô tả cũ và khuôn tham số. Không đoán thêm khả năng. Viết tiếng Việt, giữ nguyên tên tham số."""


def _tool_dai(t) -> int:
    return len(t.name) + len(t.description or "") + len(json.dumps(t.inputSchema, ensure_ascii=False))


def da_goi(bo_nao: str) -> dict[tuple[str, str], int]:
    """Số lần gọi từng công cụ của ứng dụng trong ba tháng, đọc từ vết các câu trả lời."""
    ra: dict[tuple[str, str], int] = {}
    for t in kho.doc(bo_nao, "SELECT cac_buoc FROM tin WHERE vai='zero' AND luc>? AND instr(cac_buoc, 'mcp__')", (datetime.now().astimezone() - LAU).isoformat()):
        for b in json.loads(t["cac_buoc"]):
            ten, _ = ket_noi.mo_goi(b["ten"], b.get("tham_so") or {})
            if ten.startswith("mcp__") and ten.count("__") >= 2 and not ten.startswith("mcp__zero__"):
                _, slug, cc = ten.split("__", 2)
                ra[slug, cc] = ra.get((slug, cc), 0) + 1
    return ra


def _mo_ho(ten: str, mo_ta: str) -> bool:
    """Mô tả trống, cụt lủn, hay chỉ lặp lại tên."""
    return len(mo_ta.strip()) < NGAN_QUA or not hoc.tu_chinh(mo_ta) - set(quyen.tach_tu(ten).split())


def _giong(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0


def ra_soat(bo_nao: str, n: dict) -> dict:
    lau, dem = (datetime.now().astimezone() - LAU).isoformat(), da_goi(bo_nao)
    gop, dong, chu_ud, tui = ket_noi.cac_app_gop(bo_nao), [], [], []
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 AND trang_thai='tot' ORDER BY rowid"):
        slug, ds = ket_noi.slug_cua(h["ten"]), ket_noi.cong_cu_da_luu(bo_nao, h["ma"])
        chu_ud.append({"ten": h["ten"], "chu": sum(map(_tool_dai, GOP if h["ma"] in gop else ds)), "so": len(ds), "gop": h["ma"] in gop})
        dung = {t.name: dem.get((slug, ket_noi.lam_sach(t.name)), 0) for t in ds}
        if h["luc"] < lau and (h["goi_luc"] or "") < lau:
            dong.append({"loai": "lau", "chu": f"Ứng dụng {h['ten']} có {len(ds)} công cụ, ba tháng qua không dùng lần nào.", "ung_dung": h["ma"], "nut": "tat"})
            continue
        chua = [t for t, so in dung.items() if not so]
        if h["luc"] < lau and h["ma"] not in gop and len(ds) > ket_noi.IT and len(chua) >= len(ds) / 2:
            dong.append({"loai": "lau", "chu": f"Ứng dụng {h['ten']} có {len(ds)} công cụ, ba tháng qua chỉ dùng {len(ds) - len(chua)}.", "ung_dung": h["ma"], "ten": chua, "nut": "giau"})
        for t in ds:
            if _mo_ho(t.name, t.description or ""):
                dong.append({"loai": "mo_ho", "chu": f"{h['ten']}, công cụ {t.name}: mô tả {'trống' if not (t.description or '').strip() else 'quá sơ sài (' + t.description.strip()[:60] + ')'} nên Zero dễ gọi nhầm.", "ung_dung": h["ma"], "ten": [t.name], "nut": "mo_ta"})
            tui.append((h, t, set(quyen.tach_tu(t.name).split()), hoc.tu_chinh(t.description or ""), dung[t.name]))
    trung = []
    for (h1, t1, a1, b1, d1), (h2, t2, a2, b2, d2) in combinations(tui, 2):
        if h1["ma"] == h2["ma"] or (h1["dich_vu"] or h1["dia_chi"]) == (h2["dich_vu"] or h2["dia_chi"]) or not a1 & a2:  # hai tài khoản của cùng một dịch vụ là cố ý
            continue
        if (g := _giong(a1, a2) * 0.5 + _giong(b1, b2) * 0.5) >= 0.6:
            it, nhieu = ((h1, t1, d1), (h2, t2, d2)) if d1 < d2 else ((h2, t2, d2), (h1, t1, d1))
            trung.append((g, {"loai": "trung", "chu": f"{it[0]['ten']}: {it[1].name} (dùng {it[2]} lần) làm gần giống {nhieu[0]['ten']}: {nhieu[1].name} (dùng {nhieu[2]} lần).", "ung_dung": it[0]["ma"], "ten": [it[1].name], "ten_nut": it[0]["ten"], "nut": "giau"}))
    dong += [d for _, d in sorted(trung, key=lambda x: -x[0])]
    dung, ky = kn.da_dung(bo_nao), kn._dang_bat(bo_nao, n)
    luc = {k["ma"]: k["luc"] for k in kn.cac(bo_nao)}
    for k in ky:
        if luc[k["ma"]] < lau and (dung.get(k["ma"], {}).get("gan_nhat") or "") < lau:
            dong.append({"loai": "lau", "chu": f"Kỹ năng {k['ten']}: ba tháng qua chưa mở lần nào.", "ky_nang": k["ma"], "nut": "tat"})
        if _mo_ho(k["ten"], k["khi_nao"]):
            dong.append({"loai": "mo_ho", "chu": f"Kỹ năng {k['ten']}: câu \"khi nào dùng\" quá sơ sài nên Zero khó biết lúc nào mở.", "ky_nang": k["ma"], "nut": "sua"})
    tu = [(k, hoc.tu_chinh(f"{k['ten']} {k['khi_nao']}")) for k in ky]
    for (a, x), (b, y) in combinations(tu, 2):
        if _giong(x, y) >= 0.55:
            it, nhieu = sorted((a, b), key=lambda k: dung.get(k["ma"], {}).get("so", 0))
            dong.append({"loai": "trung", "chu": f"Kỹ năng {it['ten']} và {nhieu['ten']} dùng cho việc gần như nhau, Zero dễ mở nhầm.", "ky_nang": it["ma"], "ten_nut": it["ten"], "nut": "tat"})
    zero = [*mcp_zero.CONG_CU, *mang.cong_cu_cho(n["la_chu"])]
    phan_ky = len(kn.loi_dan(bo_nao, n))
    chu = [{"ten": "Lời dẫn chung, bài học, điều đã nhớ", "chu": len(dung_loi_dan(bo_nao, n)[0]) - phan_ky}, {"ten": f"Danh sách kỹ năng ({len(ky)})", "chu": phan_ky},
           {"ten": f"Công cụ của Zero ({len(zero)})", "chu": sum(map(_tool_dai, zero))}, *({"ten": f"{u['ten']} ({u['so']} công cụ{', đã gộp' if u['gop'] else ''})", "chu": u["chu"]} for u in sorted(chu_ud, key=lambda u: -u["chu"]))]
    thu = {"lau": 0, "trung": 1, "mo_ho": 2}
    dong.sort(key=lambda d: thu[d["loai"]])
    giau = {}
    for c in kho.doc(bo_nao, "SELECT c.ket_noi, k.ten kn, c.ten FROM cong_cu c JOIN ket_noi k ON k.ma=c.ket_noi WHERE c.giau=1 ORDER BY c.rowid"):
        giau.setdefault(c["ket_noi"], {"ung_dung": c["ket_noi"], "ten_ung_dung": c["kn"], "ten": []})["ten"].append(c["ten"])
    return {"nhieu": sum(u["so"] for u in chu_ud) > ket_noi.TRAN_TONG, "chu": chu, "tong": sum(c["chu"] for c in chu), "dong": dong[:TOI_DA], "con": max(0, len(dong) - TOI_DA), "giau": list(giau.values())}


@router.get("/api/bo-cong-cu")
def xem(n: dict = Depends(chi_chu), b: str = Depends(bo)):
    return ra_soat(b, n)


@router.post("/api/bo-cong-cu/giau")
def giau(ung_dung: str = can(), ten: list[str] = Body(), giau: bool = Body(), b: str = Depends(bo)):
    """Zero không còn thấy các công cụ này. Ứng dụng vẫn nối, hiện lại lúc nào cũng được."""
    co = {c["ten"] for c in kho.doc(b, "SELECT ten FROM cong_cu WHERE ket_noi=? AND giau=0", ung_dung)}
    if giau and co <= set(ten):
        raise Loi("Giấu hết thì ứng dụng không còn việc nào.", "Tắt cả ứng dụng ở trang Ứng dụng.")
    with kho.mo(b) as con:
        con.executemany("UPDATE cong_cu SET giau=? WHERE ket_noi=? AND ten=?", [(int(giau), ung_dung, t) for t in ten])
    return {}


def _mot(b: str, ung_dung: str, ten: str) -> dict:
    c = kho.mot(b, "SELECT c.*, k.ten kn FROM cong_cu c JOIN ket_noi k ON k.ma=c.ket_noi WHERE c.ket_noi=? AND c.ten=?", ung_dung, ten)
    if not c:
        raise Loi("Không có công cụ này.", ma=404)
    return c


@router.post("/api/bo-cong-cu/mo-ta")
async def viet_mo_ta(ung_dung: str = can(), ten: str = can(), b: str = Depends(bo)):
    c = _mot(b, ung_dung, ten)
    r = await dong_co.hoi_json(f"# Công cụ cần viết lại mô tả\nỨng dụng: {c['kn']}\nTên: {ten}\nMô tả đang có: {c['mo_ta'] or '(trống)'}\nKhuôn tham số: {json.dumps(json.loads(c['khuon'] or '{}').get('inputSchema', {}), ensure_ascii=False)[:4000]}", LOI_MO_TA, KHUON_MO_TA, kho.goc, bo_nao=b)
    return {"mo_ta": " ".join(r["mo_ta"].split())[:600]}


@router.patch("/api/bo-cong-cu/mo-ta")
def dat_mo_ta(ung_dung: str = can(), ten: str = can(), mo_ta: str = Body(), b: str = Depends(bo)):
    _mot(b, ung_dung, ten)
    kho.ghi(b, "UPDATE cong_cu SET mo_ta_rieng=? WHERE ket_noi=? AND ten=?", mo_ta.strip()[:600], ung_dung, ten)
    return {}
