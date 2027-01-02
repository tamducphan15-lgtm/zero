"""Telegram, phần sổ sách: gọi API, nối bot, gắn người, hàng đợi tin gửi đi. Vòng chạy của bot ở `tg_bot.py`."""

import asyncio
import functools
import logging
import os
import secrets
import time

import httpx

from . import kho, khoa, nguoi, nhat_ky
from .loi import Loi

GOC = "https://api.telegram.org"
DO_GIANH = 25  # giây giữ máy lúc nối để xem có chương trình khác cũng đang nghe bot này: chương trình kia bị báo trùng thì có thể 20 giây sau mới gọi lại
HAN_MA = 600
CHO_THE = 60  # thẻ hiện trên trang web quá chừng này giây chưa ai bấm thì gửi sang Telegram
LENH = {
    "moi": "Mở cuộc mới",
    "cuoc": "Chọn trong mười cuộc gần nhất",
    "dung": "Dừng việc đang làm",
    "ke_hoach": "Chỉ lập kế hoạch, bấm mới làm",
    "nho": "Nhớ một điều",
    "gon": "Nén cuộc dài, giữ điều đã chốt",
    "doi_model": "Đổi model cho cuộc này",
    "xuat": "Lấy cả cuộc thành tệp",
    "viec": "Xem việc theo lịch",
    "thoai": "Bật hay tắt trả lời bằng tin thoại",
    "huy": "Thôi không sửa nữa",
    "giup": "Cách dùng",
}
LENH_NHOM = ("moi", "dung", "giup")
TAO_MOI = "Mở BotFather, gõ /newbot để tạo một bot mới riêng cho Zero, rồi dán token của bot đó vào đây."

# Token nằm trong địa chỉ, mà httpx ghi địa chỉ ở mức INFO
for _ten in ("httpx", "httpcore"):
    logging.getLogger(_ten).setLevel(logging.WARNING)


# ---------- gọi API ----------
class MatMang(Exception):
    """Không tới được Telegram hoặc máy chủ của họ trục trặc: thử lại sau."""


class TuChoi(Exception):
    """Telegram hiểu lời gọi và không nhận. `ma` là mã lỗi, `loi` là lời của Telegram."""

    def __init__(self, ma: int, loi: str):
        super().__init__(f"Telegram báo {ma}: {loi}")
        self.ma, self.loi = ma, loi


class Dong(TuChoi):
    """429, phải đợi `cho` giây."""

    def __init__(self, cho: float):
        super().__init__(429, f"quá nhiều tin, đợi {cho} giây")
        self.cho = cho


@functools.cache
def _chung_chi():
    return httpx.create_ssl_context()  # đọc bộ chứng chỉ mất một phần mười giây, dùng chung một lần


def may_goi() -> httpx.AsyncClient:
    return httpx.AsyncClient(verify=_chung_chi())


def _goc() -> str:
    return os.environ.get("ZERO_TELEGRAM") or GOC


async def goi(may: httpx.AsyncClient, token: str, phuong: str, tep: dict | None = None, cho: float = 30, nhe: bool = False, **ts):
    """Một lời gọi. Lỗi ném ra không bao giờ mang địa chỉ, vì trong địa chỉ có token. `nhe`: đang bị chặn nhịp thì bỏ, không đứng đợi."""
    while True:
        try:
            kem = {"data": {k: str(v) for k, v in ts.items()}, "files": tep} if tep else {"json": ts}
            tra = await may.post(f"{_goc()}/bot{token}/{phuong}", timeout=httpx.Timeout(cho, connect=10), **kem)
            kq = tra.json()
        except (httpx.HTTPError, httpx.InvalidURL, ValueError) as e:
            raise MatMang(type(e).__name__) from None
        if kq.get("ok"):
            return kq["result"]
        ma, loi = kq.get("error_code") or tra.status_code, kq.get("description") or ""
        if ma >= 500:
            raise MatMang(f"Telegram báo {ma}")
        if ma != 429:
            raise TuChoi(ma, loi)
        doi = (kq.get("parameters") or {}).get("retry_after") or 1
        if nhe:
            raise Dong(doi)
        for ten in tep or {}:
            tep[ten][1].seek(0)
        await asyncio.sleep(doi)


async def tai(may: httpx.AsyncClient, token: str, duong: str, dich) -> None:
    try:
        async with may.stream("GET", f"{_goc()}/file/bot{token}/{duong}", timeout=60) as t:
            if t.status_code >= 500:
                raise MatMang(f"Telegram báo {t.status_code}")
            if t.status_code != 200:
                raise TuChoi(t.status_code, "không tải được tệp")
            with open(dich, "wb") as f:
                async for khuc in t.aiter_bytes():
                    f.write(khuc)
    except (httpx.HTTPError, httpx.InvalidURL) as e:
        raise MatMang(type(e).__name__) from None


# ---------- nối, gỡ ----------
def cua(bo_nao: str) -> dict | None:
    return kho.mot(bo_nao, "SELECT * FROM tg_bot")


def token_cua(b: dict) -> str:
    return khoa.giai(b["bi_mat"])["token"]


def _xoa_het(con) -> None:
    for bang in ("tg_bot", "tg_nguoi", "tg_ma", "tg_den", "tg_di", "tg_nhom"):
        con.execute(f"DELETE FROM {bang}")


# ---------- gắn người ----------
def tao_ma(bo_nao: str, nguoi_: str) -> dict:
    """Mã một lần, mười phút. Bấm đường dẫn, hoặc gõ tám số đó cho bot đều gắn được."""
    b = cua(bo_nao)
    if not b:
        raise Loi("Chưa nối bot nào.", ma=404)
    ma = f"{secrets.randbelow(10**8):08d}"
    kho.ghi(bo_nao, "DELETE FROM tg_ma WHERE nguoi=? OR het_han<?", nguoi_, time.time())
    kho.them(bo_nao, "tg_ma", ma=ma, nguoi=nguoi_, het_han=time.time() + HAN_MA)
    return {"ma": f"{ma[:4]} {ma[4:]}", "dia_chi": f"https://t.me/{b['ten_dung']}?start={ma}", "phut": HAN_MA // 60}


def gan(bo_nao: str, ma: str, chat: str, ten: str, ten_dung: str) -> dict | None:
    """Đổi mã lấy người. Trống là mã sai, đã dùng, hay quá hạn."""
    with kho.mo(bo_nao) as con:
        con.execute("BEGIN IMMEDIATE")
        h = con.execute("DELETE FROM tg_ma WHERE ma=? AND het_han>? RETURNING nguoi", (ma, time.time())).fetchall()
        n = nguoi.theo_ma(h[0]["nguoi"]) if h else None
        if n:
            con.execute(
                "INSERT OR REPLACE INTO tg_nguoi(ma, nguoi, ten, ten_dung, luc) VALUES(?,?,?,?,?)",
                (chat, n["ma"], ten, ten_dung, kho.bay_gio()),
            )
    if n:
        nhat_ky.ghi(bo_nao, "Gắn Telegram", f"{ten} là {n['ten']}")
    return n


def go_nguoi(bo_nao: str, chat: str) -> None:
    if not kho.ghi(bo_nao, "DELETE FROM tg_nguoi WHERE ma=?", chat):
        raise Loi("Tài khoản Telegram này không còn gắn.", ma=404)
    for bang, cot in (("tg_di", "chat"), ("tg_nhom", "ma")):  # cả những cuộc của người này trong các nhóm
        kho.ghi(bo_nao, f"DELETE FROM {bang} WHERE {cot}=? OR {cot} LIKE ?", chat, f"%:{chat}")
    nhat_ky.ghi(bo_nao, "Gỡ một tài khoản Telegram", chat)


def cho_rieng(chat: str) -> str:
    """Thẻ Đồng ý, điều riêng của câu hỏi từ nhóm thì về chat riêng của người đó, không bày ra giữa nhóm. Trống là mọi máy của họ."""
    return "" if ":" in chat else chat


def chat_cua(bo_nao: str, nguoi_: str) -> list[str]:
    return [h["ma"] for h in kho.doc(bo_nao, "SELECT ma FROM tg_nguoi WHERE nguoi=?", nguoi_)]


# ---------- hàng đợi gửi đi: mỗi thứ một dòng cho mỗi máy, ghi cùng lúc với chuyện sinh ra nó ----------
def xep(bo_nao: str, nguoi_: str, loai: str, khoa_: str, chat: str = "", sau: float = 0) -> None:
    """`loai`: tra (câu trả lời, khoá là tin), noi (chính câu đó bằng tin thoại), the (thẻ), bao (dòng chuông), cach (hỏi có lưu cách làm không). Đã xếp rồi thì thôi."""
    for c in [chat] if chat else chat_cua(bo_nao, nguoi_):
        kho.ghi(
            bo_nao, "INSERT OR IGNORE INTO tg_di(chat, loai, khoa, sau) VALUES(?,?,?,?)", c, loai, khoa_, time.time() + sau if sau else 0
        )


def chat_doi(bo_nao: str, tin: str) -> str | None:
    """Cuộc Telegram đang đợi câu trả lời này."""
    d = kho.mot(bo_nao, "SELECT chat FROM tg_di WHERE loai='tra' AND khoa=? AND xong=0", tin)
    return d and d["chat"]


def ghi_cung(con, tg: dict, tin: str) -> None:
    """Cùng giao dịch với tin trả lời vừa mở: tin nhắn tới coi như đã nhận, câu trả lời nằm chờ gửi. Tắt máy lúc nào cũng không mất, không làm hai lần."""
    con.executemany("UPDATE tg_den SET xong=1 WHERE so=?", [(s,) for s in tg.get("so", ())])
    con.execute(
        "INSERT OR IGNORE INTO tg_di(chat, loai, khoa, tra_loi, nghe) VALUES(?, 'tra', ?, ?, ?)",
        (tg["chat"], tin, tg.get("tra_loi"), tg.get("nghe", "")),
    )
    con.execute("UPDATE tg_nguoi SET sua_tin='' WHERE ma=?", (tg["chat"],))
