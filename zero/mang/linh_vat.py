"""Linh vật ở mép màn và văn phòng 3D: ai đang làm gì ngay lúc này, đọc từ các lượt đang chạy. Không giữ sổ nào riêng; hình dáng linh vật nằm ở `giao_dien`."""
import hashlib
import json
from datetime import datetime

from fastapi import APIRouter, Depends

from .. import kho, luot, theo_lich
from ..duong import ai, bo
from ..xung_ho import anh
from . import bang_viec, cong_su, giao_dien

router = APIRouter()


def _dang(l: "luot.Luot") -> dict:
    """Một lượt đang chạy: đang nghĩ, đang làm bước nào, hay đang đợi người bấm."""
    if any(t["trang_thai"] == "cho" for t in list(l.the.values())):
        return {"trang_thai": "can", "buoc": f"Đợi {anh(l.nguoi)} bấm"}
    if not l.vao_viec:
        return {"trang_thai": "nghi", "buoc": "Đợi tới lượt"}
    buoc = next((b["nhan"] for b in reversed(list(l.buoc.values())) if b["trang_thai"] == "dang"), "")
    return {"trang_thai": "lam", "buoc": buoc} if buoc else {"trang_thai": "nghi", "buoc": "Đang viết" if l.chu else "Đang nghĩ"}


def _cua(bo_nao: str) -> "list[luot.Luot]":
    return [l for l in list(luot.dang_chay.values()) if l.bo_nao == bo_nao and not l.thu]


@router.get("/api/linh-vat")
def tam_trang(n: dict = Depends(ai), b: str = Depends(bo)):
    """Trang hỏi vài giây một lần. `vua`: câu trả lời vừa xong, để linh vật vui hay buồn đúng một lần. `dau`: đổi khi giao diện của người này vừa đổi ở nơi khác."""
    dang = [_dang(l) for l in _cua(b) if l.nguoi["ma"] == n["ma"] and not l.cha]  # phần việc giao cho chuyên gia thì đã nằm trong bước của lượt cha
    dang.sort(key=lambda d: ("can", "lam", "nghi").index(d["trang_thai"]))
    vua = next((l for l in reversed(list(luot.vua_xong.values())) if l.bo_nao == b and l.nguoi["ma"] == n["ma"] and not l.thu and not l.cha), None)
    can = len(bang_viec._can(b, n["ma"], kho.doc(b, bang_viec._GAN, n["ma"])))
    if vua:  # sau dòng xong còn có thể có điều mảng khác kể thêm
        vua = {"ma": vua.ma, "trang_thai": next(s["tin"]["trang_thai"] for s in reversed(vua.su_kien) if s["kieu"] == "xong")}
    return {**(dang[0] if dang else {"trang_thai": "ranh", "buoc": ""}), "dang": len(dang), "can": can, "vua": vua,
            "dau": hashlib.md5(json.dumps(giao_dien.ra(n["ma"]), sort_keys=True).encode()).hexdigest()[:8]}


@router.get("/api/linh-vat/ky-niem")
def ky_niem(n: dict = Depends(ai), b: str = Depends(bo)):
    """Zero đã ở cùng người này bao lâu, trả lời xong bao nhiêu câu."""
    tu = datetime.fromisoformat(kho.mot("", "SELECT luc FROM nguoi WHERE ma=?", n["ma"])["luc"])
    return {"ngay": (datetime.now(tu.tzinfo) - tu).days, "viec": kho.mot(b, "SELECT COUNT(*) AS so FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE h.nguoi=? AND t.vai='zero' AND t.trang_thai='xong'", n["ma"])["so"]}


@router.get("/api/van-phong")
def van_phong(n: dict = Depends(ai), b: str = Depends(bo)):
    """Zero và từng chuyên gia: đang làm gì, vừa làm gì, sắp làm gì. Việc của người khác cùng bộ não chỉ hiện là đang bận, không hiện nội dung."""
    dang, ten = _cua(b), {x["ma"]: x["ten"] for x in kho.doc("", "SELECT ma, ten FROM nguoi")}
    gan = {t["ai"]: t for t in kho.doc(b, """SELECT h.chuyen_gia ai, h.ten, h.ma hoi_thoai, t.ma tin, t.luc, t.trang_thai, max(t.so) FROM hoi_thoai h JOIN tin t ON t.hoi_thoai=h.ma
        WHERE h.nguoi=? AND h.chuyen_gia<>'' AND t.vai='zero' AND t.trang_thai<>'dang' GROUP BY h.chuyen_gia""", n["ma"])}
    toi = {v["chuyen_gia"]: v for v in kho.doc(b, "SELECT chuyen_gia, ten, min(lan_toi) luc FROM viec WHERE nguoi=? AND bat=1 AND xoa=0 AND lan_toi>? GROUP BY chuyen_gia", n["ma"], theo_lich.dong_ho().isoformat(timespec="seconds"))}

    def theo(l, c: dict) -> bool:
        """Zero mở cách làm của người này để tự làm: người đó cũng đang góp việc."""
        return any(x["ten"].endswith("theo_chuyen_gia") and kho.bo_dau(str(x["tham_so"].get("chuyen_gia", ""))) in (kho.bo_dau(c["ten"]), c["ma"]) for x in list(l.buoc.values()))

    def mot(c: dict) -> dict:
        lam = [{"trang_thai": "lam", "buoc": "Zero đang làm theo cách của người này", "viec": "", "hoi_thoai": l.hoi_thoai, "tin": l.ma} for l in dang if c["ma"] and l.nguoi["ma"] == n["ma"] and not l.chuyen_gia and theo(l, c)]
        for l in dang:
            if l.chuyen_gia == c["ma"] and (cua_toi := l.nguoi["ma"] == n["ma"]):
                lam.append({**_dang(l), "viec": theo_lich.tron((l.hoi or {}).get("chu") or "")[:160], "hoi_thoai": l.hoi_thoai, "tin": l.ma})
            elif l.chuyen_gia == c["ma"]:
                lam.append({"trang_thai": "lam", "buoc": "", "viec": f"Đang làm việc cho {ten.get(l.nguoi['ma'], 'người khác')}", "hoi_thoai": "", "tin": ""})
        lam.sort(key=lambda x: (not x["tin"], ("can", "lam", "nghi").index(x["trang_thai"])))
        g, v = gan.get(c["ma"]), toi.get(c["ma"])
        return {"ma": c["ma"], "ten": c["ten"], "mo_ta": c["mo_ta"], "anh": hashlib.md5(c["anh"].encode()).hexdigest()[:8] if c.get("anh") else "", "dang": lam, "gan": g and {k: g[k] for k in ("ten", "hoi_thoai", "tin", "luc", "trang_thai")}, "toi": v and {"ten": v["ten"], "luc": v["luc"]}}
    return [mot(c) for c in [{"ma": "", "ten": giao_dien.cua(n["ma"]).get("ten", "Zero"), "mo_ta": f"Trợ lý của {anh(n)}"}, *cong_su.danh_sach(b)]]
