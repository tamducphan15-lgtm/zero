"""Kênh Zalo Official Account, đường chính thức của Zalo: Zalo gọi vào địa chỉ nhận tin, Zero trả lời bằng tin tư vấn.

Khoá xoay vòng: mã truy cập sống chừng 25 giờ, mã làm mới dùng đúng một lần rồi ra cặp mới. Cặp mới phải vào sổ trước khi dùng, và không bao giờ hai chỗ cùng làm mới một lúc."""

import asyncio
import hashlib
import hmac
import json
import mimetypes
import os
import re
import time
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from .. import kenh, kho, khoa
from ..kenh import Den, Kenh, KhoaHong, Noi, hen, muc
from ..kho_ung_dung import GOI_ZALO_OA
from ..loi import Loi

CAP, API = "https://oauth.zaloapp.com/v4/oa/access_token", "https://openapi.zalo.me"
LAM_MOI_TRUOC = 1800  # giây trước khi mã truy cập hết hạn
_khoa: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
_LOI = {
    -216: ("Zalo không nhận mã truy cập.", "Mở thẻ Kênh, bấm Cấp quyền lại ở kênh này."),
    -224: ("Gói Zalo OA này chưa mở API.", f"Nâng lên {GOI_ZALO_OA}, ở zalo.solutions/oa/pricing."),
    -230: ("Khách chưa nhắn cho OA trong 7 ngày nên không gửi được.", "Khách nhắn lại là gửi được."),
    -232: ("Khách chưa tương tác với OA nên không gửi được.", None),
    -213: ("Khách chưa quan tâm OA.", None),
    -32: ("Zalo báo gửi quá nhanh.", "Đợi vài phút rồi gửi lại."),
}
LOAI = {"sticker": "nhãn dán", "audio": "tin thoại", "video": "video", "file": "tệp", "location": "vị trí", "gif": "ảnh động"}


def _goc(san: str) -> str:
    gia = os.environ.get("ZERO_ZALO_OA")
    return f"{gia}/cap" if gia and san == CAP else gia or san


async def _cap_moi(bm: dict) -> dict:
    return await doi_ma(
        bm,
        "Refresh token chỉ dùng được một lần và sống ba tháng. Bấm Cấp quyền lại, hoặc lấy mã mới ở developers.zalo.me rồi nối lại.",
        refresh_token=bm["lam_moi"],
        grant_type="refresh_token",
    )


async def doi_ma(bm: dict, cach_sua: str, **ts) -> dict:
    """Đổi mã vừa được cấp, hay mã làm mới, lấy cặp mã mới."""
    ma, d = await kenh.goi("POST", _goc(CAP), headers={"secret_key": bm["bi_mat_app"]}, data={"app_id": bm["app"], **ts})
    if not d.get("access_token") or not d.get("refresh_token"):
        raise KhoaHong(f"Zalo không đổi được mã truy cập: {d.get('error_description') or d.get('error_name') or f'mã {ma}'}.", cach_sua)
    return {"token": d["access_token"], "lam_moi": d["refresh_token"], "het": time.time() + float(d.get("expires_in") or 90000)}


async def _token(n: Noi, ep: str = "") -> str:
    """Mã truy cập còn hạn. `ep`: mã vừa bị Zalo chê, phải lấy mã khác."""
    async with _khoa[n.ma]:
        n.bi_mat = khoa.giai(kho.mot(n.bo_nao, "SELECT bi_mat FROM kh_kenh WHERE ma=?", n.ma)["bi_mat"])  # chỗ khác có thể vừa làm mới xong
        if n.bi_mat.get("token") in ("", None, ep) or n.bi_mat["het"] - time.time() < LAM_MOI_TRUOC:
            n.luu_khoa(**await _cap_moi(n.bi_mat))
        return n.bi_mat["token"]


async def _goi(n: Noi, cach: str, duong: str, **kw) -> dict:
    cu = ""
    for _ in range(2):
        cu = await _token(n, cu)
        ma, d = await kenh.goi(cach, _goc(API) + duong, headers={"access_token": cu}, **kw)
        so = int(d.get("error") or 0)
        if so not in (-216, -124):
            break
    if ma >= 300 or so:
        loi, sua = _LOI.get(so, (f"Zalo không nhận: {d.get('message') or f'mã {ma}'} ({so or ma})", None))
        raise (KhoaHong if so in (-216, -124) else Loi)(loi, sua, 503 if ma >= 500 else 400, "mang" if ma >= 500 else "zero")
    return d.get("data") or {}


def ma_xac_thuc(chu: str) -> str:
    """Mã trong tên tệp zalo_verifier, trong thẻ meta, hay dán mỗi mã."""
    m = re.search(r"zalo_verifier([\w-]+)\.html|content\s*=\s*[\"']([\w-]+)|^([\w-]{6,80})$", chu)
    return next((x for x in m.groups() if x), "") if m else ""


class ZaloOA(Kenh):
    ma, ten, nhan, tran, het_han = "zalo_oa", "Zalo OA", "goi", 1900, 7 * 24
    hinh, de, phut, phi, can, dang_nhap = "kho:zalo_oa", "Hơi khó", 20, "mất phí cho Zalo", ["tên miền", GOI_ZALO_OA], "zalo"
    nang = f"Zalo chỉ mở API cho OA từ {GOI_ZALO_OA}."
    hien = {"app", "xac_thuc"}
    o = [
        ("app", "App ID", "Dãy số, lấy ở bước 2."),
        ("bi_mat_app", "App secret key", "Lấy ở bước 2."),
        ("bi_mat_oa", "OA secret key", "Lấy ở mục Webhook. Chưa thấy thì để trống, điền sau khi dán địa chỉ nhận tin."),
        ("lam_moi", "Refresh token", "Lấy ở bước 5, chỉ dùng được một lần."),
        (
            "xac_thuc",
            "Mã xác thực tên miền",
            "Lấy ở bước 6, dạng zalo_verifier....html. Chưa có thì để trống, điền sau bằng nút Thay mã trên thẻ của kênh.",
        ),
    ]
    tuy_o = {"xac_thuc", "bi_mat_oa"}
    cac_buoc = [
        'Mở developers.zalo.me và đăng nhập bằng nick Zalo đang quản trị OA của tiệm. Bấm "Thêm ứng dụng mới", đặt tên tuỳ ý, rồi bật ứng dụng sang trạng thái hoạt động.',
        'Mở ứng dụng, vào "Cài đặt". Chép "ID ứng dụng" vào ô App ID, chép "Khoá bí mật của ứng dụng" vào ô App secret key.',
        'Vào mục "Official Account" của ứng dụng, chọn liên kết với OA của tiệm.',
        'Vào mục "Webhook", chép "OA Secret Key" vào ô OA secret key.',
        'Vào "Công cụ", mở "API Explorer". Chọn ứng dụng và OA của tiệm, bấm "Lấy Access Token", đồng ý, rồi chép dòng "Refresh Token" vào ô Refresh token.',
        'Vào mục "Xác thực domain", gõ tên miền của Zero, chép tên tệp zalo_verifier Zalo đưa vào ô cuối. Khoan bấm Xác thực, để sau khi nối.',
    ]
    buoc_sau = [
        'Quay lại "Xác thực domain" và bấm "Xác thực".',
        'Vào "Webhook", dán địa chỉ nhận tin của Zero vào "Webhook URL" rồi bấm lưu.',
        'Cũng ở "Webhook", bật các sự kiện người dùng gửi tin và OA gửi tin.',
        "Thử: dùng một nick Zalo khác nhắn vào OA, tin phải hiện ở Hộp thư.",
    ]
    dan_dia_chi = 'Dán vào ô "Webhook URL" của ứng dụng Zalo.'

    async def kiem(self, bi_mat: dict) -> dict:
        cap = (
            {k: bi_mat[k] for k in ("token", "lam_moi", "het")} if bi_mat.get("token") else await _cap_moi(bi_mat)
        )  # vừa cấp quyền bằng nút thì đã có cặp mã, không đốt mã làm mới
        ma, d = await kenh.goi("GET", _goc(API) + "/v2.0/oa/getoa", headers={"access_token": cap["token"]})
        oa = d.get("data") or {}
        if not oa.get("oa_id"):
            raise Loi(
                f"Zalo không cho biết đây là OA nào: {d.get('message') or f'mã {ma}'}. Refresh token vừa dán đã dùng mất rồi.",
                "Cấp quyền lại, hoặc lấy Refresh token mới rồi nối lại.",
            )
        return {"ngoai": oa["oa_id"], "ten": oa.get("name") or "Zalo OA", "bi_mat": {**cap, "xac_thuc": ma_xac_thuc(bi_mat["xac_thuc"])}}

    def doc(self, n: Noi, dau, tho: bytes) -> list[Den]:
        d, ky = json.loads(tho), (dau.get("x-zevent-signature") or "").removeprefix("mac=").strip().lower()
        bm = n.bi_mat.get("bi_mat_oa") or ""
        if (
            not ky or not bm
        ):  # Zalo thử địa chỉ trước khi cho thấy OA Secret Key: từ chối thì chủ tiệm không bao giờ lưu được địa chỉ. Trả lời là đã nghe, còn tin thì bỏ
            return []
        dung = (
            hashlib.sha256((str(d.get("app_id") or "") + tho.decode() + str(d.get("timestamp") or "") + bm).encode()).hexdigest(),
            hmac.new(bm.encode(), tho, hashlib.sha256).hexdigest(),
        )
        if not any(hmac.compare_digest(x, ky) for x in dung):
            raise Loi("Chữ ký không đúng.", ma=401)
        su_kien, t = d.get("event_name") or "", d.get("message") or {}
        cua_oa = su_kien.startswith("oa_send_")
        if not (cua_oa or su_kien.startswith("user_send_")) or not t.get("msg_id"):
            return []
        dinh = t.get("attachments") or []
        anh = [a["payload"]["url"] for a in dinh if a.get("type") == "image" and (a.get("payload") or {}).get("url")]
        khac = next((LOAI[a["type"]] for a in dinh if a.get("type") in LOAI), "")
        chu = t.get("text") or (f"[Khách gửi {khac}]" if khac and not cua_oa else "")
        nguoi_, oa = (d["recipient"]["id"], d["sender"]["id"]) if cua_oa else (d["sender"]["id"], d["recipient"]["id"])
        return [
            Den(str(nguoi_), t["msg_id"], chu, vai="nguoi" if cua_oa else "khach", anh=anh, toi=str(oa), luc=kenh.giay(d.get("timestamp")))
        ]

    async def soat(self, n: Noi, h: dict, dia_chi: str) -> list[dict]:
        moc, ra = json.loads(h["moc"]), []
        try:
            oa = await _goi(n, "GET", "/v2.0/oa/getoa")
            goi_ = str(oa.get("package_name") or "")
            ra += [
                muc("Zalo còn cho phép Zero", True),
                muc(
                    f"Gói OA có mở API{f' ({goi_})' if goi_ else ''}",
                    not re.search(r"cơ bản|tiêu chuẩn|basic|standard", goi_, re.I) if goi_ else None,
                    f"Zalo chỉ mở API từ {GOI_ZALO_OA}." + ("" if goi_ else " Zero không xem được OA đang ở gói nào."),
                ),
            ]
        except Loi as e:
            ra.append(muc("Zalo còn cho phép Zero", None if e.loai == "mang" else False, " ".join(filter(None, (e.loi, e.cach_sua)))))
        co, sai, toi = bool(n.bi_mat.get("bi_mat_oa")), moc.get("ky_sai") or "", moc.get("goi") or ""
        ra.append(muc("OA Secret Key", co, "Ở developers.zalo.me, mục Webhook, chép OA Secret Key rồi bấm Điền mã.") | {"o": "bi_mat_oa"})
        ra.append(
            muc(
                "Zalo gọi được tới Zero",
                bool(toi) and not (sai and sai >= toi),
                "Zalo có gọi tới nhưng chữ ký không khớp. OA Secret Key đang sai, chép lại."
                if sai
                else "Chưa thấy Zalo gọi lần nào. Dán địa chỉ nhận tin vào Webhook URL, bấm Kiểm tra rồi lưu.",
            )
        )
        return ra

    def luat(self, c: dict, cuoi: datetime) -> str:
        if datetime.now().astimezone() < cuoi + timedelta(hours=48):
            return f"Miễn phí tới {hen(cuoi + timedelta(hours=48))}, gửi được tới {hen(cuoi + timedelta(days=7))}."
        return f"Đã quá 48 giờ nên Zalo có thể tính 55đ một tin. Gửi được tới {hen(cuoi + timedelta(days=7))}."

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        return (await _goi(n, "POST", "/v3.0/oa/message/cs", json={"recipient": {"user_id": cuoc}, "message": {"text": chu}})).get(
            "message_id", ""
        )

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        if len(du) > 1024 * 1024:
            raise Loi("Zalo OA chỉ nhận ảnh dưới 1 MB.", "Thu nhỏ ảnh rồi gửi lại.")
        tep = await _goi(n, "POST", "/v2.0/oa/upload/image", files={"file": (ten, du, mimetypes.guess_type(ten)[0] or "image/jpeg")})
        return (
            await _goi(
                n,
                "POST",
                "/v3.0/oa/message/cs",
                json={
                    "recipient": {"user_id": cuoc},
                    "message": {
                        "attachment": {
                            "type": "template",
                            "payload": {
                                "template_type": "media",
                                "elements": [{"media_type": "image", "attachment_id": tep["attachment_id"]}],
                            },
                        }
                    },
                },
            )
        ).get("message_id", "")

    async def ten_khach(self, n: Noi, cuoc: str) -> str:
        return (await _goi(n, "GET", "/v3.0/oa/user/detail", params={"data": json.dumps({"user_id": cuoc})})).get("display_name") or ""


KENH = ZaloOA()
router = APIRouter()


@router.get("/zalo_verifier{ma}.html")
def _xac_thuc(ma: str):
    """Zalo mở trang này để tin rằng tên miền là của tiệm. Chỉ trả lời đúng mã đã điền lúc nối."""
    for b in kho.moi_bo_nao():
        if (
            khoa.giai((kho.mot(b, "SELECT bi_mat FROM kh_ung WHERE hang='zalo'") or {"bi_mat": None})["bi_mat"]).get("xac_thuc") == ma
        ):  # Zalo đòi xác thực tên miền trước khi cho cấp quyền, lúc đó chưa có kênh nào
            return _trang_xac_thuc(ma)
        for h in kho.doc(b, "SELECT * FROM kh_kenh WHERE loai='zalo_oa' AND xoa=0"):
            if Noi(b, h).bi_mat.get("xac_thuc") == ma:
                return _trang_xac_thuc(ma)
    raise Loi("Không có trang này.", ma=404)


def _trang_xac_thuc(ma: str) -> HTMLResponse:
    return HTMLResponse(
        f'<!DOCTYPE html>\n<html><head>\n<meta name="zalo-platform-site-verification" content="{ma}" />\n</head><body>There Is No Limit To What You Can Accomplish Using Zalo!</body></html>'
    )
