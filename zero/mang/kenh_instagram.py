"""Kênh Instagram của tiệm: tin nhắn riêng và bình luận dưới bài. Đi chung ứng dụng Meta và mã truy cập của Trang Facebook mà tài khoản Instagram đã nối vào.

Tài liệu: developers.facebook.com/docs/messenger-platform/instagram/get-started"""
import json
from datetime import datetime, timedelta

from .. import kenh
from ..kenh import Den, Kenh, Noi, hen, muc
from ..loi import Loi
from .kenh_messenger import BL, KENH_META, _tin, gan_trang, goi, khai, ky_app, soat_app, soat_trang, tim_app
from .su_kien import _dung_ky


class Instagram(Kenh):
    ma, ten, nhan, tran, het_han, anh = "instagram", "Instagram", "goi", 330, 24, False  # Meta giới hạn 1000 byte một tin, chữ Việt có dấu tới ba byte
    hinh, de, phut, can, dang_nhap, tu_khai = "instagram", "Hơi khó", 20, ["tên miền", "ứng dụng Meta"], "meta", True
    nang = "Instagram của tiệm phải là tài khoản chuyên nghiệp, đã nối với Trang Facebook. Dùng chung ứng dụng Meta với Messenger."
    hien = {"trang"}
    o = [("trang", "Mã số của Trang", "Trang Facebook mà Instagram đã nối vào."), ("token", "Mã truy cập của Trang", "Bắt đầu bằng EAA."), ("bi_mat_app", "App secret", "Trong App settings, Basic.")]
    cac_buoc = ["Trên điện thoại mở Instagram của tiệm, vào \"Cài đặt\", chuyển sang tài khoản chuyên nghiệp nếu chưa phải.",
                "Vẫn ở \"Cài đặt\", vào phần tin nhắn, mục công cụ đã kết nối, bật \"Cho phép truy cập vào tin nhắn\".",
                "Trong ứng dụng Meta, thêm use case \"Manage messaging & content on Instagram\" và ba quyền instagram_basic, instagram_manage_messages, instagram_manage_comments.",
                "Lấy mã số Trang, mã truy cập của Trang và App secret như ở phần nối Messenger."]
    buoc_sau = ["Thử: dùng nick có tên trong ứng dụng nhắn vào Instagram của tiệm, tin phải hiện ở Hộp thư.", "Để khách lạ nhắn được: vào \"App Review\" xin quyền \"instagram_manage_messages\". Duyệt xong bấm \"Publish\"."]
    dan_dia_chi = "Dán vào ô \"Callback URL\" của phần Instagram trong ứng dụng Meta."

    async def kiem(self, bi_mat: dict) -> dict:
        d = await goi(bi_mat, "GET", bi_mat["trang"], params={"fields": "instagram_business_account{id,username}", "appsecret_proof": ky_app(bi_mat)})
        ig = d.get("instagram_business_account") or {}
        if not ig.get("id"):
            raise Loi("Trang này chưa nối với tài khoản Instagram nào.", "Mở Trang trên Facebook, vào Cài đặt, mục Tài khoản đã liên kết, nối Instagram của tiệm rồi thử lại.")
        return {"ngoai": ig["id"], "ten": "@" + (ig.get("username") or ig["id"]), "bi_mat": await tim_app(bi_mat)}

    async def sau_khi_noi(self, n: Noi, dia_chi: str, gianh: bool = False) -> None:
        await gan_trang(n, "messages,messaging_postbacks,message_echoes")
        await khai(n, "instagram", "messages,messaging_postbacks,comments", dia_chi, gianh)

    async def soat(self, n: Noi, h: dict, dia_chi: str) -> list[dict]:
        ra = [*await soat_app(n, "instagram", ("messages",), ("instagram_manage_messages", "instagram_basic", "pages_manage_metadata"), dia_chi, ("Quyền bình luận", ("instagram_manage_comments",))), await soat_trang(n)]
        return ra if h["tin_luc"] else [*ra, muc("Instagram cho đọc tin nhắn", None, "Zero không xem được công tắc này. Trên điện thoại, vào Cài đặt của Instagram, phần tin nhắn, bật \"Cho phép truy cập vào tin nhắn\".")]

    def luat(self, c: dict, cuoi: datetime) -> str:
        if c["kieu"] == "binh_luan":
            return f"Trả lời ở đây ai cũng đọc được. Nhắn riêng được một tin, tới {hen(cuoi + timedelta(days=7))}."
        return f"Gửi được tới {hen(cuoi + timedelta(hours=24))}, 24 giờ từ tin cuối của khách."

    def doc(self, n: Noi, dau, tho: bytes) -> list[Den]:
        if not _dung_ky(n.bi_mat["bi_mat_app"], tho, dict(dau)):
            raise Loi("Chữ ký không đúng.", ma=401)
        ra = []
        for e in json.loads(tho).get("entry") or []:
            toi = str(e.get("id"))
            ra += [t for m in e.get("messaging") or [] if (t := _tin(m, toi))]
            ra += [t for c in e.get("changes") or [] if c.get("field") == "comments" and (t := _binh_luan(c.get("value") or {}, toi, e.get("time")))]
        return ra

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        if cuoc.startswith(BL):
            return (await goi(n, "POST", f"{cuoc[3:]}/replies", json={"message": chu})).get("id", "")
        return (await goi(n, "POST", f"{n.bi_mat['trang']}/messages", json={"recipient": {"id": cuoc}, "message": {"text": chu}})).get("message_id", "")

    async def ten_khach(self, n: Noi, cuoc: str) -> str:
        d = await goi(n, "GET", cuoc, params={"fields": "name,username"})
        return d.get("name") or (f"@{d['username']}" if d.get("username") else "")

    async def dang_soan(self, n: Noi, cuoc: str) -> None:
        if not cuoc.startswith(BL):
            await goi(n, "POST", f"{n.bi_mat['trang']}/messages", json={"recipient": {"id": cuoc}, "sender_action": "typing_on"})


def _binh_luan(v: dict, toi: str, luc) -> Den | None:
    if not v.get("id"):
        return None
    ai = v.get("from") or {}
    return Den(BL + (v.get("parent_id") or v["id"]), v["id"], v.get("text") or "", f"@{ai['username']}" if ai.get("username") else "", "nguoi" if str(ai.get("id")) == toi else "khach", "binh_luan", toi=toi, luc=kenh.giay(luc))


KENH = KENH_META["instagram"] = Instagram()
