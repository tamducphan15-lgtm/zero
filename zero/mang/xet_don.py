"""Chỗ duy nhất ghi điều khách đặt, đổi hay huỷ vào sổ đơn. Mọi tin khách nhắn tới đều qua đây, dù bot đang bật hay tắt, hay người đang lo cuộc đó.
Lượt soạn câu trả lời đã nghe luôn đơn nên dùng kết quả đó (`tu_cau`). Không ai soạn thì chạy đúng lượt đó và chỉ giữ phần đơn (`doc_nen`): câu "chốt 4 ly" mà rơi mất là tiệm mất một đơn.
Model chỉ nghe. Tên món, cỡ, giá do code tra trong tài liệu, địa chỉ và giờ phải có thật trong lời khách; ghi vào sổ thế nào là việc của `don_khach.tu_bot`."""

import asyncio
import json
import re
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends

from .. import kho, kiem_khach, mon_xin, nhat_ky
from ..duong import bo, can
from ..loi import Loi
from . import bot_khach, don_khach, khach, viec_khach

GAN = timedelta(days=3)  # chỉ đọc các tin trong chừng này trước tin cuối, kẻo chuyện mua tháng trước thành đơn hôm nay
# Lời khách có thể là đặt hàng: đọc trên chữ đã bỏ dấu. Nghiêng về phía đọc
_MUA = re.compile(
    r"\b(?:chot|dat|lay|mua|order|oder|giao|ship|mang di|mang ve|dem ve|them|bot|doi|huy|giu|hen|book|de danh|lam (?:giup|cho)|goi (?:mon|minh|em|cho)|cho (?:minh|em|anh|chi|toi|to|chau|co|chu|bac|xin)|\d+\w{0,3})\b"
)
_THOI = re.compile(
    r"\b(?:huy|thoi|cancel|(?:khong|ko|k|hong|hok) (?:lay|mua|dat|can|uong|an|giao|nhan)|(?:lan|dip|hom|bua|khi) khac|bo (?:don|di|het))\b"
)
# Khách nói lấy lại đơn trước, và khách nói giao chỗ cũ
_TRUOC = r"(?:(?:lan|hom|bua|don|dot|ngay) (?:truoc|bua|no|roi|qua|kia|cu)|truoc gio|moi (?:khi|lan|bua)|thuong le|hoi (?:truoc|bua)|cu)"
_CHO_CU = re.compile(rf"\b(?:cho|dia chi|nha|noi|giao)(?: \w+)? {_TRUOC}\b")
_NHU_CU = re.compile(
    rf"\b(?:nhu|giong|y|y het|y chang|y nhu|lay lai|dat lai|lam lai|theo)(?: \w+){{0,2}}? {_TRUOC}\b|\b(?:mon|don) (?:cu|lan truoc|hom bua|hom truoc)\b|\by (?:vay|cu|chang)\b"
)
_doc: dict[tuple[str, str], asyncio.Task] = {}  # mỗi cuộc một lượt đọc, có tin mới thì lượt đó tự đọc lại
_da_xet: dict[tuple[str, str], int] = {}  # (trợ lý, cuộc) → đã xét tới tin khách số mấy


def _tin(b: str, cuoc: str, het: bool = False) -> list[dict]:
    """Các tin nói về đơn đang bàn: từ sau đơn đã xong hay đã bỏ gần nhất. `het`: người bảo lên đơn, thì đọc cả các tin trước đó."""
    ds = kho.doc(b, "SELECT * FROM (SELECT * FROM kh_tin WHERE cuoc=? AND trang_thai<>'hong' ORDER BY so DESC LIMIT 40) ORDER BY so", cuoc)
    moc = "" if het else don_khach.xong_luc(b, cuoc)
    gan = datetime.fromisoformat(ds[-1]["luc"]) - GAN if ds else None
    return [t for t in ds if (het or t["luc"] > moc) and datetime.fromisoformat(t["luc"]) > gan]


def _cuoi(tin: list[dict]) -> int:
    return max((t["so"] for t in tin if t["vai"] == "khach"), default=0)


def _dang_doc(b: str, bot: dict, cuoc: str, tin: list[dict]) -> bool:
    """Có gì đáng đọc không. Dựa vào chỗ cuộc chat đang đứng chứ không chỉ vào chữ của tin mới: "bạc xỉu lớn nha em", "lớn hết" không mang chữ mua nào mà vẫn là chốt đơn. Đọc thừa tốn một lượt, đọc thiếu là mất một đơn."""
    da, khach_noi = _da_xet.get((b, cuoc), 0), [t for t in tin if t["vai"] == "khach" and t["chu"]]
    if not (moi := [t for t in khach_noi if t["so"] > da]):
        return False
    if (so := don_khach.dang_mo(b, cuoc)) and so["trang_thai"] != "chot":
        return True  # đang có bản nháp, hay vừa huỷ: tin nào cũng có thể là nói tiếp
    if any(i and tin[i - 1]["vai"] != "khach" and mon_xin.la_cau_hoi(tin[i - 1]["chu"]) for i, t in enumerate(tin) if t in moi):
        return True  # khách đáp câu tiệm vừa hỏi
    if mon_xin.sau_gia(tin, _ten_mon(b, bot)) == "tron":
        return True  # tên món có khi chỉ tiệm nói
    g, tu, mon = kiem_khach.gon("\n".join(t["chu"] for t in moi)), don_khach.da_ghi_toi(b, cuoc), _ten_mon(b, bot)
    if mon_xin.co_ten("\n".join(t["chu"] for t in khach_noi if t["so"] > tu), mon) and not mon_xin.chi_khep(
        "\n".join(t["chu"] for t in moi)
    ):
        return True  # đã nhắc tới một món mà chưa thành đơn: "lm lun đi b", "ít đá nhiều kem nha", "gửi stk mình ck" đều là chốt, chỉ lời cảm ơn trơn thì thôi
    return bool(
        _MUA.search(kiem_khach.gon("\n".join(t["chu"] for t in khach_noi if t["so"] > tu))) or _NHU_CU.search(g) or so and _THOI.search(g)
    )


def _ten_mon(b: str, bot: dict) -> list[str]:
    return [m.ten for m in viec_khach.nguon(b, bot).mon if m.hang and m.gia]


def _ghi(b: str, bot: dict, c: dict, tin: list[dict], kq: dict, chu: str = "", het: bool = False) -> str:
    """Điều khách nói về mình vào hồ sơ, đơn vào sổ. `chu`: câu trả lời vừa soạn, có khi nói phí giao. Trả mã đơn, trống là không ghi đơn nào."""
    if _CHO_CU.search(
        kiem_khach.gon(kq["ho_so"].get("dia_chi") or "")
    ):  # model chép nguyên chữ "chỗ cũ": lấy nơi của đơn trước, chưa có thì hồ sơ
        cu = [d["nd"]["dia_chi"] for d in don_khach.don_cu(b, c["khach"]) if d["nd"]["dia_chi"]] or [khach.ho_so(b, c["khach"])["dia_chi"]]
        kq = {**kq, "ho_so": {**kq["ho_so"], "dia_chi": cu[0]}}
    if kq["ho_so"]:
        hs = kho.mot(b, "SELECT * FROM kh_khach WHERE ma=?", c["khach"])
        moi = {k: v for k, v in kq["ho_so"].items() if k != "ghi" and not hs[k]}
        if (ghi := kq["ho_so"].get("ghi")) and kiem_khach.gon(ghi) not in kiem_khach.gon(hs["ghi"]):
            moi["ghi"] = f"{hs['ghi']}\n{ghi}".strip()[-2000:]
        if moi:
            khach.sua_ho_so(b, c["khach"], moi)
    if (
        kq.get("ket") == "huy"
        and not _chi_thoi_mon_hoi(b, bot, c, tin)
        and _THOI.search(
            kiem_khach.gon("\n".join(t["chu"] for t in tin if t["vai"] == "khach" and t["so"] > don_khach.da_ghi_toi(b, c["ma"])))
        )
    ):
        don_khach.khach_huy(b, c["ma"], _cuoi(tin))
    elif kq.get("ket") != "huy" and _doi_y(b, bot, c, tin, kq):
        don_khach.thoi_huy(b, c["ma"], _cuoi(tin))
    noi = {k: kq["ho_so"].get(k, "") for k in ("ten", "dien_thoai", "dia_chi")}
    mo = (so := don_khach._dang_mo(b, c["ma"])) and so["trang_thai"] == "nhap"
    y = "" if het else mon_xin.xet_y(kq.get("y") or "", tin, _ten_mon(b, bot), bot["dat"]["shop"], viec_khach.nguon(b, bot))
    if y == "hoan" and mo:  # đơn đang có thì giữ, chỉ thôi tự xác nhận
        don_khach.khach_hoan(b, c["ma"])
        return ""
    if not (d := kq["don"]):  # khách chỉ gửi địa chỉ hay số điện thoại: vẫn là chuyện của đơn đang đợi
        if kq.get("ket") != "huy" and (noi["dia_chi"] or noi["dien_thoai"]):
            don_khach.them_noi(b, c["ma"], noi, _cuoi(tin))
        return ""
    xin = None
    if y == "hoi" and d.get("nhu"):  # "như cũ hết nhiêu em": đơn cũ đã nói trọn món
        y = "xem"
    if not mo and y in ("hoan", "hoi"):
        return ""
    if d["kieu"] == "don" and not d.get("nhu") and not het:
        d, xin = _loc_mon(b, bot, c, tin, d, kq.get("y") == "lay" and not y)
        if not d:
            return ""
    if not mo and y == "xem":
        d = {**d, "xem": [m["ten"] for m in d["mon"]]}
    ma = don_khach.tu_bot(
        b,
        c["ma"],
        {**noi, **d, "phi": bot_khach.phi_giao([*don_khach.loi_ve_phi(b, c["ma"]), chu])},
        _cuoi(tin),
        them=kq.get("ket") == "them",
        lai=het,
    )
    if ma and xin:
        don_khach.khach_xin_mon(b, ma, xin, _cuoi(tin))
    return ma


def _doi_y(b: str, bot: dict, c: dict, tin: list[dict], kq: dict) -> bool:
    """Tin cuối của khách là lấy, là đặt lại, sau khi đã nói huỷ."""
    cuoi = next((t for t in reversed(tin) if t["vai"] == "khach" and t["chu"]), None)
    if (
        not cuoi
        or _THOI.search(g := kiem_khach.gon(cuoi["chu"]))
        and not re.search(r"\b(?:van (?:lay|giao|giu|nhan|dat)|lay lai|dat lai|khoi huy|khong huy)\b", g)
    ):
        return False
    loi = mon_xin.doc(tin, cuoi["so"] - 1, _ten_mon(b, bot), bot["dat"]["shop"])
    return bool(kq["don"] or loi.lay or loi.la or re.search(r"\b(?:van (?:lay|giao|giu|nhan|dat)|lay lai|dat lai|khoi huy|khong huy)\b", g))


def _loi_ve_mon(b: str, bot: dict, c: dict, tin: list[dict], mon: list[dict]) -> mon_xin.Loi:
    return mon_xin.doc(
        tin,
        don_khach.da_ghi_toi(b, c["ma"]),
        [*_ten_mon(b, bot), *(m["ten"] for m in mon if m["ten"] != mon_xin.CHUA_RO)],
        bot["dat"]["shop"],
    )


def _loc_mon(b: str, bot: dict, c: dict, tin: list[dict], d: dict, lay: bool) -> tuple[dict | None, list[dict] | None]:
    """Món model vừa nghe, qua một chốt bằng mã (`mon_xin`): món khách mới hỏi giá rồi thôi thì không vào đơn. Trả (đơn, cả danh sách khách có thể đang xin); đơn trống chỉ khi mọi món đều như vậy. Còn lại, mã không chắc thì vẫn lên nháp và ghi rõ món cần xem (`xem`)."""
    so = don_khach._dang_mo(b, c["ma"])
    truoc = json.loads(so["nd"])["mon"] if so and so["trang_thai"] == "nhap" and so["kieu"] == "don" else []
    if not d["mon"]:
        return d, None
    loi = _loi_ve_mon(b, bot, c, tin, [*truoc, *d["mon"]])
    mon, xin, xem = mon_xin.loc(truoc, d["mon"], loi, lay)
    if truoc and not (loi.lay or loi.la):  # khách nói tiếp mà vẫn chưa có lời lấy rõ ràng thì chỗ chưa chắc còn nguyên
        xem = [x for x in dict.fromkeys([*json.loads(so["nd"]).get("xem", []), *xem]) if x in {m["ten"] for m in mon}]
    return ({**d, "mon": mon, "xem": xem} if mon else None), xin


def _chi_thoi_mon_hoi(b: str, bot: dict, c: dict, tin: list[dict]) -> bool:
    """ "Vậy thôi khỏi, cảm ơn em" ngay sau khi hỏi giá món khác là thôi món đó, đơn đang có vẫn còn. Nói rõ huỷ, không lấy nữa thì mới là huỷ đơn."""
    hai = [i for i, t in enumerate(tin) if t["vai"] == "khach" and t["chu"]][-2:]
    if len(hai) < 2 or re.search(r"\b(?:huy|cancel|(?:khong|ko|k) (?:lay|mua|dat|giao)|bo don|don)\b", kiem_khach.gon(tin[hai[1]]["chu"])):
        return False
    vua = mon_xin.doc(tin[hai[0] : hai[1]], 0, _ten_mon(b, bot), bot["dat"]["shop"])
    return bool(vua.hoi) and not vua.lay


def doc_nen(b: str, cuoc: str) -> None:
    """Chưa ai nghe ra đơn từ các tin mới của khách: đọc ngầm. Gọi bao nhiêu lần cũng chỉ một lượt cho mỗi tin."""
    if not (t := _doc.get((b, cuoc))) or t.done():
        t = _doc[(b, cuoc)] = asyncio.create_task(_theo(b, cuoc))
        t.add_done_callback(
            lambda t: (
                _doc.get((b, cuoc)) is t and _doc.pop((b, cuoc)),
                t.cancelled() or t.exception() and nhat_ky.log.error("Đọc đơn của khách hỏng", exc_info=t.exception()),
            )
        )


def bot_cua(b: str, cuoc: str) -> dict | None:
    """Bot trực kênh này. Kênh chưa có bot thì mượn bảng giá của bot đầu tiên, như lúc Zero soạn hộ."""
    x = kho.mot(
        b,
        "SELECT x.* FROM bk_bot x WHERE x.xoa=0 ORDER BY x.ma=(SELECT k.bot FROM kh_cuoc c JOIN kh_kenh k ON k.ma=c.kenh WHERE c.ma=?) DESC, x.rowid LIMIT 1",
        cuoc,
    )
    return x and bot_khach._mo(x)


def tu_cau(b: str, bot: dict, c: dict, tin: list[dict], kq: dict) -> str:
    """Một lượt soạn vừa xong: ghi điều nó nghe được, trả mã đơn, trống là không có đơn nào."""
    den = _cuoi(tin)
    _da_xet[(b, c["ma"])] = max(den, _da_xet.get((b, c["ma"]), 0))
    return _ghi(b, bot, c, tin, kq, kq["chu"])


async def _theo(b: str, cuoc: str) -> None:
    while bot := bot_cua(b, cuoc):
        tin = _tin(b, cuoc)
        if (den := _cuoi(tin)) <= _da_xet.get((b, cuoc), 0):
            return
        im = (datetime.now().astimezone() - datetime.fromisoformat(next(t["luc"] for t in reversed(tin) if t["so"] == den))).total_seconds()
        if im < bot["dat"]["gom"]:  # khách hay nhắn vài tin liền: đợi im một chút rồi đọc một lần
            await asyncio.sleep(bot["dat"]["gom"] - im + 0.05)
            continue
        if not _dang_doc(b, bot, cuoc, tin):
            _da_xet[(b, cuoc)] = den
            return
        try:
            kq = await _nghe(b, bot, cuoc, tin)
        except Loi as e:
            nhat_ky.log.warning("Đọc đơn của khách: %s", e.loi)
            _da_xet[(b, cuoc)] = den
            return
        c = kho.mot(b, "SELECT * FROM kh_cuoc WHERE ma=?", cuoc)
        if not c:
            return
        if _cuoi(_tin(b, cuoc)) != den:  # khách nhắn thêm trong lúc đọc
            continue
        if _da_xet.get((b, cuoc), 0) < den:  # trong lúc đó có người bấm Zero soạn thì lượt kia đã ghi rồi
            tu_cau(b, bot, c, tin, {**kq, "chu": ""})
            if not kq["don"]:
                _bao_hoi_lai(b, c, tin)


def _bao_hoi_lai(b: str, c: dict, tin: list[dict]) -> None:
    """Khách muốn như lần trước mà có mấy đơn khác nhau, hay chưa có đơn nào: người phải biết, kẻo khách đợi một đơn không ai lên."""
    moi = kiem_khach.gon("\n".join(t["chu"] for t in tin if t["vai"] == "khach" and t["so"] > don_khach.da_ghi_toi(b, c["ma"])))
    if not _NHU_CU.search(_CHO_CU.sub(" ", moi)) or don_khach._dang_mo(b, c["ma"]):
        return
    ds = don_khach.don_cu(b, c["khach"])
    khach.bao_nguoi(
        b,
        c["ma"],
        f"{khach.ho_so(b, c['khach'])['ten'] or 'Một khách'} muốn đặt như lần trước",
        "Hỏi lại khách muốn giống đơn nào. " + ("; ".join(map(don_khach.ke_mot_don, ds)) if ds else "Sổ chưa có đơn nào của khách này."),
        f"nhu{_cuoi(tin)}",
        rieng=True,
    )


async def _nghe(b: str, bot: dict, cuoc: str, tin: list[dict], len_don: bool = False) -> dict:
    """Chạy lượt trả lời khách mà chỉ cần phần đơn. Người đã trả lời câu cuối thì lượt vẫn đọc tới tin khách sau cùng."""
    c = khach.lay_cuoc(b, cuoc)
    while tin and tin[-1]["vai"] != "khach" and not len_don:
        tin = tin[:-1]
    kq = await bot_khach.soan(
        b,
        bot,
        [{**t, "tep": []} for t in tin if t["chu"]],
        khach.ho_so(b, c["khach"]),
        c["kieu"],
        c["bai"],
        cuoc=cuoc,
        len_don=len_don,
        model="haiku",
    )  # không ai chờ câu trả lời nên dùng model nhẹ
    bot_khach.ghi_tien(b, bot, cuoc, "doc", kq)
    return kq


router = APIRouter(prefix="/api/xet-don")


@router.post("")
async def _len_don(cuoc: str = can(), b: str = Depends(bo)):
    """Người bấm "Lên đơn từ cuộc này": đọc cả cuộc rồi lên bản nháp, kể cả khi khách chưa nói đủ. `ma` trống là cuộc này chưa có món nào."""
    c, bot = khach.lay_cuoc(b, cuoc), bot_cua(b, cuoc)
    if (so := don_khach.dang_mo(b, cuoc)) and so["trang_thai"] == "nhap":
        return {"ma": so["ma"], "so": so["so"], "co_san": True}
    if not bot:
        raise Loi("Chưa có bot nào nên Zero chưa biết bảng giá của tiệm.", "Lập một bot ở thẻ Bot soạn sẵn, để tắt cũng được.")
    kq = await _nghe(b, bot, cuoc, tin := _tin(b, cuoc, True), True)
    ma = kq["don"] and _ghi(b, bot, c, tin, {**kq, "ket": "them"}, het=True)
    return {"ma": ma or "", "so": don_khach.lay(b, ma)["so"] if ma else 0, "co_san": False}
