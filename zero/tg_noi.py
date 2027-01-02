"""Nối, gỡ bot Telegram: kiểm token, xem có ai đang dùng, rồi bật vòng chạy. Sổ sách ở `telegram.py`, vòng chạy ở `tg_bot.py`."""

import re

import httpx

from . import kho, khoa, nguoi, nhat_ky, telegram, tg_bot
from .loi import Loi


def ra(bo_nao: str) -> dict:
    b, dang = telegram.cua(bo_nao), tg_bot.dang_mo.get(bo_nao)
    if b:
        b = {**{k: b[k] for k in ("ten", "ten_dung", "trang_thai", "loi", "cach_sua")}}
        if b["trang_thai"] == "tot" and dang and dang.mat_mang:
            b |= {"trang_thai": "mat_mang", "loi": "Không tới được Telegram, Zero đang tự nối lại.", "cach_sua": None}
    ds = kho.doc(bo_nao, "SELECT ma, nguoi, ten, ten_dung, luc FROM tg_nguoi ORDER BY rowid")
    return {
        "bot": b,
        "nguoi": [{**{k: v for k, v in d.items() if k != "nguoi"}, "nguoi": (nguoi.theo_ma(d["nguoi"]) or {}).get("ten", "")} for d in ds],
    }


async def noi(bo_nao: str, dan_vao: str) -> dict:
    """Nối bot bằng token. Dán nguyên tin nhắn của BotFather cũng được. Bot đã có chỗ khác dùng thì từ chối, không giành."""
    m = re.search(r"(\d{5,}):[\w-]{25,}", dan_vao or "")
    if not m:
        raise Loi(
            "Trong chữ vừa dán không có token.",
            "Token có dạng 1234567890:AAF... Chép nguyên tin nhắn BotFather gửi rồi dán vào đây cũng được.",
        )
    token, ma = m[0], m[1]
    if any(ma == b["ma"] for bo in kho.moi_bo_nao() if bo != bo_nao and (b := telegram.cua(bo))):
        raise Loi("Bot này đang dùng cho trợ lý khác.", telegram.TAO_MOI, 409)
    cu = telegram.cua(bo_nao)
    try:
        async with telegram.may_goi() as may:
            toi = await telegram.goi(may, token, "getMe")
            if not (cu and cu["ma"] == ma and cu["trang_thai"] == "tot"):
                await _xem_co_ai_dung(may, token)
            await tg_bot.dat_lenh(may, token)
    except telegram.MatMang as e:
        raise Loi(f"Không tới được Telegram ({e}).", "Kiểm tra mạng của máy rồi thử lại.", 503) from None
    except telegram.TuChoi as e:
        if e.ma in (401, 404):
            raise Loi("Telegram không nhận token này.", "Chép lại token trong tin nhắn của BotFather, đủ cả phần số và phần chữ.") from None
        raise Loi(f"{e}.", "Thử lại sau một phút.", 503) from None
    await tg_bot.tat(bo_nao)
    with kho.mo(bo_nao) as con:
        if cu and cu["ma"] != ma:
            telegram._xoa_het(con)  # bot khác thì người cũ chưa bấm Start với nó, nhắn cũng không tới
        con.execute(
            """INSERT INTO tg_bot(ma, ten, ten_dung, bi_mat, luc) VALUES(?,?,?,?,?) ON CONFLICT(ma) DO UPDATE SET ten=excluded.ten, ten_dung=excluded.ten_dung,
            bi_mat=excluded.bi_mat, trang_thai='tot', loi=NULL, cach_sua=NULL""",
            (ma, toi.get("first_name") or "", toi.get("username") or "", khoa.ma_hoa({"token": token}), kho.bay_gio()),
        )
    nhat_ky.ghi(bo_nao, "Nối Telegram", f"@{toi.get('username')}")
    tg_bot.mo(bo_nao)
    return ra(bo_nao)


async def _xem_co_ai_dung(may: httpx.AsyncClient, token: str) -> None:
    """Telegram chỉ cho một chỗ nghe. Chỗ gọi sau đá chỗ gọi trước, nên phải giữ máy một lúc: có chương trình khác thì nó gọi lại và ta bị đá."""
    if (await telegram.goi(may, token, "getWebhookInfo")).get("url"):
        raise Loi("Bot này đang gắn với một dịch vụ khác (webhook), Zero không giành.", telegram.TAO_MOI, 409)
    try:
        await telegram.goi(
            may, token, "getUpdates", timeout=telegram.DO_GIANH, cho=telegram.DO_GIANH + 15
        )  # không gửi offset nên không nuốt tin nào
    except telegram.TuChoi as e:
        if e.ma == 409:
            raise Loi("Bot này đang được chương trình khác dùng.", telegram.TAO_MOI, 409) from None
        raise


async def noi_lai(bo_nao: str) -> dict:
    """Bấm Thử lại khi bot bị trùng hay hỏng."""
    if not (b := telegram.cua(bo_nao)):
        raise Loi("Chưa nối bot nào.", ma=404)
    return await noi(bo_nao, telegram.token_cua(b))


async def go(bo_nao: str) -> None:
    await tg_bot.tat(bo_nao)
    with kho.mo(bo_nao) as con:
        telegram._xoa_het(con)
    nhat_ky.ghi(bo_nao, "Gỡ Telegram")
