"""Hiểu đúng rồi mới làm, làm đủ mọi phần: hỏi lại bằng nút, danh sách yêu cầu có đánh dấu, nhắc làm nốt một lần, nhận tin của từng bước để chặn lặp và rút gọn."""
import asyncio
import re

import mcp.types as mt
from fastapi import APIRouter, Body

from .. import kho, kiem, luot, mang, nhat_ky, soat, vong
from ..loi import Loi

router = APIRouter()
DOI_TOI_DA = 60  # giây, cộng mọi lần đợi trong một lượt khi có người ngồi chờ; việc nền thì gấp mười
_GUI = re.compile(r"_(?:gui|send|reply|forward|nhan_tin|dang_bai)", re.I)  # đã nhắn cho ai đó không chứng tỏ là đã ghi
NHAN = {"doi": ("Đợi, số giây", "giay")}
LOAI = {"tra_loi": lambda b: True, "ghi": lambda b: not _GUI.search(b["ten"]) and kiem._VIEC["ghi"][2](b) or kiem._VIEC["nhớ"][2](b), "gui": kiem._VIEC["gửi"][2]}
CONG_CU = [
    mt.Tool(name="hoi_lai", description=(
        "Hỏi người dùng MỘT câu có nút bấm, rồi dừng lượt để đợi họ chọn. Chỉ dùng khi đủ cả ba: câu giao hiểu được từ hai cách trở lên, chọn sai thì hại (gửi nhầm người, sửa nhầm tệp, huỷ nhầm, "
        "phải làm lại cả việc), và đã tra bằng công cụ mà vẫn không rõ. Không hỏi về văn phong, độ dài, định dạng, tên tệp, hay để xin phép làm tiếp."),
        inputSchema={"type": "object", "required": ["cau", "lua_chon"], "properties": {
            "cau": {"type": "string", "description": "Một câu hỏi ngắn, đọc riêng vẫn hiểu."},
            "lua_chon": {"type": "array", "minItems": 2, "maxItems": 4, "items": {"type": "string"},
                         "description": "Hai tới bốn câu trả lời khác hẳn nhau, vài chữ mỗi câu, đủ để phân biệt (tên kèm số cuối điện thoại, tên tệp). Cách hiểu hợp lý nhất đứng đầu."}}}),
    mt.Tool(name="ghi_yeu_cau", description="Ghi các phần người dùng yêu cầu khi một câu có từ ba phần trở lên, để không sót. Gọi trước khi làm. Trang hiện danh sách này.",
        inputSchema={"type": "object", "required": ["viec"], "properties": {"viec": {"type": "array", "items": {"type": "object", "required": ["viec", "loai"], "properties": {
            "viec": {"type": "string", "description": "Một phần, ngắn, theo đúng lời người dùng. Không thêm phần họ không nhờ, không ghi bước chuẩn bị."},
            "loai": {"type": "string", "enum": list(LOAI), "description": "tra_loi: chỉ cần viết trong câu trả lời. ghi: tạo, sửa, xoá tệp hay thứ gì trong ứng dụng, đặt việc, ghi nhớ. gui: gửi, đăng, nhắn cho người khác."}}}}}}),
    mt.Tool(name="danh_dau", description=(
        "Đánh dấu các phần đã xong trong danh sách đã ghi. Gộp nhiều phần vào một lần gọi. Phần ghi, gửi thì đợi công cụ trả về rồi mới đánh dấu. Gọi lần cuối ngay trước khi viết câu trả lời."),
        inputSchema={"type": "object", "required": ["muc"], "properties": {"muc": {"type": "array", "items": {"type": "object", "required": ["so", "ket"], "properties": {
            "so": {"type": "integer"}, "ket": {"type": "string", "enum": ["xong", "khong_duoc"], "description": "khong_duoc: đã thử mà không làm được, hay còn chờ người bấm Đồng ý."},
            "vi_sao": {"type": "string", "description": "Lý do, khi khong_duoc."}}}}}}),
    mt.Tool(name="doi", description="Đợi một lúc rồi trả về. Chỉ dùng khi ứng dụng đang làm dở một việc và cần hỏi lại kết quả sau.",
        inputSchema={"type": "object", "required": ["giay"], "properties": {"giay": {"type": "integer", "description": "Từ 5."}}}),
]
for c in CONG_CU:
    c.meta = {"anthropic/alwaysLoad": True}
LOI_DAN = """
## Hiểu đúng, làm đủ
- Có hai người, hai tệp, hai lịch cùng khớp lời giao mà chọn sai là hỏng việc: tra trước, vẫn không rõ thì `hoi_lai` rồi dừng, đừng tự chọn, đừng hỏi bằng chữ suông. Mọi chỗ khác còn thiếu thì tự chọn cách hợp lý nhất, làm luôn, nói một dòng đã hiểu thế nào.
- Câu có từ ba yêu cầu trở lên: `ghi_yeu_cau` trước khi làm, `danh_dau` khi xong, câu trả lời đủ từng phần.
"""
NHAC = """\
[Zero tự nhắc trước khi giao câu trả lời. Người dùng không thấy tin này.]
{thieu}
Làm nốt ngay bằng công cụ. Việc đã xong thì không làm lại, thứ đã gửi thì không gửi lại. Có danh sách yêu cầu thì gọi `danh_dau`: xong thì xong, đã thử mà không được thì khong_duoc kèm lý do.
Rồi viết lại trọn câu trả lời, giữ phần đã đúng, không nhắc tới lời nhắc này. Riêng khi câu trả lời vừa rồi đã đủ và đúng, chỉ quên đánh dấu, thì đánh dấu xong viết đúng hai chữ: GIỮ NGUYÊN."""


def loi_dan(bo_nao: str, nguoi: dict) -> str:
    return LOI_DAN


async def goi(l: "luot.Luot", ten: str, a: dict) -> str:
    if ten == "doi":
        tran = DOI_TOI_DA * (10 if l.nen or l.dai else 1)
        giay = min(tran - l.da_doi, max(5, int(a["giay"])))
        if giay <= 0:
            return f"Đã đợi đủ {tran} giây trong lượt này, không đợi thêm. Trả lời luôn: nói rõ đang kẹt ở đâu, và hỏi người dùng có muốn đặt việc xem lại sau không."
        l.da_doi += giay
        await asyncio.sleep(giay)
        return f"Đã đợi {giay} giây."
    return {"hoi_lai": _hoi, "ghi_yeu_cau": _ghi, "danh_dau": _danh_dau}[ten](l, a)


# ---------- hỏi lại ----------
def _hoi(l: "luot.Luot", a: dict) -> str:
    if l.nen or l.thu or l.dai:
        return "Lúc này không có ai để trả lời. Làm theo cách hiểu hợp lý nhất, và nói rõ trong câu trả lời: đã hiểu thế nào, còn cách hiểu nào khác. Việc làm sai thì không sửa lại được thì để đó, nói rõ là chưa làm và cần biết gì."
    if "hoi" in l.vet.get("mang", {}):
        raise Loi("Đã hỏi một câu rồi, mỗi lượt chỉ hỏi một câu.", "Dừng ở đây, đợi người dùng trả lời.")
    chon = list(dict.fromkeys(c.strip()[:80] for c in a["lua_chon"] if c.strip()))
    if not 2 <= len(chon) <= 4 or not a["cau"].strip():
        raise Loi("Cần một câu hỏi và hai tới bốn lựa chọn khác nhau.")
    l.ke("hoi", {"cau": a["cau"].strip(), "chon": chon})
    return "Các nút đã hiện dưới câu trả lời. Giờ viết đúng câu hỏi đó, kèm phần đã làm được nếu có, rồi dừng. Đừng kể lại các lựa chọn, đừng làm tiếp phần đang hỏi."


# ---------- danh sách yêu cầu ----------
def _ds(l: "luot.Luot") -> list[dict]:
    return l.vet.get("mang", {}).get("yeu_cau", [])


def _con_thieu(l: "luot.Luot") -> list[dict]:
    return [y for y in _ds(l) if y["ket"] == "cho"]


def _ke(ds: list[dict]) -> str:
    return "\n".join(f"[{y['so']}] {y['viec']}" + (f" ({y['vi_sao']})" if y["vi_sao"] else "") for y in ds)


def _ghi(l: "luot.Luot", a: dict) -> str:
    if ds := _ds(l):
        return f"Danh sách đã ghi rồi:\n{_ke(ds)}"
    viec = [y for y in a["viec"] if y["viec"].strip()][:20]
    if len(viec) < 3:
        return "Dưới ba phần thì không cần danh sách. Làm luôn."
    l.ke("yeu_cau", [{"so": i, "viec": y["viec"].strip()[:200], "loai": y["loai"] if y["loai"] in LOAI else "tra_loi", "ket": "cho", "vi_sao": ""} for i, y in enumerate(viec, 1)])
    return f"Đã ghi:\n{_ke(_ds(l))}"


def _co_chung(l: "luot.Luot", loai: str) -> bool:
    return any(not kiem.hong(b) and LOAI[loai](b) for b in soat._luot_xong(l).truoc + list(l.buoc.values()))


def _danh_dau(l: "luot.Luot", a: dict) -> str:
    ds, ra = [dict(y) for y in _ds(l)], []
    if not ds:
        return "Chưa có danh sách nào, không cần đánh dấu."
    for m in a["muc"]:
        y = next((y for y in ds if y["so"] == m.get("so")), None)
        if not y:
            ra.append(f"[{m.get('so')}] không có phần này.")
        elif m["ket"] == "xong" and not l.thu and y["loai"] != "tra_loi" and not _co_chung(l, y["loai"]):
            y["vi_sao"] = "chưa thấy bước nào làm xong việc này"
            ra.append(f"[{y['so']}] CHƯA TÍNH: {y['vi_sao']}. Làm thật bằng công cụ, đợi kết quả, rồi đánh dấu lại. Không cần làm nữa vì đã có sẵn thì khong_duoc kèm lý do đó.")
        else:
            y["ket"], y["vi_sao"] = m["ket"], str(m.get("vi_sao") or "")[:300] if m["ket"] != "xong" else ""
    l.ke("yeu_cau", ds)
    con = _con_thieu(l)
    return "\n".join(ra + [f"Còn lại:\n{_ke(con)}" if con else "Đã đủ mọi phần. Viết câu trả lời, phần nào không được thì nói rõ."])


# ---------- trước khi giao ----------
async def truoc_giao(l: "luot.Luot") -> None:
    if "hoi" not in l.vet.get("mang", {}):
        thieu, chua_tra = _con_thieu(l), list(kiem.khong_tim(soat._luot_xong(l)))
        if thieu or chua_tra:
            await _lam_not(l, "\n".join([*([f"Còn phần người dùng yêu cầu chưa đánh dấu:\n{_ke(thieu)}"] if thieu else []), *chua_tra]))
    if hoi := l.vet.get("mang", {}).get("hoi"):
        if "?" not in l.chu:
            l.chu = f"{l.chu.strip()}\n\n{hoi['cau']}".strip()
    elif thieu := _con_thieu(l):
        l.chu = f"{l.chu.rstrip()}\n\n**Phần chưa xong:**\n" + "\n".join(f"- {y['viec']}" + (f": {y['vi_sao']}" if y["vi_sao"] else "") for y in thieu)


async def _lam_not(l: "luot.Luot", thieu: str) -> None:
    """Một lần nữa trong cùng phiên, đủ công cụ. Hỏng thì giữ câu trả lời đang có."""
    l.phat("kiem", trang_thai="lam_not")
    phien = kho.mot(l.bo_nao, "SELECT phien FROM hoi_thoai WHERE ma=?", l.hoi_thoai)["phien"]
    try:
        yc = luot.yeu_cau(l, NHAC.format(thieu=thieu), phien)
        yc.ke = lambda: luot.ke_ca_luot(l)
        moi = (await luot.nghe_claude(l, yc, an_chu=True)).strip()
    except Loi as e:
        return nhat_ky.ghi(l.bo_nao, "Nhắc làm nốt hỏng", f"{l.ma}: {e.loi}", loi=True)
    if moi and not (len(moi) < 40 and kho.bo_dau(moi).lstrip("* ").startswith("giu nguyen")):
        l.chu = moi


def sau_luot(l: "luot.Luot", trang_thai: str) -> None:
    vong.don(l)


# ---------- Claude Code báo từng bước vừa chạy ----------
@router.post("/api/moc/{chia}")
def sau_buoc(chia: str, d: dict = Body()):
    """Chạy trước khi model thấy kết quả, nên thay được kết quả và kèm được lời nhắc."""
    l, kieu, ma, ten = luot.theo_chia(chia), d.get("hook_event_name"), d.get("tool_use_id", ""), d.get("tool_name", "")
    if not l:
        return {}
    kq = d.get("error", "") if kieu == "PostToolUseFailure" else d.get("tool_response")
    khoi = kq.get("content") if isinstance(kq, dict) else kq
    if isinstance(khoi, list) and all(isinstance(k, dict) and k.get("type") == "text" for k in khoi):
        khoi = "\n".join(k["text"] for k in khoi)
    chu, ra = khoi if isinstance(khoi, str) else str(kq), {}
    lan = vong.dem(l, ma, ten, d.get("tool_input") or {}, chu, kieu != "PostToolUse", d.get("duration_ms") or 0)
    if ten.startswith("mcp__") and kieu == "PostToolUse" and isinstance(khoi, str) and (ngan := vong.rut_gon(l, ten, chu)):
        ra["updatedToolOutput"] = [{"type": "text", "text": ngan}]
    if nhac := vong.loi_nhac(lan) + mang.nhac_buoc(l):
        ra["additionalContext"] = nhac
    return {"hookSpecificOutput": {"hookEventName": kieu, **ra}} if ra else {}
