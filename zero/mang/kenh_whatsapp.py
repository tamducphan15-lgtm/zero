"""Kênh WhatsApp Business qua Cloud API của Meta. Chỉ trả lời khách đã nhắn trong 24 giờ; không gửi tin mẫu.

Tài liệu: developers.facebook.com/docs/whatsapp/cloud-api/get-started. Từ 01/10/2026 mỗi số có 1.000 tin trả lời miễn phí một tháng (developers.facebook.com/docs/whatsapp/pricing)."""
import json
import mimetypes
from datetime import datetime, timedelta

from .. import kenh
from ..kenh import Den, Kenh, Noi, hen, muc
from ..loi import Loi
from .kenh_messenger import KENH_META, goi, khai, ky_app, soat_app
from .su_kien import _dung_ky

LOAI = {"audio": "tin thoại", "video": "video", "document": "tệp", "sticker": "nhãn dán", "location": "vị trí", "contacts": "danh bạ", "order": "giỏ hàng"}


class WhatsApp(Kenh):
    ma, ten, nhan, tran, het_han = "whatsapp", "WhatsApp", "goi", 4000, 24
    hinh, de, phut, phi, can, tu_khai = "whatsapp", "Khó", 30, "miễn phí 1.000 tin mỗi tháng", ["tên miền", "ứng dụng Meta", "số điện thoại riêng"], True
    nang = "Cần ứng dụng Meta và một số điện thoại chưa đăng ký WhatsApp. Mỗi số có 1.000 tin trả lời miễn phí một tháng, quá thì Meta tính tiền."
    hien = {"so", "waba", "app"}
    o = [("so", "Phone number ID", "Lấy ở bước 3. Đây là mã, không phải số điện thoại."), ("waba", "WhatsApp Business Account ID", "Nằm ngay dưới Phone number ID."), ("token", "Mã truy cập", "Lấy ở bước 4. Bắt đầu bằng EAA."),
         ("app", "App ID", "Dãy số, trong App settings, Basic."), ("bi_mat_app", "App secret", "Cùng chỗ với App ID, bấm Show.")]
    cac_buoc = ["Mở developers.facebook.com/apps, bấm \"Create App\", chọn use case về WhatsApp.", "Trong ứng dụng, mở \"API Setup\" của WhatsApp. Bấm thêm số điện thoại của tiệm và xác minh bằng tin nhắn.",
                "Cũng ở \"API Setup\", chép Phone number ID và WhatsApp Business Account ID.",
                "Mở business.facebook.com/settings, vào \"System users\", thêm một người dùng hệ thống, giao ứng dụng và tài khoản WhatsApp cho nó, bấm \"Generate token\" với hai quyền whatsapp_business_messaging và whatsapp_business_management.",
                "Ở cột trái của ứng dụng mở \"App settings\", rồi \"Basic\". Chép App ID và App secret."]
    buoc_sau = ["Thử: dùng một điện thoại khác nhắn vào số của tiệm, tin phải hiện ở Hộp thư."]
    dan_dia_chi = "Zero tự khai với Meta. Khai tay thì dán vào ô \"Callback URL\" của phần WhatsApp."

    async def kiem(self, bi_mat: dict) -> dict:
        d = await goi(bi_mat, "GET", bi_mat["so"], params={"fields": "id,display_phone_number,verified_name", "appsecret_proof": ky_app(bi_mat)})
        if not d.get("display_phone_number"):
            raise Loi("Phone number ID này không phải của WhatsApp.", "Chép lại đúng dòng Phone number ID ở API Setup, không phải số điện thoại.")
        return {"ngoai": bi_mat["so"], "ten": " ".join(filter(None, (d.get("verified_name"), d["display_phone_number"])))}

    async def sau_khi_noi(self, n: Noi, dia_chi: str, gianh: bool = False) -> None:
        await goi(n, "POST", f"{n.bi_mat['waba']}/subscribed_apps")
        await khai(n, "whatsapp_business_account", "messages", dia_chi, gianh)

    async def soat(self, n: Noi, h: dict, dia_chi: str) -> list[dict]:
        ra = await soat_app(n, "whatsapp_business_account", ("messages",), ("whatsapp_business_messaging",), dia_chi)
        try:
            ds = (await goi(n, "GET", f"{n.bi_mat['waba']}/subscribed_apps")).get("data") or []
            return [*ra, muc("Số của tiệm đã gắn với ứng dụng", any(str((d.get("whatsapp_business_api_data") or d).get("id")) == n.bi_mat["app"] for d in ds), "Bấm Sửa giúp để Zero gắn lại.") | {"giup": True}]
        except Loi as e:
            return [*ra, muc("Số của tiệm đã gắn với ứng dụng", None if e.loai == "mang" else False, " ".join(filter(None, (e.loi, e.cach_sua))))]

    def luat(self, c: dict, cuoi: datetime) -> str:
        return f"Gửi được tới {hen(cuoi + timedelta(hours=24))}, 24 giờ từ tin cuối của khách."

    def doc(self, n: Noi, dau, tho: bytes) -> list[Den]:
        if not _dung_ky(n.bi_mat["bi_mat_app"], tho, dict(dau)):
            raise Loi("Chữ ký không đúng.", ma=401)
        ra = []
        for v in (c.get("value") or {} for e in json.loads(tho).get("entry") or [] for c in e.get("changes") or [] if c.get("field") == "messages"):
            ten = {c.get("wa_id"): (c.get("profile") or {}).get("name") or "" for c in v.get("contacts") or []}
            for m in v.get("messages") or []:
                if m.get("type") in ("reaction", "system", "unsupported") or not m.get("id"):
                    continue
                than = m.get(m.get("type") or "") or {}
                nut = m.get("interactive") or {}
                chu = than.get("body") or than.get("caption") or (m.get("button") or {}).get("text") or next((x.get("title") for x in nut.values() if isinstance(x, dict) and x.get("title")), "") or ""
                if khac := LOAI.get(m.get("type")):
                    chu = f"[Khách gửi {khac}]" + (f"\n{chu}" if chu else "")
                ra.append(Den(str(m["from"]), m["id"], chu, ten.get(m["from"], ""), anh=[m["image"]["id"]] if (m.get("image") or {}).get("id") else [], toi=str((v.get("metadata") or {}).get("phone_number_id") or ""), luc=kenh.giay(m.get("timestamp"))))
        return ra

    async def _gui(self, n: Noi, cuoc: str, loai: str, than: dict) -> str:
        d = await goi(n, "POST", f"{n.ngoai}/messages", json={"messaging_product": "whatsapp", "recipient_type": "individual", "to": cuoc, "type": loai, loai: than})
        return next((m.get("id") or "" for m in d.get("messages") or []), "")

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        return await self._gui(n, cuoc, "text", {"body": chu, "preview_url": False})

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        tep = await goi(n, "POST", f"{n.ngoai}/media", data={"messaging_product": "whatsapp"}, files={"file": (ten, du, mimetypes.guess_type(ten)[0] or "image/jpeg")})
        return await self._gui(n, cuoc, "image", {"id": tep["id"]})

    async def tai(self, n: Noi, anh: str) -> bytes:
        d = await goi(n, "GET", anh)
        return await kenh.tai(str(d.get("url") or ""), dau={"Authorization": f"Bearer {n.bi_mat['token']}"})


KENH = KENH_META["whatsapp_business_account"] = WhatsApp()
