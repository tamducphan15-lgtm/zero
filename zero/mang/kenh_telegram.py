"""Kênh Telegram cho khách: một bot riêng để khách nhắn, khác bot nói chuyện với người trong nhà (`tg_bot.py`). Hai bên dùng chung phần gọi API ở `telegram.py`.

Chỉ nhận chat riêng. Bot trong nhóm khách chưa làm."""

import asyncio
import io
import tempfile
from pathlib import Path

from .. import kho, telegram
from ..kenh import Den, Kenh, Noi
from ..loi import Loi

LOAI = {
    "voice": "tin thoại",
    "audio": "tệp tiếng",
    "video": "video",
    "video_note": "video",
    "document": "tệp",
    "sticker": "nhãn dán",
    "animation": "ảnh động",
    "location": "vị trí",
}
DO_NHANH = 25  # giây máy chủ giữ máy khi chưa có tin


async def _goi(token: str, phuong: str, tep=None, **ts):
    try:
        async with telegram.may_goi() as may:
            return await telegram.goi(may, token, phuong, tep=tep, **ts)
    except telegram.MatMang as e:
        raise Loi(f"Không tới được Telegram ({e}).", "Kiểm tra mạng của máy.", 503, "mang") from None
    except telegram.TuChoi as e:
        if e.ma in (401, 404):
            raise Loi("Telegram không nhận mã của bot này.", "Vào BotFather lấy mã mới (token) rồi dán lại.") from None
        if e.ma == 409:
            raise Loi(
                "Bot này đang bị chương trình khác dùng nên Zero không nhận được tin khách.",
                "Tắt chương trình kia rồi bật lại kênh, hoặc tạo bot mới riêng cho khách.",
                409,
            ) from None
        if e.ma == 403:
            raise Loi("Khách đã chặn bot nên tin không tới được.") from None
        raise Loi(f"{e}.") from None


def _den(m: dict) -> Den | None:
    if m["chat"]["type"] != "private":
        return None
    ai, chu = m.get("from") or {}, m.get("text") or m.get("caption") or ""
    if chu.startswith("/start"):
        chu = "[Khách vừa mở cuộc chat]"
    if c := m.get("contact"):
        chu = f"Số điện thoại của em: {c['phone_number']}"
    if khac := next((ten for k, ten in LOAI.items() if k in m), ""):
        chu = f"[Khách gửi {khac}{' ' + m['sticker']['emoji'] if m.get('sticker', {}).get('emoji') else ''}]" + (f"\n{chu}" if chu else "")
    return Den(
        str(m["chat"]["id"]),
        str(m["message_id"]),
        chu,
        " ".join(filter(None, (ai.get("first_name"), ai.get("last_name")))),
        anh=[m["photo"][-1]["file_id"]] if m.get("photo") else [],
        luc=m["date"],
    )


class Telegram(Kenh):
    ma, ten, tran, hinh = "telegram", "Telegram", 4000, "telegram"
    o = [("token", "Mã của bot", "BotFather gọi là token, dạng 1234567890:AAF...")]
    cac_buoc = [
        "Mở Telegram, tìm BotFather, gõ /newbot rồi đặt tên bot theo tên tiệm.",
        "Chép mã của bot (token) BotFather vừa gửi, dán vào ô dưới.",
        "Dùng bot mới, đừng dùng bot đang nói chuyện với người trong nhà.",
    ]

    async def kiem(self, bi_mat: dict) -> dict:
        toi = await _goi(bi_mat["token"], "getMe")
        if any((b := telegram.cua(bo)) and b["ma"] == str(toi["id"]) for bo in kho.moi_bo_nao()):
            raise Loi("Bot này đang nói chuyện với người trong nhà.", "Tạo một bot mới ở BotFather để dành cho khách.", 409)
        if (await _goi(bi_mat["token"], "getWebhookInfo")).get("url"):
            raise Loi("Bot này đang gắn với một dịch vụ khác, Zero không giành.", "Tạo bot mới ở BotFather.", 409)
        return {"ngoai": toi["id"], "ten": f"{toi.get('first_name') or 'Bot'} (@{toi.get('username')})"}

    async def song(self, n: Noi, nhan) -> None:
        trung = 0
        while True:
            moc = (kho.mot(n.bo_nao, "SELECT moc ->> '$.tu' tu FROM kh_kenh WHERE ma=?", n.ma) or {}).get("tu")
            try:
                ds = await _goi(
                    n.bi_mat["token"],
                    "getUpdates",
                    timeout=DO_NHANH,
                    cho=DO_NHANH + 15,
                    allowed_updates=["message"],
                    **({"offset": moc} if moc else {}),
                )
            except Loi as e:
                trung += e.ma == 409
                if e.ma != 409 or trung > 2:  # vừa mở lại thì lượt nghe cũ còn treo ở Telegram một lát
                    raise
                await asyncio.sleep(3)
                continue
            trung = 0
            for u in ds:
                if u.get("message") and (t := _den(u["message"])):
                    await nhan(t)
            if ds:
                kho.ghi(n.bo_nao, "UPDATE kh_kenh SET moc=json_set(moc, '$.tu', ?) WHERE ma=?", ds[-1]["update_id"] + 1, n.ma)

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        return str(
            (await _goi(n.bi_mat["token"], "sendMessage", chat_id=cuoc, text=chu, link_preview_options={"is_disabled": True}))["message_id"]
        )

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        return str((await _goi(n.bi_mat["token"], "sendPhoto", tep={"photo": (ten, io.BytesIO(du))}, chat_id=cuoc))["message_id"])

    async def tai(self, n: Noi, anh: str) -> bytes:
        duong = (await _goi(n.bi_mat["token"], "getFile", file_id=anh))["file_path"]
        with tempfile.TemporaryDirectory(prefix="zero-") as tam:
            p = Path(tam) / "anh"
            try:
                async with telegram.may_goi() as may:
                    await telegram.tai(may, n.bi_mat["token"], duong, p)
            except (telegram.MatMang, telegram.TuChoi):
                raise Loi("Telegram không đưa ảnh.") from None
            return p.read_bytes()


KENH = Telegram()
