"""Nút "Kiểm tra kết nối" ở trang Ứng dụng: đọc thử một việc chỉ xem ở từng ứng dụng, từng tài khoản. Hãng cho xem danh sách việc cả khi đã hết lượt hay đã gỡ quyền, nên chỉ nối tới thì chưa biết có dùng được không.

Cổng nối nhiều ứng dụng (Composio) thì hỏi từng ứng dụng bên trong. Nội dung đọc được bỏ đi ngay, chỉ giữ kết quả và giờ kiểm."""

import asyncio
import json
import re
from typing import Literal, NamedTuple

import mcp.types as mt
from fastapi import APIRouter, Depends

from .. import cong_ung_dung, ket_noi, kho, khoa, nhat_ky, quyen
from ..duong import bo, quan
from ..loi import Loi

BANG = [
    """CREATE TABLE ud_kiem(ket_noi TEXT NOT NULL REFERENCES ket_noi(ma) ON DELETE CASCADE, ten TEXT NOT NULL, tai_khoan TEXT NOT NULL, kq TEXT NOT NULL, trang_thai TEXT NOT NULL, luc TEXT NOT NULL,
    PRIMARY KEY(ket_noi, ten, tai_khoan))"""
]
# ten, tai_khoan: ứng dụng và tài khoản nằm trong một cổng, trống là chính ứng dụng đó. trang_thai: của ứng dụng lúc kiểm, đổi rồi thì kết quả này cũ
CHO = 60  # giây cho một ứng dụng
Kq = Literal["duoc", "dang_nhap", "het_luot", "thieu_quyen", "khong_noi", "chua_ro"]
router = APIRouter()


class Dong(NamedTuple):
    ten: str
    tai_khoan: str
    kq: Kq


# Hết lượt xét trước: nhiều hãng trả "403 quota exceeded". Thiếu quyền xét trước đăng nhập: "authorized but insufficient scope"
_LY_DO: tuple[tuple[Kq, str], ...] = (
    (
        "het_luot",
        r"\b429\b|quota|rate.?limit|too many requests|limit (?:exceeded|reached)|(?:reached|exceeded|hit) (?:your|the) .{0,40}limit|out of credits|hết lượt|vượt hạn mức",
    ),
    ("thieu_quyen", r"\b403\b|forbidden|insufficient|permission|scope|not allowed|access denied|không có quyền|thiếu quyền|thêm quyền"),
    (
        "dang_nhap",
        r"\b401\b|unauthori[sz]ed|unauthenticated|invalid.?(?:grant|token|credentials|api.?key)|(?:token|session|credentials?|login|connection) .{0,30}(?:expired|revoked|invalid)|expired token|re-?authenticate|re-?connect|no active connection|not connected|đăng nhập|hết hạn|thu hồi",
    ),
)


def xep(loi: str) -> Kq:
    """Lời báo lỗi của hãng thành một trong các kết quả người đọc hiểu."""
    return next((kq for kq, mau in _LY_DO if re.search(mau, loi, re.I)), "chua_ro")


def _doc(kq: mt.CallToolResult) -> tuple[dict, str]:
    """(thân JSON, lời báo lỗi). Có hãng báo lỗi trong thân mà vẫn đánh dấu là thành công."""
    chu = "\n".join(k.text for k in kq.content if isinstance(k, mt.TextContent))
    try:
        d = kq.structuredContent or json.loads(chu)
    except ValueError:
        d = {}
    d = d if isinstance(d, dict) else {}
    hong = (
        kq.isError
        or d.get("successful") is False
        or d.get("success") is False
        or d.get("ok") is False
        or bool(d.get("error"))
        and not d.get("data")
    )
    return d, str(d.get("error") or chu or "lỗi") if hong else ""


def _viec_thu(ds: list[mt.Tool], ung_dung: str) -> mt.Tool | None:
    """Một việc chắc chắn chỉ xem và không đòi tham số nào."""
    return next((t for t in ds if not (t.inputSchema or {}).get("required") and quyen.chac_xem(*ket_noi.khai(t), ung_dung)), None)


async def _mot(bo_nao: str, h: dict) -> list[Dong]:
    k = await ket_noi.thu(bo_nao, h["ma"])
    if k["trang_thai"] != "tot":
        thieu = (k["hong"] or {}).get("sao") == "thiếu quyền"
        return [
            Dong(
                "",
                "",
                "thieu_quyen"
                if thieu
                else "dang_nhap"
                if k["trang_thai"] in ("dang_nhap", "can_khoa")
                else "het_luot"
                if xep(k["loi"] or "") == "het_luot"
                else "khong_noi",
            )
        ]
    app = cong_ung_dung.UngDung(bo_nao, ket_noi.slug_cua(h["ten"]), kho.thu_muc_tep(bo_nao))
    try:
        ds = await app.cong_cu()
        if {TIM, CHAY} <= {t.name for t in ds}:
            return await _trong_cong(bo_nao, h["ma"], app, ds)
        if not (viec := _viec_thu(ds, f"{h['ten']} {h['dich_vu']}")):
            return [Dong("", "", "chua_ro")]
        _, loi = _doc(await app.goi(viec.name, {}, dem=False))
        return [Dong("", "", xep(loi) if loi else "duoc")]
    finally:
        await app.dong()


# ---------- cổng nối nhiều ứng dụng ----------
# Khuôn theo tài liệu của Composio, xem ngày 31/12/2026: docs.composio.dev/reference/meta-tools. COMPOSIO_MANAGE_CONNECTIONS thì không dùng: hỏi tới ứng dụng chưa nối là nó tự mở lời xin đăng nhập
TIM, CHAY = "COMPOSIO_SEARCH_TOOLS", "COMPOSIO_MULTI_EXECUTE_TOOL"
HAY = {
    "gmail": "Gmail",
    "googlecalendar": "Google Calendar",
    "googledrive": "Google Drive",
    "googlesheets": "Google Sheets",
    "googledocs": "Google Docs",
    "googletasks": "Google Tasks",
    "outlook": "Outlook",
    "notion": "Notion",
    "slack": "Slack",
    "facebook": "Facebook",
    "instagram": "Instagram",
    "youtube": "YouTube",
    "github": "GitHub",
    "airtable": "Airtable",
    "trello": "Trello",
    "asana": "Asana",
    "hubspot": "HubSpot",
    "canva": "Canva",
    "dropbox": "Dropbox",
    "zoom": "Zoom",
}


def _da_dung(bo_nao: str, ma: str) -> set[str]:
    """Ứng dụng từng thấy đang nối ở lần kiểm trước, hay từng được gọi trong cuộc trò chuyện: nay mất nối thì là hỏng, không phải chưa nối bao giờ."""
    goi = kho.doc(bo_nao, "SELECT cac_buoc FROM tin WHERE instr(cac_buoc, ?) ORDER BY rowid DESC LIMIT 200", CHAY)
    return {x["ten"] for x in kho.doc(bo_nao, "SELECT ten FROM ud_kiem WHERE ket_noi=? AND ten<>''", ma)} | {
        s.lower() for x in goi for s in re.findall(r"tool_slug\W+([A-Z0-9]+)_", x["cac_buoc"])
    } - {"composio"}


def _cac_tai_khoan(tt: dict) -> list[dict]:
    """Các tài khoản của một ứng dụng trong cổng: {goi: tên để chỉ đích danh lúc gọi, ten, hong}. Cổng không kê thì là một tài khoản."""
    ds = tt.get("accounts") or (tt.get("connection_details") or {}).get("accounts") or []
    ten = lambda a: next((str(a[k]) for k in ("alias", "name", "email", "account", "id") if a.get(k)), "")  # noqa: E731
    ra = [
        {
            "goi": str(a.get("account") or a.get("alias") or a.get("name") or a.get("id") or ""),
            "ten": ten(a),
            "hong": str(a.get("status") or "ACTIVE").upper() not in ("ACTIVE", "CONNECTED"),
        }
        for a in ds
        if isinstance(a, dict)
    ]
    return ra or [{"goi": "", "ten": ten(tt.get("current_user_info") or {}), "hong": not tt.get("has_active_connection")}]


async def _trong_cong(bo_nao: str, ma: str, app: "cong_ung_dung.UngDung", ds: list[mt.Tool]) -> list[Dong]:
    da_dung = _da_dung(bo_nao, ma)
    ten = {**{x: x.capitalize() for x in sorted(da_dung)}, **HAY}
    d, loi = _doc(
        await app.goi(
            TIM,
            {"queries": [{"use_case": f"List items in {t}, read only"} for t in ten.values()], "session": {"generate_id": True}},
            dem=False,
        )
    )
    if loi:
        return [Dong("", "", xep(loi))]
    d = d.get("data") or d
    khuon = {
        s: mt.Tool(
            name=s,
            description=str(k.get("description") or ""),
            inputSchema=k.get("input_schema") or k.get("inputSchema") or k.get("input_parameters") or {"required": ["?"]},
        )
        for s, k in (d.get("tool_schemas") or {}).items()
        if isinstance(k, dict)
    }
    khai = next(t for t in ds if t.name == CHAY).inputSchema
    chon_duoc = "account" in ((((khai.get("properties") or {}).get("tools") or {}).get("items") or {}).get("properties") or {})
    ra, goi = [], []
    for tt in d.get("toolkit_connection_statuses") or []:
        x = str(tt.get("toolkit") or "").lower()
        if not x or not tt.get("has_active_connection") and x not in da_dung:
            continue
        viec = _viec_thu([t for s, t in khuon.items() if s.lower().startswith(x + "_")], x)
        tk = _cac_tai_khoan(tt)
        for a in tk:
            if a["hong"]:
                ra.append(Dong(x, a["ten"], "dang_nhap"))
            elif not viec or len(tk) > 1 and not chon_duoc:
                ra.append(Dong(x, a["ten"], "chua_ro"))
            else:
                goi.append(
                    (
                        Dong(x, a["ten"], "duoc"),
                        {"tool_slug": viec.name, "arguments": {}, **({"account": a["goi"]} if chon_duoc and a["goi"] else {})},
                    )
                )
    if goi:
        d, loi = _doc(await app.goi(CHAY, {"tools": [g for _, g in goi], "sync_response_to_workbench": False}, dem=False))
        cac = {x.get("index", i): x for i, x in enumerate((d.get("data") or d).get("results") or [])}
        dau = min(cac, default=0)  # có nơi đếm từ 0, có nơi đếm từ 1
        for i, (dong, _) in enumerate(goi):
            x = cac.get(i + dau)
            hong = (
                loi or "không thấy kết quả"
                if x is None
                else x.get("error") or ((x.get("response") or {}).get("successful") is False and x["response"].get("error"))
            )
            ra.append(dong._replace(kq=xep(str(hong))) if hong else dong)
    return sorted(ra) or [Dong("", "", "chua_ro")]


# ---------- đường web ----------
async def _kiem(bo_nao: str, h: dict) -> None:
    try:
        ds = await asyncio.wait_for(_mot(bo_nao, h), CHO)
    except (Loi, TimeoutError) as e:
        k = kho.mot(bo_nao, "SELECT trang_thai FROM ket_noi WHERE ma=?", h["ma"])
        ds = [
            Dong(
                "",
                "",
                "dang_nhap"
                if k and k["trang_thai"] in ("dang_nhap", "can_khoa") and xep(getattr(e, "loi", "")) != "thieu_quyen"
                else xep(e.loi)
                if isinstance(e, Loi)
                else "khong_noi",
            )
        ]
    except Exception:
        nhat_ky.log.exception("Kiểm %s hỏng", h["ten"])
        ds = [Dong("", "", "khong_noi")]
    with kho.mo(bo_nao) as con:
        if not (k := con.execute("SELECT trang_thai FROM ket_noi WHERE ma=?", (h["ma"],)).fetchone()):  # vừa gỡ
            return
        con.execute("DELETE FROM ud_kiem WHERE ket_noi=?", (h["ma"],))
        con.executemany(
            "INSERT OR REPLACE INTO ud_kiem(ket_noi, ten, tai_khoan, kq, trang_thai, luc) VALUES(?,?,?,?,?,?)",
            [(h["ma"], d.ten, khoa.che(d.tai_khoan, ket_noi.bi_mat_cua(h)), d.kq, k["trang_thai"], kho.bay_gio()) for d in ds],
        )


@router.get("/api/ung-dung/kiem")
def ket_qua(_: dict = Depends(quan), b: str = Depends(bo)) -> dict[str, list[dict]]:
    """Kết quả gần nhất theo mã ứng dụng."""
    ra: dict[str, list[dict]] = {}
    for x in kho.doc(
        b,
        "SELECT u.* FROM ud_kiem u JOIN ket_noi k ON k.ma=u.ket_noi AND k.trang_thai=u.trang_thai WHERE k.bat=1 ORDER BY u.ten, u.tai_khoan",
    ):
        ra.setdefault(x["ket_noi"], []).append(
            {"ten": HAY.get(x["ten"], x["ten"].capitalize()), "tai_khoan": x["tai_khoan"], "kq": x["kq"], "luc": x["luc"]}
        )
    return ra


@router.post("/api/ung-dung/kiem")
async def kiem(_: dict = Depends(quan), b: str = Depends(bo)) -> dict[str, list[dict]]:
    await asyncio.gather(*(_kiem(b, h) for h in kho.doc(b, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY rowid")))
    return ket_qua(_, b)
