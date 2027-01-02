"""Đọc thư, soạn sẵn: hộp thư đã nối thì vài giờ một lần mã xem có thư mới không, có mới gọi tới model. Thư cần đáp thì thành một thẻ gửi soạn sẵn ở Cần bấm, không thư nào tự đi.

Không có sổ riêng: mỗi hộp thư là một nguồn canh ứng dụng (su_kien.py) giao cho một việc ở mức Đề xuất (theo_lich.py), nên xem, tắt, đổi giờ ở trang Việc như mọi việc khác."""

import asyncio
import json
import re

from fastapi import APIRouter, Depends

from .. import ket_noi, kho, nhat_ky, quyen, theo_lich
from ..duong import ai, bo, can
from ..loi import Loi
from . import bang_viec, su_kien

BANG = ["CREATE TABLE dt_thoi(nguoi TEXT NOT NULL, ung TEXT NOT NULL, PRIMARY KEY(nguoi, ung))"]  # người bấm Để sau: thôi mời nữa
router = APIRouter()
_nen: set[asyncio.Task] = set()
PHUT = 120
TEN = "Đọc thư, soạn sẵn trả lời"
GIAO = """\
Đây là thư mới trong hộp thư. Mục đích: người dùng mở Zero ra là thấy thư trả lời đã soạn, chỉ còn bấm.
1. Bỏ qua quảng cáo, bản tin, thông báo tự động, thư đã có người trả lời.
2. Thư cần đáp: mở đọc cả chuỗi thư, tra tài liệu và sổ, soạn thư trả lời trọn vẹn theo giọng các thư cũ của người dùng, rồi gọi thẳng công cụ trả lời hay gửi với bản cuối. Thẻ tự hiện cho người dùng bấm. Chưa ai bấm thì làm tiếp thư sau, đừng gọi lại.
3. Thư cần một con số, một ngày hay một quyết định mà không nơi nào ghi: đừng đoán, đừng soạn. Ghi vào `viec_cua_toi` hạn hôm nay, tên nói đúng điều cần họ quyết, như "Trả lời anh Bình: chọn ngày giao hàng".
4. Lời hứa: xem thư người dùng đã gửi trong hai ngày qua. Chỗ nào hứa làm gì trước một lúc cụ thể mà chưa thấy làm thì ghi vào `viec_cua_toi`, tên bắt đầu bằng "Đã hứa:", nhắc trước hạn một tiếng. Xem danh sách trước, có rồi thì thôi. Hạn trong hôm nay mà là gửi thư thì soạn sẵn luôn như mục 2.
5. Trả lời dưới sáu dòng: đã soạn cho ai về việc gì, điều cần người dùng quyết, và một dòng "Để sau được:" kể các thư còn lại. Không có thư nào cần đáp và không có lời hứa nào thì trả lời đúng một câu: Không có gì mới."""
LAN_DAU = "Lần đầu, chưa có thư mới tới. Tự mở hộp thư, xem các thư nhận trong hai ngày gần đây, rồi làm đúng như lời giao. Nhiều thì chọn năm thư đáng trả lời nhất."
GIO_HEN = "06:30"
TEN_HEN = "Chuẩn bị cho các cuộc hẹn"
GIAO_HEN = """\
Mở lịch của người dùng, xem các cuộc hẹn hôm nay. Mục đích: trước mỗi cuộc họ đã có đủ điều cần biết mà không phải tự lục.
1. Bỏ qua việc riêng, giờ nghỉ, sinh nhật, cuộc đã huỷ hay đã qua giờ.
2. Mỗi cuộc còn lại: tra thư, tài liệu, sổ, cuộc trò chuyện cũ về đúng người và đúng việc đó.
3. Ghi vào `viec_cua_toi` thành lịch hẹn, tên và giờ như trong lịch, nhắc trước 15 phút. Ghi chú dưới sáu dòng: gặp ai; lần trước chốt gì; họ đang đợi gì ở mình; con số hay tệp cần cầm theo; một câu nên hỏi. Dòng nào không tra ra thì bỏ, đừng đoán. Xem danh sách trước, cuộc nào có rồi thì chỉ bổ sung ghi chú.
4. Trả lời dưới năm dòng: hôm nay có mấy cuộc, cuộc nào cần chuẩn bị thêm gì. Không có cuộc nào thì trả lời đúng một câu: Không có gì mới."""
_LICH = re.compile(r"\b(?:calendars?|events?|lich|cuoc hen|su kien)\b")
_THU = re.compile(r"\b(?:e?mails?|gmail|outlook|inbox|threads?|thu|hop thu)\b")
_NHIEU = re.compile(r"\b(?:list|search|query|find|fetch|recent|new|doc|xem|tim|liet ke|hop thu|moi)\b")
_KHAC = re.compile(r"\b(?:labels?|drafts?|attachments?|filters?|folders?|nhan|nhap|thu muc|slack|channel)\b")
_GUI = re.compile(r"\b(?:send|reply|gui|tra loi)\b")
_O_TIM = ("q", "query", "search_query", "tim")


def cach_xem(bo_nao: str, h: dict) -> dict | None:
    """Ứng dụng này có phải hộp thư không, và xem thư mới bằng việc nào: {cong_cu, tham_so}. Phải có cả việc liệt kê thư lẫn việc gửi hay trả lời."""
    cac = kho.doc(bo_nao, "SELECT * FROM cong_cu WHERE ket_noi=? ORDER BY rowid", h["ma"])
    ten = {c["ten"]: quyen.tach_tu(c["ten"]) for c in cac}
    if not any(_GUI.search(t) and _THU.search(f"{t} {kho.bo_dau(c['mo_ta'])}") for c in cac for t in [ten[c["ten"]]]):
        return None
    for c in cac:
        t, khuon = ten[c["ten"]], json.loads(c["khuon"] or "{}").get("inputSchema") or {}
        o_tim = next((o for o in _O_TIM if o in (khuon.get("properties") or {})), "")
        if _NHIEU.search(t) and _THU.search(t) and not _KHAC.search(t) and su_kien.doc_duoc(c):
            gmail = "gmail" in kho.bo_dau(f"{h['ten']} {h['dia_chi']} {c['mo_ta']}")
            if set(khuon.get("required") or ()) - ({o_tim} if gmail else set()):
                continue  # bắt điền một ô mà mã không biết điền gì cho đúng
            return {
                "cong_cu": c["ten"],
                "tham_so": {o_tim: "in:inbox newer_than:2d -category:promotions -category:social"} if o_tim and gmail else {},
            }
    return None


def la_lich(bo_nao: str, h: dict) -> bool:
    """Ứng dụng này có xem được danh sách cuộc hẹn không."""
    return any(
        _LICH.search(t := quyen.tach_tu(c["ten"])) and _NHIEU.search(t) and su_kien.doc_duoc(c)
        for c in kho.doc(bo_nao, "SELECT * FROM cong_cu WHERE ket_noi=? ORDER BY rowid", h["ma"])
    )


def _viec_hen(bo_nao: str, nguoi_: str) -> dict | None:
    return kho.mot(bo_nao, "SELECT * FROM viec WHERE nguoi=? AND loi_giao=? AND xoa=0", nguoi_, GIAO_HEN)


def _nguon(bo_nao: str, nguoi_: str, ung: str) -> dict | None:
    return kho.mot(
        bo_nao,
        "SELECT n.* FROM sk_nguon n JOIN viec v ON v.ma=n.dich ->> '$.viec' WHERE n.nguoi=? AND n.loai='ung_dung' AND n.canh ->> '$.ung_dung'=? AND v.loi_giao=? AND v.xoa=0",
        nguoi_,
        ung,
        GIAO,
    )


def _hop(bo_nao: str, n: dict) -> list[dict]:
    return [
        h
        for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 AND trang_thai='tot' ORDER BY rowid")
        if ket_noi.duoc_dung(bo_nao, h, n)
    ]


@router.get("/api/doc-thu")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    """Các hộp thư đã nối. moi: chưa bật mà cũng chưa bấm Để sau."""
    ra = []
    for h in _hop(b, n):
        if cach_xem(b, h):
            s = _nguon(b, n["ma"], h["ma"])
            ra.append(
                {
                    "ma": h["ma"],
                    "loai": "thu",
                    "ten": h["ten"],
                    "bat": bool(s and s["bat"]),
                    "viec": json.loads(s["dich"])["viec"] if s else "",
                    "moi": not s and not kho.mot(b, "SELECT 1 FROM dt_thoi WHERE nguoi=? AND ung=?", n["ma"], h["ma"]),
                }
            )
        elif la_lich(b, h) and not any(x["loai"] == "hen" for x in ra):
            v = _viec_hen(b, n["ma"])
            ra.append(
                {
                    "ma": h["ma"],
                    "loai": "hen",
                    "ten": h["ten"],
                    "bat": bool(v and v["bat"]),
                    "viec": v["ma"] if v else "",
                    "moi": not v and not kho.mot(b, "SELECT 1 FROM dt_thoi WHERE nguoi=? AND ung=?", n["ma"], h["ma"]),
                }
            )
    return ra


@router.post("/api/doc-thu/{ma}")
async def _dat(ma: str, bat: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    h = next((h for h in _hop(b, n) if h["ma"] == ma), None)
    cach = h and cach_xem(b, h)
    if h and not cach and la_lich(b, h):
        return await _dat_hen(b, n, ma, bat)
    if not cach:
        raise Loi("Zero chưa đọc được hộp thư này.", "Xem lại kết nối ở trang Ứng dụng.", 404)
    s = _nguon(b, n["ma"], ma)
    if not bat:
        if s:
            su_kien.sua(b, n["ma"], s["ma"], {"bat": False})
        kho.ghi(b, "INSERT OR IGNORE INTO dt_thoi(nguoi, ung) VALUES(?,?)", n["ma"], ma)
        return {"viec": ""}
    if bang_viec.dang_tat(b):
        raise Loi("Zero đang được đặt là không tự làm việc nền.", "Bật lại công tắc đó ở trang Việc rồi bấm lần nữa.", 409)
    if s:
        su_kien.sua(b, n["ma"], s["ma"], {"bat": True})
        return {"viec": json.loads(s["dich"])["viec"]}
    r = await su_kien.tao_canh(
        b,
        n["ma"],
        {
            "loai": "ung_dung",
            "ten": f"{TEN}: {h['ten']}",
            "canh": {"ung_dung": ma, "phut": PHUT, **cach},
            "lam": "viec",
            "dich": {"giao": GIAO},
            "gom": True,
            "telegram": False,
        },
    )
    viec = r["dich"]["viec"]
    theo_lich.sua(b, n["ma"], viec, quyen="de_xuat")  # Zero tự nghĩ ra việc gửi này, nên luôn chờ bấm, kể cả với người ở Toàn quyền
    chay = asyncio.create_task(theo_lich.chay_vi_su_kien(b, viec, LAN_DAU))
    _nen.add(chay)
    chay.add_done_callback(_nen.discard)
    nhat_ky.ghi(b, "Bật đọc thư, soạn sẵn", h["ten"])
    return {"viec": viec}


async def _dat_hen(b: str, n: dict, ma: str, bat: bool) -> dict:
    """Việc hằng sáng, dùng đúng máy hẹn giờ như mọi việc khác, nên xem, sửa giờ, tắt đều ở trang Việc."""
    v = _viec_hen(b, n["ma"])
    if not bat:
        if v:
            theo_lich.sua(b, n["ma"], v["ma"], bat=False)
        kho.ghi(b, "INSERT OR IGNORE INTO dt_thoi(nguoi, ung) VALUES(?,?)", n["ma"], ma)
        return {"viec": ""}
    if bang_viec.dang_tat(b):
        raise Loi("Zero đang được đặt là không tự làm việc nền.", "Bật lại công tắc đó ở trang Việc rồi bấm lần nữa.", 409)
    if v:
        theo_lich.sua(b, n["ma"], v["ma"], bat=True)
        return {"viec": v["ma"]}
    v = theo_lich.dat(b, n["ma"], ten=TEN_HEN, loi_giao=GIAO_HEN, lich={"kieu": "ngay", "gio": GIO_HEN}, quyen="de_xuat")
    await theo_lich.chay_ngay(b, n["ma"], v["ma"], "Vừa bật")
    return {"viec": v["ma"]}


def de_sau(bo_nao: str, nguoi_: str) -> dict | None:
    """Dòng "Để sau được" của lần đọc thư gần nhất trong hôm nay: thư đã xem mà không gấp, để người dùng biết là có người đã nhìn tới."""
    t = kho.mot(
        bo_nao,
        """SELECT t.chu, t.ma, t.hoi_thoai FROM lan_chay c JOIN viec v ON v.ma=c.viec JOIN tin t ON t.ma=c.tin
        WHERE v.nguoi=? AND v.loi_giao=? AND v.xoa=0 AND c.trang_thai='xong' AND c.luc>=? ORDER BY c.rowid DESC LIMIT 1""",
        nguoi_,
        GIAO,
        theo_lich.dong_ho().strftime("%Y-%m-%d"),
    )
    m = t and re.search(r"(?im)^[\s>*_-]*để sau được\s*:?[\s*_]*(.+)$", t["chu"])
    return {"chu": re.sub(r"[*_`]", "", m[1]).strip()[:200], "den": f"tro-chuyen/{t['hoi_thoai']}/{t['ma']}"} if m else None
