"""Kênh Messenger của một Trang Facebook, kèm bình luận dưới bài của Trang (câu 36). Meta gọi vào địa chỉ nhận tin; Zero trả lời qua Graph API.

Bình luận: mỗi bình luận gốc là một cuộc chat, trả lời hiện công khai ngay dưới nó. `nhan_rieng` gửi một tin Messenger cho người bình luận, Meta chỉ cho một lần mỗi bình luận, trong 7 ngày."""
import hashlib
import hmac
import json
import mimetypes
import os

from fastapi import APIRouter, Depends

from .. import kenh, kho
from ..duong import ai, bo, can
from ..kenh import Den, Kenh, Noi
from ..loi import Loi
from . import khach
from .su_kien import _dung_ky

GOC = "https://graph.facebook.com/v23.0"
DANG_KY = "messages,messaging_postbacks,message_echoes"
CUA_ZERO = "zero"  # dấu gắn vào tin Zero gửi, để tin dội lại không bị coi là nhân viên gõ
BL = "bl:"  # đầu mã cuộc chat của một bình luận
_LOI = {190: ("Mã truy cập của Trang đã hết hạn hoặc sai.", "Lấy mã mới trong trang nhà phát triển của Meta rồi nối lại."), 10: ("Meta chưa cho ứng dụng này gửi.", "Thường vì quá 24 giờ kể từ tin cuối của khách, hoặc ứng dụng chưa được duyệt quyền nhắn tin."),
        200: ("Ứng dụng Meta chưa có quyền này.", "Trong ứng dụng Meta: xin quyền \"pages_messaging\" ở \"App Review\", rồi bấm \"Publish\"."), 551: ("Khách này hiện không nhận được tin.", "Khách đã chặn Trang hoặc tài khoản không còn."), 613: ("Meta báo gửi quá nhanh.", "Đợi vài phút rồi gửi lại."),
        10900: ("Bình luận này đã được nhắn riêng một lần rồi.", "Meta chỉ cho một lần mỗi bình luận."), 10903: ("Bình luận này không nhắn riêng được nữa.", "Đã quá 7 ngày, hoặc bình luận đã bị xoá.")}


def _goc() -> str:
    return os.environ.get("ZERO_META") or GOC


def bao_loi(ma: int, d: dict, hang: str = "Meta") -> None:
    e = d.get("error") or {}
    if ma < 300 and not e:
        return
    so = int(e.get("code") or ma)
    loi, sua = ("Đã quá 24 giờ kể từ tin cuối của khách nên không gửi được nữa.", "Khách nhắn lại là gửi được.") if e.get("error_subcode") in (2018278, 1545041) else _LOI.get(so, (f"{hang} không nhận: {e.get('message') or f'mã {ma}'}", None))
    raise Loi(loi, sua, 503 if ma >= 500 else 400, "mang" if ma >= 500 else "zero")


async def goi(n, cach: str, duong: str, **kw) -> dict:
    """Mã truy cập đi trong đầu thư, không nằm trong địa chỉ."""
    ma, d = await kenh.goi(cach, f"{_goc()}/{duong}", headers={"Authorization": f"Bearer {n['token'] if isinstance(n, dict) else n.bi_mat['token']}"}, **kw)
    bao_loi(ma, d)
    return d


class Messenger(Kenh):
    ma, ten, nhan, tran, het_han = "messenger", "Messenger và bình luận", "goi", 1900, 24
    nang = "Việc này mất chừng 30 phút và cần tài khoản nhà phát triển của Meta, không mất tiền. Nhờ được người làm web thì bấm Chép hướng dẫn gửi họ, họ lấy giúp các mã để điền."
    hien = {"trang"}
    o = [("trang", "Mã số của Trang", "Dãy số, lấy ở bước 6."), ("token", "Mã truy cập của Trang", "Bắt đầu bằng EAA, lấy ở bước 5."), ("bi_mat_app", "App secret", "Lấy ở bước 7.")]
    cac_buoc = ["Mở developers.facebook.com/apps và đăng nhập bằng nick Facebook đang quản lý Trang. Lần đầu, bấm \"Get Started\" rồi làm theo để có tài khoản nhà phát triển.",
                "Bấm \"Create App\", đặt tên tuỳ ý. Tới chỗ chọn mục đích, chọn \"Engage with customers on Messenger from Meta\".",
                "Trong ứng dụng vừa tạo, bấm \"Use cases\" ở cột trái, bấm \"Customize\", rồi mở \"Messenger API Setup\".",
                "Ở phần \"Generate access tokens\", bấm \"Connect\", chọn Trang của tiệm, bấm \"Continue\" rồi \"Save\".",
                "Cạnh tên Trang, bấm \"Generate\". Chép dãy chữ bắt đầu bằng EAA, dán vào ô Mã truy cập của Trang ở dưới.",
                "Chép dãy số nằm dưới tên Trang, dán vào ô Mã số của Trang.",
                "Ở cột trái mở \"App settings\", rồi \"Basic\". Bấm \"Show\" ở dòng \"App secret\", chép vào ô App secret."]
    buoc_sau = ["Quay lại \"Messenger API Setup\", phần \"Configure webhooks\". Dán địa chỉ nhận tin của Zero vào \"Callback URL\".", "Ô \"Verify token\" gõ chữ gì cũng được, ví dụ zero. Bấm \"Verify and save\".",
                "Trong danh sách hiện ra, bật \"messages\" và \"message_echoes\". Muốn nhận cả bình luận dưới bài đăng thì bật thêm \"feed\".", "Thử: dùng nick đang quản lý ứng dụng nhắn vào Trang, tin phải hiện ở Hộp thư.",
                "Để khách thật nhắn được: vào \"App Review\" xin quyền \"pages_messaging\", Meta duyệt trong vài ngày. Duyệt xong, bấm \"Publish\" ở cột trái."]
    dan_dia_chi = "Dán vào ô \"Callback URL\" trong ứng dụng Meta."

    async def kiem(self, bi_mat: dict) -> dict:
        ky = hmac.new(bi_mat["bi_mat_app"].encode(), bi_mat["token"].encode(), hashlib.sha256).hexdigest()
        d = await goi(bi_mat, "GET", bi_mat["trang"], params={"fields": "id,name", "appsecret_proof": ky})  # app secret sai thì hỏng ngay ở đây, không đợi tới lúc tin khách bị chê chữ ký
        if str(d.get("id")) != bi_mat["trang"]:
            raise Loi("Mã số Trang không khớp mã truy cập.")
        return {"ngoai": d["id"], "ten": d.get("name") or d["id"]}

    async def sau_khi_noi(self, n: Noi, dia_chi: str) -> None:
        try:
            await goi(n, "POST", f"{n.ngoai}/subscribed_apps", params={"subscribed_fields": DANG_KY + ",feed"})
        except Loi:  # mã truy cập thiếu quyền đọc bài thì vẫn phải nhận được tin nhắn
            await goi(n, "POST", f"{n.ngoai}/subscribed_apps", params={"subscribed_fields": DANG_KY})

    def doc(self, n: Noi, dau, tho: bytes) -> list[Den]:
        if not _dung_ky(n.bi_mat["bi_mat_app"], tho, dict(dau)):
            raise Loi("Chữ ký không đúng.", ma=401)
        ra = []
        for e in json.loads(tho).get("entry") or []:
            trang = str(e.get("id"))
            ra += [t for m in e.get("messaging") or [] if (t := _tin(m, trang))]
            ra += [t for c in e.get("changes") or [] if c.get("field") == "feed" and (t := _binh_luan(c.get("value") or {}, trang))]
        return ra

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        if cuoc.startswith(BL):
            return (await goi(n, "POST", f"{cuoc[3:]}/comments", json={"message": chu})).get("id", "")
        return (await goi(n, "POST", f"{n.ngoai}/messages", json={"recipient": {"id": cuoc}, "messaging_type": "RESPONSE", "message": {"text": chu, "metadata": CUA_ZERO}})).get("message_id", "")

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        tep = (ten, du, mimetypes.guess_type(ten)[0] or "image/jpeg")
        if cuoc.startswith(BL):
            return (await goi(n, "POST", f"{cuoc[3:]}/comments", files={"source": tep})).get("id", "")
        return (await goi(n, "POST", f"{n.ngoai}/messages", data={"recipient": json.dumps({"id": cuoc}), "messaging_type": "RESPONSE", "message": json.dumps({"attachment": {"type": "image", "payload": {"is_reusable": False}}, "metadata": CUA_ZERO})}, files={"filedata": tep})).get("message_id", "")

    async def ten_khach(self, n: Noi, cuoc: str) -> str:
        d = await goi(n, "GET", cuoc, params={"fields": "first_name,last_name,name"})
        return d.get("name") or " ".join(filter(None, (d.get("last_name"), d.get("first_name"))))

    async def dang_soan(self, n: Noi, cuoc: str) -> None:
        if not cuoc.startswith(BL):
            await goi(n, "POST", f"{n.ngoai}/messages", json={"recipient": {"id": cuoc}, "sender_action": "typing_on"})


def _tin(m: dict, trang: str) -> Den | None:
    t = m.get("message") or {}
    if m.get("postback"):
        t = {"mid": m["postback"].get("mid") or f"nut{m.get('timestamp')}", "text": m["postback"].get("title") or ""}
    if not t.get("mid") or t.get("is_deleted") or t.get("metadata") == CUA_ZERO:
        return None
    cua_trang = bool(t.get("is_echo"))
    anh = [a["payload"]["url"] for a in t.get("attachments") or [] if a.get("type") == "image" and (a.get("payload") or {}).get("url") and not a["payload"].get("sticker_id")]
    khac = [a.get("type") for a in t.get("attachments") or [] if a.get("type") != "image"]
    chu = t.get("text") or ("" if anh or cua_trang else f"[Khách gửi {'tin thoại' if 'audio' in khac else 'video' if 'video' in khac else 'tệp hoặc nhãn dán'}]")
    return Den(str(m["recipient" if cua_trang else "sender"]["id"]), t["mid"], chu, vai="nguoi" if cua_trang else "khach", anh=anh, toi=trang, luc=kenh.giay(m.get("timestamp")))


def _binh_luan(v: dict, trang: str) -> Den | None:
    """Chỉ bình luận mới của người khác. Trả lời dưới một bình luận thì thuộc cuộc của bình luận gốc."""
    ai_ = v.get("from") or {}
    if v.get("item") != "comment" or v.get("verb") != "add" or not v.get("comment_id"):
        return None
    cha, bai = str(v.get("parent_id") or ""), str(v.get("post_id") or "")
    goc = v["comment_id"] if not cha or cha.rsplit("_", 1)[-1] == bai.rsplit("_", 1)[-1] else cha
    return Den(BL + goc, v["comment_id"], v.get("message") or "", ai_.get("name") or "", "nguoi" if str(ai_.get("id")) == trang else "khach", "binh_luan", [v["photo"]] if v.get("photo") else [], (v.get("post") or {}).get("message") or "", trang, kenh.giay(v.get("created_time")))


KENH = Messenger()
router = APIRouter()


@router.post("/api/khach/cuoc/{ma}/nhan-rieng")
async def nhan_rieng(ma: str, chu: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Một tin Messenger riêng cho người vừa bình luận. Họ trả lời thì thành một cuộc Messenger thường."""
    c = khach.lay_cuoc(b, ma)
    h = khach._lay_kenh(b, c["kenh"])
    if h["loai"] != "messenger" or c["kieu"] != "binh_luan":
        raise Loi("Chỉ nhắn riêng được cho người bình luận dưới bài của Trang.")
    if not chu.strip():
        raise Loi("Chưa viết gì.")
    k = Noi(b, h)
    d = await goi(k, "POST", f"{k.ngoai}/messages", json={"recipient": {"comment_id": c["ngoai"][3:]}, "message": {"text": kenh.tron(chu)[:1900], "metadata": CUA_ZERO}})
    ten = kho.mot(b, "SELECT ten FROM kh_khach WHERE ma=?", c["khach"])["ten"]
    moi = khach.nhan(b, h, Den(str(d["recipient_id"]), str(d["message_id"]), kenh.tron(chu), ten, "nguoi", luc=0))
    if moi:
        kho.ghi(b, "UPDATE kh_tin SET nguoi=? WHERE ma=?", n["ma"], moi["ma"])
    return {"cuoc": moi["cuoc"] if moi else ma}
