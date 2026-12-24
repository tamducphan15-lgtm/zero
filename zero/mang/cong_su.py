"""Chuyên gia của một bộ não: tên, vai, mức suy luận riêng. Lượt nào có `chuyen_gia` thì lời dẫn thêm vai của người đó, còn cách làm, bài học, ứng dụng vẫn như của Zero."""
import asyncio

import mcp.types as mt

from .. import kho
from ..loi import Loi

# muc: mức suy luận riêng, trống là theo bộ não. nhan: các nhãn, JSON. bo: 1 là ở thùng rác
BANG = ["""CREATE TABLE chuyen_gia(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, mo_ta TEXT NOT NULL DEFAULT '', vai TEXT NOT NULL DEFAULT '', muc TEXT NOT NULL DEFAULT '',
    anh TEXT NOT NULL DEFAULT '', nhan TEXT NOT NULL DEFAULT '[]', bo INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL)"""]


def lay(bo_nao: str, ma: str) -> dict | None:
    return ma and kho.mot(bo_nao, "SELECT * FROM chuyen_gia WHERE ma=?", ma) or None


def tim(bo_nao: str, ten: str) -> dict | None:
    """Theo mã hay theo tên, không kể dấu và hoa thường."""
    return next((c for c in danh_sach(bo_nao) if ten == c["ma"] or kho.bo_dau(ten.strip()) == kho.bo_dau(c["ten"])), None)


def danh_sach(bo_nao: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT * FROM chuyen_gia WHERE bo=0 ORDER BY rowid")


def them(bo_nao: str, ten: str, mo_ta: str = "", vai: str = "", **cot) -> str:
    ma = kho.ma_moi()
    kho.them(bo_nao, "chuyen_gia", ma=ma, ten=ten, mo_ta=mo_ta, vai=vai, luc=kho.bay_gio(), **cot)
    return ma


def ten(bo_nao: str, ma: str) -> str:
    return (lay(bo_nao, ma) or {"ten": ""})["ten"]


def muc(bo_nao: str, ma: str) -> str:
    return (lay(bo_nao, ma) or {"muc": ""})["muc"]


def loi_vai(bo_nao: str, ma: str, nguoi: str) -> str:
    c = lay(bo_nao, ma)
    return f"\n## Vai của bạn\nTrong lượt này bạn là {c['ten']}, chuyên gia của {nguoi}. {c['mo_ta']}\n{c['vai']}\n" if c else ""


# ---------- Zero nhờ chuyên gia ----------
CONG_CU = [mt.Tool(name="nho_chuyen_gia", description="Giao việc cho một hay vài chuyên gia trong danh sách ở lời dẫn, mỗi người một phiên riêng, làm cùng lúc, đợi xong rồi trả về phiếu kết quả của từng người. "
    "Dùng khi việc đúng nghề của họ, hoặc khi có những phần độc lập với nhau. Một mình bạn làm gọn được thì tự làm.", inputSchema={"type": "object", "required": ["viec"], "properties": {"viec": {
        "type": "array", "minItems": 1, "maxItems": 5, "items": {"type": "object", "required": ["chuyen_gia", "giao"], "properties": {
            "chuyen_gia": {"type": "string", "description": "Tên chuyên gia."},
            "giao": {"type": "string", "description": "Lời giao đủ để người chưa đọc hội thoại này làm được: mục tiêu, dữ liệu hay tệp nào, kết quả phải có gì, không làm gì."}}}}}})]
NHAN = {"nho_chuyen_gia": ("Nhờ chuyên gia", "")}


async def goi(l, ten_cong_cu: str, a: dict) -> str:
    from .. import luot
    if l.cha:
        raise Loi("Bạn đang làm một phần việc được giao nên không giao tiếp cho người khác. Tự làm phần này.")
    if l.thu:
        return "Đây là lượt chạy thử: tự làm phần này, không giao cho ai."
    ds = [(tim(l.bo_nao, v["chuyen_gia"]), v["giao"]) for v in a["viec"]]
    if la := [v["chuyen_gia"] for v, (c, _) in zip(a["viec"], ds) if not c]:
        raise Loi(f"Không có chuyên gia {', '.join(la)}. Đang có: {', '.join(c['ten'] for c in danh_sach(l.bo_nao)) or 'chưa có ai'}.")
    cu = l.vet.get("mang", {}).get("cong_su", [])
    the = [{"ma": c["ma"], "ten": c["ten"], "giao": g, "hoi_thoai": "", "tin": "", "trang_thai": "cho"} for c, g in ds]

    def bao(i: int, **moi) -> None:
        the[i] |= moi
        l.ke("cong_su", cu + the)

    async def mot(i: int, c: dict, g: str) -> str:
        bao(i)
        t = await luot.giao(l.bo_nao, l.nguoi, g, chuyen_gia=c["ma"], cha=l, ke=lambda con: bao(i, hoi_thoai=con.hoi_thoai, tin=con.ma, trang_thai="dang"))
        bao(i, trang_thai=t["trang_thai"])
        return luot.phieu(t, c["ten"])
    return "\n\n".join(await asyncio.gather(*(mot(i, c, g) for i, (c, g) in enumerate(ds))))


def loi_dan(bo_nao: str, nguoi: dict) -> str:
    ds = "\n".join(f"- {c['ten']}: {c['mo_ta']}" for c in danh_sach(bo_nao))
    return f"\n## Chuyên gia\nNhờ bằng `nho_chuyen_gia`, rồi tự đọc phiếu của họ, đối chiếu và viết một câu trả lời chung. Phiếu có chỗ chưa chắc thì kiểm lại, đừng chép y.\n{ds}\n" if ds else ""
