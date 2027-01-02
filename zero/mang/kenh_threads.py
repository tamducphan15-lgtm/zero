"""Kênh Threads: bình luận dưới bài Threads của tiệm vào hộp thư, trả lời hiện công khai. Threads không có tin nhắn riêng cho ứng dụng ngoài."""

import json
import os
import time

from .. import kenh
from ..kenh import Den, Kenh, Noi
from ..loi import Loi
from .kenh_messenger import bao_loi
from .su_kien import _dung_ky

GOC = "https://graph.threads.net"
LAM_MOI_SAU = 20 * 86400  # mã truy cập sống 60 ngày, Meta cho làm mới khi còn hạn


async def _goi(token: str, cach: str, duong: str, **ts) -> dict:
    ma, d = await kenh.goi(
        cach, f"{os.environ.get('ZERO_THREADS') or GOC}/{duong}", params=ts, headers={"Authorization": f"Bearer {token}"}
    )
    bao_loi(ma, d, "Threads")
    return d


async def _token(n: Noi) -> str:
    if time.time() - n.bi_mat.get("luc", 0) > LAM_MOI_SAU:
        try:
            d = await _goi(n.bi_mat["token"], "GET", "refresh_access_token", grant_type="th_refresh_token")
            n.luu_khoa(token=d["access_token"], luc=time.time())
        except (Loi, KeyError):
            pass  # mã cũ còn hạn thì vẫn gửi được, hết hạn thì lời gọi kế báo đúng lý do
    return n.bi_mat["token"]


class Threads(Kenh):
    ma, ten, nhan, tran, anh = "threads", "Threads", "goi", 490, False
    hinh, de, phut, can = "threads", "Khó", 30, ["tên miền", "ứng dụng Meta"]
    nang = "Việc này mất chừng 30 phút và cần tài khoản nhà phát triển của Meta, không mất tiền. Nhờ được người làm web thì bấm Chép hướng dẫn gửi họ, họ lấy giúp các mã để điền."
    o = [
        ("token", "Mã truy cập Threads", "Lấy ở bước 5. Mã sống 60 ngày, Zero tự gia hạn."),
        ("bi_mat_app", "Threads app secret", "Lấy ở bước 6. Đây là mã riêng của Threads, khác với App secret ở mục Basic."),
    ]
    cac_buoc = [
        'Mở developers.facebook.com/apps và đăng nhập. Lần đầu, bấm "Get Started" rồi làm theo để có tài khoản nhà phát triển.',
        'Bấm "Create App", đặt tên tuỳ ý. Tới chỗ chọn mục đích, chọn "Access the Threads API".',
        'Bấm "Use cases" ở cột trái, bấm "Customize". Bấm "Add" cạnh hai quyền "threads_read_replies" và "threads_manage_replies".',
        'Mở "Settings", bấm "Add or Remove Threads Test Users", thêm tài khoản Threads của tiệm vào nhóm "Threads Testers". Rồi mở Threads bằng tài khoản đó, vào Cài đặt, mục quyền của trang web, nhận lời mời.',
        'Quay lại "Settings", ở phần tạo mã cho người thử, bấm nút tạo mã cạnh tài khoản của tiệm, đồng ý, rồi chép mã vào ô Mã truy cập Threads.',
        'Cũng ở "Settings", chép "Threads app secret" vào ô Threads app secret.',
    ]
    buoc_sau = [
        'Trong "Use cases", "Customize", "Settings", thêm mục "Get real-time notifications with Threads Webhooks".',
        'Dán địa chỉ nhận tin của Zero vào "Callback URL". Ô "Verify token" gõ chữ gì cũng được, ví dụ zero.',
        'Bật dòng "replies".',
        'Bấm "Publish" ở cột trái. Meta chỉ báo bình luận mới sau khi ứng dụng đã công bố.',
        "Thử: dùng một nick khác bình luận dưới bài Threads của tiệm, bình luận phải hiện ở Hộp thư.",
    ]
    dan_dia_chi = 'Dán vào ô "Callback URL" trong ứng dụng Threads.'

    async def kiem(self, bi_mat: dict) -> dict:
        d = await _goi(bi_mat["token"], "GET", "v1.0/me", fields="id,username")
        return {
            "ngoai": d["id"],
            "ten": "@" + (d.get("username") or d["id"]),
            "bi_mat": {"luc": time.time(), "ten_dung": d.get("username") or ""},
        }

    def doc(self, n: Noi, dau, tho: bytes) -> list[Den]:
        if not _dung_ky(n.bi_mat["bi_mat_app"], tho, dict(dau)):
            raise Loi("Chữ ký không đúng.", ma=401)
        d, ra = json.loads(tho), []
        gt = d.get("values") or []
        cac = [(str(d.get("target_id") or ""), v) for v in (gt if isinstance(gt, list) else [gt])] + [
            (str(e.get("id") or ""), c) for e in d.get("entry") or [] for c in e.get("changes") or []
        ]
        for toi, x in cac:
            v = x.get("value") or {}
            if x.get("field") != "replies" or not v.get("id"):
                continue
            goc, cha = v.get("root_post") or {}, str((v.get("replied_to") or {}).get("id") or "")
            ra.append(
                Den(
                    v["id"] if not cha or cha == str(goc.get("id")) else cha,
                    v["id"],
                    v.get("text") or "",
                    "@" + (v.get("username") or "khách"),
                    "nguoi" if v.get("username") == n.bi_mat.get("ten_dung") else "khach",
                    "binh_luan",
                    bai=goc.get("text") or "",
                    toi=toi if toi == n.ngoai else "",
                    luc=0,
                )
            )
        return ra

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        token = await _token(n)
        khung = await _goi(token, "POST", f"v1.0/{n.ngoai}/threads", media_type="TEXT", text=chu, reply_to_id=cuoc)
        return (await _goi(token, "POST", f"v1.0/{n.ngoai}/threads_publish", creation_id=khung["id"])).get("id", "")


KENH = Threads()
