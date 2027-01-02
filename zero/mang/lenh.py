"""Lệnh gạch chéo dùng chung cho trang và Telegram: kế hoạch, nén cuộc, nhớ, đổi model, xuất. Trong sổ và trong mã, lệnh giữ tên cũ: plan, goal, model."""

import io
import json
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import co_san, dong_co, hoi_thoai, hop_nha, kho, luot, nhat_ky
from ..duong import ai, bo
from ..loi import Loi
from . import thu_muc, tro_chuyen

router = APIRouter()
LAM_THEO = "Làm theo kế hoạch này"
PLAN = """\
[Lượt này CHỈ lập kế hoạch. Được đọc tệp, tra ứng dụng, tìm trên mạng để kế hoạch đúng với thực tế; mọi việc ghi, gửi, sửa đều bị chặn, đừng thử. Không gọi `ghi_yeu_cau`.
Viết: một câu mục tiêu; các bước đánh số, mỗi bước nói làm gì, với tệp hay ứng dụng nào, xong thì thấy gì; điều còn chưa rõ, mỗi điều kèm cách hiểu sẽ dùng nếu không ai nói khác; bước nào gửi ra ngoài, tốn tiền hay khó lấy lại thì đánh dấu.
Đừng hỏi có làm không: ngay dưới câu trả lời đã có nút cho người dùng bấm.]
"""


def _lenh(l) -> dict:
    return (json.loads(l.hoi["vet"]).get("trang") or {}).get("lenh") or {} if l.hoi else {}


def _cach_lam(l, duong: str) -> str:
    """Người dùng gõ / rồi chọn một cách làm của trợ lý."""
    p = hop_nha.that(thu_muc.nha(l.bo_nao), duong)
    if "_skill" not in Path(duong).parts or p.suffix.lower() != ".md" or not p.is_file():
        return "[Cách làm người dùng vừa chọn không còn trong thư mục. Nói cho họ biết trước khi làm.]\n"
    ten = co_san.ten(duong) or next((d.strip("# ") for d in thu_muc.doc(p).splitlines() if d.startswith("#")), p.stem)
    return f'[Người dùng gọi kỹ năng "{ten}" rồi viết thêm câu dưới đây. Việc được nhờ là "{ten}", câu viết thêm chỉ nói làm với thứ gì. Mở `{duong}` đọc hết rồi làm đúng theo, kể cả điều tệp đó bảo đừng làm.]\n'


def kem_cau(l) -> str:
    if duong := _lenh(l).get("cach_lam"):
        return _cach_lam(l, str(duong))
    if _lenh(l).get("ma") != "plan":
        return ""
    l.quyen = "doc"
    if not l.nen:
        l.ke("hoi", {"cau": "Kế hoạch như vậy được chưa?", "chon": [LAM_THEO]})
    return PLAN


# ---------- /gon: nén cuộc ----------
GIU_CUOI, KHUC = 2, 80_000  # hai lượt hỏi đáp cuối giữ nguyên văn; cuộc dài hơn chừng này chữ thì nén từng khúc nối nhau
_DS = {"type": "array", "items": {"type": "string"}}
KHUON_GON = {
    "type": "object",
    "required": ["muc_tieu", "da_chot", "dang_do", "du_kien", "dan_do"],
    "properties": {
        "muc_tieu": {"type": "string", "description": "Người dùng đang muốn đạt điều gì, một hai câu."},
        "da_chot": {
            **_DS,
            "description": "Mọi quyết định, lựa chọn đã chốt, mỗi điều một dòng, kèm lý do nếu có nói. Điều sau thay điều trước thì chỉ ghi điều sau và ghi rõ là thay gì.",
        },
        "dang_do": {**_DS, "description": "Việc còn dở, câu hỏi còn treo, đang ở bước nào."},
        "du_kien": {
            **_DS,
            "description": "Số liệu, tên người, ngày giờ, đường dẫn tệp, mã, địa chỉ đã xuất hiện và còn cần, chép đúng từng ký tự.",
        },
        "dan_do": {**_DS, "description": "Cách làm, cách trình bày mà người dùng đã dặn trong cuộc này."},
    },
}
LOI_GON = (
    "Bạn nén một cuộc trò chuyện để trợ lý làm tiếp mà không cần đọc lại từ đầu. Thứ không có trong bản nén thì trợ lý coi như chưa từng nghe, nên thà dài thêm một dòng còn hơn sót. "
    "Giữ đủ: điều đã chốt, con số, tên riêng, ngày giờ, đường dẫn, lời dặn, việc còn dở. Bỏ: lời chào, cách trợ lý đã làm từng bước, ý đã bị bác (chỉ ghi là đã bác và vì sao). "
    "Chép số và tên y nguyên, không suy thêm. Có bản nén trước đó thì gộp vào, không làm rơi điều nào còn đúng. Tiếng Việt có dấu."
)
_TEN_MUC = {"da_chot": "Đã chốt", "dang_do": "Còn dở", "du_kien": "Số liệu, tên, tệp", "dan_do": "Lời dặn"}


async def gon(bo_nao: str, nguoi: str, ma: str) -> dict:
    h = hoi_thoai.lay(bo_nao, nguoi, ma)
    if h["loai"] == "team":
        raise Loi("Phòng này thuộc cách làm việc cũ nên chỉ còn xem lại được.", ma=409)
    if any(l.hoi_thoai == ma for l in luot.dang_chay.values()):
        raise Loi("Zero còn đang trả lời.", "Đợi xong rồi nén.", 409)
    hoi = kho.doc(
        bo_nao,
        "SELECT so FROM tin WHERE hoi_thoai=? AND vai='nguoi' AND so>ifnull((SELECT gon_so FROM cuoc WHERE ma=?), 0) ORDER BY so DESC LIMIT ?",
        ma,
        ma,
        GIU_CUOI + 1,
    )
    if len(hoi) <= GIU_CUOI:
        raise Loi("Cuộc này còn ngắn, chưa cần nén.", ma=409)
    toi = kho.mot(bo_nao, "SELECT ma, so FROM tin WHERE hoi_thoai=? AND so>=? ORDER BY so LIMIT 1", ma, hoi[GIU_CUOI - 1]["so"])
    chu, cu, kq = hoi_thoai.ke_lai(bo_nao, ma, toi["ma"], tran=10**9), "", None
    for i in range(0, len(chu), KHUC):
        kq = await dong_co.hoi_json(
            (f"# Bản nén của phần trước\n{cu}\n\n" if cu else "") + f"# Cuộc trò chuyện cần nén\n{chu[i : i + KHUC]}",
            LOI_GON,
            KHUON_GON,
            kho.goc,
            bo_nao=bo_nao,
        )
        cu = _ve_gon(kq)
    with hoi_thoai.ghi_lien(
        bo_nao
    ) as con:  # nén mất cả chục giây: trong lúc đó người dùng lật sang bản khác thì bản nén này không phải của những tin đang nằm ở đây
        con_day = con.execute("SELECT 1 FROM tin WHERE ma=? AND hoi_thoai=?", (toi["ma"], ma)).fetchone()
        if con_day:
            so = con.execute("SELECT max(so) FROM tin WHERE hoi_thoai=? AND so<?", (ma, toi["so"])).fetchone()[0]
            con.execute(
                "INSERT INTO cuoc(ma, gon, gon_so, gon_luc) VALUES(?,?,?,?) ON CONFLICT(ma) DO UPDATE SET gon=excluded.gon, gon_so=excluded.gon_so, gon_luc=excluded.gon_luc",
                (ma, cu, so, kho.bay_gio()),
            )
            con.execute("UPDATE hoi_thoai SET phien=NULL WHERE ma=?", (ma,))  # phiên cũ còn mang trọn cuộc: câu sau mở phiên mới từ bản nén
    if not con_day:
        raise Loi("Cuộc vừa lật sang bản khác nên bản nén vừa làm không dùng được.", "Nén lại ở bản đang xem.", 409)
    nhat_ky.ghi(bo_nao, "Nén cuộc trò chuyện", f"{ma}: {len(chu)} chữ còn {len(cu)}")
    return {"truoc": len(chu), "sau": len(cu)}


def _ve_gon(d: dict) -> str:
    return "\n\n".join(
        [
            f"**Mục tiêu:** {d['muc_tieu'].strip() or 'chưa rõ'}",
            *(
                f"**{ten}**\n" + "\n".join(f"- {x.strip()}" for x in d[k] if x.strip())
                for k, ten in _TEN_MUC.items()
                if any(x.strip() for x in d[k])
            ),
        ]
    )


@router.post("/api/hoi-thoai/{ma}/gon")
async def _gon(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return await gon(b, n["ma"], ma)


@router.delete("/api/hoi-thoai/{ma}/gon")
def _bo_gon(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.lay(b, n["ma"], ma)
    tro_chuyen.dat_cuoc(b, ma, gon="", gon_so=0, gon_luc="")
    kho.sua(b, "hoi_thoai", ma, phien=None)
    return {}


# ---------- Telegram ----------
TEN_MOI = {"ke_hoach": "plan", "doi_model": "model"}  # Telegram không nhận gạch ngang trong tên lệnh
TREN_TG = ("plan", "nho", "gon", "model", "xuat", *TEN_MOI)
_DUNG = {"plan": "Ví dụ: /ke_hoach dời cửa hàng sang mặt bằng mới trong tháng 1", "nho": "Ví dụ: /nho quán nghỉ chiều Chủ nhật"}


def model_cua(bo_nao: str, cuoc: str) -> dict | None:
    """Model riêng của cuộc, chọn bằng /model trên Telegram."""
    h = cuoc and kho.mot(bo_nao, "SELECT may FROM cuoc WHERE ma=? AND may<>''", cuoc)
    return h and json.loads(h["may"])


async def _dat_model(bo_nao: str, cuoc: str, ten: str) -> str:
    from . import model

    ds = [(m["may"], x) for m in await model._cho_cuoc(None, bo_nao) for x in m["model"]]
    nay, ke = model_cua(bo_nao, cuoc), ", ".join(x["ten"] for _, x in ds)
    if not ten:
        return f"Cuộc này đang dùng {nay['ten'] if nay else 'model của trợ lý'}. Đổi bằng /doi_model kèm tên: {ke}. Gõ /doi_model tro ly để về model của trợ lý."
    if kho.bo_dau(ten).strip() in ("tro ly", "theo tro ly", "bo nao", "theo bo nao", "mac dinh"):
        tro_chuyen.dat_cuoc(bo_nao, cuoc, may="")
        return "Cuộc này lại dùng model của trợ lý."
    chon = next(((may, x) for may, x in ds if kho.bo_dau(ten).strip() in kho.bo_dau(f"{x['ten']} {x['ma']}")), None)
    if not chon:
        return f"Không có model {ten}. Đang có: {ke}."
    tro_chuyen.dat_cuoc(bo_nao, cuoc, may=json.dumps({"may": chon[0], "model": chon[1]["ma"], "ten": chon[1]["ten"]}, ensure_ascii=False))
    return f"Từ câu sau, cuộc này dùng {chon[1]['ten']}."


async def tren_telegram(bot, chat: str, d: dict, n: dict, lenh: str, con: str, nhom: list[dict]) -> None:
    b, cuoc, lenh = bot.bo_nao, d["hoi_thoai"], TEN_MOI.get(lenh, lenh)
    from html import escape

    noi = lambda chu: bot.noi(chat, escape(chu, quote=False))  # noqa: E731
    if lenh in _DUNG and not con:
        return await noi(_DUNG[lenh])
    if lenh in ("gon", "model", "xuat") and not (cuoc and kho.mot(b, "SELECT 1 FROM hoi_thoai WHERE ma=? AND an=0", cuoc)):
        return await noi("Chưa ở cuộc nào. Nhắn một câu, hoặc gõ /cuoc để chọn cuộc.")
    if lenh == "plan":
        await bot._hoi(chat, n, con, [], nhom, trang={"lenh": {"ma": "plan"}})
    elif lenh == "nho":
        await bot._hoi(chat, n, f"Nhớ giúp tôi: {con}", [], nhom, trang={"lenh": {"ma": "nho"}})
    elif lenh == "gon":
        try:
            kq = await gon(b, n["ma"], cuoc)
        except Loi as e:
            return await noi(f"{e.loi} {e.cach_sua or ''}".strip())
        await noi(
            f"Đã nén từ {kq['truoc']:,} chữ còn {kq['sau']:,} chữ. Nhắn tiếp như thường, Zero vẫn nhớ điều đã chốt.".replace(",", ".")
        )
    elif lenh == "model":
        await noi(await _dat_model(b, cuoc, con))
    else:
        ten, chu = hoi_thoai.xuat(b, n["ma"], cuoc)
        await bot.goi(
            "sendDocument",
            tep={"document": (ten, io.BytesIO(chu.encode()))},
            cho=120,
            chat_id=chat,
            caption=f"Cả cuộc tới {datetime.now():%H:%M %d/%m/%Y}",
        )
