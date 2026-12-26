"""Nối ứng dụng: kho có sẵn, đăng nhập qua trang của hãng, thẻ nối ngay trong chat, và ứng dụng do Zero tự viết. Phần chạy nằm ở `ket_noi`, `cong_ung_dung`, `dang_nhap`, `api_khai`."""
import ast
import asyncio
import copy
import html
import json
import re
import tempfile

import mcp.types as mt
from fastapi import APIRouter, Body, Depends
from fastapi.responses import HTMLResponse, Response
from starlette.routing import Route

from .. import bao, cong_ung_dung, dang_nhap, hinh_ung_dung, ket_noi, kho, kho_ung_dung, khoa, quyen
from ..cong_ung_dung import duong_mcp
from ..duong import ai, bo, can, tuy
from ..loi import Loi
from ..nguoi import co_may
from . import cong_su
from .cong_su import quan

router = APIRouter()
router.routes.append(Route("/mcp-ung-dung/{chia}/{slug}", duong_mcp, methods=["GET", "POST", "DELETE"]))
BANG = hinh_ung_dung.BANG
_MAU = '''import os
import httpx
from mcp.server.fastmcp import FastMCP

may = FastMCP("ten")

@may.tool()
def xem_don(ngay: str) -> str:
    """Danh sách đơn của một ngày, dạng 2026-12-24. Dùng khi hỏi đơn hàng, doanh số trong ngày. Không dùng khi hỏi tồn kho."""
    r = httpx.get("https://...", params={"ngay": ngay}, headers={"X-Key": os.environ["TEN_KHOA"]}, timeout=30)
    r.raise_for_status()
    return r.text

if __name__ == "__main__":
    may.run()'''
CONG_CU = [
    mt.Tool(name="noi_ung_dung", description=(
        "Hiện thẻ để người dùng nối một ứng dụng, thêm tài khoản, hay đăng nhập lại, ngay dưới câu trả lời. Dùng khi họ nhờ nối (Notion, Gmail, phần mềm bán hàng...), hoặc khi việc đang làm cần một ứng dụng chưa nối."),
        inputSchema={"type": "object", "required": ["ten", "viec_dang_do"], "properties": {
            "ten": {"type": "string", "description": "Tên ứng dụng như người dùng nói."},
            "viec_dang_do": {"type": "boolean", "description": "true khi họ nhờ một việc khác (xem doanh thu, đọc thư...) mà việc đó cần ứng dụng này mới làm được. false khi điều họ nhờ chính là nối."},
            "them_tai_khoan": {"type": "boolean", "description": "true khi họ muốn thêm một tài khoản nữa của ứng dụng đã nối."},
            "dia_chi": {"type": "string", "description": "Địa chỉ MCP hay tài liệu OpenAPI chính thức của hãng, đã tra trên mạng. Chỉ đưa khi ứng dụng không có trong kho. Không kèm khoá."}}}),
    mt.Tool(name="viet_ung_dung", description=(
        "Tự viết một công cụ nhỏ bằng Python (máy chủ MCP), chạy ca mẫu, rồi hiện thẻ để Chủ bấm Bật. Dùng khi Chủ nhờ làm một công cụ để dùng đi dùng lại: tính theo công thức riêng, tra một bảng, đổi định dạng; "
        "hoặc nối phần mềm mà đã tra là không có MCP hay OpenAPI chính thức. Không dùng cho việc tính một lần (chạy lệnh luôn), hay cho quy ước, khuôn mẫu viết lách (luu_ky_nang). "
        "Ít hàm thôi, mỗi hàm một việc. Lời tả trong mỗi hàm phải có đủ: làm gì, \"Dùng khi ...\", \"Không dùng khi ...\". Tên việc bắt đầu bằng xem, tìm, lấy, tính nếu chỉ đọc; tạo, sửa, gửi, xoá nếu làm đổi thứ gì. "
        "Đầu vào sai thì báo lỗi bằng tiếng Việt, đừng trả số đoán. Khoá đọc từ biến môi trường, không viết trong mã. Gọi lại với cùng tên là thay bản cũ. Khung:\n" + _MAU),
        inputSchema={"type": "object", "required": ["ten", "ma_nguon", "ca_thu"], "properties": {
            "ten": {"type": "string", "description": "Tên công cụ cho người đọc."}, "ma_nguon": {"type": "string", "description": "Trọn tệp Python, theo khung trên."},
            "khoa": {"type": "array", "items": {"type": "string"}, "description": "Tên các biến môi trường cần khoá. Người dùng điền ở thẻ."},
            "ca_thu": {"type": "array", "description": "Ca mẫu chạy ngay, mỗi việc chỉ đọc ít nhất một ca, thêm một ca ở mép (số 0, đúng ngưỡng) nếu có công thức. Việc làm đổi dữ liệu thì không cần.",
                       "items": {"type": "object", "required": ["viec", "phai_co"], "properties": {"viec": {"type": "string"}, "tham_so": {"type": "object"},
                                 "phai_co": {"type": "array", "items": {"type": "string"}, "description": "Những chữ, số phải thấy trong kết quả. Tự tính trước theo lời người dùng, đừng chép từ mã."}}}}}}),
]
NHAN = {"noi_ung_dung": ("Tìm cách nối", "ten"), "viet_ung_dung": ("Viết công cụ", "ten")}
GHI = {"viet_ung_dung"}
CHO_QUAN_LY = "Chỉ Chủ hay Quản lý của bộ não này nối và mở ứng dụng được. Dưới câu trả lời đã hiện nút để người dùng nhờ họ, bấm thì họ mới được báo. Nói ngắn điều đó, đừng nói là đã nhờ."
KHONG_THAY_NUT = "\nNgười dùng đang nhắn qua Telegram nên KHÔNG thấy nút: bảo họ mở Zero, vào trang Ứng dụng rồi bấm Nhờ quản lý, hoặc nhắn thẳng Chủ."
KHONG_THAY_THE = "\nNgười dùng đang nhắn qua Telegram nên KHÔNG thấy thẻ: bảo họ mở Zero trên máy tính, vào trang Ứng dụng để nối."


def loi_dan(bo_nao: str, nguoi: dict) -> str:
    return ("\n## Nối ứng dụng\n- Người dùng muốn nối, thêm tài khoản hay đăng nhập lại một ứng dụng: gọi `noi_ung_dung`, thẻ hiện ngay dưới câu trả lời. Khoá và mật khẩu chỉ nhập ở thẻ, không bao giờ xin trong chat. Họ lỡ gõ khoá vào chat thì "
            "không dùng khoá đó, bảo họ nhập ở thẻ và nên đổi khoá khác.\n- Không có trong kho thì tìm trên mạng địa chỉ MCP hay tài liệu OpenAPI chính thức của hãng rồi gọi lại với `dia_chi`."
            + (" Không có cả hai thì `viet_ung_dung`.\n- Được nhờ làm một công cụ để dùng đi dùng lại, như tính theo công thức riêng: cũng `viet_ung_dung`." if co_may(nguoi) else "") + "\n")


async def goi(l, ten: str, a: dict) -> str:
    kq = _noi(l, a) if ten == "noi_ung_dung" else await _viet(l, a)
    the, quan_ly = l.vet.get("mang", {}).get("ung_dung"), cong_su.la_quan_ly(l.bo_nao, l.nguoi)
    if ten == "noi_ung_dung" and a.get("viec_dang_do") and the and quan_ly and not l.tg:  # người thường không tự nối được nên không có gì để làm tiếp
        l.ke("noi_roi_lam_tiep", True)
        kq += " Nối xong thì dưới thẻ tự hiện nút Làm tiếp để chạy lại đúng câu vừa rồi: bảo họ bấm nút đó, đừng bảo họ hỏi lại."
    return kq + ((KHONG_THAY_THE if quan_ly else KHONG_THAY_NUT) if l.tg and the else "")


def _noi(l, a: dict) -> str:
    ten, co = str(a["ten"]).strip(), kho.doc(l.bo_nao, "SELECT * FROM ket_noi ORDER BY rowid")
    trong_kho = kho_ung_dung.tim(ten)[:1]
    that = {x for m in trong_kho for x in (m["ma"], kho_ung_dung.that(m["ma"])["ma"])}
    ngoai = kho_ung_dung.tim_ngoai(ten)
    khoa_ten = kho.bo_dau(ten).lower()
    da = [k for k in co if k["dich_vu"] and k["dich_vu"] in that or khoa_ten in kho.bo_dau(k["ten"]).lower() or len(k["ten"]) > 3 and kho.bo_dau(k["ten"]).lower() in khoa_ten]
    if not cong_su.la_quan_ly(l.bo_nao, l.nguoi) and (da or not ngoai):  # chưa ai nối thẳng được thì nói thật ở dưới, nhờ Quản lý cũng vô ích
        da = [k for k in da if ket_noi.luot_dung_duoc(l, k)]  # ứng dụng họ không được dùng thì coi như chưa có, không kể tên nó ra
        if (duoc := [k for k in da if k["bat"] and k["trang_thai"] == "tot"]) and not a.get("them_tai_khoan"):
            return f"{', '.join(k['ten'] for k in duoc)}: đã nối và chạy tốt, dùng được luôn."
        cong_ung_dung.hien(l, {"nho": (da[0]["ten"] if da else kho_ung_dung.ra(trong_kho[0]["ma"])["ten"] if trong_kho else ten)[:60]})
        return CHO_QUAN_LY
    if da and a.get("them_tai_khoan"):
        cong_ung_dung.hien(l, {"them": da[0]["ma"]})
        return f"Đã hiện thẻ thêm tài khoản {da[0]['ten']} dưới câu trả lời. Bảo người dùng đặt tên cho tài khoản rồi bấm nối ở đó."
    if da:
        for k in da:
            cong_ung_dung.hien(l, {"ma": k["ma"]})
        return "\n".join(f"{k['ten']}: {'đang tắt, bấm Bật ở thẻ' if not k['bat'] else {'tot': 'đã nối và chạy tốt', 'dang_nhap': 'cần đăng nhập, bấm Đăng nhập ở thẻ', 'can_khoa': 'cần khoá, nhập ở thẻ'}.get(k['trang_thai'], 'đang lỗi, xem ở thẻ')}." for k in da) + (
            "\nThẻ đã hiện dưới câu trả lời. Muốn thêm tài khoản khác thì gọi lại với them_tai_khoan.")
    if ngoai and ngoai.get("kenh"):
        return "Kênh khách nhắn tới (Zalo OA, Zalo Bot, Zalo cá nhân, Messenger, Telegram của tiệm, Threads, khung chat website) nối ở trang Khách, thẻ Kênh, không nối ở đây. Nói người dùng mở trang đó rồi chọn kênh. Zalo OA cần " + kho_ung_dung.GOI_ZALO_OA + "; nối nick Zalo cá nhân thì Zalo có thể khoá nick. Còn tự nhắn với Zero qua Telegram thì nối ở trang Ứng dụng, dòng Nhắn với Zero qua Telegram."
    if ngoai and not a.get("dia_chi"):
        thay = ", ".join(kho_ung_dung.lay(x)["ten"] for x in ngoai["thay"])
        return (f"Chưa nối thẳng được {ngoai['ten']}. {ngoai['vi_sao']}" + (f" Nối được: {thay}. Hỏi người dùng đang dùng cái nào, rồi gọi lại với tên đó." if thay else "")
                + (f" Tài liệu của hãng: {ngoai['tai_lieu']}. Đọc nó, nói người dùng cách lấy khoá, rồi thử nối." if ngoai["tai_lieu"] else " Nói thẳng như vậy, đừng hứa."))
    if trong_kho:
        m = kho_ung_dung.ra(trong_kho[0]["ma"])
        cong_ung_dung.hien(l, {"kho": m["ma"]})
        cach = {"dang_nhap": "bấm Đăng nhập rồi cho phép ở trang của hãng", "khoa": "làm theo các bước lấy khoá ghi trên thẻ rồi dán vào ô ở đó", "lenh": "làm theo các bước ghi trên thẻ", "ma_rieng": "làm theo các bước ghi trên thẻ để lấy Client ID", "khong_khoa": "bấm Nối, không cần khoá"}[m["cach"]]
        return f"Đã hiện thẻ nối {m['ten']} dưới câu trả lời" + (f" (đi qua {m['qua']})" if m["qua"] else "") + f". Nói người dùng {cach}. {m['luu_y']}{f" Không làm được: {m['khong']}." if m['khong'] else ''} Trả lời một, hai câu, đừng chép lại các bước."
    if dia_chi := str(a.get("dia_chi") or "").strip():
        if not re.fullmatch(r"https?://[^\s?#]+", dia_chi):
            raise Loi("Địa chỉ phải là một đường https trọn vẹn, không kèm khoá.")
        cong_ung_dung.hien(l, {"dia_chi": dia_chi, "ten": ten[:40]})
        return f"Đã hiện thẻ nối {ten} dưới câu trả lời. Nói rõ địa chỉ này lấy từ đâu, rồi bảo người dùng bấm Nối ở thẻ."
    return (f"Kho không có {ten}. Tìm trên mạng xem hãng có máy chủ MCP hay tài liệu OpenAPI chính thức không, có thì gọi lại với dia_chi. Không có thì nói thẳng, kèm cách khác: lệnh curl mẫu của hãng dán vào trang Ứng dụng"
            + (", hoặc Zero tự viết bằng viet_ung_dung." if co_may(l.nguoi) else "."))


async def _viet(l, a: dict) -> str:
    if not co_may(l.nguoi):
        raise Loi("Chỉ Chủ, khi đang ngồi ở máy chạy Zero, mới nhờ Zero viết công cụ được, vì nó chạy mã trên máy này.")
    if l.thu:
        return quyen.CHAY_THU
    ten, ma_nguon = str(a["ten"]).strip()[:40], str(a["ma_nguon"])
    try:
        ast.parse(ma_nguon)
    except SyntaxError as e:
        raise Loi(f"Mã Python sai ở dòng {e.lineno}: {e.msg}.") from None
    slug = ket_noi.slug_cua(ten)
    tep = kho.goc / "bo_nao" / l.bo_nao / "ung_dung" / slug / "may.py"
    cu = ket_noi.theo_slug(l.bo_nao, slug)
    if cu and json.loads(cu["dong_lenh"]).get("command") != str(tep):
        raise Loi(f"Đã có ứng dụng khác tên {ten}.", "Đặt tên khác.")
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(ma_nguon, "utf-8", newline="")
    can = {str(k): ket_noi.CHUA_DIEN for k in a.get("khoa") or []}
    ma = cu["ma"] if cu else ket_noi.cat(l.bo_nao, {"ten": ten, "truyen": "stdio", "command": str(tep), "args": [], "bi_mat": can}, {})
    if cu:
        co = khoa.giai(cu["bi_mat"])
        kho.sua(l.bo_nao, "ket_noi", ma, bi_mat=khoa.ma_hoa({k: co.get(k) or v for k, v in can.items()}))
    kho.sua(l.bo_nao, "ket_noi", ma, bat=0)  # mã mới thì người phải bấm Bật lại, kể cả khi bản trước đang bật
    try:
        ds, ca = await _chay_ca(l.bo_nao, ma, a.get("ca_thu") or [], bool(can) and ket_noi.CHUA_DIEN in khoa.giai(kho.mot(l.bo_nao, "SELECT bi_mat FROM ket_noi WHERE ma=?", ma)["bi_mat"]).values())
    except Loi as e:
        ket_noi.ghi_trang_thai(l.bo_nao, ma, Loi(e.loi, e.cach_sua))
        raise Loi(f"Chạy thử hỏng: {e.loi}", "Sửa mã rồi gọi lại viet_ung_dung với cùng tên.") from None
    thieu = [k for k, v in khoa.giai(kho.mot(l.bo_nao, "SELECT bi_mat FROM ket_noi WHERE ma=?", ma)["bi_mat"]).items() if v == ket_noi.CHUA_DIEN]
    ket_noi.ghi_trang_thai(l.bo_nao, ma, ket_noi.CanKhoa(thieu) if thieu else None)
    cong_ung_dung.hien(l, {"ma": ma})
    l.ke("ca_thu", [*[x for x in l.vet.get("mang", {}).get("ca_thu", []) if x["ma"] != ma], {"ma": ma, "ten": ten, "ca": ca}])
    return f"{ds}\nCông cụ {ten} đang TẮT. Nói người dùng xem thẻ dưới câu trả lời{', nhập khoá' if a.get('khoa') else ''} rồi bấm Bật. Bật xong thì dùng được từ câu sau."


async def _chay_ca(bo_nao: str, ma: str, ca: list[dict], thieu_khoa: bool) -> tuple[str, list[dict]]:
    """Mở công cụ, soát lời tả, chạy ca mẫu. Sai một ca là không nhận, trừ khi sai vì chưa có khoá."""
    h, ket = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma), []
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as nk:
        try:
            async with asyncio.timeout(60), ket_noi.phien(bo_nao, h, kho.thu_muc_tep(bo_nao), nk) as s:
                cc = await ket_noi.liet_ke(s)
                doi = {c.name for c in cc if quyen.lam_that(c.name) or quyen.nen_hoi_truoc(c.name, "", None, None)}
                for g in ca[:12]:
                    if g["viec"] in doi:
                        ket.append({"viec": g["viec"], "vao": g.get("tham_so") or {}, "ra": "không chạy thử vì việc này làm đổi dữ liệu thật", "dat": None})
                        continue
                    kq = await s.call_tool(g["viec"], g.get("tham_so") or {})
                    ra = " ".join(k.text for k in kq.content if isinstance(k, mt.TextContent))[:1500]
                    can_co = [str(x) for x in g.get("phai_co") or []]
                    ket.append({"viec": g["viec"], "vao": g.get("tham_so") or {}, "ra": ra, "phai_co": can_co, "dat": bool(can_co) and all(" ".join(x.lower().split()) in " ".join(ra.lower().split()) for x in can_co)})
        except Exception as e:
            nk.seek(0)
            raise Loi(nk.read()[-1500:].strip() or f"{type(ket_noi.goc_loi(e)).__name__}: {ket_noi.goc_loi(e)}") from e
    if not cc:
        raise Loi("Công cụ chạy nhưng không có việc nào.")
    if thieu := [c.name for c in cc if not all(x in kho.bo_dau(c.description or "") for x in ("dung khi", "khong dung"))]:
        raise Loi(f"Lời tả của {', '.join(thieu)} chưa nói rõ lúc nào dùng.", "Thêm \"Dùng khi ...\" và \"Không dùng khi ...\" vào lời tả của hàm.")
    if chua := [c.name for c in cc if c.name not in doi and c.name not in {k["viec"] for k in ket}]:
        raise Loi(f"Chưa có câu thử cho {', '.join(chua)}.")
    sai = [k for k in ket if k["dat"] is False]
    if sai and not thieu_khoa:
        raise Loi("Sai câu thử. " + " ".join(f"{k['viec']}({json.dumps(k['vao'], ensure_ascii=False)}) phải có {k['phai_co']} mà ra: {k['ra'][:400]}" for k in sai), "Xem công thức hay ca mẫu sai rồi sửa đúng chỗ sai.")
    ket_noi.luu_cong_cu(bo_nao, ma, cc)
    dong = [f"- {k['viec']} {json.dumps(k['vao'], ensure_ascii=False)}: {k['ra'][:300]}" for k in ket]
    return f"Chạy được, có {len(cc)} việc: {', '.join(c.name for c in cc)}. Ca mẫu đúng {sum(bool(k['dat']) for k in ket)} trên {sum(k['dat'] is not None for k in ket)}{', phần sai có thể do chưa có khoá' if sai else ''}.\n" + "\n".join(dong), ket


async def chay_nen() -> None:
    await asyncio.gather(duong_mcp.chay(), hinh_ung_dung.chay_nen())


# ---------- đường web ----------
def _hinh(ra: tuple[str, bytes] | None, giu: bool) -> Response:
    """Chưa có logo thì trả trống, không phải lỗi: trang giữ ô chữ cái."""
    dau = {**hinh_ung_dung.AN_TOAN, "Cache-Control": "private, max-age=31536000, immutable" if ra and giu else "private, max-age=300" if ra else "no-store"}
    return Response(ra[1], media_type=ra[0], headers=dau) if ra else Response(status_code=204, headers=dau)


@router.get("/api/ung-dung/hinh/{ma}")
def hinh_kho(ma: str, v: str = "", _: dict = Depends(ai)):
    if ma not in hinh_ung_dung.nguon():
        raise Loi("Kho không có ứng dụng này.", ma=404)
    return _hinh(hinh_ung_dung.cat_san(f"kho:{ma}"), bool(v))


@router.get("/api/ung-dung/hinh-theo-ten/{slug}")
def hinh_theo_ten(slug: str, b: str = Depends(bo)):
    return _hinh(hinh_ung_dung.theo_slug(b, slug), False)


@router.get("/api/ket-noi/{ma}/hinh")
def hinh_ket_noi(ma: str, v: str = "", b: str = Depends(bo)):
    return _hinh(hinh_ung_dung.cua(b, ma), bool(v))


@router.get("/api/ung-dung/kho")
async def ds_kho(b: str = Depends(bo)) -> list[dict]:
    hinh_ung_dung.bu(b)
    co_ma = bool(dang_nhap.khach_chung(b, dang_nhap.GOOGLE))
    return [{**kho_ung_dung.ra(m["ma"]), "ve": dang_nhap.dia_chi_ve(), "co_ma": co_ma, "hinh": hinh_ung_dung.dia_chi_kho(m["ma"])} for m in kho_ung_dung.KHO]


@router.get("/api/ung-dung/ngoai-kho")
def ngoai_kho(_: dict = Depends(ai)) -> dict:
    """Kênh khách nhắn tới (nối ở trang Khách) và ứng dụng chưa nối thẳng được, để ô tìm nói thật thay vì trống."""
    return {"kenh": {ma: {"mo_ta": mo_ta, "luu_y": luu_y, "ten_khac": ten_khac, "hinh": hinh_ung_dung.dia_chi_kho(ma) if ma in hinh_ung_dung.nguon() else ""} for ma, (mo_ta, luu_y, ten_khac) in kho_ung_dung.KENH.items()},
            "chua": [{k: c[k] for k in ("ma", "ten", "vi_sao", "thay", "tai_lieu", "ten_khac")} | {"hinh": hinh_ung_dung.dia_chi_kho(c["ma"])} for c in kho_ung_dung.CHUA]}


@router.post("/api/ung-dung/kho/{ma}")
async def noi_tu_kho(ma: str, khoa_: dict[str, str] | None = Body(None, embed=True, alias="khoa"), ten: str | None = tuy(), thang: bool | None = tuy(), ban: int | None = tuy(), n: dict = Depends(quan), b: str = Depends(bo)):
    if not kho_ung_dung.lay(ma):
        raise Loi("Kho không có ứng dụng này.", ma=404)
    m = kho_ung_dung.that(ma, bool(thang))
    ket_noi.chi_o_da_khai(khoa_ or {}, [k for k, _, _ in m["khoa"]])
    if not co_may(n):
        ket_noi.khong_bien_may(*(khoa_ or {}).values())
    bm = {k: kho_ung_dung.boc(m["ma"], k, v.strip()) for k, v in (khoa_ or {}).items() if v.strip()}
    if m.get("api"):
        muc = {**copy.deepcopy(m["api"]), "bi_mat": {} if m["cach"] == "khong_khoa" else {k: "" for k, _, _ in m["khoa"]}}
    else:
        cac = m.get("ban") or ((m["ten"], m["url"]),)
        muc = ket_noi.hieu(m.get("lenh") or cac[ban if ban and 0 < ban < len(cac) else 0][1])[0]
    return await ket_noi.them_muc(b, {**muc, "ten": (ten or m["ten"]).strip()}, bm, m["ma"])


@router.patch("/api/ket-noi/{ma}/quyen")
def dat_quyen(ma: str, muc: str | None = tuy(), chi_dinh: bool | None = tuy(), ai_: list[str] | None = Body(None, embed=True, alias="ai"), duoc: bool | None = tuy(), n: dict = Depends(quan), b: str = Depends(bo)):
    """Nấc của ứng dụng, và ai dùng được: `chi_dinh` rồi thêm bớt từng `ai` = ["nguoi" hay "chuyen_gia", mã]."""
    return ket_noi.dat_quyen(b, n, ma, muc, chi_dinh, ai_, duoc)


@router.get("/api/ket-noi/ai")
def ai_chon_duoc(_: dict = Depends(quan), b: str = Depends(bo)):
    """Người, chuyên gia, và bot khách có dùng ứng dụng, để chọn ai dùng được. `ung_dung` của bot: các ứng dụng nó được chọn để tra, xem mảng bot_tra."""
    return {"nguoi": kho.doc("", "SELECT n.ma, n.ten, n.la_chu FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=? ORDER BY n.la_chu DESC, n.luc, n.rowid", b),
            "chuyen_gia": [cong_su.gon(b, c["ma"]) for c in cong_su.danh_sach(b)],
            "bot": [{"ma": x["ma"], "ten": x["ten"], "ung_dung": json.loads(x["ud"])} for x in kho.doc(b, "SELECT x.ma, x.ten, json_group_array(DISTINCT n.dat ->> '$.ung_dung') ud FROM bk_bot x JOIN bt_nguon n ON n.bot=x.ma AND n.kieu IN ('mon', 'don') WHERE x.xoa=0 GROUP BY x.ma")]}


@router.get("/api/chuyen-gia/{ma}/ung-dung")
def cua_chuyen_gia(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Ứng dụng nào mở cho chuyên gia này."""
    quan_ = cong_su.la_quan_ly(b, n)
    return [{**{k: h[k] for k in ("ma", "ten", "muc")}, "chi_dinh": bool(h["chi_dinh"]), "duoc": ket_noi.duoc_dung(b, h, {"la_chu": 1}, [ma]), **hinh_ung_dung.dia_chi(b, h)}
            for h in kho.doc(b, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY rowid") if quan_ or ket_noi.duoc_dung(b, h, n)]


@router.get("/api/ung-dung/nho")
def cac_loi_nho(_: dict = Depends(quan), b: str = Depends(bo)):
    """Ai đang nhờ nối hay mở ứng dụng nào."""
    ten = {n["ma"]: n["ten"] for n in kho.doc("", "SELECT ma, ten FROM nguoi")}
    return [{"nguoi": x["nguoi"], "ai": ten[x["nguoi"]], "ten": x["ten"], "slug": x["slug"], "da_noi": bool(ket_noi.theo_slug(b, x["slug"]))} for x in kho.doc(b, "SELECT * FROM ud_nho WHERE chan=0 ORDER BY rowid") if x["nguoi"] in ten]


@router.post("/api/ung-dung/nho")
def nho_quan_ly(ten: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Người thường nhờ nối hay mở một ứng dụng. Đang đợi trả lời thì nhờ lại không báo thêm."""
    if cong_su.la_quan_ly(b, n):
        raise Loi("Quản lý thì nối được luôn, không phải nhờ ai.")
    if not (ten := " ".join(ten.split())[:60]):
        raise Loi("Chưa có tên ứng dụng.")
    slug = ket_noi.slug_cua(ten)
    if cu := kho.mot(b, "SELECT chan FROM ud_nho WHERE nguoi=? AND slug=?", n["ma"], slug):
        if cu["chan"]:
            raise Loi(f"Quản lý đã trả lời là không dùng {ten}.", "Cần lắm thì nói thẳng với họ.", 409)
        return {}
    kho.them(b, "ud_nho", nguoi=n["ma"], slug=slug, ten=ten, luc=kho.bay_gio())
    cong_su.bao_quan_ly(b, n, f"{n['ten']} nhờ nối ứng dụng {ten}", "Mở trang Ứng dụng để trả lời.", viec="ung-dung/", gop=f"nho-noi/{n['ma']}/{slug}")
    return {}


@router.post("/api/ung-dung/nho/{nguoi_}/{slug}")
def dap_loi_nho(nguoi_: str, slug: str, dap: str = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    """dong_y: ứng dụng đã nối và đang chọn từng người thì thêm người này. khong: họ nhờ lại được. chan: đừng hỏi lại."""
    x = kho.mot(b, "SELECT * FROM ud_nho WHERE nguoi=? AND slug=? AND chan=0", nguoi_, slug)
    if not x or dap not in ("dong_y", "khong", "chan"):
        raise Loi("Lời nhờ này không còn.", ma=404)
    h = ket_noi.theo_slug(b, slug)
    if dap == "dong_y" and h and h["chi_dinh"]:
        ket_noi.dat_quyen(b, n, h["ma"], ai=["nguoi", nguoi_], duoc=True)
    kho.ghi(b, *(("UPDATE ud_nho SET chan=1 WHERE nguoi=? AND slug=?",) if dap == "chan" else ("DELETE FROM ud_nho WHERE nguoi=? AND slug=?",)), nguoi_, slug)
    bao.gui(b, nguoi_, "ket_qua", f"Dùng được {x['ten']} rồi" if dap == "dong_y" else f"Chưa dùng {x['ten']}", "Nhờ Zero trong chat là được." if dap == "dong_y" else f"{n['ten']} đã trả lời là không.", viec="ung-dung/")
    return cac_loi_nho(n, b)


@router.post("/api/ket-noi/{ma}/tai-khoan")
async def them_tai_khoan(ma: str, ten: str = can(), _: dict = Depends(quan), b: str = Depends(bo)):
    return await ket_noi.them_tai_khoan(b, ma, ten)


@router.post("/api/ket-noi/{ma}/dang-nhap")
async def mo_dang_nhap(ma: str, client_id: str | None = tuy(), client_secret: str | None = tuy(), cho_sua: bool | None = tuy(), _: dict = Depends(quan), b: str = Depends(bo)):
    return {"url": await dang_nhap.bat_dau(b, ma, client_id or "", client_secret or "", bool(cho_sua))}


@router.get(dang_nhap.DUONG_VE)
async def dang_nhap_ve(state: str = "", code: str = "", iss: str = "", error: str = "", error_description: str = ""):
    try:
        chu, tot = await dang_nhap.ve(state, code, iss, error, error_description)
    except Loi as e:
        chu, tot = f"{e.loi} {e.cach_sua or ''}", False
    return HTMLResponse(_TRANG.format(tieu_de="Đã đăng nhập" if tot else "Chưa nối được", chu=html.escape(chu), dong="setTimeout(() => close(), 1500)" if tot else ""),
                        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})


_TRANG = """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{tieu_de}</title><link rel="stylesheet" href="/web/mau.css">
<style>body{{margin:0;min-height:100dvh;display:grid;place-items:center;padding:16px;box-sizing:border-box;background:var(--bg);color:var(--text);font:16px/1.6 var(--font)}}main{{max-width:420px;text-align:center}}h1{{font-size:20px;margin:0 0 8px}}p{{margin:0;overflow-wrap:anywhere}}</style>
<main><h1>{tieu_de}</h1><p>{chu}</p></main><script>history.replaceState(null, "", location.pathname);{dong}</script></html>"""
