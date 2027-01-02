"""Khách có thật sự lấy món đó không, đọc bằng mã trên lời khách. Model nghe đơn hay cộng luôn món khách mới hỏi giá; món mới chỉ được vào đơn đang có khi khách nói lấy, thêm, cho, đặt món đó, hay ừ đúng câu tiệm hỏi lấy thêm không. Hàm thuần, không gọi model.

Luật đứng trên mọi luật khác: mất một đơn đắt hơn nhiều so với một bản nháp phải bấm Bỏ. Model nói khách đặt mà mã chưa chắc thì vẫn lên nháp, món chưa chắc để người quyết. Chỉ bỏ hẳn một món khi khách chỉ nhắc nó để hỏi, và từ đó không có một lời nào khác ngoài cảm ơn, ừ, thôi.
Hai lúc chưa có đơn dù model nghe ra đơn (`xet_y`): khách mới hỏi giá, sau đó chưa nói gì; khách hoãn. Khách chốt sau thì đơn đọc lại từ cả đoạn trước."""

import re
from dataclasses import dataclass, field

from . import kiem_khach
from .kiem_khach import gon

_SO = r"(?:\d{1,3}|mot|hai|ba|bon|nam|sau|bay|tam|chin|muoi|vai|cap)"
_DON_VI = r"(?:ly|coc|phan|cai|hop|chai|suat|mieng|dia|to|combo|lon|goi|bich|tui|cay|o)"
_LUONG = re.compile(rf"\b{_SO} {_DON_VI}\b")
_LAY = re.compile(
    rf"\bcho {_SO} {_DON_VI}\b|"
    r"\b(?:lay|them|chot|dat|mua|order|oder|doi|thay|nua|ship|lam cho|cho (?:minh|em|anh|chi|toi|to|chau|co|chu|bac|xin)(?! (?:hoi|xin (?:gia|menu|dia chi|so)|xem|gap|biet|minh hoi|em hoi)\b))\b"
)
_HOI = re.compile(
    r"\b(?:hoi|nhiu|nhieu|bao nhieu|bn|gia|may (?:tien|dong|k)|sao|the nao|la gi|gi|o dau|(?:co|con) (?:\w+ ){0,6}(?:khong|ko|k|hong|hok|chua)|ngon (?:khong|ko|k))\b"
)
_NOI_TIEP = re.compile(
    rf"\b{_SO} {_DON_VI}\b|\b(?:them|nua)\b|\b(?:lay|dat|mua|chot|cho \w+)\b.*\b(?:luon|do|ca hai|het|di)\b"
)  # nói lấy mà không gọi tên: là món vừa nhắc
_LAM = re.compile(
    rf"\b(?:chot|lam|lm|giao|ship|giu|ghe|qua lay|stk|so tai khoan|chuyen khoan|ck)\b|(?<!hon )\b{_SO}\b"
)  # sau khi nghe giá mà nói mấy chữ này là đã lấy
_UNG = re.compile(r"(?:da|vang|u|uh|uhm|um|ok|oke|okie|oki|dung|phai|chuan|duoc|dc|dong y|co)\b")
_KHEP = re.compile(
    r"\b(?:cam on|thanks?|tks|thoi|khoi|(?:lan|dip|hom|bua|khi) (?:khac|sau)|biet roi|de (?:em|anh|chi|minh) (?:xem|tinh|nghi))\b"
)
_MOI = re.compile(r"\b(?:lay|them|dat|chot|dung|goi|ghi|uong|an)\b(?:.*\b(?:khong|ko|chua|nhe|nha|phai|luon)\b)")
_HOI_CHON = re.compile(r"\b(?:lay|them|dat|dung|goi|uong|an|chon) (?:them )?(?:mon |nuoc |banh |loai )?(?:gi|nao)\b")
BOT = re.compile(r"\b(?:bo|bot|thoi|khoi|khong (?:lay|can|mua)|ko lay|k lay|doi|thay|chi (?:lay|con|can)|con (?:lai )?\d|giam|huy)\b")
_BO = re.compile(
    r"\b(?:bo|bot|thoi|khoi|khong (?:lay|can|mua)|ko lay|k lay|chi (?:lay|con|can)|con (?:lai )?\d|giam|huy)\b"
)  # như `BOT` mà không tính "đổi", "thay"
_DOI_HEN = re.compile(
    r"\b(?:doi|chuyen|doi lai|thay) (?:\w+ ){0,3}?(?:gio|dia chi|ngay|sdt|so dien thoai)\b"
)  # "đổi qua 4 giờ" không phải là đổi món
_NHU_AI = re.compile(
    r"\b(?:nhu|giong|y) (?:cua )?(?:chi|em|anh|co|chu|bac|me|ma|ba|bo|minh|toi|tui|nhau)\b"
)  # "ba thì như chị": thêm một phần y như của chị
_CO = set("co size sz nho vua lon bu s m l xl to".split())
_DEM = set(
    "cho minh em anh chi toi to chau co chu bac xin lay them chot dat mua order oder doi thay thanh nua ship luon nha nhe nhen nghe di a oi shop quan tiem vay voi va roi thi la dum giup gium do nay kia het ca mon ok oke u uh da vang moi loai ban nhieu ngon qua mang ve dem duoc khong con lai gap som".split()
)
_CHU_SO = set("mot hai ba bon nam sau bay tam chin muoi vai cap".split())


def goc_mon(ten: str) -> str:
    """Tên món bỏ phần cỡ: "Muối Mây cỡ lớn" và "Muối Mây" là một món."""
    return " ".join(t for t in gon(ten).split() if t not in _CO) or gon(ten)


def _con_chu(ve: str, co: set[str]) -> bool:
    """Phần nói món của một vế (trước chữ giao, trước giờ) còn chữ nào ngoài tên món đã khớp, số lượng, cỡ và tiếng đệm không."""
    g = re.split(r"\b(?:giao|ship|toi|den|luc|dia chi|sdt|so dien thoai)\b|\b\d{1,2} ?(?:h|gio)\b|\b\d{8,}\b", gon(ve))[0]
    return any(
        not re.fullmatch(rf"{_SO}|{_DON_VI}|\d+\w?", t) and t not in _DEM and t not in _CO and not any(t in m.split() for m in co)
        for t in g.split()
    )


@dataclass
class Loi:
    """Khách đã nói gì về từng món từ lần đơn được ghi trước. Mỗi món là `goc_mon`."""

    lay: set[str] = field(default_factory=set)  # nói rõ là lấy
    nghi: set[str] = field(default_factory=set)  # nhắc tới mà chưa rõ lấy hay hỏi
    hoi_luong: set[str] = field(
        default_factory=set
    )  # nằm trong `nghi`: hỏi giá kèm số lượng, như "2 trà đào lớn giao 6 Nguyễn Du bao nhiêu em"
    hoi: set[str] = field(default_factory=set)  # chỉ hỏi
    tron: set[str] = field(default_factory=set)  # nói lấy mà không gọi tên, như "thêm 1 ly luôn": là món vừa nhắc
    dap: bool = False  # có tin đáp ngay câu tiệm hỏi, như "lớn hết"
    tiep: bool = (
        False  # sau khi hỏi giá, khách còn nói một điều gì đó, dù mã không hiểu là gì: "ok chốt", "2 nha em", "rồi giao qua giúp mình"
    )
    ro: bool = False  # và điều đó là một lời lấy rõ ràng
    u: bool = False  # sau khi hỏi giá chỉ đáp "ok e": có khi là lấy, có khi là nghe rồi
    la: int = 0  # câu nói lấy mà còn chữ không khớp món nào của tiệm: khách gọi tắt, hay gõ sai, như "2 mm lớn"
    chua_ten: bool = False  # nói lấy mà chưa hề nói món gì, như "cho mình 5 ly giao 6 Lê Lai"
    chu: str = ""


def _con_noi(chu: str, g: str) -> bool:
    """Tin này có gì ngoài cảm ơn, ừ, thôi khỏi, hay lại một câu hỏi giá không. "Nhiêu 1 cái" là hỏi giá, "4 ly hết nhiêu" là mua."""
    if _LAY.search(g) or re.search(rf"\b(?!(?:1|mot) ){_SO} {_DON_VI}\b", g):
        return True
    hoi = "?" in chu or re.search(
        r"\b(?:nhiu|bao nhieu|gia|bn|hoi|may (?:tien|dong|k)|(?:co|con) (?:\w+ ){0,6}(?:khong|ko|k|hong|hok))\b", g
    )  # hẹp hơn `_HOI`: "nhiều kem nha", "uống thử coi sao" không phải câu hỏi
    return not hoi and not kiem_khach.ket_chuyen(chu, "") and not (_KHEP.search(g) and not re.search(r"\d", g))


def chi_khep(chu: str) -> bool:
    """Chỉ là cảm ơn, thôi, để sau: không có gì để đọc. "Ok e" trơn thì chưa chắc, vẫn đọc."""
    g = gon(chu)
    return bool(_KHEP.search(g)) and kiem_khach.ket_chuyen(chu, "")


def la_cau_hoi(chu: str) -> bool:
    """Tiệm vừa hỏi khách một điều: tin khách kế đó, dù chỉ hai chữ, là câu đáp."""
    return "?" in chu or bool(
        re.search(r"\b(?:gi|nao|may|bao nhieu|khong|chua|phai khong|o dau)(?: (?:a|ta|anh|chi|em|minh|shop|nhe|nha|vay))*$", gon(chu))
    )


_CHE = re.compile("[👎😡😠🤬😢😭😞😔🙁☹😕🤔]")
_U_TRON = re.compile(rf"(?:(?:dc|e|c|b|a|yes|{kiem_khach._UNG}|{kiem_khach._DEM})(?: |$))*")


def la_u(chu: str) -> bool:
    """Cả tin chỉ là một tiếng ừ: "ok e", "đc", 👍, một nhãn dán. Cảm ơn, thôi, để tính, mặt buồn thì không phải."""
    g = gon(chu)
    return (
        bool(chu.strip())
        and "?" not in chu
        and not _CHE.search(chu)
        and bool(kiem_khach.NHAN_DAN.fullmatch(chu.strip()) or not g or _UNG.match(g) and _U_TRON.fullmatch(g) and not _KHEP.search(g))
    )


def sau_gia(tin: list[dict], mon: list[str]) -> str:
    """Các tin cuối của khách chỉ là một tiếng ừ ("ok e", "đc", 👍, nhãn dán) ngay sau khi tiệm nói tiền. "tron": món và số lượng đã rõ, ừ là nhận đơn. "gia": tiệm mới báo giá, chưa ai nói mấy cái, phải hỏi. "co": như vậy mà tiệm báo mấy giá theo cỡ, khách chưa nói cỡ nào. Trống: không phải cả ba."""
    i = len(tin)
    while i and tin[i - 1]["vai"] == "khach":
        i -= 1
    dap, tiem = [t["chu"] for t in tin[i:]], tin[i - 1]["chu"] if i else ""
    if not dap or not tiem or not kiem_khach.tien(tiem) or not all(map(la_u, dap)):
        return ""
    hoi = next((t["chu"] for t in reversed(tin[: i - 1]) if t["vai"] == "khach"), "")
    menu = {goc_mon(t): t.split()[0].lower() for t in mon if gon(t)}
    if _co_luong(tiem, menu) or _co_luong(hoi, menu):
        return "tron"
    if re.search(r"\btong\b", gon(tiem)) or not (_nhac(tiem, menu) or _nhac(hoi, menu)):
        return ""
    return (
        "co"
        if len(kiem_khach.tien(tiem)) > 1
        and re.search(r"\b(?:co|size)\b", gon(tiem))
        and not re.search(r"\b(?:lon|vua|nho|size|co \w)\b", gon(hoi))
        else "gia"
    )


def _co_luong(chu: str, menu: dict[str, str]) -> bool:
    """Có nói lấy mấy cái: "2 Muối Mây", "4 ly". "45.000đ một ly", "nhiêu 1 cái" là hỏi hay báo giá một cái."""
    g = gon(chu)
    return bool(re.search(rf"\b(?!(?:1|mot) ){_SO} {_DON_VI}\b", g)) or any(
        re.search(rf"\b{_SO} (?:{_DON_VI} )?{re.escape(' '.join(m.split()[:2]))}\b", g) for m in _nhac(chu, menu)
    )


# Chữ khoá phụ cho lời hoãn. Nhận ra hoãn là việc của model (ô `y`), đừng kéo dài danh sách này
_HOAN = re.compile(
    r"\bde (?:em|anh|chi|minh|t|to|toi|chau|co|chu|bac) (?:\w+ ){0,2}?(?:hoi|coi|xem|tinh|nghi|ban|suy nghi)\b|\b(?:phan van|suy nghi them|nhan (?:lai )?sau|(?:lat|mai|chut) (?:\w+ ){0,2}?(?:nhan|bao) lai)\b"
)
_NHO_LAM = re.compile(
    r"\b(?:giao|ship|gui|lam|mang|dem) (?:giup|gium|dum|luon|lien|ngay|cho (?:minh|em|anh|chi|toi|to|chau|co|chu|bac|tui))\b"
)  # nhờ làm luôn trong câu hỏi giá thì là đặt
_HOI_GIA = re.compile(
    r"\b(?:nhiu|bao nhieu|bn|gia|may (?:tien|dong|k)|tinh (?:tien|sao|thu|giup)|tong|(?:het|la) nhieu|nhieu (?:tien|vay|shop|em|a|1|mot))\b"
)
Y_MUA = """y: ý mới nhất của khách về chuyện mua, chọn một. "hoi": mới hỏi giá, hỏi thông tin, kể cả khi câu hỏi có sẵn số lượng, nơi giao, giờ giao, mà sau câu báo giá khách chưa nói gì thêm: "3 bạc xỉu vừa giao 9 Lê Lợi nhiu em" là "hoi" dù tiệm đã đáp giá. "hoan": khách hoãn, chưa quyết, để hỏi người khác, xem lại, nhắn sau, đợi duyệt, so chỗ khác, còn phân vân, dù mở đầu bằng "ok". "lay": khách nói lấy, chốt, ưng, hay tiến hành luôn sau khi nghe giá: bảo làm đi, xin số tài khoản, cho số điện thoại, dặn cách pha, chỉnh lại số lượng, ừ với đơn tiệm vừa nêu đủ. "khac": không nói gì về mua."""
Y = {"type": "string", "enum": ["hoi", "hoan", "lay", "khac"]}


_BOT_GIA = re.compile(
    r"\b(?:bot|giam)(?: gia)? (?:di|chut|xiu|ti|them|gia|cho (?:minh|em|anh|chi|toi|to|chau|co|chu|bac|xin)(?! (?:\d|mot|hai|ba)))\b"
)


def mac_ca(chu: str, n: kiem_khach.Nguon | None = None) -> bool:
    """Các tin vừa rồi của khách đang trả giá: xin bớt, hay nêu một giá tiệm không bán mà hỏi được không. "250k được không, mình lấy liền 2 cái" chưa phải là đặt, tiệm giữ giá thì khách còn nghĩ."""
    if _BOT_GIA.search(gon(chu)):
        return True
    mon = [m for *_, ds in kiem_khach.nhac_toi(chu, n) for m in ds if m.hang] or [m for m in n.mon if m.hang] if n else []
    la = [t for t in kiem_khach.tien(chu) if not any(t[0] == g * q for m in mon for g in m.gia for q in kiem_khach._so_luong(chu))]
    return any(
        re.match(r"\s*(?:/?\s*(?:cái|ly|một|1)\s*)*(?:có )?(?:được|đc|dc|ok|nha|nhé|nhe|thôi|đi|bán)\b", chu[t[3] :], re.I) for t in la
    )


def xet_y(y: str, tin: list[dict], mon: list[str], ten_tiem: str = "", n: kiem_khach.Nguon | None = None) -> str:
    """Model nghe ra đơn, mà khách đã đặt thật chưa. "hoi": mới hỏi giá, "hoan": đang hoãn, cả hai chưa lên đơn. "xem": lên đơn nhưng model và chữ của khách không khớp nhau, phải có người xem. Trống là đặt thật."""
    j = max((k + 1 for k, t in enumerate(tin) if t["vai"] == "khach"), default=0)  # tiệm có khi đã đáp trong lúc Zero đọc
    i = j
    while i and tin[i - 1]["vai"] == "khach":
        i -= 1
    chu = "\n".join(t["chu"] for t in tin[i:j])
    g, truoc = gon(chu), doc(tin[:i], 0, mon, ten_tiem)
    hoan = bool(j) and bool(_HOAN.search(gon(tin[j - 1]["chu"])))  # chỉ tin cuối: hôm qua "để chị coi lại", hôm nay "chốt nha" là chốt
    hoi = (
        bool(_HOI_GIA.search(g) or "nhiêu" in chu.lower())
        and not _LAY.search(re.sub(r"\bship\b", "", g))
        and not _NHO_LAM.search(g)
        and not (truoc.lay or truoc.la or truoc.tron or truoc.chua_ten or truoc.ro or truoc.dap)
    )
    if y == "hoan" or y != "lay" and hoan:
        return "hoan"
    if hoi or mac_ca(chu, n):  # cả tin chỉ là hỏi giá, dù model nghe ra là lấy: khách nói thêm lời nào thì Zero đọc lại từ đầu
        return "hoi"
    return "xem" if hoan or y == "hoi" else ""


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
        if (
            f" {m} " in van
            or len(t) > 2
            and f" {t[0]} {t[1]} " in van
            and not any(k != m and f" {k} " in van for k in menu if k.startswith(f"{t[0]} {t[1]}"))
        ):
            ra.add(m)
        elif (
            len(t[0]) > 3
            and (menu[m] in tho if co_dau else t[0] in tu and t[0] not in _CHU_SO)
            and sum(k.split()[0] == t[0] for k in menu) == 1
        ):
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
            da_hoi = bool(ra.hoi or ra.hoi_luong)
            ra.tiep |= da_hoi and _con_noi(t["chu"], g)
            ra.ro |= da_hoi and _con_noi(t["chu"], g) and bool(_LAY.search(g) or _LAM.search(g))
            ra.u |= da_hoi and bool(_UNG.match(g)) and not _KHEP.search(g)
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
                    ra.hoi_luong |= co if lay and hoi and not hoi_gi else set()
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


def co_ngay_sau_ten(ten: str, co: set[str], loi_khach: str) -> bool:
    """Khách gọi tên món rồi nói cỡ liền sau: "2 muối mây vừa giao 88 Trần Phú". "Muối mây vừa nãy" là chuyện khác."""
    t = goc_mon(ten).split()
    goi = rf"\b{' '.join(t[:2])}(?: (?:{'|'.join(t[2:])}))*" if len(t) > 1 else rf"\b{t[0]}"
    return bool(co) and any(
        co == kiem_khach.cac_co(m[1])
        for m in re.finditer(
            rf"{goi} ((?:co |size |ly |loai )?(?:nho|vua|lon|bu|to|s|m|l))\b(?! (?:nay|roi|moi|hoi|noi|xong|uong|mua|dat|qua)\b)",
            gon(loi_khach),
        )
    )


def khong_ten(ten: str) -> bool:
    """Model chép "5 ly", "ly này" vào ô tên món: khách có đặt mà chưa nói món gì."""
    return not _con_chu(ten, set())


def _co(m: dict) -> set[str]:
    return set(gon(m["ten"]).split()) - set(goc_mon(m["ten"]).split())


def _ghep(truoc: list[dict], moi: list[dict], doi: bool) -> list[tuple[dict | None, dict | None]]:
    """Mỗi dòng của lần nghe này là dòng nào của đơn đang có: [(dòng cũ, dòng mới)], thiếu bên nào thì None. Một dòng là (món, cỡ, lời dặn): bạc xỉu vừa và bạc xỉu lớn là hai dòng. Khớp cả ba trước, rồi món và cỡ. Chỉ còn khớp món thì là cùng một dòng khi một bên chưa rõ cỡ, hay khách nói đổi (`doi`); còn lại là lấy thêm một cỡ nữa."""
    con, cap = list(truoc), {}
    for giong in (
        lambda c, m: (gon(c["ten"]), gon(c.get("ghi") or ""), c["sl"]) == (gon(m["ten"]), gon(m.get("ghi") or ""), m["sl"]),
        lambda c, m: (gon(c["ten"]), gon(c.get("ghi") or "")) == (gon(m["ten"]), gon(m.get("ghi") or "")),
        lambda c, m: gon(c["ten"]) == gon(m["ten"]),
        lambda c, m: goc_mon(c["ten"]) == goc_mon(m["ten"]) and (doi or not _co(c) or not _co(m)),
    ):
        for i, m in enumerate(moi):
            if i not in cap and (c := next((c for c in con if giong(c, m)), None)):
                cap[i] = c
                con = [x for x in con if x is not c]
    return [*((cap.get(i), m) for i, m in enumerate(moi)), *((c, None) for c in con)]


def loc(truoc: list[dict], moi: list[dict], loi: Loi, lay: bool = False) -> tuple[list[dict], list[dict] | None, list[str]]:
    """(món ghi vào đơn, cả danh sách khách có thể đang xin khi chưa chắc, tên món cần người xem lại). `lay`: model đọc ra là khách đã nói lấy.
    Đơn mới là đơn đang có cộng với thay đổi khách nói ở các tin này. Thay đổi nào khách không nói thì dòng cũ còn nguyên. Món model nghe ra mà chưa chắc thì mang dấu xem hay nằm ở phần khách xin, chỉ món khách mới hỏi giá rồi thôi mới không ghi."""
    ten = lambda m: goc_mon(m["ten"])  # noqa: E731
    trong = lambda nhom, m: any(x == ten(m) or set(ten(m).split()) <= set(x.split()) for x in nhom)  # noqa: E731
    chi_hoi = lambda m: not lay and trong(loi.hoi, m) and not trong(loi.lay | loi.nghi, m) and not loi.tiep  # noqa: E731, model nói là lấy thì không bỏ, chỉ để người xem
    chac = lambda m: trong(loi.lay, m) or bool(loi.la) and not trong(loi.hoi | loi.nghi, m)  # noqa: E731
    la = lambda ds: [m["ten"] for m in ds if m["gia"] is None and not m.get("chon") and m["ten"] != CHUA_RO]  # noqa: E731, món bảng giá không có
    truoc, chua_ten, moi = (
        [m for m in truoc if m["ten"] != CHUA_RO],
        [m for m in moi if m["ten"] == CHUA_RO],
        [m for m in moi if m["ten"] != CHUA_RO],
    )
    if chua_ten and not moi:
        return truoc or chua_ten[:1], None, []
    if not truoc:
        con = [m for m in moi if loi.u or not chi_hoi(m)]
        if ro := [m for m in con if chac(m)]:
            return ro, con if len(ro) < len(con) else None, la(ro)
        if (
            con and loi.chua_ten and not any(trong(loi.hoi | loi.nghi, m) for m in con)
        ):  # "cho mình 5 ly giao 6 Lê Lai": có đặt mà chưa nói món gì, tên món là model tự nghĩ ra
            return [{"ten": CHUA_RO, "sl": max(m["sl"] for m in con), "gia": None, "ghi": ""}], None, []
        # hỏi đúng một món rồi nói lấy thì là món đó, hỏi giá kèm số lượng rồi nói lấy thì là cả đơn; hỏi rời mấy món, hay chỉ "ok e", hay chỉ nhắc tên món mà không có lời lấy nào, thì để người xem
        ro = loi.ro and len(loi.hoi) <= (not loi.hoi_luong)
        ngo = [
            m
            for m in con
            if not ro
            and (
                trong(loi.hoi, m)
                and not trong(loi.nghi, m)
                or trong(loi.nghi, m)
                and not lay
                and (trong(loi.hoi_luong, m) or not (loi.dap or loi.la or loi.lay or loi.tiep))
            )
        ]
        return con, None, [*dict.fromkeys([*(m["ten"] for m in ngo), *la(con)])]
    chu = _DOI_HEN.sub(" ", loi.chu)
    bot, bo = bool(BOT.search(chu)), bool(_BO.search(chu))
    noi = bool(loi.lay or loi.la or bot or loi.dap or _LAY.search(chu) or _NHU_AI.search(chu))
    cap, dang_co = _ghep(truoc, moi, bot), {ten(c) for c in truoc}
    ra, xin = [], False
    for c, m in cap:
        if c and m:
            du = m["sl"] - c["sl"] if loi.tron and not trong(loi.tron, m) and not any(trong(loi.tron, x) for x in moi) else 0
            ra.append({**m, "sl": c["sl"]} if du > 0 else m if noi or c["gia"] is None else c)
            if du > 0:  # "thêm 1 ly" ngay sau khi hỏi bạc xỉu mà model cộng vào món đang có: phần thêm là món vừa hỏi, giá để người chọn
                ra.append({"ten": sorted(loi.tron)[0], "sl": du, "gia": None, "ghi": ""})
        elif m and (chac(m) or noi and ten(m) in dang_co and not trong(loi.hoi, m)):  # thêm một cỡ nữa của món đang có
            ra.append(m)
        elif m and not chi_hoi(m):
            xin = True
        elif c and not (
            bo
            or bot
            and (
                trong(loi.lay | loi.nghi, c)
                or any(y and (not x or ten(y) == ten(c) and (y["ten"], y["sl"]) != (x["ten"], x["sl"])) for x, y in cap)
            )
        ):  # khách không nói bớt gì mà lần nghe này thiếu dòng đang có: giữ
            ra.append(c)
    return ra, [*ra, *(m for c, m in cap if m and not c and m not in ra and not chi_hoi(m))] if xin else None, la(ra)
