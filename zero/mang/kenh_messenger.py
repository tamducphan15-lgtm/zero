"""Kênh Messenger của một Trang Facebook, kèm bình luận dưới bài của Trang (câu 36). Meta gọi vào địa chỉ nhận tin; Zero trả lời qua Graph API.

Bình luận: mỗi bình luận gốc là một cuộc chat, trả lời hiện công khai ngay dưới nó. `nhan_rieng` gửi một tin Messenger cho người bình luận, Meta chỉ cho một lần mỗi bình luận, trong 7 ngày."""

import hashlib
import hmac
import json
import mimetypes
import os
from datetime import datetime, timedelta
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends

from .. import kenh, kho
from ..duong import ai, bo, can
from ..kenh import Den, Kenh, KhoaHong, Noi, hen, muc
from ..loi import Loi
from . import khach
from .su_kien import _dung_ky

GOC = "https://graph.facebook.com/v23.0"
DANG_KY = "messages,messaging_postbacks,message_echoes"
CUA_ZERO = "zero"  # dấu gắn vào tin Zero gửi, để tin dội lại không bị coi là nhân viên gõ
BL = "bl:"  # đầu mã cuộc chat của một bình luận
_LOI = {
    190: ("Mã truy cập của Trang đã hết hạn hoặc sai.", "Mở thẻ Kênh, bấm Đăng nhập lại ở kênh này, hoặc dán mã mới."),
    10: ("Meta chưa cho ứng dụng này gửi.", "Thường vì quá 24 giờ kể từ tin cuối của khách, hoặc ứng dụng chưa được duyệt quyền nhắn tin."),
    200: ("Ứng dụng Meta chưa có quyền này.", 'Trong ứng dụng Meta: xin quyền "pages_messaging" ở "App Review", rồi bấm "Publish".'),
    551: ("Khách này hiện không nhận được tin.", "Khách đã chặn Trang hoặc tài khoản không còn."),
    613: ("Meta báo gửi quá nhanh.", "Đợi vài phút rồi gửi lại."),
    131047: ("Đã quá 24 giờ kể từ tin cuối của khách nên không gửi được nữa.", "Khách nhắn lại là gửi được."),
    10900: ("Bình luận này đã được nhắn riêng một lần rồi.", "Meta chỉ cho một lần mỗi bình luận."),
    10903: ("Bình luận này không nhắn riêng được nữa.", "Đã quá 7 ngày, hoặc bình luận đã bị xoá."),
}


def _goc() -> str:
    return os.environ.get("ZERO_META") or GOC


def bao_loi(ma: int, d: dict, hang: str = "Meta") -> None:
    e = d.get("error") or {}
    if ma < 300 and not e:
        return
    so = int(e.get("code") or ma)
    loi, sua = (
        ("Đã quá 24 giờ kể từ tin cuối của khách nên không gửi được nữa.", "Khách nhắn lại là gửi được.")
        if e.get("error_subcode") in (2018278, 1545041)
        else _LOI.get(so, (f"{hang} không nhận: {e.get('message') or f'mã {ma}'}", None))
    )
    raise (KhoaHong if so == 190 else Loi)(loi, sua, 503 if ma >= 500 else 400, "mang" if ma >= 500 else "zero")


async def goi(n, cach: str, duong: str, **kw) -> dict:
    """Mã truy cập đi trong đầu thư, không nằm trong địa chỉ."""
    ma, d = await kenh.goi(
        cach, f"{_goc()}/{duong}", headers={"Authorization": f"Bearer {n['token'] if isinstance(n, dict) else n.bi_mat['token']}"}, **kw
    )
    bao_loi(ma, d)
    return d


# ---------- ứng dụng Meta: của tiệm ----------
QUYEN_BL = ("pages_read_engagement", "pages_read_user_content", "pages_manage_engagement")


def cua_app(bm: dict) -> dict:
    """Mã của chính ứng dụng, để hỏi và khai phần thuộc về ứng dụng."""
    return {"token": f"{bm['app']}|{bm['bi_mat_app']}"}


def ky_app(bm: dict) -> str:
    """App secret sai thì hỏng ngay ở lời gọi kèm dấu này, không đợi tới lúc tin khách bị chê chữ ký."""
    return hmac.new(bm["bi_mat_app"].encode(), bm["token"].encode(), hashlib.sha256).hexdigest()


async def tim_app(bm: dict) -> dict:
    """Dán tay thì không có App ID: hỏi Meta mã này thuộc ứng dụng nào. Không biết thì thôi, chỉ mất phần tự khai và một phần bảng kiểm."""
    if bm.get("app"):
        return {}
    try:
        return {"app": str((await goi(bm, "GET", "app", params={"fields": "id"})).get("id") or "")}
    except Loi:
        return {}


async def _dang_khai(n: Noi, vat: str) -> dict:
    """Ứng dụng đang gửi loại tin này về đâu: {callback_url, active, fields}. Trống là chưa khai."""
    ds = (await goi(cua_app(n.bi_mat), "GET", f"{n.bi_mat['app']}/subscriptions")).get("data") or []
    return next((d for d in ds if d.get("object") == vat), {})


def _cua_minh(n: Noi, url: str) -> bool:
    """Địa chỉ này là của một kênh cùng loại trong trợ lý này, kể cả khi tên miền đã đổi."""
    return bool(kho.mot(n.bo_nao, "SELECT 1 FROM kh_kenh WHERE khoa_bam=? AND xoa=0", khach._bam(urlsplit(url).path.rsplit("/", 1)[-1])))


async def khai(n: Noi, vat: str, truong: str, dia_chi: str, gianh: bool = False) -> None:
    """Báo Meta gửi tin về Zero. Mỗi ứng dụng chỉ có một địa chỉ cho một loại tin, nên đang gửi cho chương trình khác thì không tự giành: bot bên đó sẽ câm."""
    if not dia_chi or not n.bi_mat.get("app"):
        return
    cu = await _dang_khai(n, vat)
    if (url := cu.get("callback_url") or "") and cu.get("active", True) and not gianh and not _cua_minh(n, url):
        raise Loi(
            f"Ứng dụng Meta này đang gửi tin cho {urlsplit(url).hostname}.",
            "Dùng ứng dụng khác cho Zero, hoặc chuyển về Zero trong Kiểm tra kết nối.",
            409,
        )
    await goi(
        cua_app(n.bi_mat),
        "POST",
        f"{n.bi_mat['app']}/subscriptions",
        data={"object": vat, "callback_url": dia_chi, "fields": truong, "verify_token": "zero", "include_values": "true"},
    )


async def gan_trang(n: Noi, truong: str) -> None:
    await goi(n, "POST", f"{n.bi_mat['trang']}/subscribed_apps", params={"subscribed_fields": truong})


async def soat_app(
    n: Noi, vat: str, can_: tuple[str, ...], quyen: tuple[str, ...], dia_chi: str, nen: tuple[str, tuple[str, ...]] | None = None
) -> list[dict]:
    """Các dòng kiểm chung của một ứng dụng Meta: mã, quyền, địa chỉ nhận tin, khách lạ. `can_`: loại tin phải bật. `nen`: (tên, các quyền) nên có."""
    bm = n.bi_mat
    if not bm.get("app"):
        return [
            await kenh.thu("Mã truy cập còn dùng được", KENH_META[vat].kiem(bm)),
            muc(
                "Phần của ứng dụng Meta",
                None,
                "Kênh này nối bằng dán mã nên Zero chưa xem được. Bấm Đăng nhập lại bằng Facebook là xem và khai giúp được.",
            ),
        ]
    ra, app = [], cua_app(bm)

    async def hoi(ten: str, duong: str, **ts):
        try:
            return await goi(app, "GET", duong, params=ts)
        except Loi as e:
            ra.append(muc(ten, None if e.loai == "mang" else False, " ".join(filter(None, (e.loi, e.cach_sua)))))

    if (t := await hoi("Mã truy cập còn dùng được", "debug_token", input_token=bm["token"])) is not None:
        t = t.get("data") or {}
        ra.append(muc("Mã truy cập còn dùng được", bool(t.get("is_valid")), "Mã đã hết hạn hoặc bị thu hồi. Đăng nhập lại bằng Facebook."))
        co = set(t.get("scopes") or [])
        if t.get("is_valid"):
            thieu = [q for q in quyen if q not in co]
            ra.append(muc("Quyền nhắn tin", not thieu, f"Thiếu {', '.join(thieu)}. Đăng nhập lại và để nguyên mọi quyền Facebook hỏi."))
            if nen and (thieu := [q for q in nen[1] if q not in co]):
                ra.append(muc(nen[0], None, f"Thiếu {', '.join(thieu)}. Cần thì thêm quyền đó trong ứng dụng Meta rồi đăng nhập lại."))
            elif nen:
                ra.append(muc(nen[0], True))
    try:
        d = await _dang_khai(n, vat)
        url, bat = d.get("callback_url") or "", {f.get("name") if isinstance(f, dict) else f for f in d.get("fields") or []}
        khac = bool(url) and d.get("active", True) and not _cua_minh(n, url)
        ra.append(
            muc(
                "Meta gửi tin về Zero",
                bool(url) and url == dia_chi and d.get("active", True) and set(can_) <= bat,
                f"Ứng dụng đang gửi tin cho {urlsplit(url).hostname}. Chuyển về Zero thì bên kia thôi nhận tin."
                if khac
                else "Zero chưa có tên miền để khai."
                if not dia_chi
                else "Địa chỉ chưa khai hay đã cũ. Bấm Sửa giúp.",
            )
            | {"gianh": khac, "giup": not khac}
        )
    except Loi as e:
        ra.append(muc("Meta gửi tin về Zero", None if e.loai == "mang" else False, " ".join(filter(None, (e.loi, e.cach_sua)))))
    try:
        duyet = {
            p.get("permission"): p.get("status")
            for p in (await goi(app, "GET", f"{bm['app']}/permissions", params={"limit": 200})).get("data") or []
        }
        la = True if duyet.get(quyen[0]) == "live" else None
    except Loi:
        la = None
    ra.append(
        muc(
            "Khách lạ nhắn được",
            la,
            f"Chưa thấy Meta duyệt quyền {quyen[0]}. Trước khi duyệt, chỉ người có tên trong ứng dụng nhắn thử được. Vào App Review xin quyền, duyệt xong bấm Publish.",
        )
    )
    return ra


async def soat_trang(n: Noi) -> dict:
    try:
        ds = (await goi(n, "GET", f"{n.bi_mat['trang']}/subscribed_apps")).get("data") or []
        return muc(
            "Trang đã gắn với ứng dụng",
            any(
                "messages" in (d.get("subscribed_fields") or []) and (not n.bi_mat.get("app") or str(d.get("id")) == n.bi_mat["app"])
                for d in ds
            ),
            "Bấm Sửa giúp để Zero gắn lại.",
        ) | {"giup": True}
    except Loi as e:
        return muc("Trang đã gắn với ứng dụng", None if e.loai == "mang" else False, " ".join(filter(None, (e.loi, e.cach_sua))))


class Messenger(Kenh):
    ma, ten, nhan, tran, het_han = "messenger", "Messenger và bình luận", "goi", 1900, 24
    hinh, de, phut, can, dang_nhap, tu_khai = "messenger", "Hơi khó", 20, ["tên miền", "ứng dụng Meta"], "meta", True
    nang = "Cần một ứng dụng Meta của tiệm: tạo một lần, dùng cho mọi Trang, không mất tiền."
    hien = {"trang"}
    o = [
        ("trang", "Mã số của Trang", "Dãy số, lấy ở bước 6."),
        ("token", "Mã truy cập của Trang", "Bắt đầu bằng EAA, lấy ở bước 5."),
        ("bi_mat_app", "App secret", "Lấy ở bước 7."),
    ]
    cac_buoc = [
        'Mở developers.facebook.com/apps và đăng nhập bằng nick Facebook đang quản lý Trang. Lần đầu, bấm "Get Started" rồi làm theo để có tài khoản nhà phát triển.',
        'Bấm "Create App", đặt tên tuỳ ý. Tới chỗ chọn mục đích, chọn "Engage with customers on Messenger from Meta".',
        'Trong ứng dụng vừa tạo, bấm "Use cases" ở cột trái, bấm "Customize", rồi mở "Messenger API Setup".',
        'Ở phần "Generate access tokens", bấm "Connect", chọn Trang của tiệm, bấm "Continue" rồi "Save".',
        'Cạnh tên Trang, bấm "Generate". Chép dãy chữ bắt đầu bằng EAA, dán vào ô Mã truy cập của Trang ở dưới.',
        "Chép dãy số nằm dưới tên Trang, dán vào ô Mã số của Trang.",
        'Ở cột trái mở "App settings", rồi "Basic". Bấm "Show" ở dòng "App secret", chép vào ô App secret.',
    ]
    buoc_sau = [
        'Quay lại "Messenger API Setup", phần "Configure webhooks". Dán địa chỉ nhận tin của Zero vào "Callback URL".',
        'Ô "Verify token" gõ chữ gì cũng được, ví dụ zero. Bấm "Verify and save".',
        'Trong danh sách hiện ra, bật "messages" và "message_echoes". Muốn nhận cả bình luận dưới bài đăng thì bật thêm "feed".',
        "Thử: dùng nick đang quản lý ứng dụng nhắn vào Trang, tin phải hiện ở Hộp thư.",
        'Để khách thật nhắn được: vào "App Review" xin quyền "pages_messaging", Meta duyệt trong vài ngày. Duyệt xong, bấm "Publish" ở cột trái.',
    ]
    dan_dia_chi = 'Dán vào ô "Callback URL" trong ứng dụng Meta.'

    async def kiem(self, bi_mat: dict) -> dict:
        d = await goi(bi_mat, "GET", bi_mat["trang"], params={"fields": "id,name", "appsecret_proof": ky_app(bi_mat)})
        if str(d.get("id")) != bi_mat["trang"]:
            raise Loi("Mã số Trang không khớp mã truy cập.")
        return {"ngoai": d["id"], "ten": d.get("name") or d["id"], "bi_mat": await tim_app(bi_mat)}

    async def sau_khi_noi(self, n: Noi, dia_chi: str, gianh: bool = False) -> None:
        try:
            await gan_trang(n, DANG_KY + ",feed")
        except Loi:  # mã truy cập thiếu quyền đọc bài thì vẫn phải nhận được tin nhắn
            await gan_trang(n, DANG_KY)
        await khai(n, "page", DANG_KY + ",feed", dia_chi, gianh)

    async def soat(self, n: Noi, h: dict, dia_chi: str) -> list[dict]:
        return [
            *await soat_app(
                n,
                "page",
                ("messages", "message_echoes"),
                ("pages_messaging", "pages_manage_metadata"),
                dia_chi,
                ("Quyền bình luận", QUYEN_BL),
            ),
            await soat_trang(n),
            muc(
                "Bot của Meta đã tắt",
                True if json.loads(h["dat"]).get("mba_tat") else None,
                'Trang bật Meta Business Agent thì hai bot cùng trả lời một khách. Xem ở Meta Business Suite, "All tools", "Meta Business Agent".',
            )
            | {"xac_nhan": "mba_tat"},
        ]  # Meta không cho hỏi bằng máy

    def luat(self, c: dict, cuoi: datetime) -> str:
        if c["kieu"] == "binh_luan":
            return f"Trả lời ở đây ai cũng đọc được. Nhắn riêng được một tin, tới {hen(cuoi + timedelta(days=7))}."
        return f"Gửi được tới {hen(cuoi + timedelta(hours=24))}, 24 giờ từ tin cuối của khách."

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
        return (
            await goi(
                n,
                "POST",
                f"{n.ngoai}/messages",
                json={"recipient": {"id": cuoc}, "messaging_type": "RESPONSE", "message": {"text": chu, "metadata": CUA_ZERO}},
            )
        ).get("message_id", "")

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        tep = (ten, du, mimetypes.guess_type(ten)[0] or "image/jpeg")
        if cuoc.startswith(BL):
            return (await goi(n, "POST", f"{cuoc[3:]}/comments", files={"source": tep})).get("id", "")
        return (
            await goi(
                n,
                "POST",
                f"{n.ngoai}/messages",
                data={
                    "recipient": json.dumps({"id": cuoc}),
                    "messaging_type": "RESPONSE",
                    "message": json.dumps({"attachment": {"type": "image", "payload": {"is_reusable": False}}, "metadata": CUA_ZERO}),
                },
                files={"filedata": tep},
            )
        ).get("message_id", "")

    async def ten_khach(self, n: Noi, cuoc: str) -> str:
        d = await goi(n, "GET", cuoc, params={"fields": "first_name,last_name,name"})
        return d.get("name") or " ".join(filter(None, (d.get("last_name"), d.get("first_name"))))


def _tin(m: dict, trang: str) -> Den | None:
    t = m.get("message") or {}
    if m.get("postback"):
        t = {"mid": m["postback"].get("mid") or f"nut{m.get('timestamp')}", "text": m["postback"].get("title") or ""}
    if not t.get("mid") or t.get("is_deleted") or t.get("metadata") == CUA_ZERO:
        return None
    cua_trang = bool(t.get("is_echo"))
    anh = [
        a["payload"]["url"]
        for a in t.get("attachments") or []
        if a.get("type") == "image" and (a.get("payload") or {}).get("url") and not a["payload"].get("sticker_id")
    ]
    khac = [a.get("type") for a in t.get("attachments") or [] if a.get("type") != "image"]
    dan = [a for a in t.get("attachments") or [] if (a.get("payload") or {}).get("sticker_id")]  # nút 👍 của Messenger cũng là một nhãn dán
    chu = t.get("text") or (
        ""
        if anh or cua_trang
        else "[Khách gửi nhãn dán]"
        if dan and not khac
        else f"[Khách gửi {'tin thoại' if 'audio' in khac else 'video' if 'video' in khac else 'tệp hoặc nhãn dán'}]"
    )
    return Den(
        str(m["recipient" if cua_trang else "sender"]["id"]),
        t["mid"],
        chu,
        vai="nguoi" if cua_trang else "khach",
        anh=anh,
        toi=trang,
        luc=kenh.giay(m.get("timestamp")),
    )


def _binh_luan(v: dict, trang: str) -> Den | None:
    """Chỉ bình luận mới của người khác. Trả lời dưới một bình luận thì thuộc cuộc của bình luận gốc."""
    ai_ = v.get("from") or {}
    if v.get("item") != "comment" or v.get("verb") != "add" or not v.get("comment_id"):
        return None
    cha, bai = str(v.get("parent_id") or ""), str(v.get("post_id") or "")
    goc = v["comment_id"] if not cha or cha.rsplit("_", 1)[-1] == bai.rsplit("_", 1)[-1] else cha
    return Den(
        BL + goc,
        v["comment_id"],
        v.get("message") or "",
        ai_.get("name") or "",
        "nguoi" if str(ai_.get("id")) == trang else "khach",
        "binh_luan",
        [v["photo"]] if v.get("photo") else [],
        (v.get("post") or {}).get("message") or "",
        trang,
        kenh.giay(v.get("created_time")),
    )


KENH = Messenger()
KENH_META: dict[str, Kenh] = {"page": KENH}  # loại tin của Meta → kênh nhận nó, để kiểm mã khi không biết App ID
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
    ghi_so = await khach.qua_cong(b, c, chu, [], n["ma"])
    try:
        d = await goi(
            k,
            "POST",
            f"{k.bi_mat['trang']}/messages",
            json={
                "recipient": {"comment_id": c["ngoai"][3:]},
                "message": {"text": kenh.tron(chu)[: khach.cac_kenh()[h["loai"]].tran]}
                | ({"metadata": CUA_ZERO} if h["loai"] == "messenger" else {}),
            },
        )
    except Loi as e:
        ghi_so(e.loi)
        raise
    ghi_so("")
    ten = kho.mot(b, "SELECT ten FROM kh_khach WHERE ma=?", c["khach"])["ten"]
    moi = khach.nhan(b, h, Den(str(d["recipient_id"]), str(d["message_id"]), kenh.tron(chu), ten, "nguoi", luc=0))
    if moi:
        kho.ghi(b, "UPDATE kh_tin SET nguoi=? WHERE ma=?", n["ma"], moi["ma"])
    return {"cuoc": moi["cuoc"] if moi else ma}
