"""Khách có thật sự lấy món đó không, đọc bằng mã trên lời khách. Model nghe đơn hay cộng luôn món khách mới hỏi giá; món mới chỉ được vào đơn đang có khi khách nói lấy, thêm, cho, đặt món đó, hay ừ đúng câu tiệm hỏi lấy thêm không. Hàm thuần, không gọi model.

Luật đứng trên mọi luật khác: mất một đơn đắt hơn nhiều so với một bản nháp phải bấm Bỏ. Model nói khách đặt mà mã chưa chắc thì vẫn lên nháp, món chưa chắc để người quyết. Chỉ bỏ hẳn một món khi khách chỉ nhắc nó để hỏi, và từ đó không có một lời nào khác ngoài cảm ơn, ừ, thôi."""
import re
from dataclasses import dataclass, field

from . import kiem_khach
from .kiem_khach import gon

_SO = r"(?:\d{1,3}|mot|hai|ba|bon|nam|sau|bay|tam|chin|muoi|vai|cap)"
_DON_VI = r"(?:ly|coc|phan|cai|hop|chai|suat|mieng|dia|to|combo|lon|goi|bich|tui|cay|o)"
_LUONG = re.compile(rf"\b{_SO} {_DON_VI}\b")
_LAY = re.compile(rf"\bcho {_SO} {_DON_VI}\b|" r"\b(?:lay|them|chot|dat|mua|order|oder|doi|thay|nua|ship|lam cho|cho (?:minh|em|anh|chi|toi|to|chau|co|chu|bac|xin)(?! (?:hoi|xin (?:gia|menu|dia chi|so)|xem|gap|biet|minh hoi|em hoi)\b))\b")
_HOI = re.compile(r"\b(?:hoi|nhiu|nhieu|bao nhieu|bn|gia|may (?:tien|dong|k)|sao|the nao|la gi|gi|o dau|(?:co|con) (?:\w+ ){0,6}(?:khong|ko|k|hong|hok|chua)|ngon (?:khong|ko|k))\b")
_NOI_TIEP = re.compile(rf"\b{_SO} {_DON_VI}\b|\b(?:them|nua)\b|\b(?:lay|dat|mua|chot|cho \w+)\b.*\b(?:luon|do|ca hai|het|di)\b")  # nói lấy mà không gọi tên: là món vừa nhắc
_LAM = re.compile(rf"\b(?:chot|lam|lm|giao|ship|giu|ghe|qua lay|stk|so tai khoan|chuyen khoan|ck)\b|(?<!hon )\b{_SO}\b")  # sau khi nghe giá mà nói mấy chữ này là đã lấy
_UNG = re.compile(r"(?:da|vang|u|uh|uhm|um|ok|oke|okie|oki|dung|phai|chuan|duoc|dong y|co)\b")
_KHEP = re.compile(r"\b(?:cam on|thanks?|tks|thoi|khoi|(?:lan|dip|hom|bua|khi) (?:khac|sau)|biet roi|de (?:em|anh|chi|minh) (?:xem|tinh|nghi))\b")
_MOI = re.compile(r"\b(?:lay|them|dat|chot|dung|goi|ghi|uong|an)\b(?:.*\b(?:khong|ko|chua|nhe|nha|phai|luon)\b)")
_HOI_CHON = re.compile(r"\b(?:lay|them|dat|dung|goi|uong|an|chon) (?:them )?(?:mon |nuoc |banh |loai )?(?:gi|nao)\b")
BOT = re.compile(r"\b(?:bo|bot|thoi|khoi|khong (?:lay|can|mua)|ko lay|k lay|doi|thay|chi (?:lay|con|can)|con (?:lai )?\d|giam|huy)\b")
_CO = set("co size sz nho vua lon s m l xl to".split())
_DEM = set("cho minh em anh chi toi to chau co chu bac xin lay them chot dat mua order oder doi thay thanh nua ship luon nha nhe nhen nghe di a oi shop quan tiem vay voi va roi thi la dum giup gium do nay kia het ca mon ok oke u uh da vang moi loai ban nhieu ngon qua mang ve dem duoc khong con lai gap som".split())
_CHU_SO = set("mot hai ba bon nam sau bay tam chin muoi vai cap".split())


def goc_mon(ten: str) -> str:
    """Tên món bỏ phần cỡ: "Muối Mây cỡ lớn" và "Muối Mây" là một món."""
    return " ".join(t for t in gon(ten).split() if t not in _CO) or gon(ten)


def _con_chu(ve: str, co: set[str]) -> bool:
    """Phần nói món của một vế (trước chữ giao, trước giờ) còn chữ nào ngoài tên món đã khớp, số lượng, cỡ và tiếng đệm không."""
    g = re.split(r"\b(?:giao|ship|toi|den|luc|dia chi|sdt|so dien thoai)\b|\b\d{1,2} ?(?:h|gio)\b|\b\d{8,}\b", gon(ve))[0]
    return any(not re.fullmatch(rf"{_SO}|{_DON_VI}|\d+\w?", t) and t not in _DEM and t not in _CO and not any(t in m.split() for m in co) for t in g.split())


@dataclass
class Loi:
    """Khách đã nói gì về từng món từ lần đơn được ghi trước. Mỗi món là `goc_mon`."""
    lay: set[str] = field(default_factory=set)  # nói rõ là lấy
    nghi: set[str] = field(default_factory=set)  # nhắc tới mà chưa rõ lấy hay hỏi
    hoi: set[str] = field(default_factory=set)  # chỉ hỏi
    tron: set[str] = field(default_factory=set)  # nói lấy mà không gọi tên, như "thêm 1 ly luôn": là món vừa nhắc
    dap: bool = False  # có tin đáp ngay câu tiệm hỏi, như "lớn hết"
    tiep: bool = False  # sau khi hỏi giá, khách còn nói một điều gì đó, dù mã không hiểu là gì: "ok chốt", "2 nha em", "rồi giao qua giúp mình"
    ro: bool = False  # và điều đó là một lời lấy rõ ràng
    u: bool = False  # sau khi hỏi giá chỉ đáp "ok e": có khi là lấy, có khi là nghe rồi
    la: int = 0  # câu nói lấy mà còn chữ không khớp món nào của tiệm: khách gọi tắt, hay gõ sai, như "2 mm lớn"
    chua_ten: bool = False  # nói lấy mà chưa hề nói món gì, như "cho mình 5 ly giao 6 Lê Lai"
    chu: str = ""


def _con_noi(chu: str, g: str) -> bool:
    """Tin này có gì ngoài cảm ơn, ừ, thôi khỏi, hay lại một câu hỏi giá không. "Nhiêu 1 cái" là hỏi giá, "4 ly hết nhiêu" là mua."""
    if _LAY.search(g) or re.search(rf"\b(?!(?:1|mot) ){_SO} {_DON_VI}\b", g):
        return True
    hoi = "?" in chu or re.search(r"\b(?:nhiu|bao nhieu|gia|bn|hoi|may (?:tien|dong|k)|(?:co|con) (?:\w+ ){0,6}(?:khong|ko|k|hong|hok))\b", g)  # hẹp hơn `_HOI`: "nhiều kem nha", "uống thử coi sao" không phải câu hỏi
    return not hoi and not kiem_khach.ket_chuyen(chu, "") and not (_KHEP.search(g) and not re.search(r"\d", g))


def chi_khep(chu: str) -> bool:
    """Chỉ là cảm ơn, thôi, để sau: không có gì để đọc. "Ok e" trơn thì chưa chắc, vẫn đọc."""
    g = gon(chu)
    return bool(_KHEP.search(g)) and kiem_khach.ket_chuyen(chu, "")


def la_cau_hoi(chu: str) -> bool:
    """Tiệm vừa hỏi khách một điều: tin khách kế đó, dù chỉ hai chữ, là câu đáp."""
    return "?" in chu or bool(re.search(r"\b(?:gi|nao|may|bao nhieu|khong|chua|phai khong|o dau)(?: (?:a|ta|anh|chi|em|minh|shop|nhe|nha|vay))*$", gon(chu)))


def co_ten(chu: str, mon: list[str]) -> bool:
    """Trong câu có tên món nào của tiệm không."""
    return bool(_nhac(chu, {goc_mon(t): t.split()[0].lower() for t in mon if gon(t)}))


def _nhac(chu: str, menu: dict[str, str]) -> set[str]:
    """Món của tiệm được nhắc trong một vế. `menu`: {goc_mon: chữ đầu của tên, còn dấu}. Khách hay gọi tắt: "trà đào" là Trà đào cam sả, "latte" đủ khi chỉ một món mở đầu bằng chữ đó."""
    tu, ra, tho = gon(chu).split(), set(), set(re.findall(r"\w+", chu.lower()))
    co_dau = not chu.isascii()  # khách gõ có dấu thì so cả dấu: "sinh nhật" có chữ "sinh" nhưng "mười" không phải "muối"
    van = f" {' '.join(tu)} "
    for m in menu:
        t = m.split()
        if f" {m} " in van or len(t) > 2 and f" {t[0]} {t[1]} " in van and not any(k != m and f" {k} " in van for k in menu if k.startswith(f"{t[0]} {t[1]}")):
            ra.add(m)
        elif len(t[0]) > 3 and (menu[m] in tho if co_dau else t[0] in tu and t[0] not in _CHU_SO) and sum(k.split()[0] == t[0] for k in menu) == 1:
            ra.add(m)
    return ra


def doc(tin: list[dict], tu_so: int, mon: list[str], ten_tiem: str = "") -> Loi:
    """`tin`: [{vai, chu, so}] cũ trước. Chỉ tính lời khách sau tin số `tu_so`; các tin trước chỉ để biết món nào vừa được nhắc. `ten_tiem`: "Tiệm cà phê Mây" trong câu chào là tên tiệm, không phải món cà phê."""
    if ten_tiem.strip():
        tin = [{**t, "chu": re.sub(re.escape(ten_tiem.strip()), " ", t["chu"], flags=re.I)} for t in tin]
    menu, ra, vua, moi_lay, hoi_gi, cau_hoi = {goc_mon(t): t.split()[0].lower() for t in mon if gon(t)}, Loi(), set(), set(), False, False
    for t in tin:
        if t["vai"] != "khach":
            cau = re.split(r"(?<=[.!?\n])\s*", t["chu"])
            moi_lay = {m for c in cau if _MOI.search(gon(c)) for m in _nhac(c, menu) or _nhac(t["chu"], menu)}
            hoi_gi, vua = bool(_HOI_CHON.search(gon(t["chu"]))), _nhac(t["chu"], menu) or vua
            cau_hoi = la_cau_hoi(t["chu"])
            continue
        g, tinh = gon(t["chu"]), t["so"] > tu_so
        if tinh:
            ra.chu += g + "\n"
            ra.tiep |= bool(ra.hoi) and _con_noi(t["chu"], g)
            ra.ro |= bool(ra.hoi) and _con_noi(t["chu"], g) and bool(_LAY.search(g) or _LAM.search(g))
            ra.u |= bool(ra.hoi) and bool(_UNG.match(g)) and not _KHEP.search(g)
            ra.dap |= cau_hoi and not _HOI.search(g) and not _KHEP.search(g)
            if _UNG.match(g) and moi_lay and not _HOI.search(g):
                (ra.nghi if _KHEP.search(g) else ra.lay).update(moi_lay)
        for v in re.findall(r"[^,.;?!\n]+\??", t["chu"]):
            gv, co = gon(v), _nhac(v, menu)
            hoi = bool(_HOI.search(gv)) or v.endswith("?")
            lay = bool(_LAY.search(gv) or _LUONG.search(gv) or any(re.search(rf"\b{_SO} {re.escape(m.split()[0])}\b", gv) for m in co))
            if co:
                if not tinh and hoi and not lay:
                    ra.hoi |= co  # hỏi từ trước rồi mới "ok cảm ơn" thì vẫn là món mới hỏi
                if tinh:
                    (ra.lay if lay and not hoi or hoi_gi and not hoi else ra.hoi if hoi and not lay else ra.nghi).update(co)
                    ra.la += lay and not hoi and _con_chu(v, co)
                vua = co
            elif tinh and not hoi and _NOI_TIEP.search(gv) and not _KHEP.search(gv):
                if vua and not _con_chu(v, set()):
                    ra.lay |= vua
                    ra.tron |= vua
                elif _con_chu(v, set()):  # có chữ lạ: khách gọi tắt một món, không phải món vừa nhắc
                    ra.la += 1
                else:
                    ra.chua_ten = True
            elif tinh and lay and not hoi and re.search(r"\b(?:lay|mua|chot|them|cho \w+)\b", gv) and not vua:
                ra.la += _con_chu(v, set())
                ra.chua_ten |= not _con_chu(v, set())
        moi_lay, hoi_gi, cau_hoi = set(), False, False
    return ra


CHUA_RO = "Món khách chưa nói rõ"


def loc(truoc: list[dict], moi: list[dict], loi: Loi) -> tuple[list[dict], list[dict] | None, list[str]]:
    """(món ghi vào đơn, cả danh sách khách có thể đang xin khi chưa chắc, tên món cần người xem lại). Trả danh sách trống chỉ khi mọi món đều là món khách mới hỏi giá rồi thôi."""
    ten = lambda m: goc_mon(m["ten"])  # noqa: E731
    trong = lambda nhom, m: any(x == ten(m) or set(ten(m).split()) <= set(x.split()) for x in nhom)  # noqa: E731
    chi_hoi = lambda m: trong(loi.hoi, m) and not trong(loi.lay | loi.nghi, m) and not loi.tiep  # noqa: E731
    chac = lambda m: trong(loi.lay, m) or bool(loi.la) and not trong(loi.hoi | loi.nghi, m)  # noqa: E731
    truoc = [m for m in truoc if m["ten"] != CHUA_RO]
    if not truoc:
        con = [m for m in moi if loi.u or not chi_hoi(m)]
        if ro := [m for m in con if chac(m)]:
            return ro, con if len(ro) < len(con) else None, []
        if con and loi.chua_ten and not any(trong(loi.hoi | loi.nghi, m) for m in con):  # "cho mình 5 ly giao 6 Lê Lai": có đặt mà chưa nói món gì, tên món là model tự nghĩ ra
            return [{"ten": CHUA_RO, "sl": max(m["sl"] for m in con), "gia": None, "ghi": ""}], None, []
        return con, None, [m["ten"] for m in con if trong(loi.hoi, m) and not trong(loi.nghi, m) and not (loi.ro and len(loi.hoi) == 1)]  # hỏi đúng một món rồi nói lấy thì là món đó; hỏi mấy món, hay chỉ "ok e", thì để người xem
    co, bot = {ten(m): m for m in truoc}, bool(BOT.search(loi.chu))
    noi = bool(loi.lay or loi.la or bot or loi.dap or _LAY.search(loi.chu))
    ra, xin = [], False
    for m in moi:
        if ten(m) in co:
            du = m["sl"] - co[ten(m)]["sl"] if loi.tron and not trong(loi.tron, m) and not any(trong(loi.tron, x) for x in moi) else 0
            ra.append({**m, "sl": co[ten(m)]["sl"]} if du > 0 else m if noi or co[ten(m)]["gia"] is None else co[ten(m)])
            if du > 0:  # "thêm 1 ly" ngay sau khi hỏi bạc xỉu mà model cộng vào món đang có: phần thêm là món vừa hỏi, giá để người chọn
                ra.append({"ten": sorted(loi.tron)[0], "sl": du, "gia": None, "ghi": ""})
        elif chac(m):
            ra.append(m)
        elif not chi_hoi(m):
            xin = True
    if not bot:  # khách không nói bớt gì mà lần nghe này thiếu món đang có: giữ
        ra = [*ra, *(m for k, m in co.items() if k not in {ten(x) for x in ra})]
    return ra, [*ra, *(m for m in moi if ten(m) not in {ten(x) for x in ra} and not chi_hoi(m))] if xin else None, []
