"""Chọn model cho từng bộ não: máy chính, mức suy luận, các máy dự phòng theo thứ tự. Máy nào cũng phải làm đúng bài đo (gọi được công cụ, trả đúng khuôn JSON) mới được nhận việc.

Ai được sang máy dự phòng khi máy chính nghỉ:
- Câu đang hỏi trong chat và việc nhẹ (chấm, gộp bài học): sang luôn, câu trả lời ghi một dòng là model nào trả lời.
- Việc nặng (việc dài, việc theo lịch): đợi. Chỉ sang khi người dùng bấm Đồng ý ở thẻ, hoặc đã bật sẵn ở trang Model.
Chỉ một model Claude hết lượt thì không tự đổi sang model Claude khác: trang nói model nào còn dùng được, người dùng bấm mới đổi, cho đúng câu hay đúng việc đó (`doi_model` trong vết của câu trả lời)."""
import asyncio
import json
import os
import secrets
import time
from datetime import datetime

import httpx
import mcp.types as mt
from fastapi import APIRouter, Depends
from starlette.routing import Route

from .. import dc_api, dc_codex, dong_co, goi_web, khoa, kho, nhat_ky
from ..dong_co import Chon
from ..duong import ai, bo, chi_chu, tuy
from ..hop_cong_cu import duong_mcp
from ..loi import Loi
from . import chu_dong

BANG = ["""
    CREATE TABLE model_may(may TEXT PRIMARY KEY, thu_tu INTEGER NOT NULL, bat INTEGER NOT NULL, model TEXT NOT NULL DEFAULT '', bi_mat BLOB);
    CREATE TABLE model_dat(khoa TEXT PRIMARY KEY, gia TEXT NOT NULL);
    """]
BANG_CHUNG = ["CREATE TABLE model_do(may TEXT NOT NULL, model TEXT NOT NULL, goi INTEGER NOT NULL, json INTEGER NOT NULL, ms INTEGER NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(may, model))"]
router = APIRouter()
router.routes.append(Route("/mcp-hop/{chia}", duong_mcp, methods=["GET", "POST", "DELETE"]))
chay_nen = duong_mcp.chay

TEN = {"claude": "Claude", "chatgpt": "ChatGPT", "claude_api": "Claude API", "openrouter": "OpenRouter"}
CLAUDE = [{"ma": "claude-opus-5-6", "ten": "Opus 5.6", "nghia": "nghĩ sâu, cho việc khó"}, {"ma": "claude-sonnet-5-6", "ten": "Sonnet 5.6", "nghia": "đủ giỏi cho việc hằng ngày"}, {"ma": "claude-haiku-5-5", "ten": "Haiku 5.5", "nghia": "nhanh và rẻ nhất"},
          {"ma": "claude-fable-5-2", "ten": "Fable 5.2", "nghia": "giỏi nhất, chậm và tốn nhất"}]
SAN = {"claude": (1, ""), "chatgpt": (1, ""), "claude_api": (0, CLAUDE[0]["ma"]), "openrouter": (0, "")}  # bật sẵn không, model đầu tiên
MUC = ("", "low", "medium", "high", "xhigh", "max")
MAC_DINH = {"muc": "high", "nang": ""}  # đo 24/12/2026: mức cao không chậm hơn mức sẵn có, cả Claude lẫn ChatGPT
CAN_KHOA = ("claude_api", "openrouter")
NGHI = {"hết lượt": 300}  # giây bỏ qua một máy vừa nghỉ, để câu sau khỏi mất công thử lại nó
NGHI_NGAN = 60
NHANH = {"claude": CLAUDE[1]["ma"]}  # model đáp lời lúc gọi thoại, đo 24/12/2026: Sonnet mức thấp ra chữ đầu nhanh bằng Haiku. Máy khác thì vẫn model của nó, mức thấp
DO_JSON = {"type": "object", "properties": {"ket_qua": {"type": "integer"}}, "required": ["ket_qua"]}
_nghi: dict[tuple[str, str, str | None], tuple[float, str]] = {}  # (bộ não, máy, model). Model là None: cả máy nghỉ
_khoa_do: dict[tuple[str, str], asyncio.Lock] = {}


# ---------- sổ ----------
def cac_may(bo_nao: str) -> list[dict]:
    """Bốn máy theo thứ tự dùng. Máy đầu là máy chính, các máy sau là dự phòng khi `bat`."""
    co = {h["may"]: h for h in kho.doc(bo_nao, "SELECT * FROM model_may")}
    ds = [co.get(m) or {"may": m, "thu_tu": i, "bat": bat, "model": model, "bi_mat": None} for i, (m, (bat, model)) in enumerate(SAN.items())]
    return sorted(ds, key=lambda h: h["thu_tu"])


def _ghi(bo_nao: str, ds: list[dict]) -> None:
    with kho.mo(bo_nao) as con:
        con.executemany("INSERT OR REPLACE INTO model_may(may, thu_tu, bat, model, bi_mat) VALUES(?,?,?,?,?)", [(h["may"], i, int(h["bat"]), h["model"], h["bi_mat"]) for i, h in enumerate(ds)])


def _dat(bo_nao: str, khoa_: str) -> str:
    h = kho.mot(bo_nao, "SELECT gia FROM model_dat WHERE khoa=?", khoa_)
    return h["gia"] if h else MAC_DINH[khoa_]


def _chon(h: dict, muc: str = "", thay: str = "", model: str = "") -> Chon:
    return Chon(h["may"], model or h["model"], muc, khoa.giai(h["bi_mat"]).get("khoa", ""), thay)


def _ten(may: str, model: str) -> str:
    ten = next((m["ten"] for m in CLAUDE if m["ma"] == model), model)
    return f"{TEN[may]} ({ten})" if model else TEN[may]


# ---------- máy nào dùng được ----------
async def _vi_sao_khong(h: dict) -> str:
    """Trống là dùng được. Chưa cài, chưa đăng nhập, thiếu khoá thì nói ra."""
    if h["may"] == "chatgpt":
        return await dc_codex.tinh_trang()
    if h["may"] in CAN_KHOA and not h["bi_mat"]:
        return "Chưa có khoá."
    return "Chưa chọn model." if h["may"] == "openrouter" and not h["model"] else ""


def _dang_nghi(bo_nao: str, may: str, model: str | None) -> str:
    """Lý do máy này, hay riêng model này của nó, đang được cho nghỉ. Trống là không nghỉ. Claude Code và ChatGPT là gói chung của cả máy tính."""
    cho = bo_nao if may in CAN_KHOA else ""
    return next((ly_do for k in (None, model) for han, ly_do in [_nghi.get((cho, may, k), (0, ""))] if time.monotonic() < han), "")


def _ten_nghi(bo_nao: str, h: dict) -> str:
    """Gọi đúng thứ đang nghỉ: "Fable 5.2" khi chỉ model đó hết lượt, "Claude" khi cả máy."""
    rieng = _dang_nghi(bo_nao, h["may"], h["model"]) and not _dang_nghi(bo_nao, h["may"], None)
    return next((m["ten"] for m in CLAUDE if m["ma"] == h["model"]), TEN[h["may"]]) if rieng else TEN[h["may"]]


def ten_ho(ho: str) -> str:
    """Tên đầy đủ của họ model Claude mà lời báo nêu: "fable" là "Fable 5.2"."""
    return next((m["ten"] for m in CLAUDE if ho in m["ma"]), ho.capitalize())


def ten_may(chon: Chon) -> str:
    return ten_ngan(chon.model) if chon.model else TEN[chon.may]


def _ly_do(loi: Loi, may: str) -> str:
    if isinstance(loi, dong_co.ChuaDung):
        return "không nhận khoá" if may in CAN_KHOA else "chưa đăng nhập"
    return "không nối được" if loi.loai == "mang" else "hết lượt" if "hết" in loi.loi else "đang trục trặc"


def phieu_nghi(l, loi: dong_co.TamNghi) -> dict:
    con = [m for m in CLAUDE if loi.rieng and loi.rieng not in m["ma"] and not _dang_nghi(l.bo_nao, "claude", m["ma"])]
    return {"ly_do": _ly_do(loi, loi.chon.may), "cau": loi.loi.split(". ")[0].rstrip(" ."), "ten": ten_ho(loi.rieng) if loi.rieng else f"Gói {TEN[loi.chon.may]}" if loi.chon.may not in CAN_KHOA else TEN[loi.chon.may], "goc": loi.goc,
            "co_lai": loi.co_lai.isoformat() if loi.co_lai and loi.co_lai > datetime.now().astimezone() else None, "doi": {k: con[0][k] for k in ("ma", "ten")} if con else None}


def _thoi_nghi(bo_nao: str, may: str) -> None:
    for k in [k for k in _nghi if k[:2] == (bo_nao if may in CAN_KHOA else "", may)]:
        del _nghi[k]


def bao_nghi(bo_nao: str, chon: Chon, loi: Loi) -> None:
    ly_do = _ly_do(loi, chon.may)
    _nghi[(bo_nao if chon.may in CAN_KHOA else "", chon.may, chon.model if getattr(loi, "rieng", "") else None)] = (time.monotonic() + NGHI.get(ly_do, NGHI_NGAN), ly_do)
    nhat_ky.ghi(bo_nao, f"{TEN[chon.may]} {ly_do}", f"{loi.loi} {getattr(loi, 'goc', '')}".strip(), loi=True)


async def do(chon: Chon) -> dict:
    """Bài đo một model: gọi một công cụ để lấy mã chỉ công cụ mới biết, và trả lời đúng khuôn JSON. Máy đang nghỉ thì ném lỗi, không ghi là kém."""
    ma, dau = secrets.token_hex(4), time.monotonic()
    cong_cu = mt.Tool(name="lay_ma", description="Trả về mã của phiên này.", inputSchema={"type": "object", "properties": {"ten": {"type": "string", "description": "Ghi: zero"}}, "required": ["ten"]})

    async def goi_cong_cu() -> bool:
        chu, duoc = "", False

        def lay(a: dict) -> str:
            nonlocal duoc
            duoc = a.get("ten", "").strip().lower() == "zero"
            return ma
        with dong_co.thu_muc_tam() as tam:
            yc = dong_co.YeuCau("Gọi công cụ lay_ma với ten là zero, rồi trả lời đúng mã nhận được, không thêm chữ nào.", tam, "Bạn là Zero. Làm đúng điều được bảo.", tam / "tam", {}, {}, False,
                                chon=chon, them=[(cong_cu, lay)])
            if chon.may == "claude":  # Claude Code tự gọi công cụ qua MCP, nên mượn đường của hộp
                from ..hop_cong_cu import Hop
                from .. import luot
                async with Hop(yc, lambda _: None) as hop:
                    yc.mcp = {"zero": {"type": "http", "url": f"http://127.0.0.1:{luot.cong}/mcp-hop/{hop.chia}", "alwaysLoad": True}}
                    async for kieu, *d in dong_co.chay(yc):
                        chu = d[0] if kieu == "xong" else chu
            else:
                async for kieu, *d in dong_co.chay(yc):
                    chu = d[0] if kieu == "xong" else chu
        return duoc and ma in chu

    async def tra_json() -> bool:
        return (await dong_co.hoi_json_may(chon, "17 nhân 23 bằng mấy?", "Trả lời đúng khuôn.", DO_JSON, kho.goc)).get("ket_qua") == 391

    kq = await asyncio.gather(goi_cong_cu(), tra_json(), return_exceptions=True)
    for e in kq:
        if isinstance(e, (dong_co.TamNghi, dong_co.ChuaDung)) or isinstance(e, BaseException) and not isinstance(e, Loi):
            raise e
    ra = {"goi": int(kq[0] is True), "json": int(kq[1] is True), "ms": int((time.monotonic() - dau) * 1000)}
    kho.ghi("", "INSERT OR REPLACE INTO model_do(may, model, goi, json, ms, luc) VALUES(?,?,?,?,?,?)", chon.may, chon.model, *ra.values(), kho.bay_gio())
    nhat_ky.ghi("", "Đo model", f"{chon.may} {chon.model}: {ra} {'; '.join(e.loi for e in kq if isinstance(e, Loi))}")
    return ra | {"loi": next((e.loi for e in kq if isinstance(e, Loi)), "")}


async def _du_suc(chon: Chon, viec: str) -> bool:
    """`viec`: goi hoặc json. Chưa đo bao giờ thì đo ngay, một lần cho mỗi model. Claude Code với model mặc định là gốc mà cả Zero dựng trên đó, khỏi đo."""
    if chon.may == "claude" and not chon.model:
        return True
    async with _khoa_do.setdefault((chon.may, chon.model), asyncio.Lock()):
        kq = kho.mot("", "SELECT * FROM model_do WHERE may=? AND model=?", chon.may, chon.model)
        if not kq:
            try:
                kq = await do(chon)
            except Loi:
                return False
    return bool(kq[viec])


# ---------- xếp máy cho từng việc ----------
async def lan_luot(l):
    ds, muc = await _theo_cuoc(l, cac_may(l.bo_nao)), l.muc or _dat(l.bo_nao, "muc")
    chinh = ds[0]
    if not l.goc.vet.get("doi_model") and (nhe := chu_dong.model_nhe(l, chinh)) and await _du_suc(_chon({**chinh, "model": nhe}), "goi"):
        chinh = {**chinh, "model": nhe}  # việc nền đã chạy tốt nhiều lần liền
    nang = (l.goc.nen or l.dai) and not l.kiem  # đang soát câu trả lời là việc nhẹ
    nghi, da_phat = _dang_nghi(l.bo_nao, chinh["may"], chinh["model"]), False
    if l.thoai and l.chuyen != "roi" and not nghi:
        yield _chon(chinh, "low", model=NHANH.get(chinh["may"], ""))
        nghi = "" if l.chuyen else _dang_nghi(l.bo_nao, chinh["may"], chinh["model"])
    if not nghi or nang and not _duoc_doi(l):
        yield _chon(chinh, muc)
        da_phat, nghi = True, _dang_nghi(l.bo_nao, chinh["may"], chinh["model"])
    nang = (l.goc.nen or l.dai) and not l.kiem  # câu trong chat có thể vừa chia mục thành việc dài
    if nang and not _duoc_doi(l) and (l.dai or not await _xin_doi(l)):
        return
    async for h in _du_phong(l.bo_nao, ds[1:]):
        chon = _chon(h, muc)
        if await _du_suc(chon, "goi"):
            da_phat = True
            ten = _ten(h["may"], h["model"] or await _model_dau(h["may"]))
            yield _chon(h, muc, f"{_ten_nghi(l.bo_nao, chinh)} {nghi or 'chưa trả lời được'} nên {'việc' if nang else 'câu'} này {ten} {'làm' if nang else 'trả lời'}.")
            if l.dai:  # việc dài đứt giữa đợt thì mở đợt mới từ sổ, không nối tiếp ngang
                return
    if not da_phat:
        yield _chon(chinh, muc)


async def _theo_cuoc(l, ds: list[dict]) -> list[dict]:
    """Người đang hỏi chọn model riêng cho cuộc này, hay vừa bấm đổi model cho riêng câu này: đưa máy đó lên đầu, máy chính của bộ não thành dự phòng. Chỉ trong các máy bộ não đang dùng."""
    chon = l.goc.vet.get("doi_model") or json.loads(l.goc.hoi["vet"]).get("trang", {}).get("cong_su") if l.goc.hoi else None
    for i, h in enumerate(ds):
        if chon and h["may"] == chon.get("may") and (not i or h["bat"]) and any(m["ma"] == chon.get("model") for m in await _cac_model(h)):
            return [{**h, "model": chon["model"]}, *({**x, "bat": 1} if not j else x for j, x in enumerate(ds) if j != i)]
    return ds


async def _cac_model(h: dict) -> list[dict]:
    """Các model chọn được cho một cuộc ở một máy đang dùng."""
    if await _vi_sao_khong(h):
        return []
    if h["may"] == "openrouter":
        return [{"ma": h["model"], "ten": h["model"]}]
    return await dc_codex.cac_model() if h["may"] == "chatgpt" else CLAUDE


def ten_ngan(model: str) -> str:
    return next((m["ten"] for m in CLAUDE if model.startswith(m["ma"])), model)


def _vua_dung(bo_nao: str, may: str) -> str:
    """Model đã trả lời câu gần nhất trong Trò chuyện khi người hỏi không chọn riêng: đó là mặc định của máy này lúc này. Trống là chưa có câu nào."""
    t = kho.mot(bo_nao, """SELECT t.vet ->> '$.model' m FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.vai='zero' AND h.loai='' AND m LIKE ?
        AND NOT EXISTS (SELECT 1 FROM tin q WHERE q.so=(SELECT max(so) FROM tin WHERE hoi_thoai=t.hoi_thoai AND so<t.so AND vai='nguoi') AND q.vet ->> '$.trang.cong_su' IS NOT NULL) ORDER BY t.so DESC LIMIT 1""", may.split("_")[0] + "%")
    return t["m"] if t else ""


_san: tuple[float, str] = (0.0, "")  # (giờ hỏi, model) Claude Code đang để mặc định


async def _claude_mac_dinh() -> str:
    """Model mà Claude Code sẽ dùng cho câu kế tiếp khi không ai chọn: hỏi chính nó. Dòng đầu nó in ra đã có tên model, trước khi gọi model, nên đọc xong là tắt, chừng nửa giây, không tốn lượt. Hỏi lại sau mỗi phút."""
    global _san
    if model := os.environ.get("ZERO_MODEL"):
        return model
    if time.monotonic() - _san[0] < 60 and _san[1]:
        return _san[1]
    p, cay, dua, doc_loi = await dong_co._mo([*dong_co.lenh_claude(), "-p", "--output-format", "stream-json", "--verbose", "--setting-sources", "", "--strict-mcp-config", "--tools", ""], kho.goc, dong_co.bien_moi_truong(), ".")
    try:
        async with asyncio.timeout(8):
            async for dong in p.stdout:
                d = json.loads(dong)
                if d.get("subtype") == "init":
                    _san = (time.monotonic(), d.get("model") or "")
                    return _san[1]
    finally:
        await dong_co._dong(p, cay, dua, doc_loi)
    return ""


async def _may_ke(bo_nao: str, ds: list[dict]) -> dict:
    """Máy sẽ trả lời câu kế tiếp: máy chính, trừ khi nó đang nghỉ và có máy dự phòng."""
    if _dang_nghi(bo_nao, ds[0]["may"], ds[0]["model"]):
        async for h in _du_phong(bo_nao, ds[1:]):
            return h
    return ds[0]


async def _ten_dang(bo_nao: str, h: dict) -> str:
    """Model sẽ trả lời câu kế tiếp ở máy này. Để Claude Code tự chọn thì hỏi nó; hỏi không được thì lấy tên ở câu trả lời gần nhất, chưa có câu nào thì chỉ có tên máy."""
    if h["model"]:
        return ten_ngan(h["model"])
    if h["may"] == "claude":
        try:
            if m := await _claude_mac_dinh():
                return ten_ngan(m)
        except (Loi, OSError, ValueError, TimeoutError) as e:
            nhat_ky.log.warning("Không hỏi được model mặc định của Claude Code: %s", e)
    if h["may"] == "chatgpt" and (ds := await dc_codex.cac_model()):
        return ds[0]["ten"]
    return ten_ngan(m) if (m := _vua_dung(bo_nao, h["may"])) else TEN[h["may"]]


def _moi_cau(bo_nao: str) -> dict[str, dict]:
    """Mỗi model: một câu trong Trò chuyện thường tốn bao nhiêu tiền, bao nhiêu giây, lấy số giữa của các câu gần đây. Ít hơn ba câu thì chưa nói được."""
    cac: dict[str, list] = {}
    for t in kho.doc(bo_nao, "SELECT t.vet ->> '$.model' m, t.vet ->> '$.tien' tien, t.ms ms FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.vai='zero' AND t.trang_thai='xong' AND h.loai='' AND m<>'' ORDER BY t.so DESC LIMIT 300"):
        cac.setdefault(ten_ngan(t["m"]), []).append(t)
    giua = lambda ds: sorted(ds)[len(ds) // 2] if ds else None  # noqa: E731
    return {m: {"so": len(ds), "tien": giua([float(t["tien"]) for t in ds if t["tien"]]), "giay": giua([float(t["ms"]) / 1000 for t in ds if t["ms"]])} for m, ds in cac.items() if len(ds) >= 3}


@router.get("/api/model/tin")
def _cua_tin(ma: str, _: dict = Depends(ai), b: str = Depends(bo)) -> dict:
    """Model đã viết từng câu trả lời, để hiện dưới câu đó."""
    ds = [m for m in ma.split(",") if m][:200]
    return {t["ma"]: ten_ngan(t["m"]) for t in kho.doc(b, f"SELECT ma, vet ->> '$.model' m FROM tin WHERE vai='zero' AND ma IN ({','.join('?' * len(ds))})", *ds) if t["m"]}


@router.get("/api/model/cuoc")
async def _cho_cuoc(_: dict = Depends(ai), b: str = Depends(bo)) -> list[dict]:
    """`dang`: tên model đang trả lời khi cuộc này theo bộ não, chỉ có ở máy đứng đầu."""
    return [{"may": h["may"], "ten": TEN[h["may"]], "model": await _cac_model(h), **({} if i else {"dang": await _ten_dang(b, h)})} for i, h in enumerate(cac_may(b)) if not i or h["bat"]]


async def _du_phong(bo_nao: str, ds: list[dict]):
    for h in ds:
        if h["bat"] and not _dang_nghi(bo_nao, h["may"], h["model"]) and not await _vi_sao_khong(h):
            yield h


async def lan_luot_nhe(bo_nao: str, model: str, tru: str):
    """Việc nhẹ theo bảng cố định: Claude dùng model của loại việc, máy khác dùng model nhẹ của nó. Không máy nào được tự chấm bài mình vừa làm."""
    ds = cac_may(bo_nao)
    ds, da_phat = sorted((h for i, h in enumerate(ds) if not i or h["bat"]), key=lambda h: h["may"] != "claude"), False
    for h in ds:
        if _dang_nghi(bo_nao, h["may"], model if h["may"] == "claude" else h["model"]) or await _vi_sao_khong(h):
            continue
        if h["may"] == "claude":
            da_phat = True
            yield Chon(model=model)
            continue
        ung = [m["ma"] for m in await dc_codex.cac_model()] if h["may"] == "chatgpt" else [CLAUDE[1]["ma"], CLAUDE[0]["ma"]] if h["may"] == "claude_api" else [h["model"]]
        if ma := next((m for m in ung if m != tru), None):
            chon = _chon(h, "low" if h["may"] == "chatgpt" else "", model=ma)
            if await _du_suc(chon, "json"):
                da_phat = True
                yield chon
    if not da_phat and ds[0]["may"] == "claude":  # không ai thay được thì cứ thử, có khi nó vừa có lại
        yield Chon(model=model)


async def _model_dau(may: str) -> str:
    return (await dc_codex.cac_model())[0]["ma"] if may == "chatgpt" else ""


# ---------- việc nặng: đợi, hoặc xin phép sang máy dự phòng ----------
def _the(l) -> str | None:
    t = kho.mot(l.bo_nao, "SELECT trang_thai FROM the WHERE cong_cu=? AND (tin=? OR lan=?) ORDER BY rowid DESC LIMIT 1", dong_co.THE_DOI_MODEL, l.ma, l.lan)
    return t and t["trang_thai"]


def _duoc_doi(l) -> bool:
    return _dat(l.bo_nao, "nang") == "1" or _the(l) == "dong_y"


async def _xin_doi(l) -> bool:
    """Hiện thẻ xin sang máy dự phòng, một lần cho mỗi việc. Trả về người có bấm Đồng ý lúc đang đợi không."""
    from .. import luot
    ds = cac_may(l.bo_nao)
    async for h in _du_phong(l.bo_nao, ds[1:]):
        if _the(l) in (None, "het_han"):
            ten, ly_do = _ten(h["may"], h["model"] or await _model_dau(h["may"])), _dang_nghi(l.bo_nao, ds[0]["may"], ds[0]["model"]) or "chưa trả lời được"
            return (await luot.hien_the(l, f"{_ten_nghi(l.bo_nao, ds[0])} {ly_do}. Làm tiếp việc này bằng {ten}?", dong_co.THE_DOI_MODEL,
                                        {"viec": l.dai["ten"] if l.dai else l.hoi["chu"][:300], "neu_khong": f"Zero đợi {TEN[ds[0]['may']]} có lại rồi tự làm tiếp."}))[0]
        break
    return False


async def _dau(l) -> tuple[str, str]:
    h = (await _theo_cuoc(l, cac_may(l.bo_nao)))[0]
    return h["may"], h["model"]


async def cho_lai(l, loi: Loi, giay: float) -> None:
    """Đợi hết giờ, hoặc tới khi người dùng cho sang ChatGPT, bấm làm ngay ở thẻ của việc, hay đổi model ở trang Model."""
    het, dau = time.monotonic() + giay, await _dau(l)
    xin = asyncio.create_task(_xin_doi(l)) if not _duoc_doi(l) else None
    try:
        while time.monotonic() < het:
            if _duoc_doi(l) and [h async for h in _du_phong(l.bo_nao, cac_may(l.bo_nao)[1:])] or await _dau(l) != dau:
                return
            try:
                await asyncio.wait_for(l.lam_ngay.wait(), min(1, max(het - time.monotonic(), 0)))
                return
            except TimeoutError:
                pass
    finally:
        if xin and not xin.done():
            _giu.add(xin)  # thẻ vẫn chờ người bấm trong lúc máy chính được thử lại
            xin.add_done_callback(_giu.discard)


_giu: set = set()


@router.post("/api/model/tin/{ma}")
async def _lam_ngay(ma: str, model: str | None = tuy(), n: dict = Depends(ai), b: str = Depends(bo)) -> dict:
    """Người bấm ở câu đang vướng vì hết lượt. Việc dài đang đợi thì làm tiếp ngay, có `model` thì cả việc theo model đó. Câu đã hỏng thì trả lời lại, chỉ câu này theo `model`. Model của bộ não không đổi."""
    from .. import hoi_thoai, luot
    hoi_thoai.lay_tin(b, n["ma"], ma)
    if model and not (any(m["ma"] == model for m in CLAUDE) and any(h["may"] == "claude" and (not i or h["bat"]) for i, h in enumerate(cac_may(b)))):
        raise Loi("Không dùng được model này ở đây.", "Chọn model ở trang Model.")
    if l := luot.dang_chay.get(ma):  # bấm hai lần, hay việc vừa tự chạy lại: không còn gì để làm
        if l.dai and l.dai["nghi"]:
            if model:
                luot.dat_model(l, {"may": "claude", "model": model})
            l.lam_ngay.set()
        return {}
    return await luot.thu_lai(b, n, ma, doi_model={"may": "claude", "model": model} if model else None)


# ---------- trang Model ----------
@router.get("/api/model")
async def xem(_: dict = Depends(chi_chu), b: str = Depends(bo)) -> dict:
    ds = cac_may(b)
    vi_sao = await asyncio.gather(*(_vi_sao_khong(h) for h in ds))
    do_ = {(h["may"], h["model"]): h for h in kho.doc("", "SELECT * FROM model_do")}
    chatgpt = [] if vi_sao[[h["may"] for h in ds].index("chatgpt")] else await dc_codex.cac_model()
    chon = {"claude": [{"ma": "", "ten": "Theo Claude Code"}, *CLAUDE], "chatgpt": [{"ma": "", "ten": "Theo gói ChatGPT"}, *chatgpt], "claude_api": CLAUDE, "openrouter": []}
    may = [{"may": h["may"], "ten": TEN[h["may"]], "bat": bool(h["bat"]), "model": h["model"], "can_khoa": h["may"] in CAN_KHOA, "co_khoa": bool(h["bi_mat"]), "vi_sao": v,
            "nghi": _dang_nghi(b, h["may"], h["model"]), "do": do_.get((h["may"], h["model"])), "chon": chon[h["may"]]} for h, v in zip(ds, vi_sao)]
    ke = await _may_ke(b, ds)
    dang = await _ten_dang(b, ke)
    return {"muc": _dat(b, "muc"), "nang": _dat(b, "nang") == "1", "may": may, "moi_cau": _moi_cau(b), "dang": {"ten": dang, "nghia": next((m["nghia"] for m in CLAUDE if m["ten"] == dang), ""), "biet": dang != TEN[ke["may"]], "thay": f"{TEN[ds[0]['may']]} {_dang_nghi(b, ds[0]['may'], ds[0]['model'])}" if ke is not ds[0] else ""}}


@router.patch("/api/model")
async def sua(muc: str | None = tuy(), nang: bool | None = tuy(), thu_tu: list[str] | None = tuy(), n: dict = Depends(chi_chu), b: str = Depends(bo)) -> dict:
    if muc is not None and muc not in MUC:
        raise Loi("Không có mức suy luận này.")
    if thu_tu is not None:
        ds = {h["may"]: h for h in cac_may(b)}
        if sorted(thu_tu) != sorted(ds):
            raise Loi("Danh sách máy không đủ.")
        if thu_tu[0] != cac_may(b)[0]["may"]:
            await _nhan_viec_chinh(ds[thu_tu[0]])
            ds[thu_tu[0]]["bat"] = 1
        _ghi(b, [ds[m] for m in thu_tu])
    for ten, gia in (("muc", muc), ("nang", None if nang is None else str(int(nang)))):
        if gia is not None:
            kho.ghi(b, "INSERT OR REPLACE INTO model_dat(khoa, gia) VALUES(?,?)", ten, gia)
    return await xem(n, b)


async def _nhan_viec_chinh(h: dict) -> None:
    if ly_do := await _vi_sao_khong(h):
        raise Loi(f"{TEN[h['may']]} chưa dùng được. {ly_do}", ma=409)
    if h["may"] != "claude" and not await _du_suc(_chon(h), "goi"):
        raise Loi(f"{_ten(h['may'], h['model'])} chưa qua lần thử nên chưa làm model chính được.", "Bấm Thử ở máy đó để xem lý do, hoặc chọn model khác.", 409)


@router.patch("/api/model/{may}")
async def sua_may(may: str, bat: bool | None = tuy(), model: str | None = tuy(), khoa_moi: str | None = tuy(), n: dict = Depends(chi_chu), b: str = Depends(bo)) -> dict:
    ds = cac_may(b)
    h = next((h for h in ds if h["may"] == may), None)
    if not h:
        raise Loi("Không có máy này.", ma=404)
    if model is not None:
        if h["model"] != model.strip():
            _thoi_nghi(b, may)  # người dùng vừa đổi sang model khác vì cái cũ hết lượt: thử nó ngay, đừng đợi hết giờ nghỉ
        h["model"] = model.strip()
    if khoa_moi is not None:
        h["bi_mat"] = khoa.ma_hoa({"khoa": khoa_moi.strip()}) if khoa_moi.strip() else None
        h["bat"] = int(bool(khoa_moi.strip()))
        _thoi_nghi(b, may)
    if bat is not None:
        h["bat"] = int(bat)
    if h is ds[0]:
        await _nhan_viec_chinh(h)
    _ghi(b, ds)
    return await xem(n, b)


@router.post("/api/model/{may}/thu")
async def thu(may: str, _: dict = Depends(chi_chu), b: str = Depends(bo)) -> dict:
    h = next((h for h in cac_may(b) if h["may"] == may), None)
    if not h:
        raise Loi("Không có máy này.", ma=404)
    if ly_do := await _vi_sao_khong(h):
        raise Loi(ly_do, ma=409)
    kq = await do(_chon(h))
    _thoi_nghi(b, may)
    return kq


_or: tuple[float, list[dict]] = (0, [])


@router.get("/api/model/openrouter/ds")
async def tim_openrouter(tim: str = "", _: dict = Depends(chi_chu)) -> list[dict]:
    """Danh sách công khai của OpenRouter, chỉ những model gọi được công cụ và trả được khuôn JSON."""
    global _or
    if time.monotonic() - _or[0] > 3600 or not _or[1]:
        try:
            async with goi_web.khach(timeout=20) as k:
                ds = (await k.get(dc_api.goc_openrouter() + "/models")).raise_for_status().json()["data"]
        except (httpx.HTTPError, KeyError, json.JSONDecodeError) as e:
            raise Loi("Không lấy được danh sách model của OpenRouter.", "Kiểm tra mạng rồi thử lại.", 503) from e
        _or = (time.monotonic(), [{"ma": m["id"], "ten": m.get("name") or m["id"], "vao": _gia(m, "prompt"), "ra": _gia(m, "completion")} for m in ds
                                  if {"tools", "structured_outputs"} <= set(m.get("supported_parameters") or []) and not m["id"].endswith(":batch")])
    tu = kho.bo_dau(tim).split()
    return [m for m in _or[1] if all(t in kho.bo_dau(f"{m['ma']} {m['ten']}") for t in tu)][:40]


def _gia(m: dict, loai: str) -> float:
    """Đô la cho một triệu token."""
    try:
        return round(float(m["pricing"][loai]) * 1e6, 3)
    except (KeyError, TypeError, ValueError):
        return 0
