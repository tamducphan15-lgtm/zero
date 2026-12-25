"""Giọng nói trên trang web: nói để gõ, gọi thoại, đọc to câu trả lời. Câu nói đi vào hội thoại như chat thường, chỉ khác là model nhanh đáp trước.

Tiếng nói tới máy chủ qua một ổ cắm, và chỉ khi người dùng chọn nghe trên máy này. Máy nghe, máy đọc ở `may_tieng.py`, luật đọc số và bỏ Markdown ở `doc_loi.py`."""
import asyncio
import json

import mcp.types as mt
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse

from .. import doc_loi, hoi_thoai, kho, luot, may_tieng, nhat_ky
from ..duong import ai, bo, can, duoc_vao
from ..loi import Loi
from ..xung_ho import anh

BANG = ["CREATE TABLE giong_dat(nguoi TEXT PRIMARY KEY, dat TEXT NOT NULL)"]
router = APIRouter()
# nghe: trống là chưa chọn, trinh_duyet, may. telegram: khi nào trả lời bằng tin thoại. rieng: {mã chuyên gia: giọng}, trống là theo giọng chung
MAC_DINH = {"nghe": "", "giong": "hoai_my", "toc": 1.0, "telegram": "khi_thoai", "rieng": {}}
CHON = {"nghe": ("", "trinh_duyet", "may"), "giong": tuple(g["ma"] for g in may_tieng.GIONG), "telegram": ("khi_thoai", "luon", "khong")}
THU = "Chào {}. Hôm nay bán được 12.500.000 đ, tăng 8% so với hôm qua."
TRAN_THOAI, TRAN_TIN_THOAI = 700, 1500  # số chữ đọc ra trong một câu trả lời lúc gọi, trong một tin thoại Telegram
CON_NUA = "Phần còn lại {} xem trên màn hình."

CONG_CU = [mt.Tool(name="giao_lai", description="Chỉ dùng khi đang gọi thoại: giao câu này cho model chính làm. Gọi xong là hết phần của bạn.", inputSchema={"type": "object", "properties": {}})]


def goi(l, ten: str, a: dict) -> str:
    if not l.thoai or l.chuyen:
        return "Bạn đang là model chính. Làm luôn việc này."
    l.chuyen = "xin"
    return "Đã giao cho model chính."


def kem_cau(l) -> str:
    return ("[Đang gọi thoại. Câu dưới đây do máy nghe ra chữ, không dấu câu, có thể sai vài từ: đoán theo ngữ cảnh, chỉ hỏi lại khi đoán sai là hỏng việc. Câu trả lời được đọc thành tiếng: "
            "nói như người nói chuyện, một tới ba câu ngắn, không danh sách, không bảng, không Markdown, không đường dẫn. Trả lời được ngay thì trả lời. Việc phải mở tệp, tra ứng dụng, tính số liệu, "
            "soạn tài liệu, gửi hay sửa thứ gì thì nói đúng một câu ngắn là đang làm, rồi gọi `giao_lai` ngay, đừng tự làm.]\n") if l.thoai else ""


# ---------- cài đặt ----------
def dat(bo_nao: str, nguoi: str) -> dict:
    h = kho.mot(bo_nao, "SELECT dat FROM giong_dat WHERE nguoi=?", nguoi)
    return MAC_DINH | (json.loads(h["dat"]) if h else {})


def giong_cua(bo_nao: str, nguoi: str, chuyen_gia: str = "") -> tuple[str, float]:
    """Giọng và tốc độ để đọc cho người này nghe. Chuyên gia nào có giọng riêng thì dùng giọng đó."""
    d = dat(bo_nao, nguoi)
    return d["rieng"].get(chuyen_gia) or d["giong"], d["toc"]


def dat_lai(bo_nao: str, nguoi: str, **moi) -> dict:
    for k, v in moi.items():
        if k not in MAC_DINH or k in CHON and v not in CHON[k] or k == "toc" and not (isinstance(v, int | float) and 0.5 <= v <= 2):
            raise Loi(f"Không đặt được {k}.")
    d = dat(bo_nao, nguoi) | moi
    kho.ghi(bo_nao, "INSERT OR REPLACE INTO giong_dat(nguoi, dat) VALUES(?,?)", nguoi, json.dumps(d))
    return d


def _ra(b: str, n: dict) -> dict:
    return {"dat": dat(b, n["ma"]), "giong": [{"ma": g["ma"], "ten": g["ten"], "tren_may": isinstance(g["noi"], int)} for g in may_tieng.GIONG], "goi": {k: g.ra() for k, g in may_tieng.GOI.items()}}


@router.get("/api/giong")
def _xem(n: dict = Depends(ai), b: str = Depends(bo)):
    return _ra(b, n)


@router.patch("/api/giong")
def _sua(moi: dict = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    dat_lai(b, n["ma"], **moi)
    return _ra(b, n)


@router.post("/api/giong/tai/{ma}")
async def _tai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    if ma not in may_tieng.GOI:
        raise Loi("Không có bộ này.", ma=404)
    may_tieng.tai(ma)
    return _ra(b, n)


# ---------- đọc to ----------
def _tieng(cac_cau, giong: str, toc: float) -> StreamingResponse:
    async def dong():
        async for tieng in _lan_luot(cac_cau, giong, toc):
            yield tieng
    return StreamingResponse(dong(), media_type="audio/mpeg", headers={"Cache-Control": "no-store"})


async def _lan_luot(cac_cau: list[str], giong: str, toc: float):
    """Tiếng của từng câu, đúng thứ tự. Lúc câu này đang phát thì câu sau đã được chuẩn bị."""
    viec = None
    try:
        for i, cau in enumerate(cac_cau):
            nay = viec or asyncio.create_task(may_tieng.doc(cau, giong, toc))
            viec = asyncio.create_task(may_tieng.doc(cac_cau[i + 1], giong, toc)) if i + 1 < len(cac_cau) else None
            yield await nay
    finally:
        if viec:
            viec.cancel()


@router.get("/api/giong/thu")
def _thu(giong: str, toc: float = 1, n: dict = Depends(ai)):
    return _tieng([THU.format(anh(n))], giong, toc)


@router.get("/api/giong/doc/{ma}")
async def _doc(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    t = hoi_thoai.lay_tin(b, n["ma"], ma)
    cau = [c for c in doc_loi.tach(t["chu"])[0] if doc_loi.loi(c)]
    if t["vai"] != "zero" or not cau:
        raise Loi("Câu này không có gì để đọc.", ma=404)
    giong, toc = giong_cua(b, n["ma"], json.loads(t["vet"]).get("ai", ""))
    dau = await may_tieng.doc(cau[0], giong, toc)  # câu đầu hỏng thì trang nhận được lời giải thích, thay vì một tệp tiếng trống
    tra = _tieng(cau[1:], giong, toc)
    than = tra.body_iterator

    async def ca():
        yield dau
        async for k in than:
            yield k
    tra.body_iterator = ca()
    return tra


async def tin_thoai(bo_nao: str, nguoi: str, chu: str, chuyen_gia: str = "") -> tuple[bytes, int] | None:
    """Cả câu trả lời thành một tin thoại Telegram. Dài quá thì đọc phần đầu."""
    giong, toc = giong_cua(bo_nao, nguoi, chuyen_gia)
    tieng = [t async for t in _lan_luot(_vua_nghe(doc_loi.tach(chu)[0], TRAN_TIN_THOAI, CON_NUA.format(anh(nguoi))), giong, toc) if t]
    return await asyncio.to_thread(may_tieng.tin_thoai, tieng) if tieng else None


def _vua_nghe(cau: list[str], tran: int, con_nua: str) -> list[str]:
    ra, dai = [], 0
    for c in cau:
        dai += len(c)
        if ra and dai > tran:
            return [*ra, con_nua]
        ra.append(c)
    return ra


# ---------- ổ cắm tiếng nói ----------
class _Cuoc:
    """Một lần mở mic. Trang gửi tiếng (PCM 16 bit, 16.000 mẫu một giây) hoặc lệnh JSON; máy chủ gửi chữ nghe được và tiếng đọc.

    Lệnh: {viec: "doc", tin}: đọc dần câu trả lời đang viết. {viec: "thoi"}: thôi đọc.
    Trả: {kieu: "noi"} vừa có tiếng nói, {kieu: "tam", chu} chữ đoán dở, {kieu: "cau", chu} nói xong một câu (chu trống là tiếng ồn),
         {kieu: "viec", tin} model chính vừa nhận câu này, {kieu: "doc", chu, tin} rồi ngay sau là MP3 của câu đó, {kieu: "cam", chu} chưa đọc được, {kieu: "het", tin} đọc xong, {kieu: "loi", loi, cach_sua}."""

    def __init__(self, o: WebSocket, b: str, n: dict):
        self.o, self.b, self.n = o, b, n
        self.nghe: may_tieng.LuongNghe | None = None
        self.doc: asyncio.Task | None = None
        self.doan: asyncio.Task | None = None
        self.gui = asyncio.Lock()
        self.lan = 0  # câu thứ mấy, để chữ đoán dở của câu trước không hiện vào câu sau

    async def bao(self, kieu: str, tieng: bytes | None = None, **du) -> None:
        async with self.gui:
            await self.o.send_text(json.dumps({"kieu": kieu, **du}, ensure_ascii=False))
            if tieng:
                await self.o.send_bytes(tieng)

    async def chay(self) -> None:
        try:
            while True:
                m = await self.o.receive()
                if m["type"] == "websocket.disconnect":
                    return
                if m.get("bytes"):
                    await self._tieng(m["bytes"])
                elif m.get("text"):
                    lenh = json.loads(m["text"])
                    self._thoi()
                    if lenh["viec"] == "doc":
                        self.doc = asyncio.create_task(self._doc(lenh["tin"]))
        finally:
            self._thoi()
            if self.doan:
                self.doan.cancel()

    def _thoi(self) -> None:
        if self.doc:
            self.doc.cancel()
            self.doc = None

    # ---------- nghe ----------
    async def _tieng(self, pcm: bytes) -> None:
        if not self.nghe:
            if not may_tieng.GOI["nghe"].co():
                raise Loi("Chưa tải bộ nghe trên máy.", "Vào Cài đặt, mục Giọng nói, để tải.")
            self.nghe = await asyncio.to_thread(may_tieng.LuongNghe)
        for viec, *d in self.nghe.vao(pcm):
            if viec == "noi":
                await self.bao("noi")
                continue
            self.lan += 1
            await self.bao("cau", chu=await asyncio.to_thread(may_tieng.ra_chu, d[0]))
        if self.nghe.dang and (not self.doan or self.doan.done()):
            self.doan = asyncio.create_task(self._doan_do(self.nghe.dem, self.lan))

    async def _doan_do(self, mau, lan: int) -> None:
        chu = await asyncio.to_thread(may_tieng.ra_chu, mau)
        if chu and lan == self.lan:
            await self.bao("tam", chu=chu)
        await asyncio.sleep(0.25)

    # ---------- đọc ----------
    async def _doc(self, tin: str) -> None:
        """Đọc câu trả lời ngay khi nó đang được viết ra. Hai câu được chuẩn bị cùng lúc, tiếng gửi đi đúng thứ tự."""
        try:
            t = hoi_thoai.lay_tin(self.b, self.n["ma"], tin)
        except Loi as e:
            return await self.bao("loi", loi=e.loi, cach_sua=e.cach_sua)
        giong, toc = giong_cua(self.b, self.n["ma"], json.loads(t["vet"]).get("ai", ""))
        hang: asyncio.Queue = asyncio.Queue()
        lam, song_song = [], asyncio.Semaphore(2)

        async def mot(cau: str) -> bytes:
            async with song_song:
                return await may_tieng.doc(cau, giong, toc)

        def xep(cau: str) -> None:
            if doc_loi.loi(cau):
                lam.append(asyncio.create_task(mot(cau)))
                hang.put_nowait((doc_loi.loi(cau), lam[-1]))

        async def viet() -> None:
            con, dai = "", 0
            try:
                async for sk in luot.nghe(self.b, tin, 1):
                    het = sk["kieu"] == "xong"
                    if sk["kieu"] == "chu":
                        con += sk["them"]
                    elif sk["kieu"] == "chu_moi":  # model khác nhận câu này
                        if (l := luot.dang_chay.get(tin)) and l.chuyen:
                            for c in doc_loi.tach(con)[0]:  # "Để em xem ngay" vẫn được nói ra, dù câu trả lời cuối không giữ
                                xep(c)
                            await self.bao("viec", tin=tin)
                        con = ""
                        continue
                    elif sk["kieu"] == "the" and sk["the"]["trang_thai"] == "cho":
                        xep(f"Việc này cần {anh(self.n)} bấm Đồng ý trên màn hình: {sk['the']['nhan']}.")
                        continue
                    elif not het:
                        continue
                    if het and dai and (sk["tin"]["kiem"] or {}).get("ket_qua") == "da_sua":
                        xep("Khoan, Zero sửa lại câu vừa rồi.")
                        con, dai = sk["tin"]["chu"], 0
                    if not lam:
                        dau, con = doc_loi.doan_dau(con)
                        dai += len(dau)
                        xep(dau)
                    cau, con = doc_loi.tach(con, het)
                    for c in cau:
                        if dai <= TRAN_THOAI:
                            dai += len(c)
                            xep(c if dai <= TRAN_THOAI or dai == len(c) else CON_NUA.format(anh(self.n)))
                    if het and sk["tin"]["trang_thai"] == "loi":
                        xep(f"Chưa làm xong. {sk['tin']['loi']}")
            finally:
                hang.put_nowait(None)
        doc = asyncio.create_task(viet())
        try:
            while m := await hang.get():
                try:
                    await self.bao("doc", await m[1], chu=m[0], tin=tin)
                except Loi as e:  # không có tiếng thì cuộc gọi vẫn tiếp, câu trả lời nằm trên màn hình
                    await self.bao("cam", chu=e.loi)
                    break
            await self.bao("het", tin=tin)
        finally:
            for v in (doc, *lam):
                v.cancel()


@router.websocket("/api/giong/noi")
async def _noi(o: WebSocket):
    try:
        if not duoc_vao(o):
            raise Loi("Zero chỉ nhận lời gọi từ chính trang của nó trên máy này.", ma=403)
        n = ai(o)
        b = bo(o, n)
    except Loi:
        await o.close(1008)
        return
    await o.accept()
    if may_tieng.GOI["doc"].co():
        asyncio.get_running_loop().run_in_executor(None, may_tieng._may_doc, may_tieng.GOI["doc"].cho)  # nạp sẵn giọng trên máy, để câu đầu tiên không phải đợi
    cuoc = _Cuoc(o, b, n)
    try:
        await cuoc.chay()
    except WebSocketDisconnect:
        pass
    except Loi as e:
        await cuoc.bao("loi", loi=e.loi, cach_sua=e.cach_sua)
        await o.close()
    except Exception:
        nhat_ky.log.exception("Cuộc nói hỏng")
        await o.close(1011)
