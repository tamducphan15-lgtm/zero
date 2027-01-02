"""Kênh Zalo Bot, đường chính thức cho bot của Zalo: một danh tính riêng, không sợ khoá nick, chỉ thấy tin khách nhắn thẳng cho bot. Không cần mở Zero ra ngoài."""

import os

import httpx

from .. import kenh
from ..kenh import Den, Kenh, Noi
from ..loi import Loi

GOC = "https://bot-api.zaloplatforms.com"
CHO = 25


async def _goi(token: str, phuong: str, cho: float = 30, **ts) -> dict:
    ma, d = await kenh.goi(
        "POST", f"{os.environ.get('ZERO_ZALO_BOT') or GOC}/bot{token}/{phuong}", json=ts, timeout=httpx.Timeout(cho, connect=10)
    )
    if d.get("ok"):
        return d.get("result") or {}
    so, vi_sao = d.get("error_code") or ma, str(d.get("description") or "")
    if phuong == "getUpdates" and "timeout" in vi_sao.lower() or so in (408, 504):
        return {}  # hết giờ chờ mà không ai nhắn: Zalo trả như lỗi, thật ra là không có gì
    if so in (401, 404):
        raise Loi("Zalo không nhận mã của bot này.", "Mở Zalo Bot Manager trong ứng dụng Zalo để lấy mã mới (token).")
    raise Loi(
        f"Zalo Bot không nhận: {vi_sao or f'mã {so}'}.",
        "Bản miễn phí có giới hạn số tin mỗi tháng." if so == 429 else None,
        503,
        "mang" if so == 429 or so >= 500 else "zero",
    )


def _den(sk: dict) -> Den | None:
    m = sk.get("message") or {}
    if not m.get("message_id") or str((m.get("chat") or {}).get("chat_type") or "PRIVATE").upper() != "PRIVATE":
        return None
    ten = sk.get("event_name") or ""
    anh = next(
        (u for k in ("photo_url", "photo", "image_url", "url") if (u := m.get(k)) and isinstance(u, str) and u.startswith("http")), ""
    )
    chu = (
        m.get("text")
        or m.get("caption")
        or (
            ""
            if anh and "image" in ten
            else {"message.voice.received": "[Khách gửi tin thoại]", "message.sticker.received": "[Khách gửi nhãn dán]"}.get(
                ten, "[Khách gửi ảnh, tệp hoặc video mà Zalo không chuyển nội dung]"
            )
        )
    )
    return Den(
        str(m["chat"]["id"]),
        str(m["message_id"]),
        chu,
        (m.get("from") or {}).get("display_name") or "",
        anh=[anh] if anh and "image" in ten else [],
        luc=kenh.giay(m.get("date")),
    )


class ZaloBot(Kenh):
    ma, ten, tran, anh, hinh, phi = "zalo_bot", "Zalo Bot", 1900, False, "zalo", "miễn phí, có giới hạn tin"
    o = [("token", "Mã của bot", "Zalo Bot Manager gửi qua tin nhắn Zalo, gọi là token, dạng 123456:abc...")]
    cac_buoc = [
        "Trong ứng dụng Zalo, tìm OA tên Zalo Bot Manager, chọn Tạo bot. Tên bot phải bắt đầu bằng chữ Bot.",
        "Chép mã của bot (token) được gửi về rồi dán vào ô dưới.",
        "Bot chỉ trả lời chữ. Gói miễn phí của Zalo có giới hạn số người và số tin mỗi tháng.",
    ]

    async def kiem(self, bi_mat: dict) -> dict:
        toi = await _goi(bi_mat["token"], "getMe")
        if not toi.get("id"):
            raise Loi("Zalo không cho biết đây là bot nào.")
        return {"ngoai": toi["id"], "ten": toi.get("account_name") or toi.get("display_name") or "Zalo Bot"}

    async def song(self, n: Noi, nhan) -> None:
        while True:  # Zalo không có số thứ tự để báo đã nhận, nên chống trùng bằng mã tin trong sổ
            kq = await _goi(n.bi_mat["token"], "getUpdates", cho=CHO + 15, timeout=str(CHO))
            for sk in kq if isinstance(kq, list) else kq.get("updates") or [kq]:
                if t := _den(sk):
                    await nhan(t)

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        return str((await _goi(n.bi_mat["token"], "sendMessage", chat_id=cuoc, text=chu)).get("message_id") or "")


KENH = ZaloBot()
