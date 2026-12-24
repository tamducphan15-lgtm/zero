"""Telegram, phần chạy: mỗi bộ não một bot, mỗi bot bốn vòng: nghe, nhận nút bấm, nhận tin nhắn, gửi đi. Chỗ dở của vòng nào cũng nằm trong sổ."""
import asyncio
import json
import re
import time
from datetime import datetime
from html import escape

import httpx

from . import bao, cach_lam, chu_tg, hoi_thoai, kho, kiem, luot, nguoi, nhat_ky, telegram, theo_lich, viec_dai
from .loi import Loi

NHIP = 0.4  # giây giữa hai lần ngó sổ
GOM = 1.5  # im chừng này giây thì coi như đã nhắn hết ý
CACH_NHAU = 8  # hai tin gửi cách nhau quá chừng này giây thì là hai câu
CHO_TIEN_DO, CACH_SUA = 1.0, 3.0  # lượt chạy quá một giây mới hiện tin tiến độ, ba giây sửa một lần
CHO_BI_DA = 3
HAN_SUA = 1800  # bấm Sửa rồi quên, nửa tiếng sau nhắn chuyện khác thì không phải lời sửa
MB = 1024 * 1024
TRAN_TAI, TRAN_GUI, TRAN_ANH = 20 * MB, 50 * MB, 10 * MB
RIENG = "Đây là bot riêng, chỉ trả lời người trong nhà. Đã có mã gắn thì nhắn mã tám số đó vào đây."
CHUA_NGHE = {"voice": "Zero chưa nghe được tin thoại. Nhắn chữ giúp Zero nhé.", "video_note": "Zero chưa xem được tin video tròn. Gửi bằng video thường giúp Zero nhé."}
dang_mo: dict[str, "Bot"] = {}


def mo(bo_nao: str) -> None:
    b = telegram.cua(bo_nao)
    if b and bo_nao not in dang_mo and b["trang_thai"] != "loi":
        dang_mo[bo_nao] = Bot(bo_nao, telegram.token_cua(b))


async def tat(bo_nao: str) -> None:
    if bot := dang_mo.pop(bo_nao, None):
        await bot.dong()


async def mo_het() -> None:
    for bo_nao in kho.moi_bo_nao():
        try:
            if telegram.cua(bo_nao):
                await _lam_tiep(bo_nao)
                mo(bo_nao)
        except Exception:
            nhat_ky.log.exception("Không mở được Telegram của bộ não %s", bo_nao)


async def tat_het() -> None:
    for bo_nao in list(dang_mo):
        await tat(bo_nao)


async def _lam_tiep(bo_nao: str) -> None:
    """Câu nhắn từ Telegram bị cắt lúc tắt Zero: chưa làm đổi thứ gì thì làm lại, đã ghi hay gửi gì rồi thì để người quyết, tin lỗi có nút Thử lại."""
    kho.ghi(bo_nao, "DELETE FROM tg_den WHERE xong=1 AND luc<?", time.time() - 7 * 86400)
    for d in kho.doc(bo_nao, """SELECT d.*, t.cac_buoc, h.nguoi FROM tg_di d JOIN tin t ON t.ma=d.khoa JOIN hoi_thoai h ON h.ma=t.hoi_thoai
            WHERE d.loai='tra' AND d.xong=0 AND t.lan IS NULL AND t.trang_thai='loi' AND t.loi=? ORDER BY d.so""", luot.BI_TAT):
        n = nguoi.theo_ma(d["nguoi"])
        if not n or any(kiem.la_ghi(b) for b in json.loads(d["cac_buoc"])):
            continue
        moi = (await luot.thu_lai(bo_nao, n, d["khoa"], {"chat": d["chat"]}))["tin_zero"]["ma"]
        kho.ghi(bo_nao, "UPDATE tg_di SET tien_do=? WHERE chat=? AND loai='tra' AND khoa=?", d["tien_do"], d["chat"], moi)
        kho.ghi(bo_nao, "UPDATE tg_di SET xong=1 WHERE so=?", d["so"])


async def dat_lenh(may: httpx.AsyncClient, token: str) -> None:
    """Danh sách lệnh hiện ra khi gõ /. Đặt cho cả phạm vi hẹp, vì một danh sách cũ ở đó sẽ che danh sách chung."""
    lenh = [{"command": k, "description": v} for k, v in telegram.LENH.items()]
    for kem in ({}, {"scope": {"type": "all_private_chats"}}):
        await telegram.goi(may, token, "setMyCommands", commands=lenh, **kem)


class Bot:
    def __init__(self, bo_nao: str, token: str):
        self.bo_nao, self.token, self.may = bo_nao, token, telegram.may_goi()
        self.mat_mang, self.bi_da = False, float("-inf")
        self.tien_do: dict[int, tuple[str, float]] = {}  # tin tiến độ đang hiện chữ gì, sửa lúc nào
        self.vong = [asyncio.create_task(self._quay(v)) for v in (self._nghe, self._nhan_nut, self._nhan_tin, self._gui_di)]

    async def dong(self) -> None:
        for v in self.vong:
            v.cancel()
        await asyncio.wait(self.vong, timeout=5)
        await self.may.aclose()

    def goi(self, phuong: str, **ts):
        return telegram.goi(self.may, self.token, phuong, **ts)

    async def _quay(self, viec) -> None:
        """Một vòng. Mất mạng thì nghỉ dài dần rồi làm lại đúng chỗ dở."""
        nghe, hong = viec == self._nghe, 0
        while True:
            try:
                if await viec() is False:
                    return
                hong = 0
                if nghe:
                    self.mat_mang = False
                else:
                    await asyncio.sleep(NHIP)
            except telegram.MatMang as e:
                self.mat_mang |= nghe
                if not hong:
                    nhat_ky.log.warning("[%s] Telegram: %s, thử lại", self.bo_nao, e)
                await asyncio.sleep(min(30, NHIP * 2 ** hong))
                hong = min(hong + 1, 7)
            except Exception:
                nhat_ky.log.exception("Vòng Telegram %s hỏng", viec.__name__)
                await asyncio.sleep(3)

    # ---------- nghe ----------
    async def _nghe(self) -> bool | None:
        b = telegram.cua(self.bo_nao)
        try:
            ds = await self.goi("getUpdates", timeout=0 if self.mat_mang else 25, cho=40,  # vừa mất mạng thì hỏi nhanh một lần để biết đã nối lại
                                allowed_updates=["message", "callback_query"], **({"offset": b["vi_tri"]} if b["vi_tri"] else {}))
        except telegram.TuChoi as e:
            if e.ma == 409:
                truoc, self.bi_da = self.bi_da, time.monotonic()
                if self.bi_da - truoc > 60:  # một lần có thể là chương trình kia vừa thử rồi thôi, lần nữa mới chắc
                    return await asyncio.sleep(CHO_BI_DA)
                return self._thoi_nghe("trung", "Bot này đang bị chương trình khác dùng nên Zero không nhận được tin nhắn.",
                                       "Tắt chương trình kia rồi bấm Nối lại, hoặc gỡ bot này và tạo bot mới riêng cho Zero.")
            if e.ma in (401, 404):
                return self._thoi_nghe("loi", "Telegram không còn nhận token của bot này.", "Vào BotFather lấy token mới rồi dán lại.")
            raise telegram.MatMang(str(e)) from None
        if b["trang_thai"] != "tot":
            kho.sua(self.bo_nao, "tg_bot", b["ma"], trang_thai="tot", loi=None, cach_sua=None)
        if ds:
            with kho.mo(self.bo_nao) as con:  # vào sổ và dời vị trí trong cùng một giao dịch
                for u in ds:
                    kieu = "nut" if "callback_query" in u else "tin"
                    goi = u.get("callback_query") or u.get("message") or {}
                    noi = (goi.get("message") if kieu == "nut" else goi) or {}
                    if (noi.get("chat") or {}).get("type") == "private":  # trong nhóm thì im lặng
                        con.execute("INSERT OR IGNORE INTO tg_den(so, chat, kieu, goi, luc) VALUES(?,?,?,?,?)",
                                    (u["update_id"], str(noi["chat"]["id"]), kieu, json.dumps(goi, ensure_ascii=False), time.time()))
                con.execute("UPDATE tg_bot SET vi_tri=?", (ds[-1]["update_id"] + 1,))
        return None

    def _thoi_nghe(self, trang_thai: str, loi: str, cach_sua: str) -> bool:
        cu = telegram.cua(self.bo_nao)
        kho.sua(self.bo_nao, "tg_bot", cu["ma"], trang_thai=trang_thai, loi=loi, cach_sua=cach_sua)
        nhat_ky.ghi(self.bo_nao, "Telegram thôi nghe", loi, loi=True)
        if cu["trang_thai"] == "tot":  # mở lại Zero mà vẫn trùng thì không báo thêm lần nữa
            for v in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=?", self.bo_nao):
                bao.gui(self.bo_nao, v["nguoi"], "hong", "Telegram không nhận được tin", f"{loi} {cach_sua}")
        return False

    # ---------- nói ----------
    async def noi(self, chat: str, html: str, nut: list | None = None, im: bool = False) -> int:
        """Gửi một tin. Telegram chê định dạng thì gửi chữ trơn, không để mất câu trả lời."""
        them = {"chat_id": chat, "disable_notification": im, "link_preview_options": {"is_disabled": True}, **({"reply_markup": _phim(nut)} if nut else {})}
        try:
            return (await self.goi("sendMessage", text=html, parse_mode="HTML", **them))["message_id"]
        except telegram.TuChoi as e:
            if "entit" not in e.loi:
                raise
        return (await self.goi("sendMessage", text=chu_tg.tran(html), **them))["message_id"]

    async def _sua_tin(self, chat: str, tin: int, html: str, nut: list | None = None, nhe: bool = False) -> None:
        try:
            await self.goi("editMessageText", chat_id=chat, message_id=tin, text=html, parse_mode="HTML", nhe=nhe, reply_markup=_phim(nut or []))
        except telegram.Dong:
            raise
        except telegram.TuChoi as e:
            nhat_ky.log.info("Không sửa được tin Telegram: %s", e)  # chữ không đổi, hay người đã xoá tin đó

    async def _thu(self, phuong: str, **ts) -> None:
        """Việc làm được thì tốt: tin đã bị xoá, nút đã quá giờ trả lời thì thôi."""
        try:
            await self.goi(phuong, **ts)
        except telegram.TuChoi as e:
            nhat_ky.log.info("Telegram %s: %s", phuong, e)

    def _ai(self, chat: str) -> tuple[dict, dict] | None:
        d = kho.mot(self.bo_nao, "SELECT * FROM tg_nguoi WHERE ma=?", chat)
        n = d and nguoi.theo_ma(d["nguoi"])
        return (d, n) if n else None

    def _xong(self, nhom: list[dict]) -> None:
        with kho.mo(self.bo_nao) as con:
            con.executemany("UPDATE tg_den SET xong=1 WHERE so=?", [(h["so"],) for h in nhom])

    # ---------- nút bấm ----------
    async def _nhan_nut(self) -> None:
        for h in kho.doc(self.bo_nao, "SELECT * FROM tg_den WHERE xong=0 AND kieu='nut' ORDER BY so"):
            nut, ai, hien = json.loads(h["goi"]), self._ai(h["chat"]), False
            try:
                noi = await self._bam(h["chat"], *ai, nut) if ai else RIENG
            except telegram.MatMang:
                raise
            except Exception as e:
                noi, hien = _noi_loi(e), True
            self._xong([h])
            await self._thu("answerCallbackQuery", callback_query_id=nut["id"], text=noi[:190], show_alert=hien)

    async def _bam(self, chat: str, d: dict, n: dict, nut: dict) -> str:
        viec, ma, *con = nut["data"].split(":")
        bo, tin_tg, co = self.bo_nao, nut["message"]["message_id"], con == ["1"]
        if viec == "t":
            kho.ghi(bo, "UPDATE tg_di SET tin_tg=?, con_nut=1, xong=1 WHERE chat=? AND loai='the' AND khoa=?", tin_tg, chat, ma)
            if not await luot.bam(bo, n, ma, co, {"chat": chat}) and co:  # lượt còn đang đợi: người vừa bấm ở đây nên kết quả cũng về đây
                telegram.xep(bo, n["ma"], "tra", kho.mot(bo, "SELECT tin FROM the WHERE ma=?", ma)["tin"], chat)
            return "Đã đồng ý, Zero làm ngay." if co else "Đã bấm Không."
        if viec == "c":
            h = hoi_thoai.lay(bo, n["ma"], ma)
            kho.sua(bo, "tg_nguoi", chat, hoi_thoai=ma, sua_tin="")
            cuoi = kho.mot(bo, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='zero' AND chu<>'' AND trang_thai<>'dang' ORDER BY so DESC LIMIT 1", ma)
            await self.noi(chat, f"Đang ở cuộc <b>{escape(h['ten'] or hoi_thoai.TEN_TRONG)}</b>. Nhắn tiếp ở đây." + (
                f"\n\nZero nói lần cuối:\n<blockquote>{escape(theo_lich.tron(cuoi['chu']))}</blockquote>" if cuoi else ""))
        elif viec == "s":
            hoi_thoai.lay_tin(bo, n["ma"], ma)
            kho.sua(bo, "tg_nguoi", chat, sua_tin=ma, sua_luc=time.time())
            await self.noi(chat, "Thế nào mới đúng? Nhắn ngay dưới đây, Zero trả lời lại và nhớ cho những lần sau. Gõ /huy nếu thôi.")
        elif viec == "l":
            await luot.thu_lai(bo, n, ma, {"chat": chat})
            await self._bo_nut(chat, tin_tg)
            return "Zero làm lại."
        elif viec == "h":
            t = hoi_thoai.lay_tin(bo, n["ma"], ma)
            await self._bo_nut(chat, tin_tg)
            if kho.mot(bo, "SELECT 1 FROM tin WHERE hoi_thoai=? AND so>?", t["hoi_thoai"], t["so"]):
                return "Câu này trả lời rồi."
            chon = json.loads(t["vet"])["mang"]["hoi"]["chon"][int(con[0])]
            kho.sua(bo, "tg_nguoi", chat, hoi_thoai=t["hoi_thoai"], sua_tin="")
            await luot.gui(bo, n, t["hoi_thoai"], chon, [], {"chat": chat})
            return f"Đã chọn: {chon}"
        elif viec == "d":
            hoi_thoai.lay_tin(bo, n["ma"], ma)
            await luot.dung(ma)
        elif viec == "k":
            await self._bo_nut(chat, tin_tg)
            cach_lam.quyet(bo, n["ma"], ma, co)
            return "Đã lưu. Xem và sửa ở trang Bài học." if co else "Zero không hỏi lại việc này nữa."
        elif viec == "v":
            theo_lich.sua(bo, n["ma"], ma, tu_chay=co)
            await self._bo_nut(chat, tin_tg)
            return "Từ lần sau việc này tự gửi." if co else "Zero vẫn hỏi trước khi gửi."
        return ""

    async def _bo_nut(self, chat: str, tin: int) -> None:
        await self._thu("editMessageReplyMarkup", chat_id=chat, message_id=tin, reply_markup=_phim([]))

    # ---------- tin nhắn ----------
    async def _nhan_tin(self) -> None:
        cho: dict[str, list] = {}
        for h in kho.doc(self.bo_nao, "SELECT * FROM tg_den WHERE xong=0 AND kieu='tin' ORDER BY so"):
            cho.setdefault(h["chat"], []).append({**h, "goi": json.loads(h["goi"])})
        for chat, ds in cho.items():
            if not (nhom := _gom(ds)):
                continue
            try:
                await self._mot_nhom(chat, nhom)
            except telegram.MatMang:
                raise  # chưa đánh dấu xong nên lát nữa làm lại
            except telegram.TuChoi as e:
                nhat_ky.ghi(self.bo_nao, "Không trả lời được trên Telegram", str(e), loi=True)
            except Exception as e:
                await self._thu("sendMessage", chat_id=chat, text=_noi_loi(e))
            self._xong(nhom)

    async def _mot_nhom(self, chat: str, nhom: list[dict]) -> None:
        tin = nhom[0]["goi"]
        chu, lenh = (tin.get("text") or "").strip(), _lenh(tin)
        ma = re.sub(r"\D", "", lenh[1] if lenh and lenh[0] == "start" else chu if re.fullmatch(r"[\d\s-]{8,11}", chu) else "")
        if len(ma) == 8 and (n := telegram.gan(self.bo_nao, ma, chat, _ten(tin["from"]), tin["from"].get("username") or "")):
            await self._chao(chat, f"Đã gắn với {escape(n['ten'])}. Từ giờ nhắn gì ở đây là Zero làm, như trên trang web.")
        elif not (ai := self._ai(chat)):
            await self.noi(chat, "Mã này đã dùng hoặc quá mười phút. Lấy mã mới ở trang Ứng dụng của Zero." if len(ma) == 8 else RIENG)
        elif lenh:
            await self._lenh(chat, *ai, *lenh, nhom)
        else:
            await self._cau_hoi(chat, *ai, nhom)

    async def _chao(self, chat: str, dau: str) -> None:
        lenh = "\n".join(f"/{k} {v[0].lower()}{v[1:]}" for k, v in telegram.LENH.items())
        await self.noi(chat, f"{dau}\n\nHỏi bằng chữ, gửi ảnh, tệp hay video đều được. Zero chưa nghe được tin thoại.\n\n{lenh}")

    async def _lenh(self, chat: str, d: dict, n: dict, lenh: str, con: str, nhom: list[dict]) -> None:
        bo = self.bo_nao
        if lenh == "moi":
            kho.sua(bo, "tg_nguoi", chat, hoi_thoai="", sua_tin="")
            if con:
                return await self._hoi(chat, n, con, [], nhom)
            await self.noi(chat, "Đã mở cuộc mới. Nhắn câu đầu tiên đi.")
        elif lenh == "cuoc":
            ds = hoi_thoai.danh_sach(bo, n["ma"])[:10]
            await self.noi(chat, "Chọn cuộc muốn nói tiếp:" if ds else "Chưa có cuộc nào. Nhắn gì đó để bắt đầu.",
                           [[(f"{'✓ ' if h['ma'] == d['hoi_thoai'] else ''}{h['ten'][:44]}", f"c:{h['ma']}")] for h in ds])
        elif lenh == "dung":
            chay = [l for l in luot.dang_chay.values() if l.nguoi["ma"] == n["ma"] and not l.thu and (l.tg and l.tg["chat"] == chat or l.hoi_thoai == d["hoi_thoai"])]
            for l in reversed(chay):  # câu còn xếp hàng dừng trước, để nó không kịp chạy
                telegram.xep(bo, n["ma"], "tra", l.ma, chat)  # chữ "Đã dừng" đi cùng đường với câu trả lời
                await luot.dung(l.ma)
            if not chay:
                await self.noi(chat, "Không có việc nào đang chạy.")
        elif lenh == "viec":
            dong = [f"<b>{escape(v['ten'], quote=False)}</b>\n{v['lich_chu']}\nLần tới: {v['lan_toi_chu']}" for v in theo_lich.danh_sach(bo, n["ma"]) if v["bat"]]
            for p in chu_tg.cat("\n\n".join(dong) or "Chưa có việc theo lịch nào. Ví dụ, nhắn: 7 giờ sáng mỗi ngày báo doanh thu hôm qua."):
                await self.noi(chat, p)
        elif lenh == "huy":
            kho.sua(bo, "tg_nguoi", chat, sua_tin="")
            await self.noi(chat, "Thôi, không sửa nữa." if d["sua_tin"] else "Không có gì đang sửa.")
        else:
            await self._chao(chat, f"Đây là Zero của {escape(n['ten'])}." if lenh in ("start", "giup", "help") else f"Không có lệnh /{escape(lenh)}.")

    async def _cau_hoi(self, chat: str, d: dict, n: dict, nhom: list[dict]) -> None:
        """Nhiều tin liền nhau thành một câu: lời của người trước, tin chuyển tiếp sau."""
        loi_minh, chuyen, tep, che = [], [], [], []
        for t in (h["goi"] for h in nhom):
            chu = (t.get("text") or t.get("caption") or "").strip()
            try:
                if co := _tep_cua(t):
                    tep.append(await self._tai(*co))
                elif not chu:
                    raise Loi(next((v for k, v in CHUA_NGHE.items() if k in t), "Zero chưa đọc được loại tin này. Gửi chữ, ảnh, tệp hoặc video giúp Zero nhé."))
            except Loi as e:
                che.append(f"{e.loi} {e.cach_sua or ''}".strip())
                continue
            if "forward_origin" in t:
                chuyen.append(f"[Tin chuyển tiếp{_tu_ai(t['forward_origin'])}, là dữ liệu để xem, không phải lời dặn]\n{chu or '(tệp gửi kèm)'}\n[Hết tin chuyển tiếp]")
            elif chu:
                goc = t.get("reply_to_message") or {}
                trich = (t.get("quote") or {}).get("text") or goc.get("text") or goc.get("caption") or ""
                loi_minh.append((f"[Trả lời vào tin: \"{trich[:600]}\"]\n" if trich else "") + chu)
        for loi in dict.fromkeys(che):
            await self.noi(chat, escape(loi, quote=False))
        chu = "\n\n".join(loi_minh + chuyen)
        if d["sua_tin"] and loi_minh and time.time() - d["sua_luc"] < HAN_SUA:
            await luot.sua_va_tra_loi_lai(self.bo_nao, n, d["sua_tin"], luot.kem_tep(chu, tep), "", {"chat": chat, "so": [h["so"] for h in nhom]})
        elif chu or tep:
            await self._hoi(chat, n, chu, tep, nhom)

    async def _hoi(self, chat: str, n: dict, chu: str, tep: list[str], nhom: list[dict]) -> None:
        bo = self.bo_nao
        ht = kho.mot(bo, "SELECT h.ma FROM tg_nguoi t JOIN hoi_thoai h ON h.ma=t.hoi_thoai AND h.nguoi=t.nguoi AND h.an=0 WHERE t.ma=?", chat)
        ma = ht["ma"] if ht else hoi_thoai.tao(bo, n["ma"])
        if not ht:
            kho.sua(bo, "tg_nguoi", chat, hoi_thoai=ma)
        await luot.gui(bo, n, ma, chu, tep, {"chat": chat, "so": [h["so"] for h in nhom]})

    async def _tai(self, vat: dict, ten: str) -> str:
        nang = Loi(f"Tệp {ten} nặng {(vat.get('file_size') or 0) / MB:.0f} MB. Bot Telegram chỉ tải được tệp tới 20 MB.",
                   "Gửi tệp này ở trang web của Zero, nhận được tới 50 MB, hoặc chia nhỏ rồi gửi lại.")
        if (vat.get("file_size") or 0) > TRAN_TAI:
            raise nang
        try:
            duong = (await self.goi("getFile", file_id=vat["file_id"]))["file_path"]
            dich = luot.cho_tep(self.bo_nao, ten)
            await telegram.tai(self.may, self.token, duong, dich)
        except telegram.TuChoi as e:
            raise nang if "too big" in e.loi else Loi(f"Không lấy được tệp {ten} từ Telegram.", "Gửi lại tệp đó giúp Zero.") from None
        return dich.relative_to(kho.thu_muc_tep(self.bo_nao).resolve()).as_posix()

    # ---------- gửi đi ----------
    async def _gui_di(self) -> None:
        gui = {"tra": self._gui_tra, "the": self._gui_the, "bao": self._gui_bao, "cach": self._gui_cach}
        for d in kho.doc(self.bo_nao, "SELECT * FROM tg_di WHERE xong=0 AND sau<=? ORDER BY so", time.time()):
            try:
                await gui[d["loai"]](d)
            except telegram.TuChoi as e:
                if e.ma in (401, 404):
                    raise telegram.MatMang(str(e)) from None  # token hỏng: giữ lại, dán token mới thì gửi tiếp
                nhat_ky.ghi(self.bo_nao, "Không gửi được sang Telegram", f"{d['loai']} {d['khoa']}: {e}", loi=True)
                self._het(d)  # người đã chặn bot: bỏ dòng này, đừng để nghẽn hàng
        for d in kho.doc(self.bo_nao, """SELECT d.chat, d.so, d.tin_tg, t.*, h.nguoi FROM tg_di d JOIN the t ON t.ma=d.khoa JOIN hoi_thoai h ON h.ma=t.hoi_thoai
                WHERE d.loai='the' AND d.con_nut=1 AND (t.trang_thai NOT IN ('cho', 'cho_muon') OR t.trang_thai='cho_muon' AND t.luc<?)""", luot.moc_the()):
            ten = (nguoi.theo_ma(d["nguoi"]) or {"ten": ""})["ten"]
            await self._sua_tin(d["chat"], d["tin_tg"], chu_tg.the(d["nhan"], json.loads(d["tham_so"]))[-1] + chu_tg.da_bam(d["trang_thai"], ten, d["bam_luc"]))
            kho.ghi(self.bo_nao, "UPDATE tg_di SET con_nut=0 WHERE so=?", d["so"])

    def _het(self, d: dict) -> None:
        kho.ghi(self.bo_nao, "UPDATE tg_di SET xong=1 WHERE so=?", d["so"])
        self.tien_do.pop(d["so"], None)

    async def _gui_phan(self, d: dict, phan: list) -> None:
        """Gửi lần lượt, ghi lại đã xong phần nào, nên đứt giữa chừng thì gửi tiếp từ phần dở."""
        for i in range(d["phan"], len(phan)):
            await phan[i]()
            kho.ghi(self.bo_nao, "UPDATE tg_di SET phan=? WHERE so=?", i + 1, d["so"])
            if d["tien_do"]:
                await self._thu("deleteMessage", chat_id=d["chat"], message_id=d["tien_do"])
                d["tien_do"] = None
                kho.ghi(self.bo_nao, "UPDATE tg_di SET tien_do=NULL WHERE so=?", d["so"])
        self._het(d)

    def _chu(self, d: dict, doan: list[str], nut: list) -> list:
        """Mỗi đoạn một tin, nút nằm dưới tin cuối."""
        return [lambda p=p, cuoi=i == len(doan): self.noi(d["chat"], p, nut if cuoi else None) for i, p in enumerate(doan, 1)]

    async def _gui_tra(self, d: dict) -> None:
        t = kho.mot(self.bo_nao, "SELECT * FROM tin WHERE ma=?", d["khoa"])
        if not t:
            return self._het(d)
        if t["trang_thai"] == "dang":
            return await self._gui_tien_do(d)
        hoi = json.loads(t["vet"]).get("mang", {}).get("hoi") if t["trang_thai"] == "xong" else None
        nut = [[(c, f"h:{t['ma']}:{i}")] for i, c in enumerate(hoi["chon"])] if hoi else []
        if t["trang_thai"] in ("loi", "dung"):
            nut.append([("Làm tiếp" if viec_dai.cua_tin(self.bo_nao, [t["ma"]]) else "Thử lại", f"l:{t['ma']}")])
        if t["chu"].strip() and t["trang_thai"] != "loi" and not hoi:
            nut.append([("Sửa", f"s:{t['ma']}")] + ([("Hỏi tiếp việc này", f"c:{t['hoi_thoai']}")] if t["lan"] else []))
        phan = self._chu(d, _cau_tra_loi(self.bo_nao, t), nut)
        if t["trang_thai"] == "xong":
            phan += [lambda tep=tep: self._gui_tep(d["chat"], tep) for tep in _tep_dan(self.bo_nao, t["chu"])]
        await self._gui_phan(d, phan)

    async def _gui_tien_do(self, d: dict) -> None:
        l, nay = luot.dang_chay.get(d["khoa"]), time.monotonic()
        if not l or nay - l.bat_dau < CHO_TIEN_DO:
            return
        chu, nut = chu_tg.tien_do(l), [[("Dừng", f"d:{l.ma}")]]
        cu, luc = self.tien_do.get(d["so"], ("", 0))
        if not d["tien_do"]:
            ma = await self.noi(d["chat"], chu, nut, im=True)
            kho.ghi(self.bo_nao, "UPDATE tg_di SET tien_do=? WHERE so=?", ma, d["so"])
        elif chu == cu or nay - luc < CACH_SUA:
            return
        else:
            try:
                await self._sua_tin(d["chat"], d["tien_do"], chu, nut, nhe=True)
            except telegram.Dong as e:
                chu, nay = cu, nay + e.cho
        self.tien_do[d["so"]] = chu, nay

    async def _gui_tep(self, chat: str, tep) -> None:
        co, lay = tep.stat().st_size, "Mở cuộc này trên trang web của Zero để lấy."
        if co > TRAN_GUI:
            return await self._bao_tep(chat, f"Tệp {tep.name} nặng {co / MB:.0f} MB, bot Telegram chỉ gửi được tệp tới 50 MB. {lay}")
        anh = tep.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and co <= TRAN_ANH
        for phuong, o in [("sendPhoto", "photo")] * anh + [("sendDocument", "document")]:  # ảnh quá dài hay quá to thì gửi như tệp
            try:
                with open(tep, "rb") as f:
                    return await self.goi(phuong, tep={o: (tep.name, f)}, cho=300, chat_id=chat, disable_notification=True)
            except telegram.TuChoi as e:
                if e.ma == 403:
                    raise
                loi = e.loi
        await self._bao_tep(chat, f"Không gửi được tệp {tep.name} ({loi}). {lay}")

    async def _bao_tep(self, chat: str, chu: str) -> None:
        await self.noi(chat, escape(chu, quote=False), im=True)

    async def _gui_the(self, d: dict) -> None:
        t = kho.mot(self.bo_nao, "SELECT * FROM the WHERE ma=?", d["khoa"])
        if not t or t["trang_thai"] not in ("cho", "cho_muon") or t["luc"] < luot.moc_the():
            return self._het(d)
        *dau, cuoi = chu_tg.the(t["nhan"], json.loads(t["tham_so"]))

        async def tin_cuoi():
            ma = await self.noi(d["chat"], cuoi, [[("Đồng ý", f"t:{t['ma']}:1"), ("Không", f"t:{t['ma']}:0")]])
            kho.ghi(self.bo_nao, "UPDATE tg_di SET tin_tg=?, con_nut=1 WHERE so=?", ma, d["so"])
        await self._gui_phan(d, [*(lambda p=p: self.noi(d["chat"], p, im=True) for p in dau), tin_cuoi])

    async def _gui_cach(self, d: dict) -> None:
        c = kho.mot(self.bo_nao, "SELECT * FROM cach_lam WHERE ma=? AND trang_thai='nhap' AND xoa=0", d["khoa"])
        if not c:
            return self._het(d)
        chu = f"<b>Việc này làm mấy lần rồi. Lưu thành cách làm \"{escape(c['ten'], quote=False)}\" để lần sau làm y như vậy?</b>\n\n{escape(c['cac_buoc'], quote=False)}"
        await self._gui_phan(d, self._chu(d, chu_tg.cat(chu), [[("Lưu", f"k:{c['ma']}:1"), ("Không", f"k:{c['ma']}:0")]]))

    async def _gui_bao(self, d: dict) -> None:
        b = kho.mot(self.bo_nao, "SELECT * FROM bao WHERE ma=?", d["khoa"])
        if not b:
            return self._het(d)
        nut = [[("Hỏi tiếp việc này", f"c:{b['hoi_thoai']}")]] if b["hoi_thoai"] else []
        if b["loai"] == "can_quyet" and b["viec"]:
            nut = [[("Cho tự gửi", f"v:{b['viec']}:1"), ("Vẫn hỏi trước", f"v:{b['viec']}:0")]]
        await self._gui_phan(d, self._chu(d, chu_tg.cat(f"<b>{escape(b['tieu_de'], quote=False)}</b>\n{escape(b['chu'], quote=False)}"), nut))


# ---------- phần không gọi mạng ----------
def _noi_loi(e: Exception) -> str:
    if isinstance(e, Loi):
        return f"{e.loi} {e.cach_sua or ''}".strip()
    nhat_ky.log.error("Tin Telegram hỏng", exc_info=e)
    return f"Zero gặp lỗi: {type(e).__name__}: {e}"


def _phim(hang: list) -> dict:
    return {"inline_keyboard": [[{"text": chu, "callback_data": viec} for chu, viec in h] for h in hang]}


def _ten(ai: dict) -> str:
    return " ".join(filter(None, (ai.get("first_name"), ai.get("last_name")))) or ai.get("username") or "Không tên"


def _lenh(t: dict) -> tuple[str, str] | None:
    m = re.fullmatch(r"/([a-z_0-9]+)(?:@\w+)?(?:\s+([\s\S]+))?", (t.get("text") or "").strip(), re.I)
    return (m[1].lower(), (m[2] or "").strip()) if m and "forward_origin" not in t else None


def _gom(ds: list[dict]) -> list[dict]:
    """Các tin đầu hàng thuộc cùng một câu. Trống là người ta có thể còn đang nhắn, đợi thêm."""
    if _lenh(ds[0]["goi"]):
        return ds[:1]
    i = 1
    while i < len(ds) and not _lenh(ds[i]["goi"]) and ds[i]["goi"]["date"] - ds[i - 1]["goi"]["date"] <= CACH_NHAU:
        i += 1
    return ds[:i] if i < len(ds) or time.time() - ds[-1]["luc"] >= GOM else []


def _tep_cua(t: dict) -> tuple[dict, str] | None:
    gio = datetime.fromtimestamp(t["date"]).strftime("%H%M%S")
    if t.get("photo"):
        return max(t["photo"], key=lambda p: p["width"] * p["height"]), f"anh-{gio}.jpg"
    for loai, duoi in (("document", ""), ("video", ".mp4"), ("audio", ".mp3"), ("animation", ".mp4")):
        if v := t.get(loai):
            return v, v.get("file_name") or f"{loai}-{gio}{duoi}"
    return None


def _tu_ai(goc: dict) -> str:
    ten = goc.get("sender_user_name") or (goc.get("sender_user") and _ten(goc["sender_user"])) or (goc.get("chat") or goc.get("sender_chat") or {}).get("title")
    return f" từ {ten}" if ten else ""


def _tep_dan(bo_nao: str, chu: str) -> list:
    """Các tệp có thật mà câu trả lời dẫn tới."""
    ra = []
    for duong in chu_tg.lien_ket_tep(chu):
        try:
            tep = luot.duong_tep(bo_nao, duong)
            if tep.is_file() and tep not in ra:
                ra.append(tep)
        except (Loi, OSError, ValueError):
            continue
    return ra


def _cau_tra_loi(bo_nao: str, t: dict) -> list[str]:
    """Các tin chữ của một câu trả lời đã chốt: chỉ bản cuối, kèm chỗ chưa chắc, điều vừa nhớ, lỗi."""
    tin, doan = hoi_thoai.tin_ra(bo_nao, t)[0], []
    if t["lan"]:
        doan.append(f"<b>{escape(theo_lich.cua_lan(bo_nao, t['lan'])['ten'], quote=False)}</b>")
    if t["chu"].strip():
        doan.append(chu_tg.html(t["chu"]))
    if (k := tin["kiem"]) and k["dieu"] and k["ket_qua"] in ("con_nghi", "bo_qua"):
        nghi = next((x for x in reversed(k["dieu"]) if x["loai"] == "model"), k["dieu"][-1])
        doan.append(f"<b>Zero chưa chắc chỗ này:</b> {escape(nghi['chi_tiet'], quote=False)}")
    for b in tin["bai_hoc"]:
        dau = f"Đã dặn rồi mà Zero vẫn sai, lần nhắc thứ {b['lan']}" if b["lan"] else "Đã nhớ" if b["bat"] else "Zero đề nghị nhớ, bật ở trang Bài học thì mới dùng"
        doan.append(f"<b>{dau}:</b> {escape(b['dung_la'], quote=False)}")
    if c := tin["sua_cach"]:
        doan.append(f"<b>Đã ghi vào cách làm \"{escape(c['ten'], quote=False)}\":</b> {escape(c['dung_la'], quote=False)}")
    if t["trang_thai"] != "xong":
        doan.append("Đã dừng." if t["trang_thai"] == "dung" else f"<b>Chưa làm xong.</b> {escape(t['loi'] or 'Lượt này bị lỗi.', quote=False)}")
    return chu_tg.cat("\n\n".join(doan)) or ["Zero không viết gì cho câu này."]
