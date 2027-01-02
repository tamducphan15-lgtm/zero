"""Linh vật ở mép màn: Zero đang làm gì ngay lúc này, đọc từ các lượt đang chạy. Không giữ sổ nào riêng; hình dáng linh vật nằm ở `giao_dien`."""

import hashlib
import json
from datetime import datetime

from fastapi import APIRouter, Depends

from .. import kho, luot
from ..duong import ai, bo
from ..xung_ho import anh
from . import bang_viec, giao_dien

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
    return [l for l in list(luot.dang_chay.values()) if l.bo_nao == bo_nao]


@router.get("/api/linh-vat")
def tam_trang(n: dict = Depends(ai), b: str = Depends(bo)):
    """Trang hỏi vài giây một lần. `vua`: câu trả lời vừa xong, để linh vật vui hay buồn đúng một lần. `dau`: đổi khi giao diện của người này vừa đổi ở nơi khác."""
    dang = [_dang(l) for l in _cua(b) if l.nguoi["ma"] == n["ma"] and not l.cha]  # phần việc giao riêng thì đã nằm trong bước của lượt cha
    dang.sort(key=lambda d: ("can", "lam", "nghi").index(d["trang_thai"]))
    vua = next((l for l in reversed(list(luot.vua_xong.values())) if l.bo_nao == b and l.nguoi["ma"] == n["ma"] and not l.cha), None)
    can = len(bang_viec._can(b, n["ma"], kho.doc(b, bang_viec._GAN, n["ma"])))
    if vua:  # sau dòng xong còn có thể có điều mảng khác kể thêm
        vua = {"ma": vua.ma, "trang_thai": next(s["tin"]["trang_thai"] for s in reversed(vua.su_kien) if s["kieu"] == "xong")}
    return {
        **(dang[0] if dang else {"trang_thai": "ranh", "buoc": ""}),
        "dang": len(dang),
        "can": can,
        "vua": vua,
        "dau": hashlib.md5(json.dumps(giao_dien.ra(n["ma"]), sort_keys=True).encode()).hexdigest()[:8],
    }


@router.get("/api/linh-vat/ky-niem")
def ky_niem(n: dict = Depends(ai), b: str = Depends(bo)):
    """Zero đã ở cùng người này bao lâu, trả lời xong bao nhiêu câu."""
    tu = datetime.fromisoformat(kho.mot("", "SELECT luc FROM nguoi WHERE ma=?", n["ma"])["luc"])
    return {
        "ngay": (datetime.now(tu.tzinfo) - tu).days,
        "viec": kho.mot(
            b,
            "SELECT COUNT(*) AS so FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE h.nguoi=? AND t.vai='zero' AND t.trang_thai='xong'",
            n["ma"],
        )["so"],
    }
